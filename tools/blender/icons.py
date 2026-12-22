"""App icon artwork, splash hero and category badges.  python icons.py hangman.glb out_dir"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import items as I
glb, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
os.makedirs(out, exist_ok=True)


def shot(path, cam, look, fov, res):
    for o in [o for o in bpy.data.objects if o.type in ("LIGHT", "CAMERA")]:
        bpy.data.objects.remove(o)
    sc = bpy.context.scene
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    preview(path, cam=cam, look=look, fov=fov, res=res, samples=96, bg="#ffe9d0")


for cat, n in dict(hrana="burger", zival="frog", predmet="bulb", drzava="globe", poklic="hardhat", mesto="castle", izziv="skull").items():
    reset()
    o = I.build(cat, n)
    co = coords(o); c = (co.max(0) + co.min(0)) / 2; s = (co.max(0) - co.min(0))[[0, 2]].max()
    place(o, tuple(map(float, -c))); place(o, scale=float(1 / s))
    shot(f"{out}/cat-{cat}.png", (0, -6, .5), (0, 0, 0), 11.2, (256, 256))

reset()
bpy.ops.import_scene.gltf(filepath=glb)
hide = ("ko", "noose", "rope", "trap", "base", "tufts", "pole", "beam", "support")
for o in bpy.data.objects:
    if o.type != "MESH":
        continue
    o.hide_render = o.name.startswith(hide)
    for m in o.data.materials:                                    # importer names the colour layer differently
        for nd in m.node_tree.nodes:
            if nd.type == "VERTEX_COLOR":
                nd.layer_name = o.data.color_attributes[0].name
    if o.name.startswith("lid"):
        o.rotation_mode = "XYZ"; o.rotation_euler = (math.radians(-8), 0, 0)
    if o.name.startswith("brow"):
        o.location.z += .015
shot(f"{out}/head.png", (-1.1, -6.4, 1.75), (0, 0, 1.60), 15.0, (1024, 1024))
shot(f"{out}/full.png", (-1.3, -8, 1.9), (0, 0, 1.10), 18.5, (1100, 1300))
