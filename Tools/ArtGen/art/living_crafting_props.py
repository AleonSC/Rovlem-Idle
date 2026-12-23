"""The props of Crafting's living light workshop (living_crafting.py), each drawn from an origin so the wide and the upright
room can both place it, on living_crafting_kit.py's canvas."""

import math
import random

import numpy as np
from PIL import Image

from . import workshop
from .living_crafting_kit import TAU, grain, pick, ramp, vn

WALL = ramp("341a16 4c281c 683c24 85522f a36c3d bf8850")
TIMBER = ramp("2c1510 4a271a 6e4026 925c34 b57d48 d6a264")
OAK = ramp("3c1d14 5c311c 804926 a5693a c78c4c e6b56c fad79a")
DARK = ramp("1d100e 301b14 47291b 603c26 7d5434 9c6e44")
PALE = ramp("7d461f a56a30 cc9049 e8b668 f8d890 fff2c4")
IRON = ramp("15161c 25272f 3b404b 58606e 7f8a96 aeb9c1 e4ecee")
STEEL = ramp("3f4a5c 64728a 8e9db0 b8c4d0 dde6ea ffffff")
BRASS = ramp("4c2a10 805019 b47e28 dfb045 fadc7e fff8cc")
CLAY = ramp("4e1f15 78301d a04a28 c6683e e28e5c f8bc8c")
HIDE = ramp("38190f 57291a 7c4224 a05e34 c4804a e2ab72")
WOOL = ramp("8c7a6a b6a68e dccfb4 f2ead4 fffdf2")
RED = ramp("4c0f1a 7a1b23 a82f2e d04e3e ec8264")
BLUE = ramp("16213f 21376a 32588c 4e80b6 80b6d8")
GOLD = ramp("6a4416 9c6c20 cf9c34 f0c858 fff0a0")
PLUM = ramp("2a1640 45246a 6b3c98 9a66c4 cfa4ea")
TEAL = ramp("0f3b40 1b6466 2f9890 62cdbc c0fff0")
GREEN = ramp("16301c 28502a 41763a 66a04c 9ccc68")
LINEN = ramp("a08a6e c8b490 e6d8b6 f8f0d8 fffdf4")


def cord(c, x0, y0, x1, y1, z=5, r=PALE, sag=0.0, w=1.0, v=.45):
    c.tube([(x0 + (x1 - x0) * i / 6, y0 + (y1 - y0) * i / 6 + sag * math.sin(math.pi * i / 6)) for i in range(7)], w, r, z, v)


# ------------------------------------------------------------------------------------------------ the room itself

def wall(c, fl, x_step=16, seed=5):
    """Broad planks standing on end: grain, knots, gaps you could post a letter through, nails."""
    r = random.Random(seed)
    s = c.reg(0, 0, c.w - 1, fl)
    sl, X, Y = s
    tone, sd = np.zeros(X.shape), np.zeros(X.shape)
    edges, x = [], -r.randint(0, 6)
    while x < c.w:
        w = x_step + r.choice((-3, -1, 0, 1, 3))
        m = (X >= x) & (X < x + w)
        tone[m] = r.uniform(-.09, .09); sd[m] = r.randint(1, 90)
        edges.append((x, w)); x += w
    g = np.zeros(X.shape)
    for k in np.unique(sd):
        m = sd == k
        g[m] = grain(X[m], Y[m], int(k), True)
    t = .46 + tone + (g - .5) * .50
    n = np.zeros(X.shape + (3,)); n[..., 2] = 1
    for x, w in edges:
        for px, dv, nx in ((x, -.55, 0), (x + 1, .16, -.55), (x + w - 1, -.16, .55)):
            m = X == px
            t = np.where(m, t + dv, t)
            if nx:
                n[m] = (nx, 0, .83)
        if r.random() < .62 and fl > 60:  # a knot: rings the grain flows round
            kx, ky, a, b = x + r.uniform(5, w - 5), r.uniform(18, fl - 14), r.uniform(1.6, 2.6), r.uniform(2.6, 4.4)
            q = np.sqrt(((X - kx) / a) ** 2 + ((Y - ky) / b) ** 2)
            t = np.where((q < 2.1) & (X > x + 1) & (X < x + w - 1), t - np.where(q < .7, .42, np.where((q * 2.4) % 1 < .5, .20, .02)) * np.clip(2.4 - q, 0, 1), t)
    c.put(sl, np.ones(X.shape, bool), pick(WALL, t), n, 0.0, .10)
    for x, w in edges:
        for y in (24, fl - 12):
            for q in (4, w - 4):
                c.dots([(x + q, y)], IRON[4]); c.dots([(x + q, y + 1)], WALL[0])


def floor(c, fl, vx, vy, seed=9):
    """Boards running away from you, worn bright down their middles."""
    s = c.reg(0, fl, c.w - 1, c.h - 1)
    sl, X, Y = s
    r = random.Random(seed)
    dep = (Y - vy) / (c.h - vy)
    u = (X - vx) / dep / 15.0
    i = np.floor(u).astype(int); f = u - i
    rnd = np.array([r.random() for _ in range(256)])
    run = 46 / np.maximum(dep - .30, .05)  # how far along the board
    t = .40 + (rnd[i % 256] - .5) * .26 + (vn(u * 5, run * .10, 4) - .5) * .46 + (vn(u * 17, run * .22, 8) - .5) * .20
    t -= np.where(f < .07 / dep, .48, 0) - np.where((f > .07 / dep) & (f < .15 / dep), .12, 0)
    end = np.abs(((Y - fl) / (c.h - fl) * 1.9 + rnd[(i * 7) % 256] * 1.9) % 1.9 - .8) < .025
    t = np.where(end, t - .42, t)
    n = np.zeros(X.shape + (3,)); n[...] = (0, -.80, .60)
    n[..., 0] = (vn(u * 5, run * .10, 4) - .5) * .5
    c.put(sl, np.ones(X.shape, bool), pick(ramp("22120f 351d15 4c2c1c 684028 865a38 a87a4e"), t), n, (Y - fl) * 2.4, .34)


def skirting(c, fl):
    c.box(0, fl - 5, c.w - 1, fl - 1, TIMBER, 3, .46, "h", .35, 3)
    c.a[fl - 1] *= .55


def beam(c, y1=13, hook=()):
    c.box(0, 0, c.w - 1, y1, TIMBER, 9, .54, "h", .75, 21, .28)
    c.box(0, y1 - 2, c.w - 1, y1, TIMBER, 8, .34, "h", .4, 22, .25)
    for x in range(26, c.w, 74):  # iron straps
        c.box(x, 0, x + 4, y1 + 1, IRON, 10, .45, None, 0, 0, .22, .7)
        c.dots([(x + 2, 4), (x + 2, y1 - 3)], IRON[5], None, 0, .7)
    for x, y in hook:
        c.tube([(x, y1), (x, y1 + 2), (x - 1, y1 + 3)], 1.4, IRON, 11, .6, .8)


def post(c, x, w, y0, y1, seed=1, z=6):
    c.box(x, y0, x + w - 1, y1, TIMBER, z, .62, "v", .70, seed, .34)
    r = random.Random(seed)
    for _ in range(3):  # splits running up it
        a, b = x + r.randint(2, w - 3), r.randint(y0 + 8, y1 - 30)
        for k in range(r.randint(8, 20)):
            c.dots([(a, b + k)], TIMBER[1])
    for y in (y0 + 6, y1 - 8):
        c.dots([(x + w // 2 - 1, y), (x + w // 2, y)], PALE[1]); c.dots([(x + w // 2 - 1, y + 1), (x + w // 2, y + 1)], DARK[0])


def brace(c, x0, y0, x1, y1, w=6, seed=4):
    c.poly([(x0, y0), (x0, y0 - w * 1.5), (x1 - w * 1.5 * (1 if x1 > x0 else -1), y1), (x1, y1)], TIMBER, 7, .58, "h", .5, seed, .34)


# ------------------------------------------------------------------------------------------------ the window

def frame(c, x0, y0, x1, y1, z=8):
    """The window's casing round the glass (x0..x1, y0..y1), its bars and the deep sill (its top is y1 + 2 .. y1 + 6)."""
    for a in ((x0 - 7, y0 - 7, x1 + 7, y0 - 2), (x0 - 7, y0 - 1, x0 - 2, y1 + 2), (x1 + 2, y0 - 1, x1 + 7, y1 + 2)):
        c.box(*a, OAK, z, .40, "h" if a[2] - a[0] > 20 else "v", .5, a[0], .30, .15)
    c.box(x0 - 9, y0 - 9, x1 + 9, y0 - 7, OAK, z + 3, .52, "h", .4, 31, .3, .15)
    for a in ((x0 - 1, y0 - 1, x1 + 1, y0 - 1), (x0 - 1, y0 - 1, x0 - 1, y1 + 1), (x1 + 1, y0 - 1, x1 + 1, y1 + 1)):
        c.box(*a, DARK, z - 3, .2, None, 0, 0, 0)
    for x in (x0 - 5, x1 + 4):
        for y in (y0 - 5, y1 - 1):
            c.dots([(x, y), (x + 1, y)], DARK[0]); c.dots([(x, y - 1)], PALE[2])


def bars(c, x0, y0, x1, y1, z=5):
    mx, my = (x0 + x1) // 2, y0 + (y1 - y0) * 48 // 100
    c.box(x0, my, x1, my + 1, OAK, z, .38, None, 0, 0, .3)
    c.box(mx - 1, y0, mx + 1, y1, OAK, z + 1, .42, None, 0, 0, .3)


def sill(c, x0, x1, y, z=16):
    """y: where things stand on it."""
    s = c.reg(x0, y - 3, x1, y + 1)
    sl, X, Y = s
    c.put(sl, np.ones(X.shape, bool), pick(OAK, .66 + (grain(X, Y * 2, 6) - .5) * .5 - (Y == Y.min()) * .3), (0, -.75, .66), z - 4 + (Y - Y.min()), .35)
    c.box(x0, y + 2, x1, y + 4, OAK, z, .46, "h", .5, 12, .32, .2)
    c.box(x0 + 3, y + 5, x1 - 3, y + 6, DARK, z - 6, .34, "h", .3, 13, .2)
    for x in (x0 + 8, x1 - 13):
        c.poly([(x, y + 6), (x + 5, y + 6), (x + 5, y + 8), (x + 1, y + 14), (x, y + 14)], DARK, z - 8, .5, "v", .4, 3, .3)


def flowerpot(c, x, y):
    c.lathe(x, [(y - 7, 4.4), (y - 6, 4.4), (y - 5, 3.6), (y, 2.8)], CLAY, 18, .62, .12)
    c.dots([(x - 2, y - 3), (x - 1, y - 3), (x, y - 3), (x + 1, y - 3)], CLAY[1])
    r = random.Random(4)
    for k in range(26):
        a, q = r.random() * TAU, math.sqrt(r.random())
        lx, ly = x + math.cos(a) * q * 6.5, y - 11 + math.sin(a) * q * 4.5
        c.ball(lx, ly, 1.6, 1.2, GREEN, 18 + r.random() * 3, .62 - .2 * math.sin(a) * q)
    for lx, ly in ((-4, -14), (1, -16), (5, -13), (-1, -12)):
        c.spr(x + lx - 1, y + ly - 1, (".a.", "abA", ".A."), {"a": (255, 150, 176), "b": (255, 232, 150), "A": (214, 66, 104)}, 22)


def candle(c, x, y, h=7, dish=5):
    """Its flame's foot is at y - h - 1."""
    c.ball(x, y - .5, dish, 1.6, BRASS, 20, .55, .8)
    c.lathe(x, [(y - h, 1.8), (y - 2, 2.0), (y - 1, 2.6)], ramp("b89468 e2cfa0 f8eccc fffbe8"), 21, .72, .2, .10)
    c.dots([(x - 2, y - h + 1), (x - 2, y - h + 2), (x - 2, y - h + 3), (x + 2, y - h + 1)], (255, 246, 214), None, .1)
    c.dots([(x, y - h - 1)], (40, 24, 18))


# ------------------------------------------------------------------------------------------------ hanging on the wall

def herb(c, x, y, kind, s=0.0):
    """A bunch hung head down, leaning s px at its tip."""
    leaf, tip = {"sage": (GREEN, None), "lavender": (GREEN, PLUM), "yarrow": (ramp("3c3418 665a26 8e8036 b8a850"), GOLD)}[kind]
    c.tube([(x, y), (x, y + 6)], 1, PALE, 9, .4)
    r = random.Random(kind)
    for k in range(13):
        a = (k % 7 - 3) / 3
        ln = 15 + r.uniform(-3, 3) - abs(a) * 3
        bx, by = x + a * 4.4 + s * (.7 + .3 * r.random()), y + 7 + ln
        c.tube([(x, y + 6), (x + a * 2.2 + s * .35, y + 7 + ln * .5), (bx, by)], [1, 1.4, 1.1], leaf, 9 + k % 3, .5 - k % 3 * .1)
        for j in range(4 if kind != "yarrow" else 1):
            q = .5 + j * .17
            lx, ly = x + (bx - x) * q, y + 6 + (by - y - 6) * q
            if tip is None:
                c.ball(lx + (j % 2) * 2 - 1, ly, 1.7, 1.2, leaf, 11, .62 - .3 * (k % 3 == 0))
            elif kind == "lavender" and j > 0:
                c.ball(lx, ly, 1.3, 1.3, tip, 11, .74 - .32 * (k % 3 == 0), 0, 0, .5, k + j)
        if kind == "yarrow":
            c.ball(bx, by, 2.4, 1.6, tip, 11, .66 - .22 * (k % 3 == 0), 0, 0, .7, k)
    c.box(x - 1, y + 5, x + 1, y + 7, PALE, 12, .55, None)
    c.dots([(x + 2, y + 8), (x + 3, y + 9)], PALE[3])


def hide(c, x, y, w=26, h=44):
    """A skin laced into a frame of lashed poles."""
    r = random.Random(8)
    cx, cy = x + w / 2, y + h / 2
    pts = []
    for i in range(40):  # legs and neck pull its outline out
        a = TAU * i / 40
        q = 1 + .16 * math.cos(4 * a + math.pi) + .05 * math.sin(3 * a + 1)
        pts.append((cx + math.sin(a) * (w / 2 - 5.2) * q, cy - math.cos(a) * (h / 2 - 5.2) * q))
    for i in range(0, 40, 3):  # the lacing
        px, py = pts[i]
        dx, dy = px - cx, py - cy
        k = min((w / 2 - 1.5) / max(abs(dx), .1), (h / 2 - 1.5) / max(abs(dy), .1))
        c.tube([(px - dx * .06, py - dy * .06), (cx + dx * k, cy + dy * k)], 1, LINEN, 4, .42)
    def skin(X, Y):
        q = np.sqrt(((X - cx) / (w / 2 - 5)) ** 2 + ((Y - cy) / (h / 2 - 5)) ** 2)
        spine = np.clip(1 - np.abs(X - cx + 1.5 * vn(Y * .15, 0 * Y, 3)) / 2.2, 0, 1)
        return (vn(X * .22, Y * .16, 5) - .5) * .50 + (vn(X * .9, Y * .9, 7) - .5) * .20 - np.clip(q - .62, 0, 1) * .55 - spine * .14
    c.poly(pts, HIDE, 6, .66, None, 0, 0, .26, .22, 0, (0, 0, 1), skin)
    for i in range(0, 40, 3):
        px, py = pts[i]
        c.dots([(px - (px - cx) * .10, py - (py - cy) * .10)], HIDE[0])
    bx, by = int(cx) - 2, int(cy) + 5  # the maker's brand
    c.spr(bx, by, (".a.a.", "a.a.a", ".a.a.", "..a.."), {"a": HIDE[0]}, 6)
    for a in ((x + 1, y - 2, x + 1, y + h + 2), (x + w - 1, y - 2, x + w - 1, y + h + 2), (x - 2, y + 1, x + w + 2, y + 1), (x - 2, y + h - 1, x + w + 2, y + h - 1)):
        c.tube([a[:2], ((a[0] + a[2]) / 2 + r.uniform(-.4, .4), (a[1] + a[3]) / 2), a[2:]], 3.2, OAK, 7, .46, .1, 0, .5, a[0])
    for px in (x + 1, x + w - 1):
        for py in (y + 1, y + h - 1):
            c.box(px - 1, py - 2, px + 1, py + 1, PALE, 11, .5, None); c.dots([(px - 1, py - 1), (px + 1, py), (px, py + 1)], PALE[1])


def skein(c, x, y, r, ln=22, s=0.0):
    """A hank of dyed yarn on a peg: tied under the peg, its loops hanging loose."""
    for j in range(ln + 1):
        q = j / ln
        hw = 1.6 if j < 4 else 1.2 if j < 7 else 1.4 + 3.4 * min(1, (j - 6) / 7) if q < .86 else 4.8 * math.sqrt(max(.05, 1 - ((q - .86) / .16) ** 2))
        off = s * q * q
        for k in range(-int(hw + .5), int(hw + .5) + 1):
            v = .50 - .05 * k + (.20 if (k + j // 9) % 2 else -.16) - (.22 if abs(k) >= hw - .6 and k > 0 else 0) + .10 * math.sin(j * .7 + k)
            u = k / (hw + .6)
            c.put(*_px(c, x + k + off, y + j), pick(r, np.array([[v]])), (u, .1, math.sqrt(max(.05, 1 - u * u))), 6 + 3 * (1 - abs(u)))
    c.box(x - 1, y + 4, x + 1, y + 6, LINEN, 11, .5, None, 0, 0, .2)
    c.dots([(x + 2, y + 7), (x + 3, y + 8)], LINEN[2])


def _px(c, x, y):
    x, y = max(0, min(c.w - 1, round(x))), max(0, min(c.h - 1, round(y)))
    return (slice(y, y + 1), slice(x, x + 1)), np.ones((1, 1), bool)


def pegs(c, x0, x1, y, xs):
    c.box(x0, y - 2, x1, y + 2, OAK, 4, .42, "h", .5, 17, .3)
    for x in xs:
        c.ball(x, y, 1.6, 1.6, OAK, 9, .75, .2)


def apron(c, x, y, w=22, h=38):
    cx = x + w / 2
    c.tube([(cx - 5, y + 6), (cx - 2, y - 1), (cx + 2, y - 1), (cx + 5, y + 6)], 1.4, HIDE, 6, .4)
    def folds(X, Y):
        k = np.clip((Y - y - 12) / 20, 0, 1)
        wave = np.array([math.sin((v - cx) * .95 + 1) for v in X[0]])
        return .20 * k * wave + (vn(X * .5, Y * .4, 6) - .5) * .32
    c.poly([(cx - 5, y + 5), (cx + 5, y + 5), (cx + 6, y + 14), (x + w, y + 18), (x + w + 1, y + h - 1), (cx, y + h + 1), (x - 1, y + h - 1), (x, y + 18), (cx - 6, y + 14)], HIDE, 5, .76, None, 0, 0, .26, .22, 0, (0, 0, 1), folds)
    c.box(cx - 7, y + 20, cx + 6, y + 30, HIDE, 7, .84, None, 0, 0, .28, .2)  # its pocket
    for q in range(0, 13, 2):
        c.dots([(cx - 6 + q, y + 29)], PALE[4])
    for q in range(0, 10, 2):
        c.dots([(cx - 7, y + 20 + q), (cx + 6, y + 20 + q)], PALE[3])
    for q, col in ((-4, OAK), (-1, RED), (3, OAK)):  # tools in it
        c.tube([(cx + q, y + 21), (cx + q, y + 14)], 2, col, 7.5, .62)
        c.box(cx + q - 1, y + 18, cx + q, y + 19, BRASS, 8.5, .6, None, 0, 0, 0, .8)
    c.box(cx - 7, y + 20, cx + 6, y + 20, HIDE, 8, .85, None, 0, 0, 0)
    c.tube([(x, y + 18), (x - 3, y + 24), (x - 2, y + 32)], 1.2, HIDE, 6, .5)


def rope(c, x, y):
    """A coil on a nail."""
    for k in range(4):
        rx, ry = 5.2 + k * .5, 8 + k * 1.1
        c.tube([(x + math.sin(TAU * i / 18) * rx, y + ry - math.cos(TAU * i / 18) * ry) for i in range(19)], 1.7, PALE, 5 + k, .42, 0, 0, 0, 0, 3)
    c.box(x - 2, y - 1, x + 1, y + 4, PALE, 10, .5, None)
    c.dots([(x, y - 2)], IRON[5])


# ------------------------------------------------------------------------------------------------ the pegboard and its tools

def pegboard(c, x, y, w=96, h=60):
    c.box(x + 3, y + 3, x + w - 4, y + h - 4, OAK, 2, .60, None, 0, 0, 0, .1)
    s = c.reg(x + 3, y + 3, x + w - 4, y + h - 4)
    sl, X, Y = s
    b = np.floor((Y - y - 3) / 14)
    t = .60 + (vn(X * .05, Y * .9 + b * 9, 4) - .5) * .30 + (vn(X * .18, Y * 1.7, 9) - .5) * .12 - (((Y - y - 3) % 14) == 13) * .34 + (((Y - y - 3) % 14) == 0) * .10
    hole = (((X - x) % 6) == 0) & (((Y - y) % 6) == 0)
    t = np.where(hole, .05, np.where(np.roll(hole, 1, 0), t + .20, t))
    c.put(sl, np.ones(X.shape, bool), pick(OAK, t), (0, 0, 1), 2, .12)
    for a, g in (((x, y, x + w - 1, y + 3), "h"), ((x, y + h - 4, x + w - 1, y + h - 1), "h"), ((x, y, x + 3, y + h - 1), "v"), ((x + w - 4, y, x + w - 1, y + h - 1), "v")):
        c.box(*a, DARK, 6, .58, g, .6, a[0] + a[1], .32, .15)
    for px in (x + 1, x + w - 3):
        for py in (y + 1, y + h - 3):
            c.box(px, py, px + 1, py + 1, BRASS, 7, .7, None, 0, 0, .1, .9)


def tools(c, x, y):
    """Everything hung on it; (x, y) is the board's corner."""
    # the saw
    x -= 2
    c.poly([(x + 9, y + 8), (x + 32, y + 7), (x + 32, y + 17), (x + 9, y + 12)], STEEL, 5, .60, "h", .3, 2, .22, .9, 0, (0, -.12, .99))
    for k in range(9, 32, 2):
        c.dots([(x + k, y + 12.8 + (k - 9) * .20)], STEEL[1], 5, 0, .8)
    c.poly([(x + 31, y + 5), (x + 37, y + 5), (x + 40, y + 9), (x + 39, y + 18), (x + 34, y + 20), (x + 31, y + 16)], HIDE, 7, .70, "h", .4, 5, .34, .3)
    c.box(x + 34, y + 9, x + 36, y + 14, OAK, 2, .22, None, 0, 0, 0)
    c.dots([(x + 32, y + 8), (x + 32, y + 14)], BRASS[4], None, 0, .9)
    # hammer
    x += 1
    c.tube([(x + 49, y + 12), (x + 49, y + 19), (x + 49, y + 30)], [2.2, 2.2, 3.4], PALE, 6, .50, .1, 0, .3, 3)
    c.poly([(x + 43, y + 9), (x + 45, y + 7), (x + 51, y + 7), (x + 52, y + 6), (x + 54, y + 6), (x + 54, y + 13), (x + 52, y + 13), (x + 51, y + 12), (x + 47, y + 12), (x + 43, y + 11)], IRON, 8, .74, None, 0, 0, .34, .9)
    # mallet
    x -= 2
    c.tube([(x + 66, y + 14), (x + 66, y + 28)], 2.6, OAK, 6, .60, .1, 0, .3, 4)
    c.box(x + 61, y + 5, x + 71, y + 14, OAK, 10, .76, "h", .4, 8, .36, .15)
    for q in (x + 62, x + 70):
        c.box(q, y + 5, q, y + 14, DARK, 11, .45, None, 0, 0, .1)
    x -= 1
    # three chisels in a rack
    for k, (q, r) in enumerate(((75, RED), (79, GREEN), (83, OAK))):
        c.lathe(x + q, [(y + 5, .8), (y + 6, 1.7), (y + 9, 1.3), (y + 13, 1.6)], r, 7, .62, .3)
        c.box(x + q - 1, y + 14, x + q + 1, y + 15, BRASS, 8, .6, None, 0, 0, .2, .9)
        c.box(x + q - 1, y + 16, x + q + 1 - (k == 2), y + 24 + k * 2, STEEL, 6, .62, None, 0, 0, .30, 1.0)
        c.dots([(x + q - 1, y + 24 + k * 2)], STEEL[5], None, 0, 1)
    c.box(x + 73, y + 17, x + 85, y + 18, DARK, 9, .6, "h", .3, 5, .3)
    x += 4
    # spool and needle
    for q in (y + 31, y + 41):
        c.lathe(x + 13, [(q, 4.6), (q + 1, 4.6)], OAK, 6, .62)
    c.lathe(x + 13, [(y + 33, 3.8), (y + 40, 3.8)], RED, 6, .62, .1)
    for q in range(33, 41, 2):
        c.tone(x + 9, y + q, x + 17, y + q, .76)
    c.tube([(x + 17, y + 38), (x + 20, y + 41), (x + 22, y + 36), (x + 22, y + 34)], 1, RED, 5, .62)
    c.tube([(x + 22, y + 32), (x + 22, y + 45)], 1, STEEL, 5, .8, 1)
    # the embroidery hoop
    c.ball(x + 35, y + 40, 7, 7, LINEN, 4, .60, 0, 0, .25, 3, lambda u, w: .1 * u)
    c.tube([(x + 35 + 7.4 * math.sin(TAU * i / 24), y + 40 - 7.4 * math.cos(TAU * i / 24)) for i in range(25)], 2, PALE, 6, .50, .2)
    c.box(x + 34, y + 30, x + 36, y + 32, BRASS, 7, .7, None, 0, 0, .2, .9)
    c.spr(x + 31, y + 36, ("..r.r..", ".rRrRr.", "..rgr..", "...g.l.", ".l.gl..", "..lg..."), {"r": RED[3], "R": RED[4], "g": GREEN[2], "l": GREEN[3]}, 5)
    # ruler
    c.box(x + 46, y + 33, x + 68, y + 36, PALE, 4, .66, None, 0, 0, .22, .2)
    for q in range(2, 22, 2):
        c.dots([(x + 46 + q, y + 33)] + ([(x + 46 + q, y + 34)] if q % 4 == 0 else []), DARK[1])
    # the plan: a bow drawn to scale, curling at a corner
    c.poly([(x + 47, y + 39), (x + 68, y + 38), (x + 69, y + 53), (x + 65, y + 54), (x + 47, y + 54)], LINEN, 4, .66, "n", .22, 4, .14)
    c.poly([(x + 65, y + 54), (x + 69, y + 50), (x + 69, y + 53)], LINEN, 6, .25, None, 0, 0, 0)
    for i in range(15):
        c.dots([(x + 50 + i, y + 49 - 5 * math.sin(math.pi * i / 14))], (96, 62, 40))
    for i in range(0, 15, 2):
        c.dots([(x + 50 + i, y + 49)], (150, 112, 74))
    c.dots([(x + 50 + i, y + 51) for i in (0, 1, 2, 4, 5, 6, 7, 9, 10)] + [(x + 57, y + 42), (x + 57, y + 43)], (140, 104, 70))
    c.dots([(x + 57, y + 38), (x + 58, y + 38), (x + 57, y + 39)], RED[3], 6); c.dots([(x + 57, y + 37)], RED[4], 6)
    # awl
    c.lathe(x + 75, [(y + 32, 1.2), (y + 34, 2.4), (y + 38, 1.4)], OAK, 6, .66, .3)
    c.tube([(x + 75, y + 39), (x + 75, y + 48)], 1, STEEL, 5, .75, 1)
    # shears
    sx, sy = x + 88, y - 21
    for s, r in ((1, 0), (-1, 1)):
        c.poly([(sx - s * 2, sy + 28), (sx - s * 1, sy + 28), (sx + s * 2, sy + 41), (sx - s * 0, sy + 42)], STEEL, 6 + r, .56 + r * .16, None, 0, 0, .22, 1)
        c.tube([(sx + s * 2.6 + 2.2 * math.sin(TAU * i / 12), sy + 46 - 3.4 * math.cos(TAU * i / 12)) for i in range(13)], 1.7, BLUE, 7, .70, .4)
    c.box(sx - 1, sy + 40, sx, sy + 41, BRASS, 9, .8, None, 0, 0, 0, 1)


# ------------------------------------------------------------------------------------------------ shelves

def shelf(c, x0, x1, y):
    s = c.reg(x0, y - 1, x1, y)
    sl, X, Y = s
    c.put(sl, np.ones(X.shape, bool), pick(OAK, .64 + (grain(X, Y, 14) - .5) * .4), (0, -.8, .6), 13 + (Y - Y.min()), .3)
    c.box(x0, y + 1, x1, y + 4, OAK, 16, .44, "h", .6, y, .32, .2)
    for x in (x0 + 6, x1 - 10):
        c.poly([(x, y + 5), (x + 4, y + 5), (x + 4, y + 7), (x + 2, y + 9), (x + 1, y + 13), (x, y + 13)], IRON, 8, .30, None, 0, 0, .2, .15)


def pot(c, x, y, h, w, lid=True, r=CLAY, z=9, glaze=None):
    c.lathe(x, [(y - h, w * .62), (y - h + 1, w * .74), (y - h + 2, w * .60), (y - h * .62, w), (y - h * .35, w * .96), (y - 1, w * .62), (y, w * .66)], r, z, .60, .25, 0, "n", .22, int(x))
    for q in (.62, .54):
        c.tone(x - w, y - h * q, x + w, y - h * q, .72)
    if glaze is not None:  # a dipped rim that has run
        for k in range(-int(w * .8), int(w * .8) + 1):
            for j in range(int(h * .26 + 1.8 * vn(k * .6 + x, 0.0, 2) * 2)):
                yy = y - h + 2 + j
                rr = np.interp(yy, [y - h + 2, y - h * .62], [w * .6, w])
                if abs(k) <= rr:
                    c.dots([(x + k, yy)], pick(glaze, np.array(.66 - k / w * .34)), None, 0, .8)
    if lid:
        c.lathe(x, [(y - h - 3, .8), (y - h - 2, 1.4), (y - h - 1, w * .6), (y - h, w * .72)], r, z + 1, .52, .2)


def bottle(c, x, y, h, w, r, z=9, fill=.7):
    neck = h * .40
    c.lathe(x, [(y - h, 1.8), (y - h + 1, 1.4), (y - h + neck * .7, 1.5), (y - h + neck * 1.2, w), (y - 1, w), (y, w * .86)], r, z, .52, 1.0, .20)
    top = y - (h - neck) * fill
    s = c.reg(x - w, y - h, x + w, y)
    sl, X, Y = s
    above = (Y < top) & (c.g[sl] == 1.0)
    c.a[sl][above] = c.a[sl][above] * .55 + np.array((120, 130, 130)) * .35
    c.dots([(x - w + 1.4, top)] + [(x + q, top) for q in range(-int(w) + 2, int(w))], r[-1], None, .3, 1)
    c.dots([(x - w * .55, y - k) for k in range(2, int((h - neck) * .85))], r[-1], None, .45, 1)  # the light down its side, and through it
    c.dots([(x + w * .5, y - k) for k in range(1, 4)], r[-2], None, .4, 1)
    c.lathe(x, [(y - h - 2, 1.5), (y - h, 1.2)], PALE, z + 1, .5)


def jar(c, x, y, h=11, w=5):
    """Glass, full of beads."""
    c.lathe(x, [(y - h, w * .8), (y - h + 2, w), (y - 1, w), (y, w * .9)], ramp("3a4a58 5a7484 88a6b2 bcd6dc"), 9, .42, 1.0, .05)
    r = random.Random(12)
    for k in range(34):
        bx, by = x + r.uniform(-w + 1.4, w - 1.4), y - 1 - r.uniform(0, h - 4)
        col = r.choice((RED, BLUE, GOLD, GREEN, PLUM, TEAL, LINEN))
        c.dots([(bx, by)], col[3], None, .12, .8); c.dots([(bx + 1, by)], col[1], None, .05, .5)
    c.dots([(x - w + 1, y - k) for k in range(2, h - 2)], (232, 246, 250), None, .3, 1)
    c.lathe(x, [(y - h - 3, w * .82), (y - h - 1, w * .86)], OAK, 10, .56)


def bowl(c, x, y, w=6, r=WOOL):
    c.lathe(x, [(y - 6, w), (y - 5, w * .96), (y - 2, w * .62), (y - 1, w * .45), (y, w * .55)], r, 9, .60, .3)
    c.ball(x, y - 6, w, 1.2, DARK, 9, .2)
    c.tube([(x + 1, y - 7), (x + 5, y - 13)], [2.2, 1.6], OAK, 11, .55)


def bolts(c, x, y, rows):
    """Folded cloth, piled: rows of (width, height, ramp, x off), from the bottom."""
    for w, h, r, off in rows:
        x0 = x + off
        c.box(x0, y - h + 1, x0 + w, y, r, 10, .52, None, 0, 0, .18)
        for j in range(0, h, 2):  # the folds at its front
            for q in range(w + 1):
                c.dots([(x0 + q, y - j)], r[max(0, 1 + (q * 7 % 11 == 0))]) if j else None
            c.dots([(x0, y - j - 1), (x0, y - j)], r[3])
        for q in range(1, w, 3):
            c.dots([(x0 + q, y - h + 1)], r[4])
        c.ball(x0 + w, y - h / 2 + .5, 1.6, h / 2, r, 11, .46)
        y -= h


def casket(c, x, y, w=15, h=11):
    c.box(x, y - h + 5, x + w, y, OAK, 11, .46, "h", .5, 5, .3, .3)
    c.lathe(x + w / 2, [(y - h, w / 2 - 1), (y - h + 1, w / 2), (y - h + 4, w / 2 + .5)], OAK, 11, .56, .3, 0, None, 0, 0, .2)
    for q in (2, w - 2):
        c.box(x + q, y - h + 1, x + q + 1, y, BRASS, 13, .55, None, 0, 0, .2, .9)
    c.box(x + w // 2 - 1, y - h + 4, x + w // 2 + 1, y - h + 7, BRASS, 14, .72, None, 0, 0, .25, 1)
    c.dots([(x + w // 2, y - h + 6)], DARK[0])


def ringbox(c, x, y):
    """Open, a ring on its cushion."""
    c.box(x, y - 5, x + 11, y, PLUM, 11, .34, None, 0, 0, .3, .3)
    c.box(x + 1, y - 12, x + 10, y - 6, PLUM, 8, .22, None, 0, 0, .35, .2)
    c.ball(x + 5.5, y - 5, 4.6, 1.8, PLUM, 13, .80)
    c.tube([(x + 5.5 + 2.4 * math.sin(TAU * i / 12), y - 7.6 - 2.4 * math.cos(TAU * i / 12)) for i in range(13)], 1.1, BRASS, 13, .75, 1, .15)
    c.spr(x + 4, y - 12, (".t.", "tTt", ".s."), {"t": TEAL[3], "T": TEAL[4], "s": TEAL[2]}, 14, .55, 1)


# ------------------------------------------------------------------------------------------------ the bench

def bench(c, x0, x1, y, fl):
    """What is behind the things under it. y: where things stand on it (its top is seen from a little above)."""
    c.tone(x0 + 4, y + 8, x1 - 4, fl - 3, .80)  # it is dark under there
    for x in (x0 + 14, x1 - 20):  # the back legs
        c.box(x, y + 8, x + 5, fl - 3, DARK, 6, .30, "v", .4, x, .2)
    c.box(x0 + 8, fl - 10, x1 - 8, fl - 9, OAK, 14, .56, "h", .4, 6, .1)  # the shelf under it
    c.box(x0 + 7, fl - 8, x1 - 7, fl - 5, OAK, 20, .44, "h", .5, 7, .3)


def bench_front(c, x0, x1, y, fl, drawers=3):
    """Its near legs, drawers and top, over what is under it."""
    w = x1 - x0
    for x in (x0 + 5, x1 - 12):
        c.box(x, y + 8, x + 7, fl, OAK, 22, .46, "v", .6, x, .34, .12)
        c.box(x - 1, fl - 3, x + 8, fl, OAK, 23, .40, "h", .4, x + 3, .3)
        for q in (fl - 8, fl - 6):
            c.dots([(x + 3, q), (x + 4, q)], PALE[3])
    c.box(x0 + 13, y + 8, x1 - 13, y + 15, OAK, 19, .30, "h", .4, 9, .2)
    dw = (w - 28) // drawers
    for k in range(drawers):
        a = x0 + 15 + k * dw
        c.box(a, y + 9, a + dw - 4, y + 14, OAK, 21, .54, "h", .7, 40 + k, .34, .2)
        m = a + (dw - 4) // 2
        c.box(m - 3, y + 10, m + 3, y + 10, BRASS, 22, .6, None, 0, 0, .2, .9)
        c.tube([(m - 3, y + 11), (m - 2, y + 13), (m + 2, y + 13), (m + 3, y + 11)], 1.1, BRASS, 24, .72, 1)
    s = c.reg(x0, y - 3, x1, y + 2)
    sl, X, Y = s
    d = np.floor((Y - Y.min()) / 3)
    t = .66 + (grain(X, Y * 1.6 + d * 13, 23) - .5) * .56 - (Y == Y.min()) * .30 - ((Y - Y.min()) == 3) * .16
    c.put(sl, np.ones(X.shape, bool), pick(OAK, t), (0, -.80, .60), 14 + (Y - Y.min()) * 2, .30)
    c.box(x0 - 1, y + 3, x1 + 1, y + 7, OAK, 27, .50, "h", .75, 31, .36, .2)
    r = random.Random(6)
    for _ in range(9):  # cuts and dents along its edge
        q = r.randint(x0 + 6, x1 - 6)
        c.dots([(q, y + 3), (q + 1, y + 4)], OAK[1]); c.dots([(q + 1, y + 3)], OAK[6])
    for q in (x0 + 2, x1 - 3):
        c.dots([(q, y + 5), (q + 1, y + 5)], IRON[5], None, 0, .9)


def under(c, x, y, wide=True):
    """On the bench's low shelf: a basket of rolled leather, seasoned boards, a crate of offcuts."""
    basket(c, x + 14, y, 28, 9, 16)
    for k, (q, r) in enumerate(((4, HIDE), (10, RED), (16, HIDE), (22, BLUE))):
        c.tube([(x + q, y - 8), (x + q + 1, y - 11)], 5, r, 15, .58, .15)
        c.ball(x + q + 1, y - 12, 2.6, 1.4, r, 18, .86); c.dots([(x + q + 1, y - 12), (x + q + 2, y - 12)], r[0])
    basket(c, x + 14, y, 28, 8, 18, False)
    a = x + 37
    for k in range(4):
        q0, q1 = a + (k * 5) % 7, a + 34 - (k * 3) % 5
        c.box(q0, y - 2 - k * 3, q1, y - k * 3, (PALE, OAK, PALE, HIDE)[k], 17, .52, "h", .5, k + 60, .34)
        c.box(q1 - 1, y - 2 - k * 3, q1, y - k * 3, PALE, 18, .75, None, 0, 0, .1)
    if wide:
        b = x + 78
        r = random.Random(3)
        for k in range(8):
            q = b + 2 + k * 3
            c.tube([(q, y - 6), (q + r.randint(-2, 2), y - 10 - r.randint(0, 3))], r.choice((2, 3)), r.choice((PALE, OAK, HIDE)), 15, .62, 0, 0, .3, k)
        for j in range(2):
            c.box(b, y - 7 + j * 4, b + 27, y - 4 + j * 4, OAK, 18, .54, "h", .6, 70 + j, .34)
        for q in (b, b + 25):
            c.box(q, y - 8, q + 2, y, OAK, 20, .46, "v", .4, q, .3)
            c.dots([(q + 1, y - 6), (q + 1, y - 2)], IRON[5])


def basket(c, x, y, w, h, z=12, back=True):
    """Woven willow; x its middle, y its foot."""
    if back:
        c.ball(x, y - h, w / 2, 2.4, DARK, z - 2, .25)
        return
    s = c.reg(x - w / 2, y - h, x + w / 2, y)
    sl, X, Y = s
    rad = w / 2 * (1 - .16 * (Y - y + h) / h)
    u = (X - x) / rad
    over = (np.floor((X - x + 60) / 3) + np.floor((Y - y + 60) / 2)) % 2
    t = .52 - .30 * u + np.where(over, .16, -.12) - (((X - x + 60) % 3) == 0) * .12 - ((Y - y + h) / h) * .10 - ((Y + 1) % 2) * .06
    nz = np.sqrt(np.maximum(.04, 1 - np.clip(u, -1, 1) ** 2))
    c.put(sl, np.abs(u) <= 1, pick(ramp("3e2412 5e3a1c 87592a b27f3e d4a65a efcd88"), t), np.stack([u, 0 * u, nz], -1), z + nz * 5, .08)
    n = int(w / 2) * 2
    for k in range(n + 1):  # a braided rim
        q = x - w / 2 + k * w / n
        c.dots([(q, y - h - 1)], PALE[3 if k % 3 else 1], z + 5); c.dots([(q, y - h)], PALE[2 if (k + 1) % 3 else 4], z + 6)
        c.dots([(q, y - h + 1)], DARK[1], z + 5)


def vise(c, x, y):
    c.box(x + 6, y - 5, x + 18, y + 1, IRON, 24, .44, None, 0, 0, .3, .7)
    c.poly([(x + 6, y - 12), (x + 17, y - 12), (x + 19, y - 9), (x + 18, y - 4), (x + 8, y - 4), (x + 6, y - 7)], IRON, 26, .60, "n", .25, 5, .34, .9)
    c.box(x + 2, y - 13, x + 5, y - 3, IRON, 27, .56, None, 0, 0, .34, .9)
    c.box(x + 2, y - 13, x + 7, y - 12, STEEL, 28, .66, None, 0, 0, .2, 1)
    c.tube([(x - 5, y - 6), (x + 2, y - 6)], 2.4, STEEL, 27, .55, 1, 0, 0, 0, 2)
    c.tube([(x - 5, y - 12), (x - 5, y - 1)], 1.6, IRON, 29, .72, 1)
    for q in (y - 13, y):
        c.ball(x - 5, q, 1.4, 1.4, IRON, 30, .8, 1)
    c.dots([(x + 8, y + 1), (x + 16, y + 1)], IRON[6], None, 0, 1)


def bow(c, x0, x1, y, rise=8):
    """Half carved: one limb smooth and oiled, the other still rough from the knife."""
    n = 26
    pts = [(x0 + (x1 - x0) * i / n, y - rise * max(0, math.sin(math.pi * i / n)) ** .8) for i in range(n + 1)]
    w = [1.4 + 2.6 * max(0, math.sin(math.pi * i / n)) ** .7 for i in range(n + 1)]
    for q in (x0 + 12, x1 - 14):  # the blocks it lies on
        c.box(q, y - 4, q + 6, y + 4, DARK, 19, .6, "h", .4, int(q), .34)
    c.tube(pts, w, PALE, 23, .60, .5, 0, .30, 4)
    r = random.Random(2)
    for i in range(3, n // 2 - 1):  # knife marks
        px, py = pts[i]
        c.dots([(px, py - .6)], PALE[5]); c.dots([(px + 1, py + .6)], PALE[1])
        if r.random() < .5:
            c.dots([(px + 2, py - 2)], PALE[4])
    for k in range(-4, 5):  # its grip, wound in leather
        px = (x0 + x1) / 2 + k
        c.tube([(px, y - rise - 2), (px + .5, y - rise + 2)], 1.2, HIDE, 25, .62 if k % 2 else .34, .2)
    for px, py in (pts[1], pts[-2]):
        c.dots([(px, py)], DARK[0])


CURLS = (("bccd", "a..."), (".cd", "ab."), ("bcc",), ("dc", ".b"), ("bc",), ("cd.", ".cb"), ("d",), (".bcc.", "bd..c", "a...b"))


def shavings(c, x, y, n=9, w=22, seed=3, z=24):
    """Curls of pale wood."""
    r = random.Random(seed)
    key = {"a": PALE[1], "b": PALE[2], "c": PALE[4], "d": PALE[5]}
    for k in range(n):
        s = r.choice(CURLS)
        px, py = x + r.randint(0, w), y - len(s) + 1 + r.randint(-1, 1)
        c.dots([(px + q, py + len(s)) for q in range(len(s[0]) - 1)], np.array(c.a[min(c.h - 1, py + len(s)), min(c.w - 1, px)]) * .6)
        c.spr(px, py, [q[::-1] for q in s] if r.random() < .5 else s, key, z)


def chisel(c, x, y, r=RED):
    c.poly([(x, y - 1), (x + 3, y - 2), (x + 13, y - 2), (x + 13, y), (x, y)], STEEL, 24, .66, None, 0, 0, .28, 1)
    c.box(x + 13, y - 3, x + 14, y, BRASS, 25, .6, None, 0, 0, .3, 1)
    c.tube([(x + 15, y - 1.4), (x + 22, y - 1.4)], [2.4, 3.4], r, 25, .62, .4)


def totem(c, x, y, h=27):
    """x its middle: a carved spirit, a teal stone in its belly."""
    c.box(x - 7, y - 3, x + 7, y, DARK, 23, .60, "h", .4, 3, .34)
    c.lathe(x, [(y - h, 5.4), (y - h + 9, 6), (y - 4, 5.4)], OAK, 18, .62, .2, 0, "wood", .35, 5)
    c.poly([(x - 9, y - h + 1), (x - 6, y - h - 4), (x - 3, y - h - 1), (x, y - h - 6), (x + 3, y - h - 1), (x + 6, y - h - 4), (x + 9, y - h + 1), (x + 8, y - h + 3), (x - 8, y - h + 3)], RED, 26, .60, None, 0, 0, .34, .15)  # its crown
    c.dots([(x + k, y - h + 2) for k in range(-7, 8, 2)], GOLD[3], None, 0, .5)
    t = y - h + 5
    c.poly([(x - 6, t), (x + 6, t), (x + 6, t + 2), (x + 1, t + 3), (x - 1, t + 3), (x - 6, t + 2)], OAK, 27, .72, None, 0, 0, .3)  # brow, eyes, beak, teeth
    for s in (-1, 1):
        c.box(x + s * 3 - 1, t + 3, x + s * 3 + 1, t + 4, LINEN, 25, .8, None, 0, 0, 0)
        c.dots([(x + s * 3, t + 3), (x + s * 3, t + 4)], (24, 14, 14))
    c.poly([(x - 1, t + 2), (x + 1, t + 2), (x + 2, t + 7), (x - 2, t + 7)], GOLD, 28, .60, None, 0, 0, .3, .2)
    c.box(x - 4, t + 8, x + 4, t + 9, DARK, 23, .1, None, 0, 0, 0)
    c.dots([(x + k, t + 8) for k in (-4, -2, 0, 2, 4)], LINEN[3])
    for s in (-1, 1):  # folded wings
        c.poly([(x + s * 4, t + 10), (x + s * 8, t + 11), (x + s * 8, t + 18), (x + s * 5, t + 20), (x + s * 4, t + 16)], BLUE, 26, .56 - .1 * s, None, 0, 0, .34, .15)
        for k in (12, 14, 16):
            c.dots([(x + s * 6, t + k), (x + s * 7, t + k), (x + s * 5, t + k + 1)], BLUE[4 if s < 0 else 3])
    c.ball(x, t + 15, 3, 3, TEAL, 27, .72, 1, .35)
    c.dots([(x - 1, t + 14)], (240, 255, 250), None, .8, 1)
    c.tube([(x + 3.6 * math.sin(TAU * i / 12), t + 15 - 3.6 * math.cos(TAU * i / 12)) for i in range(13)], 1, GOLD, 27, .62, .6)


def gems(c, x, y):
    """On a scrap of velvet."""
    c.poly([(x - 2, y - 1), (x + 14, y - 1), (x + 16, y + 2), (x - 1, y + 2)], BLUE, 24, .30, "n", .2, 2, .2, 0, 0, (0, -.7, .7))
    for q, r in ((0, PLUM), (5, TEAL), (10, RED)):
        c.spr(x + q, y - 4, (".ab.", "abcd", "bcde", ".de."), {"a": (255, 255, 255), "b": r[4], "c": r[3], "d": r[2], "e": r[1]}, 27, .32, 1)


# ------------------------------------------------------------------------------------------------ on the floor

def wheel_still(c, x, y, fl):
    """The spinning wheel but for what turns: hub at (x, y)."""
    for a, b in (((x - 14, fl - 13), (x - 19, fl)), ((x + 20, fl - 18), (x + 25, fl - 1)), ((x + 12, fl - 16), (x + 9, fl - 3))):  # splayed legs
        c.tube([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b], [2.4, 3.6, 2.2], OAK, 12, .46, .1)
        c.box((a[0] + b[0]) / 2 - 2, (a[1] + b[1]) / 2 - 1, (a[0] + b[0]) / 2 + 1, (a[1] + b[1]) / 2, OAK, 15, .74, None, 0, 0, .1)
    c.tube([(x + 1, y), (x + 1, fl - 15)], 3, OAK, 8, .34)  # the far upright


def rim(c, x, y, r, a, z=15):
    """The wheel at an angle: turned spokes, hub and rim (a mark on it shows it turn)."""
    for k in range(8):
        q = a + TAU * k / 8
        dx, dy = math.cos(q), math.sin(q)
        c.tube([(x + dx * 2, y + dy * 2), (x + dx * r * .5, y + dy * r * .5), (x + dx * r * .66, y + dy * r * .66), (x + dx * r, y + dy * r)], [1.4, 1.4, 2.6, 1.3], OAK, z, .58, .15)
    n = 40
    c.tube([(x + math.cos(TAU * i / n) * r, y + math.sin(TAU * i / n) * r) for i in range(n + 1)], 3.6, OAK, z + 2, .52, .35)
    for i in range(n):
        q = TAU * i / n + a
        if i % 5 == 0:
            c.dots([(x + math.cos(q) * r, y + math.sin(q) * r)], OAK[1])
    c.ball(x, y, 3.2, 3.2, OAK, z + 4, .66, .3); c.dots([(x, y)], IRON[5]); c.dots([(x - 1, y - 1)], OAK[6])


def wheel_front(c, x, y, r, fl, a):
    """The bed, the near upright, the flyer with its yarn, the fleece on its distaff, and the treadle going up and down."""
    k = math.sin(a)
    ty = fl - 4 + k * 1.6
    c.tube([(x + math.cos(a) * 3, y + k * 3), (x + 3, ty)], 1, IRON, 20, .6, .4)  # the footman
    c.poly([(x - 9, ty + 1), (x + 9, ty), (x + 10, ty + 2), (x - 9, ty + 3)], OAK, 22, .60, "h", .4, 3, .3)
    c.poly([(x - 21, fl - 13), (x + 27, fl - 21), (x + 27, fl - 17), (x - 21, fl - 9)], OAK, 19, .56, "h", .6, 4, .34, .2)
    c.lathe(x, [(y - 1, 1.4), (y + 4, 1.6), (y + 7, 2.6), (y + 9, 1.4), (y + 14, 2.2), (fl - 15, 1.6)], OAK, 19, .58, .2)
    c.ball(x, y, 1.6, 1.6, IRON, 25, .75, 1)
    mx, my = x + 22, fl - 35  # the flyer
    for q in (mx - 5, mx + 5):
        c.lathe(q, [(my - 5, 1), (my - 4, 1.8), (my - 2, 1.1), (my + 6, 1.7), (my + 9, 1.1), (fl - 19, 1.5)], OAK, 17, .56, .2)
    c.lathe(mx, [(my - 2, 1.2), (my - 1, 2.8), (my + 2, 3.2), (my + 4, 2.6), (my + 5, 1.2)], RED, 18, .62)
    for q in (0, 2):
        c.tone(mx - 3, my + q, mx + 3, my + q, .8)
    for s in (-1, 1):  # the drive band
        c.tube([(x + 2, y + s * r * .98 - (0 if s < 0 else 1)), (mx - 3, my + 1 + s * 2)], 1, WOOL, 16, .5)


def yarnball(c, x, y, r, col, seed=1):
    c.ball(x, y, r, r, col, 14, .60, 0, 0, 0, 0, lambda u, w: np.where(((u * 1.0 + w * (.6 if seed % 2 else -.8)) * r * 1.0 + 20) % 2.4 < 1, .15, -.10))
    c.dots([(x - r * .3, y - r * .5), (x, y - r * .6)], col[4])


def wools(c, x, y):
    c.ball(x, y - 14, 13, 2.4, DARK, 10, .25)
    for q, h, r, col, s in ((-8, 16, 4.4, WOOL, 1), (7, 16, 4.2, PLUM, 2), (0, 18, 4.6, RED, 3), (-3, 14, 4, GOLD, 4), (9, 14, 3.4, WOOL, 5)):
        yarnball(c, x + q, y - h, r, col, s)
    basket(c, x, y, 28, 13, 14, False)
    c.tube([(x + 11, y - 13), (x + 15, y - 8), (x + 14, y - 1), (x + 20, y + 1), (x + 24, y)], 1, PLUM, 20, .75)
    c.tube([(x - 6, y - 12), (x + 2, y - 26)], 1, STEEL, 20, .7, 1); c.ball(x + 2, y - 26, 1.3, 1.3, OAK, 21, .8)


def trunk(c, x, y, w=30, h=20):
    """A banded trunk with a rounded lid."""
    top, lid = y - h, y - h + 8
    s = c.reg(x, top, x + w, y)
    sl, X, Y = s
    k = np.clip((Y - top) / (lid - top), 0, 1)  # the lid turns from facing up to facing you
    ny = -(1 - k) * .9
    n = np.stack([0 * k, ny, np.sqrt(1 - ny * ny)], -1)
    plank = np.where(Y <= lid, np.floor((Y - top) / 3), 4 + np.floor((Y - lid - 1) / 4))
    seam = np.where(Y <= lid, (Y - top) % 3 == 2, (Y - lid - 1) % 4 == 3)
    t = .52 + .24 * (1 - k) + (grain(X, Y + plank * 7, 33) - .5) * .5 - seam * .24 - (Y == lid + 1) * .5 + (Y == lid) * .16
    m = (X - x >= np.clip(2 - (Y - top), 0, 2)) & (x + w - X >= np.clip(2 - (Y - top), 0, 2))
    c.put(sl, m, pick(TIMBER, t), n, 14 + 4 * np.sqrt(k), .2)
    for q in (5, w - 7):
        c.box(x + q, top, x + q + 2, y, IRON, 19, .56, None, 0, 0, .34, .7)
        c.dots([(x + q + 1, y - h + 3), (x + q + 1, y - 8), (x + q + 1, y - 2)], IRON[6], None, 0, 1)
    c.box(x + w // 2 - 2, lid - 2, x + w // 2 + 2, lid + 4, BRASS, 20, .64, None, 0, 0, .3, .8)
    c.dots([(x + w // 2, lid + 1), (x + w // 2, lid + 2)], DARK[0])
    c.box(x + 1, y, x + w - 1, y, DARK, 15, .1, None, 0, 0, 0)


def barrel(c, x, y, w=15, h=28):
    """x its middle: staves of new wood and three finished bows standing in it."""
    top = y - h
    c.ball(x, top, w - 2, 2.8, DARK, 14, .16)
    for a, b, w0, r, s in ((-9, -13, 3, OAK, 26), (-5, -6, 3.4, PALE, 30), (0, 2, 2.6, HIDE, 25), (9, 14, 3, PALE, 23)):
        c.tube([(x + a, top + 2), (x + b, top - s)], w0, r, 15, .56, .1, 0, .4, s)
        c.ball(x + b, top - s, w0 / 2, 1, r, 16, .9)
    for q, r, s in ((4, OAK, 33), (9, RED, 28), (-10, HIDE, 22)):
        k = 1 if q > 0 else -1
        pts = [(x + q + k * 5 * math.sin(math.pi * i / 10), top - s + (s + 2) * i / 10) for i in range(11)]
        c.tube([(pts[0][0], pts[0][1] + 1), (pts[-1][0], pts[-1][1])], .9, LINEN, 16, .8)
        c.tube(pts, [1.2, 1.8, 2.2, 2.4, 2.6, 2.6, 2.6, 2.4, 2.2, 1.8, 1.4], r, 18, .66, .5)
        c.box(pts[5][0] - 1, pts[5][1] - 2, pts[5][0] + 1, pts[5][1] + 2, HIDE, 20, .4, None, 0, 0, .3)
        c.dots([pts[0]], GOLD[4])
    c.lathe(x, [(top + 1, w - 1.6), (top + 4, w - .8), (top + h * .5, w), (y - 3, w - .8), (y, w - 1.8)], OAK, 12, .56, .15, 0, "wood", .5, 11)
    s = c.reg(x - w, top + 1, x + w, y)
    sl, X, Y = s
    b = 1 - .10 * (2 * (Y - top) / h - 1) ** 2
    u = (X - x) / (w * b) * (1 + .25 * ((X - x) / w) ** 2) * 4.2  # the staves narrow towards its sides
    seam = np.abs((u + 20.5) % 1 - .5) < .10
    on = np.abs(X - x) < w * b - 1
    c.a[sl][seam & on] *= .52
    hi = (np.abs((u + 20.5) % 1 - .72) < .11) & on
    c.a[sl][hi] *= 1.18
    for q in (top + 5, y - 8):
        c.lathe(x, [(q, w - .2), (q + 3, w + .1)], IRON, 13.5, .52, .9)
        for j in (-9, 0, 9):
            c.dots([(x + j, q + 1)], IRON[6], None, 0, 1); c.dots([(x + j, q + 2)], IRON[1])
    n = 2 * w - 4
    for k in range(n):
        c.dots([(x - w + 2 + k, top + 1)], OAK[5 if (k // 5) % 2 else 4], 26)


def cushion(c, x, y, r=21):
    """The cat's: quilted, tasselled, a dent in the middle."""
    c.ball(x, y + 1, r + 1, 4.4, DARK, 14, .05)
    c.ball(x, y - 1, r, 4.6, RED, 16, .88, 0, 0, .25, 3, lambda u, w: np.where(np.abs((u * 4 + 8) % 1 - .5) < .07, -.22, 0) + np.where(w > .55, -.14, 0))
    c.ball(x, y - 2, r - 6, 2.2, RED, 17, .76, 0, 0, .2, 5)
    for k in range(-r + 2, r - 1, 3):
        c.dots([(x + k, y - 1 + 4.2 * math.sqrt(max(0, 1 - (k / r) ** 2)))], GOLD[3])
    for s in (-1, 1):
        c.box(x + s * r - 1, y - 2, x + s * r, y + 1, GOLD, 18, .6, None, 0, 0, .3)


def rug(c, cx, y0, y1, back, front):
    """workshop.py's rug (the owner's), with its weave catching the light."""
    im = Image.new("RGBA", (c.w, c.h))
    workshop.rug(im, (cx, y0, y1, back, front))
    a = np.asarray(im).astype(float)
    m = a[..., 3] > 0
    Y, X = np.mgrid[0:c.h, 0:c.w].astype(float)
    k = .92 + .24 * (vn(X * .6, Y * .9, 4) - .5) + .10 * (((X + Y) % 2) - .5) + .10 * (vn(X * .06, Y * .3, 8) - .5)
    c.put((slice(0, c.h), slice(0, c.w)), m, a[..., :3] * k[..., None] * 1.12, (0, -.8, .6), (Y - y0 + 6) * 2.4 + 1, 0)


# ------------------------------------------------------------------------------------------------ the lantern

def lantern(c, x, y, a, chain):
    """Hung from (x, y) on `chain` px, swung a radians. Gives its flame's place."""
    lx, ly = x + math.sin(a) * chain, y + math.cos(a) * chain
    for i in range(int(chain)):
        q = i / chain
        c.dots([(x + (lx - x) * q + (i % 3 == 1), y + (ly - y) * q)], IRON[4 if i % 3 else 5], 14)
    lx, ly = round(lx), round(ly)
    c.tube([(lx - 2, ly + 1), (lx, ly - 1), (lx + 2, ly + 1)], 1, IRON, 14, .7)
    c.poly([(lx - 2, ly + 1), (lx + 2, ly + 1), (lx + 7, ly + 6), (lx - 7, ly + 6)], IRON, 16, .52, None, 0, 0, .34, .9)
    c.dots([(lx - 2, ly + 4), (lx, ly + 4), (lx + 2, ly + 4)], (255, 196, 96), None, .8)
    c.box(lx - 7, ly + 6, lx + 7, ly + 7, BRASS, 17, .50, None, 0, 0, .3, 1)
    s = c.reg(lx - 5, ly + 8, lx + 5, ly + 20)
    sl, X, Y = s
    q = np.clip(1 - np.sqrt(((X - lx) / 7) ** 2 + ((Y - ly - 14) / 9) ** 2), 0, 1)
    c.put(sl, np.ones(X.shape, bool), pick(ramp("c86a1e f09a34 ffc45a ffe08a fff6c8"), .10 + q * 1.1), (0, 0, 1), 15, 0, .95)
    for k in (-6, 0, 6):
        c.box(lx + k, ly + 8, lx + k, ly + 20, IRON, 17, .34, None, 0, 0, 0)
    c.dots([(lx - 4, ly + 9 + j) for j in range(5)], (255, 252, 226), None, 1)
    c.box(lx - 7, ly + 21, lx + 7, ly + 22, BRASS, 17, .46, None, 0, 0, .3, 1)
    c.box(lx - 5, ly + 23, lx + 5, ly + 24, IRON, 16, .4, None, 0, 0, .3, .8)
    c.dots([(lx, ly + 25)], BRASS[4])
    return lx, ly + 15
