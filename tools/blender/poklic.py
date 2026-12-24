"""Poklic: the cheerful square of the craftsmen in the morning. Workshops with awnings and picture signs, market
stalls, bunting, a street that runs to the clock tower, a crane over the roofs.  Rendered by worlds.py as "poklic"."""
from town import *

DAY = ("#2f7d92", "#b5e6e4")
CREAM = "#fbeed6"
PETAL = ("#ff6a5c", "#ffd05a", "#fff4e6")


def engine():
    """the little fire engine of the square"""
    R_ = "#d8402f"; w_ = "#f6efe2"; k = Kit(3); P = dict(mat="paint"); y0 = -.49
    k.box((2.15, .96, .62), (.27, 0, .74), R_, bev=.07, **P); k.box((.95, 1.0, .52), (-1.12, 0, .70), R_, bev=.08, **P); k.box((.90, .98, .50), (-1.08, 0, 1.18), R_, bev=.10, **P); k.box((3.12, 1.0, .10), (-.12, 0, .44), w_, bev=.03, **P); k.box((.16, 1.02, .16), (-1.64, 0, .44), w_, bev=.04, **P)
    k.box((.98, .90, .07), (-1.08, 0, 1.46), w_, bev=.03, **P); k.box((.04, .78, .32), (-1.54, 0, 1.20), "#8fd6dc", bev=.0, mat="glass"); k.box((.62, 1.0, .32), (-1.06, 0, 1.20), "#8fd6dc", bev=.0, mat="glass"); k.box((.05, 1.02, .36), (-1.06, 0, 1.20), R_, bev=.0, **P)
    for x in (-.38, .24, .86): k.box((.50, .03, .42), (x, y0, .80), "#cfd6dc", bev=.02, mat="metal"); [k.box((.46, .02, .02), (x, y0 - .02, .66 + q * .07), "#9aa5b0", bev=0, mat="metal") for q in range(5)]
    k.box((2.1, 1.0, .05), (.27, 0, .53), "#ffd05a", bev=0, **P)
    for y in (-.17, .17): k.beam((-.55, y, 1.20), (1.75, y, 1.36), .05, .05, "#e8d2a4")
    for q in range(13): t = q / 12; k.beam((-.5 + 2.2 * t, -.17, 1.205 + .155 * t), (-.5 + 2.2 * t, .17, 1.205 + .155 * t), .03, .03, "#e8d2a4", bev=0, out=(0, 0, 1))
    k.box((.5, .5, .16), (.9, 0, 1.12), "#7e8a96", bev=.03, mat="metal")
    for y in (-.22, .22): k.lathe([(.11, 0), (.11, .08), (.06, .15), (0, .17)], 10, (-1.08, y, 1.49), "#58b8ea", "soft")
    for x in (-1.08, .84):
        for y in (-1, 1):
            with k.at((x, y * .43, .30), 0, 1, 90 if y < 0 else -90): k.lathe([(.30, -.07), (.31, 0), (.28, .07), (.19, .09)], 18, col="#33343e", mat="cloth"); k.lathe([(.19, .085), (.17, .11), (.07, .11), (.05, .14), (0, .14)], 12, col="#f1ead9", mat="paint")
            k.box((.78, .06, .10), (x, y * .50, .60), R_, bev=.02, **P)
    for y in (-.32, .32): k.lathe([(.10, 0), (.09, .04), (0, .05)], 10, (-1.62, y, .64), "#fff0c0", "soft", rot=(0, -90, 0))
    k.tube([(.60, y0 - .04, 1.02), (.80, y0 - .05, 1.08), (1.0, y0 - .04, 1.02)], .03, "#c9a24e", 6, "gold"); return k.done("engine", False)


def stall(k, w=2.2, cols=("#e2675a", CREAM), goods="fruit", wood="#b07a48"):
    """market stall: a table with boxes under a striped roof"""
    r = k.r; d = 1.1
    for x in (-1, 1):
        for y, z in ((-1, 1.85), (1, 2.25)): k.box((.08, .08, z), (x * (w / 2 - .06), y * d / 2, z / 2), wood, mat="wood", bev=.01)
    k.box((w, d * .9, .07), (0, -.02, .82), wood, mat="wood", bev=.015); [k.box((w / 7 * .9, .04, .62), (-w / 2 + w / 7 * (i + .5), -d / 2 + .06, .50), shade(wood, .82), mat="wood", bev=.01, j=.12) for i in range(7)]; k.box((w + .02, .05, .16), (0, -d / 2 + .02, .72), cols[0], bev=.01, mat="paint")
    n = int(w / .22) | 1
    for i in range(n):
        x0, x1 = -w / 2 - .15 + (w + .3) * i / n, -w / 2 - .15 + (w + .3) * (i + 1) / n; m = 6; V = [(x, -d / 2 - .28 + (d + .5) * t, 1.80 + .52 * t - .07 * math.sin(math.pi * t)) for t in np.linspace(0, 1, m) for x in (x0, x1)]; k.add(V, [(2 * q, 2 * q + 1, 2 * q + 3, 2 * q + 2) for q in range(m - 1)], lin(cols[i % 2]), "cloth", True)
        e = 1.80; y = -d / 2 - .282; V = [(x0, y, e), (x0, y, e - .13), (x0 * .75 + x1 * .25, y, e - .20), ((x0 + x1) / 2, y, e - .225), (x0 * .25 + x1 * .75, y, e - .20), (x1, y, e - .13), (x1, y, e)]; k.add(V, [(0, q, q + 1, -1) for q in range(1, 6)], lin(cols[i % 2]) * .92, "cloth")
    m = 4
    for i in range(m):
        x = -w / 2 + w * (i + .5) / m
        if goods == "fruit":
            c = ("#e8604a", "#f5b83e", "#7fb84a", "#d9486a", "#f08a3a")[(i + r.randrange(5)) % 5]; q = w / 2.2
            with k.at((x, -.18, .86), 0, 1, 16): crate_(k, (0, 0, 0), 0, 1, "#d0a060", w / m * .90, .50, .16); [k.lathe([(.0, -.055), (.05, -.03), (.062, .005), (.04, .045), (0, .052)], 7, (a * .085 * q - .19 * q, b * .10 - .20, .14 + (.07 if (a + b) % 2 else .02)), shade(c, r.uniform(.8, 1.15)), "paint", True) for a in range(6) for b in range(5)]
        elif goods == "pots":
            for q in range(2): s = r.uniform(.8, 1.2); k.lathe([(.07 * s, 0), (.13 * s, .10 * s), (.12 * s, .22 * s), (.06 * s, .29 * s), (.08 * s, .33 * s)], 12, (x + r.uniform(-.06, .06), -.28 + q * .30, .855 + .16 * q), r.choice(("#3f8f9c", "#e2875a", "#f0d9ae", "#c8604a")), "paint")
        else:
            k.lathe([(.11, 0), (.15, .20)], 10, (x, -.12, .855), "#8fa7a4", "metal"); leaves(k, [((x, -.12, 1.17), (.17, .17, .13))], 90, ("#2f6f4a", "#8fc75a"), .07); a = r.choice(PETAL + ("#f58fb0",)); blooms(k, [(x + r.gauss(0, .10), -.16 + r.gauss(0, .09), 1.27 + r.uniform(-.04, .06)) for _ in range(26)], (a,), .055, up=(0, -.5, 1))


def tower(k):
    """clock tower with an arch over the end of the street"""
    st, wl = "#d6c7ae", "#f6dcae"; n = 11
    for s in (-1, 1): k.box((1.05, 3.4, 3.2), (s * 1.18, 0, 1.6), st, bev=.05, mat="stone")
    k.box((1.4, 3.38, .8), (0, 0, 2.8), st, bev=0, mat="stone")
    for i in range(n): a0, a1 = math.pi * i / n, math.pi * (i + 1) / n; k.prism([(.66 * math.cos(a0), .66 * math.sin(a0)), (1.0 * math.cos(a0), 1.0 * math.sin(a0)), (1.0 * math.cos(a1), 1.0 * math.sin(a1)), (.66 * math.cos(a1), .66 * math.sin(a1))], .3, (0, -1.68, 1.75), "#e9dcc2", "stone", j=.08)
    k.box((3.3, 3.3, 6.2), (0, 0, 6.3), wl, bev=.05); [k.box((3.6, 3.6, .22), (0, 0, z), CREAM, bev=.04, mat="stone") for z in (3.25, 6.0, 9.4)]
    for s in (-1, 1): [k.box((.42 if q % 2 else .30, .2, .36), (s * (1.65 - (.18 if q % 2 else .12)), -1.62, 3.6 + q * .41), "#e0cfb0", bev=.03, mat="stone") for q in range(14)]
    with k.at((0, -1.66, 0)):
        window_(k, 0, 4.6, .7, 1.2, False, trim=CREAM, day=DAY, arch=True, shut="#3f8f8a")
        k.lathe([(1.18, 0), (1.18, .10), (1.02, .13)], 28, (0, 0, 7.7), "#c98a3a", "gold", rot=(90, 0, 0)); k.lathe([(1.02, .10), (1.02, .145), (0, .15)], 28, (0, 0, 7.7), "#fff6e0", rot=(90, 0, 0))
        for i in range(12): a = TAU * i / 12; k.box((.07, .03, .20 if i % 3 else .30), (.82 * math.sin(a), -.165, 7.7 + .82 * math.cos(a)), "#3a4a5a", rot=(0, math.degrees(a), 0), bev=0)
        k.beam((0, -.19, 7.7), (.42, -.19, 8.0), .11, .03, "#3a4a5a", bev=0); k.beam((0, -.20, 7.7), (-.28, -.20, 8.42), .08, .03, "#3a4a5a", bev=0)
    for x in (-1, 1):
        for y in (-1, 1): k.box((.42, .42, 1.6), (x * 1.30, y * 1.30, 10.25), CREAM, bev=.03)
    k.lathe([(.55, 0), (.50, .35), (.36, .62), (.0, .70)], 12, (0, 0, 10.0), "#d6a040", "gold"); k.box((3.4, 3.4, .24), (0, 0, 11.1), CREAM, bev=.04)
    k.lathe([(2.62, 0), (1.9, .55), (1.15, 1.5), (.45, 2.7), (.10, 3.6), (.05, 4.2)], 4, (0, 0, 11.2), "#2f8f8c", "tile", a0=.5); k.lathe([(.05, 0), (.16, .12), (0, .26)], 8, (0, 0, 15.2), "#ffcf5a", "gold"); k.beam((0, 0, 15.3), (0, 0, 16.4), .05, .05, "#5a4a4a", bev=0); k.add([(0, 0, 16.4), (1.1, .1, 16.2), (.75, 0, 16.0), (1.1, -.1, 15.75), (0, 0, 15.8)], [(0, 1, 2, -1), (0, 2, 4, -1), (2, 3, 4, -1)], lin("#ef6a50"), "cloth")


def crane(k, c="#f3ad2c"):
    def truss(p, q, w, n):
        p, q = A(p, float), A(q, float); d = (q - p) / np.linalg.norm(q - p); a = np.cross(d, (0, 1, 0)); a /= np.linalg.norm(a); b = np.cross(d, a); cs = [a * u * w / 2 + b * v * w / 2 for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for z in cs: k.beam(p + z, q + z, w * .13, w * .13, c, bev=0, mat="paint")
        for i in range(n):
            t0, t1 = p + (q - p) * i / n, p + (q - p) * (i + 1) / n
            for m in range(4): k.beam(t0 + cs[m], t1 + cs[(m + 1) % 4], w * .08, w * .08, c, bev=0, mat="paint"); k.beam(t1 + cs[m], t1 + cs[(m + 1) % 4], w * .08, w * .08, c, bev=0, mat="paint")
    truss((0, 0, 0), (0, 0, 12.6), .95, 13); truss((-5.4, 0, 13.2), (11.5, 0, 13.2), .8, 22); k.beam((0, 0, 12.8), (0, 0, 15.6), .3, .3, c, mat="paint"); [k.beam((0, 0, 15.5), (x, 0, 13.6), .06, .06, "#4a5560", bev=0) for x in (-4.8, 4.5, 10.4)]
    k.box((1.2, 1.2, 1.3), (.9, -.3, 12.3), "#ef7a4a", bev=.1, mat="paint"); k.box((.9, .05, .7), (.9, -.93, 12.45), "#a9dbe0", bev=0, mat="glass"); k.box((1.8, 1.0, 1.4), (-4.6, 0, 12.4), "#8fa3ac", bev=.08); k.beam((7.4, 0, 12.8), (7.4, 0, 9.4), .05, .05, "#4a5560", bev=0); k.box((1.9, .9, .22), (7.4, 0, 8.6), "#c98a52", bev=.02, mat="wood"); k.box((1.7, .8, .22), (7.4, 0, 8.84), "#d99a5e", bev=.02, mat="wood"); [k.beam((7.4 + s * .8, 0, 8.7), (7.4, 0, 9.5), .04, .04, "#4a5560", bev=0) for s in (-1, 1)]


def world():
    begin(); no = W._n
    heaven([(1.7, "#fff0d2"), (2.5, "#d9f1ea"), (3.4, "#9fdde2"), (4.6, "#5cbdd6"), (6.5, "#2f97c4"), (13, "#1f78b0")], 1.0, (-3.0, 3.2, "#fff3d6", 1.6, .55), [(4.35, 1.1, "#ffffff", "#bfe3ea", .53, .34, 7.4), (2.9, .5, "#ffffff", "#d5edec", .50, .5, 2.1)])
    sun(4.3, 36, -46, "#ffeac4", 2.5); area((9, -14, 8), (3, 4, 1), 620, "#d3f0ea", 9); area((-1, -13, 6), (-5, 5, 1), 260, "#ffe9cc", 6)
    # far away: hills, fields, woods
    land = lambda x, y: -.5 + 7.5 * float(smooth(44, 92, y)) * (1 + .55 * no(x, y, .035, 3)) + 1.2 * no(x, y, .1, 5) * float(smooth(44, 60, y))
    hills(land, lambda c, n: mix(mix(np.tile(lin("#7fb98a"), (len(c), 1)), lin("#b9cf86"), smooth(-.1, .3, fbm(c, .09, 2, 4))), lin("#a5d3cd"), .75 * smooth(46, 90, c[:, 1])), -40, 90, 40, 95, 110, 26)
    alps([(-30, 122, 13, 26), (-8, 118, 10.5, 24), (12, 124, 13.5, 26), (34, 120, 16, 26), (58, 122, 14, 28), (82, 118, 17, 26), (100, 122, 13, 26)], -55, 120, 98, 128, 0, ("#8fc6cc", "#b3d9d6"), None, .6, ("#cfeae4", .5, .6), 5, 260, 30, bite=.30)
    FO = [part(oak, 3.4, 1.35, ("#3f8a7c", "#64a87e", "#a5cb84"), 420, name="far tree", seed=i, size=.30, balls=6) for i in range(2)] + [part(fir, 4.2, 1.0, ("#357a78", "#4f9a86", "#86bf98"), 5, 7, name="far fir")]
    for _ in range(150): y = R.uniform(43, 80); x = R.uniform(-4, 9) * (y + D) / D; (no(x, y, .06, 9) > -.05) and inst(R.choice(FO), (x, y, land(x, y) - .1), R.uniform(0, 360), R.uniform(.7, 1.15))
    # the ground: warm setts, light bands that lead into the street
    make([(-40, -14, -.02), (70, -14, -.02), (70, 48, -.02), (-40, 48, -.02)], [(0, 1, 2, 3)], color="#a58c74", rough=.9)
    k = Kit(11); lines = (-2.62, 4.35, 7.15); band = lambda x, y: np.any([np.abs(x - l) < .19 for l in lines], 0) | (np.abs(y - 1.95) < .17) | (np.abs(y - 9.2) < .2)
    def worn(c, C): n = fbm(c, .45, 2, 4); return mix(C, lin("#f0dcb4"), .45 * smooth(.0, .35, n))
    paving(k, lambda x, y: ~band(x, y), -13, 22, -9, 36, ("#a98f82", "#c79a76", "#dcb380", "#e6c794"), wear=worn, w=.37, d=.26, seed=5, flat=.3, gap=.02, h=.018)
    for l in lines:
        y = -9.0
        while y < 34: L = k.r.uniform(.55, .85) * (1 + max(0, y) * .05); k.box((.34, L - .03, .06), (l, y + L / 2, -.028), "#f3e2c2", bev=.02, mat="stone", j=.06, grad=0); y += L
    for yy in (1.95, 9.2):
        x = -13.0
        while x < 22: L = k.r.uniform(.55, .85); (min(abs(x + L / 2 - l) for l in lines) > .4) and k.box((L - .03, .31, .06), (x + L / 2, yy, -.030), "#f3e2c2", bev=.02, mat="stone", j=.06, grad=0); x += L
    k.done("paving")
    # ------------------------------------------------ houses round the square
    aw = lambda c: (c, CREAM); kw = dict(day=DAY, flowers=PETAL, lit=0, trim=CREAM, box=.6, airy=True)
    H = ((-5.75, 1.5, 76, dict(w=3.1, floors=3, wall="#f2b45e", roof_="#c25a3c", shut="#2f8f8a", base="shop", aw=aw("#2f9a94"), front="gable", timber="#9a6242", jet=.10, doorcol="#2f7d7a")),
         (-5.75, 4.9, 72, dict(w=3.0, floors=3, wall="#ef8f74", roof_="#b8523a", shut="#fbe3b0", base="shop", aw=aw("#e8604a"), front="eave", dormer=1, doorcol="#7a4a34", fh=1.55, balcony=1, n=3)),
         (-4.95, 8.5, 54, dict(w=3.1, floors=4, wall="#f6d38c", roof_="#a94a3c", shut="#4f9a8a", base="arch", front="gable", quoins=True, fh=1.42)),
         (-2.05, 12.3, 18, dict(w=3.3, floors=3, wall="#b5d9c4", roof_="#7f9f9a", shut="#6fada6", base="shop", aw=aw("#e79a4a"), front="gable", timber="#6d7f78", jet=.08, box=.3, doorcol="#5f6f64")),
         (1.95, 13.6, 3, dict(w=4.3, floors=3, wall="#8fc6be", roof_="#6f9ea0", shut="#7ab6ae", base="shop", aw=aw("#4fa59e"), front="eave", dormer=2, n=4, box=0, doorcol="#5f7f78", trim="#b4d8cd")),
         (9.9, 12.0, -14, dict(w=3.3, floors=3, wall="#f4a184", roof_="#b14a38", shut="#2f8f8a", base="shop", aw=aw("#2f9a94"), front="gable", timber="#9a6242", jet=.10, doorcol="#2f6f78")),
         (12.4, 9.0, -32, dict(w=3.4, floors=3, wall="#fbe3b0", roof_="#c25a3c", shut="#e2705a", base="shop", aw=aw("#e8604a"), front="eave", dormer=1, balcony=1, n=3, quoins=True, doorcol="#8a4a38")),
         (13.9, 5.0, -50, dict(w=3.4, floors=4, wall="#7fc4bc", roof_="#b14a38", shut="#f4d08a", base="arch", front="gable", timber="#8a5a40", jet=.08, fh=1.45, doorcol="#c0503c")),
         (12.9, .9, -66, dict(w=3.3, floors=3, wall="#f2b45e", roof_="#c25a3c", shut="#4f9a8a", base="shop", aw=aw("#e79a4a"), front="gable", quoins=True, doorcol="#7a4a34")))
    for i, (x, y, rz, a) in enumerate(H):
        k = Kit(20 + i)
        with k.at((x, y, 0), rz): casa(k, seed=40 + i, **{**kw, **a})
        k.done(f"house{i}")
    # the street behind: both sides, then roofs behind roofs
    TW = [part(casa, 3.0, 3.0, f, w_, r_, front=fr, shut=sh, far=True, seed=i, name="far house", dormer=1 if fr == "eave" else 0, base="shop" if a else "door", aw=a, timber=t, **kw) for i, (f, w_, r_, fr, sh, a, t) in enumerate((
        (3, "#f7c98a", "#c2674a", "gable", "#4f9a8a", aw("#e8604a"), "#a5765a"), (4, "#f2a58c", "#b8604a", "eave", "#e9f2e4", None, None), (3, "#a5d6cc", "#c2674a", "gable", "#e08a5a", aw("#e79a4a"), None), (3, "#fbe8c0", "#b8604a", "eave", "#5faaa2", aw("#2f9a94"), None), (4, "#c9dcc0", "#c2674a", "gable", "#d9705a", None, "#a5765a")))]
    for i, (x, y, rz, s) in enumerate(((2.75, 18.0, 84, 1.0), (3.05, 21.4, 82, 1.0), (3.5, 24.8, 80, 1.02), (4.2, 28.3, 77, 1.05), (5.2, 32.0, 72, 1.1), (10.5, 16.2, -84, 1.0), (11.0, 19.6, -80, 1.0), (11.8, 23.0, -78, 1.02), (12.8, 26.6, -75, 1.05), (14.0, 30.4, -74, 1.1),
                                       (-6.8, 16.5, 20, 1.1), (-3.2, 18.5, 6, 1.1), (14.6, 17.5, -20, 1.1), (18.6, 15.0, -30, 1.1), (17.8, 22, -12, 1.15), (22.8, 20, -24, 1.15), (22, 27.5, -10, 1.2), (28, 26, -20, 1.2), (27, 34, -8, 1.3), (34.5, 33, -14, 1.3), (17.5, 33, -6, 1.25), (-9.5, 26, 12, 1.25), (-3.5, 27.5, 4, 1.25), (-12.5, 36, 8, 1.4), (.2, 37, 0, 1.4), (19.5, 41, -4, 1.4), (31, 42, -8, 1.4), (40, 40, -14, 1.4))): inst(TW[(i * 2 + i // 5) % 5], (x, y, 0), rz, s)
    k = Kit(60)
    with k.at((10.7, 38.5, 0), -4, 1.0): tower(k)
    with k.at((24.5, 40, 0), 6, 1.08): crane(k)
    k.done("tower")
    # ------------------------------------------------ signs of the workshops
    k = Kit(50)
    for (hx, hy, rz, fx, z), name, s, c in (((-5.75, 1.5, 76, 1.2, 2.75), "scissors", .56, "#fbeed6"), ((-5.75, 4.9, 72, 1.15, 2.75), "chefhat", .60, "#2f8f8a"), ((-4.95, 8.5, 54, 1.25, 2.6), "hammer", .60, "#fbeed6"), ((9.9, 12.0, -14, -1.35, 2.75), "palette", .66, "#fbeed6"), ((12.4, 9.0, -32, -1.4, 2.75), "camera", .62, "#2f8f8a"), ((13.9, 5.0, -50, -1.4, 2.6), "firehat", .62, "#fbeed6"), ((12.9, .9, -66, -1.3, 2.7), "stetho", .60, "#2f7d7a")):
        a = math.radians(rz); P = lambda x, y: (hx + x * math.cos(a) - y * math.sin(a), hy + x * math.sin(a) + y * math.cos(a)); side = 1 if rz > 0 else -1
        with k.at((hx, hy, 0), rz):
            with k.at((fx, -1.55, 0)): bracket(k, z, 1.0); k.lathe([(.44, -.04), (.46, 0), (.44, .04)], 16, (0, -.60, z - .54), c, "wood", rot=(0, 90, 0)); k.lathe([(.47, -.025), (.49, 0), (.47, .025)], 16, (0, -.60, z - .54), "#8a5a3a", "wood", rot=(0, 90, 0)); [k.beam((0, -.60 + q * .2, z), (0, -.60 + q * .2, z - .14), .018, .018, "#3a3440", bev=0, out=(1, 0, 0)) for q in (-1, 1)]
        o = item(name); h_ = float(coords(o)[:, 2].max()); x, y = P(fx - .10 * side, -2.15); inst(o, (x, y, z - .54 - h_ * s / 2), rz - 90 * side, (s, s * .45, s))
    # ------------------------------------------------ stalls, crates, barrels, trees
    for x, y, rz, w_, c, g in ((-2.75, 7.3, 24, 2.3, ("#ef7a5c", CREAM), "fruit"), (6.25, 8.3, -10, 2.3, ("#f0a83e", CREAM), "pots"), (9.6, 7.2, -26, 2.4, ("#3fa39c", CREAM), "flowers")):
        with k.at((x, y, 0), rz): stall(k, w_, c, g)
    for p, rz, s, c, *b in (((-3.72, 2.9, 0), 20, 1.0, "#cf9a5c", 1.2, .96, .75), ((-2.12, 2.5, 0), -8, 1.0, "#cf9a5c", .9, .72, .56), ((4.45, 4.3, 0), -18, 1.0, "#cf9a5c", 1.0, .8, .6), ((4.6, 4.25, .62), 8, .8, "#d9a868", 1.0, .8, .6), ((10.6, 4.2, 0), 10, 1.1, "#cf9a5c", 1.1, .9, .7)): crate_(k, p, rz, s, c, *b)
    for x, y, s in ((-4.05, 3.9, 1.05), (3.75, 4.9, 1.0), (10.9, 5.4, 1.1), (11.5, 4.9, 1.0)): barrel(k, (x, y, 0), s, "#a8683c")
    with k.at((1.97, 3.0, 0), -3):                                                         # workbench
        for i in range(4): k.box((1.62, .15, .07), (0, -.235 + i * .157, .60), "#dba765", mat="wood", bev=.012, j=.07)
        for s in (-1, 1): k.box((.08, .58, .09), (s * .60, 0, .52), "#a86f42", mat="wood"); [k.beam((s * .62, t * .22, .5), (s * .66, t * .30, 0), .09, .09, "#a86f42") for t in (-1, 1)]; k.box((.06, .50, .07), (s * .64, 0, .20), "#a86f42", mat="wood")
        k.box((1.3, .07, .09), (0, .1, .20), "#a86f42", mat="wood")
    for x, y, rz, L in ((3.55, 6.9, 78, 1.0), (-3.9, 1.0, 82, .9)):                       # long boards on trestles
        with k.at((x, y, 0), rz): [k.box((2.0 * L, .20, .05), (.04 * (i % 3), -.12 + .22 * (i % 2), .50 + .055 * (i // 2)), "#e2b577", mat="wood", bev=.008, j=.12, rot=(0, 0, k.r.uniform(-2, 2))) for i in range(6)]; [k.beam((s * .7 * L, -.05 + t * .28, 0), (s * .7 * L, t * .03, .49), .07, .07, "#a86f42") for s in (-1, 1) for t in (-1, 1)]
    for x, y, s in ((-3.6, -.1, 1.15), (-3.6, 6.3, 1.0), (4.35, 9.9, 1.0), (7.5, 10.2, 1.05), (10.0, 1.6, 1.25), (.1, 11.3, .9), (3.9, 11.4, .9)): tub(k, (x, y, 0), s, PETAL, ("#2f7a4a", "#5aa84a", "#b5d85f"), "#cf6f4c")
    for x, y in ((3.75, 1.6), (4.7, 1.0), (9.2, 1.0)):                                     # cones
        k.box((.44, .44, .05), (x, y, .025), "#f0783a", bev=.015, mat="paint"); [k.lathe([(.17 - .13 * a, .05 + .56 * a), (.17 - .13 * b, .05 + .56 * b)], 14, (x, y, 0), c, "paint", True) for a, b, c in ((0, .32, "#f0783a"), (.32, .6, "#fff4e2"), (.6, 1.0, "#f0783a"))]
    k.done("market")
    inst(engine(), (8.3, 4.2, 0), 14, 1.2)
    TR = [part(oak, h, r, ("#2f7a5a", "#4f9f52", "#9ccb52", "#e2ea84"), n, name="lime", seed=i, size=.13) for i, (h, r, n) in enumerate(((4.2, 1.5, 3000), (3.6, 1.25, 2400)))]
    for x, y, s in ((-9.6, -10.4, 1.7), (-12.4, -9.0, 1.7), (11.7, 6.9, 1.1), (4.0, 15.6, .8), (-3.3, 10.4, .85), (7.75, 14.3, .75)): inst(TR[int(y) % 2], (x, y, 0), x * 50, s)
    lp = item("lamp")
    for x, y, s in ((-3.55, 4.3, 2.7), (4.75, 6.7, 2.7), (10.4, 3.0, 2.8), (4.55, 15.2, 2.6)): inst(lp, (x, y, 0), 0, s)
    for m in bpy.data.materials:                                                           # lamps are out by day
        if m.name.startswith("m_r10_m0_e220"): m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .10
    # little flags, washing over the street
    k = Kit(70); fl = ("#ef6a50", "#fbd35a", "#2f9a94", "#fff4e2", "#f59a4a")
    for a, b, sg, n in (((-4.2, 3.0, 5.7), (10.6, 9.0, 6.6), .30, 44), ((10.6, 9.0, 6.6), (11.2, 1.0, 5.2), .4, 20), ((4.1, 14.8, 5.2), (7.6, 12.6, 5.0), .25, 12), ((4.4, 21, 5.2), (8.9, 20, 5.2), .3, 12)): garland(k, a, b, sg, n, "flags", fl, 1.0, "#fff4e2")
    garland(k, (4.5, 17.2, 3.9), (8.3, 17.0, 3.9), .14, 0, "flags", fl, 1.0, "#fff4e2")
    for i, (w_, h_, c) in enumerate(((.55, .7, "#fff4e2"), (.4, .5, "#8fd0c8"), (.6, .62, "#fff4e2"), (.42, .55, "#f2a07c"), (.5, .7, "#fbe0a0"))):
        x = 4.9 + i * .68; k.sheet(lambda u, v: (x + w_ * (u - .5), 17.1 + .05 * math.sin(u * 7 + i) * v, 3.86 - .55 * (1 - ((x - 6.4) / 1.9) ** 2) * .22 - h_ * v), 6, 3, c, "cloth", True)
    k.done("flags")
    # in front: a hanging basket at the left, leaves at the right, both out of the sun
    k = Kit(80); bx, by = -3.02, -.7; k.tube([(-5, by, 5.25), (bx, by, 5.02)], .03, "#33404a", 6, "metal"); [k.beam((bx + math.cos(a) * .30, by + math.sin(a) * .30, 4.35), (bx, by, 5.0), .015, .015, "#33404a", bev=0) for a in (0, 2.1, 4.2)]
    k.lathe([(0, 3.98), (.24, 4.08), (.34, 4.34)], 14, (bx, by, 0), "#7a5238", "wood"); leaves(k, [((bx + .22 * math.cos(a), by + .22 * math.sin(a), 4.42 - .10 * (i % 2)), (.24, .24, .22)) for i, a in enumerate(np.arange(6) * TAU / 6)] + [((bx + .30, by - .1, 4.05), (.12, .12, .26)), ((bx - .1, by - .32, 4.0), (.12, .12, .28))], 900, ("#1f5a4a", "#3f8a4a", "#8fbf52"), .085, drop=.5)
    r = k.r; blooms(k, [(bx + .46 * math.cos(a) * q, by + .46 * math.sin(a) * q, 4.46 + .22 * (1 - q) + r.uniform(-.16, .10)) for a, q in ((r.uniform(0, TAU), r.uniform(.5, 1.05)) for _ in range(110))], PETAL, .065, up=(0, -.8, .6))
    dk = ("#17504a", "#2f7a52", "#7fb04a", "#d2dc72"); k.tube([(9.3, -.6, -.1), (9.2, -.6, 2.0), (9.0, -.6, 3.6), (9.3, -.6, 5.5)], [.24, .18, .15, .1], "#5a463c", 8, smooth=False, sub=3); k.tube([(9.0, -.6, 3.6), (8.2, -.7, 4.5), (7.3, -.8, 4.85), (6.6, -.8, 4.8)], [.09, .06, .04, .02], "#5a463c", 6, sub=4)
    leaves(k, [((8.7, -.6, 5.0), (.8, .5, .45)), ((7.9, -.7, 5.05), (.6, .4, .32)), ((7.2, -.8, 4.95), (.42, .3, .22)), ((6.7, -.8, 4.88), (.28, .22, .16)), ((8.3, -.7, 4.5), (.45, .3, .25))], 2000, dk, .13, core=.72, drop=.6); k.done("frame")
    q = Kit(90); P = [(R.uniform(-4.5, 12), R.uniform(-8, 12), 0) for _ in range(420)]; P = [p for p in P if clearing(p[0], p[1], 3.2, 4.4) > .6 and (p[0] < -3.3 or p[0] > 7.6 or p[1] > 8)]; grass(q, P, ("#4f8f4a", "#b9d96a"), .15, .016, 7); q.done("grass")
    return dict(fog=("#cdeee8", 27, .011, .50), ev=-.10)
