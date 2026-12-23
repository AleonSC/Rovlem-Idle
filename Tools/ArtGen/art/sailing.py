"""Sailing"""

import math

from .core import hexc, shade
from .pets import _eye


def _hull(c, x0, x1, top, depth, col, trim):
    """A boat's hull seen from the side: raised bow on the left, a trim stripe under the rail."""
    c.poly([(x0 - 0.04, top - 0.05), (x1, top), (x1 - 0.07, top + depth), (x0 + 0.06, top + depth)], shade(col, 0.7))
    c.poly([(x0 - 0.03, top - 0.04), (x1 - 0.01, top + 0.005), (x1 - 0.07, top + depth - 0.02), (x0 + 0.06, top + depth - 0.02)], col)
    c.line([(x0 - 0.02, top - 0.02), (x1 - 0.02, top + 0.02)], trim, 0.03)


def _mast(c, x, top, h):
    c.line([(x, top), (x, top - h)], hexc("#5a3b1f"), 0.03)


def _lateen(c, x, top, h, w, cloth):
    """A triangular sail behind the mast, filled by the wind."""
    c.poly([(x + 0.02, top - h), (x + 0.02, top - 0.04), (x + w, top - 0.05)], cloth)
    c.poly([(x + 0.02, top - h), (x + 0.02, top - 0.04), (x + w * 0.35, top - 0.06)], shade(cloth, 0.82))


def _square(c, x, top, h, w, cloth):
    """A square sail on a yard, bellied forward."""
    y0, y1 = top - h, top - h * 0.25
    c.line([(x - w / 2 - 0.02, y0), (x + w / 2 + 0.02, y0)], hexc("#5a3b1f"), 0.025)
    c.poly([(x - w / 2, y0), (x + w / 2, y0), (x + w / 2 + 0.03, (y0 + y1) / 2), (x + w / 2, y1), (x - w / 2, y1),
            (x - w / 2 + 0.03, (y0 + y1) / 2)], cloth)
    c.line([(x - w / 2 + 0.03, (y0 + y1) / 2), (x + w / 2 + 0.03, (y0 + y1) / 2)], shade(cloth, 0.82), 0.02)


def _water(c, water):
    w = hexc(water)
    c.ellipse(0.02, 0.70, 0.98, 0.98, shade(w, 0.7))
    c.ellipse(0.04, 0.70, 0.96, 0.95, w)
    for x, y in ((0.14, 0.80), (0.70, 0.86), (0.40, 0.90), (0.84, 0.78)):
        c.line([(x, y), (x + 0.08, y)], shade(w, 1.35), 0.02)


def boat(kind, hull="#7a5130", cloth="#efe8da", water="#2f6f9a", extra=None):
    """Sailing node (on water) or boat item (water=None).
    kind: ferry, fishing, merchant (other people's boats), skiff (yours), ship (a captain's).
    extra: island, reeds, rocks, storm, firmament: what's around it."""
    hull, cloth, trim = hexc(hull), hexc(cloth), hexc("#c9a13a")

    def draw(c):
        if extra == "storm":  # dark clouds and a lightning flash at the edge of the map
            c.ellipse(0.04, 0.04, 0.50, 0.22, hexc("#4a4a5a"))
            c.ellipse(0.40, 0.02, 0.96, 0.20, hexc("#3e3e4c"))
            c.poly([(0.80, 0.18), (0.74, 0.32), (0.80, 0.32), (0.74, 0.46)], hexc("#f3e27a"))
        if extra == "firmament":  # the sky past The Crack: a dome of night glass, stars, a crack where the bow hit it
            c.ellipse(-0.10, -0.30, 1.10, 0.70, hexc("#9fe0ff"))
            c.ellipse(-0.08, -0.28, 1.08, 0.68, hexc("#16244a"))
            for x, y in ((0.14, 0.20), (0.30, 0.08), (0.62, 0.14), (0.84, 0.26), (0.46, 0.30), (0.74, 0.06)):
                c.circle(x, y, 0.02, hexc("#fff6d8"))
            c.line([(0.86, 0.40), (0.80, 0.32), (0.84, 0.24)], hexc("#e8f4ff"), 0.02)
            c.line([(0.80, 0.32), (0.74, 0.30)], hexc("#e8f4ff"), 0.02)
        if extra == "island":
            c.ellipse(0.62, 0.56, 0.98, 0.78, hexc("#d9c38a"))
            c.line([(0.80, 0.62), (0.84, 0.36)], hexc("#7a5130"), 0.03)
            for dx, dy in ((-0.10, 0.02), (0.08, 0.00), (0.00, -0.04)):
                c.poly([(0.84, 0.36), (0.84 + dx, 0.38 + dy), (0.84 + dx * 0.6, 0.42 + dy)], hexc("#4f8a3a"))
        if water:
            _water(c, water)
        if extra == "reeds":
            for x in (0.08, 0.12, 0.88, 0.92):
                c.line([(x, 0.86), (x + 0.02, 0.62)], hexc("#7a9a4a"), 0.02)
                c.ellipse(x - 0.005, 0.60, x + 0.035, 0.68, hexc("#7a5130"))
        if extra == "buoy":  # charting the waters: a striped marker buoy bobbing beside the skiff
            c.line([(0.84, 0.70), (0.84, 0.50)], hexc("#5a3b1f"), 0.02)
            c.poly([(0.84, 0.50), (0.94, 0.54), (0.84, 0.58)], hexc("#c8402e"))
            c.ellipse(0.76, 0.66, 0.92, 0.80, hexc("#c8402e"))
            c.rect(0.76, 0.71, 0.92, 0.74, hexc("#efe8da"))
        if extra == "rocks":
            c.ellipse(0.74, 0.70, 0.96, 0.86, hexc("#6a6560"))
            c.ellipse(0.78, 0.70, 0.90, 0.78, hexc("#8a8580"))
        y = 0.76 if water else 0.70
        if kind == "ferry":  # a wide flat boat with a little cabin and a flag
            _hull(c, 0.16, 0.86, y, 0.12, hull, trim)
            c.rect(0.38, y - 0.18, 0.66, y - 0.01, hexc("#b8945a"))
            c.rect(0.36, y - 0.22, 0.68, y - 0.17, hexc("#8a3a2a"))
            c.rect(0.44, y - 0.13, 0.50, y - 0.07, hexc("#bfe0e8"))
            c.rect(0.55, y - 0.13, 0.61, y - 0.07, hexc("#bfe0e8"))
            c.line([(0.52, y - 0.22), (0.52, y - 0.36)], hexc("#5a3b1f"), 0.02)
            c.poly([(0.53, y - 0.36), (0.66, y - 0.33), (0.53, y - 0.30)], hexc("#c2384a"))
        elif kind == "fishing":  # one mast, a small sail and a net over the side
            _hull(c, 0.20, 0.82, y, 0.12, hull, trim)
            _mast(c, 0.46, y, 0.46)
            _lateen(c, 0.46, y, 0.44, 0.28, cloth)
            c.line([(0.24, y - 0.02), (0.16, y + 0.10)], hexc("#c9b88a"), 0.015)
            for k in range(3):
                c.line([(0.18 + k * 0.03, y + 0.02), (0.16 + k * 0.03, y + 0.10)], hexc("#c9b88a"), 0.01)
        elif kind == "merchant":  # two masts, square sails, crates on deck
            _hull(c, 0.10, 0.90, y, 0.14, hull, trim)
            for mx, h in ((0.33, 0.52), (0.67, 0.46)):
                _mast(c, mx, y, h)
                _square(c, mx, y, h - 0.02, 0.20, cloth)
            for cx in (0.20, 0.76):
                c.rect(cx, y - 0.08, cx + 0.07, y - 0.01, hexc("#a8784a"))
        elif kind == "skiff":  # your own: small, one triangular sail
            _hull(c, 0.26, 0.76, y, 0.10, hull, trim)
            _mast(c, 0.46, y, 0.44)
            _lateen(c, 0.46, y, 0.42, 0.26, cloth)
            c.poly([(0.47, y - 0.44), (0.58, y - 0.42), (0.47, y - 0.39)], hexc("#3f8fa8"))  # your pennant
        else:  # ship: three masts, a captain's flag
            _hull(c, 0.06, 0.94, y, 0.16, hull, trim)
            for k in range(4):
                c.circle(0.24 + k * 0.15, y + 0.05, 0.018, shade(hull, 0.5))  # ports
            for mx, h, w in ((0.22, 0.46, 0.14), (0.50, 0.60, 0.18), (0.78, 0.44, 0.14)):
                _mast(c, mx, y, h)
                _square(c, mx, y - 0.02, h - 0.06, w, cloth)
            c.poly([(0.51, y - 0.58), (0.64, y - 0.55), (0.51, y - 0.52)], hexc("#3f8fa8"))
    return draw


def workplace(kind):
    """Rank workplaces (ContentDb.Workplaces): what a practitioner claims to work for themselves."""
    wood, dark, light = hexc("#a8784a"), hexc("#6b4426"), hexc("#c9a06a")
    iron, ironl, bronze = hexc("#5a5e66"), hexc("#8a9098"), hexc("#b0763a")
    canvas, red = hexc("#e8dcc0"), hexc("#a83a2a")

    def draw(c):
        if kind == "logging_camp":  # a canvas tent, a log pile and an axe in a stump
            c.poly([(0.08, 0.72), (0.34, 0.24), (0.60, 0.72)], canvas)
            c.poly([(0.34, 0.24), (0.60, 0.72), (0.44, 0.72)], shade(canvas, 0.8))
            c.poly([(0.28, 0.72), (0.34, 0.50), (0.40, 0.72)], dark)
            for i, (x, y) in enumerate(((0.62, 0.80), (0.78, 0.80), (0.70, 0.68))):
                c.circle(x, y, 0.08, wood)
                c.circle(x, y, 0.045, light)
            c.rect(0.10, 0.78, 0.26, 0.90, wood)
            c.line([(0.18, 0.78), (0.24, 0.58)], dark, 0.04)
            c.poly([(0.22, 0.58), (0.32, 0.56), (0.30, 0.66)], ironl)
        elif kind == "mine_cart":  # an iron cart full of ore on rails
            c.line([(0.04, 0.88), (0.96, 0.88)], dark, 0.04)
            for x in (0.12, 0.32, 0.52, 0.72, 0.90):
                c.rect(x - 0.03, 0.86, x + 0.03, 0.92, wood)
            for x, y in ((0.30, 0.38), (0.46, 0.34), (0.62, 0.38), (0.40, 0.42), (0.56, 0.42)):
                c.circle(x, y, 0.08, hexc("#7a6a5a"))
                c.circle(x - 0.02, y - 0.02, 0.025, hexc("#c08a5a"))
            c.poly([(0.14, 0.42), (0.86, 0.42), (0.78, 0.76), (0.22, 0.76)], iron)
            c.rect(0.14, 0.42, 0.86, 0.48, ironl)
            for x in (0.32, 0.68):
                c.circle(x, 0.80, 0.08, hexc("#2e3036"))
                c.circle(x, 0.80, 0.03, ironl)
        elif kind == "rowboat":  # a small boat with two oars
            c.line([(0.10, 0.40), (0.42, 0.62)], wood, 0.035)
            c.line([(0.90, 0.40), (0.58, 0.62)], wood, 0.035)
            c.poly([(0.08, 0.58), (0.92, 0.58), (0.80, 0.78), (0.20, 0.78)], wood)
            c.rect(0.08, 0.56, 0.92, 0.61, hexc("#c9a13a"))
            c.rect(0.40, 0.60, 0.60, 0.64, dark)
            c.ellipse(0.04, 0.34, 0.16, 0.44, light)
            c.ellipse(0.84, 0.34, 0.96, 0.44, light)
        elif kind == "foragers_basket":  # a wicker basket with herbs and berries
            for x, col in ((0.30, "#4f8a3a"), (0.46, "#6aa84a"), (0.62, "#4f8a3a")):
                c.ellipse(x - 0.08, 0.24, x + 0.08, 0.50, hexc(col))
            for x, y in ((0.38, 0.44), (0.56, 0.42), (0.68, 0.46)):
                c.circle(x, y, 0.05, hexc("#b8324a"))
            c.line([(0.20, 0.50), (0.30, 0.16), (0.70, 0.16), (0.80, 0.50)], dark, 0.04)
            c.poly([(0.14, 0.48), (0.86, 0.48), (0.76, 0.88), (0.24, 0.88)], light)
            for y in (0.58, 0.68, 0.78):
                c.line([(0.18, y), (0.82, y)], wood, 0.02)
            for x in (0.32, 0.50, 0.68):
                c.line([(x, 0.50), (x, 0.86)], wood, 0.02)
        elif kind == "hunting_blind":  # a screen of poles and branches with a slit to look out of
            leaf = [hexc(x) for x in ("#35602f", "#4f8a3a", "#6aa84a")]
            c.line([(0.16, 0.94), (0.24, 0.20)], dark, 0.05)
            c.line([(0.84, 0.94), (0.76, 0.20)], dark, 0.05)
            for k in range(8):
                x = 0.18 + k * 0.091
                c.line([(x, 0.90), (x + (0.5 - x) * 0.12, 0.26)], (wood, light)[k % 2], 0.075)
            c.rect(0.30, 0.42, 0.70, 0.53, (24, 18, 16, 255))
            c.rect(0.42, 0.45, 0.46, 0.49, (244, 232, 200, 255))
            c.rect(0.55, 0.45, 0.59, 0.49, (244, 232, 200, 255))
            for k in range(13):
                x, y = 0.12 + k * 0.063, 0.22 - 0.05 * (k % 3) + abs(k - 6) * 0.012
                c.ellipse(x - 0.08, y - 0.06, x + 0.08, y + 0.08, leaf[k % 3])
            for k in range(9):
                x, y = 0.14 + k * 0.09, 0.80 + 0.05 * (k % 2)
                c.ellipse(x - 0.07, y - 0.06, x + 0.07, y + 0.07, leaf[(k + 1) % 3])
        elif kind == "bellows":  # a pair of forge bellows
            c.poly([(0.20, 0.30), (0.72, 0.40), (0.72, 0.62), (0.20, 0.72)], hexc("#7a4a2a"))
            for k in range(3):
                x = 0.32 + k * 0.12
                c.line([(x, 0.30 + k * 0.03), (x, 0.70 - k * 0.03)], hexc("#5a3420"), 0.02)
            c.poly([(0.16, 0.26), (0.70, 0.36), (0.70, 0.40), (0.16, 0.32)], wood)
            c.poly([(0.16, 0.68), (0.70, 0.60), (0.70, 0.64), (0.16, 0.74)], wood)
            c.poly([(0.70, 0.44), (0.94, 0.48), (0.94, 0.54), (0.70, 0.58)], bronze)
            c.rect(0.04, 0.24, 0.20, 0.30, dark)
            c.rect(0.04, 0.70, 0.20, 0.76, dark)
        elif kind == "iron_stove":  # a squat iron stove with a fire and a chimney
            c.rect(0.66, 0.08, 0.78, 0.34, iron)
            c.rect(0.16, 0.30, 0.84, 0.82, iron)
            c.rect(0.12, 0.28, 0.88, 0.36, ironl)
            c.rect(0.26, 0.48, 0.74, 0.74, hexc("#2e3036"))
            c.ellipse(0.32, 0.56, 0.68, 0.76, hexc("#e0702a"))
            c.ellipse(0.40, 0.62, 0.60, 0.76, hexc("#f3c84a"))
            for x in (0.20, 0.80):
                c.rect(x - 0.03, 0.82, x + 0.03, 0.92, hexc("#2e3036"))
        elif kind == "tool_chest":  # a bronze-bound chest with tools on top
            c.line([(0.20, 0.30), (0.52, 0.18)], dark, 0.04)
            c.rect(0.48, 0.12, 0.60, 0.22, ironl)
            c.line([(0.60, 0.32), (0.84, 0.16)], wood, 0.04)
            c.rect(0.10, 0.34, 0.90, 0.84, wood)
            c.rect(0.10, 0.34, 0.90, 0.48, light)
            for x in (0.18, 0.82):
                c.rect(x - 0.03, 0.34, x + 0.03, 0.84, bronze)
            c.rect(0.10, 0.46, 0.90, 0.50, bronze)
            c.rect(0.44, 0.48, 0.56, 0.60, hexc("#c9a13a"))
        elif kind == "fletchers_bench":  # a low bench, a bundle of shafts, a pot of feathers and a finished arrow
            c.rect(0.08, 0.50, 0.92, 0.60, wood)
            c.rect(0.08, 0.50, 0.92, 0.53, light)
            for x in (0.14, 0.86):
                c.rect(x - 0.03, 0.60, x + 0.03, 0.90, dark)
            for k in range(5):
                c.line([(0.16 + k * 0.03, 0.48), (0.24 + k * 0.03, 0.14)], light, 0.025)
            c.rect(0.15, 0.36, 0.35, 0.40, red)
            c.rect(0.58, 0.32, 0.80, 0.50, iron)
            for x, col in ((0.62, canvas), (0.69, red), (0.76, canvas)):
                c.poly([(x, 0.34), (x - 0.04, 0.12), (x + 0.04, 0.14)], col)
            c.line([(0.30, 0.46), (0.86, 0.44)], dark, 0.025)
            c.poly([(0.92, 0.44), (0.84, 0.40), (0.84, 0.48)], ironl)
        elif kind == "scribes_desk":  # a slanted desk with a scroll, ink and a quill
            c.poly([(0.10, 0.36), (0.90, 0.28), (0.90, 0.40), (0.10, 0.48)], wood)
            c.poly([(0.22, 0.34), (0.62, 0.30), (0.62, 0.40), (0.22, 0.44)], canvas)
            for k in range(3):
                c.line([(0.26, 0.37 + k * 0.025), (0.58, 0.33 + k * 0.025)], hexc("#7a6a5a"), 0.01)
            c.rect(0.14, 0.46, 0.86, 0.54, dark)
            for x in (0.18, 0.82):
                c.rect(x - 0.03, 0.54, x + 0.03, 0.90, dark)
            c.ellipse(0.70, 0.18, 0.82, 0.30, hexc("#2a2a3a"))
            c.line([(0.76, 0.22), (0.92, 0.04)], hexc("#efe8da"), 0.03)
    return draw


def icon_wheel():
    """Sailing: a ship's wheel."""
    wood, dark = hexc("#a8784a"), hexc("#6b4426")

    def draw(c):
        for k in range(8):  # spokes with handles past the rim
            a = math.radians(k * 45)
            c.line([(0.50, 0.50), (0.50 + math.cos(a) * 0.46, 0.50 + math.sin(a) * 0.46)], dark, 0.06)
            c.circle(0.50 + math.cos(a) * 0.44, 0.50 + math.sin(a) * 0.44, 0.05, wood)
        c.circle(0.50, 0.50, 0.32, dark)
        c.circle(0.50, 0.50, 0.26, (0, 0, 0, 0))
        c.circle(0.50, 0.50, 0.30, wood)
        c.circle(0.50, 0.50, 0.24, (0, 0, 0, 0))
        for k in range(8):
            a = math.radians(k * 45)
            c.line([(0.50, 0.50), (0.50 + math.cos(a) * 0.26, 0.50 + math.sin(a) * 0.26)], wood, 0.04)
        c.circle(0.50, 0.50, 0.08, hexc("#c9a13a"))
        c.circle(0.48, 0.48, 0.03, shade(hexc("#c9a13a"), 1.4))
    return draw


def pet_gull():
    body, wing, beak, leg = hexc("#f2f0ea"), hexc("#9aa4ae"), hexc("#f2c23a"), hexc("#e8904a")

    def draw(c):
        c.poly([(0.66, 0.60), (0.98, 0.70), (0.70, 0.76)], shade(wing, 0.6))  # wing tips
        c.ellipse(0.22, 0.40, 0.80, 0.84, body)
        c.ellipse(0.42, 0.44, 0.86, 0.72, wing)
        c.line([(0.48, 0.58), (0.80, 0.62)], shade(wing, 0.75), 0.02)
        c.circle(0.32, 0.34, 0.17, body)
        c.poly([(0.18, 0.34), (0.02, 0.38), (0.18, 0.41)], beak)
        c.circle(0.07, 0.385, 0.015, hexc("#d0443a"))  # the red spot
        _eye(c, 0.27, 0.31, 0.035)
        c.line([(0.42, 0.84), (0.40, 0.97)], leg, 0.035)
        c.line([(0.58, 0.84), (0.60, 0.97)], leg, 0.035)
    return draw


def tool_compass(metal):
    """A brass-cased compass in the tier's metal (the Sailing shop tools)."""
    m = hexc(metal)

    def draw(c):
        c.circle(0.50, 0.14, 0.08, shade(m, 0.7))  # loop
        c.circle(0.50, 0.14, 0.04, (0, 0, 0, 0))
        c.circle(0.50, 0.56, 0.40, shade(m, 0.7))
        c.circle(0.50, 0.55, 0.37, m)
        c.circle(0.50, 0.56, 0.29, hexc("#efe3cc"))
        for k in range(4):
            a = math.radians(k * 90)
            c.line([(0.50 + math.cos(a) * 0.22, 0.56 + math.sin(a) * 0.22), (0.50 + math.cos(a) * 0.27, 0.56 + math.sin(a) * 0.27)], hexc("#6b5a44"), 0.02)
        c.poly([(0.50, 0.32), (0.55, 0.56), (0.45, 0.56)], hexc("#d0443a"))  # needle
        c.poly([(0.50, 0.80), (0.55, 0.56), (0.45, 0.56)], hexc("#3a3a44"))
        c.circle(0.50, 0.56, 0.03, shade(m, 1.4))
        c.line([(0.24, 0.40), (0.32, 0.30)], shade(m, 1.5), 0.025)  # glint
    return draw


# ---------------- A deckhand's dock chores (Sailing, before the crew jobs) ----------------

DOCK_WOOD, DOCK_DARK = hexc("#a8784a"), hexc("#6b4a2e")


def _dock_deck(c, y=0.78):
    """Deck planks seen from a low angle."""
    c.ellipse(0.04, 0.86, 0.96, 0.98, (0, 0, 0, 70))
    c.poly([(0.10, y), (0.90, y), (0.98, 0.92), (0.02, 0.92)], shade(DOCK_WOOD, 0.85))
    for i in range(1, 4):
        t = i / 4
        c.line([(0.10 + 0.80 * t, y), (0.02 + 0.96 * t, 0.92)], shade(DOCK_WOOD, 0.6), 0.015)


def dock_scrub_deck():
    """Wet planks, a bucket of suds and a scrubbing brush."""
    def draw(c):
        _dock_deck(c)
        c.ellipse(0.10, 0.80, 0.46, 0.88, hexc("#8fd0f0"))  # a wet patch
        b = hexc("#8a6237")
        c.poly([(0.54, 0.44), (0.86, 0.44), (0.82, 0.84), (0.58, 0.84)], b)
        for y in (0.52, 0.68):
            c.line([(0.55, y), (0.85, y)], hexc("#5a5e66"), 0.025)
        for x, y, r in ((0.60, 0.38, 0.07), (0.70, 0.34, 0.08), (0.80, 0.38, 0.06), (0.74, 0.26, 0.05)):
            c.circle(x, y, r, hexc("#eef6ff"))  # suds
        c.rect(0.12, 0.66, 0.44, 0.74, hexc("#c8a060"))  # the brush
        for x in (0.15, 0.21, 0.27, 0.33, 0.39):
            c.line([(x, 0.74), (x, 0.80)], hexc("#e6d4a0"), 0.02)
        c.line([(0.28, 0.66), (0.40, 0.34)], hexc("#7a5130"), 0.04)
    return draw


def dock_coil_rope():
    """A rope coiled flat on the deck, its end trailing off."""
    rope = hexc("#d2b27a")

    def draw(c):
        _dock_deck(c)
        for i, (w, h) in enumerate(((0.36, 0.16), (0.28, 0.12), (0.20, 0.085), (0.12, 0.05))):
            c.ellipse(0.50 - w, 0.62 - h, 0.50 + w, 0.62 + h, shade(rope, 0.75 if i % 2 else 1.0))
        c.ellipse(0.44, 0.59, 0.56, 0.65, shade(rope, 0.45))
        for y in (0.50, 0.40, 0.30):  # the top of the coil, stacked
            c.ellipse(0.20, y, 0.80, y + 0.16, shade(rope, 0.75))
            c.ellipse(0.24, y, 0.76, y + 0.12, rope)
        c.ellipse(0.34, 0.32, 0.66, 0.40, shade(rope, 0.45))
        c.line([(0.80, 0.70), (0.92, 0.82), (0.86, 0.92)], rope, 0.05)  # the loose end
    return draw


def dock_top_off_kegs():
    """A beer keg standing on the quay, ale poured in from a jug and foaming over its top."""
    def draw(c):
        c.ellipse(0.04, 0.84, 0.96, 0.98, (0, 0, 0, 70))
        k = hexc("#9a6a3a")
        c.poly([(0.16, 0.42), (0.64, 0.42), (0.70, 0.66), (0.64, 0.90), (0.16, 0.90), (0.10, 0.66)], k)  # bulging staves
        c.poly([(0.30, 0.42), (0.46, 0.42), (0.48, 0.66), (0.46, 0.90), (0.30, 0.90), (0.28, 0.66)], shade(k, 1.15))
        for y in (0.50, 0.82):
            c.line([(0.14, y), (0.66, y)], hexc("#5a5e66"), 0.035)
        c.rect(0.66, 0.70, 0.78, 0.75, hexc("#c8a050"))  # the tap
        c.rect(0.74, 0.70, 0.78, 0.80, hexc("#c8a050"))
        c.ellipse(0.16, 0.36, 0.64, 0.48, shade(k, 0.7))  # the lid
        for x, y, r in ((0.30, 0.40, 0.07), (0.42, 0.37, 0.08), (0.53, 0.40, 0.06), (0.20, 0.46, 0.04)):
            c.circle(x, y, r, hexc("#fff4d8"))  # foam
        c.line([(0.47, 0.30), (0.56, 0.16)], hexc("#e0a838"), 0.05)  # ale pouring in
        j = hexc("#b0b4bc")  # the jug, tipped
        c.poly([(0.52, 0.12), (0.84, 0.02), (0.92, 0.24), (0.62, 0.30)], j)
        c.poly([(0.52, 0.12), (0.62, 0.30), (0.54, 0.26)], shade(j, 0.7))
        c.line([(0.86, 0.06), (0.98, 0.12), (0.92, 0.22)], shade(j, 0.7), 0.03)
    return draw


def dock_load_ship():
    """A crate swinging up in a rope sling from a hook, another waiting on the quay."""
    crate = hexc("#b88a52")

    def box(c, x0, y0, x1, y1):
        c.rect(x0, y0, x1, y1, crate)
        c.rect(x0, y0, x1, y0 + 0.04, shade(crate, 1.2))
        c.line([(x0, y0), (x1, y1)], shade(crate, 0.65), 0.03)
        c.line([(x0, y1), (x1, y0)], shade(crate, 0.65), 0.03)
        for x in (x0, x1):
            c.line([(x, y0), (x, y1)], shade(crate, 0.55), 0.03)

    def draw(c):
        c.ellipse(0.04, 0.84, 0.96, 0.98, (0, 0, 0, 70))
        c.rect(0.02, 0.86, 0.98, 0.94, shade(DOCK_WOOD, 0.75))  # the quay edge
        box(c, 0.08, 0.62, 0.40, 0.88)
        rope = hexc("#d2b27a")
        c.line([(0.68, 0.02), (0.68, 0.14)], rope, 0.03)
        c.line([(0.64, 0.16), (0.68, 0.12), (0.72, 0.16), (0.70, 0.20)], hexc("#7a7e86"), 0.03)  # hook
        c.line([(0.68, 0.20), (0.50, 0.40)], rope, 0.025)
        c.line([(0.68, 0.20), (0.86, 0.40)], rope, 0.025)
        box(c, 0.50, 0.38, 0.86, 0.66)
    return draw


def dock_tar_hull():
    """Hull planks, half tarred black, a pot of steaming tar and its brush."""
    def draw(c):
        c.ellipse(0.04, 0.84, 0.96, 0.98, (0, 0, 0, 70))
        c.poly([(0.04, 0.14), (0.96, 0.22), (0.90, 0.66), (0.10, 0.58)], DOCK_WOOD)  # the hull's flank
        for i in range(1, 5):
            t = i / 5
            c.line([(0.04 + 0.06 * t, 0.14 + 0.44 * t), (0.96 - 0.06 * t, 0.22 + 0.44 * t)], shade(DOCK_WOOD, 0.65), 0.02)
        tar = hexc("#3a2c24")
        c.poly([(0.04, 0.14), (0.44, 0.17), (0.46, 0.62), (0.10, 0.58)], tar)
        c.line([(0.12, 0.24), (0.38, 0.26)], hexc("#7a6a5a"), 0.02)
        c.line([(0.14, 0.42), (0.40, 0.44)], hexc("#7a6a5a"), 0.02)  # its shine
        p = hexc("#4a4e56")
        c.poly([(0.56, 0.62), (0.90, 0.62), (0.86, 0.92), (0.60, 0.92)], p)
        c.ellipse(0.56, 0.58, 0.90, 0.66, hexc("#1e1814"))
        c.line([(0.78, 0.62), (0.92, 0.38)], hexc("#7a5130"), 0.04)  # brush handle
        for x, y in ((0.64, 0.52), (0.70, 0.44)):
            c.circle(x, y, 0.035, (220, 220, 220, 150))  # steam
    return draw


# Sailing's dock chores (ContentDb.Sailing, mockups/sailing-dock-chores): node id -> (draw fn, colours that fly off on each go).
DOCK_CHORES = {
    "dock_scrub_deck": (dock_scrub_deck, ("#8fd0f0", "#eef6ff", "#c8a060")),
    "dock_coil_rope": (dock_coil_rope, ("#d2b27a", "#e6d4a0", "#a8784a")),
    "dock_top_off_kegs": (dock_top_off_kegs, ("#e0a838", "#fff4d8", "#9a6a3a")),
    "dock_load_ship": (dock_load_ship, ("#b88a52", "#d2b27a", "#7a5130")),
    "dock_tar_hull": (dock_tar_hull, ("#3a2c24", "#1e1814", "#a8784a")),
}
