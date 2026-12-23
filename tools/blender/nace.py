"""Poglavar Nace, the hat robber: five stolen hats, a hat box and Cmok the bulldog.  python nace.py out.glb
Feet at 0, everybody faces -Y.  The numbers of the drawing are kept: px() and pz() turn them into units."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import carved
from carved import *

COAT, VEST, BRASS, FUR, SKIN, NOSE, GING, TROU, CREAM, RED, GLOVE = "#1f7355", "#17566a", "#f0b338", "#dcc8a4", "#e09c80", "#d97c64", "#c0602a", "#2a3f52", "#f3e6c8", "#c23b2e", "#c9843f"
DARK, TEAL, MOUTH, LINE = "#3a2230", "#1f7f7c", "#4a0f1c", "#22101f"
K = .0033
SIDES = ((1, "L"), (-1, "R"))
LIGHT = A((-.52, -.42, .74))
HB, HY, SQ = 1.80, -.13, .93                                         # chin, middle of the head
hz = lambda y: HB + (y - 530) * K                           # height on the head from the drawing


FLOW = carved.flow
FIRM = dict(soft=(14, 52))                                  # planes stay readable, only the facets melt


def chunk(V, F, col, m="matte", bev=.014, hi=.32, grad=.42, ang=38, shade=False, levels=None, **fl):
    """carved.chunk, but a colour marked `flow` follows the smooth normal of every corner instead of the flat face:
    neighbouring faces then share their corner colours, so the paint flows and the mesh can be welded and simplified.
    fl: soft=(melts, stays), keep=, tries= for carved.flow, where a part needs firmer edges"""
    paint = getattr(col, "flow", False); carved.flow = lambda o, lv: FLOW(o, lv, **fl)
    try: o = carved.chunk(V, F, "#808080" if paint else col, m, bev, hi, grad, ang, shade, levels)
    finally: carved.flow = FLOW
    if not paint: return o
    me = o.data; n = len(me.loops); at = me.color_attributes["Col"]
    C = np.empty(n * 4, np.float32); at.data.foreach_get("color", C); C = C.reshape(-1, 4); g = A(rgb("#808080")); g2 = np.minimum(g * 1.9 + .05, 1)
    # undo the grey: C = shaded + (light - shaded) * k, shaded = g * (1 - t + SHADE * 2 t); two channels give t and k
    q = 2 * SHADE - 1; a0, a1 = C[:, 0] / g[0], C[:, 2] / g[2]; L = g2[0] / g[0]
    # a = (1 + q t)(1 - k) + L k  ->  with u = t (1 - k):  a = 1 + (L - 1) k + q u
    u = (a0 - a1) / (q[0] - q[2]); k = np.clip((a0 - 1 - q[0] * u) / (L - 1), 0, 1); u = np.clip(u, 0, 1)
    ix = np.empty(n, np.int32); me.loops.foreach_get("vertex_index", ix); nn = np.empty(n * 3, np.float32); me.corner_normals.foreach_get("vector", nn)
    nn = np.round(nn.reshape(-1, 3), 3); co = coords(o); memo = {}; b = np.empty((n, 3))
    for p in me.polygons:
        f = col(A(p.center), A(p.normal)) if paint == "face" else col   # which paint: per face, so borders stay hard
        for i in p.loop_indices:
            key = (id(f), ix[i], *nn[i])
            if key not in memo: memo[key] = f(co[ix[i]], nn[i])
            b[i] = memo[key]
    c = b * (1 - k[:, None] + q * u[:, None]) + np.minimum(b * 1.9 + .05, 1) * k[:, None]
    C[:, :3] = c; at.data.foreach_set("color", np.clip(C, 0, 1).ravel())
    return o


def dense(R, m=3):
    """more rings between the drawn ones, monotone: no overshoot, so no dents or bumps"""
    R = A(R, float); n = len(R); t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=2).mean(1))]); h = np.diff(t)[:, None, None]; d = np.diff(R, axis=0) / h
    g = np.zeros_like(R); g[0], g[-1] = d[0], d[-1]; a, b = d[:-1], d[1:]; w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]
    with np.errstate(all="ignore"): g[1:-1] = np.where(a * b > 0, (w1 + w2) / (w1 / a + w2 / b), 0)
    o = []
    for i in range(n - 1):
        for k in range(m):
            u = k / m; H = h[i]; o.append((1 + 2 * u) * (1 - u) ** 2 * R[i] + u * (1 - u) ** 2 * H * g[i] + u * u * (3 - 2 * u) * R[i + 1] + u * u * (u - 1) * H * g[i + 1])
    return [[tuple(p) for p in q] for q in o + [R[-1]]]


def flowing(f, how=True):
    f.flow = how; return f


def noseq(w, f, b, z, c, m=5):
    """box section with corners cut in an arc: still a carved nose with a front, sides and an underside, ready made without subdivision"""
    o = []
    for sx, sy in ((1, -1), (1, 1), (-1, 1), (-1, -1)):
        y = f if sy < 0 else b; e = min(1.7 * c, w * .92, y * .92); q = []
        for t in np.linspace(0, 1, m): q.append((w - e * (1 - t) ** 2, y - e * t * t))
        o += [(sx * u, sy * v, z) for u, v in (q if sx * sy < 0 else q[::-1])]
    return o


def fac(c, k=.30, hot="#ffeec0", cold="#24103c"):
    """painted planes: light from the upper left, deep shadow on the lower right"""
    c, h, d = A(rgb(c)), A(rgb(hot)), A(rgb(cold))
    def f(p, n):
        t = float(np.dot(n, LIGHT)); return c + ((h if t > 0 else d) - c) * min(1, abs(t) * k * (1.0 if t > 0 else 1.5))
    return flowing(f)


green = lambda c, k=.26: fac(c, k, "#8fe0b4", "#06102c")
teal = lambda c, k=.26: fac(c, k, "#9fe0e6", "#08102e")
rg = lambda n, r, z, y=0, sq=1.0, a0=.5: [(math.cos(TAU * (i + a0) / n) * r, y + math.sin(TAU * (i + a0) / n) * r * sq, z) for i in range(n)]


def bs(w, f, b, z, dz=(0,) * 6, y=0):
    """body section with a ridge down the front: 11 points"""
    P = [(0, -f), (.45 * w, -.94 * f), (.86 * w, -.62 * f), (w, -.10 * f), (.90 * w, .6 * b), (.5 * w, b)]; P = [(x, q + y, z + e) for (x, q), e in zip(P, dz)]
    return P + [(-x, q, h) for x, q, h in P[1:][::-1]]


def stud(x, y, z, r=.036, d=.05, c=BRASS):
    chunk(*limb([(x, y + d * .4, z), (x, y - d * .8, z)], [r, r * .62], 9, up=(0, 0, 1)), fac(c, .5), "silk", 0, 0, .15, levels=0)


def beads(P, r=.017, gap=.045, c=BRASS):
    """a chain: small faceted links"""
    P = catmull(P, 12); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); m = max(2, int(L[-1] / gap)); s = np.linspace(0, L[-1], m + 1)
    P = [A([np.interp(t, L, P[:, i]) for i in range(3)]) for t in s]
    for i in range(m):
        d = (P[i + 1] - P[i]) * .58; c0 = (P[i] + P[i + 1]) / 2; q = r * (1.15 if i % 2 else .9); chunk(*limb([c0 - d, c0 - d * .5, c0 + d * .5, c0 + d], [q * .35, q, q, q * .35], 5, up=(.3, .9, .2)), c if i % 2 else mix(rgb(c), rgb("#8a5a14"), .55), "silk", 0, 0, 0, levels=0)


def sign(ch, size, thick=.04):
    """a tile whose letter is only a flat face: the sides of the letter are never seen"""
    n = len(ALL); tile(ch, size, thick); o = ALL[-1]; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.y > -.5], context="FACES"); bm.to_mesh(o.data); bm.free()
    return ALL[n:]


def puff(poly, spine, front, back, k=.52, y=0.0):
    """jagged outline swelling to a carved ridge at the front and at the back; poly and spine are (x, z)"""
    def near(p):
        best = None
        for a, b in zip(spine, spine[1:]):
            a, b = A(a, float), A(b, float); t = np.clip(np.dot(p - a, b - a) / np.dot(b - a, b - a), 0, 1); q = a + (b - a) * t; d = np.linalg.norm(p - q)
            if best is None or d < best[0]: best = (d, q)
        return best[1]
    P = [A(p, float) for p in poly]; I = [p + (near(p) - p) * k for p in P]; n = len(P)
    V = [(p[0], y + back * .3, p[1]) for p in P] + [(p[0], y - front, p[1]) for p in I] + [(p[0], y + back, p[1]) for p in I]
    F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [((i + 1) % n, i, 2 * n + i, 2 * n + (i + 1) % n) for i in range(n)] + [tuple(range(n, 2 * n)), tuple(range(2 * n, 3 * n))[::-1]]
    return V, F


# ------------------------------------------------------------------ body
def legs():
    for s, _ in SIDES:
        k = len(ALL)
        chunk(*loft([cham(w, f, b, z, .09) for w, f, b, z in ((.215, .22, .22, .20), (.235, .24, .24, .50), (.26, .28, .26, .80))]), lambda c, n, s=s: rgb("#4f6c7c") if n[1] < -.6 and abs(c[0]) < .03 else rgb(TROU), "matte", .014, .4, .3, 25, levels=1)
        for x in (.0,): chunk(*slab([(x - .012, .24), (x + .012, .24), (x + .012, .62), (x - .012, .62)], .02, -.235), "#5f7f8e", "matte", 0, 0, .3, levels=0)
        P = lambda y, w, h, z0=.035: [(-w, y, z0), (w, y, z0), (w * .95, y, z0 + h * .55), (w * .5, y, z0 + h), (-w * .5, y, z0 + h), (-w * .95, y, z0 + h * .55)]
        chunk(*loft([P(.25, .19, .16), P(.02, .22, .24), P(-.26, .21, .16), P(-.46, .15, .10), P(-.56, .06, .055)]), fac(DARK, .30), "leather", .012, .6, .3, 22)
        chunk(*slab([(-.205, 0), (.205, 0), (.195, .042), (-.195, .042)], .50, -.02), "#8a5a3c", "matte", .008, .4, 0, levels=1)
        chunk(*loft([cham(w, f, b, z, .09) for w, f, b, z in ((.235, .34, .25, .10), (.235, .28, .25, .17), (.225, .245, .235, .30))]), fac(CREAM, .25), "matte", .012, .5, .25, 22)
        for z in (.17, .245): stud(s * .13, -.27 + (z - .17) * .3, z, .018, .03)
        for o in ALL[k:]: xf(o, rot=(0, 0, s * 26)); xf(o, (s * .31, 0, 0))


VR = [(.62, .58, .52, .36), (.88, .74, .66, .42), (1.30, .73, .66, .42), (1.62, .61, .55, .38), (1.95, .42, .40, .34)]
CR = [(2.05, .50, .24, .36, .20, .30), (1.93, .80, .34, .42, .30, .42), (1.60, .90, .42, .48, .53, .48), (1.29, .93, .44, .50, .66, .43), (.86, .96, .46, .52, .68, .42), (.50, 1.02, .46, .56, .62, .44), (.24, 1.09, .48, .60, .70, .48)]
FZ = lambda x, z: -float(np.interp(z, [.6, .88, 1.3, 1.62, 1.95, 2.1], [.52, .66, .66, .55, .42, .30])) * math.sqrt(max(.02, 1 - (x / 1.06) ** 2))


def body():
    vest = chunk(*loft([bs(.40, .40, .3, .60, (-.04, -.12, .0, .06, 0, 0))] + [bs(w, f, b, z, (0, -.10, .02, .06, 0, 0) if i == 0 else (0,) * 6) for i, (z, w, f, b) in enumerate(VR)]), teal(VEST, .40), "matte", .016, .35, .40, 22)
    bm = bmesh.new(); bm.from_mesh(vest.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y > .12], context="FACES"); bm.to_mesh(vest.data); bm.free()   # its back is inside the coat
    hit = onto(vest); at = lambda x, z: (hit((x, -3, z), (0, 1, 0))[0] or Vector((x, -.4, z))).y
    for z in (.70, .84, 1.36, 1.55): stud(0, at(0, z), z)
    w = Vector((0, at(0, 1.03) - .03, 1.03))                 # watch and chain
    chunk(*limb([w + Vector((0, h, 0)) for h in (.06, .0, -.007, -.012)], [.090, .090, .086, .075], 24, up=(0, 0, 1)), fac(BRASS, .5), "silk", .006, .6, .1, 30, levels=0)
    chunk([(w.x + math.cos(TAU * i / 24) * .057, w.y - .016, w.z + math.sin(TAU * i / 24) * .057) for i in range(24)], [tuple(range(24))], "#fff3d0", "eye", 0, 0, 0, levels=0)   # only a face: no rim, no outline cracks
    if ALL[-1].data.polygons[0].normal.y > 0: ALL[-1].data.flip_normals()
    for P in ([(-.006, -.005), (.007, -.005), (.007, .038), (-.006, .038)], [(-.004, .006), (.006, -.006), (.034, -.022), (.030, -.012)]): chunk(*slab(P, .008, w.y - .022, w.z), LINE, "matte", 0, 0, 0)
    for s, _ in SIDES:
        P = [(s * .012, 1.24), (s * .10, 1.13), (s * .24, 1.02), (s * .38, .985)]; beads([(x, at(x, z) - .022, z) for x, z in P], .020, .046)
        Q = [(s * .27, .955), (s * .50, .985), (s * .505, 1.055), (s * .27, 1.025)]; y = [at(x, z) for x, z in Q]
        chunk([(x, h - .022, z) for (x, z), h in zip(Q, y)] + [(x, h + .03, z) for (x, z), h in zip(Q, y)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], "#113f50", "matte", .008, .9, 0, levels=1)
    V = []                                                  # huge coat, open in front, ragged hem
    for j, (z, w, f, b, g, gf) in enumerate(CR):
        P = [(g, -gf), (.84 * w, -.80 * f), (w, -.12 * f), (.92 * w, .6 * b), (.5 * w, b), (0, 1.03 * b)]
        d = [.10, -.06, .07, -.05, .07, -.03] if j == len(CR) - 1 else [0] * 6; P = [(x, y, z + e) for (x, y), e in zip(P, d)]
        V += P + [(-x, y, q) for x, y, q in P[:-1][::-1]]
    n = 11; F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(CR) - 1) for i in range(n - 1)]
    k = make(V, F, smooth_shade=False); modify(k, "SOLIDIFY", thickness=.055, offset=1 if k.data.polygons[0].normal.y < 0 else -1); vv = [tuple(x.co) for x in k.data.vertices]; ff = [tuple(p.vertices) for p in k.data.polygons]; bpy.data.objects.remove(k)
    lining = A(rgb("#12333a")); inner = lambda c, n: lining; out = green(COAT, .32)
    coat = chunk(vv, ff, flowing(lambda c, n: inner if n[1] > .2 and c[1] < .1 or n[1] < -.2 and c[1] > .1 else out, "face"), "matte", .016, .55, .34, 22)
    hit2 = onto(coat)
    for s, _ in SIDES:
        for z in (1.16, .96, .76): p = hit2((s * .77, -3, z), (0, 1, 0))[0]; stud(p.x, p.y, z, .044)
    # cravat
    chunk(*loft([[(x * k, y0 - .05 * (abs(x) < .1), z) for x in (-.2, -.07, .07, .2)] + [(x * k, y0 + .12, z) for x in (.2, -.2)] for z, k, y0 in ((1.95, 1.0, -.44), (1.68, .84, -.585), (1.57, .52, -.63), (1.51, .10, -.635))]), fac(BRASS, .30), "silk", .010, .5, .25, 22)
    for s, _ in SIDES: collar(s)


def collar(s):
    """fur that runs from the back of the neck over the shoulders into two points"""
    X = .0030; T = lambda y: y * K
    sec = [((0, .40, 2.16), (0, .66, 2.02)), ((.20, .36, 2.18), (.36, .70, 1.90)), ((.30, .24, 2.20), (.62, .52, 2.02)), ((.32, .08, 2.22), (.88, .30, 1.94)), ((.30, -.06, 2.21), (.86, .04, 2.08)), ((.26, -.18, 2.14), (.94, -.12, 1.98))]
    for a, b in (((66, 604), (270, 612)), ((64, 562), (304, 580)), ((70, 534), (266, 556)), ((92, 512), (290, 520)), ((104, 480), (246, 506)), ((126, 460), (264, 466)), ((140, 430), (214, 462)), ((150, 410), (222, 412)), ((158, 396), (184, 418)), ((160, 384), (170, 376))):
        q = lambda p: (p[0] * X, FZ(p[0] * X, T(p[1])) - .015, T(p[1])); sec.append((q(a), q(b)))
    R = []
    for i, (a, b) in enumerate(sec):
        a, b = A(a, float), A(b, float); up = A((0, .25, 1.0)) if i < 5 else A((.12, -1.0, .25)) if i > 6 else A((.1, -.6, .8)); up = up / np.linalg.norm(up); h = .16 if i < len(sec) - 2 else .10 if i < len(sec) - 1 else .03
        r = [a - up * .04, a + up * h * .75, a + (b - a) * .45 + up * h, b + up * h * .25, a + (b - a) * .6 - up * .06]; R.append([(s * p[0], p[1], p[2]) for p in r])
    fur = onto(chunk(*loft(R), fac(FUR, .32, "#fff6dc", "#3a2440"), "matte", .012, .6, .18, 20, **FIRM)); at = lambda x, z: ((fur((x, -3, z), (0, 1, 0))[0] or Vector((x, y + .012, z))).y - .010)
    for i in (7, 9, 11):                                    # small notches in the fur
        a, b = A(R[i][2]), A(R[i][3]); m = a + (b - a) * .30; x, y, z = m; y -= .012
        for d in (-1, 1): chunk([(a, at(a, h), h) for a, h in ((x - s * .018, z), (x - s * .032, z), (x + s * .008, z + d * .052), (x + s * .020, z + d * .048))], [(0, 1, 2, 3)], "#8d7768", "matte", 0, 0, 0, levels=0)


# ------------------------------------------------------------------ head
def hs(w, f, b, z, e=.0):
    P = [(.36 * w, -f), (.80 * w, -.80 * f), (w, -.22 * f), (w * .98, .42 * b), (.6 * w, b)]; P = [(x, y + HY, z) for x, y in P]
    return P + [(-x, y, q) for x, y, q in P[::-1]]


SKULL = [(590, .47, .42, .34), (660, .545, .46, .42), (740, .485, .455, .44), (800, .425, .45, .44), (860, .400, .43, .43), (912, .345, .37, .38), (944, .225, .24, .25), (954, .09, .10, .10)]
JAW = [(530, .30, .47, .20), (550, .42, .59, .25), (606, .505, .635, .28), (660, .465, .60, .28), (684, .36, .50, .2)]
FACE = {}


def head():
    skin = fac(SKIN, .40, "#fff0d8", "#6a1a40")
    chunk(*loft([cham(.27, .34, .24, z, .1) for z in (1.72, 2.02)]), "#b97c60", "skin", .01, .2, .2, levels=1)
    sk = chunk(*loft([hs(w, f, b, hz(y)) for y, w, f, b in SKULL]), skin, "skin", .014, .35, .22, 18, **FIRM)
    jw = chunk(*loft([hs(w, f, b, hz(y)) for y, w, f, b in JAW]), skin, "skin", .014, .4, .32, 18, **FIRM)
    a, b = onto(sk), onto(jw); FACE["y"] = lambda x, z: min([p.y for p in (g((x, -3, z), (0, 1, 0))[0] for g in (a, b)) if p] or [HY - .2])
    chunk(*slab([(-.010, hz(546)), (.010, hz(546)), (.010, hz(576)), (-.010, hz(576))], .02, FACE["y"](0, hz(570)) - .004), "#9a5a50", "skin", 0, 0, 0)
    n = lambda y, w, f, c: noseq(w, f - HY, .1, hz(y), c)    # the big nose
    chunk(*loft(dense([n(690, .06, .74, .03), n(702, .165, .84, .07), n(730, .225, .86, .10), n(752, .125, .76, .05), n(800, .070, .60, .03)], 5)), fac(NOSE, .42, "#ffd8b8", "#4a1030"), "skin", .012, .45, .2, 18, levels=0)
    locks = fac("#c4642c", .42, "#ffd08a", "#4a1030")
    for s, _ in SIDES:
        k = len(ALL); E = [(.0, -.17), (.10, -.18), (.20, -.02), (.235, .10), (.19, .185), (.09, .20), (.0, .08)]
        chunk(*slab([(s * x, z) for x, z in E], .13), skin, "skin", .014, .4, .2); chunk(*slab([(s * (.03 + x * .66), .01 + z * .60) for x, z in E], .04, -.055), "#b0655a", "skin", 0, 0, .2, levels=1)
        for o in ALL[k:]: xf(o, rot=(0, 0, s * 20)); xf(o, (s * .39, HY + .03, hz(792)))
        W = [(116, 808), (140, 796), (152, 752), (184, 738), (176, 714), (226, 692), (206, 666), (256, 626), (214, 614), (230, 568), (184, 580), (160, 540), (138, 578), (116, 600), (104, 650), (118, 690), (108, 744)]
        P = [((x - 116) * K, (y - 660) * K) for x, y in W]; C = [((x - 116) * K, (y - 660) * K) for x, y in ((130, 780), (142, 700), (166, 640), (160, 596))]
        if s < 0: P, C = [(-x, z) for x, z in P][::-1], [(-x, z) for x, z in C]
        else: P = P
        o = chunk(*puff(P, C, .13, .16, .50), locks, "matte", .012, .55, .28, 18, **FIRM); xf(o, rot=(0, 0, s * 17), scale=(1.22, 1, 1.03)); xf(o, (s * .40, HY - .30, hz(662)))
    for P, r in (([(-.005, 0, 950), (-.05, -.01, 976), (-.01, -.02, 1000), (.055, -.01, 990), (.06, 0, 972)], [.020, .019, .018, .015, .010]), ([(.045, .03, 946), (.075, .03, 966), (.13, .03, 972)], [.016, .014, .008])):
        Q = catmull([(x, HY + y, hz(z)) for x, y, z in P], 5); chunk(*limb(list(Q), np.interp(np.linspace(0, 1, len(Q)), np.linspace(0, 1, len(r)), r), 8, up=(.1, 1, 0)), LINE, "matte", 0, 0, 0, levels=0)   # the one curl


def strip(xs, top, bot, lift, col, m="matte", bev=.005, hi=.4, back=.05, ys=None, levels=2):
    """solid that follows the face: xs with the heights of its upper and lower edge"""
    y = [min(FACE["y"](x, a), FACE["y"](x, b)) - lift for x, a, b in zip(xs, top, bot)] if ys is None else [np.interp(x, *ys) - lift for x in xs]
    R = [[(x, q, b), (x, q, a), (x, q + back + lift, a), (x, q + back + lift, b)] for x, a, b, q in zip(xs, top, bot, y)]
    chunk(*loft(R), col, m, bev, hi, 0, 30, levels=levels)


MX = [-.35, -.20, -.07, .07, .20, .33, .40]                 # mouth follows the jaw


def mouth_y():
    return MX, [min(FACE["y"](x, hz(h)) for h in (606, 626, 646, 658)) for x in MX]


def grin():
    Y = mouth_y(); up = lambda x: float(np.interp(x, [-.35, -.20, .13, .38], [hz(664), hz(653), hz(653), hz(690)])); lo = lambda x: float(np.interp(x, [-.35, -.29, -.17, .17, .30, .40], [hz(656), hz(626), hz(607), hz(605), hz(622), hz(672)]))
    xs = [-.36, -.29, -.17, -.07, .07, .17, .30, .39]; strip(xs, [up(x) + .012 for x in xs], [lo(x) - .010 for x in xs], .012, MOUTH, "matte", .008, .2, .05, Y)
    e = [-.325, -.225, -.125, -.025, .075, .175, .275, .368]
    for a, b in zip(e, e[1:]):
        g = .006; q = [a + g, b - g]; t = [up(x) - .010 for x in q]; w = [max(lo(x) + .012, up(x) - .098) for x in q]; strip(q, t, w, .034, "#fff2d8", "eye", .006, .5, .04, Y, levels=1)


def gasp():
    Y = mouth_y(); out = [(-.29, 612, 574), (-.19, 662, 552), (.0, 666, 550), (.19, 662, 552), (.29, 612, 574)]
    strip([x for x, _, _ in out], [hz(a) for _, a, _ in out], [hz(b) for _, _, b in out], .014, MOUTH, "matte", .010, .2, .05, Y)
    xs = [-.175, 0, .175]; strip(xs, [hz(658), hz(661), hz(658)], [hz(645), hz(647), hz(645)], .034, "#fff2d8", "eye", .005, .5, .04, Y)
    xs = [-.17, -.09, 0, .09, .17]; strip(xs, [hz(h) for h in (570, 584, 580, 584, 570)], [hz(557)] * 5, .036, "#d0565c", "skin", .008, .4, .04, Y)


EZ, EX = hz(768), .222
eye_y = lambda: FACE["y"](.15, EZ)


def eyes_mad():
    y = eye_y(); q = lambda P, d, yy, c, m, b=.0: chunk(*slab([(x * K, (z - 768) * K) for x, z in P], d, yy, EZ), c, m, b, .4, 0, levels=1)
    q([(-106, 790), (-36, 776), (-40, 748), (-94, 750)], .10, y + .034, LINE, "matte", .004); q([(-99, 783), (-43, 771), (-46, 755), (-88, 757)], .10, y + .024, "#f2d68c", "glow"); q([(-71, 777), (-54, 773), (-54, 755), (-71, 756)], .03, y - .020, LINE, "matte")
    M = lambda P: [(x + 68, 768 + z) for x, z in P]; y -= .108   # the eye behind the glass
    q(M([(-36, 14), (0, 19), (36, 12), (28, -17), (-26, -18)]), .05, y + .010, LINE, "matte"); q(M([(-30, 9), (0, 13), (30, 7), (23, -12), (-21, -13)]), .05, y, "#f2d68c", "glow"); q(M([(-14, 11), (6, 12), (6, -13), (-14, -13)]), .03, y - .018, LINE, "matte"); q(M([(-10, 7), (-3, 7), (-3, 0), (-10, 0)]), .02, y - .026, "#ffffff", "glow")


def eyes_wide():                                            # beaten
    y = eye_y(); H = [(36, 778), (52, 798), (78, 798), (94, 778), (90, 754), (66, 743), (42, 754)]
    for s, _ in SIDES:
        q = lambda k, d, yy, c, m, b=0: chunk(*slab([(s * (65 + (x - 65) * k) * K, (z - 770) * k * K) for x, z in H], d, yy, hz(770)), c, m, b, .4, 0, soft=(62, 88))
        q(1.22, .12, y + .046, LINE, "matte"); q(1.0, .12, y + .034, "#f2d68c", "glow")
        chunk(*slab([(s * EX * .97 + a * .025, b * .026) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .03, y - .034, hz(769)), LINE, "matte", 0, 0, 0)


BROW = {-1: [(-124, 797, 13), (-104, 811, 15), (-58, 800, 15), (-18, 777, 10)], 1: [(14, 799, 9), (42, 822, 11), (84, 830, 12), (124, 809, 9)]}


def brow(s):
    R = []
    for x, z, h in BROW[s]:
        y = min(FACE["y"](x * K, hz(z)), eye_y()) if abs(x) < 90 else FACE["y"](x * K, hz(z)); x, h, z = x * K, h * K * 1.15, hz(z); d = .085 if s < 0 else .105
        R.append([(x, y + .04, z - h), (x, y - d * .75, z - h * .9), (x, y - d, z + h * .1), (x, y - d * .5, z + h), (x, y + .04, z + h)])
    chunk(*loft(R), fac(GING, .40, "#ffd08a", "#4a1030"), "matte", .010, .6, .2, 22)


def monocle():
    y = eye_y() - .085; r = lambda R, yy: [(EX + R * 1.10 * math.cos(TAU * (i + .5) / 12), yy, EZ + R * 1.10 * math.sin(TAU * (i + .5) / 12)) for i in range(12)]
    chunk(*loft([r(.128, y + .03), r(.168, y + .03), r(.176, y - .012), r(.160, y - .045), r(.130, y - .045), r(.124, y - .012)], closed=True), fac(BRASS, .55, "#fff3c0", "#6a3410"), "silk", 0, 0, .1, levels=1)
    chunk(*loft([r(.132, y + .012), r(.132, y - .006)]), "#6fb0a8", "glow", 0, 0, 0, levels=1)
    g = [(-.115, .03), (-.03, .115), (.035, .115), (-.095, -.045)]; chunk([(EX + a, y - .012, EZ + b) for a, b in g], [(0, 1, 2, 3)], "#b4e4dc", "glow", 0, 0, 0)
    P = [(100, 742), (124, 700), (132, 650), (150, 600), (164, 556)]; d = (0, -.02, -.10, -.18, -.20); beads([(x * K, y - .01 + e, hz(z)) for (x, z), e in zip(P, d)], .019, .044); stud(166 * K, y - .22, hz(546), .036, .03)


# ------------------------------------------------------------------ hats, each built round its own pivot
def hat_tile(ch, size, r, a, z, turn, tilt=0):
    """a letter tucked into the band; a: angle from the front"""
    for o in sign(ch, size): xf(o, rot=(tilt, turn, a)); xf(o, (math.sin(math.radians(a)) * r, -math.cos(math.radians(a)) * r, z))


def bowler(c="#1f6f78", band=BRASS, f=teal, w=28, b=.012, lv=1):
    col = f(c, .36); t = [(0, .16), (0, .415), (.18, .43), (.33, .385), (.445, .26), (.485, .09)]
    chunk(*loft(dense([rg(w, r, z, 0, .96) for z, r in t], 2 if w > 20 else 1)), col, "leather", b, .45, .30, 16, levels=lv)
    chunk(*loft([rg(w, r, z, 0, .96) for r, z in ((.40, .03), (.442, .03), (.450, .155), (.40, .165))], closed=True), fac(band, .3), "silk", 0, 0, .2, levels=1)
    n = w if w > 20 else w + 4
    def br(k, dz):
        P = []
        for i in range(n):
            a = TAU * (i + .5) / n; c_, s_ = math.cos(a), math.sin(a); r = .39 + .215 * k * (1 + .12 * abs(c_)); P.append((c_ * r, s_ * r * .95, dz + .095 * k ** 2 * (.45 + abs(c_) ** 1.5) - .03 * k * (1 - abs(c_)) - (.02 if s_ < 0 else 0) * k))
        return P
    chunk(*loft([br(0, .03), br(.66, .014), br(1.0, .055), br(1.03, .0), br(.70, -.045), br(0, -.03)], closed=True), col, "leather", b * .8, .6, .2, 26, levels=1)


RG = [TAU * (i + .5) / 24 for i in range(24)]


def hat1():
    bowler(); hat_tile("Š", .205, .462, 25, .180, 9)


def hat2():
    cr = lambda r, z, k=0, c=0: [(math.cos(a) * r * (1 - k * max(0, -math.sin(a)) ** 1.5), math.sin(a) * r * .93, z + c * abs(math.cos(a)) ** 1.5) for a in RG]
    def br(k, dz):
        P = []
        for a in RG: c, s = math.cos(a), math.sin(a); side = abs(c) ** 1.7; r = .24 + (.31 + .05 * side) * k; P.append((c * r * (1 - .10 * side * k * k), s * r * .80, .21 * side * k ** 1.8 - .055 * (1 - side) * k ** 1.5 + dz))
        return P
    col = fac("#b0692f", .28, "#ffd8a0", "#3a1030")
    chunk(*loft(dense([cr(.262, -.02), cr(.262, .10), cr(.236, .30), cr(.225, .405, .12, .055), cr(.16, .415, .12, .05), cr(.07, .36, .1, .01)], 2)), fac("#cc8240", .28, "#ffd8a0", "#3a1030"), "leather", .012, .5, .32, 24, levels=1)
    chunk(*loft([br(0, .022), br(.55, .020), br(1, .014), br(1, -.022), br(.55, -.026), br(0, -.026)], closed=True), col, "leather", .010, .6, .25, 28, levels=1)
    chunk(*loft([[(math.cos(a) * q, math.sin(a) * q * .93, z) for a in RG] for q, z in ((.24, .03), (.276, .03), (.272, .105), (.24, .105))], closed=True), RED, "silk", 0, 0, .2, levels=1)
    hat_tile("K", .160, .275, -24, .105, -9)


def hat3():
    col = fac("#efcf80", .30, "#fff6dc", "#5a3010"); n = 24
    chunk(*loft([rg(n, .10, -.012), rg(n, .262, -.01), rg(n, .258, .225), rg(n, .245, .238), rg(n, .10, .240)]), col, "matte", .008, .5, .25, 24, levels=1)
    for a, b, c, r in ((.02, .155, CREAM, .270), (.058, .118, TEAL, .275)): chunk(*loft([rg(n, .24, a), rg(n, r, a), rg(n, r, b), rg(n, .24, b)], closed=True), fac(c, .2), "silk", 0, 0, .1, levels=1)
    chunk(*loft([rg(n, .24, .022), rg(n, .425, .022), rg(n, .430, -.012), rg(n, .24, -.018)], closed=True), col, "matte", .008, .7, .2, 40, levels=1)
    hat_tile("O", .135, .278, -25, .085, -5)


def hat4():
    n = 18; red = fac(RED, .36, "#ffb088", "#3a0c30")
    chunk(*loft(dense([rg(n, .20, .06, 0, .95), rg(n, .205, .115, 0, .95), rg(n, .292, .205, -.01, .95), rg(n, .270, .262, -.01, .95), rg(n, .10, .272, 0, .95)], 2)), red, "matte", .012, .5, .30, 20, levels=1)
    chunk(*loft([rg(n, .205, .0, 0, .95), rg(n, .214, .02, 0, .95), rg(n, .214, .105, 0, .95), rg(n, .19, .11, 0, .95)]), "#352b44", "leather", .008, .6, .2, 30, levels=1)
    V = lambda r, z, dz: [(math.sin(a) * r, -math.cos(a) * r * .95 - .01, z - dz * math.cos(a)) for a in np.radians((-72, -40, 0, 40, 72))]
    chunk(*loft([V(.20, .040, 0), V(.315, .012, .045), V(.315, -.012, .045), V(.20, .010, 0)], closed=True), "#4a3d5c", "leather", .006, .8, .1, 30)
    B = [(-.062, .10), (0, .14), (.062, .10), (.046, .03), (0, .005), (-.046, .03)]; o = chunk(*slab(B, .05, -.222, .035), fac(BRASS, .4), "silk", .008, .1, .2, levels=1)


def hat5():
    n = 20; col = fac("#6a3585", .36, "#d8a8ff", "#14082c")
    chunk(*loft([rg(n, .102, -.01), rg(n, .112, .12), rg(n, .122, .235), rg(n, .05, .240)]), col, "leather", .008, .6, .3, 24, levels=1)
    chunk(*loft([rg(n, .09, .015), rg(n, .113, .015), rg(n, .117, .085), rg(n, .09, .085)], closed=True), BRASS, "silk", 0, 0, .1, levels=1)
    e = lambda r, z: [(x, y, h + .035 * (abs(x) / .2) ** 1.5) for x, y, h in rg(n, r, z)]
    chunk(*loft([e(.09, .018), e(.198, .018), e(.200, -.010), e(.09, -.016)], closed=True), col, "leather", .006, .8, .15, 40, levels=1)


STACK = [("hat1", hat1, (0, HY, hz(872)), (4, -2, 0)), ("hat2", hat2, (.03, HY, hz(872) + .478), (2, 5, 0)), ("hat3", hat3, (-.01, HY - .01, hz(872) + .87), (2, -8, 0)), ("hat4", hat4, (.035, HY, hz(872) + 1.115), (0, 7, 8)), ("hat5", hat5, (.085, HY, hz(872) + 1.375), (2, 14, 0))]


def placed(fn, loc, rot):
    def f():
        k = len(ALL); fn()
        for o in ALL[k:]: xf(o, rot=rot); xf(o, loc)
    return f


# ------------------------------------------------------------------ arms
ARM = {"L": (Vector((.76, .02, 1.88)), Vector((1.06, -.06, 1.40)), Vector((1.085, -.50, 1.13))), "R": (Vector((-.76, .02, 1.88)), Vector((-1.02, -.04, 1.34)), Vector((-.93, -.58, .97)))}


def arm_up(n):
    a, e, _ = ARM[n]; s = 1 if n == "L" else -1
    chunk(*limb([a + Vector((-s * .16, 0, .06)), a + Vector((s * .07, 0, .0)), a + (e - a) * .55 + Vector((s * .035, 0, 0)), e], [.17, .235, .222, .195], 7), green(COAT, .34), "matte", .014, .55, .28, 20)


def arm_lo(n):
    _, e, w = ARM[n]; s = 1 if n == "L" else -1; d = (w - e).normalized()
    chunk(*limb([e - d * .10, e + d * .06, w - d * .02], [.165, .208, .175], 7), green(COAT, .34), "matte", .014, .55, .25, 20)
    down = Vector((0, -.15, -1)).normalized(); c = w + Vector((0, 0, -.03)); m = 12   # fur cuff
    u = Vector((1, 0, 0)); v = down.cross(u); r = random.Random(3 if s > 0 else 8)
    ring = lambda R, h, j: [tuple(c + down * (h + (j if i % 2 else -j) + r.uniform(-.008, .008)) + (u * math.cos(TAU * i / m) + v * math.sin(TAU * i / m)) * (R + (.018 if i % 2 else 0))) for i in range(m)]
    chunk(*loft([ring(.196, -.138, .010), ring(.205, .0, .0), ring(.190, .085, .030), ring(.10, .07, 0)]), fac(FUR, .34, "#fff6dc", "#3a2440"), "matte", .010, .6, .2, 22, levels=1, **FIRM)
    k = len(ALL); g = fac(GLOVE, .32, "#ffe0a0", "#3a1030")  # glove: fist, wrist at the origin, fingers closed towards the viewer
    chunk(*loft([cham(q, f, b, -z, .04) for z, q, f, b in ((-.03, .085, .07, .07), (.05, .135, .085, .085), (.15, .145, .085, .09), (.21, .11, .07, .07))]), g, "leather", .012, .4, .2, 22)
    for i in range(4): x = -.108 + .072 * i; chunk(*limb([(x, -.045, -.055), (x, -.125, -.095), (x, -.135, -.185), (x, -.05, -.235)], [.046, .052, .050, .036], 4, up=(1, 0, 0), roll=math.pi / 4), g, "leather", .007, .5, .2, 24, levels=1)
    chunk(*limb([(-s * .12, -.03, -.03), (-s * .175, -.09, -.09), (-s * .12, -.165, -.145)], [.044, .046, .030], 5), g, "leather", .007, .5, .15, 24)
    h = w + down * .10
    for o in ALL[k:]: xf(o, tuple(h))
    if s > 0:                                               # cane
        x, y, z = h.x + .015, h.y - .03, h.z - .13
        chunk(*limb([(x, y, .0), (x, y, .13)], [.036, .048], 10, up=(0, 1, 0)), fac(BRASS, .4), "silk", .006, .3, .1, levels=0)
        chunk(*limb([(x, y, .11), (x, y, z)], [.034, .040], 10, up=(0, 1, 0)), fac("#7a4426", .4), "wood", 0, 0, .2, levels=0)
        chunk(*limb([(x, y, z - .26), (x, y, z - .20)], [.056, .056], 10, up=(0, 1, 0)), fac(BRASS, .4), "silk", .008, .3, .1, levels=0)
        chunk(*limb([(x - .245, y, z - .035), (x - .19, y, z + .035), (x + .14, y, z + .035), (x + .225, y, z + .02), (x + .262, y, z - .055)], [.040, .058, .058, .056, .030], 6), fac(BRASS, .45), "silk", .008, .6, .1, 20)


# ------------------------------------------------------------------ hat box
BX, BR, BT = Vector((-.93, -.66, 0)), .285, .40


def sack():
    n = 28; sq = .96; at = lambda r, z: [(BX.x + x, BX.y + y, h) for x, y, h in rg(n, r, z, 0, sq, .5)]
    te, cr = fac(TEAL, .3, "#8fe0b4", "#06102c"), fac(CREAM, .3)
    dark = lambda c, nn: A(rgb("#16323c")); st = flowing(lambda c, nn: dark if (c[0] - BX.x) * nn[0] + (c[1] - BX.y) * nn[1] < -.01 or (nn[2] > .5 and c[2] < .2) else (te if int(math.floor(math.atan2(c[1] - BX.y, c[0] - BX.x) / TAU * 14 + 40)) % 2 else cr), "face")
    chunk(*loft([at(BR * .90, .0), at(BR * .97, .03), at(BR, BT), at(BR * .92, BT), at(BR * .88, .10)]), st, "matte", .008, .45, .28, 40, levels=1)
    chunk(*loft([at(BR * .84, .102), at(BR * .84, .112)]), "#ffcf5a", "glow", 0, 0, 0, levels=0)
    for o in sign("H", .20): xf(o, rot=(0, -5, 0)); xf(o, (BX.x, BX.y - BR * sq - .012, .20))


def box_lid():
    n = 28; at = lambda r, z: [(BX.x + x, BX.y + y, h) for x, y, h in rg(n, r, z, 0, .96, .5)]; r = BR + .030
    chunk(*loft([at(r - .008, BT - .055), at(r, BT + .065), at(r * .80, BT + .105), at(r * .2, BT + .110)]), fac(BRASS, .34, "#fff0c0", "#5a2a10"), "matte", .010, .12, .22, 18, soft=(10, 40), levels=1)
    h = (ARM["R"][2].z - .10 - .175) * SQ
    for s in (-1, 1): chunk(*limb([(BX.x + s * .235, BX.y, BT + .07), (BX.x + s * .15, BX.y, BT + .19), (BX.x + s * .005, BX.y, h)], [.026, .024, .024], 5), RED, "silk", 0, 0, .1)


# ------------------------------------------------------------------ Cmok
FAWN, PALE = "#d9995f", "#f8e8cc"
dg = lambda c, k=.32: fac(c, k, "#fff0d0", "#30102c")


def cmok():
    c = dg(FAWN)
    chunk(*loft(dense([cham(w, f, b, z, h) for w, f, b, z, h in ((.33, .16, .40, .06, .12), (.40, .24, .46, .20, .14), (.38, .28, .42, .36, .14), (.30, .24, .28, .52, .11), (.18, .14, .16, .60, .07))], 2)), c, "matte", .014, .45, .35, 20, levels=1, soft=(50, 100)); bm = bmesh.new(); bm.from_mesh(ALL[-1].data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < .075 and f.normal.z < -.9], context="FACES"); bm.to_mesh(ALL[-1].data); bm.free()   # he sits on it
    chunk(*puff([(-.19, .47), (.19, .47), (.17, .24), (.09, .10), (0, .06), (-.09, .10), (-.17, .24)], [(0, .40), (0, .25)], .07, .10, .45, -.25), dg("#ecd2a8", .22), "matte", .012, .5, .25, 20, levels=1)
    for s in (-1, 1):
        chunk(*limb([(s * .27, -.08, .42), (s * .335, -.15, .27), (s * .315, -.17, .13), (s * .305, -.18, .03)], [.12, .135, .10, .095], 6), c, "matte", .012, .5, .3, 20, soft=(62, 100))
        chunk(*loft([cham(w, f, .12, z, .05) for w, f, z in ((.135, .17, .0), (.140, .175, .05), (.095, .09, .115))]), dg(PALE, .22), "matte", .010, .5, .2, 24); xf(ALL[-1], (s * .315, -.20, 0))
        for x in (-.045, .045): chunk(*slab([(x - .008, .0), (x + .008, .0), (x + .008, .062), (x - .008, .062)], .02, -.378, 0, s * .315), "#6b4636", "matte", 0, 0, 0)
        chunk(*limb([(s * .33, .30, .30), (s * .37, .20, .14), (s * .36, .06, .035)], [.13, .14, .07], 9), c, "matte", .012, .5, .3, 20, levels=1, soft=(62, 100))
    chunk(*limb([(0, .42, .20), (.02, .52, .24), (.05, .54, .33)], [.06, .05, .025], 8), c, "matte", .008, .5, .2, levels=1)
    m = 20; ring = lambda R, z, k: [(math.sin(TAU * i / m) * R, -.02 - math.cos(TAU * i / m) * R * .98, z - k * max(0, math.cos(TAU * i / m))) for i in range(m)]
    chunk(*loft([ring(.25, .50, .06), ring(.292, .50, .06), ring(.300, .425, .09), ring(.25, .425, .09)], closed=True), fac("#a8302c", .3), "leather", 0, 0, .2, levels=1)
    for a in (-40, 40): t = math.radians(a); stud(math.sin(t) * .295, -.02 - math.cos(t) * .295, .415, .026, .03)
    for o in sign("Ž", .16, .035): xf(o, rot=(-4, 0, 0)); xf(o, (0, -.425, .255))


DZ = .50                                                    # neck joint of the dog


def cmok_head():
    c, p = dg(FAWN), dg(PALE, .24); y0 = -.12
    sec = lambda w, f, b, z: [(x, y + y0, z) for x, y in ((w * .42, -f), (w * .82, -f * .72), (w, -.1 * f), (w * .8, b), (-w * .8, b), (-w, -.1 * f), (-w * .82, -f * .72), (-w * .42, -f))]
    H = [sec(w, f, b, z) for w, f, b, z in ((.27, .20, .20, .40), (.36, .26, .24, .54), (.375, .27, .25, .64), (.33, .26, .24, .80), (.215, .22, .20, .90), (.10, .12, .1, .915))]
    skull = chunk(*loft(H), c, "matte", .014, .45, .30, 18); hit = onto(skull); at = lambda x, z: hit((x, -3, z), (0, 1, 0))[0].y
    # pale blaze and wrinkle on the brow
    chunk([(x, at(x, z) - .008, z) for x, z in ((-.045, .72), (.045, .72), (.055, .80), (.045, .875), (-.045, .875), (-.055, .80))], [(0, 1, 2, 5), (5, 2, 3, 4)], PALE, "matte", 0, 0, .1)
    for s in (-1, 1): chunk([(x, at(x, z) - .012, z) for x, z in ((0, .800), (s * .075, .822), (s * .150, .790), (s * .150, .806), (s * .075, .840), (0, .816))], [(0, 1, 4, 5), (1, 2, 3, 4)], "#8a5636", "matte", 0, 0, 0)
    # underjaw stands out, two teeth over the lip
    chunk(*loft([[(x, y + y0, z) for x, y in ((w * .5, -f), (w, -f * .8), (w, 0), (-w, 0), (-w, -f * .8), (-w * .5, -f))] for w, f, z in ((.10, .36, .335), (.175, .43, .375), (.205, .455, .455), (.19, .44, .485))]), p, "matte", .010, .5, .25, 22)
    for s in (-1, 1):                                       # heavy lips
        L = [(0, .660), (.15, .672), (.285, .575), (.330, .445), (.285, .345), (.205, .352), (.165, .425), (.085, .462), (0, .462)]; P = [(s * x, z) for x, z in L]; P = P if s > 0 else P[::-1]
        o = chunk(*puff(P, [(0, .565), (s * .20, .50), (s * .25, .42)], .14, .16, .42, -.40), p, "matte", .012, .5, .28, 18, soft=(60, 110), tries=1); xf(o, rot=(0, 0, 0))
        co = coords(o); co[:, 1] += .55 * np.maximum(0, np.abs(co[:, 0]) - .12) ** 1.25; set_coords(o, co)
        on = onto(o)
        for x, z in ((.165, .515), (.225, .490), (.200, .440)): y = on((s * x, -3, z), (0, 1, 0))[0].y; chunk(*limb([(s * x, y + .02, z), (s * x, y - .006, z)], [.013, .013], 8, up=(0, 0, 1)), "#5a3a38", "matte", 0, 0, 0, levels=0)
        chunk(*limb([(s * .108, -.565, .455), (s * .110, -.59, .505), (s * .098, -.585, .568)], [.036, .030, .003], 4), "#fffaf0", "eye", .004, .4, 0, levels=1)
        k = len(ALL); E = [(0, 0), (.12, .085), (.215, .005), (.20, -.125), (.105, -.115)]   # ears
        chunk(*slab([(s * x, z) for x, z in E], .075), dg("#a26a42"), "matte", .012, .6, .2); chunk(*slab([(s * (.045 + x * .62), -.012 + z * .60) for x, z in E], .02, -.040), "#7a4a3a", "matte", 0, 0, 0, levels=1)
        for o in ALL[k:]: xf(o, rot=(0, 0, s * 16)); xf(o, (s * .235, y0 - .02, .845))
        e = lambda P, d, yy, cc, m: chunk(*slab([(s * x, z) for x, z in P], d, yy), cc, m, 0, 0, 0); y = at(.12, .73)
        e([(.092, .765), (.258, .795), (.272, .715), (.19, .672), (.10, .695)], .09, y + .030, LINE, "matte"); e([(.110, .750), (.240, .775), (.252, .722), (.188, .688), (.115, .705)], .09, y + .020, "#f2d68c", "glow"); e([(.128, .753), (.178, .763), (.178, .694), (.128, .704)], .03, y - .026, LINE, "matte")
        R = [[(s * x, yy + .06, z - h), (s * x, yy - .05, z - h), (s * x, yy - .065, z + h * .4), (s * x, yy + .04, z + h)] for x, z, h, yy in ((.070, .765, .026, y - .02), (.18, .800, .032, y - .01), (.292, .825, .026, y + .10))]
        chunk(*loft(R), dg("#7a4a30"), "matte", .008, .6, .1, 24)
    chunk(*loft(dense([noseq(w, f, .2, z, c) for w, f, z, c in ((.035, .595, .585, .016), (.092, .625, .632, .035), (.110, .625, .690, .035), (.092, .595, .720, .032), (.070, .550, .730, .028))], 4)), fac("#2b1b2a", .35, "#c8a8d0"), "leather", .010, .9, .1, 20, levels=0)


def cmok_hat():
    k = len(ALL); bowler("#c23b2e", BRASS, lambda c, q: fac(c, q, "#ffb088", "#3a0c30"), 12, 0, 1)
    for o in ALL[k:]: xf(o, scale=.375); xf(o, rot=(4, 9, 0)); xf(o, (.012, -.12, .905))


def cmok_tile():                                            # blank: the game writes the letter on it
    h = .12; chunk(*slab([(-h * .95, -h * 1.1), (h * .95, -h * 1.1), (h * .95, h * 1.1), (-h * .95, h * 1.1)], .045), "#fff6dc", "matte", .012, .5, .2); xf(ALL[-1], rot=(0, 7, 0)); xf(ALL[-1], (0, -.640, .400))


if __name__ == "__main__":
    reset(); random.seed(4); np.random.seed(4)
    n = (0, HY + .08, 1.98); G = [group("legs", legs, (0, 0, .62)), group("body", body, (0, 0, .70)), group("head", head, n)]
    G += [group("eyesMad", eyes_mad, (0, eye_y(), EZ)), group("eyesWide", eyes_wide, (0, eye_y(), EZ)), group("grin", grin, (0, mouth_y()[1][3], hz(640))), group("gasp", gasp, (0, mouth_y()[1][3], hz(610))), group("monocle", monocle, (EX, eye_y() - .04, EZ))]
    G += [group(k, placed(f, loc, rot), loc) for k, f, loc, rot in STACK]
    for s, k in SIDES: b = BROW[s]; G += [group("brow" + k, lambda: brow(s), (sum(p[0] for p in b) / 4 * K, eye_y() - .03, hz(sum(p[1] for p in b) / 4))), group("armUp" + k, lambda: arm_up(k), tuple(ARM[k][0])), group("armLo" + k, lambda: arm_lo(k), tuple(ARM[k][1]))]
    G += [group("sack", sack, tuple(BX)), group("boxLid", box_lid, (BX.x, BX.y + BR * .96, BT))]
    G += [group("pet", cmok), group("petHead", cmok_head, (0, .0, DZ)), group("petHat", cmok_hat, (.012, -.12, .905)), group("petTile", cmok_tile, (0, -.63, .52))]
    for g in G:                                             # wide and heavy: the body is squashed, the head grows
        x, y, z = g["piv"]
        if g.name in ("legs", "body") or g.name[:3] == "arm": g.data.transform(Matrix.Diagonal((1, 1, SQ, 1))); g["piv"] = (x, y, z * SQ)
        elif g.name[:3] not in ("pet", "sac", "box"): m = Matrix.Translation((0, HY, HB * SQ)) @ Matrix.Scale(1.06, 4) @ Matrix.Translation((0, -HY, -HB)); g.data.transform(m); g["piv"] = tuple(m @ Vector((x, y, z)))
    PIN = {'browL': (0.23087, -0.64163, 2.67093), 'browR': (-0.26585, -0.64163, 2.60534), 'eyesMad': (0, -0.60983, 2.50652), 'eyesWide': (0, -0.60983, 2.50652), 'gasp': (0, -0.79991, 1.95384), 'grin': (0, -0.79991, 2.05878), 'monocle': (0.23532, -0.65223, 2.50652)}   # joints measured on the face: kept where the game has always had them
    for g in G:
        if g.name in PIN: g["piv"] = PIN[g.name]
    man = ["legs", "body", "head", "armUpL", "armUpR", "armLoL", "armLoR"]
    bake([(man + ["eyesMad", "eyesWide", "grin", "gasp", "browL", "browR", "monocle"], man), (["hat%d" % i for i in range(1, 6)], []), (["sack", "boxLid"], []), (["pet"], ["pet", "petHead"]), (["petHead"], ["pet"]), (["petHat", "petTile"], [])], samples=160)
    lo = np.min([coords(o).min(0) for o in G[:-4]], 0); hi = np.max([coords(o).max(0) for o in G[:-4]], 0); print("SIZE", lo.round(3), hi.round(3)); print("PIVOTS", {o.name: tuple(round(v, 3) for v in o["piv"]) for o in G}); print("PARTS", {o.name: tris([o]) for o in G})
    finish(G, sys.argv[1])
