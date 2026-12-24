"""Mesto: old lake town at dusk. A street of tall houses on both sides opens to the lake with the church island,
the castle on its rock, wooded hills and the snowy mountains in the last light.  Rendered by worlds.py as "mesto"."""
from town import *

WARM = ("#e8661a", "#ffb452"); DAY = ("#33467c", "#8f8fc4")
PETAL = ("#ff5a6e", "#ff93a8", "#ffd9d0")


def boat(k, L=3.4, canopy=("#d8503f", "#ffeed2")):
    """wooden boat with a striped roof, bow to +x"""
    m = 11; st = np.linspace(-1, 1, m); wid = lambda t: .56 * (1 - abs(t) ** 2.6 * .92); rise = lambda t: .30 * abs(t) ** 3
    for q, (a0, a1, z0, z1, c) in enumerate(((.55, .80, .0, .16, "#6b3524"), (.80, .94, .16, .32, "#7f4129"), (.94, 1.02, .32, .46, "#94502f"))):
        for s in (-1, 1):
            V = []
            for t in st: V += [(t * L / 2 * (1 + .03 * q), s * wid(t) * a0, z0 + rise(t)), (t * L / 2 * (1 + .03 * q), s * wid(t) * a1, z1 + rise(t))]
            F = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(m - 1)]; k.add(V, F if s < 0 else [f[::-1] for f in F], k.col(c), "wet"); k.tube([(t * L / 2 * (1 + .03 * q), s * wid(t) * (a1 + .02), z1 + rise(t)) for t in st], .022 if q < 2 else .04, "#c07a45" if q == 2 else "#5a2c20", 5, "wood")
    k.add([p for t in st for p in ((t * L / 2, -wid(t) * .8, .16 + rise(t)), (t * L / 2, wid(t) * .8, .16 + rise(t)))], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(m - 1)], lin("#54301f"), "wood")
    for x in (-.8, -.2, .4, 1.0): k.box((.16, .92, .05), (x, 0, .36), "#b07a48", mat="wood")
    w = 2.0
    for x in (-w / 2 + .06, w / 2 - .06):
        for y in (-.44, .44): k.beam((x, y, .3), (x, y, 1.18), .045, .045, "#ead9b8", bev=0)
    n = 10
    for i in range(n):
        x0, x1 = -w / 2 - .08 + (w + .16) * i / n, -w / 2 - .08 + (w + .16) * (i + 1) / n; V = [(x, .60 * math.sin(a), 1.12 + .26 * math.cos(a)) for a in np.linspace(-1.35, 1.35, 9) for x in (x0, x1)]; k.add(V, [(2 * q, 2 * q + 1, 2 * q + 3, 2 * q + 2) for q in range(8)], lin(canopy[i % 2]), "cloth")
        for s in (-1, 1): k.add([(x0, s * .586, 1.18), (x1, s * .586, 1.18), (x1, s * .60, 1.06), ((x0 + x1) / 2, s * .60, 1.02), (x0, s * .60, 1.06)], [(0, 1, 2, 4), (2, 3, 4, -1)], lin(canopy[i % 2]) * .9, "cloth")
    lantern(k, (L / 2 - .12, 0, .72), .62); k.beam((L / 2 - .12, 0, .4), (L / 2 - .12, 0, .74), .04, .04, "#5a2c20", bev=0)


def swan(k):
    k.lathe([(0, -.02), (.20, .0), (.24, .10), (.14, .20), (0, .22)], 10, col="#dcd6ee", mat="wall"); k.tube([(.18, 0, .10), (.30, 0, .24), (.24, 0, .42), (.34, 0, .52)], [.065, .045, .036, .045], "#e6e0f4", 7, "wall", sub=4); k.beam((.36, 0, .52), (.46, 0, .48), .035, .04, "#e08a3a", bev=0)
    for s in (-1, 1): k.sheet(lambda u, v: (-.34 + .5 * u, s * (.12 + .10 * math.sin(math.pi * u)), .06 + .20 * v * math.sin(math.pi * (.15 + .7 * u)) + .10 * (1 - u)), 5, 3, "#eee8f8")


def rails(k, x0, x1, y, gaps=()):
    """stone posts with an iron chain along the quay"""
    iron = "#2b2f48"; n = int(round((x1 - x0) / 1.55)); xs = np.linspace(x0, x1, n + 1)
    for i, x in enumerate(xs):
        k.lathe([(.17, 0), (.16, .10), (.115, .14), (.10, .56), (.145, .60), (.145, .68), (.05, .76)], 8, (x, y, 0), "#9c90b4", "stone"); k.lathe([(.06, .75), (.075, .82), (0, .90)], 8, (x, y, 0), "#ffcf6b", "gold")
        if i == n or any(a < (x + xs[i + 1]) / 2 < b for a, b in gaps): continue
        a, b = x + .1, xs[i + 1] - .1
        for z, sg in ((.60, .16), (.34, .10)):
            P = [(a + (b - a) * t, y, z - 4 * sg * t * (1 - t)) for t in np.linspace(0, 1, 17)]; k.tube(P, .015, iron, 4, "metal"); [k.box((.075, .045, .05), p, iron, rot=(45 * (q % 2), 0, 0), bev=0, mat="metal") for q, p in enumerate(P)]


def world():
    begin()
    heaven([(1.6, "#ffcf9a"), (2.6, "#ffa78a"), (3.3, "#e58a9c"), (4.0, "#9a6fb4"), (4.8, "#5a59a6"), (6.2, "#2b3c84"), (13, "#1a2a66")], .78, (-1.5, 2.6, "#ffd2a0", 1.3, .55), [(3.9, .8, "#ffb39a", "#a878b4", .50, .30, 3.0)])
    sun(3.6, 13, -62, "#ff9f7c", 3); area((-5, -15, 9), (1, 2, 1), 400, "#a3a4f4", 8); area((12, -12, 9), (6, 4, 2), 240, "#a99aff", 7)
    bl = make([(-26, -16, -1), (-5.5, -21, -1), (-5.5, -21, 10.5), (-26, -16, 10.5)], [(0, 1, 2, 3)], color="#332c55"); bl.visible_camera = False                      # the sun is down for the square, not for the heights
    # ------------------------------------------------ mountains, hills, far shore
    alps([(-44, 112, 17, 24), (-24, 118, 22, 24), (-8, 108, 17.5, 20), (8, 120, 21, 24), (22, 110, 25.5, 22), (38, 118, 22, 24), (52, 108, 27, 22), (70, 116, 24, 24), (88, 112, 28, 26), (106, 116, 22, 26)], -62, 122, 84, 122, -2, ("#7d6fa8", "#b395b8"), ("#fff0ea", "#c9b6de"), .46, ("#b490b8", .62, .55), 4, 420, 60)
    alps([(-34, 78, 9.5, 16), (-17, 82, 10.3, 9), (-3, 80, 7.6, 14), (10, 84, 8.6, 15), (24, 80, 10.4, 15), (38, 82, 12.5, 16), (54, 78, 13.5, 18), (72, 80, 12, 18)], -50, 90, 64, 84, -1.5, ("#4b4a86", "#6a629c"), None, .8, ("#8a78ae", .55, .7), 9, 300, 34, bite=.34)
    shore = lambda x, y: -.6 + 3.4 * float(smooth(46, 70, y)) * (1 + .45 * W._n(x, y, .06, 3)) + .8 * W._n(x, y, .16, 5) * float(smooth(47, 56, y)) + 2.6 * float(smooth(16, 40, x)) * float(smooth(46, 62, y))
    hills(shore, lambda c, n: mix(np.tile(lin("#2c4a5c"), (len(c), 1)), lin("#4a6a5e"), np.clip(n[:, 2] - .4 + .2 * np.sin(c[:, 0]), 0, 1)), -36, 72, 45, 72, 90, 22)
    FR = [part(fir, 4.6, 1.05, name="fir", seed=i, tiers=7 + i % 2) for i in range(4)]; FF = [part(fir, 4.6, 1.15, ("#1c3350", "#2f5566", "#567f80"), 5, 7, name="firf", seed=i) for i in range(3)]
    for _ in range(300):
        y = R.uniform(46.6, 68); x = R.uniform(-4.0, 8.8) * (y + D) / D; inst(R.choice(FF), (x, y, shore(x, y) - .1), R.uniform(0, 360), R.uniform(.34, .72) * (1.0 + (y - 46) * .008))
    # ------------------------------------------------ lake
    water(-70, 110, 5.6, 60, -.42, "#2c4c86", .06, .30, band=(9, 20, 47, "#e08ea0", .75))
    # church island
    IX, IY = 9.9, 27.0; k = Kit(5); k.M = Matrix.Translation((IX, IY, 0)) @ Matrix.Diagonal((1.25, 1.25, 1.2, 1)) @ Matrix.Translation((-IX, -IY, .06))
    rock(k, [(2.9, -.9), (2.75, -.3), (2.35, .35), (1.7, .95), (0.9, 1.15)], 30, (IX, IY, -.1), ("#5f5a78", "#a59bb2"), ("#2f6248", "#76a45a"), .13, 8, .85, .50)
    with k.at((IX - .15, IY - .4, .95), 20, 1.0):                                    # church: nave, tower with a green cap, porch
        cream = "#f6e6d2"; k.box((1.35, 2.4, 1.3), (.1, .5, .65), cream, bev=.03, grad=.3); k.prism([(-.675, 0), (.675, 0), (0, .85)], 2.38, (.1, .5, 1.3), cream); 
        with k.at((.1, .5, 0)): roof(k, 1.35, 2.4, .85, 1.3, "#a04a3c", ov=.10, eave=.14, rows=.22, tw=.2)
        k.box((.92, .92, 3.0), (-.35, -.95, 1.5), "#fff0dc", bev=.03, grad=.3); [k.box((1.04, 1.04, .10), (-.35, -.95, z), "#e2c9a8", bev=.02) for z in (2.05, 3.02)]
        k.lathe([(.72, 0), (.60, .16), (.56, .42), (.30, .80), (.17, 1.0), (.23, 1.14), (.15, 1.34), (0, 1.95)], 8, (-.35, -.95, 3.07), "#3f8a7c", "tile", a0=.5); k.tube([(-.35, -.95, 4.9), (-.35, -.95, 5.4)], .018, "#ffcf6b", 5, "gold"); k.box((.24, .03, .03), (-.35, -.95, 5.2), "#ffcf6b", mat="gold", bev=0)
        for rz, (x, y) in ((0, (-.35, -1.41)), (-90, (-.81, -.95)), (90, (.11, -.95))):
            with k.at((x, y, 0), rz): k.prism([(-.17, 0), (.17, 0), (.17, .38), (0, .56), (-.17, .38)], .04, (0, -.01, 2.32), "#5a3a34", "wood"); k.lathe([(.22, 0), (.22, .05)], 12, (0, .0, 1.62), "#fff2cf", "lit", rot=(90, 0, 0)); k.box((.03, .03, .16), (0, -.07, 1.68), "#33304a", bev=0); k.box((.11, .03, .03), (.05, -.07, 1.62), "#33304a", bev=0)
        with k.at((-.35, -1.42, 0)): k.prism([(-.22, 0), (.22, 0), (.22, .50), (0, .72), (-.22, .50)], .05, (0, 0, 0), "#6d4028", "wood")
        for s in (-1, 1):
            for y in (.0, .65, 1.3): k.prism([(-.11, 0), (.11, 0), (.11, .42), (0, .58), (-.11, .42)], .03, (.1 + s * .685, y, .42), "#ffc765", "lit", rot=(0, 0, 90))
    for i in range(17): k.box((1.2 - i * .012, .20, .09), (IX - 1.0 + i * .035, IY - 2.95 + i * .105, -.42 + i * .088), "#cfc2cf", bev=.015, mat="stone")   # the long stairs
    k.box((2.2, .7, .16), (IX - 1.0, IY - 3.2, -.46), "#b8abc0", bev=.03, mat="stone"); [lantern(k, (IX - 1.0 + s * .8, IY - 3.05, .35), .9) for s in (-1, 1)]; [k.beam((IX - 1.0 + s * .8, IY - 3.05, -.4), (IX - 1.0 + s * .8, IY - 3.05, .36), .05, .05, "#262a40", bev=0) for s in (-1, 1)]
    k.done("island"); light((IX - 1.0, IY - 3.6, .9), 150, "#ffb45c", .3); light((IX - .2, IY - 2.2, 2.6), 90, "#ffc27a", .3)
    OK = [part(oak, h, r, c, n, name="oak", seed=i, size=.17) for i, (h, r, c, n) in enumerate(((2.9, 1.15, ("#1c4748", "#33704c", "#74a352", "#c6cf72"), 1300), (2.4, 1.0, ("#1c4748", "#3d7a48", "#94ab4c", "#e0c768"), 1100), (3.3, 1.25, ("#17404a", "#2d6652", "#639a5a", "#b3c670"), 1500)))]
    for i in range(20):
        a = R.uniform(-.7, math.pi + .9); r_ = R.uniform(1.5, 2.45); x, y = math.cos(a) * r_, math.sin(a) * r_ * .85
        inst(R.choice(OK + FR[:2]), (IX + x * 1.25, IY + y * 1.25, .7 - (r_ - 1.5) * .55), a * 57, R.uniform(.62, .95))
    # castle rock
    CX, CY = 16.5, 37.5
    alps([(CX, CY, 14.5, 7.4), (CX - 4.2, CY + .6, 5.6, 4.6), (CX + 5.2, CY + .8, 7.4, 5.6), (CX + 11, CY + 2, 5.5, 6)], CX - 9, CX + 18, CY - 8, CY + 6, -1.0, ("#3d3a69", "#7f719f"), None, .8, ("#4d4a80", .45, .6), 3, 104, 56, 8, .80, 1.6, flat=(7.35, "#2c5a58", "#6f9a68"))
    ca = copy(item("castle")); ca.hide_render = False; bm = bmesh.new(); bm.from_mesh(ca.data); low = min(bm.verts, key=lambda v: v.co.z); go = {low}; todo = [low]           # the castle without its own piece of rock
    while todo:
        for e in todo.pop().link_edges:
            for v in e.verts:
                if v not in go: go.add(v); todo.append(v)
    bmesh.ops.delete(bm, geom=list(go), context="VERTS"); bm.to_mesh(ca.data); bm.free(); place(ca, rot=(-12, 0, 0)); place(ca, (0, 0, -float(coords(ca)[:, 2].min()))); place(ca, (CX - .1, CY - .5, 7.12), scale=5.8)
    light((CX - 2.6, CY - 4.4, 8.0), 420, "#ffb45c", .4); light((CX + 1.6, CY - 4.4, 7.6), 300, "#ffb45c", .4)
    for i in range(26): a = R.uniform(math.pi * .95, TAU * 1.03); q = R.uniform(.0, 1); inst(R.choice(FR), (CX + math.cos(a) * (5.4 - 1.6 * q), CY + math.sin(a) * (4.4 - 1.4 * q), -.4 + 3.0 * q), i * 50, R.uniform(.45, .75))
    # wooded slope behind the right houses, with roofs behind roofs
    slope = lambda x, y: -.8 + 7.0 * float(smooth(9, 34, x)) * float(smooth(6, 30, y)) + .3 * W._n(x, y, .2, 8)
    hills(slope, lambda c, n: mix(np.tile(lin("#25455a"), (len(c), 1)), lin("#4e7a5a"), np.clip(n[:, 2] - .35, 0, 1)), 9.5, 62, 9, 46, 60, 36)
    TW = [part(casa, 2.7, 2.8, f, w_, r_, front=fr, shut=sh, far=True, lit=.55, box=0, seed=i, warm=WARM, day=DAY, name="far house", dormer=1 if fr == "eave" else 0) for i, (f, w_, r_, fr, sh) in enumerate(((3, "#e8b48c", "#8f4238", "gable", "#3f6f78"), (2, "#b9a8d0", "#7d3a3c", "eave", "#5a4a7a"), (3, "#efd0a4", "#9a4a3a", "gable", "#7a4a5f"), (2, "#9cc0b8", "#83404a", "eave", "#8a4a3a")))]
    for i, (x, y, s) in enumerate(((13.4, 15.5, 1.0), (16.6, 13.0, 1.05), (20.0, 15.0, 1.1), (15.8, 19.5, 1.0), (19.6, 20.5, 1.05), (24.2, 19.0, 1.1), (21.6, 26, 1.1), (27.6, 25, 1.15), (33.4, 28, 1.2), (30.5, 33, 1.2), (39, 34, 1.3), (17.2, 26, 1.0), (25.0, 32.5, 1.1))): inst(TW[(i * 3 + i // 4) % 4], (x, y, slope(x, y) - .4), (-34, -12, -26, 8)[i % 4], s)
    for _ in range(46): x, y = R.uniform(13, 48), R.uniform(17, 44); (3.4 * (y + D) / D < x < 8.6 * (y + D) / D) and inst(R.choice(FR + OK), (x, y, slope(x, y) - .1), R.uniform(0, 360), R.uniform(.6, 1.0))
    # ------------------------------------------------ quay and square
    land = lambda x, y: (y < 5.55) | ((x < -3.0 + .03 * (y - 5)) & (y < 21)) | ((x > 8.6 + .02 * y) & (y < 14.5)); g0 = make([(-24, -14, -.02), (34, -14, -.02), (34, 5.5, -.02), (-24, 5.5, -.02)], [(0, 1, 2, 3)], color="#4b4574", rough=.8)
    make([(-24, 5.5, -.02), (-3.1, 5.5, -.02), (-2.8, 21, -.02), (-24, 21, -.02)], [(0, 1, 2, 3)], color="#4b4574", rough=.8); make([(8.9, 5.5, -.02), (34, 5.5, -.02), (34, 14.5, -.02), (9.0, 14.5, -.02)], [(0, 1, 2, 3)], color="#4b4574", rough=.8)
    k = Kit(11); band = lambda x, y: (np.abs(x + 2.55 - .0 * y) < .20) | (np.abs(x - 4.25) < .20)
    def worn(c, C): n = fbm(c, .5, 2, 4); return mix(C, lin("#9a90b8"), .35 * smooth(.05, .4, n))
    paving(k, lambda x, y: land(x, y) & ~band(x, y), -13, 21, -9, 21, ("#645c8c", "#776f9e", "#8d82aa", "#a797b2"), wear=worn, mat="wet", w=.36, d=.25)
    for x in (-2.55, 4.25):                                                          # two bands of long light stones lead to the water
        y = -9.0
        while y < 5.4: L = k.r.uniform(.55, .8); k.box((.36, L - .03, .06), (x, y + L / 2, -.028), "#b3a6c2", bev=.02, mat="wet", j=.08, grad=0); y += L
    for x in np.arange(-3.1, 8.6, .92): k.box((.89, .52, .30), (x + .46, 5.62, -.10), "#a99dbd", bev=.04, mat="stone", j=.08)
    for q in range(3):
        for x in np.arange(-3.4, 8.9, .8): k.box((.78, .3, .26), (x + .4 * (q % 2), 5.72, -.36 - q * .27), "#6e6690", bev=.03, mat="stone", j=.12)
    for s, x0, y1 in ((-1, -2.95, 21), (1, 8.75, 14.5)):
        for y in np.arange(5.8, y1, .92): xx = x0 + (.03 if s < 0 else .02) * (y - 7); k.box((.5, .89, .28), (xx, y, -.10), "#a99dbd", bev=.04, mat="stone", j=.08); [k.box((.3, .9, .26), (xx + s * .1, y + .4 * (q % 2), -.36 - q * .27), "#6e6690", bev=.03, mat="stone", j=.12) for q in range(3)]
    rails(k, -2.6, 8.4, 5.55, gaps=((1.8, 3.4),))
    for i in range(3): k.box((2.3, .34, .14), (2.7, 6.0 + i * .3, -.12 - i * .16), "#a99dbd", bev=.03, mat="stone")
    for x, y in ((7.6, 6.6), (4.2, 6.5), (-2.5, 9.2), (8.4, 12.0)):                       # striped mooring posts
        for q in range(7): k.lathe([(.075, 0), (.075, .30)], 8, (x, y, -.9 + q * .30), "#d9604c" if q % 2 else "#efdcc8", "wood")
        k.lathe([(.10, 0), (.0, .16)], 8, (x, y, 1.2), "#ffcf6b", "gold")
    k.done("quay")
    # ------------------------------------------------ the street: left, right
    H = ((-5.75, 1.15, 76, dict(w=3.1, floors=3, wall="#e9b27c", roof_="#96443a", shut="#2f6f74", base="shop", aw=("#c9504a", "#fff0da"), front="gable", quoins=True, bricks=1)),
         (-5.95, 4.35, 80, dict(w=2.9, floors=4, wall="#86b8b4", roof_="#7c3c44", shut="#d98a5a", base="arch", front="eave", dormer=1, hood=True, fh=1.42, bricks=1)),
         (-5.80, 7.45, 82, dict(w=2.9, floors=3, wall="#e39a86", roof_="#96443a", shut="#54639c", base="door", front="gable", timber="#5f3b3c", jet=.10)),
         (-5.60, 10.6, 80, dict(w=2.8, floors=3, wall="#d9c0e0", roof_="#803e40", shut="#3f7f78", base="shop", aw=("#3f7f8c", "#fff0da"), front="eave", dormer=1)),
         (-5.40, 13.8, 78, dict(w=2.9, floors=3, wall="#efcf98", roof_="#96443a", shut="#8a4a5f", base="door", front="gable")),
         (-5.20, 17.2, 74, dict(w=3.0, floors=2, wall="#a9c4c8", roof_="#7c3c44", shut="#b8604a", base="arch", front="gable")),
         (10.9, 1.2, -66, dict(w=3.4, floors=3, wall="#e6a183", roof_="#8a4038", shut="#3f7f78", base="shop", aw=("#3f7f8c", "#fff0da"), front="gable", timber="#5f3b3c", jet=.10)),
         (10.7, 4.9, -64, dict(w=3.1, floors=3, wall="#efcf98", roof_="#96443a", shut="#7a4a78", base="arch", front="eave", dormer=1, hood=True, bricks=1, balcony=1, n=3)),
         (10.6, 8.5, -62, dict(w=3.0, floors=4, wall="#b7a4d4", roof_="#7c3c44", shut="#2f6f74", base="door", front="gable", fh=1.38, quoins=True)),
         (11.6, 12.0, -58, dict(w=2.9, floors=3, wall="#eab088", roof_="#96443a", shut="#54639c", base="shop", aw=("#c9504a", "#fff0da"), front="eave", dormer=1)))
    for i, (x, y, rz, a) in enumerate(H):
        k = Kit(20 + i)
        with k.at((x, y, 0), rz): casa(k, seed=20 + i, warm=WARM, day=DAY, flowers=PETAL, lit=.66, box=.75, trim="#efdfd0", **a)
        k.done(f"house{i}")
    for x, y in ((-3.2, 1.4), (-3.2, 10.6), (8.2, 1.6), (9.4, 10.6)): light((x, y, 1.15), 26, "#ffab55", .25)
    # signs with pictures on iron arms
    k = Kit(50)
    for (x, y, rz, z), pic in (((-4.28, 2.6, 78, 2.75), "bun"), ((-4.42, 9.2, 80, 2.6), "boot"), ((9.15, 3.0, -66, 2.7), "fish"), ((9.35, 6.6, -64, 2.7), "bun")):
        with k.at((x, y, 0), rz):
            bracket(k, z, .85); k.prism([(.30 * math.cos(a), .30 * math.sin(a)) for a in np.arange(14) * TAU / 14], .05, (0, -.52, z - .42), "#33304f", "wood", rot=(0, 0, 90)); [k.beam((0, -.52 + s * .14, z), (0, -.52 + s * .14, z - .16), .014, .014, "#22233a", bev=0, out=(1, 0, 0)) for s in (-1, 1)]
            P = dict(bun=[(.19 * math.cos(a), .10 * math.sin(a) + .02) for a in np.arange(12) * TAU / 12], boot=[(-.10, .18), (.03, .18), (.04, -.02), (.18, -.08), (.18, -.16), (-.10, -.16)], fish=[(.20, .0), (.08, .09), (-.08, .05), (-.19, .10), (-.15, 0), (-.19, -.10), (-.08, -.02), (.08, -.09)])[pic]
            for s in (-1, 1): k.prism(P, .02, (s * .03, -.52, z - .42), "#ffcf7a", "gold", rot=(0, 0, 90))
    # climbing green, tubs, a bench, barrels, rowing things
    for x, y, h_ in ((-4.18, 3.0, 3.2), (9.05, 6.6, 3.6)): leaves(k, [((x + R.uniform(-.05, .05), y + R.uniform(-.28, .28), z), (.13, .30, .34)) for z in np.arange(.3, h_, .30)], 900, ("#1c4038", "#2f6a48", "#7aa552"), .11, core=.6)
    for x, y, s in ((-3.45, .5, 1.0), (-3.55, 5.9, 1.1), (4.5, 4.95, 1.0), (8.5, 5.0, 1.1), (8.0, .2, 1.2), (-3.35, 9.2, 1.0), (9.2, 13.6, 1.0)): tub(k, (x, y, 0), s, PETAL, ("#1c4a3c", "#38804a", "#93bf5c"), "#a3584a")
    bench(k, (8.0, 6.4, 0), -30, 1.05); barrel(k, (8.3, 3.7, 0), .95); barrel(k, (8.6, 4.4, 0), .85); crate_(k, (9.4, 9.6, 0), 14, .8); crate_(k, (-3.75, 7.4, 0), 80, .75); k.done("things")
    lp = item("lamp")
    for x, y, s, e in ((-3.3, 2.7, 2.8, 85), (5.75, 4.9, 2.7, 85), (6.9, 1.5, 2.9, 95), (-3.0, 11.8, 2.6, 60), (9.2, 13.2, 2.6, 60)): inst(lp, (x, y, 0), 0, s); light((x, y - .3, s * 1.0), e, "#ffb85f", .5)
    inst(item("dragon"), (7.3, 3.9, 0), -14, 2.2); light((6.9, 2.2, .5), 34, "#ffc98a", .2)
    k = Kit(60)
    for a, b, sg, n in (((-4.5, 6.0, 6.3), (9.7, 7.0, 5.9), .42, 30), ((5.75, 4.9, 3.45), (9.3, 3.6, 5.2), .3, 10), ((-4.3, 2.4, 4.7), (-3.3, 2.7, 3.7), .12, 4), ((-3.3, 2.7, 3.7), (-3.0, 11.8, 3.4), .4, 10)): garland(k, a, b, sg, n, "bulbs", ("#ffc46a", "#ffb85a", "#ff9f55"), 1.0)
    k.done("lamps", shadow=False)
    # boats, swans
    for x, y, r_, c in ((8.6, 9.0, 24, ("#d8503f", "#ffeed2")), (-1.6, 10.5, -14, ("#3f7f9c", "#ffeed2")), (8.0, 13.4, 10, ("#e0a24a", "#ffeed2")), (-3.0, 30, -8, ("#d8503f", "#ffeed2"))): inst(part(boat, canopy=c, name="boat"), (x, y, -.50), r_, 1.0)
    sw = part(swan, name="swan"); inst(sw, (5.2, 10.4, -.38), 150, 1.0); inst(sw, (6.3, 11.2, -.38), 170, .9)
    # leaves in front at the upper corners, out of the light
    k = Kit(70); dk = ("#0f2338", "#1c3f4c", "#3a6a58", "#7f9a62")
    k.tube([(-5.2, -1.6, 4.2), (-4.0, -1.3, 4.7), (-3.0, -1.2, 4.75), (-2.3, -1.1, 4.55)], [.12, .08, .05, .02], "#2a2438", 6, sub=4); leaves(k, [((-3.7, -1.2, 4.95), (.62, .4, .34)), ((-3.1, -1.1, 4.72), (.42, .3, .24)), ((-2.65, -1.1, 4.70), (.30, .24, .18)), ((-3.5, -1.0, 4.45), (.32, .26, .20)), ((-4.2, -1.2, 4.6), (.5, .4, .4))], 1500, dk, .13, core=.72, drop=.6)
    k.tube([(8.9, -.6, -.1), (8.75, -.6, 2.0), (8.6, -.6, 3.6), (8.9, -.6, 5.5)], [.26, .19, .16, .1], "#2f2740", 8, smooth=False, sub=3); k.tube([(8.6, -.6, 3.4), (7.9, -.7, 4.2), (7.1, -.8, 4.5), (6.4, -.8, 4.4)], [.10, .07, .045, .02], "#2f2740", 6, sub=4)
    leaves(k, [((8.3, -.6, 4.75), (.9, .5, .45)), ((7.5, -.7, 4.75), (.6, .4, .32)), ((6.9, -.8, 4.62), (.42, .3, .22)), ((6.45, -.8, 4.5), (.28, .22, .16)), ((7.9, -.7, 4.25), (.40, .3, .22))], 2200, dk, .14, core=.72, drop=.6); k.done("frame")
    # first stars and the moon
    k = Kit(80); q = A([(R.uniform(-4, 9.5) * 11.8, 119, Z(R.uniform(4.15, 5.7) if R.random() < .85 else R.uniform(3.9, 4.2), 119)) for _ in range(90)]); q = q[(q[:, 0] / 11.8 < -1.2) | (q[:, 0] / 11.8 > 1.6) | (q[:, 2] > Z(5.0, 119))]
    k.many([(0, 0, .5), (.12, 0, .12), (.5, 0, 0), (.12, 0, -.12), (0, 0, -.5), (-.12, 0, -.12), (-.5, 0, 0), (-.12, 0, .12)], [(0, 1, 7, -1), (1, 2, 3, -1), (3, 4, 5, -1), (5, 6, 7, -1), (1, 3, 5, 7)], A([np.eye(3) * R.choice((.22, .3, .3, .42)) for _ in q]), q, np.tile(lin("#fff2dc"), (len(q), 1)), "glow"); k.done("stars", shadow=False)
    k = Kit(81); mr = 2.7; k.prism([(mr * math.cos(t), mr * math.sin(t)) for t in np.linspace(-1.9, 1.9, 18)] + [(mr * (.42 * math.cos(t) - .47) + mr * .02, mr * .93 * math.sin(t)) for t in np.linspace(1.75, -1.75, 14)], .1, (X(2.62, 118), 118, Z(4.72, 118)), "#fff1d8", "moon", rot=(0, 28, 0)); k.done("moon", shadow=False)
    for m in bpy.data.materials:                                                     # the lamps glow in amber, not in white
        if m.name.startswith("m_r10_m0_e220"): m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .85
    return dict(fog=("#a583b8", 38, .0065, .34), ev=.30)
