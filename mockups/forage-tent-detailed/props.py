"""What stands and hangs in the forager's tent (tent.py), one sprite (S) each, shaded in ramps and lit from the right;
tent.py mirrors those right of the door, so every prop is lit from the sunset."""

import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from kit import c, ramp

WICKER = ramp("3a2218 5e3a20 88582c b07e40 d4a85e f0d492")
WOOD = ramp("24140f 40241a 623a26 865636 ac7848 d2a26c")
STRAW = ramp("5a4022 86662e b28e44 d6b464 f0d890 fff0bc")
GREEN = ramp("1c3420 2c5028 447436 68984a 98bc64 c8dc90")
SAGE = ramp("2c3c34 465c4a 648068 8ca488 b4c8a8 dce8cc")
LINEN = ramp("6c5848 988068 c0a888 dcc8a4 f0e4c8 fffaec")
BRASS = ramp("3c2418 6c4418 a87028 dca040 ffe08c fff6d0")
BERRY = ramp("4c1024 7c1830 b02840 dc4a54 f88c80")
PLUM = ramp("2c1a4c 4a2c74 6e48a4 9870cc c8a8f0")
SUN = ramp("8c3414 c0541c e88424 f8b03c ffd868 fff4b0")
CAP = ramp("5c1c14 8c2c1c b8402a d8603c f49468")
GCAP = ramp("16306c 2450ac 3484dc 5cbcf8 a0ecff e4ffff")
FLAXB = ramp("3454a8 5078d8 7ca4f8 b8d4ff")
SILVER = ramp("485468 70809a 9cb0c8 c8d8e8 f4faff")


class S:
    """A sprite: colour with alpha, and how much of its own light each pixel has."""

    def __init__(self, w, h, im=None, em=None):
        self.w, self.h = int(w), int(h)
        self.im, self.em = im or Image.new("RGBA", (self.w, self.h)), em or Image.new("L", (self.w, self.h))
        self.d, self.e = ImageDraw.Draw(self.im), ImageDraw.Draw(self.em)

    def _do(self, fn, a, col, em, *r):
        getattr(self.d, fn)(a, *r, fill=c(col) + (255,))
        getattr(self.e, fn)(a, *r, fill=int(em * 255))

    def px(self, x, y, col, em=0): self._do("point", (math.floor(x), math.floor(y)), col, em)
    def line(self, x0, y0, x1, y1, col, em=0): self._do("line", (float(x0), float(y0), float(x1), float(y1)), col, em)
    def poly(self, pts, col, em=0): self._do("polygon", [(float(x), float(y)) for x, y in pts], col, em)

    def rect(self, x0, y0, x1, y1, col, em=0):
        if x1 >= x0 and y1 >= y0:
            self._do("rectangle", (int(x0), int(y0), int(x1), int(y1)), col, em)

    def ell(self, x0, y0, x1, y1, col, em=0):
        if x1 >= x0 and y1 >= y0:
            self._do("ellipse", (float(x0), float(y0), float(x1), float(y1)), col, em)

    def stamp(self, o, x, y):
        a = o.im.getchannel("A")
        self.im.paste(o.im, (int(x), int(y)), a)
        self.em.paste(o.em, (int(x), int(y)), a)

    def flip(self):
        return S(self.w, self.h, self.im.transpose(Image.FLIP_LEFT_RIGHT), self.em.transpose(Image.FLIP_LEFT_RIGHT))

    def rim(self, col, dx, dy, k):
        """The edges with open air towards (dx, dy) take the light's colour."""
        a = np.asarray(self.im).astype(np.float64).copy()
        s = np.pad(a[..., 3] > 0, 4)
        e = s.copy()
        for n in (1, 2, 4):
            e &= ~np.roll(np.roll(s, -dy * n, 0), -dx * n, 1)
        e = e[4:-4, 4:-4]
        a[e, :3] += (np.array(c(col), np.float64) - a[e, :3]) * k
        return S(self.w, self.h, Image.fromarray(a.astype(np.uint8), "RGBA"), self.em)


def shade(r, v):
    return r[max(0, min(len(r) - 1, int(v * len(r))))]


def ball(s, x, y, r, rm, em=0, ry=None):
    ry = ry or r
    for j in range(-math.ceil(ry), math.ceil(ry) + 1):
        for i in range(-math.ceil(r), math.ceil(r) + 1):
            q = (i / (r + .3)) ** 2 + (j / (ry + .3)) ** 2
            if q <= 1:
                s.px(x + i, y + j, shade(rm, .30 + .31 * i / r - .40 * j / ry + .30 * math.sqrt(1 - q)), em)
    if r >= 2:
        s.px(x + r * .35, y - ry * .5, rm[-1], em)


def lathe(s, x, y, hws, rm, tex=None, base=.12):
    """A turned shape: half widths per row from y down."""
    for i, hw in enumerate(hws):
        for j in range(-int(hw), int(hw) + 1):
            u = max(-1, min(1, j / (hw + .4)))
            v = base + .62 * math.sqrt(1 - u * u) + .24 * u
            s.px(x + j, y + i, shade(rm, v + (tex(u, i) if tex else 0)))


def leaf(s, x, y, dx, dy, rm, n=4, em=0):
    for i in range(n):
        k = i / max(1, n - 1)
        s.px(x + dx * k, y + dy * k, rm[3], em)
        if 0 < i < n - 1:
            s.px(x + dx * k, y + dy * k - 1, rm[4], em)
            s.px(x + dx * k, y + dy * k + 1, rm[1], em)


def plank(s, x0, y0, x1, y1, seed=0, rm=WOOD, k=2):
    """A board: a lit top edge, grain, a dark foot."""
    rng = random.Random(seed)
    s.rect(x0, y0, x1, y1, rm[k])
    for y in range(int(y0), int(y1) + 1):
        x = x0 + rng.randint(0, 6)
        while x < x1:
            n = rng.randint(3, 12)
            s.line(x, y, min(x1, x + n), y, rm[max(0, k + rng.choice((-1, 0, 0, 1)))])
            x += n + rng.randint(1, 7)
    s.line(x0, y0, x1, y0, rm[min(5, k + 2)])
    if y1 > y0 + 1:
        s.line(x0, y1, x1, y1, rm[max(0, k - 2)])


def post(s, x0, y0, x1, y1, rm=WOOD, k=2, seed=0):
    """An upright: rounded, darker away from the light, with grain and a knot or two."""
    rng = random.Random("post%s" % seed)
    n = max(1, x1 - x0)
    for x in range(int(x0), int(x1) + 1):
        q = (x - x0) / n
        for y in range(int(y0), int(y1) + 1):
            v = k - 1.2 + q * 2.6 + .55 * math.sin(x * 2.3 + .9 * math.sin(y * .11 + seed)) - (.9 if math.sin(x * 5.1 + y * .07 + seed) > .93 else 0)
            s.px(x, y, rm[max(0, min(5, int(v + .5)))])
    if n > 3:
        for _ in range(int((y1 - y0) / 34)):
            x, y = rng.randint(x0 + 2, x1 - 1), rng.randint(int(y0) + 14, int(y1) - 6)
            s.ell(x - 1, y - 1, x + 1, y + 2, rm[max(0, k - 1)])
            s.px(x, y, rm[0])


# ------------------------------------------------------------------ the finds and their baskets

def berries(s, x, y, w, rng):
    for i, j, a, b in ((-15, 1, -5, 0), (15, 1, 5, 0), (-9, -5, -4, -3), (8, -7, 5, -3), (0, -11, 3, -4)):
        leaf(s, x + i, y + j, a, b, GREEN, 6)
    for row, (n, dy) in enumerate(((3, -11), (5, -8), (7, -4), (8, 0))):  # a heap, the front ones last
        for k in range(n):
            u = (k - (n - 1) / 2) * 4.3 + rng.uniform(-.7, .7)
            ball(s, x + u, y + dy + rng.uniform(-.8, .8) + abs(u) * .06, 2.6, PLUM if rng.random() < .16 else BERRY)
    for i, j in ((-11, -2), (6, -5)):
        leaf(s, x + i, y + j, 4, -2, GREEN, 5)


def sunfruit(s, x, y, w, rng):
    """Five round golden ones, blushed red on the shaded cheek, each with its stalk and leaf (as the item's sprite)."""
    for i, j, a, b in ((-15, 0, -4, -3), (15, 0, 4, -3)):
        leaf(s, x + i, y + j, a, b, GREEN, 6)
    for i, j, r in ((-6, -8, 6), (7, -8, 6), (-12, -1, 5.6), (12, -1, 5.6), (0, -1, 6.2)):
        s.ell(x + i - r - 1, y + j - r - 1, x + i + r + 1, y + j + r + 1, "#5c2414")
        for v in range(-7, 8):
            for u in range(-7, 8):
                q = (u * u + v * v) / (r + .3) ** 2
                if q <= 1:
                    k = .46 + .28 * u / r - .36 * v / r + .26 * math.sqrt(1 - q)
                    blush = ((u + r * .30) ** 2 + (v - r * .25) ** 2) < (r * .52) ** 2
                    s.px(x + i + u, y + j + v, ("#b83c1c" if k < .5 else "#e05c28") if blush else shade(ramp("a84818 d86c1c f49428 ffb840 ffd870"), k))
        s.rect(x + i + 1, y + j - 4, x + i + 3, y + j - 3, SUN[4]); s.px(x + i + 2, y + j - 4, SUN[5])
        s.line(x + i, y + j - r - 2, x + i, y + j - r + 1, WOOD[1])
        leaf(s, x + i + 1, y + j - r - 1, 5 if i >= 0 else -5, -1, GREEN, 5)


def mushroom(s, x, y, r, rm, spot="#fce4c4", em=0, stem=LINEN, h=None):
    """A domed cap with pale warts, gills under its rim, a ringed stem standing on y."""
    h = h or max(3, int(r * .8))
    sw = max(1, int(r * .32))
    for i in range(-sw, sw + 1):
        s.line(x + i, y - h, x + i, y, stem[max(0, min(5, int(2.4 + 1.8 * i / sw)))], em * .55)
    if r > 4:
        s.line(x - sw - 1, y - h + 3, x + sw + 1, y - h + 3, stem[4], em * .6)
        s.line(x - sw, y - h + 4, x + sw, y - h + 4, stem[1], em * .5)
    s.ell(x - r * .86, y - h - 1.4, x + r * .86, y - h + 1.6, stem[1], em * .5)
    for i in range(-int(r * .8), int(r * .8) + 1, 2):
        s.px(x + i, y - h + 1, stem[3], em * .7)
    top = r * .98
    for j in range(0, int(top) + 1):
        hw = r * math.sqrt(max(0, 1 - (j / (top + .5)) ** 2)) + .3
        for i in range(-int(hw), int(hw) + 1):
            v = .10 + .52 * j / top + .26 * i / r + .16 * math.sqrt(max(0, 1 - (i / (hw + .5)) ** 2))
            s.px(x + i, y - h - 1 - j, shade(rm, v), em)
    for i, j, q in ((-.55, .30, 1), (.10, .62, 1.4), (.58, .34, 1), (-.22, .10, .7), (-.30, .80, .6), (.36, .84, .6), (.30, .12, .6)):
        a, b = x + i * r, y - h - 1 - j * top
        if r > 4 and q >= 1:
            s.rect(a, b, a + q, b + (q > 1), spot, em)
            s.px(a, b + (q > 1) + 1, rm[1], em * .8)
        elif r > 2:
            s.px(a, b, spot, em)


def mushrooms(s, x, y, w, rng):
    for i, a in ((-15, -4), (15, 4)):
        leaf(s, x + i, y - 1, a, -3, GREEN, 6)
    for i, j, r in ((0, -4, 10), (-10, 3, 7), (10, 3, 7)):
        mushroom(s, x + i, y + j + 1, r, CAP)


def flax(s, x, y, w, rng):
    """Flax in flower: fine stems and narrow leaves, five-petalled blue heads, a few round seed heads."""
    for k in range(int(w * 1.5)):  # the thick of it, back to front
        u = rng.uniform(-1, 1)
        h, tx = rng.uniform(8, 18) * (1 - .2 * u * u), x + u * w * .5 + u * 3
        for i in range(int(h)):
            q = i / h
            s.px(x + u * w * .42 + (tx - x - u * w * .42) * q * q, y + 2 - i, GREEN[max(0, min(5, int(1 + 2.2 * q + (u > 0) * .8 + rng.random() * .6)))])
    heads = []
    for k in range(17):
        u = (k + .5) / 17 * 2 - 1
        h = 17 + (k * 7) % 12 - 5 * u * u
        x0, tx = x + u * w * .36, x + u * w * .52 + u * 4
        for i in range(int(h)):
            q = i / h
            px = x0 + (tx - x0) * q * q
            s.px(px, y + 2 - i, GREEN[2 + (k % 3 > 0)])
            if i > 5 and i % 4 == k % 4:
                sd = 1 if (i // 4 + k) % 2 else -1
                s.px(px + sd, y + 1 - i, GREEN[3 if sd < 0 else 4])
                s.px(px + sd * 2, y - i, GREEN[2 if sd < 0 else 5])
        heads.append((tx, y + 1 - h, k))
    for tx, ty, k in heads:
        if k % 5 == 3:
            ball(s, tx, ty, 1.4, STRAW)
            continue
        for i, j, n in ((0, -2, 3), (-1, -1, 2), (1, -1, 3), (-2, 0, 0), (2, 0, 2), (-1, 0, 1), (1, 0, 2), (-1, 1, 0), (1, 1, 1), (0, 1, 1)):
            s.px(tx + i, ty + j, FLAXB[n])
        s.px(tx, ty - 1, FLAXB[2])
        s.px(tx, ty, "#fff4b8")


SWAY = {flax}


def basket(w, h, find, seed, rm=WICKER, foot=.80):
    """(back with its heap, swaying finds or None, front), all the same size; the foot's middle is at (w/2 + 9, bottom)."""
    rng = random.Random("basket%s" % seed)
    pad, up = 9, 36
    size = (w + pad * 2, h + up)
    x, y, hw, eh = pad + w // 2, up, w / 2, max(2, round(w * .09))
    back, sway, front = S(*size), None, S(*size)
    back.ell(x - hw, y - eh, x + hw, y + eh, rm[1])
    back.ell(x - hw + 2, y - eh + 2, x + hw - 2, y + eh, "#1c1014")
    if find in SWAY:
        sway = S(*size)
        find(sway, x, y, w - 4, rng)
    else:
        find(back, x, y + 1, w - 4, rng)
    n = max(7, int(w / 4.2))
    hws = [hw * (1 - (1 - foot) * (i / h) ** 1.5 + .03 * math.sin(math.pi * i / h)) for i in range(h)]

    def weave(u, i):
        th = math.asin(u) / math.pi + .5
        k = th * n
        over, sub, r = (int(k) + i // 3) % 2, i % 3, k - int(k)
        v = (.18, .05, -.16)[sub] if over else (-.10, -.17, -.24)[sub]
        band = .08 if h // 2 - 1 <= i <= h // 2 + 1 else 0
        return v + (-.10 if r < .16 else 0) - .16 * (i / h) + (-.14 if i < 5 else 0) - (.12 if i > h - 3 else 0) + band

    lathe(front, x, y, hws, rm, weave, .20)
    for i in range(-int(hw) - 1, int(hw) + 2):  # the plaited rim, front half
        u = max(-1, min(1, i / (hw + 1)))
        ry = y + eh * math.sqrt(1 - u * u)
        for k in range(3):
            front.px(x + i, ry + k - 1, rm[max(0, min(5, (5, 4, 2)[k] - (1 if (i + k) % 4 == 0 else 0) - (1 if u < -.4 else 0)))])
        front.px(x + i, ry + 2, rm[0])
        for yy in range(y, int(ry - 1)):
            front.im.putpixel((x + i, yy), (0, 0, 0, 0))
    for sd in (-1, 1):  # a rope handle at each side
        for i in range(9):
            a = math.pi * i / 8
            front.px(x + sd * (hw - 1 + 3 * math.sin(a)), y + 3 + i * .9, STRAW[3 if i % 2 else 1])
    return back, sway, front


# ------------------------------------------------------------------ hung up to dry

def bundle(kind, n, seed):
    """A bunch n px long, tied at the top; its string's end is at (w/2, 0)."""
    rng = random.Random("%s%s" % (kind, seed))
    w = max(9, int(n * .86)) | 1
    s = S(w + 8, n + 9)
    x = s.w // 2
    m = 9 + n // 3
    for k in sorted(range(m), key=lambda k: -abs(k / (m - 1) - .5)):  # the outer stems first
        u = (k / (m - 1) * 2 - 1) * (.9 if k % 2 else 1)
        ln = n * rng.uniform(.80, 1.0) * (1 - .14 * u * u)
        for i in range(3, int(ln)):
            q = i / ln
            px = x + u * w * .46 * max(0, q - .12) ** 1.15
            lit = (u > -.1) + (u > .5)
            if kind == "sage":
                s.px(px, i, SAGE[1])
                if i > n * .26 and (i + k) % 2 == 0:
                    for sd in (-1, 1):
                        v = 1 + (sd > 0) + lit + (rng.random() < .35)
                        s.px(px + sd, i, GREEN[min(5, v)] if k % 3 else SAGE[min(5, v)])
                        s.px(px + sd * 2, i + 1, GREEN[max(0, v - 1)] if k % 3 else SAGE[max(0, v - 1)])
            elif kind == "lavender":
                s.px(px, i, SAGE[1 + lit])
                if q > .42:
                    for sd in ((0, 1) if i % 2 else (-1, 0)):
                        s.px(px + sd, i, PLUM[min(4, 1 + (i % 3 == 0) + lit + (rng.random() < .25))])
            else:  # yarrow: gold plates of tiny flowers all down the bunch
                s.px(px, i, GREEN[1 + lit])
                if q > .40 and (i + k * 2) % 5 == 0:
                    for j in range(-2, 3):
                        s.px(px + j, i + abs(j) * .5, STRAW[min(5, 1 + lit + (j % 2 == 0) + (rng.random() < .4))])
                        s.px(px + j, i + 1 + abs(j) * .5, STRAW[lit])
    s.line(x, 0, x, 3, "#a89070")
    for i, y in enumerate((3, 4, 5, 6)):  # wound with twine, its ends in a bow
        s.line(x - 1 - (i in (0, 3)), y, x + 1 + (i in (0, 3)), y, (LINEN[4], LINEN[2], LINEN[3], LINEN[1])[i])
    red = BERRY if kind != "yarrow" else FLAXB
    for sd in (-1, 1):
        s.line(x, 5, x + sd * 3, 3, red[2])
        s.line(x, 5, x + sd * 2, 8, red[1 if sd < 0 else 2])
    s.px(x, 5, red[3])
    return s


# ------------------------------------------------------------------ furniture

def jar(kind, seed=0):
    """A glass jar 11 px wide: a cloth lid tied with string, what is in it, a paper label."""
    s, rng = S(12, 17), random.Random("jar%s%s" % (kind, seed))
    rm, cloth = {"honey": (ramp("8c4414 c0701c e8a02c ffd060 fff0a8"), BERRY), "berry": (ramp("3c0c20 70142c a82440 dc4c5c ff9c94"), LINEN),
                 "plum": (ramp("24143c 442464 6c3c94 9c6ccc d8b8f8"), STRAW), "leaves": (GREEN, WICKER), "seeds": (STRAW, FLAXB)}[kind]
    s.rect(1, 4, 10, 16, "#40585c")
    s.rect(0, 6, 11, 15, "#40585c")
    for y in range(6, 16):
        for x in range(1, 11):
            u = x / 11
            v = .16 + .52 * u - .10 * (y - 6) / 10
            if kind == "honey":
                v += .20 * (y < 10) + (.10 if (x + y) % 5 == 0 else 0)
            elif kind in ("berry", "plum"):  # whole ones, packed
                a, b = (x + (y // 3 % 2) * 2) % 4 - 1.5, y % 3 - 1
                v += .22 - .16 * (a * a * .5 + b * b)
            else:
                v += rng.uniform(-.24, .30)
            s.px(x, y, shade(rm, v), .10 if kind == "honey" else 0)
    s.line(1, 7, 1, 14, "#88a8ac")
    s.line(9, 6, 9, 12, "#f4fffc")
    s.px(9, 14, "#c8e4e0")
    s.rect(3, 10, 7, 13, LINEN[3])
    s.line(3, 13, 7, 13, LINEN[2])
    s.line(4, 11, 6, 11, WOOD[2])
    s.px(5, 12, WOOD[2])
    s.rect(1, 1, 10, 3, cloth[1])
    s.rect(3, 0, 10, 1, cloth[2])
    s.line(5, 0, 9, 0, cloth[3])
    for x in range(1, 11, 2):
        s.px(x, 2, cloth[2 if x < 6 else 3])
    s.line(1, 4, 10, 4, STRAW[3])
    s.px(0, 5, cloth[1]); s.px(11, 5, cloth[2]); s.px(3, 5, cloth[1]); s.px(8, 5, cloth[2])
    return s


BINDING = ("3c1418 6c2420 a03c30 d07048", "14301c 244c2c 3c7444 78a868", "1c2048 303c74 5064a4 90a4dc", "4a3014 7c5824 b08838 e0c070", "381c40 5c3064 8c5090 c08cc0")


def book(h, w, k):
    """A spine h px tall: rounded, banded in gold, a mark on it."""
    s, rm = S(w, h), ramp(BINDING[k % 5])
    for x in range(w):
        s.line(x, 0, x, h - 1, rm[min(3, 0 if x == 0 else 1 + (x > w * .4) + (x == w - 2))])
    s.line(0, 0, w - 1, 0, rm[3])
    for y in (2, h - 3):
        s.line(0, y, w - 1, y, BRASS[2])
        s.px(w - 2, y, BRASS[4])
    if w > 3:
        s.px(w // 2, h // 2, BRASS[4]); s.px(w // 2, h // 2 - 2, BRASS[3]); s.px(w // 2, h // 2 + 2, BRASS[2])
    s.line(0, h - 1, w - 1, h - 1, rm[0])
    return s


def shelves(w, h, gap, rows):
    """The larder: pegged oak, boarded at the back, a row of jars, of books, of jars."""
    s = S(w + 6, h + 4)
    x0, x1 = 3, w + 2
    s.rect(x0, 2, x1, h + 3, "#1a0f0e")
    for x in range(x0 + 4, x1 - 2):  # the boards at the back
        for y in range(5, h + 3):
            b = (x - x0 - 4) % 9
            s.px(x, y, "#140b0b" if b == 0 else "#2c1a16" if (y - 4) % gap < 5 else ("#3a231b" if b < 6 else "#452a1f"))
    for r, kind in enumerate(rows):
        y = 3 + gap * (r + 1)
        if kind[0] == "books":
            x, k = x0 + 5, 0
            for bw, bh, col in kind[1]:
                if bw == 0:  # a gap, the next one leaning into it
                    x += 2
                    continue
                if x + bw < x1 - 3:
                    s.stamp(book(bh, bw, col), x, y - bh)
                    x += bw
                k += 1
        else:
            for i, k in enumerate(kind):
                s.stamp(jar(k, i), x0 + 5 + i * ((w - 11) / len(kind)), y - 17)
        plank(s, x0 + 2, y, x1 - 2, y + 2, 7 + r, k=3)
        s.line(x0 + 3, y + 3, x1 - 3, y + 3, "#0e0708")
    post(s, x0, 3, x0 + 3, h + 3, k=2, seed=1)
    post(s, x1 - 3, 3, x1, h + 3, k=3, seed=2)
    plank(s, x0 - 2, 0, x1 + 2, 3, 3, k=3)
    s.line(x0, 4, x1, 4, WOOD[0])
    for r in range(len(rows)):
        for x in (x0 + 1, x1 - 1):
            s.px(x, 4 + gap * (r + 1), BRASS[3])
    return s


def ivy(w, seed):
    """A potted ivy for the top of the larder, trailing over its edge; the pot's foot is at (8, 15)."""
    s, rng = S(w, 40), random.Random("ivy%s" % seed)
    for k in range(5):  # trailing shoots
        x, y = 8.0 + k, 8.0
        for i in range(8 + (k * 7) % 11 + k * 3):
            x += (.9 if i < 7 + k * 2 else .15) + rng.uniform(-.3, .3)
            y += (-.5 if i < 3 else .1 if i < 6 + k * 2 else 1.0)
            s.px(x, y, GREEN[1])
            if i % 2 == 0:
                sd = 1 if i % 4 else -1
                s.px(x + sd, y, GREEN[3 + (sd > 0)]); s.px(x + sd, y - 1, GREEN[2 + (sd > 0)]); s.px(x + sd * 2, y, GREEN[2 + (sd > 0)])
    lathe(s, 8, 8, [5, 5, 4.4, 4.2, 4, 3.8, 3.4], ramp("5c2418 8c3c24 b85c38 dc8858 f4b890"))
    s.line(3, 9, 13, 9, "#7c3420")
    for k in range(18):
        a, q = rng.uniform(-1, 1), rng.random()
        leaf(s, 8 + a * 6, 7 - q * 6 * (1 - a * a * .6), rng.choice((-2, 2)), rng.choice((-1, 1)), GREEN, 3)
    return s


def journal():
    s = S(25, 11)
    s.poly([(1, 9), (4, 1), (12, 3), (12, 10)], LINEN[4])
    s.poly([(12, 3), (20, 1), (23, 9), (12, 10)], LINEN[5])
    s.line(12, 3, 12, 10, LINEN[1])
    s.line(1, 10, 23, 10, "#6c2c2c")
    for y in (4, 6, 8):
        s.line(14, y, 19 + (y > 5), y - 1, LINEN[2])
    s.line(7, 8, 7, 3, GREEN[2])
    for a, b in ((5, 5), (9, 5), (6, 3), (8, 3)):
        s.px(a, b, GREEN[3])
    s.px(7, 2, BERRY[3])
    return s


def mortar():
    s = S(15, 16)
    s.line(9, 7, 13, 0, LINEN[4])
    s.line(8, 7, 12, 0, LINEN[2])
    s.rect(12, 0, 14, 1, LINEN[3])
    lathe(s, 7, 7, [6, 6, 5.6, 5, 4.2, 3, 3, 4, 4.6], ramp("3c3c4c 5c5c70 84889c b4b8c4 e4e8ec"))
    s.line(1, 7, 13, 7, GREEN[3])
    s.line(3, 6, 9, 6, GREEN[4])
    return s


def candle(h=9):
    """In a brass dish; the wick's foot is at (4, 3)."""
    s = S(11, h + 6)
    s.rect(3, 4, 6, h + 3, LINEN[4])
    s.line(3, 5, 3, h + 3, LINEN[2])
    s.line(6, 4, 6, h, "#fff0c0", .6)
    s.line(4, 4, 5, 4, "#ffe8a8", .8)
    s.px(7, 6, LINEN[4]); s.px(7, 7, LINEN[4]); s.px(2, 8, LINEN[3])
    s.rect(0, h + 3, 9, h + 3, BRASS[4])
    s.rect(1, h + 4, 8, h + 4, BRASS[2])
    s.px(10, h + 2, BRASS[3])
    return s


def bench(w, h):
    """The work bench: a thick top, a drawer with a brass knob, turned legs, a rail. Its top is at y = 0."""
    s = S(w, h + 2)
    s.rect(6, 5, w - 7, h - 6, "#1c1012")
    for x, k in ((4, 2), (w - 9, 3)):
        post(s, x, 4, x + 4, h + 1, k=k, seed=x)
        s.line(x, 13, x + 4, 13, WOOD[1]); s.line(x, 14, x + 4, 14, WOOD[4])
        s.line(x, h - 6, x + 4, h - 6, WOOD[1]); s.line(x, h - 5, x + 4, h - 5, WOOD[4])
    plank(s, 8, h - 9, w - 9, h - 7, 4)
    plank(s, 5, 4, w - 6, 11, 5, k=2)
    s.line(5, 5, w - 6, 5, WOOD[0])
    s.rect(w // 2 - 11, 6, w // 2 + 11, 11, WOOD[1])
    plank(s, w // 2 - 10, 6, w // 2 + 10, 10, 6, k=3)
    s.rect(w // 2 - 1, 8, w // 2 + 1, 9, BRASS[2]); s.px(w // 2 + 1, 8, BRASS[5]); s.px(w // 2, 8, BRASS[4])
    plank(s, 0, 0, w - 1, 3, 3, k=3)
    s.line(1, 1, w - 2, 1, WOOD[4])
    return s


def stump(w=30, h=20):
    """Barked and mossy, its rings up; the cut's middle is at (w/2 + 4, 4)."""
    s, rng = S(w + 9, h + 3), random.Random("stump")
    x, hw = w // 2 + 4, w / 2
    for i in range(h):
        q = i / h
        b = hw + max(0, q - .55) ** 2 * 20
        for j in range(-int(b), int(b) + 1):
            u = j / (b + .4)
            g = math.sin(u * 13 + .7 * math.sin(i * .3)) + .5 * math.sin(u * 31 + i * .2)
            if q > .85 and math.sin(u * 8 + 1) < -.4:
                continue
            v = .20 + .42 * math.sqrt(1 - u * u) + .22 * u + (.16 if g > .7 else -.20 if g < -.6 else 0) - .12 * q
            s.px(x + j, 5 + i, shade(WOOD, v))
    s.ell(x - hw, 0, x + hw, 8, WOOD[1])
    s.ell(x - hw + 1, 0, x + hw - 1, 7, "#c89a60")
    for q, col in ((.80, "#a87844"), (.72, "#d8ae74"), (.52, "#a87844"), (.44, "#dcb47c"), (.24, "#a87844"), (.14, "#e4c08c")):
        s.ell(x - hw * q, 3.5 - 3.5 * q, x + hw * q, 3.5 + 3.5 * q, col)
    s.line(x, 4, x + hw * .7, 6, "#8c6038")
    for j in range(-int(hw), int(hw) + 1):  # moss over the rim
        for i in range(int(2.4 + 2.2 * math.sin(j * .55) + 1.5 * math.sin(j * 1.3) + rng.random() * 1.5)):
            yy = 4 + 4 * math.sqrt(max(0, 1 - (j / hw) ** 2)) + i
            s.px(x + j, yy, GREEN[max(1, min(4, 4 - i + (rng.random() < .3)))])
    return s


def glowcaps():
    """Three great ones; the foot's middle is at (20, 44)."""
    s = S(40, 46)
    stem = ramp("2c5c84 4488b0 78bcd8 a8e0f0 d4f8ff f4ffff")
    for x, y, r, h in ((8, 43, 6, 9), (32, 44, 7, 11), (20, 44, 11, 18)):
        s.ell(x - r - 1, y - h - r - 2, x + r + 1, y - h + 1, "#1c3c74", .5)  # a dark edge keeps them apart
        mushroom(s, x, y, r, GCAP, "#f0ffff", .86, stem, h)
        for i in range(-r + 1, r):  # a bright lip
            s.px(x + i, y - h - 1, GCAP[4], 1)
    return s


def lantern():
    """(sprite, x of its hook at the top). The flame is drawn per frame."""
    s = S(19, 29)
    s.d.arc((5, 0, 13, 9), 180, 360, fill=c(BRASS[3]) + (255,))
    s.poly([(3, 9), (15, 9), (12, 4), (6, 4)], BRASS[1])
    s.poly([(8, 9), (15, 9), (12, 4), (9, 4)], BRASS[2])
    s.line(11, 4, 14, 8, BRASS[4])
    for x in (6, 9, 12):
        s.px(x, 7, "#ffd070", .9)
    s.rect(1, 9, 17, 10, BRASS[3]); s.line(1, 9, 17, 9, BRASS[5]); s.line(1, 11, 17, 11, BRASS[0])
    s.rect(3, 12, 15, 23, "#d87420", .75)
    s.rect(4, 13, 14, 23, "#f09838", .85)
    s.ell(4, 13, 14, 25, "#ffc458", .95)
    s.ell(6, 15, 12, 24, "#ffe69a", 1)
    for x in (2, 16):
        s.line(x, 11, x, 23, BRASS[2]); s.line(x + (1 if x < 9 else -1), 12, x + (1 if x < 9 else -1), 23, BRASS[4 if x < 9 else 3], .3)
    s.line(9, 12, 9, 13, BRASS[1])
    s.rect(1, 24, 17, 25, BRASS[3]); s.line(1, 24, 17, 24, BRASS[4])
    s.rect(3, 26, 15, 27, BRASS[1]); s.line(5, 28, 13, 28, BRASS[2])
    return s


def robin(turn=0, dip=0):
    """turn: 0 looks right, 1 over its shoulder; dip: px the head is down."""
    s = S(17, 15)
    B, R = ramp("3c2c24 644834 8c6c4c c09c70"), ramp("b03818 e85424 ff8848 ffb880")
    s.poly([(0, 6), (1, 4), (6, 6), (5, 9)], B[1]); s.line(0, 5, 4, 7, B[0])  # tail
    ball(s, 7, 8, 3.6, B, 0, 3)
    s.poly([(3, 6), (8, 7), (6, 10), (3, 9)], B[1]); s.line(3, 8, 7, 9, B[0]); s.line(4, 6, 8, 7, B[3])  # wing
    hx, hy = (10, 4 + dip) if not turn else (9, 3)
    ball(s, hx, hy, 2.5, B)
    s.ell(9, 5 + dip * .5, 12, 10, R[1]); s.line(11, 6 + dip, 12, 8, R[2]); s.px(12, 7, R[3])
    s.line(7, 11, 10, 11, LINEN[4])
    if turn:
        s.rect(hx - 3, hy, hx - 1, hy + 1, R[1]); s.px(hx - 1, hy - 1, "#120c0c"); s.px(hx - 4, hy, "#f0b040")
    else:
        s.rect(hx + 1, hy, hx + 3, hy + 2, R[1]); s.px(hx + 1, hy - 1, "#120c0c"); s.px(hx + 4, hy, "#f0b040"); s.px(hx + 2, hy, R[2])
    for x in (7, 9):
        s.line(x, 12, x, 13, "#a06840")
    o = S(19, 17)
    for x, y in ((0, 1), (2, 1), (1, 0), (1, 2)):
        o.im.paste((30, 20, 22, 255), (x, y), s.im.getchannel("A"))
    o.stamp(s, 1, 1)
    return o


def soft(im, r):
    return im.filter(ImageFilter.GaussianBlur(r))
