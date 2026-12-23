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
        elif hat == "stars":  # a deep hood lined with night, stars sewn round it and down the coat
            c.ellipse(0.30, 0.04, 0.70, 0.36, h)
            c.ellipse(0.50, 0.06, 0.70, 0.36, shade(h, 0.8))
            c.ellipse(0.38, 0.12, 0.62, 0.34, hexc("#171c40"))
            for x, y in ((0.34, 0.14), (0.50, 0.06), (0.66, 0.14), (0.24, 0.48), (0.38, 0.56), (0.62, 0.50), (0.76, 0.52), (0.44, 0.76), (0.60, 0.76)):
                c.circle(x, y, 0.022, t)
        elif hat == "fur":  # a felt hat in a band of fur, a feather in it; fur round the shoulders
            c.line([(0.62, 0.18), (0.78, 0.02)], hexc("#c2483f"), 0.06)
            c.ellipse(0.36, 0.06, 0.64, 0.28, shade(h, 0.85))
            for k in range(6):
                c.circle(0.32 + k * 0.072, 0.24, 0.055, shade(t, 1.15 if k % 2 else 0.85))
            for k in range(7):
                c.circle(0.26 + k * 0.08, 0.38, 0.05, shade(t, 0.85 if k % 2 else 1.15))
        if hat == "apron":  # the carpenter: a leather apron over the tunic (nails and a pencil in its pocket), then the cap
            leather = hexc("#7a5030")
            c.poly([(0.36, 0.40), (0.64, 0.40), (0.68, 0.86), (0.32, 0.86)], leather)
            c.poly([(0.50, 0.40), (0.64, 0.40), (0.68, 0.86), (0.50, 0.86)], shade(leather, 0.82))
            c.rect(0.38, 0.60, 0.62, 0.70, shade(leather, 1.2))  # the nail pocket
            c.rect(0.42, 0.56, 0.44, 0.62, hexc("#9aa0a8"))  # nails in it
            c.rect(0.52, 0.55, 0.54, 0.62, hexc("#e0b040"))  # and a pencil
            c.line([(0.36, 0.40), (0.42, 0.34)], shade(leather, 0.6), 0.02)
            c.line([(0.64, 0.40), (0.58, 0.34)], shade(leather, 0.6), 0.02)
        if hat in ("cap", "apron"):  # a cap with a brim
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
    "inscription": ("#6f86d6", "#e6dcc4", "hood"), "farming": ("#4a6a9a", "#e0c070", "cap"),
    "cartography": ("#6a5a3e", "#8a9bb0", "tricorn"), "devotion": ("#5a4a4e", "#b8475e", "hood"),
    "herblore": ("#4e7a3e", "#d8c890", "hood"), "husbandry": ("#7a5a3a", "#d8b860", "cap"),
    "construction": ("#c2804a", "#5a4a3a", "apron"), "arcana": ("#5a3e8a", "#d6c4ff", "hood"),
    "hunter": ("#3f6b5a", "#b88a5a", "fur"), "divination": ("#2f7f80", "#c8f0e0", "stars"),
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
        elif emblem == "sprout":
            c.line([(0.47, 0.64), (0.47, 0.54)], e, 0.025)
            c.ellipse(0.40, 0.50, 0.47, 0.56, e)
            c.ellipse(0.47, 0.49, 0.54, 0.55, e)
        elif emblem == "compass":  # a needle, north half red
            c.poly([(0.47, 0.49), (0.50, 0.57), (0.44, 0.57)], hexc("#c8402e"))
            c.poly([(0.47, 0.65), (0.50, 0.57), (0.44, 0.57)], e)
        elif emblem == "paw":
            c.ellipse(0.42, 0.56, 0.52, 0.64, e)
            for dx, dy in ((-0.055, 0.0), (0.0, -0.035), (0.055, 0.0)):
                c.circle(0.47 + dx, 0.545 + dy, 0.02, e)
        elif emblem == "eye":
            c.poly([(0.39, 0.57), (0.47, 0.50), (0.55, 0.57), (0.47, 0.64)], e)
            c.circle(0.47, 0.57, 0.03, t)
        elif emblem == "feather":
            c.line([(0.42, 0.63), (0.52, 0.50)], e, 0.03)
        else:  # quill: a nib
            c.poly([(0.43, 0.50), (0.51, 0.50), (0.47, 0.64)], e)
    return draw
