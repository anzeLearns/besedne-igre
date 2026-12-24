"""World "prelaz": the snowy mountain pass of Roparica Zala on a rosy evening, in the carved style.  The pass ends at
an edge; a rope bridge leads over to a hut on its rock, and far below a frozen river winds through the valley."""
from kit import *
import kit
from carved import loft, cham, limb, slab, xf, timber

SNOW, SNOW2, LOG, LOG2, DARK, ROCK, ROCK2 = "#e2ebf8", "#a4bce4", "#8f5a4a", "#74463f", "#3a2a4c", "#6f83b8", "#4d5f98"
SUN = (2.08, 2.62)                                          # where the sun stands on the stage plane
BA, BB = (-3.65, 4.3, .02), (-6.55, 18.6, .55)              # both ends of the bridge
ISLE = (-7.0, 23.0)                                         # the rock with the second hut


def edge(px): return 4.35 + .5 * float(smooth(-2.3, -.9, px)) + 60 * float(smooth(3.5, 5.0, px)) + .32 * math.sin(px * 2.3) + .16 * math.sin(px * 5.1)


def h(x, y):
    px = x * D / max(y + D, 1); c = clearing(x, y, 4, 9); side = float(smooth(4.0, 6.5, px)) * float(smooth(2, 12, y))
    z = c * (.16 * noise.fractal(Vector((x * .20, y * .28, 29)), 1, 2, 3) + .05) + side * (.5 + .07 * max(y - 6, 0)) + .35 * float(smooth(-1.6, -3.4, px)) * c * float(smooth(9, 3, abs(y - 0)))
    return z - 9 * float(smooth(0, 1.5, y - edge(px)))


def triglav(x, z, k):
    """the painted mountain with three heads, evening light from the right; few contrasts, it stands behind the cowboy"""
    r_, L, S, M, y = "#7f98cc", "#f2c4c4", "#8aa4d8", "#b9c8ea", 97; q = lambda P, c, e, d=0: flat([(x + a * k, z - b * k) for a, b in P], c, e, y - d)
    q([(-470, 0), (-392, -96), (-330, -128), (-268, -232), (-218, -300), (-172, -226), (-134, -270), (-60, -392), (-6, -448), (44, -398), (96, -310), (134, -280), (176, -322), (214, -296), (268, -204), (340, -140), (404, -84), (480, 0)], S, .60)
    for P, c in (([(-6, -448), (44, -398), (96, -310), (134, -280), (110, -200), (150, -90), (60, 0), (10, -120), (30, -240), (-10, -330)], L), ([(-6, -448), (-10, -330), (30, -240), (10, -120), (60, 0), (-120, 0), (-100, -150), (-60, -240), (-60, -392)], M), ([(-218, -300), (-172, -226), (-134, -270), (-180, -150), (-240, -60), (-200, -170)], L), ([(176, -322), (214, -296), (268, -204), (340, -140), (404, -84), (480, 0), (330, 0), (250, -110), (210, -200)], L), ([(176, -322), (210, -200), (250, -110), (330, 0), (60, 0), (150, -90), (110, -200), (134, -280)], M),
                 ([(-134, -270), (-60, -392), (-60, -240), (-100, -150), (-150, -120)], "#9db2e0"), ([(-392, -96), (-330, -128), (-268, -232), (-290, -120), (-340, -30)], "#a4b8e4")): q(P, c, .66 if c == L else .62, .4)
    for R in ([(-60, -240), (-10, -330), (4, -250), (-30, -170), (-22, -90), (-70, -60), (-100, -150)], [(30, -240), (76, -300), (92, -220), (70, -150), (96, -70), (50, -40), (10, -120)], [(-268, -232), (-228, -190), (-250, -110), (-300, -60), (-330, -128)], [(210, -200), (250, -190), (292, -100), (270, -50), (240, -110)], [(134, -200), (166, -240), (190, -160), (176, -80), (150, -90)]):
        q(R, r_, .58, .8); q([R[0], R[1], R[2], ((R[2][0] + R[-1][0]) / 2, (R[2][1] + R[-1][1]) / 2)], "#93a9d8", .60, 1.2)
    E = [(-6, -448), (44, -398), (96, -310), (134, -280), (176, -322), (214, -296), (268, -204), (340, -140)]; q(E + [(a - 5, b + 9) for a, b in E[::-1]], "#fbe6e0", .78, 1.6)



FOLDS = (.0, -.12, -.44, -.04)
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
            carve(loft([P(i, a), P(i, b)]), lambda q, m, c=c: sh(c, s + (.05 if m[2] > .12 else -.10 if m[2] < -.12 else 0)), "matte", .009 if len(cut) == 2 else .004, .4, .10, 25)
    if fringe:
        a, b = S[-1][0], S[-1][2]; t = A(E[-1][2])
        for k in range(7): p, q = lerp(a, b, (k + .06) / 7), lerp(a, b, (k + .94) / 7); carve(spike(p, q, lerp(p, q, .5) + t * fringe * (1 if k % 2 else .72), .03), sh(col, .1 if k % 2 else -.1), "matte", 0, 0, 0)


def pole(cols, seed=0):
    """leaning pole with tattered scarves, the wind blows to the right"""
    r = random.Random(seed)
    with Block() as b:
        carve(limb([(0, 0, -.4), (.02, 0, 1.4), (-.02, 0, 2.75)], [.10, .085, .068], 8), "#8a5648", "wood", .010, .5, .3); lump_(ring_(7, .12, .11, None, -.02), 2.73, .14); lump_(ring_(9, .46, .36, r), -.05, .26)
        for i, c in enumerate(cols):
            z = 2.45 - i * .62; m = (1, .8, .9)[i]; P = [(0, 0, z), (.42 * m, -.10, z + .10), (.86 * m, .06, z - .05), (1.30 * m, -.08, z + .14), (1.62 * m, .04, z + .06)]
            ribbon([(p, w, (1, 0, .05)) for p, w in zip(P, (.13, .17, .15, .18, .12))], c, .02, [(1, .3, .6, "#eef4fb")], .13)
            carve(loft([[(math.cos(TAU * k / 9) * .135, math.sin(TAU * k / 9) * .135, z + dz) for k in range(9)] for dz in (-.15, .15)]), sh(c, -.12), "matte", .012, .5, .2)
    return b.ob


def rocky(p, q): return rgb(SNOW) if q[2] > .52 else rgb(ROCK) if q[0] < .15 else rgb(ROCK2)


def lump_(P, z, hh, col=SNOW, col2=SNOW2):
    """cushion of snow over an outline"""
    c = np.mean(P, axis=0); f = lambda s, dz: [(c[0] + (x - c[0]) * s, c[1] + (y - c[1]) * s, z + dz) for x, y in P]
    return carve(loft([f(.96, -.03), f(1.05, hh * .30), f(.84, hh * .82), f(.45, hh)]), lambda p, n: rgb(col) if n[0] < .35 else rgb(col2), "snow", .012, .3, .25, 25)


def ring_(n, rx, ry, r=None, x=0, y=0): return [(x + math.cos(TAU * i / n) * rx * (r.uniform(.85, 1.15) if r else 1), y + math.sin(TAU * i / n) * ry * (r.uniform(.85, 1.15) if r else 1)) for i in range(n)]


def fir(seed, hh=5.0, tiers=6, c="#2f5088", c2="#203a70", snow=.62):
    """fir with ragged tiers, each under its own load of snow"""
    r = random.Random(seed); n = 16
    with Block() as b:
        turned([(.17, -.3), (.13, .9)], 7, "#543a50", "wood", bev=0); w0 = hh * .26
        for i in range(tiers):
            t = i / tiers; w = w0 * (1 - t) ** .85 + .10; z = hh * (.13 + .80 * t); d = hh / tiers * 1.55; a = r.random(); jag = [r.uniform(.86, 1.12) for _ in range(n)]; lean = r.uniform(-.04, .04)
            R = lambda q, dz, k, up=0: [((math.cos(TAU * (j + a) / n) * q * (1 + k * (.13 if j % 2 else -.13)) * (jag[j] if k else 1) + lean), math.sin(TAU * (j + a) / n) * q * (1 + k * (.13 if j % 2 else -.13)) * (jag[j] if k else 1), z + dz + (up * (-1 if j % 2 else 1))) for j in range(n)]
            tone = lambda p, q: rgb(c) if q[0] < .2 and q[2] > -.4 else rgb(c2)
            carve(loft([R(w * .35, d * .10, 0), R(w * .72, d * .02, .6), R(w, -d * .10, 1, d * .05), R(w * .70, d * .24, .7, d * .03), R(w * .10, d * .80, 0)]), tone, "leaf", 0, 0, .5)
            k = snow * r.uniform(.8, 1.15); carve(loft([R(w * .30, d * .30, 0), R(w * (.60 + .28 * k), d * (.30 - .26 * k), 1.0, d * .10), R(w * (.56 + .24 * k), d * (.42 - .22 * k), .8, d * .07), R(w * .14, d * .86, 0), R(.015, d * .95, 0)]), lambda p, q: rgb(SNOW) if q[0] < .25 else rgb("#93aede"), "snow", 0, 0, .18)
    return b.ob


def log(a, b, r_, c, ends="#d8a271", n=9):
    p = carve(limb([a, b], [r_, r_ * .97], n, up=(0, 0, 1) if abs(b[2] - a[2]) < .5 * math.dist(a, b) else (0, 1, 0), roll=.2), c, "wood", .010, .45, .2, 50); p.C[-2] = p.C[-1] = rgb(ends); return p


def hut(seed=1, smoke=True):
    """log cabin under a thick roof of snow, front to -Y, middle of the wall at the origin"""
    r = random.Random(seed); w, d, rows, q = 1.85, 2.8, 9, .150
    with Block() as b:
        cube((-w + .04, .02, -.4), (w - .04, d - .02, .10 + rows * q * 1.84 + .22), DARK, "wood", 0, 0, .2)
        for i in range(rows):
            z = .10 + i * q * 1.84; c = tuple(A(rgb(LOG if i % 2 else LOG2)) * r.uniform(.88, 1.12))
            for y in (0, d): log((-w - .30 - r.uniform(0, .06), y, z), (w + .30 + r.uniform(0, .06), y, z), q, c)
            for s in (-1, 1): log((s * w, -.32 - r.uniform(0, .05), z + q * .92), (s * w, d + .3, z + q * .92), q, c); wire([(s * w - .05, -.375, z + q * .92), (s * w + .05, -.375, z + q * .98)], .008, "#a8704e", "wood")
        H = .10 + rows * q * 1.84; T = 1.55
        for i in range(8): z = H - .04 + (i + .5) * T / 8; k = (w + .10) * (1 - (i + .5) / 8); bar((-k, -.02, z), (k, -.02, z), T / 8 - .012, .10, tuple(mix(rgb(LOG), rgb(LOG2), r.random())), up=(0, -1, 0), grain=3, nails=(.05, .95))
        window(0, H + .52, .46, .46, -.09, LOG2, "#ffb347", 1.0, r=r, top="#b5785a", curtain=None)
        an = math.atan2(T + .50, w + .72)
        for s in (-1, 1):
            bar((0, -.72, H + T + .02), (s * (w + .74), -.72, H - .60), .22, .10, "#a8704e", up=(0, -1, 0), grain=2); [bar((s * (w + .5) * t, -.75, H + T - .02 - (T + .62) * t * .88), (s * (w + .5) * t, .1, H + T - .02 - (T + .62) * t * .88), .13, .13, LOG2, bev=.015) for t in (.25, .62, .96)]
            carve(slab([(0, H + T + .06), (s * (w + .74), H - .54), (s * (w + .74), H - .64), (0, H + T - .06)][::s], d + 1.3), LOG2, "wood", .010, .4, .1).at((0, d / 2 - .1, 0))
            m = 13; R = []                                    # the snow: a wavy lip hangs over the eaves
            for j in range(m):
                y = -.86 + (d + 1.55) * j / (m - 1); o = .06 * math.sin(j * 1.7 + s) + r.uniform(-.03, .03); e = .03 * math.sin(j * 1.1); R.append([(x * s, y, z) for x, z in ((0, H + T + .07), (0, H + T + .46 + e), (.35, H + T + .33 + e), (w * .55, H + T * .46 + .40 + e), (w + .45, H - .02 + e), (w + .80 + o, H - .34), (w + .84 + o, H - .56), (w + .70, H - .60 + o * .5))])
            carve(loft(R), lambda p, k: rgb(SNOW) if k[0] < .3 or k[1] < -.6 else rgb("#9ab4e2"), "snow", .03, .35, .12, 30)
            for i in range(9): y = -.80 + i * .44; l = r.uniform(.12, .40); carve(limb([(s * (w + .78), y, H - .54), (s * (w + .78), y, H - .58 - l)], [.045, .003], 5), "#cfe2f8", "wet", 0, 0, 0)
            for i in range(8): t = (i + r.uniform(.1, .6)) / 8.5; l = r.uniform(.08, .30) * (1.2 - abs(t - .5)); z = H + T - .02 - (T + .56) * t; carve(limb([(s * (w + .74) * t, -.80, z), (s * (w + .74) * t, -.80, z - l - .06)], [.042, .003], 5), "#cfe2f8", "wet", 0, 0, 0)
        for i in range(6): z = H + .3 + i * .36; k = .30 + r.uniform(-.015, .015); cube((1.05 - k, 1.5 - k, z), (1.05 + k, 1.5 + k, z + .345), ("#6a5a80", "#5a4c72")[i % 2], "stone", .03, .5, .1)
        cube((.70, 1.15, H + 2.46), (1.40, 1.85, H + 2.58), "#75658a", "stone", .025); lump_([(.72, 1.17), (1.38, 1.17), (1.38, 1.83), (.72, 1.83)], H + 2.58, .20)
        window(-.72, 1.30, .95, .82, -.17, "#b5785a", "#ffb347", 1.1, (3, 2), shutters="#5a7aa8", r=r); lump_([(-1.36, -.48), (-.08, -.48), (-.08, -.18), (-1.36, -.18)], .80, .13)
        for i in range(4): bar((.68 + i * .21, -.16, .05), (.68 + i * .21, -.16, 1.76), .20, .08, "#5a7aa8", up=(0, -1, 0), grain=2)
        for z in (.45, 1.40): bar((.60, -.215, z), (1.40, -.215, z), .12, .04, "#4a6694", up=(0, -1, 0), nails=(.12, .5, .88))
        for s in (-1, 1): bar((1.0 + s * .47, -.17, 0), (1.0 + s * .47, -.17, 1.84), .13, .14, "#b5785a", up=(0, -1, 0))
        bar((.42, -.18, 1.90), (1.58, -.18, 1.90), .15, .18, "#b5785a", up=(0, -1, 0)); lump_([(.40, -.32), (1.60, -.32), (1.60, -.12), (.40, -.12)], 1.96, .09); R = [(1.0 + .17 * math.cos(a), -.26, 1.36 + .17 * math.sin(a)) for a in np.linspace(0, TAU, 14)]; wire(R, .045, "#3f6b58", "leaf", 6); board([(.92, 1.18), (1.0, 1.24), (1.08, 1.18), (1.05, 1.08), (1.0, 1.14), (.95, 1.08)], .03, "#c8384a", "matte", -.30, 0)
        cube((.35, -.75, -.1), (1.65, -.30, .08), "#7c8cb8", "stone", .02); lump_([(.36, -.74), (1.64, -.74), (1.64, -.55), (.36, -.55)], .07, .06)
        for j in range(5):                                       # firewood along the wall
            for i in range(7 - (j % 2)): x = -w - .52 - .0; log((x + r.uniform(-.03, .03) - .30, .25 + (i + (j % 2) * .5) * .27, .13 + j * .235), (x + .30, .25 + (i + (j % 2) * .5) * .27, .13 + j * .235), .125, "#7a5048", "#e0b080", 7)
        lump_([(-w - .90, .10), (-w - .12, .10), (-w - .12, 2.1), (-w - .90, 2.1)], 1.22, .18)
    return b.ob


def bridge_():
    """planks on four ropes from the pass to the rock"""
    r = random.Random(8); a, b_ = A(BA), A(BB); L = np.linalg.norm(b_ - a); x = (b_ - a) / L; s_ = A((x[1], -x[0], 0)); s_ /= np.linalg.norm(s_); at = lambda t, s=0, up=0: a + (b_ - a) * t + s_ * s + A((0, 0, up - 3.6 * t * (1 - t) * .62)); n = 40; w = .72
    with Block(True):
        for i in range(n):
            if i in (13, 27): continue                        # two planks are missing
            t = (i + .5) / n; k = r.uniform(-.03, .03); bar(at(t, -w - r.uniform(0, .08), k), at(t, w + r.uniform(0, .08), -k), L / n * .80, .06, "#a8705a" if i % 3 else "#8f5a50", up=(0, 0, 1), grain=2, nails=(.06, .94), tone=.16)
            if i % 5 in (1, 2): p = at(t, r.uniform(-.4, .4), .03); lump_([(p[0] + u * .34, p[1] + v * .15) for u, v in ((-1, -1), (.8, -1), (1, 0), (.7, 1), (-.9, 1))], p[2], .07)
        T = np.linspace(0, 1, 15)
        for s in (-1, 1):
            rope([at(t, s * w, 1.12 - .20 * math.sin(math.pi * t)) for t in T], .052, "#dcb070", step=.10, lay=.30); rope([at(t, s * (w - .06), -.06) for t in T], .045, "#b98d5c", step=.12, lay=.30)
            for i in range(1, 20):
                t = i / 20; p, q = at(t, s * w, 1.10 - .20 * math.sin(math.pi * t)), at(t, s * (w - .04), -.03); wire([p, (p + q) / 2 + s_ * s * .02, q], .017, "#dcb070", "matte", 5); carve(limb([p - x * .05, p + x * .05], [.075, .075], 7, up=(0, 0, 1)), "#c4965a", "matte", 0, 0, .1)
        for j, (t, s, c) in enumerate(((.10, 1, "#4f7fba"), (.22, -1, "#ffb52e"), (.30, 1, "#cf2140"), (.46, -1, "#8fc7e6"), (.56, 1, "#ffb52e"))):       # scraps of Zala's scarves on the ropes
            q = at(t, s * w, 1.02 - .20 * math.sin(math.pi * t)); k_ = len(PILE); ribbon([((0, 0, 0), .10, (1, 0, -.3)), ((.24, -.07, -.05), .12, (1, 0, -.2)), ((.50, .05, -.16), .10, (1, 0, -.3)), ((.72, -.04, -.19), .08, (1, 0, -.1))], c, .015, [(1, .3, .6, "#eef4fb")], .09); move(PILE[k_:], tuple(q), (0, 0, 10 * j))
        for e, up in ((a, .0), (b_, .0)):
            for s in (-1, 1):
                p = e + s_ * s * (w + .06); bar(p + A((0, 0, -.6)), p + A((0, 0, 1.62)), .24, .24, "#8a5648", up=(0, -1, 0), bev=.03, grain=3, st=5, jit=.015); [carve(loft([rg(9, .20, z, x=p[0], y=p[1]) for z in (p[2] + v, p[2] + v + .055)]), "#dcb070", "matte", .008, .3, .1) for v in (.98, 1.045, 1.11, 1.175)]
                lump_([(p[0] + u * .16, p[1] + v * .16) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], p[2] + 1.60, .17)


def cairn(seed):
    r = random.Random(seed); z = 0
    with Block() as b:
        for i in range(5): q = .36 * (1 - i * .16); boulder(q, seed * 7 + i, ("#9aa0c4", "#8288b0", "#a8a4c0")[i % 3], flat=.50).at((r.uniform(-.04, .04), r.uniform(-.04, .04), z + q * .10), (0, 0, r.uniform(0, 90))); z += q * .50
        lump_(ring_(7, .15, .14, r), z - .02, .11); lump_(ring_(9, .56, .42, r), -.06, .16)
    return b.ob


def sled():
    with Block() as b:
        for s in (-1, 1):
            wire([(-.75, s * .27, .03), (.5, s * .27, .03), (.78, s * .27, .12), (.92, s * .27, .34), (.80, s * .27, .48)], [.028] * 5, "#c4554a", "wood", 6); [bar((x, s * .27, .03), (x, s * .24, .30), .06, .05, LOG2, up=(0, -1, 0)) for x in (-.55, 0, .45)]
        for i in range(5): bar((-.78, -.24 + i * .12, .32), (.66, -.24 + i * .12, .32), .105, .04, "#b87a58", grain=2, nails=(.08, .92))
        for i, (y, z) in enumerate(((-.16, .43), (.0, .43), (.16, .43), (-.08, .57), (.08, .57), (0, .71))): log((-.62 + .03 * i, y, z), (.42 - .02 * i, y, z), .082, "#7a5048", "#e0b080", 7)
        for x in (-.38, .22): wire([(x, -.27, .33), (x, -.27, .48), (x, -.12, .72), (x, 0, .81), (x, .12, .72), (x, .27, .48)], .018, "#dcb070", "matte", 5)
        lump_([(-.5, -.07), (.3, -.07), (.3, .07), (-.5, .07)], .78, .07); wire([(.80, -.27, .48), (1.2, -.1, .20), (1.6, .05, .03), (2.0, -.1, .02)], .016, "#dcb070", "matte", 5)
    return b.ob


def village_house(seed):
    r = random.Random(seed); w, d, hh = r.uniform(.8, 1.2), 1.1, r.uniform(.45, .7)
    with Block() as b:
        cube((-w / 2, 0, -.4), (w / 2, d, hh), ("#6a5a80", "#7a5f78", "#5f6496")[seed % 3], "matte", 0, 0, .3); carve(slab([(-w / 2 - .14, hh - .08), (w / 2 + .14, hh - .08), (0, hh + w * .55)], d + .2, d / 2), SNOW, "snow", 0, 0, .1)
        for x in (-w * .24, w * .24): glow(rect(x - .12, x + .12, hh * .25, hh * .75), .03, -.02, "#ffb84a", 1.6)
    return b.ob


def cornice():
    """the wind has built a lip of snow over the edge of the pass"""
    R = []; r = random.Random(2)
    for px in np.linspace(-3.9, 4.4, 60):
        y = edge(px) + .55; x = X(px, y); o = .5 + .22 * math.sin(px * 3.1) + r.uniform(-.06, .06); R.append([(x + px * .02 * a, y + a * o, z + h(x, y - 1.0)) for a, z in ((-1.6, -.10), (-.9, .10), (-.1, .13), (.9, .08), (1.35, -.08), (1.15, -.16), (.55, -.30), (.2, -1.1), (-1.6, -1.2))])
    with Block(True): carve(loft(R), lambda p, q: rgb("#d2dff4") if abs(q[2]) > .35 else rgb("#6d8ac8"), "snow", 0, 0, 0)


def way_(y, way):
    """smooth line through the points (y, x)"""
    i = max(0, min(len(way) - 2, sum(y > a for a, _ in way) - 1)); p = [way[max(0, min(len(way) - 1, i + k))][1] for k in (-1, 0, 1, 2)]; t = min(max((y - way[i][0]) / (way[i + 1][0] - way[i][0]), 0), 1)
    return .5 * (2 * p[1] + (p[2] - p[0]) * t + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * t * t + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * t ** 3)


def world():
    import worlds as W
    W.R.seed(11); K.ALL.clear(); kit.SHADE = A(rgb("#3c3f92")); HAZE.clear(); HAZE.update(col="#7f98da", y=(22, 115), most=.72, z=(-8, 26), rest=.55, power=.72); r = random.Random(9)
    sky("#3f66b8", "#b4b4e0", "#6f86c8", .66, "#7d92d4")
    sun(2.5, 32, -42, "#ffe2c4", 3)                         # key light that matches the figures
    s = bpy.data.objects.new("back", bpy.data.lights.new("back", "SUN")); s.data.energy, s.data.color, s.data.angle = 1.5, rgb("#ff9a80"), .06; s.rotation_euler = Vector((.30, 1, .20)).to_track_quat("Z", "Y").to_euler(); bpy.context.collection.objects.link(s)
    area((-7, -14, 9), (0, 2, 1), 650, "#a9c4ff", 9); sx, sz = SUN
    def sky_(n, x, z):
        u, v = n.f("DIVIDE", n.f("SUBTRACT", x, sx), 1.25), n.f("SUBTRACT", z, sz); d = n.f("SQRT", n.f("ADD", n.f("MULTIPLY", u, u), n.f("MULTIPLY", v, v))); a = n.f("ARCTAN2", v, u)
        c = n.ramp(n.f("DIVIDE", n.f("SUBTRACT", z, 1.8), 3.7), ((0, "#e8a9b4"), (.24, "#c3a0cc"), (.52, "#7f94d4"), (1, "#3553a8"))); c = n.mix(c, "#f2b0a8", n.step(d, 2.5, 1.0, 0, .75)); c = n.mix(c, "#ffc8a0", n.step(d, 1.25, .5, 0, .9))
        ray = n.f("FRACT", n.f("ADD", n.f("DIVIDE", a, TAU / 22), n.f("MULTIPLY", n.f("SINE", n.f("MULTIPLY", a, 5.0)), .22))); k = n.f("MULTIPLY", n.step(ray, .46, .49), n.step(ray, .995, .965)); c = n.mul(c, n.grey(n.f("ADD", .95, n.f("MULTIPLY", k, n.step(d, 4.5, 1.0, .02, .10)))))
        c = n.mix(c, "#ffd9ac", n.step(d, .60, .59)); c = n.mix(c, "#ffe8c4", n.step(d, .46, .45)); return n.mul(c, n.grey(.66))
    canvas(125, sky_)
    for a in ((-2.7, 4.70, 2.2, .30, 1, "#6d82c6", "#d8a8cc"), (3.15, 4.72, 2.0, .28, 2, "#7284c8", "#eab0bc"), (5.0, 4.2, 2.3, .34, 3, "#6a7cc0", "#d89cc0"), (7.4, 4.85, 2.4, .32, 4, "#4c66b4", "#9a90cc"), (3.75, 3.55, 1.7, .20, 5, "#c090b8", "#ffc4b0"), (6.8, 3.4, 1.9, .22, 6, "#8c84c0", "#e0a4bc"), (-3.0, 3.75, 1.6, .20, 7, "#8c98d0", "#e4b4cc"), (1.55, 5.05, 1.3, .16, 8, "#5f78c2", "#b8a0d0")): cloud_(*a, 119 - a[4] * .3, .62, 1 if a[0] < sx else -1)
    # painted ranges, paler the farther they are, with snow in the evening light
    ridge([(-5 + i * .62, 2.62 + .30 * math.sin(i * 2.3) + .20 * math.sin(i * 4.7 + 1)) for i in range(25)], 1.7, 112, "#8f9cd2", (1.05, .94, 1.0, .9), .62, light="#e6b4c4", seed=5)
    triglav(-.15, 2.0, .0063)
    ridge([(-5.0, 2.7), (-4.1, 2.95), (-3.5, 2.60), (-2.9, 2.92), (-2.3, 2.35), (-1.6, 2.42), (-.9, 2.08), (0, 2.18), (.8, 1.98), (1.6, 2.12), (2.5, 2.0), (3.2, 2.42), (3.9, 2.30), (4.6, 2.95), (5.3, 2.62), (6.1, 3.25), (6.9, 2.8), (7.8, 3.15), (10, 2.6)], 1.5, 90, "#6e88cc", (1.06, .92, 1.0, .88), .60, light="#c4b4dc", seed=6)
    P = []; x = -5; q = random.Random(4)                      # woods at the foot of the ranges
    while x < 10: w = q.uniform(.045, .085); t = 1.66 + .05 * math.sin(x * 2.1) + .04 * math.sin(x * 5.3); P += [(x, t), (x + w * .5, t + w * q.uniform(1.1, 2.0))]; x += w
    flat(P + [(10, 1.2), (-5, 1.2)], "#5a74bc", .58, 89)
    # carved mountains at both sides of the valley
    MB = []
    for i in range(3):
        with Block() as b: peak(i + 3, 15, 13, "#6f86c4", "#dbe6f8", "#5268ae", .26 + .05 * i)
        MB.append(b.ob)
    for px, y, i, s, rz, z in ((-5.0, 62, 0, 1.35, 0, -3), (-3.3, 78, 1, 1.0, 50, -3), (5.2, 74, 2, 1.35, 20, -3), (7.4, 60, 0, 1.5, 120, -2), (9.4, 66, 1, 1.6, 200, -2), (3.6, 82, 1, .62, 130, -3)): inst(MB[i], (X(px, y), y, z), rz, (s, s, s * 1.05))
    # the valley far below: a winding frozen river, woods, a village
    riv = ((14, 2.9), (30, 2.9), (38, 2.3), (46, .2), (53, -1.1), (60, -.7), (68, 1.2), (76, 2.35), (85, 1.75), (96, 2.05), (130, 2.1)); river = lambda y: X(float(np.interp(y, [a for a, _ in riv], [b for _, b in riv])), y)
    def hv(x, y): px = x * D / (y + D); d = abs(x - river(y)); return -4.9 + 1.0 * float(smooth(3, 14, d)) * (1 + noise.noise(Vector((x * .10, y * .10, 2)))) + 3.0 * float(smooth(-1.6, -3.6, px)) + 3.4 * float(smooth(3.3, 5.0, px)) + 1.2 * float(smooth(88, 130, y))
    def mv(p): return np.column_stack([[float(smooth(4.2, 1.6, abs(a - river(b)) / (1.25 + .018 * b))) for a, b in p[:, :2]], [float(smooth(12, 2, abs(a - river(b)))) for a, b in p[:, :2]], p[:, 2] * 0])
    def low(n, x, y, a, b, c):
        p = n.vec(x, y); w = n.noise(p, .22, 3); ice = n.step(n.f("ADD", a, n.f("MULTIPLY", n.f("SUBTRACT", n.noise(p, .5, 3), .5), .35)), .42, .46); q = n.mix("#6f8cd2", "#5c79c4", n.step(w, .46, .50)); q = n.mix(q, "#97aee2", n.step(w, .60, .63)); q = n.mix(q, "#465fa8", n.f("MULTIPLY", n.step(n.noise(n.vec(y, x), .35, 3), .56, .60), n.step(b, .5, .2)))
        cr = n.new("TexVoronoi", {"Vector": p, "Scale": .45}, feature="DISTANCE_TO_EDGE"); i = n.mix(n.mix("#5fb0dc", "#7cc4e6", n.step(n.noise(p, .3, 2), .45, .55)), "#eef8ff", n.step(cr, .05, .02)); return dict(col=n.mix(n.mix(q, "#5872bc", n.f("MULTIPLY", n.step(a, .14, .30), .6)), i, ice), rough=n.f("SUBTRACT", .85, n.f("MULTIPLY", ice, .55)), spec=.4)
    ground(hv, low, mv, "valley", y0=12, y1=130, x0=-70, x1=95, nx=260, ny=240)
    with Block() as tiny:
        for i in range(3): turned([(.42 - i * .10, .12 + i * .34), (.05, .62 + i * .34)], 7, "#3f5a98", "leaf", bev=0, grad=.4); turned([(.30 - i * .08, .30 + i * .34), (.03, .66 + i * .34)], 7, SNOW, "snow", bev=0, grad=.2)
    k = 0
    while k < 420:
        y = 26 + 70 * r.random() ** .8; px = r.uniform(-4, 6.5); x = X(px, y)
        if abs(x - river(y)) < 6.5 or noise.noise(Vector((x * .12, y * .12, 7))) < -.05: k += .34; continue
        inst(tiny.ob, (x, y, hv(x, y) - .05), r.uniform(0, 360), r.uniform(.9, 1.7)); k += 1
    VH = [village_house(i) for i in range(4)]
    for cx_, cy, n_, sp in ((2.45, 48, 9, 5), (-2.45, 44, 8, 4.5), (1.35, 80, 8, 6), (3.2, 66, 6, 5)):
        for i in range(n_): a = r.uniform(0, TAU); q = sp * math.sqrt(r.random()); x, y = X(cx_, cy) + math.cos(a) * q, cy + math.sin(a) * q * .9; x += 5.2 * (1 if x > river(y) else -1) * (abs(x - river(y)) < 4.6); inst(VH[i % 4], (x, y, hv(x, y)), r.uniform(-30, 30), r.uniform(.85, 1.25))
    with Block() as b: cube((-.35, 0, -.4), (.35, .7, 1.7), "#8a86b4", "matte", 0, 0, .3); turned([(.52, 1.7), (.02, 3.0)], 6, SNOW2, "snow", (0, .35, 0), 0); cube((-.45, .6, -.4), (.45, 2.0, .7), "#8a86b4", "matte", 0); carve(slab([(-.6, .65), (.6, .65), (0, 1.25)], 1.6, 1.4), SNOW, "snow", 0); glow(rect(-.1, .1, 1.1, 1.45), .03, -.02, "#ffb84a", 1.4)
    inst(b.ob, (X(2.62, 50), 50, hv(X(2.62, 50), 50)), -10, 1.3)
    # the pass: wind-swept snow with the tracks of a sled
    way = ((-14, 7.5), (-7, 5.2), (-4, 2.4), (-1.5, -.9), (1.0, -2.6), (3.0, -3.35), (4.4, -3.7));
    def ms(p): return np.column_stack([[float(np.clip(.5 + (a - way_(b, way)) / 8, 0, 1)) for a, b in p[:, :2]], [float(smooth(4.6, 4.0, b)) for a, b in p[:, :2]], p[:, 2] * 0])
    def snow(n, x, y, a, b, c):
        p = n.vec(x, y); nz = n.split(n.new("NewGeometry", out="Normal"))[2]; q = n.noise(n.vec(n.f("MULTIPLY", x, .55), n.f("MULTIPLY", y, 1.25)), .42, 3, .5); k = n.mix("#a6bde8", "#8fabe0", n.step(q, .470, .485)); k = n.mix(k, "#c1d2f0", n.step(q, .565, .58)); k = n.mix(k, "#d3e0f5", n.step(q, .645, .655))
        rip = n.f("SINE", n.f("ADD", n.f("MULTIPLY", n.f("ADD", y, n.f("MULTIPLY", x, .35)), 8.0), n.f("MULTIPLY", n.noise(p, .7, 2), 14.0))); k = n.mix(k, "#cfddf4", n.f("MULTIPLY", n.f("MULTIPLY", n.step(rip, .70, .92), n.step(n.noise(p, .40, 2), .54, .60)), .7))
        d = n.f("MULTIPLY", n.f("SUBTRACT", a, .5), 8.0); e = n.f("ABSOLUTE", n.f("SUBTRACT", n.f("ABSOLUTE", d), .27)); tr = n.f("MULTIPLY", n.step(e, .055, .035), b); bk = n.f("MULTIPLY", n.step(e, .12, .07), b); k = n.mix(k, "#d6e2f6", n.f("MULTIPLY", bk, .6)); k = n.mix(k, "#6c8cd0", n.f("MULTIPLY", tr, .8))
        k = n.mix(k, "#e6bccb", n.f("MULTIPLY", n.step(y, 2, 9), .30)); k = n.mix(k, "#4a66b4", n.step(y, -1.5, -10, 0, .72)); rock = n.mix("#7287c2", "#4d62a4", n.step(n.noise(p, 1.2, 3), .47, .52)); k = n.mix(k, rock, n.step(nz, .62, .52))
        return dict(col=k, rough=.75, spec=.25, bump=(n.f("SUBTRACT", n.f("ADD", n.f("MULTIPLY", rip, .10), n.f("MULTIPLY", n.noise(p, 2.4, 3), .6)), n.f("MULTIPLY", tr, .8)), .30, .05))
    ground(h, snow, ms, "snow", y0=-14, y1=62, x0=-34, x1=60, nx=320, ny=330); cornice()
    # the rock on the other side with its hut, the bridge
    q = random.Random(6); n = 15; J = [q.uniform(.78, 1.18) for _ in range(n)]
    with Block(True): carve(loft([[(ISLE[0] + math.cos(TAU * j / n) * 5.0 * a * J[(j + int(z) * 3) % n], ISLE[1] + math.sin(TAU * j / n) * 4.6 * a * J[(j * 2 + int(z)) % n], z) for j in range(n)] for a, z in ((1.75, -14), (1.45, -8), (1.24, -4.6), (1.36, -3.6), (1.30, -3.2), (1.06, -2.7), (1.02, -1.7), (1.17, -1.25), (1.12, -.9), (.97, -.55), (1.03, .20), (.92, .50), (.72, .62), (.30, .72))]), lambda p, k: rgb(SNOW) if k[2] > .45 else tuple(A(rgb("#8c97c8" if k[0] < .1 else "#5f70ac")) * (1 + .5 * noise.noise(Vector(p) * 1.3))), "stone", .05, .45, .25, 25)
    HU = hut(); inst(HU, (ISLE[0] + .9, ISLE[1] - .3, .55), 16, .92); light((ISLE[0] + .4, ISLE[1] - 2.2, 1.7), 60, "#ffb060", .4); bridge_()
    # the big hut at the right, sled, wood, scarves, cairns
    hx, hy = X(6.35, 9.0), 9.0; hz = h(hx, hy - .5) - .05; inst(HU, (hx, hy, hz), -14, 1.12); light((hx - 1.0, hy - 1.6, hz + 1.5), 70, "#ffb060", .3)
    SM = [steam(i + 20, "#e4e6f6", "#bcc6ea") for i in range(3)]
    for i, (dx, z, s) in enumerate(((.0, .15, .20), (.10, .55, .32), (.32, 1.1, .46), (.72, 1.75, .62), (1.3, 2.4, .80))): inst(SM[i % 3], (hx + 1.55 + dx, hy + 1.4, hz + 5.55 + z), 20 * i, s); inst(SM[(i + 1) % 3], (ISLE[0] + 2.1 + dx * .8, ISLE[1] + 1.2, 4.95 + z * .8), 30 * i, s * .8)
    at = lambda px, y: (X(px, y), y, h(X(px, y), y))
    SL = sled(); inst(SL, at(4.55, 3.2), 152, 1.1); inst(SL, at(7.6, .8), 24, 1.1)
    P = [pole(("#4f7fba", "#ffb52e"), 1), pole(("#cf2140", "#8fc7e6", "#ffb52e"), 2)]
    for px, y, i, s, rz in ((4.30, 4.6, 1, .98, -4),): inst(P[i], at(px, y), rz, s, 0, -4)
    CN = [cairn(i) for i in range(2)]
    for px, y, i, s in ((-2.12, 3.2, 0, 1.0), (3.72, 3.3, 1, 1.15), (6.9, 3.4, 0, 1.2)): inst(CN[i], at(px, y), px * 50, s)
    # woods
    F = [fir(i, 5.2 + i * .4, 6) for i in range(3)]; G = [fir(10 + i, 4.6, 4, "#3f62a0", "#2c4a86", .75) for i in range(2)]
    for px, y, i, s, rz in ((7.95, 5.0, 0, 1.25, 0), (5.05, 13, 1, 1.15, 30), (4.62, 19, 2, 1.1, 60), (8.6, 12, 2, 1.35, 90), (7.75, 16, 0, 1.3, 20), (5.75, 21, 0, 1.15, 50), (8.35, -.6, 2, .80, 0), (4.35, 9.5, 1, .55, 80)): p = at(px, y); inst(F[i], (p[0], y, p[2] - .1), rz, s)
    for px, y, s in ((-3.55, 21.5, .85), (-3.35, 25, .95), (-3.05, 26, 1.0), (-2.15, 25.0, .80), (-1.98, 22.6, .55), (-3.75, 24, 1.1)): inst(G[int(y * 2) % 2], (X(px, y), y, .35), y * 40, s)
    for i in range(46):
        y = r.uniform(16, 55); px = r.uniform(4.5, 9.0); p = at(px, y); inst(G[i % 2], (p[0], y, p[2] - .15), r.uniform(0, 360), r.uniform(.8, 1.4))
    # drifts, stones with caps of snow, snowy grass
    dr, rk = [], []
    for i in range(4):
        with Block() as b: lump_(ring_(11, 1.25, .58, r), -.12, .30, "#c6d5f1", "#7f9cd6")
        dr.append(b.ob)
        with Block() as b: boulder(.34, i + 60, ROCK, top=SNOW); lump_(ring_(7, .22, .20, r), .28, .12)
        rk.append(b.ob)
    ok = lambda x, y: clearing(x, y, 3.3, 5) > .6 and y < edge(x * D / (y + D)) - 1.0
    scatter(dr, 34, h, (-9, 20), (-4, 24), (.5, 1.3), ok, .06); scatter(rk, 46, h, (-9, 20), (-9, 22), (.3, 1.25), ok, .04); g = [blades(("#8a7a9a", "#c4b0b8"), 12, .34, .010, .5, i) for i in range(2)]; scatter(g, 60, h, (-7, 14), (-8, 12), (.8, 1.4), ok)
    for x, y, s in ((-1.75, 3.7, .8), (-.6, 4.2, .7), (.9, 4.4, .6), (2.35, 4.1, .9), (3.45, 4.4, 1.2), (-3.35, 1.6, 1.0), (-3.0, 2.6, .6)): p = at(x, min(y, edge(x) + .1)); inst(rk[int(s * 10) % 4], (p[0], p[1], p[2] - .05), y * 60, s)
    for i in range(60):
        px, y = r.uniform(-3.6, 8.2), r.uniform(-2, 14); z = r.uniform(.2, 5.2)
        if not -1.8 < px < 2.0: ell(r.uniform(.012, .022), (X(px, y), y, Z(z, y)), "#f2f6ff", n=6, emit=.5)
    return dict(fog=("#a9b4e6", 26, .010, .34), skyfog=0, ev=.10)
