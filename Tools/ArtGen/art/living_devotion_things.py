"""Devotion's living temple (living_devotion.py): what each god's faithful have brought. The hangings between the pillars, what
stands about the floor, what lies on the altar, and all of it that moves. The same things in the same places as the still's, and a
few more. Drawn with living_devotion_props.py."""

import math

import numpy as np

from . import living_crafting_props as P
from . import living_devotion_props as p
from . import living_questing_props as Q
from .living_crafting_kit import TAU, pick, ramp, vn
from .living_devotion_kit import CREST, GOLD, IRON, SILVER, cloth, crest, ring, rnd
from .living_questing_props import wave

CANDLE = {"none": "gold", "solenne": "gold", "aurel": "gold", "meridane": "sea", "varkhul": "fire", "pellwick": "luck", "korrath": "fire", "morvaine": "grave"}
WARM, PALEGOLD = (1.0, .72, .38), (1.0, .82, .50)


def zf(A, y):
    """How far out the floor is at y."""
    return (y - A.fl) * 2.4


def wax(c, T, A, x, y, h, col, k=.42, z=None, w=1.8, r=None):
    z = zf(A, y) + 14 if z is None else z
    p.wax(c, x, y, h, z, w, p.WAX if r is None else r)
    T.candles.append((x, y - h - 1, z + 3, col, k))


# ------------------------------------------------------------------------------------------------ the pillars

def columns(c, god, A, T, col):
    n = len(A.pillars)
    y0, y1 = A.spring + 9, A.fl - 5
    span = y1 - y0
    for i, x in enumerate(A.pillars):
        if god == "aurel":
            col(x, bands=(y0 + span * .30, y0 + span * .66))
        elif god == "pellwick":  # wound with a ribbon, green and pink
            col(x, flutes=0, tex=lambda X, Y, u: -.30 * (((Y + u * 5) / 18 + .1) % 1 < .30) + .0)
            sl, X, Y = c.reg(x - A.hw, y0 + 2, x + A.hw, y1 - 3)
            u = (X - x) / A.hw
            q = ((Y + u * 5) / 18 + .1) % 1
            on = (np.abs(u) <= .98) & (q < .30)
            c.a[sl][on] = pick(ramp("5a1c5c 9a3488 d860b4 f8a4d8") if i % 2 else ramp("0c3414 1c6c28 3cac3c 90ec70"), .66 - .32 * u - .3 * (np.abs(q - .15) > .11))[on]
        elif god == "varkhul":
            col(x, bands=(y0 + span * .22, y0 + span * .50, y0 + span * .78))
            for b in (.22, .50, .78):  # riveted iron
                for k in (-5, 0, 5):
                    c.dots([(x + k, y0 + span * b + 1)], IRON[6], None, 0, 1)
        elif god == "meridane":
            col(x, spiral=.05)
        else:
            col(x)
    P_ = A.pillars
    if god == "none":
        p.climb(c, P_[0], A.hw, y0 + span * .30, y1 + 8, p.IVY, 3, 2.3, 30, 1.9, 1)
        p.climb(c, P_[-1], A.hw, y0 + span * .62, y1 + 8, p.IVY, 5, 1.5, 30, 1.9, 1)
        for x, a, b in ((P_[n // 2], .10, .34), (P_[-1], .10, .5)):  # split, and a bite out of it
            q = rnd("crack", x)
            px, py = x - 3, y0 + span * a
            while py < y0 + span * b:
                nx = max(x - 6, min(x + 6, px + q.uniform(-3, 3.4)))
                c.tube([(px, py), (nx, py + 4)], 1.1, T.d["pil"], 32, .04); px = nx; py += 4
            for _ in range(4):
                c.ball(x + A.hw - 1, y0 + span * b + q.uniform(-4, 4), 2.4, 2, T.d["pil"], 12, .16, 0, 0, .4, 3)
    elif god == "solenne":
        for i, x in enumerate(P_):
            p.climb(c, x, A.hw, y0 + 6, y1, p.LEAF, i + 1, 2.4, 30, 1.7, 1, (p.ROSE, ramp("a4581c e09024 fcc83c fff08c"), ramp("d0b8a0 f4e8d8 ffffff"))[i % 3])
    elif god == "aurel":
        for x in P_:  # a chain of coins down each
            for k in range(5):
                c.ball(x, y0 + span * (.36 + k * .055), 1.8, 1.8, GOLD, 34, .74, 1)
    elif god == "meridane":
        for i, x in enumerate(P_):
            for q in range(7):  # barnacles
                r = rnd("barn", i, q)
                c.ball(x + r.uniform(-4.6, 4.6), y1 - r.random() ** 2 * span * .3, 1.5, 1.2, p.PEARL if q % 3 else p.CORAL, 32, .5, .2)
    elif god == "korrath":
        for i, x in enumerate(P_):  # a wreath of laurel and a crossed pair of blades
            yy = y0 + span * .34
            if not A.tall:
                Q.sword(c, x - 9, yy + 11, x + 9, yy - 12, 31, 2.4, 6); Q.sword(c, x + 9, yy + 11, x - 9, yy - 12, 32, 2.4, 6)
            for k in range(14):
                a = TAU * k / 14
                if abs(a - TAU * .75) > .25:
                    c.ball(x + math.cos(a) * 6, yy + math.sin(a) * 7, 1.8, 1.5, ramp("4a3a10 86701c c8a834 f4dc78"), 36, .6 - .2 * math.cos(a), .6)
            c.tube([(x - 3, yy + 7), (x, yy + 9), (x + 3, yy + 7)], 2, p.RED, 38, .66); c.tube([(x, yy + 9), (x - 2, yy + 15)], 1.6, p.RED, 38, .6); c.tube([(x, yy + 9), (x + 2, yy + 14)], 1.6, p.RED, 38, .5)
    elif god == "morvaine":
        for i, x in enumerate(P_):  # black crape round the capitals, dead roses climbing
            c.tube([(x - 8, y0 + 4), (x, y0 + 8), (x + 8, y0 + 4)], 3.6, ramp("0c0a14 1c182a 322c48 4c4468"), 31, .56, 0, 0, .3, i)
            c.tube([(x + 6, y0 + 5), (x + 7, y0 + 16), (x + 5, y0 + 26)], [3, 3.4, 1.4], ramp("0c0a14 1c182a 322c48 4c4468"), 31, .54, 0, 0, .3, i + 4)
            p.climb(c, x, A.hw, y0 + span * (.42 if i % 2 else .55), y1 + 8, ramp("1c1a1c 343030 504844 706458"), i + 2, 1.6, 30, 1.3, 2, ramp("3c0c18 701c2c a83c48 d87880"))


# ------------------------------------------------------------------------------------------------ against the wall and on the floor

def back(c, god, A, T):
    d = T.d
    if A.tall:
        return back_tall(c, god, A, T)
    if god == "none":
        for x, y, sx in ((132, 44, -1), (300, 44, 1), (384, 44, -1)):
            p.web(c, x, y - 2, 1, 22, sx, 14)
        for hx in A.hangs:  # a rod with nothing left on it, but one
            c.tube([(hx - 20, 24), (hx + 20, 24 + (5 if hx > 216 else 0))], 2.2, IRON, 12, .5, .4)
            for s in (-1, 1):
                c.ball(hx + s * 21, 24 + (5 if hx > 216 and s > 0 else 0), 2, 2, IRON, 13, .6, .6)
        q = rnd("wallcrack")
        for x, y, n in ((66, 34, 9), (118, 58, 6), (326, 50, 8), (372, 70, 5)):
            for k in range(n):
                nx, ny = x + q.uniform(-4, 5), y + q.uniform(2, 5)
                c.tube([(x, y), (nx, ny)], 1, d["wall"], 3, .02); x, y = nx, ny
        for x, y, w, h, s in ((72, 119, 15, 9, 1), (366, 119, 17, 10, 2), (124, 118, 8, 5, 3)):
            p.rubble(c, x, y, w, h, d["pil"], s, 14)
        # a drum of a fallen pillar
        c.lathe(334, [(104, 9), (106, 10.6), (109, 10.6), (110, 9), (117, 9.6), (119, 9.6)], d["pil"], 14, .54, .1, 0, "x", .3, 4, 1, -.10)
        c.ball(335, 104, 9, 2.6, d["pil"], 26, .70, .1, 0, .4, 5)
        for k in range(-6, 8, 4):
            c.tube([(334 + k, 111), (333.4 + k, 116)], 1, d["pil"], 27, .26)
        for x, h, s in ((57, 8, 1), (90, 5, 2), (112, 6, 3), (312, 7, 4), (352, 5, 5), (383, 9, 6), (20, 7, 7), (414, 6, 8)):
            p.tuft(c, x, 118, p.IVY, 5, h, s, 24)
    elif god == "solenne":
        for x, h, s in ((60, 33, 1), (75, 28, 2), (112, 32, 3), (320, 32, 4), (357, 28, 5), (372, 34, 6)):
            p.sheaf(c, x, 119 + s % 2, h, 16 + s % 2 * 3, .04 if s % 2 else -.04, s)
        for x, h, s in ((97, 26, 1), (102, 33, 1.1), (334, 32, 1.1), (340, 25, 1)):
            p.sunflower(c, x, 117, h, 20, s)
        P.pot(c, 99, 121, 13, 9, False, P.CLAY, 24); P.pot(c, 337, 121, 13, 9, False, P.CLAY, 24)
        for x in (20, 412):
            p.sheaf(c, x, 119, 29, 16, 0, x)
    elif god == "aurel":
        for x in range(2, c.w, 4):  # the string of gold beads, high along the wall
            y = 17 + 5 * (((x - 40) / 100) % 1) * (1 - ((x - 40) / 100) % 1)
            if not 150 < x < 282:
                c.ball(x, y, 1.1, 1.1, GOLD, 12, .7, 1)
        P.trunk(c, 80, 121, 28, 19)
        for x, y, w, h, s in ((94, 105, 11, 5, 1), (118, 121, 12, 7, 2), (338, 121, 19, 11, 3), (60, 121, 8, 5, 4)):
            p.coinheap(c, x, y, w, h, 26, s)
        for x, y, n in ((57, 118, 11), (66, 120, 8), (75, 122, 4), (112, 119, 7), (121, 118, 10), (313, 119, 9), (322, 121, 5), (358, 119, 8), (367, 118, 12), (376, 121, 6), (24, 119, 7), (410, 119, 8)):
            p.coinstack(c, x, y, n, 24 + (y - 118) * 2, 4.2, x)
        p.gem(c, 92, 101, ramp("0c4c34 1c9c5c 5ce49c d4ffe4"), 40); p.gem(c, 334, 111, ramp("5a0c1c c0203c ff6c7c ffd4d8"), 44); p.gem(c, 343, 113, ramp("10306c 2c6cd0 78b4ff e0f0ff"), 44)
        T.glints += [((57, 96), .1), ((92, 100), .4), ((334, 109), .7), ((367, 94), .25), ((121, 99), .85), ((338, 111), .55)]
    elif god == "meridane":
        for x, y, h, s in ((58, 119, 22, 1), (124, 119, 17, 2), (308, 119, 19, 3), (377, 119, 24, 4), (18, 119, 17, 5), (416, 119, 18, 6)):
            p.coral(c, x, y, h, s, 18, p.CORAL if s % 2 else ramp("6a3410 b8641c f49c40 ffd488"))
        p.fan(c, 76, 121, 15, 26); p.fan(c, 356, 121, 15, 26, ramp("5a3a64 906494 cca0c4 f0d0e4 fff4fa"))
        p.amphora(c, 106, 121, 26, 24); p.amphora(c, 330, 120, 21, 24, ramp("2c4c50 4c7c7c 80b0a8 bcdccc"), .10)
        for x, y in ((74, 118), (78, 117)):
            c.ball(x, y, 2.4, 2.4, p.PEARL, 44, .7, 1, .1)
        T.glints += [((74, 117), .3), ((356, 109), .8)]
    elif god == "varkhul":
        # a rack of tools in each bay's shade, ingots cooling, a quenching trough
        for x0, x1 in ((58, 122), (310, 374)):
            c.box(x0, 81, x1, 83, IRON, 9, .56, None, 0, 0, .3, .8)
            for x in range(x0 + 4, x1, 8):
                c.tube([(x, 83), (x, 85), (x + 2, 85)], 1.1, IRON, 10, .7, 1)
        for x, h, s in ((64, 17, 0), (116, 19, 1), (318, 18, 2), (366, 16, 3)):
            p.hammer(c, x, 88, h, 12, 5 + s % 2)
        for x, h in ((76, 22), (104, 20), (330, 21), (354, 23)):
            p.tongs(c, x, 84, h, 12)
        p.ingots(c, 66, 121, 3, IRON, 28, 9, 1); p.ingots(c, 366, 121, 3, IRON, 28, 9, 1)
        p.ingots(c, 109, 120, 2, ramp("5a2c14 94501c d08040 f4b880"), 26, 8); p.ingots(c, 323, 120, 2, ramp("6c5c2c a8904c dcc880 fff4c4"), 26, 8)
        T.lamps += [(66, 107, 56, (1, .5, .2), .55, 30), (366, 107, 56, (1, .5, .2), .55, 30)]
        for x, y in ((90, 121), (342, 121)):  # a trough of water by the work
            c.box(x - 13, y - 10, x + 13, y, P.TIMBER, 24, .50, "h", .4, 4, .3); c.box(x - 12, y - 11, x + 12, y - 9, ramp("0c1420 1c3040 3c6070 90c0c8"), 25, .5, None, 0, 0, .1, 1)
            for k in (-9, 9):
                c.box(x + k - 1, y - 10, x + k + 1, y, IRON, 27, .56, None, 0, 0, .3, .8)
        Q.sword(c, 98, 98, 88, 116, 22, 2.6, 6)
    elif god == "pellwick":
        mk = ((58, 74, "d8d0c0 fffaf0", False), (122, 72, "2c7a34 74dc60", True), (312, 72, "a83078 f490cc", True), (374, 74, "b87c20 ffdc78", False))
        for x, y, col, sad in mk:
            a, b = col.split()
            m, n = ramp(a)[0], ramp(b)[0]
            p.mask(c, x, y, np.array([m * .4, m * .7, m, (m + n) / 2, n]), 12, sad)
        P.casket(c, 100, 121, 20, 13)
        p.coinheap(c, 110, 109, 7, 4, 28, 3)
        p.coinheap(c, 124, 121, 10, 5, 26, 4); p.coinheap(c, 326, 121, 15, 8, 26, 5)
        for x, n in ((312, 8), (319, 5)):
            p.coinstack(c, x, 119, n, 24, 4, x)
        # somebody else's candlesticks
        c.lathe(333, [(101, 2), (102, 3), (104, 1.2), (111, 1.4), (113, 2.6), (115, 4.6)], SILVER, 40, .6, 1)
        c.lathe(116, [(106, 4), (109, 3.6), (112, 1.2), (116, 1.2), (118, 3.6)], GOLD, 42, .6, 1)
        T.glints += [((110, 106), .2), ((326, 112), .6), ((333, 102), .85)]
    elif god == "korrath":
        p.rack(c, 114, 119, 46, 14); p.rack(c, 318, 119, 46, 14)
        p.warshield(c, 74, 120, 14, 22, p.RED, GOLD, 1); p.warshield(c, 57, 121, 13, 30, p.RED, GOLD, 0)
        p.warshield(c, 358, 120, 14, 22, p.RED, GOLD, 1); p.warshield(c, 375, 121, 13, 30, p.RED, GOLD, 2)
        p.drum(c, 94, 121, 9, 14, 24)
        c.lathe(339, [(108, 7), (110, 7.4), (120, 7)], P.TIMBER, 22, .5, .1, 0, "wood", .4, 3); p.helm(c, 339, 108, 26)
        for x in (19, 413):
            Q.shield(c, x, 98, 16, 21, p.RED, ramp("3a3030 6c5c58 a89890 dcd0c4"), 20)
        T.glints += [((114, 73), .3), ((318, 74), .75), ((339, 98), .1)]
    elif god == "morvaine":
        for x, y, sx in ((132, 42, -1), (48, 42, 1), (300, 42, 1), (384, 42, -1)):
            p.web(c, x, y, 1, 20, sx, 14, .45)
        # niches of urns along the dado
        for x, h in ((92, 22), (342, 24)):
            c.lathe(x, [(121 - h - 5, .8), (121 - h - 3, 2), (121 - h - 1, 4.4), (121 - h, 5.4), (121 - h + 2, 4), (121 - h + 6, 7.6), (121 - h + 11, 7), (117, 3), (119, 5), (121, 5.6)], ramp("1c1c2a 34344a 565672 82829e b4b4cc e0e0f0"), 24, .56, .8, 0, "x", .1, 3)
            for s in (-1, 1):
                ring(c, x + s * 8, 121 - h + 6, 1.8, 3, SILVER, 27, .56, 0, g=1)
            crest(c, x, 121 - h + 9, ("5.5", "555", ".5."), SILVER, 40)
        S = (.52, 1.0, .78)
        for x, y, h in ((57, 119, 19), (65, 121, 13), (73, 120, 16), (79, 122, 8), (113, 120, 20), (120, 122, 10), (313, 121, 14), (321, 119, 21), (357, 120, 17), (365, 121, 23), (372, 122, 10), (16, 120, 14), (416, 120, 17)):
            wax(c, T, A, x, y, h, S, .46, 20 + (y - 118) * 3)
        p.skull(c, 382, 123, 40, 1.0, p.SKULL, (150, 255, 206), -1); p.skull(c, 105, 122, 38, .9)
        p.bone(c, 328, 121, 338, 124, 40); p.bone(c, 86, 125, 97, 123, 40)
        for x, y, a in ((334, 126, .4), (100, 126, 2.6), (350, 124, 2.8)):
            p.rose(c, x, y, 40, ramp("3c0c18 701c2c a83c48 d87880"), a)


def back_tall(c, god, A, T):
    d = T.d
    if god == "none":
        p.web(c, 15, 76, 1, 24, 1, 14); p.web(c, 129, 76, 1, 18, -1, 14)
        for hx in A.hangs:
            c.tube([(hx - 10, 58), (hx + 10, 58 + (4 if hx > 72 else 0))], 2, IRON, 12, .5, .4)
        p.rubble(c, 24, 224, 12, 7, d["pil"], 1, 14); p.rubble(c, 122, 224, 11, 8, d["pil"], 2, 14)
        for x, h, s in ((16, 9, 1), (44, 6, 2), (104, 6, 3), (128, 8, 4)):
            p.tuft(c, x, 222, p.IVY, 5, h, s, 24)
    elif god == "solenne":
        p.sheaf(c, 24, 224, 34, 18, -.04, 1); p.sheaf(c, 121, 224, 34, 18, .04, 2)
    elif god == "aurel":
        for x in range(16, 130, 4):
            c.ball(x, 28 + (x - 72) ** 2 * .011, 1.1, 1.1, GOLD, 12, .7, 1)
        for x, y, n in ((18, 222, 9), (26, 224, 5), (127, 222, 11), (119, 224, 6), (44, 221, 4), (101, 221, 5)):
            p.coinstack(c, x, y, n, 24, 4, x)
        p.coinheap(c, 34, 224, 8, 5, 26, 2); p.coinheap(c, 111, 224, 7, 5, 26, 3)
        T.glints += [((18, 204), .1), ((127, 200), .5)]
    elif god == "meridane":
        p.coral(c, 19, 223, 21, 1, 18); p.coral(c, 126, 223, 23, 4, 18, ramp("6a3410 b8641c f49c40 ffd488")); p.fan(c, 36, 224, 10, 24); p.fan(c, 108, 224, 10, 24, ramp("5a3a64 906494 cca0c4 f0d0e4 fff4fa"))
    elif god == "varkhul":
        p.ingots(c, 26, 224, 3, IRON, 28, 8, 1); p.ingots(c, 119, 224, 3, IRON, 28, 8, 1)
        T.lamps += [(26, 210, 56, (1, .5, .2), .5, 28), (119, 210, 56, (1, .5, .2), .5, 28)]
    elif god == "pellwick":
        p.coinheap(c, 24, 224, 10, 5, 26, 4); p.coinstack(c, 40, 222, 6, 24, 4, 3); p.coinheap(c, 122, 224, 9, 6, 26, 5)
        for x, y, col, sad in ((26, 158, "b87c20 ffdc78", False), (118, 158, "a83078 f490cc", True)):
            a, b = col.split()
            m, n = ramp(a)[0], ramp(b)[0]
            p.mask(c, x, y, np.array([m * .4, m * .7, m, (m + n) / 2, n]), 12, sad)
    elif god == "korrath":
        p.warshield(c, 25, 224, 13, 24, p.RED, GOLD, 1); p.warshield(c, 119, 224, 13, 24, p.RED, GOLD, 2)
        for s, x in ((1, 26), (-1, 118)):  # spears crossed on the wall
            Q.sword(c, x - 7, 176, x + 7, 146, 14, 2.8, 7); Q.sword(c, x + 7, 176, x - 7, 146, 15, 2.8, 7)
    elif god == "morvaine":
        S = (.52, 1.0, .78)
        p.web(c, 15, 76, 1, 24, 1, 14, .45); p.web(c, 129, 76, 1, 20, -1, 14, .45)
        for x, y, h in ((17, 222, 17), (24, 224, 11), (43, 222, 14), (101, 222, 12), (120, 224, 20), (127, 222, 13)):
            wax(c, T, A, x, y, h, S, .46, 22)


# ------------------------------------------------------------------------------------------------ in front, and on the altar

def front(c, god, A, T):
    m, a = A.cx, T.altar + 3
    zf_ = lambda y: zf(A, y)
    if not A.tall:
        if god == "none":
            p.rubble(c, 146, 128, 7, 5, T.d["pil"], 8, 36); p.rubble(c, 290, 131, 9, 5, T.d["pil"], 9, 40)
            for x, y, h, s in ((130, 130, 6, 11), (302, 127, 5, 12), (70, 134, 6, 13), (386, 136, 7, 14), (250, 143, 5, 15)):
                p.tuft(c, x, y, p.IVY, 4, h, s, zf_(y) + 4)
            c.ball(98, 129, 11, 1.6, ramp("26361c 445a2c 6a823e"), 38, .4, 0, 0, .5, 2)
        elif god == "solenne":
            p.fruit(c, 147, 129, 17, 9, 38); p.fruit(c, 285, 129, 17, 9, 38)
            P.pot(c, 128, 126, 14, 6, True, P.CLAY, 32); P.pot(c, 304, 126, 14, 6, True, ramp("4a3a20 7c6434 b4985c e0cc94 fff0cc"), 32)
        elif god == "aurel":
            p.coinheap(c, 147, 129, 12, 7, 36, 11); p.coinheap(c, 286, 129, 13, 8, 36, 12)
            p.coinstack(c, 134, 124, 6, 30, 4.2, 5); p.coinstack(c, 298, 124, 8, 30, 4.2, 6)
            p.ingots(c, 94, 130, 2, GOLD, 42, 9); p.ingots(c, 352, 131, 2, GOLD, 42, 9)
            for x, y in ((112, 134), (70, 131), (316, 135), (330, 129), (378, 133), (128, 139)):
                c.ball(x, y, 2, 1.1, GOLD, zf_(y) + 2, .8, 1)
            T.glints += [((147, 122), .35), ((286, 121), .9)]
        elif god == "meridane":
            p.starfish(c, 100, 131, 44); p.starfish(c, 320, 134, 50, ramp("5a1c4c 98387c dc78b4 ffc4e4")); p.whelk(c, 146, 129, 40, 1.1); p.whelk(c, 372, 130, 42, .9, ramp("5a5a6c 9494a4 ccccd0 fcf8f0"))
            c.ball(288, 126, 4, 3.8, p.PEARL, 40, .66, 1, .15)
        elif god == "varkhul":
            p.hammer(c, 140, 127, 0, 36, 8); c.tube([(141, 127), (127, 130)], 2.4, P.OAK, 36, .6)
            p.ingots(c, 290, 130, 2, IRON, 38, 9)
        elif god == "pellwick":
            p.die(c, 58, 126, 14, 5, 3, 6, 34, None, (190, 30, 60)); p.die(c, 80, 130, 13, 2, 6, 4, 42)
            p.die(c, 350, 127, 14, 6, 1, 5, 36)
            for k, s in enumerate("shdc"):
                p.card(c, 372 + k * 5, 127, -.42 + k * .26, s, 11, 17, 36 + k)
            for x, y, w in ((148, 128, 9), (290, 129, 11)):
                p.coinheap(c, x, y, w, 5, 36, x)
            for x, y in ((104, 133), (118, 128), (128, 137), (306, 134), (322, 128), (334, 137), (98, 140), (392, 134)):
                c.ball(x, y, 2, 1.1, GOLD, zf_(y) + 2, .8, 1)
        elif god == "korrath":
            p.drum(c, 146, 129, 8, 12, 36); p.helm(c, 288, 129, 38, p.STEEL, p.RED, 1.05)
            Q.sword(c, 104, 127, 130, 133, 42, 3, 7)
            for q in range(5):
                c.tube([(312 + q * 2.6, 131 - q % 2), (333 + q * 2.6, 127 - q % 2)], 1.3, P.PALE, 40 + q, .6); c.tube([(312 + q * 2.6, 131 - q % 2), (315 + q * 2.6, 130 - q % 2)], 2.4, p.RED, 41 + q, .6)
        elif god == "morvaine":
            S = (.52, 1.0, .78)
            for x, y, h in ((143, 128, 13), (150, 131, 8), (283, 131, 9), (290, 128, 15)):
                wax(c, T, A, x, y, h, S, .46, zf_(y) + 6)
            for x, y, q in ((128, 131, .3), (302, 132, 2.7), (270, 143, .2)):
                p.rose(c, x, y, zf_(y) + 4, ramp("5a1020 961c34 cc3c50 ee7c84"), q)
    # the altar: two candles, and what has been left between them
    z = 54
    if god == "none":
        for x, h in ((-25, 3), (24, 2)):
            p.wax(c, m + x, a, h, z, 2, ramp("4c4c54 7c7c80 a8a8a4 ccccc4"))
        c.ball(m + 8, a - 1, 3.6, 1.6, P.CLAY * .7, z, .4); c.dots([(m + 7, a - 2), (m + 9, a - 2)], P.CLAY[0], z)  # a bowl nobody fills
        p.rubble(c, m - 8, a, 6, 3, T.d["pil"], 5, z)
        return
    lampcol = {"meridane": (.6, .95, 1.0), "pellwick": (.6, 1.0, .5), "morvaine": (.52, 1.0, .78)}.get(god, PALEGOLD)
    for x, h in ((-29, 9), (-24, 6), (24, 6), (29, 9)):
        if god == "pellwick" and A.tall and x == 24:
            continue  # the cat's place
        wax(c, T, A, m + x, a, h, lampcol, .30, z, 1.5, None if god != "korrath" else ramp("4c1014 8c2420 cc4c34 f49470"))
    if god == "solenne":
        p.bread(c, m - 15, a, z); c.ball(m + 15, a - 2, 2.6, 2.6, ramp("5a1010 a82020 dc4a34 f89468"), z, .64, .5); c.ball(m + 19, a - 1.6, 2.2, 2.2, ramp("7a3c0c c86c18 f4a440 ffdc90"), z + 1, .64, .5)
        for k in (-4, 0, 4):
            c.ball(m + k, a - 2 - (k == 0), 2, 1.8, (p.ROSE, ramp("d0b8a0 f4e8d8 ffffff"), ramp("a4581c e09024 fcc83c"))[k // 4 + 1], z + 4, .66)
            c.ball(m + k + 2, a - .6, 1.4, 1, p.LEAF, z + 3, .6)
    elif god == "aurel":
        p.coinstack(c, m - 16, a, 4, z, 3, 1); p.coinstack(c, m + 15, a, 3, z, 3, 2); p.coinheap(c, m, a, 7, 4, z, 7)
        p.gem(c, m + 1, a - 3, ramp("5a0c1c c0203c ff6c7c ffd4d8"), z + 10, 2)
    elif god == "meridane":
        p.fan(c, m, a, 7, z, p.SHELL); c.ball(m, a - 2, 2.2, 2.2, p.PEARL, z + 8, .74, 1, .2); p.whelk(c, m + 15, a, z, .7); p.starfish(c, m - 15, a - 1.6, z, None, .8)
    elif god == "varkhul":
        p.ingot(c, m - 14, a, GOLD, z, 9); p.ingot(c, m + 14, a, p.STEEL, z, 9); c.tube([(m - 5, a - 2), (m + 5, a - 1)], 2, P.OAK, z + 2, .6); c.box(m - 7, a - 5, m - 3, a, IRON, z + 4, .6, None, 0, 0, .34, 1)
    elif god == "pellwick":
        for k, s in enumerate("hs"):
            p.card(c, m - 15 + k * 4, a, -.25 + k * .5, s, 6, 8, z + k)
        p.coinheap(c, m, a, 6, 3, z, 7)
        if not A.tall:
            p.die(c, m + 15, a, 6, 1, 2, 3, z)
    elif god == "korrath":
        Q.sword(c, m - 17, a - 2, m + 17, a - 1, z + 2, 2.8, 7); p.gem(c, m, a - 4, ramp("5a0c1c c0203c ff6c7c ffd4d8"), z + 6, 2)
    elif god == "morvaine":
        p.skull(c, m, a, z + 2, .82, p.SKULL, (150, 255, 206), 0)
        p.rose(c, m - 13, a - 1, z + 2, p.ROSE, 3.0, 6); p.rose(c, m + 14, a - 1, z + 2, p.ROSE, .2, 6)


# ------------------------------------------------------------------------------------------------ what stirs

SIGN = {
    "solenne": ("........5........", "...4....5....4...", "....5...6...5....", ".4...5.....5...4.", "..5...45554...5..", "....455666554....", "...45566666554...", "...556k666k655...", "5566.5666665.5665", "...5566k6k6655...", "...45566k66554...", "....455666554....", "..5...45554...5..", ".4...5.....5...4.", "....5...6...5....", "...4....5....4...", "........5........"),
    "aurel": ("......55555......", "....556666655....", "...56654445665...", "..565443234.565..", ".5653k33633k3565.", ".564333366633465.", "5654336666663k565", "565333663633k3465", "56533336666333465", "565333336366k3465", "5654k366366633565", ".56433666663k465.", ".565k3336333.565.", "..5654k3k34.565..", "...56654445665...", "....556666655....", "......55555......"),
}
LANTERNS = [ramp("1c4c1c 2c9c38 6cec60 dcffb8"), ramp("7a3c0c d08020 ffd060 fff8d0"), ramp("5c1048 b82c94 ff74d0 ffdcf4"), ramp("28307c 4c68d8 94b4ff e8f0ff")]
RAVEN = {False: (292, 32), True: (120, 0)}


def move(c, god, A, T, t):
    d = T.d
    T.glow = []
    yt, h, w = (25, 50, 36) if not A.tall else (56, 46, 21)
    if god in ("solenne", "aurel"):
        for i, x in enumerate(A.hangs):
            cloth(c, x, yt, w, h, d["cloth"], GOLD, t, i * .37, (CREST if A.tall else SIGN)[god], 2.4, "point", 12, i + 1)
            if not A.tall:
                for s in (-1, 1):  # tassels
                    q = 1.2 * math.sin(TAU * (t + i * .37 + .1))
                    c.tube([(x + s * (w / 2 + 3), yt), (x + s * (w / 2 + 3) + q * .5, yt + 9)], 1, GOLD, 15, .6, .8); c.lathe(x + s * (w / 2 + 3) + q, [(yt + 9, 1.6), (yt + 11, 1.2), (yt + 16, 2.2)], GOLD, 15, .62, .6)
    elif god == "meridane":
        for i, x in enumerate(A.hangs):
            p.net(c, x, yt, w + 2, h + 2, t, i * .4, 13)
        for j, (x, y, hh, s) in enumerate(((50, 120, 40, 1), (131, 121, 34, 2), (302, 121, 38, 3), (383, 120, 46, 4), (28, 121, 30, 5), (404, 121, 34, 6)) if not A.tall else ((17, 226, 46, 1), (128, 226, 52, 2), (23, 227, 30, 3), (121, 227, 26, 4))):
            p.kelp(c, x, y - hh, y, s, t, 28 + j % 2)
    elif god == "varkhul":
        for i, x in enumerate(A.hangs):
            for j, dx in enumerate((-10, 10)):
                y1 = yt + (38 if not A.tall else 40) + (7 if (i + j) % 2 else 0)
                px, py = p.chain(c, x + dx * (1 if not A.tall else .7), 4 if not A.tall else 34, y1, t, i * .3 + j * .4, 14, ramp("1c1a1e 3a363c 645e64 948c90 c8c0c0 f4ece8"))
                if (i + j) % 2 == 0 and not A.tall:  # a link of the work still hangs from it
                    ring(c, px + 3, py + 17, 3, 5, HOTIRON, 17, .6, 0, False, 1.1, .6)
                    T.glow.append((px + 3, py + 17, 40, (1, .5, .2), .22, 22))
    elif god == "pellwick":
        T.lit_ = []
        for i, x in enumerate(A.hangs):
            if not A.tall:
                p.string(c, x - 42, 26, x + 42, 24, 8, 5, t, i * .3, LANTERNS, T.glow, 20)
                p.string(c, x - 42, 41, x + 42, 43, 9, 5, t, i * .3 + .4, LANTERNS[::-1], T.glow, 24, .92)
        if A.tall:
            p.string(c, 14, 52, 130, 52, 10, 8, t, .1, LANTERNS, T.glow, 20, .9)
            p.string(c, 14, 68, 46, 92, 5, 3, t, .4, LANTERNS[::-1], T.glow, 22, .9); p.string(c, 98, 92, 130, 68, 5, 3, t, .7, LANTERNS, T.glow, 22, .9)
        p.cat(c, *((292, 126, t, 44) if not A.tall else (A.cx + 14, T.altar + 4, t, 58)))
    elif god == "korrath":
        for i, x in enumerate(A.hangs):
            banner(c, x, A, t, i * .31, d)
    elif god == "morvaine":
        for i, x in enumerate(A.hangs):
            cloth(c, x, yt - 2, w + 4, h + 4, d["cloth"], None, t, i * .43, CREST[god] if not A.tall else None, 3.0, "rags", 12, i + 2, .30, True, SILVER, .92)
        if not A.tall:
            p.raven(c, 342, 92, t, 44, -1)
        else:
            pass
    elif god == "none":
        x, y = A.hangs[0], yt - 1
        cloth(c, x - 4, y, 13 if not A.tall else 9, 30, ramp("1c1c24 30303a 484850 62626a"), None, t, .2, None, 2.2, "rags", 12, 4, .34, False)
        bird(c, T, A, t)


HOTIRON = ramp("3c140c 8c2c10 e0601c ffb048 fff0b0")


def bird(c, T, A, t):
    """A robin has the brazier now."""
    x, y = T.bowls[1][0] - 4, T.bowls[1][1] - 1
    hop = max(0, math.sin(TAU * (t * 4))) * 2.4 if .55 < t < .80 else 0
    look = 1 if t < .3 or t > .8 else -1
    x += 5 * (max(0, min(1, (t - .55) / .25))) if t < .9 else 5 * (1 - (t - .9) / .1)
    y -= hop + (2.4 * math.sin(math.pi * (t - .9) / .1) if t > .9 else 0)
    r = ramp("2a2018 4e3c2c 7c6448 ac9068")
    c.tube([(x - look * 2, y - 3), (x - look * 6, y - 2)], [2.4, 1], r, 74, .5)
    c.ball(x, y - 3.4, 3, 2.8, r, 74, .6); c.ball(x + look * 1.2, y - 3, 2, 2.2, ramp("7a2c10 c8581c f08c3c"), 77, .62)
    c.ball(x + look * 1, y - 6.4, 2, 1.9, r, 76, .66)
    c.dots([(x + look * 3, y - 6)], (220, 180, 80), 78); c.dots([(x + look * 1.6, y - 7)], (10, 8, 8), 79)
    c.dots([(x - 1, y), (x + 1, y)], (120, 84, 50), 76)


def banner(c, x, A, t, ph, d):
    """A war banner on its pole, streaming both ways from it as before."""
    y0, y1 = (16, 90) if not A.tall else (40, 112)
    w = 32 if not A.tall else 13
    for s in (-1, 1):
        s_ = c.reg(x + (0 if s > 0 else -w - 4), y0 - 2, x + (w + 4 if s > 0 else 0), y0 + 44)
        sl, X, Y = s_
        q = np.abs(X - x) / w
        lift = 3.4 * q * wave(q * .9 - t * 2 + ph) + 1.4 * q * wave(q * 2 - t * 3 + ph) + 3 * q * q
        v = (Y - y0 - 5 - lift) / (28 if not A.tall else 30)
        end = 1 - .22 * (1 - np.abs(v * 2 - 1))  # swallow-tailed
        on = (v >= 0) & (v <= 1) & (q <= end)
        f = wave(q * 1.5 - t * 2 + ph + v * .12)
        tone = .56 + .20 * f - .12 * q + (vn(X * .9, Y * .9, 6) - .5) * .12
        col = pick(d["cloth"], tone)
        edge = (v < .07) | (v > .93) | (end - q < .07)
        band = np.abs(np.abs(v - .5) - .27) < .035
        col = np.where((edge | band)[..., None], pick(GOLD, tone + .04), col)
        rn = on & ~edge & (vn(X * .5 + s * 9, Y * .5, 8) > .88) & (q > .3)  # cut about
        c.put(sl, on & ~rn, col, np.stack([-.4 * wave(q * 1.5 - t * 2 + ph + v * .12 + .25) * s, 0 * q, np.ones_like(q)], -1), 14 + f * 2, .12)
        if not A.tall:
            cx = x + s * w * .52
            k = .52
            cy = y0 + 19 + 3.4 * k * math.sin(TAU * (k * .9 - t * 2 + ph)) + 1.4 * k * math.sin(TAU * (k * 2 - t * 3 + ph)) + 3 * k * k
            for j, row in enumerate(CREST["korrath"]):
                for i, ch in enumerate(row):
                    if ch not in ". k":
                        c.dots([(cx + i - 4, cy + j - 4)], GOLD[min(5, int(ch) - 1)], None, 0, .6)
    c.tube([(x, y0 - 2), (x, y1 + (8 if not A.tall else 0))], 3, P.TIMBER, 18, .6, 0, 0, .3, 3)
    for y in range(y0 + 38, y1, 9):
        c.box(x - 1, y, x + 1, y + 1, GOLD, 21, .6, None, 0, 0, .2, 1)
    c.poly([(x, y0 - 12), (x + 3.4, y0 - 5), (x, y0 - 1), (x - 3.4, y0 - 5)], GOLD, 20, .66, None, 0, 0, .4, 1)
    c.ball(x, y0, 2.6, 2.2, GOLD, 21, .7, 1)
    q = 1.4 * math.sin(TAU * (t + ph))
    for s in (-1, 1):  # cords
        c.tube([(x, y0 + 1), (x + s * 3 + q, y0 + 38), (x + s * 4 + q * 1.4, y0 + 46)], .95, GOLD, 21, .6, .8); c.lathe(x + s * 4 + q * 1.4, [(y0 + 46, 1.4), (y0 + 51, 2)], GOLD, 21, .6, .6)
    if not A.tall:
        c.lathe(x, [(y1 + 6, 3), (y1 + 9, 5)], IRON, 18, .5, .8)


def lights(god, A, T, t):
    out = list(T.glow)
    if god == "morvaine" and hasattr(T, "cold"):
        out.append((T.cold[0], T.cold[1], 84, (.52, 1.0, .78), .85 * (1 + .08 * math.sin(TAU * t * 3)), 54))
    if god == "varkhul":
        for i, (x, y, k) in enumerate(cracks(A)[1]):
            out.append((x, y, zf(A, y) + 12 if y > A.fl else 14, (1, .46, .16), k * (.8 + .3 * math.sin(TAU * (t + i * .3))), 30))
    return out


_CR = {}


def cracks(A):
    """Varkhul's fire under the floor and behind the wall: where it shows."""
    if A.tall in _CR:
        return _CR[A.tall]
    w, h = A.size
    m = np.zeros((h, w))
    q = rnd("cracks", A.tall)
    spots = []
    if not A.tall:
        starts = [(70, 128, 1, 0), (112, 137, 1, 0), (300, 134, 1, 0), (346, 129, 1, 0), (18, 130, 1, 0), (392, 137, 1, 0), (62, 40, 0, 1), (120, 52, 0, 1), (152, 60, 0, 1), (284, 46, 0, 1), (306, 60, 0, 1), (374, 38, 0, 1), (20, 60, 0, 1), (414, 54, 0, 1)]
    else:
        starts = [(24, 232, 1, 0), (110, 240, 1, 0), (40, 242, 1, 0), (24, 130, 0, 1), (122, 118, 0, 1), (48, 60, 0, 1), (100, 50, 0, 1), (20, 176, 0, 1), (124, 172, 0, 1)]
    for x, y, fx, fy in starts:
        spots.append((x + 12 * fx, y + 8 * fy, .34 if fx else .22))

        def go(px, py, n, k):
            for i in range(n):
                nx = px + (q.uniform(2, 5) if fx else q.uniform(-3, 3))
                ny = py + (q.uniform(-1.8, 1.8) if fx else q.uniform(2, 4.4))
                for s in range(12):
                    a, b = int(px + (nx - px) * s / 12 + .5), int(py + (ny - py) * s / 12 + .5)
                    if 0 <= a < w and 0 <= b < h:
                        m[b, a] = max(m[b, a], k * (1 - .6 * i / n))
                if q.random() < .3 and k > .5:
                    go(nx, ny, n // 2, k * .7)
                px, py = nx, ny
        go(x, y, 8 if fx else 6, 1.0)
    _CR[A.tall] = m, spots
    return _CR[A.tall]


def wash(rgb, c, god, A, T, t):
    """Light that lies on things: caustics, the fire in the cracks, mist."""
    X, Y = T.X, T.Y
    if god == "meridane":
        # sunlight through water, crawling over wall and floor; the loop's end meets its start
        def net(u, v, a):
            return vn(u + 1.6 * math.cos(TAU * a), v + 1.6 * math.sin(TAU * a), 3)
        up = Y < A.fl
        s = np.where(up, 1.0, 1.0)
        a = net(X * .085 * s, Y * np.where(up, .10, .24), t); b = net(X * .085 * s + 40, Y * np.where(up, .10, .24) + 17, -t)
        k = np.clip(1 - np.abs(a - b) * 9, 0, 1)
        k = k * k * np.where(up, np.clip((Y - 20) / 90, 0, 1) * .5 + .12, .85) * (c.z < 30 + 60 * ~up) * (1 - np.clip(c.e, 0, 1))
        rgb = rgb + (k * 58)[..., None] * np.array((.62, 1.0, .96))
        g = (wave(Y * .33 + X * .021 + t * 2) * wave(X * .043 - Y * .11 - t) > .72) & T.floor  # glitter on the shallows
        rgb = rgb + (g * 46)[..., None] * np.array((.8, 1.0, 1.0))
    elif god == "varkhul":
        m, _ = cracks(A)
        on = (m > 0) & ((T.floor) | ((Y < A.fl - 2) & (c.z < 9) & ~T.figure & (c.e < .1) & (np.sqrt((X - A.win[0]) ** 2 + (Y - A.win[1]) ** 2) > A.win[2] + 11)))
        beat = .74 + .26 * wave(t * 1.0 + X * .013 + 0 * Y)
        k = (m * beat * on)[..., None]
        rgb = rgb * (1 - np.clip(k * 1.2, 0, 1)) + pick(p.HOT, np.clip(m * beat * .68, 0, 1)) * np.clip(k * 1.2, 0, 1)
        halo = np.zeros_like(m)
        for dx, dy, w in ((1, 0, .30), (-1, 0, .30), (0, 1, .30), (0, -1, .30), (2, 0, .12), (-2, 0, .12), (0, 2, .12), (0, -2, .12)):
            halo = np.maximum(halo, w * np.roll(np.roll(m * on, dy, 0), dx, 1))
        rgb = rgb + (halo * beat * (m <= 0) * 200)[..., None] * np.array((1.0, .42, .12))
    elif god == "morvaine":
        # a low mist over the flags
        for s, (sp, hh, k) in enumerate(((1, 11, .30), (-1, 7, .24))):
            u = X / A.size[0]
            f = vn((u + sp * t) % 1 * 0 + 6 * wave(u + sp * t + .3 * s) * .5 + X * .02, Y * .11 + s * 9, 5 + s)
            band = np.clip(1 - np.abs(Y - A.fl - 8 - 7 * s) / (hh + 9 * f), 0, 1)
            near = np.clip((zf(A, A.fl + 14 + 9 * s) - c.z) / 14, 0, 1)
            a = (band * f * k * near)[..., None]
            rgb = rgb * (1 - a) + np.array((150, 190, 184.)) * a
    return rgb


# ------------------------------------------------------------------------------------------------ on top

def fall(d, T, A, t, n, col, sway=8, turns=1, size=0, a=220, off=0, y0=0, wide=None):
    """Things drifting down the whole hall, each once a loop (or `turns` times)."""
    w, h = A.size
    for i in range(n):
        u, v, ph, s = T.bits[(i + off) % 90]
        k = (v + t * turns) % 1
        x = (u * w + sway * math.sin(TAU * (k * 1.5 + ph)) + (i * 37) % w) % w
        y = y0 + k * (A.fl + 26 - y0)
        q = a if k < .86 else a * (1 - k) / .14
        q *= min(1, k * 8)
        flip = math.sin(TAU * (t * 4 + ph))
        cc = col[i % len(col)]
        if size and flip > 0:
            d.line((x, y, x + 1, y + (1 if flip > .6 else 0)), fill=cc + (int(q),))
        else:
            d.point((x, y), fill=cc + (int(q),))


def over(d, god, A, T, t):
    w, h = A.size
    if god == "none":
        fall(d, T, A, t, 5, [(150, 116, 60), (124, 84, 46)], 16, 1, 1, 230)
    elif god == "solenne":
        fall(d, T, A, t, 26 if not A.tall else 16, [(255, 230, 140), (250, 200, 96), (255, 250, 214)], 10, 1, 1, 220)
        fly = ((104, 88, 26, 9, 0, (255, 244, 214)), (330, 84, 24, 11, .5, (255, 178, 84)), (150, 60, 18, 8, .25, (255, 220, 236))) if not A.tall else ((26, 178, 9, 10, 0, (255, 244, 214)), (118, 168, 9, 12, .5, (255, 178, 84)))
        for x, y, rx, ry, ph, col in fly:  # butterflies
            px, py = x + rx * math.sin(TAU * (t + ph)), y + ry * math.sin(TAU * (2 * t + ph)) + 2 * math.sin(TAU * (5 * t + ph))
            open_ = math.sin(TAU * (t * 12 + ph)) > -.1
            d.point([(px, py), (px, py + 1)], fill=(60, 36, 20))
            if open_:
                d.point([(px - 1, py - 1), (px - 2, py - 2), (px - 2, py - 1), (px + 1, py - 1), (px + 2, py - 2), (px + 2, py - 1), (px - 1, py), (px + 1, py), (px - 1, py + 1), (px + 1, py + 1)], fill=col)
            else:
                d.point([(px, py - 1), (px, py - 2), (px + 1, py - 1)], fill=col)
    elif god == "aurel":
        fall(d, T, A, t, 22 if not A.tall else 14, [(255, 224, 120), (255, 246, 190), (240, 186, 70)], 6, 1, 0, 230)
    elif god == "meridane":
        cols = ((76, 0), (124, .3), (308, .55), (356, .8), (150, .45), (284, .15)) if not A.tall else ((20, 0), (38, .4), (106, .7), (126, .2))
        for j, (x, ph) in enumerate(cols):  # strings of bubbles
            for q in range(4):
                k = (t + ph + q * .25 + T.bits[j * 4 + q][0] * .1) % 1
                px, py = x + 3 * math.sin(TAU * (k * 3 + q * .3)), A.fl - 2 - k * (A.fl - 24)
                r = 1 + (q + j) % 2 + k * .6
                a = int(200 * min(1, (1 - k) * 4))
                d.ellipse((px - r, py - r, px + r, py + r), outline=(190, 246, 250, a)); d.point((px - r * .4, py - r * .4), fill=(255, 255, 255, a))
        for j, (y, ph, dirn) in enumerate(((62, 0, 1), (70, .08, 1), (54, .5, -1)) if not A.tall else ((150, 0, 1), (90, .5, -1))):  # small fish, going by
            k = (t + ph) % 1
            px = (-14 + k * (w + 28)) if dirn > 0 else (w + 14 - k * (w + 28))
            py = y + 5 * math.sin(TAU * (2 * k + ph))
            col = ((255, 170, 96), (255, 214, 120), (190, 226, 255))[j]
            f = 1 if math.sin(TAU * (t * 14 + ph)) > 0 else 0
            if not A.cx - 46 < px < A.cx + 46:
                d.line((px - 2, py, px + 2, py), fill=col); d.line((px - 1, py - 1, px + 1, py - 1), fill=col); d.point((px, py + 1), fill=tuple(int(v * .8) for v in col))
                d.point([(px - dirn * 3, py - f), (px - dirn * 4, py - 1), (px - dirn * 4, py + 1)], fill=tuple(int(v * .9) for v in col)); d.point((px + dirn, py), fill=(20, 30, 50))
    elif god == "varkhul":
        for i in range(34 if not A.tall else 22):  # embers off the cracks
            u, v, ph, s = T.bits[i]
            k = (v + t * (2 if s > .5 else 1)) % 1
            x, y = u * w + 6 * math.sin(TAU * (k * 1.4 + ph)), A.fl + 24 - k * (A.fl - 6)
            if math.sin(TAU * (k * 5 + ph)) > -.3:
                d.point((x, y), fill=(255, int(200 - 110 * k), int(90 - 70 * k), int(240 * (1 - k))))
    elif god == "pellwick":
        for i in range(16 if not A.tall else 10):  # fireflies
            u, v, ph, s = T.bits[i]
            x = u * w + 12 * math.sin(TAU * (t + ph)) + 5 * math.sin(TAU * (2 * t + v)); y = 30 + v * (A.fl - 24) + 8 * math.sin(TAU * (t + ph * 3))
            k = .5 + .5 * math.sin(TAU * (t * (2 if i % 2 else 3) + s))
            if k > .3:
                a = int(255 * k)
                d.point((x, y), fill=(236, 255, 140, a)); d.point([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], fill=(150, 240, 80, a // 3))
    elif god == "korrath":
        for i in range(30 if not A.tall else 20):
            u, v, ph, s = T.bits[i]
            k = (v + t * (2 if s > .6 else 1)) % 1
            x, y = u * w + 26 * k + 5 * math.sin(TAU * (k * 1.4 + ph)), A.fl + 10 - k * (A.fl - 10)
            if math.sin(TAU * (k * 6 + ph)) > -.2:
                d.point((x % w, y), fill=(255, int(170 - 100 * k), int(80 - 50 * k), int(230 * (1 - k))))
    elif god == "morvaine":
        fall(d, T, A, t, 40 if not A.tall else 26, [(196, 194, 208), (150, 148, 166), (226, 224, 236)], 9, 1, 0, 190)
        fall(d, T, A, t, 4, [(190, 50, 70), (150, 34, 54)], 14, 1, 1, 230, 60)
