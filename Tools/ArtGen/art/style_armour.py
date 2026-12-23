"""Style armour: Ranged leather, Magic robes"""

from .core import hexc, shade


# Leather tiers (ContentDb.LeatherTiers): hide colour, stitching/trim colour
LEATHER = {"leather": ("#9a6a3c", "#e6dcc4"), "studded": ("#a0522a", "#e0a838"), "hardleather": ("#5a3520", "#a8b0b8"), "bogleather": ("#33402a", "#7a8a48"), "trollhide": ("#6a7a52", "#3a3226"),
           "scaleleather": ("#4a6e80", "#c4d4dc"), "wyvernhide": ("#3f7a62", "#c9b26a"), "frostfur": ("#d4e2ea", "#5a8ab0"), "drakehide": ("#9a3a2a", "#f0c04a"),
           "rifthide": ("#2a1e44", "#7ff0e0")}
HIDES = {"hide_leather": "leather", "hide_tanned": "studded", "hide_hard": "hardleather", "hide_bog": "bogleather", "hide_troll": "trollhide", "hide_scale": "scaleleather", "hide_frost": "frostfur", "hide_wyvern": "wyvernhide", "hide_drake": "drakehide", "hide_rift": "rifthide"}
# Robe tiers (ContentDb.RobeTiers): cloth colour, the tier's glyph for the trim
ROBES = {"apprentice": ("#5a6aa8", "air"), "initiate": ("#6a5a3a", "earth"), "adept": ("#a83a3a", "fire"), "scholar": ("#3a6a5a", "dust"), "mystic": ("#3a4a8a", "storm"),
         "sage": ("#6a7a3a", "steam"), "arcane": ("#4a2a5a", "magma"), "archmage": ("#6a2a3a", "void"), "void": ("#22182e", "void"),
         "astral": ("#1e2a5a", "soul")}


def hide(col, trim):
    """A stretched-out pelt: four legs and a scruffy edge."""
    h, t = hexc(col), hexc(trim)

    def draw(c):
        c.poly([(0.20, 0.20), (0.36, 0.26), (0.64, 0.26), (0.80, 0.20), (0.74, 0.40), (0.78, 0.62), (0.86, 0.82), (0.66, 0.76),
                (0.50, 0.86), (0.34, 0.76), (0.14, 0.82), (0.22, 0.62), (0.26, 0.40)], h)
        c.poly([(0.50, 0.26), (0.64, 0.26), (0.80, 0.20), (0.74, 0.40), (0.78, 0.62), (0.86, 0.82), (0.66, 0.76), (0.50, 0.86)], shade(h, 0.8))
        c.ellipse(0.34, 0.36, 0.66, 0.70, shade(h, 1.15))
        c.line([(0.50, 0.30), (0.50, 0.80)], shade(h, 0.65), 0.025)  # spine
        for x, y in ((0.40, 0.44), (0.58, 0.56), (0.44, 0.64)):
            c.circle(x, y, 0.025, shade(t, 0.9))  # markings
    return draw


def thread():
    """A wooden spool wound with pale flax thread, a loose end hanging off."""
    wood, cord = hexc("#8a6237"), hexc("#e6dcc4")

    def draw(c):
        c.rect(0.26, 0.16, 0.74, 0.26, wood)  # top and bottom flanges
        c.rect(0.26, 0.74, 0.74, 0.84, shade(wood, 0.8))
        c.rect(0.32, 0.26, 0.68, 0.74, cord)
        c.rect(0.50, 0.26, 0.68, 0.74, shade(cord, 0.82))
        for y in (0.34, 0.44, 0.54, 0.64):
            c.line([(0.32, y), (0.68, y + 0.04)], shade(cord, 0.7), 0.015)
        c.line([(0.68, 0.60), (0.80, 0.72), (0.76, 0.90)], cord, 0.025)
    return draw


def cotton():
    """Three fluffy white bolls on a brown husk."""
    husk, fluff = hexc("#7a5130"), hexc("#f4f0e8")

    def draw(c):
        c.line([(0.50, 0.90), (0.50, 0.62)], hexc("#5f7a3a"), 0.05)
        c.poly([(0.30, 0.66), (0.50, 0.56), (0.70, 0.66), (0.50, 0.76)], husk)
        for x, y, r in ((0.34, 0.46, 0.17), (0.66, 0.46, 0.17), (0.50, 0.34, 0.19)):
            c.circle(x, y, r, shade(fluff, 0.85))
            c.circle(x - 0.02, y - 0.02, r - 0.03, fluff)
    return draw


def cloth():
    """A folded bolt of woven cotton cloth."""
    cl = hexc("#e8dcc0")

    def draw(c):
        c.poly([(0.14, 0.40), (0.62, 0.24), (0.86, 0.36), (0.38, 0.54)], shade(cl, 1.1))  # top fold
        c.poly([(0.14, 0.40), (0.38, 0.54), (0.38, 0.80), (0.14, 0.66)], shade(cl, 0.9))
        c.poly([(0.38, 0.54), (0.86, 0.36), (0.86, 0.62), (0.38, 0.80)], shade(cl, 0.75))
        for y in (0.60, 0.68):
            c.line([(0.40, y), (0.84, y - 0.16)], shade(cl, 0.6), 0.015)  # layers
        c.line([(0.30, 0.38), (0.70, 0.26)], hexc("#c9a678"), 0.02)  # weave
    return draw
