"""Erzeugt die Sprachdateien der geführten Meditationen für die App.

Aufruf (im Repo-Ordner): python tools/build_guided.py . tools/guided/meditation-atem.json tools/guided/meditation-koerper.json
Braucht numpy, ffmpeg und einen ElevenLabs-Schlüssel (Header xi-api-key, hier vom Proxy gesetzt).
Danach den Inhalt von guided_manifest.json als GUIDED in index.html übernehmen.
Pro Meditation und Stimme entsteht eine MP3 mit allen gesprochenen Fragmenten
hintereinander (durch Stille getrennt) plus Zeitmarken; die App setzt die Pausen
und Gongs selbst. Dazu je Stimme eine kurze Hörprobe.
"""
import hashlib, json, subprocess, sys, time, wave
from pathlib import Path
import urllib.request

import numpy as np

app = Path(sys.argv[1])
scripts = [Path(p) for p in sys.argv[2:]]
cache = Path(__file__).parent / "el_cache"
out_audio = app / "audio"
(out_audio / "voices").mkdir(parents=True, exist_ok=True)

SR = 44100
VOICES = [  # (App-ID, ElevenLabs-Voice-ID, Name, Beschreibung)
    ("elias", "Kjeny11gi7eRow36ExYY", "Elias", "Ruhig und tief"),
    ("thomas", "Fghah4fztZORbiKfIGAs", "Thomas", "Warm und klar"),
    ("lana", "rAmra0SCIYOxYmRNDSm3", "Lana", "Sanft und hell"),
    ("kathy", "9VojQrRhoFFUbqyNRsxF", "Kathy", "Reif, weich und erdend"),
]
SETTINGS = {"stability": 0.6, "similarity_boost": 0.75, "style": 0.0, "use_speaker_boost": True, "speed": 0.9}
GAP, HEAD = 1.0, 0.5           # Stille zwischen/vor den Fragmenten in der Sprite-Datei
TARGET_RMS = 10 ** (-20 / 20)  # gleiche Sprechlautstärke für alle Fragmente


def tts(voice_id, text, prev, nxt, settings=SETTINGS):
    d = cache / voice_id
    d.mkdir(parents=True, exist_ok=True)
    f = d / (hashlib.sha1(json.dumps([text, prev, nxt, settings]).encode()).hexdigest()[:16] + ".mp3")
    if not f.exists():
        body = {"text": text, "model_id": "eleven_multilingual_v2", "language_code": "de", "voice_settings": settings}
        if prev: body["previous_text"] = prev
        if nxt: body["next_text"] = nxt
        req = urllib.request.Request(
            f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}?output_format=mp3_44100_128",
            data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}, method="POST")
        for attempt in range(4):
            try:
                with urllib.request.urlopen(req, timeout=60) as r:
                    f.write_bytes(r.read())
                break
            except Exception as e:
                if attempt == 3: raise
                print("  retry", e, flush=True); time.sleep(2 ** attempt)
    pcm = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(f), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(pcm, dtype=np.float32).astype(np.float64)
    idx = np.where(np.abs(a) > 0.006)[0]
    if len(idx):
        a = a[max(0, idx[0] - 600): idx[-1] + 3000]
    n = min(len(a) // 4, 300)
    a[:n] *= np.linspace(0, 1, n); a[-n:] *= np.linspace(1, 0, n)
    # Lautheit angleichen (RMS über die lauten Anteile), Spitzen begrenzen
    loud = a[np.abs(a) > 0.02]
    rms = np.sqrt(np.mean(loud ** 2)) if len(loud) else 1
    a *= TARGET_RMS / max(rms, 1e-6)
    peak = np.max(np.abs(a))
    if peak > 0.95: a *= 0.95 / peak
    return a


def encode(samples, path, title):
    raw = path.with_suffix(".wav")
    with wave.open(str(raw), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(samples, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw),
                    "-af", "highpass=f=60,aecho=0.9:0.6:45|75:0.08|0.05",
                    "-ar", str(SR), "-ac", "1", "-c:a", "libmp3lame", "-b:a", "96k",
                    "-metadata", f"title={title}", "-metadata", "comment=Stimme KI-generiert (ElevenLabs)",
                    str(path)], check=True)
    raw.unlink()


manifest = {"voices": [{"id": v[0], "name": v[2], "sub": v[3]} for v in VOICES], "meditations": []}
for sp in scripts:
    s = json.loads(sp.read_text(encoding="utf-8"))
    mid = sp.stem.replace("meditation-", "")
    secs = [[p.strip() for p in a["text"].split("|") if p.strip()] for a in s["abschnitte"]]
    texts = [t for sec in secs for t in sec]
    vs = dict(SETTINGS, speed=s.get("tempo", SETTINGS["speed"]))
    med = {"id": mid, "title": s["titel"], **({"sleep": True} if s.get("schlaf") else {}),
           "sections": [{"n": len(sec), "pause": a["pause"], **({"closing": True} if a.get("ausklang") else {})}
                        for sec, a in zip(secs, s["abschnitte"])],
           "sprites": {}}
    for vid, el_id, name, _ in VOICES:
        parts, marks, pos = [np.zeros(int(SR * HEAD))], [], int(SR * HEAD)
        for k, t in enumerate(texts):
            a = tts(el_id, t, texts[k - 1] if k else None, texts[k + 1] if k + 1 < len(texts) else None, vs)
            marks.append([round(pos / SR, 3), round(len(a) / SR, 3)])
            parts += [a, np.zeros(int(SR * GAP))]
            pos += len(a) + int(SR * GAP)
            if mid == "atem" and k == 0:  # Hörprobe der Stimme
                encode(np.concatenate([np.zeros(int(SR * 0.2)), a, np.zeros(int(SR * 0.6))]),
                       out_audio / "voices" / f"{vid}.mp3", f"Hörprobe {name}")
        f = out_audio / f"{mid}-{vid}.mp3"
        encode(np.concatenate(parts), f, f"{s['titel']} – {name}")
        med["sprites"][vid] = {"file": f"audio/{f.name}", "clips": marks}
        speech = sum(m[1] for m in marks)
        print(f"{mid:8s} {name:7s} Sprache {speech:5.0f} s  Datei {f.stat().st_size / 1e6:.2f} MB", flush=True)
    manifest["meditations"].append(med)

(Path(__file__).parent / "guided_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, separators=(",", ":")))
print("Manifest:", len(json.dumps(manifest)), "Zeichen")
