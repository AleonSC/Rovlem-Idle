"""Mockup: Husbandry's backdrop as the inside of a barn, with pens of animals that move.

Run from the repo root: python3 mockups/husbandry-barn/barn.py
Writes, next to this file:
  scene.png       the still scene (what Art/Backdrops/husbandry would become)
  barn.webp       the animated loop at full strength (4 s, 12 fps)
"""

import math
import os
import random
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "Tools", "ArtGen"))
from art.core import hexc  # noqa: E402
from art.backdrop_kit import W, H, mix, finish, glow, planks  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))
FPS, FRAMES = 12, 48
FLOOR = 134  # where the animals' hooves stand
RAIL = (123, 129)  # the two front rails of the pens


def c(h, a=255):
    return hexc(h, a)


# ------------------------------------------------------------------ the still barn (behind the animals)

def back(rng):
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([0, y, W, y], fill=mix(c("#120c08"), c("#3a2818"), min(1, y / 110)))
    # back wall: upright planks
    planks(d, 0, 30, W, FLOOR - 6, ["#3a2618", "#352214", "#3f2a19", "#312014"], rng, w=10)
    # the big double door at the back, open on a moonlit yard
    dx0, dx1, dy0 = 196, 236, 52
    for y in range(dy0, FLOOR - 6):
        d.line([dx0, y, dx1, y], fill=mix(c("#2c3558"), c("#4a5a6a"), (y - dy0) / (FLOOR - 6 - dy0)))
    d.ellipse([222, 58, 230, 66], fill=c("#e8e4c8"))
    for x in range(dx0, dx1 + 1):
        d.point((x, 104 + int(2 * math.sin(x / 5))), fill=c("#2a3a2a"))
    d.rectangle([dx0, 106, dx1, FLOOR - 6], fill=c("#2a3a2a"))
    d.rectangle([dx0 - 3, dy0 - 3, dx1 + 3, dy0 - 1], fill=c("#2a1a10"))
    for x in (dx0 - 3, dx1 + 1):
        d.rectangle([x, dy0, x + 2, FLOOR - 6], fill=c("#2a1a10"))
    # door leaves swung open against the wall, X-braced
    for lx in (dx0 - 22, dx1 + 4):
        d.rectangle([lx, dy0, lx + 18, FLOOR - 7], fill=c("#6a3a22"))
        d.rectangle([lx, dy0, lx + 18, FLOOR - 7], outline=c("#8a5030"))
        d.line([lx, dy0, lx + 18, FLOOR - 7], fill=c("#8a5030"), width=2)
        d.line([lx + 18, dy0, lx, FLOOR - 7], fill=c("#8a5030"), width=2)
    # high windows with moonlight
    for wx0 in (70, 350):
        d.rectangle([wx0 - 1, 38, wx0 + 12, 50], fill=c("#2a1a10"))
        d.rectangle([wx0, 39, wx0 + 11, 49], fill=c("#3a4a6a"))
        d.line([wx0 + 6, 39, wx0 + 6, 49], fill=c("#2a1a10"))
        d.line([wx0, 44, wx0 + 11, 44], fill=c("#2a1a10"))
    # roof: rafters and trusses fading up into the dark
    for x in range(-40, W + 40, 48):
        d.line([x, 0, x + 30, 30], fill=c("#2a1a10"), width=3)
        d.line([x + 60, 0, x + 30, 30], fill=c("#2a1a10"), width=3)
    d.rectangle([0, 26, W, 31], fill=c("#3a2414"))  # tie beam
    d.line([0, 26, W, 26], fill=c("#5a3a22"))
    # hayloft on the left: a floor on posts, bales, a ladder
    d.rectangle([0, 56, 120, 60], fill=c("#4a2c18"))
    d.line([0, 56, 120, 56], fill=c("#6a4428"))
    for bx, by in ((4, 44), (26, 44), (48, 44), (14, 32), (36, 32), (92, 46)):
        bale(d, bx, by)
    for k in range(4):
        d.line([100 + k, 61, 100 + k, FLOOR], fill=c("#3a2414"))  # post
    for y in range(64, FLOOR - 4, 7):
        d.line([126, y, 134, y], fill=c("#7a5232"))
    d.line([125, 54, 125, FLOOR - 4], fill=c("#6a4428"))
    d.line([135, 54, 135, FLOOR - 4], fill=c("#6a4428"))
    # hay loft on the right too, with sacks
    d.rectangle([330, 62, W, 66], fill=c("#4a2c18"))
    d.line([330, 62, W, 62], fill=c("#6a4428"))
    for bx in (386, 408):
        bale(d, bx, 50)
    for sx in (340, 352):
        d.ellipse([sx, 50, sx + 10, 62], fill=c("#a89070"))
        d.line([sx + 3, 51, sx + 7, 51], fill=c("#6a5640"))
    # tools on the wall
    d.line([150, 70, 150, 104], fill=c("#8a6a40"))  # pitchfork
    for k in (147, 150, 153):
        d.line([k, 64, k, 70], fill=c("#9a9aa0"))
    d.line([147, 70, 153, 70], fill=c("#9a9aa0"))
    d.line([160, 72, 160, 104], fill=c("#8a6a40"))  # rake
    d.line([156, 72, 164, 72], fill=c("#9a9aa0"))
    d.arc([276, 74, 294, 92], 0, 360, fill=c("#6a4a2c"), width=2)  # coiled rope
    d.arc([254, 72, 268, 86], 200, 340, fill=c("#9a9aa0"), width=2)  # horseshoe
    # floor: packed earth, straw scattered
    d.rectangle([0, FLOOR - 6, W, H], fill=c("#4a3420"))
    for _ in range(420):
        x, y = rng.randrange(W), rng.randrange(FLOOR - 6, H)
        col = rng.choice(["#8a7030", "#7a6028", "#a8883a", "#5a3e24"])
        d.line([x, y, x + rng.randint(1, 3), y + rng.randint(-1, 1)], fill=c(col))
    # pig pen mud
    d.ellipse([140, FLOOR - 6, 196, FLOOR + 4], fill=c("#3a2614"))
    d.ellipse([148, FLOOR - 4, 186, FLOOR + 2], fill=c("#2e1e10"))
    # pen back dividers (low walls between pens)
    for px in (100, 136, 192, 240, 322):
        d.rectangle([px, 108, px + 3, FLOOR], fill=c("#5a3a22"))
        d.point((px + 1, 108), fill=c("#8a6038"))
    # hay rack for the cows, a trough for the pigs, nest boxes for the hens
    d.rectangle([14, 96, 64, 100], fill=c("#5a3a22"))
    for k in range(16, 64, 4):
        d.line([k, 100, k + 2, 110], fill=c("#5a3a22"))
    for _ in range(80):
        x, y = rng.randint(16, 62), rng.randint(90, 100)
        d.point((x, y), fill=c(rng.choice(["#d8b860", "#b8963c"])))
    d.polygon([(150, 124), (180, 124), (177, 131), (153, 131)], fill=c("#6a4a2c"))
    d.line([152, 125, 178, 125], fill=c("#7a6a40"))
    for k in range(3):
        nx = 338 + k * 20
        d.rectangle([nx, 92, nx + 16, 104], fill=c("#5a3a22"))
        d.rectangle([nx + 2, 95, nx + 14, 104], fill=c("#22160c"))
        for _ in range(12):
            d.point((nx + rng.randint(2, 14), rng.randint(100, 104)), fill=c("#d8b860"))
    d.line([330, 112, 404, 112], fill=c("#7a5232"), width=2)  # roost pole
    return img


def bale(d, x, y):
    d.rectangle([x, y, x + 20, y + 12], fill=c("#c8a448"))
    d.rectangle([x, y, x + 20, y + 2], fill=c("#e0c060"))
    for k in (x + 5, x + 15):
        d.line([k, y, k, y + 12], fill=c("#8a6a28"))
    for k in range(x + 1, x + 20, 3):
        d.point((k, y + 7), fill=c("#a8883a"))


def front(rng):
    """The pens' front rails and posts, over the animals; straw in the foreground."""
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)
    for x0, x1 in ((0, 192), (240, W)):  # the aisle in the middle stays open
        for y in RAIL:
            d.rectangle([x0, y, x1, y + 2], fill=c("#7a5232"))
            d.line([x0, y, x1, y], fill=c("#a07040"))
            d.line([x0, y + 3, x1, y + 3], fill=c("#2a1a0c"))
        for x in range(x0, x1 + 1, 32):
            d.rectangle([x, 119, x + 3, FLOOR + 2], fill=c("#6a4428"))
            d.line([x, 119, x + 3, 119], fill=c("#a07040"))
    # gate in the sheep pen, with a hook
    d.line([292, 123, 316, 129], fill=c("#7a5232"), width=2)
    for _ in range(70):
        x, y = rng.randrange(W), rng.randrange(FLOOR + 2, H)
        d.line([x, y, x + rng.randint(2, 4), y - rng.randint(0, 2)], fill=c(rng.choice(["#a8883a", "#c8a448", "#7a5a24"])))
    return img


# ------------------------------------------------------------------ animals (pose depends on time t in [0, 1))

def legs(d, xs, top, col, step=0.0):
    for i, x in enumerate(xs):
        lift = 1 if step and (i % 2 == int(step * 2) % 2) else 0
        d.rectangle([x, top, x + 1, FLOOR - lift], fill=col)


def cow(d, x, t, phase, spots="#2a2422", body="#e0d8cc"):
    """Faces left, eating from the hay rack: head dips and lifts, tail swishes, ears flick."""
    a = (t + phase) % 1
    dip = int(2.5 + 2.5 * math.sin(a * 2 * math.pi * 2))
    bodyc = c(body)
    d.rectangle([x, 106, x + 28, 120], fill=bodyc)
    d.rectangle([x + 1, 105, x + 27, 105], fill=bodyc)
    d.ellipse([x + 6, 107, x + 14, 114], fill=c(spots))
    d.ellipse([x + 18, 110, x + 24, 117], fill=c(spots))
    d.rectangle([x + 20, 120, x + 24, 122], fill=c("#e8a8a0"))  # udder
    legs(d, [x + 2, x + 6, x + 22, x + 26], 120, c("#b8b0a4"))
    for lx in (x + 2, x + 6, x + 22, x + 26):
        d.point((lx, FLOOR), fill=c("#2a2422"))
    # head
    hy = 102 + dip
    d.rectangle([x - 8, hy, x + 1, hy + 9], fill=bodyc)
    d.rectangle([x - 9, hy + 6, x - 4, hy + 10], fill=c("#d8a898"))
    d.point((x - 5, hy + 3), fill=c("#1a1414"))
    ear = 1 if (a * 7) % 1 < 0.12 else 0
    d.line([x + 1, hy + 1, x + 4, hy - 1 - ear], fill=bodyc)
    d.line([x - 6, hy, x - 7, hy - 3], fill=c("#e8e0c8"))  # horn
    # tail swish
    sw = math.sin(a * 2 * math.pi * 3) * 4
    d.line([x + 28, 107, x + 30 + int(sw * 0.4), 114], fill=bodyc)
    d.line([x + 30 + int(sw * 0.4), 114, x + 30 + int(sw), 120], fill=bodyc)
    d.rectangle([x + 29 + int(sw), 119, x + 31 + int(sw), 122], fill=c(spots))


def pig(d, x, t, phase, flip=False, size=1.0, trot=False):
    a = (t + phase) % 1
    pink, dark = c("#e8a0a0"), c("#c87878")
    w, h = int(20 * size), int(11 * size)
    if trot:  # a piglet trotting back and forth in the pen
        span = 26
        p = a * 2 if a < 0.5 else 2 - a * 2
        x = int(x + span * (p * p * (3 - 2 * p)))
        flip = a >= 0.5
    y0 = FLOOR - 4 - h
    bob = 1 if trot and int(a * 24) % 2 else 0
    d.ellipse([x, y0 - bob, x + w, y0 + h - bob], fill=pink)
    d.ellipse([x + 3, y0 + h // 2 - bob, x + w - 3, y0 + h - bob], fill=dark)
    xs = [x + 3, x + 6, x + w - 7, x + w - 4]
    for i, lx in enumerate(xs):
        lift = 1 if trot and (i + int(a * 24)) % 2 else 0
        d.rectangle([lx, y0 + h - 2 - bob, lx + 1, FLOOR - lift], fill=dark)
    root = 0.0 if trot else max(0.0, math.sin(a * 2 * math.pi * 2))  # rooting in the trough/mud
    sn = int(root * 3)
    if not flip:
        hx = x - 4
        d.ellipse([hx, y0 + 1 + sn - bob, hx + 9, y0 + 9 + sn - bob], fill=pink)
        d.rectangle([hx - 2, y0 + 5 + sn - bob, hx + 1, y0 + 8 + sn - bob], fill=dark)
        d.point((hx + 3, y0 + 3 + sn - bob), fill=c("#1a1010"))
        d.polygon([(hx + 6, y0 + 1 + sn - bob), (hx + 9, y0 - 2 + sn - bob), (hx + 8, y0 + 3 + sn - bob)], fill=dark)
        tx = x + w
    else:
        hx = x + w - 5
        d.ellipse([hx, y0 + 1 + sn - bob, hx + 9, y0 + 9 + sn - bob], fill=pink)
        d.rectangle([hx + 8, y0 + 5 + sn - bob, hx + 11, y0 + 8 + sn - bob], fill=dark)
        d.point((hx + 6, y0 + 3 + sn - bob), fill=c("#1a1010"))
        d.polygon([(hx + 3, y0 + 1 + sn - bob), (hx, y0 - 2 + sn - bob), (hx + 1, y0 + 3 + sn - bob)], fill=dark)
        tx = x
    # curly tail, wiggling
    wig = int(1.5 * math.sin(a * 2 * math.pi * 6))
    s = 1 if not flip else -1
    d.point((tx + s, y0 + 2 - bob), fill=dark)
    d.point((tx + 2 * s, y0 + 1 + wig - bob), fill=dark)
    d.point((tx + 2 * s, y0 + 3 + wig - bob), fill=dark)


def sheep(d, x, t, phase, flip=False, black=False):
    """Chewing, the odd ear flick and a look round; the black one is the odd one out."""
    a = (t + phase) % 1
    wool, face = (c("#4a4448"), c("#1a1618")) if black else (c("#e8e2d6"), c("#2a2424"))
    y0 = 108
    for k, (ox, oy) in enumerate(((0, 2), (5, 0), (11, 0), (16, 2), (3, 6), (13, 6))):
        d.ellipse([x + ox, y0 + oy, x + ox + 8, y0 + oy + 8], fill=wool)
    for k in (2, 7, 14, 19):
        d.point((x + k, y0 + 3), fill=c("#ffffff", 80) if not black else c("#6a6468"))
    legs(d, [x + 4, x + 8, x + 15, x + 19], 121, face)
    look = math.sin(a * 2 * math.pi) > 0.85  # glances up now and then
    graze = not look and (a * 2) % 1 < 0.55
    hy = y0 + (8 if graze else 1)
    chew = int(a * 24) % 3 == 0
    if not flip:
        hx = x - 6
        d.ellipse([hx, hy, hx + 8, hy + 7 + (1 if chew else 0)], fill=face)
        d.line([hx + 6, hy + 1, hx + 9, hy - 1 if (a * 5) % 1 > 0.1 else hy + 2], fill=face)
        d.point((hx + 2, hy + 2), fill=c("#d8d0b0"))
    else:
        hx = x + 22
        d.ellipse([hx, hy, hx + 8, hy + 7 + (1 if chew else 0)], fill=face)
        d.line([hx + 2, hy + 1, hx - 1, hy - 1 if (a * 5) % 1 > 0.1 else hy + 2], fill=face)
        d.point((hx + 6, hy + 2), fill=c("#d8d0b0"))


def hen(d, x, y, t, phase, col="#c8743a", walk=0):
    """Pecks the straw (or sits the roost if walk is None); walkers wander a few px."""
    a = (t + phase) % 1
    if walk:
        x = x + int(walk * math.sin(a * 2 * math.pi))
        flip = math.cos(a * 2 * math.pi) < 0
    else:
        flip = False
    peck = walk is not None and (a * 3) % 1 < 0.25
    body = c(col)
    d.ellipse([x, y - 7, x + 9, y - 1], fill=body)
    d.polygon([(x + (9 if not flip else 0), y - 8), (x + (12 if not flip else -3), y - 11), (x + (9 if not flip else 0), y - 4)], fill=c(col))
    hx = x - 3 if not flip else x + 8
    hy = y - 11 + (5 if peck else 0)
    d.rectangle([hx, hy, hx + 3, hy + 3], fill=body)
    d.point((hx + 1, hy - 1), fill=c("#d83a2a"))
    d.point((hx + (-1 if not flip else 4), hy + 2), fill=c("#e8b030"))
    if walk is not None:
        d.line([x + 3, y - 1, x + 3, y + 1], fill=c("#e8b030"))
        d.line([x + 6, y - 1, x + 6, y + 1], fill=c("#e8b030"))


# ------------------------------------------------------------------ ambient bits

class Mote:
    def __init__(self, rng, x0, x1, y0, y1):
        self.x, self.y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        self.x0, self.x1, self.y0, self.y1 = x0, x1, y0, y1
        self.ph, self.amp = rng.random(), rng.uniform(1, 3)
        self.fall = rng.uniform(4, 12)  # px per loop

    def at(self, t):
        y = self.y0 + (self.y - self.y0 + self.fall * t) % (self.y1 - self.y0)
        x = self.x + self.amp * math.sin((t + self.ph) * 2 * math.pi)
        tw = 0.5 + 0.5 * math.sin((t * 2 + self.ph) * 2 * math.pi)
        return int(x), int(y), int(60 + 120 * tw)


def shafts(t):
    """Moonlight falling from the high windows and the door, gently breathing."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    b = 0.85 + 0.15 * math.sin(t * 2 * math.pi)
    for wx0, lean in ((70, 26), (350, -26)):
        for k in range(6):
            a = int((14 - k * 2) * b)
            d.polygon([(wx0 + k, 40), (wx0 + 12 - k, 40), (wx0 + 12 - k + lean, FLOOR), (wx0 + k + lean, FLOOR)], fill=(150, 170, 220, a))
    for k in range(5):
        a = int((12 - k * 2) * b)
        d.polygon([(196 + k * 2, FLOOR - 6), (236 - k * 2, FLOOR - 6), (250 - k, H), (182 + k, H)], fill=(140, 160, 210, a))
    return layer


def lanterns(img, t):
    for i, (lx, ly) in enumerate(((120, 31), (300, 31))):
        f = 0.9 + 0.1 * math.sin(t * 2 * math.pi * 3 + i * 2) + 0.05 * math.sin(t * 2 * math.pi * 7 + i)
        sway = math.sin((t + i * 0.3) * 2 * math.pi) * 1.4
        cx = int(round(lx + sway))
        glow(img, cx, ly + 16, (255, 180, 80), 1.6 * f)
        d = ImageDraw.Draw(img)
        d.line([lx, ly, cx, ly + 10], fill=c("#2a2a2a"))
        d.rectangle([cx - 3, ly + 10, cx + 3, ly + 20], fill=c("#3a3028"))
        d.rectangle([cx - 2, ly + 12, cx + 2, ly + 18], fill=mix(c("#c88a30"), c("#ffe09a"), min(1, max(0, (f - 0.8) / 0.3))))
        d.line([cx - 4, ly + 10, cx + 4, ly + 10], fill=c("#5a4a38"))


def swallow(d, t):
    """A swallow darts across under the rafters once a loop."""
    p = (t * 1.0 - 0.15) % 1
    if p > 0.45:
        return
    q = p / 0.45
    x = int(-10 + (W + 20) * q)
    y = int(16 + 6 * math.sin(q * math.pi * 3))
    flap = int(t * FRAMES) % 2
    col = c("#1a1a2a")
    d.point((x, y), fill=col)
    d.line([x - 3, y + (-2 if flap else 1), x, y], fill=col)
    d.line([x, y, x + 2, y + (-2 if flap else 1)], fill=col)
    d.line([x - 1, y, x - 5, y + 1], fill=col)  # forked tail


def hay_fall(d, t, rng_seed=7):
    """Wisps of hay drifting down off the loft edge."""
    r = random.Random(rng_seed)
    for k in range(5):
        ph = r.random()
        x0 = r.randint(20, 110)
        p = (t + ph) % 1
        if p > 0.7:
            continue
        q = p / 0.7
        x = x0 + int(4 * math.sin(q * 2 * math.pi * 1.5))
        y = 60 + int(q * (FLOOR - 66))
        col = c("#e0c060", int(255 * (1 - q * 0.6)))
        d.line([x, y, x + (1 if q * 6 % 2 < 1 else -1), y + 1], fill=col)


def cat(d, t):
    """A barn cat sitting on the right loft, its tail flicking."""
    x, y = 372, 62
    col = c("#2a2220")
    d.ellipse([x, y - 9, x + 8, y], fill=col)
    d.ellipse([x + 1, y - 14, x + 7, y - 8], fill=col)
    d.polygon([(x + 1, y - 13), (x + 2, y - 16), (x + 4, y - 13)], fill=col)
    d.polygon([(x + 4, y - 13), (x + 6, y - 16), (x + 7, y - 13)], fill=col)
    blink = (t * 3) % 1 < 0.05
    if not blink:
        d.point((x + 3, y - 11), fill=c("#c8e060"))
        d.point((x + 5, y - 11), fill=c("#c8e060"))
    tail = math.sin(t * 2 * math.pi * 2)
    d.line([x + 7, y - 2, x + 11, y + 2], fill=col)
    d.line([x + 11, y + 2, x + 12 + int(tail * 2), y + 7], fill=col)


# ------------------------------------------------------------------ build

def frame(bg, fg, motes, t):
    img = bg.copy()
    d = ImageDraw.Draw(img)
    # animals, back to front
    cow(d, 22, t, 0.0)
    cow(d, 62, t, 0.37, spots="#6a3a22", body="#c89060")
    pig(d, 166, t, 0.0, size=1.15)
    pig(d, 140, t, 0.2, size=0.65, trot=True)
    sheep(d, 252, t, 0.0)
    sheep(d, 278, t, 0.45, flip=True)
    sheep(d, 300, t, 0.7, black=True)
    for i, hx in enumerate((336, 352, 372, 390)):
        hen(d, hx, 112, t, i * 0.23, col=["#c8743a", "#e8e0d0", "#8a4a2a", "#c8743a"][i], walk=None)
    hen(d, 214, FLOOR + 6, t, 0.1, col="#e8e0d0", walk=6)  # one hen loose in the aisle
    hen(d, 360, FLOOR + 1, t, 0.6, walk=4)
    swallow(d, t)
    hay_fall(d, t)
    cat(d, t)
    img.alpha_composite(fg)
    lanterns(img, t)
    img.alpha_composite(shafts(t))
    d = ImageDraw.Draw(img)
    for m in motes:
        x, y, a = m.at(t)
        d.point((x, y), fill=(255, 236, 190, a))
    return finish(img)


def main():
    rng = random.Random(11)
    bg, fg = back(rng), front(rng)
    motes = [Mote(rng, 70, 120, 42, 132) for _ in range(14)] + [Mote(rng, 322, 380, 42, 132) for _ in range(14)] \
        + [Mote(rng, 190, 250, 60, 140) for _ in range(12)] + [Mote(rng, 90, 330, 30, 90) for _ in range(10)]
    frames = [frame(bg, fg, motes, i / FRAMES) for i in range(FRAMES)]
    frames[0].save(os.path.join(OUT, "scene.png"))
    ms = int(1000 / FPS)
    frames[0].save(os.path.join(OUT, "barn.webp"), save_all=True, append_images=frames[1:], duration=ms, loop=0, lossless=True)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
