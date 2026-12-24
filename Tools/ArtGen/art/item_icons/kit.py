"""What the item icons share besides art/plain.py: more colours, the ten metals, a star and a round gem."""
import math

from ..beasts.clay import ramp
from ..plain import METAL, box, flat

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


def star(c, x, y, r, col, lift=0, inner=.42, points=4):
    """A star of points tips, the first one up."""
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
