"""What stands on Farming's living light farm (living_farm.py), drawn plank by plank and stone by stone with the trees'
kit and the pieces of Construction's house (living_construction_house.py). Every part takes lit(q): how bright it is q of
the way across, by where the sun is."""

import math
import random

import numpy as np

from .backdrop_styles import dsin
from .living_combat import V, arr, sin
from .living_construction_house import IVY, STONE, WOOD, beam, ivy, masonry, pick, plaster, sh, tiles
from .living_trees_kit import mixc, ramp

TAU = math.tau
BARN = ramp("4a1512 7a1f1a a82c22 cc4030 ea6a4c")
SHINGLE = ramp("33191c 552a2a 7c3e38 a05a4a c88468")
TILE = ramp("54241e 803828 a84c30 c86a3e ec9c62")
PALE = ramp("9a8e80 bcb09c d6cab0 e8dcc2 fbf4e0")
STEEL = ramp("4c5464 6c7888 929eac bcc6cc eef4f2")
STAVE = ramp("7c7468 a09684 beb49c d6ccb2 f0e8d0")
BURLAP = ramp("7c5c34 a88450 ccaa70 e6cb92 fbeabc")
STRAW = ("#b8862c", "#dcae44", "#f4d468", "#fff0a4")
PUMPKIN = ramp("6c2810 a84612 dc6c1c f89a38 ffd084")
WHITE = ramp("8c8480 b8b0a8 d8d0c4 f0ebe0 fffdf4")
POST = ramp("33221a 543a28 7c5838 a47c50 d0aa76")


def layer(fn, make):
    """What fn(pen) draws, kept to be put over other things each frame."""
    q = make()
    fn(q)
    m = q.ca.point(lambda v: 255 if v else 0)
    return m, q.img, q.em, q.ca


def put(p, lay):
    for im, was in zip((p.img, p.em, p.ca), lay[1:]):
        im.paste(was, (0, 0), lay[0])


# ------------------------------------------------------------------ the sky's

def cumulus(w, h, seed, cols, sun=(-.5, -.7)):
    """A heaped cloud w by h: billows piled on a flat foot, lit from the sun's side. (rgb, alpha) arrays."""
    r = random.Random("cloud%s" % seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    z, nx, ny = np.full((h, w), -9.0), np.zeros((h, w)), np.zeros((h, w))
    heaps = [(r.uniform(.28, .44), 1.0, .20), (r.uniform(.60, .74), r.uniform(.62, .80), .17), (.14, r.uniform(.30, .42), .13), (.88, r.uniform(.28, .40), .12), (.5, .55, .30)]
    balls = []
    for q0, top, hw in heaps:  # each heap: big billows low down, smaller ones on its crown
        for _ in range(4 + w // 14):
            a = r.random() * math.pi
            e = math.sqrt(r.random())
            up = math.sin(a) * e
            rad = h * top * r.uniform(.20, .34) * (1.15 - .45 * up)
            balls.append((w * (q0 + math.cos(a) * e * hw), h - 1 - rad * .35 - up * max(0.0, h * top - rad * 1.3), max(2.2, rad), r.uniform(0, 2.5) - up * 2))
    for cx, cy, rad, near in balls:
        dx, dy = xx - cx, yy - cy
        d2 = rad * rad - dx * dx - dy * dy
        zz = np.sqrt(np.maximum(d2, 0)) + near
        up = (d2 > 0) & (zz > z)
        z, nx, ny = np.where(up, zz, z), np.where(up, dx / rad, nx), np.where(up, dy / rad, ny)
    low = np.clip((yy - h * .40) / (h * .60), 0, 1)
    v = .66 + .40 * (nx * sun[0] + ny * sun[1]) - .42 * low * low
    k = np.clip((v * len(cols)).astype(int), 0, len(cols) - 1)
    a = ((z > -9) & (yy < h - 1 - (np.abs(dsin(xx * .35 + seed)) > .8))).astype(np.float64)
    return np.array(cols, np.float64)[k], a


def overlay(rgb, spr, x, y, k=1.0):
    """A cloud over the sky at (x, y)."""
    c0, a = spr
    h, w = a.shape
    x, y = int(math.floor(x + .5)), int(y)
    x0, x1, y0, y1 = max(0, x), min(V.w, x + w), max(0, y), min(V.h, y + h)
    if x0 >= x1 or y0 >= y1:
        return rgb
    s, q = (slice(y0, y1), slice(x0, x1)), (slice(y0 - y, y1 - y), slice(x0 - x, x1 - x))
    m = (a[q] * k)[..., None]
    rgb[s] = rgb[s] * (1 - m) + c0[q] * m
    return rgb


# ------------------------------------------------------------------ the windmill

def windmill(p, x, g, h, w, lit, lamps):
    """A whitewashed stone tower on a rubble foot, a gallery round it, a shingled cap. Returns its lit windows."""
    top = g - h
    half = lambda y: w * (.62 + .38 * (y - top) / h)
    round_ = lambda a, b: lit((a - x + half(b)) / (2 * half(b))) * (1.08 - 1.1 * abs((a - x) / (2 * half(b))) ** 2)
    clip = lambda a, b: abs(a - x) <= half(b)
    masonry(p, x - w - 1, top, x + w + 1, g, 21, PALE, 4, (5, 8), clip, round_)
    foot = lambda a, b: abs(a - x) <= half(b) + 1.5
    masonry(p, x - w - 3, g - h * .17, x + w + 3, g, 22, STONE, 4, (5, 8), foot, round_, .10)
    r = random.Random(5)
    for a, b in ((-.45, .52), (.40, .74), (-.1, .36)):  # where the whitewash has come off the bricks
        for _ in range(12):
            i, j = x + a * w + r.randint(-3, 3), g - h * b + r.randint(-1, 1) * 2
            if clip(i, j) and clip(i + 2, j):
                p.rect(i, j, i + 1, j, sh("#c0704c", round_(i, j)))
    y = int(g - h * .34)  # the gallery, on its braces
    b = int(half(y)) + 5
    for s in (-1, 1):
        p.line([(x + s * (b - 1), y + 1), (x + s * (half(y) - 1), y + 7)], WOOD[1])
    for i in range(-b, b + 1):
        k = lit((i + b) / (2 * b))
        p.dot(x + i, y, sh(WOOD[4], k)); p.dot(x + i, y + 1, sh(WOOD[2], k)); p.dot(x + i, y - 5, sh(WOOD[4], k))
        if abs(i) < half(y):
            p.dot(x + i, y + 2, sh(PALE[0], .8 * k)); p.dot(x + i, y + 3, sh(PALE[1], .9 * k))
        if (i + b) % 4 == 0:
            p.line([(x + i, y - 5), (x + i, y)], sh(WOOD[3], k))
    p.ell(x - 5, g - 14, x + 5, g - 4, STONE[3]); p.rect(x - 5, g - 9, x + 5, g, STONE[3])  # the door
    for q in (-4, 0, 4):
        p.dot(x + q, g - 13 + abs(q) // 2, STONE[1])
    p.ell(x - 3, g - 12, x + 3, g - 4, "#7c4428"); p.rect(x - 3, g - 8, x + 3, g, "#7c4428")
    for q in (-1, 1):
        p.line([(x + q, g - 11), (x + q, g)], "#54301e")
    p.line([(x - 3, g - 9), (x - 3, g)], "#b06c40"); p.dot(x + 2, g - 5, "#ffd860")
    p.rect(x - 6, g, x + 6, g + 1, STONE[4]); p.line([(x - 7, g + 2), (x + 7, g + 2)], STONE[1])
    wins = []
    for a, b in ((-2, .52), (3, .72)):  # little deep windows
        i, j = int(x + a), int(g - h * b)
        p.rect(i - 2, j - 1, i + 3, j + 6, WOOD[1]); p.line([(i - 3, j + 7), (i + 4, j + 7)], PALE[4])
        p.rect(i - 1, j, i + 2, j + 5, "#ffd070" if lamps > .2 else "#4c6478", lamps if lamps > .2 else 0)
        if lamps <= .2:
            p.line([(i - 1, j + 2), (i + 1, j)], "#a8c8d4")
        p.line([(i, j), (i, j + 5)], WOOD[1]); p.line([(i - 1, j + 2), (i + 2, j + 2)], WOOD[1])
        wins.append((i + 1, j + 3, 5))
    ch = h * .27  # the cap: a shingled dome over a timber ring
    cw = half(top) + 3
    dome = lambda yy: (x - cw * math.sqrt(max(.02, 1 - ((top + 1 - yy) / ch) ** 2)) ** .9, x + cw * math.sqrt(max(.02, 1 - ((top + 1 - yy) / ch) ** 2)) ** .9)
    tiles(p, int(top - ch) + 1, top + 1, dome, 24, SHINGLE, 4, 3, lambda a, b: lit((a - x + cw) / (2 * cw)) * (1.15 - .9 * abs((a - x) / (2 * cw)) ** 2))
    for i in range(int(-cw), int(cw) + 1):
        p.dot(x + i, top + 2, sh(WOOD[3], lit((i + cw) / (2 * cw)))); p.dot(x + i, top + 3, WOOD[0])
    p.line([(x, top - ch - 4), (x, top - ch)], WOOD[1]); p.dot(x, top - ch - 5, "#ffd860")
    return wins


def sails(p, x, y, R, t, wide=6, sun=1.0):
    """Four lattice sails, half their cloth set, over half a turn a loop."""
    for q in range(4):
        a = TAU * (q / 4 + t / 2 + .06)
        ca, sa = math.cos(a), math.sin(a)
        u, s = (V.X - x) * ca + (V.Y - y) * sa, -(V.X - x) * sa + (V.Y - y) * ca
        k = 1.0 + .10 * sa * sun
        arm = (u >= 0) & (u <= R) & (np.abs(s) <= .85)
        area = (u >= R * .24) & (u <= R) & (s > .85) & (s <= wide + .4)
        e = np.floor(u - R * .24)
        bars = area & ((e % 5 < 1) | (s > wide - .7) | (u > R - 1.2))
        cloth = area & ~bars
        fold = .92 + .10 * dsin((u * .9 + s) * .9)
        p.paste(cloth, arr("#fff4da")[None, None] * (k * fold)[..., None], 0, .9)
        p.paste(cloth & (s > wide * .55) & (s < wide * .55 + 1.2), np.zeros(cloth.shape + (3,)) + arr("#d8c8a4") * k, 0, .9)
        p.paste(bars, np.zeros(bars.shape + (3,)) + arr(WOOD[3]) * k, 0, .9)
        p.paste(arm, np.where((s < 0)[..., None], arr(WOOD[4]), arr(WOOD[1])), 0, .9)
    p.ell(x - 3, y - 3, x + 3, y + 3, WOOD[1]); p.ell(x - 2, y - 2, x + 1, y + 1, WOOD[3]); p.dot(x - 1, y - 1, "#f0c888")


# ------------------------------------------------------------------ the barn and its silo

def barn(p, x0, g, lit, lamps):
    """The red barn: its gambrel front on the left, the long side running off to the right."""
    w, deep, ev, br, pk = 42, 32, g - 27, g - 40, g - 52
    x1, m = x0 + w, x0 + w / 2
    kf, ks = lit(.0), lit(1.0)
    r = random.Random(31)
    tone = [r.uniform(-.45, .45) for _ in range(60)]

    def half(y):  # the front's half width at y
        if y >= ev:
            return w / 2
        if y >= br:
            return w / 2 - 6 * (ev - y) / (ev - br)
        return (w / 2 - 6) * (y - pk) / (br - pk)

    def boards(a, y, k, sd):
        i = int(a - x0) // 3
        v = 2.35 + tone[(i + sd) % 60] - (1.5 if int(a - x0) % 3 == 2 else 0) + (.5 if int(a - x0) % 3 == 0 else 0)
        v += -.7 if (int(y) * 7 + i * 13) % 23 == 0 else .4 if (int(y) * 5 + i * 11) % 19 == 0 else 0
        return sh(pick(BARN, v), k)
    # the side
    for y in range(ev, g + 1):
        for a in range(x1, x1 + deep + 1):
            k = ks * (1 - .40 * max(0, 1 - (y - ev) / 7))
            p.dot(a, y, boards(a, y, k * .94, 30))
    for a in range(x1, x1 + deep + 1):  # its stone foot
        for y in range(g - 3, g + 1):
            p.dot(a, y, sh(pick(STONE, 2.4 + (y == g - 3) - 1.6 * (y == g or (a + y // 2 * 3) % 7 == 0)), ks))
    wins = []
    for a in (x1 + 7, x1 + 20):
        p.rect(a - 1, g - 19, a + 6, g - 10, sh(WHITE[3], ks)); p.line([(a - 2, g - 9), (a + 7, g - 9)], sh(WHITE[4], ks))
        p.rect(a, g - 18, a + 5, g - 11, "#ffc864" if lamps > .2 else "#3c3440", lamps * .9 if lamps > .2 else 0)
        if lamps <= .2:
            p.line([(a, g - 13), (a + 4, g - 17)], "#7c8c98")
        p.line([(a + 2, g - 18), (a + 2, g - 11)], WHITE[2]); p.line([(a, g - 15), (a + 5, g - 15)], WHITE[2])
        wins.append((a + 3, g - 14, 5))
    # the roof, two pitches a side
    slope = lambda ya, yb, xa, xb: (lambda y: (xa + (xb - xa) * (y - ya) / (yb - ya), xa + (xb - xa) * (y - ya) / (yb - ya) + deep + 2))
    li = lambda a, y: ks * (1.10 if y < br else .92) * (1 + .10 * math.sin(a * .21) * math.sin(y * .5))
    tiles(p, br, ev + 3, slope(br, ev + 3, x1 - 6, x1 + 2), 32, SHINGLE, 4, 3, li, .05)
    tiles(p, pk, br, slope(pk, br, m, x1 - 6), 33, SHINGLE, 4, 3, li, .04)
    a = slope(br, ev + 3, x1 - 6, x1 + 2)(ev + 3)
    p.line([(a[0], ev + 4), (a[1], ev + 4)], sh(WHITE[2], ks)); p.line([(a[0], ev + 5), (a[1] - 2, ev + 5)], BARN[0])
    p.line([(m, pk - 1), (m + deep + 2, pk - 1)], sh(SHINGLE[4], ks))
    # the front
    for y in range(pk, g + 1):
        h = half(y)
        for a in range(int(m - h), int(m + h) + 1):
            edge = h - abs(a - m)
            p.dot(a, y, boards(a, y, kf * (1 - .34 * max(0, 1 - (edge - 1) / 3) * (y < ev + 4)), 0))
    for a in range(x0, x1 + 1):
        for y in range(g - 3, g + 1):
            p.dot(a, y, sh(pick(STONE, 2.6 + (y == g - 3) - 1.6 * (y == g or (a + y // 2 * 3) % 7 == 0)), kf))
    for a, b in ((x0, x0 + 1), (x1 - 1, x1)):
        p.rect(a, ev, b, g - 4, sh(WHITE[3], kf)); p.line([(b, ev), (b, g - 4)], sh(WHITE[1], kf))
    p.rect(x0, ev - 1, x1, ev, sh(WHITE[3], kf)); p.line([(x0, ev + 1), (x1, ev + 1)], sh(BARN[0], kf))
    for y in range(pk - 2, ev + 3):  # white boards along the eaves
        h = half(max(pk, y)) + 1.6
        for s in (-1, 1):
            for q in range(3 if y >= br else 4):
                a = m + s * (h - q)
                p.dot(a, y, sh(WHITE[4 if q == 0 else 3 if q < 2 else 1], kf * (1.04 if s < 0 else .94)))
    # the hayloft, open, a hoist over it
    a, b = int(m - 6), int(m + 6)
    p.rect(a - 1, br + 1, b + 1, ev - 3, sh(WHITE[3], kf))
    glow = lamps > .2
    p.rect(a, br + 2, b, ev - 3, "#f0a044" if glow else "#3a1c1a", lamps * .85 if glow else 0)
    for i in range(a, b + 1):  # hay
        h = 4 + 1.8 * math.sin(i * .9) + r.random() * 1.6
        for j in range(int(h)):
            p.dot(i, ev - 3 - j, r.choice(STRAW[:3] if j < h - 1 else STRAW[2:]))
        if r.random() < .5:
            p.line([(i, ev - 2), (i + r.choice((-1, 0, 1)), ev + r.randint(0, 2))], r.choice(STRAW))
    p.line([(m, br + 2), (m, ev - 6)], WOOD[1])
    p.rect(m - 1, pk + 3, m + 1, pk + 4, WOOD[3]); p.line([(m, pk + 5), (m, br)], "#e8d8a8"); p.dot(m, br, "#4c4c58")
    wins.append((m, ev - 7, 11))
    # the doors: planks in white frames, crossed
    a, b, y0 = int(m - 12), int(m + 12), g - 22
    p.rect(a - 2, y0 - 3, b + 2, y0 - 2, "#4c4c58"); p.line([(a - 2, y0 - 3), (b + 2, y0 - 3)], "#9ca4b0")  # their rail
    for lo, hi in ((a, int(m) - 1), (int(m) + 1, b)):
        for y in range(y0, g + 1):
            for i in range(lo, hi + 1):
                p.dot(i, y, sh(pick(BARN, 1.75 + tone[i % 60] - 1.1 * ((i - lo) % 3 == 2)), kf))
        n = g - 1 - y0
        for j in range(n + 1):
            for u in (0, 1):
                p.dot(lo + 1 + (hi - lo - 3) * j / n + u, y0 + j, sh(WHITE[3 - u], kf)); p.dot(hi - 1 - (hi - lo - 3) * j / n - u, y0 + j, sh(WHITE[4 - u], kf))
        for yy in (y0, g - 1):
            p.rect(lo, yy, hi, yy + 1, sh(WHITE[3], kf)); p.line([(lo, yy), (hi, yy)], sh(WHITE[4], kf))
        p.line([(lo, y0), (lo, g)], sh(WHITE[4], kf)); p.line([(hi, y0), (hi, g)], sh(WHITE[2], kf))
        p.rect((lo + hi) // 2 - 1, y0 - 2, (lo + hi) // 2, y0, "#4c4c58")
    p.line([(m, y0), (m, g)], "#2a1012" if not glow else "#ffb050", lamps * .8 if glow else 0)
    x, y = int(m + deep * .5 + 1), pk - 1  # the cupola
    p.rect(x - 4, y - 8, x + 4, y, sh(WHITE[3], ks)); p.line([(x - 4, y - 8), (x - 4, y)], sh(WHITE[4], ks)); p.line([(x + 4, y - 8), (x + 4, y)], sh(WHITE[1], ks))
    for j in range(y - 6, y - 1, 2):
        p.line([(x - 2, j), (x + 2, j)], "#5c4c50")
    for j in range(5):
        p.line([(x - 1 - j * 1.2, y - 13 + j), (x + 1 + j * 1.2, y - 13 + j)], sh(SHINGLE[3 if j % 2 else 2], ks))
        p.dot(x - 1 - j * 1.2, y - 13 + j, sh(SHINGLE[4], ks))
    p.line([(x - 6, y - 8), (x + 6, y - 8)], SHINGLE[0])
    lx, ly = x0 + 4, g - 21  # a lantern by the doors
    return wins, (x, y - 14), (lx, ly)


def rooster(p, x, y, t):
    """The weathervane, swinging a little."""
    q = 1.0 - .28 * (1 + sin(t * 2)) * .5
    n = 6 * q
    p.line([(x, y - 9), (x, y)], "#3c3440")
    p.line([(x - n, y - 4), (x + n, y - 4)], "#54485a"); p.poly([(x - n - 2, y - 4), (x - n + 1, y - 6), (x - n + 1, y - 2)], "#54485a")
    p.rect(x + n - 1, y - 6, x + n, y - 3, "#54485a")
    a = q
    p.poly([(x - 3 * a, y - 9), (x + 2 * a, y - 9), (x + 5 * a, y - 14), (x + 3 * a, y - 7), (x - 2 * a, y - 7)], "#c89038")
    p.rect(x - 3 * a - 1, y - 12, x - 3 * a + 1, y - 9, "#e8b850"); p.dot(x - 3 * a, y - 13, "#d84030"); p.dot(x - 3 * a - 2, y - 11, "#ffe090")


def silo(p, x, g, h, w, lit):
    """Hooped staves under a ribbed steel dome, a ladder up the side."""
    top = g - h
    k = lambda a: lit((a - x + w) / (2 * w)) * (1.10 - 1.2 * abs((a - x) / (2 * w)) ** 2)
    for y in range(top, g + 1):
        for i in range(-w, w + 1):
            v = 2.5 + (.5 if (i + 40) % 3 == 0 else 0) - (.7 if (i + 40) % 3 == 2 else 0) - (.6 if (y * 5 + i * 11) % 29 == 0 else 0)
            hoop = (y - top) % 8
            col = pick(STEEL, 3 - hoop) if hoop < 2 and y > top + 2 else pick(STAVE, v)
            p.dot(x + i, y, sh(col, k(x + i)))
    for y in range(g - 4, g + 1):
        for i in range(-w - 1, w + 2):
            p.dot(x + i, y, sh(pick(STONE, 2.4 + (y == g - 4) - 1.4 * ((i + y // 2 * 3) % 6 == 0)), k(x + i)))
    dh = w * 1.15
    for y in range(int(top - dh), top + 1):
        b = (w + 1) * math.sqrt(max(.03, 1 - ((top - y) / dh) ** 2))
        for i in range(int(-b), int(b) + 1):
            q = i / max(1, b)
            rib = abs((q * 2.6 + 9.5) % 1 - .5) < .14
            p.dot(x + i, y, sh(pick(STEEL, 3.2 - 1.5 * rib - (top - y < 2) * 1.2 - .5 * abs(q)), k(x + q * w)))
    p.rect(x - 1, top - dh - 2, x + 1, top - dh, STEEL[1]); p.line([(x - 1, top - dh - 2), (x + 1, top - dh - 2)], STEEL[4])
    for y in range(top + 2, g - 4):
        p.dot(x + w - 5, y, "#4c4c58"); p.dot(x + w - 2, y, "#4c4c58")
        if y % 3 == 0:
            p.line([(x + w - 5, y), (x + w - 2, y)], "#8c94a0")


# ------------------------------------------------------------------ the farmhouse

def window(p, x, y, w, h, lamps, lit=1.0, shut=True, box=True):
    p.rect(x - 1, y - 1, x + w, y + h, WOOD[1]); p.line([(x - 1, y - 1), (x + w, y - 1)], WOOD[4])
    if shut:
        for a in (x - 4, x + w + 1):
            p.rect(a, y - 1, a + 2, y + h, sh("#4c7c8c", lit)); p.line([(a, y - 1), (a, y + h)], sh("#80b0b8", lit))
            for q in range(y + 1, y + h, 2):
                p.dot(a + 1, q, sh("#345c6c", lit))
    for j in range(h):
        for i in range(w):
            if lamps > .2:
                p.dot(x + i, y + j, mixc("#ffe9a0", "#f09a40", j / h * .8), lamps * .95)
            else:
                p.dot(x + i, y + j, "#b8d4dc" if (i + j) % 7 == 1 else "#6c8ca4" if i + j < (w + h) * .45 else "#40566c")
    p.line([(x + w // 2, y), (x + w // 2, y + h - 1)], WOOD[1]); p.line([(x, y + h // 2), (x + w - 1, y + h // 2)], WOOD[1])
    p.line([(x - 2, y + h), (x + w + 1, y + h)], STONE[4])
    if box:
        r = random.Random(x * 31 + y)
        p.rect(x - 1, y + h + 1, x + w, y + h + 2, WOOD[2])
        for q in range(x - 1, x + w + 1):
            p.dot(q, y + h + r.randint(0, 1), r.choice(IVY[1:]))
            if r.random() < .6:
                p.dot(q, y + h, r.choice(("#f05868", "#ffd050", "#fff4ec", "#f490c0")))


def farmhouse(p, x0, x1, g, ev, rd, lit, lamps, door, wins, dorm=None, chim=.80):
    """A plastered cottage on a stone foot, timbered, its tiled roof low over the walls. Returns (windows, chimney, lantern)."""
    n = x1 - x0
    k = lambda a, b=0: lit((a - x0) / n)
    cx = int(x0 + n * chim)
    ct = rd - 11
    masonry(p, cx - 4, ct, cx + 4, rd + 8, 18, lit=lambda a, b: k(a) * (1.1 - .03 * (a - cx + 4)), wide=(4, 6), row=3)
    p.rect(cx - 5, ct - 2, cx + 5, ct - 1, STONE[3]); p.line([(cx - 5, ct - 2), (cx + 5, ct - 2)], STONE[4]); p.line([(cx - 5, ct), (cx + 5, ct)], STONE[0])
    for a in (-2, 2):
        p.rect(cx + a - 1, ct - 5, cx + a, ct - 3, TILE[2]); p.line([(cx + a - 1, ct - 5), (cx + a - 1, ct - 3)], TILE[4])
    plaster(p, x0, ev, x1, g - 5, 61, 1.0, 5)
    for a in range(x0, x1 + 1):  # by the sun
        for b in range(ev, g - 4):
            p.dot(a, b, sh(p.img.getpixel((min(a, V.w - 1), b)), k(a)))
    masonry(p, x0 - 2, g - 5, x1 + 2, g, 62, lit=k, wide=(5, 8), row=3)
    posts = [x0, x0 + n * .33, x0 + n * .66, x1]
    for a in posts:
        beam(p, a, ev, a, g - 5, 2, k=k(a))
    for y in (ev + 1, g - 5):
        beam(p, x0 - 1, y, x1 + 1, y, 2)
    d = int(x0 + n * door)
    out = []
    for q, y, w, h in wins:
        a = int(x0 + n * q)
        window(p, a - w // 2, y, w, h, lamps, k(a))
        out.append((a, y + h / 2, w))
    f = g - 1
    hh = min(17, f - ev - 1)
    p.ell(d - 6, f - hh, d + 6, f - hh + 11, STONE[3]); p.rect(d - 6, f - hh + 6, d + 6, f, STONE[3])
    for q in range(-5, 6, 3):
        p.dot(d + q, f - hh + 1 + abs(q) // 2, STONE[1])
    p.ell(d - 4, f - hh + 2, d + 4, f - hh + 10, "#3f6c5c"); p.rect(d - 4, f - hh + 6, d + 4, f, "#3f6c5c")
    for q in (-2, 0, 2):
        p.line([(d + q, f - hh + 3), (d + q, f)], "#2c5044")
    p.line([(d - 4, f - hh + 5), (d - 4, f)], "#74a88c"); p.dot(d + 3, f - 6, "#ffd860")
    for i in range(2):
        p.rect(d - 7 - i * 2, f + i * 2, d + 7 + i * 2, f + 1 + i * 2, STONE[3]); p.line([(d - 7 - i * 2, f + i * 2), (d + 7 + i * 2, f + i * 2)], STONE[4])

    def edge(y):
        q = (y - rd) / (ev - rd)
        return x0 + 5 - 9 * q, x1 - 5 + 9 * q
    tiles(p, rd, ev + 2, edge, 63, TILE, 5, 4, lambda a, b: k(a) * (.94 + .12 * (b - rd) / (ev - rd)), .12)
    a, b = edge(rd)
    for x in range(int(a) - 1, int(b) + 2):
        p.rect(x, rd - 1, x, rd, TILE[1] if (x - int(a)) % 6 == 0 else sh(TILE[4], k(x)))
    a, b = edge(ev + 2)
    p.line([(a, ev + 3), (b, ev + 3)], WOOD[0])
    if dorm:
        x, z = int(x0 + n * dorm), ev - 3
        p.rect(x - 5, z - 9, x + 5, z, sh("#f0e0ba", k(x)))
        window(p, x - 2, z - 7, 5, 5, lamps, shut=False, box=False)
        out.append((x, z - 5, 5))
        for s in (-1, 1):
            for j in range(3):
                for i in range(9):
                    p.dot(x + s * i, z - 14 + i * .8 + j, sh(pick(TILE, (3.6 if s < 0 else 2.6) - j * .9 - (1 if i % 4 == 3 else 0)), k(x)))
    ivy(p, x1 - 1, g - 3, 8, (g - ev) * 1.15, 8, "#f4a0c0")
    lx, ly = d + 9, f - hh + 7
    p.line([(lx - 1, ly - 4), (lx + 1, ly - 4)], "#302c34"); p.rect(lx - 1, ly - 3, lx + 1, ly, "#ffe090" if lamps > .2 else "#d8c078", lamps); p.line([(lx - 1, ly + 1), (lx + 1, ly + 1)], "#302c34")
    return out, (cx, ct - 6), (lx, ly - 2)


# ------------------------------------------------------------------ the scarecrow and what keeps him company

def plaid(x, y, k):
    a, b = int(x) % 6, int(y) % 6
    col = "#c23a30"
    if a < 2 and b < 2:
        col = "#5c1c24"
    elif a < 2 or b < 2:
        col = "#942a2a"
    if a == 4 or b == 4:
        col = "#e0a04c" if (a == 4) != (b == 4) else "#f8d480"
    return sh(col, k)


def scarecrow(p, x, g, t, side, lit=.9):
    """Button eyes, a stitched grin, a plaid tailcoat and a top hat with a sunflower in it. 58 px from hat to foot."""
    sw = int(math.floor(1.2 * sin(t) + .5))  # the head nods by whole pixels, so nothing shimmers
    k = lambda q: 1.10 - .34 * q if side < 0 else .76 + .34 * q
    r = random.Random(77)
    for i in range(-1, 2):  # the post
        p.line([(x + i, g - 30), (x + i, g + 2)], POST[(4, 2, 1)[i + 1] if side < 0 else (1, 2, 4)[i + 1]], 0, lit)
    y0 = g - 37  # the shoulders
    bx = x
    for s in (-1, 1):  # trousers, one knee patched
        for j in range(15):
            a = bx + s * (3.5 + j * .10) + .8 * sin(t * 2 + j * .05) * j / 15
            for i in range(-2, 3):
                p.dot(a + i, g - 19 + j, sh("#5c6488" if i > -2 else "#7c84a8", k((s * 4 + i + 7) / 14) * (.9 if (j + i) % 5 == 0 else 1)), 0, lit)
        a = bx + s * 5 + .8 * sin(t * 2 + .7)
        for i in range(5):
            p.line([(a - 2 + i, g - 4), (a - 3 + i * 1.5 + sin(t * 3 + i * .3), g - 1 + r.randint(0, 2))], STRAW[i % 4], 0, lit)
    p.rect(bx - 6, g - 11, bx - 3, g - 8, "#c8a048", 0, lit); p.dot(bx - 6, g - 11, "#fff0a4", 0, lit); p.dot(bx - 3, g - 8, "#6c4c20", 0, lit)
    # sleeves along the crossbar, straw at the cuffs
    for s in (-1, 1):
        for i in range(17):
            q = i / 16
            a = bx + s * (6 + i)
            up = y0 + 2 + q * 2.5 + .8 * sin(t * 2 + q * .3 + (s > 0) * .2) * q
            for j in range(int(6.5 - q * 1.2) + (1 if i % 5 == 3 and q > .5 else 0)):
                p.dot(a, up + j, plaid(a + 60, j + 3, k(.5 + s * q * .5) * (1.12 - .10 * j)), 0, lit)
        a, b = bx + s * 23, y0 + 7
        for i in range(8):
            q = (i - 3.5) / 3.5
            fl = 1.3 * sin(t * 2 + i * .17 + s)
            p.line([(a - s, b), (a + s * (6 - abs(q) * 2), b + q * 5 + fl)], STRAW[(i * 3) % 4], 0, lit)
        p.line([(a - s, b - 3), (a - s, b + 3)], "#fff0a4", 0, lit)
    # the coat
    for j in range(24):
        q = j / 23
        w = 7.5 + 1.0 * abs(q - .45) * 2 + (2.6 * (q - .55) if q > .55 else 0)
        fl = 1.5 * sin(t * 2 - q * .4) * max(0, q - .5) * 2
        for i in range(int(-w), int(w) + 1):
            if q > .62 and abs(i) < (q - .62) * 9:  # the tails part
                continue
            if j == 23 and (i * 5) % 3 == 0:
                continue
            col = plaid(i + 60, j, k((i + w) / (2 * w)) * (1 - .10 * (abs(i) > w - 1)))
            p.dot(bx + i + fl * (1 if i > 0 else .7), y0 + j, col, 0, lit)
    for j in range(13):  # lapels and buttons
        p.dot(bx - 3 + j * .22, y0 + j, "#4c1820", 0, lit); p.dot(bx + 3 - j * .22, y0 + j, "#4c1820", 0, lit)
        for i in range(int(-2 + j * .2), int(2 - j * .2) + 1):
            p.dot(bx + i, y0 + j, sh("#f0e4c0", k(.5) - .02 * j), 0, lit)
    for j in (4, 8, 13):
        p.dot(bx, y0 + j, "#ffd860", 0, lit); p.dot(bx, y0 + j + 1, "#8c5c20", 0, lit)
    a, b = int(bx + 3), y0 + 12  # the blue patch
    p.rect(a, b, a + 4, b + 4, "#5c90d0", 0, lit); p.line([(a, b), (a + 4, b)], "#a4ccf4", 0, lit)
    for q in (0, 2, 4):
        p.dot(a + q, b - 1, "#fff4dc", 0, lit); p.dot(a + q, b + 5, "#fff4dc", 0, lit); p.dot(a - 1, b + q, "#fff4dc", 0, lit)
    for i in range(7):  # straw at the collar
        p.line([(bx - 5 + i * 1.7, y0 + 1), (bx - 6.5 + i * 2.2, y0 + 3 + (i * 5) % 3)], STRAW[(i * 3 + 1) % 4], 0, lit)
    p.poly([(bx - 6, y0 - 1), (bx + 6, y0 - 1), (bx + 2, y0 + 4), (bx - 1, y0 + 5)], "#e0a830", 0, lit); p.line([(bx - 6, y0 - 1), (bx + 5, y0 - 1)], "#ffdc70", 0, lit); p.line([(bx + 2, y0 + 1), (bx, y0 + 4)], "#a87420", 0, lit)
    # the head: burlap, sewn
    hx, hy, R = bx + sw, y0 - 9, 8.6
    for j in range(-9, 9):
        w = R * math.sqrt(max(0, 1 - (j / 9.0) ** 2)) * (1.04 if j < 2 else .98)
        for i in range(int(-w), int(w) + 1):
            q = (i + R) / (2 * R)
            v = (3.6 - 2.4 * q if side < 0 else 1.2 + 2.4 * q) - .9 * max(0, j / 8) + (.45 if (i + j) % 2 else -.15) * .7
            p.dot(hx + i, hy + j, pick(BURLAP, v), 0, lit)
    for s in (-1, 1):  # straw hair
        for i in range(4):
            p.line([(hx + s * 6, hy - 3 + i), (hx + s * (9 + (i * 3) % 3), hy + i * 2.2 + .8 * sin(t * 2 + i * .2))], STRAW[(i + 1) % 4], 0, lit)
    for s in (-1, 1):  # button eyes
        a = int(hx + s * 4)
        p.rect(a - 1, hy - 3, a + 1, hy - 1, "#2c2430", 0, lit); p.dot(a - 1, hy - 3, "#a8a0c0", 0, lit); p.dot(a, hy - 2, "#f8f4ff", 0, lit)
    p.dot(hx, hy, "#e07c38", 0, lit); p.rect(hx - 1, hy + 1, hx + 1, hy + 1, "#c85c28", 0, lit)
    for i in range(-5, 6):  # the grin and its stitches
        b = hy + 5 - (abs(i) > 2) - (abs(i) > 4)
        p.dot(hx + i, b, "#4c3020", 0, lit)
        if i % 3 == 0:
            p.dot(hx + i, b - 1, "#4c3020", 0, lit); p.dot(hx + i, b + 1, "#4c3020", 0, lit)
        # the hat, a little askew
    for i in range(-11, 12):
        b = hy - 6 + (i * i) / 60 - i * .06
        p.dot(hx + i, b, sh("#6c5490", k((i + 11) / 22) * 1.2), 0, lit); p.dot(hx + i, b + 1, sh("#4c3a70", k((i + 11) / 22)), 0, lit); p.dot(hx + i, b + 2, "#2c2040", 0, lit)
    for j in range(13):
        w = 6 + .10 * j
        for i in range(int(-w), int(w) + 1):
            b = hy - 7 - j - i * .06
            a = hx + i - j * .12 * (1 if j > 8 else .6)
            v = k((i + w) / (2 * w))
            col = "#5c4684" if j > 3 else "#f0c040"
            if j == 12:
                col = "#8468b0"
            if j <= 3 and j == 0:
                col = "#b07c20"
            p.dot(a, b, sh(col, v * (.86 if (i * 3 + j) % 7 == 0 else 1)), 0, lit)
    p.poly([(hx - 1, hy - 17), (hx + 3, hy - 17), (hx + 3, hy - 14), (hx - 1, hy - 14)], "#58907c", 0, lit); p.dot(hx - 1, hy - 17, "#fff4dc", 0, lit); p.dot(hx + 3, hy - 14, "#fff4dc", 0, lit)
    a, b = hx - 5 * (1 if side < 0 else -1), hy - 9  # its sunflower
    for q in range(8):
        u = TAU * q / 8
        p.dot(a + 2.6 * math.cos(u), b + 2.6 * math.sin(u), "#ffe060" if q % 2 else "#ffc030", 0, lit)
    p.ell(a - 1.6, b - 1.6, a + 1.4, b + 1.4, "#ffc030", 0, lit); p.rect(a - 1, b - 1, a, b, "#6c3c1c", 0, lit)
    return bx + 17, y0 + 3  # where a bird sits


def crow(p, x, y, t, lit=.9):
    look = 1 if .30 < t < .55 else 0
    y -= 1
    p.line([(x - 1, y - 1), (x - 1, y + 1)], "#7c6c5c"); p.line([(x + 1, y - 1), (x + 1, y + 1)], "#7c6c5c")
    p.ell(x - 4, y - 8, x + 4, y - 1, "#20222f", 0, lit); p.poly([(x + 2, y - 5), (x + 9, y - 1), (x + 2, y - 1)], "#181a26", 0, lit)
    p.line([(x - 1, y - 6), (x + 5, y - 2)], "#5468a0", 0, lit); p.line([(x - 1, y - 4), (x + 3, y - 2)], "#3c4a78", 0, lit)
    hx = x - 3 + look * 2
    p.ell(hx - 3, y - 13, hx + 3, y - 7, "#20222f", 0, lit); p.line([(hx - 1, y - 13), (hx + 1, y - 13)], "#5468a0", 0, lit)
    s = 1 if look else -1
    p.poly([(hx + s * 3, y - 11), (hx + s * 7, y - 9), (hx + s * 3, y - 8)], "#e0a040", 0, lit)
    p.dot(hx + s, y - 11, "#fff4c0" if not .90 < t < .94 else "#20222f", 0, lit)


def owl(p, x, y, t):
    y -= 1
    b = .5 + .5 * sin(t * 2)
    p.ell(x - 5, y - 12 - b * .6, x + 5, y, "#7c5838"); p.ell(x - 3, y - 7, x + 3, y, "#e0c494")
    for i, j in ((-1, -5), (1, -4), (0, -2), (-2, -3), (2, -6)):
        p.dot(x + i, y + j, "#8c6440")
    p.line([(x - 5, y - 8), (x - 5, y - 2)], "#4c3424"); p.line([(x + 5, y - 8), (x + 5, y - 2)], "#4c3424")
    p.ell(x - 5, y - 16 - b * .6, x + 5, y - 7 - b * .6, "#946c44")
    p.poly([(x - 5, y - 13 - b * .6), (x - 5, y - 18 - b * .6), (x - 1, y - 15 - b * .6)], "#7c5838"); p.poly([(x + 5, y - 13 - b * .6), (x + 5, y - 18 - b * .6), (x + 1, y - 15 - b * .6)], "#7c5838")
    shut = .46 < t < .52
    for s in (-1, 1):
        a = x + s * 2.5
        p.ell(a - 2, y - 14 - b * .6, a + 1.6, y - 10 - b * .6, "#e8d4a8")
        if shut:
            p.line([(a - 1, y - 12), (a + 1, y - 12)], "#4c3424")
        else:
            p.ell(a - 1.4, y - 13.4 - b * .6, a + 1, y - 11 - b * .6, "#ffc838", .7); p.dot(a, y - 12 - b * .6, "#201418")
    p.poly([(x - 1, y - 11), (x + 1, y - 11), (x, y - 9)], "#e0a040")
    p.line([(x - 2, y), (x - 2, y + 1)], "#e0a040"); p.line([(x + 2, y), (x + 2, y + 1)], "#e0a040")


def pumpkin(p, x, y, r, side, lit=.95, seed=0):
    """Ribbed, its stalk curled, a leaf and a tendril by it, sitting on (x, y)."""
    p.ell(x - r - 2, y - 2, x + r + 3, y + 2, "#2c2a18", 0, lit)
    lobes = ((0, 1.0), (-.36, .98), (.36, .98), (-.68, .86), (.68, .86))
    for q, hh in reversed(lobes):  # rib behind rib, the middle one in front
        cx, rx, ry = x + q * r, r * (.40 if q else .34), r * .80 * hh
        cy = y - ry
        for j in range(int(-ry - 1), int(ry) + 1):
            for i in range(int(-rx - 1), int(rx) + 2):
                d = (i / rx) ** 2 + (j / ry) ** 2
                if d > 1:
                    continue
                v = 2.45 - 1.05 * j / ry + (.75 * i / rx + 1.0 * q) * side - (1.3 if d > .72 else 0)
                p.dot(cx + i, cy + j, pick(PUMPKIN, v), 0, lit)
        p.dot(cx + side * rx * .3, cy - ry * .55, PUMPKIN[4], 0, lit)
    b = y - r * 1.55
    p.line([(x, b + 1), (x, b - 1), (x + 2, b - 3)], "#5c6c2c", 0, lit, 2); p.dot(x, b - 1, "#a8b858", 0, lit)
    s = 1 if seed % 2 else -1
    a, c0 = x + s * (r + 2), y - 1
    p.poly([(a - 4, c0), (a - 1, c0 - 4), (a + 3, c0 - 3), (a + 4, c0 + 1)], "#3c7034", 0, lit); p.line([(a - 3, c0), (a + 3, c0 - 2)], "#8cbc50", 0, lit)


def bale(p, x, y, r, side, lit=.95):
    """A round bale, its rolled end to us."""
    p.ell(x - r - 2, y - 2, x + r + 8, y + 2, "#33402a", 0, lit)
    for i in range(6, -1, -1):  # the roll, going back to the right
        p.ell(x - r + i, y - 2 * r, x + r + i, y, ("#8c6424", "#b08430", "#c89a3c")[i % 3], 0, lit)
    for y0 in range(int(-2 * r), 1):
        for i in range(int(-r), int(r) + 1):
            d = math.sqrt(i * i + (y0 + r) ** 2)
            if d <= r + .3:
                v = (d + math.atan2(y0 + r, i) * .5) % 2.6
                q = 2 if v < 1.2 else 1 if v < 2 else 0
                q += 1 if (i * side - (y0 + r)) > r * .7 else 0
                p.dot(x + i, y + y0, "#8c6424" if d > r - .7 else STRAW[min(3, q)], 0, lit)


def hen(p, x, y, t, i, lit=.9):
    peck = (t * 2 + i * .37) % 1 < .42
    a, b = (("#f8f0e0", "#c0b0a0"), ("#c0683c", "#7c3c28"), ("#e8c890", "#a07848"))[i % 3]
    x, y, f = int(x), int(y), 1 if i % 2 else -1
    p.line([(x - 1, y - 1), (x - 1, y + 1)], "#e8a040", 0, lit); p.line([(x + 1, y - 1), (x + 1, y + 1)], "#e8a040", 0, lit)
    p.ell(x - 3, y - 5, x + 3, y, a, 0, lit); p.poly([(x - f, y - 3), (x - f * 5, y - 7), (x - f * 4, y - 1)], a, 0, lit); p.line([(x - 2, y - 2), (x + 2, y - 2)], b, 0, lit)
    hx, hy = (x + f * 5, y - 1) if peck else (x + f * 3, y - 7)
    p.line([(x + f * 2, y - 3), (hx, hy)], a, 0, lit, 2); p.rect(hx - 1, hy - 1, hx, hy, a, 0, lit); p.dot(hx, hy - 2, "#e03c34", 0, lit); p.dot(hx + (1 if f > 0 else -2), hy, "#f0a838", 0, lit)


def cow(p, x, y, t, i, haze, k):
    """Far off on the hill, grazing."""
    a, b = mixc("#f8f0e4", haze, k), mixc(("#4c3830", "#8c4c2c")[i % 2], haze, k)
    f = 1 if i % 2 else -1
    p.rect(x - 4, y - 5, x + 4, y - 2, a, 0, .4); p.rect(x - 2, y - 5, x, y - 3, b, 0, .4); p.rect(x + 3, y - 4, x + 4, y - 2, b, 0, .4)
    for q in (-4, -2, 2, 4):
        p.line([(x + q, y - 1), (x + q, y)], mixc("#b8a898", haze, k), 0, .4)
    d = 1 if (t * 2 + i * .4) % 1 < .5 else 0
    p.rect(x + f * 5, y - 3 + d, x + f * 6, y - 1 + d, b, 0, .4)


# ------------------------------------------------------------------ the fence and the verge

def fence(p, x0, x1, y, step, side, h=22, rails=(17, 9), lit=.95, gap=None):
    """Split rails on rough posts. y: the posts' feet."""
    r = random.Random(41)
    xs = list(range(x0, x1 + step, step))
    for i, x in enumerate(xs[:-1]):
        for q, up in enumerate(rails):
            a, b = r.randint(-1, 1), r.randint(-1, 1)
            for j in range(step + 1):
                yy = y - up + a + (b - a) * j / step + .8 * math.sin(j / step * math.pi)
                for z in range(4):
                    v = 3.7 - z * 1.0 - (1.1 if (j * 3 + z * 17 + i * 5) % 13 == 0 else 0) - (.7 if math.sin(j * .23 + z * 2.1 + i) > .8 else 0)
                    p.dot(x + j, yy + z, pick(POST, v), 0, lit)
                if up == rails[0] and j % 9 < 2 and r.random() < .5:
                    p.dot(x + j, yy, "#7c9c44", 0, lit)
    for i, x in enumerate(xs):
        tilt = r.uniform(-.05, .05)
        n = h + r.randint(-2, 2)
        for j in range(n + 1):
            for q in range(-2, 4):
                u = (q + 2) / 5
                v = (3.8 - 3.0 * u if side < 0 else .9 + 3.0 * u) - (1.0 if (j * 5 + q * 11 + i * 3) % 17 == 0 else 0) - (.8 if math.sin(q * 2.3 + j * .16 + i) > .85 else 0)
                if j >= n - 1:
                    v = 4 if j == n else 3.4
                    if j == n and q in (-2, 3):
                        continue
                p.dot(x + q + tilt * j, y - j, pick(POST, v), 0, lit)
        for up in rails:  # nails
            p.dot(x + 1, y - up + 1, "#302c34", 0, lit); p.dot(x, y - up + 1, "#c8ccd4", 0, lit)


def lantern_post(p, x, y, h, lamps, side, arm=1):
    beam(p, x, y - h, x, y, 4, POST)
    p.rect(x - 2, y - h - 2, x + 2, y - h - 1, POST[4])
    beam(p, x, y - h + 4, x + arm * 13, y - h + 4, 3, POST); beam(p, x + arm * 1, y - h + 12, x + arm * 8, y - h + 5, 2, POST)
    lx, ly = x + arm * 11, y - h + 6
    p.line([(lx, ly), (lx, ly + 2)], "#6c6478", 0, .9)
    p.poly([(lx - 4, ly + 5), (lx, ly + 2), (lx + 4, ly + 5)], "#34303c"); p.line([(lx - 3, ly + 5), (lx, ly + 2)], "#7c748c")
    p.rect(lx - 3, ly + 6, lx + 3, ly + 13, "#34303c"); p.rect(lx - 2, ly + 6, lx + 2, ly + 12, "#ffe89c" if lamps > .2 else "#a8b8b0", lamps if lamps > .2 else 0)
    if lamps > .2:
        p.rect(lx - 1, ly + 8, lx + 1, ly + 12, "#fffbe0", 1)
    else:
        p.line([(lx - 2, ly + 9), (lx, ly + 7)], "#e8f4f0"); p.rect(lx, ly + 10, lx, ly + 12, "#f0e4c0")
    p.line([(lx, ly + 6), (lx, ly + 7)], "#34303c"); p.rect(lx - 3, ly + 13, lx + 3, ly + 14, "#34303c"); p.line([(lx - 3, ly + 13), (lx + 3, ly + 13)], "#6c6478")
    return lx, ly + 9


def sunflower(p, x, y, h, t, side, i, lit=.95):
    s = 1.2 * sin(t + i * .23)
    p.line([(x, y), (x + s * .4, y - h * .5), (x + s, y - h)], "#4c7c34", 0, lit); p.line([(x + 1, y), (x + 1 + s * .4, y - h * .5)], "#7cb048", 0, lit)
    for q, up in ((-1, .35), (1, .5), (-1, .66)):
        a, b = x + s * .5, y - h * up
        p.poly([(a, b), (a + q * 4, b - 3), (a + q * 7, b), (a + q * 4, b + 1)], "#4c8038", 0, lit); p.line([(a, b), (a + q * 6, b - 1)], "#94c458", 0, lit)
    a, b = x + s, y - h - 2
    for col, n, lo, hi in (("#a86414", 12, 2.0, 5.8), ("#f4ac20", 12, 2.0, 5.2), ("#ffe45c", 6, 2.5, 5.2)):  # petals, back to front
        for q in range(n):
            u = TAU * (q + (.5 if col[1] == "a" else 0)) / n
            p.line([(a + lo * math.cos(u), b + lo * math.sin(u)), (a + hi * math.cos(u), b + hi * math.sin(u))], col, 0, lit, 2 if n == 12 else 1)
    p.ell(a - 2.4, b - 2.4, a + 2.4, b + 2.4, "#5c3418", 0, lit); p.ell(a - 1.4, b - 1.4, a + .6, b + .6, "#9c6830", 0, lit)
