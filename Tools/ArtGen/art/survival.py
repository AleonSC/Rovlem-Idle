"""Hitpoints' Survival tree: one talent icon per effect (Talents/<effect>)"""

import math

from .core import hexc, shade

RED = "#c2483f"
GOLD = "#f3cd75"
CREAM = "#f4efe0"


def _heart(c, cx, cy, r, col):
    """A heart centred on (cx, cy), r about half its width."""
    c.circle(cx - r * 0.5, cy - r * 0.2, r * 0.52, col)
    c.circle(cx + r * 0.5, cy - r * 0.2, r * 0.52, col)
    c.poly([(cx - r * 0.98, cy - r * 0.05), (cx, cy + r * 0.95), (cx + r * 0.98, cy - r * 0.05), (cx, cy - r * 0.3)], col)


def _star(c, cx, cy, r_out, r_in, n, col, rot=-90):
    pts = []
    for i in range(n * 2):
        a = math.radians(rot + i * 180.0 / n)
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    c.poly(pts, col)


def talent_maxhp():
    """Thick Hide: a big heart with a gold plus."""
    def draw(c):
        red = hexc(RED)
        _heart(c, 0.46, 0.54, 0.40, red)
        c.poly([(0.46, 0.22), (0.84, 0.36), (0.46, 0.92)], shade(red, 0.8))
        c.circle(0.32, 0.40, 0.07, hexc("#ffd9d4"))
        c.rect(0.70, 0.06, 0.82, 0.40, hexc(GOLD))
        c.rect(0.59, 0.17, 0.93, 0.29, hexc(GOLD))
    return draw


def talent_toughness():
    """Hardy: a round iron shield with a rivet ring."""
    iron = hexc("#8c96a4")

    def draw(c):
        c.circle(0.50, 0.50, 0.44, shade(iron, 0.55))
        c.circle(0.50, 0.50, 0.38, iron)
        c.ellipse(0.50, 0.12, 0.88, 0.88, shade(iron, 0.82))
        for i in range(8):
            a = math.radians(i * 45)
            c.circle(0.50 + math.cos(a) * 0.29, 0.50 + math.sin(a) * 0.29, 0.035, hexc("#d8dee6"))
        c.circle(0.50, 0.50, 0.13, hexc("#b48a3e"))
        c.circle(0.47, 0.47, 0.06, hexc(GOLD))
    return draw


def talent_laststand():
    """Last Stand: a cracked heart held together with a gold band."""
    def draw(c):
        red = hexc("#9a2e2a")
        _heart(c, 0.50, 0.52, 0.42, red)
        c.poly([(0.50, 0.20), (0.88, 0.34), (0.50, 0.92)], shade(red, 0.8))
        c.line([(0.50, 0.24), (0.42, 0.42), (0.56, 0.54), (0.46, 0.74)], hexc("#2a1414"), 0.06)
        c.rect(0.10, 0.46, 0.90, 0.56, hexc("#d9ad55"))
        c.rect(0.10, 0.46, 0.90, 0.49, hexc(GOLD))
    return draw


def talent_foodheal():
    """Hearty Appetite: a roast drumstick with a green plus."""
    meat = hexc("#b0602e")

    def draw(c):
        c.line([(0.20, 0.82), (0.40, 0.62)], hexc(CREAM), 0.10)
        c.circle(0.16, 0.86, 0.07, hexc(CREAM))
        c.circle(0.24, 0.90, 0.06, hexc(CREAM))
        c.ellipse(0.30, 0.24, 0.76, 0.70, meat)
        c.ellipse(0.48, 0.36, 0.76, 0.70, shade(meat, 0.75))
        c.circle(0.44, 0.36, 0.07, shade(meat, 1.35))
        green = hexc("#79a85a")
        c.rect(0.70, 0.04, 0.82, 0.38, green)
        c.rect(0.59, 0.15, 0.93, 0.27, green)
    return draw


def talent_lighteater():
    """Light Eater: a loaf with a bite out, and a leaf: food that goes further."""
    bread = hexc("#d29a4e")

    def draw(c):
        c.ellipse(0.08, 0.34, 0.92, 0.86, shade(bread, 0.7))
        c.ellipse(0.10, 0.30, 0.90, 0.80, bread)
        for x in (0.30, 0.48, 0.66):
            c.line([(x, 0.40), (x + 0.08, 0.66)], shade(bread, 0.75), 0.04)
        c.circle(0.86, 0.44, 0.13, hexc("#000000", 0))  # transparent: a bite out of the loaf
        green = hexc("#79a85a")
        c.poly([(0.58, 0.06), (0.86, 0.10), (0.80, 0.30), (0.56, 0.26)], green)
        c.line([(0.56, 0.26), (0.84, 0.10)], shade(green, 0.7), 0.03)
    return draw


def talent_knockout():
    """Shake It Off: dizzy stars circling a gold ring."""
    def draw(c):
        c.ellipse(0.10, 0.40, 0.90, 0.74, hexc("#8a6a2c"))
        c.ellipse(0.18, 0.46, 0.82, 0.68, hexc("#000000", 0))  # hollow ring
        _star(c, 0.24, 0.42, 0.17, 0.07, 5, hexc(GOLD))
        _star(c, 0.72, 0.66, 0.15, 0.06, 5, hexc("#fff0c4"))
        _star(c, 0.56, 0.26, 0.12, 0.05, 5, hexc("#d9ad55"))
    return draw


def talent_autoeat():
    """Watchful: an open eye, gold iris."""
    def draw(c):
        c.poly([(0.04, 0.50), (0.28, 0.26), (0.72, 0.26), (0.96, 0.50), (0.72, 0.74), (0.28, 0.74)], hexc(CREAM))
        c.circle(0.50, 0.50, 0.20, hexc("#b48a3e"))
        c.circle(0.50, 0.50, 0.13, hexc(GOLD))
        c.circle(0.50, 0.50, 0.07, hexc("#1c1408"))
        c.circle(0.45, 0.45, 0.035, hexc("#ffffff"))
        c.line([(0.04, 0.50), (0.28, 0.26), (0.72, 0.26), (0.96, 0.50)], hexc("#5a4b3c"), 0.05)
    return draw


def talent_undying():
    """Undying: a phoenix feather, flame at its tip."""
    def draw(c):
        c.line([(0.22, 0.92), (0.70, 0.20)], hexc("#e6dcc4"), 0.04)
        c.poly([(0.70, 0.12), (0.88, 0.30), (0.56, 0.74), (0.30, 0.80), (0.38, 0.52)], hexc("#e8842e"))
        c.poly([(0.70, 0.12), (0.88, 0.30), (0.62, 0.56), (0.52, 0.40)], hexc(GOLD))
        c.poly([(0.38, 0.52), (0.30, 0.80), (0.20, 0.60)], hexc(RED))
        c.poly([(0.66, 0.02), (0.78, 0.14), (0.66, 0.22), (0.58, 0.12)], hexc("#fff0c4"))
    return draw


def talent_resteat():
    """Steady Breath: a steaming bowl of stew (eat between fights)."""
    def draw(c):
        steam = hexc(CREAM)
        c.line([(0.34, 0.40), (0.28, 0.28), (0.36, 0.16), (0.30, 0.04)], steam, 0.05)
        c.line([(0.54, 0.40), (0.48, 0.28), (0.56, 0.16), (0.50, 0.04)], steam, 0.05)
        c.line([(0.72, 0.40), (0.68, 0.30), (0.74, 0.20)], steam, 0.05)
        c.ellipse(0.10, 0.44, 0.90, 0.60, hexc("#8a4a24"))
        c.ellipse(0.16, 0.46, 0.84, 0.58, hexc("#b0602e"))
        c.circle(0.36, 0.51, 0.05, hexc("#e8842e"))
        c.circle(0.60, 0.50, 0.04, hexc("#79a85a"))
        c.poly([(0.10, 0.53), (0.90, 0.53), (0.78, 0.84), (0.22, 0.84)], hexc("#7a5a3a"))
        c.poly([(0.50, 0.53), (0.90, 0.53), (0.78, 0.84), (0.50, 0.84)], shade(hexc("#7a5a3a"), 0.8))
        c.rect(0.32, 0.84, 0.68, 0.92, hexc("#5a4b3c"))
        c.line([(0.14, 0.62), (0.86, 0.62)], hexc(GOLD), 0.04)
    return draw


SURVIVAL_ICONS = {
    "maxhp": talent_maxhp, "toughness": talent_toughness, "laststand": talent_laststand, "foodheal": talent_foodheal,
    "lighteater": talent_lighteater, "knockout": talent_knockout, "autoeat": talent_autoeat, "undying": talent_undying,
    "resteat": talent_resteat,
}
