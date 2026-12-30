"""Baut aus einer langen Naturaufnahme eine gestreamte Klangkulisse (AMBIENCE[..].stream in index.html).

Aufruf: make_ambience_stream.py <original> <ausgang.mp3> <a1-b1,a2-b2,...> [--hp HZ] [--xseg S] [--xfade S]
  Abschnitte in Sekunden (oder m:ss) aus dem Original; sie werden einzeln auf gleiche Lautheit gebracht und mit
  gleicher Leistung über --xseg s (Standard 6) ineinander überblendet. Die App spielt die Datei als Schleife
  (Länge = Datei − xfade) aus zwei <audio>-Elementen und blendet am Schleifenende über die letzten --xfade s
  (Standard 8) in den Anfang über, wie bei der langen Musik (make_music_stream.py).
Ergebnis: Lautheit −21,5 LUFS (Zielwert Klangkulissen, CLAUDE.md; bei hohen Spitzen leiser, s. lufs_mp3 → LEVEL.ambience), EINE verlustbehaftete Kodierung mit 96 kbit/s
direkt aus dem Original; --hp setzt vorher einen sanften Hochpass (gegen Mikrofonrumpeln).
"""
import json, subprocess, sys, re
import numpy as np

SR = 48000
TARGET = -21.5


def secs(s):
    m = re.fullmatch(r"(\d+):(\d+(?:\.\d+)?)", s)
    return int(m[1]) * 60 + float(m[2]) if m else float(s)


def lufs(x, extra_af=None):
    af = "ebur128=framelog=quiet" if not extra_af else extra_af + ",ebur128=framelog=quiet"
    r = subprocess.run(["ffmpeg", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", af,
                        "-f", "null", "-"], input=x.astype(np.float32).tobytes(), capture_output=True)
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr.decode())[-1])


args = sys.argv[1:]
opt = {"--hp": None, "--xseg": "6", "--xfade": "8"}
for k in list(opt):
    if k in args:
        i = args.index(k); opt[k] = args[i + 1]; del args[i:i + 2]
src, dst, spec = args
HP, XS, XF = (float(opt["--hp"]) if opt["--hp"] else None), float(opt["--xseg"]), float(opt["--xfade"])
af = f"highpass=f={HP}:p=2" if HP else None
segs = [tuple(secs(v) for v in p.split("-")) for p in spec.split(",")]

pcm = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", src, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                     capture_output=True, check=True).stdout
full = np.frombuffer(pcm, np.float32).reshape(-1, 2)
parts = []
for a, b in segs:
    x = full[int(a * SR):int(b * SR)].astype(np.float64)
    x *= 10 ** ((TARGET - lufs(x, af)) / 20)  # jeder Abschnitt gleich laut
    parts.append(x)
n = int(XS * SR); t = np.linspace(0, np.pi / 2, n)[:, None]
out = parts[0]
for p in parts[1:]:  # gleiche Leistung (unkorrelierte Geräusche): sin/cos
    out = np.concatenate([out[:-n], out[-n:] * np.cos(t) + p[:n] * np.sin(t), p[n:]])
f = int(0.05 * SR)  # 50 ms weiche Kanten
out[:f] *= np.linspace(0, 1, f)[:, None]; out[-f:] *= np.linspace(1, 0, f)[:, None]
out *= 10 ** ((TARGET - lufs(out, af)) / 20)
peak = np.abs(out).max()
if peak > 10 ** (-1.5 / 20):  # Spitzen (Wellenbrecher) höchstens −1,5 dBFS: dann leiser, LEVEL.ambience gleicht aus
    out *= 10 ** (-1.5 / 20) / peak; peak = np.abs(out).max()
raw = dst + ".f32.wav"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                "-c:a", "pcm_f32le", raw], input=out.astype(np.float32).tobytes(), check=True)
enc = ["ffmpeg", "-y", "-loglevel", "error", "-i", raw] + (["-af", af] if af else []) + \
      ["-c:a", "libmp3lame", "-b:a", "96k", dst]
subprocess.run(enc, check=True)
subprocess.run(["rm", raw])
print(json.dumps({"file": dst, "segments": segs, "loop": round(len(out) / SR - XF, 3), "xfade": XF,
                  "peak_dBFS": round(20 * np.log10(peak), 1),
                  "lufs_mp3": lufs(np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", dst, "-f", "f32le",
                      "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout, np.float32))}))
