"""The Trading Post's market stall (TradingPostPanel.cs, trading.uss; mockups/trading-post-rework), Art/Ui/stall_*, all shown at 3x.

What repeats is a tile (background-repeat): the awning, the wall's planks, posts, shelf boards, the counter, the beam and the chains.
What fits a text is 9-sliced: the crates, the signs, the paper price and the name tags. The awning and the pennant come in two
layers: grey cloth, which the page tints with the stall's skill, and over it what keeps its own colour (cream stripes, gold hem).
`python3 Tools/ArtGen/artgen.py stall` draws only these."""

import os
import random

import numpy as np
from PIL import Image

from . import living_booth
from .core import ART, hexc
from .signs import _grain

# Dark to light: the wall in the stall's shade, the boards in its light, the signs, the picked sign and crate.
WALL = ["#1d120b", "#2c1b12", "#36231a", "#3e291d", "#47301f"]
OAK = ["#4a2e1a", "#6d4528", "#80532f", "#935f38", "#a56f43", "#c98f59"]
DIM = ["#2a190e", "#432a18", "#4f321d", "#5b3b23", "#684529", "#805838"]
LIT = ["#5c3a20", "#85552f", "#99653a", "#ab7443", "#bd8650", "#e8b878"]
EDGE = "#1a0f08"
GOLD, GOLD_DK, CREAM = "#e8c860", "#a87c28", "#efe4cc"


class Px:
    """A small canvas: r fills a box with a colour (alpha 0..255 lays it over what's there)."""

    def __init__(self, w, h):
        self.w, self.h, self.img = w, h, Image.new("RGBA", (w, h))

    def r(self, x, y, w, h, col, a=255):
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        x, y = max(0, x), max(0, y)
        if x1 <= x or y1 <= y:
            return
        c = (hexc(col) if isinstance(col, str) else tuple(col))[:3] + (a,)
        part = Image.new("RGBA", (x1 - x, y1 - y), c)
        if a < 255:
            part = Image.alpha_composite(self.img.crop((x, y, x1, y1)), part)
        self.img.paste(part, (x, y))

    def corners(self):
        for x in (0, self.w - 1):
            for y in (0, self.h - 1):
                self.img.putpixel((x, y), (0, 0, 0, 0))

    def wood(self, x, y, w, h, ramp, seed, up=False):
        """A plank in ramp[1..4], grain along it (up: standing). It repeats along its grain."""
        g = _grain(h, w, seed).T if up else _grain(w, h, seed)
        for j in range(h):
            for i in range(w):
                v = g[j, i]
                self.r(x + i, y + j, 1, 1, ramp[1 if v < 0.16 else 2 if v < 0.5 else 3 if v < 0.86 else 4])


def mul(col, k):
    return tuple(int(max(0, min(255, round(v * k)))) for v in hexc(col)[:3])


def scallop(x, n=12):
    """How far the hem hangs down at column x of a stripe n wide."""
    f = (x % n + 0.5) / n
    return int(round(5 * max(0.0, 1 - (2 * f - 1) ** 2) ** 0.5))


def awning():
    """Two stripes, 24 wide: half a cream one, the dyed one, half a cream one, so a stripe hangs in the middle. A rail, the cloth, a seam,
    a scalloped hem, then the hem's shadow on the wall."""
    dye, top = Px(24, 32), Px(24, 32)
    for x in range(24):
        k = (x + 6) % 12
        f, sc, dyed = (k + 0.5) / 12, scallop(x + 6), 6 <= x < 18
        fold = 1 - 0.16 * abs(2 * f - 1)
        for y in range(3, 24 + sc):
            v = 1.0 if y < 14 else 0.90 if y < 21 else 0.56 if y == 21 else 0.80
            if y in (13, 20) and x % 2:  # a dithered step from light to shade
                v -= 0.06
            if dyed:
                dye.r(x, y, 1, 1, (int(round(250 * fold * v)),) * 3)
            else:
                top.r(x, y, 1, 1, mul(CREAM, fold * v * (1.05 if y < 6 else 1)))
        if dyed:
            top.r(x, 4, 1, 2, "#ffffff", 46)  # the sun on its shoulder
        top.r(x, 24 + sc, 1, 1, GOLD)
        top.r(x, 25 + sc, 1, 2, "#000000", 80)
    top.r(0, 0, 24, 3, "#8a5c34")
    top.r(0, 0, 24, 1, "#c89058")
    top.r(0, 2, 24, 1, "#6a4426")
    top.r(0, 3, 24, 1, "#1e1008", 115)
    return dye.img, top.img


def wall():
    """Eight standing planks, no two alike."""
    p, rnd = Px(120, 96), random.Random(4)
    for i in range(8):
        p.wood(i * 15, 0, 15, 96, WALL, 40 + i, up=True)
        shade = (0, 26, 8, 40, 0, 30, 12, 36)[i]
        if shade:
            p.r(i * 15, 0, 15, 96, "#0c0603", shade)
        p.r(i * 15, 0, 1, 96, "#150c07")
        p.r(i * 15 + 1, 0, 1, 96, "#5a3e2b", 150)
        for y in (rnd.randint(4, 40), rnd.randint(50, 90)):
            p.r(i * 15 + 7, y, 1, 1, "#120a06")  # a nail's head, sunk
            p.r(i * 15 + 7, y - 1, 1, 1, "#6b4c36")
    return p.img


def shelf():
    p = Px(76, 6)
    p.wood(0, 1, 76, 3, OAK, 5)
    p.r(0, 0, 76, 1, OAK[5])
    p.r(0, 4, 76, 1, "#4f311c")
    p.r(0, 5, 76, 1, "#0a0502", 130)
    return p.img


def post():
    p = Px(5, 46)
    p.wood(0, 0, 5, 46, OAK, 8, up=True)
    p.r(0, 0, 1, 46, "#b8804c")
    p.r(4, 0, 1, 46, "#432a18")
    return p.img


def counter():
    """Its board (6 high, with the shade under it), and the planks of its front."""
    top = Px(108, 6)
    top.wood(0, 1, 108, 4, LIT, 12)
    top.r(0, 0, 108, 1, LIT[5])
    top.r(0, 4, 108, 1, "#7a4d2b")
    top.r(0, 5, 108, 1, "#2a190e")
    front = Px(84, 20)
    for i in range(6):
        front.wood(i * 14, 0, 14, 20, OAK, 60 + i, up=True)
        if i % 3 == 1:
            front.r(i * 14, 0, 14, 20, "#1e1008", 40)
        front.r(i * 14, 0, 1, 20, "#3e2614")
        front.r(i * 14 + 1, 0, 1, 20, "#b8804c", 120)
    return top.img, front.img


def pennant():
    """A swallow of cloth over the counter's edge: grey to tint, then its gold hem and the guild's coin."""
    dye, trim = Px(31, 20), Px(31, 20)
    for x in range(31):
        foot = 10 + int((15 - abs(x - 15)) / 2.4)
        for y in range(foot):
            v = 0.62 if x in (0, 30) else 0.74 if y == 0 else 0.92 - 0.10 * (x % 6 == 5)
            dye.r(x, y, 1, 1, (int(250 * v),) * 3)
        trim.r(x, foot, 1, 1, GOLD)
        trim.r(x, foot - 2, 1, 1, GOLD_DK)
        trim.r(x, foot + 1, 1, 1, "#1e1008", 90)
    for y in range(-6, 7):
        q = int(round(max(0, 40 - y * y) ** 0.5))
        trim.r(15 - q, 7 + y, 2 * q + 1, 1, GOLD_DK)
        if abs(y) < 6:
            z = int(round(max(0, 28 - y * y) ** 0.5))
            trim.r(15 - z, 7 + y, 2 * z + 1, 1, "#f0cc64" if y < 2 else "#ddb24c")
    trim.r(14, 4, 3, 6, GOLD_DK)
    trim.r(14, 4, 1, 6, "#7a5418")
    trim.r(11, 3, 2, 2, "#fff0b0")
    return dye.img, trim.img


def crate(w, h, lit):
    """A crate's front: two slats between corner boards (5 px each side), nailed. The slats' middle repeats. The big one's meet between its
    two lines of text; the small one has one line, so its upper slat is the wider."""
    p, ramp = Px(w, h), LIT if lit else OAK
    p.r(0, 0, w, h, "#24150b")
    for i, (y, s) in enumerate(((1, 6), (8, 6)) if h > 14 else ((1, 8), (10, 3))):
        p.wood(5, y, w - 10, s, ramp, 20 + i)
        p.r(5, y, w - 10, 1, ramp[5])
        p.r(5, y + s - 1, w - 10, 1, ramp[1])
    for x in (1, w - 5):
        p.wood(x, 1, 4, h - 2, ramp, 24, up=True)
        p.r(x, 1, 1, h - 2, ramp[5])
        p.r(x + 3, 1, 1, h - 2, ramp[0])
        p.r(x, h - 2, 4, 1, ramp[1])
        for y in (3, h - 5):
            p.r(x + 1, y, 1, 1, "#f0dcae")
            p.r(x + 1, y + 1, 1, 1, ramp[0])
    return p.img


def price(w, h):
    """The price on paper: a hole for its string at the left of the big one."""
    p, rnd = Px(w, h), random.Random(9)
    p.r(0, 0, w, h, "#5b3b20")
    p.r(1, 1, w - 2, h - 2, "#ecd9ac")
    for _ in range(w * h // 14):
        p.r(rnd.randint(1, w - 3), rnd.randint(2, h - 3), 2, 1, rnd.choice(("#e3ce9c", "#f4e6c2")))
    p.r(1, 1, w - 2, 1, "#f8edcc")
    p.r(1, h - 2, w - 2, 1, "#cdb27c")
    if h > 9:
        p.r(3, 4, 2, 2, "#5b3b20")
        p.r(3, 6, 2, 1, "#fff6dc")
    p.corners()
    return p.img


def sign(lit):
    """A hanging board of two planks; the picked one is lit and gilt."""
    w, h, ramp = 48, 20, LIT if lit else DIM
    p = Px(w, h)
    p.r(0, 0, w, h, EDGE)
    p.wood(1, 1, w - 2, 9, ramp, 31)
    p.wood(1, 11, w - 2, 8, ramp, 32)
    p.r(1, 1, w - 2, 1, ramp[5])
    p.r(1, 10, w - 2, 1, ramp[0])
    p.r(1, 11, w - 2, 1, ramp[4])
    if lit:
        for x, y, a, b, c in ((0, 0, w, 1, "#f3cd75"), (0, h - 1, w, 1, "#c4953f"), (0, 0, 1, h, "#f3cd75"), (w - 1, 0, 1, h, "#d9ad55")):
            p.r(x, y, a, b, c)
        p.r(1, h - 2, w - 2, 1, ramp[1])
    p.corners()
    return p.img


def beam():
    p = Px(38, 3)
    p.wood(0, 0, 38, 3, OAK, 3)
    p.r(0, 0, 38, 1, "#c08a54")
    p.r(0, 2, 38, 1, "#3e2616")
    return p.img


def chain():
    p = Px(2, 4)
    for y in range(4):
        p.r(0 if y < 2 else 1, y, 1, 1, GOLD_DK if y % 2 else "#e0be70")
    return p.img


def lantern():
    p = Px(9, 16)
    for x, y, w, h, c in ((4, 0, 1, 4, "#c89a48"), (2, 4, 5, 1, "#8a6428"), (1, 5, 7, 1, "#c89a48"), (1, 6, 7, 8, "#4a3216"), (2, 6, 5, 8, "#ffd86a"),
                          (3, 7, 3, 6, "#fff3b8"), (4, 8, 1, 4, "#ffffff"), (2, 13, 5, 1, "#e8a43c"), (0, 14, 9, 1, "#c89a48"), (1, 15, 7, 1, "#6e4c20")):
        p.r(x, y, w, h, c)
    return p.img


def glow():
    """Round light, fading to nothing: white, so the page tints it."""
    n = 128
    y, x = np.mgrid[0:n, 0:n]
    d = np.clip(1 - np.hypot(x - n / 2 + 0.5, y - n / 2 + 0.5) / (n / 2), 0, 1)
    a = (d * d * (3 - 2 * d) * 255).round().astype(np.uint8)
    return Image.fromarray(np.dstack([np.full((n, n, 3), 255, np.uint8), a]), "RGBA")


def tag(paper, edge, rim=None):
    """A name tag: a paper card with its corners cut, its shadow in the last row. Ends 9, the middle stretches (the Shop rework's)."""
    w, h, rnd = 44, 17, random.Random(3)
    im, ph = Image.new("RGBA", (w, h)), h - 1

    def inside(x, y, m=0):
        x, y, a, b = x - m, y - m, w - 1 - 2 * m, ph - 1 - 2 * m
        cut = 2 if y < 8 else 1
        return 0 <= x <= a and 0 <= y <= b and x + y >= cut and a - x + y >= cut and x + b - y >= 1 and a - x + b - y >= 1
    for y in range(h):
        for x in range(w):
            if inside(x, y):
                if not inside(x, y, 1):
                    col = hexc(edge)[:3]
                elif rim and not inside(x, y, 2):
                    col = hexc(rim)[:3]
                else:
                    col = mul(paper, 1.03 - 0.05 * rnd.random() - 0.10 * (y / h) ** 2)
                im.putpixel((x, y), tuple(col) + (255,))
            elif inside(x, y - 1):
                im.putpixel((x, y), (12, 7, 4, 150))
    return im


def pin():
    """The brass pin and thread a name tag hangs by."""
    im = Image.new("RGBA", (5, 5))
    for (x, y), c in {(1, 0): "#fff0c0", (2, 0): "#f0c860", (3, 0): "#a87a2a", (1, 1): "#f0c860", (2, 1): "#d8a840", (3, 1): "#8a5e1c",
                      (2, 2): "#7a5418", (2, 3): "#5a3c14", (2, 4): "#5a3c14"}.items():
        im.putpixel((x, y), hexc(c))
    return im


def pieces():
    dye, cloth = awning()
    top, front = counter()
    flag, trim = pennant()
    return {
        "awning_dye": dye, "awning": cloth, "wall": wall(), "shelf": shelf(), "post": post(), "counter": top, "counter_front": front,
        "pennant_dye": flag, "pennant": trim, "crate": crate(58, 16, False), "crate_on": crate(58, 16, True),
        "crate_small": crate(46, 14, False), "crate_small_on": crate(46, 14, True), "price": price(26, 11), "price_small": price(16, 8),
        "sign": sign(False), "sign_on": sign(True), "beam": beam(), "chain": chain(), "lantern": lantern(), "glow": glow(),
        "tag": tag("#f1e3bf", "#8a6236"), "tag_on": tag("#fff6d8", "#7a4c10", "#ffce4c"), "pin": pin()}


def lip():
    """The shadow the merchant's counter casts on its front (living_booth.py fronts), 12 px down."""
    im = Image.new("RGBA", (1, 12))
    for y in range(12):
        im.putpixel((0, y), (0, 0, 0, 153 - 13 * y))
    return im


def stall(d=None):
    made = pieces()
    made["lip"] = lip()
    made.update(("front_" + look, img) for look, img in living_booth.fronts().items())
    for name, img in made.items():
        img.save(os.path.join(d or os.path.join(ART, "Ui"), "stall_%s.png" % name))
