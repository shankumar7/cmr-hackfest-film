"""The reference's own music, made longer by stepping back whole phrases (9 or 18 beats) at places where it repeats itself.  music.py IN.wav OUT.wav"""
import sys, numpy as np, scipy.io.wavfile as wf
sr, a = wf.read(sys.argv[1]); a = a.astype(np.float64); m = a.mean(1); P, O = .3725, .21; F = int(.030 * sr); PRE = .035
JUMPS = [(24, 9), (48, 18), (48, 18)]          # at this beat of the music, go back by so many beats
out = []; start = 0; tail = None
for n, k in JUMPS:
    cut = int((O + P * n - PRE) * sr); w = int(.35 * sr); g = m[cut - w:cut + w]; mid = cut - int(P * k * sr); best = None
    for d in range(-int(.012 * sr), int(.012 * sr) + 1, 2):
        q = m[mid + d - w:mid + d + w]; c = (g * q).sum() / np.sqrt((g * g).sum() * (q * q).sum())
        if best is None or c > best[0]: best = (c, d)
    back = mid + best[1]; print(f'beat {n} -> {n - k}: same to {best[0]:.2f}, moved {best[1] / sr * 1000:.1f} ms')
    x = np.linspace(0, 1, 2 * F)[:, None]; c = max(best[0], 0); fa, fb = np.cos(x * np.pi / 2), np.sin(x * np.pi / 2); norm = np.sqrt(fa ** 2 + fb ** 2 + 2 * c * fa * fb)
    s = a[start:cut - F].copy(); 
    if tail is not None: s = np.vstack([tail, s])
    out.append(s); tail = (a[cut - F:cut + F] * fa + a[back - F:back + F] * fb) / norm; start = back + F
out.append(np.vstack([tail, a[start:]])); r = np.vstack(out); print('length', len(r) / sr, 'was', len(a) / sr, 'peak', abs(r).max(), abs(a).max()); wf.write(sys.argv[2], sr, r.astype(np.float32))
