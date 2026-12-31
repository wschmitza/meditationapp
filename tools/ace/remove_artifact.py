"""Entfernt ein kurzes Fremdgeräusch (z. B. ein „Wuff“ der KI) spektral aus einer ACE-Musik-Rohdatei (float32, 48 kHz, Stereo).

Aufruf: remove_artifact.py <ein.f32> <aus.f32> <t0_s> <t1_s> <f0_Hz> <f1_Hz>
Im Zeit-/Frequenzfenster wird jeder STFT-Betrag auf den waagerechten Median (~0,22 s) begrenzt: gehaltene Klaviertöne
bleiben, alles mit wanderndem Ton (Bellen, Glissando) wird gedämpft. Weiche Zeitränder 50 ms. Nur numpy.
Atempause (31.12.2026): 299.9 300.4 250 2500.
"""
import numpy as np, sys
from numpy.lib.stride_tricks import sliding_window_view as swv
src, dst, t0, t1, f0, f1 = sys.argv[1], sys.argv[2], *map(float, sys.argv[3:7])
x = np.fromfile(src, np.float32).reshape(-1, 2).astype(np.float64)
SR = 48000; N = 2048; H = 256; K = 41
a, b = int((t0 - 1.0) * SR), int((t1 + 1.0) * SR)
w = np.hanning(N + 1)[:-1]
f = np.fft.rfftfreq(N, 1 / SR)
y = x.copy()
for c in range(2):
    seg = x[a:b, c]
    starts = np.arange(0, len(seg) - N, H)
    Z = np.array([np.fft.rfft(seg[s:s + N] * w) for s in starts]).T
    M = np.abs(Z)
    Mp = np.pad(M, ((0, 0), (K // 2, K // 2)), mode="edge")
    med = np.median(swv(Mp, K, axis=1), axis=2)
    tt = (a + starts + N / 2) / SR
    tm = np.clip(np.minimum((tt - t0) / 0.05, (t1 - tt) / 0.05), 0, 1)
    fm = ((f >= f0) & (f <= f1)).astype(float)[:, None]
    g = np.minimum(1, med / np.maximum(M, 1e-12))
    g = 1 - (1 - g) * fm * tm[None, :]
    Y = Z * g
    out = np.zeros(len(seg)); norm = np.zeros(len(seg))
    for i, s in enumerate(starts):
        out[s:s + N] += np.fft.irfft(Y[:, i], N) * w; norm[s:s + N] += w ** 2
    ok = norm > 1e-6
    lo, hi = starts[0] + N, starts[-1]  # nur voll überdeckter Bereich
    y[a + lo:a + hi, c] = out[lo:hi] / norm[lo:hi]
y.astype(np.float32).tofile(dst)
d = np.abs(y - x).max(axis=1); idx = np.nonzero(d > 1e-4)[0]
print("geändert:", idx[0] / SR, idx[-1] / SR, "max diff", d.max())
