"""Husbandry: animals kept in pens (ContentDb.Husbandry) and a stablehand's barn chores (what they give: item_icons/farm.py)."""

from .core import hexc, shade
from .pets import _eye


def _shadow(c, x0=0.18, x1=0.82, y=0.90):
    c.ellipse(x0, y - 0.04, x1, y + 0.05, (0, 0, 0, 70))


# Animals (ContentDb.Husbandry): id -> the colours of its produce that fly off at a harvest (their pictures: item_icons/animals.py).
ANIMALS = {
    "hen": ("#efe8da", "#f2e6c8", "#a8683a"),
    "duck": ("#efe8da", "#f2e6c8", "#3f8a4a"),
    "rabbit": ("#e8dcc8", "#fffaf0", "#d8ccb8"),
    "goat": ("#f4f4ee", "#e4ddd0", "#a8c8e8"),
    "sheep": ("#efeae0", "#ffffff", "#d8d0c0"),
    "pig": ("#3a2a20", "#6a5040", "#e8a2a8"),
    "cow": ("#f4f4ee", "#a8c8e8", "#8a5a38"),
    "yak": ("#5a3e2a", "#8a6a4a", "#efeae0"),
    "bison": ("#6a4a32", "#3e2a1c", "#efeae0"),
}
# Its rare, bred in the breeding pen; the Sheep's gives golden fleece.
RARES = {"golden_hen": "hen", "jade_duck": "duck", "moon_rabbit": "rabbit", "silver_goat": "goat", "rose_pig": "pig", "starry_cow": "cow", "frost_yak": "yak", "white_bison": "bison"}
RARE_ANIMALS = dict({r: ANIMALS[a] for r, a in RARES.items()}, golden_ram=("#e8b84a", "#fff4c0", "#c8902a"))


# ---------------- A stablehand's chores (Husbandry rank 0) ----------------

def _barn_floor(c):
    c.ellipse(0.04, 0.80, 0.96, 0.98, (0, 0, 0, 70))
    c.rect(0.04, 0.82, 0.96, 0.92, hexc("#6a4a2e"))
    for x in (0.12, 0.30, 0.52, 0.74, 0.88):
        c.line([(x, 0.82), (x + 0.06, 0.80)], hexc("#d8b860"), 0.02)  # loose straw


def chore_muck_out():
    """A stall's dirty straw and a shovel in a full barrow."""
    def draw(c):
        _barn_floor(c)
        c.ellipse(0.10, 0.62, 0.56, 0.86, hexc("#5a4428"))  # muck
        c.ellipse(0.16, 0.60, 0.50, 0.78, hexc("#7a5e38"))
        c.poly([(0.52, 0.52), (0.92, 0.52), (0.86, 0.76), (0.56, 0.76)], hexc("#8a6237"))  # barrow
        c.ellipse(0.54, 0.46, 0.90, 0.58, hexc("#5a4428"))
        c.circle(0.60, 0.82, 0.07, hexc("#3a2a1c"))
        c.line([(0.70, 0.50), (0.84, 0.10)], hexc("#7a5130"), 0.04)
        c.poly([(0.64, 0.48), (0.76, 0.48), (0.74, 0.60), (0.66, 0.60)], hexc("#9aa0a8"))
    return draw


def chore_carry_hay():
    """A stack of hay bales with a pitchfork stuck in the top one."""
    hay = hexc("#d8b860")

    def draw(c):
        _barn_floor(c)
        for x0, y0 in ((0.08, 0.60), (0.48, 0.60), (0.28, 0.36)):
            c.rect(x0, y0, x0 + 0.42, y0 + 0.24, shade(hay, 0.8))
            c.rect(x0, y0, x0 + 0.42, y0 + 0.20, hay)
            for k in (0.12, 0.30):
                c.line([(x0 + k, y0), (x0 + k, y0 + 0.24)], hexc("#a87a3a"), 0.02)
        c.line([(0.58, 0.40), (0.78, 0.06)], hexc("#7a5130"), 0.04)
        for d in (-0.04, 0.0, 0.04):
            c.line([(0.58 + d, 0.40), (0.56 + d, 0.30)], hexc("#9aa0a8"), 0.02)
    return draw


def chore_collect_eggs():
    """A nesting box of straw with eggs, and a basket."""
    straw, wood = hexc("#d8b860"), hexc("#8a6237")

    def draw(c):
        _barn_floor(c)
        c.rect(0.08, 0.40, 0.56, 0.84, wood)
        c.rect(0.12, 0.46, 0.52, 0.80, hexc("#3a2a1c"))
        c.ellipse(0.12, 0.62, 0.52, 0.82, straw)
        for x in (0.22, 0.32, 0.42):
            c.ellipse(x - 0.05, 0.60, x + 0.05, 0.72, hexc("#f2e6c8"))
        wicker = hexc("#b8884a")
        c.poly([(0.58, 0.62), (0.94, 0.62), (0.88, 0.86), (0.64, 0.86)], wicker)
        c.line([(0.60, 0.62), (0.76, 0.40), (0.92, 0.62)], shade(wicker, 0.8), 0.03)
        c.ellipse(0.66, 0.56, 0.76, 0.66, hexc("#f2e6c8"))
        c.ellipse(0.76, 0.56, 0.86, 0.66, hexc("#e8d4a8"))
    return draw


def chore_brush_horses():
    """A brush and a horse's flank with its tail."""
    coat = hexc("#8a5a32")

    def draw(c):
        _barn_floor(c)
        c.ellipse(0.06, 0.20, 0.86, 0.66, coat)
        c.ellipse(0.10, 0.36, 0.82, 0.66, shade(coat, 0.85))
        c.line([(0.84, 0.30), (0.94, 0.66)], hexc("#3a2418"), 0.06)  # tail
        c.line([(0.30, 0.60), (0.30, 0.84)], coat, 0.07)
        c.line([(0.68, 0.60), (0.68, 0.84)], coat, 0.07)
        c.rect(0.36, 0.12, 0.60, 0.22, hexc("#7a5130"))  # brush
        for x in range(8):
            c.line([(0.38 + x * 0.03, 0.22), (0.38 + x * 0.03, 0.28)], hexc("#e8d4a8"), 0.015)
    return draw


def chore_shear_sheep():
    """Shears beside a sheared fleece."""
    w = hexc("#efeae0")

    def draw(c):
        _barn_floor(c)
        for x, y, r in ((0.24, 0.66, 0.14), (0.40, 0.60, 0.15), (0.56, 0.66, 0.13), (0.34, 0.74, 0.12)):
            c.circle(x, y + 0.02, r, shade(w, 0.8))
            c.circle(x, y, r, w)
        steel = hexc("#b8bec8")
        c.poly([(0.66, 0.20), (0.72, 0.18), (0.80, 0.56), (0.76, 0.58)], steel)
        c.poly([(0.84, 0.20), (0.90, 0.22), (0.80, 0.58), (0.76, 0.56)], shade(steel, 0.85))
        c.ellipse(0.70, 0.56, 0.86, 0.70, hexc("#7a5130"))
    return draw


# Chores (ContentDb.Husbandry): node id -> (draw fn, colours that fly off on each go).
BARN_CHORES = {
    "muck_out": (chore_muck_out, ("#7a5e38", "#d8b860", "#5a4428")),
    "carry_hay": (chore_carry_hay, ("#d8b860", "#f0d080", "#a87a3a")),
    "collect_eggs": (chore_collect_eggs, ("#f2e6c8", "#d8b860", "#e8d4a8")),
    "brush_horses": (chore_brush_horses, ("#8a5a32", "#c89060", "#e8d4a8")),
    "shear_sheep": (chore_shear_sheep, ("#efeae0", "#ffffff", "#d8d0c0")),
}


# ---------------- Icons, pet, tools ----------------

def icon_husbandry():
    """The skill icon: a sheep's face in front of a horseshoe."""
    wool, face, shoe = hexc("#efeae0"), hexc("#3a3030"), hexc("#b8bec8")

    def draw(c):
        c.line([(0.20, 0.86), (0.12, 0.40), (0.30, 0.10), (0.70, 0.10), (0.88, 0.40), (0.80, 0.86)], shade(shoe, 0.7), 0.10)
        c.line([(0.20, 0.86), (0.12, 0.40), (0.30, 0.10), (0.70, 0.10), (0.88, 0.40), (0.80, 0.86)], shoe, 0.06)
        for x, y in ((0.36, 0.34), (0.50, 0.28), (0.64, 0.34)):
            c.circle(x, y, 0.12, wool)
        c.ellipse(0.32, 0.34, 0.68, 0.84, face)
        c.ellipse(0.20, 0.40, 0.36, 0.50, face)
        c.ellipse(0.64, 0.40, 0.80, 0.50, face)
        _eye(c, 0.42, 0.52, 0.04)
        _eye(c, 0.58, 0.52, 0.04)
        c.ellipse(0.44, 0.70, 0.56, 0.76, hexc("#5a4848"))
    return draw


def pet_sheepdog():
    """Patch the Sheepdog: black and white, one ear up."""
    black, white = hexc("#2a2624"), hexc("#efeae0")

    def draw(c):
        _shadow(c, 0.14, 0.88)
        c.ellipse(0.30, 0.46, 0.88, 0.80, black)
        c.ellipse(0.34, 0.60, 0.70, 0.80, white)
        c.line([(0.86, 0.56), (0.96, 0.40)], black, 0.06)
        c.circle(0.96, 0.40, 0.03, white)
        for x in (0.38, 0.50, 0.70, 0.80):
            c.line([(x, 0.74), (x, 0.90)], white if x < 0.6 else black, 0.05)
        c.ellipse(0.10, 0.26, 0.44, 0.60, black)
        c.ellipse(0.18, 0.36, 0.36, 0.60, white)  # blaze
        c.poly([(0.12, 0.30), (0.16, 0.10), (0.24, 0.28)], black)  # the ear up
        c.poly([(0.34, 0.30), (0.46, 0.28), (0.40, 0.40)], black)  # the ear down
        c.ellipse(0.06, 0.46, 0.16, 0.54, black)
        _eye(c, 0.20, 0.40, 0.03)
        _eye(c, 0.34, 0.40, 0.03)
        c.ellipse(0.18, 0.56, 0.26, 0.64, hexc("#e8707a"))  # tongue
    return draw
