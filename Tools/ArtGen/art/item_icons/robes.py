"""Sorcery's robes, one fabric a tier (ContentDb.RobeTiers), and the fabrics: a cloth is folded in a neat square, its hem and mark those of the robe made of
it; the Harpy Feather and the Phoenix Plume are feathers. Each piece keeps the shape and the mark it has on you (art/worn/robes.py). Astral's robe is in cloth.py."""
import math

from ..beasts.clay import ramp
from ..plain import CREAM, EMBER, GOLD, HIDE, INK, RED, SEA, WHITE, WOOD, box, flat, plain, slant
from .cloth import ASTRAL, brim, collar, eye, hood, points, robe, skirt, slit
from .kit import BONE, NIGHT, PINK

LINEN = ramp("#5c4c2c", "#a08c5c", "#d8c694", "#f0e4bc", "#fffbe6")
FLAX = ramp("#1c3074", "#3c60b4", "#6c98ec", "#a4c4fc", "#e0ecff")
COTTON = ramp("#18305c", "#345c98", "#5c8cc8", "#90b8e8", "#d0e4fc")
SHROUD = ramp("#2c2e2a", "#565a50", "#84887a", "#b0b4a2", "#dce0cc")
WRAP = ramp("#5c5844", "#98947a", "#ccc8a8", "#ece8cc", "#ffffec")
WOOL = ramp("#14301c", "#2c5832", "#4c844e", "#7cb078", "#b8dcb0")
FLEECE = ramp("#6c5c48", "#b8a88c", "#ece0c8", "#fffaec", "#ffffff")
SILK = ramp("#4c4c68", "#8486a4", "#bcc0dc", "#e4e8f8", "#ffffff")
SPIDER = ramp("#181028", "#32244c", "#52406e", "#7e689c", "#b8a4d0")
RUSSET = ramp("#3c1c0c", "#784020", "#b46c34", "#dc9c5c", "#f8cc98")
MOTH = ramp("#4c1c40", "#8a4074", "#c470ac", "#e8a0d0", "#ffd4ee")
WISP = ramp("#0c2a2c", "#1c4e50", "#307876", "#5ca8a0", "#a8dcd0")
GLOW = ramp("#1c6c44", "#4cc484", "#94f8bc", "#d4ffe4", "#ffffff")
FIRE = ramp("#4c0c0c", "#94201a", "#d43c28", "#f47448", "#ffb48c")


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


def light(c, x, y, r):
    c.ball(x, y, r, r, GLOW)


def feathers(c, rows, col, w=3, h=5.4, alt=None):
    """Rows of feathers, the lowest first: (y, [x, ...])."""
    for i, (y, xs) in enumerate(rows):
        for x in xs:
            c.plate([(x - w, y + h), (x + w, y + h), (x + w, y + 1.4), (x, y - 1.6), (x - w, y + 1.4)], (alt if alt and i % 2 else col), bevel=1.3)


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


def shroud_hat(c):
    """Grave wrappings round and round, one end loose."""
    c.plate([(-8, 10), (-13.4, 8), (-13.8, 1.8), (-10.4, 3.4), (-7, 2)], WRAP, bevel=1, lift=-1)
    hood(c, WRAP)
    for pts in ([(-10, 20), (-3, 22), (8, 21.6)], [(-11.4, 14), (-5, 16.4), (3.4, 16.4)], [(-10.6, 8), (-5, 10), (1.4, 10)]):
        c.limb([p + (.9,) for p in pts], SHROUD, edge=0, lift=-1)


def wool_hat(c):
    """A fleece cap, its flap lined with green wool."""
    c.plate([(-9.6, 13), (-2, 13), (-2.6, 4.6), (-6, 2.2), (-9.6, 4)], WOOL, bevel=1.4)
    c.plate([(-10, 13), (-9.6, 20), (-5.6, 25.4), (0, 27.4), (6, 25.4), (10.4, 20), (11, 13)], FLEECE, bevel=3.4)
    for x, y in ((-4, 22), (3.4, 21.4)):
        c.curve([(x - 2.4, y + .6, .8), (x, y - 1.2, .8), (x + 2.4, y + .6, .8)], FLEECE, edge=0, lift=-1)
    c.limb([(-9.6, 16, 1.6), (11, 16, 1.6)], WOOL)
    fluff(c, ((-9.4, 11.8), (-3, 11.4), (3.6, 11.4), (10, 11.8)), 3.9)


def spidersilk_hat(c):
    """A spider's head: red eyes, fangs, a silk ruff."""
    for x, y, u, v in ((-4, 24, -9, 29.4), (0, 25, -2, 30.4), (4, 25, 5, 30)):
        c.limb([(x, y, 1.6), (u, v, .8)], SPIDER)
    hood(c, SPIDER)
    c.plate([(2, 25), (9, 23.4), (13.6, 19), (12, 15), (4, 15.4)], SPIDER, bevel=1.6)
    for x, y, r in ((4.4, 20.4, 1.7), (9, 20.4, 1.4)):
        slit(c, x, y, RED, r)
    c.curve([(6, 15.4, 1.5), (7.4, 11.4, 1.3), (5.4, 8.4, .6)], BONE)
    c.curve([(11, 15.6, 1.5), (12.6, 11.8, 1.3), (11, 9, .6)], BONE)
    c.plate([(-12.4, 6), (-9, 9), (-4, 7.4), (1, 8), (4, 5), (1, 2), (-10, 2)], SILK, bevel=1.4)


def harpy_hat(c):
    """A bird of prey's head, crest up."""
    for x, y, u, v in ((-6, 20, -13, 23), (-4, 23, -9.6, 29), (0, 24, -2.6, 30.4)):
        c.plate([(x - 1.6, y - 2.4), (u, v), (x + 2.4, y + 1.6)], CREAM, bevel=1)
    hood(c, RUSSET)
    c.plate([(1, 24), (6, 24), (9.4, 20), (7.4, 15.4), (2, 15.4)], CREAM, bevel=1.4)
    c.curve([(8, 20.6, 2.9), (12, 18.6, 2.4), (13, 13.6, .8)], GOLD)
    eye(c, 5, 20.8)
    feathers(c, ((3.6, (-6.6, -1)), (9.6, (-7, -2))), RUSSET, 3.2, 5)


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


def wispweave_hat(c):
    """A tall hat, its point curled over with a light caught in it."""
    c.curve([(-1, 13, 7), (-2.6, 20, 4.8), (.6, 26.6, 3), (6.6, 27.6, 1.9), (9.8, 24, 1.2)], WISP)
    c.plate([(-8.6, 8), (-7.4, 15), (5.6, 15), (8.6, 8)], WISP, bevel=2)
    brim(c, WISP, 7, 14, 3.6)
    c.curve([(-8.4, 10, 1.6), (0, 8.2, 1.6), (8.4, 10, 1.6)], GLOW)
    light(c, 10, 19.6, 3.5)


def phoenix_hat(c):
    """A phoenix's head, its crest alight."""
    for pts in ([(-6, 6), (-14, 11), (-8, 15)], [(-7, 11), (-14, 20), (-5, 20)], [(-7, 17), (-10.4, 28.4), (-1, 23)], [(-3, 21), (-1, 30.6), (4, 23)]):
        c.plate(pts, GOLD, bevel=1.3)
    for pts in ([(-6, 11), (-11.4, 15.4), (-5, 18)], [(-6, 16), (-9, 23.4), (-2, 22)], [(-3, 21), (-2.4, 27.4), (3, 23)]):
        c.plate(pts, EMBER, bevel=1.2)
    flat(c, [(2, 17), (9.6, 17), (8.6, 8), (5, 4), (0, 4)], INK)
    c.plate([(-6, 2), (-7.6, 12), (-5, 20), (0, 24.6), (6, 24), (10.6, 19), (10, 15.4), (4.4, 15), (1.4, 10), (2.6, 2)], FIRE, bevel=2.2)
    c.curve([(8, 20, 2.9), (12, 18.2, 2.4), (13.2, 13.4, .8)], GOLD)
    slit(c, 4.4, 20)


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


def strips(c, lines, w=1.8, col=WRAP):
    for a, b in lines:
        c.limb([a + (w,), b + (w,)], col)


def shroud_robe_top(c):
    points(c, (-8, -2.8, 2.8, 8), 5, 3.2, SHROUD, 2.8)
    robe(c, SHROUD)
    for s in (-1, 1):
        strips(c, (((s * 11.4, 21), (s * 7.4, 18)), ((s * 12.6, 16.4), (s * 9, 13.4))), 1.5)
    strips(c, (((-6, 21), (6, 18)), ((-6.8, 14), (7, 15)), ((-8.4, 9), (8, 7))))


def wool_robe_top(c):
    robe(c, WOOL, None, HIDE)
    c.plate(box(-1.8, 11.6, 1.8, 15.4), GOLD, bevel=.8)
    fluff(c, ((-7.4, 26), (7.4, 26), (-4, 23.6), (4, 23.6), (0, 21.6)), 3.2)
    for s in (-1, 1):
        fluff(c, ((s * 12.6, 14.8), (s * 9.4, 13)), 2.6)
    fluff(c, ((-9.4, 4.4), (-4.8, 4), (0, 4), (4.8, 4), (9.4, 4.4)), 2.9)


def spidersilk_robe_top(c):
    """A web across the chest, a red gem at its middle."""
    robe(c, SILK, SPIDER, SPIDER, SPIDER)
    for a in ((-7, 26), (7, 26), (-7, 17), (7, 17)):
        c.limb([(0, 20, .8), a + (.8,)], SPIDER, edge=0)
    c.plate([(0, 24), (3, 20), (0, 16), (-3, 20)], RED, bevel=1.1)


def harpy_robe_top(c):
    """Feathers over the shoulders and round the hem."""
    robe(c, RUSSET)
    feathers(c, ((3.4, (-8, -2.8, 2.8, 8)),), CREAM, 2.9, 5.4)
    for s in (-1, 1):
        feathers(c, ((15.4, (s * 11.4,)), (20.4, (s * 7,))), CREAM, 3.2, 6)
    c.limb([(-6.8, 13.6, 1.6), (6.8, 13.6, 1.6)], GOLD)


def mothsilk_robe_top(c):
    robe(c, MOTH, None, GOLD, GOLD)
    fluff(c, ((-8, 26), (8, 26), (-4.4, 23.6), (4.4, 23.6), (0, 21.8)), 3.2)
    for s in (-1, 1):
        eyespot(c, s * 5.2, 8.4, 3)
        c.limb([(s * 14, 15.4, 1.5), (s * 9.6, 12.6, 1.5)], GOLD)


def wispweave_robe_top(c):
    points(c, (-8, -2.8, 2.8, 8), 5, 3.2, WISP, 2.8)
    robe(c, WISP)
    c.limb([(-6.8, 13.6, 1.6), (6.8, 13.6, 1.6)], NIGHT)
    for x, y, r in ((0, 19.6, 2.8), (-5.4, 8.4, 2), (5, 6.8, 2), (-10.6, 18.4, 1.8), (10.6, 18.4, 1.8)):
        light(c, x, y, r)


def phoenix_robe_top(c):
    """Flames up from the hem, and off the shoulders."""
    for s in (-1, 1):
        for x, y, u, v in ((7, 25, 11.4, 30.4), (10, 22, 15, 25.4)):
            c.plate([(s * (x - 2), y - 1), (s * u, v), (s * (x + 2), y - 2.6)], GOLD, bevel=1)
    robe(c, FIRE, GOLD, GOLD)
    points(c, (-8.4, -3, 3, 8.4), 2, 6.6, EMBER, 2.9, True)
    points(c, (-5.6, 0, 5.6), 2, 4.6, GOLD, 2.4, True)
    c.plate([(0, 24), (3, 20), (0, 16), (-3, 20)], GOLD, bevel=1.1)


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


def shroud_robe_bottom(c):
    ragged(c, SHROUD)
    strips(c, (((-8, 20), (8, 22)), ((-9.4, 15.4), (9, 13)), ((-11, 7.4), (11, 9))))
    c.limb([(-7, 26, 2.1), (7, 26, 2.1)], WRAP)
    c.plate([(3, 26), (6, 26), (7.6, 17.6), (4.4, 18)], WRAP, bevel=.9)


def wool_robe_bottom(c):
    skirt(c, WOOL, HIDE)
    fluff(c, ((-11, 5), (-5.6, 4.6), (0, 4.6), (5.6, 4.6), (11, 5)), 3.2)


def spidersilk_robe_bottom(c):
    """A spider let down from the belt."""
    skirt(c, SILK, SPIDER, SPIDER, None)
    c.limb([(0, 24, .8), (0, 16, .8)], SPIDER, edge=0)
    for s in (-1, 1):
        for a, b, u, v in ((4, 15.4, 5.6, 18.4), (5.4, 12.6, 7.4, 13.4), (4.4, 10, 6, 7)):
            c.limb([(0, 12.6, .9), (s * a, b, .9), (s * u, v, .7)], SPIDER, edge=0)
    c.ball(0, 12.4, 3.2, 3.8, SPIDER)
    flat(c, box(-1, 10.8, 1, 13), RED, 3)
    c.plate([(0, 29.6), (3, 26), (0, 22.4), (-3, 26)], RED, bevel=1)


def harpy_robe_bottom(c):
    skirt(c, RUSSET, GOLD, None, None)
    feathers(c, ((3.6, (-10.4, -5.2, 0, 5.2, 10.4)), (8.6, (-7.8, -2.6, 2.6, 7.8)), (13.6, (-6.6, 0, 6.6)), (18.4, (-3.6, 3.6))), RUSSET, 2.9, 5.4, CREAM)
    c.limb([(-7, 26, 2.1), (7, 26, 2.1)], GOLD)


def mothsilk_robe_bottom(c):
    skirt(c, MOTH, GOLD, GOLD, None)
    for s in (-1, 1):
        eyespot(c, s * 5.4, 12.6, 4)


def wispweave_robe_bottom(c):
    ragged(c, WISP)
    c.limb([(-7, 26, 2.1), (7, 26, 2.1)], NIGHT)
    for x, y, r in ((0, 18.6, 2.6), (-5.6, 12.6, 2.2), (5.4, 11, 2.2), (-1, 7, 1.8)):
        light(c, x, y, r)


def phoenix_robe_bottom(c):
    skirt(c, FIRE, GOLD, None, None)
    points(c, (-10, -5, 0, 5, 10), 2, 11, EMBER, 3, True)
    points(c, (-7.6, -2.6, 2.6, 7.6), 2, 7, GOLD, 2.4, True)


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


def frayed(c):
    """Grey wrappings under a pale one, its edge in tatters."""
    flat(c, [(-13.6, 19), (-13.4, 14.6), (-11, 11), (-9.4, 15), (-7, 8.6), (-4.8, 13), (-2.4, 7.6), (0, 11.4), (0, 12.6)], WRAP, 2, 1)
    flat(c, [(13.6, 19), (13.4, 13), (11.4, 15.4), (9, 9.6), (6.6, 13.4), (4, 8), (2, 11.6), (0, 11.4), (0, 12.6)], WRAP, 1, 1)
    flat(c, [(-13.6, 19), (-12, 21), (-1.6, 26.4), (1.6, 26.4), (12, 21), (13.6, 19), (1.4, 12.6), (-1.4, 12.6)], WRAP, 3, 1)
    for a, b in (((-8, 21.4), (2.6, 16.4)), ((-3, 23.8), (7.8, 18.8))):
        c.limb([a + (.8,), b + (.8,)], SHROUD, edge=0)


def topweb(c):
    for a in ((-9, 20), (-1, 15.4), (9, 20.4), (1, 25)):
        c.limb([(0, 20.2, .8), a + (.7,)], SPIDER, edge=0)
    c.curve([(-5, 20, .7), (-.6, 17.6, .7), (5, 20.4, .7), (.6, 22.8, .7), (-5, 20, .7)], SPIDER, edge=0)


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


CLOTHS = {
    "cloth_linen": square(LINEN, FLAX, lambda c: flower(c, 0, 20.4, 2.5)),
    "cloth": square(WHITE, SEA),
    "cloth_shroud": square(SHROUD, None, None, frayed),
    "cloth_wool": square(WOOL, None, None, lambda c: fluff(c, ((-12, 18.6), (-7.6, 16.4), (-3.2, 14.2), (1.4, 14.2), (6, 16.2), (11, 18.4)), 2.7)),
    "cloth_spider": square(SILK, SPIDER, topweb),
    "cloth_moth": square(MOTH, GOLD, topeye),
    "cloth_wisp": square(WISP, None, lights((0, 20.4, 3), (-8, 11, 2), (7, 9, 2))),
    "cloth_astral": square(ASTRAL, PINK, topstar),
}


def quill(c, col, tip=None, bars=()):
    """The bank's feather, larger."""
    P = slant(0, 16)
    c.limb([P(0, -20) + (1.1,), P(0, -8) + (1.3,)], CREAM)
    c.plate([P(0, -13), P(-5, -7), P(-6.4, 3), P(-5, 12), P(0, 19.6), P(4, 12), P(5.4, 7), P(3, 6), P(5.8, 1), P(3.4, 0), P(5, -7)], col, bevel=1.8)
    for b in bars:
        c.limb([P(-5.4, b + 2.6) + (1.1,), P(0, b) + (1.1,), P(4.4, b + 2.6) + (1.1,)], CREAM, edge=0)
    if tip:
        c.plate([P(-5.6, 9), P(-5, 12), P(0, 19.6), P(4, 12), P(4.6, 9), P(0, 6.4)], tip, bevel=1.4)
    c.carve([P(0, -12), P(0, 14)], 2)


def harpy(c):
    """Long, stiff, barred with cream, gold at the tip."""
    quill(c, RUSSET, GOLD, (-6, 0))


def phoenix(c):
    """A red plume, burning at one end."""
    P = slant(-1, 15)
    c.plate([P(-4, 0), P(-9, 3), P(-6.6, 7), P(-8.4, 12.4), P(-3.6, 11.4), P(-1, 18.4), P(2, 12.4), P(6.6, 14), P(6.4, 8.4), P(9.4, 4), P(4, 0)], GOLD, bevel=1.5)
    c.limb([P(0, -19) + (1.1,), P(0, -8) + (1.3,)], CREAM)
    c.plate([P(0, -13), P(-4.6, -7), P(-5.6, 0), P(-3.6, .6), P(-4.6, 6), P(0, 13.4), P(3.8, 7), P(4.8, 4), P(2.6, 3), P(5.2, -2), P(3, -3), P(4.6, -8)], FIRE, bevel=1.8)
    c.plate([P(-4.4, 4), P(-4.4, 6), P(0, 13.4), P(3.8, 7), P(4.4, 5), P(0, 1.6)], EMBER, bevel=1.2, lift=1)
    c.carve([P(0, -12), P(0, 8)], 2)


SETS = ["%s_%s" % (t, p) for p in ("hat", "robe_top", "robe_bottom") for t in "linen cotton shroud wool spidersilk harpy mothsilk wispweave phoenix".split()]
ICONS = dict({k: plain(globals()[k]) for k in SETS}, **CLOTHS, cloth_harpy=plain(harpy), cloth_phoenix=plain(phoenix))
