"""What stands and hangs in the forager's tent (tent.py): baskets with their finds, herb bundles, shelves, the bench,
the drying rack, the cot. Each is a sprite (S) lit from the right; tent.py mirrors those on the right side."""

import math
import random

from PIL import Image, ImageDraw

from kit import c, ramp

WICKER = ramp("3a2218 5e3a20 88582c b07e40 d4a85e f0d492")
WILLOW = ramp("2c1a1a 4a2c24 6e4630 906442 b48a5a d6b684")
STRAW = ramp("5a4022 86662e b28e44 d6b464 f0d890 fff0bc")
WOOD = ramp("2a1814 48291c 6a4028 8c5a36 b07c4c d2a26c")
GREY = ramp("2c2428 4a3c3c 6c5850 8e7868 b09a84 d0bca0")
GREEN = ramp("1c3420 2c5028 447436 68984a 98bc64 c8dc90")
SAGE = ramp("2c3c34 465c4a 648068 8ca488 b4c8a8 dce8cc")
LINEN = ramp("6c5848 988068 c0a888 dcc8a4 f0e4c8 fffaec")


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


def shade(r, v):
    return r[max(0, min(len(r) - 1, int(v * len(r))))]


def ball(s, x, y, r, rm, em=0, ry=None):
    ry = ry or r
    for j in range(-math.ceil(ry), math.ceil(ry) + 1):
        for i in range(-math.ceil(r), math.ceil(r) + 1):
            q = (i / (r + .3)) ** 2 + (j / (ry + .3)) ** 2
            if q <= 1:
                s.px(x + i, y + j, shade(rm, .36 + .34 * i / r * .9 - .42 * j / ry + .30 * math.sqrt(1 - q) - .08), em)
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


# ------------------------------------------------------------------ finds

BERRY = ramp("4c1024 7c1830 b02840 dc4a54 f88c80")
PLUM = ramp("24143c 402464 643c94 9068c4 c8a8f0")
SUN = ramp("8c3414 c0541c e88424 f8b03c ffd868 fff4b0")
CAP = ramp("4a2018 74341e 9c4e2a c47440 e4a468")
GCAP = ramp("1c3478 2c54ac 4080dc 68b8f8 b0f0ff")
FLAXB = ramp("3454a8 5078d8 7ca4f8 b8d4ff")
STAR = ramp("9080d0 b8acf0 dcd4ff ffffff")
SILVER = ramp("485468 70809a 9cb0c8 c8d8e8 f4faff")
PUFF = ramp("8c8498 b8b0bc dcd6d8 f4f0ec ffffff")


def mushroom(s, x, y, r, rm, spot="#f4dcc0", em=0, stem=LINEN):
    h = max(2, int(r * .9))
    s.rect(x - max(0, r // 3), y - h, x + max(0, r // 3), y, stem[3], em * .6)
    s.line(x - max(0, r // 3), y - h, x - max(0, r // 3), y, stem[1], em * .5)
    s.line(x - r + 1, y - h, x + r - 1, y - h, stem[2], em * .7)
    for j in range(0, int(r * 1.05) + 1):
        hw = r * math.sqrt(max(0, 1 - (j / (r * 1.05 + .5)) ** 2)) + .3
        for i in range(-int(hw), int(hw) + 1):
            s.px(x + i, y - h - 1 - j, shade(rm, .30 + .5 * j / r + .20 * i / r), em)
    for i, j in ((-r * .4, r * .4), (r * .3, r * .7), (r * .55, r * .25)):
        if r > 2:
            s.px(x + i, y - h - 1 - j, spot, em)


def bloom5(s, x, y, rm, em=0, eye="#ffe880"):
    for i, j, k in ((0, -1, -1), (-1, 0, -2), (1, 0, -1), (-1, 1, 0), (1, 1, -2)):
        s.px(x + i, y + j, rm[k], em)
    s.px(x, y, eye, em)


def star(s, x, y, r, em=.8):
    pts = []
    for k in range(10):
        a, q = math.pi * k / 5 - math.pi / 2, r if k % 2 == 0 else r * .42
        pts.append((x + q * math.cos(a), y + q * math.sin(a)))
    s.poly(pts, STAR[1], em * .8)
    for k in range(0, 10, 2):
        s.line(x, y, *pts[k], STAR[3 if k in (0, 2) else 2], em)
    s.px(x, y, "#ffd850", 1)
    s.px(x + 1, y, "#fff0a0", 1)


def feather(s, x, y, a, n, rm):
    for i in range(n):
        k = i / n
        px, py = x + math.sin(a) * i, y - math.cos(a) * i
        w = 0 if k < .12 else 2.9 * math.sin(math.pi * min(1, (k - .08) * 1.05) ** .75) + .4
        for j in range(-int(w), int(w) + 1):
            bar = rm[1] if (i // 3) % 3 == 0 and len(rm) > 4 else None
            s.px(px + j, py + abs(j) * .7, bar or rm[min(len(rm) - 1, 3 if j > 0 else 2)])
        s.px(px, py, rm[-1])


def _mound(rng, n, w, hump):
    """Points on a heap across a rim w wide, back ones first."""
    out = []
    for _ in range(n):
        u, q = rng.uniform(-1, 1), rng.random()
        out.append((u * w * .46, -(1 - u * u) * hump * q + 2 * (1 - q) * (1 - abs(u))))
    return sorted(out, key=lambda p: p[1])


def berries(s, x, y, w, rng):
    for u, v in _mound(rng, int(w * .5), w, w * .22):
        leaf(s, x + u, y + v, rng.choice((-3, 3)), rng.choice((-2, 1)), GREEN)
    for u, v in _mound(rng, int(w * 1.7), w * .92, w * .26):
        ball(s, x + u, y + v - 1, 1.5 if rng.random() < .4 else 2, PLUM if rng.random() < .22 else BERRY)


def cotton(s, x, y, w, rng):
    for u, v in _mound(rng, int(w * .55), w * .9, w * .3):
        if rng.random() < .3:
            leaf(s, x + u - 3, y + v + 2, 3, 2, WILLOW)
        for a, b in ((-2, 0), (2, 0), (0, -2)):
            ball(s, x + u + a, y + v + b - 1, 2.4, PUFF)


def mushrooms(s, x, y, w, rng):
    for u, v in _mound(rng, int(w * .42), w * .86, w * .22):
        mushroom(s, int(x + u), int(y + v + 2), rng.choice((3, 4, 4, 5)), CAP if rng.random() < .75 else STRAW)


def glowcaps(s, x, y, w, rng):
    for u, v in _mound(rng, int(w * .36), w * .84, w * .24):
        mushroom(s, int(x + u), int(y + v + 1), rng.choice((3, 4, 5)), GCAP, "#c8ffff", .85, SILVER)


def sunfruit(s, x, y, w, rng):
    for u, v in _mound(rng, int(w * .42), w * .84, w * .28):
        ball(s, x + u, y + v - 1, 4, SUN)
        if rng.random() < .55:
            leaf(s, x + u, y + v - 5, rng.choice((-4, 4)), -2, GREEN)


def bark(s, x, y, w, rng):
    n = int(w / 5.5)
    for back in (1, 0):
        for k in range(n):
            bx, h = x - w * .40 + (k + .5 * back) * w * .8 / n + 1, rng.randint(13, 22) - (0 if back else 5)
            hw, lean = rng.choice((2, 3)), rng.uniform(-.16, .16)
            for j in range(h):
                for i in range(-hw, hw + 1):
                    dash = (j * 5 + k * 3) % 11 < 2 and i not in (-hw, hw)
                    s.px(bx + i + lean * j, y + 2 - j, SILVER[0] if dash else shade(SILVER, .42 + .42 * i / hw - .2 * back))
            tx = bx + lean * h
            s.ell(tx - hw, y + 1 - h - 1, tx + hw, y + 1 - h + 1, SILVER[4])
            s.line(tx - hw + 1, y + 1 - h, tx + hw - 1, y + 1 - h, SILVER[0])


def feathers(s, x, y, w, rng):
    kinds = (ramp("8c7c74 b4a498 d8ccbc f0e8dc fffaf0"), ramp("5c2c18 8c4824 b87038 dca060 f8d8a0"), ramp("2c4860 44708c 68a0b8 a0d0dc e0f8fc"))
    for back in (1, 0):
        n = int(w / 5)
        for k in range(n):
            u = (k + .5) / n * 2 - 1
            feather(s, x + u * w * .36, y + 2, u * .45 + rng.uniform(-.12, .12), rng.randint(17, 23) - (0 if back else 5), rng.choice(kinds))


def nest(s, x, y, w, rng):
    """A bird's nest with three eggs, sitting on whatever is below."""
    for k in range(int(w * 6)):
        u = rng.uniform(-1, 1)
        q = rng.random()
        px, py = x + u * w * .5, y - q * 6 * math.sqrt(1 - u * u * .8)
        s.line(px, py, px + rng.uniform(-4, 4), py + rng.uniform(-1.5, 1.5), rng.choice(WILLOW[1:5] + STRAW[1:3]))
    for u in (-.2, .2, 0):
        ball(s, x + u * w, y - 6 - (1 if u == 0 else 0), 2.4, ramp("5c8494 88b4bc b4dcd8 e4fcf4"), 0, 3)
    for k in range(int(w)):
        px = x + rng.uniform(-.44, .44) * w
        s.line(px, y - 3, px + rng.uniform(-4, 4), y - rng.uniform(2, 5), rng.choice(WILLOW[2:6]))


# those that sway in the draught: drawn apart from their basket
def flax(s, x, y, w, rng):
    for k in range(int(w * 1.1)):
        u = rng.uniform(-1, 1)
        h = rng.uniform(15, 27) * (1 - .18 * u * u)
        tx = x + u * w * .5 + u * 3
        for i in range(int(h)):
            q = i / h
            s.px(x + u * w * .38 + (tx - x - u * w * .38) * q * q, y + 2 - i, (GREEN if k % 3 else STRAW)[2 if k % 2 else 3])
        if k % 5 < 4:
            bloom5(s, tx, y + 1 - h, FLAXB, 0, "#f8f0c0")


def herbs(s, x, y, w, rng, rm=GREEN, head=PLUM):
    for k in range(int(w * .8)):
        u = rng.uniform(-1, 1)
        h = rng.uniform(11, 20) * (1 - .25 * u * u)
        for i in range(int(h)):
            q = i / h
            px, py = x + u * w * (.38 + .14 * q * q), y + 2 - i
            s.px(px, py, rm[1])
            if i > 3 and i % 3 == k % 3:
                for sd in (-1, 1):
                    s.px(px + sd, py, rm[3 if sd > 0 else 2])
                    s.px(px + sd * 2, py - 1, rm[4 if sd > 0 else 3])
        if head and k % 3 == 0:
            for i in range(4):
                s.px(x + u * w * .52 + (i % 2), y + 2 - h - i, head[3 if i % 2 else 2])


def mint(s, x, y, w, rng):
    herbs(s, x, y, w, rng, ramp("18402c 24643c 389050 60bc6c a0e498 d8ffc8"), None)


def starblooms(s, x, y, w, rng):
    herbs(s, x, y, w, rng, SAGE, None)
    n = int(w / 7)
    for k in range(n):
        star(s, x + ((k + .5) / n * 2 - 1) * w * .46, y - 9 - (k * 7) % 11, 5 if k % 2 else 4)


SWAY = {flax, herbs, mint, starblooms}


def basket(w, h, find, seed, rm=WICKER, handle=False, foot=.80):
    """(back with a heap, swaying finds or None, front), all the same size; the foot's middle is at (w/2 + pad, bottom)."""
    rng = random.Random("basket%s" % seed)
    pad, up = 9, 34
    size = (w + pad * 2, h + up)
    x, y, hw, eh = pad + w // 2, up, w / 2, max(2, round(w * .09))
    back, sway, front = S(*size), None, S(*size)
    back.ell(x - hw, y - eh, x + hw, y + eh, rm[1])
    back.ell(x - hw + 2, y - eh + 2, x + hw - 2, y + eh, "#1c1014")
    if handle:
        for i in range(181):
            a = math.pi * i / 180
            for k in (0, 1, 2):
                back.px(x + (hw - 1 - k * .8) * math.cos(a), y - (up - 6 - k) * math.sin(a), rm[(4, 3, 1)[k] if (i // 9) % 2 else (3, 2, 1)[k]])
    if find in SWAY:
        sway = S(*size)
        find(sway, x, y, w - 4, rng)
    elif find:
        find(back, x, y + 1, w - 4, rng)
    n = max(7, int(w / 4.2))
    hws = [hw * (1 - (1 - foot) * (i / h) ** 1.5 + .03 * math.sin(math.pi * i / h)) for i in range(h)]

    def weave(u, i):
        th = math.asin(u) / math.pi + .5
        k = th * n
        over, sub, r = (int(k) + i // 3) % 2, i % 3, k - int(k)
        v = (.16, .04, -.16)[sub] if over else (-.10, -.16, -.22)[sub]
        return v + (-.10 if r < .16 else 0) - .16 * (i / h) + (-.14 if i < 5 else 0) - (.12 if i > h - 3 else 0)

    lathe(front, x, y, hws, rm, weave, .20)
    for i in range(-int(hw) - 1, int(hw) + 2):  # the plaited rim, front half
        u = max(-1, min(1, i / (hw + 1)))
        ry = y + eh * math.sqrt(1 - u * u)
        for k in range(3):
            front.px(x + i, ry + k - 1, rm[max(0, min(5, (5, 4, 2)[k] - (1 if (i + k) % 4 == 0 else 0) - (1 if u < -.4 else 0)))])
        front.px(x + i, ry + 2, rm[0])
        for yy in range(y, int(ry - 1)):
            front.im.putpixel((x + i, yy), (0, 0, 0, 0))
    return back, sway, front


def sack(w, h, find, seed):
    rng = random.Random("sack%s" % seed)
    s = S(w + 12, h + 22)
    x, y = 6 + w // 2, 22
    s.ell(x - w * .42, y - 3, x + w * .42, y + 3, "#2a1c18")
    find(s, x, y + 1, w * .8, rng)
    hws = [w * (.42 + .09 * math.sin(math.pi * min(1, i / h * 1.1)) - (.04 if i > h - 2 else 0)) for i in range(h)]
    lathe(s, x, y + 1, hws, LINEN, lambda u, i: .13 * math.sin(u * 9 + i * .35 + seed) - .10 * i / h - .16, .14)
    for i in range(-int(w * .44), int(w * .44) + 1):  # its rolled lip
        u = i / (w * .45)
        ry = y + 3 * math.sqrt(max(0, 1 - u * u))
        for k, q in enumerate((5, 4, 3, 1)):
            s.px(x + i, ry + k - 1, LINEN[max(0, q - (i % 5 == 0))])
    return s


# ------------------------------------------------------------------ hung up to dry

def bundle(kind, n, seed):
    """A bunch n px long, tied at the top; its string's end is at (w/2, 0)."""
    rng = random.Random("%s%s" % (kind, seed))
    w = max(9, int(n * .95)) | 1
    s = S(w + 6, n + 8)
    x = s.w // 2
    if kind == "shrooms":
        s.line(x, 0, x, n + 2, "#a89070")
        r = max(2, n // 9)
        for i, yy in enumerate(range(4, n + 2, r + 2)):
            for j in range(-r, r + 1):
                s.px(x + j + (i % 2), yy + abs(j) * .6, CAP[max(0, 2 - abs(j) // 2) + (1 if j > 0 else 0)])
                s.px(x + j + (i % 2), yy + 1 + abs(j) * .6, CAP[0])
            s.px(x + (i % 2), yy + 2, LINEN[4])
        return s
    if kind == "bulbs":  # a braid of wild garlic
        r = max(2, n // 10)
        for i, yy in enumerate(range(r + 2, n, r + 1)):
            ball(s, x + (r if i % 2 else -r), yy, r, PUFF)
            s.line(x, yy - r - 1, x + (r if i % 2 else -r), yy - r, STRAW[3])
        s.line(x, 0, x, n - r, STRAW[2])
        return s
    stem, lf, head = {"lavender": (SAGE, SAGE, PLUM), "sage": (GREY, SAGE, None), "flax": (STRAW, STRAW, FLAXB), "yarrow": (GREEN, GREEN, STRAW),
                      "rose": (WILLOW, GREEN, ramp("6c2438 a03c54 d06c7c f4a8a8")), "fern": (GREEN, GREEN, None), "grass": (STRAW, STRAW, STRAW)}[kind]
    m = 9 + n // 4
    for k in range(m):
        u = (k / (m - 1) * 2 - 1) * (.9 if k % 2 else 1)
        ln = n * rng.uniform(.78, 1.0) * (1 - .14 * u * u)
        for i in range(3, int(ln)):
            q = i / ln
            px = x + u * w * .46 * max(0, q - .12) ** 1.15
            s.px(px, i, stem[2 if (k + i) % 3 else 3])
            if kind in ("sage", "fern", "rose", "yarrow") and i > n * .24 and (i + k) % 2 == 0:
                for sd in (-1, 1):
                    v = 1 + (sd > 0) + (u > 0) + (rng.random() < .4)
                    s.px(px + sd, i, lf[v])
                    if n > 18:
                        s.px(px + sd * 2, i + 1, lf[max(0, v - 1)])
            if kind == "lavender" and q > .5:
                s.px(px + (i % 2) * 2 - 1, i, head[1 + (i % 3 == 0) + (u > 0)])
            if kind == "grass" and q > .6:
                s.px(px + (i % 2) * 2 - 1, i, STRAW[2 + (i % 3 == 0) + (u > 0)])
        ex = x + u * w * .46 * .88 ** 1.15
        if kind in ("flax", "rose") and head:
            (bloom5 if n > 17 else lambda s, a, b, r, *_: s.px(a, b, r[-2]))(s, ex, ln, head, 0, head[-1])
        if kind == "yarrow":
            for j in range(-2, 3):
                s.px(ex + j, ln + abs(j) * .5, STRAW[3 + (j > 0)])
                s.px(ex + j, ln + 1, STRAW[1])
    s.line(x, 0, x, 3, "#a89070")
    t = max(1, n // 14)
    s.rect(x - t, 3, x + t, 4 + t, BERRY[2] if kind in ("lavender", "sage") else LINEN[2])
    s.px(x + t, 3, LINEN[4])
    return s


# ------------------------------------------------------------------ furniture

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


def post(s, x0, y0, x1, y1, rm=WOOD, k=2):
    for x in range(int(x0), int(x1) + 1):
        q = (x - x0) / max(1, x1 - x0)
        s.line(x, y0, x, y1, rm[max(0, min(5, k - 1 + int(q * 2.6)))])
    for y in range(int(y0) + 3, int(y1), 7):
        s.px((x0 + x1) // 2, y, rm[max(0, k - 1)])


def jar(w, h, col, lid="cork", seed=0, em=0):
    s, rng = S(w + 2, h + 5), random.Random("jar%s" % seed)
    rm = ramp(col)
    x0, y0, x1, y1 = 1, 4, w, h + 3
    s.rect(x0, y0 + 1, x1, y1, "#5c6c6c")
    s.rect(x0 + 1, y0, x1 - 1, y1, "#48585c")
    for y in range(y0 + 3, y1):
        for x in range(x0 + 1, x1):
            s.px(x, y, shade(rm, .25 + .4 * (x - x0) / w + rng.uniform(-.2, .3)), em)
    s.line(x0 + 1, y0 + 2, x0 + 1, y1 - 1, "#a8c4c0", em * .5)
    s.line(x1 - 1, y0 + 2, x1 - 1, y0 + h // 2, "#f0fff8", em * .5)
    if lid == "cork":
        s.rect(x0 + 1, y0 - 2, x1 - 1, y0, WICKER[3])
        s.line(x0 + 1, y0 - 2, x1 - 1, y0 - 2, WICKER[5])
    else:
        rm2 = ramp(lid)
        s.rect(x0, y0 - 1, x1, y0 + 1, rm2[1])
        s.rect(x0 + 1, y0 - 3, x1 - 1, y0 - 1, rm2[2])
        s.line(x0 + 2, y0 - 3, x1 - 1, y0 - 3, rm2[3])
        s.line(x0, y0 + 1, x1, y0 + 1, STRAW[3])
    return s


def crock(w, h, rm):
    s = S(w + 2, h + 2)
    hws = [w * (.34 if i < 2 else .30 if i < 3 else .34 + .16 * math.sin(math.pi * min(1, (i - 2) / (h - 2) * .86))) for i in range(h)]
    lathe(s, w // 2 + 1, 1, hws, rm, lambda u, i: -.2 if i in (h // 2, h // 2 + 2) else 0)
    s.line(w // 2 + 1 - w * .3, 1, w // 2 + 1 + w * .3, 1, rm[-1])
    return s


def bottle(col, h=11, em=0):
    s, rm = S(7, h + 1), ramp(col)
    lathe(s, 3, 0, [1] * (h // 3) + [2] + [2.6] * (h - h // 3 - 1), rm)
    s.rect(2, 0, 4, 1, WICKER[3])
    s.line(4, h // 3 + 2, 4, h - 3, "#ffffff")
    if em:
        s.em = s.im.getchannel("A").point(lambda v: int(em * 255) if v else 0)
        s.e = ImageDraw.Draw(s.em)
    return s


def books(seed, n=4):
    s, rng = S(18, n * 3 + 2), random.Random("books%s" % seed)
    for k in range(n):
        a, b, y = rng.randint(0, 3), rng.randint(14, 17), n * 3 - k * 3
        rm = ramp(rng.choice(("4a1c20 7c2c2c b04c3c d88860", "1c3428 2c5840 488460 88b890", "24284c 3c4880 6078b0 a0b8dc", "4a3418 7c5c28 b08c40 dcc070")))
        s.rect(a, y - 2, b, y, rm[1])
        s.line(a, y - 2, b, y - 2, rm[3])
        s.rect(b - 2, y - 1, b, y - 1, LINEN[4])
        s.px(a + 3, y - 1, STRAW[4])
    return s


def fernpot(h=13, seed=3):
    s, rng = S(27, h + 15), random.Random("fern%s" % seed)
    lathe(s, 13, h + 6, [5, 5, 4.4, 4.2, 4, 3.8, 3.5, 3.2], ramp("5c2418 8c3c24 b85c38 dc8858 f4b890"))
    for k in range(11):
        a = (k / 10 * 2 - 1) * 1.25
        px, py = 13.0, h + 6.0
        for i in range(13):
            q = i / 12
            nx, ny = 13 + math.sin(a) * 12 * q, h + 6 - math.cos(a) * h * q * 1.3 + 13 * abs(a) * q * q
            s.line(px, py, nx, ny, GREEN[2])
            if i % 2:
                s.px(nx + 1, ny + 1, GREEN[3 + (a > 0)])
                s.px(nx - 1, ny - 1, GREEN[2 + (a > 0)])
            px, py = nx, ny
    return s


def cloche():
    """Glowcaps kept alive under a glass bell."""
    s = S(17, 21)
    s.ell(1, 0, 15, 15, "#1c2c44", .25)
    s.rect(1, 8, 15, 17, "#1c2c44", .25)
    s.rect(2, 15, 14, 17, "#2c3c24")
    for x, y, r in ((5, 16, 2), (11, 16, 3), (8, 14, 3)):
        mushroom(s, x, y, r, GCAP, "#e0ffff", .95, SILVER)
    s.d.arc((1, 0, 15, 15), 180, 360, fill=c("#a0d0dc") + (255,))
    s.line(1, 8, 1, 17, "#7098a8")
    s.line(15, 8, 15, 17, "#c8f0f4")
    s.line(12, 3, 13, 6, "#ffffff")
    s.rect(7, 0, 9, 0, "#d8b060")
    s.rect(0, 18, 16, 20, WOOD[2])
    s.line(0, 18, 16, 18, WOOD[4])
    return s


def shelves(w=70, h=62):
    """The finds' larder: jars, crocks, books, a fern, a nest, glowcaps under glass."""
    s = S(w, h + 16)
    y0 = 16
    s.rect(3, y0 + 2, w - 4, y0 + h - 4, "#2c1a18")
    for x in range(4, w - 4, 7):
        s.line(x, y0 + 2, x, y0 + h - 4, "#382220")
    lv = [y0 + int(h * k) for k in (.02, .34, .66, .94)]
    rng = random.Random(5)
    sets = [
        [(fernpot(), 0), (jar(9, 11, "8c3414 c0541c e88424 ffd868", "5c1c24 8c3034 c05048 e88870", 1), 25), (nest, 42)],
        [(jar(8, 11, "4c1024 7c1830 b02840 dc4a54", "cork", 2), 5), (jar(8, 9, "24143c 402464 643c94 9068c4", "3c5030 5c7844 88a460 c0d490", 3), 15), (cloche(), 26), (crock(12, 11, WILLOW), 45), (bottle("1c4c40 2c7c5c 58b888 b0f0c8", 12), 58)],
        [(books(1, 4), 5), (bottle("5c3414 a0641c e0a030 ffe080", 11), 24), (jar(10, 12, "4a3a20 7c6430 b89c50 e8d488", "24406c 3c6498 6496c8 b0d4f4", 5), 32), (jar(9, 10, "2c4c2c 447438 6ca050 a8d080", "cork", 6), 44), (crock(11, 12, ramp("2c3c5c 44608c 7090b8 a8c4dc e0f0f8")), 55)],
    ]
    for y, things in zip(lv, sets):
        for th, x in things:
            if x + 10 > w - 4:
                continue
            if th is nest:
                nest(s, x + 10, y - 1, 19, rng)
            else:
                s.stamp(th, x, y - th.h + (1 if th.h > 20 else 0))
        plank(s, 1, y, w - 2, y + 2, y)
        s.line(4, y + 3, w - 5, y + 3, "#1c100f")
    plank(s, 1, lv[3], w - 2, lv[3] + 2, 9)
    r2 = random.Random(8)  # rolls of linen and roots along the bottom
    for k in range(int((w - 16) / 9)):
        ball(s, 10 + k * 9, lv[3] - 4, 4, (LINEN, WICKER, SAGE)[r2.randint(0, 2)])
        s.px(10 + k * 9, lv[3] - 4, WOOD[1])
    post(s, 0, y0 - 2, 3, y0 + h, k=3)
    post(s, w - 4, y0 - 2, w - 1, y0 + h, k=3)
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
    s = S(15, 15)
    s.line(9, 6, 13, 0, LINEN[4])
    s.line(8, 6, 12, 0, LINEN[2])
    lathe(s, 7, 6, [6, 6, 5.6, 5, 4.2, 3, 3, 4, 4.6], ramp("3c3c4c 5c5c70 84889c b4b8c4 e4e8ec"))
    s.line(1, 6, 13, 6, GREEN[3])
    s.line(3, 5, 9, 5, GREEN[4])
    return s


def candle(h=9):
    s = S(9, h + 6)
    s.rect(2, 4, 5, h + 3, LINEN[4])
    s.line(2, 4, 2, h + 3, LINEN[2])
    s.line(5, 5, 5, h, "#fff0c0", .5)
    s.px(6, 6, LINEN[4])
    s.rect(0, h + 3, 8, h + 4, "#b08838")
    s.line(0, h + 3, 8, h + 3, "#f0cc68")
    return s


def bench(w=72, h=38):
    """The bench the finds are sorted at. Its top's upper edge is at y = 24."""
    s = S(w, h + 24)
    y = 24
    s.rect(5, y + 5, w - 6, y + h - 5, "#2a1816")
    for x in (3, w - 8):
        post(s, x, y + 4, x + 4, y + h - 1, k=2)
    plank(s, 6, y + h - 13, w - 7, y + h - 11, 4)
    for k, (cx, rm) in enumerate(((17, SUN), (35, WICKER), (53, LINEN))):  # below: crate, roll, crock
        if cx + 9 > w - 8:
            continue
        if k == 1:
            for q in (-6, 2, -2):
                ball(s, cx + q, y + h - 18 - (5 if q == -2 else 0), 4, LINEN if q > 0 else SAGE)
                s.px(cx + q, y + h - 18 - (5 if q == -2 else 0), LINEN[0])
        elif k == 0:
            for q in range(-6, 7, 4):
                ball(s, cx + q, y + h - 23, 2.4, SUN)
            plank(s, cx - 9, y + h - 21, cx + 9, y + h - 18, 7)
            plank(s, cx - 9, y + h - 17, cx + 9, y + h - 14, 8)
        else:
            s.stamp(crock(14, 13, ramp("4c2820 7c4030 a86448 d09870 f0ccA0".lower())), cx - 8, y + h - 26)
    plank(s, 5, y + 5, w - 6, y + 9, 5, k=1)
    s.rect(w // 2 - 9, y + 5, w // 2 + 9, y + 9, WOOD[2])
    s.line(w // 2 - 9, y + 5, w // 2 + 9, y + 5, WOOD[1])
    s.rect(w // 2 - 1, y + 7, w // 2 + 1, y + 7, "#e8c060")
    plank(s, 0, y, w - 1, y + 4, 3, k=3)
    s.line(1, y + 1, w - 2, y + 1, WOOD[4])
    return s


def sheet(kind, w=15, h=19):
    """A pressed plant or a drawing of one, pinned up."""
    s = S(w + 2, h + 2)
    s.rect(1, 1, w, h, LINEN[3])
    s.rect(1, 1, w - 1, h - 2, LINEN[4])
    s.line(1, h, w, h, LINEN[1])
    s.px(w, h, LINEN[0])
    x, y = w // 2 + 1, h - 5
    if kind == "fern":
        s.line(x, y, x, 4, GREEN[1])
        for i in range(5):
            for sd in (-1, 1):
                s.line(x, y - 2 - i * 2, x + sd * (5 - i), y - 4 - i * 2, GREEN[2 + (sd > 0)])
    elif kind == "star":
        s.line(x, y, x, 9, SAGE[1])
        leaf(s, x, y - 1, 4, -2, SAGE)
        star(s, x, 7, 4, 0)
    elif kind == "cap":
        mushroom(s, x, y, 4, CAP)
        s.line(3, y + 1, w - 2, y + 1, GREEN[2])
    else:
        s.line(x, y, x - 1, 5, GREEN[1])
        s.line(x, y - 3, x + 4, 7, GREEN[1])
        bloom5(s, x - 1, 5, FLAXB)
        bloom5(s, x + 4, 7, FLAXB)
        leaf(s, x, y - 2, -4, -2, GREEN)
    for i in range(3, w - 2, 2):
        s.px(i, h - 2, LINEN[1])
    s.px(w // 2 + 1, 1, "#e04840")
    return s


def hat():
    s = S(29, 15)
    s.ell(0, 6, 28, 14, STRAW[1])
    s.ell(1, 5, 27, 12, STRAW[3])
    for k in range(3, 26, 3):
        s.px(k, 9 + (k % 2), STRAW[2])
        s.px(k + 1, 7, STRAW[4])
    lathe(s, 14, 0, [4, 6, 7, 7.4, 7.6, 7.8, 8, 8], STRAW, lambda u, i: -.1 if i % 2 else 0)
    s.rect(6, 6, 22, 7, BERRY[2])
    s.line(14, 6, 22, 6, BERRY[3])
    bloom5(s, 20, 5, FLAXB)
    return s


def sickle():
    s = S(22, 26)
    for i in range(160):
        a = math.radians(118 - 236 * i / 159)
        w = 3.6 * math.sin(math.pi * min(1, .10 + .90 * (1 - i / 159)) ** .8)
        for k in range(int(w * 2) + 1):
            q = 9.5 - k / 2
            s.px(10 + q * math.cos(a), 10 + q * math.sin(a), "#f8fcff" if k < 2 else "#a8bcc8" if k < w * 1.4 else "#64788c")
    for k in range(8):
        s.rect(4, 18 + k, 6, 18 + k, WOOD[3 if k % 3 else 4])
        s.px(4, 18 + k, WOOD[1])
    s.rect(4, 17, 6, 17, "#e8c060")
    return s


def rack(w=64, h=74):
    """The drying rack: slatted trays of slices and petals."""
    s, rng = S(w, h + 4), random.Random("rack")
    post(s, 6, 6, 8, h - 4, k=1)
    post(s, w - 9, 6, w - 7, h - 4, k=1)
    fills = [("m", CAP), ("s", SUN), ("p", BERRY), ("g", GREEN), ("m", LINEN)]
    for k, y in enumerate(range(10, h - 8, 15)):
        s.poly([(7, y - 3), (w - 8, y - 3), (w - 2, y + 3), (1, y + 3)], WOOD[1])
        for x in range(8, w - 7, 3):
            u = (x - w / 2) / (w / 2 - 8)
            s.line(x, y - 3, w / 2 + u * (w / 2 - 2), y + 3, WOOD[3])
        kind, rm = fills[k % 5]
        for _ in range(int(w * (.75 if kind == "p" else .4))):
            q = rng.random()
            x, yy = w / 2 + rng.uniform(-1, 1) * (w / 2 - 8 + 5 * q), y - 3 + q * 5
            if kind == "m":  # sliced caps
                s.line(x - 2, yy, x + 2, yy, rm[3])
                s.line(x - 1, yy - 1, x + 2, yy - 1, rm[4])
                s.px(x, yy + 1, LINEN[3])
            elif kind == "s":  # sun-dried rounds
                s.ell(x - 2, yy - 1, x + 2, yy + 1, rm[3])
                s.line(x - 1, yy - 1, x + 1, yy - 1, rm[4])
                s.px(x, yy, rm[1])
            elif kind == "p":
                s.px(x, yy, rng.choice(rm[1:] + PLUM[2:]))
            else:
                leaf(s, x, yy, rng.choice((-3, 3)), -1, rm, 4)
        plank(s, 0, y + 3, w - 1, y + 5, y, k=3)
        s.line(2, y + 6, w - 3, y + 6, "#1c1010")
    post(s, 0, 2, 3, h, k=3)
    post(s, w - 4, 2, w - 1, h, k=3)
    plank(s, 0, 2, w - 1, 4, 77, k=3)
    return s


def cot(w=92, h=34):
    """The forager's bed: patched quilt, pillow, a pack at its foot."""
    s, rng = S(w, h + 18), random.Random("cot")
    y = 18
    plank(s, 2, y + 15, w - 3, y + 19, 1)
    for x in (4, w - 9):
        post(s, x, y + 6 if x == 4 else y - 2, x + 4, y + h - 2, k=2)
    cols = [ramp("4c1c20 7c2c2c b04c3c d88860"), ramp("1c3828 2c5c3c 4c8858 98c088"), ramp("5c4020 8c6830 c09848 ecd080"), ramp("24345c 3c5890 6888c0 b0ccec")]
    for x in range(3, w - 8):  # quilt over the edge, its squares
        top = y + 4 + 1.6 * math.sin(x * .09) - (2 if x > w - 34 else 0)
        for yy in range(int(top), y + 17 + int(1.5 * math.sin(x * .3))):
            i, j = (x + (yy - y) // 5) // 9, (yy - y + 40) // 6
            rm = cols[(i * 3 + j * 5) % 4]
            seam = (x + (yy - y) // 5) % 9 == 0 or (yy - y + 40) % 6 == 0
            k = 3 if yy < top + 1 else 2 if yy < top + 5 else 1
            s.px(x, yy, rm[max(0, k - seam)] if not (seam and (x + yy) % 3 == 0) else LINEN[3])
    ball(s, w - 20, y + 1, 11, LINEN, 0, 5)
    s.line(w - 28, y + 2, w - 13, y + 3, LINEN[2])
    return s


def pack():
    s = S(29, 34)
    lathe(s, 13, 8, [9, 10, 10.6] + [11] * 16 + [10.6, 10, 9], ramp("2c2c1c 48482c 686840 8c8c58 b4b47c"), lambda u, i: -.12 if i in (12, 13) else 0)
    lathe(s, 13, 5, [7, 9, 10.4, 11, 11.4, 11.4, 11.2, 10.8, 10], ramp("3c2418 603c24 8c5c34 b88448 dcb070"))
    ball(s, 13, 4, 12, SAGE, 0, 3.4)  # the bedroll strapped on top
    for x in (6, 20):
        s.line(x, 1, x, 22, WOOD[1])
        s.rect(x - 1, 17, x + 1, 19, "#e8c060")
    s.rect(8, 21, 18, 27, ramp("48482c 686840 8c8c58")[0])
    s.rect(8, 20, 18, 22, "#8c5c34")
    s.line(24, 20, 27, 31, "#a8b8c0")
    return s


def stool():
    s = S(24, 20)
    for x0, x1 in ((4, 1), (19, 22), (12, 12)):
        s.line(x0, 5, x1, 19, WOOD[3])
        s.line(x0 + 1, 5, x1 + 1, 19, WOOD[1])
    s.ell(1, 1, 22, 7, WOOD[1])
    s.ell(1, 0, 22, 5, WOOD[4])
    s.line(5, 2, 17, 2, WOOD[3])
    return s


def kettle():
    s = S(19, 16)
    rm = ramp("1c3450 2c5478 4480a8 78b4d0 d0f0fc")
    s.d.arc((4, 0, 14, 12), 180, 360, fill=c(WOOD[2]) + (255,))
    lathe(s, 9, 5, [3, 4.6, 5.6, 6.2, 6.6, 6.6, 6.4, 6, 5.4], rm)
    s.line(15, 9, 18, 5, rm[3])
    s.line(15, 10, 18, 6, rm[1])
    s.px(9, 4, rm[4])
    return s


def lantern():
    """(sprite, x of its hook). The flame is drawn per frame."""
    s = S(17, 27)
    B = ramp("3c2418 6c4418 a87028 dca040 ffe08c")
    s.d.arc((4, 0, 12, 9), 180, 360, fill=c(B[2]) + (255,))
    s.poly([(4, 8), (12, 8), (10, 4), (6, 4)], B[2])
    s.line(9, 4, 12, 8, B[4])
    s.rect(2, 8, 14, 9, B[3])
    s.line(2, 10, 14, 10, B[1])
    s.rect(3, 11, 13, 21, "#e88c30", .7)
    s.rect(4, 13, 12, 21, "#ffb848", .8)
    s.rect(6, 14, 10, 21, "#ffe088", .9)
    for x in (3, 13):
        s.line(x, 10, x, 22, B[2])
    s.line(8, 10, 8, 11, B[1])
    s.rect(2, 22, 14, 23, B[3])
    s.line(2, 22, 14, 22, B[4])
    s.rect(4, 24, 12, 25, B[1])
    return s


def robin(peck, blink=False):
    s = S(15, 13)
    y = 3 if peck else 0
    B, R = ramp("3c2c24 6c5038 987450 c8a478"), ramp("b03818 f0602c ffa060")
    s.poly([(0, 6 - y), (1, 5 - y), (5, 6), (4, 8)], B[1])  # tail
    ball(s, 6, 7, 4, B, 0, 3)
    s.line(3, 6, 7, 8, B[0])
    s.line(3, 7, 6, 9, B[1])
    s.ell(7, 1 + y, 12, 6 + y, B[2])
    s.line(8, 1 + y, 11, 1 + y, B[3])
    s.ell(8, 3 + y, 12, min(10, 9 + y), R[1])
    s.line(11, 4 + y, 12, 6 + y, R[2])
    s.line(6, 10, 8, 10, LINEN[4])
    s.px(10, 3 + y, "#14100e" if not blink else B[1])
    s.px(13, 4 + y, "#f0b040")
    s.line(6, 11, 6, 12, "#a06840")
    s.line(8, 11, 8, 12, "#a06840")
    o = S(17, 15)  # its dark outline, as the game's sprites have
    for x, y in ((0, 1), (2, 1), (1, 0), (1, 2)):
        o.im.paste((30, 20, 22, 255), (x, y), s.im.getchannel("A"))
    o.stamp(s, 1, 1)
    return o
