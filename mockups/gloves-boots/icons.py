"""The 18 icons, by the owner's icon standard (CONTENT_RULES "Item and gear icons"), with the game's own kit."""
import math

import figures  # noqa: F401  (finds Tools/ArtGen)
from art.beasts.clay import ramp
from art.item_icons.cloth import ASTRAL, CROC, LEATHER, cracks, points
from art.item_icons.kit import BONE, CYAN, PINK, METALS as M, star
from art.item_icons.robes import LINEN, LOTUS, PAD, BLUSH, FLAX
from art.plain import CREAM, GOLD, HIDE, INK, WHITE, box, flat, oval, plain

TEALCLOTH = ramp("#0c2c32", "#1c545c", "#2f7d86", "#58aab0", "#a8dce0")
PALEGOLD = ramp("#6c5a2c", "#b49c5c", "#e8d9a0", "#fff4cc", "#ffffff")
VOID = ramp("#07050c", "#120c20", "#1e1634", "#33285a", "#5c4c90")


def blossom(c, x, y, h, wide=1):
    """A lotus opening upwards, the back petals darker."""
    for dx, lean, k, lift in ((-3.6, -1, .96, -1), (3.6, 1, .96, -1), (-6.4, -3.4, .7, 0), (6.4, 3.4, .7, 0), (0, 0, .86, 0)):
        a, lean = x + dx * wide, lean * wide
        c.plate([(a - 2.4, y), (a - 3.3 + lean * .5, y + h * k * .5), (a + lean, y + h * k), (a + 3.3 + lean * .5, y + h * k * .5), (a + 2.4, y)], LOTUS, bevel=1.5, lift=lift)


# ---------------- Gloves: the back of a right hand, fingers up ----------------

FINGERS = ((-7.4, 21.6), (-3, 25.4), (1.4, 26), (5.6, 23))


def hand(c, col, fingers=None, thumb=None, r=2.5):
    """Four fingers, a thumb and the back of the hand (y 11 to 28)."""
    for x, y in FINGERS:
        c.limb([(x * .9, 15, r), (x, y, r)], fingers or col)
    c.limb([(4, 11.6, 3), (9, 14.4, 2.7), (11, 18.6, 2.3)], thumb or col)
    c.plate([(-9.4, 19), (7.4, 19), (7, 9), (-8, 9)], col, bevel=2.4)


def bell(c, col, top=11.4, half=7.6, foot=11.4, low=2, **k):
    """A cuff that widens to the wrist's end."""
    c.plate([(-half - .6, top), (half, top), (foot, low), (-foot - .6, low)], col, bevel=1.8, **k)


def copper_gloves(c):
    hand(c, HIDE)
    c.plate([(-8.4, 19.6), (6.4, 19.6), (5.4, 11), (-7, 11)], M["copper"], bevel=2.2)
    bell(c, M["copper"])
    c.limb([(-11, 3, 1.3), (10.4, 3, 1.3)], HIDE)


def titanium_gloves(c):
    col = M["titanium"]
    hand(c, col)
    for x, y in FINGERS:
        for d in (1.6, 5):
            c.carve([(x - 2, y - d), (x + 2, y - d)], 2)
    for y in (18.6, 15):
        c.carve([(-8, y), (6.4, y)], 2)
    bell(c, TEALCLOTH, 9, 8.6, 11.6)
    c.plate([(-9.4, 12.4), (8.8, 12.4), (10.4, 6), (-11, 6)], col, bevel=1.4)
    c.carve([(-10, 9.2), (9.4, 9.2)], 2)


def astralite_gloves(c):
    col = M["astralite"]
    hand(c, col)
    for x, y in FINGERS:
        c.limb([(x * .95 - 1.2, 19.4, 1.4), (x * .95 + 1.2, 19.4, 1.4)], PALEGOLD)
    c.plate([(-12.6, 9.4), (-7, 7.6), (-.6, 12.4), (6, 7.6), (11.8, 9.4), (9.6, 2), (-10.4, 2)], PALEGOLD, bevel=1.4)
    c.plate([(-10, 6.8), (-6.6, 5.4), (-.6, 9.4), (5.6, 5.4), (9.2, 6.8), (8, 2), (-9, 2)], col, bevel=1.2)
    star(c, -.8, 14.6, 4.2, WHITE)


def leather_gloves(c):
    col = LEATHER["leather"]
    hand(c, col)
    bell(c, col, 12, 7.4, 10.4)
    c.plate([(-10.4, 7), (9.4, 7), (11, 2), (-12, 2)], CREAM, bevel=1.4)
    for y in (9.8, 13.4, 17):
        c.limb([(-3.4, y + 1.2, .9), (1.8, y - .6, .9)], CREAM, edge=0)


def crocskin_gloves(c):
    hand(c, CROC)
    for x, y in FINGERS:
        c.plate([(x - 1.9, y + .4), (x + 1.9, y + .4), (x + .2, y + 4.4)], BONE, bevel=.7)
    for x in (-5.4, -.8, 3.8):
        c.plate([(x - 2, 14), (x, 18.4), (x + 2, 14)], CROC, bevel=.8, lift=1, edge=0)
    c.plate([(-9.4, 9), (8.4, 9), (10.4, 2), (-11.4, 2)], CREAM, bevel=1.4)
    for x in (-6, -.6, 4.8):
        c.plate([(x - 2.4, 8.6), (x + 2.4, 8.6), (x, 4)], CROC, bevel=.6, edge=0)


def rifthide_gloves(c):
    hand(c, LEATHER["rifthide"])
    bell(c, VOID, 9, 9, 10.8)
    points(c, (-7, -.6, 5.8), 8, 5.4, VOID, w=3.4, up=True)
    cracks(c, [(-6.6, 24), (-3.6, 18.6), (-.6, 15.4), (-1.4, 5)], [(-.6, 15.4), (2.4, 18.6), (1.4, 24)])


def linen_gloves(c):
    """Fingers bare of trim, the wrist wound round with cloth."""
    hand(c, LINEN)
    bell(c, LINEN, 13, 7.2, 8.8)
    for y in (12.4, 8.8, 5.2):
        c.carve([(-8.4, y - .8), (7.8, y + 1.2)], 2)
    c.limb([(-9, 3.2, 1.5), (8.4, 3.2, 1.5)], FLAX)


def lotus_gloves(c):
    hand(c, BLUSH)
    blossom(c, -.6, 3, 11)
    c.limb([(-10, 3.2, 1.7), (9, 3.2, 1.7)], PAD)


def astral_gloves(c):
    """Long, to the elbow."""
    hand(c, ASTRAL)
    bell(c, ASTRAL, 13, 7, 8.6)
    c.limb([(-8.6, 3.2, 1.6), (7.8, 3.2, 1.6)], PINK)
    c.limb([(-7.6, 11.6, 1.1), (6.8, 11.6, 1.1)], PINK)
    star(c, -.6, 16.6, 3.6, PALEGOLD)
    for x, y in ((-4.6, 7.4), (3.4, 8)):
        flat(c, box(x, y, x + 1.6, y + 1.6), WHITE, 3)


# ---------------- Boots: one, its toe to the right ----------------

def shaft(c, col, top=26, sole=None):
    """A tall boot, y 3 to top."""
    c.plate([(-9, top), (3, top), (3.4, 12), (12, 9.4), (13.4, 3), (-8.4, 3)], col, bevel=2.6)
    if sole:
        c.limb([(-8, 3, 1.6), (12.4, 3, 1.6)], sole, lift=-1)


def copper_boots(c):
    shaft(c, HIDE, 25, HIDE)
    c.plate([(4.4, 10.4), (9, 11.4), (13.6, 8), (13.8, 3), (4, 3)], M["copper"], bevel=1.8)
    c.plate([(-10.6, 28.6), (4.6, 28.6), (3.8, 20.6), (-9.6, 20.6)], M["copper"], bevel=1.8)


def titanium_boots(c):
    col = M["titanium"]
    c.plate([(-10, 29.4), (4, 29.4), (3.4, 23), (-9.4, 23)], TEALCLOTH, bevel=1.6)
    shaft(c, col, 26.4)
    for y in (22.4, 18.4, 14.4):
        c.carve([(-9, y), (3, y)], 2)
    c.carve([(2.4, 11.6), (1, 4)], 2)
    c.carve([(6.4, 10.4), (5.6, 4)], 2)
    c.carve([(10, 9), (9.8, 4)], 2)


def astralite_boots(c):
    col = M["astralite"]
    shaft(c, col, 26)
    for tip, y in (((-15, 25), 15.4), ((-14.6, 19.6), 11.6), ((-13, 14.4), 8)):
        c.plate([(-6, y + 1.8), tip, (-9.4, y - 2.6), (-5, y - 2)], PALEGOLD, bevel=1)
    c.plate([(-10, 25), (-10, 28.4), (-6, 26.8), (-3, 30), (0, 26.8), (4, 28.4), (4, 25), (3.6, 22.8), (-9.4, 22.8)], PALEGOLD, bevel=1.2)
    c.plate([(6, 11), (10, 10.6), (13.8, 7), (13.8, 3), (5, 3)], PALEGOLD, bevel=1.4)
    star(c, -.6, 16.4, 4, WHITE)


def leather_boots(c):
    col = LEATHER["leather"]
    shaft(c, col, 25, LEATHER["hardleather"])
    for y in (19, 15.4, 11.8):
        c.limb([(-1.6, y, .9), (3, y - 1, .9)], CREAM, edge=0)
    c.plate([(-10.8, 28.6), (4.8, 28.6), (4, 22), (-10, 22)], CREAM, bevel=1.8)


def crocskin_boots(c):
    """Not the Hunter's: ridges up the back and a cream front, where those have scales all over and a hide cuff."""
    for y in (21, 15, 9):
        c.plate([(-7.6, y + 3.4), (-13.4, y + 1.6), (-7.6, y - 2.4)], CROC, bevel=.8, lift=1)
    c.plate([(-9, 27), (3, 27), (3.4, 12), (12, 9.6), (13.4, 3), (-8.4, 3)], CROC, bevel=2.6)
    c.plate([(-1.8, 24), (3, 24), (3.4, 12.2), (8.4, 10.2), (7.4, 7), (-1.4, 9)], CREAM, bevel=1.2)
    for y in (20.4, 16.4, 12.6):
        c.carve([(-1.4, y), (3, y)], 1)
    c.limb([(-9, 26.4, 1.9), (3, 26.4, 1.9)], CROC, lift=-1)
    c.limb([(-8, 3, 1.4), (8, 3, 1.4)], CROC, lift=-1)
    for x in (6.6, 10.6):
        c.plate([(x - 1.8, 8), (x + 1.8, 7.4), (x + 1.8, 2)], BONE, bevel=.7)


def rifthide_boots(c):
    """The hide gone to mist at the foot."""
    shaft(c, LEATHER["rifthide"], 28)
    c.plate([(-8.6, 9), (-5.6, 14), (-3, 9.6), (.4, 13), (3, 9.4), (7, 12), (9, 9.4), (13.4, 8), (13.6, 2), (-9, 2)], VOID, bevel=1.4)
    cracks(c, [(-6.6, 26), (-3, 21), (-5.4, 16), (-2, 11), (2.4, 7.4), (8.4, 5.4)], [(-3, 21), (1.2, 24)])


def low(c, col, sole):
    """A shoe that ends at the ankle."""
    c.plate([(-12, 15.6), (-3, 15.6), (1, 12.4), (9, 10.4), (13.6, 6.4), (13.4, 3), (-12, 3)], col, bevel=2.4)
    oval(c, -7.4, 15.4, 4, 1.6, INK)
    c.limb([(-11.4, 3.2, 1.6), (12.4, 3.2, 1.6)], sole, lift=-1)


def linen_boots(c):
    """An ankle boot wound round with cloth."""
    c.plate([(-10, 22), (1, 22), (2, 12.4), (10, 10), (13.4, 5.6), (13, 3), (-9.6, 3)], LINEN, bevel=2.4)
    for a, b in (((-9.6, 17.4), (1.4, 19)), ((-9.6, 13), (1.8, 14.6)), ((-1, 4.6), (4, 11.6)), ((4.4, 4), (8.6, 10.2))):
        c.carve([a, b], 2)
    c.limb([(-9.8, 21.6, 1.8), (1, 21.6, 1.8)], FLAX)
    c.limb([(-9, 3, 1.6), (12, 3, 1.6)], HIDE, lift=-1)


def lotus_boots(c):
    c.curve([(8, 6.4, 3.2), (12.4, 7.4, 2.2), (13, 11.6, 1.2)], BLUSH)
    c.plate([(-11, 14), (-1, 14), (3, 11.4), (10.6, 9.4), (11, 3), (-11, 3)], BLUSH, bevel=2.4)
    blossom(c, -4.8, 11, 12, .8)
    c.limb([(-10.4, 3.4, 1.8), (10.4, 3.4, 1.8)], PAD)


def astral_boots(c):
    c.curve([(6, 6.6, 3.4), (11, 7, 2.6), (13.4, 11, 1.8), (11.4, 14.6, 1.1)], ASTRAL)
    c.plate([(-10.6, 20), (0, 20), (1.6, 12), (8.6, 9.6), (10, 3), (-10.4, 3)], ASTRAL, bevel=2.4)
    c.limb([(-10.6, 20, 1.9), (0, 20, 1.9)], PINK)
    c.limb([(-9.8, 3.2, 1.6), (10, 3.2, 1.6)], PINK)
    star(c, 11, 15.4, 3.6, PALEGOLD)
    star(c, -4.6, 12, 3.4, PALEGOLD)
    flat(c, box(2.6, 7, 4.2, 8.6), WHITE, 3)


ICONS = {"%s_%s" % (t, p): plain(globals()["%s_%s" % (t, p)]) for t in figures.KIND for p in ("gloves", "boots")}
