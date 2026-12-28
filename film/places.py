"""The sets of the film: the real places of the campus and the signs of the Hackfest, cut from card."""
import bpy, json, math, os
from mathutils import Matrix, Vector
from paper import Set, ART
W, C = (.97, .98, 1), (.84, .92, 1)   # Two kinds of white light
load = lambda n: json.load(open(os.path.join(ART, n)))

THEMES = 'HEALTHTECH,AGRICULTURE,CLEAN & GREEN TECH,TRANSPORTATION & LOGISTICS,GENERATIVE AI,RENEWABLE ENERGY,SMART EDUCATION,DISASTER MANAGEMENT,ROBOTICS & DRONES,INTERNET OF THINGS,OPEN INNOVATION'.split(',')
def say(s, words, size, at, mat='ink', font='stencil.ttf', space=1.06): return s.text(words, font, size, at, mat, .004, space, bevel=0)

def cmr(s, at, scale, lit=False):
    """The sign of CMR. scale: metres for one point of the traced drawing. Its foot is at 'at'."""
    j = load('cmr.json'); out = []; pts = [q for p in j['navy'] for q in p]; foot = max(q[1] for q in pts); mid = 368
    for k, up in (('green', 0), ('orange', .035)):
        for p in j[k]: o = s.shape(k, [p], k, .05, (mid, foot), scale); o.location = Vector(at) + Vector((0, -up, 0)); out.append(o)
    o = s.shape('cmr', j['navy'], 'navy', .08, (mid, foot), scale); o.location = Vector(at) + Vector((0, -.05, 0)); out.append(o); return out

def hack(s, at, scale, bars='white', arrow='crimson', word='CMR'):
    """The H of the Hackfest: bars, arrow, letters. Returns them in this order."""
    j = load('h.json'); mid, foot = 465, 768; out = []
    for p in j['bars']: o = s.shape('bar', [p], bars, .16, (mid, foot), scale); o.location = at; out.append(o)
    for p in j['arrow']: o = s.shape('arrow', [p], arrow, .12, (mid, foot), scale); o.location = Vector(at) + Vector((0, -.12, 0)); out.append(o)
    for i, c in enumerate(word): out.append(s.text(c, 'Poppins-Bold.ttf', 118 * scale, Vector(at) + Vector(((330 + i * 118 - mid) * scale, -.12 - .09, (768 - 472) * scale)), 'white', .02))
    return out

def medal(s, at, q):
    """The emblem of the 25 years, printed on a round of card."""
    if '25' not in s.mats: s.print('25', '25.png')
    ring = [(q * math.cos(i * 6.2832 / 96), q * math.sin(i * 6.2832 / 96)) for i in range(96)]; o = s.shape('round', [[(x * 1.02, y * 1.02) for x, y in ring]], 'white', .10); o.location = at
    me = bpy.data.meshes.new('medal'); me.from_pydata([(x * .985, 0, y * .985) for x, y in ring], [], [tuple(range(96))]); u = me.uv_layers.new(); [setattr(u.data[l.index], 'uv', (.4937 + ring[l.vertex_index][0] / q * .4765, .5031 + ring[l.vertex_index][1] / q * .4767)) for l in me.loops]; me.materials.append(s.mats['25']); m = s.link('medal', me); m.location = Vector(at) + Vector((0, -.066, 0)); return o, m

def front(s, night=True, sign=True):
    """The front of CMRCET, as the drone sees it: four floors, the ochre tower with the strip of glass, the porch, the round garden."""
    B = s.box; s.light_card('warm', (.95, .97, 1), 3.0 if night else 0); half, floors, bay = 15.0, 4, 1.25; r = s.r
    B('cream', -half, .9, 0, half, 7, floors + .1)                      # what is behind the corridors
    for f in range(floors + 1): B('cream', -half, 0, f - .06 if f else 0, half, 1, f + .06 if f < floors else f + .34)
    for f in range(floors):
        B('cream', -half, .06, f + .06, half, .12, f + .34)             # the parapet of the corridor
        x = -half
        while x < half - .1:
            B('cream', x - .07, -.04, f, x + .07, .9, f + 1)
            c = x + bay / 2
            if abs(c) > 1.6:
                if (round(x / bay) + f) % 4 == 1 and f in (1, 2): B('ochre', x + .1, -.02, f + .04, x + bay - .1, .10, f + .36)
                B('warm' if r.random() < (.55 if night else 0) else 'dark', c - .42, .86, f + .16, c + .42, .92, f + .88)
                for i in range(3): B('white', x + .1, .02, f + .42 + i * .07, x + bay - .1, .035, f + .435 + i * .07)
            x += bay
    for sx in (-1, 1):                                                 # ochre end bays with white fins
        for c in (8.1, 14.2):
            a = sx * c; B('ochre', a - 1.0, -.22, 0, a + 1.0, .3, floors + .30)
            for f in range(1, floors):
                B('dark', a - .62, -.24, f + .12, a + .62, -.215, f + .86)
                for i in range(4): B('white', a - .56 + i * .32, -.34, f + .08, a - .48 + i * .32, -.2, f + .92)
        for c in (3.2, 5.6, 10.8): B('ochre', sx * c - .75, -.03, floors + .02, sx * c + .75, .05, floors + .27)
    B('ochre', -1.45, -.9, 0, 1.45, 1.4, 5.0); B('white', -1.55, -1.0, 5.0, 1.55, 1.5, 5.10)   # the tower
    B('white', -.80, -1.02, 1.3, -.56, -.88, 4.45); B('white', .56, -1.02, 1.3, .80, -.88, 4.45); B('white', -.80, -1.0, 4.38, .80, -.88, 4.47); B('glass', -.56, -.95, 1.3, .56, -.89, 4.38)
    for i in range(1, 8): B('pane', -.56, -.965, 1.3 + i * .385, .56, -.945, 1.32 + i * .385)
    for x in (-.19, .19): B('pane', x - .008, -.965, 1.3, x + .008, -.945, 4.38)
    B('cream', -1.7, -2.6, 1.0, 1.7, -.8, 1.10); B('ink', -1.74, -2.66, 1.10, 1.74, -.8, 1.32); B('white', -1.7, -2.6, 1.32, 1.7, -.8, 1.37); B('dark', -.8, -.96, 0, .8, -.9, .92)   # the porch
    say(s, 'C.M.R COLLEGE OF ENGINEERING & TECHNOLOGY', .135, (0, -2.675, 1.165), 'white', 'Libre.ttf')
    for sx in (-1, 1):
        for c in (3.75, 6.25, 11.25):
            a, b = sx * c - 1.16, sx * c + 1.16
            for x in (a, b): B('white', x - .07, -.20, 0, x + .07, .0, 1.88)
            B('white', a - .07, -.20, 1.88, b + .07, .0, 1.98)
        for c in (2.6, 7.0 if sx > 0 else 12.6, 10.0 if sx > 0 else 12.6):
            for x in (sx * c - .55, sx * c + .55): B('white', x - .09, -.02, floors, x + .09, .55, floors + .72)
            B('white', sx * c - .75, -.10, floors + .72, sx * c + .75, .62, floors + .84)
    for x, w in ((-9.6, 1.0), (-7.4, .8), (-5.6, .7), (6.0, .8), (7.9, .9), (10.0, 1.1)):
        B('board', x - w, -3.62, .42, x + w, -3.57, 1.30)
        for q in (x - w + .1, x + w - .1): B('ink', q - .02, -3.58, 0, q + .02, -3.54, 1.3)
    for x in (-1.5, -.5, .5, 1.5): B('white', x - .07, -2.5, 0, x + .07, -2.36, 1.0)
    for i in range(3): B('white', -1.9 - i * .15, -2.9 - i * .15, 0, 1.9 + i * .15, -.8, .12 - i * .04)
    B('white', -11.8, .1, 4.36, -2.2, .16, 5.02)                         # the board on the roof
    s.text('CMR COLLEGE OF ENGINEERING & TECHNOLOGY', 'Poppins-Bold.ttf', .37, (-6.6, .08, 4.57), 'red', .012); s.text('C.M.R.C.E.T', 'Libre.ttf', .36, (0, -.93, 4.60), 'ink', .03, 1.05)
    cmr(s, (-11.35, .06, 4.44), .00105)
    for x0, y0, w, h in ((-13, 9, 9, 4.6), (-3, 11, 8, 5.0), (6, 9, 9, 4.5), (-24, 10, 7, 4.2), (17, 11, 9, 4.3)):   # the blocks behind
        B('cream', x0, y0, 0, x0 + w, y0 + 5, h); B('ochre', x0, y0 - .05, h - .4, x0 + w, y0, h - .1)
        for i in range(int(w / .9)): B('warm' if night and r.random() < .3 else 'dark', x0 + .25 + i * .9, y0 - .04, h - 1.0, x0 + .75 + i * .9, y0 + .01, h - .6)
    s.cut(.010)
    s.sheet('road', [(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)])
    ring = lambda q, n=72: [(q * math.cos(i * 6.2832 / n), q * math.sin(i * 6.2832 / n)) for i in range(n)]
    for q, mat, high in ((3.55, 'white', .12), (3.35, 'leaf', .16), (1.55, 'white', .40)):
        c = s.shape('round', [ring(q)], mat, high); c.rotation_euler = (0, 0, 0); c.location = (0, -7.2, high / 2)
    v, f = [], []
    for q, wide, high, gap in ((3.0, .30, .50, 0), (2.05, .24, .62, 1)):
        n = int(q * 24)
        for i in range(n):
            a = i * 6.2832 / n; k = Matrix.Translation((q * math.cos(a), q * math.sin(a) - 7.2, .1)) @ Matrix.Rotation(a + r.uniform(-.15, .15), 4, 'Z') @ Matrix.Rotation(r.uniform(-.10, .10), 4, 'X'); x, y, z = wide * r.uniform(.85, 1.1), .15, high * r.uniform(.86, 1.08); m = len(v)
            v += [tuple(k @ Vector((sx * x * w, sy * y * w, h * z))) for h, w in ((0, 1), (.85, 1), (1, .72)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; f += [tuple(m + j * 4 + g for g in e) for j in (0, 1) for e in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))] + [(m + 8, m + 9, m + 10, m + 11)]
    me = bpy.data.meshes.new('ring'); me.from_pydata(v, [], f); s.link('ring', me, 'leaf2')
    for sx in (-1, 1):
        s.box('leaf', sx * 5 if sx > 0 else -16, -3.2, 0, 16 if sx > 0 else -5, -2.3, .30); s.box('white', sx * 5 if sx > 0 else -16, -3.35, 0, 16 if sx > 0 else -5, -3.2, .1)
        for x in (4.2, 6.9, 9.8, 12.6, 15.5): s.tree(sx * (x + r.uniform(-.4, .4)), -4.3 + r.uniform(-.5, .5), r.uniform(1.9, 2.8), r.uniform(1.7, 2.4))
        for y in (-9.5, -12.2, -14.9, -17.6): s.palm(sx * 6.4, y, r.uniform(3.0, 3.6))
        for y in (-8, -10, -12, -14, -16): s.tree(sx * 5.2, y, .7, .8, leaves=140)
        for i in range(9): s.tree(sx * r.uniform(8, 18), r.uniform(-18, -6), r.uniform(1.8, 3), r.uniform(1.6, 2.6))
    s.cut(.02, 'hedge')
    for words, x, f in (('36 HOURS', 4.4, 2), ('NATIONAL LEVEL HACKATHON', 4.4, 3), ('191 TEAMS', 4.4, 1), ('950+ PARTICIPANTS', -4.4, 3), ('115 INSTITUTIONS', -4.4, 2), ('21 STATES', -4.4, 1)): B('white', x - 2.4, -.10, f + .03, x + 2.4, -.05, f + .37); say(s, words, .27, (x, -.115, f + .105), 'red' if x > 0 and f == 2 or x < 0 and f == 3 else 'ink')
    if sign: s.parts = hack(s, (0, -7.2, .60), .0033, 'white', 'red'); B('white', -1.35, -7.65, .40, 1.35, -6.8, .60)
    s.cut(.01, 'plates'); medal(s, (6.2, -.14, 5.06), .74); s.stick(5.8, .1, 4.3, .5, .03, 'white'); s.stick(6.6, .1, 4.3, .5, .03, 'white')
def front_light(s, k=1.0):
    s.fill(.02 * k, W); s.lamp('key', (-19, -13, 9), (0, -1, 2), 1200 * k, .4, W, 40); s.lamp('tower', (0, -3.3, .3), (0, -.9, 3.4), 35 * k, .3, W, 60); s.lamp('rim', (18, 14, 12), (0, 2, 3), 1500 * k, 1.5, C, 70)

def block(s, share=1.0):
    """Block 17 between its yellow neighbours, with the banner of the Hackfest hanging from the roof. share: how much of it has rolled down."""
    B = s.box; s.light_card('warm', (.95, .97, 1), 2.6); s.print('banner', 'banner.jpg'); floors = 6; half = 5.2; r = s.r
    B('cream', -half, 1.3, 0, half, 6, floors + .5)
    for f in range(1, floors + 1):
        B('white', -half, 0, f - .08, half, .12, f + (.42 if f < floors else .55)); B('grey', -half, .1, f - .08, half, 1.4, f)
        if f < floors:
            for i in range(2): B('dark', -half, .03, f + .48 + i * .08, half, .05, f + .495 + i * .08)
        for x in (-4.2, -2.1, 2.1, 4.2): B('cream', x - .12, .1, f - .55, x + .12, 1.35, f - .08); B('cream', x - .1, .5, f - 1, x + .1, .7, f)
        if f > 1:
            for x in (-3.2, -1.1, 1.1, 3.2): B('warm' if r.random() < .5 else 'dark', x - .38, 1.26, f - .82, x + .38, 1.31, f - .16)
    B('cream', -half, .0, 0, half, .25, 1.0); B('maroon', -half, -.03, 0, half, .0, .34)
    for x in (-3.4, 3.2): B('white', x - .5, -.05, .38, x + .5, .02, .88); B('dark', x - .43, -.06, .44, x + .43, -.04, .82); [B('white', x - .43 + i * .172, -.075, .44, x - .41 + i * .172, -.055, .82) for i in range(1, 5)]
    B('wood', -.35, -.05, .1, .15, .02, .85)
    for sx in (-1, 1):
        for i in range(6): a = sorted((sx * 1.6, sx * 4.8)); B('grey', a[0], -.03 - .26 * (i + 1), 0, a[1], -.03 - .26 * i, .30 - i * .05)
    B('ochre', -.55, -.06, 1.05, .55, .0, 1.25)
    for sx in (-1, 1):                                                 # the neighbours
        a, b = sorted((sx * 5.2, sx * 10)); B('ochre' if sx > 0 else 'cream', a, -13, 0, b, 1.5, 6.9); w = sx * 5.2
        for y in range(-12, 1, 2):
            for f in range(6):
                q = sorted((w - sx * .10, w + sx * .05)); B('white', q[0], y - .62, f + .22, q[1], y + .62, f + .92); q = sorted((w - sx * .13, w)); B('warm' if r.random() < .45 else 'dark', q[0], y - .52, f + .30, q[1], y + .52, f + .84)
        for f in range(1, 7): q = sorted((w - sx * .16, w)); B('white' if sx > 0 else 'ochre', q[0], -13, f - .03, q[1], 1.5, f + .05)
    s.cut(.010); s.text('BLOCK-17', 'Libre.ttf', .20, (0, -.075, 1.08), 'gold', .02, 1.1)
    s.sheet('road', [(-30, -30, 0), (30, -30, 0), (30, 6, 0), (-30, 6, 0)])
    for i, words in enumerate(THEMES): f = 6 - i // 2; x = (-3.0, 3.0)[i % 2]; say(s, words, .28, (x, -.012, f + (.10 if f < 6 else .14)), 'red' if i in (4, 8) else 'ink')
    # The cloth: hangs from the roof and still moves a little.
    wide, long, top = 1.36, 1.36 * 3000 / 720, 6.95; long = min(long, 5.6); nx, nz = 18, 90; v, f, uv = [], [], []
    wide = long * 720 / 3000
    for j in range(nz + 1):
        for i in range(nx + 1):
            x, d = i / nx - .5, j / nz * share; y = -.14 - .035 * math.sin(d * 11 + x * 3) * d - .03 * math.sin(x * 9 + d * 5) * (.3 + d) - .10 * d
            v.append((x * wide, y, top - d * long)); uv.append((i / nx, 1 - d))
    for j in range(nz):
        for i in range(nx): a = j * (nx + 1) + i; f.append((a, a + nx + 1, a + nx + 2, a + 1))
    me = bpy.data.meshes.new('cloth'); me.from_pydata(v, [], f); u = me.uv_layers.new(); [setattr(u.data[l.index], 'uv', uv[l.vertex_index]) for l in me.loops]; me.materials.append(s.mats['banner']); o = s.link('cloth', me); [setattr(p, 'use_smooth', True) for p in me.polygons]
    b = wide / 2 + .06; s.box('wood', -b, -.20, top - .03, b, -.12, top + .03); s.cut(.01, 'rod')
    if share < 1:
        c = bpy.data.meshes.new('roll'); s.stick(0, 0, 0, wide, .05 + .22 * (1 - share), 'navy', 1, 24); q = bpy.context.scene.objects[-1]; q.rotation_euler = (0, math.pi / 2, 0); q.location = (-wide / 2, -.2, top - share * long)
    for x, y in ((-4.2, -5), (4.3, -7.5)): s.tree(x, y, 2.2, 1.7)
def block_light(s, k=1.0):
    s.fill(.02 * k, W); s.lamp('key', (-3.8, -11, 9.5), (.2, 0, 3.8), 1500 * k, .25, W, 34, 'SPOT'); s.lamp('foot', (-.9, -2.2, .4), (0, -.1, 4.5), 45 * k, .2, C, 60); s.lamp('moon', (6, -3, 15), (0, 0, 2), 350 * k, 1.0, C, 60)

def arch(s):
    """The entrance of the campus and the avenue behind it, between its trees."""
    B = s.box; r = s.r; B('white', -6.2, -.45, 3.0, 6.2, .45, 4.15); B('white', -6.4, -.6, 4.15, 6.4, .6, 4.3)
    for x in (-5.4, -.75, .75, 5.4): B('white', x - .26, -.3, 0, x + .26, .3, 3.0)
    B('white', -.5, 2, 0, .5, 70, .16); B('white', -5.0, 1, 0, -4.8, 70, .12); B('white', 4.8, 1, 0, 5.0, 70, .12); B('cream', -9.4, -1.6, 0, -6.9, 1.2, 1.9); B('white', -9.6, -1.8, 1.9, -6.7, 1.4, 2.02); B('dark', -8.7, -1.63, .6, -7.6, -1.58, 1.4)
    for i in range(24): B('bark', -.3, 3 + i * 2.7, .1, .3, 3.6 + i * 2.7, .55)
    s.cut(.012); say(s, 'WELCOME TO', .30, (0, -.46, 3.74), 'ink', 'Libre.ttf'); s.text('CMR GROUP OF INSTITUTIONS', 'Libre.ttf', .52, (.35, -.47, 3.22), 'ink', .03, 1.02); cmr(s, (-5.45, -.47, 3.14), .00135)
    s.sheet('road', [(-60, -40, 0), (60, -40, 0), (60, 90, 0), (-60, 90, 0)])
    for i in range(26):
        for sx in (-1, 1): s.tree(sx * (6.0 + r.uniform(-.3, .5)), 2.5 + i * 2.4, r.uniform(4.2, 5.6), 1); s.tree(sx * (8.2 + r.uniform(-.6, 1.5)), 3 + i * 2.5, r.uniform(3.6, 5.2), 1)
def arch_light(s, k=1.0):
    s.fill(.018 * k, W); s.lamp('key', (-13, -10, 10), (1, 0, 2.8), 1700 * k, .3, W, 40); s.lamp('far', (0, 60, 16), (0, 12, 1), 9000 * k, 1.5, C, 60); s.lamp('side', (-20, 16, 10), (0, 12, 0), 2600 * k, .4, W, 70)

def old(s, share=1.0):
    """The sign of Hackfest 3.0. share 0: whole; 1: broken, its pieces lying on the ground. s.pieces keeps for every piece how it stood and how it lies."""
    B = s.box; r = s.r; j = load('torn.json'); T, R = Matrix.Translation, lambda d, axis: Matrix.Rotation(math.radians(d), 4, axis); up = R(90, 'X'); s.pieces = []
    B('black', -2.3, -1.0, 0, 2.3, 1.0, .22); B('black', -2.05, -.82, .22, 2.05, .82, 1.62); B('black', -2.35, -1.02, 1.62, 2.35, 1.02, 1.80); s.cut(.02)
    lean = .26; tear = lambda n, w: [(i / n * w - w / 2, (-1) ** i * r.uniform(.05, .17)) for i in range(n + 1)]; w = .60; deep = .36
    def bar(name, x, z0, z1, low, high):   # part of a leaning bar between two heights; torn edges as lists of points; its own origin in the middle
        mid = (z0 + z1) / 2; line = [(q + lean * (z0 + d - mid), -(z0 + d - mid)) for q, d in low] + [(q + lean * (z1 + d - mid), -(z1 + d - mid)) for q, d in reversed(high)]; o = s.shape(name, [line], 'black', deep); return o, T((x + lean * mid, 0, 1.80 + mid)) @ up
    flat = [(-w / 2, 0), (w / 2, 0)]; one, two = tear(7, w), tear(7, w)
    o, m = bar('stump', -1.35, 0, 1.55, flat, one); o.matrix_world = m
    def piece(o, whole, lies, start=0.0): s.pieces.append((o, whole, lies, start)); return o
    o, m = bar('left top', -1.35, 1.55, 4.0, one, flat); piece(o, m, T((-3.55, -1.75, deep / 2 + .01)) @ R(63, 'Z'), .25)
    o, m = bar('right low', .75, 0, 2.3, flat, two); piece(o, m, T((2.35, -.20, 1.62)) @ R(38, 'Y') @ R(-6, 'X') @ up, .55)
    o, m = bar('right top', .75, 2.3, 4.0, two, flat); piece(o, m, T((3.55, -2.0, deep / 2 + .01)) @ R(-28, 'Z'), .40)
    sc = .0047
    for i, (lies, start) in enumerate(((T((-1.35, -.52, 2.62)) @ R(52, 'Y') @ R(-7, 'X') @ up, .10), (T((1.25, -2.75, .07)) @ R(24, 'Z'), .0))):
        c = (sum(q[0] for q in j['arrow'][i]) / len(j['arrow'][i]), sum(q[1] for q in j['arrow'][i]) / len(j['arrow'][i])); o = s.shape('arrow', [j['arrow'][i]], 'red', .09, c, sc); piece(o, T(((c[0] - 455) * sc + .20, -.26, 3.95 - (c[1] - 437) * sc)) @ up, lies, start)
    for c, x, lies, start in (('C', -.62, T((-1.75, -2.55, .05)) @ R(28, 'Z'), .05), ('M', .12, T((.10, -2.05, .05)) @ R(-19, 'Z'), .15), ('R', .92, T((2.75, -3.25, .05)) @ R(-52, 'Z'), .02)): piece(s.text(c, 'Poppins-Bold.ttf', .66, (0, 0, 0), 'white', .04), T((x + .1, -.36, 3.72)) @ up, lies, start)
    for i, lies in enumerate((T((-.02, -.86, 1.03)) @ R(-9, 'Y') @ up, T((-.75, -3.35, .04)) @ R(38, 'Z'))): o = s.shape('heart', [j['heart'][i]], 'crimson', .07, (0, 0), .0165); piece(o, T((0, -.86, 1.03)) @ up, lies, .2)
    x = -1.62
    for i, c in enumerate('HACKFEST 3.0'):                            # the letters of the name; three have come off
        if c != ' ':
            o = s.text(c, 'Libre.ttf', .50, (0, 0, 0), 'white', .03, align='LEFT'); stands = T((x, -.86, .42)) @ up
            piece(o, stands, {1: T((x + .1, -.86, .36)) @ R(24, 'Y') @ up, 6: T((.55, -1.45, .035)) @ R(-34, 'Z'), 9: T((1.35, -1.55, .035)) @ R(47, 'Z')}.get(i, stands), .3)
            bpy.context.view_layer.update(); x += o.dimensions.x + .05
        else: x += .16
    s.text('I', 'Libre.ttf', .46, (0, -.86, 1.26), 'white', .03)
    v, f, mats = [], [], []                                             # crumbs of card
    for _ in range(170):
        a, q = r.uniform(0, 6.3), abs(r.gauss(0, 1.5)) + 1.1; c = Vector((q * math.cos(a) * 1.35, q * math.sin(a) - .5, 0)); k = r.uniform(.02, .085) * (1.5 if r.random() < .12 else 1); m = Matrix.Rotation(r.uniform(0, 6.3), 3, 'Z') @ Matrix.Rotation(r.uniform(-.5, .5), 3, 'X'); n = len(v); v += [tuple(c + m @ Vector((sx * k * r.uniform(.6, 1.3), sy * k * r.uniform(.4, 1.1), 0)) + Vector((0, 0, .035))) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; f.append((n, n + 1, n + 2, n + 3)); mats.append(r.choice((0, 0, 0, 1, 2)))
    me = bpy.data.meshes.new('crumbs'); me.from_pydata(v, [], f); [me.materials.append(s.card(m)) for m in ('black', 'red', 'white')]; me.polygons.foreach_set('material_index', mats); s.crumbs = s.link('crumbs', me)
    s.sheet('floor', [(-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0)]); s.sheet('wall', [(-24, 6, -1), (24, 6, -1), (24, 6, 18), (-24, 6, 18)]); fall(s, share)
def fall(s, share, bounce=.10):
    """Lets the pieces drop: the share of the way in time, for all of them; each begins a little later than the other."""
    for o, whole, lies, start in s.pieces:
        k = min(1, max(0, (share * 1.6 - start) / 1.0)); at = Vector(whole.translation).lerp(Vector(lies.translation), k); a, b = whole.translation.z, lies.translation.z; at.z = a + (b - a) * k * k + (bounce * math.sin((k - .8) * 15.7) * (1 - k) * 5 if .8 < k < 1 else 0)
        o.matrix_world = Matrix.Translation(at) @ whole.to_quaternion().slerp(lies.to_quaternion(), k ** 1.3).to_matrix().to_4x4()
    s.crumbs.hide_render = share < .5
def old_light(s, k=1.0): s.fill(.022 * k, W); s.lamp('key', (-5.5, -5, 8.5), (.2, -1.0, 1.4), 1500 * k, .22, W, 46, 'SPOT'); s.lamp('rim', (6, 4, 5), (0, 0, 2.2), 700 * k, .8, C, 80); s.lamp('low', (4.5, -7, 1.0), (0, -1, 1.2), 90 * k, .5, C, 70)

def hero(s):
    """The new sign: the H of the Hackfest large, the name before it."""
    parts = hack(s, (0, .1, 1.62), .0052, 'white', 'red'); s.box('maroon', -4.6, -1.5, 0, 4.6, 1.0, .5); s.box('red', -4.3, -1.3, .5, 4.3, .8, .62); s.box('black', -2.6, -.35, .62, 2.6, .6, 1.62); s.cut(.02); name = s.text('CMR HACKFEST 4.0', 'Poppins-Bold.ttf', .98, (0, -.95, .64), 'white', .10, 1.02); s.sheet('floor', [(-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0)]); return parts, name

def hall(s, lit=0):
    """The CMR auditorium, seen from the stage: blocks C, B and A of orange seats, the stepped ceiling with its rows of lights, the sign on the wall.
    lit: how many rows, from the front, have their colour already."""
    B = s.box; r = s.r; ROWS, STEP, RISE, HALF = 24, .98, .105, 14.0; s.light_card('bulb', (1, .98, .95), 26)
    def seat(mat):
        v, f = [], []; m = []
        def slab(pts, place, k):   # an outline of card, .07 thick
            n = len(v); c = len(pts); v.extend(place(x, y, -.035) for x, y in pts); v.extend(place(x, y, .035) for x, y in pts); f.append(tuple(n + i for i in range(c))); f.append(tuple(n + c + i for i in reversed(range(c)))); m.extend([k, k])
            for i in range(c): j = (i + 1) % c; f.append((n + i, n + c + i, n + c + j, n + j)); m.append(k)
        def rounded(w0, w1, h, q=.09): return [(-w0, 0), (w0, 0)] + [(w1 - q + q * math.cos(a), h - q + q * math.sin(a)) for a in (i * math.pi / 10 for i in range(6))] + [(-w1 + q - q * math.cos(a), h - q + q * math.sin(a)) for a in (i * math.pi / 10 for i in reversed(range(6)))]
        slab(rounded(.225, .255, .66), lambda x, y, d: (x, .10 + y * .22 + d, .40 + y), 0); slab(rounded(.225, .235, .44, .06), lambda x, y, d: (x, .12 - y, .40 + y * .10 + d), 0)
        for sx in (-1, 1): slab([(-.30, 0), (.12, 0), (.14, .60), (-.30, .60)], lambda x, y, d, sx=sx: (sx * .285 + d * .6, x + .02, y), 1)
        me = bpy.data.meshes.new('seat ' + mat); me.from_pydata(v, [], f); me.materials.append(s.card(mat)); me.materials.append(s.card('room')); me.polygons.foreach_set('material_index', m); return me
    s.seats = dict(plain=seat('white'), lit=seat('seat')); s.rows = []
    for k in range(ROWS):
        row = []; y, z = k * STEP, k * RISE; B('floor', -HALF, y - .45, 0, HALF, y + STEP - .45, max(.02, z))
        for x0, n in ((-12.6, 13), (-4.05, 14), (5.05, 13)):
            for i in range(n):
                if 13 <= k <= 14 and x0 == -4.05 and 4 <= i <= 9: continue   # the place of the technicians in the middle
                o = s.link('seat', s.seats['lit' if k < lit else 'plain']); o.location = (x0 + .31 + i * .63, y, z); row.append(o)
        s.rows.append(row)
    back = ROWS * STEP; B('wall', -HALF, back, 0, HALF, back + .2, 6.5); B('floor', -HALF, -16, -.05, HALF, -.4, 0)
    for n, x in (('C', -8.4), ('B', .3), ('A', 9.1)): B('sign', x - .42, back - .04, 3.72, x + .42, back, 4.24); s.text(n, 'Poppins-Bold.ttf', .44, (x, back - .05, 3.83), 'white', .01)
    for side in (-1, 1):                                               # walls of long bricks of card
        for j in range(13):
            y = -14 + r.uniform(-2, 0)
            while y < back:
                w = r.uniform(1.1, 2.6); c = r.random(); mat = 'dark' if c < .16 else 'seat' if c < .25 else 'ochre' if c < .45 else 'wall'; d = r.uniform(0, .05); a, b = sorted((side * (HALF - .02 - d), side * (HALF + .2))); B(mat, a, y, j * .5, b, y + w - .03, j * .5 + .47); y += w
    def rib(y, deep, up):                                              # peaked over the middle, lower at the walls
        low = [(-HALF, up - .75), (-5, up), (5, up), (HALF, up - .75)]; o = s.shape('rib', [[(x, -z) for x, z in low] + [(x, -z - .85) for x, z in reversed(low)]], 'wall', deep); o.location = (0, y, 0)
        for i in range(21): x = -13 + i * 1.3; z = up - max(0, abs(x) - 5) / 9 * .75 - .012; q = bpy.data.objects.new('bulb', bulb); s.scene.collection.objects.link(q); q.location = (x, y - deep * .18, z)
    bulb = bpy.data.meshes.new('bulb'); bulb.from_pydata([(math.cos(i * .5236) * .075, math.sin(i * .5236) * .075, 0) for i in range(12)], [], [tuple(range(12))]); bulb.materials.append(s.mats['bulb'])
    for i, y in enumerate((-4.5, 1.5, 7.5, 13.5, 19.5)): rib(y, 1.0, 6.0 - i * .12)
    B('dark', -HALF, -16, 6.75, HALF, back, 6.9); s.cut(.008)
    # The sign on the wall to the left looks into the room.
    turn = Matrix.Translation((-HALF + .10, 3.4, 2.5)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'); have = set(bpy.data.objects); cmr(s, (0, -.08, .25), .0082); s.box('white', -1.5, -.05, -.25, 1.5, .0, 3.1); s.cut(.02, 'plate'); bpy.context.view_layer.update()
    for o in set(bpy.data.objects) - have: o.matrix_world = turn @ o.matrix_world
def hall_light(s, k=1.0):
    s.fill(.012 * k, W)
    for i, y in enumerate((-4.5, 1.5, 7.5, 13.5, 19.5)): o = s.lamp(f'row{i}', (0, y - .2, 5.0), (0, y - .2, 0), 260 * k, 1, W, 150); o.data.shape = 'RECTANGLE'; o.data.size = 24; o.data.size_y = .3
    s.lamp('wash', (0, 21.5, 5.6), (0, 24, 3.2), 120 * k, 1, C, 120); s.lamp('stage', (5, -15, 5.5), (-2, 6, 1), 500 * k, .3, W, 60); s.lamp('sign', (-11.4, 1.5, 5.2), (-14, 3.4, 3.9), 40 * k, .2, W, 80)

def table(s):
    """The plans on the table, with cut parts of what is to come lying on them."""
    r = s.r; T, R = Matrix.Translation, lambda d, axis: Matrix.Rotation(math.radians(d), 4, axis); s.sheet('cream', [(-14, -9, 0), (14, -9, 0), (14, 14, 0), (-14, 14, 0)]); j = load('h.json')
    def lay(o, x, y, turn, up=.05): o.matrix_world = T((x, y, up)) @ R(turn, 'Z'); return o
    for i, (p, x, y, a) in enumerate(zip(j['bars'], (.9, 1.9, -.2, 2.9), (.4, 1.2, 1.9, -.5), (12, -24, 40, 8))): c = [sum(q[k] for q in p) / len(p) for k in (0, 1)]; lay(s.shape('bar', [p], 'white', .16, c, .0036), x, y, a, .09)
    c = [sum(q[k] for q in j['arrow'][0]) / len(j['arrow'][0]) for k in (0, 1)]; lay(s.shape('arrow', [j['arrow'][0]], 'red', .10, c, .0036), -.7, -.75, 18, .06)
    for c, x, y, a in (('C', -2.3, -.6, 24), ('M', -2.0, .55, -16), ('R', .75, -1.55, 31)): lay(s.text(c, 'Poppins-Bold.ttf', .62, (0, 0, 0), 'white', .05), x, y, a, .06)
    for i in range(7): s.box('white', -3.9 + r.uniform(-.05, .05), 1.6, i * .06, -2.6 + r.uniform(-.05, .05), 2.7, i * .06 + .045)
    for i in range(5): s.box('white', 3.3 + r.uniform(-.06, .06), .9, i * .06, 4.6, 2.2 + r.uniform(-.06, .06), i * .06 + .045)
    s.cut(.006)
    for x, y, a in ((-3.3, -1.7, 70), (3.6, -1.7, 110), (-.9, 3.0, 20)): o = s.tree(0, 0, 1.6, 1); o.matrix_world = T((x, y, .12)) @ R(a, 'Z') @ R(90, 'X') @ Matrix.Diagonal((1.6, 1.6, .8, 1))
    a, b = medal(s, (0, 0, 0), .62); turn = T((-.75, .75, .07)) @ R(-14, 'Z') @ R(-90, 'X')
    for o in (a, b): bpy.context.view_layer.update(); o.matrix_world = turn @ o.matrix_world

PHOTOS = [(-5.6, 2.75, 3.6, 2.7), (0, 2.75, 4.6, 3.45), (5.6, 2.75, 3.6, 2.7)]   # middle and size of the frames on the wall of the gallery
def gallery(s):
    """A long white room of card with frames on its wall. The photographs are put in when the film is cut: they are not part of this project's files."""
    B = s.box; B('wall', -14, .1, 0, 14, .3, 7); B('white', -14, -9, 6.4, 14, .3, 6.6); B('white', -14, .0, 0, 14, .1, .25)
    for x, z, w, h in PHOTOS:
        a, b, c, d = x - w / 2, x + w / 2, z - h / 2, z + h / 2; B('white', a, .03, c, b, .1, d)
        for q in ((a - .1, c - .1, b + .1, c), (a - .1, d, b + .1, d + .1), (a - .1, c, a, d), (b, c, b + .1, d)): B('dark', q[0], -.06, q[1], q[2], .1, q[3])
    for x in (-10, -2.9, 2.9, 10): B('white', x - .16, -.35, 0, x + .16, .1, 6.4)
    for i in range(12): B('white', -13 + i * 2.3, -8.6, 6.0, -12.7 + i * 2.3, 0, 6.4)
    s.cut(.012); s.sheet('road', [(-14, -9, 0), (14, -9, 0), (14, .3, 0), (-14, .3, 0)])
