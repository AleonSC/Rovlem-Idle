"""Herblore: potions (round flasks, by colour), the empty vial, the apothecary table, pestle tools, the skill icon and the pet."""

from .core import hexc, shade
from .pets import _eye

# Potions (ContentDb.PotionRows): liquid colour and flask shape ("round" flask, "tall" phial, "elixir" star-stoppered).
POTIONS = {
    "nettle_draught": ("#6ea43c", "round"), "ashen_draught": ("#8a8a94", "tall"), "berry_brawn": ("#c23a5a", "round"),
    "barkskin_tonic": ("#9a6e3c", "round"), "sage_focus": ("#7aae7a", "tall"), "mint_mending": ("#5ad2a0", "round"),
    "mushroom_might": ("#b07a4a", "round"), "thyme_haste": ("#4ec0e0", "tall"), "lavender_focus": ("#a07ad2", "round"),
    "moonleaf_fortune": ("#b8d2fa", "tall"), "sunfruit_vigor": ("#f0b03a", "tall"), "glowcap_fury": ("#ee8a2a", "round"),
    "starfruit_swiftness": ("#f6e27a", "tall"), "starbloom_elixir": ("#f8e88a", "elixir"),
}

GLASS = "#d4e8f0"
CORK = "#9a6a3c"


def _flask(c, liquid, shape, fill=0.62):
    glass = hexc(GLASS)
    edge = shade(glass, 0.55)
    if shape == "tall":
        c.rect(0.34, 0.24, 0.66, 0.92, edge)
        c.rect(0.37, 0.26, 0.63, 0.89, glass)
        if liquid is not None:
            top = 0.89 - 0.6 * fill
            c.rect(0.37, top, 0.63, 0.89, liquid)
            c.rect(0.37, top, 0.63, top + 0.04, shade(liquid, 1.35))
        c.rect(0.40, 0.30, 0.44, 0.62, (255, 255, 255, 200))
        c.rect(0.36, 0.10, 0.64, 0.24, hexc(CORK))
        c.rect(0.36, 0.10, 0.64, 0.13, shade(hexc(CORK), 1.3))
        return
    c.circle(0.50, 0.66, 0.30, edge)
    c.circle(0.50, 0.66, 0.27, glass)
    if liquid is not None:
        # The liquid fills the bottom of the bowl: a disc clipped by a band, drawn as stacked rects.
        top = 0.93 - 0.54 * fill
        y = top
        while y < 0.92:
            dy = abs(0.66 - y - 0.015)
            half = max(0.0, (0.27 ** 2 - dy ** 2)) ** 0.5
            c.rect(0.50 - half, y, 0.50 + half, y + 0.03, liquid)
            y += 0.03
        half = max(0.0, (0.27 ** 2 - (0.66 - top) ** 2)) ** 0.5
        c.rect(0.50 - half, top, 0.50 + half, top + 0.03, shade(liquid, 1.35))
    c.rect(0.42, 0.22, 0.58, 0.42, edge)
    c.rect(0.44, 0.24, 0.56, 0.42, glass)
    c.circle(0.38, 0.58, 0.04, (255, 255, 255, 210))
    if shape == "elixir":  # a gold star stopper
        c.poly([(0.50, 0.02), (0.56, 0.14), (0.68, 0.15), (0.58, 0.22), (0.62, 0.32), (0.50, 0.25), (0.38, 0.32), (0.42, 0.22), (0.32, 0.15), (0.44, 0.14)], hexc("#f3cd75"))
    else:
        c.rect(0.40, 0.10, 0.60, 0.24, hexc(CORK))
        c.rect(0.40, 0.10, 0.60, 0.13, shade(hexc(CORK), 1.3))


def potion(potion_id):
    """A potion: its flask with the brew inside."""
    col, shape = POTIONS[potion_id]

    def draw(c):
        c.ellipse(0.22, 0.88, 0.78, 0.98, (0, 0, 0, 60))
        _flask(c, hexc(col), shape)
    return draw


def vial():
    """The Empty Vial (bought in the Herblore shop)."""
    def draw(c):
        c.ellipse(0.28, 0.88, 0.72, 0.98, (0, 0, 0, 60))
        _flask(c, None, "tall")
    return draw


def apothecary_table():
    """Herblore's workplace: a table with a mortar, a rack of vials and a herb bundle."""
    wood, dark = hexc("#8a5a32"), hexc("#5a3b1f")
    stone = hexc("#9a9288")

    def draw(c):
        c.rect(0.06, 0.52, 0.94, 0.62, dark)
        c.rect(0.06, 0.52, 0.94, 0.58, wood)
        for x in (0.12, 0.84):
            c.rect(x, 0.62, x + 0.06, 0.94, dark)
        c.ellipse(0.12, 0.38, 0.40, 0.56, shade(stone, 0.75))  # mortar
        c.ellipse(0.12, 0.36, 0.40, 0.46, stone)
        c.line([(0.30, 0.40), (0.40, 0.18)], shade(stone, 1.2), 0.05)  # pestle
        c.rect(0.52, 0.46, 0.90, 0.52, dark)  # vial rack
        for k, col in enumerate(("#c23a5a", "#4ec0e0", "#6ea43c", "#f0b03a")):
            x = 0.56 + k * 0.085
            c.rect(x, 0.28, x + 0.05, 0.48, hexc(GLASS))
            c.rect(x, 0.38, x + 0.05, 0.48, hexc(col))
        c.line([(0.20, 0.06), (0.20, 0.20)], dark, 0.02)  # hanging herbs
        c.poly([(0.13, 0.20), (0.27, 0.20), (0.22, 0.34), (0.18, 0.34)], hexc("#5a9a4a"))
    return draw


def icon_mortar():
    """Herblore's skill icon: a mortar and pestle with two leaves."""
    stone = hexc("#a8a094")

    def draw(c):
        c.line([(0.66, 0.08), (0.42, 0.52)], shade(stone, 0.6), 0.12)
        c.line([(0.66, 0.08), (0.42, 0.52)], shade(stone, 1.2), 0.07)
        c.poly([(0.14, 0.50), (0.86, 0.50), (0.76, 0.82), (0.24, 0.82)], shade(stone, 0.8))
        c.rect(0.10, 0.46, 0.90, 0.54, stone)
        c.rect(0.10, 0.46, 0.90, 0.48, shade(stone, 1.3))
        c.rect(0.34, 0.82, 0.66, 0.92, shade(stone, 0.65))
        c.poly([(0.18, 0.46), (0.06, 0.20), (0.34, 0.38)], hexc("#6ab04a"))
        c.poly([(0.82, 0.46), (0.96, 0.24), (0.70, 0.38)], hexc("#4e9a3e"))
    return draw


def tool_pestle(metal):
    """Herblore's tool tiers: a pestle in the tier's metal over a stone mortar."""
    m = hexc(metal)
    stone = hexc("#8a8278")

    def draw(c):
        c.poly([(0.18, 0.56), (0.82, 0.56), (0.72, 0.86), (0.28, 0.86)], shade(stone, 0.8))
        c.rect(0.14, 0.52, 0.86, 0.60, stone)
        c.line([(0.74, 0.08), (0.46, 0.56)], shade(m, 0.7), 0.12)
        c.line([(0.74, 0.08), (0.46, 0.56)], m, 0.08)
        c.circle(0.74, 0.08, 0.06, shade(m, 1.25))
    return draw


def pet_toad():
    """Bubbles the Toad: a plump green toad with a bubble floating up."""
    green, belly = hexc("#6a9a3a"), hexc("#c8d88a")

    def draw(c):
        c.ellipse(0.16, 0.84, 0.84, 0.96, (0, 0, 0, 60))
        c.ellipse(0.14, 0.42, 0.86, 0.92, green)
        c.ellipse(0.30, 0.62, 0.70, 0.90, belly)
        c.circle(0.32, 0.42, 0.11, green)
        c.circle(0.68, 0.42, 0.11, green)
        _eye(c, 0.32, 0.41)
        _eye(c, 0.68, 0.41)
        c.line([(0.40, 0.58), (0.60, 0.58)], shade(green, 0.5), 0.02)
        for x, y in ((0.20, 0.70), (0.80, 0.66), (0.50, 0.52)):
            c.circle(x, y, 0.03, shade(green, 0.75))  # warts
        c.circle(0.80, 0.18, 0.08, hexc("#a8e0f0"))  # bubble
        c.circle(0.78, 0.16, 0.02, (255, 255, 255, 230))
    return draw
