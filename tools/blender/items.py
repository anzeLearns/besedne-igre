"""48 category items. Each function returns one joined object about 1 unit tall,
centred on the origin, facing -Y.  Run: python items.py out_dir [sheet.png]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

W = "#ffffff"
STEEL = dict(rough=.25, metal=.95)
GLD = dict(rough=.22, metal=.9)
GLOSS = dict(rough=.22, coat=.5)


def star_pts(n, R, r, rot=0.0):
    return [((R if i % 2 == 0 else r) * math.sin(TAU * i / (2 * n) + rot), (R if i % 2 == 0 else r) * math.cos(TAU * i / (2 * n) + rot)) for i in range(2 * n)]


def circ(R, n=48, cx=0, cz=0):
    return [(cx + R * math.cos(TAU * i / n), cz + R * math.sin(TAU * i / n)) for i in range(n)]


def rrect(w, h, r, n=8):
    o = []
    for cx, cz, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        o += [(cx + r * math.cos(math.radians(a0 + 90 * i / n)), cz + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
    return o


def noisy(a, b, sc=6, k=1.0, seed=0):
    a, b = rgb(a), rgb(b)
    return lambda co: mix(np.tile(np.array(a), (len(co), 1)), b, np.clip(.4 + k * fbm(co, sc, 3, seed), 0, 1))


def vgrad(a, b, z0, z1, axis=2):
    a, b = rgb(a), rgb(b)
    return lambda co: mix(np.tile(np.array(a), (len(co), 1)), b, smooth(z0, z1, co[:, axis]))


def ring(R, r, color, z=0, seg=16, n=24, **k):
    return tube([(R * math.cos(a), R * math.sin(a), z) for a in np.linspace(0, TAU, n + 1)[:-1]], r, color, closed=True, seg=seg, sub=4, **k)


def eyes(x, y, z, r=.06, iris="#2a1a12", white=True, look=0):
    o = []
    for s in (-1, 1):
        if white:
            o.append(ell((r, r * .8, r * 1.1), (s * x, y, z), W, n=28, rough=.15, coat=.6))
            o.append(ell((r * .62, r * .45, r * .70), (s * x + look, y - r * .55, z), iris, n=24, rough=.12, coat=.8))
            o.append(ell((r * .2, r * .12, r * .22), (s * x + look - r * .2, y - r * .97, z + r * .26), W, n=12, rough=.1, emit=.5))
        else:
            o.append(ell((r, r * .7, r * 1.15), (s * x, y, z), iris, n=24, rough=.12, coat=.8))
            o.append(ell((r * .3, r * .15, r * .32), (s * x - r * .25, y - r * .62, z + r * .4), W, n=12, rough=.1, emit=.5))
    return o


# ================================================================= HRANA
def burger():
    bun = lathe([(0, .30), (.25, .285), (.43, .20), (.50, .06), (.46, .0), (0, .0)], seg=80, sub=10, rough=.45, coat=.2)
    displace(bun, .01, 5)
    paint(bun, vgrad("#e9a548", "#c06a1f", .02, .26))
    place(bun, (0, 0, .13))
    ses = []
    for i in range(70):
        a, r = i * 2.399, .43 * math.sqrt((i + .5) / 70)
        z = .13 + np.interp(r, [0, .25, .43, .5], [.30, .285, .20, .06]) + .004
        ses.append(ell((.014, .009, .021), (0, 0, 0), "#fff0cc", n=12, rot=(math.degrees(r * 1.5), 0, random.random() * 40)))
        place(ses[-1], rot=(0, 0, math.degrees(a) + 90))
        place(ses[-1], (r * math.cos(a), r * math.sin(a), z))
    let = grid(lambda u, v: ((.36 + .20 * v) * math.cos(u * TAU), (.36 + .20 * v) * math.sin(u * TAU), .10 + .035 * v * math.sin(u * TAU * 11) + .02 * v * math.sin(u * TAU * 5) - .03 * v), 220, 10, color=lambda c: mix(np.tile(np.array(rgb("#c9e66a")), (len(c), 1)), rgb("#4fa32c"), smooth(.40, .55, np.hypot(c[:, 0], c[:, 1]))), rough=.4)
    modify(let, "SOLIDIFY", thickness=.014)
    tom = [lathe([(0, .055), (.17, .055), (.19, .03), (.17, 0), (0, 0)], "#e2392b", seg=48, rough=.25, coat=.4) for _ in range(4)]
    for i, t in enumerate(tom):
        place(t, (.27 * math.cos(i * 1.57 + .6), .27 * math.sin(i * 1.57 + .6), .045))
    ch = box((.92, .92, .022), color="#ffc02e", bev=.01, dens=.03, rough=.35)
    deform(ch, lambda c: c - np.column_stack([0 * c[:, 0], 0 * c[:, 0], .16 * smooth(.46, .66, np.hypot(c[:, 0], c[:, 1]))]))
    place(ch, (0, 0, .035), (0, 0, 40))
    pat = lathe([(0, .0), (.42, 0), (.485, -.05), (.47, -.12), (.40, -.14), (0, -.14)], seg=110, sub=8, rough=.7)
    displace(pat, .035, 13, 3)
    paint(pat, noisy("#6a3518", "#3a1a0b", 14))
    bot = lathe([(0, -.14), (.47, -.14), (.50, -.19), (.46, -.28), (.36, -.31), (0, -.31)], seg=80, sub=8, rough=.5)
    paint(bot, vgrad("#d98a35", "#f3cf8a", -.30, -.15))
    return join([bun, *ses, let, *tom, ch, pat, bot])


def pizza():
    def f(u, v):
        a = (u - .5) * .95
        r = .06 + .86 * v
        return (r * math.sin(a), 0, .46 - r * math.cos(a) * 1.02)
    ch = grid(f, 60, 60, rough=.35, coat=.2)
    modify(ch, "SOLIDIFY", thickness=.06, offset=0)
    displace(ch, .02, 8, 3)
    paint(ch, noisy("#ffcf4d", "#f08a24", 7, 1.2))
    cr = tube([(.94 * math.sin(a), 0, .46 - .93 * math.cos(a) * 1.02) for a in np.linspace(-.52, .52, 7)], [.07, .085, .078, .088, .08, .086, .07], seg=26, sub=12, rough=.7)
    displace(cr, .02, 7)
    paint(cr, noisy("#dc9a45", "#9a5318", 6, 1.3))
    drips = [tube([(x, -.01, z), (x + .01, -.03, z - .0), (x * .9, -.02, z + d)], [.03, .035, .02], "#ffc63c", rough=.3) for x, z, d in ()]
    pep = []
    for x, z, r in ((-.17, -.26, .125), (.16, -.20, .12), (0.0, .03, .10), (.02, -.36, .09)):
        p = lathe([(0, .03), (r * .8, .025), (r, .045), (r * 1.02, .02), (r * .9, 0), (0, 0)], seg=40, sub=5, rough=.3, coat=.3)
        paint(p, noisy("#d2342a", "#8e1a17", 12))
        pep.append(place(place(p, rot=(90, 0, 0)), (x, -.03, z)))
    bas = []
    for x, z, r in ((-.05, -.14, 30), (.13, -.02, -50), (-.20, -.08, 100)):
        l = ell((.035, .008, .075), color="#3d9a3a", n=24, rough=.4)
        bas.append(place(l, (x, -.052, z), (12, r, 0)))
    ol = [ring(.035, .014, "#262233", n=12, rough=.25) for _ in range(3)]
    for o, p in zip(ol, ((.10, -.10), (-.12, .0 - .40), (.2, -.36))):
        place(o, rot=(90, 0, 0)); place(o, (p[0], -.05, p[1]))
    return place(join([ch, cr, *pep, *bas, *ol, *drips]), rot=(0, 14, 0))


def apple():
    b = lathe([(0, .30), (.09, .335), (.24, .37), (.40, .25), (.42, .04), (.33, -.22), (.18, -.35), (.07, -.345), (0, -.32)], seg=90, sub=12, rough=.22, coat=.6)
    deform(b, lambda c: c * np.column_stack([1 + .04 * np.cos(5 * np.arctan2(c[:, 1], c[:, 0])) * smooth(.1, -.35, c[:, 2])] * 2 + [np.ones(len(c))]))

    def col(c):
        n = fbm(c * (7, 7, 1.2), 1.4, 3)
        k = mix(np.tile(np.array(rgb("#d3202a")), (len(c), 1)), rgb("#f2b63c"), np.clip(.9 * smooth(.0, .5, n + .35 * c[:, 0]), 0, .8))
        return mix(k, rgb("#a9c23f"), smooth(.17, .05, np.hypot(c[:, 0], c[:, 1])) * (c[:, 2] > 0))
    paint(b, col)
    st = tube([(0, 0, .29), (.01, 0, .40), (.05, 0, .50)], [.018, .016, .026], "#5b3518", seg=12)

    def leaf(u, v):
        w = .10 * math.sin(math.pi * v ** .8)
        return (.03 + .34 * v, (u - .5) * 2 * w, .42 + .13 * math.sin(v * 2.4) + .05 * abs(u - .5))
    l = grid(leaf, 16, 26, color="#58b035", rough=.4)
    modify(l, "SOLIDIFY", thickness=.012)
    return join([b, st, l])


def icecream():
    cone = lathe([(0, -.62), (.03, -.61), (.255, -.02), (.27, 0), (.24, .0)], seg=140, sub=26, rough=.7)
    a = np.arctan2(coords(cone)[:, 1], coords(cone)[:, 0]); z = coords(cone)[:, 2]
    g = np.maximum(smooth(.35, .0, np.abs(np.sin(a * 6 + z * 14))), smooth(.35, .0, np.abs(np.sin(a * 6 - z * 14))))
    deform(cone, lambda c: c * np.column_stack([1 + .05 * g, 1 + .05 * g, np.ones(len(c))]))
    paint(cone, mix(np.array(rgb("#b56f26")), np.array(rgb("#f0b861")), 1) if 0 else (lambda c: mix(np.tile(np.array(rgb("#c07a2c")), (len(c), 1)), rgb("#f3c06d"), g)))
    sc = []
    for (x, y, zz, r, c1, c2) in ((-.13, -.02, .12, .215, "#ff9fbd", "#ff7da3"), (.14, .02, .13, .21, "#fff2d0", "#ffe2a4"), (.0, 0, .36, .205, "#8a4d2a", "#6b3518")):
        s = ell(r, (x, y, zz), n=80, rough=.5)
        skirt = ell((r * 1.1, r * 1.1, r * .28), (x, y, zz - r * .62), n=60, rough=.5)
        j = join([s, skirt]); displace(j, .035, 9, 3); paint(j, noisy(c1, c2, 9)); sc.append(j)
    ch = ell(.07, (.02, -.02, .62), "#d5142e", n=32, **GLOSS)
    st = tube([(.02, -.02, .67), (.05, -.02, .78), (.12, -.02, .83)], .009, "#4f7a28", seg=8)
    waf = tube([(-.10, .06, .40), (-.24, .10, .84)], .035, "#e0a04c", seg=20, twist=lambda t, a: 1 + .12 * math.sin(a + t * 40), rough=.6, sub=30)
    sp = []
    for i in range(46):
        d = Vector((random.gauss(0, 1), random.gauss(-.5, 1), random.gauss(.5, .8))).normalized()
        p = Vector((0, 0, .36)) + d * .212
        t = d.cross(Vector((random.random(), random.random(), random.random()))).normalized() * .018
        sp.append(tube([p - t, p + t], .0065, random.choice(["#ff5d8f", "#ffd23f", "#4cc9f0", "#8bdc4e", W]), seg=8, sub=1, **GLOSS))
    return place(join([cone, *sc, ch, st, waf, *sp]), (0, 0, -.08), scale=.82)


def cheese():
    def solid_w():
        a0, a1 = -.42, .42
        poly = [(0, 0)] + [(.95 * math.sin(a), -.95 * math.cos(a)) for a in np.linspace(a0, a1, 14)]
        o = prism([(x, z + .48) for x, z in poly], .42, bev=.03, rough=.4)
        return place(o, rot=(90, 0, 0))
    w = solid_w()
    cut = []
    for (x, y, z, r) in ((.30, .05, .05, .10), (.22, .24, -.10, .07), (.13, -.05, .22, .09), (-.15, .22, .22, .075), (.38, -.2, .12, .06), (-.05, -.30, .21, .10), (.12, .40, .0, .06),
                         (-.28, -.10, -.02, .09), (.0, .47, .1, .05), (-.36, -.3, .1, .055), (.05, -.48, .0, .10), (.25, -.45, -.1, .06), (-.2, -.47, .08, .07)):
        cut.append(ell(r, (x, y, z), n=30))
    c = join(cut)
    modify(w, "BOOLEAN", object=c, operation="DIFFERENCE", solver="EXACT")
    bpy.data.objects.remove(c)
    w = remesh(w, .011, 4)
    w.data.materials[0] = material(rough=.4)
    paint(w, noisy("#ffce3d", "#ffb31a", 4))
    return place(place(w, rot=(0, 0, -62)), rot=(12, 0, 0))


def carrot():
    b = lathe([(0, .30), (.10, .31), (.185, .25), (.185, .12), (.145, -.12), (.09, -.36), (.03, -.58), (0, -.62)], seg=60, sub=16, rough=.5)
    deform(b, lambda c: c * np.column_stack([1 - .05 * smooth(.92, 1, np.sin(c[:, 2] * 47 + 2 * np.sin(np.arctan2(c[:, 1], c[:, 0]))))] * 2 + [np.ones(len(c))]))
    paint(b, lambda c: mix(noisy("#ff8a1f", "#f26a0c", 6)(c), rgb("#b8480a"), .6 * smooth(.9, 1, np.sin(c[:, 2] * 47 + 2 * np.sin(np.arctan2(c[:, 1], c[:, 0]))))))
    gr = []
    for i in range(9):
        a = i * 2.4; r = .03 + .012 * i
        tip = np.array((math.cos(a) * r * 2.6, math.sin(a) * r * 2.6, .62 + .12 * random.random()))
        gr.append(tube([(math.cos(a) * .03, math.sin(a) * .03, .29), tip * (.4, .4, .75), tip], [.014, .012, .006], "#4c9c33", seg=8))
        for t in np.linspace(.45, 1, 7):
            p = np.array((0, 0, .29)) * (1 - t) + tip * t
            for s in (-1, 1):
                gr.append(ell((.036, .012, .018), p + (s * .032 * math.cos(a + 1.57), s * .032 * math.sin(a + 1.57), .012), mix(rgb("#4ca534"), rgb("#8bd04a"), random.random()), n=10, rot=(0, -25 * s, math.degrees(a + 1.57))))
    return place(join([b, *gr]), rot=(0, 24, 0), scale=.92)


def donut():
    b = ring(.31, .19, "#e0a052", n=20, seg=48, rough=.6)
    place(b, scale=(1, 1, .92))
    displace(b, .008, 6)
    paint(b, vgrad("#c9822f", "#f0c581", -.12, .03))
    g = ring(.31, .200, "#ff7fb0", n=30, seg=56, rough=.18, coat=.7)
    place(g, scale=(1, 1, .92))
    th = lambda c: .035 + .035 * np.sin(np.arctan2(c[:, 1], c[:, 0]) * 7) + .025 * np.sin(np.arctan2(c[:, 1], c[:, 0]) * 11 + 1)

    def gl(c):
        z = np.maximum(c[:, 2], th(c))
        d = np.hypot(c[:, 0], c[:, 1]); k = np.where(c[:, 2] < th(c), .985, 1)
        t = d - .31
        f = (.31 + t * np.where(c[:, 2] < th(c), .90, 1)) / d
        return np.column_stack([c[:, 0] * f, c[:, 1] * f, z])
    deform(g, gl)
    sp = []
    for i in range(80):
        a, p = random.uniform(0, TAU), random.uniform(.35, 2.6)
        r = .31 + .202 * math.cos(p); z = .186 * math.sin(p)
        q = np.array((r * math.cos(a), r * math.sin(a), z)); d = np.array((random.gauss(0, 1), random.gauss(0, 1), 0)); d *= .022 / np.linalg.norm(d)
        sp.append(tube([q - d, q + d], .0095, random.choice(["#fff27a", "#5bd3ff", W, "#9be35a", "#ff4d6d", "#b388ff"]), seg=8, sub=1, **GLOSS))
    return place(join([b, g, *sp]), rot=(58, 0, 0), scale=.98)


def melon():
    a = np.linspace(math.pi, TAU, 40)
    fl = prism([(.50 * math.cos(t), .50 * math.sin(t)) for t in a], .22, bev=.012, rough=.35, coat=.2)
    modify(fl, "TRIANGULATE")
    paint(fl, "#f0374b")
    wh = tube([(.52 * math.cos(t), 0, .52 * math.sin(t)) for t in a[::4]] + [(.52, 0, 0)], .1, "#f4f7d0", seg=24, sub=8, caps=False, rough=.4)
    def shell(r0, r1, w, color, **k):
        pts = [(r0 * math.cos(t), r0 * math.sin(t)) for t in a] + [(r1 * math.cos(t), r1 * math.sin(t)) for t in a[::-1]]
        return prism(pts, w, color, bev=.012, **k)
    bpy.data.objects.remove(wh)
    s1 = shell(.50, .545, .222, "#eef6c4", rough=.4)
    s2 = grid(lambda u, v: ((.545 + .055 * math.sin(v * math.pi)) * math.cos(math.pi + u * math.pi), (v - .5) * .222, (.545 + .055 * math.sin(v * math.pi)) * math.sin(math.pi + u * math.pi)), 160, 12, rough=.3, coat=.4)
    paint(s2, lambda c: mix(np.tile(np.array(rgb("#2f8f3c")), (len(c), 1)), rgb("#8fd16a"), smooth(.2, .7, np.sin(np.arctan2(c[:, 2], c[:, 0]) * 30 + 6 * fbm(c, 5)))))
    sd = []
    for r, n in ((.16, 3), (.29, 5), (.41, 8)):
        for i in range(n):
            t = math.pi + math.pi * (i + .5) / n
            for y in (-1, 1):
                sd.append(ell((.017, .010, .028), (r * math.cos(t), y * .110, r * math.sin(t)), "#20130f", n=14, rot=(0, -math.degrees(t) + 90, 0), **GLOSS))
    return place(join([fl, s1, s2, *sd]), (0, 0, .28), (0, -14, 0))


# ================================================================= ZIVAL
def bee():
    b = ell((.27, .36, .27), n=90, rough=.6)
    paint(b, lambda c: mix(np.tile(np.array(rgb("#ffc21f")), (len(c), 1)), rgb("#2c1a12"), smooth(.1, .25, np.sin(c[:, 1] * 24 + .4)) * (c[:, 1] > -.12)))
    h = ell(.235, (0, -.36, .06), "#ffcf3f", n=60, rough=.6)
    st = lathe([(0, .10), (.02, .05), (.05, 0)], "#2c1a12", seg=20); place(st, (0, .33, 0), (-90, 0, 0))
    an = []
    for s in (-1, 1):
        an += [tube([(s * .07, -.42, .25), (s * .10, -.50, .40), (s * .17, -.56, .46)], .014, "#2c1a12", seg=10), ell(.034, (s * .17, -.56, .46), "#2c1a12", n=20)]
        for k, (r, x, z, a) in enumerate((((.22, .012, .15), .27, .36, -32), ((.15, .012, .11), .25, .22, 5))):
            an.append(ell(r, (s * x, -.02 + .10 * k, z), "#dff4ff", n=36, rot=(0, s * a, s * 20), rough=.08, coat=1, alpha=.55))
        for y in (-.15, 0, .13):
            an.append(tube([(s * .15, y, -.2), (s * .20, y - .02, -.30), (s * .17, y - .05, -.36)], .016, "#2c1a12", seg=8))
        an.append(ell((.035, .015, .022), (s * .145, -.555, .0), "#ff8f6b", n=16))
    sm = tube([(-.05, -.585, .0), (0, -.60, -.022), (.05, -.585, .0)], .009, "#5a2a18", seg=8)
    return place(join([b, h, st, *an, sm, *eyes(.095, -.55, .09, .06, white=False)]), rot=(0, 0, 28), scale=1.05)


def owl():
    b = remesh(join([ell((.33, .28, .40), (0, 0, -.08)), ell((.34, .28, .27), (0, -.01, .24)), lathe([(.09, 0), (.05, .1), (0, .16)], seg=24), ]), .013, 10)
    for s in (-1, 1):
        t = lathe([(.10, 0), (.06, .10), (.0, .19)], seg=24); place(t, (s * .22, -.02, .40), (0, s * 24, 0)); b = join([b, t])
    b = remesh(b, .012, 10)
    def c(q):
        k = noisy("#8a5a36", "#6b4226", 8)(q)
        fr = smooth(.0, .06, .235 - np.hypot(q[:, 0], (q[:, 2] + .12) * .72)) * (q[:, 1] < 0)
        chev = smooth(.2, .6, np.sin(q[:, 2] * 45 + 5 * np.abs(np.sin(q[:, 0] * 16))))
        return mix(k, mix(np.tile(np.array(rgb("#f6dfb4")), (len(q), 1)), rgb("#c98d52"), .8 * chev), fr)
    paint(b, c)
    o = [b]
    for s in (-1, 1):
        for k in range(18):
            a = TAU * k / 18
            o.append(ell((.030, .012, .085), (s * .145 + .135 * math.sin(a), -.265 + .02 * abs(math.sin(a)), .235 + .135 * math.cos(a)), mix(rgb("#fbeccb"), rgb("#d9a568"), k % 2 * .6), n=12, rot=(0, math.degrees(a), 0)))
        o.append(ell((.125, .05, .125), (s * .142, -.285, .235), "#ffb52e", n=40, **GLOSS))
        o.append(ell((.072, .03, .075), (s * .135, -.322, .235), "#170f0c", n=30, **GLOSS))
        o.append(ell((.024, .012, .024), (s * .135 - .025, -.348, .262), W, n=12, emit=.5))
        for r in range(4):
            for k in range(4 - r // 2):
                o.append(ell((.075, .035, .125), (s * (.335 - .012 * k), -.10 + .10 * k, .08 - r * .105), mix(rgb("#7a4c2b"), rgb("#4f2f1b"), (r + k) % 2 * .7), n=20, rot=(0, s * -8, s * 14)))
        for k in (-1, 0, 1):
            o.append(tube([(s * .13 + k * .035, -.20, -.44), (s * .13 + k * .05, -.27, -.47)], [.026, .018], "#f29a2e", seg=12))
    bk = lathe([(.05, 0), (.04, .05), (0, .12)], "#f29a2e", seg=24, rough=.35); place(bk, (0, -.30, .19), (160, 0, 0)); o.append(bk)
    return join(o)


def frog():
    b = remesh(join([ell((.36, .32, .27), (0, .04, -.08)), ell((.33, .27, .20), (0, -.10, .10))] + [ell(.125, (s * .19, -.10, .27)) for s in (-1, 1)] +
                    [ell((.15, .22, .16), (s * .32, .08, -.20)) for s in (-1, 1)] + [ell((.055, .06, .15), (s * .20, -.22, -.20)) for s in (-1, 1)] +
                    [ell((.05, .11, .03), (s * (.36 + .06 * k), -.17 - .02 * (1 - abs(k)), -.335), rot=(0, 0, s * k * 30)) for s in (-1, 1) for k in (-1, 0, 1)] +
                    [ell((.026, .075, .024), (s * (.20 + .055 * k), -.30, -.335), rot=(0, 0, s * k * 26)) for s in (-1, 1) for k in (-1, 0, 1)]), .012, 9)
    b.data.materials[0] = material(rough=.25, coat=.5)
    def c(q):
        k = mix(np.tile(np.array(rgb("#59b82e")), (len(q), 1)), rgb("#f0f2b6"), smooth(.02, -.12, q[:, 2] + .5 * (q[:, 1] + .12)) * smooth(-.05, -.18, q[:, 1]) * smooth(.24, .18, np.abs(q[:, 0])))
        n = fbm(q, 6, 2, 3)
        return mix(k, rgb("#2f7d1c"), .8 * smooth(.18, .28, n) * (q[:, 1] > -.15))
    paint(b, c)
    m = tube([(-.23, -.285, .10), (-.12, -.365, .045), (0, -.385, .035), (.12, -.365, .045), (.23, -.285, .10)], .010, "#235c14", seg=8)
    o = [b, m]
    for s in (-1, 1):
        o += [ell((.095, .06, .095), (s * .20, -.18, .285), "#ffe14d", n=36, **GLOSS), ell((.050, .03, .062), (s * .20, -.222, .285), "#140d08", n=26, **GLOSS), ell((.018, .01, .02), (s * .20 - .02, -.250, .31), W, n=12, emit=.5),
              ell((.05, .02, .03), (s * .25, -.27, .075), "#ff9b8a", n=16)]
    return place(join(o), scale=1.15)


def snail():
    foot = remesh(join([tube([(.45, 0, -.33), (.2, 0, -.31), (-.10, 0, -.30), (-.30, 0, -.24), (-.40, 0, -.02), (-.42, 0, .13)], [.02, .09, .125, .125, .105, .115], seg=30, sub=12)]), .012, 6)
    foot.data.materials[0] = material(rough=.3, coat=.4)
    deform(foot, lambda c: np.column_stack([c[:, 0], c[:, 1] * (1 + .5 * smooth(-.25, -.38, c[:, 2])), np.maximum(c[:, 2], -.40)]))
    paint(foot, noisy("#f2c894", "#dfa56a", 7))
    T = 2.6
    def sh(u, v):
        t = u * T * TAU; g = math.exp(-t * .115)
        r, R = .205 * g, .215 * g
        a = v * TAU
        rr = R + r * math.cos(a)
        return (rr * math.cos(t) * 1.02, r * math.sin(a) * 1.05 - .10 * (1 - g) * 0, rr * math.sin(t))
    s = grid(sh, 260, 36, rough=.25, coat=.6)
    place(s, scale=1.0)
    co = coords(s)
    n = len(co); 
    def c(q):
        r = np.hypot(q[:, 0], q[:, 2]); a = np.arctan2(q[:, 2], q[:, 0])
        band = np.sin(np.log(np.maximum(r, .005)) / .115 + a)
        k = mix(np.tile(np.array(rgb("#d9623a")), (len(q), 1)), rgb("#ffd08a"), smooth(-.3, .6, band))
        return mix(k, rgb("#8c3420"), .5 * smooth(.6, .95, np.sin(a * 26)))
    paint(s, c)
    place(s, (.10, 0, .02), (0, 35, 0), 1.0)
    cap = [ell((.10, .13, .10), (.10, 0, .02), "#e5834c", n=30, **GLOSS)]
    st = []
    for y in (-.07, .07):
        st += [tube([(-.40, y * .6, .18), (-.45, y * 1.1, .32), (-.47, y * 1.5, .42)], [.030, .022, .02], "#f2c894", seg=14), ell(.052, (-.475, y * 1.55, .45), W, n=26, **GLOSS), ell((.025, .030, .032), (-.512, y * 1.62 - .012, .455), "#1c110c", n=18, **GLOSS)]
    m = tube([(-.525, -.055, .10), (-.53, 0, .08), (-.525, .055, .10)], .008, "#8a4a2a", seg=8)
    return place(join([foot, s, *cap, *st, m]), rot=(0, 0, 35), scale=1.05)


def fish():
    b = ell((.42, .20, .30), n=110, **GLOSS)
    deform(b, lambda c: c * np.column_stack([np.ones(len(c)), 1 - .35 * smooth(.0, .42, c[:, 0]), 1 - .45 * smooth(.05, .42, c[:, 0])]))
    def c(q):
        k = mix(np.tile(np.array(rgb("#ff7a1a")), (len(q), 1)), rgb("#ffb03a"), smooth(.05, -.25, q[:, 2]))
        for x in (-.17, .10):
            d = np.abs(q[:, 0] - x + .3 * q[:, 2] ** 2)
            k = mix(k, rgb("#26130c"), smooth(.075, .065, d)); k = mix(k, rgb("#ffffff"), smooth(.055, .045, d))
        return k
    paint(b, c)
    def fin(pts, y=0, rot=(0, 0, 0), loc=(0, 0, 0)):
        f = prism(pts, .035, bev=.014, spline=True, rough=.35)
        modify(f, "TRIANGULATE")
        paint(f, "#ff8a22")
        return place(place(f, rot=rot), loc)
    o = [b, fin([(.0, .04), (.20, .24), (.27, .16), (.21, 0), (.27, -.16), (.20, -.24), (0, -.04)], loc=(.36, 0, 0)),
         fin([(-.20, 0), (-.10, .15), (.08, .17), (.20, .10), (.18, 0)], loc=(0, 0, .25)), fin([(-.06, 0), (.05, -.13), (.16, -.12), (.12, 0)], loc=(.02, 0, -.26))]
    for s in (-1, 1):
        o.append(fin([(0, .05), (.15, .09), (.20, 0), (.14, -.09), (0, -.05)], rot=(0, 12, s * 38), loc=(-.03, s * .17, -.05)))
        o += [ell((.075, .035, .080), (-.27, s * .125, .07), W, n=30, **GLOSS), ell((.045, .025, .052), (-.285, s * .150, .07), "#120c0a", n=24, **GLOSS), ell((.015, .01, .016), (-.300, s * .172, .092), W, n=10, emit=.5)]
    o.append(tube([(-.36, -.10, -.09), (-.42, 0, -.075), (-.36, .10, -.09)], .013, "#b8400c", seg=10))
    bub = [ell(r, p, "#d9f6ff", n=24, rough=.05, coat=1, alpha=.4) for r, p in ((.05, (-.50, -.05, .20)), (.032, (-.46, -.05, .33)), (.022, (-.52, -.05, .41)))]
    return place(join(o + bub), rot=(0, 0, 22), scale=1.05)


def penguin():
    b = remesh(join([ell((.31, .27, .38), (0, 0, -.10)), ell((.265, .24, .25), (0, -.01, .25))]), .013, 8)
    def c(q):
        k = np.tile(np.array(rgb("#22304a")), (len(q), 1))
        f = smooth(.0, .03, .22 - np.hypot(q[:, 0], (q[:, 2] + .14) * .72)) * (q[:, 1] < 0)
        for s in (-1, 1):
            f = np.maximum(f, smooth(0, .025, .115 - np.hypot(q[:, 0] - s * .085, (q[:, 2] - .24) * .85)) * (q[:, 1] < 0))
        return mix(k, W and rgb("#fdfaf2"), f)
    paint(b, c)
    o = [b, *eyes(.092, -.235, .27, .040, white=False)]
    bk = lathe([(.058, 0), (.045, .05), (0, .12)], "#ff9d2e", seg=24, rough=.35); place(bk, scale=(1.25, .75, 1)); place(bk, (0, -.23, .185), (97, 0, 0)); o.append(bk)
    for s in (-1, 1):
        o.append(ell((.055, .12, .24), (s * .325, .01, -.05), "#1c2840", n=36, rot=(0, s * -24, 0), rough=.55))
        f = remesh(join([ell((.05, .11, .032), (s * (.13 + .045 * k), -.20, -.475), rot=(0, 0, s * k * 22)) for k in (-1, 0, 1)]), .008, 5, "#ff9d2e"); o.append(f)
        o.append(ell((.035, .012, .022), (s * .155, -.222, .185), "#ff9fa0", n=16))
    sc = ring(.245, .052, "#e2372f", z=.085, n=22, seg=20, rough=.9); place(sc, scale=(1, .92, 1)); o.append(sc)
    o.append(tube([(.15, -.20, .08), (.18, -.29, -.02), (.19, -.30, -.20)], [.045, .06, .055], "#e2372f", flat=.4, seg=20, rough=.9))
    for z in (-.05, -.12): o.append(tube([(.13, -.318, z), (.19, -.335, z), (.25, -.315, z)], .012, W, seg=8, rough=.9))
    return join(o)


def bear():
    f = remesh(join([ell((.34, .30, .31), (0, 0, .13)), ell((.29, .26, .27), (0, .04, -.24))] + [ell((.105, .07, .105), (s * .25, .02, .40)) for s in (-1, 1)] +
                    [ell((.10, .10, .17), (s * .29, -.05, -.17), rot=(0, s * -28, 0)) for s in (-1, 1)] + [ell((.12, .15, .11), (s * .17, -.10, -.43)) for s in (-1, 1)]), .012, 9)
    displace(f, .008, 26, 2)
    def c(q):
        k = noisy("#a3643a", "#85492a", 12)(q)
        for s in (-1, 1):
            k = mix(k, rgb("#e2ad7c"), smooth(.075, .06, np.hypot(q[:, 0] - s * .25, q[:, 2] - .41)) * (q[:, 1] < 0))
            k = mix(k, rgb("#e2ad7c"), smooth(.085, .07, np.hypot(q[:, 0] - s * .17, q[:, 2] + .43)) * (q[:, 1] < -.18))
        return mix(k, rgb("#e2ad7c"), smooth(.19, .17, np.hypot(q[:, 0], (q[:, 2] + .24) * .9)) * (q[:, 1] < -.05))
    paint(f, c)
    mz = ell((.145, .11, .105), (0, -.27, .06), "#f0cda0", n=44, rough=.7)
    n = ell((.058, .035, .042), (0, -.375, .105), "#24130d", n=28, **GLOSS)
    m = [tube([(0, -.385, .07), (0, -.385, .035), (s * .03, -.375, .015), (s * .065, -.36, .03)], .008, "#4a2414", seg=8) for s in (-1, 1)]
    hon = lathe([(0, -.13), (.10, -.13), (.13, -.05), (.12, .05), (.085, .08), (.095, .11), (0, .11)], "#e9a02c", seg=40, **GLOSS); place(hon, (0, -.33, -.27))
    lab = box((.13, .02, .07), (0, -.457, -.29), "#fff3d6", bev=.01)
    return place(join([f, mz, n, *m, hon, lab, *eyes(.125, -.275, .19, .038, white=False)]), scale=1.02)


def ladybird():
    b = ell((.36, .42, .30), (0, .04, 0), n=110, **GLOSS)
    deform(b, lambda c: np.column_stack([c[:, 0], c[:, 1], np.maximum(c[:, 2], -.10)]))
    sp = ((.16, -.17), (.24, .06), (.13, .24), (.05, .06))
    def c(q):
        k = mix(np.tile(np.array(rgb("#e3202a")), (len(q), 1)), rgb("#ff5a3c"), smooth(.15, .3, q[:, 2]) * .5)
        for x, y in sp:
            k = mix(k, rgb("#1c1214"), smooth(.075, .068, np.hypot(np.abs(q[:, 0]) - x, q[:, 1] - y)))
        k = mix(k, rgb("#1c1214"), smooth(.013, .008, np.abs(q[:, 0])))
        return mix(k, rgb("#1c1214"), smooth(-.05, -.07, q[:, 2]))
    paint(b, c)
    h = ell((.23, .17, .19), (0, -.38, -.0), "#221618", n=50, **GLOSS)
    o = [b, h, *eyes(.105, -.50, .05, .068)]
    for s in (-1, 1):
        o += [tube([(s * .08, -.44, .16), (s * .12, -.52, .30), (s * .19, -.57, .34)], .014, "#221618", seg=10), ell(.032, (s * .19, -.57, .34), "#221618", n=18, **GLOSS)]
        o += [tube([(s * .25, y, -.05), (s * .40, y - .02, -.07), (s * .45, y - .03, -.17)], [.026, .024, .028], "#221618", seg=10) for y in (-.18, .05, .26)]
        o.append(ell((.03, .012, .02), (s * .155, -.515, -.035), "#ff8f8f", n=14))
    o.append(tube([(-.045, -.548, -.05), (0, -.553, -.07), (.045, -.548, -.05)], .008, "#ffd9c9", seg=8))
    return place(join(o), rot=(24, 0, 0)) and place(bpy.context.collection.objects[-1] if 0 else o[0], rot=(0, 0, 25))


# ================================================================= PREDMET
def umbrella():
    n = 8
    def f(u, v):
        a = u * TAU; t = (a * n / TAU) % 1; sc = 1 - .085 * math.sin(math.pi * t) * v ** 3
        r = .54 * math.sin(v * 1.42) * sc
        return (r * math.cos(a), r * math.sin(a), .40 * math.cos(v * 1.42) + .045 * math.sin(math.pi * t) * v ** 4)
    c = grid(f, 160, 40, rough=.45, coat=.2)
    paint(c, lambda q: mix(np.tile(np.array(rgb("#e8413b")), (len(q), 1)), rgb("#fff1d8"), (np.floor((np.arctan2(q[:, 1], q[:, 0]) % TAU) * n / TAU + 1e-4) % 2)))
    modify(c, "SOLIDIFY", thickness=.012)
    rb = [tube([np.array(f(i / n, v)) * (1.0, 1.0, 1) + (0, 0, -.012) for v in (.05, .35, .7, 1)], .006, "#8f98a3", seg=6, **STEEL) for i in range(n)]
    tp = [ell(.014, f(i / n, 1.0), "#f3c14a", n=12, **GLD) for i in range(n)]
    p = tube([(0, 0, .46), (0, 0, 0), (0, 0, -.45)], .014, "#c9d0d8", seg=14, **STEEL)
    h = tube([(0, 0, -.36), (0, 0, -.50), (.03, 0, -.58), (.10, 0, -.60), (.155, 0, -.55), (.16, 0, -.50)], .028, "#8a4f26", seg=18, **GLOSS)
    t = lathe([(0, .52), (.012, .48), (.02, .41), (.035, .39)], "#f3c14a", seg=20, **GLD)
    return place(join([c, *rb, *tp, p, h, t]), (0, 0, .03), (18, 20, 0), .95)


def bulb():
    g = lathe([(0, .46), (.16, .43), (.29, .28), (.30, .10), (.20, -.10), (.135, -.22), (.13, -.26)], "#ffe489", seg=64, sub=12, rough=.06, coat=1, emit=.55, alpha=.62)
    fil = tube([(-.05, 0, -.20), (-.09, 0, .02), (-.10, 0, .12), (-.05, 0, .18), (-.02, 0, .10), (.02, 0, .18), (.05, 0, .10), (.10, 0, .12), (.09, 0, .02), (.05, 0, -.20)], .012, "#fff4c2", seg=10, emit=4)
    th = lathe([(.13, -.25), (.145, -.27)] + [(.135 + .016 * math.cos(k * math.pi), -.285 - k * .021) for k in range(8)] + [(.12, -.46), (.06, -.50), (0, -.50)], "#c4cbd3", seg=50, sub=5, **STEEL)
    tip = lathe([(.055, -.50), (.045, -.54), (0, -.55)], "#39404a", seg=24, rough=.4)
    rays = [tube([(math.sin(a) * .42, 0, .12 + math.cos(a) * .42), (math.sin(a) * .52, 0, .12 + math.cos(a) * .52)], [.020, .012], "#ffd23f", seg=12, emit=.8) for a in np.linspace(-1.9, 1.9, 7)]
    return place(join([fil, th, tip, *rays, g]), (0, 0, .0), (0, 12, 0), .95)


def key():
    o = [prism(circ(.24, 56, 0, .27), .09, "#f4b72f", bev=.03, holes=[circ(.115, 40, 0, .29)], **GLD),
         tube([(0, 0, .05), (0, 0, -.52)], .05, "#f4b72f", seg=26, **GLD)]
    for z in (.02, -.05): o.append(ring(.062, .018, "#ffd978", z=z, n=18, **GLD))
    o.append(prism([(0, 0), (.20, 0), (.20, -.055), (.15, -.055), (.15, -.09), (.21, -.09), (.21, -.17), (.13, -.17), (.13, -.14), (.09, -.14), (.09, -.19), (0, -.19)], .055, "#f4b72f", bev=.010, loc=(0.02, 0, -.31), **GLD))
    for a in (0, 2.09, 4.19): o.append(ell(.035, (.18 * math.sin(a), -.045, .275 + .18 * math.cos(a)), "#ff5a4d", n=26, rough=.08, coat=1))
    return place(join(o), rot=(0, 32, 0), scale=1.08)


def clock():
    b = lathe([(0, -.13), (.34, -.13), (.38, -.10), (.395, 0), (.38, .10), (.355, .135), (.325, .12), (.32, .09), (0, .09)], "#26a69a", seg=100, sub=6, **GLOSS); place(b, rot=(90, 0, 0))
    fc = lathe([(0, .10), (.325, .10)], "#fff8e6", seg=80, sharp=True, rough=.4); place(fc, rot=(90, 0, 0))
    o = [b, fc]
    for i in range(60):
        a = TAU * i / 60; big = i % 5 == 0
        r = .285
        o.append(box((.016 if big else .006, .008, .05 if big else .020), (r * math.sin(a), -.103, r * math.cos(a)), "#26323c", rot=(0, math.degrees(a), 0), bev=.002, seg=1))
    for a, l, w in ((-55, .17, .030), (52, .25, .022)):
        h = prism([(-w / 2, -.04), (-w * .7, l * .6), (0, l), (w * .7, l * .6), (w / 2, -.04)], .012, "#26323c", bev=.003); place(h, rot=(0, a, 0)); o.append(place(h, (0, -.115 - w * .2, 0)))
    s = tube([(0, 0, -.06), (0, 0, .26)], .005, "#e53935", seg=8); place(s, rot=(0, 170, 0)); o.append(place(s, (0, -.130, 0)))
    o.append(ell((.028, .016, .028), (0, -.13, 0), "#e53935", n=20))
    for x in (-1, 1):
        bl = lathe([(0, .13), (.09, .115), (.145, .05), (.155, 0), (.13, 0)], "#ffca3a", seg=50, **GLD); o.append(place(bl, (x * .225, 0, .355), (0, x * 32, 0)))
        o.append(tube([(x * .15, 0, .30), (x * .235, 0, .40)], .018, "#aeb7c1", **STEEL)); 
        o.append(tube([(x * .20, 0, -.30), (x * .30, 0, -.46)], [.034, .022], "#ffca3a", seg=16, **GLD))
        o.append(ell(.028, (x * .295 + 0, 0, .49), "#ffca3a", n=16, **GLD))
    o.append(tube([(-.10, 0, .42), (-.08, 0, .54), (.08, 0, .54), (.10, 0, .42)], .018, "#aeb7c1", **STEEL))
    o.append(tube([(0, 0, .38), (0, 0, .46)], .014, "#aeb7c1", **STEEL)); o.append(ell((.05, .035, .035), (0, 0, .47), "#aeb7c1", n=20, **STEEL))
    return place(join(o), (0, 0, -.03), scale=.98)


def book():
    o = []
    for i, (c, w, d, h, z, r) in enumerate((("#3f63d6", .84, .62, .17, -.30, 5), ("#e4572e", .76, .56, .14, -.135, -9), ("#2fae66", .70, .52, .15, .02, 7))):
        g = []
        for zz in (h / 2 - .014, -h / 2 + .014): g.append(box((w, d, .028), (0, 0, zz), c, bev=.010, rough=.5))
        g.append(grid(lambda u, v: (-w / 2 + .012 - .035 * math.sin(v * math.pi), (u - .5) * d, (v - .5) * (h - .004)), 4, 16, color=c, rough=.5)); modify(g[-1], "SOLIDIFY", thickness=.024, offset=0)
        pg = box((w - .05, d - .05, h - .05), (.012, 0, 0), bev=.004, dens=.03, rough=.9)
        paint(pg, lambda q: mix(np.tile(np.array(rgb("#fff6e0")), (len(q), 1)), rgb("#cdbb95"), .8 * (np.sin(q[:, 2] * 400) > .3))); g.append(pg)
        for x in (-.8, .8): g.append(box((.03, .02, h - .03), (-w / 2 - .022 + .012 * 0, x * d * .4, 0), "#ffd36b", bev=.004, **GLD))
        g.append(prism(star_pts(5, .09, .042), .008, "#ffd36b", bev=.002, loc=(0, 0, 0), rot=(-90, 0, 0), **GLD)); place(g[-1], (0, 0, h / 2 + .004))
        o.append(place(join(g), (0, 0, z), (0, 0, r + 28)))
    gl = [ring(.095, .011, "#2b2f38", n=20, **GLOSS) for _ in (0, 1)]
    for s, q in zip((-1, 1), gl): place(q, rot=(78, 0, 0)); place(q, (s * .115, -.08, .20)); o.append(q)
    o.append(tube([(-.03, -.08, .23), (0, -.085, .245), (.03, -.08, .23)], .010, "#2b2f38", seg=8))
    for s in (-1, 1): o.append(tube([(s * .205, -.08, .21), (s * .20, .10, .21), (s * .19, .19, .14)], .009, "#2b2f38", seg=8))
    return place(place(join(o), (0, 0, .08)), rot=(20, 0, 0), scale=1.05)


def ball():
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=6, radius=.46)
    v = np.array([x.co[:] for x in bm.verts]); f = [[x.index for x in p.verts] for p in bm.faces]; bm.free()
    b2 = bmesh.new(); bmesh.ops.create_icosphere(b2, subdivisions=1, radius=1); ico = np.array([x.co.normalized()[:] for x in b2.verts]); 
    fc = np.array([p.calc_center_median().normalized()[:] for p in b2.faces]); b2.free()
    d = v / np.linalg.norm(v, axis=1)[:, None]
    dp = np.sort(np.column_stack([(d @ ico.T) * .9395 / .9155 * 1.0 - 0.0, d @ fc.T * .9395 / .9395]), axis=1)
    pent = (d @ ico.T).max(1); hexa = (d @ fc.T).max(1)
    # truncated icosahedron plane distances
    dpent, dhex = .9393, .9150
    a = np.concatenate([(d @ ico.T) / dpent, (d @ fc.T) / dhex], axis=1); s = np.sort(a, axis=1); gap = s[:, -1] - s[:, -2]
    isp = a.argmax(1) < 12
    r = .46 - .018 * smooth(.012, 0, gap) + .006 * smooth(0, .05, gap)
    o = make(d * r[:, None], f, **GLOSS)
    cols = np.where(isp[:, None], np.array(rgb("#23262f")), np.array(rgb("#fbfaf5"))) * (1 - .75 * smooth(.010, .002, gap))[:, None]
    paint(o, lambda q: cols)
    return place(o, rot=(18, 10, 14), scale=1.08)


def pencil():
    h = [(.085 * math.cos(a), .085 * math.sin(a)) for a in np.linspace(0, TAU, 7)[:-1]]
    b = prism(h, .74, "#ffb81c", bev=.010, rough=.3, coat=.4); place(b, rot=(90, 0, 0))
    b2 = coords(b)
    place(b, (0, 0, .03))
    cone = lathe([(.012, -.50), (.082, -.33)], seg=6 * 10, sub=14, rough=.7)
    paint(cone, lambda q: mix(noisy("#f0cc98", "#d8a868", 20)(q), rgb("#ffb81c"), smooth(-.352, -.345, q[:, 2] - .010 * np.abs(np.sin(np.arctan2(q[:, 1], q[:, 0]) * 3)))))
    tip = lathe([(0, -.56), (.012, -.545), (.028, -.475), (0, -.47)], "#2e3038", seg=24, rough=.35)
    fe = lathe([(.084, .39), (.092, .40), (.088, .42), (.092, .44), (.088, .46), (.092, .48), (.088, .50), (.086, .51)], "#c7ced6", seg=40, sub=4, **STEEL)
    er = lathe([(.082, .50), (.084, .57), (.06, .61), (0, .615)], "#ff7f93", seg=40, rough=.8)
    p = join([b, cone, tip, fe, er])
    return place(p, (0, 0, .0), (0, 32, 0), 1.02)


def cup():
    b = lathe([(0, -.32), (.20, -.32), (.25, -.27), (.29, -.05), (.30, .22), (.315, .25), (.30, .262), (.283, .24), (.272, .0), (.22, -.24), (0, -.25)], seg=80, sub=8, rough=.18, coat=.6)
    def c(q):
        k = np.tile(np.array(rgb("#4aa8d8")), (len(q), 1)); a = np.arctan2(q[:, 1], q[:, 0])
        z = q[:, 2]
        k = mix(k, rgb("#ffffff"), smooth(.012, .006, np.abs(z - .13 - .02 * np.sin(a * 12))))
        k = mix(k, rgb("#ffffff"), smooth(.012, .006, np.abs(z + .17 - .02 * np.sin(a * 12))))
        d = np.hypot((a * 8 / TAU * 1.0) % 1 - .5, (z + .02) * 5.5)
        k = mix(k, rgb("#ffd84d"), smooth(.24, .20, d))
        return mix(k, rgb("#ffffff"), (np.hypot(q[:, 0], q[:, 1]) < .295) * (z > -.2) * smooth(.0, .01, .2955 - np.hypot(q[:, 0], q[:, 1]) - .02 * 0) * (np.hypot(q[:, 0], q[:, 1]) < np.interp(z, [-.25, 0, .24], [.222, .275, .286])))
    paint(b, c)
    h = tube([(.27, 0, .14), (.40, 0, .17), (.47, 0, .04), (.42, 0, -.11), (.26, 0, -.15)], .036, "#4aa8d8", seg=22, flat=1.3, rough=.18, coat=.6)
    cf = lathe([(0, .175), (.28, .175)], "#5a2d14", seg=60, sharp=True, rough=.1, coat=.8)
    fm = paint(displace(lathe([(0, .185), (.10, .19), (.14, .178)], seg=40, sub=4, rough=.5), .02, 14), "#e6c39a")
    sau = lathe([(0, -.33), (.20, -.335), (.34, -.31), (.47, -.255), (.48, -.262), (.36, -.33), (.22, -.36), (0, -.36)], "#fdfdf8", seg=90, sub=6, rough=.18, coat=.6)
    rg = ring(.452, .010, "#4aa8d8", z=-.258, n=40, seg=10)
    st = [tube([(x, 0, .30), (x + .05, 0, .40), (x - .04, 0, .50), (x + .02, 0, .60)], [.012, .026, .022, .004], W, seg=14, rough=.9, alpha=.45) for x in (-.09, .08)]
    return place(join([b, h, cf, fm, sau, rg, *st]), (0, 0, -.06), (18, 0, -20))


# ================================================================= DRZAVA
def globe():
    g = ell(.36, n=170, rough=.25, coat=.5)
    def c(q):
        n = fbm(q, 3.0, 4, 5) + .10
        k = mix(np.tile(np.array(rgb("#2b8fd6")), (len(q), 1)), rgb("#7fd0f2"), smooth(-.12, .02, n))
        l = mix(np.tile(np.array(rgb("#6cc04a")), (len(q), 1)), rgb("#d9b45c"), smooth(.12, .35, n + .25 * fbm(q, 6, 2, 1)))
        k = mix(k, l, smooth(.02, .035, n))
        return mix(k, rgb("#ffffff"), smooth(.29, .315, np.abs(q[:, 2]) + .06 * n))
    n = fbm(coords(g), 3.0, 4, 5) + .10
    paint(g, c)
    deform(g, lambda q: q * (1 + .035 * smooth(.02, .05, n))[:, None])
    place(g, (0, 0, .07), (0, 23, 0))
    ax = tube([(.44 * math.sin(a), 0, .07 + .44 * math.cos(a)) for a in np.linspace(math.radians(23), math.radians(203), 13)], .022, "#f0b437", seg=16, **GLD)
    nb = [ell(.032, (s * .44 * math.sin(math.radians(23)), 0, .07 + s * .44 * math.cos(math.radians(23))), "#ffd36b", n=20, **GLD) for s in (-1, 1)]
    st = lathe([(.022, -.36), (.03, -.40), (.05, -.43), (.10, -.45), (.24, -.48), (.25, -.52), (0, -.52)], "#8a4f26", seg=60, sub=5, **GLOSS)
    return join([g, ax, *nb, st])


def eiffel():
    o = []
    C = "#a9714a"
    prof = lambda t: .30 * (1 - t) ** 2.1 + .018
    H = 1.0
    lv = np.linspace(0, .94, 15)
    for sx in (-1, 1):
        for sy in (-1, 1):
            o.append(tube([(sx * prof(t), sy * prof(t), t * H) for t in np.linspace(0, .96, 9)], [.030, .026, .022, .018, .015, .012, .010, .008, .007], C, seg=8, sub=4, rough=.45, metal=.35))
    for a, b in zip(lv[:-1], lv[1:]):
        for k in range(4):
            r = lambda s, t: (np.array([(s, -1), (1, s), (-s, 1), (-1, -s)][k]) * prof(t))
            for s in (-1, 1):
                p, q = r(s, a), r(-s, b)
                o.append(tube([(*p, a * H), (*q, b * H)], .0065, C, seg=6, sub=1, rough=.45, metal=.35))
            p, q = r(-1, b), r(1, b); o.append(tube([(*p, b * H), (*q, b * H)], .0065, C, seg=6, sub=1, rough=.45, metal=.35))
    for t, e in ((.20, .045), (.42, .035), (.86, .030)):
        w = 2 * prof(t) + e; o.append(box((w, w, .035), (0, 0, t), "#c08558", bev=.008, rough=.45, metal=.3))
    for k in range(4):
        ar = tube([(.215 * math.cos(a), -.262 + .10 * math.sin(a) * .6, .02 + .155 * math.sin(a)) for a in np.linspace(.0, math.pi, 9)], .012, C, seg=8, rough=.45, metal=.35); place(ar, rot=(0, 0, 90 * k)); o.append(ar)
    o.append(tube([(0, 0, .92), (0, 0, 1.07)], [.012, .004], C, seg=8))
    o.append(box((.80, .80, .04), (0, 0, -.02), "#cfc4ae", bev=.012)); 
    for sx in (-1, 1):
        for sy in (-1, 1): o.append(box((.13, .13, .05), (sx * .31, sy * .31, .02), "#e6dcc6", bev=.012))
    return place(place(join(o), (0, 0, -.50)), rot=(0, 0, 25), scale=1.0)


def pyramid():
    o = []
    def pyr(w, x, y, rows, z0):
        h = w * .66 / rows
        for i in range(rows):
            s = w * (1 - i / rows); n = max(1, round(s / (w / rows) ))
            b = box((s, s, h * .98), (x, y, z0 + h * (i + .5)), bev=h * .12, seg=2, dens=.06, rough=.9)
            paint(b, lambda q, i=i, h=h: mix(noisy("#f0c878", "#d9a550", 7, 1.2, i)(q), rgb("#a8752f"), .7 * smooth(.35, .45, np.abs((((q[:, 0] + (np.abs(q[:, 1]) > np.abs(q[:, 0])) * (q[:, 1] - q[:, 0])) / h * .55 + .5 * (i % 2)) % 1) - .5))))
            place(b, (0, 0, 0)); o.append(b)
    pyr(.80, .02, .05, 11, -.30); pyr(.38, -.38, -.26, 7, -.30)
    d = lathe([(0, -.29), (.55, -.30), (.68, -.35), (.60, -.40), (0, -.42)], seg=80, sub=6, rough=.95); displace(d, .05, 4); paint(d, noisy("#f6d58c", "#e3b25e", 5)); o.append(d)
    tr = tube([(.44, -.32, -.32), (.46, -.33, -.14), (.42, -.33, .04)], [.032, .026, .022], "#9a6a35", seg=14, twist=lambda t, a: 1 + .16 * math.sin(t * 60), sub=20); o.append(tr)
    for k in range(9):
        a = TAU * k / 9
        lf = grid(lambda u, v: (.42 + math.cos(a) * .24 * v + (u - .5) * -.09 * math.sin(a) * math.sin(math.pi * (v * .9 + .1)), -.33 + math.sin(a) * .24 * v + (u - .5) * .09 * math.cos(a) * math.sin(math.pi * (v * .9 + .1)), .04 + .10 * math.sin(v * 2.4) - .10 * v * v - .03 * abs(u - .5)), 6, 14, color=mix(rgb("#4fa63a"), rgb("#8cc84a"), k % 2 * .7), rough=.5)
        modify(lf, "SOLIDIFY", thickness=.008); o.append(lf)
    return place(join(o), (0, 0, .08), (14, 0, 18), .95)


def torii():
    R = "#dd3b2a"; o = []
    for s in (-1, 1):
        o += [tube([(s * .36, 0, -.42), (s * .33, 0, .22)], [.052, .046], R, seg=30, **GLOSS), lathe([(0, -.50), (.085, -.50), (.085, -.42), (.06, -.40), (0, -.40)], "#2d2a2e", seg=30, sub=4)]
        place(o[-1], (s * .362, 0, 0))
    def bm(w, h, d, z, lift, c):
        b = box((w, d, h), bev=.012, dens=.06, color=c, **GLOSS); deform(b, lambda q: q + np.column_stack([q[:, 0] * .06 * (q[:, 2] > 0), 0 * q[:, 0], lift * (np.abs(q[:, 0]) / (w / 2)) ** 2.4])); return place(b, (0, 0, z))
    o += [bm(1.02, .075, .10, .30, .07, R), bm(1.12, .055, .15, .365, .08, "#2d2a2e"), bm(.86, .065, .07, .12, 0, R), box((.11, .06, .12), (0, 0, .215), "#2d2a2e", bev=.01), box((.075, .065, .085), (0, 0, .215), "#ffd36b", bev=.006, **GLD)]
    for s in (-1, 1): o.append(box((.035, .09, .05), (s * .41, 0, .12), "#2d2a2e", bev=.006))
    rope = tube([(-.30, -.045, .075), (0, -.05, .02), (.30, -.045, .075)], .018, "#f2dfae", seg=18, sub=30, twist=lambda t, a: 1 + .2 * math.cos(3 * a + t * 60)); o.append(rope)
    for x in (-.17, 0, .17):
        z = .02 + .055 * (x / .30) ** 2
        o.append(prism([(0, 0), (.045, 0), (.02, -.05), (.05, -.05), (.02, -.10), (.04, -.10), (0, -.15), (0, -.10), (-.02, -.10), (0, -.05), (-.02, -.05)], .006, W, bev=.001, loc=(x, -.052, z)))
    for i in range(26):
        a, r = random.uniform(0, TAU), random.uniform(.05, .5); o.append(ell((.024, .018, .007), (r * math.cos(a) * 1.1, r * math.sin(a) * .6, -.49), "#ffb7cf", n=10, rot=(random.random() * 20, 0, random.random() * 180)))
    return place(join(o), rot=(0, 0, 18))


def windmill():
    b = lathe([(.27, -.50), (.255, -.46), (.20, .0), (.165, .16), (.15, .165)], seg=8, sharp=True, rough=.7)
    modify(b, "SUBSURF", subdivision_type="SIMPLE", levels=4, render_levels=4)
    paint(b, lambda q: mix(np.tile(np.array(rgb("#fff3dc")), (len(q), 1)), rgb("#c0583a"), smooth(-.27, -.28, q[:, 2]) * (.6 + .4 * (np.sin(q[:, 2] * 180) > -.6))))
    cap = lathe([(.185, .15), (.18, .19), (.12, .28), (0, .32)], "#7a4022", seg=40, sub=6); 
    gal_ = [ring(.30, .012, "#f7f0e0", z=-.17, n=16, seg=8), ring(.30, .020, "#8a5a36", z=-.26, n=16, seg=8), lathe([(.2, -.265), (.31, -.265), (.31, -.285), (.2, -.285)], "#8a5a36", seg=16, sharp=True)]
    gal_ += [tube([(.30 * math.cos(a), .30 * math.sin(a), -.26), (.30 * math.cos(a), .30 * math.sin(a), -.17)], .008, "#f7f0e0", seg=6, sub=1) for a in np.linspace(0, TAU, 17)[:-1]]
    o = [b, cap, *gal_, box((.10, .03, .17), (0, -.262, -.41), "#2f7d53", bev=.01), box((.07, .03, .09), (0, -.215, -.06), "#9ed8ff", bev=.008, **GLOSS), box((.09, .025, .11), (0, -.210, -.06), W, bev=.006)]
    hub = [ell(.045, (0, -.26, .19), "#7a4022", n=24), tube([(0, -.12, .19), (0, -.26, .19)], .022, "#7a4022")]
    for k in range(4):
        g = [box((.022, .018, .50), (0, 0, .25), "#7a4022", bev=.005)]
        g += [box((.13, .008, .010), (.065, 0, z), "#8a5a36", bev=.002, seg=1) for z in np.linspace(.12, .49, 9)] + [box((.010, .008, .38), (.128, 0, .305), "#8a5a36", bev=.002, seg=1)]
        g.append(grid(lambda u, v: (.012 + .112 * u, .008 - .015 * math.sin(math.pi * u), .12 + .37 * v), 10, 10, color="#fffaf0")); modify(g[-1], "SOLIDIFY", thickness=.005)
        j = join(g); place(j, rot=(0, 22 + 90 * k, 0)); hub.append(place(j, (0, -.27, .19)))
    for i, c in enumerate(["#ff5a5f", "#ffd23f", "#ff8ac2"] * 4):
        x = -.44 + i * .08; o += [tube([(x, -.34 - .03 * (i % 2), -.50), (x, -.34 - .03 * (i % 2), -.40)], .006, "#4c9c33", seg=6, sub=1), lathe([(0, 0), (.022, .01), (.024, .03), (.012, .055), (0, .045)], c, seg=14, sub=3)]; place(o[-1], (x, -.34 - .03 * (i % 2), -.41))
    return place(join(o + hub), rot=(0, 0, 20), scale=.95)


def bigben():
    S, S2 = "#e0b878", "#c2935a"; o = [box((.30, .30, .74), (0, 0, -.16), S, bev=.01, dens=.05)]
    for k in range(4):
        g = [box((.018, .02, .60), (x, -.152, -.18), S2, bev=.004, seg=1) for x in (-.09, -.03, .03, .09)] + [box((.05, .03, .74), (.14, -.145, -.16), "#efd09a", bev=.006)]
        g += [box((.32, .02, .022), (0, -.156, z), S2, bev=.004, seg=1) for z in (-.44, -.30, -.14, .02, .14)]
        cl = lathe([(0, .012), (.125, .012), (.14, .02), (.15, .012), (.15, 0), (0, 0)], seg=50, sharp=True, rough=.3); paint(cl, lambda q: mix(np.tile(np.array(rgb("#fffbe8")), (len(q), 1)), rgb("#e0a52f"), np.hypot(q[:, 0], q[:, 1]) > .126)); place(cl, rot=(90, 0, 0)); place(cl, (0, -.185, .305)); g.append(cl)
        for i in range(12): a = TAU * i / 12; g.append(box((.008, .006, .024), (.108 * math.sin(a), -.199, .305 + .108 * math.cos(a)), "#2a3140", rot=(0, math.degrees(a), 0), bev=.001, seg=1))
        for a, l in ((60, .06), (-20, .095)): h = box((.010, .006, l), (0, 0, l / 2), "#2a3140", bev=.002, seg=1); place(h, rot=(0, a, 0)); g.append(place(h, (0, -.203, .305)))
        o.append(place(join(g), rot=(0, 0, 90 * k)))
    o += [box((.36, .36, .34), (0, 0, .305), S, bev=.012), box((.42, .42, .035), (0, 0, .485), "#efd09a", bev=.01), box((.40, .40, .03), (0, 0, .125), "#efd09a", bev=.01), box((.42, .42, .10), (0, 0, -.52), S2, bev=.012)]
    r = lathe([(.27, .50), (.19, .60), (.17, .63)], "#4c6273", seg=4, sharp=True, rough=.4, metal=.4); r2 = lathe([(.17, .63), (.17, .69)], "#e0a52f", seg=4, sharp=True, **GLD); r3 = lathe([(.19, .69), (.07, .85), (.0, 1.0)], "#4c6273", seg=4, sharp=True, rough=.4, metal=.4)
    for x in (r, r2, r3): place(x, rot=(0, 0, 45)); x.data.polygons.foreach_set("use_smooth", [False] * len(x.data.polygons)); o.append(x)
    o.append(tube([(0, 0, .98), (0, 0, 1.08)], [.010, .004], "#e0a52f", seg=8, **GLD))
    return place(place(join(o), (0, 0, -.20)), rot=(0, 0, 28), scale=.72)


def maple():
    h = [(0, .50), (.075, .35), (.17, .40), (.135, .17), (.25, .29), (.275, .225), (.42, .25), (.375, .12), (.43, .075), (.22, -.10), (.25, -.18), (.02, -.145)]
    p = h + [(-x, z) for x, z in h[::-1][:-1]]
    l = prism(p, .10, bev=.035, bseg=6, rough=.35, coat=.4)
    modify(l, "TRIANGULATE")
    modify(l, "SUBSURF", subdivision_type="SIMPLE", levels=2, render_levels=2)
    paint(l, vgrad("#ff3b30", "#c81420", .3, -.3))
    v = [tube([(0, -.052, -.14), tuple((a * .5, -.054, -.14 + (b + .14) * .5)), (a, -.050, b)], [.012, .009, .003], "#ff8f7a", seg=8) for a, b in ((0, .40), (.31, .20), (-.31, .20), (.17, -.12), (-.17, -.12), (.12, .30), (-.12, .30))]
    v.append(tube([(0, 0, -.12), (.01, 0, -.30), (.05, 0, -.50)], [.026, .020, .026], "#b3121e", seg=14))
    return place(join([l, *v]), rot=(0, 10, 16), scale=1.05)


def balloon():
    n = 12
    b = grid(lambda u, v: ((lambda r: (r * math.cos(u * TAU), r * math.sin(u * TAU)))((np.interp(v, np.linspace(0, 1, 11), [0, .16, .27, .345, .38, .375, .335, .27, .195, .13, .085])) * (1 + .035 * abs(math.sin(u * TAU * n / 2)))) + (.56 - .78 * v ** 1.12,)), 192, 50, rough=.45)
    modify(b, "SMOOTH", iterations=6)
    P = [rgb(c) for c in ("#ff5a4d", "#ffd23f", "#2fb5a8", "#fff5e0")]
    paint(b, lambda q: np.array([P[int((math.atan2(y, x) % TAU) * n / TAU + 1e-6) % 4] for x, y, z in q]))
    bs = lathe([(0, -.50), (.085, -.50), (.10, -.48), (.115, -.36), (.105, -.355), (.09, -.46), (0, -.47)], seg=60, sub=6, rough=.8); paint(bs, lambda q: mix(np.tile(np.array(rgb("#a86a34")), (len(q), 1)), rgb("#6d3e1a"), .7 * (np.sin(q[:, 2] * 260) * np.sin(np.arctan2(q[:, 1], q[:, 0]) * 24) > 0)))
    o = [b, bs, ring(.112, .013, "#7a4022", z=-.357, n=16, seg=10)] + [tube([(.10 * math.cos(a), .10 * math.sin(a), -.36), (.088 * math.cos(a), .088 * math.sin(a), -.20)], .005, "#5b3a1e", seg=6, sub=1) for a in np.linspace(0, TAU, 9)[:-1]]
    o.append(lathe([(0, -.24), (.03, -.27), (.022, -.31), (0, -.31)], "#ffb52e", seg=16, emit=3))
    return place(join(o), (0, 0, -.02), scale=1.02)


# ================================================================= POKLIC
def chefhat():
    b = lathe([(.27, -.36), (.285, -.35), (.285, -.10), (.27, -.08)], "#fdfcf8", seg=90, sub=6, rough=.8)
    deform(b, lambda q: q * np.column_stack([1 + .012 * np.sin(np.arctan2(q[:, 1], q[:, 0]) * 30)] * 2 + [np.ones(len(q))]))
    puffs = [ell((.17, .17, .19), (.21 * math.cos(a), .21 * math.sin(a), .10 + .02 * math.sin(3 * a)), n=36) for a in np.linspace(0, TAU, 9)[:-1]] + [ell((.27, .27, .24), (0, 0, .16), n=50), lathe([(0, -.14), (.27, -.12), (.30, -.02), (0, .05)], seg=50)]
    p = remesh(join(puffs), .014, 9, "#ffffff"); p.data.materials[0] = material(rough=.8)
    bd = lathe([(.29, -.34), (.296, -.33), (.296, -.27), (.29, -.26)], "#e23d36", seg=80, sub=4, rough=.6)
    sp = prism([(-.025, -.28), (.025, -.28), (.028, .02), (.07, .06), (.09, .14), (.06, .22), (0, .25), (-.06, .22), (-.09, .14), (-.07, .06), (-.028, .02)], .04, "#c98a4a", bev=.014, spline=True, rough=.6); modify(sp, "TRIANGULATE")
    place(sp, (.30, -.27, -.06), (0, 26, 0))
    return place(join([b, p, bd, sp]), rot=(10, -8, 0), scale=1.1)


def hardhat():
    d = lathe([(0, .30), (.17, .28), (.30, .17), (.36, 0), (.365, -.05), (.34, -.05)], "#ffb81c", seg=90, sub=10, **GLOSS); deform(d, lambda q: q * (1, 1.12, 1))
    br = grid(lambda u, v: ((.355 + .06 * v) * math.cos(u * TAU), (.355 + (.06 + .16 * max(0, -math.sin(u * TAU)) ** 2) * v) * 1.12 * math.sin(u * TAU), -.035 - .02 * v - .05 * v * max(0, -math.sin(u * TAU)) ** 2), 110, 10, color="#ffb81c", **GLOSS); modify(br, "SOLIDIFY", thickness=.022, offset=0)
    ri = [tube([(x * (1 - .3 * abs(y)), .40 * y * 1.0, .005 + .305 * math.sqrt(max(0, 1 - y * y * .98)) - abs(x) * .16) for y in np.linspace(-.97, .97, 13)], .026, "#ffcb4a", seg=16, **GLOSS) for x in (-.12, 0, .12)]
    lm = [lathe([(0, .06), (.075, .055), (.085, .03), (.08, 0), (0, 0)], "#3a4048", seg=36, sub=4), lathe([(0, .078), (.05, .072), (.068, .055)], "#fff2b0", seg=30, sub=4, emit=1.6)]
    for l in lm: place(l, rot=(78, 0, 0)); place(l, (0, -.375, .13))
    st = tube([(-.36, 0, -.04), (-.28, -.05, -.26), (0, -.10, -.36), (.28, -.05, -.26), (.36, 0, -.04)], .016, "#39404a", flat=.5, seg=12)
    return place(join([d, br, *ri, *lm, st]), (0, 0, .02), (14, 0, 28), 1.12)


def stetho():
    T = "#e34b57"
    o = [tube([(-.24, 0, .38), (-.27, 0, .18), (-.16, 0, -.02), (0, 0, -.10)], .024, T, seg=18, **GLOSS), tube([(.24, 0, .38), (.27, 0, .18), (.16, 0, -.02), (0, 0, -.10)], .024, T, seg=18, **GLOSS),
         tube([(0, 0, -.08), (.0, .0, -.24), (.08, 0, -.40), (.24, 0, -.42), (.34, 0, -.28), (.32, 0, -.10)], .027, T, seg=20, **GLOSS), ell((.045, .035, .05), (0, 0, -.10), T, n=24, **GLOSS)]
    for s in (-1, 1): o += [tube([(s * .24, 0, .36), (s * .22, 0, .50), (s * .12, 0, .56)], .013, "#cfd6dd", **STEEL), ell((.036, .03, .03), (s * .11, 0, .562), "#2c323b", n=20, rough=.5)]
    o.append(tube([(-.235, 0, .46), (0, 0, .38), (.235, 0, .46)], .009, "#cfd6dd", **STEEL))
    c = lathe([(0, .05), (.10, .05), (.118, .035), (.12, .0), (.09, -.03), (.03, -.045), (0, -.045)], "#cfd6dd", seg=50, sub=5, **STEEL); f = lathe([(0, .055), (.092, .055), (.095, .048)], "#f7fbff", seg=50, sharp=True, rough=.3)
    h = prism([(0, -.045), (.05, .01), (.045, .045), (.02, .05), (0, .03), (-.02, .05), (-.045, .045), (-.05, .01)], .012, T, bev=.004)
    for x in (c, f): place(x, rot=(90, 0, 0)); place(x, (.32, -.0, 0))
    o += [c, f, place(h, (.32, -.06, 0))]
    return place(join(o), (0, 0, -.06), scale=.98)


def firehat():
    d = lathe([(0, .33), (.14, .31), (.255, .20), (.30, .02), (.305, -.04)], "#d8271f", seg=100, sub=10, **GLOSS); deform(d, lambda q: q * (1, 1.15, 1))
    br = grid(lambda u, v: ((.30 + .12 * v) * math.cos(u * TAU), (.345 + (.10 + .16 * max(0, math.sin(u * TAU)) ** 2) * v) * math.sin(u * TAU), -.03 - .07 * v * v - .05 * v * max(0, math.sin(u * TAU)) + .02 * math.cos(2 * u * TAU) * v), 120, 12, color="#d8271f", **GLOSS); modify(br, "SOLIDIFY", thickness=.026, offset=0)
    rb = [tube([(math.cos(a) * r * .305, math.sin(a) * r * .35, .335 * math.sqrt(1 - r * r * .985) + .002) for r in np.linspace(.05, .98, 8)], .013, "#ff5a48", seg=10, **GLOSS) for a in np.linspace(0, TAU, 9)[:-1]]
    bd = lathe([(.306, -.03), (.314, -.02), (.312, .035), (.303, .04)], "#26282e", seg=90, sub=4, rough=.6); deform(bd, lambda q: q * (1, 1.15, 1))
    sh = prism([(-.14, .16), (-.07, .15), (0, .21), (.07, .15), (.14, .16), (.15, .0), (.10, -.12), (0, -.18), (-.10, -.12), (-.15, 0)], .04, "#ffcf3f", bev=.014, spline=False, **GLD); place(sh, (0, -.40, .10), (-16, 0, 0))
    fl = prism([(0, .12), (.03, .04), (.065, .03), (.07, -.04), (.04, -.09), (0, -.10), (-.04, -.09), (-.07, -.04), (-.05, .02), (-.02, .03)], .02, "#d8271f", bev=.006, spline=True, **GLOSS); place(fl, (0, -.432, .10), (-16, 0, 0))
    return place(join([d, br, *rb, bd, sh, fl]), (0, 0, -.06), (16, 0, 25), 1.12)


def palette():
    p = prism([(-.44, .05), (-.36, .30), (-.08, .40), (.24, .34), (.44, .12), (.42, -.14), (.26, -.22), (.12, -.13), (.02, -.20), (-.02, -.34), (-.22, -.36), (-.40, -.20)], .06, bev=.020, spline=True, holes=[circ(.055, 28, -.02, -.02)] and [], rough=.45, coat=.3)
    modify(p, "TRIANGULATE"); modify(p, "SUBSURF", subdivision_type="SIMPLE", levels=2, render_levels=2); paint(p, lambda q: noisy("#d99a55", "#b87333", 1, 1.4)(q * (2, 2, 14)))
    o = [p]
    for i, (x, z, c) in enumerate(((-.30, -.02, "#e63946"), (-.27, .19, "#ff9f1c"), (-.06, .28, "#ffe03d"), (.16, .23, "#3ec46d"), (.31, .08, "#2f86eb"), (-.22, -.22, "#9b5de5"))):
        b = ell((.075, .035, .065), (x, -.035, z), c, n=40, **GLOSS); displace(b, .03, 8, 2, i); o.append(b)
    o.append(ell((.055, .012, .062), (.30, -.028, -.10), "#6b4020", n=28))
    br = [tube([(0, 0, -.42), (0, 0, -.1), (0, 0, .24)], [.012, .024, .018], "#2f6fd6", seg=16, **GLOSS), lathe([(.018, .23), (.026, .25), (.028, .34), (.024, .35)], "#d5dbe1", seg=24, **STEEL), lathe([(.024, .345), (.040, .39), (.034, .45), (0, .54)], "#e63946", seg=30, sub=6, rough=.5)]
    o.append(place(place(join(br), rot=(0, 38, 0)), (.06, -.11, -.06)))
    return place(join(o), rot=(-10, 0, 10), scale=1.08)


def camera():
    o = [box((.86, .30, .52), (0, 0, -.04), "#2c3038", bev=.07, seg=6, rough=.55), box((.87, .305, .12), (0, 0, .17), "#cfd5dc", bev=.05, seg=5, **STEEL), box((.30, .24, .13), (0, .0, .27), "#cfd5dc", bev=.04, seg=5, **STEEL), box((.20, .02, .075), (0, -.122, .275), "#9adcff", bev=.012, rough=.05, coat=1)]
    L = [lathe([(.23, 0), (.24, .02), (.24, .06), (.225, .08), (.21, .10), (.215, .18), (.20, .20), (.17, .20), (.15, .12), (0, .12)], "#1d2026", seg=80, sharp=True, rough=.35), lathe([(.216, .115), (.226, .12), (.226, .165), (.216, .17)], "#454b55", seg=60, sharp=True, rough=.6), ring(.205, .010, "#ff5a48", z=.20, n=40, seg=10),
         lathe([(0, .175), (.08, .165), (.15, .13)], "#3b5bdb", seg=60, sub=8, rough=.03, coat=1, metal=.3), ell((.03, .02, .01), (-.055, .06, .178), W, n=16, emit=.7)]
    for l in L: place(l, rot=(90, 0, 0)); place(l, (0, -.14, -.05)); o.append(l)
    o += [lathe([(0, .30), (.045, .30), (.05, .28), (.05, .22), (0, .22)], "#e63946", seg=30, sub=3, **GLOSS)]; place(o[-1], (.29, 0, .02))
    d = lathe([(0, .30), (.07, .30), (.075, .29), (.075, .22), (0, .22)], "#3a4048", seg=20, sharp=True, rough=.4); o.append(place(d, (-.28, 0, .015)))
    o += [box((.10, .02, .06), (.31, -.155, .165), "#fff3c4", bev=.012, rough=.1, emit=.6)]
    o.append(tube([(-.43, 0, .15), (-.56, .10, .05), (-.52, .16, -.30), (-.10, .22, -.42), (.30, .20, -.42), (.54, .14, -.20), (.43, 0, .15)], .020, "#c0632a", flat=2.0, seg=12, rough=.6))
    return place(join(o), rot=(8, 0, -22), scale=.98)


def hammer():
    h = tube([(0, 0, -.52), (0, 0, -.30), (0, 0, 0), (0, 0, .30)], [.050, .058, .040, .036], seg=30, sub=14, rough=.5); paint(h, lambda q: noisy("#e6ac62", "#b8763a", 1, 1.4)(q * (18, 18, 1.4)))
    g = lathe([(0, -.55), (.055, -.545), (.064, -.50), (.062, -.24), (.050, -.21)], "#e4472e", seg=30, sub=6, rough=.7, coat=0)
    hd = [box((.22, .15, .15), (.0, 0, .36), "#8d97a3", bev=.02, **STEEL), lathe([(.05, 0), (.052, .05), (.085, .08), (.090, .15), (.078, .165), (0, .17)], "#aab3bd", seg=40, sub=4, **STEEL)]
    place(hd[1], rot=(0, -90, 0)); place(hd[1], (-.10, 0, .36))
    for s in (-1, 1): hd.append(tube([(.09, s * .035, .37), (.22, s * .05, .37), (.33, s * .06, .30), (.39, s * .062, .20)], [.060, .046, .032, .012], "#aab3bd", seg=20, flat=.62, **STEEL))
    w = [tube([(0, 0, -.40), (0, 0, .32)], .038, "#b9c1ca", seg=20, flat=1.6, **STEEL)]
    w.append(prism([(.13, .10), (.17, -.02), (.11, -.14), (0, -.17), (-.11, -.14), (-.17, -.02), (-.13, .10), (-.065, .14), (-.065, .0), (0, -.05), (.065, 0), (.065, .14)], .07, "#c7ced6", bev=.014, loc=(0, 0, .40), **STEEL))
    w.append(prism(circ(.12, 40), .07, "#c7ced6", bev=.014, holes=[[(.06 * math.cos(a), .06 * math.sin(a)) for a in np.linspace(0, TAU, 7)[:-1]]], loc=(0, 0, -.45), **STEEL))
    W_ = place(place(join(w), rot=(0, -42, 0)), (0, .10, 0)); H = place(join([h, g, *hd]), rot=(0, 38, 0))
    return place(join([H, W_]), scale=.92)


def scissors():
    o = []
    for s in (-1, 1):
        bl = prism([(-.045, -.03), (-.050, .10), (-.012, .58), (.006, .60), (.030, .10), (.045, -.03)], .028, "#d3dae1", bev=.007, **STEEL)
        hn = [tube([(0, 0, -.02), (.05, 0, -.12), (.13, 0, -.20)], [.045, .042, .045], "#ff6b35", seg=20, flat=.8, **GLOSS), tube([(.20 + .115 * math.cos(a), 0, -.33 + .15 * math.sin(a)) for a in np.linspace(0, TAU, 15)[:-1]], .040, "#ff6b35", closed=True, seg=20, **GLOSS)]
        j = join([bl, *hn]); 
        if s < 0: place(j, scale=(-1, 1, 1))
        place(j, rot=(0, s * -20, 0)); o.append(place(j, (0, s * .017, 0)))
    c = lathe([(0, .05), (.03, .048), (.038, .035), (.038, 0), (0, 0)], "#ffd36b", seg=30, sub=3, **GLD); place(c, rot=(90, 0, 0)); o += [c, box((.045, .01, .008), (0, -.052, 0), "#9a6a14", bev=.002, seg=1, rot=(0, 40, 0))]
    cm = [box((.60, .05, .09), (0, .0, .055), "#2fae9b", bev=.02, **GLOSS)] + [box((.014, .034, .15), (x, 0, -.055), "#2fae9b", bev=.005, seg=2, **GLOSS) for x in np.linspace(-.285, .285, 22)]
    o.append(place(place(join(cm), rot=(0, 58, 0)), (.24, .13, .12)))
    return place(join(o), (-.06, 0, -.03), (0, -10, 0), .92)


# ================================================================= MESTO
WIN = dict(rough=.2, emit=1.3)


def hroof(w, d, h, z, c, ov=.05, x=0, y=0):
    """pitched roof with tile rows"""
    o = []
    n = 9
    sl = math.hypot(w / 2 + ov, h)
    for s in (-1, 1):
        r = grid(lambda u, v: (s * (w / 2 + ov) * (1 - v), (u - .5) * (d + 2 * ov), h * v + .012 * (1 - (v * n) % 1) + .006 * abs(math.sin(u * 40))), 80, n * 6, rough=.7); modify(r, "SOLIDIFY", thickness=.02)
        paint(r, noisy(c, mix(rgb(c), (0.02, .01, .01), .45), 16, 1.4)); o.append(r)
    o.append(tube([(0, -d / 2 - ov, h + .012), (0, d / 2 + ov, h + .012)], .018, mix(rgb(c), (0, 0, 0), .3), seg=10, sub=2))
    return place(join(o), (x, y, z))


def window(x, z, y, w=.07, h=.10, lit=True, shutter=None):
    o = [box((w + .025, .02, h + .025), (x, y, z), "#fff8ea", bev=.005, seg=2), box((w, .022, h), (x, y - .004, z), "#ffcf6b" if lit else "#7fb6d6", bev=.002, seg=1, **(WIN if lit else GLOSS)), box((.008, .026, h), (x, y - .005, z), "#fff8ea", bev=.001, seg=1), box((w, .026, .008), (x, y - .005, z), "#fff8ea", bev=.001, seg=1), box((w + .04, .035, .012), (x, y - .008, z - h / 2 - .014), "#fff8ea", bev=.003, seg=1)]
    if shutter:
        for s in (-1, 1): o.append(box((w * .5, .014, h + .015), (x + s * (w * .78 + .008), y - .006, z), shutter, bev=.003, seg=1))
    return o


def house(wall="#ffd9a0", roof="#c8502e", sh="#3f8f6b", fl=2, w=.46, d=.40):
    H = .22 * fl
    b = box((w, d, H), (0, 0, H / 2), bev=.008, dens=.06, rough=.85); paint(b, noisy(wall, mix(rgb(wall), rgb("#c98a50"), .35), 5))
    gb = prism([(-w / 2, 0), (w / 2, 0), (0, .24)], d - .01, bev=.003); paint(gb, wall); place(gb, (0, 0, H))
    o = [b, gb, hroof(w, d, .26, H - .01, roof)]
    for f in range(fl):
        z = .125 + .22 * f
        for x in (-.135, .135) if f == 0 else (-.135, 0, .135):
            o += window(x, z, -d / 2, lit=(f + int(x * 10)) % 3 != 1, shutter=sh)
            if f: o += [box((.10, .045, .025), (x, -d / 2 - .035, z - .078), "#8a5a36", bev=.005, seg=1)] + [ell(.018, (x - .035 + .018 * k, -d / 2 - .045, z - .058), ["#ff4d6d", "#ff8fab", "#ffffff"][k % 3], n=10) for k in range(5)]
        for y in (-.09, .09):
            g = window(0, 0, 0, lit=y > 0); j = join(g); place(j, rot=(0, 0, 90)); o.append(place(j, (w / 2, y, z)))
    o += window(0, H + .08, -d / 2, .055, .06)
    o += [box((.10, .03, .16), (0, -d / 2, .08), "#7a4022", bev=.01), ell(.009, (.03, -d / 2 - .02, .08), "#ffd36b", n=10, **GLD), box((.15, .06, .02), (0, -d / 2 - .02, .01), "#c9c2b4", bev=.004)]
    o += [box((.07, .07, .20), (.12, .08, H + .22), "#b0573a", bev=.006), box((.09, .09, .025), (.12, .08, H + .32), "#7d3a26", bev=.005)]
    return join(o)


def townhouse():
    a = place(house("#ffcf8a", "#c4492a", "#2f8a72", 2), (-.20, .0, 0)); b = place(house("#8ed0c4", "#8a3f2a", "#e0603a", 3, .40, .38), (.24, .04, 0))
    g = lathe([(0, .0), (.56, .0), (.60, -.04), (.52, -.08), (0, -.09)], "#7cbf52", seg=60, sub=4); place(g, scale=(1, .72, 1))
    return place(place(join([a, b, g]), (0, 0, -.42)), rot=(10, 0, 22), scale=1.0)


def church(island=True):
    o = [box((.26, .46, .26), (.06, .05, .13), "#fffaf0", bev=.008, rough=.85), place(hroof(.26, .46, .17, 0, "#a5482f", .03), (.06, .05, .255)), prism([(-.13, 0), (.13, 0), (0, .165)], .45, "#fffaf0", bev=.002, loc=(.06, .05, .255))]
    t = [box((.17, .17, .56), (0, 0, .28), "#fffdf6", bev=.008, rough=.85), box((.195, .195, .02), (0, 0, .40), "#e9dcc0", bev=.004), box((.20, .20, .03), (0, 0, .565), "#e9dcc0", bev=.005)]
    r = lathe([(.150, 0), (.125, .035), (.115, .09), (.06, .17), (.035, .22), (.045, .255), (.03, .30), (.0, .42)], "#4a8f7d", seg=8, sub=6, rough=.4, metal=.35); place(r, rot=(0, 0, 22.5)); place(r, (0, 0, .58)); t.append(r)
    t += [tube([(0, 0, .98), (0, 0, 1.09)], .006, "#ffd36b", seg=8, **GLD), tube([(-.03, 0, 1.055), (.03, 0, 1.055)], .006, "#ffd36b", seg=8, **GLD), ell(.018, (0, 0, .985), "#ffd36b", n=14, **GLD)]
    for k in range(4):
        g = [prism([(-.032, -.06), (.032, -.06), (.032, .03), (0, .065), (-.032, .03)], .012, "#5b3a2a", bev=.002, loc=(0, -.087, .485))]
        cl = lathe([(0, .01), (.042, .01), (.046, 0)], "#fff6d8", seg=24, sharp=True); place(cl, rot=(90, 0, 0)); g += [place(cl, (0, -.085, .33)), box((.006, .004, .034), (0, -.097, .342), "#26323c", bev=0, seg=1), box((.024, .004, .006), (.01, -.097, .33), "#26323c", bev=0, seg=1)]
        t.append(place(join(g), rot=(0, 0, 90 * k)))
    o.append(place(join(t), (.06, -.22, 0)))
    for y in (-.02, .11, .23):
        for s in (-1, 1): p = prism([(-.022, -.05), (.022, -.05), (.022, .03), (0, .055), (-.022, .03)], .012, "#ffcf6b", bev=.002, **WIN); place(p, rot=(0, 0, 90)); o.append(place(p, (.06 + s * .132, y, .14)))
    o.append(prism([(-.035, 0), (.035, 0), (.035, .08), (0, .115), (-.035, .08)], .02, "#7a4022", bev=.004, loc=(.06, -.31, 0)))
    return join(o)


def tree(h=.3, c=("#3f8f3a", "#7dbb45"), seed=1):
    r = random.Random(seed); o = [tube([(0, 0, 0), (.0, 0, h * .5)], [.022 * h / .3, .015 * h / .3], "#6d4526", seg=8)]
    b = [ell(h * .26, (r.uniform(-.16, .16) * h, r.uniform(-.16, .16) * h, h * (.55 + r.uniform(0, .35))), n=20) for _ in range(8)]
    l = remesh(join(b), h * .035, 3); displace(l, h * .09, 14 * .3 / h, 3, seed); paint(l, lambda q: mix(np.tile(np.array(rgb(c[0])), (len(q), 1)), rgb(c[1]), smooth(h * .45, h * .95, q[:, 2] + .06 * h * fbm(q, 20))))
    return join([o[0], l])


def pine(h=.4, c=("#1f5a3c", "#4f9a55")):
    o = [tube([(0, 0, 0), (0, 0, h * .3)], .03 * h, "#5f3b20", seg=8, sub=2)]
    for i in range(5):
        t = i / 5; r = h * .25 * (1 - t * .8); z = h * (.16 + .66 * t)
        k = grid(lambda u, v: (r * v * (1 + .16 * math.sin(u * TAU * 9 + i)) * math.cos(u * TAU), r * v * (1 + .16 * math.sin(u * TAU * 9 + i)) * math.sin(u * TAU), z + h * .24 * (1 - v ** .8) - .02 * h * math.sin(u * TAU * 9 + i) * v), 54, 6, rough=.8); modify(k, "SOLIDIFY", thickness=.012 * h); paint(k, vgrad(c[0], c[1], z, z + h * .2)); o.append(k)
    return join(o)


def bled():
    is_ = lathe([(0, .02), (.30, .02), (.44, -.02), (.50, -.10), (.0, -.12)], seg=80, sub=6); displace(is_, .05, 5); paint(is_, lambda q: mix(np.tile(np.array(rgb("#c9b48a")), (len(q), 1)), rgb("#76b84a"), smooth(-.07, -.03, q[:, 2])))
    wa = lathe([(0, -.09), (.58, -.09), (.62, -.11), (.55, -.20), (0, -.24)], "#2fa3c7", seg=90, sub=6, rough=.05, coat=1); displace(wa, .012, 9)
    o = [is_, wa, place(church(), (0, .02, .01), (0, 0, 24), .72)]
    for i, (x, y, h) in enumerate(((-.30, .05, .34), (-.22, .22, .38), (.30, .10, .33), (.34, -.08, .26), (-.36, -.10, .26), (.18, .27, .36), (-.02, .32, .34))): o.append(place(tree(h, seed=i + 1), (x, y, -.02)))
    st = [box((.09, .022, .012), (-.09 - i * .012, -.27 - i * .022, .012 - i * .012), "#e6dcc6", bev=.002, seg=1) for i in range(9)]
    bt = grid(lambda u, v: ((u - .5) * .22, (v - .5) * .07 * math.sin(math.pi * (.08 + .84 * u)) ** .6 * 1.6, -.075 + .05 * (2 * v - 1) ** 2 + .05 * (2 * u - 1) ** 4), 24, 12, color="#8a4f26"); modify(bt, "SOLIDIFY", thickness=.010); place(bt, (.24, -.45, 0), (0, 0, 20))
    cn = grid(lambda u, v: ((u - .5) * .13, (v - .5) * .09, .06 + .025 * math.sin(math.pi * v)), 8, 8, color="#fff2d6"); modify(cn, "SOLIDIFY", thickness=.006); place(cn, (.24, -.45, 0), (0, 0, 20))
    ps = [tube([(x, y, -.05), (x, y, .062)], .004, "#fff2d6", seg=6, sub=1) for x, y in ((-.055, -.035), (.055, -.035), (-.055, .035), (.055, .035))]; ps = place(join(ps), (.24, -.45, 0), (0, 0, 20))
    return place(place(join([*o, *st, bt, cn, ps]), (0, 0, -.26)), rot=(16, 0, 0), scale=.98)


def castle():
    S1, S2 = "#d9cdb6", "#a89a82"; o = []
    rk = lathe([(0, .0), (.34, .0), (.42, -.06), (.44, -.22), (.52, -.36), (0, -.38)], seg=70, sub=8, rough=.9); displace(rk, .13, 5, 3); paint(rk, lambda q: mix(noisy("#9a9088", "#766b62", 6)(q), rgb("#79b84c"), smooth(-.06, -.01, q[:, 2])))
    def stone(q): return mix(noisy(S1, S2, 5)(q), rgb("#8d8069"), .5 * ((np.abs((q[:, 2] * 22) % 1 - .5) > .43)))
    def tower(x, y, r, h, rh, c):
        t = lathe([(r, 0), (r * .96, h * .5), (r * .96, h - .05), (r * 1.18, h - .02), (r * 1.18, h + .03)], seg=48, sharp=True, rough=.9); modify(t, "SUBSURF", subdivision_type="SIMPLE", levels=3, render_levels=3); paint(t, stone)
        g = [t] + [box((r * .30, r * .22, .035), (r * 1.09 * math.cos(a), r * 1.09 * math.sin(a), h + .042), S1, rot=(0, 0, math.degrees(a) + 90), bev=.004, seg=1) for a in np.linspace(0, TAU, 11)[:-1]]
        k = lathe([(r * 1.12, 0), (r * .62, rh * .42), (0, rh)], seg=40, sub=8, rough=.6); paint(k, noisy(c, mix(rgb(c), (0, 0, 0), .4), 18)); g.append(place(k, (0, 0, h + .02)))
        g += [tube([(0, 0, h + rh), (0, 0, h + rh + .10)], .004, "#5b3a1e", seg=6, sub=1), prism([(0, 0), (.09, -.025), (0, -.05)], .006, "#ffcf3f", bev=.001, loc=(0, 0, h + rh + .10))]
        for a in (-1.2, -1.9, -.6): g.append(box((.022, .02, .055), (r * .97 * math.cos(a), r * .97 * math.sin(a), h * .62), "#ffcf6b", rot=(0, 0, math.degrees(a) + 90), bev=.006, seg=2, **WIN))
        return place(join(g), (x, y, 0))
    o += [rk, tower(-.27, -.10, .095, .34, .22, "#b8412c"), tower(.27, -.10, .095, .30, .20, "#b8412c"), tower(.05, .14, .12, .52, .28, "#2f6f8f"), tower(-.22, .18, .08, .40, .20, "#b8412c")]
    wl = box((.50, .06, .22), (0, -.13, .11), bev=.004, dens=.03); paint(wl, stone); o.append(wl)
    o += [box((.045, .07, .035), (x, -.13, .235), S1, bev=.004, seg=1) for x in np.linspace(-.20, .20, 7)]
    kp = box((.30, .22, .34), (-.03, .06, .17), bev=.005, dens=.03); paint(kp, stone); o += [kp, place(hroof(.30, .22, .14, 0, "#b8412c", .02), (-.03, .06, .34))]
    o += [prism([(-.065, 0), (.065, 0), (.065, .09), (.045, .135), (0, .155), (-.045, .135), (-.065, .09)], .03, "#5b3518", bev=.006, loc=(0, -.158, 0))] + [box((.13, .012, .01), (0, -.178, z), "#39404a", bev=.002, seg=1, **STEEL) for z in (.04, .085)]
    o += [place(pine(h), (x, y, -.02)) for x, y, h in ((-.38, -.16, .20), (.38, .02, .24), (.15, -.26, .15), (-.13, -.27, .13))]
    return place(place(join(o), (0, 0, -.18)), rot=(12, 0, 0), scale=.98)


def lamp():
    I = "#2d3a3a"; m = dict(rough=.4, metal=.6)
    o = [lathe([(0, -.62), (.13, -.62), (.13, -.57), (.09, -.54), (.07, -.42), (.045, -.36), (.03, -.32), (.024, 0), (.024, .30), (.04, .31), (.024, .33)], I, seg=40, sub=5, **m), tube([(-.20, 0, .40), (-.12, 0, .33), (0, 0, .30), (.12, 0, .33), (.20, 0, .40)], .014, I, seg=12, **m)]
    for x, z, s in ((-.20, .42, .8), (.20, .42, .8), (0, .40, 1.05)):
        g = [lathe([(0, 0), (.035, 0), (.05, .02)], I, seg=6, sharp=True, **m), lathe([(.045, .02), (.075, .19)], "#ffdc8a", seg=6, sharp=True, rough=.1, emit=2.2), lathe([(.095, .185), (.09, .20), (.045, .25), (.02, .265), (.02, .285), (0, .30)], I, seg=6, sharp=True, **m), ell(.016, (0, 0, .305), "#ffd36b", n=14, **GLD)]
        g += [tube([(.047 * math.cos(a), .047 * math.sin(a), .02), (.077 * math.cos(a), .077 * math.sin(a), .19)], .006, I, seg=6, sub=1, **m) for a in np.linspace(0, TAU, 7)[:-1]]
        o.append(place(join(g), (x, 0, z), scale=s))
    bk = lathe([(0, 0), (.06, .0), (.085, .05), (.08, .06), (0, .05)], "#8a5a36", seg=24, sub=3); o.append(place(bk, (0, -.11, .0)))
    r = random.Random(3); o += [ell(.026, (r.gauss(0, .045), -.11 + r.gauss(0, .035), .075 + r.uniform(-.01, .04)), r.choice(["#ff4d6d", "#ff8fab", "#ffffff", "#c77dff", "#5fae45"]), n=12) for _ in range(34)]
    return place(join(o), (0, 0, -.05), scale=.86)


def dragon():
    """Zmaj on a bridge pedestal."""
    G1, G2, B = "#3faa6a", "#1f7a4d", "#f4d27a"
    b = remesh(join([ell((.17, .20, .23), (0, .04, -.05)), ell((.13, .14, .15), (0, -.06, .10)), tube([(0, -.05, .12), (0, -.10, .26), (0, -.09, .38)], [.10, .075, .075], seg=24), ell((.105, .115, .10), (0, -.12, .43)), ell((.075, .11, .06), (0, -.24, .40)),
                      tube([(0, .16, -.17), (.10, .30, -.22), (.28, .26, -.24), (.36, .10, -.22), (.32, -.05, -.18)], [.11, .08, .06, .042, .018], seg=20)] + [ell((.075, .13, .12), (s * .13, -.02, -.18)) for s in (-1, 1)] + [ell((.05, .10, .035), (s * .14, -.15, -.265)) for s in (-1, 1)] + [tube([(s * .12, -.10, .10), (s * .17, -.20, .02), (s * .12, -.27, .0)], [.045, .036, .030], seg=16) for s in (-1, 1)]), .0095, 6)
    b.data.materials[0] = material(rough=.3, coat=.4)
    def c(q):
        k = noisy(G1, G2, 9, 1.2)(q); f = smooth(.085, .065, np.abs(q[:, 0])) * smooth(-.06, -.10, q[:, 1]) * (q[:, 2] < .33) * (q[:, 2] > -.24)
        return mix(k, mix(np.tile(np.array(rgb(B)), (len(q), 1)), rgb("#d9a23f"), .8 * smooth(.2, .8, np.sin(q[:, 2] * 110))), f)
    paint(b, c); o = [b, *eyes(.062, -.195, .475, .034, "#c0392b")]
    for s in (-1, 1):
        o += [tube([(s * .05, -.08, .50), (s * .08, -.02, .59), (s * .07, .05, .64)], [.024, .018, .004], B, seg=12), ell((.012, .01, .009), (s * .028, -.342, .425), "#14402a", n=10)]
        P = [(0, 0), (.10, .26), (.30, .36), (.44, .24), (.36, .16), (.38, .04), (.26, .04), (.24, -.07), (.13, -.03), (.06, -.10)]
        w = prism(P, .016, bev=.005, rough=.4); modify(w, "TRIANGULATE"); modify(w, "SUBSURF", subdivision_type="SIMPLE", levels=2, render_levels=2); paint(w, vgrad("#ffb03a", "#e0662a", -.05, .35))
        w = join([w] + [tube([(0, 0, 0), (x * .55, -.004, z * .62), (x, 0, z)], [.018, .012, .005], G2, seg=10) for x, z in ((.30, .36), (.44, .24), (.38, .04), (.24, -.07))])
        if s < 0: place(w, scale=(-1, 1, 1))
        o.append(place(place(w, rot=(0, 0, s * 22)), (s * .08, .10, .10)))
    for i, (y, z) in enumerate(((-.01, .50), (-.015, .40), (.005, .30), (.06, .20), (.18, .10), (.235, -.02), (.23, -.13))): sp = lathe([(.035, 0), (.02, .035), (0, .08)], "#ffb03a", seg=12, sub=3); place(sp, scale=(.5, 1, 1)); o.append(place(sp, (0, y, z), (-30 - i * 12, 0, 0)))
    o.append(prism([(0, .06), (.05, -.03), (0, -.01), (-.05, -.03)], .02, "#ffb03a", bev=.005, loc=(.31, -.09, -.16)))
    pd = [box((.62, .56, .07), (0, .02, -.33), "#e6dcc6", bev=.012), box((.52, .46, .16), (0, .02, -.44), "#d3c7ac", bev=.01), box((.66, .60, .06), (0, .02, -.54), "#e6dcc6", bev=.012)]
    return place(place(join(o + pd), (0, 0, .02)), rot=(0, 0, 18), scale=.98)


def bridge():
    o = []; S1, S2 = "#e0d2b4", "#b09c78"
    def st(q): return mix(noisy(S1, S2, 5)(q), rgb("#8d7a58"), .5 * (np.abs((q[:, 2] * 18) % 1 - .5) > .44))
    top = [(x, .10 - .22 * (x / .56) ** 2) for x in np.linspace(-.56, .56, 25)]
    ho = [[(cx + r * math.cos(a), -.34 + rz * math.sin(a)) for a in np.linspace(0, math.pi, 20)] for cx, r, rz in ((0, .165, .30), (-.34, .11, .19), (.34, .11, .19))]
    out_ = top[::-1] + [(-.56, -.34)]
    bot = []
    for h in (ho[1], ho[0], ho[2]): bot += h[::-1]
    b = prism(out_ + bot + [(.56, -.34)], .30, bev=.006, rough=.9); modify(b, "TRIANGULATE"); modify(b, "SUBSURF", subdivision_type="SIMPLE", levels=2, render_levels=2); paint(b, st); o.append(b)
    for y in (-.135, .135):
        o.append(tube([(x, y, z + .105) for x, z in top[::3]], .018, "#f4ead2", seg=10)); o += [lathe([(.014, 0), (.02, .03), (.010, .06), (.014, .10)], "#f4ead2", seg=10, sub=3) for _ in range(23)]
        for k, x in enumerate(np.linspace(-.53, .53, 23)): place(o[-23 + k], (x, y, .10 - .22 * (x / .56) ** 2))
        for x in (-.38, 0, .38):
            z = .10 - .22 * (x / .56) ** 2; o += [tube([(x, y, z + .10), (x, y, z + .30)], .008, "#2d3a3a", seg=8, sub=2), ell(.030, (x, y, z + .325), "#ffe7a6", n=20, rough=.1, emit=2.2)]
    for h, (cx, r, rz) in zip(ho, ((0, .165, .30), (-.34, .11, .19), (.34, .11, .19))):
        for k in range(11):
            a = math.pi * (k + .5) / 11; o.append(box((.045, .31, .032), (cx + (r + .016) * math.cos(a), 0, -.34 + (rz + .016) * math.sin(a)), mix(rgb("#f4ead2"), rgb(S2), k % 2 * .5), rot=(0, -math.degrees(a), 0), bev=.005, seg=1))
    w = box((1.24, .62, .05), (0, 0, -.355), "#2fa3c7", bev=.024, dens=.03, rough=.05, coat=1); displace(w, .02, 9); o.append(w)
    return place(place(join(o), (0, 0, .10)), rot=(14, 0, 24), scale=.95)


def tram():
    """Little funicular / town bus."""
    R = "#2f9e6e"; o = [box((1.0, .38, .42), (0, 0, .02), R, bev=.07, seg=6, **GLOSS), box((1.01, .385, .05), (0, 0, -.06), "#fff6e0", bev=.02, **GLOSS), box((.92, .34, .06), (0, 0, .245), "#fff6e0", bev=.028, **GLOSS), box((.98, .36, .06), (0, 0, -.20), "#2c3038", bev=.02)]
    for y in (-1, 1):
        o += [box((.155, .02, .17), (x, y * .186, .095), "#ffe2a0", bev=.02, seg=3, rough=.08, emit=.7, coat=1) for x in (-.36, -.18, .18, .36)] + [box((.13, .02, .30), (0, y * .188, .03), "#dff3ff", bev=.012, **GLOSS), box((.008, .024, .30), (0, y * .190, .03), "#2c3038", bev=.001, seg=1)]
        for x in (-.30, .30):
            w = lathe([(0, .03), (.05, .03), (.06, .04), (.10, .04), (.115, .02), (.115, -.03), (0, -.03)], seg=40, sub=3, rough=.5); paint(w, lambda q: mix(np.tile(np.array(rgb("#23262d")), (len(q), 1)), rgb("#dfe4e9"), np.hypot(q[:, 0], q[:, 1]) < .062)); place(w, rot=(90, 0, 0)); o.append(place(w, (x, y * .17 + 0, -.22), (0, 0, 0 if y < 0 else 180)))
    for s in (-1, 1): o += [box((.02, .28, .18), (s * .500, 0, .09), "#bfe6ff", bev=.02, seg=3, **GLOSS)] + [lathe([(0, .02), (.035, .015), (.042, 0)], "#fff3b0", seg=20, sub=3, emit=1.6) for _ in (0, 1)]; place(o[-1], rot=(0, s * 90, 0)); place(o[-1], (s * .5, .12, -.12)); place(o[-2], rot=(0, s * 90, 0)); place(o[-2], (s * .5, -.12, -.12))
    o += [box((.30, .03, .07), (0, -.10, .305), "#2c3038", bev=.01), box((.26, .034, .045), (0, -.10, .305), "#ffb52e", bev=.004, emit=1)]
    return place(join(o), rot=(8, 0, 28), scale=.96)


# ================================================================= IZZIV (daily challenge)
def skull():
    b = remesh(join([ell((.36, .40, .34), (0, .04, .14)), ell((.25, .22, .20), (0, -.16, -.06)), ell((.09, .10, .07), (-.24, -.18, -.02)), ell((.09, .10, .07), (.24, -.18, -.02)), box((.30, .20, .16), (0, -.20, -.22), bev=.05)]), .013, 5)
    def cut(q):
        for s in (-1, 1):
            d = np.linalg.norm((q - (s * .145, -.36, .06)) / (.115, .17, .125), axis=1); q[:, 1] += np.clip(1 - d, 0, 1) ** .5 * .16
        d = np.linalg.norm((q - (0, -.39, -.085)) / (.05, .12, .07), axis=1); q[:, 1] += np.clip(1 - d, 0, 1) ** .6 * .09
        return q
    deform(b, cut); displace(b, .012, 7, 3, 2)
    def c(q):
        k = noisy("#efe3c6", "#b9a27c", 5)(q); d = np.zeros(len(q))
        for x, z, a, e in ((-.145, .06, .10, .11), (.145, .06, .10, .11), (0, -.085, .042, .06)): d = np.maximum(d, smooth(1.12, .82, np.hypot((q[:, 0] - x) / a, (q[:, 2] - z) / e)) * (q[:, 1] < -.05))
        return mix(k, rgb("#1a0a0c"), d)
    paint(b, c); o = [b]
    for s in (-1, 1): o.append(ell((.036, .03, .036), (s * .145, -.265, .055), "#ff5a1f", n=20, emit=5))
    o += [box((.042, .045, .075), (x, -.315 + abs(x) * .35, z), "#f7efd8", bev=.012, seg=3, rough=.3) for x in np.linspace(-.125, .125, 6) for z in (-.215, -.302)]
    o.append(box((.29, .16, .07), (0, -.215, -.355), "#d8c7a2", bev=.03))
    o.append(tube([(.10, -.285, .40), (.13, -.31, .33), (.09, -.345, .28), (.14, -.355, .22)], .006, "#3a2418", seg=6))
    return place(place(join(o), (0, 0, .0)), rot=(0, 0, 14), scale=1.15)


def pumpkin():
    g = ell((.46, .43, .36), n=150, rough=.35, coat=.4)
    deform(g, lambda q: q * (1 - .10 * np.abs(np.cos(np.arctan2(q[:, 1], q[:, 0]) * 5)) ** 6)[:, None] - np.outer(.10 * np.exp(-(q[:, 0] ** 2 + q[:, 1] ** 2) / .012) * np.sign(q[:, 2]), (0, 0, 1)))
    paint(g, lambda q: mix(noisy("#e8701a", "#b8430f", 4)(q), rgb("#5a1f0a"), .6 * np.abs(np.cos(np.arctan2(q[:, 1], q[:, 0]) * 5)) ** 9)); o = [g]
    def face(poly):
        f = prism(poly, .02, bev=.002, emit=4); modify(f, "TRIANGULATE"); modify(f, "SUBSURF", subdivision_type="SIMPLE", levels=4, render_levels=4)
        deform(f, lambda q: np.column_stack([q[:, 0], q[:, 1] - .428 * np.sqrt(np.clip(1 - (q[:, 0] / .47) ** 2 - (q[:, 2] / .39) ** 2, .02, 1)), q[:, 2]])); paint(f, vgrad("#ffd23f", "#ff7a14", -.2, .2)); return f
    for s in (-1, 1): o.append(face([(s * .07, .03), (s * .25, .06), (s * .22, .19)][::s]))
    o.append(face([(-.035, -.03), (.035, -.03), (0, .035)]))
    o.append(face([(-.28, -.04), (-.20, -.085), (-.17, -.05), (-.11, -.11), (-.05, -.075), (0, -.125), (.05, -.075), (.11, -.11), (.17, -.05), (.20, -.085), (.28, -.04), (.20, -.17), (.13, -.145), (.08, -.20), (0, -.165), (-.08, -.20), (-.13, -.145), (-.20, -.17)][::-1]))
    o += [tube([(0, 0, .24), (.01, 0, .36), (.06, -.02, .44), (.13, -.03, .46)], [.075, .05, .04, .045], "#5d6b2a", seg=20, twist=lambda t, a: 1 + .16 * math.cos(a * 5 + t * 4)), tube([(.02, -.02, .33), (-.12, -.16, .37), (-.20, -.20, .30), (-.26, -.15, .34)], .010, "#6f8a35", seg=8)]
    return place(join(o), rot=(6, 0, 10), scale=1.0)


def bat():
    b = remesh(join([ell((.13, .12, .15)), ell((.105, .10, .10), (0, -.03, .16))]), .009, 4); paint(b, vgrad("#5a3f70", "#2f2042", -.16, .24)); displace(b, .012, 26, 2); o = [b, *eyes(.045, -.115, .185, .032, "#ff3b1f")]
    for s in (-1, 1):
        o += [place(lathe([(.05, 0), (.035, .07), (0, .13)], "#3a2750", seg=20, sub=5), (s * .07, -.02, .22), (0, s * 14, 0)), lathe([(.010, 0), (0, -.035)], W, seg=10, sub=2, rough=.2)]; place(o[-1], (s * .022, -.125, .125))
        P = [(0, .10), (.16, .26), (.36, .30), (.52, .17), (.47, .10), (.42, -.02), (.34, .02), (.27, -.09), (.19, -.02), (.11, -.11), (0, -.08)]
        w = prism(P, .014, bev=.004, rough=.5); modify(w, "TRIANGULATE"); modify(w, "SUBSURF", subdivision_type="SIMPLE", levels=3, render_levels=3); paint(w, vgrad("#8a2f55", "#4a2560", -.1, .3))
        w = join([w] + [tube([(.0, 0, .10), (x * .5, -.006, .10 + (z - .10) * .62), (x, 0, z)], [.018, .013, .005], "#2f2042", seg=10) for x, z in ((.36, .30), (.52, .17), (.42, -.02), (.27, -.09))])
        if s < 0: place(w, scale=(-1, 1, 1))
        o.append(place(place(w, rot=(0, 0, s * -18)), (s * .08, .02, .0)))
    o.append(ell((.018, .012, .012), (0, -.128, .160), "#1a0f22", n=12))
    return place(join(o), (0, 0, -.06), scale=1.0)


def candle():
    o = [lathe([(0, -.42), (.30, -.42), (.34, -.38), (.30, -.36), (.12, -.35), (0, -.35)], "#8a6a35", seg=60, sub=5, **GLD), ring(.07, .016, "#8a6a35", **GLD)]; place(o[-1], rot=(90, 0, 0)); place(o[-1], (.38, 0, -.37))
    for x, y, r, h in ((0, 0, .115, .50), (-.14, -.07, .075, .28), (.13, -.09, .065, .20)):
        c = lathe([(0, 0), (r, 0), (r * .98, h * .5), (r, h), (r * .8, h + .012), (r * .55, h - .025), (0, h - .03)], "#e9dcc0", seg=50, sub=8, rough=.45, coat=.2); displace(c, .010, 9, 2, x * 9); g = [c]
        for k in range(7): a = TAU * k / 7 + x * 9; L = h * R_(k, x); g.append(tube([(r * .92 * math.cos(a), r * .92 * math.sin(a), h + .004), (r * 1.03 * math.cos(a), r * 1.03 * math.sin(a), h - .02), (r * 1.02 * math.cos(a), r * 1.02 * math.sin(a), h - L)], [.010, .014, .020], "#f3e8cf", seg=10))
        g += [tube([(0, 0, h - .03), (.004, 0, h + .05)], .006, "#2a1a12", seg=6), lathe([(0, 0), (.032, .035), (.026, .08), (.008, .14), (0, .165)], "#ffb02e", seg=24, sub=6, emit=5), lathe([(0, .01), (.016, .035), (0, .075)], "#fff3c0", seg=16, sub=4, emit=5)]
        for q in g[-2:]: place(q, (.004, 0, h + .03))
        place(g[-1], (0, -.022, 0)); o.append(place(join(g), (x, y, -.36)))
    return place(join(o), (0, 0, .02), scale=1.02)


def R_(k, x):
    return .25 + .5 * abs(math.sin(k * 2.7 + x * 31))


def hourglass():
    D_ = "#4a2230"; o = []
    for z in (-.44, .44): o += [lathe([(0, z - .045), (.27, z - .045), (.30, z), (.27, z + .045), (0, z + .045)], D_, seg=60, sub=5, rough=.35, coat=.5), ring(.285, .014, "#d8a531", z=z, **GLD)]
    for a in (45, 135, 225, 315):
        x, y = .225 * math.cos(math.radians(a)), .225 * math.sin(math.radians(a)); o.append(place(lathe([(.016, -.40), (.030, -.30), (.016, -.20), (.026, 0), (.016, .20), (.030, .30), (.016, .40)], "#d8a531", seg=20, sub=5, **GLD), (x, y, 0)))
    o.append(lathe([(.0, -.385), (.16, -.37), (.185, -.27), (.13, -.12), (.028, -.02), (.028, .02), (.13, .12), (.185, .27), (.16, .37), (0, .385)], "#cfe6ff", seg=60, sub=8, rough=.05, coat=1, alpha=.28))
    s = lathe([(0, -.375), (.155, -.365), (.165, -.30), (.09, -.22), (0, -.16)], "#ff4a1f", seg=50, sub=6, rough=.7, emit=1.1); t = lathe([(0, .02), (.02, .035), (.105, .125), (.145, .20), (.10, .19), (0, .165)], "#ff4a1f", seg=50, sub=6, rough=.7, emit=1.1); o += [s, t, tube([(0, 0, .03), (0, 0, -.18)], .006, "#ff6a2f", seg=8, emit=1.6)]
    return place(join(o), rot=(0, 14, 0), scale=1.0)


def goblet():
    o = [lathe([(0, -.46), (.22, -.46), (.24, -.42), (.12, -.38), (.05, -.30), (.075, -.24), (.045, -.18), (.07, -.10), (.20, -.02), (.29, .14), (.30, .30), (.325, .36), (.295, .36), (.27, .30), (.25, .14), (0, .05)], "#e0a52c", seg=80, sub=8, **GLD), lathe([(0, .27), (.265, .27)], "#c01525", seg=50, sharp=True, rough=.05, coat=1, emit=.35)]
    for s in (-1, 1): o.append(tube([(s * .27, 0, .24), (s * .43, 0, .27), (s * .44, 0, .10), (s * .33, 0, .02), (s * .20, 0, .0)], [.022, .030, .028, .024, .018], "#e0a52c", seg=16, **GLD))
    for a in np.linspace(0, TAU, 9)[:-1]: o.append(ell((.030, .030, .036), (.292 * math.cos(a), .292 * math.sin(a), .22), "#d3203a", n=16, rough=.08, coat=1, emit=.3))
    o.append(prism(star_pts(5, .10, .045), .03, "#fff0b8", bev=.008, loc=(0, -.262, .08), rot=(-22, 0, 0), **GLD))
    return place(join(o), (0, 0, .05), rot=(10, 0, 10))


CATS = {
    "izziv": dict(skull=skull, pumpkin=pumpkin, bat=bat, candle=candle, hourglass=hourglass, goblet=goblet),
    "hrana": dict(burger=burger, pizza=pizza, apple=apple, icecream=icecream, cheese=cheese, carrot=carrot, donut=donut, melon=melon),
    "zival": dict(bee=bee, owl=owl, frog=frog, snail=snail, fish=fish, penguin=penguin, bear=bear, ladybird=ladybird),
    "predmet": dict(umbrella=umbrella, bulb=bulb, key=key, clock=clock, book=book, ball=ball, pencil=pencil, cup=cup),
    "drzava": dict(globe=globe, eiffel=eiffel, pyramid=pyramid, torii=torii, windmill=windmill, bigben=bigben, maple=maple, balloon=balloon),
    "poklic": dict(chefhat=chefhat, hardhat=hardhat, stetho=stetho, firehat=firehat, palette=palette, camera=camera, hammer=hammer, scissors=scissors),
    "mesto": dict(townhouse=townhouse, bled=bled, castle=castle, lamp=lamp, dragon=dragon, bridge=bridge, tram=tram),
}


def build(cat, name):
    random.seed(name); np.random.seed(7)
    o = CATS[cat][name]()
    o.name = o.data.name = name
    return o


if __name__ == "__main__":
    import traceback
    outd = os.path.abspath(sys.argv[1])
    sheet = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else None
    only = sys.argv[3].split(",") if len(sys.argv) > 3 else None
    os.makedirs(outd, exist_ok=True)
    keep = []
    reset()
    for r, (cat, its) in enumerate(CATS.items()):
        obs = []
        for c, n in enumerate(its):
            if only and n not in only and cat not in only:
                continue
            try:
                o = build(cat, n)
            except Exception:
                traceback.print_exc(); print("FAIL", n); continue
            if not only:
                for x in bpy.data.objects: x.hide_render = x != o
                bake_ao([o], .75, .35, 32)
            bb = coords(o); sz = bb.max(0) - bb.min(0)
            print("ITEM", cat, n, tris([o]), np.round(sz, 2), flush=True)
            obs.append(o)
        if obs and not only:
            export(obs, f"{outd}/items-{cat}.glb")
        for c, o in enumerate(obs):
            o.location = ((c if not only else len(keep) % 5) * 1.35, 0, -(r if not only else len(keep) // 5) * 1.4); keep.append(o)
    if sheet:
        for x in bpy.data.objects: x.hide_render = False
        nx, nz = (8, 6) if not only else (min(5, len(keep)), (len(keep) - 1) // 5 + 1)
        w, h = nx * 1.35, nz * 1.4
        cx, cz = (nx - 1) * 1.35 / 2, -(nz - 1) * 1.4 / 2
        preview(sheet, cam=(cx, -60, cz + 6), look=(cx, 0, cz), fov=2 * math.degrees(math.atan(max(w, h) / 2 / 60)), res=(int(w * 180), int(h * 180)), samples=24)
