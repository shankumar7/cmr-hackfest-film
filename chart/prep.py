"""Turns photos and logos into printed matter: halftone pictures, an engraving, and one-colour logo prints (as light passing the ink, 1 = bare paper)."""
import os, sys, cv2, numpy as np
S, L = sys.argv[1] + '/', '../emblems/art/'   # the folder of the photos, which are not in this repository
def save(name, a): os.makedirs('art', exist_ok=True); cv2.imwrite(f'art/{name}.png', (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), [16, 2])
def grey(p, size=None, box=None):
    a = cv2.imread(p) if isinstance(p, str) else p
    if box: a = a[box[1]:box[3], box[0]:box[2]]
    g = cv2.cvtColor(a, 6).astype(np.float32) / 255
    if size: g = cv2.resize(g, (size, round(size * g.shape[0] / g.shape[1])), interpolation=cv2.INTER_LANCZOS4 if size > g.shape[1] else cv2.INTER_AREA)
    return np.clip(g, 0, 1)
def tone(g, lo=1, hi=99, gamma=1.):
    a, b = np.percentile(g, [lo, hi]); return np.clip((g - a) / (b - a), 0, 1) ** gamma
def halftone(g, pitch, angle=45, mix=.62):
    "Ink dots that grow with the dark, over a little of the plain picture, as on newsprint."
    h, w = g.shape; y, x = np.mgrid[:h, :w].astype(np.float32); c, s = np.cos(np.radians(angle)), np.sin(np.radians(angle))
    u, v = (x * c + y * s) / pitch, (y * c - x * s) / pitch
    k = .5 + .25 * (np.cos(2 * np.pi * u) + np.cos(2 * np.pi * v))
    return g * (1 - mix) + mix * np.clip((g - 1 + k) * pitch * .55 + .5, 0, 1)
def two(g, dark, light=(1, 1, 1)): return g[..., None] * (np.array(light, np.float32)[::-1] - np.array(dark, np.float32)[::-1]) + np.array(dark, np.float32)[::-1]
def sharp(g, s, k): return np.clip(g + k * (g - cv2.GaussianBlur(g, (0, 0), s)), 0, 1)

# Last year's stage and hall, from the photos of Hackfest 3.0.
a = sharp(grey(S + 'stage.jpg', 2200), 6, .9); save('stage', two(halftone(tone(a, 1, 98.5, .8), 7.4), (.10, .17, .18), (.93, .97, .95)))
a = sharp(grey(S + 'hall.jpg', 2200), 9, .8); save('hall', two(halftone(tone(a, 1, 98.5, .72), 8.6), (.13, .11, .09), (.93, .91, .86)))

# The college as an engraving: outlines, and lines that swell in the dark.
g = grey(S + 'college.jpg', 2900, (0, 40, 1213, 470)); h, w = g.shape
g8 = cv2.bilateralFilter(g, 0, .09, 5); t = cv2.createCLAHE(2.2, (6, 6)).apply((tone(g8, 1, 97) * 255).astype(np.uint8)) / 255.
y, x = np.mgrid[:h, :w].astype(np.float32); bend = 9 * np.sin(x / 260) + 26 * cv2.GaussianBlur(t.astype(np.float32), (0, 0), 14)
def hatch(p, ang, lo, hi, z):
    c, s = np.cos(np.radians(ang)), np.sin(np.radians(ang)); f = ((y * c + x * s + bend * z) / p) % 1; k = np.abs(f - .5) * 2
    return np.clip(((1 - k) - 1 + np.clip((hi - t) / (hi - lo), 0, 1) * .86) * p * .6 + .5, 0, 1) * (t < hi)
lines = np.maximum(hatch(8.5, 0, .1, .80, 1), hatch(8.5, 58, .0, .40, .6))
e = cv2.GaussianBlur(g8, (0, 0), 1.6) - cv2.GaussianBlur(g8, (0, 0), 4.2); edge = np.clip(-e * 24 - .16, 0, 1)
sky = np.ones((h, w), np.float32); top = cv2.GaussianBlur(g8, (0, 0), 3) > .80
for i in range(w):
    c = np.argmax(~top[:, i]); sky[:c, i] = 0
sky = cv2.GaussianBlur(sky, (0, 0), 1.2)
n = cv2.resize(np.random.default_rng(3).normal(0, 1, (40, 110)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
fade = np.clip((1 - ((x - w * .5) / (w * .47)) ** 4 - np.clip((y - h * .56) / (h * .36), 0, 9) ** 2 + n * .10) * 2.4, 0, 1)
save('college_hatch', 1 - lines * fade * sky); save('college_edge', 1 - edge * fade * sky)

# Logos as prints. The art was made for black: pale lettering becomes dark ink again.
def logo(name, ink, keep=1., out=None):
    a = cv2.imread(L + name + '.png', -1).astype(np.float32) / 255; c, m = a[..., :3], a[..., 3:]
    s = c.max(2) - c.min(2); pale = (np.clip((.16 - s) / .06, 0, 1) * np.clip((c.max(2) - .55) / .1, 0, 1))[..., None]
    if name in ('ceer', 'hack'):   # white letters that lie on a coloured field stay paper
        f = (s > .25).astype(np.uint8); f = cv2.morphologyEx(cv2.copyMakeBorder(f, 200, 200, 200, 200, 0), cv2.MORPH_CLOSE, cv2.getStructuringElement(2, (151, 151)))[200:-200, 200:-200]; inside = cv2.GaussianBlur(cv2.erode(f, np.ones((5, 5))).astype(np.float32), (0, 0), 1)[..., None]
        c = c * (1 - pale * inside) + pale * inside; pale = pale * (1 - inside)
    c = c * (1 - pale) + np.array(ink, np.float32)[::-1] * pale
    if name in ('ceer', 'hack'): m = m * (1 - 0 * m)
    save(out or 'logo_' + name, 1 - m * (1 - c) * keep)
logo('cmrcet', (.11, .15, .30)); logo('college', (.11, .15, .30)); logo('ceer', (.10, .17, .36)); logo('hack', (.12, .11, .10))
a = cv2.imread(L + '25.png', -1).astype(np.float32) / 255; save('logo_25', 1 - a[..., 3:] * (1 - a[..., :3]))
# Hackfest 2.0, from the college's report, in brown; and the launch of the 4.0 banner, in the faded colours of an old magazine.
def sepia(name, n, box, w, gamma=.8, p=7.6):
    a = sharp(grey(S + 'report/p-00%d.jpg' % n, w, box), 5, .8); save(name, two(halftone(tone(a, 1, 98.8, gamma), p), (.15, .115, .085), (.95, .93, .87)))
sepia('two_work', 4, (300, 40, 1280, 535), 2300, .85); sepia('two_rangoli', 3, (0, 130, 721, 560), 1500, .95); sepia('two_lamp', 2, (0, 150, 576, 480), 1500, .62)
def colour(name, n, box, w, p=6.4):
    a = cv2.imread(f'{S}banner/{n}.jpg'); a = a[int(box[1] * a.shape[0]):int(box[3] * a.shape[0]), int(box[0] * a.shape[1]):int(box[2] * a.shape[1])]; k = w / a.shape[1]; a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC).astype(np.float32) / 255
    a = np.clip(a + .5 * (a - cv2.GaussianBlur(a, (0, 0), 3)), 0, 1); l = cv2.cvtColor(a, 6); lo, hi = np.percentile(l, [1, 98.5]); a = np.clip((a - lo) / (hi - lo), 0, 1).astype(np.float32) ** .86; l = cv2.cvtColor(a, 6)[..., None]
    a = l + (a - l) * .80; d = halftone(l[..., 0], p, mix=1.)[..., None]; a = a * (.80 + .20 * d) + .05 * d * l            # a light screen of dots
    a = np.array([.13, .125, .15], np.float32) + a * (np.array([.86, .93, .95], np.float32) - np.array([.13, .125, .15], np.float32)); save(name, a); print(name, a.shape)
colour('launch_rise', 'rise', (.02, .03, .98, .97), 2700); colour('launch_all', 'all', (0, 0, 1, .92), 2000); colour('launch_banner', 'banner', (.10, .05, .98, .955), 1700); colour('launch_team', 'team', (.08, .0, .98, .96), 2700)
