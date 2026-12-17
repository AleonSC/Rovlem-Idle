"""Style armour: Ranged leather, Magic robes"""

from .core import hexc, shade
from .inscription import GLYPHS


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


def leather_coif(col, trim):
    h, t = hexc(col), hexc(trim)

    def draw(c):
        c.ellipse(0.20, 0.16, 0.80, 0.76, h)  # hood
        c.rect(0.20, 0.46, 0.80, 0.86, h)
        c.ellipse(0.50, 0.16, 0.80, 0.76, shade(h, 0.8))
        c.rect(0.50, 0.46, 0.80, 0.86, shade(h, 0.8))
        c.ellipse(0.32, 0.38, 0.68, 0.80, (28, 22, 18, 255))  # face opening
        c.ellipse(0.36, 0.42, 0.64, 0.78, hexc("#e0b08a"))
        c.ellipse(0.50, 0.42, 0.64, 0.78, hexc("#c89470"))
        c.line([(0.32, 0.30), (0.50, 0.22), (0.68, 0.30)], t, 0.03)  # stitched seam
        c.ellipse(0.28, 0.22, 0.40, 0.32, shade(h, 1.35))
    return draw


def leather_body(col, trim):
    h, t = hexc(col), hexc(trim)

    def draw(c):
        c.poly([(0.14, 0.24), (0.32, 0.16), (0.68, 0.16), (0.86, 0.24), (0.80, 0.48), (0.72, 0.44),
                (0.70, 0.88), (0.30, 0.88), (0.28, 0.44), (0.20, 0.48)], h)
        c.poly([(0.50, 0.16), (0.68, 0.16), (0.86, 0.24), (0.80, 0.48), (0.72, 0.44), (0.70, 0.88), (0.50, 0.88)], shade(h, 0.8))
        c.poly([(0.40, 0.16), (0.50, 0.30), (0.60, 0.16)], (28, 22, 18, 255))  # neck
        for y in (0.40, 0.52, 0.64, 0.76):
            c.line([(0.44, y), (0.56, y + 0.03)], t, 0.02)  # laces
        c.rect(0.30, 0.66, 0.70, 0.72, shade(h, 0.6))  # belt
        c.rect(0.46, 0.65, 0.54, 0.73, t)
        c.ellipse(0.32, 0.26, 0.42, 0.36, shade(h, 1.3))
    return draw


def leather_chaps(col, trim):
    h, t = hexc(col), hexc(trim)

    def draw(c):
        c.rect(0.24, 0.14, 0.76, 0.26, shade(h, 0.7))  # belt
        c.rect(0.46, 0.15, 0.54, 0.25, t)
        c.poly([(0.24, 0.24), (0.48, 0.24), (0.46, 0.90), (0.24, 0.90)], h)
        c.poly([(0.52, 0.24), (0.76, 0.24), (0.76, 0.90), (0.54, 0.90)], shade(h, 0.8))
        for x in (0.27, 0.73):
            c.line([(x, 0.32), (x, 0.84)], t, 0.02)  # side stitching
        c.ellipse(0.30, 0.34, 0.40, 0.46, shade(h, 1.3))
    return draw


def robe_hat(col, glyph_el):
    cl, g = hexc(col), hexc(GLYPHS[glyph_el])

    def draw(c):
        c.ellipse(0.08, 0.70, 0.92, 0.88, shade(cl, 0.7))  # brim
        c.ellipse(0.08, 0.66, 0.92, 0.82, cl)
        c.poly([(0.30, 0.74), (0.44, 0.30), (0.64, 0.10), (0.58, 0.34), (0.70, 0.74)], cl)  # cone, tip bent over
        c.poly([(0.50, 0.74), (0.54, 0.30), (0.64, 0.10), (0.58, 0.34), (0.70, 0.74)], shade(cl, 0.78))
        c.rect(0.31, 0.62, 0.69, 0.68, g)  # band in the glyph's colour
        c.circle(0.50, 0.50, 0.05, shade(g, 1.2))
    return draw


def robe_top(col, glyph_el):
    cl, g = hexc(col), hexc(GLYPHS[glyph_el])

    def draw(c):
        c.poly([(0.10, 0.30), (0.32, 0.14), (0.68, 0.14), (0.90, 0.30), (0.86, 0.60), (0.74, 0.56),
                (0.76, 0.90), (0.24, 0.90), (0.26, 0.56), (0.14, 0.60)], cl)
        c.poly([(0.50, 0.14), (0.68, 0.14), (0.90, 0.30), (0.86, 0.60), (0.74, 0.56), (0.76, 0.90), (0.50, 0.90)], shade(cl, 0.78))
        c.poly([(0.38, 0.14), (0.50, 0.34), (0.62, 0.14)], (28, 22, 18, 255))  # neck
        c.line([(0.38, 0.16), (0.50, 0.36), (0.62, 0.16)], g, 0.03)  # collar trim
        c.line([(0.50, 0.36), (0.50, 0.88)], g, 0.03)
        c.line([(0.12, 0.58), (0.26, 0.54)], g, 0.03)  # cuffs
        c.line([(0.74, 0.54), (0.88, 0.58)], g, 0.03)
        c.circle(0.38, 0.62, 0.045, shade(g, 1.2))  # rune mark
    return draw


def robe_bottom(col, glyph_el):
    cl, g = hexc(col), hexc(GLYPHS[glyph_el])

    def draw(c):
        c.rect(0.28, 0.14, 0.72, 0.24, shade(cl, 0.7))  # waist sash
        c.rect(0.28, 0.17, 0.72, 0.21, g)
        c.poly([(0.28, 0.22), (0.72, 0.22), (0.84, 0.88), (0.16, 0.88)], cl)  # skirt
        c.poly([(0.50, 0.22), (0.72, 0.22), (0.84, 0.88), (0.50, 0.88)], shade(cl, 0.78))
        c.line([(0.18, 0.84), (0.82, 0.84)], g, 0.04)  # hem
        for x in (0.36, 0.64):
            c.line([(x, 0.30), (x - 0.03 if x < 0.5 else x + 0.03, 0.80)], shade(cl, 0.62), 0.02)  # folds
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
