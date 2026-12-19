#!/usr/bin/env python3
"""Naturklänge mit ElevenLabs Sound Effects erzeugen (40 Credits pro Sekunde).
Schlüssel kommt als Netzwerk-Secret der Cloud-Umgebung (Header xi-api-key), nie in Dateien.
Aufruf: siehe unten (__main__). Namen siehe SOUNDS.
Originale landen in tools/originals/ambience/<name>.mp3 (immer committen!)."""
import json, sys, urllib.request, pathlib

OUT = pathlib.Path(__file__).parent / "originals" / "ambience"
SOUNDS = {
    # Grundschleifen: gleichmäßig, ohne Einzelereignisse (die setzt die App zufällig)
    "bach":  dict(loop=True, dur=18, text="Gentle babbling brook in a quiet forest, soft water murmuring over small stones, "
                  "steady and calm, close and natural, no birds, no wind, no music"),
    "regen": dict(loop=True, dur=18, text="Soft steady rain falling on leaves and a meadow, gentle and even, cozy, "
                  "no thunder, no wind gusts, no dripping close to the microphone, no music"),
    "wald":  dict(loop=True, dur=18, text="Gentle morning breeze through leafy forest trees, soft rustling leaves, calm, quiet and airy, "
                  "no birds, no water, no music"),
    # Einzelrufe, kurz, mit Stille am Ende
    "vogel1": dict(loop=False, dur=4, text="A single blackbird singing a short melodic phrase in a forest, slightly distant, natural reverb, then silence"),
    "vogel2": dict(loop=False, dur=4, text="A small songbird, a robin, chirping a short gentle trill in the distance in a quiet forest, then silence"),
    "vogel3": dict(loop=False, dur=4, text="Two soft distant bird calls of a wood pigeon cooing gently in a calm forest, then silence"),
}

def make(name):
    s = SOUNDS[name]
    body = {"text": s["text"], "duration_seconds": s["dur"], "prompt_influence": 0.5,
            "model_id": "eleven_text_to_sound_v3"}
    if s["loop"]: body["loop"] = True
    req = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128",
                                 data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as r: data = r.read()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.mp3").write_bytes(data)
    print(name, len(data), "Bytes")


# ---------- App-Dateien: audio/ambience/<name>.mp3 ----------
# Schleifen: 1 s Polster vorn/hinten aus dem jeweils anderen Ende (App spielt loopStart=1, loopEnd=1+Länge),
# Pegel auf BED_RMS dBFS; Einzelrufe: Stille vorn abgeschnitten, Spitze auf BIRD_PEAK dBFS.
BED_RMS, BIRD_PEAK = -24.0, -3.0
def prepare(name):
    import subprocess, numpy as np
    src = OUT / f"{name}.mp3"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-f", "f32le", "-ac", "2", "-ar", "44100", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()
    sr = 44100
    if SOUNDS[name]["loop"]:
        x *= 10 ** ((BED_RMS - 20 * np.log10(np.sqrt(np.mean(x ** 2)))) / 20)
        x = np.concatenate([x[-sr:], x, x[:sr]])
    else:
        nz = np.nonzero(np.abs(x).max(1) > 10 ** (-60 / 20))[0]
        x = x[max(0, nz[0] - 441):]
        fade = min(len(x), 4410); x[-fade:] *= np.linspace(1, 0, fade)[:, None]
        x *= 10 ** ((BIRD_PEAK - 20 * np.log10(np.abs(x).max())) / 20)
    x = np.clip(x, -0.99, 0.99)
    dest = pathlib.Path(__file__).parent.parent / "audio" / "ambience" / f"{name}.mp3"
    dest.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(sr), "-i", "-",
                    "-b:a", "96k", str(dest)], input=x.astype(np.float32).tobytes(), check=True)
    print(dest, round(len(x) / sr, 2), "s")

if __name__ == "__main__":
    # make_ambience.py bach regen …        → bei ElevenLabs erzeugen (kostet Credits!) und App-Datei bauen
    # make_ambience.py --prepare [namen]   → nur App-Dateien aus den Originalen neu bauen (kostenlos)
    args = sys.argv[1:]
    if args and args[0] == "--prepare":
        for n in args[1:] or SOUNDS: prepare(n)
    else:
        for n in args: make(n); prepare(n)
