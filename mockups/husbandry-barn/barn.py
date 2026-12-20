"""Mockup: Husbandry's backdrop as the inside of a barn, with pens of animals that move.

Run from the repo root: python3 mockups/husbandry-barn/barn.py
Writes, next to this file:
  scene.png       the still scene at noon
  phases.png      dawn 07:00, day 12:00, dusk 18:30, night 23:30
  barn.webp       a whole day in 24 s (12 fps)
"""

import math
import os
import random
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "Tools", "ArtGen"))
from art.core import hexc  # noqa: E402
from art.backdrop_kit import W, H, mix, finish, planks  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))
FPS, FRAMES = 12, 288  # 24 s: a whole day; small motions loop every 4 s, the cat's round trip takes the day
START_HOUR = 12
FLOOR = 134  # where the animals' hooves stand
RAIL = (123, 129)  # the two front rails of the pens


def glow(img, cx, cy, rgb, scale=1.0, strength=70):
    """A soft round light with a smooth falloff (the kit's stacked discs show hard rings when this large)."""
    r = max(2, int(40 * scale))
    g = Image.radial_gradient("L").resize((2 * r, 2 * r), Image.BILINEAR)
    a = g.point(lambda v: int(strength * max(0.0, 1 - v / 181) ** 2))  # 181: the gradient's value at radius r
    layer = Image.new("RGBA", (2 * r, 2 * r), rgb + (0,))
    layer.putalpha(a)
    img.alpha_composite(layer, (cx - r, cy - r)) if 0 <= cx - r and cx + r <= img.width and 0 <= cy - r and cy + r <= img.height \
        else _paste_clipped(img, layer, cx - r, cy - r)


def _paste_clipped(img, layer, x, y):
    full = Image.new("RGBA", img.size, (0, 0, 0, 0))
    full.paste(layer, (x, y))
    img.alpha_composite(full)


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
    # a shelf across the top of the doorway, on two brackets, with a few jars and a coil of twine
    d.rectangle([184, 40, 248, 42], fill=c("#6a4428"))
    d.line([184, 40, 248, 40], fill=c("#9a6a3a"))
    d.line([184, 43, 248, 43], fill=c("#22160c"))
    for bx in (188, 242):
        d.polygon([(bx, 43), (bx + 2, 43), (bx + 2, 49)], fill=c("#4a2c18"))
    for jx, jc in ((200, "#6a8a7a"), (206, "#8a6a4a"), (232, "#7a7a8a")):
        d.rectangle([jx, 35, jx + 3, 39], fill=c(jc))
        d.point((jx + 1, 34), fill=c("#3a2a1a"))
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
    for bx, by in ((4, 44), (26, 44), (48, 44), (14, 32), (36, 32)):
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
    # crocks and jugs on the loft: a big clay crock with a lid, a jug with a handle, a small dark pot
    d.rectangle([337, 52, 347, 61], fill=c("#9a5a34"))  # crock
    d.rectangle([336, 54, 348, 59], fill=c("#9a5a34"))
    d.line([337, 52, 347, 52], fill=c("#b8744a"))
    d.line([338, 56, 346, 56], fill=c("#6a3a20"))
    d.rectangle([339, 50, 345, 51], fill=c("#6a4428"))  # wooden lid
    d.point((342, 49), fill=c("#6a4428"))
    d.polygon([(351, 61), (350, 56), (352, 53), (352, 50), (356, 50), (356, 53), (358, 56), (357, 61)], fill=c("#c8a070"))  # jug
    d.line([351, 59, 357, 59], fill=c("#8a6a44"))
    d.line([351, 50, 357, 50], fill=c("#8a6a44"))
    d.arc([356, 51, 361, 57], 270, 90, fill=c("#a8805a"))  # handle
    d.ellipse([360, 56, 366, 62], fill=c("#4a3a30"))  # small pot
    d.line([361, 56, 365, 56], fill=c("#6a5a4a"))
    # tools on the wall
    d.line([150, 70, 150, 104], fill=c("#8a6a40"))  # pitchfork
    for k in (147, 150, 153):
        d.line([k, 64, k, 70], fill=c("#9a9aa0"))
    d.line([147, 70, 153, 70], fill=c("#9a9aa0"))
    d.line([160, 72, 160, 104], fill=c("#8a6a40"))  # rake
    d.line([156, 72, 164, 72], fill=c("#9a9aa0"))
    d.rectangle([284, 72, 286, 74], fill=c("#3a2414"))  # peg
    for k, (w_, h_) in enumerate(((12, 18), (11, 17), (10, 16))):  # a coil of rope hung on it: loose oval loops
        x0 = 285 - w_ // 2 + k - 1
        d.arc([x0, 73, x0 + w_, 73 + h_], 0, 360, fill=c(["#7a5a34", "#8a6a40", "#6a4a2c"][k]))
    d.line([288, 86, 289, 95], fill=c("#7a5a34"))  # the loose end
    d.arc([254, 72, 268, 86], 200, 340, fill=c("#9a9aa0"), width=2)  # horseshoe
    # floor: packed earth, straw scattered
    d.rectangle([0, FLOOR - 6, W, H], fill=c("#4a3420"))
    for _ in range(420):
        x, y = rng.randrange(W), rng.randrange(FLOOR - 6, H)
        col = rng.choice(["#8a7030", "#7a6028", "#a8883a", "#5a3e24"])
        d.line([x, y, x + rng.randint(1, 3), y + rng.randint(-1, 1)], fill=c(col))
    # the path carries on inside: packed earth down the aisle, worn clear of straw
    d.polygon([(196, FLOOR - 6), (236, FLOOR - 6), (246, H), (186, H)], fill=c("#4e3a22"))
    for _ in range(25):
        x, y = rng.randint(190, 242), rng.randint(FLOOR - 5, H - 1)
        d.point((x, y), fill=c(rng.choice(["#5e4630", "#3e2c18", "#8a7030"])))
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
    """A hen with a proper neck: on the roost (walk None) she sits and looks about; walkers wander a few px and peck."""
    a = (t + phase) % 1
    flip = False
    if walk:
        x = x + int(walk * math.sin(a * 2 * math.pi))
        flip = math.cos(a * 2 * math.pi) < 0
    peck = walk is not None and (a * 3) % 1 < 0.25
    turn = walk is None and (a * 2) % 1 > 0.8  # roosting hens glance the other way now and then
    body, dark = c(col), tuple(int(v * 0.72) for v in c(col)[:3]) + (255,)
    face_left = not (flip or turn)

    def X(dx):  # local coords face left; mirror for facing right
        return x + dx if face_left else x + 12 - dx

    def poly(pts, fill):
        d.polygon([(X(px), y + py) for px, py in pts], fill=fill)

    def rect(x0, y0, x1, y1, fill):
        d.rectangle([min(X(x0), X(x1)), y + y0, max(X(x0), X(x1)), y + y1], fill=fill)

    sit = 0 if walk is not None else 1
    poly([(10, -7 + sit), (13, -12 + sit), (14, -10 + sit), (13, -5 + sit)], dark)  # tail feathers
    d.ellipse([min(X(2), X(12)), y - 8 + sit, max(X(2), X(12)), y - 1 + sit], fill=body)  # body
    d.ellipse([min(X(5), X(10)), y - 6 + sit, max(X(5), X(10)), y - 3 + sit], fill=dark)  # wing
    if peck:
        poly([(2, -7), (5, -7), (3, -3), (0, -3)], body)  # neck reaching down
        rect(-2, -5, 1, -2, body)
        d.point((X(-3), y - 3), fill=c("#e8b030"))  # beak
        d.point((X(-1), y - 6), fill=c("#d83a2a"))  # comb
        d.point((X(0), y - 6), fill=c("#d83a2a"))
        d.point((X(-1), y - 4), fill=c("#1a1010"))
    else:
        poly([(2, -6 + sit), (5, -6 + sit), (4, -11 + sit), (1, -11 + sit)], body)  # neck
        rect(0, -13 + sit, 3, -10 + sit, body)  # head
        d.point((X(-1), y - 12 + sit), fill=c("#e8b030"))  # beak
        d.point((X(1), y - 12 + sit), fill=c("#1a1010"))  # eye
        for k in (0, 1, 2):
            d.point((X(k), y - 14 + sit), fill=c("#d83a2a"))  # comb
        d.point((X(1), y - 15 + sit), fill=c("#d83a2a"))
        d.point((X(0), y - 9 + sit), fill=c("#d83a2a"))  # wattle
    if walk is not None:
        step = int(a * 24) % 2
        d.line([X(5), y - 1, X(5), y + (0 if step else 1)], fill=c("#e8b030"))
        d.line([X(8), y - 1, X(8), y + (1 if step else 0)], fill=c("#e8b030"))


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


def shafts(t, w=(1, 0, 0, 0)):
    """Moonlight falling from the high windows and the door, gently breathing."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    rgb = tuple(int(v) for v in blend(w, [s_[0] for s_ in SHAFT]))
    b = (0.85 + 0.15 * math.sin(t * 2 * math.pi)) * sum(w[k] * SHAFT[k][1] for k in range(4))
    for wx0, lean in ((70, 26), (350, -26)):
        for k in range(6):
            a = int((14 - k * 2) * b)
            d.polygon([(wx0 + k, 40), (wx0 + 12 - k, 40), (wx0 + 12 - k + lean, FLOOR), (wx0 + k + lean, FLOOR)], fill=rgb + (a,))
    for k in range(5):
        a = int((12 - k * 2) * b)
        d.polygon([(196 + k * 2, FLOOR - 6), (236 - k * 2, FLOOR - 6), (250 - k, H), (182 + k, H)], fill=rgb + (a,))
    return layer


def lanterns(img, t, lit=1.0):
    for i, (lx, ly) in enumerate(((120, 31), (300, 31))):
        f = 0.9 + 0.1 * math.sin(t * 2 * math.pi * 3 + i * 2) + 0.05 * math.sin(t * 2 * math.pi * 7 + i)
        sway = math.sin((t + i * 0.3) * 2 * math.pi) * 1.4
        cx = int(round(lx + sway))
        if lit > 0.05:
            layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
            glow(layer, cx, ly + 16, (255, 180, 80), 1.6 * f)
            layer.putalpha(layer.getchannel("A").point(lambda v: int(v * lit)))
            img.alpha_composite(layer)
        d = ImageDraw.Draw(img)
        d.line([lx, ly, cx, ly + 10], fill=c("#2a2a2a"))
        d.rectangle([cx - 3, ly + 10, cx + 3, ly + 20], fill=c("#3a3028"))
        d.rectangle([cx - 2, ly + 12, cx + 2, ly + 18], fill=mix(c("#4a3a28"), mix(c("#c88a30"), c("#ffe09a"), min(1, max(0, (f - 0.8) / 0.3))), lit))
        d.line([cx - 4, ly + 10, cx + 4, ly + 10], fill=c("#5a4a38"))


def swallow(d, t):
    """A swallow darts across under the rafters once a loop."""
    p = (t * 1.0 - 0.15) % 1
    if p > 0.45:
        return
    q = p / 0.45
    x = int(-10 + (W + 20) * q)
    y = int(16 + 6 * math.sin(q * math.pi * 3))
    flap = int(t * 48) % 2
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


CAT_PATH = [  # (until, kind, from, to): points are (x, y) of the cat's feet; times in its 24 s loop (one game day here)
    (0.20, "rest", (372, 62), (372, 62)),  # lying on the right loft
    (0.26, "walk", (372, 62), (336, 62)),
    (0.29, "jump", (336, 62), (246, 40)),
    (0.36, "walk", (246, 40), (190, 40)),
    (0.39, "jump", (190, 40), (106, 56)),
    (0.46, "look", (106, 56), (106, 56)),  # at the bowl on the left loft: looks around,
    (0.56, "eat", (106, 56), (106, 56)),   # eats some,
    (0.61, "look", (106, 56), (106, 56)),  # looks around again,
    (0.70, "lick", (106, 56), (106, 56)),  # licks a paw,
    (0.73, "jump", (106, 56), (190, 40)),  # then goes back
    (0.80, "walk", (190, 40), (246, 40)),
    (0.83, "jump", (246, 40), (336, 62)),
    (0.89, "walk", (336, 62), (372, 62)),
    (1.00, "rest", (372, 62), (372, 62)),
]
BOWL = (90, 56)  # left end of the cat's food bowl, on the left loft floor


def bowl(d):
    x, y = BOWL
    d.rectangle([x, y - 3, x + 8, y - 1], fill=c("#4a6a9a"))
    d.line([x - 1, y - 4, x + 9, y - 4], fill=c("#6a8aba"))
    d.line([x + 1, y, x + 7, y], fill=c("#2a3a5a"))
    for k in (1, 3, 5, 7):
        d.point((x + k, y - 5), fill=c("#8a5a30"))


def cat_head(d, hx, hy, col, eye, look=0, blink=False, side=0):
    """A round head with two ears; look shifts the eyes (-1 left, 1 right); side faces it in profile that way."""
    d.ellipse([hx - 3, hy - 3, hx + 3, hy + 3], fill=col)
    d.polygon([(hx - 3, hy - 2), (hx - 2, hy - 5), (hx, hy - 2)], fill=col)
    d.polygon([(hx, hy - 2), (hx + 2, hy - 5), (hx + 3, hy - 2)], fill=col)
    if blink:
        return
    if side:
        d.point((hx + 2 * side, hy), fill=eye)
    else:
        d.point((hx - 1 + look, hy), fill=eye)
        d.point((hx + 1 + look, hy), fill=eye)


def cat(d, tc, facing_hint=None):
    """The barn cat: rests on the right loft, walks to its edge, jumps up to the shelf over the door, crosses it and
    drops to the left loft where its bowl is. There it looks around, eats, looks around, licks a paw, then goes back
    the same way and lies down. tc is its own loop."""
    start = 0.0
    for until, kind, p0, p1 in CAT_PATH:
        if tc < until:
            break
        start = until
    q = (tc - start) / (until - start)
    secs = (tc - start) * 24  # seconds into this step
    col = c("#c0702c")  # a ginger cat, so it reads against the dark planks
    dark = c("#8a4a1c")
    eye = c("#2a3a10")
    if kind == "rest":
        x, y = p0
        breathe = int(secs * 1.2) % 2
        d.ellipse([x - 8, y - 5 - breathe, x + 6, y], fill=col)  # lying long, facing left
        for k in (-4, 0, 4):
            d.line([x + k, y - 4 - breathe, x + k, y - 2], fill=dark)  # stripes
        d.line([x + 6, y - 1, x + 10, y - 2], fill=col)  # tail curled round the back
        d.line([x + 10, y - 2, x + 10 + (1 if int(secs / 1.6) % 2 else 0), y - 5], fill=col)
        d.line([x - 10, y - 1, x - 7, y - 1], fill=col)  # front paws stretched out
        cat_head(d, x - 8, y - 6, col, eye, blink=(secs % 3.0) > 1.6)  # eyes half the time shut: dozing
        return
    if kind in ("look", "eat", "lick"):
        x, y = p0  # sitting by the bowl, side on, facing left towards it
        d.ellipse([x - 4, y - 9, x + 4, y], fill=col)
        d.line([x - 1, y - 7, x + 3, y - 7], fill=dark)
        d.line([x - 1, y - 4, x + 3, y - 4], fill=dark)
        sway = int(1.2 * math.sin(secs * 2.5))
        d.line([x + 3, y - 1, x + 8, y - 1], fill=col)  # tail along the floor, tip flicking
        d.line([x + 8, y - 1, x + 9, y - 3 + sway], fill=col)
        if kind == "look":
            look = int(round(math.sin(secs * 1.8) * 1.4))  # glances left and right
            cat_head(d, x - 1 + look, y - 12, col, eye, look=look, blink=(secs % 2.4) < 0.12)
        elif kind == "eat":
            bob = 1 if int(secs * 4) % 2 else 0
            d.line([x - 3, y - 7, x - 6, y - 5], fill=col)  # neck stretched down
            cat_head(d, x - 7, y - 5 + bob, col, eye, side=-1)
        else:  # lick: a front paw up to the mouth, head bobbing as it licks
            bob = 1 if int(secs * 5) % 2 else 0
            d.line([x - 3, y - 2, x - 4, y - 8], fill=col)
            d.point((x - 4, y - 9), fill=c("#e8a0a0"))
            cat_head(d, x - 2, y - 11 + bob, col, eye, side=-1)
        return
    (x0, y0), (x1, y1) = p0, p1
    s = -1 if x1 < x0 else 1  # facing
    if kind == "walk":
        x, y = x0 + (x1 - x0) * q, y0
        stretch, lift = 0, 0
    else:
        e = q * q * (3 - 2 * q) * 0.3 + q * 0.7
        x = x0 + (x1 - x0) * e
        peak = min(y0, y1) - 14
        y = (1 - q) ** 2 * y0 + 2 * (1 - q) * q * peak + q * q * y1
        stretch, lift = 3, 1
    x, y = int(round(x)), int(round(y))
    # body: a long low oval, stretched out mid-jump
    d.ellipse([x - 6 - stretch, y - 8, x + 5 + stretch, y - 3], fill=col)
    hx = x + (6 + stretch) * s
    d.ellipse([hx - 3, y - 11, hx + 3, y - 5], fill=col)
    d.polygon([(hx - 2, y - 10), (hx - 1 + s, y - 13), (hx, y - 10)], fill=col)
    d.polygon([(hx, y - 10), (hx + 1 + s, y - 13), (hx + 2, y - 10)], fill=col)
    d.point((hx + 2 * s, y - 9), fill=eye)
    tx = x - (6 + stretch) * s
    if kind == "walk":
        sway = math.sin(tc * 2 * math.pi * 28)
        d.line([tx, y - 6, tx - 3 * s, y - 11], fill=col)  # tail up as it walks
        d.line([tx - 3 * s, y - 11, tx - (2 + int(sway)) * s, y - 14], fill=col)
        st = int(tc * 24 * 8) % 2  # steps
        for lx, ph in ((x - 4, 0), (x - 1, 1), (x + 2, 0), (x + 4, 1)):
            d.line([lx, y - 4, lx + (s if (st + ph) % 2 else 0), y], fill=col)
    else:
        d.line([tx, y - 6, tx - 5 * s, y - 5], fill=col)  # tail out behind
        d.line([x + 3 * s, y - 4, x + 7 * s, y - 2], fill=col)  # forelegs reaching
        d.line([x - 3 * s, y - 4, x - 7 * s, y - 2 + lift], fill=col)  # hind legs pushing


# ------------------------------------------------------------------ day and night (as DayLight.cs: four looks blended)

NIGHT, DAWN, DAY, DUSK = range(4)
KEY_HOURS = [0, 4.5, 6, 8, 17, 18.75, 20.5, 24]
KEY_LOOKS = [NIGHT, NIGHT, DAWN, DAY, DAY, DUSK, NIGHT, NIGHT]
SKY = [["#0c1020", "#10152a", "#151b33", "#1b223c"], ["#3b3f78", "#7a5c92", "#d0848a", "#f2b27a"],
       ["#4f86c6", "#6a9fd6", "#8fbbe2", "#bcd8ec"], ["#2a2858", "#6b3a6e", "#c25a5a", "#f09050"]]
LAND = [(0.55, 0.6, 0.85), (0.95, 0.85, 0.9), (1.55, 1.6, 1.5), (1.0, 0.8, 0.75)]
INSIDE = [(0.78, 0.8, 1.0), (1.0, 0.9, 0.92), (1.22, 1.18, 1.08), (1.08, 0.9, 0.8)]  # the barn's light, multiplied in
SHAFT = [((150, 170, 220), 1.0), ((255, 190, 170), 1.3), ((255, 236, 180), 2.2), ((255, 170, 110), 1.6)]
LAMP = [1.0, 0.45, 0.0, 0.85]  # lanterns lit at dusk and through the night
STARS = [1.0, 0.15, 0.0, 0.1]


def look_at(hour):
    """Weights of the four looks at this hour."""
    for k in range(len(KEY_HOURS) - 1):
        if KEY_HOURS[k] <= hour <= KEY_HOURS[k + 1]:
            f = (hour - KEY_HOURS[k]) / (KEY_HOURS[k + 1] - KEY_HOURS[k])
            w = [0.0] * 4
            w[KEY_LOOKS[k]] += 1 - f
            w[KEY_LOOKS[k + 1]] += f
            return w
    return [1, 0, 0, 0]


def blend(w, vals):
    return tuple(sum(w[k] * vals[k][j] for k in range(4)) for j in range(len(vals[0])))


def blend_hex(w, cols):
    return tuple(int(sum(w[k] * hexc(cols[k])[j] for k in range(4))) for j in range(3)) + (255,)


DOOR = (196, 52, 236, FLOOR - 7)
WINDOWS = [(70, 39), (350, 39)]


def outside(img, hour, w):
    """The yard through the door and the sky in the high windows, at this hour."""
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = DOOR
    bands = [blend_hex(w, [SKY[k][b] for k in range(4)]) for b in range(4)]
    for y in range(y0, 104):
        f = (y - y0) / (104 - y0) * 3
        b = min(2, int(f))
        d.line([x0, y, x1, y], fill=mix(bands[b], bands[b + 1], f - b))
    r = random.Random(3)
    sa = sum(w[k] * STARS[k] for k in range(4))
    for _ in range(10):
        d.point((r.randint(x0, x1), r.randint(y0, 90)), fill=(230, 230, 210, int(220 * sa)))
    # sun by day, moon by night, each on an arc across the doorway
    for rise, span, col, rad in ((5.5, 14.0, "#fff0b0", 4), (19.0, 11.0, "#e8e4c8", 3)):
        p = ((hour - rise) % 24) / span
        if 0 <= p <= 1:
            cx = int(x0 + 4 + p * (x1 - x0 - 8))
            cy = int(104 - 46 * math.sin(p * math.pi))
            if rad == 4:
                glow(img, cx, cy, (255, 220, 150), 0.5)
                d = ImageDraw.Draw(img)
            d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=c(col))
    lk = blend(w, LAND)

    def lit(rgb):
        return tuple(min(255, int(v * lk[j])) for j, v in enumerate(rgb)) + (255,)

    # trees along the far edge of the yard: a pine, round trees, another pine
    for tx, kind, th in ((x0 + 3, "pine", 16), (x0 + 11, "round", 12), (x0 + 30, "round", 14), (x1 - 2, "pine", 13)):
        if kind == "pine":
            for k in range(4):
                ty = 104 - th + k * th // 5
                ww = (k + 2) * th // 10
                d.polygon([(tx, ty), (tx - ww, ty + th // 3), (tx + ww, ty + th // 3)], fill=lit((0x1e, 0x30, 0x22)))
        else:
            d.line([tx, 104 - th // 2, tx, 104], fill=lit((0x3a, 0x2a, 0x1a)))
            r = th // 3
            for ox, oy in ((-2, 0), (2, 0), (0, -2), (0, 1)):
                d.ellipse([tx + ox - r, 104 - th + r + oy - r, tx + ox + r, 104 - th + r + oy + r], fill=lit((0x24, 0x3a, 0x24)))
    for x in range(x0, x1 + 1):
        d.point((x, 104 + int(2 * math.sin(x / 5))), fill=lit((0x2a, 0x3a, 0x2a)))
    d.rectangle([x0, 106, x1, y1], fill=lit((0x2a, 0x3a, 0x2a)))
    # a dirt path from the door out across the yard, winding off towards the trees
    mid = (x0 + x1) // 2
    for y in range(105, y1 + 1):
        f = (y - 105) / (y1 - 105)
        half = 1 + f * 13
        cx = mid + 6 * (1 - f) * math.sin(f * 3)
        d.line([int(cx - half), y, int(cx + half), y], fill=lit((0x6a, 0x4e, 0x30)))
        if y % 3 == 0:
            d.point((int(cx - half * 0.4), y), fill=lit((0x5a, 0x40, 0x26)))
            d.point((int(cx + half * 0.5), y), fill=lit((0x7a, 0x5c, 0x3a)))
    for wx0, wy0 in WINDOWS:
        d.rectangle([wx0, wy0, wx0 + 11, wy0 + 10], fill=bands[1])
        d.line([wx0 + 6, wy0, wx0 + 6, wy0 + 10], fill=c("#2a1a10"))
        d.line([wx0, wy0 + 5, wx0 + 11, wy0 + 5], fill=c("#2a1a10"))


def light_inside(img, w):
    k = blend(w, INSIDE)
    r, g, b, a = img.split()
    r, g, b = (ch.point(lambda v, f=f: min(255, int(v * f))) for ch, f in zip((r, g, b), k))
    return Image.merge("RGBA", (r, g, b, a))


# ------------------------------------------------------------------ build

def frame(bg, fg, motes, i, hour=None):
    t, tc = (i % 48) / 48, (i % 288) / 288
    if hour is None:
        hour = (START_HOUR + 24 * i / FRAMES) % 24
    w = look_at(hour)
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
    bowl(d)
    cat(d, tc)
    img.alpha_composite(fg)
    img = light_inside(img, w)
    outside(img, hour, w)
    lanterns(img, t, sum(w[k] * LAMP[k] for k in range(4)))
    img.alpha_composite(shafts(t, w))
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
    frames = [frame(bg, fg, motes, i) for i in range(FRAMES)]
    frames[0].save(os.path.join(OUT, "scene.png"))
    phases = [frame(bg, fg, motes, 0, h) for h in (7, 12, 18.5, 23.5)]  # dawn, day, dusk, night
    sheet = Image.new("RGBA", (W * 2 + 4, H * 2 + 4), (0, 0, 0, 0))
    for k, f in enumerate(phases):
        sheet.paste(f, ((k % 2) * (W + 4), (k // 2) * (H + 4)))
    sheet.save(os.path.join(OUT, "phases.png"))
    ms = int(1000 / FPS)
    frames[0].save(os.path.join(OUT, "barn.webp"), save_all=True, append_images=frames[1:], duration=ms, loop=0, quality=90, method=4)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
