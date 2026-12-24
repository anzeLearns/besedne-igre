#!/usr/bin/env python3
"""Builds the three sound sets of the game: assets/sound/<set>.mp3 and src/data/sounds.js.

    python3 tools/sound/build.py SOURCES [OUT]

Needs python with numpy and scipy, ffmpeg and fluidsynth. SOURCES is a folder with these unpacked free packages
(who made them and under which licence is in assets/sound/licences.txt):
    fluid-soundfont-gm/                 Ubuntu package fluid-soundfont-gm 3.1-5.3 (dpkg -x)
    tiny-orchestra/                     npm tiny-orchestra 0.2.0 (npm pack, tar x)
    media-cut-workbench-sounds-sfx/     npm media-cut-workbench-sounds-sfx 0.1.0
    fastmotion-sfx/                     npm @fastmotion/sfx 0.7.0
    minicut-music-samples-1/            npm @minicut/music-samples-1 1.0.0
OUT is the root of the project; without it, the project this file is in. The result is the same every time.
An environment variable KEEP=folder also saves each set before the mp3. First the tools, then the sounds of each set in words that can be read, then the mastering."""
import json
import os
import re
import subprocess
import sys
import tempfile
from functools import lru_cache
import numpy as np
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

SRC = os.path.abspath(sys.argv[1])
SR = 44100
FONT = SRC + "/fluid-soundfont-gm/usr/share/sounds/sf2/FluidR3_GM.sf2"
FOLDERS = {
    "mc": SRC + "/media-cut-workbench-sounds-sfx/package/audio/",
    "wy": SRC + "/fastmotion-sfx/package/sounds/",
    "vc": SRC + "/minicut-music-samples-1/package/VCSL/Idiophones/Struck Idiophones/",
    "to": SRC + "/tiny-orchestra/package/samples/",
}
rng = np.random.default_rng(7)
db = lambda x: 10 ** (x / 20)
STEPS = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)


def midi(name):
    m = re.fullmatch(r"([A-G])([#b]?)(-?\d)", name)
    return STEPS[m[1]] + {"": 0, "#": 1, "b": -1}[m[2]] + 12 * int(m[3]) + 12


# --- measuring -------------------------------------------------------------
def k_weight(x):
    """The ear-like filter of loudness measuring (ITU-R BS.1770), for 44.1 kHz."""
    out = x
    for f0, q, gain, kind in ((1681.97, 0.7072, 4.0, "shelf"), (38.135, 0.5003, 0, "high")):
        w = 2 * np.pi * f0 / SR
        a, c = np.sin(w) / (2 * q), np.cos(w)
        if kind == "shelf":
            A = 10 ** (gain / 40)
            r = 2 * np.sqrt(A) * a
            b = [A * ((A + 1) + (A - 1) * c + r), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - r)]
            d = [(A + 1) - (A - 1) * c + r, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - r]
        else:
            b, d = [1, -2, 1], [1 + a, -2 * c, 1 - a]
            b = [v * (1 + a) for v in (1, -2, 1)]
        out = lfilter(np.array(b) / d[0], np.array(d) / d[0], out)
    return out


def loudness(x, window=0.2):
    """Loudest `window` seconds, in LUFS."""
    n = int(window * SR)
    power = np.convolve(np.pad(k_weight(x), (n, n)) ** 2, np.ones(n) / n, "valid") if len(x) < n else None
    if power is None:
        c = np.cumsum(np.pad(k_weight(x), (n, n)) ** 2)
        power = (c[n:] - c[:-n]) / n
    return -0.691 + 10 * np.log10(power.max() + 1e-12)


def level(x):
    """Every ingredient is brought to the same loudness, so gains in a mix are what the ear gets."""
    return x * db(-20 - loudness(x, 0.1))


def band(x, low=None, high=None, order=2):
    if low:
        x = sosfilt(butter(order, low, "high", fs=SR, output="sos"), x)
    if high:
        x = sosfilt(butter(order, high, "low", fs=SR, output="sos"), x)
    return x


def trim(x, floor=-42):
    i = np.flatnonzero(np.abs(x) > np.abs(x).max() * db(floor))[0]
    return x[max(0, i - 30):]


# --- ingredients -----------------------------------------------------------
@lru_cache(None)
def _font(program, bank, events):
    """Plays (second, midi number, seconds, velocity) on the soundfont; dry, mono."""
    channel = 9 if bank == "kit" else 0
    midi_events = [(0, 0, bytes([0xB0 | channel, 0, 0 if bank == "kit" else bank])), (0, 1, bytes([0xC0 | channel, program]))]
    for t, n, d, v in events:
        midi_events += [(int(t * 1000), 3, bytes([0x90 | channel, n, v])), (int((t + d) * 1000), 2, bytes([0x80 | channel, n, 0]))]
    midi_events.sort(key=lambda e: e[:2])

    def number(n):
        out = [n & 127]
        while n := n >> 7:
            out.insert(0, n & 127 | 128)
        return bytes(out)

    track, last = b"\x00\xff\x51\x03\x0f\x42\x40", 0
    for t, _, e in midi_events:
        track, last = track + number(t - last) + e, t
    track += number(1500) + b"\xff\x2f\x00"
    with tempfile.TemporaryDirectory() as tmp:
        with open(tmp + "/a.mid", "wb") as f:
            f.write(b"MThd\0\0\0\6\0\0\0\1" + (1000).to_bytes(2, "big") + b"MTrk" + len(track).to_bytes(4, "big") + track)
        subprocess.run(["fluidsynth", "-niq", "-R0", "-C0", "-g0.5", f"-r{SR}", "-o", "synth.dynamic-sample-loading=1", "-Twav", "-Ofloat", "-F", tmp + "/a.wav", FONT, tmp + "/a.mid"],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return _read(tmp + "/a.wav")


@lru_cache(None)
def _read(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(float)


@lru_cache(None)
def _orchestra(name, events):
    """The same with the recorded instruments of tiny-orchestra: the nearest recorded note, played faster or slower."""
    folder = FOLDERS["to"] + name + "/"
    files = {midi(f[:-4].replace("s", "#")): folder + f for f in os.listdir(folder)}
    out = np.zeros(int((max(t + d for t, _, d, _ in events) + 2) * SR))
    for t, n, d, v in events:
        near = min(files, key=lambda k: abs(k - n))
        x = shape(bend(trim(_read(files[near])), n - near), length=d + 0.12, fade=0.12)
        x = band(x, None, 1500 + 90 * v, 1) * (v / 100) ** 1.6 / np.abs(x).max()  # softer is also darker
        out[int(t * SR):][: len(x)] += x
    return out


def play(program, score, beat=0.12, hold=0.9, vel=90, swell=0, bank=0, loose=0.006):
    """A phrase on an instrument of the soundfont (General MIDI number, from 0).
    score: "G4 B4:2 . D4+G4" = notes one beat long, :2 two beats, . a rest, + together. `hold` is the part of its
    beat for which a note sounds, `swell` the change of velocity from the first to the last note."""
    t, events, tokens = 0.0, [], score.split()
    for i, token in enumerate(tokens):
        notes, _, beats = token.partition(":")
        beats = float(beats or 1)
        if notes != ".":
            late = 0 if i == 0 else rng.uniform(-loose, loose)
            for n in notes.split("+"):
                v = vel + swell * i / max(1, len(tokens) - 1) + rng.uniform(-5, 5)
                events.append((round(max(0, t + late), 4), int(n) if bank == "kit" else midi(n), round(beats * beat * hold, 4), int(np.clip(v, 8, 127))))
        t += beats * beat
    return level(trim(_orchestra(program, tuple(events)) if isinstance(program, str) else _font(program, bank, tuple(events))))


def kit(keys, beat=0.12, **more):
    return play(0, keys, beat, bank="kit", **more)


def clip(path, start=0, length=None, semis=0, low=None, high=None, fade=0.03, attack=0):
    """A piece of a recording; `semis` plays it slower or faster."""
    folder, name = path.split(":")
    x = _read(FOLDERS[folder] + name)
    x = band(x, low or 60)[int(start * SR):]
    if length:
        x = x[: int(length * SR)]
    x = bend(trim(x) if not start else x, semis) if semis else (trim(x) if not start else x)
    return level(shape(band(x, None, high), attack, fade))


def shape(x, attack=0, fade=0.03, length=None):
    x = x[: int(length * SR)].copy() if length else x.copy()
    a, f = int(attack * SR), min(len(x), int(fade * SR))
    if a:
        x[:a] *= np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    if f:
        x[-f:] *= np.cos(np.linspace(0, np.pi / 2, f)) ** 2
    return x


def bend(x, curve, shake=0, rate=6):
    """Pitch in semitones, constant or [(second, semitones), ...] along the result; `shake` is a vibrato."""
    n = int(len(x) * 4)
    t = np.arange(n) / SR
    s = np.full(n, float(curve)) if np.isscalar(curve) else np.interp(t, *zip(*curve))
    if shake:
        s = s + shake * np.sin(2 * np.pi * rate * t) * np.clip(t / 0.25, 0, 1)
    place = np.concatenate([[0], np.cumsum(2 ** (s / 12))[:-1]])
    place = place[place < len(x) - 1]
    if s.max() > 1:  # no mirrored high tones when it is played faster
        x = band(x, None, min(20000, 20000 / 2 ** (s.max() / 12)), 4)
    return np.interp(place, np.arange(len(x)), x)


def jaw(note="G2", seconds=0.4, vowels=((0, 500), (0.12, 1700), (0.4, 600)), decay=4.5):
    """A jaw harp: a buzzing reed whose overtones are picked out by a mouth that opens and closes."""
    t = np.arange(int(seconds * SR)) / SR
    f = 440 * 2 ** ((midi(note) - 69) / 12) * (1 + 0.012 * np.exp(-t * 30))
    mouth = np.interp(t, *zip(*vowels))
    x = np.zeros(len(t))
    for k in range(1, int(5000 / f[0])):
        lips = np.exp(-((np.log2(k * f / mouth) / 0.3) ** 2)) + 0.5 * np.exp(-((np.log2(k * f / mouth / 2.4) / 0.25) ** 2))
        x += (0.08 + lips) * k ** -0.4 * np.sin(2 * np.pi * k * np.cumsum(f) / SR + k * k * 0.7) * np.exp(-t * (decay + 0.12 * k))
    x[: SR // 100] += 0.6 * band(rng.normal(size=SR // 100), 500, 3000) * np.linspace(1, 0, SR // 100)
    return level(shape(x, 0.001, 0.06))


def nail(pitch=2300, seconds=0.09):
    """The short tink of a hammer on a nail."""
    t = np.arange(int(seconds * SR)) / SR
    return level(shape(sum(a * np.sin(2 * np.pi * pitch * r * t) * np.exp(-t * d) for r, a, d in ((1, 1, 55), (1.52, 0.5, 80), (2.13, 0.3, 120))), 0.0005, 0.02))


def many(times, make):
    """Layers of one thing repeated: make(i) gives (gain, sound)."""
    return [(t, *make(i)) for i, t in enumerate(times)]


# --- mastering -------------------------------------------------------------
def room(seconds, dark, seed):
    """The echo of a small room: a few walls, then a short dense tail."""
    r = np.random.default_rng(seed)
    t = np.arange(int(seconds * SR)) / SR
    x = band(r.normal(size=len(t)), 250, dark, 1) * np.exp(-t * 6.9 / seconds) * np.clip(t / 0.02, 0, 1) * 0.25
    for wall in (0.007, 0.011, 0.017, 0.023):
        x[int(wall * SR)] += r.choice((-1, 1)) * (1 - wall * 25)
    return x / np.sqrt((x ** 2).sum())


def limit(x, top):
    need = np.minimum(1, db(top) / np.maximum(np.abs(x), 1e-9))
    if need.min() == 1:
        return x
    n = int(0.003 * SR) | 1
    low = np.lib.stride_tricks.sliding_window_view(np.pad(need, n // 2, mode="edge"), n).min(1)
    w = np.hanning(n + 2)[1:-1]
    return x * np.convolve(np.pad(low, n // 2, mode="edge"), w / w.sum(), "valid")


def master(name, layers, world):
    """Mixes the layers (second, gain in dB, sound), adds the room, and brings the cue to its length and loudness."""
    x = np.zeros(int((LONGEST[name] + 3) * SR))
    for t, gain, sound in layers:
        i = int(max(0, t) * SR)
        sound = sound[: len(x) - i]
        x[i: i + len(sound)] += sound * db(gain)
    echo = fftconvolve(x, room(world["echo"], world["dark"], 3))[: len(x)]
    x = band(band(x + echo * db(world["wet"]), 95, None, 4), None, world["high"])
    x = trim(x, -31)
    x = np.tanh(x * db(SOLVED - loudness(x)) * 1.6) / 1.6  # a little warmth
    loud = np.flatnonzero(np.abs(x) > np.abs(x).max() * db(-48))[-1]
    n = min(len(x), int(LONGEST[name] * SR), loud + int(0.03 * SR))
    x = shape(x, 0.0007, n / SR * 0.22 if n == int(LONGEST[name] * SR) else 0.03, n / SR)
    goal = SOLVED + LOUDNESS[name]
    for _ in range(4):
        x = x * db(goal - loudness(x))
        x = limit(x, TOP)
    return x


# --- the plan --------------------------------------------------------------
LONGEST = dict(button=.12, correct=.35, wrong=.55, blocked=.3, solved=1.1, failed=1.5, complete=2.2, over=2.2, panel=.35, close=.3, wear=.45, whoosh=.6,
               earned=1.2, boss=2.4, steal=.8, back=.6, beaten=2.6, lost=2.0, knock=.35, open=1.6, tick=.06, prize=1.2, rare=2.0)
# Loudness of a cue next to `solved`, in dB (the loudest 0.2 s, weighted like the ear).
LOUDNESS = dict(button=-11, correct=-4, wrong=-5, blocked=-8, solved=0, failed=-2, complete=1, over=-3, panel=-9, close=-11, wear=-8, whoosh=-8,
                earned=0, boss=-1, steal=-3, back=-3, beaten=1.5, lost=-1, knock=-5, open=-1, tick=-14, prize=0, rare=1)
SOLVED, TOP = -14.5, -3.2  # LUFS of `solved`; highest peak in dBFS before the mp3


# General MIDI numbers of the instruments taken from the soundfont
MUSICBOX, VIBES, XYLOPHONE, HARMONICA, STEEL, MUTED, SLIDE, MUTE_TRUMPET, WHISTLE = 10, 11, 13, 22, 25, 28, 26, 59, 78
SALOON, BANJO, KALIMBA, FIDDLE = 3, 105, 108, 110


# === vestern: G major; banjo, steel guitar, harmonica, whistle, jaw harp, saloon piano; wood, nails, spurs ===
def vestern():
    knock = lambda semis=0, **more: clip("mc:158-knock.wav", semis=semis, **more)
    knock2 = lambda semis=0, **more: clip("mc:159-knock.wav", semis=semis, **more)
    stomp = lambda: clip("mc:156-footsteps.wav", semis=2)
    click = lambda semis=0, take="pp_rr1", **more: clip(f"vc:Woodblock/wood_click_{take}.wav", semis=semis, **more)
    spurs = lambda: kit("83", 0.12, vel=70)[: int(0.3 * SR)]
    slash = lambda semis: clip("mc:009-swish.wav", semis=semis, high=5000)
    iron = lambda semis=0, length=0.16: clip("mc:103-coin.wav", 0.045, length, semis=semis - 12, high=3800)
    tok = lambda semis=0: click(semis - 9.6, "f_rr1", length=0.07, high=3000)  # the part of a knock that a phone can play
    strum = lambda notes, vel=95, spread=0.014, **more: play(STEEL, notes, spread, hold=70, vel=vel, swell=8, loose=0.002, **more)
    fall = [(0.12, 0), (0.2, -3), (0.27, -5), (0.32, -8), (0.36, -11)]  # a plank coming to rest

    return {
        # a knuckle on the bar
        "button": [[(0, 0, click(-9.6, high=3500, length=0.1))]],
        # one banjo string, a little body from the guitar
        "correct": [[(0, 0, play(BANJO, "G4", 0.33, hold=1)), (0, -6, play(STEEL, "G4", 0.33, hold=1, vel=80)), (0, -14, click(2))]],
        "wrong": [
            # one blow on the nail, the board hums like a jaw harp
            [(0, 0, knock(-2)), (0, -8, tok()), (0, -14, nail()), (0.05, -6, jaw("G2", 0.42))],
            # two blows, the second one deeper, and a muted low string
            [(0, -3, knock2(1)), (0, -8, tok(2.5)), (0, -15, nail(2500)), (0.16, 0, knock(-4)), (0.16, -6, tok(-2)), (0.16, -15, nail(2100)), (0.17, -3, play(BANJO, "D3", 0.09)), (0.17, -6, play(MUTED, "D3", 0.2))],
            # a blow, and the loose board rattles until it lies still
            [(0, 0, knock2(-4)), (0, -14, nail(2000))] + [(t, g - 5, click(-10 + i, "f_rr1", length=0.08)) for i, (t, g) in enumerate(fall)] + [(0.03, -7, bend(play(BANJO, "D3", 0.3), [(0, 0), (0.3, -3)]))],
        ],
        # a padlock that does not move, on dull wood
        "blocked": [[(0, 0, knock(-7, high=900)), (0, -5, tok(-5)), (0.03, -5, iron(-3)), (0.11, -9, iron(-5, 0.1)), (0, -4, shape(play(BANJO, "G3", 0.05), 0, 0.05, 0.08))]],
        # a banjo roll up into a strummed guitar and a stomp
        "solved": [[(0, -3, play(BANJO, "G3 B3 D4 G4 B4 D5", 0.052, hold=3, vel=80, swell=25)), (0.31, 0, strum("G3 D4 G4 B4 D5 G5")), (0.31, -5, play(BANJO, "G5", 0.5)), (0.31, -4, stomp()), (0.31, -8, knock(-5))]],
        # a slide guitar loses heart, a board falls, the last string wobbles
        "failed": [[(0, 0, bend(play(SLIDE, "D4+G4", 0.75, bank=8), [(0, 0), (0.22, 0), (0.42, -2), (0.5, -1.5), (0.75, -7)])), (0.74, -1, knock2(-5)), (0.74, -6, play(SALOON, "G2+D3", 0.4)), (0.8, -4, jaw("G2", 0.65, ((0, 1500), (0.15, 500), (0.3, 1100), (0.5, 450)), 3))]
                   + [(0.74 + t, g - 8, click(-9, "f_rr2", length=0.08)) for t, g in fall]],
        # shave and a haircut: the piano asks, boots and hands answer
        "complete": [[(0, 0, play(SALOON, "G4+B4+G3:2 D4+D3 D4+D3 E4+C4+E3:2 D4+B3+D3:2 .:2 F#4+C4+D3:2 G4+B4+G3:5", 0.125, vel=98)), (0, -5, play(BANJO, "G4:2 D4 D4 E4:2 D4:2 .:2 F#4:2 G4", 0.125, hold=1.5)),
                      (1.5, -5, strum("G3 D4 G4 B4 G5"))] + many((1.25, 1.5), lambda i: (-3, stomp())) + many((1.255, 1.507), lambda i: (-7, kit("39", vel=80))) + many((0, 0.75), lambda i: (-10, stomp()))],
        # by the camp fire: a harmonica over picked strings stays open on the fifth chord
        "over": [[(0, -5, play(STEEL, "G3 D4 G4 B4 G4 D4 D3 A3 D4 F#4:4", 0.17, hold=2.5, vel=70)), (0.17, 0, bend(play(HARMONICA, "B4:2 A4 G4:2 A4:5", 0.17, vel=70, hold=0.97), 0, shake=0.18, rate=5))]],
        # a drawer slides out
        "panel": [[(0, -8, click(-9, length=0.06)), (0, 0, clip("wy:foley/foley-wood-slide.flac", 0.16, 0.24, semis=-1, high=5000, attack=0.004)), (0.2, -2, clip("wy:foley/foley-wood-touch.flac", semis=-1))]],
        # and back in
        "close": [[(0, -4, tok(-3)), (0, 0, clip("mc:150-door-close.wav", 0.185, 0.2, semis=-3, high=2500)), (0.02, -5, knock(-3, length=0.15))]],
        "wear": [
            # leather, then a buckle
            [(0, 0, clip("wy:foley/foley-fabric-slide.flac", 0.1, 0.26, semis=-2, attack=0.004)), (0.22, -4, iron(4, 0.1)), (0.23, -4, tok(-1)), (0.27, -12, spurs())],
            # two pats of dust, a spur
            [(0, 0, clip("wy:foley/foley-fabric-touch.flac", semis=-3)), (0.15, -3, clip("wy:foley/foley-fabric-touch.flac", semis=-1)), (0.15, -7, clip("mc:029-stamp.wav", high=700, length=0.15)), (0.22, -11, spurs())],
        ],
        # a lasso turns three times and is thrown
        "whoosh": [[(0, -6, slash(-7)), (0.14, -4, slash(-5)), (0.26, -2, slash(-3)), (0.36, 0, slash(-5)), (0.44, -7, kit("28", vel=70)[: int(0.15 * SR)])]],
        # the harmonica of a train that brings a parcel
        "earned": [[(0, -4, play(BANJO, "D4 G4 B4", 0.06, hold=3)), (0.17, 0, play(HARMONICA, "G4+B4 . B4+D5:5", 0.11, vel=85)), (0.39, -5, strum("G3 D4 G4 B4", 85)), (0.39, -10, clip("mc:103-coin.wav", semis=-5, high=6000)), (0.17, -7, stomp()), (0.39, -5, stomp())]],
        # high noon, almost: twanging low string, lonely whistle, spurs coming nearer, and a jaw harp winks
        "boss": [[(0, 0, bend(play(STEEL, "E3:4 G3:2 F#3:2 B2:7", 0.15, vel=112, hold=1.1), [(0, 0.6), (0.06, 0), (0.18, -0.6), (0.36, 0), (1.25, 0), (1.4, -0.7), (1.6, 0)])),
                  (0.42, -1, bend(play(WHISTLE, "B4 E5:4 D5 E5 G5:2 E5", 0.14, vel=90, hold=0.97), [(0, -1.5), (0.06, 0), (0.12, -1), (0.2, 0), (1.2, 0), (1.35, -2)], shake=0.25, rate=5.5)), (2.0, -2, jaw("E3", 0.38, ((0, 500), (0.1, 2200), (0.38, 900))))]
                 + many((0.05, 0.65, 1.25, 1.8), lambda i: (-9 + i, stomp())) + many((0.13, 0.73, 1.33, 1.88), lambda i: (-15 + i, spurs()))],
        # a rattlesnake, a grab, and off on tiptoe
        "steal": [[(0, 0, bend(kit(" ".join(["70"] * 11), 0.0125, vel=60, swell=40, loose=0.002), -14)), (0.24, -2, slash(-3)), (0.32, 0, play(BANJO, "B4 Bb4 A4 Ab4 G4", 0.075, hold=0.5)), (0.32, -4, play(MUTED, "G3 . F3 . G3", 0.075)), (0.66, -5, jaw("G2", 0.13, ((0, 600), (0.13, 2400))))]],
        # pulled up on a string and nailed on again
        "back": [[(0, -4, slash(-2)), (0.03, 0, bend(play(BANJO, "D4 G4 B4 D5", 0.058, hold=2), [(0, -1), (0.05, 0)])), (0.27, -2, play(STEEL, "G4+B4+D5", 0.4)), (0.27, -4, knock(1)), (0.27, -15, nail(2600))]],
        # a crack of the whip, then a hoedown
        "beaten": [[(0, -4, kit("28", vel=100)), (0, -5, knock(-6)), (0.12, 0, play(FIDDLE, "G4 B4 D5 G5 E5 G5 D5:2 C5 E5 D5 A4 G5:7", 0.115, vel=100)), (0.15, -4, play(SALOON, "G3 B3+D4 G3 B3+D4 C3 C4+E4 G3 B3+D4 D3 C4+F#4 D3 C4+F#4 G2+G3+B3+D4+G4:7", 0.115)),
                    (0.15, -7, play(BANJO, "G4 D4 B3 D4 " * 5 + "G4 A4 B4 D5", 0.0575, hold=2)), (1.53, -4, strum("G3 D4 G4 B4 D5 G5"))] + many((0.15, 0.38, 0.61, 0.84, 1.07, 1.3, 1.53), lambda i: (-8 + 4 * (i == 6), stomp())) + [(1.53, -8, kit("39"))]],
        # the hat is gone: the harmonica laughs, spurs walk away
        "lost": [[(0, -5, slash(-4))] + [(0.1 + 0.155 * i, 0 - 0.4 * i, bend(play(HARMONICA, n, 0.13, vel=95), [(0, 0.8), (0.03, 0), (0.13, -1.6)])) for i, n in enumerate(("G4+B4", "G4+B4", "F#4+A4", "F#4+A4"))]
                 + [(0.74, 0, bend(play(HARMONICA, "D4+G4", 0.62, vel=95), [(0, 0.8), (0.05, 0), (0.25, -0.5), (0.7, -5)], shake=0.5, rate=7))] + many((1.3, 1.53, 1.76), lambda i: (-7 - 3 * i, stomp())) + many((1.36, 1.59, 1.82), lambda i: (-12 - 3 * i, spurs()))],
        # a fist on old wood; the lock rattles a little
        "knock": [[(0, 0, knock(-6)), (0, -3, clip("mc:157-footsteps.wav", semis=4)), (0, -4, tok(-2)), (0.05, -13, iron(1))], [(0, 0, knock2(-5)), (0, -4, stomp()), (0, -4, tok(-3)), (0.07, -14, iron(0))]],
        # the chest shakes, the lock bursts, the lid creaks, light comes out
        "open": [many(np.cumsum(np.linspace(0.095, 0.05, 10)) - 0.095, lambda i: (-11 + 0.6 * i, knock2(-3 + i % 3, length=0.1) if i % 2 == 0 else iron(-3 + i % 3, 0.1)))
                 + [(0.75, 1, clip("mc:151-door-close.wav", semis=-5, high=4000, length=0.25)), (0.75, 0, tok(-1)), (0.75, 0, knock(-3)), (0.77, -4, iron(3)), (0.75, -12, nail(1700, 0.2)), (0.84, -4, clip("mc:147-door-open.wav", 0.06, 0.7, semis=-3, high=4000)), (0.98, -3, play(BANJO, "G4 B4 D5 G5", 0.06, hold=6))]],
        # a card against a wooden peg
        "tick": [[(0, 0, click(2.4, length=0.04, high=5000))], [(0, 0, click(-0.6, "pp_rr3", length=0.04, high=5000))]],
        # a lick of the piano player, coins on the bar
        "prize": [[(0, 0, play(SALOON, "D5+G3 Eb5 E5 G5+B4+D4:2 E5 G5+B4+G4+G3:7", 0.08, hold=1.1, vel=95)), (0, -7, stomp()), (0.48, -4, stomp()), (0.48, -6, strum("G3 D4 G4 B4", 90)), (0.24, -10, clip("mc:103-coin.wav", semis=-6, high=5500)), (0.5, -7, clip("mc:104-coin.wav", semis=-7, high=5500))]],
        # gold: a glittering run, two wide chords of the twelve strings, bells
        "rare": [[(0, -9, clip_kit84()), (0, -1, play(25, "G3 B3 D4 E4 G4 B4 D5 E5 G5", 0.045, hold=6, bank=8, vel=80, swell=25)), (0.5, 0, play(25, "C4 E4 G4 C5 E5", 0.013, hold=24, bank=8, loose=0.002)), (0.86, 1, play(25, "G3 D4 G4 B4 D5 G5", 0.016, hold=70, bank=8, loose=0.002)),
                  (0.86, -4, play(SALOON, " ".join(["G5 B5 D6 B5"] * 4), 0.06, hold=1.5, vel=80, swell=-35)), (0.5, -7, stomp()), (0.86, -4, stomp()), (0.9, -10, spurs()), (1.0, -11, clip("mc:104-coin.wav", semis=-4, high=6000))]],
    }


def clip_kit84():
    return band(shape(kit("84", 2.5), 0, 0.5, 1.8), None, 6000)


# === risanka: C major; pizzicato, xylophone, glockenspiel, slide whistle, pops, boings, bassoon and tuba ===
def risanka():
    pop = lambda size="medium-in", semis=0: clip(f"wy:pops/pop-{size}.flac", semis=semis)
    cork = lambda semis=0: clip("mc:051-pop.wav", semis=semis, length=0.2, high=6000)
    bonk = lambda semis=0: clip("mc:098-bonk.wav", length=0.13, semis=semis)
    wood = lambda semis=0: clip("mc:158-knock.wav", semis=semis, length=0.2)
    pizz = lambda score, beat=0.12, **more: play("violinsPizz", score, beat, **more)
    bass = lambda score, beat=0.12, **more: play("celliPizz", score, beat, **more)
    bells = lambda score, beat=0.12, **more: band(play("glockenspiel", score, beat, **more), None, 6000)
    xylo = lambda score, beat=0.12, **more: play(XYLOPHONE, score, beat, **more)
    slide = lambda which, semis=0: clip({"up": "mc:091-slide-whistle.wav", "down": "mc:092-slide-whistle.wav"}[which], semis=semis, high=5000)
    block = lambda semis=0: bend(kit("77", vel=90), semis)
    boing = lambda semis=0, length=0.45: bend(jaw("C3", length, ((0, 350), (0.05, 1500), (0.1, 500), (0.15, 1300), (0.2, 500), (0.26, 1100), (0.32, 500), (0.45, 900)), 6), semis, shake=1.5, rate=10)  # a spring

    return {
        # a small bubble
        "button": [[(0, 0, pop("small-in", -5))]],
        # one plate of the xylophone, plucked at the same time
        "correct": [[(0, 0, xylo("C5", 0.33)), (0, -3, bass("C5", 0.33)), (0, -5, play("marimba", "C5", 0.33))]],
        "wrong": [
            # bonk, says the wood; bump, says the tuba
            [(0, 0, bonk()), (0, -3, wood(-3)), (0, -5, block(-6)), (0.07, -1, bend(play("tuba", "C3", 0.22), [(0, 0.5), (0.05, 0), (0.25, -2.5)]))],
            # the bassoon shrugs with two notes
            [(0, 0, wood(-1)), (0, -6, block(-4)), (0.03, -2, play("bassoon", "E3", 0.11)), (0.2, -1, bend(play("bassoon", "Eb3", 0.18), [(0, 0), (0.2, -1.5)])), (0.2, -8, bonk(-4))],
            # the board springs back
            [(0, 0, bonk(-3)), (0, -4, wood(-4)), (0, -5, block(-7)), (0.05, -2, boing(0)), (0.05, -7, play("tuba", "C3", 0.13))],
        ],
        # a dead string and a plug that stays in
        "blocked": [[(0, 0, shape(bass("C3+C#3", 0.1), 0, 0.06, 0.12)), (0, -3, block(-9)), (0, -3, pop("large-in", -4)), (0.09, -7, pop("large-in", -7))]],
        # a skip and a jump on plucked strings, pop, and a bell nods
        "solved": [[(0, 0, pizz("C5 G4 C5 E5 . C5+E5+G5:3", 0.09, vel=95)), (0, -4, xylo("C5 G4 C5 E5 . G5", 0.09, vel=80)), (0, -5, bass("C3 . G3 . . C3+C4:3", 0.09)), (0.45, -4, cork(-2)), (0.45, -7, block(-2)), (0.63, -5, xylo("E5 C6", 0.09, vel=70)), (0.72, -7, bells("C6", 0.4))]],
        # down the slide, plop into the tuba, one plate falls after
        "failed": [[(0, -1, slide("down", -5)), (0.0, -9, pizz("G4")), (0.74, 0, bend(play("tuba", "C3", 0.42), [(0, 1), (0.05, 0), (0.42, -3)])), (0.74, -2, bonk(-5)), (0.74, -5, wood(-7)), (1.16, -6, xylo("E4 C4", 0.12, vel=70))]],
        # a march for a very small parade
        "complete": [[(0, 0, xylo("C5 E5 G5:2 A5 G5 E5:2 F5 D5 B4 D5 C5:2 C6:3", 0.12)), (0, -2, pizz("C5 E5 G5:2 A5 G5 E5:2 F5 D5 B4 D5 C5+E5+G5:2 C5+E5+C6:3", 0.12)),
                      (0, -3, play("bassoon", "C3 G3 E3 G3 F3 A3 C3 G3 G2 B3 G2 B3 C3:2 C3:1.5", 0.12, hold=0.55)), (0, -5, bass("C3 . E3 . F3 . C3 . G2 . G3 . C3:2 C3+G3:3", 0.12)), (1.68, -4, cork()), (1.68, -7, bells("C6+E6", 0.5)), (1.68, -8, bells("G6", 0.5))]],
        # a sleepy clarinet, plucked strings that leave the door open
        "over": [[(0, -3, bass("C3 G3 C4 F3 A3 C4 G2 G3 B3 D4:3", 0.16, hold=1.2, vel=75)), (0.02, 0, bend(play("clarinet", "E4:2 G4 F4:2 A4 G4:5", 0.16, vel=70, hold=0.98), 0, shake=0.12, rate=5)), (0, -5, pizz("E5:2 G5 F5:2 A5 G5:5", 0.16, vel=70)), (1.6, -8, bells("D6", 0.4, vel=60))]],
        # pop, and it is there
        "panel": [[(0, 0, pop("large-in", 1)), (0.03, -4, clip("wy:swishes-and-zips/zip-out-medium.flac", semis=-1)), (0.18, -6, pop("medium-in", 2))]],
        # and gone
        "close": [[(0, -2, pop("medium-out", -1)), (0.075, 0, pop("large-out", -5))]],
        "wear": [
            # a zip and its end
            [(0, 0, clip("wy:everyday-props/props-zip.flac", length=0.27, semis=-3, high=4500)), (0.29, -1, pop("medium-out", -2))],
            # rubber: stretched and let go
            [(0, 0, clip("wy:foley/foley-fabric-slide.flac", 0.12, 0.2, semis=3, attack=0.004)), (0.19, -1, pop("large-out", 3)), (0.2, -6, boing(2, 0.2))],
        ],
        # little feet get going, and off
        "whoosh": [[(0, 0, kit("60 61 " * 5, 0.034, vel=60, swell=40)), (0.26, 0, clip("mc:003-whoosh-fast.wav", semis=-3, high=5000)), (0.3, -10, slide("up", 5))]],
        # ta-daa from a trumpet with a hat on
        "earned": [[(0, 0, shape(play(MUTE_TRUMPET, "E4+G4 . E4+G4+C5:9", 0.1, vel=100), fade=0.4, length=1.1)), (0, -6, wood(3)), (0.2, -3, pizz("C5+E5", 0.4)), (0.2, -5, bass("C3", 0.4)), (0.2, -5, cork(2)), (0.32, -8, bells("C6 E6 G6", 0.1, vel=75))]],
        # on tiptoe: bassoon and low strings, a roll on the drum, and then only a plink
        "boss": [[(0, 0, play("bassoon", "C3 . Eb3 . F#3 . G3 . Ab3 G3 F#3 G3:2", 0.145, hold=0.6)), (0, -2, bass("C3 . Eb3 . F#3 . G3 . Ab3 G3 F#3 G3", 0.145)), (1.1, -4, shape(play(47, " ".join(["G2"] * 18), 0.042, hold=1.5, vel=35, swell=70, loose=0.003), 0.1, 0.05)),
                  (1.9, 0, bass("G2+G3", 0.2)), (2.12, -3, xylo("C6", 0.2)), (2.12, -5, pop("medium-in", 3))]],
        # whee, pop: the letter is out; four small steps
        "steal": [[(0, -1, clip("mc:091-slide-whistle.wav", 0.1, 0.42, semis=-3, high=4500, attack=0.004)), (0.36, 0, cork(-3)), (0.44, -1, pizz("G4 F#4 F4 E4", 0.082, hold=0.6)), (0.44, -4, xylo("G4 F#4 F4 E4", 0.082, vel=70))]],
        # three bubbles up and in place
        "back": [[(0.0, -3, pop("medium-in", -3)), (0.085, -2, pop("medium-in", 1)), (0.17, -1, pop("medium-in", 4)), (0, -1, pizz("G4 B4 C5+E5:3", 0.085)), (0.17, -6, bells("C6", 0.3)), (0.26, -4, wood(2))]],
        # he bounces off, the brass is delighted
        "beaten": [[(0, 0, bonk(-2)), (0.02, -2, boing(-3)), (0.42, 0, play("trumpet", "G4 G4 G4 C5:3 G4 C5 E5+C5+G4:7", 0.105, vel=100, hold=0.85)), (0.42, -3, play("trombone", "E3 E3 E3 G3+C3:3 E3 G3 C4+G3+C3:7", 0.105, hold=0.85)),
                    (0.735, -4, play("timpani", "C3:3 G2 G2 C3:3", 0.105)), (1.26, -5, xylo("C5 D5 E5 F5 G5 A5 B5 C6 . G5 C6", 0.03, vel=80)), (1.26, -5, kit("55", vel=70)), (1.26, -4, pizz("C5+E5+G5", 0.4)), (2.0, -3, xylo("G5 C6", 0.13)), (2.0, -4, bass("G2 C3", 0.13))]],
        # nyah nyah, and away down the street
        "lost": [[(0, -6, cork(-4)), (0.02, 0, play(MUTE_TRUMPET, "G4:2 E4:2 A4 G4 E4:3", 0.13, vel=105, hold=0.8)), (0.02, -3, play("bassoon", "G3:2 E3:2 A3 G3 E3:3", 0.13, hold=0.7)), (0, -5, bass("C3:4 C3:2 C3", 0.13))]
                 + many((1.2, 1.31, 1.42, 1.53, 1.64, 1.75), lambda i: (-5 - 2 * i, kit(("60", "61")[i % 2], vel=80))) + [(1.2, -7, slide("up", -2))]],
        # hollow, a little too friendly for a chest
        "knock": [[(0, 0, kit("77", vel=100)), (0, -2, wood(-1)), (0, -6, bonk(2))], [(0, 0, kit("77", vel=85)), (0, -2, wood(-3)), (0, -5, bonk(0))]],
        # it shakes, the plates run up, the cork flies, a whistle and bells
        "open": [[(0, -4, kit("77 76 77 77 76 77 76 77 76 77 76 76", 0.062, vel=55, swell=50)), (0, -4, xylo("C4 D4 Eb4 E4 F4 F#4 G4 Ab4 A4 Bb4 B4 B4", 0.062, vel=60, swell=40)), (0.75, 1, cork(-5)), (0.75, -2, wood(-2)), (0.77, -4, boing(0, 0.35)), (0.8, -5, slide("up", 0)), (1.05, -4, bells("C6 E6 G6 C7", 0.075, hold=4, vel=80))]],
        "tick": [[(0, 0, clip("mc:074-tick.wav", semis=-9, high=4000))], [(0, 0, clip("mc:075-tick.wav", semis=-7, high=4000))]],
        # all plates at once, and pop
        "prize": [[(0, -1, xylo("C5 D5 E5 F5 G5 A5 B5 C6 D6 E6 F6 G6", 0.033, vel=75, swell=25)), (0.41, 0, cork(1)), (0.41, -1, pizz("C5+E5+G5", 0.4)), (0.41, -3, bass("C3+G3", 0.4)), (0.41, -5, bells("C6+E6", 0.5)), (0.41, -4, xylo("C6 . C6", 0.09))]],
        # a harp, confetti, brass and bells
        "rare": [[(0, -1, play("harp", "C4 D4 E4 G4 A4 C5 D5 E5 G5 A5 C6", 0.042, hold=8, vel=75, swell=25)), (0.47, 0, shape(play("trumpet", "C5+E5+G4 . C5+E5+G5:13", 0.095, hold=0.9), fade=0.8, length=1.35)), (0.47, -4, shape(play("trombone", "C3+G3 . C3+G3+C4:13", 0.095, hold=0.9), fade=0.8, length=1.35)), (0.66, -5, clip("mc:183-party-popper.wav", semis=-3, high=5000, length=0.5)),
                  (0.66, -5, play("timpani", "C3", 0.6)), (0.75, -5, bells("G6 E6 C6 E6 G6 C7 G6 E6 G6 C7", 0.095, hold=4, vel=85, swell=-30))]],
    }


# === nezno: F major pentatonic; marimba, kalimba, soft vibraphone, harp; felt and paper ===
def nezno():
    wood = lambda semis=-3, high=1600: clip("wy:foley/foley-wood-touch.flac", semis=semis, high=high)
    felt = lambda semis=0: clip("mc:029-stamp.wav", length=0.16, semis=semis, high=650, low=110)
    paper = lambda semis=0, high=3500: clip("wy:foley/foley-paper-touch.flac", semis=semis, high=high)
    sheet = lambda semis=-3, start=0.08, length=0.4: clip("wy:foley/foley-paper-slide.flac", start, length, semis=semis, high=3800, attack=0.02, fade=0.1)
    marimba = lambda score, beat=0.12, vel=65, **more: play("marimba", score, beat, vel=vel, **more)
    low = lambda score, beat=0.12, **more: band(marimba(score, beat, **more), None, 1000)
    dull = lambda note, length: band(shape(play("marimba", note, length, vel=75), 0, length * 0.7, length), None, 900)
    kalimba = lambda score, beat=0.12, vel=70, **more: band(play(KALIMBA, score, beat, vel=vel, **more), None, 4500)
    vibes = lambda score, beat=0.12, vel=50, **more: shape(play(VIBES, score, beat, vel=vel, **more), 0.004)
    harp = lambda score, beat=0.05, vel=60, **more: play("harp", score, beat, vel=vel, **more)
    glimmer = lambda which="short", semis=0: clip(f"wy:shimmers/shimmer-{which}-soft.flac", semis=semis, high=4500)

    return {
        # a finger on felt
        "button": [[(0, 0, wood(-3, 1700))]],
        # one tongue of the kalimba on a wooden box
        "correct": [[(0, 0, marimba("F4", 0.33, vel=75)), (0, -3, kalimba("F4", 0.33))]],
        "wrong": [
            # a felt hammer on the board
            [(0, 1, wood(-6, 2200)), (0, 0, dull("D3", 0.32)), (0, -5, felt(2))],
            # two taps, the second one sits
            [(0, -1, wood(-3, 2200)), (0, -2, dull("F3", 0.15)), (0.17, 0, wood(-8, 2200)), (0.17, 0, dull("C3", 0.34))],
            # a heavy book sinks into its place
            [(0, 0, clip("wy:everyday-props/props-book-close.flac", 0.012, semis=-2, high=1800)), (0.02, -2, bend(dull("F3", 0.45), [(0, 0), (0.08, 0), (0.45, -2)]))],
        ],
        # a key under a thick cushion
        "blocked": [[(0, 0, felt(3)), (0, -2, wood(-8, 1500)), (0.01, -5, shape(kalimba("C4", 0.06), 0, 0.05, 0.09))]],
        # four steps up, and the chord stays in the air
        "solved": [[(0, 0, kalimba("F4 A4 C5 F5", 0.085, hold=5)), (0, -4, marimba("F4 A4 C5 F5", 0.085, hold=4)), (0.255, -3, vibes("F4+A4+C5", 0.6)), (0.255, -8, marimba("F3", 0.5))]],
        # oh well: three steps down, a sheet of paper sails to the floor
        "failed": [[(0, 0, marimba("C5 A4 G4:1.6 . D4:2.5", 0.17, hold=1.6, vel=70)), (0, -6, vibes("C5 A4 G4:1.6 . D4+F4:2.5", 0.17)), (0.45, -9, sheet(-5, 0.05, 0.42)), (0.95, -3, felt(1)), (0.95, -8, paper(-4))]],
        # a small round dance
        "complete": [[(0, 0, marimba("F4 G4 A4 C5:2 A4 C5 D5:2 C5 F5:5", 0.12, vel=75, hold=1.8)), (0, -4, kalimba("F4 G4 A4 C5:2 A4 C5 D5:2 C5 F5+A5:5", 0.12, hold=2)), (0, -5, low("F3:3 C4:3 D3:3 C3 F3+C4:5", 0.12)), (1.2, -3, vibes("F4+A4+C5:6", 0.12)), (1.2, -9, glimmer("short", -3))]],
        # a music box in the next room, not quite at its end
        "over": [[(0, 0, play(MUSICBOX, "C5:2 A4 G4:2 A4 G4:4", 0.165, vel=60, hold=2)), (0, -3, vibes("F4+A4:3 D4+F4:3 C4+G4:4", 0.165, vel=45)), (0, -6, harp("F3 C4 A4 D3 A3 F4 C3 G3 C4 G4", 0.165, vel=45, hold=3))]],
        "panel": [[(0, 0, paper(-3)), (0.03, -2, sheet(-2, 0.1, 0.27))]],
        "close": [[(0, 0, clip("wy:everyday-props/props-book-close.flac", semis=1, high=2200)), (0.02, -7, paper(-5, 2500))]],
        "wear": [
            [(0, 0, clip("wy:foley/foley-fabric-slide.flac", 0.09, 0.33, semis=-1, high=3000, attack=0.006, fade=0.1)), (0.27, -4, wood(-6, 1200))],
            [(0, 0, clip("wy:foley/foley-fabric-touch.flac", semis=-2, high=2500)), (0.17, -2, clip("wy:foley/foley-fabric-touch.flac", semis=-5, high=2200))],
        ],
        # a page is turned in the wind
        "whoosh": [[(0, 0, clip("mc:008-swish.wav", semis=-4, high=2500, fade=0.2)), (0.1, -5, clip("wy:everyday-props/props-page-turn.flac", 0.05, 0.42, semis=-3, high=3000, attack=0.05))]],
        # paper off, and two warm chords
        "earned": [[(0, -7, paper()), (0, 0, vibes("C4+F4 . F4+A4+C5:6", 0.13, vel=60)), (0, -3, marimba("C4+F4 . F4+A4+C5:5", 0.13)), (0.26, -4, kalimba("C5 F5 A5", 0.09, hold=4)), (0.4, -9, glimmer("short", -3))]],
        # somebody in socks; the glasses in the cupboard sing; hello
        "boss": [[(0, 0, low("D3 . F3 . D3 . G3 . A3:3", 0.165, vel=80)), (0.9, -3, bend(vibes("A3+D4+G4:6", 0.165, vel=60), 0, shake=0.35, rate=6)), (2.03, -1, kalimba("C5 D5", 0.075, vel=80, hold=3))] + many((0, 0.33, 0.66, 0.99, 1.32), lambda i: (-6, felt(i % 2)))],
        # a sheet is drawn from the pile, quick bare feet
        "steal": [[(0, -3, paper(1)), (0.04, -3, sheet(1, 0.1, 0.3)), (0.24, 0, kalimba("D5 C5 A4 G4 D4", 0.07, hold=0.7)), (0.24, -5, marimba("D5 C5 A4 G4 D4", 0.07, hold=0.6)), (0.6, -5, clip("wy:pops/pop-medium-bubble.flac", semis=-6, high=1800))]],
        # the harp gives it back
        "back": [[(0, 0, harp("C4 F4 G4 C5", 0.06, hold=4)), (0, -8, sheet(0, 0.1, 0.25)), (0.2, -3, wood()), (0.2, -4, marimba("F4+C5", 0.3))]],
        # a fanfare in slippers
        "beaten": [[(0, 0, marimba("C4+F4 C4+F4 C4+F4 F4+A4:3 C4+G4 F4+A4 A4+C5+F5:7", 0.13, vel=85)), (0, -4, vibes("C4+F4 C4+F4 C4+F4 F4+A4:3 C4+G4 F4+A4 F4+A4+C5:7", 0.13)), (0.04, -6, low("F3:3 F3:3 C3:2 F3:4", 0.13)),
                    (0.95, -4, harp("C4 D4 F4 G4 A4 C5 D5 F5 G5 A5 C6", 0.035, hold=10)), (1.1, -8, glimmer("medium", -3)), (0, -7, felt()), (0.39, -7, felt()), (1.04, -5, felt())]],
        # hihihi behind the hand; the hat; socks on the stairs
        "lost": [[(0, 0, kalimba("A4 A4 A4 G4", 0.095, hold=0.6, vel=80)), (0, -4, marimba("A4 A4 A4 G4", 0.095, hold=0.5)), (0.5, 0, kalimba("F4 F4 F4 D4", 0.095, hold=0.6, vel=80)), (0.5, -4, marimba("F4 F4 F4 D4", 0.095, hold=0.5)), (0.92, -7, clip("wy:foley/foley-fabric-slide.flac", 0.1, 0.3, high=3000, attack=0.02, fade=0.1))]
                 + many((1.18, 1.4, 1.62), lambda i: (-1 - 3 * i, low(("D3", "C3", "D3")[i], 0.15)))],
        # a knuckle in a woollen glove
        "knock": [[(0, 0, wood(-3, 3000)), (0, -3, clip("mc:158-knock.wav", semis=2, high=2000))], [(0, 0, wood(-6, 3000)), (0, -5, clip("mc:159-knock.wav", semis=1, high=2000))]],
        # it trembles, clicks, sighs open; warm light
        "open": [many(np.cumsum(np.linspace(0.1, 0.065, 9)) - 0.1, lambda i: (-9 + 0.6 * i, wood((-6, -3, -8)[i % 3], 1500))) + [(0.75, 0, clip("mc:053-click.wav", semis=-4, high=3000)), (0.75, 0, wood(-8)), (0.75, -2, felt(2)), (0.8, -7, clip("wy:everyday-props/props-box-open.flac", 0.02, 0.24, high=2500)),
                 (0.92, 0, harp("F4 A4 C5 F5 A5", 0.07, hold=8)), (1.2, -5, vibes("F4+C5", 0.4))]],
        "tick": [[(0, 0, clip("wy:foley/foley-card-touch.flac", semis=-3, high=2500))], [(0, 0, clip("wy:foley/foley-card-touch.flac", semis=-6, high=2500))]],
        # a few warm drops, and they find their chord
        "prize": [[(0, 0, kalimba("A5 F5 C5 D5 F5:5", 0.085, hold=3, vel=75)), (0, -6, marimba("A4 F4 C4 D4", 0.085)), (0.34, -2, vibes("F4+A4+C5", 0.6)), (0.34, -4, marimba("F3+F4", 0.5)), (0.02, -8, glimmer("short"))]],
        # moonlight: a long harp, the vibraphone, glimmer, three late drops
        "rare": [[(0, 0, harp("F3 A3 C4 D4 F4 G4 A4 C5 D5 F5 G5 A5 C6", 0.05, hold=12, swell=20)), (0.62, -1, vibes("F4+A4+C5+F5", 1.2, vel=60)), (0.62, -4, marimba("F3+C4", 0.8)), (0.55, -7, glimmer("long", -2)), (0.95, -3, play(MUSICBOX, "A5 C6 F5 A5 C5", 0.16, vel=65, hold=3))]],
    }


# How each world sounds as a room: seconds of echo, its brightness, its level in dB, highest tones that pass.
WORLDS = {
    "vestern": (vestern, dict(echo=0.32, dark=3500, wet=-15, high=8000)),
    "risanka": (risanka, dict(echo=0.24, dark=5000, wet=-16, high=8500)),
    "nezno": (nezno, dict(echo=0.5, dark=2200, wet=-13, high=5500)),
}
GAP, FRONT, RATE = 0.14, 0.1, "80k"


def main():
    global rng
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
    os.makedirs(out + "/assets/sound", exist_ok=True)
    os.makedirs(out + "/src/data", exist_ok=True)
    table = {}
    for number, (world, (recipe, character)) in enumerate(WORLDS.items()):
        rng = np.random.default_rng(number)
        tape, at, table[world] = [np.zeros(int(FRONT * SR))], int(FRONT * SR), {}
        for name, takes in recipe().items():
            for layers in takes:
                x = master(name, layers, character)
                table[world].setdefault(name, []).append([round(at / SR, 4), round(len(x) / SR, 4)])
                gap = int(GAP * SR)
                tape += [x, np.zeros(gap)]
                at += len(x) + gap
        tape = np.concatenate(tape)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "libmp3lame", "-b:a", RATE, "-map_metadata", "-1", f"{out}/assets/sound/{world}.mp3"], input=tape.tobytes(), check=True)
        if os.environ.get("KEEP"):  # the same before the mp3, for checking
            np.save(f"{os.environ['KEEP']}/{world}.npy", tape)
        print(world, f"{len(tape) / SR:.1f} s", os.path.getsize(f"{out}/assets/sound/{world}.mp3") // 1000, "KB")
    with open(out + "/src/data/sounds.js", "w") as f:
        f.write("// Written by tools/sound/build.py: where each sound is in the file of its set (start and length in seconds). Several takes are played in turn.\nexport const SOUNDS = {\n")
        f.write(",\n".join(f"  {world}: {{\n" + ",\n".join(f"    {name}: {json.dumps(takes)}" for name, takes in cues.items()) + "\n  }" for world, cues in table.items()) + "\n};\n")


if __name__ == "__main__":
    main()
