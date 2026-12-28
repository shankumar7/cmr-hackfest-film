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

def hack(s, at, scale, bars='white', arrow='crimson', word='CMR', rim=0.0):
    """The H of the Hackfest: bars, arrow, letters. Returns them in this order."""
    j = load('h.json'); mid, foot = 465, 768; out = []
    for p in j['bars']:
        o = s.shape('bar', [p], bars, .16, (mid, foot), scale); o.location = at; out.append(o)
        if rim: e = s.shape('edge', [p], 'white', .02, (mid, foot), scale, rim); e.parent = o; e.rotation_euler = (0, 0, 0); e.location = (0, 0, -.10)   # a white edge behind the black card, to be seen before any wall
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
    if sign: s.parts = hack(s, (0, -7.2, .60), .0033, 'ink', 'red', rim=.045); B('white', -1.35, -7.65, .40, 1.35, -6.8, .60)
    s.cut(.01, 'plates'); medal(s, (6.2, -.14, 5.06), .74); s.stick(5.8, .1, 4.3, .5, .03, 'white'); s.stick(6.6, .1, 4.3, .5, .03, 'white')
def front_light(s, k=1.0):
    s.fill(.02 * k, W); s.lamp('key', (-19, -13, 9), (0, -1, 2), 1200 * k, .4, W, 40); s.lamp('tower', (0, -3.3, .3), (0, -.9, 3.4), 35 * k, .3, W, 60); s.lamp('rim', (18, 14, 12), (0, 2, 3), 1500 * k, 1.5, C, 70)

def block(s, share=1.0):
    """Block 4 between its yellow neighbours, with the banner of the Hackfest hanging from the roof. share: how much of it has rolled down."""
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
    s.cut(.010); s.text('BLOCK-4', 'Libre.ttf', .20, (0, -.075, 1.08), 'gold', .02, 1.1)
    s.sheet('road', [(-30, -30, 0), (30, -30, 0), (30, 6, 0), (-30, 6, 0)])
    s.names = []   # hidden until their own shot, so that nobody has read them before
    for i, words in enumerate(THEMES): f = 6 - i // 2; x = (-3.0, 3.0)[i % 2]; s.names.append(say(s, words, .28, (x, -.012, f + (.10 if f < 6 else .14)), 'red' if i in (4, 8) else 'ink')); s.names[-1].hide_render = True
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

def hall(s, lit=0, stage=False, past=None):
    """The CMR auditorium, seen from the stage: blocks C, B and A of orange seats, the stepped ceiling with its rows of lights, the sign on the wall.
    lit: how many rows, from the front, have their colour already. stage: with the stage and with people in the seats."""
    B = s.box; r = s.r; ROWS, STEP, RISE, HALF = 24, .98, .105, 14.0; s.light_card('bulb', (1, .98, .95), 26)
    def seat(mat):
        v, f = [], []; m = []
        def slab(pts, place, k):   # an outline of card, .07 thick
            n = len(v); c = len(pts); v.extend(place(x, y, -.035) for x, y in pts); v.extend(place(x, y, .035) for x, y in pts); f.append(tuple(n + i for i in range(c))); f.append(tuple(n + c + i for i in reversed(range(c)))); m.extend([k, k])
            for i in range(c): j = (i + 1) % c; f.append((n + i, n + c + i, n + c + j, n + j)); m.append(k)
        def rounded(w0, w1, h, q=.09): return [(-w0, 0), (w0, 0)] + [(w1 - q + q * math.cos(a), h - q + q * math.sin(a)) for a in (i * math.pi / 10 for i in range(6))] + [(-w1 + q - q * math.cos(a), h - q + q * math.sin(a)) for a in (i * math.pi / 10 for i in reversed(range(6)))]
        slab(rounded(.225, .255, .66), lambda x, y, d: (x, .10 + y * .22 + d, .40 + y), 0); slab(rounded(.200, .222, .60, .07), lambda x, y, d: (x, .155 + y * .22 + d * .7, .415 + y), 1); slab(rounded(.225, .235, .44, .06), lambda x, y, d: (x, .12 - y, .40 + y * .10 + d), 0)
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
    if stage: platform(s, HALF, past)
    # The sign on the wall to the left looks into the room.
    turn = Matrix.Translation((-HALF + .10, 3.4, 2.5)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'); have = set(bpy.data.objects); cmr(s, (0, -.08, .25), .0082); s.box('white', -1.5, -.05, -.25, 1.5, .0, 3.1); s.cut(.02, 'plate'); bpy.context.view_layer.update()
    for o in set(bpy.data.objects) - have: o.matrix_world = turn @ o.matrix_world
def platform(s, half, past=None):
    """The stage: a front of wooden planks, the black wall with the two shining signs of CMR, the screen, sofas, a desk and the projector.
    past: 'vine', 'honour' or 'group', a scene of the last edition; otherwise the welcome to this one."""
    B = s.box; r = s.r; F, K, H = -3.4, -11.0, .95; x = -half + 1.6
    B('sand', -half + 1.6, K, 0, half - 1.6, F, H); B('white', -half + 1.5, F - .02, H - .05, half - 1.5, F + .10, H + .03)
    while x < half - 1.65: w = min(r.uniform(.16, .34), half - 1.6 - x); d = r.uniform(0, .035); B(r.choice(('wood', 'sand', 'grey', 'cream')), x, F, .02, x + w - .012, F + .03 + d, H - .05); x += w
    B('black', -half, K - .2, 0, half, K, 7); 
    for sx in (-1, 1): a, b = sorted((sx * (half - 1.6), sx * half)); B('black', a, K, 0, b, F + .4, 7)
    s.light_card('screen', (.95, .97, 1), 0).node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.20, .21, .22, 1); s.light_card('letters', (.62, .002, .008), 0); B('dark', -3.75, K, 1.95, 3.75, K + .06, 5.75); B('screen', -3.65, K, 2.05, 3.65, K + .09, 5.65)
    for n, c in (('green', (.03, .50, .16)), ('orange', (1, .10, .01)), ('navy', (.02, .13, 1))): s.light_card(n, c, 0)
    back = Matrix.Rotation(math.pi, 4, 'Z')
    for x in (-7.3, 7.3):
        have = set(bpy.data.objects); cmr(s, (0, 0, 0), .0074); bpy.context.view_layer.update()
        for o in set(bpy.data.objects) - have: o.matrix_world = Matrix.Translation((x, K + .10, 2.55)) @ back @ o.matrix_world
        for i in (0, 1):                                              # sofas
            a = x - 2.15 + i * 2.2; B('board', a, K + .5, H + .08, a + 2.05, K + 1.45, H + .42); B('board', a, K + .3, H + .08, a + 2.05, K + .62, H + .92)
            for q in (a, a + 1.85): B('white', q, K + .4, H + .08, q + .20, K + 1.5, H + .64)
            for q in (.24, 1.03): B('white', a + q, K + .62, H + .42, a + q + .76, K + 1.42, H + .54)
    if past != 'vine': B('wood', 4.25, -5.7, H, 5.05, -5.1, H + 1.12); B('white', 4.18, -5.75, H + 1.12, 5.12, -5.02, H + 1.18)
    for x in (-2.6, 2.6) if past != 'vine' else (): B('ink', x - .35, F - .75, H + .03, x + .35, F - .30, H + .36)
    B('white', -.22, 2.1, 4.30, .22, 2.6, 4.52); B('white', -.02, 2.33, 4.5, .02, 2.37, 6.3); B('ink', 7.4, -2.2, 4.0, 8.0, -1.7, 5.2)
    s.words = []; turn = (math.pi / 2, 0, math.pi)
    if past: s.mats['screen'].node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (.055, .058, .068, 1); s.mats['screen'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.07, .075, .085, 1); s.light_card('pale', (.85, .87, .90), 0)
    slide = [('CMR COLLEGE OF ENGINEERING & TECHNOLOGY', .27, 0, 5.18, 'pale'), ('CMR', .62, 0, 3.98 if past == 'vine' else 4.42, 'pale'), ('HACKFEST 3.0', 1.02, 0, 2.98 if past == 'vine' else 3.52, 'letters')] if past else [('TO EVERY TEAM', .56, 0, 4.50, 'letters'), ('ALL THE BEST', 1.30, 0, 2.90, 'letters')]
    for words, size, x, z, mat in slide: s.words.append(s.text(words, 'stencil.ttf', size, (x, K + .13, z), mat, .006, 1.06, turn=turn, bevel=0))
    r2 = __import__('random').Random(8)
    for k, row in enumerate(s.rows):
        for o in row:
            if r2.random() < (.60 if not past else .10) and not (k in (13, 14, 15) and abs(o.location.x) < 1.0) and not (past and k < 3):
                body = r2.choice(('white', 'white', 'board', 'grey', 'red')); h = 1.62 * r2.uniform(.94, 1.05); p = s.link('sitting', figure(s, 'sit', body, body)); p.scale = (h * 1.12, h, h); p.location = (o.location.x, o.location.y - .10, o.location.z - .30); p.rotation_euler = (0, math.radians(r2.uniform(-4, 4)), math.radians(r2.uniform(-12, 12)))
    def on(x, y, high, turn, kind, z=H): person(s, x, y, high, turn, kind, sarees=0 if past == 'honour' else .3); s.people[-1] = (*s.people[-1][:9], z)
    s.mixed = past in ('honour', 'group')
    if past: memory(s, past, on, F, K, H)
    else: on(5.9, -5.0, 1.70, 180, 'cheer')
    s.cut(.008, 'stage')
def memory(s, scene, on, F, K, H):
    """Scenes of the last edition: the sign with its vines, the honours on the stage, the picture of all together."""
    B = s.box; r = s.r
    if scene == 'group':                                              # three rows stand, one sits on the edge of the stage; boards for the winners
        B('grey', -6.2, -8.9, H, 6.2, -7.7, H + .62); B('grey', -6.2, -7.7, H, 6.2, -6.6, H + .32)
        for y, z, n, w in ((-8.2, H + .62, 19, 5.9), (-7.1, H + .32, 20, 6.0), (-5.9, H, 19, 5.8), (-4.8, H, 18, 5.6)):
            for i in range(n): on(-w + 2 * w * i / (n - 1) + r.uniform(-.07, .07), y + r.uniform(-.10, .10), 1.62, 180, r.choice(('stand', 'cheer', 'clap', 'cheer')), z)
        for i in range(17): on(-5.6 + i * .70 + r.uniform(-.05, .05), F + .16, 1.60, 180, 'clap' if i % 3 else 'cheer', H - .74)
        for x in (-5.0, -3.1, .35, 3.4, 5.2): q = r.uniform(-.05, .05); B('board', x - .78, F + .34, H - .28 + q, x + .78, F + .37, H + .42 + q); s.text('HACKFEST 3.0', 'stencil.ttf', .20, (x, F + .375, H + .10 + q), 'red', .004, 1.05, turn=(math.pi / 2, 0, math.pi), bevel=0); B('ink', x - .5, F + .371, H - .06 + q, x + .5, F + .376, H - .03 + q)
        return
    if scene == 'honour':                                             # one is given a shawl and a present, the others applaud
        xs = [-5.5, -4.6, -3.75, -2.95, -2.0, .55, 1.6, 2.7, 3.65, 4.6, 5.5]
        for i, x in enumerate(xs): on(x, -6.3 + r.uniform(-.12, .12), 1.72, 180 + x * 2.5, 'clap' if i % 3 else 'stand')
        on(-.36, -6.05, 1.74, 146, 'hold'); on(-1.26, -6.05, 1.70, 214, 'hold'); B('wood', -1.02, -5.86, H + 1.00, -.62, -5.54, H + 1.06); B('red', -.94, -5.80, H + 1.06, -.70, -5.60, H + 1.18)
        o = s.people[-1][0]; h = o.scale[0]
        for loop, y in (([(-.150, .775), (-.060, .815), (-.035, .40), (-.165, .36)], -.075), ([(.060, .815), (.150, .775), (.165, .36), (.035, .40)], -.075), ([(-.150, .80), (.150, .80), (.165, .36), (-.165, .36)], .062)):   # the shawl
            q = s.shape('shawl', [[(x, -z) for x, z in loop]], 'seat', .022, bevel=.002); q.parent = o; q.location = (0, y, 0)
        flowers(s, (1.9, F - .55, H), .5); return
    for row in s.rows[:4]:
        for o in row: o.hide_render = True
    for x in (6.5, 5.72, 4.94, 3.50):                                  # the guests in their chairs
        on(x, -7.3, 1.66, 180, 'sit', H - .37); B('board', x - .36, -7.7, H, x + .36, -6.95, H + .42); B('board', x - .36, -7.8, H, x + .36, -7.62, H + .95); [B('board', x + q - .06, -7.7, H, x + q + .06, -6.95, H + .62) for q in (-.38, .38)]
        for q in (-.10, .10): B('ink', x + q - .07, -7.4, H + .42, x + q + .07, -6.78, H + .55); B('ink', x + q - .06, -6.90, H, x + q + .06, -6.76, H + .45)
    s.stick(6.1, -6.1, H + .56, .06, .46, 'wood', 1, 24); s.stick(6.1, -6.1, H, .56, .10, 'wood', 1.6, 12); s.stick(6.1, -6.1, H, .07, .34, 'wood', .7, 16); flowers(s, (6.1, -6.1, H + .74), .20, False)
    me = bpy.data.meshes.new('monitor'); side = [(-3.55, 0), (-4.45, 0), (-4.35, .78), (-3.95, .84), (-3.55, .30)]; n = len(side); me.from_pydata([(x, y, H + z) for x in (.95, 2.35) for y, z in side], [], [tuple(range(n)), tuple(n + i for i in reversed(range(n)))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]); s.link('monitor', me, 'grey'); B('ink', 1.05, -3.545, H + .04, 2.25, -3.53, H + .26)
    # The sign, measured from a photograph: u goes to the right as the hall sees it, the arrow's middle is 1.25 high.
    X, Y, M = 3.75, -2.2, 1.25; at = lambda u, y, z: (X - u, Y + y, z); post = lambda u0, u1, high: B('black', X - u1, Y - .17, 0, X - u0, Y + .17, high)
    post(-.516, -.177, 2.00); post(.25, .59, 2.23); B('black', X - .8, Y - .4, 0, X + .8, Y + .4, .10)
    o = s.shape('arrow', [[(x, -z) for x, z in ((-.52, -.02), (-.42, .15), (.18, .15), (.18, .245), (.475, 0), (.18, -.245), (.18, -.15), (-.44, -.15))]], 'red', .06, bevel=.010); o.rotation_euler = (math.pi / 2, 0, math.pi); o.location = at(0, .21, M)
    o = s.text('CMR', 'Poppins-Bold.ttf', .43, at(-.09, .25, M - .102), 'white', .016, 1.02, turn=(math.pi / 2, 0, math.pi)); o.scale = (.74, 1, 1)
    leaf = bpy.data.meshes.new('leaf'); leaf.from_pydata([(0, 0, 0)] + [(math.cos(a) * (1 if i else .75), .16 * abs(math.sin(a)), math.sin(a)) for i, a in enumerate(k * 6.2832 / 14 for k in range(14))], [], [(0, 1 + i, 1 + (i + 1) % 14) for i in range(14)]); leaf.materials.append(s.card('vine'))
    def string(u, top, y=.20, foot=.12):                               # a stem with round leaves on both sides of it
        z = foot; k = 0; s.stick(X - u, Y + y - .012, foot, top - foot, .005, 'vine')
        while z < top:
            q = r.uniform(.036, .052); side = -1 if k % 2 else 1
            if not (abs(z - M) < .14 and -.42 < u < .12): o = put(s, leaf, at(u + side * r.uniform(.030, .052), y + (.09 if abs(z - M) < .25 and -.45 < u < .45 else .012), z), q); o.rotation_euler = (r.uniform(-.45, .45), r.uniform(0, 6.3), r.uniform(-.55, .55))
            z += r.uniform(.070, .105); k += 1
    for u, top in ((-.56, 1.95), (-.47, 1.90), (-.12, 2.05), (.0, 1.45), (.40, 2.32), (.62, 2.10)): string(u, top)
    flowers(s, at(-.33, .06, 2.10), .25, False, 'cream2', 17, (.050, .075)); flowers(s, at(-.33, .10, 2.03), .27, False, 'vine', 26, (.035, .055), leaf); flowers(s, at(.28, .22, .66), .20, False, 'white', 9, (.095, .125)); flowers(s, at(.28, .16, .62), .25, False, 'vine', 16, (.040, .055), leaf)
def sheet_wall(s): s.sheet('wall', [(-14, 3.2, -1), (14, 3.2, -1), (14, 3.2, 9), (-14, 3.2, 9)]); s.sheet('floor', [(-14, -12, 0), (14, -12, 0), (14, 3.2, 0), (-14, 3.2, 0)])
def tribute(s, round_at, card, sign):
    """A wall for one person: a red round of card, before it a white card that carries a photograph, beside it the sign of the Hackfest. round_at: middle of the round; card: its width and height; sign: where the sign stands. The photograph is put in when the film is cut."""
    B = s.box; r = s.r; s.sheet('wall', [(-14, 3.2, -1), (14, 3.2, -1), (14, 3.2, 9), (-14, 3.2, 9)]); s.sheet('floor', [(-14, -12, 0), (14, -12, 0), (14, 3.2, 0), (-14, 3.2, 0)])
    for q, y, mat in ((1.66, 2.86, 'white'), (1.54, 2.74, 'red')): o = s.shape('round', [[(q * math.cos(i * 6.2832 / 96), q * math.sin(i * 6.2832 / 96)) for i in range(96)]], mat, .08); o.location = (round_at[0], y, round_at[1])
    for i in range(7): x = -6.4 + i * 2.15; B('white', x, 2.95, 0, x + .10, 3.2, 8)
    B('white', -14, 2.7, 0, 14, 3.2, .22); s.cut(.012); parts = hack(s, (sign, 1.7, .30), .0024, 'ink', 'red', rim=.032); B('board', sign - 1.15, 1.3, 0, sign + 1.15, 2.1, .30); s.cut(.012, 'foot')
    w, h = card[0] / 2 + .12, card[1] / 2 + .12; B('white', -w, -.035, -h, w, .035, h); s.photo = list(s.cut(.008, 'photo').values())[0]
def night(s):
    """The Hackfest itself: teams at their tables, computers, a clock and the hours on the wall. The camera looks towards +Y."""
    B = s.box; r = s.r; s.light_card('page', (.80, .90, 1), 2.6); s.light_card('tube', (1, .98, .95), 9); s.mixed = True; X, BACK = (-5.4, -1.8, 1.8, 5.4), 15.0
    B('floor', -11, -6, -.05, 11, BACK, 0); B('wall', -11, BACK, 0, 11, BACK + .2, 6.2); B('dark', -11, -6, 6.1, 11, BACK, 6.3)
    for i in range(9): B('white', -11 + i * 2.7, BACK - .10, 0, -10.84 + i * 2.7, BACK, 6.2)
    B('wall', 10.8, -6, 0, 11, BACK, 6.2)
    for i in range(8): B('white', -11.1, -6 + i * 3, 0, -10.8, -5.4 + i * 3, 6.2)          # the left side is open between its pillars: there the days come in
    B('white', -11.1, -6, 0, -10.8, BACK, .9); B('white', -11.1, -6, 5.2, -10.8, BACK, 6.2)
    for j, y in enumerate((1.6, 4.7, 7.8, 10.9)):
        for x in X:
            a, b = x - 1.32, x + 1.32; B('white', a, y - .50, .71, b, y + .50, .76)
            for q in (a + .06, b - .12): B('grey', q, y - .44, 0, q + .06, y - .38, .71); B('grey', q, y + .38, 0, q + .06, y + .44, .71)
            B('ink', a + .1, y - .05, 5.78, b - .1, y + .05, 5.86); B('tube', a + .14, y - .035, 5.76, b - .14, y + .035, 5.78)
            for q in (a + .3, b - .3): B('ink', q, y - .01, 5.86, q + .02, y + .01, 6.1)
            for side in (-1, 1):
                for k in (-.84, 0, .84):
                    if r.random() < .12: continue
                    px = x + k + r.uniform(-.08, .08); up = r.random() < .16; kind = r.choice(('stand', 'clap', 'stand')) if up else 'sit'; person(s, px, y + side * (.80 if up else .72), 1.66, 180 if side < 0 else 0, kind, sarees=0)
                    if not up: s.people[-1] = (*s.people[-1][:9], -.30); B('grey', px - .19, y + side * .74 - .17, 0, px + .19, y + side * .74 + .17, .47)
                    if r.random() < .78:
                        c = px + r.uniform(-.05, .05); n = y + side * .16; m = y + side * .39; B('board', c - .17, min(n, m), .76, c + .17, max(n, m), .777); B('ink', c - .175, n - .008, .765, c + .175, n + .008, .995); q = n + side * .009; B('page', c - .16, min(n, q), .78, c + .16, max(n, q), .985)
                    elif r.random() < .6: c = px; m = y + side * .3; B('white', c - .15, m - .10, .76, c + .15, m + .10, .768)
            for _ in range(3): c, m = x + r.uniform(-1.1, 1.1), y + r.uniform(-.08, .08); B(r.choice(('red', 'white', 'red')), c - .032, m - .032, .76, c + .032, m + .032, .865)
    s.cut(.006); at = Vector((1.7, BACK - .16, 3.95)); ring = lambda q, n=72: [(q * math.cos(i * 6.2832 / n), q * math.sin(i * 6.2832 / n)) for i in range(n)]
    for mat, q, d in (('ink', 1.12, 0), ('white', 1.03, .04)): o = s.shape('clock', [ring(q)], mat, .06); o.location = at - Vector((0, d, 0))
    for i in range(12): a = i * math.pi / 6; o = s.shape('mark', [[(-.028, -.95), (.028, -.95), (.028, -.76 if i % 3 else -.68), (-.028, -.76 if i % 3 else -.68)]], 'ink', .03); o.location = at - Vector((0, .08, 0)); o.rotation_euler = (math.pi / 2, a, 0)
    s.hand = s.shape('hand', [[(-.05, .16), (.05, .16), (.022, -.80), (-.022, -.80)]], 'red', .03); s.hand.location = at - Vector((0, .12, 0)); o = s.shape('hub', [ring(.085, 24)], 'red', .05); o.location = at - Vector((0, .13, 0))
    s.text('HOUR', 'stencil.ttf', .62, (5.2, BACK - .13, 4.62), 'ink', .02); s.hours = [s.text(f'{i:02}', 'stencil.ttf', 1.75, (5.2, BACK - .13, 3.02), 'red', .03) for i in range(1, 37)]
def hours(s, h):
    """h: how many of the 36 hours are over; they begin at six in the morning. The hand, the number, and the light of a day, a night and a day."""
    h = min(35.999, h); clock = (6 + h) % 24; s.hand.rotation_euler = (math.pi / 2, clock * math.pi / 6, 0); day = max(0, math.cos((clock - 12.5) / 24 * 2 * math.pi)) ** .7
    for i, o in enumerate(s.hours): o.hide_render = i != int(h)
    s.fill(.012 + .10 * day, W); a = (clock - 12.5) / 12      # from -1 to 1 around noon
    s.lamp('sun', (-24, 5 - 14 * a, 11), (0, 6 + 3 * a, .8), 9000 * day, .5, (1, .98, .95), 60)
    for i, y in enumerate((1.6, 4.7, 7.8, 10.9)): o = s.lamp(f'desk{i}', (0, y, 5.6), (0, y, 0), 420 * (1 - .75 * day), 1, W, 150); o.data.shape = 'RECTANGLE'; o.data.size = 13; o.data.size_y = .15
    s.lamp('wall', (0, 10, 5.6), (0, 15, 4.2), 150 * (1 - .4 * day), 1.0, W, 100); glow(s, 'tube', 9 * (1 - .8 * day)); glow(s, 'page', 2.6 - 1.2 * day)
def team(s):
    """The coordinators: two of the faculty and five of the students. Their names are laid in by cut.py."""
    B = s.box; r = s.r; B('white', -9, 2.6, 0, 9, 2.8, 7); s.mixed = True; ring = [(1.42 * math.cos(i * 6.2832 / 96), 1.42 * math.sin(i * 6.2832 / 96)) for i in range(96)]
    for i in range(10): B('white', -8.6 + i * 1.9, 2.46, 0, -8.5 + i * 1.9, 2.6, 7)
    for x in (-2.55, 2.0): o = s.shape('round', [[(a * 1.06, b * 1.06) for a, b in ring]], 'white', .06); o.location = (x, 2.40, 1.35); o = s.shape('round', [ring], 'red', .06); o.location = (x, 2.34, 1.35)
    s.cut(.01)
    for x, y, h, body, kind in ((-3.02, 1.3, 1.86, ('board', 'ink'), 'stand'), (-2.06, 1.3, 1.80, ('white', 'ink'), 'clap'), (.42, 1.35, 1.66, ('red', 'ink'), 'cheer'), (1.20, 1.2, 1.72, ('ink', 'grey'), 'stand'), (1.98, 1.3, 1.62, ('white', 'ink'), 'clap'), (2.78, 1.2, 1.70, ('grey', 'ink'), 'stand'), (3.56, 1.35, 1.66, ('ink', 'red'), 'cheer')):
        o = s.link('person', figure(s, kind, *body)); o.scale = (h, h, h); s.__dict__.setdefault('people', []).append((o, None, x, y, h, 0, (0, 0), r.random(), 'stand', 0.0))
def tribute_light(s, k=1.0): s.fill(.022 * k, W); s.lamp('key', (-6.5, -6, 7.5), (-.6, 2, 2.2), 330 * k, .22, W, 60); s.lamp('side', (7, -4, 3), (1, 2.5, 2), 45 * k, .6, C, 70)
def flowers(s, at, q, pot=True, mat='white', n=16, size=(.075, .115), shape=None):
    """A bunch of card flowers."""
    r = s.r; x, y, z = at
    if pot: s.stick(x, y, z, .55, .17, 'black', 1.15, 12); z += .72; q = .30
    kept = s.__dict__.setdefault('petals', {})
    if not shape and mat not in kept:
        v, f = [], []
        for ring, (long, up, c) in enumerate(((1.0, .15, 7), (.72, .45, 6), (.42, .70, 5))):
            for i in range(c): a = i * 6.2832 / c + ring * .5; e, w = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)); m = len(v); v += [(0, 0, 0), (e[0] * long * .62 + w[0] * .46 * long, up * .7, e[1] * long * .62 + w[1] * .46 * long), (e[0] * long, up, e[1] * long), (e[0] * long * .62 - w[0] * .46 * long, up * .7, e[1] * long * .62 - w[1] * .46 * long)]; f.append((m, m + 1, m + 2, m + 3))
        kept[mat] = bpy.data.meshes.new('flower'); kept[mat].from_pydata(v, [], f); kept[mat].materials.append(s.card(mat))
    for i in range(n): a, d = i * 2.4, q * math.sqrt((i + .3) / n); o = put(s, shape or kept[mat], (x + d * math.cos(a), y + .12 * (1 - i / n) + r.uniform(0, .05), z + d * math.sin(a) * .85), r.uniform(*size)); o.rotation_euler = (r.uniform(-.4, .4), r.uniform(0, 6), r.uniform(-.5, .5))
def glow(s, name, k): s.mats[name].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = k
def stage_light(s, room, signs, screen):
    """room: the lamps of the ceiling and the stage; signs: the two flowers; screen: the picture on the wall with the welcome."""
    s.fill(.014 * room, W)
    for i, y in enumerate((-4.5, 1.5, 7.5, 13.5, 19.5)): o = s.lamp(f'row{i}', (0, y - .2, 5.0), (0, y - .2, 0), (330 if i == 0 else 105) * room, 1, W, 150); o.data.shape = 'RECTANGLE'; o.data.size = 24; o.data.size_y = .3
    s.lamp('stage', (0, -3.0, 5.6), (0, -9, 1), 420 * room, .5, W, 110); s.lamp('beam', (0, -10.7, 3.8), (0, 4, .8), (60 if 'pale' in s.mats else 520) * screen, 3.2, C, 150); s.lamp('backs', (-9, 20, 5.2), (0, 6, .8), 170 * room, .4, W, 90)
    glow(s, 'bulb', 26 * (.1 + .9 * room)); glow(s, 'screen', .92 * screen); glow(s, 'letters', (.5 if 'pale' in s.mats else .16) * screen); 'pale' in s.mats and glow(s, 'pale', .8 * screen); glow(s, 'green', .55 * signs); glow(s, 'orange', .75 * signs); glow(s, 'navy', 1.1 * signs)
    for o in s.words: o.hide_render = screen < .02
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

# People: figures without faces, glued together from layers of card, one unit high. They look towards -Y.
def limb(a, b, q0, q1, n=5):
    """The outline of an arm or a leg from a to b, round at its ends."""
    w = math.atan2(b[1] - a[1], b[0] - a[0]); return [(c[0] + q * math.cos(w + h + i * math.pi / n), c[1] + q * math.sin(w + h + i * math.pi / n)) for c, q, h in ((b, q1, -math.pi / 2), (a, q0, math.pi / 2)) for i in range(n + 1)]
oval = lambda x, z, a, b, n=18: [(x + a * math.cos(i * 6.2832 / n), z + b * math.sin(i * 6.2832 / n)) for i in range(n)]
def figure(s, pose, body='white', second='grey', saree=False, bag=None):
    """pose: stand, cheer, clap, hold, step0, step1, sit. Every kind of figure is cut only once."""
    kept = s.__dict__.setdefault('figures', {}); key = (pose, body, second, saree, bag)
    if key in kept: return kept[key]
    P = [(oval(0, .915, .060, .076), -.035, .035, 0), (limb((0, .78), (0, .87), .034, .028), -.024, .024, 0), ([(-.135, .755), (-.095, .80), (.095, .80), (.135, .755), (.098, .49), (-.098, .49)][::-1], -.045, .045, 0)]
    if saree:
        P += [([(-.095, .52), (.095, .52), (.150, .02), (-.150, .02)][::-1], -.055, .055, 1), ([(-.125, .79), (-.050, .81), (.112, .46), (.060, .42)][::-1], -.062, -.046, 1), (oval(.0, .925, .072, .078), .036, .060, 3), (limb((-.10, .77), (-.13, .30), .030, .045), .046, .060, 1)]
    elif pose == 'sit': P += [(oval(0, .930, .066, .070), .010, .050, 3)]
    else:
        for sx, up in ((-1, .10 if pose == 'step0' else 0), (1, .10 if pose == 'step1' else 0)): P += [(limb((sx * .050, .50), (sx * .062, .05 + up), .052, .034), -.036, .036, 1), (limb((sx * .058, .022 + up), (sx * .100, .020 + up), .024, .019), -.058, .036, 1)]
        P += [(oval(0, .945, .064, .056), .010, .046, 3)]
    A = dict(stand=((.165, .60), (.150, .43)), cheer=((.225, .87), (.180, 1.05)), clap=((.185, .62), (.045, .69)), hold=((.180, .60), (.095, .56)), sit=((.170, .60), (.120, .50))).get(pose)
    for sx in (-1, 1):
        e, h = A or ((.170, .61), (.165 - .03 * sx * (1 if pose == 'step0' else -1), .46)); q = (sx * .125, .755); e, h = (sx * e[0], e[1]), (sx * h[0], h[1]); y = -.030 if pose in ('clap', 'hold') else 0; P += [(limb(q, e, .034, .028), y - .026, y + .026, 0), (limb(e, h, .028, .024), y - .036, y + .020, 0)]
    if bag: P += [([(-.095, .74), (-.070, .78), (.070, .78), (.095, .74), (.100, .52), (-.100, .52)][::-1], .046, .120, 2), ([(-.065, .65), (.065, .65), (.065, .54), (-.065, .54)][::-1], .120, .142, 2)]
    v, f, m = [], [], []
    for loop, y0, y1, k in P:
        n, c = len(v), len(loop); v += [(x, y0, z) for x, z in loop] + [(x, y1, z) for x, z in loop]; f += [tuple(n + i for i in range(c)), tuple(n + c + i for i in reversed(range(c)))] + [(n + i, n + c + i, n + c + (i + 1) % c, n + (i + 1) % c) for i in range(c)]; m += [k] * (c + 2)
    me = bpy.data.meshes.new('figure'); me.from_pydata(v, [], f); [me.materials.append(s.card(k)) for k in (body, second, bag or 'red', 'ink')]; me.polygons.foreach_set('material_index', m); me.validate(); kept[key] = me; return me
def person(s, x, y, high, turn=0.0, kind='stand', go=(0, 0), sarees=.42):
    """turn: degrees, 0 looks towards -Y. kind 'walk' moves 'go' units a second. live() moves them all."""
    r = s.r; body, second = r.choice((('grey', 'ink'), ('white', 'ink'), ('ink', 'grey'), ('board', 'ink'), ('grey', 'white'), ('white', 'red')) if s.__dict__.get('mixed') else (('white', 'grey'), ('white', 'white'), ('board', 'ink'), ('white', 'ink'), ('grey', 'white'), ('white', 'red'))); saree = kind != 'walk' and r.random() < sarees; look = lambda p, **k: figure(s, p, body, second if not (kind == 'walk' and second == 'red') else 'grey', **k)
    sack = r.choice(('red', 'red', 'ink', 'grey')); poses = [look(p, bag=sack) for p in ('step0', 'step1')] if kind == 'walk' else [look(kind, saree=saree)]; o = s.link('person', poses[0]); h = high * r.uniform(.92, 1.06); o.scale = (h, h, h); s.__dict__.setdefault('people', []).append((o, poses, x, y, h, turn + r.uniform(-9, 9), go, r.random(), kind, 0)); return o
def live(s, t, beat):
    """People walk in steps and cheer on the beat, like figures that a hand moves."""
    for o, poses, x, y, h, turn, go, own, kind, floor in s.people:
        n = int(t / (beat / 2) + own * 2); k = (t / (beat / 2) + own * 2) % 1; tilt = 0; up = 0
        if kind == 'walk': o.data = poses[n % 2]; tilt = 2.6 * (1 if n % 2 else -1) * math.sin(k * math.pi); up = .025 * math.sin(k * math.pi)
        elif kind == 'cheer': q = (t / beat + own * .16) % 1; up = .15 * max(0, math.sin(q * math.pi)) * (.4 + .6 * own); tilt = 4 * math.sin(t / beat * math.pi + own * 6)
        else: tilt = 1.2 * math.sin(t / beat * math.pi / 2 + own * 6)
        o.location = (x + go[0] * t, y + go[1] * t, floor + up * h); o.rotation_euler = (0, math.radians(tilt), math.radians(turn))
def crowd(s, spots, high, turn, kind, go=(0, 0), near=.0, tries=0):
    """Puts people on the places given as (x0, x1, y0, y1, how many), never two on the same."""
    r = s.r; have = s.__dict__.setdefault('taken', [])
    for x0, x1, y0, y1, n in spots:
        for _ in range(n):
            for _ in range(40):
                x, y = r.uniform(x0, x1), r.uniform(y0, y1)
                if all((x - a) ** 2 + ((y - b) * .8) ** 2 > (near or high * .62) ** 2 for a, b in have): have.append((x, y)); person(s, x, y, high, turn, kind, go); break

def ball(s, mat, q=1.0, flat=1.0, rows=7, n=12, rough=0.0):
    """A ball of card strips: a round hedge or a balloon."""
    v = [(0, 0, -q * flat)] + [(q * math.sin(a) * math.cos(b), q * math.sin(a) * math.sin(b), -q * flat * math.cos(a)) for a in (math.pi * i / rows for i in range(1, rows)) for b in (6.2832 * j / n for j in range(n))] + [(0, 0, q * flat)]; v = [tuple(c * (1 + s.r.uniform(-rough, rough)) for c in p) for p in v]; e = len(v) - 1
    f = [(0, 1 + (j + 1) % n, 1 + j) for j in range(n)] + [(1 + i * n + j, 1 + i * n + (j + 1) % n, 1 + (i + 1) * n + (j + 1) % n, 1 + (i + 1) * n + j) for i in range(rows - 2) for j in range(n)] + [(e, 1 + (rows - 2) * n + j, 1 + (rows - 2) * n + (j + 1) % n) for j in range(n)]
    me = bpy.data.meshes.new('ball'); me.from_pydata(v, [], f); me.materials.append(s.card(mat)); return me
def put(s, me, at, scale=1.0, turn=0.0): o = s.link('put', me); o.location = at; o.scale = (scale,) * 3; o.rotation_euler = (0, 0, turn); return o

def palms(s):
    """The palm avenue inside the campus, seen from a roof: two roads, round hedges between them, cars under a roof at its end."""
    B = s.box; r = s.r; W0 = 3.1
    for x in (-.62, .62, -W0 - .7, W0 + .7): B('red', x - .07, -14, 0, x + .07, 27, .17)
    B('sand', -.55, -14, 0, .55, 27, .10); B('sand', -9, -14, 0, -W0 - .77, 27, .10); B('sand', W0 + .77, -14, 0, 12, 27, .10)
    for i in range(9): B('white', -11 + i * 2.8, 29, 0, -10.86 + i * 2.8, 29.14, 2.5)                                                             # the roof for the cars
    B('white', -11.6, 28.6, 2.5, 12.2, 34, 2.66); B('grey', -12, 34, 0, 12.5, 34.3, 2.5); s.cut(.012)
    hedges = [ball(s, 'leaf2', 1, .92, 7, 12, .035) for _ in range(3)]
    for i in range(23): y = -12 + i * 1.72; q = .50 + .13 * (i % 3 == 0) - .10 * (i % 4 == 1); put(s, r.choice(hedges), (r.uniform(-.04, .04), y, .10 + q * .72), q, r.uniform(0, 6))
    for i in range(13):
        for x in (-W0 - 1.35, W0 + 1.35):
            y = -11 + i * 3.0 + r.uniform(-.2, .2); s.palm(x, y, r.uniform(4.0, 4.9), .1)
            for k, c in enumerate(('red', 'white', 'red')): s.stick(x, y, .1 + k * .26, .26, .115 - k * .003, c, .98, 12)
    for i in range(16): s.tree(r.uniform(6.6, 11), -8 + i * 2.2, r.uniform(3.0, 4.6), 1, .1); s.tree(-r.uniform(6.6, 9), -8 + i * 2.2, r.uniform(2.4, 3.6), 1, .1)
    side = [(-1.35, 0), (1.35, 0), (1.38, .34), (1.30, .52), (.78, .58), (.42, .95), (-.58, .97), (-1.05, .60), (-1.36, .52)]
    for i, x in enumerate((-8.4, -5.6, -2.6, .3, 3.2, 6.0, 8.9)):
        o = s.shape('car', [[(a, -b) for a, b in side]], ('white', 'board', 'ink')[i % 3], 1.05, bevel=.03); o.rotation_euler = (math.pi / 2, 0, math.pi / 2); o.location = (x, 31, .22)
        for sx in (-.46, .46):
            w = s.shape('wheels', [oval(-.82, 0, .24, .24), oval(.82, 0, .24, .24)], 'dark', .16); w.rotation_euler = (math.pi / 2, 0, math.pi / 2); w.location = (x + sx, 31, .24)
        B('ink', x - .42, 29.92, .82, x + .42, 29.98, 1.10)
    s.cut(.01, 'more'); s.sheet('road', [(-60, -40, 0), (60, -40, 0), (60, 80, 0), (-60, 80, 0)])
def palms_light(s, k=1.0): s.fill(.022 * k, W); s.lamp('key', (-17, 4, 15), (0, 8, 0), 5200 * k, .10, W, 60); s.lamp('far', (6, 44, 13), (0, 16, 0), 2200 * k, 1.2, C, 70)

def confetti(s, wide=9.0, near=-5.9, far=-1.7, n=1500):
    """Paper falls from the roof and stays on the ground. rain() moves it."""
    r = s.r; s.bits = [(r.uniform(-wide / 2, wide / 2), r.uniform(near, far), r.choice((0, r.uniform(1.2, 9))), r.uniform(.8, 1.5), r.uniform(.018, .040), r.uniform(0, 6.3), r.uniform(3, 9)) for _ in range(n)]
    me = bpy.data.meshes.new('confetti'); me.from_pydata([(0, 0, 0)] * (4 * n), [], [tuple(range(4 * i, 4 * i + 4)) for i in range(n)]); [me.materials.append(s.card(m)) for m in ('white', 'red', 'sign', 'orange')]; me.polygons.foreach_set('material_index', [r.choice((0, 0, 0, 0, 1, 1, 2, 3)) for _ in range(n)]); s.rain = s.link('confetti', me)
def rain(s, t):
    co = []
    for x, y, z, v, q, a, w in s.bits:
        h = z - v * t; down = h <= .02; h = max(.012, h); a2 = a + (0 if down else w * t); c, d = math.cos(a2) * q, math.sin(a2) * q; e = 0 if down else math.cos(a + w * t * .8) * q; x += 0 if down else .10 * math.sin(a + t * 2.4)
        co += [x - c, y - d, h - e, x + d, y - c, h + e * .4, x + c, y + d, h + e, x - d, y + c, h - e * .4]
    me = s.rain.data; me.vertices.foreach_set('co', co); me.update()

def launch(s):
    """The day the banner fell open: everyone stands under it, paper falls and balloons go up."""
    block(s, 1.0); s.mixed = True; r = s.r; n = 27
    for i in range(n): x = -4.05 + i * 8.1 / (n - 1); person(s, x, -2.75 - .55 * (abs(x) / 4) ** 2 + r.uniform(-.05, .05), .60, -x * 5, 'hold' if i in (12, 14) else 'stand' if i == 13 else r.choice(('cheer', 'clap', 'stand', 'cheer')))
    for i in range(15): person(s, -3.5 + i * .5 + r.uniform(-.06, .06), -2.32 - .3 * (abs(-3.5 + i * .5) / 4) ** 2, .64, 0, r.choice(('cheer', 'clap')))
    s.box('board', -.44, -2.95, .22, .44, -2.93, .50); s.cut(.004, 'board'); say(s, 'HERE WE GO', .13, (0, -2.955, .315), 'red')
    s.balloons = []
    for bx, by in ((-3.1, -2.0), (3.0, -2.1)):
        for i in range(8): m = ('red', 'white', 'sign', 'white')[i % 4]; a, q = i * 2.4, .10 + .075 * (i % 3); s.balloons.append((put(s, ball(s, m, .155, 1.16, 10, 16), (0, 0, 0)), bx + q * math.cos(a), by + q * math.sin(a) * .7, 1.35 + (i // 3) * .20, r.random()))
    confetti(s)
def lift(s, t):
    for o, x, y, z, own in s.balloons: k = t + .25; o.location = (x + .06 * math.sin(t * 1.7 + own * 6), y, z + .34 * k + .10 * k * k + .03 * math.sin(t * 3 + own * 6)); o.rotation_euler = (.1 * math.sin(t * 2 + own * 6), .12 * math.cos(t * 1.6 + own * 5), own * 6)
