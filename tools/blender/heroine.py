"""Kavbojka: the cowboy's companion, on his skeleton: same joints, eyes, neck, soles and places for hat and scarf.
python heroine.py out.glb   Only the figure; the gallows and the ropes stay in hangman.glb.  Her hair sits in the node
`moustache`, because it takes the place of his moustache (it may not move with the mouth, though)."""
import os, sys, inspect
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hangman as H
from hangman import *

SKIN, SKIN2, HAIR, HAIR2, HAIR3 = "#f6bd96", "#d98f68", "#b8471c", "#8f3212", "#cf5c26"
CREAM, CREAM2, TEAL, TEAL2, PLUM, PLUM2, GOLD, RED, TAN, TAN2, LEATHER, STITCH = "#f6ead2", "#dcc7a0", "#2c7d72", "#1c5650", "#5b3763", "#3c2244", "#f2a71e", "#d2302c", "#b9682f", "#8a4a20", "#5f3018", "#f3cf7c"
H.SK, H.SKD, H.NAIL, H.CREASE = SKIN, SKIN2, "#ffd9c4", "#c97b52"
BROW_Y = face(HZ + .4)                                       # his pivots stay: the game swaps only the meshes
H.HS[:] = [(-.530, .150, .345, .20, .07), (-.42, .305, .435, .27, .13), (-.17, .462, .455, .325, .18), (.14, .458, .425, .335, .15), (.46, .395, .37, .300, .13)]
H.TS[:] = [(.32, .29, .25, .235, .10), (.43, .322, .315, .262, .12), (.56, .340, .372, .275, .13), (.70, .388, .392, .295, .14), (.795, .362, .330, .280, .125), (.850, .306, .266, .250, .11), (.900, .235, .200, .200, .09)]
FRONT, BACK = (0, 1, 0), (0, -1, 0)
SURF = None                                                  # the finished skin of her head, for the mouth


def retold(fn, *words):
    """one of the cowboy's functions with other colours"""
    src = inspect.getsource(fn)
    for a, b in words: assert a in src, a; src = src.replace(a, b)
    env = dict(vars(H)); exec(src, env); return env[fn.__name__]


# ------------------------------------------------------------------ head
def head():
    global SURF
    o = chunk(*loft([cham(w, f, b, HZ + z, c) for z, w, f, b, c in H.HS]), SKIN, "skin", .02, .22, .14, 36, levels=3)
    def shape(c):
        q = np.column_stack([np.abs(c[:, 0]), c[:, 1], c[:, 2]]); f = c[:, 1] < 0
        return f * (.026 * blob(q, (.285, -.42, HZ - .125), (.12, .2, .085)) + .030 * blob(q, (0, -.38, HZ - .500), (.095, .2, .050)) - .012 * blob(q, (.29, -.38, HZ - .335), (.10, .2, .07)) + .012 * blob(q, (.19, -.42, HZ + .40), (.17, .2, .05)))
    bump(o, shape)
    def tone(c):
        q = np.column_stack([np.abs(c[:, 0]), c[:, 1], c[:, 2]])
        return 1 - (blob(q, (.300, -.42, HZ - .155), (.125, .25, .095)))[:, None] * A((.02, .36, .38)) - .10 * ((c[:, 1] < 0) * blob(q, (0, -.4, HZ - .56), (.3, .3, .06)))[:, None] * A((.4, 1, 1))
    tint(o, tone); SURF = onto(o); hit = SURF
    z = HZ - .040; f = -face(z)                              # small nose, tip turned up
    n = chunk(*loft([cham(.026, f + .010, .0, z + .095, .010), cham(.036, f + .044, .0, z + .035, .015), cham(.066, f + .108, .0, z - .012, .034), cham(.070, f + .104, .0, z - .050, .036), cham(.050, f + .050, .0, z - .080, .020)]), "#f5b189", "skin", .012, .30, .08, 20, levels=3)
    tint(n, lambda c: 1 - .16 * smooth(z - .030, z - .085, c[:, 2])[:, None] * A((.3, 1, 1)))
    for s in (-1, 1): chunk(*limb([(s * .032, -f - .062, z - .056), (s * .036, -f - .068, z - .082)], [.022, .014], 8, .8), "#a9583f", "matte", 0, 0, 0, levels=0)
    for x, q, r in ((-.33, .010, .016), (-.265, -.035, .019), (-.375, -.055, .015), (-.225, .012, .013), (-.305, -.085, .015), (.33, .004, .018), (.265, -.045, .016), (.385, -.045, .015), (.225, .008, .014), (.315, -.095, .016)):
        p, n = hit((x, -2, HZ - .060 + q), (0, 1, 0))        # freckles
        if p: o = chunk([(r * math.cos(a), r * math.sin(a), 0) for a in np.linspace(0, TAU, 9)[:-1]], [tuple(range(8))], "#d0764a", "skin", 0, 0, 0, levels=0); o.data.transform(n.to_track_quat("Z", "Y").to_matrix().to_4x4()); xf(o, tuple(p + n * .003))
    for s in (-1, 1):                                        # earrings under the hair
        x = s * (half(HZ - .20) + .048); chunk(*limb([(x, -.10, HZ - .165), (x, -.10, HZ - .200)], [.007, .007], 5), GOLD, "metal", 0, .5, 0, levels=0)
        chunk(*loft([[(x + a * k, -.10 + b * k, HZ - .245 + z) for a, b in ((.040, 0), (.028, .028), (0, .040), (-.028, .028), (-.040, 0), (-.028, -.028), (0, -.040), (.028, -.028))] for z, k in ((-.075, .15), (-.040, .85), (-.015, 1), (.022, .55), (.052, .12))]), GOLD, "metal", .006, .6, .2, levels=0)


pupil = retold(H.pupil, ("#5a2c10", "#1f5238"), ("#cc7a30", "#6fc07a"))
squeezed = retold(H.squeezed, ("#e6986a", "#eda37e"), ("#2e0f08", "#3a140c"))


def lid(n):
    """upper lid with a dark edge and three strong lashes at the outer corner"""
    s = 1 if n == "L" else -1; m = 32
    r = lambda e, g: [(math.cos(TAU * i / m) * math.cos(math.radians(e)) * g, math.sin(TAU * i / m) * math.cos(math.radians(e)) * g, math.sin(math.radians(e)) * g) for i in range(m)]
    chunk(*loft([r(e, g) for e, g in ((0, 1.0), (0, 1.17), (10, 1.165), (22, 1.16), (36, 1.15), (50, 1.14), (64, 1.125), (78, 1.12))]), "#e79a76", "skin", 0, 0, 0, levels=0)
    chunk(*loft([r(-3, 1.0), r(-3, 1.20), r(7, 1.20), r(8, 1.14)]), "#2e130c", "matte", 0, 0, 0, levels=0)
    for a, l, up in ((-8, .52, .34), (-30, .50, .42), (-52, .40, .42)):
        t = math.radians(a); d = A((s * math.cos(t), math.sin(t), 0)); p = d * 1.12; w = A((-d[1], d[0], 0)); R = []
        for u in (0, .35, .7, 1): q = p + d * l * u + A((0, 0, up * u ** 1.6)); k = (1 - u) ** .8 + .06; R.append([tuple(q + w * .11 * k), tuple(q + A((0, 0, .08 * k))), tuple(q - w * .11 * k), tuple(q - A((0, 0, .04 * k)))])
        chunk(*loft(R), "#2e130c", "matte", 0, 0, 0, levels=0)


def brow(n):                                                 # one is always ready for an adventure
    s, c, r = EYES[n]; R = []; up = .030 if s > 0 else 0; N = ((-1, 0), (-.6, .75), (-.12, .92), (.12, .84), (.55, .82), (1, 0))
    for x, z, h, d in ((.050, .238, .020, .05), (.085, .258, .036, .085), (.15, .285 + up * .7, .042, .10), (.22, .284 + up, .039, .10), (.28, .262 + up, .034, .09), (.35, .205 + up * .8, .022, .065), (.415, .130 + up * .5, .006, .035)):
        q = HZ + .165 + z; y = face(min(q, HZ + .44)) + (.05 if x > .35 else .02 if x > .3 else 0); R.append([(s * x, y + .03 - (d + .03) * e, q + h * k) for k, e in N])
    chunk(*loft(R), "#6e2a12", "matte", .010, .40, .20, 25, levels=1)


# ------------------------------------------------------------------ mouth: open sheets that lie on the skin
ZM_ = HZ - .305
LIP, INSIDE = "#cf6259", "#6d1f24"


def lay(x, z, off):
    p, n = SURF((x, -2, ZM_ + z), FRONT); return tuple(p + n * off)


def patch(top, bot, x0, x1, off, col, nu=18, nv=6, m="matte"):
    """off(u, v): height above the skin; col(u, v) or a colour"""
    V, C = [], []
    for j in range(nv + 1):
        for i in range(nu + 1):
            u, v = i / nu, j / nv; x = x0 + (x1 - x0) * u; V.append(lay(x, top(x) + (bot(x) - top(x) - .003) * v, off(u, v))); C.append(A((col(u, v) if callable(col) else rgb(col))[:3]))
    c = nu + 1; return facing(soft(make(V, [(j * c + i, (j + 1) * c + i, (j + 1) * c + i + 1, j * c + i + 1) for j in range(nv) for i in range(nu)]), lambda _: A(C), m))


def lip(mid, h, d, x0, x1, up, n=26):
    """h(u): half height, d(u): how far it stands out; an open arch from the skin over the edge into the mouth. up: 1 upper, -1 lower lip"""
    V, C = [], []; S = ((-1, -.05), (-.72, .62), (-.25, .98), (.25, 1.0), (.7, .72), (1, .15)); base, light, dark = (A(rgb(c)[:3]) for c in (LIP, "#ffc3b0", "#8f3436"))
    for i in range(n + 1):
        u = i / n; x = x0 + (x1 - x0) * u
        for k, e in S: V.append(lay(x, mid(x) - up * k * h(u), max(.001, e * d(u)))); C.append(base + (light - base) * (.28 if up < 0 and -.5 < k < .5 else 0) + (dark - base) * (.45 if k > .9 else .12 if up > 0 else 0))
    m = len(S); return facing(soft(make(V, [(i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k) for i in range(n) for k in range(m - 1)]), lambda _: A(C), "skin"))


def dimples(x0, x1, z0, z1, d=.018):
    f = lambda p, _=None: SURF((p[0], -2, p[2]), FRONT)
    for s, x, z in ((-1, x0, z0), (1, x1, z1)): trace(f, [lay(x + s * a, z + b, 0) for a, b in ((.004, d * 1.5), (.016, .0), (.006, -d * 1.4))], .012, "#c4705a", None, FRONT, .003, .012, taper=True)


arch = lambda u: math.sin(math.pi * u) ** .5
bowed = lambda u: math.exp(-((u - .5) / .06) ** 2)           # the dip in the middle of the upper lip


def mouth():                                                 # a brave little grin, teeth together; stretched when she is scared
    w = .150; q = lambda x: min(1, abs(x / w)); sl = lambda x: .07 * x; top = lambda x: .020 + .012 * q(x) ** 2 + sl(x); low = lambda x: .032 + sl(x) - .088 * (1 - q(x) ** 2.4) ** .55
    mid = lambda x: top(x) * .45 + low(x) * .55; k = .142; patch(top, low, -w, w, lambda u, v: .003, INSIDE)
    teeth(lay, top, lambda x: mid(x) - .001, -k, k, 6, (.003, .012)); teeth(lay, low, lambda x: mid(x) + .001, -k * .95, k * .95, 7, (.003, .009), up=-1, col="#f7e8cf")
    lip(lambda x: top(x) + .007, lambda u: .003 + .013 * arch(u) - .004 * bowed(u), lambda u: .003 + .016 * arch(u), -w - .008, w + .008, 1); lip(lambda x: low(x) - .008, lambda u: .003 + .016 * arch(u), lambda u: .003 + .020 * arch(u), -w - .006, w + .006, -1)
    dimples(-w - .010, w + .010, .032 - .07 * w, .032 + .07 * w)


def smile():                                                 # a warm open smile
    w = .178; q = lambda x: min(1, abs(x / w)); sl = lambda x: .05 * x; top = lambda x: .034 + .040 * q(x) ** 2 + sl(x); low = lambda x: .074 + sl(x) - .172 * (1 - q(x) ** 2.2) ** .60
    patch(top, low, -w, w, lambda u, v: .003, lambda u, v: mix(rgb("#4d1218"), rgb("#8a2c30"), smooth(.45, 1, v)))
    t = lambda x: -.050 - .012 * math.exp(-(x / .02) ** 2) + 1.2 * x * x + sl(x)      # tongue
    patch(t, lambda x: low(x) + .006, -.098, .100, lambda u, v: .004 + .012 * math.sin(math.pi * u) ** .6 * math.sin(math.pi * min(1, .15 + .8 * v)), lambda u, v: mix(rgb("#e87a78"), rgb("#c4525a"), .8 * math.exp(-((u - .5) / .07) ** 2) * (1 - v) + .2 * abs(2 * u - 1) ** 3), 14, 6, "skin")
    teeth(lay, lambda x: top(x) + .002, lambda x: top(x) - .054 * max(0, 1 - q(x) ** 2.6) ** .6 - .002, -.168, .168, 8, (.004, .015))
    lip(lambda x: top(x) + .008, lambda u: .003 + .013 * arch(u) - .004 * bowed(u), lambda u: .003 + .020 * arch(u), -w - .008, w + .008, 1); lip(lambda x: low(x) - .009, lambda u: .003 + .016 * arch(u), lambda u: .003 + .022 * arch(u), -w - .006, w + .006, -1)
    dimples(-w - .012, w + .012, .074 - .05 * w, .074 + .05 * w, .022)


# ------------------------------------------------------------------ hair: takes the place of his moustache
def around(a, z, e=0.0):
    """surface of the hair; a: angle from the middle of the back, z above the middle of the head. Behind it the rope needs its place, on top the hats"""
    w, b = (float(np.interp(z, (-.36, -.20, .15, .46), v)) for v in ((.395, .480, .492, .455), (.350, .410, .432, .415))); p = 3.0
    q = (abs(math.sin(a) / (w + e)) ** p + abs(math.cos(a) / (b + e)) ** p) ** (-1 / p); k = smooth(.12, .36, z); q = q * (1 - k) + k * min(q, 1 / math.hypot(math.sin(a) / .468, math.cos(a) / .432))
    return (math.sin(a) * q, math.cos(a) * q, HZ + z)


def strand(P, W, D, col, out, ridges=2, sub=2, **k):
    """a lock of hair on a smooth line"""
    Q = catmull(P, sub); t = np.linspace(0, 1, len(Q)); f = lambda v: [float(x) for x in np.interp(t, np.linspace(0, 1, len(v)), v)]
    if isinstance(out[0], (tuple, list, np.ndarray)): out = [tuple(float(np.interp(x, np.linspace(0, 1, len(out)), [o[i] for o in out])) for i in range(3)) for x in t]
    return lock(Q, f(W), f(D), col, out, ridges, **k)


def tones(c, c2): r = random.Random(8); return lambda: mix(rgb(c), rgb(c2), r.choice((0, .12, .25, .42)))


def hair_base(c=HAIR, c2=HAIR2, c3=HAIR3):
    """hair round the head with a parting; every style starts with it"""
    pick = tones(c, c2); d = tuple(x * .80 for x in rgb(c2)[:3])
    chunk(*loft([cham(w, f, b, HZ + z, k) for z, w, f, b, k in ((-.31, .38, -.10, .335, .14), (-.18, .470, -.02, .390, .15), (.12, .474, .09, .400, .17), (.30, .456, .24, .386, .19), (.47, .425, .33, .370, .19))]), d, "matte", .02, .2, .25, 25)
    k = len(ALL); dome = chunk(*loft([band(.36, -.16), band(.432, -.09), band(.440, -.04), band(.426, .02), band(.402, .07), band(.335, .125), band(.18, .165), band(.05, .175)]), mix(rgb(c), rgb(c2), .5), "matte", .008, .3, .1, 30)      # fills every hat, like his
    down = lambda p: (-p[0], -p[1], -.35 - p[2]); trace(dome, [(-.10, -.40, .10), (-.10, -.22, .3), (-.09, -.05, .3), (-.07, .12, .3)], .018, "#e9a27a", None, (0, 0, -1), .005, taper=True)
    for i in range(18):                                      # combed strands from the parting down to the edge
        a = TAU * i / 18 + .1; x, y = math.cos(a), math.sin(a) * .93; s = 1 if x > -.1 else -1
        trace(dome, [(-.08 + s * .02, .02 + y * .22, .4), (x * .28 - .03, y * .32, .3), (x * .40, y * .42, .10), (x * .48, y * .48, -.02)], .013, rgb(c2)[:3] if i % 2 else rgb(c3)[:3], None, down, .004, .06, taper=True)
    wear(k, (-10, -4, 1))
    T = np.linspace(0, 1.95, 60); W_ = np.concatenate([[0], np.cumsum([math.dist(around(p, 0), around(q, 0)) for p, q in zip(T, T[1:])])])
    for row, (lo, e, w) in enumerate(((-.345, .0, .082), (-.285, .020, .080))):      # long strands, the ends turned in
        for i in range(7):
            for sg in (-1, 1) if i or row else (1,):
                l = (i + .5 * row) * .142
                if l > .84: continue
                a = float(np.interp(l, W_, T)) * sg; j = lo + (.012 if i % 2 else -.012) + .05 * smooth(.45, .8, l); o = around(a, 0); D = (o[0], o[1], .05)
                strand([around(a, .445, e * .8 + .004), around(a, .25, e + .004), around(a + .015 * sg, 0, e + .004), around(a + .02 * sg, -.18, e + .004), around(a + .01 * sg, j + .05, e - .008), around(a - .03 * sg, j - .010, e - .055)], [w * .8, w, w * 1.05, w * 1.02, w * .85, w * .35], [.014, .032, .036, .036, .032, .010], pick(), D, 2)
    H_ = lambda s, z, e: s * (half(HZ + z) + e)
    for s in (-1, 1):                                        # locks along the face; the parting sits left of the middle
        out = [(s * .1, -1, .5), (s * .4, -1, .2), (s, -.7, .1), (s, -.35, 0), (s, -.3, 0)]
        strand([(-s * .02 - .10, -.375, HZ + .475), (s * .20 - .03, -.402, HZ + .445), (H_(s, .30, -.065), -.345, HZ + .355), (H_(s, .14, .0), -.262, HZ + .17), (H_(s, -.04, .020), -.222, HZ - .02), (H_(s, -.16, .028), -.218, HZ - .17), (H_(s, -.25, .012), -.262, HZ - .325)], [.024, .052, .072, .076, .070, .052, .006], [.014, .030, .042, .046, .044, .036, .006], c, out, 3)
        strand([(-s * .02 - .10, -.372, HZ + .500), (s * .16 - .03, -.392, HZ + .492), (H_(s, .38, -.055), -.300, HZ + .425), (H_(s, .24, .0), -.190, HZ + .26), (H_(s, .05, .034), -.150, HZ + .06), (H_(s, -.10, .040), -.150, HZ - .11), (H_(s, -.18, .022), -.165, HZ - .245)], [.020, .045, .072, .080, .076, .060, .008], [.014, .030, .040, .044, .044, .036, .008], mix(rgb(c), rgb(c2), .45), out, 3)
        strand([(H_(s, .40, -.02), -.12, HZ + .43), (H_(s, .22, .012), -.070, HZ + .24), (H_(s, .02, .034), -.055, HZ + .02), (H_(s, -.14, .036), -.055, HZ - .15), (H_(s, -.24, .010), -.07, HZ - .29)], [.07, .080, .080, .066, .012], [.020, .038, .044, .040, .010], pick(), (s, -.12, 0), 3)


def braid(P, r0, r1, n, c=HAIR, c2=HAIR2, side=(1, 0, 0), m="matte"):
    """a plait of thick carved lobes with strands, left and right in turn"""
    Q = catmull([A(p, float) for p in P], 16); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); at = lambda t: A([np.interp(t * L[-1], L, Q[:, i]) for i in range(3)])
    chunk(*limb([at(t) for t in np.linspace(0, 1, 7)], [r0 * .55 + (r1 - r0) * .55 * t for t in np.linspace(0, 1, 7)], 8), tuple(x * .7 for x in rgb(c2)[:3]), m, 0, 0, .1, levels=0)
    for i in range(n + 1):
        t = i / n; p = at(min(t, 1)); d = at(min(t + .03, 1)) - at(max(min(t, 1) - .03, 0)); d /= np.linalg.norm(d); u = A(side, float) - d * np.dot(side, d); u /= np.linalg.norm(u); v = np.cross(d, u); r = r0 + (r1 - r0) * t; s = 1 if i % 2 else -1; h = L[-1] / n
        col = c if i % 3 else mix(rgb(c), rgb(c2), .30); N = 14; R = []
        P4 = catmull([p - d * h * .95 + u * s * r * .62, p - d * h * .20 + u * s * r * .66, p + d * h * .62 + u * s * r * .22, p + d * h * 1.30 - u * s * r * .42], 3); rad = np.interp(np.linspace(0, 1, len(P4)), (0, .30, .65, 1), (r * .30, r * .70, r * .64, r * .14))
        for j, (a, q) in enumerate(zip(P4, rad)):
            e = P4[min(j + 1, len(P4) - 1)] - P4[max(j - 1, 0)]; e /= np.linalg.norm(e); x = np.cross(e, v); x /= np.linalg.norm(x); y = np.cross(x, e)
            R.append([tuple(a + (x * math.cos(k * TAU / N) + y * math.sin(k * TAU / N) * .92) * q * (1.0 if k % 2 else .90)) for k in range(N)])
        o = chunk(*loft(R), col, m, .010, .5, .22, 24, levels=0)
        for y in (-.42, .05, .50):                           # combed strands
            for w in (1, -1): trace(o, [tuple(a + v * w * q * 1.5 + u * y * q * (1 - .6 * j / (len(P4) - 1))) for j, (a, q) in list(enumerate(zip(P4, rad)))[1:-1:2]], .011, tuple(x * .72 for x in rgb(c2)[:3]) if y < .4 else mix(rgb(c), rgb("#ffd9b0"), .35), None, tuple(-v * w), .004, .06, taper=True)
    return at(1), at(1) - at(.96)


def tassel(p, d, r, c=HAIR, c2=HAIR2):
    """loose end of a plait"""
    d = A(d, float); d /= np.linalg.norm(d); u = np.cross(d, (0, 1, 0)); u /= np.linalg.norm(u); v = np.cross(d, u)
    for k in range(5):
        a = TAU * k / 5; o = u * math.cos(a) + v * math.sin(a); q = r * (2.5 - .35 * (k % 2)); strand([p + o * r * .15, p + d * r * .9 + o * r * .48, p + d * q * .8 + o * r * .42, p + d * q + o * r * .08], [r * .32, r * .46, r * .34, r * .04], [r * .3, r * .42, r * .3, r * .04], c if k % 2 else mix(rgb(c), rgb(c2), .5), tuple(o), 2)


def bow(p, k, col, rot=(0, 0, 0)):
    """ribbon tied in two loops with two ends"""
    n = len(ALL); dark = mix(rgb(col), SHADE, .35)
    for s in (-1, 1):
        chunk(*loft([[(s * x, yy - .05 * (x > .02), z * q) for yy, z in ((-.035, -h), (-.055, 0), (-.035, h), (.035, h), (.05, 0), (.035, -h))] for x, h, q in ((.015, .030, 1), (.09, .085, 1), (.17, .105, 1), (.205, .070, 1))]), col, "silk", .008, .5, .25, 25)
        chunk(*slab([(s * .01, .0), (s * .045, -.005), (s * .135, -.175), (s * .100, -.165), (s * .070, -.200)], .022, -.02), dark, "silk", .005, .4, .2, levels=1)
        chunk(*limb([(s * .035, -.105, .006), (s * .085, -.112, .016), (s * .130, -.108, .020)], [.004, .008, .002], 4), dark, "silk", 0, 0, 0, levels=0)
    chunk(*loft([cham(w, .065, .04, z, .02) for z, w in ((-.045, .030), (0, .045), (.045, .030))]), col, "silk", .008, .5, .2)
    for o in ALL[n:]: xf(o, scale=k); xf(o, rot=rot); xf(o, tuple(p))


def carnation(p, k, rot=(0, 0, 0), leaf=True):
    """red carnation, nagelj: ragged petals in three rows"""
    n = len(ALL); r = random.Random(int(p[0] * 100) + 7)
    if leaf:
        for a in (25, 155, 268): t = math.radians(a); chunk([(0, .02, 0), (math.cos(t - .28) * .10, -.0, math.sin(t - .28) * .10), (math.cos(t) * .215, .0, math.sin(t) * .215), (math.cos(t + .28) * .10, -.0, math.sin(t + .28) * .10), (math.cos(t) * .1, -.030, math.sin(t) * .1)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], "#4f9a46", "matte", .003, .4, .2, levels=0)
    for q, (R, m, y, h, c) in enumerate(((.135, 9, 0, .035, "#b71f26"), (.100, 7, -.040, .035, RED), (.060, 5, -.075, .030, "#ee4a3f"))):
        for i in range(m):
            t = TAU * (i + .5 * q) / m; w = math.pi / m * 1.05; j = r.uniform(.94, 1.06); pt = lambda a, rr, yy: (math.cos(a) * rr, yy, math.sin(a) * rr)
            V = [(0, y, 0), pt(t - w, R * .80 * j, y - h * .3), pt(t - w * .55, R * 1.04 * j, y - h), pt(t - w * .22, R * .90 * j, y - h * .7), pt(t + w * .15, R * 1.06 * j, y - h * 1.05), pt(t + w * .5, R * .92 * j, y - h * .7), pt(t + w, R * .86 * j, y - h * .2), pt(t, R * .5, y + .02)]
            chunk(V, [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5), (0, 5, 6), (7, 2, 1), (7, 3, 2), (7, 4, 3), (7, 5, 4), (7, 6, 5), (7, 1, 0), (7, 0, 6)], c if i % 2 else mix(rgb(c), rgb("#ffffff"), .06), "matte", 0, 0, .15, levels=0)
    for o in ALL[n:]: xf(o, scale=k); xf(o, rot=rot); xf(o, tuple(p))


def hair():                                                  # her own: one thick plait over the shoulder
    hair_base()
    p, d = braid([(.39, .20, HZ - .20), (.525, .00, HZ - .35), (.525, -.30, HZ - .54), (.435, -.555, HZ - .76), (.365, -.610, HZ - .99)], .132, .090, 10)
    chunk(*limb([p - d * .1, p + d * .9], [.066, .062], 12), GOLD, "silk", .010, .5, .2, levels=1); tassel(p + d * .6, d, .105)


# ------------------------------------------------------------------ hat
def hat():                                                   # flat crown, wide flat brim, carnation at the side
    n = len(ALL); c = TEAL
    chunk(*loft([crown(.505, .002), crown(.505, .10), crown(.480, .30, .04), crown(.455, .385, .03), crown(.40, .405, .02), crown(.20, .385)]), H.hollow(c), "matte", .016, .42, .34, 34)
    b = lambda k, dz: brim(k, dz, .58, (.10, .22), .03)
    br = chunk(*loft([b(0, .03), b(.55, .028), b(1.0, .024), b(1.0, -.026), b(.55, -.030), b(0, -.03)], closed=True), c, "matte", .014, .55, .28, 35)
    for up in (1, -1): trace(br, [(x * .955, y * .955, z) for x, y, z in b(1.0, up * .3)], .011, STITCH, (.034, .026), (0, 0, -up), closed=True)
    rb = chunk(*loft([band(.45, .035), band(.532, .035), band(.522, .145), band(.45, .145)], closed=True), GOLD, "matte", .012, .45, .25, 40)
    sheet(rb, lambda u, v: (.42 + .10 * u, 1, .040 + .10 * v), (-.35, -1, 0), 2, 2, .014, "#d98a12")      # the ribbon is folded over at the back
    carnation((-.345, -.430, .135), 1.05, (0, 0, -38)); wear(n, (-7, 5, -2)); [xf(o, (0, 0, -.035)) for o in ALL[n:]]


# ------------------------------------------------------------------ body
def neck():                                                  # slimmer than his, runs up into the head
    m = 16; R = [[(math.sin(TAU * i / m) * w, y - math.cos(TAU * i / m) * d, z) for i in range(m)] for z, w, d, y in ((.80, .29, .235, .005), (.870, .232, .205, .005), (.93, .190, .184, .000), (1.02, .176, .176, -.002), (1.10, .180, .180, .0), (1.20, .19, .19, .01), (1.27, .19, .19, .02))]
    o = chunk(*loft(R), SKIN, "skin", .02, .2, 0, levels=2); x = lambda c: np.abs(c[:, 0])
    bump(o, lambda c: (c[:, 1] < .02) * smooth(.92, .99, c[:, 2]) * (.012 * np.exp(-((x(c) - .045 - .10 * np.clip((c[:, 2] - .90) / .24, 0, 1.2)) / .032) ** 2) - .012 * blob(c, (0, -.18, .915), (.034, .12, .026))) + (c[:, 1] > .05) * -.007 * np.exp(-(c[:, 0] / .03) ** 2))
    return tint(o, lambda c: 1 - (.26 * smooth(1.05, 1.13, c[:, 2]) + .08 * smooth(.95, .90, c[:, 2]))[:, None] * A((.5, 1, .9)))


def frill(R, z0, z1, amp, n, col, th=.012, y=0.0, tilt=.0):
    """gathered edge of the blouse around the neck"""
    m = n * 4; ring = lambda r, z, a: [((r + a * math.cos(TAU * i / 4)) * math.cos(TAU * i / m), (r + a * math.cos(TAU * i / 4)) * math.sin(TAU * i / m) * .94 + y, z + a * .5 * math.sin(TAU * i / 4)) for i in range(m)]
    r0, r1 = R; return chunk(*loft([ring(r0, z0, amp * .2), ring((r0 + r1) / 2, (z0 + z1) / 2 + tilt, amp * .7), ring(r1, z1, amp), ring(r1 - th, z1 - th * .3, amp), ring((r0 + r1) / 2 - th, (z0 + z1) / 2 + tilt - th, amp * .7), ring(r0 - th, z0, amp * .2)], closed=True), col, "matte", .004, .4, .15, 40, levels=0)


armholes = retold(H.armholes, ('"#2f6c99"', '"%s"' % CREAM2), ("BIND", '"%s"' % TEAL2), ("THREAD", '"%s"' % STITCH))


def torso():
    neck(); shirt = chunk(*loft([cham(w, f, b, z, c) for z, w, f, b, c in TS]), CREAM, "matte", .02, .22, .30, 40)
    for x in (-.135, -.09, -.045, .045, .09, .135): trace(shirt, [(x * .8, -1, .86), (x, -1, .80), (x * 1.05, -1, .70), (x * .9, -1, .60)], .009, CREAM2, None, FRONT, taper=True)      # gathers of the blouse
    frill((.205, .262), .905, .925, .012, 16, CREAM, y=.002)
    rows, gap, V, e = [.440, .490, .56, .70, .795, .858], [.050, .075, .100, .125, .150, .165], [], .032
    for z, g in zip(rows, gap):                              # short waistcoat, laced in front
        w, f, b, c = (tf(z, i) for i in (1, 2, 3, 4)); q = -.018 if z == rows[-1] else e; w += q; f += q; b += q; P = [(g, -f), (w - c * .9, -f), (w, -f + c), (w, b - c), (w - c, b), (0, b)]
        P = [(x, y, z + k) for (x, y), k in zip(P, [-.022, .0, .010, .010, .004, -.010] if z == rows[0] else [0] * 6)]; V += P + [(-x, y, k) for x, y, k in P[:-1][::-1]]
    v = make(V, [(j * 11 + i, j * 11 + i + 1, (j + 1) * 11 + i + 1, (j + 1) * 11 + i) for j in range(5) for i in range(10)], smooth_shade=False)
    modify(v, "SOLIDIFY", thickness=.050, offset=1 if v.data.polygons[0].normal.y < 0 else -1); vv = [tuple(x.co) for x in v.data.vertices]; ff = [tuple(p.vertices) for p in v.data.polygons]; bpy.data.objects.remove(v)
    vest = carve(vv, ff, TEAL, "matte", .018, .40, .36, 36, soft=(16, 50))
    def rim(k, up):
        r = [[(p[0] + k * (1 if i == 0 else -1), p[1], p[2]) for p in (V[q * 11 + i] for q in range(6))] for i in (0, 10)]
        for q in r: q[0] = (q[0][0], q[0][1], q[0][2] + up)
        return r[0][::-1] + [(x * 1.06, y * 1.06, z + up) for x, y, z in V[1:10]] + r[1]
    bead(vest, rim(.008, .012), .018, TEAL2, "matte", inward); trace(vest, rim(.040, .046), .010, STITCH, (.028, .020), inward); bead(vest, [(p[0], p[1] * 1.1, p[2] - .012) for p in V[55:66]], .016, TEAL2, "matte")
    trace(vest, [(0, .3, z) for z in (.83, .70, .55, .445)], .010, "#123f3a", None, BACK)        # back: middle seam, two shaped seams, a bow over a strap
    for s in (-1, 1):
        for d, col, dash in ((0, "#123f3a", None), (.022, STITCH, (.028, .024))): trace(vest, [(s * (x + d), .4, z) for x, z in ((.265, .80), (.215, .68), (.150, .54), (.160, .455))], .009, col, dash, BACK)
        for d, col, dash in ((0, "#123f3a", None), (.022, STITCH, (.028, .024))): trace(vest, [(s * (x + d * .5), -.6, z) for x, z in ((.300, .66), (.245, .57), (.215, .50), (.222, .455))], .009, col, dash, FRONT)
        trace(vest, [(s * .5, .04, z) for z in (.580, .54, .50, .455)], .009, "#123f3a", None, (-s, 0, 0))
    sheet(vest, lambda u, v: (-.235 + .47 * u, 0, .545 + .050 * (v - .5) * (1 - .3 * abs(u * 2 - 1))), BACK, 8, 2, .014, TEAL2)
    p, n = near(vest)((0, 0, .550), BACK); k = len(ALL); bow((0, 0, 0), .62, GOLD, (0, 0, 180)); [xf(o, tuple(p + n * .012)) for o in ALL[k:]]
    on = near(vest); at = lambda x, z, up=.012: (lambda a: a[0] + a[1] * up)(on((x, -3, z), FRONT)); L = [(.505, .128), (.595, .150), (.685, .170), (.775, .190)]
    for z, x in L:                                           # eyelets and the lace
        for s in (-1, 1): a, k = on((s * (x + .004), -3, z), FRONT); stud(a, k, .022, .012, GOLD, "metal"); stud(a + k * .006, k, .011, .010, "#5a3510", "matte", 0)
    for (z0, x0), (z1, x1) in zip(L, L[1:]):
        for s in (-1, 1): a, b = at(s * x0, z0, .016), at(-s * x1, z1, .016); chunk(*limb([a, (a + b) / 2 + Vector((0, -.010 - .012 * (s > 0), 0)), b], [.0115] * 3, 6), GOLD, "matte", 0, 0, 0, levels=1)
    a, b = at(-L[0][1], L[0][0], .016), at(L[0][1], L[0][0], .016); chunk(*limb([a, (a + b) / 2 + Vector((0, -.012, 0)), b], [.0115] * 3, 6), GOLD, "matte", 0, 0, 0, levels=1)
    armholes(vest)
    bs = lambda z, e: cham(tf(z, 1) + e, tf(z, 2) + e, tf(z, 3) + e * .8, z, tf(z, 4)); belt = chunk(*loft([bs(.325, .022), bs(.345, .042), bs(.430, .040), bs(.452, .020)]), LEATHER, "leather", .012, .42, .2, 40)
    for z in (.352, .424): trace(belt, [(math.sin(t) * .6, -math.cos(t) * .6, z) for t in np.linspace(.35, TAU - .35, 16)], .008, "#c98d4c", (.026, .020), inward)
    for x in (.175, .220, .265): a, k = near(belt)((-x, -1, .388), FRONT); stud(a - k * .008, k, .011, .010, "#1f0e06", "matte", 0)
    by = -tf(.39, 2) - .064; oval = lambda rx, rz, m=16: [(rx * math.cos(TAU * (i + .5) / m), rz * math.sin(TAU * (i + .5) / m)) for i in range(m)]
    chunk(*loft([[(x, by + y, z + .388) for x, z in oval(rx, rz)] for rx, rz, y in ((.118, .078, .025), (.120, .080, .0), (.110, .071, -.022), (.094, .056, -.022), (.088, .050, -.012), (.05, .03, -.012))]), GOLD, "metal", .008, .6, .25, levels=1)
    lf = chunk(*slab(leaf(.044), .012, by - .018, .394), TEAL2, "matte", .004, .4, .1, levels=1); trace(lf, [(0, -1, .425), (0, -1, .345)], .006, "#7cc3a4", None, FRONT, .003, .02)
    for x, w in ((-.230, .022), (.215, .022)): sheet(belt, lambda u, v, x=x, w=w: (x + w * (2 * u - 1), 0, .315 + .148 * v), FRONT, 1, 5, .013, PLUM, hi=.5)
    hips = chunk(*loft([cham(.318, .255, .235, .225, .10), cham(.350, .300, .280, .31, .12), cham(.335, .305, .272, .375, .12)]), PLUM, "matte", .016, .3, .2, 25)
    trace(hips, [(0, -.4, .325), (.004, -.4, .28), (0, -.3, .235)], .010, PLUM2, None, FRONT); trace(hips, [(.040, -.4, .325), (.038, -.4, .285), (.010, -.4, .250)], .008, STITCH, (.022, .016), FRONT); trace(hips, [(0, .4, .335), (0, .4, .24)], .010, PLUM2, None, BACK)
    for s in (-1, 1): sheet(hips, lambda u, v, s=s: (s * (.075 + .165 * u), 0, .320 - (.080 + .014 * (1 - abs(2 * u - 1))) * v), BACK, 3, 2, .013, "#6b4375", hi=.4)


def leaf(k):
    """linden leaf, tip down"""
    P = [(0, .55), (.28, .92), (.70, .90), (.98, .48), (.88, -.02), (.50, -.52), (.0, -1.15)]; return [(x * k, z * k) for x, z in P + [(-x, z) for x, z in P[1:-1][::-1]]][::-1]


def scarf(): neckerchief(GOLD)


def arm_up(n):                                               # short puffed sleeve
    a, el, _ = ARM[n]; d = (el - a).normalized()
    ball = [(-.142, .04), (-.120, .092), (-.072, .136), (-.010, .160), (.060, .170), (.120, .160), (.160, .126), (.178, .104)]
    o = chunk(*limb([a + d * t for t, _ in ball], [q for _, q in ball], 12), CREAM, "matte", .014, .25, .25, 25)
    x = A(np.cross(d, (0, 1, 0))); x /= np.linalg.norm(x); y = np.cross(d, x)
    def gathers(c): q = c - A(a); t = q @ A(d); w = np.arctan2(q @ y, q @ x); return .010 * np.cos(11 * w + .6 * np.sin(3 * w)) * smooth(.02, .13, t) * smooth(.185, .15, t)
    bump(o, gathers); tint(o, lambda c: 1 - (np.clip(-gathers(c) * 14, 0, .2))[:, None] * A((.6, .9, 1.2)))
    c = chunk(*limb([a + d * t for t in (.160, .166, .176, .212, .222, .226)], [.092, .112, .120, .117, .110, .088], 14), TEAL, "matte", .010, .45, .2, 40, levels=1)
    trace(c, [tuple(A(a + d * .194) + (x * math.cos(t) + y * math.sin(t)) * .13) for t in (TAU * i / 12 for i in range(12))], .008, STITCH, (.024, .018), None, closed=True)
    chunk(*limb([a + d * .17, a + d * .25, el + d * .010], [.088, .092, .084], 10), SKIN, "skin", .010, .2, .08, 25)


def arm_lo(n, open_=True):
    _, el, wr = ARM[n]; s = 1 if n == "L" else -1; d = (wr - el).normalized(); u = A(np.cross(d, (0, 1, 0))); u /= np.linalg.norm(u); v = np.cross(d, u)
    P = catmull([el - d * .050, el + d * .0, el + (wr - el) * .28, el + (wr - el) * .62, wr], 2); chunk(*limb(P, list(np.interp(np.linspace(0, 1, len(P)), (0, .25, .5, .75, 1), (.060, .084, .090, .084, .070))), 10), SKIN, "skin", .012, .2, .18, 25)
    c = chunk(*limb([wr - d * t for t in (.135, .128, .116, -.004, -.014, -.018)], [.084, .104, .112, .100, .092, .076], 14), TAN, "leather", .010, .5, .25, 40, levels=1)      # wide leather wristband
    ring = lambda t: [tuple(A(wr - d * t) + (u * math.cos(a) + v * math.sin(a)) * .14) for a in (TAU * i / 12 for i in range(12))]
    for t in (.112, .006): trace(c, ring(t), .008, STITCH, (.024, .016), None, closed=True)
    chunk(*loft([[tuple(A(wr - d * (.058 + t)) + (u * math.cos(a) + v * math.sin(a)) * r) for a in (TAU * i / 14 for i in range(14))] for t, r in ((.018, .106), (.016, .118), (-.016, .116), (-.018, .104))]), GOLD, "matte", .004, .5, .1, levels=1)
    e = (Vector((0, -1, 0)) + d * d.y).normalized(); p = wr - d * .058 + e * .112; stud(p, e, .026, .018, "#e9c45a", "metal")
    if not open_: return
    q = (-d).to_track_quat("Z", "Y").to_matrix().to_4x4()
    for o in H.hand(s, *((20, .02) if s > 0 else (13, .06))): xf(o, rot=(0, 0, -12 if s > 0 else 40), scale=1.05); o.data.transform(q); xf(o, tuple(wr + d * .082))


def leg_up(n):                                               # wide riding breeches to the knee; built like his at the height of the deck
    s = 1 if n == "L" else -1; q = lambda x, w, f, b, z: cham(w, f, b, z, w * .42, dx=s * x)
    o = chunk(*loft([q(.235, .160, .165, .158, .070), q(.228, .176, .184, .172, .12), q(.215, .172, .188, .172, .24), q(.200, .158, .180, .168, .37)]), PLUM, "matte", .014, .35, .30, 25)
    bump(o, lambda c: .011 * np.exp(-((c[:, 2] - .150 - .16 * (c[:, 0] * s - .23)) / .016) ** 2) - .009 * np.exp(-((c[:, 2] - .184 - .16 * (c[:, 0] * s - .23)) / .015) ** 2) + .008 * np.exp(-((c[:, 2] - .225 + .20 * (c[:, 0] * s - .23)) / .016) ** 2))
    side = (-s, 0, 0); trace(o, [(s * .6, .0, z) for z in (.36, .28, .20, .11)], .010, PLUM2, None, side); trace(o, [(s * .6, .024, z) for z in (.36, .28, .20, .11)], .008, STITCH, (.024, .018), side)
    for dy, y in ((1, -.5), (-1, .5)): trace(o, [(s * .222, y, z) for z in (.36, .28, .20, .11)], .009, PLUM2, None, (0, dy, 0))
    h = chunk(*loft([q(.236, .150, .155, .150, .036), q(.236, .178, .184, .176, .042), q(.236, .184, .190, .180, .054), q(.235, .184, .190, .180, .098), q(.235, .176, .182, .172, .108), q(.235, .155, .160, .152, .110)]), GOLD, "matte", .008, .4, .2, 40, levels=1)
    trace(h, [(x, y, .076) for x, y, _ in q(.236, .3, .3, .3, 0)], .008, "#a8690c", (.026, .018), lambda p: (s * .236 - p[0], -p[1], 0), closed=True)
    for z in (.135, .185): p, k = near(o)((s * .6, -.055, z), side); stud(p, k, .016, .012, GOLD, "metal")


def leg_lo(n):                                               # laced ankle boot; sole, heel and place as his
    s = 1 if n == "L" else -1; k0 = len(ALL); F, B = FRONT, BACK
    shaft = carve(*loft([cham(.128, .142, .142, -.10, .055), cham(.124, .132, .138, -.02, .055), cham(.128, .134, .138, .05, .055), cham(.136, .142, .142, .105, .06)]), TAN, "leather", .016, .42, .30, 25, soft=(16, 50))
    bump(shaft, lambda c: .010 * np.exp(-((c[:, 2] + .015 - .25 * c[:, 1]) / .016) ** 2) - .008 * np.exp(-((c[:, 2] - .018 - .25 * c[:, 1]) / .014) ** 2))
    bead(None, [(x, y, .100) for x, y, _ in cham(.136, .142, .142, 0, .06)], .018, TAN2, "leather", closed=True)
    P = lambda y, w, h: [(-w, y, -.145), (w, y, -.145), (w * .98, y, -.145 + h * .50), (w * .52, y, -.145 + h), (-w * .52, y, -.145 + h), (-w * .98, y, -.145 + h * .50)]
    foot = carve(*loft([P(.145, .115, .19), P(.08, .128, .22), P(-.06, .142, .24), P(-.20, .152, .180), P(-.33, .118, .125), P(-.415, .052, .070)]), TAN, "leather", .014, .42, .32, 22, soft=(24, 60))
    trace(foot, [(x, y, .3) for x, y in ((-.16, -.225), (-.10, -.278), (-.04, -.298), (.04, -.298), (.10, -.278), (.16, -.225))], .011, "#5a2d10", None, (0, 0, -1)); trace(foot, [(x, y - .028, .3) for x, y in ((-.15, -.225), (-.095, -.278), (-.04, -.298), (.04, -.298), (.095, -.278), (.15, -.225))], .008, STITCH, (.020, .014), (0, 0, -1))      # toe cap
    sheet(foot, lambda u, v: ((-1 + 2 * u) * .36 * (1 if abs(2 * u - 1) > .5 else .8), .10 + .3 * (1 - abs(2 * u - 1)), -.125 + (.105 + .05 * (1 - abs(2 * u - 1))) * v), None, 8, 3, .014, TAN2, "leather", .5)
    trace(shaft, [(0, .4, z) for z in (.09, .05, .0, -.03)], .010, "#5a2d10", None, B)
    for q in (-1, 1):
        trace(shaft, [(q * .022, .4, z) for z in (.085, .05, .0, -.02)], .007, STITCH, (.020, .014), B); trace(shaft, [(q * .4, .02, z) for z in (.085, .05, .0, -.05)], .010, "#5a2d10", None, (-q, 0, 0)); trace(shaft, [(q * .4, .045, z) for z in (.085, .05, .0, -.05)], .008, STITCH, (.022, .016), (-q, 0, 0))
    chunk(*limb([(0, .150, .045), (0, .172, .110), (0, .160, .148), (0, .140, .125)], [.024, .022, .020, .018], 6, .45, up=(0, 1, 0)), TAN2, "leather", .006, .4, .2, levels=1)      # pull tab
    hs, hf = near(shaft), near(foot)
    def on(x, t):                                            # t: 0 at the top of the shaft .. 1 on the instep
        d = Vector((0, .75, -.66)).normalized(); q = Vector((x, -.140 - .130 * t, .085 - .085 * t)) - d * .4; H_ = [g(q, d) for g in (hs, hf)]; return min((h for h in H_ if h[0]), key=lambda h: (h[0] - q).length)
    T = [.08, .38, .68, 1.0]; pts = {}
    for t in T:
        for q in (-1, 1): p, m = on(q * .050, t); stud(p, m, .019, .012, "#e9c45a", "metal"); pts[q, t] = p + m * .014
    for t0, t1 in zip(T, T[1:]):
        for q in (-1, 1): a, b = pts[q, t0], pts[-q, t1]; m = on(0, (t0 + t1) / 2); c = m[0] + m[1] * (.018 + .009 * (q > 0)); chunk(*limb([a, c, b], [.0120] * 3, 5), CREAM, "matte", 0, 0, 0, levels=1)
    p, m = on(0, .06); k = len(ALL); bow((0, 0, 0), .36, CREAM, (-35, 0, 0)); [xf(o, tuple(p + m * .020)) for o in ALL[k:]]
    q = lambda y, w, z0, z1: [(-w, y, z0), (w, y, z0), (w, y, z1), (-w, y, z1)]
    O = ((.150, .117), (.10, .136), (-.06, .150), (-.21, .162), (-.33, .132), (-.41, .080), (-.445, .034)); chunk(*loft([q(y, w, -.188, -.146) for y, w in O]), "#3a2012", "matte", .008, .5, 0, levels=1)
    chunk(*loft([q(y * .985 - .001, w * .955, -.150, -.132) for y, w in O]), "#e3b878", "leather", .004, .4, 0, levels=1)      # welt
    for a in range(1, 3): e = 1.0 + .03 * (a - 1); chunk(*loft([[(x * e, .015 + (y - .015) * e, z) for x, y in ((-.110, .158), (.110, .158), (.118, .10), (.114, -.025), (-.114, -.025), (-.118, .10))] for z in (-.252 + .036 * (a - 1), -.219 + .036 * (a - 1))]), "#3a2012" if a == 1 else "#54301a", "matte", .006, .5, 0, levels=0)
    for o in ALL[k0:]: xf(o, rot=(5 if s > 0 else 13, 0, 20 * s)); xf(o, (s * .245, 0, -.095 + (.025 if s > 0 else 0)))


def fist():                                                  # her lower arm with the hand closed round a thing, for the game as `fist`
    import wardrobe as W
    old = H.arm_lo, W.SK; H.arm_lo, W.SK = arm_lo, SKIN
    try: W.fist()
    finally: H.arm_lo, W.SK = old


def heroine():
    j = (0, 0, NECK); o = [group("head", head, j), group("hat", hat, (0, .01, HAT)), group("moustache", hair, (0, -.40, MZ)), group("mouth", mouth, (0, -.40, ZM)), group("smile", smile, (0, -.40, ZM)), group("torso", torso, j), group("scarf", scarf, (0, 0, RR))]
    for s, n in SIDES:
        c = tuple(EYES[n][1])
        o += [group("eye" + n, lambda: eyeball(n), c), group("ko" + n, lambda: squeezed(n), c), group("brow" + n, lambda: brow(n), (s * .19, BROW_Y, HZ + .43))]
        for k, f in (("pupil", pupil), ("lid", lid)):
            q = group(k + n, lambda: f(n)); xf(q, c); q["piv"] = c; o.append(q)
        o += [group("armUp" + n, lambda: arm_up(n), tuple(ARM[n][0])), group("armLo" + n, lambda: arm_lo(n), tuple(ARM[n][1]))]
        for k, f, p in (("legUp", leg_up, (s * .20, 0, .36)), ("legLo", leg_lo, (s * .225, 0, .10))):
            q = group(k + n, lambda: f(n), (p[0], p[1], p[2] + DOWN)); xf(q, (0, 0, DOWN)); o.append(q)
    return o + [group("fist", fist, tuple(ARM["L"][1]))]


SETS = [(["torso"], ["torso", "scarf", "head"]), (["head"], ["moustache", "eyeL", "eyeR", "hat"]), (["hat"], ["head"]), (["moustache"], ["head", "moustache"]), (["mouth", "smile"], ["head"]), (["eyeL", "eyeR"], ["browL", "browR", "head"]), (["browL", "browR", "koL", "koR"], ["head"]), (["scarf"], ["torso", "head"]),
        (["armUpL", "armLoL"], ["torso", "armUpL", "armLoL"]), (["armUpR", "armLoR"], ["torso", "armUpR", "armLoR"]), (["fist"], ["fist"]), (["legUpL", "legUpR", "legLoL", "legLoR"], ["torso", "legUpL", "legUpR", "legLoL", "legLoR"])]

if __name__ == "__main__":
    start(5); C = heroine(); bake(SETS); finish(C, sys.argv[1])
