"""Building blocks shared by the food world, the night forest and the writing desk
(hrana.py, zival.py, predmet.py).  Positions "as in the picture" are given on the stage plane;
X and Z push them back to the depth y."""
import worlds as W
from worlds import *

X = lambda x, y: x * (y + D) / D
Z = lambda z, y: CZ + (z - CZ) * (y + D) / D
F = lambda y: max(y + D, 1) / D


def start():
    """this module holds its own copy of worlds.py: begin every world afresh"""
    W._c.clear(); W.R.seed(11); return W.R


class Way:
    """a bent line on the ground (path, stream) given as (x in the picture, depth, height)"""
    def __init__(self, pts, sub=14, lean=0.0):
        self.lean = lean
        self.P = catmull([(X(x, y), y, z) for x, y, z in pts], sub); d = np.diff(self.P[:, :2], axis=0)
        self.s = np.r_[0, np.cumsum(np.hypot(*d.T))]; self.T = np.gradient(self.P, axis=0); self.T /= np.linalg.norm(self.T[:, :2], axis=1)[:, None]

    def near(self, x, y):
        """distance to the line, its height there, how far along; the ground may lean over it by `lean` towards the eye"""
        d = np.hypot(self.P[:, 0] - x, self.P[:, 1] - y); i = int(d.argmin()); return float(d[i]), float(self.P[i, 2] + self.lean * (y - self.P[i, 1])), float(self.s[i])

    def at(self, s):
        f = lambda A: np.array([np.interp(s, self.s, A[:, k]) for k in range(3)]); return f(self.P), f(self.T)

    def ribbon(self, w, color, dz=0, n=16, bulge=0.0, **k):
        """w: width, a number or f(share along)"""
        m = len(self.P) - 1; N = np.column_stack([self.T[:, 1], -self.T[:, 0], self.T[:, 0] * 0])
        def f(u, v):
            i = int(round(v * m)); q = self.P[i] + N[i] * (u - .5) * (w(self.s[i] / self.s[-1]) if callable(w) else w); return (q[0], q[1], q[2] + self.lean * (q[1] - self.P[i][1]) + dz + bulge * (1 - (2 * u - 1) ** 2))
        return grid(f, n, m, color=color, **k)


def drip_shell(shape, edge, top=0.0, thick=.05, nu=150, nv=26, **k):
    """A coat of icing or sauce with a clean lip.  shape(a, t) -> point and outward normal of the thing below, t = 0 at
    the top; edge(a) = where the coat ends."""
    def f(u, v):
        a = u * TAU; e = edge(a); w = min(1, v * 1.12); t = top + (e - top) * w
        p, n = shape(a, t); b = thick * (1.0 + .55 * math.exp(-((w - .93) / .07) ** 2))
        if v > 1 / 1.12: b *= math.cos((v - 1 / 1.12) / (1 - 1 / 1.12) * math.pi / 2) * 1.0 - .02
        return tuple(np.asarray(p) + np.asarray(n) * b)
    return grid(f, nu, nv, **k)


def drips(seed, base, amount, n=9, width=.16):
    """f(angle): a wavy edge with n round runs of different length"""
    r = random.Random(seed); D_ = [((i + r.uniform(-.3, .3)) * TAU / n, r.uniform(.25, 1) * amount, width * r.uniform(.75, 1.25)) for i in range(n)]
    def f(a):
        return base + sum(q * math.exp(-(abs((a - c + math.pi) % TAU - math.pi) / w) ** 3) for c, q, w in D_)
    return f


def leaf(L=1.0, w=.36, col=("#2f8f5a", "#7fcf8a"), bend=.35, fold=.22, veins=0, n=(10, 18), thick=.012, rough=.5, teeth=0):
    """one leaf from the origin towards +X, tip hanging by `bend`"""
    def f(u, v):
        s = 2 * u - 1; b = w * math.sin(math.pi * min(1, v ** .75)) ** .9 * (1 - .15 * v) * (1 + teeth * abs((v * 9) % 1 - .5) * abs(s))
        return (L * v, s * b * .5, L * (.30 * math.sin(v * 2.2) - bend * v * v) + fold * abs(s) * b + .02 * veins * math.cos(v * 40 - abs(s) * 6) * abs(s))
    o = grid(f, *n, rough=rough); paint(o, lambda q: mix(mix(np.tile(np.array(rgb(col[0])), (len(q), 1)), rgb(col[1]), smooth(0, 1, q[:, 0] / L)), rgb(col[1]), .8 * smooth(w * .05, w * .015, np.abs(q[:, 1]))))
    modify(o, "SOLIDIFY", thickness=thick); return o


def puffs(seed, c1, c2, n=9, emit=0.0, long=1.0, voxel=.04):
    """a cartoon cloud: a few clear round heads on a flat foot, about 2.4 wide"""
    r = random.Random(seed); b = []
    for i in range(n):
        x = -1 + 2 * (i + .5) / n + r.uniform(-.06, .06); s = (.20 + .30 * (1 - x * x) * r.uniform(.6, 1.1)); b.append(ell((s * 1.05, s * .8, s), (x * long, r.uniform(-.12, .12), s * .62 + .10 * (1 - x * x)), n=28))
        if i % 2 and abs(x) < .6: s *= .72; b.append(ell(s, (x * long + r.uniform(-.1, .1), .05, .42 + s * .7), n=26))
    b.append(ell((1.12 * long, .30, .12), (0, 0, .08), n=40)); o = remesh(join(b), voxel, 2)
    deform(o, lambda q: np.column_stack([q[:, 0], q[:, 1], np.where(q[:, 2] < .04, .04 + (q[:, 2] - .04) * .25, q[:, 2])])); o.data.materials[0] = material(rough=1, emit=emit); paint(o, vgrad(c2, c1, 0, .55)); return lib_(o)


def ground(h, col, x=(-46, 66), y=(-14, 74), nx=420, ny=380, **k):
    return terrain(h, col, x[0], x[1], y[0], y[1], nx, ny, **k)


def veil(fn, nu, nv, color, alpha, strength=1.0):
    """a thin sheet of light (mist, a beam): color and alpha(u, v) from 0 to 1; it throws no shadow and has no depth"""
    us, vs = np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1); me = bpy.data.meshes.new("veil"); me.from_pydata([tuple(map(float, fn(u, v))) for v in vs for u in us], [], [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]); o = bpy.data.objects.new("veil", me); bpy.context.collection.objects.link(o); paint(o, color)
    c = np.ones((len(us) * len(vs), 4), np.float32); c[:, :3] = rgb(color); c[:, 3] = [np.clip(alpha(u, v), 0, 1) for v in vs for u in us]; o.data.color_attributes["Col"].data.foreach_set("color", c.ravel())
    n = f"veil{int(strength * 100)}"; m = bpy.data.materials.get(n)
    if not m:
        m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); a, e, t, x, out = [nt.nodes.new("ShaderNode" + k) for k in ("VertexColor", "Emission", "BsdfTransparent", "MixShader", "OutputMaterial")]
        a.layer_name = "Col"; e.inputs[1].default_value = strength; nt.links.new(a.outputs["Color"], e.inputs[0]); nt.links.new(a.outputs["Alpha"], x.inputs[0]); nt.links.new(t.outputs[0], x.inputs[1]); nt.links.new(e.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], out.inputs[0])
    o.data.materials.clear(); o.data.materials.append(m); o.name = "veil"; o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; return o


def mist(x0, x1, z0, z1, y, color, most, strength=.5, seed=0):
    """a bank of mist standing at the depth y, corners as in the picture; dense at its foot, ragged above"""
    top = lambda u: .72 + .28 * math.sin(u * 9 + seed) * math.sin(u * 4.3 + 2 * seed)
    return veil(lambda u, v: (X(x0 + (x1 - x0) * u, y), y, Z(z0 + (z1 - z0) * v, y)), 70, 16, color, lambda u, v: most * float(smooth(top(u), .1, v)) * float(smooth(0, .12, min(u, 1 - u))), strength)


def beam(top, foot, w0, w1, y, color, most, strength=.6):
    """a shaft of light, from top to foot (as in the picture), w0 wide above and w1 below"""
    def f(u, v): x = (top[0] + (foot[0] - top[0]) * v) + (u - .5) * (w0 + (w1 - w0) * v); return (X(x, y), y, Z(top[1] + (foot[1] - top[1]) * v, y))
    return veil(f, 16, 16, color, lambda u, v: most * math.sin(math.pi * u) ** 1.5 * float(smooth(0, .10, v)) * (1 - v) ** .7, strength)


def fern(seed, n=9, c=("#1c6b52", "#4fc08c"), L=(.6, .95)):
    """fronds in a ring; every leaflet is a clean pointed blade"""
    r = random.Random(seed); V, Q, C = [], [], []; a0, a1 = np.array(rgb(c[0])), np.array(rgb(c[1]))
    for k in range(n):
        a = TAU * (k + r.uniform(-.25, .25)) / n; l = r.uniform(*L); up = r.uniform(.9, 1.5); e, s = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0)); m = 15; tone = r.uniform(.75, 1.1)
        pt = lambda t: e * l * t ** 1.15 + np.array((0, 0, l * up * (t * 1.25 - t ** 2.3) * .95)); P = [pt(i / m) for i in range(m + 1)]
        for i in range(2, m + 1):
            t = i / m; w = l * .30 * math.sin(math.pi * min(1, (t * .93 + .07)) ** .85) ** .8 + .012; d = P[i] - P[i - 1]; d = d / np.linalg.norm(d); b = l / m * .46
            for g in (-1, 1):
                q = len(V); o = s * g; tip = P[i] + o * w + d * w * .45 - np.array((0, 0, w * .25)); mid = P[i] + o * w * .45 + d * w * .20
                V += [P[i] - d * b, mid - d * b * .9 + (0, 0, -.004), tip, mid + d * b * .9 + (0, 0, -.004), P[i] + d * b, mid + (0, 0, .018)]; Q += [(q, q + 1, q + 5), (q + 1, q + 2, q + 5), (q + 2, q + 3, q + 5), (q + 3, q + 4, q + 5), (q + 4, q, q + 5)]
                x = (a0 + (a1 - a0) * (.25 + .75 * t)) * tone; C += [x * .8, x * .9, x * 1.15, x * .9, x * .8, x * 1.05]
    me = bpy.data.meshes.new("fern"); me.from_pydata([tuple(map(float, v)) for v in V], [], Q); o = bpy.data.objects.new("fern", me); bpy.context.collection.objects.link(o); me.materials.append(material(rough=.6)); paint(o, "#ffffff"); D_ = np.ones((len(C), 4), np.float32); D_[:, :3] = np.clip(C, 0, 1); me.color_attributes["Col"].data.foreach_set("color", D_.ravel())
    return lib_(o)


def clump(seed, n=170, size=(1.5, .9, .55), c=("#0f3f45", "#2a8468"), l=(.34, .20)):
    """a mass of foliage: a dark core and single leaves around it"""
    r = random.Random(seed); core = ell((size[0] * .86, size[1] * .8, size[2] * .8), n=24, rough=1, color=mix(rgb(c[0]), (0, 0, 0), .45)); displace(core, .3, 1.6, 2, seed); V, Q, C = [], [], []; a0, a1 = np.array(rgb(c[0])), np.array(rgb(c[1]))
    for i in range(n):
        z = 1 - 2 * (i + .5) / n; a = i * 2.39996; q = math.sqrt(1 - z * z); d = np.array((q * math.cos(a), q * math.sin(a), z)); k = r.uniform(.78, 1.08); p = d * size * k; f = np.array((d[0] + r.uniform(-.5, .5), d[1] + r.uniform(-.5, .5), d[2] * .4 - .55 + r.uniform(-.3, .3))); f /= np.linalg.norm(f); s = np.cross(f, d + (0, 0, .01)); s /= np.linalg.norm(s) + 1e-6; u = np.cross(s, f); L = l[0] * r.uniform(.7, 1.25); w = l[1] * L / l[0]
        j = len(V); V += [p, p + f * L * .35 + s * w * .5 + u * .03, p + f * L * .7 + s * w * .36, p + f * L - u * .05, p + f * L * .7 - s * w * .36, p + f * L * .35 - s * w * .5 + u * .03, p + f * L * .5 - u * .02]; Q += [(j, j + 1, j + 6), (j + 1, j + 2, j + 6), (j + 2, j + 3, j + 6), (j + 3, j + 4, j + 6), (j + 4, j + 5, j + 6), (j + 5, j, j + 6)]
        x = a0 + (a1 - a0) * min(1, max(0, .35 + .5 * z + r.uniform(-.25, .25))); C += [x * .8, x, x, x * 1.2, x, x, x * .85]
    me = bpy.data.meshes.new("leaves"); me.from_pydata([tuple(map(float, v)) for v in V], [], Q); o = bpy.data.objects.new("leaves", me); bpy.context.collection.objects.link(o); me.materials.append(material(rough=.55)); paint(o, "#ffffff"); D_ = np.ones((len(C), 4), np.float32); D_[:, :3] = np.clip(C, 0, 1); me.color_attributes["Col"].data.foreach_set("color", D_.ravel())
    return lib_(join([o, core]))
