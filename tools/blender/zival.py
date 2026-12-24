"""World "zival": the forest at night.  A gap between old trees opens on a valley full of mist; a stream
comes down from there into a pond and carries the light of the moon to the clearing."""
from scenery import *

MOON = (2.30, 4.20)                                         # in the picture
STREAM = Way([(2.75, 40, .9), (2.35, 32, .9), (2.05, 26, .85), (2.55, 21, .62), (2.75, 17, .42), (2.25, 13.5, .26), (1.95, 10.5, .10), (2.25, 8.0, -.02), (2.40, 6.0, -.10), (2.45, 4.6, -.12)], lean=.05)
wide = lambda s: 1.9 + .35 * math.sin(s * 17) + 1.0 * s
P0, PR = (3.75, 3.62), (2.75, 1.62)


def pond(x, y):
    a = math.atan2(y - P0[1], x - P0[0]); return math.hypot((x - P0[0]) / PR[0], (y - P0[1]) / PR[1]) / (1 + .07 * math.sin(3 * a + 1) + .05 * math.sin(5 * a))


def bank(x, y):
    """distance to the edge of the water, below 0 in it"""
    d, _, s = STREAM.near(x, y); return min((pond(x, y) - 1) * 1.7, d - wide(s / STREAM.s[-1]) / 2)


def h(x, y):
    c = clearing(x, y, 3.6, 8); px = x / F(y); side = float(smooth(.8, 3.6, abs(px - 2.1)))
    z = c * (.40 * _n(x, y, .20, 3) + .14 + .045 * max(0, y - 4) + side * (.35 + .8 * max(0, _n(x, y, .11, 5)) + .03 * max(0, y - 6)))
    d, zs, s = STREAM.near(x, y); w = wide(s / STREAM.s[-1]) / 2; z += (zs + .10 - z) * float(smooth(w + 3.0, w + .2, d)) * float(smooth(3, 5, y))
    b = bank(x, y); z = z * float(smooth(.0, .9, pond(x, y) - 1)) if y < 6 else z
    return z - .55 * float(smooth(.12, -.45, b)) - 6 * float(smooth(40, 58, y))


_n = W._n


def ground_colour(q):
    n = fbm(q, .5, 4, 2); c = mix(np.tile(np.array(rgb("#2f8055")), (len(q), 1)), rgb("#12443f"), np.clip(.45 + n, 0, 1)); c = mix(c, rgb("#5fae62"), .55 * smooth(.15, .5, fbm(q, .9, 3, 8)))
    d = np.hypot(q[:, 0] * .80, (q[:, 1] + 1.3) * .74) + .7 * fbm(q, .7, 3, 6); c = mix(c, mix(np.tile(np.array(rgb("#6a7568")), (len(q), 1)), rgb("#46564f"), np.clip(.5 + 1.3 * fbm(q, 1.7, 4, 3), 0, 1)), .9 * smooth(3.9, 3.0, d))
    return mix(c, rgb("#3a4a44"), smooth(.35, .05, np.array([bank(a, b) if b < 45 else 9 for a, b in q[:, :2]])))


def bark(q, seed=0):
    c = mix(noisy("#41596a", "#1b2f3e", 1.6, 1.2)(q), rgb("#0f1d2a"), .55 * smooth(.25, .75, np.sin(np.arctan2(q[:, 1], q[:, 0]) * 13 + 4 * fbm(q * (1, 1, .35), .9, 2, seed))))
    return mix(c, rgb("#3f9a63"), .75 * smooth(.02, .40, fbm(q, 1.1, 3, 4 + seed) + .22 * smooth(2.6, 0, q[:, 2])) * smooth(5, .4, q[:, 2]))


def trunk(seed, H=10, r0=.50, roots=8, boughs=((3.6, 1), (4.7, -1), (5.8, 1)), fine=1.0):
    """an old tree: ridged trunk, roots like fingers, a few boughs"""
    r = random.Random(seed); w = lambda t, a: 1 + .16 * abs(math.sin(a * 3.5 + t * 5 + seed)) ** .7 + .07 * abs(math.sin(a * 8 - t * 11)) - .10
    o = [tube([(0, 0, -.5), (.12 * r.uniform(-1, 1), .05, .9), (.30 * r.uniform(-1, 1), 0, H * .28), (.45 * r.uniform(-1, 1), .1, H * .6), (.6 * r.uniform(-1, 1), 0, H)], [r0 * 1.75, r0 * 1.12, r0 * .90, r0 * .82, r0 * .9], seg=int(64 * fine), sub=16, twist=w)]
    for a in np.linspace(0, TAU, roots + 1)[:-1] + r.random():
        L = r0 * r.uniform(3.0, 4.6); a += r.uniform(-.2, .2); b = a + r.uniform(-.35, .35); o.append(tube([(r0 * .45 * math.cos(a), r0 * .45 * math.sin(a), 1.25 * r0 * 2.1), (r0 * 1.35 * math.cos(a), r0 * 1.35 * math.sin(a), .52 * r0 * 2), (L * .62 * math.cos(b), L * .62 * math.sin(b), .13), (L * math.cos(b), L * math.sin(b), -.14)], [r0 * .5, r0 * .42, r0 * .25, r0 * .08], seg=int(16 * fine), sub=8, twist=lambda t, q: 1 + .12 * math.sin(q * 3 + t * 6)))
    for z, s in boughs: o.append(tube([(0, 0, z), (s * 1.0, -.2, z + .45), (s * 2.1, -.35, z + .55), (s * 3.2, -.5, z + 1.3)], [r0 * .52, r0 * .36, r0 * .24, r0 * .07], seg=int(18 * fine), sub=8, twist=lambda t, q: 1 + .10 * math.sin(q * 3 + t * 9)))
    t = join(o); displace(t, .05, 3.2, 3, seed); paint(t, lambda q: bark(q, seed)); return t


def mushroom(c1, c2, gill, tall=1.0):
    """a toadstool 1 high: cap with a rolled edge and flat spots, folds that glow softly, a ring"""
    cap = lathe([(0, 1.0), (.16, .985), (.33, .88), (.46, .70), (.515, .56), (.505, .515), (.46, .53), (.30, .60), (0, .64)], seg=72, sub=8, rough=.36, coat=.25, emit=.10); paint(cap, vgrad(mix(rgb(c1), (0, 0, 0), .35), c1, .50, .86))
    g = grid(lambda u, v: ((.08 + .40 * v) * math.cos(u * TAU), (.08 + .40 * v) * math.sin(u * TAU), .615 - .085 * v ** 1.5 - (.018 if round(u * 144) % 2 else 0)), 144, 6, color=gill, emit=1.25)
    st = tube([(0, 0, -.08), (.03, 0, .20), (.01, 0, .62)], [.135, .085, .075], seg=24, twist=lambda t, a: 1 + .03 * math.sin(a * 9), rough=.7, emit=.12); paint(st, vgrad("#7fa9a0", "#f1f3df", 0, .5)); rg = lathe([(.075, .46), (.15, .40), (.155, .385), (.08, .43)], "#e9f0dc", seg=40, sub=4, rough=.6); o = [cap, g, st, rg]
    for a, t in ((.3, .30), (1.7, .42), (2.9, .33), (4.1, .47), (5.3, .36), (5.0, .12), (1.0, .60), (2.4, .64), (3.6, .68), (4.75, .66), (5.9, .62)):
        i = t / .7 * .47; z = float(np.interp(i, [0, .16, .33, .46], [1.0, .985, .88, .70])); sl = math.degrees(math.atan2(*( (.985 - .88, .17) if i < .33 else (.18, .13)))) if i > .16 else 6; q = .055 * (1.2 - t * .8); o.append(ell((q, q, .012), (i * math.cos(a), i * math.sin(a), z + .002), c2, n=14, rough=.6, emit=.25, rot=(0, sl, math.degrees(a))))
    o = join(o); place(o, scale=(1, 1, tall)); return lib_(o)


def door():
    """round door and a lit window of someone small"""
    o = [prism([(.24 * math.cos(a), .30 + .30 * math.sin(a)) for a in np.linspace(0, TAU, 30)[:-1]], .10, "#6d4632", bev=.03, rough=.7), prism([(.19 * math.cos(a), .30 + .25 * math.sin(a)) for a in np.linspace(0, TAU, 30)[:-1]], .12, "#a35f3a", bev=.02, rough=.6)] + [box((.012, .02, .46), (x, -.062, .30), "#5b3626", bev=.002, seg=1) for x in (-.09, 0, .09)] + [ell(.022, (.11, -.08, .28), "#ffd98a", n=10, emit=1)]
    o += [prism([(.12 * math.cos(a), .12 * math.sin(a)) for a in np.linspace(0, TAU, 24)[:-1]], .10, "#6d4632", bev=.02, loc=(.42, .03, .62)), prism([(.09 * math.cos(a), .09 * math.sin(a)) for a in np.linspace(0, TAU, 24)[:-1]], .12, "#ffc061", bev=.01, loc=(.42, .025, .62), emit=2.2), box((.17, .02, .014), (.42, -.04, .62), "#6d4632", bev=.002, seg=1), box((.014, .02, .17), (.42, -.04, .62), "#6d4632", bev=.002, seg=1)]
    return lib_(join(o))


def ridge(y, z, amp, color, seed, teeth=.10, x0=-4.2, x1=9.4, step=.055):
    """a wooded skyline far away, cut out like paper"""
    r = random.Random(seed); V, Q = [], []; x = x0
    base = lambda x: z + amp * (math.sin(x * .9 + seed) + .5 * math.sin(x * 2.3 + 2 * seed)) + .10 * amp * abs(x - MOON[0])
    while x < x1:                                            # fir after fir, of different height, some rounder
        w = step * r.uniform(.6, 1.5); t = teeth * r.uniform(.35, 1.15); k = r.random() < .3; P = [(0, 0), (.22, .30), (.17, .34), (.36, .66), (.33, .70), (.5, 1.0), (.67, .70), (.64, .66), (.83, .34), (.78, .30), (1, 0)] if not k else [(0, 0), (.08, .35), (.25, .55), (.5, .62), (.75, .52), (.93, .33), (1, 0)]
        for i, (a, c) in enumerate(P):
            b = base(x + a * w * 1.25); n = len(V); V += [(X(x + a * w * 1.25, y), y - .001 * len(V), Z(b + t * c, y)), (X(x + a * w * 1.25, y), y - .001 * len(V), Z(-.5, y))]
            if i: Q.append((n - 2, n, n + 1, n - 1))
        x += w
    o = make(V, Q, smooth_shade=False); o.data.materials.clear(); o.data.materials.append(material(1, 0, .5)); paint(o, lambda q: mix(np.tile(np.array(rgb(color[1])), (len(q), 1)), rgb(color[0]), smooth(Z(z - 1.0, y), Z(z + .1, y), q[:, 2]))); o.visible_shadow = False; return o


def world():
    R = start(); sky("#061c38", "#2a7f8c", "#1b6a78", .50, "#0d4260")
    sun(2.1, 30, 158, "#a8dcff", 2)                                            # the moon, from behind
    area((-7, -13, 9), (0, 1, 1), 900, "#6fb0f0", 6); area((9, -9, 8), (5, 3, 1), 420, "#7fe6d2", 6); area((0, -9, 2.4), (1, 1.5, 6.8), 300, "#6fd0d8", 2.4)       # and a little for the leaves above
    ground(h, ground_colour, rough=.9)
    # water: long low waves draw the moon out to a streak
    wa = grid(lambda u, v: (P0[0] - 3.4 + 6.8 * u, P0[1] - 2.2 + 4.4 * v, -.115 + .010 * math.sin((P0[1] + 4.4 * v) * 13 + 2.2 * math.sin(u * 9)) + .006 * math.sin(v * 71 + u * 23)), 90, 200, color="#0d4a5c", rough=.05, coat=1)
    st = STREAM.ribbon(lambda s: wide(s) + .5, "#17667a", 0, 22, rough=.10, coat=1); displace(st, .02, 3.5, 3, 2)
    # the valley behind the gap
    for y, z, a, c, s, t in ((96, 2.62, .16, ("#3d95a0", "#5fb6ba"), 4, .10), (82, 2.36, .12, ("#2f8090", "#58b0b6"), 1, .13), (68, 2.12, .10, ("#23687c", "#4fa6ae"), 7, .17), (56, 1.88, .07, ("#1a5468", "#469ca6"), 2, .22)): ridge(y, z, a, c, s, t * 1.5, step=.045 + t * .5)
    for x0, x1, z0, z1, y, m, s in ((-4.5, 9.5, 2.0, 3.0, 89, .55, 1), (-4.5, 9.5, 1.8, 2.75, 75, .60, 2), (-4.5, 9.5, 1.55, 2.5, 62, .60, 3), (-4.5, 9.5, 1.35, 2.25, 44, .55, 4), (-1.5, 6.5, 1.35, 2.05, 28, .34, 5), (-4, 9, 1.05, 1.75, 17, .22, 6), (-4, 1.2, .75, 1.25, 9.5, .16, 7), (3.2, 9, .8, 1.35, 10, .16, 8)): mist(x0, x1, z0, z1, y, "#8fdcd8", m, .42, s)
    # moon, its glow, thin clouds
    mo = ell((X(.50, 130),) * 3, (X(MOON[0], 130), 130, Z(MOON[1], 130)), n=90, emit=1.15); mo.data.materials[0] = material(rough=1, emit=1.15); paint(mo, lambda q: mix(np.tile(np.array(rgb("#f4fbff")), (len(q), 1)), rgb("#b9dcea"), .8 * smooth(.02, .38, fbm(q, .20, 3, 3))))
    for k, (rr, m) in enumerate(((1.15, .30), (2.5, .22))): veil(lambda u, v: (X(MOON[0] + rr * v * math.cos(u * TAU), 135), 135 + k, Z(MOON[1] + rr * v * math.sin(u * TAU), 135)), 60, 24, "#a5e4ee", lambda u, v: m * (1 - v) ** 1.8, .9)
    for x, z, w, y in ((3.05, 3.86, 1.0, 118), (1.55, 4.42, .75, 120), (.2, 3.7, .8, 122), (4.6, 4.5, 1.2, 121)):
        veil(lambda u, v: (X(x + (u - .5) * w * 2, y), y, Z(z + (v - .5) * .20 * w * (1 + .5 * math.sin(u * 7)) + .03 * math.sin(u * 11), y)), 60, 14, "#2e7488", lambda u, v: .85 * math.sin(math.pi * u) ** .8 * math.sin(math.pi * v) ** .8, .55)
    for _ in range(46): x, z = R.uniform(-3.5, 8), R.uniform(3.3, 5.3); (math.hypot(x - MOON[0], z - MOON[1]) > .9) and ell(X(R.uniform(.006, .014), 110), (X(x, 110), 110, Z(z, 110)), "#dff6ff", n=6, emit=2.2)
    # trees: big ones at the sides, thinner and paler rows towards the valley, a gap between
    T = [lib_(trunk(k + 5, boughs=b)) for k, b in enumerate((((3.4, 1), (4.6, -1), (5.6, 1)), ((3.9, -1), (5.0, 1)), ((3.2, -1), (4.4, 1), (5.7, -1)), ((4.4, 1), (5.2, -1))))]
    S = [lib_(trunk(k + 40, 13, .26, 5, ((6.0 + k, 1), (7.5, -1)), .4)) for k in range(3)]
    for x, y, s, k, r_ in ((-3.72, 1.7, 1.15, 0, 20), (-2.95, 5.6, 1.0, 1, 200), (-3.9, 9, 1.3, 2, 60), (-1.95, 11.5, 1.05, 3, 100), (-2.75, 15.5, 1.2, 0, 150), (5.3, 9.0, 1.05, 2, 20), (4.45, 14.5, 1.05, 1, 75), (6.9, 6.4, 1.25, 3, 40), (8.4, 10.5, 1.4, 0, 300), (7.3, 14.5, 1.3, 2, 210), (5.9, 18.5, 1.25, 3, 10)): a = X(x, y); inst(T[k], (a, y, h(a, y) - .1), r_, s)
    n = 0
    while n < 46:
        y = R.uniform(18, 40); x = R.uniform(-3.8, 9); gap = abs(x - 2.0 - .3 * R.random())
        if gap < 1.35 + (40 - y) * .035 or bank(X(x, y), y) < 1: continue
        a = X(x, y); inst(S[n % 3], (a, y, h(a, y) - .2), R.uniform(0, 360), R.uniform(1.0, 1.9)); n += 1
    # the tree with the bough over the pond
    old = join([trunk(21, 10, .52, 8, ((5.4, 1), (6.4, -1))), tube([(.0, 0, 2.35), (-.85, -.25, 2.72), (-1.75, -.38, 2.80), (-2.55, -.40, 3.02), (-3.2, -.42, 3.55)], [.30, .19, .15, .10, .03], seg=24, sub=10, twist=lambda t, a: 1 + .10 * math.sin(a * 4 + t * 9)), tube([(-2.1, -.40, 2.88), (-2.75, -.52, 2.78), (-3.25, -.6, 2.95)], [.08, .05, .012], seg=10, sub=6)])
    paint(old, lambda q: bark(q, 9)); a = X(3.62, 6); place(old, (a, 6.0, h(a, 6) - .05)); inst(door(), (a - .22, 5.06, h(a, 6) + .12), -6, 1.0); light((a + .15, 4.6, h(a, 6) + .8), 9, "#ffb35c", .1)
    # leaves above: a dark bough across the top, lighter clumps behind it
    K = [clump(k, 210) for k in range(3)] + [clump(9, 230, c=("#0f3a44", "#2c8070"))]
    for (x, y, z, r_, s, k) in ((-3.5, 1.0, 5.0, 10, 1.05, 3), (-2.6, .6, 5.45, 60, .9, 3), (-1.3, .8, 5.62, 200, .85, 3), (.1, 1.2, 5.70, 30, .8, 3), (1.3, .7, 5.74, 120, .75, 3), (3.75, .8, 5.42, 300, .95, 3), (4.7, .6, 5.25, 15, 1.1, 3), (6.3, .9, 5.35, 160, 1.1, 3), (7.8, .5, 5.0, 70, 1.15, 3), (-2.9, 4, 4.75, 40, 1.2, 0), (-1.9, 6, 5.0, 100, 1.2, 1), (4.25, 5.5, 4.7, 200, 1.25, 2), (5.6, 5, 4.7, 10, 1.4, 0), (7.4, 5, 4.55, 70, 1.5, 1), (-1.0, 9, 5.15, 20, 1.3, 2), (4.2, 11, 5.15, 80, 1.5, 0), (6.2, 11, 4.5, 170, 1.9, 2), (-3.4, 11, 4.4, 0, 1.8, 1), (8.6, 12, 4.4, 40, 2, 1), (-2.4, 15, 4.75, 90, 1.9, 0), (5.2, 17, 4.7, 30, 2.1, 1)): inst(K[k], (X(x, y), y, Z(z, y)), r_, s)
    for P in ([(-4.6, 1.4, 4.6), (-3.2, 1.0, 5.35), (-1.6, .8, 5.50), (.4, 1.0, 5.55)], [(6.2, .9, 5.6), (4.4, .8, 5.35), (3.0, .8, 5.55)]): b = tube(P, [.22, .16, .11, .05][:len(P)], seg=20, sub=8, twist=lambda t, a: 1 + .12 * math.sin(a * 4 + t * 8)); paint(b, lambda q: bark(q, 2))
    # vines with small lamps of dew
    lv = lib_(leaf(.17, .10, ("#1f7356", "#63cf96"), .5, n=(4, 6), thick=.004))
    for x, y, z, L, lit in ((-3.15, .9, 5.3, 1.5, 0), (-2.55, 1.6, 5.35, .95, 1), (3.15, 1.4, 5.3, .75, 0), (3.72, 1.3, 5.2, 1.35, 1), (5.2, 1.0, 5.1, 1.2, 0), (6.7, 1.2, 5.1, 1.9, 1), (7.7, 1.0, 5.0, 1.1, 0), (-1.95, 2.4, 5.4, .6, 0)):
        a, b, L = X(x, y), Z(z, y), L * F(y); tube([(a, y, b), (a + .08, y, b - L * .5), (a - .04, y, b - L)], .014, "#1f6b50", seg=6)
        for k in range(int(L * 9)): t = (k + .5) / int(L * 9); inst(lv, (a + .08 * math.sin(t * 3.1), y, b - L * t), 180 * (k % 2) + R.uniform(-35, 35), R.uniform(.7, 1.2) * (1.1 - .5 * t), 0, 35)
        if lit: ell(.052, (a - .04, y, b - L - .05), "#ffd58a", n=14, emit=3.2); light((a - .04, y - .15, b - L - .08), 5, "#ffc978", .1)
    # shafts of moonlight through the gap
    for t, f, w0, w1, y, m in (((2.75, 5.2), (.7, .9), .25, .95, 12, .20), ((3.3, 5.3), (2.2, .75), .16, .55, 9, .16), ((2.1, 5.3), (-1.2, 1.1), .20, .9, 15, .16), ((4.7, 5.3), (4.4, .6), .3, .9, 8, .16), ((-1.9, 5.3), (-2.9, .8), .2, .7, 10, .13), ((6.6, 5.2), (6.0, .5), .25, .9, 7, .12)): beam(t, f, w0, w1, y, "#a9ecec", m, .55)
    # toadstools in families, tall ones with a warm glow
    M = [mushroom("#d9568f", "#ffd9e6", "#ffc4d8"), mushroom("#2f9fb8", "#d8f8f6", "#a9f2f2"), mushroom("#7f62c9", "#e6dcff", "#cdbcff"), mushroom("#e08a3c", "#ffeccb", "#ffd79a", 1.1)]; glow = ("#ff9fc6", "#8fecf2", "#bda8ff", "#ffc06a")
    for x, y, k, fam in ((-3.0, 1.55, 0, ((0, 0, 1.15), (.62, -.35, .55), (.95, .2, .38), (-.5, -.5, .42))), (-2.35, 4.2, 3, ((0, 0, .95), (.55, -.2, .5), (-.45, -.25, .6), (.25, -.55, .32))), (2.98, 6.2, 2, ((0, 0, 1.45),)), (3.05, 5.1, 2, ((0, 0, .55), (.36, -.25, .36))),
                         (4.85, 5.8, 0, ((0, 0, 1.5), (.9, -.3, .8), (.4, -.75, .42))), (5.55, 1.6, 3, ((0, 0, 1.05), (.6, -.25, .62), (-.52, -.3, .5), (.2, -.6, .34))), (7.25, 1.9, 1, ((0, 0, 1.5), (.95, -.3, .85), (-.8, -.35, .65), (.1, -.9, .4))), (6.3, 6.3, 1, ((0, 0, 1.7), (1.0, -.3, .9))), (8.1, 5.2, 2, ((0, 0, 2.1), (-1.1, -.4, 1.0))),
                         (.35, 8.6, 1, ((0, 0, .9), (.5, -.2, .5), (-.4, .1, .55))), (-1.15, 7.0, 0, ((0, 0, .85), (.5, .1, .5))), (3.85, 10.5, 3, ((0, 0, 1.3), (.8, -.2, .7))), (-3.4, 8.2, 2, ((0, 0, 1.7), (.9, -.4, .8))), (4.95, -1.7, 1, ((0, 0, .60), (.36, -.12, .34), (-.3, -.2, .26))), (-1.75, -5.6, 1, ((0, 0, .40), (.24, .05, .25), (-.1, -.22, .18)))):
        a = X(x, y)
        for i, (dx, dy, s) in enumerate(fam): p, q = a + dx, y + dy; inst(M[k], (p, q, h(p, q) - .02), x * 50 + i * 90, (s, s, s * R.uniform(.9, 1.15)), R.uniform(-5, 5), R.uniform(-7, 7)); (i == 0 or s > .85) and light((p, q - .28 * s, h(p, q) + .40 * s), 15 * s * s, glow[k], .15 * s)
    # stones and lily pads
    ro = [lib_(ob) for ob in rocks_mossy()]
    for x, y, s in ((.72, 3.0, 1.5), (1.05, 2.45, .9), (1.75, 1.95, 1.0), (2.55, 1.85, .8), (3.4, 1.9, 1.3), (4.4, 2.2, 1.0), (1.35, 5.2, 1.6), (.95, 4.7, 1.0), (3.0, 7.6, 1.3), (1.45, 8.2, 1.4), (2.75, 10.6, 1.8), (1.2, 12.5, 2.0), (3.3, 15, 2.2), (1.9, 19, 2.4), (-2.0, 3.0, 1.1), (-3.35, 3.2, 1.5), (5.05, 3.5, 1.5), (6.4, 1.2, 1.8), (7.9, .2, 2.0), (-3.5, -.6, 1.0), (2.18, 9.0, .8), (2.05, 7.7, .8), (2.35, 11.6, 1.0)): a = X(x, y); inst(ro[int(s * 10) % 4], (a, y, max(h(a, y), -.15) - .03 * s), x * 130, s)
    pad = place(prism([(0, 0)] + [(.30 * math.cos(a), .30 * math.sin(a)) for a in np.linspace(.22, TAU - .22, 34)], .016, "#ffffff", bev=.006), rot=(-90, 0, 0)); paint(pad, lambda q: mix(mix(np.tile(np.array(rgb("#3a9a62")), (len(q), 1)), rgb("#1f6a50"), smooth(.05, .30, np.hypot(q[:, 0], q[:, 1]))), rgb("#7fd08c"), .5 * smooth(.85, 1, np.cos(np.arctan2(q[:, 1], q[:, 0]) * 9)))); pad = lib_(pad)
    for x, y, s in ((2.13, 2.62, 1.1), (2.75, 3.1, 1.25), (3.05, 2.5, .8), (1.35, 3.9, .9), (3.75, 3.3, 1.3), (4.25, 2.9, .9), (3.35, 4.3, 1.1), (1.75, 4.6, .8)): inst(pad, (X(x, y), y, -.093), x * 190, s)
    lot = lib_(join([place(leaf(.17 + .03 * k, .085, ("#ff9ccb", "#ffe6f2"), -.9 + .35 * k, .2, n=(6, 8), thick=.004), (0, 0, .02), (0, 0, a * 360 / 8 + 22 * k)) for k in range(3) for a in range(8)] + [ell(.035, (0, 0, .06), "#ffe08a", n=12, emit=1.2)]))
    for x, y in ((2.80, 3.2), (3.78, 3.35), (4.3, 2.95)): inst(lot, (X(x, y), y, -.08), x * 60, 1.25)
    fs = []
    for i in range(4): r = random.Random(i + 20); fs.append(prism([(math.cos(a) * .34 * r.uniform(.8, 1.15), math.sin(a) * .27 * r.uniform(.8, 1.15)) for a in np.linspace(0, TAU, 9)[:-1]], .12, bev=.03, bseg=3, rough=.85)); place(fs[-1], rot=(-90, 0, 0), loc=(0, 0, -.052)); displace(fs[-1], .012, 5, 3, i); paint(fs[-1], noisy("#6f827f", "#4a5f61", 5, 1.2, i)); lib_(fs[-1])
    for x, y, s, k in ((1.9, 1.35, 1.0, 0), (1.35, .75, 1.15, 1), (.75, .1, 1.0, 2), (1.6, -.15, .9, 3), (.1, -.65, 1.2, 0), (.95, -.95, 1.0, 1), (-.6, -1.35, 1.05, 2), (.25, -1.75, 1.2, 3), (-1.2, -2.2, 1.1, 1), (-.2, -2.8, 1.25, 0), (1.15, -2.3, .8, 2), (-.9, -3.6, 1.1, 3), (.3, -4.0, 1.15, 1), (-1.75, -1.0, .8, 0), (-2.2, .2, .9, 3), (3.0, .4, .95, 2), (3.4, -.9, .8, 1)): inst(fs[k], (x, y, .008), x * 170, s)
    lt = [lib_(leaf(.16, .085, c, .15, n=(5, 7), thick=.003)) for c in (("#3a6a55", "#6fae7c"), ("#6a5a3e", "#a58a55"), ("#2f5a58", "#5f9a92"))]; r = random.Random(6)
    for cx, cy, n in ((-2.0, .9, 12), (-.4, 1.2, 9), (2.9, -.6, 12), (-1.6, -1.9, 10), (1.9, -2.6, 12), (.2, -4.6, 12), (.8, .6, 7)):
        for _ in range(n): inst(r.choice(lt), (cx + r.gauss(0, .5), cy + r.gauss(0, .35), .018), r.uniform(0, 360), r.uniform(.6, 1.15), r.uniform(-14, 14), r.uniform(-12, 6))
    # a fallen log, reeds, ferns, leaves and flowers in groups
    lg = join([tube([(-1.7, 0, 0), (0, .05, .04), (1.7, 0, 0)], [.36, .33, .31], seg=48, sub=14, caps=False, twist=lambda t, a: 1 + .08 * abs(math.sin(a * 6 + t * 3))), tube([(.5, 0, .2), (.75, -.2, .65), (.80, -.3, .9)], [.13, .09, .07], seg=14)]); paint(lg, lambda q: bark(q * (1, 1, 1) + (0, 0, .8), 3)); en = [lathe([(0, .02), (.30, .02), (.31, 0)], "#8f8a68", seg=40, sharp=True, rough=.9)] + [ring(q, .012, "#5d6450", n=40, seg=6) for q in (.07, .14, .21, .27)]; en = place(join(en), (-1.70, 0, 0), (0, -90, 0)); lg = lib_(join([lg, en]))
    a = X(5.6, 3.9); inst(lg, (a, 3.9, h(a, 3.9) + .25), 24, 1.0); a = X(-1.75, 8.8); inst(lg, (a, 8.8, h(a, 8.8) + .25), -18, 1.0)
    FE = [fern(k) for k in range(3)]; ok = lambda x, y: math.hypot(x * .80, (y + 1.3) * .74) > 3.55 and bank(x, y) > .22 and (y > 1.3 or x < -2.5 or x > 4.0 or y < -4.9)
    def group(ob, cx, cy, n, w, s, sink=.02):
        a = X(cx, cy)
        for _ in range(n):
            for _t in range(25):
                x, y = a + R.gauss(0, w), cy + R.gauss(0, w * .7)
                if ok(x, y): inst(R.choice(ob), (x, y, h(x, y) - sink), R.uniform(0, 360), s * R.uniform(.7, 1.15)); break
    for x, y, s in ((-2.72, -2.0, 1.15), (-2.55, -3.1, .9), (5.2, -3.6, 1.0), (6.1, -3.2, 1.2), (-1.85, -5.2, .75), (1.85, -5.0, .8), (1.15, -7.0, .5), (-.9, -7.3, .5)): inst(FE[int(abs(x) * 10) % 3], (x, y, h(x, y) - .03), x * 99, s)            # dark, close to the eye
    for x, y, n, w, s in ((-3.35, .8, 4, .5, 1.1), (-2.55, 2.6, 4, .5, .9), (-1.7, 4.8, 4, .6, .9), (-.6, 5.4, 4, .7, .9), (.35, 6.2, 3, .5, .9), (-2.6, 7.5, 6, .9, 1.2), (4.2, 1.7, 3, .4, .9), (6.5, 3.2, 6, .8, 1.2), (4.9, 4.6, 4, .6, 1.1), (7.8, 3.4, 6, .8, 1.3), (6.2, -.6, 4, .6, 1.0), (7.9, -1.2, 4, .5, 1.1), (3.35, 8, 4, .7, 1.1), (1.2, 9.6, 4, .7, 1.1), (-1.0, 11, 6, 1, 1.3), (5.0, 11, 7, 1.2, 1.5), (3.9, 13, 5, 1, 1.4), (-3.4, 12, 6, 1, 1.5), (.8, 15, 5, 1, 1.4), (7, 10, 7, 1.4, 1.6)): group(FE, x, y, n, w, s)
    hosta = lib_(join([place(leaf(.52, .27, ("#1d6a55", "#5cc79a"), .75, veins=1, n=(14, 26), thick=.006), (0, 0, .02), (0, -32 + 14 * (k % 3), k * 40)) for k in range(9)])); cl = lib_(join([place(leaf(.09, .085, ("#2f9262", "#7fdc94"), .1, n=(4, 5), thick=.003), (dx, dy, .10 + .03 * (j % 2)), (0, -8, 120 * k + 40 * j)) for j, (dx, dy) in enumerate(((0, 0), (.17, .06), (-.13, .12), (.04, -.17), (-.17, -.08), (.22, -.13), (.05, .22))) for k in range(3)]))
    for x, y, n, w, s in ((-2.75, .9, 3, .35, .9), (-2.1, 3.5, 3, .4, .9), (3.25, 1.75, 2, .3, .8), (5.1, 1.4, 4, .5, 1.1), (6.9, .6, 4, .6, 1.1), (.1, 4.9, 3, .5, .8), (-1.2, 3.9, 3, .5, .8), (4.2, 4.4, 3, .4, 1), (2.9, 5.6, 2, .3, .8), (8.0, -.2, 4, .6, 1.2), (-3.3, -1.6, 3, .4, 1)): group([hosta], x, y, n, w, s)
    for x, y, n, w, s in ((-3.0, .0, 9, .5, 1), (-2.4, 1.9, 9, .5, 1), (-.8, 3.2, 10, .8, 1), (.4, 3.4, 8, .5, 1), (5.0, .2, 12, .7, 1.1), (6.2, -1.6, 12, .8, 1.1), (4.3, .6, 8, .5, 1), (-1.6, -5.2, 7, .4, .7), (1.6, -5.4, 9, .5, .7), (-.6, -6.6, 12, .5, .6), (.7, -6.9, 12, .5, .6), (-1.3, -7.2, 9, .3, .6), (7.4, 2.9, 10, .7, 1.2), (-1.9, 6, 9, .8, 1.2)): group([cl], x, y, n, w, s, 0)
    G = [tuft(("#1f7352", "#66d19a"), 10, .34) for _ in range(4)]; scatter(G, 900, h, (-9, 18), (-11, 16), (.6, 1.4), lambda x, y: ok(x, y) and _n(x, y, .5, 7) > .04)
    re = [lib_(join([tube([(R.uniform(-.12, .12), R.uniform(-.08, .08), -.1), (dx * .3, 0, L * .5), (dx, 0, L)], [.012, .010, .002], "#3f9a6c", seg=5, sub=4) for dx, L in [(R.uniform(-.3, .3), R.uniform(.6, 1.15)) for _ in range(9)]] + [ell((.028, .028, .10), (.02, 0, 1.0), "#7a5138", n=12), tube([(0, 0, 0), (.02, 0, 1.15)], .008, "#3f9a6c", seg=5, sub=2)])) for _ in range(2)]
    for x, y, s in ((4.35, 4.9, 1.0), (4.75, 3.2, 1.0), (4.95, 3.0, .8), (1.02, 4.0, .75), (4.55, 4.4, 1.1)): a = X(x, y); inst(re[int(x * 10) % 2], (a, y, -.12), x * 70, s)
    fl = [flower(c, "#fff4c4", .30, .55) for c in ("#8fe6f2", "#ff9fd0", "#b9a6ff")]
    for i, (x, y, n, w) in enumerate(((-2.9, 3.3, 7, .5), (-1.5, 5.8, 7, .6), (4.45, 1.2, 8, .5), (6.0, 2.6, 9, .6), (3.0, 7.2, 6, .5), (.7, 7.2, 6, .6), (7.4, -.3, 8, .6), (-3.35, .1, 5, .4), (5.6, 6.8, 8, .7))): group([fl[i % 3]], x, y, n, w, 1.25)
    # someone looks out of the dark; fireflies, warm, away from the middle
    for x, y, z in ((-2.38, 9.5, 2.55), (5.95, 9, 2.6), (7.75, 8, 1.95)):
        a, b = X(x, y), Z(z, y)
        for s in (-1, 1): ell((.07, .03, .085), (a + s * .11, y, b), "#ffd65a", n=16, emit=2.2); ell((.022, .02, .06), (a + s * .11, y - .028, b), "#10100a", n=10)
    for _ in range(110):
        y = R.uniform(0, 20); x = R.uniform(-3.6, 8.2)
        if not (-1.9 < x < 1.9 and R.random() < .8): ell(R.uniform(.010, .020) * F(y) ** .6, (X(x, y), y, Z(R.uniform(.7, 3.6), y)), R.choice(("#ffd77a", "#ffe9a8", "#ffd77a", "#b4ffda")), n=8, emit=5)
    return dict(fog=("#2b8790", 20, .030, .60), skyfog=.35, ev=.62)


def rocks_mossy():
    out = []
    for i in range(4):
        r = random.Random(i + 3); e = ell((.30, .24, .19), n=44, rough=.85, e1=.62, e2=.70); displace(e, .15, 2.6, 2, i + 2); displace(e, .025, 11, 2, i); me = e.data; nn = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("normal", nn); nz = nn.reshape(-1, 3)[:, 2]
        paint(e, lambda q: mix(noisy("#6b8288", "#33505a", 5, 1.1)(q), rgb("#4aa56a"), .9 * smooth(.45, .75, (nz if len(q) == len(nz) else 0 * q[:, 0]) + .5 * fbm(q, 4, 2, i)))); out.append(e)
    return out
