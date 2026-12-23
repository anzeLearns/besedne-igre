"""The boss's treasure chest.  python chest.py out.glb
The two halves of the moustache, the lock and the lid are nodes of their own."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from carved import *

reset(); random.seed(5); np.random.seed(5)
W, D, H = 2.30, 1.36, .97; WD, IR, GO = "#a65c33", "#553a72", "#ffbe33"
def irons(x, y, z0, z1, w=.13): xf(chunk(*loft([cham(w, w, w, z, .035) for z in (z0, z1)]), IR, "iron", .012, .5, .35), (x, y, 0))
def base():
    for i in range(3):
        z = .185 + .30 * i
        for s in (-1, 1): timber(W - .1, .13, .285, (0, s * (D / 2 - .04), z), col=WD, strokes=2, st=5); timber(D - .1, .13, .285, (s * (W / 2 - .06), 0, z), (0, 0, 90 * s), col=WD, strokes=2, st=4)
    chunk(*loft([cham(W / 2 - .1, D / 2 - .1, D / 2 - .1, z, .05) for z in (.03, .10)]), "#2a1626", "matte", 0, 0, 0)
    for x in (-1, 1):
        for y in (-1, 1): irons(x * (W / 2 - .03), y * (D / 2 - .02), 0, .97)
    for x in (-.74, .74): chunk(*slab([(-.085, .02), (.085, .02), (.085, .95), (-.085, .95)], .07, -D / 2 - .045, 0, x), IR, "iron", .014, .5, .35); bolt(x, -D / 2 - .075, .20, .042); bolt(x, -D / 2 - .075, .78, .042)
    for z, h in ((.045, .10), (.93, .09)):
        for y in (-1, 1): chunk(*slab([(-W / 2 + .06, -h / 2), (W / 2 - .06, -h / 2), (W / 2 - .06, h / 2), (-W / 2 + .06, h / 2)], .10, y * (D / 2 + .005), z), IR, "iron", .012, .5, .2)
        for x in (-1, 1): xf(chunk(*slab([(-D / 2 + .06, -h / 2), (D / 2 - .06, -h / 2), (D / 2 - .06, h / 2), (-D / 2 + .06, h / 2)], .10), IR, "iron", .012, .5, .2), (x * (W / 2 - .01), 0, z), (0, 0, 90))
def loot():
    chunk(*loft([cham(W / 2 - .14, D / 2 - .12, D / 2 - .12, .55, .1), cham(.72, .36, .36, .82, .16), cham(.30, .14, .14, .93, .06)]), "#e08f1c", "matte", 0, 0, .2, 25)
    for i in range(46):
        a, r = random.random() * TAU, random.random() ** .6; x, y = math.cos(a) * r * .94, math.sin(a) * r * .50; z = .95 - .38 * r ** 1.7
        xf(chunk(*limb([(0, 0, -.022), (0, 0, .022)], [.115, .115], 8), GO if i % 4 else "#fff1cf", "matte", .014, .6, .1), (x, y, z), (random.uniform(-38, 38), random.uniform(-38, 38), random.uniform(0, 90)))
def lid():
    R = .655; n = 5; st_ = math.pi / n
    for k in range(n): a = (k + .5) * st_; timber(W - .02, 2 * (R + .055) * math.tan(st_ / 2) - .004, .11, (0, -math.cos(a) * R, H + math.sin(a) * R), (90 - math.degrees(a), 0, 0), col=WD, strokes=2, st=5)
    hp = [(-math.cos(k * st_) * .69, math.sin(k * st_) * .69) for k in range(n + 1)]
    for s in (-1, 1): xf(chunk(*slab(hp, .10), "#74391f", "wood", .014, .4, .3), (s * (W / 2 - .06), 0, H), (0, 0, 90))
    for x, w in ((-W / 2 + .03, .11), (-.74, .085), (.74, .085), (W / 2 - .03, .11)):
        o = chunk(*loft([[(x + sx * w, -math.cos(k * st_) * r, H + math.sin(k * st_) * r) for sx, r in ((-1, .70), (1, .70), (1, .815), (-1, .815))] for k in range(n + 1)]), IR, "iron", .014, .5, .35, 40)
    for s in (-1, 1): chunk(*slab([(-W / 2 + .08, -.045), (W / 2 - .08, -.045), (W / 2 - .08, .045), (-W / 2 + .08, .045)], .09, s * (D / 2 + .012), H + .05), IR, "iron", .012, .5, .2)
    for s in (-1, 1):                                   # his eyes and brows on the front plank
        e = lambda P, d, y, c, m="matte", b=.008: xf(chunk(*slab([(s * px, pz) for px, pz in P], d, y), c, m, b, .4, .1), (0, -.655 * math.cos(st_ / 2) - .07, H + .235), (-18, 0, 0))
        e([(.53, .11), (.15, .03), (.17, -.06), (.47, -.08)], .06, 0, "#ffd84a", "glow", .006); e([(.26, .055), (.35, .075), (.35, -.075), (.26, -.068)], .05, -.018, "#1c0c18", "matte", 0); e([(.62, .235), (.60, .11), (.10, -.005), (.09, .10), (.42, .235)], .10, -.03, "#221326", "matte", .014)
def lock():
    chunk(*slab([(-.17, .22), (.17, .22), (.21, .10), (.15, -.20), (0, -.29), (-.15, -.20), (-.21, .10)], .13, -D / 2 - .13, .96), GO, "metal", .022, .5, .3); chunk(*slab([(-.045, .06), (0, .09), (.045, .06), (.05, .01), (.025, -.02), (.04, -.13), (-.04, -.13), (-.025, -.02), (-.05, .01)], .03, -D / 2 - .20, .96), "#2a1220", "matte", 0, 0, 0)
def must(s):
    def f():
        R = []
        for i, (x, z, h, dp) in enumerate(((.0, .035, .075, .12), (.15, .015, .115, .17), (.34, -.07, .12, .15), (.52, -.05, .085, .12), (.655, .10, .055, .08), (.63, .25, .045, .07), (.53, .27, .008, .04))): y = -D / 2 - .075; zz = .50 + z; k = (0, 0, .03, .07, .075, -.02, -.03)[i]; R.append([(s * (x - k), y + .03, zz + h), (s * (x - k * .5), y - dp * .6, zz + h * .72), (s * x, y - dp, zz + h * .05), (s * (x + k * .5), y - dp * .62, zz - h * .8), (s * (x + k), y + .03, zz - h)])
        chunk(*loft(R), "#3a2148", "matte", .012, .40, .25, 22)
    return f
G = [group("base", base), group("loot", loot), group("lid", lid, (0, D / 2, H)), group("lock", lock, (0, -D / 2 - .13, .96)), group("mustL", must(-1), (0, -D / 2 - .1, .52)), group("mustR", must(1), (0, -D / 2 - .1, .52))]
box = ["base", "loot", "lid", "lock", "mustL", "mustR"]
bake([(["base", "loot"], ["base", "loot", "lock", "mustL", "mustR"]), (["lid", "lock", "mustL", "mustR"], box)]); finish(G, sys.argv[1])
