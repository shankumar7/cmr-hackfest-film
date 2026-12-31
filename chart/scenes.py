"""CMR Hackfest 4.0, told as an old chart. python3 scenes.py OUT FIRST LAST [STEP] draws pictures; Q=.25 for a draft."""
import sys, os, functools, cv2, numpy as np
from ink import *
from scipy.interpolate import PchipInterpolator
FPS, N = 30, 1192; beat = lambda n: .21 + .3725 * n
CUT = [0] + [beat(n) for n in (11, 19, 31, 40, 49, 58, 67, 76, 82, 99)]          # map, college, 2.0, the clipping, the hall, three of the launch, the hand, the title; then black
INK, SEPIA, RED, BLUE, OCHRE = rgb(52, 44, 38), rgb(120, 82, 48), rgb(192, 62, 44), rgb(34, 96, 116), rgb(214, 120, 62)
art = lambda n: cv2.imread(f'art/{n}.png').astype(f32) / 255
def chart(name, box, scale, warm=1.):
    "A piece of a printed map of 1909: its yellow made paler and browner, its paper taken away."
    a = cv2.imread(f'maps/{name}.jpg')[box[1]:box[3], box[0]:box[2]]; k = scale * Q; a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_LANCZOS4).astype(f32) / 255
    a = np.clip(a / rgb(244, 236, 214), 0, 1); g = a.min(2, keepdims=True) * .35 + a.mean(2, keepdims=True) * .65; l = cv2.cvtColor(a, 6)[..., None]
    c = l + (a - l) * .34 * warm; hills = np.clip(blur(np.clip(.93 - l, 0, 1), 26 * Q)[..., None] * 2.6 - .10, 0, .5) if name != 'oro' else 0 * l
    c = c * (1 - hills * (1 - rgb(196, 140, 92))); k = l + 1.5 * (l - blur(l[..., 0], 2.2 * Q)[..., None]); return np.clip(c * np.clip(.35 + .65 * k / np.maximum(l, .05), .3, 1.05), 0, 1)
def onpaper(w, h, seed, tint, m):
    p = Plate(w, h, seed, tint); hh, ww = min(p.h, m.shape[0]), min(p.w, m.shape[1]); p.base[:hh, :ww] *= m[:hh, :ww]; return p
def frame(p, w): p.base[:round(w * Q)] *= .35; p.base[-max(round(w * Q), 1):] *= .35; p.base[:, :max(round(w * Q), 1)] *= .35; p.base[:, -max(round(w * Q), 1):] *= .35
def hills(seed, size, w, h): 
    r = np.random.default_rng(seed); b = [(r.uniform(-.2, 1.2) * w, r.uniform(-.2, 1.2) * h, r.uniform(.5, 1.3) * size, r.uniform(-1, 1)) for _ in range(26)]
    return lambda x, y: sum(k * np.exp(-((x - a) ** 2 + (y - c) ** 2) / (2 * s * s)) for a, c, s, k in b)
def stamp(p, name, cx, cy, width, angle, t, k=.86, worn=.4, seed=3, soft=.22):
    b, x, y = p.place(art(name), cx, cy, width, angle); h, w = b.shape[:2]; m = k * (1 - worn * np.clip(.42 + .7 * noise(w, h, 70 * Q, seed, 5, .75), 0, 1)); p.inks.append(Ink(x, y, m, None if t is None else t + .22 * np.clip(.5 + .5 * noise(w, h, 260 * Q, seed + 1, 3), 0, 1), soft, b))
def one():
    "The chart of the Deccan; the needle rests on Kandlakoya, next to Medchal."
    p = Plate(6800, 4700, 11); K = np.array([1100 + (2682 - 1100) * 1.6, 60 + (2252 - 800) * 1.6])
    m = onpaper(5360, 4560, 12, (226, 217, 196), chart('hyd', (1100, 800, 4450, 3650), 1.6)); frame(m, 5); p.sheet(m.base, 1100 + 2680, 60 + 2280, 5360, 0, 12)
    o = onpaper(2100, 2900, 13, (222, 214, 194), chart('oro', (2350, 300, 3400, 1750), 2.)); frame(o, 5); p.sheet(o.base, 330, 1250, 2100, 5, 12)
    p.fold(3900, 0, 3840, 4700, .8); p.fold(0, 3080, 6800, 2990, .7)
    C = K + [-395, 430]; R = np.hypot(395, 430); b0 = beat(2)
    yy_, xx_ = np.mgrid[:p.h, :p.w].astype(f32) / Q; dd = np.hypot(xx_ - C[0], yy_ - C[1]); v_ = smooth((R * 1.19 - dd) / 5) * .70; b_ = blur(p.base, 30 * Q); p.base = p.base * (1 - v_[..., None]) + np.maximum(b_, rgb(226, 214, 190) * .97) * v_[..., None]; p.mult(1 - .10 * (np.exp(-np.abs(dd - R * 1.19) / 16) * (dd > R * 1.19))[..., None]); p.mult(1 - .25 * np.exp(-((dd - R * 1.19) / 2.2) ** 2)[..., None])
    ring = lambda r, a0=0, a1=360: [C + r * np.array([np.cos(np.radians(a)), np.sin(np.radians(a))]) for a in np.linspace(a0 - 47.4, a1 - 47.4, 200)]
    p.stroke(ring(R * .985), 4.5, SEPIA, .1, .3, k=.85); p.stroke(ring(R * .78), 3.2, SEPIA, .1, .3, k=.8); p.stroke(ring(R * 1.1), 12, SEPIA, b0, beat(5), dash=(12, 40), k=.95)
    for i in range(72):
        a = np.radians(i * 5 - 47.4); u = np.array([np.cos(a), np.sin(a)]); p.stroke([C + u * R * (.78 if i % 6 else .73), C + u * R * .82], 4, SEPIA, b0 + i * .012, b0 + i * .012 + .03, k=.75)
    u = (K - C) / R; v = np.array([-u[1], u[0]]); p.stroke([C - u * R * .96, C + u * R * .97], 6, INK, .1, .3, k=.85); p.stroke([C - v * R * .93, C + v * R * .93], 4, INK, .1, .3, k=.75)
    for s in (-1, 1): p.stroke([C + u * R * .93, C + u * R * .80 + v * s * 17, C + u * R * .70], 9, INK, .1, .3, k=.85)
    p.text('N', *(C + u * R * 1.17 + v * 0 + [-10, 14]), 58, 'bodyb', INK, beat(5), anchor='m'); p.stroke([K + [-9, 0], K + [9, 0]], 18, INK, .05, .1, k=.9)
    p.stroke([[K[0], K[1] - 1500], [K[0], K[1] + 2300]], 2.6, INK, beat(2), beat(5), k=.5); p.stroke([[K[0] + 3300, K[1] + 20], [K[0] - 2600, K[1] - 20]], 2.6, INK, beat(2), beat(5), k=.5)
    for i, (a, c) in enumerate((((-2300, -1500), (-900, -1050)), ((2900, -1250), (1100, -950)), ((2500, 1900), (1500, 700)), ((-2500, 1700), (-1500, 1100)), ((300, -2350), (420, -1100)))):
        w = np.linspace(0, 1, 60)[:, None]; q = K + np.array(a) * (1 - w) ** 2 + 2 * w * (1 - w) * np.array(c); q = K + (q - K); p.stroke(q[:56], 6, OCHRE, beat(3 + i), beat(6 + i) + .1, dash=(34, 24), k=.85)
    f = hills(5, 700, 6800, 4700); cx, cy = K + [900, -650]
    p.contours((cx - 1500, cy - 900, cx + 1500, cy + 950), f, 15, 4.2, SEPIA, beat(5), beat(10.5), lambda x, y: ((x - cx) * .8 + (y - cy) * -.3) / 2600 + .5, lambda x, y: smooth(1.5 - 1.5 * np.hypot((x - cx) / 1350, (y - cy) / 820)), k=.75)
    p.stroke([K + 74 * np.array([np.cos(a) * 1.12, np.sin(a) * (.95 + .03 * a / 6)]) + [0, a * 1.2] for a in np.linspace(-2.2, 4.75, 90)], 9, RED, beat(7), beat(8), k=.88, press=lambda x: .95 + .5 * np.sin(np.pi * x))
    return p, [(0, *(K + [20, 20]), 640, -20, 12), (.50, *(K + [10, 30]), 690, -19, 12), (.80, *(K + [120, 130]), 2350, -12, 14), (1.33, *(K + [260, 120]), 2850, -7, 16), (2.8, *(K + [330, -60]), 3250, -1, 18), (4.4, *(K + [430, -210]), 3750, 5, 20)], [(0, 60), (.50, 44), (.82, 12), (1.25, 0), (4.4, 0)], 110, []
def two():
    "The college, engraved where an old chart would have a ship."
    p = Plate(6600, 4400, 27, (224, 213, 189)); m = onpaper(1500, 2500, 22, (226, 217, 196), chart('hyd', (3000, 1500, 3940, 3060), 1.6)); frame(m, 5); p.sheet(m.base, 640, 2700, 1500, 3, 11)
    m = onpaper(1700, 2700, 23, (226, 217, 196), chart('madras', (2500, 1500, 3560, 3180), 1.6)); frame(m, 5); p.sheet(m.base, 6050, 2350, 1700, -7, 11)
    p.fold(0, 1180, 6600, 1270, .6); X, Y = 3420, 1870; t = CUT[1]
    e, h = art('college_edge')[..., 0], art('college_hatch')[..., 0]; col = rgb(62, 52, 66)
    for a, t0, sp, k in ((e, t - .10, .55, .95), (h, t + .16, .85, .92)):
        b, x, y = p.place(a[..., None].repeat(3, 2), X, Y, 2350, -1.2); b = 1 - b[..., 0]; hh, ww = b.shape; yy, xx = np.mgrid[:hh, :ww].astype(f32); u, v = xx / ww - .47, yy / hh - .62
        T = t0 + sp * (np.hypot(u * 1.9, v * 1.1) + .16 * noise(ww, hh, 130 * Q, 7, 4)); p.inks.append(Ink(x, y, b * k * (1 - .2 * np.clip(noise(ww, hh, 60 * Q, 8, 4), 0, 1)), T, .16, col))
    p.stroke([[X - 1500, Y + 505], [X + 1650, Y + 470]], 2.6, INK, t, t + .7, k=.5); p.stroke([[X + 80, Y - 900], [X + 100, Y + 1250]], 2.6, INK, t, t + .9, k=.4)
    p.text('KANDLAKOYA', X, Y + 640, 150, 'marc', INK, beat(12), step=beat(1) - beat(.5), space=92, anchor='m', soft=.16, slant=-.0, angle=-.7)
    p.text('CMR COLLEGE OF ENGINEERING & TECHNOLOGY, HYDERABAD', X, Y + 760, 44, 'body', INK, beat(15), step=.012, space=9, anchor='m', soft=.2, angle=-.7, k=.85)
    f = hills(8, 760, 6600, 4400); p.contours((900, 900, 3300, 3700), f, 17, 5, SEPIA, t - .1, beat(17), lambda x, y: (x - 1100) / 2000, lambda x, y: smooth((x - 1150) / 300) * smooth((2950 - x + 260 * np.sin(y / 330)) / 500) * smooth((y - 1000) / 500) * smooth((3600 - y) / 500) * (1 - smooth(1.7 - np.hypot((x - X) / 1150, (y - Y - 80) / 560))), k=.72)
    p.contours((4300, 600, 5800, 3500), hills(9, 620, 6600, 4400), 14, 4.2, SEPIA, beat(13), beat(18), lambda x, y: (5500 - x) / 1300, lambda x, y: smooth((x - 4750) / 300) * smooth((y - 700) / 400) * smooth((3400 - y) / 500) * smooth((5700 - x) / 300), k=.5)
    return p, [(t - .3, X - 300, Y + 190, 3000, -5, 22), (t + .9, X - 210, Y + 200, 3230, -2.6, 21), (7.2, X + 20, Y + 215, 3700, 1.6, 19)], [(0, 0), (9, 0)], 130, []
STORY = """KANDLAKOYA, HYDERABAD. CMR College of Engineering & Technology held CMR Hackfest 3.0 on its campus on the ninth and tenth of January 2026. The clock was set at thirty-six hours. Teams of three to six engineering students were invited, from any branch and any college. | Ready-made projects were not allowed. Teams could bring components only, and had to build everything before the clock ran out. | The prize pool stood at up to two lakh rupees, with one lakh for the winner. A jury from industry and from academic life was to judge the work. | The next chapter, CMR Hackfest 4.0, opens on the eighth of January 2027."""
def column(p, words, x, y, w, size, lead):
    "Sets a justified column of small print."
    z = 3; f = ImageFont.truetype('fonts/body.ttf', max(int(size * Q * z), 6)); W_, lines = w * Q * z, []
    for par in words.split('|'):
        cur = []; par = par.split()
        for i, c in enumerate(par):
            if f.getlength(' '.join(cur + [c])) + (size * Q * z if not lines or lines[-1][1] else 0) > W_: lines.append((cur, False)); cur = [c]
            else: cur.append(c)
        lines.append((cur, True))
    h = int(lead * Q * z * (len(lines) + 1)); im = Image.new('L', (int(W_) + 8, h)); d = ImageDraw.Draw(im); start = True
    for i, (c, last) in enumerate(lines):
        ind = size * Q * z if start else 0; free = W_ - ind - sum(f.getlength(v) for v in c); gap = f.getlength(' ') if last or len(c) < 2 else free / (len(c) - 1); u = ind
        for v in c: d.text((u, (i + 1) * lead * Q * z), v, 255, f, anchor='ls'); u += f.getlength(v) + gap
        start = last
    a = cv2.resize(blur(np.asarray(im).astype(f32) / 255, 1.), None, fx=1 / z, fy=1 / z, interpolation=cv2.INTER_AREA); X, Y = round(x * Q), round(y * Q); a = a[:p.h - Y, :p.w - X]; hh, ww = a.shape
    p.base[Y:Y + hh, X:X + ww] *= 1 - (np.clip(a * 1.15, 0, 1) * (.92 - .25 * np.clip(noise(ww, hh, 50 * Q, 3, 4), 0, 1)))[..., None] * (1 - rgb(44, 42, 48)); return len(lines) * lead
def rule(p, x0, y, x1, w): p.base[round(y * Q):max(round((y + w) * Q), round(y * Q) + 1), round(x0 * Q):round(x1 * Q)] *= .3
def clip30():
    "A clipping about Hackfest 3.0, under the marks of the college and its 25 years."
    p = Plate(6900, 4700, 31, (222, 211, 187)); m = onpaper(1700, 3000, 32, (224, 214, 192), 1 - .75 * (1 - chart('hyd', (3300, 1900, 4360, 3770), 1.6))); p.sheet(m.base, 700, 2900, 1700, 4, 10)
    c = Plate(3500, 2320, 33, (229, 220, 197)); k = rgb(38, 35, 38); rule(c, 60, 50, 3440, 7); rule(c, 60, 64, 3440, 2.5); c.text('HYDERABAD, JANUARY 9 & 10, 2026', 70, 120, 44, 'bodyb', k, space=2); c.text('NATIONAL LEVEL HACKATHON', 3430, 120, 44, 'bodyb', k, space=2, anchor='r'); rule(c, 60, 142, 3440, 2.5)
    w = c.measure('Thirty-Six Hours: CMR Hackfest 3.0', 236, 'head'); c.text('Thirty-Six Hours: CMR Hackfest 3.0', 1750, 352, 236 * 3350 / w, 'head', k, anchor='m', worn=.3); rule(c, 60, 432, 3440, 3)
    for i, l in enumerate(('Students Build Against', 'The Clock At', 'Kandlakoya')): c.text(l, 560, 520 + i * 70, 62, 'bodyb', k, anchor='m')
    rule(c, 420, 700, 700, 3); n = column(c, STORY, 80, 720, 960, 40, 48.5); print('column', n)
    s = art('stage'); s = s[round(.09 * s.shape[0]):round(.795 * s.shape[0])]; q = 2300 * Q / s.shape[1]; s = cv2.resize(s, None, fx=q, fy=q, interpolation=cv2.INTER_AREA if q < 1 else cv2.INTER_CUBIC); y0, x0 = round(500 * Q), round(1130 * Q); s = s[:c.h - y0, :c.w - x0]; c.base[y0:y0 + s.shape[0], x0:x0 + s.shape[1]] = np.clip(c.base[y0:y0 + s.shape[0], x0:x0 + s.shape[1]] * (s * .97 + .03), 0, 1)
    c.text('On stage at CMR Hackfest 3.0.', 1130, 1490, 46, 'ital', k); c.text('The screen: 36 hours, national level, a prize pool of two lakh rupees.', 1130, 1552, 46, 'ital', k)
    c.fold(1750, 0, 1770, 2320, .35); p.sheet(c.base, 3800, 2690, 3500, 2.2, 13, .4, .12); t = CUT[3]
    p.stroke([[1300, 330], [6900, 130]], 7, INK, 0, .1, k=.6); p.stroke([[1300, 372], [6900, 172]], 2.5, INK, 0, .1, k=.6)
    stamp(p, 'logo_25', 3060, 960, 860, 2.6, beat(31) - .05, .84); stamp(p, 'logo_college', 4530, 905, 790, 2.4, beat(33), .80, seed=6)
    f = hills(14, 700, 6900, 4700); p.contours((300, 300, 3700, 3300), f, 18, 5, SEPIA, t, beat(38), lambda x, y: (x - 300) / 2600 * .7 + (y - 300) / 3000 * .3, lambda x, y: smooth((2700 - x + 300 * np.sin(y / 400)) / 700) * smooth((x - 400) / 400) * smooth((3000 - y) / 700), k=.62)
    return p, [(t - .2, 3560, 1700, 4150, 6.0, 32), (beat(35), 3680, 1760, 4180, 4.2, 32), (CUT[4] + .3, 3800, 1850, 4080, 2.8, 31)], [(0, 0), (60, 0)], 50, []
def hall30():
    "The hall of Hackfest 3.0, and the mark of CEER."
    p = Plate(7000, 4700, 41, (218, 206, 181)); t = CUT[4]; g = art('hall'); g = (g ** 1.35)[round(.10 * g.shape[0]):round(.93 * g.shape[0])]; q = 2350 * Q / g.shape[1]; g = cv2.resize(g, None, fx=q, fy=q, interpolation=cv2.INTER_AREA if q < 1 else cv2.INTER_CUBIC)
    m = Plate(2470, g.shape[0] / Q + 120, 42, (226, 216, 194)); a, b = round(60 * Q), round(60 * Q); g = g[:m.h - 2 * a, :m.w - 2 * b]; m.base[a:a + g.shape[0], b:b + g.shape[1]] *= g; p.sheet(m.base, 2350, 2350, 2470, 3.2, 13, .42, .12); p.shade = (2350, 2400)
    m2 = onpaper(1500, 2600, 43, (222, 211, 188), 1 - .7 * (1 - chart('oro', (1500, 1500, 2250, 2800), 2.))); p.sheet(m2.base, 6300, 2300, 1500, -4, 11)
    stamp(p, 'logo_ceer', 4500, 2140, 1330, -2, beat(40) + .02, .82, seed=8)
    f = hills(19, 760, 7000, 4700); p.contours((800, 200, 5600, 1900), f, 17, 5, rgb(140, 84, 50), t - .1, beat(47), lambda x, y: (x - 800) / 4300, lambda x, y: smooth((1750 - y + 200 * np.sin(x / 500)) / 600) * smooth((y - 250) / 300), k=.6)
    # the headline: the paper showing through the picture
    z = Plate(7000, 4700, 41); z.base[:] = 1; z.inks = []
    for i, l in enumerate(('One Hall', 'One Campus', 'Prizes Up To Two Lakh')): z.text(l, 2350 + i * 10, 2230 + i * 190, 178, 'head', np.zeros(3, f32), beat(41 + i), anchor='m', angle=-3.2, k=1., worn=.18, soft=.18)
    p.light = z.inks
    return p, [(t - .2, 3130, 2330, 4250, -4.6, 28), (t + 1.6, 3190, 2320, 4150, -3.0, 27), (CUT[5] + .3, 3330, 2300, 3900, 0, 26)], [(0, 0), (60, 0)], 50, []
def photo(p, name, cx, cy, width, angle, border=55, seed=60, tint=(231, 223, 205), lift=13):
    "A printed photo with its white edge, glued on. Returns its height."
    g = art(name); q = (width - 2 * border) * Q / g.shape[1]; g = cv2.resize(g, None, fx=q, fy=q, interpolation=cv2.INTER_AREA if q < 1 else cv2.INTER_CUBIC); m = Plate(width, g.shape[0] / Q + 2 * border, seed, tint); a = round(border * Q); g = g[:m.h - 2 * a, :m.w - 2 * a]; m.base[a:a + g.shape[0], a:a + g.shape[1]] *= np.clip(g, 0, 1); p.sheet(m.base, cx, cy, width, angle, lift, .42, .12); return m.h / Q
def light(p, lines, seed=41):
    "Pale headline on a photo: (words, x, y, size, when, angle)."
    z = Plate(p.w / Q, p.h / Q, seed); z.base[:] = 1; z.inks = []
    for w, x, y, size, t, ang in lines: z.text(w, x, y, size, 'head', np.zeros(3, f32), t, anchor='m', angle=ang, k=1., worn=.18, soft=.18)
    p.light = z.inks
def two20():
    "Hackfest 2.0: the teams at work, the rangoli, the lamp. Photos from the college's own report."
    p = Plate(7600, 4700, 71, (221, 210, 186)); t = CUT[2]
    m = onpaper(1500, 2300, 72, (224, 214, 192), 1 - .7 * (1 - chart('hyd', (3300, 900, 4200, 2300), 1.6))); p.sheet(m.base, 640, 3300, 1500, 4, 10); p.fold(0, 3560, 7600, 3480, .5)
    photo(p, 'two_lamp', 5480, 1480, 1560, 3.5, seed=73); photo(p, 'two_rangoli', 5560, 2700, 1660, -3, seed=74); photo(p, 'two_work', 3200, 2280, 2620, 1.6, seed=75)
    k = rgb(38, 35, 38); p.text('CMR Hackfest 2.0', 3150, 1290, 270, 'head', k, beat(19) + .02, step=.03, anchor='m', angle=-1.6, worn=.3); p.text('31 JANUARY & 1 FEBRUARY 2025', 3160, 1450, 82, 'bodyb', k, beat(22), step=.012, space=10, anchor='m', angle=-1.6)
    p.stroke([[1950, 1530], [4400, 1462]], 5, k, beat(22), beat(24), k=.8)
    f = hills(27, 720, 7600, 4700); p.contours((600, 200, 6900, 4300), f, 16, 5, SEPIA, t, beat(29), lambda x, y: (x - 700) / 5800, lambda x, y: smooth((np.abs(y - 2250) - 1000) / 350), k=.55)
    light(p, [('110 Teams, 507 Students', 3230, 2640, 172, beat(25), -1.6)])
    return p, [(t - .3, 2950, 1880, 3500, -5, 27), (beat(25), 3500, 2010, 4000, -2, 28), (CUT[3] + .3, 3930, 2080, 4300, 1.5, 27)], [(0, 0), (60, 0)], 60, []
def rise40():
    "The launch: balloons carry the name up."
    p = Plate(6800, 5200, 81, (223, 213, 190)); t = CUT[5]; h = photo(p, 'launch_rise', 3300, 2850, 3000, -1.8, seed=82); k = rgb(38, 35, 38)
    p.text('CMR Hackfest 4.0 Takes Off', 3270, 1470, 236, 'head', k, beat(49) + .02, step=.024, anchor='m', angle=1.8, worn=.3); p.text('THE BANNER LAUNCH, 14 DECEMBER 2026', 3280, 1620, 78, 'bodyb', k, beat(52), step=.012, space=9, anchor='m', angle=1.8)
    f = hills(33, 700, 6800, 5200); p.contours((300, 500, 6500, 4900), f, 16, 5, SEPIA, t, beat(57), lambda x, y: (4900 - y) / 4200, lambda x, y: smooth((np.abs(x - 3300) - 1650) / 260), k=.6)
    return p, [(t - .3, 3300, 2980, 3000, 6, 30), (beat(52), 3300, 2520, 3500, 3, 30), (CUT[6] + .3, 3300, 2280, 3850, -1.5, 27)], [(0, 0), (60, 0)], 70, []
def banner40():
    "The banner on the building; the camera climbs it."
    p = Plate(7000, 5600, 91, (220, 209, 186)); t = CUT[6]; photo(p, 'launch_banner', 4500, 2850, 1900, 2.2, seed=92); photo(p, 'launch_all', 2420, 3050, 2250, -2.4, seed=93)
    k = rgb(38, 35, 38); p.text('The Banner', 2380, 1590, 250, 'head', k, beat(59), step=.03, anchor='m', angle=2.4, worn=.3); p.text('Goes Up', 2370, 1870, 250, 'head', k, beat(61), step=.03, anchor='m', angle=2.4, worn=.3)
    f = hills(39, 740, 7000, 5600); p.contours((300, 500, 6800, 5200), f, 16, 5, SEPIA, t, beat(66), lambda x, y: (x - 300) / 6300, lambda x, y: smooth((np.abs(y - 2850) - 1250) / 300), k=.55)
    return p, [(t - .3, 3300, 2960, 3500, -4, 30), (beat(61), 3420, 2660, 3800, -1.5, 30), (CUT[7] + .3, 3640, 2420, 3700, 2.5, 28)], [(0, 0), (60, 0)], 70, []
def team40():
    "The team under the banner, in the confetti; the days of the fest."
    p = Plate(6600, 4700, 101, (223, 213, 190)); t = CUT[7]; photo(p, 'launch_team', 3300, 2350, 3500, 1.2, seed=102)
    f = hills(45, 700, 6600, 4700); p.contours((200, 200, 6400, 4500), f, 16, 5, SEPIA, t, beat(74), lambda x, y: (x - 200) / 6200, lambda x, y: smooth((np.maximum(np.abs(x - 3300) - 1750, (np.abs(y - 2350) - 1250) * 1.2)) / 260), k=.6)
    light(p, [('8 & 9 January 2027', 3290, 3490, 230, beat(70), -1.2)])
    return p, [(t - .3, 3250, 2500, 3300, -3, 26), (CUT[8] + .3, 3330, 2480, 4100, 2, 26)], [(0, 0), (60, 0)], 70, []
def spline(P, n=26):
    P = np.array(P, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]; k = [0]
        for u, v in ((a, b), (b, c), (c, d)): k.append(k[-1] + max(np.linalg.norm(v - u), 1e-4) ** .5)
        for t in np.linspace(k[1], k[2], n, endpoint=False):
            A1 = (k[1] - t) / k[1] * a + t / k[1] * b; A2 = (k[2] - t) / (k[2] - k[1]) * b + (t - k[1]) / (k[2] - k[1]) * c; A3 = (k[3] - t) / (k[3] - k[2]) * c + (t - k[2]) / (k[3] - k[2]) * d
            B1 = (k[2] - t) / k[2] * A1 + t / k[2] * A2; B2 = (k[3] - t) / (k[3] - k[1]) * A2 + (t - k[1]) / (k[3] - k[1]) * A3; o.append((k[2] - t) / (k[2] - k[1]) * B1 + (t - k[1]) / (k[2] - k[1]) * B2)
    return np.array(o)
PEN = [   # C M R by hand: every list is one movement of the pen, x to the right and y down, a capital is 1 high
    [[(.66, .30), (.71, .15), (.60, .02), (.40, .05), (.18, .28), (.07, .58), (.12, .86), (.32, .99), (.56, .90), (.76, .66)]],
    [[(.84, .97), (.95, .72), (1.08, .34), (1.17, .06)], [(1.17, .06), (1.18, .36), (1.17, .70), (1.18, .96)], [(1.18, .96), (1.29, .60), (1.43, .24), (1.54, .03)], [(1.54, .03), (1.54, .40), (1.55, .78), (1.62, .97), (1.76, .90), (1.88, .70)]],
    [[(2.10, .10), (2.09, .42), (2.05, .76), (1.97, 1.00)], [(1.88, .30), (1.98, .10), (2.22, -.02), (2.48, .05), (2.54, .24), (2.40, .42), (2.18, .50), (2.10, .53)], [(2.10, .53), (2.26, .60), (2.40, .80), (2.58, .98), (2.80, .93), (3.02, .72)]]]
def five():
    "CMR by hand, then the title."
    p = Plate(5600, 3900, 51, (221, 210, 186)); X, Y = 2800, 1950; w = 470; x0 = X - 1095; base = Y + 118
    # the mark of Hackfest is the H of the word: [H]ACKFEST 4.0
    hw = 372; hh = hw * 2243 / 2400; stamp(p, 'logo_hack', x0 + 20, base - hh / 2 + 3, hw, 0, beat(82) + .05, .95, .14, soft=.3); L = x0 + 20 + hw / 2 - 8
    a = p.text('ACKFEST', L, base, 326, 'flare', INK, beat(82) + .12, step=.075, space=10, soft=.34, bleed=.26, worn=.15, grain=5, k=.96, widen=1.16, slant=.05)
    b = p.text('4.0', L + a + 140, base, 326, 'flare', RED, beat(84), step=.075, space=8, soft=.3, bleed=.26, worn=.14, grain=5, k=.95, widen=1.16, slant=.05); print('title from', x0 - 240, 'to', L + a + 140 + b)
    s = 270; o = np.array([L + 60, Y - 430]); T0, T1 = CUT[8] + .02, CUT[9] - .12; strokes = [spline(q) for c in PEN for q in c]; ln = [np.hypot(*np.diff(q, axis=0).T).sum() + .12 for q in strokes]; tt = T0 + (T1 - T0) * np.r_[0, np.cumsum(ln)] / sum(ln); r = np.array([[np.cos(.10), np.sin(.10)], [-np.sin(.10), np.cos(.10)]])
    for i, q in enumerate(strokes): q = np.c_[q[:, 0] - .16 * (q[:, 1] - 1) , q[:, 1]] @ r.T; p.stroke(q * s + o, 13.5, BLUE, tt[i], tt[i + 1] - .02, soft=.03, k=.93, rough=.3, press=lambda x: .82 + .3 * np.sin(np.pi * x) ** 2, seed=i + 1)
    c = np.array([L + a + 140 + b / 2 + 14, base - 106]); p.stroke([c + [np.cos(v) * (b * .5 + 88 + 4 * v), np.sin(v) * (200 + 5 * v)] for v in np.linspace(-2.5, 4.35, 140)], 7, RED, beat(86), beat(88), k=.72, rough=.7, press=lambda x: .7 + .5 * np.sin(np.pi * x))
    n = hills(23, 620, 5600, 3900); e = lambda x, y: (np.abs((x - X) / 2050) ** 2.6 + np.abs((y - Y) / 1080) ** 2.6) ** (1 / 2.6); f = lambda x, y: e(x, y) * 1.12 + .34 * n(x, y) * smooth(e(x, y) * 1.5 - .75)
    p.contours((0, 0, 5600, 3900), f, 16, 5.2, SEPIA, CUT[8] - .3, beat(89), lambda x, y: (np.arctan2(y - Y, x - X) + np.pi) / 6.3, lambda x, y: smooth((np.minimum(f(x, y), e(x, y) * 1.35) - .80) / .09), k=.62, soft=.3)
    q = o + np.array([330, 60]); return p, None, [(0, 0), (60, 0)], 60, [], q, X + 0, Y
def hand(): r = five(); q, X, Y = r[5:]; t = CUT[8]; return r[0], [(t - .3, q[0] + 60, q[1] + 90, 1500, 13, 12), (CUT[9] + .3, q[0] + 40, q[1] + 70, 1390, 6, 10)], r[2], 90, []
def title(): r = five(); X, Y = r[6:]; t = CUT[9]; return r[0], [(t - .2, X + 25, Y - 30, 3560, 0, 0), (t + 1.6, X + 25, Y - 30, 3700, 0, 0), (CUT[10] + .3, X + 25, Y - 30, 3900, 0, 0)], r[2], 0, []
SHOTS = [one, two, two20, clip30, hall30, rise40, banner40, team40, hand, title]
@functools.lru_cache(1)
def scene(i):
    p, keys, fk, power, layers = SHOTS[i](); k = np.array(keys, float); k[:, 3] = np.log(k[:, 3]); fk = np.array(fk, float); return p, PchipInterpolator(k[:, 0], k[:, 1:]), PchipInterpolator(fk[:, 0], fk[:, 1]), power, layers
yy, xx = np.mgrid[:H, :W].astype(f32); uu, vv = xx / W - .5, (yy - H / 2) / W
VIG = 1 - .55 * np.clip(uu ** 2 + (vv * 1.25) ** 2, 0, 1); GLOW = np.exp(-(((uu + .22) / .42) ** 2 + ((vv + .16) / .30) ** 2))
def look(i, t):
    p, cam, fk, power, layers = scene(i); cv2.setNumThreads(1); s = p.at(t)
    if hasattr(p, 'light'):
        for l in p.light:
            c = l.cover(t)
            if c.max() > 0: h, w = c.shape; s = s.copy() if s is p.base else s; q = s[l.y:l.y + h, l.x:l.x + w] * (1 - .62 * np.clip(blur(c, 26 * Q) * 1.5, 0, 1))[..., None]; s[l.y:l.y + h, l.x:l.x + w] = q + (rgb(232, 222, 200) - q) * c[..., None]
    def cams(u): x, y, sp, a, b = cam(u); return x, y, np.exp(sp), a, b
    M0, M1 = view(*cams(t - .008))[0], view(*cams(t + .008))[0]; c = np.array([[0, 0, 1], [W, 0, 1], [0, H, 1], [W, H, 1.]]).T; d = M1 @ np.linalg.inv(M0) @ c; mv = np.abs(d[:2] / d[2] - c[:2]).max() / Q; n = 1 if mv < 7 else min(9, int(mv / 7) + 2); o = 0
    for u in (np.linspace(t - .008, t + .008, n) if n > 1 else [t]):
        M, C = view(*cams(u)); f = np.clip(shoot(s, M), 0, 1)
        for a, x, y, ang, z, k, _ in layers:
            k = float(k(t))
            if k <= 0: continue
            MM, _c = view(*cams(u), z); h, w = a.shape[:2]; r = cv2.getRotationMatrix2D((w / 2, h / 2), -ang, 1); r[0, 2] += x * Q - w / 2; r[1, 2] += y * Q - h / 2
            m = cv2.warpPerspective(blur(a, .3), MM @ np.vstack([r, [0, 0, 1]]), (W, H), flags=cv2.INTER_LINEAR, borderValue=(1, 1, 1)); f = f * (1 - k * (1 - m))
        o = o + f / n
    return focus(o.astype(f32), C, .12, power, float(fk(t)))
def picture(n):
    t = (n + .0) / FPS; i = next((j for j in range(10) if t < CUT[j + 1] - 1e-6), None)
    if i is None: return np.zeros((H, W, 3), np.uint8)
    o = look(i, t); g = VIG * (1 + .035 * np.sin(t * .9 + .4) * GLOW + .03 * GLOW); o = o * g[..., None]
    b = cv2.resize(o, (W // 8, H // 8), interpolation=cv2.INTER_AREA); b = cv2.resize(cv2.GaussianBlur(b, (0, 0), 30 * Q), (W, H), interpolation=cv2.INTER_LINEAR); o = o * .90 + b * .115          # the softness of an old lens
    o = np.clip(o, 0, 1); o = o + .055 * (o - .5) * (1 - np.abs(2 * o - 1)) * 2; o = o * np.array([.955, .99, 1.01], f32)
    r = np.random.default_rng(n); s = r.normal(0, 1, (H, W)).astype(f32); s = cv2.GaussianBlur(s, (0, 0), max(1.1 * Q, .35)) * max(1.1 * Q, .35) * 3.545; o = o + (.0095 * s * (.6 + .8 * (1 - o.mean(2))))[..., None]
    return (np.clip(o, 0, 1) * 255 + r.random((H, W, 1)).astype(f32)).clip(0, 255).astype(np.uint8)
if __name__ == '__main__':
    out, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); st = int(sys.argv[4]) if len(sys.argv) > 4 else 1; os.makedirs(out, exist_ok=True)
    for n in range(a, b, st):
        f = f'{out}/{n:05d}.png'
        if not os.path.exists(f): cv2.imwrite(f + '.tmp.png', picture(n), [16, 3]); os.replace(f + '.tmp.png', f)
