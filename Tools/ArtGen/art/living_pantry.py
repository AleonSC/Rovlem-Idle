"""Cooking's pantry in living light (Settings → Living light; mockups/cooking-fancy), at the detail of Sailing's and
Woodcutting's places: two walnut dressers of preserves, the round window in the damask wall, candle sconces, the rail of
herbs, garlic and a ham, the counter with a loaf, a bowl of apples and a steaming pie, and a mouse out for a bite of cheese.
Wide 432x150, tall 144x256, a 48-frame loop at each look (night, dawn, day, dusk) that LivingLooks.cs cross-fades by the
hour; living_looks.py and living_tall.py hand it on. What stands on the shelves is in living_pantry_goods.py, the canvas and
the light in living_pantry_kit.py. Only + - * / sqrt floor on numpy, so the art check matches on any CPU. The still pantry
(living light off) is pantry.py's."""

import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import living_pantry_goods as g
from .living_pantry_kit import TAU, Light, Pad, c, dsin, finish, grain, light, mix, smooth

N = 48
SIZE = {False: (432, 150), True: (144, 256)}
WALNUT, WALNUT_DK, WALNUT_LT, GOLD = "#6e4224", "#3c2212", "#a26c3c", "#d8a840"
# look: ambient, the window's colour, its strength on the room, the shaft's strength, its lean (px across per px down),
# the candles' strength, the lanterns'
LOOKS = {
    "night": ((.34, .37, .56), (.52, .66, 1.0), .50, .75, .30, 1.30, 1.25),
    "dawn": ((.50, .45, .53), (1.0, .76, .60), .62, 1.15, .62, .70, .60),
    "day": ((.70, .67, .60), (1.0, .95, .80), .78, .95, .24, .30, 0),
    "dusk": ((.45, .35, .40), (1.0, .56, .30), .72, 1.25, -.62, .95, 1.0),
}


class Lay:
    """Where everything stands."""

    def __init__(self, tall):
        self.w, self.h = SIZE[tall]
        self.tall = tall
        self.cx = self.w // 2
        if tall:
            self.wy, self.wr = 48, 17
            self.bays = ((-4, 33, 1), (110, 147, -1))  # left, right, which way the middle is
            self.shelves = (42, 82, 122, 162)
            self.rail, self.counter = 100, 200
            self.sconce, self.flame = (41, 102), 50
            self.table = (34, 109)
        else:
            self.wy, self.wr = 35, 18
            self.bays = ((0, 150, 1), (281, 431, -1))
            self.shelves = (40, 78, 116)
            self.rail, self.counter = 64, 122
            self.sconce, self.flame = (self.cx - 44, self.cx + 43), 30
            self.table = (151, 280)


# ------------------------------------------------------------------ the room

def wall(p, L):
    """Green damask: an ogee lattice with a palmette in each, a gold thread through it."""
    y, x = np.mgrid[0:p.h, 0:p.w].astype(np.float64)
    tw, th = 26, 36
    base = c("#2f4a3a")[None, None] * (.92 + .16 * grain(p.w, p.h, 3, 1.2, 5))[..., None]
    row = np.floor(y / (th / 2))
    pat, hi, gold = np.zeros((p.h, p.w), bool), np.zeros((p.h, p.w), bool), np.zeros((p.h, p.w), bool)
    v = (y % th) / th
    tri = np.abs(2 * v - 1)
    s = tri * tri * (3 - 2 * tri)
    for sgn in (0, 1):
        xx = (x - L.cx + sgn * tw / 2) % tw - tw / 2
        edge = np.abs(np.abs(xx) - (s if sgn == 0 else 1 - s) * tw / 2)
        if sgn == 0:
            pat |= edge < 1.25
            gold |= (edge < .5) & ((y.astype(int)) % 3 != 0)
    for ox, oy in ((0, 0), (tw / 2, th / 2)):  # palmettes
        xx = np.abs((x - L.cx + ox + tw / 2) % tw - tw / 2)
        yy = (y + oy) % th - th / 2 + (0 if oy else 0)
        for a, bb, rx, ry in ((0, -4.5, 1.6, 4.2), (3.1, -2.2, 1.5, 3.4), (5.2, 1.0, 1.4, 2.4), (0, 3.6, 2.0, 1.9)):
            q = ((xx - a) / rx) ** 2 + ((yy - bb) / ry) ** 2
            pat |= q <= 1
            hi |= (q <= .34)
        pat |= (xx < .7) & (yy > 3) & (yy < 9)
    col = np.where(pat[..., None], base * 1.20 + np.array([3, 4, 0]), base)
    col = np.where(hi[..., None], base * 1.38 + np.array([8, 9, 0]), col)
    col = np.where(gold[..., None], c("#635f3a"), col)
    p.put(0, 0, np.ones((p.h, p.w), bool), col, gl=np.where(pat, .10, 0.0))


def tiles(p, x0, x1, y0, y1, s=11):
    """Glazed kitchen tiles over the counter: cream, some with a little blue painting."""
    p.rect(x0, y0, x1, y1, "#7c7462")
    r = random.Random(4)
    for j, y in enumerate(range(y1 - s + 1, y0 - s, -s)):
        for i, x in enumerate(range(x0 + (x1 - x0 + 1) % s // 2 - s, x1 + 1, s)):
            k = r.uniform(.88, 1.04)
            a, b, t, u = max(x0, x), min(x1, x + s - 2), max(y0, y), y + s - 2
            if b < a or u < t:
                continue
            p.rect(a, t, b, u, c("#b9ac8e") * k, gl=.55)
            p.rect(a, t, b, t, c("#d2c6a8") * k, ny=-.5, gl=.55)
            p.rect(b, t, b, u, c("#978a6e") * k, nx=.5, gl=.55)
            if (i + j) % 2 == 0 and b - a == s - 2 and u - t == s - 2:
                m, n = a + s // 2 - 1, t + s // 2 - 1
                bl, lb = "#4a689c", "#8296ae"
                kind = (i * 3 + j) % 4
                if kind == 0:  # a flower
                    for dx, dy in ((0, -2), (0, 2), (-2, 0), (2, 0)):
                        p.dot(m + dx, n + dy, bl, gl=.5)
                    for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                        p.dot(m + dx, n + dy, lb, gl=.5)
                elif kind == 1:  # a fish
                    p.line([(m - 2, n), (m + 1, n)], bl)
                    p.line([(m - 1, n - 1), (m, n - 1)], lb)
                    p.line([(m - 1, n + 1), (m, n + 1)], lb)
                    p.dot(m + 3, n - 1, bl); p.dot(m + 3, n + 1, bl); p.dot(m + 2, n, bl)
                elif kind == 2:  # a windmill
                    p.line([(m, n), (m, n + 3)], bl)
                    p.line([(m - 2, n - 2), (m + 2, n + 2)], lb)
                    p.line([(m + 2, n - 2), (m - 2, n + 2)], lb)
                    p.dot(m, n, bl)
                else:  # a bird
                    p.line([(m - 2, n + 1), (m, n + 1), (m + 2, n - 1)], bl)
                    p.dot(m - 1, n, lb); p.dot(m + 1, n + 1, lb); p.dot(m, n + 3, lb)


def bay(p, x0, x1, inward, L, rows):
    """A walnut dresser: fluted posts, a boarded back in shadow, three stocked shelves edged with lace, doors below."""
    sh = L.shelves
    foot = sh[-1]
    back = c("#33200f")
    w = x1 - x0 + 1
    for i, x in enumerate(range(x0, x1 + 1, 9)):  # the boarded back
        p.wood(x, 0, min(x + 8, x1), foot, back * (.88 + .1 * ((i * 7) % 4)), seed=40 + i, across=False, amt=.42, gl=.05)
        p.rect(x, 0, x, foot, back * .52)
        p.rect(x + 1, 0, x + 1, foot, back * 1.25, nx=-.3)
    p.wood(x0, foot + 1, x1, foot + 8, c(WALNUT_DK) * .9, seed=2 + x0)  # the frieze under the last shelf
    for i, y in enumerate(sh):  # dark right under each board, and in the corners
        prev = -30 if i == 0 else sh[i - 1] + 6
        yy = np.arange(p.h)[:, None]
        k = np.where((yy >= prev) & (yy < y), 1 - .42 * np.clip(1 - (yy - prev) / 16.0, 0, 1), 1.0)
        a, b = max(0, x0), min(p.w, x1 + 1)
        p.occ[:, a:b] *= k
    post = 6 if w > 60 else 4
    inner = (x0 + post, x1 - post)
    for i, y in enumerate(sh):
        rows[i](p, inner[0] + 1, y, L)
        board(p, inner[0], inner[1], y, seed=60 + i + (0 if inward > 0 else 9))
    # below: a gold bead, two drawers or doors with raised panels and brass rings
    t = foot + 8
    p.wood(x0, t, x1, p.h - 1, WALNUT, seed=5 + x0, amt=.3)
    p.rect(x0, t, x1, t, WALNUT_LT, ny=-.6)
    p.rect(x0, t + 2, x1, t + 2, GOLD, ny=-.3, gl=.9)
    p.rect(x0, t + 3, x1, t + 3, c(WALNUT_DK) * .7)
    m = (x0 + x1) // 2
    doors = ((x0 + post + 2, m - 3), (m + 3, x1 - post - 2)) if w > 60 else ((x0 + post + 1, x1 - post - 1),)
    for a, b in doors:
        for y0, y1 in (((t + 6, p.h + 4),) if not L.tall else ((t + 6, t + 34), (t + 38, p.h + 6))):
            p.rect(a, y0, b, y1, c(WALNUT_DK) * .55)
            p.wood(a + 1, y0 + 1, b - 1, y1 - 1, c(WALNUT) * 1.08, seed=a + y0, amt=.35)
            p.rect(a + 1, y0 + 1, b - 1, y0 + 1, WALNUT_LT, ny=-.6)
            p.rect(a + 4, y0 + 4, b - 4, y1 - 3, c(WALNUT_DK) * .8)
            p.wood(a + 5, y0 + 5, b - 5, y1 - 4, c(WALNUT) * 1.25, seed=a + y0 + 1, amt=.45)
            p.rect(a + 5, y0 + 5, b - 5, y0 + 5, c(WALNUT_LT) * 1.1, ny=-.7)
            kx = (b - 3 if a < m - 10 else a + 2) if w > 60 else (a + b) // 2
            ky = y0 + (9 if w > 60 else 8)
            p.rect(kx - 1, ky, kx + 1, ky + 1, "#f0c860", gl=1, ny=-.3)
            p.line([(kx - 1, ky + 2), (kx - 2, ky + 4), (kx, ky + 6), (kx + 2, ky + 4), (kx + 1, ky + 2)], "#c89a34", gl=1)
    for a in (x0, x1 - post + 1):  # the posts
        o = p.new()
        o.wood(a, 0, a + post - 1, p.h - 1, c(WALNUT) * 1.12, seed=a + 3, across=False, amt=.35)
        for j in range(post):
            u = (j + .5) / post * 2 - 1
            o.nx[:, max(0, a + j):a + j + 1] = u * .7
        if post == 6:
            o.rect(a + 2, 0, a + 2, p.h - 1, c(WALNUT_DK), nx=.6)  # a flute
            o.rect(a + 3, 0, a + 3, p.h - 1, c(WALNUT_LT) * 1.15, nx=-.5, gl=.3)
        for y in sh:  # a carved block and a gold bead at each shelf
            o.rect(a, y - 2, a + post - 1, y + 7, WALNUT, gl=.2)
            o.rect(a, y - 2, a + post - 1, y - 2, WALNUT_LT, ny=-.6)
            o.rect(a, y + 7, a + post - 1, y + 7, WALNUT_DK, ny=.5)
            m2 = a + post / 2 - .5
            o.ball(m2, y + 2.5, post / 2 - 1, 2.4, GOLD, gl=1)
            o.dot(m2, y + 2.5, "#8a6420")
        p.comp(o, .7, (-inward * 2, 1, .4))


def board(p, x0, x1, y, seed=1):
    """A shelf: a worn top edge, a moulded lip, lace hanging off it."""
    o = p.new()
    o.wood(x0, y, x1, y + 4, c(WALNUT) * 1.15, seed=seed, amt=.5, gl=.25)
    o.rect(x0, y, x1, y, c(WALNUT_LT) * 1.18, ny=-.7, gl=.3)
    r = random.Random(seed)
    for _ in range((x1 - x0) // 14):  # wear
        a = r.randint(x0, x1 - 6)
        o.rect(a, y, a + r.randint(2, 6), y, "#d09a60", ny=-.7, gl=.3)
    o.rect(x0, y + 3, x1, y + 3, WALNUT_LT, ny=-.4, gl=.2)
    o.rect(x0, y + 4, x1, y + 4, WALNUT_DK, ny=.6)
    for i, x in enumerate(range(x0, x1 + 1)):  # lace: scallops with a hole in each and a point under it
        k = (x - x0) % 6
        n = (1, 2, 3, 3, 2, 1)[k]
        for j in range(n):
            if j == 1 and k in (2, 3):
                continue
            o.dot(x, y + 5 + j, c("#e6dcc4") * (1 - .10 * j), ny=.1)
        o.dot(x, y + 5, "#f2ead6")
    p.comp(o, 1, (0, 3, .45))


def window(p, L):
    """The round window's stone: cut blocks, a gold keystone, a moulded inner ring. The view is painted per frame."""
    cx, cy, r = L.cx, L.wy, L.wr
    y, x = np.mgrid[0:p.h, 0:p.w].astype(np.float64)
    dx, dy = x - cx, y - cy
    d = np.sqrt(dx * dx + dy * dy)
    o = p.new()
    ring = (d <= r + 7.4) & (d > r)
    n = 14
    # which block a pixel is in, and how near a joint, from the joints' directions
    best, joint = np.full(d.shape, -9.0), np.full(d.shape, 9.0)
    which = np.zeros(d.shape, int)
    for i in range(n):
        a = TAU * (i + .5) / n - TAU / 4
        q = (dx * math.cos(a) + dy * math.sin(a)) / np.maximum(d, 1)
        which = np.where(q > best, i, which)
        best = np.maximum(best, q)
        ja = TAU * i / n - TAU / 4
        off = np.abs(dx * math.sin(ja) - dy * math.cos(ja))
        side = dx * math.cos(ja) + dy * math.sin(ja) > 0
        joint = np.where(side, np.minimum(joint, off), joint)
    shade = np.array([(.86 + .24 * ((i * 5) % 7) / 6) for i in range(n)])[which]
    stone = c("#a89a82")[None, None] * (shade * (.86 + .28 * grain(p.w, p.h, 21, 1.4, 1.4)))[..., None]
    o.a |= ring
    o.rgb[ring] = stone[ring]
    f = np.clip((d - r - 3.6) / 3.6, -1, 1)
    f = f * f * f
    o.nx[ring], o.ny[ring] = (dx / np.maximum(d, 1) * f * .8)[ring], (dy / np.maximum(d, 1) * f * .8)[ring]
    j = ring & (joint < .62) & (d > r + 1.9)
    o.rgb[j] *= .52
    inner = ring & (d <= r + 1.9)
    o.rgb[inner] = c("#4e3826")
    o.nx[inner], o.ny[inner] = (dx / np.maximum(d, 1) * -.6)[inner], (dy / np.maximum(d, 1) * -.6)[inner]
    o.gl[inner] = .3
    o.box = [int(cx - r - 9), max(0, int(cy - r - 9)), int(cx + r + 10), int(cy + r + 10)]
    o.poly([(cx - 3, cy - r - 9), (cx + 3, cy - r - 9), (cx + 2, cy - r - 1), (cx - 2, cy - r - 1)], GOLD, gl=1, ny=-.3)
    o.line([(cx - 2, cy - r - 8), (cx - 1, cy - r - 2)], "#ffe6a0", gl=1, nx=-.3)
    o.ball(cx, cy - r - 5, 1.2, 1.2, "#9a2e2a", gl=1)
    p.comp(o, .5, (0, 4, .45))


def sky_view(L, look, t):
    """What the window looks out on: the kitchen garden, a cottage and the hills, in this hour's light. An RGB picture of the
    whole canvas, only its disc used."""
    w, h = L.w, L.h
    cx, cy, r = L.cx, L.wy, L.wr
    top, low, sun, hill, near, leaf, lit = {
        "day": ("#4f9fe0", "#cfeaf4", "#fff6c8", "#7fa9b0", "#6fa84a", "#3f7a34", 0),
        "dawn": ("#7f8fd0", "#ffd2a8", "#fff0c0", "#9a8cb0", "#7a9060", "#4a6448", .5),
        "dusk": ("#5a3f86", "#ff9a52", "#ffd890", "#7a4a74", "#6a5a44", "#40383a", 1),
        "night": ("#101a44", "#33508a", "#f2f0dc", "#22345e", "#1f3a44", "#142838", 1)}[look]
    im = Image.new("RGB", (w, h))
    a = np.zeros((h, w, 3))
    k = smooth(cy - r, cy + r * .5, np.arange(h).astype(np.float64))[:, None, None]
    a[:] = c(top) * (1 - k) + c(low) * k
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    T = lambda v: tuple(int(q) for q in np.clip(c(v), 0, 255))  # noqa: E731
    if look == "night":
        rr = random.Random(2)
        for i in range(26):
            x, y = cx + rr.uniform(-r, r), cy + rr.uniform(-r, r * .3)
            if math.sin(TAU * (t * (1 + i % 2) + i * .37)) > -.6:
                d.point((x, y), fill=T(mix("#7c90c8", "#ffffff", rr.random())))
    sx, sy, sr = {"day": (-5, -5, 3), "dawn": (-5, 2, 3), "dusk": (5, 2, 3), "night": (-5, -5, 3)}[look]
    if look != "night":
        for q, m in ((sr + 3, .25), (sr + 1.5, .5)):
            d.ellipse([cx + sx - q, cy + sy - q, cx + sx + q, cy + sy + q], fill=T(mix(im.getpixel((cx + sx, cy + sy - sr)), sun, m)))
    d.ellipse([cx + sx - sr, cy + sy - sr, cx + sx + sr, cy + sy + sr], fill=T(sun))
    if look == "night":
        d.ellipse([cx + sx - sr + 2, cy + sy - sr - 1, cx + sx + sr + 2, cy + sy + sr - 2], fill=T(mix(top, low, .25)))
    for i, (x0, y0, s) in enumerate(((0, -11, 1.0), (20, -5, .8), (-18, -3, .7))):  # clouds, once across a loop
        x = cx - 26 + (x0 + 26 + 52 * t) % 52
        col = mix(low, "#ffffff", .55 if look in ("day", "dawn") else .12 if look == "dusk" else 0)
        for dx, dy, rx in ((-4, 0, 3.4), (0, -1.4, 3.6), (4, 0, 3)):
            d.ellipse([x + (dx - rx) * s, cy + y0 + (dy - 1.6) * s, x + (dx + rx) * s, cy + y0 + (dy + 1.6) * s], fill=T(col))
    pts = [(cx + q, cy + 6 - 3.6 * math.sin(q * .13 + 1) - 2.4 * math.sin(q * .31)) for q in range(-r - 2, r + 3)]
    d.polygon(pts + [(cx + r + 2, cy + r + 2), (cx - r - 2, cy + r + 2)], fill=T(hill))
    d.line(pts, fill=T(mix(hill, low, .5)))
    pts = [(cx + q, cy + 10 + 2.0 * math.sin(q * .16 + 3.4)) for q in range(-r - 2, r + 3)]
    d.polygon(pts + [(cx + r + 2, cy + r + 2), (cx - r - 2, cy + r + 2)], fill=T(near))
    d.line(pts, fill=T(mix(near, sun, .4)))
    hx, hy = cx + 7, cy + 11  # a cottage, its chimney smoking
    d.rectangle([hx - 3, hy - 4, hx + 4, hy], fill=T(mix("#e8dcc0", near, .1 if look == "day" else .55 if look == "night" else .3)))
    d.polygon([(hx - 5, hy - 4), (hx - 2, hy - 8), (hx + 3, hy - 8), (hx + 6, hy - 4)], fill=T(mix("#a8482c", hill, .1 if look == "day" else .55)))
    d.rectangle([hx + 2, hy - 10, hx + 3, hy - 8], fill=T(mix("#6a5a50", hill, .3)))
    d.point((hx - 1, hy - 2), fill=(255, 214, 110) if lit else (90, 100, 110))
    d.point((hx + 2, hy - 2), fill=(255, 214, 110) if lit else (90, 100, 110))
    for i in range(5):
        q = (t * 2 + i / 5) % 1
        d.point((hx + 3 + q * 5 + math.sin(q * 6), hy - 11 - q * 8), fill=T(mix(low, "#e8e4e0", .6 * (1 - q))))
    for x, y, s in ((-12, 11, 6), (-7, 10, 4), (15, 11, 5)):  # trees, leaning a little
        sw = round(.6 * math.sin(TAU * t + x))
        d.line([(cx + x, cy + y), (cx + x, cy + y - s)], fill=T(mix(leaf, "#201010", .5)))
        d.ellipse([cx + x - s * .55 + sw, cy + y - s * 1.7, cx + x + s * .55 + sw, cy + y - s * .5], fill=T(leaf))
        d.point((cx + x + sw - 1, cy + y - s * 1.4), fill=T(mix(leaf, sun, .5)))
    for i in range(16):  # rows in the garden
        x = cx - 16 + i * 2
        d.point((x, cy + 14 + i % 2), fill=T(mix(leaf, ("#e85a4a", "#f0d050", "#f4f0f0")[i % 3], .8 if look != "night" else .25)))
    return np.asarray(im).astype(np.float64)


def glaze(p, L, look, t):
    """The view set in the window, and the leads over it."""
    cx, cy, r = L.cx, L.wy, L.wr
    v = sky_view(L, look, t)
    y, x = np.mgrid[0:p.h, 0:p.w].astype(np.float64)
    d = np.sqrt((x - cx) ** 2 + (y - cy) ** 2)
    m = d <= r + .2
    p.rgb[m] = v[m]
    p.em[m] = 1.0
    p.rgb[m & (np.abs(d - r) < 1.4)] *= .72  # the frame's shadow on the glass
    lead = (np.abs(x - cx) < .5) | (np.abs(y - cy) < .5) | (np.abs(d - r * .52) < .55)
    lead &= m
    p.rgb[lead] = c({"day": "#4a3c30", "dawn": "#4a3a44", "dusk": "#38222c", "night": "#0a0e20"}[look])


def sconce(p, sx, fy):
    """A brass back plate, an arm with a scroll, a dished pan and a candle that has run."""
    o = p.new()
    b = "#b8842e"
    o.ball(sx, fy + 14, 4.4, 6.4, b, gl=1, flat=.7)
    o.ball(sx, fy + 14, 2.4, 4.0, c(b) * .8, gl=1)
    p.comp(o, .5, (0, 4, .45))
    o = p.new()
    o.line([(sx, fy + 19), (sx - 3, fy + 18), (sx - 3, fy + 15), (sx, fy + 13)], "#d8a444", gl=1)
    o.line([(sx, fy + 19), (sx + 3, fy + 18), (sx + 3, fy + 15), (sx, fy + 13)], "#a87424", gl=1)
    o.rect(sx, fy + 11, sx, fy + 15, "#d8a444", gl=1)
    o.poly([(sx - 5, fy + 9), (sx + 5, fy + 9), (sx + 3, fy + 11), (sx - 3, fy + 11)], b, ny=.3, gl=1)
    o.rect(sx - 5, fy + 9, sx + 5, fy + 9, "#f0c460", ny=-.6, gl=1)
    o.cyl(sx - 2, fy + 1, sx + 1, fy + 8, "#efe2c2", gl=.3, em=.12)
    o.rect(sx - 2, fy + 1, sx + 1, fy + 2, "#ffe9b4", em=.6)
    o.rect(sx - 2, fy + 3, sx - 2, fy + 6, "#fff6dc", em=.15)
    o.dot(sx + 1, fy + 5, "#d8c49a"); o.dot(sx + 2, fy + 6, "#efe2c2"); o.dot(sx + 2, fy + 7, "#efe2c2")
    p.comp(o, .75, (0, 3, .35))


def flame(p, x, y, t, ph, s=1.0):
    """A candle flame, its foot at (x, y): blue at the wick, white in the middle, orange at the tip."""
    f = math.sin(TAU * (t * 3 + ph)) * .6 + math.sin(TAU * (t * 7 + ph * 2)) * .4
    h = (6 + f * 1.1) * s
    lean = .9 * math.sin(TAU * (t * 2 + ph))
    for i in range(int(h) + 1):
        q = i / h
        half = (1.7 * s) * math.sqrt(max(0, 1 - q)) * (.55 + min(1, q * 3) * .45)
        xx = x + lean * q * q
        for dx in (-2, -1, 0, 1, 2):
            if abs(dx) <= half:
                col = "#ffb040" if abs(dx) > half - .8 and half > 1 or q > .72 else "#fff6cc" if q > .15 else "#ffd880"
                p.dot(xx + dx, y - i, col, em=1)
    p.dot(x, y, "#6a7ac8", em=1)


def counter(p, L):
    """A butcher's block seen a little from above, scrubbed and scarred, tiles behind, drawers under it."""
    x0, x1 = L.table
    y = L.counter
    ty = y - 23
    o = p.new()
    tiles(o, x0, x1, ty + 3, y - 1)
    o.wood(x0, ty, x1, ty + 2, c(WALNUT) * 1.1, seed=8, gl=.25)
    o.rect(x0, ty, x1, ty, WALNUT_LT, ny=-.6)
    p.comp(o, 1, None)
    yy = np.arange(p.h)[:, None]
    p.occ[:, x0:x1 + 1] *= np.where((yy > ty + 2) & (yy < y), 1 - .30 * np.clip(1 - (yy - ty - 3) / 4.0, 0, 1) - .34 * np.clip((yy - y + 5) / 5.0, 0, 1), 1.0)
    r = random.Random(12)
    p.rect(x0, y, x1, y + 6, "#b98a54")  # the top: end-grain blocks
    x = x0 - 3
    i = 0
    while x < x1:
        bw = r.choice((8, 9, 11, 12))
        k = r.uniform(.86, 1.12)
        a, b = max(x0, x), min(x1, x + bw - 2)
        if b > a:
            p.wood(a, y, b, y + 6, c("#c4955c") * k, seed=70 + i, amt=.30, gl=.22)
            p.rect(b + 1, y, min(x1, b + 1), y + 6, "#8a6034")
        x += bw
        i += 1
    p.ny[y:y + 7, x0:x1 + 1] = -.55
    for _ in range(int((x1 - x0) * .22)):  # knife marks
        a, b = r.randint(x0 + 2, x1 - 6), r.randint(y + 1, y + 5)
        p.line([(a, b), (a + r.randint(2, 5), b - r.randint(0, 1))], "#9a6e3e", ny=-.5)
    p.rect(x0, y, x1, y, "#d8ac70", ny=-.7, gl=.2)
    p.rect(x0, y + 7, x1, y + 7, "#f0c890", ny=-.8, gl=.3)  # the front edge
    p.wood(x0, y + 8, x1, y + 11, "#a87844", seed=33, amt=.4, gl=.2)
    p.rect(x0, y + 12, x1, y + 12, "#4a2c16", ny=.6)
    p.wood(x0, y + 13, x1, p.h - 1, WALNUT, seed=17, amt=.3)
    p.occ[y + 13:y + 17, x0:x1 + 1] *= np.array([.5, .65, .8, .9])[:max(0, min(4, p.h - y - 13)), None]
    n = 2 if L.tall else 3
    dw = (x1 - x0 - 4) / n
    for i in range(n):
        a, b = int(x0 + 4 + i * dw), int(x0 + 1 + (i + 1) * dw)
        for y0, y1 in ((y + 16, y + 28), (y + 31, p.h + 6)) if L.tall else ((y + 16, p.h + 4),):
            p.rect(a, y0, b, y1, c(WALNUT_DK) * .6)
            p.wood(a + 1, y0 + 1, b - 1, y1 - 1, c(WALNUT) * 1.2, seed=90 + i + y0, amt=.45)
            p.rect(a + 1, y0 + 1, b - 1, y0 + 1, c(WALNUT_LT) * 1.05, ny=-.7)
            m = (a + b) // 2
            p.line([(m - 3, y0 + 5), (m - 3, y0 + 7), (m + 3, y0 + 7), (m + 3, y0 + 5)], "#d8a444", gl=1)
            p.dot(m - 3, y0 + 4, "#f4d070", gl=1); p.dot(m + 3, y0 + 4, "#f4d070", gl=1)


def pie(o, m, b, s=1.0):
    """A cherry pie in a fluted dish, its lattice browned. (m, b): the middle of its foot."""
    rx, ry, h = 15 * s, 4.6 * s, 6
    for yy in range(h):  # the dish
        q = yy / (h - 1)
        half = rx * (1 - .20 * q)
        for xx in range(int(m - half), int(m + half) + 1):
            u = (xx - m) / half
            f = math.sin(xx * 1.7)
            o.dot(xx, b - h + yy, c("#d8d4c8") * (1 + .10 * f) if yy < h - 1 else c("#9a968c"), nx=max(-.9, min(.9, u * abs(u) + f * .22)), ny=.1, gl=.8)
        if yy == 2:
            for xx in range(int(m - half), int(m + half) + 1, 2):
                o.dot(xx, b - h + yy, "#4a689c", nx=(xx - m) / half * .7, gl=.8)
    cy = b - h - .5
    o.ball(m, cy, rx + .5, ry, "#c07c34", flat=.25, gl=.15)
    o.ball(m, cy - 1, rx - 2, ry - 1, "#7e1622", flat=.3, gl=.9)
    r = random.Random(3)
    for _ in range(26):  # cherries under the lattice
        a, q = r.random() * TAU, math.sqrt(r.random()) * .85
        o.dot(m + math.cos(a) * (rx - 2) * q, cy - 1 + math.sin(a) * (ry - 1) * q, r.choice(("#b8283a", "#d8485a", "#5a0e18")), gl=.9)
    for i in range(-3, 4):  # strips both ways, in perspective
        for s2 in (-1, 1):
            xa, xb = m + i * 5 * s - s2 * 5 * s, m + i * 5 * s + s2 * 5 * s
            for k in range(25):
                q = k / 24
                xx, yy = xa + (xb - xa) * q, cy - 1 - (ry - .6) + 2 * (ry - .6) * q
                e = ((xx - m) / (rx - 1.4)) ** 2 + ((yy - cy + 1) / (ry - .4)) ** 2
                if e <= 1:
                    o.dot(xx, yy, "#eaae5c" if (k // 4 + i + (s2 > 0)) % 2 else "#d08a3c", ny=-.5, gl=.25)
    n = int(26 * s)  # the crimped rim
    for i in range(n):
        a = TAU * i / n
        x, y = m + math.cos(a) * (rx - .4), cy - .6 + math.sin(a) * (ry - .2)
        o.ball(x, y, 1.1, .8, "#e6a450" if i % 2 else "#b87430", gl=.2)
    return m, cy - 4


def apples(o, m, b, s=1.0):
    """A blue-painted bowl heaped with apples and a pear."""
    rx, h = 14 * s, 10
    fruit = ((-8, -13, "#b8282a", 4.2), (8, -13, "#c83a28", 4.2), (0, -13, "#86a83a", 4.4), (-4, -18, "#d8a838", 4.0), (4.5, -18, "#b82c2c", 4.2))
    for i, (dx, dy, col, r) in enumerate(fruit):
        q = o.new()
        q.ball(m + dx * s, b + dy, r, r, col, gl=.7)
        k = random.Random(i)
        for _ in range(9):  # streaks and speckles
            q.dot(m + dx * s + k.uniform(-r, r) * .6, b + dy + k.uniform(-r, r) * .6, mix(col, "#f8d080", .45), nx=k.uniform(-.4, .4), ny=k.uniform(-.4, .4), gl=.7)
        q.line([(m + dx * s, b + dy - r + 1), (m + dx * s + 1, b + dy - r - 1)], "#5a3a1c")
        q.dot(m + dx * s - 1, b + dy - 2, mix(col, "#ffffff", .6), gl=1)
        if i in (3, 4):
            q.poly([(m + dx * s + 1, b + dy - r), (m + dx * s + 4, b + dy - r - 2), (m + dx * s + 4, b + dy - r)], "#5a8a34", ny=-.4)
        o.comp(q, .6, (0, 2, .3))
    q = o.new()
    for yy in range(h):  # the bowl
        k = yy / (h - 1)
        half = rx * math.sqrt(max(0.0, 1 - (k * .86) ** 2))
        for xx in range(int(round(m - half)), int(round(m + half)) + 1):
            u = (xx - m) / max(1, half)
            q.dot(xx, b - h + yy, "#dcdad0", nx=u * abs(u) * .9, ny=.1 + .5 * k * k, gl=.9)
    q.rect(m - rx * .45, b - 1, m + rx * .45, b - 1, "#a8a698", ny=.4)
    for xx in range(int(m - rx), int(m + rx) + 1):
        u = (xx - m) / rx
        q.dot(xx, b - h, "#3a5a98", ny=-.4, gl=.9, nx=u * .8)
        if abs(u) < .96:
            q.dot(xx, b - h + 2, "#6a86ba" if xx % 3 else "#dcdad0", nx=u * abs(u) * .8, gl=.9)
    for dx in (-8, 0, 8):  # flowers round it
        for ax, ay in ((0, 0), (-1, -1), (1, -1), (-1, 1), (1, 1)):
            q.dot(m + dx * s + ax, b - 5 + ay, "#3a5a98" if ax else "#e0a83a", nx=dx / 16, gl=.9)
        q.dot(m + dx * s + 3, b - 4, "#6a86ba", nx=dx / 16, gl=.9)
        q.dot(m + dx * s - 3, b - 6, "#6a86ba", nx=dx / 16, gl=.9)
    o.comp(q, .6, None)


def bread_board(o, x, b, w=36):
    """A loaf on its board, two slices cut from it, crumbs."""
    o.wood(x, b - 2, x + w - 1, b - 1, "#8a5a30", seed=9, gl=.2)
    o.rect(x, b - 3, x + w - 1, b - 3, "#c08a50", ny=-.7, gl=.2)
    q = o.new()
    g.loaf(q, x + 2, b - 3, 24, 13)
    o.comp(q, .6, (2, 1, .4))
    q = o.new()
    ex = x + 25  # the cut end and a slice leaning on it
    q.ball(ex - 1, b - 8.5, 2.6, 5.4, "#a8662a", y1=b - 4)
    q.ball(ex - .8, b - 8.4, 1.9, 4.6, "#f2dca8", y1=b - 4)
    o.comp(q, .7, None)
    q = o.new()
    q.ball(ex + 4.5, b - 6.5, 3.4, 4.2, "#a8662a", y1=b - 4)
    q.ball(ex + 4.7, b - 6.4, 2.6, 3.3, "#f6e4b8", y1=b - 4)
    for px, py in ((4, -8), (6, -6), (4, -5), (5, -7)):
        q.dot(ex + px, b + py, "#d8ba80")
    o.comp(q, .7, (1, 0, .35))
    for px in (3, 9, 14, 22, 31):
        o.dot(x + px, b - 3 + px % 2, "#f0d49a", ny=-.6)


def knife_board(o, x, b, w=22):
    """The knife, half a lemon and a sprig of thyme."""
    o.rect(x, b - 1, x + w - 1, b - 1, "#7a4e28", ny=.3)
    o.rect(x, b - 2, x + w - 1, b - 2, "#c89458", ny=-.7, gl=.2)
    o.ball(x + 4, b - 5, 3.2, 3.0, "#e0bc3a", y1=b - 3, gl=.4)
    o.ball(x + 5, b - 5, 2.4, 2.3, "#fbeeaa", y1=b - 3, gl=.4)
    o.line([(x + 5, b - 7), (x + 5, b - 4)], "#e6cc60")
    o.poly([(x + 9, b - 4), (x + 18, b - 4), (x + 18, b - 3), (x + 11, b - 3)], "#c8d0d8", ny=-.6, gl=1)
    o.line([(x + 10, b - 4), (x + 17, b - 4)], "#f4f8fc", ny=-.7, gl=1)
    o.rect(x + 18, b - 4, x + 22, b - 3, "#5a3420", ny=-.3, gl=.3)
    o.dot(x + 20, b - 4, GOLD)


# ------------------------------------------------------------------ the shelves

def stock(p, x, base, L, items):
    """Things in a row on a shelf from x: (gap before, draw, sizes...). Lit from the middle, so shadows fall outwards."""
    for gap, fn, *a in items:
        x += gap
        o = p.new()
        kw = a.pop() if a and isinstance(a[-1], dict) else {}
        back = kw.pop("back", False)
        w = fn(o, x, base, *a, **kw)
        side = -1 if x < L.cx else 1
        p.comp(o, .60, (side * 3, 2, .5))
        if not back:
            x += w


J, B, W, K = g.jar, g.bottle, g.wheel, g.crock
PORT, OLIVE, GREEN, AMBER, BLUE = "#4a1626", "#5c5a1e", "#24503a", "#8a5418", "#28406a"

ROWS = {
    "left": (
        lambda p, x, y, L: stock(p, x, y, L, [(2, B, 7, 25, PORT), (2, J, 13, 18, "tomato", "blue"), (3, K, 17, 17), (3, J, 14, 20, "honey", "gold", True), (3, J, 12, 15, "pickle", "green"),
                                              (2, J, 13, 19, "strawberry", "red", True), (2, B, 8, 27, GREEN, "#eadfc2", None, "#2a5a8a"), (1, B, 7, 24, OLIVE, "#eadfc2", "#8a2a22"), (2, g.mould, 16, 12)]),
        lambda p, x, y, L: (stock(p, x, y, L, [(1, W, 21, 9), (2, W, 30, 13), (3, W, 25, 11, "#c23a30", "#fae8b0", True, True), (3, J, 13, 18, "cream", "plain", True), (3, g.loaf, 25, 12)])),
        lambda p, x, y, L: stock(p, x, y, L, [(3, B, 7, 24, PORT), (2, J, 14, 19, "peach", "blue"), (2, B, 7, 27, PORT, "#eadfc2", "#a83028"), (1, B, 7, 25, GREEN), (3, J, 13, 14, "strawberry", "red"),
                                              (2, B, 8, 28, PORT, "#d8c8a0", None, "#4a2a6a"), (1, B, 7, 25, OLIVE), (3, J, 14, 20, "lemon", "gold", True), (2, B, 7, 27, AMBER, "#eadfc2", "#c88a2a"),
                                              (3, J, 13, 17, "plum", "green")]),
    ),
    "right": (
        lambda p, x, y, L: stock(p, x, y, L, [(1, J, 13, 15, "beet", "blue"), (2, J, 13, 19, "pea", "plain", True), (2, B, 7, 26, PORT, "#eadfc2", "#a83028"), (1, B, 7, 24, PORT), (2, J, 14, 18, "corn", "red"),
                                              (3, g.plate, 11), (3, B, 7, 27, GREEN), (1, B, 7, 24, OLIVE), (2, J, 13, 20, "peach", "green", True), (2, J, 12, 15, "plum", "red")]),
        lambda p, x, y, L: stock(p, x, y, L, [(2, J, 13, 18, "tomato", "plain"), (2, J, 14, 20, "pickle", "blue", True), (3, g.spices, 25, 21), (3, K, 16, 18, "#cdbd9c", "band"), (3, J, 13, 17, "olive", "blue"),
                                              (2, J, 14, 20, "strawberry", "red", True), (3, g.teapot, 23, 15)]),
        lambda p, x, y, L: stock(p, x, y, L, [(17, K, 17, 15, "#cdbd9c", "flower", False, {"spoons": True}), (3, W, 30, 14, "#e09c34", "#fae4a0"), (0, g.wedge, 12, 8), (3, g.eggs, 22, 9), (3, g.sack, 20, 21)]),
    ),
    "tall-left": (
        lambda p, x, y, L: stock(p, x, y, L, [(5, J, 12, 18, "strawberry", "red", True), (2, B, 7, 27, GREEN)]),
        lambda p, x, y, L: stock(p, x, y, L, [(5, W, 23, 11)]),
        lambda p, x, y, L: stock(p, x, y, L, [(4, B, 7, 28, PORT, "#eadfc2", "#a83028"), (1, B, 7, 25, AMBER), (1, J, 11, 16, "peach", "blue")]),
        lambda p, x, y, L: stock(p, x, y, L, [(5, K, 16, 18), (1, B, 7, 24, PORT)]),
    ),
    "tall-right": (
        lambda p, x, y, L: stock(p, x, y, L, [(1, B, 7, 26, PORT), (1, J, 13, 19, "honey", "gold", True)]),
        lambda p, x, y, L: stock(p, x, y, L, [(1, J, 11, 17, "pickle", "green"), (1, J, 11, 14, "beet", "blue")]),
        lambda p, x, y, L: stock(p, x, y, L, [(1, g.loaf, 24, 12)]),
        lambda p, x, y, L: stock(p, x, y, L, [(1, J, 13, 19, "tomato", "plain", True), (1, B, 8, 27, GREEN)]),
    ),
}


# ------------------------------------------------------------------ what hangs from the rail

def swing(x, y, sw, pts):
    """Points down from (x, y), leaning with sw (px at 20 down)."""
    return [(x + px + sw * (py * py) / 400.0, y + py) for px, py in pts]


def herbs(o, x, y, sw, kind, seed):
    """A bunch tied with red thread, heads down."""
    r = random.Random(seed)
    stem, dk, lt, tip = {"sage": ("#7a8a5a", "#56704a", "#9ab488", None), "lavender": ("#7a8a5a", "#5a4a8e", "#9a86d4", "#c8b4f0"),
                         "rosemary": ("#6a6a3a", "#33582e", "#6a9a4a", None), "bay": ("#7a6a3a", "#3e6a2a", "#8ab44a", None), "chilli": ("#6a7a3a", "#a81e1a", "#f0503a", None)}[kind]
    o.line(swing(x, y, sw, [(0, 0), (0, 6)]), g.STRING)
    n = 7
    for i in range(n):
        u = (i / (n - 1) - .5) * 2
        ln = 21 - abs(u) * 4 + r.uniform(-1.5, 1.5)
        for k in range(5, int(ln) + 1):
            q = (k - 5) / (ln - 5)
            px, py = swing(x, y, sw, [(u * (1.0 + 4.6 * q), k)])[0]
            if q < .34:
                o.dot(px, py, stem, nx=u * .5)
            elif kind == "lavender":
                o.dot(px, py, lt if (k + i) % 2 else dk, nx=u * .6)
                if (k + i) % 3 == 0:
                    o.dot(px + (1 if u > 0 else -1), py, tip, nx=u * .6)
            elif kind == "chilli":
                if i % 2 == 0:
                    o.dot(px, py, lt if q < .8 and k % 2 else dk, nx=u * .5, gl=.8)
                    o.dot(px + 1, py, dk, nx=u * .5 + .3, gl=.8)
            else:
                o.dot(px, py, dk, nx=u * .6)
                if (k + i) % 2 == 0:
                    s = 1 if (k // 2) % 2 else -1
                    o.dot(px + s, py, lt, nx=u * .5 + s * .2, ny=-.2)
                    if kind != "rosemary":
                        o.dot(px + s * 2, py + 1, mix(dk, lt, .5), nx=u * .5 + s * .3)
    for py in (6, 7):
        a = swing(x, y, sw, [(-1.5, py), (1.5, py)])
        o.line(a, "#c23a34" if py == 6 else "#8a221e")


def garlic(o, x, y, sw, n=5):
    """A braid of garlic."""
    o.line(swing(x, y, sw, [(0, 0), (0, 5)]), "#c8b488")
    for k in range(n * 4 + 1):
        px, py = swing(x, y, sw, [(0, 4 + k)])[0]
        o.dot(px + (k % 2), py, "#d8c698" if k % 3 else "#a8946a")
    for j in range(n):
        for s in (-1, 1):
            px, py = swing(x, y, sw, [(s * 2.2, 7 + j * 4 + (s > 0) * 2)])[0]
            q = o.new()
            q.ball(px, py, 2.5, 2.4, "#ece2ce", gl=.35)
            q.dot(px, py + 1, "#c8a8b4", ny=.3)
            q.dot(px - s, py - 1, "#fffaf0", ny=-.4)
            q.line([(px, py - 2), (px - s, py - 3)], "#d8c698")
            o.comp(q, .72, None)


def ham(o, x, y, sw):
    """A smoked ham in a net of twine."""
    o.line(swing(x, y, sw, [(0, 0), (0, 7)]), g.STRING)
    px, py = swing(x, y, sw, [(0, 17)])[0]
    o.ball(px, py - 8, 2.0, 2.6, "#d8c8a8", gl=.3)
    o.ball(px, py - 3, 4.0, 5.0, "#8a3a26", gl=.6)
    o.ball(px, py + 1, 5.6, 6.2, "#98422a", gl=.6)
    o.ball(px + 1, py + 5, 3.6, 2.4, "#c86a4a", gl=.5)
    for i in range(-2, 3):  # the net
        o.line([(px + i * 2.6 - 3, py - 6), (px + i * 2.6 + 3, py + 6)], "#dcc296")
        o.line([(px + i * 2.6 + 3, py - 6), (px + i * 2.6 - 3, py + 6)], "#b89868")
    yy, xx = np.mgrid[0:o.h, 0:o.w].astype(np.float64)
    m = (((xx - px) / 6.0) ** 2 + ((yy - py - 1) / 6.6) ** 2 <= 1) | (((xx - px) / 4.4) ** 2 + ((yy - py + 3) / 5.4) ** 2 <= 1) | (yy < py - 5)
    o.a &= m & (np.abs(xx - px) < 8)
    o.nx[o.a & (yy > py - 6)] = np.clip((xx - px) / 6.5, -.9, .9)[o.a & (yy > py - 6)]


def pan(o, x, y, sw):
    """A copper pan by its iron handle, its back to the room."""
    a = swing(x, y, sw, [(0, 0), (0, 11)])
    o.line(a, "#4a3a32", gl=.6, width=2)
    o.dot(a[0][0], a[0][1], "#8a7a6e", gl=1)
    px, py = swing(x, y, sw, [(0, 18)])[0]
    o.ball(px, py, 7.6, 7.6, "#a8562a", gl=1, flat=.8)
    o.ball(px, py, 5.8, 5.8, "#c87040", gl=1, flat=.35)
    for q, col in ((5.8, "#7a3a1c"), (3.0, "#a45a30")):
        for i in range(36):
            o.dot(px + math.cos(TAU * i / 36) * q, py + math.sin(TAU * i / 36) * q, col, gl=1)
    o.line([(px - 4, py - 3), (px - 2, py - 5)], "#ffd8a8", gl=1)
    o.rect(px - 1, py - 8, px + 1, py - 6, "#6a5a4e", gl=1)


def rail_things(L):
    """(x, draw, args, how far it swings)."""
    if L.tall:
        return ((42, herbs, ("rosemary", 1), 1.3), (53, garlic, (4,), 1.0), (64, herbs, ("lavender", 3), 1.4), (77, herbs, ("sage", 4), 1.3), (88, garlic, (4,), 1.0), (101, ham, (), .9))
    return ((160, pan, (), .8), (175, herbs, ("rosemary", 1), 1.4), (188, garlic, (), 1.1), (201, herbs, ("lavender", 3), 1.5), (215, herbs, ("sage", 4), 1.4), (228, garlic, (), 1.1),
            (241, herbs, ("bay", 6), 1.5), (253, herbs, ("chilli", 7), 1.2), (269, ham, (), 1.0))


def rail(p, L):
    x0, x1 = L.table
    y = L.rail
    o = p.new()
    o.rect(x0 + 3, y - 2, x1 - 3, y - 2, "#8a6a44", ny=-.7, gl=.5)
    o.rect(x0 + 3, y - 1, x1 - 3, y - 1, "#5a4028", gl=.3)
    o.rect(x0 + 3, y, x1 - 3, y, "#3a2818", ny=.6)
    for x in (x0 + 4, x1 - 4):  # iron brackets
        o.rect(x - 1, y - 5, x + 1, y + 4, "#3c3634", gl=.6)
        o.ball(x, y - 1, 2.2, 2.2, "#56504c", gl=.9)
        o.line([(x, y + 4), (x + (3 if x < L.cx else -3), y + 1)], "#3c3634", gl=.6)
    p.comp(o, .8, (0, 4, .4))


# ------------------------------------------------------------------ the mouse

def mouse(o, x, y, step, face, nibble):
    """Standing on y; step: its legs' stride; nibble: sat up with a crumb."""
    fur, dk, belly = "#a89a90", "#6a5c56", "#d8ccc0"
    if nibble:
        o.ball(x, y - 3, 2.8, 3.4, fur)
        o.ball(x + face * 1, y - 2, 1.6, 2.2, belly)
        o.ball(x + face * 1.5, y - 7 + step, 2.1, 1.9, fur)
        o.ball(x - face * .4, y - 9 + step, 1.4, 1.4, "#c89a96")
        o.dot(x + face * 2, y - 7 + step, "#18100c")
        o.dot(x + face * 4, y - 6 + step, "#e0a0a0")
        o.rect(min(x + face * 3, x + face * 4), y - 5, max(x + face * 3, x + face * 4), y - 4, "#f2cf6a")
    else:
        o.ball(x, y - 3, 3.8, 2.6, fur)
        o.ball(x + face * 4, y - 3, 2.2, 1.9, fur)
        o.ball(x + face * 2.4, y - 5.4, 1.4, 1.4, "#c89a96")
        o.dot(x + face * 5, y - 4, "#18100c")
        o.dot(x + face * 6.6, y - 3, "#e0a0a0")
        o.line([(x - 2, y - 1), (x + 2, y - 1)], belly)
        for dx in ((-3, 2) if step else (-1, 3)):
            o.dot(x + dx * face, y, dk)
    o.line([(x - face * 3, y - 1), (x - face * 6, y - (0 if step else 1)), (x - face * 9, y - (2 if step else 1))], "#c09490")


def mouse_at(t):
    """0..1 along its run, stride, facing, nibbling: out, a bite of cheese, and home."""
    if t < .30:
        return smooth(0, 1, t / .30), int(t * 48) % 2, 1, False
    if t < .62:
        return 1.0, int(t * 24) % 2, 1, True
    if t < .90:
        return 1 - float(smooth(0, 1, (t - .62) / .28)), int(t * 48) % 2, -1, False
    return None


# ------------------------------------------------------------------ the whole

class Pantry:
    def __init__(self, tall=False):
        self.L = L = Lay(tall)
        p = self.p = Pad(L.w, L.h)
        wall(p, L)
        counter(p, L)
        window(p, L)
        for s in L.sconce:
            sconce(p, s, L.flame)
        rail(p, L)
        for (x0, x1, inward), key in zip(L.bays, ("tall-left", "tall-right") if tall else ("left", "right")):
            bay(p, x0, x1, inward, L, ROWS[key])
        x0, x1 = L.table
        xx = np.arange(p.w)[None, :]
        p.occ *= np.where((xx >= x0) & (xx <= x1), 1 - .38 * np.clip(1 - (xx - x0) / 7.0, 0, 1) - .38 * np.clip(1 - (x1 - xx) / 7.0, 0, 1), 1.0)
        b = L.counter + 5
        if tall:
            self.on(lambda o: knife_board(o, 35, b + 2, 20), 0)
            self.on(lambda o: apples(o, 60, b, .86), 0)
            self.on(lambda o: setattr(self, "pie", pie(o, 90, b + 1, .94)), 1)
        else:
            self.on(lambda o: bread_board(o, 157, b + 1), -1)
            self.on(lambda o: apples(o, 210, b), 0)
            self.on(lambda o: setattr(self, "pie", pie(o, 243, b + 1)), 1)
            self.on(lambda o: knife_board(o, 257, b + 2), 1)
            for px in (198, 226, 228):
                p.dot(px, b + px % 3, "#f4ead0", ny=-.6)
        if tall:
            for x, y, r in ((49, 134, 7.6), (72, 134, 7.6), (95, 134, 7.6)):
                o = p.new()
                o.rect(x - 1, y - 1, x + 1, y - 1, "#8a8078", gl=1)
                pan(o, x, y, 0)
                p.comp(o, .6, (0, 4, .4))
        else:  # a crumb of cheese for the mouse
            o = p.new()
            g.wedge(o, 133, L.shelves[2], 9, 6)
            p.comp(o, .6, (-2, 1, .4))

    def on(self, draw, side):
        """Something stood on the counter, its shadow on the wood."""
        o = self.p.new()
        draw(o)
        x0, y0, x1, y1 = o.box
        yy, xx = np.mgrid[0:self.p.h, 0:self.p.w].astype(np.float64)
        q = ((xx - (x0 + x1) / 2 - side * 3) / ((x1 - x0) / 2 + 3)) ** 2 + ((yy - y1 + .5) / 3.2) ** 2
        self.p.occ *= 1 - .55 * np.clip(1.25 - q, 0, 1) * (yy >= self.L.counter)
        self.p.comp(o, .62, (side * 3, 2, .4))

    def shaft(self, lean, t):
        """The window's light: where it falls in the air (soft, streaked by the leads) and on things."""
        L = self.L
        y, x = np.mgrid[0:L.h, 0:L.w].astype(np.float64)
        end = L.counter + 4
        k = np.clip((y - L.wy) / (end - L.wy), 0, 1.2)
        if L.tall:
            lean = lean * .42
        mid = L.cx + (end - L.wy) * lean * k
        half = L.wr * (.80 + .95 * k)
        u = (x - mid) / half
        m = np.clip((1 - np.abs(u)) * half / 7, 0, 1)
        leads = 1 - .34 * np.clip(1 - np.abs(u) / .07, 0, 1) - .20 * np.clip(1 - np.abs(np.abs(u) - .52) / .06, 0, 1)
        air = m * leads * (1 - .45 * k) * (y > L.wy) * smooth(0, 5, np.sqrt((x - L.cx) ** 2 + (y - L.wy) ** 2) - L.wr + 1) * np.clip((end + 2 - y) / 4, 0, 1)
        return air, m * leads * (y > L.wy + L.wr) * np.clip((end + 6 - y) / 5, 0, 1), mid

    def frame(self, look, i):
        t = i / N
        L = self.L
        amb, col, room, beam, lean, cand, lamp = LOOKS[look]
        p = self.p.copy()
        glaze(p, L, look, t)
        for j, (x, fn, a, amp) in enumerate(rail_things(L)):
            sw = amp * (math.sin(TAU * t + j * 1.3) + .3 * math.sin(TAU * t * 2 + j * 2.1))
            o = p.new()
            o.rect(x, L.rail - 3, x, L.rail + 1, "#8a8078", gl=.8)  # its hook
            fn(o, x, L.rail + 1, sw, *a)
            p.comp(o, .62, (2 if x > L.cx else -2, 3, .38))
        q = mouse_at(t)
        if q:
            k, step, face, nib = q
            o = p.new()
            if L.tall:
                y, mx = L.shelves[2] - 1, 3 + k * 20
            else:
                y, mx = L.shelves[2] - 1, 60 + k * 66
            mouse(o, int(mx), y, step, face, nib)
            hide = smooth(0, .12, k)
            if hide > .3 or L.tall:
                p.comp(o, .62, (-1, 0, .35))
        lights = [Light(L.cx, L.wy + 6, 55, 250 if not L.tall else 170, 150 if not L.tall else 190, col, room, 0, .30)]
        for j, sx in enumerate(L.sconce):
            f = 1 + .10 * math.sin(TAU * (t * 3 + j * .4)) + .05 * math.sin(TAU * (t * 7 + j))
            lights.append(Light(sx, L.flame - 1, 26, 132 if not L.tall else 90, 105, (1.0, .66, .34), cand * f, .22 * min(1, cand), .25))
            flame(p, sx, L.flame, t, j * .4)
        for j, (lx, ly) in enumerate(self.lanterns()):
            f = 1 + .08 * math.sin(TAU * (t * 2 + j * .5)) + .05 * math.sin(TAU * (t * 5 + j))
            o = p.new()
            g.lantern(o, lx, ly, min(1.0, lamp))
            p.comp(o, .6, (-2 if lx < L.cx else 2, 2, .3 if not lamp else 0))
            if lamp:
                lights.append(Light(lx + 5.5, ly - 9, 20, 88 if not L.tall else 52, 62, (1.0, .62, .28), lamp * f, .16, .25))
        air, lit, mid = self.shaft(lean, t)
        breathe = 1 + .06 * math.sin(TAU * t)
        rgb, glow, src = light(p, amb, lights, (lit, col, beam * breathe, L.cx, L.wy))
        rgb = rgb + (air * {"night": 34, "dawn": 62, "day": 46, "dusk": 62}[look] * breathe)[..., None] * np.array(col)
        y, x = np.mgrid[0:L.h, 0:L.w].astype(np.float64)
        d = np.sqrt((x - L.cx) ** 2 + (y - L.wy) ** 2)
        halo = np.clip(1 - d / (L.wr * 2.9), 0, 1)
        rgb = rgb + (halo * halo * {"night": 20, "dawn": 44, "day": 40, "dusk": 50}[look] * (d > L.wr))[..., None] * np.array(col)
        for rad, k in ((1.5, .35), (6, .55)):  # bloom
            b = np.asarray(src.filter(ImageFilter.GaussianBlur(rad))).astype(np.float64)
            rgb = rgb + b * k * (1 - p.em[..., None] * .8)
        rgb = rgb + glow
        rgb = self.steam(rgb, look, t, col)
        out = finish(rgb, L.w, L.h)
        self.motes(ImageDraw.Draw(out), look, t, air, col)
        e = np.clip(np.minimum(np.minimum(x, y), np.minimum(L.w - 1 - x, L.h - 1 - y)) / 18, 0, 1)
        out = out.convert("RGBA")
        out.putalpha(Image.fromarray(((e * e * (3 - 2 * e)) * 255).astype(np.uint8)))
        return out

    def lanterns(self):
        L = self.L
        return () if L.tall else ((self.L.bays[0][1] - 18, L.shelves[1]), (L.bays[1][0] + 7, L.shelves[2]))

    def steam(self, rgb, look, t, col):
        """Three thin wisps rising off the pie, thinning as they go."""
        L = self.L
        px, py = self.pie
        y, x = np.mgrid[0:L.h, 0:L.w].astype(np.float64)
        q = (py - y) / 38.0
        m = np.zeros((L.h, L.w))
        for j in range(3):
            ph = j * .21
            mid = px + (j - 1) * (6 + 2.5 * q) + (.6 + 3.2 * q) * dsin(TAU * (q * 1.1 - t + ph)) + 2.0 * q * dsin(TAU * (q * 2.3 - 2 * t + ph * 2))
            wide = 1.0 + 1.5 * np.clip(q, 0, 1)
            puff = .62 + .38 * dsin(TAU * (q * 1.6 - t * 2 + j * .37))
            k = np.clip(1 - np.abs(x - mid) / (wide * 1.6), 0, 1)
            m = np.maximum(m, k * puff * np.clip(q * 9, 0, 1) * np.clip(1 - q, 0, 1) * (q > 0) * (.95 if j == 1 else .75))
        m = m[..., None]
        c0 = {"night": (164, 156, 172), "dawn": (240, 216, 206), "day": (250, 246, 232), "dusk": (250, 200, 160)}[look]
        return rgb * (1 - m) + np.array(c0, dtype=np.float64) * m

    def motes(self, d, look, t, air, col):
        """Dust turning in the beam, and a glint now and then on glass and copper."""
        L = self.L
        r = random.Random(5)
        y0, y1 = L.wy + L.wr, L.counter
        for i in range(150 if not L.tall else 120):
            xa, ya = r.uniform(L.cx - 80, L.cx + 80), r.uniform(y0, y1)
            y = y0 + (ya - y0 + (y1 - y0) * t * (1 + i % 2)) % (y1 - y0)
            x = xa + 4 * math.sin(TAU * t + ya)
            tw = .5 + .5 * math.sin(TAU * (t * 2 + ya))
            if 0 <= x < L.w and air[int(y), int(x)] > .22 and tw > .35:
                k = (1.0 if tw > .8 else .72) * (.75 if look == "night" else 1)
                d.point((x, y), fill=tuple(int(255 * v * k) for v in col))
        for j, (x, y) in enumerate(self.glints()):
            q = (t + j * .37) % 1
            if q < .14:
                k = math.sin(q / .14 * math.pi)
                hi = tuple(int(255 * (.6 + .4 * v)) for v in ((1, .8, .55) if look in ("night", "dusk") else col))
                if k > .3:
                    d.point((x, y), fill=hi)
                if k > .7:
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        d.point((x + dx, y + dy), fill=tuple(int(v * .75) for v in hi))

    def glints(self):
        L = self.L
        if L.tall:
            return ((22, 30), (120, 104), (56, 188), (26, 112))
        return ((61, 27), (109, 24), (157, 80), (347, 28), (330, 62), (36, 100), (128, 34), (395, 66))


ROOM = {}


def frames(look, tall=False):
    if tall not in ROOM:
        ROOM[tall] = Pantry(tall)
    return [ROOM[tall].frame(look, i) for i in range(N)]
