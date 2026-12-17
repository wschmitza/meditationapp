"""Macht aus einem ElevenLabs-Musikstück eine nahtlose Schleife für die App.

Aufruf: make_music_loop.py <eingang.mp3> <ausgang.mp3> [start_s] [ende_s]
Nimmt den gleichmäßigen Mittelteil (ohne Intro/Outro), blendet sein Ende in den Anfang
über (10 s, gleiche Leistung) und hängt vorne/hinten je 1 s der Schleife an.
Die App spielt dann loopStart = 1 s bis loopEnd = 1 s + Schleifenlänge; so bleibt der
Übergang auch dann sauber, wenn der MP3-Decoder ein paar Millisekunden verschiebt.
"""
import json, subprocess, sys, wave
import numpy as np

src, dst = sys.argv[1], sys.argv[2]
a0 = float(sys.argv[3]) if len(sys.argv) > 3 else 15.0
a1 = float(sys.argv[4]) if len(sys.argv) > 4 else 160.0
SR, C, P = 44100, 10.0, 1.0
pcm = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", src, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                     capture_output=True, check=True).stdout
x = np.frombuffer(pcm, np.float32).reshape(-1, 2).astype(np.float64)[int(a0 * SR):int(a1 * SR)]
c, p = int(C * SR), int(P * SR)
th = np.linspace(0, np.pi / 2, c)[:, None]
y = x[c:].copy()
y[-c:] = x[-c:] * np.cos(th) + x[:c] * np.sin(th)
z = np.concatenate([y[-p:], y, y[:p]])
z *= 10 ** (-18 / 20) / np.sqrt(np.mean(y ** 2))   # alle Stücke gleich laut (RMS -18 dBFS)
z = np.clip(z, -0.98, 0.98)
raw = dst + ".wav"
with wave.open(raw, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((z * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-c:a", "libmp3lame", "-b:a", "112k",
                "-metadata", "comment=Musik KI-generiert (ElevenLabs Music)", dst], check=True)
subprocess.run(["rm", raw])
print(json.dumps({"file": dst, "pad": P, "loop": round(len(y) / SR, 3)}))
