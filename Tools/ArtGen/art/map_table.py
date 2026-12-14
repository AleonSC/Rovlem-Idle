"""Cartography's Map table (ContentDb.CartographyLinks): parchment (Inscription) and the maps drawn on it."""

import math

from .core import hexc, shade

PAPER, EDGE, INK, RED = "#e6d4a6", "#b89a5a", "#5a4a3a", "#c8402e"


def _sheet(c, x0, y0, x1, y1, paper=PAPER):
    p = hexc(paper)
    c.rect(x0 + 0.03, y0 + 0.03, x1 + 0.03, y1 + 0.03, (0, 0, 0, 60))
    c.rect(x0, y0, x1, y1, p)
    c.rect(x0, y0, x1, y0 + 0.04, shade(p, 0.82))
    c.rect(x0, y1 - 0.04, x1, y1, shade(p, 0.82))


def parchment():
    """Three pale sheets stacked a little askew, the top one blank."""
    def draw(c):
        _sheet(c, 0.20, 0.22, 0.84, 0.82, "#d8c494")
        _sheet(c, 0.16, 0.18, 0.80, 0.78, "#e0cc9c")
        _sheet(c, 0.12, 0.14, 0.76, 0.74, "#efe2bc")
        for y in (0.30, 0.42, 0.54):  # faint ruled lines
            c.line([(0.20, y), (0.68, y)], shade(hexc("#efe2bc"), 0.9), 0.015)
    return draw


def treasure_map():
    """A torn map: a dotted trail over hills to a red X, rolled at one end."""
    ink, red = hexc(INK), hexc(RED)

    def draw(c):
        _sheet(c, 0.10, 0.16, 0.86, 0.82)
        c.rect(0.82, 0.14, 0.92, 0.84, shade(hexc(PAPER), 0.7))  # the roll
        c.rect(0.84, 0.14, 0.88, 0.84, shade(hexc(PAPER), 0.9))
        for x in (0.22, 0.34):
            c.poly([(x - 0.07, 0.62), (x, 0.50), (x + 0.07, 0.62)], hexc("#8a9a5a"))  # hills
        for i in range(4):  # the dotted trail to the X
            x, y = 0.24 + i * 0.11, 0.72 - i * 0.09
            c.rect(x, y, x + 0.06, y + 0.04, ink)
        c.line([(0.64, 0.30), (0.76, 0.42)], red, 0.04)
        c.line([(0.76, 0.30), (0.64, 0.42)], red, 0.04)
    return draw


def scouting_report():
    """A folded field note: a monster's lair sketched in, a red ring around it, a wax seal."""
    ink, red = hexc(INK), hexc(RED)

    def draw(c):
        _sheet(c, 0.14, 0.12, 0.84, 0.86, "#e8dcbc")
        c.line([(0.14, 0.49), (0.84, 0.49)], shade(hexc("#e8dcbc"), 0.8), 0.015)  # the fold
        c.poly([(0.30, 0.42), (0.38, 0.26), (0.46, 0.42)], ink)  # a cave mouth
        ring = [(0.38 + 0.16 * math.cos(a / 10 * 2 * math.pi), 0.34 + 0.12 * math.sin(a / 10 * 2 * math.pi)) for a in range(11)]
        c.line(ring, red, 0.04)  # ring of red around the lair
        for y in (0.58, 0.66, 0.74):  # notes
            c.line([(0.22, y), (0.62, y)], ink, 0.018)
        c.circle(0.70, 0.70, 0.07, hexc("#a8282a"))  # wax seal
        c.circle(0.70, 0.70, 0.035, hexc("#d04a3a"))
    return draw


def sea_chart():
    """A sea chart: blue water, a coast, depth soundings and a compass rose."""
    ink, red = hexc(INK), hexc(RED)

    def draw(c):
        _sheet(c, 0.10, 0.14, 0.88, 0.84, "#dfe6e0")
        c.rect(0.14, 0.20, 0.84, 0.78, hexc("#9cc4d4"))
        c.poly([(0.14, 0.20), (0.46, 0.20), (0.40, 0.34), (0.28, 0.40), (0.14, 0.46)], hexc("#c8b884"))  # the coast
        c.line([(0.46, 0.20), (0.40, 0.34), (0.28, 0.40), (0.14, 0.46)], ink, 0.02)
        for x, y in ((0.50, 0.46), (0.62, 0.36), (0.40, 0.60), (0.58, 0.66)):  # soundings
            c.circle(x, y, 0.014, hexc("#3a5a7a"))
        cx, cy = 0.72, 0.62
        c.poly([(cx, cy - 0.12), (cx + 0.03, cy), (cx, cy + 0.12), (cx - 0.03, cy)], ink)  # compass rose
        c.poly([(cx - 0.12, cy), (cx, cy - 0.03), (cx + 0.12, cy), (cx, cy + 0.03)], ink)
        c.poly([(cx, cy - 0.12), (cx + 0.03, cy), (cx - 0.03, cy)], red)
    return draw
