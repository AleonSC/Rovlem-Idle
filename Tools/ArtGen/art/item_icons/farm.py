"""What grows, what is gathered and what the animals give, in the icon standard; the seeds in their pouch, the fruit trees as saplings."""
import math

from ..beasts.clay import ramp
from ..plain import CREAM, EMBER, GOLD, RED, SACK, WHITE, WOOD, box, flat, oval, plain
from .food import BUTTER, CAPGLOW, GRAPE, GREEN, HERBGREY, HIDEY, HOTRED, LILAC, MOONY, NETTLE, ORANGE, PUMPKIN, ROASTED, ROSY, TRUFFLE, YOLK, moon
from .kit import star

EARTH = ramp("#24160e", "#442a1a", "#6a452c", "#94684a", "#c49c7c")
ONION = ramp("#542408", "#a05420", "#dc8c40", "#f8c080", "#ffe8c4")
STRAW = ramp("#6c4410", "#b07c20", "#e8b844", "#fcdc7c", "#fff4c0")
PALEBLUE = ramp("#243c70", "#4468a8", "#7ca0dc", "#b4d0f8", "#e8f4ff")
MELON = ramp("#8c5c14", "#d0a03c", "#fcdc84", "#fff0bc", "#fffce8")
PEAR = ramp("#4c5010", "#8c9420", "#c8d040", "#ecf084", "#fcfcc8")
PLUMMY = ramp("#20103c", "#442270", "#6c3ca4", "#9c6cd4", "#d4b4f8")
CHERRY = ramp("#480814", "#8c1024", "#d02840", "#f8687c", "#ffc0c8")
LEAFY = GREEN
BLOOM = ramp("#4c4488", "#8c84cc", "#d0ccf8", "#f4f0ff", "#ffffff")
MINT = ramp("#0c3820", "#1c7440", "#40b468", "#84e498", "#ccffd4")
WOOLLY = ramp("#70685c", "#b8b0a0", "#ece8dc", "#fffef8", "#ffffff")
HONEY = ramp("#6c2c04", "#b8600c", "#f0a020", "#ffd050", "#fff0a8")
CLOTHY = ramp("#5c4830", "#947850", "#c8a878", "#e8d0a4", "#fff0d0")


def leaf(c, x, y, tx, ty, w, col, vein=True, **k):
    """A leaf from (x, y) to its tip."""
    dx, dy = tx - x, ty - y
    n = math.hypot(dx, dy)
    px, py = -dy / n * w, dx / n * w
    c.plate([(x, y), (x + dx * .3 + px, y + dy * .3 + py), (x + dx * .65 + px * .8, y + dy * .65 + py * .8), (tx, ty),
             (x + dx * .65 - px * .8, y + dy * .65 - py * .8), (x + dx * .3 - px, y + dy * .3 - py)], col, bevel=1.1, **k)
    if vein:
        c.carve([(x + dx * .1, y + dy * .1), (x + dx * .75, y + dy * .75)], 1)


# ---------------- Crops ----------------

def potato(c):
    c.ball(5, 20.4, 8.6, 7.4, HIDEY, deg=-24, lift=-1)
    c.ball(-2, 11.6, 11.8, 9.2, HIDEY, deg=18)
    for x, y in ((-7.4, 12), (-1, 16), (3.6, 10), (-3, 6.4)):
        c.limb([(x - .9, y, .8), (x + .9, y + .4, .8)], HIDEY, edge=0, lift=-2)


def onion(c):
    for x in (-3, 0, 3):
        c.limb([(x * .6, 5, .9), (x * 1.4, 2.2, .7)], CREAM)
    c.plate([(-3, 21), (-1.6, 29.6), (.4, 26), (3, 29), (3.4, 21)], ONION, bevel=1.2)
    c.plate([(-3.4, 4), (-9.6, 6.6), (-13, 12), (-12, 17), (-7, 20.6), (-2, 23.4), (2, 23.4), (7, 20.6), (12, 17), (13, 12), (9.6, 6.6), (3.4, 4)], ONION, bevel=3.6)
    for x in (-1, 1):
        c.carve([(1.4 * x, 23), (5 * x, 18.4), (6.4 * x, 12), (4 * x, 5.6)], 1)


def cabbage(c):
    c.ball(0, 15.4, 13, 12, GREEN)
    c.ball(0, 17, 9.4, 9.4, NEWLEAF)
    c.plate([(-14, 14), (-13, 20), (-7, 17.4), (-1.6, 10.4), (0, 3), (-7, 2), (-12.6, 6.6)], GREEN, bevel=2.2, lift=1)
    c.plate([(14, 14), (13, 20), (7, 17.4), (1.6, 10.4), (0, 3), (7, 2), (12.6, 6.6)], GREEN, bevel=2.2)
    for s in (-1, 1):
        c.limb([(1.4 * s, 3.4, 1.1), (7 * s, 9.4, .9), (11.4 * s, 15.4, .7)], NEWLEAF, edge=0, lift=1)
    c.limb([(0, 12, .9), (.6, 23, .8)], NEWLEAF, edge=0, lift=2)
    c.limb([(.4, 17, .8), (5, 21.4, .7)], NEWLEAF, edge=0, lift=2)


NEWLEAF = ramp("#3c7424", "#6cb43c", "#a4e068", "#d4fca4", "#f4ffdc")


def ear(c, x, y, a, col):
    """A plump head of grain leaning by a."""
    for i in range(4):
        for s in (-1, 1):
            c.ball(x + a * i * 2.6 + s * 2, y + i * 2.8, 2.1, 2.3, col)
    c.ball(x + a * 10, y + 11, 1.7, 2.3, col)


def sheaf(stalk, grain, band, heads=ear):
    def draw(c):
        for x in (-7, -3.4, 0, 3.4, 7):
            c.limb([(x * 1.1, 2.6, 1.4), (x * .42, 10, 1.4), (x * 1.1, 18, 1.2)], stalk)
        for x, y, a in ((-7.4, 14, -.4), (7.4, 14, .4), (0, 17, 0)):
            heads(c, x, y, a, grain)
        c.limb([(-4.4, 9.6, 1.9), (4.4, 9.6, 1.9)], band)
    return plain(draw)


def star_ear(c, x, y, a, col):
    c.limb([(x, y - 2, 1.4), (x + a * 4, y + 5, 1.2)], STARSTALK)
    star(c, x + a * 3, y + 7, 5.6, col, points=4, inner=.46)


STARSTALK = ramp("#142c54", "#28548c", "#4c88c8", "#88bcf0", "#d0ecff")


def pumpkin(c):
    for x, r in ((-8.4, 5.6), (8.4, 5.6), (-4.4, 6.4), (4.4, 6.4), (0, 6)):
        c.ball(x, 12.4, r, 10.4 - abs(x) * .14, PUMPKIN)
    c.limb([(0, 21.6, 2.4), (1.4, 25.4, 2), (4.4, 28, 1.6)], ramp("#1c3010", "#3c5c1c", "#6c8c34", "#a0bc5c", "#dcec9c"))
    leaf(c, -1, 22, -10, 25.6, 3.4, GREEN)


def moonmelon(c):
    """Halved: pale rind, golden flesh, the pips in its middle."""
    c.ball(-1.4, 17, 12.4, 12, PALEBLUE)
    for x in (-9, -4):
        c.curve([(x + 7, 28, 1), (x, 19, 1.1), (x + 2, 8, 1)], PALEBLUE, edge=0, lift=-1)
    c.ball(3, 14.4, 11, 11.6, PALEBLUE, lift=1)
    oval(c, 3, 14.4, 9.4, 10, MELON, 2)
    oval(c, 3, 14.4, 7.8, 8.4, MELON, 3)
    c.ball(3, 14.4, 4, 5.4, HONEY)
    for x, y in ((2, 17), (4.6, 14.6), (2, 12)):
        flat(c, box(x - 1, y - 1, x, y + 1), CREAM, 4)


def emberpepper(c):
    c.curve([(-8.4, 20.4, 5), (-6.4, 13, 5.2), (-1, 7.6, 4.8), (6, 6, 3.8), (11, 8.4, 2.2), (13.4, 12.4, .8)], HOTRED)
    c.curve([(-4.4, 17.6, 1.2), (-2, 13, 1.3), (3, 9.6, 1.1), (7.4, 8.8, .8)], EMBER, edge=0, lift=1)
    c.plate([(-14, 18.4), (-13.4, 24), (-9, 26.4), (-4, 25), (-2.6, 20), (-5.6, 21.4), (-8, 18), (-10.6, 21)], GREEN, bevel=1.2)
    c.curve([(-8.6, 25, 1.7), (-7.4, 28, 1.5), (-3.6, 29, 1.3)], GREEN)


# ---------------- Fruit ----------------

def apple(c):
    c.plate([(-1, 24.4), (-6, 26), (-11.4, 23), (-13.4, 16), (-11, 8), (-5.4, 2.8), (0, 4), (5.4, 2.8), (11, 8), (13.4, 16), (11.4, 23), (6, 26), (1, 24.4)], RED, bevel=4)
    c.limb([(0, 23, 1.4), (1, 29, 1.2)], WOOD)
    leaf(c, 1.4, 25.6, 10, 29.4, 2.6, GREEN)
    flat(c, box(-8, 18, -5, 21), RED, 4)


def pear(c):
    c.limb([(0, 10.8, 9.8), (0, 21, 5.4)], PEAR)
    c.limb([(0, 25, 1.3), (-1, 29.4, 1.1)], WOOD)
    leaf(c, .6, 26, 9.4, 28.4, 2.6, GREEN)
    flat(c, box(-6, 12, -3, 15), PEAR, 4)


def plum(c):
    c.ball(0, 13.4, 12, 11.4, PLUMMY)
    c.carve([(2.4, 24), (5, 18), (4.4, 10), (2, 4)], 1)
    c.limb([(0, 23, 1.3), (-1, 28.4, 1.1)], WOOD)
    leaf(c, 0, 25.4, 9.6, 28.4, 2.8, GREEN)
    flat(c, box(-7, 16, -4, 19), PLUMMY, 4)


def cherry(c):
    c.curve([(-6.4, 13, 1), (-3.6, 22, 1), (3, 29, 1.2)], LEAFY)
    c.curve([(7, 11, 1), (6.6, 20, 1), (3, 29, 1.2)], LEAFY)
    leaf(c, 3, 28, -9, 27, 3.2, GREEN)
    for x, y in ((7, 8.6), (-7, 9.4)):
        c.ball(x, y, 6.8, 6.6, CHERRY)
        flat(c, box(x - 3, y + 1.6, x - 1, y + 3.6), CHERRY, 4)


def carambola(c):
    """The whole fruit behind, a slice cut from it in front."""
    c.plate([(-1, 28), (6, 29.6), (12.4, 25.6), (14, 17), (10, 9), (3, 8), (-2, 18)], YOLK, bevel=2.4, lift=-1)
    c.carve([(6, 28.6), (9.4, 20), (8, 10)], 2)
    c.limb([(10, 27.4, 1.2), (12, 29.6, 1)], GREEN)
    star(c, -3, 13, 11.6, YOLK, points=5, inner=.56, lift=0)
    star(c, -3, 13, 7.4, BUTTER, points=5, inner=.56, lift=1)
    c.ball(-3, 13, 1.4, 1.4, GOLD, lift=-1)


# ---------------- Gathered ----------------

def wild_berries(c):
    leaf(c, 0, 23, -11.4, 27, 3.8, GREEN)
    leaf(c, 0, 23, 11.4, 27, 3.8, GREEN)
    for x, y, col in ((-7.6, 17.4, GRAPE), (7.6, 17.4, ROSY), (0, 19.4, GRAPE), (-4.4, 11, ROSY), (4.4, 11, GRAPE), (0, 5.6, GRAPE)):
        c.ball(x, y, 4.6, 4.5, col)
        flat(c, box(x - 2, y + 1, x, y + 3), col, 4)


def toadstool(cap, stem, spots=None):
    def draw(c):
        c.limb([(0, 5, 5), (0, 16, 3.8)], stem)
        c.ball(0, 15.4, 13.6, 3.6, stem, lift=-1)
        c.ball(0, 15, 14, 14, cap, clip=c._mid(c.Y) > 15.4)
        for x, y, r in spots or ():
            oval(c, x, y, r, r * .9, cap, 4)
    return plain(draw)


def glowcap(c):
    """Bells of light, a tall one and a small."""
    c.limb([(7.6, 3.4, 2), (8, 10, 1.6)], MOONY)
    c.plate([(1.6, 9), (3.4, 14.6), (8, 18), (12.4, 14.6), (14, 9), (8, 7.6)], CAPGLOW, bevel=2)
    c.limb([(-4, 3.6, 2.8), (-3.4, 15, 2.2)], MOONY)
    c.plate([(-14, 13.4), (-12, 21.4), (-7.4, 27.6), (-3.4, 30), (.6, 27.6), (5, 21.4), (7, 13.4), (1, 11.4), (-8, 11.4)], CAPGLOW, bevel=3)
    for x, y, r in ((-8, 19, 1.8), (-2.6, 23, 1.7), (1, 17, 1.6)):
        oval(c, x, y, r, r, WHITE, 3)


def sunfruit(c):
    c.ball(3, 17.6, 11, 11, HONEY)
    c.limb([(3.4, 27, 1.3), (4, 29.8, 1.1)], WOOD)
    leaf(c, 4, 27.6, 13, 26, 2.6, GREEN)
    c.ball(-4, 10.6, 9.6, 8.8, ORANGE)
    oval(c, -4, 10.6, 7.8, 7, BUTTER, 3)
    for a in (90, 150, 30):
        dx, dy = math.cos(math.radians(a)) * 7.4, math.sin(math.radians(a)) * 6.6
        c.limb([(-4 - dx, 10.6 - dy, .7), (-4 + dx, 10.6 + dy, .7)], HONEY, edge=0)
    oval(c, -4, 10.6, 1.6, 1.6, BUTTER, 4)


def starbloom(c):
    c.curve([(0, 12, 1.4), (1, 7, 1.4), (0, 2.6, 1.4)], GREEN)
    leaf(c, 0, 4, -9, 8, 2.6, GREEN)
    leaf(c, .4, 4, 9.4, 7, 2.6, GREEN)
    for i in range(5):
        a = math.pi / 2 - math.tau * i / 5
        leaf(c, math.cos(a) * 2, 18 + math.sin(a) * 2, math.cos(a) * 12.4, 18 + math.sin(a) * 12.4, 4.2, BLOOM)
    c.ball(0, 18, 3.6, 3.6, GOLD)


def weeds(c):
    c.plate([(-8, 6), (-9, 2.6), (8.4, 2), (9.6, 6), (4, 8.6), (-4, 8.6)], EARTH, bevel=1.6)
    for x0, x1, h in ((-2, -9, 20), (2, 9.4, 19), (0, 0, 24)):
        c.limb([(x0, 7, 1.2), (x1, h, 1)], NETTLE, lift=-1)
        for q in (.42, .78):
            X, Y = x0 + (x1 - x0) * q, 7 + (h - 7) * q
            for s in (-1, 1):
                c.plate([(X, Y - 1), (X + 2 * s, Y + 2.4), (X + 5.4 * s, Y + 3.4), (X + 4 * s, Y + .4), (X + 4.6 * s, Y - 1.6)], NETTLE, bevel=.9)
        c.plate([(x1 - 2, h - 1), (x1 + (x1 > 0) - (x1 < 0), h + 5.6), (x1 + 2, h - 1)], NETTLE, bevel=.8, lift=1)


# ---------------- Herbs ----------------

def bunch(stems, band=SACK, col=GREEN):
    """Three stems of it tied with twine."""
    def draw(c):
        for x in (-4, 0, 4):
            c.limb([(x * 1.2, 2.6, 1.1), (x * .3, 8, 1.1), (x * .8, 12, 1)], col, lift=-1)
        stems(c)
        c.limb([(-2.6, 7.6, 1.8), (2.6, 7.6, 1.8)], band)
    return plain(draw)


def mint(c):
    c.limb([(0, 9, 1.1), (0, 24, 1)], MINT, lift=-1)
    for y, w, r in ((10.4, 13, 5), (19, 10.4, 4.4)):
        for s in (-1, 1):
            leaf(c, 0, y, w * s, y + 4, r, MINT)
    leaf(c, 0, 22, 0, 30, 3.2, MINT, lift=1)


def sage(c):
    for tx, ty in ((-13, 19), (13, 19), (-8.4, 26.6), (8.4, 26.6), (0, 30)):
        leaf(c, 0, 9.4, tx, ty, 3.4, HERBGREY)


def thyme(c):
    for x, y in ((-10, 22), (10, 22), (0, 26)):
        c.limb([(0, 9, 1), (x * .7, 16, .9), (x, y, .9)], WOOD)
        for q in (.3, .6, .9):
            X, Y = x * q, 9 + (y - 9) * q
            for s in (-1, 1):
                c.ball(X + 2.4 * s, Y + 1, 1.9, 1.5, NETTLE)
        c.ball(x, y + 1.6, 2.6, 2.3, ROSY)


def lavender(c):
    for x, y in ((-10, 17), (10, 17), (-5.4, 20.4), (5.4, 20.4), (0, 22)):
        c.limb([(0, 9, 1), (x, y - 2, 1)], NETTLE)
        for i in range(4):
            c.ball(x * (1 + i * .05), y - 2 + i * 2.5, 2.7 - i * .4, 1.9, LILAC)


def moonleaf(c):
    """Leaves like young moons, a full one for a bud."""
    c.limb([(0, 9, 1.2), (0, 22, 1.1)], PALEBLUE, lift=-1)
    for w, y, r in ((12.6, 9, 1), (8.6, 15.4, .8)):
        for s in (-1, 1):
            c.plate([(0, y), (s * w * .55, y - .6 * r), (s * w, y + 4 * r), (s * (w + .8), y + 9 * r), (s * (w - 1.4), y + 13 * r), (s * (w - 3.4), y + 8.6 * r),
                     (s * (w - 6.4), y + 5.6 * r), (0, y + 4 * r)], MOONY, bevel=1.4)
    c.ball(0, 25, 4.4, 4.4, WHITE)


# ---------------- From the animals ----------------

def egg(c):
    """Speckled, on a wisp of straw."""
    pts = [(math.cos(math.tau * i / 28) * (10.4 - 2.4 * math.sin(math.tau * i / 28)), 16 + math.sin(math.tau * i / 28) * 13.6) for i in range(28)]
    c.plate(pts, CREAM, bevel=4.4)
    for x, y in ((3, 22), (-4, 15), (4, 14)):
        flat(c, box(x - 1, y - 1, x + 1, y + 1), CREAM, 1)
    for p, q, d in (((-13, 9), (-5, 4), (4, 5)), ((13, 9), (6, 4), (-4, 5)), ((-11, 4.4), (0, 3), (11, 4.4))):
        c.curve([p + (1.6,), q + (1.8,), d + (1.5,)], STRAW)


def fleece(col, cord):
    """A fleece rolled up and tied once."""
    def draw(c):
        for x, y, r in ((-8, 21, 5.6), (0, 23.4, 6.4), (8, 21, 5.6), (-8.4, 8.6, 5.6), (8.4, 8.6, 5.6), (0, 7.4, 5.4), (-9, 15, 5), (9, 15, 5)):
            c.ball(x, y, r, r, col)
        c.ball(0, 15, 9.6, 8, col, edge=0)
        c.curve([(-5, 15, 1), (-4, 19.4, 1), (1, 20.4, 1), (4.4, 17, 1), (2.4, 13.4, 1), (-.6, 14.6, 1)], col, edge=0, lift=-1)
        c.curve([(-13.4, 10.4, 1.3), (-5, 7.6, 1.4), (5, 7.6, 1.4), (13.4, 10.4, 1.3)], cord)
    return plain(draw)


def milk(c):
    """A bottle, the cream risen to the top."""
    c.limb([(0, 17, 5), (0, 25, 4)], WHITE)
    c.plate([(-9.6, 4), (-8.6, 2), (8.6, 2), (9.6, 4), (9.6, 13.4), (5, 19.4), (-5, 19.4), (-9.6, 13.4)], WHITE, bevel=3)
    c.plate([(-4, 18), (4, 18), (4, 23.6), (-4, 23.6)], CREAM, bevel=1.6, edge=0)
    c.plate([(-5, 24), (5, 24), (5.6, 27), (4, 29.6), (-4, 29.6), (-5.6, 27)], RED, bevel=1.4)
    c.limb([(-4.6, 23.6, 1.1), (4.6, 23.6, 1.1)], SACK)
    c.limb([(-6, 7, 1), (-6, 12, 1)], WHITE, edge=0, lift=1)


def truffle(c):
    """Knobbly and black; a slice off it shows the marbling."""
    for x, y, r in ((3, 19, 9), (-5, 17, 7.4), (8, 12, 6), (0, 11, 8)):
        c.ball(x, y, r, r * .94, TRUFFLE)
    c.ball(-3.6, 9.4, 8.6, 6.8, TRUFFLE, deg=-12, lift=1)
    c.ball(-3.6, 9.4, 7, 5.4, ROASTED, deg=-12, edge=0, lift=1)
    for a, b, d in (((-9, 9), (-6, 11), (-3, 9.6)), ((-3, 9.6), (0, 11.4), (2, 9)), ((-5, 6), (-2, 7), (0, 6))):
        c.curve([a + (.8,), b + (.8,), d + (.7,)], CREAM, edge=0)


def honeycomb(c):
    c.limb([(4, 8, 2.4), (4.4, 4, 1.9)], HONEY)
    c.limb([(-5.4, 9, 1.9), (-5.4, 6.4, 1.6)], HONEY)
    c.plate([(-7.6, 29.6), (7.6, 29.6), (14, 18.4), (7.6, 7.2), (-7.6, 7.2), (-14, 18.4)], HONEY, bevel=1.4, lift=1)
    for x, y in ((0, 18.4), (0, 25.6), (0, 11.2), (-7, 22), (7, 22), (-7, 14.8), (7, 14.8)):
        full = (x, y) in ((0, 18.4), (-7, 14.8), (7, 22))
        flat(c, [(x + math.cos(math.tau * i / 6) * 3.3, y + math.sin(math.tau * i / 6) * 3) for i in range(6)], HONEY, 2 if full else 0)


def compost(c):
    """A tub of it, already sprouting."""
    c.ball(0, 15, 11.6, 7.4, EARTH)
    c.limb([(1, 20, 1.2), (1.4, 24.4, 1.1)], GREEN)
    leaf(c, 1.4, 24, -6, 28, 2.6, GREEN)
    leaf(c, 1.4, 24, 9, 28.6, 2.6, GREEN)
    c.ball(-6, 18.6, 2.4, 2, CREAM)
    c.ball(6.4, 18, 2.2, 1.8, RED)
    c.plate([(-13, 15), (-10.6, 2), (10.6, 2), (13, 15)], WOOD, bevel=2.2)
    for x in (-6, 0, 6):
        c.carve([(x * 1.05, 14.6), (x * .86, 2.6)], 1)
    c.limb([(-12.4, 13, 1.4), (12.4, 13, 1.4)], STEELY, edge=0)
    c.limb([(-11.2, 5.4, 1.3), (11.2, 5.4, 1.3)], STEELY, edge=0)


STEELY = ramp("#2a2e38", "#646c7a", "#9ca4b0", "#d4dae0", "#ffffff")


# ---------------- Seeds and saplings ----------------

def pouch(tie, mark):
    """A tied pouch with what will grow drawn on it."""
    def draw(c):
        c.plate([(-7, 29), (-3.4, 27.4), (0, 29.6), (3.4, 27.4), (7, 29), (4.4, 22), (-4.4, 22)], CLOTHY, bevel=1.6)
        c.plate([(-4.6, 22.6), (-10, 18), (-13, 11), (-12, 4.4), (-7, 2), (7, 2), (12, 4.4), (13, 11), (10, 18), (4.6, 22.6)], CLOTHY, bevel=3.6)
        c.limb([(-4.6, 22.4, 1.7), (4.6, 22.4, 1.7)], tie)
        mark(c)
    return plain(draw)


def m_potato(c):
    c.ball(0, 11, 7, 5.4, HIDEY, deg=16)
    for x, y in ((-3, 11.6), (1.6, 13), (2, 8.6)):
        flat(c, box(x - 1, y - .5, x + 1, y + .5), HIDEY, 0)


def m_onion(c):
    c.plate([(-1.6, 14), (0, 19), (1.6, 14)], ONION, bevel=.8)
    c.ball(0, 10, 6.4, 5.6, ONION)
    c.carve([(-2, 15), (-3, 10), (-1.6, 5)], 1)
    c.carve([(2, 15), (3, 10), (1.6, 5)], 1)


def m_cabbage(c):
    c.ball(0, 11, 6.6, 6.4, GREEN)
    c.ball(0, 12, 4.4, 4.4, NEWLEAF)
    c.carve([(0, 5), (0, 12)], 1)


def m_ear(col):
    def mark(c):
        c.limb([(0, 4, 1), (0, 10, 1)], col, lift=-1)
        for i in range(3):
            for s in (-1, 1):
                c.ball(2.2 * s, 9 + i * 3, 2.1, 2.1, col)
        c.ball(0, 17.4, 1.8, 2, col)
    return mark


def m_pumpkin(c):
    for x in (-4, 4, 0):
        c.ball(x, 10, 3.8, 5.4, PUMPKIN)
    c.limb([(0, 15, 1.4), (1.6, 18, 1.2)], GREEN)


def m_melon(c):
    c.plate([(-8, 13.4), (8, 13.4), (6, 8), (0, 5), (-6, 8)], PALEBLUE, bevel=1.2)
    c.plate([(-6, 13.4), (6, 13.4), (4.4, 9.4), (0, 7.2), (-4.4, 9.4)], MELON, bevel=.8, edge=0)


def m_pepper(c):
    c.curve([(-4, 14, 3), (0, 11, 3), (3.6, 7.4, 2), (6.4, 5, .8)], HOTRED)
    c.limb([(-5.4, 16, 1.6), (-7, 18, 1.2)], GREEN)


def m_star(c):
    c.limb([(0, 4, 1), (0, 9, 1)], STARSTALK)
    star(c, 0, 12, 6.4, YOLK, points=4, inner=.46)


def m_mint(c):
    c.limb([(0, 4, .9), (0, 12, .9)], MINT, lift=-1)
    leaf(c, 0, 6.6, -7.4, 11, 2.8, MINT)
    leaf(c, 0, 6.6, 7.4, 11, 2.8, MINT)
    leaf(c, 0, 10.4, 0, 18.4, 2.8, MINT)


def m_sage(c):
    for tx, ty in ((-7, 14), (7, 14), (0, 18.4)):
        leaf(c, 0, 4, tx, ty, 2.4, HERBGREY)


def m_thyme(c):
    c.limb([(0, 4, .9), (0, 15, .9)], WOOD)
    for y in (6.4, 11):
        for s in (-1, 1):
            c.ball(3 * s, y + .8, 2.4, 1.8, NETTLE)
    c.ball(0, 16, 3, 2.6, ROSY)


def m_lavender(c):
    for x, y in ((-4.6, 11), (4.6, 11), (0, 13)):
        c.limb([(x * .3, 4, .9), (x, y - 2, .9)], NETTLE)
        for i in range(3):
            c.ball(x, y - 1.4 + i * 2.3, 2.3 - i * .4, 1.7, LILAC)


def m_moon(c):
    moon(c, 0, 11, 7, MOONY)


def m_boll(c):
    for x, y in ((-3.6, 9.6), (3.6, 9.6), (0, 13.6)):
        c.ball(x, y, 4, 3.8, EMBER)
        c.ball(x, y + .4, 1.9, 1.8, GOLD, edge=0)
    c.plate([(-6, 8), (0, 4), (6, 8), (0, 7.4)], CHARRED, bevel=.8)


CHARRED = ramp("#1a1214", "#362a2e", "#58464a", "#867074", "#c0a8a8")
SEEDS = {"potato": (WOOD, m_potato), "onion": (ONION, m_onion), "cabbage": (GREEN, m_cabbage), "wheat": (STRAW, m_ear(STRAW)), "pumpkin": (PUMPKIN, m_pumpkin),
         "moonmelon": (PALEBLUE, m_melon), "emberpepper": (HOTRED, m_pepper), "starwheat": (STARSTALK, m_star), "mint": (MINT, m_mint), "sage": (HERBGREY, m_sage),
         "thyme": (ROSY, m_thyme), "lavender": (LILAC, m_lavender), "moonleaf": (MOONY, m_moon), "ember_cotton": (CHARRED, m_boll)}


def sapling(crown, fruit, tall=False):
    """A young tree, its roots in sacking; the fruit it will bear is on it."""
    def draw(c):
        c.limb([(0, 6, 1.9), (0, 18, 1.6)], WOOD)
        for x, y, r in (((-4.4, 17, 5.4), (4.4, 17, 5.4), (0, 23.4, 6.2)) if tall else ((-7.4, 19, 5.8), (7.4, 19, 5.8), (0, 23, 6.8), (0, 17, 5.4))):
            c.ball(x, y, r, r, crown)
        fruit(c)
        c.plate([(-7.4, 9), (-3, 10.6), (3, 10.6), (7.4, 9), (8.4, 4.6), (6, 2), (-6, 2), (-8.4, 4.6)], CLOTHY, bevel=2)
        c.limb([(-6.4, 8.4, 1.2), (6.4, 8.4, 1.2)], WOOD, edge=0)
    return plain(draw)


def hung(col, r=2.5, at=((-7.6, 17.6), (6.8, 16.4), (0, 24))):
    def fruit(c):
        for x, y in at:
            c.ball(x, y, r, r * 1.04, col)
    return fruit


def pears(c):
    for x, y in ((-5, 16), (5, 17.4), (0, 24)):
        c.limb([(x, y, 2.4), (x, y + 3, 1.3)], YOLK)


def pairs(c):
    for x, y in ((-7.4, 17), (6.6, 16), (0, 23.6)):
        c.ball(x - 1.7, y, 1.9, 1.9, CHERRY)
        c.ball(x + 1.7, y - .6, 1.9, 1.9, CHERRY)


def stars(c):
    for x, y in ((-7.4, 18), (7.2, 17.4), (0, 24)):
        star(c, x, y, 3.8, YOLK, points=5, inner=.5)


BRONZELEAF = ramp("#2c1020", "#5c2440", "#8c4060", "#c07490", "#f0b8c8")
BLOSSOM = ramp("#64284c", "#b06490", "#f0a4c8", "#ffd0e4", "#fff0f8")
TEALLEAF = ramp("#0c342c", "#1c6450", "#389878", "#74ccA4", "#c4f8d8")

ICONS = {k: plain(globals()[k]) for k in "potato onion cabbage pumpkin moonmelon emberpepper apple pear plum cherry wild_berries sunfruit glowcap starbloom weeds "
         "egg milk truffle honeycomb compost".split()}
ICONS.update({"wool": fleece(WOOLLY, SACK), "golden_fleece": fleece(GOLD, RED), "wheat": sheaf(STRAW, STRAW, RED), "starwheat": sheaf(STARSTALK, YOLK, LILAC, star_ear), "starfruit": plain(carambola),
              "mushroom": toadstool(ROASTED, CREAM, ((-6.4, 21, 2), (1, 25, 2.2), (7, 19.4, 1.8)))})
ICONS.update({"mint": bunch(mint, col=MINT), "sage": bunch(sage, col=HERBGREY), "thyme": bunch(thyme, col=WOOD), "lavender": bunch(lavender, col=NETTLE),
              "moonleaf": bunch(moonleaf, LILAC, PALEBLUE)})
ICONS.update({k + "_seed": pouch(*v) for k, v in SEEDS.items()})
ICONS.update({"apple_sapling": sapling(GREEN, hung(RED)), "pear_sapling": sapling(NEWLEAF, pears, True), "plum_sapling": sapling(BRONZELEAF, hung(PLUMMY, 2.6)),
              "cherry_sapling": sapling(BLOSSOM, pairs), "starfruit_sapling": sapling(TEALLEAF, stars)})
