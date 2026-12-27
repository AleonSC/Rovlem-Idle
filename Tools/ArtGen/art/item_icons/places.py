"""The altar, boats and maps in the icon standard (CONTENT_RULES.md "Item and gear icons"). Id -> icon."""
import math

from ..beasts.clay import ramp
from .finds import WOODS
from .food import CHAR, YOLK
from .kit import star
from ..plain import CREAM, GOLD, HIDE, INK, LEAF, RED, SACK, STONE, WHITE, box, flat, plain
from .furniture import board, flame, pair

DEAL = WOODS["normal"]
WAVE = ramp("#1c4c84", "#3478b8", "#64a8e0", "#a4d4f8", "#e4f6ff")


# ---------------- The altar ----------------

def altar(c):
    board(c, -13, 2, 13, 5.6, STONE)
    board(c, -10, 5, 10, 15, STONE, bevel=1, lift=-1)
    c.plate([(-4, 5), (0, 3), (4, 5), (4, 16), (-4, 16)], RED, bevel=.8)
    c.ball(0, 10, 1.9, 1.9, GOLD, edge=0, lift=1)
    board(c, -14, 14.6, 14, 19, STONE, bevel=1.2, lift=1)
    c.plate([(-8, 18.4), (8, 18.4), (6, 21.4), (-6, 21.4)], CHAR, bevel=.8)
    flame(c, 0, 20, .92)


# ---------------- Boats ----------------

def hull(c, col, w=14, y0=4, y1=12, rail=GOLD, up=3):
    c.plate([(-w, y1 + up), (-w * .6, y1), (w * .6, y1), (w, y1 + up), (w * .72, y0 + 1), (w * .4, y0 - 1), (-w * .4, y0 - 1), (-w * .72, y0 + 1)], col, bevel=1.6)
    c.curve([(-w + .4, y1 + up - .6, 1), (-w * .5, y1 - .4, 1.1), (w * .5, y1 - .4, 1.1), (w - .4, y1 + up - .6, 1)], rail, edge=1)


def waves(c, y=3):
    for i in range(4):
        x = -10.5 + i * 7
        c.plate([(x - 3.6, 1.8), (x + 3.6, 1.8), (x + 3.4, y), (x, y + 2.4), (x - 3.4, y)], WAVE, bevel=.8, edge=0)


def skiff(c):
    c.limb([(0, 9, 1.3), (0, 29.4, 1.2)], DEAL)
    c.plate([(1.4, 29), (1.4, 13), (13, 13)], WHITE, bevel=1.4)
    c.plate([(-1.4, 26), (-1.4, 13), (-9.6, 13)], RED, bevel=1.2)
    hull(c, DEAL, 13, 4, 10, GOLD, 2)
    waves(c, 2.4)


def ship(c):
    for x, top in ((-8.4, 24), (0, 30), (8.4, 24)):
        c.limb([(x, 10, 1.1), (x, top, 1.1)], DEAL)
    c.plate([(.6, 30.4), (6, 29), (.6, 27.4)], RED, bevel=.5)
    pair(lambda s: c.plate([(s * 12.6, 23), (s * 5, 23), (s * 5.6, 14), (s * 13.6, 14)], WHITE, bevel=1.4))
    c.plate([(-5.4, 26.6), (5.4, 26.6), (6.4, 14), (-6.4, 14)], WHITE, bevel=1.6, lift=1)
    c.ball(0, 20, 2.6, 2.6, RED, edge=0)
    hull(c, DEAL, 14, 4, 11.4, GOLD, 4.4)
    for x in (-6, 0, 6):
        flat(c, box(x - 1, 6.4, x + 1, 8.4), INK)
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


ICONS = {f.__name__: plain(f) for f in (altar, skiff, ship, treasure_map, scouting_report, sea_chart)}
