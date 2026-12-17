"""Ranged, magic and skill trees"""

import math

from .core import hexc, shade
from .pets import _eye
from .shop import METALS
from .crafting import TOTEM_WOOD


STAFF_GEMS = {"normal": "#7fe3e0", "oak": "#79c85a", "willow": "#e0c04a", "maple": "#e8842e", "yew": "#d0524a",
              "ironwood": "#a9c3e0", "elderwood": "#c08af0"}


def _bow(c, wood, arrow=False, strung=True):
    w = hexc(wood)
    limb = [(0.20, 0.14), (0.46, 0.14), (0.70, 0.30), (0.84, 0.54), (0.84, 0.82)]
    if not strung:  # an unstrung stave: straighter limbs, no string
        limb = [(0.16, 0.10), (0.40, 0.22), (0.62, 0.40), (0.80, 0.62), (0.88, 0.86)]
    else:
        c.line([(0.20, 0.14), (0.84, 0.82)], hexc("#e6dcc4"), 0.03)  # string
    c.line(limb, shade(w, 0.7), 0.11)
    c.line(limb, w, 0.07)
    c.line([(0.62, 0.24), (0.76, 0.38)], shade(w, 1.5), 0.05)  # grip wrap
    c.circle(limb[0][0], limb[0][1], 0.04, shade(w, 1.4))
    c.circle(limb[-1][0], limb[-1][1], 0.04, shade(w, 1.4))
    if arrow:
        c.line([(0.30, 0.74), (0.74, 0.28)], hexc("#c9a678"), 0.035)
        c.poly([(0.84, 0.18), (0.66, 0.24), (0.78, 0.36)], hexc("#c9ced6"))
        c.poly([(0.22, 0.82), (0.24, 0.66), (0.38, 0.80)], hexc("#c2483f"))


def bow(wood, strung=True):
    def draw(c):
        _bow(c, wood, strung=strung)
    return draw


# Arrows (ContentDb.ArrowRecipes): tier -> (shaft wood, head colour or None for a sharpened wooden point, fletching).
ARROWS = {
    "wooden": ("normal", None, "#e8e4da"),
    "bronze": ("normal", METALS["bronze"], "#e8e4da"),
    "iron": ("oak", METALS["iron"], "#e8e4da"),
    "steel": ("willow", METALS["steel"], "#e8e4da"),
    "duskite": ("maple", METALS["duskite"], "#d8d0f0"),
    "starsteel": ("yew", METALS["starsteel"], "#c2483f"),
    "ironwood": ("ironwood", METALS["starsteel"], "#c2483f"),
    "elderwood": ("elderwood", METALS["starsteel"], "#e8c060"),
}


def arrows(tier):
    """A bundle of three arrows, points up and to the right."""
    wood, head, fletch = ARROWS[tier]
    w, f = hexc(TOTEM_WOOD[wood]), hexc(fletch)
    h = hexc(head) if head else shade(w, 1.35)

    def draw(c):
        for dx, dy in ((-0.10, 0.06), (0.0, 0.0), (0.08, 0.10)):
            x0, y0, x1, y1 = 0.18 + dx, 0.86 + dy - 0.06, 0.74 + dx, 0.30 + dy - 0.06
            c.line([(x0, y0), (x1, y1)], shade(w, 0.7), 0.065)
            c.line([(x0, y0), (x1, y1)], w, 0.035)
            # Head: a little kite at the tip.
            c.poly([(x1 + 0.10, y1 - 0.10), (x1 - 0.06, y1 - 0.02), (x1 - 0.02, y1 + 0.02), (x1 + 0.02, y1 + 0.06)], shade(h, 0.75))
            c.poly([(x1 + 0.10, y1 - 0.10), (x1 - 0.03, y1 - 0.01), (x1 + 0.01, y1 + 0.03)], h)
            # Fletching: two vanes at the tail.
            c.poly([(x0, y0), (x0 + 0.10, y0 - 0.10), (x0 + 0.02, y0 - 0.14), (x0 - 0.06, y0 - 0.04)], f)
            c.poly([(x0, y0), (x0 + 0.10, y0 - 0.10), (x0 + 0.14, y0 - 0.02), (x0 + 0.04, y0 + 0.06)], shade(f, 0.8))
    return draw


def icon_fletching():
    """Fletching: an arrow with red vanes crossed over a white quill feather."""
    wood, steel, white, red = hexc("#8a5a32"), hexc("#c9ced6"), hexc("#e8e4da"), hexc("#c2483f")

    def draw(c):
        # Quill: from its stem (bottom right) to its tip (top left), notched vanes either side of the spine.
        (x0, y0), (x1, y1), w = (0.82, 0.88), (0.16, 0.12), 0.13
        dx, dy = x1 - x0, y1 - y0
        n = math.hypot(dx, dy)
        px, py = -dy / n, dx / n

        def q(t, s):
            return (x0 + dx * t + px * w * s, y0 + dy * t + py * w * s)
        c.poly([q(0.18, 0), q(0.30, 1), q(0.75, 0.9), (x1, y1), q(0.75, -0.8), q(0.35, -1)], white)
        c.poly([q(0.18, 0), q(0.35, -1), q(0.75, -0.8), (x1, y1)], shade(white, 0.8))
        for t in (0.45, 0.62):
            c.line([q(t, 0), q(t + 0.06, 1.0)], shade(white, 0.65), 0.015)
        c.line([(x0, y0), (x1, y1)], shade(white, 0.55), 0.022)
        # Arrow: shaft, a steel kite head at the top right, two red vanes at the tail.
        c.line([(0.14, 0.86), (0.78, 0.22)], shade(wood, 0.7), 0.07)
        c.line([(0.14, 0.86), (0.78, 0.22)], wood, 0.04)
        u, k = 0.7071, 0.7071 * 0.08
        bx, by = 0.90 - u * 0.20, 0.10 + u * 0.20
        c.poly([(0.90, 0.10), (bx + k, by + k), (bx + u * 0.05, by - u * 0.05), (bx - k, by - k)], shade(steel, 0.75))
        c.poly([(0.90, 0.10), (bx + k, by + k), (bx + u * 0.05, by - u * 0.05)], steel)
        ax, ay = 0.10 + u * 0.03, 0.90 - u * 0.03
        ex, ey = 0.10 + u * 0.22, 0.90 - u * 0.22
        v, e = u * 0.09, u * 0.04
        c.poly([(ax, ay), (ex, ey), (ex - e + v * 0.4, ey + e + v * 0.4), (ax + v, ay + v)], red)
        c.poly([(ax, ay), (ex, ey), (ex - e - v * 0.4, ey + e - v * 0.4), (ax - v, ay - v)], shade(red, 0.78))
        c.line([(ax, ay), (ex, ey)], shade(red, 0.6), 0.02)
    return draw


def tool_whittler(metal):
    """Fletching's shop tool: a short whittling knife with a hooked blade, a feather tied to the grip."""
    m = hexc(metal)

    def draw(c):
        c.line([(0.14, 0.88), (0.46, 0.56)], hexc("#6b4426"), 0.10)
        c.line([(0.16, 0.84), (0.44, 0.56)], hexc("#8a5a32"), 0.05)
        c.poly([(0.42, 0.52), (0.52, 0.62), (0.80, 0.30), (0.84, 0.16), (0.70, 0.26)], m)
        c.poly([(0.52, 0.62), (0.80, 0.30), (0.84, 0.16), (0.62, 0.48)], shade(m, 0.75))
        c.line([(0.46, 0.54), (0.74, 0.26)], shade(m, 1.5), 0.02)
        c.poly([(0.20, 0.80), (0.06, 0.62), (0.12, 0.58), (0.26, 0.74)], hexc("#e8e4da"))
    return draw


def pet_porcupine():
    body, quill, tip = hexc("#7a5a3a"), hexc("#c8b48a"), hexc("#3a2a1e")

    def draw(c):
        for i in range(9):  # quills fanning over the back
            a = math.radians(200 - i * 20)
            x0, y0 = 0.52 + math.cos(a) * 0.20, 0.58 - math.sin(a) * 0.20
            x1, y1 = 0.52 + math.cos(a) * 0.42, 0.58 - math.sin(a) * 0.40
            c.line([(x0, y0), (x1, y1)], quill, 0.035)
            c.circle(x1, y1, 0.02, tip)
        c.ellipse(0.24, 0.40, 0.82, 0.86, body)
        c.ellipse(0.12, 0.56, 0.40, 0.82, shade(body, 1.25))  # face
        c.circle(0.12, 0.70, 0.03, tip)  # nose
        _eye(c, 0.24, 0.64)
        for x in (0.34, 0.66):
            c.rect(x - 0.03, 0.84, x + 0.03, 0.92, shade(body, 0.7))
    return draw


def icon_bow():
    def draw(c):
        _bow(c, "#8a5a32", arrow=True)
    return draw


def _staff_item(c, wood, gem, sparks=False):
    w, g = hexc(wood), hexc(gem)
    c.line([(0.22, 0.92), (0.62, 0.34)], shade(w, 0.7), 0.10)
    c.line([(0.22, 0.92), (0.62, 0.34)], w, 0.06)
    c.line([(0.54, 0.40), (0.56, 0.22)], shade(w, 1.3), 0.05)  # prongs holding the gem
    c.line([(0.66, 0.42), (0.82, 0.36)], shade(w, 1.3), 0.05)
    c.circle(0.70, 0.24, 0.13, g)
    c.circle(0.73, 0.27, 0.09, shade(g, 0.75))
    c.circle(0.66, 0.20, 0.035, shade(g, 1.7))
    if sparks:
        for x, y, r in ((0.28, 0.22, 0.06), (0.90, 0.58, 0.05), (0.40, 0.56, 0.04)):
            c.poly([(x, y - r * 1.6), (x + r * 0.5, y), (x, y + r * 1.6), (x - r * 0.5, y)], hexc("#fff0c4"))
            c.poly([(x - r * 1.6, y), (x, y - r * 0.5), (x + r * 1.6, y), (x, y + r * 0.5)], hexc("#fff0c4"))


def staff(wood, gem):
    def draw(c):
        _staff_item(c, wood, gem)
    return draw


def blank_staff(wood):
    """A carved staff before Inscription: the same shaft and prongs, holding an empty socket instead of a gem."""
    def draw(c):
        w = hexc(wood)
        c.line([(0.22, 0.92), (0.62, 0.34)], shade(w, 0.7), 0.10)
        c.line([(0.22, 0.92), (0.62, 0.34)], w, 0.06)
        c.line([(0.54, 0.40), (0.56, 0.22)], shade(w, 1.3), 0.05)  # prongs around an empty socket
        c.line([(0.66, 0.42), (0.82, 0.36)], shade(w, 1.3), 0.05)
        c.circle(0.70, 0.24, 0.12, shade(w, 0.55))
        c.circle(0.70, 0.24, 0.07, shade(w, 0.35))
        for x, y in ((0.36, 0.72), (0.46, 0.58)):  # bare carving notches, waiting for glyphs
            c.circle(x, y, 0.025, shade(w, 1.45))
    return draw


def icon_staff():
    def draw(c):
        _staff_item(c, "#6b4426", "#8a8af0", sparks=True)
    return draw


def crude_bow(strung=True):
    """A bent green stick with a twine string: no grip wrap, rough knots. Unstrung: a straighter stick."""
    def draw(c):
        w = hexc("#9a7a4a")
        limb = [(0.22, 0.16), (0.44, 0.18), (0.66, 0.32), (0.80, 0.54), (0.82, 0.80)]
        if strung:
            c.line([(0.22, 0.16), (0.82, 0.80)], hexc("#b8a27a"), 0.03)  # twine
        else:
            limb = [(0.16, 0.12), (0.40, 0.24), (0.62, 0.42), (0.80, 0.64), (0.88, 0.86)]
        c.line(limb, shade(w, 0.65), 0.10)
        c.line(limb, w, 0.06)
        for x, y in ((0.40, 0.18), (0.72, 0.42)):  # knots
            c.circle(x, y, 0.035, shade(w, 0.7))
    return draw


def crude_staff():
    """A crooked stick with a grey river stone lashed on top."""
    def draw(c):
        w, g = hexc("#8a6a3e"), hexc("#9aa0a6")
        stick = [(0.22, 0.92), (0.38, 0.70), (0.44, 0.56), (0.58, 0.40)]
        c.line(stick, shade(w, 0.65), 0.10)
        c.line(stick, w, 0.06)
        c.circle(0.66, 0.28, 0.13, shade(g, 0.7))
        c.circle(0.66, 0.28, 0.10, g)
        c.circle(0.62, 0.24, 0.035, shade(g, 1.4))
        c.line([(0.54, 0.30), (0.74, 0.38)], hexc("#b8a27a"), 0.035)  # lashing
    return draw


def slingshot():
    """Tier 0 Ranged: a forked stick with a rubber band and a pebble in its pouch."""
    def draw(c):
        w, band = hexc("#8a6a3e"), hexc("#b0503a")
        c.line([(0.30, 0.90), (0.46, 0.58)], shade(w, 0.65), 0.11)  # handle
        c.line([(0.30, 0.90), (0.46, 0.58)], w, 0.07)
        for arm in ([(0.46, 0.58), (0.36, 0.34), (0.30, 0.16)], [(0.46, 0.58), (0.62, 0.38), (0.74, 0.22)]):
            c.line(arm, shade(w, 0.65), 0.10)
            c.line(arm, w, 0.06)
        c.line([(0.30, 0.18), (0.60, 0.40), (0.74, 0.24)], band, 0.035)  # band
        c.circle(0.60, 0.40, 0.07, shade(band, 0.7))  # pouch
        c.circle(0.60, 0.40, 0.045, hexc("#9aa0a6"))  # pebble
        c.line([(0.38, 0.74), (0.42, 0.66)], hexc("#b8a27a"), 0.08)  # twine grip
    return draw


def simple_wand():
    """Tier 0 Magic (The Stick You Found As A Kid): a crooked brown stick with a side twig, a leaf and a knot."""
    def draw(c):
        w = hexc("#7a5a36")
        stick = [(0.16, 0.88), (0.34, 0.66), (0.42, 0.52), (0.58, 0.40), (0.82, 0.14)]
        c.line(stick, shade(w, 0.6), 0.10)
        c.line(stick, w, 0.065)
        c.line([(0.42, 0.52), (0.32, 0.36), (0.30, 0.24)], shade(w, 0.6), 0.06)  # side twig
        c.line([(0.42, 0.52), (0.32, 0.36), (0.30, 0.24)], w, 0.035)
        c.ellipse(0.22, 0.14, 0.36, 0.26, hexc("#6a9a3a"))  # leaf
        c.line([(0.24, 0.24), (0.33, 0.16)], hexc("#4a7428"), 0.015)
        c.circle(0.52, 0.45, 0.03, shade(w, 0.55))  # knot
        c.line([(0.26, 0.78), (0.50, 0.48)], shade(w, 1.3), 0.015)  # bark highlight
    return draw


def pet_falcon():
    body, wing, chest, beak = hexc("#8a6a4a"), hexc("#5a4630"), hexc("#efe2c8"), hexc("#e8b23a")

    def draw(c):
        c.poly([(0.66, 0.70), (0.96, 0.86), (0.72, 0.90)], wing)  # tail
        c.ellipse(0.26, 0.34, 0.76, 0.92, body)
        c.ellipse(0.50, 0.42, 0.82, 0.84, wing)
        c.ellipse(0.28, 0.52, 0.54, 0.90, chest)
        for y in (0.62, 0.72, 0.82):
            c.line([(0.34, y), (0.46, y)], shade(body, 0.8), 0.025)
        c.circle(0.40, 0.30, 0.19, body)
        c.poly([(0.22, 0.28), (0.08, 0.36), (0.20, 0.42), (0.26, 0.38)], beak)
        c.poly([(0.30, 0.22), (0.44, 0.20), (0.40, 0.26)], shade(body, 0.6))  # brow
        _eye(c, 0.34, 0.29, 0.04)
        c.line([(0.42, 0.92), (0.40, 0.99)], beak, 0.03)
        c.line([(0.58, 0.92), (0.60, 0.99)], beak, 0.03)
    return draw


def pet_owl():
    body, belly, wing, beak = hexc("#6a5a9a"), hexc("#cfc4ea"), hexc("#4a3f74"), hexc("#e8b23a")

    def draw(c):
        c.poly([(0.24, 0.26), (0.26, 0.04), (0.42, 0.18)], body)  # ear tufts
        c.poly([(0.58, 0.18), (0.74, 0.04), (0.76, 0.26)], body)
        c.ellipse(0.18, 0.14, 0.82, 0.94, body)
        c.ellipse(0.32, 0.50, 0.68, 0.92, belly)
        c.ellipse(0.10, 0.44, 0.30, 0.84, wing)
        c.ellipse(0.70, 0.44, 0.90, 0.84, wing)
        c.circle(0.37, 0.36, 0.13, hexc("#f4efe0"))
        c.circle(0.63, 0.36, 0.13, hexc("#f4efe0"))
        c.circle(0.37, 0.36, 0.06, (20, 14, 10, 255))
        c.circle(0.63, 0.36, 0.06, (20, 14, 10, 255))
        c.circle(0.35, 0.34, 0.02, (255, 255, 255, 255))
        c.circle(0.61, 0.34, 0.02, (255, 255, 255, 255))
        c.poly([(0.45, 0.44), (0.55, 0.44), (0.50, 0.56)], beak)
        c.poly([(0.50, 0.00), (0.53, 0.07), (0.60, 0.08), (0.54, 0.12), (0.50, 0.10)], hexc("#f3cd75"))  # spark
    return draw


def _star(c, cx, cy, r_out, r_in, n, col, rot=-90):
    pts = []
    for i in range(n * 2):
        a = math.radians(rot + i * 180.0 / n)
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    c.poly(pts, col)


def talent_accuracy():
    def draw(c):
        c.circle(0.50, 0.50, 0.42, hexc("#c2483f"))
        c.circle(0.50, 0.50, 0.31, hexc("#f4efe0"))
        c.circle(0.50, 0.50, 0.20, hexc("#c2483f"))
        c.circle(0.50, 0.50, 0.09, hexc("#f3cd75"))
    return draw


def talent_maxhit():
    def draw(c):
        _star(c, 0.50, 0.50, 0.46, 0.24, 8, hexc("#e8842e"))
        _star(c, 0.50, 0.50, 0.30, 0.15, 8, hexc("#f3cd75"), rot=-67)
        c.circle(0.50, 0.50, 0.10, hexc("#fff0c4"))
    return draw


def talent_evasion():
    steel = hexc("#6489b3")

    def draw(c):
        c.poly([(0.14, 0.12), (0.86, 0.12), (0.84, 0.52), (0.50, 0.94), (0.16, 0.52)], hexc("#c9d6e4"))
        c.poly([(0.21, 0.19), (0.79, 0.19), (0.77, 0.50), (0.50, 0.85), (0.23, 0.50)], steel)
        c.poly([(0.50, 0.19), (0.79, 0.19), (0.77, 0.50), (0.50, 0.85)], shade(steel, 0.78))
        c.line([(0.34, 0.50), (0.46, 0.62), (0.68, 0.34)], hexc("#f4efe0"), 0.07)  # tick: a hit turned away
    return draw


def talent_speed():
    def draw(c):
        c.poly([(0.58, 0.04), (0.20, 0.56), (0.44, 0.56), (0.36, 0.96), (0.80, 0.40), (0.54, 0.40)], hexc("#f3cd75"))
        c.poly([(0.58, 0.04), (0.42, 0.26), (0.54, 0.40), (0.80, 0.40), (0.54, 0.40)], hexc("#fff0c4"))
    return draw


def talent_crit():
    def draw(c):
        c.circle(0.50, 0.50, 0.40, hexc("#8a2a2a"))
        c.circle(0.50, 0.50, 0.30, hexc("#c2483f"))
        _star(c, 0.50, 0.50, 0.48, 0.10, 4, hexc("#fff0c4"))
        _star(c, 0.50, 0.50, 0.26, 0.08, 4, hexc("#f3cd75"), rot=-45)
    return draw


def talent_lifesteal():
    red = hexc("#c2483f")

    def draw(c):
        c.poly([(0.50, 0.04), (0.78, 0.56), (0.22, 0.56)], red)
        c.circle(0.50, 0.62, 0.29, red)
        c.ellipse(0.52, 0.44, 0.78, 0.90, shade(red, 0.75))
        c.circle(0.40, 0.56, 0.07, hexc("#ffd9d4"))
    return draw


def talent_loot():
    sack = hexc("#8a5a32")

    def draw(c):
        c.poly([(0.36, 0.30), (0.30, 0.10), (0.50, 0.18), (0.70, 0.10), (0.64, 0.30)], shade(sack, 1.2))
        c.ellipse(0.16, 0.28, 0.84, 0.94, sack)
        c.ellipse(0.50, 0.34, 0.84, 0.94, shade(sack, 0.78))
        c.rect(0.34, 0.26, 0.66, 0.33, hexc("#e6dcc4"))
        c.circle(0.50, 0.62, 0.15, hexc("#e2b23f"))
        c.circle(0.50, 0.62, 0.09, hexc("#f3cd75"))
    return draw


def talent_xp():
    def draw(c):
        _star(c, 0.50, 0.54, 0.46, 0.20, 5, hexc("#d9ad55"))
        _star(c, 0.50, 0.54, 0.28, 0.12, 5, hexc("#f3cd75"))
    return draw


# Melee abilities (ContentDb.MeleeAbilities): one icon per ability, drawn on a dark round plate
def _ability_plate(c, rim):
    c.circle(0.50, 0.50, 0.47, shade(hexc(rim), 0.55))
    c.circle(0.50, 0.50, 0.41, hexc("#2a2230"))


def _blade(c, a, b, w=0.09):
    steel = hexc("#c9ced6")
    c.line([a, b], shade(steel, 0.6), w + 0.04)
    c.line([a, b], steel, w)


def ability_heavy_strike():
    def draw(c):
        _ability_plate(c, "#e8842e")
        _blade(c, (0.24, 0.76), (0.76, 0.24), 0.11)
        c.line([(0.16, 0.66), (0.34, 0.84)], hexc("#8a5a32"), 0.08)  # guard
        _star(c, 0.74, 0.26, 0.20, 0.08, 6, hexc("#f3cd75"))
    return draw


def ability_shield_bash():
    def draw(c):
        _ability_plate(c, "#6489b3")
        c.poly([(0.24, 0.22), (0.66, 0.22), (0.64, 0.54), (0.45, 0.80), (0.26, 0.54)], hexc("#6489b3"))
        c.poly([(0.45, 0.22), (0.66, 0.22), (0.64, 0.54), (0.45, 0.80)], shade(hexc("#6489b3"), 0.78))
        for y in (0.30, 0.48, 0.66):
            c.line([(0.72, y), (0.86, y - 0.04)], hexc("#f3cd75"), 0.05)  # impact lines
    return draw


def ability_rend():
    red = hexc("#c2483f")

    def draw(c):
        _ability_plate(c, "#c2483f")
        for dx in (-0.14, 0.0, 0.14):
            c.line([(0.34 + dx, 0.22), (0.62 + dx, 0.70)], hexc("#f4efe0"), 0.05)
        c.circle(0.40, 0.78, 0.06, red)
        c.circle(0.58, 0.82, 0.05, red)
    return draw


def ability_whirlwind():
    def draw(c):
        _ability_plate(c, "#7fe3e0")
        for i in range(3):
            a = math.radians(i * 120)
            pts = []
            for k in range(6):
                t = a + k * 0.35
                r = 0.12 + k * 0.05
                pts.append((0.50 + math.cos(t) * r, 0.50 + math.sin(t) * r))
            c.line(pts, hexc("#c9ced6"), 0.06)
        c.circle(0.50, 0.50, 0.07, hexc("#f4efe0"))
    return draw


def ability_riposte():
    def draw(c):
        _ability_plate(c, "#79c85a")
        _blade(c, (0.22, 0.30), (0.78, 0.72), 0.07)
        _blade(c, (0.22, 0.72), (0.78, 0.30), 0.07)
        c.line([(0.60, 0.20), (0.80, 0.20), (0.80, 0.40)], hexc("#79c85a"), 0.06)  # turned back
    return draw


def ability_execute():
    def draw(c):
        _ability_plate(c, "#8a2a2a")
        c.line([(0.30, 0.82), (0.64, 0.24)], hexc("#8a5a32"), 0.07)  # haft
        c.poly([(0.52, 0.16), (0.82, 0.24), (0.76, 0.50), (0.58, 0.38)], hexc("#c9ced6"))
        c.poly([(0.66, 0.22), (0.82, 0.24), (0.76, 0.50)], shade(hexc("#c9ced6"), 0.75))
        c.circle(0.30, 0.42, 0.07, hexc("#c2483f"))
    return draw


def ability_battle_cry():
    def draw(c):
        _ability_plate(c, "#e2b23f")
        c.poly([(0.20, 0.42), (0.40, 0.42), (0.62, 0.24), (0.62, 0.76), (0.40, 0.58), (0.20, 0.58)], hexc("#d9ad55"))
        c.poly([(0.40, 0.50), (0.62, 0.50), (0.62, 0.76), (0.40, 0.58)], shade(hexc("#d9ad55"), 0.75))
        for y0, y1 in ((0.30, 0.24), (0.50, 0.50), (0.70, 0.76)):
            c.line([(0.70, y0 + (0.50 - y0) * 0.3), (0.86, y1)], hexc("#fff0c4"), 0.05)
    return draw


# Ranged and Magic abilities (from the approved mockup, mockups/ranged-magic-abilities).
def _arrow(c, a, b, col="#c9ced6", shaft="#c9a678", fl="#c2483f", w=0.045):
    (x0, y0), (x1, y1) = a, b
    c.line([a, b], hexc(shaft), w)
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy); ux, uy = dx / L, dy / L; px, py = -uy, ux
    c.poly([(x1 + ux * 0.10, y1 + uy * 0.10), (x1 + px * 0.06, y1 + py * 0.06), (x1 - px * 0.06, y1 - py * 0.06)], hexc(col))
    c.poly([(x0, y0), (x0 + ux * 0.10 + px * 0.06, y0 + uy * 0.10 + py * 0.06), (x0 + ux * 0.10 - px * 0.06, y0 + uy * 0.10 - py * 0.06)], hexc(fl))


def _ab_power_shot(c):
    _ability_plate(c, "#e8842e"); _arrow(c, (0.20, 0.80), (0.66, 0.34), w=0.06); _star(c, 0.74, 0.26, 0.20, 0.08, 6, hexc("#f3cd75"))
def _ab_pinning_shot(c):
    _ability_plate(c, "#6489b3"); _arrow(c, (0.22, 0.30), (0.62, 0.62)); c.rect(0.60, 0.66, 0.84, 0.72, hexc("#8a5a32"))
    for x in (0.70, 0.80): c.line([(x, 0.40), (x, 0.52)], hexc("#f3cd75"), 0.04)
def _ab_volley(c):
    _ability_plate(c, "#79c85a")
    for dx in (-0.16, 0.0, 0.16): _arrow(c, (0.30 + dx, 0.80), (0.50 + dx, 0.30), w=0.035)
def _ab_aimed_shot(c):
    _ability_plate(c, "#f3cd75")
    c.circle(0.5, 0.5, 0.30, hexc("#c2483f")); c.circle(0.5, 0.5, 0.21, hexc("#f4efe0")); c.circle(0.5, 0.5, 0.12, hexc("#c2483f"))
    _arrow(c, (0.16, 0.84), (0.44, 0.56), w=0.04)
def _ab_hunters_mark(c):
    _ability_plate(c, "#c2483f")
    c.line([(0.5, 0.18), (0.5, 0.82)], hexc("#f4efe0"), 0.04); c.line([(0.18, 0.5), (0.82, 0.5)], hexc("#f4efe0"), 0.04)
    c.circle(0.5, 0.5, 0.14, hexc("#c2483f")); c.circle(0.5, 0.5, 0.07, hexc("#fff0c4"))
def _ab_kill_shot(c):
    _ability_plate(c, "#8a2a2a"); _arrow(c, (0.18, 0.50), (0.66, 0.50), w=0.05)
    c.poly([(0.70, 0.30), (0.86, 0.50), (0.70, 0.70), (0.76, 0.50)], hexc("#c2483f"))
def _ab_barrage(c):
    _ability_plate(c, "#e2b23f")
    for y in (0.30, 0.50, 0.70): _arrow(c, (0.18, y), (0.66, y), w=0.035)
    c.poly([(0.74, 0.22), (0.60, 0.52), (0.72, 0.52), (0.64, 0.80), (0.86, 0.44), (0.74, 0.44)], hexc("#f3cd75"))

def _ab_arcane_bolt(c):
    _ability_plate(c, "#c08af0"); _star(c, 0.5, 0.5, 0.36, 0.14, 4, hexc("#c08af0")); _star(c, 0.5, 0.5, 0.20, 0.08, 4, hexc("#fff0c4"), rot=-45)
def _ab_frost_bind(c):
    _ability_plate(c, "#a9c3e0")
    for k in range(3):
        a = math.radians(k * 60)
        c.line([(0.5 - math.cos(a) * 0.32, 0.5 - math.sin(a) * 0.32), (0.5 + math.cos(a) * 0.32, 0.5 + math.sin(a) * 0.32)], hexc("#dcecff"), 0.06)
    c.circle(0.5, 0.5, 0.08, hexc("#7fb0e0"))
def _ab_ignite(c):
    _ability_plate(c, "#e8842e")
    c.poly([(0.5, 0.16), (0.72, 0.52), (0.64, 0.80), (0.36, 0.80), (0.28, 0.52)], hexc("#e8842e"))
    c.poly([(0.5, 0.40), (0.62, 0.62), (0.56, 0.78), (0.44, 0.78), (0.38, 0.62)], hexc("#f3cd75"))
def _ab_chain_lightning(c):
    _ability_plate(c, "#7fe3e0")
    c.line([(0.30, 0.18), (0.52, 0.42), (0.40, 0.52), (0.66, 0.82)], hexc("#dff8ff"), 0.07)
    c.line([(0.52, 0.42), (0.76, 0.34)], hexc("#7fe3e0"), 0.05); c.line([(0.40, 0.52), (0.22, 0.62)], hexc("#7fe3e0"), 0.05)
def _ab_ward(c):
    _ability_plate(c, "#5a82be")
    c.circle(0.5, 0.5, 0.32, hexc("#5a82be")); c.circle(0.5, 0.5, 0.24, hexc("#2a2230")); c.circle(0.5, 0.5, 0.16, hexc("#9fc0ea"))
    _star(c, 0.5, 0.5, 0.12, 0.05, 4, hexc("#fff0c4"))
def _ab_soul_siphon(c):
    _ability_plate(c, "#79a85a")
    c.circle(0.36, 0.62, 0.15, hexc("#c2483f")); c.poly([(0.36, 0.38), (0.48, 0.60), (0.24, 0.60)], hexc("#c2483f"))
    c.line([(0.52, 0.60), (0.64, 0.42), (0.76, 0.28)], hexc("#79c85a"), 0.06); c.poly([(0.80, 0.18), (0.82, 0.38), (0.66, 0.30)], hexc("#79c85a"))
def _ab_meteor(c):
    _ability_plate(c, "#d0524a")
    for k, w in ((0, 0.10), (0.06, 0.06)): c.line([(0.18 + k, 0.18), (0.56, 0.56)], hexc("#f3cd75" if k else "#e8842e"), w)
    c.circle(0.62, 0.62, 0.17, hexc("#7a3a2a")); c.circle(0.58, 0.58, 0.08, hexc("#d0524a"))


ABILITY_ICONS = {
    "melee_heavy_strike": ability_heavy_strike, "melee_shield_bash": ability_shield_bash, "melee_rend": ability_rend,
    "melee_whirlwind": ability_whirlwind, "melee_riposte": ability_riposte, "melee_execute": ability_execute,
    "melee_battle_cry": ability_battle_cry,
    "ranged_power_shot": lambda: _ab_power_shot,
    "ranged_pinning_shot": lambda: _ab_pinning_shot,
    "ranged_volley": lambda: _ab_volley,
    "ranged_aimed_shot": lambda: _ab_aimed_shot,
    "ranged_hunters_mark": lambda: _ab_hunters_mark,
    "ranged_kill_shot": lambda: _ab_kill_shot,
    "ranged_barrage": lambda: _ab_barrage,
    "magic_arcane_bolt": lambda: _ab_arcane_bolt,
    "magic_frost_bind": lambda: _ab_frost_bind,
    "magic_ignite": lambda: _ab_ignite,
    "magic_chain_lightning": lambda: _ab_chain_lightning,
    "magic_ward": lambda: _ab_ward,
    "magic_soul_siphon": lambda: _ab_soul_siphon,
    "magic_meteor": lambda: _ab_meteor,
}
