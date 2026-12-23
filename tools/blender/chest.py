"""The chests of the thieves.  python chest.py out.glb [moustache|hat|scarf|weapon]
The ornament on the front (signL, signR), the lock and the lid are nodes of their own."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carved import *
from hangman import hewn
from wardrobe import chunk, curve, gon                       # planes with rounded edges (edge=...)

reset(); random.seed(5); np.random.seed(5)
KIND = sys.argv[2] if len(sys.argv) > 2 else "moustache"
W, D, H = 2.30, 1.36, .97; GO = "#ffbe33"
WD, IR, SIDE, EYE, BROW = dict(moustache=("#a65c33", "#553a72", "#74391f", "#ffd84a", "#221326"), hat=("#2f7d68", "#9a6a2c", "#1f5648", "#ffe9a8", "#b4521f"),
                               scarf=("#4b78b0", "#dfeaf5", "#31547f", "#ffb02e", "#f4f8fc"), weapon=("#8c2f3a", "#454b63", "#5e1f2c", "#ff8a3c", "#241a2c"))[KIND]
def irons(x, y, z0, z1, w=.13): xf(chunk(*loft([cham(w, w, w, z, .035) for z in (z0, z1)]), IR, "iron", hi=.5, grad=.35, edge=.014), (x, y, 0))
def base():
    for i in range(3):
        z = .185 + .30 * i
        for s in (-1, 1): hewn(timber, W - .1, .13, .285, (0, s * (D / 2 - .04), z), col=WD, strokes=2, st=5); hewn(timber, D - .1, .13, .285, (s * (W / 2 - .06), 0, z), (0, 0, 90 * s), col=WD, strokes=2, st=4)
    chunk(*loft([cham(W / 2 - .1, D / 2 - .1, D / 2 - .1, z, .05) for z in (.03, .10)]), "#2a1626", "matte", 0, 0, 0, levels=0)
    for x in (-1, 1):
        for y in (-1, 1): irons(x * (W / 2 - .03), y * (D / 2 - .02), 0, .97)
    for x in (-.74, .74): chunk(*slab([(-.085, .02), (.085, .02), (.085, .95), (-.085, .95)], .07, -D / 2 - .045, 0, x), IR, "iron", hi=.5, grad=.35, edge=.014); hewn(bolt, x, -D / 2 - .075, .20, .042); hewn(bolt, x, -D / 2 - .075, .78, .042)
    for z, h in ((.045, .10), (.93, .09)):
        for y in (-1, 1): chunk(*slab([(-W / 2 + .06, -h / 2), (W / 2 - .06, -h / 2), (W / 2 - .06, h / 2), (-W / 2 + .06, h / 2)], .10, y * (D / 2 + .005), z), IR, "iron", hi=.5, grad=.2, edge=.012)
        for x in (-1, 1): xf(chunk(*slab([(-D / 2 + .06, -h / 2), (D / 2 - .06, -h / 2), (D / 2 - .06, h / 2), (-D / 2 + .06, h / 2)], .10), IR, "iron", hi=.5, grad=.2, edge=.012), (x * (W / 2 - .01), 0, z), (0, 0, 90))
def loot():
    chunk(*loft([cham(W / 2 - .14, D / 2 - .12, D / 2 - .12, .55, .1), cham(.72, .36, .36, .82, .16), cham(.30, .14, .14, .93, .06)]), "#e08f1c", "matte", 0, 0, .2, 25)
    for i in range(46):
        a, r = random.random() * TAU, random.random() ** .6; x, y = math.cos(a) * r * .94, math.sin(a) * r * .50; z = .95 - .38 * r ** 1.7
        xf(chunk(*limb([(0, 0, -.022), (0, 0, .022)], [.115, .115], 14), GO if i % 4 else "#fff1cf", "matte", hi=.6, grad=.1, edge=.012), (x, y, z), (random.uniform(-38, 38), random.uniform(-38, 38), random.uniform(0, 90)))
def lid():
    R = .655; n = 5; st_ = math.pi / n
    for k in range(n): a = (k + .5) * st_; hewn(timber, W - .02, 2 * (R + .055) * math.tan(st_ / 2) - .004, .11, (0, -math.cos(a) * R, H + math.sin(a) * R), (90 - math.degrees(a), 0, 0), col=WD, strokes=2, st=5)
    m = 24; arc = [math.pi * k / m for k in range(m + 1)]
    for s in (-1, 1): xf(chunk(*slab([(-math.cos(a) * .72, math.sin(a) * .72) for a in arc], .10), SIDE, "wood", hi=.4, grad=.3, edge=.014), (s * (W / 2 - .06), 0, H), (0, 0, 90))
    for x, w in ((-W / 2 + .03, .11), (-.74, .085), (.74, .085), (W / 2 - .03, .11)):
        o = chunk(*loft([[(x + sx * w, -math.cos(a) * r, H + math.sin(a) * r) for sx, r in ((-1, .70), (1, .70), (1, .815), (-1, .815))] for a in arc]), IR, "iron", hi=.5, grad=.35, edge=.014)
    for s in (-1, 1): chunk(*slab([(-W / 2 + .08, -.045), (W / 2 - .08, -.045), (W / 2 - .08, .045), (-W / 2 + .08, .045)], .09, s * (D / 2 + .012), H + .05), IR, "iron", hi=.5, grad=.2, edge=.012)
    for s in (-1, 1):                                   # his eyes and brows on the front plank
        e = lambda P, d, y, c, m="matte", b=.008: xf(chunk(*slab([(s * px, pz) for px, pz in P], d, y), c, m, hi=.4 * (b > 0), grad=.1, levels=0, edge=b), (0, -.655 * math.cos(st_ / 2) - .07, H + .235), (-18, 0, 0))
        e([(.53, .11), (.15, .03), (.17, -.06), (.47, -.08)], .06, 0, EYE, "glow", .006); e([(.26, .055), (.35, .075), (.35, -.075), (.26, -.068)], .05, -.018, "#1c0c18", "matte", 0); e([(.62, .235), (.60, .11), (.10, -.005), (.09, .10), (.42, .235)], .10, -.03, BROW, "matte", .014)
    if KIND == "hat":                                   # a monocle for the eye on the right
        ring = [[(.34 + math.cos(a) * r, y, math.sin(a) * r) for r, y in ((.272, -.035), (.272, -.065), (.255, -.085), (.215, -.085), (.198, -.065), (.198, -.035), (.215, -.02), (.255, -.02))] for a in (k * TAU / 40 for k in range(40))]
        xf(chunk(*loft(ring, closed=True), GO, "metal", 0, .4, .1, levels=0), (0, -.655 * math.cos(st_ / 2) - .07, H + .235), (-18, 0, 0))
    if KIND == "scarf":                                 # snow on the lid
        for x, w, h in ((-.62, .42, .10), (.10, .30, .07), (.70, .36, .09)):
            chunk(*loft([[(x + math.cos(a) * w * q, .02 + math.sin(a) * .36 * q, H + .70 + z) for a in [k * TAU / 9 + .2 for k in range(9)]] for q, z in ((1.0, -.02), (.92, h * .7), (.5, h * 1.35))]), "#f6fbff", "matte", .02, .2, .2, 25)
def lock():
    chunk(*slab([(-.17, .22), (.17, .22), (.21, .10), (.15, -.20), (0, -.29), (-.15, -.20), (-.21, .10)], .13, -D / 2 - .13, .96), GO, "metal", hi=.5, grad=.3, edge=.022); chunk(*slab([(-.045, .06), (0, .09), (.045, .06), (.05, .01), (.025, -.02), (.04, -.13), (-.04, -.13), (-.025, -.02), (-.05, .01)], .03, -D / 2 - .20, .96), "#2a1220", "matte", 0, 0, 0, levels=0)
def must(s):
    def f():
        R = []
        for i, (x, z, h, dp) in enumerate(((.0, .035, .075, .12), (.15, .015, .115, .17), (.34, -.07, .12, .15), (.52, -.05, .085, .12), (.655, .10, .055, .08), (.63, .25, .045, .07), (.53, .27, .008, .04))): y = -D / 2 - .075; zz = .50 + z; k = (0, 0, .03, .07, .075, -.02, -.03)[i]; R.append([(s * (x - k), y + .03, zz + h), (s * (x - k * .5), y - dp * .6, zz + h * .72), (s * x, y - dp, zz + h * .05), (s * (x + k * .5), y - dp * .62, zz - h * .8), (s * (x + k), y + .03, zz - h)])
        chunk(*loft(R), "#3a2148", "matte", .012, .40, .25, 22, soft=(18, 55))
    return f
Y = -D / 2 - .09
def felt(P, d, y, c, m="matte", b=.012): return chunk(*slab(P, d, y), c, m, hi=.45 * (b > 0), grad=.25, levels=0, edge=b)
def hat():                                              # a top hat with a band
    z = .30
    felt([(-.52, z), (.52, z), (.58, z + .05), (.50, z + .10), (-.50, z + .10), (-.58, z + .05)], .20, Y - .04, "#3d2352")
    felt([(-.30, z + .09), (.30, z + .09), (.36, z + .56), (-.36, z + .56)], .16, Y - .02, "#55307a", b=.02); felt([(-.312, z + .10), (.312, z + .10), (.328, z + .22), (-.328, z + .22)], .18, Y - .03, "#ffbe33", "metal")
def feather():
    felt(curve([(.31, .42), (.60, .74), (.70, 1.02)]) + curve([(.70, 1.02), (.56, .92), (.40, .72), (.24, .44)])[1:], .05, Y - .13, "#e2503f"); felt([(.26, .42), (.29, .41), (.66, .97), (.64, .97)], .03, Y - .165, "#ffd9c9", b=0)
def end(s):                                             # one end of a knotted scarf
    def f():
        P = lambda q: [(s * x, z) for x, z in q][:: s]
        felt(P([(.02, .56), (.30, .70), (.74, .66), (.74, .46), (.34, .46)]), .13, Y - .02, "#c8283c", b=.02)
        felt(P([(.0, .52), (.20, .54), (.52, .12), (.30, .06)]), .10, Y - .05, "#a81c34", b=.018)
        for k in range(2): felt(P([(.30 + .02 * k + dx, .17 + .09 * k + dz) for dx, dz in ((0, 0), (.21 - .03 * k, .055), (.18 - .03 * k, .10), (-.03, .045))]), .02, Y - .105, "#ffdf9a", b=0)
        if s < 0: xf(chunk(*loft([cham(.13, .09, .09, z, .04) for z in (-.12, .12)]), "#e8455a", "matte", hi=.4, grad=.3, edge=.022), (0, Y - .05, .56), (0, 12, 0))
    return f
def spoon():
    def f(): return [chunk(*slab([(-.045, -.55), (.045, -.55), (.055, .12), (-.055, .12)], .07), "#d09a5c", "wood", hi=.4, grad=.3, edge=.014), chunk(*loft([[(math.cos(a) * .15 * q, y, .27 + math.sin(a) * .20 * q) for a in [k * TAU / 10 for k in range(10)]] for q, y in ((.8, .04), (1, 0), (.86, -.05), (.6, -.03))]), "#dba868", "wood", .012, .4, .2, 30)]
    for o in f(): xf(o, (.10, Y - .03, .40), (0, 58, 0))
def gun():
    M = "#7f8aa6"
    P = [chunk(*slab([(-.50, .06), (.12, .06), (.12, .18), (-.50, .18)], .10), M, "metal", hi=.5, grad=.2, edge=.018), chunk(*slab([(.02, .0), (.26, .0), (.30, .10), (.26, .23), (.02, .23)], .17), "#97a3bf", "metal", hi=.5, grad=.3, edge=.024),
         chunk(*slab([(.22, .19), (.34, .20), (.52, -.22), (.36, -.29), (.24, -.02)], .13), "#7a4526", "wood", hi=.5, grad=.3, edge=.024), chunk(*slab([(.05, .0), (.10, -.12), (.24, -.13), (.27, -.02), (.23, -.02), (.21, -.08), (.12, -.08), (.09, .0)], .05), M, "metal", hi=.3, grad=.2, edge=.006), chunk(*slab([(-.49, .18), (-.41, .18), (-.45, .24)], .04), M, "metal", 0, .3, 0, levels=0)]
    for o in P: xf(o, (-.14, Y - .14, .40), (0, 24, 0))
SIGNS = dict(moustache=(must(-1), must(1)), hat=(hat, feather), scarf=(end(-1), end(1)), weapon=(spoon, gun))[KIND]
PIV = dict(hat=((0, Y, .33), (.28, Y - .13, .44)), weapon=((0, Y, .50), (0, Y - .14, .50))).get(KIND, ((0, -D / 2 - .1, .52),) * 2)
G = [group("base", base), group("loot", loot), group("lid", lid, (0, D / 2, H)), group("lock", lock, (0, -D / 2 - .13, .96)), group("signL", SIGNS[0], PIV[0]), group("signR", SIGNS[1], PIV[1])]
box = ["base", "loot", "lid", "lock", "signL", "signR"]
bake([(["base", "loot"], ["base", "loot", "lock", "signL", "signR"]), (["lid", "lock", "signL", "signR"], box)]); finish(G, sys.argv[1])
if len(sys.argv) > 3: preview(sys.argv[3], cam=(-1.6, -8, 3.2), look=(0, 0, .85), fov=24, res=(560, 480), samples=24, bg="#4a2a4a")
