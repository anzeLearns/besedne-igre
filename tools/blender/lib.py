"""Small modelling kit on top of bpy: parametric high-poly primitives, vertex
colours, baked ambient occlusion and glTF export.  Z is up, models face -Y."""
import math, random
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector, Euler, noise

TAU = math.tau


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    return sc


def rgb(h):
    """'#rrggbb' (sRGB) -> linear tuple."""
    if not isinstance(h, str):
        return tuple(h)
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(x * 2 for x in h)
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def mix(a, b, t):
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = np.asarray(t, float)
    if t.ndim:
        t = t[:, None]
    return a * (1 - t) + b * t


def smooth(e0, e1, x):
    t = np.clip((np.asarray(x, float) - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def fbm(co, scale=1.0, octaves=3, seed=0.0):
    off = Vector((seed * 7.1, seed * 3.3, seed * 1.7))
    out = np.empty(len(co))
    for i, c in enumerate(co):
        out[i] = noise.fractal(Vector(c) * scale + off, 1.0, 2.0, octaves)
    return out


# ---------------------------------------------------------------- materials
def material(rough=0.55, metal=0.0, emit=0.0, coat=0.0, sss=0.0, alpha=1.0):
    name = f"m_r{int(rough*100)}_m{int(metal*100)}_e{int(emit*100)}_c{int(coat*100)}_s{int(sss*100)}_a{int(alpha*100)}"
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    a = nt.nodes.new("ShaderNodeVertexColor")
    a.layer_name = "Col"
    nt.links.new(a.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    p.inputs["Coat Weight"].default_value = coat
    p.inputs["Alpha"].default_value = alpha
    if sss:
        p.inputs["Subsurface Weight"].default_value = sss
        p.inputs["Subsurface Scale"].default_value = 0.06
    if emit:
        nt.links.new(a.outputs["Color"], p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value = emit
    return m


# ---------------------------------------------------------------- mesh basics
def coords(ob):
    n = len(ob.data.vertices)
    a = np.empty(n * 3, np.float32)
    ob.data.vertices.foreach_get("co", a)
    return a.reshape(n, 3)


def set_coords(ob, co):
    ob.data.vertices.foreach_set("co", np.asarray(co, np.float32).ravel())
    ob.data.update()


PATTERNS = None                                    # a list: paint() keeps its colour functions for sharpen()


def paint(ob, color):
    """color: hex / linear tuple / f(coords)->(n,3) linear."""
    me = ob.data
    at = me.color_attributes.get("Col") or me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    n = len(me.vertices)
    c = np.ones((n, 4), np.float32)
    c[:, :3] = color(coords(ob)) if callable(color) else rgb(color)
    at.data.foreach_set("color", np.clip(c, 0, 1).ravel())
    me.color_attributes.active_color = at
    me.color_attributes.render_color_index = me.color_attributes.find("Col")
    if PATTERNS is not None:
        if callable(color):
            PATTERNS.append(color)
        for name, kind, prop, v in (("Pid", "INT", "value", np.full(n, len(PATTERNS) if callable(color) else 0, np.int32)), ("Rest", "FLOAT_VECTOR", "vector", coords(ob).ravel())):
            (me.attributes.get(name) or me.attributes.new(name, kind, "POINT")).data.foreach_set(prop, v)
    return ob


def make(verts, faces, color="#cccccc", loc=(0, 0, 0), rot=(0, 0, 0), smooth_shade=True, **mk):
    me = bpy.data.meshes.new("m")
    me.from_pydata([tuple(map(float, v)) for v in verts], [], faces)
    me.validate()
    ob = bpy.data.objects.new("o", me)
    bpy.context.collection.objects.link(ob)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [smooth_shade] * len(me.polygons))
    me.materials.append(material(**mk))
    paint(ob, color)
    return place(ob, loc, rot)


def place(ob, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    """Bake a transform into the mesh (degrees)."""
    s = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    m = Matrix.LocRotScale(Vector(loc), Euler([math.radians(r) for r in rot]), Vector(s))
    ob.data.transform(m)
    if m.determinant() < 0:
        ob.data.flip_normals()
    ob.data.update()
    return ob


def grid(fn, nu, nv, wrap_u=False, wrap_v=False, **k):
    us = np.linspace(0, 1, nu + 1)
    vs = np.linspace(0, 1, nv + 1)
    verts = [fn(u, v) for v in vs for u in us]
    w = nu + 1
    faces = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(nv) for i in range(nu)]
    return make(verts, faces, **k)


def _sp(x, e):
    return math.copysign(abs(x) ** e, x)


def ell(r, loc=(0, 0, 0), color="#ccc", rot=(0, 0, 0), e1=1.0, e2=1.0, n=40, **k):
    """Super-ellipsoid; e<1 gets boxier."""
    r = (r, r, r) if isinstance(r, (int, float)) else r

    def f(u, v):
        th, ph = u * TAU, (v - 0.5) * math.pi
        c = _sp(math.cos(ph), e1)
        return (r[0] * c * _sp(math.cos(th), e2), r[1] * c * _sp(math.sin(th), e2), r[2] * _sp(math.sin(ph), e1))
    return grid(f, n, n // 2 + 2, color=color, loc=loc, rot=rot, **k)


def catmull(pts, sub):
    p = [np.asarray(x, float) for x in pts]
    p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    out = []
    for i in range(1, len(p) - 2):
        for s in range(sub):
            t = s / sub
            a, b, c, d = p[i - 1:i + 3]
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(p[-2])
    return np.array(out)


def lathe(profile, color="#ccc", seg=64, sub=6, sharp=False, **k):
    """profile: [(radius, z), ...] revolved round Z."""
    pr = np.array(profile, float) if sharp else catmull(profile, sub)
    pr[:, 0] = np.maximum(pr[:, 0], 0)
    n = len(pr) - 1

    def f(u, v):
        r, z = pr[int(round(v * n))]
        return (r * math.cos(u * TAU), r * math.sin(u * TAU), z)
    return grid(f, seg, n, color=color, **k)


def tube(pts, radius, color="#ccc", seg=14, sub=8, caps=True, flat=1.0, closed=False, twist=None, **k):
    """Swept tube through control points; radius scalar or per control point."""
    P = catmull(list(pts) + ([pts[0]] if closed else []), sub)
    rr = [radius] * len(pts) if isinstance(radius, (int, float)) else list(radius)
    if closed:
        rr = rr + [rr[0]]
    R = catmull([(r, 0) for r in rr], sub)[:, 0]
    n = len(P)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12
    nrm = np.cross(T[0], (0, 0, 1) if abs(T[0][2]) < 0.9 else (0, 1, 0))
    nrm /= np.linalg.norm(nrm)
    rings = []

    def ring(c, r, N, B, i):
        out = []
        for j in range(seg):
            a = TAU * j / seg
            rad = r * (twist(i / (n - 1), a) if twist else 1)
            out.append(c + N * math.cos(a) * rad + B * math.sin(a) * rad * flat)
        return out
    for i in range(n):
        nrm = nrm - T[i] * np.dot(nrm, T[i])
        nrm /= np.linalg.norm(nrm) + 1e-12
        B = np.cross(T[i], nrm)
        if caps and not closed and i == 0:
            for a in (80, 60, 40, 20):
                t = math.radians(a)
                rings.append(ring(P[0] - T[0] * R[0] * math.sin(t), R[0] * math.cos(t), nrm, B, i))
        rings.append(ring(P[i], R[i], nrm, B, i))
        if caps and not closed and i == n - 1:
            for a in (20, 40, 60, 80):
                t = math.radians(a)
                rings.append(ring(P[i] + T[i] * R[i] * math.sin(t), R[i] * math.cos(t), nrm, B, i))
    verts = [v for r in rings for v in r]
    faces = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i)
             for j in range(len(rings) - 1) for i in range(seg)]
    if not closed:
        faces.append(tuple(range(seg)))
        faces.append(tuple(range(len(verts) - seg, len(verts))))
    return make(verts, faces, color=color, **k)


def modify(ob, kind, **props):
    m = ob.modifiers.new("x", kind)
    for a, v in props.items():
        setattr(m, a, v)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear()
    old = ob.data
    ob.data = me
    bpy.data.meshes.remove(old)
    return ob


def box(size, loc=(0, 0, 0), color="#ccc", rot=(0, 0, 0), bev=0.04, seg=4, dens=0, **k):
    """Rounded box; dens = max edge length for displaceable meshes."""
    x, y, z = [s / 2 for s in size]
    v = [(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    ob = make(v, f, color=color, **k)
    if bev:
        modify(ob, "BEVEL", width=min(bev, x * .98, y * .98, z * .98), segments=seg, harden_normals=False, limit_method="NONE")
    if dens:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        for _ in range(9):
            e = [e for e in bm.edges if e.calc_length() > dens]
            if not e:
                break
            bmesh.ops.subdivide_edges(bm, edges=e, cuts=1, use_grid_fill=True)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        bm.to_mesh(ob.data)
        bm.free()
    ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    if not dens and bev:
        modify(ob, "WEIGHTED_NORMAL", keep_sharp=False)
    paint(ob, color)
    return place(ob, loc, rot)


def prism(poly, depth, color="#ccc", bev=0.03, loc=(0, 0, 0), rot=(0, 0, 0), holes=(), spline=False, bseg=4, **k):
    """2D outline (x,z) extruded along Y with rounded edges."""
    cu = bpy.data.curves.new("c", "CURVE")
    cu.dimensions = "2D"
    cu.fill_mode = "BOTH"
    cu.extrude = max(depth / 2 - bev, 0.0005)
    cu.bevel_depth = bev
    cu.bevel_resolution = bseg
    cu.offset = -bev
    for pts in [poly, *holes]:
        pts = catmull(list(pts) + [pts[0]], 8)[:-1] if spline else pts
        s = cu.splines.new("POLY")
        s.points.add(len(pts) - 1)
        for q, p in zip(s.points, pts):
            q.co = (p[0], p[1], 0, 1)
        s.use_cyclic_u = True
    tmp = bpy.data.objects.new("c", cu)
    bpy.context.collection.objects.link(tmp)
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    ob = bpy.data.objects.new("o", me)
    bpy.context.collection.objects.link(ob)
    me.materials.clear()
    me.materials.append(material(**k))
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    try:
        me.set_sharp_from_angle(angle=math.radians(35))
    except Exception:
        pass
    paint(ob, color)
    place(ob, rot=(90, 0, 0))
    return place(ob, loc, rot)


def deform(ob, fn):
    co = coords(ob)
    set_coords(ob, fn(co.copy()))
    return ob


def displace(ob, amt, scale=3.0, octaves=3, seed=0.0):
    me = ob.data
    n = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("normal", n)
    co = coords(ob)
    set_coords(ob, co + n.reshape(-1, 3) * (fbm(co, scale, octaves, seed) * amt)[:, None])
    return ob


def join(obs, name="o"):
    obs = [o for o in obs if o]
    act = obs[0]
    if len(obs) > 1:
        with bpy.context.temp_override(active_object=act, object=act, selected_objects=obs, selected_editable_objects=obs):
            bpy.ops.object.join()
    act.name = name
    act.data.name = name
    return act


def remesh(ob, voxel, smooth_it=6, color=None):
    """Union overlapping shells to one organic surface."""
    mats = list(ob.data.materials)[:1]
    modify(ob, "REMESH", mode="VOXEL", voxel_size=voxel, use_smooth_shade=True)
    modify(ob, "SMOOTH", factor=0.5, iterations=smooth_it)
    ob.data.materials.clear()
    ob.data.materials.append(mats[0])
    if color is not None:
        paint(ob, color)
    return ob


def copy(ob, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    o = ob.copy()
    o.data = ob.data.copy()
    bpy.context.collection.objects.link(o)
    return place(o, loc, rot, scale)


def mirror(ob):
    return copy(ob, scale=(-1, 1, 1))


def pivot(ob, p):
    """Move object origin to p, keeping the geometry where it is."""
    ob.data.transform(Matrix.Translation(-Vector(p)))
    ob.location = p
    return ob


def tris(obs):
    n = 0
    for o in obs:
        o.data.calc_loop_triangles()
        n += len(o.data.loop_triangles)
    return n


# ---------------------------------------------------------------- bake + export
def bake_ao(obs, strength=0.75, distance=0.6, samples=48):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = samples
    if not sc.world:
        sc.world = bpy.data.worlds.new("w")
    sc.world.light_settings.distance = distance
    for ob in obs:
        me = ob.data
        base = np.empty(len(me.vertices) * 4, np.float32)
        me.color_attributes["Col"].data.foreach_get("color", base)
        ao = me.color_attributes.new("AO", "FLOAT_COLOR", "POINT")
        me.color_attributes.active_color = ao
        for o in bpy.context.view_layer.objects:
            o.select_set(o == ob)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.bake(type="AO", target="VERTEX_COLORS", use_clear=True)
        a = np.empty(len(me.vertices) * 4, np.float32)
        me.color_attributes["AO"].data.foreach_get("color", a)
        a = a.reshape(-1, 4)[:, :1]
        base = base.reshape(-1, 4)
        # tinted occlusion keeps saturated shadows instead of grey dirt
        f = 1 - strength * (1 - np.clip(a, 0, 1))
        base[:, :3] = base[:, :3] * np.concatenate([f ** 0.8, f, f ** 1.05], axis=1)
        me.color_attributes.remove(me.color_attributes["AO"])
        c = me.color_attributes["Col"]
        c.data.foreach_set("color", base.ravel())
        me.color_attributes.active_color = c


def export(obs, path):
    for o in bpy.context.view_layer.objects:
        o.select_set(o in obs)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True,
                              export_vertex_color="ACTIVE", export_all_vertex_colors=False,
                              export_materials="EXPORT", export_animations=False, export_texcoords=False)


def preview(path, cam=(0, -8, 2), look=(0, 0, 1.5), fov=30, res=(700, 900), samples=32, bg="#9fc4d8"):
    sc = bpy.context.scene
    c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    bpy.context.collection.objects.link(c)
    c.data.angle = math.radians(fov)
    c.location = cam
    c.rotation_euler = (Vector(look) - Vector(cam)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = c
    if not sc.world:
        sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    b = sc.world.node_tree.nodes.get("Background") or sc.world.node_tree.nodes.new("ShaderNodeBackground")
    b.inputs[0].default_value = (*rgb(bg), 1)
    b.inputs[1].default_value = 0.8
    s = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    s.data.energy = 3.2
    s.data.angle = 0.15
    s.rotation_euler = (math.radians(48), math.radians(-12), math.radians(-35))
    bpy.context.collection.objects.link(s)
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


# ---------------------------------------------------------------- sharp patterns
def srgbish(c):
    return np.sqrt(np.clip(c, 0, 1))


def corner_attr(me, name, prop, n):
    a = np.empty(len(me.vertices) * n, np.float32 if n > 1 else np.int32)
    me.attributes[name].data.foreach_get(prop, a)
    return a.reshape(-1, n) if n > 1 else a


def sharpen(ob, px, least=.8, steps=16, step=.1):
    """Colours live on the vertices, so the edge of a painted pattern is as jagged as the mesh is coarse.
    Cut the triangles there, and only there, until a side is shorter than `least` pixels, and ask the
    colour function again.  Thin lines are followed from there through triangles whose corners all miss them.  The new vertices lie on the old faces and take over their normals: the shape
    stays the same.  px = pixels per unit of the mesh.  Needs PATTERNS switched on while modelling."""
    me = ob.data
    if "Pid" not in me.attributes or "Rest" not in me.attributes or "Col" not in me.color_attributes or me.color_attributes["Col"].domain != "POINT":
        return 0                                          # colours per face (carved.py) have sharp borders already
    pid = corner_attr(me, "Pid", "value", 1)
    rest = corner_attr(me, "Rest", "vector", 3)
    col = corner_attr(me, "Col", "color", 4)
    state = random.getstate(), np.random.get_state()

    def ask(q, p):
        out = np.full((len(q), 3), np.nan)
        for i in np.unique(p[p > 0]):
            s = p == i
            try:
                out[s] = np.clip(PATTERNS[i - 1](q[s].copy()), 0, 1)
            except Exception:
                pass
        return out
    # only patterns that give the colours of today again (nothing random, nothing painted over)
    now = ask(rest, pid)
    good = np.abs(now - col[:, :3]).max(1) < 2e-3
    for i in np.unique(pid[pid > 0]):
        s = pid == i
        if good[s].mean() < .999:
            pid[s] = 0
    if not (pid > 0).any():
        random.setstate(state[0]); np.random.set_state(state[1])
        return 0
    co = coords(ob).astype(float)
    me.calc_loop_triangles()
    m = len(me.loop_triangles)
    tri = np.empty(m * 3, np.int32); me.loop_triangles.foreach_get("vertices", tri); tri = tri.reshape(-1, 3)
    lo = np.empty(m * 3, np.int32); me.loop_triangles.foreach_get("loops", lo)
    po = np.empty(m, np.int32); me.loop_triangles.foreach_get("polygon_index", po)
    nl = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", nl)
    nor = nl.reshape(-1, 3)[lo].reshape(-1, 3, 3).astype(float)
    mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", mi); mi = mi[po]
    was = len(tri); hot = np.zeros(len(co), bool); plain = np.empty(0, np.int64)
    for _ in range(steps):
        e = np.stack([tri, np.roll(tri, -1, 1)], 2)                       # side k: corner k to corner k + 1
        key = np.sort(e.reshape(-1, 2), 1)
        ed, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.reshape(-1, 3)
        a, b = ed.T
        side = np.linalg.norm(co[a] - co[b], axis=1) * px; can = (pid[a] == pid[b]) & (pid[a] > 0) & (side > least)
        cut = can & (np.abs(srgbish(col[a, :3]) - srgbish(col[b, :3])).max(1) > step)
        near = np.zeros(len(ed), bool); near[inv[hot[tri].any(1)]] = True; near &= can & ~cut & (side > 2 * least)
        near = np.flatnonzero(near); name = a[near].astype(np.int64) << 32 | b[near]; new = ~np.isin(name, plain); near, name = near[new], name[new]
        if len(near):                                     # sides that look plain from both ends
            far = np.zeros(len(near))
            for f in (.25, .5, .75):
                far = np.maximum(far, np.abs(srgbish(ask(rest[a[near]] * (1 - f) + rest[b[near]] * f, pid[a[near]])) - srgbish(col[a[near], :3] * (1 - f) + col[b[near], :3] * f)).max(1))
            plain = np.concatenate([plain, name[far <= step]]); near = near[far > step]
        w = np.flatnonzero(cut)
        if not len(w) and not len(near):
            break
        a, b = a[w], b[w]
        r = (rest[a] + rest[b]) / 2
        c = ask(r, pid[a])
        # a plain gradient is fine as it is
        bent = np.abs(srgbish(c) - srgbish((col[a, :3] + col[b, :3]) / 2)).max(1) > step * .4
        w = np.concatenate([w[bent], near])
        if len(near):
            a, b = ed[near].T; q = (rest[a] + rest[b]) / 2; r, c = np.vstack([r[bent], q]), np.vstack([c[bent], ask(q, pid[a])])
        else:
            r, c = r[bent], c[bent]
        a, b = ed[w].T
        if not len(w):
            break
        new = np.full(len(ed), -1); new[w] = len(co) + np.arange(len(w))
        co = np.vstack([co, (co[a] + co[b]) / 2]); rest = np.vstack([rest, r]); pid = np.concatenate([pid, pid[a]]); hot = np.concatenate([hot, np.ones(len(w), bool)])
        col = np.vstack([col, np.column_stack([c, np.ones(len(c))])])
        mid = new[inv]; k = (mid >= 0).sum(1)
        T, N, M = [tri[k == 0]], [nor[k == 0]], [mi[k == 0]]

        def turned(s, first):
            i = (first[:, None] + np.arange(3)) % 3
            return np.take_along_axis(tri[s], i, 1), np.take_along_axis(mid[s], i, 1), np.take_along_axis(nor[s], i[..., None], 1)

        def add(s, pts, nrm, faces):
            for f in faces:
                T.append(np.stack([pts[q] for q in f], 1)); N.append(np.stack([nrm[q] for q in f], 1)); M.append(mi[s])
        for n in (1, 2, 3):
            s = k == n
            if not s.any():
                continue
            first = np.argmax(mid[s] >= 0, 1) if n == 1 else (np.argmin(mid[s] >= 0, 1) + 1) % 3 if n == 2 else np.zeros(s.sum(), int)
            t, h, q = turned(s, first)
            pts = [t[:, 0], t[:, 1], t[:, 2], h[:, 0], h[:, 1], h[:, 2]]
            nrm = [q[:, 0], q[:, 1], q[:, 2], (q[:, 0] + q[:, 1]) / 2, (q[:, 1] + q[:, 2]) / 2, (q[:, 2] + q[:, 0]) / 2]
            add(s, pts, nrm, {1: [(0, 3, 2), (3, 1, 2)], 2: [(3, 1, 4), (0, 3, 4), (0, 4, 2)], 3: [(0, 3, 5), (3, 1, 4), (5, 4, 2), (3, 4, 5)]}[n])
        tri, nor, mi = np.vstack(T), np.concatenate(N), np.concatenate(M)
    random.setstate(state[0]); np.random.set_state(state[1])
    if len(tri) == was:
        return 0
    out = bpy.data.meshes.new(me.name + "-sharp")
    out.vertices.add(len(co)); out.vertices.foreach_set("co", co.astype(np.float32).ravel())
    out.loops.add(len(tri) * 3); out.loops.foreach_set("vertex_index", tri.astype(np.int32).ravel())
    out.polygons.add(len(tri)); out.polygons.foreach_set("loop_start", np.arange(0, len(tri) * 3, 3, dtype=np.int32))
    for t in me.materials:
        out.materials.append(t)
    out.polygons.foreach_set("material_index", mi.astype(np.int32)); out.polygons.foreach_set("use_smooth", np.ones(len(tri), bool))
    out.update(calc_edges=True)
    at = out.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", col.astype(np.float32).ravel())
    out.color_attributes.active_color = at; out.color_attributes.render_color_index = 0
    nor /= np.linalg.norm(nor, axis=2, keepdims=True) + 1e-12
    out.normals_split_custom_set(nor.reshape(-1, 3).tolist())
    me.user_remap(out)                                                    # all copies of the thing
    return len(tri) - was
