"""What stands on the Shop's Skills shelves (ContentDb.Shop): each skill's tool in five metals, the upgrades and crew all skills
share, Cartography's own, and the skilling outfits and gloves. All in the icon standard (plain.py)."""
from .farming import SKILL_GLOVES
from .outfits import OUTFITS
from .plain import (CREAM, EMBER, GLASS, GOLD, GREY, HIDE, INK, LEAF, METAL, PALE, PLUM, RED, SACK, SEA, SLATE, STONE, WHITE, WOOD,
                    box, flat, oval, plain, roll, shaped, slant, tones)
from .beasts.clay import ramp

FAIR = ramp("#6c3c28", "#bc8058", "#eab48c", "#fbd4b0", "#fff0dc")
TAN = ramp("#4a2818", "#80503a", "#b47c54", "#d8a47c", "#f4d0ac")
BROWN = ramp("#3c1e14", "#7a4830", "#a86c48", "#cc946c", "#ecc09c")


# ---------------- Tools: draw(c, m), m the tier's metal ----------------

def axe(c, m):
    P = slant(2, 20.4)
    c.limb([(-11, 5, 2.1), P(0, 6) + (2.1,)], WOOD)
    c.plate([P(-4.4, 3.4), P(3, 3.4), P(8, 7.6), P(11.6, 4), P(12.6, 0), P(11.6, -5), P(8, -9), P(3, -3.8), P(-4.4, -3.8)], m, bevel=1.7)
    c.carve([P(-1.4, 3), P(-1.4, -3.4)], 1)


def pickaxe(c, m):
    P = slant(3, 19.4)
    c.limb([(-11, 5, 2.1), P(0, 5) + (2.1,)], WOOD)
    c.curve([P(a, b) + (r,) for a, b, r in ((-14.4, -4.4, .8), (-8.4, 1, 2.5), (0, 3, 3.3), (8.4, 1, 2.5), (14.4, -4.4, .8))], m)


def harpoon(c, m):
    P = slant(5.4, 20.6)
    c.limb([(-12, 3.4, 1.8), P(0, 0) + (1.8,)], WOOD)
    c.plate([P(0, 13), P(7.6, -3.6), P(2.4, -1.4), P(-2.4, -1.4), P(-7.6, -3.6)], m, bevel=1.5)
    c.limb([P(-2, -4) + (1.4,), P(2, -4) + (1.4,)], RED)


def hammer(c, m):
    P = slant(3, 20)
    c.limb([(-11, 5, 2.2), (4, 20, 2.2)], WOOD)
    c.plate([P(-11, 5.6), P(11, 5.6), P(11, -5.6), P(-11, -5.6)], m, bevel=1.6)
    for a in (-6.6, 6.6):
        c.carve([P(a, 5), P(a, -5)], 1)


def pan(c, m):
    c.limb([(2, 17, 1.9), (13, 28, 2.1)], WOOD)
    c.ball(-3, 12.6, 11, 10.4, m)
    oval(c, -3, 12.6, 7.8, 7.2, m, 1)
    c.limb([(-8, 14.6, .7), (-6, 17, .7)], m, lift=2, edge=0)


def fingerguards(c, m):
    """A thief's glove, its fingertips capped in the metal."""
    glove(c, HIDE, HIDE)
    for i, h in ((-6.4, 25), (-2, 28.4), (2.4, 28), (6.6, 24)):
        c.limb([(i - 2, h - 3, 2.6), (i - 2, h, 2.4)], m)
    c.limb([(9, 17.6, 2.7), (10.4, 19.4, 2.6)], m)


def sickle(c, m):
    c.limb([(-10, 3.6, 2.3), (-5.4, 10, 2.1)], WOOD)
    c.curve([(-5, 11, 2.2), (-9.6, 18, 3.2), (-6, 26, 3.6), (3, 27.6, 3.2), (10.6, 22, 2.2), (12.6, 13.6, .6)], m)


def trap(c, m):
    """A jaw trap, set."""
    c.limb([(-12, 5, 2.2), (12, 5, 2.2)], m, lift=-1)
    for s in (-1, 1):
        for x, y in ((6, 9.6), (9.6, 15), (11.4, 21.4)):
            c.plate([(s * (x + 2.4), y - 2.6), (s * (x - 4.6), y + 3), (s * (x + 1.8), y + 3)], WHITE, bevel=.8)
        c.curve([(s * 1, 6.4, 2.2), (s * 8.4, 8.4, 2.4), (s * 12.4, 15, 2.4), (s * 12.6, 25, 2)], m)
    c.ball(0, 9, 4.4, 2.6, GOLD)


def compass(c, m):
    c.ball(0, 28, 3, 3, m)
    oval(c, 0, 28, 1.4, 1.4, m, 0)
    c.ball(0, 14, 13, 13, m)
    oval(c, 0, 14, 9.6, 9.6, CREAM, 2)
    for s, col in ((1, RED), (-1, SLATE)):
        flat(c, [(s * 4.6, 14 + s * 7.4), (-s * 2.2, 14 + s * 1.6), (s * 2.2, 14 - s * 1.6)], col, 2)
    oval(c, 0, 14, 1.5, 1.5, GOLD, 3)


def knife(c, m):
    P = slant(-2, 13.6)
    c.plate([P(-3.6, 0), P(-3.6, 13), P(-1, 19), P(3.6, 21.4), P(3.6, 0)], m, bevel=1.7)
    c.limb([P(0, -10) + (2.7,), P(0, -2) + (2.5,)], HIDE)
    c.limb([P(-4.6, .4) + (1.5,), P(4.6, .4) + (1.5,)], GOLD)


def whittler(c, m):
    """A short hooked blade in a fat wooden handle, a feather at its end."""
    P = slant(1, 16)
    c.plate([P(0, -14), P(-5, -15), P(-8.4, -11), P(-8, -4), P(-2, -7)], CREAM, bevel=1.2)
    c.curve([P(0, 0) + (2.7,), P(-.6, 6) + (2.8,), P(1, 10.6) + (2.3,), P(5.6, 12.8) + (.7,)], m)
    c.limb([P(0, -14) + (2.7,), P(0, -6) + (3.4,), P(0, 0) + (2.8,)], WOOD)
    c.limb([P(-2.6, .6) + (1.1,), P(2.6, .6) + (1.1,)], GOLD, edge=0)


def stylus(c, m):
    """A fat pen, nib down, a drop of ink on it."""
    P = slant(1, 17)
    c.limb([P(0, -1) + (2.5,), P(0, 14.6) + (2.2,)], WOOD)
    c.plate([P(-3.6, -2), P(3.6, -2), P(4, -8), P(.4, -18.4), P(-.4, -18.4), P(-4, -8)], m, bevel=1.4)
    c.carve([P(0, -8), P(0, -16)], 2)
    c.limb([P(-3, -1) + (1.5,), P(3, -1) + (1.5,)], GOLD)
    c.ball(-12, 4, 2.5, 2.5, SEA)


def hoe(c, m):
    c.limb([(-11, 4, 2), (6, 26, 2)], WOOD)
    c.limb([(3, 26, 2), (9, 26, 2)], m)
    c.plate([(6, 28.6), (12, 28), (14.4, 22), (14.4, 13.4), (5.4, 15), (6.4, 22)], m, bevel=1.6)


def pitchfork(c, m):
    P = slant(.4, 15.8)
    c.limb([(-11.4, 4, 2), P(0, 0) + (2,)], WOOD)
    for a in (-7, 0, 7):
        c.limb([P(a, 0) + (1.7,), P(a, 9) + (1.5,), P(a, 13.4) + (.7,)], m)
    c.limb([P(-7, 0) + (1.8,), P(7, 0) + (1.8,)], m)


def spyglass(c, m):
    """Three draws of leather, a wide metal ring on each joint, the glass at the big end."""
    P = slant(0, 16)
    for b0, b1, r in ((-15, -6, 2.9), (-6, 4, 3.9), (4, 14, 5)):
        c.plate([P(-r, b1), P(r, b1), P(r, b0), P(-r, b0)], HIDE, bevel=1.7)
    for b, r in ((-16, 3.9), (-6, 4.7), (4, 5.7), (13, 6.3)):
        c.plate([P(-r, b + 1.7), P(r, b + 1.7), P(r, b - 1.7), P(-r, b - 1.7)], m, bevel=1.2)
    c.plate([P(-4.6, 17), P(4.6, 17), P(5, 14.6), P(-5, 14.6)], GLASS, bevel=.9)


def censer(c, m):
    """A round pot on its chain, embers in its holes, one curl of smoke."""
    for s in (-1, 1):
        c.limb([(0, 29, 1), (s * 8, 15, 1)], m, lift=-1)
    c.ball(0, 28.6, 2.4, 2.2, m)
    c.plate([(-5, 2), (5, 2), (3, 6), (-3, 6)], m, bevel=1, lift=-1)
    c.ball(0, 11, 10.4, 8, m)
    c.plate([(-8, 14), (8, 14), (3.4, 20), (0, 22), (-3.4, 20)], m, bevel=1.6)
    c.limb([(-9.6, 13.6, 1.5), (9.6, 13.6, 1.5)], GOLD)
    for x in (-5, 0, 5):
        oval(c, x, 9, 1.6, 2.1, EMBER, 2)


def pestle(c, m):
    """A stone mortar, the pestle in the tier's metal, a leaf over the rim."""
    c.plate([(-9, 16), (-13, 20), (-12.4, 26), (-7, 23), (-5, 17)], LEAF, bevel=1.3)
    c.limb([(0, 16, 2.6), (8.4, 27, 3.3)], m)
    c.plate([(-12, 16), (12, 16), (9, 6), (5, 4), (-5, 4), (-9, 6)], STONE, bevel=2.4)
    c.plate(box(-7, 2, 7, 5), STONE, bevel=1, lift=-1)
    c.limb([(-12, 15.4, 2), (12, 15.4, 2)], STONE, lift=1)


def wand(c, m):
    """A dark wand, a claw of the metal at its end round a violet stone."""
    P = slant(4, 20)
    c.limb([(-11.6, 4.4, 2.2), P(0, 0) + (1.9,)], WOOD)
    c.limb([(-11.6, 4.4, 2.6), (-9.6, 6.4, 2.5)], m)
    c.plate([P(-2.6, -3), P(2.6, -3), P(6, 5), P(-6, 5)], m, bevel=1.3)
    c.ball(*P(0, 7), 5.6, 5.6, PLUM)
    x, y = P(-1.6, 9.4)
    flat(c, box(x - 1, y - 1, x + 1, y + 1), PLUM, 4)


def saw(c, m):
    P = slant(0, 16)
    c.plate([P(-4, 4), P(5.4, 4), P(3.4, -17), P(-1.4, -17)], m, bevel=1.3)
    for i in range(5):
        b = 1 - i * 4
        c.plate([P(5 - i * .4, b + 2), P(8.4 - i * .4, b - 1), P(5 - i * .4, b - 2)], m, bevel=.4, lift=-1, edge=0)
    c.plate([P(-7, 3), P(-6.6, 13.4), P(-3, 16), P(5, 15.4), P(8, 11), P(7, 3)], WOOD, bevel=1.7)
    c.plate([P(-3, 7), P(-2.4, 12.6), P(2.6, 12), P(3.6, 7)], INK, bevel=0)


TOOLS = {"woodcutting": axe, "mining": pickaxe, "fishing": harpoon, "foraging": sickle, "hunter": trap, "thieving": fingerguards, "sailing": compass,
         "farming": hoe, "husbandry": pitchfork, "smithing": hammer, "cooking": pan, "crafting": knife, "fletching": whittler, "inscription": stylus,
         "devotion": censer, "herblore": pestle, "arcana": wand, "construction": saw}


# ---------------- Upgrades every skill shares (UpgradeDef.SharedArt), and Cartography's own ----------------

def encyclopedia(c):
    """Three volumes."""
    for x, w, h, col in ((-9.5, 4.5, 24, SEA), (0, 5, 29, LEAF), (9.5, 4.5, 26, RED)):
        shaped(c, box(x - w, 2, x + w, h), roll(x, w), 0, col)
        shaped(c, box(x - w, h - 7, x + w, h - 4), roll(x, w), 0, GOLD, edge=0)


def treatise(c):
    """A great tome."""
    flat(c, box(-10, 2, 12, 26), RED, 1)
    flat(c, box(-10, 3, 11, 26), CREAM, 2)
    flat(c, box(-10, 3, 11, 4), CREAM, 1)
    c.plate(box(-12, 6, 9, 30), RED, bevel=1.4)
    c.carve([(-7.5, 7), (-7.5, 29.5)], 1)
    c.plate([(1, 26), (7, 18), (1, 10), (-5, 18)], GOLD, bevel=1.6)


def thrift(c):
    """A mended sack: materials kept."""
    c.plate([(-4, 20), (-8, 28), (-3, 26.4), (0, 29), (3, 26.4), (8, 28), (4, 20)], SACK, bevel=1.4)
    c.plate([(-4, 21), (4, 21), (10, 15), (13, 8), (11, 2), (-11, 2), (-13, 8), (-10, 15)], SACK, bevel=3.4)
    c.limb([(-5, 20.5, 1.5), (5, 20.5, 1.5)], RED)
    c.plate(box(-5, 5, 5, 14), LEAF, bevel=1)
    for x, y in ((-6, 12), (-6, 9), (-6, 6), (5, 12), (5, 9), (5, 6), (-4, 14), (-1, 14), (2, 14), (-4, 4), (-1, 4), (2, 4)):
        c.dot(x + .5, y + .5, CREAM[3])


def crate(c, x0, y0, x1, y1, slats=2):
    flat(c, box(x0, y0, x1, y1), WOOD, 0, edge=1)
    h = (y1 - y0 + 1) / slats
    for i in range(slats):
        c.plate(box(x0, y0 + i * h, x1, y0 + (i + 1) * h - 1), PALE, bevel=.9)
    for x in (x0, x1 - 3):
        c.plate(box(x, y0, x + 3, y1), WOOD, bevel=.8)


def fruit(c, x, y, r, col, k=-1):
    c.ball(x, y, r, r, col)
    c.dots([(x - 2, y + 2), (x - 2 + k, y + 2 + k)] if r > 4.5 else [(x - 1, y + 1)], col[4])


def surplus(c):
    """A crate filled past its rim: double output."""
    for x, y, r, col in ((-6, 20, 5, RED), (6, 20, 5, LEAF), (0, 24, 5.4, EMBER)):
        fruit(c, x, y, r, col)
    crate(c, -13, 2, 13, 17)


def abundance(c):
    """The horn of plenty: Surplus past its cap."""
    c.curve([(-5, 28, .9), (-10, 27, 2.6), (-11, 20, 4.4), (-7, 14, 6.4), (0, 12, 8.4)], PALE)
    for p in (((-14.5, 23), (-7.6, 23.6)), ((-15, 15.6), (-7, 20.4)), ((-9, 7), (-3.6, 20))):
        c.carve(p, 1)
    c.ball(2, 12, 3.6, 9.4, GOLD, deg=6)
    for x, y, r, col in ((8, 18, 5, EMBER), (11.4, 9.4, 4, PLUM), (5, 7, 5.4, RED)):
        fruit(c, x, y, r, col, 1)


def signal_flags(c):
    """Two flags crossed."""
    for s, col in ((1, GOLD), (-1, RED)):
        c.limb([(-s * 7, 3, 1.6), (s * 5, 28, 1.5)], WOOD)
        c.plate([(s * 4.6, 28.6), (s * 14, 25.4), (s * 11, 21), (s * 11.4, 15), (s * .4, 18)], col, bevel=1.6)


def drafting_table(c):
    """A slanted board, a map with its route on it."""
    for x in (-9, 9):
        c.limb([(x, 14, 1.7), (x * 1.3, 3, 1.7)], WOOD, lift=-1)
    c.plate([(-15, 11), (15, 11), (12, 29), (-12, 29)], WOOD, bevel=1.4)
    flat(c, [(-10.4, 14), (10.4, 14), (8.6, 26.4), (-8.6, 26.4)], CREAM)
    c.limb([(-6, 17, 1), (-1, 22, 1), (3, 18.4, 1), (6, 22.6, 1)], RED, edge=0)


def fixative_ink(c):
    """A pot of ink, a quill in it."""
    c.plate([(-1, 18), (3, 19), (12, 26), (13, 30), (8, 29.6), (1, 24)], CREAM, bevel=1.4)
    c.limb([(-3, 14, .9), (9, 28, .7)], CREAM, lift=-1, edge=0)
    c.plate([(-11, 13), (-6, 17), (5, 17), (10, 13), (10, 3), (8, 2), (-9, 2), (-11, 3)], SEA, bevel=2.2)
    c.limb([(-6, 17, 1.9), (5, 17, 1.9)], GOLD)
    flat(c, box(-7, 6, 6, 11), CREAM)


# ---------------- Crew ----------------

def head(c, skin, cloth):
    """A close-up: a big head, two eyes, a collar in the worker's colour (WorkScene's workers wear the same shirts)."""
    c.plate([(-14, 1), (-12, 6), (-6, 8), (6, 8), (12, 6), (14, 1)], cloth, bevel=1.8)
    for s in (-1, 1):
        c.ball(s * 9, 13, 2.2, 2.6, skin)
    c.ball(0, 14, 9, 8.6, skin)
    for x in (-4.5, 3):
        flat(c, box(x, 12, x + 2, 15), INK)


def worker2(c):
    head(c, FAIR, LEAF)
    c.limb([(9, 23, 1.3), (12, 29, .9)], RED)
    c.plate([(-10, 20), (-9, 26), (-3, 29), (5, 28), (9, 24), (10, 20)], WOOD, bevel=2.4)
    c.limb([(-10.6, 19.6, 1.7), (11.6, 19.6, 1.7)], WOOD, lift=-1)


def worker3(c):
    head(c, TAN, SEA)
    c.plate([(-10, 14), (-6, 11), (6, 11), (10, 14), (8, 5), (0, 1), (-8, 5)], WHITE, bevel=2)
    c.plate([(-9, 20), (-8, 26), (-3, 30), (3, 30), (8, 26), (9, 20)], GREY, bevel=2.4)
    c.limb([(-9, 19.6, 2), (9, 19.6, 2)], GREY, lift=1)


def worker4(c):
    head(c, BROWN, EMBER)
    c.limb([(8, 21, 2.2), (13, 17, 1.2)], RED)
    c.plate([(-9.6, 18), (-9, 25), (-4, 29), (4, 29), (9, 25), (9.6, 18)], RED, bevel=2.4)
    for x, y in ((-5, 22), (0, 25), (5, 21)):
        flat(c, box(x, y, x + 2, y + 2), CREAM)


def worker5(c):
    for s in (-1, 1):
        c.limb([(s * 8.6, 17, 2.6), (s * 10, 5, 2.4)], EMBER)
    head(c, FAIR, PLUM)
    c.ball(0, 25, 8, 5, GOLD)
    oval(c, 0, 20.4, 15, 3, GOLD, 2)
    oval(c, 0, 19.6, 15, 2.2, GOLD, 1)
    flat(c, box(-7.6, 22, 7.6, 24), PLUM)


def foreman(c):
    """A yellow hat, a moustache and the day's list."""
    c.xf = lambda x, y: (x - 2, y)
    head(c, FAIR, SLATE)
    c.limb([(-4.6, 9.6, 1.3), (0, 10.6, 1.4), (4.6, 9.6, 1.3)], WOOD, lift=-1, edge=0)
    c.plate([(-9, 20), (-8, 26), (-3, 30), (3, 30), (8, 26), (9, 20)], GOLD, bevel=2.4)
    c.limb([(-11, 19.6, 1.6), (11, 19.6, 1.6)], GOLD, lift=-1)
    c.xf = None
    c.plate(box(4, 1, 14, 14), WOOD, bevel=.9)
    flat(c, box(6, 3, 12, 12), CREAM)
    for y in (9, 6):
        c.line([(7.5, y + .5), (10.5, y + .5)], WOOD[1])


def drill(c):
    """The crew's drum."""
    c.ball(0, 5.5, 13, 3.4, GOLD, edge=0)
    oval(c, 0, 7.4, 13, 3.4, RED, 2)
    shaped(c, box(-13, 7.4, 13, 19), roll(0, 13), 0, RED, edge=0)
    for a, b in (((-12.5, 18), (-6.5, 6)), ((-6.5, 6), (-.5, 18)), ((-.5, 18), (5.5, 6)), ((5.5, 6), (11.5, 18))):
        c.line([a, b], CREAM[3])
        c.line([(a[0] + 1, a[1]), (b[0] + 1, b[1])], CREAM[3])
    c.ball(0, 19, 14, 5, GOLD)
    oval(c, 0, 20, 12, 3.8, CREAM, 2)
    c.limb([(-3, 21, 1.6), (12, 29, 1.4)], PALE)


# ---------------- Gloves and outfits ----------------

def glove(c, col, cuff):
    """An open glove with fingers."""
    for i, h in ((-6.4, 25), (-2, 28.4), (2.4, 28), (6.6, 24)):
        c.limb([(i - 2, 14, 2.4), (i - 2, h, 2.2)], col)
    c.limb([(5, 12, 3), (10, 19, 2.4)], col)
    c.plate([(-10.8, 17), (6.8, 17), (6.4, 9), (-10.4, 9)], col, bevel=2.4, edge=0)
    c.plate([(-10, 10), (6, 10), (8, 2), (-12, 2)], cuff, bevel=1.4, lift=-1 if cuff is col else 0)


def mitt(col, badge):
    """A skill's level 99 gloves: a mitt in its colour, a gold cuff, its badge."""
    def draw(c):
        c.plate([(-10, 12), (-10.4, 23), (-7, 28.6), (-1, 30), (4, 28), (6, 22), (6, 12)], col, bevel=2.6)
        c.limb([(5, 12, 3), (10, 19, 2.4)], col, edge=0)
        c.plate([(-10.8, 17), (6.8, 17), (6.4, 9), (-10.4, 9)], col, bevel=2.4, edge=0)
        c.plate([(-10, 10), (6, 10), (8, 2), (-12, 2)], GOLD, bevel=1.4)
        c.ball(-2, 18, 4, 4, badge)
    return draw


def shirt(c, col, collar=None):
    """The outfits' shared cut: a tunic, sleeves out. collar: the colour that shows at the neck."""
    for s in (-1, 1):
        c.plate([(s * 6, 28), (s * 10, 27), (s * 15, 17), (s * 9, 13)], col, bevel=1.8)
    if collar:
        flat(c, box(-4, 24, 4, 28.6), collar, 1)
    c.plate([(-9, 28), (-4, 29.4), (0, 24 if collar else 26), (4, 29.4), (9, 28), (9, 3), (-9, 3)], col, bevel=2)


def belt(c, col, buckle=GOLD):
    flat(c, box(-9, 12, 9, 15), col)
    c.plate(box(-2.4, 11, 2.4, 16), buckle, bevel=.9)


def robe(c, col):
    """Wide sleeves and a skirt to the shelf."""
    for s in (-1, 1):
        c.plate([(s * 5, 28.4), (s * 9, 27), (s * 15, 15), (s * 14, 11), (s * 8, 12)], col, bevel=1.8)
    c.plate([(-8, 28), (-4, 29.4), (0, 25), (4, 29.4), (8, 28), (8, 14), (12, 2), (-12, 2), (-8, 14)], col, bevel=2)


def hood(c, col):
    """A hood lying down round the neck."""
    c.plate([(-9, 24), (-8, 29), (-3, 30.6), (3, 30.6), (8, 29), (9, 24), (4, 22), (0, 19.6), (-4, 22)], col, bevel=1.8)
    flat(c, [(-4.4, 28.4), (4.4, 28.4), (2, 24.4), (0, 23), (-2, 24.4)], INK)


def stole(c, col):
    """Two bands hanging from the neck."""
    for s in (-1, 1):
        c.plate([(s * 2.4, 29), (s * 6.4, 28.6), (s * 7, 6), (s * 2.6, 6)], col, bevel=1)


def straps(c, col):
    for s in (-1, 1):
        c.limb([(s * 5.4, 28, 1.3), (s * 5.4, 13, 1.3)], col)


def scarf(c, col):
    c.plate([(-6.4, 29), (6.4, 29), (4.6, 24), (0, 19), (-4.6, 24)], col, bevel=1.3)


def buttons(c, xs, ys, col=GOLD):
    for x in xs:
        for y in ys:
            flat(c, box(x - 1, y - 1, x + 1, y + 1), col, 3)


def lumberjack(c, col, trim):
    shirt(c, col)
    for x in (-5.5, 4.5):  # the checks
        for d in (0, 1):
            c.carve([(x + d, 3.5), (x + d, 27)], 1)
    for y in (8.5, 20.5):
        for d in (0, 1):
            c.carve([(-14, y + d), (13.6, y + d)], 1)
    belt(c, WOOD)


def prospector(c, col, trim):
    shirt(c, col)
    straps(c, trim)
    belt(c, trim, METAL["iron"])


def angler(c, col, trim):
    """An oilskin: a big collar, toggles down the front."""
    shirt(c, col)
    c.carve([(0, 4), (0, 25)], 1)
    c.plate([(-9, 28.4), (-3, 29.6), (0, 24), (3, 29.6), (9, 28.4), (6, 20), (0, 22), (-6, 20)], trim, bevel=1.4)
    for y in (17, 12, 7):
        c.limb([(-3, y, 1.1), (3, y, 1.1)], trim, edge=0)


def forager(c, col, trim):
    """A satchel's strap, a flower in it."""
    shirt(c, col)
    c.limb([(-8, 27, 1.7), (7, 9, 1.7)], HIDE)
    c.plate(box(1, 3, 11, 12), HIDE, bevel=1.3)
    for x, y in ((-6, 0), (-2, 0), (-4, 2), (-4, -2)):
        c.ball(x, 21 + y, 1.9, 1.9, trim, edge=0)
    flat(c, box(-5, 20, -3, 22), GOLD, 3)


def trapper(c, col, trim):
    """Fur round the shoulders."""
    shirt(c, col)
    belt(c, HIDE)
    for x, y in ((-9, 24.6), (9, 24.6), (-5.4, 22.6), (5.4, 22.6), (0, 21.6), (-8, 27.6), (8, 27.6)):
        c.ball(x, y, 3.3, 3.1, trim)


def rogue(c, col, trim):
    shirt(c, col)
    c.limb([(-8.4, 14, 1.9), (8.4, 11.4, 1.9)], trim)
    c.plate([(4, 12), (8, 11), (8.6, 4), (5, 3)], trim, bevel=.9)
    hood(c, col)


def sailor(c, col, trim):
    """A white coat, blue lapels, two rows of gold buttons."""
    shirt(c, col)
    c.plate([(-9, 28.4), (-3.4, 29.6), (0, 19), (-6.6, 20)], trim, bevel=1.1)
    c.plate([(9, 28.4), (3.4, 29.6), (0, 19), (6.6, 20)], trim, bevel=1.1)
    flat(c, box(-9, 3, 9, 5), trim)
    buttons(c, (-4, 4), (16, 11))


def blacksmith(c, col, trim):
    shirt(c, SLATE)
    c.plate([(-5.4, 23), (5.4, 23), (7.4, 15), (7.4, 2), (-7.4, 2), (-7.4, 15)], HIDE, bevel=1.4)
    for s in (-1, 1):
        c.limb([(s * 4.6, 22, 1), (s * 4.6, 28, 1)], HIDE)
    belt(c, EMBER)


def chef(c, col, trim):
    shirt(c, WHITE)
    c.carve([(0, 4), (0, 22)], 1)
    buttons(c, (-4, 4), (17, 12, 7), SLATE)
    scarf(c, trim)


def artisan(c, col, trim):
    """A half apron, a tape round the neck."""
    shirt(c, col)
    c.plate([(-8, 14), (8, 14), (8.6, 2), (-8.6, 2)], HIDE, bevel=1.4)
    c.plate(box(-5, 4, 5, 10), HIDE, bevel=1, lift=1)
    for s in (-1, 1):
        c.limb([(s * 4.4, 28.4, 1.3), (s * 5, 16 if s > 0 else 19, 1.3)], GOLD)


def fletcher(c, col, trim):
    """A quiver's strap under a green hood."""
    shirt(c, col)
    c.limb([(8, 24, 1.8), (-8, 8, 1.8)], HIDE)
    c.plate(box(-3, 13, 3, 19), GOLD, bevel=1)
    hood(c, col)


def scribe(c, col, trim):
    robe(c, col)
    stole(c, trim)


def farmer(c, col, trim):
    """Dungarees over a straw-coloured shirt."""
    shirt(c, trim)
    c.plate([(-6, 21), (6, 21), (6.4, 14), (9.4, 13), (9.4, 2), (-9.4, 2), (-9.4, 13), (-6.4, 14)], col, bevel=1.5)
    for s in (-1, 1):
        c.limb([(s * 4.8, 20, 1.3), (s * 5.4, 28, 1.3)], col)
    c.plate(box(-3, 13, 3, 18), col, bevel=.8, lift=1)
    buttons(c, (-4.8, 4.8), (20,))


def explorer(c, col, trim):
    """An open coat, a scarf, a wide belt."""
    shirt(c, CREAM)
    for s in (-1, 1):
        c.plate([(s * 6, 28), (s * 10, 27), (s * 15, 17), (s * 9, 13)], col, bevel=1.8)
        c.plate([(s * 3.4, 29), (s * 9, 28), (s * 9.6, 2), (s * 3, 2), (s * 2.4, 17)], col, bevel=1.5)
    belt(c, WOOD)
    scarf(c, RED)


def acolyte(c, col, trim):
    robe(c, col)
    stole(c, trim)
    hood(c, col)


def herbalist(c, col, trim):
    """A pale apron, a leaf on it."""
    robe(c, col)
    c.plate([(-5, 23), (5, 23), (6.6, 14), (8, 2), (-8, 2), (-6.6, 14)], trim, bevel=1.4)
    c.plate([(-4, 6), (-4, 12), (0, 17), (4, 18), (4, 12), (1, 7)], LEAF, bevel=1.3)


def herdsman(c, col, trim):
    """A hide waistcoat over wool."""
    shirt(c, WHITE)
    for s in (-1, 1):
        c.plate([(s * 3, 29), (s * 9, 28), (s * 9.4, 3), (s * 1.4, 3), (s * 2, 17)], col, bevel=1.5)
    scarf(c, trim)


def carpenter(c, col, trim):
    """Straps and a tool belt, a pencil in its pocket."""
    shirt(c, col)
    straps(c, HIDE)
    c.limb([(6, 9, 1.1), (6, 17, 1.1)], GOLD)
    flat(c, box(-9, 12, 9, 15), WOOD, 1)
    for x in (-5.6, 5.6):
        c.plate(box(x - 3, 6, x + 3, 12), HIDE, bevel=1.1)
    c.plate(box(-2, 11, 2, 16), GOLD, bevel=.8)


def arcanist(c, col, trim):
    """A robe with a star."""
    robe(c, col)
    flat(c, [(-11, 5), (11, 5), (12, 2), (-12, 2)], GOLD)
    c.plate([(0, 24), (2, 18.6), (7.4, 18), (3.2, 14.6), (4.8, 9), (0, 12), (-4.8, 9), (-3.2, 14.6), (-7.4, 18), (-2, 18.6)], GOLD, bevel=1.2)


CLOTHES = {"woodcutting": lumberjack, "mining": prospector, "fishing": angler, "foraging": forager, "hunter": trapper, "thieving": rogue, "sailing": sailor,
           "smithing": blacksmith, "cooking": chef, "crafting": artisan, "fletching": fletcher, "inscription": scribe, "farming": farmer, "cartography": explorer,
           "devotion": acolyte, "herblore": herbalist, "husbandry": herdsman, "construction": carpenter, "arcana": arcanist}
GLOVE_COLOUR = {"smithing": HIDE, "cooking": WHITE}  # where the trade's own colour doesn't read


def _tool(draw, metal):
    return plain(lambda c: draw(c, METAL[metal]))


def _outfit(skill):
    col, trim, _ = OUTFITS[skill]
    return plain(lambda c: CLOTHES[skill](c, tones(col), tones(trim)))


def _gloves(skill):
    col, trim, _ = SKILL_GLOVES[skill]
    return plain(mitt(GLOVE_COLOUR.get(skill) or tones(col), EMBER if skill == "smithing" else tones(trim)))


GOODS = {
    **{"%s_tool_%s" % (s, m): ("Upgrades", _tool(f, m)) for s, f in TOOLS.items() for m in METAL},
    **{"spyglass_" + m: ("Items", _tool(spyglass, m)) for m in METAL},  # a held tool, worn in its weapon slot
    **{k: ("Upgrades", plain(f)) for k, f in dict(
        knowhow=encyclopedia, treatise=treatise, thrift=thrift, surplus=surplus, abundance=abundance, signal_flags=signal_flags, drafting_table=drafting_table,
        fixative_ink=fixative_ink, worker2=worker2, worker3=worker3, worker4=worker4, worker5=worker5, foreman=foreman, drill=drill).items()},
    **{"outfit_" + s: ("Items", _outfit(s)) for s in CLOTHES},
    **{"gloves_" + s: ("Items", _gloves(s)) for s in SKILL_GLOVES},
}
