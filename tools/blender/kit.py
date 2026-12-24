"""Quick carving for whole backgrounds: many small solids that become one object at once.

A solid is a Piece (corners, faces, colour, width of its bevel); everything carved inside a
`with Block() as b:` becomes the hidden library object b.ob, which `inst` can repeat.  The
look is the one of carved.facet: flat planes, one narrow lighter bevel, colours that deepen
towards the bottom.  The materials add a painter's uneven hand, and the haze of the world
(HAZE) lies in them too, so that it needs no see-through sheets, which would spoil the depth map."""
from worlds import *
from carved import loft, limb, slab, cham
import carved as K

A = np.array
X = lambda x, y: x * (y + D) / D                            # where to stand at depth y to show up at x on the stage
Z = lambda z, y: CZ + (z - CZ) * (y + D) / D                # the same for heights
SHADE = A(rgb("#4a2f6b"))                                   # what the foot of every solid leans to; a world may change it
HAZE = {}                                                   # col, y (from, to), most, z (full below, none above); set by a world
PILE = []
MATS = dict(matte=dict(rough=.85), wood=dict(rough=.72, grain=.16, scale=2.2), stone=dict(rough=.92, grain=.20, scale=3.2), iron=dict(rough=.42, metal=.65, grain=.06), snow=dict(rough=.62, grain=.05, scale=1.2),
            leaf=dict(rough=.9, grain=.22, scale=1.4), wet=dict(rough=.18, grain=.08), brass=dict(rough=.34, metal=.55, grain=.06))


# ---------------------------------------------------------------- materials
class Nodes:
    """a short hand for shader nodes: every call returns the output of a new node"""
    def __init__(self, name):
        self.m = bpy.data.materials.new(name); self.m.use_nodes = True; self.t = self.m.node_tree; self.t.nodes.clear(); self.out = self.t.nodes.new("ShaderNodeOutputMaterial")

    def new(self, kind, ins=(), out=0, **k):
        n = self.t.nodes.new("ShaderNode" + kind)
        for a, b in k.items(): setattr(n, a, b)
        for i, v in (ins.items() if isinstance(ins, dict) else enumerate(ins)): self.put(n.inputs[i], v)
        return n.outputs[out]

    def put(self, s, v):
        if isinstance(v, bpy.types.NodeSocket): self.t.links.new(v, s); return
        if v is None: return
        if isinstance(v, str): v = (*rgb(v), 1)
        elif isinstance(v, (tuple, list, np.ndarray)) and len(v) == 3 and s.type == "RGBA": v = (*map(float, v), 1)
        s.default_value = v

    def f(self, op, a, b=None, c=None): return self.new("Math", [a, b, c], operation=op)
    def pos(self): return self.new("NewGeometry", out="Position")
    def split(self, v): n = self.new("SeparateXYZ", [v]).node; return n.outputs[0], n.outputs[1], n.outputs[2]
    def vec(self, x, y, z=0.0): return self.new("CombineXYZ", [x, y, z])
    def step(self, x, a, b, lo=0.0, hi=1.0): return self.new("MapRange", {0: x, 1: a, 2: b, 3: lo, 4: hi}, interpolation_type="SMOOTHSTEP")
    def noise(self, v, s, d=3, rough=.5, w=0): return self.new("TexNoise", {"Vector": v, "Scale": s, "Detail": d, "Roughness": rough, "Distortion": w})
    def mix(self, a, b, t):
        n = self.t.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"; self.put(n.inputs[0], t); self.put(n.inputs[6], a); self.put(n.inputs[7], b); return n.outputs[2]
    def mul(self, a, b):
        n = self.t.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = "MULTIPLY"; n.inputs[0].default_value = 1; self.put(n.inputs[6], a); self.put(n.inputs[7], b); return n.outputs[2]
    def grey(self, v): return self.new("CombineColor", [v, v, v])
    def ramp(self, x, stops, hard=False):
        n = self.t.nodes.new("ShaderNodeValToRGB"); self.put(n.inputs[0], x); e = n.color_ramp.elements; n.color_ramp.interpolation = "CONSTANT" if hard else "LINEAR"
        while len(e) < len(stops): e.new(.5)
        for q, (p, c) in zip(e, stops): q.position = p; q.color = (*rgb(c), 1)
        return n.outputs[0]

    def shade(self, col, rough=.8, metal=0.0, glow=None, power=0.0, bump=None, spec=.35, haze=True):
        """the usual surface, in the haze of the world"""
        k = {"Base Color": col, "Roughness": rough, "Metallic": metal, "Specular IOR Level": spec}
        if glow is not None: k["Emission Color"] = glow; k["Emission Strength"] = power
        if bump: k["Normal"] = self.new("Bump", {"Strength": bump[1], "Distance": bump[2], "Height": bump[0]})
        self.end(self.new("BsdfPrincipled", k), haze); return self.m

    def end(self, s, haze=True):
        if haze and HAZE:
            x, y, z = self.split(self.pos()); f = self.f("MULTIPLY", self.step(y, *HAZE["y"], 0.0, HAZE["most"]), self.step(z, HAZE["z"][0], HAZE["z"][1], 1.0, HAZE.get("rest", .25)))
            s = self.new("MixShader", [f, s, self.new("Emission", [HAZE["col"], HAZE.get("power", 1.0)])])
        self.t.links.new(s, self.out.inputs[0])


def stuff(name):
    """a material by its name in MATS; "glow:1.2" shines with that strength"""
    m = bpy.data.materials.get("kit " + name)
    if m: return m
    n = Nodes("kit " + name); c = n.new("VertexColor", layer_name="Col")
    if name.startswith("glow"):
        n.end(n.new("Emission", [c, float(name.split(":")[1])]), False); return n.m
    k = MATS[name]; g = k.get("grain", .12); o = n.new("TexCoord", out="Object"); s = k.get("scale", 1.6)
    q = n.f("ADD", n.f("MULTIPLY", n.noise(o, s, 2), .6), n.f("MULTIPLY", n.noise(o, s * 7, 3, .6), .4))
    return n.shade(n.mul(c, n.grey(n.step(q, .30, .70, 1 - g, 1 + g))), k["rough"], k.get("metal", 0), spec=k.get("spec", .3))


# ---------------------------------------------------------------- solids
class Piece:
    def __init__(self, V, F, col, m, bev, hi, grad, ang, soft):
        self.V = A(V, float); assert np.isfinite(self.V).all(); self.F = [tuple(f) for f in F]; self.m, self.bev, self.hi, self.grad, self.ang, self.soft = m, bev, hi, grad, ang, soft
        self.C = [rgb(col(self.V[list(f)].mean(0), _normal(self.V[list(f)]))) for f in self.F] if callable(col) else [rgb(col)] * len(self.F); PILE.append(self)

    def at(self, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
        s = (scale,) * 3 if isinstance(scale, (int, float)) else scale; m = A(Matrix.LocRotScale(Vector(loc), Euler([math.radians(r) for r in rot]), Vector(s)))
        self.V = self.V @ m[:3, :3].T + m[:3, 3]; return self


def _normal(p):
    n = np.cross(p, np.roll(p, -1, 0)).sum(0); return n / (np.linalg.norm(n) + 1e-12)


def carve(VF, col, m="matte", bev=.014, hi=.32, grad=.35, ang=38, soft=False): return Piece(*VF, col, m, bev, hi, grad, ang, soft)


def move(ps, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    for p in ps: p.at(loc, rot, scale)
    return ps


def chisel(pieces, name="block"):
    """all pieces to one object"""
    bm = bmesh.new(); col = bm.faces.layers.float_vector.new("c"); pid = bm.faces.layers.int.new("p"); worn = bm.faces.layers.int.new("w"); names = []; bev = {}
    for i, p in enumerate(pieces):
        if p.m not in names: names.append(p.m)
        vs = [bm.verts.new(v) for v in p.V]; new = []
        for f, c in zip(p.F, p.C):
            try: q = bm.faces.new([vs[k] for k in f])
            except ValueError: continue
            q[col] = c; q[pid] = i; q.material_index = names.index(p.m); q.smooth = p.soft; new.append(q)
        if len(new) > 1: bmesh.ops.recalc_face_normals(bm, faces=new)
        if p.bev:
            E = {e for f in new for e in f.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(p.ang)}
            if E:
                w = min(p.bev, .30 * min(e.calc_length() for f in new for e in f.edges)); w = 2 ** (round(math.log2(max(w, .0008)) * 2) / 2)
                if w > .001: bev.setdefault(w, []).extend(E)
    for w, E in bev.items():
        for f in bmesh.ops.bevel(bm, geom=E, offset=w, offset_type="OFFSET", segments=1, profile=.5, affect="EDGES", clamp_overlap=False, material=-1)["faces"]: f[worn] = 1
    me = bpy.data.meshes.new(name); lo = [p.V[:, 2].min() for p in pieces]; hi = [p.V[:, 2].max() for p in pieces]; out = []
    for f in bm.faces:
        p = pieces[f[pid]]; b = A(f[col]); a, h = lo[f[pid]], hi[f[pid]] - lo[f[pid]] + 1e-6; up = b * 0 + np.minimum(b * 1.9 + .05, 1)
        for l in f.loops:
            t = p.grad * (1 - min(max((l.vert.co.z - a) / h, 0), 1)) ** 1.3; c = b * (1 - t) + b * SHADE * 2.0 * t
            out += [*(c + (up - c) * p.hi if f[worn] else c), 1]
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    at = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER"); at.data.foreach_set("color", np.clip(out, 0, 1).astype(np.float32)); me.color_attributes.active_color = at
    for q in ("c", "p", "w"): me.attributes.remove(me.attributes[q])
    for m in names: me.materials.append(stuff(m))
    return o


class Block:
    """everything carved inside becomes one library object"""
    def __init__(self, show=False): self.show = show
    def __enter__(self): self.k = len(PILE); return self
    def __exit__(self, kind, *_):
        if kind: return False
        self.ob = chisel(PILE[self.k:]); del PILE[self.k:]
        if not self.show: lib_(self.ob)


def rect(x0, x1, z0, z1): return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
def ngon(r, n=12, x=0, z=0, a0=.5): return [(x + r * math.cos(TAU * (i + a0) / n), z + r * math.sin(TAU * (i + a0) / n)) for i in range(n)]
def rg(n, r, z, a0=.5, x=0, y=0): return [(x + r * math.cos(TAU * (i + a0) / n), y + r * math.sin(TAU * (i + a0) / n), z) for i in range(n)]
def arch(w, z0, z1, n=5, point=.0):
    """outline of a door or window with a round (point 0) or gothic top"""
    r = w / 2; P = [(-r, z0), (r, z0)]
    for i in range(n + 1): a = math.pi * i / n; P.append((r * math.cos(a), z1 - r * (1 + point) + r * (1 + point) * (math.sin(a) if not point else 1 - abs(math.cos(a)) ** 1.6)))
    return P


def turned(prof, n, col, m="matte", loc=(0, 0, 0), bev=.012, hi=.5, grad=.3, a0=.5, ang=24, scale=1.0):
    """facetted turned solid: [(radius, z), ...]"""
    return carve(loft([rg(n, max(r, .002), z, a0) for r, z in prof]), col, m, bev, hi, grad, ang).at(loc, scale=scale)


def board(poly, d, col, m="wood", y=0.0, bev=.014, hi=.4, grad=.2, **k): return carve(slab(poly, d, y), col, m, bev, hi, grad, **k)
def cube(a, b, col, m="wood", bev=.02, hi=.4, grad=.3): return carve(loft([[(x, y, z) for x, y in ((a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1]))] for z in (a[2], b[2])]), col, m, bev, hi, grad)


def bar(a, b, w, t, col, up=(0, 0, 1), m="wood", bev=.014, grain=0, jit=.006, taper=1.0, hi=.42, grad=.18, st=3, nails=(), tone=.10, ends=.35, r=random):
    """hewn beam from a to b, w wide and t thick; `up` is the way its face looks, grain and nails lie there"""
    a, b, u = A(a, float), A(b, float), A(up, float); L = np.linalg.norm(b - a); x = (b - a) / L; u = u - x * np.dot(u, x); u /= np.linalg.norm(u); y = np.cross(u, x)
    c = A(rgb(col)) * (1 + r.uniform(-tone, tone)); S = []
    for i in range(st):
        k = i / (st - 1); s = 1 + (taper - 1) * k; o = a + x * L * k
        S.append([o + y * (q * w / 2 * s + r.uniform(-jit, jit)) + u * (z * t / 2 + r.uniform(-jit, jit)) for q, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    V, F = loft(S); n = len(F); end = np.minimum(c * 1.5 + .02, 1) * ends + c * (1 - ends); p = carve((V, F), tuple(c), m, bev, hi, grad, 50); p.C[n - 2] = p.C[n - 1] = tuple(end)
    def on(s, q, e=.0035):
        """a point of the face: s along, q across (-1 .. 1)"""
        i = min(int(s * (st - 1)), st - 2); f = s * (st - 1) - i; l = S[i][3] * (1 - f) + S[i + 1][3] * f; h = S[i][2] * (1 - f) + S[i + 1][2] * f; return l + (h - l) * (q + 1) / 2 + u * e
    dark = tuple(c * .52)
    for g in range(grain):
        ln = r.uniform(.22, .55); s0 = r.uniform(.03, .97 - ln); q0 = ((g + .5) / grain * 2 - 1) * .78 + r.uniform(-.08, .08); k = 5; h = min(.010, w * .05) / (w / 2); lo, up_ = [], []
        for i in range(k): v = i / (k - 1); d = h * math.sin(math.pi * v) ** .6 + h * .08; q = q0 + .06 * math.sin(v * 5 + g); lo.append(on(s0 + ln * v, q - d)); up_.append(on(s0 + ln * v, q + d))
        carve((lo + up_, [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)]), dark, m, 0, 0, 0)
    for s in nails:
        for q in (-.55, .55) if w > .14 else (0,): o = on(s, q, -.004); z = .017; carve(loft([[o + (x * math.cos(e) + y * math.sin(e)) * z * f + u * h for e in (TAU * i / 6 for i in range(6))] for f, h in ((1, 0), (.6, .014))]), "#2c2430", "iron", 0, 0, 0)
    return p


def wire(P, w, col, m="iron", n=4, flat=1.0):
    u = A((.013, .013, .017)); u[np.argmin(np.ptp(A(P, float), axis=0))] = 1; return carve(limb(P, [w] * len(P) if isinstance(w, (int, float)) else w, n, flat, up=u), col, m, 0, 0, .1)
def sag(a, b, d, n=10): a, b = A(a, float), A(b, float); return [a + (b - a) * t - A((0, 0, d * 4 * t * (1 - t))) for t in np.linspace(0, 1, n + 1)]


def boulder(r, seed, col, m="stone", top=None, n=7, flat=.7):
    """broken stone with flat planes; `top` colours what looks upwards"""
    q = random.Random(seed); R = [[(math.cos(TAU * j / n + q.uniform(-.16, .16)) * r * k * q.uniform(.80, 1.2), math.sin(TAU * j / n) * r * k * q.uniform(.80, 1.2), r * flat * (z + q.uniform(-.09, .09))) for j in range(n)] for k, z in ((.92, -.25), (1.0, .25), (.78, .78), (.36, 1.08))]
    return carve(loft(R), (lambda p, k: rgb(top) if k[2] > .62 else rgb(col)) if top else col, m, r * .05, .45, .45, 18)


def glow(poly, d, y, col, e=1.2): return carve(slab(poly, d, y), col, f"glow:{e}", 0, 0, 0)


# ---------------------------------------------------------------- painted distance
def flat(P, col, e=.6, y=None):
    """painted polygon that takes no light; points of the stage plane when y is given"""
    V = [(X(a, y), y, Z(b, y)) for a, b in P] if y is not None else P; o = make(V, [tuple(range(len(V)))], smooth_shade=False)
    o.data.materials.clear(); o.data.materials.append(stuff(f"glow:{e}")); paint(o, col); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; return o


def halo_material():
    m = bpy.data.materials.get("halo") or bpy.data.materials.new("halo"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    a, e, t, x, o = [nt.nodes.new("ShaderNode" + k) for k in ("VertexColor", "Emission", "BsdfTransparent", "AddShader", "OutputMaterial")]; a.layer_name = "Col"
    nt.links.new(a.outputs["Color"], e.inputs[0]); nt.links.new(a.outputs["Alpha"], e.inputs[1]); nt.links.new(t.outputs[0], x.inputs[0]); nt.links.new(e.outputs[0], x.inputs[1]); nt.links.new(x.outputs[0], o.inputs[0]); return m


def veil(V, F, col, alpha):
    """a see-through shape; alpha per vertex.  Only for the far sky: the depth map sees it as solid"""
    me = bpy.data.meshes.new("v"); me.from_pydata([tuple(map(float, v)) for v in V], [], F); o = bpy.data.objects.new("v", me); bpy.context.collection.objects.link(o); me.materials.append(halo_material())
    at = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", np.column_stack([np.tile(rgb(col), (len(V), 1)), alpha]).astype(np.float32).ravel()); me.color_attributes.active_color = at
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; return o


def halo(x, z, r, col="#ffd98a", a=.5, y=90, wide=1.0):
    """soft light painted far behind a lamp"""
    k = (y + D) / D; n = 24; rings = [(.0, a), (.25, a * .55), (.5, a * .25), (.75, a * .08), (1, 0)]
    V = [(x * k + math.cos(TAU * i / n) * r * k * q * wide, y, Z(z, y) + math.sin(TAU * i / n) * r * k * q) for q, _ in rings for i in range(n)]
    return veil(V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(4) for i in range(n)], col, [w for _, w in rings for _ in range(n)])


def canvas(y, fn, x=(-5, 10), z=(-2, 7)):
    """the painted sky: a sheet at depth y; fn(nodes, x, z) gives its colour from the place on the stage plane"""
    o = make([(X(x[0], y), y, Z(z[0], y)), (X(x[1], y), y, Z(z[0], y)), (X(x[1], y), y, Z(z[1], y)), (X(x[0], y), y, Z(z[1], y))], [(0, 1, 2, 3)]); n = Nodes("canvas"); px, _, pz = n.split(n.pos()); k = D / (y + D)
    c = fn(n, n.f("MULTIPLY", px, k), n.f("ADD", n.f("MULTIPLY", n.f("SUBTRACT", pz, CZ), k), CZ)); n.end(n.new("Emission", [c, 1.0]), False)
    o.data.materials.clear(); o.data.materials.append(n.m); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; return o


def puffs(seed, n=5, w=1.0, h=.3):
    """outline of a carved cloud: flat below, heaps on top; and the line of its lit crown"""
    r = random.Random(seed); top = []
    for i in range(n):
        a, b = -w / 2 + w * i / n, -w / 2 + w * (i + 1) / n; k = math.sin(math.pi * (i + .5) / n) ** .8 * r.uniform(.7, 1.1)
        top += [(a + (b - a) * u, h * (k * v + .06)) for u, v in ((.10, .55), (.35, .95), (.65, 1.0), (.92, .62))]
    low = [(w * .56, 0), (w * .30, -h * .10), (w * .02, -h * .05), (-w * .28, -h * .12), (-w * .56, 0)]
    return top, low


def cloud_(x, z, w, h, seed, body, lit, y, e=.6, side=1, under=None):
    """long carved cloud: a lit crown, the body a step lower in front of it, a darker belly"""
    top, low = puffs(seed, max(3, int(3 + w)), w, h); P = [(x + a, z + b) for a, b in low]; flat([(x + a, z + b) for a, b in top] + P, lit, e, y)
    flat([(x + a * .985 - side * .035 * h * 4, z + b * .74) for a, b in top] + P, body, e, y - .4)
    flat([(x + a * .8 - side * .05 * h * 4, z + b * .34) for a, b in top[2:-1]] + P, under or tuple(A(rgb(body)) * .82), e, y - .8)


def ridge(pts, base, y, c, tones, e=.6, down=.10, light=None, seed=1):
    """range of hills in flat facets; `light` colours the facets that fall to the right"""
    r = random.Random(seed); c = A(rgb(c)); k = 0
    for a, b in zip(pts, pts[1:]):
        m = ((a[0] + b[0]) / 2 + r.uniform(-.1, .1) * (b[0] - a[0]), base + (min(a[1], b[1]) - base) * r.uniform(.35, .6)); q = A(rgb(light)) if light and b[1] < a[1] else c
        for t, P in ((tones[k % len(tones)], [a, b, m]), (tones[(k + 1) % len(tones)] * .96, [a, m, (m[0], base), (a[0], base)]), (tones[(k + 2) % len(tones)] * .92, [m, b, (b[0], base), (m[0], base)])): flat(P, np.clip((q if P[-1] is m else c) * t, 0, 1), e, y)
        k += 1


def peak(seed, w, h, rock, snow, dark=None, line=.45, n=26, rough=1.0, ridge_=.9, flat_=.5, deep=1.0):
    """carved mountain of flat triangles; snow lies where it is high and not too steep"""
    r = random.Random(seed); V = []
    for j in range(n + 1):
        for i in range(n + 1):
            x, y = (i / n * 2 - 1) * w, (j / n * 2 - 1) * w * deep; x += r.uniform(-.28, .28) * w / n * 2; y += r.uniform(-.28, .28) * w / n * 2; d = math.hypot(x, y / deep) / w
            q = noise.ridged_multi_fractal(Vector((x / w * 1.7, y / w * 1.7, seed * 3.7)), 1.0, 2.1, 4, 1.0, 2.0); V.append((x, y, max(0, 1 - d) ** 1.1 * h * (1 - .45 * rough + .42 * rough * q * ridge_) - .02 * h))
    F = []
    for j in range(n):
        for i in range(n):
            a, b, c, d = j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i
            F += [(a, b, c), (a, c, d)] if abs(V[a][2] - V[c][2]) < abs(V[b][2] - V[d][2]) else [(a, b, d), (b, c, d)]
    ro, sn, da = rgb(rock), rgb(snow), rgb(dark or rock)
    def col(p, q):
        up = abs(q[2]); t = p[2] / h; s = t + .22 * noise.noise(Vector((p[0] / w * 4, p[1] / w * 4, seed)))
        return sn if s > line and up > flat_ else tuple(mix(da, ro, .5 + .5 * noise.noise(Vector((p[0] / w * 7, p[2] / w * 7, seed)))))
    return carve((V, F), col, "matte", 0, 0, 0)


def ground(h, paint_, masks=None, name="ground", nx=300, ny=280, **k):
    """terrain whose picture is a shader, so that its lines stay sharp in every size; paint_(nodes, x, y, r, g, b)
    returns the arguments of Nodes.shade.  masks(corners) gives three soft masks that arrive as r, g, b."""
    g = terrain(h, masks or "#808080", nx=nx, ny=ny, **k); n = Nodes(name); x, y, _ = n.split(n.pos()); c = n.new("SeparateColor", [n.new("VertexColor", layer_name="Col")]).node
    m = n.shade(**paint_(n, x, y, c.outputs[0], c.outputs[1], c.outputs[2])); g.data.materials.clear(); g.data.materials.append(m)
    for a in ("Pid", "Rest"):                              # not for sharpen(): the shader is sharp already
        if a in g.data.attributes: g.data.attributes.remove(g.data.attributes[a])
    return g


# ---------------------------------------------------------------- growing things
def blades(cols, n=16, hh=.32, w=.013, lean=.55, seed=0):
    """tuft of flat grass blades"""
    r = random.Random(seed)
    with Block() as b:
        for i in range(n):
            a = r.uniform(0, TAU); q = r.uniform(0, .13); l = hh * r.uniform(.5, 1); d = A((math.cos(a), math.sin(a), 0)); s = A((-d[1], d[0], 0)) * w * r.uniform(.7, 1.2); o = d * q; k = lean * r.uniform(.4, 1.2) * l
            P = [o - s + A((0, 0, -.04)), o + s + A((0, 0, -.04)), o + d * k * .35 + s * .8 + A((0, 0, l * .6)), o + d * k * .35 - s * .8 + A((0, 0, l * .6)), o + d * k + A((0, 0, l))]
            c = mix(rgb(cols[0]), rgb(cols[1]), r.random()); p = carve((P, [(0, 1, 2, 3), (3, 2, 4)]), tuple(c), "leaf", 0, 0, .55); p.C[1] = tuple(np.minimum(c * 1.25, 1))
    return b.ob


def bare(seed, h=5.0, w=.34, col="#453860", col2="#2f2548", gen=4, n=7, bend=.30, spread=1.0, roots=6, m="wood", sides=3):
    """leafless old tree of crooked facetted limbs"""
    r = random.Random(seed); c1, c2 = rgb(col), rgb(col2)
    def tone(p, q): return c1 if q[0] < .15 and q[2] > -.5 else c2
    def grow(p, d, L, w, g):
        P = [A(p, float)]; v = A(d, float); k = 4 if g > 1 else 3
        for _ in range(k): v = v + A((r.gauss(0, bend), r.gauss(0, bend * .7), r.gauss(.04, .15))); v /= np.linalg.norm(v); P.append(P[-1] + v * L / k)
        W = [w * (1 - .42 * i / k) for i in range(k + 1)]
        if g == 0: W[-1] = .004
        if w > .10:                                          # bark: ridges and furrows that turn round the trunk
            Q = catmull(P, 2); e = np.interp(np.linspace(0, 1, len(Q)), np.linspace(0, 1, len(W)), W); q = 12; a0 = r.random(); V, F = limb(Q, e, q, 1.0, a0)
            for i in range(len(Q)):
                for j in range(q): v = i * q + j; V[v] = tuple(Q[i] + (A(V[v]) - Q[i]) * ((1.10 if (j + i // 2) % 3 else .84) * r.uniform(.95, 1.05)))
            f = [i for i in range(len(F))]; p_ = carve((V, F), tone, m, 0, 0, .15)
            for i in f[:-2]:
                if (i % q + i // q // 2) % 3 == 0 or ((i % q) + 1 + i // q // 2) % 3 == 0: p_.C[i] = tuple(A(p_.C[i]) * .62)
        else: carve(limb(P, W, max(3, n - (gen - g) * 2), 1.0, r.random()), tone, m, 0, 0, .15)
        if g:
            for i in range(sides if g > 1 else 2):
                a = r.uniform(0, TAU); j = 1 + (i + 1) % k; q = v * .5 + A((math.cos(a) * spread, math.sin(a) * .7 * spread, .25 + r.random() * .45)); grow(P[j], q / np.linalg.norm(q), L * r.uniform(.52, .74), W[j] * r.uniform(.5, .66), g - 1)
    with Block() as b:
        grow((0, 0, -.3), (r.uniform(-.15, .15), 0, 1), h * .55, w, gen)
        for i in range(roots):
            a = TAU * i / roots + r.random() * .5; q = w / .34; carve(limb([(.06 * math.cos(a) * q, .06 * math.sin(a) * q, .75 * q), (.36 * math.cos(a) * q, .36 * math.sin(a) * q, .20 * q), (.95 * math.cos(a + .2) * q, .95 * math.sin(a + .2) * q, -.12)], [.17 * q, .13 * q, .02], 5), tone, m, 0, 0, .2)
    return b.ob


def ivy(P, n, cols, s=.07, spread=.12, out=(0, -1, 0), seed=0):
    """leaves along a line, lying on a surface that looks to `out`"""
    r = random.Random(seed); P = catmull(P, 8); o = A(out, float); o /= np.linalg.norm(o); a = np.cross(o, (0, 0, 1)); a = a / np.linalg.norm(a) if np.linalg.norm(a) > .1 else A((1., 0, 0)); u = np.cross(a, o)
    for i in range(n):
        p = P[r.randrange(len(P))] + a * r.gauss(0, spread) + u * r.gauss(0, spread) + o * r.uniform(.005, .05); q = r.uniform(0, TAU); z = s * r.uniform(.6, 1.25); e = a * math.cos(q) + u * math.sin(q); f = u * math.cos(q) - a * math.sin(q)
        V = [p - f * z, p + e * z * .62 + o * z * .1, p + f * z * 1.1, p - e * z * .62 + o * z * .1]; c = rgb(cols[r.randrange(len(cols))]); k = carve((V, [(0, 1, 2), (0, 2, 3)]), c, "leaf", 0, 0, 0); k.C[1] = tuple(A(c) * .72)


# ---------------------------------------------------------------- parts of houses, looking to -Y
def sign(text, size, x, y, z, col, e=.8, step=.80):
    """the letters of a sign, standing out from the board behind them"""
    k = len(K.ALL); w = size * step; L = len(text) * w; K.FLAT = True
    for i, ch in enumerate(text):
        o = K.letter(ch, size, .05, col); q = coords(o); carve((q, [tuple(p.vertices) for p in o.data.polygons]), col, f"glow:{e}", 0, 0, .25).at((x - L / 2 + (i + .5) * w, y, z)); bpy.data.objects.remove(o)
    del K.ALL[k:]


def window(x, z, w, hh, y, frame, lit="#ffc860", e=1.1, bars=(2, 2), sill=True, shutters=None, top=None, r=random, curtain="#e0924a"):
    """window with a frame, a sill, panes of uneven light, a curtain and shutters; (x, z) is its middle, y the wall"""
    a, b = w / 2, hh / 2
    for s in (-1, 1): bar((x + s * (a + .05), y - .05, z - b - .02), (x + s * (a + .05), y - .05, z + b + .02), .10, .12, frame, up=(0, -1, 0))
    bar((x - a - .13, y - .06, z + b + .06), (x + a + .13, y - .06, z + b + .06), .13, .15, top or frame, up=(0, -1, 0))
    if sill: bar((x - a - .15, y - .09, z - b - .06), (x + a + .15, y - .09, z - b - .06), .09, .22, top or frame, up=(0, -1, 0))
    if lit:
        c = A(rgb(lit)); glow(rect(x - a, x + a, z - b, z + b), .02, y, tuple(c * .92), e)
        for i in range(bars[0]):
            for j in range(bars[1]): q = r.uniform(.82, 1.12) * (1.06 - .16 * j / max(bars[1] - 1, 1)); glow(rect(x - a + w * i / bars[0] + .02, x - a + w * (i + 1) / bars[0] - .02, z - b + hh * j / bars[1] + .02, z - b + hh * (j + 1) / bars[1] - .02), .015, y - .012, tuple(np.clip(c * q, 0, 1)), e)
        if curtain:
            for s in (-1, 1): glow([(x + s * a, z + b), (x + s * a * .25, z + b), (x + s * a * .55, z + b * .25), (x + s * a * .82, z - b * .2), (x + s * a, z - b * .3)][::s], .012, y - .024, curtain, e * .7)
    else: board(rect(x - a, x + a, z - b, z + b), .02, "#4a3a6a", "wet", y, 0, 0, .4); board([(x - a, z - b * .2), (x + a * .3, z + b), (x + a * .8, z + b), (x - a, z - b * .8)], .012, "#6a5a90", "wet", y - .012, 0, 0, 0)
    for i in range(1, bars[0]): bar((x - a + w * i / bars[0], y - .035, z - b), (x - a + w * i / bars[0], y - .035, z + b), .035, .04, frame, up=(0, -1, 0), bev=.006, jit=.002)
    for j in range(1, bars[1]): bar((x - a, y - .035, z - b + hh * j / bars[1]), (x + a, y - .035, z - b + hh * j / bars[1]), .035, .04, frame, up=(0, -1, 0), bev=.006, jit=.002)
    if shutters:
        for s in (-1, 1):
            k = len(PILE); q = a * .92
            for i in range(3): bar((s * q * (i + .5) / 3, 0, -b), (s * q * (i + .5) / 3, 0, b), q / 3 - .012, .035, shutters, up=(0, -1, 0), bev=.008, grain=1)
            for t in (-.6, .6): bar((0, -.03, b * t), (s * q, -.03, b * t), .06, .03, shutters, up=(0, -1, 0), bev=.006)
            move(PILE[k:], rot=(0, 0, s * r.uniform(8, 20))); move(PILE[k:], (x + s * (a + .11), y - .09, z))


def railing(a, b, col, hh=.75, n=None, w=.05):
    """hand rail with turned balusters from a to b (feet)"""
    a, b = A(a, float), A(b, float); L = np.linalg.norm(b - a); n = n or max(2, int(L / .26)); u = A((0, 0, 1.0))
    bar(a + u * hh, b + u * hh, .10, .06, col, bev=.012); bar(a + u * .12, b + u * .12, .06, .05, col, bev=.008)
    for i in range(n): p = a + (b - a) * (i + .5) / n; turned([(w * .5, .12), (w * .75, hh * .35), (w * .42, hh * .55), (w * .6, hh * .8), (w * .45, hh)], 5, col, "wood", tuple(p), 0, grad=.2)


def barrel(col="#8a4a3a", hoop="#3a2a44", water=None):
    with Block() as b:
        n = 12; turned([(.27, 0), (.325, .24), (.34, .42), (.325, .60), (.27, .84)], n, lambda p, q: tuple(A(rgb(col)) * (1.12 if int(math.floor(math.atan2(p[1], p[0]) / TAU * n + 40)) % 2 else .86)), "wood", ang=20, bev=.010)
        for z, q in ((.10, .305), (.27, .338), (.57, .338), (.74, .305)): turned([(q, z - .03), (q + .012, z + .03)], n, hoop, "iron", bev=.005)
        turned([(.235, .82), (.235, .80 if water else .845)], n, water or col, "wet" if water else "wood", bev=0)
    return b.ob


def crate(col="#a8623e", s=.8):
    with Block() as b:
        h_ = s / 2
        for q in (-1, 1):
            for i in range(3):
                z = s * (i + .5) / 3; bar((-h_, q * (h_ - .03), z), (h_, q * (h_ - .03), z), s / 3 - .014, .05, col, up=(0, q, 0), grain=2, nails=(.06, .94)); bar((q * (h_ - .03), -h_ + .05, z), (q * (h_ - .03), h_ - .05, z), s / 3 - .014, .05, col, up=(q, 0, 0), grain=1)
            for q2 in (-1, 1): bar((q * (h_ - .05), q2 * (h_ + .01), 0), (q * (h_ - .05), q2 * (h_ + .01), s), .10, .05, col, up=(0, q2, 0), tone=.2)
        bar((-h_ + .1, -h_ - .01, .08), (h_ - .1, -h_ - .01, s - .08), .10, .04, col, up=(0, -1, 0), tone=.2)
        for i in range(4): bar((-h_, -h_ + s * (i + .5) / 4, s), (h_, -h_ + s * (i + .5) / 4, s), s / 4 - .012, .04, col, grain=2, nails=(.06, .94))
    return b.ob


def cartwheel(r=.62, n=10, col="#8a4a3a", col2="#a8623e", iron="#3a2a44"):
    """standing wheel in the xz plane, foot at the origin"""
    m = 20; R = lambda q, y: [(math.cos(TAU * i / m) * q, y, r + math.sin(TAU * i / m) * q) for i in range(m)]
    with Block() as b:
        carve(loft([R(r, -.045), R(r, .045), R(r * .86, .045), R(r * .86, -.045)], closed=True), col, "wood", .010, .6, .1, 30); carve(loft([R(r * 1.03, -.05), R(r * 1.03, .05), R(r * .99, .05), R(r * .99, -.05)], closed=True), iron, "iron", 0, 0, 0)
        for i in range(n): a = TAU * i / n; bar((.10 * math.cos(a), 0, r + .10 * math.sin(a)), (r * .88 * math.cos(a), 0, r + r * .88 * math.sin(a)), .055, .05, col2, up=(0, -1, 0), bev=.010, taper=.75)
        for q, y0, y1, c, m_ in ((.15, -.10, .10, col, "wood"), (.10, -.15, .15, iron, "iron")): carve(limb([(0, y0, r), (0, y1, r)], [q, q], 10, up=(0, 0, 1)), c, m_, .010, .6, 0)
    return b.ob


def steam(seed, c1, c2):
    """facetted cloud of steam or smoke: big heaps with smaller ones on them"""
    r = random.Random(seed); V, F = [], []; S = [(-.75, .0, .05, .44), (-.2, .05, .30, .62), (.45, -.05, .16, .55), (.98, .0, .02, .36)]
    for x, y, z, q in S[:3]: S.append((x + q * r.uniform(-.5, .6), y - q * .5, z + q * r.uniform(.35, .7), q * r.uniform(.40, .55)))
    for x, y, z, q in S:
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=q, matrix=Matrix.Translation((x, y, z)) @ Matrix.Rotation(r.uniform(0, 6), 4, "Y")); n = len(V)
        for v in bm.verts: o = Vector((x, y, z)); e = 1 + .16 * noise.noise((v.co - o) / q * 1.6 + o * 3); V.append(tuple(o + (v.co - o) * e * (1 if v.co.z > z - q * .3 else .92)))
        F += [tuple(n + v.index for v in f.verts) for f in bm.faces]; bm.free()
    with Block() as b: carve((V, F), lambda p, q: rgb(c1) if q[2] > .1 or q[0] < -.3 else rgb(c2), "matte", 0, 0, .45)
    return b.ob


def rope(pts, r, col, m="matte", step=.05, lay=.13):
    """twisted rope of carved.py as a piece"""
    n = len(K.ALL); K.FLAT = True; o = K.rope(pts, r, False, col, step, lay); p = carve((coords(o), [tuple(f.vertices) for f in o.data.polygons]), col, m, 0, 0, .12); del K.ALL[n:]; bpy.data.objects.remove(o); return p
