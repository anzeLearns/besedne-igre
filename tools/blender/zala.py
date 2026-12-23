"""Roparica Zala, the scarf thief, her loot and the white weasel.  python zala.py out.glb
Feet at 0, everybody faces -Y; x+ is the viewer's right."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from melt import *

CR, NV, ICE, WH, AM, SKIN, SKIN2 = "#cf2140", "#2b3a70", "#8fc7e6", "#eaf2fa", "#ffb52e", "#dfae94", "#b98370"
BOOT, PANTS, GLOVE, INKY, WINE, BLUE, HAT, COLD = "#3a2b58", "#4a66a8", "#7a4534", "#22101f", "#a81c3e", "#4f7fba", "#2c3a72", "#1c2150"
NK = (0, -.12, 2.02)                                        # neck joint
HX, HY, HB = 0, -.16, 2.06                                  # chin: everything on the head is measured from here
HS = [(.00, .085, .35, .02, .035), (.17, .285, .40, .18, .13), (.43, .370, .385, .26, .14), (.62, .365, .36, .28, .13), (.84, .33, .33, .27, .11)]
fy = lambda z: HY - float(np.interp(z, [h[0] for h in HS], [h[2] for h in HS]))
SIDES = ((1, "L"), (-1, "R"))
lerp = lambda a, b, t: A(a, float) * (1 - t) + A(b, float) * t


def sh(c, s):
    """facet shades of the drawing: warm white in the light, cold navy in the shade"""
    return mix(rgb(c), rgb("#fff3e4" if s > 0 else COLD), min(abs(s), 1))


def tones(c, s):
    """the same for many colours at once"""
    return c + (np.where(s[:, None] > 0, A(rgb("#fff3e4")), A(rgb(COLD))) - c) * np.minimum(np.abs(s), 1)[:, None]


def plate(P, d):
    """flat polygon in space, d deep towards the back"""
    m = len(P); V = list(P) + [(x, y + d, z) for x, y, z in P]
    return V, [tuple(range(m)), tuple(range(m, 2 * m))[::-1]] + [((i + 1) % m, i, m + i, m + (i + 1) % m) for i in range(m)]


def spike(a, b, tip, d=.022):
    """one tooth of fringe between a and b"""
    V = [a, b, tip, lerp(a, b, .5) + A((0, d, 0))]
    return V, [(0, 1, 2), (1, 3, 2), (3, 0, 2), (1, 0, 3)]


def patch(P, su, tv, col, lum, thick=.035, grad=.32):
    """sheet of cloth P(s, t) -> (point, outward normal); su, tv: borders of the woven pattern, which become real edges;
    col(s, t): thread, lum(s): light and shade over the fold"""
    fine = lambda cut, n: sorted({*cut, *(v for v in np.linspace(0, 1, n) if min(abs(v - c) for c in cut) > .4 / n)})
    su, tv = fine(su, 7), fine(tv, 12); ns, nt = len(su), len(tv); S2 = (0, .5, 1); k = ns * nt
    V = [tuple(P(s, t)[0]) for t in tv for s in su] + [tuple(p - n * thick) for t in tv for s in S2 for p, n in [P(s, t)]]; L = [lum(s) for _ in tv for s in su] + [lum(s) for _ in tv for s in S2]; F, C = [], []
    def add(c, *q): F.append(q); C.append(c)
    for j in range(nt - 1):
        for i in range(ns - 1): add(col((su[i] + su[i + 1]) / 2, (tv[j] + tv[j + 1]) / 2), j * ns + i, j * ns + i + 1, (j + 1) * ns + i + 1, (j + 1) * ns + i)
        for i in (0, 1): add(col(.02, .3), k + j * 3 + i, k + j * 3 + 3 + i, k + j * 3 + 4 + i, k + j * 3 + 1 + i)       # the lining stays coarse
        for a, b in ((0, 0), (ns - 1, 2)): add(col(a / (ns - 1), (tv[j] + tv[j + 1]) / 2), j * ns + a, (j + 1) * ns + a, k + (j + 1) * 3 + b, k + j * 3 + b)
    g = [0 if v < .25 else 1 if v < .75 else 2 for v in su]                                                              # top edge and hem
    for a, b, t in ((0, k, .02), ((nt - 1) * ns, k + nt * 3 - 3, .98)):
        for i in range(ns - 1):
            add(col((su[i] + su[i + 1]) / 2, t), a + i, a + i + 1, b + g[i])
            if g[i] != g[i + 1]: add(col((su[i] + su[i + 1]) / 2, t), a + i + 1, b + g[i + 1], b + g[i])
    return chunk(V, F, None, "matte", .01, .4, grad, faces=C, lum=L, tone=tones)


def decal(P, col, mid=None):
    """painted shape without thickness, seen from outside the poncho; mid: a point in the middle for shapes on curved cloth"""
    V = [tuple(p) for p in P]; n = len(V); F = [tuple(range(n))]
    if mid is not None: V.append(tuple(mid)); F = [(i, (i + 1) % n, n) for i in range(n)]
    c = A(rgb(col)); o = chunk(V, F, None, "matte", 0, 0, 0, faces=[c * (.985 if i % 2 else 1) for i in range(len(F))])     # two hair-thin shades keep the simplifier off round outlines
    if o.data.polygons[0].normal.dot(Vector(V[0]) - Vector((.03, -.05, V[0][2]))) < 0: o.data.flip_normals()


def nod(o):
    """the head hangs a little to her right"""
    M = Matrix.Translation((-.05, 0, 0)) @ Matrix.Translation(NK) @ Matrix.Rotation(math.radians(-5), 4, "Y") @ Matrix.Translation(-Vector(NK)); o.data.transform(M); return M


off = lambda r, x=0, y=0, z=0: [(a + x, b + y, c + z) for a, b, c in r]


# ------------------------------------------------------------------ legs
FEET = ((-1, (-.50, -.20), (-.45, -.18), -34), (1, (.92, .06), (.66, .0), 44))     # side, ankle, top of the shaft, toes


def fur(c, r, z, h=.13, n=9, up=1, seed=1):
    """ragged trim: a ring of thick tufts"""
    q = random.Random(seed); R = []
    for k, (dz, dr) in enumerate(((-.02, -.03), (.0, .035), (.52, .055), (1.0, .01), (.7, -.06))):
        R.append([(c[0] + math.cos(TAU * i / (2 * n)) * (r + dr), c[1] + math.sin(TAU * i / (2 * n)) * (r + dr), z + up * h * (dz + (q.uniform(.0, .25) if i % 2 else -.42) * (k == 3) + (-.16 if i % 2 else 0) * (k == 1))) for i in range(2 * n)])
    chunk(*loft(R), lambda c, n: rgb("#f6faff") if n[2] > .1 and n[0] < .4 else rgb("#cfdcec"), "matte", 0, .3, .30, 30, levels=1)


def legs():
    chunk(*limb([(.10, .02, 1.42), (.10, .0, 1.16), (.10, -.02, .98)], [.27, .30, .20], 10, .8), PANTS, "matte", .014, .4, .3, 25, levels=1)
    for s, a, t, yaw in FEET:
        chunk(*limb([(.10 + s * .10, 0, 1.18), (.10 + s * .32, -.09 + .04 * s, 1.02), (t[0], t[1] - .02, .80), (t[0], t[1], .70)], [.20, .215, .175, .13], 14, 1, .3), lambda c, n: rgb(PANTS) if n[0] < .3 else sh(PANTS, -.25), "matte", .014, .45, .32, 20, levels=1)
        at = lambda z, w: off(cham(w, w * 1.02, w * 1.02, z, w * .5), a[0] + (t[0] - a[0]) * (z - .10) / .68, a[1] + (t[1] - a[1]) * (z - .10) / .68)
        chunk(*loft([at(.10, .125), at(.24, .130), at(.46, .158), at(.76, .178)]), lambda c, n: sh(BOOT, .14) if n[0] < -.5 else rgb(BOOT) if n[0] < .5 else sh(BOOT, -.3), "leather", .014, .45, .30, 38)
        chunk(*loft([at(.40, .166), at(.41, .180), at(.485, .186), at(.495, .172)]), AM, "matte", .008, .5, .15, 50, levels=1)
        x, y = at(.44, 0)[0][:2]; chunk(*slab([(-.055, -.05), (.055, -.05), (.055, .05), (-.055, .05)], .03, y - .195, .447, x), "#dfe6f2", "metal", .008, .5, .1, levels=1)
        k = len(ALL); P = lambda y, w, h, z0=.05: [(-w, y, z0), (w, y, z0), (w * .97, y, z0 + h * .55), (w * .50, y, z0 + h), (-w * .50, y, z0 + h), (-w * .97, y, z0 + h * .55)]
        chunk(*loft([P(.16, .11, .20), P(-.04, .135, .27), P(-.20, .135, .19), P(-.36, .115, .13), P(-.47, .05, .085)]), lambda c, n: sh(BOOT, .10) if n[2] > .5 else rgb(BOOT), "leather", .014, .5, .3, 40)
        q = [(-.12, .175), (.12, .175), (.148, -.04), (.148, -.22), (.125, -.375), (.055, -.49), (-.055, -.49), (-.125, -.375), (-.148, -.22), (-.148, -.04)]; chunk(*loft([[(x, y, z) for x, y in q] for z in (0, .058)]), "#9a5c36", "matte", 0, .4, .1, levels=1)
        for o in ALL[k:]: xf(o, rot=(0, 0, yaw)); xf(o, (*a, 0))
        fur(t, .185, .72, .15, 8, seed=3 + s)


# ------------------------------------------------------------------ body: coat, poncho of five scarves, neck scarf, coil of rope
TH = [-180, -92, -37, -13, 10, 34, 96, 180]                 # seams, 0 = front, + = viewer's right
HEM = [1.22, 1.34, 1.20, 1.13, 1.13, 1.20, 1.46, 1.22]; TIP = [1.06, 1.04, .88, .80, .88, 1.16, 1.12]
ROWS = [(0, .19, .19, .17, -.13, 2.10), (.24, .47, .50, .30, -.08, 1.88), (.62, .67, .73, .40, -.05, 1.52), (1, .82, .92, .47, -.04, 0)]


def ring_at(r, th, z=None):
    a = math.radians(th); s = math.sin(a); k, xl, xr, ry, cy, z0 = r; x = (xr if s > 0 else xl) * math.copysign(abs(s) ** .92, s)
    return A((.03 * k + x, cy - math.cos(a) * ry, z0 if z is None else z))


def panel(i):
    """P(s, t) of one scarf: a fold down the middle, flowing cloth, pointed end"""
    a, b = TH[i], TH[i + 1]; m = (a + b) / 2; G = []
    for j, r in enumerate(ROWS):
        z = (HEM[i], TIP[i], HEM[i + 1]) if j == 3 else (None,) * 3; row = []
        for th, zz, puff in ((a, z[0], -.012), (m, z[1], .045 * (j > 0) + .03 * (j == 3)), (b, z[2], -.012)):
            p = ring_at(r, th, zz); n = p - A((.03, r[4], p[2])); row.append(p + n / np.linalg.norm(n) * puff)
        G.append(row)
    T = A([r[0] for r in ROWS]); G = A(G); D = np.gradient(G, T, axis=0); soft_ = .22; W = lambda s: (math.sqrt(1 + soft_ ** 2) - math.hypot(2 * s - 1, soft_)) / (math.sqrt(1 + soft_ ** 2) - soft_)
    def at(s, t):
        j = int(min(2, max(0, np.searchsorted(T, t, "right") - 1))); h = T[j + 1] - T[j]; v = (t - T[j]) / h; g = lambda a, b, da, db: (2 * v ** 3 - 3 * v * v + 1) * a + (v ** 3 - 2 * v * v + v) * h * da + (3 * v * v - 2 * v ** 3) * b + (v ** 3 - v * v) * h * db
        a, m, b = g(G[j], G[j + 1], D[j], D[j + 1]); return lerp(a, b, s) + (m - (a + b) / 2) * W(s)
    def P(s, t):
        p = at(s, t); e = .01; n = np.cross(at(min(s + e, 1), t) - at(max(s - e, 0), t), at(s, min(t + e, 1)) - at(s, max(t - e, 0))); n /= np.linalg.norm(n) + 1e-9
        return p, -n if np.dot(n, p - A((.03, -.05, p[2]))) < 0 else n
    return P


def poncho():
    band = lambda x, n, w, o=0: abs((x * n + o) % 1 - .5) < w
    def cuts(n, w, lo=0, hi=1, o=0): return sorted({round(v, 4) for k in range(n + 1) for e in (-w, w) for v in [(k + .5 + e - o) / n] if lo < v < hi})
    join_ = lambda a, b: [v for k, v in enumerate(sorted({*a, *b})) ]
    kinds = ["dots", "dots", "stripes", "checks", "diamonds", "lines", "lines"]
    for i, kind in enumerate(kinds):
        P = panel(i); half = lambda s: .10 - .34 * smooth(.30, .70, s); tone = lambda c, s: sh(c, half(s))
        if kind == "dots": patch(P, [0, 1], [0, 1], lambda s, t: ICE, half)
        if kind == "stripes": patch(P, [0, 1], join_([0, 1], cuts(8, .2)), lambda s, t: AM if band(t, 8, .2) else NV, half)
        if kind == "checks": patch(P, join_([0, 1], cuts(3, .11)), join_([0, 1], cuts(8, .13)), lambda s, t: CR if band(s, 3, .11) or band(t, 8, .13) else WH, half)
        if kind == "diamonds": patch(P, [0, 1], [0, 1], lambda s, t: WINE, half)
        if kind == "lines": patch(P, join_([0, 1], cuts(4, .14)), [0, 1], lambda s, t: WH if band(s, 4, .14) else BLUE, half)
        def dab(s, t, r, n, c, sq=1.0):                     # drawn on the cloth itself, so it bends with it
            e = .02; n_ = n; ps = np.linalg.norm(P(s + e, t)[0] - P(s - e, t)[0]) / (2 * e); pt = np.linalg.norm(P(s, t + e)[0] - P(s, t - e)[0]) / (2 * e)
            K = [(math.cos(TAU * k / n), math.sin(TAU * k / n) * sq) for k in range(n)]; m = 4 if n == 4 else 1; K = [lerp(K[k], K[(k + 1) % n], q / m) for k in range(n) for q in range(m)]
            on = lambda a, b: (lambda pn: pn[0] + pn[1] * .010)(P(min(max(s + a * r / ps, .015), .985), min(t + b * r / pt, .99))); decal([on(*q) for q in K], c, (lambda p, n: p + n * (.022 if n_ > 4 else .010))(*P(s, t)))
        if kind == "dots":
            for j, t in enumerate((.12, .31, .43, .55, .69, .81)):
                m = (2, 3, 4, 4, 5, 5)[j]
                for q in range(m):
                    s = (q + (.5 if j % 2 else .28)) / m
                    if s < .96 and abs(s - .5) > .06 and not (t > .8 and (s < .2 or s > .8)): dab(s, t, .034, 16, "#ffffff")
        if kind == "diamonds":
            for s, t in ((.25, .36), (.75, .34), (.24, .53), (.76, .51), (.22, .72), (.74, .70), (.32, .86), (.66, .87)): dab(s, t, .046, 4, "#ffcf62", 1.35)
        for a, b in ((0, .5), (.5, 1)):                      # fringe
            for k in range(3):
                p, q = P(a + (b - a) * (k + .08) / 3, .995)[0], P(a + (b - a) * (k + .92) / 3, .995)[0]; m = lerp(p, q, .5); chunk(*spike(p, q, m + A((.012, 0, -.095 if k % 2 else -.075)) + (m - A((0, -.05, m[2]))) * .03), tone({"dots": ICE, "stripes": NV, "checks": "#d9e2ee", "diamonds": WINE, "lines": BLUE}[kind], a + .1), "matte", 0, 0, .2)
        if 0 < i < 7:                                        # tacking stitches over the seam
            for k in range(8):
                p, n = P(0, .12 + .108 * k); q = P(0, .12 + .108 * k + .060)[0]; w = np.cross(n, q - p); w *= .012 / np.linalg.norm(w); a = ring_at((0, 1, 1, 1, 0, 0), TH[i]); a /= np.linalg.norm(a); e = a * .024
                decal([p - w + e, p + w + e, q + w + e, q - w + e], "#fff6e2")


def body():
    q = lambda w, f, b, z, y=0, c=.08: off(cham(w, f, b, z, c), .06, y)
    chunk(*loft([q(.30, .24, .24, 1.10, 0), q(.33, .26, .25, 1.40, -.03), q(.40, .24, .22, 1.78, -.07), q(.16, .15, .15, 2.02, -.12)]), NV, "matte", 0, .4, .3, 25, levels=1)
    n = 14; hem = [[(.08 + math.cos(TAU * i / n) * rx, math.sin(TAU * i / n) * ry, z + (0 if not j else (.07 if i % 2 else -.05))) for i in range(n)] for j, (rx, ry, z) in enumerate(((.32, .25, 1.36), (.45, .34, .92)))]     # skirt of the coat, torn edge
    chunk(*loft([hem[0], hem[1], [(x * .93, y * .93, z + .01) for x, y, z in hem[1]], hem[0]][:3]), lambda c, nn: sh(NV, .10) if nn[0] < -.2 else rgb(NV) if nn[0] < .45 else sh(NV, -.3), "matte", .012, .5, .3, 22, levels=1)
    poncho()
    m = 20                                                   # the scarf round the neck, higher at the back
    for z, r, h, c, tw in ((2.04, .275, .21, rgb(CR), .35),):
        R = [[(math.cos(TAU * (i + tw) / m) * (r + dr), -.10 + math.sin(TAU * (i + tw) / m) * (r + dr) * .95, z + dz * h + .07 * math.sin(TAU * (i + tw) / m) + .015 * math.cos(TAU * i / 4)) for i in range(m)] for dr, dz in ((-.08, -.5), (.02, -.42), (.055, .06), (-.01, .5), (-.09, .45))]
        chunk(*loft(R, closed=True), lambda p, nn, c=c: mix(c, rgb(COLD), .30) if nn[0] > .55 else mix(c, rgb("#fff3e4"), .16) if nn[0] < -.35 else c, "matte", .012, .5, .25, 55, levels=1)
    k = len(ALL)                                             # the coil hangs from the belt
    for j, (r, c) in enumerate(((.205, "#d9a65a"), (.150, "#e8bd74"), (.097, "#c08a42"))):
        cord([(math.cos(a) * r, -.012 * j, math.sin(a) * r * 1.16) for a in np.linspace(0, TAU, 9)[:-1]], .030, True, c, .050, .16)
    chunk(*slab([(-.045, .06), (.045, .06), (.05, .30), (-.05, .30)], .10, -.01), "#7a4a2c", "leather", .010, .5, .2)
    for o in ALL[k:]: xf(o, rot=(0, 10, 24)); xf(o, (.53, -.36, .80))


# ------------------------------------------------------------------ head
def head():
    chunk(*loft([off(cham(.125, .12, .13, z, .045), 0, y) for z, y in ((1.92, -.10), (2.30, -.14))]), SKIN2, "skin", 0, .2, .2, levels=1)
    chunk(*loft([off(cham(w, f, b, HB + z, c), 0, HY) for z, w, f, b, c in HS]), lambda c, n: sh(SKIN, .12) if n[0] < -.35 else rgb(SKIN) if n[0] < .35 else sh(SKIN, -.16), "skin", .012, .35, .30, 26)
    nose = [(-.024, .020, .475), (.024, .020, .475), (.066, .012, .300), (0, .085, .285), (-.066, .012, .300), (0, .115, .335), (0, -.05, .275), (0, .045, .475)]
    V = [(x, fy(z) - d, HB + z) for x, d, z in nose]; chunk(V, [(0, 7, 5, 4), (7, 1, 2, 5), (4, 5, 3), (5, 2, 3), (4, 3, 6), (3, 2, 6), (0, 1, 7), (0, 4, 6), (1, 6, 2), (0, 6, 1)], lambda c, n: sh(SKIN, .26) if n[0] < -.2 else sh(SKIN, -.12) if n[2] > -.3 else sh(SKIN, -.34), "skin", .006, .4, .1, 25)
    chunk(*loft([off(cham(w, f, b, HB + z, .10), 0, HY) for z, w, f, b in ((.02, .20, -.10, .30), (.22, .33, -.02, .37), (.60, .392, .02, .37), (.88, .37, .10, .33))]), WH, "matte", .012, .3, .40, 25)          # hair
    chunk(*loft([off(cham(.345, .345, .1, HB + z, .11), 0, HY) for z in (.70, .86)]), WH, "matte", .010, .3, .3, 25, levels=1)
    for s, _ in SIDES:                                       # locks in front of the ears, a ridge down the middle
        R = [(.80, .345, .055), (.52, .400, .070), (.24, .435, .066), (.06, .450, .048), (-.10, .475, .004)]
        chunk(*loft([[(s * (x - w * .55), HY - .20 + w * .3, HB + z), (s * (x + w * .10), HY - .22 - w * 1.0, HB + z), (s * (x + w * .75), HY - .16, HB + z), (s * x, HY - .10 + w, HB + z)] for z, x, w in R]), lambda c, n, s=s: rgb("#f6faff") if n[0] < -.1 else rgb("#c3d2e6"), "matte", .008, .4, .35, 25)


def mask():
    """scarf over nose and mouth, tied at the back; a doubled edge on top"""
    X = [0, .20, .385, .43, .24, 0]; Y = [-.545, -.455, -.30, .02, .33, .37]                    # one half, from the nose round to the back
    top = [.430, .330, .395, .400, .35, .34]; mid = [.23, .10, .16, .20, .20, .20]; low = [-.27, -.17, -.05, .04, .06, .06]
    R = []
    for zz, k, d in ((top, .955, 0), (top, 1.01, -.028), (top, 1.03, -.095), (top, .985, -.105), (mid, 1.09, 0), (low, .72, 0), (low, .62, .04)):
        half = [(x * k, HY + (y + .02) * (k if y > 0 or k > .9 else k + .06), HB + z + d) for x, y, z in zip(X, Y, zz)]
        R.append(half + [(-x, y, z) for x, y, z in half[1:-1][::-1]])
    def col(c, n):
        x = c[0]; s = .20 if x < -.22 else .07 if x < -.005 else -.14 if x < .22 else -.36
        return sh(CR, s - (.20 if n[2] < -.12 else 0))
    chunk(*loft([r[::-1] for r in R]), col, "matte", .012, .5, .22, 16)


RING = [TAU * (i + .5) / 14 for i in range(14)]


def hat():
    first = len(ALL); el = lambda r, z, k=.92, j=0: [(math.cos(a) * r, math.sin(a) * r * k, z + j * abs(math.cos(a)) ** 1.6) for a in RING]
    def brim(k, dz):
        P = []
        for a in RING:
            c, s = math.cos(a), math.sin(a); side = abs(c) ** 2.4; r = .37 + (.36 + .27 * side) * k
            P.append((c * r, s * r * .95, .055 * side * k * k - .060 * (1 - side) * k + dz))
        return P
    chunk(*loft([el(.375, -.03), el(.372, .16), el(.338, .42), el(.300, .452)]), lambda c, n: sh(HAT, .16) if n[0] < -.45 else rgb(HAT) if n[0] < .5 else sh(HAT, -.26), "matte", .014, .5, .25, 20)
    chunk(*loft([brim(0, .035), brim(.5, .030), brim(1, .012), brim(1, -.016), brim(.5, -.032), brim(0, -.035)], closed=True), lambda c, n: (sh(HAT, .22) if c[0] < -.1 else sh(HAT, .08)) if n[2] > 0 else sh(HAT, -.34), "matte", .010, .7, .2, 28)
    chunk(*loft([el(.33, .030), el(.398, .034), el(.390, .165), el(.33, .165)], closed=True), lambda c, n: sh(AM, .25) if n[0] < -.45 else rgb(AM) if n[0] < .5 else sh(AM, -.24), "matte", .010, .5, .12, 40)
    for a in (-162, -140, -115, -90, -65, -40, -18, 45, 90, 135):
        t = math.radians(a); c, s = math.cos(t), math.sin(t); p = A((c * .392, s * .392 * .92, .10)); n = A((c, s, 0)); u = A((-s, c, 0)); k = .046
        chunk([p + u * k, p + A((0, 0, k * 1.25)), p - u * k, p - A((0, 0, k * 1.25)), p + n * .030], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], lambda q, m: rgb("#ffffff") if m[2] > 0 else rgb("#a9bbd6"), "matte", 0, 0, 0, levels=0)
    q = random.Random(4); R = []                             # snow on the crown, sagging over the edge
    for r, z, j in ((.30, .43, 0), (.352, .395, 1), (.362, .445, .4), (.27, .515, .5), (.12, .545, .5)): R.append([(math.cos(a) * r, math.sin(a) * r * .92, z + j * (-.055 if i % 3 == 0 else q.uniform(-.005, .035))) for i, a in enumerate(RING)])
    chunk(*loft(R), "#f4f9ff", "matte", 0, .2, .22, 18, levels=1)
    for a0, a1, r in ((200, 262, .56), (292, 330, .62)):       # and two patches on the brim
        T = [math.radians(a0 + (a1 - a0) * k / 5) for k in range(6)]; P = [(math.cos(t) * r * (1 + w), math.sin(t) * r * (1 + w) * .93) for w, S in ((.17, T), (-.17, T[::-1])) for t in S]
        P = [(x * (1 if i % 6 not in (0, 5) else .98), y) for i, (x, y) in enumerate(P)]; g = lambda x: .012 + .012 * abs(x)
        chunk(*loft([[(x, y, g(x)) for x, y in P], [(sum(p[0] for p in P) / 12 * .25 + x * .75, sum(p[1] for p in P) / 12 * .25 + y * .75, g(x) + .045) for x, y in P]]), "#f4f9ff", "matte", .006, .2, .1, 20, levels=1)
    for o in ALL[first:]: xf(o, rot=(-3, -5, 0)); xf(o, HATP)


HATP = (0, HY + .02, HB + .78)


# ------------------------------------------------------------------ faces
def on_face(s, P, d, dy, c, m="matte", b=0):
    """flat shape on the face, bent back a little towards the temple; points are x from the middle, z above the chin"""
    o = chunk(*slab([(s * (x - .18), z) for x, z in P], d, -dy), c, m, b, .4, 0, levels=0 if len(P) > 9 else None); xf(o, rot=(0, 0, s * 9)); xf(o, (s * .18, fy(.52) - .012, HB)); return o


oct_ = lambda x, z, r, n=18, k=1: [(x + r * math.cos(TAU * (i + .5) / n), z + r * k * math.sin(TAU * (i + .5) / n)) for i in range(n)]


def rounded(P, n):
    """closed outline without corners"""
    m = len(P); return [tuple(p) for p in spline([*P, *P, *P], n)[m * n:2 * m * n]]


def clip(P, top):
    """keep an iris under the eyelid: top(x) is the height of the lid"""
    return [(x, min(z, top(x))) for x, z in P]


def eyes(P, lid, iris, r, look, half=.5, flick=.05):
    """white, amber iris, pupil and glint; the upper lid is a thick dark stroke with lashes"""
    lx = sorted(lid); top = lambda x: float(np.interp(x, [p[0] for p in lx], [p[1] for p in lx])) - .006
    for s, _ in SIDES:
        cx = iris[0] + s * look; g = [(x + (.016 if x > .18 else -.016), z + (-.014 if z < .5 else .004)) for x, z in P]
        on_face(s, g, .03, -.010, INKY); on_face(s, P, .03, .002, "#fffdf2", "glow")
        on_face(s, clip(oct_(cx, iris[1], r), top), .03, .008, "#e27a06", "glow"); on_face(s, clip(oct_(cx, iris[1] - r * .16, r * .74), top), .03, .0105, "#ffb01e", "glow")
        on_face(s, clip(oct_(cx, iris[1], r * half), top), .03, .014, "#160812"); on_face(s, oct_(cx + s * -.018 + .0, iris[1] + r * .30, r * .20, 12), .03, .018, "#ffffff", "glow")
        t = [(x, z - .010) for x, z in lid]; u = [(x, z + .024) for x, z in lid]; on_face(s, t + u[::-1], .05, .012, INKY)
        a, b = lid[0]; on_face(s, [(a - .03, b - .012), (a + flick, b + .045), (a + .012, b - .030)], .05, .012, INKY); on_face(s, [(a - .06, b + .010), (a + flick * .5, b + .078), (a - .02, b - .004)], .05, .011, INKY)


def eyes_mad(): eyes([(.302, .592), (.18, .590), (.062, .512), (.080, .440), (.200, .418), (.290, .480)], [(.306, .598), (.18, .594), (.054, .512)], (.172, .512), .078, -.012)
def eyes_wide(): eyes(rounded([(.302, .560), (.225, .640), (.110, .640), (.058, .560), (.090, .455), (.195, .420), (.290, .470)], 3), [(.306, .562), (.228, .644), (.106, .644), (.052, .560)], (.180, .530), .066, .022, .46)


def brow(s):
    R = []; q = .022 if s > 0 else 0                         # one brow sits higher
    for x, z, h, d in ((.030, .555, .030, .065), (.12, .600, .036, .075), (.22, .660 + q, .034, .070), (.355, .700 + q * 1.6, .010, .030)):
        y = fy(z) + (.03 * max(0, x - .2) / .1); R.append([(s * x, y + .03, HB + z - h), (s * x, y - d * .75, HB + z - h * .8), (s * x, y - d, HB + z + h * .2), (s * x, y - d * .4, HB + z + h), (s * x, y + .03, HB + z + h)])
    chunk(*loft(R), "#f6faff", "matte", .008, .4, .25, 25)


def shame():
    """small wavy mouth and burning cheeks"""
    P = [(-.090, .150), (-.045, .178), (0, .150), (.045, .178), (.090, .148)]; y = lambda z: fy(z) - .004
    chunk(*plate([(x, y(z) - .006, HB + z + .013) for x, z in P] + [(x, y(z) - .006, HB + z - .013) for x, z in P[::-1]], .03), "#5a1524", "matte", 0, 0, 0)
    for s, _ in SIDES:
        o = chunk(*slab(rounded([(-.085, .0), (-.05, .055), (.055, .060), (.085, .015), (.050, -.050), (-.045, -.055)], 4), .03), "#ee6470", "matte", 0, .4, 0, levels=0); xf(o, rot=(-6, 0, s * 26)); xf(o, (s * .232, fy(.33) + .006, HB + .345))


# ------------------------------------------------------------------ hair and scarf in the wind
BR = [(0, .20, 2.30), (.26, .36, 2.15), (.50, .42, 1.965), (.74, .40, 1.83), (.97, .34, 1.80), (1.14, .28, 1.89)]; BW = [.18, .20, .19, .175, .15, .115]


def braid():
    P = [A(p) for p in BR]; d = lambda i: (lambda v: v / np.linalg.norm(v))(P[min(i + 1, 5)] - P[max(i - 1, 0)])
    chunk(*limb(BR, [w * .45 for w in BW], 3), "#b9c9e0", "matte", 0, 0, .2)
    for i in range(5):                                       # two rows of wedges that lap over one another
        for h in (0, .5):
            a, b = lerp(P[i], P[i + 1], h), lerp(P[i], P[i + 1], h + .95 if h == 0 else 1.45) if i < 4 or h == 0 else P[5]; w = np.interp(i + h, range(6), BW); t = d(i); n = np.cross(t, (0, 1, 0)); n /= np.linalg.norm(n); s = 1 if h else -1; f = A((0, -1, 0))
            chunk(*limb([a - t * w * .22 + n * s * w * .12, lerp(a, b, .22) + n * s * w * .27, lerp(a, b, .55) + n * s * w * .27, b + n * s * w * .06 + t * w * .10], [w * .16, w * .44, w * .40, w * .05], 6, 1.45), lambda c, m: rgb("#f7fbff") if m[2] > .15 else rgb("#d2deee") if m[2] > -.35 else rgb("#a9bbd6"), "matte", .01, .3, .1, levels=1)
    t = d(5); e = P[5]; chunk(*limb([e - t * .04, e + t * .045], [.066, .066], 7), AM, "matte", .010, .5, .2)
    chunk(*limb([e + t * .03, e + t * .11, e + t * .27 + A((0, 0, .02))], [.045, .088, .004], 6, .8), "#f1f6fd", "matte", .008, .35, .25, 20)


# centre line, half width and direction of the width; two folds in every node
TP = [((.08, .20, 2.18), .12), ((.38, .33, 2.40), .155), ((.66, .28, 2.27), .15), ((.96, .42, 2.44), .185), ((1.10, .34, 2.80), .19), ((1.10, .50, 3.12), .20), ((.82, .38, 3.36), .215), ((.60, .52, 3.68), .235), ((.60, .38, 3.96), .27), ((.80, .50, 4.17), .29), ((.95, .44, 4.31), .305)]
CYC = (.0, -.12, -.44, -.04)


def ribbon(P, W, i0=0, i1=None, col=CR, th=.028, bands=(), fringe=0, cyc=CYC, steps=8):
    """flowing strip of cloth through the points P with the half widths W, from node i0 to node i1, with a soft fold along it.
    Where the strip goes on in the next node, its end slips thinner behind the front of it. bands: (piece, from, to, colour)"""
    n = len(P); i1 = n - 1 if i1 is None else i1; Q = np.column_stack([A(P, float), W]); Q = np.vstack([2 * Q[0] - Q[1], Q, 2 * Q[-1] - Q[-2]]); mids = np.arange(-1, n + 1) + .5
    def at(u):
        i = int(min(max(u, 0), n - 1 - 1e-6)); t = u - i; a, b, c, d = Q[i:i + 4]; return .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
    def shade(u): k = math.floor(u - .5); v = smooth(0, 1, u - .5 - k); return cyc[k % len(cyc)] * (1 - v) + cyc[(k + 1) % len(cyc)] * v
    cuts = [j + x for j, a, b, _ in bands for x in (a, b)]; U = [(u, 1) for u in sorted({*cuts, *(u for u in np.linspace(i0, i1, (i1 - i0) * steps + 1) if all(abs(u - c) > .5 / steps for c in cuts))})]
    if i0 > 0: U = [(i0 - .15, 0), (i0 - .07, .5)] + U
    if i1 < n - 1: U += [(i1 + .07, .5), (i1 + .15, 0)]
    X = [(-1, 0), (-.95, -.55), (-.65, -.75), (-.25, -.90), (.10, -1.06), (.25, -1.12), (.40, -1.06), (.70, -.80), (.95, -.55), (1, 0), (.93, .3), (.25, .62), (-.93, .3)]; R, L, ends = [], [], []
    for u, full in U:
        p = at(u); t = (at(u + .02) - at(u - .02))[:3]; t[1] = 0; t /= np.linalg.norm(t); m = A((-t[2], 0, t[0])); w = p[3]; q = .25 + .75 * full
        d = [(at(u + e + .02) - at(u + e - .02))[:3] for e in (-.3, .3)]; g = [math.atan2(v[2], v[0]) for v in d]; b = ((g[1] - g[0] + math.pi) % TAU - math.pi) / (np.linalg.norm(at(u + .3)[:3] - at(u - .3)[:3]) + 1e-6)     # bend: the inner edge must not fold over
        w = lambda x, w=w, b=b, thin=.08 * (1 - full): (min(w, .74 / abs(b)) if x * b > 0 else w) - thin
        R.append([p[:3] + m * w(x) * x + A((0, y * (th + (.018 if y < 0 else 0)) * q + .040 * (1 - full), 0)) for x, y in X]); L += [shade(u) + .09 * smooth(.45, .05, x) - .05 for x, _ in X]; ends = [p[:3] + m * w(1), p[:3] - m * w(-1), t]
    V, F = loft(R); k = len(X); C = [next((c for j, a, b, c in bands if j + a <= (U[q // k][0] + U[q // k + 1][0]) / 2 <= j + b), col) for q in range(len(F) - 2)] + [col, col]
    chunk(V, F, None, "matte", .01, .4, .10, faces=C, lum=L, tone=tones)
    if fringe:
        a, b, t = ends
        for k in range(7): p, q = lerp(a, b, (k + .06) / 7), lerp(a, b, (k + .94) / 7); chunk(*spike(p, q, lerp(p, q, .5) + t * fringe * (1 if k % 2 else .72), .03), sh(col, .1 if k % 2 else -.1), "matte", 0, 0, 0)


def knot(p, ch, r=0, size=.235):
    """a stolen tile tied on with a rag of crimson cloth"""
    k = len(ALL); xf_ = lambda o: xf(o, (0, 0, -size * .72))
    for o in tile(ch, size, .05): xf_(o)
    q = 260; Q = [(-15, -16), (0, -7), (16, -18), (20, 10), (6, 7), (11, 22), (0, 15), (-12, 24), (-8, 7), (-20, 8)]; chunk(*slab([(x / q * 1.1, -z / q * 1.1) for x, z in Q[::-1]], .05, -.035), CR, "matte", 0, .5, .3, 30, levels=1)
    chunk(*limb([(0, -.045, 0), (0, -.085, 0)], [.034, .022], 5, up=(0, 0, 1)), sh(CR, -.2), "matte", 0, .5, .2)
    for o in ALL[k:]: xf(o, rot=(0, r, 0)); xf(o, p)


def tail(j):
    ribbon([p for p, _ in TP], [w for _, w in TP], 2 * j - 2, 2 * j, bands=[(9, .18, .42, "#f3f7fc"), (9, .58, .82, ICE)] if j == 5 else (), fringe=.15 if j == 5 else 0)
    if j == 2: knot((.86, .22, 2.27), "K", 7)
    if j == 3: knot((1.262, .26, 2.86), "R", -6)
    if j == 5: knot((.96, .28, 3.92), "A", 5)


# ------------------------------------------------------------------ arms
ARM = {"L": (A((.44, -.05, 1.80)), A((.80, .02, 1.42)), A((1.10, -.16, 1.17))), "R": (A((-.38, -.05, 1.80)), A((-.74, -.14, 1.46)), A((-.96, -.42, 1.70)))}


def arm_up(n):
    a, e, _ = ARM[n]; s = 1 if n == "L" else -1
    chunk(*limb([a + A((-s * .08, 0, .03)), a + A((s * .05, 0, -.02)), e, e + (e - a) / np.linalg.norm(e - a) * .06], [.10, .135, .113, .06], 12), NV, "matte", .012, .5, .3, 25, levels=1)


def arm_lo(n):
    _, e, w = ARM[n]; s = 1 if n == "L" else -1; d = (w - e) / np.linalg.norm(w - e)
    chunk(*limb([e - d * .06, e + d * .10, w], [.105, .125, .100], 12), lambda c, m: sh(NV, .12) if m[2] > .2 else rgb(NV), "matte", .012, .5, .3, 25, levels=1)
    chunk(*limb([w - d * .08, w - d * .05, w + d * .03, w + d * .05], [.112, .136, .144, .110], 12), WH, "matte", .010, .3, .25, 30, levels=1); k = len(ALL)
    chunk(*loft([[(x * q, y * t, z) for x, y in ((-1, -.55), (-.5, -1), (.5, -1), (1, -.55), (1, .55), (.5, 1), (-.5, 1), (-1, .55))] for z, q, t in ((-.02, .066, .056), (.07, .100, .062), (.17, .094, .054))]), GLOVE, "leather", .010, .45, .2, 25, levels=1)
    if s > 0:                                                # spread fingers, ready to grab
        for x, l, t in ((-.068, .15, -20), (-.022, .19, -5), (.030, .18, 10), (.072, .14, 27)): t = math.radians(t); chunk(*limb([(x, 0, .15), (x + math.sin(t) * l * .55, -.03, .15 + math.cos(t) * l * .55), (x + math.sin(t) * l, -.055, .15 + math.cos(t) * l)], [.034, .031, .016], 8), GLOVE, "leather", 0, .4, .15, levels=1)
        chunk(*limb([(-.06, -.02, .03), (-.15, -.05, .08), (-.19, -.07, .15)], [.038, .034, .018], 8), GLOVE, "leather", 0, .4, .15, levels=1)
    q = Vector(d).to_track_quat("Z", "Y").to_matrix().to_4x4()
    for o in ALL[k:]: o.data.transform(q); xf(o, tuple(w))
    if s < 0:                                                # the letter she has just taken, between thumb and fingers
        T = A((-1.055, -.60, 2.02))
        for o in tile("Š", .30, .055): xf(o, rot=(0, -13, 0)); xf(o, tuple(T))
        g = w + d * .13
        for a, b, y in ((-.035, -.16, .055), (.03, -.115, .06), (.09, -.08, .055)): chunk(*limb([g + A((a, -.02, .02)), T + A((a * .9 + .005, y + .03, b - .02)), T + A((a * .8, y - .005, b + .13))], [.040, .036, .022], 8), GLOVE, "leather", 0, .4, .15, levels=1)
        chunk(*limb([g + A((.07, -.06, -.02)), T + A((.10, -.075, -.17)), T + A((.045, -.062, -.075))], [.044, .040, .024], 8), GLOVE, "leather", .008, .5, .1, 25, levels=1)


# ------------------------------------------------------------------ loot on the ground: a bundle of scarves with tiles
SK = (-.95, -.06, 0)


def sack():
    r = random.Random(6); m = 9; ring = lambda R, z, j=.03: [(SK[0] + math.cos(TAU * i / m) * R * (1 + r.uniform(-j, j) * 2), SK[1] + math.sin(TAU * i / m) * R * .9 * (1 + r.uniform(-j, j) * 2), z + r.uniform(-j, j) * .4) for i in range(m)]
    chunk(*loft([ring(.17, .015), ring(.255, .09), ring(.262, .24), ring(.19, .39), ring(.085, .47)]), lambda c, n: sh(BLUE, .14) if n[0] < -.2 else rgb(BLUE) if n[0] < .5 else sh(BLUE, -.28), "matte", .012, .45, .35, 18)
    for a, l, h, c, w in ((205, .27, .12, CR, .070), (262, .25, .10, AM, .060), (320, .27, .16, ICE, .066), (20, .22, .1, WINE, .06), (120, .20, .12, CR, .06)):       # ends of cloth that stick out of the knot
        t = math.radians(a); d = A((math.cos(t), math.sin(t) * .9, 0)); b = A((SK[0], SK[1], .47)); chunk(*limb([b, b + d * l * .45 + A((0, 0, h)), b + d * l + A((0, 0, h * .55)), b + d * l * 1.12 + A((0, 0, -h * .5))], [.035, w, w * .9, .012], 8, .45), c, "matte", 0, .5, .2, 22, levels=1)
    chunk(*limb([(SK[0], SK[1], .43), (SK[0], SK[1], .52)], [.095, .080], 7), AM, "matte", .010, .5, .2)
    for o in tile("L", .19, .04): xf(o, rot=(-10, -12, 6)); xf(o, (SK[0] + .01, SK[1] - .255, .20))


# ------------------------------------------------------------------ beaten: wound up in her own scarf
def cocoon():
    m = 16
    for s in (-1, 1):                                        # toes that peep out
        k = len(ALL); P = lambda y, w, h, z0=.045: [(-w, y, z0), (w, y, z0), (w * .97, y, z0 + h * .6), (w * .5, y, z0 + h), (-w * .5, y, z0 + h), (-w * .97, y, z0 + h * .6)]
        chunk(*loft([P(.10, .12, .24), P(-.18, .13, .20), P(-.36, .115, .13), P(-.46, .05, .08)]), BOOT, "leather", 0, .5, .3, levels=1); chunk(*loft([[(x, y, z) for x, y in ((-.12, .1), (.12, .1), (.142, -.2), (.12, -.37), (.055, -.48), (-.055, -.48), (-.12, -.37), (-.142, -.2))] for z in (0, .055)]), "#9a5c36", "matte", 0, .4, .1, levels=1)
        for o in ALL[k:]: xf(o, rot=(0, 0, s * 20)); xf(o, (s * .19, 0, 0))
    B = [(.20, .34, .26, -4), (.42, .41, .29, 5), (.66, .475, .31, -5), (.92, .515, .33, 4), (1.18, .53, .33, -5), (1.44, .515, .32, 6), (1.68, .47, .30, -4), (1.88, .39, .25, 5)]
    for j, (z, r, h, a) in enumerate(B):                     # every turn is a band with a crease; the next one laps over it
        c0 = CR if j % 2 else "#b31c3c"; R = []; rr = r + (.012 if j % 2 else -.012)
        for dr, dz in ((-.10, -.54), (.012, -.50), (.030, .02), (-.060, .52)):
            R.append([(lambda x, y: (x, HY * min(1, z / 1.9) * .6 + y * .74, z + dz * h + x * math.tan(math.radians(a)) + .010 * math.sin(i * 1.2 + j)))(math.cos(TAU * (i + j % 2) / m) * (rr + dr), math.sin(TAU * (i + j % 2) / m) * (rr + dr)) for i in range(m)])
        chunk(*loft(R), lambda c, n, c0=c0: sh(c0, float(np.interp(n[0], (-.9, -.25, .3, .9), (.20, .06, -.10, -.30))) - .22 * smooth(-.15, -.55, n[2])), "matte", .012, .5, .16, 42, levels=1)
    k = len(ALL)                                             # hood round the cheeks, open in front
    V = [(0, -.030, -.395), (.085, -.020, -.40), (.215, .085, -.385), (.318, .235, -.31), (.362, .43, -.22), (.350, .66, -.19)]
    for s in (-1, 1):
        I_ = [(s * x, HY + y, HB + z) for x, z, y in V]; O = [(s * x, HY + y, HB + z) for x, y, z in ((0, -.37, -.26), (.18, -.36, -.235), (.37, -.24, -.10), (.475, -.10, .14), (.485, -.04, .44), (.425, -.03, .72))]; K_ = [(s * x, HY + y, HB + z) for x, y, z in ((0, .30, -.22), (.20, .30, -.2), (.34, .28, -.05), (.41, .30, .18), (.41, .32, .46), (.36, .30, .74))]
        N = [(x, y + .10, z) for x, y, z in I_]; v = [p for r in (N, I_, O, K_) for p in r]; f = [(j * 6 + i, j * 6 + i + 1, (j + 1) * 6 + i + 1, (j + 1) * 6 + i)[::s] for j in range(3) for i in range(5)] + [(3 * 6 + i, 3 * 6 + i + 1, i + 1, i)[::s] for i in range(5)] + [(0, 6, 12, 18)[::s], (23, 17, 11, 5)[::s]]
        chunk(v, f, lambda c, n: sh(CR, .20 - .32 * smooth(-.30, .30, c[0]) - .14 * smooth(-.1, -.5, n[2])), "matte", .012, .5, .2, 18, levels=1)
    for o in ALL[k:]: nod(o)
    for ch, x, z, r in (("A", -.20, 1.24, -14), ("R", .20, .80, 10)):
        for o in tile(ch, .235, .05): xf(o, rot=(0, r, 0)); xf(o, (x, -.50, z))
    E = [((.40, .02, .95), .15), ((.70, -.02, 1.08), .165), ((.90, .05, 1.42), .165), ((.86, .0, 1.80), .17), ((1.04, .05, 2.10), .185)]     # the loose end
    ribbon(*zip(*E), bands=[(3, .28, .50, "#f3f7fc"), (3, .62, .84, ICE)], fringe=.12); knot((.88, -.10, 1.02), "K", 8)


# ------------------------------------------------------------------ the white weasel
FURC, FUR2 = "#f3f8fe", "#c9d8ec"
wcol = lambda c, n: rgb(FURC) if n[0] < .35 else rgb(FUR2)


def weasel():
    q = lambda w, f, b, z, y: off(cham(w, f, b, z, w * .55), 0, y)
    chunk(*loft([q(.12, .10, .17, .0, .06), q(.165, .14, .21, .08, .06), q(.158, .135, .19, .24, .06), q(.112, .11, .125, .44, .015), q(.092, .095, .09, .66, -.045), q(.088, .09, .085, .86, -.09)]), wcol, "matte", .012, .3, .34, 20)
    for s in (-1, 1):
        haunch = [(.13, .02), (.20, .10), (.20, .22), (.10, .335), (-.05, .325), (-.145, .20), (-.13, .05), (-.05, .0)]; k = len(ALL)
        chunk(*loft([[(dx, y * w + .03, .155 + (z - .155) * w) for y, z in rounded(haunch, 2)] for dx, w in ((-.06, .9), (.0, 1.0), (.055, .62))]), wcol, "matte", .012, .3, .3, 30, levels=1)
        for o in ALL[k:]: xf(o, scale=(s, 1, 1)); xf(o, (s * .145, 0, 0))
        chunk(*loft([[(s * .165 + x * w, y, z) for x, z in ((-1, .0), (1, .0), (.9, h * .6), (.4, h), (-.4, h), (-.9, h * .6))] for y, w, h in ((.05, .050, .085), (-.17, .056, .080), (-.27, .040, .040))]), wcol, "matte", .008, .3, .2, 30, levels=1)
        chunk(*limb([(s * .075, -.08, .63), (s * .125, -.17, .52), (s * .075, -.27, .555), (s * .055, -.32, .52)], [.042, .044, .033, .018], 8), wcol, "matte", 0, .3, .3, 20, levels=1)     # paws held up
    m = 18
    chunk(*loft([[(math.cos(TAU * (i + .5) / m) * (.108 + dr), -.085 + math.sin(TAU * (i + .5) / m) * (.108 + dr), .79 + dz + .02 * math.cos(TAU * i / 4.5)) for i in range(m)] for dr, dz in ((-.05, -.07), (.02, -.06), (.045, .01), (.0, .07), (-.05, .06))], closed=True), lambda c, n: sh(CR, .14) if n[0] < -.2 else rgb(CR) if n[0] < .5 else sh(CR, -.26), "matte", .009, .5, .2, 22, levels=1)
    E = [((.08, .02, .80), .050), ((.21, .07, .86), .056), ((.33, .04, .81), .060), ((.45, .09, .92), .070), ((.54, .07, .98), .074)]
    ribbon(*zip(*E), th=.012, bands=[(3, .3, .7, "#f3f7fc")], fringe=.055)


def weasel_head():
    chunk(*limb([(0, -.085, .78), (0, -.11, .95)], [.084, .092], 7), FURC, "matte", .006, .3, .2, 20)
    R = [(.12, .070, .045, .055, .985), (.02, .128, .072, .095, .99), (-.13, .146, .078, .108, .985), (-.26, .102, .066, .078, .962), (-.39, .056, .046, .046, .943), (-.455, .032, .028, .026, .94)]          # y, half width, below, above, middle
    chunk(*loft([[(w * .60, y, c - d), (w, y, c - d * .2), (w * .92, y, c + u * .55), (w * .42, y, c + u), (-w * .42, y, c + u), (-w * .92, y, c + u * .55), (-w, y, c - d * .2), (-w * .60, y, c - d)] for y, w, d, u, c in R]), wcol, "matte", .010, .3, .30, 18)
    chunk(*limb([(0, -.435, .952), (0, -.488, .957)], [.040, .026], 6, up=(0, 0, 1)), "#2b2140", "leather", .006, .6, .1)
    chunk(*plate([(x, -.40, z) for x, z in ((-.045, .905), (0, .918), (.045, .905), (.02, .893), (-.02, .893))], .03), "#2b2140", "matte", 0, 0, 0)
    for s in (-1, 1):
        k = len(ALL); chunk(*slab([(-.055, -.03), (.055, -.03), (.060, .045), (.025, .095), (-.025, .095), (-.060, .045)], .05), wcol, "matte", .008, .3, .25, 60, levels=1); chunk(*slab([(-.030, -.02), (.030, -.02), (.034, .035), (.012, .062), (-.012, .062), (-.034, .035)], .02, -.026), "#eda0a8", "matte", 0, 0, .2)
        for o in ALL[k:]: xf(o, rot=(0, s * 22, s * 16), scale=.80); xf(o, (s * .105, -.01, 1.065))
        k = len(ALL); chunk(*slab(oct_(0, 0, .044, 8), .03), "#1c0c18", "eye", .004, .4, 0); chunk(*slab(oct_(-.012 * s - .004, .014, .013, 6), .02, -.013), "#ffffff", "glow", 0, 0, 0)
        for o in ALL[k:]: xf(o, rot=(-14, 0, s * 50)); xf(o, (s * .108, -.225, 1.016))


def weasel_tail():
    P = [(0, .17, .07), (.10, .36, .065), (.30, .43, .09), (.47, .38, .19), (.555, .34, .33), (.565, .32, .45)]; w = [.055, .075, .088, .092, .084, .070]
    chunk(*limb(P, w, 10), wcol, "matte", .010, .3, .25, 20, levels=1)
    chunk(*limb([(.566, .32, .42), (.568, .32, .49), (.60, .32, .59), (.66, .32, .68)], [.070, .082, .058, .004], 10), "#2b2140", "matte", .008, .6, .2, 20, levels=1)


def blank_tile():                                           # the game writes the letter on it
    h = .12; chunk(*slab([(-h * .86, -h), (h * .86, -h), (h * .86, h), (-h * .86, h)], .05), "#fff6dc", "matte", .014, .5, .2); xf(ALL[-1], (0, -.50, .80))


if __name__ == "__main__":
    reset(); random.seed(4); np.random.seed(4); e = (0, fy(.52), HB + .52)
    G = [group("legs", legs, (.10, 0, 1.08)), group("body", body, (.08, 0, 1.08)), group("head", head, NK), group("mask", mask, (0, HY, HB + .15)), group("hat", hat, HATP), group("braid", braid, BR[0]), group("eyesMad", eyes_mad, e), group("eyesWide", eyes_wide, e), group("shame", shame, (0, HY, HB + .2)), group("sack", sack, SK), group("cocoon", cocoon)]
    for s, k in SIDES: G += [group("brow" + k, lambda: brow(s), (s * .19, fy(.62), HB + .62)), group("armUp" + k, lambda: arm_up(k), tuple(ARM[k][0])), group("armLo" + k, lambda: arm_lo(k), tuple(ARM[k][1]))]
    G += [group("tail%d" % j, lambda: tail(j), TP[2 * j - 2][0]) for j in range(1, 6)]
    G += [group("pet", weasel, (0, 0, .30)), group("petHead", weasel_head, (0, -.09, .86)), group("petTail", weasel_tail, (0, .17, .07)), group("petTile", blank_tile, (0, -.50, .90))]
    for g in G:
        if g.name in ("head", "mask", "hat", "shame") or g.name[:4] in ("eyes", "brow"): g["piv"] = tuple(nod(g) @ Vector(g["piv"]))
    if "draft" not in sys.argv:
        face = ["head", "hat", "browL", "browR"]; man = ["legs", "body", "head", "mask", "hat", "braid", "armUpL", "armUpR", "armLoL", "armLoR", "browL", "browR"]; tl = ["tail%d" % j for j in range(1, 6)]; pet = ["pet", "petHead", "petTail"]
        bake([([n for n in man if n != "head"] + ["eyesMad"], man), (["head", "eyesWide", "shame"], face), (tl, tl + ["body", "head"]), (["sack"], ["sack"]), (["cocoon"], ["cocoon", "head"]), (pet, pet), (["petTile"], [])])
    finish(G, sys.argv[1])
    for o in G: c = coords(o); print("%-9s %5d tris  pivot %s  min %s max %s" % (o.name, tris([o]), tuple(round(v, 2) for v in o.location), np.round(c.min(0), 2), np.round(c.max(0), 2)))
