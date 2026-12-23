"""The offerings and trophies about Devotion's living temple (living_devotion_things.py puts them out). A prop's (x, y) is the middle of its foot unless said."""

import math

import numpy as np

from . import living_crafting_props as P
from . import living_questing_props as Q
from .living_crafting_kit import TAU, pick, ramp
from .living_devotion_kit import GOLD, IRON, ring, rnd, turn, unit
from .living_questing_props import wave

LEAF = ramp("16301c 28502a 41763a 66a04c 9ccc68")
IVY = ramp("14241a 243c24 3a5a30 587c40 80a454")
WHEAT = ramp("6a3e10 a4681c d89a30 f4c858 ffeca0 fffbe0")
ROSE = ramp("5a1020 961c34 cc3c50 ee7c84 ffc0c0")
CORAL = ramp("6a1830 a83048 e05c68 ff9890 ffd0c0")
PEARL = ramp("7a7c90 acb0c0 dcd8dc fff4ec ffffff")
SHELL = ramp("7a4a44 b47c6c e4b498 fcdcc0 fff6e8")
KELP = ramp("0e2c20 1c4c2c 34743a 5c9c48 98c868")
HOT = ramp("5a1408 a82c0c ee6414 ffa838 ffe48c fffbd8")
CARD = ramp("a89c98 dcd2c4 fbf4e4 ffffff")
WAX = ramp("46424c 6c6670 958e90 bdb5ac dcd4c4")
COLD = (.52, 1.0, .78)


# ------------------------------------------------------------------ growing things

def climb(c, x, hw, y0, y1, r, seed=1, turns=2.6, z=30, leaf=1.8, every=2, bloom=None, stem=True):
    """A vine wound round a pillar: only what passes in front is seen, with leaves a little past its edge."""
    q = rnd("climb", seed, x)
    n = int((y1 - y0) * 1.5)
    for i in range(n):
        k = i / n
        a = TAU * (k * turns + seed * .13)
        if math.cos(a) < -.25:
            continue
        px, py = x + math.sin(a) * (hw + 1), y1 - (y1 - y0) * k
        if stem:
            c.dots([(px, py)], r[0], z)
        if i % every == 0:
            c.ball(px + q.uniform(-2.4, 2.4), py + q.uniform(-1.6, 1.6), leaf * q.uniform(.7, 1.1), leaf * .8, r, z + 1 + q.random(), .42 + .34 * q.random() - .12 * math.sin(a))
        if bloom is not None and i % 9 == 4:
            fx, fy = px + q.uniform(-2, 2), py + q.uniform(-1, 1)
            c.ball(fx, fy, 1.9, 1.7, bloom, z + 4, .7); c.dots([(fx, fy)], (255, 236, 150))


def tuft(c, x, y, r=LEAF, n=6, h=6, seed=1, z=40):
    q = rnd("tuft", seed, x)
    for k in range(n):
        a = (k / max(1, n - 1) - .5) * 2
        c.tube([(x + a * 2, y), (x + a * 3, y - h * .5), (x + a * (4 + q.random() * 3), y - h * (.7 + .4 * q.random()))], [1.2, 1, .6], r, z + k % 3, .4 + .4 * q.random())


def sheaf(c, x, y, h=30, z=20, lean=0.0, seed=1):
    """Corn, cut and bound: a flared foot, a red band, a head of ears."""
    q = rnd("sheaf", seed, x)
    my = y - h * .48
    for k in range(17):
        a = (k * 7 % 17) / 8 - 1
        c.tube([(x + a * 8.4, y - abs(a) * -.6), (x + a * 3.4, my), (x + a * 8 + lean * h * .5, y - h + 5 + abs(a) * 3)], [1.6, 1.3, 1.2], WHEAT, z + (1 - abs(a)) * 5, .40 + .10 * (k % 3) - .10 * a)
    for k in range(19):
        a = (k * 7 % 19) / 9 - 1
        ex, ey = x + a * 9.6 + lean * h * .52, y - h + 2 + abs(a) * 4.4 - q.random() * 5
        c.lathe(ex, [(ey - 3, .6), (ey - 1, 1.6), (ey + 2, 1.6), (ey + 4, .7)], WHEAT, z + 8 + (1 - abs(a)) * 4, .66 - .12 * a, .1, 0, None, 0, 0, 1, a * .12)
        c.dots([(ex + a - 1, ey - 5), (ex + a + 1, ey - 5), (ex + a, ey - 4)], WHEAT[4], z + 9)
    c.tube([(x - 4.4, my), (x, my + 1.4), (x + 4.4, my)], 3, ROSE, z + 9, .6); c.tube([(x + 1, my + 1), (x + 4, my + 6)], 1.6, ROSE, z + 11, .66)


def fruit(c, x, y, w=17, h=8, z=34):
    P.basket(c, x, y, w, h, z, True)
    apple, pear, plum, grape = ramp("5a1010 a82020 dc4a34 f89468"), ramp("4a5a18 86962c c0c850 f0f098"), ramp("2a1640 5a2c80 8c50b4 c494e0"), ramp("7a3c0c c86c18 f4a440 ffdc90")
    for a, b, s, r in ((-5, 2, 3, apple), (0, 3, 3.2, pear), (5, 2, 3, grape), (-2.6, 5.6, 2.8, grape), (2.8, 5.8, 2.9, apple), (0, 8, 2.4, plum)):
        c.ball(x + a * w / 17, y - h - b + 1, s, s * .95, r, z + 4 + b * .3, .62, .5); c.dots([(x + a * w / 17, y - h - b - s + 1.4)], (70, 44, 20))
    for k in range(5):
        c.ball(x + w * .40 + (k % 2) * 2, y - h + k * 1.4, 1.5, 1.5, plum, z + 9, .6, .6)
    P.basket(c, x, y, w, h, z, False)


def sunflower(c, x, y, h, z=26, s=1.0):
    c.tube([(x, y), (x + 1, y - h * .5), (x, y - h)], 1.4, LEAF, z, .5)
    for k in (.35, .6):
        c.ball(x + (3 if k > .5 else -3), y - h * k, 2.8, 1.4, LEAF, z + 1, .6)
    for k in range(12):
        a = TAU * k / 12
        c.tube([(x + math.cos(a) * 2 * s, y - h + math.sin(a) * 2 * s), (x + math.cos(a) * 5.4 * s, y - h + math.sin(a) * 5.0 * s)], [2, 1], ramp("a4581c e09024 fcc83c fff08c"), z + 3, .66 - .1 * (k % 2))
    c.ball(x, y - h, 2.8 * s, 2.6 * s, ramp("2c140a 5a2c14 8c4c20 b4702c"), z + 5, .5, 0, 0, .5, 3)


def bread(c, x, y, z=52):
    c.ball(x, y - 2, 6, 3, ramp("6a3410 a45c20 d8923c f6c878 ffe8b0"), z, .60, .1)
    for k in (-3, 0, 3):
        c.tube([(x + k - .8, y - 4.4), (x + k + .8, y - 2.4)], 1, ramp("f6d8a0 fff0c8"), z + 4, .7)


# ------------------------------------------------------------------ riches

def coinstack(c, x, y, n, z=26, w=4.2, seed=1):
    q = rnd("stack", seed, x)
    for k in range(n):
        o = q.uniform(-.7, .7)
        yy = y - k * 2
        c.box(x + o - w, yy - 1.4, x + o + w, yy, GOLD, z + 2, .44, None, 0, 0, .12, 1)
        c.dots([(x + o - w + 1 + i, yy) for i in range(0, int(2 * w), 2)], GOLD[1])
        c.dots([(x + o - w + 1.4, yy - 1), (x + o - w + 2.4, yy - 1)], GOLD[5], None, .1, 1)
        c.ball(x + o, yy - 1.4, w, 1.2, GOLD, z + 3 + k * .02, .70, 1)
    c.dots([(x - 1, y - n * 2 + .8), (x, y - n * 2 + .8), (x + 1, y - n * 2 + .8)], GOLD[2])


def coinheap(c, x, y, w, h, z=26, seed=1, r=GOLD):
    q = rnd("heap", seed, x)
    c.ball(x, y - h * .3, w * .9, h * .8, r, z - 4, .30, .6)
    for k in range(int(w * h * .62)):
        u = q.uniform(-1, 1)
        v = q.random() * (1 - abs(u) * math.sqrt(abs(u)))
        c.ball(x + u * w, y - v * h, 2, 1.2, r, z + (1 - v) * 6, .44 + .42 * q.random(), 1)
    for k in range(5):
        c.dots([(x + q.uniform(-w, w) * .7, y - q.random() * h * .6)], (255, 255, 240), None, .4, 1)


def ingot(c, x, y, r, z, w=8, e=0.0):
    c.poly([(x - w / 2 + 1.4, y - 4), (x + w / 2 - 1.4, y - 4), (x + w / 2, y), (x - w / 2, y)], r, z, .56, None, 0, 0, .34, 1, e)
    c.dots([(x + k, y - 4) for k in range(-int(w / 2) + 2, int(w / 2) - 1)], r[-1], None, e, 1)


def ingots(c, x, y, rows, r, z=26, w=8, hot=0, h=5):
    for j in range(rows):
        n = rows - j
        for i in range(n):
            ingot(c, x + (i - (n - 1) / 2) * (w + 1), y - j * h, HOT if hot and j >= rows - hot else r, z + j, w, .85 if hot and j >= rows - hot else 0)


def gem(c, x, y, r, z=40, s=2.4):
    c.poly([(x, y - s * 1.2), (x + s, y - s * .2), (x, y + s), (x - s, y - s * .2)], r, z, .6, None, 0, 0, .4, 1, .12)
    c.dots([(x - 1, y - 1)], (255, 255, 255), None, .5, 1)


# ------------------------------------------------------------------ from the sea

def fan(c, x, y, R, z=30, r=SHELL, tilt=0.0):
    """A great scallop standing on its hinge."""
    sl, X, Y = c.reg(x - R - 1, y - R * 1.1, x + R + 1, y)
    dx, dy = X - x - (Y - y) * tilt, y - Y + 1
    d = np.sqrt(dx * dx + dy * dy)
    u = dx / np.maximum(d, .1)
    edge = R * (1 + .05 * wave(u * 3.4 + .25))
    on = (d <= edge) & (np.abs(u) < .92)
    k = d / R
    t = .62 + .20 * wave(u * 3.6 + .25) - .22 * u - .18 * (1 - k) + .10 * (wave(k * 2.2) > .5)
    c.put(sl, on, pick(r, t), unit(np.stack([u * .5 - .3 * wave(u * 3.6), -.5 * k, np.ones_like(u) * .8], -1)), z + (1 - (k - .5) ** 2 * 3) * 3, .5)
    c.box(x - R * .3, y - 2, x + R * .3, y, r, z + 4, .54, None, 0, 0, .3, .4)


def whelk(c, x, y, z=40, s=1.0, r=SHELL):
    for k in range(5):
        c.ball(x - 5 * s + k * 2.4 * s, y - 2 - k * .3, (1.2 + k * .7) * s, (1.2 + k * .6) * s, r, z + k, .5 + .08 * (k % 2), .6)
    c.ball(x + 5.4 * s, y - 2.4, 1.4, 2, CORAL, z + 7, .5, .6)


def coral(c, x, y, h, seed=1, z=24, r=CORAL, n=5):
    q = rnd("coral", seed, x)

    def grow(px, py, a, ln, w, d):
        nx, ny = px + math.sin(a) * ln, py - math.cos(a) * ln
        c.tube([(px, py), (nx, ny)], [w, w * .8], r, z + d, .56, .1, 0, .3, d)
        if d < 4 and ln > 2:
            for s in (-1, 1):
                grow(nx, ny, a + s * q.uniform(.25, .7), ln * q.uniform(.62, .86), w * .78, d + 1)
        else:
            c.dots([(nx, ny - 1), (nx, ny)], r[-1], None, .1)
    for k in range(n):
        a = (k / max(1, n - 1) - .5) * 1.5
        grow(x + a * 5, y, a * .7, h * .30 * (1 - abs(a) * .3), 2.6, 0)


def starfish(c, x, y, z=60, r=None, s=1.0):
    r = ramp("7a2c10 c85820 f8944c ffd098") if r is None else r
    for k in range(5):
        a = TAU * k / 5 - .3
        c.tube([(x, y), (x + math.sin(a) * 5 * s, y - math.cos(a) * 3.4 * s)], [3 * s, .9], r, z, .62)
    c.dots([(x, y), (x + 1, y - 1), (x - 1, y)], r[-1], None, .1)


def kelp(c, x, y0, y1, seed, t=0.0, z=26, w=2.4, amp=2.4):
    pts = []
    n = 9
    for i in range(n + 1):
        k = i / n
        pts.append((x + amp * k * (math.sin(TAU * (t - k * .8 + seed * .37)) + .5 * math.sin(TAU * (k * 1.6 + seed))), y1 + (y0 - y1) * k))
    c.tube(pts, [w * (1 - .5 * i / n) for i in range(n + 1)], KELP, z, .54, .3, 0, .3, seed)
    for i in range(1, n):
        s = 1 if i % 2 else -1
        px, py = pts[i]
        c.tube([(px, py), (px + s * 3, py - 2), (px + s * 5 + .8 * math.sin(TAU * (t + i * .2)), py - 1)], [1.8, 2, .7], KELP, z + 1, .56 + .1 * s, .3)


def amphora(c, x, y, h=22, z=26, r=None, tilt=0.0):
    r = P.CLAY if r is None else r
    c.lathe(x, [(y - h, 3), (y - h + 1, 3.2), (y - h + 2, 2.2), (y - h * .72, 2.4), (y - h * .6, 5.6), (y - h * .4, 6.2), (y - h * .14, 3), (y - 1, 2.2), (y, 3)], r, z, .58, .3, 0, "n", .24, 5, 1, tilt)
    for s in (-1, 1):
        c.tube([(x + s * 2.4, y - h + 3), (x + s * 5.4, y - h + 3.6), (x + s * 5, y - h * .62)], 1.4, r, z + 2, .56, .3)
    for k in range(-5, 6):
        c.dots([(x + k, y - h * .46 + (k % 2))], r[0], None, 0)


def net(c, x, y, w, h, t, ph, z=12):
    """A net hung to dry from its rod, stirring; what it has caught turns with it."""
    r = ramp("5c5a40 948c60 c8bc88 ecdfb0")
    N, M = max(3, int(w / 5)), int(h / 5)

    def at(i, j):
        k = j / M
        sway = 2.6 * k * math.sin(TAU * (t + ph)) + 1.3 * k * math.sin(TAU * (t - k * .9 + ph))
        sag = math.sin(math.pi * i / N) * 5 * k
        return x - w / 2 + w * i / N * (1 - .10 * k) + w * .05 * k + sway + (1.2 * math.sin(i * 2.1 + j * 1.3)), y + h * k + sag
    for j in range(M):
        for i in range(N):
            a = (at(i, j), at(i + 1, j + 1)) if (i + j) % 2 else (at(i + 1, j), at(i, j + 1))
            c.tube(a, .95, r, z + (i % 2), .62 + .16 * math.sin(i * 1.7 + j) , 0)
    for i in range(N + 1):
        c.dots([at(i, 0)], r[3], z + 3)
    c.tube([(x - w / 2 - 4, y - 1), (x + w / 2 + 4, y - 1)], 2.6, P.OAK, z + 3, .6, 0, 0, .3)
    for i in range(0, N + 1, 2):  # cork floats along its foot
        fx, fy = at(i, M)
        c.ball(fx, fy, 2.4, 2, Q.CORK, z + 5, .64, 0, 0, .3, i); c.dots([(fx, fy)], Q.CORK[0])
    for i, j, kind in ((1, 3, 0), (N - 2, 5, 1), (2, 8, 1), (N - 1, 2, 2), (N // 2, 6, 2)):
        if j >= M:
            continue
        fx, fy = at(i, j)
        if kind == 0:
            starfish(c, fx, fy, z + 6, None, .9)
        elif kind == 1:
            c.ball(fx, fy, 3.4, 3.2, SHELL, z + 5, .66, .5, 0, 0, 0, lambda u, v: np.where((np.abs(u * 2.4) % 1) < .28, -.18, .04))
        else:
            c.ball(fx, fy, 3, 3, ramp("0c4c54 1c8c88 58ccb8 c4fff0"), z + 6, .6, 1, .15); c.dots([(fx - 1, fy - 1)], (255, 255, 255), None, .6, 1)


# ------------------------------------------------------------------ iron

def chain(c, x, y0, y1, t, ph, z=14, r=IRON, amp=2.2, hook=True, e=0.0):
    n = int((y1 - y0) / 4)
    for k in range(n + 1):
        q = k / n
        px = x + amp * q * math.sin(TAU * (t + ph) - q * .9)
        py = y0 + k * 4
        if k % 2 == 0:
            ring(c, px, py, .9, 2.4, r, z, .66, 0, False, 1.3, 1)
        else:
            c.tube([(px, py - 2.4), (px, py + 2.4)], 1.4, r, z + 1, .66, 1)
    if hook:
        c.lathe(px, [(py + 2, 1.4), (py + 5, 2.4), (py + 6, 1.6)], r, z + 3, .6, 1)
        c.tube([(px, py + 6), (px, py + 10), (px + 3, py + 13), (px + 6, py + 11), (px + 6, py + 8)], [2.6, 2.8, 2.6, 2, .9], r, z + 3, .62, 1)
    return px, py


def hammer(c, x, y, h, z=20, head=6, r=IRON, tilt=0.0):
    """Hung head up: (x, y) is its head's middle."""
    c.tube([(x, y), (x + tilt * h, y + h)], 2.2, P.OAK, z, .58, 0, 0, .3)
    c.box(x - head, y - 3, x + head * .7, y + 3, r, z + 3, .58, None, 0, 0, .38, 1)
    c.poly([(x + head * .7, y - 3), (x + head * 1.3, y - 1), (x + head * 1.3, y + 1), (x + head * .7, y + 3)], r, z + 3, .5, None, 0, 0, .3, 1)


def tongs(c, x, y, h, z=20, r=IRON):
    for s in (-1, 1):
        c.tube([(x + s * 1.2, y + h), (x + s * 2.4, y + h * .4), (x, y + h * .24), (x - s * 3, y + 3), (x - s * .6, y)], 1.5, r, z + s, .60, 1)
    c.ball(x, y + h * .24, 1.5, 1.5, r, z + 3, .8, 1)


# ------------------------------------------------------------------ games of chance

PIPS = {1: ((0, 0),), 2: ((-1, -1), (1, 1)), 3: ((-1, -1), (0, 0), (1, 1)), 4: ((-1, -1), (1, -1), (-1, 1), (1, 1)), 5: ((-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)), 6: ((-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1))}


def die(c, x, y, s, face, top, side, z=30, r=None, pip=(40, 20, 60)):
    """A big bone die, seen from a little above and to its left."""
    r = CARD if r is None else r
    d, k = s * .34, s * .30
    c.box(x - s / 2, y - s, x + s / 2, y, r, z, .66, "x", .12, 3, .24, .5)
    c.poly([(x - s / 2, y - s), (x - s / 2 + d, y - s - k), (x + s / 2 + d, y - s - k), (x + s / 2, y - s)], r, z + 1, .92, None, 0, 0, .1, .5, 0, (0, -.8, .6))
    c.poly([(x + s / 2 + 1, y - s), (x + s / 2 + d, y - s - k), (x + s / 2 + d, y - k), (x + s / 2 + 1, y)], r, z - 1, .34, None, 0, 0, .1, .4, 0, (.8, 0, .6))
    for a, b in PIPS[face]:
        c.ball(x + a * s * .28, y - s / 2 + b * s * .28, max(1, s * .10), max(1, s * .10), np.array([pip, pip], float), z + 1, .5, .4)
    for a, b in PIPS[top]:
        c.dots([(x + d / 2 + a * s * .27 - b * d * .34, y - s - k / 2 + b * k * .30)], pip)
    for a, b in PIPS[side]:
        c.dots([(x + s / 2 + d / 2 + .5 + a * d * .26, y - s / 2 - k / 2 + b * s * .27 - a * k * .26)], pip)


SUIT = {"s": ("..#..", ".###.", "#####", "#.#.#", "..#.."), "h": (".#.#.", "#####", "#####", ".###.", "..#.."), "d": ("..#..", ".###.", "#####", ".###.", "..#.."), "c": (".###.", ".###.", "#####", "#.#.#", "..#..")}


def card(c, x, y, a, suit, w=11, h=16, z=30):
    """(x, y) its foot's middle, leaning a turns."""
    ux, uy = math.sin(a), -math.cos(a)
    q = lambda u, v: (x + ux * v - uy * u, y + uy * v + ux * u)
    c.poly([q(-w / 2, 0), q(w / 2, 0), q(w / 2, h), q(-w / 2, h)], CARD, z, .72, None, 0, 0, .40, .1)
    col = (206, 36, 52) if suit in "hd" else (44, 28, 60)
    mx, my = q(0, h / 2)
    for j, row in enumerate(SUIT[suit]):
        for i, ch in enumerate(row):
            if ch == "#":
                c.dots([(mx + i - 2, my + j - 2)], col)
    c.dots([q(-w / 2 + 2, h - 2), q(-w / 2 + 2, h - 3), q(w / 2 - 2, 2), q(w / 2 - 2, 3)], col)


def mask(c, x, y, r, z=14, sad=False, trim=GOLD):
    """A player's mask on the wall, ribbons hanging."""
    for s in (-1, 1):
        c.tube([(x + s * 6, y), (x + s * 8, y + 7), (x + s * 6, y + 13), (x + s * 8, y + 18)], [1.8, 1.8, 1.6, .8], ROSE if s < 0 else LEAF, z - 1, .6)
    c.poly([(x - 7, y - 7), (x + 7, y - 7), (x + 7, y + 1), (x + 4, y + 7), (x, y + 9), (x - 4, y + 7), (x - 7, y + 1)], r, z, .62, None, 0, 0, .3, .5, 0, (0, 0, 1), lambda X, Y: -.26 * (X - x) / 7 - .1 * (Y - y) / 8)
    k = np.array((14, 8, 20.))
    for s in (-1, 1):
        c.dots([(x + s * 4, y - 2 + (0 if sad else 0)), (x + s * 3, y - 2), (x + s * 2, y - (1 if sad else 2)), (x + s * 3, y - 1), (x + s * 5, y - (2 if not sad else 3))], k)
        c.dots([(x + s * 2, y + (3 if sad else 5)), (x + s * 3, y + (4 if sad else 4)), (x + s * 4, y + (5 if sad else 3))], k)
    c.dots([(x - 1, y + (3 if sad else 5)), (x, y + (3 if sad else 5)), (x + 1, y + (3 if sad else 5))], k)
    c.dots([(x + k_, y - 7) for k_ in range(-7, 8)], trim[4], None, 0, 1)
    c.ball(x, y - 8, 1.8, 1.8, trim, z + 4, .7, 1)


def string(c, x0, y0, x1, y1, sag, n, t, ph, cols, lamps, z=22, s=1.0):
    """Paper lanterns on a string, swaying; each is a small lamp."""
    pts = []
    for i in range(17):
        k = i / 16
        pts.append((x0 + (x1 - x0) * k + .8 * math.sin(math.pi * k) * math.sin(TAU * (t + ph)), y0 + (y1 - y0) * k + sag * 4 * k * (1 - k)))
    c.tube(pts, .95, Q.LINEN, z - 2, .5)
    for i in range(n):
        k = (i + .5) / n
        j = k * 16
        a, b = pts[int(j)], pts[min(16, int(j) + 1)]
        f = j - int(j)
        px, py = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
        sw = 1.3 * math.sin(TAU * (t + ph + i * .23))
        r = cols[(i + int(ph * 10)) % len(cols)]
        cy = py + 6 * s
        fl = 1 + .10 * math.sin(TAU * (t * 3 + i * .37 + ph))
        tall = i % 3 == 1
        W, H = (3.4 * s, 5 * s) if tall else (4.6 * s, 4.2 * s)
        sl, X, Y = c.reg(px + sw - W - 1, cy - H - 1, px + sw + W + 1, cy + H + 1)
        u, v = (X - px - sw) / W, (Y - cy) / H
        q = u * u + v * v if not tall else np.maximum(np.abs(u), np.abs(v)) ** 2
        glow = .92 - .42 * (u * u + v * v * .5) - .12 * (np.floor(Y - cy) % 2 == 0)
        c.put(sl, q <= 1, pick(r, np.clip(glow * fl, 0, 1)), (0, 0, 1), z + 4, 0, .94)
        c.box(px + sw - 1.6, cy - H - 1, px + sw + 1.6, cy - H, GOLD, z + 6, .6, None, 0, 0, .2, .8)
        c.box(px + sw - 1.6, cy + H, px + sw + 1.6, cy + H, GOLD, z + 6, .5, None, 0, 0, .2, .8)
        c.tube([(px + sw, cy + H + 1), (px + sw * 1.4, cy + H + 4)], 1.1, r, z + 5, .6, 0, .3)
        lamps.append((px + sw, cy, z + 26, tuple(r[2] / 255), .34 * fl, 34 * s))


def cat(c, x, y, t, z=60):
    """A black one, sitting; its tail and its eyes are never still."""
    r = ramp("0c0a12 1c1828 302a42 4e4664 7a7094")
    q = math.sin(TAU * t)
    c.tube([(x + 5, y - 1), (x + 10, y - 1), (x + 13, y - 4 - q), (x + 12 + q, y - 9 - q)], [2.8, 2.6, 2.2, 1.2], r, z, .6)
    c.lathe(x + 1, [(y - 13, 3), (y - 9, 4.4), (y - 4, 6), (y, 6.4)], r, z + 1, .56, .1)
    c.ball(x - 1, y - 16, 4.4, 3.8, r, z + 5, .62)
    for s in (-1, 1):
        c.poly([(x - 1 + s * 4, y - 17), (x - 1 + s * 3.6, y - 22), (x - 1 + s * .8, y - 19)], r, z + 5, .6, None, 0, 0, .2)
    for s in (-1, 1):
        c.box(x - 1 + s * 2 - 1, y - 2, x - 1 + s * 2, y, r, z + 8, .6, None, 0, 0, .2)
    if (t * 2) % 1 < .93:
        c.dots([(x - 3, y - 16), (x + 1, y - 16)], (206, 255, 110), None, 1)
    c.dots([(x - 1, y - 14)], (200, 120, 140)); c.dots([(x + k, y - 12) for k in range(-3, 3)], (214, 60, 90), None, 0); c.dots([(x - 1, y - 11)], GOLD[4], None, .1, 1)


# ------------------------------------------------------------------ war

STEEL = ramp("2c3038 4c5460 747e8c a0aab4 ccd4da f0f4f6 ffffff")
RED = ramp("40060a 700e12 a81c1c d83c30 f87860")


def rack(c, x, y, h, z=16, n=4, step=5):
    """Spears in their stand."""
    for k in range(n):
        px = x + (k - (n - 1) / 2) * step
        lean = (k - (n - 1) / 2) * .5
        ty = y - h + (k * 5 % 4)
        c.tube([(px, y - 3), (px + lean, ty + 8)], 1.8, P.OAK, z, .56, 0, 0, .3, k)
        c.poly([(px + lean, ty - 3), (px + lean + 2.8, ty + 4), (px + lean + 1, ty + 8), (px + lean - 1, ty + 8), (px + lean - 2.8, ty + 4)], STEEL, z + 3, .66, None, 0, 0, .4, 1)
        c.tube([(px + lean, ty - 2), (px + lean, ty + 7)], .9, STEEL, z + 5, .34, 1)
        c.tube([(px + lean - 1, ty + 9), (px + lean + 1, ty + 9), (px + lean + 2, ty + 14)], [2, 2, .8], RED, z + 4, .62)
    w = n * step / 2 + 2
    for yy in (y - h * .52, y - 7):
        c.box(x - w, yy, x + w, yy + 3, P.TIMBER, z + 6, .58, "h", .4, 3, .3)
        for k in range(n):
            c.dots([(x + (k - (n - 1) / 2) * step, yy + 1)], IRON[5], None, 0, 1)
    for s in (-1, 1):
        c.box(x + s * w - 1, y - h * .56, x + s * w + 1, y, P.TIMBER, z + 7, .52, "v", .4, 4, .3)
    c.box(x - w - 2, y - 3, x + w + 2, y, P.TIMBER, z + 9, .50, "h", .4, 5, .3)


def warshield(c, x, y, R, z=26, a=RED, b=GOLD, kind=0):
    """A round shield leant up; kind 0 a sun, 1 quarters, 2 a ring."""
    cy = y - R
    c.ball(x, cy, R, R, a, z, .58, .3, 0, .16, 4, lambda u, w: np.where((np.abs((u * 4 + 20) % 1 - .5) < .07), -.16, 0))
    sl, X, Y = c.reg(x - R, cy - R, x + R, cy + R)
    dx, dy = X - x, Y - cy
    d = np.sqrt(dx * dx + dy * dy)
    tone = .66 - .2 * dx / R - .2 * dy / R
    if kind == 0:
        q = turn(dx, dy) * 6 + .5
        on = (d < R * .74) & (d > R * .26) & (np.abs(q % 1 - .5) * d * TAU / 6 < R * .20 * (1 - (d / R - .26) * 1.5))
        c.a[sl][on] = pick(b, tone)[on]; c.g[sl][on] = 1
    elif kind == 1:
        on = (d < R - 2) & ((dx > 0) ^ (dy > 0))
        c.a[sl][on] = pick(ramp("3a3030 6c5c58 a89890 dcd0c4"), tone - .06)[on]
    else:
        on = np.abs(d - R * .56) < R * .10
        c.a[sl][on] = pick(b, tone)[on]; c.g[sl][on] = 1
    ring(c, x, cy, R - 1.8, R + .6, IRON if kind == 1 else GOLD, z + 6, .60, 0, g=1)
    c.ball(x, cy, R * .26, R * .26, STEEL, z + 9, .66, 1)
    for k in range(10):
        w = TAU * k / 10
        c.dots([(x + math.cos(w) * (R - .6), cy + math.sin(w) * (R - .6))], STEEL[5], None, 0, 1)
    for a_, b_ in ((-.4, -.45), (.38, .3)):
        c.tube([(x + a_ * R, cy + b_ * R), (x + a_ * R + 3, cy + b_ * R + 3)], .9, a, z + 9, .06)


def helm(c, x, y, z=40, r=STEEL, plume=RED, s=1.0):
    c.lathe(x, [(y - 13 * s, 1.6), (y - 12 * s, 4), (y - 8 * s, 6 * s), (y - 4 * s, 6.2 * s), (y - 1, 5.6 * s), (y, 6.4 * s)], r, z, .6, 1)
    c.box(x - 4 * s, y - 7 * s, x + 4 * s, y - 6 * s, ramp("0c0406 1a0a0c"), z + 7, .3, None, 0, 0, 0)
    c.tube([(x, y - 13 * s), (x, y - 1)], 1.4, GOLD, z + 7, .7, 1)
    c.dots([(x + a, y - b) for a, b in ((-3, 3), (3, 3), (-2, 4), (2, 4))], r[0])
    for k in range(5):
        c.tube([(x, y - 13 * s), (x + 3 + k, y - 18 * s + k * 1.4), (x + 7 + k, y - 13 * s + k * 1.6)], [2, 2.4, .8], plume, z - 1 + k % 2, .72 - .08 * k, 0, 0, .3, k)


def drum(c, x, y, w=11, h=17, z=40):
    c.lathe(x, [(y - h, w), (y - h / 2, w + .5), (y, w)], RED, z, .54, .1, 0, "x", .14, 3)
    for yy in (y - h, y - 3):
        c.lathe(x, [(yy, w + .4), (yy + 1.5, w + .9), (yy + 3, w + .4)], GOLD, z + 2, .58, .9)
    for k in range(-3, 4):
        c.tube([(x + k * w * .30, y - h + 4), (x + (k + .5) * w * .30, y - 4)], .9, Q.LINEN, z + 11, .7); c.tube([(x + (k + 1) * w * .30, y - h + 4), (x + (k + .5) * w * .30, y - 4)], .9, Q.LINEN, z + 11, .56)
    c.ball(x, y - h, w, 2.6, P.HIDE, z + 4, .5); c.ball(x, y - h - .4, w - 1.2, 2, ramp("9c7c54 ccac7c ecd8ac fcf0d0"), z + 5, .66)
    for s in (-1, 1):
        c.tube([(x + s * 1, y - h - 1), (x + s * 9, y - h - 5)], 1.4, P.PALE, z + 9, .6); c.ball(x + s * 1, y - h - 1, 1.6, 1.3, P.RED, z + 10, .6)


# ------------------------------------------------------------------ the dead

SKULL = ramp("3c3844 6c6674 9c969c ccc6c0 efeade ffffff")


def skull(c, x, y, z=44, s=1.0, r=SKULL, glow=None, look=1):
    c.ball(x, y - 6 * s, 5 * s, 4.8 * s, r, z, .66, .2, 0, .1, 3)
    c.box(x - 2.6 * s + look * .6, y - 3 * s, x + 2.6 * s + look * .6, y, r, z + 3, .58, None, 0, 0, .3, .1)
    for q in (-1, 1):
        c.ball(x + q * 2 * s + look * .8, y - 5.4 * s, 1.5 * s, 1.6 * s, ramp("0c0812 1a1424"), z + 5, .4)
        if glow is not None:
            c.dots([(x + q * 2 * s + look * .8, y - 5 * s)], glow, None, 1)
    c.dots([(x + look, y - 3 * s)], r[0] * .4)
    c.dots([(x + k + look * .6, y - 1) for k in (-2, 0, 2)], r[0]); c.dots([(x + k + look * .6, y) for k in (-2, 0, 2)], r[1])
    c.tube([(x - 1, y - 10 * s), (x + 1, y - 8.6 * s), (x + 1.6, y - 7.4 * s)], .8, r, z + 6, .1)


def bone(c, x0, y0, x1, y1, z=44, r=SKULL):
    c.tube([(x0, y0), (x1, y1)], 1.8, r, z, .7)
    for x, y in ((x0, y0), (x1, y1)):
        c.ball(x, y - 1, 1.3, 1.1, r, z + 1, .74); c.ball(x, y + 1, 1.3, 1.1, r, z + 1, .6)


def wax(c, x, y, h, z=36, w=1.8, r=WAX):
    """A grave-candle in its own pool; its flame's foot is at y - h - 1."""
    c.ball(x, y - .4, w * 2.2, 1.4, r, z - 1, .56, .3)
    c.lathe(x, [(y - h, w), (y - h + 1, w * 1.06), (y - 2, w * 1.1), (y - 1, w * 1.6), (y, w * 2)], r, z, .62, .3, .06)
    q = rnd("wax", x, h)
    for k in range(3):
        a = q.randint(-int(w), int(w))
        for j in range(q.randint(1, max(2, h // 2))):
            c.dots([(x + a, y - h + 1 + j)], r[-1], None, .10, .4)
    c.dots([(x, y - h - 1)], (20, 16, 24))


def rose(c, x, y, z=60, r=ROSE, a=0.0, stem=7):
    c.tube([(x, y), (x - math.cos(a) * stem, y + math.sin(a) * stem)], 1, LEAF, z, .4)
    c.dots([(x - math.cos(a) * stem * .5, y + math.sin(a) * stem * .5 - 1), (x - math.cos(a) * stem * .7, y + math.sin(a) * stem * .7 + 1)], LEAF[3], z + 1)
    c.ball(x, y, 2.4, 2.1, r, z + 2, .62); c.dots([(x - 1, y - 1), (x, y - 2)], r[-1]); c.dots([(x, y), (x + 1, y + 1)], r[0])


def raven(c, x, y, t, z=60, s=1):
    """Perched, facing s; it looks about."""
    r = ramp("0c0c16 1c1c2e 323250 565a86 9298c4")
    turn_ = 1 if (t * 1.0) % 1 < .62 else -1
    c.tube([(x - s * 3, y - 5), (x - s * 8, y - 1), (x - s * 11, y + 3)], [4.4, 3.6, 1.6], r, z, .5)
    c.ball(x, y - 6, 4, 4.4, r, z + 1, .56, .5)
    c.tube([(x - s, y - 8), (x - s * 3, y - 4), (x - s * 7, y - 1)], [3, 3.4, 1.4], r, z + 5, .66, .6, 0, 0, 0, 2.2)
    hx = x + s * 2
    c.ball(hx, y - 12, 3, 2.8, r, z + 5, .62, .5)
    c.poly([(hx + turn_ * s * 2, y - 13), (hx + turn_ * s * 7, y - 11), (hx + turn_ * s * 2, y - 10)], ramp("1a1820 3c3a48 706c80"), z + 6, .56, None, 0, 0, .3, .5)
    c.dots([(hx + turn_ * s, y - 12.6)], (180, 255, 222), None, .9)
    for q in (0, 2):
        c.tube([(x + s * (q - 1), y - 2), (x + s * (q - 1), y + 1)], 1, r, z, .7)


def web(c, x, y, s, r, sx=1, z=22, a=.6):
    """A cobweb in a corner: (x, y) the corner; sx the way it spreads."""
    col = np.array((176, 180, 196.))
    for k in range(5):
        q = k / 4 * math.pi / 2
        n = int(r * (1 - .14 * (k % 2)))
        for j in range(n):
            px, py = x + sx * math.cos(q) * j, y + math.sin(q) * j
            blend(c, px, py, col, a * (1 - j / n * .5), z)
    for rr in range(4, int(r), 4):
        for i in range(int(rr * 1.7)):
            q = i / (rr * 1.7) * math.pi / 2
            dip = 1 - .10 * abs(math.sin(q * 4))
            blend(c, x + sx * math.cos(q) * rr * dip, y + math.sin(q) * rr * dip, col, a * .8 * (1 - rr / r * .5), z)


def blend(c, x, y, col, k, z=None):
    x, y = int(math.floor(x + .5)), int(math.floor(y + .5))
    if 0 <= x < c.w and 0 <= y < c.h:
        c.a[y, x] = c.a[y, x] * (1 - k) + np.asarray(col, float) * k
        if z is not None:
            c.z[y, x] = max(c.z[y, x], z)


def rubble(c, x, y, w, h, r, seed=1, z=24):
    q = rnd("rubble", seed, x)
    for k in range(int(w * h * .16)):
        u = q.uniform(-1, 1)
        v = q.random() * (1 - abs(u))
        s = q.uniform(1.6, 4.2) * (1 - v * .3)
        px, py = x + u * w, y - v * h
        c.poly([(px - s, py), (px - s * q.uniform(.5, .9), py - s * q.uniform(.7, 1.2)), (px + s * q.uniform(.1, .6), py - s * q.uniform(.9, 1.4)), (px + s, py - s * q.uniform(.1, .6)), (px + s * .8, py + s * .3)], r, z + (1 - v) * 8, .40 + .3 * q.random(), "x", .3, k, .36)


def drip(c, x, y, h, r, z=54, e=0.0):
    c.tube([(x, y), (x, y + h)], [1.6, 1], r, z, .7, .5, e)
