"""Category worlds: Cycles plates + depth.  python worlds.py out_dir world[,world] [L|P|LP] [scale] [samples] [look|base|things|all|thing+thing|cut|patch:x0,y0,x1,y1]
A patch (shares of the picture) is drawn anew and laid into the raw picture that is already there.
For big screens, landscape only: scale 1.275 and half the samples, first base, then cut (the things, each
only in its place from spots.js), then plates.py with hd.
The plates of the game: scale .85 for the worlds with things in them (spots.py), 1 for the others.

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
    sky("#3fb4ee", "#bfeaf7", "#fff0d8", 1.0, "#7dd3f5")
    sun(3.3, 42, -38, "#fff0cf", 4)
    # frosting hills
    def h(x, y):
        c = clearing(x, y, 3.8, 9)
        z = c * (.55 * _n(x, y, .16, 1) + .25 + (.075 * max(0, y - 5)) + 1.4 * max(0, _n(x, y, .06, 4)))
        return z
    def col(q):
        n = fbm(q, .35, 3, 2)
        c = mix(np.tile(np.array(rgb("#a7dd6a")), (len(q), 1)), rgb("#6fc04a"), np.clip(.5 + n, 0, 1))
        c = mix(c, rgb("#ffd9e6"), smooth(9, 24, q[:, 1]) * .85)
        d = np.hypot(q[:, 0] * .8, (q[:, 1] + .6) * .9) + .5 * fbm(q, .8, 2, 6)                           # biscuit clearing
        return mix(c, rgb("#f0c98c"), smooth(4.2, 3.7, d))
    terrain(h, col, rough=.75)
    # biscuits forming a path
    bis = []
    for i in range(3):
        b = lathe([(0, .06), (.34, .06), (.42, .02), (.40, -.06), (0, -.06)], seg=50, sub=5, rough=.8); displace(b, .03, 6, 2, i); paint(b, noisy("#d99a4e", "#b87431", 6))
        cps = [ell((.045, .045, .035), (.33 * math.sqrt(R.random()) * math.cos(a := R.uniform(0, TAU)), .33 * math.sin(a) * R.random(), .065), "#4a2210", n=14, rough=.3) for _ in range(9)]
        bis.append(lib_(join([b, *cps])))
    for i, (x, y) in enumerate(((-2.7, -2.6), (-1.7, -3.1), (-.5, -3.0), (.7, -3.3), (1.9, -2.9), (3.0, -3.2), (4.2, -2.7), (5.4, -3.2), (-1.0, -5.0), (.4, -5.4), (1.6, -5.0), (-.2, -7.6), (1.1, -7.3), (-1.5, -7.0))):
        inst(bis[i % 3], (x, y, h(x, y)), R.uniform(0, 360), R.uniform(1.0, 1.25))
    # broccoli trees
    br = []
    for k in range(3):
        st = [tube([(0, 0, 0), (0, 0, .5), (.0, 0, .9)], [.20, .16, .20], "#b9d67a", seg=24, rough=.6)] + [tube([(0, 0, .55), (.28 * math.cos(a), .28 * math.sin(a), .95)], [.11, .12], "#a9cc6a", seg=16) for a in np.linspace(0, TAU, 6)[:-1]]
        cr = remesh(join([ell(R.uniform(.24, .34), (R.uniform(-.42, .42), R.uniform(-.42, .42), 1.15 + R.uniform(-.12, .30)), n=20) for _ in range(16)]), .035, 2); displace(cr, .16, 7, 2, k); displace(cr, .05, 22, 2, k)
        paint(cr, vgrad("#1f7a34", "#68c04a", .85, 1.55)); br.append(lib_(join(st + [cr])))
    for x, y, s in ((-4.6, 3.5, 2.0), (-6.6, 7, 2.6), (-3.6, 9.5, 1.7), (7.4, 4.0, 1.9), (9.4, 7.5, 2.6), (6.2, 10, 1.9), (13, 12, 2.6), (-10, 13, 3), (17, 16, 3)): inst(br[int(abs(x)) % 3], (x, y, h(x, y) - .1), x * 40, s)
    # ice-cream mountains
    cols = (("#ffb3cd", "#ff8fb5"), ("#fff1cf", "#ffe0a0"), ("#c8f0d6", "#96dcb4"), ("#a86a42", "#7d4726"))
    sc = []
    for k, (a, b) in enumerate(cols):
        m = remesh(join([ell(1, (0, 0, .2), n=60), ell((1.18, 1.18, .30), (0, 0, -.32), n=60)]), .035, 4); displace(m, .10, 4, 4, k); paint(m, noisy(a, b, 4))
        sauce = ell((1.10, 1.10, 1.06), (0, 0, .20), n=140, color="#6e3517" if k != 3 else "#fff3df", rough=.28, coat=.4)
        def cut(q):
            a_ = np.arctan2(q[:, 1], q[:, 0]); lim = .98 + .15 * np.sin(a_ * 5 + k) + .09 * np.sin(a_ * 9 + 2 * k)
            f = np.where(q[:, 2] < lim, .86, 1)[:, None]; return np.where(q[:, 2:3] < lim[:, None], q * (.90, .90, 1), q)
        deform(sauce, cut); ch = ell(.20, (.05, 0, 1.36), "#d5142e", n=30, rough=.15, coat=1); st = tube([(.05, 0, 1.5), (.12, 0, 1.75), (.28, 0, 1.86)], .022, "#4f7a28", seg=8)
        sc.append(lib_(join([m, sauce, ch, st])))
    for x, y, z, s, k in ((-9, 34, 1, 5.6, 0), (-1.5, 40, .5, 6.6, 1), (7.5, 36, .5, 5.4, 2), (15, 42, 1, 7.4, 0), (23, 40, 1, 6.2, 3), (-17, 42, 1, 6.6, 3), (31, 46, 1, 7, 1)): inst(sc[k], (x, y, z), x * 33, (s, s, s * 1.05))
    # landmarks
    inst(item("burger"), (6.6, 7.4, h(6.6, 7.4) - .1), 20, 3.0)
    dn = item("donut")
    inst(dn, (-5.6, 5.2, h(-5.6, 5.2) - .5), 24, 2.4); inst(dn, (3.0, 14, h(3, 14) - .4), -20, 2.6)
    inst(item("icecream"), (10.6, 11.5, h(10.6, 11.5) - .3), 10, 3.2); inst(item("melon"), (-3.9, 1.7, 0), 30, 1.15); inst(item("melon"), (5.6, 2.2, -.02), -30, 1.3)
    inst(item("cheese"), (-8.2, 11.5, h(-8, 11.5)), 60, 3.4); inst(item("pizza"), (12.8, 9.5, h(12.8, 9.5)), -14, 2.4)
    lol = []
    for a, b in (("#ff5d8f", "#ffffff"), ("#38b6e8", "#fff27a"), ("#8b5cf6", "#ffd6f2")):
        d = ell((.36, .10, .36), (0, 0, 1.5), n=90, rough=.12, coat=1); paint(d, lambda q, a=a, b=b: mix(np.tile(np.array(rgb(a)), (len(q), 1)), rgb(b), smooth(-.12, .12, np.sin(np.arctan2(q[:, 2] - 1.5, q[:, 0]) * 2 + np.hypot(q[:, 0], q[:, 2] - 1.5) * 32))))
        lol.append(lib_(join([d, tube([(0, 0, 0), (0, 0, 1.2)], .032, "#ffffff", seg=12)])))
    for i, (x, y, s) in enumerate(((-3.3, 3.8, 1.3), (-4.2, .4, .95), (3.4, 5.2, 1.35), (8.6, 1.6, 1.4), (7.9, .5, 1.0), (4.6, 8.5, 1.6), (-7.5, 4, 1.7), (-1.8, 10, 1.6))): inst(lol[i % 3], (x, y, h(x, y) - .05), R.uniform(-25, 25), s, 0, R.uniform(-8, 8))
    cc = tube([(0, 0, 0), (0, 0, .8), (0, 0, 1.35), (.12, 0, 1.62), (.36, 0, 1.66), (.50, 0, 1.45)], .085, seg=24, sub=14, rough=.12, coat=1); q = coords(cc)
    paint(cc, lambda q: mix(np.tile(np.array(rgb("#ffffff")), (len(q), 1)), rgb("#e63950"), smooth(-.1, .1, np.sin((q[:, 2] - q[:, 0] * .8) * 18 + np.arctan2(q[:, 1], q[:, 0] - .0) * 1)))); cc = lib_(cc)
    for x, y, r, s in ((-3.1, 2.6, 0, 1.1), (4.3, 3.6, 180, 1.15), (9.6, 3.4, 0, 1.4), (-6.2, 2.2, 180, 1.2), (1.4, 8.2, 0, 1.2)): inst(cc, (x, y, h(x, y) - .05), r, s)
    st = lib_(join([lathe([(0, .30), (.09, .33), (.21, .27), (.20, .10), (.09, -.08), (0, -.12)], "#e4243a", seg=40, sub=8, rough=.25, coat=.5)] + [ell((.05, .02, .09), (.10 * math.cos(a), .10 * math.sin(a), .33), "#4fa832", n=12, rot=(0, 60, math.degrees(a))) for a in np.linspace(0, TAU, 7)[:-1]]))
    scatter([st], 16, h, (-6, 12), (-1, 7), (1.0, 1.7), lambda x, y: clearing(x, y, 3.5, 5) > .6, -.10, 14)
    gd = lib_(join([ell((.13, .13, .10), (0, 0, .07), "#ff7ab0", n=24, rough=.35, coat=.6)])); gd2 = lib_(ell((.13, .13, .10), (0, 0, .07), "#ffd23f", n=24, rough=.35, coat=.6)); gd3 = lib_(ell((.13, .13, .10), (0, 0, .07), "#63c7f2", n=24, rough=.35, coat=.6))
    scatter([gd, gd2, gd3], 90, h, (-8, 15), (-9, 12), (.45, 1.0), lambda x, y: clearing(x, y, 3.2, 4.6) > .5)
    g = [tuft(("#63b544", "#b7ea72")) for _ in range(4)]
    scatter(g, 1500, h, (-9, 16), (-11, 13), (.6, 1.2), lambda x, y: clearing(x, y, 3.6, 5) > .45)
    fl = [flower(c) for c in ("#ffffff", "#ff8fb5", "#ffd23f")]
    scatter(fl, 170, h, (-9, 16), (-11, 12), (.9, 1.5), lambda x, y: clearing(x, y, 3.6, 5) > .4)
    cl = [cloud(i, "#ffffff", "#ffd3e4") for i in range(4)]
    for i, (x, y, z, s) in enumerate(((-7, 38, 11.3, 3.2), (3, 44, 12.2, 3.8), (12, 40, 10.8, 3.0), (21, 46, 12.6, 4.2), (-1.5, 30, 9.7, 1.7), (28, 42, 10, 3), (-14, 44, 10, 3))): inst(cl[i % 4], (x, y, z), 0, s)
    return dict(fog=("#cfe9f6", 26, .008, .42), ev=-.12)


def zival():
    sky("#04182e", "#1b6a78", "#1b6a78", .55, "#0b3a55")
    sun(.9, 40, 150, "#9ad8ff", 3)
    area((-6, -14, 9), (0, 0, 1), 1500, "#6fb7ff", 7)
    area((9, -10, 8), (4, 2, 1), 700, "#8ff0d8", 6)
    pond = lambda x, y: math.hypot((x - 5.6) / 3.0, (y - 2.6) / 1.7)
    def h(x, y):
        c = clearing(x, y, 3.8, 8)
        z = c * (.8 * _n(x, y, .18, 3) + .35 + .05 * max(0, y - 4))
        p = pond(x, y)
        return z * float(smooth(.9, 1.6, p)) - .45 * float(smooth(1.05, .7, p))
    def col(q):
        n = fbm(q, .5, 4, 2)
        c = mix(np.tile(np.array(rgb("#2c7a4e")), (len(q), 1)), rgb("#123f3c"), np.clip(.5 + n, 0, 1))
        d = np.hypot(q[:, 0] * .8, (q[:, 1] + .6) * .8) + .8 * fbm(q, .7, 2, 6)
        return mix(c, rgb("#5e6b52"), .75 * smooth(4.0, 3.0, d))
    terrain(h, col, rough=.9)
    wa = lathe([(0, 0), (3.3, 0)], "#0a3c50", seg=60, sharp=True, rough=.03, coat=1); place(wa, (5.6, 2.6, -.10), scale=(1, .62, 1))
    pad = lib_(place(prism([(0, 0)] + [(.30 * math.cos(a), .30 * math.sin(a)) for a in np.linspace(.25, TAU - .25, 26)], .02, "#2f9a58", bev=.006), rot=(90, 0, 0)))
    for x, y, s in ((4.6, 1.9, 1.1), (5.4, 2.6, 1.3), (6.5, 2.0, .9), (6.4, 3.1, 1.2), (4.4, 3.0, .8), (7.3, 2.7, 1.1)): inst(pad, (x, y, -.075), x * 90, s)
    lot = lib_(join([ell((.05, .02, .13), (.09 * k * math.cos(a), .09 * k * math.sin(a), .08), mix(rgb("#ff7ad0"), rgb("#ffd6f5"), k - .4), n=12, rot=(0, 50 * k, math.degrees(a)), emit=.9) for k in (.5, 1) for a in np.linspace(0, TAU, 9)[:-1]] + [ell(.04, (0, 0, .08), "#ffe98a", n=12, emit=3)]))
    for x, y in ((5.4, 2.6), (6.45, 3.1), (4.62, 1.9)): inst(lot, (x, y, -.06), 0, 1.3)
    # giant trees: twisting trunks, roots, canopy
    T = []
    for k in range(4):
        r = random.Random(k + 5); o = []
        P = [(0, 0, -.4), (.15 * r.uniform(-1, 1), .1, 1.6), (.35 * r.uniform(-1, 1), 0, 3.6), (.5 * r.uniform(-1, 1), .1, 6), (.7 * r.uniform(-1, 1), 0, 9)]
        o.append(tube(P, [.80, .52, .46, .44, .50], seg=36, sub=18, twist=lambda t, a: 1 + .13 * math.sin(a * 5 + t * 7) + .06 * math.sin(a * 11 - t * 9)))
        for a in np.linspace(0, TAU, 8)[:-1] + r.random():
            L = r.uniform(1.3, 2.1); o.append(tube([(.3 * math.cos(a), .3 * math.sin(a), 1.1), (.75 * math.cos(a), .75 * math.sin(a), .30), (L * .75 * math.cos(a + .2), L * .75 * math.sin(a + .2), .10), (L * math.cos(a + .1), L * math.sin(a + .1), -.15)], [.26, .22, .14, .05], seg=14, sub=8))
        for z, s in ((3.3, 1), (4.4, -1), (5.4, 1)): o.append(tube([(0, 0, z), (s * 1.1, -.2, z + .5), (s * 2.3, -.4, z + .7), (s * 3.2, -.5, z + 1.4)], [.26, .18, .12, .05], seg=14, sub=8))
        t = join(o); displace(t, .10, 2.4, 3, k); paint(t, lambda q: mix(mix(noisy("#31505c", "#152c38", 1.6, 1.2)(q), rgb("#3aa876"), .55 * smooth(.1, .5, fbm(q, 1.1, 3, 4)) * smooth(4.5, 0, q[:, 2])), rgb("#6fd6c8"), .0))
        T.append(lib_(t))
    for x, y, s, k in ((-4.5, 3.4, .95, 0), (-2.2, 9.5, 1.0, 1), (2.6, 11.5, 1.05, 2), (9.4, 6.4, 1.15, 3), (6.4, 13, 1.1, 0), (-7.2, 9, 1.2, 2), (12.5, 13, 1.3, 1), (-4.8, 16, 1.2, 3), (.6, 19, 1.3, 0), (9.6, 20, 1.4, 2), (16, 19, 1.4, 3), (-11, 18, 1.4, 1), (4.6, 25, 1.4, 1), (20, 26, 1.5, 0), (-8, 27, 1.5, 2), (14, 29, 1.5, 2), (-1.6, 29, 1.4, 3)): inst(T[k], (x, y, h(x, y) - .1), x * 77, s)
    lf = remesh(join([ell((.9, .7, .42), (R.uniform(-1.5, 1.5), R.uniform(-.8, .8), R.uniform(-.3, .3)), n=20) for _ in range(12)]), .06, 2); displace(lf, .35, 3.2, 4); displace(lf, .10, 12, 2); paint(lf, vgrad("#0f3f45", "#2f9a72", -.5, .5)); lf = lib_(lf)
    for x, y, z, s in ((-4.8, 1.0, 5.8, 1.0), (-3.0, 4.5, 6.3, 1.1), (.8, 6, 7.0, 1.0), (3.9, 5, 6.7, 1.1), (7.2, 1.4, 5.9, 1.15), (9.8, 3, 6, 1.1), (-7, 9, 7, 1.4), (5, 12, 8, 1.3), (-1.4, 12, 8.0, 1.3), (12, 12, 8, 1.6), (1.8, 20, 9.8, 1.5), (9, 21, 9.8, 1.8), (-7, 22, 9.8, 1.8)): inst(lf, (x, y, z), x * 57, s)
    # hanging vines
    for x, y, z, L in ((-3.35, 1.4, 5.6, 1.7), (-2.75, 2.6, 6.2, 2.3), (3.1, 3.4, 6.2, 1.9), (3.75, 3.5, 6.4, 2.6), (6.0, 1.2, 5.6, 1.4), (7.9, 1.6, 5.7, 2.2), (1.6, 5.5, 6.9, 1.8), (-1.6, 5.4, 6.8, 1.5)):
        tube([(x, y, z), (x + .1, y, z - L * .5), (x - .05, y, z - L)], .022, "#1f6b50", seg=8)
        for k in range(int(L * 7)): ell((.06, .015, .10), (x + .06 * math.sin(k * 2), y, z - .14 * k - .1), mix(rgb("#1f7a56"), rgb("#58c68a"), R.random()), n=10, rot=(0, 30 * (-1) ** k, k * 70))
        if L > 1.6: ell(.07, (x - .05, y, z - L - .06), "#8affd6", n=16, emit=6); light((x - .05, y - .15, z - L - .1), 9, "#7dffd2", .1)
    # glowing mushrooms
    M = []
    for c1, c2, g in (("#ff5fc4", "#ffb8ec", "#ff8adf"), ("#38e1ff", "#c3fbff", "#6ff0ff"), ("#9d6bff", "#e0ccff", "#b894ff"), ("#ffab3d", "#ffe3a0", "#ffc562")):
        cap = lathe([(0, .98), (.20, .94), (.42, .76), (.50, .58), (.47, .53), (.30, .58), (0, .62)], c1, seg=60, sub=9, rough=.3, coat=.4, emit=.55)
        gl = lathe([(.05, .60), (.28, .575), (.45, .54)], g, seg=60, sub=4, emit=3.2); deform(gl, lambda q: q * np.column_stack([np.ones(len(q)), np.ones(len(q)), 1 - .02 * np.sin(np.arctan2(q[:, 1], q[:, 0]) * 30)]))
        s = tube([(0, 0, -.05), (.02, 0, .25), (0, 0, .62)], [.13, .085, .075], "#d9f3ea", seg=20, emit=.35)
        d = []
        for _ in range(13):
            a, t = R.uniform(0, TAU), R.uniform(.15, .9); rr = .47 * math.sin(t * 1.4); d.append(ell((.045, .045, .02), (rr * math.cos(a), rr * math.sin(a), .98 - .44 * (rr / .5) ** 2.2), c2, n=12, emit=2.0, rot=(0, math.degrees(rr * 1.6), math.degrees(a))))
        M.append((lib_(join([cap, gl, s, *d])), g))
    for x, y, s, k in ((-3.35, 1.3, 1.25, 0), (-3.75, .2, .75, 0), (-2.75, 2.5, .8, 1), (3.0, 3.3, 1.5, 2), (3.75, 2.6, .8, 2), (2.35, 4.2, .85, 1), (7.8, -.1, 1.2, 1), (8.4, -.9, .7, 1), (6.9, -.9, .6, 3), (8.1, 5.0, 2.0, 0), (-1.2, 7, 1.3, 1), (5.2, 7.5, 2.1, 1), (-5.4, 6.2, 2, 2), (.6, 8.4, 1.0, 3), (11.5, 8.5, 2.6, 2), (3.4, 9.5, 1.2, 0), (-2.35, -3.6, .55, 1), (2.5, -4.0, .6, 0), (-2.0, -5.8, .55, 2), (2.0, -6.6, .5, 1), (4.2, -1.9, .65, 3), (5.2, -2.3, .5, 0)):
        o, g = M[k]; z = h(x, y); inst(o, (x, y, z), x * 30, s, 0, R.uniform(-9, 9)); light((x, y - .3 * s, z + .42 * s), 26 * s * s, g, .15 * s)
    # ferns and bioluminescent flowers
    F = []
    for k in range(3):
        o = []
        for a in np.linspace(0, TAU, 9)[:-1] + k:
            L = R.uniform(.6, .95); pts = [np.array((math.cos(a) * L * t, math.sin(a) * L * t, .62 * math.sin(t * 2.3) * L)) for t in np.linspace(0, 1, 13)]
            o.append(tube(pts, [.012] * 12 + [.003], "#2b8c5e", seg=6, sub=2))
            for i in range(2, 13):
                w = .17 * math.sin(math.pi * (i / 13) ** .7) + .02
                for s in (-1, 1): o.append(ell((w * .5, .022, .006), pts[i] + np.array((-math.sin(a), math.cos(a), -.1)) * s * w * .5, mix(rgb("#1e7452"), rgb("#5ed391"), R.random()), n=8, rot=(0, 0, math.degrees(a) + 90 + s * 20)))
        F.append(lib_(join(o)))
    ok = lambda x, y: clearing(x, y, 3.0, 4.4) > .5 and pond(x, y) > 1.2
    scatter(F, 95, h, (-9, 16), (-8, 14), (.8, 1.7), ok)
    G = [tuft(("#1c6a4c", "#4fc58a"), h=.38) for _ in range(4)]
    scatter(G, 1500, h, (-9, 17), (-12, 14), (.7, 1.5), lambda x, y: clearing(x, y, 2.8, 4.2) > .35 and pond(x, y) > 1.05)
    fl = [flower(c, "#ffffff", .30, 2.4) for c in ("#59e7ff", "#ff7be0", "#a98bff")]
    scatter(fl, 150, h, (-9, 16), (-11, 12), (.9, 1.7), ok)
    scatter(rocks("#4b6f74", "#24434d"), 26, h, (-8, 14), (-9, 9), (.6, 2.2), lambda x, y: ok(x, y) or .98 < pond(x, y) < 1.25, .05)
    # eyes in the dark
    for x, y, z in ((-5.2, 7.2, 3.0), (4.6, 10.4, 3.4), (7.4, 9.4, 1.6), (-1.0, 9.0, 3.9), (10.4, 9.6, 3.6)):
        for s in (-1, 1): ell((.07, .03, .085), (x + s * .11, y, z), "#ffe35a", n=16, emit=5); ell((.022, .02, .06), (x + s * .11, y - .028, z), "#10100a", n=10)
    # an old tree with a bough over the clearing, and a puddle with one lily pad
    old = join([tube([(0, 0, -.3), (.10, 0, 1.4), (-.06, 0, 3.0), (.15, 0, 5.4), (.3, 0, 8.5)], [.62, .42, .40, .38, .44], seg=36, sub=16, twist=lambda t, a: 1 + .13 * math.sin(a * 5 + t * 7) + .06 * math.sin(a * 11 - t * 9)),
                tube([(.0, 0, 2.15), (-.75, -.25, 2.52), (-1.6, -.38, 2.62), (-2.25, -.40, 2.98), (-2.5, -.42, 3.35)], [.26, .17, .135, .09, .03], seg=18, sub=10), tube([(-1.9, -.40, 2.76), (-2.45, -.52, 2.66), (-2.8, -.6, 2.78)], [.075, .05, .012], seg=10, sub=6)]
               + [tube([(.3 * math.cos(a), .3 * math.sin(a), .8), (.7 * math.cos(a), .7 * math.sin(a), .22), (1.4 * math.cos(a + .2), 1.4 * math.sin(a + .2), -.15)], [.22, .17, .04], seg=14, sub=8) for a in np.linspace(.4, TAU + .4, 7)[:-1]])
    displace(old, .07, 2.4, 3, 9); paint(old, lambda q: mix(noisy("#35566a", "#182f3c", 1.6, 1.2)(q), rgb("#3aa876"), .6 * smooth(.05, .45, fbm(q, 1.1, 3, 4)))); place(old, (4.05, 6.0, h(4.05, 6)))
    pud = grid(lambda u, v: ((.86 + .10 * math.sin(3 * u * TAU + 1)) * v * math.cos(u * TAU), (.60 + .06 * math.sin(2 * u * TAU)) * v * math.sin(u * TAU), .012 + .02 * smooth(.9, 1, v) * (1 - v) * 10), 70, 10, color="#2b93a8", rough=.05, coat=1, emit=.10); place(pud, (1.98, 2.2, 0))
    rim = tube([((.89 + .10 * math.sin(3 * a + 1)) * math.cos(a), (.63 + .06 * math.sin(2 * a)) * math.sin(a), .0) for a in np.linspace(0, TAU, 40)[:-1]], .05, "#33564a", closed=True, seg=10, sub=2, rough=.9); displace(rim, .03, 5, 3); place(rim, (1.98, 2.2, 0)); inst(pad, (2.36, 2.1, .03), 200, .95)
    # moon with halo
    ell(4.0, (3.2, 90, 15.5), "#e8f7ff", n=60, emit=3.0); light((0, 30, 12), 5200, "#9fdcff", 3)
    for i in range(240):
        x, y = R.uniform(-9, 17), R.uniform(-3, 18); ell(R.uniform(.010, .022), (x, y, R.uniform(.3, 5)), R.choice(["#fff59a", "#b4ffda", "#fff59a"]), n=8, emit=9)
    return dict(fog=("#1f7480", 18, .036, .80), skyfog=.55, ev=.45)


def predmet():
    sky("#e8dcc8", "#fff0d8", None, .55)
    sun(3.0, 30, 118, "#ffd9a0", 2)
    area((-4, -13, 9), (1, 2, 1), 620, "#ffe3c0", 7)
    # desk planks
    B = []
    for i, y in enumerate(np.arange(-15, 15, 2.5)):
        b = box((64, 2.47, .4), bev=.03, rough=.32, coat=.35)
        bpy.data.objects.remove(b)
        g = grid(lambda u, v, y=y: (-24 + 58 * u, y + 2.46 * v, -.012 * (math.exp(-(v * 60)) + math.exp(-((1 - v) * 60))) * 6), 500, 44, rough=.34, coat=.35)
        paint(g, lambda q, i=i: (lambda n: mix(mix(np.tile(np.array(rgb("#c98548")), (len(q), 1)), rgb("#8a4f26"), .75 * smooth(.35, .9, np.abs(np.sin(n * 9)))), rgb("#e0a566"), .4 * smooth(.2, .0, np.abs(np.sin(n * 9)))) * (.86 + .22 * ((i * 37) % 10) / 10))(fbm(q * (.10, 1.3, 1), 1.0, 4, i)))
    H = lambda x, y: 0
    # wall and window
    wl = grid(lambda u, v: (-40 + 90 * u, 17.5, -1 + 26 * v), 300, 60, rough=.9)
    paint(wl, lambda q: mix(mix(np.tile(np.array(rgb("#3f8f8a")), (len(q), 1)), rgb("#357c7a"), smooth(-.2, .2, np.sin(q[:, 0] * 2.6))), rgb("#ffd98a"), .45 * smooth(.10, .07, np.hypot((q[:, 0] * .415) % 1 - .5, (q[:, 2] * .45 + .5 * (np.floor(q[:, 0] * .415) % 2)) % 1 - .5))))
    for x0, w in ((-2.6, 7.6), (11.5, 7.6)):
        z0, z1 = 2.4, 12.5
        gl = grid(lambda u, v: (x0 - w / 2 + w * u, 17.35, z0 + (z1 - z0) * v), 20, 30, rough=.5, emit=1.5); paint(gl, vgrad("#ffe9b8", "#8fd3f0", z0 + 1, z1 - 2))
        gl.data.materials[0] = material(rough=.5, emit=.75)
        for k, (r, zz, c) in enumerate(((3.2, z0 - 1.0, "#8fcf7a"), (2.6, z0 - .9, "#6bbd6e"))):
            q = ell((r, .02, r * .75), (x0 + (-1.5 if k else 1.4), 17.30 - k * .02, zz), c, n=50, emit=.9)
        fr = dict(color="#fff6e6", rough=.45, coat=.2)
        for x in (x0 - w / 2, x0, x0 + w / 2): box((.34 if x != x0 else .22, .5, z1 - z0 + .3), (x, 17.2, (z0 + z1) / 2), bev=.05, **fr)
        for z in (z0, (z0 + z1) / 2 - .6, z1): box((w + .4, .5, .30 if z != z0 else .4), (x0, 17.2, z), bev=.05, **fr)
        box((w + 1.4, 1.5, .28), (x0, 16.8, z0 - .3), bev=.08, **fr)
        area((x0, 16.4, 7), (x0 + 2, 0, 0), 420, "#ffe6bc", 6)
        for s in (-1, 1):
            cu = grid(lambda u, v, s=s: (x0 + s * (w / 2 + 1.3 - 2.0 * u * (1 - .5 * math.sin(math.pi * min(1, v * 1.2)))), 16.6 + .22 * math.sin(u * 34), .4 + 13 * v), 90, 40, rough=.9); paint(cu, vgrad("#d9503a", "#f0745a", 0, 12)); modify(cu, "SOLIDIFY", thickness=.04)
    # plant pots on the sill
    for x, s in ((-4.4, 1), (-1.0, .8), (10.2, 1), (13.4, .9)):
        lathe([(0, 0), (.42, 0), (.55, .8), (.62, .82), (.62, 1.0), (.5, 1.0), (.48, .85), (0, .85)], "#d9693f", seg=50, sharp=True, loc=(x, 16.7, 2.22), rough=.7)
        for a in np.linspace(0, TAU, 15)[:-1]:
            l = R.uniform(.9, 1.5) * s; f = grid(lambda u, v: ((.1 + l * .8 * v) * math.cos(a) - (u - .5) * .5 * math.sin(math.pi * v ** .8) * math.sin(a), (.1 + l * .8 * v) * math.sin(a) * .6 + (u - .5) * .5 * math.sin(math.pi * v ** .8) * math.cos(a), .9 + l * 1.3 * math.sin(v * 1.9) + .1 * abs(u - .5)), 8, 16, color=mix(rgb("#2f8f4a"), rgb("#7cc95a"), R.random()), rough=.4, loc=(x, 16.7, 2.22)); modify(f, "SOLIDIFY", thickness=.015)
    # shelf with books between the windows
    sh = [box((6.2, 1.6, .22), (4.45, 16.6, z), "#8a5130", bev=.05, rough=.5) for z in (4.4, 8.6)]
    pal = ["#e4572e", "#2f6fd6", "#f3b61f", "#2fae66", "#8b5cf6", "#e63969", "#f7ecd2", "#1f8a8a"]
    for z in (4.51, 8.71):
        x = 1.7
        while x < 6.9:
            w, hh = R.uniform(.28, .55), R.uniform(1.9, 3.0); c = R.choice(pal); t = R.random() < .12
            b = box((w, 1.1, hh), (x + w / 2, 16.5, z + hh / 2), c, bev=.05, rough=.5); [box((w + .012, .02, .06), (x + w / 2, 15.95, z + hh * k), "#ffe08a", bev=.004, seg=1, rough=.3, metal=.8) for k in (.2, .8)]; x += w + .03
    # towers of books
    bk = []
    for c in pal:
        w, d, hh = 3.0, 2.1, .52; g = [box((w, d, .07), (0, 0, z), c, bev=.03, rough=.45) for z in (.035, hh - .035)] + [box((.07, d, hh - .01), (-w / 2 + .03, 0, hh / 2), c, bev=.03, rough=.45)]
        pg = box((w - .12, d - .16, hh - .14), (.02, 0, hh / 2), bev=.01, dens=.05, rough=.9); paint(pg, lambda q: mix(np.tile(np.array(rgb("#fff4da")), (len(q), 1)), rgb("#cbb68c"), .8 * (np.sin(q[:, 2] * 130) > .2))); g.append(pg)
        g += [box((.012, .06, hh * .7), (-w / 2 - .008, y, hh / 2), "#ffe08a", bev=.002, seg=1, rough=.3, metal=.8) for y in (-.7, .7)]; bk.append(lib_(join(g)))
    for x, y, n, s in ((-5.6, 5.2, 6, 1.0), (10.2, 6.6, 7, 1.15), (6.0, 9.5, 4, 1.1), (1.0, 11.5, 3, 1.1)):
        for i in range(n): inst(bk[(i * 3 + int(abs(x))) % 8], (x + R.uniform(-.2, .2), y, i * .52 * s), 200 + R.uniform(-14, 14), s)
    inst(item("clock"), (5.6, 9.2, 4 * .52 * 1.1), 12, 3.2); inst(item("cup"), (8.0, 2.6, 0), 24, 2.3); inst(item("ball"), (-4.2, 1.7, 0), 0, 1.5); inst(item("bulb"), (-5.4, 4.9, 3.12), 0, 1.5)
    # pencil pot
    lathe([(0, 0), (.85, 0), (.90, .05), (.90, 2.0), (.84, 2.02), (.80, 1.9), (.80, .1)], "#2f6fd6", seg=70, sharp=True, loc=(-2.6, 7.2, 0), rough=.35, coat=.5)
    for z in (.35, 1.65): ring(.905, .035, "#ffd23f", n=30, seg=10, rough=.3).data.transform(Matrix.Translation((-2.6, 7.2, z)))
    pn = item("pencil")
    pcl = []
    for c in ("#e63946", "#2fae66", "#ffb81c", "#8b5cf6", "#ff7f3f", "#38b6e8"):
        hx = place(prism([(.12 * math.cos(a), .12 * math.sin(a)) for a in np.linspace(0, TAU, 7)[:-1]], 3.0, c, bev=.012, rough=.3, coat=.4), rot=(90, 0, 0), loc=(0, 0, 1.5)); cn = lathe([(.115, 3.0), (.04, 3.32)], "#f0cc98", seg=30, sharp=True); tp = lathe([(.045, 3.30), (0, 3.45)], c, seg=20, sharp=True); pcl.append(lib_(join([hx, cn, tp])))
    for i, a in enumerate(np.linspace(0, TAU, 7)[:-1]): inst(pcl[i], (-2.6 + .4 * math.cos(a), 7.2 + .4 * math.sin(a), .1), 0, 1, -9 * math.sin(a), 9 * math.cos(a))
    inst(pcl[0], (-3.35, -2.0, .11), 0, .8, 90, 0).rotation_euler = (math.radians(90), 0, math.radians(172)); inst(pcl[5], (6.0, -3.4, .11), 0, .8).rotation_euler = (math.radians(90), 0, math.radians(-78))
    # ruler, blocks, buttons, clips, spool
    rl = box((9, 1.0, .06), color="#ffcf4d", bev=.02, dens=.05, rough=.3, coat=.4); paint(rl, lambda q: mix(np.tile(np.array(rgb("#ffcf4d")), (len(q), 1)), rgb("#5a3310"), (q[:, 2] > .02) * (np.abs((q[:, 0] * 5) % 1 - .5) > .42) * (q[:, 1] > np.where(np.abs(q[:, 0] % 1 - .5) > .42, .05, .25)))); place(rl, (6.9, -.9, .03), (0, 0, -7))
    def block(ch, c, loc, rz, s):
        b = [box((1, 1, 1), color="#f2cf98", bev=.07, rough=.5)]
        for k in range(4):
            cu = bpy.data.curves.new("t", "FONT"); cu.body = ch; cu.size = .85; cu.extrude = .025; cu.align_x = "CENTER"; cu.align_y = "CENTER"; t = bpy.data.objects.new("t", cu); bpy.context.collection.objects.link(t)
            me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t); o = bpy.data.objects.new("t", me); bpy.context.collection.objects.link(o); me.materials.clear(); me.materials.append(material(rough=.4)); paint(o, c)
            place(o, (0, -.505, 0), (90, 0, 0)); fr = prism([(-.43, -.43), (.43, -.43), (.43, .43), (-.43, .43)], .02, c, bev=.004, holes=[[(-.38, -.38), (.38, -.38), (.38, .38), (-.38, .38)]], loc=(0, -.503, 0)); b += [place(o, rot=(0, 0, 90 * k)), place(fr, rot=(0, 0, 90 * k))]
        o = join(b); place(o, (0, 0, .5)); place(o, loc, (0, 0, rz), s)
    block("A", "#e63946", (3.7, 4.0, 0), 18, 1.25); block("B", "#2f6fd6", (5.1, 4.5, 0), -14, 1.25); block("C", "#2fae66", (4.4, 4.3, 1.25), 4, 1.2); block("Č", "#ff8a1f", (-3.6, 3.6, 0), 24, 1.05)
    bt = []
    for c in ("#e63969", "#38b6e8", "#ffd23f", "#2fae66", "#f7ecd2"):
        b = lathe([(0, .05), (.20, .05), (.26, .10), (.32, .09), (.34, .03), (.30, 0), (0, 0)], c, seg=50, sub=5, rough=.25, coat=.6); bt.append(lib_(join([b] + [ell((.04, .04, .012), (.08 * a, .08 * d, .055), mix(rgb(c), (0, 0, 0), .8), n=14) for a in (-1, 1) for d in (-1, 1)])))
    scatter(bt, 24, H, (-4, 10), (-9, 5), (.7, 1.25), lambda x, y: clearing(x, y, 2.9, 4) > .6)
    cp = lib_(tube([(-.30, .06, .02), (.22, .06, .02), (.30, 0, .02), (.22, -.07, .02), (-.22, -.07, .02), (-.28, -.01, .02), (-.22, .03, .02), (.12, .03, .02)], .018, "#d3dae1", seg=10, sub=8, rough=.2, metal=1)); scatter([cp], 16, H, (-4, 10), (-9, 5), (.9, 1.3), lambda x, y: clearing(x, y, 2.8, 4) > .6)
    # desk lamp
    lathe([(0, 0), (1.0, 0), (1.05, .10), (.9, .22), (.12, .32), (0, .32)], "#ffb52e", seg=60, sub=5, loc=(12.6, 5.0, 0), rough=.3, coat=.5); tube([(12.6, 5, .3), (13.4, 5, 3.4)], .09, "#ffb52e", sub=2); tube([(13.4, 5, 3.4), (11.0, 4.6, 5.9)], .09, "#ffb52e", sub=2)
    ld = lathe([(0, .5), (.25, .48), (.5, .25), (1.05, -.65), (1.0, -.65), (.45, .18), (0, .3)], "#ffb52e", seg=60, sub=6, rough=.3, coat=.5); place(ld, (10.8, 4.5, 5.6), (0, 24, 0)); ell(.33, (10.65, 4.45, 5.15), "#fff0c0", emit=7, n=30); light((10.6, 4.3, 4.6), 380, "#ffd58a", .5)
    # dust motes
    for _ in range(140): ell(R.uniform(.008, .02), (R.uniform(-5, 12), R.uniform(-4, 12), R.uniform(.5, 7)), "#fff2c8", n=8, emit=2.5)
    inst(item("key"), (3.1, -2.6, .10), 0, .95).rotation_euler = (math.radians(90), 0, math.radians(50))
    X = lambda x, y: x * (y + D) / D; tube([(X(1.60, 16.3), 16.6, 4.06), (X(1.60, 16.3), 16.0, 4.06), (X(1.60, 16.3), 15.92, 4.2)], .05, "#e0a83c", seg=12, rough=.3, metal=.9)  # a hook for the key
    return dict(fog=("#ffe2b8", 24, .012, .16), ev=.05)


def isle(seed, r=1.0, c1="#8fd15a", c2="#5fae45"):
    g = lathe([(0, .10), (.6, .09), (.92, .02), (1.0, -.06), (.93, -.16)], seg=80, sub=6, rough=.85); displace(g, .10, 2.4, 3, seed); paint(g, noisy(c1, c2, 3))
    k = lathe([(.94, -.10), (.90, -.35), (.62, -.80), (.34, -1.25), (.10, -1.65), (0, -1.75)], seg=80, sub=8, rough=.95); displace(k, .42, 2.1, 4, seed + 1); paint(k, lambda q: mix(noisy("#b5795a", "#7a4a4c", 2.5, 1.2)(q), rgb("#e8b483"), .5 * smooth(.6, .9, np.sin(q[:, 2] * 16 + 3 * fbm(q, 2)))))
    o = [g, k]
    for i in range(9):
        a = TAU * i / 9 + seed; o.append(tube([(math.cos(a) * .95, math.sin(a) * .95, -.05), (math.cos(a) * 1.0, math.sin(a) * 1.0, -.3), (math.cos(a) * .92, math.sin(a) * .92, -.45 - .3 * ((i * 7) % 5) / 5)], [.03, .022, .006], "#5fae45", seg=8))
    return lib_(join(o))


def drzava():
    sky("#5a3f9c", "#ff9f7a", "#ffd09a", 1.0, "#d56a9c")
    sun(4.0, 14, -128, "#ffb070", 3)
    area((-5, -14, 8), (0, 2, 1), 620, "#ffd3c0", 7)
    edge = lambda x, y: math.hypot(x / 9.5, (y + 3) / 8.5) + .10 * _n(x, y, .4, 2)
    def h(x, y):
        e = edge(x, y); z = clearing(x, y, 3.6, 8) * (.30 * _n(x, y, .35, 5) + .15)
        return z - 6 * float(smooth(.92, 1.25, e)) - .15 * float(smooth(.82, .95, e))
    def col(q):
        n = fbm(q, .6, 3, 2); c = mix(np.tile(np.array(rgb("#8fce5a")), (len(q), 1)), rgb("#4f9e4c"), np.clip(.5 + n, 0, 1))
        d = np.hypot(q[:, 0] * .85, (q[:, 1] + .4) * .9) + .6 * fbm(q, .9, 2, 6); c = mix(c, rgb("#e3bd86"), smooth(3.6, 3.1, d))
        return mix(c, noisy("#b5795a", "#7a4a4c", 1.6)(q), smooth(-.35, -.75, q[:, 2]))
    terrain(h, col, -24, 26, -14, 14, 420, 320, rough=.9)
    # sea of clouds
    C = [cloud(i, "#fff0e6", "#f3a6b4", 18, .42) for i in range(5)]
    for i in range(150):
        y = R.uniform(12, 95); d = (y + D) / D; x = R.uniform(-5.5, 10) * d; inst(R.choice(C), (x, y, -3.2 - .035 * y + R.uniform(-.7, .5)), R.uniform(-20, 20) + 180 * (i % 2), R.uniform(2.0, 3.8) * (.7 + .012 * y))
    for x, y, z, s in ((-7, 40, 9.5, 1.8), (4, 52, 12.5, 2.4), (15, 48, 11.4, 2.4), (24, 56, 13, 3), (-14, 50, 11, 2.2), (9.5, 34, 9.0, 1.3)): inst(C[int(s * 3) % 5], (x, y, z), 0, s)
    IS = [isle(i) for i in range(4)]
    def land(name, x, y, z, s, k, ry=0, ks=1.5):
        o = inst(IS[k], (x, y, z), x * 47, s); inst(item(name), (x, y, z + .03 * s), ry, s * ks); 
        for j in range(5):
            a = TAU * j / 5 + x; t = TR[j % 3]; inst(t, (x + .74 * s * math.cos(a), y + .74 * s * math.sin(a), z + .03 * s), a * 57, s * R.uniform(.9, 1.4))
    TR = [lib_(tree(.3, ("#3f8f3a", "#a5cf4a"), 1)), lib_(tree(.32, ("#c9562e", "#ffb04a"), 2)), lib_(pine(.42))]
    land("eiffel", -4.3, 13, 1.3, 2.2, 0, 0, 2.2); land("pyramid", 5.0, 16, .8, 2.8, 1, 0, 1.25); land("bigben", 9.8, 12.5, 1.0, 1.9, 2, 0, 2.0); land("torii", .9, 24, 2.2, 2.5, 3, 0, 1.45); land("windmill", 14.6, 21, 2.0, 2.9, 0, 0, 1.7)
    land("eiffel", 19, 40, 5, 3.0, 1, 30, 1.9); land("castle", -9.5, 32, 3.4, 3.4, 2, 0, 1.5); land("torii", 8.6, 38, 4.6, 2.7, 3, 0, 1.4); land("pyramid", -2.6, 46, 4.6, 3.6, 1)
    b = item("balloon")
    for x, y, z, s in ((-2.6, 17, 5.6, 1.6), (7.4, 11.5, 5.2, 1.3), (12.8, 17, 6.8, 2.0), (5.5, 28, 7.6, 1.8), (-6.6, 26, 7.4, 1.8), (17.5, 30, 8.8, 2.0), (.6, 36, 8.6, 1.6)): inst(b, (x, y, z - .6), x * 40, s)
    # foreground props: globe, suitcases, signpost with flag bunting
    inst(item("globe"), (7.0, 1.6, h(7, 1.6)), -20, 2.2)
    def case(c, w, d, hh, loc, rz):
        g = [box((w, d, hh), (0, 0, hh / 2), c, bev=.08, seg=5, rough=.5)] + [box((.10, d + .03, hh + .03), (x, 0, hh / 2), "#5b3518", bev=.02, rough=.6) for x in (-w * .28, w * .28)] + [tube([(-.16, 0, hh), (-.13, 0, hh + .13), (.13, 0, hh + .13), (.16, 0, hh)], .028, "#5b3518")] + [box((.09, .02, .10), (x, -d / 2 - .02, hh * .62), "#ffd36b", bev=.01, rough=.25, metal=.9) for x in (-w * .28, w * .28)]
        for k, (x, z, cc) in enumerate(((-.02, .3, "#ffd23f"), (.05, .62, "#38b6e8"), (-w * .42, .7, "#ffffff"))): g.append(place(prism(circ(.085, 24), .008, cc, bev=.001), (x * 1, -d / 2 - .006, hh * z)))
        place(join(g), loc, (0, 0, rz))
    case("#c0632a", 1.25, .42, .86, (-3.5, 1.9, 0), 16); case("#2a8f8a", .95, .40, .66, (-3.55, 1.85, .87), 6); case("#d8484a", .95, .38, 1.05, (5.4, 1.3, h(5.4, 1.3)), -14)
    tube([(4.0, 3.0, -.2), (4.02, 3.0, 2.9)], .07, "#8a5a36", sub=2)
    for z, r, c, s in ((2.55, 8, "#ffcf4d", 1), (2.1, -10, "#ff7a5a", -1), (1.65, 5, "#5fc9c0", 1)): place(prism([(-.62, -.16), (.50, -.16), (.72, 0), (.50, .16), (-.62, .16)], .08, c, bev=.02, rough=.6), (4.0 + .2 * s, 2.92, z), (0, 0, r + (180 if s < 0 else 0)))
    ok = lambda x, y: clearing(x, y, 3.2, 4.6) > .45 and edge(x, y) < .84
    scatter(TR, 26, h, (-8, 10), (1.5, 5.5), (2.6, 4.6), lambda x, y: clearing(x, y, 4.4, 6) > .7 and edge(x, y) < .86 and not (3 < x < 8.6 and y < 3.5) and not (.5 < x < 3.2))
    scatter([tuft(("#4f9e3f", "#c4e06a")) for _ in range(4)], 1300, h, (-9, 10), (-11, 5), (.7, 1.3), ok); scatter([flower(c) for c in ("#ffffff", "#ff7a9c", "#ffd23f", "#b58bff")], 190, h, (-9, 10), (-11, 5), (.9, 1.6), ok); scatter(rocks("#c99a7c", "#8a5f5c"), 24, h, (-9, 10), (-10, 5), (.4, 1.2), ok, .03)
    ell(4.6, (-2.0, 120, 15), "#fff0c4", n=60, emit=6)
    return dict(fog=("#ffb394", 22, .013, .72))


def cobbles(q, a, b, gap, s=1.5):
    d = np.empty(len(q)); c = np.empty(len(q))
    for i, (x, y, z) in enumerate(q): d[i], c[i] = cobble(x, y, s)
    k = mix(np.tile(np.array(rgb(a)), (len(q), 1)), rgb(b), np.clip(np.abs(c) % 1, 0, 1)); return mix(k, rgb(gap), smooth(.13, .04, d)), d


def paved(a, b, gap, s=1.5, yb=9):
    g = terrain(lambda x, y: 0, "#888", -14, 24, -13, yb, 760, 640, rough=.7); q = coords(g); c, d = cobbles(q, a, b, gap, s); paint(g, lambda _: c); q[:, 2] -= .055 * smooth(.20, .02, d); set_coords(g, q); return g


def poklic():
    sky("#2aa5c9", "#c9f0ea", "#ffe7bf", 1.0, "#7ad3df")
    sun(4.2, 38, -44, "#ffeecd", 3)
    paved("#e0b98a", "#c99561", "#8f6240", 1.35, 24)
    H = lambda x, y: 0
    def shop(x, y, rz, s, wall, roof, aw, sign, fl=2, ss=1.0):
        o = lib_(house(wall, roof, aw, fl, .62, .5)); inst(o, (x, y, 0), rz, s)
        g = []; n = 12
        for k in range(n): g.append(grid(lambda u, v, k=k: (-.31 + .62 * (k + u) / n, -.25 - .16 * v, .225 - .07 * v - .006 * math.sin(u * math.pi) * -1), 4, 8, color=aw if k % 2 else "#fff8ea", rough=.7))
        a = lib_(join(g)); modify(a, "SOLIDIFY", thickness=.006); inst(a, (x, y, 0), rz, s)
        a_ = math.radians(rz); z = (.22 * fl + .30) * s; it = inst(item(sign), (x, y, z), rz, s * .38 * ss)
    shop(-4.9, 5.6, 26, 4.6, "#ffd9a0", "#b8452c", "#e63946", "chefhat", 2); shop(-1.6, 9.8, 8, 4.8, "#a9ddd0", "#7a4a8f", "#ff8a1f", "palette", 2); shop(2.6, 10.4, -3, 5.2, "#ffb59c", "#2f6f8f", "#2f86eb", "camera", 3); shop(7.0, 9.6, -12, 5.2, "#fff0c9", "#c8502e", "#2fae66", "scissors", 2); shop(11.4, 7.4, -24, 5.6, "#c4d8f5", "#8a3f2a", "#e63969", "stetho", 3)
    shop(15.8, 12, -20, 6, "#ffd9a0", "#2f7a6b", "#ff8a1f", "firehat", 2); shop(-8.6, 11, 30, 6, "#d7c4f2", "#b8452c", "#2fae66", "camera", 3)
    # fire station with engine
    R_ = "#d8362c"
    e = [box((2.1, .95, .70), (.25, 0, .72), R_, bev=.09, seg=5, rough=.25, coat=.6), box((.85, .97, .98), (-1.15, 0, .86), R_, bev=.13, seg=5, rough=.25, coat=.6), box((3.1, .98, .10), (-.12, 0, .46), "#ffffff", bev=.03), box((.60, 1.0, .36), (-1.18, 0, 1.08), "#bfe9ff", bev=.05, rough=.08, coat=1), box((.05, .80, .38), (-1.58, 0, 1.08), "#bfe9ff", bev=.02, rough=.08, coat=1)]
    e += [tube([(-.75, y, 1.22), (1.55, y, 1.32)], .035, "#e3e8ed", rough=.25, metal=.9, sub=2) for y in (-.18, .18)] + [tube([(x, -.18, 1.245 + (x + .4) * .04), (x, .18, 1.245 + (x + .4) * .04)], .022, "#e3e8ed", rough=.25, metal=.9, sub=1) for x in np.linspace(-.6, 1.45, 11)]
    e += [ell((.11, .11, .10), (-1.15, y, 1.39), c, n=24, emit=2.0) for y, c in ((-.2, "#4aa8ff"), (.2, "#4aa8ff"))] + [box((.42, .02, .34), (x, -.485, .74), "#e3e8ed", bev=.02, rough=.3, metal=.8) for x in (-.35, .20, .75)]
    for x in (-1.05, .80):
        for y in (-.44, .44): w = lathe([(0, .06), (.12, .06), (.14, .09), (.25, .09), (.28, .05), (.28, -.07), (0, -.07)], seg=50, sub=3, rough=.5); paint(w, lambda q: mix(np.tile(np.array(rgb("#26282e")), (len(q), 1)), rgb("#eef1f4"), np.hypot(q[:, 0], q[:, 1]) < .15)); place(w, (x, y, .30), (90 if y < 0 else -90, 0, 0)); e.append(w)
    e += [ell((.03, .09, .09), (-1.60, y, .60), "#fff3c0", n=20, emit=1.5) for y in (-.32, .32)]
    place(join(e), (6.6, 3.6, 0), (0, 0, 16), 1.25)
    # tower crane
    Y = "#ffb81c"
    def truss(p, q, w, n, c=Y):
        p, q = np.array(p, float), np.array(q, float); d = (q - p) / np.linalg.norm(q - p); a = np.cross(d, (0, 1, 0)); a /= np.linalg.norm(a); b = np.cross(d, a); o = []
        cs = [a * sx * w / 2 + b * sy * w / 2 for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for c_ in cs: o.append(tube([p + c_, q + c_], w * .075, c, seg=8, sub=1, rough=.4))
        for i in range(n):
            t0, t1 = p + (q - p) * i / n, p + (q - p) * (i + 1) / n
            for k in range(4): o.append(tube([t0 + cs[k], t1 + cs[(k + 1) % 4]], w * .05, c, seg=6, sub=1, rough=.4)); o.append(tube([t1 + cs[k], t1 + cs[(k + 1) % 4]], w * .05, c, seg=6, sub=1, rough=.4))
        return o
    truss((-2.6, 21, 0), (-2.6, 21, 9.0), .8, 11); truss((-6.6, 21, 9.4), (6.2, 21, 9.4), .7, 18); tube([(-2.6, 21, 9.6), (-2.6, 21, 11.2)], .12, Y); [tube([(-2.6, 21, 11.1), (x, 21, 9.7)], .035, "#39404a", seg=6, sub=1) for x in (-6, 2.4, 5.6)]
    box((1.0, .9, 1.0), (-2.0, 20.6, 8.8), "#ff8a1f", bev=.1); box((1.4, .9, 1.0), (-6.0, 21, 8.8), "#8d97a3", bev=.08); tube([(3.6, 21, 9.1), (3.6, 21, 6.9)], .03, "#39404a", seg=6, sub=1); inst(item("hammer"), (3.6, 21, 5.4), 0, 1.7)
    # building under construction + scaffold
    for f in range(4):
        box((4.6, 2.6, .18), (13.4, 22, .2 + f * 2.0), "#d9d2c4", bev=.02); [box((.22, .22, 2.0), (13.4 + x, 22 + y, 1.2 + f * 2), "#c4bcab", bev=.02) for x in (-2.1, 0, 2.1) for y in (-1.1, 1.1) if f < 3]
    # skyline
    for i in range(24):
        y = R.uniform(27, 46); x = R.uniform(-4.2, 9.2) * (y + D) / D; w, hh = R.uniform(1.8, 3.4), R.uniform(3.0, 7.6) * (.8 + y * .008); c = R.choice(["#8ecfd0", "#a5dcd2", "#ffd2a8", "#f7b79c", "#b9c9e8"]); box((w, 2, hh), (x, y, hh / 2), c, bev=.06, rough=.8)
        for a in np.arange(-w / 2 + .35, w / 2 - .2, .5):
            for z in np.arange(.8, hh - .4, .7): box((.26, .05, .38), (x + a, y - 1.0, z), "#fff4cf" if R.random() < .5 else "#6fa8bd", bev=0, seg=1, rough=.3)
    # street props
    cone = lib_(join([box((.42, .42, .05), (0, 0, .025), "#ff7a1a", bev=.02), lathe([(.16, .04), (.035, .60), (0, .61)], "#ff7a1a", seg=40, sharp=True, rough=.5), lathe([(.118, .22), (.082, .38)], "#ffffff", seg=40, sharp=True, rough=.5)]))
    for x, y, s in ((3.6, 2.0, 1.1), (4.4, .9, 1.0), (-3.5, 1.4, 1.1), (9.0, .4, 1.1)): inst(cone, (x, y, 0), x * 20, s)
    cr = [box((1, .8, .05), (0, 0, .03), "#c98a4a", bev=.01)] + [box((1, .05, .16), (0, s * .39, .15 + k * .2), "#d99a55", bev=.012) for s in (-1, 1) for k in range(3)] + [box((.05, .8, .16), (s * .49, 0, .15 + k * .2), "#d99a55", bev=.012) for s in (-1, 1) for k in range(3)] + [box((.08, .08, .70), (a * .47, b * .37, .35), "#a86a34", bev=.012) for a in (-1, 1) for b in (-1, 1)]
    cr = lib_(join(cr)); inst(cr, (-3.7, 2.9, 0), 20, 1.2); inst(cr, (-2.12, 2.5, 0), -8, .9); inst(cr, (4.3, 4.0, 0), -20, 1.2); inst(item("hammer"), (4.3, 3.9, .55), 0, 1.1); inst(cr, (9.6, 2.2, 0), 10, 1.3); inst(item("camera"), (9.6, 2.1, .86), 14, 1.1)
    tb = [box((1.62, .62, .07), (0, 0, .60), "#d99a55", bev=.02, rough=.6)] + [box((.07, .60, .07), (s * .62, 0, .54), "#a86a34", bev=.015) for s in (-1, 1)] + [box((.07, .07, .62), (s * .62, t * .20, .29), "#a86a34", rot=(t * 11, 0, 0), bev=.015) for s in (-1, 1) for t in (-1, 1)]
    place(join(tb), (1.97, 3.0, 0), (0, 0, -3), (1, 1, 1))
    lp = item("lamp"); [inst(lp, (x, y, 0), 0, s) for x, y, s in ((-2.9, 5.4, 2.6), (4.7, 6.6, 2.7), (9.3, 5.0, 2.7))]
    pt = [lathe([(0, 0), (.28, 0), (.36, .40), (.40, .42), (.36, .46), (0, .42)], "#d9693f", seg=40, sharp=True, rough=.7)] + [tree(1.0, ("#2f8f4a", "#8fd15a"), 4)]; place(pt[1], (0, 0, .35)); pt = lib_(join(pt)); [inst(pt, (x, y, 0), x * 50, s) for x, y, s in ((-3.3, 6.0, 1.3), (.2, 7.6, 1.5), (4.9, 7.4, 1.5), (9.0, 6.4, 1.6), (8.3, 1.0, 1.2))]
    # bunting
    cols = ["#e63946", "#ffd23f", "#2fae66", "#38b6e8", "#ff8a1f"]
    for (a, b, sg) in (((-4.4, 4.6, 5.0), (3.2, 7.4, 5.6), .9), ((3.2, 7.4, 5.6), (10.6, 5.0, 5.2), .9)):
        P = lambda t: np.array(a) * (1 - t) + np.array(b) * t - np.array((0, 0, 4 * sg * t * (1 - t))); tube([P(t) for t in np.linspace(0, 1, 12)], .014, "#ffffff", seg=6)
        for k in range(22): p = P((k + .5) / 22); prism([(-.13, 0), (.13, 0), (0, -.30)], .012, cols[k % 5], bev=.002, loc=tuple(p))
    C = [cloud(i, "#ffffff", "#cfeaf0") for i in range(3)]; [inst(C[i % 3], p[:3], 0, p[3]) for i, p in enumerate(((-9, 50, 12.4, 3), (5, 56, 14.6, 3.4), (15, 52, 12, 3), (26, 56, 13.6, 4), (-2, 60, 11.5, 2.6)))]
    g = [tuft(("#5fae45", "#b7ea72"), h=.2) for _ in range(3)]; scatter(g, 90, H, (-4, 12), (-9, 7), (.6, 1), lambda x, y: clearing(x, y, 3, 4) > .6)
    return dict(fog=("#bfe9ec", 27, .014, .55), ev=-.18)


def mesto():
    sky("#0f1f52", "#e8896f", "#ffc58f", .62, "#5b4d93")
    sun(3.4, 17, -62, "#ffa58a", 4)
    area((-7, -14, 9), (0, 1, 1), 430, "#8fa8ff", 7)
    g = paved("#8c86a0", "#6d6a88", "#3c3a5c", 1.35, 6.4)
    H = lambda x, y: 0
    # lake with a quay
    w = grid(lambda u, v: (-60 + 130 * u, 6.2 + 62 * v ** 1.5, -.16), 260, 260, color="#2b5a96", rough=.045, coat=1); q = coords(w); q[:, 2] += .020 * fbm(q * (.8, 2.6, 1), 1.0, 3); set_coords(w, q)
    for x in np.arange(-9, 20, 1.02): box((1.0, .55, .34), (x, 6.3, -.02), mix(rgb("#a59db5"), rgb("#7f7896"), R.random()), bev=.05, rough=.8); box((1.0, .4, .8), (x, 6.45, -.45), "#5d5876", bev=.04)
    isl = item("bled")
    # church island without its little water disc
    is_ = lathe([(0, .25), (.8, .25), (1.25, .05), (1.4, -.2), (0, -.3)], seg=80, sub=6); displace(is_, .15, 1.6); paint(is_, noisy("#5f9a4a", "#2f5f3c", 2)); place(is_, (2.1, 26, -.05), scale=2.3)
    ch = lib_(I.church()); inst(ch, (2.1, 25.8, .45), 22, 3.6)
    TR = [lib_(tree(.4, ("#2c6a42", "#6fae4a"), s)) for s in (1, 2, 3)]; PN = [lib_(pine(.5)), lib_(pine(.6, ("#173f3c", "#3f7f5a")))]
    for i in range(22): a = R.uniform(0, TAU); r = R.uniform(1.4, 2.8); (abs(math.cos(a) * r) < .9 and math.sin(a) < 0) or inst(R.choice(TR + PN), (2.1 + math.cos(a) * r, 26.2 + math.sin(a) * r, .36), a * 57, R.uniform(2.6, 4.2))
    for k, a in enumerate((0, 1)): light((2.1 + (a * 2 - 1) * 1.2, 23.6, 1.2), 160, "#ffc36b", .3)
    # castle cliff
    cf = lathe([(0, 5.2), (1.6, 5.1), (2.4, 4.2), (2.9, 2.2), (3.8, .5), (4.6, -1), (0, -1.2)], seg=90, sub=8, rough=.95); displace(cf, 1.0, .75, 5, 2); paint(cf, lambda q: mix(noisy("#a79fb0", "#5d5674", .9, 1.3)(q), rgb("#46804a"), .8 * smooth(.1, .4, fbm(q, .6, 3, 7) + .08 * q[:, 2] - .15))); place(cf, (11.6, 30, -.3), scale=1.15)
    inst(item("castle"), (11.5, 29.4, 4.7), 0, 3.4); light((9.8, 26, 6.6), 420, "#ffc36b", .4); light((13, 26, 6.6), 300, "#ffc36b", .4)
    cf2 = copy(cf, (0, 0, 0)); place(cf2, (-19.5, 4, -1.2)); [inst(R.choice(PN + TR), (-7.9 + R.uniform(-3, 3), 33 + R.uniform(-3, 1), 3.4 + R.uniform(-1, .5)), 0, 3.6) for _ in range(16)]
    # far shore + alps
    for i in range(170): y = R.uniform(44, 56); x = R.uniform(-4.5, 10) * (y + D) / D; inst(R.choice(PN), (x, y, -.6 + (y - 44) * .10), 0, R.uniform(4, 7.5))
    sh = grid(lambda u, v: (-40 + 100 * u, 42 + 24 * v, -.8 + 3.2 * v), 60, 20, color="#24463f", rough=1)
    M = [mountain(i, "#8a86b8", "#565488", "#fff0ee", 16, 15, .20) for i in range(3)]
    for x, y, s, k in ((-16, 76, .98, 0), (-3, 82, 1.12, 1), (9, 78, .92, 2), (20, 84, 1.24, 0), (34, 80, 1.05, 1), (-30, 82, 1.05, 2), (46, 84, 1.1, 2)): inst(M[k], (x, y, 1.0), x * 31, s)
    # town houses framing the square
    hs = [lib_(house(*a)) for a in (("#ffcf8a", "#a8452f", "#2f8a72", 3), ("#8ed0c4", "#7d3a35", "#e0603a", 3), ("#ffab91", "#8a3f3a", "#3f6fb0", 2), ("#f4e3b8", "#a8452f", "#7a4a8f", 3), ("#c9b4ec", "#7d3a35", "#2f8a72", 2))]
    for k, x, y, r, s in ((0, -5.0, 3.6, 32, 4.4), (1, -7.0, 1.2, 40, 4.6), (3, 9.7, 4.2, -26, 5.0), (2, 11.8, 1.8, -34, 5.4), (4, 7.6, 5.1, -12, 4.0), (2, -4.2, 5.3, 20, 3.6)): inst(hs[k], (x, y, 0), r, s); light((x + (1.6 if x < 0 else -1.6), y - 1.7, 1.5), 34, "#ffb75e", .2)
    lp = item("lamp")
    for x, y, s in ((-3.2, 1.7, 2.7), (3.5, 5.0, 2.8), (6.5, 1.2, 2.9), (-2.4, 5.4, 2.5), (8.4, -1.4, 2.9)): inst(lp, (x, y, 0), 0, s); light((x, y - .3, s * 1.0), 85, "#ffc067", .15)
    dg = item("dragon"); inst(dg, (5.2, 4.3, 0), -8, 2.4); light((5.0, 2.2, .5), 30, "#ffd08a", .2)
    # string lights
    for a, b, sg in (((-4.2, 2.6, 5.2), (3.5, 5.0, 3.3), .5), ((3.5, 5.0, 3.3), (9.0, 2.8, 5.6), .7), ((-3.2, 1.7, 3.0), (-6, -3, 5.4), .5)):
        P = lambda t: np.array(a) * (1 - t) + np.array(b) * t - np.array((0, 0, 4 * sg * t * (1 - t))); tube([P(t) for t in np.linspace(0, 1, 12)], .010, "#22233a", seg=6)
        for k in range(20): p = P((k + .5) / 20); ell((.05, .05, .065), p - (0, 0, .07), R.choice(["#ffd98a", "#ffd98a", "#ff9f6b", "#ffe9b8"]), n=14, emit=9)
    # pletna boats, bench, flower tubs
    for x, y, r, s in ((-1.4, 11, 14, 1.0), (6.4, 15, -20, 1.0), (-3.4, 18, 8, 1.0)):
        bt = grid(lambda u, v: ((u - .5) * 3, (v - .5) * .95 * math.sin(math.pi * (.08 + .84 * u)) ** .6 * 1.5, .35 * (2 * v - 1) ** 2 + .35 * (2 * u - 1) ** 4), 40, 16, color="#8a4f2e"); modify(bt, "SOLIDIFY", thickness=.06); cn = grid(lambda u, v: ((u - .5) * 1.7, (v - .5) * 1.1, 1.0 + .22 * math.sin(math.pi * v)), 10, 12, rough=.8); paint(cn, lambda q: mix(np.tile(np.array(rgb("#e4572e")), (len(q), 1)), rgb("#fff2d6"), np.sin(q[:, 0] * 12) > 0)); modify(cn, "SOLIDIFY", thickness=.03)
        j = join([bt, cn] + [tube([(sx * .8, sy * .45, .1), (sx * .8, sy * .5, 1.02)], .025, "#fff2d6", seg=6, sub=1) for sx in (-1, 1) for sy in (-1, 1)] + [ell(.09, (1.25, 0, .75), "#ffd98a", n=14, emit=8)]); place(j, (x, y, -.24), (0, 0, r), s)
    tb = [lathe([(0, 0), (.36, 0), (.42, .40), (.36, .42), (0, .36)], "#8a5a3f", seg=30, sharp=True)] + [ell(R.uniform(.07, .11), (R.gauss(0, .17), R.gauss(0, .17), .45 + R.uniform(0, .14)), R.choice(["#ff4d6d", "#ff8fab", "#ffffff", "#c77dff", "#4f9a4a", "#4f9a4a"]), n=12) for _ in range(46)]; tb = lib_(join(tb)); [inst(tb, (x, y, 0), x * 50, s) for x, y, s in ((-3.3, .6, 1.0), (-2.7, 5.6, 1.1), (4.1, 5.5, 1.1), (6.6, 5.5, 1.1), (7.4, .8, 1.2), (3.6, 4.0, .9))]
    # stars + moon
    for _ in range(260): y = 130; x = R.uniform(-4, 9.5) * 8.6; ell(R.uniform(.04, .12), (x, y, R.uniform(17, 34)), "#ffffff", n=6, emit=R.uniform(1, 5))
    ell(2.0, (30, 125, 26), "#fff4dc", n=40, emit=5)
    return dict(fog=("#8f86c4", 40, .007, .42), ev=.35)


def izziv():
    """Daily challenge: graveyard under a blood moon."""
    sky("#0b0713", "#8e1d1c", "#a3281c", .62, "#2c0c20")
    sun(1.0, 34, -38, "#ff8a5c", 4)
    area((-7, -14, 9), (0, 0, 1), 1500, "#7f86ff", 7); area((9, -10, 7), (4, 2, 1), 520, "#ff5a3c", 6)
    def h(x, y):
        c = clearing(x, y, 3.6, 8)
        return c * (.9 * _n(x, y, .17, 5) + .25 + .045 * max(0, y - 4)) - .10 * (1 - c) * 0
    def col(q):
        n = fbm(q, .5, 4, 2); v = np.array([cobble(x, y, 1.15)[0] for x, y in q[:, :2]])
        c = mix(np.tile(np.array(rgb("#3a2c3c")), (len(q), 1)), rgb("#171019"), np.clip(.5 + n, 0, 1))
        d = np.hypot(q[:, 0] * .8, (q[:, 1] + .6) * .8) + .7 * fbm(q, .7, 2, 6); st = smooth(4.3, 3.4, d)
        c = mix(c, mix(rgb("#5b4a55"), rgb("#7a6268"), np.clip(.5 + n, 0, 1)), st)
        return mix(c, rgb("#ff3a12"), st * smooth(.075, .02, v) * .75)                              # ember light in the cracks
    t = terrain(h, col, rough=.95)
    ring_ = lambda r, n, k: [inst(k, (r * math.cos(a) * 1.18, r * math.sin(a) * 1.05 - .4, 0), R.uniform(0, 360), R.uniform(.5, .9)) for a in np.linspace(0, TAU, n + 1)[:-1] if not (-2.4 < a - TAU * .75 < 2.4 and math.sin(a) < -.55)]
    ring_(4.0, 34, rocks("#5a4a58", "#2a2030", 3)[0])
    # blood moon and torn clouds
    m = ell(1, n=140, rough=1, emit=1.0); paint(m, lambda q: mix(mix(np.tile(np.array(rgb("#ff7a45")), (len(q), 1)), rgb("#d8321d"), np.clip(.45 + 1.1 * fbm(q, 1.7, 4, 3), 0, 1)), rgb("#8a1712"), .7 * smooth(.12, .42, fbm(q, 2.6, 4, 8)))); m.data.materials[0] = material(rough=1, emit=.95); place(m, (5.5, 100, 15.5), scale=10.5)
    cl = [cloud(i + 20, "#5a1f2c", "#150a16", flat=.22) for i in range(4)]
    for i, (x, y, z, sc) in enumerate(((-9, 84, 13.6, 8), (17, 88, 18.4, 9), (2, 80, 20.4, 7.5), (30, 86, 12.5, 9), (-20, 86, 19, 9), (13, 78, 10.2, 5.5), (41, 90, 20, 10), (-2, 82, 8.8, 5))): inst(cl[i % 4], (x, y, z), 0, sc)
    # jagged peaks, castle on its crag
    M = [mountain(i + 3, "#4a2434", "#1a0d1a", "#6b2a30", 13, 12, .75) for i in range(3)]
    for x, y, sc, k in ((-18, 70, .8, 0), (-7, 76, .62, 1), (19, 74, .78, 2), (32, 70, 1.0, 0), (45, 76, 1.0, 1), (-30, 74, 1.1, 2)): inst(M[k], (x, y, 0), x * 31, (sc, sc, sc * 1.15))
    cf = lathe([(0, 7.4), (1.5, 7.3), (2.0, 6.0), (2.1, 4.0), (3.0, 1.8), (4.6, -.6), (0, -1)], seg=110, sub=10, rough=.95); displace(cf, 1.3, .7, 5, 6); displace(cf, .3, 2.6, 3, 2); paint(cf, noisy("#3b2536", "#150c17", .9, 1.3)); place(cf, (7.4, 40, -.2), scale=1.1)
    tw = []
    def spire(x, y, z, r, hh, rh, lean, lit=3):
        q = lathe([(r * 1.15, 0), (r * .92, hh * .3), (r * .86, hh * .85), (r * 1.2, hh * .95), (r * 1.2, hh)], seg=30, sub=6, rough=.9); paint(q, noisy("#43304a", "#1d1322", 1.6, 1.1)); k = lathe([(r * 1.42, 0), (r * .6, rh * .4), (r * .22, rh * .72), (0, rh)], "#1c1020", seg=24, sub=6, rough=.7); place(k, (0, 0, hh)); g = [q, k]
        for i in range(lit): a = -math.pi / 2 + R.uniform(-.8, .8); g.append(box((r * .34, r * .2, r * .75), (r * .92 * math.cos(a), r * .92 * math.sin(a), hh * (.32 + .22 * i)), "#ff9a2e", rot=(0, 0, math.degrees(a) + 90), bev=r * .1, seg=2, emit=5))
        place(place(join(g), rot=(0, lean, 0)), (x, y, z))
    for a in ((7.3, 40, 7.2, .72, 4.6, 2.5, -2, 3), (6.0, 39.4, 6.6, .42, 3.3, 1.7, -7, 2), (8.8, 39.5, 6.4, .48, 3.7, 2.0, 6, 2), (8.0, 38.8, 6.2, .34, 2.1, 1.3, 3, 2), (6.7, 38.7, 6.0, .32, 1.8, 1.2, -4, 1), (9.7, 40, 5.6, .30, 2.2, 1.3, 11, 1)): spire(*a)
    wl = box((3.4, .5, 1.7), (7.4, 39, 6.9), bev=.05, dens=.15); paint(wl, noisy("#3c2a42", "#1a111e", 1.5)); light((4.5, 32, 9.5), 2600, "#8f7dff", 1.5)
    # dead trees
    def dead(k):
        r = random.Random(k); o = []
        def grow(p, d, L, w, n):
            q = [np.array(p)]; v = np.array(d, float)
            for _ in range(4): v = v + np.array([r.gauss(0, .30), r.gauss(0, .22), r.gauss(.05, .16)]); v /= np.linalg.norm(v); q.append(q[-1] + v * L / 4)
            o.append(tube([tuple(a) for a in q], [w, w * .85, w * .72, w * .6, w * .42 if n else .006], seg=max(6, int(18 * w ** .3)), sub=5))
            if n:
                for i in range(3 if n > 1 else 2):
                    a = r.uniform(0, TAU); s_ = q[2 + i % 3]; grow(tuple(s_), v * .55 + np.array([math.cos(a), math.sin(a) * .7, .25 + r.random() * .4]), L * r.uniform(.55, .74), w * .45, n - 1)
        grow((0, 0, -.3), (r.uniform(-.15, .15), 0, 1), 3.0, .30, 4)
        for a in np.linspace(0, TAU, 6)[:-1] + r.random(): o.append(tube([(.1 * math.cos(a), .1 * math.sin(a), .55), (.42 * math.cos(a), .42 * math.sin(a), .14), (.95 * math.cos(a + .2), .95 * math.sin(a + .2), -.12)], [.17, .11, .03], seg=12))
        t = join(o); paint(t, noisy("#37263a", "#130b16", 2.2, 1.2)); return lib_(t)
    T = [dead(k) for k in (4, 9, 12)]
    for x, y, s, k in ((-4.7, 3.2, 1.25, 0), (8.6, 3.6, 1.35, 1), (-3.7, 12, 1.3, 2), (12.2, 11, 1.7, 0), (4.4, 17, 1.2, 1), (-8.5, 9, 1.7, 1), (15, 19, 1.8, 2), (.4, 24, 1.1, 0), (-9, 22, 1.7, 2), (21, 24, 1.9, 1)): inst(T[k], (x, y, h(x, y) - .1), x * 77, s)
    # gravestones
    G = []
    stone = noisy("#8d8296", "#4a4052", 5, 1.1)
    for k in range(4):
        if k < 2: q = prism([(-.27, 0), (.27, 0), (.27, .55)] + [(.27 * math.cos(a), .55 + (.27 if k == 0 else .16) * math.sin(a)) for a in np.linspace(.1, math.pi - .1, 16)] + [(-.27, .55)], .13, bev=.025, rough=.95)
        elif k == 2: q = join([box((.15, .13, .95), (0, 0, .47), bev=.025, dens=.05), box((.58, .13, .15), (0, 0, .66), bev=.025, dens=.05)])
        else: q = join([box((.5, .42, .16), (0, 0, .08), bev=.02, dens=.05), box((.36, .30, .10), (0, 0, .20), bev=.02, dens=.05), lathe([(.13, .24), (.10, .8), (.06, 1.12), (0, 1.2)], seg=5, sub=6, rough=.95)])
        modify(q, "TRIANGULATE"); modify(q, "SUBSURF", subdivision_type="SIMPLE", levels=2, render_levels=2); displace(q, .025, 6, 3, k); paint(q, lambda c: mix(stone(c), rgb("#3f5a3a"), .6 * smooth(.25, 0, c[:, 2]))); G.append(lib_(q))
    for x, y, k, s in ((-3.4, 1.9, 0, 1.15), (-2.5, 3.9, 2, 1.1), (3.0, 4.1, 1, 1.15), (4.3, 3.0, 0, 1.25), (5.5, 3.9, 2, 1.35), (6.9, 2.5, 3, 1.3), (1.0, 5.6, 3, 1.05), (-.9, 6.2, 1, 1.0), (2.2, 7.4, 2, 1.1), (4.6, 7.0, 0, 1.2), (7.9, 6.3, 1, 1.3), (-5.6, 5.2, 3, 1.2), (.2, 9.2, 0, 1.1), (6.5, 10, 3, 1.4), (9.8, 1.2, 0, 1.2), (3.3, 11, 1, 1.2), (-2.4, 9.8, 0, 1.1), (10.6, 7.8, 2, 1.5)): inst(G[k], (x, y, h(x, y) - .06), R.uniform(-22, 22), s, R.uniform(-9, 9), R.uniform(-10, 10))
    tomb = [box((1.72, .72, .13), (0, 0, .07), bev=.03, dens=.08), box((1.50, .56, .36), (0, 0, .30), bev=.03, dens=.08), box((1.78, .76, .12), (0, 0, .53), bev=.035, dens=.08)] + [box((.10, .06, .34), (x, -.29, .30), bev=.02, dens=.08) for x in (-.70, -.24, .24, .70)]
    tomb = join(tomb); displace(tomb, .022, 6, 3, 5); paint(tomb, lambda c: mix(stone(c), rgb("#3f5a3a"), .6 * smooth(.25, 0, c[:, 2]))); place(tomb, (1.97, 3.4, 0), (0, 0, -4))
    # iron fence behind the graves
    pk = lib_(join([tube([(0, 0, -.1), (0, 0, 1.15)], .022, "#17121c", seg=8, rough=.4, metal=.6), lathe([(.045, 1.13), (.03, 1.2), (0, 1.36)], "#17121c", seg=8, sub=3, rough=.4, metal=.6)]))
    fx = lambda t: (-9 + 24 * t, 13.4 + 1.2 * math.sin(t * 5))
    for i in range(84):
        x, y = fx(i / 83)
        if 1.2 < x < 2.8: continue
        inst(pk, (x, y, h(x, y)), 0, 1.25 if i % 7 else 1.6, R.uniform(-4, 4), R.uniform(-5, 5))
    for z in (.30, 1.05):
        for a, b in ((0, .42), (.50, 1)): tube([(*fx(t), h(*fx(t)) + z * 1.25) for t in np.linspace(a, b, 30)], .020, "#17121c", seg=6, sub=2, rough=.4, metal=.6)
    # pumpkins, candles, skulls
    pu, ca, sk = item("pumpkin"), item("candle"), item("skull")
    for x, y, s, r in ((-3.1, .55, .72, 22), (-2.55, .95, .45, 10), (3.55, 1.5, .85, -16), (4.35, 1.15, .52, -24), (6.1, .6, 1.0, -20), (8.2, .1, .75, -26), (-4.7, 1.4, .9, 26), (7.4, -2.6, .7, -28), (-2.2, 6.6, .8, 10), (-1.95, -5.2, .55, 24), (2.05, -6.2, .62, -20)): inst(pu, (x, y, h(x, y) - .03), r, s); light((x, y - .62 * s, h(x, y) + .28 * s), 13 * s * s, "#ff8a22", .1)
    for x, y, s in ((-2.85, 1.65, .55), (3.1, 3.4, .6), (4.9, 2.2, .65), (7.0, 1.6, .7), (5.2, -.6, .55), (-2.3, -3.6, .5), (2.4, -4.2, .5)): inst(ca, (x, y, h(x, y) - .02), x * 40, s); light((x, y - .2, h(x, y) + 1.0 * s), 20 * s, "#ffb454", .08)
    for x, y, s, r in ((5.6, 1.5, .50, 14), (-3.75, .1, .42, 34), (9.0, -1.4, .5, -20), (1.7, -5.0, .40, 20)): inst(sk, (x, y, h(x, y) - .04), r, s)
    # ravens and bats
    rv = lib_(join([ell((.10, .20, .11), (0, 0, .16), "#17131f", rot=(-24, 0, 0), rough=.35), ell((.075, .085, .075), (0, -.16, .30), "#17131f", rough=.35), lathe([(.030, 0), (.016, .06), (0, .11)], "#3a3340", seg=12, sub=3), prism([(-.05, 0), (.05, 0), (.07, .26), (-.07, .26)], .02, "#100d17", bev=.006)] + [ell(.014, (s * .058, -.205, .32), "#ff3b1f", n=10, emit=6) for s in (-1, 1)]))
    for x, y, z, r, s in ((5.5, 3.85, 1.36, 40, 1.25), (-2.5, 3.85, 1.08, -30, 1.1), (6.9, 2.5, 1.62, -60, 1.2)): inst(rv, (x, y, z + h(x, y) - .14), r, s)
    bt = item("bat")
    for x, y, z, s, r in ((1.0, 40, 10.2, 1.5, 20), (3.4, 46, 12.6, 1.2, -20), (-.8, 44, 12.8, 1.1, 0), (11, 42, 13, 1.5, 14), (-4.6, 40, 9.4, 1.2, 30), (15.5, 40, 10.6, 1.3, -24)): inst(bt, (x, y, z), r, s, 0, r * .6)
    g = [tuft(("#1d1722", "#5a4038"), h=.36) for _ in range(4)]
    scatter(g, 1500, h, (-9, 17), (-12, 14), (.7, 1.6), lambda x, y: clearing(x, y, 3.0, 4.4) > .5)
    scatter(rocks("#5d4f60", "#251c2a"), 60, h, (-8, 15), (-10, 11), (.4, 1.7), lambda x, y: clearing(x, y, 3.4, 5) > .6, .05)
    for i in range(170): x, y = R.uniform(-9, 17), R.uniform(-3, 20); ell(R.uniform(.010, .020), (x, y, R.uniform(.2, 5.2)), R.choice(["#ff7a2a", "#ffb347", "#ff4a1f"]), n=6, emit=9)
    return dict(fog=("#54254a", 22, .017, .50), skyfog=.12, ev=.62)


def obracun():
    """Boss fight: western town in front of a giant setting sun, in the carved style."""
    import carved as K; K.FLAT = True
    from carved import chunk, loft, cham, limb, slab, xf, timber, letter
    K.ALL.clear()
    X = lambda x, y: x * (y + D) / D                       # where to stand at depth y to show up at x on the stage
    sky("#4a1f66", "#e8604a", "#9a5a7a", .92, "#a84a7c")
    sun(2.6, 24, -52, "#ffc48a", 3)                        # key light that matches the figures
    s2 = bpy.data.objects.new("back", bpy.data.lights.new("back", "SUN")); s2.data.energy, s2.data.color, s2.data.angle = 4.5, rgb("#ffb04a"), .1
    s2.rotation_euler = Vector((.10, 1, .22)).to_track_quat("Z", "Y").to_euler(); bpy.context.collection.objects.link(s2)
    area((-7, -14, 9), (0, 2, 1), 1700, "#c79cff", 9); area((9, -12, 8), (6, 6, 1), 900, "#ff9ab0", 8)
    # painted sky: rays, clouds and the sun in flat rings
    cx, cz, Y = X(.75, 100), CZ + .55 * (100 + D) / D, 100
    def flat(V, F, col, e=1.0):
        o = make(V, F, smooth_shade=False); o.data.materials.clear(); o.data.materials.append(material(1, 0, e)); paint(o, col); return o
    ramp = lambda q: mix(mix(mix(np.tile(np.array(rgb("#ff9a3c")), (len(q), 1)), rgb("#e4573f"), smooth(4, 16, q[:, 2])), rgb("#a62f5c"), smooth(12, 26, q[:, 2])), rgb("#4c2069"), smooth(24, 42, q[:, 2]))
    n = 44; ring_ = [0, 12, 22, 34, 48, 70, 110]
    for k in range(n):
        V = [(cx + math.cos(a) * r, Y + 14, cz + math.sin(a) * r) for r in ring_ for a in (TAU * k / n, TAU * (k + 1) / n)]
        flat(V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(ring_) - 1)], lambda q, t=1.13 if k % 2 else .93: ramp(q) * t, .62)
    r_ = random.Random(5)
    for r, c, e, y in ((14.6, "#ffb63c", .75, 6), (12.6, "#ffd566", .85, 4), (10.4, "#fff0b0", 1.0, 2)):
        P = [(cx + math.cos(TAU * i / 22) * r * r_.uniform(.975, 1.02), Y + y, cz + math.sin(TAU * i / 22) * r * r_.uniform(.975, 1.02)) for i in range(22)]; flat(P, [tuple(range(22))[::-1]], c, e)
    for x, z, w, c in ((-2.9, 4.3, 1.5, "#c03a5e"), (-.6, 4.95, 1.0, "#b43a6a"), (2.7, 4.55, 1.3, "#e8674a"), (4.6, 5.0, 1.9, "#8a2f6a"), (7.0, 4.2, 1.6, "#d9534f"), (5.6, 3.7, .9, "#f08a4a"), (-1.9, 3.55, .8, "#f08a4a"), (.9, 5.3, .8, "#9a3568")):
        k = (100 + D) / D; w *= k; x, z = x * k, CZ + (z - 2.1) * k
        V = [(x - w * .5, Y - 4, z), (x - w * .22, Y - 4, z + w * .055), (x - w * .05, Y - 4, z + w * .10), (x + w * .16, Y - 4, z + w * .085), (x + w * .30, Y - 4, z + w * .035), (x + w * .52, Y - 4, z + w * .008), (x + w * .18, Y - 4, z - w * .030), (x - w * .2, Y - 4, z - w * .022)]
        flat(V, [tuple(range(8))], c, .62)
    # ground: broad flat patches, a wheel track that leads into town
    def h(x, y): return .16 * clearing(x, y, 4, 9) * _n(x, y, .22, 3) + max(0, y - 30) * .02
    def col(q):
        n = fbm(q, .34, 2, 4); c = mix(np.tile(np.array(rgb("#ea8a4c")), (len(q), 1)), rgb("#cd6a48"), smooth(-.05, .02, n)); c = mix(c, rgb("#f5a058"), smooth(.16, .20, fbm(q * (1, 1.6, 1), .5, 2, 9)))
        c = mix(c, rgb("#ffb060"), .75 * smooth(6, 34, q[:, 1])); c = mix(c, rgb("#8f4060"), .6 * smooth(-4, -13, q[:, 1]))
        d = np.abs(np.abs(q[:, 0] - .9 - .022 * q[:, 1] ** 2 * (q[:, 1] > 0)) - .8 - .10 * fbm(q, 1.5, 2, 1)); return mix(c, rgb("#93403c"), .55 * smooth(.20, .12, d) * smooth(-13, 4, q[:, 1]))
    g = terrain(h, col, rough=1); g.data.polygons.foreach_set("use_smooth", [False] * len(g.data.polygons))
    # mesas
    def mesa(x, y, w, hh, c, seed):
        r = random.Random(seed); m = 13; prof = [(1.25, -.5), (1.05, .30), (.86, .42), (.80, .92), (.72, 1.0)]
        xf(chunk(*loft([[(math.cos(TAU * i / m) * w * k * r.uniform(.90, 1.08), math.sin(TAU * i / m) * w * .6 * k, z * hh) for i in range(m)] for k, z in prof]), c, "matte", .10, .35, .35, 20), (X(x, y), y, 0))
    for a in ((-3.6, 62, 9, 8.6, "#8a2f58", 1), (-1.5, 74, 8, 5.4, "#a63a55", 2), (3.4, 70, 7, 6.4, "#a63a55", 3), (5.4, 60, 9, 9.6, "#8a2f58", 4), (8.6, 66, 12, 12.0, "#7a2a58", 5), (-7.5, 66, 13, 12, "#7a2a58", 6)): mesa(*a)
    WALL, DARK, TRIM, GLOW = "#8c3b6c", "#52244f", "#ffa050", "#ffd25e"
    def lit(P, d, y, c=GLOW, e=1.6): o = slab_(P, d, y); o.data.materials.clear(); o.data.materials.append(material(.4, 0, e)); paint(o, c); return o
    def slab_(P, d, y): V, F = slab(P, d, y); return make(V, F, smooth_shade=False)
    def shopfront(w, hh, face, sign, floors=1, wall=WALL, seed=0):
        """false front house, origin = middle of the doorstep"""
        random.seed(seed); k0 = len(K.ALL); extra = []; d = w * .9; n = int(face / .34)
        chunk(*loft([cham(w / 2 - .08, -.1, d, z, .02) for z in (0, hh)]), DARK, "wood", .02, .3, .3)
        P = [(-w / 2 + .02, hh), (w / 2 - .02, hh), (0, hh + w * .30)]; xf(chunk(*slab(P, d * .9, d * .5), DARK, "wood", .02, .4, .3))
        for i in range(n): timber(w * random.uniform(.99, 1.02), .12, face / n - .012, (0, 0, (i + .5) * face / n), col=mix(rgb(wall), rgb(DARK), random.uniform(0, .30)), strokes=0, st=3, bev=.014)
        for s in (-1, 1): timber(face + .06, .20, .16, (s * (w / 2 - .04), -.02, face / 2), (0, 90, 0), col="#a84a74", strokes=0, st=3)
        timber(w + .36, .34, .16, (0, -.05, face + .05), col=TRIM, strokes=0, st=3, bev=.03); timber(w + .16, .24, .10, (0, -.04, face - .16), col="#a84a74", strokes=0, st=3)
        for s in (-1, 1): chunk(*slab([(-.12, 0), (.12, 0), (.05, .34), (-.05, .34)], .14, -.05, face + .10, s * (w / 2 - .10)), TRIM, "wood", .02, .5, .2)
        sz = face - .62; L = len(sign) * .40; chunk(*slab([(-L / 2 - .22, -.30), (L / 2 + .22, -.30), (L / 2 + .22, .30), (-L / 2 - .22, .30)], .08, -.12, sz), DARK, "wood", .03, .7, .1)
        x = -L / 2
        for ch in sign: o = letter(ch, .50, .05, GLOW); o.data.materials.clear(); o.data.materials.append(material(.5, 0, .85)); xf(o, (x + .20, -.19, sz)); x += .40
        wins = [(sx * w * .30, 1.10) for sx in (-1, 1)] + ([(sx * w * .27, 3.05) for sx in (-1, 0, 1)] if floors > 1 else [])
        for x, z in wins:
            q = lambda a, b: [(x - a, z - b), (x + a, z - b), (x + a, z + b), (x - a, z + b)]
            chunk(*slab(q(.36, .50), .10, -.08), DARK, "wood", .02, .8, .1); extra.append(lit(q(.27, .40), .05, -.13)); chunk(*slab(q(.022, .40), .05, -.16), DARK, "wood", 0, 0, 0); chunk(*slab(q(.27, .022), .05, -.16), DARK, "wood", 0, 0, 0)
        extra.append(lit([(-.42, .10), (.42, .10), (.42, 1.95), (-.42, 1.95)], .05, -.075, "#ffb84a", 1.1))
        for s in (-1, 1): xf(chunk(*slab([(0, .55), (.40, .55), (.40, 1.42), (.20, 1.52), (0, 1.62)] if s < 0 else [(-.40, .55), (0, .55), (0, 1.62), (-.20, 1.52), (-.40, 1.42)], .05), "#a84a74", "wood", .014, .6, .2), (s * .42, -.14, 0), (0, 0, s * 14))
        timber(w + .3, 1.35, .14, (0, -.70, .06), col="#b5533f", strokes=0, st=3); pz = 2.28     # porch
        o = timber(w + .5, 1.5, .10, (0, -.74, pz), (-9, 0, 0), col="#8f3450", strokes=0, st=3)
        timber(w + .56, .12, .16, (0, -1.44, pz - .09), col=TRIM, strokes=0, st=3)
        for x in (-w / 2, -w / 6 - .1, w / 6 + .1, w / 2): timber(pz - .15, .11, .11, (x, -1.30, pz / 2), (0, 90, 0), col="#a84a74", strokes=0, st=3); timber(.42, .08, .08, (x + (.14 if x < 0 else -.14), -1.30, pz - .24), (0, 45 if x < 0 else -45, 0), col="#a84a74", strokes=0, st=3)
        o = join(K.ALL[k0:] + extra); del K.ALL[k0:]; return lib_(o)
    def put(o, x, y, rz=0, s=1.0): inst(o, (X(x, y), y, h(X(x, y), y)), rz, s)
    put(shopfront(5.4, 3.0, 4.2, "BANKA", 1, "#773262", 1), -1.75, 13, 8, .98)
    put(shopfront(6.2, 3.3, 5.6, "SALON", 2, WALL, 2), 3.30, 11, -7, .98)
    put(shopfront(5.2, 3.0, 4.4, "HOTEL", 1, "#773262", 3), 7.3, 13, -16, 1.1); put(shopfront(4.6, 3.0, 4.0, "POŠTA", 1, "#8c3b6c", 4), -4.7, 11, 20, 1.0)
    for x, y, w, z, s in ((.75, 34, 4.4, 3.6, 7), (2.0, 30, 4, 4.4, 8), (-.45, 38, 5, 4.6, 9), (6.0, 28, 4.4, 4.6, 10)): put(shopfront(w, z * .7, z, "", 1, "#a84a74", s), x, y, 0, 1.0)
    # clock tower
    k0 = len(K.ALL); T = 8.6
    chunk(*loft([cham(w, w, w, z, .05) for z, w in ((0, 1.15), (.5, 1.1), (T, .92))]), "#773262", "wood", .03, .5, .25)
    for z in (2.4, 4.8, 6.4, T): chunk(*loft([cham(w, w, w, z + dz, .05) for dz, w in ((-.10, 1.12 - .02 * z), (.10, 1.14 - .02 * z))]), TRIM if z == T else "#a84a74", "wood", .02, .6, .2)
    chunk(*loft([cham(1.30, 1.30, 1.30, T + .1, .05), cham(1.22, 1.22, 1.22, T + .34, .05), cham(.03, .03, .03, T + 2.7, .01)]), DARK, "wood", .03, 1, .2, 30)
    c = [(.70 * math.cos(TAU * i / 12), 7.45 + .70 * math.sin(TAU * i / 12)) for i in range(12)]; e = [lit(c, .06, -.98, "#ffe6a0", 1.1)]; chunk(*slab([(x * 1.14, 7.45 + (z - 7.45) * 1.14) for x, z in c], .08, -.94), DARK, "wood", .02, .6, 0)
    for a, l in ((0, .52), (90, .36)): xf(chunk(*slab([(-.045, -.08), (.045, -.08), (.03, l), (-.03, l)], .04), DARK, "wood", 0, 0, 0), (0, -1.04, 7.45), (0, a, 0))
    for z in (3.4, 5.4): e.append(lit([(-.22, z - .4), (.22, z - .4), (.22, z + .3), (0, z + .52), (-.22, z + .3)], .06, -1.09 + .02 * z))
    o = lib_(join(K.ALL[k0:] + e)); del K.ALL[k0:]; put(o, 5.35, 19, -10, 1.0)
    # water tower
    k0 = len(K.ALL)
    for sx in (-1, 1):
        for sy in (-1, 1): timber(4.3, .20, .20, (sx * .95, sy * .8, 2.1), (0, 90 - sx * 6, 0), col="#773262", strokes=0, st=3)
        timber(3.3, .12, .12, (0, sx * .85, 1.5), (0, 42 * sx, 0), col="#8c3b6c", strokes=0, st=3); timber(3.0, .12, .12, (0, sx * .82, 2.95), (0, -36 * sx, 0), col="#8c3b6c", strokes=0, st=3)
    m = 12; rr = lambda q, z: [(math.cos(TAU * i / m) * q, math.sin(TAU * i / m) * q, z) for i in range(m)]
    chunk(*loft([rr(1.45, 4.15), rr(1.45, 4.35)]), "#a84a74", "wood", .02, .5, .2); chunk(*loft([rr(1.30, 4.35), rr(1.36, 5.4), rr(1.28, 6.4)]), lambda c, n: rgb("#8c3b6c") if int(math.atan2(n[1], n[0]) * 2 + 10) % 2 else rgb("#773262"), "wood", .02, .6, .3, 20)
    for z in (4.7, 5.9): chunk(*loft([rr(1.39, z - .05), rr(1.39, z + .05)]), DARK, "wood", .01, .5, 0)
    chunk(*loft([rr(1.52, 6.38), rr(1.50, 6.5), rr(.05, 7.35)]), DARK, "wood", .03, 1, .2, 20); chunk(*limb([(.9, -1.0, 4.5), (1.5, -1.5, 4.0)], [.10, .12], 7), DARK, "wood", .01, .6, 0)
    o = lib_(join(K.ALL[k0:])); del K.ALL[k0:]; put(o, -3.0, 8.5, 12, .92)
    # fences, cacti, barrels, crates, a wagon wheel
    def cactus(arms):
        k0 = len(K.ALL); q = [([(0, 0, -.1), (0, 0, .8), (.02, 0, 1.75), (0, 0, 2.05)], [.21, .24, .21, .07])] + [([(s * .1, 0, z), (s * .46, 0, z + .03), (s * .54, 0, z + .28), (s * .54, 0, z + l)], [.11, .14, .15, .05]) for s, z, l in arms]
        for P, w in q: chunk(*limb(P, w, 8), "#5a5a45", "matte", .03, .9, .35, 20)
        o = join(K.ALL[k0:]); del K.ALL[k0:]; return lib_(o)
    C = [cactus(((-1, .75, .75), (1, 1.05, .62))), cactus(((1, .6, .8),)), cactus(((-1, 1.0, .5), (1, .55, .9)))]
    for x, y, i, s, r in ((-2.95, 3.2, 0, .95, 10), (4.1, 4.4, 1, .9, -10), (6.7, 6.0, 0, 1.3, 20), (8.0, 1.0, 2, 1.2, 0), (-1.0, 22, 2, 1.3, 0), (2.15, 24, 0, 1.4, 0), (-3.3, -3.4, 2, .55, 24)): put(C[i], x, y, r, s)
    def barrel():
        k0 = len(K.ALL); m = 10; rr = lambda q, z: [(math.cos(TAU * i / m) * q, math.sin(TAU * i / m) * q, z) for i in range(m)]
        chunk(*loft([rr(.27, 0), rr(.33, .28), rr(.33, .52), rr(.27, .80)]), "#a8503a", "wood", .02, .6, .35, 20)
        for z, q in ((.16, .318), (.64, .318)): chunk(*loft([rr(q, z - .035), rr(q + .012, z + .035)]), DARK, "iron", .006, .7, 0)
        o = join(K.ALL[k0:]); del K.ALL[k0:]; return lib_(o)
    B = barrel(); [put(B, x, y, x * 70, s) for x, y, s in ((-2.65, 4.8, 1.1), (-2.38, 5.4, 1.1), (3.0, 6.2, 1.15), (3.32, 5.7, 1.15), (6.1, 4.0, 1.2))]
    def crate():
        k0 = len(K.ALL)
        for s in (-1, 1):
            for i in range(3): timber(.80, .06, .24, (0, s * .37, .14 + .26 * i), col="#b5633f", strokes=1, st=3); timber(.74, .06, .24, (s * .37, 0, .14 + .26 * i), (0, 0, 90), col="#a8553a", strokes=1, st=3)
        for i in range(3): timber(.80, .25, .05, (0, -.26 + .26 * i, .80), col="#c4703f", strokes=1, st=3)
        for x in (-.34, .34): timber(.80, .10, .10, (x, -.41, .41), (0, 90, 0), col="#93453a", strokes=0, st=3)
        o = join(K.ALL[k0:]); del K.ALL[k0:]; return lib_(o)
    Q = crate(); [put(Q, x, y, r, s) for x, y, r, s in ((-2.55, 2.2, 18, .95), (4.6, 2.8, -20, 1.1), (4.95, 3.6, 12, 1.0), (-2.62, -5.4, 24, .7))]
    k0 = len(K.ALL); m = 16; rr = lambda q, y: [(math.cos(TAU * i / m) * q, y, .62 + math.sin(TAU * i / m) * q) for i in range(m)]
    chunk(*loft([rr(.62, -.05), rr(.62, .05), rr(.50, .05), rr(.50, -.05)], closed=True), "#93453a", "wood", .014, .7, .2, 30); chunk(*limb([(0, -.10, .62), (0, .10, .62)], [.12, .12], 8, up=(0, 0, 1)), DARK, "wood", .01, .6, 0)
    for i in range(4): xf(timber(1.04, .06, .07, (0, 0, 0), (0, i * 45, 0), col="#a8553a", strokes=0, st=3)[0], (0, 0, .62))
    o = lib_(join(K.ALL[k0:])); del K.ALL[k0:]; inst(o, (X(3.75, 3.6), 3.6, 0), -14, 1.05, -14); inst(o, (X(-2.2, 7), 7, 0), 20, 1.0, -12)
    k0 = len(K.ALL)
    for x in (0, 1.3, 2.6): timber(1.1, .13, .13, (x, 0, .5), (0, 88, 0), col="#8f3f3a", strokes=0, st=3)
    for z in (.42, .82): timber(2.9, .07, .13, (1.3, -.06, z), (0, 1.5, 0), col="#a8503a", strokes=1, st=4)
    o = lib_(join(K.ALL[k0:])); del K.ALL[k0:]
    for x, y, r in ((4.9, 6.5, -8), (6.6, 5.8, -12), (8.3, 5.0, -16), (-6.0, 6, 14)): put(o, x, y, r, 1.05)
    stones = []
    for i in range(4): r = random.Random(i); m = 7; stones.append(chunk(*loft([[(math.cos(TAU * j / m) * q * r.uniform(.8, 1.2), math.sin(TAU * j / m) * q * r.uniform(.8, 1.2), z) for j in range(m)] for q, z in ((.26, -.05), (.30, .08), (.17, .22))]), "#9c4a44", "matte", .02, .8, .4, 20)); lib_(stones[-1])
    scatter(stones, 70, h, (-9, 16), (-11, 16), (.25, 1.0), lambda x, y: clearing(x, y, 3.0, 4.6) > .5, .02)
    grass = [tuft(("#8a4a3a", "#f0a04a"), h=.30, n=9) for _ in range(4)]; scatter(grass, 260, h, (-9, 17), (-11, 18), (.7, 1.5), lambda x, y: clearing(x, y, 3.2, 4.6) > .5)
    return dict(fog=("#f07a48", 34, .010, .50), skyfog=0, ev=.12)


def _own(name):
    """the towns of the other two bosses live in files of their own"""
    return lambda: __import__(name).world()


W_ = dict(postaja=_own("postaja"), prelaz=_own("prelaz"), obracun=obracun, izziv=izziv, hrana=hrana, zival=zival, predmet=predmet, drzava=drzava, poklic=poklic, mesto=mesto)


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
        sc.cycles.samples = 4; sc.cycles.use_denoising = False; sc.view_settings.view_transform = "Raw"; sc.view_settings.look = "None"; sc.view_settings.exposure = 0; vl.material_override = dm; old = sc.world; sc.world = None
        sc.render.image_settings.color_depth = "16"; sc.render.filepath = f"{pre}-depth.png"; bpy.ops.render.render(write_still=True); sc.world = old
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
            if what[:5] == "patch" or what not in ("all", "things", "cut") and n not in what.split("+"): continue
            # whole blocks of 8 pixels, so that the depth map (a quarter of the size) fits as well
            px = rw / (x1 - x0); a = [max(0, int((r[0] - x0) * px) // 8 * 8), max(0, int((z1 - r[3]) * px) // 8 * 8)]; b = [min(rw // 8 * 8, -(-int((r[1] - x0) * px) // 8) * 8), min(rh // 8 * 8, -(-int((z1 - r[2]) * px) // 8) * 8)]
            if what == "cut":                              # as on the plate of the usual size, and room for the soft edge
                k = scale / .85; x, y, w, h = [round(q * k) for q in P.placed()[name][v][n][:4]]; a = [max(0, x - 36), max(0, y - 36)]; b = [min(rw, x + w + 36), min(rh, y + h + 36)]
            border(*a, *b)
            o.hide_render = False; shoot(v, f"{outd}/{name}-{v}-{n}"); o.hide_render = True; sc.render.use_border = False; info["rects"][v][n] = [*a, *b]
        for _, o, _ in things: bpy.data.objects.remove(o)
        for o in gone: o.hide_render = False
    json.dump(info, open(f"{outd}/{name}.json", "w"))


if __name__ == "__main__":
    o = os.path.abspath(sys.argv[1]); os.makedirs(o, exist_ok=True)
    for n in sys.argv[2].split(","):
        render(n, o, sys.argv[3] if len(sys.argv) > 3 else "LP", float(sys.argv[4]) if len(sys.argv) > 4 else 1, int(sys.argv[5]) if len(sys.argv) > 5 else 128, sys.argv[6] if len(sys.argv) > 6 else "all")
