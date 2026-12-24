"""The leather, robes, hides and fabrics that came in on 2026-12-24 (one animal, one fabric a tier), in the icon standard. Each piece keeps the shape
and the mark it has on you (art/worn/leather.py, robes.py); a hide or fabric keeps the colours of the set it makes."""
import math

import gamekit  # noqa: F401
from art.beasts.clay import ramp
from art.item_icons.cloth import ASTRAL, brim, chaps, collar, eye, hood, jerkin, robe, skirt, teeth
from art.item_icons.kit import BONE, NIGHT, PINK, mirror, star
from art.plain import CREAM, EMBER, GOLD, HIDE, INK, LEAF, RED, SEA, WHITE, WOOD, box, flat, oval, plain

SNAKE = ramp("#2c260e", "#625622", "#9c8c38", "#c8b85c", "#f0e4a0")
PIG = ramp("#5c2a2c", "#a45c56", "#dc9084", "#f4b8ac", "#ffe0d6")
SHADOW = ramp("#16122a", "#302a4e", "#4e4676", "#7a72a6", "#b4acd8")
MIST = ramp("#1c5450", "#48a498", "#90e0d0", "#c8fcf0", "#ffffff")
FOX = ramp("#48180c", "#94401a", "#d86c2c", "#f49c58", "#ffd0a0")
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

def diamonds(c, pts, r=2.6, col=INK):
    for x, y in pts:
        c.plate([(x - r * .8, y), (x, y + r), (x + r * .8, y), (x, y - r)], col, bevel=.3, edge=0, lift=1)


def stitches(c, pts, col=RED, r=1.5):
    """Crossed stitches."""
    for x, y in pts:
        for s in (-1, 1):
            c.limb([(x - r * s, y - r, .8), (x + r * s, y + r, .8)], col, edge=0, lift=-1)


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


def points(c, xs, y, h, col, w=2.6, up=False):
    """A ragged hem (or tongues of flame, up)."""
    for x in xs:
        c.plate([(x - w, y), (x + w, y), (x + (.4 if up else 0), y + (h if up else -h))], col, bevel=.9)


def feathers(c, rows, col, w=3, h=5.4, alt=None):
    """Rows of feathers, the lowest first: (y, [x, ...])."""
    for i, (y, xs) in enumerate(rows):
        for x in xs:
            c.plate([(x - w, y + h), (x + w, y + h), (x + w, y + 1.4), (x, y - 1.6), (x - w, y + 1.4)], (alt if alt and i % 2 else col), bevel=1.3)


# ---------------- Leather ----------------

def slit(c, x, y, col=GOLD, r=1.7):
    """An eye that shines."""
    oval(c, x, y, r + .7, r + .5, INK)
    oval(c, x, y, r, r, col, 3)


def snakeskin_coif(c):
    """A snake's head, its fangs out."""
    hood(c, SNAKE)
    c.plate([(0, 26), (7, 25), (14, 20.6), (14, 17), (3, 15.6)], SNAKE, bevel=1.6)
    c.limb([(4, 16, 1.1), (13.4, 17, 1.1)], CREAM, edge=0)
    slit(c, 7.4, 21.4)
    teeth(c, ((8, 15.4), (12.4, 16)), WHITE)
    diamonds(c, ((-3, 22.4), (-7.4, 17), (-6, 10), (-3.4, 4.8)), 2.8)


def snakeskin_body(c):
    jerkin(c, SNAKE, None, HIDE, GOLD)
    c.plate([(-3.2, 25), (3.2, 25), (3, 14.6), (-3, 14.6)], CREAM, bevel=1)
    for y in (17.4, 20.6):
        c.carve([(-3, y), (3, y)], 1)
    for s in (-1, 1):
        diamonds(c, ((s * 6.4, 20), (s * 11, 20.4), (s * 5.6, 6)), 2.8)


def snakeskin_chaps(c):
    def sign(c, s):
        diamonds(c, ((s * 5.4, 20), (s * 6.4, 14), (s * 6.4, 8)), 2.8)
        c.limb([(s * 3, 3.4, 1.4), (s * 10, 3.4, 1.4)], CREAM)
    chaps(c, SNAKE, sign=sign)


def pigskin_coif(c):
    """A pig's head: ears up, snout out."""
    c.plate([(-8, 22), (-8.6, 30), (-2.6, 25.6)], PIG, bevel=1.2)
    hood(c, PIG)
    c.plate([(-1.4, 24), (1.6, 30.4), (6, 23.6)], PIG, bevel=1.2)
    c.plate([(4, 23.4), (10.6, 22), (10.6, 14.4), (4, 15)], PIG, bevel=1.6)
    c.ball(11.4, 18.2, 2.8, 4.4, PIG, lift=1)
    for y in (16.8, 19.8):
        flat(c, box(11, y - .8, 12.6, y + .8), INK)
    eye(c, 5, 21)


def pigskin_body(c):
    jerkin(c, PIG, None, HIDE, GOLD)
    c.carve([(0, 24), (0, 14)], 2)
    stitches(c, ((0, 21.4), (0, 16.8)), HIDE, 1.8)
    for s in (-1, 1):
        c.limb([(s * 13.4, 17, 1.6), (s * 9.4, 14.8, 1.6)], HIDE)


def pigskin_chaps(c):
    def sign(c, s):
        stitches(c, ((s * 6, 15.6),), HIDE, 2.4)
    chaps(c, PIG, sign=sign, shin=HIDE)


def shadowhide_coif(c):
    """A deep cowl coming apart at the hem, nobody in it."""
    points(c, (-8.4, -4, .4), 6, 4.4, SHADOW)
    flat(c, [(0, 21), (11, 22), (10.4, 9), (6, 4), (-2, 5)], INK)
    c.plate([(-10, 5), (-11.6, 14), (-10, 23), (-4, 28.6), (5, 29), (13, 23.6), (12.4, 20), (5, 21.6), (.4, 17), (-.6, 9), (2.6, 4)], SHADOW, bevel=2.6)
    c.curve([(12.4, 21, .9), (5, 22.4, .9), (.4, 17.4, .9), (-.4, 9.6, .9), (2.4, 4.6, .9)], MIST, edge=0)


def shadowhide_body(c):
    points(c, (-8, -2.8, 2.8, 8), 5, 3.4, SHADOW, 2.8)
    jerkin(c, SHADOW, None, NIGHT, None)
    c.plate([(-2, 26), (2, 26), (0, 15)], INK, bevel=.5)
    for s in (-1, 1):
        c.limb([(s * 3, 26, .9), (0, 14.6, .9)], MIST, edge=0)
    c.limb([(-4, 9.4, .9), (-5.4, 4, .9)], MIST, edge=0)
    c.limb([(4, 9.4, .9), (5.4, 4, .9)], MIST, edge=0)


def shadowhide_chaps(c):
    for s in (-1, 1):
        points(c, (s * 4, s * 8.6), 5, 3.4, SHADOW, 2.5)

    def sign(c, s):
        c.limb([(s * 4, 21, .9), (s * 7.6, 16.4, .9)], MIST, edge=0)
        c.limb([(s * 4.4, 13.6, .9), (s * 8.4, 9, .9)], MIST, edge=0)
    for s in (-1, 1):
        c.plate([(s * .6, 26), (s * 8.4, 27.4), (s * 10.6, 14), (s * 11, 5), (s * 2, 5), (s * 1.6, 15), (s * .6, 20)], SHADOW, bevel=2.2)
        sign(c, s)
    c.limb([(-8, 26.8, 1.9), (8, 26.8, 1.9)], NIGHT)
    c.plate(box(-2, 25, 2, 29), MIST, bevel=.8)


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


# ---------------- Hides ----------------

def hide_snake(c):
    """A shed skin laid in a bend, diamonds down it."""
    c.curve([(9, 27, 3.6), (-2, 27, 4), (-9, 21.6, 4), (-1, 16, 4), (9, 11, 4), (4, 5.4, 3.8), (-8, 5, 2.4), (-13, 5, .8)], SNAKE)
    c.plate([(7, 30.4), (12, 29.4), (14, 27), (12, 24.4), (7, 23.6)], SNAKE, bevel=1.2, lift=1)
    diamonds(c, ((2.6, 27), (-4.4, 25.6), (-8.4, 20.8), (-2.6, 17), (3.6, 14.4), (8.4, 10.2), (3.4, 5.6), (-3.4, 5)), 2.6)


def hide_pig(c):
    """Wide and pink, the ears and the curl of tail still on."""
    for s in (-1, 1):
        c.plate([(s * 1.6, 25), (s * 6.8, 30.4), (s * 8, 23)], PIG, bevel=1.1, lift=-1)
    c.curve([(0, 5, 1.3), (3.4, 4.4, 1.3), (4, 1.8, 1.2), (1.2, 1.6, 1)], PIG)
    c.plate(mirror([(-3.6, 27.4), (-7, 25), (-13.4, 25), (-13.8, 20), (-11, 16), (-11.4, 11), (-13.8, 8), (-12.4, 3.6), (-6, 5.6), (-2, 4.4)]), PIG, bevel=2.6)
    c.ball(0, 23, 4.2, 3, PIG, lift=1)
    for x in (-1.6, 1.6):
        flat(c, box(x - .8, 22, x + .8, 24), INK)
    c.carve([(0, 17), (0, 8)], 1)


def hide_shadow(c):
    """A dark sheet in tatters, cold light in its seams."""
    c.plate([(-4, 28.4), (0, 26.4), (4, 28.8), (12, 27.6), (11, 19), (13.6, 12), (10.6, 9), (11, 2.4), (6.8, 7), (4, 2), (.4, 7), (-3.4, 1.8), (-6, 7), (-11, 2.6), (-10.4, 9.6),
             (-13.6, 12.4), (-10.8, 19), (-12.4, 27.4)], SHADOW, bevel=2.4)
    c.limb([(-6, 25, .9), (-3.6, 18, .9), (-6.4, 11, .9)], MIST, edge=0)
    c.limb([(6, 25, .9), (3.4, 17, .9), (6, 10, .9)], MIST, edge=0)


def hide_fox(c):
    """A red pelt, white underneath, dark paws and its brush."""
    c.curve([(1, 8, 2.4), (5, 4.4, 3), (10, 5, 3.4), (12.4, 10, 2.8)], FOX)
    c.curve([(12, 9, 2.9), (12, 14.6, .8)], FLEECE)
    for x, y in ((-12, 26), (8, 26), (-12, 7), (6, 9)):
        c.ball(x, y, 2.4, 2.4, HIDE, lift=-1)
    c.plate([(x - 2, 1.6 + y * .95) for x, y in mirror([(-3.4, 29), (-5, 25.4), (-10.4, 27.6), (-11.8, 21.6), (-7.6, 17.6), (-7.6, 12.4), (-11, 8.4), (-9, 3.6), (-4, 6), (-1.6, 4)])],
            FOX, bevel=2.2)
    c.plate([(-2, 24.6), (.8, 21), (1, 13), (-2, 9), (-5, 13), (-4.8, 21)], FLEECE, bevel=1.4)


# ---------------- Fabrics ----------------

def folded(c, col, top=None, layers=(4.6, 10, 15.4)):
    """A folded pile, as cloth is."""
    for y in layers:
        c.limb([(-10, y, 2.9), (11, y, 2.9)], col)
        c.carve([(-7, y - 2.4), (13, y - 2.4)], 2)
    c.plate([(-12.6, 16), (-7, 24.6), (13.4, 24.6), (12.6, 16)], top or col, bevel=1.4)


def cloth_linen(c):
    """Tied up with twine, a sprig of flax tucked in."""
    folded(c, LINEN)
    c.limb([(-4.6, 24, 1.2), (-6, 16, 1.2), (-6, 3, 1.2)], WOOD)
    c.limb([(4, 20, 1), (-3, 17, 1)], LEAF)
    flower(c, 5.6, 21, 2.8)


def cloth_shroud(c):
    """Grave wrappings wound in a ball, one frayed end loose."""
    c.plate([(0, 7), (6, 2.4), (13.6, 2), (11.8, 4.4), (14, 6.6), (8, 7.4), (4, 10)], WRAP, bevel=1.1, lift=-1)
    c.ball(-1, 17, 11.6, 12, WRAP)
    for pts in ([(-12, 20), (-3, 24.6), (7.4, 25)], [(-12.4, 14.6), (-2, 19.6), (10, 20)], [(-10, 9), (-1, 14), (10.4, 14)]):
        c.curve([p + (.9,) for p in pts], SHROUD, edge=0, lift=-1)
    c.curve([(-6, 27, .9), (-1.6, 17, .9), (4, 6.4, .9)], SHROUD, edge=0, lift=-1)
    c.curve([(-1, 28.6, .9), (4, 18, .9), (8.6, 9.4, .9)], SHROUD, edge=0, lift=-1)


def cloth_wool(c):
    """Thick green wool, fleece all along the fold."""
    folded(c, WOOL, layers=(5, 12))
    fluff(c, ((-11, 17.6), (-6, 16.6), (-1, 16.6), (4, 16.6), (9, 16.6), (13, 17.6)), 3)


def cloth_spider(c):
    """Silk wound on a twig, the spider let down from it."""
    c.limb([(-13, 5.6, 1.5), (12, 28, 1.3)], WOOD)
    c.ball(-1, 16.6, 12, 7.2, SILK, deg=42)
    for k in (-6, -2, 2, 6):
        x, y = -1 + k * .74, 16.6 + k * .68
        c.carve([(x - 4.4, y + 4.6), (x + 4.4, y - 4.6)], 1)
    c.limb([(10, 25, .7), (10, 12, .7)], SILK, edge=0)
    for s in (-1, 1):
        for a, b in ((4, 12), (4.4, 7.6), (3.4, 3.6)):
            c.limb([(10, 8, .8), (10 + s * a, b, .7)], SPIDER, edge=0)
    c.ball(10, 8, 3, 3.4, SPIDER)
    flat(c, box(9, 7, 11, 9), RED, 3)


def plume(c, col, end, bars=()):
    """A long feather leaning right: quill, two vanes, notches where they have parted, a tip of its own colour."""
    c.limb([(-12.6, 2.6, 1.2), (-6, 9.6, 1.2)], CREAM)
    c.plate([(-8, 7), (-9.6, 12.6), (-7.6, 19), (-5.4, 17.6), (-5, 23), (1, 27.6), (7, 30.2), (13.4, 30.4), (13.6, 24), (11, 17.6), (7.6, 17.6), (8, 13), (3, 8.6), (-3, 6.4)], col, bevel=1.8)
    c.plate([(3, 28.4), (7, 30.2), (13.4, 30.4), (13.6, 24), (12, 20), (8, 24)], end, bevel=1.3)
    for x, y in bars:
        c.limb([(x - 5, y + 2.4, 1.2), (x, y, 1.2)], end, edge=0)
        c.limb([(x, y, 1.2), (x + 2.6, y - 5, 1.2)], end, edge=0, lift=-1)
    c.limb([(-7, 8.6, .8), (12, 28.6, .7)], col, edge=0, lift=-2)


def cloth_harpy(c):
    """A long flight feather barred with cream."""
    plume(c, RUSSET, CREAM, ((-2, 14), (4, 20.4)))


def cloth_moth(c):
    """Rose silk off the roll, a moth's eye woven in."""
    c.plate([(-10, 25), (10, 25), (11.4, 5), (6, 3), (0, 5), (-6, 3), (-11.4, 5)], MOTH, bevel=1.8)
    c.limb([(-10.6, 5.6, 1.2), (-6, 3.8, 1.2), (0, 5.6, 1.2), (6, 3.8, 1.2), (10.6, 5.6, 1.2)], GOLD, edge=0)
    eyespot(c, 0, 14, 5.6)
    c.limb([(-13, 26, 1.8), (13, 26, 1.8)], WOOD)
    c.limb([(-9.4, 26, 3.4), (9.4, 26, 3.4)], MOTH, lift=1)


def cloth_wisp(c):
    """Marsh-dark cloth, lights moving in it."""
    points(c, (-9, -3, 3, 9), 5, 3.2, WISP, 3)
    folded(c, WISP, layers=(7, 13))
    for x, y, r in ((2.4, 20.6, 3.2), (-6, 13, 2), (7, 8, 2)):
        light(c, x, y, r)


def cloth_phoenix(c):
    """A tail plume still alight: an eye at its end, flames off its edge."""
    for pts in ([(-9, 8), (-13.6, 18), (-5, 17)], [(-8, 15), (-11, 27), (-1, 24)], [(-4, 21), (-3.6, 30.6), (6, 28)], [(-3, 7), (6, 3), (6, 12)], [(4, 9), (13.4, 9.6), (9, 19)]):
        c.plate(pts, GOLD, bevel=1.3)
    plume(c, FIRE, EMBER)
    c.ball(5.4, 21.6, 4.4, 4.4, GOLD)
    c.ball(5.4, 21.6, 2.2, 2.2, SEA)


def cloth_astral(c):
    """A fold of night sky."""
    folded(c, ASTRAL)
    c.limb([(-12, 16, 1.3), (12.4, 16, 1.3)], PINK)
    star(c, 1, 20.8, 4, CREAM)
    for x, y in ((-6, 10), (5, 11), (1, 5)):
        flat(c, box(x - 1, y - 1, x + 1, y + 1), CREAM, 3)


TIERS = {"_coif _body _chaps": "snakeskin pigskin shadowhide", "_hat _robe_top _robe_bottom": "linen cotton shroud wool spidersilk harpy mothsilk wispweave phoenix"}
NAMES = [t + p for ps, ts in TIERS.items() for p in ps.split() for t in ts.split()]
NAMES += ["hide_" + h for h in "snake pig shadow fox".split()] + ["cloth_" + f for f in "linen shroud wool spider harpy moth wisp phoenix astral".split()]
ICONS = {k: plain(globals()[k]) for k in NAMES}
