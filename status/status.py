"""Wide title for a phone status: letters that keep changing their type on the beat until the name stands.

python3 status.py FONTS SONG OUT.mp4 [--still S,S,…] [--quality 14]
FONTS: folder with npm packages @fontsource/… (see package.json); SONG: the music (kept out of this repository).
"""
import argparse, math, random, subprocess
from functools import lru_cache
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

cv2.setNumThreads(0)               # Threads of OpenCV do not survive the start of the helpers below
W, H, RATE, LONG = 2560, 1056, 30, 21.8
NARROW = .6
FIRST, TICK = .945, 5 / 18          # First hit of the music and its steady tick; two ticks are a beat, six a bar
def tick(k): return FIRST + k * TICK
LAST, CUT = 48, 60                  # Ticks on which the last letter locks (big hit) and the picture goes black
RUN = 15                            # From here the ticking can be heard: letters change on the ticks between beats too
BIG = {24: 1., 30: .45, 48: 1.05}   # Loud hits: the light flares
HIGH, STEP, ROOM = 256, 160, 138
CELLS, x = [], 0                    # letter, x, y, room, height
for c in 'CMR HACKFEST 4.0':
    w = STEP * {' ': .5, '.': .5}.get(c, 1); x += w
    if c != ' ': CELLS.append((c, x - w / 2, H / 2, 40 if c == '.' else ROOM, HIGH))
CELLS = [(c, a + (W - x) / 2, *r) for c, a, *r in CELLS]
ALSO = dict(C='(<c©', M='mM', R='rR®', H='#h', A='@4a', K='k', F='f', E='3e€', S='$5s', T='+7t', **{'4': '4', '0': 'OØo'})
FINAL = [('C', 'fugaz-one'), ('M', 'rubik-dirt'), ('R', 'playfair-display'), ('H', None), ('A', 'limelight'), ('C', 'anton'), ('K', 'new-rocker'),
         ('F', 'alfa-slab-one'), ('E', 'saira-stencil-one'), ('S', 'pirata-one'), ('T', 'bebas-neue'), ('4', 'abril-fatface'), ('.', None), ('0', 'oswald')]
ORDER = [(1, 38), (6, 39), (10, 40), (12, 40), (4, 41), (8, 42), (0, 42), (13, 43), (5, 44), (9, 44), (2, 45), (7, 46), (11, 47), (3, 48)]   # which letter locks on which tick
LOCK = dict(ORDER)

@lru_cache(None)
def face(folder, name, size):
    f = sorted(Path(folder, 'node_modules/@fontsource', name, 'files').glob('*-latin-[0-9]*-normal.woff2'))
    return ImageFont.truetype(str(f[-1]), size)
def sign(high):
    """The H of the Hackfest: two leaning bars and an arrow through them."""
    k = 6; w, h = 146, 240; im = Image.new('L', (w * k, h * k)); d = ImageDraw.Draw(im); q = lambda p: [(x * k, y * k) for x, y in p]
    for x in (14, 80): d.polygon(q([(x + 24, 2), (x + 58, 2), (x + 34, 238), (x, 238)]), 255)
    n = 30; mid = [(2 + 100 * i / n, 141 - 25 * math.sin(min(1, i / n * 1.25) * math.pi / 2)) for i in range(n + 1)]   # The arrow rises from the left and runs level to its head
    arrow = [(x, y - 17) for x, y in mid] + [(102, 80), (144, 116), (102, 152)] + [(x, y + 17) for x, y in mid[::-1]]
    gap = Image.new('L', im.size); ImageDraw.Draw(gap).polygon(q(arrow), 255); a = np.asarray(gap, np.float32) / 255; r = 8 * k; wide = cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
    return cv2.resize(np.maximum(np.asarray(im, np.float32) / 255 * (1 - wide), a), (round(w * high / h), round(high)), interpolation=cv2.INTER_AREA)
def dot(kind, high):
    k = 4; im = Image.new('L', (80 * k, 80 * k)); d = ImageDraw.Draw(im); m, r = 40 * k, 25 * k
    if kind == 0: d.ellipse((m - r, m - r, m + r, m + r), 255)
    if kind == 1: d.rectangle((m - 21 * k, m - 21 * k, m + 21 * k, m + 21 * k), 255)
    if kind == 2: d.polygon([(m, m - 32 * k), (m + 32 * k, m), (m, m + 32 * k), (m - 32 * k, m)], 255)
    if kind == 3: d.ellipse((m - r, m - r, m + r, m + r), None, 255, 10 * k)
    if kind == 4: d.polygon([(m + (34 if i % 2 else 14) * k * math.sin(i * math.pi / 5), m + (34 if i % 2 else 14) * k * math.cos(i * math.pi / 5)) for i in range(10)], 255)
    n = round(80 * high / 240); return np.asarray(im.resize((n, n), Image.LANCZOS), np.float32) / 255
def glyph(folder, text, name, high, room):
    """One letter as large as its room allows, cut close."""
    f = face(folder, name, 400); a, b, c, d = f.getbbox(text)
    if c - a < 4 or d - b < 4 or bytes(f.getmask(text)) == bytes(f.getmask('\ue123')): return None   # Not in this type
    im = Image.new('L', (c - a + 8, d - b + 8)); ImageDraw.Draw(im).text((4 - a, 4 - b), text, 255, f); im = im.crop(im.getbbox())
    s = min(high / im.height, room / (im.width * NARROW)); im = im.resize((max(3, round(min(im.width * s, room))), max(3, round(im.height * s))), Image.LANCZOS)   # Wide letters are narrowed a little before they are made smaller
    return np.asarray(im, np.float32) / 255

def cards(folder):
    """What stands in every cell on every tick: list over ticks of lists of (picture, x, y)."""
    names = sorted(p.name for p in Path(folder, 'node_modules/@fontsource').iterdir() if 'glitch' not in p.name); rnd = random.Random(40); now, bag, out = [None] * len(CELLS), [], []
    for k in range(CUT):
        for i, (c, x, y, room, high) in enumerate(CELLS):
            lock = LOCK[i]
            if k > lock or (k % 2 and k != lock and (k < RUN or rnd.random() > .45)): continue
            if k == lock:
                c, name = FINAL[i]; g = sign(high) if i == 3 else dot(0, high) if c == '.' else glyph(folder, c, name, high, room); now[i] = (g, x, y + (high * .37 if c == '.' else 0)); continue
            if c == '.': now[i] = (dot(rnd.randrange(5), high), x, y + high * .37 + rnd.uniform(-8, 4)); continue
            while True:
                if not bag: bag = names[:]; rnd.shuffle(bag)
                name = bag.pop(); t = rnd.choice(ALSO[c]) if rnd.random() < .2 else c
                g = glyph(folder, t, name, high * rnd.choice((.62, .75, .85, .95, 1, 1)), room)
                if g is not None and g.sum() > 900 and g.shape[0] > 70: break
            now[i] = (g, x + rnd.uniform(-4, 4), y + rnd.uniform(-20, 20))
        out.append(list(now))
    return out

def put(on, g, x, y, light):
    h, w = g.shape; m = np.float32([[1, 0, x - w / 2], [0, 1, y - h / 2]]); x0, y0 = int(x - w / 2) - 2, int(y - h / 2) - 2; m[0, 2] -= x0; m[1, 2] -= y0
    p = cv2.warpAffine(g, m, (w + 5, h + 5), flags=cv2.INTER_CUBIC); a, b = max(0, x0), max(0, y0); c, d = min(on.shape[1], x0 + w + 5), min(on.shape[0], y0 + h + 5)
    if c > a and d > b: on[b:d, a:c] = np.maximum(on[b:d, a:c], np.clip(p[b - y0:d - y0, a - x0:c - x0], 0, 1) * light)
def soft(im, s, n):
    """Wide blur, worked out on a smaller picture."""
    q = cv2.resize(im, (W // n, H // n), interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(q, (0, 0), s / n), (W, H), interpolation=cv2.INTER_CUBIC)
def loud(song):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', song, '-ac', '1', '-ar', '12000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32); n = 12000 // RATE
    e = np.array([np.sqrt((x[max(0, i * n - n):i * n + n] ** 2).mean() + 1e-12) for i in range(round(LONG * RATE))]); return np.clip(cv2.GaussianBlur(e[None].astype(np.float32), (0, 0), 1)[0] / np.percentile(e, 95), 0, 1.3)
def grime():
    r = np.random.default_rng(4); out = []
    for _ in range(9):   # Stained film: every beat shows another piece of it
        a = sum(cv2.resize(r.normal(size=(H // s + 2, W // s + 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * g for s, g in ((240, 1.), (90, .6), (24, .35), (6, .28))); a = np.clip((a - a.min()) / (a.max() - a.min()) * 1.7 - .45, 0, 1)
        for _ in range(30): x, y = r.integers(0, W), r.integers(0, H); cv2.line(a, (int(x), int(y)), (int(x + r.normal(0, 70)), int(y + r.normal(0, 70))), float(r.uniform(.5, .9)), 1, cv2.LINE_AA)
        out.append(cv2.GaussianBlur(a, (0, 0), .8))
    return out

class Film:
    def __init__(s, folder, song):
        s.cards, s.loud, s.grime = cards(folder), loud(song), grime()
        y, x = np.mgrid[0:H, 0:W].astype(np.float32); s.edge = np.clip(1.12 - .75 * (((x - W / 2) / (W * .72)) ** 2 + ((y - H / 2) / (H * .62)) ** 2), .1, 1)
    def frame(s, f):
        t, r = f / RATE, np.random.default_rng(f); k = math.floor((t + .5 / RATE - FIRST) / TICK)
        if k < 0 or k >= CUT: return np.zeros((H, W, 3), np.uint8)
        since = max(0, t - tick(k)); beat = max(0, t - tick(k - k % 2)); bar = max(0, t - tick(k - k % 6)); come = min(1, .1 + .9 * max(0, (t - FIRST) / 2.95)) ** 1.25
        flare = sum(g * math.exp(-(t - tick(n)) / .3) for n, g in BIG.items() if t >= tick(n) - .5 / RATE)
        pulse = 1 + .2 * math.exp(-beat / .1) + .25 * math.exp(-bar / .22) + .24 * flare; body = np.zeros((H, W), np.float32)
        sway = (1.3 * math.sin(t * 2.3) + r.normal(0, .35), 1.3 * math.sin(t * 3.1 + 1) + r.normal(0, .35)); near = 1 + .012 * t / 17.6
        for i, c in enumerate(s.cards[k]):
            g, x, y = c; new = since if (k == 0 or s.cards[k - 1][i] is not c) else 9
            rnd = random.Random(i * 97 + k); shake = 0 if k >= LAST else .8
            put(body, g, (x - W / 2) * near + W / 2 + sway[0] + rnd.uniform(-shake, shake), (y - H / 2) * near + H / 2 + sway[1] + rnd.uniform(-shake, shake), 1 + (.22 if k == LOCK[i] else .1) * math.exp(-new / .08))
        glow = [soft(body, 9, 2), soft(body, 26, 4), soft(body, 80, 8)]; core = cv2.GaussianBlur(body, (0, 0), 1.); e = s.loud[f]; g = pulse * (.75 + .35 * e)
        im = core[..., None] * np.float32((170, 188, 182)) * (1 + .12 * flare)
        im += (1 - .8 * np.clip(core, 0, 1))[..., None] * g * (glow[0][..., None] * np.float32((62, 84, 78)) + glow[1][..., None] * np.float32((78, 100, 90)) + glow[2][..., None] * np.float32((92, 72, 54)))
        n = k // 2; tint = np.float32([(30, 20, 13), (15, 20, 22), (36, 24, 12)][n % 3]); im += (s.grime[n % 9] * s.edge * (.3 + .35 * e + .75 * flare))[..., None] * tint * (1 + .25 * flare)
        im += np.float32((9, 6, 5)) * s.edge[..., None]; im *= come * (1 + r.normal(0, .012))
        dust = np.zeros_like(im)
        for _ in range(r.poisson(3)): cv2.circle(dust, (int(r.integers(0, W)), int(r.integers(0, H))), int(r.integers(1, 3)), tuple(float(v) for v in np.float32((120, 130, 126)) * r.uniform(.4, 1) * come), -1, cv2.LINE_AA)
        im = np.maximum(im, dust)
        if r.random() < .05: x = int(r.integers(80, W - 80)); im[:, x:x + 2] += 9 * come
        grain = cv2.resize(r.normal(0, 1, (H // 2 + 1, W // 2 + 1)).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR); im += (grain * (1.1 + 1.6 * np.clip(core, 0, 1)))[..., None]
        return np.clip(im + r.random((H, W, 1), np.float32) - .5, 0, 255).astype(np.uint8)

film = None
def work(f): return film.frame(f)
def main():
    global film
    o = argparse.ArgumentParser(); o.add_argument('fonts'); o.add_argument('song'); o.add_argument('out'); o.add_argument('--still'); o.add_argument('--quality', default='14'); a = o.parse_args(); film = Film(a.fonts, a.song)
    if a.still:
        cv2.imwrite(a.out, cv2.vconcat([cv2.resize(film.frame(round(float(x) * RATE)), (1280, 528), interpolation=cv2.INTER_AREA) for x in a.still.split(',')])); return
    from multiprocessing import Pool
    colour = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv']
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(RATE), '-i', '-', '-i', a.song, '-map', '0:v', '-map', '1:a', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int', '-c:v', 'libx264', '-preset', 'slow', '-crf', a.quality, '-pix_fmt', 'yuv420p', *colour, '-c:a', 'copy', '-t', str(LONG), '-movflags', '+faststart', a.out], stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for im in pool.imap(work, range(round(LONG * RATE)), 4): p.stdin.write(im.tobytes())
    p.stdin.close(); raise SystemExit(p.wait())
if __name__ == '__main__': main()
