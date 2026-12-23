"""Lopov Groga, his sack and Jaka the vulture.  python groga.py out.glb
Feet at 0, everybody faces -Y."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from melt import *

COAT, COAT2, PLUM, RED, SKIN, SKIN2, INKY, GLOVE, GOLD = "#4a3068", "#3a2452", "#8a2152", "#c22a55", "#dba585", "#b97c60", "#2d1b3a", "#7a5636", "#ffc12e"
NK, HB = 2.06, 2.12                                         # neck joint, chin
HS = [(.00, .10, .37, .06, .035), (.14, .21, .42, .16, .07), (.40, .30, .40, .24, .10), (.68, .345, .36, .27, .11), (.86, .33, .33, .26, .11)]
fy = lambda z: -float(np.interp(z - HB, [h[0] for h in HS], [h[2] for h in HS]))
hw = lambda z: float(np.interp(z - HB, [h[0] for h in HS], [h[1] for h in HS]))
SIDES = ((1, "L"), (-1, "R"))


def legs():
    for s, n in SIDES:
        q = lambda x, w, f, b, z: cham(w, f, b, z, w * .4, dx=s * x)
        chunk(*loft([q(.20, .085, .09, .09, .26), q(.185, .105, .11, .11, .62), q(.15, .135, .15, .15, 1.12)]), lambda c, nn, s=s: rgb("#5a4a80") if nn[1] < -.6 and abs(c[0] - s * .185) < .05 else rgb("#3b2f5c"), "matte", .012, .4, .3, 25)
        k = len(ALL); P = lambda y, w, h, z0=.03: [(-w, y, z0), (w, y, z0), (w * .95, y, z0 + h * .55), (w * .45, y, z0 + h), (-w * .45, y, z0 + h), (-w * .95, y, z0 + h * .55)]
        chunk(*loft([cham(.115, .12, .12, .16, .05), cham(.105, .11, .11, .34, .045), cham(.135, .14, .14, .44, .05)]), INKY, "leather", .012, .6, .3, 25)
        chunk(*loft([P(.13, .10, .17), P(-.04, .115, .22), P(-.22, .105, .13), P(-.44, .055, .07), P(-.62, .012, .045, .055)]), INKY, "leather", .010, .6, .3, 22)
        chunk(*slab([(-.11, 0), (.11, 0), (.10, .035), (-.10, .035)], .30, -.02), "#a5764a", "matte", .006, .3, 0)
        for o in ALL[k:]: xf(o, rot=(0, 0, s * 30)); xf(o, (s * .205, 0, 0))


ROWS = [(2.06, .27, .17, .19, .13, .07), (1.92, .46, .25, .25, .19, .12), (1.62, .39, .27, .26, .21, .13), (1.28, .335, .25, .26, .20, .11), (.92, .47, .31, .42, .30, .14), (.46, .64, .34, .58, .45, .18)]
rw = lambda z, i: float(np.interp(-z, [-r[0] for r in ROWS], [r[i] for r in ROWS]))


def body():
    vest = chunk(*loft([cham(w, f, b, z, c) for z, w, f, b, c in ((1.00, .25, .19, .2, .08), (1.28, .29, .23, .2, .09), (1.62, .34, .25, .2, .10), (1.92, .40, .22, .2, .12), (2.08, .20, .15, .15, .07))]), PLUM, "matte", .016, .35, .35, 35)
    chunk(*slab([(-.27, 1.12), (.27, 1.12), (.21, 1.0), (0, .86), (-.21, 1.0)], .10, -.17), PLUM, "matte", .014, .35, .3)
    V = []                                                  # long coat, open in front, ragged hem
    for j, (z, w, f, b, g, c) in enumerate(ROWS):
        P = [(g, -f), (w - c * .8, -f * .98), (w, -f * .35), (w, b * .45), (w - c, b), (w * .33, b * 1.02), (0, b)]
        d = [.10, -.09, .07, -.10, .05, -.09, .06] if j == len(ROWS) - 1 else [0] * 7; P = [(x, y, z + e) for (x, y), e in zip(P, d)]
        V += P + [(-x, y, q) for x, y, q in P[:-1][::-1]]
    n = 13; F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(ROWS) - 1) for i in range(n - 1)]
    k = make(V, F, smooth_shade=False); modify(k, "SOLIDIFY", thickness=.05, offset=1 if k.data.polygons[0].normal.y < 0 else -1); vv = [tuple(x.co) for x in k.data.vertices]; ff = [tuple(p.vertices) for p in k.data.polygons]; bpy.data.objects.remove(k)
    chunk(vv, ff, lambda c, nn: rgb(COAT) if int(c[0] * 5 + 50) % 2 else rgb(COAT2), "matte", .014, .55, .30, 25)
    for s, _ in SIDES:                                      # lapels and collar
        chunk(*_plate([(s * .10, -.30, 2.05), (s * .27, -.34, 1.90), (s * .33, -.37, 1.74), (s * .235, -.36, 1.66), (s * .19, -.34, 1.44)], .035), COAT, "matte", .010, .6, .2, 25)
        chunk(*_plate([(s * .06, -.25, 2.00), (s * .21, -.27, 2.17), (s * .285, -.10, 2.23), (s * .27, .05, 2.10), (s * .16, -.23, 1.90)], .035), RED, "matte", .010, .5, .2, 25)
    hit = onto(vest)
    for z in (1.52, 1.34, 1.16):
        p, q = hit((0, -2, z), (0, 1, 0)); chunk(*limb([p + Vector((0, .01, 0)), p + Vector((0, -.03, 0))], [.036, .028], 12, up=(0, 0, 1)), GOLD, "metal", .005, .6, .1)
    a, b = Vector((-.24, -.30, 1.90)), Vector((.26, -.31, 1.18)); d = (b - a).normalized(); m = Vector((d.z, 0, -d.x))   # belt of stolen letters
    chunk([tuple(p + m * w + Vector((0, e, 0))) for e in (0, .03) for p, w in ((a, .062), (b, .062), (b, -.062), (a, -.062))], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], "#6b4424", "leather", .008, .5, .1)
    for i, ch in enumerate("BEDA"):
        p = a + (b - a) * (.13 + .245 * i)
        for o in tile(ch, .150, .04): xf(o, rot=(0, (24, 34, 28, 38)[i], 0)); xf(o, (p.x, p.y - .025, p.z))


def _plate(P, d):
    m = len(P); V = list(P) + [(x, y + d, z) for x, y, z in P]
    return V, [tuple(range(m)), tuple(range(m, 2 * m))[::-1]] + [((i + 1) % m, i, m + i, m + (i + 1) % m) for i in range(m)]


def head():
    chunk(*loft([cham(.12, .12, .13, z, .045) for z in (1.98, 2.30)]), SKIN2, "skin", .01, .2, .2)
    chunk(*loft([cham(w, f, b, HB + z, c) for z, w, f, b, c in HS]), lambda c, n: rgb(SKIN) if abs(n[0]) < .75 else A(rgb(SKIN)) * .55 + A(rgb(SKIN2)) * .45, "skin", .014, .35, .30, 28)
    z = HB + .42; f = -fy(z)                                 # long blade of a nose
    chunk(*loft([cham(.036, f + .03, 0, z + .20, .012), cham(.052, f + .10, 0, z + .05, .018), cham(.090, f + .235, 0, z - .10, .032), cham(.055, f + .13, 0, z - .15, .02)]), "#e2a688", "skin", .010, .45, .2, 20)
    for s, _ in SIDES:
        for k, d, c, y in ((1, .08, SKIN, 0), (.58, .03, SKIN2, -.045)): xf(chunk(*slab([(s * x * k + s * .05 * (1 - k), q * k) for x, q in ((0, -.11), (.06, -.10), (.12, .04), (.15, .20), (.02, .11))], d, y), c, "skin", .010 if k == 1 else .003, .4, .2), (s * (hw(HB + .5) - .02), -.02, HB + .44), (0, 0, s * 18))
        chunk(*slab([(s * x, q) for x, q in ((-.05, .30), (.05, .30), (.045, .0), (0, -.10), (-.04, .0))], .16, -.13, HB + .56, s * (hw(HB + .7) - .012)), INKY, "matte", .010, .6, .2)
    chunk(*loft([cham(w, f, b, HB + z, .09) for z, w, f, b in ((.12, .20, -.02, .24), (.35, .325, .0, .30), (.86, .355, .05, .30))]), INKY, "matte", .012, .6, .3, 25)
    chunk(*limb([(0, fy(HB + .03) - .005, HB + .07), (0, fy(HB) - .045, HB - .07), (.012, fy(HB) - .03, HB - .30)], [.062, .058, .004], 8), INKY, "matte", .008, .6, .2, 25)


def hat():
    first = len(ALL)
    w = .74; up = (.40, .52); r = lambda k, dz: [(x, y * .92, z) for x, y, z in _brim(k, dz, w, up)]
    chunk(*loft([_crown(.385, -.04), _crown(.375, .16), _crown(.355, .50), _crown(.385, .92, .10, .13), _crown(.30, .95, .12, .10), _crown(.13, .84, .1, .02)]), lambda c, n: rgb("#452a63") if c[0] < .02 else rgb("#372250"), "leather", .016, .6, .30, 30, levels=3)
    chunk(*loft([r(0, .03), r(.55, .028), r(1, .020), r(1, -.024), r(.55, -.03), r(0, -.03)], closed=True), "#452a63", "leather", .014, .7, .30, 32, levels=3)
    b = lambda q, z: [(math.cos(a) * q, math.sin(a) * q * .93, z) for a in RING]
    chunk(*loft([b(.34, .035), b(.408, .035), b(.396, .200), b(.34, .200)], closed=True), RED, "matte", .012, .5, .3, 40)
    for o in tile("G", .25, .05): xf(o, rot=(0, 9, 20)); xf(o, (.165, -.385, .17))
    for o in ALL[first:]: xf(o, rot=(-9, -3, 0)); xf(o, (0, .02, HB + .80))


RING = [TAU * (i + .5) / 14 for i in range(14)]
_crown = lambda r, z, k=0, cr=0: [(math.cos(a) * r * (1 - k * max(0, -math.sin(a)) ** 1.5), math.sin(a) * r * .93, z + cr * abs(math.cos(a)) ** 1.5) for a in RING]


def _brim(k, dz, wide, up):
    P = []
    for a in RING:
        c, s = math.cos(a), math.sin(a); side = abs(c) ** 1.7; r = .36 + (wide * (1 + .10 * side) - .02 * abs(s)) * k
        P.append((c * r * (1 - .10 * side * k * k), s * r * .92, (up[1] if c > 0 else up[0]) * side * k ** 1.9 - .13 * (1 - side) * k ** 1.5 + dz))
    return P


EZ = HB + .52


def eyes_mad():
    for s, _ in SIDES:
        y = fy(EZ) - .004; q = lambda P, d, yy, c, m, b=.004: chunk(*slab([(s * x, z) for x, z in P], d, yy, EZ), c, m, b, .4, 0)
        q([(.045, -.055), (.25, -.05), (.275, .075), (.055, .005)], .03, y, INKY, "matte"); q([(.062, -.042), (.235, -.038), (.255, .055), (.068, .000)], .03, y - .012, "#ffd84a", "glow", 0)
        q([(.105, -.041), (.150, -.040), (.150, .025), (.105, .010)], .03, y - .020, "#1c0c18", "matte", 0)


def eyes_wide():                                            # beaten
    for s, _ in SIDES:
        y = fy(EZ) - .004; r = lambda R, m=24: [(s * .15 + R * math.cos(TAU * i / m), R * 1.15 * math.sin(TAU * i / m)) for i in range(m)]
        for R, yy, c, m in ((.118, y, INKY, "matte"), (.100, y - .012, "#fff3c8", "glow"), (.034, y - .022, "#1c0c18", "matte")): chunk(*slab(r(R), .03, yy, EZ), c, m, 0, 0, 0, levels=0)


def brow(s):
    R = []
    for x, z, h, d in ((.015, .040, .050, .10), (.12, .070, .052, .11), (.25, .145, .046, .09), (.36, .245, .012, .05)):
        y = fy(min(EZ + z, HB + .85)); R.append([(s * x, y + .03, EZ + z - h), (s * x, y - d * .7, EZ + z - h * .75), (s * x, y - d, EZ + z + h * .1), (s * x, y - d * .55, EZ + z + h), (s * x, y + .03, EZ + z + h)])
    chunk(*loft(R), INKY, "matte", .010, .6, .2, 25)


MZ = HB + .27


def must(s):
    B = [(.0, .035, .075, .14), (.16, .005, .115, .20), (.38, -.075, .120, .19), (.60, -.055, .095, .15), (.76, .10, .075, .12), (.80, .31, .066, .11), (.71, .46, .056, .10), (.57, .50, .046, .09), (.50, .42, .010, .05)]
    P = [A((x, z)) for x, z, _, _ in B]; R = []
    for i, (x, z, h, d) in enumerate(B):
        t = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; t = t / np.linalg.norm(t); nx, nz = (-t[1], t[0]) if i else (0, 1); y = -.43 + .16 * max(0, x - .30) ** 1.2
        R.append([(s * (x + nx * h * k), y - d * e, MZ + z + nz * h * k) for k, e in ((1, -.35), (.72, .60), (.05, 1), (-.80, .62), (-1, -.35))])
    chunk(*loft(R), "#3f2756", "leather", .012, .6, .25, 22)


def grin():
    z = HB + .115; y = fy(z)
    chunk(*slab([(-.155, .055), (.165, .070), (.135, -.045), (-.115, -.055)], .05, y + .002, z), "#5a1020", "matte", .008, .2, 0)
    for a, b, c in ((-.135, -.075, "#fff1d6"), (-.068, -.004, "#fff1d6"), (.003, .067, "#fff1d6"), (.074, .138, GOLD)): chunk(*slab([(a, .045), (b, .050), (b - .004, -.022), (a + .006, -.022)], .04, y - .018, z), c, "eye" if c != GOLD else "metal", .005, .5, .15)


def gasp():
    z = HB + .10; y = fy(z); chunk(*slab([(-.085, .065), (.085, .065), (.125, -.045), (.06, -.085), (-.06, -.085), (-.125, -.045)], .05, y + .002, z), "#5a1020", "matte", .008, .2, 0)
    chunk(*slab([(-.06, -.030), (.06, -.030), (.05, -.070), (-.05, -.070)], .03, y - .018, z), RED, "matte", .005, .4, 0)


ARM = {"L": (Vector((.42, .0, 1.90)), Vector((.84, -.06, 1.58)), Vector((1.02, -.46, 2.16))), "R": (Vector((-.42, .0, 1.90)), Vector((-.70, -.02, 1.46)), Vector((-.80, -.28, 1.04)))}


def arm_up(n):
    a, e, _ = ARM[n]; s = 1 if n == "L" else -1
    chunk(*limb([a + Vector((-s * .08, 0, .03)), a + Vector((s * .05, 0, 0)), e, e + (e - a).normalized() * .06], [.12, .145, .114, .055], 7), COAT, "matte", .012, .55, .3, 25)


def arm_lo(n):
    _, e, w = ARM[n]; s = 1 if n == "L" else -1; d = (w - e).normalized()
    chunk(*limb([e - d * .10, e - d * .04, e + d * .12, w], [.045, .094, .115, .085], 7), COAT, "matte", .012, .55, .3, 25)
    chunk(*limb([w - d * .07, w + d * .02], [.112, .122], 12), RED, "matte", .010, .5, .25, 30); k = len(ALL)
    chunk(*loft([[(x * q, y * t, z) for x, y in ((-1, -.55), (-.5, -1), (.5, -1), (1, -.55), (1, .55), (.5, 1), (-.5, 1), (-1, .55))] for z, q, t in ((-.02, .060, .050), (.07, .092, .058), (.17, .088, .052))]), GLOVE, "leather", .010, .4, .2, 25)
    fing = ((-.062, .13, -10), (-.018, .17, -3), (.030, .17, 4), (.070, .13, 12)) if s > 0 else ((-.062, .10, -6), (-.018, .11, 0), (.030, .11, 0), (.070, .10, 6))
    for x, l, t in fing: t = math.radians(t); c = -.035 if s > 0 else -.10; chunk(*limb([(x, 0, .15), (x + math.sin(t) * l * .55, c * .4, .15 + l * .55), (x + math.sin(t) * l, c, .15 + l * (1 if s > 0 else .75))], [.030, .028, .018 if s > 0 else .024], 7), GLOVE, "leather", .007, .4, .15, 25)
    chunk(*limb([(-s * .06, -.02, .04), (-s * .13, -.06, .10), (-s * .13, -.10, .19)], [.036, .032, .020], 5), GLOVE, "leather", .007, .4, .15, 25)
    q = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    for o in ALL[k:]: o.data.transform(q); xf(o, tuple(w))


SK = Vector((-.92, -.34, 0))


def sack():
    r = random.Random(6); m = 10; tie = 1.0
    def ring(R, z, j=.03): return [(SK.x + math.cos(TAU * i / m) * R * (1 + r.uniform(-j, j) * 2), SK.y + math.sin(TAU * i / m) * R * .82 * (1 + r.uniform(-j, j) * 2), z + r.uniform(-j, j) * .4) for i in range(m)]
    chunk(*loft([ring(.30, .02), ring(.43, .12), ring(.455, .34), ring(.38, .58), ring(.21, .76), ring(.125, .85)]), lambda c, n: rgb("#c29a5a") if c[0] < SK.x + .1 else rgb("#a8803f"), "matte", .014, .45, .35, 18, levels=3)
    chunk(*loft([ring(.125, .85), ring(.15, .90), ring(.235, .985, .10)]), "#cda768", "matte", .010, .5, .2, 20)
    rope([(SK.x + math.cos(a) * .135, SK.y + math.sin(a) * .115, .855) for a in np.linspace(0, TAU, 9)[:-1]], .026, True, "#7a4c25")
    for ch, x, y, z, a in (("Š", -.13, -.09, 1.02, -24), ("R", .14, -.06, 1.03, 22), ("Ž", -.02, .04, 1.08, -5)):
        for o in tile(ch, .20, .04): xf(o, rot=(0, a, 0)); xf(o, (SK.x + x, SK.y + y, z))
    for o in tile("A", .17, .04): xf(o, rot=(-14, 10, 4)); xf(o, (SK.x + .03, SK.y - .385, .36))


# ------------------------------------------------------------------ Jaka
JP, JN = "#5b4178", "#443060"


def jaka():
    m = 8; q = lambda w, f, b, z, y=0: [(math.cos(TAU * (i + .5) / m) * w, y + math.sin(TAU * (i + .5) / m) * (f if math.sin(TAU * (i + .5) / m) < 0 else b), z) for i in range(m)]
    chunk(*loft([q(.07, .07, .09, .20, .06), q(.20, .19, .22, .32, .03), q(.255, .24, .24, .52), q(.215, .20, .20, .72, -.02), q(.11, .11, .11, .86, -.05)]), lambda c, n: rgb(JP) if c[0] < 0 else rgb(JN), "matte", .012, .5, .35, 20)
    for i in range(5):                                       # tail
        a = math.radians((i - 2) * 13); chunk(*limb([(math.sin(a) * .06, .16, .30), (math.sin(a) * .24, .34, .17), (math.sin(a) * .40, .47, .03 + .02 * abs(i - 2))], [.055, .075, .012], 4, .35), JN if i % 2 else JP, "matte", .006, .5, .2, 20)
    r = random.Random(2)                                     # ruff
    for i in range(11): a = TAU * i / 11; c, s = math.cos(a), math.sin(a); chunk(*limb([(c * .10, -.05 + s * .10, .90), (c * .20, -.05 + s * .19, .845), (c * .235, -.05 + s * .225, .74 + r.uniform(-.02, .02))], [.05, .068, .008], 5, .6), "#f1ebe2" if i % 2 else "#d9d0cb", "matte", .006, .5, .15, 20)


def jaka_legs():
    for s in (-1, 1):
        chunk(*limb([(s * .085, 0, .28), (s * .09, .01, .14), (s * .09, 0, .02)], [.026, .020, .022], 5), GOLD, "matte", .004, .4, .3)
        for a in (-32, 0, 32): t = math.radians(a); chunk(*limb([(s * .09, 0, .025), (s * .09 + math.sin(t) * .10, -math.cos(t) * .10, .030), (s * .09 + math.sin(t) * .16, -math.cos(t) * .16, .005)], [.020, .017, .005], 4), GOLD, "matte", 0, 0, .2)


def jaka_head():
    P = "#e6a08e"
    chunk(*limb([(0, -.04, .84), (0, -.10, .97), (0, -.09, 1.08)], [.066, .056, .062], 7), P, "skin", .008, .35, .25, 20)
    chunk(*loft([cham(w, f, b, z, c) for z, w, f, b, c in ((1.04, .070, .15, .03, .03), (1.12, .125, .22, .08, .05), (1.24, .130, .22, .10, .05), (1.32, .085, .17, .07, .04))]), P, "skin", .010, .4, .25, 25)
    B = [(-.17, 1.20, .062, .070), (-.30, 1.205, .052, .056), (-.42, 1.17, .042, .046), (-.49, 1.08, .030, .034), (-.475, .985, .004, .006)]
    chunk(*loft([[(math.cos(TAU * (i + .5) / 6) * w, y + (z - 1.2) * 0, z + math.sin(TAU * (i + .5) / 6) * h) for i in range(6)] for y, z, w, h in B]), lambda c, n: rgb("#ffb92e") if c[1] > -.42 else rgb("#d98a1c"), "matte", .008, .55, .25, 22)
    chunk(*slab([(-.05, 1.115), (.05, 1.115), (.035, 1.085), (-.035, 1.085)], .16, -.27), "#d98a1c", "matte", .006, .4, .1)
    for s in (-1, 1):
        o = [chunk(*limb([(s * .10, -.19, 1.225), (s * .128, -.215, 1.228)], [.058, .050], 18, up=(0, 0, 1)), "#fff3d0", "glow", 0, 0, 0, levels=0), chunk(*limb([(s * .12, -.215, 1.222), (s * .134, -.227, 1.224)], [.022, .020], 14, up=(0, 0, 1)), "#1c0c18", "matte", 0, 0, 0, levels=0)]
        chunk(*slab([(-.075, .0), (.06, -.022), (.065, .035), (-.06, .055)], .05), INKY, "matte", .005, .5, 0); xf(ALL[-1], rot=(0, 0, s * 58)); xf(ALL[-1], (s * .118, -.205, 1.262))
    c = lambda r, z: [(math.cos(TAU * (i + .5) / 10) * r, -.05 + math.sin(TAU * (i + .5) / 10) * r, z) for i in range(10)]; k = len(ALL)
    chunk(*loft([c(.205, 1.305), c(.205, 1.335)]), COAT, "leather", .008, .6, .1); chunk(*loft([c(.125, 1.33), c(.120, 1.40)]), GOLD, "matte", .006, .5, .2); chunk(*loft([c(.115, 1.39), c(.145, 1.58)]), COAT, "leather", .010, .6, .3)
    for o in ALL[k:]: xf(o, rot=(0, 7, 0)); xf(o, (-.155, 0, 0))


def wing(s):                                                # stretched out sideways, origin at the shoulder
    f = [(.10, .30, .02), (.34, .42, .10), (.56, .52, .16), (.76, .50, .18), (.95, .38, .16)]
    chunk(*limb([(0, 0, 0), (s * .34, -.01, .10), (s * .72, 0, .14), (s * 1.0, .02, .10)], [.075, .070, .050, .015], 6, .6), JP, "matte", .010, .5, .2, 22)
    for i, (x, l, z) in enumerate(f):
        lean = s * (.02 + .05 * i); w = .085
        chunk(*_plate([(s * x - w, .0 + .006 * i, z), (s * x + w, .0 + .006 * i, z), (s * x + w * 1.05 + lean, .03 + .006 * i, z - l * .7), (s * x + lean * 1.4, .04 + .006 * i, z - l), (s * x - w * 1.0 + lean, .03 + .006 * i, z - l * .72)], .026), JN if i % 2 else JP, "matte", .007, .55, .25, 25)


def jaka_tile():                                            # blank: the game writes the letter on it
    h = .12; chunk(*slab([(-h * .86, -h), (h * .86, -h), (h * .86, h), (-h * .86, h)], .05), "#fff6dc", "matte", .014, .5, .2); xf(ALL[-1], rot=(0, 8, 0)); xf(ALL[-1], (0, -.47, .90))


if __name__ == "__main__":
    reset(); random.seed(4); np.random.seed(4)
    n = (0, 0, NK); m = (0, -.40, MZ)
    G = [group("legs", legs), group("body", body, (0, 0, 1.05)), group("head", head, n), group("hat", hat, (0, .02, HB + .80)), group("eyesMad", eyes_mad, (0, 0, EZ)), group("eyesWide", eyes_wide, (0, 0, EZ)), group("grin", grin, (0, 0, HB + .115)), group("gasp", gasp, (0, 0, HB + .10)), group("sack", sack, tuple(SK))]
    for s, k in SIDES: G += [group("brow" + k, lambda: brow(s), (s * .15, -.38, EZ + .08)), group("must" + k, lambda: must(s), m), group("armUp" + k, lambda: arm_up(k), tuple(ARM[k][0])), group("armLo" + k, lambda: arm_lo(k), tuple(ARM[k][1]))]
    G += [group("jaka", jaka, (0, 0, .30)), group("jakaLegs", jaka_legs, (0, 0, .30)), group("jakaHead", jaka_head, (0, -.05, .86)), group("jakaTile", jaka_tile, (0, -.47, 1.0))]
    for s, k in SIDES:
        w = group("jakaWing" + k, lambda: wing(s)); xf(w, (s * .17, -.02, .74)); w["piv"] = (s * .17, -.02, .74); G.append(w)
    for g in G:                                             # big head, as in the drawing
        if g.name in ("head", "hat", "eyesMad", "eyesWide", "grin", "gasp") or g.name[:4] in ("brow", "must"):
            g.data.transform(Matrix.Translation((0, 0, 2.0)) @ Matrix.Scale(1.2, 4) @ Matrix.Translation((0, 0, -2.0))); x, y, z = g["piv"]; g["piv"] = (x * 1.2, y * 1.2, 2.0 + (z - 2.0) * 1.2)
    man = ["legs", "body", "head", "hat", "armUpL", "armUpR", "armLoL", "armLoR", "mustL", "mustR"]; bird = ["jaka", "jakaHead", "jakaLegs"]
    bake([(man + ["eyesMad", "eyesWide", "grin", "gasp", "browL", "browR"], man), (["sack"], ["sack"]), (bird, bird), (["jakaWingL", "jakaWingR", "jakaTile"], [])])
    finish(G, sys.argv[1])
