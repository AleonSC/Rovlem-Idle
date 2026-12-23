"""Divination's pictures (ContentDb.Divination; mockups/divination): the wisps, the energies, the omens and their signs, the
bowl they're read in, the jar, the wands, the pet and the skill's lantern. The scenes are divine_poses.py's, the places
divine_strip.py's and divine_backdrops.py's.

A wisp is a row in WISPS: its energy (KINDS: the shape), its size (0-2) and its colours, dark to bright. An omen is a row in
SIGNS: the sign's outline (filled, or None), its lines between stars, and the colours it burns in.
Only + - * / sqrt on numpy arrays, python's math for the rest, so the art check matches on any CPU."""
import math
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .beasts.clay import Clay, ramp
from .hunter import GOLD as BRASS, Icon, icon
from .shop import METALS

TAU = math.tau
INK = (18, 14, 16)


def hx(s):
    return [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) for c in s.split()]


KINDS = ("vital", "ember", "shade", "astral")
WISPS = {
    "wisp_dew": ("vital", 0, hx("1f6b4a 34a06a 6fd48c b8f4b4 f4ffe8")), "wisp_fern": ("vital", 1, hx("2c6a1e 58a02c 98d048 d4f084 fcffdc")),
    "wisp_heartwood": ("vital", 2, hx("7a5a14 5cb84c a4e85c ecf88c ffffe8")),
    "wisp_cinder": ("ember", 0, hx("7c2a18 c4501f f08a34 fcc860 fff6cc")), "wisp_vent": ("ember", 1, hx("8a1f28 d83a24 f87428 fcb83c fff4b8")),
    "wisp_magma": ("ember", 2, hx("6a1420 c42818 fc6420 ffb82c fffbd8")),
    "wisp_gloom": ("shade", 0, hx("2c2450 4c3f86 7c6cc0 b4a8ec ece6ff")), "wisp_grave": ("shade", 1, hx("173f48 2a6f70 4fa89c 94dcc4 e4fff0")),
    "wisp_veil": ("shade", 2, hx("3c1650 742c8c b050c4 e08cec fde0ff")),
    "wisp_rift": ("astral", 0, hx("1c3a8c 2f74d8 54b8fc a4e8ff f4ffff")), "wisp_star": ("astral", 1, hx("5a4a9c 8c84e0 bcc4ff e4ecff ffffff")),
    "wisp_first_light": ("astral", 2, hx("a8782c e4b44c fcdc84 fff4c4 ffffff")),
}
ENERGY = {"vital": hx("1c5a34 3a9c4c 7cd45c c8f48c f8ffdc"), "ember": WISPS["wisp_magma"][2], "shade": hx("482478 7c44b8 b078e4 dcb4fc fbf0ff"),
          "astral": WISPS["wisp_rift"][2]}
BURN = dict(ENERGY, ill=hx("5a1420 9c2430 e0483c fc9c6c ffe8cc"))
GOLD = hx("5a3a18 9a6a28 d9a544 f8d880")
STONE = hx("262a3c 3c4260 5c6488 8c94b8 bcc4dc")
TEAL = hx("1c5c6c 38a4a8 74dcd4 c0f8ec ffffff")


# ---------------------------------------------------------------- shapes, in units of the body's radius, y down

def flame():
    return [(0, -1.75), (.35, -1.05), (.72, -1.3), (.78, -.55), (1, .1), (.72, .82), (0, 1.1), (-.72, .82), (-1, .1), (-.7, -.45), (-.62, -1.05), (-.25, -.8)]


def drop():
    return [(.1, -1.7), (.5, -.75), (.92, .05), (.74, .76), (0, 1.08), (-.74, .76), (-.92, .05), (-.42, -.75)]


def hood():
    return [(0, -1.25), (.62, -.95), (.95, -.15), (.9, .7), (1.05, 1.6), (.55, 1.15), (.22, 1.85), (-.12, 1.2), (-.55, 1.7), (-.62, 1.05), (-1.05, 1.35), (-.9, .5), (-.95, -.15), (-.62, -.95)]


def star(n=4, inner=.5, r=1.75):
    out = []
    for i in range(2 * n):
        q = r if i % 2 == 0 else inner * 1.25
        out.append((q * math.sin(i * math.pi / n), -q * math.cos(i * math.pi / n)))
    return out


SHAPE = {"vital": drop, "ember": flame, "shade": hood, "astral": star}


def body(size, pts, cx, cy, r, cols, glow=5, dark=False):
    """A shape shaded by how deep inside it a pixel is (dark rim, white heart), in a dithered glow; dark: outlined like an item."""
    big = Image.new("L", (size * 4, size * 4))
    ImageDraw.Draw(big).polygon([((cx + x * r) * 4, (cy + y * r) * 4) for x, y in pts], fill=255)
    m = big.resize((size, size), Image.BOX).point(lambda v: 255 if v > 110 else 0)
    px = np.zeros((size, size, 4), np.uint8)
    yy, xx = np.mgrid[:size, :size].astype(np.float64)
    out = m
    away = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    for k in range(glow):
        out2 = out.filter(ImageFilter.MaxFilter(3))
        ring = (np.asarray(out2) > 0) & (np.asarray(out) == 0) & (away < r * 1.15 + glow + 2)
        ring &= ((xx + yy) % 2 == 0) | (k < 1)
        px[ring] = (*cols[1 if k > 1 else 2], (150, 110, 90, 64, 40, 26, 18)[k])
        out = out2
    if dark:
        px[(np.asarray(m.filter(ImageFilter.MaxFilter(3))) > 0) & (np.asarray(m) == 0)] = (*INK, 255)
    cur, depth, im = np.asarray(m) > 0, np.zeros((size, size)), m
    while cur.any():
        depth += cur
        im = im.filter(ImageFilter.MinFilter(3))
        cur = np.asarray(im) > 0
    core = np.clip(1 - np.sqrt((xx - cx) ** 2 + (yy - cy - r * .15) ** 2) / (r * 1.25), 0, 1)
    v = np.where(depth > 0, np.clip((depth - 1) / max(2.5, r * .5) * .5 + core * .62, 0, .999), -1)
    v = np.where(v >= 0, np.clip(v + ((xx + yy) % 2) * .05, 0, .999), v)
    for i, c in enumerate(cols):
        px[(v >= i / 5) & (v < (i + 1) / 5)] = (*c, 255)
    return Image.fromarray(px, "RGBA")


def spark(d, x, y, c, big=False):
    x, y = int(math.floor(x + .5)), int(math.floor(y + .5))
    d.point([(x, y)] + ([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)] if big else []), fill=tuple(c) + (255,))


# ---------------------------------------------------------------- wisps

@lru_cache(None)
def wisp(node, t=0.0, size=44, swell=1.0, blink=False):
    """The wisp alive at time t (0-1, a loop): its flames lick, its wings beat, its ring and its motes go round. swell: how big."""
    kind, tier, cols = WISPS[node]
    k = KINDS.index(kind)
    r = (7.2, 8.4, 9.6)[tier] * (.9 if k == 3 else 1) * swell
    cx, cy = size / 2, size / 2 + (2 if k < 2 else -3 if k == 2 else 0)
    im = Image.new("RGBA", (size, size))
    d = ImageDraw.Draw(im)
    w = TAU * t

    def orbit(a, R, sq=.38):
        return round(cx + R * math.cos(a)), round(cy + R * sq * math.sin(a))
    ring = r * (1.95 + .05 * math.sin(w))
    if tier == 2:  # the greatest have a ring, its far half behind them
        for i in range(60):
            a = math.pi + math.pi * i / 60
            d.point(orbit(a, ring), fill=cols[4 if (a / TAU * 3 - t * 3) % 1 < .12 else 2] + (255,))
    if k == 0:  # leaf wings
        beat = .16 * math.sin(w * 2)
        for s in (-1, 1):
            for j in range(1 + (tier > 0)):
                x0, y0, L = cx + s * r * .8, cy + r * (.1 + j * .5), r * (1.05 - j * .25)
                up = 1 + beat * (1 - j * .5)
                d.polygon([(x0, y0), (x0 + s * L * .45, y0 - L * .75 * up), (x0 + s * L, y0 - L * (.95 - j * .5) * up), (x0 + s * L * .75, y0 - L * .1 * up)], fill=cols[1] + (255,))
                d.line([(x0, y0), (x0 + s * L * .85, y0 - L * (.8 - j * .4) * up)], fill=cols[3] + (255,))
    if k != 3:
        pts = SHAPE[kind]()
        lick = [.11 * math.sin(w * (2 if k == 1 else 1) + i * 2.1) for i in range(len(pts))]
        if k == 2:  # its rags trail, the hood stays
            pts = [(x + (q * 1.3 if y > .6 else 0), y + (q if y > .6 else 0)) for (x, y), q in zip(pts, lick)]
        else:
            pts = [(x + (q if y < -.4 else 0), y + (q * 1.2 if y < -.4 else 0)) for (x, y), q in zip(pts, lick)]
    else:
        pts = star(4 if tier == 0 else 8, .5 if tier == 0 else .62, (1.8 if tier else 1.7) * (1 + .06 * math.sin(w * 2)))
        if tier:
            pts = [(x * (.72 if i % 4 == 2 else 1), y * (.72 if i % 4 == 2 else 1)) for i, (x, y) in enumerate(pts)]
    im.alpha_composite(body(size, pts, cx, cy, r, cols))
    d = ImageDraw.Draw(im)
    for s in (-1, 1):  # two small eyes
        ex, ey = round(cx - .5 + s * r * .33), round(cy + r * .12)
        d.rectangle((ex, ey + (1 if blink else 0), ex, ey + 1 + (tier > 1 and not blink)), fill=(cols[0] if k != 2 else (24, 14, 36)) + (255,))
    if tier == 2:
        for i in range(60):
            a = math.pi * i / 60
            d.point(orbit(a, ring), fill=cols[4 if (a / TAU * 3 - t * 3) % 1 < .12 else 3 if 15 < i < 45 else 2] + (255,))
    for i in range(3 + tier * 2):  # motes
        a = i * 2.4 + k + .7 + (w if i % 2 else -w)
        R = r * (1.75 + .3 * (i % 2))
        spark(d, cx + R * math.cos(a) - .5, cy + R * .95 * math.sin(a) - .5, cols[3 + i % 2], i % 3 == 0 and math.sin(w * 2 + i) > -.5)
    return im


# ---------------------------------------------------------------- energies, the jar, the lantern

def energy(kind):
    """An energy: its sign, burning, with a dark edge like every item."""
    cols, k = ENERGY[kind], KINDS.index(kind)
    leaf = [(-.95, 1.05), (-1.05, .1), (-.55, -.85), (.45, -1.35), (1.25, -1.45), (1.3, -.5), (.85, .5), (0, 1.0), (-.6, .95), (-1.0, 1.4)]
    arc = lambda a, b, n: [a + (b - a) * i / (n - 1) for i in range(n)]
    moon = [(1.35 * math.cos(a), math.sin(a) * 1.35) for a in arc(.75, 5.55, 16)] + [(.45 + .95 * math.cos(a), .95 * math.sin(a)) for a in arc(5.2, 1.1, 14)]
    pts = [leaf, flame(), moon, star(4, .5, 1.75)][k]
    im = body(32, pts, 15.5 + (2 if k == 2 else 0), 16 + (2 if k == 1 else 0), 8.6 if k != 2 else 9.4, cols, 0, True)
    d = ImageDraw.Draw(im)
    if k == 0:  # its veins
        d.line([(8, 25), (14, 18), (24, 6)], fill=cols[0] + (255,))
        d.line([(15, 17), (13, 11)], fill=cols[1] + (255,))
        d.line([(17, 15), (23, 15)], fill=cols[1] + (255,))
    for x, y, b in ((4, 6, 1), (27, 26, 1), (28, 10, 0), (5, 21, 0)):
        spark(d, x, y, cols[3], b)
    return im


def jar(cols, fill=.6, lid=True, slosh=0, glow=0.0):
    """The jar the light goes in, 18 x 22: fill 0-1, slosh: how far its surface tips; lid off: open at the neck."""
    im = Image.new("RGBA", (18, 22))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((1, 5, 16, 21), 3, fill=(38, 48, 60, 235), outline=INK + (255,))
    if fill > 0:
        for x in range(3, 15):
            top = int(20 - 13 * fill + slosh * (x - 8.5) / 6 + .5)
            d.line((x, top, x, 19), fill=cols[1] + (255,))
            d.line((x, top, x, min(19, top + 1)), fill=cols[4 if glow > .5 else 3] + (255,))
            if 5 <= x <= 11 and top + 4 < 18:
                d.line((x, top + 4, x, 18), fill=cols[3 if glow > .5 else 2] + (255,))
        top = int(20 - 13 * fill)
        for i, (x, y) in enumerate(((7, 6), (10, 5), (8, 10), (12, 9), (5, 8))):
            if top + y < 19:
                d.point((x, top + y), fill=cols[4] + (255,))
    d.line((3, 7, 3, 16), fill=(220, 236, 244, 255))
    d.point((4, 7), fill=(220, 236, 244, 255))
    if lid:
        d.rectangle((4, 2, 13, 5), fill=GOLD[2] + (255,), outline=INK + (255,))
        d.line((5, 3, 12, 3), fill=GOLD[3] + (255,))
    else:
        d.rectangle((4, 4, 13, 6), fill=(70, 86, 100, 255), outline=INK + (255,))
        d.line((5, 5, 12, 5), fill=(24, 30, 40, 255))
        d.point((5, 5), fill=(220, 236, 244, 255))
    return im


def lantern():
    """The skill's sign: a wisp in a lantern."""
    im = Image.new("RGBA", (32, 32))
    d = ImageDraw.Draw(im)
    ink, g = INK + (255,), [c + (255,) for c in GOLD]
    d.arc((10, 0, 21, 11), 180, 360, fill=g[2], width=2)
    d.polygon([(8, 9), (12, 5), (19, 5), (23, 9)], fill=g[2], outline=ink)
    d.line((12, 6, 19, 6), fill=g[3])
    d.rectangle((7, 9, 24, 27), fill=(24, 30, 44, 255), outline=ink)
    im.alpha_composite(body(32, drop(), 15.5, 19.5, 5.4, TEAL, glow=4))
    d = ImageDraw.Draw(im)
    for x in (7, 23):
        d.rectangle((x, 9, x + 1, 27), fill=g[1])
        d.line((x, 9, x, 27), fill=g[3])
    d.rectangle((5, 27, 26, 30), fill=g[1], outline=ink)
    d.line((6, 28, 25, 28), fill=g[3])
    d.rectangle((6, 8, 25, 10), fill=g[1])
    d.line((6, 8, 25, 8), fill=g[3])
    for x, y in ((2, 6), (29, 13), (2, 20)):
        spark(d, x, y, TEAL[3], True)
    return im


# ---------------------------------------------------------------- omens: a sign each, drawn as a constellation

def arcpts(cx, cy, rx, ry, a, b, n):
    return [(cx + rx * math.cos(a + (b - a) * i / (n - 1)), cy + ry * math.sin(a + (b - a) * i / (n - 1))) for i in range(n)]


RAVEN = [(-1, -.3), (-.68, -.62), (-.36, -.68), (-.1, -.42), (.3, -.12), (1, .52), (.5, .5), (.2, .62), (-.2, .5), (-.48, .1), (-.55, -.22), (-1, -.3)]
SHOOT = [(x * .72 + .22, y * .72 - .22) for x, y in star(4, .32, 1.05)]
# omen: (what's filled, or None; lines, whose points are stars; colours)
SIGNS = {
    "omen_plenty": (None, [[(0, 1), (0, -1)], [(-.12, 1), (-.2, .3), (-.72, -.62)], [(.12, 1), (.2, .3), (.72, -.62)], [(-.3, .42), (.3, .42)]] +
                    [[(x, y), (x + s * .24, y - .2)] for x, y in ((0, -.05), (0, -.38), (0, -.7)) for s in (-1, 1)] +
                    [[(c * x, y), (c * (x + a), y - b)] for c in (-1, 1) for x, y in ((.36, -.02), (.53, -.32)) for a, b in ((.3, .02), (-.02, .3))], "vital"),
    "omen_vein": ([(-.95, -.3), (-.5, -.8), (.5, -.8), (.95, -.3), (0, .95)],
                  [[(-.95, -.3), (-.5, -.8), (.5, -.8), (.95, -.3), (0, .95), (-.95, -.3)], [(-.95, -.3), (.95, -.3)], [(-.5, -.8), (-.35, -.3), (0, .95), (.35, -.3), (.5, -.8)], [(-.35, -.3), (0, -.8), (.35, -.3)]], "ember"),
    "omen_unseen": (None, [arcpts(0, -.25, 1, .7, math.pi, 0, 9), arcpts(0, -.33, .98, .62, math.pi, 0, 9)]
                    + [[(x, y), (x * 1.3, y + .42)] for x, y in ((-.74, .2), (-.38, .38), (0, .43), (.38, .38), (.74, .2))] + [arcpts(0, -.1, .85, .85, math.pi * 1.22, math.pi * 1.78, 5)], "shade"),
    "omen_beast": ([(-.3, .02), (.3, .02), (.26, .5), (.1, .98), (-.1, .98), (-.26, .5)], [[(-.3, .02), (.3, .02), (.26, .5), (.1, .98), (-.1, .98), (-.26, .5), (-.3, .02)]] +
                   [l for c in (-1, 1) for l in ([(c * .2, .02), (c * .42, -.36), (c * .95, -.52), (c * .9, -.98)], [(c * .42, -.36), (c * .3, -.92)], [(c * .68, -.44), (c * .62, -.95)], [(c * .3, .1), (c * .66, .0)])], "vital"),
    "omen_ill": (RAVEN[:-1], [RAVEN, [(-.2, .02), (.2, .3), (.55, .42)], [(-.02, .56), (-.02, .95), (-.24, .95)], [(.2, .6), (.2, .95), (0, .95)]], "ill"),
    "omen_star": (SHOOT, [SHOOT + SHOOT[:1], [(-.12, .08), (-.92, .72)], [(.04, .28), (-.5, .95)], [(-.28, -.14), (-1, .3)]], "astral"),
}


def ember(n):
    """The colours an omen burns in."""
    return BURN[SIGNS[n][2]]


def sign(n, size=36, r=13, k=1.0, flare=False):
    """The omen's sign. k: how much of it shows, a line after the other; flare: all of it alight."""
    inside, lines, _ = SIGNS[n]
    cols, c = ember(n), size / 2 - .5
    at = lambda p: (int(math.floor(c + p[0] * r + .5)), int(math.floor(c + p[1] * r + .5)))
    im = Image.new("RGBA", (size, size))
    d = ImageDraw.Draw(im)
    if inside and k > .6:
        d.polygon([at(p) for p in inside], fill=cols[2 if flare else 1] + (int(120 * min(1, (k - .6) / .4)) + (60 if flare else 0),))
    legs = [(l, i) for l in lines for i in range(len(l) - 1)]
    todo = k * len(legs)
    for j, (l, i) in enumerate(legs):
        q = min(1.0, todo - j)
        if q <= 0:
            break
        a, b = l[i], l[i + 1]
        d.line([at(a), at((a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q))], fill=cols[3 if flare else 2] + (255,))
    seen = 0
    for l in lines:  # the stars it runs between
        for i, p in enumerate(l):
            if seen + i <= todo + .001 and (len(l) < 9 or i % 2 == 0):
                d.point(at(p), fill=cols[4] + (255,))
        if seen + len(l) - 1 <= todo + .001 and 2 < len(l) < 9:
            spark(d, *at(l[-1]), cols[4], True)
        seen += len(l) - 1
    return im


def medallion(n):
    """The omen as a picture: its sign in a bowl of night with a gold rim, 44 x 44."""
    im = Image.new("RGBA", (44, 44))
    d, cols = ImageDraw.Draw(im), ember(n)
    d.ellipse((1, 1, 42, 42), fill=INK + (255,))
    d.ellipse((2, 2, 41, 41), fill=GOLD[1] + (255,))
    d.arc((2, 2, 41, 41), 180, 300, fill=GOLD[3] + (255,))
    d.ellipse((4, 4, 39, 39), fill=INK + (255,))
    d.ellipse((5, 5, 38, 38), fill=(17, 20, 44, 255))
    for i in range(16):
        a, q = i * 2.4, 4 + (i * 37 % 12)
        d.point((int(21.5 + q * math.cos(a)), int(21.5 + q * math.sin(a))), fill=(92, 104, 168, 255))
    d.arc((6, 6, 37, 37), 20, 160, fill=cols[1] + (255,))
    im.alpha_composite(sign(n, 44, 12))
    return im


def bowl(cols, t=0.0, lit=1.0):
    """The scrying bowl on its foot, 36 x 24: the water in it lit by the energy, ripples running out."""
    im = Image.new("RGBA", (36, 24))
    d = ImageDraw.Draw(im)
    S, ink = [c + (255,) for c in STONE], INK + (255,)
    d.rectangle((14, 13, 21, 20), fill=S[1], outline=ink)
    d.line((15, 14, 15, 19), fill=S[2])
    d.rectangle((9, 19, 26, 23), fill=S[2], outline=ink)
    d.line((10, 20, 25, 20), fill=S[3])
    d.pieslice((1, -8, 34, 16), 0, 180, fill=S[1], outline=ink)
    d.arc((3, -7, 32, 14), 30, 150, fill=S[0], width=2)
    d.arc((3, -7, 32, 14), 120, 165, fill=S[2], width=1)
    d.ellipse((1, 0, 34, 9), fill=GOLD[2] + (255,), outline=ink)
    d.arc((2, 1, 33, 8), 180, 330, fill=GOLD[3] + (255,))
    d.ellipse((4, 2, 31, 7), fill=cols[0 if lit < .3 else 1] + (255,))
    if lit > .3:
        q = (t % 1) * 6
        for u in (q, q + 6):
            w = u * 1.15
            if w < 13:
                d.arc((17.5 - w, 4.5 - w * .19, 17.5 + w, 4.5 + w * .19), 0, 360, fill=cols[3 if u < 6 else 2] + (255,))
        d.line((13, 4, 22, 4), fill=cols[4 if lit > .8 else 3] + (255,))
    for x in (9, 17, 25):
        d.rectangle((x, 10, x + 1, 11), fill=GOLD[2] + (255,))
        d.point((x, 10), fill=GOLD[3] + (255,))
    return im


# ---------------------------------------------------------------- the rank's bowl, the wands, the pet

def scrying_bowl():
    """The rank's workplace item: the bowl, a sign's stars over it."""
    im = Image.new("RGBA", (32, 32))
    d = ImageDraw.Draw(im)
    S, ink, T = [c + (255,) for c in STONE], INK + (255,), [c + (255,) for c in TEAL]
    d.rectangle((13, 22, 18, 27), fill=S[2], outline=ink)
    d.rectangle((8, 27, 23, 31), fill=S[2], outline=ink)
    d.line((9, 28, 22, 28), fill=S[3])
    d.pieslice((1, 3, 30, 25), 0, 180, fill=S[2], outline=ink)
    d.arc((3, 4, 28, 23), 20, 110, fill=S[1], width=3)
    d.arc((3, 4, 28, 23), 125, 165, fill=S[4], width=1)
    d.ellipse((1, 9, 30, 18), fill=GOLD[2] + (255,), outline=ink)
    d.arc((2, 10, 29, 17), 180, 330, fill=GOLD[3] + (255,))
    d.ellipse((4, 11, 27, 16), fill=T[1])
    d.arc((8, 12, 23, 15), 0, 360, fill=T[2])
    d.line((13, 13, 18, 13), fill=T[4])
    for x in (7, 15, 23):
        d.rectangle((x, 20 if x == 15 else 19, x + 1, 21 if x == 15 else 20), fill=GOLD[3] + (255,))
    d.line([(6, 7), (12, 3), (19, 6), (25, 1)], fill=T[1])
    for x, y, q in ((6, 7, False), (12, 3, True), (19, 6, True), (25, 1, False)):
        spark(d, x, y, TEAL[3], q)
        spark(d, x, y, TEAL[4])
    return im


def wand(metal):
    """The shop's tool: a wand bound in the tier's metal, a wisp's light caught at its tip."""
    m, w, g = ramp(metal), ramp("#2c1a14", "#54321f", "#7e4e2e", "#a87044", "#d09a64"), ramp("#1c5c6c", "#38a4a8", "#74dcd4", "#c0f8ec", "#ffffff")

    def draw(c):
        c.limb([(-11, 3, 2.2), (4, 19, 1.7)], w)
        for k in (.18, .42):
            x, y = -11 + 15 * k, 3 + 16 * k
            c.limb([(x - 1.6, y + 1.6, 1.2), (x + 1.6, y - 1.6, 1.2)], BRASS, edge=0)
        c.ball(-11.6, 2.6, 2.9, 2.9, m)
        c.limb([(1, 16, 2.6), (5, 20, 3)], m)
        for s in (-1, 1):  # claws round the light
            c.curve([(5, 20, 1.6), (6.5 + s * 5 - .5, 21.5 - s * 5 + .5, 1.5), (8.6 + s * 3.2, 26 - s * 3.2, .8)], m)
        c.plate([(8, 29.6), (12.4, 25), (9, 20.4), (5, 24)], g, bevel=1.6)
        c.spark(13, 30, "#c0f8ec", 1.2)
        c.spark(-1, 27, "#c0f8ec", .7)
        c.spark(14, 17, "#c0f8ec", .7)
    return icon(draw, "#c0f8ec")


def mote():
    """Mote: a tame wisp, a bell on its collar."""
    im = Image.new("RGBA", (32, 32))
    pts = [(.18, -1.75), (.42, -1.0), (.95, -.1), (.86, .72), (.3, 1.05), (-.3, 1.05), (-.86, .72), (-.95, -.1), (-.42, -.95), (-.2, -1.3)]
    d = ImageDraw.Draw(im)
    for s in (-1, 1):  # little arms of light
        d.line((15.5 + s * 8, 19, 15.5 + s * 11, 16), fill=TEAL[1] + (255,), width=2)
        d.point((int(15.5 + s * 11.5), 15), fill=TEAL[3] + (255,))
    im.alpha_composite(body(32, pts, 15.5, 17.5, 8.8, TEAL, glow=3, dark=True))
    d = ImageDraw.Draw(im)
    for x in (12, 18):  # big eyes, a glint in each, and a smile
        d.rectangle((x, 15, x + 1, 18), fill=(18, 40, 52, 255))
        d.point((x, 15), fill=(255, 255, 255, 255))
    d.line((15, 20, 16, 20), fill=(28, 92, 108, 255))
    for x in (10, 20):
        d.line((x, 19, x + 1, 19), fill=(248, 172, 176, 255))
    for x in range(9, 23):  # the collar
        y = 23 + (1 if 12 <= x <= 19 else 0)
        d.line((x, y, x, y + 1), fill=(170, 60, 72, 255))
        d.point((x, y), fill=(222, 96, 92, 255))
    d.ellipse((14, 24, 17, 28), fill=GOLD[2] + (255,), outline=INK + (255,))
    d.point((15, 25), fill=GOLD[3] + (255,))
    for x, y, b in ((4, 7, True), (27, 9, True), (25, 3, False), (6, 28, False)):
        spark(d, x, y, TEAL[3], b)
    return im


def bar(w, h, sky):
    """The fallback bar: standing stones on a hill under the stars, wisps about them; the bar tiles, so it wraps."""
    im = Image.new("RGBA", (w, h))
    d, tau = sky(im, ["#0c0f28", "#161c44", "#20265a", "#34326e"]), TAU / w
    for i in range(34):
        x, y = i * 37 % w, i * i * 7 % 27
        d.point((x, y), fill=((110, 118, 190), (170, 178, 230), (240, 244, 255))[i % 3] + (255,))
    for x in range(w):
        d.line((x, int(29 + 3 * math.sin(x * tau * 2 + 1)), x, h), fill=(28, 30, 66, 255))
    for x, q, b in ((10, 20, 7), (34, 25, 8), (58, 17, 7), (86, 23, 8), (112, 19, 7)):
        d.polygon([(x, 41), (x + 1, 43 - q), (x + 3, 41 - q), (x + b - 2, 42 - q), (x + b, 41)], fill=STONE[1] + (255,), outline=(16, 18, 36, 255))
        d.line((x + 2, 40, x + 3, 43 - q), fill=STONE[3] + (255,))
        d.point([(x + b // 2 + 1, 41 - q // 2), (x + b // 2, 42 - q // 2), (x + b // 2 + 1, 44 - q // 2)], fill=TEAL[2] + (255,))
    for x in range(w):
        y = int(40 + 1.4 * math.sin(x * tau * 3))
        d.line((x, y, x, h), fill=(20, 34, 40, 255))
        d.point((x, y), fill=(58, 96, 88, 255))
        if x * 7 % 5 == 0:
            d.point((x, y - 1), fill=(44, 76, 72, 255))
    for x, y, c in ((24, 30, ENERGY["vital"]), (74, 26, ENERGY["astral"]), (102, 32, ENERGY["shade"])):
        d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=c[1] + (255,))
        d.rectangle((x - 1, y - 1, x + 1, y + 1), fill=c[3] + (255,))
        d.point((x, y), fill=(255, 255, 255, 255))
        d.point((x, y - 3), fill=c[2] + (255,))
    return im


def _icon(fn, *a):
    return Icon(lambda: fn(*a))


SUBJECTS = {
    **{"energy_" + k: ("Items", _icon(energy, k)) for k in KINDS}, "scrying_bowl": ("Items", _icon(scrying_bowl)),
    "divination": ("Skills", _icon(lantern)), "pet_divination": ("Pets", _icon(mote)),
    **{"divination_tool_" + m: ("Upgrades", wand(col)) for m, col in METALS.items()},
    **{n: ("Nodes", Icon(lambda n=n: wisp(n).crop((4, 4, 40, 40)))) for n in WISPS},
    **{n: ("Nodes", _icon(medallion, n)) for n in SIGNS},
}
