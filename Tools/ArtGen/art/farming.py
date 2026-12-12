"""Farming"""

from .core import hexc, shade
from .pets import _eye
from .thieving import bread


def soil_bed(c, soil="#5a3c26"):
    s = hexc(soil)
    c.ellipse(0.04, 0.70, 0.96, 0.98, (0, 0, 0, 70))
    c.poly([(0.08, 0.70), (0.92, 0.70), (0.96, 0.90), (0.04, 0.90)], shade(s, 0.7))
    c.poly([(0.10, 0.64), (0.90, 0.64), (0.94, 0.84), (0.06, 0.84)], s)
    for y in (0.70, 0.77):  # furrows
        c.line([(0.12, y), (0.88, y)], shade(s, 0.75), 0.025)
    c.rect(0.06, 0.84, 0.94, 0.90, hexc("#7a5a36"))  # timber edge
    c.line([(0.06, 0.85), (0.94, 0.85)], hexc("#a07a48"), 0.015)

def plot_empty():
    def draw(c):
        soil_bed(c)
        for x in (0.25, 0.5, 0.75):
            c.circle(x, 0.72, 0.025, hexc("#3a2616"))
    return draw

def plot_untilled():
    """An empty plot nothing is planted in (FarmScene, FarmField cards): dry, pale, cracked soil, grey timber, weeds."""
    s = hexc("#8a6a48")

    def draw(c):
        c.ellipse(0.04, 0.70, 0.96, 0.98, (0, 0, 0, 70))
        c.poly([(0.08, 0.70), (0.92, 0.70), (0.96, 0.90), (0.04, 0.90)], shade(s, 0.7))
        c.poly([(0.10, 0.64), (0.90, 0.64), (0.94, 0.84), (0.06, 0.84)], s)
        for pts in ([(0.22, 0.68), (0.30, 0.74), (0.28, 0.80)], [(0.60, 0.67), (0.66, 0.72), (0.74, 0.71)], [(0.44, 0.76), (0.52, 0.80)]):
            c.line(pts, shade(s, 0.65), 0.02)  # dry cracks
        c.rect(0.06, 0.84, 0.94, 0.90, hexc("#6a5e52"))  # weathered timber
        c.line([(0.06, 0.85), (0.94, 0.85)], hexc("#8a8072"), 0.015)
        g = hexc("#9ac85a")
        for x in (0.18, 0.80):  # weed tufts
            c.line([(x, 0.70), (x - 0.06, 0.54)], g, 0.04)
            c.line([(x, 0.70), (x + 0.01, 0.50)], shade(g, 1.2), 0.04)
            c.line([(x, 0.70), (x + 0.07, 0.56)], g, 0.04)
    return draw


def plot_sprout():
    leaf = hexc("#7cc04a")
    def draw(c):
        soil_bed(c)
        for x in (0.25, 0.5, 0.75):
            c.line([(x, 0.74), (x, 0.60)], shade(leaf, 0.8), 0.03)
            c.poly([(x, 0.62), (x - 0.10, 0.54), (x - 0.02, 0.66)], leaf)
            c.poly([(x, 0.60), (x + 0.10, 0.52), (x + 0.02, 0.64)], shade(leaf, 1.15))
    return draw

def plot_growing():
    leaf = hexc("#5f9a43")
    def draw(c):
        soil_bed(c)
        for x in (0.25, 0.5, 0.75):
            c.line([(x, 0.74), (x, 0.42)], shade(leaf, 0.7), 0.035)
            for dy, s in ((0.0, 1), (0.10, -1), (0.20, 1)):
                c.poly([(x, 0.50 + dy), (x + 0.13 * s, 0.40 + dy), (x + 0.03 * s, 0.56 + dy)], shade(leaf, 1.0 + dy))
    return draw

def plot_ripe(crop):
    """A bed with three ripe heads of the crop drawn by crop_head."""
    def draw(c):
        soil_bed(c)
        for x in (0.25, 0.5, 0.75):
            crop(c, x)
    return draw

def head_pumpkin(c, x):
    p = hexc("#e07a26")
    c.line([(x, 0.70), (x + 0.06, 0.48)], hexc("#4a7d34"), 0.03)
    c.ellipse(x - 0.13, 0.56, x + 0.13, 0.78, shade(p, 0.7))
    c.ellipse(x - 0.12, 0.55, x + 0.12, 0.75, p)
    c.line([(x, 0.56), (x, 0.74)], shade(p, 0.75), 0.02)
    c.circle(x - 0.05, 0.60, 0.025, shade(p, 1.4))
    c.rect(x - 0.015, 0.50, x + 0.015, 0.56, hexc("#6b4426"))

def head_wheat(c, x):
    g = hexc("#e0b24a")
    c.line([(x, 0.76), (x, 0.26)], shade(g, 0.75), 0.03)
    for i in range(5):
        y = 0.24 + i * 0.05
        c.ellipse(x - 0.06, y, x, y + 0.06, g)
        c.ellipse(x, y + 0.02, x + 0.06, y + 0.08, shade(g, 1.2))

def head_cabbage(c, x):
    g = hexc("#8cc05a")
    c.circle(x, 0.66, 0.13, shade(g, 0.65))
    c.circle(x, 0.64, 0.11, g)
    c.circle(x - 0.03, 0.61, 0.05, shade(g, 1.35))
    c.line([(x, 0.58), (x, 0.72)], shade(g, 0.75), 0.015)

def head_ember(c, x):
    c.line([(x, 0.76), (x, 0.40)], hexc("#3f6e2c"), 0.03)
    for dx, y in ((-0.06, 0.48), (0.06, 0.56)):
        c.poly([(x + dx - 0.035, y), (x + dx + 0.035, y), (x + dx, y + 0.16)], hexc("#d83a26"))
        c.circle(x + dx, y, 0.03, hexc("#ff9a3a"))
        c.rect(x + dx - 0.012, y - 0.05, x + dx + 0.012, y, hexc("#4a7d34"))

def head_starwheat(c, x):
    g = hexc("#f6e08a")
    c.line([(x, 0.76), (x, 0.22)], shade(g, 0.7), 0.03)
    for i in range(6):
        y = 0.20 + i * 0.05
        c.ellipse(x - 0.06, y, x, y + 0.06, g)
        c.ellipse(x, y + 0.02, x + 0.06, y + 0.08, shade(g, 1.3))
    c.poly([(x + 0.1, 0.12), (x + 0.12, 0.18), (x + 0.1, 0.24), (x + 0.08, 0.18)], hexc("#ffffff"))

def potato():
    s = hexc("#c49a5a")
    def draw(c):
        c.ellipse(0.16, 0.80, 0.84, 0.92, (0, 0, 0, 60))
        c.ellipse(0.14, 0.32, 0.86, 0.84, shade(s, 0.72))
        c.ellipse(0.14, 0.28, 0.84, 0.78, s)
        c.ellipse(0.26, 0.34, 0.54, 0.48, shade(s, 1.3))
        for x, y in ((0.40, 0.60), (0.64, 0.46), (0.68, 0.66)):
            c.circle(x, y, 0.025, shade(s, 0.55))
    return draw

def onion():
    s = hexc("#c8743a")
    def draw(c):
        c.ellipse(0.20, 0.82, 0.80, 0.94, (0, 0, 0, 60))
        c.poly([(0.44, 0.24), (0.50, 0.06), (0.56, 0.24)], hexc("#7cb04a"))
        c.circle(0.50, 0.56, 0.32, shade(s, 0.7))
        c.circle(0.49, 0.54, 0.30, s)
        c.poly([(0.40, 0.30), (0.50, 0.20), (0.60, 0.30)], s)
        for dx in (-0.14, 0.0, 0.14):
            c.line([(0.50 + dx * 0.3, 0.26), (0.50 + dx, 0.56), (0.50 + dx * 0.3, 0.84)], shade(s, 1.25), 0.015)
        c.line([(0.42, 0.86), (0.40, 0.94)], hexc("#e6dcc4"), 0.015)
        c.line([(0.56, 0.86), (0.60, 0.94)], hexc("#e6dcc4"), 0.015)
    return draw

def cabbage():
    g = hexc("#8cc05a")
    def draw(c):
        c.ellipse(0.14, 0.82, 0.86, 0.94, (0, 0, 0, 60))
        c.circle(0.50, 0.54, 0.36, shade(g, 0.6))
        c.circle(0.50, 0.52, 0.33, g)
        c.ellipse(0.26, 0.22, 0.74, 0.62, shade(g, 1.25))
        c.ellipse(0.34, 0.30, 0.62, 0.50, shade(g, 1.5))
        c.line([(0.50, 0.40), (0.50, 0.82)], shade(g, 0.7), 0.025)
        c.line([(0.50, 0.60), (0.30, 0.48)], shade(g, 0.7), 0.02)
        c.line([(0.50, 0.66), (0.72, 0.52)], shade(g, 0.7), 0.02)
    return draw

def wheat():
    g = hexc("#e0b24a")
    def draw(c):
        for i, dx in enumerate((-0.14, -0.05, 0.05, 0.14)):
            top = (0.50 + dx * 1.8, 0.14 + (i % 2) * 0.04)
            c.line([(0.50 + dx * 0.4, 0.92), top], shade(g, 0.7), 0.03)
            for k in range(4):
                y = top[1] + k * 0.06
                c.ellipse(top[0] - 0.05, y, top[0] + 0.01, y + 0.06, g)
                c.ellipse(top[0] - 0.01, y + 0.02, top[0] + 0.05, y + 0.08, shade(g, 1.2))
        c.rect(0.38, 0.64, 0.62, 0.71, hexc("#8a6237"))
    return draw

def pumpkin():
    p = hexc("#e07a26")
    def draw(c):
        c.ellipse(0.10, 0.82, 0.90, 0.94, (0, 0, 0, 60))
        c.ellipse(0.10, 0.30, 0.90, 0.88, shade(p, 0.65))
        c.ellipse(0.10, 0.28, 0.90, 0.84, p)
        c.ellipse(0.30, 0.28, 0.70, 0.84, shade(p, 1.12))
        c.line([(0.30, 0.32), (0.28, 0.80)], shade(p, 0.72), 0.02)
        c.line([(0.70, 0.32), (0.72, 0.80)], shade(p, 0.72), 0.02)
        c.ellipse(0.38, 0.34, 0.50, 0.46, shade(p, 1.45))
        c.rect(0.46, 0.14, 0.56, 0.32, hexc("#6b4426"))
        c.poly([(0.56, 0.20), (0.80, 0.10), (0.70, 0.26)], hexc("#4a7d34"))
    return draw

def moonmelon():
    s = hexc("#6a8ad0")
    def draw(c):
        c.ellipse(0.10, 0.82, 0.90, 0.94, (0, 0, 0, 60))
        c.ellipse(0.10, 0.24, 0.90, 0.88, shade(s, 0.65))
        c.ellipse(0.10, 0.22, 0.90, 0.84, s)
        for x in (0.30, 0.50, 0.70):
            c.line([(x, 0.26), (x + 0.02, 0.82)], shade(s, 1.35), 0.03)
        c.ellipse(0.24, 0.30, 0.40, 0.42, hexc("#eef2ff"))
        c.circle(0.68, 0.36, 0.025, hexc("#fff6c8"))
    return draw

def emberpepper():
    r = hexc("#d83a26")
    def draw(c):
        c.ellipse(0.20, 0.84, 0.80, 0.94, (0, 0, 0, 60))
        c.poly([(0.30, 0.28), (0.66, 0.28), (0.74, 0.46), (0.40, 0.90), (0.30, 0.60)], shade(r, 0.7))
        c.poly([(0.32, 0.28), (0.64, 0.28), (0.70, 0.44), (0.42, 0.84), (0.32, 0.58)], r)
        c.poly([(0.40, 0.32), (0.52, 0.32), (0.42, 0.62)], hexc("#ff9a3a"))
        c.rect(0.44, 0.16, 0.52, 0.28, hexc("#4a7d34"))
        c.poly([(0.30, 0.28), (0.66, 0.28), (0.48, 0.22)], hexc("#5f9a43"))
    return draw

def starwheat():
    base = wheat()
    def draw(c):
        base(c)
        for x, y in ((0.20, 0.16), (0.82, 0.24), (0.66, 0.06)):
            c.poly([(x, y - 0.06), (x + 0.02, y), (x, y + 0.06), (x - 0.02, y)], hexc("#fff6c8"))
            c.poly([(x - 0.06, y), (x, y - 0.02), (x + 0.06, y), (x, y + 0.02)], hexc("#fff6c8"))
    return draw

class _Inset:
    """Draws onto part of a canvas: (x, y) in 0..1 lands at (ox + x * k, oy + y * k)."""

    def __init__(self, c, ox, oy, k):
        self.c, self.ox, self.oy, self.k = c, ox, oy, k

    def _x(self, x):
        return self.ox + x * self.k

    def _y(self, y):
        return self.oy + y * self.k

    def ellipse(self, x0, y0, x1, y1, col):
        self.c.ellipse(self._x(x0), self._y(y0), self._x(x1), self._y(y1), col)

    def circle(self, cx, cy, r, col):
        self.c.circle(self._x(cx), self._y(cy), r * self.k, col)

    def rect(self, x0, y0, x1, y1, col):
        self.c.rect(self._x(x0), self._y(y0), self._x(x1), self._y(y1), col)

    def poly(self, pts, col):
        self.c.poly([(self._x(x), self._y(y)) for x, y in pts], col)

    def line(self, pts, col, w):
        self.c.line([(self._x(x), self._y(y)) for x, y in pts], col, w * self.k)


def seed_pouch(crop_draw, seed):
    """A Farming seed (ContentDb.Farming): a tied cloth pouch with its crop on the front and seeds spilling out."""
    cloth, sd = hexc("#c8b088"), hexc(seed)

    def draw(c):
        c.ellipse(0.06, 0.84, 0.94, 0.96, (0, 0, 0, 60))
        c.poly([(0.36, 0.26), (0.64, 0.26), (0.88, 0.54), (0.84, 0.90), (0.16, 0.90), (0.12, 0.54)], shade(cloth, 0.7))
        c.poly([(0.37, 0.26), (0.63, 0.26), (0.85, 0.53), (0.81, 0.86), (0.19, 0.86), (0.15, 0.53)], cloth)
        c.poly([(0.32, 0.08), (0.42, 0.18), (0.50, 0.06), (0.58, 0.18), (0.68, 0.08), (0.62, 0.28), (0.38, 0.28)], shade(cloth, 0.9))
        c.line([(0.34, 0.27), (0.66, 0.27)], hexc("#7a5130"), 0.05)  # string
        crop_draw(_Inset(c, 0.22, 0.32, 0.56))  # the crop, on the front
        for x, y in ((0.86, 0.90), (0.94, 0.86), (0.08, 0.90)):  # spilled seeds
            c.ellipse(x - 0.05, y - 0.035, x + 0.05, y + 0.035, shade(sd, 0.65))
            c.ellipse(x - 0.045, y - 0.04, x + 0.035, y + 0.02, sd)
    return draw


# Farming seeds (ContentDb.Farming): seed id -> (the crop drawn on the pouch, seed colour).
SEEDS = {
    "potato_seed": (potato, "#a07a44"), "onion_seed": (onion, "#3a3028"), "cabbage_seed": (cabbage, "#6b4426"),
    "wheat_seed": (wheat, "#d8b46a"), "pumpkin_seed": (pumpkin, "#f0e6c8"), "moonmelon_seed": (moonmelon, "#8fd0f0"),
    "emberpepper_seed": (emberpepper, "#ff9a3a"), "starwheat_seed": (starwheat, "#fff6c8"),
}


def icon_watering_can():
    m = hexc("#6f8a9a")
    def draw(c):
        c.line([(0.70, 0.52), (0.92, 0.26)], shade(m, 0.8), 0.06)  # spout
        c.ellipse(0.86, 0.18, 0.98, 0.30, shade(m, 1.2))
        c.rect(0.16, 0.38, 0.72, 0.86, shade(m, 0.7))
        c.rect(0.16, 0.36, 0.68, 0.82, m)
        c.rect(0.22, 0.42, 0.32, 0.76, shade(m, 1.35))
        c.line([(0.24, 0.36), (0.30, 0.16), (0.56, 0.16), (0.62, 0.36)], shade(m, 0.6), 0.05)
        for x, y in ((0.94, 0.40), (0.98, 0.50), (0.90, 0.52)):
            c.circle(x, y, 0.025, hexc("#8fd0f0"))
    return draw


def head_potato(c, x):
    leaf = hexc("#5f9a43")
    c.line([(x, 0.74), (x, 0.50)], shade(leaf, 0.7), 0.03)
    for dx, y in ((-0.08, 0.50), (0.08, 0.46), (0.0, 0.40)):
        c.ellipse(x + dx - 0.06, y - 0.04, x + dx + 0.06, y + 0.04, leaf)
    for dx in (-0.08, 0.07):
        c.ellipse(x + dx - 0.05, 0.66, x + dx + 0.05, 0.74, hexc("#c49a5a"))


def head_onion(c, x):
    c.ellipse(x - 0.08, 0.60, x + 0.08, 0.74, hexc("#c8743a"))
    c.ellipse(x - 0.05, 0.61, x + 0.01, 0.67, hexc("#e09a5a"))
    for dx in (-0.04, 0.0, 0.04):
        c.line([(x, 0.62), (x + dx * 2.5, 0.30)], hexc("#7cb04a"), 0.025)


def head_moonmelon(c, x):
    s = hexc("#6a8ad0")
    c.line([(x - 0.12, 0.74), (x + 0.12, 0.66)], hexc("#4a7d34"), 0.025)
    c.ellipse(x - 0.12, 0.54, x + 0.12, 0.76, shade(s, 0.7))
    c.ellipse(x - 0.11, 0.53, x + 0.11, 0.73, s)
    c.line([(x, 0.54), (x, 0.72)], shade(s, 1.35), 0.02)
    c.circle(x - 0.05, 0.58, 0.025, hexc("#eef2ff"))


def plot_crop(head, stage):
    """A farming plot (ContentDb.Farming): stage 0 bare soil, 1 sprouts, 2 leafy, 3 ripe with the crop's heads."""
    if stage == 0:
        return plot_empty()
    if stage == 1:
        return plot_sprout()
    if stage == 2:
        return plot_growing()
    return plot_ripe(head)


# Farming plots (ContentDb.Farming): node id -> the ripe crop's head drawn three times on the bed.
FARM_PLOTS = {
    "potato_patch": head_potato, "onion_patch": head_onion, "cabbage_patch": head_cabbage, "wheat_field": head_wheat,
    "pumpkin_patch": head_pumpkin, "moonmelon_patch": head_moonmelon, "emberpepper_patch": head_ember,
    "starwheat_field": head_starwheat,
}


def tool_hoe(metal):
    """A flat blade on a long wooden handle (the Farming shop tools)."""
    m = hexc(metal)

    def draw(c):
        c.line([(0.16, 0.92), (0.70, 0.22)], hexc("#7a5130"), 0.08)
        c.line([(0.18, 0.88), (0.68, 0.24)], shade(hexc("#7a5130"), 1.3), 0.02)
        c.poly([(0.62, 0.20), (0.90, 0.28), (0.86, 0.46), (0.66, 0.30)], shade(m, 0.7))
        c.poly([(0.64, 0.20), (0.88, 0.27), (0.85, 0.42), (0.67, 0.28)], m)
        c.line([(0.86, 0.29), (0.84, 0.42)], shade(m, 1.5), 0.02)
        c.circle(0.66, 0.24, 0.04, shade(m, 0.6))
    return draw


def pet_rabbit():
    fur, belly = hexc("#c8a888"), hexc("#f0e4d4")

    def draw(c):
        c.ellipse(0.30, 0.50, 0.86, 0.90, shade(fur, 0.75))
        c.ellipse(0.32, 0.48, 0.84, 0.86, fur)
        c.circle(0.86, 0.70, 0.07, belly)  # tail
        c.ellipse(0.10, 0.40, 0.46, 0.74, fur)  # head
        for x0 in (0.18, 0.30):  # ears
            c.ellipse(x0, 0.06, x0 + 0.10, 0.46, shade(fur, 0.85))
            c.ellipse(x0 + 0.03, 0.10, x0 + 0.07, 0.40, hexc("#e8a0a8"))
        c.ellipse(0.36, 0.66, 0.58, 0.86, belly)
        _eye(c, 0.22, 0.54, 0.035)
        c.circle(0.10, 0.62, 0.025, hexc("#d07080"))
        c.poly([(0.44, 0.88), (0.62, 0.70), (0.66, 0.78), (0.50, 0.92)], hexc("#8cc05a"))  # a cabbage leaf
    return draw


def baked_potato():
    s = hexc("#a87a48")

    def draw(c):
        c.ellipse(0.10, 0.80, 0.90, 0.94, (0, 0, 0, 70))
        c.ellipse(0.10, 0.38, 0.90, 0.86, shade(s, 0.7))
        c.ellipse(0.10, 0.36, 0.90, 0.82, s)
        c.poly([(0.30, 0.46), (0.70, 0.46), (0.62, 0.62), (0.38, 0.62)], hexc("#f4e2a8"))
        c.rect(0.44, 0.40, 0.58, 0.50, hexc("#ffe46a"))
        c.rect(0.46, 0.40, 0.52, 0.44, hexc("#fff4b0"))
        for x in (0.40, 0.60):
            c.line([(x, 0.30), (x + 0.04, 0.20), (x, 0.10)], (236, 236, 236, 150), 0.03)
    return draw


def soup(broth, bits, wood="#8a5a32"):
    """A wooden bowl of soup: broth colour and (x, y, r, colour) chunks."""
    wood, broth = hexc(wood), hexc(broth)

    def draw(c):
        c.ellipse(0.10, 0.84, 0.90, 0.96, (0, 0, 0, 70))
        c.poly([(0.08, 0.50), (0.92, 0.50), (0.78, 0.86), (0.22, 0.86)], wood)
        c.poly([(0.14, 0.64), (0.86, 0.64), (0.80, 0.80), (0.20, 0.80)], shade(wood, 0.8))
        c.ellipse(0.08, 0.42, 0.92, 0.58, shade(wood, 1.2))
        c.ellipse(0.13, 0.44, 0.87, 0.56, broth)
        for x, y, r, col in bits:
            c.circle(x, y, r, hexc(col))
        for x in (0.36, 0.56):
            c.line([(x, 0.36), (x + 0.04, 0.26), (x, 0.16)], (236, 236, 236, 150), 0.03)
    return draw


def pumpkin_pie():
    crust, fill = hexc("#d8a050"), hexc("#e07a26")

    def draw(c):
        c.ellipse(0.04, 0.70, 0.96, 0.92, (0, 0, 0, 70))
        c.poly([(0.08, 0.52), (0.92, 0.52), (0.84, 0.82), (0.16, 0.82)], shade(crust, 0.75))
        c.ellipse(0.06, 0.40, 0.94, 0.64, crust)
        c.ellipse(0.14, 0.43, 0.86, 0.61, fill)
        c.ellipse(0.24, 0.45, 0.50, 0.53, shade(fill, 1.3))
        for x in (0.14, 0.30, 0.50, 0.70, 0.86):
            c.circle(x, 0.52, 0.04, shade(crust, 1.15))
        c.ellipse(0.42, 0.44, 0.58, 0.52, hexc("#f8f0e0"))  # cream
    return draw


def starbread():
    base = bread()

    def draw(c):
        base(c)
        for x, y in ((0.30, 0.46), (0.62, 0.40), (0.48, 0.60)):
            c.circle(x, y, 0.025, hexc("#fff6c8"))
        for x, y in ((0.14, 0.18), (0.84, 0.22)):
            c.poly([(x, y - 0.06), (x + 0.02, y), (x, y + 0.06), (x - 0.02, y)], hexc("#fff6c8"))
            c.poly([(x - 0.06, y), (x, y - 0.02), (x + 0.06, y), (x, y + 0.02)], hexc("#fff6c8"))
    return draw


def wheelbarrow():
    """Farming's rank workplace: a wooden barrow heaped with crops."""
    wood, dark, iron = hexc("#a8784a"), hexc("#6b4426"), hexc("#5a5e66")

    def draw(c):
        c.ellipse(0.08, 0.84, 0.92, 0.96, (0, 0, 0, 70))
        c.line([(0.60, 0.56), (0.96, 0.70)], dark, 0.05)  # handles
        c.line([(0.70, 0.70), (0.72, 0.88)], dark, 0.04)  # leg
        for x, y, col in ((0.26, 0.40, "#e07a26"), (0.42, 0.34, "#8cc05a"), (0.56, 0.40, "#c49a5a"), (0.36, 0.44, "#c8743a")):
            c.circle(x, y, 0.09, hexc(col))
        c.poly([(0.08, 0.44), (0.70, 0.44), (0.62, 0.70), (0.20, 0.70)], wood)
        c.rect(0.08, 0.44, 0.70, 0.50, shade(wood, 1.25))
        c.line([(0.30, 0.50), (0.28, 0.68)], dark, 0.02)
        c.line([(0.48, 0.50), (0.48, 0.68)], dark, 0.02)
        c.circle(0.24, 0.80, 0.11, iron)
        c.circle(0.24, 0.80, 0.05, shade(iron, 1.5))
    return draw


# Skill gloves (ContentDb.SkillGloves): glove colour, emblem disc colour, emblem.
SKILL_GLOVES = {
    "woodcutting": ("#a83a32", "#8ac05a", "leaf"), "mining": ("#8a6a4a", "#7ab0e8", "gem"),
    "fishing": ("#3f6a8a", "#e0b84a", "fish"), "foraging": ("#6a8a3a", "#e8a0c0", "flower"),
    "thieving": ("#3a3448", "#9a72c4", "mask"), "sailing": ("#2f5a8a", "#e8e4dc", "anchor"),
    "smithing": ("#5a4a3e", "#d0663c", "hammer"), "cooking": ("#ece8dc", "#e08a3a", "flame"),
    "crafting": ("#5fb0a0", "#f0d870", "star"), "fletching": ("#5a7a4a", "#e8dcc0", "feather"),
    "inscription": ("#6f86d6", "#e6dcc4", "quill"), "farming": ("#8db84a", "#c49a5a", "sprout"),
    "cartography": ("#6a5a3e", "#8a9bb0", "compass"),
}

# Wish orbs (ContentDb, GameContent.WishOrbList): red glass with 1-7 bright star pips; the 7th's centre pip is a lemon.
_WISH_PIPS = {
    1: [(0, 0)],
    2: [(-3, -2), (3, 2)],
    3: [(0, -4), (-4, 3), (4, 3)],
    4: [(-3, -3), (3, -3), (-3, 3), (3, 3)],
    5: [(0, 0), (-4, -4), (4, -4), (-4, 4), (4, 4)],
    6: [(-3, -5), (3, -5), (-5, 0), (5, 0), (-3, 5), (3, 5)],
    7: [(0, 0), (-3, -6), (3, -6), (-6, 0), (6, 0), (-3, 6), (3, 6)],
}


def wish_orb(stars, glass="#d22a1a", pip="#ffc21a", glint="#fff4b0"):
    g, pip, glint = hexc(glass), hexc(pip), hexc(glint)
    u = 1 / 32

    def draw(c):
        c.circle(0.5, 0.53, 0.40, shade(g, 0.72))
        c.circle(0.48, 0.50, 0.37, g)
        c.circle(0.44, 0.45, 0.27, shade(g, 1.25))
        for i, (dx, dy) in enumerate(_WISH_PIPS[stars]):
            px, py = (15 + dx) * u, (16 + dy) * u
            if stars == 7 and i == 0:
                lemon = hexc("#ffe94a")
                c.rect(14 * u, 15 * u, 18 * u, 18 * u, lemon)
                c.rect(13 * u, 16 * u, 19 * u, 17 * u, lemon)
                c.rect(16 * u, 14 * u, 17 * u, 15 * u, hexc("#3f9a3a"))
                continue
            c.rect(px - u, py, px + 2 * u, py + u, pip)   # plus-shaped pip, bright centre
            c.rect(px, py - u, px + u, py + 2 * u, pip)
            c.rect(px, py, px + u, py + u, glint)
        c.ellipse(0.28, 0.24, 0.40, 0.32, hexc("#fff6d8"))
    return draw
