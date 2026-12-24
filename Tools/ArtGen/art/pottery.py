"""Pottery & Glass: Mining's clay and sand nodes, and the cooking dish Crafting fires (clay, sand and glass themselves: item_icons/materials.py)."""
from .core import hexc, shade
from .rocks import Px, rough_base

CLAY, SAND = "#9a8a82", "#e0c27a"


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
