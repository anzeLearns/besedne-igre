"""The things that turn up in a world: where each one stands in the picture.

A thing is rendered into the finished scene, with the light, the shadows and
whatever is in front of it. plates.py then cuts out what it changes, and the
game lays the chosen cuttings on the picture. Nothing of it moves.

SPOTS[world][plate][thing] = (x, y, size, options)
  x     place on the stage plane, as in the picture (like X in worlds.py)
  y     distance behind the stage plane
  size  largest side on the stage plane; it is made bigger for its distance
options
  r     rotation after the display tilt of items.py is taken back, degrees
  on    height from which to look down for something to stand on (else the ground)
  h     stands at this height above the ground (an open crate, for example)
  z     hangs or flies: height of the lowest point on the stage plane
  sink  how much of it is stuck in the ground, share of its height
"""
import json, os
from lib import *
import items as I

D, CZ = 11.0, 2.1
TILT = dict(pizza=(0, 14, 0), cheese=(12, 0, 0), carrot=(0, 24, 0), donut=(58, 0, 0), melon=(0, -14, 0), umbrella=(18, 20, 0), bulb=(0, 12, 0), key=(0, 32, 0),
            book=(20, 0, 0), ball=(0, 0, 0), pencil=(0, 32, 0), cup=(18, 0, -20), pyramid=(14, 0, 18), eiffel=(0, 0, 25), torii=(0, 0, 18), windmill=(0, 0, 20), bigben=(0, 0, 28), maple=(0, 10, 16),
            chefhat=(10, -8, 0), hardhat=(14, 0, 28), firehat=(16, 0, 25), palette=(-10, 0, 10), camera=(8, 0, -22), castle=(12, 0, 0), dragon=(0, 0, 18), bridge=(14, 0, 24), tram=(8, 0, 28),
            pumpkin=(6, 0, 10), hourglass=(0, 14, 0), goblet=(10, 0, 10), snail=(0, 0, 35), fish=(0, 0, 22), bee=(0, 0, 28), ladybird=(0, 0, 25), skull=(0, 0, 14))
o_ = lambda **k: k

SPOTS = {
    "hrana": {
        "L": dict(apple=(1.18, 1.5, .62, o_()), burger=(1.99, 1.8, .74, o_(r=(0, 0, -15))), carrot=(1.62, 3.3, 1.0, o_(r=(4, 8, 0), sink=.36)), icecream=(2.30, 5.0, 1.0, o_(r=(0, -7, 10), sink=.28)),
                  cheese=(3.14, 4.6, .50, o_(r=(0, 0, -30))), pizza=(3.66, 2.6, .62, o_(r=(-24, 0, 8), sink=.06)), melon=(-2.92, 1.2, .80, o_(r=(-10, 0, 14))), donut=(2.62, 2.6, .48, o_(r=(62, 0, 0)))),
        "P": dict(apple=(1.15, 1.4, .52, o_()), burger=(1.93, 1.5, .68, o_(r=(0, 0, -15))), carrot=(1.52, 3.3, .90, o_(r=(4, 8, 0), sink=.36)), icecream=(2.08, 5.0, .92, o_(r=(0, -7, 10), sink=.28)),
                  cheese=(-1.72, 8.4, .58, o_(r=(0, 0, -30))), pizza=(2.42, 3.5, .62, o_(r=(-24, 0, 8), sink=.06)), melon=(-1.78, 1.0, .64, o_(r=(-10, 0, 14))), donut=(-1.98, 2.9, .52, o_(r=(62, 0, 0))))},
    "zival": {
        "L": dict(owl=(2.45, 5.62, .84, o_(on=4.6, r=(0, 0, 8))), bee=(1.25, 3.0, .56, o_(z=1.15, r=(0, 0, 30))), frog=(2.13, 2.62, .50, o_(on=.6, r=(0, 0, -20))), fish=(1.40, 3.0, .66, o_(z=.30, r=(0, -52, 14))),
                  snail=(-2.98, 1.55, .50, o_(on=3, r=(0, 0, 30))), bear=(-2.70, 1.1, .82, o_(r=(0, 0, 16))), ladybird=(2.86, 6.1, .34, o_(on=3, r=(0, -8, -30)))),
        "P": dict(owl=(2.30, 5.62, .76, o_(on=4.6, r=(0, 0, 8))), bee=(1.20, 3.0, .46, o_(z=1.25, r=(0, 0, 30))), frog=(2.13, 2.62, .44, o_(on=.6, r=(0, 0, -20))), fish=(1.38, 3.0, .56, o_(z=.30, r=(0, -52, 14))),
                  snail=(-2.35, 4.2, .42, o_(on=3, r=(0, 0, 30))), bear=(-1.74, 1.1, .72, o_(r=(0, 0, 16))), ladybird=(2.62, 6.1, .30, o_(on=3, r=(0, -8, -30))))},
    "predmet": {
        "L": dict(cup=(1.52, 1.4, .70, o_(r=(0, 0, -20))), book=(1.62, 10.8, .66, o_(on=4.5)), clock=(-2.80, 3.5, .60, o_(on=3, r=(0, 0, 8))), key=(2.12, 9.5, .50, o_(z=1.16)), bulb=(2.40, 9.0, .62, o_(z=2.75, r=(180, 0, 0), cord=5.6)),
                  ball=(2.66, 6.0, .50, o_()), pencil=(2.45, 1.6, .74, o_(r=(90, 0, 28))), umbrella=(3.05, 10.8, .80, o_(on=4.5, r=(38, 24, 0)))),
        "P": dict(cup=(1.85, 1.4, .56, o_(r=(0, 0, -20))), book=(1.52, 10.8, .60, o_(on=4.5)), clock=(-1.86, 2.4, .54, o_(r=(0, 0, 8))), key=(2.12, 9.5, .46, o_(z=1.18)), bulb=(2.20, 9.0, .58, o_(z=2.70, r=(180, 0, 0), cord=5.7)),
                  ball=(1.40, 5.4, .44, o_()), pencil=(1.10, 1.2, .56, o_(r=(90, 0, 28))), umbrella=(2.42, 10.8, .62, o_(on=4.5, r=(38, 24, 0))))},
    "drzava": {
        "L": dict(globe=(-2.98, 1.85, .62, o_(on=4)), eiffel=(1.30, 8.0, 1.0, o_(z=.92, isle=.40)), bigben=(2.14, 7.0, .95, o_(z=1.36, isle=.34, r=(0, 0, 20))), pyramid=(1.62, 12.0, .70, o_(z=2.34, isle=.38, r=(0, 0, 18))), torii=(4.55, 12.0, .62, o_(z=1.75, isle=.38, r=(0, 0, 16))),
                  windmill=(4.62, 9.0, .74, o_(z=2.92, isle=.34, r=(0, 0, 14))), maple=(1.55, 1.2, .62, o_(r=(-76, 0, 14))), balloon=(1.62, 9.5, 1.06, o_(z=3.06))),
        "P": dict(globe=(1.92, 1.5, .62, o_()), eiffel=(1.24, 8.0, .68, o_(z=.92, isle=.32)), bigben=(2.0, 7.0, .66, o_(z=1.42, isle=.28, r=(0, 0, 20))), pyramid=(1.45, 12.0, .56, o_(z=2.34, isle=.34, r=(0, 0, 18))), torii=(-1.88, 8.0, .56, o_(z=.95, isle=.34, r=(0, 0, 16))),
                  windmill=(-1.88, 7.0, .66, o_(z=2.18, isle=.30, r=(0, 0, 14))), maple=(1.25, 1.1, .54, o_(r=(-76, 0, 14))), balloon=(1.95, 9.5, .80, o_(z=2.86)))},
    "poklic": {
        "L": dict(chefhat=(1.32, 3.0, .60, o_(on=2)), camera=(2.02, 3.0, .60, o_(on=2, r=(0, 0, -14))), stetho=(1.68, 2.58, .52, o_(z=.42)), firehat=(1.28, 1.15, .60, o_(r=(0, 0, -14))), hammer=(2.20, 1.5, .62, o_(r=(-16, 0, 0))),
                  hardhat=(-3.08, 2.85, .66, o_(h=.72, r=(0, 0, 24))), palette=(-2.78, 1.75, .66, o_(r=(-14, 0, 6)))),
        "P": dict(chefhat=(1.30, 3.0, .56, o_(on=2)), camera=(1.95, 3.0, .54, o_(on=2, r=(0, 0, -14))), stetho=(1.64, 2.58, .48, o_(z=.42)), firehat=(1.20, 1.15, .54, o_(r=(0, 0, -14))), hammer=(2.06, 1.4, .56, o_(r=(-16, 0, 0))),
                  hardhat=(-1.86, 2.45, .56, o_(h=.54, r=(0, 0, 24))), palette=(-1.80, 1.5, .52, o_(r=(-14, 0, 6))))},
    "mesto": {
        "L": dict(tram=(1.62, 2.0, .98, o_(r=(0, 0, 24))), lamp=(2.28, 3.4, 1.35, o_()), dragon=(-2.55, 1.25, .72, o_(r=(0, 0, 14))), bridge=(1.66, 9.0, 1.0, o_(z=.72, r=(0, 0, 16))), castle=(1.95, 44, .85, o_(z=2.05))),
        "P": dict(tram=(1.62, 1.8, .84, o_(r=(0, 0, 24))), lamp=(2.10, 3.4, 1.25, o_()), dragon=(-1.80, 1.9, .74, o_(r=(0, 0, 14))), bridge=(1.55, 9.0, .85, o_(z=.72, r=(0, 0, 16))), castle=(1.95, 44, .75, o_(z=2.05)))},
    "izziv": {
        "L": dict(skull=(1.32, 1.5, .42, o_(r=(0, 0, 12))), pumpkin=(2.05, 1.4, .54, o_(r=(0, 0, -14))), candle=(1.22, 3.4, .50, o_(on=2)), goblet=(1.66, 3.3, .50, o_(on=2, r=(0, 0, 10))), hourglass=(2.08, 3.4, .56, o_(on=2, r=(0, 0, 14))), bat=(1.42, 12, .72, o_(z=2.92, r=(0, 12, 0)))),
        "P": dict(skull=(1.25, 1.4, .40, o_(r=(0, 0, 12))), pumpkin=(1.96, 1.3, .52, o_(r=(0, 0, -14))), candle=(1.22, 3.4, .48, o_(on=2)), goblet=(1.64, 3.3, .48, o_(on=2, r=(0, 0, 10))), hourglass=(2.04, 3.4, .54, o_(on=2, r=(0, 0, 14))), bat=(1.45, 12, .66, o_(z=2.85, r=(0, 12, 0))))},
}

# The platform of the gallows can stand anywhere in here (x0, x1, y0, y1), on any
# screen; what is nearer must end below `low` on the stage plane.
STAGE = {"L": (-2.45, 2.05, -5.0, .85, -.80), "P": (-1.62, 1.66, -3.95, .75, -.65)}


def placed():
    """what plates.py found: the place of every thing in the pictures and on the sheets"""
    return json.loads(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../src/scene/spots.js")).read().split("SPOTS = ")[1].rstrip().rstrip(";"))


def seen(ob):
    """corners of the box around an object: world and on the stage plane"""
    q = np.array([ob.matrix_world @ Vector(c) for c in ob.bound_box]); f = D / np.maximum(q[:, 1] + D, .5)
    return q.min(0), q.max(0), np.column_stack([q[:, 0] * f, CZ + (q[:, 2] - CZ) * f])


def sweep(v):
    """hide everything the platform would stand on or cut through, with its light"""
    x0, x1, y0, y1, low = STAGE[v]; gone = []; bpy.context.view_layer.update()
    for ob in bpy.context.scene.objects:
        if ob.type != "MESH" or ob.hide_render: continue
        a, b, s = seen(ob); d = b - a
        if max(d[0], d[1]) > 12 or b[2] < .03 or d.max() < .06 or a[2] > 2: continue
        inside = a[0] < x1 and b[0] > x0 and a[1] < y1 and b[1] > y0
        if inside and d.max() > 1.5:                       # a tree: only the foot of it counts
            q = coords(ob); q = np.c_[q, np.ones(len(q))] @ np.array(ob.matrix_world).T; q = q[q[:, 2] < .9]; inside = ((q[:, 0] > x0) & (q[:, 0] < x1) & (q[:, 1] > y0) & (q[:, 1] < y1)).any()
        before = b[1] <= y0 and s[:, 1].max() > low and s[:, 0].min() < x1 and s[:, 0].max() > x0
        if inside or before: gone.append(ob)
    for l in list(bpy.context.scene.objects):
        if l.type == "LIGHT" and l.data.type == "POINT" and any((Vector((l.location.x - o.location.x, l.location.y - o.location.y))).length < .9 and max(o.dimensions) > .25 for o in gone): gone.append(l)
    for o in gone: o.hide_render = True
    big = [o for o in gone if o.type == "MESH" and max(o.dimensions) > .45]; print("SWEPT", v, len(gone), "big:", *(f"{o.name}@{o.location.x:.1f},{o.location.y:.1f}" for o in big), flush=True)
    return gone


def under(x, y, top, ground):
    """height of whatever is below (x, y): the first thing from `top` down, or the ground"""
    dg = bpy.context.evaluated_depsgraph_get(); z = top; hit = 0.0
    for _ in range(60):
        ok, p, _n, _i, ob, _m = bpy.context.scene.ray_cast(dg, Vector((x, y, z)), Vector((0, 0, -1)))
        if not ok: break
        if not ground or max(ob.dimensions) > 12: return p.z
        z = p.z - .002
    return hit


def build(world, v):
    """all things of a plate, hidden; returns [(name, object, rectangle on the stage plane)], far ones first"""
    out = []
    for o in bpy.context.scene.objects: o.hide_viewport = o.hide_render
    bpy.context.view_layer.update()
    todo = []
    for name, (sx, y, size, k) in SPOTS[world][v].items():
        f = (y + D) / D; x = sx * f; up = lambda s: CZ + (s - CZ) * f
        base = up(k["z"]) if "z" in k else k["h"] if "h" in k else under(x, y, k.get("on", 9), "on" not in k)
        todo.append((name, x, y, size, k, f, base))
    for name, x, y, size, k, f, base in sorted(todo, key=lambda t: -t[2]):
        o = I.build(world, name)
        t = Euler([math.radians(a) for a in TILT.get(name, (0, 0, 0))]).to_matrix().inverted(); r = Euler([math.radians(a) for a in k.get("r", (0, 0, 0))]).to_matrix()
        o.data.transform((r @ t).to_4x4()); q = coords(o); d = q.max(0) - q.min(0); s = float(size * f / max(d[0], d[2]))
        place(o, (0, 0, 0), scale=s); q = coords(o); place(o, (0, 0, float(-q[:, 2].min() - k.get("sink", 0) * (q[:, 2].max() - q[:, 2].min()))))
        if "isle" in k:
            import worlds as W
            i = W.isle(int(x * 7) % 5); i.hide_render = False; place(i, (0, 0, 0), scale=k["isle"] * f); place(i, (0, 0, -.085 * k["isle"] * f)); o = join([o, i], name)
        if "cord" in k: h = float(coords(o)[:, 2].max()); o = join([o, tube([(0, 0, h - .02), (0, 0, (k["cord"] - k["z"]) * f)], .022, "#2b2a2e", seg=10, sub=1), lathe([(.16, h - .16), (.17, h - .02), (.05, h + .08), (0, h + .08)], "#2b2a2e", seg=30, sub=3, rough=.4)], name)
        place(o, (x, y, base)); o.data.update(); o.hide_render = True; bpy.context.view_layer.update()
        a, b, s = seen(o); w = s[:, 0].max() - s[:, 0].min(); h = s[:, 1].max() - s[:, 1].min(); w, h = min(w, 1.4), min(h, 1.4)
        r = [s[:, 0].min() - .12 - .35 * w, s[:, 0].max() + .12 + .55 * w, s[:, 1].min() - .30 - .12 * h, s[:, 1].max() + .12]
        if base < .4:                                       # its shadow on the ground
            for l in [l for l in bpy.context.scene.objects if l.type == "LIGHT" and l.data.type == "SUN"]:
                to = l.matrix_world.to_3x3() @ Vector((0, 0, -1)); g = [np.array(p) + np.array(to) * p[2] / -to.z for p in np.array(np.meshgrid(*zip(a, b))).T.reshape(-1, 3)]
                q = [(p[0] * D / max(p[1] + D, .5), CZ - CZ * D / max(p[1] + D, .5)) for p in g]; r = [min(r[0], min(p[0] for p in q) - .2), max(r[1], max(p[0] for p in q) + .25), min(r[2], min(p[1] for p in q) - .1), max(r[3], max(p[1] for p in q) + .1)]
        out.append((name, o, r))
        print("SPOT", v, name, f"base {base:.2f}", *(f"{t:.2f}" for t in (s[:, 0].min(), s[:, 0].max(), s[:, 1].min(), s[:, 1].max())), flush=True)
    return out
