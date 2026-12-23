"""What stands in Inscription's living library (living_inscription.py), each piece drawn from an origin so the wide and the upright
room can both place it, on Crafting's canvas (living_crafting_kit.py): the lights shape it and throw its shadow."""

import math
import random

import numpy as np

from .living_crafting_kit import TAU, grain, pick, ramp, vn

STONE = ramp("1a1626 2c2740 433c5a 5e5578 7f7699 a59dba cdc7da")
OAK = ramp("2a140e 46231a 68382a 8e5034 b87044 dc9c60 f8cc90")
DARK = ramp("180c0c 28140f 3e2018 5a3020 7a4629 9c6238")
BACK = ramp("1a0f0e 281612 3a2016 4c2c1c")
BRASS = ramp("4c2a10 805019 b47e28 dfb045 fadc7e fff8cc")
IRON = ramp("15161c 25272f 3b404b 58606e 7f8a96 aeb9c1 e4ecee")
PAGE = ramp("7a6248 b09470 d8c29a f2e4c2 fffaea")
RED = ramp("3a0c18 621824 92282e bc4438 e07a5c")
WINE = ramp("2c0c20 4c1834 742a4a a0466a cc7c98")
BLUE = ramp("101c40 1c3468 2e5494 4a7cbc 86b2e0")
NAVY = ramp("0e1230 1c2450 303c74 4c5c9c 7e90c8")
GREEN = ramp("0e2a20 1a4632 2e6a46 4e9060 88c088")
OLIVE = ramp("24260f 40431c 62682c 8a9042 bcc070")
OCHRE = ramp("4a2a0c 7a4a14 aa7224 d4a03c f4d078")
TAN = ramp("3a2012 60381e 8c582e b88048 e0b074")
PLUM = ramp("220e38 3c1c5c 5e3288 8854b4 b88cdc")
TEAL = ramp("0a2c34 144c52 247674 46a298 86d4c4")
BONE = ramp("6a5844 9c866a c8b492 e8dabc fcf6e4")
GOLD = ramp("6a4416 a07020 d8a438 f8d468 fff6b8")
CYAN = ramp("1450a0 2a88d8 5cc4f8 b0f0ff ffffff")
VIOLET = ramp("4a1c98 7c3cd8 a874f8 d8b8ff ffffff")
COVERS = [RED, BLUE, GREEN, TAN, WINE, NAVY, OCHRE, TEAL, PLUM, OLIVE, TAN, RED, BLUE]
RUNES = [(".##", ".#.", "###", ".#.", "##."), (".#.", "#.#", "#.#", "#.#", "#.#"), ("#..", "##.", "#.#", "##.", "#.."), ("#.#", "###", ".#.", ".#.", ".#."),
         (".#.", "###", "#.#", ".#.", ".#."), (".#.", "#.#", ".#.", "#.#", "#.#"), ("#.#", "###", "###", "#.#", "#.#"), ("#..", "##.", ".#.", ".##", "..#"),
         ("..#", ".#.", "#..", ".#.", "..#"), (".#.", "#.#", "#.#", ".#.", "###")]
ARC = (150, 182, 255)


def px(c, x, y, r, v, n=(0, 0, 1), z=0.0, g=0.0, e=0.0):
    x, y = int(math.floor(x + .5)), int(math.floor(y + .5))
    if 0 <= x < c.w and 0 <= y < c.h:
        c.a[y, x] = pick(r, np.array([v]))[0]; c.n[y, x] = n; c.z[y, x] = z; c.g[y, x] = g; c.e[y, x] = e


def rune(c, x, y, k, col, e=.7, z=None):
    c.dots([(x + i, y + j) for j, row in enumerate(RUNES[k % len(RUNES)]) for i, ch in enumerate(row) if ch == "#"], col, z, e)


# ------------------------------------------------------------------------------------------------ the walls

def stone(c, x0, y0, x1, y1, seed=1, z=3):
    """Dressed blocks in courses, chipped and worn."""
    s = c.reg(x0, y0, x1, y1)
    sl, X, Y = s
    r = random.Random(seed)
    t = .44 + (vn(X * .30, Y * .42, seed) - .5) * .34 + (vn(X * .9, Y * .9, seed + 3) - .5) * .20
    n = np.zeros(X.shape + (3,)); n[..., 2] = 1
    n[..., 0] = (vn(X * .5, Y * .5, seed + 5) - .5) * .4
    y, k = y0, 0
    while y <= y1:
        h = r.choice((8, 9, 10))
        x = x0 - (9 if k % 2 else 0) + r.randint(-2, 2)
        while x <= x1:
            w = r.choice((14, 16, 18, 20))
            m = (X >= x) & (X < x + w) & (Y >= y) & (Y < y + h)
            t = np.where(m, t + r.uniform(-.08, .08), t)
            for e, dv, nn in ((X == x, -.34, (0, 0, 1)), (Y == y, -.38, (0, 0, 1)), (X == x + 1, .12, (-.6, 0, .8)), (Y == y + 1, .18, (0, -.7, .7)), (X == x + w - 1, -.10, (.6, 0, .8)), (Y == y + h - 1, -.12, (0, .7, .7))):
                q = m & e
                t = np.where(q, t + dv, t); n[q] = nn
            if r.random() < .3:  # a chipped corner
                q = m & (X - x + Y - y < 4)
                t = np.where(q, t - .16, t)
            x += w
        y += h; k += 1
    c.put(sl, np.ones(X.shape, bool), pick(STONE, t), n, z, .06)


def window(c, x0, y0, x1, y1, k=0):
    """An arched window: its stone surround, moulding, sill, leads and the rune roundel in its head. The glass is marked e = 2."""
    cx, r = (x0 + x1) / 2, (x1 - x0) / 2 + .5
    cy = y0 + r - .5
    rnd = random.Random(k + 40)
    y, a = int(cy) + 1, 0  # the jambs, long and short work
    while y < y1 + 1:
        h = min(9, y1 + 1 - y)
        for s in (-1, 1):
            w = 6 if a % 2 else 4
            xa, xb = (x0 - 1 - w, x0 - 2) if s < 0 else (x1 + 2, x1 + 1 + w)
            c.box(xa, y, xb, y + h - 1, STONE, 7, .60 + rnd.uniform(-.06, .06), "n", .22, a, .22, .1)
        y += h; a += 1
    for i in range(9):  # the arch's stones
        a0, a1 = math.pi * (1 + i / 9 + .012), math.pi * (1 + (i + 1) / 9 - .012)
        ro = r + (5.6 if i != 4 else 8)
        P = [(cx + math.cos(b) * q, cy + math.sin(b) * q) for b, q in ((a0, r + .8), (a0, ro), ((a0 + a1) / 2, ro + .3), (a1, ro), (a1, r + .8), ((a0 + a1) / 2, r + .6))]
        c.poly(P, STONE, 9 if i == 4 else 7, .62 + rnd.uniform(-.08, .08) + (.08 if i == 4 else 0), "n", .22, i, .26, .1)
    rune(c, cx - 1, y0 - 7, 3 + k, GOLD[3], .35)
    s = c.reg(x0 - 1, y0 - 1, x1 + 1, y1 + 1)  # the moulding, then the glass
    sl, X, Y = s
    d = np.sqrt((X - cx) ** 2 + (np.minimum(Y, cy) - cy) ** 2)
    edge = (d <= r + 1) & (Y <= y1)
    side = np.where(X < cx, .74, .40)
    c.put(sl, edge, pick(STONE, side), (0, 0, 1), 5, .1)
    glass = (d <= r - .1) & (Y <= y1)
    c.put(sl, glass, (40, 60, 110), (0, 0, 1), 0, 0, 2.0)
    for y in range(int(cy) + 11, y1, 17):  # iron bars, a mullion
        c.box(x0, y, x1, y, NAVY, 4, .16, None, 0, 0, 0)
    c.box(cx, y0 + 20, cx, y1, NAVY, 5, .20, None, 0, 0, 0)
    # the sill
    s = c.reg(x0 - 6, y1 + 1, x1 + 6, y1 + 3)
    sl, X, Y = s
    c.put(sl, np.ones(X.shape, bool), pick(STONE, .80 + (vn(X * .3, Y, 6) - .5) * .3), (0, -.8, .6), 13 + (Y - Y.min()), .2)
    c.box(x0 - 6, y1 + 4, x1 + 6, y1 + 6, STONE, 16, .58, "n", .3, 7, .24, .1)
    c.box(x0 - 3, y1 + 7, x1 + 3, y1 + 8, STONE, 9, .34, None, 0, 0, .2)
    for x in (x0 - 1, x1 - 3):  # corbels under it
        c.poly([(x, y1 + 7), (x + 4, y1 + 7), (x + 4, y1 + 10), (x + 1, y1 + 14), (x, y1 + 14)], STONE, 11, .5, "n", .2, 3, .24)


def roundel(w, h, wins):
    """The coloured glass in each window's head: (what colour, how much of it) per pixel."""
    col, on = np.zeros((h, w, 3)), np.zeros((h, w))
    for k, (x0, y0, x1, y1) in enumerate(wins):
        cx, r = (x0 + x1) / 2, (x1 - x0) / 2 + .5
        ry = y0 + 11
        lead = (34, 30, 58)
        for y in range(y0, y0 + 21):
            for x in range(x0, x1 + 1):
                d = math.sqrt((x - cx) ** 2 + (y - ry) ** 2)
                if d < 6.4:
                    v, o = (44, 74, 190) if (x + y) % 2 or d > 4.5 else (62, 98, 220), .92
                elif d < 7.4:
                    v, o = (255, 206, 96), 1
                elif y < ry + 9.6 and d < 10.6:
                    a = (math.atan2(y - ry, x - cx) / TAU * 12) % 12
                    v, o = [(176, 74, 214), (60, 190, 214), (232, 116, 150)][int(a) % 3], .86
                    if a % 1 < .13:
                        v, o = lead, 1
                elif 10.6 <= d < 11.5:
                    v, o = lead, 1
                elif y == y0 + 20:
                    v, o = lead, 1
                else:
                    v, o = ((108, 132, 236), .50) if ((x + y) // 4 + (x - y) // 4) % 2 else ((160, 176, 250), .30)
                    if (x + y) % 6 == 0 or (x - y) % 6 == 0:
                        v, o = lead, .4
                col[y, x] = v; on[y, x] = o
        for j, row in enumerate(RUNES[3 + k]):
            for i, ch in enumerate(row):
                if ch == "#":
                    col[ry - 2 + j, int(cx) - 1 + i] = (255, 240, 190); on[ry - 2 + j, int(cx) - 1 + i] = 1.2
    return col, on


def leads(w, h, wins):
    """Diamond panes below the roundel: a faint net of leads."""
    m = np.zeros((h, w))
    for x0, y0, x1, y1 in wins:
        Y, X = np.mgrid[y0 + 21:y1 + 1, x0:x1 + 1]
        cx = (x0 + x1) // 2
        m[y0 + 21:y1 + 1, x0:x1 + 1] = (((X - cx + Y - y0) % 14 == 0) | ((X - cx - Y + y0) % 14 == 0)) * 1.0
    return m


def floor(c, fl, vx, vy, seed=9):
    """Broad polished boards running away from you."""
    s = c.reg(0, fl, c.w - 1, c.h - 1)
    sl, X, Y = s
    r = random.Random(seed)
    dep = (Y - vy) / (c.h - vy)
    u = (X - vx) / dep / 17.0
    i = np.floor(u).astype(int); f = u - i
    rnd = np.array([r.random() for _ in range(256)])
    run = 46 / np.maximum(dep - .30, .05)
    t = .42 + (rnd[i % 256] - .5) * .24 + (vn(u * 5, run * .10, 4) - .5) * .42 + (vn(u * 17, run * .22, 8) - .5) * .16
    t -= np.where(f < .06 / dep, .46, 0) - np.where((f > .06 / dep) & (f < .14 / dep), .12, 0)
    end = np.abs(((Y - fl) / (c.h - fl) * 1.9 + rnd[(i * 7) % 256] * 1.9) % 1.9 - .8) < .03
    t = np.where(end, t - .40, t)
    n = np.zeros(X.shape + (3,)); n[...] = (0, -.80, .60)
    c.put(sl, np.ones(X.shape, bool), pick(ramp("1c1018 321c26 4a2b32 664040 865a50 a87c68"), t), n, (Y - fl) * 2.4, .5)


def cornice(c, bays, y=0):
    """The gallery's carved edge along the top, gilt runes let into it, and the brass rail the ladder runs on."""
    w = c.w - 1
    c.box(0, y, w, y + 3, OAK, 17, .56, "h", .5, 3, .28, .15)
    c.box(0, y + 4, w, y + 6, OAK, 15, .40, "h", .4, 4, .2, .1)
    for x in range(1, w, 4):  # dentils
        c.box(x, y + 7, x + 2, y + 8, OAK, 14, .54, None, 0, 0, .2, .1)
    for x in range(0, w, 4):
        c.dots([(x, y + 7), (x, y + 8)], DARK[0], 9)
    for a, b in bays:
        c.box(a, y + 9, b, y + 10, OAK, 13, .34, "h", .3, 5, .2)
        c.tube([(max(0, a + 2), y + 10.5), (min(w, b - 2), y + 10.5)], 2, BRASS, 20, .56, 1.0)
        for x in range(a + 8, b - 4, 26):  # brackets
            c.box(x, y + 7, x + 1, y + 11, BRASS, 19, .5, None, 0, 0, .2, .9)


# ------------------------------------------------------------------------------------------------ the bookcases

def case(c, a, b, rows, fl, back=BACK):
    """A bookcase between a and b: its back, boards, carved posts at the ends and a panelled foot. rows: each shelf's top edge."""
    s = c.reg(a, 0, b, fl - 1)
    sl, X, Y = s
    t = .40 + (grain(X, Y, a + 2, True) - .5) * .5 - ((X - a) % 11 == 0) * .3
    c.put(sl, np.ones(X.shape, bool), pick(back, t), (0, 0, 1), 0, 0)
    for y in rows:
        c.box(a, y, b, y + 2, OAK, 11, .54, "h", .55, y + a, .30, .15)
        c.tone(a, y + 3, b, y + 4, .62)
    y = rows[-1] + 3  # the foot
    c.box(a, y, b, fl - 1, OAK, 11, .34, "h", .4, 9, .2)
    if fl - y > 9:
        for x in range(a + 5, b - 16, 21):
            c.box(x, y + 2, x + 17, fl - 5, DARK, 12, .52, "v", .5, x, .3, .1)
            c.box(x + 2, y + 4, x + 15, fl - 7, OAK, 11, .46, "v", .5, x + 1, -.25, .1)
            c.ball(x + 15, (y + fl) / 2 - 1, 1, 1, BRASS, 14, .7, 1)
    c.box(a, fl - 3, b, fl - 1, OAK, 14, .44, "h", .4, 8, .26, .1)


def post(c, x, fl, y0=9):
    """A fluted post, five wide, with a rosette for a capital."""
    c.box(x, y0, x + 4, fl - 1, OAK, 14, .56, "v", .45, x, .30, .15)
    for y in range(y0 + 10, fl - 10):
        c.dots([(x + 2, y)], OAK[1])
        if y % 2:
            c.dots([(x + 3, y)], OAK[4])
    for y in (y0 + 3, fl - 9):
        c.box(x - 1, y - 2, x + 5, y + 4, OAK, 16, .60, None, 0, 0, .32, .2)
        c.spr(x + 1, y, (".a.", "aba", ".a."), {"a": GOLD[2], "b": GOLD[4]}, 17, 0, .9)
    c.box(x - 1, fl - 4, x + 5, fl - 1, OAK, 17, .5, "h", .4, 2, .3, .15)


def book(c, x, base, w, h, r, deco=0, dep=0.0, lean=0.0, v=.5):
    """One book standing on its tail at base (its lowest row), spine out. deco picks its bands and label."""
    rnd = random.Random(w * 31 + h * 7 + deco)
    gold = pick(GOLD, np.array([.6]))[0]
    for j in range(h):
        ox = int(math.floor((h - 1 - j) * lean + .5))
        for i in range(w):
            u = (i - (w - 1) / 2) / (w / 2 + .2)
            t = v - .20 * u - .26 * u * u + rnd.uniform(-.05, .05)
            t += .20 if j == 0 else -.10 if j == h - 1 else 0
            rr, g = r, .18
            if deco % 6 == 1 and j in (2, h - 4):
                rr, t, g = GOLD, .62 - .3 * u, .8
            elif deco % 6 == 2:
                if j in (2, 3, h - 4, h - 3):
                    t += .22 if j in (2, h - 4) else -.20
                if h // 2 - 2 <= j <= h // 2:
                    rr, t, g = (RED if r is not RED else NAVY), .46 - .2 * u, .2
                    if j == h // 2 - 1 and 0 < i < w - 1 and w > 3:
                        rr, t, g = GOLD, .7, .8
            elif deco % 6 == 3 and 2 < j < h - 4 and (j - 2) % 3 == 0:
                rr, t, g = GOLD, .52 - .3 * u, .7
            elif deco % 6 == 4 and 2 <= j <= 5:
                rr, t = BONE, .62 - .24 * u
                if j in (3, 4) and i % 2:
                    t -= .34
            elif deco % 6 == 5 and j % 4 == 2:
                t += .24
            q = .75 if abs(u) > .55 else .25
            px(c, x + i + ox, base - h + 1 + j, rr, t, (q * (1 if u > 0 else -1), -.5 if j == 0 else 0, .72), 7 + dep + (1 - u * u) * 1.2, g)
    return w + int(math.floor((h - 1) * lean + .5)) if lean > 0 else w


def runebook(c, x, base, h, r, k):
    """A tome with a rune alight on its spine; its middle is the glow's."""
    book(c, x, base, 5, h, r, 1, 1.2)
    rune(c, x + 1, base - h // 2 - 2, k, (170, 200, 255), .8)
    return (x + 2, base - h // 2)


def lying(c, x, base, vols, seed=0):
    """Books lying on their sides, one on another: vols is [(length, height, cover), ...] from the bottom."""
    r = random.Random(seed + 5)
    y = base
    for ln, h, cv in vols:
        o = r.randint(0, 2)
        spine = r.random() < .5
        for j in range(h):
            for i in range(ln):
                edge = j == 0 or j == h - 1 or (i < 1 if not spine else False) or (i > ln - 2 and spine)
                if edge or spine:
                    t = .60 - j / h * .3 + (.10 if i < 2 else 0) - (.16 if i > ln - 3 else 0)
                    g = GOLD if spine and 0 < j < h - 1 and i in (2, ln - 4) else cv
                    px(c, x + o + i, y - h + 1 + j, g, t, (0, -.6 if j == 0 else 0, .8), 8 + i * .02, .2)
                else:
                    px(c, x + o + i, y - h + 1 + j, PAGE, .66 - (j % 2) * .22 - (i > ln - 3) * .2, (0, 0, 1), 7, 0)
        y -= h
    return y


def fill(c, x0, x1, base, hmax, seed, things=()):
    """Books along a shelf from x0 to x1, in sets, some leaning, some piled, round what else stands there: things is [(x, kind), ...].
    Gives back where its lights are, and the runes to twinkle."""
    r = random.Random(seed)
    lights, glow = [], []
    stops = sorted(things) + [(x1 + 1, None)]
    x, last = x0, None
    for sx, kind in stops:
        while x < sx - 2:
            room = sx - x
            q = r.random()
            cv = r.choice([k for k in COVERS if k is not last]); last = cv
            if q < .11 and room > 15:  # a pile
                n = r.choice((2, 3, 3))
                ln = r.randint(11, 13)
                top = lying(c, x, base, [(ln - i, r.choice((3, 3, 4)), r.choice(COVERS)) for i in range(n)], seed + x)
                x += ln + 2
            elif q < .24 and room > 12:  # leaning on the next
                h = hmax - r.randint(1, 4)
                x += book(c, x, base, r.randint(3, 4), h, cv, r.randint(0, 5), -1.5, r.choice((.28, .36)), .46) + 1
            elif q < .34 and room > 7:
                glow.append((runebook(c, x, base, hmax - r.randint(0, 2), r.choice((NAVY, PLUM, BLUE, TEAL)), r.randint(0, 9)), r.random()))
                x += 5
            elif q < .62 and room > 12:  # a set, all alike
                w, h, dc = r.randint(3, 4), hmax - r.randint(0, 4), r.randint(1, 5)
                for _ in range(min(r.randint(3, 6), room // w)):
                    x += book(c, x, base, w, h, cv, dc, 0, 0, .5 + r.uniform(-.03, .03))
            else:
                w = min(r.choice((2, 3, 3, 4, 4, 5, 6)), max(2, room - 1))
                x += book(c, x, base, w, hmax - r.randint(0, 5), cv, r.randint(0, 5), r.uniform(-1.5, 1), 0, .5 + r.uniform(-.08, .06))
        if kind:
            x = max(x, sx)
            w, li = THINGS[kind](c, x, base)
            lights += li
            x += w + 1
    return lights, glow


# ------------------------------------------------------------------------------------------------ what else is on the shelves

def globe(c, x, b):
    c.lathe(x + 4, [(b - 2, 1), (b - 1, 2.5), (b, 3.2)], BRASS, 9, .55, .8)
    c.ball(x + 4, b - 6, 4, 4, BLUE, 8, .62, .5)
    c.dots([(x + 2, b - 8), (x + 3, b - 8), (x + 2, b - 7), (x + 3, b - 6), (x + 5, b - 6), (x + 6, b - 5), (x + 5, b - 5)], GREEN[3])
    c.tube([(x + 6, b - 10.5), (x + 8.4, b - 8), (x + 8.4, b - 4.5), (x + 6, b - 2)], 1, BRASS, 12, .6, .9)
    return 10, []


def hourglass(c, x, b):
    for y in (b - 10, b):
        c.box(x, y, x + 6, y + (0 if y == b else 1), OAK, 11, .6, None, 0, 0, .2)
    c.lathe(x + 3, [(b - 8, 2.4), (b - 6, 2), (b - 5, .4), (b - 3, 1.6), (b - 1, 2.4)], ramp("6a7aa0 9cb0d0 d0e0f0 ffffff"), 8, .5, .9)
    c.dots([(x + 2, b - 7), (x + 3, b - 7), (x + 4, b - 7), (x + 3, b - 6), (x + 3, b - 5), (x + 3, b - 3), (x + 2, b - 2), (x + 3, b - 2), (x + 4, b - 2), (x + 1, b - 1), (x + 2, b - 1), (x + 3, b - 1), (x + 4, b - 1), (x + 5, b - 1)], GOLD[2])
    c.dots([(x, y) for y in range(b - 8, b)] + [(x + 6, y) for y in range(b - 8, b)], OAK[3], 11)
    return 8, []


def skull(c, x, b):
    c.spr(x, b - 8, ("..33332..", ".3444332.", "344433322", "343333222", "3kk23kk21", "3kk1kkk21", ".3322221.", "..3k2k2..", "..32221.."), dict({str(i): BONE[i] for i in range(5)}, k=BACK[0]), 9)
    c.ball(x + 4, b - 6, 4, 2.4, BONE, 8, .70)
    c.dots([(x + 2, b - 8), (x + 3, b - 8)], BONE[4])
    return 10, []


def crystal(c, x, b, r=CYAN):
    """A cluster of long pointed stones, each with a lit and a shaded side."""
    for tx, foot, h, hw in ((0, 2.5, 7, 1.5), (11, 8.5, 8, 1.5), (8.4, 6.8, 11, 1.6), (4, 4.6, 14, 2.2)):
        for j in range(h):
            q = j / (h - 1)  # from its tip down
            mid = tx + (foot - tx) * q
            w = min(hw, .3 + j * .55)
            for k in range(int(math.floor(mid - w + .5)), int(math.floor(mid + w)) + 1):
                u = (k - mid) / (w + .3)
                v = (.80 if u < -.25 else .58 if u < .35 else .30) - .10 * q + (.16 if j < 2 else 0)
                px(c, x + k, b - h + 1 + j, r, v, (.7 if u > .2 else -.6, -.2, .6), 9 + (1 - abs(u)), 1, .55)
    return 12, [(x + 5, b - 6, tuple(v / 255 for v in r[2]), .75, 30)]


def amethyst(c, x, b):
    return crystal(c, x, b, VIOLET)


def scrolls(c, x, b):
    """Rolled scrolls laid in a heap, each tied with a ribbon."""
    for i, (dx, dy, ln, rib) in enumerate(((0, 0, 15, RED), (1, 4, 13, BLUE), (3, 8, 10, GREEN))):
        for j in range(4):
            for k in range(ln):
                v = (.86, .74, .56, .36)[j] + (.06 if (k * 3 + j) % 7 == 0 else 0)
                tie = k in (ln // 2 - 1, ln // 2)
                px(c, x + dx + k, b - dy - 3 + j, rib if tie else PAGE, v - (.1 if tie else 0), (0, (-.7, -.2, .3, .7)[j], .7), 10 + (1.5, 2, 2, 1.5)[j], .05)
        ex = x + dx + ln - 1  # its rolled end
        c.dots([(ex, b - dy - 3), (ex, b - dy)], PAGE[2]); c.dots([(ex, b - dy - 2)], PAGE[0]); c.dots([(ex, b - dy - 1), (ex - 1, b - dy - 2)], PAGE[1])
    return 16, []


def glyphs(c, x, b):
    """Finished glyphs, propped up to dry: what the skill makes."""
    for i, (col, rows) in enumerate((((255, 120, 50), (".#.", "##.", "###", "##.")), ((100, 180, 255), (".#.", ".#.", "###", ".#.")), ((130, 210, 90), ("###", "#.#", ".#.", ".#.")))):
        a = x + i * 8
        c.box(a, b - 8, a + 6, b, ramp("6a4c2c 9c7848 c8a068 e4c48c f6e0b0"), 8, .60, "n", .2, i, .24)
        c.dots([(a + 2 + q, b - 6 + j) for j, row in enumerate(rows) for q, ch in enumerate(row) if ch == "#"], col, None, .55)
    return 24, [(x + 11, b - 4, (.8, .7, .6), .25, 20)]


def inks(c, x, b):
    c.lathe(x + 2, [(b - 6, 1), (b - 5, 1.4), (b - 4, 2.4), (b, 2.4)], NAVY, 9, .6, 1)
    c.lathe(x + 8, [(b - 5, 1), (b - 4, 1.4), (b - 3, 2.6), (b, 2.6)], WINE, 9, .6, 1)
    c.dots([(x + 1, b - 3), (x + 7, b - 2)], (230, 240, 255), None, .2)
    c.tube([(x + 8, b - 5), (x + 9, b - 9), (x + 12, b - 14)], [1, 1.4, 1.8], BONE, 10, .8)
    c.dots([(x + 10, b - 10), (x + 12, b - 12)], BONE[1])
    return 12, []


def fern(c, x, b):
    c.lathe(x + 4, [(b - 5, 3.6), (b - 4, 3.6), (b - 3, 3), (b, 2.2)], ramp("4e1f15 78301d a04a28 c6683e e28e5c"), 10, .6, .1)
    r = random.Random(x)
    for k in range(9):
        a = -math.pi * (k + .5) / 9
        tip = (x + 4 + math.cos(a) * r.uniform(5, 8), b - 6 + math.sin(a) * 6 + abs(math.cos(a)) * r.uniform(3, 9))
        mid = (x + 4 + math.cos(a) * 4, b - 7 + math.sin(a) * 4)
        c.tube([(x + 4, b - 5), mid, tip], [1.2, 1.6, 1], GREEN, 11 + k % 3, .58 + .12 * (k % 2))
    return 10, []


def orrery(c, x, b):
    c.lathe(x + 5, [(b - 4, .7), (b - 2, 1), (b - 1, 2.6), (b, 3.4)], BRASS, 9, .55, .9)
    for rx, ry in ((5, 2), (3, 4.6)):
        c.tube([(x + 5 + math.cos(TAU * i / 16) * rx, b - 8 + math.sin(TAU * i / 16) * ry) for i in range(17)], 1, BRASS, 10, .66, 1)
    c.ball(x + 5, b - 8, 1.5, 1.5, GOLD, 12, .9, 1, .3)
    c.dots([(x + 10, b - 8)], CYAN[2], 13, .4); c.dots([(x + 4, b - 12)], RED[4], 13, .3)
    return 12, []


def casket(c, x, b):
    c.box(x, b - 6, x + 10, b, TAN, 9, .5, "h", .4, 3, .26, .1)
    c.box(x, b - 8, x + 10, b - 6, TAN, 10, .66, "h", .4, 4, .26, .1)
    for a in (x + 1, x + 9):
        c.box(a, b - 8, a, b, BRASS, 11, .6, None, 0, 0, 0, .9)
    c.box(x + 4, b - 6, x + 6, b - 4, BRASS, 12, .7, None, 0, 0, .2, 1); c.dots([(x + 5, b - 4)], BACK[0])
    return 12, []


def slot(c, x, b):
    """Left bare: a book from here is out flying."""
    return 6, []


THINGS = {k.__name__: k for k in (globe, hourglass, skull, crystal, amethyst, scrolls, glyphs, inks, fern, orrery, casket, slot)}


# ------------------------------------------------------------------------------------------------ in the room

def ladder(c, x, y0, fl, lean=-8):
    """Leans on the brass rail, its foot lean px over; x is between its rails."""
    f = lambda y: lean * (y - y0) / (fl - y0)  # noqa: E731
    for k in range((fl - y0 - 4) // 12 + 1):
        y = y0 + 5 + k * 12
        c.tube([(x - 5 + f(y), y), (x + 5 + f(y), y)], 2, OAK, 23, .62, .15, 0, .3, k)
        c.dots([(x - 1 + f(y), y - 1), (x + f(y), y - 1), (x + 1 + f(y), y - 1)], OAK[6])
    for s in (-5, 5):
        c.tube([(x + s, y0 - 3), (x + s + lean, fl)], 2.8, OAK, 24, .60, .2, 0, .3, s + 9)
        c.tube([(x + s, y0 - 4), (x + s + 1, y0 - 6), (x + s + 2, y0 - 4)], 1.4, BRASS, 27, .7, 1)  # hooks
        c.ball(x + s + lean, fl + 1, 2, 2, IRON, 26, .5, .7); c.dots([(x + s + lean, fl + 1)], BRASS[3])


def rug(c, cx, cy, rx, ry):
    """Woven rings: a fringe, gold thread, the runes' band and a star."""
    s = c.reg(cx - rx - 2, cy - ry - 1, cx + rx + 2, cy + ry + 1)
    sl, X, Y = s
    dx, dy = (X - cx) / rx, (Y - cy) / ry
    q = np.sqrt(dx * dx + dy * dy)
    ax, ay = np.abs(dx), np.abs(dy)
    star = np.minimum(ax + ay * 3.2, ax * 3.2 + ay) < .56
    star2 = np.minimum(np.abs(dx + dy) * .7 + np.abs(dx - dy) * 2.3, np.abs(dx + dy) * 2.3 + np.abs(dx - dy) * .7) < .50
    col = pick(NAVY, .40 + (vn(X * .8, Y * 1.4, 3) - .5) * .4)
    gold, plum = pick(GOLD, .46 + (vn(X, Y, 4) - .5) * .4), pick(PLUM, .44 + (vn(X * .7, Y, 5) - .5) * .4)
    for m, v in ((q < .60, plum), (star2, pick(BLUE, .62 + 0 * X)), (star, gold), ((q > .60) & (q < .66), gold), ((q > .88) & (q < .95), gold), (q >= .95, pick(BONE, .4 + .3 * (np.floor(X) % 2)))):
        col = np.where(m[..., None], v, col)
    c.put(sl, q <= 1.02, col, (0, -.75, .66), 14, .05)


def desk(c, x, y, fl):
    """A sloped scribe's desk, x its left end, y its top; the page on it is written by the quill (room.py)."""
    c.tube([(x + 4, y + 7), (x + 3, fl + 4)], 3, OAK, 19, .5, .1, 0, .3, 2); c.tube([(x + 32, y + 7), (x + 33, fl + 4)], 3, OAK, 19, .5, .1, 0, .3, 3)
    c.box(x + 5, fl - 4, x + 32, fl - 2, OAK, 17, .42, "h", .4, 5, .2)
    c.box(x + 1, y + 6, x + 35, y + 12, OAK, 20, .46, "h", .5, 6, .28, .15)
    for a in (x + 7, x + 21):
        c.box(a, y + 8, a + 9, y + 11, OAK, 21, .60, "h", .4, a, .24, .15); c.dots([(a + 4, y + 9), (a + 5, y + 9)], BRASS[4], 22, 0, 1)
    s = c.reg(x, y, x + 36, y + 6)
    sl, X, Y = s
    k = (Y - y) / 6
    m = (X >= x + 3 - 3 * k) & (X <= x + 33 + 3 * k)
    c.put(sl, m, pick(OAK, .66 + (grain(X, Y * 2, 6) - .5) * .5 - (k > .95) * .1 + (k < .1) * .1), (0, -.72, .69), 17 + k * 6, .35)
    c.box(x, y + 6, x + 36, y + 6, OAK, 24, .84, "h", .2, 6, 0, .4)
    c.poly([(x + 10, y + 1), (x + 26, y + 1), (x + 28, y + 6), (x + 9, y + 6)], PAGE, 24, .52, "n", .12, 4, .14, 0, 0, (0, -.3, .95))
    c.poly([(x + 9, y + 6), (x + 28, y + 6), (x + 27, y + 8), (x + 10, y + 8)], PAGE, 25, .44, None, 0, 0, .1)
    c.lathe(x + 31, [(y - 3, 1.2), (y - 2, 1.4), (y - 1, 2.4), (y + 2, 2.4)], NAVY, 24, .62, 1)
    c.dots([(x + 30, y - 1)], (220, 232, 255), None, .2)
    lying(c, x + 1, y + 2, [(8, 3, WINE)], 3)


def basket(c, x, y):
    """Rolled scrolls standing in a wicker basket; y is the floor."""
    for i, (dx, h, k) in enumerate(((3, 23, .10), (-3, 25, -.06), (-6, 18, -.22), (0, 19, .02), (6, 17, .26))):
        for j in range(h - 8):
            mid = x + dx * .8 + (j + 2) * k
            for q in range(4):  # a tight roll: lit side, seam, shaded side, and the end of it cut square
                v = (.80, .74, .56, .34)[q] + i * .02
                if j == h - 9:
                    v = (.95, .40, .40, .80)[q]
                elif j == h - 10:
                    v = (.95, .92, .86, .66)[q]
                elif q == 2 and j % 9 > 1:
                    v -= .16
                tie = j == (h - 8) // 2
                px(c, mid - 1.5 + q, y - 8 - j, (RED, BLUE, GREEN, OCHRE, PLUM)[i] if tie else PAGE, v, ((-.6, -.2, .3, .7)[q], -.1, .7), 18 + i * .6 + (1, 1.6, 1.6, 1)[q], .05)
    for j in range(12):
        hw = 7 + 1.6 * (1 - j / 12)
        for k in range(-int(hw), int(hw) + 1):
            u = k / (hw + .5)
            q = (k + 20 + (j // 2) * 2) % 4
            px(c, x + k, y - 11 + j, TAN, .56 - .24 * u - .2 * u * u + (.16 if q < 2 else -.16) - (.18 if j % 2 else 0) + (.2 if j < 1 else 0), (u, 0, .7), 23 + 3 * (1 - abs(u)), .05)


def tomes(c, x, y):
    """Great books left on the floor, a candle melted onto the top one; gives back its flame."""
    top = lying(c, x, y, [(22, 5, NAVY), (20, 5, RED), (17, 4, GREEN), (15, 4, TAN)], 11)
    c.ball(x + 9, top + .5, 4, 1.2, BONE, 24, .8)
    c.lathe(x + 9, [(top - 5, 1.6), (top - 1, 1.8), (top, 2.6)], BONE, 24, .8, .1, .1)
    c.dots([(x + 7, top - 3), (x + 11, top - 2)], BONE[4])
    return (x + 9, top - 7)


def candle(c, x, y):
    """A floating candle; y is its flame's foot."""
    c.lathe(x, [(y + 1, 1.7), (y + 2, 2.0), (y + 9, 2.0), (y + 10, 1.4)], ramp("a88860 d8c090 f4e6c0 fffbe8"), 30, .70, .2, .34)
    c.dots([(x - 2, y + 2), (x - 2, y + 3), (x - 2, y + 4), (x + 2, y + 2), (x + 2, y + 5), (x + 2, y + 6), (x - 1, y + 11), (x, y + 12)], (244, 230, 196), 30, .1)
    c.dots([(x, y)], (50, 30, 20), 30)


FACE = {"d": OAK[1], "b": OAK[2], "B": OAK[3], "w": BONE[2], "W": BONE[3], "y": (255, 190, 60), "k": (16, 10, 14), "o": (240, 150, 60), "c": TAN[4], "s": OAK[2]}


def owl(c, x, y, turn=0, shut=False):
    """Sits on y, looking at you, or to the side (turn -1, 1)."""
    body = ("..bbbbbbb..", ".bbBcccBbb.", ".bBcsccscBb", "bBBccsccBBb", "bBBcsccsBBb", "bBBccsccBBb", ".bBBcccBBb.", ".bbBBBBBbb.", "..oo.b.oo..")
    c.spr(x, y - 8, body, FACE, 20)
    c.spr(x + 4, y + 1, ("dbd", ".b."), FACE, 20)
    eye = ("wwwbwww", "wwwowww") if shut else ("ykwbwyk", "yywowyy") if turn < 0 else ("kywbwky", "yywowyy") if turn > 0 else ("wykbkyw", "wyyoyyw")
    head = (".d.......d.", ".dd.....dd.", ".dbbbbbbbd.", ".bwwwbwwwb.", ".b" + eye[0] + "b.", ".b" + eye[1] + "b.", "..bwwbwwb..")
    if shut:
        head = head[:4] + (".bwwwbwwwb.", ".bkkwokkwb.", "..bwwbwwb..")
    c.spr(x + turn, y - 15, head, FACE, 22)


def grimoire(c, x, y, t):
    """The great book, open and floating; its left leaf lifts and turns over once a loop. (x, y) is the foot of its gutter."""
    lift = [3, 1, 0, -1, -2, -2, -3, -3, -3, -3, -2, -2, -2, -1, -1, 0, 0, 1]
    for s in (-1, 1):
        for i in range(19):  # the cover, a little wider than the pages
            yy = y + lift[min(17, i)] * .8 + 1
            gold = i > 15
            for j in range(4):
                px(c, x + s * i, yy + j, GOLD if gold else RED, (.70 if j < 1 else .50) - .06 * j - (.12 if s > 0 else 0), (s * .3, .5, .8), 27, .5)
        for i in range(17):
            yy = y + lift[i] - 1
            tilt = (lift[min(17, i + 1)] - lift[max(0, i - 1)]) / 2
            for j in range(-8, 0):  # the page
                v = .82 - .14 * tilt * s * (1 if s < 0 else -1) * 0 - (.30 if i == 0 else .14 if i == 1 else 0) - (.05 if s > 0 else 0) - .02 * i * (s > 0)
                ink = 1 < i < 15 and j in (-7, -5, -3) and not (i * 7 + j * 5 + (3 if s > 0 else 0)) % 6 == 0
                head = s < 0 and 3 < i < 13 and j == -7
                px(c, x + s * i - (j + 8) * 0, yy + j, PAGE, v - (.42 if ink else 0), (-tilt * .3 * s, -.55, .8), 30, .1)
                if head:
                    c.dots([(x + s * i, yy + j)], (90, 130, 240), None, .4)
            for j in range(3):  # their edges
                px(c, x + s * i, yy + j, PAGE, .58 - .24 * (j % 2) - (.1 if s > 0 else 0), (0, .5, .8), 29)
    for j in range(-7, 4):
        px(c, x, y + 2 + j, PAGE if j < 1 else RED, .26, (0, 0, 1), 30)
    rune(c, x + 6, y - 10, 5, (80, 120, 240), .5, 30)
    p = min(1, max(0, (t - .30) / .34))  # the leaf
    if 0 < p < 1:
        p = p * p * (3 - 2 * p)
        a = math.pi * p
        for i in range(17):
            q = i / 16
            b = a + .55 * math.sin(math.pi * p) * (1 - q) * (1 if p < .5 else -1) * .6
            xx, up = x + math.cos(b) * i, math.sin(b) * i * .80
            yy = y - 1 + lift[i] * (1 - math.sin(a)) - up
            for j in range(-8, 0):
                px(c, xx, yy + j, PAGE, .92 - .30 * abs(math.cos(a)) * (p > .5) - (.24 if j in (-6, -4) and 3 < i < 14 else 0), (-math.sin(b) * .7, -.3, .6), 33, .1, .08)
    sw = math.sin(TAU * t)  # its ribbon
    c.tube([(x + 1, y + 2), (x + 1.5 + sw * .6, y + 7), (x + 1 + sw * 1.8, y + 11)], 1.4, RED, 31, .74)


def flybook(c, x, y, flap, r, shut=0.0, face=1):
    """A book on the wing, its two halves beating: flap -1 (down) .. 1 (up); shut 1 is closed, as on its shelf."""
    if shut > .8:
        book(c, int(x) - 2, int(y) + 6, 5, 13, r, 1, 10)
        return
    span = 10.5 * (1 - shut) + 1.5
    up = 1.5 + flap * 5.5
    for s in (-face, face):
        near = s == face
        for i in range(int(span * 2) + 1):  # by the half pixel, out along the wing
            q = i / 2 / span
            yy = y + 1 - up * q * (1.25 - .25 * q) - 3.2 * math.sin(math.pi * q) * (.6 + .4 * abs(flap)) + (3.0 * q * q if flap < 0 else 0)
            xx = x + s * i / 2 * (1 - .10 * abs(flap))
            slope = -.5 * flap - .3
            for j in range(8):
                rim = q > .93
                if j < 2 and not rim:  # the pages, seen from over them
                    px(c, xx, yy + j, PAGE, (.84 if j < 1 else .68) - .20 * (not near) - (.30 if i < 2 else 0), (s * slope, -.6, .7), 33, .1, .05)
                elif j < 4 and not rim:
                    px(c, xx, yy + j, PAGE, .60 - .20 * (j % 2) - .16 * (not near), (0, .2, .9), 32, 0, .05)
                elif 3 <= j < 6 or (rim and 1 <= j < 6):  # the cover under them
                    gold = (q > .80 and j == 4) or rim and j == 5
                    px(c, xx, yy + j, GOLD if gold else r, (.72 if j == 3 else .56 if j == 4 else .36) - .14 * (not near), (0, .4, .9), 31, .5, .06)
        for q in (.35, .6):  # words alight on the page
            i = q * span
            yy = y + 1 - up * q * (1.25 - .25 * q) - 3.2 * math.sin(math.pi * q) * (.6 + .4 * abs(flap)) + (3.0 * q * q if flap < 0 else 0)
            c.dots([(x + s * i, yy)], (96, 130, 236), None, .4)
    c.tube([(x, y + 1), (x, y + 5)], 1.6, r, 34, .62, .3)
    if flap > .1:  # a loose leaf or two
        for q in (-.35, .3):
            c.tube([(x, y), (x + q * span, y - up * .7 - 3.5)], 1, PAGE, 33, .92, 0, .1)


def quill(c, x, y, a):
    """Its nib at x, y, leaning; a sways it."""
    c.tube([(x, y), (x + 2 + a, y - 4), (x + 5 + a * 2, y - 11)], [1, 1.2, 1], BONE, 34, .7, 0, .1)
    for j in range(8):
        q = j / 7
        bx, by = x + 2 + a + (3 + a) * q, y - 4 - 7 * q
        for k in range(1, 4 - (j == 0) - (j > 5)):
            px(c, bx + k * .9, by + k * .5, BONE, .92 - k * .10 - (j % 3 == 0) * .2, (.3, -.3, .8), 34, .1, .12)
        px(c, bx - 1, by, BONE, .74, (-.4, -.2, .8), 34, .1, .12)
    c.dots([(x, y)], (30, 24, 40), 35)
