"""Construction's furniture in the icon standard (CONTENT_RULES.md "Item and gear icons"), each filling its frame. The rooms of the house
keep their own drawings: there a stool must be smaller than a wardrobe. Id -> icon."""
import math

import gamekit  # noqa: F401
from art.beasts.clay import ramp
from art.item_icons.finds import WOODS
from art.item_icons.food import CHAR, CHINA, YOLK
from art.item_icons.kit import METALS, star
from art.item_icons.materials import BRICK
from art.plain import CREAM, EMBER, GLASS, GOLD, GREY, INK, LEAF, PALE, PLUM, RED, SEA, SLATE, STONE, WHITE, box, flat, oval, plain, roll, shaped

OAK, MAPLE, WILLOW, YEW, DARKWOOD, ELDER, DEAL = (WOODS[k] for k in ("oak", "maple", "willow", "yew", "ironwood", "elderwood", "normal"))
IRON = ramp("#14161c", "#2c303a", "#484e5a", "#707886", "#a4acb8")
SKY = ramp("#2c6ca0", "#5c9cd0", "#8cc8f0", "#c0e8fc", "#ffffff")
NIGHTSKY = ramp(*["#1c2860"] * 5)


def pair(f):
    for s in (-1, 1):
        f(s)


def board(c, x0, y0, x1, y1, col, **k):
    c.plate(box(x0, y0, x1, y1), col, **dict(dict(bevel=.9), **k))


def flame(c, x, y, k=1.0):
    """Three tongues, gold inside."""
    p = lambda *q: [(x + a * k, y + b * k) for a, b in q]
    c.plate(p((-5, 0), (-6, 4), (-4, 7.4), (-3, 5), (0, 11), (2.4, 6), (4, 8), (6, 3.6), (5, 0)), EMBER, bevel=1)
    c.plate(p((-2.8, 0), (-3, 2.6), (0, 6.4), (3, 2.6), (2.8, 0)), GOLD, bevel=.8, lift=1, edge=0)


def books(c, x0, x1, y, h, cols):
    """A row of them, 3 px each."""
    x, i = x0, 0
    while x + 2.9 <= x1:
        t = h - (0, 1.4, .4, 2)[(i * 3 + int(y)) % 4]
        flat(c, box(x, y, x + 3, y + t), cols[(i + int(y)) % len(cols)], 2)
        flat(c, box(x, y, x + 1, y + t), cols[(i + int(y)) % len(cols)], 3)
        x, i = x + 3, i + 1


SPINES = (RED, SEA, LEAF, GOLD, PLUM)


def wooden_stool(c):
    c.limb([(0, 18, 1.8), (0, 6, 1.7)], DEAL, lift=-1)
    pair(lambda s: c.limb([(s * 7, 19, 2.2), (s * 10.6, 3.8, 1.9)], DEAL))
    c.limb([(-9, 10, 1.2), (9, 10, 1.2)], DEAL, lift=-1)
    shaped(c, box(-13, 20.6, 13, 24.6), roll(0, 14), 0, DEAL)
    c.ball(0, 20.6, 13, 3.4, DEAL, lift=-1, edge=0)
    c.ball(0, 25.4, 13.2, 4.2, DEAL, lift=0)
    oval(c, 0, 25.6, 8, 2, DEAL, 2)


def crate(c):
    board(c, -13.6, 2, 13.6, 29, DEAL, lift=-1)
    for x in (-5, 0, 5):
        c.carve([(x, 6), (x, 25)])
    c.plate([(-10, 6), (-6, 6), (10, 25), (6, 25)], DEAL, bevel=.8)
    for y in (2, 24.4):
        board(c, -13.6, y, 13.6, y + 4.8, DEAL)
    pair(lambda s: board(c, min(s * 13.6, s * 9), 2, max(s * 13.6, s * 9), 29, DEAL))
    for x, y in ((-11.4, 4.4), (11.4, 4.4), (-11.4, 26.8), (11.4, 26.8)):
        flat(c, box(round(x) - 1, round(y) - 1, round(x) + 1, round(y) + 1), INK)


def wall_shelf(c):
    pair(lambda s: c.plate([(s * 11, 12), (s * 7, 12), (s * 10, 3), (s * 11.6, 3)], DEAL, bevel=.8, lift=-1))
    board(c, -14, 10, 14, 14, DEAL)
    for x, h, col in ((-12, 11, RED), (-8, 9, SEA), (-4, 12, LEAF)):
        board(c, x, 14, x + 4, 14 + h, col, bevel=.8)
        flat(c, box(x, 14 + h - 4, x + 4, 14 + h - 3), GOLD, 2)
    c.limb([(7, 15.4, 2.4), (7, 21, 2.4)], CREAM)
    board(c, 3, 14, 11, 16, GOLD, bevel=.6)
    c.plate([(5, 23.6), (7, 29.6), (9, 23.6), (7, 22.4)], EMBER, bevel=.8, lift=1)


def plain_table(c):
    pair(lambda s: board(c, min(s * 8, s * 5), 5, max(s * 8, s * 5), 16, DEAL, lift=-1))
    pair(lambda s: board(c, min(s * 13, s * 9), 2, max(s * 13, s * 9), 16, DEAL))
    c.plate([(-14, 17.4), (-10, 23), (10, 23), (14, 17.4)], DEAL, bevel=0, lift=1)
    board(c, -14, 13.6, 14, 18, DEAL)
    c.ball(0, 21, 6, 3, CHINA, lift=-1)
    c.plate([(-6, 23.4), (6, 23.4), (3.4, 18.6), (-3.4, 18.6)], CHINA, bevel=1.2)
    oval(c, 0, 24, 6, 2.2, CHINA, 3)
    oval(c, 0, 24, 4.6, 1.3, EMBER, 2)


def oak_chair(c):
    pair(lambda s: board(c, min(s * 9.4, s * 6), 6, max(s * 9.4, s * 6), 30, OAK))
    for y in (17.4, 22, 26.4):
        board(c, -7, y, 7, y + 2.8, OAK, lift=0)
    c.plate([(-9, 16), (9, 16), (12.4, 11), (-12.4, 11)], OAK, bevel=.8, lift=1)
    pair(lambda s: board(c, min(s * 12, s * 8.6), 2, max(s * 12, s * 8.6), 10, OAK))
    board(c, -12.4, 8.6, 12.4, 12, OAK)
    board(c, -9, 4.4, 9, 6.2, OAK, lift=-1)


def shelves(c, col, x0, x1, y0, y1, rows, trim=None):
    board(c, x0, y0, x1, y1, col)
    flat(c, box(x0 + 2.4, y0 + 2.4, x1 - 2.4, y1 - 2.4), INK)
    h = (y1 - y0 - 4) / rows
    for i in range(rows):
        y = y0 + 2 + i * h
        books(c, x0 + 3, x1 - 2.6, y + 1.4, h - 2, SPINES)
        board(c, x0 + 1, y - .6, x1 - 1, y + 1.6, trim or col, bevel=.5, edge=0)


def oak_bookshelf(c):
    shelves(c, OAK, -12.6, 12.6, 2, 28, 3)
    board(c, -14, 27, 14, 30, OAK)


def grand_bookcase(c):
    shelves(c, MAPLE, -14, 14, 2, 26, 3, GOLD)
    c.plate([(-14, 26), (14, 26), (6, 30), (-6, 30)], MAPLE, bevel=1)
    c.ball(0, 28, 2.2, 2, GOLD, lift=1)
    for y in (6, 11, 16, 21):  # the ladder
        c.limb([(3.4, y, 1), (11, y, 1)], PALE)
    for x in (3, 11.4):
        c.limb([(x, 2.6, 1.2), (x, 25, 1.2)], PALE)


def oak_door(c):
    arch = lambda r, top: [(-r, 2), (r, 2), (r, top)] + [(math.cos(math.radians(a)) * r, top + math.sin(math.radians(a)) * (30 - top) * r / 13.6) for a in range(20, 180, 20)] + [(-r, top)]
    c.plate(arch(13.6, 18), STONE, bevel=1.2)
    c.plate(arch(10.4, 18), OAK, bevel=1)
    for x in (-3.6, 3.6):
        c.carve([(x, 3), (x, 26)], 2)
    for y in (8, 18):
        board(c, -10, y - 1.2, 6, y + 1.2, IRON, bevel=.6)
    c.ball(6.4, 13, 2.4, 2.4, GOLD)
    c.ball(6.4, 13, 1, 1, INK, edge=0)


def hearth(body, mantel, trim=None, joints=True):
    def draw(c):
        board(c, -12.6, 2, 12.6, 23, body, bevel=1)
        if joints:
            for i, y in enumerate((5.4, 8.8, 12.2, 15.6, 19)):
                c.carve([(-12, y), (12, y)])
                for x in (-9.4, 9.4) if i % 2 else (-11, 11):
                    c.carve([(x, y), (x, y + 3)])
        a = [(-8, 2), (8, 2), (8, 11)] + [(math.cos(math.radians(q)) * 8, 11 + math.sin(math.radians(q)) * 6.6) for q in range(20, 180, 20)] + [(-8, 11)]
        if trim:
            c.plate([(x * 1.24, 2 + (y - 2) * 1.12) for x, y in a], trim, bevel=.8)
        flat(c, a, INK)
        c.limb([(-5, 3.4, 1.4), (5, 3.4, 1.4)], CHAR)
        flame(c, 0, 3.6, .92 if not trim else 1.06)
        board(c, -14, 22, 14, 26, mantel, bevel=1)
        if trim:
            pair(lambda s: board(c, min(s * 11.6, s * 8.4), 26, max(s * 11.6, s * 8.4), 28.8, CREAM, bevel=.7))
            pair(lambda s: flat(c, box(s * 10 - 1, 28.6, s * 10 + 1, 30.6), EMBER, 3))
            c.plate([(-4, 24), (4, 24), (4.4, 29.4), (1.8, 27.4), (0, 30), (-1.8, 27.4), (-4.4, 29.4)], GOLD, bevel=.7)
        else:
            c.ball(-8, 27, 2.4, 2.4, SEA)
            board(c, 5, 26, 7.6, 29.6, CREAM, bevel=.6)
    return draw


def red_rug(c):
    p = lambda u, v: (u * (14 - 4.6 * v), 5 + 21 * v)  # u -1..1 across, v 0..1 away
    q = lambda a, b0, b1: [p(-a, b0), p(a, b0), p(a, b1), p(-a, b1)]
    for i in range(7):  # its fringes
        u = -1 + i * 2 / 6
        for v, d in ((0, -2.4), (1, 2.2)):
            x, y = p(u * .94, v)
            c.limb([(x, y, .9), (x, y + d, .9)], CREAM)
    c.plate(q(1, 0, 1), RED, bevel=.6)
    flat(c, q(.86, .1, .92), GOLD, 2)
    flat(c, q(.72, .2, .84), RED, 1)
    c.plate([p(-.46, .5), p(0, .26), p(.46, .5), p(0, .78)], GOLD, bevel=.6, edge=0)
    flat(c, [p(-.22, .5), p(0, .38), p(.22, .5), p(0, .64)], SEA, 2)


def rosette(c, x, y, col, r=3):
    c.plate([(x - r + .4, y), (x - r, y - r * 2.1), (x, y - r * 1.4), (x + r, y - r * 2.1), (x + r - .4, y)], col, bevel=.5, lift=-1)
    c.ball(x, y, r, r, col)
    flat(c, box(round(x) - 1, round(y) - 1, round(x) + 1, round(y) + 1), CREAM, 3)


def ribbon_board(c):
    board(c, -14, 4, 14, 28, OAK, bevel=1.2)
    board(c, -11, 7, 11, 25, LEAF, bevel=0, lift=-1)
    for x, col in ((-7.4, RED), (0, SEA), (7.4, GOLD)):
        rosette(c, x, 19, col, 3.2)


def grand_ribbon_board(c):
    board(c, -14, 2, 14, 27, GOLD, bevel=1.2)
    board(c, -11, 5, 11, 24, PLUM, bevel=0, lift=-1)
    c.plate([(-6, 26), (6, 26), (3, 30), (-3, 30)], GOLD, bevel=.8)
    for i, col in enumerate((RED, WHITE, SEA, LEAF, GOLD, EMBER)):
        rosette(c, (i % 3 - 1) * 7.2, 20.6 - i // 3 * 8.4, col, 2.4)


def window(c):
    """Always night."""
    board(c, -12.6, 5, 12.6, 30, OAK, bevel=1)
    flat(c, box(-10, 7.6, 10, 27.4), NIGHTSKY)
    c.ball(4.6, 21.6, 4.6, 4.6, CREAM, edge=0, lift=1)
    c.ball(6.6, 23, 3.8, 3.8, NIGHTSKY, edge=0)
    for x, y in ((-6, 23), (-5, 11.4), (5, 10.4)):
        flat(c, box(x - 1, y - 1, x + 1, y + 1), WHITE, 3)
    board(c, -1.4, 7, 1.4, 28, OAK, bevel=.5)
    board(c, -10.6, 15.4, 10.6, 18, OAK, bevel=.5)
    board(c, -14, 2, 14, 6.4, OAK, bevel=1)


def potted_fern(c):
    for x, y, mx in ((-13, 17, -7), (13, 17, 7), (-9.4, 25.6, -5), (9.4, 25.6, 5), (0, 30, 0)):
        c.curve([(0, 11, 1.2), (mx, (y + 14) / 2 + 3, 2.6), (x, y, .9)], LEAF, lift=0 if x <= 0 else -1)
        for t in (.45, .68):
            u, v = mx * t * 1.5, 11 + (y - 11) * t * 1.16
            c.carve([(u - 1.6, v + 1), (u + 1.6, v - 1)])
    c.plate([(-7.6, 11), (7.6, 11), (5.4, 2), (-5.4, 2)], BRICK, bevel=1.4)
    board(c, -9, 9.6, 9, 13.4, BRICK, bevel=1)


def trapdoor(c):
    p = lambda u, v: (u * (14 - 4 * v), 4 + 22 * v)
    q = lambda a, b0, b1, a0=None: [p(-a if a0 is None else a0, b0), p(a, b0), p(a, b1), p(-a if a0 is None else a0, b1)]
    c.plate([p(-1, 0), p(1, 0), (14, 2), (-14, 2)], STONE, bevel=0, lift=-1)
    c.plate(q(1, 0, 1), STONE, bevel=1.2)
    c.plate(q(.82, .1, .9), OAK, bevel=.6)
    for u in (-.42, 0, .42):
        c.carve([p(u, .12), p(u, .88)], 2)
    for v in (.2, .72):
        c.plate(q(.82, v, v + .1), IRON, bevel=.5)
    pts = [(math.cos(math.radians(a)) * 4.2, 15 + math.sin(math.radians(a)) * 3.2, 1.1) for a in range(0, 361, 30)]
    c.limb(pts, GREY, lift=1)


def hill_painting(c):
    board(c, -14, 4, 14, 28, GOLD, bevel=1.6)
    flat(c, box(-10.4, 7.6, 10.4, 24.4), SKY, 2)
    c.ball(5, 20.4, 2.8, 2.8, YOLK, edge=0, lift=1)
    flat(c, [(-10.4, 7.6), (-10.4, 14), (-6, 18.4), (-1, 14), (3, 11), (10.4, 13), (10.4, 7.6)], LEAF, 1)
    flat(c, [(-10.4, 7.6), (-10.4, 10), (-4, 10.4), (3, 14.6), (10.4, 10.6), (10.4, 7.6)], LEAF, 3)


def willow_chest(c):
    board(c, -13, 2, 13, 15, WILLOW, bevel=1.2)
    c.plate([(-13.6, 15), (13.6, 15), (13.6, 20), (10.6, 25), (6, 27), (-6, 27), (-10.6, 25), (-13.6, 20)], WILLOW, bevel=2.4)
    for x in (-9, 9):
        c.plate([(x - 1.8, 2), (x + 1.8, 2), (x + 1.8, 24.6), (x - 1.8, 24.6)], GOLD, bevel=.7)
    board(c, -13.6, 13.6, 13.6, 16.6, GOLD, bevel=.7)
    board(c, -3.4, 9.6, 3.4, 17.4, GOLD, bevel=1, lift=1)
    flat(c, box(-1, 11, 1, 15), INK)


def armchair(c):
    pair(lambda s: board(c, min(s * 12, s * 8.6), 2, max(s * 12, s * 8.6), 5, DEAL))
    c.plate([(-9.4, 8), (9.4, 8), (10, 26), (6, 30), (-6, 30), (-10, 26)], PLUM, bevel=2)
    pair(lambda s: c.carve([(s * 3.6, 17), (s * 3.6, 23.4), (s * 5.6, 27)]))
    c.plate([(-8, 8), (8, 8), (8, 14), (6, 16), (-6, 16), (-8, 14)], PLUM, bevel=1.4, lift=1)
    pair(lambda s: c.plate([(s * 7.4, 4), (s * 13.6, 4), (s * 14, 15), (s * 12, 18), (s * 9, 18), (s * 7, 15)], PLUM, bevel=1.8))
    board(c, -9, 4, 9, 8.4, PLUM, lift=-1)


def four_poster_bed(c):
    board(c, -12, 9, -3, 24, MAPLE, lift=-1)
    c.plate([(-12, 9), (12, 9), (12, 13), (-12, 14)], WHITE, bevel=1)
    c.plate([(-4, 5), (13, 5), (13, 14), (9, 15), (-2, 15.4), (-5, 12)], SEA, bevel=1.6)
    c.ball(-8, 15.4, 4, 2.8, WHITE, lift=0)
    board(c, -13, 4, 13, 8.6, MAPLE)
    pair(lambda s: c.plate([(s * 11.6, 26), (s * 6, 26), (s * 9, 19), (s * 9.4, 13), (s * 11.6, 13)], RED, bevel=1.2))
    pair(lambda s: board(c, min(s * 14, s * 11), 2, max(s * 14, s * 11), 27, MAPLE))
    c.plate([(-14, 25), (14, 25), (14, 30), (-14, 30)], RED, bevel=1)
    for i in range(5):
        c.ball(-11.2 + i * 5.6, 24.6, 2.8, 2.2, RED)
    board(c, -14, 28, 14, 30, GOLD, bevel=.5)


def staircase(c):
    for i in range(5):
        x, y = -14 + i * 5.6, 6 + i * 4
        board(c, x, 2, 14, y, MAPLE, bevel=0, lift=-1)
        c.carve([(x + 5, 3), (x + 5, y - 2)])
        board(c, x - .4, y - 1.4, 14, y + 1, MAPLE, bevel=.4, lift=1)
    for i in range(5):
        x, y = -11.2 + i * 5.6, 7 + i * 4
        c.limb([(x, y, 1), (x, y + 5, 1)], WHITE)
    c.limb([(-12, 13, 1.5), (12.4, 29, 1.5)], RED)
    c.ball(-12, 13, 2.2, 2.2, GOLD)


def chandelier(c):
    c.limb([(0, 22, 1.2), (0, 30, 1.2)], GOLD)
    pair(lambda s: c.curve([(0, 9, 1.6), (s * 7, 8, 1.6), (s * 11.6, 14, 1.5)], GOLD))
    c.ball(0, 16, 3, 6, GOLD)
    for x, y in ((-11.6, 15), (11.6, 15), (-5.8, 13), (5.8, 13)):
        c.ball(x, y, 2.6, 1.4, GOLD)
        c.limb([(x, y + 1.6, 1.4), (x, y + 5, 1.4)], CREAM)
        c.plate([(x - 1.5, y + 6), (x, y + 10.4), (x + 1.5, y + 6), (x, y + 5.2)], EMBER, bevel=.5, lift=1)
    for x, y in ((-8, 4.6), (8, 4.6), (0, 3.6)):
        c.limb([(x, y + 3, .7), (x, y, .7)], GOLD)
        c.plate([(x, y + 2), (x + 1.7, y - .4), (x, y - 2), (x - 1.7, y - .4)], GLASS, bevel=.5, lift=1)


def armour_stand(c):
    st = METALS["steel"]
    c.limb([(0, 3, 1.6), (0, 10, 1.6)], DEAL)
    board(c, -8, 2, 8, 4.8, DEAL)
    c.plate([(-7.4, 7), (7.4, 7), (6, 12), (8.4, 18), (6, 20.6), (-6, 20.6), (-8.4, 18), (-6, 12)], st, bevel=1.8)
    c.carve([(0, 8), (0, 19)])
    pair(lambda s: c.ball(s * 9.4, 17.8, 4, 3.4, st))
    board(c, -6.4, 10.4, 6.4, 12.4, GOLD, bevel=.5)
    c.plate([(-4.6, 20), (4.6, 20), (5, 26), (3, 29.4), (-3, 29.4), (-5, 26)], st, bevel=1.2)
    flat(c, box(-4, 24, 4, 26), INK)
    c.plate([(-1, 27), (1, 27), (6, 30.4), (0, 30.4)], RED, bevel=.6)


def ironwood_throne(c):
    pair(lambda s: board(c, min(s * 12.6, s * 9), 2, max(s * 12.6, s * 9), 8, DARKWOOD, lift=-1))
    c.plate([(-9.4, 6), (9.4, 6), (9.4, 24), (5, 27.4), (0, 28.4), (-5, 27.4), (-9.4, 24)], DARKWOOD, bevel=1.2)
    c.plate([(-6.4, 12), (6.4, 12), (6.4, 22.6), (3, 25), (-3, 25), (-6.4, 22.6)], RED, bevel=1)
    pair(lambda s: c.ball(s * 9, 25.4, 2, 2.2, GOLD))
    c.plate([(-3.6, 26.4), (3.6, 26.4), (4, 30.4), (1.7, 28.8), (0, 30.8), (-1.7, 28.8), (-4, 30.4)], GOLD, bevel=.5, lift=1)
    c.plate([(-9, 8), (9, 8), (7.4, 13.4), (-7.4, 13.4)], RED, bevel=1, lift=1)
    pair(lambda s: board(c, min(s * 13.4, s * 9), 6, max(s * 13.4, s * 9), 16, DARKWOOD))
    pair(lambda s: c.ball(s * 11.2, 16, 2.6, 2.2, GOLD))
    board(c, -10, 4.4, 10, 8.6, DARKWOOD)


def elder_wardrobe(c):
    """A little bigger on the inside."""
    pair(lambda s: board(c, min(s * 12, s * 8.6), 2, max(s * 12, s * 8.6), 5, ELDER, lift=-1))
    board(c, -13, 4, 13, 28, ELDER, bevel=1)
    flat(c, box(-1, 6.4, 10.6, 25), NIGHTSKY)
    star(c, 4.4, 19, 3.4, CREAM)
    for x, y in ((2.4, 11), (7, 13)):
        flat(c, box(x - 1, y - 1, x + 1, y + 1), WHITE, 3)
    board(c, -10.6, 6.4, 0, 25, ELDER, bevel=.8, lift=0)
    board(c, -8, 9, -2.6, 22.4, ELDER, bevel=.6, lift=-1)
    c.plate([(9.6, 6.4), (14, 4), (14, 26.4), (9.6, 25)], ELDER, bevel=.8, lift=-1)
    c.ball(-2, 15.6, 1.3, 1.7, GOLD, lift=1)
    c.plate([(-14, 26.6), (14, 26.6), (11, 30), (-11, 30)], ELDER, bevel=.9, lift=1)


def golden_statue(c):
    board(c, -10, 2, 10, 5, STONE)
    board(c, -8, 4.4, 8, 8, STONE)
    pair(lambda s: c.limb([(s * 2, 14, 2), (s * 4.6, 9, 1.9)], GOLD))
    c.limb([(-4.6, 20, 1.9), (-9.6, 17, 1.7), (-5, 13.6, 1.5)], GOLD, lift=-1)
    c.plate([(-3.4, 12), (3.4, 12), (5, 21.4), (-5, 21.4)], GOLD, bevel=1.6)
    c.carve([(-3, 14), (3, 14)])
    c.limb([(4.6, 20, 1.9), (10, 20.4, 1.8)], GOLD)
    c.plate([(8.8, 19), (11.6, 19), (11.6, 28), (10.2, 30.6), (8.8, 28)], GOLD, bevel=.6, lift=1)
    c.limb([(7.4, 21.6, 1.1), (13, 21.6, 1.1)], GOLD)
    c.ball(0, 25, 3.8, 4, GOLD)


ICONS = {f.__name__: plain(f) for f in (
    wooden_stool, crate, wall_shelf, plain_table, oak_chair, oak_bookshelf, oak_door, red_rug, ribbon_board, window, potted_fern, trapdoor, hill_painting, willow_chest,
    armchair, four_poster_bed, staircase, grand_bookcase, grand_ribbon_board, chandelier, armour_stand, ironwood_throne, elder_wardrobe, golden_statue)}
ICONS["stone_hearth"] = plain(hearth(BRICK, DEAL))
ICONS["great_hearth"] = plain(hearth(SLATE, YEW, STONE))
