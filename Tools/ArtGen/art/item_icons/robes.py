"""Sorcery's robes, one fabric a tier (ContentDb.RobeTiers), the fabrics, and what each is woven from. A cloth is folded in a neat square, its hem and mark
those of the robe made of it. Each piece keeps the shape and the mark it has on you (art/worn/robes.py). Astral's robe is in cloth.py; flax, cotton and wool elsewhere."""
import math

from ..beasts.clay import ramp
from ..plain import CREAM, EMBER, GOLD, HIDE, INK, SEA, SLATE, WHITE, WOOD, box, flat, plain
from .cloth import ASTRAL, brim, collar, points, robe, skirt
from .kit import CYAN, NIGHT, PINK

LINEN = ramp("#5c4c2c", "#a08c5c", "#d8c694", "#f0e4bc", "#fffbe6")
FLAX = ramp("#1c3074", "#3c60b4", "#6c98ec", "#a4c4fc", "#e0ecff")
COTTON = ramp("#18305c", "#345c98", "#5c8cc8", "#90b8e8", "#d0e4fc")
WOOL = ramp("#14301c", "#2c5832", "#4c844e", "#7cb078", "#b8dcb0")
FLEECE = ramp("#6c5c48", "#b8a88c", "#ece0c8", "#fffaec", "#ffffff")
MAUVE = ramp("#2c1848", "#5a3a80", "#8d62b0", "#bc98d8", "#e8d4f4")
THISTLE = ramp("#54186c", "#9440b8", "#cc78e8", "#eeb4ff", "#ffe8ff")
BUR = ramp("#1a3414", "#365c28", "#5f8f4c", "#90be74", "#ccecb0")
BLUSH = ramp("#6c3c48", "#bc8490", "#f0c9cf", "#fce4e8", "#ffffff")
LOTUS = ramp("#741c40", "#bc4470", "#ee7c9c", "#ffb4c8", "#ffe8f0")
PAD = ramp("#103824", "#226444", "#3f9466", "#74c490", "#c0f0c8")
SEASILK = ramp("#0c3440", "#1c6474", "#2f93a4", "#68c4cc", "#c0f0ec")
FOAM = ramp("#4c94a4", "#94ccd4", "#dcf4f4", "#ffffff", "#ffffff")
SHELL = ramp("#7c4030", "#c87c64", "#f4bca0", "#ffdcc8", "#fff4ec")
MOTH = ramp("#4c1c40", "#8a4074", "#c470ac", "#e8a0d0", "#ffd4ee")
DUSKLEAF = ramp("#0c2628", "#1c4648", "#346e6a", "#64a098", "#b0dcd0")
NIGHTLEAF = ramp("#14381c", "#30642c", "#64a05a", "#98cc80", "#d4f4b4")
PETAL = ramp("#5c6ca4", "#a4b0dc", "#e0e6fc", "#ffffff", "#ffffff")
CHAR = ramp("#1a1214", "#362a2e", "#58464a", "#867074", "#c0a8a8")


# ---------------- Marks ----------------

def fluff(c, pts, r=3, col=FLEECE):
    for x, y in pts:
        c.ball(x, y, r, r * .92, col)


def flower(c, x, y, r=2.4, petal=FLAX):
    for i in range(5):
        a = math.tau * i / 5 + math.pi / 2
        c.ball(x + math.cos(a) * r, y + math.sin(a) * r, r * .82, r * .82, petal)
    c.ball(x, y, r * .7, r * .7, GOLD)


def eyespot(c, x, y, r):
    """A gem moth's eye."""
    c.ball(x, y, r, r, GOLD)
    c.ball(x, y, r * .68, r * .68, SEA)
    flat(c, box(x - r * .34, y - .2, x + .2, y + r * .4), WHITE, 3)


def petals(c, rows, w=3, h=5.4):
    """Rows of lotus petals, tips down, the lowest first: (y, [x, ...])."""
    for y, xs in rows:
        for x in xs:
            c.plate([(x - w * .7, y + h), (x + w * .7, y + h), (x + w, y + 1.8), (x, y - 2.2), (x - w, y + 1.8)], LOTUS, bevel=1.3)


def foam(c, y, half=9.4):
    """A wave breaking along a hem."""
    for i in range(5):
        x = -half + half * i / 2
        c.ball(x, y, 2.9, 2.6, FOAM)
        c.ball(x + 1, y - 1, 1.2, 1, SEASILK, lift=2, edge=0)


# ---------------- Hats ----------------

def linen_hat(c):
    """A headscarf knotted behind, a flax flower on it."""
    c.plate([(-7, 14), (-13.6, 9.6), (-13, 3), (-8.4, 5), (-4.6, 11)], LINEN, bevel=1.2, lift=-1)
    c.plate([(-9.6, 12), (-9.6, 19), (-5, 25.4), (3, 26.8), (10, 22), (12.6, 13), (4, 14.4)], LINEN, bevel=2.6)
    c.curve([(-9.6, 13, 2), (1, 15.4, 2.2), (12.4, 13, 2)], LINEN, lift=1)
    c.ball(-9, 13, 2.6, 2.6, LINEN)
    flower(c, 5.6, 16)


def cotton_hat(c):
    """A soft wide hat, a cotton boll in its band."""
    c.plate([(-8.4, 9), (-9.4, 19), (-4.6, 25.6), (4, 26.4), (9.4, 20), (8.4, 9)], COTTON, bevel=2.8)
    c.carve([(-3, 25), (3, 22.6)], 1)
    brim(c, COTTON, 8, 14, 3.8)
    c.curve([(-8.6, 11.6, 2), (0, 9.8, 2), (8.6, 11.6, 2)], WHITE)
    for x, y in ((-7.6, 14.6), (-3.4, 14.2), (-5.4, 18)):
        c.ball(x, y, 2.9, 2.8, WHITE)
    c.plate([(-9, 11.4), (-5.4, 13.4), (-2, 11.2), (-5.4, 9.6)], HIDE, bevel=.8)


def wool_hat(c):
    """A fleece cap, its flap lined with green wool."""
    c.plate([(-9.6, 13), (-2, 13), (-2.6, 4.6), (-6, 2.2), (-9.6, 4)], WOOL, bevel=1.4)
    c.plate([(-10, 13), (-9.6, 20), (-5.6, 25.4), (0, 27.4), (6, 25.4), (10.4, 20), (11, 13)], FLEECE, bevel=3.4)
    for x, y in ((-4, 22), (3.4, 21.4)):
        c.curve([(x - 2.4, y + .6, .8), (x, y - 1.2, .8), (x + 2.4, y + .6, .8)], FLEECE, edge=0, lift=-1)
    c.limb([(-9.6, 16, 1.6), (11, 16, 1.6)], WOOL)
    fluff(c, ((-9.4, 11.8), (-3, 11.4), (3.6, 11.4), (10, 11.8)), 3.9)


def thistledown_hat(c):
    """A thistle's head, spines all round and its purple crown up."""
    for x, u in ((-6.4, -10.4), (-3.4, -5.6), (0, 0), (3.4, 5.6), (6.4, 10.4)):
        c.plate([(x - 2.4, 17), (u - 1.8, 28 - abs(u) * .1), (u, 30.4 - abs(u) * .16), (u + 1.8, 28 - abs(u) * .1), (x + 2.4, 17)], THISTLE, bevel=1.2)
    for s in (-1, 1):
        for x, y in ((9, 15.6), (10.4, 10), (9.6, 5)):
            c.plate([(s * (x - 2), y + 2.4), (s * (x + 4), y + 1.4), (s * (x - 2), y - 2)], BUR, bevel=.9)
    c.plate([(-10, 3), (-11, 10), (-8.4, 16.4), (-4, 19.6), (4, 19.6), (8.4, 16.4), (11, 10), (10, 3)], BUR, bevel=3)
    for x, y in ((-5, 14), (0, 15), (5, 14), (-7, 8.4), (-2.4, 9), (2.4, 9), (7, 8.4)):
        c.carve([(x - 1.6, y + 1), (x, y - 1.4), (x + 1.6, y + 1)], 1)


def lotus_hat(c):
    """A lily pad for a brim, a pink bud on top."""
    c.plate([(-7, 14), (-9, 19.4), (-3.4, 21)], LOTUS, bevel=1.1)
    c.plate([(7, 14), (9, 19.4), (3.4, 21)], LOTUS, bevel=1.1)
    c.plate([(-5.6, 14), (-6, 21), (-1.4, 27), (3, 22), (1, 14)], LOTUS, bevel=1.6)
    c.plate([(5.6, 14), (6, 21), (1.4, 27), (-3, 22), (-1, 14)], LOTUS, bevel=1.6)
    c.plate([(-3.4, 14), (-3.8, 21), (0, 30), (3.8, 21), (3.4, 14)], LOTUS, bevel=1.6, lift=1)
    c.ball(0, 9.6, 14, 6, PAD)
    for x, y in ((-10, 7.4), (-5, 5.4), (5, 5.4), (10, 7.4), (0, 4.6)):
        c.limb([(x * .25, 11.6, .7), (x, y, .7)], PAD, edge=0, lift=1)


def seasilk_hat(c):
    """A scallop shell stood up on a gold band."""
    tips = [(-13, 17.6), (-11, 23), (-6.4, 27.6), (0, 29.6), (6.4, 27.6), (11, 23), (13, 17.6)]
    for x, y in tips:
        c.ball(x * .93, y * .97, 2.9, 2.9, SHELL)
    c.plate([(-3.4, 8)] + tips + [(3.4, 8)], SHELL, bevel=2)
    for x, y in ((-9.6, 21), (-5, 25), (0, 27), (5, 25), (9.6, 21)):
        c.carve([(x * .3, 11), (x, y)], 1)
    c.limb([(-10, 6, 2.4), (10, 6, 2.4)], GOLD)
    c.ball(0, 7, 3, 3, WHITE)


def mothsilk_hat(c):
    """A gem moth's furry head, its feelers like two gold combs."""
    for pts, teeth_ in (([(-3, 21), (-6, 26), (-12.6, 28)], ((-5, 25), (-8, 27), (-11, 28))), ([(3, 21), (6, 26), (12.6, 28)], ((5, 25), (8, 27), (11, 28)))):
        c.limb([p + (1.2,) for p in pts], GOLD)
        for x, y in teeth_:
            c.limb([(x, y, 1), (x * .96, y + 2.4, .8)], GOLD, edge=0)
            c.limb([(x, y, 1), (x * 1.04, y - 3.4, .8)], GOLD, edge=0)
    c.plate([(-10, 6), (-10.6, 14), (-7, 20.6), (-1, 23), (6, 22), (10.4, 17), (10, 10), (6, 6)], FLEECE, bevel=3.4)
    fluff(c, ((-9, 5.6), (-3, 5), (3, 5), (9, 5.6)), 3.6)
    c.ball(4.6, 14.6, 4.6, 5, SEA)
    flat(c, box(2.4, 15.4, 4.8, 17.8), WHITE, 3)


def nightbloom_hat(c):
    """A white flower worn upside down, its stem curled over."""
    c.curve([(0, 20, 1.8), (-.6, 25.6, 1.7), (3.6, 29, 1.5), (7.6, 27, 1.2), (7, 24, .8)], NIGHTLEAF)
    for x, u in ((-6.4, -10.4), (6.4, 10.4), (-3.4, -5.4), (3.4, 5.4), (0, 0)):
        c.plate([(x - 3.4, 18.6), (u - 4, 8), (u, 2.6 + abs(u) * .12), (u + 4, 8), (x + 3.4, 18.6)], PETAL, bevel=1.8)
    c.plate([(-7.4, 15.4), (-6.6, 20), (-2.6, 22.6), (2.6, 22.6), (6.6, 20), (7.4, 15.4), (3.6, 17), (0, 13.4), (-3.6, 17)], NIGHTLEAF, bevel=1.4)


def emberweave_hat(c):
    """A pointed hood of charred cloth, its tip and its edge still alight."""
    for pts, col in (([(-8, 24), (-12.6, 28), (-8.6, 27.4), (-9, 30.6), (-4, 27), (-3, 23)], EMBER), ([(-7.4, 23.6), (-9.4, 27), (-6, 27), (-3.4, 22.6)], GOLD)):
        c.plate(pts, col, bevel=1)
    flat(c, [(2, 17), (9.6, 17), (8.6, 8), (5, 4), (0, 4)], INK)
    c.plate([(-9.4, 2), (-11.6, 13), (-10.4, 21), (-7.4, 25.4), (-1, 24), (5.4, 22.6), (10.6, 17.6), (10, 14.4), (4.4, 14), (1.4, 10), (2.6, 2)], CHAR, bevel=2.4)
    c.curve([(10.4, 16.4, 1.5), (4.4, 15.6, 1.5), (.8, 10.4, 1.5), (2, 3, 1.5)], EMBER)
    c.curve([(9.4, 16, .7), (4.4, 15.4, .7), (1, 10.4, .7), (2, 3.4, .7)], GOLD, edge=0)


# ---------------- Robe tops ----------------

def rope(c, y=13.4):
    c.limb([(-6.8, y, 1.4), (6.8, y, 1.4)], WOOD)
    c.limb([(1.6, y, 1.2), (3, y - 6, 1)], WOOD)


def linen_robe_top(c):
    """Rope at the waist, a flower at the neck, a flax-blue hem."""
    robe(c, LINEN, None, None, FLAX)
    rope(c)
    flower(c, 0, 21.4)


def cotton_robe_top(c):
    robe(c, COTTON, WHITE, WHITE, WHITE)
    collar(c, WHITE)
    for y in (6, 10):
        c.ball(0, y, 1.4, 1.4, WHITE)


def wool_robe_top(c):
    robe(c, WOOL, None, HIDE)
    c.plate(box(-1.8, 11.6, 1.8, 15.4), GOLD, bevel=.8)
    fluff(c, ((-7.4, 26), (7.4, 26), (-4, 23.6), (4, 23.6), (0, 21.6)), 3.2)
    for s in (-1, 1):
        fluff(c, ((s * 12.6, 14.8), (s * 9.4, 13)), 2.6)
    fluff(c, ((-9.4, 4.4), (-4.8, 4), (0, 4), (4.8, 4), (9.4, 4.4)), 2.9)


def thistledown_robe_top(c):
    """A ruff of green spines, down along the hem."""
    robe(c, MAUVE, None, BUR)
    for x, y, u, v in ((-8, 26, -11.6, 21.4), (8, 26, 11.6, 21.4), (-4.6, 24.6, -6, 18.6), (4.6, 24.6, 6, 18.6), (0, 24, 0, 16.6)):
        c.plate([(x - 2.8, y + 1.6), (x + 2.8, y + 1.6), (u, v)], BUR, bevel=1.1)
    for s in (-1, 1):
        fluff(c, ((s * 12.6, 14.8), (s * 9.4, 13)), 2.6, WHITE)
    fluff(c, ((-9.4, 4.4), (-4.8, 4), (0, 4), (4.8, 4), (9.4, 4.4)), 2.9, WHITE)


def lotus_robe_top(c):
    """Petals over the shoulders and round the hem."""
    robe(c, BLUSH)
    petals(c, ((4, (-8, -2.8, 2.8, 8)),))
    for s in (-1, 1):
        petals(c, ((15.6, (s * 11.4,)), (20.6, (s * 7,))), 3.2, 6)
    c.limb([(-6.8, 13.6, 1.7), (6.8, 13.6, 1.7)], PAD)
    c.ball(0, 13.6, 2.6, 2.6, PAD, lift=1)


def seasilk_robe_top(c):
    """Foam at the cuffs and the hem, a gold edge down the front."""
    robe(c, SEASILK, None, GOLD, None, GOLD)
    for s in (-1, 1):
        fluff(c, ((s * 12.6, 14.8), (s * 9.4, 13)), 2.4, FOAM)
    foam(c, 4)
    c.ball(0, 21.6, 3, 2.8, SHELL)


def mothsilk_robe_top(c):
    robe(c, MOTH, None, GOLD, GOLD)
    fluff(c, ((-8, 26), (8, 26), (-4.4, 23.6), (4.4, 23.6), (0, 21.8)), 3.2)
    for s in (-1, 1):
        eyespot(c, s * 5.2, 8.4, 3)
        c.limb([(s * 14, 15.4, 1.5), (s * 9.6, 12.6, 1.5)], GOLD)


def nightbloom_robe_top(c):
    """White flowers on night leaves, a vine for a belt."""
    points(c, (-8, -2.8, 2.8, 8), 5, 3.2, NIGHTLEAF, 2.8)
    robe(c, DUSKLEAF)
    c.curve([(-6.8, 14.4, 1.4), (-2, 12.6, 1.4), (2, 14.4, 1.4), (6.8, 13, 1.4)], NIGHTLEAF)
    for x, y, r in ((0, 20, 2.6), (-5.6, 7.6, 1.9), (5, 8.4, 1.9)):
        flower(c, x, y, r, PETAL)


def emberweave_robe_top(c):
    """Charred cloth, burning up from the hem and down the front."""
    robe(c, CHAR, EMBER, EMBER)
    points(c, (-8.4, -3, 3, 8.4), 2, 6.6, EMBER, 2.9, True)
    points(c, (-5.6, 0, 5.6), 2, 4.6, GOLD, 2.4, True)
    c.curve([(-3, 26, 1.2), (.6, 21, 1.2), (-.6, 17, 1.2), (0, 14, 1.2)], EMBER, edge=0)
    c.ball(0, 13.6, 2.6, 2.6, GOLD)


# ---------------- Robe bottoms ----------------

def linen_robe_bottom(c):
    skirt(c, LINEN, WOOD, FLAX, None)
    c.limb([(-3.4, 25, 1.2), (-4.6, 17, 1)], WOOD)
    flower(c, 4.6, 12.4)


def cotton_robe_bottom(c):
    skirt(c, COTTON, WHITE, WHITE, None)
    for x, y in ((0, 16), (-6, 10.4), (6, 10.4)):
        for a, b in ((-1.7, 0), (1.7, 0), (0, 2.2)):
            c.ball(x + a, y + b, 1.9, 1.8, WHITE)


def ragged(c, col, y=5):
    """The skirt, its hem in tatters."""
    points(c, (-10, -5, 0, 5, 10), y, 3.6, col, 2.9)
    c.plate([(-7, 26), (7, 26), (9.6, 14), (12.4, 4.6), (-12.4, 4.6), (-9.6, 14)], col, bevel=2.4)


def wool_robe_bottom(c):
    skirt(c, WOOL, HIDE)
    fluff(c, ((-11, 5), (-5.6, 4.6), (0, 4.6), (5.6, 4.6), (11, 5)), 3.2)


def thistledown_robe_bottom(c):
    skirt(c, MAUVE, BUR, None, None)
    for x, y in ((0, 17), (-6, 11), (6, 11)):
        c.limb([(x, y - 3.4, .8), (x, y, .8)], WHITE, edge=0)
        for u, v in ((-2.6, 1.6), (0, 2.8), (2.6, 1.6)):
            c.limb([(x, y, .8), (x + u, y + v, .9)], WHITE, edge=0)
    fluff(c, ((-11, 5), (-5.6, 4.6), (0, 4.6), (5.6, 4.6), (11, 5)), 3.2, WHITE)


def lotus_robe_bottom(c):
    """Petals all the way down."""
    skirt(c, BLUSH, PAD, None, None)
    petals(c, ((4, (-10.4, -5.2, 0, 5.2, 10.4)), (9.4, (-7.8, -2.6, 2.6, 7.8)), (14.8, (-6.6, 0, 6.6)), (19.6, (-3.6, 3.6))), 3, 5.4)
    c.limb([(-7, 26, 2.1), (7, 26, 2.1)], PAD)


def seasilk_robe_bottom(c):
    """Waves breaking along the hem."""
    skirt(c, SEASILK, GOLD, None, None)
    c.curve([(-9.4, 12.6, 1), (-5, 14.6, 1), (0, 12.4, 1), (5, 14.6, 1), (9.4, 12.6, 1)], FOAM, edge=0)
    foam(c, 4.6, 11)
    c.ball(0, 26, 3, 2.8, SHELL)


def mothsilk_robe_bottom(c):
    skirt(c, MOTH, GOLD, GOLD, None)
    for s in (-1, 1):
        eyespot(c, s * 5.4, 12.6, 4)


def nightbloom_robe_bottom(c):
    ragged(c, DUSKLEAF)
    points(c, (-10, -5, 0, 5, 10), 5.4, 3.6, NIGHTLEAF, 2.9)
    c.curve([(-4, 24, 1), (-1.6, 19, 1), (-4, 14, 1), (-1.6, 9, 1)], NIGHTLEAF, edge=0)
    c.limb([(-7, 26, 2.1), (7, 26, 2.1)], NIGHTLEAF)
    for x, y, r in ((3.6, 18, 2.4), (-5.6, 11.6, 2.2), (5.6, 9.6, 2)):
        flower(c, x, y, r, PETAL)


def emberweave_robe_bottom(c):
    skirt(c, CHAR, EMBER, None, None)
    points(c, (-10, -5, 0, 5, 10), 2, 10, EMBER, 3, True)
    points(c, (-7.6, -2.6, 2.6, 7.6), 2, 6.4, GOLD, 2.4, True)


# ---------------- Fabrics ----------------

def square(col, trim=None, mark=None, edge=None):
    """From above and in front: the top, the folds on the left in the light, the layers on the right in the shade."""
    def draw(c):
        flat(c, [(-13, 19), (0, 12.6), (0, 2), (-12, 7.8), (-13.6, 9.6)], col, 2, 1)
        flat(c, [(0, 12.6), (13, 19), (13.6, 9.6), (12, 7.8), (0, 2)], col, 1, 1)
        for y in (15.6, 12):
            c.limb([(-13.4, y, .5), (0, y - 6.5, .5)], col, edge=0, lift=-2)
            c.limb([(-12.4, y - 1.4, .5), (-1, y - 7.2, .5)], col, edge=0, lift=1)
            c.limb([(0, y - 6.5, .5), (13.4, y, .5)], col, edge=0, lift=-3)
        flat(c, [(-13.6, 19), (-12, 21), (-1.6, 26.4), (1.6, 26.4), (12, 21), (13.6, 19), (1.4, 12.6), (-1.4, 12.6)], col, 3, 1)
        if trim:
            c.limb([(-13, 18.8, 1.2), (-1, 12.9, 1.2), (1, 12.9, 1.2), (13, 18.8, 1.2)], trim, edge=0)
        if edge:
            edge(c)
        if mark:
            mark(c)
    return plain(draw)


def topeye(c):
    for rx, ry, col in ((6.6, 4, GOLD), (4.6, 2.8, SEA)):
        c.ball(0, 20.2, rx, ry, col)
    flat(c, box(-2.4, 20.4, 0, 22), WHITE, 3)


def topstar(c):
    c.plate([(-7, 20), (-1.6, 21), (0, 25), (1.6, 21), (7, 20), (1.6, 19), (0, 15.4), (-1.6, 19)], CREAM, bevel=.8)
    for x, y in ((-9, 10), (6, 8), (10, 13)):
        flat(c, box(x - 1, y - 1, x + 1, y + 1), CREAM, 3)


def lights(*at):
    def draw(c):
        for x, y, r in at:
            c.ball(x, y, r, r, GLOW)
    return draw


def topdown(c):
    """A thistle seed on its parachute."""
    c.limb([(0, 15.8, .9), (0, 20, .9)], WHITE, edge=0)
    for u, v in ((-5, 1.4), (-2.6, 3.6), (0, 4.4), (2.6, 3.6), (5, 1.4)):
        c.limb([(0, 19.6, .9), (u, 19.6 + v, .9)], WHITE, edge=0)


def topblossom(c):
    for x, u in ((-3, -7), (3, 7), (0, 0)):
        c.plate([(x - 2, 17), (u - 1.4, 21), (u, 24.6 - abs(u) * .3), (u + 1.4, 21), (x + 2, 17)], LOTUS, bevel=1)


def topwaves(c):
    for y in (18, 22):
        c.curve([(-6, y, .9), (-3, y + 1.8, .9), (0, y, .9), (3, y + 1.8, .9), (6, y, .9)], FOAM, edge=0)


def topflame(c):
    c.plate([(-4, 17), (-5, 20), (-3, 21.4), (-2, 25), (1, 22.4), (2.6, 24), (4.6, 20), (3.6, 17)], EMBER, bevel=1)
    c.plate([(-1.8, 17), (-2, 19), (0, 21.6), (2, 19), (1.6, 17)], GOLD, bevel=.7)


CLOTHS = {
    "cloth_linen": square(LINEN, FLAX, lambda c: flower(c, 0, 20.4, 2.5)),
    "cloth": square(WHITE, SEA),
    "cloth_wool": square(WOOL, None, None, lambda c: fluff(c, ((-12, 18.6), (-7.6, 16.4), (-3.2, 14.2), (1.4, 14.2), (6, 16.2), (11, 18.4)), 2.7)),
    "cloth_thistle": square(MAUVE, BUR, topdown),
    "cloth_lotus": square(BLUSH, PAD, topblossom),
    "cloth_seasilk": square(SEASILK, GOLD, topwaves),
    "cloth_moth": square(MOTH, GOLD, topeye),
    "cloth_nightbloom": square(DUSKLEAF, NIGHTLEAF, lambda c: flower(c, 0, 20.4, 2.6, PETAL)),
    "cloth_ember": square(CHAR, EMBER, topflame),
    "cloth_astral": square(ASTRAL, PINK, topstar),
}


# ---------------- What they are woven from ----------------

def thistledown(c):
    """A thistle gone to seed, its down spilling out."""
    c.limb([(0, 2, 1.5), (0, 8, 1.6)], BUR)
    for x, y, q in ((-7.4, 19, 5), (7.4, 19, 5), (-4, 24.6, 4.8), (4, 24.6, 4.8), (0, 19.4, 6.4)):
        c.ball(x, y, q, q, WHITE)
    for s in (-1, 1):
        c.plate([(s * 4, 13), (s * 12, 15.4), (s * 6.6, 8.4)], BUR, bevel=1)
    c.plate([(-7.6, 14.6), (-3.8, 13), (0, 15), (3.8, 13), (7.6, 14.6), (7, 9), (3.6, 5.6), (-3.6, 5.6), (-7, 9)], BUR, bevel=2)


def lotus_stem(c):
    """Two cut stems and the flower: the silk is drawn from the stems."""
    for s in (-1, 1):
        c.curve([(s * 9.4, 3.4, 2.1), (s * 4.4, 10, 2), (0, 18, 1.8)], PAD)
        c.ball(s * 10, 3.6, 2.4, 2, BLUSH)
    for x, u, t in ((-4, -12.6, 21), (4, 12.6, 21), (-2.6, -7.4, 27), (2.6, 7.4, 27), (0, 0, 30)):
        c.plate([(x - 2.6, 14.6), (u * .8 - 2.6, t - 5.6), (u, t), (u * .8 + 2.6, t - 5.6), (x + 2.6, 14.6)], LOTUS, bevel=1.5)
    c.ball(0, 16, 3.6, 2.6, GOLD)


def clam_beard(c):
    """A tall clam, and at its foot the golden beard it moors itself with."""
    for x, u, y in ((-3, -10, 6.4), (-1.6, -5.6, 3), (0, 0, 2), (1.6, 5.6, 3), (3, 10, 6.4)):
        c.curve([(x, 12, 1.9), (u * .6, 7.4, 1.7), (u, y, 1)], GOLD)
    c.plate([(-3, 9), (-9, 16), (-11.4, 23), (-8, 28.4), (0, 30.4), (8, 28.4), (11.4, 23), (9, 16), (3, 9)], SHELL, bevel=1.6, lift=-1)
    c.plate([(-2.6, 10), (-7.4, 16.4), (-9.4, 22.6), (-7, 26.6), (0, 28), (7, 26.6), (9.4, 22.6), (7.4, 16.4), (2.6, 10)], SLATE, bevel=2.4)
    for y, w in ((24.4, 7.6), (20.4, 7.2), (16.4, 5)):
        c.curve([(-w, y - .8, .8), (0, y + 1.4, .8), (w, y - .8, .8)], SLATE, edge=0, lift=-1)


def cocoon(col, bands, twig=WOOD):
    """Hung from a twig, wound round and round."""
    def draw(c):
        c.limb([(-13, 28, 1.5), (13, 27, 1.5)], twig)
        c.limb([(0, 28, 1.4), (0, 24, 1.8)], col)
        c.ball(0, 14, 8.6, 12, col)
        bands(c)
    return draw


def wound(c):
    for y, w in ((21, 5.6), (16, 7.6), (11, 7.4), (6, 5)):
        c.limb([(-w, y - 1.6, .9), (w, y + 1.6, .9)], MOTH, edge=0, lift=-1)


def riven(c):
    for pts in ([(-3, 24), (1, 19), (-3, 14), (2, 9), (-1, 4)], [(1, 19), (6, 17)], [(-3, 14), (-7, 11)]):
        c.limb([p + (1,) for p in pts], CYAN, edge=0)


def nightbloom(c):
    """Open in the dark: white petals, a gold heart."""
    c.curve([(-3, 2, 1.5), (0, 8, 1.6), (0, 14, 1.6)], NIGHTLEAF)
    c.plate([(0, 5), (6, 9.6), (13, 7), (7, 3)], NIGHTLEAF, bevel=1.4)
    for i in range(6):
        a = math.tau * i / 6 + math.pi / 2
        u, v = math.cos(a), math.sin(a)
        c.plate([(u * 2 - v * 2.6, 18.6 + v * 2 + u * 2.6), (u * 8 - v * 3.4, 18.6 + v * 7.6 + u * 3.4), (u * 12.4, 18.6 + v * 11.6), (u * 8 + v * 3.4, 18.6 + v * 7.6 - u * 3.4),
                 (u * 2 + v * 2.6, 18.6 + v * 2 - u * 2.6)], PETAL, bevel=1.4)
    c.ball(0, 18.6, 3.4, 3.4, GOLD)


def ember_cotton(c):
    """A charred husk, the cotton in it glowing."""
    c.limb([(0, 2, 1.6), (0, 11, 1.8)], CHAR)
    for x, y in ((-6.4, 14.6), (6.4, 14.6), (0, 21.4)):
        c.ball(x, y, 7, 6.8, EMBER)
    for x, y in ((-6.4, 15.4), (6.4, 15.4), (0, 22)):
        c.ball(x, y, 3.8, 3.6, GOLD, edge=0)
    c.ball(0, 14, 5, 5, EMBER)
    for s in (-1, 1):
        c.plate([(0, 5), (s * 7, 6), (s * 12, 12.6), (s * 5, 11.4), (0, 10)], CHAR, bevel=1.2)


FIBRES = {k: plain(f) for k, f in dict(thistledown=thistledown, lotus_stem=lotus_stem, clam_beard=clam_beard, moth_cocoon=cocoon(MOTH, wound), nightbloom=nightbloom,
                                       ember_cotton=ember_cotton, rift_cocoon=cocoon(NIGHT, riven, CHAR)).items()}
SETS = ["%s_%s" % (t, p) for p in ("hat", "robe_top", "robe_bottom") for t in "linen cotton wool thistledown lotus seasilk mothsilk nightbloom emberweave".split()]
ICONS = dict({k: plain(globals()[k]) for k in SETS}, **CLOTHS, **FIBRES)
