"""Macht aus einem langen ElevenLabs-Musikstück eine Datei zum Streamen (MUSIC[..].stream in index.html).

Aufruf: make_music_stream.py <eingang.mp3> <ausgang.mp3> <start_s> <ende_s> [überblendung_s] [quelle]
(quelle für den Kommentar-Tag, Standard „ElevenLabs Music“, z. B. „ACE Music“)
ACHTUNG: Eingang verlustfrei als FLOAT übergeben (WAV pcm_f32le), nie als 16-Bit-WAV: ACE-Rohdaten (audio.f32) gehen
bis +3 dBFS, eine 16-Bit-Wandlung schneidet diese Spitzen hart ab (hörbares Zerren, Atempause/Sternenweite 31.12.2026).
Schneidet start–ende heraus (ohne Einklingen und Ausklang), gleicht die Lautheit an (RMS −18 dBFS wie
make_music_loop.py) und kodiert EINMAL mit 96 kbit/s. Anders als bei make_music_loop.py wird die Überblendung
nicht eingebacken: Die App spielt die Schleife (Länge = ende − start − überblendung) aus zwei <audio>-Elementen
und blendet am Schleifenende über die letzten `überblendung` Sekunden in den Anfang über.
"""
import json, subprocess, sys, wave
import numpy as np

src, dst, a0, a1 = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
X = float(sys.argv[5]) if len(sys.argv) > 5 else 10.0
QUELLE = sys.argv[6] if len(sys.argv) > 6 else "ElevenLabs Music"
SR = 48000
pcm = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", src, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                     capture_output=True, check=True).stdout
x = np.frombuffer(pcm, np.float32).reshape(-1, 2).astype(np.float64)[int(a0 * SR):int(a1 * SR)]
f = int(0.05 * SR)  # 50 ms weiche Kanten gegen Knackser beim Anspielen
x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]
x *= 10 ** (-18 / 20) / np.sqrt(np.mean(x ** 2))
n_clip = int((np.abs(x) > 0.98).sum())
if n_clip:
    print(f"WARNUNG: {n_clip} Samples über 0,98 werden begrenzt (Zerren möglich)", file=sys.stderr)
x = np.clip(x, -0.98, 0.98)
raw = dst + ".wav"
with wave.open(raw, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((x * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-c:a", "libmp3lame", "-b:a", "96k",
                "-metadata", f"comment=Musik KI-generiert ({QUELLE})", dst], check=True)
subprocess.run(["rm", raw])
print(json.dumps({"file": dst, "loop": round(len(x) / SR - X, 3), "xfade": X}))
