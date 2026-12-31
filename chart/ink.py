"""Paper, ink and the camera. Lengths are in units of a 3840 wide picture; Q is the size everything is really drawn at."""
import os, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
Q = float(os.environ.get('Q', 1)); W, H = 2 * round(1920 * Q), 2 * round(1083 * Q); f32 = np.float32
def rgb(r, g, b): return np.array([b, g, r], f32) / 255
def smooth(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def blur(a, s): return cv2.GaussianBlur(a, (0, 0), s) if s > .25 else a
def noise(w, h, size, seed, octaves=4, fall=.5):
    "Soft random hills, about -1 to 1; size: the width of the largest."
    r = np.random.default_rng(seed); o = np.zeros((h, w), f32); k = 1.; t = 0
    for i in range(octaves):
        s = size / 2 ** i
        if s < 1.5: break
        # the grid belongs to the paper and not to the pixels, so that a draft shows the same hills
        n = r.normal(0, 1, (int(6200 / (size / Q / 2 ** i)) + 6, int(9000 / (size / Q / 2 ** i)) + 6)).astype(f32)
        M = np.array([[1 / s, 0, 1.5], [0, 1 / s, 1.5]], f32); o += k * cv2.warpAffine(n, M, (w, h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT); t += k * k; k *= fall
    return o / t ** .5

class Ink:
    "Something that appears: cover (0..1), the moment of every pixel, how long the ink takes to come, its colour."
    def __init__(s, x, y, a, T, soft, colour, out=None): s.x, s.y, s.a, s.T, s.soft, s.out = x, y, a.astype(f32), None if T is None else T.astype(f32), soft, out; s.colour = colour if colour.ndim == 3 else colour.reshape(1, 1, 3)
    def cover(s, t):
        a = s.a
        if s.T is not None: a = a * np.clip((t - s.T) / s.soft, 0, 1)
        if s.out: a = a * float(1 - smooth((t - s.out[0]) / (s.out[1] - s.out[0])))
        return a

class Plate:
    def __init__(s, w, h, seed, tint=(222, 212, 190)):
        s.w, s.h = round(w * Q), round(h * Q); r = np.random.default_rng(seed)
        big, mid, fine = noise(s.w, s.h, 2600 * Q, seed, 4, .6), noise(s.w, s.h, 420 * Q, seed + 1, 5, .62), r.normal(0, 1, (s.h, s.w)).astype(f32)
        fibre = blur(cv2.GaussianBlur(fine, (0, 0), sigmaX=max(3.2 * Q, .3), sigmaY=max(.8 * Q, .3)), 0) * (3.2 * .8 * 4 * np.pi) ** .5 * max(Q, .3)
        cloth = cv2.GaussianBlur(np.random.default_rng(seed + 5).normal(0, 1, (s.h, s.w)).astype(f32), (0, 0), sigmaX=max(.9 * Q, .3), sigmaY=max(4 * Q, .3)) * (3.6 * 4 * np.pi) ** .5 * max(Q, .3)
        v = 1 + .020 * big + .013 * mid + .011 * fibre + .011 * cloth
        s.base = np.clip(rgb(*tint) * v[..., None] * (1 + np.array([-.020, -.004, .008], f32) * (big + .5 * mid)[..., None]), 0, 1)
        sp = np.clip(noise(s.w, s.h, 46 * Q, seed + 2, 2) - 2.55, 0, 1); s.mult(1 - sp[..., None] * np.array([.55, .42, .3], f32))       # foxing
        st = np.clip(1 - np.abs(noise(s.w, s.h, 1500 * Q, seed + 3, 3)) * 14, 0, 1) * np.clip(noise(s.w, s.h, 1100 * Q, seed + 4, 2), 0, 1); s.mult(1 - st[..., None] * np.array([.075, .055, .035], f32))   # tide marks
        s.inks = []
    def mult(s, m): s.base *= m
    def fold(s, x0, y0, x1, y1, k=1.):
        "A crease: light on one side and dark on the other."
        y, x = np.mgrid[:s.h, :s.w].astype(f32); L = np.hypot(x1 - x0, y1 - y0); d = ((x / Q - x0) * (y1 - y0) - (y / Q - y0) * (x1 - x0)) / L + 2.5 * noise(s.w, s.h, 300 * Q, int(x0 + y0), 3)
        s.mult((1 - k * (.20 * np.exp(-(d / 3.2) ** 2) + .06 * np.exp(-np.abs(d - 10) / 60) * (d > 0) - .05 * np.exp(-np.abs(d + 6) / 24) * (d < 0)))[..., None])
    def place(s, art, cx, cy, width, angle=0, border=1.):
        "Lays art on the sheet, its middle at cx, cy. Returns the layer and its corner (only the part it covers)."
        k = width * Q / art.shape[1]; a = cv2.resize(art, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC); h, w = a.shape[:2]
        M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1); c, n = abs(M[0, 0]), abs(M[0, 1]); nw, nh = int(h * n + w * c) + 4, int(h * c + w * n) + 4; M[0, 2] += nw / 2 - w / 2; M[1, 2] += nh / 2 - h / 2
        b = cv2.warpAffine(a, M, (nw, nh), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(border,) * 4); x, y = round(cx * Q - nw / 2), round(cy * Q - nh / 2)
        x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + nw, s.w), min(y + nh, s.h); return np.clip(b[y0 - y:y1 - y, x0 - x:x1 - x], 0, 1), x0, y0
    def print(s, art, cx, cy, width, angle=0, k=1., worn=0., seed=9):
        "Prints art for good: the light left by the ink multiplies the paper. worn: how much has rubbed off."
        b, x, y = s.place(art if art.ndim == 3 else art[..., None].repeat(3, 2), cx, cy, width, angle); h, w = b.shape[:2]
        m = k * (1 - worn * np.clip(.5 + .8 * noise(w, h, 90 * Q, seed, 5, .7), 0, 1))[..., None]; s.base[y:y + h, x:x + w] *= 1 - (1 - b) * m
    def sheet(s, art, cx, cy, width, angle=0, lift=14, dark=.42, rim=.0):
        "Glues another piece of paper on, with its shadow."
        a4 = np.dstack([art, np.ones(art.shape[:2], f32)]); b, x, y = s.place(a4, cx, cy, width, angle, 0.); h, w = b.shape[:2]; m = b[..., 3]
        sh = np.zeros((s.h, s.w), f32); sh[y:y + h, x:x + w] = m; sh = blur(np.roll(sh, (round(lift * .7 * Q), round(lift * .5 * Q)), (0, 1)), lift * Q); s.mult(1 - dark * sh[..., None])
        e = np.clip(m - cv2.erode(m, np.ones((3, 3))), 0, 1) * rim; s.base[y:y + h, x:x + w] = s.base[y:y + h, x:x + w] * (1 - m[..., None]) + b[..., :3] * (1 - e)[..., None] * m[..., None]
    def at(s, t):
        o = s.base
        for i in s.inks:
            c = i.cover(t)
            if c.max() <= 0: continue
            if o is s.base: o = s.base.copy()
            h, w = c.shape; o[i.y:i.y + h, i.x:i.x + w] *= 1 - c[..., None] * (1 - i.colour)
        return o
    # --- things that draw themselves
    def stroke(s, pts, width, colour, t0, t1, soft=.05, k=.9, rough=.35, dash=None, press=None, seed=1):
        "A pen or a pencil along points; it moves from t0 to t1."
        p = np.asarray(pts, f32); d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; n = max(int(d[-1] / 5), 2); q = np.linspace(0, d[-1], n); p = np.c_[np.interp(q, d, p[:, 0]), np.interp(q, d, p[:, 1])] * Q
        m = width * Q * 2 + 6; x0, y0 = np.floor(np.maximum(p.min(0) - m, 0)).astype(int); x1, y1 = np.ceil(np.minimum(p.max(0) + m, [s.w, s.h])).astype(int); w, h = x1 - x0, y1 - y0; z = 2
        a = np.zeros((h * z, w * z), np.uint8); T = np.full((h, w), 1e3, f32); pr = np.ones(n) if press is None else press(np.linspace(0, 1, n))
        F = lambda v: tuple(int(round(c)) for c in v)
        for i in range(n - 2, -1, -1):          # backwards, so that what was drawn first keeps its own moment
            cv2.line(T, F(p[i] - (x0, y0)), F(p[i + 1] - (x0, y0)), float(t0 + (t1 - t0) * i / (n - 1)), max(int(width * Q * 1.3 * pr[i]) + 4, 3))
        for i in range(n - 1):
            if dash and q[i] % (dash[0] + dash[1]) > dash[0]: continue
            cv2.line(a, F((p[i] - (x0, y0)) * z * 16), F((p[i + 1] - (x0, y0)) * z * 16), 255, max(round(width * Q * z * pr[i]), 1), cv2.LINE_AA, 4)
        a = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA).astype(f32) / 255; a *= min(1, width * Q * z) if width * Q * z < 1 else 1
        g = noise(w, h, max(9 * Q, 1.6), seed, 2); a = np.clip(a * (1 + rough * .5 * g) - rough * .18 * (g < -1), 0, 1) * k; s.inks.append(Ink(x0, y0, a, T, soft, colour))
    def measure(s, words, size, font, space=0, widen=1.): return (sum(ImageFont.truetype(f'fonts/{font}.ttf', 400).getlength(c) for c in words) * size / 400 + space * (len(words) - 1)) * widen
    def text(s, words, x, y, size, font, colour, t=None, step=0., space=0, soft=.25, k=.92, anchor='l', worn=.25, bleed=.12, seed=4, widen=1., slant=0., angle=0., grain=14):
        "Printed words. t: when (None: always there); step: later per letter. Returns the width."
        z = 3 if size * Q < 60 else 2; f = ImageFont.truetype(f'fonts/{font}.ttf', max(int(size * Q * z), 4)); pen = [0.]; sp = space * Q * z
        for c in words: pen.append(pen[-1] + f.getlength(c, features=['lnum']) + sp)
        w, h = int(pen[-1] - sp + size * Q * z * 1.2), int(size * Q * z * 1.7); a = Image.new('L', (w, h)); T = np.full((h, w), 0, f32); d = ImageDraw.Draw(a); o = size * Q * z * .5
        for i, c in enumerate(words):
            d.text((o + pen[i], h * .72), c, 255, f, anchor='ls', features=['lnum']); T[:, int(o + pen[i] - size * Q * z * .04):] = i * step
        a = np.asarray(a).astype(f32) / 255; tw = (pen[-1] - sp) / z / Q * widen; nx = 0 if anchor == 'l' else -tw / 2 if anchor == 'm' else -tw
        c_, s_ = np.cos(np.radians(angle)), np.sin(np.radians(angle)); A = np.array([[widen / z, -slant / z], [0, 1 / z]]); R = np.array([[c_, s_], [-s_, c_]]); L = R @ A
        box = np.array([[0, 0], [w, 0], [0, h], [w, h]]) - [o, h * .72]; q = box @ L.T; org = np.array([x * Q, y * Q]) + R @ [nx * Q, 0]
        x0, y0 = np.floor(org + q.min(0)).astype(int) - 1; x1, y1 = np.ceil(org + q.max(0)).astype(int) + 1; M = np.c_[L, org - (x0, y0) - L @ [o, h * .72]]
        if z > 1: a = blur(a, .42 * z)
        a = cv2.warpAffine(a, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR); T = cv2.warpAffine(T, M, (x1 - x0, y1 - y0), flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)
        X0, Y0 = max(x0, 0), max(y0, 0); a, T = a[Y0 - y0:s.h - y0, X0 - x0:s.w - x0], T[Y0 - y0:s.h - y0, X0 - x0:s.w - x0]; h, w = a.shape
        g = noise(w, h, max(grain * Q, 1.6), seed, 3, .7); a = np.clip(a * 1.08, 0, 1) * k * (1 - worn * np.clip(.35 + .5 * g, 0, 1))
        if t is None: s.base[Y0:Y0 + h, X0:X0 + w] *= 1 - a[..., None] * (1 - colour)
        else: s.inks.append(Ink(X0, Y0, a, t + T + bleed * (.5 + .5 * np.clip(noise(w, h, 60 * Q, seed + 1, 4, .7), -1, 1)), soft, colour))
        return tw
    def contours(s, box, field, levels, width, colour, t0, t1, along, mask, k=.62, soft=.12, seed=5):
        "Lines of equal height of field(x, y) (in units); drawn along a direction, each line at its own pace."
        x0, y0, x1, y1 = [round(v * Q) for v in box]; x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, s.w), min(y1, s.h); y, x = np.mgrid[y0:y1, x0:x1].astype(f32) / Q
        h = field(x, y).astype(f32) * levels; gx, gy = np.gradient(h, axis=1), np.gradient(h, axis=0); g = np.hypot(gx, gy) + 1e-6; n = np.round(h); d = np.abs(h - n) / g; r = np.random.default_rng(seed).random(400)[(n.astype(int)) % 400].astype(f32)
        wd = width * Q * (.75 + .5 * r); a = np.clip(wd / 2 + .5 - d, 0, 1) * np.minimum(wd, 1) * mask(x, y) * k * (.62 + .38 * r) * (1 + .22 * noise(x1 - x0, y1 - y0, 60 * Q, seed, 3))
        a *= np.clip(1.6 - g * 5.5, 0, 1); u = along(x, y); s.inks.append(Ink(x0, y0, np.clip(a, 0, 1), t0 + (t1 - t0) * (np.clip(u, 0, 1) * .72 + .28 * r), soft, colour))

# --- the camera: it looks at x, y; span: how much of the sheet fills the picture there; turn and tilt in degrees
F = 1.75
def view(x, y, span, turn, tilt, z=0.):
    c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn)); ct, st = np.cos(np.radians(tilt)), np.sin(np.radians(tilt)); D = F * span * Q; f = F * W
    P = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.]]) @ np.array([[1, 0, -x * Q], [0, 1, -y * Q], [0, 0, 1.]]); z = z * Q
    G = np.array([[1, 0, 0], [0, ct, -z * st], [0, -st, D - z * ct]]); return np.array([[f, 0, W / 2], [0, f, H / 2], [0, 0, 1.]]) @ G @ P, (D, st, ct, f)
def shoot(img, M, border=cv2.BORDER_REFLECT):
    "The sheet as the camera sees it; softened first as far as it is made smaller."
    I = np.linalg.inv(M); c = np.array([[0, 0, 1], [W, 0, 1], [0, H, 1], [W, H, 1.]]) @ I.T; c = c[:, :2] / c[:, 2:]; h, w = img.shape[:2]
    a, b = np.floor(np.clip(c.min(0) - 40, 0, [w - 8, h - 8])).astype(int), np.ceil(np.clip(c.max(0) + 40, 8, [w, h])).astype(int); p = I @ [W / 2, H / 2, 1]; p2 = I @ [W / 2 + 1, H / 2, 1]; k = np.hypot(*(p2[:2] / p2[2] - p[:2] / p[2]))
    o = img[a[1]:b[1], a[0]:b[0]]; o = blur(np.ascontiguousarray(o), .5 * max(k * k - 1, 0) ** .5) if k > 1.02 else np.ascontiguousarray(o)
    return cv2.warpPerspective(o, M @ np.array([[1, 0, a[0]], [0, 1, a[1]], [0, 0, 1.]]), (W, H), flags=cv2.INTER_CUBIC if k < 1.6 else cv2.INTER_LINEAR, borderMode=border)
def focus(img, cam, aim, power, more=0.):
    "Depth of field: aim is the height in the picture (-1 top, 1 bottom) that is sharp; more: out of focus everywhere, in units."
    D, st, ct, f = cam; v = (np.arange(H, dtype=f32) - H / 2) / f; zc = D / (1 + v * st / ct); z0 = D / (1 + aim * (H / 2 / f) * st / ct)
    c = (np.abs(1 - z0 / zc) * power + more) * Q; r = [0.] + [1.2 * 1.9 ** i * max(Q, .3) for i in range(12)]; r = r[:max(2, int(np.searchsorted(r, c.max())) + 1)]; o = np.zeros_like(img); L = img ** 2
    for i, s in enumerate(r):
        w = np.interp(c, r, np.eye(len(r))[i]).astype(f32)
        if w.max() <= 0: continue
        if s == 0: b = L
        else:
            d = 1 if s < 5 else 4 if s < 30 else 8; b = L if d == 1 else cv2.resize(L, (W // d, H // d), interpolation=cv2.INTER_AREA); b = cv2.GaussianBlur(b, (0, 0), s / d, borderType=cv2.BORDER_REFLECT); b = b if d == 1 else cv2.resize(b, (W, H), interpolation=cv2.INTER_CUBIC)
        o += b * w[:, None, None]
    return np.clip(o, 0, 1) ** .5
