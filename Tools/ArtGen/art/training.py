"""Training supplies (ContentDb.Training.cs): the shop's rations, training ammo and training gear"""

from .core import hexc, shade
from .basics import _sword

TRAINING_GLYPH = "#f2eee2"     # chalk
TRAINING_BLADE, TRAINING_GUARD, TRAINING_GRIP = "#9aa0a4", "#7a5130", "#a08a62"


def training_sword():
    """A blunted practice blade: dull iron, a plain wooden guard and a cloth-wrapped grip."""
    def draw(c):
        _sword(c, (0.20, 0.82), (0.84, 0.16), blade=TRAINING_BLADE, guard=TRAINING_GUARD, grip=TRAINING_GRIP)
        c.circle(0.84, 0.16, 0.05, hexc(TRAINING_BLADE))  # rounded, blunt tip
    return draw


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
# patched smock (Magic). Item icons first, then the fight-scene looks (fight_gear.FIGHT_LOOKS).
QUILT, STRAP, IRON = "#d8ccb0", "#7a5130", "#9aa0a4"   # Melee: off-white quilting, leather straps, practice iron
OLIVE, TARGET = "#7a8a4a", "#c2483f"                   # Ranged: olive canvas, a red practice target
SMOCK, ROPE, PATCH = "#8a7a9a", "#c9a46a", "#b8a27a"   # Magic: faded purple smock, rope belt, patches


def padded_cap():
    """A quilted arming cap: a round dome with quilting, ear flaps, a chin strap and an iron nose bar."""
    q, st, ir = hexc(QUILT), hexc(STRAP), hexc(IRON)

    def draw(c):
        c.ellipse(0.20, 0.16, 0.80, 0.74, shade(q, 0.75))
        c.ellipse(0.20, 0.14, 0.80, 0.70, q)
        c.rect(0.20, 0.42, 0.32, 0.80, q)   # ear flaps
        c.rect(0.68, 0.42, 0.80, 0.80, shade(q, 0.82))
        for x in (0.36, 0.50, 0.64):
            c.line([(x, 0.18), (x, 0.56)], shade(q, 0.7), 0.02)  # quilting
        c.rect(0.20, 0.52, 0.80, 0.58, st)  # brow band
        c.rect(0.46, 0.52, 0.54, 0.80, ir)  # nose bar
        c.line([(0.26, 0.80), (0.50, 0.90), (0.74, 0.80)], st, 0.03)  # chin strap
    return draw


def gambeson():
    """A quilted padded jacket: sleeves, diamond quilting, a leather belt and a round iron boss on the chest."""
    q, st, ir = hexc(QUILT), hexc(STRAP), hexc(IRON)

    def draw(c):
        c.poly([(0.10, 0.34), (0.30, 0.16), (0.70, 0.16), (0.90, 0.34), (0.82, 0.62), (0.72, 0.52),
                (0.74, 0.90), (0.26, 0.90), (0.28, 0.52), (0.18, 0.62)], q)
        c.poly([(0.50, 0.16), (0.70, 0.16), (0.90, 0.34), (0.82, 0.62), (0.72, 0.52), (0.74, 0.90), (0.50, 0.90)], shade(q, 0.84))
        for k in range(4):  # diamond quilting
            y = 0.30 + k * 0.14
            c.line([(0.30, y), (0.70, y + 0.14)], shade(q, 0.68), 0.015)
            c.line([(0.30, y + 0.14), (0.70, y)], shade(q, 0.68), 0.015)
        c.poly([(0.40, 0.16), (0.50, 0.26), (0.60, 0.16)], (28, 22, 18, 255))  # neck
        c.rect(0.26, 0.70, 0.74, 0.77, st)  # belt
        c.circle(0.50, 0.44, 0.09, shade(ir, 0.7))  # chest boss
        c.circle(0.49, 0.43, 0.065, ir)
        c.circle(0.47, 0.41, 0.02, shade(ir, 1.4))
    return draw


def padded_trousers():
    """Quilted trousers with round leather knee pads and strapped shins."""
    q, st = hexc(QUILT), hexc(STRAP)

    def draw(c):
        c.rect(0.24, 0.12, 0.76, 0.22, st)  # waist
        c.poly([(0.24, 0.20), (0.49, 0.20), (0.47, 0.90), (0.26, 0.90)], q)
        c.poly([(0.51, 0.20), (0.76, 0.20), (0.74, 0.90), (0.53, 0.90)], shade(q, 0.84))
        for x in (0.31, 0.42, 0.58, 0.69):
            c.line([(x, 0.24), (x, 0.44)], shade(q, 0.7), 0.015)  # quilting
        for x0, x1 in ((0.25, 0.48), (0.52, 0.75)):
            c.ellipse(x0, 0.48, x1, 0.64, shade(st, 0.8))  # knee pads
            c.ellipse(x0 + 0.02, 0.49, x1 - 0.02, 0.61, st)
            for y in (0.72, 0.82):
                c.line([(x0, y), (x1, y + 0.03)], st, 0.025)  # shin straps
    return draw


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


def target_vest():
    """A sleeveless canvas drill vest with a painted target on the chest and a leather bracer."""
    o, t, w = hexc(OLIVE), hexc(TARGET), hexc("#ece4c8")

    def draw(c):
        c.poly([(0.22, 0.18), (0.38, 0.14), (0.50, 0.30), (0.62, 0.14), (0.78, 0.18), (0.80, 0.88), (0.20, 0.88)], o)
        c.poly([(0.50, 0.30), (0.62, 0.14), (0.78, 0.18), (0.80, 0.88), (0.50, 0.88)], shade(o, 0.84))
        c.circle(0.44, 0.54, 0.16, w)  # target
        c.circle(0.44, 0.54, 0.11, t)
        c.circle(0.44, 0.54, 0.06, w)
        c.circle(0.44, 0.54, 0.025, t)
        c.line([(0.20, 0.86), (0.80, 0.86)], shade(o, 0.6), 0.03)  # hem
        c.rect(0.82, 0.50, 0.94, 0.70, hexc(STRAP))  # bracer
        c.line([(0.82, 0.56), (0.94, 0.56)], shade(hexc(STRAP), 1.4), 0.015)
        c.line([(0.82, 0.64), (0.94, 0.64)], shade(hexc(STRAP), 1.4), 0.015)
    return draw


def leg_wraps():
    """Short canvas breeches over legs wound in cloth wraps, like puttees."""
    o, wr = hexc(OLIVE), hexc("#c8b88a")

    def draw(c):
        c.rect(0.24, 0.12, 0.76, 0.20, shade(o, 0.6))
        c.poly([(0.22, 0.18), (0.78, 0.18), (0.78, 0.46), (0.53, 0.46), (0.50, 0.36), (0.47, 0.46), (0.22, 0.46)], o)
        c.poly([(0.50, 0.18), (0.78, 0.18), (0.78, 0.46), (0.53, 0.46), (0.50, 0.36)], shade(o, 0.84))
        for x0, x1 in ((0.26, 0.46), (0.54, 0.74)):
            c.rect(x0, 0.46, x1, 0.86, wr)
            for y in (0.50, 0.58, 0.66, 0.74, 0.82):
                c.line([(x0, y + 0.04), (x1, y)], shade(wr, 0.7), 0.018)  # windings
            c.rect(x0 - 0.02, 0.84, x1 + 0.04, 0.92, hexc(STRAP))  # shoes
    return draw


def novice_cap():
    """A soft floppy novice's cap, its long tip flopped over to one side with a tassel."""
    s_, r = hexc(SMOCK), hexc(ROPE)

    def draw(c):
        c.ellipse(0.18, 0.40, 0.70, 0.80, shade(s_, 0.75))
        c.ellipse(0.18, 0.38, 0.70, 0.76, s_)
        c.poly([(0.30, 0.42), (0.56, 0.30), (0.86, 0.40), (0.80, 0.60), (0.62, 0.48)], s_)  # flopped tip
        c.poly([(0.56, 0.30), (0.86, 0.40), (0.80, 0.60), (0.62, 0.48)], shade(s_, 0.8))
        c.rect(0.18, 0.66, 0.70, 0.74, shade(s_, 0.62))  # rolled brim
        c.circle(0.82, 0.66, 0.06, r)  # tassel
        c.line([(0.80, 0.60), (0.82, 0.62)], r, 0.02)
        c.rect(0.30, 0.48, 0.40, 0.58, hexc(PATCH))  # patch
    return draw


def novice_smock():
    """A short patched smock with a cowl hanging at the back and a rope belt."""
    s_, r, pt = hexc(SMOCK), hexc(ROPE), hexc(PATCH)

    def draw(c):
        c.ellipse(0.28, 0.10, 0.72, 0.30, shade(s_, 0.65))  # cowl
        c.poly([(0.12, 0.30), (0.30, 0.18), (0.70, 0.18), (0.88, 0.30), (0.84, 0.52), (0.72, 0.46),
                (0.78, 0.88), (0.22, 0.88), (0.28, 0.46), (0.16, 0.52)], s_)
        c.poly([(0.50, 0.18), (0.70, 0.18), (0.88, 0.30), (0.84, 0.52), (0.72, 0.46), (0.78, 0.88), (0.50, 0.88)], shade(s_, 0.82))
        c.line([(0.26, 0.62), (0.74, 0.62)], r, 0.04)  # rope belt
        c.line([(0.56, 0.62), (0.60, 0.80)], r, 0.025)
        c.circle(0.60, 0.81, 0.025, r)
        c.rect(0.32, 0.70, 0.44, 0.82, pt)  # patches
        c.rect(0.60, 0.30, 0.70, 0.40, pt)
        c.line([(0.32, 0.70), (0.44, 0.82)], shade(pt, 0.7), 0.012)
    return draw


def novice_trousers():
    """Baggy trousers gathered at the ankles, a patch on one knee."""
    s_, pt = hexc(SMOCK), hexc(PATCH)

    def draw(c):
        c.rect(0.26, 0.12, 0.74, 0.20, shade(s_, 0.62))
        c.poly([(0.24, 0.18), (0.49, 0.18), (0.48, 0.78), (0.40, 0.84), (0.20, 0.78)], s_)
        c.poly([(0.51, 0.18), (0.76, 0.18), (0.80, 0.78), (0.60, 0.84), (0.52, 0.78)], shade(s_, 0.82))
        for x0, x1 in ((0.24, 0.44), (0.56, 0.76)):
            c.rect(x0, 0.80, x1, 0.88, shade(s_, 0.6))  # gathered cuffs
        c.rect(0.28, 0.46, 0.40, 0.58, pt)  # knee patch
        c.line([(0.28, 0.46), (0.40, 0.58)], shade(pt, 0.7), 0.012)
    return draw


# Fight-scene looks: side view, facing right (fight_gear's geometry: head at (0.31, 0.46) r 0.10, body 0.15-0.45 by
# 0.55-0.83, legs 0.21-0.41 by 0.79-0.95; b is the breathing bob).
def fight_padded_cap():
    q, st, ir = hexc(QUILT), hexc(STRAP), hexc(IRON)

    def draw(c, b):
        c.poly([(0.20, 0.56 + b), (0.19, 0.42 + b), (0.24, 0.35 + b), (0.36, 0.34 + b), (0.42, 0.40 + b), (0.42, 0.44 + b),
                (0.27, 0.44 + b), (0.27, 0.56 + b)], q)
        c.line([(0.26, 0.36 + b), (0.26, 0.44 + b)], shade(q, 0.7), 0.012)
        c.line([(0.33, 0.35 + b), (0.33, 0.44 + b)], shade(q, 0.7), 0.012)
        c.rect(0.20, 0.43 + b, 0.43, 0.455 + b, st)
        c.rect(0.395, 0.44 + b, 0.415, 0.50 + b, ir)  # nose bar
    return draw


def fight_gambeson():
    q, st, ir = hexc(QUILT), hexc(STRAP), hexc(IRON)

    def draw(c, b):
        c.poly([(0.14, 0.85 + b), (0.18, 0.55 + b), (0.43, 0.55 + b), (0.46, 0.85 + b)], q)
        c.poly([(0.32, 0.55 + b), (0.43, 0.55 + b), (0.46, 0.85 + b), (0.32, 0.85 + b)], shade(q, 0.82))
        for y in (0.62, 0.68, 0.78):
            c.line([(0.17, y + b), (0.45, y + b)], shade(q, 0.68), 0.012)  # quilting
        c.rect(0.16, 0.71 + b, 0.46, 0.745 + b, st)
        c.circle(0.39, 0.64 + b, 0.035, ir)  # chest boss
    return draw


def fight_padded_trousers():
    q, st = hexc(QUILT), hexc(STRAP)

    def draw(c, b):
        c.rect(0.20, 0.79, 0.31, 0.95, q)
        c.rect(0.31, 0.79, 0.42, 0.95, shade(q, 0.82))
        c.ellipse(0.24, 0.83, 0.32, 0.88, st)  # knee pads
        c.ellipse(0.35, 0.83, 0.43, 0.88, shade(st, 0.8))
        c.line([(0.20, 0.92), (0.42, 0.92)], st, 0.012)
    return draw


def fight_headband():
    o = hexc(OLIVE)

    def draw(c, b):
        c.rect(0.20, 0.39 + b, 0.42, 0.42 + b, o)
        c.poly([(0.21, 0.40 + b), (0.12, 0.47 + b), (0.15, 0.49 + b), (0.22, 0.42 + b)], shade(o, 0.85))  # tails
        c.poly([(0.21, 0.41 + b), (0.10, 0.42 + b), (0.11, 0.44 + b), (0.22, 0.43 + b)], o)
        c.poly([(0.25, 0.39 + b), (0.20, 0.27 + b), (0.23, 0.27 + b), (0.27, 0.39 + b)], hexc("#e8e4da"))  # feather
    return draw


def fight_target_vest():
    o, t, w = hexc(OLIVE), hexc(TARGET), hexc("#ece4c8")

    def draw(c, b):
        c.poly([(0.16, 0.82 + b), (0.19, 0.56 + b), (0.43, 0.56 + b), (0.45, 0.82 + b)], o)
        c.poly([(0.32, 0.56 + b), (0.43, 0.56 + b), (0.45, 0.82 + b), (0.32, 0.82 + b)], shade(o, 0.82))
        c.circle(0.38, 0.66 + b, 0.045, w)  # target
        c.circle(0.38, 0.66 + b, 0.03, t)
        c.circle(0.38, 0.66 + b, 0.012, w)
    return draw


def fight_leg_wraps():
    o, wr = hexc(OLIVE), hexc("#c8b88a")

    def draw(c, b):
        c.rect(0.20, 0.79, 0.42, 0.85, o)
        c.rect(0.21, 0.85, 0.30, 0.95, wr)
        c.rect(0.32, 0.85, 0.41, 0.95, shade(wr, 0.82))
        for y in (0.87, 0.90, 0.93):
            c.line([(0.21, y + 0.01), (0.30, y)], shade(wr, 0.65), 0.008)
            c.line([(0.32, y + 0.01), (0.41, y)], shade(wr, 0.55), 0.008)
    return draw


def fight_novice_cap():
    s_, r = hexc(SMOCK), hexc(ROPE)

    def draw(c, b):
        c.poly([(0.19, 0.44 + b), (0.21, 0.36 + b), (0.30, 0.32 + b), (0.40, 0.35 + b), (0.43, 0.44 + b)], s_)
        c.poly([(0.24, 0.35 + b), (0.12, 0.38 + b), (0.10, 0.46 + b), (0.16, 0.46 + b), (0.20, 0.40 + b)], shade(s_, 0.82))  # flopped tip
        c.rect(0.19, 0.42 + b, 0.43, 0.45 + b, shade(s_, 0.62))
        c.circle(0.11, 0.48 + b, 0.022, r)  # tassel
    return draw


def fight_novice_smock():
    s_, r, pt = hexc(SMOCK), hexc(ROPE), hexc(PATCH)

    def draw(c, b):
        c.ellipse(0.15, 0.52 + b, 0.30, 0.62 + b, shade(s_, 0.65))  # cowl at the back
        c.poly([(0.15, 0.84 + b), (0.19, 0.56 + b), (0.43, 0.56 + b), (0.46, 0.84 + b)], s_)
        c.poly([(0.32, 0.56 + b), (0.43, 0.56 + b), (0.46, 0.84 + b), (0.32, 0.84 + b)], shade(s_, 0.82))
        c.line([(0.17, 0.72 + b), (0.46, 0.72 + b)], r, 0.02)  # rope belt
        c.line([(0.40, 0.72 + b), (0.41, 0.79 + b)], r, 0.012)
        c.rect(0.22, 0.75 + b, 0.28, 0.80 + b, pt)  # patch
    return draw


def fight_novice_trousers():
    s_ = hexc(SMOCK)

    def draw(c, b):
        c.rect(0.19, 0.79, 0.31, 0.92, s_)
        c.rect(0.31, 0.79, 0.43, 0.92, shade(s_, 0.82))
        c.rect(0.21, 0.92, 0.30, 0.95, shade(s_, 0.6))  # gathered cuffs
        c.rect(0.32, 0.92, 0.41, 0.95, shade(s_, 0.5))
        c.rect(0.22, 0.84, 0.27, 0.88, hexc(PATCH))
    return draw


TRAINING_FIGHT_LOOKS = {
    "training_helmet": ("head", fight_padded_cap()),
    "training_platebody": ("body", fight_gambeson()),
    "training_platelegs": ("legs", fight_padded_trousers()),
    "training_coif": ("head", fight_headband()),
    "training_body": ("body", fight_target_vest()),
    "training_chaps": ("legs", fight_leg_wraps()),
    "training_hat": ("head", fight_novice_cap()),
    "training_robe_top": ("body", fight_novice_smock()),
    "training_robe_bottom": ("legs", fight_novice_trousers()),
}


# Item id -> draw, for subjects.py.
TRAINING_ITEMS = {
    "hardtack": hardtack(),
    "trail_biscuit": trail_biscuit(),
    "trail_ration": trail_ration(),
    "field_ration": field_ration(),
    "soldiers_ration": soldiers_ration(),
    "arrow_training": training_arrows(),
    "glyph_training": training_glyph(),
    "training_sword": training_sword(),
    "training_helmet": padded_cap(),
    "training_platebody": gambeson(),
    "training_platelegs": padded_trousers(),
    "training_coif": headband(),
    "training_body": target_vest(),
    "training_chaps": leg_wraps(),
    "training_hat": novice_cap(),
    "training_robe_top": novice_smock(),
    "training_robe_bottom": novice_trousers(),
}
