"""World "predmet": a writing desk in a study.  Behind the desk lies the room with its books, and through
the wide window one looks over the roofs of a small town to the hills in the afternoon sun.  A second
window, outside the picture on the right, lays its light with the shadows of its bars on the desk."""
from scenery import *

GREEN, GREEN2, WOOD, WOOD2, BRASS, PAPER = "#2f6b5c", "#245347", "#a9683a", "#6f3f24", "#d9a441", "#fbf0d8"
BACK, LEFT, EDGE = 30.0, -9.4, 12.2                        # back wall, left wall, far edge of the desk
WX, WZ = (X(-1.62, BACK), X(3.62, BACK)), (Z(1.72, BACK), Z(4.92, BACK))
PAL = ["#7f2f38", "#24506b", "#c98f35", "#2d6b52", "#8c5a35", "#d9c79c", "#3c6f7c", "#a9502f", "#5a4468", "#466b3a"]
brass = dict(color=BRASS, rough=.28, metal=.85)


def grain(q, i, a="#c08048", b="#80492a", c="#dda566"):
    n = fbm(q * (.10, 1.3, 1), 1.0, 4, i); k = mix(mix(np.tile(np.array(rgb(a)), (len(q), 1)), rgb(b), .75 * smooth(.35, .9, np.abs(np.sin(n * 9)))), rgb(c), .4 * smooth(.2, .0, np.abs(np.sin(n * 9)))) * (.86 + .22 * ((i * 37) % 10) / 10)
    return mix(k, rgb("#5f3520"), .40 * smooth(.25, .6, fbm(q, .35, 3, 20 + i)))      # old stains and wear


def desk():
    for i, y in enumerate(np.arange(-15.2, EDGE - .1, 2.28)):
        w = min(2.28, EDGE - y) - .04; g = grid(lambda u, v: (-26 + 60 * u, y + w * v, -.05 - .012 * (math.exp(-(v * 60)) + math.exp(-((1 - v) * 60))) * 6), 500, 44, rough=.40, coat=.22); paint(g, lambda q, i=i: grain(q, i))
    for z, r, y in ((-.16, .16, EDGE), (-.42, .10, EDGE - .05)): tube([(-26, y, z), (34, y, z)], r, WOOD2, seg=16, sub=1, rough=.4)
    # writing mat of green leather with a stitched rim and brass corners; the stage stands on it
    x0, x1, y0, y1 = -3.35, 4.75, -5.9, 2.05
    m = box((x1 - x0, y1 - y0, .06), ((x0 + x1) / 2, (y0 + y1) / 2, -.03), bev=.025, seg=3, dens=.09, rough=.62); paint(m, lambda q: mix(mix(np.tile(np.array(rgb("#568a74")), (len(q), 1)), rgb("#437460"), np.clip(.5 + fbm(q, .7, 3, 4), 0, 1)), rgb("#6d9a80"), .35 * smooth(.2, .6, fbm(q, .33, 2, 9))))
    f = lambda d: [(x0 + d, y0 + d, .002), (x1 - d, y0 + d, .002), (x1 - d, y1 - d, .002), (x0 + d, y1 - d, .002)]; q = f(.30)
    for a, b in zip(f(.24), f(.24)[1:] + f(.24)[:1]): tube([a, b], .012, "#2c5145", seg=6, sub=1, rough=.6)
    st = lib_(ell((.055, .011, .008), color="#e2c98c", n=8, rough=.7))
    for a, b in zip(q, q[1:] + q[:1]):
        n = int(math.dist(a, b) / .17)
        for i in range(n): t = (i + .5) / n; inst(st, (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, .004), math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
    c = lib_(place(prism([(0, 0), (.62, 0), (.50, .10), (.30, .16), (.16, .30), (.10, .50), (0, .62)], .02, bev=.006, **brass), rot=(-90, 0, 0), scale=(1, -1, 1)))
    for x, y, r in ((x0 - .01, y0 - .01, 0), (x1 + .01, y0 - .01, 90), (x1 + .01, y1 + .01, 180), (x0 - .01, y1 + .01, 270)): inst(c, (x, y, .004), r)


def books(n=10):
    """n closed books lying down: covers, a round spine with bands, cream pages; 3 x 2.1"""
    out = []
    for k in range(n):
        w, d, t = 3.0, 2.1, (.50, .40, .60, .46, .54)[k % 5]; c = PAL[k % len(PAL)]; o = [box((w, d, .06), (0, 0, z), c, bev=.024, seg=3, rough=.55) for z in (.03, t - .03)]
        sp = grid(lambda u, v: (-w / 2 + .03 - .10 * math.sin(math.pi * v) , (u - .5) * d, .02 + (t - .04) * v), 10, 12, color=c, rough=.55); modify(sp, "SOLIDIFY", thickness=.04); o.append(sp)
        pg = grid(lambda u, v: (w / 2 - .07 - .05 * math.sin(math.pi * v), (u - .5) * (d - .16), .06 + (t - .12) * v), 2, 40, rough=.9); o.append(pg); o += [grid(lambda u, v, s=s: (-w / 2 + .04 + (w - .12) * u, s * (d / 2 - .08), .06 + (t - .12) * v), 2, 40, rough=.9) for s in (-1, 1)]
        for q in o[3:]: paint(q, lambda q: mix(np.tile(np.array(rgb("#f7e9c8")), (len(q), 1)), rgb("#cdb384"), .75 * (np.sin(q[:, 2] * 150) > .1)))
        for y in (-.72, -.55, .55, .72): o.append(tube([(-w / 2 + .035 - .115 * math.sin(math.pi * v), y, .02 + (t - .04) * v) for v in np.linspace(.02, .98, 7)], .016, "#e2b95e" if k % 3 else "#f0dcae", seg=8, sub=2, rough=.35, metal=.5))
        if k % 3 == 0: o.append(grid(lambda u, v: (w / 2 - .12 + .34 * v, .4 + (u - .5) * .13, t / 2 - .16 * v * v), 2, 8, color="#c23b3b", rough=.6))
        j = join(o); j["t"] = t; out.append(lib_(j))
    return out


def stack(B, x, y, n, s, seed):
    r = random.Random(seed); z = -.05
    for i in range(n): b = B[(i * 3 + seed) % len(B)]; inst(b, (x + r.uniform(-.18, .18), y + r.uniform(-.1, .1), z), 200 + r.uniform(-16, 16), s * r.uniform(.94, 1.03)); z += b["t"] * s
    return z


def row(V, p, d, length, face, s, r, lean=True):
    """books standing in a row from p along d, their backs turned to `face` (degrees)"""
    a = 0.0
    while a < length:
        b = r.choice(V); w = b["w"] * s * r.uniform(.85, 1.15); 
        if a + w > length: break
        if r.random() < .05: a += .5 * s; continue
        inst(b, (p[0] + d[0] * (a + w / 2), p[1] + d[1] * (a + w / 2), p[2]), face, (w / b["w"], s, s * r.uniform(.80, 1.08)), 0, 0); a += w + .02


def upright():
    out = []
    for k, c in enumerate(PAL):
        w, hh = (.42, .55, .34, .48)[k % 4], 2.8; b = [prism([(-w / 2, 0), (w / 2, 0), (w / 2, hh), (-w / 2, hh)], 1.6, c, bev=.05, bseg=2, rough=.6, loc=(0, .8, 0))] + [box((w + .012, .03, t), (0, .01, hh * q), "#e2b95e", bev=.004, seg=1, rough=.35, metal=.5) for q, t in ((.12, .05), (.16, .03), (.84, .05), (.88, .03))]
        if k % 2: b.append(box((w * .62, .03, .42), (0, .008, hh * .66), "#efe0b8" if k % 4 == 1 else "#2b2320", bev=.004, seg=1, rough=.6))
        o = join(b); o["w"] = w; out.append(lib_(o))
    return out


def shelves(V):
    """a case along the left wall, running into the depth, and a tall one on the back wall at the right"""
    r = random.Random(8); wd = dict(rough=.5, bev=.06, seg=2)
    y0, y1 = 12.5, 28.6; L = y1 - y0
    box((.3, L + .4, 22), (LEFT - 2.0, (y0 + y1) / 2, 7), "#4a2c1d", **wd)
    for z in (-3.3, .2, 3.7, 7.2, 10.7, 14.2): box((2.1, L + .3, .26), (LEFT - 1.0, (y0 + y1) / 2, z), WOOD, **wd)
    for y in (y0, y0 + L / 3, y0 + 2 * L / 3, y1): box((2.2, .32, 22), (LEFT - 1.0, y, 7), "#8a5230", **wd)
    for i, z in enumerate((-3.17, .33, 3.83, 7.33, 10.83)):
        for k in range(3): row(V, (LEFT - .1, y0 + .3 + k * L / 3, z), (0, 1), L / 3 - (.5 if (i + k) % 3 else 2.0), 90, 1.0, r)
    x0, x1 = X(5.35, 28), X(8.7, 28)
    box((x1 - x0, .3, 22), ((x0 + x1) / 2, 29.6, 7), "#4a2c1d", **wd)
    for z in (-1.2, 2.5, 6.2, 9.9, 13.6): box((x1 - x0, 2.2, .28), ((x0 + x1) / 2, 28.6, z), WOOD, **wd)
    for x in (x0, x0 + (x1 - x0) / 2, x1): box((.34, 2.4, 22), (x, 28.5, 7), "#8a5230", **wd)
    for i, z in enumerate((-1.05, 2.65, 6.35, 10.05)):
        for k in range(2): row(V, (x0 + .3 + k * (x1 - x0) / 2, 27.6, z), (1, 0), (x1 - x0) / 2 - (.5 if (i + k) % 3 else 2.4), 0, 1.05, r)


def picture(w, hh, seed):
    """a framed landscape: hills, a lake or trees in flat colours"""
    r = random.Random(seed); o = [prism([(-w / 2, -hh / 2), (w / 2, -hh / 2), (w / 2, hh / 2), (-w / 2, hh / 2)], .22, ("#8a5a2c", "#5a3524", BRASS)[seed % 3], bev=.06, rough=.4, metal=.0 if seed % 3 < 2 else .5, holes=[[(-w / 2 + .3, -hh / 2 + .3), (w / 2 - .3, -hh / 2 + .3), (w / 2 - .3, hh / 2 - .3), (-w / 2 + .3, hh / 2 - .3)]]), box((w - .4, .06, hh - .4), (0, .02, 0), "#efe3c6", bev=.01, seg=1)]
    a, b = w / 2 - .62, hh / 2 - .62; sky_ = grid(lambda u, v: (-a + 2 * a * u, -.03, -b + 2 * b * v), 4, 16, rough=.8); paint(sky_, vgrad("#f3d7a4", "#8fb9bd", -b * .3, b)); o.append(sky_)
    for k, (c, z) in enumerate((("#7ea49a", .10), ("#5b8a72", -.18), ("#3c6b50", -.48))):
        P = [(-a + 2 * a * i / 24, b * (z + .20 * math.sin(i * .33 * (1 + .3 * k) + seed + k * 2) + .05 * math.sin(i * 1.1 + k))) for i in range(25)]; o.append(prism(P[::-1] + [(-a, -b), (a, -b)], .012, c, bev=.002, bseg=1, rough=.8, loc=(0, -.045 - .012 * k, 0)))
    o.append(prism([(a * .45 + .16 * b * math.cos(t), b * .52 + .16 * b * math.sin(t)) for t in np.linspace(0, TAU, 20)[:-1]], .01, "#fff2cf", bev=.002, bseg=1, loc=(0, -.036, 0)))
    return join(o)


def room(V):
    wall = dict(rough=.9); x0, x1, z0, z1 = *WX, *WZ; T = 16.5
    def panel(a, b, c, d):                                   # a piece of papered wall: broad quiet stripes
        g = grid(lambda u, v: (a + (b - a) * u, BACK, c + (d - c) * v), max(2, int((b - a) * 6)), 12, **wall); paint(g, lambda q: mix(np.tile(np.array(rgb(GREEN)), (len(q), 1)), rgb("#285f51"), smooth(-.12, .12, np.sin(q[:, 0] * 3.6))))
    panel(LEFT - 3, x0, -6, T); panel(x1, 44, -6, T); panel(x0, x1, z1, T); panel(x0, x1, -6, z0)
    box((60, .5, .5), (16, BACK - .1, .15), "#7a4a2c", bev=.12, rough=.45)
    for a in np.arange(LEFT - 1, 40, 3.4): box((2.8, .16, 5), (a + 1.7, BACK - .06, -2.8), "#6a4028", bev=.07, rough=.5)
    box((60, .3, 7), (16, BACK + .02, -3), "#5b3522", bev=0, rough=.5)
    # window: a deep frame, three tall wings with small panes, brass handles
    fr = dict(color="#f3e8d2", rough=.45, coat=.15); m = (z0 + z1) / 2; W3 = (x1 - x0) / 3
    for x in (x0, x1): box((.55, 1.3, z1 - z0 + .6), (x, BACK, m), bev=.09, **fr)
    for z, t in ((z0, .6), (z1, .6)): box((x1 - x0 + .5, 1.3, t), ((x0 + x1) / 2, BACK, z), bev=.09, **fr)
    for i in range(3):
        a, b = x0 + i * W3 + .30, x0 + (i + 1) * W3 - .30 
        for x in (a, b): box((.42, .55, z1 - z0 - .5), (x, BACK, m), bev=.08, **fr)
        for z in (z0 + .45, z1 - .45): box((b - a, .55, .42), ((a + b) / 2, BACK, z), bev=.08, **fr)
        box((.15, .30, z1 - z0 - .8), ((a + b) / 2, BACK, m), bev=.04, **fr); [box((b - a, .30, .15), ((a + b) / 2, BACK, z0 + (z1 - z0) * q), bev=.04, **fr) for q in (.36, .68)]
        if i: tube([(a - .32, BACK - .35, m - 1.1), (a - .32, BACK - .55, m - 1.1), (a - .32, BACK - .55, m - 2.0)], .09, seg=12, sub=4, **brass)
    box((x1 - x0 + 2.0, 2.6, .34), ((x0 + x1) / 2, BACK - 1.2, z0 - .32), bev=.26, **fr)
    # curtains: deep regular folds, held by a band
    for s, xe in ((-1, x0), (1, x1)):
        def cu(u, v):
            g = 1 - .52 * math.exp(-((v - .40) / .20) ** 2) - .12 * v * 0; w = 3.5 * g; f = .30 * (1 - .3 * math.exp(-((v - .40) / .12) ** 2)); a = u * TAU * 6.5; return (xe + s * (1.7 - w * (1 - u) * .98 + .06 * math.sin(a * 2)), BACK - 1.35 + f * math.sin(a) + .10 * math.sin(a * .37 + 1), -4 + 18.2 * v)
        c = grid(cu, 150, 50, rough=.85); paint(c, lambda q: mix(mix(np.tile(np.array(rgb("#c4604a")), (len(q), 1)), rgb("#8f3b34"), smooth(.05, .35, q[:, 1] - (BACK - 1.35))), rgb("#d9806a"), .6 * smooth(-.12, -.38, q[:, 1] - (BACK - 1.35)))); modify(c, "SOLIDIFY", thickness=.05)
        z = -4 + 18.2 * .40; ob = ring(1.0, .16, color=BRASS, n=40, seg=10, rough=.4, metal=.6); place(ob, (xe + s * .85, BACK - 1.35, z), (0, s * 12, 0), (.95, .55, 1))
    tube([(x0 - 3.2, BACK - 1.3, 14.1), (x1 + 3.2, BACK - 1.3, 14.1)], .16, seg=14, sub=1, **brass); [ell(.34, (x, BACK - 1.3, 14.1), n=20, **brass) for x in (x0 - 3.3, x1 + 3.3)]
    # left wall behind the case, with the far corner
    g = grid(lambda u, v: (LEFT - 2.1, 30 - 45 * u, -6 + 24 * v), 4, 4, color=GREEN2, rough=.9)
    # framed pictures between window and case, and one by the left corner
    for x, z, w, hh, s in ((4.72, 4.05, 3.3, 3.6, 3), (4.72, 2.85, 3.0, 2.7, 4), ): place(picture(w, hh, s), (X(x, BACK), BACK - .14, Z(z, BACK)))
    # a plant on a stand in either corner
    pot = lathe([(0, 0), (.62, 0), (.86, 1.15), (.98, 1.18), (.98, 1.42), (.82, 1.42), (.78, 1.2), (0, 1.2)], "#c9764c", seg=60, sharp=True, rough=.75); lib_(pot); lf = lib_(leaf(2.2, .95, ("#1f6a47", "#6fb866"), .75, veins=1, n=(16, 26), thick=.02))
    for x, y, z, s, n in ((-2.02, 25.5, -.2, 1.0, 13), (4.30, 26, -.4, 1.15, 14)):
        a = X(x, y); inst(pot, (a, y, z), 0, s); box((2.4 * s, 2.4 * s, .3), (a, y, z - .16), "#6f3f24", bev=.06, rough=.5); [tube([(a, y, z + 1), (a + .3 * math.cos(q), y + .3 * math.sin(q), z + 2.2 * s)], .05, "#3f8a4e", seg=8, sub=3) for q in np.linspace(0, TAU, 6)[:-1]]
        for i in range(n): q = i * 2.4; inst(lf, (a + .25 * math.cos(q), y + .25 * math.sin(q), z + s * (1.3 + 1.5 * i / n)), math.degrees(q), s * (1.15 - .4 * i / n), 0, -18 - 38 * i / n)
    for x, s in ((-1.05, .62), (.05, .5), (2.95, .66)):         # small pots on the sill
        a, zz = X(x, BACK - 1.4), z0 - .15; inst(pot, (a, BACK - 1.4, zz), 0, s)
        for i in range(11): q = i * 2.4; inst(lf, (a + .2 * math.cos(q), BACK - 1.4 + .1 * math.sin(q), zz + 1.2 * s), math.degrees(q), .42 * s * (1.4 - .5 * i / 11), 0, -25 - 45 * i / 11)


def outside():
    """the town below the window: roofs near by, trees, a church, hills and clouds in the haze"""
    r = random.Random(12); walls = ("#f6e2bd", "#f0cfa2", "#efe6d2", "#e9bf96", "#d9d9c4"); roofs = ("#c98a66", "#b97a62", "#d39c70", "#a8705e"); H = []
    for k in range(6): H.append(lib_(roof_house(walls[k % 5], roofs[k % 4], 1.0 + .22 * (k % 3), k)))
    for x, y, top, s, k, rz in ((-1.75, 46, 2.42, 4.6, 0, 18), (-.80, 50, 2.30, 4.8, 1, -24), (.05, 46, 2.22, 4.4, 2, 12), (.95, 50, 2.34, 4.8, 3, -16), (1.85, 46, 2.30, 4.5, 4, 26), (2.70, 50, 2.44, 4.9, 5, -12), (3.45, 46, 2.46, 4.6, 0, 14), (4.3, 50, 2.5, 5, 2, -10),
                             (-1.3, 60, 2.56, 5.0, 5, 8), (-.35, 63, 2.50, 5.2, 3, 28), (.50, 60, 2.46, 4.8, 0, -14), (1.40, 63, 2.52, 5.2, 2, 20), (2.25, 60, 2.52, 5, 1, -20), (3.1, 63, 2.62, 5.2, 4, 10), (-1.75, 76, 2.68, 5.4, 2, -8), (-.7, 78, 2.62, 5.4, 4, 16), (.95, 77, 2.60, 5.4, 1, -28), (1.95, 80, 2.64, 5.4, 0, 12), (3.6, 78, 2.72, 5.4, 3, -18)):
        inst(H[k], (X(x, y), y, Z(top, y) - s * (1.62 + .22 * (k % 3))), rz, s)
    T = [lib_(I.tree(1.0, ("#3d7a45", "#a9c062"), k)) for k in range(4)]
    for i in range(64): y = r.uniform(54, 104); x = r.uniform(-2.2, 4.6); s = r.uniform(3.6, 6.5) * (.7 + y / 200); inst(T[i % 4], (X(x, y), y, Z(2.36 + .0075 * (y - 50) + r.uniform(-.04, .06), y) - s), r.uniform(0, 360), s)
    # church tower with a round helmet
    a, y = X(2.92, 88), 88; tw = [box((3.2, 3.2, 16), (0, 0, 2), "#f4e6cb", bev=.1, rough=.8), box((3.7, 3.7, .5), (0, 0, 10), "#e2cda6", bev=.1, rough=.8), lathe([(1.95, 10.2), (2.1, 11.0), (1.3, 12.3), (.55, 13.1), (.62, 13.9), (.2, 14.9), (.04, 17.0), (0, 17)], "#5f8f82", seg=40, sub=6, rough=.5)] + [prism([(-.45, 0), (.45, 0), (.45, 1.3), (0, 1.9), (-.45, 1.3)], .1, "#5a4436", bev=.02, loc=(0, -1.63, 7.0))]; place(join(tw), (a, y, Z(3.42, 88) - 17), (0, 0, 18))
    def hill(y, z, amp, c1, c2, seed):
        g = grid(lambda u, v: (X(-3 + 9 * u, y), y - 26 * (1 - v), -9 + (Z(z + amp * (math.sin(u * 7 + seed) + .4 * math.sin(u * 17 + 2 * seed)), y) + 9) * math.sin(v * 1.57)), 160, 30, rough=1); paint(g, lambda q: mix(mix(np.tile(np.array(rgb(c1)), (len(q), 1)), rgb(c2), smooth(-.1, .25, fbm(q, .045, 3, seed))), rgb("#4f8052"), .5 * smooth(.1, .3, fbm(q, .16, 3, 9 + seed))))
    hill(118, 2.72, .07, "#9fbf6a", "#c9c878", 1); hill(150, 2.92, .11, "#7fae78", "#a5bf86", 4); hill(200, 3.14, .15, "#7ba4a0", "#93b4aa", 2)
    Q = [puffs(k, "#fffaf0", "#f3d9bd", 9 + k, .12, 1.3) for k in range(3)]
    for x, z, w, k, y in ((-1.0, 3.75, .55, 0, 240), (1.15, 4.35, .70, 1, 250), (2.85, 3.72, .60, 2, 245), (.45, 3.62, .36, 2, 260), (3.7, 4.6, .5, 0, 250)): inst(Q[k], (X(x, y), y, Z(z, y)), 0, w * F(y))


def roof_house(wall, roof, h, seed):
    """a town house seen from above: rows of tiles, dormer, chimney; 1.2 wide"""
    w, d = .62, .48; o = [box((w * 2, d * 2, h), (0, 0, h / 2), wall, bev=.01, seg=1, rough=.9)]; r = random.Random(seed); n = 11; rise = .62
    for s in (-1, 1):                                        # tile courses, each lying on the one below
        for i in range(n):
            t = i / n; L = (d + .10) / n * 1.25; D0 = (d + .10) * (1 - t); m = 96
            g = grid(lambda u, v: ((u - .5) * (w * 2 + .14), s * (D0 + .02 - L * v * (1 - .08 * abs(math.cos(u * 24 * math.pi)))), h + rise * t + rise / n * 1.05 * v + .045 * (1 - v) + .020 * abs(math.sin(u * 24 * math.pi)) - .02), m, 2, color=mix(rgb(roof), rgb("#e9b083" if (i + seed) % 3 else "#8f5a48"), .10 + .16 * r.random()), rough=.85); modify(g, "SOLIDIFY", thickness=.02); o.append(g)
    o.append(tube([(-w - .08, 0, h + rise + .015), (w + .08, 0, h + rise + .015)], .035, "#d98a5c", seg=8, sub=1, rough=.8))
    for s in (-1, 1): o.append(place(prism([(-d, 0), (d, 0), (0, rise - .02)], .03, wall, bev=.004, bseg=1, rough=.9), (s * (w - .015), 0, h), (0, 0, 90)))
    o += [box((.13, .13, .42), (.30 * (-1) ** seed, .12, h + rise + .02), "#b9694a", bev=.01, seg=1, rough=.9), box((.17, .17, .04), (.30 * (-1) ** seed, .12, h + rise + .24), "#e6d2b0", bev=.008, seg=1)]
    for x in (-.32, .32) if seed % 2 else (0,): o += [box((.24, .30, .22), (x, -d + .12, h + .26), wall, bev=.008, seg=1, rough=.9), place(prism([(-.17, 0), (.17, 0), (0, .15)], .38, roof, bev=.008, bseg=1, rough=.85), (x, -d + .10, h + .37)), box((.13, .02, .13), (x, -d - .035, h + .27), "#5f7f86", bev=.004, seg=1, rough=.2)]
    for x in (-.38, 0, .38): o += [box((.17, .02, .24), (x, -d - .005, h - .30), "#6a8a90", bev=.004, seg=1, rough=.2)] + [box((.075, .025, .26), (x + s * .13, -d - .012, h - .30), "#4f7a62", bev=.004, seg=1, rough=.8) for s in (-1, 1)]
    return join(o)


def bars():
    """the unseen window at the right: only its shadow is wanted"""
    o = []; x = 16.0; S = lambda y0, y1, z0, z1: o.append(box((.12, y1 - y0, z1 - z0), (x, (y0 + y1) / 2, (z0 + z1) / 2), bev=0))
    for (a, b, c, d) in ((1.0, 16.5, 3.4, 15.6), (24.5, 42, 14.5, 27)):
        for i in range(1, 4): y = a + (b - a) * i / 4; S(y - (.42 if i == 2 else .16), y + (.42 if i == 2 else .16), c, d)
        for q in (.36, .70): z = c + (d - c) * q; S(a, b, z - .16, z + .16)
    S(-30, 1.0, -2, 30); S(16.5, 24.5, -2, 30); S(1, 16.5, -2, 3.4); S(1, 16.5, 15.6, 30); S(24.5, 42, -2, 14.5); S(24.5, 42, 27, 34)
    for q in o: q.visible_camera = q.visible_glossy = q.visible_diffuse = False


def block(ch, c, loc, rz, s):
    b = [box((1, 1, 1), color="#ecc68e", bev=.07, rough=.55)]
    for k in range(4):
        cu = bpy.data.curves.new("t", "FONT"); cu.body = ch; cu.size = .85; cu.extrude = .025; cu.align_x = "CENTER"; cu.align_y = "CENTER"; t = bpy.data.objects.new("t", cu); bpy.context.collection.objects.link(t)
        me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t); o = bpy.data.objects.new("t", me); bpy.context.collection.objects.link(o); me.materials.clear(); me.materials.append(material(rough=.45)); paint(o, c)
        place(o, (0, -.505, 0), (90, 0, 0)); fr = prism([(-.43, -.43), (.43, -.43), (.43, .43), (-.43, .43)], .02, c, bev=.004, holes=[[(-.38, -.38), (.38, -.38), (.38, .38), (-.38, .38)]], loc=(0, -.503, 0)); b += [place(o, rot=(0, 0, 90 * k)), place(fr, rot=(0, 0, 90 * k))]
    o = join(b); place(o, (0, 0, .5)); place(o, loc, (0, 0, rz), s)


def cabinet(x0, x1, y, H):
    """a low chest for letters at the back of the desk: drawers with brass knobs, pigeonholes with rolls and envelopes"""
    w = x1 - x0; c = (x0 + x1) / 2; d = 1.9
    def wd(size, loc, k=0, bev=.05): o = box(size, bev=bev, seg=3, dens=.16, rough=.42, coat=.2); place(o, loc); paint(o, lambda q: grain(q[:, [0, 2, 1]], k, "#9a5c34", "#693a20", "#bf7f4b")); return o
    wd((w + .3, d + .25, .16), (c, y + d / 2, H - .08), 1); wd((w + .3, d + .25, .16), (c, y + d / 2, .03), 2); wd((w, .1, H - .2), (c, y + d - .05, H / 2), 3)
    for x in (x0 + .07, x1 - .07, x0 + w * .36, x0 + w * .68): wd((.13, d, H - .2), (x, y + d / 2, H / 2), 4, .03)
    zm = H * .52
    for i, (a, b) in enumerate(((.02, .36), (.68, .98))):
        p, q = x0 + w * a, x0 + w * b
        for z0, z1 in ((.14, zm - .02), (zm + .02, H - .18)): wd((q - p - .16, .12, z1 - z0 - .03), ((p + q) / 2, y + .02, (z0 + z1) / 2), 5 + i, .035); ell(.085, ((p + q) / 2, y - .10, (z0 + z1) / 2), n=18, **brass); lathe([(0, 0), (.13, 0), (.14, .02), (0, .03)], seg=24, sub=3, loc=((p + q) / 2, y - .06, (z0 + z1) / 2), rot=(90, 0, 0), **brass)
    p, q = x0 + w * .36, x0 + w * .68; wd((q - p, d, .07), ((p + q) / 2, y + d / 2, zm), 7, .02)
    for i in range(3): box((.09, 1.3, .34), (p + .25 + i * .15, y + .85, .33), ("#f3e3c0", "#e9cfa0", "#f7ecd2")[i], (0, 8, 0), bev=.01, seg=1, rough=.8)
    for i, (dx, dz) in enumerate(((.95, .24), (1.2, .24), (1.08, .43))): ob = lathe([(.03, 0), (.11, 0), (.11, 1.4), (.03, 1.4)], PAPER, seg=24, sharp=True, rough=.8); place(ob, (p + dx, y + .1, dz), (-90, 0, 0)); ring(.113, .014, "#b5473a", n=20, seg=6).data.transform(Matrix.Translation((p + dx, y + .5, dz)) @ Matrix.Rotation(math.radians(90), 4, "X"))
    for i in range(4): box((q - p - .3 - .1 * i, 1.4, .05), ((p + q) / 2, y + .9 + .05 * i, zm + .08 + i * .06), ("#efd9ae", "#f9efd8", "#d9e2d2", "#f3dcc0")[i], (0, 0, 3 * (-1) ** i), bev=.01, seg=1, rough=.85)


def world():
    R = start(); sky("#7fb4cf", "#ffe3b6", "#f3d6a4", .62, "#bcd3cc"); sun(5.6, 30, 118, "#ffcf8e", 1.2); bars()
    area((-5, -13, 9), (1, 2, 1), 520, "#ffdcb4", 7); area((X(1, 28), 27.5, 8), (4, 0, 0), 1500, "#ffe9c6", 12); area((15, 5, 12), (LEFT, 20, 4), 500, "#ffd9a0", 6)
    desk(); V = upright(); room(V); shelves(V); outside(); B = books(); H = lambda x, y: -.05
    cabinet(X(1.22, 9.8), X(3.72, 9.8), 9.8, 1.78)
    hk = X(2.12, 9.7); tube([(hk, 9.85, 1.52), (hk, 9.60, 1.52), (hk, 9.52, 1.62)], .035, seg=10, **brass)       # a hook for the key
    # books: a pile cut off by the left edge, one behind it, a high one at the right with the clock
    stack(B, -5.0, 2.2, 4, .92, 1); stack(B, X(-2.72, 9.2), 9.2, 5, 1.0, 4); z = stack(B, X(5.35, 7.4), 7.4, 6, 1.05, 2); inst(item("clock"), (X(5.3, 7.2), 7.2, z), 10, 2.6); stack(B, X(7.4, 4.5), 4.5, 5, 1.1, 7); stack(B, X(-.75, 10.6), 10.6, 2, 1.0, 5)
    inst(item("ball"), (X(-3.32, 4.6), 4.6, -.05), 0, 1.35); inst(item("cup"), (X(5.05, 1.9), 1.9, -.05), 24, 1.9)
    block("Č", "#c9713a", (X(-2.80, 3.5), 3.5, -.05), 20, 1.0); block("A", "#b5423f", (X(4.42, 4.6), 4.6, -.05), 18, 1.15); block("B", "#2f6584", (X(5.3, 5.0), 5.0, -.05), -14, 1.15); block("C", "#3c7f5c", (X(4.85, 4.8), 4.8, 1.10), 6, 1.1)
    # a jar of pencils
    a, y = X(-2.18, 6.4), 6.4; lathe([(0, 0), (.74, 0), (.80, .06), (.76, .5), (.82, 1.0), (.80, 1.62), (.86, 1.70), (.80, 1.76), (.72, 1.7), (.70, .12)], "#2f6f6a", seg=70, sub=5, loc=(a, y, -.05), rough=.3, coat=.5)
    for z in (.62, 1.42): ring(.80, .022, BRASS, n=40, seg=8, rough=.3, metal=.8).data.transform(Matrix.Translation((a, y, z)))
    pc = []
    for c in ("#b5423f", "#2d6b52", "#d9a441", "#5a4a7c", "#cf7340", "#3f7f96"):
        hx = place(prism([(.10 * math.cos(q), .10 * math.sin(q)) for q in np.linspace(0, TAU, 7)[:-1]], 2.6, c, bev=.010, rough=.35, coat=.3), rot=(90, 0, 0), loc=(0, 0, 1.3)); cn = lathe([(.096, 2.6)] + [(.096 - .012 * k, 2.6 + .055 * k) for k in range(1, 6)], "#ecc896", seg=30, sharp=True, rough=.8); tp = lathe([(.037, 2.87), (0, 3.02)], c, seg=20, sharp=True); pc.append(lib_(join([hx, cn, tp, lathe([(0, -.01), (.09, -.01), (.095, .16), (.095, .16)], BRASS, seg=24, sharp=True, metal=.8, rough=.3)])))
    for i, q in enumerate(np.linspace(.3, TAU + .3, 7)[:-1]): inst(pc[i], (a + .36 * math.cos(q), y + .36 * math.sin(q), .02), 0, .86 + .05 * (i % 3), -9 * math.sin(q), 9 * math.cos(q))
    lie = lambda k, x, y, r, s=.8, z=.05: setattr(inst(pc[k], (x, y, z), 0, s), "rotation_euler", (math.radians(90), 0, math.radians(r)))
    lie(0, -2.95, -1.2, 164, .8, .09); lie(5, -2.62, -1.9, 150, .7, .09); lie(4, 5.6, -2.6, -72, .85, .04); lie(2, 1.25, -7.15, -104, .5, .0); lie(1, -1.05, -6.45, 74, .5, .0)
    # open notebook, letters, ruler
    def note(u, v): s = 2 * u - 1; return (s * 1.75, (v - .5) * 2.5, .05 + .22 * math.sin(math.pi * min(1, abs(s) * 1.02)) ** .7 * (1 - .35 * abs(s)) + .02)
    nb = grid(note, 90, 60, rough=.85); paint(nb, lambda q: mix(np.tile(np.array(rgb("#fdf4de")), (len(q), 1)), rgb("#a9c2c4"), .8 * (np.abs((q[:, 1] * 5.5) % 1 - .5) < .07) * (np.abs(q[:, 1]) < 1.0) * (np.abs(np.abs(q[:, 0]) - .88) < .72))); modify(nb, "SOLIDIFY", thickness=.05, offset=-1); cv = box((3.7, 2.66, .06), (0, 0, .03), "#7f2f38", bev=.025, seg=2, rough=.6); rb = grid(lambda u, v: ((u - .5) * .12 + .05 * math.sin(v * 3), -1.3 - .9 * v, .06 - .04 * v), 2, 10, color="#d9a441", rough=.6); modify(rb, "SOLIDIFY", thickness=.01); nb = join([nb, cv, rb]); place(nb, (7.0, -.3, -.05), (0, 0, -16)); lie(3, 7.3, -.1, 58, .72, .28)
    def envelope(c, seal, loc, r):
        o = [box((1.5, 1.0, .035), color=c, bev=.012, seg=1, rough=.85)] + [tube([(sx * .74, sy, .02), (0, .02, .024)], .008, "#b89a68", seg=6, sub=1) for sx in (-1, 1) for sy in (-.48, .48)]
        if seal: o += [displace(lathe([(0, .03), (.10, .03), (.14, .02), (.15, 0), (0, 0)], "#a83238", seg=30, sub=4, rough=.35, loc=(0, .02, .02)), .02, 7, 2, 1), ring(.075, .010, "#8a2430", .052, n=20, seg=6)]
        place(join(o), loc, (0, 0, r))
    envelope("#f3e0b6", False, (-3.9, -.2, -.03), 24); envelope("#faf0dc", True, (-3.75, -.35, .01), 8); envelope("#dbe3d0", False, (9.6, 1.6, -.03), -30); envelope("#f3e0b6", True, (9.4, 1.4, .01), -12)
    rl = box((6.6, .72, .05), color="#e2b95e", bev=.016, dens=.05, rough=.4, coat=.2); paint(rl, lambda q: mix(np.tile(np.array(rgb("#e2b461")), (len(q), 1)), rgb("#5a3310"), (q[:, 2] > .015) * (np.abs((q[:, 0] * 5) % 1 - .5) > .42) * (q[:, 1] > np.where(np.abs(q[:, 0] % 1 - .5) > .42, .02, .17)))); place(rl, (7.6, -2.6, -.02), (0, 0, -9))
    # brass inkwell with a feather, a tray with clips, thread, buttons: in groups
    a, y = X(3.62, 5.2), 5.2
    lathe([(0, 0), (.42, 0), (.46, .05), (.40, .12), (.36, .30), (.40, .46), (.24, .58), (.20, .66), (.25, .70), (.22, .74), (.16, .70), (0, .60)], seg=50, sub=5, loc=(a, y, -.05), **brass)
    fe = grid(lambda u, v: ((u - .5) * .62 * math.sin(math.pi * min(1, v * 1.02)) ** .6 * (1 - .25 * v) * (1 + .10 * math.sin(v * 60) * abs(u - .5)) + .55 * v ** 1.8, .05 * math.cos(u * 6), .3 + 2.3 * v), 14, 70, rough=.7); paint(fe, lambda q: mix(np.tile(np.array(rgb("#f3ead6")), (len(q), 1)), rgb("#7fa39a"), smooth(1.2, 2.6, q[:, 2]))); modify(fe, "SOLIDIFY", thickness=.012); place(fe, (a, y, .1)); tube([(a, y, .2), (a + .10, y, 1.3), (a + .50, y, 2.5)], [.028, .022, .008], "#efe2c4", seg=8)
    tr = lathe([(0, .02), (.62, .02), (.74, .16), (.79, .17), (.70, -.02), (0, -.03)], seg=60, sub=5, **brass); place(tr, (4.95, -3.0, 0), scale=(1.15, .85, 1))
    cp = lib_(tube([(-.26, .05, .02), (.19, .05, .02), (.26, 0, .02), (.19, -.06, .02), (-.19, -.06, .02), (-.24, -.01, .02), (-.19, .025, .02), (.10, .025, .02)], .015, "#d3dae1", seg=10, sub=8, rough=.2, metal=1)); r = random.Random(3)
    for i in range(9): inst(cp, (4.95 + r.uniform(-.45, .45), -3.0 + r.uniform(-.3, .3), .03 + .02 * (i % 4)), r.uniform(0, 360), 1, r.uniform(-14, 14), r.uniform(-14, 14))
    for x, y in ((3.95, -3.6), (5.9, -3.7), (-2.75, -3.3), (1.95, -5.6), (-1.7, -5.9)): inst(cp, (x, y, .005 if -3.3 < x < 4.7 and y > -5.9 else -.04), r.uniform(0, 360))
    bt = []
    for c in ("#b5423f", "#3f7f96", "#d9a441", "#f3e3c0"):
        b = lathe([(0, .05), (.17, .05), (.22, .09), (.27, .08), (.29, .03), (.25, 0), (0, 0)], c, seg=50, sub=5, rough=.35, coat=.4); bt.append(lib_(join([b] + [ell((.034, .034, .012), (.07 * p, .07 * q, .055), mix(rgb(c), (0, 0, 0), .75), n=12) for p in (-1, 1) for q in (-1, 1)])))
    for i, (x, y) in enumerate(((5.5, 1.1), (5.95, .75), (6.15, 1.35), (5.2, .55), (-3.65, -2.6), (-3.95, -2.2), (-3.5, 1.05), (X(.35, 5), 5), (X(.55, 5.5), 5.5), (X(3.72, 2.9), 2.9), (X(3.5, 3.3), 3.3))): inst(bt[i % 4], (x, y, -.045), i * 50, 1.0)
    for x, y, c in ((X(6.1, 2.8), 2.8, "#b5423f"), (X(6.5, 3.2), 3.2, "#3f7f96"), (X(-1.35, 4.9), 4.9, "#d9a441")):
        th = lathe([(0, .16), (.24, .16), (.26, .22), (.27, .5), (.26, .80), (.24, .86), (0, .86)], seg=40, sharp=True, rough=.8); g = grid(lambda u, v: ((.27 + .012 * math.sin(v * 100)) * math.cos(u * TAU), (.27 + .012 * math.sin(v * 100)) * math.sin(u * TAU), .17 + .68 * v), 40, 130, color=c, rough=.75); paint(th, c); e = [lathe([(0, z), (.36, z), (.38, z + .05), (.36, z + .14), (0, z + .14)], "#d3a068", seg=40, sub=3, rough=.6) for z in (.02, .86)]; place(join([th, g, *e]), (x, y, -.05), scale=1.1)
    k = item("key"); inst(k, (3.55, -4.6, .07), 0, .72).rotation_euler = (math.radians(90), 0, math.radians(50))
    # the lamp at the right, out of the light, cut off by the edge
    lp = dict(color="#2d6b52", rough=.35, coat=.45); a = X(8.05, 3.6)
    lathe([(0, 0), (1.0, 0), (1.05, .10), (.9, .22), (.16, .32), (0, .32)], seg=60, sub=5, loc=(a, 3.6, -.05), **brass); tube([(a, 3.6, .2), (a + .7, 3.6, 3.0)], .085, sub=2, **brass); tube([(a + .7, 3.6, 3.0), (a - 1.0, 3.3, 5.0)], .085, sub=2, **brass); ell(.17, (a + .7, 3.6, 3.0), n=20, **brass)
    ld = lathe([(0, .5), (.25, .48), (.5, .25), (1.05, -.65), (1.0, -.65), (.45, .18), (0, .3)], seg=60, sub=6, **lp); place(ld, (a - 1.15, 3.25, 4.85), (0, 24, 0)); ell(.28, (a - 1.3, 3.2, 4.45), "#ffe6b0", emit=3.5, n=30); light((a - 1.3, 3.1, 4.0), 150, "#ffcb80", .5)
    # sun beams and dust in them
    for t, f, w0, w1, y, m in (((6.6, 5.4), (2.5, .1), .55, 1.0, 4.0, .16), ((5.2, 5.4), (.2, .4), .5, .9, 5.5, .13), ((8.0, 5.0), (4.6, -.2), .5, .9, 2.5, .13), ((3.6, 5.4), (-2.3, 1.1), .5, 1.0, 9.0, .11)): beam(t, f, w0, w1, y, "#ffdda0", m, .8)
    for _ in range(120):
        y = R.uniform(-1, 9); t = R.random(); x = 6.8 - 6.5 * t + R.gauss(0, .9); (x > 1.7 or x < -1.6 or R.random() < .25) and ell(R.uniform(.006, .014), (X(x, y), y, Z(5.2 - 4.6 * t + R.gauss(0, .3), y)), "#fff0c4", n=8, emit=1.8)
    return dict(fog=("#ffe3b8", 46, .0095, .52), ev=.26)
