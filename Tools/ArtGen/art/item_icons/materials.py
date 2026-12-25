"""What is chopped, mined, smelted, skinned and spun: logs, planks, ores, bars, gems, nails, barks, hides and a hunter's finds, in the icon
standard. Woods, metals and hides keep the colours of the gear made of them (weapons.WOODS, kit.METALS, cloth.LEATHER)."""
import math

from ..beasts.clay import ramp
from ..plain import CREAM, EMBER, GLASS, GOLD, HIDE, INK, LEAF, RED, SACK, SEA, SLATE, STONE, WHITE, WOOD, box, flat, oval, plain, roll, shaped, slant
from ..crafting import WEAPON_WOOD
from .cloth import BEAR, BROWNFUR, CROC, FUR, DRAKE, LEATHER, MAMMOTH, MIST, PIG, SHADOW, SLABS, SNAKE, TROLL, WOLF, WYVERN, cracks, diamonds, locks, moss, slabs
from .kit import BONE, COPPER, CYAN, METALS, MOSS, NIGHT, PINK, TEAL, mirror, star
from .plate import cross, diamond, leaf, sun
from .robes import FLEECE
from .weapons import WOODS

TIN = ramp("#40444c", "#8a919c", "#c0c8d0", "#e8eef2", "#ffffff")
RUST = ramp("#3c140c", "#7c3020", "#b45438", "#dc8460", "#f8bca0")
SILVER = ramp("#485064", "#8c98ac", "#ccd4e0", "#f0f4fa", "#ffffff")
COAL = ramp("#12121a", "#2a2a38", "#48485c", "#78788e", "#b8b8cc")
CLAY = ramp("#4c3638", "#80605e", "#b08e86", "#d4b6ac", "#f4dfd6")
SAND = ramp("#6c4c20", "#b48c48", "#e4c078", "#f8e0a4", "#fff4d0")
BRICK = ramp("#40140e", "#7c2c20", "#b44c38", "#dc7c60", "#f8b49c")
ASH = ramp("#2c2a2c", "#5c585c", "#8c888c", "#bcb8ba", "#e8e4e4")
FOX = ramp("#48180c", "#94401a", "#d86c2c", "#f49c58", "#ffd0a0")
ROCK = ramp("#2a2624", "#524c48", "#7c746e", "#a8a098", "#d8d0c8")
# The cut wood inside each log, as its planks.
CUT = {"normal": ramp("#5c3c1c", "#a87840", "#dcb070", "#f4d4a0", "#fff0d0"), "oak": ramp("#4c2c12", "#8c5c2c", "#bc8848", "#dcb074", "#f8d8a8"),
       "willow": ramp("#4c4c18", "#90903c", "#c8c868", "#e8e89c", "#fcfcd0"), "maple": ramp("#602c10", "#b06430", "#ec9c58", "#fcc48c", "#ffe8c4"),
       "yew": ramp("#481c10", "#8c4028", "#c46c48", "#e89c78", "#ffd0b4"), "ironwood": ramp("#283444", "#586c84", "#8ca4bc", "#bcd0e0", "#ecf4fc"),
       "elderwood": ramp("#3c2060", "#7850ac", "#ac80dc", "#d4b4f8", "#f4e4ff"),
       "hickory": ramp("#5c4420", "#a88448", "#dcbc7c", "#f4dcac", "#fff4d8"), "mahogany": ramp("#541814", "#983c30", "#d46c54", "#f0a084", "#ffd4c0"),
       "ebony": ramp("#14121c", "#2e2a38", "#4a4658", "#787288", "#b4aec4")}


# ---------------- Wood ----------------

def log(wood, accent=None):
    def draw(c):
        c.limb([(-6.4, 20, 7.6), (4, 11.4, 8.6)], WOODS[wood])
        for a, b in (((-10.6, 14), (-3.6, 7.4)), ((-6, 25), (1.6, 18.6))):
            c.carve([a, b], 1)
        c.ball(6, 10.4, 7, 8.2, CUT[wood], deg=-34)
        oval(c, 6, 10.4, 4.6, 5.4, CUT[wood], 1)
        oval(c, 6, 10.4, 3, 3.6, CUT[wood], 3)
        if accent:
            accent(c)
    return plain(draw)


def twig(leaves, col, stem=WOOD):
    """A twig off the log's top with its tree's own leaf or berries."""
    def draw(c):
        c.limb([(-3, 24, 1.3), (1, 28, 1)], stem)
        leaves(c, col)
    return draw


def lobed(c, col):
    c.plate([(0, 24), (2, 29), (6, 30), (12, 28), (10, 24.6), (13, 21.6), (8, 21), (5, 18.6), (3.6, 22)], col, bevel=1.1)


def drooping(c, col):
    c.curve([(0, 27, 1.2), (6, 29, 1.2), (12, 25, 1)], WOOD)
    for x, y in ((4.6, 28), (11, 26)):
        c.plate([(x - 2, y - 2), (x, y + 1), (x + 2.4, y - 3), (x + 1.4, y - 9), (x - .6, y - 11)], col, bevel=1)


def nuts(c, col):
    """Two hickory nuts in their husks."""
    for x, y in ((3, 25), (10, 22.6)):
        c.ball(x, y, 4, 4.2, col)
        c.carve([(x, y + 3.6), (x + .4, y - 3.4)], 1)


def broad(c, col):
    """One long glossy leaf, its rib down the middle."""
    c.plate([(0, 24), (2.4, 28.6), (7.4, 30.4), (13.4, 28), (15, 24.4), (9.6, 22.4), (4, 22)], col, bevel=1.3)
    c.carve([(1.6, 24.6), (12.6, 26.6)], 1)


def pale_ring(c):
    """Black wood in a pale jacket: all ebony shows is the rim."""
    oval(c, 6, 10.4, 6.2, 7.2, CREAM, 3)
    oval(c, 6, 10.4, 5, 5.9, CUT["ebony"], 1)
    oval(c, 6, 10.4, 2.6, 3.2, CUT["ebony"], 3)


def berries(c, col):
    for x, y in ((3.4, 27), (8, 25), (4.6, 22)):
        c.ball(x, y, 2.6, 2.6, col)


def bound(col):
    """An iron-hard log's bands."""
    def draw(c):
        for x, y in ((-8, 21.4), (0, 14.8)):
            c.curve([(x - 5, y - 6, 1.5), (x + 1, y - .8, 1.5), (x + 4.8, y + 6, 1.5)], col)
    return draw


def glowing(col):
    def draw(c):
        c.curve([(-11, 23.4, 1), (-8, 19, 1), (-9.4, 15, 1)], col, edge=0)
        c.curve([(-5.4, 21, 1), (-3, 16, 1), (-4.6, 11, 1)], col, edge=0)
        oval(c, 6, 10.4, 2, 2.6, col, 3)
    return draw


def planks(wood):
    def draw(c):
        for x, y in ((0, 5), (-1.6, 13.4), (1.6, 21.8)):
            c.plate(box(x - 12, y - 3.4, x + 9, y + 3.8), CUT[wood], bevel=1.2)
            c.plate(box(x + 8, y - 3.4, x + 12.4, y + 3.8), CUT[wood], bevel=.8, lift=-1)
            c.carve([(x - 9, y + .6), (x - 1, y + .6)], 1)
            c.carve([(x + 2, y - 1), (x + 6, y - 1)], 1)
    return plain(draw)


# ---------------- Ore ----------------

def rock(c, col=ROCK):
    c.plate([(-13.4, 2), (-14, 10), (-9, 19), (-1, 23.6), (7, 21), (13, 13), (13.4, 2)], col, bevel=3)
    c.plate([(-13.4, 2), (-14, 10), (-6, 12), (-3, 2)], col, bevel=1, lift=-1, edge=0)


def ore(bits, col=ROCK):
    def draw(c):
        rock(c, col)
        bits(c)
    return plain(draw)


def nuggets(col, at):
    def bits(c):
        for x, y, r in at:
            c.ball(x, y, r, r * .88, col)
    return bits


def lumps(col, shapes):
    def bits(c):
        for pts in shapes:
            c.plate(pts, col, bevel=1.3)
    return bits


def vein(col):
    def bits(c):
        c.limb([(-12, 9, 2), (-6, 14.6, 2.6), (-1, 9, 2.8), (5, 15.6, 2.8), (12, 9.6, 2)], col)
        c.ball(4, 5.4, 2.4, 2.2, col)
    return bits


def spikes(col, at):
    """Crystals standing out of the rock: (foot x, y, tip x, y, half width)."""
    def bits(c):
        for x, y, tx, ty, w in at:
            c.plate([(x - w, y), (tx - w * .8, ty - w * 1.6), (tx, ty), (tx + w * .8, ty - w * 1.6), (x + w, y)], col, bevel=1.3)
    return bits


ORES = {"copper": ore(nuggets(COPPER, ((-5.4, 14, 4.8), (5, 11.6, 5.6), (-5, 5.6, 3)))),
        "tin": ore(lumps(TIN, ([(-10, 10), (-8, 17), (-1, 18), (0, 11), (-5, 8)], [(2, 8), (3, 15), (9, 16), (11, 9), (7, 5)]))),
        "iron": ore(lumps(RUST, ([(-13, 6), (-12, 11), (0, 14.4), (12.6, 11), (13, 6), (0, 9)], [(-9, 16), (-4, 20.6), (5, 21), (9, 17), (0, 17.4)]))),
        "silver": ore(vein(SILVER)), "gold": ore(nuggets(GOLD, ((3, 12.6, 6.6), (-8, 9, 4), (-3.6, 18.6, 3)))),
        "titanium": ore(lumps(METALS["titanium"], ([(-13.6, 3), (-13, 7), (13, 7), (13, 3)], [(-12.6, 9), (-11, 13.4), (12, 13.4), (13, 9)], [(-9, 15.6), (-6, 20), (7, 20), (10.4, 15.6)])), SLATE),
        "duskite": ore(spikes(METALS["duskite"], ((-6, 8, -10, 26, 3.6), (7, 8, 11, 23, 3.4), (0, 6, 1, 30, 4.6)))),
        "starsteel": ore(lambda c: star(c, 0, 12.4, 11, METALS["starsteel"], inner=.5), SLATE),
        "skyshard": ore(spikes(METALS["starforged"], ((-4, 6, -9, 22, 4.4), (5, 6, 7, 29, 5))), SLATE),
        "aurorite": ore(lambda c: (leaf(c, -4.6, 13, 6, METALS["aurorite"]), leaf(c, 6, 9.6, 4.6, METALS["aurorite"]))),
        "astralite": ore(lambda c: (star(c, 2, 12, 8.4, CREAM), star(c, -8.4, 7, 3.4, CREAM)), METALS["astralite"])}


def coal(c):
    for x, y, r in ((5.6, 8.6, 1), (-6.4, 8, 1.06), (0, 19, 1)):
        c.plate([(x - 8 * r, y - 4), (x - 5 * r, y + 5 * r), (x + 2, y + 8 * r), (x + 8 * r, y + 2), (x + 6 * r, y - 6 * r), (x - 4 * r, y - 6.6 * r)], COAL, bevel=2.6)
        flat(c, [(x - 4, y + 4), (x + 1, y + 6), (x + 1, y + 2)], COAL, 4)


def clay(c):
    """A wet lump, a thumb pressed in it."""
    c.plate([(-13.4, 2), (-13, 13), (-7, 21.6), (3, 23), (11, 17), (13.6, 8), (13, 2)], CLAY, bevel=4)
    c.ball(1.6, 13, 5.4, 4, CLAY, lift=-2, edge=0, deg=20)
    c.ball(3, 12, 3.6, 2.4, CLAY, lift=-1, edge=0, deg=20)


def sand(c):
    c.plate([(-14, 2), (-8, 10), (-2.6, 18), (1, 20.6), (5, 16.6), (9, 9), (14, 2)], SAND, bevel=3)
    c.carve([(-7, 6), (-2, 8.4), (3, 6)], 1)
    c.limb([(5, 13, 1.5), (11, 26, 1.7)], WOOD)
    c.plate([(1, 5), (-.6, 11), (5, 14.6), (9.4, 11), (7, 4.4)], METALS["iron"], bevel=1.3)


# ---------------- Bars, nails, glass, brick ----------------

def bar(col, sign=None):
    def draw(c):
        flat(c, [(-9.6, 15), (6, 15), (11.4, 23), (-3.6, 23)], col, 3)
        flat(c, [(9.6, 4), (14, 12), (11.4, 23), (6, 15)], col, 1)
        flat(c, [(-14, 4), (9.6, 4), (6, 15), (-9.6, 15)], col, 2)
        c.line([(-9, 15), (6, 15)], col[4])
        c.line([(-13, 5), (-9.6, 15)], col[3])
        c.line([(6, 15), (11, 22.6)], col[4])
        flat(c, [(-4.4, 19.6), (7.4, 19.6), (8.4, 21), (-3.4, 21)], col, 2)
        if sign:
            sign(c, -2, 9.6)
    return plain(draw)


def band(col):
    return lambda c, x, y: c.plate([(x - 3.6, 4), (x + 3, 4), (x + 2.6, 15), (x - 3, 15)], col, bevel=.8)


# The sign of the plate set it makes (plate.py); the soft metals have none.
SIGNS = {"bronze": band(RED), "steel": lambda c, x, y: cross(c, x, y, 5), "titanium": band(TEAL), "duskite": lambda c, x, y: diamond(c, x, y, 3.6, PINK),
         "starsteel": lambda c, x, y: diamond(c, x, y, 3.6, WHITE), "starforged": lambda c, x, y: sun(c, x, y, 4.2), "aurorite": lambda c, x, y: leaf(c, x, y, 4),
         "astralite": lambda c, x, y: star(c, x, y, 5.4, CREAM)}


def nails(col):
    """Two, crossed."""
    def draw(c):
        for s in (-1, 1):
            c.plate([(-s * 12, 2), (-s * 9.4, 7), (s * 6, 26), (s * 9, 23.6), (-s * 6.6, 4.6)], col, bevel=1.4)
            c.limb([(s * 5, 28.4, 1.5), (s * 11.4, 23.2, 1.5)], col)
    return plain(draw)


def molten_glass(c):
    P = slant(0, 16)
    c.limb([P(0, -17.6) + (1.5,), P(0, 6) + (1.5,)], SLATE)
    c.limb([P(0, -17.6) + (2.2,), P(0, -13) + (2.2,)], WOOD)
    c.ball(*P(0, 8), 9.4, 9.4, EMBER)
    c.ball(*P(-1, 8), 5.4, 5.4, GOLD, edge=0)
    oval(c, *P(-2, 9.4), 2, 2, GOLD, 4)


def window_pane(c):
    c.plate([(-12, 3), (-10, 28), (12, 26), (13, 5)], GLASS, bevel=1.4, lift=-1)
    c.plate([(-10, 5), (-8.4, 26), (10.4, 24.4), (11.2, 6.8)], GLASS, bevel=0, edge=0)
    flat(c, [(-7.6, 13), (4, 25), (8, 24.6), (-8, 8.4)], GLASS, 4)
    flat(c, [(0, 6), (10.6, 17), (10.8, 13.4), (3.6, 6.2)], GLASS, 4)


def brick(c):
    flat(c, [(-14, 15), (8, 15), (13.4, 22), (-8, 22)], BRICK, 3)
    flat(c, [(8, 3), (13.4, 10), (13.4, 22), (8, 15)], BRICK, 1)
    c.plate(box(-14, 3, 8, 15), BRICK, bevel=1.4)
    for x in (-6, 0, 6):
        oval(c, x, 18.6, 2, 1.4, BRICK, 0)


# ---------------- Gems: a cut of its own each ----------------

VIOLA, SAPPHIRE = ramp("#30105c", "#6428a4", "#9c50dc", "#cc90fc", "#f4dcff"), ramp("#0c1c60", "#1c40a8", "#3c70e4", "#80acfc", "#dceaff")
EMERALD, RUBY = ramp("#083c24", "#107048", "#28b070", "#70e8a0", "#dcffe4"), ramp("#580818", "#a01430", "#e03850", "#fc8088", "#ffdcd8")
ICE = ramp("#3c5870", "#80a8c4", "#c0e0f0", "#ecfaff", "#ffffff")


def amethyst(c):
    """A cluster of points."""
    for x, y, tx, ty, w in ((-7, 4, -11, 19, 3.6), (7, 4, 11, 21, 3.8), (0, 3, 0, 30, 5.4)):
        c.plate([(x - w, y), (tx - w, ty - 6), (tx, ty), (tx + w, ty - 6), (x + w, y)], VIOLA, bevel=1.8)
        flat(c, [(x - w * .4, y + 2), (tx - w * .5, ty - 7), (tx, ty - 4), (x + w * .1, y + 2)], VIOLA, 3)
    c.plate([(-12, 2), (-9, 7), (0, 5), (9, 7), (12, 2)], STONE, bevel=1.4)


def facets(col, rim, table, tones):
    """A stone from above: rim and table points, a tone for each side between them."""
    def draw(c):
        n = len(rim)
        for i, t in enumerate(tones):
            j = (i + 1) % n
            flat(c, [rim[i], rim[j], table[j], table[i]], col, t)
        flat(c, table, col, 3)
        x, y = min(p[0] for p in table), max(p[1] for p in table)
        flat(c, [(x + 1.4, y - 4), (x + 5, y - 1.4), (x + 7, y - 1.4), (x + 1.4, y - 7)], col, 4)
    return draw


def scaled(pts, k, x=0, y=16):
    return [(x + (a - x) * k, y + (b - y) * k) for a, b in pts]


DROP = [(0, 30), (7, 20), (10.6, 11), (7, 4.6), (0, 2.4), (-7, 4.6), (-10.6, 11), (-7, 20)]
OBLONG = [(-6, 29.6), (6, 29.6), (11, 25), (11, 7), (6, 2.4), (-6, 2.4), (-11, 7), (-11, 25)]
ROUND = [(-5.6, 29), (5.6, 29), (13.4, 21.4), (13.4, 10.4), (5.6, 3), (-5.6, 3), (-13.4, 10.4), (-13.4, 21.4)]


def diamond_gem(c):
    top, w = 27, 14
    flat(c, [(-w, 18), (-5, 18), (0, 3)], ICE, 2)
    flat(c, [(-5, 18), (5, 18), (0, 3)], ICE, 3)
    flat(c, [(5, 18), (w, 18), (0, 3)], ICE, 1)
    flat(c, [(-w, 18), (-9, top), (-5, 18)], ICE, 4)
    flat(c, [(-9, top), (0, top), (-5, 18)], ICE, 3)
    flat(c, [(0, top), (5, 18), (-5, 18)], ICE, 4)
    flat(c, [(0, top), (9, top), (5, 18)], ICE, 3)
    flat(c, [(9, top), (w, 18), (5, 18)], ICE, 1)


# ---------------- Stone, bark, paper, ash ----------------

def flat_pebble(c):
    c.ball(0, 9, 14, 6.4, STONE, lift=-1)
    c.ball(0, 13, 14, 6.6, STONE, edge=0)
    c.limb([(-8, 15.6, 1), (0, 17, 1)], STONE, lift=2, edge=0)


def firmament_chip(c):
    """A flake of the sky."""
    c.plate([(-11, 8), (-9, 24), (1, 30), (12, 20), (9, 5), (0, 2)], CYAN, bevel=1.4)
    c.plate([(-8.6, 9), (-7, 22.6), (1, 27), (9.4, 19), (7, 7), (0, 4.6)], NIGHT, bevel=1.4, edge=0)
    star(c, 1.6, 17, 5.4, CREAM)
    star(c, -4, 10, 2.8, CREAM)


def bark(col, inside, marks=None):
    """A strip, curling as it dries."""
    def draw(c):
        shaped(c, box(-10, 5, 9, 25), roll(-1, 10.4), 0, col)
        c.ball(-.5, 5, 9.5, 3, col, edge=0, lift=-1)
        c.ball(-.5, 25, 9.8, 4, inside)
        oval(c, -.5, 25, 6.6, 2.4, INK)
        c.plate([(3, 6), (3.6, 27), (8, 29), (13, 26), (13, 8), (9, 4)], col, bevel=1.7)
        if marks:
            marks(c)
    return plain(draw)


def dashes(c):
    for x, y, w in ((-7, 20, 5), (-3, 14.6, 4), (-8, 9.4, 4), (5.6, 21, 4), (7, 13, 4)):
        flat(c, box(x, y - 1, x + w, y + 1), COAL, 1)


def grooves(c):
    for a, b in (((-6, 21), (-6, 11)), ((-2, 17), (-2, 7)), ((8.4, 22), (8.4, 10))):
        c.carve([a, b], 1)


def bark_inscription(c):
    """Pressed flat and tied."""
    c.plate([(-12, 5), (-13, 25), (-6, 27), (5, 26), (12.4, 27), (13, 6), (4, 4), (-5, 6)], SACK, bevel=2)
    for y in (21, 11):
        c.carve([(-9, y), (-3, y)], 1)
        c.carve([(4, y - 1), (9, y - 1)], 1)
    c.plate(box(-2.4, 3, 2, 28), RED, bevel=.9)
    c.ball(0, 15.6, 3.6, 3.6, RED)


def parchment(c):
    """Blank, its corner turned up."""
    c.plate([(-10, 2), (-11, 27), (10, 28), (11, 10), (4, 2)], CREAM, bevel=1.4)
    c.plate([(4, 2), (4, 9.4), (11, 10)], SACK, bevel=1)
    c.limb([(-11, 27.4, 2.6), (10.4, 28, 2.6)], CREAM)


def ash(c):
    c.plate([(-14, 2), (-10, 10), (-4, 17), (2, 20), (7, 15), (11, 8), (14, 2)], ASH, bevel=3)
    for x, y in ((-4, 8), (4, 11), (3, 5)):
        c.ball(x, y, 2.4, 1.8, EMBER)


def bird_nest(c):
    c.ball(0, 16, 12.4, 5.4, HIDE, lift=-2)
    for x in (-6, 6, 0):
        c.ball(x, 19, 4.2, 5.4, ramp("#2c5c70", "#64a4bc", "#a4dcec", "#d8f8fc", "#ffffff"))
    c.plate([(-14, 16), (-10, 13.4), (0, 12), (10, 13.4), (14, 16), (11, 6), (5, 2), (-5, 2), (-11, 6)], WOOD, bevel=2.6)
    for a, b in (((-11, 12), (-3, 8)), ((-6, 5), (6, 9)), ((3, 6), (11, 11))):
        c.limb([a + (1,), b + (1,)], SACK, edge=0)


# ---------------- Thread and cloth ----------------

def cotton(c):
    c.limb([(0, 2, 1.6), (0, 11, 1.8)], LEAF)
    for x, y in ((-6.4, 14.6), (6.4, 14.6), (0, 21.4), (0, 14)):
        c.ball(x, y, 7, 6.8, WHITE)
    for s in (-1, 1):
        c.plate([(0, 5), (s * 7, 6), (s * 12, 12.6), (s * 5, 11.4), (0, 10)], HIDE, bevel=1.2)


def flax(c):
    """A sheaf in flower."""
    for x, tx in ((-3, -10), (3, 10), (-1, -5), (1, 5), (0, 0)):
        c.limb([(x * 1.6, 2, 1.4), (x * .5, 12, 1.4), (tx, 24, 1.2)], LEAF)
    for x, y in ((-10, 24), (10, 24), (-5, 27), (5, 27), (0, 25)):
        c.ball(x, y, 3, 2.8, SEA)
        flat(c, box(x - 1, y - 1, x + 1, y + 1), GOLD, 3)
    c.limb([(-3.4, 11.4, 1.8), (3.4, 11.4, 1.8)], SACK)


def thread(c):
    for y in (4.6, 26.4):
        c.plate(box(-10, y - 2.6, 10, y + 2.6), WOOD, bevel=1.2)
    shaped(c, box(-7.6, 7, 7.6, 24), roll(0, 8), 0, WHITE)
    for y in (10.4, 14, 17.6, 21):
        c.carve([(-7.6, y), (7.6, y + 1)], 1)
    c.curve([(7, 10, 1), (11, 10, 1), (12, 5, 1), (12.6, 2, .8)], WHITE)


def bowstring(c):
    for r, lift in ((11.4, 0), (8.4, -1)):
        pts = [(math.cos(math.radians(a)) * r, 16 + math.sin(math.radians(a)) * r, 1.5) for a in range(0, 361, 30)]
        c.limb(pts, CREAM, lift=lift)
    c.plate([(-3.4, 2.6), (3.4, 2.6), (3, 10.4), (-3, 10.4)], RED, bevel=1.1)


# ---------------- Hides ----------------

PELT = mirror([(-3.6, 29.4), (-5, 25.6), (-11.6, 27.6), (-13.8, 21), (-8.6, 17), (-8.8, 11.4), (-13.8, 8.4), (-11.4, 2.4), (-5, 5), (-2, 2.4)])


def hide(col, marks=None, under=None):
    def draw(c):
        if under:
            under(c)
        c.plate(PELT, col, bevel=2.4)
        if marks:
            marks(c)
    return plain(draw)


def spine(c):
    c.carve([(0, 26), (0, 7)], 1)


def ribs(c):
    spine(c)
    for y in (22, 17, 12):
        c.carve([(-6.4, y - 1.4), (0, y + 1), (6.4, y - 1.4)], 2)


def scutes(c):
    """A crocodile's back: two rows of ridges, darker down the flanks."""
    for y in (24.4, 19.4, 14.4, 9.4):
        for x in (-3.4, 3.4):
            c.plate([(x - 2.4, y - 1.8), (x - 1.8, y + 1.4), (x, y + 2.6), (x + 1.8, y + 1.4), (x + 2.4, y - 1.8)], CROC, bevel=1, lift=1)
    for x, y in ((-8.6, 22), (8.6, 22), (-7.4, 8), (7.4, 8)):
        c.ball(x, y, 1.5, 1.4, CROC, lift=-1)


def mane(c):
    for y in (26.4, 21.4, 16.4, 11.4, 7):
        c.ball(0, y, 4, 3.6, BROWNFUR)
    for x, y in ((-7, 21), (7, 19), (-6, 11), (7, 9)):
        c.ball(x, y, 1.7, 1.7, TROLL, lift=1)


def slabbed(c):
    """Stone plates in rows, moss between them."""
    slabs(c, ((-4.4, 23, 7, 4.8), (4, 23, 7, 4.8), (-5.4, 17, 4.6, 4.8), (.4, 17, 5.4, 4.8), (5.8, 17, 4, 4.8), (-3.8, 11, 6, 4.8), (3.6, 11, 6.4, 4.8), (0, 6, 5, 3.4)))
    moss(c, ((-10, 23.4), (3, 19.8), (-7, 7.6)))


def shaggy(c):
    for x, y in ((-8, 23.4), (-2.6, 24.6), (3, 24), (8, 23), (-5, 18), (.4, 18.6), (5.6, 17.6), (-5, 11.6), (.6, 12.4), (5.4, 11), (-1.6, 6.6), (3.4, 6.4)):
        locks(c, ((x, y),))


def furry(col):
    def under(c):
        for x, y in ((-11, 24), (11, 24), (-8.6, 18), (8.6, 18), (-8.6, 11), (8.6, 11), (-11, 6), (11, 6), (-4, 4.6), (4, 4.6), (-4, 27), (4, 27)):
            c.ball(x, y, 3.2, 3, col)
    return under


def spined(col):
    def marks(c):
        for y in (24, 18, 12, 6.6):
            c.plate([(-2.8, y - 3), (0, y + 3.4), (2.8, y - 3)], col, bevel=1)
    return marks


def plated(c):
    c.plate(mirror([(-4, 26), (-5, 18), (-4, 6)]), GOLD, bevel=1.3)
    for y in (10, 14, 18, 22):
        c.carve([(-5, y), (5, y)], 1)


def torn_sky(c):
    cracks(c, [(-9, 23), (-4, 20), (-1, 14), (2, 9)], [(8, 24), (4, 18), (-1, 14)], [(2, 9), (8, 6)], [(2, 9), (-3, 5)])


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


HIDES = {"leather": hide(LEATHER["leather"], spine), "hard": hide(LEATHER["hardleather"], ribs),
         "bog": hide(CROC, scutes), "troll": hide(TROLL, mane), "stone": hide(SLABS, slabbed), "mammoth": hide(MAMMOTH, shaggy, furry(MAMMOTH)),
         "wyvern": hide(WYVERN, spined(GOLD)), "frost": hide(LEATHER["frostfur"], spine, furry(FUR)), "drake": hide(DRAKE, plated),
         "rift": hide(LEATHER["rifthide"], torn_sky), "snake": plain(hide_snake), "pig": plain(hide_pig), "shadow": plain(hide_shadow), "fox": plain(hide_fox)}


# ---------------- Feathers, bones and a hunter's finds ----------------

def feather(c):
    P = slant(0, 16)
    c.limb([P(0, -20) + (1.1,), P(0, -8) + (1.3,)], SACK)
    c.plate([P(0, -12), P(-5, -6), P(-6, 4), P(-4, 13), P(1, 19.4), P(4, 11), P(5, 7), P(3, 6), P(5.4, 1), P(3.4, 0), P(5, -6)], WHITE, bevel=1.8)
    c.carve([P(0, -11), P(0, 14)], 2)


def bones(c):
    for s in (-1, 1):
        a, b = (-s * 8.6, 7.6), (s * 8.6, 24.4)
        c.limb([a + (2.6,), b + (2.6,)], BONE)
        for (x, y), q in ((a, -1), (b, 1)):
            c.ball(x + s * q * .4, y + q * 2.4, 3.2, 3.2, BONE)
            c.ball(x + s * q * 2.6, y - q * .6, 3.2, 3.2, BONE)


def horn(c):
    c.curve([(-8, 7, 5.6), (-3, 13, 5), (3, 19, 3.8), (6, 25, 2.2), (6.4, 30, .7)], BONE)
    for a, b in (((-8, 14), (0, 7.6)), ((-3, 19), (4, 13))):
        c.carve([a, b], 1)
    c.limb([(-11.4, 8, 2), (-4.6, 2.8, 2)], HIDE)


def tuft(c, col, locks=((-6, 20), (1, 23), (7, 17), (-5, 11), (3, 12), (6, 6))):
    """A shaggy pelt."""
    c.plate(mirror([(-2.4, 26.4), (-6, 29.6), (-8.4, 25), (-13.6, 24.6), (-11, 18.6), (-13.8, 13), (-10, 9.6), (-10, 3.4), (-4.6, 5), (-1.6, 2)]), col, bevel=3)
    for x, y in locks:
        c.plate([(x - 3.4, y + 3), (x + 3.4, y + 3), (x + .6, y - 3.4)], col, bevel=1.2, lift=1)


def fur(c):
    tuft(c, ramp("#40200e", "#7c4822", "#b07238", "#d8a064", "#f4d4a4"), ())
    c.plate(mirror([(-2, 25), (-5, 23), (-6.4, 19), (-9.6, 17), (-6.8, 13.4), (-8, 9), (-4.4, 9), (-1.6, 5)]), CREAM, bevel=2)
    c.carve([(0, 23), (0, 8)], 1)


def fang(c):
    c.curve([(-3, 24, 5.6), (-3, 16, 5), (1, 9, 3.4), (7, 3, .8)], BONE)
    c.limb([(-8, 25, 3.2), (3, 25.6, 3.2)], RED)


def musk(c):
    """The pouch it comes in."""
    c.ball(0, 11.4, 11, 9.8, HIDE)
    c.plate([(-6, 19), (-8.4, 28), (-2.6, 26), (0, 29.4), (2.6, 26), (8.4, 28), (6, 19)], HIDE, bevel=1.7)
    c.limb([(-5.6, 20, 1.9), (5.6, 20, 1.9)], PINK)
    c.plate([(0, 17), (3.6, 10.6), (2.4, 6.6), (0, 5.6), (-2.4, 6.6), (-3.6, 10.6)], PINK, bevel=1.2)


def antler(col, crown=None):
    def draw(c):
        c.curve([(-5, 5, 2.8), (-4, 13, 2.7), (0, 20, 2.3), (5, 28.4, 1.2)], col)
        for a, b in (((-4.4, 11), (-12, 17)), ((-3, 16), (-9, 26)), ((0, 20), (-2.6, 29)), ((-1.6, 17), (8, 17)), ((2, 23), (11.6, 24))):
            c.limb([a + (1.9,), ((a[0] + b[0]) / 2 + .6, (a[1] + b[1]) / 2 - .8, 1.6), b + (.7,)], col)
        if crown:
            c.plate([(-10, 2), (-11, 10), (-7.6, 7.4), (-5, 11.4), (-2.4, 7.4), (1, 10), (0, 2)], crown, bevel=1.2)
            c.ball(-5, 5, 1.6, 1.6, RED)
        else:
            c.ball(-5, 4.4, 4, 2.4, col)
    return draw


def dire_pelt(c):
    """The wolf's head still on it."""
    tuft(c, WOLF, ((-7, 11), (7, 11), (0, 6)))
    for s in (-1, 1):
        c.plate([(s * 1.6, 24), (s * 6.4, 31), (s * 8, 21)], WOLF, bevel=1.1)
    c.plate([(-7.4, 25), (7.4, 25), (6, 18), (2.4, 11), (-2.4, 11), (-6, 18)], WOLF, bevel=1.8, lift=1)
    for s in (-1, 1):
        flat(c, box(s * 3.6 - 1, 19, s * 3.6 + 1, 21), GOLD, 3)
    flat(c, box(-1.4, 11.6, 1.4, 13.6), INK)


def ghost_pelt(c):
    """A snow leopard's."""
    tuft(c, ICE, ())
    for x, y in ((-6, 21), (0, 23), (6, 21), (-7, 14), (0, 16), (7, 14), (-4, 8), (4, 8)):
        c.ball(x, y, 1.9, 1.7, SLATE)


def great_claw(c):
    c.curve([(-4, 23, 5), (4, 21, 4.6), (9, 13, 3.4), (8, 3, .8)], COAL)
    for x, y in ((-10, 20), (-8, 25), (-4, 27.4), (-3, 20.4), (-9, 15.6)):
        c.ball(x, y, 3.8, 3.6, BEAR)


def sabre_tooth(c):
    c.curve([(-5, 22, 4.8), (-5, 14, 4.2), (-1, 7, 2.8), (7, 2.4, .7)], BONE)
    c.plate([(-11, 21), (-11.6, 27), (-5, 30), (1.6, 27), (1, 21)], GOLD, bevel=1.4)
    c.ball(-5, 25, 2.2, 2.2, RED)


def coins(c):
    """A pile and one on its edge."""
    for i, (x, y) in enumerate(((-5.4, 4.4), (-4.4, 8.6), (-6, 12.8), (-5, 17))):
        c.ball(x, y, 8.4, 3.4, GOLD, lift=-1)
        c.ball(x, y + 1.6, 8.4, 3.2, GOLD, edge=0)
    c.ball(6, 10, 7.8, 8.2, GOLD)
    c.ball(6, 10, 5.4, 5.8, GOLD, lift=-1, edge=0)
    c.plate(box(5, 6.6, 7.4, 13.6), GOLD, bevel=.6, lift=1)


LOGS = {"normal": log("normal"), "oak": log("oak", twig(lobed, LEAF)), "willow": log("willow", twig(drooping, MOSS)), "maple": log("maple", twig(lobed, RED)),
        "yew": log("yew", twig(berries, RED)), "ironwood": log("ironwood", bound(SILVER)), "elderwood": log("elderwood", glowing(PINK)),
        "hickory": log("hickory", twig(nuts, LEAF)), "mahogany": log("mahogany", twig(broad, LEAF)), "ebony": log("ebony", pale_ring)}
ICONS = {
    **{"log_" + w: i for w, i in LOGS.items()},
    **{"plank" if w == "normal" else "plank_" + w: planks(w) for w in LOGS if w not in WEAPON_WOOD},
    **{"ore_" + m: i for m, i in ORES.items()},
    "coal": plain(coal), "clay": plain(clay), "sand": plain(sand),
    **{"bar_" + m: bar(col, SIGNS.get(m)) for m, col in METALS.items()}, "bar_silver": bar(SILVER), "bar_gold": bar(GOLD),
    **{"nails_" + m: nails(METALS[m]) for m in ("copper", "bronze", "iron", "steel")},
    "molten_glass": plain(molten_glass), "window_pane": plain(window_pane), "brick": plain(brick),
    "amethyst": plain(amethyst), "sapphire": plain(facets(SAPPHIRE, DROP, scaled(DROP, .54, 0, 13), (3, 1, 0, 1, 1, 2, 3, 4))),
    "emerald": plain(facets(EMERALD, OBLONG, scaled(OBLONG, .56), (3, 2, 1, 0, 1, 1, 2, 4))), "ruby": plain(facets(RUBY, ROUND, scaled(ROUND, .54), (3, 2, 1, 0, 1, 1, 2, 4))),
    "diamond": plain(diamond_gem),
    "flat_pebble": plain(flat_pebble), "firmament_chip": plain(firmament_chip),
    "bark_basic": bark(WOODS["oak"], CUT["oak"], grooves), "bark_birch": bark(WHITE, CUT["normal"], dashes), "bark_silver": bark(METALS["steel"], SEA, grooves),
    "bark_inscription": plain(bark_inscription), "parchment": plain(parchment), "ash": plain(ash), "bird_nest": plain(bird_nest),
    "cotton": plain(cotton), "flax": plain(flax), "thread": plain(thread), "bowstring": plain(bowstring),
    **{"hide_" + h: i for h, i in HIDES.items()},
    "feather": plain(feather), "bones": plain(bones), "horn": plain(horn), "fur": plain(fur), "fang": plain(fang), "musk": plain(musk),
    "crowned_antler": plain(antler(ramp("#3a2418", "#75492c", "#ac7a4c", "#d8ac78", "#f8dcb0"), GOLD)), "moonlit_antler": plain(antler(CREAM, None)),
    "dire_pelt": plain(dire_pelt), "ghost_pelt": plain(ghost_pelt), "great_claw": plain(great_claw), "sabre_tooth": plain(sabre_tooth),
    "coins": plain(coins),
}
