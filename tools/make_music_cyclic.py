"""Macht aus einem kurzen Stück (Gemini-App, ca. 2 Min.) eine nahtlos zyklische Schleife (MUSIC_ALT, nicht gestreamt).

Aufruf: make_music_cyclic.py <eingang.m4a> <ausgang.mp3> <ende_s> [quelle]
Algorithmus wie die vom Nutzer abgenommene Probe (gemini-probe/loop.py, 01.01.2027): Ausschnitt 0–ende, die letzten
2,3 s in den Anfang überblendet (gleiche Leistung), langsame zyklische Pegelglättung (Gauß, σ 5 s, 90 % des Schwankens weg),
Spitze −2,5 dBFS. Neu: Die Datei bekommt vorn und hinten 1 s Polster aus der Schleife selbst (Ende vorn, Anfang hinten),
damit die App den dekodierten Puffer mit loopStart = pad, loopEnd = pad + loop probenexakt und ohne Überblendung
wiederholen kann. Die Füllsamples der MP3 (Encoder-Verzögerung) verschieben dann beide Schleifenpunkte gleich und
stören nicht. EINE Kodierung mit 96 kbit/s.
"""
import json, subprocess, sys, wave
import numpy as np

src, dst, E_ = sys.argv[1], sys.argv[2], float(sys.argv[3])
QUELLE = sys.argv[4] if len(sys.argv) > 4 else "Gemini"
sr = 44100; PAD = 1.0
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-f', 'f32le', '-ac', '2', '-ar', str(sr), '-'],
                     capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)
# zyklische Schleife [0, E] mit Überblendung L
L = 2.3
y = x[:int(E_ * sr)].copy(); l = int(L * sr); t = np.linspace(0, np.pi / 2, l)[:, None]
y[:l] = y[:l] * np.sin(t) + y[-l:] * np.cos(t); y = y[:-l]
# langsame zyklische Pegelglättung
h = sr // 10; k = len(y) // h; e = (y[:k * h].reshape(k, h, 2) ** 2).mean((1, 2))
q = np.arange(k); q = np.minimum(q, k - q) * .1; g = np.exp(-.5 * (q / 5) ** 2); g /= g.sum()
s = np.real(np.fft.ifft(np.fft.fft(e) * np.fft.fft(g))); G = (s / np.median(s)) ** -.45
gi = np.interp(np.arange(len(y)) / h - .5, np.arange(-1, k + 1), np.r_[G[-1], G, G[0]]); y *= gi[:, None]
y *= 10 ** (-2.5 / 20) / abs(y).max()
p = int(PAD * sr)
z = np.concatenate([y[-p:], y, y[:p]])
tmp = dst + ".f32.wav"
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(sr), '-ac', '2', '-i', '-', '-c:a', 'pcm_f32le', tmp],
               input=z.astype(np.float32).tobytes(), check=True)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp, '-c:a', 'libmp3lame', '-b:a', '96k',
                '-metadata', f'comment=Musik KI-generiert ({QUELLE})', dst], check=True)
subprocess.run(['rm', tmp])
np.save(dst + ".ref.npy", y.astype(np.float32)) if '--ref' in sys.argv else None
print(json.dumps({"file": dst, "pad": PAD, "loop": round(len(y) / sr, 6), "seam_step": float(abs(y[0] - y[-1]).max()),
                  "typical_step_p99": float(np.percentile(abs(np.diff(y, axis=0)), 99))}))
