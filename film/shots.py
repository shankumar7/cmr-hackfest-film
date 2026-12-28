"""The shots: what the camera does, how the light falls and what moves. Times are seconds from the start of a shot.

    python shots.py SHOT FROM:TO[:STEP] WIDTH SAMPLES FOLDER      draws pictures of a shot
"""
import math, os, sys
BPM = 100.0; BAR = 240 / BPM; BEAT = BAR / 4; RATE = 30; LEAD = .72; FILM = 149.5   # LEAD: the first bar begins here
HIT = 8 / 9   # The last chord comes this long after the start of the last shot
at_bar = lambda n: LEAD + n * BAR
# The song is shortened where nobody sings, a little before a bar: (second of the song, seconds taken). From the last chorus on it stays whole.
MUSIC = [(0, at_bar(8) - .66), (at_bar(12) - .66, 12 * BAR + .26), (at_bar(12) - .40, .38), (at_bar(43) - .02, 16 * BAR - .34), (at_bar(63) - .36, FILM - at_bar(36) + .36)]
W, C = (.97, .98, 1), (.84, .92, 1)
S = lambda a, b, t: (lambda x: x * x * (3 - 2 * x))(min(1, max(0, (t - a) / (b - a))))
mix = lambda a, b, k: tuple(p + (q - p) * k for p, q in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * k

class Shot:
    exposure = 0.0; samples = 1.0; plan = 9.0; plan_at = (0, 0, 0); printed = ('road',); T = 1.0
    def build(self, p): ...
    def camera(self, t): ...   # at, to, field of view, roll, focus, lens opening
    def light(self, s, t): ...

class Table(Shot):
    """The plans on the table, seen very near. The light finds them."""
    printed = ('cream',); plan = 11.0
    def build(self, p): s = p.Set(self.plan, self.plan_at, self.printed); p.table(s); return s
    def camera(self, t): k = t / self.T; return mix((-3.3, -4.6, 1.25), (-.9, -4.0, 2.0), k), mix((-1.2, -.5, 0), (.2, .35, 0), k), 40, -9 + 5 * k, mix((-2.2, -.6, .1), (-.4, -.2, .1), S(1, self.T, t)), .12
    def light(self, s, t):
        k = S(.2, 2.6, t) * (1 - .9 * S(self.T - .5, self.T, t)); s.fill(.003 + .02 * k, (.9, .95, 1)); s.lamp('key', (-6 + t * .3, 3.6, 2.2), (0, -.6, 0), 420 * k, .35, (.92, .96, 1), 80); s.lamp('rim', (5, 5, 1.4), (0, 0, 0), 120 * k, .4, (.95, .97, 1), 80); s.reveal(-.1 + 1.4 * S(.6, 5.0, t))

class Arch(Shot):
    """The entrance: first only an outline against the lit avenue, then the lamps come on and the camera rises over it, as from a drone. The avenue opens behind it."""
    people = [(-4.7, -1.2, -7, 20, 17), (1.2, 4.7, -6, 20, 17)]
    def exposure(self, t): return -.1 - .3 * self.up(t)
    def up(self, t): return S(1.15 * BAR, self.T + .9, t)
    def build(self, p): s = p.Set(self.plan, self.plan_at, self.printed); p.arch(s); p.crowd(s, self.people, .95, 180, 'walk', (0, .55)); self.p = p; return s
    def camera(self, t): k = t / self.T; u = self.up(t); return mix(mix((2.6, -13.5, 1.3), (1.2, -10.8, 1.55), k), (.3, -7.0, 8.7), u), mix((-.5, 4, 3.1), (.1, 11.5, .2), u), 58, 2 - 2 * k, mix((0, 0, 3.2), (0, 2, 2), u), .13 - .04 * u
    def light(self, s, t):
        a = 2 * BEAT; self.p.arch_light(s, 1); on = S(a, a + .12, t) * (1 - .8 * S(a + .2, a + .26, t) + .8 * S(a + .3, a + .36, t)); s.scene.objects['key'].data.energy = 1500 * on; s.scene.objects['far'].data.energy = 7000 * S(0, 1.4, t); s.scene.objects['side'].data.energy = 2600 * S(.4, 2, t); s.fill(.003 + .012 * on); s.reveal(-.1 + 1.4 * S(a, 2 * BAR, t)); self.p.live(s, t, BEAT)

class Front(Shot):
    exposure = -.45; printed = ('road', 'board'); sign = True
    def build(self, p): s = p.Set(self.plan, self.plan_at, self.printed); p.front(s, sign=self.sign); self.p = p; return s
    def windows(self, s, k): s.mats['warm'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 3.0 * k
    def light(self, s, t): self.p.front_light(s, 1)
class Medal(Front):
    """The emblem of the 25 years on the roof."""
    sign = False; exposure = -.25
    def camera(self, t): k = t / self.T; return mix((8.6, -4.6, 4.5), (7.3, -4.1, 4.85), k), mix((6.0, 0, 5.1), (5.9, 0, 5.05), k), 40, -4 + 3 * k, (6.2, -.2, 5.06), .10
    def light(self, s, t): self.p.front_light(s, .5); s.lamp('spot', (3.0 + t * .8, -4.5, 6.4), (6.2, 0, 5.0), 150 * S(.1, 1.2, t), .12, (.98, .98, 1), 40, 'SPOT'); self.windows(s, .6)
class Arrive(Front):
    """Among the people who walk to the college with their bags."""
    exposure = -.3; sign = False   # The new sign is not there yet
    def build(self, p): s = Front.build(self, p); p.crowd(s, [(-4.4, -.5, -18.6, -12, 13), (.9, 4.6, -18.6, -12, 13)], .56, 180, 'walk', (0, .42)); return s
    def camera(self, t): k = t / self.T; return mix((.45, -21.4, .42), (.15, -19.9, .62), k), mix((.3, -8, 1.25), (0, -6, 1.75), k), 52, 3 - 3 * k, mix((0, -17.0, .4), (0, -13.5, .6), k), .05
    def light(self, s, t): self.p.front_light(s, 1); s.lamp('people', (-6, -21, 4.5), (0, -14.5, .2), 420, .2, (.98, .98, 1), 70); self.p.live(s, t, BEAT)
class Block(Shot):
    """Block 4 in the dark with the banner still rolled up. A lamp climbs the wall while the music rises."""
    printed = ('cream', 'road'); share = .03; exposure = .1
    def build(self, p): s = p.Set(self.plan, self.plan_at, self.printed); p.block(s, self.share); self.p = p; return s
    def camera(self, t): k = S(-.5, self.T + .5, t); return mix((2.4, -7.6, .7), (1.7, -9.0, .8), k), mix((.6, 0, 2.2), (.1, 0, 4.9), k), 60, 7 - 3 * k, mix((0, 0, 2), (0, 0, 6), k), .10
    def windows(self, s, k): s.mats['warm'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 2.6 * k
    def light(self, s, t): k = t / self.T; self.p.block_light(s, .35 + .2 * k); s.lamp('key', (-3.8, -10, 7), (.2, 0, .8 + 6.2 * S(0, self.T, t)), 900 * S(.1, 1.2, t), .2, (.97, .98, 1), 17 + 8 * k, 'SPOT'); f = t % BEAT / BEAT; self.windows(s, .25 if t < BAR else .25 + .75 * k * (1 - f)); s.reveal(-.1 + 1.4 * S(.3, 4, t))
class Unroll(Block):
    """The drop: the banner falls open."""
    share = 1.0; exposure = .3
    def camera(self, t): k = .72 * (1 - math.exp(-t * 1.5)) + .28 * t / self.T; return mix((1.2, -7.2, .6), (2.5, -10.2, 1.0), k), mix((0, 0, 4.7), (-.1, 0, 3.6), k), 64, 5 - 4 * k, (0, 0, 4), .07
    def light(self, s, t):
        self.p.block_light(s, 1); self.windows(s, 1); k = min(1, t / .55); k = k * k; k = k if t < .55 else 1 + .02 * math.exp(-(t - .55) * 4) * math.sin((t - .55) * 22); hang(s, max(.03, k), t)
class Themes(Block):
    """All themes in one move: down the parapets on the left, under the banner to the other side and up again."""
    share = 1.0; exposure = .25
    def camera(self, t):
        k = t / self.T; e = -1 + 2 * S(.40, .62, k); low = S(-.06, .47, k) - S(.53, 1.06, k); return mix((e * .75, -4.4, 5.6), (e * 1.15, -4.1, 2.2), low), mix((e * 2.75, 0, 5.55), (e * 2.85, 0, 2.35), low), 56, e * (5 - 3 * low), mix((e * 2.8, 0, 5.4), (e * 2.9, 0, 2.4), low), .06
    def light(self, s, t):
        self.p.block_light(s, 1); self.windows(s, 1); hang(s, 1, t + 3)
        for beat, i in list(enumerate((0, 2, 4, 6, 8, 10))) + [(8 + m, i) for m, i in enumerate((9, 7, 5, 3, 1))]:   # one name on every beat, where the camera is
            k = 1 if beat == 0 else min(1, max(0, (t - beat * BEAT + .06) / .14)); o = s.names[i]; o.hide_render = k <= 0; o.location.y = -.012 - .9 * (1 - k) ** 2

class Old(Shot):
    """The sign of Hackfest 3.0, whole, in the dark."""
    printed = ('wall',); exposure = .3; first = 0.0
    def build(self, p): s = p.Set(self.plan, self.plan_at, self.printed); p.old(s, self.first); self.p = p; return s
    def camera(self, t): k = t / self.T; return mix((-4.4, -14.2, 4.0), (-3.6, -12.6, 3.7), k), (.1, -.3, 2.75), 45, -3 + k, (0, -1, 3), .10
    def light(self, s, t): self.p.old_light(s, .06 + .94 * S(.1, 1.6, t)); self.p.fall(s, 0)
class Break(Old):
    """It trembles, tears and falls. The pieces stay on the ground."""
    def camera(self, t): k = S(1.8, self.T, t); return mix((-3.5, -12.4, 3.6), (-2.6, -10.2, 2.4), k), mix((.1, -.3, 2.6), (.2, -1.4, 1.1), k), 45, -2 + 3 * k, mix((0, -1, 3), (0, -2.4, .4), S(2.0, 4.2, t)), .10
    def light(self, s, t):
        self.p.old_light(s, 1 - .97 * S(self.T - 1.0, self.T - .1, t)); go = BAR; self.p.fall(s, max(0, (t - go) / 1.25))
        if t < go: s.scene.objects['key'].data.energy *= 1 - .5 * S(go - .4, go - .3, t) + .5 * S(go - .3, go - .22, t)

class Rise(Front):
    """The second drop: the new sign puts itself together in the round garden, on the beats."""
    exposure = -.3
    def camera(self, t): k = .60 * (1 - math.exp(-t * 1.4)) + .40 * t / self.T; return mix((-1.3, -11.2, .85), (-3.3, -14.2, 1.15), k), mix((0, -7, 1.9), (.1, -5, 2.2), k), 52, -5 + 4 * k, (0, -7.2, 1.7), .10
    def light(self, s, t):
        self.p.front_light(s, .8); self.windows(s, 1); s.lamp('sign', (-4, -13, 4.5), (0, -7.2, 1.7), 420, .2, (1, .99, .97), 45, 'SPOT'); assemble(s, t)
class Palms(Shot):
    """The palm avenue from a roof. People walk on both roads."""
    exposure = -.1
    def build(self, p): s = p.Set(self.plan, self.plan_at, self.printed); p.palms(s); p.crowd(s, [(-2.9, -1.2, -1, 17, 8)], .95, 180, 'walk', (0, .75)); p.crowd(s, [(1.2, 2.9, 1, 20, 8)], .95, 0, 'walk', (0, -.75)); self.p = p; return s
    def camera(self, t): k = t / self.T; return mix((2.6, -10.5, 7.6), (.9, -7.4, 8.4), k), mix((-.5, 7.5, 0), (-.1, 9.5, 0), k), 54, 5 - 4 * k, (0, 6, .5), .09
    def light(self, s, t): self.p.palms_light(s, 1); self.p.live(s, t, BEAT)
class Launch(Block):
    """The launch of the banner, in card: people cheer under it, paper falls, balloons go up."""
    printed = ('road',); share = 1.0; exposure = -.1
    def build(self, p): s = p.Set(self.plan, self.plan_at, self.printed); p.launch(s); self.p = p; return s
    def camera(self, t): k = S(-.6, self.T + .6, t); return mix((-2.5, -7.4, .62), (1.5, -7.0, .95), k), mix((-.5, -1.5, 1.12), (.15, -1.5, 1.30), k), 55, -3 + 4 * k, (0, -2.7, .5), .055
    def light(self, s, t): self.p.block_light(s, .8); s.lamp('people', (3.6, -8.5, 4.6), (0, -2.6, .5), 330, .2, (.98, .98, 1), 60, 'SPOT'); self.windows(s, 1); hang(s, 1, t + 1); self.p.live(s, t, BEAT); self.p.rain(s, t); self.p.lift(s, t)

class Hall(Shot):
    """The auditorium. The seats take their colour row by row, on the beat."""
    printed = (); exposure = .3
    def build(self, p): s = p.Set(self.plan, self.plan_at, self.printed); p.hall(s, 0); self.p = p; return s
    def camera(self, t): k = t / self.T; return mix((-.4, -9.4, 2.9), (.5, -6.6, 2.4), k), mix((0, 8, 2.0), (0, 8, 2.2), k), 66, 0, (0, 4, 1), .05
    def rows(self, t): return 0 if t < 2 * BEAT else 1 + int((t - 2 * BEAT) / (BEAT / 5))
    def light(self, s, t):
        n = self.rows(t); self.p.hall_light(s, 1)
        for k, row in enumerate(s.rows):
            for o in row:
                d = s.seats['lit' if k < n else 'plain']
                if o.data != d: o.data = d
        for i in range(5): s.scene.objects[f'row{i}'].data.energy = 260 * (.25 + .75 * S(BEAT * i, BEAT * i + .08, t))
class Stage(Hall):
    """From the seats to the stage: the signs light up, then the screen with the welcome."""
    exposure = .15
    def build(self, p): s = p.Set(self.plan, self.plan_at, self.printed); p.hall(s, 99, True); self.p = p; return s
    def camera(self, t): k = S(-.9, self.T + .9, t); return mix((-1.9, 15.6, 2.95), (0, 6.6, 3.05), k), mix((-.5, -6, 2.6), (0, -11, 3.15), k), 56, -2 + 2 * k, mix((-1.5, 9, 1.8), (0, -11, 3.5), S(.6, 3.0, t)), .055
    def light(self, s, t):
        f = lambda a: S(a, a + .06, t) * (1 - .8 * S(a + .12, a + .16, t) + .8 * S(a + .20, a + .25, t)); self.p.stage_light(s, .55 + .45 * S(0, .1, t) - .35 * S(.5 * BAR, .75 * BAR, t), f(.25 * BAR), f(.75 * BAR)); self.p.live(s, t, BEAT)

class Vine(Hall):
    """The last edition: the sign with its vines before the stage, the guests behind it."""
    exposure = .1; past = 'vine'
    def build(self, p): s = p.Set(self.plan, self.plan_at, self.printed); p.hall(s, 99, True, self.past); self.p = p; return s
    def camera(self, t): k = t / self.T; return mix((4.5, 2.6, 1.34), (3.9, 1.7, 1.42), k), mix((3.95, -2.2, 1.44), (3.86, -2.2, 1.50), k), 46, 2 - 2 * k, (3.75, -2.0, 1.3), .035
    def light(self, s, t): self.p.stage_light(s, 1, 1, 1); s.lamp('near', (1.6, 1.6, 3.6), (3.75, -2.1, 1.3), 260, .2, (.98, .98, 1), 60, 'SPOT'); self.p.live(s, t, BEAT)
class Honour(Vine):
    """The guests are honoured on the stage."""
    past = 'honour'; exposure = -.5
    def camera(self, t): k = t / self.T; return mix((3.0, 1.0, 1.75), (.6, .2, 1.85), k), mix((.3, -6.3, 2.05), (-.45, -6.2, 2.05), k), mix(56, 50, k), -2 + 2 * k, (-.6, -6.0, 2.0), .05
    def light(self, s, t): self.p.stage_light(s, 1, 1, 1); s.lamp('near', (2.5, .5, 5.0), (-.6, -6.1, 1.9), 300, .2, (.98, .98, 1), 50, 'SPOT'); self.p.live(s, t, BEAT)
class Group(Vine):
    """The picture of all together; the light of a camera flashes."""
    past = 'group'; exposure = -.7
    def camera(self, t): k = t / self.T; return mix((-1.4, 7.6, 3.3), (0, 5.0, 3.0), k), mix((-.3, -7, 2.35), (0, -7, 2.45), k), 56, -1 + k, (0, -5, 1.8), .05
    def light(self, s, t): f = sum(math.exp(-(t - a) * 9) for a in (BAR, BAR + 2 * BEAT) if t >= a); self.p.stage_light(s, 1, 1, 1); s.lamp('near', (0, 3.5, 4.4), (0, -5.5, 1.6), 200 + 2000 * f, .25, (.98, .98, 1), 80); self.p.live(s, t, BEAT)

class Convener(Shot):
    """A card with the photograph of the convener comes up before a red round."""
    printed = ('floor',); exposure = -.1; CARD = (-1.12, 1.55, 1.52); side = 1; crop = (150, 285, 510, 479); unit = 3.72 / 360; warm = 230; behind = (-1.98, 2.92)
    def build(self, p): s = p.Set(self.plan, self.plan_at, self.printed); c = self.crop; p.tribute(s, self.behind, ((c[2] - c[0]) * self.unit, (c[3] - c[1]) * self.unit), 2.75 * self.side); self.p = p; return s
    def place(self, t): k = min(1, t / .42); return (self.CARD[0], self.CARD[1], self.CARD[2] - 4.4 * (1 - k) ** 2.6 + (.05 * math.exp(-(t - .42) * 5) * math.sin((t - .42) * 16) if t > .42 else 0))
    def camera(self, t): k = t / self.T; e = self.side; return mix((1.3 * e, -6.3, 2.1), (-.1 * e, -5.5, 2.4), k), mix((.55 * e, 2, 2.35), (.35 * e, 2, 2.42), k), 54, e * (2.5 - 3 * k), (-1.1 * e, 1.5, 2.2), .05
    def light(self, s, t): self.p.tribute_light(s, 1); s.photo.location = self.place(t)
class Principal(Convener):
    """The same for the principal, the other way round."""
    side = -1; CARD = (1.62, 1.55, 1.60); crop = (0, 188, 372, 500); unit = .0070; warm = None; behind = (2.05, 3.02)

class Night(Shot):
    """The Hackfest itself: 36 hours at the tables. A day goes, a night, another day; the hours run on the wall."""
    exposure = .1
    def build(self, p): s = p.Set(self.plan, self.plan_at, self.printed); p.night(s); self.p = p; return s
    def camera(self, t): k = S(-1.5, self.T + 1.5, t); return mix((3.3, -2.9, 1.75), (-.2, .2, 2.65), k), mix((.6, 9, 1.9), (-.4, 13, 2.45), k), 58, 3 - 3 * k, mix((1.8, 4.7, 1.2), (0, 10, 2), k), .05
    WHEN = [(0, 0), (.22, 4.1), (.95, 5.4), (1.12, 11), (1.92, 12.6), (2.0, 13), (2.96, 25), (3.12, 26), (3.92, 27.3), (4.12, 29.5), (4.92, 30.6), (5.12, 32), (6, 33.4)]   # bars, hours: the rounds of the timetable, with the night between them
    def hour(self, t): b = t / BAR; return next((mix(h, i, (b - a) / (c - a)) for (a, h), (c, i) in zip(self.WHEN, self.WHEN[1:]) if b < c), self.WHEN[-1][1])
    def light(self, s, t): self.p.hours(s, self.hour(t)); self.p.live(s, t, BEAT)
class Team(Shot):
    """The coordinators step up, one after the other on the beat."""
    printed = ('floor',); exposure = -.35
    def build(self, p): s = p.Set(self.plan, self.plan_at, self.printed); p.sheet_wall(s); p.team(s); self.p = p; return s
    def camera(self, t): k = t / self.T; return mix((-.55, -6.9, 1.9), (.35, -6.2, 2.0), k), mix((0, 2, 2.05), (.1, 2, 2.10), k), 56, -1.5 + 2 * k, (0, 1.2, 1.4), .05
    def light(self, s, t):
        self.p.tribute_light(s, 1.15)
        for i, (o, _, x, y, h, *_, own, kind, floor) in enumerate(s.people):
            k = min(1, max(0, (t - .12 - i * BEAT / 4) / .26)); o.hide_render = k <= 0; o.location = (x, y, -2.2 * (1 - k) ** 2.2 + .05 * max(0, math.sin((t / BEAT + own * .3) * math.pi))); o.rotation_euler = (0, math.radians(1.6 * math.sin(t / BEAT * math.pi / 2 + own * 6)), math.radians(-x * 3))

class End(Front):
    """The whole college, straight on, when the last chorus begins. Everything is lit."""
    exposure = -.6
    def build(self, p): s = Front.build(self, p); s.mixed = True; p.crowd(s, [(-8.5, 8.5, -17.2, -12.0, 64)], .60, 0, 'cheer', near=.42); return s
    def camera(self, t): k = 1 - (1 - min(1, t / self.T)) ** 2; return mix((0, -26, 1.6), (0, -31, 1.7), k), (0, 0, mix(4.2, 4.75, k)), 43, 0, (0, -3, 3), .12
    def light(self, s, t): k = .04 + .96 * S(HIT - .05, HIT + .1, t); self.p.front_light(s, k); self.windows(s, k); assemble(s, 9); s.lamp('people', (5, -29, 7), (0, -14.5, .3), 900 * k, .4, (.98, .98, 1), 50); self.p.live(s, t, BEAT)

class Tour(Shot):
    """The college after the welcome, without a word."""
    printed = ()
    def build(self, p):
        import tour; s = p.Set(self.plan, self.plan_at, self.printed); getattr(tour, self.place)(s); self.p = p; self.q = tour; return s
class Court(Tour):
    place = 'court'; exposure = -1.0
    def camera(self, t): k = t / self.T; return mix((-4.6, -37.4, .62), (.6, -36.6, 1.05), k), mix((.6, -29.5, 1.05), (1.6, -29, 1.15), k), 56, -2 + 3 * k, (1.2, -30, .8), .035
    def light(self, s, t): self.p.front_light(s, .9); s.lamp('people', (-9, -37, 7), (0, -29.5, .3), 1500, .2, W, 75); s.lamp('rim', (9, -23, 6), (0, -30, .3), 700, .6, W, 75); self.p.live(s, t, BEAT); self.q.throw(s, t, BEAT)
class Second(Tour):
    place = 'block2'; exposure = -1.1
    def camera(self, t): k = S(-.6, self.T + .6, t); return mix((2.9, -13.6, .7), (-.9, -9.6, 1.9), k), mix((.2, 0, 2.5), (0, 0, 2.75), k), 62, 3 - 3 * k, (0, -2, 1.5), .05
    def light(self, s, t): self.q.sun(s, 1, (-13, -15, 13), (0, -1, 2), 3400, ((12, -10, 6), (0, -2, 1.5), 500)); self.p.live(s, t, BEAT)
class Cafe(Tour):
    place = 'cafeteria'; exposure = -.9
    def camera(self, t): k = t / self.T; return mix((-6.6, -8.2, 1.35), (-1.6, -7.4, 1.75), k), mix((-1.2, 0, 2.1), (-.4, 0, 2.05), k), 56, 2 - 3 * k, (-1, -.8, 1.5), .06
    def light(self, s, t): self.q.sun(s, 1, (-9, -12, 9), (0, 0, 1.2), 1700, ((9, -6, 4), (0, 1, 1), 260)); s.lamp('in', (0, .6, 3.3), (0, .6, 0), 260, 5, W, 170); self.p.live(s, t, BEAT)
class Buses(Tour):
    place = 'buses'; exposure = -1.05; plan = 14.0
    def camera(self, t): k = S(-.5, self.T + .5, t); return mix((-9.5, -11.5, 1.5), (-4.5, -12.5, 3.3), k), mix((-.5, 2, 1.9), (.4, 2, 1.7), k), 58, -2 + 2 * k, (0, 0, 1.5), .08
    def light(self, s, t): self.q.sun(s, 1, (-16, -16, 15), (0, 1, 1), 6000, ((14, 14, 9), (0, 3, 1), 1500)); self.q.drive(s, t, S); self.p.live(s, t, BEAT)
class Avenue(Tour):
    place = 'avenue'; exposure = -.8; plan = 16.0
    def camera(self, t): k = t / self.T; return mix((-1.8, -20, 15.0), (0, -11, 18.5), k), mix((-.8, 6, 0), (0, 16, 0), k), 60, 5 - 5 * k, (0, 6, 0), .10
    def light(self, s, t): k = 1 - .97 * S(CHORD - at_bar(57) - 1.5, CHORD - at_bar(57) - .5, t); self.q.sun(s, k, (-42, -6, 34), (0, 12, 0), 42000, ((30, 60, 26), (0, 20, 0), 12000)); self.p.live(s, t, BEAT)
class Whole(Tour):
    """The last chord: all of the college, and the camera leaves."""
    place = 'whole'; exposure = -1.45
    def camera(self, t): k = 1 - (1 - t / self.T) ** 2; return mix((0, -17.5, 6.6), (0, -34, 17.5), k), mix((0, 1, 2.9), (0, 6, .6), k), 52, 0, (0, 0, 3), .10
    def light(self, s, t): self.p.front_light(s, .8); s.lamp('sky', (-34, -26, 34), (0, 12, 0), 26000, .2, W, 80); s.lamp('back', (30, 58, 24), (0, 24, 2), 9000, 1.5, C, 80); self.windows(s, 1); assemble(s, 9); self.p.live(s, t, BEAT)
    windows = Front.windows

def hang(s, share, t):
    """Lets the cloth of the banner hang and swing."""
    me = s.scene.objects['cloth'].data; nx, nz = 18, 90; long = 5.6; wide = long * .24; top = 6.95; co = []
    for j in range(nz + 1):
        for i in range(nx + 1):
            x, d = i / nx - .5, j / nz * share; co += [x * wide, -.14 - .04 * math.sin(d * 11 + x * 3 - t * 5) * d - .03 * math.sin(x * 9 + d * 5 + t * 2) * (.3 + d) - .10 * d, top - d * long]
    for j in range(nz + 1):
        for i in range(nx + 1):
            for l in s.cloth_loops.setdefault((j, i), []): me.uv_layers[0].data[l].uv = (i / nx, 1 - j / nz * share)
    if not s.cloth_loops.get('done'):
        for l in me.loops: s.cloth_loops.setdefault(divmod(l.vertex_index, nx + 1), []).append(l.index)
        s.cloth_loops['done'] = [0]
        for l in me.loops: j, i = divmod(l.vertex_index, nx + 1); me.uv_layers[0].data[l.index].uv = (i / nx, 1 - j / nz * share)
    me.vertices.foreach_set('co', co); me.update()

def assemble(s, t):
    """Bars, arrow and letters of the sign come together: each has its beat."""
    from mathutils import Matrix, Vector
    if not hasattr(s, 'home'):
        import bpy; bpy.context.view_layer.update(); s.home = [o.matrix_world.copy() for o in s.parts]
    far = [(-5, -2, 1.2), (4, 1, 3.4), (-3, 2, 3.6), (5, -3, .4), (-7, -2.5, 1.5), (-1, -4, 2), (0, -4, 3), (1.5, -4, 2)]; hit = [.0, 1, .5, 1.5, 3, 4, 4.5, 5]
    for o, m, f, b in zip(s.parts, s.home, far, hit):
        k = min(1, max(0, (t - (b * BEAT - .30)) / .30)) if b else min(1, .4 + t / .25); k = k ** 2.2; a = 1 - k; o.hide_render = k <= 0
        for c in o.children: c.hide_render = k <= 0
        if k < 1: o.matrix_world = Matrix.Translation(Vector(f) * a) @ Matrix.Translation(m.translation) @ Matrix.Rotation(a * 1.6, 4, Vector(f).normalized()) @ Matrix.Translation(-m.translation) @ m
        else: o.matrix_world = m

# name, bars
ORDER = [('table', 2, Table), ('arch', 3, Arch), ('palms', 2, Palms), ('arrive', 1.5, Arrive), ('medal', 1.5, Medal), ('block', 2, Block),
         ('unroll', 2, Unroll), ('launch', 2, Launch), ('themes', 4, Themes),
         ('vine', 1.5, Vine), ('honour', 1.5, Honour), ('group', 2, Group), ('break', 3, Break),
         ('rise', 3, Rise), ('night', 6, Night), ('principal', 2.25, Principal), ('convener', 2.25, Convener), ('team', 2.5, Team), ('hall', 2, Hall), ('stage', 2, Stage), ('end', None, End), ('court', 2, Court), ('second', 1.5, Second), ('cafe', 1.5, Cafe), ('buses', 2, Buses), ('avenue', 2, Avenue), ('whole', None, Whole)]
UNTIL = dict(stage=at_bar(48) - HIT, end=at_bar(50), whole=FILM); CHORD = at_bar(59)   # The welcome comes with the last chorus; the last chord of the song closes the film
SHOTS, at = {}, 0.0
for name, bars, kind in ORDER:
    long = UNTIL[name] - at if name in UNTIL else bars * BAR + (LEAD if not at else 0); a, b = round(at * RATE), round((at + long) * RATE); shot = kind() if kind else None
    if shot: shot.T = (b - a) / RATE
    SHOTS[name] = (a, b, shot); at += long
LAST = round(FILM * RATE)

if __name__ == '__main__':
    import places
    name, span, wide, samples, out = sys.argv[1], [int(x) for x in sys.argv[2].split(':')], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; shot = SHOTS[name][2]; s = shot.build(places); s.cloth_loops = {}; os.makedirs(out, exist_ok=True)
    for f in range(*span):
        t = f / RATE; shot.light(s, t); s.look(*shot.camera(t)); s.render(os.path.join(out, f'{name}_{f:04}.jpg'), wide, max(4, round(samples * shot.samples)), shot.exposure(t) if callable(shot.exposure) else shot.exposure, seed=f)
