"""Baut eine geführte Meditation aus ganzen Abschnitts-Aufnahmen (eine ElevenLabs-Datei je Abschnitt).

Aufruf (im Repo-Ordner):
  python tools/build_from_sections.py . tools/guided/meditation-dank.json tools/originals/dank lana

Jeder Abschnitt wurde in EINEM Stück gesprochen (bessere Satzmelodie als einzelne Fragmente),
die ' | '-Stellen als <break time="1.5s" />. Hier werden die Abschnitte an diesen Pausen wieder in
Fragmente geschnitten: unter allen Stillen wählt das Skript die Kombination, die lang ist und
deren Fragmentlängen am besten zu den Zeichenzahlen passen. Danach wie build_guided.py:
Fragmente hintereinander (1 s Stille), gleiche Lautheit, eine MP3 mit 96 kbit/s, Zeitmarken
in tools/guided_manifest_<med>.json (Eintrag für GUIDED in index.html).
Kosten: keine (arbeitet nur mit vorhandenen Dateien). Braucht numpy und ffmpeg.
"""
import itertools, json, subprocess, sys, wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
SR, GAP, HEAD = 44100, 1.0, 0.5
TARGET_RMS = 10 ** (-20 / 20)

app, script, src, voice = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
s = json.loads(script.read_text(encoding="utf-8"))
mid = script.stem.replace("meditation-", "")


def load(f):
    pcm = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(f), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(pcm, dtype=np.float32).astype(np.float64)


def silences(a, thr=10 ** (-45 / 20), min_len=0.25):
    """Stille-Stellen (Start, Ende in Samples) aus 10-ms-Hüllkurve, ohne Anfang und Ende der Datei."""
    hop = SR // 100
    env = np.array([np.max(np.abs(a[i:i + hop])) for i in range(0, len(a) - hop, hop)])
    quiet = env < thr
    out, i = [], 0
    while i < len(quiet):
        if quiet[i]:
            j = i
            while j < len(quiet) and quiet[j]: j += 1
            if i > 0 and j < len(quiet) and (j - i) * hop >= min_len * SR:
                out.append((i * hop, j * hop))
            i = j
        else:
            i += 1
    return out


def cut(a, parts):
    if len(parts) == 1:
        return [a], []
    gaps = silences(a)
    chars = np.array([len(p) for p in parts], float)
    best = None
    for combo in itertools.combinations(range(len(gaps)), len(parts) - 1):
        bounds = [0] + [(gaps[k][0] + gaps[k][1]) // 2 for k in combo] + [len(a)]
        durs = np.diff(bounds).astype(float)
        fit = np.abs(durs / durs.sum() - chars / chars.sum()).sum()
        lens = [(gaps[k][1] - gaps[k][0]) / SR for k in combo]
        # kürzeste Schnittpause zählt mit: kurze Wörter („Rot.“) verzerren sonst den Zeichenanteil
        score = np.mean(lens) + min(lens) - 2.0 * fit
        if best is None or score > best[0]:
            best = (score, combo, bounds)
    _, combo, bounds = best
    return [a[bounds[i]:bounds[i + 1]] for i in range(len(parts))], [round((gaps[k][1] - gaps[k][0]) / SR, 2) for k in combo]


def tidy(a):
    idx = np.where(np.abs(a) > 0.006)[0]
    if len(idx):
        a = a[max(0, idx[0] - 600): idx[-1] + 3000]
    a = a.copy()
    n = min(len(a) // 4, 300)
    a[:n] *= np.linspace(0, 1, n); a[-n:] *= np.linspace(1, 0, n)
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


secs = [[p.strip() for p in a["text"].split("|") if p.strip()] for a in s["abschnitte"]]
med = {"id": mid, "title": s["titel"], **({"sleep": True} if s.get("schlaf") else {}), "voices": [voice],
       "sections": [{"n": len(sec), "pause": a["pause"], **({"closing": True} if a.get("ausklang") else {})}
                    for sec, a in zip(secs, s["abschnitte"])], "sprites": {}}
parts, marks, pos = [np.zeros(int(SR * HEAD))], [], int(SR * HEAD)
for i, sec in enumerate(secs, 1):
    frags, gaps = cut(load(src / f"s{i:02d}.mp3"), sec)
    print(f"Abschnitt {i:2d}: {len(sec)} Fragmente, Schnitte in Pausen von {gaps} s")
    for t, a in zip(sec, frags):
        a = tidy(a)
        print(f"     {len(a) / SR:5.2f} s  {t}")
        marks.append([round(pos / SR, 3), round(len(a) / SR, 3)])
        parts += [a, np.zeros(int(SR * GAP))]
        pos += len(a) + int(SR * GAP)
f = app / "audio" / f"{mid}-{voice}.mp3"
encode(np.concatenate(parts), f, f"{s['titel']} – {voice.capitalize()}")
med["sprites"][voice] = {"file": f"audio/{f.name}", "clips": marks}
speech = sum(m[1] for m in marks)
pauses = sum(a["pause"] for a in s["abschnitte"]) + 1.8 * sum(len(x) - 1 for x in secs)
print(f"Sprache {speech:.0f} s, Pausen {pauses:.0f} s, zusammen ca. {(speech + pauses) / 60:.1f} Min.; Datei {f.stat().st_size / 1e6:.2f} MB")
(Path(__file__).parent / f"guided_manifest_{mid}.json").write_text(json.dumps(med, ensure_ascii=False, separators=(",", ":")))
