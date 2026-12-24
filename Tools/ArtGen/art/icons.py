"""Skill / UI icons"""

import math

from .core import hexc, shade
from .basics import _sword


# ---- skill / UI icons

def _skill_tool_xf(pts):
    """Shared placement for the skill tool icons: scaled to 86% about the centre so blades keep off the edge."""
    return [(0.50 + 0.86 * (x - 0.55), 0.51 + 0.86 * (y - 0.50)) for x, y in pts]


def _skill_tool_handle(c, X):
    wood, dark, light = hexc("#7a5130"), hexc("#5a3b1f"), hexc("#a8774a")
    c.line(X([(0.18, 0.92), (0.64, 0.14)]), wood, 0.10)
    c.line(X([(0.20, 0.86), (0.60, 0.18)]), light, 0.03)
    c.poly(X([(0.15, 0.88), (0.25, 0.94), (0.21, 0.99), (0.11, 0.93)]), dark)  # pommel


def _axe_head(steel, dark, light):
    def draw(c):
        X = _skill_tool_xf
        _skill_tool_handle(c, X)
        c.poly(X([(0.46, 0.10), (0.70, 0.12), (0.94, 0.04), (0.98, 0.40), (0.86, 0.56), (0.80, 0.34), (0.62, 0.36), (0.44, 0.30)]), steel)
        c.poly(X([(0.80, 0.34), (0.86, 0.56), (0.98, 0.40), (0.90, 0.36)]), dark)  # beard
        c.line(X([(0.94, 0.06), (0.97, 0.40)]), light, 0.035)  # edge
        c.poly(X([(0.46, 0.10), (0.58, 0.10), (0.56, 0.34), (0.44, 0.30)]), dark)  # socket
    return draw


def _pickaxe_head(steel, dark, light):
    def draw(c):
        X = _skill_tool_xf
        _skill_tool_handle(c, X)
        # Curved head across the top of the handle: thick in the middle, tapering to points.
        c.poly(X([(0.14, 0.30), (0.30, 0.12), (0.52, 0.02), (0.74, 0.06), (0.96, 0.24), (1.00, 0.46),
                  (0.86, 0.32), (0.70, 0.22), (0.56, 0.22), (0.40, 0.26)]), steel)
        c.poly(X([(0.14, 0.30), (0.40, 0.26), (0.56, 0.22), (0.70, 0.22), (0.86, 0.32), (1.00, 0.46),
                  (0.84, 0.26), (0.68, 0.16), (0.52, 0.16), (0.34, 0.20)]), dark)  # underside
        c.line(X([(0.32, 0.12), (0.52, 0.04), (0.74, 0.08), (0.94, 0.25)]), light, 0.03)  # top edge
        c.poly(X([(0.52, 0.04), (0.66, 0.06), (0.66, 0.24), (0.54, 0.24)]), dark)  # socket
    return draw


def icon_axe():
    """Woodcutting: a slanted bearded axe. The shop's tool_axe tiers reuse this shape in their metal."""
    return _axe_head(hexc("#a9b0ba"), hexc("#6e757f"), hexc("#e6ebf0"))


def icon_pickaxe():
    """Mining: a slanted heavy pickaxe, same handle and placement as icon_axe."""
    return _pickaxe_head(hexc("#a9b0ba"), hexc("#6e757f"), hexc("#e6ebf0"))


def icon_fish():
    body = hexc("#4f97bd")
    # Drawn at 0.9 scale around the canvas centre so the tail's outline stays inside the 32px sprite.

    def P(x, y):
        return (0.5 + (x - 0.51) * 0.9, 0.5 + (y - 0.45) * 0.9)

    def draw(c):
        c.poly([P(0.70, 0.50), P(0.94, 0.30), P(0.90, 0.50), P(0.94, 0.72)], shade(body, 0.8))
        c.ellipse(*P(0.08, 0.30), *P(0.78, 0.72), body)
        c.ellipse(*P(0.12, 0.50), *P(0.74, 0.72), shade(body, 0.75))
        c.poly([P(0.36, 0.32), P(0.50, 0.18), P(0.58, 0.34)], shade(body, 0.8))
        c.circle(*P(0.24, 0.44), 0.036, (20, 14, 10, 255))
        c.circle(*P(0.40, 0.42), 0.045, shade(body, 1.4))
    return draw


def icon_anvil():
    """Smithing: a cross-peen hammer raised over a glowing bar on the anvil, sparks flying."""
    iron = hexc("#6f7680")
    wood, wood_dark, wood_light = hexc("#7a5130"), hexc("#5a3b1f"), hexc("#a8774a")
    steel, steel_dark, steel_light = hexc("#a9b0ba"), hexc("#6e757f"), hexc("#e6ebf0")

    def draw(c):
        c.poly([(0.10, 0.40), (0.80, 0.40), (0.92, 0.30), (0.92, 0.48), (0.70, 0.56), (0.30, 0.56), (0.10, 0.50)], iron)
        c.poly([(0.10, 0.40), (0.80, 0.40), (0.92, 0.30), (0.20, 0.30)], shade(iron, 1.3))
        c.rect(0.38, 0.56, 0.62, 0.74, shade(iron, 0.8))
        c.poly([(0.24, 0.88), (0.32, 0.74), (0.68, 0.74), (0.76, 0.88)], shade(iron, 0.7))
        c.rect(0.22, 0.34, 0.54, 0.40, hexc("#e8822f"))  # hot bar
        c.rect(0.26, 0.35, 0.50, 0.38, hexc("#f6d04a"))
        for x, y, r in ((0.22, 0.22, 0.025), (0.14, 0.30, 0.02), (0.30, 0.16, 0.02), (0.18, 0.14, 0.015)):
            c.rect(x - r, y - r, x + r, y + r, hexc("#f6d04a"))  # sparks

        # Hammer in a local frame: u runs up the handle from the grip, v across it.
        (gx, gy), a, n = (0.60, 0.86), math.radians(-60), 0.58
        ca, sa = math.cos(a), math.sin(a)

        def T(pts, k=1.0):  # k scales head shapes about the handle's end
            return [(gx + uu * ca - vv * sa, gy + uu * sa + vv * ca) for uu, vv in ((n + (u - n) * k, v * k) for u, v in pts)]

        c.line(T([(0, 0), (n, 0)]), wood, 0.085)
        c.line(T([(0.04, -0.02), (n - 0.04, -0.02)]), wood_light, 0.02)
        c.poly(T([(-0.02, -0.05), (0.06, -0.05), (0.06, 0.05), (-0.02, 0.05)]), wood_dark)  # grip wrap
        k = 1.45
        c.poly(T([(n - 0.08, -0.16), (n + 0.08, -0.16), (n + 0.08, 0.02), (n + 0.05, 0.20), (n - 0.05, 0.20), (n - 0.08, 0.02)], k), steel)
        c.poly(T([(n + 0.02, -0.16), (n + 0.08, -0.16), (n + 0.08, 0.02), (n + 0.05, 0.20), (n + 0.01, 0.20)], k), steel_dark)
        c.poly(T([(n - 0.09, -0.19), (n + 0.09, -0.19), (n + 0.09, -0.14), (n - 0.09, -0.14)], k), steel_light)  # face
        c.line(T([(n - 0.06, -0.12), (n - 0.04, 0.16)], k), steel_light, 0.02)
    return draw


def icon_pot():
    pot = hexc("#4a4642")

    def draw(c):
        for x, h in ((0.34, 0.22), (0.50, 0.30), (0.66, 0.22)):
            c.poly([(x - 0.08, 0.92), (x, 0.92 - h), (x + 0.08, 0.92)], hexc("#e8822f"))
            c.poly([(x - 0.04, 0.92), (x, 0.92 - h * 0.55), (x + 0.04, 0.92)], hexc("#f6d04a"))
        c.ellipse(0.14, 0.30, 0.86, 0.80, pot)
        c.ellipse(0.18, 0.56, 0.82, 0.80, shade(pot, 0.7))
        c.ellipse(0.16, 0.24, 0.84, 0.40, shade(pot, 1.3))
        c.ellipse(0.22, 0.26, 0.78, 0.38, hexc("#d9a26a"))  # stew
        c.circle(0.10, 0.36, 0.05, pot)
        c.circle(0.90, 0.36, 0.05, pot)
        for x, y in ((0.38, 0.16), (0.56, 0.10)):
            c.circle(x, y, 0.04, (230, 230, 230, 160))
    return draw


def icon_sword():
    def draw(c):
        _sword(c, (0.18, 0.84), (0.86, 0.14))
    return draw


def icon_mace():
    def draw(c):
        c.line([(0.22, 0.86), (0.56, 0.42)], hexc("#7a5130"), 0.07)
        c.circle(0.22, 0.86, 0.05, hexc("#c9a13a"))
        for a in range(0, 360, 45):
            r = math.radians(a)
            c.poly([(0.64 + math.cos(r) * 0.13, 0.32 + math.sin(r) * 0.13), (0.64 + math.cos(r + 0.3) * 0.24, 0.32 + math.sin(r + 0.3) * 0.24), (0.64 + math.cos(r + 0.6) * 0.13, 0.32 + math.sin(r + 0.6) * 0.13)], hexc("#7d848e"))
        c.circle(0.64, 0.32, 0.16, hexc("#8d949e"))
        c.circle(0.60, 0.28, 0.05, hexc("#d5dae0"))
    return draw


def icon_shield():
    wood, rim = hexc("#6489b3"), hexc("#c9a13a")

    def draw(c):
        c.poly([(0.14, 0.14), (0.86, 0.14), (0.84, 0.52), (0.50, 0.92), (0.16, 0.52)], rim)
        c.poly([(0.20, 0.20), (0.80, 0.20), (0.78, 0.50), (0.50, 0.84), (0.22, 0.50)], wood)
        c.poly([(0.50, 0.20), (0.80, 0.20), (0.78, 0.50), (0.50, 0.84)], shade(wood, 0.78))
        c.line([(0.50, 0.24), (0.50, 0.78)], rim, 0.05)
        c.line([(0.26, 0.40), (0.74, 0.40)], rim, 0.05)
    return draw


def icon_heart():
    red = hexc("#c9566b")

    def draw(c):
        c.circle(0.34, 0.38, 0.20, red)
        c.circle(0.66, 0.38, 0.20, red)
        c.poly([(0.15, 0.44), (0.50, 0.88), (0.85, 0.44), (0.50, 0.40)], red)
        c.poly([(0.50, 0.40), (0.85, 0.44), (0.50, 0.88)], shade(red, 0.78))
        c.circle(0.30, 0.32, 0.06, shade(red, 1.5))
    return draw


def icon_chest():
    wood, band = hexc("#8a5a32"), hexc("#c9a13a")

    def draw(c):
        c.rect(0.12, 0.44, 0.88, 0.86, wood)
        c.rect(0.12, 0.70, 0.88, 0.86, shade(wood, 0.75))
        c.poly([(0.12, 0.44), (0.16, 0.24), (0.50, 0.16), (0.84, 0.24), (0.88, 0.44)], shade(wood, 1.15))
        for x in (0.24, 0.76):
            c.rect(x - 0.04, 0.20, x + 0.04, 0.86, band)
        c.rect(0.12, 0.42, 0.88, 0.48, band)
        c.rect(0.44, 0.44, 0.56, 0.60, shade(band, 1.2))
        c.rect(0.48, 0.50, 0.52, 0.56, (20, 14, 10, 255))
    return draw


def icon_crossed_swords():
    def draw(c):
        _sword(c, (0.16, 0.86), (0.86, 0.16))
        _sword(c, (0.84, 0.86), (0.14, 0.16))
    return draw


def hint_arrow():
    """The hint arrow (Kit/SlotButton.SetHint): a fat arrow pointing right with a dark outline. Drawn near-white so
    USS tints it to the theme's gold."""
    def draw(c):
        pts = [(0.06, 0.38), (0.52, 0.38), (0.52, 0.16), (0.94, 0.50), (0.52, 0.84), (0.52, 0.62), (0.06, 0.62)]
        c.poly([(x + 0.03, y + 0.04) for x, y in pts], (0, 0, 0, 90))  # shadow
        c.poly(pts, (40, 30, 20, 255))  # outline
        inner = [(0.11, 0.43), (0.57, 0.43), (0.57, 0.27), (0.86, 0.50), (0.57, 0.73), (0.57, 0.57), (0.11, 0.57)]
        c.poly(inner, (255, 255, 255, 255))
        c.poly([(0.11, 0.43), (0.57, 0.43), (0.57, 0.27), (0.72, 0.39), (0.11, 0.49)], (255, 250, 235, 255))  # top shine
    return draw


def icon_bell():
    """Notifications (Settings tab, the first-launch question): a brass hand bell, its clapper showing under the lip,
    a shine down its left side and two ring marks either side."""
    brass = hexc("#d9a441")

    def draw(c):
        c.ellipse(0.22, 0.86, 0.78, 0.94, (0, 0, 0, 60))
        c.circle(0.50, 0.14, 0.06, shade(brass, 0.7))  # the loop on top
        c.poly([(0.38, 0.22), (0.62, 0.22), (0.70, 0.36), (0.74, 0.62), (0.84, 0.78), (0.16, 0.78), (0.26, 0.62), (0.30, 0.36)],
               shade(brass, 0.75))
        c.poly([(0.40, 0.24), (0.60, 0.24), (0.66, 0.36), (0.70, 0.62), (0.78, 0.74), (0.22, 0.74), (0.30, 0.62), (0.34, 0.36)], brass)
        c.poly([(0.38, 0.32), (0.44, 0.28), (0.40, 0.62), (0.32, 0.70), (0.34, 0.60)], shade(brass, 1.35))  # shine
        c.rect(0.14, 0.76, 0.86, 0.82, shade(brass, 0.6))  # the lip
        c.circle(0.50, 0.86, 0.07, shade(brass, 0.55))  # clapper
        for s in (-1, 1):  # ring marks
            x = 0.50 + s * 0.40
            c.line([(x, 0.30), (x + s * 0.06, 0.22)], (255, 240, 200, 230), 0.035)
            c.line([(x + s * 0.02, 0.44), (x + s * 0.09, 0.42)], (255, 240, 200, 230), 0.035)
    return draw


def icon_pack():
    """The button on Combat's scene that shows and hides the loadout bar: a leather pack, a bedroll strapped on top, a brass
    buckle on its flap. Drawn on the 32 px grid."""
    leather, flap, lit, strap = hexc("#86522e"), hexc("#a86e3e"), hexc("#c68e56"), hexc("#5c3620")
    cloth, cloth_dark, cloth_lit = hexc("#963a30"), hexc("#682422"), hexc("#be5842")
    brass, brass_dark, line = hexc("#e2b24a"), hexc("#966824"), hexc("#261610")

    def draw(c):
        def box(x0, y0, x1, y1, col):  # whole pixels, both ends included
            c.rect(x0 / 32, y0 / 32, (x1 + 1) / 32, (y1 + 1) / 32, col)

        def rounded(x0, y0, x1, y1, col):  # one pixel off each corner
            box(x0 + 1, y0, x1 - 1, y1, col)
            box(x0, y0 + 1, x1, y1 - 1, col)
        rounded(3, 18, 28, 26, strap)  # side pockets, either side of the body
        box(5, 17, 5, 27, line)
        box(26, 17, 26, 27, line)
        rounded(6, 4, 25, 9, cloth)  # the bedroll
        box(8, 5, 23, 5, cloth_lit)
        box(7, 9, 24, 9, cloth_dark)
        for x in (10, 20):
            box(x, 4, x + 1, 9, strap)
        rounded(6, 10, 25, 28, leather)
        box(7, 27, 24, 28, strap)
        rounded(6, 10, 25, 19, flap)  # lit from the top left
        box(8, 10, 22, 10, lit)
        box(7, 11, 7, 16, lit)
        box(8, 19, 23, 19, strap)
        box(7, 20, 24, 20, line)
        box(14, 14, 17, 25, strap)
        box(13, 18, 18, 23, brass_dark)  # the buckle
        box(13, 18, 17, 22, brass)
        box(15, 20, 16, 21, strap)
    return draw
