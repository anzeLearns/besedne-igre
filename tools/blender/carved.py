"""Hand-carved game style on top of lib.py: flat planes, a narrow lighter bevel
on every sharp edge, colours that deepen towards the bottom and occlusion baked
into the corner colours.  Everything built by these helpers is collected in ALL
until `group` turns it into one named node with its own pivot."""
from lib import *
from mathutils.bvhtree import BVHTree

A = np.array
ALL = []
SHADE = A(rgb("#4a2f6b"))
W1, W2, CUT, GRAIN = "#a96b3c", "#86532f", "#d9aa70", "#643a20"
MATS = dict(matte=(.78,), skin=(.6,), leather=(.48,), metal=(.38, .85, .12), iron=(.45, .7), eye=(.15,), glow=(.3, 0, .9), wood=(.7,), silk=(.36,))


def mat(name):
    return material(*MATS[name])


def chunk(V, F, col, m="matte", bev=.014, hi=.32, grad=.42, ang=38, shade=False):
    """solid from vertices and faces; col: colour or f(centre, normal)"""
    o = make(V, F, smooth_shade=False); me = o.data
    me.materials.clear(); me.materials.append(mat(m)); me.materials.append(mat(m))
    if bev:
        modify(o, "BEVEL", width=bev, segments=1, limit_method="ANGLE", angle_limit=math.radians(ang), material=1)
    me = o.data; co = coords(o); lo, top = co[:, 2].min(), co[:, 2].max()
    for a in list(me.color_attributes):
        me.color_attributes.remove(a)
    at = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    C = np.ones((len(me.loops), 4), np.float32); base = None if callable(col) else A(rgb(col))
    for p in me.polygons:
        b = A(col(A(p.center), A(p.normal))) if base is None else base
        for l in p.loop_indices:
            z = co[me.loops[l].vertex_index][2]; t = grad * (1 - (z - lo) / (top - lo + 1e-6)) ** 1.3
            c = b * (1 - t) + b * SHADE * 2.0 * t
            C[l, :3] = c + (np.minimum(b * 1.9 + .05, 1) - c) * hi if p.material_index == 1 else c
        p.use_smooth = shade
    me.polygons.foreach_set("material_index", [0] * len(me.polygons)); me.materials.pop(index=1)
    at.data.foreach_set("color", np.clip(C, 0, 1).ravel()); me.color_attributes.active_color = at
    ALL.append(o)
    return o


def soft(o, col, m="matte"):
    """a smooth lib.py object (eyeballs) made to match: colours on corners"""
    me = o.data; co = coords(o); c = np.ones((len(co), 4), np.float32); c[:, :3] = col(co) if callable(col) else rgb(col)
    ix = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", ix)
    for a in list(me.color_attributes):
        me.color_attributes.remove(a)
    at = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER"); at.data.foreach_set("color", np.clip(c[ix], 0, 1).ravel()); me.color_attributes.active_color = at
    me.materials.clear(); me.materials.append(mat(m)); ALL.append(o)
    return o


def solid(V, F, thick, *a, **k):
    """chunk from an open sheet; the sheet gets its thickness on the inside"""
    v = make(V, F, smooth_shade=False)
    modify(v, "SOLIDIFY", thickness=thick, offset=-1)
    vv = [tuple(x.co) for x in v.data.vertices]; ff = [tuple(p.vertices) for p in v.data.polygons]; bpy.data.objects.remove(v)
    return chunk(vv, ff, *a, **k)


def loft(R, caps=True, closed=False):
    n = len(R[0]); V = [tuple(p) for r in R for p in r]; m = len(R)
    F = [(j * n + i, j * n + (i + 1) % n, ((j + 1) % m) * n + (i + 1) % n, ((j + 1) % m) * n + i) for j in range(m if closed else m - 1) for i in range(n)]
    if caps and not closed:
        F += [tuple(range(n))[::-1], tuple(range((m - 1) * n, m * n))]
    return V, F


def cham(w, f, b, z, c, dx=0):
    """box section with chamfered corners, front at -f, back at b"""
    return [(x + dx, y, z) for x, y in ((-w + c, -f), (w - c, -f), (w, -f + c), (w, b - c), (w - c, b), (-w + c, b), (-w, b - c), (-w, -f + c))]


def limb(P, R, n=6, flat=1.0, roll=0, up=(0, 1, 0)):
    """faceted sweep through points, no smoothing"""
    P = [A(p, float) for p in P]; o = []
    for i, p in enumerate(P):
        t = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; t /= np.linalg.norm(t)
        u = A(up, float) - t * np.dot(up, t); u /= np.linalg.norm(u); v = np.cross(t, u)
        o.append([p + (v * math.cos(a) + u * math.sin(a) * flat) * R[i] for a in (TAU * k / n + roll for k in range(n))])
    return loft(o)


def slab(poly, d, y=0.0, z=0.0, x=0.0):
    return loft([[(px + x, y + s * d / 2, pz + z) for px, pz in poly] for s in (-1, 1)])


def xf(o, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    return place(o, loc, rot, scale)


def onto(o):
    """f(point, direction) -> (hit, normal) on the surface of an object"""
    t = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get())
    return lambda p, d: t.ray_cast(Vector(p), Vector(d))[:2]


def timber(L, w, t, loc, rot=(0, 0, 0), col=W1, jit=.011, taper=0.0, strokes=2, cut=(0, 0), nails=(), bev=.022, st=5):
    """hewn beam along x with a few painted grain strokes"""
    R = []; tone = random.uniform(.90, 1.10); j = lambda: random.uniform(-jit, jit)
    for i in range(st):
        k = i / (st - 1) - .5; s = 1 + taper * k * 2; e = cut[0] if i == 0 else cut[1] if i == st - 1 else 0
        R.append([(k * L + e * sy * w / 2, sy * w / 2 * s + j(), sz * t / 2 * s + j()) for sy, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    c0, c1 = A(rgb(col)) * tone, A(rgb(CUT))
    new = [chunk(*loft(R), lambda c, n: c1 if abs(n[0]) > .75 else c0, "wood", bev, .42, .22, 50)]
    bpy.context.view_layer.update(); hit = onto(new[0])
    def at(x, q, face):
        p, n = hit(*(((x, -9, q), (0, 1, 0)) if face == "f" else ((x, q, 9), (0, 0, -1))))
        return p + n * .0035 if p else None
    for face, wid in (("f", t), ("t", w)):
        for s in range(strokes):
            ln = L * (random.uniform(.18, .42) if L > 1.5 else random.uniform(.45, .7)); x0 = random.uniform(-L / 2 + .06, L / 2 - .06 - ln)
            q0 = (s + .5) / strokes * wid * .72 - wid * .36 + random.uniform(-.02, .02); m = 7; up, dn = [], []
            for i in range(m):
                u = i / (m - 1); h = .0095 * math.sin(math.pi * u) ** .7 + .0008; q = q0 + min(.010, .010 * (L - .8)) * math.sin(u * 5 + s)
                up.append(at(x0 + ln * u, q + h, face)); dn.append(at(x0 + ln * u, q - h, face))
            if all(up) and all(dn):
                new.append(chunk([tuple(v) for v in up + dn], [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)], GRAIN, "wood", 0, 0, 0))
    for x, q in nails:
        p = at(x, q, "t")
        if p:
            new.append(chunk(*limb([p - Vector((0, 0, .01)), p + Vector((0, 0, .012))], [.024, .018], 6), "#3a3a46", "iron", .004, .4, 0))
    for o in new:
        xf(o, loc, rot)
    return new


def bolt(x, y, z, r=.062):
    chunk(*limb([(x, y + .02, z), (x, y - .022, z)], [r * 1.55, r * 1.42], 4, up=(0, 0, 1), roll=math.pi / 4 + .1), "#34353f", "iron", .008, .45, .3)
    chunk(*limb([(x, y - .02, z), (x, y - .070, z)], [r, r * .8], 6, up=(0, 0, 1), roll=.3), "#5a5c6a", "iron", .010, .5, .3)


def rope(pts, r, closed=False, col="#d9b06c", step=.042, lay=.115):
    """twisted three-strand rope with flat facets"""
    P = catmull(list(pts) + ([pts[0]] if closed else []), 24)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); m = max(3, int(L[-1] / step)); s = np.linspace(0, L[-1], m)
    P = np.column_stack([np.interp(s, L, P[:, i]) for i in range(3)])
    if closed:
        P = P[:-1]
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0) if closed else np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    nr = np.cross(T[0], (0, 0, 1) if abs(T[0][2]) < .9 else (0, 1, 0)); nr /= np.linalg.norm(nr); R = []; turn = TAU / 3 * round(L[-1] / lay)
    for i, p in enumerate(P):
        nr = nr - T[i] * np.dot(nr, T[i]); nr /= np.linalg.norm(nr); B = np.cross(T[i], nr); ph = turn * i / len(P)
        R.append([p + (nr * math.cos(a + ph) + B * math.sin(a + ph)) * r * (1.10 if k % 3 else .70) for k, a in enumerate(TAU * j / 9 for j in range(9))])
    return chunk(*loft(R, closed=closed), col, "matte", 0, 0, .12)


def titan(ch):
    """the game's font for a letter; Blender reads no woff2 (needs fonttools and brotli)"""
    import os, tempfile
    from fontTools.ttLib import TTFont
    name = "titan-one-latin-ext-400-normal" if ord(ch) > 255 else "titan-one-latin-400-normal"; out = os.path.join(tempfile.gettempdir(), name + ".ttf")
    if not os.path.exists(out):
        f = TTFont(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../assets/fonts", name + ".woff2")); f.flavor = None; f.save(out)
    return bpy.data.fonts.load(out, check_existing=True)


def letter(ch, size, thick=.02, col="#2a1220", m="matte"):
    """flat letter facing -Y, centred"""
    cu = bpy.data.curves.new("t", "FONT"); cu.body = ch; cu.size = size; cu.extrude = thick / 2; cu.resolution_u = 2; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    cu.font = titan(ch)
    t = bpy.data.objects.new("t", cu); bpy.context.collection.objects.link(t); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t)
    V = [tuple(v.co) for v in me.vertices]; F = [tuple(p.vertices) for p in me.polygons]
    x = [v[0] for v in V]; y = [v[1] for v in V]; cx, cy = (min(x) + max(x)) / 2, (min(y) + max(y)) / 2
    return chunk([(a - cx, -c, b - cy) for a, b, c in V], F, col, m, 0, 0, 0)


def tile(ch, size=.2, thick=.05, col="#fff6dc"):
    """letter tile facing -Y, centred"""
    h = size / 2; n = len(ALL)
    chunk(*slab([(-h * .86, -h), (h * .86, -h), (h * .86, h), (-h * .86, h)], thick), col, "matte", size * .07, .5, .22)
    xf(letter(ch, size * .92, .012), (0, -thick / 2 - .003, 0))
    return ALL[n:]


def group(name, fn, piv=(0, 0, 0)):
    """everything fn builds becomes one node"""
    n = len(ALL); fn(); o = join(ALL[n:], name); del ALL[n:]; o.name = o.data.name = name; o["piv"] = tuple(map(float, piv))
    return o


def corner_ao(ob, strength=.72):
    me = ob.data; n = len(me.loops); c = np.empty(n * 4, np.float32); me.color_attributes["Col"].data.foreach_get("color", c)
    ao = me.color_attributes.new("AO", "FLOAT_COLOR", "CORNER"); me.color_attributes.active_color = ao
    for o in bpy.context.view_layer.objects:
        o.select_set(o == ob)
    bpy.context.view_layer.objects.active = ob; bpy.ops.object.bake(type="AO", target="VERTEX_COLORS", use_clear=True)
    a = np.empty(n * 4, np.float32); me.color_attributes["AO"].data.foreach_get("color", a)
    f = 1 - strength * (1 - np.clip(a.reshape(-1, 4)[:, :1], 0, 1)); c = c.reshape(-1, 4); c[:, :3] *= np.concatenate([f ** .85, f, f ** .9], 1)
    me.color_attributes.remove(me.color_attributes["AO"]); at = me.color_attributes["Col"]; at.data.foreach_set("color", c.ravel()); me.color_attributes.active_color = at


def bake(sets, samples=24, distance=.45):
    """sets: [(names to bake, names that cast occlusion)]"""
    sc = bpy.context.scene; sc.world = sc.world or bpy.data.worlds.new("w"); sc.world.light_settings.distance = distance; sc.cycles.samples = samples
    obs = {o.name: o for o in bpy.data.objects if o.type == "MESH"}
    for names, near in sets:
        for n in names:
            for k, o in obs.items():
                o.hide_render = not (k == n or k in near)
            corner_ao(obs[n])
    for o in obs.values():
        o.hide_render = False


def finish(obs, path):
    """origins to the pivots, then export"""
    for o in obs:
        pivot(o, tuple(o["piv"])); del o["piv"]
    print("TRIS", tris(obs)); export(obs, path)
