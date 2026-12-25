"""The gloves and boots of the armour sets (mockups/gloves-boots): the back of a right hand, fingers up (skill gloves and Hunter's are mitts), and one
boot, its toe to the right. Each keeps the shape and the mark of its set (plate.py, cloth.py, robes.py); a robe's boots are low, as its hem hides the rest."""
from ..beasts.clay import ramp
from ..plain import CREAM, EMBER, GOLD, HIDE, INK, RED, SEA, WHITE, WOOD, box, flat, oval, plain
from .cloth import (ASTRAL, BROWNFUR, CROC, FUR, LEATHER, MAMMOTH, MIST, PIG, SHADOW, SKY, SLABS, SNAKE, cracks, diamonds, locks, moss, points, slabs, slit,
                    stitches)
from .kit import BONE, MAIL, ORDER, PINK, VIOLET, star, METALS as M
from .plate import cross, diamond, leaf, sun
from .robes import (BLUSH, BUR, CHAR, COTTON, DUSKLEAF, FLAX, FOAM, LINEN, LOTUS, MAUVE, MOTH, NIGHTLEAF, PAD, PETAL, SEASILK, SHELL, WOOL, eyespot, flower,
                    fluff, foam)

TEALCLOTH = ramp("#0c2c32", "#1c545c", "#2f7d86", "#58aab0", "#a8dce0")
PALEGOLD = ramp("#6c5a2c", "#b49c5c", "#e8d9a0", "#fff4cc", "#ffffff")
VOID = ramp("#07050c", "#120c20", "#1e1634", "#33285a", "#5c4c90")


def blossom(c, x, y, h, wide=1):
    """A lotus opening upwards, the back petals darker."""
    for dx, lean, k, lift in ((-3.6, -1, .96, -1), (3.6, 1, .96, -1), (-6.4, -3.4, .7, 0), (6.4, 3.4, .7, 0), (0, 0, .86, 0)):
        a, lean = x + dx * wide, lean * wide
        c.plate([(a - 2.4, y), (a - 3.3 + lean * .5, y + h * k * .5), (a + lean, y + h * k), (a + 3.3 + lean * .5, y + h * k * .5), (a + 2.4, y)], LOTUS, bevel=1.5, lift=lift)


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


# ---------------- Gauntlets ----------------

def copper_gauntlets(c):
    hand(c, HIDE)
    c.plate([(-8.4, 19.6), (6.4, 19.6), (5.4, 11), (-7, 11)], M["copper"], bevel=2.2)
    bell(c, M["copper"])
    c.limb([(-11, 3, 1.3), (10.4, 3, 1.3)], HIDE)


def bronze_gauntlets(c):
    """A red cuff between two gold bands."""
    col = M["bronze"]
    hand(c, col)
    c.limb([(-8.6, 19, 1.5), (6.6, 19, 1.5)], GOLD)
    bell(c, RED, 12)
    for x in (-5, -.6, 3.8):
        c.carve([(x, 10), (x * 1.3, 4)], 1)
    c.limb([(-8.4, 12, 1.6), (7.4, 12, 1.6)], GOLD)
    c.limb([(-11, 3.2, 1.6), (10, 3.2, 1.6)], GOLD)


def iron_gauntlets(c):
    """Fingers of mail, a plate on the back of the hand."""
    hand(c, MAIL)
    for x, y in FINGERS:
        for d in (1, 4.4):
            c.carve([(x - 1.6, y - d), (x + 1.6, y - d - .8)], 1)
    c.plate([(-9, 19.6), (7, 19.6), (5.6, 10.4), (-7.4, 10.4)], M["iron"], bevel=2.2)
    for x in (-5.4, -.8, 3.8):
        c.ball(x, 17, 1.3, 1.3, M["steel"], edge=0)
    bell(c, M["iron"], 11, 7.4, 11)
    c.limb([(-10.6, 3.2, 1.8), (9.6, 3.2, 1.8)], MAIL)


def steel_gauntlets(c):
    """A knight's: a blue cuff, a gold cross."""
    col = M["steel"]
    hand(c, col)
    c.limb([(-8, 19.2, 1.2), (6.4, 19.2, 1.2)], GOLD)
    c.plate([(-9, 13), (8, 13), (12.4, 2), (-13.4, 2)], SEA, bevel=1.8)
    c.limb([(-8.6, 12.8, 1.4), (7.6, 12.8, 1.4)], GOLD)
    c.limb([(-12.4, 3, 1.4), (11.4, 3, 1.4)], GOLD)
    c.limb([(-.6, 10.6, 1), (-.6, 5, 1)], GOLD, edge=0)
    c.limb([(-3.4, 8.4, 1), (2.2, 8.4, 1)], GOLD, edge=0)


def titanium_gauntlets(c):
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


def duskite_gauntlets(c):
    """Every finger ends in a claw, and the cuff in spikes."""
    col = M["duskite"]
    for x, y in FINGERS:
        c.limb([(x * .9, 15, 2.4), (x, y - 2, 2.2)], col)
        c.plate([(x - 2.2, y - 1), (x + 2.2, y - 1), (x + .8, y + 4.6)], col, bevel=.8, lift=1)
    c.limb([(4, 11.6, 3), (9, 14.4, 2.6), (11, 17.6, 2)], col)
    c.plate([(9, 17), (12.8, 16.6), (12.6, 22)], col, bevel=.8, lift=1)
    c.plate([(-9.4, 19), (7.4, 19), (7, 9), (-8, 9)], col, bevel=2.4)
    c.plate([(-13.8, 12), (-7.6, 9), (-4.4, 12.4), (-.6, 8.4), (3.2, 12.4), (6.6, 9), (12.8, 12), (9.6, 2), (-10.6, 2)], VIOLET, bevel=1.6)
    diamond(c, -.8, 15.4, 3, PINK)


def starsteel_gauntlets(c):
    """A white wing spread each side of the wrist."""
    col = M["starsteel"]
    hand(c, col)
    c.limb([(-8, 19.2, 1.3), (6.4, 19.2, 1.3)], GOLD)
    for s, x in ((-1, -4), (1, 3)):
        for tip, y in (((x + s * 10.4, 13.4), 8.4), ((x + s * 10, 9), 6), ((x + s * 8.4, 4.6), 4)):
            c.plate([(x, y + 2.4), tip, (x + s * 4, y - 2.4), (x, y - 2)], WHITE, bevel=1)
    c.plate([(-6, 11.4), (5, 11.4), (6, 2), (-7, 2)], GOLD, bevel=1.4)
    diamond(c, -.6, 15.2, 2.8, WHITE)


def starforged_gauntlets(c):
    """Gold over the knuckles, a sun on the cuff."""
    col = M["starforged"]
    hand(c, col)
    for x, y in FINGERS:
        c.ball(x * .94, 19.6, 1.9, 1.9, GOLD)
    bell(c, GOLD, 12.6, 7.6, 12.4)
    c.plate([(-7.4, 10.6), (6.4, 10.6), (9, 4), (-10, 4)], col, bevel=1.2)
    sun(c, -.6, 8.4, 4.2)


def aurorite_gauntlets(c):
    """The cuff cut like leaves, veined with gold."""
    col = M["aurorite"]
    hand(c, col)
    for x, u in ((-6, -13), (4.8, 11.8)):
        c.plate([(x - 3, 10), (x + 3, 10), (u + 1, 5), (u, 1.6), (x - 2, 3)], col, bevel=1.3)
        c.limb([(x, 9, .9), (u, 3.4, .7)], GOLD, edge=0)
    c.plate([(-5.6, 12), (4.4, 12), (5.4, 6), (-.6, 1.4), (-6.6, 6)], col, bevel=1.6, lift=1)
    c.limb([(-.6, 9, 1), (-.6, 3, .8)], GOLD, edge=0)
    c.limb([(-8, 11.6, 1.6), (7, 11.6, 1.6)], GOLD)
    leaf(c, -.8, 17, 3.6)


def astralite_gauntlets(c):
    col = M["astralite"]
    hand(c, col)
    for x, y in FINGERS:
        c.limb([(x * .95 - 1.2, 19.4, 1.4), (x * .95 + 1.2, 19.4, 1.4)], PALEGOLD)
    c.plate([(-12.6, 9.4), (-7, 7.6), (-.6, 12.4), (6, 7.6), (11.8, 9.4), (9.6, 2), (-10.4, 2)], PALEGOLD, bevel=1.4)
    c.plate([(-10, 6.8), (-6.6, 5.4), (-.6, 9.4), (5.6, 5.4), (9.2, 6.8), (8, 2), (-9, 2)], col, bevel=1.2)
    star(c, -.8, 14.6, 4.2, WHITE)


# ---------------- Gloves ----------------

def leather_gloves(c):
    col = LEATHER["leather"]
    hand(c, col)
    bell(c, col, 12, 7.4, 10.4)
    c.plate([(-10.4, 7), (9.4, 7), (11, 2), (-12, 2)], CREAM, bevel=1.4)
    for y in (9.8, 13.4, 17):
        c.limb([(-3.4, y + 1.2, .9), (1.8, y - .6, .9)], CREAM, edge=0)


def hardleather_gloves(c):
    """An iron bar across the knuckles."""
    col = LEATHER["hardleather"]
    hand(c, col)
    c.limb([(-8, 19.4, 1.9), (6.4, 19.4, 1.9)], M["iron"])
    for x in (-5.6, -.8, 4):
        c.ball(x, 14.4, 1.2, 1.2, M["iron"], edge=0)
    bell(c, col, 11, 7.6, 10.6)
    c.limb([(-10.4, 3.2, 1.7), (9.4, 3.2, 1.7)], M["iron"])
    c.limb([(-8.6, 9.4, 1.5), (7.6, 9.4, 1.5)], HIDE)
    c.plate(box(-2.4, 7.4, 1.4, 11.4), M["iron"], bevel=.9)


def snakeskin_gloves(c):
    """Diamonds on the back, belly scales at the wrist."""
    hand(c, SNAKE)
    diamonds(c, ((-5, 16.4), (3.4, 16.4), (-.8, 13)), 2.9)
    for x, y in FINGERS[1:3]:
        diamonds(c, ((x, y - 1.6),), 1.9)
    c.plate([(-9, 10.6), (8, 10.6), (10, 2), (-11, 2)], CREAM, bevel=1.6)
    for y in (8, 5):
        c.carve([(-9.4, y), (8.4, y)], 1)


def pigskin_gloves(c):
    """Every finger with a small dark hoof, the wrist sewn up."""
    hand(c, PIG)
    for x, y in FINGERS + ((11, 18.4),):
        c.plate([(x - 2.2, y - .6), (x + 2.2, y - .6), (x + 1.8, y + 2.6), (x - 1.8, y + 2.6)], HIDE, bevel=1)
    bell(c, PIG, 11.6, 7.4, 9.8)
    stitches(c, ((-5, 10), (-.6, 10), (3.8, 10)), HIDE, 1.7)
    c.limb([(-9.6, 3.4, 1.9), (8.6, 3.4, 1.9)], HIDE)


def crocskin_gloves(c):
    hand(c, CROC)
    for x, y in FINGERS:
        c.plate([(x - 1.9, y + .4), (x + 1.9, y + .4), (x + .2, y + 4.4)], BONE, bevel=.7)
    for x in (-5.4, -.8, 3.8):
        c.plate([(x - 2, 14), (x, 18.4), (x + 2, 14)], CROC, bevel=.8, lift=1, edge=0)
    c.plate([(-9.4, 9), (8.4, 9), (10.4, 2), (-11.4, 2)], CREAM, bevel=1.4)
    for x in (-6, -.6, 4.8):
        c.plate([(x - 2.4, 8.6), (x + 2.4, 8.6), (x, 4)], CROC, bevel=.6, edge=0)


def frostfur_gloves(c):
    """Ice blue across the hand, a thick white cuff."""
    col = LEATHER["frostfur"]
    hand(c, col)
    c.plate([(-7.4, 18), (5.6, 18), (5, 12), (-6.6, 12)], SKY, bevel=1.4)
    star(c, -.8, 15, 2.8, WHITE)
    for x, y in ((-9.4, 8.4), (-4, 9.4), (2.4, 9.4), (8, 8.4), (-10, 4.4), (-4.4, 4), (2.6, 4), (8.8, 4.4)):
        c.ball(x, y, 3.5, 3.1, FUR)


def stonehide_gloves(c):
    """Plated to the last finger, moss at the wrist."""
    hand(c, SLABS)
    for x, y in FINGERS:
        c.carve([(x - 2, y - 1.8), (x + 2, y - 1.8)], 2)
    slabs(c, ((-5.8, 17.4, 5, 4.4), (-.6, 17.8, 4.8, 4.4), (4.4, 17.4, 4.6, 4.4), (-3.4, 13, 5.4, 3.8), (2.6, 13, 5.4, 3.8)))
    c.plate([(-9.6, 11), (8.6, 11), (11, 2), (-12, 2)], SLABS, bevel=1.8, lift=-1)
    slabs(c, ((-7.4, 6.4, 6, 5), (-.6, 6, 6.4, 5), (6.4, 6.4, 6, 5)))
    moss(c, ((-7.4, 10), (4, 9.4), (-2.6, 3.4)))


def shadowhide_gloves(c):
    """Thin fingers, and a cuff that never quite ends."""
    points(c, (-8.6, -3.4, 1.8, 7), 6, 5, SHADOW, 3)
    for x, y in FINGERS:
        c.limb([(x * .9, 15, 2.2), (x, y - .4, 1.9), (x * 1.06, y + 3.4, .8)], SHADOW)
    c.limb([(4, 11.6, 3), (9, 14.4, 2.3), (11.4, 19.4, 1)], SHADOW)
    c.plate([(-9, 19), (7, 19), (6.6, 9), (-8, 9)], SHADOW, bevel=2.4)
    bell(c, SHADOW, 11, 7.2, 10.4, 5)
    c.curve([(-8, 11.4, .9), (-.6, 9.8, .9), (6.8, 11.4, .9)], MIST, edge=0)
    for x in (-6, -.8, 4.4):
        c.limb([(x, 8, .8), (x * 1.16, 3.6, .8)], MIST, edge=0)


def mammoth_gloves(c):
    """Shaggy to the wrist and past it, done up with a tusk."""
    hand(c, MAMMOTH)
    locks(c, ((-6, 17), (-.8, 17.4), (4.2, 17)))
    bell(c, MAMMOTH, 13, 8.4, 11, 4)
    locks(c, ((-9.6, 6.4), (-4.8, 5.4), (0, 5.8), (4.6, 5.4), (9, 6.4)))
    c.limb([(-8.6, 11.6, 1.7), (7.6, 11.6, 1.7)], BROWNFUR)
    c.curve([(-5, 13.4, 1.8), (-.4, 11, 1.8), (4.6, 13.6, .8)], BONE)


def rifthide_gloves(c):
    hand(c, LEATHER["rifthide"])
    bell(c, VOID, 9, 9, 10.8)
    points(c, (-7, -.6, 5.8), 8, 5.4, VOID, w=3.4, up=True)
    cracks(c, [(-6.6, 24), (-3.6, 18.6), (-.6, 15.4), (-1.4, 5)], [(-.6, 15.4), (2.4, 18.6), (1.4, 24)])


def linen_gloves(c):
    """The wrist wound round with cloth."""
    hand(c, LINEN)
    bell(c, LINEN, 13, 7.2, 8.8)
    for y in (12.4, 8.8, 5.2):
        c.carve([(-8.4, y - .8), (7.8, y + 1.2)], 2)
    c.limb([(-9, 3.2, 1.5), (8.4, 3.2, 1.5)], FLAX)


def cotton_gloves(c):
    """Dress gloves: three darts down the back, a boll at the wrist."""
    hand(c, COTTON)
    for x in (-5, -.8, 3.4):
        c.carve([(x, 18.4), (x * .8 - .2, 13)], 2)
    c.plate([(-8.6, 10.6), (7.6, 10.6), (9.4, 2.6), (-10.4, 2.6)], WHITE, bevel=1.8)
    c.carve([(-9.4, 6.4), (8.4, 6.4)], 1)
    for a, b in ((-2, 9.6), (2, 9.6), (0, 12.4)):
        c.ball(a - .6, b, 2.3, 2.2, WHITE)


def wool_gloves(c):
    """Knitted, with a cuff of fleece."""
    hand(c, WOOL)
    for x, y in ((-5, 18), (-.8, 18.4), (3.4, 18), (-3, 14.4), (1.6, 14.4)):
        c.carve([(x - 1.6, y + 1), (x, y - .8), (x + 1.6, y + 1)], 1)
    for x, y in FINGERS[1:3]:
        c.carve([(x - 1.4, y - .6), (x, y - 2.2), (x + 1.4, y - .6)], 1)
    c.limb([(-8, 10, 1.4), (7, 10, 1.4)], WOOL, lift=-1)
    fluff(c, ((-9, 6.4), (-3.4, 6.8), (2.2, 6.8), (7.8, 6.4), (-6.4, 3.8), (-.6, 3.6), (5.2, 3.8)), 3.3)


def thistledown_gloves(c):
    """A ruff of spines round the wrist, down showing under it."""
    hand(c, MAUVE)
    fluff(c, ((-8, 4.4), (-3, 3.8), (2, 3.8), (7, 4.4)), 3, WHITE)
    for x, u, v in ((-7, -13.4, 6.4), (6, 12.4, 6.4), (-4.4, -7.4, 3), (3.4, 6.4, 3), (-.6, -.6, 2)):
        c.plate([(x - 2.8, 11.4), (x + 2.8, 11.4), (u, v)], BUR, bevel=1.1)
    c.limb([(-8, 11.4, 1.6), (7, 11.4, 1.6)], BUR)
    c.limb([(-.8, 14, .8), (-.8, 16.4, .8)], WHITE, edge=0)
    for u, v in ((-3.2, 1.6), (0, 2.8), (3.2, 1.6)):
        c.limb([(-.8, 16, .8), (-.8 + u, 16 + v, .9)], WHITE, edge=0)


def lotus_gloves(c):
    hand(c, BLUSH)
    blossom(c, -.6, 3, 11)
    c.limb([(-10, 3.2, 1.7), (9, 3.2, 1.7)], PAD)


def seasilk_gloves(c):
    """Foam at the cuff, a shell on the wrist."""
    hand(c, SEASILK)
    c.curve([(-7.4, 17, .9), (-4, 18.6, .9), (-.8, 17, .9), (2.4, 18.6, .9), (5.6, 17, .9)], FOAM, edge=0)
    bell(c, SEASILK, 12, 7.6, 10, 4)
    foam(c, 4.4, 9.6)
    c.limb([(-8.4, 11.6, 1.5), (7.4, 11.6, 1.5)], GOLD)
    c.plate([(-1.8, 7.4), (-5, 11.6), (-3.4, 14.4), (-.6, 15.2), (2.2, 14.4), (3.8, 11.6), (.6, 7.4)], SHELL, bevel=1.2)
    for x in (-2.6, -.6, 1.4):
        c.carve([(-.6 + (x + .6) * .3, 8.4), (x, 13.6)], 1)


def mothsilk_gloves(c):
    """A moth's eye on the back of the hand."""
    hand(c, MOTH)
    bell(c, MOTH, 11, 7.4, 10)
    c.limb([(-9.6, 3.2, 1.6), (8.6, 3.2, 1.6)], GOLD)
    fluff(c, ((-7.4, 9), (-3, 8.6), (1.8, 8.6), (6.4, 9)), 2.7)
    eyespot(c, -.8, 15.6, 4)


def nightbloom_gloves(c):
    """Leaves climbing from the cuff, a flower where they meet."""
    hand(c, DUSKLEAF)
    bell(c, DUSKLEAF, 10, 7.6, 9.8)
    points(c, (-7.6, -.6, 6.4), 5, 8.4, NIGHTLEAF, 3.6, True)
    points(c, (-4.2, 3), 4, 6.4, NIGHTLEAF, 3.2, True)
    c.limb([(-9.6, 3.6, 1.8), (8.6, 3.6, 1.8)], NIGHTLEAF)
    flower(c, -.6, 9, 2.7, PETAL)


def emberweave_gloves(c):
    """The fingertips still alight, and the cuff."""
    hand(c, CHAR)
    for x, y in FINGERS:
        c.ball(x, y + .6, 2.3, 2.1, EMBER)
        c.ball(x, y + 1.4, 1.1, 1, GOLD, edge=0)
    bell(c, CHAR, 11, 7.4, 10)
    points(c, (-7.6, -.6, 6.4), 2, 10, EMBER, 3.4, True)
    points(c, (-4.4, 3.2), 2, 7.6, EMBER, 3, True)
    points(c, (-7.6, -.6, 6.4), 2, 5.4, GOLD, 2.2, True)


def astral_gloves(c):
    """Long, to the elbow."""
    hand(c, ASTRAL)
    bell(c, ASTRAL, 13, 7, 8.6)
    c.limb([(-8.6, 3.2, 1.6), (7.8, 3.2, 1.6)], PINK)
    c.limb([(-7.6, 11.6, 1.1), (6.8, 11.6, 1.1)], PINK)
    star(c, -.6, 16.6, 3.6, PALEGOLD)
    for x, y in ((-4.6, 7.4), (3.4, 8)):
        flat(c, box(x, y, x + 1.6, y + 1.6), WHITE, 3)


# ---------------- Boots ----------------

def shaft(c, col, top=26, sole=None):
    """A tall boot, y 3 to top."""
    c.plate([(-9, top), (3, top), (3.4, 12), (12, 9.4), (13.4, 3), (-8.4, 3)], col, bevel=2.6)
    if sole:
        c.limb([(-8, 3, 1.6), (12.4, 3, 1.6)], sole, lift=-1)


def low(c, col, sole):
    """A shoe that ends at the ankle."""
    c.plate([(-12, 15.6), (-3, 15.6), (1, 12.4), (9, 10.4), (13.6, 6.4), (13.4, 3), (-12, 3)], col, bevel=2.4)
    oval(c, -7.4, 15.4, 4, 1.6, INK)
    c.limb([(-11.4, 3.2, 1.6), (12.4, 3.2, 1.6)], sole, lift=-1)


def copper_boots(c):
    shaft(c, HIDE, 25, HIDE)
    c.plate([(4.4, 10.4), (9, 11.4), (13.6, 8), (13.8, 3), (4, 3)], M["copper"], bevel=1.8)
    c.plate([(-10.6, 28.6), (4.6, 28.6), (3.8, 20.6), (-9.6, 20.6)], M["copper"], bevel=1.8)


def bronze_boots(c):
    """A hoplite's greave, shaped to the calf: a gold rim, a red cuff under it."""
    col = M["bronze"]
    shaft(c, col, 24)
    c.plate([(-9.8, 27), (3.8, 27), (3.4, 21), (-9.4, 21)], RED, bevel=1.4)
    c.limb([(-10, 28, 1.7), (4, 28, 1.7)], GOLD)
    c.limb([(-9.2, 20.4, 1.4), (3.2, 20.4, 1.4)], GOLD)
    c.carve([(-6, 16.6), (-3, 14.4), (.4, 16.6)], 2)
    c.carve([(-3, 14.4), (-3, 9)], 2)
    c.limb([(-8, 3.2, 1.6), (12.4, 3.2, 1.6)], GOLD, lift=-1)


def iron_boots(c):
    """Mail, with iron on the shin and the toes, one strap."""
    shaft(c, MAIL, 28)
    c.plate([(-6, 22.6), (4.4, 24), (4.6, 13), (-6, 12)], M["iron"], bevel=1.8)
    c.plate([(2, 10.6), (8.4, 10.8), (13.8, 7), (13.8, 2.6), (1, 2.6)], M["iron"], bevel=2)
    c.carve([(6.6, 10), (5.8, 3.4)], 2)
    c.limb([(-10, 27.4, 1.8), (4, 27.4, 1.8)], M["iron"])
    c.limb([(-9.4, 17, 1.5), (4.6, 17.6, 1.5)], HIDE)
    c.ball(-1, 17.4, 2, 2, GOLD)


def steel_boots(c):
    """A blue cuff, a gold cross and a knight's long toe."""
    col = M["steel"]
    c.plate([(-9, 26), (2.4, 26), (2.8, 12.4), (8, 10), (15, 3.6), (14.8, 2.4), (-8.4, 2.4)], col, bevel=2.4)
    c.carve([(3, 11), (1, 3.4)], 2)
    c.carve([(7, 9.6), (6, 3.4)], 2)
    c.plate([(-10.8, 29.6), (4.4, 29.6), (3.4, 22.4), (-9.8, 22.4)], SEA, bevel=1.6)
    c.limb([(-10, 22.4, 1.4), (3.4, 22.4, 1.4)], GOLD)
    cross(c, -3.2, 15.6, 3.6)


def titanium_boots(c):
    col = M["titanium"]
    c.plate([(-10, 29.4), (4, 29.4), (3.4, 23), (-9.4, 23)], TEALCLOTH, bevel=1.6)
    shaft(c, col, 26.4)
    for y in (22.4, 18.4, 14.4):
        c.carve([(-9, y), (3, y)], 2)
    c.carve([(2.4, 11.6), (1, 4)], 2)
    c.carve([(6.4, 10.4), (5.6, 4)], 2)
    c.carve([(10, 9), (9.8, 4)], 2)


def duskite_boots(c):
    """Spikes at the top, the heel and the toe."""
    col = M["duskite"]
    for y in (18, 11):
        c.plate([(-7, y + 3), (-14, y + 3.4), (-7, y - 2.4)], col, bevel=1)
    c.plate([(-10.4, 30), (-6.4, 25.4), (-3, 28.4), (0, 25.4), (5, 30), (3.4, 12.4), (9, 9.6), (15, 4), (14.6, 2.4), (-8.6, 2.4)], col, bevel=2.2)
    c.limb([(-9, 22.4, 1.5), (3.4, 22.4, 1.5)], VIOLET)
    c.carve([(5, 10.4), (4, 3.4)], 2)
    diamond(c, -2.8, 15.4, 3.2, PINK)


def starsteel_boots(c):
    """Feathers standing round the top, gold at the toe."""
    col = M["starsteel"]
    shaft(c, col, 23)
    for x, u, h in ((-8, -12, 28), (2, 6, 28), (-5, -6.8, 30), (-1, .8, 30)):
        c.plate([(x - 2.4, 20), (u - 1.4, h - 3), (u, h), (u + 1.8, h - 3.6), (x + 2.4, 20)], WHITE, bevel=1.1)
    c.limb([(-9.4, 20.6, 1.8), (3.4, 20.6, 1.8)], GOLD)
    c.plate([(6, 11), (10, 10.6), (13.8, 7), (13.8, 3), (5, 3)], GOLD, bevel=1.4)
    diamond(c, -2.8, 13.4, 3, WHITE)


def starforged_boots(c):
    """A sun on the shin, the sole still glowing."""
    col = M["starforged"]
    shaft(c, col, 27)
    c.plate([(6.4, 10.8), (10, 10.4), (13.8, 7), (13.8, 3), (5.4, 3)], GOLD, bevel=1.4)
    c.limb([(-8, 3, 2), (12.4, 3, 2)], EMBER)
    c.plate([(-10.6, 29.6), (4.6, 29.6), (3.8, 24.4), (-9.8, 24.4)], GOLD, bevel=1.4)
    sun(c, -2.8, 16.6, 4.6)


def aurorite_boots(c):
    """Tall leaves for a cuff, the toe a leaf curling up."""
    col = M["aurorite"]
    c.curve([(6, 6, 3), (11.4, 6, 2.4), (14, 9, 1.4), (13.6, 12, .7)], col)
    c.plate([(-9, 23), (3, 23), (3.4, 12), (9, 9.4), (10.4, 2.6), (-8.4, 2.6)], col, bevel=2.6)
    for x, u, h in ((-8, -11.6, 27.6), (2, 5.6, 27.6), (-3, -3, 30.4)):
        c.plate([(x - 3, 19), (u - 1.8, h - 4.6), (u, h), (u + 1.8, h - 4.6), (x + 3, 19)], col, bevel=1.3, lift=1 if u == -3 else 0)
        c.limb([(x, 20, .8), (u, h - 3, .7)], GOLD, edge=0)
    c.limb([(-9.2, 18.8, 1.6), (3.2, 18.8, 1.6)], GOLD)
    leaf(c, -2.6, 11.4, 3.8)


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


def hardleather_boots(c):
    """An iron toecap and two buckled straps."""
    col = LEATHER["hardleather"]
    shaft(c, col, 27, WOOD)
    c.plate([(6, 10.8), (10, 10.2), (13.8, 7), (13.8, 3), (5.4, 3)], M["iron"], bevel=1.6)
    c.limb([(-9.4, 26.4, 1.8), (3.4, 26.4, 1.8)], M["iron"])
    for y in (20.4, 13.4):
        c.limb([(-9, y, 1.5), (3.4, y, 1.5)], HIDE)
        c.plate(box(-3.6, y - 2, .4, y + 2), M["iron"], bevel=.9)


def snakeskin_boots(c):
    """The toe is the snake's own head."""
    c.plate([(-9, 26), (3, 26), (3.4, 12.6), (-1, 3), (-8.4, 3)], SNAKE, bevel=2.4)
    c.limb([(-7.6, 3.4, 1.7), (12, 3.4, 1.7)], CREAM, lift=-1)
    c.plate([(-3, 12), (4, 13.4), (10, 12.4), (15, 8.4), (14.6, 5.2), (-3, 4.6)], SNAKE, bevel=2)
    slit(c, 8.4, 9.4)
    c.plate([(10.4, 5.4), (13.4, 5.4), (12.2, 1.6)], WHITE, bevel=.6)
    diamonds(c, ((-5.4, 19), (0, 17), (-5, 11.4)), 2.8)
    c.plate([(-10.6, 29), (4.6, 29), (3.8, 23.4), (-9.8, 23.4)], CREAM, bevel=1.4)
    c.carve([(-10, 26.2), (4, 26.2)], 1)


def pigskin_boots(c):
    """Short, sewn up the side, with a cloven toe."""
    c.plate([(-10, 22), (2, 22), (3, 12.4), (8, 11), (9, 3), (-9.6, 3)], PIG, bevel=2.6)
    c.plate([(6, 11.4), (10, 11), (14.6, 6.4), (14.4, 2.4), (4.4, 2.4)], HIDE, bevel=1.6)
    c.carve([(14, 6.8), (7.4, 5.6)], 2)
    c.plate([(-11.4, 25.4), (3.4, 25.4), (2.6, 20), (-10.6, 20)], PIG, bevel=1.6, lift=1)
    stitches(c, ((-3.6, 16.6), (-3.6, 11.6), (-3.6, 6.6)), HIDE, 1.8)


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


def frostfur_boots(c):
    """Fur all over, tied on with ice-blue straps."""
    col = LEATHER["frostfur"]
    c.plate([(-11, 25), (3.4, 25), (4.6, 13), (11.6, 11), (14, 6.4), (13.6, 2.6), (-10.6, 2.6)], col, bevel=3)
    for a, b in (((-10.4, 19.6), (4, 14.6)), ((-10.6, 14), (4, 20.2))):
        c.limb([a + (1.2,), b + (1.2,)], SKY)
    c.limb([(-10, 8.6, 1.2), (6, 11.6, 1.2)], SKY)
    for x in (-10, -5.4, -.8, 3.8):
        c.ball(x, 25.4, 3.4, 3.4, FUR)
    for x, y in ((-9, 4), (-4, 3.4), (1, 3.4), (6, 3.6), (11.4, 4.4)):
        c.ball(x, y, 3.1, 2.4, FUR)


def stonehide_boots(c):
    """Slab on slab, moss in the cracks."""
    shaft(c, SLABS, 27)
    slabs(c, ((-6.4, 24, 6, 5), (.4, 23.4, 6.4, 5), (-5, 18, 7.4, 5), (1.6, 17.8, 4.4, 5), (-6.4, 12, 5.4, 5), (-.2, 12, 6, 5.4), (-5, 5.6, 7, 5), (2.4, 5.8, 6.4, 5.6), (9.6, 5.6, 6.4, 5.4)))
    moss(c, ((-8, 20.8), (2, 14.8), (6, 9.6)))


def shadowhide_boots(c):
    """Torn at the top, the toe a curl of smoke."""
    c.curve([(6, 6, 3.2), (11, 5.6, 2.4), (14, 9, 1.4), (12, 12, .7)], SHADOW)
    c.plate([(-10, 29.6), (-6.6, 24), (-3.4, 28), (-.6, 23.6), (4.6, 29.6), (3.4, 12.4), (8.6, 9.4), (9.6, 2.6), (-8.4, 2.6)], SHADOW, bevel=2.4)
    c.curve([(-9, 23.6, .9), (-4.6, 20, .9), (-1.6, 21, .9), (3, 18, .9)], MIST, edge=0)
    c.curve([(-6.4, 16, .9), (-4, 11, .9), (1, 8, .9), (7, 6, .9)], MIST, edge=0)


def mammoth_boots(c):
    """A mammoth's own foot, toenails and all."""
    c.plate([(-11, 27), (6, 27), (7, 14), (11.4, 9.4), (12.4, 2.6), (-11.4, 2.6)], MAMMOTH, bevel=3)
    locks(c, ((-8.4, 20), (-3, 19.4), (2.6, 20), (-6, 13.4), (0, 13), (5.4, 13), (-9, 8.6)))
    c.plate([(-12, 29.6), (7, 29.6), (6.4, 24), (-11.4, 24)], BROWNFUR, bevel=1.6)
    c.curve([(-6, 27.6, 1.7), (-2, 25.6, 1.7), (2.4, 28.4, .8)], BONE)
    for x in (.4, 5.6, 10.8):
        c.ball(x, 4.4, 2.4, 2.6, BONE)


def rifthide_boots(c):
    """The hide gone to mist at the foot."""
    shaft(c, LEATHER["rifthide"], 28)
    c.plate([(-8.6, 9), (-5.6, 14), (-3, 9.6), (.4, 13), (3, 9.4), (7, 12), (9, 9.4), (13.4, 8), (13.6, 2), (-9, 2)], VOID, bevel=1.4)
    cracks(c, [(-6.6, 26), (-3, 21), (-5.4, 16), (-2, 11), (2.4, 7.4), (8.4, 5.4)], [(-3, 21), (1.2, 24)])


def linen_boots(c):
    """An ankle boot wound round with cloth."""
    c.plate([(-10, 22), (1, 22), (2, 12.4), (10, 10), (13.4, 5.6), (13, 3), (-9.6, 3)], LINEN, bevel=2.4)
    for a, b in (((-9.6, 17.4), (1.4, 19)), ((-9.6, 13), (1.8, 14.6)), ((-1, 4.6), (4, 11.6)), ((4.4, 4), (8.6, 10.2))):
        c.carve([a, b], 2)
    c.limb([(-9.8, 21.6, 1.8), (1, 21.6, 1.8)], FLAX)
    c.limb([(-9, 3, 1.6), (12, 3, 1.6)], HIDE, lift=-1)


def cotton_boots(c):
    """Quilted slippers with a boll on the toe."""
    low(c, COTTON, WHITE)
    for a, b in (((-9, 12.6), (-3, 5)), ((-2.6, 13), (2.4, 5)), ((-9.6, 6), (-4, 13)), ((-3, 5.4), (2, 11.6))):
        c.carve([a, b], 1)
    for x in (-11, -7.4, -3.8):
        c.ball(x, 16, 2.6, 2.4, WHITE)
    for a, b in ((7, 11), (11, 10.4), (9.2, 14)):
        c.ball(a, b, 2.6, 2.5, WHITE)


def wool_boots(c):
    """Knitted to the ankle, fleece round the top, one gold button."""
    c.plate([(-10, 21), (1, 21), (2.4, 12.4), (9.4, 10.4), (13.4, 6), (13, 3), (-9.6, 3)], WOOL, bevel=2.6)
    for x, y in ((-6, 15), (-6, 10), (-1.6, 12.4), (-1.6, 7), (3, 7.6), (7.6, 7)):
        c.carve([(x - 1.8, y + 1.2), (x, y - .8), (x + 1.8, y + 1.2)], 1)
    fluff(c, ((-10, 20.4), (-5.4, 21), (-.8, 21), (3, 20.2)), 3.3)
    c.limb([(-9, 3, 1.6), (12, 3, 1.6)], HIDE, lift=-1)
    c.ball(-.6, 16.4, 1.7, 1.7, GOLD)


def thistledown_boots(c):
    """A leaf laid over the toe, down round the ankle."""
    low(c, MAUVE, BUR)
    fluff(c, ((-11.4, 15.8), (-7.4, 17.4), (-3.4, 15.8)), 2.9, WHITE)
    c.plate([(-1, 13), (3, 14.6), (9, 12.6), (14.8, 14.4), (12.6, 8), (13, 4.6), (7, 5.4), (1, 6.4)], BUR, bevel=1.5)
    c.carve([(.4, 10), (11.6, 9.4)], 1)
    for x in (-9, -5):
        c.plate([(x - 1.8, 4), (x + 1.8, 4), (x, 8.4)], BUR, bevel=.8)


def lotus_boots(c):
    c.curve([(8, 6.4, 3.2), (12.4, 7.4, 2.2), (13, 11.6, 1.2)], BLUSH)
    c.plate([(-11, 14), (-1, 14), (3, 11.4), (10.6, 9.4), (11, 3), (-11, 3)], BLUSH, bevel=2.4)
    blossom(c, -4.8, 11, 12, .8)
    c.limb([(-10.4, 3.4, 1.8), (10.4, 3.4, 1.8)], PAD)


def seasilk_boots(c):
    """A shell stands on the toe, foam at the ankle."""
    low(c, SEASILK, GOLD)
    for x, y in ((-11.4, 15), (-7.4, 16.6), (-3.4, 15.2)):
        c.ball(x, y, 2.8, 2.4, FOAM)
    c.curve([(-10, 8.6, .9), (-6, 10.4, .9), (-2, 8.4, .9), (1.6, 10, .9)], FOAM, edge=0)
    c.plate([(6.4, 7), (1.6, 13.4), (3, 17.4), (7.4, 19), (11.8, 17.4), (13.4, 13.4), (9, 7)], SHELL, bevel=1.4)
    for x, y in ((3.6, 15.6), (7.6, 17.4), (11.4, 15.6)):
        c.carve([(7.7 + (x - 7.7) * .3, 9), (x, y)], 1)
    c.ball(7.7, 7.6, 1.9, 1.9, WHITE)


def mothsilk_boots(c):
    """Two gold feelers at the toe, an eye on the side."""
    for tip in ((10, 18.6), (15, 15)):
        c.limb([(9.4, 9, 1.1), (11 if tip[0] < 12 else 13, 13.4 if tip[0] < 12 else 11.4, 1), tip + (.9,)], GOLD)
    low(c, MOTH, GOLD)
    fluff(c, ((-11.4, 16), (-7.4, 17.4), (-3.4, 16)), 2.9)
    eyespot(c, -1.6, 8.6, 3.7)


def nightbloom_boots(c):
    """Leaves up round the ankle, a flower on the toe."""
    points(c, (-10.4, -6.4, -2.4), 13, 9, NIGHTLEAF, 3, True)
    c.curve([(8, 6, 2.8), (12.6, 7, 1.9), (13.6, 11, .8)], NIGHTLEAF)
    c.plate([(-12, 15), (-1.6, 15), (2.4, 11.6), (9, 9.6), (11, 3), (-12, 3)], DUSKLEAF, bevel=2.4)
    points(c, (-9, -4), 14.4, 5, NIGHTLEAF, 2.8)
    c.limb([(-11.4, 3.4, 1.6), (10.4, 3.4, 1.6)], NIGHTLEAF)
    flower(c, 4.4, 11.6, 2.8, PETAL)


def emberweave_boots(c):
    """Charred to the ankle, burning from the sole up."""
    c.plate([(-10, 23), (1, 23), (2, 12.4), (10, 10), (13.4, 5.6), (13, 3), (-9.6, 3)], CHAR, bevel=2.4)
    points(c, (-7.4, -1.4, 4.6, 10.4), 2, 8, EMBER, 3.4, True)
    points(c, (-4.4, 1.6, 7.6), 2, 5.4, GOLD, 2.4, True)
    c.limb([(-10, 22.4, 1.8), (1, 22.4, 1.8)], EMBER)
    c.curve([(-4.6, 20, .9), (-2.6, 16.6, .9), (-4.6, 13, .9)], EMBER, edge=0)


def astral_boots(c):
    c.curve([(6, 6.6, 3.4), (11, 7, 2.6), (13.4, 11, 1.8), (11.4, 14.6, 1.1)], ASTRAL)
    c.plate([(-10.6, 20), (0, 20), (1.6, 12), (8.6, 9.6), (10, 3), (-10.4, 3)], ASTRAL, bevel=2.4)
    c.limb([(-10.6, 20, 1.9), (0, 20, 1.9)], PINK)
    c.limb([(-9.8, 3.2, 1.6), (10, 3.2, 1.6)], PINK)
    star(c, 11, 15.4, 3.6, PALEGOLD)
    star(c, -4.6, 12, 3.4, PALEGOLD)
    flat(c, box(2.6, 7, 4.2, 8.6), WHITE, 3)


LEATHERS = "leather hardleather snakeskin pigskin crocskin frostfur stonehide shadowhide mammoth rifthide".split()
CLOTHS = "linen cotton wool thistledown lotus seasilk mothsilk nightbloom emberweave astral".split()
SETS = [m + "_gauntlets" for m in ORDER] + [t + "_gloves" for t in LEATHERS + CLOTHS] + [t + "_boots" for t in list(ORDER) + LEATHERS + CLOTHS]
ICONS = {k: plain(globals()[k]) for k in SETS}
