#!/usr/bin/env python3
"""Makes the film from the drawn pictures: titles, colour, grain and music.

    python3 cut.py PICTURES SONG OUT.mp4 [--people FOLDER] [--footage FOLDER] [--wide 1920] [--from SECONDS] [--to SECONDS] [--still SECONDS,...]

PICTURES holds what the workflow "Draw" leaves (SHOT_FRAME.jpg). The song is not part of this repository.
FOLDER holds a folder for every person (principal, convener) with photo.png, mask.png (white: the person) and title.txt (a small line, a large line; for team two of them);
it is not part of it either, nor is the folder with the films of the campus: clips.txt there names on each line a file, its
first second, its speed, its length in bars, how much it grows and, for one that is too bright, how much colour it keeps. Needs numpy, opencv-python-headless,
pillow and ffmpeg.
"""
import argparse, math, os, subprocess, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
from shots import SHOTS, MUSIC, BAR, BEAT, RATE, LAST, LEAD, HIT, CHORD, FILM, S
from look import grade, RED
HERE = Path(__file__).resolve().parent; WIDE = int(os.environ.get('FILM_WIDE', 1920)); HIGH = WIDE * 9 // 16
norm = lambda v: v / np.linalg.norm(v)

# Titles stand in the space of the model, so that the camera passes them. Shot, from and until (bars after the start of the shot), small line, large line,
# place of the left end on the picture (share of width and height, at the middle of its time), distance, height of the letters as a share of the picture, turned, leaned, rolled
TITLES = [
    ('table', .45, 2.15, 'HYDERABAD, TELANGANA', 'CMR COLLEGE OF ENGINEERING & TECHNOLOGY', .065, .17, 7, .044, 4, 0, 2),
    ('arch', .6, 1.95, '115 INSTITUTIONS, 21 STATES', 'ONE CAMPUS', .075, .225, 13, .064, 8, 0, 2),
    ('palms', .15, 2, 'FROM ACROSS INDIA', '950+ PARTICIPANTS', .055, .17, 14, .070, 5, 0, 1),
    ('arrive', .1, 1.5, 'FROM 4,400+ REGISTRATIONS', '191 TEAMS', .055, .19, 14, .080, 6, 0, 1),
    ('block', .5, 1.9, 'A NATIONAL LEVEL', 'HACKATHON', .17, .185, 11, .062, 4, 0, 2),
    ('vine', .1, 1.5, 'LOOKING BACK AT', 'THE LAST EDITION', .055, .90, 4, .056, 6, 0, 1),
    ('break', 1.7, 2.85, 'NOW IT IS TIME FOR', 'SOMETHING NEW', .60, .22, 11, .066, -10, 0, 0),
    ('rise', 1.25, 3, 'THE NEW EDITION', 'HACKFEST 4.0', .055, .175, 9, .066, 5, 0, 1),
    ('night', 0.1, 1, 'DAY 1, 10:10 AM', 'IDEA PITCHING', .055, .40, 13, .078, 3, 0, 0),
    ('night', 1.05, 2, 'DAY 1, 5 PM', 'PROTOTYPE', .055, .40, 13, .078, 3, 0, 0),
    ('night', 2.05, 3, 'BUILD THROUGH THE NIGHT', '36 HOURS', .055, .40, 13, .078, 3, 0, 0),
    ('night', 3.05, 4, 'DAY 2, 8 AM', 'PRODUCT', .055, .40, 13, .078, 3, 0, 0),
    ('night', 4.05, 5, 'DAY 2, 11:30 AM', 'BUSINESS ROUND', .055, .40, 13, .078, 3, 0, 0),
    ('night', 5.05, 6, '18 FINALIST TEAMS', 'THE FINAL ROUND', .055, .40, 13, .078, 3, 0, 0),
    ('convener', .3, 2.25, '@', '@', .575, .27, 7, .068, -4, 0, 0),
    ('principal', .3, 2.25, '@', '@', .055, .27, 7, .068, 4, 0, 0),
    ('team', .25, 2.5, '@', '@', .05, .14, 8, .050, 3, 0, 0),
    ('team', .55, 2.5, '@2', '@', .53, .14, 8, .050, -3, 0, 0),
    ('life', .35, 2, 'UGC AUTONOMOUS', 'NAAC A+ GRADE', .065, .86, 8, .074, 0, 0, 0),
    ('life', 4.08, 5, '75+ WITH A PH.D.', '320+ FACULTY', .065, .86, 8, .074, 0, 0, 0),
    ('life', 6.08, 7, 'A FLEET OF', '60+ COLLEGE BUSES', .065, .86, 8, .074, 0, 0, 0),
    ('hall', .4, 2, 'CENTRAL AUDITORIUM', 'YOUR SEAT IS READY', .285, .90, 7, .074, 0, 0, 0),
]
CAP = .73   # Height of a capital as a share of the font size
FONT = lambda size, kept={}: kept.setdefault(size, ImageFont.truetype(str(HERE / 'art/stencil.ttf'), size))
def spaced(text, size, gap):
    x, out = 0.0, []
    for c in text: out.append((c, x)); x += FONT(size).getlength(c) + size * gap
    return out, x - size * gap

def lettering(small, large, t, left, seed):
    """The title as a mask, t seconds after it began and with so many seconds left. One unit is the height of a capital."""
    U = 150; r = np.random.default_rng(seed); size = int(U / CAP); little = int(size * .38); rows = large.split('|'); note = [q[1:] for q in rows if q[0] == '~']; rows = [spaced(q, size, .045) for q in rows if q[0] != '~']; wide = max(w for _, w in rows); line, long2 = spaced(small, little, .10); down = U * 1.38 * (len(rows) - 1)
    x0, y0 = U * 3, U * 2.6; W, H = int(max(wide, long2, *(spaced(q, int(size * .42), .08)[1] for q in note)) + U * 7), int(U * 6.5 + down); im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
    def letters(items, size, y, first, lasts):
        for c, x in items:
            on = first + r.uniform(0, lasts); off = r.uniform(.0, .16); flick = r.uniform(.05, .11)
            if t < on or left < off or on + flick < t < on + flick + .045: continue   # Every letter goes out once more before it stays.
            d.text((x0 + x, y), c, font=FONT(size), fill=255, anchor='ls')
    [letters(big, size, y0 + i * U * 1.38, .06 + .22 * i, .36) for i, (big, _) in enumerate(rows)]; [letters(spaced(q, int(size * .42), .08)[0], int(size * .42), y0 + down + U * (.92 + .6 * i), .75, .4) for i, q in enumerate(note)]; letters(line, little, y0 - U * 1.32, .02, .25); k = S(0, .42, t) * S(0, .14, left + .02); long = S(.1, 1.1, t) * S(0, .14, left + .02); w = max(3, U // 26)
    e = y0 + down + U * .30; d.line([x0 - U * .25, e, x0 - U * .25 + (wide + U * .75) * k, e], 255, w); d.line([x0 + wide + U * .32, e - U * 1.05 * long, x0 + wide + U * .32, e + U * (.0 if note else .5) * long], 235, max(2, w // 2))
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
        if small[0] == '@': small, large = STATE['title'][-1 if small == '@2' else 0]
        mask, (x0, y0, U) = lettering(small, large, seconds - a, b - seconds, 100 + i); H, W = mask.shape; here = np.float32([[0, 0], [W, 0], [W, H], [0, H]])
        at, f, r, u, z = basis(camera((a + min(b, length)) / 2)); size = high * HIGH * depth / z; p = at + depth * (f + r * (x - .5) * WIDE / z - u * (y - .5) * HIGH / z); r2 = turned(turned(r, f, -roll), u, -yaw); u2 = turned(turned(u, f, -roll), r2, lean)
        there = project(camera(seconds), [p + r2 * (q[0] - x0) / U * size - u2 * (q[1] - y0) / U * size for q in here])
        cover = np.maximum(cover, cv2.warpPerspective(cv2.GaussianBlur(mask, (0, 0), .9), cv2.getPerspectiveTransform(here, there), (WIDE, HIGH), flags=cv2.INTER_AREA))
    if not cover.any(): return picture
    shade = cv2.GaussianBlur(cover, (0, 0), 7 * WIDE / 1920)[..., None]
    if name in ('hall', 'palms', 'life'): return paint(picture * (1 - .75 * cv2.GaussianBlur(cover, (0, 0), 22 * WIDE / 1920)[..., None]), cover, np.float32([244, 246, 248]))   # Red would drown in the orange of the seats and among the leaves
    return paint(picture * (1 - .42 * shade), cover, RED)

def portrait(p, name, shot, t, people):
    """Lays the photograph on its card. Shot.crop: what of it lies on the card, in points of its first size, a third of photo.png; shot.unit: metres for a point. The person keeps the colours and reaches over the edge of the card; what is behind goes grey."""
    if not people: return p
    people = people / name; who = 'who ' + name; UNIT = shot.unit
    if who not in STATE:
        im, m = cv2.imread(str(people / 'photo.png')).astype(np.float32), cv2.imread(str(people / 'mask.png'), 0).astype(np.float32) / 255; im = np.clip(255 * (im / 255) ** .80 * 1.08, 0, 255); x0, y0, x1, y1 = (v * 3 for v in shot.crop); H, W = m.shape
        grey = (im @ np.float32([.114, .587, .299]))[..., None] * .50 + 8; warm = np.clip((im[..., 2] - im[..., 0] * 1.25 - 40) / 60, 0, 1) * (im[..., 1] > im[..., 0] * 1.1); keep = np.maximum(m, cv2.GaussianBlur(warm, (0, 0), 2) * (np.arange(W) > shot.warm * 3) if shot.warm else 0)[..., None]; card = grey * (1 - keep) + im * keep
        inside = np.zeros((H, W), np.float32); inside[y0:y1, x0:x1] = 1; over = m.copy(); over[y0 + 3:] = 0; rim = cv2.GaussianBlur(cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (29, 29))), (0, 0), 1.6); rim[y0 + 3:] = 0
        STATE[who] = card, np.maximum(inside, over), rim
    card, face, rim = STATE[who]; H, W = face.shape; x0, y0, x1, y1 = shot.crop; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; at = shot.place(t); y = at[1] - .04
    def lay(q, dx=0.0, dz=0.0): there = project(shot.camera(t), [(at[0] + dx + (a / 3 - cx) * UNIT, y, at[2] + dz - (b / 3 - cy) * UNIT) for a, b in ((0, 0), (W, 0), (W, H), (0, H))]); return cv2.warpPerspective(q, cv2.getPerspectiveTransform(np.float32([[0, 0], [W, 0], [W, H], [0, H]]), there), (WIDE, HIGH), flags=cv2.INTER_AREA)
    k = WIDE / 1920; shade = cv2.GaussianBlur(lay(rim, .10, -.10), (0, 0), 12 * k)[..., None]; r = lay(rim)[..., None]; f = lay(face)[..., None]; q = lay(card); q = q + 14 * np.random.default_rng(int(t * RATE)).normal(0, .5, (HIGH, WIDE, 1)).astype(np.float32); p = p * (1 - .55 * shade); p = p * (1 - r) + 232 * r; return p * (1 - f) + np.clip(q, 0, 255) * f

def ending(p, t):
    """The welcome, on the last chord."""
    k = WIDE / 1920; hit = HIT
    if t < hit: return p
    q = t - hit; im = Image.new('L', (WIDE, HIGH), 0); d = ImageDraw.Draw(im); r = np.random.default_rng(4)
    def line(text, size, y, first, lasts, wider=0.0, file='art/stencil.ttf', gap=.045):
        f = ImageFont.truetype(str(HERE / file), int(size * k)); g = size * k * (gap + wider); wide = sum(f.getlength(c) + g for c in text) - g; x = WIDE / 2 - wide / 2
        for c in text:
            on = first + r.uniform(0, lasts); flick = r.uniform(.05, .10)
            if q >= on and not on + flick < q < on + flick + .045: d.text((x, y * k), c, font=f, fill=255, anchor='ls')
            x += f.getlength(c) + g
        return wide
    line('WELCOME TO', 78, 132, .0, .12); wide = line('CMR HACKFEST 4.0', 218, 332, .0, .10, .10 * (1 - S(0, 2.2, q)) ** 2)
    a = wide / 2 + 60 * k; v = S(.05, .9, q); d.line([WIDE / 2 - a * v, 368 * k, WIDE / 2 + a * v, 368 * k], 255, max(2, int(5 * k))); w = S(.4, 1.3, q); x = WIDE / 2 + a - 22 * k
    if w > 0: d.line([x, (368 - 190 * w) * k, x, (368 + 56 * w) * k], 235, max(1, int(2 * k)))
    line('8 & 9 JANUARY 2027', 58, 444, 1.0, .5); m = np.asarray(im, np.float32) / 255; flash = math.exp(-q * 4); p = paint(p, m, RED + np.float32([190, 200, 41]) * flash)
    s = cv2.GaussianBlur(cv2.resize(m, (WIDE // 4, HIGH // 4)), (0, 0), 9 * k); p = p + cv2.resize(s, (WIDE, HIGH))[..., None] * RED * (.10 + .55 * flash)
    p = p * (1 - .85 * S(1.2, 2.2, q) * np.clip((np.arange(HIGH) - (HIGH - 105 * k)) / (70 * k), 0, 1)).astype(np.float32)[:, None, None]
    im = Image.new('L', (WIDE, HIGH), 0); ImageDraw.Draw(im).text((WIDE / 2, HIGH - 26 * k), 'Music: “My Life Is Going On”, Cecilia Krull', font=ImageFont.truetype(str(HERE / 'art/Poppins-SemiBold.ttf'), int(20 * k)), fill=255, anchor='ms')
    return paint(p, np.asarray(im, np.float32) / 255, np.float32([176, 172, 168]), .8 * S(1.6, 2.4, q))

def life(t, folder):
    """The real campus: films from FOLDER, in colour, as prints with a white edge. The first begins without colour, like the card before it. Gives the picture and the time since the last cut."""
    if 'life' not in STATE: STATE['life'] = [(folder / q[0], *map(float, q[1:])) for q in (l.split('#')[0].split() for l in (folder / 'clips.txt').read_text().splitlines()) if q]; STATE['reel'] = {}
    at = 0.0
    for i, (file, begin, speed, bars, zoom, *tone) in enumerate(STATE['life']):
        if t < at + bars * BAR - .001 or i == len(STATE['life']) - 1: break
        at += bars * BAR
    t2 = t - at
    if file not in STATE['reel']: STATE['reel'] = {file: [cv2.VideoCapture(str(file)), -1, None]}
    r = STATE['reel'][file]; fps = r[0].get(cv2.CAP_PROP_FPS); want = int(round((begin + t2 * speed) * fps))
    if want < r[1]: r[0].release(); r[0] = cv2.VideoCapture(str(file)); r[1] = -1
    while r[1] < want:
        ok, p = r[0].read()
        if not ok: break
        r[1] += 1; r[2] = p
    p = r[2].astype(np.float32); h, w = p.shape[:2]; z = 1.02 + zoom * t2 / (bars * BAR); k = max(WIDE / w, HIGH / h) * z
    p = cv2.warpAffine(p, np.float32([[k, 0, WIDE / 2 - k * w / 2], [0, k, HIGH / 2 - k * h / 2]]), (WIDE, HIGH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); f = WIDE / 1920
    p = p + .55 * (p - cv2.GaussianBlur(p, (0, 0), 2.0 * f)); p = np.clip(p, 0, 255) / 255; l = (p @ np.float32([.114, .587, .299]))[..., None]; c = l + .35 * (l * l * (3 - 2 * l) - l) if not tone else .90 * l ** 1.18; colour = (tone[0] if tone else 1.12) * (S(1.0 * BAR, 1.6 * BAR, t) if i == 0 else 1); p = np.clip(c + (p - l) * colour, 0, 1) * 255
    p = p + 9 * cv2.GaussianBlur(np.random.default_rng(int(t * RATE)).normal(0, 1, (HIGH, WIDE)).astype(np.float32), (0, 0), .8 * f)[..., None]
    e = round(34 * f); q = np.full_like(p, 236); q[e:-e, e:-e] = p[e:-e, e:-e]; q[e:e + round(3 * f), e:-e] *= .72; q[e:-e, e:e + round(3 * f)] *= .72; return q, t2

STILL = lambda t: ((0, -10, 2), (0, 0, 2), 54, 0, (0, 0, 2), .05)   # a camera that stands still, for the title over the films
STATE = {}; PEOPLE = ('principal', 'convener', 'team')
def drawn(name, n, k, t, shot, pictures, people):
    f = WIDE / 1920
    have = STATE.setdefault(name, sorted(int(q.stem[len(name) + 1:]) for q in pictures.glob(name + '_[0-9]*.jpg'))); near = min(have, key=lambda h: abs(h - k)); p = cv2.imread(str(pictures / f'{name}_{near:04}.jpg')).astype(np.float32); p = cv2.resize(p, (WIDE, HIGH), interpolation=cv2.INTER_LANCZOS4)
    p = np.clip(p + .40 * (p - cv2.GaussianBlur(p, (0, 0), 1.3 * f)), 0, 255); p = grade(p, n)
    if name in PEOPLE:
        if name != 'team': p = portrait(p, name, shot, t, people)
        STATE['title'] = [q.split('\n') for q in (people / name / 'title.txt').read_text().strip().split('\n\n')] if people else [('CMR HACKFEST 4.0', name.upper())]
    return titles(p, name, t, shot.camera, shot.T)

def frame(n, pictures, people=None, footage=None):
    name = next(x for x, (a, b, _) in SHOTS.items() if a <= n < b); a, b, shot = SHOTS[name]; k = n - a; t = k / RATE; f = WIDE / 1920
    if name == 'life':
        if footage: p, t2 = life(t, footage)
        else: p, t2 = np.full((HIGH, WIDE, 3), 40, np.float32), t
        p = titles(p, name, t, STILL, (b - a) / RATE); t = t2; now = n / RATE
        if now < CHORD: p = p * (1 - .97 * S(CHORD - 1.5, CHORD - .5, now))   # dark in the silence, and back on the last chord
    else: p = drawn(name, n, k, t, shot, pictures, people)
    if name == 'end': p = ending(p, t)
    # The camera breathes, and feels the beat while the drums play.
    time = n / RATE; song = time - LEAD; since = song % BEAT; loud = 12 * BAR - .02 <= song < 20 * BAR or 28 * BAR - .02 <= song < 57.5 * BAR; first = name in ('unroll', 'rise'); down = (song + .01) % (2 * BEAT) < BEAT
    z = 1.006 + (math.exp(-since * 10) * (.0055 if down else .003) + math.exp(-t * 7) * (.028 if first else .010) if loud else 0); dx, dy = (.8 * math.sin(n * .37) + .5 * math.sin(n * .83)) * f, (.8 * math.sin(n * .29 + 1) + .4 * math.sin(n * .71)) * f
    p = cv2.warpAffine(p.astype(np.float32), np.float32([[z, 0, WIDE / 2 * (1 - z) + dx], [0, z, HIGH / 2 * (1 - z) + dy]]), (WIDE, HIGH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    flash = math.exp(-t * 11) * (.55 if first else .16 if loud else 0) + (math.exp(-(t - HIT) * 8) * .45 if name == 'end' and t >= HIT else 0) + (math.exp(-(time - CHORD) * 8) * .45 if time >= CHORD else 0)
    if flash > .01: p = p + (255 - p) * flash * np.float32([1, .98, .95])
    light = min(1, time / .8, max(0, (LAST - 1 - n) / RATE / 2.0)); return np.clip(p * light + np.random.default_rng(n).random((HIGH, WIDE, 1)).astype(np.float32) - .5, 0, 255).round().astype(np.uint8)

COLOUR = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']
def block(job):
    first, last, pictures, people, footage, out = job; cv2.setNumThreads(1)
    w = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{WIDE}x{HIGH}', '-r', str(RATE), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '8', '-pix_fmt', 'yuv420p', *COLOUR, str(out)], stdin=subprocess.PIPE)
    for n in range(first, last): w.stdin.write(frame(n, pictures, people, footage).tobytes())
    w.stdin.close(); assert w.wait() == 0; return out

def music(song, out):
    """Puts the parts of the song together; the joins lie on bars and are only a few thousandths of a second long."""
    rate = 44100; x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(song), '-f', 'f32le', '-ac', '2', '-ar', str(rate), '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2); y = np.zeros((int(FILM * rate) + rate, 2), np.float32); at = 0.0; e = int(.012 * rate)
    for i, (a, long) in enumerate(MUSIC):
        q = int(a * rate); n = int(long * rate); s = x[max(0, q - e):q + n + e].copy(); lead = q - max(0, q - e); up = np.linspace(0, 1, 2 * e)[:, None]
        if i and lead: s[:2 * e] *= np.sin(up * np.pi / 2)
        if i < len(MUSIC) - 1: s[-2 * e:] *= np.cos(up * np.pi / 2)
        p = int(at * rate) - lead; y[p:p + len(s)] += s[:len(y) - p]; at += long
    y = y[:int(FILM * rate)]; y[-rate:] *= np.linspace(1, 0, rate)[:, None]; y *= .84 / np.abs(y).max()   # room for the peaks between the samples
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(rate), '-i', '-', '-c:a', 'pcm_s24le', str(out)], input=y.astype(np.float32).tobytes(), check=True)

def main():
    o = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for n in ('pictures', 'song', 'out'): o.add_argument(n, type=Path)
    o.add_argument('--from', dest='first', type=float, default=0); o.add_argument('--to', dest='last', type=float, default=FILM); o.add_argument('--still'); o.add_argument('--people', type=Path); o.add_argument('--footage', type=Path); o.add_argument('--quality', default='17'); o.add_argument('--jobs', type=int, default=4); c = o.parse_args()
    with tempfile.TemporaryDirectory(dir=c.out.resolve().parent) as d:
        d = Path(d)
        if c.still:
            c.out.mkdir(exist_ok=True); times = [float(x) for x in c.still.split(',')]
            with ProcessPoolExecutor(c.jobs) as pool:
                for t, p in zip(times, pool.map(frame, [int(t * RATE) for t in times], [c.pictures] * len(times), [c.people] * len(times), [c.footage] * len(times))): cv2.imwrite(str(c.out / f'{t:06.2f}.jpg'), p, [cv2.IMWRITE_JPEG_QUALITY, 94])
            return
        a, b = int(c.first * RATE), round(c.last * RATE); step = 40; jobs = [(i, min(b, i + step), c.pictures, c.people, c.footage, d / f'{i:05}.mp4') for i in range(a, b, step)]
        with ProcessPoolExecutor(c.jobs) as pool: parts = list(pool.map(block, jobs))
        (d / 'list').write_text(''.join(f"file '{p}'\n" for p in parts)); music(c.song, d / 'music.wav'); long = (b - a) / RATE
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(d / 'list'), '-ss', str(a / RATE), '-i', str(d / 'music.wav'), '-map', '0:v', '-map', '1:a', '-t', f'{long:.4f}', '-c:v', 'libx264', '-preset', 'medium', '-crf', c.quality, '-pix_fmt', 'yuv420p', '-profile:v', 'high', *COLOUR, '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', str(c.out)], check=True)
    print(c.out, f'{long:.2f} s')
if __name__ == '__main__': main()
