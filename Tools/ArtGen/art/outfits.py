"""Outfits"""

from .core import hexc, shade


def outfit(col, trim, hat="cap"):
    """A skilling outfit (one item for head, body and legs): a tunic with trousers under it and the trade's hat on top."""
    h, t = hexc(col), hexc(trim)
    dark = (28, 22, 18, 255)

    def draw(c):
        # trousers peeking out under the tunic
        c.rect(0.32, 0.74, 0.48, 0.94, shade(t, 0.55))
        c.rect(0.52, 0.74, 0.68, 0.94, shade(t, 0.45))
        # tunic
        c.poly([(0.16, 0.42), (0.32, 0.34), (0.68, 0.34), (0.84, 0.42), (0.78, 0.60), (0.70, 0.56),
                (0.70, 0.80), (0.30, 0.80), (0.30, 0.56), (0.22, 0.60)], h)
        c.poly([(0.50, 0.34), (0.68, 0.34), (0.84, 0.42), (0.78, 0.60), (0.70, 0.56), (0.70, 0.80), (0.50, 0.80)], shade(h, 0.8))
        c.poly([(0.42, 0.34), (0.50, 0.44), (0.58, 0.34)], dark)  # neck
        c.rect(0.30, 0.66, 0.70, 0.71, shade(t, 0.8))  # belt
        c.rect(0.46, 0.65, 0.54, 0.72, t)
        c.ellipse(0.34, 0.40, 0.42, 0.48, shade(h, 1.3))
        # hat
        if hat == "toque":
            c.rect(0.36, 0.20, 0.64, 0.30, hexc("#f2efe6"))
            c.ellipse(0.30, 0.04, 0.70, 0.26, hexc("#f2efe6"))
            c.ellipse(0.50, 0.06, 0.70, 0.24, hexc("#d8d4c8"))
        elif hat == "hood":
            c.ellipse(0.32, 0.06, 0.68, 0.34, shade(h, 0.7))
            c.ellipse(0.40, 0.14, 0.60, 0.32, dark)
        elif hat == "tricorn":
            c.poly([(0.22, 0.26), (0.36, 0.10), (0.64, 0.10), (0.78, 0.26), (0.50, 0.20)], shade(t, 0.5))
            c.line([(0.24, 0.25), (0.50, 0.19), (0.76, 0.25)], t, 0.03)
        else:  # a cap with a brim
            c.ellipse(0.34, 0.08, 0.66, 0.30, shade(t, 0.9))
            c.rect(0.34, 0.19, 0.66, 0.27, shade(t, 0.9))
            c.rect(0.30, 0.25, 0.74, 0.30, shade(t, 0.6))
            c.ellipse(0.40, 0.11, 0.50, 0.18, shade(t, 1.3))
    return draw


# Skilling outfits (ContentDb.SkillingOutfits): tunic colour, trim, hat.
OUTFITS = {
    "woodcutting": ("#a83a32", "#6a5a3a", "cap"), "mining": ("#8a6a4a", "#e0c04a", "cap"),
    "fishing": ("#e0b84a", "#3f6a8a", "cap"), "foraging": ("#6a8a3a", "#c97aa0", "cap"),
    "thieving": ("#3a3448", "#9a72c4", "hood"), "sailing": ("#e8e4dc", "#2f5a8a", "tricorn"),
    "smithing": ("#5a4a3e", "#d0663c", "cap"), "cooking": ("#ece8dc", "#d99a3f", "toque"),
    "crafting": ("#5fb0a0", "#8a6a4a", "cap"), "fletching": ("#5a7a4a", "#b89a5a", "hood"),
    "inscription": ("#6f86d6", "#e6dcc4", "hood"),
}

def skill_gloves(col, trim, emblem):
    """Level 99 skill gloves (ContentDb.SkillGloves): a glove in the trade's colour, a gold cuff and the trade's emblem."""
    h, t = hexc(col), hexc(trim)
    gold, gold_lt = hexc("#e0b040"), hexc("#fff0a0")
    outline = (28, 22, 18, 255)

    def draw(c):
        hand = [(0.24, 0.80), (0.20, 0.44), (0.30, 0.16), (0.40, 0.38), (0.44, 0.10), (0.54, 0.38),
                (0.60, 0.14), (0.68, 0.42), (0.82, 0.34), (0.76, 0.64), (0.70, 0.80)]
        c.poly([(x + 0.02, y + 0.02) for x, y in hand], outline)
        c.poly(hand, h)
        c.poly([(0.50, 0.40), (0.54, 0.38), (0.60, 0.14), (0.68, 0.42), (0.82, 0.34), (0.76, 0.64), (0.70, 0.80), (0.50, 0.80)], shade(h, 0.82))
        c.rect(0.20, 0.76, 0.74, 0.94, gold)  # the gold cuff marks level 99
        c.rect(0.20, 0.76, 0.74, 0.79, gold_lt)
        c.rect(0.20, 0.91, 0.74, 0.94, shade(gold, 0.7))
        c.circle(0.47, 0.585, 0.12, shade(t, 0.55))  # emblem disc
        c.circle(0.47, 0.57, 0.10, t)
        e = shade(t, 0.35)
        if emblem == "leaf":
            c.ellipse(0.40, 0.53, 0.54, 0.61, e)
        elif emblem == "gem":
            c.poly([(0.47, 0.49), (0.53, 0.56), (0.47, 0.64), (0.41, 0.56)], e)
        elif emblem == "fish":
            c.ellipse(0.40, 0.54, 0.51, 0.60, e)
            c.poly([(0.50, 0.57), (0.55, 0.53), (0.55, 0.61)], e)
        elif emblem == "flower":
            for dx, dy in ((0, -0.04), (0.04, 0), (0, 0.04), (-0.04, 0)):
                c.circle(0.47 + dx, 0.57 + dy, 0.025, e)
        elif emblem == "mask":
            c.rect(0.40, 0.54, 0.54, 0.60, e)
        elif emblem == "anchor":
            c.rect(0.46, 0.50, 0.48, 0.63, e)
            c.rect(0.42, 0.61, 0.52, 0.63, e)
        elif emblem == "hammer":
            c.rect(0.41, 0.51, 0.53, 0.55, e)
            c.rect(0.46, 0.55, 0.48, 0.64, e)
        elif emblem == "flame":
            c.poly([(0.47, 0.49), (0.53, 0.60), (0.47, 0.64), (0.41, 0.60)], e)
        elif emblem == "star":
            c.poly([(0.47, 0.49), (0.49, 0.55), (0.54, 0.56), (0.50, 0.59), (0.51, 0.64), (0.47, 0.61),
                    (0.43, 0.64), (0.44, 0.59), (0.40, 0.56), (0.45, 0.55)], e)
        elif emblem == "feather":
            c.line([(0.42, 0.63), (0.52, 0.50)], e, 0.03)
        else:  # quill: a nib
            c.poly([(0.43, 0.50), (0.51, 0.50), (0.47, 0.64)], e)
    return draw


# Skill gloves (ContentDb.SkillGloves): glove colour, emblem disc colour, emblem.
SKILL_GLOVES = {
    "woodcutting": ("#a83a32", "#8ac05a", "leaf"), "mining": ("#8a6a4a", "#7ab0e8", "gem"),
    "fishing": ("#3f6a8a", "#e0b84a", "fish"), "foraging": ("#6a8a3a", "#e8a0c0", "flower"),
    "thieving": ("#3a3448", "#9a72c4", "mask"), "sailing": ("#2f5a8a", "#e8e4dc", "anchor"),
    "smithing": ("#5a4a3e", "#d0663c", "hammer"), "cooking": ("#ece8dc", "#e08a3a", "flame"),
    "crafting": ("#5fb0a0", "#f0d870", "star"), "fletching": ("#5a7a4a", "#e8dcc0", "feather"),
    "inscription": ("#6f86d6", "#e6dcc4", "quill"),
}

# Wish orbs (ContentDb, GameContent.WishOrbList): red glass with 1-7 bright star pips; the 7th's centre pip is a lemon.
_WISH_PIPS = {
    1: [(0, 0)],
    2: [(-3, -2), (3, 2)],
    3: [(0, -4), (-4, 3), (4, 3)],
    4: [(-3, -3), (3, -3), (-3, 3), (3, 3)],
    5: [(0, 0), (-4, -4), (4, -4), (-4, 4), (4, 4)],
    6: [(-3, -5), (3, -5), (-5, 0), (5, 0), (-3, 5), (3, 5)],
    7: [(0, 0), (-3, -6), (3, -6), (-6, 0), (6, 0), (-3, 6), (3, 6)],
}


def wish_orb(stars, glass="#d22a1a", pip="#ffc21a", glint="#fff4b0"):
    g, pip, glint = hexc(glass), hexc(pip), hexc(glint)
    u = 1 / 32

    def draw(c):
        c.circle(0.5, 0.53, 0.40, shade(g, 0.72))
        c.circle(0.48, 0.50, 0.37, g)
        c.circle(0.44, 0.45, 0.27, shade(g, 1.25))
        for i, (dx, dy) in enumerate(_WISH_PIPS[stars]):
            px, py = (15 + dx) * u, (16 + dy) * u
            if stars == 7 and i == 0:
                lemon = hexc("#ffe94a")
                c.rect(14 * u, 15 * u, 18 * u, 18 * u, lemon)
                c.rect(13 * u, 16 * u, 19 * u, 17 * u, lemon)
                c.rect(16 * u, 14 * u, 17 * u, 15 * u, hexc("#3f9a3a"))
                continue
            c.rect(px - u, py, px + 2 * u, py + u, pip)   # plus-shaped pip, bright centre
            c.rect(px, py - u, px + u, py + 2 * u, pip)
            c.rect(px, py, px + u, py + u, glint)
        c.ellipse(0.28, 0.24, 0.40, 0.32, hexc("#fff6d8"))
    return draw
