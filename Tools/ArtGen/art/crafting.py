"""Crafting"""

from .core import hexc, shade
from .pets import _eye


TOTEM_WOOD = {"normal": "#8a5a32", "oak": "#6e4a2a", "willow": "#7a7444", "maple": "#7a4a2a", "yew": "#5a3a28",
              "ironwood": "#4f5560", "elderwood": "#4a3a5a"}
WEAPON_WOOD = {"hickory": "#b08c58", "mahogany": "#8c3428", "ebony": "#4a4452"}  # bows and staves only, no totems (ContentDb.WoodWeapons)


# The gem each wood's totem is carved with (ContentDb.CraftingRecipes): its eyes and its belly.
TOTEM_GEM = {"normal": None, "oak": "amethyst", "willow": "amethyst", "maple": "sapphire", "yew": "emerald",
             "ironwood": "ruby", "elderwood": "diamond"}


def totem_id(wood, bone):
    return ("bone_totem_" if bone else "totem_") + wood


# Gems (ContentDb.Gems): their colour, for its rock (the gem and its jewellery: item_icons/).
GEMS = {"amethyst": "#9a5fd0", "sapphire": "#3f6fd0", "emerald": "#3fae6a", "ruby": "#d0405a", "diamond": "#dff2ff"}
# Jewellery metals (ContentDb: bar_silver, bar_gold): the band or chain colour of skilling jewellery.
JEWEL_METALS = {"silver": "#d4dae2", "gold": "#e2b23f"}
# Skilling jewellery (ContentDb.JewelGems): <metal>_<gem>_band (ring) and _pendant (amulet).
JEWEL_GEMS = ["amethyst", "sapphire", "emerald", "ruby", "diamond"]


def icon_spool():
    """Crafting: a spool of thread with a carving knife across the front."""
    wood, wood_dark, wood_light = hexc("#7a5130"), hexc("#5a3b1f"), hexc("#a8774a")
    steel, steel_dark, steel_light = hexc("#a9b0ba"), hexc("#6e757f"), hexc("#e6ebf0")
    thread, flange = hexc("#e6dcc4"), hexc("#8a5a32")

    def draw(c):
        x0, y0, x1, y1 = 0.14, 0.08, 0.66, 0.74
        w, h = x1 - x0, y1 - y0
        f = h * 0.13
        c.rect(x0 + w * 0.12, y0 + f, x1 - w * 0.12, y1 - f, thread)
        c.rect(x0 + w * 0.5, y0 + f, x1 - w * 0.12, y1 - f, shade(thread, 0.82))
        for k in range(1, 5):  # windings
            y = y0 + f + (h - 2 * f) * k / 5
            c.line([(x0 + w * 0.12, y - h * 0.03), (x1 - w * 0.12, y + h * 0.03)], shade(thread, 0.72), 0.018)
        for fy in (y0, y1 - f):  # flanges
            c.rect(x0, fy, x1, fy + f, flange)
            c.rect(x0 + w * 0.5, fy, x1, fy + f, shade(flange, 0.75))
        c.line([(0.48, 0.60), (0.60, 0.78), (0.80, 0.84), (0.92, 0.76)], thread, 0.03)  # loose end
        # Knife across the front: handle bottom-left, blade up to the right.
        a, b, tip = (0.14, 0.92), (0.38, 0.66), (0.90, 0.20)
        c.line([a, b], wood, 0.09)
        c.circle(a[0], a[1], 0.045, wood_dark)
        c.line([(0.17, 0.86), (0.35, 0.67)], wood_light, 0.02)
        c.rect(b[0] - 0.035, b[1] - 0.035, b[0] + 0.035, b[1] + 0.035, hexc("#c9a13a"))  # collar
        dx, dy = tip[0] - b[0], tip[1] - b[1]
        n = (dx * dx + dy * dy) ** 0.5
        px, py = -dy / n, dx / n
        c.poly([(b[0] + px * 0.06, b[1] + py * 0.06), tip, (b[0] - px * 0.04, b[1] - py * 0.04)], steel)
        c.poly([(b[0] + px * 0.06, b[1] + py * 0.06), tip, b], steel_dark)
        c.line([b, tip], steel_light, 0.015)
    return draw


def pet_magpie():
    black, white, blue = hexc("#24262e"), hexc("#eef1f4"), hexc("#3a5aa8")

    def draw(c):
        c.poly([(0.62, 0.62), (0.96, 0.86), (0.90, 0.92), (0.58, 0.72)], blue)  # long tail
        c.ellipse(0.22, 0.38, 0.70, 0.80, black)
        c.ellipse(0.30, 0.56, 0.62, 0.80, white)  # belly
        c.ellipse(0.40, 0.44, 0.72, 0.64, blue)  # wing
        c.circle(0.32, 0.32, 0.15, black)  # head
        c.poly([(0.18, 0.32), (0.04, 0.36), (0.18, 0.38)], hexc("#3a3a3a"))  # beak
        c.line([(0.40, 0.80), (0.38, 0.92)], hexc("#3a3a3a"), 0.025)
        c.line([(0.50, 0.80), (0.52, 0.92)], hexc("#3a3a3a"), 0.025)
        c.circle(0.10, 0.44, 0.03, hexc("#e2b23f"))  # shiny thing
        _eye(c, 0.28, 0.30)
    return draw
