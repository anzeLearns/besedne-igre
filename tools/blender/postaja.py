"""Nočna postaja: the night station of Poglavar Nace, in the carved style.  Rendered by worlds.py as "postaja"."""
from worlds import *
import carved as K; K.FLAT = True
from carved import chunk, loft, cham, limb, slab, xf, timber, letter

WALL, WALL2, DARK, STEEL, BODY, TRIM, BRASS, GLOW, RED, CREAM, TEAL = "#2a717a", "#1f5c68", "#143c4a", "#235c6a", "#2c7580", "#f0a04c", "#d79a35", "#ffd050", "#a03c36", "#d9cda8", "#1f8a86"
X = lambda x, y: x * (y + D) / D                           # where to stand at depth y to show up at x on the stage
Z = lambda z, y: CZ + (z - CZ) * (y + D) / D               # the same for heights


def halo_material():
    m = bpy.data.materials.get("halo") or bpy.data.materials.new("halo"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    a, e, t, x, o = [nt.nodes.new("ShaderNode" + k) for k in ("VertexColor", "Emission", "BsdfTransparent", "AddShader", "OutputMaterial")]; a.layer_name = "Col"
    nt.links.new(a.outputs["Color"], e.inputs[0]); nt.links.new(a.outputs["Alpha"], e.inputs[1]); nt.links.new(t.outputs[0], x.inputs[0]); nt.links.new(e.outputs[0], x.inputs[1]); nt.links.new(x.outputs[0], o.inputs[0]); return m


def flat(V, F, col, e=1.0):
    """painted shape without shading"""
    o = make(V, F, smooth_shade=False); o.data.materials.clear(); o.data.materials.append(material(1, 0, e)); paint(o, col); o.visible_shadow = False; return o


def veil(V, F, col, alpha):
    """a see-through shape; alpha per vertex"""
    me = bpy.data.meshes.new("v"); me.from_pydata([tuple(map(float, v)) for v in V], [], F); o = bpy.data.objects.new("v", me); bpy.context.collection.objects.link(o); me.materials.append(halo_material())
    at = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", np.column_stack([np.tile(rgb(col), (len(V), 1)), alpha]).astype(np.float32).ravel()); me.color_attributes.active_color = at
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; return o


def halo(x, z, r, col="#ffd98a", a=.5, y=90):
    """soft light around a lamp, painted far behind it so that it never cuts into the depth picture"""
    k = (y + D) / D; n = 24; rings = [(.0, a), (.25, a * .55), (.5, a * .25), (.75, a * .08), (1, 0)]
    V = [(x * k + math.cos(TAU * i / n) * r * k * q, y, Z(z, y) + math.sin(TAU * i / n) * r * k * q) for q, _ in rings for i in range(n)]
    veil(V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(4) for i in range(n)], col, [w for _, w in rings for _ in range(n)])


def lit(P, d, y, c=GLOW, e=1.2):
    V, F = slab(P, d, y); o = make(V, F, smooth_shade=False); o.data.materials.clear(); o.data.materials.append(material(.4, 0, e)); paint(o, c); return o


def ngon(r, n=12, x=0, z=0, a0=.5): return [(x + r * math.cos(TAU * (i + a0) / n), z + r * math.sin(TAU * (i + a0) / n)) for i in range(n)]
def rect(x0, x1, z0, z1): return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
def rg(n, r, z, a0=.5): return [(r * math.cos(TAU * (i + a0) / n), r * math.sin(TAU * (i + a0) / n), z) for i in range(n)]


class Part:
    """everything built inside the block becomes one object"""
    def __enter__(self): self.k = len(K.ALL); self.extra = []; return self
    def __exit__(self, *_): self.ob = lib_(join(K.ALL[self.k:] + self.extra)); del K.ALL[self.k:]


def clock(p, r, x, y, z, hands=((-34, .52), (66, .70)), e=1.0):
    """clock face looking at -Y"""
    chunk(*slab(ngon(r * 1.22, 12, x, z), .14, y + .05), DARK, "matte", .02, .6, .1); chunk(*slab(ngon(r * 1.10, 12, x, z), .06, y - .03), BRASS, "matte", .01, .7, .1)
    p.extra.append(lit(ngon(r, 12, x, z), .04, y - .06, "#ffe6a4", e))
    for i in range(12): a = TAU * i / 12; xf(chunk(*slab(rect(-r * .03, r * .03, r * .74, r * .88), .02), "#5a4a3a", "matte", 0, 0, 0), (x, y - .09, z), (0, math.degrees(a), 0))
    for a, l in hands: xf(chunk(*slab([(-r * .06, -r * .1), (r * .06, -r * .1), (r * .035, r * l), (-r * .035, r * l)], .03), DARK, "matte", 0, 0, 0), (x, y - .10, z), (0, a, 0))


def words(p, text, size, x, y, z, e=.8, col=GLOW):
    w = size * .80; L = len(text) * w
    for i, ch in enumerate(text): o = letter(ch, size, .05, col); o.data.materials.clear(); o.data.materials.append(material(.5, 0, e)); xf(o, (x - L / 2 + (i + .5) * w, y, z))


def station():
    """house with a clock tower; origin: middle of the front at ground level"""
    with Part() as p:
        w, eave, ridge = 5.6, 2.95, 4.75; n = 9
        chunk(*loft([cham(w / 2 - .08, -.1, 3.4, z, .02) for z in (0, eave)]), "#1a4a56", "wood", .02, .3, .3); chunk(*slab([(-w / 2, eave), (w / 2, eave), (0, ridge)], 3.2, 1.7), DARK, "wood", .02, .3, .2)
        for i in range(n): timber(w * random.uniform(.99, 1.01), .12, eave / n - .012, (0, 0, (i + .5) * eave / n), col=mix(rgb(WALL), rgb(WALL2), random.uniform(0, .6)), strokes=0, st=3, bev=.014)
        for i in range(6): z = eave + (i + .5) * .30; h = (ridge - z) / (ridge - eave) * w; timber(h, .12, .28, (0, 0, z), col=mix(rgb(WALL), rgb(WALL2), random.uniform(0, .6)), strokes=0, st=3, bev=.014)
        a = math.degrees(math.atan2(ridge - eave, w / 2)); l = math.hypot(ridge - eave, w / 2) + .55
        for s in (-1, 1):
            timber(l, 3.9, .16, (s * (w / 4 + .10), 1.45, (eave + ridge) / 2 + .02), (0, s * a, 0), col="#235766", strokes=0, st=3, bev=.02); timber(l + .04, .16, .24, (s * (w / 4 + .10), -.52, (eave + ridge) / 2), (0, s * a, 0), col=TRIM, strokes=0, st=3, bev=.03)
            timber(eave, .20, .18, (s * (w / 2 - .06), -.04, eave / 2), (0, 90, 0), col="#3a8a8e", strokes=0, st=3)
        for x in (-2.05, -.95, .95, 2.05):
            z = 1.62; chunk(*slab(rect(x - .40, x + .40, z - .58, z + .62), .10, -.08), DARK, "wood", .02, .8, .1); p.extra.append(lit(rect(x - .30, x + .30, z - .48, z + .50), .05, -.13)); chunk(*slab(rect(x - .025, x + .025, z - .48, z + .50), .05, -.16), DARK, "wood", 0, 0, 0); chunk(*slab(rect(x - .30, x + .30, z + .10, z + .15), .05, -.16), DARK, "wood", 0, 0, 0)
            chunk(*slab(rect(x - .46, x + .46, z - .68, z - .56), .18, -.12), "#3a8a8e", "wood", .02, .6, .1)
        # canopy over the far platform
        timber(w + .7, 1.5, .12, (0, -.75, 2.60), (-8, 0, 0), col="#286270", strokes=0, st=3); timber(w + .76, .12, .20, (0, -1.46, 2.46), col=TRIM, strokes=0, st=3)
        for x in (-2.8, -1.45, 1.45, 2.8): timber(2.4, .12, .12, (x, -1.32, 1.2), (0, 90, 0), col="#3a8a8e", strokes=0, st=3); [timber(.5, .08, .08, (x + s * .17, -1.32, 2.16), (0, s * -45, 0), col="#3a8a8e", strokes=0, st=3) for s in (-1, 1)]
        # tower in front of the gable
        t = .74; T = 6.62; y0 = -.30
        chunk(*loft([[(x, y + .55, z) for x, y, z in cham(q, .85, .75, z, .05)] for z, q in ((0, t + .06), (3.0, t + .02), (T, t))]), WALL, "wood", .03, .5, .25)
        for i in range(12): z = .55 * i + .30; chunk(*slab(rect(-t + .03, t - .03, z - .012, z + .012), .02, y0 - .005), "#1c4f5c", "wood", 0, 0, 0)
        for z, q in ((2.95, .10), (T - 1.95, .08), (T, .16)): chunk(*loft([[(x, y + .55, z + d) for x, y, _ in cham(t + q, .85 + q, .75 + q, 0, .05)] for d in (-.09, .09)]), TRIM if z == T else "#3a8a8e", "wood", .025, .6, .2)
        chunk(*loft([[(x, y + .50, z) for x, y, z in cham(q, q, q, z, .04)] for z, q in ((T + .08, 1.10), (T + .30, .98), (T + 1.35, .03))]), "#235766", "wood", .03, .9, .2, 30)
        clock(p, .52, 0, y0 - .04, T - .92)
        z = 3.95; chunk(*slab(rect(-.30, .30, z - .45, z + .32) [:2] + [(.30, z + .20), (0, z + .46), (-.30, z + .20)], .10, y0 - .02), DARK, "wood", .02, .8, .1); p.extra.append(lit([(-.20, z - .36), (.20, z - .36), (.20, z + .15), (0, z + .34), (-.20, z + .15)], .05, y0 - .07)); chunk(*slab(rect(-.02, .02, z - .36, z + .3), .05, y0 - .10), DARK, "wood", 0, 0, 0)
        chunk(*slab(rect(-.42, .42, 0, 2.05), .12, y0 - .03), DARK, "wood", .02, .8, .1); p.extra.append(lit(rect(-.32, .32, 1.25, 1.92), .05, y0 - .09)); chunk(*slab(rect(-.32, .32, .12, 1.12), .06, y0 - .09), "#5a3238", "wood", .02, .6, .2)
    return p.ob


def loco():
    """side view, nose at x 0 and off to the right; px of the drawing times u, rails at z 0"""
    u = .0086; q = lambda x0, x1, z0, z1, d, c, y=0, b=.02, hi=.5: chunk(*slab([(x0 * u, z0 * u), (x1 * u, z0 * u), (x1 * u, z1 * u), (x0 * u, z1 * u)], d, y), c, "iron", b, hi, .35)
    def tube_(x0, x1, z, r, c, n=12, b=.02): return chunk(*[f([[(x * u, math.cos(TAU * (i + .5) / n) * k * u, z * u + math.sin(TAU * (i + .5) / n) * k * u) for i in range(n)] for x, k in ((x0, r), (x1, r))]) for f in (loft,)][0], c, "iron", b, .5, .5, 20)
    def wheel(x, r, y):
        n = 14; R = lambda k, yy: [(x * u + math.cos(TAU * i / n) * k * u, yy, r * u + math.sin(TAU * i / n) * k * u) for i in range(n)]
        chunk(*loft([R(r, y - .08), R(r, y + .08), R(r * .76, y + .08), R(r * .76, y - .08)], closed=True), RED, "matte", .012, .6, .25, 30); chunk(*limb([(x * u, y - .13, r * u), (x * u, y + .10, r * u)], [r * .24 * u, r * .26 * u], 8, up=(0, 0, 1)), BRASS, "matte", .01, .6, 0)
        for i in range(4): xf(chunk(*slab(rect(-r * .8 * u, r * .8 * u, -r * .07 * u, r * .07 * u), .06), "#7a2c2c", "matte", 0, 0, .1), (x * u, y, r * u), (0, i * 45 + 12, 0))
    with Part() as p:
        q(96, 1000, 84, 122, 1.0, DARK)
        for x in (330, 456): wheel(x, 62, -.62)
        for x in (152, 224, 770, 860): wheel(x, 34, -.62)
        xf(q(236, 470, 52, 64, .06, "#b08a45", -.78, .006), (0, 0, 0))
        for i in range(7): y = (i - 3) * .19; chunk(*limb([(62 * u, y * .55, 84 * u), (0, y, 6 * u)], [.05, .06], 4, up=(0, 1, 0), roll=.78), RED, "matte", .008, .6, .3)   # cow catcher
        chunk(*loft([[(x * u, y, z * u) for x, y in ((52, -.72), (134, -.72), (134, .72), (52, .72))] for z in (84, 108)]), "#a03a33", "matte", .02, .6, .2)
        q(0 + 30, 116, 0 + 4, 20, 1.2, "#742a2c", 0, .01)
        q(134, 236, 62, 116, 1.36, BODY)
        tube_(92, 188, 188, 72, STEEL); tube_(188, 506, 186, 70, BODY); tube_(84, 94, 188, 58, "#2f7a82", 12, .01)
        for x in (188, 286, 384, 478): tube_(x, x + 12, 186, 73, BRASS, 12, .008)
        chunk(*limb([(196 * u, -.66, 214 * u), (500 * u, -.66, 214 * u)], [.022, .022], 5), DARK, "iron", 0, 0, 0)
        n = 10; c = lambda x, z, r: [(x * u + a, b, z * u) for a, b, _ in rg(n, r * u, 0)]
        chunk(*loft([c(157, 250, 19), c(157, 312, 16), c(157, 362, 47), c(157, 390, 32)]), STEEL, "iron", .015, .6, .3, 20); chunk(*loft([c(157, 356, 49), c(157, 370, 49)]), BRASS, "matte", .01, .6, .1)
        chunk(*loft([c(246, 250, 22), c(246, 290, 18), c(246, 306, 3)]), BRASS, "matte", .015, .6, .3, 20); chunk(*loft([c(348, 250, 30), c(348, 294, 29), c(348, 320, 14)]), BODY, "iron", .015, .6, .3, 20); chunk(*loft([c(348, 264, 32), c(348, 274, 32)]), BRASS, "matte", .006, .6, .1)
        q(500, 664, 92, 372, 1.5, BODY); chunk(*loft([[(x * u, y, z * u) for x, y in ((a, -.95), (b, -.95), (b, .95), (a, .95))] for z, a, b in ((372, 476, 690), (398, 500, 668))]), RED, "matte", .02, .6, .2)
        for x in (530, 598): q(x - 7, x + 53, 219, 333, .06, DARK, -.76, .01); p.extra.append(lit(rect(x * u, (x + 46) * u, 226 * u, 326 * u), .04, -.80, "#e6b84a", .7))
        q(700, 1000, 92, 250, 1.5, STEEL); q(694, 1006, 240, 256, 1.56, BODY)
        # head lamp
        q(68, 112, 236, 268, .30, DARK); chunk(*loft([[(x * u, y * k, z * u) for y, z in ((-.30, 268), (.30, 268), (.30, 326), (.16, 344), (-.16, 344), (-.30, 326))] for x, k in ((70, 1.05), (114, .8))]), BRASS, "matte", .015, .7, .2)
        o = make(*limb([(72 * u, 0, 298 * u), (50 * u, 0, 298 * u)], [27 * u, 22 * u], 8, up=(0, 0, 1)), smooth_shade=False); o.data.materials.clear(); o.data.materials.append(material(.4, 0, 3)); paint(o, "#ffe9ac"); p.extra.append(o)
    return p.ob


def hat_box(w, h, c, c2, lid, n=12):
    r = w / 2; a, b = rgb(c), rgb(c2)
    chunk(*loft([rg(n, r * .94, 0), rg(n, r, .04), rg(n, r, h)]), lambda p, q: a if int(math.floor(math.atan2(p[1], p[0]) / TAU * n + 40)) % 2 else b, "matte", .012, .5, .35, 40)
    chunk(*loft([rg(n, r * 1.10, h - .10), rg(n, r * 1.12, h + .08), rg(n, r * .9, h + .13)]), lid, "matte", .014, .6, .2, 20); return h + .13


def boxes(specs):
    with Part() as p:
        z = 0
        for i, (w, h, c, c2, lid) in enumerate(specs):
            k = len(K.ALL); d = hat_box(w, h, c, c2, lid)
            for o in K.ALL[k:]: xf(o, rot=(0, 0, 20 * i)); xf(o, (.05 * (-1) ** i, 0, z))
            z += d
    return p.ob


def lantern(h=3.1, e=1.3):
    with Part() as p:
        n = 8; chunk(*loft([rg(n, .20, 0), rg(n, .15, .22), rg(n, .07, .34), rg(n, .055, h - .5)]), STEEL, "iron", .01, .6, .3, 20); chunk(*loft([rg(n, .10, h * .62), rg(n, .10, h * .62 + .10)]), BRASS, "matte", .006, .6, 0)
        chunk(*loft([rg(6, .16, h - .52), rg(6, .20, h - .42)]), STEEL, "iron", .008, .6, 0); chunk(*loft([rg(6, .36, h + .10), rg(6, .30, h + .18), rg(6, .05, h + .42)]), STEEL, "iron", .01, .8, .1, 20)
        o = make(*loft([rg(6, .155, h - .42), rg(6, .25, h + .10)]), smooth_shade=False); o.data.materials.clear(); o.data.materials.append(material(.4, 0, e)); paint(o, "#ffd460"); p.extra.append(o)
        for i in range(6): a = TAU * (i + .5) / 6; chunk(*limb([(math.cos(a) * .165, math.sin(a) * .165, h - .44), (math.cos(a) * .26, math.sin(a) * .26, h + .11)], [.018, .018], 4), STEEL, "iron", 0, 0, 0)
    return p.ob


def clock_post():
    with Part() as p:
        n = 8; chunk(*loft([rg(n, .28, 0), rg(n, .20, .26), rg(n, .085, .40), rg(n, .075, 2.75)]), STEEL, "iron", .012, .6, .3, 20); chunk(*loft([rg(n, .13, 1.70), rg(n, .13, 1.82)]), BRASS, "matte", .006, .6, 0)
        clock(p, .40, 0, -.10, 3.12, e=.65); chunk(*slab([(-.20, 3.58), (.20, 3.58), (0, 3.80)], .14), BRASS, "matte", .01, .6, .1)
        chunk(*slab(rect(-.98, .98, 2.10, 2.50), .10, -.10), DARK, "matte", .015, .6, 0)
        for z in (2.10, 2.50): chunk(*slab(rect(-1.0, 1.0, z - .03, z + .03), .14, -.10), BRASS, "matte", .006, .6, 0)
        words(p, "POSTAJA", .29, 0, -.18, 2.30, .55)
    return p.ob


def pole(h=6.2):
    with Part() as p:
        chunk(*limb([(0, 0, -2), (0, 0, h)], [.11, .08], 6, up=(0, 1, 0)), "#0f2f3a", "wood", .01, .5, .1)
        for z, w in ((h - .35, .95), (h - 1.0, .78)):
            chunk(*slab(rect(-w, w, z - .08, z + .08), .14, -.10), "#0f2f3a", "wood", .012, .6, .1)
            for x in (-w + .12, -w * .42, w * .42, w - .12): chunk(*loft([[(x + a, b - .10, z + d) for a, b, _ in rg(6, r, 0)] for d, r in ((.08, .055), (.16, .075), (.28, .05))]), "#7fc4b4", "matte", 0, 0, .2)
    return p.ob


def steam(seed):
    """faceted cloud of steam"""
    r = random.Random(seed); bm = bmesh.new()
    for x, z, s in ((-.75, .05, .42), (-.2, .28, .60), (.42, .12, .52), (.95, .0, .34)): bmesh.ops.create_icosphere(bm, subdivisions=1, radius=s, matrix=Matrix.Translation((x, r.uniform(-.1, .1), z)) @ Matrix.Rotation(r.uniform(0, 6), 4, "Y"))
    for v in bm.verts: v.co += Vector([r.uniform(-.06, .06) for _ in range(3)])
    me = bpy.data.meshes.new("s"); bm.to_mesh(me); bm.free(); V = [tuple(v.co) for v in me.vertices]; F = [tuple(f.vertices) for f in me.polygons]
    o = chunk(V, F, "#6aa6a2", "matte", 0, 0, .5); K.ALL.pop(); return lib_(o)


def world():
    K.ALL.clear(); K.mat("matte").node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = .08   # a dull floor, without the moon in it
    random.seed(3); rnd = random.Random(5)
    sky("#1c5a78", "#3a9a98", "#2a7a80", 1.05, "#2a7a88")   # only seen as light: the painted sky covers it
    sun(1.5, 34, -36, "#ffeccc", 4)                       # key light that matches the figures
    area((-8, -14, 9), (0, 2, 1), 1650, "#74d4da", 9)
    # painted sky: rays, stars, clouds and the moon in flat rings
    Y = 100; k = (Y + D) / D; mx, mz, mr = 1.12, 3.38, 1.62; cx, cz = X(mx, Y), Z(mz, Y)
    ramp = lambda q: mix(mix(mix(np.tile(np.array(rgb("#4f9a80")), (len(q), 1)), rgb("#1f6f6c"), smooth(-2, 6, q[:, 2])), rgb("#114756"), smooth(6, 17, q[:, 2])), rgb("#081c34"), smooth(15, 30, q[:, 2]))
    n = 44; rings = [0, 10, 13, 17, 21, 25, 30, 36, 44, 56, 76, 120]
    for i in range(n):
        V = [(cx + math.cos(a) * r, Y + 14, cz + math.sin(a) * r) for r in rings for a in (TAU * i / n, TAU * (i + 1) / n)]
        def ray(q, t=1.30 if i % 2 else .90): d = np.hypot(q[:, 0] - cx, q[:, 2] - cz); return mix(ramp(q) * t, rgb("#9cc8a4"), .50 * smooth(32, 9, d))
        flat(V, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(len(rings) - 1)], ray, .60)
    P = lambda r, y, dx=0, dz=0, j=.0: [(cx + dx + a * (1 + rnd.uniform(-j, j)), Y + y, cz + dz + b * (1 + rnd.uniform(-j, j))) for a, b in ngon(r, 16)]
    flat(P(mr * k, 6), [tuple(range(16))[::-1]], "#ffe070", .62); flat(P(mr * k * .87, 4, -.35, .35), [tuple(range(16))[::-1]], "#fff4a8", .72)
    for a, b, r in ((-.52, .30, .17), (.44, .50, .11), (.56, -.18, .20), (-.36, -.46, .12), (-.70, -.10, .08), (.08, .66, .07)):
        for c, e, s, d, y in (("#ecd070", .60, 1, 0, 3), ("#ffea90", .68, .74, .13, 2)): flat([(cx + (a + (x + d) * r) * mr * k, Y + y, cz + (b + (z * .86 - d) * r) * mr * k) for x, z in ngon(s, 7, 0, 0, .2)], [tuple(range(7))[::-1]], c, e)
    for _ in range(80):
        x, z, r = rnd.uniform(-3.8, 8.4), rnd.uniform(2.9, 5.6), rnd.choice((.010, .014, .024))
        if math.hypot(x - mx, z - mz) > mr * 1.2: flat([(X(x + a * r, Y), Y + 8, Z(z + b * r, Y)) for a, b in ((0, 1.8), (.7, 0), (0, -1.8), (-.7, 0))], [(0, 1, 2, 3)], "#fff0c0", rnd.uniform(.3, .8))
    def cloud_(x, z, w, c, c2, y):
        S = [(-1, 0), (-.6, .14), (-.2, .12), (.1, .26), (.55, .12), (1, 0), (.3, -.05), (-.4, -.05)]; V = [(X(x + a * w, Y + 3 - y * .5), Y + 3 - y * .5, Z(z + b * w, Y + 3 - y * .5)) for a, b in S]
        flat(V, [tuple(range(8))[::-1]], c, .6); flat([(V[i][0], Y + 3 - y * .5 - .5, V[i][2]) for i in (2, 3, 4)] + [(X(x, Y + 3 - y * .5), Y + 3 - y * .5 - .5, Z(z, Y + 3 - y * .5))], [(0, 1, 2, 3)], c2, .6)
    for a in ((-2.5, 3.65, 1.15, "#1c5f64", "#2f7a7a", 4), (-.35, 4.78, .85, "#1a5a62", "#2d7474", 5), (3.05, 4.92, 1.05, "#164c58", "#235f68", 4), (6.9, 4.75, 1.3, "#123f4d", "#1a4d59", 5), (5.0, 3.55, 1.0, "#17525c", "#205f66", 6), (2.75, 2.95, .55, "#2f7f78", "#4a9a88", 4)): cloud_(*a)
    # the three-headed mountain and tablelands, painted in flat facets
    def ridge(pts, base, y, c, tones):
        c = np.array(rgb(c)); q = lambda x, z: (X(x, y), y, Z(z, y)); m = [((a[0] + b[0]) / 2) for a, b in zip(pts, pts[1:])]
        for i, (a, b) in enumerate(zip(pts, pts[1:])): flat([q(*a), q(*b), q(b[0] + .10 * (-1) ** i, base), q(a[0] - .10 * (-1) ** i, base)], [(3, 2, 1, 0)], c * tones[i % len(tones)], .60)
    ridge([(-4.2, 1.0), (-2.9, 1.9), (-1.9, 2.30), (-1.45, 2.15), (-.75, 2.85), (-.42, 2.48), (.02, 2.70), (.95, 1.75), (2.3, 1.1)], .2, 95, "#1f646a", (.92, 1.12, .86, 1.22, .80, 1.12, .80, .94))
    ridge([(1.5, 1.15), (2.5, 1.95), (3.2, 2.02), (3.55, 2.55), (5.2, 2.62), (5.6, 1.95), (6.9, 1.85), (7.4, 2.4), (9.5, 2.45)], .2, 94, "#1b5862", (1.12, 1.0, 1.2, .96, .78, .95, 1.1, .92))
    ridge([(-4.4, 1.3), (-2.6, 1.05), (-1.1, 1.28), (.3, .98), (1.7, 1.22), (3.2, 1.0), (4.7, 1.35), (6.4, 1.05), (9.5, 1.4)], -.4, 92.5, "#154c56", (1.05, .9, 1.08, .92))
    # ground: near platform, track bed, far platform and the dark field behind
    tiles = []; ys = [-14.5, -11.6, -9.4, -7.4, -5.5, -3.7, -1.9, -.1, 1.7, 3.55]
    def shade_(y): return float(smooth(-9.5, 3.5, y))
    for j, (a, b) in enumerate(zip(ys, ys[1:])):
        for i in range(-9, 15):
            c = mix(rgb("#083c50"), rgb("#2c827e"), shade_((a + b) / 2)) * rnd.uniform(.94, 1.05); g = .011; x0, x1 = i * 1.9 - .95 + g, (i + 1) * 1.9 - .95 - g
            chunk([(x, y, z) for z in (-.4, 0) for x, y in ((x0, a + g), (x1, a + g), (x1, b - g), (x0, b - g))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], tuple(c), "matte", .018, .16, 0)
    box((60, 20, .5), (8, -5.4, -.278), "#123c48", bev=0, rough=.9)
    chunk([(x, y, z) for z in (-.7, .03) for x, y in ((-20, 3.58), (34, 3.58), (34, 4.25), (-20, 4.25))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], "#2f7276", "matte", .02, .4, 0)
    o = make(*slab(rect(-20, 34, .026, .036), .20, 3.88), smooth_shade=False); o.data.materials.clear(); o.data.materials.append(material(.6, 0, .75)); paint(o, lambda q: mix(np.tile(rgb("#f4cf74"), (len(q), 1)), rgb("#8f8a54"), smooth(3.5, 9, q[:, 0])))
    g = make([(-60, 4.2, -.62), (90, 4.2, -.62), (90, 9.6, -.62), (-60, 9.6, -.62), (90, 40, -4.5), (-60, 40, -4.5), (90, 90, -9), (-60, 90, -9)], [(0, 1, 2, 3), (3, 2, 4, 5), (5, 4, 6, 7)], "#0c2a34", rough=1, smooth_shade=False)
    for i in range(-18, 60): chunk(*slab(rect(-.13, .13, -.60, -.50), 2.3, 6.5, 0, i * .62), "#163f49", "wood", 0, 0, .1)
    for y in (5.75, 7.25): chunk([(x, y + q, z) for z in (-.50, -.36) for x, q in ((-20, -.05), (42, -.05), (42, .05), (-20, .05))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], "#7fb0a4", "iron", .01, .8, 0)
    chunk([(x, y, z) for z in (-.7, -.10) for x, y in ((-16, 8.6), (.4, 8.6), (.4, 16), (-16, 16))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], "#2a6a70", "matte", .03, .6, 0)
    K.ALL.clear()
    # the station
    inst(station(), (X(-2.42, 10.6), 10.6, -.10), 0, 1.0)
    L = loco(); inst(L, (X(4.30, 6.5), 6.5, -.36), 0, 1.0); u = .0086; lx, lz = X(4.30, 6.5) + 40 * u, -.36 + 298 * u
    sx, sz = lx * D / (6.5 + D), CZ + (lz - CZ) * D / (6.5 + D); halo(sx, sz, 1.15, "#ffd27a", .55)
    y = 91; veil([(X(sx, y), y, Z(sz + .10, y)), (X(sx, y), y, Z(sz - .10, y)), (X(sx - 1.4, y), y, Z(sz - .75, y)), (X(sx - 1.4, y), y, Z(sz + .42, y)), (X(sx - 3.4, y), y, Z(sz - 1.60, y)), (X(sx - 3.4, y), y, Z(sz + .85, y))], [(0, 1, 2, 3), (3, 2, 4, 5)], "#ffdf70", [.34, .34, .15, .15, 0, 0])
    l = light((lx - .4, 6.3, lz), 160, "#ffd68a", .2)
    S = [steam(i) for i in range(3)]
    for i, (x, z, s, y) in enumerate(((5.33, 3.05, .55, 7), (5.72, 3.42, .90, 7.6), (6.45, 3.72, 1.30, 8.4), (7.55, 3.95, 1.75, 9.4))): inst(S[i % 3], (X(x, y), y, Z(z, y)), 0, (s, s * .7, s * .85))
    # telegraph line
    pl = pole(); A_, B_ = [(X(x, y), y, h) for x, y, h in ((-.62, 15, -.9), (3.02, 27, -1.9))], [1.0, 1.0]
    for a in A_: inst(pl, a)
    ends = [(X(-1.9, 12.4), 12.4, 3.3)] + [(a[0], a[1] - .1, a[2] + 5.95) for a in A_] + [(X(10.5, 44), 44, 5.4)]
    for a, b in zip(ends, ends[1:]):
        for dx, dz in ((-.8, 0), (.8, 0), (-.6, -.65), (.6, -.65)): limb_ = [(a[0] + dx + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + dz + (b[2] - a[2]) * t - 2.6 * t * (1 - t)) for t in (i / 10 for i in range(11))]; make(*limb(limb_, [.016 + .0005 * p[1] for p in limb_], 4), "#0f2f3a", rough=.9, smooth_shade=False)
    # on the platform
    B = boxes(((1.15, .58, "#7a2c3a", "#a4504a", "#c08f3c"), (.92, .46, TEAL, CREAM, "#2a8578"), (.68, .32, "#c0923e", "#d8bc78", "#a03a33"))); inst(B, (X(5.95, 1.0), 1.0, 0), 0, .90)
    B2 = boxes(((.95, .50, TEAL, "#bfb594", "#b5863a"), (.72, .36, "#7a2c3a", "#a4504a", "#2a8578"))); inst(B2, (X(-2.42, 2.4), 2.4, 0), 30, .80)
    inst(clock_post(), (X(7.05, 2.3), 2.3, 0), -4, .95)
    N = lantern(); 
    for x, y, s, w in ((-3.28, 3.1, .92, 260), (2.52, 3.2, .95, 300)): inst(N, (X(x, y), y, 0), 15, s); light((X(x, y), y - .45, 2.95 * s), w, "#ffcf7a", .25); halo(X(x, 0), CZ + (2.95 * s - CZ) * D / (y + D), .62, "#ffcf7a", .34)
    l = light((.9, -.6, 8.5), 620, "#dcf4d4", 1.2)          # pool of lamp light on the stage
    l.data.type = "SPOT"; l.data.spot_size = math.radians(52); l.data.spot_blend = 1.0
    return dict(fog=("#2a7c78", 30, .008, .34), skyfog=0, ev=.12)
