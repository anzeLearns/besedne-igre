"""World "izziv", the daily challenge: an old graveyard under a blood-orange moon.  A path leads between the
graves to an iron gate and on to the castle on its hill; violet mist lies between the rows of bare trees."""
from kit import *
import kit

STONE, STONE2, SLATE, IRON, MOSS, AMBER = "#8f86a8", "#6f668c", "#3b3358", "#2a2340", "#5d7a58", "#ffb04a"
IVY = ("#3f6b52", "#2f5548", "#58805a", "#6b4a5e")
PATH = ((-9, 1.2), (0, 2.4), (3.4, 3.75), (7, 4.75), (10.5, 5.05), (15, 5.9), (21, 7.2), (28, 10.6), (36, 11.6), (46, 12.3))
path = lambda y: float(np.interp(y, [p[0] for p in PATH], [p[1] for p in PATH]))
HILL = (12.4, 45)


def h(x, y):
    c = clearing(x, y, 3.7, 8); d = math.hypot(x - HILL[0], (y - HILL[1]) * 1.1)
    z = c * (.30 * noise.fractal(Vector((x * .17, y * .17, 48.5)), 1, 2, 3) + .10 + .022 * max(0, y - 4)) + 3.6 * math.exp(-(d / 11) ** 2) + 2.6 * float(smooth(26, 60, y)) * (1 + .5 * noise.noise(Vector((x * .05, y * .05, 3))))
    return z + .9 * math.exp(-(((x + 6.8) / 5) ** 2 + ((y - 16) / 5) ** 2)) - .06 * math.exp(-((x - path(y)) / .8) ** 2) * c


# ---------------------------------------------------------------- stones
def moss_(p, q): return MOSS if q[2] > .6 else STONE
def panel(poly, y, d=.03, col=STONE2): board(poly, d, col, "stone", y, .008, .5, .1)
def cross(x, z, s, y, col="#a9a0c0", w=.16): board([(x + a * s, z + b * s) for a, b in ((-w, -1), (w, -1), (w, .1), (.62, .1), (.62, .1 + 2 * w), (w, .1 + 2 * w), (w, 1), (-w, 1), (-w, .1 + 2 * w), (-.62, .1 + 2 * w), (-.62, .1), (-w, .1))], .035, col, "stone", y, .006, .5, .1)
def rosette(x, z, r, y, n=6, col="#a9a0c0"):
    board(ngon(r, 12, x, z), .03, STONE2, "stone", y, .006, .6, 0)
    for i in range(n): a = TAU * i / n; board([(x + r * .16 * math.cos(a), z + r * .16 * math.sin(a)), (x + r * .55 * math.cos(a - .30), z + r * .55 * math.sin(a - .30)), (x + r * .86 * math.cos(a), z + r * .86 * math.sin(a)), (x + r * .55 * math.cos(a + .30), z + r * .55 * math.sin(a + .30))], .03, col, "stone", y - .018, 0, 0, 0)


def grave(kind, seed):
    """stone that stands on a plinth, carved with patterns, never with letters"""
    r = random.Random(seed)
    with Block() as b:
        if kind != "cross": cube((-.42, -.20, -.12), (.42, .20, .12), STONE2, "stone", .025)
        if kind == "round":
            board(arch(.66, .10, 1.06, 7), .19, moss_, "stone", 0, .030, .55, .4); board(arch(.50, .20, .96, 7), .02, STONE2, "stone", -.10, .008, .5, .3); rosette(0, .70, .15, -.12)
            for z in (.30, .38, .46): board(rect(-.17 + .03 * (z > .4), .17 - .03 * (z > .4), z, z + .025), .02, "#5a5278", "stone", -.115, 0, 0, 0)
        if kind == "gothic":
            board(arch(.64, .10, 1.28, 9, .55), .20, moss_, "stone", 0, .030, .55, .4); board(arch(.46, .22, 1.12, 9, .55), .02, STONE2, "stone", -.105, .008, .5, .3); cross(0, .68, .24, -.125)
        if kind == "shoulder":
            board([(-.36, .1), (.36, .1), (.36, .84), (.27, .90), (.25, .98), (.12, 1.05), (0, 1.16), (-.12, 1.05), (-.25, .98), (-.27, .90), (-.36, .84)], .20, moss_, "stone", 0, .028, .55, .4)
            board(rect(-.25, .25, .22, .58), .02, STONE2, "stone", -.105, .008, .5, .2); rosette(0, .82, .12, -.115, 5)
            for s in (-1, 1): board([(s * .06, .40), (s * .20, .34), (s * .21, .46), (s * .14, .52)], .03, "#a9a0c0", "stone", -.125, 0, 0, 0)
        if kind == "cross":
            cube((-.36, -.26, -.12), (.36, .26, .16), STONE2, "stone", .03); cube((-.24, -.18, .14), (.24, .18, .32), STONE, "stone", .025)
            board([(-.10, .30), (.10, .30), (.085, .92), (.42, .90), (.42, 1.10), (.085, 1.09), (.10, 1.52), (-.10, 1.52), (-.085, 1.09), (-.42, 1.10), (-.42, .90), (-.085, .92)], .17, STONE, "stone", 0, .026, .6, .35)
            R = [[(q * math.cos(TAU * i / 14), y, 1.0 + q * math.sin(TAU * i / 14)) for i in range(14)] for q, y in ((.34, -.055), (.34, .055), (.25, .055), (.25, -.055))]; carve(loft(R, closed=True), STONE2, "stone", .010, .6, .2); rosette(0, 1.0, .085, -.09, 4)
        if kind == "obelisk":
            cube((-.32, -.32, .08), (.32, .32, .34), STONE, "stone", .03); carve(loft([cham(w, w, w, z, .02) for z, w in ((.32, .22), (.40, .20), (1.62, .12), (1.80, .01))]), STONE, "stone", .02, .6, .35)
            for z in (.62, 1.36): carve(loft([cham(w + .02, w + .02, w + .02, z + d, .02) for d, w in ((-.04, .19 - .06 * (z - .4)), (.04, .19 - .06 * (z - .4)))]), STONE2, "stone", .01, .6, .2)
            board([(-.06, .84), (0, .74), (.06, .84), (0, .98)], .03, "#a9a0c0", "stone", -.18, .006, .5, 0)
        if kind == "broken":
            board([(-.34, .1), (.34, .1), (.34, .50), (.20, .62), (.08, .56), (-.06, .74), (-.18, .70), (-.34, .86)], .20, moss_, "stone", 0, .028, .55, .4); board(rect(-.22, .22, .20, .46), .02, STONE2, "stone", -.105, .008, .5, .2)
            board([(-.30, 0), (.12, 0), (.30, .16), (.14, .40), (-.02, .34), (-.16, .42), (-.30, .30)], .17, moss_, "stone", 0, .028, .55, .3).at((.30, -.42, .05), (-78, 12, 24))
        if kind in ("round", "gothic", "broken"): ivy([(-.30, -.12, .05), (-.24, -.12, .4), (-.28, -.12, .75)], 26, IVY, .06, .07, seed=seed)
        for i in range(3): boulder(r.uniform(.05, .10), seed * 9 + i, STONE2).at((r.uniform(-.5, .5), r.uniform(-.38, -.24), .02))
    return b.ob


def tomb():
    """table tomb: a slab on four pillars, a carved front; the small things of the game stand on it"""
    with Block() as b:
        cube((-.92, -.42, -.05), (.92, .42, .10), STONE2, "stone", .03); cube((-.74, -.27, .10), (.74, .27, .47), STONE, "stone", .02); cube((-.94, -.41, .47), (.94, .41, .60), "#9d94b6", "stone", .035, .6)
        for x in (-.74, .74): cube((x - .08, -.33, .10), (x + .08, -.20, .48), "#9d94b6", "stone", .02, .5)
        for x in (-.40, .0, .40): board(arch(.28, .14, .42, 5, .4), .03, STONE2, "stone", -.28, .008, .6, .2).at((x, 0, 0)); board([(x - .05, .25), (x, .17), (x + .05, .25), (x, .35)], .03, "#a9a0c0", "stone", -.30, .005, .5, 0)
        ivy([(.95, -.40, .60), (.88, -.43, .35), (.80, -.44, .05)], 34, IVY, .055, .06)
    return b.ob


def pillar(lamp=False, hh=2.0):
    """stone post of the fence, with a cap or a lantern"""
    r = random.Random(5)
    with Block() as b:
        cube((-.36, -.36, -.4), (.36, .36, .22), STONE2, "stone", .03); n = 5
        for i in range(n): z = .22 + (hh - .42) * i / n; q = .275 + r.uniform(-.012, .012); cube((-q, -q, z), (q, q, z + (hh - .42) / n - .012), STONE if i % 2 else "#857ba0", "stone", .025, .5, .2)
        cube((-.36, -.36, hh - .20), (.36, .36, hh - .06), "#9d94b6", "stone", .03, .6); carve(loft([cham(w, w, w, z, .02) for z, w in ((hh - .06, .30), (hh + .16, .06))]), STONE2, "stone", .02, .6, .2)
        ivy([(-.20, -.29, .1), (-.10, -.29, .7), (-.22, -.29, 1.3), (-.05, -.29, 1.8)], 70, IVY, .07, .09)
        if lamp: lantern_(hh + .12, .9)
    return b.ob


def lantern_(z, s):
    """six-sided iron lantern, foot at height z"""
    k = len(PILE); turned([(.05, 0), (.04, .08), (.15, .11), (.17, .15)], 6, IRON, "iron", bev=.008); turned([(.12, .15), (.17, .46)], 6, "#ffc258", "glow:2.2", bev=0, grad=.25); turned([(.24, .46), (.21, .52), (.06, .70), (.05, .76), (.02, .84)], 6, IRON, "iron", bev=.010)
    for i in range(6): a = TAU * (i + .5) / 6; wire([(.125 * math.cos(a), .125 * math.sin(a), .14), (.178 * math.cos(a), .178 * math.sin(a), .47)], .012, IRON)
    move(PILE[k:], (0, 0, z), (0, 0, 0), s)


def lamp_post():
    with Block() as b:
        turned([(.20, -.1), (.17, .12), (.08, .22), (.055, .34), (.045, 1.55)], 6, IRON, "iron"); turned([(.075, .85), (.075, .92)], 6, IRON, "iron", bev=.006)
        wire([(0, 0, 1.50), (.02, 0, 1.78), (.20, 0, 1.92), (.40, 0, 1.84), (.44, 0, 1.70)], .026, IRON, n=5); wire([(0, 0, 1.40), (.14, 0, 1.52), (.20, 0, 1.70), (.12, 0, 1.76)], .016, IRON); k = len(PILE); lantern_(0, .95); move(PILE[k:], (.44, 0, .93))
    return b.ob


def scroll(x, z, r, s=1, y=0, w=.013, turns=1.15, a0=-math.pi / 2):
    wire([(x + s * r * (1 - .72 * t) * math.cos(a0 + t * turns * TAU), y, z + r * (1 - .72 * t) * math.sin(a0 + t * turns * TAU)) for t in np.linspace(0, 1, 13)], w, IRON)


def fence_(L=2.6, lean=0):
    """wrought iron between two pillars, from x 0 to L"""
    with Block() as b:
        n = 11
        for z in (.22, 1.02, 1.22): bar((0, 0, z), (L, 0, z), .035, .035, IRON, m="iron", bev=.006, jit=.003)
        for i in range(n):
            x = L * (i + .5) / n; t = 1.62 - .22 * math.sin(math.pi * (i + .5) / n); wire([(x, 0, .02), (x, 0, t)], .017, IRON); carve(loft([[(x + q * a, q * b * .5, t + z) for a, b in ((-1, 0), (0, -1), (1, 0), (0, 1))] for q, z in ((.02, -.02), (.052, .05), (.002, .20))]), IRON, "iron", 0, 0, 0)
            if i % 2: scroll(x, 1.12, .075, 1 if i % 4 == 1 else -1, 0, .010, 1.0)
            else: turned([(.03, .60), (.042, .64), (.03, .68)], 5, IRON, "iron", (x, 0, 0), 0)
        ivy([(L * .1, -.03, .05), (L * .16, -.03, .6), (L * .3, -.03, 1.0)], 34, IVY, .06, .07)
    return b.ob


def gate():
    """iron arch over the path and one open wing; the pillars stand at x -1.25 and 1.25"""
    with Block() as b:
        arc = lambda r, z: [(r * math.cos(a), 0, z + r * .62 * math.sin(a)) for a in np.linspace(math.pi, 0, 15)]
        for r, z, w in ((1.20, 2.10, .032), (.98, 2.10, .022)): wire(arc(r, z), w, IRON, n=5)
        for i in range(9): a = math.pi * (i + 1) / 10; wire([(.98 * math.cos(a), 0, 2.1 + .98 * .62 * math.sin(a)), (1.2 * math.cos(a), 0, 2.1 + 1.2 * .62 * math.sin(a))], .014, IRON)
        for s in (-1, 1): scroll(s * .26, 3.03, .17, s, 0, .020, 1.2); scroll(s * .62, 2.90, .11, s, 0, .015, 1.1)
        carve(loft([[(q * a, q * b * .5, 2.86 + z) for a, b in ((-1, 0), (0, -1), (1, 0), (0, 1))] for q, z in ((.03, 0), (.09, .22), (.03, .36), (.002, .74))]), IRON, "iron", .008, .6, 0)
        for s, rz in ((-1, 58), (1, -72)):                    # wings
            k = len(PILE); w = 1.16
            for z in (.16, 1.0, 1.24): bar((0, 0, z), (w, 0, z), .04, .04, IRON, m="iron", bev=.006, jit=.002)
            for i in range(7): x = w * i / 6; t = 1.55 + .5 * (i / 6) ** 1.5; wire([(x, 0, .10), (x, 0, t)], .018 if i % 6 else .03, IRON); carve(loft([[(x + q * a, q * c * .5, t + z) for a, c in ((-1, 0), (0, -1), (1, 0), (0, 1))] for q, z in ((.02, -.02), (.05, .05), (.002, .18))]), IRON, "iron", 0, 0, 0)
            for i in range(3): scroll(w * (i + .5) / 3, 1.12, .09, 1 if i % 2 else -1, 0, .011, 1.0); scroll(w * (i + .5) / 3, .42, .13, -1 if i % 2 else 1, 0, .012, 1.1)
            move(PILE[k:], scale=(-s, 1, 1)); move(PILE[k:], (s * 1.05, 0, 0), (0, 0, rz * (1 if s < 0 else 1)))
    return b.ob


def slates(x0, x1, z0, z1, rows, w, col=SLATE, seed=1, hole=None):
    """shingles on the plane y = 0 facing -Y, lower rows over upper ones is left out: rows overlap upwards"""
    r = random.Random(seed); dz = (z1 - z0) / rows
    for j in range(rows):
        x = x0 - (w / 2 if j % 2 else 0)
        while x < x1:
            a, b = max(x, x0), min(x + w * .94, x1); zz = z0 + dz * j; x += w
            if b - a < .05 or hole and hole((a + b) / 2, zz): continue
            q = r.uniform(-.02, .02); board([(a, zz + q), ((a + b) / 2, zz - .04 + q), (b, zz + q), (b, zz + dz * 1.15), (a, zz + dz * 1.15)], .045, tuple(A(rgb(col)) * r.uniform(.8, 1.3)), "stone", 0, .010, .5, .15).at(rot=(-3, 0, 0))


def chapel():
    """small old chapel, front towards -Y, middle of the front at the origin"""
    w, ea, ri, d = 1.55, 2.5, 4.9, 4.6; r = random.Random(4)
    with Block() as b:
        carve(loft([cham(w - .06, -.02, d, z, .02) for z in (-.8, ea)]), STONE2, "stone", 0, 0, .4); board([(-w + .06, ea), (w - .06, ea), (0, ri - .05)], d, STONE2, "stone", d / 2)
        rows = 13; H = ri
        for j in range(rows):                                   # stone courses of the front
            z0, z1 = H * j / rows, H * (j + 1) / rows - .014; half = lambda z: w if z < ea else w * (1 - (z - ea) / (ri - ea)); x = -half(z0) - (.2 if j % 2 else 0)
            while x < half(z0):
                a = max(x, -half(z0)); x += r.uniform(.42, .74); e = min(x - .014, half(z0))
                if e - a < .08 or (abs((a + e) / 2) < .55 and z0 < 2.0) or math.hypot((a + e) / 2, (z0 + z1) / 2 - 3.05) < .46: continue
                board([(a, z0), (e, z0), (min(e, max(half(z1), a + .02)), z1), (max(a, -half(z1)), z1)], .12, tuple(A(rgb(STONE)) * r.uniform(.78, 1.08)), "stone", r.uniform(-.02, .012), .018, .5, .2)
        for q, y, c in ((1.10, -.10, "#9d94b6"), (.92, -.13, STONE2)): board(arch(q, 0, 2.02 + q * .12, 9, .45), .14, c, "stone", y, .02, .6, .3)
        glow(arch(.74, .06, 1.92, 9, .45), .05, -.20, "#d9813a", .9)
        for x in (-.18, .0, .18): bar((x, -.235, .06), (x, -.235, 1.80 - 1.6 * abs(x)), .13, .04, "#4a2f3c", up=(0, -1, 0), grain=1, bev=.008)
        for z in (.45, 1.20): bar((-.33, -.265, z), (.33, -.265, z), .05, .025, IRON, up=(0, -1, 0), m="iron", bev=.005)
        board(ngon(.50, 14, 0, 3.05), .14, "#9d94b6", "stone", -.08, .02, .6, .2); board(ngon(.40, 14, 0, 3.05), .05, IRON, "iron", -.14, 0, 0, 0)          # rose window
        for i in range(8):
            a0, a1 = TAU * (i + .08) / 8, TAU * (i + .92) / 8; P = lambda q0, q1: [(q0 * math.cos(a0), 3.05 + q0 * math.sin(a0)), (q1 * math.cos(a0), 3.05 + q1 * math.sin(a0)), (q1 * math.cos((a0 + a1) / 2) * 1.06, 3.05 + q1 * math.sin((a0 + a1) / 2) * 1.06), (q1 * math.cos(a1), 3.05 + q1 * math.sin(a1)), (q0 * math.cos(a1), 3.05 + q0 * math.sin(a1))]
            glow(P(.13, .33), .03, -.18, ("#ffb347", "#ff8c42")[i % 2], 1.0)
        glow(ngon(.09, 8, 0, 3.05), .03, -.18, "#ffd98a", 1.2)
        for s in (-1, 1):                                        # verge stones, buttresses, roof
            bar((s * (w + .22), -.05, ea - .22), (0, -.05, ri + .12), .34, .16, "#9d94b6", up=(s * (ri - ea), 0, w), m="stone", bev=.03, st=5)
            for j, (q, z0, z1) in enumerate(((.34, -.8, 1.0), (.24, 1.0, 1.85))): cube((s * (w + .02) - .16, -q, z0), (s * (w + .02) + .16, .1, z1), STONE, "stone", .025, .5)
            carve(loft([[(s * (w + .02) + x, y, z) for x, y in ((-.16, -.24 if z < 2 else .0), (.16, -.24 if z < 2 else .0), (.16, .1), (-.16, .1))] for z in (1.85, 2.10)]), STONE2, "stone", .02, .5)
            L = math.hypot(w + .3, ri - ea + .2); k = len(PILE); slates(0, d, 0, L, 11, .42, seed=s + 3, hole=lambda x, z, s=s: s > 0 and math.hypot(x - 1.2, z - 2.0) < .5)
            an = math.degrees(math.atan2(ri - ea + .2, w + .3)); move(PILE[k:], rot=(-90 + an, 0, 0)); move(PILE[k:], rot=(0, 0, 90 * s)); move(PILE[k:], (s * (w + .30), 0 if s > 0 else d, ea - .26))
        cube((-.30, .5, ri - .55), (.30, 1.1, ri + .45), STONE, "stone", .03)       # bell turret
        for s in (-1, 1): cube((s * .22 - .07, .52, ri + .45), (s * .22 + .07, 1.08, ri + 1.0), "#9d94b6", "stone", .02)
        turned([(.03, ri + .92), (.07, ri + .84), (.10, ri + .66), (.15, ri + .58)], 8, "#8a5a3a", "brass", (0, .8, 0)); carve(loft([cham(q, q, q, z, .02) for z, q in ((ri + 1.0, .40), (ri + 1.12, .36), (ri + 1.85, .02))]), SLATE, "stone", .02, .6, .3).at((0, .8, 0)); cross(0, ri + 2.05, .26, .8, IRON, .11)
        ivy([(-w, -.10, .1), (-w * .85, -.10, 1.3), (-w * .95, -.10, 2.4), (-w * .5, -.12, 3.2)], 230, IVY, .09, .16); ivy([(w * .9, -.10, .1), (w * .8, -.10, 1.2)], 90, IVY, .09, .14, seed=2)
    return b.ob


def castle():
    """castle on its rock; origin: foot of the main tower"""
    r = random.Random(8); W1, W2 = "#5d4f86", "#4a3f70"
    def tower(x, y, z0, z1, w, roof, n=8, wins=2, crown=True):
        k = len(PILE); H = z1 - z0; turned([(w * 1.16, 0), (w * 1.02, H * .15), (w, H)], n, W1, "stone", bev=.03, grad=.45)
        if crown: turned([(w, H - .1), (w * 1.24, H + .16), (w * 1.24, H + .50)], n, W2, "stone", bev=.03); [cube((-.10, -.08, 0), (.10, .08, .24), W1, "stone", .02).at((w * 1.14 * math.cos(a), w * 1.14 * math.sin(a), H + .5), (0, 0, math.degrees(a) + 90)) for a in [TAU * i / n for i in range(n)]]
        turned([(w * 1.32, H + (.62 if crown else 0)), (w * .72, H + roof * .45), (w * .26, H + roof * .80), (.01, H + roof * 1.1)], n, SLATE, "stone", bev=.03, grad=.5)
        wire([(0, 0, H + roof * 1.05), (0, 0, H + roof * 1.05 + .7)], .025, IRON); board([(0, H + roof * 1.05 + .66), (.55, H + roof * 1.05 + .50), (0, H + roof * 1.05 + .36)], .02, "#a83a3a", "matte", 0, 0)
        for i in range(wins): a = -math.pi / 2 + r.uniform(-.5, .5); z = H * (.34 + .52 * i / max(wins, 1)) + r.uniform(0, .2); board(arch(w * .34, 0, w * .72, 5, .5), .06, W2, "stone", 0, .01).at((w * .97 * math.cos(a), w * .97 * math.sin(a), z), (0, 0, math.degrees(a) + 90)); glow(arch(w * .22, .04, w * .62, 5, .5), .05, -.03, "#ffb04a", 1.5).at((w * .99 * math.cos(a), w * .99 * math.sin(a), z), (0, 0, math.degrees(a) + 90))
        for i in range(3): z = H * (i + .7) / 3.6; turned([(w * 1.05, z), (w * 1.05, z + .07)], n, W2, "stone", bev=.01)
        move(PILE[k:], (x, y, z0))
    with Block() as b:
        for i, (x, y, q, z) in enumerate(((0, 0, 3.4, -1.2), (-2.4, -.6, 2.4, -1.6), (2.5, -.4, 2.6, -1.8), (.4, -2.0, 2.2, -2.2), (-4.0, .4, 2.0, -2.4), (4.4, .3, 2.1, -2.6), (-1.4, -2.6, 1.6, -2.6), (2.2, -2.7, 1.7, -2.8))): boulder(q, i, "#4a3d6b", top="#5f5486", n=8, flat=.75).at((x, y, z))
        tower(.4, .4, .6, 8.2, .95, 3.4, wins=3); tower(-1.9, 0, .3, 5.4, .66, 2.4); tower(2.5, .1, .2, 6.0, .70, 2.6); tower(-3.3, .6, -.4, 3.4, .52, 1.8, wins=1); tower(3.8, .5, -.6, 3.9, .5, 1.9, wins=1); tower(1.35, -.7, 3.0, 6.6, .36, 1.6, 6, 1, False); tower(-.55, -.6, 4.4, 7.0, .30, 1.4, 6, 1, False)
        cube((-3.3, -.2, -.5), (3.8, 1.0, 2.6), W2, "stone", .04)
        for i in range(12): x = -3.1 + i * .60; cube((x, -.26, 2.6), (x + .34, .1, 2.95), W1, "stone", .02)
        cube((-1.7, -.5, 0), (2.3, .9, 3.6), W1, "stone", .05); board([(-1.9, 3.6), (2.5, 3.6), (1.5, 4.9), (-.9, 4.9)], 1.7, SLATE, "stone", .2, .04)
        for x in (-1.2, -.5, .95, 1.65): glow(arch(.30, 2.1, 2.9, 5, .5), .05, -.52, "#ffa03c", 1.3).at((x, 0, 0))
        board(arch(1.0, -.4, 1.5, 7, .4), .1, W2, "stone", -.55, .02); glow(arch(.70, -.4, 1.3, 7, .4), .05, -.62, "#d9702e", .9)
    return b.ob


def raven():
    with Block() as b:
        c = "#241d38"; carve(loft([[(x * w, y, z + x2 * w * 1.0) for x, x2 in ((-1, 0), (-.6, .8), (.6, .8), (1, 0), (.6, -.8), (-.6, -.8))] for y, z, w in ((-.17, .26, .05), (-.08, .22, .10), (.06, .16, .10), (.18, .09, .055), (.34, .02, .035))]), c, "matte", .008, .7, .1)
        carve(loft([[(x * w, y, z + x2 * w) for x, x2 in ((-1, 0), (-.6, .8), (.6, .8), (1, 0), (.6, -.8), (-.6, -.8))] for y, z, w in ((-.27, .34, .04), (-.20, .36, .070), (-.12, .31, .060))]), c, "matte", .006, .7, .1); carve(loft([[(x * w, y, z + q * w) for x, q in ((-1, 0), (0, 1), (1, 0), (0, -1))] for y, z, w in ((-.26, .345, .028), (-.40, .315, .002))]), "#6a5f7a", "matte", 0)
        for s in (-1, 1): carve(loft([[(s * x, y, z) for y, z in P] for x, P in ((.10, ((-.10, .20), (.05, .26), (.30, .08), (.10, .08))), (.125, ((-.06, .20), (.05, .23), (.22, .10), (.10, .11))))]), "#33294c", "matte", 0); glow(ngon(.013, 6), .01, 0, "#ff6a3a", 3).at((s * .062, -.225, .375), (0, 0, s * 70)); wire([(s * .04, .02, .10), (s * .045, 0, -.01)], .010, "#4a4058")
    return b.ob


def bat(P=((0, .10), (.05, .16), (.09, .09), (.22, .17), (.42, .20), (.62, .06), (.50, .05), (.42, -.06), (.32, .00), (.20, -.12), (.10, -.03), (0, -.17))): return [*P, *[(-x, z) for x, z in P[-2:0:-1]]]


# ---------------------------------------------------------------- the world
def world():
    kit.SHADE = A(rgb("#3f2f78")); HAZE.clear(); HAZE.update(col="#5a56a0", y=(7, 58), most=.86, z=(.2, 9.5), rest=.42, power=.62); r = random.Random(12)
    sky("#33306e", "#7a4a86", "#5a3a70", .80, "#4a3a80")
    sun(1.9, 36, -40, "#cdbcff", 4)                          # cool light from the front, as on the figures
    s = bpy.data.objects.new("moon", bpy.data.lights.new("moon", "SUN")); s.data.energy, s.data.color, s.data.angle = 2.3, rgb("#ff7a3c"), .06; s.rotation_euler = Vector((.42, 1, .42)).to_track_quat("Z", "Y").to_euler(); bpy.context.collection.objects.link(s)
    area((-7, -14, 9), (0, 0, 1), 900, "#8f8cff", 8)
    # the sky: violet above, glowing where the moon stands
    mx, mz, mr = 2.62, 3.72, 1.22
    def sky_(n, x, z):
        d = n.f("SQRT", n.f("ADD", n.f("POWER", n.f("SUBTRACT", x, mx), 2.0), n.f("POWER", n.f("MULTIPLY", n.f("SUBTRACT", z, mz), 1.15), 2.0))); w = n.noise(n.vec(n.f("MULTIPLY", x, .55), z, 0.0), 1.1, 3, .5, .6)
        c = n.ramp(n.f("DIVIDE", n.f("SUBTRACT", z, 1.6), 4.2), ((0, "#a0506e"), (.22, "#7a3f78"), (.52, "#43306e"), (1, "#1f1a48"))); e = n.f("ADD", d, n.f("MULTIPLY", n.f("SUBTRACT", w, .5), .9))
        c = n.mix(c, "#c4523f", n.step(e, 2.5, 1.0, 0, .75)); c = n.mix(c, "#ee7a3e", n.step(e, 1.75, 1.15, 0, .55))
        st = n.new("TexVoronoi", {"Vector": n.vec(x, z), "Scale": 5.5}, out="Distance"); c = n.mix(c, "#f2d9ff", n.f("MULTIPLY", n.step(st, .060, .030), n.f("MULTIPLY", n.step(z, 3.0, 4.6), n.step(d, 1.6, 2.6)))); return n.mul(c, n.grey(.80))
    canvas(125, sky_)
    def moon_(n, x, z):
        u, v = n.f("DIVIDE", n.f("SUBTRACT", x, mx), mr), n.f("DIVIDE", n.f("SUBTRACT", z, mz), mr); p = n.vec(u, v); a = n.noise(p, 1.7, 3, .5, .8); c = n.mix("#f59a52", "#e0683a", n.step(a, .47, .50)); c = n.mix(c, "#c24a32", n.step(a, .57, .60)); c = n.mix(c, "#ffc27a", n.step(a, .37, .34))
        q = n.new("TexVoronoi", {"Vector": p, "Scale": 2.7, "Randomness": .9}, out="Distance"); c = n.mix(c, "#d45a36", n.f("MULTIPLY", n.step(q, .17, .155), .6)); c = n.mix(c, "#ffb46a", n.f("MULTIPLY", n.f("MULTIPLY", n.step(q, .155, .165), n.step(q, .20, .19)), .5))
        return n.mix(c, "#b84430", n.step(n.f("ADD", n.f("MULTIPLY", u, .7), n.f("MULTIPLY", v, -.7)), .45, 1.05, 0, .7))
    o = canvas(118, moon_); V = [(X(mx + mr * a, 118), 118, Z(mz + mr * b, 118)) for a, b in ngon(1, 28)]; me = o.data; m = me.materials[0]; bpy.data.objects.remove(o); o = make(V, [tuple(range(28))]); o.data.materials.clear(); o.data.materials.append(m); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    for a in ((3.35, 4.25, 1.7, .24, 1, "#5a2f62", "#c4584a", 108), (1.55, 3.18, 1.5, .20, 2, "#6a3566", "#d9684a", 109), (-1.5, 4.55, 2.2, .34, 3, "#3a2a66", "#6a4484", 112), (-3.2, 3.55, 1.7, .26, 4, "#573470", "#9a5080", 113), (5.4, 3.75, 2.1, .32, 5, "#573062", "#a84a62", 111), (7.6, 4.7, 2.4, .38, 6, "#33265e", "#5c3c78", 112), (.35, 5.05, 1.5, .22, 7, "#33265e", "#573c7c", 110), (4.9, 5.0, 1.5, .22, 8, "#40295f", "#74447a", 110), (7.2, 3.0, 1.4, .18, 9, "#6d3a68", "#a8506a", 113)): cloud_(*a[:5], a[5], a[6], a[7], .62, 1 if a[0] < mx else -1)
    # far hills with the teeth of woods
    q = random.Random(3)
    for y, z, c, amp, step in ((104, 2.55, "#7a4676", .34, .9), (98, 2.32, "#64407a", .22, .7)): ridge([(-5 + i * step, z + q.uniform(-amp, amp)) for i in range(int(15 / step))], 1.4, y, c, (1.08, .94, 1.0, .88), .58, seed=int(y))
    for y, z, c in ((92, 2.24, "#573870"), (86, 2.08, "#4d3468")):
        P = []; x = -5
        while x < 10: w = q.uniform(.07, .13); t = z + .10 * math.sin(x * 1.3 + y) + q.uniform(-.02, .02); P += [(x, t), (x + w * .5, t + w * q.uniform(1.0, 1.7))]; x += w
        flat(P + [(10, 1.2), (-5, 1.2)], c, .58, y)
    # ground: violet earth, a paved path, and the glowing cracks all over it
    def masks(p): y = p[:, 1]; c = np.array([path(t) for t in y]); return np.column_stack([smooth(1.35, .55, np.abs(p[:, 0] - c)) * smooth(-1.5, 3.5, y), smooth(4.6, 3.0, np.hypot(p[:, 0] * .8, (y + .6) * .8)), smooth(9, 30, y)])
    def soil(n, x, y, a, b, c):
        p = n.vec(x, y); w = n.noise(p, 1.3, 2, .5); w2 = n.noise(n.vec(y, x), 1.3, 2, .5); v = n.vec(n.f("ADD", x, n.f("MULTIPLY", w, .9)), n.f("ADD", y, n.f("MULTIPLY", w2, .9)))
        q = n.noise(p, .55, 3, .55); col = n.mix("#545088", "#413e70", n.step(q, .47, .50)); col = n.mix(col, "#625e98", n.step(q, .60, .63)); col = n.mix(col, "#4c5f64", n.f("MULTIPLY", n.step(n.noise(p, .9, 3), .56, .60), n.step(b, .8, .2, 0, .8)))
        e = n.new("TexVoronoi", {"Vector": v, "Scale": .36}, feature="DISTANCE_TO_EDGE"); e2 = n.new("TexVoronoi", {"Vector": v, "Scale": 1.2}, feature="DISTANCE_TO_EDGE"); part = n.step(n.noise(p, .33, 2), .47, .56)
        cell = n.new("TexVoronoi", {"Vector": v, "Scale": .36}, out="Color"); t = n.split(n.new("SeparateColor", [cell]).node.outputs[0] if False else cell)[0]; col = n.mul(col, n.grey(n.f("ADD", .88, n.f("MULTIPLY", t, .24))))
        s = n.new("TexVoronoi", {"Vector": n.vec(x, n.f("MULTIPLY", y, .8)), "Scale": 1.7}, feature="DISTANCE_TO_EDGE"); st = n.split(n.new("TexVoronoi", {"Vector": n.vec(x, n.f("MULTIPLY", y, .8)), "Scale": 1.7}, out="Color"))[0]; pa = n.step(n.f("ADD", a, n.f("MULTIPLY", n.f("SUBTRACT", w, .5), .6)), .46, .52)
        col = n.mix(col, n.mix("#4a4070", n.mix("#8b80a8", "#756a96", st), n.step(s, .035, .055)), pa)
        near = n.step(y, 26, 6); wide = n.f("ADD", .002, n.f("MULTIPLY", n.step(w, .42, .7), .005)); L1 = n.step(e, n.f("ADD", wide, .005), wide); L2 = n.f("MULTIPLY", n.step(e2, .007, .002), n.f("MULTIPLY", part, n.step(b, .5, .1))); hot = n.f("MULTIPLY", n.f("MAXIMUM", L1, L2), near)
        g = n.f("MULTIPLY", n.f("ADD", n.step(e, .16, .01, 0, .55), n.f("MULTIPLY", n.step(e2, .08, .01, 0, .35), n.f("MULTIPLY", part, n.step(b, .5, .1)))), near); live = n.f("MULTIPLY", n.step(n.noise(p, .42, 2), .36, .62, .22, 1.0), n.step(b, .2, .9, 1.0, .55))
        rim = n.f("MULTIPLY", n.step(e, .05, .03), near); col = n.mix(col, "#2e2450", n.f("MULTIPLY", rim, .55))
        return dict(col=col, rough=.92, glow=n.mix("#c8301a", "#ff7a2e", hot), power=n.f("MULTIPLY", n.f("ADD", n.f("MULTIPLY", hot, 1.25), n.f("MULTIPLY", g, .13)), live), bump=(n.f("ADD", n.step(e, .0, .05), n.f("MULTIPLY", n.f("MULTIPLY", n.step(s, .0, .06), pa), .8)), .45, .05))
    ground(h, soil, masks)
    at = lambda px, y: (X(px, y), y, h(X(px, y), y))
    def put(o, px, y, rz=0, s=1.0, rx=0, ry=0, dz=0): p = at(px, y); return inst(o, (p[0], p[1], p[2] + dz), rz, s, rx, ry)
    # castle, chapel, gate
    inst(castle(), (HILL[0], HILL[1], h(*HILL) + .6), -4, .80)
    put(chapel(), -2.55, 13.5, 14, 1.0, dz=-.1); light((X(-2.55, 13.5) + .5, 12.0, 2.0), 60, "#ff9a4a", .4)
    gx, gy = path(10.5), 10.5; gz = h(gx, gy); inst(gate(), (gx, gy, gz), 0, 1.0); PL, PP = pillar(True, 2.25), pillar(False, 1.75)
    for s in (-1, 1): inst(PL, (gx + s * 1.42, gy, gz), 0, 1.0); light((gx + s * 1.42, gy - .5, gz + 2.75), 40, "#ffb04a", .15)
    F = fence_()
    for s in (-1, 1):
        for i in range(8 if s < 0 else 7):
            x0 = gx + s * (1.72 + 3.2 * i); y0 = gy + .25 * i * (1 if i < 3 else 1.4); x1 = x0 + s * 2.6; inst(F, (min(x0, x1), y0 + (.1 if s < 0 else 0), h((x0 + x1) / 2, y0) - .03), -s * 3, (1.02, 1, 1.0), r.uniform(-3, 3), r.uniform(-1.5, 1.5)); inst(PP, (x1 + s * .3, y0 + .15, h(x1 + s * .3, y0)), r.uniform(-3, 3), 1.0, 0, r.uniform(-2, 2))
    # graves
    G = {k: grave(k, i + 1) for i, k in enumerate(("round", "gothic", "shoulder", "cross", "obelisk", "broken"))}
    for px, y, k, s, rz in ((-2.45, 2.1, "round", 1.12, 14), (-3.05, 3.6, "cross", 1.2, 8), (-2.25, 4.6, "broken", 1.1, 20), (-2.95, 6.0, "gothic", 1.15, 10), (-2.05, 7.2, "shoulder", 1.1, 6), (-3.35, 8.0, "obelisk", 1.1, 0), (-1.45, 8.8, "cross", 1.0, 0), (-.55, 7.4, "shoulder", .95, -4), (.35, 8.7, "round", 1.0, 4), (1.15, 7.0, "gothic", 1.0, -6), (1.75, 8.6, "obelisk", 1.0, 0),
                          (3.35, 4.6, "gothic", 1.15, -16), (3.55, 7.4, "round", 1.1, -10), (3.95, 2.4, "shoulder", 1.15, -20), (4.7, 5.2, "cross", 1.3, -12), (5.35, 3.0, "broken", 1.2, -18), (4.45, 8.4, "obelisk", 1.15, 0), (6.0, 6.8, "round", 1.2, -14), (6.9, 4.2, "gothic", 1.3, -20), (7.6, 7.0, "cross", 1.3, -10), (5.3, 1.0, "round", 1.05, -24), (7.3, 1.4, "obelisk", 1.1, 0)):
        put(G[k], px, y, rz + r.uniform(-6, 6), s, r.uniform(-7, 5), r.uniform(-7, 7), -.03)
    inst(tomb(), (1.97, 3.4, 0), -4)
    # trees: two old ones in front, woods behind that fade into the mist
    T = [bare(4, 5.4, .36), bare(9, 5.6, .34), bare(13, 5.0, .30)]; W = [bare(30 + i, 5.6, .24, "#4a3c66", "#33284f", 3, 5, .26, 1.0, 0) for i in range(4)]
    for px, y, s, k, rz in ((-4.95, 2.2, 1.35, 0, 65), (7.95, 4.0, 1.5, 1, 160), (5.75, 9.5, 1.35, 2, 60), (-3.75, 17, 1.35, 1, 40)): put(T[k], px, y, rz, s, dz=-.1)
    k = 0
    for y0, y1, n, s in ((15, 21, 9, 1.15), (23, 32, 16, 1.25), (34, 50, 26, 1.35), (52, 66, 30, 1.5)):
        for i in range(n):
            y = r.uniform(y0, y1); px = -4 + 12.6 * (i + r.random()) / n
            if (-1.9 < px < 2.0 and y < 24) or 1.2 < px < 3.9 and 22 < y < 50 or abs(X(px, y) - path(y)) < 2: continue
            put(W[k % 4], px, y, r.uniform(0, 360), s * r.uniform(.8, 1.2), dz=-.15); k += 1
    # lights, pumpkins, candles, skulls
    LP = lamp_post()
    for px, y, rz, s in ((3.62, 3.4, 200, 1.15), (3.42, 8.2, 180, 1.05), (-1.98, 5.6, 0, 1.0)): p = at(px, y); inst(LP, p, rz, s, 0, r.uniform(-4, 4)); a = math.radians(rz); light((p[0] + .44 * s * math.cos(a), y - .35, p[2] + 1.25 * s), 34, "#ffb04a", .12)
    with Block() as b: lantern_(0, 1.0)
    for px, y, s in ((2.62, 2.7, .8), (-3.0, 1.7, .85)): p = at(px, y); inst(b.ob, p, 20, s); light((p[0], y - .3, .35), 9, "#ffb04a", .1)
    pu, ca, sk = item("pumpkin"), item("candle"), item("skull")
    for px, y, s, rz in ((-2.75, 1.45, .62, 22), (-2.30, 1.75, .40, 8), (3.95, 1.5, .66, -18), (4.45, 1.2, .44, -26), (6.35, .8, .80, -24), (-3.35, 4.4, .6, 26)): p = at(px, y); inst(pu, (p[0], y, p[2] - .03), rz, s); light((p[0], y - .62 * s, p[2] + .28 * s), 11 * s * s, "#ff8a22", .1)
    for px, y, s in ((-2.62, 2.9, .45), (4.25, 2.1, .5), (5.9, 2.2, .55), (-3.3, 2.75, .5)): p = at(px, y); inst(ca, (p[0], y, p[2] - .02), y * 40, s); light((p[0], y - .2, p[2] + s), 12 * s, "#ffb454", .08)
    for px, y, s, rz in ((5.0, 1.6, .36, -16),): p = at(px, y); inst(sk, (p[0], y, p[2] - .03), rz, s)
    RV = raven(); p = at(-3.05, 3.6); inst(RV, (p[0] - .32, 3.6, p[2] + 1.30), -35, 1.05); p = at(3.35, 4.6); inst(RV, (p[0], 4.6, p[2] + 1.42), 50, 1.1); inst(RV, (gx - 4.62, gy + .15, h(gx - 4.62, gy + .15) + 1.88), 30, 1.1)
    for px, z, s, a in ((1.62, 4.35, .26, 12), (1.98, 4.72, .20, -14), (3.35, 4.72, .24, 16), (3.02, 3.02, .15, -8), (-2.35, 4.85, .24, 14), (5.4, 4.3, .24, -12)): c, d = math.cos(math.radians(a)), math.sin(math.radians(a)); flat([(px + s * (x * c - v * d), z + s * (x * d + v * c)) for x, v in bat()], "#2a1d40", .5, 60)
    # grass, stones, fallen leaves
    out = lambda x, y: clearing(x, y, 3.2, 4.6) > .5 and abs(x - path(y)) > .75
    g = [blades(("#3f3a68", "#7a6a98"), 18, .34, seed=i) for i in range(3)] + [blades(("#34504e", "#5f7f68"), 16, .26, seed=9)]
    scatter(g, 900, h, (-12, 20), (-12, 13), (.7, 1.6), out); scatter(g, 260, h, (-22, 34), (13, 30), (1.2, 2.0), out)
    B = []
    for i in range(4):
        with Block() as b: boulder(.22, i, STONE2, top=MOSS if i % 2 else "#857ba0")
        B.append(b.ob)
    scatter(B, 90, h, (-10, 18), (-11, 14), (.3, 1.4), out, .02)
    with Block() as b:
        for i in range(7): a = r.uniform(0, 6); carve(([(-.05, 0, 0), (0, -.03, .012), (.06, 0, 0), (0, .035, .016)], [(0, 1, 2, 3)]), ("#a8553a", "#8a4458", "#c47a3e")[i % 3], "leaf", 0, 0, 0).at((r.uniform(-.5, .5), r.uniform(-.5, .5), .012), (r.uniform(-14, 14), 0, r.uniform(0, 360)), r.uniform(.8, 1.4))
    scatter([b.ob], 90, h, (-9, 14), (-9, 10), (.8, 1.5), lambda x, y: clearing(x, y, 3.0, 4.2) > .3)
    # in front, out of the light: an old stone and a leaning piece of fence at the edges
    for x, y, k, s, rz, ry in ((-3.05, -2.3, "cross", 1.0, 24, -9), (6.9, -2.5, "round", 1.15, -26, 7)): inst(G[k], (x, y, h(x, y) - .05), rz, s, -4, ry)
    for x, y, rz in ((-5.6, -1.2, 16),): inst(F, (x, y, h(x, y) - .05), rz, 1.0, 5, 3)
    for i in range(46):
        px, y = r.uniform(-3.6, 8.2), r.uniform(1.5, 16); z = r.uniform(.2, 4.6)
        if -1.8 < px < 2.0 and z > .7: continue
        ell(r.uniform(.010, .018), (X(px, y), y, z), r.choice(["#ff9a4a", "#ffc06a"]), n=6, emit=3)
    return dict(fog=("#6a5aa4", 24, .012, .34), skyfog=0, ev=.35)
