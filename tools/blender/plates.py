"""Post: atmospheric fog from depth, bloom, webp export.  python plates.py src dst world[,world]

Writes the picture and its depth map, and, for worlds with things in them (spots.py), a sheet
with a cutting of each thing: only the pixels that it changes, shadow and glow included. Where
they belong goes to src/scene/spots.js.

A landscape comes from a render that is 1.5 times as large: it is kept as the picture for big
screens (-hd), and the usual one is made from it, so that nothing changes when one takes over."""
import sys, json, math, os
import numpy as np
from PIL import Image, ImageFilter
src, dst, names = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
SPOTS = sys.argv[4] if len(sys.argv) > 4 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../src/scene/spots.js")
hexc = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])


def read(pre):
    im = np.asarray(Image.open(f"{pre}-raw.png").convert("RGB")).astype(np.float32) / 255
    a = np.asarray(Image.open(f"{pre}-depth.png")).astype(np.float32); a = a[..., 0] if a.ndim == 3 else a
    return im, a / (65535 if a.max() > 255 else 255) * 4            # colours, D / z


def finish(im, inv, info, big=1):
    fogc, start, k, mx = info["fog"]
    z = 11 / np.maximum(inv, 1e-3) + 6                           # distance behind the stage + 17
    f = np.minimum(mx, 1 - np.exp(-np.maximum(z - start, 0) * k))
    sky = np.clip((z - 85) / 21, 0, 1)                          # beyond ~80 units: sky, sun, moon, stars
    f = (f * (1 - sky) + info.get("skyfog", 0) * sky * np.linspace(0, 1, f.shape[0])[:, None] ** .6)[..., None]
    im = im * (1 - f) + hexc(fogc) * f
    lum = np.clip((im - .72) / .28, 0, 1) * im
    w = im.shape[1]
    B = sum(np.asarray(Image.fromarray((lum * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(w * s))).astype(np.float32) / 255 * g for s, g in ((.004, .30), (.014, .28), (.04, .22)))
    im = 1 - (1 - im) * (1 - np.clip(B, 0, 1))
    im = im + (im - .5) * .05
    q = Image.fromarray((np.clip(inv / 4, 0, 1) * 255).astype(np.uint8))
    q = q.resize((round(q.width / 4 / big), round(q.height / 4 / big)), Image.BOX)
    # Thin things (bulbs, chains, twigs) go along with what is behind them, else they would tear when the view moves.
    q = q.filter(ImageFilter.MinFilter(7)).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2.5))
    pic = Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8))
    return pic.filter(ImageFilter.UnsharpMask(1.1 * big, 45, 2)), q       # what the denoiser took away of the edges


def half(im, k):
    """a picture or a cutting at the usual size; the colour of clear pixels does not count"""
    im = Image.fromarray(im) if isinstance(im, np.ndarray) else im; size = round(im.width / k), round(im.height / k)
    if im.mode != "RGBA": return im.resize(size, Image.LANCZOS)
    c = np.asarray(im).astype(np.float32); a = c[..., 3] / 255; to = lambda x: np.asarray(Image.fromarray(x).resize(size, Image.BOX if im.width < 60 else Image.LANCZOS))
    m = np.clip(to(a), 0, 1); return np.clip(np.dstack([to(c[..., i] * a) / np.maximum(m, 1e-3) for i in range(3)] + [m * 255]) + .5, 0, 255).astype(np.uint8)


def cutting(a, b, box, k=1):
    """b where the thing changes a: from the clear differences on to all that hangs together with them. Another
    thing in the scene also changes the noise a little everywhere, and that is left out."""
    W, H = a.size; a, b = a.crop(box).convert("RGB"), b.crop(box).convert("RGB")
    far = lambda r: np.abs(np.asarray(a.filter(ImageFilter.GaussianBlur(r))).astype(int) - np.asarray(b.filter(ImageFilter.GaussianBlur(r)))).max(2)
    odd = lambda n: int(n * k / 2) * 2 + 1
    pic = lambda m: Image.fromarray((m * 255).astype(np.uint8)); grow = lambda m, n: np.asarray(pic(m).filter(ImageFilter.MaxFilter(n))) > 0
    d = far(2.5 * k); weak = (d > 5) | (far(.8 * k) > 16); m = np.asarray(pic(far(k) > 26).filter(ImageFilter.MinFilter(odd(5)))) > 0
    for _ in range(80): m = grow(m, odd(5)) & weak
    m = np.asarray(pic(grow(m, odd(5))).filter(ImageFilter.GaussianBlur(2.5 * k)))
    h, w = d.shape; y, x = np.mgrid[:h, :w]; r = np.full((h, w), 99.)     # the denoiser makes the last pixels of the box unlike a
    for q, inside in ((x, box[0] > 0), (w - 1 - x, box[2] < W), (y, box[1] > 0), (h - 1 - y, box[3] < H)):
        if inside: r = np.minimum(r, q)
    lost = int(((m > 128) & (r > 10 * k) & (r < 14 * k)).sum())
    return np.dstack([np.asarray(b), (m * np.clip(r / 10 / k - 1, 0, 1)).astype(np.uint8)]), lost


def piece(a, b, box):
    """the same for the depth map, which has hardly any noise"""
    a, b = a.crop(box), b.crop(box); m = Image.fromarray(((np.asarray(a) != np.asarray(b)) * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1))
    return np.dstack([np.asarray(b)] * 3 + [np.asarray(m)])


def sheet(cuts):
    """rows of cuttings, the tallest first, and the depth maps below them"""
    W = max(1024, max(c.shape[1] for c in cuts.values())); at = {}; x = y = row = 0; todo = sorted(cuts, key=lambda n: (n[1], -cuts[n].shape[0]))
    for n in todo:
        h, w = cuts[n].shape[:2]
        if x + w > W: x, y, row = 0, y + row, 0
        at[n] = (x, y); x += w; row = max(row, h)
    out = np.zeros((y + row, W, 4), np.uint8)
    for n, (x, y) in at.items(): h, w = cuts[n].shape[:2]; out[y:y + h, x:x + w] = cuts[n]
    return Image.fromarray(out, "RGBA"), at


table = json.loads(open(SPOTS).read().split("SPOTS = ")[1].rstrip().rstrip(";")) if os.path.exists(SPOTS) else {}


def save(im, path, most, steps=(92, 90, 88, 86, *range(84, 50, -3))):
    """84 as the others, better if that costs little, less if it is too big"""
    for q in steps:
        im.save(path, quality=q, method=6)
        if os.path.getsize(path) <= (most if q <= 84 else most * .8): break
    print(path, im.size, os.path.getsize(path), "quality", q, flush=True)


for n in names:
    info = json.load(open(f"{src}/{n}.json"))
    for v in "LP":
        if not os.path.exists(f"{src}/{n}-{v}-raw.png"): continue
        base = read(f"{src}/{n}-{v}"); k = 1.5 if base[1].shape[1] > 3000 else 1; b8, b4 = round(8 * k), round(4 * k)
        pic, dep = finish(*base, info, k); save(half(pic, k), f"{dst}/{n}-{v}.webp", 310000 if v == "L" else 225000, (84, 82, 80, 78, 76, 74)); dep.save(f"{dst}/{n}-{v}-depth.webp", quality=80)
        print(n, v, half(pic, k).size, dep.size, os.path.getsize(f"{dst}/{n}-{v}.webp"))
        if k > 1: save(pic, f"{dst}/{n}-{v}-hd.webp", 600000)
        cuts, large, places = {}, {}, {}
        for t, (x0, y0, x1, y1) in info.get("rects", {}).get(v, {}).items():
            one = read(f"{src}/{n}-{v}-{t}"); im, inv = base[0].copy(), base[1].copy(); s = np.s_[y0:y1, x0:x1]; im[s], inv[s] = one[0][s], one[1][s]
            im, inv = finish(im, inv, info, k)
            c, lost = cutting(pic, im, (x0, y0, x1, y1), k); q = piece(dep, inv, (x0 // b4, y0 // b4, x1 // b4, y1 // b4))
            my, mx = np.nonzero(c[..., 3] > 2); a, b = mx.min() // b8 * b8, my.min() // b8 * b8; e, f = -(-(mx.max() + 1) // b8) * b8, -(-(my.max() + 1) // b8) * b8        # no empty margin
            large[t] = c[b:f, a:e]; cuts[t, 0] = np.asarray(half(large[t], k)) if k > 1 else large[t]; cuts[t, 1] = q[b // b4:f // b4, a // b4:e // b4]; places[t] = [round(i / k) for i in (x0 + a, y0 + b, e - a, f - b)]
            print(n, v, t, places[t], f"(reaches the border: {lost})" if lost else "")
        if not cuts: continue
        im, at = sheet(cuts); im.save(f"{dst}/{n}-{v}-things.webp", quality=84, method=6)
        table.setdefault(n, {})[v] = {t: [*r, *at[t, 0], *at[t, 1]] for t, r in places.items()}
        print(n, v, im.size, os.path.getsize(f"{dst}/{n}-{v}-things.webp"))
        if k > 1:                                              # the same places times 1.5
            out = np.zeros((round(im.height * k), round(im.width * k), 4), np.uint8)
            for t, c in large.items(): x, y = (round(i * k) for i in at[t, 0]); out[y:y + c.shape[0], x:x + c.shape[1]] = c
            save(Image.fromarray(out, "RGBA"), f"{dst}/{n}-{v}-things-hd.webp", 200000)
if table:
    rows = ",\n".join(f'  "{n}": {{\n' + ",\n".join(f'    "{v}": {{\n' + ",\n".join(f'      "{t}": {json.dumps(r)}' for t, r in ts.items()) + "\n    }" for v, ts in vs.items()) + "\n  }" for n, vs in table.items())
    open(SPOTS, "w").write("// Written by tools/blender/plates.py: where the cutting of each thing belongs in the picture\n// (x, y, width, height), and where the cutting and its piece of the depth map are on the\n// sheet of the world. The far ones come first.\nexport const SPOTS = {\n" + rows + "\n};\n")
