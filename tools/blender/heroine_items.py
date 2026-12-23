"""What kavbojka can find in the chests: hair styles for her; hats, scarves and things for the hand that fit both of them.
python heroine_items.py out.glb   The same origins as in wardrobe.py; the hair hangs where his moustache does."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from heroine import *
import wardrobe as W
from wardrobe import U

CH = W.chunk                                                 # keeps painted borders exact, has `edge`


# ------------------------------------------------------------------ hair
def kiti():                                                  # two plaits with red ribbons
    hair_base()
    for s in (-1, 1):
        p, d = braid([(s * .41, .16, HZ - .18), (s * .535, .02, HZ - .33), (s * .555, -.22, HZ - .52), (s * .515, -.44, HZ - .72)], .122, .084, 7, side=(1, 0, 0)); tassel(p + d * .5, d, .080)
        bow(p + d * .10 + A((0, -.090, 0)), .66, RED, (0, s * -14, s * 10))


def rep():                                                   # ponytail, swinging to one side
    hair_base(); root = A((.47, .27, HZ + .06)); out = [(.2, -.2, 1), (.8, -.3, .6), (1, -.3, 0), (1, -.3, 0), (1, -.3, 0)]
    for i, (dx, dy, dz, r) in enumerate(((-.05, .09, -.05, .85), (-.03, -.07, -.03, .95), (.03, .06, .0, .92), (.05, -.03, .03, 1.0))):
        o = A((dx, dy, dz)); c = (mix(rgb(HAIR), rgb(HAIR2), .55), HAIR, mix(rgb(HAIR), rgb(HAIR2), .25), mix(rgb(HAIR), rgb(HAIR3), .7))[i]
        strand([root + o * .2, root + A((.20, .02, .07)) + o * .6, A((.730, .24, HZ - .04)) + o, A((.775, .20, HZ - .27)) + o * 1.1, A((.695, .16, HZ - .50)) + o * .9, A((.77 + dx * 1.6, .11 + dy, HZ - .70 + dz * 2))], [.055 * r, .100 * r, .130 * r, .125 * r, .085 * r, .008], [.05 * r, .095 * r, .120 * r, .110 * r, .075 * r, .008], c, out, 4, 3)
    chunk(*limb([root + A((.045, .003, .008)), root + A((.065, .004, .012)), root + A((.125, .009, .024)), root + A((.145, .010, .028))], [.080, .102, .102, .080], 12), "#2f73c8", "silk", .010, .5, .2, levels=1)
    bow(root + A((.10, -.130, .045)), .86, "#2f73c8", (0, -14, 32))


def figa():                                                  # bun at the side with a pencil through it
    hair_base(); n = len(ALL); c = A((.600, .05, HZ - .13))
    chunk(*loft([[(math.cos(a) * q, y, math.sin(a) * q) for a in (TAU * i / 14 for i in range(14))] for q, y in ((.10, .13), (.180, .06), (.175, -.02), (.09, -.09))]), HAIR2, "matte", 0, .3, .2, levels=1)
    for i in range(6):                                       # the wound strands
        a = TAU * i / 6; r = .118; T = np.linspace(-.25, 2.0, 5); P = [(math.cos(a + t) * r * (1.18 - .30 * max(t, 0)), -.01 - .125 * math.sin(max(0, min(t, 1.6))), math.sin(a + t) * r * (1.18 - .30 * max(t, 0))) for t in T]
        strand(P, [.030, .080, .092, .072, .016], [.030, .060, .066, .050, .012], HAIR if i % 2 else mix(rgb(HAIR), rgb(HAIR2), .3), [(math.cos(a + t), -.5 - t * .5, math.sin(a + t)) for t in T], 3)
    for i in range(6):                                       # and the same behind
        a = TAU * i / 6; T = np.linspace(-.25, 1.9, 4); P = [(math.cos(a + t) * .118 * (1.18 - .34 * max(t, 0)), .055 + .075 * math.sin(max(0, min(t, 1.6))), math.sin(a + t) * .118 * (1.18 - .34 * max(t, 0))) for t in T]
        strand(P, [.030, .084, .084, .020], [.028, .050, .050, .012], HAIR if i % 2 else mix(rgb(HAIR), rgb(HAIR2), .3), [(math.cos(a + t), .5 + t * .5, math.sin(a + t)) for t in T], 2)
    stud((0, -.095, 0), (0, -1, 0), .062, .050, mix(rgb(HAIR), rgb(HAIR2), .3), "matte"); k = len(ALL)
    chunk(*limb([(0, 0, -.30), (0, 0, .30)], [.036, .036], 6), "#ffc62e", "matte", .004, .5, .1, levels=0); chunk(*limb([(0, 0, .30), (0, 0, .345), (0, 0, .39)], [.036, .022, .003], 6), lambda cc, nn: rgb("#2a2430") if cc[2] > .37 else rgb("#f0cf9c"), "matte", 0, 0, 0, levels=0)
    chunk(*limb([(0, 0, -.345), (0, 0, -.30)], [.038, .038], 6), "#c3c8d6", "metal", .003, .5, .1, levels=0); chunk(*limb([(0, 0, -.40), (0, 0, -.345)], [.034, .037], 6), "#ee7f8d", "matte", .006, .4, .1, levels=0)
    for o in ALL[k:]: xf(o, rot=(8, 52, 0)); xf(o, (.0, -.045, .02))
    for o in ALL[n:]: xf(o, scale=1.15); xf(o, rot=(0, 0, 30)); xf(o, tuple(c))


def kodri():                                                 # wild ringlets all round
    hair_base(); r = random.Random(5)
    def curl(top, l, R, w, turns, ph, sg, c):                # a thick strand wound into a corkscrew
        m = int(turns * 7) + 4; T = [i / (m - 1) for i in range(m)]; q = lambda t: R * (.35 + .65 * min(1, t * 4)) * (1 - .45 * smooth(.75, 1, t))
        chunk(*limb([A(top) + A((math.cos(ph + sg * TAU * turns * t) * q(t), math.sin(ph + sg * TAU * turns * t) * q(t), -l * t)) for t in T], [w * min(1, .5 + t * 4) * (1 - .92 * smooth(.80, 1, t)) for t in T], 6), c, "matte", .008, .5, .25, 60, levels=0)
    for s in (-1, 1):
        for x, y, z0, l, R, w in ((.490, -.19, .24, .54, .040, .062), (.565, -.03, .30, .70, .050, .072), (.570, .17, .24, .74, .054, .076), (.430, .345, .16, .62, .054, .076), (.260, .415, .04, .44, .046, .068), (.650, .07, -.02, .40, .044, .062)):
            l *= r.uniform(.94, 1.06); curl((s * x, y, HZ + z0), l, R, w, l * 3.9, r.uniform(0, TAU), s, HAIR if r.random() < .55 else mix(rgb(HAIR), rgb(HAIR2), .4) if r.random() < .6 else mix(rgb(HAIR), rgb(HAIR3), .6))
    for x, z, a in ((-.20, .46, .5), (.05, .47, -.3)):       # two over the forehead
        P = [(x + math.cos(a + t) * .055 - .02 * t, -.44 - .035 * math.sin(t * .8), HZ + z - .012 * t + math.sin(a + t) * .05) for t in np.linspace(0, 5.2, 12)]; chunk(*limb(P, [.012, .034, .042, .044, .044, .042, .040, .036, .032, .026, .018, .006], 6), HAIR, "matte", .008, .45, .1, 25, levels=1)


def vida():                                                  # golden plaits in loops with pearls and a shell
    g, g2 = "#efa22a", "#b86f16"; hair_base(g, g2)
    for s in (-1, 1):
        braid([(s * .46, .12, HZ + .12), (s * .640, .02, HZ - .06), (s * .690, -.04, HZ - .32), (s * .560, -.10, HZ - .50), (s * .425, -.04, HZ - .40), (s * .41, .10, HZ - .20)], .105, .092, 9, g, g2, m="silk")
        for z, x in ((-.02, .665), (-.20, .735), (-.38, .700), (-.50, .575)): chunk(*limb([(s * x, -.185, HZ + z), (s * x, -.155, HZ + z), (s * x, -.10, HZ + z)], [.030, .052, .040], 12), "#fff8ec", "eye", 0, .5, .1, levels=1)
    n = len(ALL); fan = [(-1.05, .18), (-.86, .62), (-.52, .92), (-.02, 1.05), (.52, .92), (.86, .62), (1.05, .18)]   # scallop
    for i, (a, b) in enumerate(zip(fan, fan[1:])): m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); chunk([(0, .02, -.45), (0, -.05, -.42), (a[0], .02, a[1]), (b[0], .02, b[1]), (m[0] * 1.06, .0, m[1] * 1.06), (m[0] * .92, -.32, m[1] * .85), (a[0] * .9, -.12, a[1] * .9), (b[0] * .9, -.12, b[1] * .9)], [(1, 6, 5), (1, 5, 7), (6, 2, 4, 5), (5, 4, 3, 7), (0, 2, 6, 1), (0, 1, 7, 3), (0, 3, 4, 2)], "#ff9f8c" if i % 2 else "#ffd3c0", "silk", .03, .5, .2, levels=1)
    for o in ALL[n:]: xf(o, scale=.135); xf(o, rot=(0, 14, 30)); xf(o, (.475, -.385, HZ + .27))


# ------------------------------------------------------------------ hats
def vencek():                                                # wreath of carnations
    n = len(ALL); at = lambda a, r=.505, z=.02: A((math.cos(a) * r, math.sin(a) * r * .93, z))
    for ph in (0, math.pi): cord([tuple(at(a, .500 + .022 * math.cos(5 * a + ph), .02 + .030 * math.sin(5 * a + ph))) for a in np.linspace(0, TAU, 41)[:-1]], .026, True, "#4a8a3f", .06, .2)
    r = random.Random(3)
    for i in range(34):                                      # rosemary leaves
        a = TAU * i / 34 + r.uniform(-.05, .05); p = at(a, .52, .03 + r.uniform(-.05, .06)); o = A((math.cos(a), math.sin(a), 0)); t = A((-math.sin(a), math.cos(a), 0)); d = o * .6 + t * r.choice((-1, 1)) * .8 + A((0, 0, r.uniform(-.4, .9))); d /= np.linalg.norm(d); chunk(*limb([p, p + d * .07, p + d * .15], [.014, .024, .003], 4, .5), "#69a852" if i % 2 else "#3f7d3a", "matte", 0, 0, .2, levels=0)
    for i, (deg, k) in enumerate(((-90, 1.16), (-62, .96), (-118, .96), (-36, .84), (-144, .84), (-12, .74), (-168, .74), (60, .8), (120, .8), (20, .7), (160, .7))): a = math.radians(deg); carnation(tuple(at(a, .545, .045 + .02 * (i % 2))), k, (0, 0, deg + 90), False)
    for deg in (-77, -103, -49, -131, -24, -156): a = math.radians(deg); p = at(a, .575, .085 - .06 * (deg % 2)); q = len(ALL); [chunk([(0, 0, 0), (math.cos(t - .5) * .032, -.008, math.sin(t - .5) * .032), (math.cos(t) * .056, -.004, math.sin(t) * .056), (math.cos(t + .5) * .032, -.008, math.sin(t + .5) * .032)], [(0, 1, 2, 3)], "#fffaf0", "matte", 0, 0, 0, levels=0) for t in np.arange(5) * TAU / 5]; stud((0, -.004, 0), (0, -1, 0), .016, .014, GOLD, "matte"); [xf(o, rot=(0, 0, deg + 90)) or xf(o, tuple(p)) for o in ALL[q:]]
    wear(n, (-6, 3, 0)); [xf(o, (0, 0, -.03)) for o in ALL[n:]]


def avba():                                                  # festive headdress: gold embroidery on black velvet, white cap behind
    n = len(ALL); m = 26; ARC = [math.radians(-90 + d) for d in np.linspace(-118, 118, m)]
    P = lambda a, r, z, lean: (math.cos(a) * r, math.sin(a) * r * .95 + lean, z)
    prof = ((.520, -.06, 0), (.556, -.04, 0), (.572, .24, .02), (.566, .31, .03), (.535, .32, .035), (.520, .24, .03))
    chunk(*loft([[P(a, r, z, l) for r, z, l in prof] for a in ARC]), "#2a2036", "matte", .012, .35, .15, 30, levels=1); hit = onto(ALL[n])
    for z0, z1 in ((-.045, -.005), (.262, .300)):            # gold braid along both edges
        chunk(*loft([[P(a, r, z, .01 + .02 * (z0 > 0)) for r, z in ((.55, z0), (.575, z0), (.590 if z0 > 0 else .572, z1), (.55, z1))] for a in ARC]), GOLD, "metal", .006, .6, .1, 40, levels=0)
    def stitch(deg, z, poly, col, up=.010):
        a = math.radians(-90 + deg); p, q = hit((math.cos(a) * 2, math.sin(a) * 2, z), (-math.cos(a), -math.sin(a), 0))
        if p: o = chunk([(x, 0, y) for x, y in poly] + [(x, -.016, y) for x, y in poly], [tuple(range(len(poly)))] + [tuple(range(len(poly), 2 * len(poly)))] + [(i, (i + 1) % len(poly), len(poly) + (i + 1) % len(poly), len(poly) + i) for i in range(len(poly))], col, "metal", 0, 0, .1, levels=0); o.data.transform(q.to_track_quat("-Y", "Z").to_matrix().to_4x4()); xf(o, tuple(p + q * .004))
    pet = lambda a, l, w, r0=.02: [(math.cos(a) * u - math.sin(a) * v, math.sin(a) * u + math.cos(a) * v) for u, v in ((r0, 0), (l * .55, w), (l, w * .45), (l, -w * .45), (l * .55, -w))]
    for d in (-88, -44, 0, 44, 88):
        for i in range(6): stitch(d, .130, pet(TAU * i / 6 + .52, .092, .030, .030), "#ffc94a")
        stitch(d, .130, W.gon(.028, 8), "#e2423a")
        for sx in (-1, 1): stitch(d + sx * 22, .130 + .05, pet(math.pi / 2 + sx * .9, .085, .020, 0), "#ffd977"); stitch(d + sx * 22, .130 - .05, pet(-math.pi / 2 - sx * .9, .085, .020, 0), "#ffd977"); stitch(d + sx * 22 * .98, .130, W.gon(.017, 6), "#fff0b8")
    k = 40; R = []                                           # pleated white linen
    for r, z, l, a_ in ((.50, .02, .05, 0), (.515, .14, .08, .012), (.54, .27, .14, .022), (.53, .38, .20, .026), (.43, .465, .24, .024), (.25, .505, .23, .012), (.08, .51, .21, .004)): R.append([(math.cos(t) * (r + a_ * (1 if i % 2 else -1)), math.sin(t) * (r + a_ * (1 if i % 2 else -1)) * .93 + l, z) for i, t in enumerate(TAU * j / k for j in range(k))])
    chunk(*loft(R), H.hollow("#fffaf0"), "matte", .01, .3, .22, 60, levels=1)
    m2 = 60                                                  # lace between the velvet and the face
    for i in range(27):
        a = math.radians(-90 + (i - 13) * 8.6); c = A((math.cos(a) * .535, math.sin(a) * .535 * .95, -.055)); t = A((-math.sin(a), math.cos(a), 0)); chunk(*W._thick([tuple(c - t * .040), tuple(c + t * .040), tuple(c + t * .036 - A((0, 0, .045))), tuple(c - A((0, 0, .066))), tuple(c - t * .036 - A((0, 0, .045)))], [(0, 1, 2, 3, 4)], .014), "#ffffff", "matte", 0, 0, .1, levels=0)
    bow((0, .62, .10), 1.35, "#fffaf0", (0, 0, 180)); wear(n, (-7, 0, 0)); [xf(o, (0, 0, -.01)) for o in ALL[n:]]


def koncnica():                                              # a little beehive with a painted front panel
    n = len(ALL); wood, w2 = "#c98d4c", "#9a6230"
    b = lambda k, dz: brim(k, dz, .56, (.06, .10), .03)
    chunk(*loft([b(0, .03), b(.55, .034), b(1.0, .030), b(1.0, -.026), b(.55, -.030), b(0, -.03)], closed=True), "#e6b64e", "matte", .012, .5, .28, 32)
    hew(*loft([cham(.455, .40, .38, z, .03) for z in (-.025, .03, .40, .43)]), H.hollow(wood), "wood", .012, .4, .25)
    for s in (-1, 1): hew([(0, -.52, .66), (0, .46, .66), (s * .58, -.52, .385), (s * .58, .46, .385), (0, -.52, .60), (0, .46, .60), (s * .565, -.52, .335), (s * .565, .46, .335)], [(0, 2, 3, 1), (4, 5, 7, 6), (0, 4, 6, 2), (1, 3, 7, 5), (2, 6, 7, 3), (0, 1, 5, 4)], "#b9442e" if s > 0 else "#c65136", "matte", .012, .5, .2)
    hew([(-.45, -.40, .42), (.45, -.40, .42), (0, -.40, .62), (-.45, .38, .42), (.45, .38, .42), (0, .38, .62)], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], w2, "wood", .008, .3, .2)
    y = -.405; q = lambda P, yy, c, d=.012: CH(*slab(P, d, yy), c, "matte", 0, 0, 0, levels=0)
    fr = [(-.415, .065), (.415, .065), (.415, .385), (-.415, .385)]; hew(*slab(fr, .04, y), "#7a4522", "wood", .008, .5, .1)
    q([(-.385, .090), (.385, .090), (.385, .360), (-.385, .360)], y - .018, "#a9d3e6"); q([(-.385, .090), (.385, .090), (.385, .150), (.15, .178), (-.12, .150), (-.385, .185)], y - .024, "#7fae4c")
    q(W.gon(.034, 10, .5), y, "#ffd34a"); xf(ALL[-1], (-.31, -.026, .315))
    heart = lambda k, x, z, yy, c: q([(x + a * k, z + e * k) for a, e in ((0, -1), (.62, -.32), (.95, .22), (.80, .72), (.42, .86), (0, .50), (-.42, .86), (-.80, .72), (-.95, .22), (-.62, -.32))], yy, c)
    heart(.105, 0, .235, y - .030, "#fff6e2"); heart(.082, 0, .236, y - .038, RED)
    for s in (-1, 1):                                        # two painted carnations beside the heart
        q([(s * .210, .115), (s * .222, .115), (s * .232, .255), (s * .220, .255)], y - .030, "#3b7a35"); q([(s * .222, .165), (s * .275, .215), (s * .285, .185)], y - .030, "#3b7a35"); q([(s * .222, .150), (s * .165, .200), (s * .160, .170)], y - .030, "#3b7a35")
        for i in range(5): t = math.radians(18 + i * 36); q([(s * .226, .240), (s * .226 + math.cos(t - .22) * .070, .240 + math.sin(t - .22) * .070), (s * .226 + math.cos(t) * .060, .240 + math.sin(t) * .060), (s * .226 + math.cos(t + .22) * .070, .240 + math.sin(t + .22) * .070)], y - .034, RED if i % 2 else "#ef5a4c")
    hew(*slab([(-.17, .018), (.17, .018), (.17, .050), (-.17, .050)], .03, y - .004), "#2a1a14", "matte", .004, .2, 0); hew(*loft([cham(.24, .07, .06, z, .01) for z in (-.005, .016)]), w2, "wood", .005, .4, .1); xf(ALL[-1], (0, y - .02, 0))
    for (x, yy, z, rz) in ((.36, -.40, .545, 205), (-.66, -.38, .055, 25)):
        for o in W.bee(): xf(o, scale=.78); xf(o, rot=(0, -8, rz)); xf(o, (x, yy, z + .03))
    wear(n, (-6, -4, 3)); [xf(o, (0, 0, -.03)) for o in ALL[n:]]


# ------------------------------------------------------------------ neck
def pikapolonica():                                          # blue scarf with a ladybird brooch
    k = neckerchief("#3f7fd0"); hit = onto(k)
    for x, z, r in ((-.17, 1.02 + U, .022), (.17, 1.01 + U, .022), (-.08, .90 + U, .020), (.11, .915 + U, .020), (.045, .80 + U, .018), (-.02, 1.06 + U, .02)):
        p, q = hit((x, -3, z), (0, 1, 0))
        if p: o = chunk([(a, 0, b) for a, b in W.gon(r, 12)], [tuple(range(12))], "#ffffff", "matte", 0, 0, 0, levels=0); o.data.transform(q.to_track_quat("-Y", "Z").to_matrix().to_4x4()); xf(o, tuple(p + q * .004))
    n = len(ALL)
    chunk(*loft([[(x, y, z) for x, z in W.gon(r, 14, .5, 1.12)] for r, y in ((.098, .02), (.100, -.01), (.082, -.05), (.040, -.072))]), "#e3322b", "eye", .006, .7, .1); on = onto(ALL[n])
    chunk(*loft([[(x, y, z + .098) for x, z in W.gon(r, 12, .5, .8)] for r, y in ((.060, .02), (.062, -.01), (.045, -.045), (.020, -.055))]), "#231a24", "eye", .004, .5, .1)
    chunk(*slab([(-.006, .09), (.006, .09), (.006, -.105), (-.006, -.105)], .010, -.071), "#231a24", "matte", 0, 0, 0, levels=0)
    for x, z in ((-.050, .035), (.050, .035), (-.044, -.045), (.044, -.045)):
        p, q = on((x, -3, z), (0, 1, 0)); o = chunk([(a, 0, b) for a, b in W.gon(.020, 10)], [tuple(range(10))], "#231a24", "eye", 0, 0, 0, levels=0); o.data.transform(q.to_track_quat("-Y", "Z").to_matrix().to_4x4()); xf(o, tuple(p + q * .003))
    for s in (-1, 1): stud((s * .026, -.050, .125), (s * .2, -1, .3), .014, .012, "#ffffff", "eye")
    for o in ALL[n:]: xf(o, scale=1.08); xf(o, rot=(-14, 12, 0)); xf(o, (.0, -.520, .985 + U))


def ovratnik():                                             # wide bobbin lace collar with a blue ribbon; it lies over the star of the cowboy
    old = W.badge; W.badge = lambda: None
    try: n = len(ALL); W.cipka()
    finally: W.badge = old
    for o in ALL[-2:]: bpy.data.objects.remove(o)
    del ALL[-2:]
    for o in ALL[n:]:                                        # room for that star and for her shoulder blades
        c = coords(o); c[:, 1] += .095 * blob(np.abs(c), (.38, .34, .76), (.24, .24, .18)) * smooth(.02, .16, c[:, 1]); c[:, 1] -= .105 * blob(c * A((1, 0, 1)), (.325, 0, .69), (.19, 1, .19)); set_coords(o, c)
    bow((0, -.500, 1.030 + U), .92, "#2f73c8")
    k = len(ALL); chunk(*loft([[(x, y, z) for x, z in W.gon(q, 10, .5, 1)] for q, y in ((.044, .0), (.040, -.03), (.018, -.046))]), "#fff8ec", "eye", .004, .6, .1); [xf(o, (0, -.548, 1.030 + U)) for o in ALL[k:]]


def lect():                                                  # gingerbread heart on a ribbon
    neck_ring("#fff2dc")
    for s in (-1, 1): chunk(*limb(catmull([(s * .30, -.22, RR - .01), (s * .235, -.425, RR - .10), (s * .10, -.515, RR - .215)], 4), [.026] * 9, 6, .5), "#fff2dc", "silk", .004, .4, .2, levels=1)
    n = len(ALL); H_ = lambda k, m=5: W.curve([(0, -1.02), (.40, -.66), (.86, -.16), (1.0, .32), (.80, .70), (.44, .80), (.13, .62), (0, .42)], m); full = lambda k: [(x * k, z * k) for x, z in H_(k) + [(-x, z) for x, z in H_(k)[1:-1][::-1]]]
    CH(*slab(full(.205), .070), "#c9241f", "eye", hi=.5, grad=.2, edge=.016, fold=45)
    P = full(.168)                                           # white icing
    for i in range(0, len(P), 2): a = A((P[i][0], -.040, P[i][1])); stud(tuple(a), (0, -1, 0), .016, .016, "#fffaf0", "matte")
    for ch, x in (("Č", -.075), ("Š", .0), ("Ž", .075)): xf(W.printed(ch, .105, "#fffaf0"), (x, -.040, .040))
    for i in range(5): t = TAU * i / 5 + .3; stud((math.cos(t) * .024, -.036, -.075 + math.sin(t) * .024), (0, -1, 0), .015, .012, "#ffd34a", "matte")
    stud((0, -.038, -.075), (0, -1, 0), .013, .016, "#7fae4c", "matte")
    for o in ALL[n:]: xf(o, scale=1.02); xf(o, rot=(-6, 5, 0)); xf(o, (0, -.525, .775 + U))


# ------------------------------------------------------------------ for the hand
def ponev():                                                 # frying pan with breakfast
    n = len(ALL); c = "#3a3b4a"
    chunk(*limb([(0, 0, -.27), (0, 0, -.24), (0, 0, .10), (0, 0, .24)], [.032, .046, .040, .034], 8, .75), "#a5683a", "wood", .010, .5, .3, 30); chunk(*limb([(0, 0, .20), (0, 0, .33)], [.034, .046], 6, .6), c, "iron", .006, .5, .2)
    g = lambda q, y: [(x, y, z + .53) for x, z in W.gon(q, 26)]
    chunk(*loft([g(.150, .070), g(.205, .060), g(.262, -.030), g(.250, -.036), g(.196, .036), g(.02, .040)]), c, "iron", .008, .7, .25, 25, levels=1)
    r = random.Random(2); w = [(math.cos(t) * q, math.sin(t) * q * .95) for t, q in ((TAU * i / 11, .125 * r.uniform(.82, 1.25)) for i in range(11))]
    chunk(*loft([[(x * k + .01, y, z * k + .53) for x, z in w] for k, y in ((1, .036), (1.0, .015), (.80, .004))]), "#fffdf4", "eye", .004, .4, .1); chunk(*loft([[(x + .005, y, z + .545) for x, z in W.gon(q, 12)] for q, y in ((.060, .01), (.056, -.018), (.030, -.036))]), "#ffb21e", "eye", .004, .6, .1)
    W.held(n)


def marela():                                                # folk umbrella, folded
    n = len(ALL); k = 16; cols = ["#d5322d", "#d5322d", "#2f6fc0", "#f5b52a", "#2f8a55"]
    P = [(.0, .055, .0), (.12, .150, 0), (.28, .165, 0), (.46, .125, 0), (.64, .072, 0), (.76, .040, 0)]; R = []
    for z in np.linspace(0, 1, 13): q = np.interp(z, np.linspace(0, 1, 6), [p[1] for p in P]); R.append([(math.cos(t + z * 1.1) * q * (1.12 if i % 2 else .74), math.sin(t + z * 1.1) * q * (1.12 if i % 2 else .74), .13 + z * .76) for i, t in enumerate(TAU * j / k for j in range(k))])
    def col(c, nn): z = (c[2] - .13) / .76; return rgb(GOLD) if z < .07 else rgb("#2f8a55") if z < .15 else rgb(GOLD) if z < .21 else rgb("#d5322d") if z < .34 else rgb("#f5e6c4") if z < .42 else rgb("#d5322d") if z < .72 else rgb("#2f6fc0") if z < .80 else rgb("#d5322d")
    CH(*loft(R), col, "matte", .006, .4, .2, levels=0)
    chunk(*limb([(0, 0, .86), (0, 0, .93), (0, 0, 1.02)], [.044, .034, .012], 8), GOLD, "metal", .004, .6, .2)
    chunk(*limb([(0, 0, .20), (0, 0, -.18)], [.034, .036], 8), "#a5683a", "wood", .006, .4, .2)
    chunk(*limb(catmull([(0, 0, -.16), (.005, 0, -.27), (.065, 0, -.335), (.145, 0, -.310), (.165, 0, -.235)], 3), [.038] * 12 + [.034], 8), "#a5683a", "wood", .006, .5, .2)
    W.held(n)


NAMES = dict(hair=(kiti, rep, figa, kodri, vida), hat=(vencek, koncnica, avba), scarf=(pikapolonica, ovratnik, lect), weapon=(ponev, marela))
AT = dict(hat=(0, .01, HAT), hair=(0, -.40, MZ), scarf=(0, 0, RR), weapon=tuple(W.EL))

if __name__ == "__main__":
    start(5); body = [group("head", head), group("torso", torso), group("fist", fist, tuple(W.EL))]
    L = [group(f"{k}_{f.__name__}", f, AT[k]) for k, fs in NAMES.items() for f in fs]
    beside = dict(hair=["head"], hat=["head"], scarf=["head", "torso"], weapon=["fist"])
    bake([([g.name], beside[g.name.split("_")[0]] + [g.name] * g.name.startswith("hair")) for g in L]); finish(L, sys.argv[1])
