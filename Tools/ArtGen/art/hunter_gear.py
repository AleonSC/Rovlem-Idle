"""Hunter's rare finds (ContentDb.Hunter; mockups/hunter): 32 x 32 icons in the beasts' clay, as hunter.py's materials are."""
from .beasts.clay import ramp
from .hunter import BONE, GOLD, fur, icon

BROWN = ramp("#2a1812", "#5a3a28", "#8c6040", "#b88858", "#e0b888")
DARK = ramp("#14110f", "#2e2824", "#544a42", "#8a7c6c", "#d8c8ac")
MOON = ramp("#7c6430", "#c09c50", "#ecd890", "#fff4c8", "#ffffff")


def antler(col, crown=None, glow=None):
    """A shed antler; crown: a ring of gold round its foot."""
    def draw(c):
        c.curve([(-7, 3, 2.6), (-9, 12, 2.4), (-4, 21, 2), (5, 28, .7)], col, tex=.12, cell=2)
        for p, q in (((-9, 9), (-1, 12)), ((-8, 15), (4, 17)), ((-5, 20), (9, 22)), ((-8, 17), (-13, 24)), ((-4, 22), (-6, 29))):
            c.limb([p + (1.5,), q + (.6,)], col, edge=0)
        c.ball(-7, 3, 3.6, 2, col)
        if crown:
            c.limb([(-11.4, 7.4, 1.5), (-5.6, 7.4, 1.5)], crown)
            for x in (-11, -8.4, -5.8):
                c.limb([(x, 8, 1), (x, 11, .4)], crown, edge=0)
        if glow:
            for x, y in ((10, 27), (-12, 29), (11, 12), (2, 6)):
                c.spark(x, y, glow, .9)
    return draw


def claw(c):
    """One great bear claw, a tuft of fur at its root."""
    c.curve([(-7, 24, 6), (2, 23, 5.4), (9, 15, 3.6), (9, 5, .7)], DARK)
    c.plate([(-13, 29), (-9, 27), (-5, 31), (-3, 26), (-1, 22), (-4, 16), (-8, 13), (-9, 17), (-13, 16), (-12, 21), (-15, 23)], BROWN, bevel=2, tex=.4, cell=2)


def sabre_tooth(c):
    c.curve([(-6, 27, 5), (-7, 18, 4.6), (-3, 9, 3.2), (6, 2, .6)], BONE)
    c.limb([(-11, 27, 2.8), (0, 28, 2.8)], GOLD)
    c.carve([(-8, 22), (-7, 14), (-3, 8)], 1)
    c.spark(6, 21, "#fff0a8", 1)


def pelt(col, spots=None):
    def draw(c):
        fur(c, col)
        for x, y in ((-7, 18), (-2, 16), (4, 18), (8, 15), (-5, 10), (5, 8), (0, 12), (0, 20)) if spots else ():
            c.dots([(x, y), (x + 1, y), (x, y - 1)], spots)
    return draw


SUBJECTS = {k: ("Items", icon(f, **({"rim": rim[0]} if rim else {}))) for k, f, *rim in (
    ("crowned_antler", antler(ramp("#3a261a", "#6a4a32", "#98724e", "#c4a07a", "#e8d0ac"), crown=GOLD)),
    ("dire_pelt", pelt(ramp("#14161e", "#2e3444", "#535c72", "#828ca4", "#c0c8d8"))),
    ("great_claw", claw),
    ("ghost_pelt", pelt(ramp("#5a7088", "#90a8c0", "#c0d4e4", "#e4f0f8", "#ffffff"), "#5a6c84"), "#c8f0ff"),
    ("sabre_tooth", sabre_tooth),
    ("moonlit_antler", antler(MOON, glow="#fff4c0"), "#ffffff"),
)}
