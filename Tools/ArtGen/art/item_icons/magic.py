"""Inscription's glyphs, Devotion's relics and the wish orbs in the icon standard (CONTENT_RULES.md "Item and gear icons"). A glyph is a slab
in its element's colour with one big sign cut in it. Id -> icon."""
import math

from ..beasts.clay import ramp
from ..plain import CREAM, EMBER, GOLD, INK, RED, WHITE, WOOD, flat, oval, plain
from .food import BARK
from .kit import TEAL, star

# ---------------- Glyphs ----------------

AIRY = ramp("#2c4468", "#5078a8", "#84b0dc", "#bcdcf8", "#f0faff")
WATERY = ramp("#0c2058", "#1c4498", "#2c70d8", "#6ca8fc", "#d0e8ff")
EARTHY = ramp("#1c3410", "#386020", "#5c9034", "#98c45c", "#dcf4a4")
FIERY = ramp("#581404", "#a83008", "#ec5c18", "#fc9c4c", "#ffe0a0")
DUSTY = ramp("#2c2038", "#584468", "#84709c", "#b4a0cc", "#e8dcf8")
MUDDY = ramp("#24140c", "#503018", "#805030", "#b48458", "#e8c8a0")
STORMY = ramp("#0c1434", "#1c2c64", "#304898", "#6080d0", "#b4c8ff")
SMOKY = ramp("#1c1c24", "#3c3c48", "#606070", "#9090a0", "#d8d8e4")
STEAMY = ramp("#34586c", "#6494a8", "#a0ccdc", "#d8f0f8", "#ffffff")
MAGMA = ramp("#1c0c10", "#40181c", "#6c2824", "#a04838", "#e08c68")
VOIDY = ramp("#140828", "#341458", "#5c2898", "#9458dc", "#d8b0ff")
SOULY = ramp("#581038", "#a02c64", "#e85c98", "#fc9cc4", "#ffe4f0")
LEMON = ramp("#7c5c08", "#ccac18", "#fce844", "#fcf490", "#ffffe0")


def slab(col, sign):
    """A thick square slab, its corners knocked off, one chip out of its edge."""
    def draw(c):
        c.plate([(-10.4, 2), (10.4, 2), (14, 5), (14, 20), (-14, 20), (-14, 5)], col, bevel=1, lift=-1)
        c.plate([(-14, 9), (-10.4, 5.4), (10.4, 5.4), (14, 9), (14, 19.4), (12.4, 21), (14, 22.6), (14, 26.4), (10.4, 30), (-10.4, 30), (-14, 26.4)], col, bevel=1.4)
        c.plate([(-11, 10.4), (-9, 8.4), (9, 8.4), (11, 10.4), (11, 25), (9, 27), (-9, 27), (-11, 25)], col, bevel=0, lift=-1)
        c.body(0, 1.8)
        sign(c)
        c.body()
    return plain(draw)


def air(c):
    """A gust curling over."""
    c.curve([(-8.4, 18.6, 1.3), (2, 18.6, 1.4), (6.4, 21, 1.4), (4, 24.4, 1.4), (.6, 22.6, 1.3)], WHITE, edge=1)
    c.curve([(-8.4, 13.4, 1.3), (3, 13.4, 1.4), (7.6, 11, 1.4), (5.2, 7.6, 1.4), (1.8, 9.2, 1.3)], WHITE, edge=1)


def water(c):
    c.plate([(0, 26), (4, 19.4), (6.4, 14.4), (6, 10.4), (3, 7.6), (0, 6.8), (-3, 7.6), (-6, 10.4), (-6.4, 14.4), (-4, 19.4)], AIRY, bevel=2.2, lift=1)


def earth(c):
    """Two hills."""
    c.plate([(-1, 7.6), (9.6, 7.6), (4.6, 18)], CREAM, bevel=.6, lift=-1)
    c.plate([(-9.4, 7.6), (4.6, 7.6), (-2.4, 23.4)], CREAM, bevel=.6)


def fire(c):
    c.plate([(1, 26.4), (3.4, 21), (6.6, 17.4), (7.4, 12.4), (5, 8), (0, 6.6), (-5, 8), (-7.4, 12.4), (-6, 17), (-3.6, 15.4), (-3, 21)], LEMON, bevel=1.2)
    c.plate([(.4, 16.4), (3.2, 11.6), (2, 8), (-2, 8), (-3.2, 11.6)], FIERY, bevel=1, edge=0)


def dust(c):
    """Grains, big and small."""
    for x, y, q in ((-5, 20.6, 2.8), (4.4, 21.6, 2), (.6, 14.4, 3), (7, 12.6, 1.8), (-6.4, 10, 2.2), (3, 8, 1.9)):
        c.plate([(x - q, y), (x, y - q), (x + q, y), (x, y + q)], WHITE, bevel=.7, lift=-1)


def mud(c):
    """It drips."""
    c.plate([(-8.6, 24), (8.6, 24), (8.6, 14), (6.8, 12), (5, 14), (4.6, 17.4), (2.4, 17.4), (2, 9.4), (0, 7), (-2, 9.4), (-2.4, 16), (-4.6, 16), (-5, 12.6), (-6.8, 10.6), (-8.6, 12.6)],
            MUDDY, bevel=1.2, lift=1)


def storm(c):
    c.plate([(2, 26.4), (-7, 15), (-1.6, 15), (-3.6, 6.4), (7, 18.4), (1.4, 18.4), (6.4, 26.4)], LEMON, bevel=.8)


def smoke(c):
    """A plume, wider as it goes up."""
    for x, y, q in ((1, 8, 2.4), (-1.6, 12, 3.4), (3.4, 14.6, 3.6), (-4.6, 18.6, 4.2), (4.6, 20.6, 4), (-.4, 21.6, 4)):
        c.ball(x, y, q, q, STEAMY, lift=0)


def steam(c):
    for x in (-6, 0, 6):
        c.curve([(x - 1, 7.4, 1.3), (x + 1.4, 12, 1.4), (x - 1.4, 18.4, 1.4), (x + 1, 24.6, 1.2)], WHITE, edge=1)


def magma(c):
    """A mountain of fire."""
    c.plate([(-9.4, 7), (9.4, 7), (3.6, 19), (-3.6, 19)], SMOKY, bevel=1.6, lift=0)
    c.plate([(-3.8, 19.6), (-2, 25.6), (0, 22.6), (2, 25.6), (3.8, 19.6), (2.6, 14), (1.4, 10), (0, 15), (-1.8, 12.4)], FIERY, bevel=1, lift=1)


def void(c):
    """A hole, and what falls into it."""
    c.ball(0, 16, 9, 9, VOIDY, lift=2)
    c.ball(0, 16, 6.4, 6.4, INK, edge=0)
    c.curve([(-8.4, 16, .9), (-4, 20.4, 1), (2, 19.4, 1), (3, 15.4, .9), (0, 14, .9)], VOIDY, edge=0, lift=2)


def soul(c):
    """A soul's bead: a round head and a curling tail."""
    c.curve([(-1.4, 12, 5), (4, 15.4, 4.2), (4.4, 21, 3), (-.4, 24.6, 1.4)], WHITE)
    c.ball(-1.4, 12.2, 5.8, 5.6, WHITE, edge=0)
    c.ball(-1.6, 12.4, 2.1, 2.1, SOULY, lift=-1)


def training(c):
    """Chalk on cheap bark."""
    for i in range(20):
        a, b = math.tau * i / 20, math.tau * (i + 1) / 20
        c.limb([(math.cos(a) * 7.4, 16 + math.sin(a) * 7.4, 1.1), (math.cos(b) * 7.4, 16 + math.sin(b) * 7.4, 1.1)], WHITE, edge=0)
    c.limb([(0, 8, 1), (0, 24, 1)], WHITE, edge=0)
    c.limb([(-8, 16, 1), (8, 16, 1)], WHITE, edge=0)


SLABS = {air: AIRY, water: WATERY, earth: EARTHY, fire: FIERY, dust: DUSTY, mud: CREAM, storm: STORMY, smoke: SMOKY, steam: STEAMY, magma: MAGMA, void: VOIDY, soul: SOULY,
         training: BARK}
GLYPHS = {"glyph_" + f.__name__: slab(col, f) for f, col in SLABS.items()}
BLANKS = {f.__name__: slab(col, lambda c: None) for f, col in SLABS.items()}  # before the sign is cut: Inscription's altar writes it (scribe_altar.py)

# ---------------- Relics ----------------

CORAL = ramp("#6c1c2c", "#b83c4c", "#f4747c", "#ffacac", "#ffe4dc")
IRONY = ramp("#1c2028", "#40464f", "#6c7480", "#a0a8b4", "#d8dee6")
LACE = ramp("#1c1430", "#40305c", "#6c5890", "#a08cc8", "#dcd0f8")
OLDBONE = ramp("#54442c", "#a08c60", "#e4d4a4", "#fcf4d4", "#ffffff")


def sun_disc(c):
    for i in range(8):
        a = math.tau * i / 8
        c.plate([(math.cos(a - .34) * 9, 16 + math.sin(a - .34) * 9), (math.cos(a) * 14.4, 16 + math.sin(a) * 14.4), (math.cos(a + .34) * 9, 16 + math.sin(a + .34) * 9)], EMBER, bevel=1)
    c.ball(0, 16, 10.4, 10.4, GOLD, edge=1)
    c.ball(0, 16, 7.2, 7.2, GOLD, lift=-1)
    c.ball(0, 16, 4.8, 4.8, RED, lift=1)


def gilded_coin(c):
    """Thick, seen a little from the side; the merchants' scales."""
    c.ball(1.6, 15.4, 12.4, 13.4, GOLD, lift=-1)
    c.ball(-1.4, 16.4, 12.6, 13.4, GOLD)
    c.ball(-1.4, 16.4, 10, 10.8, GOLD, edge=0, lift=0)
    d = lambda x: x - 1.4
    c.limb([(d(0), 9.4, 1.1), (d(0), 23, 1.1)], WOOD, edge=0)
    c.limb([(d(-3.4), 9, 1.1), (d(3.4), 9, 1.1)], WOOD, edge=0)
    c.limb([(d(-6), 21.4, 1), (d(6), 21.4, 1)], WOOD, edge=0)
    for s in (-1, 1):
        flat(c, [(d(s * 6 - 3), 16.4), (d(s * 6 + 3), 16.4), (d(s * 6 + 1.6), 13.8), (d(s * 6 - 1.6), 13.8)], WOOD, 2)
        c.limb([(d(s * 6), 21, .6), (d(s * 6), 16, .6)], WOOD, edge=0)


def drowned_crown(c):
    """Coral, grown into a crown; pearls and sea glass on it."""
    for x, h in ((-9.6, 0), (9.6, 0), (0, 3)):
        c.limb([(x, 8, 2.4), (x, 17 + h, 2.3)], CORAL)
        for q in (-1, 1):
            c.limb([(x, 16 + h, 2), (x + 3 * q, 20 + h, 1.8), (x + 2.8 * q, 24.6 + h, 1.7)], CORAL)
    c.plate([(-12.4, 3), (12.4, 3), (13.4, 11.4), (-13.4, 11.4)], CORAL, bevel=2.2)
    for x in (-8.6, 8.6):
        c.ball(x, 7.2, 2.4, 2.4, WHITE)
    c.ball(0, 7.2, 3.4, 3.2, TEAL, lift=1)


def anvil_heart(c):
    """Iron, split by the heat inside."""
    c.plate([(0, 2.4), (-9, 10), (-13.6, 17), (-13.2, 23), (-9.4, 27.6), (-4.4, 28), (0, 24.6), (4.4, 28), (9.4, 27.6), (13.2, 23), (13.6, 17), (9, 10)], IRONY, bevel=3.6)
    c.plate([(1.4, 24), (-3.4, 18), (0, 15.6), (-4, 8.6), (3.4, 15.6), (.4, 18), (4, 22)], FIERY, bevel=.8, lift=1)


def loaded_die(c):
    """On its corner, three faces showing."""
    top, left, right = [(0, 30), (13, 23.4), (0, 16.8), (-13, 23.4)], [(-13, 23.4), (0, 16.8), (0, 2), (-13, 8.6)], [(13, 23.4), (0, 16.8), (0, 2), (13, 8.6)]
    flat(c, top, OLDBONE, 3)
    flat(c, left, OLDBONE, 2)
    flat(c, right, OLDBONE, 1)
    oval(c, 0, 23.4, 3.4, 1.9, RED, 2)
    for x, y in ((-9.6, 18), (-3.4, 14.4), (-9.6, 10.4), (-3.4, 7)):
        c.limb([(x, y - .5, 1.5), (x, y + .5, 1.5)], INK, edge=0)
    for x, y in ((9.6, 17.4), (6.5, 12.6), (3.4, 7.4)):
        c.limb([(x, y - .5, 1.5), (x, y + .5, 1.5)], INK, edge=0)


def red_standard(c):
    """The war banner off its pole, its hem in rags."""
    c.limb([(-12.6, 27, 1.5), (12.6, 27, 1.5)], WOOD)
    for x in (-13, 13):
        c.ball(x, 27, 2.1, 2.1, GOLD)
    c.plate([(-10, 27), (10, 27), (10.4, 6), (7.4, 9.6), (5.6, 3), (2.4, 8.4), (0, 2), (-3, 8), (-5.6, 4), (-7.6, 9), (-10.4, 5)], RED, bevel=1.6)
    c.limb([(-9.8, 24.4, 1.1), (9.8, 24.4, 1.1)], GOLD, edge=0)
    flat(c, [(0, 21.6), (4.6, 16.4), (0, 11.2), (-4.6, 16.4)], GOLD, 2)
    flat(c, [(0, 18.8), (2.2, 16.4), (0, 14), (-2.2, 16.4)], RED, 1)


def widow_veil(c):
    """Black netting off a widow's hat, a red rose on it."""
    net = [(-9.6, 21), (9.6, 21), (12.4, 14), (13.6, 6), (9, 3), (0, 2), (-9, 3), (-13.6, 6), (-12.4, 14)]
    c.plate(net, LACE, bevel=2, lift=-1)
    for k in range(-3, 4):
        for q in (-1, 1):
            x0, x1 = k * 6.4, k * 6.4 + q * 18
            n = [(x0 + (x1 - x0) * i / 24, 21 - 18.4 * i / 24) for i in range(25)]
            n = [(x, y) for x, y in n if abs(x) < 8.6 + (21 - y) * .28]
            if len(n) > 2:
                c.limb([n[0] + (.75,), n[-1] + (.75,)], LACE, edge=0, lift=1)
    c.curve([(-13, 5.4, 1.1), (-8, 3, 1.1), (0, 2.4, 1.1), (8, 3, 1.1), (13, 5.4, 1.1)], LACE, edge=0, lift=1)
    c.plate([(-10, 20.4), (10, 20.4), (9, 28), (-9, 28)], LACE, bevel=2, lift=-1)
    c.ball(0, 27.6, 9, 2.2, LACE)
    c.ball(0, 20.8, 13.4, 2.4, LACE)
    c.limb([(-9, 22.8, 1.1), (9, 22.8, 1.1)], IRONY, lift=1)
    c.ball(6, 25, 4.3, 4, RED)
    c.ball(5.6, 25.4, 1.9, 1.8, RED, lift=1)


RELICS = {"relic_" + f.__name__: plain(f) for f in (sun_disc, gilded_coin, drowned_crown, anvil_heart, loaded_die, red_standard, widow_veil)}

# ---------------- Wish orbs ----------------

GLASSRED = ramp("#5c0808", "#a81410", "#e8301c", "#ff7050", "#ffd0b0")
STARS = {1: ((0, 0),), 2: ((-4.8, 0), (4.8, 0)), 3: ((0, 4), (-4.4, -3), (4.4, -3)), 4: ((-4, 4), (4, 4), (-4, -4), (4, -4)),
         5: ((0, 0), (-5.4, 5), (5.4, 5), (-5.4, -5), (5.4, -5)), 6: ((-4, 6.4), (4, 6.4), (-7, 0), (7, 0), (-4, -6.4), (4, -6.4)),
         7: ((0, 0), (-4, 6.4), (4, 6.4), (-7.6, 0), (7.6, 0), (-4, -6.4), (4, -6.4))}


def orb(n):
    def draw(c):
        c.ball(0, 16, 13.8, 13.8, GLASSRED)
        c.limb([(-8.6, 21.4, 1.5), (-6, 24.6, 1.5)], WHITE, edge=0)
        for x, y in STARS[n]:
            star(c, x + .3, 15 + y, {1: 7, 2: 4.6, 3: 4.4, 4: 3.8}.get(n, 3.2), LEMON, points=5 if n < 4 else 4, inner=.5)
    return plain(draw)


ORBS = {"wish_orb_%d" % n: orb(n) for n in STARS}

ICONS = dict(GLYPHS, **RELICS, **ORBS)
