"""Training supplies (ContentDb.Training.cs): the shop's training glyph (the rations and gear: item_icons/; as worn: worn/practice.py)"""

from .core import hexc, shade

TRAINING_GLYPH = "#f2eee2"     # chalk


def training_glyph():
    """A cheap bark tablet with a chalk circle and cross scratched on it."""
    tab, g = hexc("#b8956a"), hexc(TRAINING_GLYPH)

    def draw(c):
        c.rect(0.16, 0.18, 0.84, 0.86, shade(tab, 0.7))
        c.rect(0.16, 0.14, 0.80, 0.82, tab)
        c.rect(0.22, 0.20, 0.74, 0.76, shade(tab, 1.08))
        c.circle(0.48, 0.48, 0.17, g)
        c.circle(0.48, 0.48, 0.12, shade(tab, 1.08))
        c.line([(0.30, 0.48), (0.66, 0.48)], g, 0.04)
        c.line([(0.48, 0.30), (0.48, 0.66)], g, 0.04)
    return draw


# Item id -> draw, for subjects.py.
TRAINING_ITEMS = {"glyph_training": training_glyph()}
