#!/usr/bin/env python3
"""Makes the film from the drawn pictures: real clips, photographs, titles, colour, grain and music.

    python3 cut.py PICTURES SONG CLIPS PHOTOS OUT.mp4 [--wide 1920] [--from SECONDS] [--to SECONDS] [--still SECONDS,...]

PICTURES holds what the workflow "Draw" leaves (SHOT_FRAME.jpg). CLIPS holds gate.mp4, drone.mp4 and campus.mp4, PHOTOS holds 1.jpg, 2.jpg and 3.jpg;
neither these nor the song are part of this repository. Needs numpy, opencv-python-headless, pillow and ffmpeg.
"""
import argparse, math, os, subprocess, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from shots import SHOTS, MUSIC, BAR, BEAT, RATE, LAST, FILM, S
from look import grade, RED
HERE = Path(__file__).resolve().parent; WIDE = int(os.environ.get('FILM_WIDE', 1920)); HIGH = WIDE * 9 // 16
FRAMES = [(-5.6, 2.75, 3.6, 2.7), (0, 2.75, 4.6, 3.45), (5.6, 2.75, 3.6, 2.7)]   # as PHOTOS in places.py
norm = lambda v: v / np.linalg.norm(v)

# Titles stand in the space of the model, so that the camera passes them. Shot, from and until (bars after the start of the shot), small line, large line,
# place of the left end on the picture (share of width and height, at the middle of its time), distance, height of the letters as a share of the picture, turned, leaned, rolled
TITLES = [
    ('table', .9, 3.75, 'HYDERABAD, TELANGANA', 'CMR COLLEGE OF ENGINEERING & TECHNOLOGY', .05, .15, 7, .044, 4, 0, 2),
    ('arch', 1.15, 4, '115 INSTITUTIONS, 21 STATES', 'ONE CAMPUS', .07, .20, 13, .075, 8, 0, 2),
    ('avenue', .3, 3, 'FROM ACROSS INDIA', '950+ PARTICIPANTS', .37, .27, 16, .070, 0, 0, 2),
    ('tower', 1.1, 2.5, 'FROM 4,400+ REGISTRATIONS', '191 TEAMS', .67, .19, 10, .080, -10, 0, 4),
    ('medal', .5, 2.5, 'SILVER JUBILEE', '2002 - 2027', .05, .34, 5, .072, 10, 0, 3),
    ('block', .8, 3.5, 'A NATIONAL LEVEL HACKATHON', '36 HOURS', .20, .165, 11, .062, 4, 0, 2),
    ('push', .1, 2, 'JANUARY 2027', '8 & 9', .72, .23, 16, .100, -8, 0, 0),
    ('old', .5, 2.5, 'THE LAST EDITION', 'HACKFEST 3.0', .66, .30, 12, .070, -10, 0, 0),
    ('break', 2.3, 4.0, 'NOW IT IS TIME FOR', 'SOMETHING NEW', .60, .22, 11, .066, -10, 0, 0),
    ('rise', 1.4, 3, 'CMR COLLEGE OF ENGINEERING & TECHNOLOGY', 'HACKFEST 4.0', .045, .20, 9, .078, 5, 0, 1),
    ('gallery', .3, 3, 'CMR HACKFEST 4.0', 'THE BANNER LAUNCH', .33, .945, 8, .054, 0, 0, 0),
    ('low', .1, 2, 'BUILD. INNOVATE. COLLABORATE.', 'MAKE AN IMPACT', .58, .17, 11, .062, -8, 0, 4),
    ('hall', 1.5, 5, 'CMR AUDITORIUM', 'YOUR SEAT IS READY', .285, .90, 7, .074, 0, 0, 0),
]
CAP = .73   # Height of a capital as a share of the font size
FONT = lambda size, kept={}: kept.setdefault(size, ImageFont.truetype(str(HERE / 'art/stencil.ttf'), size))
def spaced(text, size, gap):
    x, out = 0.0, []
    for c in text: out.append((c, x)); x += FONT(size).getlength(c) + size * gap
    return out, x - size * gap

def lettering(small, large, t, left, seed):
    """The title as a mask, t seconds after it began and with so many seconds left. One unit is the height of a capital."""
    U = 150; r = np.random.default_rng(seed); size = int(U / CAP); little = int(size * .38); big, wide = spaced(large, size, .045); line, long2 = spaced(small, little, .10)
    x0, y0 = U * 3, U * 2.6; W, H = int(max(wide, long2) + U * 7), int(U * 5); im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
    def letters(items, size, y, first, lasts):
        for c, x in items:
            on = first + r.uniform(0, lasts); off = r.uniform(.0, .16); flick = r.uniform(.05, .11)
            if t < on or left < off or on + flick < t < on + flick + .045: continue   # Every letter goes out once more before it stays.
            d.text((x0 + x, y), c, font=FONT(size), fill=255, anchor='ls')
    letters(big, size, y0, .06, .36); letters(line, little, y0 - U * 1.32, .02, .25); k = S(0, .42, t) * S(0, .14, left + .02); long = S(.1, 1.1, t) * S(0, .14, left + .02); w = max(3, U // 26)
    d.line([x0 - U * .25, y0 + U * .30, x0 - U * .25 + (wide + U * .75) * k, y0 + U * .30], 255, w); d.line([x0 + wide + U * .32, y0 + U * .30 - U * 1.05 * long, x0 + wide + U * .32, y0 + U * .30 + U * .5 * long], 235, max(2, w // 2))
    m = np.asarray(im, np.float32) / 255; wear = cv2.resize(r.random((H // 5, W // 5)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); return m * np.clip(1.32 - .5 * wear, .6, 1), (x0, y0, U)

def basis(camera):
    at, to, fov, roll, *_ = camera; at, to = np.array(at, float), np.array(to, float); f = norm(to - at); right = norm(np.cross(f, (0, 0, 1))); up = np.cross(right, f); a = math.radians(roll)
    return at, f, right * math.cos(a) + up * math.sin(a), up * math.cos(a) - right * math.sin(a), WIDE / 2 / math.tan(math.radians(fov) / 2)
def project(camera, points):
    at, f, r, u, z = basis(camera); p = np.asarray(points, float) - at; d = p @ f; return np.float32(np.stack([WIDE / 2 + z * (p @ r) / d, HIGH / 2 - z * (p @ u) / d], -1))
def turned(v, axis, degrees): a = math.radians(degrees); return v * math.cos(a) + np.cross(axis, v) * math.sin(a) + axis * (axis @ v) * (1 - math.cos(a))
def paint(picture, mask, colour, strength=1.0): m = np.clip(mask, 0, 1)[..., None] * strength; return picture * (1 - m) + colour * m

def titles(picture, name, seconds, camera, length):
    cover = np.zeros((HIGH, WIDE), np.float32)
    for i, (shot, a, b, small, large, x, y, depth, high, yaw, lean, roll) in enumerate(TITLES):
        a, b = a * BAR, min(b * BAR, length + 9 if b * BAR >= length - .04 else b * BAR)
        if shot != name or not a <= seconds < b: continue
        mask, (x0, y0, U) = lettering(small, large, seconds - a, b - seconds, 100 + i); H, W = mask.shape; here = np.float32([[0, 0], [W, 0], [W, H], [0, H]])
        at, f, r, u, z = basis(camera((a + min(b, length)) / 2)); size = high * HIGH * depth / z; p = at + depth * (f + r * (x - .5) * WIDE / z - u * (y - .5) * HIGH / z); r2 = turned(turned(r, f, -roll), u, -yaw); u2 = turned(turned(u, f, -roll), r2, lean)
        there = project(camera(seconds), [p + r2 * (q[0] - x0) / U * size - u2 * (q[1] - y0) / U * size for q in here])
        cover = np.maximum(cover, cv2.warpPerspective(cv2.GaussianBlur(mask, (0, 0), .9), cv2.getPerspectiveTransform(here, there), (WIDE, HIGH), flags=cv2.INTER_AREA))
    if not cover.any(): return picture
    shade = cv2.GaussianBlur(cover, (0, 0), 7 * WIDE / 1920)[..., None]
    if name == 'hall': return paint(picture * (1 - .75 * cv2.GaussianBlur(cover, (0, 0), 22 * WIDE / 1920)[..., None]), cover, np.float32([244, 246, 248]))   # Red would drown in the orange of the seats
    return paint(picture * (1 - .42 * shade), cover, RED)

def ending(p, t):
    """The welcome, on the last chord."""
    k = WIDE / 1920; hit = 2 * BEAT
    if t < hit: return p
    q = t - hit; im = Image.new('L', (WIDE, HIGH), 0); d = ImageDraw.Draw(im); r = np.random.default_rng(4)
    def line(text, size, y, first, lasts, wider=0.0, file='art/stencil.ttf', gap=.045):
        f = ImageFont.truetype(str(HERE / file), int(size * k)); g = size * k * (gap + wider); wide = sum(f.getlength(c) + g for c in text) - g; x = WIDE / 2 - wide / 2
        for c in text:
            on = first + r.uniform(0, lasts); flick = r.uniform(.05, .10)
            if q >= on and not on + flick < q < on + flick + .045: d.text((x, y * k), c, font=f, fill=255, anchor='ls')
            x += f.getlength(c) + g
        return wide
    line('WELCOME TO', 78, 172, .0, .12); wide = line('CMR HACKFEST 4.0', 218, 372, .0, .10, .10 * (1 - S(0, 2.2, q)) ** 2)
    a = wide / 2 + 60 * k; v = S(.05, .9, q); d.line([WIDE / 2 - a * v, 408 * k, WIDE / 2 + a * v, 408 * k], 255, max(2, int(5 * k))); w = S(.4, 1.3, q); x = WIDE / 2 + a - 22 * k
    if w > 0: d.line([x, (408 - 190 * w) * k, x, (408 + 56 * w) * k], 235, max(1, int(2 * k)))
    line('8 & 9 JANUARY 2027', 58, 486, 1.0, .5); m = np.asarray(im, np.float32) / 255; flash = math.exp(-q * 4); p = paint(p, m, RED + np.float32([190, 200, 41]) * flash)
    s = cv2.GaussianBlur(cv2.resize(m, (WIDE // 4, HIGH // 4)), (0, 0), 9 * k); p = p + cv2.resize(s, (WIDE, HIGH))[..., None] * RED * (.10 + .55 * flash)
    im = Image.new('L', (WIDE, HIGH), 0); ImageDraw.Draw(im).text((WIDE / 2, HIGH - 26 * k), 'Music: “My Life Is Going On”, Cecilia Krull, remix by Claudinho Brasil', font=ImageFont.truetype(str(HERE / 'art/Poppins-SemiBold.ttf'), int(18 * k)), fill=255, anchor='ms')
    return paint(p, np.asarray(im, np.float32) / 255, np.float32([176, 172, 168]), .8 * S(1.6, 2.4, q))

STATE = {}
def frame(n, pictures, clips, photos):
    name = next(x for x, (a, b, _) in SHOTS.items() if a <= n < b); a, b, shot = SHOTS[name]; k = n - a; t = k / RATE; f = WIDE / 1920
    if not shot: p = cv2.imread(str(clips / name / f'{k + 1:04}.jpg')).astype(np.float32); p = cv2.resize(p, (WIDE, HIGH), interpolation=cv2.INTER_LANCZOS4)
    else:
        have = STATE.setdefault(name, sorted(int(q.stem[len(name) + 1:]) for q in pictures.glob(name + '_[0-9]*.jpg'))); near = min(have, key=lambda h: abs(h - k)); p = cv2.imread(str(pictures / f'{name}_{near:04}.jpg')).astype(np.float32); p = cv2.resize(p, (WIDE, HIGH), interpolation=cv2.INTER_LANCZOS4); t0 = near / RATE
        if name == 'gallery':
            for i, (x, z, w, h) in enumerate(FRAMES):   # The photographs take the light that falls on the white card in the frame.
                im = STATE.setdefault(('photo', i), cv2.imread(str(photos / f'{i + 1}.jpg'))).astype(np.float32); H, W = im.shape[:2]; r = w / h; cw, ch = (W, W / r) if W / H < r else (H * r, H); here = np.float32([[W / 2 - cw / 2, H / 2 - ch / 2], [W / 2 + cw / 2, H / 2 - ch / 2], [W / 2 + cw / 2, H / 2 + ch / 2], [W / 2 - cw / 2, H / 2 + ch / 2]])
                m = .06; there = project(shot.camera(t0), [(x + sx * (w / 2 - m), .03, z + sz * (h / 2 - m)) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))]); M = cv2.getPerspectiveTransform(here, there); q = cv2.warpPerspective(im, M, (WIDE, HIGH), flags=cv2.INTER_AREA); mask = cv2.warpPerspective(np.ones((H, W), np.float32), M, (WIDE, HIGH))[..., None]; p = p * (1 - mask) + mask * q * (p / 205)
    if not shot: p = np.clip((p - 128) * .92 + 112, 0, 255); l = p @ np.float32([.114, .587, .299]); p = l[..., None] + (p - l[..., None]) * np.where((p[..., 2] - np.maximum(p[..., 0], p[..., 1]) > 45)[..., None], .8, 0)
    p = np.clip(p + .40 * (p - cv2.GaussianBlur(p, (0, 0), 1.3 * f)), 0, 255); p = grade(p, n)
    if shot: p = titles(p, name, t, shot.camera, shot.T)
    if name == 'end': p = ending(p, t)
    # The camera breathes, and feels the beat while the drums play.
    time = n / RATE; since = time % BEAT; loud = 20 * BAR - .02 <= time < 35 * BAR or 42 * BAR - .02 <= time < 65 * BAR; first = name in ('unroll', 'rise'); down = (time + .01) % (2 * BEAT) < BEAT
    z = 1.006 + (math.exp(-since * 10) * (.0055 if down else .003) + math.exp(-t * 7) * (.028 if first else .010) if loud else 0); dx, dy = (.8 * math.sin(n * .37) + .5 * math.sin(n * .83)) * f, (.8 * math.sin(n * .29 + 1) + .4 * math.sin(n * .71)) * f
    p = cv2.warpAffine(p.astype(np.float32), np.float32([[z, 0, WIDE / 2 * (1 - z) + dx], [0, z, HIGH / 2 * (1 - z) + dy]]), (WIDE, HIGH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    flash = math.exp(-t * 11) * (.55 if first else .16 if loud else 0) + (math.exp(-(t - 2 * BEAT) * 8) * .45 if name == 'end' and t >= 2 * BEAT else 0)
    if flash > .01: p = p + (255 - p) * flash * np.float32([1, .98, .95])
    light = min(1, time / .8, max(0, (LAST - 1 - n) / RATE / 1.0)); return np.clip(p * light + np.random.default_rng(n).random((HIGH, WIDE, 1)).astype(np.float32) - .5, 0, 255).round().astype(np.uint8)

COLOUR = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']
def block(job):
    first, last, pictures, clips, photos, out = job; cv2.setNumThreads(1)
    w = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{WIDE}x{HIGH}', '-r', str(RATE), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '8', '-pix_fmt', 'yuv420p', *COLOUR, str(out)], stdin=subprocess.PIPE)
    for n in range(first, last): w.stdin.write(frame(n, pictures, clips, photos).tobytes())
    w.stdin.close(); assert w.wait() == 0; return out

def music(song, out):
    """Puts the parts of the song together; the joins lie on bars and are only a few thousandths of a second long."""
    rate = 44100; x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(song), '-f', 'f32le', '-ac', '2', '-ar', str(rate), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2); y = np.zeros((int(FILM * rate) + rate, 2), np.float32); at = 0.0; e = int(.012 * rate)
    for i, (a, long) in enumerate(MUSIC):
        q = int(a * rate); n = int(long * rate); s = x[max(0, q - e):q + n + e].copy(); lead = q - max(0, q - e); up = np.linspace(0, 1, 2 * e)[:, None]
        if i and lead: s[:2 * e] *= np.sin(up * np.pi / 2)
        if i < len(MUSIC) - 1: s[-2 * e:] *= np.cos(up * np.pi / 2)
        p = int(at * rate) - lead; y[p:p + len(s)] += s[:len(y) - p]; at += long
    y = y[:int(FILM * rate)]; y[-rate:] *= np.linspace(1, 0, rate)[:, None]; y *= .89 / np.abs(y).max()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(rate), '-i', '-', '-c:a', 'pcm_s24le', str(out)], input=y.astype(np.float32).tobytes(), check=True)

def main():
    o = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for n in ('pictures', 'song', 'clips', 'photos', 'out'): o.add_argument(n, type=Path)
    o.add_argument('--from', dest='first', type=float, default=0); o.add_argument('--to', dest='last', type=float, default=FILM); o.add_argument('--still'); o.add_argument('--quality', default='17'); o.add_argument('--jobs', type=int, default=4); c = o.parse_args()
    with tempfile.TemporaryDirectory(dir=c.out.resolve().parent) as d:
        d = Path(d)
        for n, (a, b, s) in SHOTS.items():
            if not s: (d / n).mkdir(); subprocess.run(['ffmpeg', '-v', 'error', '-i', str(c.clips / f'{n}.mp4'), '-vf', f'fps={RATE},tpad=stop_mode=clone:stop_duration=2', '-frames:v', str(b - a), '-q:v', '1', str(d / n / '%04d.jpg')], check=True)
        if c.still:
            c.out.mkdir(exist_ok=True); times = [float(x) for x in c.still.split(',')]
            with ProcessPoolExecutor(c.jobs) as pool:
                for t, p in zip(times, pool.map(frame, [int(t * RATE) for t in times], *([v] * len(times) for v in (c.pictures, d, c.photos)))): cv2.imwrite(str(c.out / f'{t:06.2f}.jpg'), p, [cv2.IMWRITE_JPEG_QUALITY, 94])
            return
        a, b = int(c.first * RATE), round(c.last * RATE); step = 40; jobs = [(i, min(b, i + step), c.pictures, d, c.photos, d / f'{i:05}.mp4') for i in range(a, b, step)]
        with ProcessPoolExecutor(c.jobs) as pool: parts = list(pool.map(block, jobs))
        (d / 'list').write_text(''.join(f"file '{p}'\n" for p in parts)); music(c.song, d / 'music.wav'); long = (b - a) / RATE
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(d / 'list'), '-ss', str(a / RATE), '-i', str(d / 'music.wav'), '-map', '0:v', '-map', '1:a', '-t', f'{long:.4f}', '-c:v', 'libx264', '-preset', 'medium', '-crf', c.quality, '-pix_fmt', 'yuv420p', '-profile:v', 'high', *COLOUR, '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', str(c.out)], check=True)
    print(c.out, f'{long:.2f} s')
if __name__ == '__main__': main()
