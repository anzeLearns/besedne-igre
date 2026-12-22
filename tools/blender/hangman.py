"""Cowboy + gallows.  Every part of the drawing is its own node so the game can
animate it.  Run: python hangman.py out.glb [preview.png]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

out = os.path.abspath(sys.argv[1])
prev = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else None
FAST = "--fast" in sys.argv
reset()
random.seed(4)
np.random.seed(4)

SKIN, SKIN2, BLUSH = rgb("#f0b184"), rgb("#d98a5e"), rgb("#e2725a")
HAIR, HAIR2 = rgb("#4a2415"), rgb("#7a4022")
HAT, HAT2 = rgb("#7a4a28"), rgb("#54301a")
RED, RED2 = rgb("#d8342c"), rgb("#a81d20")
SHIRT, SHIRT2 = rgb("#3f8fb8"), rgb("#2c6d95")
VEST, VEST2 = rgb("#8a5630"), rgb("#5f371d")
JEAN, JEAN2 = rgb("#35507c"), rgb("#263a5e")
BOOT, BOOT2 = rgb("#6a351c"), rgb("#3c1d10")
GLOVE = rgb("#e0a95a")
GOLD = rgb("#f7bd3c")
CREAM = rgb("#f7ecd2")

parts = {}
HZ = 1.18   # neck joint height, feet at 0


def solid(c):
    return lambda co: np.tile(np.array(c, float), (len(co), 1))


# ------------------------------------------------------------------ head
def skin_col(co):
    c = np.tile(np.array(SKIN), (len(co), 1))
    x, y, z = co.T
    for s in (-1, 1):
        d = np.sqrt((x - s * .30) ** 2 + (z - (HZ + .29)) ** 2)
        c = mix(c, BLUSH, .55 * smooth(.17, .02, d) * (y < -.05))
    st = smooth(HZ + .27, HZ + .12, z + .05 * np.abs(x)) * (y < .25)       # stubble
    c = mix(c, rgb("#b98265"), .75 * st)
    return c


def head():
    H = HZ + .40
    skull = ell((.44, .40, .43), (0, 0, H), e1=.82, e2=.86, n=90)
    jaw = ell((.40, .37, .27), (0, -.02, HZ + .20), e1=.8, e2=.8, n=90)
    chin = ell((.17, .12, .11), (0, -.31, HZ + .06), n=40)
    neck = tube([(0, .02, HZ - .16), (0, .02, HZ + .1)], .17)
    face = remesh(join([skull, jaw, chin, neck]), .014, 14)
    paint(face, skin_col)
    ears = []
    for s in (-1, 1):
        e = ell((.075, .10, .125), (s * .455, .02, H - .05), SKIN, rot=(0, s * 14, 0), n=36)
        deform(e, lambda c, s=s: c - np.array([s * .05, 0, 0]) * (smooth(.09, .02, np.linalg.norm((c - (s * .50, -.02, H - .05)) * (0.6, 1, .8), axis=1)))[:, None])
        paint(e, lambda c, s=s: mix(solid(SKIN)(c), BLUSH, .5 * smooth(.10, .02, np.linalg.norm((c - (s * .5, -.03, H - .05)), axis=1))))
        ears.append(e)
    nose = join([ell((.115, .13, .10), (0, -.45, H - .115), n=48), ell((.06, .07, .055), (-.085, -.40, H - .145), n=30),
                 ell((.06, .07, .055), (.085, -.40, H - .145), n=30), ell((.06, .08, .12), (0, -.38, H - .03), n=30)])
    nose = remesh(nose, .009, 8)
    paint(nose, lambda c: mix(solid(SKIN)(c), BLUSH, .55 * smooth(-.38, -.56, c[:, 1])))
    # hair: back of the head and sideburns, combed strands
    hair = []
    for i in range(46):
        a = math.radians(-8 + 196 * i / 45)
        x, y = math.cos(a) * .43, math.sin(a) * .40
        ln = .40 + random.uniform(-.03, .03) if 0.2 < a < 2.95 else .33
        top = H + .12
        pts = [(x * .97, y * .97 - .0, top), (x * 1.07, y * 1.07, top - ln * .35), (x * 1.06, y * 1.06, top - ln * .7),
               (x * 1.10, y * 1.12, top - ln)]
        hair.append(tube(pts, [.05, .052, .042, .012], mix(HAIR, HAIR2, random.random() * .5), seg=10, sub=5))
    ob = join([face, *ears, nose, *hair], "head")
    ob.data.materials[0] = material(rough=.55, sss=0)
    return ob


parts["head"] = head()
parts["head"]["pivot"] = (0, 0, HZ)

EY = HZ + .43
eye_c = {}
for s, n in ((-1, "R"), (1, "L")):
    c = np.array((s * .152, -.318, EY))
    eye_c[n] = c
    ball = ell((.128, .118, .138), c, "#fbfaf4", n=56, rough=.18, coat=.6)
    parts["eye" + n] = ball
    parts["eye" + n]["pivot"] = tuple(c)
    # iris + pupil + glint sit on the ball surface
    iris = ell((.066, .030, .070), c + (0, -.100, 0), "#4a2a16", n=36, rough=.15, coat=.8)
    paint(iris, lambda q, c=c: mix(np.tile(rgb("#150a06"), (len(q), 1)), rgb("#7d4a22"),
                                   smooth(.031, .037, np.hypot(q[:, 0] - c[0], q[:, 2] - c[2]))))
    gl = ell((.017, .008, .019), c + (-.024, -.127, .028), "#ffffff", n=16, rough=.1, emit=.6)
    gl2 = ell((.008, .005, .009), c + (.022, -.127, -.026), "#ffffff", n=12, rough=.1, emit=.6)
    parts["pupil" + n] = join([iris, gl, gl2])
    parts["pupil" + n]["pivot"] = tuple(c)
    # eyelid: half dome, rotated about the eye centre to blink
    lid = grid(lambda u, v, c=c: (c[0] + .139 * math.cos(v * math.pi / 2) * math.cos(u * TAU),
                                  c[1] + .143 * math.cos(v * math.pi / 2) * math.sin(u * TAU),
                                  c[2] + .143 * math.sin(v * math.pi / 2)), 48, 16, color=SKIN2)
    modify(lid, "SOLIDIFY", thickness=.010, offset=1)
    paint(lid, mix(SKIN, SKIN2, .55))
    parts["lid" + n] = lid
    parts["lid" + n]["pivot"] = tuple(c)
    # knocked-out cross
    ko = join([tube([c + (-.070, -.108, -.072), c + (0, -.136, 0), c + (.070, -.108, .072)], .022, "#24120c", rough=.4),
               tube([c + (.070, -.108, -.072), c + (0, -.136, 0), c + (-.070, -.108, .072)], .022, "#24120c", rough=.4)])
    parts["ko" + n] = ko
    parts["ko" + n]["pivot"] = tuple(c)
    br = []
    for i in range(9):
        t = i / 8
        x = s * (.03 + .24 * t)
        z = EY + .185 + .055 * math.sin(t * 2.6)
        y = -.415 + .10 * t * t
        br.append(tube([(x, y, z - .015), (x + s * .035, y - .012, z + .02), (x + s * .085, y + .012, z + .025)],
                       [.030, .034, .008], mix(HAIR, HAIR2, .15 + .35 * random.random()), seg=10, sub=5))
    parts["brow" + n] = join(br)
    parts["brow" + n]["pivot"] = (s * .15, -.38, EY + .19)


def moustache():
    ob = []
    z0 = HZ + .195
    for s in (-1, 1):
        for i in range(15):
            t = i / 14 - .5
            th = t * 2.2
            sp = .050 * math.sin(th), .072 * math.cos(th) * (1 if t > 0 else 1)
            dy, dz = -.055 * math.cos(th), .075 * math.sin(th)
            j = random.uniform(-.008, .008)
            pts = [(s * .010, -.425 + dy * .35, z0 + .02 + dz * .35),
                   (s * .10, -.455 + dy, z0 + dz + .012),
                   (s * .22, -.420 + dy * .9, z0 - .040 + dz * .85),
                   (s * .335, -.350 + dy * .5, z0 - .020 + dz * .45 + j),
                   (s * .400, -.325 + dy * .25, z0 + .065 + dz * .2 + j),
                   (s * .375, -.335 + dy * .1, z0 + .125 + dz * .1 + j)]
            ob.append(tube(pts, [.030, .036, .034, .024, .015, .006], mix(HAIR, HAIR2, .1 + .6 * random.random()), seg=10, sub=7, rough=.45))
    return join(ob)


parts["moustache"] = moustache()
parts["moustache"]["pivot"] = (0, -.40, HZ + .20)

# mouth: open O with tongue and two teeth, hidden mostly under the moustache
mz = HZ + .108
mouth = ell((.092, .045, .062), (0, -.392, mz), "#4b0f12", n=32, rough=.5)
tongue = ell((.056, .022, .024), (0, -.424, mz - .022), "#e8606a", n=24, rough=.35)
tooth = box((.07, .02, .026), (0, -.424, mz + .034), "#fff8e8", bev=.008, rough=.25)
parts["mouth"] = join([mouth, tongue, tooth])
parts["mouth"]["pivot"] = (0, -.38, mz + .05)


# ------------------------------------------------------------------ hat
def hat():
    bz = HZ + .665
    # crown with a front pinch
    prof = [(.415, 0), (.42, .06), (.40, .20), (.375, .33), (.335, .42), (.23, .455), (.10, .425), (0, .41)]
    crown = lathe(prof, HAT, seg=120, sub=9, rough=.85)

    def cr(c):
        x, y, z = c.T
        h = smooth(.10, .45, z)
        c[:, 1] = y * 1.06 + .0
        c[:, 0] = x * (1 - .22 * h * smooth(.15, -.40, y))          # pinch
        c[:, 2] = z - .085 * smooth(.16, 0, np.abs(x)) * smooth(.25, .45, z)   # centre crease
        return c
    deform(crown, cr)
    n = 128

    def brim_f(u, v):
        a, r = u * TAU, .36 + .46 * v
        x, y = math.cos(a) * r * 1.03, math.sin(a) * r * .98
        side = abs(math.cos(a)) ** 1.6
        lift = (v ** 1.9) * (.30 * side - .075 * (1 - side)) + .012 * math.sin(a * 5) * v
        return (x * (1 - .10 * side * v * v), y, lift)
    brim = grid(brim_f, n, 26, color=HAT, rough=.85)
    modify(brim, "SOLIDIFY", thickness=.034, offset=0)
    modify(brim, "BEVEL", width=.013, segments=3, limit_method="ANGLE")
    # stitched edge
    st = []
    for i in range(64):
        a0, a1 = i / 64, (i + .55) / 64
        p = [np.array(brim_f(a, .93)) + (0, 0, .020) for a in (a0, (a0 + a1) / 2, a1)]
        st.append(tube(p, .0065, "#e8c48a", seg=6, sub=2))
    band = lathe([(.424, .015), (.436, .02), (.438, .06), (.432, .105), (.418, .11)], RED2, seg=120, sub=4, rough=.6)
    deform(band, lambda c: c * (1, 1.06, 1))
    paint(band, lambda c: mix(solid(RED2)(c), RED, .5 + .5 * np.sin(c[:, 2] * 120)))
    star = prism(star_pts(5, .088, .042), .034, GOLD, bev=.010, loc=(0, -.475, .075), rot=(-6, 0, 0), rough=.22, metal=.9)
    studs = [ell(.013, (math.cos(a) * .441, math.sin(a) * .465, .062), GOLD, n=12, rough=.25, metal=.9)
             for a in np.linspace(0, TAU, 25)[:-1] if abs(a - 1.5 * math.pi) > .3]
    feather = join([tube([(.40, .06, .05), (.50, .10, .28), (.47, .20, .52)], [.012, .010, .004], "#f7ecd2", seg=8)] +
                   [tube([(.40 + .10 * math.sin(t * 1.9), .06 + .14 * t * t, .10 + .42 * t),
                          (.40 + .10 * math.sin(t * 1.9) + sd * .055 * math.sin(.35 + t * 2.6), .06 + .14 * t * t + .008, .16 + .42 * t)],
                         [.016, .004], mix(rgb("#ffffff"), rgb("#e8443a"), smooth(.5, .8, t)), seg=6, sub=3)
                    for t in np.linspace(.08, .97, 26) for sd in (-1, 1)])

    def fel(c):
        n = fbm(c, 9, 3)
        base = mix(solid(HAT)(c), HAT2, np.clip(.25 + .9 * n, 0, 1) * .55)
        return mix(base, rgb("#a87445"), .5 * smooth(.25, .5, c[:, 2]) * (.6 + n))
    paint(crown, fel)
    paint(brim, fel)
    ob = join([crown, brim, *st, band, star, *studs, feather])
    place(ob, rot=(-7, 0, 0))
    place(ob, loc=(0, .015, bz))
    return ob


def star_pts(n, R, r, rot=0.0):
    return [((R if i % 2 == 0 else r) * math.sin(TAU * i / (2 * n) + rot), (R if i % 2 == 0 else r) * math.cos(TAU * i / (2 * n) + rot))
            for i in range(2 * n)]


parts["hat"] = hat()
parts["hat"]["pivot"] = (0, 0, HZ + .67)


# ------------------------------------------------------------------ torso
def plaid(co):
    x, y, z = co.T
    a = np.arctan2(y, x) * .36
    c = solid(SHIRT)(co)
    sx = smooth(.35, .75, np.abs(np.sin(a * 24)))
    sz = smooth(.35, .75, np.abs(np.sin(z * 24)))
    c = mix(c, SHIRT2, .75 * sx)
    c = mix(c, SHIRT2, .75 * sz)
    line = np.maximum(smooth(.10, .04, np.abs(np.sin(a * 24))), smooth(.10, .04, np.abs(np.sin(z * 24))))
    return mix(c, CREAM, .55 * line)


def leather(a, b, sc=7):
    def f(co):
        n = fbm(co, sc, 4)
        return mix(solid(a)(co), b, np.clip(.35 + 1.1 * n, 0, 1))
    return f


def denim(co):
    n = fbm(co * (1, 1, .35), 22, 2)
    c = mix(solid(JEAN)(co), JEAN2, np.clip(.4 + n, 0, 1))
    return mix(c, rgb("#7d9cc9"), .38 * smooth(.05, -.16, co[:, 1]) * smooth(.15, .35, co[:, 2]) * smooth(.62, .4, co[:, 2]))


BR = [(0, .47), (.22, .48), (.30, .56), (.335, .70), (.32, .86), (.275, 1.00), (.18, 1.10), (.10, 1.13), (0, 1.13)]


def belly(c):
    c[:, 1] = c[:, 1] * .84 - .05 * np.exp(-((c[:, 2] - .70) / .16) ** 2) * (c[:, 1] < 0)
    return c


def torso():
    body = deform(lathe(BR, seg=180, sub=16, rough=.8), belly)
    displace(body, .012, 6, 2)
    paint(body, plaid)
    # open vest: shell over the torso with a gap at the front
    vp = catmull([(.325, .50), (.345, .57), (.375, .70), (.360, .86), (.315, 1.00), (.225, 1.095)], 9)

    def vf(u, v):
        gap = .62 - .30 * v + .20 * (1 - v) ** 6
        a = -math.pi / 2 + gap + u * (TAU - 2 * gap)
        i = v * (len(vp) - 1)
        k = min(int(i), len(vp) - 2)
        r, z = vp[k] * (1 - (i - k)) + vp[k + 1] * (i - k)
        return (r * math.cos(a), r * math.sin(a), z)
    vest = deform(grid(vf, 110, 44, rough=.7), belly)
    modify(vest, "SOLIDIFY", thickness=.032, offset=1)
    modify(vest, "BEVEL", width=.010, segments=2, limit_method="ANGLE")
    displace(vest, .008, 9, 3)
    paint(vest, leather(VEST, VEST2))
    extra = []
    # vest edge stitching
    for u in (.018, .982):
        for i in range(17):
            v0 = .05 + .9 * i / 17
            p = np.array([np.array(vf(u, v0 + d)) * (1.095, 1.095, 1) for d in (0, .016, .032)])
            extra.append(tube(belly(p), .0055, "#e9c388", seg=6, sub=2))
    for z in (.62, .72, .82, .92):                                      # shirt buttons
        r = np.interp(z, [b[1] for b in BR[1:-1]], [b[0] for b in BR[1:-1]])
        y = belly(np.array([[0, -r, z]]))[0, 1]
        extra.append(ell((.021, .010, .021), (0, y - .012, z), CREAM, n=16, rough=.3))
    sb = prism(star_pts(6, .070, .038), .026, GOLD, bev=.008, rough=.2, metal=.95)   # deputy star
    tips = [ell(.013, (.070 * math.sin(TAU * i / 6), 0, .070 * math.cos(TAU * i / 6)), GOLD, n=12, rough=.2, metal=.95) for i in range(6)]
    dot = ell((.024, .018, .024), (0, -.010, 0), "#ffdf80", n=20, rough=.2, metal=.95)
    extra.append(place(join([sb, *tips, dot]), (.205, -.300, .895), (-14, 0, 34)))
    # belt, buckle
    belt = deform(lathe([(.318, .515), (.334, .52), (.336, .56), (.334, .60), (.318, .605)], BOOT2, seg=120, sub=4, rough=.5), belly)
    paint(belt, leather(BOOT, BOOT2, 12))
    fy = belly(np.array([[0, -.336, .56]]))[0, 1]
    bk = ell((.095, .026, .068), (0, fy - .016, .56), GOLD, e2=1, e1=.6, n=40, rough=.2, metal=.95)
    bk2 = tube([(.082 * math.cos(a), fy - .032, .56 + .056 * math.sin(a)) for a in np.linspace(0, TAU, 17)[:-1]], .010, "#ffe08a", closed=True, rough=.2, metal=.95)
    bk3 = prism(star_pts(5, .042, .019), .016, "#fff0b8", bev=.004, loc=(0, fy - .044, .56), rough=.2, metal=.9)
    # hips
    hips = deform(lathe([(0, .36), (.16, .37), (.27, .43), (.312, .52), (.30, .56), (0, .56)], seg=96, sub=8, rough=.85), lambda c: c * (1, .84, 1))
    paint(hips, denim)
    # bandana: collar ring, front triangle, knot at the side
    ring = tube([(.205 * math.cos(a), .185 * math.sin(a) - .005, 1.12 + .018 * math.sin(3 * a)) for a in np.linspace(0, TAU, 15)[:-1]],
                .066, RED, closed=True, seg=22, sub=10, rough=.75, twist=lambda t, a: 1 + .13 * math.sin(a * 4 + t * 34))

    def tri(u, v):
        w = .235 * (1 - v ** 1.15)
        x = (u - .5) * 2 * w
        y = -.250 - .085 * math.sin(min(1, v * 1.3) * math.pi / 2) + .30 * x * x * 4 * (1 - .4 * v) - .012 * math.sin(u * 14 + 1) * (1 - v)
        return (x, y, 1.13 - .27 * v)
    kerch = grid(tri, 170, 110, rough=.75)
    modify(kerch, "SOLIDIFY", thickness=.022, offset=0)

    def dots(co):
        c = mix(solid(RED)(co), RED2, np.clip(fbm(co, 6, 2) + .2, 0, 1))
        gx, gz = co[:, 0] * 15 + 50, co[:, 2] * 15 + 50
        gx = gx + .5 * (np.floor(gz) % 2)
        d = np.hypot(gx % 1 - .5, gz % 1 - .5)
        return mix(c, CREAM, smooth(.26, .20, d) * (co[:, 1] < -.2))
    paint(kerch, dots)
    paint(ring, lambda co: mix(solid(RED)(co), RED2, np.clip(fbm(co, 7, 2) + .25, 0, 1)))
    knot = [ell((.052, .05, .05), (-.03, .235, 1.11), RED, n=30, rough=.75),
            tube([(-.03, .25, 1.11), (-.12, .33, 1.02), (-.15, .31, .90)], [.03, .055, .02], RED, flat=.35, rough=.75),
            tube([(-.03, .25, 1.11), (.06, .33, 1.00), (.10, .31, .92)], [.03, .055, .02], RED2, flat=.35, rough=.75)]
    return join([body, vest, *extra, belt, bk, bk2, bk3, hips, ring, kerch, *knot])


parts["torso"] = torso()
parts["torso"]["pivot"] = (0, 0, HZ)

# ------------------------------------------------------------------ arms (upper + fore with elbow)
SH = np.array((.315, .0, .985))
EL = np.array((.545, .02, .775))
WR = np.array((.735, -.05, .575))


def arm(s):
    # rolled sleeve
    up = tube([SH - (.05, 0, -.03), SH + (EL - SH) * .35, SH + (EL - SH) * .75, EL], [.125, .118, .102, .092], seg=84, sub=26, rough=.8)
    displace(up, .014, 9, 2)
    paint(up, lambda c: plaid((c - SH) * (1, 1, 1) + (0.2, .3, .02)))
    d = (EL - SH) / np.linalg.norm(EL - SH)
    fo_d = (WR - EL) / np.linalg.norm(WR - EL)
    fore = tube([EL - fo_d * .02, EL + (WR - EL) * .4, EL + (WR - EL) * .75, WR], [.090, .096, .080, .072], seg=72, sub=22, rough=.8)
    displace(fore, .010, 9, 2)
    paint(fore, lambda c: plaid((c - EL) + (0.2, .3, .02)))
    # leather cuff of the glove, flared
    cuff = tube([WR - fo_d * .10, WR - fo_d * .03, WR + fo_d * .05], [.128, .102, .078], seg=40, sub=8, caps=False, rough=.6)
    modify(cuff, "SOLIDIFY", thickness=.020, offset=0)
    paint(cuff, leather(GLOVE, mix(GLOVE, BOOT, .5), 9))
    fr = [tube([WR - fo_d * .10 + off, WR - fo_d * .125 + off * 1.35], [.013, .006], GLOVE, seg=6, sub=3, rough=.7)
          for a in np.linspace(0, TAU, 15)[:-1]
          for off in [(np.cross(fo_d, (0, 1, 0)) * math.cos(a) + np.array((0, 1, 0)) * math.sin(a)) * .128]]
    st = prism(star_pts(5, .036, .016), .012, GOLD, bev=.004, loc=WR - fo_d * .03 + (0.02, -.105, .012), rot=(0, 0, 10), rough=.25, metal=.9)
    # hand: palm, 4 fingers, thumb -> voxel union
    side = np.array((fo_d[2], 0, -fo_d[0]))          # in-plane perpendicular
    P = WR + fo_d * .115
    h = [ell((.088, .062, .082), P, n=36), tube([WR + fo_d * .02, P], .062)]
    for i, (o, ln, sp) in enumerate(((-.056, .115, -.50), (-.019, .140, -.15), (.020, .135, .18), (.054, .110, .52))):
        b = P + side * o + fo_d * .045
        dr = fo_d * math.cos(sp) + side * math.sin(sp)
        h.append(tube([b, b + dr * ln * .55 + (0, -.010, 0), b + dr * ln + (0, -.035, 0)], [.031, .031, .026], seg=16))
    b = P - side * .055 + (0, -.02, 0)
    h.append(tube([b - fo_d * .03, b - side * .055 + (0, -.03, 0) + fo_d * .015, b - side * .085 + (0, -.05, 0) + fo_d * .055], [.034, .033, .027], seg=16))
    hand = remesh(join(h), .0075, 10)
    hand.data.materials[0] = material(rough=.6)
    paint(hand, leather(GLOVE, mix(GLOVE, BOOT, .35), 11))
    U, F = up, join([fore, cuff, *fr, st, hand])
    if s < 0:
        for o in (U, F):
            place(o, scale=(-1, 1, 1))
    k = np.array((s, 1, 1))
    return U, F, tuple(SH * k), tuple(EL * k)


for s, n in ((-1, "R"), (1, "L")):
    U, F, a, b = arm(s)
    parts["armUp" + n], parts["armLo" + n] = U, F
    U["pivot"], F["pivot"] = a, b

# ------------------------------------------------------------------ legs
HP = np.array((.150, 0, .455))
KN = np.array((.165, -.005, .265))


def leg(s):
    up = tube([HP + (-.01, 0, .05), HP + (.006, -.01, -.08), KN], [.155, .142, .112], seg=40, sub=16, rough=.85)
    displace(up, .012, 10, 2)
    paint(up, denim)
    # boot: shaft + foot, voxel union
    shaft = tube([(.165, .01, .235), (.166, .012, .16), (.167, .015, .085)], [.128, .112, .100], seg=40, sub=10)
    foot = ell((.098, .175, .078), (.172, -.085, .068), e1=.85, e2=.9, n=60)
    toe = ell((.078, .105, .052), (.175, -.205, .058), n=40)
    b = remesh(join([shaft, foot, toe]), .0095, 12)
    deform(b, lambda c: np.column_stack([c[:, 0], c[:, 1], np.maximum(c[:, 2], .022) + .045 * smooth(-.18, -.32, c[:, 1])]))
    b.data.materials[0] = material(rough=.42, coat=.25)

    def bc(c):
        base = leather(BOOT, BOOT2, 9)(c)
        ang = np.arctan2(c[:, 1] - .01, c[:, 0] - .166)
        zig = .165 + .022 * np.abs(((ang * 7 / math.pi) % 1) * 2 - 1)
        return mix(base, GOLD, .75 * smooth(.0065, .003, np.abs(c[:, 2] - zig)))
    paint(b, bc)
    rim = tube([(.165 + .130 * math.cos(a), .01 + .130 * math.sin(a), .245 + .022 * abs(math.cos(a)) ** 2 * 1) for a in np.linspace(0, TAU, 21)[:-1]],
               .014, "#c98a4a", closed=True, seg=12, rough=.5)
    sole = prism([(.172 + x, -(-.085 + y)) for x, y in [(.085, .16), (.10, .02), (.105, -.10), (.075, -.215), (.0, -.262), (-.07, -.215), (-.095, -.10), (-.088, .02), (-.08, .16), (0, .19)]],
                 .034, BOOT2, bev=.008, spline=True, rough=.7)
    place(sole, rot=(-90, 0, 0))
    deform(sole, lambda c: np.column_stack([c[:, 0], c[:, 1], c[:, 2] + .022 + .045 * smooth(-.18, -.32, c[:, 1])]))
    heel = box((.135, .10, .055), (.170, .055, -.010), BOOT2, bev=.014, rough=.7)
    # spur
    band = tube([(.075, -.02, .085), (.09, .09, .080), (.170, .135, .078), (.25, .09, .080), (.268, -.02, .085)], .011, "#d9dde3", seg=8, rough=.2, metal=1)
    arm_ = tube([(.170, .13, .078), (.170, .185, .088)], .010, "#d9dde3", seg=8, rough=.2, metal=1)
    wheel = prism(star_pts(8, .046, .024), .012, GOLD, bev=.003, loc=(0, 0, 0), rot=(0, 0, 90), rough=.2, metal=.95)
    place(wheel, (.170, .205, .090))
    U, L = up, join([b, rim, sole, heel, band, arm_, wheel])
    if s < 0:
        for o in (U, L):
            place(o, scale=(-1, 1, 1))
    k = np.array((s, 1, 1))
    return U, L, tuple(HP * k), tuple(KN * k)


for s, n in ((-1, "R"), (1, "L")):
    U, L, a, b = leg(s)
    parts["legUp" + n], parts["legLo" + n] = U, L
    U["pivot"], L["pivot"] = a, b

# ------------------------------------------------------------------ gallows
W1, W2, W3 = rgb("#b5763f"), rgb("#7c4722"), rgb("#dba266")


def wood(axis, seed, base=W1):
    sc = [16, 16, 16]
    sc[axis] = .55

    def f(co):
        n = fbm(co * sc, 1.0, 4, seed)
        ring_ = np.abs(np.sin((n * 3.2 + co[:, (axis + 1) % 3] * 9) * 3.0))
        c = mix(np.tile(np.array(base), (len(co), 1)), W2, .70 * (1 - smooth(0, .45, ring_)))
        c = mix(c, W3, .45 * smooth(.6, 1, ring_))
        for k in range(2):                                           # knots
            r = np.random.RandomState(int(seed * 10) + k)
            p = co[r.randint(len(co))]
            q = co - p
            q[:, axis] *= .5
            d = np.linalg.norm(q, axis=1)
            c = mix(c, W2 if k else rgb("#5a3015"), .8 * smooth(.055, .02, d))
        return c
    return f


def plank(size, loc, axis, seed, rot=(0, 0, 0), base=W1, bev=.025, dens=.028):
    b = box(size, bev=bev, seg=3, dens=dens if not FAST else .08, rough=.72)
    sc = np.array([14., 14, 14])
    sc[axis] = .6
    n = fbm(coords(b) * sc, 1, 3, seed)
    nn = np.empty(len(b.data.vertices) * 3, np.float32)
    b.data.vertices.foreach_get("normal", nn)
    paint(b, wood(axis, seed, base))
    set_coords(b, coords(b) + nn.reshape(-1, 3) * (np.minimum(n, .15) * .020)[:, None])
    return place(b, loc, rot)


def bolt(loc, rot=(0, 0, 0), r=.045):
    plate = lathe([(0, 0), (r, 0), (r, .012), (r * .8, .02), (0, .02)], "#4d5560", seg=24, sharp=True, rough=.35, metal=.9)
    hx = lathe([(0, .015), (r * .55, .015), (r * .55, .042), (r * .4, .05), (0, .05)], "#7f8996", seg=6, sharp=True, rough=.3, metal=.9)
    return place(place(join([plate, hx]), rot=(90, 0, 0)), loc, rot)


def base():
    o = []
    top = .50
    # deck planks leave the trapdoor opening free (trap centre x=.28)
    xs = np.linspace(-1.30, 1.30, 11)
    w = xs[1] - xs[0]
    tx0, tx1 = -.10, .68
    for i, x in enumerate(xs[:-1]):
        cx = x + w / 2
        if tx0 < cx < tx1:
            for y0, y1 in ((-.86, -.40), (.40, .86)):
                o.append(plank((w - .014, y1 - y0, .085), (cx, (y0 + y1) / 2, top - .04), 1, i + 2.3, base=mix(W1, W3, random.random() * .35)))
        else:
            o.append(plank((w - .014, 1.72 + random.uniform(-.05, .05), .085), (cx, 0, top - .04), 1, i + 1.1, base=mix(W1, W3, random.random() * .35)))
    for y in (-.72, .72, -.44, .44):                                    # joists
        o.append(plank((2.52, .10, .13), (0, y, top - .15), 0, 20 + y, base=mix(W1, W2, .45)))
    for x in (-1.15, 1.15):
        for y in (-.70, .70):
            o.append(plank((.17, .17, .46), (x, y, .20), 2, 30 + x + y, base=mix(W1, W2, .3)))
            o.append(bolt((x, y - .088, .33)))
    for y in (-.74,):                                                    # front cross braces
        for s in (-1, 1):
            L_ = 1.02
            o.append(plank((L_, .055, .09), (s * .60, y, .21), 0, 40 + s, rot=(0, s * 17, 0), base=mix(W1, W2, .25)))
    # steps on the right
    for i, z in enumerate((.12, .27, .40)):
        o.append(plank((.24, .74, .06), (1.86 - i * .19, 0, z), 1, 50 + i, base=mix(W1, W3, .3)))
    for y in (-.36, .36):
        o.append(plank((.86, .06, .12), (1.62, y, .18), 0, 57 + y, rot=(0, 34, 0), base=mix(W1, W2, .4)))
    # nails in the deck
    for x in xs[:-1]:
        for y in (-.72, .72):
            o.append(ell((.014, .014, .008), (x + w / 2, y, top + .006), "#5a626c", n=10, rough=.35, metal=.9))
    return join(o)


def tufts():
    o = []
    for (x, y, s) in ((-1.32, -.84, 1), (1.22, -.86, .8), (-1.40, .1, .9), (.0, -.95, .55), (2.02, -.30, .8)):
        for k in range(15):
            a, r = random.uniform(0, TAU), random.uniform(0, .10) * s
            h = random.uniform(.13, .26) * s
            bx, by = x + r * math.cos(a), y + r * math.sin(a)
            o.append(tube([(bx, by, 0), (bx + .03 * math.cos(a), by + .03 * math.sin(a), h * .6), (bx + .10 * math.cos(a) * s, by + .10 * math.sin(a) * s, h)],
                          [.014, .011, .002], mix(rgb("#4c9a35"), rgb("#a6d450"), random.random()), seg=6, sub=4, flat=.4, rough=.6))
    return join(o)


parts["base"] = base()
parts["base"]["pivot"] = (0, 0, 0)
parts["tufts"] = tufts()
parts["tufts"]["pivot"] = (0, 0, 0)


def trap(s):
    o = []
    w = .385
    cx = .29 + s * .1955
    for k in range(3):
        o.append(plank((w - .01, .245, .06), (cx, -.255 + k * .255, .47), 0, 70 + k + s, base=mix(W1, W3, .55), bev=.018))
    o.append(plank((.07, .72, .035), (cx - s * .10, 0, .512), 1, 80 + s, base=W2, bev=.012))
    for y in (-.24, .24):
        o.append(tube([(cx + s * .19, y - .05, .505), (cx + s * .19, y + .05, .505)], .020, "#59626d", seg=14, rough=.35, metal=.9))
        o.append(box((.15, .055, .014), (cx + s * .11, y, .505), "#59626d", bev=.005, rough=.35, metal=.9))
    return join(o)


parts["trapL"], parts["trapR"] = trap(1), trap(-1)
parts["trapL"]["pivot"] = (.29 + .39, 0, .49)
parts["trapR"]["pivot"] = (.29 - .39, 0, .49)

PX = -.88
pole = [plank((.24, .24, 3.72), (PX, .12, .5 + 1.86 - .02), 2, 91, bev=.035, dens=.032)]
for a in ((.40, .10),):
    for sx in (-1, 1):
        pole.append(plank((.09, .13, .60), (PX + sx * .21, .12, .72), 2, 95 + sx, rot=(0, -sx * 24, 0), base=mix(W1, W2, .3), bev=.02))
for z in (.72, 1.02):
    pole.append(lathe([(.186, z - .035), (.192, z - .03), (.192, z + .03), (.186, z + .035)], "#4d5560", seg=4, sharp=True, rough=.35, metal=.85))
    place(pole[-1], (-PX * 0, 0, 0))
    place(pole[-1], rot=(0, 0, 45))
    place(pole[-1], (PX, .12, 0))
for z in (.72, 1.02, 3.55):
    pole.append(bolt((PX, -.018, z)))
# coil of spare rope on the post
for k in range(5):
    pole.append(tube([(PX + .12 * math.cos(a) * 1.0, -.055 - .012 * (k % 2), 2.02 + .20 * math.sin(a) - .012 * k) for a in np.linspace(0, TAU, 13)[:-1]], .021,
                     mix(rgb("#e3c08a"), rgb("#b98a4e"), k / 6), closed=True, seg=12, twist=lambda t, a: 1 + .16 * math.sin(a * 3 + t * 150), rough=.9, sub=10))
pole.append(tube([(PX, .0, 2.22), (PX, -.10, 2.23), (PX, -.115, 2.19)], .018, "#4d5560", rough=.35, metal=.9))
parts["pole"] = join(pole)
parts["pole"]["pivot"] = (PX, .12, .5)

BZ = 4.02
beam = [plank((2.02, .22, .22), (-.02, .12, BZ + .09), 0, 101, bev=.035, dens=.032)]
for x in (PX, .29):
    beam.append(bolt((x, .0, BZ + .09)))
hook = lathe([(.150, -.03), (.156, -.025), (.156, .025), (.150, .03)], "#4d5560", seg=4, sharp=True, rough=.35, metal=.85)
place(hook, rot=(0, 0, 45))
beam.append(place(hook, (.29, .12, BZ + .09), (0, 90, 0)))
beam.append(tube([(.29 + .055 * math.cos(a), .12, BZ - .065 + .055 * math.sin(a)) for a in np.linspace(0, TAU, 13)[:-1]], .016, "#7f8996", closed=True, rough=.3, metal=.95))
# little lantern on the tip
lx = .84
lan = [tube([(lx, .12, BZ - .02), (lx, .12, BZ - .16)], .008, "#4d5560", metal=.9, rough=.35),
       lathe([(0, .0), (.03, -.01), (.085, -.055), (.09, -.07), (0, -.07)], "#3f4650", seg=32, sharp=True, metal=.8, rough=.4),
       lathe([(.055, -.07), (.075, -.12), (.075, -.19), (.055, -.24)], "#ffca5c", seg=32, rough=.2, emit=2.2),
       lathe([(0, -.24), (.085, -.24), (.09, -.26), (.075, -.29), (0, -.29)], "#3f4650", seg=32, sharp=True, metal=.8, rough=.4)]
for a in range(4):
    lan.append(tube([(.08 * math.cos(a * math.pi / 2 + .78), .08 * math.sin(a * math.pi / 2 + .78), z) for z in (-.07, -.155, -.24)], .006, "#3f4650", seg=6, metal=.8, rough=.4))
beam += lan[:1] + [place(o, (lx, .12, BZ - .15)) for o in lan[1:]]
parts["beam"] = join(beam)
parts["beam"]["pivot"] = (PX, .12, BZ + .09)

a, b = np.array((PX + .06, .12, 3.18)), np.array((-.10, .12, BZ + .0))
L_ = np.linalg.norm(b - a)
sup = plank((L_, .15, .15), (0, 0, 0), 0, 111, bev=.025)
place(sup, tuple((a + b) / 2), (0, -math.degrees(math.atan2(b[2] - a[2], b[0] - a[0])), 0))
parts["support"] = join([sup, bolt((a[0] + .06, .035, a[2] + .07)), bolt((b[0] - .08, .035, b[2] - .08))])
parts["support"]["pivot"] = tuple(a)

# ------------------------------------------------------------------ rope: modelled hanging from the origin
ROPE, ROPE3 = rgb("#e6c48e"), rgb("#a87c45")


def ropecol(co):
    return mix(solid(ROPE)(co), ROPE3, np.clip(.35 + fbm(co, 14, 2), 0, 1) * .8)


def rope_t(pts, r, turns, **k):
    return tube(pts, r, seg=24, rough=.9, twist=lambda t, a: 1 + .17 * math.cos(a * 3 + t * turns * TAU), **k)


# unit-length line (0 -> -1), stretched by the game
line = rope_t([(0, 0, 0), (0, 0, -.33), (0, 0, -.66), (0, 0, -1)], .036, 5.5, sub=36, caps=False)
parts["ropeLine"] = paint(line, ropecol)
parts["ropeLine"]["pivot"] = (0, 0, 0)


def coil(z0, n, r=.062):
    return [paint(rope_t([(r * math.cos(a), r * math.sin(a), z0 - i * .058 - .058 * a / TAU) for a in np.linspace(0, TAU, 13)[:-1]], .032, 5, closed=True, sub=6), ropecol)
            for i in range(n)]


loop = paint(rope_t([(0, 0, -.30), (.13, 0, -.38), (.225, 0, -.55), (.20, 0, -.74), (0, 0, -.84), (-.20, 0, -.74), (-.225, 0, -.55), (-.13, 0, -.38)], .036, 15, closed=True, sub=14), ropecol)
tail = paint(rope_t([(.05, .02, -.02), (.10, .03, .05), (.13, .02, -.03)], .028, 2), ropecol)
parts["nooseOpen"] = join([*coil(0, 6), loop, tail])
parts["nooseOpen"]["pivot"] = (0, 0, 0)

# around the neck: origin = neck joint; the knot sits behind the head
nk = paint(rope_t([(.292 * math.cos(a), .280 * math.sin(a), -.035 + .055 * math.sin(a)) for a in np.linspace(0, TAU, 17)[:-1]], .036, 13, closed=True, sub=10), ropecol)
kn = [place(c, (0, .27, .42)) for c in coil(0, 6)]
kn2 = paint(rope_t([(0, .27, .10), (0, .25, .06)], .036, 1), ropecol)
parts["nooseNeck"] = join([nk, *kn, kn2])
parts["nooseNeck"]["pivot"] = (0, 0, 0)

# ------------------------------------------------------------------ finish
fig = [k for k in parts if k in ("head", "hat", "torso", "moustache", "mouth") or k[:3] in ("eye", "pup", "lid", "bro", "arm", "leg")]
gal = ["base", "tufts", "trapL", "trapR", "pole", "beam", "support"]
rop = ["ropeLine", "nooseOpen", "nooseNeck"]
koz = ["koL", "koR"]
print("TRIS", tris([parts[k] for k in fig]), tris([parts[k] for k in gal]), tris([parts[k] for k in rop]))


def solo(names):
    for k, o in parts.items():
        o.hide_render = k not in names
        o.hide_set(k not in names)


lids = [k for k in fig if k.startswith("lid")]
if not FAST:
    for names, dist in ((fig, .35), (gal, .7), (["ropeLine"], .1), (["nooseOpen"], .1), (["nooseNeck"], .1)):
        solo([n for n in names if n not in lids])
        bake_ao([parts[n] for n in names if n not in lids], .8, dist)
solo(list(parts))
for k, o in parts.items():
    o.name = o.data.name = k
    pivot(o, tuple(o["pivot"]))
    del o["pivot"]
export(list(parts.values()), out)

if prev:
    solo(fig + gal + ["ropeLine", "nooseNeck"])
    NZ = 1.18 + .85 + .1
    for k in fig + ["nooseNeck"]:
        o = parts[k]
        o.location = Vector(o.location) + Vector((.29, 0 if k != "nooseNeck" else 0, .95 + (HZ if k == "nooseNeck" else 0)))
        if k.startswith("lid"):
            o.rotation_euler = (math.radians(-28), 0, 0)
    r = parts["ropeLine"]
    r.location = (.29, .27, BZ - .1)
    r.scale = (1, 1, BZ - .1 - (HZ + .95 + .42))
    f = bpy.data.meshes.new("f")
    f.from_pydata([(-20, -20, 0), (20, -20, 0), (20, 20, 0), (-20, 20, 0)], [], [(0, 1, 2, 3)])
    fo = bpy.data.objects.new("f", f)
    bpy.context.collection.objects.link(fo)
    preview(prev, cam=(1.2, -9.5, 2.9), look=(.2, 0, 2.15), fov=32)
    bpy.data.objects["cam"].name = "c1"
    preview(prev.replace(".png", "-close.png"), cam=(1.0, -4.6, 2.6), look=(.29, 0, 2.05), fov=30, res=(900, 1000))
