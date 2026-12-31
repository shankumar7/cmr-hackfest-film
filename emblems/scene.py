"""The logos come in one after another, break, and their pieces turn into three logos.

python3 scene.py CUT OUT FRAMES [wide=3840] [samples=64] [fps=30] [look=silver]      FRAMES like 0:890 or 12,300 or 0:890:20
CUT is what pieces.py made. Times in here are the hits of the music, in seconds.
"""
import math, pickle, sys
from pathlib import Path
import bpy, numpy as np

RATIO = 720 / 376; LENGTH = 29.72
PLACE = {'25': (0, -.05), 'idea': (0, 3.4), 'naac': (-4.55, 2.35), 'aicte': (4.55, 2.35), 'nirf': (-5.45, -1.05), 'jntuh': (5.45, -1.05), 'ugc': (-2.75, -3.5), 'nba': (2.75, -3.5)}
APPEAR = {'nirf': .15, 'idea': .88, 'jntuh': 1.62, 'ugc': 2.35, 'naac': 3.13, 'nba': 3.81, 'aicte': 4.62, '25': 5.38}
CRACK = {'nirf': 6.12, 'jntuh': 6.3, 'idea': 7.07, 'ugc': 7.46, 'naac': 7.62, 'nba': 7.92, 'aicte': 8.36, '25': 8.36}
CRACKS = [6.12, 6.3, 7.07, 7.46, 7.62, 7.92, 8.36, 8.59, 8.76, 9.13, 9.54, 10.06]
CUTS = [0, 10.26, 14.11, 16.79, 99]
CLOSE = [[10.26, 11.22, 11.37, 11.69, 12.13, 12.86, 13.06, 13.64], [14.11, 14.37, 14.78, 15.12, 15.40, 15.69, 16.05, 16.25, 16.62]]
LAND = [17.38, 17.73, 18.12, 18.61, 18.86, 19.07, 19.8, 20.0, 20.38, 20.73, 21.12, 21.3, 21.62, 22.07, 22.43, 23.0]
LAST, SHINE = 23.64, 26.34
END = {'college': (0, .95), 'ceer_end': (-5.85, 1.05), 'hack_end': (5.55, 1.05), 'title': (0, -3.25)}
TITLE = 25.2    # the line under the logos fades in until the hit at 26.34
rise = lambda x: 1 - np.exp(-4 * np.clip(x, 0, None))
ease = lambda x: (lambda y: y * y * (3 - 2 * y))(np.clip(x, 0, 1))


def turn(axis, angle):
    s = np.sin(angle / 2); return np.c_[np.cos(angle / 2), axis * s[:, None]]


def mul(a, b):
    w, x, y, z = a.T; W, X, Y, Z = b.T
    return np.c_[w*W-x*X-y*Y-z*Z, w*X+x*W+y*Z-z*Y, w*Y-x*Z+y*W+z*X, w*Z+x*Y-y*X+z*W]


def move(q, v):
    u = q[:, 1:]; t = 2 * np.cross(u, v); return v + q[:, :1] * t + np.cross(u, t)


class Pieces:
    def __init__(s, names, store, seed):
        s.names = names; s.rng = r = np.random.default_rng(seed)
        s.logo = np.array([i for i, n in enumerate(names) for _ in store[n]['pieces']]); s.c = np.array([p['centre'] for n in names for p in store[n]['pieces']]); s.area = np.array([p['area'] for n in names for p in store[n]['pieces']])
        n = len(s.c); a = r.normal(size=(n, 3)); s.axis = a / np.linalg.norm(a, axis=1, keepdims=True); s.r = r.uniform(-1, 1, (n, 6)); s.n = n
        s.home = np.array([(*(PLACE | END)[k], 0) for k in names], float)[s.logo]
        s.radius = np.array([max(store[k]['size']) / 2 for k in names])[s.logo]


class Broken(Pieces):
    """The ring of logos, and later its pieces from close by."""
    def pose(s, part, t):
        N = np.array(s.names); r = s.r; one = np.ones(s.n)
        if part == 0:
            t0 = np.array([APPEAR[k] for k in N])[s.logo]; tc = np.array([CRACK[k] for k in N])[s.logo]
            x = (t - t0) / 1.1; vis = ease(x * 1.3) ** 1.5; back = np.exp(-4.2 * np.clip(x, 0, None)); side = np.sign(s.home[:, 0] + .01)
            e = sum(np.where(h >= tc - .01, 1, 0) * (.35 + .1 * i) * rise((t - h) / .42) for i, h in enumerate(CRACKS)); lean = rise((t - tc) / 6)
            b = np.clip(t - 9.54, 0, None); b = .16 * b * b + .9 * np.clip(t - 10.02, 0, None)
            out = s.c / s.radius[:, None]; far = np.linalg.norm(out, axis=1)
            p = s.c + out * (.045 * e * (.5 + .7 * r[:, 0] ** 2) + 1.6 * b * (.5 + abs(r[:, 1])))[:, None] * s.radius[:, None] + np.c_[r[:, 2] * .03 * e + r[:, 2] * b, r[:, 3] * .03 * e + r[:, 3] * b, r[:, 4] * .12 * e * (.3 + far) + (1.2 + 2.5 * r[:, 4]) * b]
            q = turn(s.axis, (r[:, 5] * (.085 * e + 1.7 * b)))
            sway = .05 * np.sin(t * .9 + s.logo * 1.7); Q = mul(turn(np.tile([0, 1., 0], (s.n, 1)), side * .5 * back + sway + side * .22 * lean), turn(np.tile([1., 0, 0], (s.n, 1)), .18 * back + .04 * np.cos(t * .7 + s.logo) - .16 * lean * np.sign(s.home[:, 1])))
            P = s.home + np.c_[0 * one, 0 * one, -.9 * back]; flash = sum(.05 * np.exp(-max(t - h, 0) / .1) * (t >= h) * (tc <= h + .01) for h in CRACKS)
            return P + move(Q, p), mul(Q, q), vis, 0 * one, flash, one
        hits = CLOSE[part - 1]; t0 = hits[0]; d = t - t0; go = (.12 if part == 1 else 0) + (.10 if part == 1 else .16) * d + (.13 if part == 1 else .20) * sum(rise((t - h) / .5) for h in hits)
        flash = 0 * one + sum(.02 * math.exp(-max(t - h, 0) / .1) * (t >= h) for h in hits)
        if part == 1:
            mid = N[s.logo] == '25'
            p = s.c * (1.10 + .72 * go) + np.c_[r[:, 0] * .5, r[:, 1] * .4, .4 + r[:, 2] * 2.0] * (go * .8)
            p = np.where(mid[:, None], p, np.c_[r[:, 0] * 11, r[:, 1] * 6, -5 - 4 * abs(r[:, 2])] * (1 + .10 * go) + s.c * .6)
            q = turn(s.axis, r[:, 5] * np.where(mid, .55 * go + .10, 1.1 * go + 2 * r[:, 3])); return p, q, one, 0 * one, flash, one
        good = np.isin(N[s.logo], ['nba', 'idea', 'nirf', 'ugc', 'aicte']); a = r[:, 0] * math.pi + .42 * go * (1.3 - .5 * abs(r[:, 1])); rad = np.where(good, .9 + 2.6 * abs(r[:, 1]), 3.5 + 3 * abs(r[:, 1])); z = np.where(good, r[:, 2] * 4.5, -4 + r[:, 2] * 4) + .5 * go
        q = mul(turn(s.axis, 1.0 * r[:, 5] + .55 * go * r[:, 4]), turn(np.tile([0, 0, 1.], (s.n, 1)), r[:, 3] * .8)); return np.c_[np.cos(a) * rad * 1.5, np.sin(a) * rad, z], q, one, 0 * one, flash, np.where(good, 1.7, 1.2)


class Built(Pieces):
    """The three last logos: every piece lands on a hit."""
    def plan(s):
        N = np.array(s.names)[s.logo]; s.lift = np.array([END[k][1] for k in s.names])[s.logo]; key = np.where(N == 'title', 9, np.where(N == 'college', np.linalg.norm(s.c * (.8, 1, 1) - (0, .2, 0), axis=1) / 3.2, np.linalg.norm(s.c, axis=1) / 2.2 + .12)) + .33 * s.r[:, 0]
        order = np.argsort(key); w = np.linspace(.75, 1.25, len(LAND)); m = (N != 'title').sum(); at = np.searchsorted(np.cumsum(w) / w.sum(), (np.arange(s.n) + .5) / m); s.land = np.empty(s.n); s.land[order] = np.array(LAND)[np.minimum(at, len(LAND) - 1)]
        c = np.where(N == 'college')[0]; d = c[np.argsort(-s.area[c] + 100 * (abs(s.c[c, 0]) > .5) + 100 * (s.c[c, 1] < .3))[:1]]; s.land[d] = LAST
        s.word = N == 'title'; s.land[s.word] = CUTS[3] - 1
        s.dur = np.minimum(3.2 + 1.6 * abs(s.r[:, 1]), s.land - CUTS[3] + .5); s.dur[s.word] = 1
    def pose(s, part, t):
        r = s.r; one = np.ones(s.n); x = np.clip((t - s.land + s.dur) / s.dur, 0, 1); u = .45 * x * x + .55 * x * x * (3 - 2 * x); left = 1 - u; go = t - CUTS[3]
        a = np.arctan2(s.c[:, 1], s.c[:, 0]) + r[:, 0] * 1.1 + .22 * go + .9 * u; rad = 1.5 + 2.1 * abs(r[:, 1])
        away = s.home * .86 + np.c_[np.cos(a) * rad * 1.25, np.sin(a) * rad * 1.15, .6 + 2.6 * r[:, 4]]
        done = np.clip(t - s.land, 0, None); on = t >= s.land; knock = np.exp(-done / .12) * np.sin(done * 34) * .05 * on
        seam = 1 - rise((t - LAST) / .25); goal = s.home + s.c + np.c_[s.c[:, :2] * .010 * seam, r[:, 5] * .03 * seam - knock]
        p = goal * u[:, None] + away * left[:, None]; ang = r[:, 5] * (5 * left ** 1.2) + left * .35 * go * r[:, 2] + r[:, 2] * .035 * seam * on
        sweep = .05 * math.sin((t - LAST) * .55) * float(ease((t - LAST) / 2)); Q = turn(np.tile([0, 1., 0], (s.n, 1)), one * sweep)
        c = s.home; p = c + move(Q, p - c); q = mul(Q, turn(s.axis, ang)); flash = .10 * np.exp(-done / .13) * on + .05 * np.exp(-max(t - LAST, 0) / .3) * (t >= LAST)
        return p, q, np.where(s.word, ease((t - TITLE - .35 * (s.c[:, 0] / 10.4 + .5)) / .8), ease((t - CUTS[3]) / .12 + .4)), ease((t - s.land + .42) / .46), flash, one


class Dust(Pieces):
    def __init__(s, n, seed):
        r = s.rng = np.random.default_rng(seed); s.n = n; a = r.normal(size=(n, 3)); s.axis = a / np.linalg.norm(a, axis=1, keepdims=True); s.r = r.uniform(-1, 1, (n, 6)); s.names = list(CRACK)
        s.logo = r.choice(len(s.names), n, p=np.r_[np.full(len(s.names) - 1, .07), 1 - .07 * (len(s.names) - 1)]); s.home = np.array([(*PLACE[k], 0) for k in s.names], float)[s.logo]; s.size = .35 + 1.1 * abs(s.r[:, 0]) ** 2
    def pose(s, part, t):
        r = s.r; one = np.ones(s.n); q = lambda k: turn(s.axis, 3 * r[:, 5] + k * r[:, 4])
        if part == 0:
            tc = np.array([CRACK[k] for k in s.names])[s.logo]; hits = np.array(CRACKS); born = np.array([hits[hits >= c - .01][int(abs(v) * (hits >= c - .01).sum() * .999)] for c, v in zip(tc, r[:, 5])]); d = np.clip(t - born, 0, None)
            R = np.where(s.home[:, 0] == 0, 2.4, 1.0); p = s.home + np.c_[r[:, 1] * R, r[:, 2] * R, .2 * one] + np.c_[r[:, 1], r[:, 2] - .15 * d, .8 + r[:, 3]] * (1.3 * rise(d / 1.6) + 6 * np.clip(t - 10.06, 0, None))[:, None]
            return p, q(4 * d), (t > born) * np.clip(1.6 - d / 1.4, 0, 1), one, .3 * np.exp(-d / .3), s.size
        if part < 3:
            hits = CLOSE[part - 1]; go = .16 * (t - hits[0]) + .2 * sum(rise((t - h) / .5) for h in hits); a = r[:, 0] * math.pi + (.35 * go if part == 2 else 0); rad = .4 + 4 * abs(r[:, 1])
            return np.c_[np.cos(a) * rad * 1.4, np.sin(a) * rad, r[:, 2] * 4.5] * (1 + (.25 * go if part == 1 else 0)), q(3 * go), one, one, 0 * one, s.size * .8
        go = t - CUTS[3]; end = 17.4 + 6 * abs(r[:, 3]); x = np.clip(go / (end - CUTS[3]), 0, 1); a = r[:, 0] * math.pi + .3 * go + 2 * x * x; rad = (4 + 5 * abs(r[:, 1])) * (1 - x ** 2 * .8)
        return np.c_[np.cos(a) * rad * 1.4, np.sin(a) * rad * .8, r[:, 2] * 3], q(3 * go), np.clip((1 - x) * 5, 0, 1), one, 0 * one, s.size


def camera(part, t):
    """Place, target, height of view at distance 1, distance of sharpness (0: all sharp), roll."""
    if part == 0: k = ease(t / 10.4); return (0, 0, 21.6 - 1.3 * k), (0, 0, 0), .5, 0, 0
    if part == 1: k = (t - 10.26) / 3.85; return (-1.5 + 1.9 * k, -.7 + .8 * k, 5.6 - 1.0 * k), (-.35 + .5 * k, .05, 0), .80, 5.2 - 1.1 * k, .10 - .16 * k
    if part == 2: k = (t - 14.11) / 2.68; return (.7 - 1.1 * k, .5 - .7 * k, 9.6 - 3.0 * k), (.1, 0, 0), .78, 6.4 - 1.6 * k, -.16 + .26 * k
    k = ease((t - 16.79) / 7.2); m = np.clip((t - LAST) / 6, 0, 1); return (0, 0, 22.6 - 2.5 * k - .55 * m), (0, 0, 0), .5, 0, 0


def light(part, t):
    """Where the bright band of the big soft screen stands (-1..1 across the picture), its strength, and the strength of the screen itself."""
    if part == 0: return ((t * .26) % 2.6) - 1.3, .16, .10
    if part < 3: return math.sin(t * 1.1), .12, .055
    if t < LAST: return ((t * .3) % 2.6) - 1.3, .16, .10
    if t < SHINE: return -1.5 + 3.2 * float(ease((t - LAST) / 1.9)), .60, .10 + .16 * float(ease((t - LAST) / 1.2))
    return -1.5 + 3.2 * float(ease((t - SHINE) / 2.4)), .45, .26


# ---------------------------------------------------------------- building the scene
def nodes(m):
    m.use_nodes = True; t = m.node_tree; t.nodes.clear(); return t, (lambda kind, **k: (lambda n: ([setattr(n, a, b) for a, b in k.items()], n)[1])(t.nodes.new(kind))), t.links.new


def material(name, pic, nor, old, colour=False):
    """A coloured metal with the drawing of the logo. The colour of the object says: seen, from old to new, flash."""
    m = bpy.data.materials.new(name); t, new, link = nodes(m); info = new('ShaderNodeObjectInfo'); sep = new('ShaderNodeSeparateColor'); link(info.outputs['Color'], sep.inputs[0])
    steel = (.34, .36, .355, 1); col = None; bump = None
    def tex(img, uv, data=False):
        n = new('ShaderNodeTexImage', image=img, interpolation='Cubic', extension='EXTEND'); u = new('ShaderNodeUVMap', uv_map=uv); link(u.outputs[0], n.inputs[0]); return n
    if pic:
        a = tex(pic, 'uv'); col = a.outputs['Color']; nm = new('ShaderNodeNormalMap', uv_map='uv'); link(tex(nor, 'uv').outputs['Color'], nm.inputs['Color']); bump = nm.outputs[0]
        if old:
            b = tex(old[0], 'old'); on = new('ShaderNodeNormalMap', uv_map='old'); link(tex(old[1], 'old').outputs['Color'], on.inputs['Color'])
            c = new('ShaderNodeMix', data_type='RGBA'); c.inputs[6].default_value = steel; link(b.outputs['Color'], c.inputs[7]); link(b.outputs['Alpha'], c.inputs[0])
            d = new('ShaderNodeMix', data_type='RGBA'); link(sep.outputs[1], d.inputs[0]); link(c.outputs[2], d.inputs[6]); link(col, d.inputs[7]); col = d.outputs[2]
            v = new('ShaderNodeMix', data_type='VECTOR'); link(sep.outputs[1], v.inputs[0]); link(on.outputs[0], v.inputs[4]); link(bump, v.inputs[5]); bump = v.outputs[1]
    b = new('ShaderNodeBsdfPrincipled'); obj = new('ShaderNodeTexCoord'); fine = new('ShaderNodeTexNoise'); fine.inputs['Scale'].default_value = 14 if pic else 5; fine.inputs['Detail'].default_value = 8; link(obj.outputs['Object'], fine.inputs['Vector'])
    r = new('ShaderNodeMapRange'); r.inputs[1].default_value = .3; r.inputs[2].default_value = .7; r.inputs[3].default_value, r.inputs[4].default_value = (.20, .42) if pic else (.24, .5); link(fine.outputs[0], r.inputs[0]); link(r.outputs[0], b.inputs['Roughness'])
    bp = new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .13 if pic else .6; bp.inputs['Distance'].default_value = .02 if pic else .05; link(fine.outputs[0], bp.inputs['Height'])
    if bump: link(bump, bp.inputs['Normal'])
    link(bp.outputs[0], b.inputs['Normal']); b.inputs['Metallic'].default_value = .75 if pic and colour else 1
    if col: link(col, b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value = steel if name != 'chip' else (.9, .66, .34, 1)
    glow = new('ShaderNodeEmission'); link(sep.outputs[2], glow.inputs['Strength'])
    if col: link(col, glow.inputs['Color'])
    else: glow.inputs['Color'].default_value = (.8, .85, .83, 1)
    add = new('ShaderNodeAddShader'); link(b.outputs[0], add.inputs[0]); link(glow.outputs[0], add.inputs[1]); dark = new('ShaderNodeEmission'); dark.inputs['Strength'].default_value = 0
    mix = new('ShaderNodeMixShader'); link(sep.outputs[0], mix.inputs[0]); link(dark.outputs[0], mix.inputs[1]); link(add.outputs[0], mix.inputs[2]); out = new('ShaderNodeOutputMaterial'); link(mix.outputs[0], out.inputs[0]); return m


class Group:
    """Objects that follow a pose; three keys around the picture being drawn carry the motion blur."""
    def __init__(s, body, objs):
        s.body, s.objs = body, objs; s.f = []
        for o in objs:
            o.rotation_mode = 'QUATERNION'
            for f in (0, 1, 2): o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
            a = o.animation_data; bag = a.action.layers[0].strips[0].channelbag(a.action_slot); cs = {(c.data_path, c.array_index): c for c in bag.fcurves}
            s.f.append([cs['location', i] for i in range(3)] + [cs['rotation_quaternion', i] for i in range(4)])
            for c in s.f[-1]:
                for k in c.keyframe_points: k.interpolation = 'LINEAR'
    def hide(s):
        for o in s.objs: o.hide_render = True
    def put(s, part, f, fps):
        P = [s.body.pose(part, (f + d) / fps) for d in (-1, 0, 1)]; q = [x[1] / np.linalg.norm(x[1], axis=1, keepdims=True) for x in P]
        for i in (0, 2): q[i] = q[i] * np.where((q[i] * q[1]).sum(1) < 0, -1, 1)[:, None]
        vals = np.stack([np.c_[P[i][0], q[i]] for i in range(3)], 2); _, _, vis, mix, flash, size = P[1]
        for i, o in enumerate(s.objs):
            o.hide_render = bool(vis[i] < .004)
            if o.hide_render: continue
            o.color = (float(vis[i]), float(mix[i]), float(flash[i]), 1); o.scale = (float(size[i]),) * 3
            for j, c in enumerate(s.f[i]): c.keyframe_points.foreach_set('co', np.array([f - 1, vals[i, j, 0], f, vals[i, j, 1], f + 1, vals[i, j, 2]], np.float32)); c.update()


def build(cut, wide, samples, fps, look):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; store = pickle.load(open(cut / 'pieces.pkl', 'rb')); pics = {}
    for n in store:
        c = bpy.data.images.load(str(cut / f'{n}_{"k" if look == "colour" else "c"}.png')); c.alpha_mode = 'CHANNEL_PACKED'; d = bpy.data.images.load(str(cut / f'{n}_n.png')); d.colorspace_settings.name = 'Non-Color'; pics[n] = (c, d)
    side = material('side', None, None, None); mats = {}
    def thing(p, name, i):
        me = bpy.data.meshes.new(f'{name}{i}'); me.from_pydata(p['v'].tolist(), [], p['front'] + p['other']); k = len(p['front'])
        me.polygons.foreach_set('material_index', np.r_[np.zeros(k, np.int32), np.ones(len(p['other']), np.int32)]); at = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', at)
        for key, uv in (('uv', p['uv']), ('old', p.get('olduv'))):
            if uv is not None: me.uv_layers.new(name=key).data.foreach_set('uv', uv[at].ravel())
        old = p.get('old'); key = (name, old)
        if key not in mats: mats[key] = material(f'{name} {old}', *pics[name], pics[old] if old else None, look == 'colour')
        me.materials.append(mats[key]); me.materials.append(side); o = bpy.data.objects.new(me.name, me); sc.collection.objects.link(o); return o
    first, last = [n for n in store if n in PLACE], [n for n in END if n in store]
    a = Group(Broken(first, store, 3), [thing(p, n, i) for n in first for i, p in enumerate(store[n]['pieces'])]); b = Built(last, store, 5); b.plan(); b = Group(b, [thing(p, n, i) for n in last for i, p in enumerate(store[n]['pieces'])])
    gold = material('side', None, None, None); rng = np.random.default_rng(9); chips = []
    for i in range(12):
        v = np.r_[rng.uniform(-1, 1, (4, 3)) * (.05, .035, .012), rng.uniform(-1, 1, (4, 3)) * (.04, .05, .014)]; me = bpy.data.meshes.new(f'chip{i}'); me.from_pydata(v.tolist(), [], [(0, 1, 2), (0, 2, 3), (0, 3, 1), (1, 3, 2), (0, 1, 4), (1, 2, 5), (4, 1, 5)]); me.materials.append(gold if i % 3 == 0 else side); chips.append(me)
    n = 110; objs = []
    for i in range(n): o = bpy.data.objects.new(f'dust{i}', chips[i % 12]); sc.collection.objects.link(o); objs.append(o)
    d = Group(Dust(n, 7), objs)
    # light: a big soft screen behind the camera with a bright band that travels, and strips at the sides
    m = bpy.data.materials.new('screen'); t, new, link = nodes(m); co = new('ShaderNodeTexCoord'); sx = new('ShaderNodeSeparateXYZ'); link(co.outputs['Object'], sx.inputs[0])
    def maths(op, x, y=None):
        n = new('ShaderNodeMath', operation=op)
        for i, v in enumerate((x, y)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: link(v, n.inputs[i])
        return n.outputs[0]
    band = new('ShaderNodeValue', name='band'); power = new('ShaderNodeValue', name='power'); base = new('ShaderNodeValue', name='base'); x = maths('ADD', maths('MULTIPLY', sx.outputs[0], 1 / 24), maths('MULTIPLY', sx.outputs[1], -.022)); q = maths('SUBTRACT', x, band.outputs[0]); q = maths('MULTIPLY', q, q)
    near = maths('MULTIPLY', maths('EXPONENT', maths('MULTIPLY', q, -34)), maths('MULTIPLY', power.outputs[0], 2.6)); up = maths('MULTIPLY', base.outputs[0], maths('ADD', 1, maths('MULTIPLY', sx.outputs[1], .03))); e = new('ShaderNodeEmission'); e.inputs[0].default_value = (.95, 1, .97, 1); link(maths('ADD', near, up), e.inputs[1]); out = new('ShaderNodeOutputMaterial'); link(e.outputs[0], out.inputs[0])
    me = bpy.data.meshes.new('screen'); me.from_pydata([(-34, -19, 0), (34, -19, 0), (34, 19, 0), (-34, 19, 0)], [], [(0, 1, 2, 3)]); me.materials.append(m); o = bpy.data.objects.new('screen', me); o.location = (0, 0, 31); o.visible_camera = o.visible_shadow = False; sc.collection.objects.link(o)
    from mathutils import Vector
    for place, size, watt, colour in (((-15, 9, 4), (2.5, 16), 2300, (.97, 1, .98)), ((15, 8, 3), (2.5, 16), 1900, (.88, 1, .97)), ((0, 13, 2), (22, 2), 2000, (1, 1, 1)), ((0, -13, 3), (20, 2), 800, (.8, 1, .95)), ((-9, 5, 17), (4, 4), 90, (1, 1, 1))):
        l = bpy.data.lights.new('strip', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = size; l.energy = watt; l.color = colour; o = bpy.data.objects.new('strip', l); o.location = place; o.rotation_euler = (-Vector(place)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; sc.collection.objects.link(o)
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 0
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.rotation_mode = 'QUATERNION'
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x = wide; r.resolution_y = round(wide / RATIO / 2) * 2; r.resolution_percentage = 100; r.fps = fps; r.use_motion_blur = True; r.motion_blur_shutter = .5; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.compression = 60; r.use_persistent_data = True; r.dither_intensity = 0
    c = sc.cycles; c.device = 'CPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.max_bounces = 4; c.glossy_bounces = 3; c.diffuse_bounces = 1; c.sample_clamp_indirect = 4; c.caustics_reflective = c.caustics_refractive = False
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.use_curve_mapping = True; c = sc.view_settings.curve_mapping; c.white_level = (2.2,) * 3; q = c.curves[3]; q.points.new(.30, .52); q.points.new(.62, .86); c.update(); return sc, a, b, d, cam, (band, power, base)


def aim(cam, part, t):
    from mathutils import Matrix, Vector, Quaternion
    p, at, view, sharp, roll = camera(part, t); z = (Vector(p) - Vector(at)).normalized(); x = Vector((0, 1, 0)).cross(z).normalized(); q = Matrix((x, z.cross(x), z)).transposed().to_quaternion() @ Quaternion((0, 0, 1), roll); return p, q, view, sharp


def main(cut, out, frames, wide=3840, samples=64, fps=30, look='silver'):
    out = Path(out); out.mkdir(parents=True, exist_ok=True); sc, a, b, d, cam, (band, power, base) = build(Path(cut), int(wide), int(samples), int(fps), look); fps = int(fps)
    todo = range(*map(int, frames.split(':'))) if ':' in frames else map(int, frames.split(','))
    for f in todo:
        t = f / fps; part = next(i for i in range(4) if CUTS[i] <= t + 1e-6 < CUTS[i + 1])
        (b.hide if part < 3 else a.hide)(); (a if part < 3 else b).put(part, f, fps); d.put(part, f, fps); band.outputs[0].default_value, power.outputs[0].default_value, base.outputs[0].default_value = light(part, t)
        if look == 'colour': base.outputs[0].default_value = max(.60, base.outputs[0].default_value * 2.6)
        for k in (-1, 0, 1):
            p, q, view, sharp = aim(cam, part, (f + k) / fps); cam.location = p; cam.rotation_quaternion = q; cam.keyframe_insert('location', frame=f + k); cam.keyframe_insert('rotation_quaternion', frame=f + k)
        cam.data.sensor_fit = 'VERTICAL'; cam.data.angle = 2 * math.atan(view / 2); cam.data.dof.use_dof = sharp > 0
        if sharp: cam.data.dof.focus_distance = sharp; cam.data.dof.aperture_fstop = .28
        sc.frame_set(f); sc.render.filepath = str(out / f'{f:05d}.png'); bpy.ops.render.render(write_still=True)


if __name__ == '__main__': main(*sys.argv[1:4], **dict(x.split('=') for x in sys.argv[4:]))
