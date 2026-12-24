"""Category worlds: Cycles plates + depth.  python worlds.py out_dir world[,world] [L|P|LP] [scale] [samples] [look|base|things|all|thing+thing|patch:x0,y0,x1,y1]
A patch (shares of the picture) is drawn anew and laid into the raw picture that is already there.
The pictures of the game: L with scale 1.275 and 32 samples, P with .85 and 64, both with everything ("all").
plates.py makes both sizes of L from the big one.

The camera is level (no pitch) with lens shift, so the game can rebuild exactly
the same projection for any crop:  camera at (0,-11,2.1), image plane at y=0.
It stands close, so it sees far to the sides behind the stage: a world has to be full there as well."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import items as I
from items import vgrad, noisy, ring, circ, star_pts, tree, pine, house

D, CZ = 11.0, 2.1
WINDOWS = {"L": (-3.52, 8.21, -1.32, 5.28, 2560, 1440), "P": (-2.8125, 2.8125, -4.5, 5.5, 1440, 2560)}
R = random.Random(11)
FOG = None


def inst(ob, loc, rz=0, s=1.0, rx=0, ry=0):
    o = ob.copy()
    bpy.context.collection.objects.link(o)
    o.hide_render = False
    o.location = loc
    o.rotation_euler = [math.radians(a) for a in (rx, ry, rz)]
    o.scale = (s,) * 3 if isinstance(s, (int, float)) else s
    return o


def lib_(ob):
    ob.hide_render = True
    return ob


_c = {}


def item(name):
    if name not in _c:
        cat = next(c for c, d in I.CATS.items() if name in d)
        o = I.build(cat, name)
        z = coords(o)[:, 2].min()
        place(o, (0, 0, -z))                       # stand on the ground
        _c[name] = lib_(o)
    return _c[name]


def sky(top, hor, low=None, strength=1.0, mid=None):
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    ra = nt.nodes.new("ShaderNodeValToRGB")
    mp = nt.nodes.new("ShaderNodeMapRange")
    sx = nt.nodes.new("ShaderNodeSeparateXYZ")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Generated"], sx.inputs[0])
    nt.links.new(sx.outputs["Z"], mp.inputs["Value"])
    mp.inputs["From Min"].default_value = -.05
    mp.inputs["From Max"].default_value = .24
    nt.links.new(mp.outputs[0], ra.inputs[0])
    nt.links.new(ra.outputs[0], bg.inputs[0])
    nt.links.new(bg.outputs[0], out.inputs[0])
    e = ra.color_ramp.elements
    e[0].position, e[0].color = .10, (*rgb(low or hor), 1)
    e[1].position, e[1].color = 1, (*rgb(top), 1)
    m = e.new(.30); m.color = (*rgb(hor), 1)
    if mid:
        m = e.new(.60); m.color = (*rgb(mid), 1)
    bg.inputs[1].default_value = strength


def sun(energy, el, az, color="#fff1d6", angle=3):
    s = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    s.data.energy, s.data.color, s.data.angle = energy, rgb(color), math.radians(angle)
    d = Vector((math.sin(math.radians(az)) * math.cos(math.radians(el)), -math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el))))
    s.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    bpy.context.collection.objects.link(s)


def light(loc, power, color, size=.3, spot=None):
    l = bpy.data.objects.new("l", bpy.data.lights.new("l", "POINT"))
    l.data.energy, l.data.color, l.data.shadow_soft_size = power, rgb(color), size
    l.location = loc
    bpy.context.collection.objects.link(l)
    return l


def area(loc, look, power, color, size):
    l = bpy.data.objects.new("a", bpy.data.lights.new("a", "AREA"))
    l.data.energy, l.data.color, l.data.size = power, rgb(color), size
    l.location = loc
    l.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.collection.objects.link(l)


def _n(x, y, s, seed=0, o=3):
    return noise.fractal(Vector((x * s, y * s, seed * 9.7)), 1, 2, o)


def terrain(h, color, x0=-46, x1=64, y0=-14, y1=70, nx=420, ny=380, **k):
    """grid denser near the camera"""
    ys = y0 + (y1 - y0) * np.linspace(0, 1, ny + 1) ** 1.6
    xs = np.linspace(-1, 1, nx + 1)
    xs = np.sign(xs) * np.abs(xs) ** 1.7
    xs = np.where(xs < 0, -xs * x0, xs * x1)
    v = [(x, y, h(x, y)) for y in ys for x in xs]
    w = nx + 1
    f = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(ny) for i in range(nx)]
    return make(v, f, color=color, **k)


def clearing(x, y, r0=3.6, r1=7.5):
    """0 inside the stage clearing, 1 outside"""
    d = math.hypot(x * .85, (y + .5) * (1 if y > 0 else .55))
    return float(smooth(r0, r1, d))


def scatter(obs, n, h, xr, yr, s=(.8, 1.2), keep=lambda x, y: True, sink=0.0, tilt=0):
    k = t = 0
    while k < n and t < n * 30:
        t += 1
        x, y = R.uniform(*xr), R.uniform(*yr)
        dep = (y + D) / D
        if x < -3.9 * dep - 1 or x > 8.6 * dep + 1 or not keep(x, y):
            continue
        inst(R.choice(obs), (x, y, h(x, y) - sink), R.uniform(0, 360), R.uniform(*s), R.uniform(-tilt, tilt), R.uniform(-tilt, tilt))
        k += 1


def tuft(cols, n=11, h=.30, w=.013):
    o = []
    for _ in range(n):
        a, r, hh = R.uniform(0, TAU), R.uniform(0, .07), h * R.uniform(.55, 1)
        c, s = math.cos(a), math.sin(a)
        o.append(tube([(r * c, r * s, -.03), ((r + .03) * c, (r + .03) * s, hh * .6), ((r + .11) * c, (r + .11) * s, hh)], [w, w * .8, .001], mix(rgb(cols[0]), rgb(cols[1]), R.random()), seg=4, sub=3, rough=.6))
    return lib_(join(o))


def flower(c, ctr="#ffd23f", h=.22, emit=0.0):
    o = [tube([(0, 0, 0), (.01, 0, h)], .008, "#4c9c33", seg=6, sub=2)]
    for k in range(6):
        a = TAU * k / 6
        o.append(ell((.045, .026, .010), (.045 * math.cos(a), .045 * math.sin(a), h + .012), c, n=12, rot=(0, -20, math.degrees(a)), emit=emit))
    o.append(ell((.024, .024, .016), (0, 0, h + .015), ctr, n=12, emit=emit))
    return lib_(join(o))


def cloud(seed, c1="#ffffff", c2="#dfeaf8", n=16, flat=.55, emit=0.0):
    r = random.Random(seed)
    b = []
    for i in range(n):
        x = r.uniform(-1, 1)
        s = .42 * (1 - .62 * abs(x)) * r.uniform(.75, 1.15)
        b.append(ell((s, s * .8, s), (x * 1.15, r.uniform(-.25, .25), s * .55 + r.uniform(0, .20) * (1 - abs(x))), n=24))
    o = remesh(join(b), .035, 5)
    deform(o, lambda q: np.column_stack([q[:, 0], q[:, 1], np.where(q[:, 2] < 0, q[:, 2] * .3, q[:, 2])]) * (1, 1, flat / .55))
    displace(o, .05, 5, 3, seed)
    o.data.materials[0] = material(rough=1, emit=emit)
    paint(o, vgrad(c2, c1, -.05, .45))
    return lib_(o)


def rocks(c1, c2, n=4):
    o = []
    for i in range(n):
        e = ell((.3, .24, .20), n=40, rough=.9, e1=.7, e2=.7); displace(e, .16, 3.2, 4, i + 2); paint(e, noisy(c1, c2, 6, 1.1)); o.append(lib_(e))
    return o


def mountain(seed, c_rock, c_dark, c_snow, h=10, w=9, snow=.45):
    def f(x, y):
        r = math.hypot(x, y) / w
        n = noise.ridged_multi_fractal(Vector((x * .22, y * .22, seed * 5.1)), 1.0, 2.1, 5, 1.0, 2.0)
        return max(0, (1 - r)) ** 1.15 * h * (.62 + .30 * n) - .3
    g = grid(lambda u, v: ((u - .5) * 2 * w, (v - .5) * 2 * w, f((u - .5) * 2 * w, (v - .5) * 2 * w)), 150, 150, rough=.95)
    me = g.data
    nn = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("normal", nn); nz = np.abs(nn.reshape(-1, 3)[:, 2])
    n = fbm(coords(g), .8, 4, seed)
    paint(g, lambda q: mix(mix(np.tile(np.array(rgb(c_rock)), (len(q), 1)), rgb(c_dark), np.clip(.4 + n, 0, 1)), rgb(c_snow), smooth(snow - .06, snow + .10, q[:, 2] / h + .16 * n) * smooth(.35, .62, nz)))
    return lib_(g)


def cobble(x, y, s=1.8):
    p = Vector((x * s, y * s, 0))
    d, _ = noise.voronoi(p)
    return d[1] - d[0], noise.cell(p * 1.0)


# =============================================================== worlds
def hrana():
    return __import__("hrana").world()


def zival():
    return __import__("zival").world()


def predmet():
    return __import__("predmet").world()


def isle(seed):
    """the floating island under a small landmark (spots.py)"""
    return __import__("drzava").isle(seed)


def drzava():
    """the islands in the sky live in a file of their own"""
    return __import__("drzava").world()


def poklic():
    """the square of the craftsmen lives in a file of its own"""
    return __import__("poklic").world()


def mesto():
    """the lake town lives in a file of its own"""
    return __import__("mesto").world()


def _own(name):
    """the graveyard and the towns of the bosses live in files of their own"""
    return lambda: __import__(name).world()


W_ = dict(postaja=_own("postaja"), prelaz=_own("prelaz"), obracun=_own("obracun"), izziv=_own("izziv"), hrana=hrana, zival=zival, predmet=predmet, drzava=drzava, poklic=poklic, mesto=mesto)


def fine(sc, px):
    """sharp edges for the painted patterns; px = pixels per unit at the distance D"""
    import time
    t = time.time(); most = {}
    for o in sc.objects:
        if o.type != "MESH": continue
        d = min((o.matrix_world @ Vector(c)).y for c in o.bound_box) + D
        most[o.data] = max(most.get(o.data, 0), px * D / max(d, 4) * max(o.matrix_world.to_scale()))
    n = {}
    for me, k in most.items():
        o = next(o for o in sc.objects if o.type == "MESH" and o.data == me); m = sharpen(o, k)
        if m: n[o.name] = m
    print("SHARP", len(n), "meshes", sum(n.values()), "triangles", f"{time.time() - t:.0f}s", sorted(n.items(), key=lambda i: -i[1])[:12], flush=True)


def render(name, outd, which, scale, samples, what="all"):
    import json
    import lib; lib.PATTERNS = [] if scale > 1.2 else None      # the big pictures show how coarse a painted mesh is
    sc = reset(); _c.clear(); random.seed(3); np.random.seed(3); R.seed(11)
    info = W_[name]()
    # low prop so stage objects never cover library originals
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); bpy.context.collection.objects.link(cam); sc.camera = cam
    cam.location = (0, -D, CZ); cam.rotation_euler = (math.radians(90), 0, 0); cam.data.clip_end = 400
    sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transparent_max_bounces = 6; sc.cycles.sample_clamp_indirect = 4; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .03
    sc.render.use_persistent_data = True
    dm = bpy.data.materials.new("depth"); dm.use_nodes = True; nt = dm.node_tree; nt.nodes.clear()
    cd = nt.nodes.new("ShaderNodeCameraData"); dv = nt.nodes.new("ShaderNodeMath"); dv.operation = "DIVIDE"; dv.inputs[0].default_value = D / 4; em = nt.nodes.new("ShaderNodeEmission"); ou = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(cd.outputs["View Z Depth"], dv.inputs[1]); nt.links.new(dv.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], ou.inputs[0])
    vl = sc.view_layers[0]
    import spots as P
    info["rects"] = json.load(open(f"{outd}/{name}.json")).get("rects", {}) if os.path.exists(f"{outd}/{name}.json") else {}

    def shoot(to, pre):
        """the picture and its depth: (D / z) / 4, sky = 0"""
        sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - High Contrast"; sc.view_settings.exposure = info.get("ev", .25); vl.material_override = None
        sc.render.image_settings.color_depth = "8"; sc.render.filepath = f"{pre}-raw.png"; bpy.ops.render.render(write_still=True)
        sc.cycles.samples = 4; sc.cycles.use_denoising = False; sc.view_settings.view_transform = "Raw"; sc.view_settings.look = "None"; sc.view_settings.exposure = 0; vl.material_override = dm; old = sc.world; sc.world = None; veils = [o for o in sc.objects if o.name[:4] == "veil" and not o.hide_render]          # mist and beams have no depth
        for o in veils: o.hide_render = True
        sc.render.image_settings.color_depth = "16"; sc.render.filepath = f"{pre}-depth.png"; bpy.ops.render.render(write_still=True); sc.world = old
        for o in veils: o.hide_render = False
        print("PLATE", pre, flush=True)

    def border(x, y, X, Y): sc.render.use_border = True; sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = x / rw, X / rw, 1 - Y / rh, 1 - y / rh

    for v in which:
        x0, x1, z0, z1, rw, rh = WINDOWS[v]; rw, rh = round(rw * scale), round(rh * scale); big = max(x1 - x0, z1 - z0)
        cam.data.sensor_fit = "AUTO"; cam.data.angle = 2 * math.atan(big / 2 / D); cam.data.shift_x = ((x0 + x1) / 2) / big; cam.data.shift_y = ((z0 + z1) / 2 - CZ) / big
        sc.render.resolution_x, sc.render.resolution_y = rw, rh; sc.render.resolution_percentage = 100; sc.render.image_settings.file_format = "PNG"
        gone = P.sweep(v); things = P.build(name, v) if name in P.SPOTS and what != "base" and what[:5] != "patch" else []
        if scale > 1.2: bpy.context.view_layer.update(); fine(sc, rw / (x1 - x0))
        if what == "look":                                 # everything at once, for a quick look
            for _, o, _ in things: o.hide_render = False
        if what in ("look", "base", "all"): shoot(v, f"{outd}/{name}-{v}")
        if what[:5] == "patch":
            from PIL import Image, ImageFilter
            x, y, X, Y = [round(float(k) * n) for k, n in zip(what[6:].split(","), (rw, rh, rw, rh))]; pre = f"{outd}/{name}-{v}"; border(x, y, X, Y); shoot(v, pre + "-patch"); sc.render.use_border = False
            soft = Image.new("L", (rw, rh)); e = 10; soft.paste(255, (x + e if x else 0, y + e if y else 0, X - e if X < rw else rw, Y - e if Y < rh else rh)); soft = soft.filter(ImageFilter.GaussianBlur(3))
            old = Image.open(f"{pre}-raw.png").convert("RGB"); old.paste(Image.open(f"{pre}-patch-raw.png").convert("RGB"), (0, 0), soft); old.save(f"{pre}-raw.png")
            old = Image.open(f"{pre}-depth.png"); old.paste(Image.open(f"{pre}-patch-depth.png").convert(old.mode).crop((x, y, X, Y)), (x, y)); old.save(f"{pre}-depth.png")
        info["rects"][v] = info["rects"].get(v, {})
        for n, o, r in things if what != "look" else []:
            if what[:5] == "patch" or what not in ("all", "things") and n not in what.split("+"): continue
            # whole blocks of 8 pixels (12 in the big picture), so that the depth map (a quarter of the size) fits as well
            px = rw / (x1 - x0); n8 = 12 if scale > 1.2 else 8; a = [max(0, int((r[0] - x0) * px) // n8 * n8), max(0, int((z1 - r[3]) * px) // n8 * n8)]; b = [min(rw // n8 * n8, -(-int((r[1] - x0) * px) // n8) * n8), min(rh // n8 * n8, -(-int((z1 - r[2]) * px) // n8) * n8)]
            border(*a, *b)
            o.hide_render = False; shoot(v, f"{outd}/{name}-{v}-{n}"); o.hide_render = True; sc.render.use_border = False; info["rects"][v][n] = [*a, *b]
        for _, o, _ in things: bpy.data.objects.remove(o)
        for o in gone: o.hide_render = False
    json.dump(info, open(f"{outd}/{name}.json", "w"))


if __name__ == "__main__":
    o = os.path.abspath(sys.argv[1]); os.makedirs(o, exist_ok=True)
    for n in sys.argv[2].split(","):
        render(n, o, sys.argv[3] if len(sys.argv) > 3 else "LP", float(sys.argv[4]) if len(sys.argv) > 4 else 1, int(sys.argv[5]) if len(sys.argv) > 5 else 128, sys.argv[6] if len(sys.argv) > 6 else "all")
