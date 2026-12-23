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

# ------------------------------------------------------------------ gallows
PT, PX0, PX1, D = .62, -1.80, 1.19, 1.24                    # deck height, left, right, depth
CX, CZ = .17, 1.12                                          # where the cowboy hangs
SEAMS = [PX0, -1.31, -.82, -.33, CX, .67, PX1]              # planks; the 4th and 5th are the trapdoor
POX, BZ = -1.34, 4.28                                       # post and beam
HOOK, END = 4.08, 3.82                                      # rope leaves the beam, rope reaches the noose
NECK, HZ, RR, HAT = 1.13, 1.58, 1.10, 2.095                 # neck joint, middle of the head, scarf, hat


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
        cord([(x + a, .02 + y, BZ + .03 + z) for a, y, z in ((0, 0, -.205), (0, -.20, -.185), (0, -.21, .18), (0, 0, .20), (0, .20, .18), (0, .20, -.185))], .044, True)


def rope_open():                                             # noose waiting: origin = end of the rope
    cord([(0, 0, .05), (.004, .004, -.12), (0, 0, -.30)], .044)
    for i in range(4): cord([(.070 * math.cos(a), .070 * math.sin(a), -.30 - .078 * i + .010 * math.sin(a)) for a in np.linspace(0, TAU, 9)[:-1]], .043, True)
    cord([(.27 * math.sin(a) * (1 - .28 * math.cos(a)), .012 * math.sin(3 * a), -.92 + .35 * math.cos(a)) for a in np.linspace(0, TAU, 21)[:-1]], .044, True)


def rope_neck():                                             # origin = neck joint
    up = END - (CZ + NECK)
    cord([(.435 * math.cos(a), -.025 + .455 * math.sin(a), .075 * math.sin(a)) for a in np.linspace(0, TAU, 17)[:-1]], .050, True)
    cord([(0, .42, .06), (.01, .54, .35), (.02, .53, .95), (.02, .36, up - .22), (.02, .06, up - .03), (.02, .04, up + .06)], .046)


# ------------------------------------------------------------------- cowboy (feet at 0, faces -Y)
SK, SKD, HR, SHIRT, DENIM = "#f2ab7c", "#d07c52", "#46200e", "#3f86b8", "#324c80"
HS = [(-.56, .22, .33, .22, .09), (-.45, .43, .455, .30, .15), (-.16, .515, .46, .36, .16), (.16, .47, .42, .37, .15), (.46, .41, .37, .34, .13)]
face = lambda z: -float(np.interp(z - HZ, [h[0] for h in HS], [h[2] for h in HS]))
half = lambda z: float(np.interp(z - HZ, [h[0] for h in HS], [h[1] for h in HS]))
SIDES = ((1, "L"), (-1, "R"))
EYES = {}
for s_, n_ in SIDES:                                         # one eye a bit bigger: worried, a little silly
    b_ = 1.10 if s_ > 0 else .97; z_ = HZ + .175 + (.012 if s_ > 0 else 0)
    EYES[n_] = (s_, Vector((s_ * .185, face(z_) + .035, z_)), (.158 * b_, .115, .190 * b_))


def head():
    chunk(*loft([cham(w, f, b, HZ + z, c) for z, w, f, b, c in HS]), lambda c, n: A(rgb(SK)) * .72 + A(rgb("#8a5a4a")) * .28 if c[2] < HZ - .17 and c[1] < .2 else A(rgb(SK)), "skin", .022, .26, .20, 36)
    z = HZ - .02; f = -face(z)                               # big wedge nose
    chunk(*loft([cham(.060, f + .035, .0, z + .17, .022), cham(.085, f + .13, .0, z + .05, .03), cham(.165, f + .235, .0, z - .085, .06), cham(.12, f + .15, .0, z - .155, .045)]), lambda c, n: rgb("#e88a62") if c[2] < z else rgb("#ee9e70"), "skin", .016, .36, .15, 20)
    for s in (-1, 1):
        E = [(0, -.12), (.075, -.10), (.135, .03), (.12, .13), (.03, .14)]
        for k, d, c, y in ((1, .10, SK, 0), (.58, .03, SKD, -.055)):
            xf(chunk(*slab([(s * x * k + s * (.06 * (1 - k)), q * k) for x, q in E], d, y), c, "skin", .014 if k == 1 else .004, .35, .25), (s * (half(HZ + .02) - .02), -.06, HZ + .02), (0, 0, s * 16))
        P = [(-.075, .30), (.06, .30), (.065, .02), (.01, -.09), (-.055, .01)]
        chunk(*slab([(s * x, q) for x, q in P], .20, -.20, HZ + .05, s * (half(HZ + .1) - .005)), HR, "matte", .014, .38, .25)
    chunk(*loft([cham(w, f, b, HZ + z, .15) for z, w, f, b in ((-.34, .38, -.10, .38), (-.20, .50, -.02, .44), (.15, .52, .0, .46), (.46, .46, .10, .42))]), HR, "matte", .02, .35, .3, 25)


def eyeball(n):
    s, c, r = EYES[n]
    f = lambda u, v: tuple(c + Vector((math.sin(v * math.pi) * math.cos(u * TAU) * r[0], math.sin(v * math.pi) * math.sin(u * TAU) * r[1], math.cos(v * math.pi) * r[2])))
    soft(grid(f, 36, 22), lambda P: mix(np.tile(A(rgb("#fffaf0")), (len(P), 1)), rgb("#b9b3d6"), .75 * smooth(.25, .85, (P[:, 2] - c.z) / r[2])), "eye")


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
    s, c, r = EYES[n]; q = (r[0] * 1.04, r[1] * 1.10, r[2] * .86); m = 28
    R = [[tuple(c + Vector((math.cos(TAU * i / m) * math.cos(e) * q[0], math.sin(TAU * i / m) * math.cos(e) * q[1], math.sin(e) * q[2]))) for i in range(m)] for e in np.radians((-80, -64, -48, -32, -16, 0, 16, 32, 48, 64, 80))]
    chunk(*loft(R), "#e6986a", "skin", 0, 0, .25, levels=0)
    def at(x, z, k=1.02): return c + Vector((x * q[0], -q[1] * math.sqrt(max(.02, 1 - x * x - z * z)) * k, z * q[2]))
    line = lambda P, w: chunk(*limb([at(-s * x, z) for x, z in P], w, 6, .8), "#2e0f08", "matte", 0, 0, 0, levels=1)
    line([(-.86, .52), (-.35, .27), (.20, .06), (.52, -.03)], [.012, .024, .028, .022]); line([(-.86, -.56), (-.35, -.33), (.20, -.13), (.52, -.03)], [.012, .024, .028, .022])
    for a, b in (((.62, .30), (.88, .42)), ((.70, -.02), (.98, -.03)), ((.62, -.34), (.86, -.48))): line([a, b], [.011, .005])


def brow(n):
    s, c, r = EYES[n]; R = []
    for x, z, h, d in ((.045, .275, .046, .10), (.17, .285, .062, .12), (.30, .205, .048, .10), (.425, .065, .012, .05)):
        q = HZ + .175 + z; y = face(min(q, HZ + .44)) + (.05 if x > .35 else 0); R.append([(s * x, y + .03, q - h), (s * x, y - d * .7, q - h * .75), (s * x, y - d, q + h * .1), (s * x, y - d * .55, q + h), (s * x, y + .03, q + h)])
    chunk(*loft(R), HR, "matte", .010, .40, .25, 25)


MZ = HZ - .205


def half_moustache(s, B, col, m="matte", bev=.010, y0=-.455, bend=.24, skew=(0, 0, .03, .055, .06, 0, 0, 0, 0), hi=.42):
    """B: (x, z, half height, depth) from the middle outwards; hard planes meeting in a ridge"""
    R = []
    for i, (x, z, h, d) in enumerate(B):
        y = y0 + bend * max(0, x - .30) ** 1.2; q = MZ + z; k = skew[i]
        R.append([(s * (x - k), y + .05, q + h), (s * (x - k * .5), y - d * .60, q + h * .72), (s * x, y - d, q + h * .05), (s * (x + k * .5), y - d * .62, q - h * .80), (s * (x + k), y + .05, q - h)])
    return carve(*loft(R), col, m, bev, hi, .25, 22, soft=(18, 55), keep=.75)


def moustache():
    for s in (-1, 1):
        j = .035 if s > 0 else 0
        half_moustache(s, [(.0, .035, .075, .15), (.13, .015, .112, .20), (.30, -.075, .115, .18), (.45, -.075, .080, .13), (.585, .035 + j, .050, .08), (.640, .185 + j, .006, .03)], "#542510")


ZM = HZ - .375


def mouth():                                                 # crooked clenched grin
    chunk(*slab([(-.19, .045), (.20, .070), (.235, .0), (.17, -.075), (-.14, -.070), (-.215, -.015)], .05, face(ZM), ZM), "#3a0f12", "matte", .010, .1, 0)
    for a, b, c, d in ((-.150, -.072, .036, -.045), (-.064, .018, .042, -.050), (.026, .108, .048, -.052), (.116, .180, .050, -.040)):
        chunk(*slab([(a, c), (b, c + .006), (b - .004, d), (a + .004, d)], .05, face(ZM) - .020, ZM), "#fff1d6", "eye", .007, .5, .25)


def smile():                                                 # open laugh for good moments
    y = face(ZM)
    chunk(*slab([(-.225, .075), (.225, .085), (.215, .0), (.13, -.105), (-.05, -.125), (-.17, -.075)], .05, y + .004, ZM), "#4a1116", "matte", .010, .1, 0)
    chunk(*slab([(-.185, .078), (.19, .086), (.165, .018), (-.155, .012)], .05, y - .016, ZM), "#fff1d6", "eye", .008, .5, .2)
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


def felt_hat(col, ribbon, top=(.56, .10), m="matte"):
    chunk(*loft([crown(.500, -.04), crown(.505, .12), crown(.465, .34, .16), crown(.430, .50, .30, .10), crown(.33, .56, .36, .10), crown(.17, .44, .3, .06)]), col, m, .016, .40, .38, 34)
    chunk(*loft([brim(0, .03), brim(.55, .028), brim(1.0, .024), brim(1.0, -.028), brim(.55, -.030), brim(0, -.03)], closed=True), col, m, .014, .50, .30, 35)
    chunk(*loft([band(.45, .035), band(.532, .035), band(.516, .150), band(.45, .150)], closed=True), ribbon, "matte", .012, .45, .3, 40)
    chunk(*loft([band(.50, -.10), band(.50, .0)]), col, m, 0, 0, 0)


def hat():
    n = len(ALL); felt_hat("#99592a", "#c92a22"); wear(n)


TS = [(.38, .32, .28, .26, .10), (.48, .42, .40, .31, .14), (.66, .475, .50, .33, .16), (.86, .42, .39, .31, .14), (1.02, .35, .28, .27, .11), (1.14, .20, .18, .18, .07)]
tf = lambda z, i: float(np.interp(z, [t[0] for t in TS], [t[i] for t in TS]))


def torso():
    shirt = chunk(*loft([cham(w, f, b, z, c) for z, w, f, b, c in TS]), SHIRT, "matte", .02, .28, .40, 40)
    rows, gap, V, e = [.43, .50, .66, .86, 1.01, 1.10], [.285, .235, .215, .20, .165, .15], [], .035
    for z, g in zip(rows, gap):
        w, f, b, c = (tf(z, i) for i in (1, 2, 3, 4)); w += e; f += e; b += e; P = [(g, -f), (w - c * .9, -f), (w, -f + c), (w, b - c), (w - c, b), (0, b)]
        P = [(x, y, z + q) for (x, y), q in zip(P, [-.085, -.035, 0, 0, 0, 0] if z == rows[0] else [0] * 6)]; V += P + [(-x, y, q) for x, y, q in P[:-1][::-1]]
    v = make(V, [(j * 11 + i, j * 11 + i + 1, (j + 1) * 11 + i + 1, (j + 1) * 11 + i) for j in range(5) for i in range(10)], smooth_shade=False)
    modify(v, "SOLIDIFY", thickness=.055, offset=1 if v.data.polygons[0].normal.y < 0 else -1); vv = [tuple(x.co) for x in v.data.vertices]; ff = [tuple(p.vertices) for p in v.data.polygons]; bpy.data.objects.remove(v)
    vest = carve(vv, ff, "#5f2f19", "leather", .018, .40, .40, 36, soft=(16, 50))
    for z in (.60, .74, .88):
        p, n = onto(shirt)((0, -3, z), (0, 1, 0)); stud(p, n, .034, .024, "#f3dfb8", "matte")
    bs = lambda z, e: cham(tf(z, 1) + e, tf(z, 2) + e, tf(z, 3) + e, z, tf(z, 4)); chunk(*loft([bs(.405, .030), bs(.445, .045), bs(.515, .040), bs(.545, .020)]), "#3d1d0d", "leather", .012, .42, .2, 40)
    by = -tf(.48, 2) - .075; q = lambda x, z: [(-x, -z), (x, -z), (x, z), (-x, z)]
    hew(*slab(q(.105, .070), .05, by, .475), "#b9bcc8", "iron", .012, .6, .35, seg=3); chunk(*slab(q(.058, .030), .02, by - .022, .475), "#3d1d0d", "leather", 0, 0, 0, levels=0)
    chunk(*loft([cham(.345, .27, .24, .285, .10), cham(.385, .34, .29, .37, .12), cham(.41, .37, .30, .455, .13)]), DENIM, "matte", .016, .3, .2, 25)
    p, n = onto(vest)((.315, -3, .845), (0, 1, 0)); r = lambda i: .115 if i % 2 == 0 else .052                # badge
    st = [(r(i) * math.sin(TAU * i / 10), r(i) * math.cos(TAU * i / 10)) for i in range(10)]
    b = hew([(x, .015, z) for x, z in st] + [(x, -.012, z) for x, z in st] + [(0, -.052, 0)], [tuple(range(10))] + [(i, (i + 1) % 10, 10 + (i + 1) % 10, 10 + i) for i in range(10)] + [(10 + i, 10 + (i + 1) % 10, 20) for i in range(10)], "#ffcb45", "metal", .004, .25, .1, 20, seg=1)
    b.data.transform(n.to_track_quat("-Y", "Z").to_matrix().to_4x4() @ Euler((0, math.radians(10), 0)).to_matrix().to_4x4()); xf(b, tuple(p + n * .012))


def neck_ring(col, m="matte"):
    r = lambda r, z: [(math.cos(a) * r, math.sin(a) * r * .92 - .03, z + .02 * math.sin(a)) for a in (TAU * (i + .5) / 10 for i in range(10))]
    chunk(*loft([r(.24, RR - .06), r(.345, RR - .055), r(.325, RR + .045), r(.24, RR + .075)], closed=True), col, m, .012, .4, .35, 30)


def neckerchief(col, m="matte"):
    neck_ring(col, m); y = -.40
    V = [(-.27, -.33, RR), (0, y - .05, RR + .01), (.27, -.33, RR), (-.17, y - .055, .94), (.02, y - .135, .93), (.185, y - .05, .95), (.035, y - .150, .735)]; F = [(0, 3, 4, 1), (1, 4, 5, 2), (3, 6, 4), (4, 6, 5)]
    k = make(V, F, smooth_shade=False); modify(k, "SOLIDIFY", thickness=.04, offset=-1 if k.data.polygons[0].normal.y < 0 else 1); vv = [tuple(x.co) for x in k.data.vertices]; ff = [tuple(p.vertices) for p in k.data.polygons]; bpy.data.objects.remove(k)
    return chunk(vv, ff, col, m, .010, .4, .4, 20)


def scarf(): neckerchief("#d4301f")


ARM = {"L": (Vector((.33, 0, .97)), Vector((.655, .04, .80)), Vector((.845, -.22, .60))), "R": (Vector((-.33, 0, .97)), Vector((-.61, .06, .75)), Vector((-.70, -.13, .475)))}


def hand(s, spread, curl):
    n = len(ALL)
    chunk(*loft([[(x * w, y * d, z) for x, y in ((-1, -.55), (-.6, -1), (.6, -1), (1, -.55), (1, .55), (.6, 1), (-.6, 1), (-1, .55))] for z, w, d in ((.05, .070, .055), (-.03, .092, .066), (-.13, .118, .062), (-.165, .108, .050))]), SK, "skin", .012, .35, .15, 25)
    for x, l, a in ((-.078, .125, -spread), (0, .150, 0), (.078, .125, spread)):
        t = math.radians(a); k = lambda u, c: (x + math.sin(t) * l * u, -c, -.145 - l * u * math.cos(t)); chunk(*limb([k(0, 0), k(.5, curl * .3), k(1.0, curl)], [.043, .043, .031], 6), SK, "skin", .010, .35, .25, 30)
    chunk(*limb([(-.06, -.01, -.045), (-.150, -.035, -.080), (-.185, -.06, -.155)], [.050, .046, .032], 6), SK, "skin", .010, .35, .25, 30)
    if s > 0:
        for q in ALL[n:]: xf(q, scale=(-1, 1, 1))
    return ALL[n:]


def arm_up(n):
    a, el, _ = ARM[n]; s = 1 if n == "L" else -1
    chunk(*limb([a + Vector((-s * .06, 0, .02)), a + Vector((s * .08, 0, -.01)), el], [.150, .150, .115], 7), SHIRT, "matte", .014, .3, .30, 25)


def arm_lo(n):
    _, el, wr = ARM[n]; s = 1 if n == "L" else -1; d = (wr - el).normalized()
    chunk(*limb([el + (el - wr) * .18, el + (wr - el) * .25, wr], [.108, .135, .118], 7), SHIRT, "matte", .014, .3, .35, 25)
    chunk(*limb([wr - d * .075, wr - d * .06, wr + d * .055, wr + d * .062], [.130, .160, .150, .118], 7), "#5fa3cf", "matte", .012, .4, .3, 40)
    q = (-d).to_track_quat("Z", "Y").to_matrix().to_4x4()
    for o in hand(s, *((20, .02) if s > 0 else (13, .06))): xf(o, rot=(0, 0, -12 if s > 0 else 40), scale=1.12); o.data.transform(q); xf(o, tuple(wr + d * .10))


def leg_up(n):
    s = 1 if n == "L" else -1; q = lambda x, w, f, b, z: cham(w, f, b, z, w * .42, dx=s * x)
    chunk(*loft([q(.225, .148, .150, .15, .00), q(.205, .158, .180, .16, .18), q(.200, .165, .19, .18, .38)]), DENIM, "matte", .014, .3, .35, 25)


def leg_lo(n):
    s = 1 if n == "L" else -1; k = len(ALL); col = "#6b3416"
    sh = [cham(.150, .155, .150, -.10, .06), cham(.150, .150, .150, .06, .06), cham(.180, .180, .175, .17, .075), [(x, y, .235 + .055 * (abs(x) > .1) - .02 * (y < -.1)) for x, y, z in cham(.190, .19, .185, 0, .08)]]
    carve(*loft(sh), col, "leather", .016, .45, .35, 25, soft=(16, 50))
    P = lambda y, w, h: [(-w, y, -.145), (w, y, -.145), (w * .98, y, -.145 + h * .50), (w * .52, y, -.145 + h), (-w * .52, y, -.145 + h), (-w * .98, y, -.145 + h * .50)]
    carve(*loft([P(.13, .135, .20), P(-.06, .155, .24), P(-.20, .165, .185), P(-.33, .125, .13), P(-.42, .055, .075)]), "#7b401d", "leather", .014, .45, .35, 22, soft=(24, 60))
    q = lambda y, w: [(-w, y, -.185), (w, y, -.185), (w, y, -.140), (-w, y, -.140)]; chunk(*loft([q(.13, .14), q(-.06, .165), q(-.21, .175), q(-.34, .135), q(-.44, .06)]), "#24120b", "matte", .008, .4, 0)
    chunk(*loft([[(x, y, z) for x, y in ((-.12, .15), (.12, .15), (.125, -.02), (-.125, -.02))] for z in (-.245, -.18)]), "#24120b", "matte", .010, .4, 0)
    for o in ALL[k:]: xf(o, rot=(5 if s > 0 else 13, 0, 20 * s)); xf(o, (s * .245, 0, -.095 + (.025 if s > 0 else 0)))


def cowboy():
    j = (0, 0, NECK); o = [group("head", head, j), group("hat", hat, (0, .01, HAT)), group("moustache", moustache, (0, -.40, MZ)), group("mouth", mouth, (0, -.40, ZM)), group("smile", smile, (0, -.40, ZM)), group("torso", torso, j), group("scarf", scarf, (0, 0, RR))]
    for s, n in SIDES:
        c = tuple(EYES[n][1])
        o += [group("eye" + n, lambda: eyeball(n), c), group("ko" + n, lambda: squeezed(n), c), group("brow" + n, lambda: brow(n), (s * .19, face(HZ + .4), HZ + .43))]
        for k, f in (("pupil", pupil), ("lid", lid)):
            q = group(k + n, lambda: f(n)); xf(q, c); q["piv"] = c; o.append(q)
        o += [group("armUp" + n, lambda: arm_up(n), tuple(ARM[n][0])), group("armLo" + n, lambda: arm_lo(n), tuple(ARM[n][1])), group("legUp" + n, lambda: leg_up(n), (s * .20, 0, .36)), group("legLo" + n, lambda: leg_lo(n), (s * .225, 0, .10))]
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
