"""What the gear icons share: the ten metals and the style's extra colours (Tools/ArtGen/art/plain.py is the kit)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../Tools/ArtGen"))
from art.beasts.clay import CX, GROUND, ramp  # noqa: E402
from art.hunter import Icon  # noqa: E402
from art.plain import (CREAM, EMBER, GLASS, GOLD, GREY, HIDE, INK, LEAF, METAL, PALE, PLUM, Plain, RED, SACK, SEA, SLATE, STONE, WHITE, WOOD,  # noqa: E402,F401
                       box, flat, oval, roll, shaped, slant, tones)

BONE = ramp("#5a4636", "#a48c68", "#dcc89c", "#f8ecc8", "#ffffff")
PINK = ramp("#5c0c44", "#b01c80", "#f04cb8", "#ff9cdc", "#ffe0f4")
TEAL = ramp("#0c3034", "#185c60", "#2c8c8c", "#5cc0b8", "#b4f0e4")
NIGHT = ramp("#0c1030", "#1c2458", "#303c84", "#5060b0", "#98a4e0")
MAIL = ramp("#1c2028", "#3c424e", "#5e6674", "#8a92a0", "#c0c8d0")
COPPER = ramp("#3c1410", "#8c3824", "#cc6440", "#f09c70", "#ffd4b4")
CYAN = ramp("#0c4a50", "#1c9c9c", "#54e4d8", "#b4fff4", "#ffffff")
MOSS = ramp("#1c2c10", "#3c5a1c", "#6a8c30", "#a0bc54", "#d8e89c")
VIOLET = ramp("#241040", "#4c2c84", "#7c54c0", "#ac8ce8", "#e0ccff")
METALS = dict(METAL, copper=COPPER, titanium=ramp("#3a3630", "#7c7468", "#b4ab9c", "#dcd4c6", "#fbf6ec"), starforged=ramp("#0c2c54", "#1c60a4", "#3c98dc", "#80ccf8", "#d4f2ff"),
              aurorite=ramp("#12492e", "#30945c", "#70dc98", "#b8f8c4", "#f0fff0"), astralite=ramp("#1c1a4c", "#3c3a90", "#6462cc", "#9c9cf0", "#dcdcff"))
ORDER = ("copper", "bronze", "iron", "steel", "titanium", "duskite", "starsteel", "starforged", "aurorite", "astralite")


def plain(draw):
    """art.plain's, but moved just enough that nothing is cut at the frame's edge."""
    def make():
        c = Plain(seed=3)
        draw(c)
        im = c.finish(under=False)
        x0, y0, x1, y1 = im.getbbox()
        if x1 - x0 > 32 or y1 - y0 > 32:
            print("too big: %s %d x %d" % (getattr(draw, "__name__", draw), x1 - x0, y1 - y0))
        x, y = CX - 16, GROUND - 32
        x, y = max(x1 - 32, min(x0, x)), max(y1 - 32, min(y0, y))
        return im.crop((x, y, x + 32, y + 32))
    return Icon(make)


def star(c, x, y, r, col, lift=0, inner=.42, points=4):
    """A star of points tips, the first one up."""
    import math
    pts = []
    for i in range(points * 2):
        q = r if i % 2 == 0 else r * inner
        a = math.pi / 2 - math.pi * i / points
        pts.append((x + math.cos(a) * q, y + math.sin(a) * q))
    c.plate(pts, col, bevel=.8, lift=lift)


def gem(c, x, y, r, col):
    """A round stone, one light on it."""
    c.ball(x, y, r, r, col)
    if r >= 3:
        flat(c, box(x - r * .5, y + r * .2, x - r * .5 + 1.4, y + r * .2 + 1.4), col, 4)


def mirror(pts):
    return pts + [(-x, y) for x, y in reversed(pts)]
