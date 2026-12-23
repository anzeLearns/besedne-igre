"""Everything the cowboy can wear.  python wardrobe.py out.glb
Same origins as his own hat, moustache and scarf, so the game only swaps nodes."""
from hangman import *
import hangman as H


def lumps(o, amt, scale, seed=0):
    displace(o, amt, scale, 2, seed)


def fur(rings, col, dark, m="matte", tips=.07, n=18, seed=1):
    """dome with a jagged lower edge in overlapping rows"""
    r = random.Random(seed)
    for (rad, z), (rad2, z2) in zip(rings, rings[1:]):
        for k in (0, 1):                                    # two staggered rows of pointed tufts
            V, F = [], []; q = .012 * k
            for i in range(n):
                a0, a1, am = TAU * (i + .5 * k) / n, TAU * (i + 1 + .5 * k) / n, TAU * (i + .5 + .5 * k) / n; at = lambda a, R, z: (math.cos(a) * R, math.sin(a) * R * .93, z)
                b = len(V); V += [at(a0, rad2, z2), at(a1, rad2, z2), at(a1, rad + q, z), at(am, rad + .035 + q, z - tips * r.uniform(.7, 1.3) * (1 + .4 * k)), at(a0, rad + q, z), at(am, rad2 * .5 + rad * .5 + .03, (z + z2) / 2)]
                F += [(b, b + 5, b + 1), (b + 1, b + 5, b + 2), (b + 2, b + 5, b + 3), (b + 3, b + 5, b + 4), (b + 4, b + 5, b)]
            tone = r.uniform(.93, 1.05); solid(V, F, .02, lambda c, nn, t=tone: A(rgb(col)) * t * (1 if int((math.atan2(c[1], c[0]) + 9) * 7) % 3 else .88), m, 0, 0, .25)
    top = rings[-1]; chunk(*loft([band(top[0] * 1.02, top[1] - .02), band(top[0] * .62, top[1] + .06), band(top[0] * .2, top[1] + .085)]), col, m, .01, .3, 0, 20)
    chunk(*loft([band(rings[0][0] - .015, rings[0][1] - .02), band(rings[1][0] - .02, rings[1][1]), band(top[0] - .02, top[1] - .01)]), dark, m, 0, 0, .2)


# -------------------------------------------------------------------- hats
def slamnik():
    n = len(ALL); c = "#e3ad3f"; r = random.Random(4)
    chunk(*loft([crown(.500, -.04), crown(.505, .10), crown(.470, .33, .05), crown(.430, .40, .05), crown(.28, .43, .05)]), c, "matte", .016, .45, .30, 30)
    cut = [r.uniform(.955, 1.05) for _ in RING]
    def b(k, dz): return [(x * (1 + (u - 1) * k), y * (1 + (u - 1) * k), z) for (x, y, z), u in zip(brim(k, dz, .70, (.10, .15), .05), cut)]
    chunk(*loft([b(0, .03), b(.55, .034), b(1.0, .030), b(1.0, -.030), b(.55, -.030), b(0, -.03)], closed=True), c, "matte", .012, .5, .30, 32)
    for k in (.30, .58, .84):                               # plaited rows
        P, Q = b(k, .046), b(k + .035, .046); chunk(P + Q, [(i, (i + 1) % 14, 14 + (i + 1) % 14, 14 + i) for i in range(14)], "#a9742a", "matte", 0, 0, 0)
    for z in (.20, .27, .335): P = [crown(.512 - .118 * z + .004, z + d, .02 + .1 * z) for d in (0, .014)]; chunk(P[0] + P[1], [(i, (i + 1) % 14, 14 + (i + 1) % 14, 14 + i) for i in range(14)], "#a9742a", "matte", 0, 0, 0)
    for i in (1, 4, 6, 8, 11, 12):                           # loose straws
        a = RING[i] + .1; q = b(1, .0)[i]; chunk(*limb([(q[0] * .93, q[1] * .93, q[2]), (q[0] * 1.10, q[1] * 1.10, q[2] + .035)], [.014, .004], 4), "#f2cc68", "matte", 0, 0, 0)
    chunk(*loft([band(.45, .035), band(.532, .035), band(.516, .140), band(.45, .140)], closed=True), "#2f8a4e", "matte", .012, .45, .3, 40)
    chunk(*loft([band(.50, -.10), band(.50, .0)]), c, "matte", 0, 0, 0); wear(n, (-10, -4, 3))


def bee():
    n = len(ALL)
    for z, r, c in ((-.115, .030, "#2a1a14"), (-.075, .066, "#ffc22e"), (-.03, .078, "#2a1a14"), (.015, .080, "#ffc22e"), (.06, .072, "#2a1a14")): chunk(*limb([(z - .024, 0, 0), (z + .024, 0, 0)], [r * .94, r], 8, up=(0, 0, 1)), c, "matte", .008, .4, .2, 30)
    chunk(*limb([(.085, 0, .005), (.125, 0, .008), (.155, 0, .006)], [.055, .066, .035], 8, up=(0, 0, 1)), "#2a1a14", "matte", .006, .4, .1)
    for s in (-1, 1): chunk(*limb([(.135, s * .033, .03), (.15, s * .040, .034)], [.017, .012], 6, up=(0, 0, 1)), "#ffffff", "eye", 0, 0, 0); chunk(*slab([(0, 0), (.055, .06), (.05, .15), (-.02, .185), (-.075, .13), (-.055, .04)], .012), "#d7efff", "silk", .003, .6, .1); xf(ALL[-1], (-.01, s * .015, .06), (s * -24, -14 + s * 10, 0))
    for o in ALL[n:]: xf(o, scale=1.25)
    return ALL[n:]


def cebelar():
    n = len(ALL); H.felt_hat("#ecdcb6", "#e8a21c")
    hit = onto(ALL[n])
    for u, z in ((-.62, .22), (-.42, .27), (-.22, .22), (-.02, .27), (.18, .22), (.38, .27), (.58, .22), (-.52, .33), (.28, .33), (-.32, .325)):
        p, q = hit((u * .62, -2, z), (0, 1, 0))
        if p: g = chunk(*limb([(0, 0, -.004), (0, 0, .010)], [.036, .030], 6), "#fffaf0", "matte", .004, .4, 0); g.data.transform(q.to_track_quat("Z", "Y").to_matrix().to_4x4()); xf(g, tuple(p))
    for o in bee(): xf(o, rot=(0, -12, 150)); xf(o, (.60, -.20, .50))
    wear(n)


def polhovka():
    n = len(ALL); fur([(.535, -.03), (.535, .14), (.48, .32), (.33, .45)], "#8a7663", "#4a3b30", tips=.075, seed=3)
    P = [(.44, .22, .10), (.60, .20, -.02), (.655, .16, -.22), (.66, .12, -.42), (.635, .10, -.60)]
    chunk(*limb(P, [.05, .095, .115, .095, .012], 7), lambda c, nn: rgb("#a18b75") if c[2] > -.3 else rgb("#6a584a"), "matte", .012, .3, .2, 25); wear(n, (-8, -4, 2))


def brk():
    n = len(ALL); c = "#33203f"
    chunk(*loft([crown(.480, -.04), crown(.475, .14), crown(.440, .42, .08), crown(.415, .66, .20, .09), crown(.32, .70, .24, .09), crown(.16, .60, .2, .05)]), c, "leather", .016, .55, .30, 32)
    chunk(*loft([brim(0, .03, .66, (.34, .42), .12), brim(.55, .028, .66, (.34, .42), .12), brim(1, .022, .66, (.34, .42), .12), brim(1, -.026, .66, (.34, .42), .12), brim(.55, -.03, .66, (.34, .42), .12), brim(0, -.03, .66, (.34, .42), .12)], closed=True), c, "leather", .014, .7, .30, 35)
    chunk(*loft([band(.45, .035), band(.508, .035), band(.496, .170), band(.45, .170)], closed=True), "#a3224c", "matte", .012, .45, .3, 40)
    for o in tile("Č", .21, .04): xf(o, rot=(0, 12, 22)); xf(o, (.19, -.475, .15))
    chunk(*loft([band(.48, -.10), band(.48, .0)]), c, "matte", 0, 0, 0); wear(n)


def krona():
    n = len(ALL); m = 30; r = lambda i, R, z: (math.cos(TAU * (i + 7.5) / m) * R, math.sin(TAU * (i + 7.5) / m) * R * .93, z); up = [.20, .34, .52, .34, .20, .16]
    out, inn = [[r(i, R, z if z is not None else up[(i + 5) % 6]) for i in range(m)] for R, z in ((.500, .0), (.530, None))], [[r(i, R, z if z is not None else up[(i + 5) % 6]) for i in range(m)] for R, z in ((.485, None), (.455, .0))]
    chunk(*loft(out + inn, closed=True), "#ffbe2b", "metal", .008, .6, .30, 40)
    for i in range(m):
        if (i + 5) % 6 == 2: p = r(i, .512, .57); chunk(*loft([[(p[0] + math.cos(a) * q, p[1] + math.sin(a) * q, p[2] + z) for a in (0, TAU / 4, TAU / 2, 3 * TAU / 4)] for q, z in ((.006, -.062), (.050, 0), (.006, .062))]), "#fff0b8", "silk", 0, 0, .3)
    ring = lambda R, z: [r(i, R, z) for i in range(m)]
    chunk(*loft([ring(.46, -.03), ring(.522, -.03), ring(.530, .10), ring(.46, .10)], closed=True), "#c92a3a", "silk", .010, .5, .3, 50)
    for o in tile("Ž", .24, .05): xf(o, (0, -.515, .06))
    wear(n, (-7, -4, 0)); [xf(o, (0, 0, -.05)) for o in ALL[n:]]


def kurent():
    n = len(ALL); fur([(.535, -.04), (.55, .14), (.52, .30), (.43, .46), (.29, .58)], "#f3ecdc", "#b9ab94", tips=.12, n=15, seed=8)
    for s in (-1, 1):
        P = [(s * .42, .02, .32), (s * .60, .02, .40), (s * .70, .01, .54), (s * .69, -.01, .68), (s * .60, -.03, .80)]
        for a, b, c in ((0, 2, "#d9c08c"), (2, 4, "#a9875a")): chunk(*limb(P[a:b + 1], [.105, .098, .082, .058, .012][a:b + 1], 7), c, "leather", .010, .45, .2, 22)
        for i, (c, dx, dz) in enumerate((("#e23b3b", .0, -.40), ("#ffc93c", .05, -.46), ("#2f9c63", .10, -.38), ("#3478d4", .14, -.44))):
            w = .034; x = s * (.45 + dx); y = -.20 + .06 * i; z0 = .06; mid = (z0 + dz) / 2
            V = [(x - w, y, z0), (x + w, y, z0), (x + w + s * .03, y - .05, mid), (x - w + s * .03, y - .05, mid), (x + w + s * .05, y - .01, dz), (x + s * .05, y - .01, dz + .055), (x - w + s * .05, y - .01, dz)]; chunk(*_thick(V, [(0, 1, 2, 3), (3, 2, 4, 5, 6)], .012), c, "matte", 0, 0, .15)
    wear(n, (-8, -3, 0))


def _thick(V, F, d):
    m = len(V); W = list(V) + [(x, y + d, z) for x, y, z in V]; e = {}
    for f in F:
        for a, b in zip(f, f[1:] + f[:1]): e[(a, b)] = 1
    return W, list(F) + [tuple(m + i for i in f[::-1]) for f in F] + [(b, a, a + m, b + m) for a, b in e if (b, a) not in e]


def novice():
    n = len(ALL); P = "#efe9da"
    # folded boat: two walls that meet in the ridge, a cuff around the edge
    for s in (-1, 1): chunk([(-.78, 0, .04), (.78, 0, .04), (.42, s * .42, .03), (-.42, s * .42, .03), (0, s * .02, .74), (-.60, 0, .20), (.60, 0, .20)], [(3, 2, 4), (2, 1, 6, 4), (0, 3, 4, 5), (0, 1, 2, 3), (5, 4, 6, 1, 0)], lambda c, nn: A(rgb(P)) * (.86 if c[0] > .15 else 1), "matte", .008, .4, .16, 25)
    for s in (-1, 1): chunk(*_thick([(-.84, s * .0, .02), (-.43, s * .45, -.03), (.43, s * .45, -.03), (.84, 0, .02), (.76, 0, .20), (.40, s * .40, .17), (-.40, s * .40, .17), (-.76, 0, .20)], [(0, 1, 6, 7), (1, 2, 5, 6), (2, 3, 4, 5)], .018 * s), "#fbf6ea", "matte", .006, .4, .14, 25)
    x = -.285
    for ch, w in zip("NOVICE", (.105, .11, .10, .055, .10, .10)): o = letter(ch, .135, .008); xf(o, rot=(-14, 0, 0)); xf(o, (x + w / 2, -.452, .070)); x += w + .008
    f = onto(ALL[n])
    for x0, x1, zs in ((-.17, -.03, (.27, .315, .36, .405)), (.03, .17, (.27, .315, .36, .405))):
        for z in zs:
            a, b, c, d = (f((u, -2, v), (0, 1, 0))[0] for u, v in ((x0, z), (x1, z), (x1, z + .016), (x0, z + .016)))
            if a and b and c and d: chunk([tuple(q + Vector((0, -.004, .001))) for q in (a, b, c, d)], [(0, 1, 2, 3)], "#8a8496", "matte", 0, 0, 0)
    chunk(*loft([band(.47, -.10), band(.47, .02)]), "#cfc7b6", "matte", 0, 0, 0); wear(n, (-10, -4, 2))


# -------------------------------------------------------------- moustaches
def curled(s, B, col, m="matte", hi=.42):
    """like half_moustache, but the sections stay square to the path so that the ends can curl in"""
    R = []; P = [A((x, z)) for x, z, _, _ in B]
    for i, (x, z, h, d) in enumerate(B):
        t = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; t = t / np.linalg.norm(t); nx, nz = (-t[1], t[0]) if i else (0, 1); y = -.455 + .24 * max(0, x - .30) ** 1.2
        R.append([(s * (x + nx * h * k), y - d * e, MZ + z + nz * h * k) for k, e in ((1, -.35), (.72, .60), (.05, 1), (-.80, .62), (-1, -.35))])
    return chunk(*loft(R), col, m, .010, hi, .25, 22)


def zavihani():
    for s in (-1, 1): curled(s, [(.0, .03, .060, .13), (.15, -.01, .085, .17), (.33, -.075, .085, .15), (.50, -.055, .070, .12), (.61, .06, .058, .10), (.615, .20, .050, .09), (.53, .285, .042, .08), (.44, .25, .034, .07), (.445, .165, .010, .04)], "#c96a2c")


def mroz():
    r = random.Random(5)
    for s in (-1, 1):
        half_moustache(s, [(.0, .05, .070, .15), (.14, .035, .115, .20), (.32, -.03, .130, .18), (.46, -.13, .120, .13), (.535, -.27, .050, .07)], "#9b8a7a")
        for i, x in enumerate((.05, .13, .22, .31, .40, .48)):
            y = -.60 + .10 * (x > .3) + .06 * (x > .42); z = MZ - .055 - .10 * x - .11 * max(0, x - .25) * 3; L = .13 + r.uniform(-.02, .05)
            chunk(*limb([(s * x, y + .03, z + .05), (s * (x + .012), y, z - L * .5), (s * (x + .03), y + .03, z - L)], [.062, .046, .006], 5), lambda c, nn: rgb("#8a7a6b" if i % 2 else "#a39281"), "matte", .006, .35, .3, 25)


def crni():
    for s in (-1, 1): curled(s, [(.0, .035, .070, .14), (.15, .005, .110, .19), (.36, -.085, .105, .17), (.55, -.055, .085, .13), (.68, .09, .066, .11), (.68, .27, .055, .10), (.58, .365, .042, .09), (.47, .345, .010, .05)], "#33203f", "leather", .6)


def strela():
    P = [(0, .055), (.16, .085), (.20, .045), (.36, .085), (.40, .045), (.665, .215), (.47, -.075), (.43, -.03), (.27, -.125), (.23, -.065), (.05, -.10), (0, -.055)]
    for s in (-1, 1):
        def y(x): return -.555 + .30 * max(0, x - .12) ** 1.2
        m = len(P); V = [(s * x, y(x), MZ + z) for x, z in P] + [(s * x, y(x) + .13, MZ + z) for x, z in P]; F = [(0, 1, 2, 10, 11), (2, 3, 4, 8, 9, 10), (4, 5, 6, 7, 8)]; b = [tuple(m + i for i in f[::-1]) for f in F]
        chunk(V, F + b + [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)], lambda c, nn: rgb("#ffd23a") if c[2] > MZ else rgb("#f0a318"), "metal", .012, .7, .12, 30)


# ------------------------------------------------------------------ scarves
def dotted(o, pts, make_dot):
    hit = onto(o)
    for x, z in pts:
        p, n = hit((x, -3, z), (0, 1, 0))
        if p and n.y < -.3:
            k = len(ALL); make_dot(); q = n.to_track_quat("-Y", "Z").to_matrix().to_4x4()
            for g in ALL[k:]: g.data.transform(q); xf(g, tuple(p))


def pikasta():
    n = len(ALL); k = neckerchief("#2f63b8"); d = lambda: chunk(*limb([(0, .008, 0), (0, -.007, 0)], [.021, .019], 6, up=(0, 0, 1)), "#fffaf0", "matte", 0, 0, 0)
    dotted(k, [(-.16, 1.03), (-.08, .96), (.02, 1.01), (.10, .95), (.17, 1.03), (-.05, .875), (.06, .87), (.02, .805), (-.12, .985), (.0, .93)], d)
    dotted(ALL[n], [(x, 1.10 + .02 * (i % 2)) for i, x in enumerate((-.26, -.17, -.08, .02, .11, .20, .28))], d)


def lipa():
    k = neckerchief("#2f8a4e")
    def leaf():
        P = [(0, -.115), (.055, -.065), (.105, -.01), (.10, .055), (.055, .085), (.012, .060), (0, .045), (-.012, .060), (-.055, .085), (-.10, .055), (-.105, -.01), (-.055, -.065)]
        chunk(*slab(P, .022), "#b9dc4a", "matte", .006, .5, .2); q = lambda a, b, w: chunk(*limb([(a[0], -.014, a[1]), (b[0], -.014, b[1])], [w, w * .5], 4), "#5f8f2a", "matte", 0, 0, 0)
        q((0, .11), (0, -.09), .008); [q((0, z), (s * .065, z + .045), .006) for s in (-1, 1) for z in (.01, -.035)]
    dotted(k, [(.01, .925)], leaf)


def metulj():
    neck_ring("#6d2fa8", "silk"); y = -.45
    for s in (-1, 1): chunk(*loft([[(s * x, y - d, RR - .085 + z) for z, d in ((-h, .0), (-h * .55, .05 * k), (0, .075 * k), (h * .55, .05 * k), (h, .0))] + [(s * x, y + .07, RR - .085 + z) for z in (h, -h)] for x, h, k in ((.035, .060, .6), (.15, .105, 1), (.285, .150, .9))]), "#8a3fce", "silk", .010, .5, .3, 25)
    chunk(*loft([cham(.062, .055, .05, RR - .085 + z, .02) for z in (-.066, .066)]), "#a862e4", "silk", .010, .5, .3); xf(ALL[-1], (0, y - .055, 0))


def zlata():
    k = neckerchief("#e09a14", "silk")
    def star(R):
        def f(): r = lambda i: R if i % 2 == 0 else R * .45; chunk(*slab([(r(i) * math.sin(TAU * i / 10), r(i) * math.cos(TAU * i / 10)) for i in range(10)], .016), "#fff3c0", "matte", 0, 0, 0)
        return f
    dotted(k, [(.02, .925)], star(.058)); dotted(k, [(-.13, 1.0), (.14, 1.005), (.025, .815)], star(.030))


WEAR = dict(hat=(slamnik, cebelar, polhovka, brk, krona, kurent, novice), moustache=(zavihani, mroz, crni, strela), scarf=(pikasta, lipa, metulj, zlata))
AT = dict(hat=(0, .01, HAT), moustache=(0, -.40, MZ), scarf=(0, 0, RR))

if __name__ == "__main__":
    start(7); body = [group("head", head), group("torso", torso)]
    G = [group(f"{k}_{f.__name__}", f, AT[k]) for k, fs in WEAR.items() for f in fs]
    bake([([g.name], ["head"] if g.name[0] != "s" else ["head", "torso"]) for g in G]); finish(G, sys.argv[1])
