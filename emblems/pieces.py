"""Breaks every logo into pieces and gives it a chiselled surface.

python3 pieces.py ART OUT     ART holds one PNG with transparency for every logo
"""
import json, pickle, sys
from pathlib import Path
import cv2, numpy as np, shapely
from shapely import geometry as G, ops

# name: (width of its longer side in the scene, number of cells it breaks into, thickness)
SIZE = {'25': (4.2, 46, .34), 'nirf': (2.3, 12, .24), 'ugc': (2.3, 15, .22), 'naac': (2.5, 17, .24), 'nba': (2.35, 14, .24), 'jntuh': (2.5, 17, .24),
        'aicte': (2.5, 17, .26), 'idea': (2.35, 12, .24), 'college': (5.7, 44, .22), 'ceer_end': (4.5, 26, .18), 'hack_end': (3.4, 30, .26), 'title': (10.4, 0, .12)}
RING = ['nirf', 'ugc', 'naac', 'nba', 'jntuh', 'aicte', 'idea']
PLAIN = ('nirf', 'ugc', 'nba', 'idea', 'college', 'title')    # one metal all over; the others keep light and dark parts


def outline(alpha, k):
    """The outline of a logo as shapely polygons, in units of the scene, y upwards, middle at 0."""
    m = cv2.resize(alpha, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    c, tree = cv2.findContours((m > 127).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    h, w = alpha.shape; polys = []
    put = lambda q: np.c_[(q[:, 0, 0] / 2 - w / 2) * k, (h / 2 - q[:, 0, 1] / 2) * k]
    if tree is None: return G.MultiPolygon()
    def soft(q):    # takes the steps of the pixels out
        q = q.astype(float); n = len(q)
        if n < 24: return q
        s = min(3., n / 40); r = int(3 * s) + 1; g = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); g /= g.sum()
        return np.stack([np.convolve(np.r_[q[-r:, 0, i], q[:, 0, i], q[:r, 0, i]], g, 'valid') for i in (0, 1)], 1)[:, None]
    for i, q in enumerate(c):
        if tree[0][i][3] >= 0 or len(q) < 8: continue
        holes, j = [], tree[0][i][2]
        while j >= 0:
            if len(c[j]) >= 8: holes.append(put(soft(c[j])))
            j = tree[0][j][0]
        p = G.Polygon(put(soft(q)), holes).buffer(0).simplify(.35 * k)
        polys += [x for x in getattr(p, 'geoms', [p]) if x.area > (4 * k) ** 2]
    return ops.unary_union(polys)


def parts(g): return [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon']


def shatter(shape, n, rng):
    """Voronoi cells, a little uneven, cut out of the shape; every loose bit is a piece of its own."""
    shapely.prepare(shape); x0, y0, x1, y1 = shape.bounds; pts = []
    while len(pts) < n:
        p = rng.uniform((x0, y0), (x1, y1))
        if shape.distance(G.Point(p)) < .08 and all(np.hypot(*(p - q)) > .55 * ((x1 - x0) * (y1 - y0) / n) ** .5 for q in pts[-400:]): pts.append(p)
        elif rng.random() < .004: pts.append(p)
    cells = parts(shapely.voronoi_polygons(G.MultiPoint(pts), extend_to=shape.buffer(1)))
    out = []
    for s in parts(shape):
        if s.area < .0045 or (s.bounds[2] - s.bounds[0] < .32 and s.bounds[3] - s.bounds[1] < .32): out.append(s); continue
        for c in cells:
            out += parts(s.intersection(c))
    big = [p for p in out if p.area > 2e-4]; small = [p for p in out if p.area <= 2e-4]
    for p in small:     # crumbs stay with their neighbour
        i = min(range(len(big)), key=lambda j: big[j].distance(p)); u = big[i].union(p.buffer(1e-5))
        if u.geom_type == 'Polygon': big[i] = u
    return big


def mesh(p, thick):
    """A flat piece with a front, a back and sides. Gives points, triangles of the front, all other faces."""
    tri = [t for t in parts(shapely.constrained_delaunay_triangles(p))]
    v, seen, front = [], {}, []
    def at(q):
        q = (round(q[0], 6), round(q[1], 6))
        if q not in seen: seen[q] = len(v); v.append(q)
        return seen[q]
    for t in tri:
        a = [at(q) for q in t.exterior.coords[:3]]
        if len(set(a)) < 3: continue
        if not t.exterior.is_ccw: a.reverse()
        front.append(a)
    n = len(v); other = [[a + n for a in reversed(f)] for f in front]
    for ring in (p.exterior, *p.interiors):
        c = [at(q) for q in ring.coords]; back = ring.is_ccw ^ (ring is not p.exterior)
        for a, b in zip(c, c[1:]):
            if a != b: other.append([a, a + n, b + n, b] if back else [b, b + n, a + n, a])
    assert len(v) == n, 'a corner of the edge is missing in the front'
    v = np.array(v); z = np.full(n, thick / 2)
    return np.vstack([np.c_[v, z], np.c_[v, -z]]).astype(np.float32), front, other


def surface(a, k, edge, plain):
    """The colours, run on past the edge; silver: light and dark metal after the light and dark of the drawing, and a normal map with bevelled edges and relief."""
    al = a[..., 3]; hard = al > 235
    _, lab = cv2.distanceTransformWithLabels((~hard).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.where(hard); ids = lab[ys, xs]; ref = np.zeros(lab.max() + 1, np.int64); ref[ids] = np.arange(len(ys)); near = ref[lab]
    rgb = np.where(hard[..., None], a[..., :3], a[ys[near], xs[near], :3]).astype(np.uint8)
    lum = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)[..., 0].astype(np.float32) / 255; lo, hi = np.percentile(lum[hard], (3, 97)); lum = np.clip((lum - lo) / max(hi - lo, .05), 0, 1)
    if plain: lum[:] = 1
    d = cv2.distanceTransform((al > 127).astype(np.uint8), cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
    n, part = cv2.connectedComponents((al > 127).astype(np.uint8)); half = np.zeros(n); np.maximum.at(half, part.ravel(), d.ravel()); w = np.maximum(np.minimum(edge / k, .42 * half[part]), 1)    # small letters get a small bevel
    bevel = np.sqrt(np.clip(1 - (1 - np.clip(d / w, 0, 1)) ** 2, 0, 1)) * w * .8
    h = cv2.GaussianBlur(bevel.astype(np.float32), (0, 0), max(1.6, .0052 / k)) + cv2.GaussianBlur(lum, (0, 0), max(1.4, .0045 / k)) * .020 / k; h = h.astype(np.float32)
    gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8; gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8
    n = np.dstack([-gx, gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    tone = ((.36 + .58 * lum) * 255).astype(np.uint8); return rgb, np.dstack([tone] * 3), ((n * .5 + .5) * 65535).astype(np.uint16)


def main(art, out):
    out = Path(out); out.mkdir(exist_ok=True); rng = np.random.default_rng(25); store, shape_of, alpha_of = {}, {}, {}
    for name, (size, cells, thick) in SIZE.items():
        a = cv2.cvtColor(cv2.imread(f'{art}/{name.removesuffix("_end")}.png', -1), cv2.COLOR_BGRA2RGBA); k0 = size / max(a.shape[:2]); a = cv2.copyMakeBorder(a, 24, 24, 24, 24, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0)); h, w = a.shape[:2]; k = k0
        shape = outline(a[..., 3], k); ps = shatter(shape, cells, rng) if cells else parts(shape); colour, rgb, nor = surface(a, k, .075 if name in ('college', 'hack_end') else .055, name in PLAIN)
        cv2.imwrite(f'{out}/{name}_c.png', cv2.cvtColor(np.dstack([rgb, a[..., 3]]), cv2.COLOR_RGBA2BGRA)); cv2.imwrite(f'{out}/{name}_k.png', cv2.cvtColor(np.dstack([colour, a[..., 3]]), cv2.COLOR_RGBA2BGRA)); cv2.imwrite(f'{out}/{name}_n.png', nor[..., ::-1])
        shape_of[name], alpha_of[name] = shape, (a[..., 3], k); store[name] = dict(size=(w * k, h * k), thick=thick, pieces=[])
        for p in ps:
            v, f, o = mesh(p, thick); c = np.r_[np.array(p.representative_point().coords[0]) * .3 + np.array(p.centroid.coords[0]) * .7, 0]
            store[name]['pieces'].append(dict(centre=c, area=p.area, v=v - c, front=f, other=o, uv=np.c_[v[:, 0] / (w * k) + .5, v[:, 1] / (h * k) + .5].astype(np.float32)))
        print(name, 'pieces', len(ps), 'corners', sum(len(p['v']) for p in store[name]['pieces']), 'area kept', round(sum(p.area for p in ps) / shape.area, 4), flush=True)
    # the pieces of the three last logos first look like bits of the broken ones
    pick = RING + ['25', '25', '25']
    for name in ('college', 'ceer_end', 'hack_end'):
        for p in store[name]['pieces']:
            best = (-1,)
            q = p['v'][:len(p['v']) // 2, :2]; q = q[rng.permutation(len(q))[:40]]; q = np.vstack([q, q * .5, [[0, 0]]])
            for _ in range(50):
                s = pick[rng.integers(len(pick))]; al, k = alpha_of[s]; h, w = al.shape; t = rng.uniform(0, 6.28); r = np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]]); c = rng.uniform(.15, .85, 2) * (w, h)
                e = (q @ r.T / k * (1, -1) + c).astype(int); ok = (e >= 0).all(1) & (e < (w, h)).all(1); cover = (al[e[ok, 1], e[ok, 0]] > 127).sum() / len(e)
                if cover > best[0]: best = (cover, s, r, c, k, w, h)
                if cover > .97: break
            _, s, r, c, k, w, h = best; e = p['v'][:, :2] @ r.T / k * (1, -1) + c; p['old'] = s; p['olduv'] = np.c_[e[:, 0] / w, 1 - e[:, 1] / h].astype(np.float32)
    pickle.dump(store, open(out / 'pieces.pkl', 'wb')); print('all', sum(len(s['pieces']) for s in store.values()))


if __name__ == '__main__': main(*sys.argv[1:3])
