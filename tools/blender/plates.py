"""Post: atmospheric fog from depth, bloom, webp export.  python plates.py src dst world[,world]

Writes the picture and its depth map, and, for worlds with things in them (spots.py), a sheet
with a cutting of each thing: only the pixels that it changes, shadow and glow included. Where
they belong goes to src/scene/spots.js.

python plates.py src dst world[,world] spots.js hd: the same picture and sheet at 1.5 times the size,
landscape, with the places and the sheet of the usual size times 1.5. It has no depth maps."""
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


def finish(im, inv, info):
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
    q = q.resize((q.width // 4, q.height // 4), Image.BOX).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2))
    return Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)), q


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


def save(im, path, most):
    """84 as the others, better if that costs little, less if it is too big"""
    for q in (92, 90, 88, 86, *range(84, 50, -3)):
        im.save(path, quality=q, method=6)
        if os.path.getsize(path) <= (most if q <= 84 else most * .8): break
    print(path, im.size, os.path.getsize(path), "quality", q, flush=True)


def big(n, k=1.5):
    info = json.load(open(f"{src}/{n}.json")); base = read(f"{src}/{n}-L"); pic, _ = finish(*base, info); H, W = base[1].shape
    save(pic, f"{dst}/{n}-L-hd.webp", 600000); spots = table.get(n, {}).get("L")
    if not spots: return
    w, h = Image.open(f"{dst}/{n}-L-things.webp").size; out = np.zeros((round(h * k), round(w * k), 4), np.uint8)
    for t, (x, y, w, h, u, v, *_) in {t: [int(q * k) for q in r] for t, r in spots.items()}.items():
        x0, y0, x1, y1 = info["rects"]["L"][t]; one = read(f"{src}/{n}-L-{t}"); im, inv = base[0].copy(), base[1].copy(); s = np.s_[y0:y1, x0:x1]; im[s], inv[s] = one[0][s], one[1][s]
        c, _ = cutting(pic, finish(im, inv, info)[0], (x0, y0, x1, y1), k); c = c[y - y0:y - y0 + h, x - x0:x - x0 + w].copy(); m = c[..., 3].astype(float); r = np.full((h, w), 9.); yy, xx = np.mgrid[:h, :w]
        soft = np.ones((h, w))
        for q, inside, side, ax in ((xx, x > 0, m[:, 0], 0), (w - 1 - xx, x + w < W, m[:, -1], 0), (yy, y > 0, m[0], 1), (h - 1 - yy, y + h < H, m[-1], 1)):
            if not inside: continue
            r = np.minimum(r, q)
            # where light or shadow goes on beyond the place it ends slowly, elsewhere the thing itself may be close to the edge
            far = np.convolve(np.pad((side > 8).astype(float), 30, "edge"), np.hanning(61) / 30, "valid"); f = np.clip(q / (4 + 36 * np.clip(far * 2, 0, 1)[(slice(None), None) if ax == 0 else (None, slice(None))]), 0, 1); soft *= f * f * (3 - 2 * f)
        print(n, t, "cut off at the edge of its place:", int(((m > 60) & (r == 0)).sum()), flush=True); c[..., 3] = m * soft; out[v:v + h, u:u + w] = c
    save(Image.fromarray(out, "RGBA"), f"{dst}/{n}-L-things-hd.webp", 200000)


if sys.argv[5:] == ["hd"]:
    for n in names: big(n)
    sys.exit()
for n in names:
    info = json.load(open(f"{src}/{n}.json"))
    for v in "LP":
        if not os.path.exists(f"{src}/{n}-{v}-raw.png"): continue
        base = read(f"{src}/{n}-{v}"); pic, dep = finish(*base, info)
        pic.save(f"{dst}/{n}-{v}.webp", quality=84, method=6); dep.save(f"{dst}/{n}-{v}-depth.webp", quality=80)
        cuts, places = {}, {}
        for t, (x0, y0, x1, y1) in info.get("rects", {}).get(v, {}).items():
            one = read(f"{src}/{n}-{v}-{t}"); im, inv = base[0].copy(), base[1].copy(); s = np.s_[y0:y1, x0:x1]; im[s], inv[s] = one[0][s], one[1][s]
            im, inv = finish(im, inv, info)
            c, lost = cutting(pic, im, (x0, y0, x1, y1)); q = piece(dep, inv, (x0 // 4, y0 // 4, x1 // 4, y1 // 4))
            my, mx = np.nonzero(c[..., 3] > 2); a, b = mx.min() // 8 * 8, my.min() // 8 * 8; e, f = -(-(mx.max() + 1) // 8) * 8, -(-(my.max() + 1) // 8) * 8        # no empty margin
            cuts[t, 0], cuts[t, 1] = c[b:f, a:e], q[b // 4:f // 4, a // 4:e // 4]; places[t] = [int(k) for k in (x0 + a, y0 + b, e - a, f - b)]
            print(n, v, t, places[t], f"(reaches the border: {lost})" if lost else "")
        if cuts:
            im, at = sheet(cuts); im.save(f"{dst}/{n}-{v}-things.webp", quality=84, method=6)
            table.setdefault(n, {})[v] = {t: [*r, *at[t, 0], *at[t, 1]] for t, r in places.items()}
            print(n, v, im.size, os.path.getsize(f"{dst}/{n}-{v}-things.webp"))
if table:
    rows = ",\n".join(f'  "{n}": {{\n' + ",\n".join(f'    "{v}": {{\n' + ",\n".join(f'      "{t}": {json.dumps(r)}' for t, r in ts.items()) + "\n    }" for v, ts in vs.items()) + "\n  }" for n, vs in table.items())
    open(SPOTS, "w").write("// Written by tools/blender/plates.py: where the cutting of each thing belongs in the picture\n// (x, y, width, height), and where the cutting and its piece of the depth map are on the\n// sheet of the world. The far ones come first.\nexport const SPOTS = {\n" + rows + "\n};\n")
