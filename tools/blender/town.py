"""Building kit for the three worlds mesto, poklic and drzava: houses with single tiles, paving stones, leaves,
rocks and mountains with flat planes and crisp worn edges.  A Kit collects plain numpy pieces (corners, faces,
one colour per corner) and turns them into one mesh, so a whole street costs a second or two."""
from worlds import *
import worlds as W
from contextlib import contextmanager
from mathutils.geometry import tessellate_polygon

A = np.array
X = lambda x, y: x * (y + D) / D                           # where to stand at depth y to show up at x on the stage
Z = lambda z, y: CZ + (z - CZ) * (y + D) / D               # the same for heights
SH = A(rgb("#3b2f6b"))                                     # what the lower ends of things fade to
MATS = dict(wall=dict(rough=.92), wood=dict(rough=.78), tile=dict(rough=.62), stone=dict(rough=.72), rock=dict(rough=.95), leaf=dict(rough=.7), cloth=dict(rough=.85), glass=dict(rough=.10, coat=1), lit=dict(rough=.5, emit=.9), moon=dict(rough=1, emit=1.6), glow=dict(rough=.4, emit=5.0), bulb=dict(rough=.4, emit=1.9),
            soft=dict(rough=.5, emit=.55), metal=dict(rough=.42, metal=.7), gold=dict(rough=.28, metal=.85), paint=dict(rough=.32, coat=.4), snow=dict(rough=.9), wet=dict(rough=.58))


def begin():
    """the module lives on between two worlds of one run"""
    W._c.clear(); W.R.seed(11); random.seed(3); np.random.seed(3)


def lin(c): return A(rgb(c), float)
def shade(c, f): return np.clip(lin(c) * f, 0, 1)
def tint(a, b, t): return lin(a) * (1 - t) + lin(b) * t


_BF = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


def _bev():
    """template of a box with cut edges: corner signs, which axis is full, faces, is it an edge"""
    S = [(a, b, c) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]; V = [(s, ax) for s in S for ax in range(3)]; ix = {v: i for i, v in enumerate(V)}; F, E = [], []
    out = lambda f, n: f if np.dot(np.cross(A(P[f[1]]) - A(P[f[0]]), A(P[f[2]]) - A(P[f[0]])), n) > 0 else f[::-1]
    P = [tuple(s[i] * (1 if i == ax else .8) for i in range(3)) for s, ax in V]
    for ax in range(3):
        for s in (-1, 1):
            o = [i for i in range(3) if i != ax]; q = []
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): c = [0] * 3; c[ax] = s; c[o[0]] = a; c[o[1]] = b; q.append(ix[tuple(c), ax])
            n = [0] * 3; n[ax] = s; F.append(out(tuple(q), n)); E.append(0)
    for a1, a2 in ((0, 1), (0, 2), (1, 2)):
        a3 = 3 - a1 - a2
        for s1 in (-1, 1):
            for s2 in (-1, 1):
                q = []
                for ax, s3 in ((a1, -1), (a1, 1), (a2, 1), (a2, -1)): c = [0] * 3; c[a1], c[a2], c[a3] = s1, s2, s3; q.append(ix[tuple(c), ax])
                n = [0] * 3; n[a1], n[a2] = s1, s2; F.append(out(tuple(q), n)); E.append(1)
    for s in S: F.append((*out(tuple(ix[s, ax] for ax in range(3)), s), -1)); E.append(1)
    return A([v[0] for v in V], float), A([[i == ax for i in range(3)] for _, ax in V]), A(F), A(E, bool)


_BS, _BA, _BFC, _BE = _bev()


class Kit:
    def __init__(s, seed=1): s.p = []; s.n = 0; s.M = Matrix.Identity(4); s.r = random.Random(seed); s.mats = []; s.dim = 1.0

    @contextmanager
    def at(s, loc=(0, 0, 0), rz=0, sc=1.0, rx=0, ry=0):
        old = s.M; s.M = old @ Matrix.LocRotScale(Vector(loc), Euler([math.radians(a) for a in (rx, ry, rz)]), Vector((sc,) * 3 if isinstance(sc, (int, float)) else sc))
        try: yield s
        finally: s.M = old

    def add(s, V, F, C, mat="wall", smooth=False):
        """F: n x 4 (three corners: the last is -1); C: one colour, one per face, or one per corner of a face"""
        m = A(s.M); V = np.asarray(V, float) @ m[:3, :3].T + m[:3, 3]; F = np.asarray(F, int).reshape(-1, 4); C = np.asarray(C, float)
        if C.ndim == 1: C = np.broadcast_to(C, (len(F), 4, 3))
        elif C.ndim == 2: C = np.broadcast_to(C[:, None], (len(F), 4, 3))
        if mat not in s.mats: s.mats.append(mat)
        s.p.append((V, np.where(F >= 0, F + s.n, -1), C * s.dim, np.full(len(F), s.mats.index(mat)), np.full(len(F), smooth))); s.n += len(V)

    def col(s, c, j=.05):
        return lin(c) * (1 + s.r.uniform(-j, j))

    def box(s, size, loc=(0, 0, 0), col="#ccc", rot=None, bev=.012, mat="wall", hi=.35, grad=.18, j=.04):
        h = A(size, float) / 2; c = s.col(col, j)
        if bev:
            b = min(bev, h.min() * .8); V = _BS * np.where(_BA, h, h - b); F = _BFC; e = _BE; worn = np.minimum(c * 1.7 + .04, 1)
            C = np.where(e[:, None], c * (1 - hi) + worn * hi, c)
        else: V = A([(x, y, z) for x in (-h[0], h[0]) for y in (-h[1], h[1]) for z in (-h[2], h[2])]); F = A(_BF); C = np.tile(c, (6, 1))
        zc = V[F][..., 2]; t = (grad * np.clip(.5 - zc / (2 * h[2]), 0, 1) ** 1.3)[..., None]; C = C[:, None] * (1 - t) + C[:, None] * SH * 2 * t
        if rot is not None: V = V @ A(Euler([math.radians(a) for a in ((0, 0, rot) if isinstance(rot, (int, float)) else rot)]).to_matrix()).T
        s.add(V + A(loc, float), F, C, mat)

    def beam(s, p, q, w, t, col, out=(0, -1, 0), **k):
        """timber from p to q, w wide, t thick towards `out`"""
        p, q = A(p, float), A(q, float); d = q - p; L = np.linalg.norm(d); d = d / L; o = A(out, float); o = o - d * o.dot(d); o /= np.linalg.norm(o); m = Matrix(np.column_stack([d, -o, np.cross(d, -o)]).tolist())
        old = s.M; s.M = old @ (Matrix.Translation(Vector((p + q) / 2)) @ m.to_4x4()); s.box((L, t, w), (0, 0, 0), col, **{"mat": "wood", **k}); s.M = old

    def prism(s, poly, d, loc=(0, 0, 0), col="#ccc", mat="wall", rot=None, side=None, j=.03, grad=.0):
        """outline in x, z with the front at y = -d / 2"""
        n = len(poly); c = s.col(col, j); area2 = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n)); poly = list(poly) if area2 > 0 else list(poly)[::-1]
        V = A([(x, -d / 2, z) for x, z in poly] + [(x, d / 2, z) for x, z in poly]); T = tessellate_polygon([[Vector((x, z, 0)) for x, z in poly]]); F = []; C = []
        for t in T:
            a, b, e = [poly[i] for i in t]; ccw = (b[0] - a[0]) * (e[1] - a[1]) - (b[1] - a[1]) * (e[0] - a[0]) > 0; t = tuple(t) if ccw else tuple(t)[::-1]; F += [(*t, -1), (t[2] + n, t[1] + n, t[0] + n, -1)]; C += [c, c]
        sc = c * 1.12 if side is None else s.col(side, j)
        for i in range(n): k = (i + 1) % n; F.append((i, i + n, k + n, k)); C.append(sc)
        if rot is not None: V = V @ A(Euler([math.radians(a) for a in rot]).to_matrix()).T
        s.add(V + A(loc, float), F, np.clip(A(C), 0, 1), mat)

    def lathe(s, prof, n=12, loc=(0, 0, 0), col="#ccc", mat="wall", smooth=False, a0=0.0, rot=None, j=.03, by=None):
        """by: f(ring index, side index) -> colour"""
        m = len(prof); V = A([(r * math.cos(TAU * (i + a0) / n), r * math.sin(TAU * (i + a0) / n), z) for r, z in prof for i in range(n)]); F = []; C = []; c = s.col(col, j)
        up = prof[-1][1] >= prof[0][1]
        for q in range(m - 1):
            for i in range(n):
                k = (i + 1) % n; f = (q * n + i, q * n + k, (q + 1) * n + k, (q + 1) * n + i); F.append(f if up else f[::-1]); C.append(c if by is None else lin(by(q, i)))
        for q, flip in ((0, True), (m - 1, False)):
            if prof[q][0] > 1e-4:
                ctr = len(V); V = np.vstack([V, [[0, 0, prof[q][1]]]])
                for i in range(n): f = (q * n + i, q * n + (i + 1) % n, ctr); F.append((*(f[::-1] if flip == up else f), -1)); C.append(c if by is None else lin(by(min(q, m - 2), i)))
        if rot is not None: V = V @ A(Euler([math.radians(a) for a in rot]).to_matrix()).T
        s.add(V + A(loc, float), F, A(C), mat, smooth)

    def tube(s, pts, r, col="#ccc", n=6, mat="wood", smooth=True, sub=0, j=.03):
        P = catmull(pts, sub) if sub else A(pts, float); r = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(r)), r) if hasattr(r, "__len__") else np.full(len(P), r); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
        nr = np.cross(T[0], (0, 0, 1) if abs(T[0][2]) < .9 else (0, 1, 0)); V = []
        for p, t, q in zip(P, T, r): nr = nr - t * nr.dot(t); nr /= np.linalg.norm(nr); b = np.cross(t, nr); V += [p + (nr * math.cos(TAU * i / n) + b * math.sin(TAU * i / n)) * q for i in range(n)]
        F = [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(len(P) - 1) for i in range(n)]; e = (len(P) - 1) * n; F += [(0, i + 1, i, -1) for i in range(1, n - 1)] + [(e, e + i, e + i + 1, -1) for i in range(1, n - 1)]
        s.add(V, F, s.col(col, j), mat, smooth)

    def sheet(s, fn, nu, nv, col, mat="wall", smooth=False, wrap=False):
        """fn(u, v) -> point; col: colour or f(centres, normals) -> colours"""
        V = A([fn(u, v) for v in np.linspace(0, 1, nv + 1) for u in np.linspace(0, 1, nu + 1)], float); w = nu + 1; F = A([(q * w + i, q * w + i + 1, (q + 1) * w + i + 1, (q + 1) * w + i) for q in range(nv) for i in range(nu)])
        if callable(col): a, b, c, d = V[F].transpose(1, 0, 2); n = np.cross(c - a, d - b); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; C = col((a + b + c + d) / 4, n)
        else: C = lin(col)
        s.add(V, F, C, mat, smooth)

    def many(s, V, F, R, P, C, mat, smooth=False, worn=None):
        """copies of a small shape: R n x 3 x 3, P n x 3, C n x 3; worn: which faces are lighter"""
        V, F, R, P, C = np.asarray(V, float), np.asarray(F, int), np.asarray(R, float), np.asarray(P, float), np.asarray(C, float); n, m, f = len(P), len(V), len(F)
        if not n: return
        Q = np.einsum("nij,mj->nmi", R, V) + P[:, None]; G = np.where(F >= 0, F[None] + (np.arange(n) * m)[:, None, None], -1); K = np.repeat(C[:, None], f, 1)
        if worn is not None: w = A(worn, float)[None, :, None]; K = K * (1 - w) + np.minimum(K * 1.6 + .03, 1) * w
        s.add(Q.reshape(-1, 3), G.reshape(-1, 4), K.reshape(-1, 3), mat, smooth)

    def done(s, name="kit", keep=True, warp=None, shadow=True):
        V = np.vstack([p[0] for p in s.p]); F = np.vstack([p[1] for p in s.p]); C = np.concatenate([p[2].reshape(-1, 4, 3) for p in s.p]); M = np.concatenate([p[3] for p in s.p]); S = np.concatenate([p[4] for p in s.p]); s.p = []; s.n = 0
        if warp: V = warp(V)
        ok = F >= 0; tot = ok.sum(1); me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); lo = F[ok]; me.loops.add(len(lo)); me.loops.foreach_set("vertex_index", lo.astype(np.int32))
        me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.concatenate([[0], np.cumsum(tot)[:-1]]).astype(np.int32))
        for m in s.mats: me.materials.append(material(**MATS[m]))
        me.polygons.foreach_set("material_index", M.astype(np.int32)); me.polygons.foreach_set("use_smooth", S); me.update(calc_edges=True)
        at = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER"); c = np.ones((len(lo), 4), np.float32); c[:, :3] = np.clip(C[ok], 0, 1); at.data.foreach_set("color", c.ravel()); me.color_attributes.active_color = at; me.color_attributes.render_color_index = 0
        o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.visible_shadow = shadow
        return o if keep else lib_(o)


def part(fn, *a, name="part", seed=1, warp=None, **k):
    """fn(kit, ...) as one hidden object for inst()"""
    q = Kit(seed); fn(q, *a, **k); return q.done(name, False, warp)


# ---------------------------------------------------------------- leaves and flowers
def leaves(k, balls, n, cols, size=.09, mat="leaf", core=.80, long=1.7, drop=0.0, light=(-.5, -.5, .7), thick=.20):
    """foliage: leaves on the outside of balls [(centre, radii)], dark inside; cols from the shade to the light"""
    r = np.random.default_rng(k.r.randrange(1 << 30)); cols = [lin(c) for c in cols]; L = A(light) / np.linalg.norm(light); area = A([np.prod(A(b[1]) * (1,) * 3) ** (2 / 3) for b in balls]); area = area / area.sum(); P, N = [], []
    for i, (c, q) in enumerate(balls):
        q = A((q,) * 3 if isinstance(q, (int, float)) else q, float); m = max(4, int(n * area[i])); d = r.normal(size=(m, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; p = A(c) + d * q * (1 + r.uniform(-thick, thick, (m, 1)))
        out = np.ones(m, bool)
        for t, (c2, q2) in enumerate(balls):
            if t != i: out &= (((p - A(c2)) / (A(q2) * np.ones(3))) ** 2).sum(1) > .72
        P.append(p[out]); N.append(d[out])
        if core: _core(k, c, q * core, cols[0] * .75, mat)
    P, N = np.vstack(P), np.vstack(N); m = len(P); lo, hi = P[:, 2].min(), P[:, 2].max(); t = np.clip(.42 + .42 * (N @ L) + .22 * ((P[:, 2] - lo) / (hi - lo + 1e-6) - .5) + r.normal(0, .13, m), 0, 1) * (len(cols) - 1)
    C = np.stack([np.interp(t, np.arange(len(cols)), [c[i] for c in cols]) for i in range(3)], 1) * r.uniform(.88, 1.12, (m, 1))
    n_ = N + r.normal(0, .45, (m, 3)); n_ /= np.linalg.norm(n_, axis=1)[:, None]; g = r.normal(0, .8, (m, 3)) + (0, 0, -.5 - drop); u = g - n_ * (g * n_).sum(1)[:, None]; u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(n_, u); s = size * r.uniform(.7, 1.3, (m, 1, 1)); RR = np.stack([u, v, n_], 2) * s
    k.many([(-long / 2, 0, 0), (-.05, -.5, .12), (long / 2, 0, -.10), (-.05, .5, .12)], [(0, 1, 2, 3)], RR, P, C, mat)


def _core(k, c, q, col, mat):
    a = np.linspace(-math.pi / 2, math.pi / 2, 6); n = 9; V = [(math.cos(t) * math.cos(TAU * i / n) * q[0] + c[0], math.cos(t) * math.sin(TAU * i / n) * q[1] + c[1], math.sin(t) * q[2] + c[2]) for t in a for i in range(n)]
    k.add(V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(5) for i in range(n)], col, mat)


def blooms(k, P, cols, size=.05, up=(0, -.6, .8)):
    """little flowers with five flat petals"""
    r = np.random.default_rng(k.r.randrange(1 << 30)); P = np.asarray(P, float); m = len(P); n = A(up) + r.normal(0, .4, (m, 3)); n /= np.linalg.norm(n, axis=1)[:, None]; u = np.cross(n, (1, .2, .1)); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(n, u); s = size * r.uniform(.75, 1.25, (m, 1, 1))
    V = [(0, 0, 0)]; F = []
    for i in range(5): a = TAU * i / 5; V += [(.62 * math.cos(a - .5), .62 * math.sin(a - .5), .22), (1.0 * math.cos(a), 1.0 * math.sin(a), .12), (.62 * math.cos(a + .5), .62 * math.sin(a + .5), .22)]; F.append((0, 1 + 3 * i, 2 + 3 * i, 3 + 3 * i))
    k.many(V, F, np.stack([u, v, n], 2) * s, P, A([lin(cols[i]) for i in r.integers(0, len(cols), m)]) * r.uniform(.85, 1.1, (m, 1)), "leaf")


def flowerbox(k, w, loc, cols=("#ff5a6e", "#ff93a8", "#fff0ea"), green=("#1f5a35", "#3f8f45", "#8fc75a"), h=.16, col="#8a5a3a", dens=1.0, hang=.5):
    x, y, z = loc; k.box((w, .20, .15), (x, y, z), col, bev=.015, mat="wood"); n = max(2, int(w / .28)); B = [((x - w / 2 + w * (i + .5) / n, y - .04 + k.r.uniform(-.02, .02), z + .10 + k.r.uniform(-.01, .04)), (w / n * .72, .15, h * k.r.uniform(.75, 1.1))) for i in range(n)]
    B += [((b[0][0] + k.r.uniform(-.05, .05), y - .13, z - .02 - hang * .14), (w / n * .5, .06, .12 + hang * .1)) for b in B if k.r.random() < .75]; leaves(k, B, int(170 * w * dens), green, .062, core=.7); r = k.r
    P = [];
    for _ in range(int(46 * w * dens)): c, q = r.choice(B); a, b = r.uniform(math.pi, TAU), r.uniform(-.3, 1.4); P.append((c[0] + q[0] * math.cos(a) * math.cos(b) * 1.12, c[1] + q[1] * math.sin(a) * math.cos(b) * 1.2, c[2] + q[2] * math.sin(b) * 1.12))
    blooms(k, P, cols, .042)


def oak(k, h=4.0, r=1.5, cols=("#1d4a3a", "#3c7d42", "#86b84a", "#cfdc6a"), n=2600, trunk="#6a4630", size=.13, balls=9, lean=.0, low=.42):
    """tree with a branching trunk and a crown of leaves"""
    q = k.r; z0 = h * low; k.tube([(0, 0, -.1), (.03 * h, 0, z0 * .5), (lean * .5, 0, z0), (lean, .0, h * .62)], [.085 * r + .06, .062 * r + .03, .055 * r + .03, .03], trunk, 7, smooth=False, sub=3)
    B = [((lean, 0, h - r * .85), (r * .72, r * .68, r * .72))]
    for i in range(balls): a = TAU * i / balls * 1.0 + q.uniform(-.2, .2); t = (i % 3) / 2; rr = r * (.62 - .12 * t); s = r * q.uniform(.36, .50); B.append(((lean + rr * math.cos(a), rr * math.sin(a) * .9, h - r * 1.25 + r * .85 * t * 1.0), (s, s, s * .82)))
    for c, s in B[1:1 + balls // 2]: k.tube([(lean * .5, 0, z0 * .95), (c[0] * .5, c[1] * .5, (z0 + c[2]) / 2 + .1), c], [.05 * r, .035 * r, .015], trunk, 5, smooth=False)
    leaves(k, B, n, cols, size)


def fir(k, h=4.0, r=.9, cols=("#12332f", "#1f5545", "#4a8a5c"), tiers=7, n=11):
    """pointed fir of ragged skirts"""
    k.lathe([(.05 * h ** .5, -.1), (.03 * h ** .5, h * .3)], 6, col="#4a3428", mat="wood"); c = [lin(x) for x in cols]
    for i in range(tiers):
        t = i / tiers; R0 = r * (1 - t) ** .85 + .06; z0 = h * (.10 + .80 * t); dz = h * .235 * (1 - .35 * t); V = [(0, 0, z0 + dz)]; a0 = k.r.uniform(0, 1); F = []; C = []; m = n * 2
        for q in range(m): a = TAU * (q + a0) / m; rr = R0 * (1.0 if q % 2 == 0 else .66) * k.r.uniform(.88, 1.1); V.append((rr * math.cos(a), rr * math.sin(a), z0 - (.10 if q % 2 == 0 else .0) * dz))
        for q in range(m): F.append((0, 1 + q, 1 + (q + 1) % m, -1)); lo = c[0] * .8 + c[1] * .2; top = c[1] * (.75 + .35 * k.r.random()) if q % 2 else c[2] * (.6 + .4 * k.r.random()); C.append([top * .8, lo if q % 2 else top, top if q % 2 else lo, top])
        F.append((*range(1, 5),)); C.append([c[0] * .5] * 4); k.add(V, F, A(C), "leaf")


def grass(k, P, cols, h=.30, w=.022, n=7):
    """tufts of flat blades at the points P"""
    r = np.random.default_rng(k.r.randrange(1 << 30)); P = np.repeat(np.asarray(P, float), n, 0); m = len(P); a = r.uniform(0, TAU, m); l = h * r.uniform(.5, 1.1, m); b = r.uniform(.15, .55, m) * l; c, s = np.cos(a), np.sin(a); P = P + np.stack([c, s, 0 * a], 1) * r.uniform(0, .07, m)[:, None]
    R = np.zeros((m, 3, 3)); R[:, 0, 0], R[:, 1, 0], R[:, 0, 1], R[:, 1, 1], R[:, 0, 2], R[:, 1, 2], R[:, 2, 2] = -s, c, c * b, s * b, 0, 0, l
    k.many([(-w, 0, -.05), (w, 0, -.05), (w * .8, .35, .55), (-w * .8, .35, .55), (0, 1, 1)], [(0, 1, 2, 3), (3, 2, 4, -1)], R, P, mix(np.tile(lin(cols[0]), (m, 1)), lin(cols[1]), r.random(m)), "leaf")


# ---------------------------------------------------------------- ground
def paving(k, inside, x0, x1, y0, y1, cols, w=.42, d=.30, arc=.42, span=3.0, gap=.024, h=.03, wear=None, mat="stone", far=1.0, seed=1, flat=1.0):
    """setts in flat arcs, as on old squares. inside(x, y) -> bool array; far: how much bigger they get with the distance"""
    r = np.random.default_rng(seed); P = []; y = y0; j = 0
    while y < y1:
        f = 1 + max(0, y - 4) * .05 * far; dd, ww = d * f, w * f; n = int((x1 - x0) / ww) + 2; cut = x0 - ww * r.random() + np.cumsum(ww * r.uniform(.72, 1.28, n + 1)); P.append(np.stack([cut[:-1], cut[1:], np.full(n, y), np.full(n, y + dd)], 1)); y += dd; j += 1
    Q = np.vstack(P); m = len(Q); g = gap / 2; up = lambda x, yy: yy + arc * (1 - ((x - x0) % span / span * 2 - 1) ** 2); q = lambda: r.uniform(-.012, .012, m)
    a, b, c, e = Q[:, 0] + g, Q[:, 1] - g, Q[:, 2] + g, Q[:, 3] - g; ok = inside((a + b) / 2, up((a + b) / 2, (c + e) / 2)); H = r.uniform(-.010, .006, m) * flat; bv = .012 + .008 * flat; V = []
    for x, yy, z in ((a, c, -h), (b, c, -h), (b, e, -h), (a, e, -h), (a + bv, c + bv, 0), (b - bv, c + bv, 0), (b - bv, e - bv, 0), (a + bv, e - bv, 0)): V.append(np.stack([x + q(), up(x, yy) + q(), H + z + (r.uniform(-.004, .004, m) * flat if z == 0 else 0)], 1))
    V = np.stack(V, 1)[ok]; m = len(V); F = A([(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); G = F[None] + (np.arange(m) * 8)[:, None, None]; ctr = V.mean(1); cs = A([lin(c) for c in cols]); t = np.clip(.5 + .55 * fbm(ctr * (.45, .45, 1), 1, 2, seed) + r.normal(0, .22, m), 0, .999) * (len(cs) - 1); i = t.astype(int)
    C = cs[i] * (1 - (t - i))[:, None] + cs[np.minimum(i + 1, len(cs) - 1)] * (t - i)[:, None]; C *= r.uniform(.9, 1.08, (m, 1))
    if wear: C = wear(ctr, C)
    K = np.repeat(C[:, None], 5, 1); K[:, 1:] = np.minimum(K[:, 1:] * 1.12, 1); k.add(V.reshape(-1, 3), G.reshape(-1, 4), K.reshape(-1, 3), mat)


def water(x0, x1, y0, y1, z, deep, rough=.05, wave=.10, scale=1.0, band=None):
    """flat water with small waves in the shading only; band (y, y, y, colour, strength): a stripe of the sky on it"""
    m = bpy.data.materials.new("water"); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (*rgb(deep), 1); p.inputs["Roughness"].default_value = rough; p.inputs["Coat Weight"].default_value = 1; p.inputs["Coat Roughness"].default_value = .02
    tc, mp, nz, bu = [nt.nodes.new("ShaderNode" + k) for k in ("TexCoord", "Mapping", "TexNoise", "Bump")]; mp.inputs["Scale"].default_value = (.55 * scale, 2.4 * scale, 1); nz.inputs["Scale"].default_value = 1.6; nz.inputs["Detail"].default_value = 3; bu.inputs["Strength"].default_value = wave; bu.inputs["Distance"].default_value = .3
    for a, b in ((tc.outputs["Object"], mp.inputs[0]), (mp.outputs[0], nz.inputs["Vector"]), (nz.outputs[0], bu.inputs["Height"]), (bu.outputs[0], p.inputs["Normal"]), (bu.outputs[0], p.inputs["Coat Normal"])): nt.links.new(a, b)
    if band:
        ya, yb, yc, bc, bs = band; sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0]); m2 = lambda op, a, b: _math(nt, op, a, b); f = m2("MULTIPLY", _range(nt, sp.outputs[1], ya, yb), m2("SUBTRACT", 1.0, _range(nt, sp.outputs[1], yb, yc)))
        p.inputs["Emission Color"].default_value = (*rgb(bc), 1); nt.links.new(m2("MULTIPLY", m2("MULTIPLY", f, _range(nt, nz.outputs[0], .30, .62)), bs), p.inputs["Emission Strength"])
    o = make([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)]); o.data.materials.clear(); o.data.materials.append(m); return o


# ---------------------------------------------------------------- rocks, mountains
def rock(k, prof, n=26, loc=(0, 0, 0), cols=("#6a607e", "#a79fb0"), top=("#3f7a48", "#7fb052"), jag=.16, seed=1, squash=1.0, lift=.55, mat="rock", bands=0.0, sub=3, rot=0.0):
    """cliff of flat planes: prof [(radius, z)] from the foot to the top; grass on what lies flat"""
    r = np.random.default_rng(seed); P = A(prof, float); t = np.linspace(0, len(P) - 1, (len(P) - 1) * sub + 1); R_ = np.interp(t, range(len(P)), P[:, 0]); H = np.interp(t, range(len(P)), P[:, 1]); m = len(t); V = []; rm = R_.max(); lobes = r.uniform(-1, 1, (3, 2))
    for j in range(m):
        for i in range(n):
            a = TAU * (i + .5 * (j % 2)) / n + rot; c, s = math.cos(a), math.sin(a); q = noise.fractal(Vector((c * 1.5 + seed * 3.1, s * 1.5, H[j] / rm * 1.3)), 1, 2, 3); w = 1 + jag * 2.0 * q + jag * .35 * r.uniform(-1, 1); e = .25 * jag * rm * r.uniform(-1, 1) * (0 < j < m - 1); V.append((R_[j] * w * c, R_[j] * w * s * squash, H[j] + e * .5))
    V = A(V); F = []
    for j in range(m - 1):
        for i in range(n):
            a, b, c, d = j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i; F += [(a, b, c, -1), (a, c, d, -1)] if j % 2 == 0 else [(a, b, d, -1), (b, c, d, -1)]
    if R_[-1] > 1e-3: V = np.vstack([V, [[0, 0, H[-1]]]]); F += [((m - 1) * n + i, (m - 1) * n + (i + 1) % n, len(V) - 1, -1) for i in range(n)]
    if R_[0] > 1e-3: V = np.vstack([V, [[0, 0, H[0]]]]); F += [((i + 1) % n, i, len(V) - 1, -1) for i in range(n)]
    F = A(F); a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; nn = np.cross(b - a, c - a); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9; ce = (a + b + c) / 3; f = len(F)
    t = np.clip(.45 + .5 * nn[:, 2] + r.normal(0, .16, f) + (bands * np.sin(ce[:, 2] / rm * 17 + 2 * ce[:, 0] / rm) if bands else 0), 0, 1); C = mix(np.tile(lin(cols[0]), (f, 1)), lin(cols[1]), t) * r.uniform(.9, 1.1, (f, 1))
    if top: g = (nn[:, 2] > lift + r.normal(0, .06, f)); C[g] = mix(np.tile(lin(top[0]), (g.sum(), 1)), lin(top[1]), np.clip(r.random(g.sum()) * .7 + .3 * nn[g, 2], 0, 1))
    k.add(V + A(loc, float), F, C, mat)


def alps(peaks, x0, x1, y0, y1, base, cols, snow=("#fff1ee", "#b9b4e0"), line=.55, haze=None, seed=1, nx=300, ny=44, ribs=7, bite=.42, rough=1.0, flat=None):
    """mountain range of flat planes: peaks [(x, y, height, radius)], ribs run down from every summit; only the side that is seen;
    flat (height, colour, colour): cut off there, with grass on what lies flat"""
    xs, ys = np.linspace(x0, x1, nx + 1), np.linspace(y0, y1, ny + 1); G = np.stack(np.meshgrid(xs, ys), -1).reshape(-1, 2); r = np.random.default_rng(seed); G = G + r.uniform(-.42, .42, G.shape) * ((x1 - x0) / nx, (y1 - y0) / ny); H = np.full(len(G), -1.0); top = max(p[2] for p in peaks)
    q3 = np.column_stack([G, np.zeros(len(G))]); n1 = fbm(q3, 1 / (top * .55), 3, seed); n2 = fbm(q3, 1 / (top * .16), 2, seed + 3)
    for i, (px, py, h, rad) in enumerate(peaks):
        dx, dy = G[:, 0] - px, G[:, 1] - py; d = np.hypot(dx, dy) / rad; a = np.arctan2(dy, dx); w = np.abs(((a * ribs / TAU + .35 * n1 + .9 * d * n1 + i * .37) % 1) - .5) * 2; w2 = np.abs(((a * ribs * 2.7 / TAU + 1.2 * n1 + i * .7) % 1) - .5) * 2
        z = h * (np.clip(1 - d, 0, 1) ** 1.22 - bite * d * np.clip(1 - d, 0, 1) * (w + .45 * w2 * d)); H = np.maximum(H, z)
    H = H + top * .035 * rough * n2 * smooth(0, .2 * top, H) + top * .05 * n1
    if flat: H = np.minimum(H, flat[0] - base + .25 * n1 + .1 * n2)
    V = np.column_stack([G, base + H]); w = nx + 1; F = []
    j, i = np.meshgrid(np.arange(ny), np.arange(nx), indexing="ij"); a, b, c, d = (j * w + i).ravel(), (j * w + i + 1).ravel(), ((j + 1) * w + i + 1).ravel(), ((j + 1) * w + i).ravel(); o = ((i + j) % 2).ravel().astype(bool); N_ = np.full(len(a), -1)
    F = np.concatenate([np.stack([a, b, np.where(o, c, d), N_], 1), np.stack([np.where(o, a, b), c, d, N_], 1)]); p, q, s = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; nn = np.cross(q - p, s - p); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9; ce = (p + q + s) / 3; f = len(F); rel = (ce[:, 2] - base) / top; nz = fbm(ce, 1 / (top * .22), 3, seed + 5)
    C = mix(np.tile(lin(cols[0]), (f, 1)), lin(cols[1]), np.clip(.5 + .9 * nz + r.normal(0, .10, f), 0, 1))
    if snow is not None: g = smooth(line - .05, line + .05, rel + .30 * nz + r.normal(0, .02, f)) * smooth(.30, .52, nn[:, 2] + .15 * nz + .35 * smooth(line, 1, rel)); C = mix(C, mix(np.tile(lin(snow[0]), (f, 1)), lin(snow[1]), np.clip(.3 + nz, 0, .6)), g)
    if flat: g = (nn[:, 2] > .62 + r.normal(0, .06, f)) & (ce[:, 2] > base + .12 * top); C[g] = mix(np.tile(lin(flat[1]), (g.sum(), 1)), lin(flat[2]), r.random(g.sum()) * .8)
    if haze: C = mix(C, lin(haze[0]), haze[1] * smooth(haze[2], 0, rel))
    k = Kit(); k.add(V, F, C, "rock"); return k.done("alps")


def hills(h, color, x0, x1, y0, y1, nx, ny, mat="rock", pw=1.0, jit=.4, seed=1):
    """ground of flat planes; h(x, y); color(centres, normals) -> colours"""
    xs, ys = np.linspace(x0, x1, nx + 1), y0 + (y1 - y0) * np.linspace(0, 1, ny + 1) ** pw; G = np.stack(np.meshgrid(xs, ys), -1); r = np.random.default_rng(seed); J = r.uniform(-jit, jit, G.shape) * .8; J[[0, -1]] = 0; J[:, [0, -1]] = 0; G[..., 0] += J[..., 0] * (x1 - x0) / nx; G[..., 1] += J[..., 1] * np.gradient(ys)[:, None]
    V = A([(x, y, h(x, y)) for x, y in G.reshape(-1, 2)]); w = nx + 1; j, i = np.meshgrid(np.arange(ny), np.arange(nx), indexing="ij"); a, b, c, d = (j * w + i).ravel(), (j * w + i + 1).ravel(), ((j + 1) * w + i + 1).ravel(), ((j + 1) * w + i).ravel(); o = ((i + j) % 2).ravel().astype(bool); N_ = np.full(len(a), -1)
    F = np.concatenate([np.stack([a, b, np.where(o, c, d), N_], 1), np.stack([np.where(o, a, b), c, d, N_], 1)]); p, q, s = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; nn = np.cross(q - p, s - p); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9
    k = Kit(); k.add(V, F, color((p + q + s) / 3, nn), mat); return k.done("hills")


# ---------------------------------------------------------------- sky
def heaven(stops, strength=1.0, glow=None, clouds=None):
    """stops [(height on the stage picture, colour)]; glow (x, z, colour, size, strength): light around the sun, in places on the picture;
    clouds [(z, thickness, light colour, shaded colour, amount, scale, seed)]: painted banks of cloud"""
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); N = lambda t, **k: _node(nt, t, **k); L = nt.links.new
    def m(op, a, b=None, c=None):
        n = N("Math", operation=op)
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L(v, n.inputs[i])
        return n.outputs[0]
    sx = N("SeparateXYZ"); L(N("TexCoord").outputs["Generated"], sx.inputs[0]); y = m("MAXIMUM", sx.outputs[1], .08); u, v = m("MULTIPLY", m("DIVIDE", sx.outputs[0], y), D), m("ADD", m("MULTIPLY", m("DIVIDE", sx.outputs[2], y), D), CZ)
    ra = N("ValToRGB"); e = ra.color_ramp.elements; z0, z1 = stops[0][0], stops[-1][0]; L(m("DIVIDE", m("SUBTRACT", v, z0), z1 - z0), ra.inputs[0]); e[0].position, e[0].color = 0, (*rgb(stops[0][1]), 1); e[1].position, e[1].color = 1, (*rgb(stops[-1][1]), 1)
    for z, c in stops[1:-1]: q = e.new((z - z0) / (z1 - z0)); q.color = (*rgb(c), 1)
    c = ra.outputs[0]
    def over(c, col, f):
        n = N("Mix", data_type="RGBA"); L(f, n.inputs[0]); L(c, n.inputs[6])
        if isinstance(col, str): n.inputs[7].default_value = (*rgb(col), 1)
        else: L(col, n.inputs[7])
        return n.outputs[2]
    if glow:
        gx, gz, gc, gs, ga = glow; d = m("SQRT", m("ADD", m("POWER", m("DIVIDE", m("SUBTRACT", u, gx), gs * 1.5), 2.0), m("POWER", m("DIVIDE", m("SUBTRACT", v, gz), gs), 2.0))); c = over(c, gc, m("MULTIPLY", m("EXPONENT", m("MULTIPLY", d, -1.6)), ga))
    for cz, th, light, dark, much, sc, seed in clouds or []:
        def bank(dv):
            co = N("CombineXYZ"); L(m("MULTIPLY", u, sc), co.inputs[0]); L(m("MULTIPLY", m("ADD", v, dv), sc * 3.4), co.inputs[1]); co.inputs[2].default_value = seed; nz = N("TexNoise"); L(co.outputs[0], nz.inputs["Vector"]); nz.inputs["Scale"].default_value = 1; nz.inputs["Detail"].default_value = 5; nz.inputs["Roughness"].default_value = .52
            return m("SUBTRACT", nz.outputs[0], m("MULTIPLY", m("ABSOLUTE", m("DIVIDE", m("SUBTRACT", v, cz), th)), .30))
        a, b = bank(0), bank(.16); sm = lambda x, lo, hi: _range(nt, x, lo, hi); mask = sm(a, 1 - much - .02, 1 - much + .055); face = over(N("RGB").outputs[0], light, sm(m("SUBTRACT", a, b), -.035, .045)); n = face.node; n.inputs[6].default_value = (*rgb(dark), 1); [nt.links.remove(l) for l in list(n.inputs[6].links)]
        c = over(c, face, mask)
    bg = N("Background"); L(c, bg.inputs[0]); bg.inputs[1].default_value = strength; L(bg.outputs[0], N("OutputWorld").inputs[0])


def _node(nt, t, **k):
    n = nt.nodes.new("ShaderNode" + t)
    for a, b in k.items(): setattr(n, a, b)
    return n


def _math(nt, op, *v):
    n = nt.nodes.new("ShaderNodeMath"); n.operation = op
    for i, a in enumerate(v):
        if isinstance(a, (int, float)): n.inputs[i].default_value = a
        else: nt.links.new(a, n.inputs[i])
    return n.outputs[0]


def _range(nt, x, lo, hi):
    n = nt.nodes.new("ShaderNodeMapRange"); n.interpolation_type = "SMOOTHSTEP"; nt.links.new(x, n.inputs[0]); n.inputs[1].default_value, n.inputs[2].default_value = lo, hi; return n.outputs[0]


# ---------------------------------------------------------------- houses
_T = [(-.5, 0, 0), (.5, 0, 0), (.5, -.82, 0), (.24, -1, 0), (-.24, -1, 0), (-.5, -.82, 0), (-.5, 0, -1), (.5, 0, -1), (.5, -.82, -1), (.24, -1, -1), (-.24, -1, -1), (-.5, -.82, -1)]
_TF = [(0, 5, 2, 1), (5, 4, 3, 2), (2, 3, 9, 8), (3, 4, 10, 9), (4, 5, 11, 10), (1, 2, 8, 7), (5, 0, 6, 11)]


def tiles(k, w, L, col, m, tw=.24, rl=.30, mat="tile", odd=.16):
    """one side of a roof: w along local x, L down the slope along -y, in the frame m (4 x 4); tail tiles with a round end"""
    nr, nc = max(2, round(L / rl)), max(2, round(w / tw)); rl, tw = L / nr, w / nc; r = np.random.default_rng(k.r.randrange(1 << 30)); P, R_, C = [], [], []; c = lin(col)
    for j in range(nr):
        off = .5 * (j % 2); n = nc + (j % 2)
        for i in range(n):
            x = -w / 2 + (i + .5 - off) * tw; a = min(x + tw * .485, w / 2) - max(x - tw * .485, -w / 2)
            if a < .02: continue
            x = (min(x + tw * .485, w / 2) + max(x - tw * .485, -w / 2)) / 2; t = .10 + r.normal(0, .012); ct, st = math.cos(t), math.sin(t); P.append((x, -j * rl, .040 + r.uniform(0, .008))); R_.append(((a, 0, 0), (0, rl * 1.30 * ct, -st * .034), (0, -rl * 1.30 * -st * -1, ct * .034))); q = r.random(); C.append(c * (r.uniform(.60, .75) if q < odd else r.uniform(1.12, 1.35) if q > 1 - odd * .7 else r.uniform(.88, 1.08)))
    old = k.M; k.M = old @ m; k.many(_T, _TF, A(R_), P, np.clip(C, 0, 1), mat, worn=[0, 0, .35, .35, .35, 0, 0]); k.M = old


def roof(k, w, d, h, z, col, ov=.22, eave=.24, wood="#6b4430", rows=.30, tw=.24, mat="tile", board=True, sag=0):
    """pitched roof, ridge along y; w x d is the house below it"""
    a = math.atan2(h, w / 2); L = (w / 2 + eave) / math.cos(a); dd = d + 2 * ov; ez = z - eave * math.tan(a)
    for s in (-1, 1):
        m = Matrix.Translation((0, 0, z + h)) @ Euler((0, 0, math.radians(90 if s > 0 else -90))).to_matrix().to_4x4() @ Euler((a, 0, 0)).to_matrix().to_4x4()
        old = k.M; k.M = old @ m; k.box((dd - .06, L, .07), (0, -L / 2, -.03), wood, mat="wood", bev=0); k.M = old; tiles(k, dd, L + .06, col, m, tw, rows, mat)
        if board:
            for y in (-1, 1): k.beam((s * (w / 2 + eave), y * (d / 2 + ov - .03), ez - .02), (0, y * (d / 2 + ov - .03), z + h - .03), .16, .07, wood)
            for y in np.arange(-d / 2 + .2, d / 2, .55): k.beam((s * (w / 2 - .02), y, z - .06), (s * (w / 2 + eave - .03), y, ez - .02), .08, .07, wood, out=(0, -1, 0), bev=.0)
    n = max(3, int(dd / .3))
    for i in range(n): k.box((.17, dd / n * 1.12, .10), (0, -dd / 2 + dd * (i + .5) / n, z + h + .05), shade(col, .85), rot=(k.r.uniform(-2, 4), 0, 0), bev=.04, mat=mat, j=.12)


def pane(k, w, h, lit, warm=("#ffb347", "#ffe2a0"), day=("#3f7f96", "#a9dbe0"), curtain="#ffe9c8", y=-.012, r=None):
    """glass of a window with light, curtains or the sky in it, around the origin"""
    r = r or k.r; a, b = [lin(c) for c in (warm if lit else day)]; f = r.uniform(.72, 1.08) if lit else r.uniform(.8, 1.1); V = [(-w / 2, y, -h / 2), (w / 2, y, -h / 2), (w / 2, y, h / 2), (-w / 2, y, h / 2)]
    k.add(V, [(0, 1, 2, 3)], A([[a * f, a * f, b * f, b * f]]) if lit else A([[a, a * .8 + b * .2, b * f, a * .3 + b * .7 * f]]), "lit" if lit else "glass")
    if curtain and r.random() < .7:
        e = w * r.uniform(.16, .30); c = lin(curtain) * (.85 if lit else .62)
        for s in (-1, 1): k.add([(s * w / 2, y - .004, h / 2), (s * w * .02, y - .004, h / 2), (s * (w / 2 - e), y - .004, -h * .12), (s * (w / 2 - e * .55), y - .004, -h / 2), (s * w / 2, y - .004, -h / 2)], [(0, 1, 2, 3)[::s], (0, 3, 4, -1) if s > 0 else (4, 3, 0, -1)], A([[c * .95] * 4, [c * .8] * 4]) * (A([.85, .40, .15]) if lit else 1), "soft" if lit else "cloth")


def window_(k, x, z, w=.52, h=.78, lit=True, trim="#f3e7d2", shut=None, box=None, arch=False, cross=(1, 1), sill=True, flowers=("#ff5a6e", "#ff93a8", "#fff0ea"), warm=("#ffb347", "#ffe2a0"), day=("#3f7f96", "#a9dbe0"), far=False, hood=False, open_=1.0):
    """window on a wall whose outside is y = 0, looking to -y"""
    with k.at((x, 0, z)):
        b = 0 if far else .010; t = .075; pane(k, w, h, lit, warm, day)
        for s in (-1, 1): k.box((t, .09, h + 2 * t), (s * (w / 2 + t / 2), -.03, 0), trim, bev=b, mat="wood")
        k.box((w + 2 * t, .09, t), (0, -.03, h / 2 + t / 2), trim, bev=b, mat="wood"); k.box((w + 2 * t, .07, t * .7), (0, -.03, -h / 2 - t * .3), trim, bev=b, mat="wood")
        if arch: k.prism([(w / 2 + t, h / 2 + t)] + [((w / 2 + t) * math.cos(a), h / 2 + t + .20 * w / .52 * math.sin(a)) for a in np.linspace(0, math.pi, 7)][1:-1] + [(-w / 2 - t, h / 2 + t)], .08, (0, -.03, 0), trim)
        if hood: k.box((w + .34, .20, .06), (0, -.09, h / 2 + t + .05), trim, bev=b)
        nx, nz = cross
        for i in range(nx): k.box((.034, .04, h), (-w / 2 + w * (i + 1) / (nx + 1), -.026, 0), trim, bev=0, mat="wood")
        for i in range(nz): k.box((w, .04, .030), (0, -.026, -h / 2 + h * (i + 1) / (nz + 1) + (.08 * h if nz == 1 else 0)), trim, bev=0, mat="wood")
        if sill: k.box((w + .26, .17, .06), (0, -.075, -h / 2 - .09), trim, bev=b)
        if shut:
            sw = w * .52
            for s in (-1, 1):
                with k.at((s * (w / 2 + t + .01), -.03, 0), s * (14 * open_ if not far else 0)):
                    k.box((sw, .045, h + .10), (s * sw / 2, 0, 0), shut, bev=b, mat="paint", j=.06)
                    if not far:
                        for q in range(5): k.box((sw * .70, .03, h * .085), (s * sw / 2, -.024, -h * .36 + q * h * .18), shade(shut, .72), rot=(24, 0, 0), bev=0, mat="paint")
        if box and not far: flowerbox(k, w + .30, (0, -.17, -h / 2 - .02), flowers)
        elif box: k.box((w + .2, .16, .12), (0, -.12, -h / 2 - .02), "#7a5238", bev=0, mat="wood"); leaves(k, [((0, -.13, -h / 2 + .10), (w / 2 + .1, .10, .13))], 40, ("#1f5a35", "#5fa84f"), .09, core=.7); blooms(k, [(k.r.uniform(-w / 2 - .1, w / 2 + .1), -.24, -h / 2 + k.r.uniform(.02, .24)) for _ in range(14)], flowers, .055)


def door_(k, x, w=.80, h=1.35, col="#6d4028", trim="#d9cbb4", lit=True, steps=1, arch=True, warm=("#ffb347", "#ffe2a0"), glass=True):
    with k.at((x, 0, 0)):
        z0 = .13 * steps
        for i in range(steps): k.box((w + .5 + .3 * i, .34 + .30 * i, .13), (0, -.17 - .15 * i, z0 - .065 - .13 * i), trim, bev=.02, mat="stone")
        with k.at((0, 0, z0)):
            for s in (-1, 1): k.box((.13, .12, h), (s * (w / 2 + .065), -.05, h / 2), trim, bev=.015, mat="stone")
            k.box((w, .05, h), (0, -.01, h / 2), col, bev=.0, mat="wood"); n = 4
            for i in range(n): k.box((w / n * .88, .05, h * .94), (-w / 2 + w * (i + .5) / n, -.035, h * .47), col, bev=.012, mat="wood", j=.10)
            for z in (.24, .72): k.box((w * .92, .03, .07), (0, -.068, h * z), "#3a3440", bev=.008, mat="metal")
            k.lathe([(.03, 0), (.045, .02), (.0, .05)], 8, (w * .32, -.075, h * .46), "#ffcf6b", "gold", rot=(90, 0, 0))
            if arch:
                n = 9; R0, R1 = w / 2, w / 2 + .15
                if glass: k.add([(0, -.03, h)] + [(R0 * math.cos(a), -.03, h + R0 * .62 * math.sin(a)) for a in np.linspace(0, math.pi, 9)], [(0, i + 1, i + 2, -1) for i in range(8)], lin(warm[1] if lit else "#4f8fa6"), "lit" if lit else "glass"); [k.beam((0, -.045, h), (R0 * math.cos(a), -.045, h + R0 * .62 * math.sin(a)), .03, .03, trim, bev=0) for a in (.8, math.pi / 2, math.pi - .8)]
                for i in range(n):
                    a0, a1 = math.pi * i / n + .02, math.pi * (i + 1) / n - .02; P = [(R0 * math.cos(a0), R0 * .62 * math.sin(a0)), (R1 * math.cos(a0), R1 * .70 * math.sin(a0)), (R1 * math.cos(a1), R1 * .70 * math.sin(a1)), (R0 * math.cos(a1), R0 * .62 * math.sin(a1))]; k.prism([(x_, z_ + h) for x_, z_ in P], .15 if i != n // 2 else .20, (0, -.06, 0), trim, "stone", j=.10)
            else: k.box((w + .40, .16, .14), (0, -.06, h + .07), trim, bev=.02, mat="stone")


def awning(k, w, z, out=.95, drop=.42, cols=("#e2574c", "#fff3df"), n=None, y=0.0, scallop=.16):
    """striped cloth on a frame, in front of a wall at y = 0"""
    n = n or max(5, int(w / .24)) | 1
    for i in range(n):
        x0, x1 = -w / 2 + w * i / n, -w / 2 + w * (i + 1) / n; c = lin(cols[i % 2]); P = lambda x, t: (x, y - out * t, z - drop * t + .05 * math.sin(math.pi * t) * -1); m = 5; V = [P(x, t) for t in np.linspace(0, 1, m) for x in (x0, x1)]; F = [(2 * q, 2 * q + 2, 2 * q + 3, 2 * q + 1) for q in range(m - 1)]; k.add(V, F, A([c * (1.0 - .04 * q) for q in range(m - 1)]), "cloth", True)
        e = z - drop; q = 5; arc = [(x0 + (x1 - x0) * (1 - math.cos(math.pi * s / q)) / 2, y - out - .002, e - scallop * (.55 + .45 * math.sin(math.pi * s / q))) for s in range(q + 1)]; V = [(x0, y - out, e), *arc, (x1, y - out, e)]; k.add(V, [(0, s, s + 1, -1) for s in range(1, q + 1)] + [(0, q + 1, q + 2, -1)], c * .92, "cloth")
    for s in (-1, 1): k.tube([(s * w / 2, y, z - drop - .02), (s * w / 2, y - out + .02, z - drop - .01)], .018, "#3a3440", 5, "metal"); k.tube([(s * w / 2, y, z), (s * w / 2, y - out + .02, z - drop)], .018, "#3a3440", 5, "metal")


def bracket(k, z, L=.75, y=0.0, col="#2c2a38"):
    """wrought iron arm that sticks out of a wall to -y; a sign hangs at (0, y - L * .62, z - .1)"""
    k.tube([(0, y, z), (0, y - L, z)], .022, col, 6, "metal"); k.tube([(0, y, z - .34), (0, y - .10, z - .12), (0, y - .34, z - .06), (0, y - L * .75, z)], .016, col, 5, "metal", sub=4); k.tube([(0, y - L, z), (0, y - L - .07, z + .05), (0, y - L - .02, z + .11), (0, y - L + .04, z + .06)], .014, col, 5, "metal", sub=3)
    k.lathe([(0, 0), (.035, .03), (0, .10)], 6, (0, y - L * .5, z + .01), "#ffcf6b", "gold")


def lantern(k, loc, s=1.0, col="#2c2a38", lit=True, glass="#ffd383"):
    with k.at(loc, 0, s): k.lathe([(.045, 0), (.06, .02)], 6, col=col, mat="metal"); k.lathe([(.055, .02), (.095, .24)], 6, col=glass, mat="glow" if lit else "soft"); k.lathe([(.125, .235), (.10, .27), (.035, .35), (.02, .40)], 6, col=col, mat="metal"); [k.beam((.056 * math.cos(a), .056 * math.sin(a), .02), (.098 * math.cos(a), .098 * math.sin(a), .24), .012, .012, col, bev=0, mat="metal", out=(math.cos(a), math.sin(a), 0)) for a in np.arange(6) * TAU / 6]


def chimney(k, x, y, z, h=.9, col="#a85a44", w=.34):
    k.box((w, w, h), (x, y, z + h / 2), col, bev=.02); r = k.r
    for q in range(int(h / .11)):
        for s in range(3):
            if r.random() < .5: k.box((w / 3 * .9, .03, .08), (x - w / 3 + s * w / 3 + (.05 if q % 2 else 0) * .8, y - w / 2 - .004, z + .07 + q * .11), col, bev=.006, j=.22)
    k.box((w + .12, w + .12, .09), (x, y, z + h), shade(col, .75), bev=.02); [k.lathe([(.075, 0), (.06, .20), (.08, .22)], 8, (x + s * .08, y, z + h + .04), "#c0704f", "tile") for s in (-1, 1)]


def patch(k, x, z, w=.8, h=.6, col="#b5654a", y=0.0):
    """plaster that has come off: some rows of bricks"""
    r = k.r; n = max(2, int(h / .10))
    for q in range(n):
        ww = w * (1 - abs(q / (n - 1) - .45) * 1.1) * r.uniform(.8, 1.1); m = max(1, int(ww / .21))
        for i in range(m): k.box((.195, .03, .08), (x - m * .105 + i * .21 + (.10 if q % 2 else 0), y - .008, z + (q - n / 2) * .10), col, bev=.010, j=.20)


def casa(k, w=2.8, d=3.0, floors=3, wall="#f0c89a", roof_="#a5472f", trim="#f3e7d2", shut="#2f7d6b", front="gable", timber=None, base="door", fh=1.5, lit=.6, box=.6, jet=0.0, n=None, rh=None, seed=1, wood="#6b4430", aw=None, dormer=0, chim=True, far=False, side=True, quoins=False, warm=("#ffb347", "#ffe2a0"), day=("#3f7f96", "#a9dbe0"), flowers=("#ff5a6e", "#ff93a8", "#fff0ea"), bricks=0, hood=False, doorcol="#6d4028", arch=False, balcony=None, steps=1, airy=False):
    """old town house on z = 0, its front at y = -d / 2 looking to -y"""
    k.r = r = random.Random(seed); k.roof_z = H = fh * floors; f0 = -d / 2; on = lambda: r.random() < lit; b = 0 if far else .03
    for f in range(floors):                                                # the storeys, each a little further out
        e = jet * f; k.box((w + e, d + e, fh + .01), (0, 0, fh * (f + .5)), wall, bev=b, grad=.34 if f == 0 else .10, j=.015, hi=.2)
        if f and (jet or not timber): k.box((w + e + .10, d + e + .10, .09), (0, 0, fh * f), trim if not timber else timber, bev=0 if far else .02, mat="wood")
    e = jet * (floors - 1); W1, D1 = w + e, d + e; rh = rh or W1 * .52
    if not far: k.box((w + .10, d + .10, .36), (0, 0, .18), "#9c94a4" if not timber else "#a79c92", bev=.03, mat="stone", grad=.35)
    if quoins and not far:
        for s in (-1, 1):
            for q in range(int(H / .27)): k.box((.30 if q % 2 else .20, .34, .235), (s * (w / 2 - (.14 if q % 2 else .09)), f0 + .15, .5 + q * .27), trim, bev=.018, mat="stone", j=.06) if .5 + q * .27 < H - .1 else 0
    # roof and gables
    if front == "gable": k.prism([(-W1 / 2, 0), (W1 / 2, 0), (0, rh)], D1 - .02, (0, 0, H), wall, j=.0); roof(k, W1, D1, rh, H, roof_, wood=wood, rows=.30 if not far else .5, tw=.25 if not far else .42)
    else:
        rh = rh if rh < D1 * .75 else D1 * .55
        with k.at((0, 0, 0), 90): k.prism([(-D1 / 2, 0), (D1 / 2, 0), (0, rh)], W1 - .02, (0, 0, H), wall, j=.0); roof(k, D1, W1, rh, H, roof_, ov=.12, wood=wood, rows=.30 if not far else .5, tw=.25 if not far else .42)
    n = n or max(2, int(w / 1.0)); xs = [(-w / 2 + w * (i + .5) / n) * .94 for i in range(n)]; ww = min(.56, w / n * .46); kw = dict(trim=trim, shut=shut, far=far, warm=warm, day=day, flowers=flowers, arch=arch)
    for f in range(1, floors):                                             # windows above
        with k.at((0, f0 - jet * f / 2, 0)):
            for i, x in enumerate(xs):
                if balcony and f == balcony and i == n // 2: continue
                window_(k, x, fh * f + fh * .53, ww, fh * .54, on(), box=r.random() < box, hood=hood and f == 1, **kw)
            if timber: _frame(k, w + jet * f, fh * f, fh, xs, ww, timber, r, far, airy)
            if balcony == f: _balcony(k, xs[n // 2], fh * f, w / n * 1.5, on(), trim, wood, flowers, warm, day)
    with k.at((0, f0 - e / 2, 0)):
        if front == "gable":
            window_(k, 0, H + rh * .34, ww * .85, fh * .40, on(), **{**kw, "shut": None if far else shut}, box=r.random() < box * .6)
            if timber:
                k.box((W1, .09, .12), (0, -.03, H + .06), timber, mat="wood", bev=b * .4)
                for s in (-1, 1): k.beam((s * W1 * .40, -.03, H + .1), (s * W1 * .24, -.03, H + rh * .46), .10, .07, timber, bev=b * .4); k.beam((s * W1 * .22, -.03, H + .1), (s * W1 * .22, -.03, H + rh * .50), .10, .07, timber, bev=b * .4)
                k.beam((-W1 * .17, -.03, H + rh * .64), (W1 * .17, -.03, H + rh * .64), .10, .07, timber, bev=b * .4); k.beam((0, -.03, H + rh * .64), (0, -.03, H + rh * .94), .10, .07, timber, bev=b * .4)
    if front != "gable":
        for i in range(dormer):                                            # little houses on the roof
            x = (i - (dormer - 1) / 2) * W1 / dormer * .8
            with k.at((x, -D1 / 2 + .28, H + .02)): k.box((.80, 1.2, .75), (0, .55, .42), wall, bev=b); window_(k, 0, .46, .40, .46, on(), **{**kw, "shut": None}); k.prism([(-.40, 0), (.40, 0), (0, .36)], 1.18, (0, .55, .79), wall); k.M = k.M @ Matrix.Translation((0, .55, 0)); roof(k, .80, 1.2, .36, .79, roof_, ov=.12, eave=.12, wood=wood, rows=.26, tw=.22)
        k.tube([(-W1 / 2 - .1, -D1 / 2 - .30, H - .16), (W1 / 2 + .1, -D1 / 2 - .30, H - .16)], .05, "#7d6a5c", 6, "metal")
    if chim: chimney(k, W1 * r.choice((-.22, .24)), D1 * r.uniform(-.05, .25), H + rh * .45, rh * .55 + .35)
    # ground floor
    with k.at((0, f0, 0)):
        if base == "shop":
            sw = w * .56; sx = -w * .16 * (1 if r.random() < .5 or n < 3 else -1); dx = w * .32 * (1 if sx < 0 else -1); shopwindow(k, sx, sw, fh, on() or lit > 0, trim, doorcol, warm, day, r); door_(k, dx, min(.66, w * .24), fh * .72, doorcol, trim, lit > 0, steps, arch=False)
            if aw:
                with k.at((sx, -.02, 0)): awning(k, sw + .25, fh * .98, cols=aw)
        elif base == "arch":
            aw_ = w * .50; h = fh * .52; k.box((aw_, .04, h), (0, -.0, h / 2), "#2b2438", bev=0); nn = 11
            k.add([(0, -.022, h)] + [(aw_ / 2 * math.cos(a), -.022, h + aw_ * .36 * math.sin(a)) for a in np.linspace(0, math.pi, 13)], [(0, i + 1, i + 2, -1) for i in range(12)], lin("#ffb95e" if lit else "#33455a"), "lit" if lit else "glass")
            for s in (-1, 1): k.box((.20, .16, h), (s * (aw_ / 2 + .10), -.05, h / 2), trim, bev=.02, mat="stone"); k.box((aw_ / 2 * .94, .06, h * .96), (s * aw_ * .245, -.03, h * .48), doorcol, bev=.02, mat="wood"); [k.box((aw_ / 2 * .84, .03, .06), (s * aw_ * .245, -.07, h * q), "#3a3440", bev=0, mat="metal") for q in (.2, .75)]
            for i in range(nn): a0, a1 = math.pi * i / nn + .015, math.pi * (i + 1) / nn - .015; R0, R1 = aw_ / 2, aw_ / 2 + .20; k.prism([(R0 * math.cos(a0), h + R0 * .72 * math.sin(a0)), (R1 * math.cos(a0), h + R1 * .78 * math.sin(a0)), (R1 * math.cos(a1), h + R1 * .78 * math.sin(a1)), (R0 * math.cos(a1), h + R0 * .72 * math.sin(a1))], .18, (0, -.06, 0), trim, "stone", j=.10)
        else:
            i0 = r.randrange(n) if base == "door" else -1
            for i, x in enumerate(xs):
                if i == i0: door_(k, x, min(.74, w / n * .66), fh * .66, doorcol, trim, lit > 0, steps, arch=not far)
                else: window_(k, x, fh * .56, ww, fh * .52, on(), box=r.random() < box, **kw)
        if bricks and not far: [patch(k, r.choice((-1, 1)) * w * r.uniform(.30, .40), r.uniform(.6, H - .5), r.uniform(.4, .7), r.uniform(.3, .6)) for _ in range(bricks)]
    if side and not far:                                                   # some windows on both sides
        for s in (-1, 1):
            for f in range(floors):
                with k.at((s * (w + jet * f) / 2, 0, 0), 90 * s):
                    for x in (-d * .24, d * .24): window_(k, x, fh * f + fh * .55, ww, fh * .52, on(), box=False, **{**kw, "shut": None})
                    if timber and f: _frame(k, d + jet * f, fh * f, fh, (-d * .24, d * .24), ww, timber, r, far, airy)


def _frame(k, w, z, h, xs, ww, col, r, far, open_=False):
    """half-timbering of one storey; open_: fewer beams, more wall"""
    b = 0 if far else .010; t = .095 if open_ else .12; y = -.025; k.box((w, .08, t), (0, y, z + t / 2 + .04), col, mat="wood", bev=b); k.box((w, .08, t), (0, y, z + h - t / 2), col, mat="wood", bev=b); xs = sorted(xs); e = [-w / 2 + t / 2, w / 2 - t / 2]
    if open_:
        for x in e + [(a + c) / 2 for a, c in zip(xs[:-1], xs[1:])]: k.box((t, .075, h - .2), (x, y, z + h / 2), col, mat="wood", bev=b, j=.10)
        k.box((w - .1, .06, .075), (0, y, z + h * .17), col, mat="wood", bev=b)
        for s, x in ((-1, e[0]), (1, e[1])): k.beam((x, y, z + h * .52), (x - s * min(.42, w * .14), y, z + h * .19), .075, .055, col, bev=b)
        return
    P = sorted(e + [x + s * (ww / 2 + .13) for x in xs for s in (-1, 1)] if len(xs) < 4 else e + [(a + c) / 2 for a, c in zip(xs[:-1], xs[1:])])
    for i, x in enumerate(P): k.box((t, .075, h - .2), (x, y, z + h / 2), col, mat="wood", bev=b, j=.10)
    for i, (a, c) in enumerate(zip(P[:-1], P[1:])):
        m = (a + c) / 2
        if any(abs(m - x) < ww / 2 for x in xs):
            if c - a > .4: k.box((c - a, .06, .09), (m, y, z + h * .20), col, mat="wood", bev=b)
        elif c - a > .16: q = i % 2; k.beam((a + .05, y, z + (.16 if q else h - .12)), (c - .05, y, z + (h - .12 if q else .16)), .09, .06, col, bev=b)


def _balcony(k, x, z, w, lit, trim, wood, flowers, warm, day):
    with k.at((x, 0, z)):
        window_(k, 0, .66, w * .42, 1.10, lit, trim=trim, sill=False, cross=(1, 2), warm=warm, day=day); k.box((w, .62, .09), (0, -.31, .02), wood, mat="wood"); [k.beam((s * w * .36, -.50, -.02), (s * w * .36, -.02, -.42), .09, .09, wood) for s in (-1, 1)]
        for i in range(int(w / .14) + 1): k.lathe([(.022, 0), (.034, .16), (.018, .30), (.026, .46)], 6, (-w / 2 + .03 + (w - .06) * i / int(w / .14), -.58, .06), wood, "wood")
        k.box((w + .08, .10, .07), (0, -.58, .55), wood, mat="wood"); [k.box((.08, .60, .07), (s * w / 2, -.30, .55), wood, mat="wood") for s in (-1, 1)]; [k.box((.05, .05, .5), (s * w / 2, y, .30), wood, mat="wood", bev=0) for s in (-1, 1) for y in (-.40, -.2)]
        flowerbox(k, w * .92, (0, -.70, .50), flowers, dens=1.1, hang=1.0)


def shopwindow(k, x, w, fh, lit, trim, col, warm, day, r):
    """workshop window with a panel below, small panes and things on the shelf"""
    h = fh * .56; z = fh * .52
    with k.at((x, 0, 0)):
        k.box((w + .22, .14, fh * .22), (0, -.05, fh * .12), col, mat="wood", bev=.02); [k.box((w / 3 * .82, .05, fh * .13), (-w / 3 + w / 3 * i, -.12, fh * .12), shade(col, 1.3), mat="wood", bev=.02) for i in range(3)]
        with k.at((0, 0, z)): pane(k, w, h, lit, warm, day, curtain=None)
        for i in range(max(3, int(w / .20))):                              # wares: jars, boxes, loaves
            q = -w / 2 + .12 + (w - .24) * i / max(2, int(w / .20) - 1); c = r.choice(["#7a3f2a", "#c56a3a", "#3f6f78", "#8a5a7a", "#e0a850", "#4f7a4a"]); hh = r.uniform(.10, .24)
            if r.random() < .5: k.lathe([(.055, 0), (.065, hh * .5), (.03, hh * .8), (.04, hh)], 7, (q, -.035, z - h / 2 + .02), c, "wood")
            else: k.box((.12, .04, hh), (q, -.035, z - h / 2 + hh / 2 + .02), c, bev=.01)
        k.box((w, .05, .035), (0, -.03, z + h * .06), trim, bev=0, mat="wood")
        for s in (-1, 1): k.box((.11, .16, h + .16), (s * (w / 2 + .055), -.05, z), col, mat="wood", bev=.015)
        for i in range(1, 4): k.box((.035, .06, h), (-w / 2 + w * i / 4, -.045, z), col, mat="wood", bev=0)
        k.box((w + .30, .20, .07), (0, -.08, z - h / 2 - .03), trim, mat="wood", bev=.015); k.box((w + .30, .20, .20), (0, -.07, z + h / 2 + .12), col, mat="wood", bev=.02); k.box((w + .38, .26, .05), (0, -.09, z + h / 2 + .24), trim, mat="wood", bev=.012)


# ---------------------------------------------------------------- street furniture
def barrel(k, loc, s=1.0, col="#9a6238"):
    with k.at(loc, 0, s): k.lathe([(.24, 0), (.30, .18), (.32, .36), (.30, .54), (.24, .72)], 14, col=col, mat="wood", by=lambda q, i: lin(col) * (.82 + .3 * ((i * 7) % 5) / 5)); [k.lathe([(r + .012, z - .03), (r + .016, z + .03)], 14, col="#4a4654", mat="metal") for r, z in ((.268, .09), (.315, .26), (.315, .46), (.268, .63))]


def tub(k, loc, s=1.0, cols=("#ff5a6e", "#ffc7d0", "#fff0ea"), green=("#1f5a35", "#3f8f45", "#8fc75a"), pot="#b5644a", h=.34):
    with k.at(loc, 0, s):
        k.lathe([(.24, 0), (.32, .34), (.36, .36), (.36, .44), (.30, .44), (.28, .38)], 14, col=pot, mat="tile"); B = [((.17 * math.cos(a), .17 * math.sin(a), .50 + .05 * (i % 2)), (.20, .20, h * .62)) for i, a in enumerate(np.arange(5) * TAU / 5)] + [((0, 0, .58), (.22, .22, h * .8))]; leaves(k, B, 420, green, .075); r = k.r
        blooms(k, [(c[0] + q[0] * 1.05 * math.cos(a) * math.cos(b), c[1] + q[1] * 1.05 * math.sin(a) * math.cos(b), c[2] + q[2] * 1.05 * math.sin(b)) for c, q in (r.choice(B) for _ in range(90)) for a, b in [(r.uniform(0, TAU), r.uniform(.1, 1.4))]], cols, .055, up=(0, -.3, 1))


def crate_(k, loc, rz=0, s=1.0, col="#c08a52", w=.8, d=.6, h=.5):
    with k.at(loc, rz, s): [k.box((w, .035, h / 3 * .84), (0, y * d / 2, h * (i + .5) / 3), col, bev=.008, mat="wood", j=.12) for y in (-1, 1) for i in range(3)]; [k.box((.035, d, h / 3 * .84), (x * w / 2, 0, h * (i + .5) / 3), col, bev=.008, mat="wood", j=.12) for x in (-1, 1) for i in range(3)]; [k.box((.07, .07, h), (x * (w / 2 - .04), y * (d / 2 - .04), h / 2), shade(col, .75), bev=.008, mat="wood") for x in (-1, 1) for y in (-1, 1)]; k.box((w, d, .03), (0, 0, .03), shade(col, .6), bev=0, mat="wood")


def bench(k, loc, rz=0, s=1.0, col="#a86a3c", iron="#2c2a38"):
    with k.at(loc, rz, s):
        for i in range(3): k.box((1.6, .12, .05), (0, -.16 + i * .15, .46), col, mat="wood", j=.1)
        for i in range(2): k.box((1.6, .045, .12), (0, .27 + i * .04, .66 + i * .18), col, mat="wood", rot=(-12, 0, 0), j=.1)
        for x in (-.66, .66): k.tube([(x, -.22, 0), (x, -.18, .24), (x, -.20, .43), (x, .20, .43), (x, .34, .95)], .026, iron, 6, "metal", sub=3); k.tube([(x, .24, 0), (x, .16, .24), (x, .22, .45)], .026, iron, 6, "metal", sub=3)


def garland(k, a, b, sag, n, kind, cols, size=1.0, cord="#22233a"):
    """a cord between two points with lamps or little flags on it"""
    a, b = A(a, float), A(b, float); P = lambda t: a * (1 - t) + b * t - A((0, 0, 4 * sag * t * (1 - t))); k.tube([P(t) for t in np.linspace(0, 1, 16)], .011, cord, 5, "cloth"); d = (b - a)[:2] / np.linalg.norm((b - a)[:2])
    for i in range(n):
        p = P((i + .5) / n); c = cols[i % len(cols)]
        if kind != "flags": k.lathe([(.022, 0), (.024, -.05)], 6, p, "#22233a", "metal"); k.lathe([(.0, -.16 * size), (.036 * size, -.135 * size), (.046 * size, -.10 * size), (.022, -.05)], 7, p, c, "glow" if kind == "lamps" else "bulb", True)
        else:
            w = .15 * size; h = .34 * size; q = k.r.uniform(-.10, .10); e = lambda u, v: p + A((d[0] * u, d[1] * u, v)) + A((-d[1], d[0], 0)) * q * (-v / h); k.add([e(-w, 0), e(w, 0), e(0, -h)], [(0, 1, 2, -1)], lin(c), "cloth")
