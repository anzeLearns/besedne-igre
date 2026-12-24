"""Drzava: islands in the sky with landmarks of many countries. A meadow at the edge, rope bridges and waterfalls,
islands in three tiers, balloons and birds over a sea of clouds at sunset.  Rendered by worlds.py as "drzava"."""
from town import *

ROCK = ("#477a94", "#b4d2c8"); GRASS = ("#2c8276", "#5fb58a", "#b4dc8c"); CREAM = "#fff0dc"


def isle_(k, seed, r=1.0, deep=1.75, far=False):
    """floating island: grass with a ragged edge on a hanging rock; its top is at z = .09 r"""
    g = np.random.default_rng(seed); n = 22 if far else 34; ph = g.uniform(0, TAU, 4); rad = lambda a: 1 + .07 * math.sin(2 * a + ph[0]) + .05 * math.sin(3 * a + ph[1]) + .035 * math.sin(7 * a + ph[2]); A_ = [TAU * i / n for i in range(n)]
    P = [(.96, -.05), (.93, -.20), (.80, -.42), (.60, -.72), (.47, -1.0), (.28, -1.30), (.12, -1.55), (.0, -1.75)]; V = []; m = len(P); tip = g.uniform(-.16, .16, 2)
    for j, (q, z) in enumerate(P):
        for i, a in enumerate(A_):
            a2 = a + .5 * (j % 2) * TAU / n; rib = 1 + (.16 * abs(math.sin(a2 * 3.5 + ph[3])) - .06 + .10 * noise.noise(Vector((math.cos(a2) * 2.2 + seed, math.sin(a2) * 2.2, z * 2.6)))) * min(1, j * .7) + g.uniform(-.035, .035); f = (z / -1.75) ** 1.3
            V.append((r * (q * rad(a2) * rib * math.cos(a2) + tip[0] * f), r * (q * rad(a2) * rib * math.sin(a2) + tip[1] * f), r * z * deep / 1.75 * (1 + (.10 * math.sin(a2 * 3.5 + ph[3]) + g.uniform(-.05, .05)) * min(1, j * .4))))
    V = A(V); F = []
    for j in range(m - 1):
        for i in range(n): a, b, c, d = j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i; F += [(a, c, b, -1), (a, d, c, -1)] if j % 2 == 0 else [(a, d, b, -1), (b, d, c, -1)]
    F = A(F); a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; nn = np.cross(b - a, c - a); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9; ce = (a + b + c) / 3 / r; f = len(F)
    t = np.clip(.52 + .30 * nn[:, 2] + .30 * np.sin(ce[:, 2] * 15 + 1.6 * np.sin(ce[:, 0] * 3 + seed)) * .8 + g.normal(0, .12, f), 0, 1); k.add(V, F, mix(np.tile(lin(ROCK[0]), (f, 1)), lin(ROCK[1]), t) * g.uniform(.9, 1.1, (f, 1)), "rock")
    # grass: top with soft bumps, a skirt with teeth
    R_ = [(0, .10), (.35, .11), (.68, .10), (.90, .07), (1.0, .01)]; V = [(r * q * rad(a) * math.cos(a), r * q * rad(a) * math.sin(a), r * (z + .012 * noise.noise(Vector((q * math.cos(a) * 4, q * math.sin(a) * 4, seed))))) for q, z in R_[1:] for a in A_] + [(0, 0, r * .10)]; F = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(3) for i in range(n)] + [(len(V) - 1, i, (i + 1) % n, -1) for i in range(n)]
    gc = [lin(x) for x in GRASS]; C = A([gc[1] * (1 - u) + gc[2] * u for u in g.uniform(0, .75, len(F))]); k.add(V, F, C, "leaf"); V = []; F = []; C = []; m = n * 3
    for i in range(m):
        a0, a1 = TAU * i / m, TAU * (i + 1) / m; am = (a0 + a1) / 2; dz = g.uniform(.10, .34) if i % 2 else g.uniform(.06, .16); e = lambda a, q, z: (r * q * rad(a) * math.cos(a), r * q * rad(a) * math.sin(a), r * z); s = len(V); V += [e(a0, 1.0, .012), e(a1, 1.0, .012), e(a1, 1.02, -.05), e(am, 1.0, -.05 - dz), e(a0, 1.02, -.05)]; F += [(s, s + 4, s + 2, s + 1), (s + 4, s + 3, s + 2, -1)]; u = g.uniform(0, 1); c = gc[0] * (1 - u) + gc[1] * u; C += [[c * 1.1] * 4, [c * .9, c * .55, c * .9, c * .9]]
    k.add(V, F, A(C), "leaf")
    if not far:
        for i in range(7): a = g.uniform(0, TAU); q = g.uniform(.5, 1.0); k.tube([(r * rad(a) * .98 * math.cos(a), r * rad(a) * .98 * math.sin(a), -.02 * r), (r * rad(a) * 1.0 * math.cos(a), r * rad(a) * 1.0 * math.sin(a), -.3 * q * r), (r * .93 * math.cos(a + .06), r * .93 * math.sin(a + .06), -.75 * q * r)], [.018 * r, .012 * r, .004 * r], GRASS[0], 5, "leaf", sub=3)


def hazy_isle(k, seed):
    isle_(k, seed, 1.0, 1.75, True); k.p = [(V, F, C * .6 + lin("#e9c3c4") * .4, M, S) for V, F, C, M, S in k.p]


def isle(seed):
    """the island that spots.py puts under the small landmarks"""
    k = Kit(seed + 1); isle_(k, seed, 1.0); return k.done("isle", False)


def fall(k, p, a, w, h, r=.18):
    """waterfall over the edge at p, outwards in the direction a (degrees), h deep"""
    g = np.random.default_rng(int(abs(p[0]) * 97)); c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); m = 9; T = np.linspace(0, 1, 12)
    for i in range(m):
        u0, u1 = (i / m - .5) * w, ((i + 1) / m - .5) * w; e = g.uniform(.72, 1.0); V = []
        for t in T: sp = 1 + .35 * t; o = -.25 * w * (1 - min(1, t * 9)) + r * min(1, t * 9) ** .5 + .25 * r * t; V += [(p[0] + c * o - s * u * sp, p[1] + s * o + c * u * sp, p[2] - h * e * max(0, t - .06) ** 1.15 + .012 * w * math.sin(i * 2.4)) for u in (u0, u1)]
        q = g.uniform(0, 1); C = A([(lin("#8fd6dc") * (1 - q) + lin("#eafbf6") * q) * (1 - t) + lin("#ffe6dc") * t for t in T[:-1]]); k.add(V, [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(11)], C, "fall")
    k.add([(p[0] - c * r * 2.2 - s * u, p[1] - s * r * 2.2 + c * u, p[2] + .02) for u in (-w / 2, w / 2)] + [(p[0] - s * u, p[1] + c * u, p[2] + .02) for u in (w / 2, -w / 2)], [(0, 1, 2, 3)], lin("#7fcbd6"), "glass")


def ropebridge(k, a, b, sag=.5, w=.8, wood="#b98a5e", rope="#e8d0a4"):
    a, b = A(a, float), A(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; s = np.cross(d, (0, 0, 1)); s /= np.linalg.norm(s); P = lambda t, u=0, z=0: a + (b - a) * t + s * u + A((0, 0, z - 4 * sag * t * (1 - t))); n = int(L / .24)
    for i in range(n): t = (i + .5) / n; q = P(t + .01) - P(t - .01); k.beam(P(t, -w / 2), P(t, w / 2), .19, .05, wood, out=tuple(np.cross(s, q)), j=.14, bev=.01)
    for u in (-1, 1):
        k.tube([P(t, u * w / 2, .52 + .10 * abs(2 * t - 1)) for t in np.linspace(0, 1, 17)], .024, rope, 5, "cloth"); k.tube([P(t, u * w / 2, .02) for t in np.linspace(0, 1, 17)], .022, rope, 5, "cloth")
        for t in np.linspace(.05, .95, max(5, int(L / .7))): k.tube([P(t, u * w / 2, 0), P(t, u * w / 2, .53 + .10 * abs(2 * t - 1))], .012, rope, 4, "cloth")
        for t in (0, 1): p = P(t, u * (w / 2 + .03)); k.lathe([(.075, -.2), (.065, .80), (.09, .82), (.08, .92), (0, .96)], 7, p, "#9a6a45", "wood")


# ---------------------------------------------------------------- landmarks, about one unit tall, on z = 0
def temple(k):
    m = "#fff0dc"; [k.box((1.5 - i * .08, .95 - i * .08, .05), (0, 0, .025 + i * .05), m, bev=.008, mat="stone") for i in range(3)]; col = lambda x, y: (k.lathe([(.052, 0), (.050, .03), (.044, .05), (.038, .46), (.056, .50)], 10, (x, y, .15), m, "stone", j=.05), k.box((.13, .13, .03), (x, y, .665), m, bev=.005, mat="stone"))
    for i in range(6): [col(-.60 + i * .24, y) for y in (-.35, .35)]
    for i in range(1, 3): [col(x, -.35 + i * .233) for x in (-.60, .60)]
    k.box((.95, .45, .5), (0, 0, .40), "#d9b9a4", bev=0); k.box((1.40, .88, .09), (0, 0, .725), m, bev=.008, mat="stone"); k.box((1.46, .94, .035), (0, 0, .785), m, bev=.006, mat="stone"); k.prism([(-.73, 0), (.73, 0), (0, .22)], .90, (0, 0, .80), m, "stone"); k.prism([(-.55, .03), (.55, .03), (0, .185)], .02, (0, -.455, .80), "#79b7b4")


def onion(k, x, y, z, r, c, c2=None, n=12):
    P = [(.62, 0), (.60, .10), (.92, .34), (1.0, .60), (.84, .92), (.48, 1.22), (.18, 1.48), (.05, 1.75), (0, 1.80)]; k.lathe([(a * r, b * r) for a, b in P], n, (x, y, z), c, "paint", by=None if c2 is None else (lambda q, i: shade((c, c2)[(i + q) % 2], 1))); k.tube([(x, y, z + 1.75 * r), (x, y, z + 2.25 * r)], .06 * r, "#ffd36b", 5, "gold")


def taj(k):
    m = "#fff1e2"; k.box((1.7, 1.7, .12), (0, 0, .06), m, bev=.015, mat="stone"); k.box((.86, .86, .46), (0, 0, .35), m, bev=.05, mat="stone"); k.lathe([(.25, 0), (.25, .12)], 16, (0, 0, .58), m, "stone"); onion(k, 0, 0, .68, .30, m, n=18)
    for s in range(4):
        with k.at((0, 0, .12), 90 * s):
            k.box((.36, .06, .50), (0, -.43, .25), m, bev=.01, mat="stone"); arch = lambda w, h: [(w, 0), (w, h * .62)] + [(w * math.cos(a), h * (.62 + .38 * math.sin(a) ** .8)) for a in np.linspace(.3, math.pi - .3, 7)] + [(-w, h * .62), (-w, 0)]; k.prism(arch(.12, .40), .03, (0, -.455, .0), "#8fb0bd"); [k.prism(arch(.055, q), .03, (x, -.425, z), "#8fb0bd") for x in (-.28, .28) for q, z in ((.17, .02), (.17, .24))]
            k.lathe([(.055, 0), (.045, .75), (.065, .76), (.06, .80), (.045, .82), (.045, .90)], 9, (-.76, -.76, -.02), m, "stone"); onion(k, -.76, -.76, .86, .06, m); k.lathe([(.08, 0), (.08, .09)], 8, (-.29, -.29, .46), m, "stone"); onion(k, -.29, -.29, .54, .095, m)


def domes(k):
    """church with many onion domes"""
    r_, w = "#cf6a55", "#fff0dc"; k.box((.9, .8, .16), (0, 0, .08), w, bev=.01, mat="stone")
    for x, y, r, h, c, d in ((0, 0, .17, .82, "#f0b84a", "#f7d27a"), (-.33, -.22, .12, .46, "#3f9aa8", "#fff0dc"), (.33, -.22, .12, .50, "#4a9a6a", "#f0c85a"), (-.33, .24, .12, .52, "#d9604c", "#fff0dc"), (.33, .24, .12, .46, "#4a78b8", "#fff0dc"), (0, -.36, .11, .36, "#e08a4a", "#3f9aa8")):
        k.lathe([(r, 0), (r, h * .5), (r * 1.10, h * .52), (r * 1.10, h * .56), (r * .86, h * .60), (r * .82, h)], 8, (x, y, .12), r_, a0=.5, by=lambda q, i: w if q in (1, 2, 3) else r_, mat="wall"); [k.prism([(-.028, 0), (.028, 0), (.028, .10), (0, .14), (-.028, .10)], .02, (x + dx, y - r * .95, .12 + h * .22), w) for dx in ((0,) if r < .15 else (-.05, .05))]; onion(k, x, y, .12 + h, r * 1.12, c, d)


def pisa(k):
    m = "#fff2e0"
    with k.at((0, 0, 0), 0, 1, 0, 9):
        k.lathe([(.23, 0), (.23, .16), (.25, .17), (.25, .19)], 16, col=m, mat="stone")
        for q in range(6):
            z = .19 + q * .115; k.lathe([(.165, z), (.165, z + .10)], 14, col="#b9a8b0"); k.lathe([(.235, z + .095), (.245, z + .115)], 18, col=m, mat="stone"); [k.lathe([(.016, 0), (.016, .095)], 5, (.215 * math.cos(a), .215 * math.sin(a), z), m, "stone") for a in np.arange(14) * TAU / 14]
        k.lathe([(.15, .88), (.15, 1.0), (.17, 1.01), (.17, 1.03)], 14, col=m, mat="stone")


def opera(k):
    k.box((1.6, .8, .12), (0, 0, .06), "#e8cdb8", bev=.02, mat="stone")
    def shell(x, y, s, rz):
        with k.at((x, y, .12), rz, s): k.sheet(lambda u, v: ((1 - v) * .62 * (1 - .2 * abs(2 * u - 1)) - .10, (2 * u - 1) * .30 * math.sin(math.pi * (.06 + .47 * (v + .0))) ** .8 * (1.0 - .9 * (1 - v) ** 3), .74 * math.sin(v * math.pi / 2) ** .85 * (1 - (2 * u - 1) ** 2 * .96)), 10, 9, lambda c, n: mix(np.tile(lin("#fff6ea"), (len(c), 1)), lin("#e9d3cf"), (np.arange(len(c)) % 2) * .5), "paint"); k.prism([(-.26, 0), (.26, 0), (.14, .42), (0, .62), (-.14, .42)], .02, (-.02, 0, 0), "#4a7f92", "glass", rot=(0, 0, -90))
    for x, y, s, rz in ((-.42, -.16, .72, 8), (-.05, -.16, .95, 8), (.40, -.16, .62, 188), (-.30, .20, .60, 14), (.05, .20, .80, 14), (.50, .20, .55, 190)): shell(x, y, s, rz)


def moai(k):
    k.box((1.5, .42, .10), (0, 0, .05), "#8a93a0", bev=.03, mat="stone")
    for x, s in ((-.48, .86), (0, 1.0), (.47, .92)):
        with k.at((x, 0, .10), 0, s):
            c = "#a3a0ae"; k.box((.30, .24, .34), (0, .02, .17), c, bev=.05, mat="rock"); k.box((.27, .25, .50), (0, 0, .57), c, bev=.05, mat="rock"); k.box((.29, .10, .07), (0, -.12, .70), c, bev=.02, mat="rock"); k.prism([(-.035, .22), (.035, .22), (.06, 0), (-.06, 0)], .12, (0, -.16, .48), c, "rock"); k.box((.15, .06, .035), (0, -.125, .42), "#6f6d80", bev=.01, mat="rock"); [k.box((.08, .02, .05), (e * .075, -.125, .64), "#5a5870", bev=.01, mat="rock") for e in (-1, 1)]; [k.box((.03, .10, .26), (e * .15, .01, .56), c, bev=.01, mat="rock") for e in (-1, 1)]


def steps(k):
    """stepped pyramid with a temple on top"""
    c = "#e6cf9e"; [k.box((1.3 - i * .15, 1.3 - i * .15, .10), (0, 0, .05 + i * .10), c, bev=.012, mat="stone", j=.06) for i in range(7)]; k.box((.34, .30, .18), (0, 0, .79), c, bev=.01, mat="stone"); k.box((.38, .34, .04), (0, 0, .90), shade(c, 1.1), bev=.008, mat="stone"); k.box((.10, .02, .12), (0, -.155, .76), "#5a4a50", bev=0)
    for s in range(4):
        with k.at((0, 0, 0), 90 * s): [k.box((.24, .055, .05), (0, -.68 + i * .0375, .025 + i * .05), shade(c, .9), bev=0, mat="stone") for i in range(14)]; [k.beam((x, -.72, .02), (x, -.18, .74), .05, .06, c, bev=.0, out=(0, -1, 1), mat="stone") for x in (-.15, .15)]


def pagoda(k):
    k.box((.62, .62, .08), (0, 0, .04), "#d9cdb8", bev=.01, mat="stone")
    for q in range(4):
        s = 1 - q * .17; z = .08 + q * .235; w = .36 * s; k.box((w, w, .17), (0, 0, z + .085), "#fff0dc", bev=0); [k.box((.028, .028, .17), (a * w / 2, b * w / 2, z + .085), "#c2503f", bev=0, mat="paint") for a in (-1, 0, 1) for b in (-1, 1)]; k.box((w * .22, .02, .11), (0, -w / 2 - .005, z + .06), "#7a3f3a", bev=0)
        R0 = .36 * s; n = 16; P = lambda i, t: ((lambda a, r, up: (r * _sq(math.cos(a), a), r * _sq(math.sin(a), a), z + .17 + .10 * (1 - t) ** 1.5 + up))(TAU * i / n, R0 * (.42 + .58 * t) * 1.18, .045 * t * abs(math.sin(2 * TAU * i / n / 1.0)) ** 3)); V = [P(i, t) for t in (0, .5, 1) for i in range(n)]; F = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(2) for i in range(n)]; k.add(V, F, A([lin("#3f8a92") * (1.0 if i % 2 else .82) for j in range(2) for i in range(n)]), "tile"); k.add([(x, y, zz - .012) for x, y, zz in V], [f[::-1] for f in F], lin("#a8463a"), "wood")
    k.lathe([(.05, 1.09), (.02, 1.16), (.035, 1.20), (.012, 1.24), (.0, 1.40)], 8, col="#ffd36b", mat="gold")


def _sq(v, a): return v / max(abs(math.cos(a)), abs(math.sin(a))) ** .75


# ---------------------------------------------------------------- the edge of the meadow
def suitcase(k, w, d, h, c, loc, rz, dots=("#ffd98a", "#7fd0cc", "#fff0dc")):
    with k.at(loc, rz):
        k.box((w, d, h), (0, 0, h / 2), c, bev=.05, mat="wood", hi=.25); dk = "#6a4532"; k.box((w + .01, d + .02, .03), (0, 0, h * .60), shade(c, .6), bev=0, mat="wood")
        for x in (-w * .29, w * .29): k.box((.10, d + .03, h + .03), (x, 0, h / 2), dk, bev=.012, mat="wood"); k.box((.12, .03, .13), (x, -d / 2 - .02, h * .60), "#ffd07a", bev=.012, mat="gold"); k.box((.055, .035, .06), (x, -d / 2 - .025, h * .60), dk, bev=0, mat="wood")
        for x in (-1, 1):
            for z in (0, 1): k.box((.15, .12, .15), (x * (w / 2 - .055), -d / 2 + .04, z * h + (.055 if z == 0 else -.055)), dk, bev=.025, mat="wood")
        k.tube([(-.17, 0, h), (-.14, 0, h + .12), (.14, 0, h + .12), (.17, 0, h)], .028, dk, 7, sub=3)
        for (x, z), q in zip(((-.02, .30), (.06, .80), (-.42, .32)), dots): k.lathe([(.085, 0), (.085, .008)], 12, (x * w, -d / 2 - .001, z * h), q, "cloth", rot=(90, 0, 0)); k.lathe([(.055, 0), (.055, .010)], 5, (x * w, -d / 2 - .001, z * h), shade(q, .7), "cloth", rot=(90, 0, 0))


def signpost(k, x, y):
    k.lathe([(.10, -.2), (.085, 1.4), (.075, 2.95), (.11, 2.98), (.0, 3.14)], 8, (x, y, 0), "#a9764c", "wood"); [k.lathe([(.12, z), (.12, z + .06)], 8, (x, y, 0), "#7a5238", "wood") for z in (.02, 1.36)]
    for z, r, c, s in ((2.60, 8, "#f6c765", 1), (2.14, -10, "#ec8a72", -1), (1.68, 5, "#6fc2bb", 1)):
        with k.at((x + .16 * s, y - .10, z), r + (180 if s < 0 else 0), 1, 0, k.r.uniform(-3, 3)): k.prism([(-.60, -.17), (.48, -.16), (.74, 0), (.48, .17), (-.60, .15), (-.55, 0)], .07, (0, 0, 0), c, "wood"); [k.box((.9, .08, .012), (-.02, 0, zz), shade(c, .72), bev=0, mat="wood") for zz in (-.05, .06)]; [k.lathe([(.018, -.05), (.018, .05)], 6, (q, 0, 0), "#5a4a50", "metal", rot=(90, 0, 0)) for q in (-.22, -.10)]


def puffs(x0, x1, y0, y1, nx, ny, z0):
    """sea of clouds: round heads of two sizes, warm on top, rose and violet between"""
    ys = y0 + (y1 - y0) * np.linspace(0, 1, ny + 1) ** 1.7; V = []; q = []
    for y in ys:
        f = (y + D) / D; s = 1.5 + .030 * y
        for u in np.linspace(0, 1, nx + 1):
            x = (x0 + (x1 - x0) * u) * f; h = 0.
            for m, w in ((1, .85), (2.1, .50), (4.6, .22)): d = noise.voronoi(Vector((x / s / 1.7 * m + .3 * noise.noise(Vector((x / s, y / s, 1))), y / s / 1.7 * m, m * 3.0)))[0][0]; h += w * math.sqrt(max(0, 1 - (d / .92) ** 2))
            b = noise.fractal(Vector((x / s / 7, y / s / 7, 5)), 1, 2, 3); V.append((x, y, z0 + s * (.95 * h + 1.3 * b) - .010 * y)); q.append(h / 1.45 + .30 * b)
    w = nx + 1; o = make(V, [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(ny) for i in range(nx)], rough=1); q = A(q); c = mix(mix(np.tile(lin("#a58ccb"), (len(q), 1)), lin("#f2b0b8"), smooth(.05, .42, q)), lin("#fff2e2"), smooth(.38, .85, q)); at = o.data.color_attributes["Col"]; k = np.ones((len(q), 4), np.float32); k[:, :3] = c
    if len(at.data) == len(q): at.data.foreach_set("color", k.ravel())
    return o


def world():
    begin(); no = W._n; MATS["fall"] = dict(rough=.5, emit=.22)
    heaven([(1.5, "#ffe3b8"), (2.3, "#ffcda4"), (3.0, "#fdae9c"), (3.9, "#e58fa8"), (4.9, "#a883c0"), (6.4, "#6f7fc6"), (13, "#4d64b4")], .95, (-2.12, 2.95, "#fff0c4", 1.1, .85), [(3.6, .7, "#ffe2c8", "#d98fae", .50, .30, 2.2), (4.7, .6, "#ffd0c0", "#a982bd", .49, .26, 8.1)])
    sun(5.4, 19, -112, "#ffb878", 3); area((-6, -14, 9), (1, 3, 1), 560, "#c9dcff", 9); area((10, -12, 8), (5, 6, 1), 420, "#ffd9d0", 8)
    # ------------------------------------------------ clouds below and far away
    puffs(-4.4, 9.4, 9.5, 230, 460, 260, -6.2)
    C = [cloud(i, "#fff1e2", "#e3a0b6", 18, .5) for i in range(4)]
    for sx, y, sz, s in ((-3.0, 70, 1.55, 6.5), (-1.7, 95, 1.75, 6), (.6, 110, 1.75, 7), (2.4, 85, 1.65, 5.5), (4.0, 100, 1.85, 8), (6.0, 80, 1.65, 7), (7.8, 95, 1.9, 9), (3.3, 46, 1.15, 3.2), (6.8, 40, 1.0, 3.4), (-2.9, 38, 1.05, 3.0), (5.0, 60, 3.55, 2.6), (7.6, 52, 3.0, 2.6), (-3.2, 60, 3.7, 2.4), (2.55, 24, .72, 1.3), (4.5, 27, .85, 1.6)): inst(C[int(y) % 4], (X(sx, y), y, Z(sz, y)), 180 * (int(y) % 2), s)
    # ------------------------------------------------ islands
    TR = [part(oak, 1.15, .44, c, 420, name="tree", seed=i, size=.085, balls=6) for i, c in enumerate((("#1f6a66", "#3f9a78", "#9fd083", "#e6e69a"), ("#2a6f6a", "#58a87a", "#c0d884"), ("#b8604f", "#ef9a6a", "#ffd494")))] + [part(fir, 1.35, .34, ("#1d5560", "#2f7f78", "#7fc09a"), 5, 8, name="pine")]
    LM = dict(temple=temple, taj=taj, domes=domes, pisa=pisa, opera=opera, moai=moai, steps=steps, pagoda=pagoda); MK = {}; IS = [part(isle_, i, name="island", seed=i) for i in range(5)]; IF = [part(hazy_isle, i + 7, name="far island", seed=i) for i in range(3)]; TOP = {}
    def land(name, sx, y, sz, r, s, rz=0, trees=6, falls=(), n=0, dx=0, dy=.1, gone=.02):
        x, z = X(sx, y), Z(sz, y); inst((IS if y < 34 else IF)[n % (5 if y < 34 else 3)], (x, y, z), sx * 80, (r, r * .9, r)); top = z + .10 * r
        if name not in MK: MK[name] = part(LM[name], name=name) if name in LM else item(name)
        if y > 40 and (name, 1) not in MK:                              # the far ones are hazy in themselves, so that their edges stay soft
            o = MK[name].copy(); o.data = o.data.copy(); bpy.context.collection.objects.link(o); at = o.data.color_attributes["Col"]; c = np.empty(len(at.data) * 4, np.float32); at.data.foreach_get("color", c); c = c.reshape(-1, 4); c[:, :3] = c[:, :3] * .55 + lin("#f4c4b8") * .45; at.data.foreach_set("color", c.ravel()); MK[name, 1] = lib_(o)
        inst(MK[(name, 1) if y > 40 else name], (x + dx * r, y + dy * r, top - gone * s), rz, s)
        for j in range(trees):
            a = TAU * (j + R.uniform(-.25, .25)) / trees + sx; q = R.uniform(.66, .86)
            if math.sin(a) < -.55 and trees > 3 and j % 2: q = .84
            inst(R.choice(TR), (x + q * r * math.cos(a), y + q * r * .9 * math.sin(a), top - .05 * r), a * 57, r * R.uniform(.24, .40) * (.75 if math.sin(a) < -.3 else 1.1))
        if falls:
            k = Kit(int(y))
            for a, w, h in falls: fall(k, (x + r * .97 * math.cos(math.radians(a)), y + r * .87 * math.sin(math.radians(a)), top - .06 * r), a, w * r, h * r, .10 * r)
            k.done("fall")
        return x, y, top
    land("eiffel", -2.72, 13.5, 1.42, 2.2, 4.7, 0, 7, ((-62, .30, 2.4),), 0)
    b1 = land("bigben", 5.0, 13.5, 1.10, 2.3, 3.8, -8, 7, ((-118, .30, 2.6),), 1, dx=.10); b2 = land("windmill", 6.75, 16, 1.62, 2.9, 4.2, -14, 8, ((-100, .24, 2.3),), 2, dx=-.05); b3 = land("torii", 8.35, 12.5, 1.72, 2.2, 2.9, -18, 6, (), 3)
    land("pagoda", -3.4, 25, 2.30, 2.4, 3.5, 10, 5, (), 4); land("temple", 3.50, 25, 2.42, 2.7, 2.8, -10, 5, ((-105, .24, 2.6),), 3); land("domes", 5.55, 30, 2.88, 2.8, 3.7, -8, 6, ((-70, .22, 2.2),), 0); land("pyramid", 7.5, 30, 2.98, 3.6, 4.2, 0, 5, ((-100, .20, 2.2),), 1)
    for a in (("taj", 4.35, 47, 3.42, 3.6, 3.3, -6), ("castle", 6.25, 56, 3.86, 3.8, 5.0, 0), ("opera", 7.75, 50, 4.02, 3.4, 3.1, -10), ("steps", 2.78, 60, 2.66, 2.6, 2.6, 10), ("pisa", -1.72, 60, 2.46, 2.0, 3.4, 0), ("moai", -3.2, 42, 3.36, 2.5, 2.8, 12), ("windmill", -1.05, 62, 2.42, 2.3, 3.4, 0), ("torii", 1.95, 63, 2.72, 2.2, 3.0, 0)): land(*a, 4, (), int(a[2]) % 3)
    k = Kit(9)
    ropebridge(k, (5.15, 5.45, .02), (b1[0] - .75, b1[1] - 1.85, b1[2] - .08), .42, .95); ropebridge(k, (b1[0] + 1.95, b1[1] - .2, b1[2] - .05), (b2[0] - 2.5, b2[1] - .6, b2[2] - .06), .42, .85); ropebridge(k, (b2[0] + 2.55, b2[1] - .5, b2[2] - .05), (b3[0] - 1.85, b3[1] + .1, b3[2] - .05), .35, .85)
    for x, y, z, s in ((1.9, 10.5, -.15, .5), (-1.35, 11.0, .35, .42), (8.6, 8.4, -.3, .7), (2.35, 34, 2.25, .9), (5.35, 34, 2.1, 1.1), (-1.55, 36, 1.75, .9), (4.15, 19, 2.05, .6)): inst(IS[int(y) % 5], (X(x, y), y, Z(z, y)), x * 90, s); inst(TR[int(y) % 4], (X(x, y), y, Z(z, y) + .08 * s), 0, s * .8)          # crumbs of rock with a tree
    # birds
    for sx, sz, y, n, s in ((-2.75, 4.0, 30, 5, .8), (4.35, 4.35, 26, 6, .8), (6.9, 3.72, 40, 5, .9), (2.75, 2.25, 18, 4, .5)):
        for i in range(n):
            x, z, yy = X(sx, y) + (i - n / 2) * 1.0 * s + R.uniform(-.2, .2), Z(sz, y) + abs(i - n // 2) * .38 * s + R.uniform(-.15, .15), y + R.uniform(-1, 1); f = R.uniform(.10, .42); w = s * R.uniform(.42, .58)
            k.add([(x, yy, z), (x - w * .5, yy, z + f * w), (x - w, yy + .1, z + f * w * .5), (x - w * .45, yy + .2, z + f * w * .72 - .10 * s), (x + w * .5, yy, z + f * w), (x + w, yy + .1, z + f * w * .5), (x + w * .45, yy + .2, z + f * w * .72 - .10 * s), (x, yy + .3, z - .10 * s)], [(0, 1, 3, 7), (1, 2, 3, -1), (0, 7, 6, 4), (4, 6, 5, -1)], lin("#fff0e4") * .85, "cloth")
    k.done("bridges")
    b = item("balloon")
    for sx, sz, y, s in ((3.25, 3.72, 18.0, 2.0), (7.35, 4.0, 15, 2.0), (-2.95, 4.05, 20, 2.0), (5.25, 4.25, 28, 2.6), (2.45, 4.5, 40, 2.4), (6.45, 4.7, 48, 2.8), (-1.95, 4.35, 50, 2.6), (4.3, 4.6, 58, 2.8)): inst(b, (X(sx, y), y, Z(sz, y)), sx * 40, s)
    # ------------------------------------------------ meadow, path, props
    rim = lambda x, y: math.hypot((x - 1.5) / 11.0, (y + 5.5) / 11.6) + .07 * no(x, y, .30, 2) + .02 * math.sin(x * 2.1)
    def h(x, y):
        e = rim(x, y); z = clearing(x, y, 3.9, 8) * (.42 * no(x, y, .30, 5) + .16) * float(smooth(1.0, .8, e)) + .75 * float(smooth(5.5, 9.5, abs(x - 1.2))) * float(smooth(1.0, .75, e)); return z - 7 * float(smooth(.955, 1.16, e)) - .12 * float(smooth(.90, .96, e))
    px = lambda y: 1.0 + 4.15 * smooth(.6, 5.4, y) + .5 * np.sin(y * .5) * smooth(0, -4, y)                                  # the path to the bridge
    way = lambda x, y: np.abs(x - px(y)) / (.62 + 1.5 * smooth(1.6, -1.2, y))
    def col(c, n):
        g = np.random.default_rng(2); t = np.clip(.5 + .8 * fbm(c, .5, 3, 2) + g.normal(0, .12, len(c)), 0, 1); q = mix(mix(np.tile(lin("#3c9470"), (len(c), 1)), lin("#74bd72"), smooth(0, .6, t)), lin("#bfdc7c"), smooth(.55, 1, t)); p = way(c[:, 0], c[:, 1]) + .30 * fbm(c, 1.1, 2, 6); q = mix(q, mix(np.tile(lin("#b59a72"), (len(c), 1)), lin("#9fa06c"), g.uniform(0, 1, len(c))), smooth(1.08, .96, p))
        return mix(q, mix(np.tile(lin(ROCK[0]), (len(c), 1)), lin(ROCK[1]), np.clip(.5 + n[:, 2] * .6 + g.normal(0, .15, len(c)), 0, 1)), smooth(-.30, -.65, c[:, 2]))
    hills(h, col, -12.5, 16, -13, 9.2, 190, 150, "leaf", 1.15, .32)
    k = Kit(12); k.M = Matrix.Translation((0, 0, .022)); paving(k, lambda x, y: (way(x, y) + .22 * fbm(np.column_stack([x, y, 0 * x]), 1.3, 2, 9) < .80) & (y < 5.4), -4, 7, -9, 5.4, ("#a98a7c", "#c2a285", "#d6ba94", "#b9a49c"), w=.62, d=.42, arc=.25, span=2.3, gap=.075, h=.03, far=.3, flat=.7, seed=7); k.M = Matrix.Identity(4)
    ok = lambda x, y: clearing(x, y, 3.0, 4.3) > .4 and rim(x, y) < .93 and way(x, y) > 1.12; pts = lambda n, f: [(x, y, h(x, y)) for x, y in ((R.uniform(-9, 13), R.uniform(-10, 6.4)) for _ in range(n)) if ok(x, y) and f(x, y)]
    grass(k, pts(5200, lambda x, y: no(x, y, .5, 3) > -.02), ("#2f8a68", "#c6e07c"), .27, .020, 7); grass(k, pts(1500, lambda x, y: rim(x, y) > .82), ("#3f9a72", "#e6e694"), .36, .022, 8)
    for c, s, q in (("#fff4e4", 1, 1100), ("#ff9ab0", 4, 900), ("#ffd76a", 7, 900), ("#c3acf4", 10, 900)): P = pts(q, lambda x, y: no(x, y, .55, s) > .10); [k.tube([p, (p[0] + .02, p[1], p[2] + .24)], .008, "#3f8f5c", 3, "leaf", False) for p in P]; blooms(k, [(p[0] + .02, p[1], p[2] + .25) for p in P], (c,), .078, up=(0, -.8, .8))
    for i in range(20):
        x, y = R.uniform(-8, 12), R.uniform(-6, 5.6)
        if ok(x, y) and not (2.8 < x < 9 and .3 < y < 3.8): r = R.uniform(.14, .42); rock(k, [(r, -.1), (r * .95, r * .35), (r * .6, r * .8), (r * .2, r * .95)], 9, (x, y, h(x, y)), ("#5c7a90", "#b4c6c4"), ("#4f9f7a", "#8fcf8a"), .22, i, .8, .80, sub=1)
    # suitcases, globe, signpost
    suitcase(k, 1.25, .42, .86, "#c98a55", (-3.5, 1.9, 0), 16); suitcase(k, .95, .40, .66, "#3f9a98", (-3.55, 1.85, .87), 6); suitcase(k, .95, .38, 1.0, "#d9705f", (5.75, 1.7, h(5.75, 1.7) - .02), -14); signpost(k, 9.3, 2.7); k.done("meadow")
    inst(item("globe"), (7.1, 1.8, h(7.1, 1.8) - .03), -20, 2.1)
    GT = [part(oak, 3.4, 1.15, ("#1f6a66", "#3f9a72", "#a4d27a", "#eeea9c"), 2200, name="big tree", seed=3, size=.12), part(fir, 3.2, .85, ("#1d5560", "#2f7f70", "#86c494"), 7, 11, name="big fir")]
    for x, y, i, s in ((11.0, 4.4, 1, 1.1), (-4.6, 3.6, 1, .85), (-5.5, 2.6, 0, .9), (11.5, 3.6, 0, 1.0)): inst(GT[i], (x, y, h(x, y) - .1), x * 70, s)
    # leaves in front at the corners
    k = Kit(70); dk = ("#143f52", "#24696a", "#5a9a78", "#c9c883"); k.tube([(-5.2, -1.4, 4.5), (-4.0, -1.2, 4.85), (-3.0, -1.1, 4.85), (-2.4, -1.0, 4.62)], [.12, .08, .05, .02], "#4a3a4a", 6, sub=4); leaves(k, [((-3.7, -1.1, 5.02), (.62, .4, .34)), ((-3.1, -1.0, 4.82), (.42, .3, .24)), ((-2.68, -1.0, 4.76), (.30, .24, .18)), ((-3.5, -.9, 4.55), (.30, .26, .20))], 1300, dk, .13, core=.72, drop=.6)
    k.tube([(9.2, -.6, 0), (9.1, -.6, 2.0), (8.9, -.6, 3.6), (9.2, -.6, 5.5)], [.24, .18, .15, .1], "#4a3a4a", 8, smooth=False, sub=3); k.tube([(8.9, -.6, 3.6), (8.2, -.7, 4.5), (7.3, -.8, 4.9), (6.7, -.8, 4.85)], [.09, .06, .04, .02], "#4a3a4a", 6, sub=4); leaves(k, [((8.6, -.6, 5.0), (.8, .5, .45)), ((7.9, -.7, 5.05), (.6, .4, .32)), ((7.2, -.8, 4.98), (.42, .3, .22)), ((6.8, -.8, 4.9), (.28, .22, .16)), ((8.3, -.7, 4.5), (.45, .3, .25))], 1900, dk, .13, core=.72, drop=.6); k.done("frame")
    ell(2.9, (X(-2.12, 150), 150, Z(2.95, 150)), "#fff0c4", n=40, emit=3.2)
    return dict(fog=("#f9bcb0", 24, .015, .60), skyfog=.34, ev=.05)
