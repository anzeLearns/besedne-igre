"""Post: atmospheric fog from depth, bloom, webp export."""
import sys, json, math
import numpy as np
from PIL import Image, ImageFilter
src, dst, names = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
hexc = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
for n in names:
    info = json.load(open(f"{src}/{n}.json"))
    fogc, start, k, mx = info["fog"]
    for v in "LP":
        try:
            im = np.asarray(Image.open(f"{src}/{n}-{v}-raw.png").convert("RGB")).astype(np.float32) / 255
        except FileNotFoundError:
            continue
        d = Image.open(f"{src}/{n}-{v}-depth.png")
        a = np.asarray(d).astype(np.float32)
        a = a[..., 0] if a.ndim == 3 else a
        inv = a / (65535 if a.max() > 255 else 255) * 4            # D / z
        z = 17 / np.maximum(inv, 1e-3)
        f = np.minimum(mx, 1 - np.exp(-np.maximum(z - start, 0) * k))
        sky = np.clip((.20 - inv) / .04, 0, 1)                      # beyond ~100 units: sky, sun, moon, stars
        f = (f * (1 - sky) + info.get("skyfog", 0) * sky * np.linspace(0, 1, f.shape[0])[:, None] ** .6)[..., None]
        im = im * (1 - f) + hexc(fogc) * f
        I = Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8))
        lum = np.clip((im - .72) / .28, 0, 1) * im
        w = I.width
        B = sum(np.asarray(Image.fromarray((lum * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(w * s))).astype(np.float32) / 255 * g for s, g in ((.004, .30), (.014, .28), (.04, .22)))
        im = 1 - (1 - im) * (1 - np.clip(B, 0, 1))
        im = im + (im - .5) * .05
        Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).save(f"{dst}/{n}-{v}.webp", quality=84, method=6)
        q = Image.fromarray((np.clip(inv / 4, 0, 1) * 255).astype(np.uint8))
        q = q.resize((q.width // 4, q.height // 4), Image.BOX).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2))
        q.save(f"{dst}/{n}-{v}-depth.webp", quality=80)
        print(n, v)
