"""Card, scissors and lamps: what every set of the film is built with, in Blender."""
import bpy, json, math, os, random
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.join(HERE, 'art')
lin = lambda c: tuple((x / 255 / 12.92 if x / 255 <= .04045 else ((x / 255 + .055) / 1.055) ** 2.4) for x in c) + (1,)
# White card. Only the signs, the banner and what is red keep a colour.
g = lambda v: (int(v), int(v), int(v * 1.01))
COLOURS = dict(cream=g(214), ochre=g(176), white=g(226), floor=g(150), dark=g(26), black=(34, 34, 37), red=(186, 14, 24), crimson=(176, 18, 34), maroon=g(120), orange=(236, 92, 6), green=(104, 172, 24), leaf=g(150), leaf2=g(182), palm=g(196), navy=(14, 48, 92), blue=g(120),
               glass=g(52), road=g(168), sand=g(190), bark=g(205), gold=g(70), wood=g(186), grey=g(196), room=g(40), wall=g(206), ink=g(40), board=g(220), seat=(232, 104, 14), sign=(24, 52, 140), pane=g(120), vine=(52, 120, 40), cream2=(232, 214, 130), bus=(238, 168, 10))

class Set:
    def __init__(self, plan=9.0, plan_at=(0, 0, 0), printed=()):
        self.plan, self.plan_at, self.on = plan, plan_at, printed
        bpy.ops.wm.read_factory_settings(use_empty=True); self.scene = s = bpy.context.scene; self.mats = {}; self.boxes = {}; self.r = random.Random(4)
        w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; t = w.node_tree; self.sky = t.nodes['Background']
        path = t.nodes.new('ShaderNodeLightPath'); self.room = t.nodes.new('ShaderNodeBackground'); both = t.nodes.new('ShaderNodeMixShader'); self.room.inputs[0].default_value = (.0040, .0044, .0052, 1)
        t.links.new(path.outputs['Is Camera Ray'], both.inputs[0]); t.links.new(self.sky.outputs[0], both.inputs[1]); t.links.new(self.room.outputs[0], both.inputs[2]); t.links.new(both.outputs[0], t.nodes['World Output'].inputs[0]); self.fill(.02)
        self.camera = bpy.data.objects.new('camera', bpy.data.cameras.new('camera')); s.collection.objects.link(self.camera); s.camera = self.camera
        s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 5; c.diffuse_bounces = 3; c.glossy_bounces = 2; c.caustics_reflective = c.caustics_refractive = False
        c.sample_clamp_indirect = 4; c.use_adaptive_sampling = True; c.adaptive_threshold = .05; c.denoising_prefilter = 'FAST'; s.render.use_persistent_data = True; s.render.fps = 30; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'None'
    # Materials
    def card(self, name):
        if name in self.mats: return self.mats[name]
        m = self.mats[name] = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N['Principled BSDF']; rgb = lin(COLOURS[name])
        p.inputs['Roughness'].default_value = .22 if name == 'glass' else .74; p.inputs['Specular IOR Level'].default_value = .5 if name == 'glass' else .25
        at = N.new('ShaderNodeNewGeometry').outputs['Position']; cloud = N.new('ShaderNodeTexNoise'); cloud.inputs['Scale'].default_value = 1.1; L.new(at, cloud.inputs['Vector'])
        mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs[6].default_value = tuple(x * .86 for x in rgb[:3]) + (1,); mix.inputs[7].default_value = tuple(min(1, x * 1.10) for x in rgb[:3]) + (1,); L.new(cloud.outputs[0], mix.inputs[0]); colour = mix.outputs[2]
        if name in self.on: colour = self.printed(N, L, at, colour, name)
        L.new(colour, p.inputs['Base Color'])
        fibre = N.new('ShaderNodeTexNoise'); fibre.inputs['Scale'].default_value = 34; fibre.inputs['Detail'].default_value = 5; L.new(at, fibre.inputs['Vector']); b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .16; b.inputs['Distance'].default_value = .02; L.new(fibre.outputs[0], b.inputs['Height']); L.new(b.outputs[0], p.inputs['Normal'])
        return m
    def printed(self, N, L, at, colour, name):
        """Plans printed on the card; they appear in patches as 'reveal' goes from 0 to 1."""
        image = N.new('ShaderNodeTexImage'); image.image = bpy.data.images.load(os.path.join(ART, 'plan.png'), check_existing=True); image.projection = 'BOX'; scale = N.new('ShaderNodeVectorMath'); scale.operation = 'MULTIPLY_ADD'; k = 1 / self.plan; scale.inputs[1].default_value = (k, k, k); scale.inputs[2].default_value = self.plan_at; L.new(at, scale.inputs[0]); L.new(scale.outputs[0], image.inputs['Vector'])
        patch = N.new('ShaderNodeTexNoise'); patch.inputs['Scale'].default_value = .5; patch.inputs['Detail'].default_value = 1; L.new(at, patch.inputs['Vector']); reveal = N.new('ShaderNodeValue'); reveal.name = 'reveal'; reveal.outputs[0].default_value = 1.2
        less = N.new('ShaderNodeMath'); less.operation = 'SUBTRACT'; L.new(reveal.outputs[0], less.inputs[0]); L.new(patch.outputs[0], less.inputs[1]); sharp = N.new('ShaderNodeMapRange'); sharp.inputs['From Max'].default_value = .07; L.new(less.outputs[0], sharp.inputs['Value'])
        ink = N.new('ShaderNodeMix'); ink.data_type = 'RGBA'; ink.inputs[6].default_value = (1, 1, 1, 1); L.new(sharp.outputs[0], ink.inputs[0]); L.new(image.outputs[0], ink.inputs[7]); m = N.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = 'MULTIPLY'; m.inputs[0].default_value = 1; L.new(colour, m.inputs[6]); L.new(ink.outputs[2], m.inputs[7]); return m.outputs[2]
    def reveal(self, share):
        for m in self.mats.values():
            n = m.node_tree.nodes.get('reveal')
            if n: n.outputs[0].default_value = share
    def light_card(self, name, tint, strength):
        m = self.mats[name] = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (*tint, 1); p.inputs['Emission Color'].default_value = (*tint, 1); p.inputs['Emission Strength'].default_value = strength; return m
    def print(self, name, file, shine=0.0):
        m = self.mats[name] = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; p = N['Principled BSDF']; i = N.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(os.path.join(ART, file)); L.new(i.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = .6
        if shine: L.new(i.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = shine
        return m
    # Shapes
    def link(self, name, data, mat=None):
        o = bpy.data.objects.new(name, data); self.scene.collection.objects.link(o)
        if mat: data.materials.append(self.card(mat))
        return o
    def box(self, mat, x0, y0, z0, x1, y1, z1, group=''): self.boxes.setdefault((mat, group), []).append((x0, y0, z0, x1, y1, z1))
    def cut(self, bevel=.012, prefix='card'):
        """Makes one thing of all boxes of a colour, with slightly rounded edges that catch the light."""
        made = {}
        for (mat, group), l in self.boxes.items():
            v, f = [], []
            for x0, y0, z0, x1, y1, z1 in l:
                n = len(v); v += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
                f += [tuple(n + i for i in q) for q in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
            me = bpy.data.meshes.new(f'{prefix} {mat} {group}'); me.from_pydata(v, [], f); o = made[mat, group] = self.link(me.name, me, mat)
            if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 1; b.limit_method = 'NONE'
        self.boxes = {}; return made
    def sheet(self, mat, corners, name='sheet'):
        me = bpy.data.meshes.new(name); me.from_pydata(corners, [], [(0, 1, 2, 3)]); u = me.uv_layers.new(); [setattr(u.data[i], 'uv', q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; return self.link(name, me, mat)
    def shape(self, name, loops, mat, depth, centre=(0, 0), scale=1.0, bevel=.006):
        """Card cut along outlines; stands upright, facing -Y."""
        c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = depth / 2; c.bevel_depth = bevel
        for p in loops:
            q = c.splines.new('POLY'); q.points.add(len(p) - 1); q.use_cyclic_u = True
            for i, (x, y) in enumerate(p): q.points[i].co = ((x - centre[0]) * scale, (centre[1] - y) * scale, 0, 1)
        o = self.link(name, c, mat); o.rotation_euler = (math.pi / 2, 0, 0); return o
    def text(self, words, font, size, at, mat, depth=.03, space=1.0, align='CENTER', turn=(math.pi / 2, 0, 0), bevel=.003):
        c = bpy.data.curves.new(words, 'FONT'); c.body = words; c.font = bpy.data.fonts.load(os.path.join(ART, font), check_existing=True); c.size = size; c.align_x = align; c.extrude = depth; c.space_character = space; c.bevel_depth = bevel; o = self.link(words, c, mat); o.location = at; o.rotation_euler = turn; return o
    # Growing things
    def tree(self, x, y, high, wide, z=0, mats=None, leaves=0):
        """A bare tree, cut from thick card, as architects put them round a model."""
        r = self.r
        if not hasattr(self, 'trees'): self.trees = {}
        k = r.randrange(4)
        if k not in self.trees:
            v, f = [], []; q = random.Random(20 + k)
            def limb(a, d, long, thick, deep):
                steps = 4; p = a
                for i in range(steps):
                    d2 = (d + Vector((q.gauss(0, .16), q.gauss(0, .16), q.uniform(0, .10)))).normalized(); e = p + d2 * long / steps; side = d2.cross(Vector((0, 1, 0) if abs(d2.y) < .8 else (1, 0, 0))).normalized(); other = d2.cross(side); t0, t1 = thick * (1 - .5 * i / steps), thick * (1 - .5 * (i + 1) / steps); n = len(v)
                    for c, w in ((p - d2 * thick * .3, t0), (e, t1)): v.extend(tuple(c + side * w * sx + other * w * .62 * sy) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)))
                    f.extend([(n + a, n + b, n + c, n + e2) for a, b, c, e2 in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]); p, d = e, d2
                    if deep and i >= 1:
                        for _ in range(2 if deep == 3 else 1): a2 = q.uniform(0, 6.3); limb(p, (d + Vector((math.cos(a2), math.sin(a2), q.uniform(.1, .7))) * q.uniform(.7, 1.1)).normalized(), long * q.uniform(.5, .72), t1 * .72, deep - 1)
            limb(Vector((0, 0, 0)), Vector((0, 0, 1)), .62, .040, 3); top = max(p[2] for p in v); v = [tuple(c / top for c in p) for p in v]
            me = self.trees[k] = bpy.data.meshes.new('tree'); me.from_pydata(v, [], f); me.materials.append(self.card('bark'))
        o = self.link('tree', self.trees[k]); o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(r.uniform(0, 6.3), 4, 'Z') @ Matrix.Diagonal((high, high, high, 1)); return o
    def stick(self, x, y, z, high, thick, mat, top=.8, sides=8):
        me = bpy.data.meshes.new('stick'); v = [(math.cos(a) * thick * k, math.sin(a) * thick * k, h) for h, k in ((0, 1), (high, top)) for a in (i * 6.2832 / sides for i in range(sides))]; me.from_pydata(v, [], [(i, (i + 1) % sides, sides + (i + 1) % sides, sides + i) for i in range(sides)]); o = self.link('stick', me, mat); o.location = (x, y, z); return o
    def palm(self, x, y, high, z=0):
        """The palms of the campus: the foot of the trunk is painted white with a red ring."""
        r = self.r; self.stick(x, y, z, high, .075, 'bark', .62)
        if not hasattr(self, 'crown'):
            v, f = [], []
            for i in range(13):
                a = i * 2.4; up = .75 - .085 * i; long = .95
                for side in (-1, 1):
                    for k in range(9):
                        t0, t1 = k / 9, (k + .8) / 9; p = lambda t: Vector((long * t, 0, up * t - 1.05 * t * t)); w = .20 * math.sin(math.pi * min(1, .12 + t0 * .9)); A, B = p(t0), p(t1); n = len(v); tip = Vector((.10, side * w, -w * .55)); q = Matrix.Rotation(a, 3, 'Z')
                        v += [tuple(q @ A), tuple(q @ B), tuple(q @ (B + tip)), tuple(q @ (A + tip * .92))]; f.append((n, n + 1, n + 2, n + 3))
            self.crown = bpy.data.meshes.new('crown'); self.crown.from_pydata(v, [], f); self.crown.materials.append(self.card('palm'))
        o = self.link('palm', self.crown); o.location = (x, y, z + high); o.rotation_euler = (0, 0, r.uniform(0, 6.3)); o.scale = (high * .36,) * 3; return o
    # Light and lens
    def fill(self, strength, tint=(.55, .68, 1)): self.sky.inputs[0].default_value = (*tint, 1); self.sky.inputs[1].default_value = strength
    def lamp(self, name, at, to, power, size=.5, tint=(1, .9, .78), spread=70, kind='AREA'):
        o = bpy.data.objects.get(name)
        if not o: o = bpy.data.objects.new(name, bpy.data.lights.new(name, kind)); self.scene.collection.objects.link(o)
        o.location = at; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y'); d = o.data; d.energy = power; d.color = tint
        if kind == 'AREA': d.shape = 'DISK'; d.size = size; d.spread = math.radians(spread)
        elif kind == 'SPOT': d.shadow_soft_size = size; d.spot_size = math.radians(spread); d.spot_blend = .35
        else: d.shadow_soft_size = size
        return o
    def look(self, at, to, fov=40, roll=0, focus=None, stop=.1):
        at, to = Vector(at), Vector(to); o = self.camera; o.location = at; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (to - at).to_track_quat('-Z', 'Y') @ Matrix.Rotation(math.radians(roll), 4, 'Z').to_quaternion()
        c = o.data; c.sensor_width = 36; c.lens = 18 / math.tan(math.radians(fov) / 2); c.clip_end = 500; c.dof.use_dof = bool(stop)
        if stop: c.dof.focus_distance = (Vector(focus) - at).dot((to - at).normalized()) if focus else (to - at).length; c.dof.aperture_fstop = c.lens / 1000 / stop; c.dof.aperture_blades = 7
    def render(self, path, wide=1280, samples=32, exposure=0.0, seed=0):
        s = self.scene; s.render.resolution_x = wide; s.render.resolution_y = wide * 9 // 16; s.cycles.samples = samples; s.cycles.seed = seed; s.view_settings.exposure = exposure; s.render.filepath = path; s.render.image_settings.file_format = 'PNG' if path.endswith('png') else 'JPEG'; s.render.image_settings.quality = 96; bpy.ops.render.render(write_still=True)
