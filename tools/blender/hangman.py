"""Gallows and cowboy.  python hangman.py out.glb [preview.png]
Every node has its origin at the joint it turns around.  Pupils and lids are
modelled on a unit ball: the game puts them into a frame with the size EYE of
the eyeball, so that they glide over the egg shape without sinking in."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import carved
from carved import *


# ------------------------------------------------------------------ surfaces of this model
def carve(*a, soft=(22, 60), keep=.82, **k):
    """chunk whose flowing surface keeps more of the carved edges: folds under soft[0] melt, over soft[1] stay"""
    flow = carved.flow; carved.flow = lambda o, levels: flow(o, levels, soft, keep)
    try: return chunk(*a, **k)
    finally: carved.flow = flow


def hew(V, F, col, m="matte", bev=.014, hi=.32, grad=.42, ang=38, seg=2, **_):
    """flat planes with a narrow, lighter, rounded edge: wood and iron, few triangles and no facets"""
    o = make(V, F, smooth_shade=False); me = o.data; me.materials.clear(); me.materials.append(mat(m)); me.materials.append(mat(m))
    modify(o, "BEVEL", width=bev, segments=seg, limit_method="ANGLE", angle_limit=math.radians(ang), material=1)
    me = o.data; me.shade_smooth(); modify(o, "WEIGHTED_NORMAL", weight=100, keep_sharp=True); me = o.data
    for a in list(me.color_attributes): me.color_attributes.remove(a)
    co = coords(o); lo, top = co[:, 2].min(), co[:, 2].max(); at = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER"); C = np.ones((len(me.loops), 4), np.float32)
    for p in me.polygons:
        b = A(col(A(p.center), A(p.normal)) if callable(col) else rgb(col)); w = p.material_index == 1
        for l in p.loop_indices:
            t = grad * (1 - (co[me.loops[l].vertex_index][2] - lo) / (top - lo + 1e-6)) ** 1.3; c = b * (1 - t) + b * SHADE * 2.0 * t
            C[l, :3] = c + (np.minimum(b * 1.9 + .05, 1) - c) * hi if w else c
    me.polygons.foreach_set("material_index", [0] * len(me.polygons)); me.materials.pop(index=1)
    at.data.foreach_set("color", np.clip(C, 0, 1).ravel()); me.color_attributes.active_color = at; ALL.append(o)
    return o


def hewn(fn, *a, **k):
    """a part from carved.py (timber, bolt) made with hew; its painted strokes stay flat"""
    old = carved.chunk; carved.chunk = lambda V, F, col, m="matte", bev=.014, *q: hew(V, F, col, m, bev, *q) if bev else old(V, F, col, m, bev, *q, levels=0)
    try: return fn(*a, **k)
    finally: carved.chunk = old


beam_ = lambda *a, **k: hewn(timber, *a, **k)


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


def stud(p, n, r, h, col, m, hi=.4):
    """small round head standing on a surface"""
    p, n = A(p), A(n); up = (0, 0, 1) if abs(n[2]) < .7 else (0, 1, 0)
    return chunk(*limb([p - n * .015, p + n * h * .45, p + n * h * .85, p + n * h], [r, r, r * .88, r * .62], 12, up=up), col, m, 0, hi, .2, levels=0)


# ------------------------------------------------------------------ small work on a finished surface
def near(o):
    """f(point[, direction]) -> (place, normal) on an object: the nearest one, or what a ray in that direction meets first"""
    t = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get())
    def f(p, d=None):
        if d is None: return t.find_nearest(Vector(p))[:2]
        d = Vector(d(p) if callable(d) else d).normalized(); a, n = t.ray_cast(Vector(p) - d * 3, d)[:2]
        return (a, n) if a is not None else t.find_nearest(Vector(p))[:2]
    return f


inward = lambda p: (-p[0], -p[1], 0)


def walk(P, step, closed=False):
    """points at equal distances on the smooth line through P"""
    P = catmull(list(P) + ([P[0]] if closed else []), 10); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); m = max(2, int(round(L[-1] / step)) + 1)
    return [Vector([np.interp(x, L, P[:, i]) for i in range(3)]) for x in np.linspace(0, L[-1], m)], L[-1]


def trace(o, P, w, col, dash=None, d=None, off=.007, step=.03, closed=False, taper=False):
    """a painted line on a surface: a seam, or with dash = (length, gap) a row of stitches"""
    f = near(o) if not callable(o) else o; w /= 2
    if dash: step = sum(dash)
    Q, _ = walk(P, step, closed); H = [f(q, d) for q in Q]; V, F = [], []; m = len(Q)
    def add(a, n, t, k, up=0):
        s = t.cross(n).normalized() * k; V.extend([tuple(a + n * (off + up) + s), tuple(a + n * (off + up) - s)])
    for i in range(m):
        a, n = H[i]
        if a is None: continue
        b, e = H[max(i - 1, 0)][0], H[min(i + 1, m - 1)][0]
        if b is None or e is None or (e - b).length < 1e-6: continue
        t = (e - b).normalized()
        if dash:
            if closed and i == m - 1: continue
            for q in (-.5, .5): c, nn = f(a + t * dash[0] * q); add(c, nn, t, w, .003)
            F.append((len(V) - 4, len(V) - 3, len(V) - 1, len(V) - 2))
        else:
            add(a, n, t, w * (max(.1, math.sin(math.pi * i / (m - 1)) ** .6) if taper else 1))
            if len(V) > 2: F.append((len(V) - 4, len(V) - 3, len(V) - 1, len(V) - 2))
    if not F: return None
    return chunk(V, F, col, "matte", 0, 0, 0, levels=0)


def bead(o, P, r, col, m="matte", d=None, sink=.35, step=.05, closed=False, n=6, flat=.8, hi=.45):
    """a raised edge or strap lying on a surface; r: thickness, or one per share of the way. Without an object: around the z axis"""
    f = near(o) if o else lambda q, _: (Vector(q), Vector((q[0], q[1], .001)).normalized()); Q, _ = walk(P, step, closed); C, N = [], []
    for q in Q[:-1] if closed else Q:
        a, k = f(q, d)
        if a is not None: C.append(A(a)); N.append(A(k))
    m_, R = len(C), []; rad = (lambda u: r) if not callable(r) else r
    for i, (c, k) in enumerate(zip(C, N)):
        t = C[(i + 1) % m_ if closed else min(i + 1, m_ - 1)] - C[i - 1 if closed or i else 0]; t /= np.linalg.norm(t); k = k - t * np.dot(k, t); k /= np.linalg.norm(k); s = np.cross(t, k); q = rad(i / max(1, m_ - 1))
        R.append([tuple(c + (s * math.cos(a) + k * (math.sin(a) * flat + 1 - 2 * sink)) * q) for a in (TAU * (j + .5) / n for j in range(n))])
    return chunk(*loft(R, closed=closed), col, m, .01, hi, .15, 40, levels=1)


def sheet(o, f, d, nu, nv, th, col, m="matte", hi=.4, off=0.0, levels=1, **k):
    """a patch of cloth lying on a surface: f(u, v) gives points, seen in direction d (None: nearest place)"""
    g = near(o); V, W = [], []
    for j in range(nv + 1):
        for i in range(nu + 1):
            a, n = g(f(i / nu, j / nv), d); V.append(tuple(a + n * (off + th))); W.append(tuple(a + n * (off - .012)))
    c = nu + 1; T = [(j * c + i, j * c + i + 1, (j + 1) * c + i + 1, (j + 1) * c + i) for j in range(nv) for i in range(nu)]; K = len(V)
    rim = [i for i in range(nu)] + [j * c + nu for j in range(nv)] + [nv * c + i for i in range(nu, 0, -1)] + [j * c for j in range(nv, 0, -1)]
    F = T + [tuple(K + i for i in t[::-1]) for t in T] + [(b, a, a + K, b + K) for a, b in zip(rim, rim[1:] + rim[:1])]
    return chunk(V + W, F, col, m, .01, hi, k.get("grad", .2), levels=levels)


def bump(o, fn):
    """pushes the points of a finished part along their normals: fn(coordinates) -> distances"""
    me = o.data; co = coords(o); n = np.empty(len(co) * 3, np.float32); me.vertex_normals.foreach_get("vector", n); set_coords(o, co + n.reshape(-1, 3) * fn(co)[:, None])
    return o


def tint(o, fn):
    """soft painted shades: fn(coordinates) -> factors (n, 3) for the colours"""
    me = o.data; ix = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", ix); at = me.color_attributes["Col"].data; C = np.empty(len(ix) * 4, np.float32)
    at.foreach_get("color", C); C = C.reshape(-1, 4); C[:, :3] = np.clip(C[:, :3] * fn(coords(o))[ix], 0, 1); at.foreach_set("color", C.ravel())
    return o


def blob(co, p, r):
    """1 at p, falling to 0 around it; r: reach per axis"""
    return np.exp(-(((co - A(p)) / A(r)) ** 2).sum(1))


def lock(P, W, D, col, out, ridges=2, m="matte", hi=.4, levels=1):
    """a lock of hair along P: W half widths, D thicknesses, out: direction away from the head (one, or one per point)"""
    R = []; n = len(P); P = [A(p, float) for p in P]; u = np.linspace(-1, 1, ridges * 2 + 1)
    for i, p in enumerate(P):
        t = P[min(i + 1, n - 1)] - P[max(i - 1, 0)]; t /= np.linalg.norm(t); o = A(out[i] if isinstance(out[0], (tuple, list)) else out, float); o = o - t * np.dot(o, t); o /= np.linalg.norm(o); s = np.cross(t, o)
        R.append([tuple(p + s * x * W[i] + o * D[i] * (math.sqrt(max(0, 1 - x * x * .8)) * (1 if j % 2 else .62))) for j, x in enumerate(u)] + [tuple(p + s * x * W[i] * .8 - o * D[i] * .5) for x in (1, -1)])
    return chunk(*loft(R), col, m, .01, hi, .3, levels=levels)

# ------------------------------------------------------------------ gallows
PT, PX0, PX1, D = .62, -1.80, 1.19, 1.24                    # deck height, left, right, depth
CX, CZ = .17, 1.12                                          # where the cowboy hangs
SEAMS = [PX0, -1.31, -.82, -.33, CX, .67, PX1]              # planks; the 4th and 5th are the trapdoor
POX, BZ = -1.34, 4.28                                       # post and beam
HOOK, END = 4.08, 3.82                                      # rope leaves the beam, rope reaches the noose
NECK, HZ, RR, HAT = 1.13, 1.65, .905, 2.165                 # neck joint, middle of the head, scarf, hat
LOOP = (0, .005, 1.012), (.252, .250), .024, .042           # noose around his neck: centre, radii, rise from the middle to the back, thickness of the rope
KNOT = (0, .300, 1.062), (0, .530, 1.275)                   # lower and upper end of its knot, behind the hair; the rope to the beam starts at the upper one


def plank(i, length, y=0.0, jit=0.0, **k):
    a, b = SEAMS[i], SEAMS[i + 1]
    beam_(length, b - a - .030, .13, ((a + b) / 2, y, PT - .065), (0, 0, 90 + jit), strokes=1, **k)


def base():
    nail = lambda q: [(s * q, 0) for s in (-1, 1)]
    for i, (dl, j) in enumerate(((.08, .8), (-.04, -.9), (.03, .5), (0, 0), (0, 0), (.05, -.7))):
        if i in (3, 4):                                     # strips in front of and behind the trapdoor
            for s in (-1, 1): plank(i, .20, s * (D / 2 - .10), nails=[(0, 0)], st=3)
        else:
            plank(i, D + dl, 0, j, nails=nail(.47), cut=(random.uniform(-.09, .09), .05))
    for y in (-.47, .47): beam_(PX1 - PX0 - .02, .13, .19, ((PX0 + PX1) / 2, y, PT - .225), col=W2, strokes=2)
    for x, s in ((PX0 + .20, -1), (PX1 - .20, 1)):
        for y in (-.50, .50): beam_(PT - .10, .22, .22, (x + s * .03, y - (.05 if y < 0 else -.05), (PT - .13) / 2 + .015), (0, 90 + s * 7, 0), taper=-.10, strokes=1, st=3)
        hewn(bolt, x, -.665, PT - .22)
    for y in (-.30, .30):
        P = [(PX1 + .02, 0), (PX1 + .74, 0), (PX1 + .72, .13), (PX1 + .40, .16), (PX1 + .37, .35), (PX1 + .02, .37)]
        hew(*slab(P, .10, y), W2, "wood", .018, .42, .3)
    for s in (0, 1): beam_(.92 - .02 * s, .40, .09, (PX1 + .22 + .36 * s, 0, .405 - .215 * s), (0, 0, 90 + (1.5, -2)[s]), nails=((-.3, 0), (.3, 0)), st=3)


def pole():
    beam_(BZ - PT + .42, .34, .34, (POX, .03, (BZ + PT) / 2 + .12), (0, 90, 0), taper=-.10, jit=.016, strokes=3, st=7, cut=(.12, 0))
    for sx in (-1, 1): beam_(.62, .17, .17, (POX + sx * .24, .02, PT + .20), (0, sx * 58, 0), col=W2, strokes=1, st=3)
    hewn(bolt, POX, -.17, BZ - .03, .068); hewn(bolt, POX + .02, -.18, BZ - .92, .060)


def beam():
    beam_(2.95, .32, .30, (POX + 1.05, .02, BZ - .02), (0, -1.2, 0), taper=-.10, jit=.014, strokes=3, cut=(-.18, .30), st=6)
    hewn(bolt, POX + .86, -.15, BZ - .02, .060)


def support():
    beam_(1.22, .19, .21, (POX + .50, .02, BZ - .56), (0, -47, 0), col=W2, strokes=1)


def tufts():
    for x, y, s in ((-1.62, -.88, 1), (1.02, -.90, .8), (-1.86, .1, .9), (-.2, -.98, .55), (2.10, -.34, .8)):
        for _ in range(11):
            a, r, h = random.uniform(0, TAU), random.uniform(0, .11) * s, random.uniform(.13, .27) * s; c, q = math.cos(a), math.sin(a); bx, by = x + r * c, y + r * q
            chunk(*limb(catmull([(bx, by, -.02), (bx + .03 * c, by + .03 * q, h * .6), (bx + .11 * c * s, by + .11 * q * s, h)], 2), [.022, .021, .017, .010, .002], 4), mix(rgb("#4c9a35"), rgb("#a6d450"), random.random()), "matte", 0, 0, .5, levels=0)


def wraps():                                                 # three turns around the beam
    for i in range(3):
        x = CX - .075 + .092 * i
        cord([(x + a, .02 + y, BZ + .03 + z) for a, y, z in ((0, 0, -.205), (0, -.20, -.185), (0, -.21, .18), (0, 0, .20), (0, .20, .18), (0, .20, -.185))], .044, True, step=.055)


def rope_open():                                             # noose waiting: origin = end of the rope
    cord([(0, 0, .05), (.004, .004, -.12), (0, 0, -.30)], .044)
    for i in range(4): cord([(.070 * math.cos(a), .070 * math.sin(a), -.30 - .078 * i + .010 * math.sin(a)) for a in np.linspace(0, TAU, 9)[:-1]], .043, True, step=.05)
    cord([(.27 * math.sin(a) * (1 - .28 * math.cos(a)), .012 * math.sin(3 * a), -.92 + .35 * math.cos(a)) for a in np.linspace(0, TAU, 21)[:-1]], .044, True, step=.045)


def rope_neck():                                             # origin = neck joint; only the loop and its knot
    (cx, cy, cz), (rx, ry), up, r = LOOP; a, b = Vector(KNOT[0]), Vector(KNOT[1]); d = (b - a).normalized(); x = Vector((1, 0, 0)); y = d.cross(x); at = lambda s, t: a + d * t + x * s
    P = [(cx + rx * math.cos(t), cy + ry * math.sin(t), cz + up * math.sin(t)) for t in np.radians(np.linspace(90 + 52, 90 + 308, 15))]
    cord([tuple(p) for p in (at(-.022, .10), at(-.028, .02), *P, at(.028, .02), at(.022, .10))], r)
    n, l = 4.5, (b - a).length                              # turns of the knot, wound around both strands
    cord([tuple(a + d * (.045 + (l - .085) * i / (n * 8)) + (x * math.cos(TAU * i / 8 + 1.2) + y * math.sin(TAU * i / 8 + 1.2)) * .062) for i in range(int(n * 8) + 1)], .038, step=.042)
    cord([tuple(b - d * .11), tuple(b - d * .05), tuple(b)], r)
    cord([tuple(p) for p in (at(-.02, .06) - y * .03, at(-.055, .015) - y * .055, at(-.085, -.055) - y * .06)], .036)   # its short end
    for o in ALL[-4:]: xf(o, (0, 0, -NECK))


# ------------------------------------------------------------------- cowboy (feet at 0, faces -Y)
SK, SKD, HR, SHIRT, DENIM = "#f2ab7c", "#d07c52", "#46200e", "#3f86b8", "#324c80"
HS = [(-.545, .22, .33, .22, .09), (-.45, .43, .455, .30, .15), (-.16, .515, .46, .36, .16), (.16, .47, .42, .37, .15), (.46, .41, .37, .34, .13)]
face = lambda z: -float(np.interp(z - HZ, [h[0] for h in HS], [h[2] for h in HS]))
half = lambda z: float(np.interp(z - HZ, [h[0] for h in HS], [h[1] for h in HS]))
SIDES = ((1, "L"), (-1, "R"))
EYES = {}
for s_, n_ in SIDES:                                         # one eye a bit bigger: worried, a little silly
    b_ = 1.10 if s_ > 0 else .97; z_ = HZ + .175 + (.012 if s_ > 0 else 0)
    EYES[n_] = (s_, Vector((s_ * .185, face(z_) + .035, z_)), (.158 * b_, .115, .190 * b_))


def head():
    stub = lambda c: smooth(-.13, -.24, c[:, 2] - HZ - .10 * np.abs(c[:, 0]) ** 1.5) * smooth(.24, .02, c[:, 1])     # shaved cheeks
    o = chunk(*loft([cham(w, f, b, HZ + z, c) for z, w, f, b, c in HS]), SK, "skin", .022, .26, .20, 36, levels=3)
    def shape(c):
        x = np.abs(c[:, 0]); q = np.column_stack([x, c[:, 1], c[:, 2]]); f = c[:, 1] < 0
        return f * (.030 * blob(q, (.36, -.42, HZ - .06), (.12, .2, .09)) - .022 * blob(q, (.40, -.36, HZ - .22), (.08, .2, .10))         # cheekbones, hollow cheeks
                    + .042 * blob(q, (0, -.40, HZ - .53), (.105, .2, .055)) - .016 * blob(q, (0, -.40, HZ - .54), (.018, .2, .05))         # chin with its dimple
                    + .020 * blob(q, (.20, -.42, HZ + .41), (.17, .2, .05)) - .020 * blob(q, (0, -.42, HZ + .33), (.05, .2, .09))) \
            + .020 * blob(q, (.42, -.12, HZ - .38), (.12, .22, .06)) - .018 * blob(q, (.46, -.26, HZ + .26), (.07, .10, .12))              # jaw, temples
    bump(o, shape)
    tint(o, lambda c: 1 - stub(c)[:, None] * A((.20, .27, .22)) - .10 * (blob(np.abs(c) * A((1, 1, 1)), (.33, .42, HZ - .07), (.11, .2, .07)))[:, None] * A((0, 1, 1)))
    z = HZ - .02; f = -face(z)                               # big wedge nose
    n = chunk(*loft([cham(.055, f + .035, .0, z + .17, .022), cham(.080, f + .125, .0, z + .055, .03), cham(.095, f + .165, .0, z + .0, .035), cham(.165, f + .235, .0, z - .085, .06), cham(.150, f + .225, .0, z - .125, .055), cham(.115, f + .15, .0, z - .160, .045)]), "#ee9e70", "skin", .016, .36, .10, 20, levels=3)
    bump(n, lambda c: -.008 * blob(np.column_stack([np.abs(c[:, 0]), c[:, 1], c[:, 2]]), (.110, -f - .17, z - .040), (.05, .08, .035)) + .012 * blob(np.column_stack([np.abs(c[:, 0]), c[:, 1], c[:, 2]]), (.135, -f - .13, z - .10), (.05, .06, .04)))
    tint(n, lambda c: 1 - .13 * smooth(z - .02, z - .13, c[:, 2])[:, None] * A((.2, 1, 1)))
    for s in (-1, 1): chunk(*limb([(s * .070, -f - .150, z - .130), (s * .080, -f - .165, z - .167)], [.040, .030], 10, .75), "#8a3f2c", "matte", 0, 0, 0, levels=0)
    for s in (-1, 1):                                        # ears: a bowl inside a rolled rim
        k = len(ALL); E = [(.0, -.115), (.055, -.125), (.095, -.07), (.120, .02), (.125, .09), (.085, .145), (.015, .150), (-.03, .10), (-.03, -.05)]
        chunk(*loft([[(s * x * q + s * .012 * (1 - q), y, z * q) for x, z in E] for y, q in ((.045, .80), (.0, 1), (-.020, .96))]), SK, "skin", .012, .3, .2)
        chunk(*limb([(s * x, -.030, z) for x, z in ((.0, .02), (-.005, .085), (.030, .122), (.078, .115), (.103, .065), (.098, -.01), (.072, -.065), (.045, -.095))], [.014, .019, .023, .024, .023, .021, .018, .012], 6), SK, "skin", .01, .35, .1, levels=1)
        chunk([(s * x, -.0235, z) for x, z in ((.0, -.03), (.035, -.055), (.072, -.02), (.080, .055), (.045, .095), (.005, .07))], [tuple(range(6))], "#a9593c", "skin", 0, 0, 0, levels=0)
        chunk(*limb([(s * .058, -.024, .075), (s * .050, -.032, .035), (s * .058, -.024, -.015)], [.008, .015, .006], 5), SKD, "skin", 0, 0, 0, levels=1)
        for o in ALL[k:]: xf(o, (s * (half(HZ + .02) - .012), .040, HZ + .02), (0, 0, s * 58), (1.35, 1.1, 1.12))
    hair()


def hair():                                                  # carved locks around the back of the head, cut above the neck
    chunk(*loft([cham(w, f, b, HZ + z, c) for z, w, f, b, c in ((-.27, .37, -.20, .36, .15), (-.18, .455, -.14, .410, .15), (.12, .480, -.06, .430, .16), (.34, .466, .06, .424, .18), (.475, .450, .22, .405, .20))]), "#46200e", "matte", .02, .2, .3, 25)
    k = len(ALL); ring = band      # the top of his hair fills every hat: no gap under the brim, and no band needed
    chunk(*loft([ring(.36, -.16), ring(.432, -.09), ring(.440, -.04), ring(.424, .02), ring(.400, .07), ring(.33, .125), ring(.18, .165), ring(.05, .175)]), "#34170b", "matte", .008, .3, .2, 30); wear(k, (-10, -4, 1))
    r = random.Random(3)
    def at(a, z, e=.0):                                      # a: angle from the middle of the back
        w, b = (float(np.interp(z, (-.36, -.20, .15, .46), v)) for v in ((.350, .470, .500, .465), (.355, .418, .440, .425))); q = (abs(math.sin(a) / (w + e)) ** 3.2 + abs(math.cos(a) / (b + e)) ** 3.2) ** (-1 / 3.2)
        k = smooth(.12, .36, z); q = q * (1 - k) + k * min(q, 1 / math.hypot(math.sin(a) / .472, math.cos(a) / .436))      # round at the top, like the hats
        return (math.sin(a) * q, math.cos(a) * q, HZ + z)
    T = np.linspace(0, 1.86, 60); W_ = np.concatenate([[0], np.cumsum([math.dist(at(a, 0), at(b, 0)) for a, b in zip(T, T[1:])])])      # equal steps around the corner of the head
    for lo_, hi_, e, w, n, first in ((-.335, .10, .004, .074, 4, 0), (-.215, .405, .018, .080, 7, .5)):      # a short lower and a long upper row
        for i in [k + first for k in range(n)]:
            for sg in (-1, 1) if i else (1,):
                l = i * .134; a = float(np.interp(l, W_, T)) * sg; j = r.uniform(-.022, .022); lo = lo_ + j + .34 * smooth(.48, .60, l) + .06 * smooth(.30, .5, l); m = sg * r.uniform(.03, .10) * (1 if r.random() < .75 else -1)
                top = hi_ + (.050 - .135 * max(0, math.cos(a))) * (lo_ > -.3)
                Z = [top, top * .6 + lo * .4, top * .25 + lo * .75, lo + .055, lo]; o = at(a, 0); D = (o[0], o[1], .06)
                lock([at(a + m * k, z, e * q) for k, z, q in zip((0, .15, .5, .8, 1.5), Z, (.2, 1, 1, .9, .5))], [w * .95, w * 1.04, w * 1.02, w * .72, .006], [.012, .027, .032, .026, .004], mix(rgb("#4a220f"), rgb("#5a2b14"), r.random()), D, 2)
    for s in (-1, 1):                                        # sideburns, three strands each
        for i, (y0, y1, z0, z1, w) in enumerate(((-.240, -.255, .44, -.10, .050), (-.165, -.170, .45, -.045, .052), (-.085, -.085, .455, .055, .054), (.0, .0, .455, .20, .052))):
            x = lambda z: s * (half(HZ + min(z, .36)) + .010); lock([(x(z), y0 + (y1 - y0) * u, HZ + z) for u in (0, .35, .75, 1) for z in (z0 + (z1 - z0) * u,)], [w * .9, w, w * .85, .008], [.022, .034, .032, .006], HR if i % 2 else "#54270f", (s, -.15, 0), 1)


def eyeball(n):
    s, c, r = EYES[n]
    f = lambda u, v: tuple(c + Vector((math.sin(v * math.pi) * math.cos(u * TAU) * r[0], math.sin(v * math.pi) * math.sin(u * TAU) * r[1], math.cos(v * math.pi) * r[2])))
    soft(grid(f, 30, 18), lambda P: mix(np.tile(A(rgb("#fffaf0")), (len(P), 1)), rgb("#b9b3d6"), .75 * smooth(.25, .85, (P[:, 2] - c.z) / r[2])), "eye")


def on_ball(rad, pts):                                       # (right, up) degrees from straight ahead -> unit ball
    o = []
    for a, b in pts:
        t, p = math.radians(math.hypot(a, b)), math.atan2(b, a); o.append((math.sin(t) * math.cos(p) * rad, -math.cos(t) * rad, math.sin(t) * math.sin(p) * rad))
    return o


def pupil(n):
    ring = lambda deg, m=28: [(deg * math.cos(TAU * i / m), deg * math.sin(TAU * i / m)) for i in range(m)]
    def disc(a, b, rad, col, m=28):
        R = [on_ball(rad, ring(d)) for d in np.linspace(a, b, 4)] if a else [on_ball(rad, ring(d)) for d in (b * .35, b * .7, b)]
        V = [p for r in R for p in r]; F = [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(len(R) - 1) for i in range(m)]
        if not a: F.append(tuple(range(m))[::-1])
        soft(make(V, F), col, "eye")
    disc(0, 16.5, 1.016, "#140805")
    disc(16.3, 25.2, 1.013, lambda P: mix(np.tile(A(rgb("#5a2c10")), (len(P), 1)), rgb("#cc7a30"), smooth(.25, -.40, P[:, 2])))
    disc(25, 28, 1.012, "#1c0c06")
    for x, z, a, k in ((-13, 14.5, .20, 7.0), (11.5, -12.5, .20, 3.2)):   # square lights
        P = [(x + k * (math.cos(a) * u - math.sin(a) * v), z + k * (math.sin(a) * u + math.cos(a) * v)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        chunk(on_ball(1.022 + .002 * k, P), [(0, 1, 2, 3)], "#ffffff", "glow", 0, 0, 0)


def lid(n):                                                  # half shell, edge at eye level
    m, R = 32, []
    for e, g in ((0, 1.0), (0, 1.17), (10, 1.165), (22, 1.16), (36, 1.15), (50, 1.14), (64, 1.125), (78, 1.12)):
        R.append([(math.cos(TAU * i / m) * math.cos(math.radians(e)) * g, math.sin(TAU * i / m) * math.cos(math.radians(e)) * g, math.sin(math.radians(e)) * g) for i in range(m)])
    chunk(*loft(R), "#dc8c5e", "skin", 0, 0, 0, levels=0)


def squeezed(n):                                             # lost: > <
    s, c, r = EYES[n]; q = (r[0] * 1.04, r[1] * 1.10, r[2] * .86); m = 24
    R = [[tuple(c + Vector((math.cos(TAU * i / m) * math.cos(e) * q[0], math.sin(TAU * i / m) * math.cos(e) * q[1], math.sin(e) * q[2]))) for i in range(m)] for e in np.radians((-78, -58, -38, -19, 0, 19, 38, 58, 78))]
    chunk(*loft(R), "#e6986a", "skin", 0, 0, .25, levels=0)
    def at(x, z, k=1.02): return c + Vector((x * q[0], -q[1] * math.sqrt(max(.02, 1 - x * x - z * z)) * k, z * q[2]))
    line = lambda P, w: chunk(*limb([at(-s * x, z) for x, z in P], w, 6, .8), "#2e0f08", "matte", 0, 0, 0, levels=1)
    line([(-.86, .52), (-.35, .27), (.20, .06), (.52, -.03)], [.012, .024, .028, .022]); line([(-.86, -.56), (-.35, -.33), (.20, -.13), (.52, -.03)], [.012, .024, .028, .022])
    for a, b in (((.62, .30), (.88, .42)), ((.70, -.02), (.98, -.03)), ((.62, -.34), (.86, -.48))): line([a, b], [.011, .005])


def brow(n):                                                 # bushy: two rows of hair that sweep outwards
    s, c, r = EYES[n]; R = []; N = ((-1.0, -.0), (-.80, .62), (-.45, .84), (-.22, .74), (.08, 1.0), (.36, .84), (.62, .82), (.86, .52), (1.0, .0))
    for x, z, h, d in ((.045, .275, .046, .10), (.105, .290, .060, .118), (.17, .285, .062, .12), (.235, .255, .057, .115), (.30, .205, .048, .10), (.365, .140, .034, .08), (.425, .065, .012, .05)):
        q = HZ + .175 + z; y = face(min(q, HZ + .44)) + (.05 if x > .35 else .025 if x > .31 else 0); R.append([(s * x, y + .03 - (d + .03) * e, q + h * k) for k, e in N])
    chunk(*loft(R), HR, "matte", .010, .45, .25, 25, levels=1)


MZ = HZ - .205


HAIRS = ((1, -.30), (.84, .50), (.60, .83), (.44, .74), (.20, 1.0), (.02, .90), (-.16, .97), (-.42, .80), (-.55, .82), (-.80, .52), (-1, -.30))      # grooves between the strands


def half_moustache(s, B, col, m="matte", bev=.010, y0=-.455, bend=.24, skew=(0, 0, .03, .055, .06, 0, 0, 0, 0), hi=.42, sub=2):
    """B: (x, z, half height, depth) from the middle outwards; strands run along it"""
    R = []; B = catmull([(*b, k) for b, k in zip(B, skew)], sub)
    for x, z, h, d, k in B:
        y = y0 + bend * max(0, x - .30) ** 1.2; q = MZ + z
        R.append([(s * (x - k * u), y - d * e, q + h * u) for u, e in HAIRS])
    return chunk(*loft(R), col, m, bev, hi, .25, 22, levels=1)


def moustache():
    for s in (-1, 1):
        j = .035 if s > 0 else 0
        half_moustache(s, [(.0, .035, .075, .15), (.13, .015, .112, .20), (.30, -.075, .115, .18), (.45, -.075, .080, .13), (.585, .035 + j, .050, .08), (.640, .185 + j, .006, .03)], "#542510")


ZM = HZ - .375


def facing(o):
    """an open sheet shows its painted side to the front"""
    if sum(p.normal.y * p.area for p in o.data.polygons) > 0: o.data.flip_normals()
    return o


def teeth(lay, top, bot, x0, x1, n, off=(.004, .016), up=1, col="#fff4df", line="#dcbf98"):
    """one closed row that follows the lip: a curved sheet with thin, light lines between n teeth. Every tooth is an open
    sheet of its own that lies a hair over the next one: too small for the game's ink, which would draw black gaps.
    lay(x, z, off): point in front of the face; up = -1 for a lower row"""
    T, H_ = (-.008, .05, .13, .5, .87, .95, 1.008), (0, .3, .62, .88, 1, 1.0); c0, c1 = A(rgb(col)[:3]), A(rgb(line)[:3]); m = len(T)
    for k in range(n):
        V, C = [], []
        for j, v in enumerate(H_):
            for t in T:
                e = min(1, abs(2 * t - 1)); u = min(1, max(0, (k + t) / n)); x = x0 + (x1 - x0) * u; arch = 1 - .75 * abs(2 * u - 1) ** 2.6; g = max(0, (e - .88) / .12)
                V.append(lay(x, top(x) + (bot(x) - top(x) - up * .003) * v + up * .0045 * e ** 5 * (v > .8), (off[0] + (off[1] - off[0]) * arch * (.75 + .25 * math.sin(math.pi * min(1, v * 1.05)))) if j < 5 else 0))
                C.append(c0 * (1 - .10 * abs(2 * u - 1) ** 2) * (.93 + .07 * min(1, v * 2.5)) * (1 - .75 * g) + c1 * .75 * g)
        facing(soft(make(V, [(j * m + i, (j + 1) * m + i, (j + 1) * m + i + 1, j * m + i + 1) for j in range(len(H_) - 1) for i in range(m - 1)]), lambda _: A(C), "eye"))


def flat_lay(z0, y): return lambda x, z, off: (x, y - off + .28 * x * x, z0 + z)


def mouth():                                                 # crooked clenched grin
    chunk(*slab([(-.19, .045), (.20, .070), (.235, .0), (.17, -.075), (-.14, -.070), (-.215, -.015)], .05, face(ZM), ZM), "#3a0f12", "matte", .010, .1, 0)
    lay = flat_lay(ZM, face(ZM) - .024); w = lambda x: min(1, max(0, (x + .205) / .05), max(0, (.222 - x) / .05)) ** .5; mid = lambda x: -.022 + .04 * x
    teeth(lay, lambda x: mid(x) + .072 * w(x) + .04 * x, mid, -.203, .220, 7); teeth(lay, lambda x: -.058 + mid(x) * .1 + .042 * (1 - w(x)), lambda x: mid(x) - .002, -.195, .212, 8, up=-1)


def smile():                                                 # open laugh for good moments
    y = face(ZM)
    chunk(*slab([(-.225, .075), (.225, .085), (.215, .0), (.13, -.105), (-.05, -.125), (-.17, -.075)], .05, y + .004, ZM), "#4a1116", "matte", .010, .1, 0)
    teeth(flat_lay(ZM, y - .020), lambda x: .082 + .02 * x, lambda x: .014 + .02 * x + .055 * abs(x / .2) ** 3, -.205, .208, 7, (.004, .018))
    chunk(*slab([(-.085, -.055), (.03, -.040), (.105, -.060), (.075, -.098), (-.045, -.112)], .04, y - .014, ZM), "#e2606a", "skin", .008, .4, .2)


# hats: origin on the brow line; built flat, `wear` gives them his tilt
RING = [TAU * (i + .5) / 14 for i in range(14)]
crown = lambda r, z, k=0, cr=0: [(math.cos(a) * r * (1 - k * max(0, -math.sin(a)) ** 1.5), math.sin(a) * r * .93, z + cr * abs(math.cos(a))) for a in RING]
band = lambda r, z: [(math.cos(a) * r, math.sin(a) * r * .93, z) for a in RING]


def wear(n, tilt=(-14, -5, 3)):
    for o in ALL[n:]: xf(o, rot=tilt); xf(o, (0, .01, HAT))


def brim(k, dz, wide=.62, up=(.36, .46), front=.10):
    P = []
    for a in RING:
        c, s = math.cos(a), math.sin(a); side = abs(c) ** 1.7; r = .46 + (wide * (1 + .10 * side) - (.10 if s > 0 else -.02) * abs(s)) * k
        P.append((c * r * (1 - .10 * side * k * k), s * r * .92, (up[1] if c > 0 else up[0]) * side * k ** 1.9 - front * (1 - side) * k ** 1.5 + dz))
    return P


hollow = lambda col: lambda c, nn: A(rgb(col)) * (.34 if nn[2] < -.5 and c[2] < .06 else 1)      # the floor of a crown is dark, as if one looked into it; it ends inside the brim


def felt_hat(col, ribbon, top=(.56, .10), m="matte"):
    chunk(*loft([crown(.500, .002), crown(.505, .12), crown(.465, .34, .16), crown(.430, .50, .30, .10), crown(.33, .56, .36, .10), crown(.17, .44, .3, .06)]), hollow(col), m, .016, .40, .38, 34)
    chunk(*loft([brim(0, .03), brim(.55, .028), brim(1.0, .024), brim(1.0, -.028), brim(.55, -.030), brim(0, -.03)], closed=True), col, m, .014, .50, .30, 35)
    chunk(*loft([band(.45, .035), band(.532, .035), band(.516, .150), band(.45, .150)], closed=True), ribbon, "matte", .012, .45, .3, 40)


def hat():
    n = len(ALL); felt_hat("#99592a", "#c92a22"); wear(n)


TS = [(.32, .32, .28, .26, .10), (.42, .42, .40, .31, .14), (.58, .470, .49, .335, .16), (.72, .432, .405, .32, .15), (.795, .392, .335, .295, .13), (.850, .325, .270, .255, .11), (.900, .245, .205, .205, .09)]
tf = lambda z, i: float(np.interp(z, [t[0] for t in TS], [t[i] for t in TS]))
WHITE, THREAD, VEST, BIND = "#f3dfb8", "#d9a566", "#5f2f19", "#8a4a26"


def neck():                                                  # runs up into the head
    m = 16; R = []
    for z, w, d, y in ((.80, .30, .24, .005), (.875, .245, .215, .005), (.94, .208, .200, .000), (1.02, .198, .196, -.002), (1.10, .202, .200, .0), (1.20, .215, .21, .01), (1.27, .21, .20, .02)):
        R.append([(math.sin(TAU * i / m) * w, y - math.cos(TAU * i / m) * d, z) for i in range(m)])
    o = chunk(*loft(R), SK, "skin", .02, .2, 0, levels=2)
    def shape(c):
        x = np.abs(c[:, 0]); f = c[:, 1] < .02; k = (c[:, 2] - .90) / .24; mid = .045 + .115 * np.clip(k, 0, 1.2)       # muscles from the collarbone up behind the ears
        return f * smooth(.93, 1.0, c[:, 2]) * (.024 * np.exp(-((x - mid) / .034) ** 2) - .014 * np.exp(-((x - mid + .052) / .026) ** 2) * (k < .85) + .042 * blob(c, (0, -.2, 1.020), (.036, .12, .034)) - .016 * blob(c, (0, -.2, .925), (.040, .12, .030))) \
            + (c[:, 1] > .05) * (.012 * np.exp(-((x - .075) / .045) ** 2) - .010 * np.exp(-(x / .028) ** 2))
    bump(o, shape); return tint(o, lambda c: 1 - (.30 * smooth(1.05, 1.13, c[:, 2]) + .10 * smooth(.95, .90, c[:, 2]))[:, None] * A((.55, 1, .85)))


def collar():                                                # stand and two wings, open at the front
    P = []
    for i in range(15):
        a = math.radians(24 + 312 * i / 14); s, c = math.sin(a), -math.cos(a); k = .5 - .5 * math.cos(math.radians(312) * i / 14 + math.radians(24)); P.append((s, c, k))
    R = [[(s * r * 1.04, c * r * .98 + .004, z + .024 * k) for r, z in ((.222, .845), (.236, .905), (.250, .945), (.268, .942), (.292, .890), (.318, .838), (.300, .826))] for s, c, k in P]
    o = chunk(*loft(R), SHIRT, "matte", .01, .45, .2, levels=1)
    for s in (-1, 1): sheet(o, lambda u, v, s=s: (s * (.085 + .135 * u - .045 * v), -.30, .935 - .125 * v - .022 * u + .030 * u * v), None, 3, 3, .016, "#4a93c6")


def button(o, x, z, r=.034, col=WHITE):
    p, n = near(o)((x, -.4, z), (0, 1, 0)); k = len(ALL)
    chunk(*loft([[(math.cos(a) * r * q, y, math.sin(a) * r * q) for a in (TAU * i / 12 for i in range(12))] for q, y in ((1, .012), (1, -.012), (.88, -.024), (.70, -.024), (.62, -.017))]), col, "eye", .004, .3, .15, levels=0)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): chunk(*slab([(a * .010 + u * .0055, b * .010 + v * .0055) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .001, -.0195), "#7a5a3a", "matte", 0, 0, 0, levels=0)
    q = n.to_track_quat("-Y", "Z").to_matrix().to_4x4()
    for g in ALL[k:]: g.data.transform(q); xf(g, tuple(p))


def torso():
    neck(); shirt = chunk(*loft([cham(w, f, b, z, c) for z, w, f, b, c in TS]), SHIRT, "matte", .02, .28, .40, 40)
    front = (0, 1, 0); back = (0, -1, 0)
    strip = sheet(shirt, lambda u, v: (-.042 + .084 * u, 0, .485 + .375 * v), front, 2, 6, .012, "#4a93c6", hi=.3)      # button strip
    collar()
    rows, gap, V, e = [.37, .44, .58, .72, .795, .858], [.285, .235, .205, .195, .185, .175], [], .032
    for z, g in zip(rows, gap):
        w, f, b, c = (tf(z, i) for i in (1, 2, 3, 4)); e = -.018 if z == rows[-1] else .032; w += e; f += e; b += e; P = [(g, -f), (w - c * .9, -f), (w, -f + c), (w, b - c), (w - c, b), (0, b)]
        P = [(x, y, z + q) for (x, y), q in zip(P, [-.085, -.035, 0, 0, 0, .012] if z == rows[0] else [0] * 6)]; V += P + [(-x, y, q) for x, y, q in P[:-1][::-1]]
    v = make(V, [(j * 11 + i, j * 11 + i + 1, (j + 1) * 11 + i + 1, (j + 1) * 11 + i) for j in range(5) for i in range(10)], smooth_shade=False)
    modify(v, "SOLIDIFY", thickness=.055, offset=1 if v.data.polygons[0].normal.y < 0 else -1); vv = [tuple(x.co) for x in v.data.vertices]; ff = [tuple(p.vertices) for p in v.data.polygons]; bpy.data.objects.remove(v)
    vest = carve(vv, ff, VEST, "leather", .018, .40, .40, 36, soft=(16, 50))
    def rim(k, up):                                          # down one front edge, around the hem and up the other one
        e = [[(p[0] + k * (1 if i == 0 else -1), p[1], p[2]) for p in (V[q * 11 + i] for q in range(6))] for i in (0, 10)]
        for q in e: q[0] = (q[0][0], q[0][1], q[0][2] + up)
        return e[0][::-1] + [(x * 1.06, y * 1.06, z + up) for x, y, z in V[1:10]] + e[1]
    bead(vest, rim(.010, .012), .020, BIND, "leather", inward); trace(vest, rim(.050, .052), .011, THREAD, (.030, .022), inward)
    bead(vest, [(p[0], p[1] * 1.1, p[2] - .012) for p in V[55:66]], .017, BIND, "leather")
    for z in (.528, .655, .770): button(strip, 0, z)
    trace(vest, [(0, .3, z) for z in (.83, .70, .55, .40)], .010, "#371808", None, back)                         # back: seam, yoke, strap with its buckle
    for x in (-.026, .026): trace(vest, [(x, .3, z) for z in (.83, .70, .55, .40)], .009, THREAD, (.028, .024), back)
    yoke = [(x, .3, .765 + .035 * (1 - (x / .40) ** 2)) for x in np.linspace(-.40, .40, 9)]; trace(vest, yoke, .010, "#371808", None, back); trace(vest, [(x, y, z - .026) for x, y, z in yoke], .009, THREAD, (.028, .024), back)
    sheet(vest, lambda u, v: (-.36 + .72 * u, 0, .525 + .060 * (v - .5) * (1 - .25 * abs(u * 2 - 1))), back, 10, 2, .016, BIND, "leather")
    p, n = near(vest)((0, 0, .525), back); B = [(-.062, -.055), (.062, -.055), (.062, .055), (-.062, .055)]
    chunk(*slab(B, .022, p.y + .026, .525), "#c79a3c", "metal", .008, .6, .2, levels=1); chunk(*slab([(x * .60, z * .56) for x, z in B], .022, p.y + .029, .525), BIND, "leather", 0, 0, 0, levels=0); chunk(*slab([(-.008, -.045), (.008, -.045), (.008, .045), (-.008, .045)], .02, p.y + .036, .525), "#c79a3c", "metal", .004, .5, .1, levels=0)
    for s in (-1, 1):                                        # side seams, armholes, two pockets with flaps
        side = (-s, 0, 0); trace(vest, [(s * .5, .06, z) for z in (.580, .52, .45, .38)], .010, "#371808", None, side); trace(vest, [(s * .5, .086, z) for z in (.580, .52, .45, .38)], .009, THREAD, (.028, .024), side)
        d = (-s * .62, .78, 0); c = Vector((s * .335, -.36, .555)); t = Vector((s * .78, .62, 0)) * s
        flap = sheet(vest, lambda u, v: c + t * (.200 * (u - .5)) + Vector((0, 0, .046 - (.074 + .034 * (1 - abs(u * 2 - 1))) * v)), d, 6, 3, .020, "#6f3a1f", "leather", .5)
        trace(flap, [c + t * (.172 * (u - .5)) + Vector((0, 0, .046 - (.058 + .030 * (1 - abs(u * 2 - 1))))) for u in np.linspace(0, 1, 7)], .009, THREAD, (.024, .018), d)
        trace(vest, [c + t * x + Vector((0, 0, z)) for x, z in ((-.092, -.02), (-.090, -.12), (-.05, -.150), (.05, -.150), (.090, -.12), (.092, -.02))], .010, THREAD, (.028, .020), d)
        if s < 0: p, n = near(flap)(c + Vector((0, 0, -.034)), d); stud(p, n, .017, .012, "#c79a3c", "metal")
    armholes(vest)
    bs = lambda z, e: cham(tf(z, 1) + e * .8, tf(z, 2) + e, tf(z, 3) + e * .4, z, tf(z, 4) + .015); belt = chunk(*loft([bs(.345, .026), bs(.365, .046), bs(.462, .044), bs(.484, .022)]), "#3d1d0d", "leather", .012, .42, .2, 40)
    by = -tf(.42, 2) - .075; q = lambda x, z: [(-x, -z), (x, -z), (x, z), (-x, z)]; BZ_ = .415
    for z in (.374, .453): trace(belt, [(x, -.6, z) for x in (-.40, -.2, .2, .40)], .008, "#a5713f", (.026, .020), front)
    for x in (.165, .215): p, n = near(belt)((x, 0, BZ_), front); stud(p - n * .008, n, .013, .010, "#160a05", "matte", 0)
    for x, w in ((-.195, .024), (.262, .024)): sheet(belt, lambda u, v, x=x, w=w: (x + w * (2 * u - 1), 0, .335 + .160 * v), front, 1, 5, .014, DENIM, hi=.5)
    frame = [(q(.112, .078), .030, 0), (q(.112, .078), .0, 0), (q(.100, .066), -.024, 0), (q(.076, .044), -.024, 0), (q(.066, .036), .0, 0)]
    chunk(*loft([[(x, by + .0 + y, z + BZ_) for x, z in P] for P, y, _ in frame], caps=False), "#b9bcc8", "iron", .012, .6, .35, levels=1); chunk(*slab(q(.080, .048), .02, by - .000, BZ_), "#3d1d0d", "leather", 0, 0, 0, levels=0)
    chunk(*limb([(.080, by - .022, BZ_), (.0, by - .034, BZ_), (-.088, by - .026, BZ_)], [.013, .012, .010], 6), "#d8dae4", "iron", .004, .5, .1, levels=1)
    for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1)): stud((x * .088, by - .024, BZ_ + z * .055), (0, -1, 0), .010, .006, "#eceef5", "iron", 0)
    hips = chunk(*loft([cham(.345, .27, .24, .225, .10), cham(.385, .34, .29, .31, .12), cham(.41, .37, .30, .395, .13)]), DENIM, "matte", .016, .3, .2, 25)
    trace(hips, [(0, -.4, .335), (.004, -.4, .28), (0, -.3, .235)], .010, "#1e3157", None, front); trace(hips, [(.045, -.4, .335), (.042, -.4, .285), (.010, -.4, .250)], .009, THREAD, (.022, .016), front); trace(hips, [(0, .4, .335), (0, .4, .24)], .010, "#1e3157", None, back)
    for s in (-1, 1): sheet(hips, lambda u, v, s=s: (s * (.075 + .185 * u), 0, .330 - (.095 + .014 * (1 - abs(2 * u - 1))) * v), back, 3, 2, .014, "#3b5a90", hi=.4)
    p, n = near(vest)((.300, 0, .735), front); r = lambda i: .115 if i % 2 == 0 else .052                # badge
    st = [(r(i) * math.sin(TAU * i / 10), r(i) * math.cos(TAU * i / 10)) for i in range(10)]; k = len(ALL)
    hew([(x, .015, z) for x, z in st] + [(x, -.012, z) for x, z in st] + [(0, -.052, 0)], [tuple(range(10))] + [(i, (i + 1) % 10, 10 + (i + 1) % 10, 10 + i) for i in range(10)] + [(10 + i, 10 + (i + 1) % 10, 20) for i in range(10)], "#ffcb45", "metal", .004, .25, .1, 20, seg=1)
    for i in range(0, 10, 2): stud((st[i][0] * .97, -.010, st[i][1] * .97), (0, -1, 0), .017, .016, "#ffd76a", "metal")
    for b in ALL[k:]: b.data.transform(n.to_track_quat("-Y", "Z").to_matrix().to_4x4() @ Euler((0, math.radians(10), 0)).to_matrix().to_4x4()); xf(b, tuple(p + n * .012))


def armholes(vest):
    for s in (-1, 1):
        ring = lambda k: [(s * .5, .004 + .138 * k * math.cos(t), .738 + (.108 if math.sin(t) > 0 else .150) * k * math.sin(t)) for t in (TAU * i / 14 for i in range(14))]
        disc = lambda u, v: (s * .5, .004 + .134 * v * math.cos(TAU * u), .738 + (.106 if u < .5 else .146) * v * math.sin(TAU * u))
        sheet(vest, lambda u, v: disc(u, .04 + .96 * v), (-s, 0, 0), 14, 2, .010, "#2f6c99", hi=0)      # the shirt shows when he lifts his arm
        bead(vest, ring(1), .024, BIND, "leather", (-s, 0, 0), closed=True, sink=.2); trace(vest, ring(1.26), .010, THREAD, (.028, .022), (-s, 0, 0), closed=True)


def scarf_ring():                                            # rolled cloth around the neck, below the noose
    r = lambda r, z: [(math.cos(a) * r, math.sin(a) * r * .92 - .012, RR + z + .014 * math.sin(a)) for a in (TAU * (i + .5) / 14 for i in range(14))]
    folds = [(.215, -.050), (.330, -.062), (.358, -.030), (.338, -.004), (.342, .012), (.312, .044), (.245, .050), (.222, .030)]
    return loft([r(q, z) for q, z in folds], closed=True)


def neck_ring(col, m="matte"): return chunk(*scarf_ring(), col, m, .012, .5, .35, 30)


def triangle():
    y, u = -.405, RR
    V = [(-.285, -.315, u - .010), (0, y - .050, u - .005), (.285, -.315, u - .010), (-.165, y - .062, u - .155), (.02, y - .135, u - .165), (.180, y - .058, u - .145), (.030, y - .150, u - .345)]; F = [(0, 3, 4, 1), (1, 4, 5, 2), (3, 6, 4), (4, 6, 5)]
    return V, F


def neckerchief(col, m="matte"):
    neck_ring(col, m); u = RR; V, F = triangle(); k = make(V, F, smooth_shade=False); modify(k, "SOLIDIFY", thickness=.04, offset=-1 if k.data.polygons[0].normal.y < 0 else 1); vv = [tuple(x.co) for x in k.data.vertices]; ff = [tuple(p.vertices) for p in k.data.polygons]; bpy.data.objects.remove(k)
    o = chunk(vv, ff, col, m, .010, .4, .4, 20)
    trace(o, [(-.215, -1, u - .10), (-.10, -1, u - .245), (.026, -1, u - .318), (.115, -1, u - .235), (.225, -1, u - .10)], .010, tuple(c * .55 for c in rgb(col)[:3]), None, (0, 1, 0))      # hem
    knot(col, m); return o


def knot(col, m="matte"):                                     # tied at the back, two ends hang down
    y = .345; u = RR
    for s, a, l in ((-1, 18, .225), (1, 28, .185)):
        t = math.radians(a); d = Vector((s * math.sin(t), .10, -math.cos(t))); P = [Vector((s * .015, y, u - .01)) + d * (l * q) for q in (0, .35, .75, 1)]
        sec = lambda p, w, h: [tuple(p + Vector((x * w * math.cos(t), dy * h, x * w * math.sin(t) * s))) for x, dy in ((-1, -.6), (-.5, .7), (0, .25), (.5, .9), (1, -.4), (0, -1))]
        chunk(*loft([sec(P[0], .020, .016), sec(P[1], .045, .022), sec(P[2], .062, .020), sec(P[3] + Vector((s * .01, 0, .0)), .050, .012)]), col, m, .01, .5, .35, levels=1)
    chunk(*loft([[(x * q, y + dy, u - .008 + z * q) for x, z in ((-.050, -.020), (-.030, -.042), (.025, -.044), (.050, -.012), (.044, .030), (.010, .044), (-.040, .030))] for q, dy in ((.75, -.05), (1, .0), (.92, .032), (.55, .046))]), col, m, .01, .5, .3)


def scarf(): neckerchief("#d4301f")


ARM = {"L": (Vector((.400, 0, .745)), Vector((.685, .04, .605)), Vector((.860, -.22, .440))), "R": (Vector((-.400, 0, .745)), Vector((-.645, .06, .560)), Vector((-.715, -.13, .325)))}
NAIL, CREASE = "#ffc8a2", "#b8683f"


def finger(P, R, nail=1):
    """joints a little thicker than the parts between them, a nail on the back (+y)"""
    P = catmull(P, 3); R = [float(np.interp(i / (len(P) - 1), np.linspace(0, 1, len(R)), R)) for i in range(len(P))]; R[-1] *= .80
    o = chunk(*limb([*P, tuple(A(P[-1]) + (A(P[-1]) - A(P[-2])) * .28)], [*R, R[-1] * .5], 8), SK, "skin", .010, .35, .22, 30, levels=1); d = A(P[-1]) - A(P[-2]); d /= np.linalg.norm(d); s = np.cross(d, (0, 1, 0)); s /= np.linalg.norm(s); u = np.cross(s, d); f = near(o); k = R[-1]
    if nail:
        g = [f(tuple(A(P[-1]) + d * k * a + s * k * b * .52 + u * k * 3), tuple(-u)) for a, b in ((-1.1, -.8), (-1.1, .8), (-.2, 1), (.25, .6), (.25, -.6), (-.2, -1))]
        if all(q[0] is not None for q in g): chunk([tuple(q + n * .013) for q, n in g], [tuple(range(6))], NAIL, "skin", 0, 0, 0, levels=0)
    for i in (3, 5) if len(P) > 6 else (3,):
        t = A(P[i]); trace(o, [tuple(t + s * k * b + u * k) for b in (-.7, 0, .7)], .007, CREASE, None, tuple(-u), step=.02, taper=True)
    return o


def hand(s, spread, curl):
    n = len(ALL)
    palm = chunk(*loft([[(x * w, y * d, z) for x, y in ((-1, -.55), (-.6, -1), (.6, -1), (1, -.55), (1, .55), (.6, 1), (-.6, 1), (-1, .55))] for z, w, d in ((.05, .068, .055), (-.03, .088, .064), (-.10, .114, .064), (-.145, .118, .060), (-.170, .106, .050))]), SK, "skin", .012, .35, .15, 25)
    bump(palm, lambda c: .010 * (blob(c, (-.055, -.06, -.06), (.045, .03, .06)) + blob(c, (.06, -.06, -.07), (.035, .03, .06))) + .012 * sum(blob(c, (x, .06, -.145), (.026, .04, .026)) for x in (-.078, 0, .078)) - .006 * blob(c, (.0, -.06, -.07), (.03, .03, .05)))      # ball of the thumb, knuckles
    trace(palm, [(-.05, -.08, -.115), (.0, -.08, -.095), (.075, -.08, -.115)], .008, CREASE, None, (0, 1, 0), taper=True); trace(palm, [(-.075, -.08, -.085), (-.025, -.08, -.07), (.0, -.08, -.02)], .008, CREASE, None, (0, 1, 0), taper=True)
    for x, l, a in ((-.078, .125, -spread), (0, .150, 0), (.078, .125, spread)):
        t = math.radians(a); k = lambda u, c: (x + math.sin(t) * l * u, -c, -.145 - l * u * math.cos(t)); finger([k(0, 0), k(.5, curl * .3), k(1.0, curl)], [.043, .038, .043, .037, .035])
    finger([(-.06, -.01, -.045), (-.150, -.035, -.080), (-.185, -.06, -.155)], [.050, .042, .046, .036])
    if s > 0:
        for q in ALL[n:]: xf(q, scale=(-1, 1, 1))
    return ALL[n:]


def sleeve(P, R, n=9):
    """cloth tube with folds pressed into it at an angle"""
    P = catmull(P, 5); m = len(P); r = [float(np.interp(i / (m - 1), np.linspace(0, 1, len(R)), R)) for i in range(m)]
    return chunk(*limb(P, r, n), SHIRT, "matte", .014, .4, .30, 25, levels=2)


def folds(o, p, d, r, at, amt=.013, wide=.022):
    """bulges around a sleeve: at = (place along it, tilt, turn of the deepest point)"""
    d = A(d) / np.linalg.norm(d); x = np.cross(d, (0, 1, 0)); x /= np.linalg.norm(x); y = np.cross(d, x)
    def f(c):
        q = c - A(p); t = q @ d; a = np.arctan2(q @ y, q @ x); return amt * sum(np.exp(-((t - u - k * np.cos(a - w)) / wide) ** 2) * (.35 + .65 * np.cos((a - w) / 2) ** 2) - .7 * np.exp(-((t - u - .034 - k * np.cos(a - w)) / wide) ** 2) for u, k, w in at)
    return bump(o, f)


def arm_up(n):
    a, el, _ = ARM[n]; s = 1 if n == "L" else -1; d = el - a; L = d.length
    ball = [(-.142, .04), (-.118, .088), (-.070, .128), (-.010, .146), (.060, .146)]      # round shoulder: it fills the armhole however he moves
    P = [a + d.normalized() * t for t, _ in ball] + [a + d * .62, el]
    o = chunk(*limb(P, [q for _, q in ball] + [.130, .114], 10), SHIRT, "matte", .014, .4, .30, 25); folds(o, a, d, .14, ((L * .74, .035, 2.4),), .012, .026)


def arm_lo(n, open_=True):
    _, el, wr = ARM[n]; s = 1 if n == "L" else -1; d = (wr - el).normalized(); L = (wr - el).length
    o = sleeve([el + (el - wr) * .18, el, el + (wr - el) * .30, el + (wr - el) * .65, wr], [.105, .122, .136, .130, .116]); folds(o, el, d, .13, ((L * .08, .030, 1.8), (L * .50, -.045, 2.8)), .011, .026)
    c = chunk(*limb([wr - d * .078, wr - d * .070, wr - d * .058, wr + d * .046, wr + d * .058, wr + d * .062], [.118, .148, .158, .152, .146, .112], 12), "#5fa3cf", "matte", .012, .45, .3, 40, levels=1)
    x = d.cross(Vector((0, 1, 0))).normalized(); y = d.cross(x)
    for t in (-.040, .034): trace(c, [wr + d * t + (x * math.cos(a) + y * math.sin(a)) * .16 for a in (TAU * i / 12 for i in range(12))], .008, "#2d6a96", (.024, .016), None, closed=True)
    u = (Vector((0, -1, 0)) + d * d.y).normalized(); p, q_ = near(c)(wr - d * .004 + u * .2, -u); stud(p, q_, .020, .014, WHITE, "eye")
    if not open_: return
    q = (-d).to_track_quat("Z", "Y").to_matrix().to_4x4()
    for o in hand(s, *((20, .02) if s > 0 else (13, .06))): xf(o, rot=(0, 0, -12 if s > 0 else 40), scale=1.12); o.data.transform(q); xf(o, tuple(wr + d * .10))


DOWN = -.06                                                 # legs are built at the height of the deck and hang a little lower


def leg_up(n):
    s = 1 if n == "L" else -1; q = lambda x, w, f, b, z: cham(w, f, b, z, w * .42, dx=s * x)
    o = chunk(*loft([q(.240, .090, .100, .06, .07), q(.235, .106, .125, .075, .15), q(.215, .156, .172, .150, .250), q(.200, .165, .19, .18, .38)]), DENIM, "matte", .014, .35, .35, 25)
    bump(o, lambda c: .012 * np.exp(-((c[:, 2] - .285 - .10 * (c[:, 0] * s - .2)) / .016) ** 2) - .010 * np.exp(-((c[:, 2] - .255 - .10 * (c[:, 0] * s - .2)) / .014) ** 2))
    for y in (-.012, .016): trace(o, [(s * .5, y, z) for z in (.36, .32, .27, .20)], .008, THREAD, (.022, .016), (-s, 0, 0))
    for d, y in ((1, -.5), (-1, .5)): trace(o, [(s * .212, y, z) for z in (.36, .32, .27, .20)], .009, "#223a68", None, (0, d, 0))      # pressed crease


def leg_lo(n):
    s = 1 if n == "L" else -1; k = len(ALL); col, dark, stitch = "#6b3416", "#4a2210", "#e0a45c"; F, B = (0, 1, 0), (0, -1, 0)
    top = [(x, y, .235 + .055 * (abs(x) > .1) - .035 * (abs(y) > .1 and abs(x) < .12)) for x, y, z in cham(.190, .19, .185, 0, .08)]
    sh = [cham(.150, .155, .150, -.10, .06), cham(.146, .148, .148, -.02, .06), cham(.152, .152, .152, .07, .062), cham(.178, .178, .174, .17, .075), top]
    shaft = carve(*loft(sh), col, "leather", .016, .45, .35, 25, soft=(16, 50))
    bump(shaft, lambda c: .012 * np.exp(-((c[:, 2] + .015 - .25 * c[:, 1]) / .016) ** 2) - .010 * np.exp(-((c[:, 2] - .020 - .25 * c[:, 1]) / .014) ** 2) + .010 * np.exp(-((c[:, 2] - .052 + .20 * c[:, 1]) / .015) ** 2))      # creases above the ankle
    rim = [(x * 1.0, y * 1.0, z - .008) for x, y, z in top]; bead(None, rim, .019, "#94502a", "leather", closed=True)
    for d, y in ((F, -.4), (B, .4)):                         # the stitched flame of a cowboy boot
        for w, z in ((.095, .175), (.066, .176), (.036, .177)): trace(shaft, [(x * w, y, z + dz * w / .095) for x, dz in ((-1, .035), (-.92, -.02), (-.45, -.058), (0, -.120), (.45, -.058), (.92, -.02), (1, .035))], .009, stitch, None, d, step=.018)
    for q in (-1, 1):
        trace(shaft, [(q * .4, 0, z) for z in (.24, .15, .06, .0)], .010, "#3a1a0b", None, (-q, 0, 0))
        for y in (-.03, .03): trace(shaft, [(q * .4, y, z) for z in (.235, .15, .06, .0)], .008, stitch, (.022, .016), (-q, 0, 0))
        chunk(*limb([(q * .186, -.034, .225), (q * .205, -.034, .300), (q * .200, 0, .335), (q * .205, .034, .300), (q * .186, .034, .225)], [.021] * 5, 6, .5, up=(1, 0, 0)), "#94502a", "leather", .006, .4, .2, levels=1)      # pull straps
    P = lambda y, w, h: [(-w, y, -.145), (w, y, -.145), (w * .98, y, -.145 + h * .50), (w * .52, y, -.145 + h), (-w * .52, y, -.145 + h), (-w * .98, y, -.145 + h * .50)]
    foot = carve(*loft([P(.145, .125, .19), P(.08, .140, .22), P(-.06, .155, .24), P(-.20, .165, .185), P(-.33, .125, .13), P(-.42, .055, .075)]), "#7b401d", "leather", .014, .45, .35, 22, soft=(24, 60))
    trace(foot, [(x, y, .3) for x, y in ((-.16, -.12), (-.11, -.175), (-.05, -.215), (0, -.200), (.05, -.215), (.11, -.175), (.16, -.12))], .011, "#3a1a0b", None, (0, 0, -1))      # toe cap
    trace(foot, [(x, y, .3) for x, y in ((-.15, -.150), (-.10, -.205), (-.05, -.240), (0, -.225), (.05, -.240), (.10, -.205), (.15, -.150))], .009, stitch, (.020, .014), (0, 0, -1))
    trace(foot, [(-.040, -.285, .3), (0, -.330, .3), (.040, -.285, .3)], .009, stitch, None, (0, 0, -1), step=.015)
    sheet(foot, lambda u, v: ((-1 + 2 * u) * .4 * (1 if abs(2 * u - 1) > .5 else .8), .10 + .3 * (1 - abs(2 * u - 1)), -.125 + (.115 + .05 * (1 - abs(2 * u - 1))) * v), None, 8, 3, .016, dark, "leather", .5)      # heel cap
    q = lambda y, w, z0, z1: [(-w, y, z0), (w, y, z0), (w, y, z1), (-w, y, z1)]
    O = ((.150, .125), (.10, .148), (-.06, .165), (-.21, .178), (-.33, .142), (-.41, .085), (-.45, .035)); sole = chunk(*loft([q(y, w, -.188, -.146) for y, w in O]), "#24120b", "matte", .008, .5, 0, levels=1)
    chunk(*loft([q(y * .985 - .001, w * .955, -.150, -.132) for y, w in O]), "#a8703c", "leather", .004, .4, 0, levels=1)                 # welt
    for a in range(1, 3): chunk(*loft([[(x * e, .015 + (y - .015) * e, z) for x, y in ((-.118, .158), (.118, .158), (.126, .10), (.122, -.025), (-.122, -.025), (-.126, .10))] for z in (-.252 + .036 * (a - 1), -.219 + .036 * (a - 1))] if (e := 1.0 + .03 * (a - 1)) else None), "#24120b" if a == 1 else "#3a1d10", "matte", .006, .5, 0, levels=0)
    strap = "#8a4a22"; o = foot                              # spur: strap, heel band, shank and a star that can turn
    bead(foot, [(-.17, .05, .02), (-.13, -.045, .075), (0, -.075, .12), (.13, -.045, .075), (.17, .05, .02)], lambda u: .017, strap, "leather", None)
    chunk(*limb([(-.172, .03, -.03), (-.165, .12, -.035), (-.10, .178, -.035), (0, .192, -.035), (.10, .178, -.035), (.165, .12, -.035), (.172, .03, -.03)], [.018] * 7, 6, .8, up=(0, 0, 1)), "#b9bcc8", "iron", .005, .6, .2, levels=1)
    for q in (-1, 1): stud((q * .172, .03, -.03), (q, 0, 0), .030, .018, "#d2a640", "metal")
    chunk(*limb([(0, .185, -.035), (0, .235, -.030), (0, .262, -.018)], [.022, .018, .020], 6, 1, up=(0, 0, 1)), "#b9bcc8", "iron", .005, .6, .2, levels=1)
    st = [((.058 if i % 2 == 0 else .026) * math.sin(TAU * i / 12), (.058 if i % 2 == 0 else .026) * math.cos(TAU * i / 12)) for i in range(12)]; w = hew(*loft([[(x, y + .285, z - .015) for y, z in st] for x in (-.011, .011)]), "#ffcf52", "metal", .003, .4, .1, 30, seg=1)
    for o in ALL[k:]: xf(o, rot=(5 if s > 0 else 13, 0, 20 * s)); xf(o, (s * .245, 0, -.095 + (.025 if s > 0 else 0)))


def cowboy():
    j = (0, 0, NECK); o = [group("head", head, j), group("hat", hat, (0, .01, HAT)), group("moustache", moustache, (0, -.40, MZ)), group("mouth", mouth, (0, -.40, ZM)), group("smile", smile, (0, -.40, ZM)), group("torso", torso, j), group("scarf", scarf, (0, 0, RR))]
    for s, n in SIDES:
        c = tuple(EYES[n][1])
        o += [group("eye" + n, lambda: eyeball(n), c), group("ko" + n, lambda: squeezed(n), c), group("brow" + n, lambda: brow(n), (s * .19, face(HZ + .4), HZ + .43))]
        for k, f in (("pupil", pupil), ("lid", lid)):
            q = group(k + n, lambda: f(n)); xf(q, c); q["piv"] = c; o.append(q)
        o += [group("armUp" + n, lambda: arm_up(n), tuple(ARM[n][0])), group("armLo" + n, lambda: arm_lo(n), tuple(ARM[n][1]))]
        for k, f, p in (("legUp", leg_up, (s * .20, 0, .36)), ("legLo", leg_lo, (s * .225, 0, .10))):
            q = group(k + n, lambda: f(n), (p[0], p[1], p[2] + DOWN)); xf(q, (0, 0, DOWN)); o.append(q)
    return o


def start(seed=11):
    sc = reset(); random.seed(seed); np.random.seed(seed); ALL.clear()
    return sc


BODY = ["head", "torso", "mouth", "moustache", "eyeL", "eyeR", "armUpL", "armUpR", "armLoL", "armLoR", "legUpL", "legUpR", "legLoL", "legLoR"]

if __name__ == "__main__":
    out, prev = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None
    start()
    G = [group("base", base), group("tufts", tufts), group("trapL", lambda: plank(4, D - .42, st=3), (SEAMS[5], 0, PT - .12)), group("trapR", lambda: plank(3, D - .42, st=3), (SEAMS[3], 0, PT - .12)),
         group("pole", pole, (POX, .03, PT)), group("beam", beam, (POX, .02, BZ)), group("support", support, (POX + .09, .02, BZ - 1.0)), group("ropeTop", wraps, (CX, .02, BZ))]
    G += [group("ropeLine", lambda: cord([(0, 0, 0), (0, 0, -.5), (0, 0, -1)], .046, step=.10, lay=.45)), group("nooseOpen", rope_open), group("nooseNeck", rope_neck)]
    C = cowboy(); wood = ["base", "trapL", "trapR", "pole", "beam", "support"]
    bake([(["base", "trapL", "trapR"], wood), (["pole", "beam", "support"], wood), (["ropeTop"], ["beam"]), (["tufts", "ropeLine", "nooseOpen", "nooseNeck"], []),
          (["torso"], ["torso", "scarf", "head"]), (["head"], ["moustache", "eyeL", "eyeR", "hat"]), (["hat"], ["head"]), (["moustache", "mouth", "smile"], ["head"]), (["eyeL", "eyeR"], ["browL", "browR", "head"]), (["browL", "browR", "koL", "koR"], ["head"]), (["scarf"], ["torso", "head"]),
          (["armUpL", "armUpR", "armLoL", "armLoR"], ["torso", "armUpL", "armUpR", "armLoL", "armLoR"]), (["legUpL", "legUpR", "legLoL", "legLoR"], ["torso", "legUpL", "legUpR", "legLoL", "legLoR"])])
    finish(G + C, out)
