"""Herblore's potions, Arcana's philters and Devotion's incense in the icon standard (CONTENT_RULES.md "Item and gear icons"). A potion's
stopper is what it is brewed from; combat ones are round flasks, skilling ones square bottles. Id -> icon."""
import math

import gamekit  # noqa: F401
from art.beasts.clay import ramp
from art.item_icons.farm import BLOOM, MINT, YOLK, leaf
from art.item_icons.food import BARK, BUTTER, CAPGLOW, GRAPE, HERBGREY, HOTRED, LILAC, MOONY, NETTLE, ORANGE, ROASTED, ROSY
from art.item_icons.kit import star
from art.plain import CREAM, GLASS, GOLD, SACK, WHITE, box, flat, oval, plain

ASHEN = ramp("#1c1c24", "#4c4c58", "#84848f", "#b4b4c0", "#e4e4ec")
COAL = ramp("#0c0a10", "#221e28", "#3c3644", "#605868", "#948c9c")
BROWN = ramp("#341a0c", "#643818", "#9c6430", "#cc9454", "#f0c890")
TAN = ramp("#4c2818", "#8c5434", "#c48458", "#e8b48c", "#fce0c4")
AQUA = ramp("#0c3c5c", "#1c7ca8", "#48bce4", "#98e4fc", "#e4faff")
SILVERY = ramp("#3c4c74", "#7890bc", "#b8d0f4", "#e0eeff", "#ffffff")
SUNNY = ramp("#7c3c04", "#cc7c10", "#f8b428", "#ffd868", "#fff4bc")
FURY = ramp("#6c1c04", "#c04c0c", "#f8841c", "#ffb858", "#ffe8b0")
LEMON = ramp("#7c6c10", "#ccb824", "#f8ec50", "#fcf8a0", "#ffffe0")


# ---------------- Potions ----------------

def flask(brew, top):
    """A round flask, near full."""
    def draw(c):
        c.limb([(0, 17, 3.6), (0, 21, 3.4)], GLASS)
        c.ball(0, 11.4, 12, 9.9, GLASS)
        c.ball(0, 10.6, 10.2, 8.2, brew, edge=0, clip=c._mid(c.Y) < 15.4)
        c.limb([(-3, 21.2, 1.5), (3, 21.2, 1.5)], GLASS, lift=1)
        top(c)
    return plain(draw)


def bottle(brew, top):
    """A square bottle, near full."""
    def draw(c):
        c.limb([(0, 17, 3.6), (0, 21, 3.4)], GLASS)
        c.plate([(-9.6, 3.4), (-8.4, 2), (8.4, 2), (9.6, 3.4), (9.6, 14.6), (5.4, 19), (-5.4, 19), (-9.6, 14.6)], GLASS, bevel=2)
        c.plate([(-7.8, 4), (7.8, 4), (7.8, 14.6), (-7.8, 14.6)], brew, bevel=2.2, edge=0)
        c.limb([(-3, 21.2, 1.5), (3, 21.2, 1.5)], GLASS, lift=1)
        top(c)
    return plain(draw)


def cork(c, h=25.6):
    c.plate(box(-2.8, 21.8, 2.8, h), BARK, bevel=.8)


def leaves(col, tips, r=2.8, mid=True):
    """Leaves tied round the neck."""
    def top(c):
        cork(c)
        for x, y in tips:
            leaf(c, (x > 0) - (x < 0), 20.4, x, y, r, col)
        c.limb([(-3.2, 19.6, 1.3), (3.2, 19.6, 1.3)], SACK)
    return top


def berries(c):
    cork(c, 24)
    leaf(c, 1, 22, 10, 28, 2.8, NETTLE)
    for x, y in ((-6.4, 22.6), (-1, 23.4), (-3.6, 27)):
        c.ball(x, y, 3.2, 3.2, GRAPE)


def barkroll(c):
    """A curl of bark for a stopper."""
    c.plate([(-4.4, 21.6), (4.4, 21.6), (5, 29), (-5, 29)], BROWN, bevel=1.8)
    c.ball(0, 28.6, 5, 2, TAN)
    oval(c, 0, 28.5, 2.6, .9, BROWN, 0)


def toad(cap, stem=CREAM, spots=()):
    """A mushroom pushed in where the cork goes."""
    def top(c):
        c.limb([(0, 21, 2.6), (0, 24, 2.4)], stem)
        c.ball(0, 22.4, 8.4, 7.4, cap, clip=c._mid(c.Y) > 22)
        for x, y, r in spots:
            oval(c, x, y, r, r, cap, 4)
    return top


def charcoal(c):
    c.plate([(-4.6, 21.8), (4, 21.8), (5.4, 25.4), (2.4, 29.6), (-2.6, 28.6), (-5.6, 25.6)], COAL, bevel=1.6)
    flat(c, [(-2.4, 23), (0, 25.4), (-1, 27.6), (1.6, 25.4), (.4, 23)], ORANGE, 2)


def thyme(c):
    cork(c, 24)
    for x, y in ((-7.6, 27.4), (7.6, 27.4), (0, 28.4)):
        c.limb([(x * .2, 20.4, .9), (x, y, .9)], NETTLE)
        c.ball(x, y, 2.4, 2.1, ROSY)
        if x:
            c.ball(x * .55, 24.6 + (x > 0) * 0, 1.9, 1.5, NETTLE)
    c.limb([(-3.2, 19.6, 1.3), (3.2, 19.6, 1.3)], SACK)


def lavender(c):
    for x, y in ((-7.4, 23), (7.4, 23), (0, 24.4)):
        c.limb([(x * .2, 20.4, 1), (x, y, .9)], NETTLE)
        for i in range(3):
            c.ball(x * (1 + i * .06), y + i * 2.1, 2.6 - i * .45, 1.6, LILAC)
    c.limb([(-3.2, 19.6, 1.3), (3.2, 19.6, 1.3)], SACK)


def crescent(c, x, y, r, turn, thin=.78):
    """A young moon, its horns turned `turn` degrees up from the right."""
    k = math.radians(turn)
    pt = lambda a, q, d: (x + math.cos(k) * d + math.cos(k + math.radians(a)) * q, y + math.sin(k) * d + math.sin(k + math.radians(a)) * q)
    c.plate([pt(a, r, 0) for a in range(48, 313, 12)] + [pt(a, r * thin, r * .44) for a in range(290, 69, -10)], WHITE if r < 9 else SILVERY, bevel=.8 if r < 9 else 2)


def moonstop(c):
    cork(c, 24)
    crescent(c, 0, 26.4, 7, 90)


def sunslice(c):
    cork(c, 23)
    c.ball(0, 24, 6.4, 6, ORANGE)
    oval(c, 0, 24, 4.8, 4.4, BUTTER, 3)
    flat(c, box(-.5, 19.6, .5, 28.4), ORANGE, 2)
    flat(c, box(-4.8, 23.5, 4.8, 24.5), ORANGE, 2)


def starslice(c):
    cork(c, 23)
    star(c, 0, 24, 7, YOLK, points=5, inner=.54)
    star(c, 0, 24, 3.8, BUTTER, points=5, inner=.54, lift=1)


def blossom(c):
    for s in (-1, 1):
        leaf(c, 0, 20.4, 9 * s, 20.8, 2.2, NETTLE)
    for i in range(5):
        a = math.pi / 2 - math.tau * i / 5
        leaf(c, math.cos(a), 24 + math.sin(a), math.cos(a) * 7.6, 24 + math.sin(a) * 6.6, 2.9, BLOOM)
    c.ball(0, 24, 2.2, 2.2, GOLD)


SIDES = ((-10.4, 25), (10.4, 25))
POTIONS = {
    "nettle_draught": flask(NETTLE, leaves(NETTLE, SIDES + ((0, 30),), 2.9)), "ashen_draught": bottle(ASHEN, charcoal), "berry_brawn": flask(HOTRED, berries),
    "barkskin_tonic": flask(BROWN, barkroll), "sage_focus": bottle(HERBGREY, leaves(HERBGREY, ((-9.4, 23), (9.4, 23), (-5, 29), (5, 29)), 2.5)),
    "mint_mending": flask(MINT, leaves(MINT, SIDES, 3.6)), "mushroom_might": flask(TAN, toad(ROASTED, CREAM, ((-4, 25, 1.4), (1.6, 27.4, 1.5)))),
    "thyme_haste": bottle(AQUA, thyme), "lavender_focus": flask(LILAC, lavender), "moonleaf_fortune": bottle(SILVERY, moonstop),
    "sunfruit_vigor": bottle(SUNNY, sunslice), "glowcap_fury": flask(FURY, toad(CAPGLOW, MOONY, ((-4, 25, 1.4), (1.6, 27.4, 1.5)))),
    "starfruit_swiftness": bottle(LEMON, starslice), "starbloom_elixir": flask(SUNNY, blossom),
}


def vial(c):
    """Clear and empty: a tube with a round end, and its cork."""
    c.limb([(0, 7.4, 5.4), (0, 21, 5.4)], GLASS)
    c.limb([(0, 7.4, 3.6), (0, 20.6, 3.6)], GLASS, edge=0, lift=1)
    c.limb([(-2.6, 9, .9), (-2.6, 17, .9)], WHITE, edge=0, lift=1)
    c.limb([(-5.4, 23, 1.7), (5.4, 23, 1.7)], GLASS, lift=1)
    c.plate(box(-4, 24.4, 4, 29.8), BARK, bevel=1)


# ---------------- Philters ----------------

STORMY = ramp("#0c1848", "#203c98", "#3c6ce0", "#84b0ff", "#d8e8ff")
MISTY = ramp("#34485c", "#688498", "#a4c0d0", "#d8e8f0", "#ffffff")
MIRROR = ramp("#3c2468", "#7450b0", "#b48ce8", "#dcc4fc", "#ffffff")
VOID = ramp("#08040f", "#1c0c34", "#38185c", "#6030a0", "#a868f0")
STARRY = ramp("#0c3c48", "#1c7c88", "#38c0c0", "#94f0e4", "#ecfffc")


def decanter(brew, body, sign, foot=7):
    """Cut glass on a gold foot, a jewel for a stopper. body: its outline, from the foot (y 5) to the neck (y 19)."""
    def draw(c):
        c.plate([(-foot, 2), (foot, 2), (foot - 1.6, 4.6), (-foot + 1.6, 4.6)], GOLD, bevel=1)
        body(c, brew)
        c.limb([(0, 18, 2.8), (0, 22, 2.6)], brew, lift=1)
        c.limb([(-3.6, 22, 1.5), (3.6, 22, 1.5)], GOLD)
        c.plate([(-3, 23.4), (3, 23.4), (4.4, 26.4), (0, 30), (-4.4, 26.4)], brew, bevel=1.2, lift=1)
        sign(c)
    return plain(draw)


def cut(pts, bevel=2.6):
    return lambda c, brew: c.plate(pts, brew, bevel=bevel)


def bolt(c):
    flat(c, [(2.6, 18), (-5, 10.6), (-.8, 10.6), (-3, 5), (5, 12.6), (.8, 12.6)], BUTTER, 3)


def cloud(c, brew):
    for x, y, r in ((-7, 9.6, 5.4), (7, 9.6, 5.4), (0, 9.4, 6), (-3.4, 14.4, 5), (4, 14, 4.6)):
        c.ball(x, y, r, r, brew)
    c.ball(0, 10.4, 9, 4.6, brew, edge=0)


def wisps(c):
    for y, a, b in ((13.4, -5, 3), (9, -3, 6)):
        c.curve([(a, y, 1), ((a + b) / 2, y + 1.4, 1.1), (b, y - .4, 1)], WHITE, edge=0, lift=1)


def disc(c, brew):
    c.ball(0, 12, 10.6, 9.4, GOLD)
    c.ball(0, 12, 8.6, 7.4, brew, edge=1)


def shine(c):
    flat(c, [(-5, 9), (1.6, 18), (5, 16.4), (-2, 6.6)], MIRROR, 4)
    flat(c, [(0, 6), (6, 14), (7, 12.6), (2, 5.8)], MIRROR, 4)


def amphora(c, brew):
    for s in (-1, 1):
        c.curve([(3 * s, 19, 1.4), (10 * s, 20, 1.5), (12 * s, 14, 1.5), (8.4 * s, 11, 1.4)], GOLD)
    c.plate([(-4, 4.4), (4, 4.4), (8, 9), (9, 13.6), (6, 18), (2.6, 19.6), (-2.6, 19.6), (-6, 18), (-9, 13.6), (-8, 9)], brew, bevel=2.8)


def pennies(c):
    c.ball(0, 12, 4.8, 4.8, BUTTER)
    flat(c, box(-1.1, 9.4, 1.1, 14.6), GOLD, 1)


def orb(c, brew):
    c.ball(0, 12, 11.4, 9.4, brew)


def eye(c):
    c.plate([(-8.6, 12), (-4, 16), (0, 17), (4, 16), (8.6, 12), (4, 8), (0, 7), (-4, 8)], VOID, bevel=1.4, lift=2)
    c.ball(0, 12, 4.4, 4.6, LEMON, lift=1)
    flat(c, [(0, 16.4), (1.5, 12), (0, 7.6), (-1.5, 12)], VOID, 0)


def starry(c, brew):
    star(c, 0, 12.4, 13.6, brew, points=5, inner=.56)


def twinkle(c):
    star(c, 0, 12, 5.6, WHITE, points=5, inner=.5)


PHILTERS = {
    "storm_philter": decanter(STORMY, cut([(-4, 4.4), (4, 4.4), (12, 11), (6, 19), (-6, 19), (-12, 11)]), bolt),
    "mist_philter": decanter(MISTY, cloud, wisps), "mirror_philter": decanter(MIRROR, disc, shine),
    "midas_philter": decanter(SUNNY, amphora, pennies, 5.6), "void_philter": decanter(VOID, orb, eye), "star_philter": decanter(STARRY, starry, twinkle),
}

# ---------------- Incense ----------------

BRASSY = ramp("#48240c", "#945018", "#d08830", "#f4c060", "#ffeab0")
CLAY = ramp("#4c1c10", "#8c4024", "#c86c40", "#ec9c6c", "#ffd0a8")


def lit(c, x, y, r=1.8):
    """Its burning end."""
    c.ball(x, y, r, r, HOTRED, lift=1)


def dish(what):
    """The brass bowl it burns in."""
    def draw(c):
        what(c)
        c.plate([(-6, 2), (6, 2), (5, 4.4), (-5, 4.4)], BRASSY, bevel=.8, lift=-1)
        c.plate([(-13, 10), (13, 10), (10, 5.4), (5, 3.6), (-5, 3.6), (-10, 5.4)], BRASSY, bevel=1.8)
        c.limb([(-12.6, 10, 1.4), (12.6, 10, 1.4)], BRASSY, lift=1)
    return plain(draw)


def cone(c):
    c.plate([(-8.4, 9), (8.4, 9), (1.8, 27), (-1.8, 27)], ASHEN, bevel=3)
    lit(c, 0, 26.8, 2.4)


def smudge(c):
    """Sage rolled tight and bound."""
    c.plate([(-6, 9), (6, 9), (6.6, 22), (3.4, 27), (-3.4, 27), (-6.6, 22)], HERBGREY, bevel=2.6)
    for y in (12.4, 17.4, 22.4):
        c.limb([(-6, y - 1, 1), (6, y + 1, 1)], SACK)
    c.plate([(-3.6, 25.6), (3.6, 25.6), (2, 29), (-2, 29)], HOTRED, bevel=1, lift=1)


def sticks(c):
    for x, X, y in ((-3.6, -9.6, 25), (3.6, 9.6, 25), (0, 0, 28)):
        c.limb([(x, 9, 1), (X, y, 1)], BARK)
        c.limb([(x + (X - x) * .4, 9 + (y - 9) * .4, 1.8), (X, y, 1.8)], NETTLE)
        lit(c, X, y + .6, 1.7)


def wand(c):
    """Lavender heads bound in a sheaf."""
    for x, X in ((-3, -8.6), (3, 8.6), (0, 0)):
        c.limb([(x, 8, 1.2), (x * 1.2, 16, 1.2)], NETTLE)
        for i in range(4):
            q = i / 3
            c.ball(x * 1.2 + (X - x * 1.2) * (.3 + q * .7), 17 + i * 3 + (not x) * 1.4, 3.4 - i * .5, 2.2, LILAC)
    c.limb([(-3.8, 14, 1.4), (3.8, 14, 1.4)], SACK)
    for X, y in ((-8.8, 27.4), (8.8, 27.4), (0, 29)):
        lit(c, X, y, 1.5)


def moonlet(c):
    crescent(c, 0, 18.6, 11, 30, .7)
    lit(c, 0, 29, 1.9)


def capcone(c):
    c.limb([(0, 9, 3), (0, 17, 2.6)], MOONY)
    c.plate([(-9.6, 14.4), (-8, 21), (-3, 26.6), (3, 26.6), (8, 21), (9.6, 14.4), (0, 12.6)], CAPGLOW, bevel=3)
    for x, y, r in ((-4, 19, 1.7), (2.6, 21.6, 1.7)):
        oval(c, x, y, r, r, WHITE, 3)
    lit(c, 0, 27.2, 2.2)


def bloomed(c):
    c.limb([(0, 8, 1.6), (0, 14, 1.6)], NETTLE)
    for i in range(5):
        a = math.pi / 2 - math.tau * i / 5
        leaf(c, math.cos(a) * 1.6, 19 + math.sin(a) * 1.6, math.cos(a) * 11, 19 + math.sin(a) * 9.6, 4, BLOOM)
    c.ball(0, 19, 3.4, 3.4, GOLD)
    lit(c, 0, 28.4, 1.9)


INCENSE = {"incense_ash": dish(cone), "incense_sage": dish(smudge), "incense_thyme": dish(sticks), "incense_lavender": dish(wand), "incense_moonleaf": dish(moonlet),
           "incense_glowcap": dish(capcone), "incense_starbloom": dish(bloomed)}

ICONS = dict(POTIONS, vial=plain(vial), **PHILTERS, **INCENSE)
