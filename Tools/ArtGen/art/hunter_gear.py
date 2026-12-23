"""Hunter's rare finds and the capes, boots and gloves Crafting makes from a catch (ContentDb.Hunter HunterGear;
mockups/hunter): 32 x 32 icons in the beasts' clay, as hunter.py's materials are. How they look on you: worn/extras.py
(capes, boots) and worn/looks.py (GLOVES)."""
from .beasts.clay import ramp
from .hunter import BONE, GOLD, fur, icon

RED = ramp("#4a1e10", "#8c3a18", "#c8602a", "#ec9048", "#ffcc8c")
WHITE = ramp("#7a7288", "#b4aebc", "#e0dce0", "#f8f4f0", "#ffffff")
BROWN = ramp("#2a1812", "#5a3a28", "#8c6040", "#b88858", "#e0b888")
TAN = ramp("#4a3420", "#7c5c3a", "#b08a5a", "#d8b684", "#f4dcb0")
HIDE = ramp("#2e1c14", "#54362a", "#7c5440", "#a47458", "#cca080")
CROC = ramp("#16241a", "#2c4a2e", "#4a7440", "#76a058", "#b0cc80")
FROST = ramp("#2c4460", "#54789c", "#8cb4d0", "#c4e0f0", "#ffffff")
DARK = ramp("#14110f", "#2e2824", "#544a42", "#8a7c6c", "#d8c8ac")
MOON = ramp("#7c6430", "#c09c50", "#ecd890", "#fff4c8", "#ffffff")


# ---- The rare finds ----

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


# ---- Capes ----

def cape(c, col, hem=None, collar=None, clasp=None):
    """A cape spread as it hangs: folds, a hem (its rows of colour, up from the bottom) and a collar over the shoulders."""
    c.plate([(-6, 27), (6, 27), (10, 16), (13, 5), (9, 3), (6, 5), (2, 2), (-2, 5), (-6, 3), (-9, 5), (-13, 4), (-10, 16)], col, bevel=2.4, tex=.3, cell=2)
    if hem:
        c.plate([(-11.6, 9), (-8, 11), (-4, 9), (0, 11), (4, 9), (8, 11), (11.8, 9), (13, 5), (9, 3), (6, 5), (2, 2), (-2, 5), (-6, 3), (-9, 5), (-13, 4)], hem, bevel=1.4, tex=.24, cell=2, edge=0)
    for a, b in (((-3, 23), (-6, 6)), ((1, 23), (0, 7)), ((4, 23), (7, 7))):
        c.carve([a, b], 1)
    if collar:
        for x, y, r in ((-7, 25, 3.4), (7, 25, 3.4), (-3.4, 27, 3.4), (3.4, 27, 3.4), (0, 25.6, 3)):
            c.ball(x, y, r, r * .86, collar, tex=.3, cell=2, edge=0)
    if clasp:
        c.ball(0, 23, 2.2, 2.2, clasp)


def foxtail_cape(c):
    cape(c, RED, hem=WHITE, collar=WHITE, clasp=GOLD)


def golden_mantle(c):
    cape(c, BROWN, hem=GOLD, collar=GOLD, clasp=ramp("#6a1a1a", "#a02c28", "#d8503c", "#f49070", "#ffd8c0"))
    c.spark(-9, 29, "#fff0a8", .9)
    c.spark(11, 21, "#fff0a8", .8)


def whitestag_cloak(c):
    cape(c, ramp("#5c6484", "#98a4c0", "#ccd4e4", "#f0f2f8", "#ffffff"), hem=MOON, collar=WHITE)
    for s in (-1, 1):  # two small antlers hold it at the neck
        c.curve([(s * 1, 19, 1.6), (s * 5, 21, 1.5), (s * 8, 28, .7)], GOLD, lift=3)
        c.limb([(s * 5, 21, 1.3), (s * 10.4, 22.6, .6)], GOLD, lift=3)
    c.ball(0, 19, 2.4, 2.4, ramp("#2a4a7c", "#4a7cb8", "#80b8e8", "#c0e4ff", "#ffffff"), lift=3)
    c.spark(12, 13, "#dff0ff", .8)
    c.spark(-13, 19, "#dff0ff", .7)


# ---- Boots ----

def boots(c, col, cuff, sole, toe=None, more=None):
    """A pair, side on, the far one behind; toe(c, x, y): what is at the toe; more(c, x, y): marks on the leather."""
    for x, y, lift in ((3.4, 5, -1), (-6.4, 1.6, 1)):
        c.plate([(x - 5, y + 18), (x + 3, y + 18), (x + 3.4, y + 8), (x + 8, y + 6), (x + 10.6, y + 3), (x + 10, y), (x - 5, y), (x - 5.6, y + 8)], col, bevel=2.2, tex=.18, cell=2, lift=lift)
        c.limb([(x - 4.8, y + .4, 1.2), (x + 9.6, y + .4, 1.2)], sole, lift=lift, edge=0)
        if more:
            more(c, x, y)
        c.limb([(x - 4.4, y + 18, 2.6), (x + 2.6, y + 18, 2.6)], cuff, tex=.3, cell=2, lift=lift)
        if toe:
            toe(c, x, y)


def harefoot_boots(c):
    def toe(c, x, y):
        c.ball(x + 8, y + 3.4, 3, 2.6, WHITE, edge=0)
        c.dots([(x + 8, y + 2), (x + 10, y + 3)], "#b4aebc")
    boots(c, TAN, WHITE, HIDE, toe)


def crocskin_boots(c):
    def scutes(c, x, y):
        for i, j in ((-3, 14), (0, 12), (-3, 10), (0, 8), (-3, 6), (1, 4), (4, 5), (-1, 3), (6, 3)):
            c.dots([(x + i, y + j), (x + i + 1, y + j)], "#b0cc80")
            c.dots([(x + i, y + j - 1), (x + i + 1, y + j - 1)], "#2c4a2e")

    def toe(c, x, y):
        for i in (5, 7, 9):
            c.limb([(x + i, y + 3, .9), (x + i + .8, y + .6, .3)], BONE, edge=0)
    boots(c, CROC, HIDE, DARK, toe, scutes)


def frostpaw_boots(c):
    def toe(c, x, y):
        for i in (6, 8.4, 10.6):
            c.limb([(x + i, y + 3, 1), (x + i + 1.4, y + .4, .3)], DARK, edge=0)
    boots(c, FROST, WHITE, ramp("#1c2c44", "#34506c", "#547898", "#80a4c0", "#b0d0e4"), toe)
    for x, y in ((-13, 26), (12, 10), (13, 27)):
        c.spark(x, y, "#dff4ff", .9)


# ---- Gloves ----

def gloves(c, col, cuff, knuckles):
    """A pair, backs to you, fingers up; knuckles(c, x, y): what is on the knuckles (x, y: the middle one)."""
    for s, y, lift in ((1, 4, -1), (-1, 1, 1)):
        x = s * 6.6
        for i, h in ((-4.2, 20), (-1.4, 22.4), (1.4, 22), (4.2, 19.4)):
            c.limb([(x + i, y + 12, 1.7), (x + i * 1.12, y + h, 1.5)], col, lift=lift)
        c.limb([(x - s * 5, y + 9, 2), (x - s * 7.6, y + 14.6, 1.6)], col, lift=lift)
        c.plate([(x - 5.8, y + 15), (x + 5.8, y + 15), (x + 5, y + 6), (x - 5, y + 6)], col, bevel=2.2, tex=.14, cell=2, lift=lift)
        c.plate([(x - 6, y + 7), (x + 6, y + 7), (x + 6.8, y), (x - 6.8, y)], cuff, bevel=1.6, tex=.24, cell=2, lift=lift)
        knuckles(c, x, y + 14, s)


def boartusk_gloves(c):
    def tusks(c, x, y, s):
        for i in (-3.6, 3.6):
            c.curve([(x + i, y - 1, 1.7), (x + i * 1.5, y + 3, 1.3), (x + i * 1.2, y + 7.4, .4)], BONE, lift=2)
    gloves(c, ramp("#241612", "#48302a", "#6e4a3c", "#966c54", "#c09a78"), BROWN, tusks)


def ramhorn_gloves(c):
    def horns(c, x, y, s):
        c.curve([(x - 5, y - 1, 1), (x - 4, y + 3, 2), (x + 1, y + 4, 2.2), (x + 5, y + 1, 1.9), (x + 3, y - 3, 1.4), (x, y - 1.6, .7)], BONE, lift=2)
        for i, j in ((-3, 3), (0, 4), (3, 3), (4, 0)):
            c.carve([(x + i, y + j + 1.6), (x + i * .7, y + j - 1.4)], 1)
    gloves(c, ramp("#26303a", "#465664", "#6c8090", "#9cb0bc", "#d4e0e4"), HIDE, horns)


def sabreclaw_gloves(c):
    def claws(c, x, y, s):
        for i in (-4.4, 0, 4.4):
            c.curve([(x + i, y - 2, 1.6), (x + i * 1.3, y + 5, 1.4), (x + i * 1.5 - s, y + 12, .4)], BONE, lift=2)
        c.limb([(x - 5.4, y - 1.6, 1.3), (x + 5.4, y - 1.6, 1.3)], GOLD, lift=3, edge=0)
    gloves(c, ramp("#3a1614", "#6c2a22", "#a04a34", "#cc7850", "#f0b088"), TAN, claws)


SUBJECTS = {k: ("Items", icon(f, **({"rim": rim[0]} if rim else {}))) for k, f, *rim in (
    ("crowned_antler", antler(ramp("#3a261a", "#6a4a32", "#98724e", "#c4a07a", "#e8d0ac"), crown=GOLD)),
    ("dire_pelt", pelt(ramp("#14161e", "#2e3444", "#535c72", "#828ca4", "#c0c8d8"))),
    ("great_claw", claw),
    ("ghost_pelt", pelt(ramp("#5a7088", "#90a8c0", "#c0d4e4", "#e4f0f8", "#ffffff"), "#5a6c84"), "#c8f0ff"),
    ("sabre_tooth", sabre_tooth),
    ("moonlit_antler", antler(MOON, glow="#fff4c0"), "#ffffff"),
    ("harefoot_boots", harefoot_boots), ("crocskin_boots", crocskin_boots), ("frostpaw_boots", frostpaw_boots, "#c8f0ff"),
    ("foxtail_cape", foxtail_cape), ("golden_mantle", golden_mantle), ("whitestag_cloak", whitestag_cloak, "#ffffff"),
    ("boartusk_gloves", boartusk_gloves), ("ramhorn_gloves", ramhorn_gloves), ("sabreclaw_gloves", sabreclaw_gloves),
)}
