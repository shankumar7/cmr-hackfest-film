"""The college itself, before the hall and the welcome: the court, Block II, the cafeteria, the buses, the avenue and all of it from the air. Card, like everything else."""
import bpy, math
from mathutils import Matrix, Vector
from places import front, front_light, person, crowd, ball, put, say, oval, W, C

def ground(s, q=70): s.sheet('road', [(-q, -q, 0), (q, -q, 0), (q, q, 0), (-q, q, 0)])
def car(s, x, y, mat, turn=0.0, q=1.0):
    side = [(-1.35, 0), (1.35, 0), (1.38, .34), (1.30, .52), (.78, .58), (.42, .95), (-.58, .97), (-1.05, .60), (-1.36, .52)]; o = s.shape('car', [[(a, -b) for a, b in side]], mat, 1.05, bevel=.03); o.rotation_euler = (math.pi / 2, 0, turn); o.location = (x, y, .22 * q); o.scale = (q,) * 3
    w = s.shape('wheels', [oval(-.82, 0, .24, .24), oval(.82, 0, .24, .24)], 'dark', 1.12); w.rotation_euler = (math.pi / 2, 0, turn); w.location = (x, y, .24 * q); w.scale = (q,) * 3
    g = s.shape('panes', [[(.62, -.60), (.36, -.88), (-.50, -.90), (-.90, -.62)]], 'dark', 1.08); g.rotation_euler = (math.pi / 2, 0, turn); g.location = (x, y, .22 * q); g.scale = (q,) * 3
def ring(q, n=40): return [(q * math.cos(i * 6.2832 / n), q * math.sin(i * 6.2832 / n)) for i in range(n)]

def court(s):
    """The court before the college: hoops with striped posts, a net, students at play."""
    front(s); s.mixed = True; B = s.box; r = s.r; y = -30.0
    B('sand', -8.2, y - 4.4, 0, 8.2, y + 5.6, .02); B('board', -4.9, y - 2.6, .02, 4.9, y + 2.6, .035)
    line = lambda a, b, c, d: B('red', a, y + b, .035, c, y + d, .042)
    line(-4.8, -2.5, 4.8, -2.44); line(-4.8, 2.44, 4.8, 2.5); line(-.03, -2.5, .03, 2.5)
    for e in (-1, 1): a = e * 4.8; line(min(a, a - e * .06), -2.5, max(a, a - e * .06), 2.5); b = a - e * 1.9; line(min(b, b + e * .06), -.8, max(b, b + e * .06), .8); [line(min(a, b), q, max(a, b), q + .06) for q in (-.8, .74)]
    c = s.shape('circle', [ring(.62), ring(.56)], 'red', .008); c.rotation_euler = (0, 0, 0); c.location = (0, y, .038)
    for e in (-1, 1):
        for k in range(7): B(('ink', 'white')[k % 2], e * 5.25 - .05, y - .05, k * .17, e * 5.25 + .05, y + .05, k * .17 + .17)
        B('ink', min(e * 5.25, e * 4.7), y - .035, 1.13, max(e * 5.25, e * 4.7), y + .035, 1.19); B('white', e * 4.70 - .02, y - .32, .98, e * 4.70 + .02, y + .32, 1.44); B('red', e * 4.70 - e * .03 - .006, y - .12, 1.06, e * 4.70 - e * .03 + .006, y + .12, 1.25)
        h = s.shape('hoop', [ring(.115), ring(.095)], 'red', .02); h.rotation_euler = (0, 0, 0); h.location = (e * 4.52, y, 1.06)
    n = y + 4.0
    for x in (-3.2, 3.2): s.stick(x, n, 0, .92, .035, 'red')
    for i in range(33): B('white', -3.2 + i * .2 - .004, n - .004, .52, -3.2 + i * .2 + .004, n + .004, .84)
    for i in range(5): B('white', -3.2, n - .004, .52 + i * .08 - .004, 3.2, n + .004, .52 + i * .08 + .004)
    B('white', -3.2, n - .008, .83, 3.2, n + .008, .87); s.cut(.004, 'court')
    for i in range(9): s.palm(-9.6 + i * 2.4, y + 7.4 + r.uniform(-.2, .2), r.uniform(2.7, 3.3))
    crowd(s, [(-3.9, -1.0, y - 1.9, y + 1.8, 2), (1.2, 4.0, y - 1.9, y + 1.8, 2)], .58, 90, 'cheer', near=.8); crowd(s, [(-2.0, .4, y - 2.0, y + 1.8, 3)], .58, 40, 'stand', near=.7); crowd(s, [(-2.6, 2.6, n - 1.0, n - .5, 4), (-2.6, 2.6, n + .4, n + 1.0, 4)], .58, 0, 'cheer', near=.7); crowd(s, [(-7.6, -5.8, y - 2, y + 3, 6), (5.9, 7.6, y - 2, y + 3, 6)], .58, 60, 'clap')
    s.ball = put(s, ball(s, 'orange', .062, 1, 8, 12), (0, 0, 0)); s.goal = (4.52, y, 1.06)
def throw(s, t, beat):
    """The ball goes from the hands into the hoop, on the beat, and falls."""
    x, y, z = s.goal; a = 1.6; k = (t % (4 * beat)) / (2 * beat)
    if k < 1: q = k; at = (a + (x - a) * q, y - .5 * (1 - q), .72 + (z + .1 - .72) * q + 1.5 * q * (1 - q) * 1.6)
    else: q = min(1, (k - 1) * 2.0); at = (x, y, max(.10, z * (1 - q * q)))
    s.ball.location = at

def block2(s):
    """Block II: five floors, the bay with the porch, the lawns and the way that leads to it."""
    B = s.box; r = s.r; s.mixed = True; s.light_card('warm', (.95, .97, 1), 2.6); H, w = 5, 11.0
    B('cream', -w, 0, 0, w, 5, H + .15); B('white', -w - .1, -.16, H + .15, w + .1, 5, H + .36)
    for e in (-1, 1):
        for c in (2.6, 5.0, 7.4, 9.8, 10.9): B('ochre', e * c - .13, -.14, 0, e * c + .13, .02, H + .15)
        for f in range(H):
            for c in (3.4, 4.2, 5.8, 6.6, 8.2, 9.0):
                if f == 0 and c < 3.5: continue
                a = e * c; B('white', a - .30, -.07, f + .24, a + .30, .02, f + .86); B('warm' if r.random() < .35 else 'dark', a - .25, -.085, f + .29, a + .25, -.05, f + .81); B('white', a - .012, -.10, f + .29, a + .012, -.07, f + .81); B('white', a - .34, -.17, f + .86, a + .34, .02, f + .91)
                if r.random() < .22: B('white', a - .16, -.26, f + .06, a + .16, -.05, f + .22); B('grey', a - .07, -.268, f + .08, a + .07, -.25, f + .20)
    B('white', -1.9, -.7, 0, 1.9, .3, H + .5); B('ochre', -2.0, -.8, H + .5, 2.0, .3, H + .68)
    for x in (-1.25, 0, 1.25):
        for f in range(1, H): B('white', x - .42, -.76, f + .14, x + .42, -.68, f + .92); B('warm' if (x, f) in ((0, 2), (1.25, 3), (-1.25, 1), (0, 4)) else 'dark', x - .34, -.785, f + .20, x + .34, -.74, f + .86); B('white', x - .012, -.80, f + .20, x + .012, -.77, f + .86); B('white', x - .34, -.80, f + .52, x + .34, -.77, f + .54)
    s.arc = s.shape('arc', [[(1.7 * math.cos(a * math.pi / 24), -.95 * math.sin(a * math.pi / 24)) for a in range(25)], [(1.45 * math.cos(a * math.pi / 24), -.08 - .72 * math.sin(a * math.pi / 24)) for a in range(25)]], 'white', .16); s.arc.location = (0, -.55, H + .68)
    for i in range(7): x = -1.2 + i * .4; B('white', x - .02, -.60, H + .68, x + .02, -.56, H + .72 + .74 * math.sqrt(max(0, 1 - (x / 1.45) ** 2)))
    B('ochre', -2.3, -2.6, 1.0, 2.3, -.6, 1.42)
    for x in (-2.1, 2.1): B('ochre', x - .16, -2.5, 0, x + .16, -2.2, 1.0)
    B('dark', -1.6, -.73, 0, 1.6, -.70, .98); [B('grey', -1.6 + i * .16, -.78, 0, -1.58 + i * .16, -.75, .98) for i in range(21)]; B('warm', -.5, -.76, .05, .5, -.735, .9)
    s.cut(.010); say(s, 'BLOCK II', .30, (0, -2.615, 1.11), 'ink', 'Libre.ttf')
    for e in (-1, 1):
        B('leaf', min(e * 1.9, e * 11), -13.5, 0, max(e * 1.9, e * 11), -3.4, .07); B('red', min(e * 1.72, e * 1.88), -14, 0, max(e * 1.72, e * 1.88), -3.3, .14); B('red', min(e * 1.72, e * 11), -3.42, 0, max(e * 1.72, e * 11), -3.28, .14)
        for i in range(8): put(s, ball(s, 'leaf2', 1, .9, 7, 12, .035), (e * (2.9 + i * 1.02), -3.0 + r.uniform(-.05, .05), .24), .32 + .05 * (i % 2), r.uniform(0, 6))
        for i in range(4): s.tree(e * (3.7 + i * 2.1), -4.6 + r.uniform(-.3, .3), r.uniform(2.6, 3.4), 1)
        for i in range(4): s.tree(e * r.uniform(5.5, 10.5), -6.4 - i * 1.8, r.uniform(1.8, 2.8), 1)
        B('board', min(e * 2.55, e * 3.15), -3.75, .30, max(e * 2.55, e * 3.15), -3.70, 1.05); B('ink', e * 2.85 - .02, -3.72, 0, e * 2.85 + .02, -3.68, .35)
    for i in range(27): B('white', -1.70, -14 + i * .42, 0, 1.70, -13.62 + i * .42, .025)
    s.cut(.012, 'lawn'); ground(s); crowd(s, [(-1.5, -.3, -11.5, -4.2, 8)], .58, 180, 'walk', (0, .42)); crowd(s, [(.3, 1.5, -11, -3.4, 7)], .58, 0, 'walk', (0, -.42)); crowd(s, [(3, 9, -10, -5, 9), (-9, -3, -10, -5, 9)], .58, 0, 'stand')

def cafeteria(s):
    """The cafeteria: a roof on steel posts with its red sign, tables, students at tea."""
    B = s.box; r = s.r; s.mixed = True; s.light_card('warm', (1, .98, .95), 5); B('cream', -9, 5.0, 0, 9, 5.4, 6); B('ochre', -9, 4.95, 3.25, 9, 5.0, 3.5)
    for i in range(6): x = -7 + i * 2.8; B('white', x - .62, 4.92, 1.05, x + .62, 5.0, 2.55); B('dark' if i % 2 else 'warm', x - .54, 4.90, 1.13, x + .54, 4.95, 2.47); [B('ink', x - .5 + q * .2, 4.87, 1.13, x - .485 + q * .2, 4.90, 2.47) for q in range(6)]
    B('white', -3.9, 4.3, 0, 3.9, 4.7, 1.0); B('ink', -4.0, 4.2, 1.0, 4.0, 4.75, 1.06)
    for x in (-5.2, 0, 5.2):
        for y in (-1.6, 3.4): B('ink', x - .07, y - .07, 0, x + .07, y + .07, 3.5)
        B('ink', x - .04, -1.6, 3.46, x + .04, 3.4, 3.60)
    for y in (-1.6, 3.4): B('ink', -5.4, y - .06, 3.45, 5.4, y + .06, 3.62)
    for i in range(46): B('white' if i % 2 else 'board', -5.75 + i * .25, -2.3, 3.62 + .035 * (i % 2), -5.50 + i * .25, 4.1, 3.67 + .035 * (i % 2))
    B('ink', -5.8, -2.36, 3.50, 5.8, -2.28, 3.78)
    for x in (-3.4, 0, 3.4): B('warm', x - .7, .8, 3.40, x + .7, .9, 3.44)
    for y in (-.4, 2.2):
        for x in (-3.9, -1.3, 1.3, 3.9):
            B('white', x - .78, y - .36, .70, x + .78, y + .36, .75); B('ink', x - .05, y - .05, 0, x + .05, y + .05, .70); B('ink', x - .4, y - .2, 0, x + .4, y + .2, .03)
            for side in (-1, 1):
                for k in (-.4, .4):
                    if r.random() < .12: continue
                    px = x + k + r.uniform(-.05, .05); person(s, px, y + side * .66, 1.66, 180 if side < 0 else 0, 'sit', sarees=0); s.people[-1] = (*s.people[-1][:9], -.30); B('red' if r.random() < .3 else 'grey', px - .17, y + side * .68 - .15, 0, px + .17, y + side * .68 + .15, .47)
                    if r.random() < .75: B('red', px - .035, y + side * .2 - .035, .75, px + .035, y + side * .2 + .035, .85)
                    if r.random() < .5: B('board', px + .08, y + side * .12 - .09, .75, px + .30, y + side * .12 + .09, .765)
    s.cut(.008); s.text('Cafeteria', 'Libre.ttf', .95, (-1.6, -2.42, 3.02), 'red', .05); s.sheet('road', [(-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0)])
    s.stick(-5.4, -4.6, 0, 6.5, .34, 'bark', .8, 9); [s.tree(x, y, h, 1) for x, y, h in ((7.4, -2.8, 4.6), (-8.4, 1.0, 5.0), (8.6, 1.5, 5.2))]; crowd(s, [(-4.5, 4.5, -3.9, -2.7, 4)], 1.68, 90, 'walk', (.7, 0), near=1.3); crowd(s, [(-3, 3, 3.4, 3.8, 5)], 1.68, 180, 'stand', near=.7)

def bus(s, k):
    """One yellow bus of the college, eight metres long; it looks towards -X."""
    B = s.box; B('bus', -4.4, -1.2, .55, 4.4, 1.2, 2.95); B('white', -4.42, -1.22, 1.02, 4.42, 1.22, 1.52); B('ink', -4.43, -1.215, .55, 4.43, 1.215, .70); B('dark', -4.0, -1.225, 1.72, 4.1, 1.225, 2.62); B('dark', -4.43, -1.02, 1.62, -4.36, 1.02, 2.72); B('white', -4.2, -1.0, 2.95, 4.2, 1.0, 3.05)
    for i in range(8): B('bus', -4.05 + i * 1.02, -1.235, 1.72, -3.95 + i * 1.02, 1.235, 2.62)
    B('white', -4.03, -1.24, 2.15, 4.1, -1.226, 2.19); B('white', -4.46, -.95, .80, -4.42, -.65, .98); B('white', -4.46, .65, .80, -4.42, .95, .98); B('ink', -4.45, -.5, .74, -4.42, .5, 1.0); made = list(s.cut(.03, f'bus{k}').values())
    for x in (-2.7, 2.6): o = s.shape('wheels', [oval(0, 0, .52, .52)], 'dark', 2.42); o.location = (x, 0, .52); made.append(o); o = s.shape('hub', [oval(0, 0, .22, .22)], 'white', 2.48); o.location = (x, 0, .52); made.append(o)
    o = s.text('CMR GROUP OF INSTITUTIONS', 'Poppins-Bold.ttf', .36, (0, -1.235, 1.15), 'red', .004); made.append(o); e = bpy.data.objects.new('bus', None); s.scene.collection.objects.link(e)
    for o in made: o.parent = e
    return e
def buses(s):
    """The buses come in, one beside the other, and the students get out."""
    s.mixed = True; r = s.r; s.buses = []; ground(s)
    for k, (x, y, first) in enumerate(((-9.6, 6.5, 0), (.6, 6.0, 0), (10.8, 5.6, 0), (-5.0, 1.0, 1), (5.4, .6, 1))): s.buses.append((bus(s, k), x, y, first))
    for i in range(26): s.tree(-26 + i * 2.1 + r.uniform(-.4, .4), 12.5 + r.uniform(-1, 2.5), r.uniform(5.5, 8.5), 1)
    crowd(s, [(-9.5, 9.5, -5.2, -2.2, 15)], 1.68, 0, 'walk', (0, -.75), near=1.25)
def drive(s, t, S):
    for e, x, y, first in s.buses: k = 1 - (1 - S(-.8, 2.3 + .3 * (x > 0), t)) ** 2 if first else 1; e.location = (x + 15 * (1 - k), y, .012 * math.sin(t * 24 + x) * (1 - k))

def avenue(s):
    """The long avenue between its trees, from the air; cars on one side, fields on the other."""
    B = s.box; r = s.r; ground(s, 160); B('white', -.55, -40, 0, .55, 130, .18); [B('white', x - .12, -40, 0, x + .12, 130, .16) for x in (-4.6, 4.6)]
    for i in range(60): put(s, s.__dict__.setdefault('hedge', ball(s, 'leaf2', 1, .85, 6, 10, .04)), (0, -24 + i * 2.2, .42), .52, r.uniform(0, 6))
    for i in range(64):
        for e in (-1, 1): s.tree(e * (6.2 + r.uniform(-.4, .5)), -30 + i * 2.1, r.uniform(4.4, 5.8), 1); s.tree(e * (8.6 + r.uniform(-.8, 1.0)), -29 + i * 2.1, r.uniform(4.0, 5.4), 1)
    for x0, y0, x1, y1, mat in ((13, -20, 31, 8, 'leaf'), (13, 9, 27, 34, 'sand'), (28, 9, 48, 34, 'leaf2'), (13, 35, 40, 66, 'leaf'), (32, -20, 60, 8, 'cream')): B(mat, x0, y0, 0, x1, y1, .10); [B('white', x0 + .4 + i * 1.5, y0 + .3, .10, x0 + .5 + i * 1.5, y1 - .3, .15) for i in range(int((x1 - x0) / 1.5))]
    s.cut(.01)
    for j in range(5):
        for i in range(11):
            if r.random() < .82: car(s, -13.8 - j * 4.6 + r.uniform(-.15, .15), -12 + i * 3.1, r.choice(('white', 'board', 'ink', 'red', 'grey')), r.uniform(-.06, .06))
    s.mixed = True; crowd(s, [(-3.6, -1.3, -10, 40, 16)], 1.2, 180, 'walk', (0, 1.0), near=1.6); crowd(s, [(1.3, 3.6, -10, 40, 16)], 1.2, 0, 'walk', (0, -1.0), near=1.6)

def whole(s):
    """All of the college from the air: the front, the round garden with the sign, the blocks behind, the trees around."""
    front(s); s.mixed = True; B = s.box; r = s.r
    for x0, y0, w, d, h in ((-15, 18, 30, 4.5, 5.0), (-15, 22.5, 4.5, 9, 4.8), (10.5, 22.5, 4.5, 9, 4.8), (-15, 31.5, 30, 4.5, 5.0), (-32, 6, 10, 5, 4.2), (21, 6, 11, 5, 4.2), (-33, 18, 11, 6, 4.6), (21, 20, 12, 6, 4.4), (-10, 42, 22, 6, 4.4), (-36, 32, 12, 6, 4), (24, 34, 12, 6, 4)):
        B('cream', x0, y0, 0, x0 + w, y0 + d, h); B('white', x0 - .1, y0 - .1, h, x0 + w + .1, y0 + .12, h + .22); B('white', x0 - .1, y0 + d - .12, h, x0 + w + .1, y0 + d + .1, h + .22); B('white', x0 - .1, y0, h, x0 + .12, y0 + d, h + .22); B('white', x0 + w - .12, y0, h, x0 + w + .1, y0 + d, h + .22)
        for i in range(int(w / .95)): [B('warm' if r.random() < .28 else 'dark', x0 + .22 + i * .95, y0 - .04, f + .28, x0 + .78 + i * .95, y0 + .01, f + .80) for f in range(int(h))]
        for i in range(3): a, b = x0 + r.uniform(.6, max(.7, w - 1.8)), y0 + r.uniform(.8, max(.9, d - 1.6)); B('white', a, b, h, a + 1.0, b + .8, h + .6)
        if w > 20: [B('navy', x0 + 2 + i * 1.5, y0 + 1.2, h + .10, x0 + 3.2 + i * 1.5, y0 + 3.0, h + .16) for i in range(12)]
    a = s.shape('arc', [[(1.9 * math.cos(q * math.pi / 24), -1.1 * math.sin(q * math.pi / 24)) for q in range(25)], [(1.6 * math.cos(q * math.pi / 24), -.08 - .85 * math.sin(q * math.pi / 24)) for q in range(25)]], 'white', .3); a.location = (0, 18, 5.2); s.cut(.012, 'far')
    for i in range(230):
        e = r.choice((-1, 1)); x, y = (e * r.uniform(17, 48), r.uniform(-26, 52)) if i % 3 else (r.uniform(-45, 45), r.uniform(49, 66))
        if not (18 < abs(x) < 37 and 3 < y < 42): s.tree(x, y, r.uniform(2.2, 3.8), 1)
    crowd(s, [(-4.2, 4.2, -19, -11.6, 34)], .56, 180, 'walk', (0, .25))
def sun(s, k, at, to, power, far=None, fill=.03):
    """One strong lamp from the side and a cool one from behind."""
    s.fill(fill * k, W); s.lamp('key', at, to, power * k, .10, W, 75)
    if far: s.lamp('far', far[0], far[1], far[2] * k, 1.2, C, 75)
