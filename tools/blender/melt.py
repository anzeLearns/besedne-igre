"""Helpers of the two thieves on top of carved.py: facet shades that flow into each other,
patterns with exact borders, letters that stay crisp."""
import carved
from carved import *

_chunk = carved.chunk


def corner(me):
    ix = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", ix); at = me.color_attributes["Col"]
    C = np.empty(len(me.loops) * 4, np.float32); at.data.foreach_get("color", C); return ix, at, C.reshape(-1, 4)


def chunk(V, F, col, *a, melt=.07, faces=None, lum=None, tone=None, **k):
    """like carved.chunk. A colour function (it used to shade single facets) becomes a soft gradient, melt = reach of the
    blend as a part of the size, 0 keeps hard borders. faces: one colour per face of F (use levels=0), lum: a light or
    dark amount per point of V, mixed in with tone(colours, amounts)."""
    if faces is not None:
        it = iter([rgb(c) if isinstance(c, str) else c for c in faces]); base = list(faces)
        o = _chunk(V, F, lambda c, n: next(it), *a, **{**k, "levels": 0})
        if lum is not None:
            ix, at, C = corner(o.data); b = np.repeat(A([rgb(c) if isinstance(c, str) else c for c in base], float), [len(p.vertices) for p in o.data.polygons], 0)
            C[:, :3] *= tone(b, A(lum, float)[ix]) / np.maximum(b, 1e-4); at.data.foreach_set("color", np.clip(C, 0, 1).ravel())
        return o
    if not callable(col) or not melt: return _chunk(V, F, col, *a, **k)
    got = []
    def keep(c, n): got.append(A(col(c, n), float)); return got[-1]
    o = _chunk(V, F, keep, *a, **k); me = o.data; ix, at, C = corner(me); co = coords(o); n = len(co)
    b = np.repeat(A(got), [len(p.vertices) for p in me.polygons], 0); s = np.zeros((n, 3)); m = np.zeros(n)
    np.add.at(s, ix, b); np.add.at(m, ix, 1); s /= np.maximum(m, 1)[:, None]
    E = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get("vertices", E); E = E.reshape(-1, 2)
    L = np.linalg.norm(co[E[:, 0]] - co[E[:, 1]], axis=1) + 1e-6; w = 1 / np.maximum(L, L.mean() * .3)
    W = np.zeros(n); np.add.at(W, E[:, 0], w); np.add.at(W, E[:, 1], w)
    for _ in range(int(np.clip((melt * max(np.ptp(co, axis=0)) / L.mean()) ** 2, 2, 60))):
        q = np.zeros((n, 3)); np.add.at(q, E[:, 0], s[E[:, 1]] * w[:, None]); np.add.at(q, E[:, 1], s[E[:, 0]] * w[:, None]); s = s * .4 + q / np.maximum(W, 1e-9)[:, None] * .6
    C[:, :3] *= s[ix] / np.maximum(b, 1e-4); at.data.foreach_set("color", np.clip(C, 0, 1).ravel())
    return o


def flat(fn):
    """carved helpers that build with the default smoothness, without it: letters, rope"""
    def f(*a, **k):
        old = carved.LEVEL; carved.LEVEL = 0
        try: return fn(*a, **k)
        finally: carved.LEVEL = old
    return f


carved.letter = letter = flat(carved.letter)                 # tile() uses it too
rope = flat(carved.rope)


def tile(ch, size=.2, thick=.05, col="#fff6dc"):
    """letter tile facing -Y, centred; no points in the middle of the face, where the letter would leave a dark smudge"""
    h = size / 2; n = len(ALL); o = [(x * h * .86 + a * size * .05, z * h + b * size * .05) for x, z, K in ((1, -1, ((-1, 0), (-.3, .3), (0, 1))), (1, 1, ((0, -1), (-.3, -.3), (-1, 0))), (-1, 1, ((1, 0), (.3, -.3), (0, -1))), (-1, -1, ((0, 1), (.3, .3), (1, 0)))) for a, b in K]
    chunk(*loft([[(x * k, y * thick, z * k) for x, z in o] for y, k in ((-.5, .94), (-.36, 1), (.36, 1), (.5, .94))]), col, "matte", size * .07, .5, .22, levels=0)
    xf(letter(ch, size * .92, .012), (0, -thick / 2 - .003, 0))
    return ALL[n:]


carved.tile = tile


def cord(pts, r, closed=False, col="#d9b06c", step=.036, lay=.115):
    """twisted rope of three round strands; the grooves between them are darker"""
    P = catmull(list(pts) + ([pts[0]] if closed else []), 24)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); m = max(3, int(L[-1] / step)); s = np.linspace(0, L[-1], m)
    P = np.column_stack([np.interp(s, L, P[:, i]) for i in range(3)])
    if closed: P = P[:-1]
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0) if closed else np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    nr = np.cross(T[0], (0, 0, 1) if abs(T[0][2]) < .9 else (0, 1, 0)); nr /= np.linalg.norm(nr); R = []; turn = TAU / 3 * round(L[-1] / lay); N = 12
    prof = [.5 * math.cos(q) + math.sqrt(.63 ** 2 - (.5 * math.sin(q)) ** 2) for q in np.radians((-60, -30, 0, 30))]
    for i, p in enumerate(P):
        nr = nr - T[i] * np.dot(nr, T[i]); nr /= np.linalg.norm(nr); B = np.cross(T[i], nr); ph = turn * i / (len(P) if closed else len(P) - 1)
        R.append([p + (nr * math.cos(a + ph) + B * math.sin(a + ph)) * r * prof[k % 4] for k, a in enumerate(TAU * j / N for j in range(N))])
    V, F = loft(R, closed=closed); o = make(V, F, smooth_shade=True); c = np.tile(A(rgb(col)), (len(V), 1)); z = coords(o)[:, 2]
    c *= np.array([(.50, .47, .50), (.98, .98, .98), (1.10, 1.10, 1.08), (.98, .98, .98)])[np.arange(len(V)) % 4]
    t = (.12 * (1 - (z - z.min()) / (np.ptp(z) + 1e-6)) ** 1.3)[:, None]
    return soft(o, lambda _: np.minimum(c * (1 - t) + c * SHADE * 2 * t, 1))


def spline(P, n):
    """rows of numbers through all points of P, n steps per piece"""
    P = A(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for t in np.arange(n) / n: o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return A(o + [P[-1]])
