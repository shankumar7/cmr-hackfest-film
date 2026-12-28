"""Draws the sheet that is printed on the card: plans of the campus and the details of the Hackfest. Writes art/plan.png."""
import math, random
from PIL import Image, ImageDraw, ImageFont
W = 4096; r = random.Random(7); im = Image.new('RGB', (W, W), (255, 255, 255)); d = ImageDraw.Draw(im); INK, SOFT, RED = (70, 72, 78), (168, 170, 176), (190, 30, 40)
F = lambda n, s: ImageFont.truetype(f'art/{n}.ttf', s); P, B, T = 'Poppins-SemiBold', 'Poppins-Bold', 'stencil'
def rows(x, y, n, wide, high=16, step=34, col=INK):
    for i in range(n): d.rectangle([x, y + i * step, x + wide * r.uniform(.45, 1), y + i * step + high * .55], fill=col if r.random() < .9 else RED)
def elevation(x, y, k):
    """The front of the college, as an architect draws it."""
    w, h = 1500 * k, 330 * k; L = lambda *a, c=INK, t=3: d.line(a, fill=c, width=t)
    for f in range(5): L(x, y - f * 78 * k, x + w, y - f * 78 * k)
    n = 24
    for i in range(n + 1): L(x + i * w / n, y, x + i * w / n, y - 312 * k, c=SOFT, t=2)
    for i in range(n):
        for f in range(4):
            if abs(i - 11.5) > 1.6: d.rectangle([x + (i + .22) * w / n, y - (f * 78 + 62) * k, x + (i + .78) * w / n, y - (f * 78 + 22) * k], outline=INK, width=2)
    c = x + w / 2; d.rectangle([c - 85 * k, y - 400 * k, c + 85 * k, y], outline=INK, width=5, fill=(255, 255, 255)); d.rectangle([c - 34 * k, y - 345 * k, c + 34 * k, y - 100 * k], outline=INK, width=3); d.text((c, y - 372 * k), 'C.M.R.C.E.T', font=F(B, int(24 * k)), fill=INK, anchor='mm')
    L(x, y + 40 * k, x + w, y + 40 * k, c=RED, t=3); [L(q, y + 26 * k, q, y + 54 * k, c=RED, t=3) for q in (x, c, x + w)]; d.text((x, y + 60 * k), 'FRONT ELEVATION   CMR COLLEGE OF ENGINEERING & TECHNOLOGY', font=F(P, int(26 * k)), fill=INK)
def wheel(x, y, q, teeth=20):
    for s, t in ((1, 5), (.86, 2), (.52, 3), (.44, 2), (.16, 3)): d.ellipse([x - q * s, y - q * s, x + q * s, y + q * s], outline=INK, width=t)
    for i in range(teeth):
        a = i * 6.2832 / teeth; d.polygon([(x + math.cos(a + u) * q * s, y + math.sin(a + u) * q * s) for u, s in ((-.07, 1), (-.05, 1.10), (.05, 1.10), (.07, 1))], outline=INK, width=3)
    for i in range(6): a = i * 1.0472; d.line([x + math.cos(a) * q * .16, y + math.sin(a) * q * .16, x + math.cos(a) * q * .44, y + math.sin(a) * q * .44], fill=INK, width=3)
def circuit(x, y, w, h, n=26):
    for _ in range(n):
        px, py = x + r.uniform(0, w), y + r.uniform(0, h); pts = [(px, py)]
        for _ in range(r.randint(2, 4)): a = r.choice((0, 90, 45, 135)); q = r.uniform(40, 170); px, py = px + math.cos(math.radians(a)) * q, py + math.sin(math.radians(a)) * q; pts.append((px, py))
        d.line(pts, fill=INK if r.random() < .85 else RED, width=3); [d.ellipse([a - 9, b - 9, a + 9, b + 9], outline=INK, width=3) for a, b in (pts[0], pts[-1])]
    d.rectangle([x + w * .36, y + h * .3, x + w * .64, y + h * .62], outline=INK, width=5, fill=(255, 255, 255)); [d.line([x + w * (.37 + i * .029), y + h * a, x + w * (.37 + i * .029), y + h * b], fill=INK, width=4) for i in range(10) for a, b in ((.25, .3), (.62, .67))]
themes = 'HEALTHTECH,AGRICULTURE,CLEAN & GREEN TECH,TRANSPORTATION & LOGISTICS,GENERATIVE AI,RENEWABLE ENERGY,SMART EDUCATION,DISASTER MANAGEMENT,ROBOTICS & DRONES,INTERNET OF THINGS,OPEN INNOVATION'.split(',')
def words(x, y, s, l, f=T, col=INK, gap=1.12): [d.text((x, y + i * s * gap), q, font=F(f, s), fill=col) for i, q in enumerate(l)]
elevation(150, 620, 1.15); words(2150, 160, 210, ['HACKFEST', '4.0']); words(3060, 180, 74, ['36 HOURS', 'NATIONAL LEVEL', 'HACKATHON'], P); rows(3060, 480, 6, 800)
wheel(560, 1330, 360); circuit(1050, 980, 900, 760); words(2150, 860, 88, themes); rows(3400, 900, 26, 540); d.line([2110, 820, 2110, 2010], fill=RED, width=5)
words(150, 2010, 150, ['BUILD.', 'INNOVATE.', 'COLLABORATE.']); rows(1150, 2040, 13, 780); wheel(2580, 2560, 380, 28); circuit(3080, 2160, 860, 820); words(150, 2640, 96, ['8 & 9 JANUARY 2027'], T, RED); rows(150, 2800, 12, 1500); elevation(1830, 3640, 1.35)
words(150, 3290, 210, ['CMR']); words(150, 3520, 120, ['EXPLORE', 'TO INVENT'], T, SOFT); circuit(820, 3260, 860, 640); words(150, 3860, 60, ['191 TEAMS   950+ PARTICIPANTS   115 INSTITUTIONS'], P); rows(1900, 3800, 7, 1900)
im.save('art/plan.png', optimize=True)
