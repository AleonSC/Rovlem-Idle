"""The house's prize ribbons in the icon standard (CONTENT_RULES.md "Item and gear icons"): one rosette in the monster's two colours, and
what it stands for on the button. Id -> icon."""
import math

from ..beasts.clay import ramp
from .farm import STRAW, leaf
from .kit import BONE, CYAN, METALS, NIGHT, PINK, star
from ..plain import EMBER, GOLD, HIDE, INK, RED, STONE, WHITE, WOOD, box, flat, plain, tones

# Every monster's ribbon (ContentDb.Ribbons: ribbon_<monster id>, in content.MonsterList order): rosette, ring, tails.
RIBBONS = {
    "cave_hound": ("#6f6257", "#ffb13d"), "troll_digger": ("#8b8a6a", "#b9bec6"), "old_mossback": ("#4a7a2e", "#c2483f"),
    "straw_dummy": ("#d8b860", "#f4e2a0"), "wooden_dummy": ("#a8784a", "#e0c090"), "armoured_dummy": ("#8a96a8", "#dde4ec"),
    "chicken": ("#e8e4dc", "#e06a4a"), "goblin": ("#5a9a3a", "#c8e07a"), "bandit": ("#3a3a48", "#c2384a"),
    "skeleton": ("#d8d4c4", "#6a6a74"), "troll": ("#6a7a4a", "#b8a070"), "wyvern": ("#3a7a6a", "#e8a040"),
    "stone_golem": ("#7a746c", "#c8c0b0"), "wraith": ("#4a3a6a", "#a8e0d0"), "frost_giant": ("#6aa8d8", "#eef6ff"),
    "field_cow": ("#f0e6d8", "#8a4e3a"), "wild_ox": ("#5a3c34", "#d8c49a"), "barrow_viper": ("#8a7c34", "#3a2a2c"), "snow_wolf": ("#c4d6e8", "#3a6aa0"),
    "giant_spider": ("#46345c", "#ff5a4a"), "harpy": ("#a05a30", "#f4e6c4"), "gem_moth": ("#a84e90", "#6cacf8"), "will_o_wisp": ("#1f8a72", "#b2ffd2"), "phoenix": ("#cc3a26", "#ffce58"),
    "elder_drake": ("#a8302a", "#f0b03a"), "rift_stalker": ("#5a2a8a", "#e070e0"), "astral_titan": ("#2a2a6a", "#c9c4ff"),
}
BLACK = ramp("#08060a", "#18141c", "#2c2632", "#484050", "#746c7c")
PELT = ramp("#1c2c44", "#3c5c84", "#6c94bc", "#a8c8e4", "#e4f4ff")
GOB = ramp("#1c3c0c", "#38701c", "#5ca830", "#94d85c", "#d4f8a4")
LAGOON = ramp("#04342c", "#0c6454", "#189880", "#54ccb0", "#b0f8e4")


def pair(f):
    for s in (-1, 1):
        f(s)


# ---- What each one stands for, about 6 px out from (0, 0) ----

def cave_hound(c):
    """A paw."""
    c.ball(0, -2.4, 3.4, 2.8, BLACK)
    for x, y in ((-4.6, 1), (-1.8, 3.8), (1.8, 3.8), (4.6, 1)):
        c.ball(x, y, 1.5, 1.8, BLACK)


def troll_digger(c):
    c.limb([(-3.6, -5.4, 1.1), (2.4, 2.6, 1.1)], WOOD)
    c.curve([(-4, 4.4, .9), (1, 4.4, 1.6), (4.4, 1, 1.6), (4.6, -4, .9)], METALS["steel"])


def old_mossback(c):
    """The boar's snout and tusks."""
    c.ball(0, 1, 5.4, 5, HIDE)
    c.ball(0, -1, 3.8, 2.8, HIDE, lift=1)
    pair(lambda s: flat(c, box(s * 1.5 - .7, -2, s * 1.5 + .7, 0), INK))
    pair(lambda s: c.curve([(s * 3.6, -4.4, 1.2), (s * 6.2, -2, 1.2), (s * 6.2, 2.4, .8)], WHITE))


def straw_dummy(c):
    """A sheaf."""
    c.plate([(-5.4, 5.6), (5.4, 5.6), (1.6, 0), (4.4, -5.6), (-4.4, -5.6), (-1.6, 0)], STRAW, bevel=.8)
    for x in (-2, 2):
        c.carve([(x * .4, 0), (x * 1.3, 5)])
    c.limb([(-2.4, 0, 1.1), (2.4, 0, 1.1)], RED)


def wooden_dummy(c):
    c.limb([(0, -6, 1.6), (0, 2, 1.6)], WOOD)
    c.limb([(-5.6, 0, 1.4), (5.6, 0, 1.4)], WOOD)
    c.ball(0, 4, 2.7, 2.7, WOOD, lift=1)


def armoured_dummy(c):
    """A helmet."""
    c.plate([(-4.8, -5.6), (-1.2, -5.6), (-1.2, -1), (1.2, -1), (1.2, -5.6), (4.8, -5.6), (5, 2), (2.8, 5.6), (-2.8, 5.6), (-5, 2)], METALS["iron"], bevel=1)
    flat(c, box(-4, 0, 4, 2), INK)


def chicken(c):
    for x, y in ((-2, 5), (.6, 5.6), (3, 4.4)):
        c.ball(x, y, 1.6, 1.7, RED)
    c.ball(1, -.4, 4.6, 4.8, WHITE)
    c.plate([(-3, 1.4), (-7, -.6), (-3, -2.4)], GOLD, bevel=.5)
    flat(c, box(-2, 0, 0, 2), INK)


def goblin(c):
    pair(lambda s: c.plate([(s * 3, 2), (s * 7.4, 4), (s * 4, -2)], GOB, bevel=.6))
    c.ball(0, 0, 4.6, 5, GOB)
    pair(lambda s: flat(c, box(s * 2 - 1, 0, s * 2 + 1, 2), RED, 1))
    flat(c, box(-2, -3.4, 2, -2), INK)


def bandit(c):
    """His mask."""
    c.plate([(-6.6, 3), (-3, 3.6), (0, 2), (3, 3.6), (6.6, 3), (6, -1.4), (3, -3), (0, -.8), (-3, -3), (-6, -1.4)], BLACK, bevel=.8)
    pair(lambda s: flat(c, box(s * 3 - 1.2, -.6, s * 3 + 1.2, 1.4), WHITE, 3))


def skeleton(c):
    c.ball(0, 1.4, 5.2, 4.4, BONE)
    c.plate([(-3, -1), (3, -1), (2.6, -5.4), (-2.6, -5.4)], BONE, bevel=.6)
    pair(lambda s: flat(c, box(s * 2.2 - 1.2, 0, s * 2.2 + 1.2, 2.4), INK))
    flat(c, box(-.6, -5.4, .6, -3), BONE, 0)


def troll(c):
    """His club."""
    c.limb([(-4.8, -4.8, 1.2), (-1, -1, 1.5), (3, 3, 3)], WOOD)
    for x, y in ((1.4, 5.4), (5.4, 1.4), (5.6, 5.6)):
        c.ball(x, y, 1.2, 1.2, BONE, lift=1)


def wyvern(c):
    """A wing."""
    c.plate([(-6.2, -5.4), (-5, 1), (-3.6, 6), (1, 4.8), (6.6, 4.2), (4, .8), (5.4, -4), (1.6, -2), (.6, -6), (-2, -2.6)], LAGOON, bevel=.6)
    c.curve([(-6, -5, .8), (-5, 1, .9), (-3.4, 5.4, 1), (2, 4.8, .8), (6, 4, .6)], LAGOON, lift=2, edge=0)
    for x, y in ((4.8, -3), (.4, -5)):
        c.carve([(-3, 4.4), (x, y)])


def stone_golem(c):
    """A block with eyes."""
    c.plate([(-5, -5.4), (5, -5.4), (5.6, 2), (3, 5.4), (-3.6, 5), (-5.6, 1)], STONE, bevel=1.2, lift=-1)
    pair(lambda s: flat(c, box(s * 2.4 - 1.2, -.4, s * 2.4 + 1.2, 1.4), EMBER, 3))
    flat(c, box(-2.4, -3.6, 2.4, -2.4), INK)


def wraith(c):
    c.plate([(0, 6), (3.6, 4), (5, -1), (5.4, -6), (2.6, -4.2), (0, -6), (-2.6, -4.2), (-5.4, -6), (-5, -1), (-3.6, 4)], NIGHT, bevel=1, lift=-1)
    c.ball(0, 1, 2.9, 3.1, INK, edge=0)
    pair(lambda s: flat(c, box(s * 1.3 - .7, .4, s * 1.3 + .7, 2), CYAN, 3))


def frost_giant(c):
    """A snowflake."""
    for a in (90, 30, 150):
        x, y = math.cos(math.radians(a)) * 5.6, math.sin(math.radians(a)) * 5.6
        c.limb([(-x, -y, 1), (x, y, 1)], SKY)
    for a in range(30, 390, 60):
        x, y = math.cos(math.radians(a)) * 5, math.sin(math.radians(a)) * 5
        c.ball(x, y, 1.5, 1.5, SKY)


def field_cow(c):
    """Her bell."""
    c.curve([(-1.8, 3.6, .8), (0, 6, .8), (1.8, 3.6, .8)], WOOD)
    c.ball(0, -5, 1.6, 1.4, GOLD, lift=-1)
    c.plate([(-2.6, 4), (2.6, 4), (4.8, -4.4), (-4.8, -4.4)], GOLD, bevel=1.2)


def wild_ox(c):
    pair(lambda s: c.curve([(s * 2, 2, 1.9), (s * 5.8, 1.6, 1.7), (s * 6.4, 6, .8)], BONE))
    c.plate([(-3.6, 3.6), (3.6, 3.6), (3.2, -2), (2, -6), (-2, -6), (-3.2, -2)], HIDE, bevel=1, lift=1)
    pair(lambda s: flat(c, box(s * 1.8 - .7, .2, s * 1.8 + .7, 1.8), INK))
    flat(c, box(-1.6, -5, 1.6, -3.4), HIDE, 0)


def barrow_viper(c):
    c.curve([(5.4, -3.6, 1), (1, -5.4, 1.4), (-4.4, -4, 1.5), (-3, -.6, 1.5), (3, -.2, 1.5), (4.6, 3, 1.6), (0, 4.8, 1.8), (-2.6, 4, 2)], YELLOWISH)
    flat(c, box(-3.6, 4, -2.2, 5.4), INK)


def snow_wolf(c):
    pair(lambda s: c.plate([(s * 1, 3), (s * 5, 6.4), (s * 5, 0)], PELT, bevel=.6))
    c.plate([(-5, 2.6), (0, 3.6), (5, 2.6), (4.6, -1), (1.4, -5.8), (-1.4, -5.8), (-4.6, -1)], PELT, bevel=1)
    c.plate([(-1.8, -1), (1.8, -1), (1.2, -5), (-1.2, -5)], WHITE, bevel=.4, edge=0)
    pair(lambda s: flat(c, box(s * 2.6 - .8, 0, s * 2.6 + .8, 1.6), INK))
    flat(c, box(-1, -5.6, 1, -4), INK)


def giant_spider(c):
    for y, t in ((2, 5.6), (.4, 1.6), (-1.4, -2), (-2.4, -5.6)):
        pair(lambda s: c.curve([(s * 1, y * .6, .8), (s * 4, t * .6 + 1.4, .8), (s * 6.4, t, .7)], BLACK, edge=0))
    c.ball(0, -1.8, 3.2, 3.6, BLACK)
    c.ball(0, 2.8, 2.2, 2, BLACK)
    flat(c, [(0, .4), (1.6, -1.8), (0, -4), (-1.6, -1.8)], WHITE, 3)


def harpy(c):
    """A feather."""
    c.limb([(-6, -6, .8), (-2, -2, .9)], BONE)
    leaf(c, -4, -4, 6, 6, 3.4, WHITE)
    c.plate([(2.6, 6), (6.4, 6.4), (6, 2.6), (3.4, 3)], HIDE, bevel=.4, edge=0)


def gem_moth(c):
    pair(lambda s: c.plate([(s * .6, 1), (s * 6.6, 6), (s * 6.6, .6), (s * 2.6, -.6)], PINK, bevel=.8, lift=1))
    pair(lambda s: c.plate([(s * .6, .4), (s * 5.4, -1.2), (s * 4.6, -5.8), (s * 1, -3.4)], CYAN, bevel=.8))
    c.limb([(0, 3.4, 1.1), (0, -4, 1)], WHITE)


def will_o_wisp(c):
    c.plate([(1, 6.6), (3.4, 2.4), (4.8, -1.4), (3, -5), (0, -6), (-3, -5), (-4.8, -1.4), (-3.2, 2), (-1.4, .8)], CYAN, bevel=1.2, lift=-1)
    c.ball(0, -2.4, 2.4, 2.6, WHITE)


def phoenix(c):
    """A bird of fire."""
    pair(lambda s: c.plate([(s * 1, 0), (s * 3, 3.4), (s * 6.8, 6), (s * 6.6, .6), (s * 4, -2.6), (s * 1, -3)], EMBER, bevel=.8))
    c.plate([(-1.8, 3), (0, 6.2), (1.8, 3), (1.8, -2), (3.4, -6.4), (0, -4.4), (-3.4, -6.4), (-1.8, -2)], GOLD, bevel=.8)


def elder_drake(c):
    """Its eye."""
    c.plate([(-6.6, 0), (-3, 3.8), (0, 4.6), (3, 3.8), (6.6, 0), (3, -3.8), (0, -4.6), (-3, -3.8)], RED, bevel=.8, lift=-1)
    c.ball(0, 0, 3.6, 3.6, GOLD, lift=1)
    c.plate([(0, 3.6), (1.3, 0), (0, -3.6), (-1.3, 0)], INK, bevel=0, edge=0)


def rift_stalker(c):
    """Three claws, straight through."""
    for x in (-3.8, 0, 3.8):
        flat(c, [(x + 2.6, 6), (x + 1.2, 0), (x - 2.4, -6), (x - .8, .6)], BLACK, 1)


def astral_titan(c):
    star(c, 0, 0, 7, GOLD, inner=.4)


SKY = ramp("#0c3c74", "#1c68b0", "#3c94dc", "#7cc0f4", "#c8ecff")
YELLOWISH = ramp("#3c3408", "#706414", "#a89828", "#d8cc5c", "#f8f4ac")
DISC = {  # the button's colour, picked to show the sign up
    "cave_hound": "#ffb13d", "troll_digger": "#6c4a30", "old_mossback": "#2c4a1c", "straw_dummy": "#5a3420", "wooden_dummy": "#f0dcb4", "armoured_dummy": "#3a62a0",
    "chicken": "#4f8fc8", "goblin": "#f4e6a8", "bandit": "#d8405a", "skeleton": "#4a4a5c", "troll": "#d8d49c", "wyvern": "#f4b860", "stone_golem": "#f0dca4", "wraith": "#a8e0d0",
    "frost_giant": "#eef6ff", "field_cow": "#8a4e3a", "wild_ox": "#3c2820", "barrow_viper": "#4a2c3c", "snow_wolf": "#24406c", "giant_spider": "#ff7050", "harpy": "#6c3418",
    "gem_moth": "#3a2a68", "will_o_wisp": "#143c44", "phoenix": "#641824", "elder_drake": "#ffd890", "rift_stalker": "#f08cf0", "astral_titan": "#4a48a8"}


class Zoom:
    """The canvas, everything k times as big about (x, y)."""
    def __init__(self, c, x, y, k):
        self.c, self.k = c, k
        c.body(x, y, sx=k, sy=k)

    def __getattr__(self, name):
        return getattr(self.c, name)

    def ball(self, x, y, rx, ry, col, **k):
        self.c.ball(x, y, rx * self.k, ry * self.k, col, **k)

    def limb(self, pts, col, **k):
        self.c.limb([(x, y, r * self.k) for x, y, r in pts], col, **k)

    def curve(self, pts, col, **k):
        self.c.curve([(x, y, r * self.k) for x, y, r in pts], col, **k)


def ribbon(k, sign):
    main, accent = (tones(q) for q in RIBBONS[k])
    face = ramp(*[DISC[k]] * 5)

    def draw(c):
        for s in (-1, 1):  # the tails, notched
            c.plate([(s * 1, 11), (s * 9, 11), (s * 12, 2), (s * 8, 4), (s * 4.4, 2)], main, bevel=1, lift=-1)
            flat(c, [(s * 5, 9), (s * 7.4, 9), (s * 9, 4.6), (s * 6.6, 5)], accent, 2)
        x0, y0, n = 0, 18.4, 14
        P = lambda a, r: (x0 + math.cos(a) * r, y0 + math.sin(a) * r)
        for i in range(n):  # pleats, every other one in shade
            a, w = math.tau * i / n + math.pi / 2, math.pi / n
            c.plate([P(a - w, 6), P(a - w, 11), P(a, 12.4), P(a + w, 11), P(a + w, 6)], main, bevel=.5, lift=-(i % 2), edge=0)
        c.ball(x0, y0, 9.4, 9.4, accent)
        c.ball(x0, y0, 8.4, 8.4, face, edge=0)
        sign(Zoom(c, x0, y0, 1.16))
        c.body()
    return plain(draw)


SIGNS = {f.__name__: f for f in (cave_hound, troll_digger, old_mossback, straw_dummy, wooden_dummy, armoured_dummy, chicken, goblin, bandit, skeleton, troll, wyvern, stone_golem, wraith,
                                 frost_giant, field_cow, wild_ox, barrow_viper, snow_wolf, giant_spider, harpy, gem_moth, will_o_wisp, phoenix, elder_drake, rift_stalker, astral_titan)}
ICONS = {"ribbon_" + k: ribbon(k, SIGNS[k]) for k in RIBBONS}
