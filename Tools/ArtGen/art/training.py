"""Training supplies (ContentDb.Training.cs): the shop's rations, training ammo and training gear"""

from .core import hexc, shade

TRAINING_GLYPH = "#f2eee2"     # chalk
TRAINING_BLADE, TRAINING_GUARD, TRAINING_GRIP = "#9aa0a4", "#7a5130", "#a08a62"


def training_arrows():
    """Three practice arrows: plain shafts with padded cloth knobs for heads."""
    w, knob, f = hexc("#d8c49a"), hexc("#e8e0cc"), hexc("#b8b0a0")

    def draw(c):
        for dx, dy in ((-0.10, 0.06), (0.0, 0.0), (0.08, 0.10)):
            x0, y0, x1, y1 = 0.18 + dx, 0.80 + dy, 0.74 + dx, 0.24 + dy
            c.line([(x0, y0), (x1, y1)], shade(w, 0.7), 0.065)
            c.line([(x0, y0), (x1, y1)], w, 0.035)
            c.circle(x1 + 0.02, y1 - 0.02, 0.065, shade(knob, 0.7))  # the padded knob
            c.circle(x1 + 0.01, y1 - 0.03, 0.05, knob)
            c.poly([(x0, y0), (x0 + 0.10, y0 - 0.10), (x0 + 0.02, y0 - 0.14), (x0 - 0.06, y0 - 0.04)], f)
            c.poly([(x0, y0), (x0 + 0.10, y0 - 0.10), (x0 + 0.14, y0 - 0.02), (x0 + 0.04, y0 + 0.06)], shade(f, 0.8))
    return draw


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


def hardtack():
    """A square ship's biscuit, pricked with holes."""
    b = hexc("#d9b77a")

    def draw(c):
        c.rect(0.18, 0.24, 0.84, 0.86, shade(b, 0.65))
        c.rect(0.16, 0.20, 0.80, 0.80, b)
        c.rect(0.16, 0.20, 0.80, 0.30, shade(b, 1.15))
        for x in (0.30, 0.48, 0.66):
            for y in (0.40, 0.56, 0.70):
                c.circle(x, y, 0.025, shade(b, 0.6))
    return draw


def trail_biscuit():
    """Two round oat biscuits on a square of waxed paper."""
    paper, b = hexc("#ece4c8"), hexc("#c99a52")

    def draw(c):
        c.poly([(0.10, 0.50), (0.50, 0.18), (0.90, 0.50), (0.50, 0.86)], shade(paper, 0.85))
        c.poly([(0.10, 0.48), (0.50, 0.16), (0.90, 0.48), (0.50, 0.82)], paper)
        for x, y in ((0.38, 0.56), (0.60, 0.44)):
            c.circle(x, y + 0.03, 0.17, shade(b, 0.65))
            c.circle(x, y, 0.17, b)
            for ox, oy in ((-0.06, -0.04), (0.05, -0.02), (0.0, 0.06)):
                c.circle(x + ox, y + oy, 0.025, shade(b, 1.3))  # oats
    return draw


def trail_ration():
    """A cloth bundle tied at the top: bread and an apple peeking out."""
    cloth, tie = hexc("#c2483f"), hexc("#e8dcc0")

    def draw(c):
        c.circle(0.62, 0.30, 0.10, hexc("#d84a3a"))  # apple
        c.ellipse(0.24, 0.22, 0.52, 0.40, hexc("#c98a3d"))  # bread heel
        c.poly([(0.20, 0.40), (0.80, 0.40), (0.88, 0.80), (0.12, 0.80)], cloth)
        c.poly([(0.50, 0.40), (0.80, 0.40), (0.88, 0.80), (0.50, 0.80)], shade(cloth, 0.8))
        for x in (0.30, 0.50, 0.70):
            for y in (0.52, 0.68):
                c.rect(x - 0.03, y - 0.03, x + 0.03, y + 0.03, shade(cloth, 1.35))  # check pattern
        c.rect(0.20, 0.38, 0.80, 0.44, tie)
        c.poly([(0.46, 0.40), (0.36, 0.30), (0.42, 0.42)], tie)
        c.poly([(0.54, 0.40), (0.66, 0.30), (0.58, 0.42)], tie)
    return draw


def field_ration():
    """A dented tin of stew with a paper label."""
    tin, label = hexc("#9aa4ac"), hexc("#7a8a48")

    def draw(c):
        c.rect(0.24, 0.26, 0.76, 0.84, tin)
        c.rect(0.50, 0.26, 0.76, 0.84, shade(tin, 0.8))
        c.ellipse(0.24, 0.18, 0.76, 0.34, shade(tin, 1.2))
        c.ellipse(0.30, 0.21, 0.70, 0.31, shade(tin, 0.9))
        c.ellipse(0.24, 0.76, 0.76, 0.90, shade(tin, 0.7))
        c.rect(0.24, 0.42, 0.76, 0.70, label)
        c.rect(0.50, 0.42, 0.76, 0.70, shade(label, 0.82))
        c.circle(0.42, 0.56, 0.07, hexc("#e8dcc0"))  # label badge
        c.line([(0.62, 0.30), (0.68, 0.36)], shade(tin, 0.55), 0.02)  # dent
    return draw


def soldiers_ration():
    """A wooden board with a smoked sausage, a wedge of cheese and a raisin cake."""
    board, sausage, cheese, cake = hexc("#8a6237"), hexc("#9a3a2a"), hexc("#f0c04a"), hexc("#a8703a")

    def draw(c):
        c.ellipse(0.06, 0.58, 0.94, 0.90, shade(board, 0.7))
        c.ellipse(0.06, 0.54, 0.94, 0.86, board)
        c.line([(0.16, 0.62), (0.66, 0.30)], shade(sausage, 0.7), 0.15)  # sausage
        c.line([(0.16, 0.62), (0.66, 0.30)], sausage, 0.11)
        c.line([(0.22, 0.56), (0.60, 0.32)], shade(sausage, 1.4), 0.025)
        c.poly([(0.50, 0.74), (0.84, 0.64), (0.84, 0.46)], cheese)  # cheese wedge
        c.poly([(0.50, 0.74), (0.84, 0.64), (0.84, 0.70), (0.50, 0.80)], shade(cheese, 0.75))
        c.circle(0.72, 0.62, 0.025, shade(cheese, 0.7))
        c.circle(0.32, 0.72, 0.11, shade(cake, 0.7))  # raisin cake
        c.circle(0.32, 0.70, 0.10, cake)
        for x, y in ((0.28, 0.66), (0.36, 0.72), (0.30, 0.76)):
            c.circle(x, y, 0.018, hexc("#3a2418"))
    return draw


# ---------------------------------------------------------------- training armour
# Its own shapes, not tier 1 recoloured: a quilted padded set (Melee), an archer's drill kit (Ranged) and a novice's
# patched smock (Magic). On you, and most of their icons: art/worn/practice.py.
QUILT, STRAP, IRON = "#d8ccb0", "#7a5130", "#9aa0a4"   # Melee: off-white quilting, leather straps, practice iron
OLIVE, TARGET = "#7a8a4a", "#c2483f"                   # Ranged: olive canvas, a red practice target
SMOCK, ROPE, PATCH = "#8a7a9a", "#c9a46a", "#b8a27a"   # Magic: faded purple smock, rope belt, patches


def headband():
    """An archer's drill headband: an olive cloth loop tied in a knot, two tails, a feather tucked in."""
    o, f = hexc(OLIVE), hexc("#e8e4da")

    def draw(c):
        c.ellipse(0.14, 0.30, 0.86, 0.70, shade(o, 0.7))
        c.ellipse(0.20, 0.38, 0.80, 0.62, (0, 0, 0, 0))
        c.ellipse(0.14, 0.28, 0.86, 0.66, o)
        c.ellipse(0.22, 0.38, 0.78, 0.58, (0, 0, 0, 0))
        c.circle(0.80, 0.50, 0.07, shade(o, 0.85))  # knot
        c.poly([(0.80, 0.52), (0.92, 0.84), (0.84, 0.86), (0.76, 0.56)], o)  # tails
        c.poly([(0.82, 0.50), (0.98, 0.70), (0.92, 0.74), (0.80, 0.54)], shade(o, 0.8))
        c.poly([(0.30, 0.34), (0.16, 0.06), (0.24, 0.04), (0.36, 0.32)], f)  # feather
        c.line([(0.33, 0.33), (0.20, 0.05)], shade(f, 0.7), 0.012)
    return draw


# Item id -> draw, for subjects.py.
TRAINING_ITEMS = {
    "hardtack": hardtack(),
    "trail_biscuit": trail_biscuit(),
    "trail_ration": trail_ration(),
    "field_ration": field_ration(),
    "soldiers_ration": soldiers_ration(),
    "arrow_training": training_arrows(),
    "glyph_training": training_glyph(),
    "training_coif": headband(),
}
