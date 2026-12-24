"""World "obracun", the fight with the robber Groga: the long main street of a western town at sundown.  It runs
past porches and false fronts, out to the mesas and the setting sun; everything throws long plum shadows."""
from kit import *
import kit

PLUM, PLUM2, ROSE, TRIM, TERRA, DARK, SAGE, LAMP = "#7a3a62", "#5f2c58", "#a4506e", "#e8924e", "#a8553e", "#43224a", "#5d7f86", "#ffc860"
VX = .93                                                   # where the street ends on the horizon
axis = lambda y: VX * (y + D) / D


def h(x, y):
    u = abs(x - axis(max(y, 0))); return .10 * clearing(x, y, 4.2, 9) * noise.fractal(Vector((x * .24, y * .24, 29)), 1, 2, 3) + .35 * float(smooth(14, 40, u)) + 1.2 * float(smooth(60, 110, y))


def planks(x0, x1, z0, z1, col, n, y=0.0, r=random, cut=None, grain=2, d=.07):
    """wall of lying boards; cut(z) shortens them for a gable"""
    dz = (z1 - z0) / n
    for i in range(n):
        z = z0 + dz * (i + .5); k = cut(z) if cut else 1.0; a, b = x0 * k, x1 * k; c = mix(rgb(col), rgb(PLUM2), r.uniform(0, .34)); j = r.uniform(.25, .75)
        for p, q in (((a, a + (b - a) * j), (a + (b - a) * j + .012, b)) if b - a > 3 else ((a, b),)): bar((p, y + r.uniform(-.008, .008), z), (q, y, z + r.uniform(-.006, .006)), dz - .012, d, tuple(c), up=(0, -1, 0), grain=grain, nails=(.03, .97) if grain > 1 else (), tone=.08, r=r)


def house(w, body, face, text="", floors=1, wall=PLUM, trim=TRIM, seed=0, top="step", d=None, lit=True, shutters=SAGE, porch=True, far=False):
    """false-front house, front to -Y, origin in the middle of the doorstep"""
    r = random.Random(seed); d = d or w * 1.05; g = 0 if far else 2; e = 1.05 if lit else 0
    with Block() as b:
        carve(loft([cham(w / 2 - .1, -.06, d, z, .02) for z in (-.3, body)]), DARK, "wood", .02, .3, .3)
        for s in (-1, 1):                                    # boarded side walls with a window, eaves
            n = int(body / .36)
            for i in range(n): z = (i + .5) * body / n; bar((s * (w / 2 - .06), .06, z), (s * (w / 2 - .06), d, z), body / n - .012, .07, tuple(mix(rgb(wall), rgb(PLUM2), r.uniform(.1, .5))), up=(s, 0, 0), grain=g, r=r)
            k = len(PILE); [window(s * d * q, 1.35, .62, .95, 0, DARK, LAMP if lit and i else None, 1.0, r=r, top=ROSE) for i, q in enumerate((.70, .30))]; move(PILE[k:], rot=(0, 0, 90 * s)); move(PILE[k:], (s * (w / 2 - .02), 0, 0))
            L = math.hypot(w / 2 + .35, w * .20); m = int(d / .5)
            for i in range(m): y = .1 + (d + .2) * (i + .5) / m; bar((s * (w / 2 + .32), y, body - .16), (0, y, body + w * .20), (d + .2) / m - .015, .07, tuple(A(rgb(DARK)) * r.uniform(.9, 1.35)), up=(s * .4, 0, 1), r=r)
        planks(-w / 2, w / 2, .12, face, wall, int(face / .27), 0, r, grain=g)
        hw = w / 2
        if top == "step": P = [(-hw * .62, face), (hw * .62, face), (hw * .62, face + .42), (hw * .40, face + .42), (hw * .40, face + .74), (-hw * .40, face + .74), (-hw * .40, face + .42), (-hw * .62, face + .42)]
        elif top == "arch": P = [(hw * .70 * math.cos(a), face + .95 * math.sin(a)) for a in np.linspace(0, math.pi, 13)]
        else: P = [(-hw * .8, face), (hw * .8, face), (0, face + .85)]
        board(P, .10, wall, "wood", 0, .02, .5, .1); q = P[1:] + P[:1] if top != "arch" else P
        for a, c in zip(q, q[1:]):
            if abs(a[1] - face) > .01 or abs(c[1] - face) > .01: bar((a[0], -.05, a[1] + .02), (c[0], -.05, c[1] + .02), .13, .20, trim, up=(0, -1, 0))
        if top == "arch":                                      # carved rising sun in the arch
            for i in range(9): a = math.pi * (i + .5) / 9; u = .125; board([(.34 * math.cos(a - u * .8), face + .16 + .30 * math.sin(a - u * .8)), (hw * .52 * math.cos(a - u * .6), face + .16 + .62 * math.sin(a - u * .6)), (hw * .52 * math.cos(a + u * .6), face + .16 + .62 * math.sin(a + u * .6)), (.34 * math.cos(a + u * .8), face + .16 + .30 * math.sin(a + u * .8))], .05, trim if i % 2 else ROSE, "wood", -.06, .010)
            board([(.25 * math.cos(a), face + .15 + .22 * math.sin(a)) for a in np.linspace(0, math.pi, 9)], .07, trim, "wood", -.07, .012)
        if top != "arch": board(ngon(.17, 8, 0, face + (.38 if top == "step" else .32)), .06, trim, "wood", -.07, .012)
        bar((-hw - .16, -.10, face + .02), (hw + .16, -.10, face + .02), .18, .34, trim, up=(0, -1, 0), bev=.03, grain=1); bar((-hw - .08, -.06, face - .16), (hw + .08, -.06, face - .16), .10, .22, ROSE, up=(0, -1, 0))
        for i in range(int(w / .55)): x = -hw + .25 + (w - .5) * i / (int(w / .55) - 1); board([(-.05, 0), (.05, 0), (.05, .17), (-.05, .17)], .16, TERRA, "wood", -.10, .01).at((x, 0, face - .24)); PILE[-1].V[:2, 2] += .06
        for s in (-1, 1): bar((s * (hw - .06), -.04, 0), (s * (hw - .06), -.04, face - .1), .20, .13, ROSE, up=(0, -1, 0), grain=1 if g else 0)
        if text:
            z = face - .72; L = len(text) * .44; board(rect(-L / 2 - .30, L / 2 + .30, z - .36, z + .36), .08, DARK, "wood", -.10, .02, .6, .1)
            for a, c in (((-L / 2 - .32, z + .37), (L / 2 + .32, z + .37)), ((-L / 2 - .32, z - .37), (L / 2 + .32, z - .37)), ((-L / 2 - .32, z - .37), (-L / 2 - .32, z + .37)), ((L / 2 + .32, z - .37), (L / 2 + .32, z + .37))): bar((a[0], -.13, a[1]), (c[0], -.13, c[1]), .08, .09, trim, up=(0, -1, 0))
            sign(text, .56, 0, -.17, z, LAMP, .80, .786)
        pz = 2.55; up2 = pz + 1.15
        for x in (-hw * .62, hw * .62): window(x, 1.32, .78, 1.05, -.03, ROSE, LAMP if lit else None, e, top=trim, r=r, shutters=shutters if not text == "SALON" else None)
        if floors > 1:
            for x in (-hw * .62, 0, hw * .62): window(x, up2, .70, 1.0, -.03, ROSE, LAMP if lit else None, e, top=trim, r=r, shutters=shutters)
        for s in (-1, 1): bar((s * .52, -.06, .1), (s * .52, -.06, 2.12), .13, .14, trim, up=(0, -1, 0))
        bar((-.66, -.07, 2.16), (.66, -.07, 2.16), .16, .18, trim, up=(0, -1, 0))
        if text == "SALON":                                    # swing doors in front of the light
            glow(rect(-.46, .46, .12, 2.08), .03, -.02, "#e8943e", .95)
            for s in (-1, 1):
                k = len(PILE); board([(0, .55), (s * .44, .55), (s * .44, 1.40), (s * .22, 1.50), (0, 1.66)][::s], .05, ROSE, "wood", 0, .012)
                for i in range(5): bar((s * .07, -.03, .68 + i * .14), (s * .37, -.03, .68 + i * .14), .10, .03, PLUM, up=(0, -.8, .5), bev=.005)
                move(PILE[k:], rot=(0, 0, -s * 16)); move(PILE[k:], (-s * .46, -.10, 0))
        else:
            for i in range(4): bar((-.345 + .23 * i, -.03, .12), (-.345 + .23 * i, -.03, 2.08), .222, .05, SAGE if text == "BANKA" else TERRA, up=(0, -1, 0), grain=1)
            window(0, 1.55, .56, .62, -.06, DARK, "#ffb84a" if lit else None, e * .9, sill=False, r=r, curtain=None); turned([(.035, 0), (.035, .05)], 6, TRIM, "brass").at((.34, -.10, 1.05), (90, 0, 0))
        if porch:
            m = int((w + .3) / .30)
            for i in range(m): x = -hw - .15 + (w + .3) * (i + .5) / m; bar((x, .02, .12), (x, -1.52, .12), (w + .3) / m - .014, .08, TERRA, grain=1 if g else 0, r=r, nails=(.05, .95) if g else ())
            bar((-hw - .16, -1.52, .05), (hw + .16, -1.52, .05), .14, .06, PLUM, up=(0, -1, 0)); bar((-.6, -1.68, .02), (.6, -1.68, .02), .28, .07, TERRA)
            for i in range(m): x = -hw - .25 + (w + .5) * (i + .5) / m; bar((x, -.02, pz + .32), (x, -1.66, pz + .02), (w + .5) / m - .014, .06, tuple(mix(rgb(PLUM), rgb(ROSE), r.random())), up=(0, -.2, 1), grain=1 if g else 0, r=r)
            bar((-hw - .26, -1.62, pz - .06), (hw + .26, -1.62, pz - .06), .16, .10, trim, up=(0, -1, 0), grain=1 if g else 0); X_ = [-hw - .02, -hw * .36, hw * .36, hw + .02]
            for i, x in enumerate(X_):
                cube((x - .075, -1.50, .12), (x + .075, -1.35, pz - .1), ROSE, "wood", .015); cube((x - .11, -1.54, .12), (x + .11, -1.31, .36), trim, "wood", .012); cube((x - .11, -1.54, pz - .34), (x + .11, -1.31, pz - .24), trim, "wood", .012)
                for s in (-1, 1):
                    if -hw - .1 < x + s * .4 < hw + .1: carve(slab([(0, -.0), (s * .10, 0), (s * .20, .22), (s * .42, .34), (s * .42, .44), (0, .44)][::s], .07), ROSE, "wood", .010, .5, .1).at((x, -1.42, pz - .56))
            for a, c in ((0, 1), (2, 3)): railing((X_[a] + .08, -1.43, .14), (X_[c] - .08, -1.43, .14), ROSE, .72)
            for s in (-1, 1): railing((s * (hw + .02), -1.35, .14), (s * (hw + .02), -.05, .14), ROSE, .72)
            if floors > 1: railing((-hw - .1, -1.50, pz + .02), (hw + .1, -1.50, pz + .02), ROSE, .70)
            x = hw * .36; wire([(x, -1.42, pz - .16), (x, -1.42, pz - .30)], .012, DARK)
            if lit: turned([(.08, 0), (.10, .20)], 6, "#ffc258", "glow:1.8", (x + .22, -1.42, pz - .55), 0); turned([(.14, .20), (.03, .34)], 6, DARK, "iron", (x + .22, -1.42, pz - .55), .006); turned([(.10, -.03), (.10, .01)], 6, DARK, "iron", (x + .22, -1.42, pz - .55), 0)
    return b.ob


def tower():
    """town clock on a boarded tower"""
    T = 9.0; r = random.Random(2)
    with Block() as b:
        carve(loft([cham(w, w, w, z, .05) for z, w in ((-.5, 1.2), (T, .98))]), DARK, "wood", 0, 0, .3); n = 26
        for rz in (0, 90, -90):
            k = len(PILE)
            for i in range(n): z = T * (i + .5) / n; w = 1.2 - .22 * z / T; bar((-w, -w - .02, z), (w, -w - .02, z), T / n - .014, .07, tuple(mix(rgb(PLUM), rgb(PLUM2), r.uniform(0, .5))), up=(0, -1, 0), grain=1, r=r)
            for s in (-1, 1): bar((s * 1.2, -1.24, 0), (s * .98, -1.02, T), .22, .12, ROSE, up=(0, -1, 0))
            board(arch(.62, 3.2, 4.6, 7, .4), .12, ROSE, "wood", -1.14, .015); glow(arch(.42, 3.3, 4.5, 7, .4), .05, -1.21, LAMP, .9); bar((0, -1.25, 3.3), (0, -1.25, 4.4), .05, .04, ROSE, up=(0, -1, 0))
            move(PILE[k:], rot=(0, 0, rz))
        for z, q in ((5.9, .12), (T, .30)): carve(loft([cham(w + q, w + q, w + q, z + dz, .05) for dz, w in ((-.10, 1.2 - .22 * z / T), (.10, 1.2 - .22 * z / T))]), TRIM, "wood", .02, .6, .2)
        z = 7.45; board(ngon(.84, 14, 0, z), .10, TRIM, "wood", -1.10, .02); glow(ngon(.72, 14, 0, z), .04, -1.17, "#ffdf98", .80)
        for i in range(12): a = TAU * i / 12; board(rect(-.025, .025, .54, .66), .02, DARK, "matte", 0, 0, 0).at((0, -1.20, z), (0, math.degrees(a), 0))
        for a, l in ((-30, .54), (95, .36)): board([(-.05, -.1), (.05, -.1), (.03, l), (-.03, l)], .03, DARK, "matte", 0, 0, 0).at((0, -1.22, z), (0, a, 0))
        for rz in range(0, 360, 90):
            k = len(PILE); m = 9
            for i in range(m): z0, z1 = T + .12 + 2.9 * i / m, T + .12 + 2.9 * (i + 1) / m; w0, w1 = 1.42 * (1 - i / m), 1.42 * (1 - (i + 1) / m); carve(loft([[(x, y + q, z) for x, y, z in ((-w0, -w0 - .03, z0), (w0, -w0 - .03, z0), (w1, -w1, z1), (-w1, -w1, z1))] for q in (0, .08)]), tuple(A(rgb(DARK)) * r.uniform(.9, 1.4)), "wood", .012, .5, .1)
            move(PILE[k:], rot=(0, 0, rz))
        wire([(0, 0, T + 2.9), (0, 0, T + 3.8)], .035, DARK); board([(-.4, T + 3.5), (.25, T + 3.5), (.45, T + 3.6), (.25, T + 3.7), (-.4, T + 3.7), (-.3, T + 3.6)], .04, TRIM, "iron", 0, 0)
    return b.ob


def water_tower():
    r = random.Random(6); H = 6.2
    with Block() as b:
        for sx in (-1, 1):
            for sy in (-1, 1): bar((sx * 1.45, sy * 1.3, -.2), (sx * 1.0, sy * .9, H), .24, .24, PLUM, up=(0, -1, 0), grain=1)
        for z0, z1 in ((.3, 2.9), (3.1, 5.8)):
            for q in (-1, 1):
                f = lambda z: 1.45 - .45 * z / H; g = lambda z: 1.3 - .4 * z / H
                for s in (-1, 1): bar((s * f(z0), q * g(z0), z0), (-s * f(z1), q * g(z1), z1), .12, .08, ROSE, up=(0, -1, 0)); bar((q * f(z0), s * g(z0), z0), (q * f(z1), -s * g(z1), z1), .12, .08, PLUM2, up=(1, 0, 0))
                bar((-f(z1), q * g(z1), z1 + .1), (f(z1), q * g(z1), z1 + .1), .14, .12, PLUM, up=(0, -1, 0))
        for i in range(9): y = -1.5 + 3.0 * (i + .5) / 9; bar((-1.75, y, H + .06), (1.75, y, H + .06), .32, .10, TERRA)
        n = 20; f = lambda p, q: tuple(A(rgb(ROSE if int(math.floor(math.atan2(p[1], p[0]) / TAU * n + 40)) % 2 else PLUM)) * (.94 + .1 * math.sin(7 * math.atan2(p[1], p[0]))))
        turned([(1.48, H + .12), (1.52, H + 1.2), (1.44, H + 2.5)], n, f, "wood", bev=.018, ang=14)
        for z in (.4, 1.0, 1.65, 2.25): turned([(1.545 - .02 * abs(z - 1.2), H + z - .04), (1.545 - .02 * abs(z - 1.2), H + z + .04)], n, DARK, "iron", bev=.006)
        turned([(1.74, H + 2.46), (1.70, H + 2.60), (.10, H + 3.7), (.04, H + 3.9)], 14, lambda p, q: tuple(A(rgb(DARK)) * (1.35 if int(math.floor(math.atan2(p[1], p[0]) / TAU * 14 + 40)) % 2 else 1.0)), "wood", bev=.02)
        for i in range(12): bar((-.22, -1.72 + .03 * 0, .2 + i * .52), (.22, -1.72, .2 + i * .52), .06, .05, TRIM, up=(0, -1, 0), bev=.006)
        for s in (-1, 1): bar((s * .22, -1.70, 0), (s * .22, -1.70, H + .3), .07, .06, TERRA, up=(0, -1, 0))
        wire([(.9, -1.2, H + .4), (1.7, -1.6, H - .1), (1.9, -1.7, H - 1.0)], [.13, .13, .16], DARK, n=8)
    return b.ob


def mesa(w, hh, c1, c2, c3, seed, n=26):
    """table mountain with fluted walls, bands of rock and a skirt of rubble"""
    r = random.Random(seed); f = [r.uniform(.86, 1.10) * (1 if i % 2 else .93) for i in range(n)]; prof = ((1.55, -.03), (1.22, .20), (1.03, .36), (.97, .52), (.95, .66), (.88, .69), (.85, .84), (.84, .97), (.78, 1.0))
    R = [[(math.cos(TAU * i / n) * w * k * (1 + (f[i] - 1) * (.6 if z < .3 else 1)), math.sin(TAU * i / n) * w * .7 * k * f[i], hh * (z + (r.uniform(-.015, .015) if .1 < z < .95 else 0))) for i in range(n)] for k, z in prof]; a, b, c = rgb(c1), rgb(c2), rgb(c3)
    def col(p, q): z = p[2] / hh; return c if q[2] > .75 else tuple(A(b if .50 < z < .68 or .80 < z < .88 else a) * (.92 + .16 * noise.noise(Vector((p[0] / w * 5, p[1] / w * 5, z * 3))))) if z > .3 else tuple(mix(a, c, .35))
    with Block() as q: carve(loft(R), col, "matte", w * .012, .4, .4, 24)
    return q.ob


def cactus(seed, arms):
    """ribbed cactus"""
    n = 14; g, g2 = "#66785a", "#48584e"
    def trunk(P, W):
        V, F = limb(P, W, n, 1.0, .1); k = len(P)
        for i in range(k):
            for j in range(n): v = i * n + j; V[v] = tuple(A(P[i]) + (A(V[v]) - A(P[i])) * (1.08 if j % 2 else .84))
        carve((V, F), lambda p, q: rgb(g), "leaf", 0, 0, .45); p = PILE[-1]; p.C = [tuple(A(c) * (.80 if (i % n) % 2 else 1.1)) for i, c in enumerate(p.C)]
    with Block() as b:
        trunk([(0, 0, -.1), (0, 0, .5), (.02, 0, 1.2), (.0, 0, 1.8), (0, 0, 2.02), (0, 0, 2.10)], [.20, .235, .24, .20, .13, .03])
        for s, z, l in arms: trunk([(s * .12, 0, z), (s * .36, 0, z - .02), (s * .50, 0, z + .10), (s * .55, 0, z + .30), (s * .55, 0, z + l * .8), (s * .55, 0, z + l), (s * .55, 0, z + l + .06)], [.10, .12, .135, .14, .135, .09, .02])
        for i in range(4): a = TAU * i / 4; carve(([(.05 * math.cos(a + q), .05 * math.sin(a + q), 2.08) for q in (-.6, .6)] + [(.12 * math.cos(a), .12 * math.sin(a), 2.17)], [(0, 1, 2)]), "#e8748a", "leaf", 0, 0, 0)
    return b.ob


def hitch(L=3.0):
    with Block() as b:
        for s in (-1, 1): bar((s * L / 2, 0, -.3), (s * L / 2, 0, 1.12), .15, .15, PLUM, up=(0, -1, 0), grain=1); turned([(.10, 1.10), (.12, 1.16), (.02, 1.24)], 6, ROSE, "wood", (s * L / 2, 0, 0))
        bar((-L / 2 - .3, -.10, .92), (L / 2 + .3, -.10, .90), .13, .11, TERRA, up=(0, -1, 0), grain=2); wire([(.5, -.17, .92), (.52, -.20, .6), (.60, -.18, .45), (.66, -.19, .62), (.62, -.17, .92)], .018, "#c49a62", "matte", 5)
    return b.ob


def trough():
    with Block() as b:
        for s in (-1, 1):
            for i in range(2): bar((-1.0, s * (.26 + .05 * i), .16 + i * .24), (1.0, s * (.26 + .05 * i), .16 + i * .24), .23, .06, TERRA, up=(0, s, .15), grain=2, nails=(.04, .96)); bar((s * .98, -.30, .16 + i * .24), (s * .98, .30, .16 + i * .24), .23, .06, TERRA, up=(s, 0, 0), grain=1)
            bar((s * .8, -.38, -.05), (s * .8, -.38, .58), .10, .08, PLUM, up=(0, -1, 0)); bar((s * .8, .38, -.05), (s * .8, .38, .58), .10, .08, PLUM, up=(0, 1, 0))
        cube((-.96, -.26, .30), (.96, .26, .42), "#8a7aa8", "wet", 0, 0, 0)
    return b.ob


def telegraph(H=7.4):
    with Block() as b:
        carve(limb([(0, 0, -.5), (.02, 0, H * .5), (0, 0, H)], [.13, .11, .085], 7), PLUM2, "wood", 0, 0, .2)
        for z, w in ((H - .4, .95), (H - 1.0, .75)):
            bar((-w, -.10, z), (w, -.10, z), .13, .11, PLUM, up=(0, -1, 0)); [bar((s * w * .7, -.13, z - .02), (0, -.13, z - .5), .05, .03, DARK, up=(0, -1, 0), bev=0) for s in (-1, 1)]
            for x in (-w + .1, -w * .45, w * .45, w - .1): turned([(.03, z + .06), (.055, z + .12), (.07, z + .20), (.03, z + .27)], 6, "#a07a96", "matte", (x, -.10, 0), 0)
    return b.ob


def wagon():
    """covered wagon, seen from the side, drawbar to the left; a hoop cover of patched cloth"""
    r = random.Random(3); wh = cartwheel(.62, 12, PLUM, ROSE); q = coords(wh); me = wh.data
    with Block() as b:
        for i in range(3): bar((-1.75, -.62, .82 + i * .24), (1.75, -.62, .82 + i * .24), .23, .06, TERRA, up=(0, -1, 0), grain=3, nails=(.03, .5, .97)); bar((-1.75, .62, .82 + i * .24), (1.75, .62, .82 + i * .24), .23, .06, TERRA, up=(0, 1, 0))
        for s in (-1, 1): [bar((s * 1.76, -.62, .82 + i * .24), (s * 1.76, .62, .82 + i * .24), .23, .06, TERRA, up=(s, 0, 0), grain=1) for i in range(3)]
        for x in (-1.6, -.55, .55, 1.6): bar((x, -.67, .66), (x, -.67, 1.46), .10, .05, PLUM, up=(0, -1, 0))
        cube((-1.75, -.6, .66), (1.75, .6, .74), PLUM2); bar((-1.7, 0, .60), (-3.5, -.1, .30), .12, .12, PLUM, grain=1)
        n = 9; m = 12; S = []
        for i in range(m + 1):
            x = -1.95 + 3.9 * i / m; k = 1 + (.05 if i % 3 == 0 else -.02) - .06 * abs(i / m - .5); S.append([(x + .10 * math.sin(a) * (i / m - .5) * 4, -.74 * k * math.cos(a), 1.42 + 1.32 * k * math.sin(a) ** .85) for a in np.linspace(.02, math.pi - .02, n)])
        V = [p for s in S for p in s]; carve((V, [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(m) for j in range(n - 1)]), "#e2b89a", "matte", 0, 0, .55)
        for i in (0, 3, 6, 9, 12): wire([A(p) * (1, 1.02, 1) + A((0, 0, .015)) for p in S[i]], .03, "#b98a78", "matte", 5)
        carve(([(x, y * .96, z - .03) for x, y, z in S[0]], [tuple(range(n))]), "#4a2440", "matte", 0, 0, 0)
    return b.ob, wh


def world():
    kit.SHADE = A(rgb("#54256e")); HAZE.clear(); HAZE.update(col="#f0884e", y=(14, 95), most=.80, z=(0, 14), rest=.45, power=.78); r = random.Random(21)
    sky("#5a34a0", "#c8648a", "#8a58a0", .92, "#9a4c9c")
    sun(1.9, 26, -50, "#ffc48a", 3)                          # key light that matches the figures
    s2 = bpy.data.objects.new("back", bpy.data.lights.new("back", "SUN")); s2.data.energy, s2.data.color, s2.data.angle = 6.6, rgb("#ffa040"), .05; s2.rotation_euler = Vector((.26, 1, .235)).to_track_quat("Z", "Y").to_euler(); bpy.context.collection.objects.link(s2)
    area((-7, -14, 9), (0, 2, 1), 1450, "#a48cff", 9); area((9, -12, 8), (6, 6, 1), 620, "#e08ac0", 8)
    sx, sz, sr = VX, 2.72, 1.50
    def sky_(n, x, z):
        u, v = n.f("SUBTRACT", x, sx), n.f("SUBTRACT", z, sz); d = n.f("SQRT", n.f("ADD", n.f("MULTIPLY", u, u), n.f("MULTIPLY", v, v))); a = n.f("ARCTAN2", v, u)
        c = n.ramp(n.f("DIVIDE", n.f("SUBTRACT", z, 1.8), 3.7), ((0, "#ffb458"), (.20, "#f58148"), (.46, "#cf4a5a"), (.74, "#8a2f6e"), (1, "#4c2068"))); c = n.mix(c, "#ff9a4a", n.step(d, 3.0, 1.3, 0, .60))
        ray = n.f("FRACT", n.f("ADD", n.f("DIVIDE", a, TAU / 22), n.f("MULTIPLY", n.f("SINE", n.f("MULTIPLY", a, 5.0)), .22))); k = n.f("MULTIPLY", n.step(ray, .47, .485), n.step(ray, .995, .98)); c = n.mul(c, n.grey(n.f("ADD", .93, n.f("MULTIPLY", k, n.step(d, 5.2, 1.4, .03, .17)))))
        c = n.mix(c, "#ffb85a", n.step(d, sr * 1.24, sr * 1.23, 0, .75)); c = n.mix(c, "#ffc868", n.step(d, sr * 1.02, sr * 1.01)); c = n.mix(c, "#ffd07a", n.step(d, sr * .84, sr * .83)); return n.mul(c, n.grey(.74))
    canvas(125, sky_)
    for a in ((-2.7, 4.35, 2.2, .34, 1, "#a83a64", "#f0835a"), (-.7, 5.02, 1.6, .24, 2, "#7f2f68", "#d2566a"), (2.95, 4.75, 1.9, .30, 3, "#a03866", "#ef7a58"), (4.9, 4.98, 2.6, .36, 4, "#6f2a66", "#b9486a"), (6.9, 4.05, 2.2, .30, 5, "#a83c60", "#ee8056"), (4.6, 3.75, 1.5, .18, 6, "#d9604e", "#ffb060"), (-2.3, 3.45, 1.4, .17, 7, "#d9604e", "#ffb060"), (2.3, 3.10, 1.3, .13, 8, "#ee8a4c", "#ffcf80"), (-.55, 2.78, 1.2, .11, 9, "#ee8a4c", "#ffcf80"), (7.9, 5.1, 1.5, .24, 10, "#5c2562", "#94396a")): cloud_(a[0], a[1], a[2], a[3], a[4], a[5], a[6], 113 - a[4] * .4, .66, 1 if a[0] < sx else -1)
    # far ranges, then the table mountains
    q = random.Random(4); ridge([(-5 + i * .8, 2.27 + q.uniform(-.10, .14)) for i in range(20)], 1.6, 106, "#e88f58", (1.05, .92, 1.0, .88), .66, seed=2); ridge([(-5 + i * .6, 2.18 + q.uniform(-.05, .07)) for i in range(26)], 1.6, 103, "#d9795a", (1.05, .94, 1.0, .9), .66, seed=3)
    M = [mesa(9, 11, "#9a3f5a", "#7f3256", "#c86a56", 1), mesa(7, 12.5, "#a64a5a", "#863858", "#d0745a", 2, 22), mesa(12, 9, "#8f3a5a", "#742e54", "#c06058", 3, 30)]
    for px, y, i, s, rz in ((-3.5, 72, 0, 1.15, 0), (-1.55, 92, 1, .85, 40), (-2.5, 96, 2, .9, 10), (3.55, 88, 1, 1.0, 100), (4.75, 74, 2, 1.05, 60), (.18, 95, 1, .56, 10), (1.66, 97, 0, .60, 70), (.78, 99, 2, .34, 30), (6.8, 80, 0, 1.6, 200), (8.6, 66, 1, 1.4, 30), (3.2, 97, 2, .7, 90)): inst(M[i], (X(px, y), y, -.2), rz, s)
    # ground: sand with ruts, blown ripples, flat stones
    def soil(n, x, y, *_):
        p = n.vec(x, y); u = n.f("SUBTRACT", x, n.f("MULTIPLY", n.f("ADD", n.f("MAXIMUM", y, -4.0), D), VX / D)); w = n.f("SUBTRACT", n.noise(n.vec(0.0, y), .35, 2), .5); u = n.f("ADD", u, n.f("MULTIPLY", w, .45))
        q = n.noise(n.vec(x, n.f("MULTIPLY", y, 1.7)), .30, 3, .5); c = n.mix("#d3a068", "#c39062", n.step(q, .485, .505)); c = n.mix(c, "#dfb074", n.step(q, .585, .605)); c = n.mix(c, "#b27c60", n.step(q, .40, .385, 0, .6))
        rip = n.f("SINE", n.f("ADD", n.f("MULTIPLY", y, 9.0), n.f("MULTIPLY", n.noise(p, .8, 2), 16.0))); far = n.step(y, 14, 2); c = n.mix(c, "#f0a868", n.f("MULTIPLY", n.f("MULTIPLY", n.step(rip, .72, .90), n.step(n.noise(p, .45, 2), .54, .60)), .55))
        rut, bank = None, None; e = n.f("MULTIPLY", n.f("SUBTRACT", n.noise(p, 1.6, 2), .5), .07)
        for o, wd in ((-.78, .085), (.78, .085), (1.62, .055)):
            d = n.f("ADD", n.f("ABSOLUTE", n.f("SUBTRACT", u, n.f("ADD", o, n.f("MULTIPLY", w, .5 if wd < .08 else 0.0)))), e); a = n.step(d, wd + .02, wd - .01); b = n.f("MULTIPLY", n.step(d, wd + .16, wd + .05), n.f("SUBTRACT", 1.0, a)); rut = a if rut is None else n.f("MAXIMUM", rut, a); bank = b if bank is None else n.f("MAXIMUM", bank, b)
        on = n.step(y, -14, -3, .35, 1.0); c = n.mix(c, "#f2a766", n.f("MULTIPLY", bank, n.f("MULTIPLY", on, .38))); c = n.mix(c, "#8e5a58", n.f("MULTIPLY", rut, n.f("MULTIPLY", on, .60)))
        st = n.new("TexVoronoi", {"Vector": p, "Scale": 1.9, "Randomness": 1.0}, out="Distance"); pick = n.split(n.new("TexVoronoi", {"Vector": p, "Scale": 1.9}, out="Color"))[0]; c = n.mix(c, "#a2564a", n.f("MULTIPLY", n.step(st, .085, .075), n.step(pick, .70, .71))); c = n.mix(c, "#6a3a68", n.step(y, -1.5, -11, 0, .62)); street = n.step(n.f("ABSOLUTE", u), 9, 5.5); c = n.mix(n.mix(c, "#a8705c", .35), c, street)
        return dict(col=c, rough=.95, spec=.1, bump=(n.f("SUBTRACT", n.f("MULTIPLY", n.noise(p, 3.0, 4), .5), n.f("MULTIPLY", rut, .5)), .35, .05))
    ground(h, soil, y1=130, ny=230)
    def put(o, px, y, rz=0, s=1.0, rx=0, ry=0): p = (X(px, y), y); return inst(o, (*p, h(*p) - .02), rz, s, rx, ry)
    # the street
    put(house(5.0, 3.2, 4.7, "BANKA", 1, PLUM, seed=1), -2.80, 9.5, 36); put(house(6.2, 3.6, 6.0, "SALON", 2, PLUM, seed=2, top="arch"), 5.62, 8.8, -30, 1.02)
    put(house(5.0, 3.2, 5.4, "HOTEL", 2, "#8a4468", seed=3, top="gable"), 3.45, 18.5, -46, 1.0); put(house(4.6, 3.0, 4.4, "POŠTA", 1, "#8a4468", seed=4, top="gable", lit=False), -2.02, 18.5, 52, 1.0)
    H = [house(4.8, 3.0, 4.6, "", 1, PLUM, seed=5, top="step", lit=False, far=True), house(5.2, 3.6, 5.4, "", 2, "#8a4468", seed=6, top="arch", far=True), house(4.6, 3.0, 4.2, "", 1, ROSE, seed=7, top="gable", lit=False, far=True)]
    for px, y, i, rz in ((8.35, 5.5, 2, -34), (3.05, 28, 0, -62), (2.62, 37, 2, -68), (2.32, 47, 1, -74), (2.08, 58, 0, -78), (1.88, 72, 2, -80), (-1.28, 28, 2, 62), (-.82, 38, 0, 70), (-.46, 49, 2, 74), (-.18, 62, 0, 78), (.06, 76, 2, 80), (-3.7, 21, 1, 30), (5.2, 27, 0, -20), (6.4, 24, 2, -14), (7.6, 20, 1, -26), (-3.6, 33, 0, 20)): put(H[i], px, y, rz, 1.05)
    put(tower(), 2.98, 36, -16, 1.08); put(water_tower(), -1.72, 25, 14, 1.0)
    # poles along the left side, their wires run out to the sun
    TP = telegraph(); ys = (1.8, 14, 24, 35, 47, 61, 78); P = [(axis(y) - 5.35 - (.5 if y < 5 else 0), y) for y in ys]
    for i, (x, y) in enumerate(P): inst(TP, (x, y, h(x, y)), 8, 1.0, 0, (-1) ** i * 1.5)
    with Block(True):
        for a, b in zip([(-7.4, -6.0)] + P, P):
            for dx, z in ((-.86, 7.25), (.86, 7.25), (.66, 6.65)): wire(sag((a[0] + dx, a[1] - .1, z), (b[0] + dx, b[1] - .1, z), .5), .014 + .0002 * b[1], DARK)
    # what stands about in the street
    B, BW, Q, Q2, W, HR, TR = barrel(TERRA, DARK), barrel(PLUM, DARK, "#b08ab0"), crate(TERRA), crate("#8f4a4e", .6), cartwheel(.62, 10, PLUM, TERRA, DARK), hitch(), trough()
    for px, y, s, o in ((-2.62, 2.6, 1.05, B), (-3.02, 3.1, 1.05, BW), (-1.95, 8.4, 1.1, B), (4.15, 4.9, 1.1, B), (4.42, 5.4, 1.1, BW), (4.62, 4.7, 1.0, B), (7.4, 3.8, 1.1, B), (2.72, 13.5, 1.1, B), (-1.55, 14.5, 1.1, B)): put(o, px, y, px * 77, s)
    for px, y, rz, s, o in ((-3.15, 1.9, 22, 1.0, Q), (-2.78, 1.7, -12, .85, Q2), (5.05, 3.4, -20, 1.1, Q), (5.55, 3.7, 10, 1.0, Q), (4.75, 2.6, 24, 1.0, Q2), (3.05, 12.5, -20, 1.0, Q)): put(o, px, y, rz, s)
    inst(Q2, (X(5.28, 3.55), 3.55, .86), 14, 1.05); put(HR, -2.2, 6.2, 40); put(HR, 4.05, 7.2, -34, 1.0); put(TR, 6.4, 3.6, -14, 1.0); put(W, -2.35, 3.6, 24, 1.05, -14); put(W, 4.05, 4.0, -26, 1.0, -16)
    wg, wh = wagon(); p = (X(7.0, 1.6), 1.6); inst(wg, (*p, 0), -20, 1.0); a = math.radians(-20)
    for dx, dy in ((-1.15, -.82), (1.15, -.82), (-1.15, .8), (1.15, .8)): inst(wh, (p[0] + dx * math.cos(a) - dy * math.sin(a), p[1] + dx * math.sin(a) + dy * math.cos(a), 0), -20, 1.0)
    C = [cactus(1, ((-1, .75, .75), (1, 1.05, .62))), cactus(2, ((1, .6, .8),)), cactus(3, ((-1, 1.0, .5), (1, .55, .9)))]
    for px, y, i, s, rz in ((-3.42, 4.6, 0, 1.25, 10), (8.0, 3.0, 2, 1.3, 0), (3.72, 9.6, 1, 1.0, -10), (6.05, 5.6, 1, .8, 20), (-3.35, -1.2, 2, .62, 24), (1.72, 40, 0, 1.6, 0), (-.95, 24, 1, 1.4, 0)): put(C[i], px, y, rz, s)
    S = []
    for i in range(4):
        with Block() as b: boulder(.24, i + 40, "#94604e", top="#d29a68")
        S.append(b.ob)
    out = lambda x, y: clearing(x, y, 3.2, 4.8) > .5 and abs(x - axis(max(y, 0))) > 3.0
    scatter(S, 110, h, (-12, 20), (-11, 26), (.25, 1.3), out, .02)
    g = [blades(("#9a5a48", "#f0ae5e"), 18, .34, .012, .6, i) for i in range(4)]; scatter(g, 420, h, (-14, 24), (-11, 26), (.7, 1.7), out)
    with Block() as b:                                       # tumbleweed
        for i in range(34): a, e, k = r.uniform(0, TAU), r.uniform(-1.2, 1.2), r.uniform(.8, 1.1); wire([(.30 * k * math.cos(a + t) * math.cos(e * (1 - t * .3)), .30 * k * math.sin(a + t) * math.cos(e * (1 - t * .3)), .30 + .28 * k * math.sin(e * (1 - t * .3) + .2 * t)) for t in np.linspace(0, 1.9, 6)], .008, ("#c98a52", "#9a5a48")[i % 2], "leaf", 3)
    put(b.ob, 3.05, 5.0, 0, 1.0); put(b.ob, -1.62, 5.6, 50, .85); put(b.ob, 5.7, .6, 90, 1.1)
    # in front at the edges, against the light
    for px, y, s in ((-3.55, -2.6, 1.5), (7.9, -2.2, 1.8), (7.2, -3.0, 1.1)): put(S[int(s * 10) % 4], px, y, 30, s)
    for i in range(40):
        px, y = r.uniform(-3.6, 8.2), r.uniform(2, 22)
        if not -1.8 < px < 2.0: ell(r.uniform(.008, .016), (X(px, y), y, r.uniform(.3, 5)), "#ffd08a", n=6, emit=1.6)
    return dict(fog=("#f49a5e", 30, .010, .42), skyfog=0, ev=.12)
