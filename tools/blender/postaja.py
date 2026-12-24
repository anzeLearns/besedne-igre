"""World "postaja", the night station of Chief Nace: a tiled platform with a row of lamps, a house with a clock
tower, tracks that sweep into the distance towards a town and moonlit hills, and a waiting locomotive under steam."""
from kit import *
import kit

WALL, WALL2, DARK, STEEL, BODY, TRIM, BRASS, GLOW, RED, CREAM, TEAL, OAK = "#2f7d84", "#1f5c68", "#143a4a", "#2b6572", "#26747c", "#e09a4e", "#d9a03c", "#ffc860", "#a8403a", "#d9cda8", "#2f9a90", "#7a4f42"
VX = -1.6                                                  # the tracks end here on the horizon
SL = VX / D                                                # how much they turn aside for every metre into the depth
line = lambda off, y: VX * (y + D) / D + off               # a line along the tracks
EDGE, T1, T2 = 8.95, 10.6, 14.4                            # platform edge and the middle of both tracks
AN = math.degrees(math.atan(-SL))                          # their turn against the y axis


def h(x, y): return -1.05 + 1.9 * float(smooth(26, 95, y)) + .5 * noise.noise(Vector((x * .06, y * .06, 4))) * float(smooth(18, 40, y))


def disc(p, r, x, y, z, hands=((-34, .52), (66, .70)), e=.9):
    """clock face looking to -Y"""
    board(ngon(r * 1.24, 14, x, z), .12, DARK, "wood", y + .04, .02, .6); board(ngon(r * 1.12, 14, x, z), .08, BRASS, "brass", y - .02, .015, .7); glow(ngon(r, 14, x, z), .04, y - .05, "#ffe2a0", e)
    for i in range(12): a = TAU * i / 12; board(rect(-r * .035, r * .035, r * (.70 if i % 3 == 0 else .78), r * .90), .02, "#4a3a3a", "matte", 0, 0, 0, 0).at((x, y - .08, z), (0, math.degrees(a), 0))
    for a, l in hands: board([(-r * .07, -r * .14), (r * .07, -r * .14), (r * .03, r * l), (-r * .03, r * l)], .03, DARK, "matte", 0, 0, 0, 0).at((x, y - .10, z), (0, a, 0))
    turned([(r * .08, 0), (r * .05, .04)], 8, BRASS, "brass", bev=0).at((x, y - .10, z), (90, 0, 0))


def bracket(x, y, z, s, col, d=.09):
    """carved console under a roof: a curl that grows out of the post; s = 1 looks to +x"""
    P = [(0, 0), (.62, 0), (.62, -.09), (.50, -.10), (.38, -.15), (.29, -.25), (.31, -.34), (.24, -.39), (.17, -.35), (.13, -.50), (.0, -.66)]; board([(a * s, b) for a, b in P][::s], d, col, "wood", y, .012, .5, .1).at((x, 0, z)); R = ngon(.055, 8, .235 * s, -.285); board(R, d + .03, TRIM, "wood", y, .008, .5, 0).at((x, 0, z))


def station():
    """house with a clock tower; origin: middle of the front at ground level"""
    r = random.Random(3); w, ea, ri, d = 6.4, 3.15, 5.1, 4.2; hw = w / 2
    with Block() as b:
        carve(loft([cham(hw - .08, -.06, d, z, .02) for z in (-.8, ea)]), DARK, "wood", 0, 0, .3); n = 11
        cube((-hw - .06, -.10, -.9), (hw + .06, d, .22), "#3c5f6c", "stone", .03)
        for i in range(n): z = .22 + (ea - .22) * (i + .5) / n; bar((-hw, 0, z), (hw, 0, z), (ea - .22) / n - .012, .09, tuple(mix(rgb(WALL), rgb(WALL2), r.uniform(0, .5))), up=(0, -1, 0), grain=3, r=r); bar((hw - .04, 0, z), (hw - .04, d, z), (ea - .22) / n - .012, .09, tuple(mix(rgb(WALL), rgb(WALL2), r.uniform(.2, .7))), up=(1, 0, 0), grain=1, r=r)
        for i in range(8): z = ea + (i + .5) * (ri - ea) / 8; k = (ri - z) / (ri - ea) * hw; bar((-k, 0, z), (k, 0, z), (ri - ea) / 8 - .012, .09, tuple(mix(rgb(WALL), rgb(WALL2), r.uniform(0, .5))), up=(0, -1, 0), grain=2, r=r)
        L = math.hypot(hw + .5, (ri - ea) * (hw + .5) / hw); m = 9
        for s in (-1, 1):                                      # shingled roof, barge boards with a carved end
            q = lambda t, y, dz=0: (s * (hw + .5) * (1 - t), y, ea - .38 + (ri - ea + .56) * t + dz); up = (s * (ri - ea), 0, hw)
            for j in range(m):
                t0, t1 = j / m, (j + 1.12) / m; k = 11
                for i in range(k): y0 = -.55 + (d + 1.0) * (i + (j % 2) * .5 - .25) / k; y1 = y0 + (d + 1.0) / k - .02; dz = r.uniform(0, .03); c = tuple(A(rgb("#2b6270")) * r.uniform(.8, 1.3)); carve(loft([[(A(q(t, y, dz + (1 - f) * .06)) + A((0, 0, o)))[:] for t, y, f in ((t0, max(y0, -.55), 0), (t0, min(y1, d + .45), 0), (min(t1, 1), min(y1, d + .45), 1), (min(t1, 1), max(y0, -.55), 1))] for o in (0, .06)]), c, "wood", .010, .5, .1)
            bar(q(-.02, -.60, .02), q(1.0, -.60, .02), .26, .10, TRIM, up=(0, -1, 0), st=5, grain=1); [board(ngon(.07, 7, *A(q(t, 0, -.10))[[0, 2]]), .10, CREAM, "wood", -.62, .008) for t in (.12, .30, .48, .66)]
            bar((s * (hw - .04), -.05, .2), (s * (hw - .04), -.05, ea), .22, .16, "#4a979a", up=(0, -1, 0), grain=1)
        for x in (-2.45, -1.35, 1.35, 2.45): window(x, 1.72, .68, 1.15, -.05, "#4a979a", GLOW, 1.05, top=TRIM, r=r)
        # canopy on posts with carved brackets, boards and a fringe
        for i in range(20): x = -hw - .5 + (w + 1.0) * (i + .5) / 20; bar((x, -.05, 2.98), (x, -2.1, 2.72), (w + 1.0) / 20 - .012, .06, tuple(mix(rgb("#2b6270"), rgb(DARK), r.random() * .6)), up=(0, -.12, 1), grain=1, r=r)
        bar((-hw - .55, -2.08, 2.66), (hw + .55, -2.08, 2.66), .20, .10, TRIM, up=(0, -1, 0), grain=2)
        for i in range(30): x = -hw - .5 + (w + 1.0) * (i + .5) / 30; board([(x - .095, 2.56), (x + .095, 2.56), (x + .095, 2.46), (x, 2.36), (x - .095, 2.46)], .04, CREAM if i % 2 else TRIM, "wood", -2.08, .006)
        board(rect(-1.22, 1.22, 2.86, 3.34), .07, DARK, "wood", -2.12, .02, .6); [bar((-1.26, -2.15, z), (1.26, -2.15, z), .07, .07, TRIM, up=(0, -1, 0)) for z in (2.86, 3.34)]; sign("POSTAJA", .37, 0, -2.17, 3.10, GLOW, .8, .80)
        for x in (-3.3, -1.35, 1.35, 3.3):
            cube((x - .08, -1.98, 0), (x + .08, -1.82, 2.6), "#4a979a", "wood", .02); cube((x - .13, -2.03, 0), (x + .13, -1.77, .45), WALL2, "wood", .02); cube((x - .12, -2.02, 1.86), (x + .12, -1.78, 1.96), TRIM, "wood", .012)
            for s in (-1, 1): bracket(x + s * .08, -1.90, 2.62, s, "#4a979a")
        # the tower
        t, T, y0 = .86, 7.6, -.42
        carve(loft([[(x, y + .60, z) for x, y, z in cham(q - .05, .98, .9, z, .05)] for z, q in ((0, t + .04), (T, t))]), DARK, "wood", 0, 0, .3); n = 24
        for i in range(n):
            z = .3 + (T - .3) * (i + .5) / n; g = (T - .3) / n - .012; c = tuple(mix(rgb(WALL), rgb(WALL2), r.uniform(0, .45))); bar((-t, y0, z), (t, y0, z), g, .08, c, up=(0, -1, 0), grain=1, r=r)
            if z > ea - .6: [bar((s * t, y0, z), (s * t, 1.4, z), g, .08, tuple(A(c) * .8), up=(s, 0, 0), r=r) for s in (-1, 1)]
        for s in (-1, 1): bar((s * t, y0 - .04, .3), (s * t, y0 - .04, T), .18, .12, "#4a979a", up=(0, -1, 0), grain=1)
        for z, q, c in ((ea + .4, .10, "#4a979a"), (T - 2.1, .10, "#4a979a"), (T, .22, TRIM)): carve(loft([[(x, y + .50, z + dz) for x, y, _ in cham(t + q, .95 + q, .95 + q, 0, .05)] for dz in (-.10, .10)]), c, "wood", .025, .6, .2)
        for s in (-1, 1): bracket(s * (t + .02), y0 + .1, T - .08, s, "#4a979a")
        m = 7
        for rz in range(0, 360, 90):
            k = len(PILE)
            for i in range(m): a, c = 1.32 * (1 - i / m) ** 1.12, 1.32 * (1 - (i + 1) / m) ** 1.12; z0, z1 = T + .10 + 2.1 * i / m, T + .10 + 2.1 * (i + 1) / m; carve(loft([[(x, y + o, z) for x, y, z in ((-a, -a - .03, z0), (a, -a - .03, z0), (c, -c, z1), (-c, -c, z1))] for o in (0, .07)]), tuple(A(rgb("#2b6270")) * r.uniform(.8, 1.25)), "wood", .010, .6, .1)
            move(PILE[k:], rot=(0, 0, rz)); move(PILE[k:], (0, .50, 0))
        turned([(.06, T + 2.1), (.10, T + 2.25), (.03, T + 2.4), (.02, T + 2.9)], 8, BRASS, "brass", (0, .5, 0)); disc(b, .60, 0, y0 - .08, T - 1.06)
        board(arch(.86, ea + .72, ea + 2.02, 7, .3), .10, TRIM, "wood", y0 - .06, .015); glow(arch(.62, ea + .82, ea + 1.90, 7, .3), .05, y0 - .10, GLOW, 1.0); bar((0, y0 - .15, ea + .82), (0, y0 - .15, ea + 1.86), .05, .04, WALL2, up=(0, -1, 0)); bar((-.3, y0 - .15, ea + 1.30), (.3, y0 - .15, ea + 1.30), .05, .04, WALL2, up=(0, -1, 0))
        for s in (-1, 1): bar((s * .62, y0 - .08, .1), (s * .62, y0 - .08, 2.30), .15, .16, TRIM, up=(0, -1, 0))
        bar((-.76, y0 - .09, 2.36), (.76, y0 - .09, 2.36), .18, .20, TRIM, up=(0, -1, 0))
        for i in range(4): bar((-.40 + .267 * i, y0 - .06, .12), (-.40 + .267 * i, y0 - .06, 1.25), .255, .06, RED, up=(0, -1, 0), grain=1)
        window(0, 1.75, .92, .80, y0 - .06, "#4a979a", GLOW, 1.0, (3, 2), False, r=r, curtain=None)
        cube((1.9, 2.0, ea + .4), (2.5, 2.6, ri + .75), "#5a4a5c", "stone", .03); cube((1.82, 1.92, ri + .70), (2.58, 2.68, ri + .85), "#6a5a6c", "stone", .03)
    return b.ob


def loco():
    """steam engine with its tender; the nose at x 0 looks to -x, rails at z 0"""
    r = random.Random(2); lay = lambda ps, z=0: move(ps, (0, 0, 0), (0, -90, 0))
    def drum(x0, x1, rad, z, c, m="iron", n=16, bev=.012, y=0): return carve(limb([(x0, y, z), (x1, y, z)], [rad, rad], n, up=(0, 0, 1)), c, m, bev, .6, .45, 26)
    def wheel(x, q, s, n):
        m = 18; y = s * .70; R = lambda k, a: [(x + math.cos(TAU * i / m) * q * k, y + a, q + math.sin(TAU * i / m) * q * k) for i in range(m)]
        carve(loft([R(1, -.07), R(1, .07), R(.80, .07), R(.80, -.07)], closed=True), RED, "matte", .012, .6, .2, 30); carve(loft([R(1.06, -s * .02), R(1.06, -s * .07), R(.96, -s * .07), R(.96, -s * .02)], closed=True), "#8fb4b0", "iron", 0, 0, .1)
        for i in range(n): a = TAU * (i + .3) / n; bar((x, y, q), (x + q * .84 * math.cos(a), y, q + q * .84 * math.sin(a)), q * .13, .07, "#8a3434", up=(0, s, 0), bev=.008)
        drum_ = carve(limb([(x, y - s * .02, q), (x, y + s * .13, q)], [q * .22, q * .16], 8, up=(0, 0, 1)), BRASS, "brass", .010, .6, 0)
    with Block() as b:
        cube((.55, -.46, .72), (7.0, .46, 1.02), DARK, "iron", .02); cube((.42, -.98, .74), (.62, .98, 1.16), RED, "matte", .03, .6)
        for s in (-1, 1):
            for x, q, n in ((2.95, .64, 11), (4.40, .64, 11), (5.85, .64, 11), (1.05, .36, 8), (1.88, .36, 8), (8.0, .42, 8), (9.05, .42, 8), (10.1, .42, 8)): wheel(x, q, s, n)
            bar((2.95, s * .88, .50), (5.85, s * .88, .50), .11, .06, "#a9c4bc", up=(0, s, 0), m="iron", bev=.012); bar((2.2, s * .92, .84), (4.40, s * .92, .50), .09, .05, "#a9c4bc", up=(0, s, 0), m="iron", bev=.010)
            for x in (2.95, 4.40, 5.85): carve(limb([(x, s * .84, .50), (x, s * .97, .50)], [.10, .08], 8, up=(0, 0, 1)), BRASS, "brass", .010, .6, 0)
            drum(1.30, 2.25, .27, .88, BODY, y=s * .74, n=12); drum(1.24, 1.32, .30, .88, BRASS, "brass", 12, .008, s * .74); drum(2.22, 2.30, .30, .88, BRASS, "brass", 12, .008, s * .74)
            for i in range(9): bar((1.1 + i * .56, s * .48, 1.36), (1.1 + i * .56, s * 1.0, 1.36), .54, .05, STEEL, m="iron", bev=.010)          # running board
            bar((.85, s * 1.0, 1.32), (6.1, s * 1.0, 1.32), .10, .04, RED, up=(0, s, 0), m="matte", bev=.010); wire([(.95, s * .56, 2.12), (2.6, s * .62, 2.14), (5.3, s * .62, 2.14)], .022, BRASS, "brass", 6)
            for x in (1.2, 2.6, 4.0, 5.2): wire([(x, s * .52, 2.05), (x, s * .62, 2.13)], .02, BRASS, "brass", 5)
            wire([(3.4, s * .55, 2.2), (3.4, s * .66, 1.9), (3.0, s * .70, 1.55), (2.3, s * .74, 1.40)], .045, "#b8704a", "brass", 7)
            for z, q in ((.22, .0), (.52, .06)): bar((6.25, s * 1.0, z), (6.65, s * 1.0, z), .20, .04, STEEL, m="iron", bev=.008)
            turned([(.13, 0), (.13, .05), (.05, .07), (.05, .22)], 10, "#8fb4b0", "iron").at((.22, s * .62, .95), (0, 90, 0))                      # buffers
            turned([(.08, 0), (.10, .22)], 6, "#ffd98a", "glow:1.6", (.52, s * .80, 1.22), 0); turned([(.13, .22), (.03, .34)], 6, DARK, "iron", (.52, s * .80, 1.22), .006)
        # boiler and smoke box
        drum(1.55, 5.45, .62, 1.80, BODY, n=18); drum(.62, 1.62, .66, 1.80, STEEL, n=18)
        for x in (1.60, 2.75, 3.90, 5.05): drum(x, x + .09, .645, 1.80, BRASS, "brass", 18, .008)
        for x in (.74, 1.48):
            for i in range(18): a = TAU * i / 18; turned([(.022, 0), (.014, .018)], 5, "#7fb0ac", "iron", bev=0).at((x, .655 * math.cos(a), 1.80 + .655 * math.sin(a)), (math.degrees(-a) * -1 - 90, 0, 0))
        k = len(PILE); turned([(.60, 0), (.60, .05), (.52, .08)], 18, STEEL, "iron"); turned([(.50, .06), (.50, .10), (.38, .17), (.10, .22), (.02, .22)], 16, BODY, "iron", bev=.014); turned([(.54, .05), (.54, .09), (.49, .09)], 18, BRASS, "brass", bev=.006)
        for i in range(14): a = TAU * i / 14; turned([(.022, .08), (.014, .10)], 5, BRASS, "brass", (.555 * math.cos(a), .555 * math.sin(a), 0), 0)
        turned([(.05, .2), (.07, .26), (.03, .32)], 8, BRASS, "brass"); [wire([(0, 0, .30), (.17 * math.cos(a), .17 * math.sin(a), .31)], .016, BRASS, "brass", 5) for a in (.5, 2.6, 4.7)]
        move(PILE[k:], rot=(0, -90, 0)); move(PILE[k:], (.62, 0, 1.80))
        # chimney, domes, bell, whistle, lamp
        turned([(.30, 2.38), (.22, 2.50), (.19, 3.02), (.40, 3.42), (.40, 3.50), (.27, 3.62)], 14, STEEL, "iron", (1.15, 0, 0), .016); turned([(.415, 3.36), (.415, 3.44)], 14, BRASS, "brass", (1.15, 0, 0), .008); turned([(.32, 2.40), (.32, 2.47)], 14, BRASS, "brass", (1.15, 0, 0), .008)
        turned([(.34, 2.34), (.34, 2.62), (.26, 2.80), (.10, 2.90), (.05, 2.98)], 14, BRASS, "brass", (3.35, 0, 0), .014); turned([(.28, 2.34), (.27, 2.58), (.16, 2.70), (.02, 2.73)], 12, BODY, "iron", (4.65, 0, 0), .014)
        for s in (-1, 1): bar((2.3, s * .17, 2.38), (2.3, s * .13, 2.86), .05, .05, DARK, up=(1, 0, 0), m="iron", bev=.006)
        turned([(.16, 2.52), (.12, 2.62), (.09, 2.78), (.02, 2.84)], 10, BRASS, "brass", (2.3, 0, 0), .008); turned([(.03, 2.4), (.03, 2.72), (.06, 2.76), (.06, 2.9), (.02, 2.95)], 8, BRASS, "brass", (5.2, .2, 0), .006)
        cube((.55, -.24, 2.40), (.98, .24, 2.50), DARK, "iron", .012); cube((.56, -.22, 2.50), (.98, .22, 2.92), BRASS, "brass", .03, .7); carve(slab([(-.26, 2.92), (.26, 2.92), (.12, 3.06), (-.12, 3.06)], .50), DARK, "iron", .012, .6, .1).at((.77, 0, 0), (0, 0, 90)); turned([(.20, 0), (.23, .10)], 12, BRASS, "brass", bev=.008).at((.58, 0, 2.71), (0, -90, 0)); turned([(.185, 0), (.185, .115), (.02, .13)], 12, "#fff0c0", "glow:2.6", bev=0).at((.58, 0, 2.71), (0, -90, 0))
        # cow catcher
        for i in range(9): y = (i - 4) * .20; bar((.44, y, .74), (-.42 + .34 * abs(i - 4) / 4, y * 1.04, .12), .075, .06, RED, up=(-1, 0, 1), m="matte", bev=.010)
        bar((-.40, 0, .13), (-.06, .86, .13), .10, .08, RED, m="matte"); bar((-.40, 0, .13), (-.06, -.86, .13), .10, .08, RED, m="matte")
        # cab
        for s in (-1, 1):
            cube((5.45, s * .92 - .04, 1.08), (7.05, s * .92 + .04, 1.95), BODY, "iron", .012); cube((5.45, s * .92 - .04, 2.75), (7.05, s * .92 + .04, 3.05), BODY, "iron", .012)
            for x0, x1 in ((5.45, 5.60), (6.20, 6.32), (6.92, 7.05)): cube((x0, s * .92 - .04, 1.95), (x1, s * .92 + .04, 2.75), BODY, "iron", .010)
            cube((5.60, s * .86 - .02, 1.95), (6.92, s * .86 + .02, 2.75), "#e8a848", "glow:0.8", 0, 0, .3)
            for z in (1.22, 1.88): bar((5.50, s * .975, z), (7.0, s * .975, z), .04, .02, BRASS, up=(0, s, 0), m="brass", bev=.004)
            board(ngon(.20, 10, 6.25, 1.55), .03, BRASS, "brass", s * .975, .008)
        cube((5.42, -.92, 1.08), (5.52, .92, 3.05), BODY, "iron", .012); [glow(rect(-.62, -.24, 2.42, 2.86), .02, 0, "#e8a848", .9).at((5.41, 0, 0), (0, 0, 90)), glow(rect(.24, .62, 2.42, 2.86), .02, 0, "#e8a848", .9).at((5.41, 0, 0), (0, 0, 90))]
        P = [(1.08 * math.cos(a), 3.02 + .36 * math.sin(a)) for a in np.linspace(0, math.pi, 9)]; carve(slab(P + [(-1.08, 2.94), (1.08, 2.94)], 2.0), RED, "matte", .020, .6, .15).at((6.2, 0, 0), (0, 0, 90))
        # tender with coal
        cube((7.35, -.92, .80), (10.7, .92, 1.10), DARK, "iron", .02); cube((7.35, -.92, 1.10), (10.7, .92, 2.25), STEEL, "iron", .025); [bar((7.32, s * .93, 2.25), (10.73, s * .93, 2.25), .12, .10, BRASS, up=(0, s, 0), m="brass") for s in (-1, 1)]
        for s in (-1, 1): board([(7.6, 1.28), (10.45, 1.28), (10.45, 2.06), (7.6, 2.06)], .02, BODY, "iron", s * .93, .010, .6, .1)
        for i in range(26): boulder(r.uniform(.16, .30), i, "#1f3440", "iron").at((r.uniform(7.7, 10.4), r.uniform(-.65, .65), 2.24 + r.uniform(0, .25)))
        # box car behind it
        cube((11.2, -.95, .85), (16.2, .95, 1.05), DARK, "iron", .02); [bar((11.2 + (i + .5) * .36, s * .95, 1.05), (11.2 + (i + .5) * .36, s * .95, 3.05), .345, .07, tuple(A(rgb("#5a4a58")) * r.uniform(.85, 1.2)), up=(0, s, 0), grain=1) for i in range(14) for s in (-1, 1)]; cube((11.2, -.90, 1.05), (16.2, .90, 3.05), "#3c3a4c", "wood", 0)
        carve(slab(P + [(-1.08, 2.94), (1.08, 2.94)], 5.3), "#2b5562", "matte", .020, .6, .15).at((13.7, 0, .06), (0, 0, 90))
    return b.ob


def lamp(H=3.1, arms=1):
    """iron platform lamp with fluted foot and scrolls"""
    with Block() as b:
        turned([(.24, 0), (.22, .10), (.15, .16), (.13, .46), (.09, .56), (.065, .66), (.050, H - .55)], 8, STEEL, "iron", bev=.012); turned([(.10, .62), (.10, .70)], 8, BRASS, "brass", bev=.008); turned([(.08, 1.7), (.10, 1.76), (.08, 1.82)], 8, BRASS, "brass", bev=0)
        for s in (-1, 1): wire([(0, 0, H - 1.05), (s * .10, 0, H - .92), (s * .26, 0, H - .80), (s * .30, 0, H - .66), (s * .20, 0, H - .60), (s * .15, 0, H - .70)], .018, STEEL, n=5); wire([(s * .30, 0, H - .66), (s * .34, 0, H - .60)], .014, BRASS, "brass")
        turned([(.08, H - .58), (.17, H - .50), (.19, H - .44)], 6, STEEL, "iron", bev=.008); turned([(.15, H - .44), (.235, H - .02)], 6, "#ffd070", "glow:1.35", bev=0, grad=.2); turned([(.34, H - .02), (.29, H + .07), (.10, H + .26), (.07, H + .34), (.02, H + .46)], 6, STEEL, "iron", bev=.010)
        for i in range(6): a = TAU * (i + .5) / 6; wire([(.16 * math.cos(a), .16 * math.sin(a), H - .45), (.245 * math.cos(a), .245 * math.sin(a), H - .01)], .014, STEEL)
    return b.ob


def bench():
    with Block() as b:
        for s in (-1, 0, 1):
            x = s * .82; wire([(x, -.30, 0), (x, -.26, .30), (x, -.28, .44)], .026, STEEL, n=6); wire([(x, .24, 0), (x, .18, .44), (x, .30, .95)], .028, STEEL, n=6); wire([(x, -.28, .44), (x, .18, .43)], .024, STEEL, n=6); wire([(x, .18, .44), (x, .04, .62), (x, -.16, .68), (x, -.30, .64), (x, -.30, .56), (x, -.24, .56)], .020, STEEL, n=5)
        for i in range(4): bar((-1.0, -.28 + i * .135, .47), (1.0, -.28 + i * .135, .47), .115, .045, OAK, grain=2, nails=(.09, .5, .91))
        for i in range(3): bar((-1.0, .195 + i * .037, .58 + i * .15), (1.0, .195 + i * .037, .58 + i * .15), .125, .04, OAK, up=(0, -1, .25), grain=2)
    return b.ob


def trunk(w, d, hh, col, strap="#6a4238", soft=False):
    """travelling trunk with straps, corners and a handle"""
    n = len(PILE); cube((-w / 2, -d / 2, .02), (w / 2, d / 2, hh * .70), col, "wood", .025, .5); cube((-w / 2 - .01, -d / 2 - .01, hh * .70 + .012), (w / 2 + .01, d / 2 + .01, hh), col, "wood", .03, .5)
    for x in (-w * .30, w * .30): cube((x - .035, -d / 2 - .022, .0), (x + .035, d / 2 + .02, hh + .012), strap, "matte", .006, .5); cube((x - .05, -d / 2 - .04, hh * .62), (x + .05, -d / 2 - .02, hh * .78), BRASS, "brass", .008, .6)
    for s in (-1, 1):
        for z in (.05, hh - .05): cube((s * w / 2 - .05, -d / 2 - .025, z - .05), (s * w / 2 + .02 * s + .05 * (s < 0) * 0 + (.05 if s < 0 else 0), -d / 2 + .05, z + .05), BRASS, "brass", .008, .6)
    wire([(-.10, -d / 2 - .03, hh * .50), (-.08, -d / 2 - .07, hh * .42), (.08, -d / 2 - .07, hh * .42), (.10, -d / 2 - .03, hh * .50)], .016, strap, "matte", 6); return PILE[n:]


def hatbox(w, hh, c1, c2, lid):
    r_ = w / 2; n = 14; k = len(PILE); turned([(r_ * .96, 0), (r_, .03), (r_, hh)], n, lambda p, q: rgb(c1) if int(math.floor(math.atan2(p[1], p[0]) / TAU * n + 40)) % 2 else rgb(c2), "matte", bev=.010); turned([(r_ * 1.06, hh - .10), (r_ * 1.08, hh + .06), (r_ * .92, hh + .10)], n, lid, "matte", bev=.012); return PILE[k:]


def luggage():
    with Block() as a:
        trunk(1.15, .62, .58, "#8a4a42"); move(trunk(.85, .50, .42, "#3a8a86"), (.06, 0, .58), (0, 0, 8)); move(hatbox(.50, .28, "#c9a05a", "#e0c890", RED), (.0, 0, 1.0))
    with Block() as c:
        move(trunk(.95, .50, .52, "#c08a4a", "#5a3a3a"), rot=(0, 0, 4)); move(hatbox(.62, .34, RED, "#c87a5a", "#d9a86a"), (-.06, 0, .53), (0, 0, 12)); move(hatbox(.44, .24, TEAL, CREAM, "#2a7a72"), (-.04, .02, .97))
    with Block() as e:                                       # low cart with trunks on it
        for i in range(5): bar((-1.0, -.36 + i * .18, .42), (1.0, -.36 + i * .18, .42), .165, .05, OAK, grain=2, nails=(.05, .95))
        for s in (-1, 1): bar((-1.0, s * .42, .36), (1.0, s * .42, .36), .10, .07, STEEL, up=(0, s, 0), m="iron"); [bar((x, s * .36, .44), (x, s * .36, 1.02 if x < 0 else .60), .05, .05, STEEL, up=(0, -1, 0), m="iron", bev=.008) for x in (-.96, .96)]
        for z in (.68, 1.0): bar((-.96, -.38, z), (-.96, .38, z), .06, .04, OAK)
        wire([(1.0, 0, .36), (1.35, 0, .30), (1.6, 0, .62)], .025, STEEL, n=6); wire([(1.6, -.16, .62), (1.6, .16, .62)], .025, RED, "matte", 6)
        for x in (-.62, .62):
            for s in (-1, 1):
                m = 14; R = lambda q, y: [(x + math.cos(TAU * i / m) * q, s * .47 + y, .22 + math.sin(TAU * i / m) * q) for i in range(m)]; carve(loft([R(.22, -.03), R(.22, .03), R(.165, .03), R(.165, -.03)], closed=True), RED, "matte", .008, .6, .1, 30); [bar((x - .18 * math.cos(q), s * .47, .22 - .18 * math.sin(q)), (x + .18 * math.cos(q), s * .47, .22 + .18 * math.sin(q)), .035, .03, "#8a3434", up=(0, s, 0), bev=0) for q in (0, 1.05, 2.1)]; carve(limb([(x, s * .42, .22), (x, s * .53, .22)], [.05, .045], 8, up=(0, 0, 1)), BRASS, "brass", .006)
        move(trunk(1.05, .62, .55, "#3a7a80"), (-.38, 0, .45), (0, 0, 3)); move(trunk(.70, .54, .40, "#a8604a"), (.56, 0, .45), (0, 0, -6)); move(trunk(.72, .46, .34, "#c9a05a", "#5a3a3a"), (-.36, 0, 1.0), (0, 0, -7))
    return a.ob, c.ob, e.ob


def clock_post():
    with Block() as b:
        turned([(.30, 0), (.27, .16), (.18, .26), (.15, .55), (.09, .66), (.075, 2.75)], 8, STEEL, "iron"); turned([(.13, 1.66), (.13, 1.78)], 8, BRASS, "brass", bev=.008); disc(b, .44, 0, -.08, 3.20, e=.65); board([(-.24, 3.70), (.24, 3.70), (.10, 3.82), (0, 4.02), (-.10, 3.82)], .12, BRASS, "brass", 0, .012)
        board(rect(-1.10, 1.10, 2.12, 2.56), .10, DARK, "wood", -.10, .02, .6); [bar((-1.14, -.12, z), (1.14, -.12, z), .07, .14, BRASS, up=(0, -1, 0), m="brass") for z in (2.10, 2.58)]; sign("POSTAJA", .32, 0, -.18, 2.34, GLOW, .55, .82)
        for s in (-1, 1): bracket(s * .08, 0, 2.08, s, STEEL, .06)
    return b.ob


def signal(red=True, H=5.6):
    """semaphore with a ladder"""
    with Block() as b:
        carve(loft([cham(q, q, q, z, .02) for z, q in ((-1.2, .15), (H, .09))]), "#3c6a74", "wood", .012, .5, .2); turned([(.14, H), (.10, H + .12), (.03, H + .38)], 6, BRASS, "brass")
        for z, a, c in ((H - .45, 0 if red else -42, RED), (H - 1.75, -42, "#d9b05a")):
            k = len(PILE); board([(-.10, -.13), (1.35, -.17), (1.35, .17), (-.10, .13)], .05, c, "matte", 0, .012, .6, 0); board([(1.0, -.158), (1.14, -.162), (1.14, .162), (1.0, .158)], .06, CREAM, "matte", 0, 0, 0, 0); move(PILE[k:], rot=(0, -a, 0)); move(PILE[k:], (0, -.16, z))
            board(ngon(.15, 10, -.22, z), .10, DARK, "iron", -.14, .012); glow(ngon(.10, 10, -.22, z), .03, -.21, "#ff5a40" if a == 0 else "#6fe0b0", 1.9)
        for s in (-1, 1): bar((.22 + s * .14, .1, -.8), (.22 + s * .14, .1, H - .3), .035, .03, STEEL, up=(0, -1, 0), m="iron", bev=0)
        for i in range(18): bar((.08, .1, -.6 + i * .32), (.36, .1, -.6 + i * .32), .025, .025, STEEL, up=(0, -1, 0), m="iron", bev=0)
    return b.ob


def pole(H=7.2):
    with Block() as b:
        carve(limb([(0, 0, -1.5), (0, 0, H)], [.13, .085], 7), "#1d4a55", "wood", 0, 0, .2)
        for z, w in ((H - .35, .95), (H - 1.0, .78)):
            bar((-w, -.10, z), (w, -.10, z), .13, .10, "#245560", up=(0, -1, 0)); [turned([(.03, z + .06), (.06, z + .13), (.075, z + .20), (.03, z + .28)], 6, "#8fd0c0", "wet", (x, -.10, 0), 0) for x in (-w + .12, -w * .42, w * .42, w - .12)]
    return b.ob


def town_house(seed, on):
    """small house of the town, seen from far away"""
    r = random.Random(seed); w, d, hh = r.uniform(3.2, 4.6), 4.0, r.uniform(2.8, 5.2); c = ("#2a6470", "#34707a", "#3a6272", "#2c5a6c")[seed % 4]
    with Block() as b:
        cube((-w / 2, 0, -1.5), (w / 2, d, hh), c, "matte", 0, 0, .4); t = hh + w * r.uniform(.40, .55)
        if seed % 2: carve(slab([(-w / 2 - .3, hh - .12), (w / 2 + .3, hh - .12), (0, t)], d + .5, d / 2), "#1f4a58", "matte", .04, .5, .1)
        else: carve(loft([[(-w / 2 - .3, -.3, hh - .1), (w / 2 + .3, -.3, hh - .1), (w / 2 + .3, d + .3, hh - .1), (-w / 2 - .3, d + .3, hh - .1)], [(-w / 2 + .2, d / 2 - .05, t), (w / 2 - .2, d / 2 - .05, t), (w / 2 - .2, d / 2 + .05, t), (-w / 2 + .2, d / 2 + .05, t)]]), "#1f4a58", "matte", .04, .5, .1)
        cube((w * .2, d * .5, hh), (w * .2 + .5, d * .5 + .5, t + .5), "#2a4a58", "matte", .03)
        for j in range(int(hh / 1.7)):
            for x in (-w * .28, w * .02, w * .30):
                z = .9 + j * 1.7; k = on and r.random() < .62; (glow(rect(x - .28, x + .28, z - .4, z + .45), .05, -.03, ("#ffc45a", "#ffb04a", "#ffd890")[r.randrange(3)], 1.0 if on is True else on) if k else board(rect(x - .28, x + .28, z - .4, z + .45), .05, "#1a4452", "matte", -.03, 0, 0, 0))
    return b.ob


def church():
    with Block() as b:
        cube((-1.6, 0, -2), (1.6, 3.2, 8.5), "#34707a", "matte", .05, .4, .4); cube((1.4, .5, -2), (8.5, 4.5, 4.2), "#2c5f6c", "matte", .05, .4, .4); carve(slab([(-2.3, 4.1), (2.3, 4.1), (0, 7.0)], 7.4), "#1f4a58", "matte", .05, .5).at((5.0, 2.5, 0), (0, 0, 90))
        turned([(2.1, 8.4), (1.9, 8.9), (1.5, 9.6), (1.75, 10.5), (1.2, 11.6), (.35, 12.4), (.45, 13.0), (.03, 15.0)], 8, "#256070", "matte", (0, 1.6, 0), .05); glow(arch(.7, 6.0, 7.6, 7), .06, -.04, "#ffc45a", .9); glow(ngon(.75, 12, 0, 4.6), .06, -.04, "#ffdf9a", .8)
    return b.ob


def world():
    kit.SHADE = A(rgb("#1c3f6a")); HAZE.clear(); HAZE.update(col="#2f8088", y=(14, 92), most=.82, z=(-1, 14), rest=.45, power=.55); r = random.Random(5)
    sky("#1c5a78", "#3a9a98", "#2a7a80", .95, "#2a7a88")     # only seen as light: the painted sky covers it
    sun(1.6, 34, -36, "#ffeccc", 4)                          # key light that matches the figures
    s = bpy.data.objects.new("moon", bpy.data.lights.new("moon", "SUN")); s.data.energy, s.data.color, s.data.angle = 1.7, rgb("#d8f0c8"), .05; s.visible_glossy = False; s.rotation_euler = Vector((.12, 1, .42)).to_track_quat("Z", "Y").to_euler(); bpy.context.collection.objects.link(s)
    area((-8, -14, 9), (0, 2, 1), 1150, "#74d4da", 9); next(o for o in bpy.context.scene.objects if o.type == "LIGHT" and o.data.type == "AREA").visible_glossy = False
    mx, mz, mr = .98, 3.52, 1.50
    def sky_(n, x, z):
        u, v = n.f("SUBTRACT", x, mx), n.f("SUBTRACT", z, mz); d = n.f("SQRT", n.f("ADD", n.f("MULTIPLY", u, u), n.f("MULTIPLY", v, v))); a = n.f("ARCTAN2", v, u)
        c = n.ramp(n.f("DIVIDE", n.f("SUBTRACT", z, 1.7), 3.8), ((0, "#4a9a88"), (.25, "#2a7c7e"), (.58, "#175468"), (1, "#0d2a48"))); c = n.mix(c, "#4fa08c", n.step(d, 3.2, 1.4, 0, .72))
        ray = n.f("FRACT", n.f("ADD", n.f("DIVIDE", a, TAU / 20), n.f("MULTIPLY", n.f("SINE", n.f("MULTIPLY", a, 4.0)), .25))); k = n.f("MULTIPLY", n.step(ray, .46, .48), n.step(ray, .995, .975)); c = n.mul(c, n.grey(n.f("ADD", .94, n.f("MULTIPLY", k, n.step(d, 4.6, 1.5, .02, .15)))))
        st = n.new("TexVoronoi", {"Vector": n.vec(x, z), "Scale": 4.6}, out="Distance"); st2 = n.new("TexVoronoi", {"Vector": n.vec(n.f("ADD", x, 7.3), z), "Scale": 2.1}, out="Distance"); up = n.f("MULTIPLY", n.step(z, 2.8, 4.2), n.step(d, 1.9, 2.8))
        c = n.mix(c, "#fff0c0", n.f("MULTIPLY", n.f("MAXIMUM", n.step(st, .055, .030), n.step(st2, .048, .030)), up)); c = n.mix(c, "#8cc49a", n.step(d, mr * 1.22, mr * 1.21, 0, .55)); return n.mul(c, n.grey(.62))
    canvas(125, sky_)
    P = lambda q, dx=0, dz=0, k=22, a0=.5: [(mx + dx + a, mz + dz + b) for a, b in ngon(q, k, a0=a0)]
    flat(P(mr), "#f0cf78", .68, 118); flat(P(mr * .90, -.04, .04), "#f7dc92", .72, 117)
    for a, b, q in ((-.46, .36, .20), (.46, .52, .12), (.50, -.20, .22), (-.30, -.46, .13), (-.74, -.08, .09), (.10, .74, .08), (.05, .06, .10), (-.05, -.78, .10), (.78, .18, .07)): flat(P(q * mr, a * mr, b * mr, 9, .2), "#e6c06c", .68, 116); flat(P(q * mr * .78, a * mr + .025, b * mr - .025, 9, .2), "#efcf82", .70, 115)
    for a in ((-2.6, 4.72, 2.3, .34, 1, "#1b5a68", "#3a8a8a"), (-.35, 5.06, 1.5, .22, 2, "#164a5c", "#2d7478"), (2.95, 4.95, 2.0, .28, 3, "#184e60", "#33807f"), (5.0, 4.10, 1.9, .28, 4, "#1d5f6a", "#3d9090"), (7.3, 4.85, 2.4, .34, 5, "#123f52", "#286872"), (-3.0, 3.50, 1.6, .20, 6, "#2a7478", "#55a598"), (2.95, 2.92, 1.5, .16, 7, "#328280", "#6ab49c"), (-.75, 2.96, 1.3, .13, 8, "#3a8a82", "#7abf9e"), (7.2, 3.3, 1.6, .20, 9, "#22686e", "#44948c")): cloud_(*a, 113 - a[4] * .4, .6, 1 if a[0] < mx else -1)
    # hills in moonlight: the three-headed mountain, tablelands, wooded ridges
    ridge([(-5.0, 2.3), (-3.6, 2.75), (-2.9, 2.62), (-2.0, 3.05), (-1.55, 2.92), (-.85, 3.42), (-.45, 3.08), (.05, 3.24), (.9, 2.62), (1.8, 2.40), (2.8, 2.72), (3.6, 2.58), (4.5, 3.05), (5.1, 2.86), (6.0, 3.12), (7.0, 2.66), (8.2, 2.9), (10, 2.5)], 1.7, 107, "#317c7f", (1.08, .90, 1.0, .84), .60, light="#56a598", seed=3)
    ridge([(-5 + i * .75, 2.30 + .16 * math.sin(i * 1.9) + .06 * math.sin(i * 5.1)) for i in range(21)], 1.6, 104, "#22626c", (1.05, .92, 1.0, .88), .60, light="#317a7c", seed=4)
    q = random.Random(9); W_ = []; x = -5
    while x < 10: w = q.uniform(.05, .09); t = 2.13 + .07 * math.sin(x * 1.7) + q.uniform(-.01, .01); W_ += [(x, t), (x + w * .5, t + w * q.uniform(1.0, 1.8))]; x += w
    flat(W_ + [(10, 1.4), (-5, 1.4)], "#1b5460", .60, 100)
    # platform: tiles in a pattern of octagons and small squares, damp in places
    a_ = math.atan(SL); ca, sa = math.cos(a_), math.sin(a_); S = .92
    def tiles(n, x, y):
        u = n.f("ADD", n.f("MULTIPLY", x, ca / S), n.f("MULTIPLY", y, -sa / S)); v = n.f("ADD", n.f("MULTIPLY", x, sa / S), n.f("MULTIPLY", y, ca / S)); fu, fv = n.f("ABSOLUTE", n.f("SUBTRACT", n.f("FRACT", u), .5)), n.f("ABSOLUTE", n.f("SUBTRACT", n.f("FRACT", v), .5))
        m = n.f("SUBTRACT", .5, n.f("MAXIMUM", fu, fv)); k = n.f("MULTIPLY", n.f("SUBTRACT", .80, n.f("ADD", fu, fv)), .7071); gap = n.f("MINIMUM", m, n.f("ABSOLUTE", k)); far = n.f("ADD", 1.0, n.f("MULTIPLY", n.f("MAXIMUM", y, 0.0), .06)); w = n.f("MULTIPLY", far, .010); dot = n.f("LESS_THAN", k, 0.0)
        gr = n.step(gap, n.f("ADD", w, n.f("MULTIPLY", far, .004)), w); rn = n.new("TexWhiteNoise", [n.vec(n.f("FLOOR", u), n.f("FLOOR", v))]); p = n.vec(x, y)
        c = n.mix("#2b7f80", "#246f74", n.step(rn, .1, .9)); c = n.mix(c, "#33918c", n.step(rn, .90, .91, 0, .7)); c = n.mix(c, "#174f60", dot); big = n.noise(p, .35, 3); c = n.mul(c, n.grey(n.step(big, .3, .7, .84, 1.12))); wear = n.noise(p, 5, 4, .6); c = n.mul(c, n.grey(n.step(wear, .3, .75, .94, 1.05)))
        c = n.mix(c, "#0f3c4c", gr); wet = n.f("MULTIPLY", n.step(n.noise(n.vec(x, n.f("MULTIPLY", y, 1.6)), .42, 2), .53, .60), n.step(y, 1.0, 3.5)); c = n.mul(c, n.grey(n.f("SUBTRACT", 1.0, n.f("MULTIPLY", wet, .28)))); c = n.mul(c, n.ramp(n.step(y, -12, 1), ((0, "#4c62a0"), (.55, "#90a4cc"), (1, "#ffffff"))))
        return dict(col=c, rough=n.f("SUBTRACT", .72, n.f("MULTIPLY", wet, .24)), spec=.25, bump=(n.f("MULTIPLY", n.step(gap, 0.0, n.f("MULTIPLY", w, 2.2)), n.f("SUBTRACT", 1.0, n.f("MULTIPLY", wet, .6))), .35, .02))
    y0, y1 = -16, 74; o = make([(-60, y0, 0), (line(EDGE - .55, y0), y0, 0), (line(EDGE - .55, y1), y1, 0), (-60, y1, 0)], [(0, 1, 2, 3)], smooth_shade=False); n = Nodes("tiles"); X_, Y_, _ = n.split(n.pos()); m = n.shade(**tiles(n, X_, Y_)); o.data.materials.clear(); o.data.materials.append(m)
    along = lambda off, y, z: (line(off, y), y, z)
    def strip(o0, o1, z0, z1, col, m="stone", y0=-14, y1=74, bev=.02): return carve(loft([[along(o0, y, z0), along(o1, y, z0), along(o1, y, z1), along(o0, y, z1)] for y in (y0, y1)]), col, m, bev, .5, 0)
    with Block(True) as b:
        y = -9.0
        while y < 60:                                         # coping stones and the yellow line
            carve(loft([[along(EDGE - .55, a, z), along(EDGE + .04, a, z), along(EDGE + .04, a + 1.48, z), along(EDGE - .55, a + 1.48, z)] for z in (-.22, .035) for a in (y,)]), tuple(A(rgb("#5a9a98")) * r.uniform(.88, 1.1)), "stone", .018, .5, 0); y += 1.5
        strip(EDGE - .72, EDGE - .60, -.02, .006, "#d9b45c", "matte", bev=0); strip(EDGE - .10, EDGE - .02, -1.2, -.2, "#2a5866", bev=0)
        for off in (T1, T2):
            for s in (-1, 1): strip(off + s * .75 - .04, off + s * .75 + .04, -.72, -.56, "#9ac4b8", "iron", bev=0); strip(off + s * .75 - .08, off + s * .75 + .08, -.80, -.71, "#3a6a72", "iron", bev=0)
        for s in (-1, 1):                                    # the switch between both tracks
            t = np.linspace(0, 1, 13); carve(limb([along(T1 + s * .75 + (T2 - T1) * float(smooth(0, 1, k)), 17 + 15 * k, -.62) for k in t], [.055] * 13, 4, up=(0, 0, 1), roll=.78), "#9ac4b8", "iron", 0, 0, 0)
    with Block() as b: bar((-1.25, 0, -.80), (1.25, 0, -.80), .26, .16, "#3f5560", grain=2, bev=.02, tone=.2)
    for off in (T1, T2):
        for i in range(84): y = -4 + i * .72 * (1 + i * .006); inst(b.ob, along(off, y, r.uniform(-.015, .015)), AN + r.uniform(-1.5, 1.5), (1, 1.0, 1))
    def gravel(n, x, y, *_):
        p = n.vec(x, y); u = n.f("SUBTRACT", x, n.f("MULTIPLY", n.f("ADD", y, D), VX / D)); q = n.new("TexVoronoi", {"Vector": p, "Scale": 5.0}, out="Color"); t = n.split(q)[0]; g = n.mix("#2c5a66", "#47808a", t); f = n.noise(p, .20, 3); field = n.mix("#1c5558", "#266a66", n.step(f, .47, .51)); field = n.mix(field, "#174a54", n.step(f, .60, .62))
        bed = n.f("MULTIPLY", n.step(n.f("ADD", u, n.f("MULTIPLY", n.f("SUBTRACT", n.noise(p, .8, 2), .5), 1.6)), T2 + 2.6, T2 + 2.3), n.step(u, EDGE - 1, EDGE - .9)); return dict(col=n.mix(field, g, bed), rough=.95, spec=.15, bump=(t, .5, .06))
    ground(h, gravel, y0=1, y1=130, x0=-70, x1=90, nx=200, ny=180)
    # station, train, signals
    inst(station(), (X(-2.52, 19.5), 19.5, 0), 20, 1.0); light((X(-2.52, 19.5) + .6, 16.6, 2.2), 130, "#ffc070", .5)
    y = 5.2; inst(loco(), along(T1, y, -.56), 90 + AN, 1.0); light(along(T1 - .1, y - .9, 2.1), 130, "#ffd68a", .2); lx, lz = (T1 + VX * (y + D) / D) * D / (y + D), CZ + (2.15 - CZ) * D / (y + D); halo(lx, lz, 1.0, "#ffd27a", .42)
    ST = [steam(i, "#8fc4bc", "#6aa6a4") for i in range(4)]
    for i, (px, z, y, s, rz) in enumerate(((5.12, 3.36, 7.0, .42, 0), (5.36, 3.72, 7.4, .68, 30), (5.82, 4.08, 8.0, 1.0, -20), (6.55, 4.38, 9.0, 1.40, 10), (7.55, 4.62, 10.5, 1.85, 200), (8.6, 4.55, 12, 2.1, 90))): inst(ST[i % 4], (X(px, y), y, Z(z, y)), rz, (s, s * .8, s * .8))
    for px, y, s in ((4.62, 4.9, .34), (4.42, 5.4, .24), (6.35, 4.6, .40)): inst(ST[1], (X(px, y), y, -.35), 40, (s, s, s * .7))
    SR, SG = signal(True), signal(False)
    for off, y, o in ((EDGE + 3.55, 15, SR), (T2 + 2.0, 24, SG), (T2 + 2.1, 40, SR), (EDGE + 3.6, 33, SG)): inst(o, along(off, y, -.8), 6, 1.05)
    with Block() as b:                                       # lever of the switch
        cube((-.18, -.12, -.85), (.18, .12, -.45), STEEL, "iron", .02); bar((0, 0, -.5), (.35, 0, .55), .05, .05, STEEL, up=(0, -1, 0), m="iron"); board(ngon(.17, 10, .12, .25), .04, RED, "matte", -.08, .012)
    inst(b.ob, along(T1 + 1.75, 16.5, 0), 10, 1.1)
    # the far platform with its long roof
    with Block(True):
        o0, o1 = T2 + 2.2, T2 + 7.0; carve(loft([[along(o0, a, z), along(o1, a, z), along(o1, b_, z), along(o0, b_, z)] for z, a, b_ in ((-1.2, 7, 34), (-.02, 7, 34))]), "#2c6a70", "stone", .03, .4, .2)
        for i in range(27): a, b_ = 6.6 + i, 7.56 + i; [bar(along(o0 - .5 if s < 0 else (o0 + o1) / 2, (a + b_) / 2, 3.35 if s < 0 else 4.1), along((o0 + o1) / 2 if s < 0 else o1 + .5, (a + b_) / 2, 4.1 if s < 0 else 3.35), .95, .08, "#255a68", up=(-s * .0 + (-.3 if s < 0 else .3), 0, 1), tone=.18) for s in (-1, 1)]
        bar(along(o0 - .55, 6.5, 3.28), along(o0 - .55, 34, 3.28), .24, .08, TRIM, up=(-1, 0, 0)); bar(along(o0 - .5, 6.55, 3.3), along((o0 + o1) / 2, 6.55, 4.08), .24, .10, TRIM, up=(0, -1, 0)); bar(along((o0 + o1) / 2, 6.55, 4.08), along(o1 + .5, 6.55, 3.3), .24, .10, TRIM, up=(0, -1, 0))
        for i in range(27): p = along(o0 - .55, 7 + i, 3.1); board([(-.40, .08), (.40, .08), (.40, -.02), (0, -.16), (-.40, -.02)], .04, CREAM if i % 2 else "#4a979a", "wood", 0, .008).at(p, (0, 0, 90 + AN))
        for y in (7.4, 12, 17, 23, 30):
            p = along(o0 + .7, y, 0); cube((p[0] - .10, y - .10, 0), (p[0] + .10, y + .10, 3.5), "#4a979a", "wood", .02); cube((p[0] - .16, y - .16, 0), (p[0] + .16, y + .16, .5), WALL2, "wood", .02)
            for s in (-1, 1): bracket(p[0] + s * .10, y, 3.42, s, "#4a979a", .10)
            turned([(.10, 2.55), (.13, 2.85)], 6, "#ffd070", "glow:1.4", (p[0] + 1.2, y, 0), 0); turned([(.20, 2.85), (.03, 3.05), (.015, 3.6)], 6, STEEL, "iron", (p[0] + 1.2, y, 0), .006)
    light(along(T2 + 4.0, 9, 2.4), 90, "#ffc870", .3)
    # telegraph line beyond the tracks, wires run out to the distance
    TP = pole(); PO = [(line(T2 + 8.6, y), y, h(0, y) - .1) for y in (9, 19, 30, 43, 58, 76)]
    for p in PO: inst(TP, p, 6, 1.0)
    with Block(True):
        for a, b_ in zip([(line(T2 + 8.6, 0), 0, -1.1)] + PO, PO):
            for dx, z in ((-.83, 7.1), (.83, 7.1), (-.66, 6.45), (.66, 6.45)): wire(sag((a[0] + dx, a[1] - .1, a[2] + z), (b_[0] + dx, b_[1] - .1, b_[2] + z), .5), .015 + .0002 * b_[1], "#1d4a55")
    # the town at the foot of the hills; no lit windows behind the figures
    ON, OFF = [town_house(i, True) for i in range(6)], [town_house(i, False) for i in range(4)]; quiet = lambda px: -1.9 < px < 1.95 or 2.35 < px < 3.7
    DIM = [town_house(i + 10, .42) for i in range(5)]
    for y, n_ in ((46, 22), (56, 28), (66, 34), (78, 38)):
        for i in range(n_):
            px = -4 + 12.8 * (i + r.uniform(.2, .8)) / n_; x = X(px, y)
            if line(EDGE - 2.5, y) < x < line(T2 + 4.0, y) or (px < -1.6 and y < 50): continue
            L = (DIM if y > 50 else OFF) if quiet(px) else ON; inst(L[r.randrange(len(L))], (x, y, h(x, y) + (y - 46) * .062), r.uniform(-24, 24), r.uniform(.75, 1.05))
    for px, y, s in ((4.15, 62, .95), (-2.05, 72, .8)): x = X(px, y); inst(church(), (x, y, h(x, y) + 1.4), -8, s)
    with Block() as b:                                       # firs at the edge of the town
        for i in range(5): turned([(.95 - i * .17, .5 + i * .62), (.10, 1.5 + i * .62)], 8, ("#1f5c5c", "#256a66")[i % 2], "leaf", bev=0, grad=.5, a0=i * .3)
    for i in range(70):
        y = r.uniform(38, 74); px = r.uniform(-4, 8.8); x = X(px, y)
        if not line(EDGE - 1.5, y) < x < line(T2 + 3.5, y): inst(b.ob, (x, y, h(x, y) - .2), r.uniform(0, 360), r.uniform(.8, 1.6))
    # on the platform: lamps in a row, benches, luggage, the clock
    LP = lamp()
    for px, y, e, s in ((-3.18, 3.4, 180, 1.0), (-1.80, 13.5, 110, 1.0), (4.32, 3.6, 170, 1.0)): p = (X(px, y), y); inst(LP, (*p, 0), 12, s); light((p[0], y - .5, 2.8), e, "#ffcf7a", .22); halo(px, CZ + (2.9 - CZ) * D / (y + D), .62 * 13 / (y + D) + .12, "#ffcf7a", .34)
    for y in (21, 29, 40, 54): inst(LP, along(EDGE - 1.5, y, 0), 12, 1.0)
    BN = bench(); inst(BN, (X(-2.98, 6.0), 6.0, 0), 62, 1.0); inst(BN, (X(-2.45, 11.4), 11.4, 0), 40, 1.0); inst(BN, (X(5.75, 1.5), 1.5, 0), -24, 1.0); inst(BN, (X(1.5, 14), 14, 0), -60, 1.0)
    A_, B_, C_ = luggage(); inst(C_, (X(-3.02, 2.0), 2.0, 0), 28, .95); inst(B_, (X(-2.42, 2.9), 2.9, 0), -14, .92); inst(A_, (X(4.72, 2.2), 2.2, 0), -18, .95); inst(B_, (X(5.0, .7), .7, 0), 22, .85); inst(A_, (X(-1.95, 10), 10, 0), 20, .9); inst(clock_post(), (X(7.0, 1.9), 1.9, 0), -6, .95)
    # in front: an iron column of the roof over us, dark against the light
    with Block() as b:
        turned([(.34, 0), (.30, .25), (.20, .38), (.17, .9), (.13, 1.0), (.12, 5.2)], 10, "#1a4452", "iron", bev=.02); turned([(.19, 1.0), (.22, 1.08), (.19, 1.16)], 10, "#2f6a74", "iron", bev=0); turned([(.13, 4.2), (.20, 4.32), (.20, 4.44), (.13, 4.5)], 10, "#2f6a74", "iron", bev=.012)
        wire([(.10, 0, 4.25), (.35, 0, 4.32), (.72, 0, 4.62), (1.0, 0, 5.12)], .05, "#1a4452", n=6); wire([(.55, 0, 4.50), (.62, 0, 4.80), (.42, 0, 4.96), (.26, 0, 4.80), (.36, 0, 4.66), (.46, 0, 4.76)], .032, "#1a4452", n=6); cube((-1.0, -.10, 5.14), (.75, .10, 5.42), "#1a4452", "iron", .02)
    inst(b.ob, (X(-3.62, -.6), -.6, 0), 0, 1.0); inst(b.ob, (X(8.35, -.4), -.4, 0), 0, (-1, 1, 1))
    l = light((.9, -.6, 8.5), 560, "#dcf4d4", 1.2); l.data.type = "SPOT"; l.data.spot_size = math.radians(56); l.data.spot_blend = 1.0       # pool of lamp light on the stage
    return dict(fog=("#2f8a86", 30, .008, .32), skyfog=0, ev=.18)
