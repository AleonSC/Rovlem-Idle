"""Devotion's living temple (living_devotion.py): the eight statues, standing at (x, y), carved in the round. The same gods as the still's
(devotion_statues.py), in much the same poses. Heights are up from the feet."""

import math

import numpy as np

from . import living_crafting_props as P
from . import living_questing_props as Q
from .living_crafting_kit import TAU, pick, ramp, vn
from .living_devotion_kit import GOLD, IRON, SILVER, arm, crest, drape, head, ring, rnd, stoneface, turn
from .living_questing_props import wave

Z = 30
ROSE = ramp("5a1020 961c34 cc3c50 ee7c84 ffc0c0")
LEAF = ramp("16301c 28502a 41763a 66a04c 9ccc68")
WHEAT = ramp("6a3e10 a4681c d89a30 f4c858 ffeca0 fffbe0")


def rays(c, x, y, r0, r1, n, r, e=.5, z=20, off=0.0, short=.62):
    for a in range(n):
        q = TAU * (a + off) / n
        k = 1 if a % 2 == 0 else short
        c.tube([(x + math.cos(q) * r0, y + math.sin(q) * r0), (x + math.cos(q) * (r0 + (r1 - r0) * k), y + math.sin(q) * (r0 + (r1 - r0) * k))], [2.6, .8], r, z, .74, 1, e)


# ------------------------------------------------------------------ no patron: weathered, faceless

def none(c, x, y, T):
    st = ramp("2a2a32 44444e 62626a 807e82 9c9a98 b8b6b0 d4d2c8")
    drape(c, [(y - 52, x - 8, x + 8), (y - 38, x - 8, x + 8), (y - 22, x - 11, x + 11), (y, x - 17, x + 17)], st, Z, .56, 4.2, .24, 3, None, 3)
    for s in (-1, 1):  # the cloak falling either side
        drape(c, [(y - 60, x + s * 6 - 4, x + s * 6 + 4), (y - 48, x + s * 10 - 4, x + s * 10 + 4), (y - 24, x + s * 13 - 4, x + s * 13 + 4), (y - 1, x + s * 17 - 5, x + s * 17 + 5)], st, Z + 5, .50 if s > 0 else .60, 1.6, .20, 5 + s)
    c.lathe(x, [(y - 62, 6), (y - 60, 10), (y - 57, 11.6), (y - 53, 10)], st, Z + 6, .58, .05, 0, "x", .1, 4)
    c.lathe(x, [(y - 82, 1.4), (y - 80, 4), (y - 76, 6.8), (y - 70, 8), (y - 64, 8), (y - 60, 9.4)], st, Z + 8, .62, .05, 0, "x", .12, 6)  # the hood
    s = c.reg(x - 6, y - 78, x + 6, y - 60)
    sl, X, Y = s
    q = ((X - x) / 5.0) ** 2 + ((Y - y + 69) / 7.4) ** 2
    c.put(sl, q < 1, pick(st, .10 + .14 * np.clip(q, 0, 1)), (0, .2, .9), Z + 4, 0)  # and nobody in it
    lip = (q >= 1) & (q < 1.32)
    c.a[sl][lip] = pick(st, .78 - .3 * (X - x) / 6)[lip]
    for s_ in (-1, 1):  # sleeves meeting, hands folded in them
        c.tube([(x + s_ * 10, y - 54), (x + s_ * 11, y - 44), (x + s_ * 5, y - 38), (x, y - 38)], [6.4, 7, 7, 6], st, Z + 13, .60 if s_ < 0 else .52, .05, 0, .2, 3)
    c.box(x - 1, y - 42, x, y - 35, st, Z + 19, .16, None, 0, 0, 0)
    for p in ((6, 50, 3, 42, 6, 34, 4, 27), (-9, 26, -6, 18, -8, 12), (4, 80, 2, 75, 5, 70), (-2, 20, 1, 14, -1, 6)):  # cracks
        for (a, b), (e, f) in zip(zip(p[::2], p[1::2]), zip(p[2::2], p[3::2])):
            c.tube([(x + a, y - b), (x + e, y - f)], .9, st, Z + 20, .06)
    c.poly([(x + 9, y - 60), (x + 14, y - 58), (x + 13, y - 52), (x + 9, y - 55)], st, Z + 9, .30, "x", .3, 3, .3)  # a chipped shoulder
    r = rnd("ivy-statue")  # ivy has got as far as its arm
    px, py = x - 17, y
    for i in range(46):
        px += r.choice((-1, 0, 1, 1)) * .8 if py > y - 30 else r.choice((0, 1)) * .7; py -= 1.15
        px = min(px, x - 7)
        c.dots([(px, py)], LEAF[0], Z + 20)
        if i % 2 == 0:
            c.ball(px + r.choice((-2, 2)), py, 1.8, 1.5, LEAF, Z + 21, .5 + .3 * r.random())
    for a, b in ((-13, 1), (12, 1), (9, 58), (-6, 60), (6, 78)):
        c.ball(x + a, y - b, 2.2, 1, ramp("26361c 445a2c 6a823e 94aa58"), Z + 20, .6, 0, 0, .3, a)


# ------------------------------------------------------------------ Solenne, the Dawn Mother

def solenne(c, x, y, T):
    st = ramp("5a3430 8c5850 bc8474 deb098 f4d4bc fdecdc fffaf2")
    skin = stoneface(st)
    ring(c, x, y - 70, 11, 13, GOLD, 18, .66, 0, g=1)
    rays(c, x, y - 70, 13, 21, 16, GOLD, .45, 17)
    for s in (-1, 1):  # long hair behind her shoulders
        c.tube([(x + s * 4, y - 75), (x + s * 7, y - 68), (x + s * 8, y - 58), (x + s * 10, y - 46), (x + s * 9, y - 36)], [4, 5.4, 6, 5, 2], ramp("4a2814 7a4620 ac6a2e d89648 f4c078"), Z + 2, .56, .1, 0, .5, 4, 5)
    drape(c, [(y - 44, x - 7, x + 7), (y - 30, x - 10, x + 10), (y - 12, x - 14, x + 14), (y, x - 19, x + 19)], st, Z, .60, 5.2, .24, 2, GOLD, 3)
    drape(c, [(y - 44, x + 1, x + 7), (y - 26, x + 3, x + 13), (y - 9, x + 6, x + 17)], ramp("7a3c0c b0641a dc9234 f6bc5c ffe29c"), Z + 5, .56, 2.4, .2, 6, GOLD, 2)  # an over-gown, caught up
    drape(c, [(y - 63, x - 5, x + 5), (y - 60, x - 10, x + 10), (y - 54, x - 9.6, x + 9.6), (y - 45, x - 7, x + 7)], st, Z + 6, .64, 2.6, .16, 4)
    c.tube([(x - 6, y - 62), (x, y - 55), (x + 6, y - 62)], 1.6, GOLD, Z + 15, .66, .9)
    c.ball(x, y - 54, 2, 2, GOLD, Z + 16, .72, 1); c.dots([(x, y - 54)], (255, 120, 60), None, .4, 1)
    for k in range(-7, 8, 2):  # her girdle of leaves and corn-poppies
        c.ball(x + k, y - 44 + abs(k) * .12, 1.7, 1.5, LEAF, Z + 15, .66 - .02 * k)
    c.dots([(x - 4, y - 45), (x + 2, y - 45), (x + 6, y - 44)], ROSE[3], Z + 17)
    c.lathe(x, [(y - 65, 2.6), (y - 60, 3)], skin, Z + 8, .50)
    head(c, x, y - 70, skin, Z + 10)
    hair = ramp("5a3014 8a5024 bc7a34 e4a652 fcd28a")
    c.tube([(x, y - 77), (x - 4, y - 75), (x - 6, y - 70), (x - 6, y - 66)], [3, 3.4, 3, 2], hair, Z + 17, .66, .1, 0, .4, 2, 4)
    c.tube([(x, y - 77), (x + 4, y - 75), (x + 6, y - 70), (x + 6, y - 66)], [3, 3.4, 3, 2], hair, Z + 17, .54, .1, 0, .4, 5, 4)
    for k in range(-5, 6, 2):  # a wreath
        c.ball(x + k, y - 77 + k * k * .06, 1.5, 1.3, LEAF if k % 4 else ROSE, Z + 20, .70)
    # the sheaf in her left arm: straw, ears, a red band
    r = rnd("sheaf")
    for k in range(17):
        a = (k / 16 - .5) * 2
        c.tube([(x - 9 + a * 2.6, y - 34), (x - 10 + a * 3, y - 44), (x - 13 + a * 8.5, y - 58 - r.uniform(0, 5) + abs(a) * 3)], 1.3, WHEAT, Z + 18 + k % 3, .50 + .1 * (k % 3))
    for k in range(15):
        a = (k / 14 - .5) * 2
        ex, ey = x - 13 + a * 9.6, y - 62 - (k * 5 % 7) + abs(a) * 4
        c.lathe(ex, [(ey - 3, .7), (ey - 1, 1.6), (ey + 2, 1.5), (ey + 4, .8)], WHEAT, Z + 22 + k % 2, .72, .2, 0)
        c.dots([(ex - 1, ey - 5), (ex + 1, ey - 5)], WHEAT[4])
    for k in range(9):
        a = (k / 8 - .5) * 2
        c.tube([(x - 9 + a * 2.4, y - 40), (x - 7 + a * 5, y - 24 + abs(a) * -3)], 1.2, WHEAT, Z + 18 + k % 2, .44 + .12 * (k % 2))
    c.tube([(x - 13, y - 41), (x - 9, y - 39.6), (x - 5, y - 41)], 2.6, ROSE, Z + 24, .60)
    arm(c, [(x - 10, y - 58), (x - 14, y - 47), (x - 6, y - 43)], st, skin, (6, 5.4, 3.8), Z + 25, True, .64, GOLD)
    # her sickle, held low
    arm(c, [(x + 10, y - 58), (x + 14, y - 46), (x + 16, y - 36)], st, skin, (6, 5, 3.6), Z + 14, True, .56, GOLD)
    c.tube([(x + 16, y - 37), (x + 17, y - 28)], 2, P.OAK, Z + 20, .6)
    c.tube([(x + 17, y - 28), (x + 24, y - 26), (x + 28, y - 31), (x + 27, y - 38), (x + 23, y - 42)], [2.6, 2.8, 2.4, 1.8, .8], SILVER, Z + 20, .66, 1)
    T.glints += [((x + 27, y - 35), .3), ((x, y - 90), .65)]


# ------------------------------------------------------------------ Aurel, the Gilded Scale

def aurel(c, x, y, T):
    st = ramp("3c1c08 6c3c0c a06818 cc9830 ecc85c fce89c fffad8")
    red = ramp("4a0810 7a101c ac242a d44a3e f48a6a")
    skin = stoneface(st)
    rays(c, x, y - 71, 9, 17, 20, GOLD, .35, 17, .5, .7)
    ring(c, x, y - 71, 9, 10.6, GOLD, 19, .7, 0, g=1)
    drape(c, [(y - 46, x - 8, x + 8), (y - 30, x - 10, x + 10), (y - 12, x - 13, x + 13), (y, x - 18, x + 18)], st, Z, .58, 4.8, .22, 5, red, 3)
    for k in range(-15, 16, 5):  # coins stitched along the hem
        c.ball(x + k, y - 6 + abs(k) * .05, 1.6, 1.6, GOLD, Z + 14, .80, 1)
    drape(c, [(y - 45, x - 5, x + 4), (y - 26, x - 6, x + 3), (y - 11, x - 7, x + 4)], red, Z + 10, .58, 1.6, .16, 3, GOLD, 3)  # a stole
    crest(c, x - 1, y - 20, (".555.", "56665", "56.65", "56665", ".555."), GOLD, Z + 16)
    drape(c, [(y - 63, x - 5, x + 5), (y - 60, x - 11, x + 11), (y - 54, x - 10, x + 10), (y - 45, x - 8, x + 8)], st, Z + 6, .64, 2.8, .16, 6)
    c.box(x - 8, y - 47, x + 8, y - 44, red, Z + 16, .56, None, 0, 0, .3); c.ball(x, y - 45.5, 2.8, 2.6, GOLD, Z + 18, .74, 1); c.dots([(x, y - 46)], (120, 220, 200), None, .4, 1)
    for k, r_ in ((0, 9), (1, 7)):  # chains of office
        c.tube([(x + a * r_, y - 60 + (1 - a * a) * (8 + k * -3)) for a in (-1, -.6, -.2, .2, .6, 1)], 1.6, GOLD, Z + 17, .74, 1, 0, 0, 0, 2.4)
    c.ball(x, y - 51, 2.2, 2.2, GOLD, Z + 19, .8, 1)
    c.lathe(x, [(y - 65, 2.8), (y - 60, 3.2)], skin, Z + 8, .5)
    head(c, x, y - 70, skin, Z + 10, 1.0, "shut", 0, .66, 1.05)
    beard = ramp("7a4c10 b07c20 e0ac40 fcd880 fff4c0")
    c.lathe(x, [(y - 67.6, 4.8), (y - 65, 4.6), (y - 62, 3.4), (y - 59, 1.6), (y - 58, .8)], beard, Z + 15, .62, .1, 0, "x", .3, 3)
    c.dots([(x - 1, y - 66), (x, y - 66), (x + 1, y - 66)], st[0])
    for k in (-3, -1, 1, 3):
        c.dots([(x + k, y - 64), (x + k * .8, y - 63), (x + k * .7, y - 62)], beard[1])
    c.poly([(x - 7, y - 75), (x - 8, y - 83), (x - 4, y - 79), (x, y - 86), (x + 4, y - 79), (x + 8, y - 83), (x + 7, y - 75)], GOLD, Z + 20, .68, None, 0, 0, .34, 1)  # crown
    c.box(x - 7, y - 77, x + 7, y - 75, GOLD, Z + 21, .56, None, 0, 0, .3, 1)
    for k, col in ((-4, (90, 200, 160)), (0, (230, 50, 60)), (4, (90, 200, 160))):
        c.dots([(x + k, y - 76)], col, None, .3, 1)
    for s in (-1, 1):  # both arms up to the beam
        arm(c, [(x + s * 10, y - 58), (x + s * 17, y - 65), (x + s * 17, y - 77)], st, skin, (6.4, 5.6, 3.8), Z + 14, False, .66 if s < 0 else .56, red)
    T.glints += [((x, y - 85), .1), ((x + 4, y - 45), .7)]


def aurel_move(c, x, y, T, t):
    """The balance tips one way and the other; its pans swing on their chains."""
    skin = stoneface(ramp("5a340c 8c5a14 c08824 e6b444 fcd876 fff0b0 fffce4"))
    q = math.sin(TAU * t)
    span = 50 if not T.at.tall else 42
    by = y - 80
    tilt = 2.2 * q
    c.tube([(x - span, by + tilt), (x - 20, by - 1 + tilt * .4), (x, by - 2), (x + 20, by - 1 - tilt * .4), (x + span, by - tilt)], [2, 3, 4, 3, 2], GOLD, Z + 18, .66, 1)
    c.dots([(x + k, by - 3 + tilt * -k / span) for k in range(-int(span) + 2, int(span) - 1, 2)], GOLD[5], None, .1, 1)
    ring(c, x, by - 6, 1.6, 3.2, GOLD, Z + 19, .7, 0, g=1)
    for s in (-1, 1):
        c.ball(x + s * 17, by - 1 - s * tilt * .34, 2.6, 2.6, skin, Z + 22, .74)
        px, py = x + s * span, by - s * tilt
        sw = 1.1 * math.sin(TAU * (t * 2 + .2 * s))
        drop = 25
        c.ball(px, py, 1.8, 1.8, GOLD, Z + 20, .8, 1)
        qx, qy = px + sw, py + drop
        for k in (-10, 0, 10):
            for i in range(drop):
                a = i / drop
                c.dots([(px + (qx + k - px) * a, py + i)], GOLD[4 if i % 3 else 2], Z + 19, 0, .8)
        for k in range(26 if s < 0 else 12):  # what each holds: a heap, and rather less
            u = ((k * 7) % 17) / 8 - 1
            h = (k // 5) * 1.5 if s < 0 else (k // 5) * 1.2
            if abs(u) * 9 < 9.5 - h * 1.3:
                c.ball(qx + u * (8.6 - h * .9), qy - 1 - h, 2.1, 1.3, GOLD, Z + 21 + k * .02, .56 + (k % 3) * .10, 1)
        c.lathe(qx, [(qy, 12), (qy + 1, 12.4), (qy + 3, 10.4), (qy + 5, 7), (qy + 7, 2.4), (qy + 9, .9)], GOLD, Z + 19, .62, 1)
        c.dots([(qx + k, qy) for k in range(-11, 12)], GOLD[5], None, .1, 1)


# ------------------------------------------------------------------ Meridane, the Drowned Queen

CORAL = ramp("6a1830 a83048 e05c68 ff9890 ffd0c0")


def meridane(c, x, y, T):
    st = ramp("0a2c48 12486a 1f6c8c 3c94a8 72bec0 b4e4d8 ecfff2")
    hair = ramp("10183c 1c2f62 2c508a 4a7eb0 8ab8d4")
    skin = ramp("3c5a68 648894 94b4b4 c4d8cc e8efdc fcfaee ffffff")
    pearl = ramp("7a7c90 acb0c0 dcd8dc fff4ec ffffff")
    gold = GOLD
    for s in (-1, 1):  # hair as if still under water
        for j, (dx, dy, w) in enumerate(((9, 40, 6), (14, 47, 5), (18, 56, 4), (12, 34, 4))):
            c.tube([(x + s * 4, y - 75), (x + s * (7 + j), y - 68), (x + s * (dx - 2), y - 58 + j), (x + s * dx, y - dy), (x + s * (dx + 3 - j), y - dy + 9)], [3, 4.6, w, w * .8, 1.2], hair, Z + 1 + j, .60 - .08 * (j % 2), .3, 0, .5, j + 3, 4)

    def scales(X, Y, u, k):
        row = np.floor((Y - y) / 4)
        f = ((X - x) / 5 + (row % 2) * .5) % 1 - .5
        g = ((Y - y) / 4) % 1
        return np.where(k < .80, .26 * (1 - (f * f * 4)) * (1 - g) - .24 * ((f * f * 4 + g * g) > 1.0), 0)
    drape(c, [(y - 46, x - 7, x + 7), (y - 34, x - 10, x + 10), (y - 20, x - 8.6, x + 8.6), (y - 10, x - 9, x + 9), (y - 4, x - 15, x + 15), (y, x - 21, x + 21)], st, Z, .56, 3.0, .10, 2, None, 0, .8, .1, scales)
    for s in (-1, 1):  # the gown ends in a fluke of foam
        for j in range(4):
            c.tube([(x + s * (4 + j * 3), y - 10 + j), (x + s * (9 + j * 3), y - 5 + j), (x + s * (15 + j * 2.4), y - 5 + j * 1.6), (x + s * (19 + j), y - 8 + j * 2)], [1.4, 2.4, 2, .9], ramp("2a7ca0 6cc0cc bcf0e4 f6fffa"), Z + 10 + j, .5 + .1 * (j % 2), .7)
    drape(c, [(y - 63, x - 5, x + 5), (y - 60, x - 9.6, x + 9.6), (y - 54, x - 9, x + 9), (y - 46, x - 6.6, x + 6.6)], st, Z + 6, .60, 2.2, .10, 6, None, 0, .5, .2, scales)
    drape(c, [(y - 62, x - 10, x - 4), (y - 54, x - 5, x + 2), (y - 46, x + 1, x + 7), (y - 34, x + 6, x + 10), (y - 22, x + 8, x + 12)], CORAL, Z + 12, .58, 1.4, .18, 3, gold, 2)  # a coral sash from her shoulder
    for k in range(-7, 8):  # pearls at her waist and throat
        c.dots([(x + k, y - 46 + (k * k) * .03), (x + k, y - 45 + (k * k) * .03)], pearl[4] if k % 2 else pearl[1], Z + 17, .1, 1)
    for k in range(-4, 5):
        c.dots([(x + k, y - 60 + (4 - abs(k)) * .5)], pearl[4] if k % 2 else pearl[1], Z + 17, .1, 1)
    c.lathe(x, [(y - 65, 2.4), (y - 60, 2.8)], skin, Z + 8, .5)
    head(c, x, y - 70, skin, Z + 10, 1, (20, 70, 90), 0, .62, .96)
    c.dots([(x - 1, y - 66), (x, y - 66), (x + 1, y - 66)], CORAL[1])
    c.tube([(x + 1, y - 77), (x - 4, y - 75), (x - 6, y - 70), (x - 7, y - 64)], [3, 3.6, 3, 2], hair, Z + 17, .70, .3, 0, .4, 2, 4)
    c.tube([(x + 1, y - 77), (x + 5, y - 74), (x + 6, y - 69), (x + 7, y - 64)], [3, 3.4, 3, 2], hair, Z + 17, .56, .3, 0, .4, 5, 4)
    for a, h, w in ((-8, 4, 1.6), (-5, 7, 2), (-1.6, 10, 2.4), (2, 9, 2.2), (5, 7, 2), (8, 4, 1.6)):  # her crown: coral grown to points
        c.tube([(x + a * .8, y - 76), (x + a, y - 77 - h * .6), (x + a * 1.12, y - 77 - h)], [w + .6, w, .8], CORAL, Z + 20, .68, .9, .04)
        c.dots([(x + a * 1.1, y - 77 - h)], pearl[4], None, .5, 1)
    c.tube([(x - 7, y - 75.6), (x, y - 77), (x + 7, y - 75.6)], 2, gold, Z + 22, .66, 1)
    c.ball(x, y - 77, 2, 2, pearl, Z + 25, .8, 1, .15)
    # the trident, planted at her side
    tx = x + 27
    c.tube([(tx, y + 1), (tx, y - 66)], 2.6, gold, Z + 14, .56, 1)
    for h in range(6, 62, 9):
        c.dots([(tx - 1, y - h), (tx, y - h + 1), (tx + 1, y - h + 2)], gold[1])
    c.tube([(tx - 8, y - 80), (tx - 8, y - 70), (tx - 5, y - 66), (tx, y - 65), (tx + 5, y - 66), (tx + 8, y - 70), (tx + 8, y - 80)], 2.4, gold, Z + 16, .66, 1)
    c.tube([(tx, y - 66), (tx, y - 83)], 2.6, gold, Z + 17, .70, 1)
    for a, b in ((-8, 81), (0, 84), (8, 81)):
        c.poly([(tx + a, y - b - 3), (tx + a + 2.6, y - b + 3), (tx + a - 2.6, y - b + 3)], gold, Z + 18, .8, None, 0, 0, .3, 1)
    c.ball(tx, y - 65, 2.6, 2.4, CORAL, Z + 21, .7, 1)
    arm(c, [(x + 9, y - 58), (x + 18, y - 52), (tx - 2, y - 55)], st, skin, (5.6, 4.6, 3.4), Z + 14, True, .60, gold)
    arm(c, [(x - 9, y - 58), (x - 14, y - 47), (x - 9, y - 41)], st, skin, (5.6, 4.6, 3.4), Z + 14, True, .64, gold)  # a great pearl in the other hand
    c.ball(x - 8, y - 44, 3.8, 3.8, pearl, Z + 24, .66, 1, .20)
    T.glints += [((x - 9, y - 46), .2), ((tx, y - 82), .6)]


# ------------------------------------------------------------------ Varkhul, the Anvil-Father

def varkhul(c, x, y, T):
    st = ramp("2a1c20 44302f 62484a 846663 a68880 c8aca0 e6d0c0")
    skin = ramp("4a2c26 70443a 98604e bc8266 dca884 f4cca8 ffe8d0")
    hide = ramp("2a120a 4a2412 6e3a1c 96562c c07c44 e4a868")
    drape(c, [(y - 42, x - 10, x + 10), (y - 26, x - 12, x + 12), (y - 8, x - 14, x + 14), (y - 4, x - 15, x + 15)], st, Z, .46, 4.0, .22, 3)
    for s in (-1, 1):  # boots like blocks
        c.box(x + s * 8 - 5, y - 9, x + s * 8 + 5, y, hide, Z + 8, .44, None, 0, 0, .34, .2); c.box(x + s * 8 - 6, y - 2, x + s * 8 + 6, y, IRON, Z + 10, .52, None, 0, 0, .3, .8)
    c.lathe(x, [(y - 64, 7), (y - 62, 14), (y - 56, 15), (y - 48, 13), (y - 42, 11)], skin, Z + 5, .56, .15, 0, "x", .12, 5)  # a chest like a barrel
    c.tube([(x, y - 59), (x, y - 46)], 1, skin, Z + 18, .24)
    drape(c, [(y - 52, x - 7, x + 7), (y - 42, x - 11, x + 11), (y - 24, x - 12, x + 12), (y - 9, x - 11, x + 11)], hide, Z + 12, .60, 1.6, .12, 7, hide[:4], 2, .15)  # the apron
    for s in (-1, 1):
        c.tube([(x + s * 6, y - 52), (x + s * 7, y - 62)], 2.2, hide, Z + 19, .5)
    for a, b in ((-9, 38), (9, 38), (-9, 26), (9, 26), (-9, 14), (9, 14)):
        c.ball(x + a, y - b, 1.2, 1.2, P.BRASS, Z + 20, .8, 1)
    c.box(x - 12, y - 43, x + 12, y - 39, IRON, Z + 21, .46, None, 0, 0, .3, .8)
    c.box(x - 4, y - 45, x + 4, y - 37, P.BRASS, Z + 23, .56, None, 0, 0, .34, 1); c.dots([(x - 1, y - 42), (x, y - 43), (x, y - 42), (x + 1, y - 41), (x, y - 41), (x, y - 40)], (255, 150, 50), None, .9)
    c.tube([(x - 8, y - 30), (x - 6, y - 18)], 1.8, IRON, Z + 19, .6, .9); c.box(x - 8, y - 32, x - 4, y - 29, IRON, Z + 20, .6, None, 0, 0, .3, .9)  # a small hammer in a loop
    c.tube([(x + 6, y - 32), (x + 5, y - 24), (x + 7, y - 16)], 1.4, IRON, Z + 19, .6, .9); c.tube([(x + 8, y - 32), (x + 7, y - 24), (x + 5, y - 16)], 1.4, IRON, Z + 19, .5, .9)
    head(c, x, y - 71, skin, Z + 12, 1.1, (255, 170, 60), 1, .60, 1.1)
    c.dots([(x - 3, y - 71), (x + 3, y - 71)], (255, 210, 110), None, .9)
    c.dots([(x + k, y - 73.4) for k in (-4, -3, -2, 2, 3, 4)], st[0])
    beard = ramp("4a1c0c 7c3414 b0541e dc7e34 f8b060")
    c.lathe(x, [(y - 78.4, 4), (y - 77, 6), (y - 75, 6.4)], IRON, Z + 20, .60, .8)  # a skullcap of iron
    c.dots([(x + k, y - 75) for k in (-5, -2, 1, 4)], IRON[6], None, 0, 1)
    c.poly([(x - 7, y - 70), (x - 4, y - 66), (x + 4, y - 66), (x + 7, y - 70), (x + 7, y - 60), (x + 5, y - 52), (x, y - 47), (x - 5, y - 52), (x - 7, y - 60)], beard, Z + 24, .56, None, 0, 0, .24, 0, 0, (0, .1, .9), lambda X, Y: .20 * wave((X - x) * .26 + (Y - y) * .04) + .10 * wave((X - x) * .5 - (Y - y) * .13))
    c.dots([(x - 1, y - 66), (x, y - 66), (x + 1, y - 66)], beard[0])
    for a, b in ((-4, 53), (4, 53), (0, 47)):  # braided, with gold rings
        c.tube([(x + a, y - b - 2), (x + a, y - b + 6)], [2.8, 1.6], beard, Z + 25, .56, 0, 0, 0, 0, 3); c.box(x + a - 1, y - b + 1, x + a + 1, y - b + 2, GOLD, Z + 27, .7, None, 0, 0, .2, 1)
    # the left hand holds the work on the anvil; the right swings
    c.tube([(x - 13, y - 59), (x - 20, y - 48), (x - 22, y - 34)], [8.4, 7, 5], skin, Z + 16, .62, .15, 0, .15, 3)
    c.box(x - 25, y - 38, x - 19, y - 33, IRON, Z + 20, .5, None, 0, 0, .3, .9)
    c.ball(x - 22, y - 31, 3.2, 3, skin, Z + 21, .6)
    c.tube([(x + 13, y - 59), (x + 23, y - 53), (x + 26, y - 64)], [8.6, 7.2, 5], skin, Z + 16, .58, .15, 0, .15, 6)
    c.box(x + 23, y - 64, x + 30, y - 60, IRON, Z + 20, .5, None, 0, 0, .3, .9)
    c.tube([(x + 26, y - 56), (x + 26, y - 76)], 2.8, P.OAK, Z + 19, .56)
    c.ball(x + 26.4, y - 67, 3.4, 3.2, skin, Z + 23, .64)
    hy = y - 84
    c.box(x + 15, hy, x + 38, hy + 9, IRON, Z + 22, .56, None, 0, 0, .40, 1)
    c.box(x + 14, hy + 1, x + 16, hy + 8, IRON, Z + 23, .74, None, 0, 0, .3, 1); c.box(x + 37, hy + 1, x + 39, hy + 8, IRON, Z + 23, .40, None, 0, 0, .3, 1)
    for a in range(19, 35, 4):  # runes in its head, alight
        c.dots([(x + a, hy + 3), (x + a, hy + 4), (x + a + 1, hy + 5), (x + a + (a // 4 % 2), hy + 6)], (255, 160, 60), None, .9)
    # the anvil
    ax, ay = x - 27, y - 14
    c.poly([(ax - 18, ay - 6), (ax + 15, ay - 6), (ax + 15, ay + 1), (ax + 7, ay + 2), (ax + 5, ay + 7), (ax + 11, ay + 12), (ax + 11, ay + 15), (ax - 9, ay + 15), (ax - 9, ay + 12), (ax - 4, ay + 7), (ax - 7, ay + 2), (ax - 13, ay)], IRON, Z + 26, .50, "x", .16, 3, .40, 1)
    c.poly([(ax - 18, ay - 6), (ax - 28, ay - 5), (ax - 18, ay)], IRON, Z + 26, .60, None, 0, 0, .3, 1)
    c.box(ax - 18, ay - 7, ax + 15, ay - 6, IRON, Z + 28, .84, None, 0, 0, .2, 1)
    c.box(ax - 8, ay - 10, ax + 12, ay - 8, ramp("c03c0c f07820 ffb848 fff0a8"), Z + 30, .62, None, 0, 0, .3, 0, .95)  # what he is making
    c.tube([(ax + 12, ay - 9), (ax + 5, ay - 16)], 1.4, IRON, Z + 29, .6, .9)
    T.lamps.append((ax + 2, ay - 12, Z + 44, (1.0, .56, .24), .9, 38))


# ------------------------------------------------------------------ Pellwick, the Grinning Thief

def pellwick(c, x, y, T):
    st = ramp("2a1c44 443062 624884 8668a8 a88cc8 ccb4e4 ece0fa")
    mask = ramp("0f4a20 1f7a2e 3aa83e 6cd054 a8f07c e0ffc0")
    horn = ramp("6a3e10 a4681c d89a30 f4c858 ffeca0")
    for s in (-1, 1):  # shoes that curl
        c.tube([(x + s * 4, y - 1), (x + s * 11, y - 1), (x + s * 16, y - 3), (x + s * 17, y - 7), (x + s * 14, y - 8)], [4, 4, 3, 2, 1.4], ramp("4a1040 7c1c62 b43c8a e07ab8"), Z + 10, .60, .2)
        c.ball(x + s * 14, y - 9, 1.5, 1.5, GOLD, Z + 14, .8, 1)
    drape(c, [(y - 45, x - 8, x + 8), (y - 28, x - 11, x + 11), (y - 12, x - 13, x + 13), (y - 4, x - 15, x + 15)], st, Z, .56, 4.2, .22, 6, None, 0, .05, .25, None, 0, 0, lambda u: 3.4 * (np.floor((u + 1) * 4) % 2) - 1)
    r = rnd("patch")
    for a, b, w, col in ((-9, 24, 6, "8a2464 c04a90 ec8cc0"), (3, 16, 6, "1c6a5c 34a088 7cdcc0"), (-4, 38, 5, "a4681c e0a040 fcdc80"), (6, 32, 5, "2c4ca0 5080d8 9cc0f8"), (-10, 9, 5, "a4681c e0a040 fcdc80")):  # patched all over, big stitches
        rr = ramp(col)
        c.box(x + a, y - b, x + a + w, y - b + w, rr, Z + 13, .5, None, 0, 0, .2)
        c.dots([(x + a + q, y - b - 1) for q in range(0, w + 1, 2)] + [(x + a - 1, y - b + q) for q in range(0, w + 1, 2)] + [(x + a + w + 1, y - b + q) for q in range(1, w + 1, 2)], (240, 228, 200))
        for q in range(3):
            c.dots([(x + a + 1 + r.randint(0, w - 2), y - b + 1 + r.randint(0, w - 2))], rr[2])
    drape(c, [(y - 60, x - 9, x + 9), (y - 54, x - 10.4, x + 10.4), (y - 45, x - 8, x + 8)], st, Z + 6, .62, 2.4, .16, 4)
    c.box(x - 9, y - 47, x + 9, y - 44, P.HIDE, Z + 16, .50, None, 0, 0, .3); c.box(x - 2, y - 48, x + 2, y - 43, GOLD, Z + 18, .64, None, 0, 0, .3, 1)
    for a, z in ((-8, 3.4), (7, 2.8)):  # other people's purses
        c.lathe(x + a, [(y - 45, 1), (y - 43, 1.6), (y - 41, z), (y - 38, z + .5), (y - 36, z - 1)], P.HIDE, Z + 19, .62); c.dots([(x + a - 1, y - 43), (x + a, y - 43), (x + a + 1, y - 43)], GOLD[4], None, 0, 1)
    for k in range(3):  # and keys
        c.tube([(x + 1 + k, y - 43), (x + k * 2, y - 36 + k % 2)], .9, GOLD, Z + 19, .7, 1)
    c.tube([(x - 10, y - 57), (x - 4, y - 54), (x + 4, y - 54), (x + 10, y - 57)], [4, 5, 5, 4], ramp("7c1c62 b43c8a e07ab8 ffc0e0"), Z + 17, .56, 0, 0, .3, 3)  # a scarf
    c.tube([(x + 6, y - 55), (x + 10, y - 48), (x + 8, y - 42)], [3.6, 3.2, 2], ramp("7c1c62 b43c8a e07ab8 ffc0e0"), Z + 18, .50)
    # the mask: horns, slant eyes, all those teeth
    my = y - 69
    c.lathe(x, [(my - 15, 3), (my - 12, 9), (my - 4, 14.6), (my + 6, 13.4), (my + 12, 10), (my + 15, 9)], st, Z + 8, .42, 0, 0, "x", .1, 4)  # his hood
    for s in (-1, 1):
        c.tube([(x + s * 8, my - 8), (x + s * 14, my - 11), (x + s * 19, my - 15), (x + s * 20, my - 22)], [5.4, 4.6, 3.2, .8], horn, Z + 18, .92 if s < 0 else .82, .4, 0, 0, 0, 3.4)
    def face(u, w):
        return .12 * (np.abs(np.abs(u) - .52) < .18) * (np.abs(w - .22) < .2) - .20 * ((np.abs(w + .34 - np.abs(u) * -.2) < .06) & (np.abs(u) > .16) & (np.abs(u) < .75))
    c.ball(x, my, 13, 13.6, mask, Z + 14, .62, .35, 0, 0, 0, face)
    for s in (-1, 1):
        c.poly([(x + s * 2.4, my - 1), (x + s * 9.4, my - 6), (x + s * 9, my - .6), (x + s * 5, my + 1.6)], ramp("08140a 0c1c10"), Z + 27, .5, None, 0, 0, 0)
        c.dots([(x + s * 6, my - 2), (x + s * 7, my - 2), (x + s * 6, my - 1)], (236, 255, 150), None, 1)
        c.tube([(x + s * 2, my - 3.4), (x + s * 6, my - 6.4), (x + s * 10, my - 8)], 1.4, mask, Z + 28, .84)
    c.tube([(x, my - 2), (x - .4, my + 2.6)], [1.6, 2.8], mask, Z + 28, .84, .4)
    sl, X, Y = c.reg(x - 11, my, x + 11, my + 13)
    u = (X - x) / 10.4
    lo, hi = my + 4.2 - 3.6 * u * u * 1.0 + 1.0, my + 11.4 - 9.6 * u * u
    grin = (np.abs(u) <= 1) & (Y >= lo) & (Y <= hi)
    teeth = grin & (((Y < lo + 2.6) | (Y > hi - 2.0)) & (np.floor((X - x + 40) / 2) % 2 == 0) | (Y < lo + 1.4) | (Y > hi - 1.0))
    c.put(sl, grin, np.array((16, 10, 14.)), (0, 0, 1), Z + 26, .2)
    c.put(sl, teeth, np.array((255, 250, 222.)), (0, 0, 1), Z + 28, .5)
    # a hand of cards low in the left; the right has just flicked a coin
    arm(c, [(x - 10, y - 55), (x - 17, y - 46), (x - 18, y - 35)], st, mask, (6, 5, 3.6), Z + 14, True, .60, GOLD)
    for k, col in enumerate(((204, 40, 56), (40, 26, 56), (204, 40, 56), (40, 26, 56))):
        a = -.9 + k * .42
        ux, uy = math.sin(a), -math.cos(a)
        px, py = x - 19 + ux * 8, y - 31 + uy * 8
        c.poly([(px - uy * -3 + ux * 5, py + ux * -3 + uy * 5), (px + uy * -3 + ux * 5, py - ux * -3 + uy * 5), (px + uy * -3 - ux * 5, py - ux * -3 - uy * 5), (px - uy * -3 - ux * 5, py + ux * -3 - uy * 5)], ramp("a89c98 dcd2c4 fbf4e4 ffffff"), Z + 20 + k, .66, None, 0, 0, .34)
        c.dots([(px, py), (px + 1, py), (px, py + 1), (px, py - 1)], col)
    c.ball(x - 18, y - 31, 2.6, 2.4, mask, Z + 26, .7)
    arm(c, [(x + 10, y - 55), (x + 19, y - 50), (x + 24, y - 58)], st, mask, (6, 5, 3.6), Z + 14, True, .56, GOLD)
    c.tube([(x + 25, y - 60), (x + 27, y - 63)], 1.6, mask, Z + 19, .8)
    T.lamps.append((x, my + 2, Z + 46, (.60, 1.0, .40), .42, 40))


def pellwick_move(c, x, y, T, t):
    """The coin goes up spinning and comes down again."""
    p = (t * 2) % 1
    h = 4 * p * (1 - p)
    w = abs(math.cos(TAU * t * 6)) * 3.4 + .5
    cx, cy = x + 26, y - 65 - h * 17
    c.ball(cx, cy, w, 3.6, GOLD, Z + 30, .72, 1, .35)
    if w > 2:
        c.dots([(cx, cy - 1), (cx, cy), (cx, cy + 1)], GOLD[1], None, .3)


# ------------------------------------------------------------------ Korrath, the Red Banner

RED = ramp("40060a 700e12 a81c1c d83c30 f87860")


def korrath(c, x, y, T):
    steel = ramp("2c3038 4c5460 747e8c a0aab4 ccd4da f0f4f6 ffffff")
    drape(c, [(y - 60, x - 12, x + 12), (y - 40, x - 15, x + 16), (y - 16, x - 17, x + 20), (y - 1, x - 20, x + 25)], RED, Z - 6, .46, 3.6, .24, 4, GOLD, 2)  # his cloak
    for s in (-1, 1):  # legs in plate
        lx = x + s * 6
        c.lathe(lx, [(y - 40, 6), (y - 30, 5.6), (y - 24, 4.4)], steel, Z + 2, .50, .9)
        c.lathe(lx, [(y - 25, 4), (y - 22, 5.2), (y - 19, 4)], GOLD, Z + 6, .60, 1)
        c.lathe(lx, [(y - 19, 4), (y - 14, 5), (y - 6, 4), (y - 4, 4.4)], steel, Z + 3, .56, .9)
        c.tube([(lx, y - 18), (lx, y - 6)], 1, steel, Z + 9, .86, 1)
        c.poly([(lx - 5, y), (lx - 4, y - 5), (lx + 4, y - 5), (lx + 5 + s, y)], steel, Z + 7, .56, None, 0, 0, .34, .9)
    drape(c, [(y - 44, x - 8, x + 8), (y - 30, x - 7, x + 7), (y - 14, x - 8, x + 8)], RED, Z + 11, .58, 2.0, .18, 5, GOLD, 2, .1, .2, None, 0, 0, lambda u: 4 * (1 - np.abs(u)))  # the tabard
    crest(c, x, y - 25, ("..5..", "..6..", "..5..", "..5..", "45554", "..4..", "..5.."), GOLD, Z + 18)
    c.lathe(x, [(y - 63, 6), (y - 60, 11), (y - 54, 11.4), (y - 48, 9.4), (y - 44, 8.4)], steel, Z + 8, .56, 1)
    c.tube([(x, y - 62), (x, y - 46)], 1.2, steel, Z + 20, .90, 1)
    for h in (52, 48):
        c.tube([(x - 9, y - h - 2), (x, y - h + 1), (x + 9, y - h - 2)], 1, steel, Z + 20, .24)
    crest(c, x, y - 56, ("5...5", "55.55", ".565.", "..5.."), GOLD, Z + 21)
    for k in range(-8, 9, 4):  # fauld
        c.box(x + k - 2, y - 45, x + k + 2, y - 39 + abs(k) * -.1, steel, Z + 16, .56 - k * .012, None, 0, 0, .34, .9)
    c.box(x - 9, y - 46, x + 9, y - 44, P.HIDE, Z + 20, .5, None, 0, 0, .3); c.ball(x, y - 45, 2.4, 2.2, GOLD, Z + 22, .74, 1)
    # the helm: a slit, a ridge, breaths, and a great red plume
    hy = y - 70
    c.lathe(x, [(hy - 9, 2), (hy - 8, 4.6), (hy - 5, 6.4), (hy, 6.8), (hy + 4, 6.4), (hy + 7, 4.4), (hy + 9, 3)], steel, Z + 14, .62, 1)
    c.box(x - 5, hy - 1, x + 5, hy, ramp("0c0406 1a0a0c"), Z + 22, .3, None, 0, 0, 0)
    c.dots([(x - 3, hy - .4), (x + 3, hy - .4)], (255, 96, 48), None, .95)
    c.tube([(x, hy - 9), (x, hy + 7)], 1.4, GOLD, Z + 23, .70, 1)
    c.dots([(x + a, hy + b) for a, b in ((-4, 3), (-2, 4), (2, 4), (4, 3), (-3, 5), (3, 5))], steel[0])
    c.tube([(x - 6, hy - 3), (x, hy - 4), (x + 6, hy - 3)], 1.4, GOLD, Z + 23, .66, 1)
    for k in range(9):
        a = k / 8
        c.tube([(x, hy - 9), (x + 2 + a * 5, hy - 17 + a * 4), (x + 8 + a * 5, hy - 15 + a * 8), (x + 11 + a * 4, hy - 6 + a * 9)], [2, 3, 2.6, .9], RED, Z + 13 + k % 3, .74 - .28 * a + .08 * (k % 2), 0, 0, .4, k)
    for s in (-1, 1):  # pauldrons, three plates each
        for j in range(3):
            c.ball(x + s * (12 + j * .8), y - 59 + j * 3.4, 6.4 - j * .4, 4.6, steel, Z + 17 - j, .64 - .07 * j - (.06 if s > 0 else 0), 1)
            c.tube([(x + s * (12 + j) - 5.6, y - 57 + j * 3.4), (x + s * (12 + j), y - 55 + j * 3.4), (x + s * (12 + j) + 5.6, y - 57 + j * 3.4)], .9, GOLD, Z + 22 - j, .64, 1)
    # sword arm up
    c.tube([(x + 14, y - 56), (x + 23, y - 50), (x + 27, y - 60)], [6, 5.4, 4.2], steel, Z + 16, .60, 1)
    c.ball(x + 23, y - 50, 3.4, 3.2, GOLD, Z + 20, .62, 1)
    c.ball(x + 27.4, y - 62, 3.4, 3.2, steel, Z + 23, .60, 1)
    Q.sword(c, x + 26, y - 57, x + 41, y - 90, Z + 20, 4.4, 8)
    # the round shield
    sx, sy, R = x - 21, y - 40, 15
    c.tube([(x - 14, y - 55), (x - 20, y - 48), (x - 21, y - 40)], [6, 5.4, 4.4], steel, Z + 15, .56, 1)
    def boards(u, w):
        return np.where((np.abs((u * 5 + 20) % 1 - .5) < .07), -.16, 0)
    c.ball(sx, sy, R, R, RED, Z + 16, .62, .25, 0, .14, 4, boards)
    sl, X, Y = c.reg(sx - R, sy - R, sx + R, sy + R)
    dx, dy = X - sx, Y - sy
    dd = np.sqrt(dx * dx + dy * dy)
    a = turn(dx, dy) * 8 + .5
    star = (dd < 11) & (dd > 4) & (np.abs(a % 1 - .5) * dd * TAU / 8 < 2.4 * (1 - (dd - 4) / 8))
    c.a[sl][star] = pick(GOLD, .72 - .2 * dx / R - .2 * dy / R)[star]; c.g[sl][star] = 1
    ring(c, sx, sy, R - 2.4, R + .8, GOLD, Z + 22, .58, 0, g=1)
    ring(c, sx, sy, 3, 5, GOLD, Z + 27, .60, 0, g=1); c.ball(sx, sy, 3.4, 3.4, steel, Z + 28, .66, 1)
    for k in range(12):
        b = TAU * k / 12
        c.dots([(sx + math.cos(b) * (R - .6), sy + math.sin(b) * (R - .6))], GOLD[5], None, 0, 1)
    for a_, b_ in ((-7, -6), (6, 5)):  # it has been used
        c.tube([(sx + a_, sy + b_), (sx + a_ + 4, sy + b_ + 3)], .9, RED, Z + 26, .06)
    T.glints += [((x + 37, y - 80), .15), ((sx - 5, sy - 6), .55), ((x - 3, hy - 5), .8)]


# ------------------------------------------------------------------ Morvaine, the Ash Widow

def morvaine(c, x, y, T):
    st = ramp("1c1630 32284e 4c3e70 6c5c94 9080b8 b8acd8 e0daf2")
    veil = ramp("14101e 241c36 382e52 524672 706494 948ab4")
    skull = ramp("4c4654 7c7684 aca6ac d6d0cc f2eee4 ffffff")
    drape(c, [(y - 60, x - 10, x + 10), (y - 36, x - 13, x + 13), (y - 14, x - 17, x + 17), (y, x - 23, x + 22)], st, Z, .52, 5.6, .26, 7, None, 0, .05, .3, None, 0, 0, lambda u: 2.6 * wave(u * 4.4) + 1)
    for s in (-1, 1):  # the veil, thrown back off the face and falling to the ground
        drape(c, [(y - 83, x - 1 if s > 0 else x - 4, x + 4 if s > 0 else x + 1), (y - 74, x + s * 6 - 4, x + s * 6 + 4), (y - 58, x + s * 10 - 5, x + s * 10 + 5), (y - 30, x + s * 14 - 5, x + s * 14 + 5), (y - 4, x + s * 20 - 6, x + s * 20 + 6)], veil, Z + 9, .60 if s < 0 else .50, 2.0, .22, 3 + s, None, 0, .1, .1, None, 0, 0, lambda u: 5 * (vn(u * 3 + 4, 0 * u, 5 + s) - .3) * 1.6)
    c.lathe(x, [(y - 86, 1), (y - 84, 3.6), (y - 80, 6.6), (y - 76, 8.4), (y - 72, 9)], veil, Z + 12, .62, .1, 0, "x", .1, 4)
    for k in range(-7, 8, 2):  # lace along its edge
        c.dots([(x + k, y - 73.4 - (49 - k * k) * .10)], (196, 186, 220), Z + 24); c.dots([(x + k + 1, y - 74.6 - (49 - k * k) * .10)], (150, 140, 184), Z + 24)
    sl, X, Y = c.reg(x - 7, y - 79, x + 7, y - 60)
    q = ((X - x) / 6.8) ** 2 + ((Y - y + 69) / 9.4) ** 2
    c.put(sl, q < 1, veil[0] * .7, (0, 0, 1), Z + 8, 0)
    # her face
    c.lathe(x, [(y - 77, 2.4), (y - 76, 4.4), (y - 73, 5.6), (y - 69, 5.4), (y - 67, 4.4), (y - 65, 3.4), (y - 62, 2.8)], skull, Z + 14, .72, .2, 0, "x", .1, 5)
    for s in (-1, 1):
        c.ball(x + s * 2.6, y - 70.4, 1.9, 2.1, ramp("120c18 1c1424"), Z + 20, .4)
        c.dots([(x + s * 2.6, y - 70)], (150, 255, 206), None, 1)
        c.dots([(x + s * 5, y - 68)], skull[1])
    c.dots([(x, y - 67.6), (x, y - 66.8), (x - .6, y - 66.8)], skull[0] * .5)
    for k in (-2, 0, 2):
        c.dots([(x + k, y - 64), (x + k, y - 63)], skull[1])
    c.dots([(x + k, y - 65) for k in range(-3, 4)], skull[2])
    c.tube([(x - 5, y - 58), (x, y - 54), (x + 5, y - 58)], 1.2, SILVER, Z + 16, .6, 1); c.ball(x, y - 53, 1.8, 2.2, ramp("125a50 22907a 4cd0a4 d4ffec"), Z + 17, .7, 1, .4)
    c.box(x - 9, y - 44, x + 9, y - 43, SILVER, Z + 17, .5, None, 0, 0, .2, .8)
    # a rose at her breast in the right hand
    arm(c, [(x + 10, y - 56), (x + 15, y - 46), (x + 6, y - 46)], st, skull, (6.4, 6.4, 5), Z + 17, False, .52)
    c.tube([(x + 4, y - 45), (x + 1, y - 46)], 1.4, skull, Z + 25, .7); c.tube([(x + 4, y - 47), (x, y - 48)], 1.4, skull, Z + 25, .8)
    c.tube([(x + 2, y - 40), (x + 2, y - 50)], 1, LEAF, Z + 24, .5); c.dots([(x + 3, y - 43), (x + 1, y - 41)], LEAF[3], Z + 25)
    c.ball(x + 2, y - 52, 3, 2.8, ROSE, Z + 26, .60); c.dots([(x + 1, y - 53), (x + 2, y - 54), (x + 3, y - 53)], ROSE[4]); c.dots([(x + 2, y - 52), (x + 1, y - 51)], ROSE[0])
    # the other arm held out, for the lantern
    c.tube([(x - 10, y - 56), (x - 18, y - 52), (x - 25, y - 50)], [6.4, 7.4, 8], st, Z + 17, .60, 0, 0, .3, 4)
    drape(c, [(y - 50, x - 28, x - 18), (y - 42, x - 27, x - 19), (y - 34, x - 25, x - 21)], st, Z + 16, .50, 1.6, .2, 5, None, 0, .05, .1, None, 0, 0, lambda u: 3 * wave(u * 2))
    c.tube([(x - 27, y - 50), (x - 31, y - 49)], 2, skull, Z + 24, .7); c.dots([(x - 32, y - 48), (x - 32, y - 47), (x - 30, y - 47)], skull[4], Z + 25)
    for a in (-16, -9, 9, 15):  # ash and petals round her hem
        c.dots([(x + a, y + 1), (x + a + 2, y)], ROSE[2], Z + 22)


def morvaine_move(c, x, y, T, t):
    """The lantern of cold fire, turning on its ring."""
    a = .10 * math.sin(TAU * t)
    lx, ly = x - 31, y - 47
    px, py = round(lx + math.sin(a) * 9), ly + 5
    c.tube([(lx, ly), (px, py)], 1, SILVER, Z + 24, .6, 1)
    c.poly([(px - 1.6, py), (px + 1.6, py), (px + 6, py + 4), (px - 6, py + 4)], IRON, Z + 26, .60, None, 0, 0, .34, .9)
    sl, X, Y = c.reg(px - 4, py + 5, px + 4, py + 16)
    f = .5 + .5 * math.sin(TAU * t * 3)
    q = np.clip(1 - np.sqrt(((X - px) / 4.6) ** 2 + ((Y - py - 11) / (7 + f)) ** 2), 0, 1)
    c.put(sl, np.ones(X.shape, bool), pick(ramp("125a50 22907a 4cd0a4 94f4cc d4ffec ffffff"), .14 + q * 1.1), (0, 0, 1), Z + 25, 0, .96)
    for k in (-5, 0, 5):
        c.box(px + k, py + 5, px + k, py + 16, IRON, Z + 28, .44, None, 0, 0, 0)
    c.box(px - 6, py + 17, px + 6, py + 18, IRON, Z + 28, .54, None, 0, 0, .3, .9)
    T.cold = (px, py + 10)


STILL = {"none": none, "solenne": solenne, "aurel": aurel, "meridane": meridane, "varkhul": varkhul, "pellwick": pellwick, "korrath": korrath, "morvaine": morvaine}
MOVE = {"aurel": aurel_move, "pellwick": pellwick_move, "morvaine": morvaine_move}


def still(c, god, x, y, T):
    STILL[god](c, x, y, T)


def move(c, god, x, y, T, t):
    if god in MOVE:
        MOVE[god](c, x, y, T, t)


def over(d, god, x, y, T, t):
    if god == "varkhul":  # the work spits
        ax, ay = x - 25, y - 24
        for j in range(12):
            p = (t * 2 + j / 12) % 1
            u = ((j * 7) % 12) / 6 - 1
            d.point((ax + u * p * 20, ay - 16 * p * (1 - p) * 2.4 + p * 10), fill=(255, int(236 - 120 * p), int(150 - 110 * p), int(255 * (1 - p))))
