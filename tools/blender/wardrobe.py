"""Everything the cowboy can wear.  python wardrobe.py out.glb
Same origins as his own hat, moustache and scarf, so the game only swaps nodes.
Weapons for the hand turn with armLoL, whose mesh gives way to `fist`; those on a belt hang on the torso."""
from hangman import *
import hangman as H
import carved as K


U = RR - 1.10                                               # heights on the chest are written for a scarf at 1.10


def letter(*a, **k):
    old = K.LEVEL; K.LEVEL = 0                              # letters stay crisp
    try: return K.letter(*a, **k)
    finally: K.LEVEL = old


def chunk(V, F, col, m="matte", bev=.014, hi=.32, grad=.42, ang=38, shade=False, levels=None, edge=0, fold=28, soft=None):
    """like carved.chunk, with two differences. Painted areas belong to the carved faces, so their borders run along
    edge loops. `soft` as in hangman.carve. With `edge` the planes stay flat and get a small rounded bevel instead: paper, plates, tiles, stars."""
    o = make(V, F, smooth_shade=False); b = bmesh.new(); b.from_mesh(o.data); bpy.data.objects.remove(o); paintf = callable(col); b.normal_update()
    src = b.faces.layers.int.new("src"); C = []; new = set()
    for i, f in enumerate(b.faces):
        f[src] = i
        if paintf: C.append(A(rgb(col(A(f.calc_center_median()), A(f.normal)))))
    if edge:
        E = [e for e in b.edges if len(e.link_faces) == 2 and math.degrees(e.calc_face_angle(0)) > fold]
        q = bmesh.ops.bevel(b, geom=E, offset=edge, offset_type="OFFSET", segments=2, profile=.5, affect="EDGES", clamp_overlap=True); new = set(q["faces"]); levels = 0
    b.verts.index_update(); V = [tuple(v.co) for v in b.verts]; F = [tuple(v.index for v in f.verts) for f in b.faces]; S = [f[src] for f in b.faces]; N = [f in new for f in b.faces]; b.free()
    L = K.LEVEL if levels is None else levels
    if max(np.ptp(A(V), axis=0)) < .06: L = min(L, 1)
    if paintf: it = iter([C[i] for i, f in zip(S, F) for _ in range(len(f) * 4 ** (L - 1) if L else 1)]); c = lambda *_: next(it)
    flow = K.flow
    if soft: K.flow = lambda o, levels: flow(o, levels, soft, .75)
    try: o = K.chunk(V, F, c if paintf else col, m, 0 if edge else bev, hi, grad, levels=L)
    finally: K.flow = flow
    if edge:
        me = o.data; at = me.color_attributes["Col"].data
        if len(me.polygons) == len(N):
            for f, w in zip(me.polygons, N):
                if w:
                    for l in f.loop_indices: x = at[l].color; at[l].color = [y + (min(y * 1.9 + .05, 1) - y) * hi for y in x[:3]] + [1]
        modify(o, "WEIGHTED_NORMAL", keep_sharp=True, weight=80)
    return o


def solid(V, F, thick, *a, **k):
    v = make(V, F, smooth_shade=False); modify(v, "SOLIDIFY", thickness=thick, offset=-1)
    vv = [tuple(x.co) for x in v.data.vertices]; ff = [tuple(p.vertices) for p in v.data.polygons]; bpy.data.objects.remove(v)
    return chunk(vv, ff, *a, **k)


def tile(ch, size=.2, thick=.05, col="#fff6dc"):
    h = size / 2; n = len(ALL)
    chunk(*slab([(-h * .86, -h), (h * .86, -h), (h * .86, h), (-h * .86, h)], thick), col, "matte", hi=.5, grad=.22, edge=size * .06)
    xf(letter(ch, size * .92, .012), (0, -thick / 2 - .003, 0))
    return ALL[n:]


def flowed(V, F, levels=2):
    """only the flowing surface, for a pattern that is cut into it afterwards"""
    o = make(V, F, smooth_shade=False); K.flow(o, levels)
    out = [tuple(v.co) for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]; bpy.data.objects.remove(o)
    return out


def curve(P, k=4): return [tuple(p) for p in catmull(P, k)]


def lumps(o, amt, scale, seed=0):
    displace(o, amt, scale, 2, seed)


def fur(rings, col, dark, m_="matte", tips=.07, n=18, seed=1):
    """dome with a jagged lower edge in overlapping rows"""
    r = random.Random(seed)
    for (rad, z), (rad2, z2) in zip(rings, rings[1:]):
        for k in (0, 1):                                    # two staggered rows of pointed tufts
            V = []; q = .014 * k; st = TAU / n; m = 4; M = n * m; up = [0, .40, .74, 1]    # one skirt per row: grooves between the tufts, each ends in a tip
            tip = [(r.uniform(.75, 1.3) * (1 + .4 * k), r.uniform(-.7, .7)) for _ in range(n)]
            for v in up:
                for c in range(M):
                    L, t = tip[c // m]; j = c % m; u = 1 - abs(j / 2 - 1); a = st * ((c + t * u * v) / m + .5 * k); zt = z - tips * L * (u ** .85 - .12)
                    h = z2 + (zt - z2) * v; R = rad + .035 * smooth(z, z - tips, h) + q if h < z else rad + q + (rad2 - rad - q) * (h - z) / (z2 - z)
                    R += .022 * math.sin(math.pi * min(u, 1) / 2) * min(1, .35 + v) - .035 * (v == 0); V.append((math.cos(a) * R, math.sin(a) * R * .93, h))
            F = [(j * M + c, j * M + (c + 1) % M, (j + 1) * M + (c + 1) % M, (j + 1) * M + c) for j in range(len(up) - 1) for c in range(M)]
            B = len(V); V += [(x * (1 - .022 / rad), y * (1 - .022 / rad), h + .004) for x, y, h in V[-M:]]
            F += [(B - M + c, B - M + (c + 1) % M, B + (c + 1) % M, B + c) for c in range(M)] + [(B + c, B + (c + 1) % M, (c + 1) % M, c) for c in range(M)]
            tone = r.uniform(.93, 1.05); chunk(V, F, lambda c, nn, t=tone, k=k: A(rgb(col)) * t * (1 if int(((math.atan2(c[1] / .93, c[0]) - .5 * k * st) % TAU) / st) % 3 else .88), m_, .01, .22, .25, levels=0)
    top = rings[-1]; chunk(*loft([band(top[0] * 1.02, top[1] - .02), band(top[0] * .62, top[1] + .06), band(top[0] * .2, top[1] + .085)]), col, m_, .01, .3, 0, 20)
    chunk(*loft([band(rings[0][0] - .015, rings[0][1] - .02), band(rings[1][0] - .02, rings[1][1]), band(top[0] - .02, top[1] - .01)]), dark, m_, 0, 0, .2)


def roomy(n, out, top=.42):
    """the front of a low hat bulges a little, so that raised eyebrows stay under it"""
    for o in ALL[n:]:
        for v in o.data.vertices:
            x, y, z = v.co
            v.co.y -= out * smooth(.10, -.30, y) * smooth(.52, .30, abs(x)) * smooth(top, .12, z)


# -------------------------------------------------------------------- hats
def slamnik():
    n = len(ALL); c = "#e3ad3f"; r = random.Random(4)
    chunk(*loft([crown(.500, -.04), crown(.505, .10), crown(.470, .33, .05), crown(.430, .40, .05), crown(.28, .43, .05)]), c, "matte", .016, .45, .30, 30)
    cut = [r.uniform(.955, 1.05) for _ in RING]
    def b(k, dz): return [(x * (1 + (u - 1) * k), y * (1 + (u - 1) * k), z) for (x, y, z), u in zip(brim(k, dz, .70, (.10, .15), .05), cut)]
    chunk(*loft([b(0, .03), b(.55, .034), b(1.0, .030), b(1.0, -.030), b(.55, -.030), b(0, -.03)], closed=True), c, "matte", .012, .5, .30, 32)
    on, m = [onto(o) for o in ALL[n:]], 42                    # plaited rows, laid onto the finished surface
    def row(P, Q):
        if all(P + Q): chunk([tuple(v) for v in P + Q], [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)], "#a9742a", "matte", 0, 0, 0, levels=0)
    def cast(h, p, d): p, q = h(p, d); return p and p + q * .004
    ring = [(math.cos(TAU * i / m), math.sin(TAU * i / m)) for i in range(m)]
    for q in (.30, .58, .84): row(*([cast(on[1], (x * (.5 + .62 * q + d), y * (.46 + .52 * q + d), 2), (0, 0, -1)) for x, y in ring] for d in (0, .017)))
    for z in (.19, .26, .33): row(*([cast(on[0], (x * 2, y * 2, z + d), (-x, -y, 0)) for x, y in ring] for d in (0, .013)))
    for i in (1, 4, 6, 8, 11, 12):                           # loose straws
        a = RING[i] + .1; q = b(1, .0)[i]; chunk(*limb([(q[0] * .93, q[1] * .93, q[2]), (q[0] * 1.10, q[1] * 1.10, q[2] + .035)], [.014, .004], 4), "#f2cc68", "matte", 0, 0, 0)
    chunk(*loft([band(.45, .035), band(.532, .035), band(.516, .140), band(.45, .140)], closed=True), "#2f8a4e", "matte", .012, .45, .3, 40); sweatband(.520, -.09, "#a9742a")
    wear(n, (-10, -4, 3))


def bee():
    n = len(ALL)
    for z, r, c in ((-.115, .030, "#2a1a14"), (-.075, .066, "#ffc22e"), (-.03, .078, "#2a1a14"), (.015, .080, "#ffc22e"), (.06, .072, "#2a1a14")): chunk(*limb([(z - .024, 0, 0), (z + .024, 0, 0)], [r * .94, r], 14, up=(0, 0, 1)), c, "matte", hi=.4, grad=.2, edge=.007)
    chunk(*limb([(.085, 0, .005), (.125, 0, .008), (.155, 0, .006)], [.055, .066, .035], 8, up=(0, 0, 1)), "#2a1a14", "matte", .006, .4, .1)
    for s in (-1, 1): chunk(*limb([(.135, s * .033, .03), (.15, s * .040, .034)], [.017, .012], 6, up=(0, 0, 1)), "#ffffff", "eye", 0, 0, 0); chunk(*slab([(0, 0), (.055, .06), (.05, .15), (-.02, .185), (-.075, .13), (-.055, .04)], .020), "#d7efff", "silk", .003, .6, .1); xf(ALL[-1], (-.01, s * .015, .06), (s * -24, -14 + s * 10, 0))
    for o in ALL[n:]: xf(o, scale=1.25)
    return ALL[n:]


def cebelar():
    n = len(ALL); H.felt_hat("#ecdcb6", "#e8a21c")
    hit = onto(ALL[n])
    for u, z in ((-.62, .22), (-.42, .27), (-.22, .22), (-.02, .27), (.18, .22), (.38, .27), (.58, .22), (-.52, .33), (.28, .33), (-.32, .325)):
        p, q = hit((u * .62, -2, z), (0, 1, 0))
        if p: g = chunk(*limb([(0, 0, -.004), (0, 0, .010)], [.036, .030], 6), "#fffaf0", "matte", hi=.4, grad=0, edge=.005); g.data.transform(q.to_track_quat("Z", "Y").to_matrix().to_4x4()); xf(g, tuple(p))
    for o in bee(): xf(o, rot=(0, -12, 150)); xf(o, (.60, -.20, .50))
    wear(n)


def polhovka():
    n = len(ALL); fur([(.535, -.03), (.535, .14), (.48, .32), (.33, .45)], "#8a7663", "#4a3b30", tips=.075, seed=3); roomy(n, .07)
    P = [(.44, .22, .10), (.60, .20, -.02), (.655, .16, -.22), (.66, .12, -.42), (.635, .10, -.60)]
    chunk(*limb(P, [.05, .095, .115, .095, .012], 7), lambda c, nn: rgb("#a18b75") if c[2] > -.3 else rgb("#6a584a"), "matte", .012, .3, .2, 25); wear(n, (-8, -4, 2))


def brk():
    n = len(ALL); c = "#33203f"
    chunk(*loft([crown(.480, -.04), crown(.475, .14), crown(.440, .42, .08), crown(.415, .66, .20, .09), crown(.32, .70, .24, .09), crown(.16, .60, .2, .05)]), c, "leather", .016, .55, .30, 32)
    chunk(*loft([brim(0, .03, .66, (.34, .42), .12), brim(.55, .028, .66, (.34, .42), .12), brim(1, .022, .66, (.34, .42), .12), brim(1, -.026, .66, (.34, .42), .12), brim(.55, -.03, .66, (.34, .42), .12), brim(0, -.03, .66, (.34, .42), .12)], closed=True), c, "leather", .014, .7, .30, 35)
    chunk(*loft([band(.45, .035), band(.508, .035), band(.496, .170), band(.45, .170)], closed=True), "#a3224c", "matte", .012, .45, .3, 40)
    for o in tile("G", .21, .04): xf(o, rot=(0, 12, 22)); xf(o, (.19, -.475, .15))
    sweatband(.505, col="#24152e"); wear(n)


def krona():
    n = len(ALL); m = 30; r = lambda i, R, z: (math.cos(TAU * (i + 7.5) / m) * R, math.sin(TAU * (i + 7.5) / m) * R * .93, z); up = [.20, .34, .52, .34, .20, .16]
    out, inn = [[r(i, R, z if z is not None else up[(i + 5) % 6]) for i in range(m)] for R, z in ((.500, .0), (.530, None))], [[r(i, R, z if z is not None else up[(i + 5) % 6]) for i in range(m)] for R, z in ((.485, None), (.455, .0))]
    chunk(*loft(out + inn, closed=True), "#ffbe2b", "metal", .008, .6, .30, 40)
    for i in range(m):
        if (i + 5) % 6 == 2: p = r(i, .512, .57); chunk(*loft([[(p[0] + math.cos(a) * q, p[1] + math.sin(a) * q, p[2] + z) for a in (0, TAU / 4, TAU / 2, 3 * TAU / 4)] for q, z in ((.006, -.062), (.050, 0), (.006, .062))]), "#fff0b8", "silk", hi=.5, grad=.3, edge=.009)
    ring = lambda R, z: [r(i, R, z) for i in range(m)]
    chunk(*loft([ring(.46, -.03), ring(.522, -.03), ring(.530, .10), ring(.46, .10)], closed=True), "#c92a3a", "silk", .010, .5, .3, 50)
    for o in tile("Ž", .24, .05): xf(o, (0, -.515, .06))
    wear(n, (-7, -4, 0)); [xf(o, (0, 0, -.05)) for o in ALL[n:]]


def kurent():
    n = len(ALL); fur([(.535, -.04), (.55, .14), (.52, .30), (.43, .46), (.29, .58)], "#f3ecdc", "#b9ab94", tips=.12, n=15, seed=8); roomy(n, .11)
    for s in (-1, 1):
        P = [(s * .42, .02, .32), (s * .60, .02, .40), (s * .70, .01, .54), (s * .69, -.01, .68), (s * .60, -.03, .80)]
        chunk(*limb(P, [.105, .098, .082, .058, .012], 7), lambda c, nn: rgb("#d9c08c") if c[2] < .55 else rgb("#a9875a"), "leather", .010, .45, .2, 22)
        for i, (c, dx, dz) in enumerate((("#e23b3b", .0, -.40), ("#ffc93c", .05, -.46), ("#2f9c63", .10, -.38), ("#3478d4", .14, -.44))):
            w = .034; x = s * (.45 + dx); y = -.20 + .06 * i; z0 = .06; mid = (z0 + dz) / 2
            V = [(x - w, y, z0), (x + w, y, z0), (x + w + s * .03, y - .05, mid), (x - w + s * .03, y - .05, mid), (x + w + s * .05, y - .01, dz), (x + s * .05, y - .01, dz + .055), (x - w + s * .05, y - .01, dz)]; chunk(*_thick(V, [(0, 1, 2, 3), (3, 2, 4, 5, 6)], .012), c, "matte", hi=.2, grad=.15, edge=.003)
    wear(n, (-8, -3, 0))


def _thick(V, F, d):
    m = len(V); W = list(V) + [(x, y + d, z) for x, y, z in V]; e = {}
    for f in F:
        for a, b in zip(f, f[1:] + f[:1]): e[(a, b)] = 1
    return W, list(F) + [tuple(m + i for i in f[::-1]) for f in F] + [(b, a, a + m, b + m) for a, b in e if (b, a) not in e]


def novice():
    n = len(ALL); P = "#efe9da"
    # folded boat: two walls that meet in the ridge, a cuff around the edge
    for s in (-1, 1): chunk([(-.78, 0, .04), (.78, 0, .04), (.42, s * .42, .03), (-.42, s * .42, .03), (0, s * .02, .74), (-.60, 0, .20), (.60, 0, .20)], [(3, 2, 4), (2, 1, 6, 4), (0, 3, 4, 5), (0, 1, 2, 3), (5, 4, 6, 1, 0)], lambda c, nn: A(rgb(P)) * (.86 if c[0] > .15 else 1), "matte", hi=.4, grad=.16, edge=.009, fold=15)
    for s in (-1, 1): chunk(*_thick([(-.84, s * .0, .02), (-.43, s * .436, -.03), (.43, s * .436, -.03), (.84, 0, .02), (.76, 0, .20), (.40, s * .386, .17), (-.40, s * .386, .17), (-.76, 0, .20)], [(0, 1, 6, 7), (1, 2, 5, 6), (2, 3, 4, 5)], .032 * s), "#fbf6ea", "matte", hi=.4, grad=.14, edge=.007, fold=15)
    W = (("Č", .112), ("A", .128), ("S", .103), ("N", .126), ("I", .058), ("K", .124)); x = -sum(w + .008 for _, w in W) / 2      # title of the paper, on the front of the cuff
    for ch, w in W:
        o = printed(ch, .155); low = min(v.co.z for v in o.data.vertices); xf(o, (0, 0, -.054 - low)); xf(o, rot=(-14, 0, 0)); xf(o, (x + w / 2, -.452, .066)); x += w + .008
    f = onto(ALL[n])
    for x0, x1, zs in ((-.17, -.03, (.27, .315, .36, .405)), (.03, .17, (.27, .315, .36, .405))):
        for z in zs:
            a, b, c, d = (f((u, -2, v), (0, 1, 0))[0] for u, v in ((x0, z), (x1, z), (x1, z + .016), (x0, z + .016)))
            if a and b and c and d: chunk([tuple(q + Vector((0, -.004, .001))) for q in (a, b, c, d)], [(0, 1, 2, 3)], "#8a8496", "matte", 0, 0, 0, levels=0)
    wear(n, (-10, -4, 2)); [xf(o, (0, 0, -.018)) for o in ALL[n:]]


def cuts(V, F, planes):
    """the same surface divided along (point, normal) planes, so that a pattern can follow the faces"""
    o = make(V, F, smooth_shade=False); b = bmesh.new(); b.from_mesh(o.data); bpy.data.objects.remove(o)
    for p, q in planes: bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=p, plane_no=q, dist=1e-5)
    b.verts.index_update(); out = [tuple(v.co) for v in b.verts], [tuple(v.index for v in f.verts) for f in b.faces]; b.free()
    return out


def printed(ch, size, col="#2a1220"):
    """a letter without sides and back, for small tiles and the flag"""
    o = letter(ch, size, .012, col); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[f for f in b.faces if f.normal.y > -.5], context="FACES"); b.to_mesh(o.data); b.free()
    return o


def gon(r, n=8, a=.5, k=1): return [(r * math.cos(TAU * (i + a) / n), r * k * math.sin(TAU * (i + a) / n)) for i in range(n)]
def star5(R, k=.46): return [((R if i % 2 == 0 else R * k) * math.sin(TAU * i / 10), (R if i % 2 == 0 else R * k) * math.cos(TAU * i / 10)) for i in range(10)]


def strojevodja():
    n = len(ALL); m = 24; r = lambda q, z, fr=0: [(math.cos(a) * q, math.sin(a) * q * .95, z + fr * math.sin(a)) for a in (TAU * (i + .5) / m for i in range(m))]
    blue = lambda c: round((math.atan2(c[1], c[0]) + TAU / 4) / TAU * m) % 2 == 0
    chunk(*loft([r(.485, .11), r(.590, .25), r(.640, .39), r(.560, .53, .02), r(.36, .615, .03), r(.07, .645, .03)]), lambda c, nn: rgb("#2f62a8") if blue(c) else rgb("#eef2f8"), "matte", .010, .4, .42, 60)
    chunk(*limb([(0, 0, .63), (0, 0, .665), (0, 0, .685)], [.105, .098, .060], 12, up=(0, 1, 0)), "#2f62a8", "matte", .010, .5, .2)
    chunk(*loft([band(.45 + .02, -.05), band(.520, -.05), band(.512, .15), band(.45 + .02, .15)], caps=False), "#24477e", "matte", .012, .45, .3, 40)
    chunk(*loft([band(.50, .008), band(.539, .008), band(.538, .038), band(.50, .038)], caps=False), "#ffc83d", "matte", 0, 0, .1)
    A = np.radians(np.linspace(-90 - 84, -90 + 84, 8)); k = lambda a: max(0, -math.sin(a)) ** .6          # visor
    V = [(math.cos(a) * .50, math.sin(a) * .47, -.02) for a in A] + [(math.cos(a) * (.50 + .16 * k(a)), math.sin(a) * (.47 + .34 * k(a)), -.03 - .185 * k(a)) for a in A]
    solid(V, [(i, i + 1, 9 + i, 8 + i) for i in range(7)], .035, "#3a2c56", "leather", .012, .7, .1, 20)
    y = -.525                                                # winged wheel
    for s in (-1, 1): chunk(*slab([(s * x, z) for x, z in ((.05, .05), (.31, .115), (.275, .055), (.295, .025), (.235, .0), (.25, -.04), (.05, -.055))], .035), "#ffc22e", "metal", hi=.6, grad=.2, edge=.007); xf(ALL[-1], (0, y + .015, .055), (0, 0, s * 17))
    for q, d, c, w in ((.130, 0, "#ffc22e", "metal"), (.082, .022, "#c92a22", "matte"), (.030, .038, "#ffc22e", "metal")): chunk(*slab(gon(q, 28), .05, y - .02 - d, .055), c, w, hi=.6, grad=.2, edge=.009 if q > .05 else .005)
    for i in range(4): xf(chunk(*slab([(-.080, -.010), (.080, -.010), (.080, .010), (-.080, .010)], .02), "#ffe9a8", "matte", 0, 0, 0, levels=0), (0, y - .062, .055), (0, 45 * i + 22.5, 0))
    roomy(n, .075, .34); wear(n, (-4, -4, 3))


def edelweiss(R=.13):
    k = len(ALL)
    for i in range(7):
        a = TAU * i / 7 - .3; u = R * (1.05 if i % 2 else .88); c, s = math.cos(a), math.sin(a); p = lambda l, w, y: (c * l - s * w, y, s * l + c * w)
        V = [p(.02, 0, .0), p(u * .55, u * .24, .004), p(u, 0, .0), p(u * .55, -u * .24, .004), p(u * .55, 0, -.028)]; chunk(V, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], "#fbf8ee" if i % 2 else "#e4e0d6", "matte", 0, 0, .1)
    for i in range(7): a = TAU * i / 6; q = .034 * (i < 6); chunk(*limb([(q * math.cos(a), -.012, q * math.sin(a)), (q * math.cos(a), -.050, q * math.sin(a))], [.022, .013], 5, up=(0, 0, 1)), "#ffc83d" if i < 6 else "#e8992a", "matte", 0, 0, 0)
    return ALL[k:]


def planinski():
    n = len(ALL); c = "#6f8a3c"; m = 14
    def cr(q, z, dx=0, lean=0): return [(x + dx, y, zz + lean * x) for x, y, zz in crown(q, z)]
    chunk(*loft([cr(.485, -.04), cr(.480, .15), cr(.445, .38, -.02, -.10), cr(.365, .57, -.05, -.26), cr(.215, .68, -.12, -.22), cr(.06, .665, -.12)]), c, "matte", .016, .42, .38, 30)
    e = (.50, (.17, .28), .15); b = lambda k, dz: brim(k, dz, *e)
    chunk(*loft([b(0, .03), b(.55, .028), b(1, .022), b(1, -.026), b(.55, -.03), b(0, -.03)], closed=True), c, "matte", .014, .55, .3, 32)
    chunk(*loft([band(.45 + .02, .035), band(.512, .035), band(.498, .150), band(.45 + .02, .150)], caps=False), "#7a2f2a", "matte", .010, .45, .3, 40)
    q = 32; R = []                                           # twisted cord, the colours follow the twist
    for i in range(q): R.append([(math.cos(TAU * (i + .8 * math.sin(t)) / q) * (.522 + .024 * math.cos(t)), math.sin(TAU * (i + .8 * math.sin(t)) / q) * (.522 + .024 * math.cos(t)) * .93, .062 + .027 * math.sin(t)) for t in (TAU * j / 4 for j in range(4))])
    V, F = loft(R, closed=True); ids = {}
    for j, f in enumerate(F): ids[tuple(np.round(np.mean([V[i] for i in f], 0), 4))] = j // 4
    chunk(V, F, lambda cc, nn: rgb("#c92a22" if ids[min(ids, key=lambda k: (k[0] - cc[0]) ** 2 + (k[1] - cc[1]) ** 2 + (k[2] - cc[2]) ** 2)] % 2 else "#f7ead0"), "matte", 0, 0, .1)
    f = len(ALL); S = [(0, 0), (.0, .20), (.020, .42), (.080, .62), (.215, .87)]       # feather: two halves that meet in the shaft, the right one ragged
    for s, E in ((-1, [(-.012, .02), (-.075, .15), (-.115, .32), (-.110, .50), (-.045, .68)]), (1, [(.012, .02), (.075, .16), (.115, .31), (.070, .325), (.140, .47), (.095, .490), (.175, .62), (.135, .635), (.222, .74)])):
        E = curve(E, 3) if s < 0 else E; T = curve(S, 3)[3:]; P = [(x, -.018, z) for x, z in T[:-1]] + [(S[-1][0], 0, S[-1][1])] + [(x, .022, z) for x, z in E[::-1]]
        chunk(*cuts(*_thick(P, [tuple(range(len(P)))], .026), [((0, 0, .635), (-.35, 0, 1))]), lambda cc, nn, s=s: A(rgb("#fff1d2" if cc[2] - .35 * cc[0] > .635 else "#e8543a")) * (1 if s < 0 else .80), "matte", hi=.4, grad=.15, edge=.005, fold=50)
    chunk(*limb([(x, -.022, z) for x, z in [(-.005, -.08)] + S[:4]], [.013, .013, .012, .010, .004], 4), "#7a2350", "matte", 0, 0, 0)
    for o in ALL[f:]: xf(o, rot=(-4, 6, 26), scale=1.05); xf(o, (.37, -.385, .16))
    for o in edelweiss(.175): xf(o, rot=(-10, 0, 34)); xf(o, (.325, -.465, .165))
    sweatband(.505, col="#3f5022"); wear(n, (-9, -5, 3))


def cilinder():
    n = len(ALL); c = "#1f7f55"
    chunk(*loft([band(.435, -.04), band(.440, .10), band(.455, .50), band(.500, .80), band(.455, .805), band(.415, .74), band(.05, .72)]), lambda cc, nn: rgb("#15573c") if nn[2] > .3 and cc[2] < .78 else rgb(c), "leather", .016, .55, .34, 30)
    b = lambda k, dz: brim(k, dz, .56, (.27, .33), .15)
    chunk(*loft([b(0, .03), b(.55, .028), b(1, .024), b(1, -.030), b(.55, -.032), b(0, -.03)], closed=True), c, "leather", .014, .65, .30, 32)
    chunk(*loft([band(.40 + .02, .035), band(.462, .035), band(.468, .200), band(.40 + .02, .200)], caps=False), "#4f2d6b", "silk", .010, .45, .3, 40)
    chunk(*loft([band(.40 + .02, .215), band(.478, .215), band(.484, .325), band(.40 + .02, .325)], caps=False), "#6b3f26", "leather", .010, .45, .2, 40)
    chunk(*slab([(-.05, -.030), (.05, -.030), (.05, .030), (-.05, .030)], .05, -.485, .27), "#e2a32c", "metal", hi=.5, grad=.2, edge=.008)
    for s in (-1, 1):
        k = len(ALL); g = lambda q, y: [(x, y, z) for x, z in gon(q)]
        chunk(*loft([g(.170, .07), g(.170, -.035), g(.150, -.062), g(.112, -.062), g(.108, -.020)], caps=False), "#e2a32c", "metal", .010, .6, .25, 48); chunk(*loft([g(.112, -.026), g(.055, -.052)]), "#7fdcd6", "eye", 0, 0, .35)
        chunk([(-.062, -.058, .010), (-.030, -.058, .052), (.0, -.058, .058), (-.045, -.058, -.012)], [(0, 1, 2, 3)], "#ffffff", "glow", 0, 0, 0, levels=0)
        for i in range(0, 8, 2): x, z = gon(.131, 8, 0)[i]; chunk([(x + a, -.064, z + b) for a, b in gon(.013, 10)], [tuple(range(10))], "#4a2a16", "matte", 0, 0, 0, levels=0)
        for o in ALL[k:]: xf(o, rot=(0, 0, s * 19)); xf(o, (s * .178, -.475, .27))
    sweatband(.500, col="#123f2c"); wear(n, (-10, -4, 3))


# -------------------------------------------------------------- moustaches
def curled(s, B, col, m="matte", hi=.42, sub=2, hair=True):
    """like half_moustache, but the sections stay square to the path so that the ends can curl in"""
    B = catmull(B, sub); R = []; P = [A((x, z)) for x, z, _, _ in B]
    for i, (x, z, h, d) in enumerate(B):
        t = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; t = t / np.linalg.norm(t); nx, nz = (-t[1], t[0]) if i else (0, 1); y = -.455 + .24 * max(0, x - .30) ** 1.2
        R.append([(s * (x + nx * h * k), y - d * e, MZ + z + nz * h * k) for k, e in (H.HAIRS if hair else ((1, -.35), (.72, .60), (.05, 1), (-.80, .62), (-1, -.35)))])
    if hair: return chunk(*loft(R), col, m, .010, hi, .25, 22, levels=1)
    return chunk(*loft(R), col, m, .010, hi, .25, 22, soft=(18, 55))


def zavihani():
    for s in (-1, 1): curled(s, [(.0, .03, .060, .13), (.15, -.01, .085, .17), (.33, -.075, .085, .15), (.50, -.055, .070, .12), (.61, .06, .058, .10), (.615, .20, .050, .09), (.53, .285, .042, .08), (.44, .25, .034, .07), (.445, .165, .010, .04)], "#c96a2c")


def mroz():
    r = random.Random(5)
    for s in (-1, 1):
        half_moustache(s, [(.0, .05, .070, .15), (.14, .035, .115, .20), (.32, -.03, .130, .18), (.46, -.13, .120, .13), (.535, -.27, .050, .07)], "#9b8a7a")
        for i, x in enumerate((.05, .13, .22, .31, .40, .48)):
            y = -.60 + .10 * (x > .3) + .06 * (x > .42); z = MZ - .055 - .10 * x - .11 * max(0, x - .25) * 3; L = .13 + r.uniform(-.02, .05)
            chunk(*limb([(s * x, y + .03, z + .05), (s * (x + .012), y, z - L * .5), (s * (x + .03), y + .03, z - L)], [.062, .046, .006], 5), lambda c, nn: rgb("#8a7a6b" if i % 2 else "#a39281"), "matte", .006, .35, .3, 25, levels=1)


def crni():
    for s in (-1, 1): curled(s, [(.0, .035, .070, .14), (.15, .005, .110, .19), (.36, -.085, .105, .17), (.55, -.055, .085, .13), (.68, .09, .066, .11), (.68, .27, .055, .10), (.58, .365, .042, .09), (.47, .345, .010, .05)], "#33203f", "leather", .6)


def strela():
    P = [(0, .055), (.16, .085), (.20, .045), (.36, .085), (.40, .045), (.665, .215), (.47, -.075), (.43, -.03), (.27, -.125), (.23, -.065), (.05, -.10), (0, -.055)]
    for s in (-1, 1):
        def y(x): return -.555 + .30 * max(0, x - .12) ** 1.2
        m = len(P); V = [(s * x, y(x), MZ + z) for x, z in P] + [(s * x, y(x) + .13, MZ + z) for x, z in P]; F = [(0, 1, 2, 10, 11), (2, 3, 4, 8, 9, 10), (4, 5, 6, 7, 8)]; b = [tuple(m + i for i in f[::-1]) for f in F]
        chunk(*cuts(V, F + b + [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)], [((0, 0, MZ), (0, 0, 1))]), lambda c, nn: rgb("#ffd23a") if c[2] > MZ else rgb("#f0a318"), "metal", hi=.7, grad=.12, edge=.012, fold=40)

def svincnik():
    for s in (-1, 1): curled(s, [(.018, .035, .026, .125), (.14, .030, .040, .150), (.30, -.030, .042, .145), (.44, -.045, .038, .12), (.545, .035, .030, .10), (.585, .165, .004, .05)], "#4a2c63", "leather", .7)


def podkev():                                                # one thick block with square ends
    for s in (-1, 1):
        B = [(.0, .045, .095, .16), (.17, .035, .130, .21), (.345, -.075, .135, .20), (.415, -.235, .125, .19), (.425, -.42, .125, .17)]
        curled(s, B, lambda c, nn: rgb("#a34a28") if nn[2] > .25 or abs(c[0]) > .40 else rgb("#7c2a18"), "matte", .5, 2)
        for x, w in ((.375, .012), (.455, .014)): chunk(*limb([(s * (x - .02), -.655, MZ - .14), (s * x, -.640, MZ - .30), (s * x, -.615, MZ - .405)], [w * .4, w, w * .8], 4), "#5a1c10", "matte", 0, 0, 0)


def modrec():                                                # a soft bow that parts into thin strands down to the chest
    for s in (-1, 1):
        curled(s, [(.0, .05, .070, .15), (.13, .055, .092, .19), (.27, -.02, .092, .18), (.350, -.15, .082, .16), (.375, -.29, .074, .13), (.380, -.39, .035, .06)], lambda c, nn: rgb("#d3d8e6") if nn[2] > -.2 and abs(c[0]) < .38 else rgb("#aab0c6"), "matte", .5, 2)
        for x0, x1, z1, y1, w, c in ((.315, .295, .70, -.690, .040, "#aeb2c4"), (.365, .372, .52, -.705, .048, "#e3e7f1"), (.425, .465, .62, -.670, .044, "#b4bad0")):
            P = [(s * (x0 * .97), -.530, MZ - .12), (s * (x0 + .006), -.600, 1.12), (s * (x0 + .012), -.665, 1.00), (s * (x1 + .018), y1, .82), (s * x1, y1, z1)]
            chunk(*limb(P, [w * .5, w * .95, w * 1.12, w * .92, .004], 7, .8), c, "matte", .006 * (w > .045), .5, .22, 25, levels=1)


def ledeni():
    r = random.Random(9); T = ["#8fd8f7", "#b8eafc", "#58b7ea", "#dff7ff"]
    for s in (-1, 1):
        curled(s, [(.0, .045, .075, .15), (.15, .025, .110, .20), (.33, -.045, .125, .19), (.50, .010, .115, .15), (.62, .155, .075, .11), (.70, .36, .004, .04)], lambda c, nn: A(rgb("#f0fcff")) if nn[2] > .30 else A(rgb(T[0 if nn[1] < -.35 else 2])), "silk", .8, 1, False)
        chunk(*limb([(s * .53, -.49, MZ + .08), (s * .665, -.45, MZ + .13), (s * .745, -.41, MZ + .20)], [.065, .042, .003], 4), "#58b7ea", "silk", .006, .7, .1, 25)
        for i, (x, L) in enumerate(((.075, .17), (.165, .27), (.255, .22), (.345, .36), (.435, .24), (.525, .29))):
            y = -.60 + .10 * (x > .3) + .05 * (x > .42); z = MZ - .02 - .16 * min(x, .34) + max(0, x - .36) * .45
            chunk(*limb([(s * x, y, z), (s * (x + .008), y - .012, z - L * .42), (s * (x + .018), y, z - L)], [.055, .038, .003], 4, 1, .4 * i), lambda c, nn, i=i: rgb(T[(i + (nn[0] * s > 0)) % 4]), "silk", 0, 0, -.15, levels=1)
    for x, z in ((-.60, .14), (.26, .045)): chunk([(x + a, -.655 if x > 0 else -.525, MZ + z + b) for a, b in ((0, .055), (.012, .012), (.055, 0), (.012, -.012), (0, -.055), (-.012, -.012), (-.055, 0), (-.012, .012))], [tuple(range(8))], "#ffffff", "glow", 0, 0, 0, levels=0)


# ------------------------------------------------------------------ scarves
def dotted(o, pts, make_dot):
    hit = onto(o)
    for x, z in pts:
        p, n = hit((x, -3, z), (0, 1, 0))
        if p and n.y < -.3:
            k = len(ALL); make_dot(); q = n.to_track_quat("-Y", "Z").to_matrix().to_4x4()
            for g in ALL[k:]: g.data.transform(q); xf(g, tuple(p))


def pikasta():
    n = len(ALL); k = neckerchief("#2f63b8"); d = lambda: chunk(*limb([(0, .008, 0), (0, -.007, 0)], [.022, .019], 14, up=(0, 0, 1)), "#fffaf0", "matte", 0, 0, 0, levels=0)
    dotted(k, [(x, z + U) for x, z in ((-.16, 1.03), (-.08, .96), (.02, 1.01), (.10, .95), (.17, 1.03), (-.05, .875), (.06, .87), (.02, .805), (-.12, .985), (.0, .93))], d)
    dotted(ALL[n], [(x, RR - .02 + .02 * (i % 2)) for i, x in enumerate((-.26, -.17, -.08, .02, .11, .20, .28))], d)


def lipa():
    k = neckerchief("#2f8a4e")
    def leaf():
        h = curve([(0, -.115), (.055, -.065), (.105, -.01), (.10, .055), (.055, .085), (.012, .060), (0, .040)], 3); P = h[:-1] + [(-x, z) for x, z in h[::-1][:-1]]
        chunk(*slab(P, .040, -.004), "#b9dc4a", "matte", hi=.5, grad=.2, edge=.008, fold=50); q = lambda a, b, w: chunk(*limb([(a[0], -.026, a[1]), (b[0], -.026, b[1])], [w, w * .5], 4), "#5f8f2a", "matte", 0, 0, 0, levels=0)
        q((0, .11), (0, -.09), .008); [q((0, z), (s * .065, z + .045), .006) for s in (-1, 1) for z in (.01, -.035)]
    dotted(k, [(.01, .925 + U)], leaf)


def metulj():
    neck_ring("#6d2fa8", "silk"); y = -.45
    for s in (-1, 1): chunk(*loft([[(s * x, y - d, RR - .085 + z) for z, d in ((-h, .0), (-h * .55, .05 * k), (0, .075 * k), (h * .55, .05 * k), (h, .0))] + [(s * x, y + .07, RR - .085 + z) for z in (h, -h)] for x, h, k in ((.035, .060, .6), (.15, .105, 1), (.285, .150, .9))]), "#8a3fce", "silk", .010, .5, .3, 25)
    chunk(*loft([cham(.062, .055, .05, RR - .085 + z, .02) for z in (-.066, .066)]), "#a862e4", "silk", hi=.5, grad=.3, edge=.012); xf(ALL[-1], (0, y - .055, 0))
    chunk(*slab(gon(.052, 8, .5, 1.1), .035, .338, RR - .010), "#ffc22e", "metal", hi=.6, grad=.2, edge=.008); chunk(*slab(gon(.026, 8, .5, 1.1), .02, .350, RR - .010), "#6d2fa8", "silk", 0, 0, 0, levels=0)      # clasp at the back


def zlata():
    k = neckerchief("#e09a14", "silk")
    def star(R):
        def f(): r = lambda i: R if i % 2 == 0 else R * .45; chunk(*slab([(r(i) * math.sin(TAU * i / 10), r(i) * math.cos(TAU * i / 10)) for i in range(10)], .016), "#fff3c0", "matte", 0, 0, 0, levels=0)
        return f
    dotted(k, [(.02, .925 + U)], star(.058)); dotted(k, [(-.13, 1.0 + U), (.14, 1.005 + U), (.025, .815 + U)], star(.030))

def knit(o, pts, w=.030, col=None, side=-1):
    """small painted V stitches, in front (side -1) or at the back"""
    hit = onto(o)
    for x, z in pts:
        q = [hit((x + a * w, 3 * side, z + b * w), (0, -side, 0))[0] for a, b in ((-1, .45), (-1, .95), (0, -.05), (0, -.55), (1, .45), (1, .95))]
        if all(q): chunk([tuple(p + Vector((0, .006 * side, .001))) for p in q], [(0, 3, 2, 1), (3, 4, 5, 2)] if side < 0 else [(1, 2, 3, 0), (2, 5, 4, 3)], col, "matte", 0, 0, 0, levels=0)


def zimski():
    m = 20; C3 = ("#1f8f96", "#fbeed2", "#f0862e", "#fbeed2"); seam = {"#1f8f96": "#176e78", "#f0862e": "#c9661c"}; r = lambda r, z: [(math.cos(a) * r, math.sin(a) * r * .92 - .012, RR + z + .014 * math.sin(a)) for a in (TAU * (i + .5) / m for i in range(m))]
    k = len(ALL); chunk(*loft([r(.225, -.105), r(.365, -.115), r(.410, -.045), r(.365, .035), r(.225, .045)], closed=True), lambda c, n: rgb(C3[round((math.atan2(c[1], c[0]) + TAU / 4) / TAU * m) % 4]), "matte", .010, .4, .35, 50)
    for sg, x0, lean, Z, Y, n in ((-1, -.155, -.03, (.42, .58, .74, .87), (.605, .655, .570, .400), 9), (1, .120, .04, (.42, .60, .78, .87), (.445, .470, .445, .370), 7)):      # one end hangs down in front, the other one over the back
        w = .110; zs = [.870 - .05 * i for i in range(n)]; at = lambda z: x0 + lean * (.870 - z); R = []; o = len(ALL)
        for z in zs: y = float(np.interp(z, Z, Y)); x = at(z); R.append([(x - w, sg * y, z), (x - w * .8, sg * (y + .028), z), (x + w * .8, sg * (y + .028), z), (x + w, sg * y, z), (x + w, sg * (y - .035), z), (x - w, sg * (y - .035), z)][::sg * -1])
        chunk(*loft(R), lambda c, n: rgb(C3[int((.870 - c[2]) / .05) % 4]), "matte", .009, .4, .25, 40); e = zs[-1]; bpy.context.view_layer.update()
        for i in range(5): x = at(e) - .088 + .043 * i; chunk(*slab([(x - .017, e + .005), (x + .017, e + .005), (x + .019, e - .075 + .012 * (i % 2)), (x - .015, e - .08 + .012 * (i % 2))], .030, sg * (float(np.interp(e, Z, Y)) - .002)), "#fbeed2" if i % 2 else "#1f8f96", "matte", hi=.4, grad=.3, edge=.006)
        for j, z in enumerate(zs[1:-1]): knit(ALL[o], [(at(z) + d, z - .024) for d in (-.062, 0, .062)], .024, seam.get(C3[(j + 1) % 4], "#d9c39a"), sg)
    for i in range(m):
        a = TAU * i / m; c = C3[i % 4]; sg = -1 if math.cos(a) > 0 else 1
        if abs(math.cos(a)) > .3:
            for q, dz in ((.40, -.085), (.39, -.015)): knit(ALL[k], [(math.sin(a) * q, RR + dz - .01)], .028, seam.get(c, "#d9c39a"), sg)


def karirasta():
    s = .064; g = [((s * i + .01, 0, 0), (1, 0, 0)) for i in range(-6, 7)] + [((0, 0, .72 + U + s * i), (0, 0, 1)) for i in range(-1, 8)]
    def col(c, n):
        a, b = math.floor((c[0] - .01) / s) % 2, math.floor((c[2] - .72 - U) / s) % 2
        return rgb(("#fff4e0", "#ee8377", "#d4281f")[a + b])
    chunk(*cuts(*flowed(*scarf_ring(), 1), g), col, "matte", .010, .3, .35, levels=0)
    V, F = triangle(); chunk(*cuts(*flowed(*_thick(V, F, .04)), g), col, "matte", 0, .35, .35, levels=0); knot("#d4281f")


def badge():
    """his star again, now pinned on top of the lace"""
    st = star5(.142, .45); k = len(ALL)
    chunk([(x, .05, z) for x, z in st] + [(x, -.012, z) for x, z in st] + [(0, -.056, 0)], [tuple(range(10))] + [(i, (i + 1) % 10, 10 + (i + 1) % 10, 10 + i) for i in range(10)] + [(10 + i, 10 + (i + 1) % 10, 20) for i in range(10)], "#ffcb45", "metal", hi=.25, grad=.1, edge=.004)
    for o in ALL[k:]: xf(o, rot=(-10, 10, 28)); xf(o, (.318, -.612, .690))


def cipka():
    W, L = "#fffdf6", "#8d83bd"; N = 11; END = 177
    def at(s, g, v, off=0):                                  # surface of the collar: g degrees from the front to the back, v from the neck to the edge
        def p(g, v): a = math.radians(g); k = math.sin(a) ** 2 if g < 90 else max(.30, math.sin(a) ** 2); q = .325 + .265 * v * (1 if g < 90 else 1 - .14 * math.cos(a) ** 2) + .055 * math.sin(math.pi * min(v, 1)); return Vector((s * math.sin(a) * q, -math.cos(a) * (q + .035 * v * (g < 90)) - .02, RR + .040 + .025 * math.sin(math.pi * min(v, 1)) - v * (.310 - .205 * k)))
        a = p(g, v); n = (p(g + 1, v) - a).cross(p(g, v + .01) - a).normalized(); n = n if n.z > 0 or n.y < 0 and abs(n.z) < .1 else -n
        return tuple(a + n * off)
    for s in (-1, 1):
        q = 8 * N; T = [3 + (END - 3) * i / q for i in range(q + 1)]; edge = [1.0 + .17 * (1 - abs((i % 8) / 4 - 1)) ** .85 for i in range(q + 1)]; H_ = [0, .2, .4, .6, .8, 1]
        V = [at(s, t, v * e if v > .5 else v) for v in H_ for t, e in zip(T, edge)]; c = q + 1
        solid(V, [(j * c + i, j * c + i + 1, (j + 1) * c + i + 1, (j + 1) * c + i) for j in range(5) for i in range(q)], .022, W, "matte", 0, 0, .15, levels=0)
        def patch(g, v, P, col=L, off=.006): chunk([at(s, g + x * 128, v + z / .33, off) for x, z in P], [tuple(range(len(P)))], col, "matte", 0, 0, 0, levels=0)
        for t in (27, 71, 115, 158):                         # flowers in round holes
            patch(t, .56, gon(.098, 20), L, .006)
            for i in range(6):
                a = TAU * i / 6; c_, s_ = math.cos(a), math.sin(a); patch(t, .56, [(c_ * l - s_ * w, s_ * l + c_ * w) for l, w in ((.012, 0), (.050, .022), (.094, 0), (.050, -.022))], W, .011)
            patch(t, .56, gon(.022, 10), W, .013)
        for t in (8, 49, 93, 137):                           # net between them
            for v in (.20, .42, .64, .86): patch(t, v, [(0, .030), (.022, 0), (0, -.030), (-.022, 0)])
        for t in (18, 38, 60, 82, 104, 126, 148, 170): patch(t, .16, [(0, .020), (.026, 0), (0, -.020), (-.026, 0)])
        for i in range(N): patch(T[8 * i + 4], 1.0, [(0, .022), (.018, 0), (0, -.022), (-.018, 0)])
    neck_ring(W)
    badge()
    k = len(ALL); chunk(*slab(gon(.075, 24, .5, 1.2), .045), "#ffc22e", "metal", hi=.6, grad=.2, edge=.010); chunk(*loft([[(x, y, z) for x, z in gon(q, 8, .5, 1.25)] for q, y in ((.052, -.02), (.047, -.045), (.024, -.058))]), "#d4281f", "eye", hi=.8, grad=.2, edge=.005, fold=15)
    for o in ALL[k:]: xf(o, (0, -.445, RR - .055), (-20, 0, 0), 1.1)


def ribbon(P, W, col, d=.030, tail=.10, notch=.09, alt=.80):
    """flat band standing on edge, folded at every point, with a swallowtail"""
    P = [A(p, float) for p in P]; V, F = [], []; m = len(P)
    for i, p in enumerate(P):
        t = P[min(i + 1, m - 1)] - P[max(i - 1, 0)]; t[1] = 0; t /= np.linalg.norm(t); u = A((-t[2], 0, t[0])) * (1 if t[0] > 0 else -1); V += [tuple(p + u * W[i]), tuple(p - u * W[i])]
        if i: F.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
    if tail:
        t = P[-1] - P[-2]; t /= np.linalg.norm(t); u = A(V[-2]) - P[-1]; w = P[-1]; V += [tuple(w + u * 1.12 + t * tail), tuple(w + t * (tail - notch)), tuple(w - u * 1.12 + t * tail * .8)]; F.append((2 * m - 2, 2 * m - 1, 2 * m + 2, 2 * m + 1, 2 * m))
    xs = [(p[0]) for p in P]; sg = 1 if xs[-1] > xs[0] else -1; b = A(rgb(col))
    return chunk(*_thick(V, F, d), lambda c, n: b * (1 if sum(sg * c[0] > sg * x for x in xs) % 2 else alt), "matte", .008 if d > .02 else 0, .45, .15, 25)


def burja():                                                 # the wind blows to the side of his empty hand
    g = lambda r, z: [(math.cos(a) * r, math.sin(a) * r * .92 - .012, RR + z + .014 * math.sin(a)) for a in (TAU * (i + .5) / 14 for i in range(14))]
    chunk(*loft([g(.222, -.085), g(.362, -.092), g(.374, -.030), g(.350, .034), g(.222, .045)], closed=True), "#c3173c", "silk", .012, .45, .35, 30); chunk(*loft([g(.345, -.058), g(.384, -.058), g(.384, -.028), g(.345, -.028)], closed=True), "#ffc83d", "matte", 0, 0, .1)
    lo = [(-.20, -.440, 1.045), (-.42, -.440, .955), (-.64, -.370, 1.030), (-.86, -.420, .935), (-1.00, -.350, .985)]; up = [(-.20, -.455, 1.065), (-.42, -.430, 1.085), (-.62, -.340, 1.255), (-.86, -.420, 1.255), (-1.00, -.340, 1.400)]
    lo, up = ([(x, y, z + U) for x, y, z in q] for q in (lo, up))
    ribbon(lo, [.045, .078, .088, .088, .085], "#8f1238", tail=.10); ribbon(up, [.045, .078, .098, .098, .100], "#d42a4c", tail=.12)
    ribbon([(x, y - .009, z) for x, y, z in up], [.012] * 5, "#ffc83d", .008, 0, alt=.92)
    k = len(ALL); chunk(*loft([[(x * q, y, z * q) for x, z in ((-.075, -.05), (-.03, -.10), (.05, -.095), (.085, -.02), (.06, .075), (-.01, .10), (-.07, .06))] for q, y in ((.8, .05), (1, -.02), (.62, -.075))]), "#b01436", "silk", hi=.5, grad=.3, edge=.016, fold=20)
    for o in ALL[k:]: xf(o, (-.185, -.435, 1.045 + U), (0, 0, -22))


# ------------------------------------------------------------------ weapons
# Built upright: z along the grip, its middle at 0, x+ away from him. `held` puts that into the closed
# hand: the grip lies in the plane of the view, GRIP degrees above the horizontal while the arm hangs.
_, EL, WR = ARM["L"]; GRIP = 20; DIR = (WR - EL).normalized()
UP = Vector((math.cos(math.radians(GRIP)), 0, math.sin(math.radians(GRIP)))); OUT = (DIR - UP * DIR.dot(UP)).normalized(); PALM = OUT.cross(UP) if OUT.cross(UP).x < 0 else UP.cross(OUT)
WRIST = WR + DIR * .055; HOLD = WRIST + OUT * .165 + PALM * .045


def held(n):
    for o in ALL[n:]: xf(o, tuple(HOLD), (0, 90 - GRIP, 0))


def fist():                                                  # his lower arm again, with the hand closed
    H.arm_lo("L", False); k = len(ALL)
    sec = lambda a, n0, n1, g, c: [(a, y, z) for y, z in ((n0, -g + c), (n0 + c, -g), (n1 - c, -g), (n1, -g + c), (n1, g - c), (n1 - c, g), (n0 + c, g), (n0, g - c))]
    chunk(*loft([sec(-.03, -.055, .055, .070, .03), sec(.06, -.070, .040, .125, .03), sec(.15, -.078, .015, .138, .03), sec(.205, -.062, .0, .128, .025)]), SK, "skin", .012, .35, .15, 25)
    for z, q in ((.090, .97), (.0, 1.03), (-.090, .95)):
        o = chunk(*limb([(.165, -.040, z), (.225 * q, -.032, z), (.266 * q, -.012, z), (.280 * q, .026, z), (.280 * q, .062, z), (.258 * q, .100, z), (.215 * q, .124, z), (.135, .120, z)], [.043, .043, .049, .043, .047, .043, .043, .033], 8, up=(0, 0, 1)), SK, "skin", .010, .35, .2, 30, levels=1)
        for x, y in ((.300, -.050), (.335, .062)): H.trace(o, [(x * q, y, z + e) for e in (-.028, 0, .028)], .007, H.CREASE, step=.02, taper=True)      # knuckles
    t = chunk(*limb([(.0, .02, .085), (.040, .066, .124), (.080, .108, .147), (.120, .140, .146), (.160, .162, .139), (.200, .170, .120), (.236, .166, .098)], [.050, .047, .050, .043, .046, .040, .026], 8, up=(0, 0, 1)), SK, "skin", .010, .35, .2, 30, levels=1); f = H.near(t)
    g = [f((.200 + a * .034, .262, .150 + b * .024)) for a, b in ((-.8, -.8), (.3, -1), (.9, -.4), (.9, .4), (.3, 1), (-.8, .8))]; chunk([tuple(a + n * .007) for a, n in g], [tuple(range(6))[::-1]], H.NAIL, "skin", 0, 0, 0, levels=0)
    M = Matrix((OUT, PALM, UP)).transposed().to_4x4(); M.translation = WRIST
    for o in ALL[k:]:
        o.data.transform(M)
        if M.determinant() < 0: o.data.flip_normals()


def fraca():
    n = len(ALL); c = "#a5683a"
    chunk(*limb([(0, 0, -.27), (0, 0, -.235), (0, 0, .15), (0, 0, .265)], [.034, .056, .052, .070], 6), c, "wood", .012, .5, .3, 30)
    for z in (-.215, -.175): chunk(*limb([(0, 0, z - .016), (0, 0, z + .016)], [.064, .064], 6), "#f3e3bd", "matte", 0, 0, .3)
    for s in (-1, 1):
        chunk(*limb([(0, 0, .20), (s * .075, 0, .305), (s * .195, 0, .410), (s * .205, 0, .600)], [.060, .064, .058, .050], 6), c, "wood", .012, .5, .2, 25)
        for z in (.515, .548): chunk(*limb([(s * .204, 0, z - .014), (s * .204, 0, z + .014)], [.066, .066], 6), "#e2453c", "matte", 0, 0, .3)
        chunk(*limb([(s * .200, -.045, .530), (s * .13, -.085, .435), (s * .05, -.100, .365)], [.020, .017, .020], 4), "#e2453c", "matte", 0, 0, .2)
    chunk(*loft([[(x, y, z) for x, z in ((-.085, -.02), (-.055, -.05), (.055, -.05), (.085, -.02), (.080, .03), (.045, .05), (-.045, .05), (-.080, .03))] for y in (.012, -.014)]), "#5b3a2a", "leather", .008, .6, .2); xf(ALL[-1], (0, -.105, .360))
    held(n)


def zlica():
    n = len(ALL); c = "#d99a56"
    chunk(*limb([(0, 0, -.33), (0, 0, -.30), (0, 0, .10), (0, 0, .33)], [.030, .044, .036, .040], 6), c, "wood", .010, .5, .3, 30)
    g = lambda q, y, k=1.25: [(x, y, z + .49) for x, z in gon(q, 8, .5, k)]
    chunk(*loft([g(.05, .085), g(.125, .050), g(.170, -.015), g(.165, -.040), g(.125, -.040), g(.108, .005), g(.045, .035)]), lambda cc, nn: rgb("#a7632f") if nn[1] < 0 and abs(cc[1]) < .036 and math.hypot(cc[0], (cc[2] - .49) / 1.25) < .118 else rgb(c), "wood", .009, .55, .2, 20)
    held(n)


def banana():
    n = len(ALL); y0 = "#ffd23c"; P = [(.035, 0, -.255), (.012, 0, -.16), (0, 0, 0), (.020, 0, .165), (.095, 0, .30), (.230, 0, .395), (.390, 0, .440), (.475, 0, .475)]
    chunk(*limb(P, [.044, .062, .066, .080, .090, .082, .050, .034], 5, 1, .3), lambda c, nn: rgb(y0) if nn[2] - nn[0] > -.35 else rgb("#eeb224"), "matte", .012, .6, .22, 22)
    chunk(*limb([(.047, 0, -.30), (.034, 0, -.245)], [.030, .050], 5, 1, .3), "#6b4a22", "matte", .006, .4, .1); chunk(*limb([(.455, 0, .466), (.505, 0, .488), (.555, 0, .520)], [.040, .036, .043], 5, 1, .3), "#8a6a24", "matte", .006, .5, .1)
    k = len(ALL); chunk(*slab(gon(.058, 24), .02), "#2f6fc0", "silk", hi=.5, grad=.1, edge=.005); chunk(*slab(star5(.036), .012, -.014), "#fff4c4", "matte", 0, 0, 0, levels=0)
    for o in ALL[k:]: xf(o, (.075, -.085, .290), (-8, 0, -4))
    held(n)


def laso():
    n = len(ALL); G = A(HOLD); u = A(UP); c = "#efc283"
    for i, (rx, rz, dx, y) in enumerate(((.185, .245, .0, -.034), (.215, .275, .012, .004), (.235, .315, -.004, .040))):
        a0 = G + A((0, y, 0)) + A((0, 0, .018 * (i - 1))); mid = a0 + A((dx - .01, 0, -rz)); P = [a0 - u * .11, a0 + u * .11]
        for t in np.radians((38, 5, -30, -65, -100, -135, -170, -205)): P.append(mid + A((math.cos(t) * rx, .01 * math.sin(3 * t), math.sin(t) * rz)))
        cord([tuple(p) for p in P], .027, True, c, .050, .150)
    m = G + A((.36, -.02, -.235)); k = m + A((-.045, 0, .150))                  # the small loop at the end
    cord([tuple(m + A((math.cos(t) * .125, 0, math.sin(t) * .150))) for t in np.linspace(0, TAU, 9)[:-1]], .024, True, c, .050, .150)
    cord([tuple(G + u * .10 + A((.02, -.03, .0))), tuple(G + A((.235, -.045, -.055))), tuple(k + A((0, -.02, .01)))], .024, False, c, .050, .150)
    for d in (-.022, .022): chunk(*limb([tuple(k + A((d - .024, -.008, -d * .2))), tuple(k + A((d + .020, -.008, -d * .2 - .008)))], [.046, .046], 6), "#8a4f2a", "leather", .006, .5, .2)


def gun(col, m="metal"):
    """barrel along x, the hand holds it below the origin"""
    chunk(*slab([(-.110, -.075), (.075, -.075), (.080, -.045), (.250, -.045), (.250, .075), (-.030, .085), (-.095, .030)], .100), col, m, hi=.6, grad=.3, edge=.014)
    chunk(*limb([(.030, 0, .012), (.045, 0, .012), (.195, 0, .012), (.210, 0, .012)], [.072, .088, .088, .072], 22, up=(0, 0, 1)), col, m, hi=.6, grad=.3, edge=.003)


def zlati():
    n = len(ALL); g = "#ffbb24"
    chunk(*loft([[(x + dx, y, z) for x, y in ((-.056 * w, -.030), (-.034 * w, -.050), (.034 * w, -.050), (.056 * w, -.030), (.056 * w, .030), (.034 * w, .050), (-.034 * w, .050), (-.056 * w, .030))] for z, w, dx in ((-.255, 1.35, -.030), (-.20, 1.30, -.022), (0, .98, 0), (.165, 1.0, .0))]), "#c92a40", "matte", .012, .5, .25, 25)
    chunk(*slab(star5(.036), .012, -.056), "#ffe48a", "matte", 0, 0, 0, levels=0); xf(ALL[-1], (-.026, 0, -.200))
    k = len(ALL); gun(g, "silk")
    for z in (.050, -.024): chunk(*slab([(.060, z), (.075, z + .013), (.165, z + .013), (.180, z), (.165, z - .013), (.075, z - .013)], .012, -.088 if z > 0 else -.090), "#a8701a", "metal", 0, 0, 0, levels=0)
    chunk(*limb([(.23, 0, .028), (.56, 0, .028)], [.050, .042], 20, up=(0, 0, 1)), g, "silk", hi=.6, grad=.3, edge=.006); chunk(*limb([(.535, 0, .028), (.590, 0, .028)], [.060, .060], 20, up=(0, 0, 1)), g, "silk", hi=.7, grad=.3, edge=.007)
    chunk(*slab([(-.085, .040), (-.045, .070), (-.105, .150), (-.165, .150), (-.115, .105)], .040), "#f0a825", "silk", hi=.6, grad=.2, edge=.007); chunk(*slab([(.525, .080), (.570, .080), (.560, .112), (.535, .105)], .025), g, "silk", hi=.6, grad=.1, edge=.004)
    chunk(*limb([(.065, 0, -.060), (.085, 0, -.165), (.160, 0, -.170), (.185, 0, -.050)], [.017] * 4, 4), "#f0a825", "silk", 0, 0, .2)
    chunk(*limb([(.57, 0, .028), (.690, 0, .028)], [.014, .014], 10), "#c98a52", "wood", 0, 0, .1, levels=0); chunk(*limb([(.690, 0, -.070), (.690, 0, .235)], [.017, .017], 10), "#c98a52", "wood", hi=.5, grad=.1, edge=.004)
    X = (.695, .80, .915, 1.03); Y = (0, -.022, .012, -.010); z = lambda i, t: (.215 if t else .015) + (.012, .024, .0, .016)[i]
    chunk(*_thick([(X[i], Y[i], z(i, t)) for t in (1, 0) for i in range(4)], [(i, 4 + i, 5 + i, 1 + i) for i in range(3)], .026), lambda c, nn: A(rgb("#fffaf0")) * (.86 if .80 < c[0] < .915 else 1), "matte", hi=.3, grad=.12, edge=.005, fold=40)
    x = .715
    for ch, w in zip("BUM!", (.076, .080, .092, .040)): xf(printed(ch, .115, "#d4281f"), (x + w / 2, float(np.interp(x + w / 2, X, Y)) - .008, .128)); o = printed(ch, .115, "#d4281f"); xf(o, rot=(0, 0, 180)); xf(o, (2 * .8625 - x - w / 2, float(np.interp(2 * .8625 - x - w / 2, X, Y)) + .034, .128)); x += w      # to be read from both sides
    for o in ALL[k:]: xf(o, (.0, 0, .225), (0, -20, 0))
    held(n)


def kij():
    n = len(ALL); c = "#8f5430"
    chunk(*limb([(0, 0, -.265), (0, 0, -.235), (0, 0, .10), (.005, 0, .24), (0, 0, .43), (-.01, 0, .61), (0, 0, .70)], [.036, .054, .056, .090, .140, .150, .100], 7, .9, .3), c, "wood", .014, .5, .32, 20)
    for z in (-.215, -.175): chunk(*limb([(0, 0, z - .017), (0, 0, z + .017)], [.066, .066], 7, 1, .3), "#c92a40", "matte", 0, 0, .3)
    for x, z in ((-.05, .30), (.055, .235)): chunk(*limb([(x * .8, -.088, z - .07), (x, -.118, z), (x * 1.1, -.128, z + .05)], [.002, .007, .002], 4), "#5a3018", "matte", 0, 0, 0)
    for ch, x, y, z, a, yaw, q in (("Š", .0, -.150, .505, 6, 0, .170), ("Č", -.150, -.085, .585, -10, -38, .140), ("E", .035, -.075, .720, 14, 8, .140), ("Ž", .165, -.080, .600, 24, 38, .140), ("A", -.130, -.090, .405, -14, -34, .125), ("B", .128, -.092, .415, 20, 34, .125), ("O", .02, .128, .590, 8, 180, .165), ("L", -.085, .105, .435, 12, 207, .130), ("D", .098, .100, .400, -14, 152, .125)):
        h = q / 2; o = chunk(*slab([(-h * .86, -h), (h * .86, -h), (h * .86, h), (-h * .86, h)], .045), "#fff6dc", "matte", hi=.5, grad=.22, edge=q * .07); u = printed(ch, q * .92); xf(u, (0, -.0195, 0))
        for i in (o, u): xf(i, (x, y, z), (0, a, yaw))
    held(n)


# on the belt: origin = torso
def hip_belt(tilt=7):
    """belt that hangs over the hips, lower on the side of the weapon; returns the place of the weapon"""
    k = len(ALL); s = lambda e, z: cham(.478 + e, .478 + e, .338 + e, z, .155)
    chunk(*loft([s(.028, -.052), s(.034, .052), s(-.01, .052), s(-.01, -.052)], closed=True), "#5f3018", "leather", .012, .5, .25, 40)
    hit = onto(ALL[k]); q = lambda x, z: [(-x, -z), (x, -z), (x, z), (-x, z)]
    for x in (-.335, -.245, -.155, .155, .235):
        p, _ = hit((x, -3, 0), (0, 1, 0)); chunk(*loft([[(p.x + a * w, p.y + y, p.z + b * w) for a, b in ((1, 0), (0, 1.1), (-1, 0), (0, -1.1))] for w, y in ((.030, .004), (.012, -.014))]), "#ffc22e", "metal", 0, 0, .1, levels=0)
    chunk(*slab(q(.078, .074), .04, -.520), "#ffc22e", "metal", hi=.6, grad=.25, edge=.010); chunk(*slab(q(.042, .038), .02, -.538), "#5f3018", "leather", 0, 0, 0, levels=0)
    for z in (-.036, .036): H.trace(ALL[k], [(x * .5, y * .5, z) for x, y in ((1, -.4), (1, .3), (.7, .7), (0, .7), (-.7, .7), (-1, .3), (-1, -.4))], .008, "#c98a4a", (.028, .022), H.inward)
    for x in (-.225, -.135, -.045, .045, .135, .225):        # cartridges at the back
        p, _ = hit((x, 3, 0), (0, -1, 0)); chunk(*limb([(x, p.y + .010, -.050), (x, p.y + .010, .034), (x, p.y + .010, .060)], [.022, .022, .012], 8), "#ffc22e", "metal", .004, .5, .2, levels=1); chunk(*limb([(x, p.y + .010, -.022), (x, p.y + .010, .016)], [.030, .030], 8), "#3f1f0f", "leather", 0, 0, .1, levels=0)
    for o in ALL[k:]: xf(o, (0, 0, .334), (0, tilt, 0))
    return Vector((.440, -.462, .272))


def noz():
    p = hip_belt(); k = len(ALL); c = "#8a4f2a"
    sec = lambda z, w, d, dx=0: [(x + dx, y, z) for x, y in ((-w, 0), (-w * .45, -d), (w * .45, -d), (w, 0), (w * .45, d), (-w * .45, d))]
    chunk(*loft([sec(.075, .082, .046), sec(-.06, .098, .050), sec(-.20, .080, .042, -.004), sec(-.285, .042, .030, -.012)]), lambda cc, nn: rgb(c) if cc[0] < .03 else rgb("#6f3c1e"), "leather", .010, .5, .3, 25)
    chunk(*loft([sec(-.255, .064, .042, -.010), sec(-.29, .046, .036, -.012), sec(-.365, .010, .012, -.018)]), "#ffc22e", "metal", .007, .6, .25, 25)
    chunk(*loft([sec(.040, .102, .060), sec(.092, .098, .060)]), "#5f3018", "leather", hi=.5, grad=.2, edge=.009); chunk(*loft([sec(.095, .120, .044), sec(.135, .128, .044)]), "#ffc22e", "metal", hi=.6, grad=.2, edge=.010)
    chunk(*loft([sec(.13, .044, .036), sec(.20, .054, .042), sec(.27, .044, .036), sec(.33, .054, .042)]), "#f3e3bd", "matte", .009, .4, .25, 20)
    for z in (.175, .235, .29): chunk(*slab([(-.036, -.006), (.036, .010), (.036, .020), (-.036, .004)], .012, -.040, z), "#a3814f", "matte", 0, 0, 0, levels=0)
    chunk(*loft([sec(.325, .058, .046), sec(.365, .070, .050), sec(.415, .030, .026)]), "#ffc22e", "metal", .008, .6, .2, 25)
    chunk(*loft([[(x, y, z - .085) for x, z in ((0, .050), (.036, 0), (0, -.050), (-.036, 0))] for y in (-.045, -.066)]), "#d4281f", "eye", hi=.8, grad=.1, edge=.006)
    for s in (-1, 1):
        for i in range(6): z = .015 - .043 * i; w = float(np.interp(z, (-.285, -.20, -.06, .075), (.042, .080, .098, .082))) * .66; chunk([(s * w + a - .004, -.0475 + .012 * (z < -.15) - (.002 if a else 0), z + b) for a, b in ((0, 0), (.009, 0), (.009, -.026), (0, -.026))], [(0, 1, 2, 3)], "#f3e3bd", "matte", 0, 0, 0, levels=0)
    for o in ALL[k:]: xf(o, rot=(0, -11, 34)); xf(o, tuple(p + Vector((.030, -.058, .005))))


def revolver():
    p = hip_belt(); k = len(ALL); c = "#a35a2a"
    sec = lambda z, w, d, dx=0: [(x + dx, y, z) for x, y in ((-w, d), (-w, -d * .4), (-w * .55, -d), (w * .55, -d), (w, -d * .4), (w, d))]
    chunk(*loft([sec(.070, .112, .060), sec(-.05, .104, .062), sec(-.20, .078, .052, .010), sec(-.375, .052, .042, .020)]), lambda cc, nn: rgb(c) if cc[0] < .035 else rgb("#8a4a22"), "leather", .012, .5, .3, 25)
    chunk(*loft([sec(-.012, .118, .072), sec(.048, .122, .072)]), "#5f3018", "leather", hi=.5, grad=.2, edge=.010); chunk(*slab([(-.030, -.030), (.030, -.030), (.030, .030), (-.030, .030)], .02, -.078, .018, -.045), "#ffc22e", "metal", hi=.6, grad=.1, edge=.006)
    chunk(*slab(star5(.062), .016, -.064), "#ffc22e", "metal", hi=.6, grad=.2, edge=.004); xf(ALL[-1], (.004, 0, -.125), (3, 0, 0))
    for s in (-1, 1):
        for i in range(6): z = -.075 - .050 * i; w = float(np.interp(z, (-.375, -.20, -.05), (.052, .078, .104))) * .60; y = -float(np.interp(z, (-.375, -.20, -.05), (.030, .040, .050))) - .007; x = s * w + float(np.interp(z, (-.375, -.05), (.02, 0))); chunk([(x + a, y, z + b) for a, b in ((-.005, 0), (.005, 0), (.005, -.028), (-.005, -.028))], [(0, 1, 2, 3)], "#f3e3bd", "matte", 0, 0, 0, levels=0)
    g = len(ALL); gun("#aab3c8", "iron")                      # upside down in the holster, grip towards the front
    for z in (.044, -.020): chunk(*slab([(.060, z), (.075, z + .012), (.165, z + .012), (.180, z), (.165, z - .012), (.075, z - .012)], .012, -.088), "#5c6480", "iron", 0, 0, 0, levels=0)
    chunk(*slab([(-.080, .035), (-.045, .070), (-.110, .130), (-.160, .125), (-.115, .090)], .036), "#8d96ad", "iron", hi=.6, grad=.2, edge=.006)
    R = [[(x + a * w, y, z + b) for a, y, b in ((-1, -.028, 0), (-.6, -.044, 0), (.6, -.044, 0), (1, -.028, 0), (1, .028, 0), (.6, .044, 0), (-.6, .044, 0), (-1, .028, 0))] for x, z, w in ((-.020, -.040, .052), (-.045, -.13, .050), (-.095, -.21, .060), (-.115, -.245, .058))]
    chunk(*loft(R), "#8a4f2a", "wood", .011, .5, .1, 25)
    for o in ALL[g:]: xf(o, rot=(0, 90, 0)); xf(o, (.0, .005, .235))
    for o in ALL[k:]: xf(o, rot=(0, -5, 30)); xf(o, tuple(p + Vector((.045, -.075, .0))))


WEAR = dict(hat=(slamnik, cebelar, polhovka, brk, krona, kurent, novice), moustache=(zavihani, mroz, crni, strela), scarf=(pikasta, lipa, metulj, zlata))
MORE = dict(hat=(strojevodja, planinski, cilinder), moustache=(svincnik, podkev, modrec, ledeni), scarf=(zimski, karirasta, cipka, burja), weapon=(fraca, zlica, banana, laso, zlati, kij, noz, revolver))
AT = dict(hat=(0, .01, HAT), moustache=(0, -.40, MZ), scarf=(0, 0, RR), weapon=tuple(EL))

if __name__ == "__main__":
    start(7); body = [group("head", head), group("torso", torso)]
    G = [group(f"{k}_{f.__name__}", f, AT[k]) for w in (WEAR, MORE) for k, fs in w.items() for f in fs] + [group("fist", fist, tuple(EL))]
    for g in G:
        if g.name in ("weapon_noz", "weapon_revolver"): g["piv"] = (0.0, 0.0, NECK)
    near = dict(h=["head"], m=["head"], s=["head", "torso"], w=["torso", "fist"], f=["torso", "fist"])
    bake([([g.name], near[g.name[0]]) for g in G]); finish(G, sys.argv[1])
