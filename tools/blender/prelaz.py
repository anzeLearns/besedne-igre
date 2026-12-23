"""World "prelaz": the snowy mountain pass of Roparica Zala at a cold dawn, in the carved style.
Used by worlds.py; positions are given as seen on the stage plane, X/Z push them back to depth y."""
import math, random
import bpy
import numpy as np
from mathutils import Vector
from lib import *
import carved as K; K.FLAT = True
from carved import loft, cham, limb, slab, xf, timber

D, CZ = 17.0, 2.1
X = lambda x, y: x * (y + D) / D
Z = lambda z, y: CZ + (z - CZ) * (y + D) / D
SNOW, SNOW2, LOG, LOG2, DARK = "#dfeaf8", "#a9c0e4", "#8a5647", "#5a3548", "#33264a"
SUN = (2.72, 2.72)                                          # where the sun stands on the stage plane
GORGE = (1.05, 4.05, 15.0)                                  # bridge posts left and right (stage x) and their depth


def flat(P, col, e=.8, y=None):
    """painted polygon far behind the stage; points in stage units when y is given"""
    V = [(X(a, y), y, Z(b, y)) for a, b in P] if y is not None else P
    o = make(V, [tuple(range(len(V)))], smooth_shade=False); o.data.materials.clear(); o.data.materials.append(material(1, 0, e)); paint(o, col); o.visible_shadow = False; return o


def keep(n):
    """everything carved since n becomes one library object that `inst` can repeat"""
    import worlds as W
    o = join(K.ALL[n:]); del K.ALL[n:]; return W.lib_(o)


def backdrop():
    Y = 100; sx, sz = SUN
    ramp = lambda z, d: mix(mix(mix(mix(rgb("#ffd9a8"), rgb("#f0b6b4"), smooth(.5, 1.1, d)), rgb("#8ba9de"), smooth(.95, 1.75, d)), rgb("#3e64b4"), smooth(1.6, 3.0, d)), rgb("#243c8c"), smooth(3.0, 5.6, d))
    n = 40; R = [0, .7, 1.1, 1.5, 2.0, 2.6, 3.3, 4.2, 5.4, 7.5, 13]
    for k in range(n):                                       # broad pale rays round the sun
        for r0, r1 in zip(R, R[1:]):
            a0, a1 = TAU * k / n, TAU * (k + 1) / n; P = [(sx + math.cos(a) * r * 1.12, sz + math.sin(a) * r) for a, r in ((a0, r0), (a0, r1), (a1, r1), (a1, r0))]
            V = [(X(a, Y + 20), Y + 20, Z(b, Y + 20)) for a, b in (P[1:] if r0 == 0 else P)]
            o = make(V, [tuple(range(len(V)))], smooth_shade=False); o.data.materials.clear(); o.data.materials.append(material(1, 0, .60)); t = 1.09 if k % 2 else .95; o.visible_shadow = False
            paint(o, lambda q, t=t: np.array([np.clip(np.array(ramp(0, math.hypot((p[0] * D / (p[1] + D) - sx) / 1.12, CZ + (p[2] - CZ) * D / (p[1] + D) - sz))) * t * (1 - .50 * float(smooth(2.9, 5.0, p[0] * D / (p[1] + D)))), 0, 1) for p in q]))
    r = random.Random(5)
    for q, c, e, y in ((.86, "#ffcf98", .62, 118), (.66, "#ffe2b4", .8, 116), (.50, "#fff2d2", .92, 114)): flat([(sx + math.cos(TAU * i / 18) * q * r.uniform(.97, 1.02), sz + math.sin(TAU * i / 18) * q * r.uniform(.97, 1.02)) for i in range(18)], c, e, y)
    for x, z, w, c in ((-2.5, 4.75, 1.3, "#4a6cb4"), (4.6, 4.55, 1.5, "#3f5fa8"), (6.9, 3.95, 1.7, "#4a69ad"), (7.3, 5.05, 1.2, "#34539a"), (1.9, 5.0, .9, "#4c6fb8"), (4.4, 3.45, .8, "#b79cc4"), (-2.4, 3.6, .8, "#7f98cc")):          # long flat clouds
        flat([(x - w * .5, z), (x - w * .25, z + .06 * w), (x - w * .04, z + .06 * w), (x + w * .10, z + .115 * w), (x + w * .28, z + .05 * w), (x + w * .5, z), (x + w * .15, z - .03 * w), (x - w * .2, z - .025 * w)], c, .58, 112)
    v = random.Random(3)
    for z, c, y in ((1.96, "#a9bfe6", 104.5), (1.97, "#9fb8e6", 91), (1.76, "#83a0d8", 90), (1.50, "#6586c8", 88), (1.18, "#466ab2", 86), (.86, "#2d4a92", 84)):     # the valley sinks into blue mist
        P = [(-5 + i * .45, z + (v.uniform(.02, .16) if i % 2 else -v.uniform(0, .06)) * (y < 100)) for i in range(34)]; flat(P + [(10, -2), (-5, -2)], c, .56, y)
    r = random.Random(11); x = -5.0                          # far range
    while x < 10.5:
        h = r.uniform(.55, 1.25) * (1.0 if x < 4.4 else .8); w = .95; b = (x, 1.9 + h); L, M, N = (x - w, 1.7), (x + w, 1.7), (x + .15, 1.7); m = lambda p, t: (b[0] + (p[0] - b[0]) * t, b[1] + (p[1] - b[1]) * t); y = 105 - .1 * len(bpy.data.objects) % 3
        dim = float(smooth(3.4, 5.5, x)); c = lambda a, q: mix(rgb(a), rgb(q), dim)
        flat([L, b, N], c("#7d9dd2", "#5674b4"), .58, y); flat([b, M, N], c("#a3b9e0", "#6c88c4"), .58, y); flat([b, m(M, .34), m(N, .24), m((x - .4, 1.7), .32), m(L, .22)], c("#e2ebf8", "#a4badf"), .6, y - .2); x += r.uniform(.55, .95)


def triglav(x, z, k):
    """broad pyramid with two lower shoulders: three peaks, dawn light from the right"""
    r_, L, S, M, y = "#5f7fb4", "#ffd6bd", "#7698ce", "#c2d6ef", 92; q = lambda P, c, e, d=0: flat([(x + a * k, z - b * k) for a, b in P], c, e, y - d)
    q([(-470, 0), (-392, -96), (-330, -128), (-268, -232), (-218, -300), (-172, -226), (-134, -270), (-60, -392), (-6, -448), (44, -398), (96, -310), (134, -280), (176, -322), (214, -296), (268, -204), (340, -140), (404, -84), (480, 0)], S, .60)
    for P, c in (([(-6, -448), (44, -398), (96, -310), (134, -280), (110, -200), (150, -90), (60, 0), (10, -120), (30, -240), (-10, -330)], L), ([(-6, -448), (-10, -330), (30, -240), (10, -120), (60, 0), (-120, 0), (-100, -150), (-60, -240), (-60, -392)], M), ([(-218, -300), (-172, -226), (-134, -270), (-180, -150), (-240, -60), (-200, -170)], L), ([(176, -322), (214, -296), (268, -204), (340, -140), (404, -84), (480, 0), (330, 0), (250, -110), (210, -200)], L), ([(176, -322), (210, -200), (250, -110), (330, 0), (60, 0), (150, -90), (110, -200), (134, -280)], M),
                 ([(-134, -270), (-60, -392), (-60, -240), (-100, -150), (-150, -120)], "#8fafdd"), ([(-392, -96), (-330, -128), (-268, -232), (-290, -120), (-340, -30)], "#9ab6e2")): q(P, c, .66 if c == L else .62, .4)
    for R in ([(-60, -240), (-10, -330), (4, -250), (-30, -170), (-22, -90), (-70, -60), (-100, -150)], [(30, -240), (76, -300), (92, -220), (70, -150), (96, -70), (50, -40), (10, -120)], [(-268, -232), (-228, -190), (-250, -110), (-300, -60), (-330, -128)], [(210, -200), (250, -190), (292, -100), (270, -50), (240, -110)], [(134, -200), (166, -240), (190, -160), (176, -80), (150, -90)]):
        q(R, r_, .58, .8); q([R[0], R[1], R[2], ((R[2][0] + R[-1][0]) / 2, (R[2][1] + R[-1][1]) / 2)], "#7f9ed0", .60, 1.2)
    E = [(-6, -448), (44, -398), (96, -310), (134, -280), (176, -322), (214, -296), (268, -204), (340, -140)]; q(E + [(a - 5, b + 9) for a, b in E[::-1]], "#fff4e6", .9, 1.6)


def pine(seed, c="#27457c", c2="#1b3264", tiers=4):
    """fir of ragged pyramids, each with a cap of snow"""
    r = random.Random(seed); n0 = len(K.ALL); m = 12; K.chunk(*limb([(0, 0, -.2), (0, 0, .6)], [.11, .09], 6), "#4a3148", "wood", 0, 0, .2)
    for i in range(tiers):
        w = .80 * (1 - i / (tiers + .35)); z = .34 + i * .56; h = .98 - i * .06; a0 = r.uniform(0, 1); tip = (r.uniform(-.03, .03), 0, z + h)
        ring = lambda q, dz, j: [(math.cos(TAU * (k + a0) / m) * q * (1.10 if k % 2 else .84), math.sin(TAU * (k + a0) / m) * q * (1.10 if k % 2 else .84), z + dz + (-j if k % 2 else j)) for k in range(m)]
        K.chunk(*loft([ring(w * .55, .10, 0), ring(w, 0, .055), [(tip[0] + math.cos(TAU * k / m) * .02, tip[1] + math.sin(TAU * k / m) * .02, tip[2]) for k in range(m)]]), lambda p, q: rgb(c) if q[0] < .25 else rgb(c2), "matte", 0, 0, .45)
        f = lambda t, u: [(math.cos(TAU * (k + a0) / m) * (w * (1 - t) + .035) * (1.10 if k % 2 else .84), math.sin(TAU * (k + a0) / m) * (w * (1 - t) + .035) * (1.10 if k % 2 else .84), z + h * t + (u * (-.13 if k % 2 else .10) if u else .02) + .01) for k in range(m)]
        K.chunk(*loft([f(.34, 1), f(.62, 0), [(tip[0] + math.cos(TAU * k / m) * .012, tip[1] + math.sin(TAU * k / m) * .012, tip[2] + .05) for k in range(m)]]), lambda p, q: rgb(SNOW) if q[0] < .3 else rgb("#8fa9d6"), "matte", 0, 0, .15)
    return keep(n0)


def lump(P, z, h, col=SNOW, col2=SNOW2):
    """cushion of snow over an outline, faceted"""
    c = np.mean(P, axis=0); f = lambda s, dz: [(c[0] + (x - c[0]) * s, c[1] + (y - c[1]) * s, z + dz) for x, y in P]
    return K.chunk(*loft([f(.96, -.02), f(1.04, h * .35), f(.80, h * .85), f(.40, h)]), lambda p, n: rgb(col) if n[0] < .35 else rgb(col2), "matte", .012, .3, .25, 25)


def hut():
    """log cabin, front towards -Y, middle of the wall at the origin; a warm window"""
    n0 = len(K.ALL); extra = []; w, d, rows, r = 1.75, 2.6, 8, .155
    for i in range(rows):
        z = .12 + i * r * 1.86
        for y in (0, d): K.chunk(*limb([(-w - .30, y, z), (w + .30, y, z)], [r, r], 8, up=(0, 0, 1), roll=.39), LOG if i % 2 else "#7d4c42", "wood", .012, .4, .1, 60)
        for s in (-1, 1): K.chunk(*limb([(s * w, -.30, z + r * .93), (s * w, d + .3, z + r * .93)], [r, r], 8, up=(0, 0, 1), roll=.39), LOG if i % 2 else "#7d4c42", "wood", .012, .4, .1, 60); K.chunk(*limb([(s * w, -.315, z + r * .93), (s * w, -.33, z + r * .93)], [r * .72, r * .66], 8, up=(0, 0, 1), roll=.39), "#c98f62", "wood", 0, 0, 0)
    H = .12 + rows * r * 1.86; T = 1.35
    K.chunk(*slab([(-w - .02, H - .2), (w + .02, H - .2), (0, H + T)], .16, .02), LOG2, "wood", .015, .4, .2)
    for i in range(4): timber(2 * w * (1 - (i + .3) / 5), .12, .20, (0, -.10, H + .02 + i * .26), col=LOG if i % 2 else "#7d4c42", strokes=0, st=3)
    for s in (-1, 1):                                        # roof boards and the thick snow on them
        a = [(0, H + T + .12), (s * (w + .72), H - .46), (s * (w + .72), H - .60), (0, H + T - .04)]; K.chunk(*slab(a, d + 1.3, d / 2 - .1), "#6a4152", "wood", .012, .4, .1)
        q = [(0, H + T + .46), (s * .10, H + T + .47), (s * (w + .50), H - .06), (s * (w + .84), H - .30), (s * (w + .86), H - .44), (s * (w + .70), H - .45), (0, H + T + .11)]; K.chunk(*slab(q, d + 1.5, d / 2 - .1), "#cfdef2" if s < 0 else "#93add8", "matte", .05, .35, .1)
    for i, (x, l) in enumerate(((-1.95, .30), (-1.6, .20), (-1.1, .26), (-.55, .18), (.5, .24), (1.0, .32), (1.5, .2), (2.0, .3))): z = H + T + .10 - abs(x) * (T + .56) / (w + .72); K.chunk(*limb([(x, -.86, z + .03), (x, -.86, z - l)], [.05, .003], 5), "#c9dcf4", "matte", 0, 0, 0)       # icicles
    K.chunk(*loft([cham(.24, .24, .24, z, .04) for z in (H + .4, H + 2.0)]), "#5b4260", "matte", .02, .5, .2); xf(K.ALL[-1], (1.0, 1.4, 0)); lump([(.70, 1.08), (1.3, 1.08), (1.33, 1.72), (.68, 1.72)], H + 2.0, .22)
    def lit(P, dd, y, c, e): V, F = slab(P, dd, y); o = make(V, F, smooth_shade=False); o.data.materials.clear(); o.data.materials.append(material(.4, 0, e)); paint(o, c); extra.append(o)
    bx = lambda x0, x1, z0, z1: [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    K.chunk(*slab(bx(-1.18, -.02, .78, 1.80), .16, -.14), "#3a2238", "wood", .02, .5, .1); lit(bx(-1.06, -.14, .90, 1.68), .05, -.23, "#ffb347", 1.15)
    for q in (bx(-.63, -.57, .9, 1.68), bx(-1.06, -.14, 1.26, 1.32)): K.chunk(*slab(q, .05, -.27), "#3a2238", "wood", 0, 0, 0)
    lump([(-1.30, -.42), (.10, -.42), (.10, -.12), (-1.30, -.12)], .74, .13)
    K.chunk(*slab(bx(.50, 1.34, .0, 1.76), .14, -.15), "#4a2d44", "wood", .02, .5, .1)
    for i in range(3): K.chunk(*slab(bx(.58 + i * .23, .79 + i * .23, .05, 1.66), .08, -.22), "#6a4048", "wood", .012, .4, .2)
    o = join(K.ALL[n0:] + extra); del K.ALL[n0:]; import worlds as W; return W.lib_(o)


A, FOLDS = np.array, (.0, -.12, -.44, -.04)
lerp = lambda a, b, t: A(a, float) * (1 - t) + A(b, float) * t


def sh(c, s):
    """facet shades of the drawing: warm white in the light, cold navy in the shade"""
    return mix(rgb(c), rgb("#fff3e4" if s > 0 else "#1c2150"), min(abs(s), 1))


def spike(a, b, tip, d=.022):
    """one tooth of fringe between a and b"""
    V = [a, b, tip, lerp(a, b, .5) + A((0, d, 0))]
    return V, [(0, 1, 2), (1, 3, 2), (3, 0, 2), (1, 0, 3)]


def ribbon(E, col, th=.028, bands=(), fringe=0, cyc=FOLDS, k0=0):
    """cloth from folds (centre, half width, along); the front is broken along the middle"""
    S = []
    for p, w, t in E: p = A(p, float); n = A((-t[2], 0, t[0])); S.append([p + n * w, p + n * w * .25 + A((0, -th - .018, 0)), p - n * w, p + n * w * .25 + A((0, th * .6, 0))])
    def P(i, u): return [lerp(a, b, u) for a, b in zip(S[i], S[i + 1])]
    for i in range(len(E) - 1):
        cut = sorted([0, 1] + [u for j, a, b, _ in bands if j == i for u in (a, b)]); s = cyc[(i + k0) % len(cyc)]
        for a, b in zip(cut, cut[1:]):
            c = next((q for j, x, y, q in bands if j == i and x <= (a + b) / 2 <= y), col)
            K.chunk(*loft([P(i, a), P(i, b)]), lambda q, m, c=c: sh(c, s + (.05 if m[2] > .12 else -.10 if m[2] < -.12 else 0)), "matte", .009 if len(cut) == 2 else .004, .4, .10, 25)
    if fringe:
        a, b = S[-1][0], S[-1][2]; t = A(E[-1][2])
        for k in range(7): p, q = lerp(a, b, (k + .06) / 7), lerp(a, b, (k + .94) / 7); K.chunk(*spike(p, q, lerp(p, q, .5) + t * fringe * (1 if k % 2 else .72), .03), sh(col, .1 if k % 2 else -.1), "matte", 0, 0, 0)


def pole(cols, seed=0):
    """leaning pole with tattered scarves, the wind blows to the right"""
    n0 = len(K.ALL); r = random.Random(seed); K.chunk(*limb([(0, 0, -.2), (.02, 0, 1.4), (-.02, 0, 2.75)], [.085, .075, .062], 6), "#7a4d48", "wood", .010, .5, .3); lump([(math.cos(TAU * i / 6) * .10 - .02, math.sin(TAU * i / 6) * .10) for i in range(6)], 2.73, .13)
    lump([(math.cos(TAU * i / 8) * .42 * r.uniform(.8, 1.15), math.sin(TAU * i / 8) * .32) for i in range(8)], -.05, .24)
    for i, c in enumerate(cols):
        z = 2.45 - i * .62; m = (1, .8, .9)[i]; P = [(0, 0, z), (.42 * m, -.10, z + .10), (.86 * m, .06, z - .05), (1.30 * m, -.08, z + .14), (1.62 * m, .04, z + .06)]
        ribbon([(p, w, (1, 0, .05)) for p, w in zip(P, (.13, .17, .15, .18, .12))], c, .02, [(1, .3, .6, "#eef4fb")], .13)
        K.chunk(*loft([[(math.cos(TAU * k / 7) * .125, math.sin(TAU * k / 7) * .125, z + dz) for k in range(7)] for dz in (-.15, .15)]), sh(c, -.12), "matte", .012, .5, .2)
    return keep(n0)


def bridge(h):
    """hanging bridge from bank to bank"""
    x0, x1, y = X(GORGE[0], GORGE[2]), X(GORGE[1], GORGE[2]), GORGE[2]; n = 22; z0 = h(x0, y) + .10; xx = lambda t: x0 + (x1 - x0) * t; dip = lambda t: z0 - 3.4 * t * (1 - t) * .80; random.seed(8)
    for i in range(n):
        t = (i + .5) / n; timber(1.5, (x1 - x0) / n * .84, .09, (xx(t), y, dip(t)), (0, 0, 90), "#a0694f" if i % 3 else "#87564c", strokes=0, st=3, bev=.012)
        if i % 4 == 1: lump([(xx(t) - .10, y - .7), (xx(t) + .10, y - .7), (xx(t) + .10, y + .3), (xx(t) - .10, y + .3)], dip(t) + .05, .07)
    for s in (-1, 1):
        T = lambda t: dip(t) + 1.12 - .22 * math.sin(math.pi * t); K.rope([(xx(t), y + s * .74, T(t)) for t in np.linspace(0, 1, 9)], .065, False, "#d9b06c", .16, .4); K.rope([(xx(t), y + s * .74, dip(t) - .02) for t in np.linspace(0, 1, 9)], .05, False, "#b98d55", .2, .4)
        for i in range(1, 11): t = i / 11; K.chunk(*limb([(xx(t), y + s * .74, T(t)), (xx(t), y + s * .74, dip(t))], [.030, .030], 5), "#d9b06c", "matte", 0, 0, 0)
        for x in (x0, x1): timber(2.3, .26, .26, (x, y + s * .74, z0 + .82), (0, 90, 0), "#7d4c48", strokes=0, st=3, bev=.03); lump([(x + a, y + s * .74 + b) for a, b in ((-.17, -.17), (.17, -.17), (.17, .17), (-.17, .17))], z0 + 1.96, .20)


def world():
    import worlds as W
    W.R.seed(11); K.ALL.clear(); inst, clearing, scatter = W.inst, W.clearing, W.scatter
    W.sky("#3f66b8", "#9db8e6", "#5f82c4", .62, "#6a8cd0")
    W.sun(2.5, 32, -42, "#ffe2c4", 3)                       # key light that matches the figures
    s = bpy.data.objects.new("back", bpy.data.lights.new("back", "SUN")); s.data.energy, s.data.color, s.data.angle = .2, rgb("#ffb27a"), .08
    s.rotation_euler = Vector((.20, 1, .24)).to_track_quat("Z", "Y").to_euler(); bpy.context.collection.objects.link(s)
    W.area((-7, -14, 9), (0, 2, 1), 700, "#a9c4ff", 9)
    backdrop(); triglav(.10, 1.95, .00685)
    gx, gw, gy = (GORGE[0] + GORGE[1]) / 2, (GORGE[1] - GORGE[0]) / 2, GORGE[2]
    def gorge(x, y):
        """1 in the middle of the gorge; it opens away from the viewer"""
        sx = x * D / (y + D); w = gw * .93 * float(smooth(7.8, 14.5, y)); return float(smooth(w, w * .62, abs(sx - gx - .10 * math.sin(y * .9)))) if w > .05 else 0.0
    def bank(x, y): return 1.0 * float(smooth(9.5, 14.5, y) * smooth(5.2, 4.5, x * D / (y + D)))
    def h(x, y): return .26 * clearing(x, y, 4, 9) * W._n(x, y, .20, 3) + max(0, y - 20) * .035 + bank(x, y) - 7.5 * gorge(x, y)
    def col(q):
        n = fbm(q * (.7, 1.5, 1), .30, 2, 4); y = q[:, 1]; sx = q[:, 0] * D / (y + D)
        c = mix(np.tile(np.array(rgb("#a3bee6")), (len(q), 1)), rgb("#8cabdb"), smooth(-.05, .0, n)); c = mix(c, rgb("#bdd2ef"), smooth(.14, .18, fbm(q * (.6, 1.6, 1), .42, 2, 9)))
        c = mix(c, rgb("#d5e1f4"), .65 * smooth(4, 26, y)); c = mix(c, rgb("#e8c4c0"), .35 * smooth(8, 30, y) * smooth(3.0, .8, np.abs(sx - SUN[0])))
        c = mix(c, rgb("#4569ab"), .80 * smooth(-1.5, -9.5, y)); c = mix(c, rgb("#4f74b4"), .62 * smooth(3.3, 5.2, sx) * smooth(16, 6, y))
        return mix(c, mix(rgb("#5a7cbc"), rgb("#22306a"), np.clip((-.6 - q[:, 2]) / 4, 0, 1)), np.array([smooth(.06, .16, gorge(a, b)) for a, b in q[:, :2]]))
    g = W.terrain(h, col, rough=1); g.data.polygons.foreach_set("use_smooth", [False] * len(g.data.polygons))
    # rock teeth along both edges of the gorge
    r = random.Random(9); rocks = []
    for i in range(5):
        n0 = len(K.ALL); m = 7; K.chunk(*loft([[(math.cos(TAU * j / m) * q * r.uniform(.8, 1.2), math.sin(TAU * j / m) * q * r.uniform(.8, 1.2), z) for j in range(m)] for q, z in ((.62, -.6), (.60, .10), (.36, .50))]), lambda p, n: rgb("#7d9bd0") if n[0] < .1 else rgb("#4f6cab"), "matte", .03, .5, .5, 20)
        lump([(math.cos(TAU * j / m) * .42 * r.uniform(.85, 1.15), math.sin(TAU * j / m) * .42) for j in range(m)], .44, .20); rocks.append(keep(n0))
    for i in range(16):
        y = 10.2 + i * .75; w = gw * .93 * float(smooth(7.8, 14.5, y)); sd = -1 if i % 2 else 1
        if abs(y - gy) > .9: x = gx + sd * (w + .02) + .10 * math.sin(y * .9); inst(rocks[i % 5], (X(x, y), y, h(X(x + sd * .15, y), y) - .12), r.uniform(0, 360), r.uniform(.45, .85))
    n0 = len(K.ALL); bridge(lambda x, y: 1.1); K_ = join(K.ALL[n0:]); del K.ALL[n0:]
    # woods: a belt in the distance, single firs in front
    F = [pine(i, *(("#3a5c9c", "#2b4783"), ("#33528f", "#263f78"))[i % 2], 4) for i in range(4)]; N = [pine(20 + i, "#25427c", "#182d5e", 5) for i in range(3)]
    q = random.Random(4); x = -4.4
    while x < 9.6:
        x += q.uniform(.17, .34); y = q.uniform(24, 34)
        if not GORGE[0] + .12 < x < GORGE[1] - .10: inst(F[q.randrange(4)], (X(x, y), y, h(X(x, y), y) - .1), q.uniform(0, 360), q.uniform(.78, 1.30) * (1.12 if x < -1.9 or x > 4.4 else .92))
    for x, y, s, i in ((-3.35, 6.5, 1.75, 0), (-2.62, 13, 1.55, 1), (-3.9, 11, 1.9, 2), (-1.95, 19, 1.35, 0), (4.72, 15, 1.45, 1), (7.95, 6.0, 2.05, 2), (8.3, 11, 2.3, 0), (5.1, 20, 1.6, 2), (7.2, 18, 1.9, 1), (-3.75, 1.4, .95, 1), (8.35, .2, 1.1, 0)): inst(N[i], (X(x, y), y, h(X(x, y), y) - .08), x * 90, s)
    inst(hut(), (X(6.35, 9.5), 9.5, h(X(6.35, 9.5), 9.5) - .05), -8, 1.0)
    P = [pole(("#4f7fba", "#ffb52e"), 1), pole(("#cf2140", "#8fc7e6", "#ffb52e"), 2)]
    for x, y, i, s, rz in ((-3.12, 3.6, 0, .92, 4), (4.66, 6.0, 1, .92, -4)): inst(P[i], (X(x, y), y, h(X(x, y), y)), rz, s, 0, -4)
    # drifts and stones at the edges, the middle stays calm
    dr = []
    for i in range(4): n0 = len(K.ALL); lump([(math.cos(TAU * j / 9) * 1.2 * r.uniform(.8, 1.2), math.sin(TAU * j / 9) * .55 * r.uniform(.8, 1.2)) for j in range(9)], -.10, .28, "#8facdb", "#6d8ec8"); dr.append(keep(n0))
    scatter(dr, 24, h, (-8, 15), (-1.5, 15), (.5, 1.25), lambda x, y: clearing(x, y, 3.4, 5) > .6 and gorge(x, y) < .01 and gorge(x + 1, y) < .01 and gorge(x - 1, y) < .01, .06)
    scatter(rocks, 14, h, (-8, 15), (-9, 13), (.25, .55), lambda x, y: clearing(x, y, 3.6, 5) > .7 and gorge(x, y) < .01)
    return dict(fog=("#a9c0ea", 24, .013, .42), skyfog=0, ev=.10)
