"""Cooking's Butchery (ContentDb.Butchery): raw meat from Husbandry animals and the dishes cooked from it."""

from .core import hexc, shade
from .thieving import plated

BONE = hexc("#e6dcc4")


def _shadow(c, x0=0.14, x1=0.86, y=0.88):
    c.ellipse(x0, y - 0.04, x1, y + 0.05, (0, 0, 0, 70))


def drumstick(meat, skin=None):
    """A raw leg (poultry, rabbit): a plump joint with a bone knuckle sticking out."""
    meat = hexc(meat)
    skin = hexc(skin) if skin else shade(meat, 1.25)

    def draw(c):
        _shadow(c)
        c.line([(0.50, 0.52), (0.80, 0.80)], shade(BONE, 0.75), 0.13)
        c.line([(0.50, 0.52), (0.80, 0.80)], BONE, 0.09)
        c.circle(0.80, 0.74, 0.07, BONE)
        c.circle(0.86, 0.82, 0.07, shade(BONE, 0.85))
        c.ellipse(0.10, 0.14, 0.64, 0.66, shade(meat, 0.8))
        c.ellipse(0.12, 0.14, 0.62, 0.60, meat)
        c.ellipse(0.18, 0.18, 0.44, 0.38, skin)
        c.circle(0.24, 0.24, 0.035, shade(skin, 1.3))
    return draw


def joint(meat, fat="#f2e2d2", gold=False):
    """A raw cut of red meat: a marbled slab with a fat rim and a round bone."""
    meat, fat = hexc(meat), hexc(fat)

    def draw(c):
        _shadow(c)
        c.ellipse(0.08, 0.20, 0.92, 0.84, fat)
        c.ellipse(0.12, 0.22, 0.88, 0.78, meat)
        c.ellipse(0.18, 0.26, 0.60, 0.50, shade(meat, 1.18))
        for a, b in (((0.30, 0.58), (0.46, 0.66)), ((0.56, 0.40), (0.72, 0.46)), ((0.40, 0.38), (0.48, 0.44))):
            c.line([a, b], shade(fat, 0.95), 0.025)
        c.circle(0.68, 0.60, 0.09, shade(BONE, 0.8))
        c.circle(0.68, 0.60, 0.06, BONE)
        if gold:
            for x, y in ((0.20, 0.18), (0.86, 0.22), (0.52, 0.12)):
                c.line([(x - 0.04, y), (x + 0.04, y)], hexc("#fff4c0"), 0.02)
                c.line([(x, y - 0.04), (x, y + 0.04)], hexc("#fff4c0"), 0.02)
    return draw


def _roast(col, x0=0.16, x1=0.84, y=0.54):
    """A browned roast (bird or joint) sitting on the plate."""
    col = hexc(col)

    def draw(c):
        c.ellipse(x0, y - 0.20, x1, y + 0.16, shade(col, 0.75))
        c.ellipse(x0 + 0.02, y - 0.22, x1 - 0.02, y + 0.10, col)
        c.ellipse(x0 + 0.10, y - 0.18, x0 + 0.34, y - 0.06, shade(col, 1.3))
    return draw


def _legs(col):
    """Two drumsticks poking up from a roast bird."""
    col = hexc(col)

    def draw(c):
        for a, b in (((0.30, 0.42), (0.20, 0.22)), ((0.70, 0.42), (0.80, 0.22))):
            c.line([a, b], col, 0.10)
            c.circle(b[0], b[1], 0.04, BONE)
    return draw


def _steak(col, fat="#f2e2d2"):
    col, fat = hexc(col), hexc(fat)

    def draw(c):
        c.ellipse(0.14, 0.38, 0.86, 0.78, fat)
        c.ellipse(0.18, 0.40, 0.82, 0.74, col)
        for x in (0.32, 0.48, 0.64):
            c.line([(x, 0.44), (x + 0.08, 0.70)], shade(col, 0.6), 0.03)
    return draw


def _chop():
    """A mutton chop: a meaty eye on a long bone."""
    meat = hexc("#8a4a30")

    def draw(c):
        c.line([(0.50, 0.58), (0.86, 0.40)], shade(BONE, 0.8), 0.09)
        c.line([(0.50, 0.58), (0.86, 0.40)], BONE, 0.06)
        c.ellipse(0.14, 0.40, 0.60, 0.76, hexc("#f0dcc0"))
        c.ellipse(0.18, 0.42, 0.56, 0.72, meat)
        c.ellipse(0.24, 0.46, 0.40, 0.56, shade(meat, 1.3))
    return draw


def _herb(x, y):
    def draw(c):
        c.circle(x, y, 0.04, hexc("#5f8f3f"))
        c.circle(x + 0.05, y + 0.02, 0.03, hexc("#7faf4f"))
    return draw


def bowl(broth, chunks, steam=True):
    """A wooden bowl of stew or curry with chunks in it."""
    wood, broth = hexc("#8a5a32"), hexc(broth)

    def draw(c):
        c.ellipse(0.10, 0.84, 0.90, 0.96, (0, 0, 0, 70))
        c.poly([(0.08, 0.50), (0.92, 0.50), (0.78, 0.86), (0.22, 0.86)], wood)
        c.poly([(0.14, 0.64), (0.86, 0.64), (0.80, 0.80), (0.20, 0.80)], shade(wood, 0.8))
        c.ellipse(0.08, 0.42, 0.92, 0.58, shade(wood, 1.2))
        c.ellipse(0.13, 0.44, 0.87, 0.56, broth)
        for (x, y, r), col in zip(((0.32, 0.49, 0.05), (0.50, 0.47, 0.045), (0.66, 0.50, 0.05), (0.44, 0.52, 0.03)), chunks):
            c.circle(x, y, r, hexc(col))
        if steam:
            for x in (0.36, 0.56):
                c.line([(x, 0.36), (x + 0.04, 0.26), (x, 0.16)], (236, 236, 236, 150), 0.03)
    return draw


# Raw meat: item id -> draw function.
RAW_MEAT = {
    "raw_chicken": drumstick("#e8b8a0", "#f4d4c0"),
    "raw_duck": drumstick("#c8705a", "#e8c0a8"),
    "raw_rabbit": drumstick("#b8605a"),
    "raw_goat": joint("#b8484a"),
    "raw_mutton": joint("#c8524a", "#f6ead8"),
    "raw_pork": joint("#e89a98", "#fbeee6"),
    "raw_beef": joint("#9a2a30"),
    "raw_yak": joint("#7a2428", "#e8d6c0"),
    "raw_golden_mutton": joint("#e0a040", "#fff0c0", gold=True),
}

# Cooked meat dishes: item id -> draw function.
MEAT_DISHES = {
    "roast_chicken": plated([_roast("#c8843a"), _legs("#b87432")]),
    "roast_duck": plated([_roast("#9a5228"), _legs("#8a4620")]),
    "rabbit_stew": bowl("#a8703a", ("#c08060", "#e8a040", "#c08060", "#5f8f3f")),
    "goat_curry": bowl("#d8902a", ("#8a3a28", "#f0dcc0", "#8a3a28", "#5f8f3f")),
    "mutton_chop": plated([_chop(), _herb(0.74, 0.70)]),
    "pork_roast": plated([_roast("#c87a50"), _herb(0.50, 0.34)]),
    "beef_steak": plated([_steak("#6a3020"), _herb(0.76, 0.70)]),
    "yak_stew": bowl("#7a4a2a", ("#5a2a20", "#e8a040", "#5a2a20", "#5f8f3f")),
    "golden_roast": plated([_roast("#e0a838"), _herb(0.50, 0.34)], sparkle="#fff4c0"),
}
