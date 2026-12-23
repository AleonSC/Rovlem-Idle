"""The furniture of Questing's guild hall (living_questing.py), on Crafting's canvas (living_crafting_kit.py: every pixel knows
its colour, the way it faces, how far it stands out, how it shines and glows). Only + - * / sqrt floor on numpy arrays, so the art
check matches on any CPU."""

import math
import random

import numpy as np

from . import living_crafting_props as P
from .living_crafting_kit import TAU, grain, pick, ramp, vn

PLASTER = ramp("4a392c 6e573f 917656 ad906b c4a880 d8c09a ead6b4")
STONE = ramp("1b1a20 312f37 4a474f 66626a 847f82 a39d9a c2bbb0 dcd6c8")
SOOT = ramp("0c0a0c 171316 241d1f 352b2a 4a3c37")
TIMBER, OAK, DARK, PALE, IRON, STEEL = P.TIMBER, P.OAK, P.DARK, P.PALE, P.IRON, P.STEEL
BRASS, GOLD, RED, BLUE, GREEN, PLUM, LINEN, HIDE, WOOL = P.BRASS, P.GOLD, P.RED, P.BLUE, P.GREEN, P.PLUM, P.LINEN, P.HIDE, P.WOOL
CORK = ramp("4e311b 6d4726 8c6034 a97a45 c39459 d9ae74")
PAPER = ramp("8e7750 b89e70 d8c294 ecdcb2 f8efd0 fffbea")
AGED = ramp("7a5c36 a58350 c8a56c dfc48c efdcae faf0cc")
FUR = ramp("33190e 56301a 7c4a28 a2683a c68a52 e2b07a f6d4a8")
BONE = ramp("5c4a3a 8a745a b49c78 d6c29c efe0c0 fffaea")
HORN = ramp("3a2a20 604632 8c6a4a b8946a dcbf94 f6e4c2")

LETTERS = {"Q": (".##.", "#..#", "#..#", "#..#", "#.##", ".###"), "U": ("#..#", "#..#", "#..#", "#..#", "#..#", ".##."), "E": ("####", "#...", "###.", "#...", "#...", "####"),
           "S": (".###", "#...", ".##.", "...#", "...#", "###."), "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..")}


def wave(x):
    """sin(TAU * x) of an array, by Bhaskara's fraction (within 0.002): np.sin's last digit depends on the CPU."""
    u = (x - np.floor(x)) * 2
    k = np.where(u < 1, u, u - 1)
    k = k * (1 - k)
    return np.where(u < 1, 16, -16) * k / (5 - 4 * k)


# ------------------------------------------------------------------------------------------------ the room

def stones(c, x0, y0, x1, y1, z=4, rh=9, bw=17, seed=1, r=STONE, v=.50, m=None, round_=1.6, warm=0.0):
    """Dressed stones in courses, each its own tone, their edges rounded off into the mortar. m(X, Y): where to lay them."""
    s = c.reg(x0, y0, x1, y1)
    if not s:
        return
    sl, X, Y = s
    rr = random.Random(seed)
    t, d = np.zeros(X.shape), np.full(X.shape, 9.0)
    n = np.zeros(X.shape + (3,)); n[..., 2] = 1
    tint = np.zeros(X.shape)
    y, row = y0, 0
    while y <= y1:
        h = rh + rr.choice((-1, 0, 0, 1))
        x = x0 - rr.uniform(0, bw)
        while x <= x1:
            w = bw * rr.uniform(.62, 1.35)
            q = (X >= x) & (X < x + w) & (Y >= y) & (Y < y + h)
            if q.any():
                l, rt, u, b = X[q] - x, x + w - 1 - X[q], Y[q] - y, y + h - 1 - Y[q]
                e = np.minimum(np.minimum(l, rt), np.minimum(u, b))
                corner = np.minimum(l, rt) + np.minimum(u, b) < 1.2
                d[q] = np.where(corner, 0, e)
                t[q] = v + rr.uniform(-.13, .13)
                tint[q] = rr.uniform(-1, 1)
                nx = np.clip(1 - rt / round_, 0, 1) - np.clip(1 - l / round_, 0, 1)
                ny = np.clip(1 - b / round_, 0, 1) - np.clip(1 - u / round_, 0, 1)
                n[q] = np.stack([nx * .7, ny * .8, np.ones_like(nx)], -1)
            x += w
        y += h; row += 1
    n[..., 0] += (vn(X * .42, Y * .42, seed + 2) - .5) * .8; n[..., 1] += (vn(X * .42, Y * .42, seed + 7) - .5) * .8
    n /= np.sqrt((n * n).sum(-1, keepdims=True))
    t = t + (vn(X * .5, Y * .5, seed) - .5) * .26 + (vn(X * 1.1, Y * 1.1, seed + 4) - .5) * .16 - n[..., 1] * .16 - n[..., 0] * .08
    joint = d < .5
    t = np.where(joint, .21 + (vn(X * .9, Y * .9, seed + 9) - .5) * .12, t)
    col = pick(r, t) * (1 + tint[..., None] * np.array((.05, .0, -.05)) + warm * np.array((.10, .0, -.12)))
    on = np.ones(X.shape, bool) if m is None else m(X, Y)
    c.put(sl, on, col, n, z - joint * 1.2, .16)


def plaster(c, fl, foot, seed=3, bare=()):
    """Trowelled lime plaster over rubble; `bare`: spots (x, y, rx, ry) where it has come away."""
    s = c.reg(0, 0, c.w - 1, fl)
    sl, X, Y = s
    big, mid, fine = vn(X * .030, Y * .045, seed), vn(X * .12, Y * .16, seed + 1), vn(X * .55, Y * .5, seed + 2)
    t = .54 + (big - .5) * .26 + (mid - .5) * .12 + (fine - .5) * .10
    n = np.stack([(vn(X * .07 + .6, Y * .10, seed + 1) - vn(X * .07, Y * .10, seed + 1)) * .42, (vn(X * .07, Y * .10 + .6, seed + 1) - vn(X * .07, Y * .10, seed + 1)) * .42, np.ones(X.shape)], -1)
    n /= np.sqrt((n * n).sum(-1, keepdims=True))
    c.put(sl, np.ones(X.shape, bool), pick(PLASTER, t), n, 0.0, .04)
    for x, y, rx, ry in bare:
        def hole(X, Y, k=1.0):
            return ((X - x) / rx) ** 2 + ((Y - y) / ry) ** 2 + (vn(X * .28, Y * .28, seed + 5) - .5) * 1.5 < k
        s = c.reg(x - rx * 1.5 - 2, y - ry * 1.5 - 2, x + rx * 1.5 + 2, y + ry * 1.5 + 2)
        sl, X, Y = s
        c.a[sl][hole(X, Y - 1, 1.0)] *= 1.16
        stones(c, x - rx * 1.5, y - ry * 1.5, x + rx * 1.5, y + ry * 1.5, -1.6, 7, 11, int(x + y), STONE, .46, lambda X, Y: hole(X, Y), 1.2, .9)
        rim = hole(X, Y) & ~hole(X, Y - 1)
        c.a[sl][rim] *= .45
    r = random.Random(seed + 40)
    for _ in range(c.w // 34):  # cracks
        x, y = r.uniform(0, c.w), r.uniform(24, 60)
        for _ in range(r.randint(8, 22)):
            c.dots([(x, y)], PLASTER[2])
            x += r.choice((-1, 0, 0, 1)); y += r.choice((0, 1, 1))
    stones(c, 0, foot, c.w - 1, fl - 1, 3, 9, 19, seed + 6, STONE, .46)
    c.box(0, foot - 4, c.w - 1, foot - 1, TIMBER, 6, .60, "h", .6, 12, .34, .1)  # the rail over the footing
    c.tone(0, fl - 2, c.w - 1, fl - 1, .6)


def beam(c, y1, corbels=()):
    c.box(0, 0, c.w - 1, y1, TIMBER, 14, .46, "h", .75, 21, .30, .1)
    c.box(0, y1 - 4, c.w - 1, y1 - 3, TIMBER, 14.5, .22, None, 0, 0, 0)  # a run of carved lozenges
    for x in range(5, c.w, 11):
        c.spr(x - 2, y1 - 11, ("..a..", ".aba.", "ab.ca", ".acd.", "..d.."), {"a": TIMBER[4], "b": GOLD[2], "c": TIMBER[2], "d": TIMBER[0]}, 14.5)
    for x, w in corbels:
        for i in range(12):
            q = (1 - i / 12) ** .6
            c.box(x - w / 2 - 6 * q, y1 + 1 + i, x + w / 2 + 6 * q, y1 + 1 + i, TIMBER, 14 - i * .3, .64 - .035 * i, None, 0, 0, .12)
        c.box(x - w / 2 - 7, y1 - 1, x + w / 2 + 7, y1 + 1, TIMBER, 15, .66, "h", .4, int(x), .3)
        c.box(x - 2, 1, x + 2, y1 - 2, IRON, 15, .48, None, 0, 0, .24, .7)
        c.dots([(x, 4), (x, y1 - 5)], IRON[6], None, 0, 1)


def post(c, x, w, y0, y1, seed):
    c.box(x - w / 2, y0, x + w / 2, y1, TIMBER, 9, .58, "v", .75, seed, .34, .08)
    for dx in (-w / 2 + 3, w / 2 - 3):  # a chamfer cut down both arrises
        c.box(x + dx, y0 + 26, x + dx, y1 - 14, TIMBER, 9, .30 if dx < 0 else .74, None, 0, 0, 0)
    for y in (y0 + 20, y1 - 8):
        c.dots([(x - 1, y), (x, y)], PALE[1]); c.dots([(x - 1, y + 1), (x, y + 1)], DARK[0])
    c.box(x - w / 2 - 2, y1 - 5, x + w / 2 + 2, y1 + 1, STONE, 10, .52, None, 0, 0, .3)


def brace(c, x0, y0, x1, y1, seed=4):
    """A curved knee from a post (x0, y0) up to the beam (x1, y1)."""
    pts = []
    for i in range(9):
        k = i / 8
        bx, by = x0 + (x1 - x0) * .22, y0 + (y1 - y0) * .78
        pts.append(((1 - k) ** 2 * x0 + 2 * k * (1 - k) * bx + k * k * x1, (1 - k) ** 2 * y0 + 2 * k * (1 - k) * by + k * k * y1))
    c.tube(pts, [8, 7, 6.4, 6, 6, 6, 6.4, 7, 8], TIMBER, 5, .52, .08, 0, .5, seed)


def carpet(c, cx, y0, y1, back, front, r=BLUE, star=GOLD):
    s = c.reg(cx - front - 6, y0, cx + front + 6, y1)
    sl, X, Y = s
    v = (Y - y0) / (y1 - y0)
    hw = back + (front - back) * v
    u = (X - cx) / hw
    e = np.minimum((1 - np.abs(u)) * hw, np.minimum(Y - y0, y1 - Y) * 1.0)
    side, tb = (1 - np.abs(u)) * hw, np.minimum(Y - y0, y1 - Y)
    t = .50 + (vn(X * .7, Y * 1.1, 4) - .5) * .28 + .10 * (((X + Y) % 2) - .5)
    col = pick(r, t)
    g = pick(star, t + .06)
    rd = pick(RED, t)
    w = (np.abs(u) * back) % 26 - 13
    dia = np.abs(w) / 9 + np.abs(v - .5) / .34
    col = np.where((dia < 1)[..., None], rd, col); col = np.where(((dia < 1.18) & (dia > .9))[..., None], g, col); col = np.where((dia < .30)[..., None], g, col)
    band = (side < 9) | (tb < 1.8)
    col = np.where(band[..., None], rd, col)
    col = np.where((((side >= 8) & (side < 9.6) & (tb >= 1.5)) | ((tb >= 1.5) & (tb < 2.6) & (side > 8)))[..., None], g, col)
    col = np.where(((side < 9) & (((Y + np.floor(side / 3)) % 4) < 1.2) & (side > 1.5))[..., None], g, col)
    col = np.where((e < .9)[..., None], pick(r, t - .3), col)
    c.put(sl, np.abs(u) <= 1, col, (0, -.8, .6), 2 + (Y - y0) * 2.4 + 40, 0)
    for k in range(int(y0), int(y1) + 1, 2):  # its fringe
        h = back + (front - back) * (k - y0) / (y1 - y0)
        for sgn in (-1, 1):
            for j in (1, 2, 3):
                c.dots([(cx + sgn * (h + j), k)], LINEN[2 if j < 3 else 1])


# ------------------------------------------------------------------------------------------------ the quest board

def board(c, x0, y0, x1, y1, title=True):
    c.box(x0 - 1, y0 - 1, x1 + 1, y1 + 1, CORK, 3, .52, None, 0, 0, 0)
    sl, X, Y = c.reg(x0, y0, x1, y1)
    c.a[sl] = pick(CORK, .50 + (vn(X * .9, Y * .9, 3) - .5) * .5 + (vn(X * .13, Y * .13, 5) - .5) * .30)
    r = random.Random(2)
    for _ in range((x1 - x0) * (y1 - y0) // 40):
        c.dots([(r.randint(int(x0), int(x1)), r.randint(int(y0), int(y1)))], CORK[r.choice((0, 0, 5))])
    for a, g in (((x0 - 7, y0 - 6, x1 + 7, y0 - 1), "h"), ((x0 - 7, y1 + 1, x1 + 7, y1 + 6), "h"), ((x0 - 6, y0 - 6, x0 - 1, y1 + 6), "v"), ((x1 + 1, y0 - 6, x1 + 6, y1 + 6), "v")):
        c.box(*a, OAK, 9, .44, g, .6, int(a[0] + a[1]), .34, .15)
        c.box(a[0] + (2 if g == "h" else 2), a[1] + 2, a[2] - 2, a[3] - 2, OAK, 9, .30, g, .3, 5, .12)
    for x in (x0 - 4, x1 + 3):  # brass corners
        for y in (y0 - 4, y1 + 3):
            c.box(x - 3, y - 3, x + 4, y + 4, BRASS, 10, .52, None, 0, 0, .3, .9); c.dots([(x, y), (x + 1, y)], BRASS[5], None, 0, 1); c.dots([(x, y + 1)], BRASS[0])
    if not title:
        return
    m = (x0 + x1) / 2
    w = min(44, (x1 - x0) / 2 + 2)
    c.poly([(m - w, y0 - 17), (m - w + 5, y0 - 20), (m - 12, y0 - 20), (m, y0 - 26), (m + 12, y0 - 20), (m + w - 5, y0 - 20), (m + w, y0 - 17), (m + w, y0 - 5), (m - w, y0 - 5)], OAK, 12, .56, "h", .5, 7, .36, .2)
    for x in (m - w + 4, m + w - 4):
        c.ball(x, y0 - 11, 2, 2, BRASS, 13, .7, 1); c.dots([(x - 1, y0 - 12)], BRASS[5])
    x = round(m) - 17
    for ch in "QUESTS":
        for o, col, z in ((1, None, 12), (0, GOLD, 13)):  # cut in, then gilt
            for j, row in enumerate(LETTERS[ch]):
                for i, q in enumerate(row):
                    if q == "#":
                        c.dots([(x + i + o, y0 - 14 + j + o)], DARK[0] if col is None else GOLD[4 if j < 2 else 3], z, .24 * (1 - o), 1 - o)
        x += len(LETTERS[ch][0]) + 2 - (ch == "T")
    star(c, m, y0 - 20, 4, 13)


def star(c, x, y, r=4, z=10, col=GOLD, e=.15):
    """The guild's four-pointed star."""
    for a in range(-r, r + 1):
        for b in range(-r, r + 1):
            q = math.sqrt(abs(a)) + math.sqrt(abs(b))
            if q <= math.sqrt(r) + .02:
                c.dots([(x + a, y + b)], col[min(len(col) - 1, 4 if a + b < 0 else 3 if a + b == 0 else 2)], z, e, 1)


FACES = {
    "hen": ("...rr....", "..www..w.", "oowkw.ww.", "..wwwwww.", "..wwwwww.", "...wwww..", "...o..o.."),
    "star": ("...a.....", "...a...c.", ".aabaa.p.", "...a..cp.", "...a...c.", "..p...pc.", "......c.."),
    "lamp": ("...n...", "..nnn..", "..ggg..", "..gGg..", "..gGg..", "..ggg..", ".nnnnn."),
    "tear": ("...p...", "..ppc..", "..pcc..", "..kkc..", "..kwk..", "..kkk..", "...c..."),
    "ogre": (".kkkkk.", "kgggggk", "kgygygk", "kgggggk", "kgwkwgk", ".kgggk.", "..kkk.."),
    "wolf": ("k.....k", "kk...kk", "kkkkkkk", "kykkkyk", ".kkkkk.", "..kkk..", "..kwk.."),
    "crown": ("a..a..a", "a.aaa.a", "aaaaaaa", "abababa", "aaaaaaa", ".......", "......."),
    "skull": (".wwwww.", "wwwwwww", "wkkwkkw", "wkkwkkw", "wwwkwww", ".wwwww.", ".wkwkw.")}
INK = {"r": (196, 52, 44), "w": (250, 246, 232), "k": (52, 38, 34), "o": (226, 150, 48), "a": (214, 150, 40), "b": (255, 226, 130), "c": (64, 190, 206), "p": (124, 76, 196),
       "n": (108, 84, 58), "g": (88, 158, 74), "G": (186, 236, 110), "y": (240, 206, 70)}


def notice(c, x, y, w, h, kind, pin, t=0.0, ph=0.0, paper=PAPER, tilt=0.0, calm=False):
    """A sheet on a pin: it bows out from the board at the foot and stirs in the draught."""
    q = math.sin(TAU * (t + ph)) * .6 + math.sin(TAU * (t * 2 + ph * 1.7)) * .4
    lift = 0 if calm else max(0.0, q) * 2.6
    s = c.reg(x - 3, y - 1, x + w + 3, y + h + 3)
    sl, X, Y = s
    dx = X - x - tilt * (Y - y)
    dy = Y - y - .0 * dx
    k = np.clip(dy / h, 0, 1)
    foot = h - lift * .5 * np.clip(dx / w, 0, 1)
    tornf = vn(X * .8, Y * 0 + y, 3) * 1.2
    on = (dx >= 0) & (dx <= w) & (dy >= 0) & (dy <= foot - tornf * (kind == "map"))
    bulge = (k * k) * (2.0 + lift)
    ny = -.12 - .30 * k * (lift / 2.6) + .1
    curl = np.clip((dx / w + k - 1.52 + lift * .05) * 4, 0, 1)
    v = .66 + (vn(X * .35, Y * .35, int(x)) - .5) * .22 - .16 * (dx >= w - .9) - .16 * (dy >= foot - 1) + .16 * (dy < 1) - .10 * np.abs(dx / w - .5) + (lift / 2.6) * .10 * k
    n = np.zeros(X.shape + (3,)); n[..., 0] = .10 * (dx / w - .5) * 2 - curl * .4; n[..., 1] = ny - curl * .3; n[..., 2] = .95
    v = v - curl * .30
    c.put(sl, on, pick(paper, v), n, 4.5 + bulge * 1.0 + curl * 1.5, 0)

    def dot(i, j, col):
        px, py = x + i + tilt * j, y + j
        if 0 <= i <= w and 0 <= j < h - 1 - lift * .5:
            c.dots([(px, py)], col)

    ink, faint = np.array((92, 66, 46.)), np.array((150, 122, 88.))
    r = random.Random(int(x * 7 + y))
    if kind in FACES:
        big = kind in ("ogre", "wolf", "skull")
        if big:  # a red WANTED band
            for i in range(2, int(w) - 1):
                for j in (3, 4, 5):
                    dot(i, j, (160, 34, 28) if j != 4 or i % 3 else (214, 150, 110))
        face = FACES[kind]
        ox, oy = (int(w) - len(face[0])) // 2 + 1, 7 if big else 6
        for j in range(-1, len(face) + 1):
            for i in range(-1, len(face[0]) + 1):
                dot(ox + i, oy + j, (222, 200, 152) if big else (236, 218, 176))
        for j, row in enumerate(face):
            for i, ch in enumerate(row):
                if ch != ".":
                    dot(ox + i, oy + j, INK[ch])
        yy = oy + len(face) + 2
        while yy < h - 2:
            a = r.randint(int(w * .5), int(w - 4))
            for i in range(int((w - a) / 2) + 1, int((w + a) / 2)):
                if (i + yy) % 5:
                    dot(i, yy, ink if yy < oy + len(face) + 4 else faint)
            yy += 2
        if big:
            for i in (-1, 0, 1):  # the coin it pays
                dot(w // 2 + i, h - 3, GOLD[3])
    elif kind == "map":  # an island, its hills and woods, the way in and the X
        for j in range(3, int(h) - 2):
            for i in range(2, int(w) - 1):
                q = ((i - w * .5) / (w * .40)) ** 2 + ((j - h * .54) / (h * .36)) ** 2 + (vn(i * .34 + x, j * .34 + y, 7) - .5) * 1.1
                dot(i, j, (206, 176, 112) if q < .84 else (112, 84, 54) if q < 1.06 else (122, 164, 170) if (i + j * 2) % 5 else (156, 190, 190))
        for a, b in ((.36, .40), (.50, .34), (.44, .52)):
            i, j = int(w * a), int(h * b)
            dot(i, j - 1, ink); dot(i - 1, j, ink); dot(i + 1, j, (150, 116, 76)); dot(i, j, (232, 212, 160))
        for a, b in ((.62, .44), (.68, .52), (.58, .56)):
            dot(int(w * a), int(h * b), (74, 122, 62)); dot(int(w * a), int(h * b) - 1, (112, 156, 78))
        for a in range(4):
            dot(int(w * .30) + a * 2, int(h * .72) - (a % 2), (190, 40, 32))
        for a, b in ((0, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            dot(int(w * .70) + a, int(h * .68) + b, (206, 34, 30))
    else:
        yy = 4
        if kind == "seal":  # a gilt capital
            for a in range(3):
                for b in range(4):
                    dot(2 + a, 3 + b, RED[2] if (a + b) % 2 else GOLD[2])
        while yy < h - (6 if kind == "seal" else 2):
            a = r.randint(int(w * .55), int(w - 3))
            for i in range(7 if kind == "seal" and yy < 8 else 2, a):
                if (i * 3 + yy) % 7:
                    dot(i, yy, ink if yy < 6 else faint)
            yy += 2
        if kind == "seal":
            cx, cy = x + w * .66 + tilt * h, y + h - 5
            c.ball(cx, cy, 2.9, 2.7, RED, 7, .66, .8); c.dots([(cx - 1, cy - 1)], RED[4]); c.dots([(cx, cy), (cx + 1, cy + 1)], RED[0])
    px = x + w / 2 + tilt
    c.ball(px, y + 1.4, 1.7, 1.6, pin, 9, .66, 1); c.dots([(px - 1, y)], (255, 255, 250), None, 0, 1)


def twine(c, pts, t=0.0):
    """Red thread run from pin to pin, as if somebody had worked something out."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = 14
        P_ = [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n + (2.4 + .5 * math.sin(TAU * t)) * math.sin(math.pi * i / n)) for i in range(n + 1)]
        c.tube(P_, 1, RED, 10, .62)


# ------------------------------------------------------------------------------------------------ on the walls

def cloth(c, x, y, w, h, r, t, ph, trim=GOLD, crest="star", amp=2.4):
    """A guild banner on its rod, swaying: folds travel down it."""
    sway = math.sin(TAU * (t + ph))
    s = c.reg(x - w / 2 - 6, y, x + w / 2 + 6, y + h + 8)
    sl, X, Y = s
    k = np.clip((Y - y) / h, 0, 1.2)
    off = amp * k * k * (sway * .7) + amp * .45 * k * wave(t - k * .9 + ph * 6 / TAU)
    u = (X - x - off) / (w / 2)
    foot = h + 6 * (1 - np.abs(u))  # a point in the middle
    on = (np.abs(u) <= 1) & (Y - y <= foot)
    turn = (u * 5.2 + 1.5 * k * math.sin(TAU * t + ph * 5) + ph * 3) / TAU
    fold = wave(turn)
    v = .52 + .20 * fold - .10 * u - .06 * k + (vn(X * .9, Y * .9, 6) - .5) * .12
    n = np.stack([-.42 * wave(turn + .25), np.zeros_like(u) - .05, np.ones_like(u)], -1)
    n /= np.sqrt((n * n).sum(-1, keepdims=True))
    col = pick(r, v)
    edge = (np.abs(u) * w / 2 > w / 2 - 2.2) | (foot - (Y - y) < 2.4)
    col = np.where((edge)[..., None], pick(trim, v + .02), col)
    col = np.where(((np.abs(u) * w / 2 > w / 2 - 3.2) & ~edge)[..., None], pick(r, v - .22), col)
    c.put(sl, on, col, n, 5 + fold * 1.0, .10)
    cy = y + h * .44
    o = amp * .44 ** 2 * sway * .7 + amp * .45 * .44 * math.sin(TAU * (t - .4) + ph * 6)
    if crest == "star":
        for a in range(-6, 7):
            for b in range(-8, 9):
                q = math.sqrt(abs(a) / 6) + math.sqrt(abs(b) / 8)
                if q <= 1.01:
                    c.dots([(round(x + o) + a, round(cy) + b)], trim[4 if a < 0 or (a == 0 and b < 0) else 2 if a > 0 and b > 0 else 3])
        for a, b in ((-4, -4), (4, -4), (-4, 4), (4, 4)):
            c.dots([(round(x + o) + a, round(cy) + b)], trim[3])
    else:
        c.spr(round(x + o) - 5, round(cy) - 7, SWORDS, {"s": LINEN[3], "S": LINEN[1], "g": trim[3], "h": trim[1]}, 6)
    c.tube([(x - w / 2 - 3, y - 1), (x + w / 2 + 3, y - 1)], 2.6, OAK, 9, .62, .3)
    for q in (-1, 1):
        c.ball(x + q * (w / 2 + 4), y - 1, 2, 2, BRASS, 10, .7, 1); c.dots([(x + q * (w / 2 + 4) - 1, y - 2)], BRASS[5], None, 0, 1)
    c.tube([(x - w / 2 + 1, y - 2), (x, y - 7), (x + w / 2 - 1, y - 2)], 1, LINEN, 8, .4)


SWORDS = ("s.........s", "ss.......ss", ".ss.....sS.", "..ss...sS..", "...ss.sS...", "....ssS....", "....sSs....", "...sS.ss...", ".gsS...ssg.", ".gg.....gg.", "h.gg...gg.h", "h.........h")


def shield(c, x, y, w, h, a, b, z=9, crest=True):
    """A heater shield, quartered a and b, rimmed in brass."""
    pts = [(x - w / 2, y), (x + w / 2, y), (x + w / 2, y + h * .42), (x + w * .36, y + h * .70), (x, y + h), (x - w * .36, y + h * .70), (x - w / 2, y + h * .42)]
    c.poly([(px + (px - x) * .11, py + (py - y - h * .4) * .11) for px, py in pts], BRASS, z, .56, None, 0, 0, .32, .9)
    s = c.reg(x - w / 2, y, x + w / 2, y + h)
    before = c.z.copy()
    c.poly(pts, a, z + 1, .56, "x", .2, 3, .20, .35, 0, (0, 0, 1), lambda X, Y: -.22 * (X - x) / (w / 2) - .12 * (Y - y - h / 2) / h)
    sl, X, Y = s
    m = (c.z[sl] == z + 1) & (((X > x) ^ (Y > y + h * .40)))
    c.a[sl][m] = pick(b, .56 - .22 * (X - x) / (w / 2) - .12 * (Y - y - h / 2) / h)[m]
    del before
    u = (X - x) / (w / 2)
    on = c.z[sl] == z + 1
    n = np.stack([u * .55, (Y - y - h * .4) / h * .5, np.ones_like(u)], -1); n /= np.sqrt((n * n).sum(-1, keepdims=True))
    c.n[sl][on] = n[on]
    line = on & ((np.abs(X - x) < .6) | (np.abs(Y - y - h * .40) < .6))
    c.a[sl][line] = GOLD[2]
    if crest:
        star(c, round(x), round(y + h * .40), max(3, int(w * .24)), z + 2)


def sword(c, x0, y0, x1, y1, z=8, w=2.6, grip=8):
    """Its pommel at (x0, y0), its point at (x1, y1)."""
    dx, dy = x1 - x0, y1 - y0
    ln = math.sqrt(dx * dx + dy * dy)
    dx, dy = dx / ln, dy / ln
    gx, gy = x0 + dx * grip, y0 + dy * grip
    c.tube([(gx, gy), (x0 + dx * (ln - 4), y0 + dy * (ln - 4)), (x1, y1)], [w, w * .86, .8], STEEL, z, .62, 1)
    c.tube([(gx + dx * 2, gy + dy * 2), (x0 + dx * (ln - 10), y0 + dy * (ln - 10))], .9, STEEL, z + 1, .30, .6)
    c.tube([(x0, y0), (gx, gy)], 2, HIDE, z, .5, 0, 0, 0, 0, 2.4)
    c.tube([(gx - dy * 5, gy + dx * 5), (gx, gy), (gx + dy * 5, gy - dx * 5)], [2, 2.2, 2], BRASS, z + 2, .62, 1)
    c.ball(x0, y0, 1.8, 1.8, BRASS, z + 1, .66, 1)


def stag(c, x, y, s=1.0):
    """A stag's head on its plaque, twelve points."""
    q = lambda a, b: (x + a * s, y + b * s)
    c.poly([q(-13, -8), q(13, -8), q(15, 4), q(9, 18), q(0, 26), q(-9, 18), q(-15, 4)], BRASS, 11, .36, None, 0, 0, .34, .8)
    c.poly([q(-10.5, -5.5), q(10.5, -5.5), q(12, 4), q(7, 15.5), q(0, 22), q(-7, 15.5), q(-12, 4)], DARK, 12, .46, "v", .6, 6, .28, .2)
    for k in (-1, 1):  # antlers
        beam_ = [q(4 * k, -10), q(10 * k, -18), q(18 * k, -23), q(27 * k, -28), q(33 * k, -38), q(33 * k, -48)]
        c.tube(beam_, [3.6, 3.4, 3, 2.7, 2.2, 1], HORN, 17, .66, .15, 0, .5, 3)
        for a, b, m in (((8, -15), (15, -12), (19, -15)), ((15, -21.5), (16, -30), (14, -39)), ((23, -26), (25, -35), (23, -45)), ((29, -31), (38, -34), (43, -41))):
            c.tube([q(a[0] * k, a[1]), q(b[0] * k, b[1]), q(m[0] * k, m[1])], [2.4, 1.8, .9], HORN, 18, .72, .15)
        c.poly([q(6 * k, -8), q(14 * k, -13), q(20 * k, -12), q(16 * k, -6), q(8 * k, -3)], FUR, 20, .62, None, 0, 0, .3)  # ears
        c.tube([q(9 * k, -6.6), q(16 * k, -10)], 1.8, FUR, 21, .16)
    c.lathe(x, [(y - 10 * s, 3 * s), (y - 7 * s, 7 * s), (y - 2 * s, 7.4 * s), (y + 5 * s, 5.4 * s), (y + 12 * s, 4 * s), (y + 16 * s, 3.8 * s), (y + 19 * s, 2 * s)], FUR, 16, .76, .06, 0, "fur", .2, 4)
    c.poly([q(-4, 13), q(4, 13), q(3.6, 17), q(0, 20), q(-3.6, 17)], FUR, 23, .96, None, 0, 0, .1)
    c.ball(*q(0, 14.6), 2.8 * s, 2 * s, SOOT, 24, .40, .9); c.dots([q(-1, 14)], (170, 160, 150), None, 0, .8)
    for k in (-1, 1):
        c.ball(*q(5 * k, 0), 2.2 * s, 2 * s, SOOT, 23, .3, 1); c.dots([q(5 * k - .6, -.8)], (255, 246, 220), None, .7, 1); c.dots([q(4 * k, -3), q(6 * k, -2.4)], FUR[5])
    c.tube([q(0, -9), q(0, 5)], 2 * s, FUR, 24, .62)


def wall_lamp(c, x, y):
    """An iron basket lamp on a post. Gives its flame's place."""
    c.box(x - 2, y - 8, x + 2, y + 8, IRON, 13, .42, None, 0, 0, .3, .7)
    c.tube([(x, y + 6), (x, y + 10), (x, y + 8)], 1.6, IRON, 16, .6, .7)
    c.poly([(x - 5, y + 1), (x + 5, y + 1), (x + 3.4, y + 7), (x - 3.4, y + 7)], IRON, 18, .50, None, 0, 0, .34, .8)
    c.ball(x, y + 1, 5, 1.4, BRASS, 19, .62, .9)
    c.lathe(x, [(y - 4, 1.8), (y, 2.2)], ramp("b89468 e2cfa0 f8eccc fffbe8"), 19, .72, .2, .2)
    for k in (-5, 5):
        c.tube([(x + k, y + 1), (x + k * .9, y - 5)], 1, IRON, 20, .5, .6)
    return x, y - 6


# ------------------------------------------------------------------------------------------------ the keepsakes' shelf: one for each quest

def keepsakes(c, x0, x1, y, t=0.0, only=None):
    """A golden hen, the marsh lamp, a fallen star under glass, a splinter of the torn sky. Gives where the glowing ones are."""
    n = 4 if x1 - x0 > 50 else 3
    xs = [x0 + (x1 - x0) * (i + .5) / n for i in range(n)]
    out = []
    for x, k in zip(xs, ("hen", "lamp", "star", "tear") if n == 4 else ("hen", "lamp", "star")):
        x = round(x)
        if k == "hen":
            c.box(x - 6, y - 4, x + 6, y - 1, DARK, 12, .62, "h", .3, 3, .3, .3); c.box(x - 3, y - 3, x + 3, y - 2, BRASS, 13, .6, None, 0, 0, .1, .8)
            c.ball(x, y - 9, 5.4, 4.2, BRASS, 12, .60, 1); c.poly([(x + 3, y - 11), (x + 8, y - 16), (x + 8, y - 11), (x + 5, y - 8)], BRASS, 13, .50, None, 0, 0, .34, 1)
            c.ball(x - 4, y - 14, 2.6, 2.6, BRASS, 14, .66, 1); c.poly([(x - 9, y - 14), (x - 6, y - 15), (x - 6, y - 13)], BRASS, 15, .7, None, 0, 0, .1, 1)
            c.dots([(x - 5, y - 18), (x - 4, y - 17), (x - 3, y - 18), (x - 4, y - 18), (x - 6, y - 12)], RED[3], 15); c.dots([(x - 5, y - 15)], DARK[0]); c.dots([(x - 2, y - 11), (x - 1, y - 12), (x - 5, y - 16)], GOLD[4], None, 0, 1)
            c.tube([(x - 1, y - 8), (x + 2, y - 7), (x + 4, y - 9)], 1, GOLD, 17, .34)
        elif k == "lamp":
            for a, b in ((y - 2, 5), (y - 16, 5)):
                c.box(x - b, a, x + b, a + 1, BRASS, 14, .42, None, 0, 0, .3, .8)
            c.poly([(x - 5, y - 17), (x + 5, y - 17), (x + 2, y - 20), (x - 2, y - 20)], IRON, 14, .5, None, 0, 0, .3, .8)
            c.tube([(x - 2, y - 20), (x, y - 23), (x + 2, y - 20)], 1, IRON, 13, .6)
            s = c.reg(x - 3, y - 14, x + 3, y - 3); sl, X, Y = s
            f = .5 + .5 * math.sin(TAU * t + 1)
            q = np.clip(1 - np.sqrt(((X - x) / 3.6) ** 2 + ((Y - y + 8) / (6 + f)) ** 2), 0, 1)
            c.put(sl, np.ones(X.shape, bool), pick(ramp("1e4a28 2f7a38 58b04c 9ce46a e4ffb8"), .16 + q * (.95 + .1 * f)), (0, 0, 1), 12, 0, .95)
            for a in (-4, 4):
                c.box(x + a, y - 14, x + a, y - 3, IRON, 15, .4, None, 0, 0, 0)
            out.append((x, y - 8, (.45, 1.0, .40), .8 + .15 * f))
        elif k == "star":
            c.box(x - 7, y - 3, x + 7, y - 1, DARK, 13, .56, "h", .3, 8, .3, .4)
            f = .5 + .5 * math.sin(TAU * t + 3)
            s = c.reg(x - 7, y - 23, x + 7, y - 4); sl, X, Y = s
            hw = np.where(Y < y - 15, np.sqrt(np.clip(1 - ((y - 15 - Y) / 7.5) ** 2, 0, 1)) * 6, 6)
            on = np.abs(X - x) <= hw
            q = np.clip(1 - np.sqrt(((X - x) / 7) ** 2 + ((Y - y + 12) / 9) ** 2), 0, 1)
            c.a[sl][on] = (c.a[sl] * .35 + np.array((46, 40, 96)) + q[..., None] * np.array((90, 80, 140)))[on]; c.e[sl][on] = .55; c.z[sl][on] = 12
            rim = on & (np.abs(X - x) > hw - 1.2); c.a[sl][rim] = (170, 196, 236)
            yy = y - 12 - round(f)
            for a in range(-5, 6):
                for b in range(-6, 7):
                    if math.sqrt(abs(a) / 5) + math.sqrt(abs(b) / 6) <= 1.01:
                        c.dots([(x + a, yy + b)], (255, 250, 220) if abs(a) + abs(b) < 3 else (255, 206, 104), 13, 1)
            c.dots([(x - 4, y - 19), (x - 5, y - 17), (x - 5, y - 16), (x - 5, y - 15)], (255, 255, 255), None, .9); c.ball(x, y - 23, 1.4, 1.2, BRASS, 14, .7, 1)
            out.append((x, y - 12, (1.0, .84, .52), .55 + .15 * f))
        else:
            f = .5 + .5 * math.sin(TAU * t + 5)
            c.box(x - 5, y - 3, x + 5, y - 1, STONE, 13, .4, None, 0, 0, .3); c.tube([(x - 4, y - 3), (x - 3, y - 7)], 1.2, IRON, 14, .5); c.tube([(x + 4, y - 3), (x + 3, y - 7)], 1.2, IRON, 14, .5)
            yy = y - 13
            sh = ramp("241048 4a2496 7c4ce0 b48cff f0e0ff"); cy_ = ramp("0f4a66 2a9ab8 6ae4ee d8ffff")
            c.poly([(x - 3, yy + 2), (x - 2, yy - 6), (x + 1, yy - 10), (x + 1, yy + 8)], sh, 14, .62, None, 0, 0, .3, .8, .75 + .2 * f)
            c.poly([(x + 1, yy - 10), (x + 4, yy - 3), (x + 3, yy + 3), (x + 1, yy + 8)], sh, 14, .34, None, 0, 0, .3, .8, .65 + .2 * f)
            for a, b in ((1, -7), (2, -6), (1, -5), (0, -4), (1, -3), (2, -2), (1, -1), (0, 0), (-1, 1), (0, 2), (1, 3), (1, 4)):
                c.dots([(x + a, yy + b)], cy_[3 if b % 3 else 2], 15, 1)
            out.append((x, yy, (.66, .44, 1.0), .7 + .3 * f))
    return out


def shelf(c, x0, x1, y):
    c.box(x0 - 2, y, x1 + 2, y + 3, OAK, 15, .56, "h", .5, 41, .36, .2)
    c.box(x0, y + 4, x1, y + 4, DARK, 8, .3, None, 0, 0, 0)
    for x in (x0 + 5, x1 - 9):
        c.poly([(x, y + 4), (x + 5, y + 4), (x + 4, y + 9), (x + 1, y + 13), (x, y + 13)], OAK, 9, .42, "v", .4, 3, .3)


# ------------------------------------------------------------------------------------------------ the great table

def table(c, x0, x1, y, fl, span=None):
    """Its top is seen a little from above: y is the back edge, y + 7 the front one."""
    mid = (x0 + x1) / 2
    sl, X, Y = c.reg(x0 - 4, y + 12, x1 + 4, fl + 7)  # the dark under it
    q = np.clip(np.minimum(X - x0 + 4, x1 + 4 - X) / 14, 0, 1) * np.clip((fl + 7 - Y) / 9, 0, 1) * np.clip((Y - y - 10) / 8, 0, 1)
    c.a[sl] *= (1 - .52 * q)[..., None]
    for x in (x0 + 7, x1 - 7):  # turned legs, back pair in shade
        k = 1 if x < mid else -1
        c.lathe(x + 5 * k, [(y + 8, 2.6), (fl - 4, 2.6)], DARK, 10, .3)
        c.lathe(x, [(y + 11, 4.4), (y + 14, 4.4), (y + 15, 2.6), (y + 17, 5), (y + 22, 5.6), (y + 27, 3.4), (y + 29, 2.6), (y + 30, 4.2), (fl - 6, 4.2), (fl - 5, 5.4), (fl + 1, 5.4)], TIMBER, 22, .60, .25, 0, "wood", .4, 6)
    c.box(x0 + 10, fl - 9, x1 - 10, fl - 6, TIMBER, 18, .46, "h", .5, 17, .3)
    c.box(x0 + 5, y + 11, x1 - 5, y + 17, TIMBER, 22, .40, "h", .5, 18, .28, .15)  # its apron, carved
    for x in range(int(x0 + 14), int(x1 - 12), 9):
        c.spr(x, y + 13, (".a.", "aba", ".c."), {"a": TIMBER[4], "b": GOLD[2], "c": TIMBER[0]}, 22.5)
    sl, X, Y = c.reg(x0 - 1, y, x1 + 1, y + 6)
    bd = np.floor((Y - y) / 2.4)
    c.put(sl, np.ones(X.shape, bool), pick(OAK, .60 + (grain(X, Y * 2.0 + bd * 9, 8) - .5) * .55 - .16 * ((Y - y) % 3 == 2)), (0, -.80, .60), 14 + (Y - y) * 2, .45)
    c.box(x0 - 2, y + 7, x1 + 2, y + 10, OAK, 28, .50, "h", .6, 44, .36, .25)
    for x in (x0 + 3, x1 - 3):
        c.box(x - 2, y + 7, x + 2, y + 10, BRASS, 29, .5, None, 0, 0, .3, .9)


def chart(c, x0, x1, y, drop=13):
    """The map unrolled over the table and down its front: coast, peaks, woods, a road in red to the X, a compass rose."""
    sl, X, Y = c.reg(x0 - 4, y, x1 + 4, y + 9 + drop)
    v = (Y - y)
    w = x1 - x0
    lean = np.where(v < 8, (8 - v) * .35, 0)
    u = X - x0 - lean * (1 - 2 * (X - x0) / w)
    edge = (vn(X * .7, Y * .7, 3) - .5) * 2.0
    foot = 9 + drop - 1.6 * vn(X * .22, 0 * X, 5) * 2 + 1.2
    on = (u >= edge) & (u <= w + edge) & (v <= foot)
    flat = v < 8
    t = np.where(flat, .72, .60) + (vn(X * .10, Y * .12, 6) - .5) * .34 + (vn(X * .6, Y * .6, 8) - .5) * .12
    t -= .30 * (np.minimum(u - edge, w + edge - u) < 2) + .24 * (foot - v < 2) - .10 * (v == 8)
    t += np.where(flat, 0, .10 * wave((u * .24 + 1) / TAU))
    n = np.zeros(X.shape + (3,)); n[flat] = (0, -.8, .6); n[~flat] = (0, .05, 1); n[..., 0] += np.where(flat, 0, -.25 * wave((u * .24 + 1) / TAU + .25))
    col = pick(AGED, t)
    sea = vn(X * .075, Y * .13, 12) + (X - x0) / w * .5 > .86
    shore = (vn(X * .075, Y * .13, 12) + (X - x0) / w * .5 > .82) & ~sea
    col = np.where(sea[..., None], col * np.array((.62, .84, .98)), col); col = np.where(shore[..., None], col * .62, col)
    c.put(sl, on, col, n, np.where(flat, 16 + v * 2, 31), .02)
    ink = (104, 72, 48)
    base = y + 12
    for k in range(5):  # mountains
        mx, my = x0 + 9 + k * 6 + (k % 2) * 1, base + (k % 2) * 3
        for j in range(5):
            c.dots([(mx - j, my - 4 + j)], ink); c.dots([(mx + j, my - 4 + j)], (150, 112, 76))
            if j > 1:
                c.dots([(mx + i, my - 4 + j) for i in range(1, j)], (196, 160, 112))
    r = random.Random(6)
    for k in range(9):  # woods
        mx, my = x0 + w * .40 + r.uniform(0, 15), base + r.uniform(-2, 6)
        c.dots([(mx, my), (mx - 1, my + 1), (mx, my + 1), (mx + 1, my + 1)], (92, 124, 64)); c.dots([(mx, my + 2)], ink)
    for k in range(26):  # the road, dashed
        a = k / 25
        rx, ry = x0 + 6 + a * (w * .72), base + 6 - 4.5 * math.sin(a * 5.2) * (1 - a * .4)
        if k % 3:
            c.dots([(rx, ry)], (190, 40, 32))
    ex, ey = round(x0 + 7 + w * .74), base + 5
    for k in range(-3, 4):
        for q in (0, 1):
            c.dots([(ex + k + q, ey + k), (ex - k + q, ey + k)], (206, 34, 30), None, .10)
    cx, cy = round(x1 - 8), base
    star(c, cx, cy, 4, 32, ramp("7c3c20 9c5428 b87834 d8a048 f0c868"), 0)
    for k in (x0 + 1, x1 - 1):  # its rolled ends
        c.tube([(k, y + 1), (k + (1 if k < x0 + 5 else -1) * -1.5, y + 7), (k + (1 if k < x0 + 5 else -1) * -1.8, y + 8 + drop)], 3.2, AGED, 32, .56)


def dagger(c, x, y, ln=25):
    sword(c, x + ln * .2, y - ln, x, y, 34, 3, 7)


def quill(c, x, y):
    c.lathe(x, [(y - 7, 2), (y - 6, 2.4), (y - 5, 1.8), (y - 4, 3.6), (y - 1, 4), (y, 3.4)], ramp("0e1226 1c2648 34467c 5a76b0 a4c0e8"), 26, .52, .9)
    c.dots([(x - 2, y - 3), (x - 2, y - 2)], (220, 236, 255), None, .2, 1)
    pts = [(x, y - 6), (x + 3, y - 13), (x + 8, y - 20), (x + 14, y - 25)]
    c.tube(pts, [1, 2.4, 4.4, 1.4], ramp("8a8496 bab4c0 e2dde2 fbf8f4 ffffff"), 27, .62)
    c.tube(pts, .9, ramp("6a6474 8a8494"), 28, .6)
    for a, b in ((9, -18), (6, -15), (11, -21)):
        c.dots([(x + a + 1, y + b + 1)], (120, 112, 128))


def tankard(c, x, y, h=12, w=5):
    c.tube([(x + w - 1, y - h + 3), (x + w + 4, y - h + 3), (x + w + 4, y - 4), (x + w - 1, y - 3)], 1.8, IRON, 24, .56, .6)
    c.lathe(x, [(y - h, w - .4), (y - h / 2, w), (y, w + .4)], OAK, 25, .56, .15, 0, "wood", .5, 9)
    for q in (y - h + 2, y - 3):
        c.lathe(x, [(q, w + .2), (q + 1, w + .3)], IRON, 26, .62, .9)
    for q, z in ((-3, 2.0), (0, 2.6), (3, 1.8)):
        c.ball(x + q, y - h - .4, z, z * .9, ramp("b8a888 e0d4b8 faf4e4 ffffff"), 28, .70)
    c.dots([(x - w + 1, y - h + 1), (x - w + 1, y - h + 2), (x - w + 2, y - h + 3)], (255, 250, 236))


def compass(c, x, y):
    c.ball(x, y - 1.6, 7, 3.6, BRASS, 26, .52, 1); c.ball(x, y - 2.4, 6.2, 3, BRASS, 28, .74, 1); c.ball(x, y - 2.6, 4.8, 2.1, LINEN, 29, .70, .2)
    c.dots([(x - 3, y - 3), (x - 2, y - 3), (x - 1, y - 3)], RED[2]); c.dots([(x + 1, y - 2), (x + 2, y - 2), (x + 3, y - 2)], BLUE[1]); c.dots([(x, y - 3), (x, y - 2)], DARK[0])
    c.tube([(x + 6, y - 4), (x + 8, y - 6), (x + 10, y - 4), (x + 8, y - 3)], 1.2, BRASS, 28, .7, 1)


def coins(c, x, y):
    for a, n in ((-5, 2), (0, 4), (5, 1)):
        for k in range(n):
            c.ball(x + a, y - 1 - k * 1.5, 2.6, 1.2, GOLD, 27 + k, .66, 1); c.dots([(x + a - 1, y - 1.6 - k * 1.5)], GOLD[4], None, 0, 1)
    c.dots([(x + 9, y), (x + 10, y), (x - 9, y + 1), (x - 8, y + 1)], GOLD[3], None, 0, 1)


def scrolls(c, x, y):
    """A basket of rolled maps."""
    c.ball(x, y - 13, 9, 2, DARK, 24, .2)
    for a, b, h, r in ((-6, -8, 26, AGED), (-1, -2, 31, PAPER), (4, 6, 27, AGED), (7, 12, 22, PAPER), (1, 3, 22, AGED)):
        c.tube([(x + a, y - 11), (x + b, y - h)], 3.8, r, 24, .58, 0, 0, .2, a + 9)
        c.ball(x + b, y - h, 2, 1.3, r, 27, .84); c.dots([(x + b, y - h)], r[0])
        c.tube([(x + a + (b - a) * .4 - 2, y - 11 - (h - 11) * .4), (x + a + (b - a) * .4 + 2, y - 11 - (h - 11) * .4)], 1.4, RED if a % 2 else BLUE, 27, .6)
    P.basket(c, x, y, 20, 13, 26, False)


# ------------------------------------------------------------------------------------------------ kit by the door

def arms_barrel(c, x, y, t=0.0):
    """Swords, a spear and a wizard's staff stood in a barrel. Gives the staff's stone's place."""
    top = y - 28
    c.ball(x, top, 11, 2.6, DARK, 14, .16)
    c.tube([(x - 6, top + 2), (x - 11, top - 18)], 2.4, OAK, 13, .52, .1, 0, .4, 3)  # the spear
    c.poly([(x - 10.4, top - 16), (x - 14.6, top - 21), (x - 14, top - 29), (x - 9.4, top - 22)], STEEL, 15, .62, None, 0, 0, .34, 1)
    c.tube([(x - 12.4, top - 16), (x - 9, top - 17)], 2, RED, 16, .6)
    staff = [(x + 4, top + 2), (x + 8, top - 8), (x + 11, top - 16)]
    c.tube(staff, 2.8, TIMBER, 14, .60, .1, 0, .5, 7)
    for k in (-1, 1):
        c.tube([(x + 11, top - 14), (x + 11 + 5 * k, top - 19), (x + 11.6 + 4.4 * k, top - 25), (x + 11.8 + 1.5 * k, top - 28)], [2, 1.8, 1.6, 1], TIMBER, 14, .60)
    f = .5 + .5 * math.sin(TAU * t)
    c.ball(x + 11.5, top - 21, 3.4, 3.4, ramp("0e4a66 1f86a8 4cc8e0 a8f4ff ffffff"), 16, .66 + .1 * f, 1, .85)
    sword(c, x - 2, top - 18, x - 1, top + 4, 17, 2.8, 8); sword(c, x + 5, top - 14, x + 2, top + 4, 16, 2.6, 7)
    c.lathe(x, [(top + 1, 10.4), (top + 5, 11.6), (top + 14, 12.4), (y - 4, 11.6), (y, 10.6)], OAK, 12, .54, .15, 0, "wood", .5, 11)
    sl, X, Y = c.reg(x - 12, top + 2, x + 12, y)
    seam = (np.abs(((X - x) / 12.4 * (1 + .25 * ((X - x) / 12) ** 2) * 3.6 + 20.5) % 1 - .5) < .10) & (np.abs(X - x) < 11)
    c.a[sl][seam] *= .55
    for q in (top + 5, y - 8):
        c.lathe(x, [(q, 11.8), (q + 2, 12.1)], IRON, 13.5, .54, .9)
        c.dots([(x + j, q + 1) for j in (-7, 0, 7)], IRON[6], None, 0, 1)
    return x + 11.5, top - 21


def crate(c, x, y, w=26, h=18):
    c.box(x, y - h, x + w, y, OAK, 15, .46, "h", .6, 14, .3)
    for q in range(1, 4):
        c.box(x + 1, y - h + q * h / 4, x + w - 1, y - h + q * h / 4, DARK, 15, .1, None, 0, 0, 0)
    for a in ((x, y - h, x + 3, y), (x + w - 3, y - h, x + w, y)):
        c.box(*a, OAK, 17, .60, "v", .5, 5, .34)
    c.poly([(x + 4, y - 3), (x + w - 7, y - h + 1), (x + w - 4, y - h + 1), (x + w - 4, y - h + 3), (x + 7, y), (x + 4, y)], OAK, 16, .58, "h", .5, 6, .3)


def pack(c, x, y):
    """An adventurer's pack: bedroll on top, buckled flap, a rope and a tin cup."""
    c.lathe(x, [(y - 25, 7), (y - 22, 10), (y - 10, 12.4), (y - 3, 12.8), (y, 11.4)], HIDE, 14, .50, .08, 0, "x", .24, 5)
    c.poly([(x - 10, y - 24), (x + 10, y - 24), (x + 11.4, y - 13), (x + 6, y - 10), (x - 6, y - 10), (x - 11.4, y - 13)], HIDE, 27, .62, "x", .2, 7, .30, .1)
    for k in (-5, 5):
        c.box(x + k - 1, y - 24, x + k + 1, y - 7, HIDE, 29, .28, None, 0, 0, .2); c.box(x + k - 2, y - 11, x + k + 2, y - 8, BRASS, 30, .62, None, 0, 0, .3, 1); c.dots([(x + k, y - 10)], DARK[0])
    c.box(x - 8, y - 6, x + 8, y - 1, HIDE, 28, .54, None, 0, 0, .30)
    c.lathe(x, [(y - 32, 13.4), (y - 31, 14), (y - 26, 14), (y - 25, 13.4)], GREEN, 20, .56, .05)
    sl, X, Y = c.reg(x - 14, y - 32, x + 14, y - 25)
    c.n[sl] = np.stack([np.zeros(X.shape), (Y - y + 28.5) / 5, np.ones(X.shape) * .8], -1)
    c.a[sl] *= (1.18 - .10 * (Y - y + 32))[..., None]
    for k in (-14, 14):
        c.ball(x + k, y - 28.5, 2, 3.6, GREEN, 22, .72); c.dots([(x + k, y - 29), (x + k, y - 28)], GREEN[0])
    for k in (-7, 7):
        c.box(x + k - 1, y - 33, x + k + 1, y - 24, HIDE, 35, .42, None, 0, 0, .3)
    c.lathe(x + 15, [(y - 17, 2.6), (y - 12, 2.8)], STEEL, 26, .5, 1); c.tube([(x + 13, y - 21), (x + 15, y - 17)], 1, LINEN, 25, .5)


def round_shield(c, x, y, r=15):
    """Leant on the wall."""
    c.ball(x, y - r, r, r, IRON, 11, .54, .8, 0, 0, 0, lambda u, w: 0 * u)
    def paint(u, w):
        a = np.floor((np.abs(u) > np.abs(w)).astype(float))
        return a * .0
    sl, X, Y = c.reg(x - r, y - 2 * r, x + r, y)
    u, w = (X - x) / r, (Y - y + r) / r
    q = np.sqrt(u * u + w * w)
    on = q < .86
    t = .56 - .22 * u - .28 * w + (grain(X, Y, 7, True) - .5) * .3
    sect = ((u > 0) ^ (w > 0)) & on
    col = np.where(sect[..., None], pick(RED, t), pick(LINEN, t - .22))
    c.a[sl][on] = col[on]; c.z[sl][on] = 13; c.g[sl][on] = .2
    line = on & ((np.abs(u) < .05) | (np.abs(w) < .05)); c.a[sl][line] = IRON[2]
    c.ball(x, y - r, 4.4, 4.4, STEEL, 15, .56, 1)
    for k in range(10):
        b = TAU * k / 10
        c.dots([(x + math.cos(b) * r * .92, y - r + math.sin(b) * r * .92)], IRON[6], None, 0, 1)


def logs(c, x, y, rows=(4, 3, 2)):
    """Split firewood, ends out."""
    k = 0
    for j, n in enumerate(rows):
        for i in range(n):
            px, py = x + (i - (n - 1) / 2) * 7.4, y - 4 - j * 6
            c.ball(px, py, 4, 3.7, DARK, 20 + j, .40); c.ball(px, py, 3.2, 2.9, PALE, 21 + j, .58, 0, 0, .3, k, lambda u, w: np.where((np.sqrt(u * u + w * w) * 3.4) % 1 < .34, -.20, .04))
            c.dots([(px, py)], OAK[1]); k += 1


# ------------------------------------------------------------------------------------------------ the hearth

def hearth(c, x0, x1, y1, fl, top):
    """Chimney breast from `top`, a carved mantel on corbels at y1, an arched mouth. Gives the mouth (x0, x1, crown)."""
    m = (x0 + x1) / 2
    stones(c, x0 + 14, top, x1 - 14, y1, 6, 9, 17, 31, STONE, .50, None, 1.6, .25)
    for x, s in ((x0 + 14, -1), (x1 - 14, 1)):  # quoins
        y = top
        j = 0
        while y < y1 - 2:
            w = 9 if j % 2 else 6
            c.box(x if s < 0 else x - w, y, x + w if s < 0 else x, y + 9, STONE, 8, .60 + (j % 3) * .04, "x", .3, j, .24)
            y += 10; j += 1
    stones(c, x0, y1 + 8, x1, fl + 1, 12, 9, 15, 37, STONE, .54, None, 1.8, .35)
    a, b, crown = x0 + 20, x1 - 20, y1 + 17
    hw = (b - a) / 2
    sl, X, Y = c.reg(a - 9, crown - 9, b + 9, fl)
    rise = 15
    def inside(X, Y, g=0.0):
        arc = crown - g + (rise + g) * (1 - np.sqrt(np.clip(1 - ((X - m) / (hw + g)) ** 2, 0, 1)))
        return (np.abs(X - m) <= hw + g) & (Y >= arc)
    ring = inside(X, Y, 8.0) & ~inside(X, Y) & (Y < crown + rise + 3)
    ang = np.floor((X - m) / (hw + 4) * 5.5 + .5)
    f = ((X - m) / (hw + 4) * 5.5 + .5) % 1
    t = .60 + ((ang * 7) % 3 - 1) * .06 + (vn(X * .6, Y * .6, 4) - .5) * .2 - .34 * (f < .10)
    c.put(sl, ring, pick(STONE, t), (0, .1, .99), 14, .2)
    c.put(sl, inside(X, Y), pick(SOOT, .34 + (vn(X * .3, Y * .3, 8) - .5) * .3), (0, 0, 1), -6, 0)
    before = inside(X, Y)
    c.put(sl, before & (((Y - crown) % 8 < 1) | (((X + np.floor((Y - crown) / 8) * 6) % 13) < 1)), SOOT[0], (0, 0, 1), -7, 0)
    c.put(sl, before & ~inside(X - 2, Y - 2), SOOT[3], (-.7, .3, .6), 3, 0)
    ks = crown - 12  # the keystone, with the guild's star
    c.poly([(m - 7, ks), (m + 7, ks), (m + 5, crown + 3), (m - 5, crown + 3)], STONE, 17, .70, "x", .2, 2, .30, .2)
    star(c, round(m), round(ks + 7), 4, 18, GOLD, .1)
    # the mantel
    for x in (x0 + 8, x1 - 8):  # scrolled corbels
        for i in range(17):
            hw_ = 6.5 - i * .16 - (1.5 if i in (5, 6) else 0) - max(0, i - 13) * .9
            c.lathe(x, [(y1 + 10 + i, hw_), (y1 + 10 + i, hw_)], OAK, 24 - i * .5, .66 - .024 * i - (.18 if i in (5, 6, 13) else 0), .2, 0, None, 0, 0, .3)
        c.box(x, y1 + 18, x, y1 + 22, OAK, 25, .2, None, 0, 0, 0)
    sl, X, Y = c.reg(x0 - 6, y1 - 2, x1 + 6, y1)
    c.put(sl, np.ones(X.shape, bool), pick(OAK, .70 + (grain(X, Y * 2, 6) - .5) * .5), (0, -.8, .6), 16 + (Y - y1 + 2) * 3, .4)
    c.box(x0 - 6, y1 + 1, x1 + 6, y1 + 7, OAK, 24, .46, "h", .7, 51, .36, .2)
    c.box(x0 - 3, y1 + 8, x1 + 3, y1 + 9, DARK, 20, .36, "h", .3, 52, .2)
    for x in range(int(x0 + 2), int(x1), 10):
        c.spr(x, y1 + 2, (".a.", "a.a", ".b."), {"a": OAK[5], "b": OAK[1]}, 24.5)
    # the slab, the irons and the logs
    sl, X, Y = c.reg(x0 - 4, fl, x1 + 4, fl + 5)
    c.put(sl, np.ones(X.shape, bool), pick(STONE, .66 + (vn(X * .4, Y * .8, 5) - .5) * .3 - .3 * (np.abs((X - x0) % 23 - 11) > 10.6)), (0, -.85, .52), 14 + (Y - fl) * 2, .2)
    c.box(x0 - 4, fl + 6, x1 + 4, fl + 9, STONE, 25, .40, "x", .4, 5, .3)
    return a, b, crown


def grate(c, m, fl, hw):
    for k in (-1, 1):  # firedogs
        c.lathe(m + k * (hw - 6), [(fl - 13, 1.2), (fl, 1.6)], IRON, 8, .4, .7); c.ball(m + k * (hw - 6), fl - 14, 2, 2, BRASS, 9, .5, 1)
    for a, b, y, w in ((-20, 18, fl - 2, 5), (-15, 21, fl - 6, 4.6), (-13, 7, fl - 9, 4)):
        c.tube([(m + a, y + 1), (m + b, y - 1)], w, ramp("120a0a 2a1410 4a2416 74381c a85424"), 4, .44, 0, 0, .7, int(w * 3))
        for q in (a, b):
            c.ball(m + q, y + (1 if q == a else -1), 1.6, w / 2 - .4, PALE, 6, .36)


def kettle(c, m, y, t=0.0):
    """On its crane, rocking a little."""
    s = .5 * math.sin(TAU * (t * 2))
    c.tube([(m - 30, y - 10), (m + 3, y - 10)], 1.8, IRON, 3, .5, .6); c.tube([(m, y - 10), (m, y - 6)], 1, IRON, 4, .6)
    c.tube([(m - 6 + s, y + 1), (m - 4 + s, y - 6), (m + 4 + s, y - 6), (m + 6 + s, y + 1)], 1.2, IRON, 4, .62, .7)
    c.tube([(m + 6 + s, y + 7), (m + 11 + s, y + 4), (m + 13 + s, y + 1)], [3.2, 2.4, 1.6], IRON, 5, .5, .8)
    c.lathe(m + s, [(y, 3.4), (y + 1, 6), (y + 4, 8), (y + 8, 8), (y + 11, 5.6)], IRON, 5, .46, .9)
    c.ball(m + s, y - 1, 1.4, 1.2, BRASS, 8, .7, 1)
    return m + 14 + s, y


# ------------------------------------------------------------------------------------------------ the hound

COAT = ramp("4a2412 74401f a0602e c78444 e2a864 f6cf92")
SADDLE = ramp("2a150e 43230f 5f3519 7e4c26 9c6636")
CREAM = ramp("8c6e54 b89a78 dcc4a0 f4e4c6 fffaec")


def hound(c, x, y, t=0.0):
    """Asleep, head on its paws to the left; x its nose, y the floor. Breathes twice a loop, an ear twitches, its tail beats."""
    b = .5 + .5 * math.sin(TAU * t * 2)
    z = c.z[min(c.h - 1, int(y)), int(x) + 20] + 2
    n0 = c.n.copy()
    before = c.z.copy()
    sl, X, Y = c.reg(x - 2, y - 2, x + 62, y + 3)
    q = np.clip(1 - np.sqrt(((X - x - 28) / 31) ** 2 + ((Y - y) / 3.4) ** 2), 0, 1)
    c.a[sl] *= (1 - .75 * np.clip(q * 3, 0, 1))[..., None]
    k = max(0.0, math.sin(TAU * (t * 8))) if .5 < t < .75 else 0.0
    c.tube([(x + 48, y - 5), (x + 54, y - 2.4), (x + 59, y - 2 - k), (x + 63, y - 4 - k * 4)], [4, 3.6, 3, 1.6], COAT, z + 2, .56); c.ball(x + 63, y - 4 - k * 4, 1.3, 1.2, CREAM, z + 4, .8)
    fur = lambda u, w: (vn((u + 3) * 11, (w + 3) * 6, 5) - .5) * .16
    c.ball(x + 32, y - 9 - b * .6, 18, 9 + b, COAT, z, .62, 0, 0, 0, 0, fur)
    c.ball(x + 32, y - 13 - b * 1.3, 13.4, 5, SADDLE, z + 1, .66, 0, 0, 0, 0, lambda u, w: fur(u, w))  # its saddle
    c.ball(x + 44, y - 8 - b * .3, 9, 8, COAT, z + 3, .66, 0, 0, 0, 0, fur)  # haunch
    c.tube([(x + 47, y - 2), (x + 40, y - 1.4), (x + 34, y - 1.4)], [4.6, 4, 3.4], COAT, z + 8, .74); c.ball(x + 33.4, y - 1.4, 2.8, 1.8, CREAM, z + 12, .74)
    c.ball(x + 21, y - 8 - b * .4, 8, 7.6, COAT, z + 4, .66, 0, 0, 0, 0, fur)  # shoulder
    c.ball(x + 17, y - 4, 4.6, 4, CREAM, z + 6, .60)  # its bib
    c.tube([(x + 22, y - 2.2), (x + 12, y - 1.4), (x + 4, y - 1.4)], [4.6, 3.6, 3.2], COAT, z + 9, .74); c.ball(x + 3, y - 1.4, 3.2, 1.9, CREAM, z + 11, .74)
    c.dots([(x + 1, y - 1), (x + 3, y - 1)], CREAM[0])
    c.ball(x + 13, y - 10.4, 6.4, 5.6, COAT, z + 12, .70, 0, 0, 0, 0, fur)  # the head
    c.tube([(x + 11, y - 8), (x + 5, y - 6.2), (x + 1.8, y - 5.6)], [7, 5.4, 4.6], CREAM, z + 14, .66)
    c.tube([(x + 12, y - 15), (x + 9, y - 11), (x + 6, y - 8)], [2, 2, 1.6], CREAM, z + 18, .74)  # the blaze
    c.ball(x + .4, y - 7, 2, 1.7, SOOT, z + 20, .40, 1); c.dots([(x, y - 8)], (214, 204, 200), None, .2, 1)
    c.tube([(x + 1.4, y - 4), (x + 5, y - 3.6), (x + 9, y - 4.4)], 1, SADDLE, z + 18, .3)
    c.dots([(x + 8, y - 10), (x + 9, y - 9), (x + 10, y - 9), (x + 11, y - 10)], SADDLE[0])  # a shut eye
    e = 2 if .30 < t < .335 or .37 < t < .405 else 0
    c.poly([(x + 13, y - 15), (x + 18, y - 15.5 - e), (x + 22, y - 9 - e * 1.5), (x + 20, y - 3.6 - e), (x + 16.4, y - 4 - e), (x + 14, y - 9)], SADDLE, z + 20, .62, "x", .2, 3, .34)
    c.tube([(x + 22, y - 6), (x + 21, y - 3)], 2.2, RED, z + 11, .7)  # its collar
    m = c.z != before  # soft fur: the light wraps round it
    c.n[m] = c.n[m] * .55 + np.array((0, -.10, .45)); del n0


def mat(c, x, y, rx=33, ry=6):
    c.ball(x, y + 1, rx + 1, ry + .6, DARK, c.z[min(c.h - 1, int(y)), int(x)] + .2, .04)
    z = c.z[min(c.h - 1, int(y)), int(x)] + 1
    def braid(u, w):
        q = np.sqrt(u * u + w * w)
        return .42 * w + .26 * u + .12 * q * q - np.where((q * 5) % 1 < .22, .22, 0) + .10 * wave((u * 3 + w) * 14 / TAU)
    c.ball(x, y, rx, ry, RED, z, .56, 0, 0, .15, 5, braid)
    sl, X, Y = c.reg(x - rx, y - ry, x + rx, y + ry)
    q = np.sqrt(((X - x) / (rx + .3)) ** 2 + ((Y - y) / (ry + .3)) ** 2)
    for lo, hi, r in ((.40, .60, GOLD), (.80, 1.0, BLUE)):
        m = (q >= lo) & (q <= hi)
        c.a[sl][m] = pick(r, .52 - np.where((q * 5) % 1 < .22, .2, 0) + .10 * wave((X + Y) * 1.3 / TAU))[m]
    m = q <= 1
    c.n[sl][m] = (0, -.8, .6); c.z[sl][m] = z
