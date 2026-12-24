"""World "hrana": a valley of sweets.  A path of butter biscuits leads from the clearing over a wafer
bridge to a gingerbread village; strawberry milk falls from a cake and runs through the meadow;
behind the hills of cake stand mountains of ice cream."""
from scenery import *

CREAM, MINT, RASP, SPONGE, CARAMEL = "#fff0d6", "#8fd6a8", "#e8487c", "#eaa956", "#c98544"

PATH = Way([(1.9, .6, 0), (2.45, 2.6, .02), (3.05, 5.0, .10), (3.25, 7.6, .30), (2.95, 10.4, .60), (2.25, 13.6, .95), (1.72, 17.5, 1.40), (1.75, 22, 1.90), (2.35, 27, 2.45), (2.95, 32, 3.0), (3.05, 37, 3.5)])
MILK = Way([(-2.32, 29.0, 2.40), (-2.25, 26, 2.10), (-1.9, 22, 1.62), (-1.0, 18.6, 1.20), (.40, 15.4, .78), (1.65, 12.8, .44), (2.95, 10.6, .18), (4.4, 9.0, .03), (5.9, 7.4, -.08), (7.4, 5.6, -.14), (9.4, 3.9, -.16), (12, 2.6, -.18)], lean=.10)
wide = lambda s: 4.3 - 1.6 * s + .35 * math.sin(s * 23)


def h(x, y):
    c = clearing(x, y, 3.7, 8); rise = .105 * max(0, y - 3.5) * float(smooth(3, 9, y))
    side = float(smooth(2, 9, abs(x / F(y) - 1.6) * F(y) ** .5))                 # the valley floor stays open, the sides roll
    z = c * (.16 + .30 * _n(x, y, .22, 1) + side * (.45 + .9 * max(0, _n(x, y, .10, 4)))) + rise - .025 * (1 - c)
    d, zp, _ = PATH.near(x, y); z += (zp - .04 - z) * float(smooth(2.5, 1.0, d)) * float(smooth(1, 3.5, y))
    d, zm, s = MILK.near(x, y); w = wide(s / MILK.s[-1]) / 2
    z += (zm + .05 - z) * float(smooth(w + 2.4, w + .3, d)); z -= .55 * float(smooth(w + .25, w - .35, d))
    return z


_n = W._n


def ground_colour(q):
    n = fbm(q, .22, 3, 2); c = mix(mix(np.tile(np.array(rgb("#8ed672")), (len(q), 1)), rgb("#43a868"), np.clip(.5 + 1.1 * n, 0, 1)), rgb("#f7dfe0"), smooth(20, 46, q[:, 1]) * .75)
    d = np.hypot(q[:, 0] * .80, (q[:, 1] + 1.6) * .80) + .25 * fbm(q, .8, 2, 6)
    p = np.array([PATH.near(a, b)[0] for a, b in q[:, :2]]); m = np.array([(lambda t: t[0] - wide(t[2] / MILK.s[-1]) / 2)(MILK.near(a, b)) for a, b in q[:, :2]])
    c = mix(c, rgb("#e2b27c"), np.maximum(smooth(3.72, 3.5, d), smooth(1.18, .98, p) * smooth(0, 1.5, q[:, 1])))         # crumbs below the biscuits
    return mix(c, rgb(CREAM), smooth(.62, .40, m))                                 # a rim of cream along the milk


def biscuits():
    """butter biscuits with a scalloped edge and rows of holes: the floor of the clearing and the path"""
    w, d = 1.04, .76; P = []
    for (ax, ay), (bx, by), n in (((-w, -d), (w, -d), 9), ((w, -d), (w, d), 6), ((w, d), (-w, d), 9), ((-w, d), (-w, -d), 6)):
        nx, ny = (by - ay), -(bx - ax); l = math.hypot(nx, ny)
        for i in range(n * 4): t = i / n / 4; b = .035 * abs(math.sin(math.pi * t * n)); P.append(((ax + (bx - ax) * t + nx / l * b) * .5 * .95, (ay + (by - ay) * t + ny / l * b) * .5 * .94))
    out = []
    for k, (a, b) in enumerate((("#f6dcb0", "#e9c08a"), ("#f3d5a3", "#e4b87e"), ("#f9e3bf", "#edc995"))):
        o = place(prism(P, .09, bev=.022, bseg=3, rough=.85), rot=(-90, 0, 0), loc=(0, 0, -.045)); r = random.Random(k)
        paint(o, lambda q, a=a, b=b, k=k: mix(mix(np.tile(np.array(rgb(a)), (len(q), 1)), rgb(b), np.clip(.35 + 1.1 * fbm(q, 2.2, 4, k), 0, 1)), rgb("#c08a52"), .6 * smooth(-.008, -.05, q[:, 2])))
        fr = place(prism([(x * .86, y * .82) for x, y in P], .012, b, bev=.004, bseg=1, holes=[[(x * .80, y * .75) for x, y in P]], rough=.85), rot=(-90, 0, 0), loc=(0, 0, .0))
        out.append(lib_(join([o, fr] + [ell((.020, .020, .004), ((i - 2) * .155, (j - 1) * .17, .001), "#c39460", n=10, rough=.9) for i in range(5) for j in range(3)])))
    c = P[:14] + [(-.10 + .13 * math.sin(i * .9) * .3 + .30 * i / 9 - .12, .10 - .05 * (i % 2) + .02 * i) for i in range(0)] + [(.30, -.02), (.22, .03), (.23, .09), (.12, .12), (.10, .20), (-.02, .22), (-.05, .31)] + P[int(len(P) * .72):]
    o = place(prism(c, .09, bev=.015, bseg=2, rough=.9), rot=(-90, 0, 0), loc=(0, 0, -.045)); paint(o, lambda q: mix(np.tile(np.array(rgb("#f3d5a3")), (len(q), 1)), rgb("#cf9654"), np.clip(.2 + fbm(q, 4, 3), 0, 1))); out.append(lib_(o)); return out


def lay(tiles):
    r = random.Random(4)
    for j in range(-13, 7):
        for i in range(-8, 9):
            x = (i + .5 * (j % 2)) * 1.05; y = -1.4 + j * .765; d = math.hypot(x * .80, (y + 1.6) * .80 * (.8 if y < -1.6 else 1)) + r.uniform(-.25, .25)
            if d < 3.75 and not (d > 3.3 and r.random() < .22): inst(tiles[3 if d > 2.9 and r.random() < .22 else r.randrange(3)], (x + r.uniform(-.012, .012), y + r.uniform(-.012, .012), -r.uniform(0, .006)), r.uniform(-1.6, 1.6) + 180 * r.randrange(2), 1, r.uniform(-.5, .5), r.uniform(-.5, .5))
    cr = [lib_(displace(ell((.05, .04, .03), n=12, e1=.7, e2=.7, color=c, rough=.95), .03, 14, 2, i)) for i, c in enumerate(("#e2b070", "#cf9654", "#f3d6a2"))]; sg = lib_(ell((.022, .022, .016), n=8, color="#fff8ec", rough=.4))
    for x, y, n, w in ((-2.7, -.2, 16, .35), (3.3, .5, 18, .4), (.9, 1.5, 12, .5), (-1.4, 1.7, 14, .4), (2.6, -2.4, 16, .5), (-2.0, -3.6, 14, .45), (1.0, -4.6, 14, .5), (4.0, -1.0, 14, .4)):
        for _ in range(n): inst(r.choice(cr), (x + r.gauss(0, w), y + r.gauss(0, w * .7), .012), r.uniform(0, 360), r.uniform(.35, 1.15)); inst(sg, (x + r.gauss(0, w * 1.8), y + r.gauss(0, w * 1.5), .008), 0, r.uniform(.5, 1))
    s = 1.7; row = 0
    while s < PATH.s[-1]:
        p, t = PATH.at(s); a = math.degrees(math.atan2(t[1], t[0])) - 90; sl = math.degrees(math.atan(t[2])); near = MILK.near(p[0], p[1])[0]
        if near > 1.75 and p[1] > 1.7:
            for i in ((-.5, .5) if row % 2 else (-1, 0, 1)):
                q = 1 if row % 2 or i == 0 else .5
                n = np.array((t[1], -t[0])); c = p[:2] + n * i * 1.05 * (.75 if q < 1 else 1); inst(tiles[r.randrange(3)], (c[0], c[1], p[2] + .012), a + r.uniform(-2, 2), (q, 1, 1), sl, 0)
        s += .775; row += 1


def broccoli(seed):
    """a tree: forked stalk, clear round heads of many buds"""
    r = random.Random(seed); st = [tube([(0, 0, -.1), (0, 0, .35), (.02, 0, .62)], [.17, .13, .15], "#c3dc8e", seg=18, sub=5, rough=.6)]; hd = []
    H = [(0, 0, 1.24, .36)] + [(.40 * math.cos(a), .40 * math.sin(a), .98 + r.uniform(-.06, .12), r.uniform(.25, .32)) for a in np.linspace(0, TAU, 7)[:-1] + r.random()] + [(.62 * math.cos(a), .62 * math.sin(a), .72 + r.uniform(-.05, .05), r.uniform(.17, .22)) for a in np.linspace(0, TAU, 6)[:-1] + r.random()]
    bud = [(math.cos(i * 2.39996) * math.sqrt(1 - t * t), math.sin(i * 2.39996) * math.sqrt(1 - t * t), t) for i in range(46) for t in (1 - 1.35 * (i + .5) / 46,)]
    for x, y, z, s in H:
        st.append(tube([(0, 0, .30), (x * .45, y * .45, .30 + (z - .3) * .42), (x * .92, y * .92, z)], [.10, .07, s * .45], "#aecf78", seg=12, sub=4, rough=.6)); hd.append(ell((s * .92, s * .92, s * .80), (x, y, z), n=18))
        for a, b, c in bud: q = s * r.uniform(.17, .25); hd.append(ell(q, (x + a * s * .92, y + b * s * .92, z + c * s * .80), n=8))
    t = join(hd); paint(t, lambda q: mix(mix(np.tile(np.array(rgb("#1f7d47")), (len(q), 1)), rgb("#4fb257"), smooth(.62, 1.15, q[:, 2])), rgb("#93d56a"), .75 * smooth(1.1, 1.6, q[:, 2]))); return lib_(join(st + [t]))


def sundae(seed, ice, sauce, wafers=0, cherry=True):
    """a mountain of ice cream, 2 wide: one scoop with its skirt, a sauce with a clean lip"""
    r = random.Random(seed); m = ell((1, 1, .98), (0, 0, .28), n=110, rough=.7); displace(m, .035, 2.2, 3, seed); deform(m, lambda q: q * (1 + .012 * np.sin(q[:, 2] * 46 + 5 * fbm(q, 1.4, 2, seed)))[:, None])
    sk = grid(lambda u, v: (lambda a, b: ((.98 + b * math.cos(v * TAU)) * math.cos(a), (.98 + b * math.cos(v * TAU)) * math.sin(a), .10 + b * .9 * math.sin(v * TAU)))(u * TAU, .15 + .055 * math.sin(u * TAU * 7 + seed) + .03 * math.sin(u * TAU * 17 + 2 * seed)), 170, 20, rough=.7); displace(sk, .05, 5, 3, seed)
    o = join([m, sk]); paint(o, lambda q: mix(mix(rgb(ice[1]), np.tile(np.array(rgb(ice[0])), (len(q), 1)), smooth(-.1, .9, q[:, 2])), rgb("#ffffff"), .10 + .10 * np.clip(fbm(q, 5, 2, seed), 0, 1)))
    def shape(a, t): n = np.array((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t))); return n * (1, 1, .98) + (0, 0, .28), n
    g = [o, drip_shell(shape, drips(seed, .62, .62, 9, .17), .0, .045, 200, 30, color=sauce, rough=.28, coat=.35)]
    for i in range(wafers):
        w = box((.62, .10, .20), bev=.012, seg=2, rough=.8, color="#eebf7c"); ln = [box((.012, .108, .204), (x, 0, 0), "#c98d4c", bev=.002, seg=1) for x in np.linspace(-.26, .26, 7)] + [box((.62, .108, .016), (0, 0, z), "#fff0dc", bev=.002, seg=1) for z in (-.045, .045)]
        g.append(place(join([w, *ln]), (.55 - .22 * i, -.35, 1.22 + .05 * i), (0, -58 + 14 * i, 10)))
    if cherry: g += [ell(.15, (0, 0, 1.38), RASP, n=26, rough=.2, coat=.8), tube([(0, 0, 1.50), (.05, 0, 1.70), (.18, 0, 1.80)], .014, "#6f9a4a", seg=8)]
    return lib_(join(g))


def swirl(seed, c1, c2, turns=5, ripple=None):
    """a peak of soft ice, 2 wide and 2.4 high"""
    def f(u, v):
        p = turns * v - u; b = abs(math.sin(math.pi * p)) ** .55; e = (1 - v) ** .72; r = (.10 * (1 - v) + .90 * e) * (.80 + .22 * b); return (r * math.cos(u * TAU) + .10 * v * v * math.sin(v * 5), r * math.sin(u * TAU), 2.4 * v ** 1.05 + .10 * (1 - b) * (1 - v) - .1)
    o = grid(f, 110, 150, rough=.65); 
    def col(q):                                              # the second flavour runs along with the turns, darker in the folds
        v = (np.clip(q[:, 2] + .07, 0, 2.4) / 2.4) ** .95; p = (turns * v - np.arctan2(q[:, 1], q[:, 0] - .10 * v * v * np.sin(v * 5)) / TAU) % 1; c = mix(mix(rgb(c2), np.tile(np.array(rgb(c1)), (len(q), 1)), smooth(0, 1.5, q[:, 2])), rgb(ripple or c2), .9 * smooth(.10, .16, p) * smooth(.46, .40, p)); return mix(c, rgb(c2), .5 * smooth(.16, .0, np.minimum(p, 1 - p)))
    paint(o, col); return lib_(o)


def cake(seed, R=1.0, H=1.0, layers=(SPONGE, CREAM, RASP, SPONGE, CREAM, SPONGE), icing="#f58fb2", cut=True, lob=.10, drip=.30):
    """a hill of cake: soft outline, layers that stand out a little, icing with clean runs; radius about 1"""
    r = random.Random(seed); ph = [r.uniform(0, TAU) for _ in range(3)]; rad = lambda a: R * (1 + lob * math.sin(2 * a + ph[0]) + lob * .7 * math.sin(3 * a + ph[1]) + lob * .3 * math.sin(5 * a + ph[2]))
    hts = [1.0 if c in (SPONGE, "#f3c98a", "#d79a5c") else .28 for c in layers]; tot = sum(hts); z = -.3 * H; k = (H - z) / tot; o = []
    for i, (c, t) in enumerate(zip(layers, hts)):
        z1 = z + t * k; q = 1.0 if t == 1 else .985 if c == CREAM else .97; b = .05 * R if t == 1 else .02 * R
        pr = [(q - b / R, z), (q, z + b * .5), (q + .004, (z + z1) / 2), (q, z1 - b * .5), (q - b / R, z1), (0, z1)]
        g = grid(lambda u, v: (lambda p: (p[0] * rad(u * TAU) * math.cos(u * TAU), p[0] * rad(u * TAU) * math.sin(u * TAU), p[1]))(pr[int(round(v * 5))]), 130, 5, rough=.9 if t == 1 else .5); 
        if t == 1: paint(g, lambda q, c=c, i=i: mix(np.tile(np.array(rgb(c)), (len(q), 1)), rgb("#d99c56"), .45 * (np.sin(q[:, 0] * 91 + i) * np.sin(q[:, 1] * 77) > .45)))
        else: paint(g, c)
        o.append(g); z = z1
    def shape(a, t):                                         # over the flat top and down the side
        e = .10 * H; top = R * .93; L = top + e * 1.57
        if t < top: return (np.array((rad(a) * t / R * math.cos(a), rad(a) * t / R * math.sin(a), H + .035 * H * math.cos(t / top * 1.57))), np.array((0, 0, 1.)))
        n = np.array((math.cos(a), math.sin(a), 0.))
        if t < L: b = (t - top) / e; return (n * rad(a) * (.93 + .07 * math.sin(b)) + (0, 0, H - e + e * math.cos(b)), n * math.sin(b) + (0, 0, math.cos(b)))
        return n * rad(a) + (0, 0, H - e - (t - L)), n
    o.append(drip_shell(shape, drips(seed + 3, R * .93 + .157 * H + .10 * H, drip * H, max(7, int(9 * R / H)), .17), 0, .045 * min(R, H), 190, 44, color=icing, rough=.4, coat=.25)); return lib_(join(o))


def gingerbread(seed):
    """a house with piped icing; 1 wide, 1.3 high"""
    r = random.Random(seed); c = "#c8864e"; w, d, a = .5, .42, .62; o = [prism([(-w, 0), (w, 0), (w, .62), (0, 1.22), (-w, .62)], d * 2, c, bev=.02, rough=.9)]
    ic = dict(color="#fffaf0", rough=.5)
    for s in (-1, 1):
        o.append(box((.98, d * 2 + .22, .07), (s * .335, 0, .93), ("#b76f45", "#e98aa9", "#8fd0b0")[seed % 3], (0, s * 50, 0), bev=.02, rough=.7))
        for y in (-d - .12,):
            o.append(tube([(s * t * .66, y, 1.31 - t * .78) for t in np.linspace(0, 1, 9)], .035, seg=10, sub=2, **ic)); o += [ell((.052, .035, .052), (s * t * .66, y - .01, 1.265 - t * .78), n=12, **ic) for t in np.linspace(.07, 1, 7)]
        o += [ell(.045, (s * t * .60 + s * .06, -d - .04 + .30 * j, 1.335 - t * .72), ("#e8487c", "#ffd76a", "#fffaf0")[(i + j) % 3], n=10, rough=.3) for j in (1, 2) for i, t in enumerate((.25, .5, .75))]
        o.append(tube([(s * w, -d - .01, .0), (s * w, -d - .01, .60)], .028, seg=8, sub=1, **ic)); o.append(prism([(-.09, 0), (.09, 0), (.09, .18), (-.09, .18)], .03, "#ffdf9a", bev=.008, loc=(s * .29, -d - .01, .30), emit=.35)); o.append(tube([(s * .29 - .11, -d - .03, .28), (s * .29 + .11, -d - .03, .28), (s * .29 + .11, -d - .03, .50), (s * .29 - .11, -d - .03, .50)], .016, seg=8, sub=1, closed=True, **ic))
    o += [prism([(-.11, 0), (.11, 0), (.11, .26), (.07, .36), (0, .40), (-.07, .36), (-.11, .26)], .05, RASP, bev=.012, loc=(0, -d - .01, 0), rough=.5), ell(.018, (.06, -d - .05, .18), "#ffe08a", n=10), prism([(.10 * math.cos(q), .10 * math.sin(q)) for q in np.linspace(0, TAU, 20)[:-1]], .04, "#fffaf0", bev=.01, loc=(0, -d - .01, .78)), box((.16, .16, .42), (.27, .12, 1.18), "#fffaf0", bev=.02)]
    return lib_(join(o))


def tower():
    """a tower of wafers with a cone for a roof"""
    o = [grid(lambda u, v: (lambda q: (q * math.cos(u * TAU), q * math.sin(u * TAU), 2.2 * v))(.42 * (1 + .035 * (max(abs(math.sin(u * TAU * 7)), abs(math.sin(v * 2.2 * 9.5))) > .93))), 168, 100, color="#eebd7a", rough=.85)]
    o.append(grid(lambda u, v: (lambda q: (q * math.cos(u * TAU), q * math.sin(u * TAU), 2.25 + 1.15 * v))((.60 * (1 - v) + .01) * (1 + .05 * (max(abs(math.sin(u * TAU * 6 + v * 9)), abs(math.sin(u * TAU * 6 - v * 9))) > .94))), 190, 90, color="#dc9c58", rough=.85))
    o += [ell(.11, (.58 * math.cos(a), .58 * math.sin(a), 2.24), "#fff6ea", n=14, rough=.4) for a in np.linspace(0, TAU, 19)[:-1]] + [ell((.14, .14, .17), (0, 0, 3.46), RASP, n=20, rough=.3)] + [prism([(-.10, 0), (.10, 0), (.10, .24), (0, .36), (-.10, .24)], .1, "#ffe3a4", bev=.01, loc=(0, -.42, z), emit=.4) for z in (.75, 1.5)]
    return lib_(join(o))


def bridge():
    """wafer bridge, 1 long along +Y and 1 wide"""
    n = 13; o = []; arch = lambda t: .30 * math.sin(math.pi * t)
    for i in range(n):
        t = (i + .5) / n; s = math.degrees(math.atan(.30 * math.pi * math.cos(math.pi * t) / 3.6)); o.append(box((2.2, 3.6 / n * .93, .13), (0, 3.6 * (t - .5), arch(t)), ("#f0c484", "#e4b06c")[i % 2], (s, 0, 0), bev=.025, seg=2, rough=.85)); o += [box((2.0, .02, .012), (0, 3.6 * (t - .5) + y, arch(t) + .07), "#c98d4c", (s, 0, 0), bev=.002, seg=1) for y in (-.05, .05)]
    for x in (-1.06, 1.06):
        ps = [(x, 3.6 * (t - .5), arch(t) + .62) for t in np.linspace(0, 1, 9)]; o.append(tube(ps, .055, "#fffaf0", seg=12, sub=4, rough=.3)); o += [tube([(x, p[1], p[2] - .62), (x, p[1], p[2])], .045, RASP if i % 2 else "#fffaf0", seg=10, sub=1, rough=.3) for i, p in enumerate(ps)]
        o += [ell(.10, (x, ps[k][1], ps[k][2] + .08), RASP, n=18, rough=.25) for k in (0, -1)]
    return lib_(join(o))


def lollipops():
    L = []
    for a, b in ((RASP, "#fff4ea"), ("#54bfa0", "#fdf3cf"), ("#f29bbb", "#fff4ea")):
        d = ell((.36, .085, .36), (0, 0, 1.55), n=90, rough=.14, coat=1, e1=.9, e2=.8); paint(d, lambda q, a=a, b=b: mix(np.tile(np.array(rgb(a)), (len(q), 1)), rgb(b), smooth(-.12, .12, np.sin(np.arctan2(q[:, 2] - 1.55, q[:, 0]) * 2 + np.hypot(q[:, 0], q[:, 2] - 1.55) * 32))))
        L.append(lib_(join([d, tube([(0, 0, -.1), (0, 0, 1.25)], .030, "#fffaf0", seg=12), tube([(-.13, -.03, 1.12), (0, -.05, 1.16), (.13, -.03, 1.12)], [.05, .025, .05], a, seg=10, sub=4, rough=.4)])))
    return L


def strawberry():
    r = random.Random(1); b = lathe([(0, .30), (.09, .32), (.20, .27), (.215, .14), (.12, -.05), (0, -.14)], "#e2334f", seg=40, sub=6, rough=.3, coat=.45); o = [b]
    for i in range(5):
        for k in range(8): z = .23 - i * .07; q = np.interp(z, [-.14, -.05, .14, .27], [0, .12, .215, .20]) + .003; a = TAU * (k + .5 * (i % 2)) / 8; o.append(ell((.010, .010, .016), (q * math.cos(a), q * math.sin(a), z), "#ffe3a4", n=8))
    o += [place(leaf(.19, .10, ("#3f9a4a", "#8ed06a"), .7, n=(6, 8)), (0, 0, .315), (0, -8, a * 60)) for a in range(6)]; o.append(tube([(0, 0, .30), (.02, 0, .42)], .014, "#6fae4a", seg=8)); return lib_(join(o))


def world():
    R = start(); sky("#4fb2e6", "#d8eef2", "#ffeedd", .80, "#8ccdee"); sun(3.9, 31, -56, "#ffe2b0", 2)
    area((9, -9, 6), (2, 6, 0), 260, "#ffc9dc", 7)                             # pink light back from the hills
    ground(h, ground_colour, rough=.8); lay(biscuits())
    m = MILK.ribbon(lambda s: wide(s) + .5, "#ffd3dd", 0, 24, rough=.45, coat=.1, emit=.10); paint(m, lambda q: mix(np.tile(np.array(rgb("#ffc9d6")), (len(q), 1)), rgb("#f5709b"), .85 * smooth(.45, .85, np.sin(fbm(q, .55, 3, 5) * 11 + q[:, 0] * .6))))
    P, T = PATH.at(next(s for s in np.linspace(0, PATH.s[-1], 400) if MILK.near(*PATH.at(s)[0][:2])[0] < .12)); inst(bridge(), (P[0], P[1], P[2] + .02), math.degrees(math.atan2(T[1], T[0])) - 90)
    # hills of cake at the sides, the milk falls from one of them
    C = [cake(1, 1, .95, drip=.22), cake(2, 1, 1.1, (SPONGE, RASP, SPONGE, CREAM, SPONGE), "#fff3df"), cake(3, 1, .60, ("#f3c98a", CREAM, "#f3c98a", RASP), "#86d6ae"), cake(5, 1, 1.25, (SPONGE, CREAM, SPONGE, RASP, SPONGE, CREAM), "#f58fb2")]
    for x, y, s, k, hh in ((-2.95, 33.5, 5.8, 0, 1.12), (-4.7, 21, 4.4, 1, .9), (-1.55, 42, 5.0, 2, 1.25), (5.0, 24, 4.2, 2, 1.1), (6.9, 20, 4.6, 3, .72), (4.35, 34, 5.0, 1, .72), (7.9, 33, 6.5, 0, .8), (.3, 44, 5.6, 2, .8), (9.4, 26, 5, 1, .9), (1.4, 50, 6.0, 0, .8), (-5.2, 36, 6, 3, .8)):
        a, b = X(x, y), y; inst(C[k], (a, b, h(a, b) - .3), x * 60, (s, s, s * hh))
    ro = lib_(join([swirl(7, "#fffaf0", "#ffe3e6", 3), ell(.34, (.05, 0, 2.35), RASP, n=20, rough=.25, coat=.6)]))
    for x, y, s, k, hh in ((-2.95, 33.5, 5.8, .95 * 1.12, 9), (-4.7, 21, 4.4, .99, 8), (5.0, 24, 4.2, .66, 8), (4.35, 34, 5.0, .79, 9), (-1.55, 42, 5.0, .75, 8), (6.9, 20, 4.6, .9, 8)):
        for i in range(hh): t = TAU * i / hh + x; a, b = X(x, y) + .70 * s * math.cos(t), y + .70 * s * math.sin(t); inst(ro, (a, b, h(X(x, y), y) - .3 + s * k + .05), i * 50, .085 * s)
    def fall(u, v):                                          # pours over the icing in thick strands and spreads at the foot
        e = 2 * u - 1; strand = abs(math.sin(u * 4.5 * math.pi + .6 * math.sin(v * 3))) ** .6; w = 1.05 + .30 * math.exp(-v * 9) + .75 * v ** 3 + .08 * math.sin(v * 13 + 3 * e); y = 29.6 - 3.0 * math.sin(min(1, v * 1.35) * 1.57); z = 8.02 - 5.9 * max(0, v - .10) ** 1.6 / .9 ** 1.6
        return (X(-2.32, 28.4) + e * w, y - .30 * strand * math.sqrt(max(0, 1 - e * e)) * (.5 + v) + .55 * e * e, z + .22 * math.sqrt(max(0, 1 - e * e)) * (1 - smooth(0, .25, v)))
    f = grid(fall, 90, 70, rough=.35, coat=.3, emit=.06); paint(f, lambda q: mix(np.tile(np.array(rgb("#ffbccd")), (len(q), 1)), rgb("#fff0f2"), .75 * smooth(.15, .6, fbm(q * (2.6, .1, .20), 1.0, 3, 3) + .35 * smooth(4.2, 2.2, q[:, 2]))))
    fo = [ell(q, (X(-2.32, 26.8) + x, 26.6 + y, 2.30), "#fff4f2", n=18, rough=.6) for x, y, q in ((-2.0, .3, .40), (-1.5, 0, .55), (-.9, -.2, .62), (-.2, -.4, .55), (.5, -.3, .66), (1.1, -.1, .56), (1.7, .2, .46), (2.2, .5, .34))]
    # mountains of ice cream, pale against the sky; in the middle the calmest ones
    M = [sundae(1, ("#ffc4d4", "#f08fae"), "#d23f6e", 2), sundae(2, ("#fff3dc", "#f3dcb4"), "#e0a25c", 0), sundae(3, ("#d4f2df", "#9fdcba"), "#fff0dc", 2), swirl(1, "#ffedca", "#e9b981", 5, "#d9975c"), swirl(2, "#ffc3d5", "#e57aa0", 6, "#d8527f"), swirl(3, "#c4efd6", "#69bd97", 5, "#fff3dd")]
    for x, y, s, k, hh in ((-3.15, 60, 8.0, 1, 1.0), (-2.15, 70, 8.4, 4, 1.0), (-.85, 66, 8.0, 2, .92), (.55, 70, 8.2, 3, .92), (1.65, 64, 7.4, 5, .84), (2.55, 72, 8.0, 4, .86), (4.25, 62, 9.4, 0, 1.06), (5.75, 68, 9.0, 3, 1.0), (7.0, 62, 8.6, 1, 1.05), (8.3, 66, 9.0, 5, 1.0), (-4.6, 66, 8, 5, .9), (9.8, 70, 9, 0, 1.0)): inst(M[k], (X(x, y), y, 5.2), x * 77 if k > 2 else R.uniform(-30, 30), (s, s, s * hh))
    # the village at the end of the path
    G = [gingerbread(k) for k in range(3)]; tw = tower()
    for x, y, s, r_, k in ((2.55, 36, 3.0, 14, 0), (3.45, 36.5, 3.2, -16, 1), (2.95, 40, 3.4, 4, 2), (3.9, 39, 2.9, -12, 0), (2.15, 39.5, 2.7, 12, 1), (-3.5, 17, 1.9, 22, 1), (6.1, 15.5, 2.3, -20, 0), (7.5, 17, 2.3, -24, 2)): a = X(x, y); inst(G[k], (a, y, h(a, y) - .1), r_, s)
    for x, y, s in ((3.30, 43, 3.2), (2.72, 42.5, 2.7), (4.75, 38, 2.4)): a = X(x, y); inst(tw, (a, y, h(a, y) - .2), 0, s)
    # trees in groups, smaller with the distance
    B = [broccoli(k) for k in range(4)]
    for x, y, s in ((-3.55, 4.2, 1.55), (-3.10, 6.6, 1.35), (-3.9, 9, 2.0), (-3.05, 11.5, 1.35), (-3.45, 14.5, 1.7), (-3.0, 17.5, 1.3), (4.35, 5.4, 1.45), (4.75, 13.5, 1.9), (5.4, 12.5, 1.6), (8.0, 11, 2.3), (7.2, 9.5, 1.5), (3.75, 17, 1.6), (3.55, 21, 1.8), (.55, 21.5, 1.3), (.15, 23, 1.6), (-.9, 27, 1.6), (-1.35, 25.5, 1.4), (4.1, 28, 2.0), (1.1, 31, 1.7), (.6, 33, 1.9), (8.9, 8.2, 2.0), (6.2, 27, 2.0)): a = X(x, y); inst(B[int(abs(x * 10)) % 4], (a, y, h(a, y) - .05), x * 400, s)
    # an avenue of lollipops along the path
    L = lollipops(); i = 0
    for s in (4.2, 7.2, 10.6, 14.6, 18.5, 22.5, 27, 32):
        p, t = PATH.at(s)
        for q in (-1, 1): a, b = p[0] + q * t[1] * 1.62, p[1] - q * t[0] * 1.62; inst(L[i % 3], (a, b, h(a, b) - .03), R.uniform(-14, 14), 1.12, 0, R.uniform(-3, 3)); i += 1
    for x, y, s in ((-2.95, 3.4, 1.25), (-3.35, 2.3, .95), (6.4, 3.2, 1.3), (7.3, 4.0, 1.6), (-2.5, 8.6, 1.3)): a = X(x, y); inst(L[int(s * 10) % 3], (a, y, h(a, y) - .05), R.uniform(-20, 20), s, 0, R.uniform(-6, 6))
    cc = tube([(0, 0, -.1), (0, 0, .8), (0, 0, 1.45), (.10, 0, 1.74), (.34, 0, 1.84), (.58, 0, 1.74), (.66, 0, 1.46)], .095, seg=48, sub=70, rough=.14, coat=1)
    at = np.arange(len(coords(cc))) // 48; paint(cc, lambda q: mix(np.tile(np.array(rgb("#fffaf0")), (len(q), 1)), rgb(RASP), smooth(-.12, .12, np.sin(at * .30 * TAU / 9 + np.tile(np.arange(48) / 48 * TAU, len(q) // 48 + 1)[:len(q)])))); cc = lib_(cc)
    for x, y, r_, s in ((-3.42, .5, 0, 1.45), (4.15, 1.7, 180, 1.25), (-2.55, 4.6, 0, 1.15), (8.1, 2.6, 180, 1.5)): a = X(x, y); inst(cc, (a, y, h(a, y) - .05), r_, s, 0, R.uniform(-4, 4))
    # food that has always stood here, now a part of the land
    for n, x, y, r_, s, dz in (("burger", 5.35, 8.6, 20, 2.3, -.1), ("donut", 4.05, 12.2, 24, 2.2, -.5), ("donut", -2.05, 13.0, -24, 1.7, -.4), ("melon", 5.0, 2.4, -30, 1.25, -.02), ("cheese", -2.55, 20.5, 50, 2.8, 0), ("pizza", 7.4, 7.2, -14, 1.9, 0), ("icecream", 6.6, 10.6, 10, 2.6, -.3)): a = X(x, y); inst(item(n), (a, y, (0 if y < 2 else h(a, y)) + dz), r_, s)
    # small things in groups: strawberries, gumdrops, mint, flowers
    st = strawberry(); ok = lambda x, y: math.hypot(x * .80, (y + 1.6) * .80) > 4.0 and PATH.near(x, y)[0] > 1.35 and (lambda t: t[0] - wide(t[2] / MILK.s[-1]) / 2)(MILK.near(x, y)) > .55
    gum = [lib_(lathe([(0, .24), (.08, .235), (.13, .18), (.16, .04), (.14, 0), (0, 0)], c, seg=28, sub=5, rough=.45, coat=.3)) for c in (RASP, "#ffcf5e", "#58bfa2", "#fbe6ee")]; mi = lib_(join([place(leaf(.34, .20, ("#2f9a68", "#8fdca0"), .5, teeth=.35), (0, 0, z), (0, -30 + 18 * k, a)) for k, z in ((0, .12), (1, .05)) for a in (20 + 45 * k, 140 + 45 * k, 260 + 45 * k)]))
    for cx, cy, n, w, ob, s in ((-3.0, 2.6, 5, .5, st, 1.3), (4.6, 2.3, 5, .5, st, 1.2), (5.9, 1.6, 6, .7, st, 1.4), (1.3, 4.3, 3, .4, st, 1.1), (-1.6, 5.2, 4, .5, st, 1.2), (.0, 6.6, 5, .7, st, 1.2), (4.3, 1.7, 4, .4, gum, 1.4), (-2.6, 3.9, 4, .4, gum, 1.4), (.7, 3.4, 4, .45, gum, 1.2), (2.4, 7.2, 4, .5, gum, 1.4), (7.2, 1.2, 6, .8, gum, 1.6), (-2.2, 2.4, 5, .5, mi, 1.3), (4.1, 3.6, 5, .5, mi, 1.3), (1.9, 4.0, 5, .5, mi, 1.1), (6.7, 2.2, 7, .8, mi, 1.5), (-.7, 4.4, 5, .6, mi, 1.1)):
        a = X(cx, cy)
        for _ in range(n):
            for _t in range(30):
                x, y = a + R.gauss(0, w), cy + R.gauss(0, w * .7)
                if ok(x, y): q = s * R.uniform(.62, .95) * (.85 if ob is st else 1); inst(R.choice(ob) if isinstance(ob, list) else ob, (x, y, h(x, y) + (.10 * q if ob is st else -.01)), R.uniform(0, 360), q, R.uniform(-14, 14) if ob is st else 0); break
    g = [tuft(("#58b06a", "#b4e88c"), 9, .24) for _ in range(4)]; tu = lambda x, y: ok(x, y) and W._n(x, y, .45, 7) > .02
    scatter(g, 1000, h, (-9, 18), (-10, 15), (.6, 1.25), tu); fl = [flower(c, ctr) for c, ctr in (("#fffaf0", "#ffcf5e"), ("#f59ab8", "#fff0c4"))]; scatter(fl, 130, h, (-9, 18), (-10, 14), (.9, 1.5), lambda x, y: ok(x, y) and W._n(x, y, .35, 11) > .08)
    # leaves of mint close to the eye, in the corners
    big = [lib_(leaf(1.0, .56, ("#1c5f4c", "#3f9a6c"), .45, veins=1, n=(16, 40), teeth=.22)) for _ in range(1)][0]
    for x, y, n, s in ((-2.98, -2.6, 7, .75), (6.1, -2.4, 7, .8), (4.0, -3.4, 5, .5), (-1.95, -5.6, 7, .55), (1.95, -5.4, 7, .55)):
        for i in range(n): inst(big, (x, y, -.02), i * 360 / n + x * 30, s * R.uniform(.8, 1.15), 0, -R.uniform(10, 50))
    for x, y, z, r_ in ((-3.7, .2, 5.45, -12), (-3.35, .1, 5.55, -38), (-2.95, 0, 5.62, -62), (-3.6, 0, 5.05, -30), (-2.45, .1, 5.7, -50)): inst(big, (x, y, z), r_, 1.0, 20, 48)
    # clouds with clear heads
    Q = [puffs(i, "#ffffff", "#f7d9e2", 9 + i % 3, .10, 1.1 + .15 * i) for i in range(4)]
    for x, z, w, k, y in ((-2.75, 4.55, .62, 0, 120), (.2, 4.62, .66, 1, 135), (2.95, 4.70, .50, 2, 125), (5.2, 4.35, .80, 3, 130), (7.6, 4.75, .6, 0, 125), (-1.5, 3.55, .42, 2, 150), (1.05, 3.45, .46, 3, 155), (4.0, 3.55, .42, 0, 150), (6.9, 3.45, .5, 1, 150)): inst(Q[k], (X(x, y), y, Z(z, y)), 0, w * F(y))
    return dict(fog=("#f2ebee", 36, .0125, .46), ev=-.16)
