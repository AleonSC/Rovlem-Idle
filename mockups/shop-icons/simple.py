"""Second round: the same shading, easier to read. Three tones and no texture, big shapes, one accent each.
A: the first round's ideas with fewer parts. B: one bold object for each."""
import numpy as np

from icons import DARK, box, roll, shaped
from art.beasts.clay import CX, GROUND, Clay, ramp
from art.hunter import Icon

WOOD = ramp("#3a2014", "#74451f", "#a86a34", "#cf9450", "#f0c484")
PALE = ramp("#50321c", "#96632f", "#cb9048", "#ebbd78", "#fbe2b0")
GOLD = ramp("#5a3410", "#b0741c", "#e8b038", "#ffdc74", "#fff6c8")
RED = ramp("#4a0e14", "#8c1f24", "#c83c38", "#ee7058", "#ffc0a4")
SEA = ramp("#142450", "#264a8c", "#3f78c4", "#74acec", "#c4e2ff")
LEAF = ramp("#123420", "#26663a", "#44984e", "#7cc868", "#c4f0a0")
PLUM = ramp("#2a1244", "#542880", "#8448b4", "#b47ce0", "#e8c8ff")
CREAM = ramp("#7a6040", "#c8a874", "#f0dcac", "#fff4d4", "#ffffff")
SACK = ramp("#5a4024", "#a07a46", "#d0a868", "#ecd09a", "#fff0cc")
HIDE = ramp("#321c12", "#6c4228", "#9c6640", "#c89062", "#ecc49c")
PINK = ramp("#7a2c44", "#c4607c", "#f09aac", "#ffc8d0", "#fff0f0")
SKIN = ramp("#6c3c28", "#bc8058", "#eab48c", "#fbd4b0", "#fff0dc")
BROWN = ramp("#4a2818", "#80503a", "#b47c54", "#d8a47c", "#f4d0ac")
EMBER = ramp("#5c2008", "#b04c1c", "#ec7c34", "#ffb06c", "#ffe0bc")
GREY = ramp("#2c2c38", "#5c5e70", "#8e92a4", "#c0c4d0", "#f0f2f6")
WHITE = ramp("#6c6c7c", "#b4b6c4", "#e8e8ee", "#ffffff", "#ffffff")
SLATE = ramp("#1e2436", "#3c4860", "#62748e", "#94a8c0", "#ccdcea")
METALS = {"bronze": ramp("#4a2412", "#94541f", "#d08a3a", "#f4c070", "#ffeabc"), "iron": ramp("#2a2e38", "#646c7a", "#9ca4b0", "#d4dae0", "#ffffff"),
                 "steel": ramp("#2a3c5c", "#6484ac", "#a4c0dc", "#e0eefa", "#ffffff"), "duskite": ramp("#2a1650", "#5c3a9c", "#9068d8", "#c4a0f8", "#f0e0ff"),
                 "starsteel": ramp("#0e4454", "#249098", "#5cd8d0", "#b0f8ec", "#ffffff")}


class Plain(Clay):
    """Clay in three flat tones: no texture, a soft contact shadow."""
    def _lay(self, m, n, col, **k):
        k["tex"] = 0
        k.setdefault("tones", (-9, .08, .82, 9))
        return super()._lay(m, n, col, **k)


def plain(draw):
    def make():
        c = Plain(seed=3)
        draw(c)
        return c.finish(under=False).crop((CX - 16, GROUND - 32, CX + 16, GROUND))
    return Icon(make)


def oval(c, x, y, rx, ry, col, tone):
    """A flat ellipse in one tone."""
    X, Y = c._mid(c.X), c._mid(c.Y)
    m = ((X - x) / rx) ** 2 + ((Y - y) / ry) ** 2 <= 1
    c._lay(m, np.dstack([np.zeros_like(X), np.zeros_like(X), np.ones_like(X)]), col, lift=tone - 2, edge=0)


def flat(c, pts, col, tone=2, edge=0):
    shaped(c, pts, 0, 0, col, lift=tone - 2, edge=edge)


# ---- A: the same ideas, cleaned up ----

def hammer_a(metal):
    m, k = METALS[metal], .7071
    P = lambda a, b: (3 + k * a + k * b, 20 - k * a + k * b)

    def draw(c):
        c.limb([(-11, 5, 2.2), (4, 20, 2.2)], WOOD)
        c.plate([P(-11, 5.6), P(11, 5.6), P(11, -5.6), P(-11, -5.6)], m, bevel=1.6)
        c.carve([P(-6.6, 5), P(-6.6, -5)], 1)
        c.carve([P(6.6, 5), P(6.6, -5)], 1)
    return plain(draw)


def books_a(c):
    for x, w, h, col in ((-9.5, 4.5, 24, SEA), (0, 5, 29, LEAF), (9.5, 4.5, 26, RED)):
        shaped(c, box(x - w, 2, x + w, h), roll(x, w), 0, col)
        shaped(c, box(x - w, h - 7, x + w, h - 4), roll(x, w), 0, GOLD, edge=0)


def tome_a(c):
    flat(c, box(-10, 2, 12, 26), RED, 1)
    flat(c, box(-10, 3, 11, 26), CREAM, 2)
    flat(c, box(-10, 3, 11, 4), CREAM, 1)
    c.plate(box(-12, 6, 9, 30), RED, bevel=1.4)
    c.carve([(-7.5, 7), (-7.5, 29.5)], 1)
    c.plate([(1, 26), (7, 18), (1, 10), (-5, 18)], GOLD, bevel=1.6)


def sack(c, patch=True):
    c.plate([(-4, 20), (-8, 28), (-3, 26.4), (0, 29), (3, 26.4), (8, 28), (4, 20)], SACK, bevel=1.4)
    c.plate([(-4, 21), (4, 21), (10, 15), (13, 8), (11, 2), (-11, 2), (-13, 8), (-10, 15)], SACK, bevel=3.4)
    c.limb([(-5, 20.5, 1.5), (5, 20.5, 1.5)], RED)
    if patch:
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


def surplus_a(c):
    for x, y, r, col in ((-6, 20, 5, RED), (6, 20, 5, LEAF), (0, 24, 5.4, EMBER)):
        c.ball(x, y, r, r, col)
        c.dots([(x - 2, y + 2), (x - 3, y + 1)], col[4])
    crate(c, -13, 2, 13, 17)


def horn_a(c):
    c.curve([(-5, 28, .9), (-10, 27, 2.6), (-11, 20, 4.4), (-7, 14, 6.4), (0, 12, 8.4)], PALE)
    for p in (((-14.5, 23), (-7.6, 23.6)), ((-15, 15.6), (-7, 20.4)), ((-9, 7), (-3.6, 20))):
        c.carve(p, 1)
    c.ball(2, 12, 3.6, 9.4, GOLD, deg=6)
    for x, y, r, col in ((8, 18, 5, EMBER), (11.4, 9.4, 4, PLUM), (5, 7, 5.4, RED)):
        c.ball(x, y, r, r, col)
        c.dots([(x - 2, y + 2), (x - 1, y + 3)] if r > 4.5 else [(x - 1, y + 1)], col[4])


def head(c, skin, cloth, y=0):
    """A close-up: a big head, two eyes, a collar in the worker's colour."""
    c.plate([(-14, 1), (-12, 6), (-6, 8), (6, 8), (12, 6), (14, 1)], cloth, bevel=1.8)
    for s in (-1, 1):
        c.ball(s * 9, 13 + y, 2.2, 2.6, skin)
    c.ball(0, 14 + y, 9, 8.6, skin)
    for x in (-4, 3):
        flat(c, box(x - .5 + (x > 0) * .5, 12 + y, x + 1.5 + (x > 0) * .5, 15 + y), ramp(DARK, DARK, DARK, DARK, DARK))


def worker2_a(c):
    head(c, SKIN, LEAF)
    c.limb([(9, 23, 1.3), (12, 29, .9)], RED)
    c.plate([(-10, 20), (-9, 26), (-3, 29), (5, 28), (9, 24), (10, 20)], WOOD, bevel=2.4)
    c.limb([(-10.6, 19.6, 1.7), (11.6, 19.6, 1.7)], WOOD, lift=-1)


def worker3_a(c):
    head(c, BROWN, SEA)
    c.plate([(-10, 14), (-6, 11), (6, 11), (10, 14), (8, 5), (0, 1), (-8, 5)], WHITE, bevel=2)
    c.plate([(-9, 20), (-8, 26), (-3, 30), (3, 30), (8, 26), (9, 20)], GREY, bevel=2.4)
    c.limb([(-9, 19.6, 2), (9, 19.6, 2)], GREY, lift=1)


def worker4_a(c):
    skin = ramp("#3c1e14", "#7a4830", "#a86c48", "#cc946c", "#ecc09c")
    head(c, skin, EMBER)
    c.limb([(8, 21, 2.2), (13, 17, 1.2)], RED)
    c.plate([(-9.6, 18), (-9, 25), (-4, 29), (4, 29), (9, 25), (9.6, 18)], RED, bevel=2.4)
    for x, y in ((-5, 22), (0, 25), (5, 21)):
        flat(c, box(x, y, x + 2, y + 2), CREAM)


def worker5_a(c):
    hair = EMBER
    for s in (-1, 1):
        c.limb([(s * 8.6, 17, 2.6), (s * 10, 5, 2.4)], hair)
    head(c, SKIN, PLUM)
    c.ball(0, 25, 8, 5, GOLD)
    oval(c, 0, 20.4, 15, 3, GOLD, 2)
    oval(c, 0, 19.6, 15, 2.2, GOLD, 1)
    flat(c, box(-7.6, 22, 7.6, 24), PLUM)


def foreman_a(c):
    c.xf = lambda x, y: (x - 2, y)
    head(c, SKIN, SLATE)
    c.limb([(-4.6, 9.6, 1.3), (0, 10.6, 1.4), (4.6, 9.6, 1.3)], WOOD, lift=-1, edge=0)
    c.plate([(-9, 20), (-8, 26), (-3, 30), (3, 30), (8, 26), (9, 20)], GOLD, bevel=2.4)
    c.limb([(-11, 19.6, 1.6), (11, 19.6, 1.6)], GOLD, lift=-1)
    c.xf = None
    c.plate(box(4, 1, 15, 14), WOOD, bevel=.9)
    flat(c, box(6, 3, 13, 12), CREAM)
    for y in (9, 6):
        c.line([(7.5, y + .5), (11.5, y + .5)], WOOD[1])


def drum_a(c):
    shaped(c, box(-13, 5, 13, 19), roll(0, 13), 0, RED)
    c.ball(0, 5.5, 13, 3.4, GOLD, edge=0)
    shaped(c, box(-13, 7, 13, 19), roll(0, 13), 0, RED, edge=0)
    oval(c, 0, 7.4, 13, 3.4, RED, 2)
    shaped(c, box(-13, 7.4, 13, 19), roll(0, 13), 0, RED, edge=0)
    for a, b in (((-12.5, 18), (-6.5, 6)), ((-6.5, 6), (-.5, 18)), ((-.5, 18), (5.5, 6)), ((5.5, 6), (11.5, 18))):
        c.line([a, b], CREAM[3])
        c.line([(a[0] + 1, a[1]), (b[0] + 1, b[1])], CREAM[3])
    c.ball(0, 19, 14, 5, GOLD)
    oval(c, 0, 20, 12, 3.8, CREAM, 2)
    c.limb([(-3, 21, 1.6), (12, 29, 1.4)], PALE)


def outfit_a(c):
    for s in (-1, 1):
        c.plate([(s * 1, 9), (s * 6.4, 9), (s * 6.4, 1.4), (s * 1, 1.4)], HIDE, bevel=1.2, lift=-1)
        c.plate([(s * 5, 20), (s * 9, 19), (s * 14, 11), (s * 9, 8)], SLATE, bevel=1.6)
    c.plate([(-7, 20.4), (7, 20.4), (7.4, 7), (-7.4, 7)], SLATE, bevel=1.8)
    c.plate([(-4.6, 18), (4.6, 18), (6, 12), (6, 5), (-6, 5), (-6, 12)], HIDE, bevel=1.2, lift=0)
    flat(c, box(-7, 10, 7, 12), EMBER)
    c.plate([(-7, 24), (-6, 28), (-2, 30.4), (3, 30.4), (6.4, 28), (7, 24)], EMBER, bevel=1.8)
    c.limb([(-7.4, 23.4, 1.4), (10, 23.4, 1.4)], EMBER, lift=-1)


def glove(c, x=0, fingers=True):
    if fingers:
        for i, h in ((-6.4, 25), (-2, 28.4), (2.4, 28), (6.6, 24)):
            c.limb([(x + i, 14, 2.4), (x + i, h, 2.2)], HIDE)
    else:
        c.plate([(x - 8, 12), (x - 8.4, 23), (x - 5, 28.6), (x + 1, 30), (x + 6, 28), (x + 8, 22), (x + 8, 12)], HIDE, bevel=2.6)
    c.limb([(x + 7, 12, 3), (x + 12, 19, 2.4)], HIDE, edge=0 if not fingers else 1)
    c.plate([(x - 8.8, 17), (x + 8.8, 17), (x + 8.4, 9), (x - 8.4, 9)], HIDE, bevel=2.4, edge=0)
    c.plate([(x - 8, 10), (x + 8, 10), (x + 10, 2), (x - 10, 2)], GOLD, bevel=1.4)


def gloves_a(c):
    glove(c, -2)
    c.ball(-2, 15.6, 3.8, 3.8, EMBER)


# ---- B: one bold object ----

def hammer_b(metal):
    """Standing on its head's far side: upright, so every edge is straight."""
    m = METALS[metal]

    def draw(c):
        c.plate(box(-2.6, 2, 2.6, 20), WOOD, bevel=1.2)
        c.plate(box(-3.4, 2, 3.4, 9), HIDE, bevel=1.2, lift=-1)
        c.plate([(-13, 30), (6, 30), (14, 24), (14, 21), (6, 18), (-13, 18)], m, bevel=1.8)
        c.carve([(-8.5, 18.5), (-8.5, 29.5)], 1)
    return plain(draw)


def book_b(c):
    """An open book."""
    c.plate([(-15, 5), (0, 3), (15, 5), (15, 25), (0, 22), (-15, 25)], SEA, bevel=1.2)
    for s in (-1, 1):
        shaped(c, [(0, 6), (s * 6, 8.4), (s * 13, 8), (s * 13, 28), (s * 6, 28.4), (0, 25)], -.2 if s < 0 else .35, 0, CREAM, edge=1)
        for y in (23, 19, 15):
            c.line([(s * 3.5, y - .5), (s * 10.5, y + .5)], CREAM[1])
    c.line([(-.5, 6), (-.5, 24)], CREAM[0])
    c.plate([(5, 27.6), (9, 28.4), (9, 16), (7, 18), (5, 16)], RED, bevel=.6)


def scroll_b(c):
    """A rolled scroll in a red ribbon."""
    k = .7071
    P = lambda a, b: (k * a - k * b, 16 + k * a + k * b)
    c.plate([P(-14, 5.4), P(13, 5.4), P(13, -5.4), P(-14, -5.4)], CREAM, bevel=2.6)
    x, y = P(13, 0)
    c.ball(x, y, 2.6, 5.4, CREAM, deg=45)
    c.ball(x, y, 1.2, 3, CREAM, deg=45, lift=-2, edge=0)
    c.plate([P(-3, 6), P(2, 6), P(2, -6), P(-3, -6)], RED, bevel=1.4)
    c.ball(*P(-.5, -1), 4, 4, GOLD)


def pig_b(c):
    """A piggy bank."""
    for x in (-7, 5):
        c.limb([(x, 8, 2.6), (x, 3.6, 2.6)], PINK, lift=-1)
    c.limb([(12, 17, 1.2), (14.6, 20, 1)], PINK, lift=-1)
    c.ball(0, 15, 13, 9.6, PINK)
    c.plate([(-8, 22), (-9, 28.6), (-2.6, 25)], PINK, bevel=1, lift=-1)
    c.ball(-12, 14, 3, 3.8, PINK, lift=1)
    c.dots([(-12.5, 15.5), (-12.5, 13.5), (-12.5, 14.5)], PINK[0])
    flat(c, box(-8, 16, -6, 19), ramp(DARK, DARK, DARK, DARK, DARK))
    flat(c, box(-1, 22, 7, 23.4), PINK, 0)
    c.ball(3, 27, 4, 4, GOLD)
    flat(c, box(-1, 21.4, 7, 23.4), PINK, 0)


def crates_b(c):
    crate(c, -8, 17, 8, 30)
    crate(c, -8, 2, 8, 15)


def two_crates_b(c):
    crate(c, -10, 16, 6, 29)
    crate(c, -13, 2, 13, 15)


def pile_b(c):
    crate(c, -7, 17, 7, 30)
    crate(c, -15, 2, -1, 15)
    crate(c, 1, 2, 15, 15)


def hat(c, col, band, kind):
    c.xf = lambda x, y: (x + {"cap": -1}.get(kind, 0), y - {"cap": 4.6, "knit": 4, "straw": 1.4, "hard": 3.8}[kind])  # down on the shelf
    if kind == "cap":
        c.plate([(-12, 10), (-11, 18), (-4, 23), (5, 22), (11, 17), (12, 10)], col, bevel=3)
        c.limb([(-12, 9, 2.4), (14, 9, 2.4)], col, lift=-1)
    elif kind == "knit":
        c.plate([(-11, 11), (-10, 20), (-4, 26), (4, 26), (10, 20), (11, 11)], col, bevel=3)
        c.limb([(-11, 9, 3), (11, 9, 3)], col, lift=1)
        c.ball(0, 27, 3, 3, band)
    elif kind == "straw":
        oval(c, 0, 6.6, 15, 5, col, 1)
        oval(c, 0, 7.6, 15, 4.6, col, 2)
        c.plate([(-9, 9), (-8, 19), (-4, 23), (4, 23), (8, 19), (9, 9)], col, bevel=2.6)
        shaped(c, [(-9, 10), (9, 10), (8.8, 14), (-8.8, 14)], roll(0, 9), 0, band, edge=0)
    elif kind == "hard":
        c.plate([(-12, 9), (-11, 18), (-5, 25), (5, 25), (11, 18), (12, 9)], col, bevel=3)
        c.plate([(-2.4, 9), (-2.4, 27), (2.4, 27), (2.4, 9)], col, bevel=1, lift=1)
        c.limb([(-13, 8, 2.2), (13, 8, 2.2)], col, lift=-1)


def hat2(c):
    c.limb([(5, 14.4, 1.8), (11, 24.4, 1)], RED)
    hat(c, LEAF, None, "cap")


def whistle_b(c):
    """A brass whistle."""
    c.limb([(-13, 27, 1.5), (-9, 24, 1.5), (-7, 20, 1.4)], RED)
    c.plate([(-6, 21), (15, 21), (15, 14), (-2, 12)], GOLD, bevel=1.4)
    c.ball(-4, 12, 9.6, 9.6, GOLD)
    c.ball(-4, 12, 4, 4, ramp("#2c1808", "#4a2a0c", "#6a4012", "#8c5a1c", "#a87430"))
    flat(c, box(4, 18, 9, 21), GOLD, 0)


def shirt_b(c):
    """The tunic and its apron alone, filling the frame."""
    for s in (-1, 1):
        c.plate([(s * 6, 28), (s * 10, 27), (s * 15, 17), (s * 9, 13)], SLATE, bevel=1.8)
    c.plate([(-9, 28), (-4, 29.4), (0, 26), (4, 29.4), (9, 28), (9, 3), (-9, 3)], SLATE, bevel=2)
    c.plate([(-5.4, 23), (5.4, 23), (7.4, 15), (7.4, 2), (-7.4, 2), (-7.4, 15)], HIDE, bevel=1.4)
    for s in (-1, 1):
        c.limb([(s * 4.6, 22, 1), (s * 4.6, 28, 1)], HIDE)
    flat(c, box(-9, 12, 9, 15), EMBER)
    c.plate(box(-2.4, 11, 2.4, 16), GOLD, bevel=.9)


def mitt_b(c):
    glove(c, -2, fingers=False)
    c.ball(-2, 18, 4, 4, EMBER)


def mapped(tool, rest):
    return {**{"smithing_tool_" + m: tool(m) for m in METALS}, **{k: plain(f) for k, f in rest.items()}}


SETS = {
    "a": mapped(hammer_a, dict(knowhow=books_a, treatise=tome_a, thrift=sack, surplus=surplus_a, abundance=horn_a, worker2=worker2_a, worker3=worker3_a, worker4=worker4_a,
                               worker5=worker5_a, foreman=foreman_a, drill=drum_a, outfit_smithing=outfit_a, gloves_smithing=gloves_a)),
    "b": mapped(hammer_b, dict(knowhow=book_b, treatise=scroll_b, thrift=pig_b, surplus=two_crates_b, abundance=pile_b, worker2=hat2, worker3=lambda c: hat(c, SEA, WHITE, "knit"),
                               worker4=lambda c: hat(c, EMBER, None, "cap"), worker5=lambda c: hat(c, GOLD, PLUM, "straw"), foreman=lambda c: hat(c, GOLD, None, "hard"),
                               drill=whistle_b, outfit_smithing=shirt_b, gloves_smithing=mitt_b)),
}
