"""Pottery & Glass: Mining's clay and sand (items and their nodes), and what Crafting makes of them: the cooking
dish (fired clay) and molten glass (blown into the Empty Vial, drawn in herblore.py)."""
from .core import hexc, shade
from .rocks import Px, rough_base

CLAY, SAND = "#9a8a82", "#e0c27a"


def clay():
    """A wet grey lump of clay with a thumbprint pressed in the top."""
    col = hexc(CLAY)

    def draw(c):
        c.ellipse(0.12, 0.78, 0.88, 0.92, (0, 0, 0, 60))
        c.poly([(0.14, 0.82), (0.18, 0.56), (0.30, 0.38), (0.52, 0.30), (0.72, 0.36), (0.84, 0.54), (0.86, 0.82)], col)
        c.poly([(0.14, 0.82), (0.36, 0.86), (0.66, 0.86), (0.86, 0.82), (0.84, 0.66), (0.50, 0.74), (0.16, 0.68)], shade(col, 0.75))
        c.poly([(0.22, 0.52), (0.32, 0.40), (0.50, 0.34), (0.44, 0.42), (0.30, 0.50)], shade(col, 1.25))
        c.ellipse(0.46, 0.44, 0.64, 0.54, shade(col, 0.82))      # thumbprint
        c.ellipse(0.48, 0.44, 0.62, 0.50, shade(col, 0.7))
        c.circle(0.30, 0.62, 0.03, shade(col, 1.3))               # wet sheen
        c.circle(0.70, 0.50, 0.025, shade(col, 1.3))
    return draw


def sand():
    """A little heap of golden sand with darker grains."""
    col = hexc(SAND)

    def draw(c):
        c.ellipse(0.08, 0.76, 0.92, 0.92, (0, 0, 0, 60))
        c.poly([(0.08, 0.84), (0.24, 0.62), (0.42, 0.40), (0.52, 0.34), (0.62, 0.42), (0.78, 0.62), (0.92, 0.84)], col)
        c.poly([(0.08, 0.84), (0.50, 0.88), (0.92, 0.84), (0.78, 0.66), (0.56, 0.74), (0.30, 0.70)], shade(col, 0.8))
        c.poly([(0.24, 0.62), (0.42, 0.40), (0.52, 0.34), (0.46, 0.48), (0.32, 0.62)], shade(col, 1.15))
        for x, y in ((0.36, 0.66), (0.50, 0.56), (0.62, 0.70), (0.70, 0.62), (0.44, 0.78), (0.28, 0.76), (0.58, 0.48)):
            c.circle(x, y, 0.018, shade(col, 0.6))
        for x, y in ((0.40, 0.54), (0.66, 0.78), (0.24, 0.80)):
            c.circle(x, y, 0.016, shade(col, 1.3))
    return draw


def cooking_dish():
    """A round fired-clay dish, terracotta, with a scorched base and a pale rim."""
    clay_col, rim = hexc("#b8643a"), hexc("#d88a5a")

    def draw(c):
        c.ellipse(0.08, 0.66, 0.92, 0.90, (0, 0, 0, 60))
        c.ellipse(0.06, 0.40, 0.94, 0.84, shade(clay_col, 0.65))  # the outside wall
        c.rect(0.06, 0.52, 0.94, 0.66, shade(clay_col, 0.65))
        c.ellipse(0.06, 0.34, 0.94, 0.66, rim)                     # rim
        c.ellipse(0.14, 0.38, 0.86, 0.62, clay_col)                # inside
        c.ellipse(0.22, 0.44, 0.78, 0.62, shade(clay_col, 0.85))   # the floor of the dish
        c.ellipse(0.34, 0.50, 0.60, 0.58, shade(clay_col, 0.55))   # scorch mark
        c.ellipse(0.10, 0.36, 0.40, 0.42, shade(rim, 1.2))         # rim highlight
    return draw


def molten_glass():
    """A glowing orange glob of glass on the end of a blowpipe."""
    pipe, glow, hot = hexc("#5a5650"), hexc("#ff9a3a"), hexc("#fff0b0")

    def draw(c):
        c.line([(0.06, 0.20), (0.44, 0.50)], shade(pipe, 0.7), 0.07)
        c.line([(0.06, 0.18), (0.44, 0.48)], pipe, 0.05)
        c.circle(0.62, 0.62, 0.26, shade(glow, 0.7))
        c.circle(0.60, 0.60, 0.23, glow)
        c.circle(0.56, 0.56, 0.13, shade(glow, 1.25))
        c.circle(0.52, 0.52, 0.06, hot)
    return draw


def node_clay(c):
    """A clay bank: a low grey boulder of smooth clay with tool marks and puddled wet patches."""
    px = rough_base(CLAY)(c)
    col = hexc(CLAY)
    for x, y, a in ((8, 16, -.1), (12, 23, -.2), (14, 12, .2)):   # scoops cut by the pick
        for vx, vy in px.walk(x, y, a, 12, w=2, turn=.15):
            px.set(vx, vy, shade(col, .72))
            px.tint(vx, vy - 1, hexc("#ffffff"), .2)
    for _ in range(14):                                          # wet sheen
        x, y = px.rnd.randint(4, 28), px.rnd.randint(10, 28)
        px.tint(x, y, hexc("#c8d0d8"), .5)
    for (x, y) in list(px.body):                                 # a warm reddish streak through the bank
        if 19 <= y + (x % 5) // 2 <= 20: px.tint(x, y, hexc("#a8644a"), .45)


def node_sand(c):
    """A sand pit: a heap of golden sand in a shallow hollow, ripples on its face and a spade left in it."""
    col = hexc(SAND)
    c.ellipse(0.04, 0.80, 0.96, 0.96, (0, 0, 0, 70))
    c.poly([(0.04, 0.90), (0.16, 0.70), (0.34, 0.46), (0.50, 0.34), (0.64, 0.40), (0.82, 0.62), (0.96, 0.90)], col)
    c.poly([(0.04, 0.90), (0.50, 0.94), (0.96, 0.90), (0.82, 0.70), (0.56, 0.80), (0.24, 0.76)], shade(col, 0.78))
    c.poly([(0.16, 0.70), (0.34, 0.46), (0.50, 0.34), (0.42, 0.50), (0.26, 0.68)], shade(col, 1.15))
    px = Px(c, 9)
    for y0 in (14, 19, 24):                                      # wind ripples
        for x in range(32):
            if (x + y0) % 7 < 4: px.set(x, y0 + (x // 6) % 2, shade(col, .82))
    for (x, y) in list(px.body):                                 # grains
        r = px.rnd.random()
        if r < .07: px.put(x, y, shade(col, .65))
        elif r < .11: px.put(x, y, shade(col, 1.25))
    wood, metal = hexc("#8a5a32"), hexc("#9aa0a8")                # a spade stuck in the top
    for k in range(9): px.put(21 + k // 3, 4 + k, wood)
    for y in range(13, 17):
        for x in range(23, 27): px.put(x, y, metal if x < 26 else shade(metal, .7))
