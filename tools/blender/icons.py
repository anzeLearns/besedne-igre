"""Category badges.  python icons.py out_dir   (the cowboy comes from tools/pictures.mjs)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import items as I
out = os.path.abspath(sys.argv[1])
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
