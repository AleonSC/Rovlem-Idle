"""New shop goods for the mockup: 32 x 32, in the beasts' clay (Tools/ArtGen/art/beasts/clay.py) as the Hunter's gear is.
Each is a thing that could stand on the shelf: no plus signs, stars or arrows floating over it."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path[:0] = [os.path.join(ROOT, "Tools", "ArtGen")]
from art.beasts.clay import ramp  # noqa: E402
from art.hunter import GOLD, ROPE, icon  # noqa: E402

METAL = {
    "bronze": ramp("#3e1f12", "#7a4420", "#b8742e", "#e2a852", "#ffe2a0"),
    "iron": ramp("#23262e", "#4a505c", "#7c8590", "#b2bac2", "#eef2f4"),
    "steel": ramp("#26304a", "#50668a", "#8aa6c4", "#c4d8ea", "#ffffff"),
    "duskite": ramp("#231440", "#4a2e80", "#7c54c0", "#b08ae8", "#e6d0ff"),
    "starsteel": ramp("#0e3c4c", "#1f7c88", "#4cc4c4", "#9cf0e4", "#f0fffa"),
}
WOOD = ramp("#2e1a12", "#5c3820", "#8c5a30", "#b88248", "#e0b070")
PALE = ramp("#4a2e1c", "#7e5430", "#b4824a", "#dcb074", "#f6dca8")
LEATHER = ramp("#24140f", "#4a2c20", "#70462f", "#9a6844", "#c89468")
PAPER = ramp("#6c5238", "#a88a5e", "#dcc494", "#f4e6c0", "#fffbe8")
RED = ramp("#380c14", "#6a1820", "#a02c30", "#d05448", "#f49880")
BLUE = ramp("#101a3a", "#203664", "#345c98", "#5c8cc8", "#a4ccf4")
GREEN = ramp("#0e2a1e", "#1e4a30", "#347248", "#5ca464", "#a8dc94")
CLOTH = ramp("#4a3420", "#7c5c38", "#b08c58", "#d8b880", "#f4e0b0")
DARK = "#1c120e"


def shaped(c, pts, nx, ny, col, **k):
    """A polygon with a normal of its own: nx, ny are numbers or f(X, Y), so a book's spine or a drum is round one way only."""
    m = c._cover(np.asarray(c._mask(pts)) > 127)
    X, Y = c._mid(c.X), c._mid(c.Y)
    a = nx(X, Y) if callable(nx) else np.full(X.shape, float(nx))
    b = ny(X, Y) if callable(ny) else np.full(X.shape, float(ny))
    z = np.sqrt(np.clip(1 - a * a - b * b, .02, 1))
    return c._lay(m, np.stack([a, b, z], -1), col, **k)


def box(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def roll(x, r, k=.95):
    """The normal of an upright tube round x."""
    return lambda X, Y: np.clip((X - x) / r, -1, 1) * k


# ---- Upgrades ----

def hammer(metal):
    """A smith's hammer: a square striking face, a blunt wedge at the back, a leather grip. The better metals get a gold collar, then a lit rune."""
    m = METAL[metal]
    ux, uy, vx, vy = .60, .80, .80, -.60
    ox, oy = 2.6, 21.2
    P = lambda a, b: (ox + vx * a + ux * b, oy + vy * a + uy * b)

    def draw(c):
        c.limb([(-10, 3.6, 1.7), (2.6, 21, 1.6)], WOOD)
        c.limb([P(0, 5) + (1.7,), P(0, 7.4) + (1.6,)], WOOD, lift=1)
        c.limb([(-11, 2.6, 2.2), (-6, 9.4, 2)], LEATHER)
        for t in (0, 1, 2):
            x, y = -10.2 + t * 1.9, 3.8 + t * 2.5
            c.carve([(x - 1.2, y + 1), (x + 1.4, y - .8)], 1)
        c.plate([P(-8, 4.8), P(5, 4.8), P(10.6, 1), P(10.6, -3), P(5, -5), P(-8, -5)], m, bevel=2)
        shaped(c, [P(-8, 4.6), P(4.8, 4.6), P(9.6, 1.4), P(9.6, .4), P(4.6, 2), P(-8, 2)], .1, .75, m, lift=1, edge=0)  # the lit top
        c.plate([P(-11, 5.8), P(-7.6, 5.8), P(-7.6, -6), P(-11, -6)], m, bevel=1.2, lift=1)  # the face
        if metal in ("steel", "duskite", "starsteel"):
            c.plate([P(-1.7, 5.4), P(1.7, 5.4), P(1.7, -5.6), P(-1.7, -5.6)], GOLD, bevel=1)
        if metal in ("duskite", "starsteel"):
            c.dots([P(-4.4, -.6), P(-4.4, -2), P(-5.8, -2)], "#ffffff" if metal == "starsteel" else "#ffb0f4", lit=True)
    return icon(draw)


def encyclopedia(c):
    """Three volumes of the set, gold on their spines, one for every letter."""
    def book(x, w, h, col, label):
        shaped(c, box(x - w + 1, h - 1, x + w - 1, h + 1.2), 0, .7, PAPER, lift=-1)
        shaped(c, box(x - w, 1.4, x + w, h), roll(x, w), 0, col)
        for y in (4, h - 3.4):
            shaped(c, box(x - w, y, x + w, y + 1.2), roll(x, w), .1, GOLD, edge=0)
        shaped(c, box(x - w + .6, h - 10.4, x + w - .6, h - 5.6), roll(x, w, .8), 0, label, edge=1)
        c.line([(x - 1.2, h - 7.4), (x + 1.2, h - 7.4)], GOLD[3])
        c.line([(x - .6, h - 9), (x + .8, h - 9)], GOLD[3])
    book(7.2, 3.9, 23.6, RED, DARKR)
    book(-9, 4.1, 26, BLUE, DARKB)
    book(-.8, 4.2, 28.6, GREEN, DARKG)


DARKR, DARKB, DARKG = (ramp(a, b, d, e, f) for a, b, d, e, f in (
    ("#20060c", "#340a12", "#4c1218", "#6a1c20", "#8c3030"), ("#080e24", "#101a38", "#182850", "#24386c", "#345088"), ("#061610", "#0c2618", "#143824", "#1e4c30", "#2c6440")))


def treatise(c):
    """One great tome: gold corners, a lit gem in its middle, a clasp and a ribbon."""
    shaped(c, [(-9, 1.4), (12.8, 1.4), (12.8, 25), (-9, 25)], .1, -.5, RED)  # the back board
    shaped(c, [(-9, 2.6), (11.8, 2.6), (11.8, 25.6), (-9, 25.6)], 0, .3, PAPER)  # the pages, down the side and along the foot
    for y in range(7, 25, 3):
        c.dots([(9.4, y), (10.4, y), (11.4, y)], PAPER[1])
    for x in range(-8, 10, 1):
        c.dot(x, 3.6, PAPER[1])
    c.limb([(3.4, 5, 1.2), (3.6, 1.4, 1.2)], BLUE, lift=1, edge=0)  # the ribbon
    c.plate([(-12, 5), (8.6, 5), (8.6, 29.6), (-12, 29.6)], RED, bevel=1.8, tex=.08, cell=2)
    shaped(c, box(-12.8, 4.8, -8.8, 29.8), roll(-10.8, 2.4), 0, RED)  # the spine
    for y in (8, 14.6, 21, 26):
        shaped(c, box(-12.8, y, -8.8, y + 1.3), roll(-10.8, 2.4), .2, GOLD, edge=0)
    for a, b, k, t in ((8.8, 29.8, -1, -1), (8.8, 4.8, -1, 1), (-7.8, 29.8, 1, -1), (-7.8, 4.8, 1, 1)):
        c.plate([(a, b), (a + k * 5, b), (a, b + t * 5)], GOLD, bevel=.9)
    c.plate([(.5, 24.4), (5.4, 17.4), (.5, 10.4), (-4.4, 17.4)], GOLD, bevel=1.2)
    c.plate([(.5, 21.6), (3.5, 17.4), (.5, 13.2), (-2.5, 17.4)], ramp("#3a0c4c", "#7a2098", "#c050d8", "#f0a0f8", "#ffffff"), bevel=1.2, edge=0)
    c.dots([(-.4, 18.6)], "#ffffff", lit=True)
    c.limb([(7.4, 17.4, 1.6), (12.4, 17.4, 1.5)], GOLD)  # the clasp


def thrift(c):
    """A mended sack with the makings still in it: a log, an ore lump and a sprig over the rim, a green patch sewn on."""
    c.limb([(-5.4, 18, 3), (-8, 27.4, 3)], WOOD)
    c.ball(-8.4, 28, 3, 2.4, PALE, deg=16)
    c.dots([(-9, 27.6), (-8, 28.4)], PALE[1])
    c.plate([(0, 18), (-1.6, 25), (1.6, 28.6), (6, 27.6), (7.6, 23), (6, 18)], ramp("#2c2a34", "#4e4c5a", "#76748a", "#a4a4b8", "#dcdce8"), bevel=1.8)
    c.dots([(2, 25), (3, 25), (2, 24), (4.6, 23), (0.6, 22.4)], "#f0a050")
    c.dots([(2, 26), (4.6, 24)], "#ffd890")
    c.limb([(8, 19, 1.4), (11, 26, .5)], GREEN)
    c.ball(12, 24, 2.4, 1.3, GREEN, deg=30)
    c.ball(9.4, 27, 1.4, 2.6, GREEN, deg=-10, lift=1)
    c.plate([(-10, 17), (10, 17), (13, 10), (13.4, 5), (11, 1.4), (-11, 1.4), (-13.4, 5), (-13, 10)], CLOTH, bevel=3.4, tex=.16, cell=2)
    c.limb([(-10.6, 19, 2), (0, 17.8, 2.1), (10.6, 19, 2)], CLOTH, lift=1)  # the rolled rim
    c.limb([(-10, 15.4, .9), (0, 14.4, .9), (10, 15.4, .9)], ROPE)
    c.carve([(-7, 13), (-9, 7)], 1)
    c.carve([(9, 13), (10.4, 8)], 1)
    c.plate([(-4.4, 11.8), (4.4, 12.4), (5, 4), (-4, 3.6)], GREEN, bevel=1)
    for x, y in ((-5, 10), (-5, 7.6), (-4.8, 5.2), (5, 10.6), (5.4, 8), (5.6, 5.4), (-2.6, 12.6), (0, 12.8), (2.6, 13), (-2, 3), (.6, 3), (3.2, 3.2)):
        c.dot(x, y, PAPER[3])


def surplus(c):
    """A crate packed past its rim: bars, a loaf and a bottle on straw."""
    straw = ramp("#5c4010", "#94701c", "#cca032", "#f0cc60", "#fff0a8")
    c.plate([(-12, 15), (-9, 20), (-3, 18), (4, 20), (9, 18), (12, 15)], straw, bevel=1.4, tex=.5, cell=2, lift=-1)
    # the bottle
    glass = ramp("#3a0c1c", "#741a34", "#b83454", "#ec7088", "#ffd0d4")
    c.ball(8, 19.4, 4.2, 4.6, glass)
    c.limb([(8, 23, 1.5), (8, 27, 1.4)], ramp("#3a5060", "#6c8c9c", "#a4c4d0", "#d8ecf0", "#ffffff"))
    c.limb([(8, 28.4, 1.6), (8, 29.4, 1.4)], PALE)
    # two bars, one across the other
    bar = METAL["steel"]
    for x, y in ((-6.6, 17.4), (-4.4, 22)):
        c.plate([(x - 6.6, y - 2), (x + 6.6, y - 2), (x + 4.8, y + 2), (x - 4.8, y + 2)], bar, bevel=1)
        shaped(c, [(x - 4.8, y + 1.2), (x + 4.8, y + 1.2), (x + 4, y + 3), (x - 4, y + 3)], 0, .75, bar, lift=1, edge=0)
    c.ball(-3, 27, 5, 2.7, ramp("#5c2c10", "#98541c", "#d48a34", "#f4bc68", "#ffe8b4"), deg=8)
    for x in (-5, -2.4, .2):
        c.carve([(x - .6, 28), (x + .8, 29.6)], 2)
    # the crate
    shaped(c, box(-13, 1.4, 13, 15.4), 0, 0, WOOD, lift=-2)
    for i, y in enumerate((1.4, 6.2, 11)):
        c.plate(box(-13.4, y, 13.4, y + 4.3), PALE, bevel=1, tex=.22, cell=3, seed=i)
    for x in (-11.6, 11.6):
        c.plate(box(x - 2, 1.4, x + 2, 16), WOOD, bevel=1.1, lift=1)
        c.dots([(x - .4, 3.6), (x - .4, 8.4), (x - .4, 13.2)], METAL["iron"][3])


def abundance(c):
    """The horn of plenty: Surplus past its cap."""
    horn = ramp("#3c2210", "#74481c", "#b07a34", "#dcae5c", "#f8dc98")
    c.curve([(-4, 27.6, .8), (-8, 29, 1.6), (-12, 25.6, 2.6), (-11.6, 19, 4), (-7, 13, 5.8), (-1, 10.4, 7.4)], horn, tex=.1, cell=2)
    for p in (((-14.6, 27), (-11, 23.4)), ((-15.4, 21.4), (-8.4, 21)), ((-14, 15.4), (-7.6, 18.6)), ((-10.4, 9.4), (-5.4, 18.4)), ((-6.4, 5), (-2, 17.4))):
        c.carve(p, 1)
    c.ball(1.4, 10.4, 3.6, 8.4, GOLD, deg=8)
    c.ball(2.2, 10.4, 2.6, 7, ramp("#140a06", "#1e100a", "#2c1810", "#3c2216", "#503020"), deg=8, edge=0)
    wheat = ramp("#6a4a10", "#a87c1c", "#e0b838", "#f8dc70", "#fff6b8")
    for x, y in ((8.6, 24), (12.4, 21.4)):
        c.limb([(4, 12, .7), (x - 1, y - 3, .7)], wheat, edge=0)
        c.limb([(x - 1.6, y - 4, 1.5), (x + .6, y + 1.6, 1)], wheat, tex=.4, cell=1)
    c.ball(5.4, 15.4, 3.8, 3.8, ramp("#5c3408", "#a86410", "#ec9c28", "#fcc860", "#fff0b0"))
    for x, y in ((11, 13.4), (13, 10.6), (9.4, 10.6), (11.4, 8)):
        c.ball(x, y, 1.9, 1.9, ramp("#24103c", "#4c2478", "#8044b4", "#b480e0", "#f0d8ff"))
    c.ball(5.2, 6.4, 4.8, 4.8, RED)
    c.limb([(5.4, 10.6, .7), (6.2, 12.6, .6)], WOOD)
    c.ball(8, 12.2, 1.9, 1, GREEN, deg=20, lift=1)
    c.ball(11.6, 3.8, 2.7, 2.5, GREEN, lift=1)
    c.dots([(3.4, 8.4), (3.4, 7.4)], "#ffd8c8")


# ---- Crew ----

def bust(c, cloth, skin, vest=None):
    c.plate([(-13, 1.2), (-12, 6), (-7, 9.4), (7, 9.4), (12, 6), (13, 1.2)], cloth, bevel=2.8)
    if vest:
        for s in (-1, 1):
            c.plate([(s * 3, 9), (s * 6.4, 9), (s * 7.4, 1.2), (s * 4.4, 1.2)], vest, bevel=.9)
    c.limb([(0, 7.4, 3), (0, 11, 3)], skin, lift=-1)
    c.plate([(-4.6, 9.8), (0, 5.4), (4.6, 9.8), (2, 10.4), (0, 8), (-2, 10.4)], cloth, bevel=.6, lift=1)
    for s in (-1, 1):
        c.ball(s * 7, 16, 1.7, 2.1, skin)
    c.ball(0, 16.2, 7, 7.2, skin)


def face(c, skin, brow, mouth=True):
    for s in (-1, 1):
        x = -3 if s < 0 else 2
        c.dots([(x + .5, 16.4), (x + .5, 15.4)], DARK)
        c.dots([(x + .5 + s * .5 - .5, 18.4), (x + .5 + s * .5 + .5, 18.4)], brow)
    c.dots([(0, 14.4), (.9, 14.4)], skin[1])
    blush = tuple(int(a * .72 + b * .28) for a, b in zip(skin[2], (236, 80, 60)))
    c.dots([(-4.6, 13.6), (-3.6, 13.6), (3.6, 13.6), (4.6, 13.6)], blush)
    if mouth:
        c.dots([(-.9, 11.6), (0, 11.6), (.9, 11.6), (-1.9, 12.6), (1.9, 12.6)], tuple(int(a * .8) for a in skin[0]))


SKIN = {k: ramp(*v) for k, v in {
    "fair": ("#6c3c34", "#a86c54", "#e4b08c", "#f8d4b4", "#fff0dc"), "tan": ("#5a3024", "#94603c", "#d09c70", "#ecc498", "#fce4c4"),
    "olive": ("#4a281c", "#805034", "#c08c62", "#e0b48a", "#f4d8b4"), "brown": ("#3c1e16", "#6c3c28", "#a86c48", "#cc946c", "#ecc09c")}.items()}


def worker2(c):
    """Green: a cheerful lad, a flat cap with a feather."""
    s, hair = SKIN["tan"], ramp("#2c160c", "#4c2814", "#7a4422", "#a86838", "#d09860")
    hat = ramp("#38240f", "#604218", "#8e682c", "#b89048", "#e0c07c")
    bust(c, GREEN, s, LEATHER)
    for k in (-1, 1):
        c.limb([(k * 6.6, 21, 1.8), (k * 6.8, 17.6, 1.2)], hair)
    face(c, s, hair[1])
    c.limb([(8, 22, 1), (12, 29, .6)], RED)
    c.ball(-.4, 23, 8.6, 5.4, hat)
    c.limb([(-8.6, 20.4, 1.3), (0, 19.6, 1.4), (9.4, 20.8, 1.3)], hat, lift=-1)


def worker3(c):
    """Blue: a grey-bearded old hand in a knitted cap."""
    s, hair = SKIN["olive"], ramp("#4c4a54", "#7c7a84", "#acaab0", "#d4d2d4", "#f8f6f4")
    hat = ramp("#24202a", "#403a46", "#625c66", "#8c8690", "#bcb8c0")
    bust(c, BLUE, s)
    c.plate([(-7.4, 17), (-5, 13.6), (0, 14), (5, 13.6), (7.4, 17), (6.4, 9), (0, 4.6), (-6.4, 9)], hair, bevel=1.8, tex=.3, cell=2)
    face(c, s, hair[3], mouth=False)
    c.line([(-2, 11), (1, 11)], "#5c2418")
    c.ball(0, 23.4, 7.8, 5.6, hat)
    c.limb([(-7.4, 20.6, 1.7), (0, 19.8, 1.7), (7.4, 20.6, 1.7)], hat, lift=1)
    for x in (-6, -3, 0, 3, 6):
        c.carve([(x, 21.6), (x, 19)], 1)
    c.ball(0, 29, 1.7, 1.6, hat, lift=1)


def worker4(c):
    """Orange: a black moustache, a bandana and a gold earring."""
    s, hair = SKIN["brown"], ramp("#0e0a0c", "#1c1518", "#322830", "#52464e", "#847680")
    cloth = ramp("#4a1c0a", "#8a3e14", "#c86c28", "#f0a050", "#ffd89c")
    bust(c, cloth, s, ramp("#2a2420", "#4a403a", "#6e6258", "#968a7c", "#c4b8a8"))
    face(c, s, hair[0], mouth=False)
    c.dots([(x, y) for x, y in ((-4.5, 13.5), (-4.5, 12.5), (-3.5, 11.5), (-2.5, 11.5), (-1.5, 11.5), (-2.5, 12.5), (-1.5, 12.5), (-.5, 12.5), (.5, 12.5), (1.5, 12.5), (2.5, 12.5),
                              (1.5, 11.5), (2.5, 11.5), (3.5, 11.5), (4.5, 12.5), (4.5, 13.5))], hair[1])
    hat = ramp("#26242c", "#403e4a", "#5e5c6c", "#8a889a", "#c0bece")
    c.limb([(7, 20.6, 1.4), (10.6, 17, .8)], hat)
    c.ball(0, 22.2, 7.8, 5.4, hat)
    c.dots([(-4, 23), (-1, 25), (2.4, 22.4), (4.6, 24), (-1.4, 21)], "#f0e4cc")
    c.limb([(-7.2, 19.8, 1), (0, 19, 1), (7.2, 19.8, 1)], hat, lift=-1)
    c.dots([(-7.4, 13.4), (-7.4, 12.6)], GOLD[3])


def worker5(c):
    """Purple: a red braid under a wide straw hat."""
    s, hair = SKIN["fair"], ramp("#4a140a", "#8a2e12", "#c85a24", "#f08c44", "#ffc484")
    hat = ramp("#5c4014", "#947024", "#ccA044".lower(), "#ecc970", "#fff0b4")
    cloth = ramp("#24103a", "#46246a", "#6c4094", "#9a6cc0", "#d0a8ec")
    c.ball(0, 17, 8.4, 7.4, hair, lift=-1)
    bust(c, cloth, s)
    c.limb([(-6.4, 20, 2), (-7.2, 15, 1.4)], hair)
    for i, y in enumerate((14, 10.6, 7.4, 4.6)):
        c.ball(7.6 + (i % 2) * .4, y, 2.3 - i * .2, 2.1, hair)
    c.limb([(7.8, 2.9, 1), (7.8, 2, 1)], GOLD)
    face(c, s, hair[1])
    c.ball(0, 20.8, 13.4, 2.7, hat, tex=.14, cell=2)
    c.ball(0, 24.4, 6.8, 5, hat)
    c.limb([(-6.4, 22, 1), (0, 21.4, 1), (6.4, 22, 1)], cloth, lift=1, edge=0)


def foreman(c):
    """The yellow hat of the scenes, a big moustache and the day's list."""
    s, hair = SKIN["tan"], ramp("#2c160c", "#4c2814", "#7a4422", "#a86838", "#d09860")
    hat = ramp("#6a4208", "#a87014", "#e4b030", "#fcd868", "#fff8c0")
    c.xf = lambda x, y: (x - 3, y)
    bust(c, ramp("#1c2430", "#344250", "#526474", "#7c90a0", "#b4c4d0"), s)
    for k in (-1, 1):
        c.limb([(k * 6.6, 20, 1.6), (k * 6.8, 17, 1.1)], hair)
    face(c, s, hair[1], mouth=False)
    c.dots([(x + .5, 12.5) for x in range(-4, 4)] + [(x + .5, 11.5) for x in range(-5, 5) if x not in (-1, 0)] + [(-4.5, 10.5), (4.5, 10.5)], hair[1])
    c.dots([(-2.5, 12.5), (-1.5, 12.5), (1.5, 12.5)], hair[2])
    c.ball(0, 23.4, 8, 6, hat)
    c.limb([(0, 29, 1.1), (0, 22, 1.1)], hat, lift=1, edge=0)
    c.limb([(-9.4, 20.6, 1.4), (0, 19.8, 1.5), (9.4, 20.6, 1.4)], hat, lift=0)
    c.xf = None
    c.plate(box(4.4, 1.2, 14.4, 14), LEATHER, bevel=1, lift=1)
    shaped(c, box(5.8, 2.4, 13, 12.4), 0, .2, PAPER)
    c.limb([(7.8, 13.4, 1.1), (11, 13.4, 1.1)], GOLD)
    for y in (10, 7.6, 5.2):
        c.line([(8.6, y), (11.8, y)], PAPER[0])
        c.dot(6.8, y, "#3a8c44")


def drill(c):
    """The crew's drum: red, roped in gold, its sticks across the skin."""
    shaped(c, box(-12, 4, 12, 17), roll(0, 12.2), 0, RED)
    c.ball(0, 4.4, 12, 3, GOLD)
    m = c.ball(0, 6.2, 12, 3, RED, edge=0)
    shaped(c, box(-12, 6, 12, 17), roll(0, 12.2), 0, RED, edge=0)
    del m
    z = [(-11.6, 15), (-8, 5), (-4, 14), (0, 3.6), (4, 14), (8, 5), (11.6, 15)]
    for d in (0,):
        c.line([(x, y + d) for x, y in z], PAPER[3])
    c.ball(0, 17, 13, 4.4, GOLD)
    c.ball(0, 18.4, 12, 3.6, PAPER, edge=0, tones=(-.9, -.2, .3, .72))
    for s in (-1, 1):
        c.limb([(s * 12.6, 27, .9), (-s * 4, 18.6, .8)], PALE)
        c.ball(-s * 4.6, 18.4, 1.7, 1.5, PALE, lift=1)


# ---- Gear ----

def gloves(col, trim, mark):
    """The level 99 gloves: a pair in the trade's colour, thumbs out, gold cuffs and the trade's badge on the front one."""
    def one(c, x, y, s, lift):
        """s: which side the thumb is on."""
        for i, h in ((-4.6, 19), (-1.6, 21.6), (1.5, 21.2), (4.5, 18.4)):
            c.limb([(x - s * i * .9, y + 11, 1.6), (x - s * i * 1.06, y + h, 1.6)], col, lift=lift)
        c.limb([(x + s * 4, y + 8, 2.4), (x + s * 8.4, y + 13.6, 1.8)], col, lift=lift)
        c.plate([(x - 6, y + 14), (x + 6, y + 14), (x + 6, y + 8), (x + 5, y + 5), (x - 5, y + 5), (x - 6, y + 8)], col, bevel=2.4, lift=lift)
        shaped(c, [(x - 5.4, y + 6.6), (x + 5.4, y + 6.6), (x + 6.8, y), (x - 6.8, y)], roll(x, 7.6), .15, GOLD, lift=lift)
        c.carve([(x - 6, y + 4.8), (x + 6, y + 4.8)], 1)

    def draw(c):
        one(c, 5.6, 5, 1, -1)
        one(c, -4.4, 1.4, -1, 0)
        c.ball(-4.4, 12, 3.9, 3.9, GOLD)
        c.ball(-4.4, 12, 2.9, 2.9, trim, edge=0)
        c.dots([(-4.4 + x, 12 + y) for x, y in mark], DARK)
    return icon(draw)


MARK = {"hammer": [(-1.6, 1.2), (-.6, 1.2), (.4, 1.2), (1.4, 1.2), (-.1, .2), (-.1, -.8), (-.1, -1.8)]}


def outfit_smithing(c):
    """The smith's outfit on a wooden stand: a peaked cap, rolled sleeves, a long leather apron with tongs in its loop, boots under it."""
    cap, tunic = ramp("#4c1a0c", "#8c3a18", "#cc6430", "#f0985c", "#ffd0a0"), ramp("#1c1e2c", "#363a50", "#565c78", "#828aa4", "#b8c0d4")
    boot = ramp("#140e0c", "#2e2019", "#4c382a", "#725642", "#9c8068")
    c.limb([(0, 18, 1.4), (0, 27, 1.4)], WOOD)  # the stand
    for s in (-1, 1):
        c.limb([(s * 3.6, 8, 2.6), (s * 3.8, 4, 2.4)], tunic, lift=-1)
        c.limb([(s * 3.9, 4.4, 2.2), (s * 3.9, 3, 2.1), (s * 5.6, 2.6, 1.6)], boot)
        c.plate([(s * 4, 20.6), (s * 8, 19.6), (s * 11.6, 13), (s * 7.4, 11)], tunic, bevel=1.8)
        c.plate([(s * 11.8, 14), (s * 12.4, 12.6), (s * 7.4, 10), (s * 6.6, 11.6)], tunic, bevel=.8, lift=1)  # rolled cuffs
    c.plate([(-6, 21), (-2.6, 21.4), (0, 18.6), (2.6, 21.4), (6, 21), (7, 7), (-7, 7)], tunic, bevel=2.2)
    c.plate([(-3.8, 17.4), (3.8, 17.4), (5.4, 12), (6.2, 4.6), (-6.2, 4.6), (-5.4, 12)], LEATHER, bevel=1.3, lift=1)  # the apron
    for s in (-1, 1):
        c.limb([(s * 3.4, 17, .8), (s * 3.4, 21, .8)], LEATHER)
    c.limb([(-6, 11.6, 1), (6, 11.6, 1)], cap)
    c.plate(box(-1.6, 10.2, 1.8, 13.2), GOLD, bevel=.8)
    c.limb([(3.8, 11, .6), (3.4, 6.4, .6)], METAL["iron"], lift=1)  # tongs
    c.limb([(-6.4, 27, 1.6), (6.4, 27, 1.6)], cap, lift=-1, edge=0)
    c.ball(0, 27.6, 6.6, 3.6, cap)
    c.limb([(-6, 25.2, 1), (2, 24.6, 1.1), (9, 24.4, 1)], cap, lift=-1)
    c.limb([(-5.4, 26.4, .6), (5.4, 26.2, .6)], GOLD, edge=0)


SMITH = ramp("#2a1812", "#56382a", "#845a42", "#b08260", "#dcb490")
EMBER = ramp("#6a2410", "#a8441c", "#e07838", "#fcac6c", "#ffdcb4")

ICONS = {
    **{"Upgrades/smithing_tool_" + m: hammer(m) for m in METAL},
    **{"Upgrades/" + k: icon(f) for k, f in (("knowhow", encyclopedia), ("treatise", treatise), ("thrift", thrift), ("surplus", surplus), ("abundance", abundance),
                                            ("worker2", worker2), ("worker3", worker3), ("worker4", worker4), ("worker5", worker5), ("foreman", foreman), ("drill", drill))},
    "Items/gloves_smithing": gloves(SMITH, EMBER, MARK["hammer"]), "Items/outfit_smithing": icon(outfit_smithing),
}
