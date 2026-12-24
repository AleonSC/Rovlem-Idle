"""Foraging"""

import math

from .core import hexc, shade
from .pets import _eye


FLAX_STEM, FLAX_FLOWER = "#7aa04a", "#7f9fe8"


def tea(liquid, garnish, body="#e8e0d0"):
    """A cup of tea on its saucer, steaming, a leaf on the rim (the Tea button; the teas themselves: item_icons/food.py)."""
    liquid, body, g = hexc(liquid), hexc(body), hexc(garnish)

    def draw(c):
        x0, x1, top, bot = 0.20, 0.76, 0.46, 0.82
        c.ellipse(0.08, 0.78, 0.92, 0.94, shade(body, 0.7))  # saucer
        c.ellipse(0.12, 0.76, 0.88, 0.88, body)
        c.ellipse(x1 - 0.06, top + 0.08, x1 + 0.16, bot - 0.10, shade(body, 0.7))  # handle on the right
        c.d.ellipse(c._box(x1 - 0.02, top + 0.14, x1 + 0.09, bot - 0.16), fill=(0, 0, 0, 0))
        c.poly([(x0, top), (x1, top), (x1 - 0.06, bot), (x0 + 0.06, bot)], body)
        c.poly([(x0, top), (x0 + 0.12, top), (x0 + 0.16, bot), (x0 + 0.06, bot)], shade(body, 1.15))
        c.ellipse(x0, top - 0.09, x1, top + 0.08, shade(body, 0.6))  # rim
        c.ellipse(x0 + 0.04, top - 0.06, x1 - 0.04, top + 0.06, liquid)
        c.ellipse(x0 + 0.10, top - 0.04, x0 + 0.26, top + 0.00, shade(liquid, 1.4))
        c.poly([(x1 - 0.14, top - 0.02), (x1 - 0.02, top - 0.14), (x1 + 0.02, top - 0.04)], g)
        c.line([(x1 - 0.12, top - 0.03), (x1 - 0.02, top - 0.11)], shade(g, 0.7), 0.02)
        for sx in (0.36, 0.54):  # steam
            c.line([(sx, top - 0.10), (sx - 0.04, top - 0.18), (sx + 0.02, top - 0.26), (sx - 0.02, top - 0.34)], (236, 236, 244, 200), 0.035)
    return draw


# Tea items (ContentDb.Teas): brewed by Cooking as brew_<id>.
TEAS = ["nettle_tea", "berry_tea", "mint_tea", "mushroom_brew", "sage_tea", "sunfruit_tea", "thyme_tea", "glowcap_brew",
        "lavender_tea", "starbloom_tonic", "moonleaf_tonic"]


def cliff_nests():
    """A rocky ledge with two big twig nests and feathers caught on the stone."""
    rock, twig = hexc("#6d6762"), hexc("#8a6237")

    def draw(c):
        c.ellipse(0.04, 0.84, 0.96, 0.96, (0, 0, 0, 70))
        c.poly([(0.04, 0.92), (0.10, 0.40), (0.30, 0.20), (0.62, 0.14), (0.86, 0.30), (0.96, 0.92)], rock)
        c.poly([(0.04, 0.92), (0.40, 0.80), (0.96, 0.86), (0.96, 0.92)], shade(rock, 0.65))
        c.poly([(0.10, 0.40), (0.30, 0.20), (0.62, 0.14), (0.50, 0.28), (0.24, 0.40)], shade(rock, 1.25))
        c.poly([(0.40, 0.46), (0.96, 0.40), (0.96, 0.50), (0.44, 0.54)], shade(rock, 0.75))  # upper ledge
        c.poly([(0.06, 0.72), (0.46, 0.68), (0.44, 0.76), (0.06, 0.80)], shade(rock, 0.75))  # lower ledge
        for x, y, s in ((0.68, 0.40, 1.15), (0.24, 0.68, 0.8)):
            c.ellipse(x - 0.17 * s, y - 0.06 * s, x + 0.17 * s, y + 0.08 * s, shade(twig, 0.7))
            c.ellipse(x - 0.16 * s, y - 0.08 * s, x + 0.16 * s, y + 0.04 * s, twig)
            c.ellipse(x - 0.10 * s, y - 0.06 * s, x + 0.10 * s, y, shade(twig, 0.5))
            c.ellipse(x - 0.06 * s, y - 0.10 * s, x + 0.02 * s, y - 0.01 * s, hexc("#bfe0e8"))
            c.ellipse(x + 0.01 * s, y - 0.09 * s, x + 0.08 * s, y - 0.01 * s, shade(hexc("#bfe0e8"), 0.85))
        c.poly([(0.80, 0.62), (0.90, 0.54), (0.88, 0.60)], hexc("#efe8da"))  # a feather caught on the rock
    return draw


def saplings(bark="#c8d0dc", leaf="#a8c8e0", sparkle="#f2f8ff"):
    """A thicket of thin young trees: pale silver trunks, small crowns, a sparkle."""
    bark, leaf = hexc(bark), hexc(leaf)

    def draw(c):
        c.ellipse(0.04, 0.84, 0.96, 0.96, (0, 0, 0, 70))
        c.ellipse(0.08, 0.84, 0.92, 0.94, hexc("#4a3a2a"))
        for i, (x, h) in enumerate(((0.22, 0.50), (0.40, 0.64), (0.58, 0.56), (0.76, 0.46))):
            top = 0.88 - h
            c.line([(x, 0.90), (x + 0.02, top + 0.10)], shade(bark, 0.7), 0.06)
            c.line([(x, 0.90), (x + 0.02, top + 0.10)], bark, 0.035)
            c.line([(x - 0.01, 0.78), (x + 0.01, 0.76)], hexc("#2a2622"), 0.015)  # bark marks
            c.circle(x + 0.02, top + 0.06, 0.12, shade(leaf, 0.7))
            c.circle(x + 0.01, top + 0.04, 0.10, leaf if i % 2 == 0 else shade(leaf, 1.1))
        for x, y in ((0.30, 0.24), (0.68, 0.30)):
            c.poly([(x, y - 0.06), (x + 0.02, y), (x, y + 0.06), (x - 0.02, y)], hexc(sparkle))
            c.poly([(x - 0.06, y), (x, y - 0.02), (x + 0.06, y), (x, y + 0.02)], hexc(sparkle))
    return draw


def _tuft(c, x, h, stem, flower=None, lean=0.0):
    """One stalk of a plant: a slanted line from the ground, an optional flower head."""
    top = (x + lean, 0.86 - h)
    c.line([(x, 0.88), (x + lean * 0.4, 0.86 - h * 0.5), top], stem, 0.035)
    if flower:
        c.circle(top[0], top[1], 0.045, flower)
        c.circle(top[0] - 0.012, top[1] - 0.012, 0.018, shade(flower, 1.4))


def flax_plants(rows=1, flowers=FLAX_FLOWER, stem=FLAX_STEM, soil="#5a4030", glow=None):
    """Flax: tall thin stalks with blue flowers. rows=2 is a field (a second, darker row behind). glow: a halo (Starbloom)."""
    stem = hexc(stem)

    def draw(c):
        c.ellipse(0.06, 0.82, 0.94, 0.96, (0, 0, 0, 70))
        if glow:
            g = hexc(glow)
            c.ellipse(0.02, 0.10, 0.98, 0.80, (g[0], g[1], g[2], 60))
        c.ellipse(0.10, 0.82, 0.90, 0.94, hexc(soil))  # soil
        for r in range(rows - 1, -1, -1):
            back = r == 1
            for i in range(7 if back else 6):
                x = 0.16 + i * (0.12 if back else 0.13) + (0.05 if back else 0)
                h = (0.48 if back else 0.58) + ((i * 37) % 5) * 0.04
                _tuft(c, x, h, shade(stem, 0.75 if back else 0.9 + (i % 2) * 0.2),
                      shade(hexc(flowers), 0.8 if back else 1.0), lean=((i % 3) - 1) * 0.04)
    return draw


def bush(berry, leaf="#4a7d34", feathers=False, flowers=None):
    """A round shrub. berry: fruit dots; feathers: a little nest and feathers caught in a hedge."""
    leaf = hexc(leaf)

    def draw(c):
        c.ellipse(0.06, 0.80, 0.94, 0.96, (0, 0, 0, 70))
        for x, y, r, f in ((0.30, 0.62, 0.24, 0.75), (0.70, 0.62, 0.24, 0.75), (0.50, 0.46, 0.30, 0.9), (0.30, 0.50, 0.20, 1.0),
                           (0.66, 0.44, 0.20, 1.05)):
            c.circle(x, y, r, shade(leaf, f))
        c.ellipse(0.12, 0.66, 0.88, 0.88, shade(leaf, 0.65))
        for x, y in ((0.36, 0.34), (0.58, 0.30), (0.26, 0.52), (0.74, 0.50)):
            c.circle(x, y, 0.04, shade(leaf, 1.35))  # highlights
        if berry:
            b = hexc(berry)
            for x, y in ((0.30, 0.48), (0.46, 0.60), (0.62, 0.40), (0.72, 0.62), (0.40, 0.36), (0.54, 0.72), (0.22, 0.66)):
                c.circle(x, y, 0.045, shade(b, 0.7))
                c.circle(x - 0.01, y - 0.01, 0.035, b)
        if feathers:
            nest = hexc("#8a6237")
            c.ellipse(0.38, 0.30, 0.66, 0.44, shade(nest, 0.7))
            c.ellipse(0.40, 0.28, 0.64, 0.38, nest)
            c.ellipse(0.46, 0.26, 0.52, 0.32, hexc("#bfe0e8"))
            for x, y, a in ((0.22, 0.58, 1), (0.76, 0.56, -1)):
                c.poly([(x, y), (x + 0.10 * a, y - 0.12), (x + 0.12 * a, y - 0.08)], hexc("#efe8da"))
                c.line([(x, y + 0.02), (x + 0.11 * a, y - 0.10)], hexc("#9c8f78"), 0.015)
    return draw


def mushroom_ring(cap="#9a5a32", moss="#4f7a3a", glow=None):
    """A ring of mushrooms on a mossy patch. glow: bright spots and a soft halo (Glowcap Hollow)."""
    moss, cap, stalk = hexc(moss), hexc(cap), hexc("#ece2c8")

    def draw(c):
        c.ellipse(0.04, 0.62, 0.96, 0.96, shade(moss, 0.7))
        c.ellipse(0.06, 0.62, 0.94, 0.92, moss)
        c.ellipse(0.24, 0.68, 0.76, 0.84, shade(moss, 1.2))
        if glow:
            g = hexc(glow)
            c.ellipse(0.04, 0.34, 0.96, 0.90, (g[0], g[1], g[2], 60))
        for x, y, s in ((0.20, 0.70, 0.8), (0.80, 0.72, 0.85), (0.36, 0.60, 0.7), (0.64, 0.60, 0.75), (0.50, 0.80, 1.15),
                        (0.28, 0.84, 0.9), (0.72, 0.86, 0.9)):
            w, h = 0.11 * s, 0.14 * s
            c.rect(x - w * 0.35, y - h, x + w * 0.35, y, stalk)
            c.ellipse(x - w, y - h * 1.7, x + w, y - h * 0.7, shade(cap, 0.75))
            c.ellipse(x - w, y - h * 1.8, x + w, y - h * 0.9, cap)
            c.circle(x - w * 0.4, y - h * 1.5, 0.018, hexc(glow) if glow else shade(cap, 1.6))
    return draw


def icon_forage():
    """Foraging: a woven basket with a leaf, berries and a flax flower."""
    wicker = hexc("#b0824a")

    def draw(c):
        c.line([(0.20, 0.50), (0.30, 0.18), (0.50, 0.10), (0.70, 0.18), (0.80, 0.50)], shade(wicker, 0.7), 0.05)  # handle
        c.poly([(0.30, 0.44), (0.40, 0.26), (0.56, 0.32)], hexc("#5f9a43"))  # leaf
        c.circle(0.56, 0.40, 0.07, hexc("#c2384a"))
        c.circle(0.68, 0.42, 0.06, hexc("#8a2f5a"))
        c.circle(0.44, 0.42, 0.05, hexc(FLAX_FLOWER))
        c.poly([(0.10, 0.46), (0.90, 0.46), (0.78, 0.90), (0.22, 0.90)], wicker)
        c.poly([(0.10, 0.46), (0.90, 0.46), (0.88, 0.54), (0.12, 0.54)], shade(wicker, 1.25))
        for k in range(3):
            y = 0.62 + k * 0.09
            c.line([(0.16 + k * 0.02, y), (0.84 - k * 0.02, y)], shade(wicker, 0.7), 0.02)
        for x in (0.34, 0.50, 0.66):
            c.line([(x, 0.56), (x, 0.88)], shade(wicker, 0.8), 0.015)
    return draw


def pet_hedgehog():
    spines, face = hexc("#6a5038"), hexc("#e0c49a")

    def draw(c):
        c.ellipse(0.24, 0.40, 0.94, 0.90, shade(spines, 0.7))
        for k in range(9):  # spikes
            a = math.radians(200 + k * 17)
            x, y = 0.60 + math.cos(a) * 0.36, 0.66 + math.sin(a) * 0.30
            c.poly([(x, y), (0.60 + math.cos(a - 0.15) * 0.26, 0.66 + math.sin(a - 0.15) * 0.22),
                    (0.60 + math.cos(a + 0.15) * 0.26, 0.66 + math.sin(a + 0.15) * 0.22)], spines)
        c.ellipse(0.30, 0.44, 0.90, 0.88, spines)
        for x, y in ((0.50, 0.54), (0.66, 0.50), (0.78, 0.62), (0.58, 0.68)):
            c.circle(x, y, 0.02, shade(spines, 1.6))
        c.ellipse(0.08, 0.52, 0.44, 0.86, face)  # face
        c.poly([(0.10, 0.70), (0.02, 0.74), (0.12, 0.78)], face)  # snout
        c.circle(0.03, 0.74, 0.025, (30, 20, 14, 255))
        c.circle(0.30, 0.54, 0.05, shade(face, 0.8))  # ear
        _eye(c, 0.22, 0.66, 0.03)
        c.circle(0.56, 0.36, 0.07, hexc("#c2384a"))  # a berry stuck on its spines
        c.circle(0.54, 0.34, 0.02, hexc("#f2a0a8"))
        for x in (0.30, 0.42, 0.70, 0.80):
            c.ellipse(x, 0.84, x + 0.08, 0.92, shade(face, 0.7))
    return draw
