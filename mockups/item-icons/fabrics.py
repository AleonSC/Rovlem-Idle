"""The robes' fabrics again, two ways (the owner: "The fabrics look bad"): A, a bolt with a length pulled off it; B, folded in a neat square. A line of
cloth shares one object and changes its weave, hem and mark; the Harpy Feather and the Phoenix Plume are feathers in both."""
import gamekit  # noqa: F401
from art.item_icons.cloth import ASTRAL
from art.item_icons.kit import PINK, star
from art.plain import CREAM, EMBER, GOLD, INK, SEA, WHITE, box, flat, oval, plain, slant
from new_sets import FIRE, FLAX, GLOW, LINEN, MOTH, RUSSET, SHROUD, SILK, SPIDER, WISP, WOOL, WRAP, eyespot, flower, fluff


# ---------------- A: a bolt ----------------

HEM = [(-8, 2.6), (-3, 4), (2, 2.4), (7.4, 4), (12.6, 2.6)]  # left to right


def bolt(col, hem=None, mark=None, ragged=False, core=INK):
    """The roll across the top, its end to the left; the loose length hangs in front."""
    def draw(c):
        low = HEM
        if ragged:
            low = [(-8, 4), (-6, 1.6), (-3.6, 4.4), (-1, 1.8), (2, 4.6), (5, 2), (7.6, 5), (10.4, 2.2), (12.6, 4)]
        c.plate([(-8, 22), (12.6, 24)] + low[::-1], col, bevel=1.8)
        for x in (-2, 5.4):
            c.carve([(x, 18), (x + .6, 6)], 1)
        if hem:
            hem(c, low)
        c.limb([(-9, 23, 5), (10, 24.4, 4.6)], col)
        c.ball(-10, 23, 3.6, 5.6, col)
        oval(c, -10, 23, 2.6, 4.2, col, 1)
        oval(c, -10, 23, 1.6, 2.8, col, 3)
        oval(c, -10, 23, .9, 1.5, core)
        if mark:
            mark(c)
    return plain(draw)


def stripe(col, w=1.5, up=1.8):
    return lambda c, low: c.limb([(x, y + up, w) for x, y in low], col, edge=0)


def two(*fs):
    def both(c, low):
        for f in fs:
            f(c, low)
    return both


def fleecy(c, low):
    fluff(c, [(x, y + 1.6) for x, y in low], 2.8)


def bands(c, low):
    """Wrapping over wrapping."""
    for y in (14, 10, 6):
        c.limb([(-8, y, .8), (12.6, y + 1.8, .8)], SHROUD, edge=0, lift=-1)


def web(c):
    for a in ((-6, 17), (-6, 8.4), (2.4, 5.6), (11, 8.4), (11, 17)):
        c.limb([(2.4, 11.4, .8), a + (.7,)], SPIDER, edge=0)
    c.limb([(-2.6, 14.6, .7), (-2.6, 9.6, .7), (2.4, 8, .7), (7.4, 9.6, .7), (7.4, 14.6, .7)], SPIDER, edge=0)


def stars(c):
    star(c, 2, 11.6, 4.6, CREAM)
    for x, y in ((-5, 8), (9, 14)):
        flat(c, box(x - 1, y - 1, x + 1, y + 1), CREAM, 3)


def lights(*at):
    def draw(c):
        for x, y, r in at:
            c.ball(x, y, r, r, GLOW)
    return draw


A = {
    "cloth_linen": bolt(LINEN, stripe(FLAX), lambda c: flower(c, 2, 12, 2.5)),
    "cloth": bolt(WHITE, two(stripe(SEA), stripe(SEA, .9, 6))),
    "cloth_shroud": bolt(WRAP, bands, ragged=True),
    "cloth_wool": bolt(WOOL, fleecy),
    "cloth_spider": bolt(SILK, stripe(SPIDER), web),
    "cloth_moth": bolt(MOTH, stripe(GOLD), lambda c: eyespot(c, 2, 11.6, 4.2)),
    "cloth_wisp": bolt(WISP, None, lights((2, 13, 2.8), (8.4, 9, 2.1), (-4, 8.6, 2)), ragged=True),
    "cloth_astral": bolt(ASTRAL, stripe(PINK), stars),
}


# ---------------- B: folded square ----------------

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


def topstar(c):
    c.plate([(-7, 20), (-1.6, 21), (0, 25), (1.6, 21), (7, 20), (1.6, 19), (0, 15.4), (-1.6, 19)], CREAM, bevel=.8)
    for x, y in ((-9, 10), (6, 8), (10, 13)):
        flat(c, box(x - 1, y - 1, x + 1, y + 1), CREAM, 3)


def topeye(c):
    for rx, ry, col in ((6.6, 4, GOLD), (4.6, 2.8, SEA)):
        c.ball(0, 20.2, rx, ry, col)
    flat(c, box(-2.4, 20.4, 0, 22), WHITE, 3)


def topweb(c):
    for a in ((-9, 20), (-1, 15.4), (9, 20.4), (1, 25)):
        c.limb([(0, 20.2, .8), a + (.7,)], SPIDER, edge=0)
    c.curve([(-5, 20, .7), (-.6, 17.6, .7), (5, 20.4, .7), (.6, 22.8, .7), (-5, 20, .7)], SPIDER, edge=0)


def frayed(c):
    """Grey wrappings under a pale one, its edge in tatters."""
    flat(c, [(-13.6, 19), (-13.4, 14.6), (-11, 11), (-9.4, 15), (-7, 8.6), (-4.8, 13), (-2.4, 7.6), (0, 11.4), (0, 12.6)], WRAP, 2, 1)
    flat(c, [(13.6, 19), (13.4, 13), (11.4, 15.4), (9, 9.6), (6.6, 13.4), (4, 8), (2, 11.6), (0, 11.4), (0, 12.6)], WRAP, 1, 1)
    flat(c, [(-13.6, 19), (-12, 21), (-1.6, 26.4), (1.6, 26.4), (12, 21), (13.6, 19), (1.4, 12.6), (-1.4, 12.6)], WRAP, 3, 1)
    for a, b in (((-8, 21.4), (2.6, 16.4)), ((-3, 23.8), (7.8, 18.8))):
        c.limb([a + (.8,), b + (.8,)], SHROUD, edge=0)


B = {
    "cloth_linen": square(LINEN, FLAX, lambda c: flower(c, 0, 20.4, 2.5)),
    "cloth": square(WHITE, SEA),
    "cloth_shroud": square(SHROUD, None, None, frayed),
    "cloth_wool": square(WOOL, None, None, lambda c: fluff(c, ((-12, 18.6), (-7.6, 16.4), (-3.2, 14.2), (1.4, 14.2), (6, 16.2), (11, 18.4)), 2.7)),
    "cloth_spider": square(SILK, SPIDER, topweb),
    "cloth_moth": square(MOTH, GOLD, topeye),
    "cloth_wisp": square(WISP, None, lights((0, 20.4, 3), (-8, 11, 2), (7, 9, 2))),
    "cloth_astral": square(ASTRAL, PINK, topstar),
}


# ---------------- The two feathers ----------------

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


FEATHERS = {"cloth_harpy": plain(harpy), "cloth_phoenix": plain(phoenix)}
ORDER = ["cloth_linen", "cloth", "cloth_shroud", "cloth_wool", "cloth_spider", "cloth_harpy", "cloth_moth", "cloth_wisp", "cloth_phoenix", "cloth_astral"]
SETS = {"A": dict(A, **FEATHERS), "B": dict(B, **FEATHERS)}
