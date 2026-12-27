"""Workplaces, boats and maps in the icon standard (CONTENT_RULES.md "Item and gear icons"). A workplace is its bench or its
tool with the one thing that tells the trade; skill ranks were sold as them, and since those went only the altar, skiff and ship are shown. Id -> icon."""
import functools
import math

from ..beasts.clay import ramp
from .farm import PUMPKIN, STRAW, leaf
from .finds import WOODS
from .food import CHAR, YOLK
from .kit import METALS, VIOLET, star
from ..plain import CREAM, EMBER, GLASS, GOLD, HIDE, INK, LEAF, PALE, RED, SACK, SEA, STONE, WHITE, box, flat, oval, plain, roll, shaped
from .furniture import IRON, board, flame, pair

DEAL, OAK = WOODS["normal"], WOODS["oak"]
WAVE = ramp("#1c4c84", "#3478b8", "#64a8e0", "#a4d4f8", "#e4f6ff")
STEEL = METALS["steel"]


def table(c, col, y=16, legs=11):
    """A bench: its top seen a little from above."""
    pair(lambda s: board(c, min(s * (legs - 3.4), s * (legs - 6)), 4.6, max(s * (legs - 3.4), s * (legs - 6)), y, col, lift=-1))
    pair(lambda s: board(c, min(s * (legs + 2), s * (legs - 2)), 2, max(s * (legs + 2), s * (legs - 2)), y, col))
    c.plate([(-14, y), (-11.6, y + 3.4), (11.6, y + 3.4), (14, y)], col, bevel=0, lift=1)
    board(c, -14, y - 3.4, 14, y + .6, col)


# ---------------- Workplaces ----------------

def logging_camp(c):
    """A tent, and the axe in its block."""
    c.plate([(-14, 4), (6, 4), (-4, 28)], SACK, bevel=1, lift=-1)
    c.plate([(-14, 4), (-9.4, 4), (-4, 28)], SACK, bevel=.6, lift=1, edge=0)
    c.plate([(-7.4, 4), (-.4, 4), (-4, 19)], INK, bevel=0)
    c.limb([(-4, 26, 1.1), (-6, 30, 1)], DEAL)
    c.limb([(-4, 26, 1.1), (-2, 30, 1)], DEAL)
    shaped(c, box(3, 2, 14, 8.6), roll(8.5, 6), 0, DEAL)
    c.ball(8.5, 8.6, 5.6, 2.2, PALE)
    c.limb([(8, 9, 1.4), (10.6, 23, 1.4)], DEAL)
    c.plate([(8.6, 18), (4, 15.4), (1.4, 18.6), (1.6, 23), (5, 23.4), (9.4, 22.4)], STEEL, bevel=1)


def mine_cart(c):
    for x, y, r, col in ((-7, 21, 4.4, STONE), (6.6, 21, 4.4, STONE), (0, 23.4, 5, GOLD)):
        c.ball(x, y, r, r, col)
    c.plate([(-14, 20), (14, 20), (10.6, 7.6), (-10.6, 7.6)], IRON, bevel=1.4, lift=1)
    board(c, -14, 18, 14, 21.4, METALS["iron"], bevel=.8)
    for x in (-5, 5):
        c.limb([(x * 1.1, 17.4, .9), (x, 8.6, .9)], METALS["iron"], edge=0)
    pair(lambda s: c.ball(s * 6.6, 5.6, 4, 4, METALS["iron"]))
    pair(lambda s: c.ball(s * 6.6, 5.6, 1.5, 1.5, INK, edge=0))


def wheelbarrow(c):
    c.limb([(-4, 7, 1.4), (14, 14, 1.4)], DEAL)
    c.limb([(8, 11, 1.4), (8.6, 3, 1.4)], DEAL, lift=-1)
    c.ball(-2, 21, 6.4, 5.4, PUMPKIN)
    c.carve([(-2, 16), (-2, 26)])
    c.limb([(-2, 26, 1.2), (-1, 28.6, 1.1)], LEAF)
    c.ball(6, 20.4, 4, 4, LEAF)
    c.ball(-9, 20, 3.4, 3.4, RED)
    c.plate([(-14, 19), (12, 19), (7.6, 8), (-7.6, 8)], DEAL, bevel=1.2)
    c.carve([(-11.4, 13.4), (9.4, 13.4)])
    c.ball(-9, 6.6, 4.8, 4.8, IRON, lift=1)
    c.ball(-9, 6.6, 2.8, 2.8, DEAL, edge=0)
    c.ball(-9, 6.6, 1.1, 1.1, INK, edge=0)


def foragers_basket(c):
    pts = [(math.cos(math.radians(a)) * 11, 14 + math.sin(math.radians(a)) * 14.4, 1.5) for a in range(0, 181, 15)]
    c.limb(pts, PALE)
    leaf(c, -5, 14, -10.4, 23, 3, LEAF)
    leaf(c, 6, 14, 10, 22.6, 3, LEAF)
    c.limb([(0, 13, 2.2), (0, 18, 2)], CREAM)
    c.plate([(-6, 17.4), (6, 17.4), (5, 22), (2, 24.4), (-2, 24.4), (-5, 22)], RED, bevel=1.6)
    pair(lambda s: flat(c, box(round(s * 2.4) - 1, 19.6, round(s * 2.4) + 1, 21.6), WHITE, 3))
    c.plate([(-12.4, 14), (12.4, 14), (9.6, 2), (-9.6, 2)], PALE, bevel=1.6)
    for y in (5.4, 9.4):
        c.carve([(-11, y), (11, y)])
    for x in (-6.6, -2.2, 2.2, 6.6):
        c.carve([(x * 1.1, 12), (x, 2)])
    board(c, -13.6, 12, 13.6, 15.4, PALE, bevel=1, lift=1)


def bellows(c):
    """From the side, blown open: two boards, and the leather between them in folds."""
    c.plate([(-7, 7), (-7, 25), (-3, 24), (8.6, 17.6), (8.6, 14.4), (-3, 8)], HIDE, bevel=0, lift=-1)
    for x, h in ((-5.4, 9.4), (-1.4, 7.4), (2.6, 5.2), (6, 3)):
        c.plate([(x - 1.9, 16 - h + 1), (x, 16 - h - .4), (x + 1.9, 16 - h + 1), (x + 1.9, 16 + h - 1), (x, 16 + h + .4), (x - 1.9, 16 + h - 1)], HIDE, bevel=1.2, edge=0)
        c.carve([(x + 2, 16 - h + 2), (x + 2, 16 + h - 2)])
    for s in (-1, 1):
        c.limb([(-13, 16 + s * 12.4, 1.7), (-8, 16 + s * 11, 1.8)], DEAL)
        c.plate([(-9, 16 + s * 9.4), (-9, 16 + s * 13), (-4, 16 + s * 11.6), (9, 16 + s * 4), (9, 16 + s * 1.4)], DEAL, bevel=1)
    c.plate([(8, 11.8), (10.4, 13.6), (14, 14.6), (14, 17.4), (10.4, 18.4), (8, 20.2)], METALS["iron"], bevel=1)


def iron_stove(c):
    shaped(c, box(5, 23, 9.6, 30), roll(7.3, 2.6), 0, IRON, lift=1)
    pair(lambda s: board(c, min(s * 11, s * 7), 2, max(s * 11, s * 7), 5, IRON))
    c.plate([(-12, 4), (12, 4), (12.6, 20), (-12.6, 20)], IRON, bevel=1.8, lift=1)
    board(c, -14, 19, 14, 23, METALS["iron"], bevel=1)
    c.plate([(-8, 6.4), (8, 6.4), (8, 13.4), (5, 16.6), (-5, 16.6), (-8, 13.4)], METALS["iron"], bevel=1)
    c.plate([(-5.8, 8), (5.8, 8), (5.8, 13), (4, 14.8), (-4, 14.8), (-5.8, 13)], INK, bevel=0)
    flame(c, 0, 8, .6)
    c.plate([(-9, 23), (0, 23), (1, 28), (-10, 28)], EMBER, bevel=1.2)  # a pot on it
    board(c, -10.6, 27, 1.6, 29, EMBER, bevel=.5, lift=1)


def tool_chest(c):
    """Open, its tools standing in it."""
    c.limb([(-8, 12, 1.4), (-8, 24, 1.4)], PALE)
    c.plate([(-13, 23.4), (-4, 23.4), (-3, 26), (-4, 29), (-13, 29)], METALS["iron"], bevel=1.2)
    c.limb([(1, 12, 2), (1, 20, 2)], RED)
    c.plate([(-.6, 20), (2.6, 20), (3, 27.4), (-1, 29)], STEEL, bevel=.8)
    c.plate([(6, 12), (12.4, 12), (12.4, 26), (9, 27.4)], STEEL, bevel=.8)
    for y in (15, 18, 21, 24):
        flat(c, [(12, y), (13.6, y + 1), (12, y + 2)], STEEL, 3)
    board(c, -13, 2, 13, 16, DEAL, bevel=1.2)
    c.carve([(-12, 9), (12, 9)])
    pair(lambda s: board(c, min(s * 13.6, s * 10.4), 2, max(s * 13.6, s * 10.4), 17, GOLD, bevel=.8))
    board(c, -3, 9, 3, 14, GOLD, bevel=.8)
    flat(c, box(-1, 10, 1, 12.4), INK)


def scribes_desk(c):
    pair(lambda s: board(c, min(s * 12, s * 8), 2, max(s * 12, s * 8), 14, OAK))
    board(c, -9, 6, 9, 13, OAK, lift=-1)
    c.ball(0, 9.4, 1.4, 1.4, GOLD, lift=1)
    c.plate([(-14, 12), (14, 12), (11, 23), (-11, 23)], OAK, bevel=1, lift=1)
    c.plate([(-8.6, 13.6), (4, 13.6), (3.6, 21.6), (-7, 21.6)], CREAM, bevel=.5)
    for y in (16, 19):
        c.carve([(-5.6, y), (1.4, y)], 2)
    board(c, 6, 15, 11.4, 20, SEA, bevel=1)
    c.plate([(8, 19.4), (9.6, 19.4), (14, 27), (13.4, 30), (10, 29), (7.6, 24)], WHITE, bevel=1)


def fletchers_bench(c):
    table(c, DEAL)
    for x, col in ((-9, RED), (-3.4, SEA)):  # arrows standing in it, fletching up
        c.limb([(x, 18, 1), (x, 25, 1)], PALE)
        c.plate([(x, 21.4), (x + 2.8, 23.4), (x + 2.8, 29), (x, 27), (x - 2.8, 29), (x - 2.8, 23.4)], col, bevel=.7)
    c.limb([(3, 19.6, 1.6), (7.4, 21, 1.6)], RED)
    c.plate([(6.8, 19.4), (13.4, 22), (14, 24.4), (6.4, 22.6)], STEEL, bevel=.6)


def carpenters_bench(c):
    table(c, PALE, 14)
    c.plate([(-11, 17.6), (3, 17.6), (7, 21), (7, 24), (-11, 20)], STEEL, bevel=.7)
    for i in range(5):
        x = -10.6 + i * 2.8
        flat(c, [(x, 18), (x + 1.4, 16.4), (x + 2.8, 18)], STEEL, 1)
    c.plate([(5, 19), (12.6, 19), (13.4, 27), (9.4, 28.4), (5, 25.6)], RED, bevel=1.4)
    c.ball(9, 23.4, 1.8, 2, INK, edge=0)
    c.ball(-7.4, 24, 3, 3, STRAW)
    c.ball(-7.4, 24, 1.1, 1.1, INK, edge=0)


def hunting_blind(c):
    """Leaves, and somebody looking out."""
    for x in (-10, -3.4, 3.4, 10):
        c.limb([(x, 3, 1.5), (x * .7, 22, 1.4)], DEAL)
    for x, y, r in ((-9, 8, 5), (0, 7, 5.6), (9, 8, 5), (-10.4, 15, 3.6), (10.4, 15, 3.6), (-8, 23, 5.4), (0, 25, 5.4), (8, 23, 5.4)):
        c.ball(x, y, r, r, LEAF)
    c.plate([(-8, 13), (8, 13), (8, 18.6), (-8, 18.6)], INK, bevel=0)
    pair(lambda s: c.ball(s * 3.2, 15.8, 1.8, 1.8, WHITE, edge=0))
    pair(lambda s: flat(c, box(s * 3.2 - .8, 14.8, s * 3.2 + .8, 16.6), INK))


def hay_rack(c):
    for x, y, r in ((-7.6, 20, 6), (7.6, 20, 6), (0, 22.4, 7), (-4, 14, 6), (5, 14, 6)):
        c.ball(x, y, r, r * .9, STRAW)
    for a, b in (((-6, 24), (-9, 20)), ((1, 27), (-1, 22)), ((8, 24), (6, 20))):
        c.carve([a, b])
    pair(lambda s: c.limb([(s * 13, 21, 1.7), (s * 8, 9, 1.6), (s * 11, 3.4, 1.7)], DEAL))
    for x in (-4.4, 0, 4.4):
        c.limb([(x * 1.7, 19, 1.2), (x, 8, 1.2)], DEAL)
    c.limb([(-12.6, 18.6, 1.6), (12.6, 18.6, 1.6)], DEAL)
    c.limb([(-8, 8, 1.6), (8, 8, 1.6)], DEAL)


def altar(c):
    board(c, -13, 2, 13, 5.6, STONE)
    board(c, -10, 5, 10, 15, STONE, bevel=1, lift=-1)
    c.plate([(-4, 5), (0, 3), (4, 5), (4, 16), (-4, 16)], RED, bevel=.8)
    c.ball(0, 10, 1.9, 1.9, GOLD, edge=0, lift=1)
    board(c, -14, 14.6, 14, 19, STONE, bevel=1.2, lift=1)
    c.plate([(-8, 18.4), (8, 18.4), (6, 21.4), (-6, 21.4)], CHAR, bevel=.8)
    flame(c, 0, 20, .92)


def apothecary_table(c):
    table(c, OAK, 14)
    c.plate([(-12.4, 23.4), (-2, 23.4), (-4, 16.4), (-10.4, 16.4)], STONE, bevel=1.4)
    oval(c, -7.2, 23.4, 5, 1.6, INK)
    leaf(c, -8.6, 22.6, -13, 28.4, 2.4, LEAF, vein=False)
    c.limb([(-6.4, 21.6, 1.3), (-2.4, 29, 1.6)], PALE)
    c.ball(6.6, 20.4, 5, 5, GLASS)
    c.plate([(1.8, 20.6), (11.4, 20.6), (10, 17), (6.6, 15.6), (3.2, 17)], RED, bevel=1, edge=0)
    board(c, 5, 24, 8.2, 28, GLASS, bevel=.6)
    board(c, 4.6, 27, 8.6, 29.6, DEAL, bevel=.6)


def arcane_lectern(c):
    c.plate([(-8, 2), (8, 2), (6, 5.4), (-6, 5.4)], OAK, bevel=1)
    board(c, -2.6, 5, 2.6, 15, OAK, bevel=1)
    c.plate([(0, 13.4), (2, 10), (0, 6.6), (-2, 10)], VIOLET, bevel=.5, lift=1, edge=0)
    c.plate([(-12.4, 13), (12.4, 13), (10.6, 16.6), (-10.6, 16.6)], OAK, bevel=1, lift=1)
    pair(lambda s: c.plate([(0, 16), (s * 6, 18), (s * 13.4, 16.4), (s * 13.4, 25), (s * 6, 27.4), (0, 25)], VIOLET, bevel=.6, lift=-1))
    pair(lambda s: c.plate([(0, 17.4), (s * 5.4, 19.6), (s * 12, 18), (s * 12, 26), (s * 5.4, 28.6), (0, 26.4)], CREAM, bevel=1))
    star(c, -6, 23.4, 3.4, VIOLET)
    for y in (21, 24):
        c.carve([(3.4, y), (9.4, y + .4)], 2)


# ---------------- Boats ----------------

def hull(c, col, w=14, y0=4, y1=12, rail=GOLD, up=3):
    c.plate([(-w, y1 + up), (-w * .6, y1), (w * .6, y1), (w, y1 + up), (w * .72, y0 + 1), (w * .4, y0 - 1), (-w * .4, y0 - 1), (-w * .72, y0 + 1)], col, bevel=1.6)
    c.curve([(-w + .4, y1 + up - .6, 1), (-w * .5, y1 - .4, 1.1), (w * .5, y1 - .4, 1.1), (w - .4, y1 + up - .6, 1)], rail, edge=1)


def waves(c, y=3):
    for i in range(4):
        x = -10.5 + i * 7
        c.plate([(x - 3.6, 1.8), (x + 3.6, 1.8), (x + 3.4, y), (x, y + 2.4), (x - 3.4, y)], WAVE, bevel=.8, edge=0)


def rowboat(c, afloat=True):
    for s in (1, -1):  # the oars, crossed
        c.limb([(s * 9, 13, 1.4), (s * -8.6, 25, 1.4)], PALE)
        c.plate([(s * -6, 24.6), (s * -8, 21.4), (s * -13.4, 24.6), (s * -14, 28.4), (s * -11, 29.6)], PALE, bevel=1, lift=1)
    c.plate([(-13, 16), (0, 18), (13, 16), (8, 12), (-8, 12)], INK, bevel=0)
    board(c, -7, 13, 7, 15.6, DEAL, lift=0)
    hull(c, DEAL, 14, 4, 12, PALE, 4)
    if afloat:
        waves(c, 2.6)


def raft(c, afloat=True):
    """Logs side by side, lashed, and a pole."""
    for i in range(5):
        x = -10.8 + i * 5.4
        c.limb([(x, 9, 2.7), (x * .74, 21, 2.2)], DEAL)
        c.ball(x, 8, 2.5, 2.5, PALE)
    for y, w in ((12.6, 12.8), (18.6, 10.6)):
        c.limb([(-w, y, 1.3), (w, y, 1.3)], SACK, lift=1)
    c.limb([(-2, 16, 1.3), (-2, 29, 1.2)], PALE)
    c.plate([(-1.4, 29.4), (9, 26), (-1.4, 21.6)], RED, bevel=1)
    if afloat:
        waves(c, 3)


def skiff(c, afloat=True):
    c.limb([(0, 9, 1.3), (0, 29.4, 1.2)], DEAL)
    c.plate([(1.4, 29), (1.4, 13), (13, 13)], WHITE, bevel=1.4)
    c.plate([(-1.4, 26), (-1.4, 13), (-9.6, 13)], RED, bevel=1.2)
    hull(c, DEAL, 13, 4, 10, GOLD, 2)
    if afloat:
        waves(c, 2.4)


def ship(c, afloat=True):
    for x, top in ((-8.4, 24), (0, 30), (8.4, 24)):
        c.limb([(x, 10, 1.1), (x, top, 1.1)], DEAL)
    c.plate([(.6, 30.4), (6, 29), (.6, 27.4)], RED, bevel=.5)
    pair(lambda s: c.plate([(s * 12.6, 23), (s * 5, 23), (s * 5.6, 14), (s * 13.6, 14)], WHITE, bevel=1.4))
    c.plate([(-5.4, 26.6), (5.4, 26.6), (6.4, 14), (-6.4, 14)], WHITE, bevel=1.6, lift=1)
    c.ball(0, 20, 2.6, 2.6, RED, edge=0)
    hull(c, DEAL, 14, 4, 11.4, GOLD, 4.4)
    for x in (-6, 0, 6):
        flat(c, box(x - 1, 6.4, x + 1, 8.4), INK)
    if afloat:
        waves(c, 2)


# ---------------- Maps ----------------

def sheet(c, col, roll_col=None):
    """A sheet with its ends rolled."""
    board(c, -13, 5, 13, 27, col, bevel=.4)
    for y in (4.4, 27.6):
        c.limb([(-13, y, 2.2), (13, y, 2.2)], roll_col or col, lift=0)


def treasure_map(c):
    sheet(c, SACK)
    for x, y in ((-9, 10), (-5, 12), (-3.4, 16), (0, 18.6)):
        c.limb([(x - .8, y - .4, 1), (x + .8, y + .4, 1)], HIDE, edge=0, lift=-1)
    c.limb([(4, 15.4, 1.5), (10, 22.4, 1.5)], RED)
    c.limb([(10, 15.4, 1.5), (4, 22.4, 1.5)], RED)
    c.plate([(-11, 19), (-8, 24), (-5, 19)], LEAF, bevel=.6)


def scouting_report(c):
    """The beast, ringed in red."""
    board(c, -12, 2, 12, 28, CREAM, bevel=.5)
    pts = [(math.cos(math.radians(a)) * 7, 18.6 + math.sin(math.radians(a)) * 6.8, 1.1) for a in range(0, 361, 20)]
    c.limb(pts, RED, edge=0)
    pair(lambda s: c.plate([(s * 1, 21), (s * 4.6, 24), (s * 4.4, 18.6)], CHAR, bevel=.4, edge=0))
    c.ball(0, 18, 4.4, 4, CHAR, edge=0)
    pair(lambda s: flat(c, box(s * 1.9 - .9, 17.4, s * 1.9 + .9, 19.2), YOLK, 3))
    for y, w in ((8.4, 8), (5.4, 4)):
        flat(c, box(-8, y - .8, w, y + .8), HIDE, 2)
    c.ball(0, 28, 2.4, 2.4, RED, lift=1)


def sea_chart(c):
    sheet(c, WAVE, CREAM)
    c.plate([(-13, 25.6), (-3, 25.6), (-4.4, 21), (-8, 19.4), (-9, 15), (-13, 14)], LEAF, bevel=.8)
    c.plate([(9, 6.6), (13, 6.6), (13, 11), (10, 10)], LEAF, bevel=.6)
    star(c, 4.4, 15.4, 7.4, GOLD, inner=.34)
    c.ball(4.4, 15.4, 1.6, 1.6, RED, edge=0)


ICONS = {f.__name__: plain(f) for f in (
    logging_camp, mine_cart, wheelbarrow, foragers_basket, bellows, iron_stove, tool_chest, scribes_desk, fletchers_bench, carpenters_bench, hunting_blind, hay_rack, altar,
    apothecary_table, arcane_lectern, rowboat, raft, skiff, ship, treasure_map, scouting_report, sea_chart)}
ASHORE = {f.__name__: plain(functools.partial(f, afloat=False)) for f in (rowboat, raft, skiff, ship)}  # on the bench they are built on (anim.py)
