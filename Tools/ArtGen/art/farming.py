"""Farming"""

from .core import hexc, shade
from .pets import _eye
from .thieving import bread


def compost():
    """Farming's compost (from the bin): a steaming heap of dark soil flecked with green and char."""
    def draw(c):
        soil = hexc("#4a3424")
        c.ellipse(0.14, 0.80, 0.86, 0.94, (0, 0, 0, 70))
        c.poly([(0.14, 0.86), (0.30, 0.50), (0.50, 0.40), (0.70, 0.50), (0.86, 0.86)], shade(soil, 0.8))
        c.poly([(0.20, 0.82), (0.34, 0.52), (0.50, 0.44), (0.66, 0.52), (0.80, 0.82)], soil)
        for x, y, col in ((0.36, 0.62, "#7a9a3a"), (0.58, 0.58, "#a89a4a"), (0.48, 0.72, "#7a9a3a"), (0.66, 0.72, "#2a2420"), (0.30, 0.76, "#2a2420")):
            c.circle(x, y, 0.04, hexc(col))
        c.line([(0.44, 0.36), (0.40, 0.26), (0.46, 0.16)], (170, 170, 170, 130), 0.04)  # steam
        c.line([(0.58, 0.38), (0.62, 0.28)], (170, 170, 170, 110), 0.03)
    return draw


def icon_compost_bin():
    """The compost bin (the Farming field's compost strip): a slatted wooden crate heaped with steaming compost."""
    def draw(c):
        wood = hexc("#8a5a34")
        c.ellipse(0.06, 0.86, 0.94, 0.98, (0, 0, 0, 70))
        c.rect(0.10, 0.40, 0.90, 0.92, shade(wood, 0.6))
        c.ellipse(0.16, 0.30, 0.84, 0.52, hexc("#4a3424"))
        c.circle(0.38, 0.38, 0.05, hexc("#7a9a3a"))
        c.circle(0.60, 0.40, 0.04, hexc("#2a2420"))
        for y in (0.46, 0.62, 0.78):
            c.rect(0.10, y, 0.90, y + 0.12, wood)
            c.rect(0.10, y + 0.10, 0.90, y + 0.12, shade(wood, 0.7))
        for x in (0.10, 0.82):
            c.rect(x, 0.40, x + 0.08, 0.94, shade(wood, 0.8))
        c.line([(0.44, 0.30), (0.40, 0.18), (0.46, 0.06)], (170, 170, 170, 130), 0.04)  # steam
    return draw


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


def head_char(c, x):
    """The Charcoal Patch's crop (Burning.PatchId): a blackened stalk topped with a charred lump, an ember and smoke."""
    char, ember = hexc("#2a2420"), hexc("#e0782a")
    c.line([(x, 0.76), (x + 0.02, 0.52)], hexc("#3a3430"), 0.035)
    c.poly([(x, 0.62), (x - 0.10, 0.54), (x - 0.02, 0.66)], hexc("#4a4038"))
    c.ellipse(x - 0.08, 0.40, x + 0.10, 0.54, char)
    c.circle(x + 0.02, 0.47, 0.018, ember)
    c.line([(x + 0.01, 0.40), (x - 0.03, 0.32), (x + 0.02, 0.24)], (160, 160, 160, 140), 0.03)


def smoke_ring():
    """The Smoke Ring (Burning.RingId): a sooty iron band set with a glowing ember, a ring of smoke rising off it."""
    band, char, ember = hexc("#5a524c"), hexc("#2a2420"), hexc("#e0782a")

    def draw(c):
        c.ellipse(0.14, 0.82, 0.86, 0.94, (0, 0, 0, 70))
        c.ellipse(0.20, 0.44, 0.80, 0.88, shade(band, 0.6))
        c.ellipse(0.24, 0.48, 0.76, 0.84, band)
        c.ellipse(0.33, 0.57, 0.67, 0.77, shade(band, 0.35))  # the hole, in shadow
        c.line([(0.30, 0.56), (0.40, 0.50)], shade(band, 1.5), 0.02)  # a glint
        c.ellipse(0.40, 0.36, 0.60, 0.52, char)  # the charred stone
        c.circle(0.50, 0.44, 0.045, ember)
        c.circle(0.49, 0.43, 0.018, hexc("#ffc060"))
        smoke = (175, 175, 175, 170)
        c.line([(0.38, 0.20), (0.44, 0.12), (0.56, 0.12), (0.62, 0.20), (0.56, 0.28), (0.44, 0.28), (0.38, 0.20)], smoke, 0.035)
    return draw


# Farming plots (ContentDb.Farming): node id -> the ripe crop's head drawn three times on the bed.
FARM_PLOTS = {
    "potato_patch": head_potato, "onion_patch": head_onion, "cabbage_patch": head_cabbage, "wheat_field": head_wheat,
    "pumpkin_patch": head_pumpkin, "moonmelon_patch": head_moonmelon, "emberpepper_patch": head_ember,
    "starwheat_field": head_starwheat, "charcoal_patch": head_char,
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


def truffle_pie():
    """A golden pie with a dark truffle filling showing through slits, a truffle on top."""
    crust, fill, truf = hexc("#d8a050"), hexc("#4a3428"), hexc("#2e2420")

    def draw(c):
        c.ellipse(0.04, 0.70, 0.96, 0.92, (0, 0, 0, 70))
        c.poly([(0.08, 0.52), (0.92, 0.52), (0.84, 0.82), (0.16, 0.82)], shade(crust, 0.75))
        c.ellipse(0.06, 0.40, 0.94, 0.64, crust)
        c.ellipse(0.14, 0.43, 0.86, 0.61, shade(crust, 1.12))
        for x in (0.30, 0.50, 0.70):
            c.line([(x - 0.06, 0.48), (x + 0.04, 0.56)], fill, 0.035)  # slits
        for x in (0.14, 0.30, 0.50, 0.70, 0.86):
            c.circle(x, 0.52, 0.04, shade(crust, 1.15))
        c.circle(0.50, 0.40, 0.09, truf)  # the truffle on top
        c.circle(0.46, 0.36, 0.025, shade(truf, 1.6))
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


def omelette():
    """A folded omelette on a plate, flecks of onion."""
    plate, egg = hexc("#e8e4da"), hexc("#f2c94a")

    def draw(c):
        c.ellipse(0.04, 0.70, 0.96, 0.92, (0, 0, 0, 70))
        c.ellipse(0.04, 0.50, 0.96, 0.86, shade(plate, 0.8))
        c.ellipse(0.06, 0.48, 0.94, 0.82, plate)
        c.poly([(0.16, 0.66), (0.30, 0.44), (0.62, 0.38), (0.84, 0.52), (0.80, 0.68), (0.30, 0.74)], shade(egg, 0.8))
        c.poly([(0.20, 0.62), (0.32, 0.44), (0.62, 0.40), (0.80, 0.52), (0.70, 0.60), (0.32, 0.66)], egg)
        c.ellipse(0.34, 0.44, 0.56, 0.52, shade(egg, 1.2))
        for x, y in ((0.40, 0.56), (0.56, 0.50), (0.66, 0.56)):
            c.circle(x, y, 0.025, hexc("#8cc05a"))
    return draw


def custard():
    """Pale yellow custard set in a clay dish, a browned top."""
    clay, cream = hexc("#b0663a"), hexc("#f4dc8a")

    def draw(c):
        c.ellipse(0.08, 0.80, 0.92, 0.94, (0, 0, 0, 70))
        c.poly([(0.10, 0.52), (0.90, 0.52), (0.82, 0.86), (0.18, 0.86)], clay)
        c.poly([(0.16, 0.68), (0.84, 0.68), (0.80, 0.82), (0.20, 0.82)], shade(clay, 0.8))
        c.ellipse(0.08, 0.42, 0.92, 0.62, shade(clay, 1.2))
        c.ellipse(0.14, 0.45, 0.86, 0.59, cream)
        c.ellipse(0.30, 0.48, 0.52, 0.54, hexc("#d8a04a"))
        c.ellipse(0.56, 0.50, 0.70, 0.55, hexc("#d8a04a"))
        c.ellipse(0.20, 0.47, 0.36, 0.51, shade(cream, 1.15))
    return draw


def cheese():
    """A cheese wheel with a wedge cut out."""
    rind, body = hexc("#d89a30"), hexc("#f6d667")

    def draw(c):
        c.ellipse(0.06, 0.78, 0.94, 0.94, (0, 0, 0, 70))
        c.rect(0.08, 0.46, 0.92, 0.78, shade(rind, 0.85))
        c.ellipse(0.08, 0.64, 0.92, 0.90, shade(rind, 0.85))
        c.ellipse(0.08, 0.32, 0.92, 0.60, rind)
        c.ellipse(0.12, 0.35, 0.88, 0.57, body)
        c.poly([(0.50, 0.46), (0.88, 0.40), (0.92, 0.48), (0.92, 0.78), (0.50, 0.78)], body)  # the cut face
        c.line([(0.50, 0.46), (0.50, 0.78)], shade(body, 0.8), 0.02)
        for x, y, r in ((0.30, 0.44, 0.035), (0.62, 0.60, 0.04), (0.78, 0.68, 0.03), (0.44, 0.50, 0.025)):
            c.circle(x, y, r, shade(body, 0.8))
    return draw


def fish_pie():
    """A pie in a clay dish: mashed potato lid, a fish tail poking out."""
    clay, mash = hexc("#b0663a"), hexc("#f2e2b0")

    def draw(c):
        c.ellipse(0.06, 0.80, 0.94, 0.94, (0, 0, 0, 70))
        c.poly([(0.08, 0.54), (0.92, 0.54), (0.84, 0.86), (0.16, 0.86)], clay)
        c.ellipse(0.06, 0.42, 0.94, 0.64, shade(clay, 1.2))
        c.ellipse(0.12, 0.40, 0.88, 0.60, mash)
        for x in (0.26, 0.42, 0.58, 0.74):
            c.circle(x, 0.46, 0.06, shade(mash, 1.08))
            c.circle(x + 0.02, 0.44, 0.025, hexc("#e0a85a"))
        c.poly([(0.66, 0.40), (0.78, 0.22), (0.86, 0.30), (0.74, 0.42)], hexc("#e88a6a"))  # tail
        c.poly([(0.78, 0.22), (0.72, 0.14), (0.90, 0.20), (0.86, 0.30)], hexc("#c8664a"))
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
    "cartography": ("#6a5a3e", "#8a9bb0", "compass"), "devotion": ("#2e2628", "#e0603a", "flame"),
    "herblore": ("#4e7a3e", "#a8e0c0", "sprout"), "husbandry": ("#a87a4a", "#efeae0", "flower"),
    "construction": ("#8a5a32", "#c2804a", "hammer"), "arcana": ("#5a3e8a", "#d6c4ff", "star"),
    "hunter": ("#9a6a42", "#7ab894", "paw"), "divination": ("#2f7f80", "#a8f0e4", "eye"),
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


# ---------------- Herb planters (Farming tier 1) ----------------

def planter_box(c, soil="#3e2c1c"):
    """A raised timber planter: taller than a vegetable bed, with dark rich soil."""
    wood, s = hexc("#8a6a44"), hexc(soil)
    c.ellipse(0.04, 0.76, 0.96, 0.98, (0, 0, 0, 70))
    c.rect(0.08, 0.66, 0.92, 0.92, shade(wood, 0.8))
    for y in (0.72, 0.80, 0.88):  # planks
        c.line([(0.08, y), (0.92, y)], shade(wood, 0.6), 0.015)
    c.rect(0.08, 0.66, 0.16, 0.92, shade(wood, 1.15))  # corner posts
    c.rect(0.84, 0.66, 0.92, 0.92, shade(wood, 0.65))
    c.rect(0.06, 0.62, 0.94, 0.67, shade(wood, 1.3))  # top rail
    c.rect(0.10, 0.60, 0.90, 0.64, s)


def planter_untilled():
    """An empty herb planter: dry pale soil, a weed or two."""
    def draw(c):
        planter_box(c, "#7a5e40")
        for x in (0.22, 0.76):
            c.line([(x, 0.62), (x - 0.04, 0.50)], hexc("#9ac85a"), 0.035)
            c.line([(x, 0.62), (x + 0.04, 0.48)], hexc("#b0d870"), 0.035)
    return draw


def head_herb(leaf, flower=None, tall=False):
    """A herb plant for the planter (drawn three times): leafy sprigs, and flowers on top for some."""
    lf = hexc(leaf)

    def head(c, x):
        top = 0.28 if tall else 0.38
        for dx in (-0.06, 0.0, 0.06):
            c.line([(x, 0.62), (x + dx, top + abs(dx))], shade(lf, 0.7), 0.025)
        for y, s in ((0.54, -1), (0.46, 1), (0.38 if tall else 0.42, -1)):
            c.ellipse(x - 0.07 + s * 0.03, y - 0.04, x + 0.07 + s * 0.03, y + 0.04, lf)
            c.ellipse(x - 0.04 + s * 0.03, y - 0.03, x + 0.02 + s * 0.03, y + 0.01, shade(lf, 1.3))
        if flower:
            fl = hexc(flower)
            for dx in (-0.06, 0.0, 0.06):
                y = top + abs(dx)
                c.ellipse(x + dx - 0.025, y - 0.07, x + dx + 0.025, y + 0.01, fl)
                c.circle(x + dx, y - 0.06, 0.015, shade(fl, 1.35))
    return head


def planter_crop(head, stage):
    """A herb planter (ContentDb.Farming): stage 0 bare soil, 1 sprouts, 2 leafy, 3 ripe herbs."""
    leaf = hexc("#6ab04a")

    def draw(c):
        planter_box(c)
        for x in (0.26, 0.50, 0.74):
            if stage == 1:
                c.line([(x, 0.62), (x, 0.54)], shade(leaf, 0.8), 0.025)
                c.ellipse(x - 0.06, 0.52, x, 0.56, leaf)
                c.ellipse(x, 0.50, x + 0.06, 0.54, shade(leaf, 1.2))
            elif stage == 2:
                c.line([(x, 0.62), (x, 0.44)], shade(leaf, 0.7), 0.025)
                for y, s in ((0.54, -1), (0.46, 1)):
                    c.ellipse(x - 0.06 + s * 0.03, y - 0.035, x + 0.06 + s * 0.03, y + 0.035, leaf)
            elif stage == 3:
                head(c, x)
    return draw


def herb_bunch(leaf, flower=None, tie="#c8a060"):
    """A herb item: a bunch of sprigs tied with twine."""
    lf, tie = hexc(leaf), hexc(tie)

    def draw(c):
        c.ellipse(0.20, 0.84, 0.80, 0.96, (0, 0, 0, 60))
        for i, (x0, x1) in enumerate(((0.46, 0.22), (0.48, 0.40), (0.52, 0.62), (0.54, 0.80))):
            c.line([(0.50, 0.90), (x0, 0.60), (x1, 0.20)], shade(lf, 0.65), 0.03)
            for k in range(3):
                t = 0.25 + k * 0.25
                x, y = x0 + (x1 - x0) * t, 0.60 - 0.40 * t
                c.ellipse(x - 0.07, y - 0.045, x + 0.07, y + 0.045, lf if (i + k) % 2 else shade(lf, 1.2))
            if flower:
                c.ellipse(x1 - 0.04, 0.10, x1 + 0.04, 0.24, hexc(flower))
                c.circle(x1, 0.12, 0.02, shade(hexc(flower), 1.4))
        c.rect(0.42, 0.66, 0.58, 0.72, tie)
        c.line([(0.50, 0.72), (0.40, 0.82)], tie, 0.02)
    return draw


# Herbs (ContentDb.Farming): item -> (leaf colour, flower colour or None, tall stems, seed colour, glow).
HERBS = {
    "mint": ("#5fc06a", None, False, "#3a2c20", None),
    "sage": ("#8aa88a", "#9a7ad8", False, "#2c2420", None),
    "thyme": ("#6a9a4a", "#e8b8e0", True, "#5a4030", None),
    "lavender": ("#7a9a7a", "#9a6ad8", True, "#2a2030", None),
    "moonleaf": ("#b8d0e8", "#eef6ff", True, "#c8e0ff", "#fff6c8"),
}


def herb_item(herb):
    leaf, flower, _, _, glow = HERBS[herb]
    base = herb_bunch(leaf, flower)

    def draw(c):
        base(c)
        if glow:
            for x, y in ((0.18, 0.30), (0.84, 0.40)):
                c.poly([(x, y - 0.06), (x + 0.02, y), (x, y + 0.06), (x - 0.02, y)], hexc(glow))
    return draw


def herb_head(herb):
    leaf, flower, tall, _, _ = HERBS[herb]
    return head_herb(leaf, flower, tall)


# ---------------- Fruit trees (Farming tier 2) ----------------

def orchard_ground(c, hole=False):
    """A round of turned earth in the grass where a tree stands (or will)."""
    c.ellipse(0.04, 0.74, 0.96, 0.98, (0, 0, 0, 60))
    c.ellipse(0.06, 0.72, 0.94, 0.94, hexc("#4f7a34"))
    c.ellipse(0.12, 0.74, 0.88, 0.90, hexc("#6a9a44"))
    c.ellipse(0.28, 0.76, 0.72, 0.88, hexc("#5a3c26"))
    if hole:
        c.ellipse(0.38, 0.79, 0.62, 0.86, hexc("#2e1e12"))


def orchard_untilled():
    def draw(c):
        orchard_ground(c, hole=True)
        c.line([(0.66, 0.82), (0.70, 0.44)], hexc("#a87a4a"), 0.035)  # a stake waiting
    return draw


def tree_head(leaf, fruit, fruit_shape="round"):
    """The fruit tree's ripe stage: trunk, round canopy and fruit (drawn once, centred)."""
    lf, fr = hexc(leaf), hexc(fruit)

    def head(c, stage):
        bark = hexc("#7a5434")
        orchard_ground(c)
        if stage == 0:  # a sapling just planted, tied to its stake
            c.line([(0.62, 0.84), (0.64, 0.48)], hexc("#a87a4a"), 0.03)
            c.line([(0.50, 0.84), (0.50, 0.58)], bark, 0.03)
            c.ellipse(0.42, 0.52, 0.58, 0.62, lf)
            return
        if stage == 1:  # a young tree
            c.line([(0.50, 0.84), (0.50, 0.46)], bark, 0.05)
            c.circle(0.50, 0.42, 0.16, shade(lf, 0.75))
            c.circle(0.48, 0.40, 0.13, lf)
            return
        c.line([(0.50, 0.86), (0.50, 0.44)], bark, 0.08)
        c.line([(0.50, 0.58), (0.36, 0.44)], bark, 0.04)
        c.line([(0.50, 0.56), (0.64, 0.42)], bark, 0.04)
        c.circle(0.50, 0.32, 0.30, shade(lf, 0.7))
        c.circle(0.47, 0.30, 0.27, lf)
        c.circle(0.40, 0.24, 0.12, shade(lf, 1.25))
        if stage < 3:
            return
        for x, y in ((0.32, 0.34), (0.56, 0.20), (0.66, 0.38), (0.44, 0.44), (0.40, 0.16)):
            if fruit_shape == "star":
                r = 0.05
                c.poly([(x, y - r * 1.4), (x + r * 0.45, y - r * 0.3), (x + r * 1.4, y - r * 0.2), (x + r * 0.6, y + r * 0.5),
                        (x + r * 0.9, y + r * 1.4), (x, y + r * 0.8), (x - r * 0.9, y + r * 1.4), (x - r * 0.6, y + r * 0.5),
                        (x - r * 1.4, y - r * 0.2), (x - r * 0.45, y - r * 0.3)], fr)
            elif fruit_shape == "pair":
                c.circle(x - 0.025, y + 0.02, 0.03, fr)
                c.circle(x + 0.03, y + 0.03, 0.03, shade(fr, 0.85))
            else:
                c.circle(x, y, 0.045, shade(fr, 0.75))
                c.circle(x - 0.01, y - 0.01, 0.035, fr)
                c.circle(x - 0.02, y - 0.02, 0.012, shade(fr, 1.5))
    return head


def tree_crop(head, stage):
    """A fruit tree (ContentDb.Farming): stage 0 sapling, 1 young tree, 2 grown, 3 in fruit."""
    def draw(c):
        head(c, stage)
    return draw


def fruit(col, shape="round", leaf="#5f9a43"):
    """A fruit item: apple/plum round, pear, cherry pair, starfruit."""
    f, lf = hexc(col), hexc(leaf)

    def draw(c):
        c.ellipse(0.16, 0.82, 0.84, 0.94, (0, 0, 0, 60))
        if shape == "pear":
            c.circle(0.50, 0.64, 0.26, shade(f, 0.7))
            c.circle(0.49, 0.62, 0.24, f)
            c.ellipse(0.36, 0.22, 0.62, 0.56, f)
            c.ellipse(0.30, 0.52, 0.44, 0.66, shade(f, 1.3))
            c.line([(0.50, 0.24), (0.54, 0.10)], hexc("#6b4426"), 0.03)
            c.poly([(0.54, 0.14), (0.74, 0.08), (0.62, 0.22)], lf)
        elif shape == "pair":
            c.line([(0.34, 0.60), (0.50, 0.14), (0.68, 0.62)], hexc("#5a7a2a"), 0.025)
            c.poly([(0.50, 0.16), (0.70, 0.06), (0.60, 0.22)], lf)
            for x, y in ((0.32, 0.68), (0.68, 0.70)):
                c.circle(x, y, 0.17, shade(f, 0.7))
                c.circle(x - 0.01, y - 0.01, 0.15, f)
                c.circle(x - 0.06, y - 0.06, 0.04, shade(f, 1.6))
        elif shape == "star":
            pts = []
            import math
            for k in range(10):
                a = -math.pi / 2 + k * math.pi / 5
                r = 0.40 if k % 2 == 0 else 0.18
                pts.append((0.50 + r * math.cos(a), 0.54 + r * math.sin(a)))
            c.poly([(x, y + 0.03) for x, y in pts], shade(f, 0.65))
            c.poly(pts, f)
            c.circle(0.50, 0.54, 0.08, shade(f, 1.3))
            for x, y in ((0.16, 0.14), (0.86, 0.20)):
                c.poly([(x, y - 0.06), (x + 0.02, y), (x, y + 0.06), (x - 0.02, y)], hexc("#fff6c8"))
        else:
            c.circle(0.50, 0.58, 0.32, shade(f, 0.68))
            c.circle(0.48, 0.56, 0.30, f)
            c.ellipse(0.28, 0.36, 0.44, 0.50, shade(f, 1.45))
            c.line([(0.50, 0.28), (0.52, 0.12)], hexc("#6b4426"), 0.035)
            c.poly([(0.52, 0.16), (0.74, 0.10), (0.62, 0.24)], lf)
    return draw


# Fruit trees (ContentDb.Farming): node id -> (fruit item, leaf colour, fruit colour, fruit shape).
FRUIT_TREES = {
    "apple_tree": ("apple", "#4f8a3a", "#d8402e", "round"),
    "pear_tree": ("pear", "#5f9a43", "#c8c84a", "round"),
    "plum_tree": ("plum", "#4a7a3a", "#7a3a8a", "round"),
    "cherry_tree": ("cherry", "#5a8a3a", "#c82838", "pair"),
    "starfruit_tree": ("starfruit", "#6aa84a", "#f6d84a", "star"),
}
FRUITS = {"apple": ("#d8402e", "round"), "pear": ("#c8c84a", "pear"), "plum": ("#7a3a8a", "round"),
          "cherry": ("#c82838", "pair"), "starfruit": ("#f6d84a", "star")}


def sapling(leaf):
    """A sapling item: a young tree with its roots in a tied sack of soil."""
    lf, sack = hexc(leaf), hexc("#b89a6a")

    def draw(c):
        c.ellipse(0.16, 0.84, 0.84, 0.96, (0, 0, 0, 60))
        c.line([(0.50, 0.66), (0.50, 0.20)], hexc("#7a5434"), 0.04)
        c.line([(0.50, 0.40), (0.34, 0.28)], hexc("#7a5434"), 0.025)
        for x, y in ((0.50, 0.16), (0.32, 0.24), (0.64, 0.28), (0.42, 0.36)):
            c.ellipse(x - 0.08, y - 0.05, x + 0.08, y + 0.05, lf)
        c.ellipse(0.22, 0.58, 0.78, 0.92, shade(sack, 0.75))
        c.ellipse(0.24, 0.56, 0.76, 0.88, sack)
        c.rect(0.34, 0.60, 0.66, 0.65, hexc("#7a5130"))
    return draw


# ---------------- A farmhand's chores (Farming rank 0) ----------------

def chore_pull_weeds():
    """A bed choked with weeds, one pulled up with its roots."""
    def draw(c):
        soil_bed(c)
        g = hexc("#7ab04a")
        for x in (0.22, 0.46, 0.70):
            c.line([(x, 0.70), (x - 0.06, 0.54)], g, 0.04)
            c.line([(x, 0.70), (x + 0.01, 0.50)], shade(g, 1.2), 0.04)
            c.line([(x, 0.70), (x + 0.07, 0.56)], g, 0.04)
        c.line([(0.80, 0.40), (0.84, 0.22)], g, 0.04)  # the pulled weed, roots dangling
        c.line([(0.84, 0.22), (0.92, 0.28)], shade(g, 1.2), 0.04)
        c.line([(0.80, 0.40), (0.76, 0.50), (0.82, 0.54)], hexc("#c8a878"), 0.02)
    return draw


def chore_sift_weeds():
    """A wooden sieve over a heap of weeds, a seed bouncing out of the mesh (Sift Weeds)."""
    def draw(c):
        c.ellipse(0.06, 0.80, 0.94, 0.96, (0, 0, 0, 70))
        g = hexc("#8a9a4a")
        for x, lean in ((0.20, -0.06), (0.30, 0.04), (0.74, 0.06), (0.82, -0.04)):  # the weed heap behind
            c.line([(x, 0.86), (x + lean, 0.62)], g, 0.04)
        rim, mesh = hexc("#9a6a3a"), hexc("#c9b48a")
        c.ellipse(0.14, 0.46, 0.86, 0.86, shade(rim, 0.7))
        c.ellipse(0.20, 0.50, 0.80, 0.78, shade(mesh, 0.55))
        for i in range(5):
            x = 0.28 + i * 0.11
            c.line([(x, 0.53), (x, 0.76)], mesh, 0.015)
        for i in range(3):
            y = 0.57 + i * 0.07
            c.line([(0.24, y), (0.76, y)], mesh, 0.015)
        c.line([(0.40, 0.54), (0.34, 0.34)], hexc("#7a8a4a"), 0.04)  # weeds sticking out of the sieve
        c.line([(0.54, 0.54), (0.58, 0.30)], hexc("#a89a4a"), 0.04)
        c.ellipse(0.66, 0.26, 0.76, 0.34, hexc("#c9a46a"))  # a seed bouncing out
    return draw


def chore_till_soil():
    """Half a bed broken up, a hoe stuck in it."""
    def draw(c):
        c.ellipse(0.04, 0.70, 0.96, 0.98, (0, 0, 0, 70))
        s = hexc("#8a6a48")
        c.poly([(0.08, 0.70), (0.92, 0.70), (0.96, 0.90), (0.04, 0.90)], shade(s, 0.7))
        c.poly([(0.10, 0.64), (0.90, 0.64), (0.94, 0.84), (0.06, 0.84)], s)
        t = hexc("#5a3c26")
        c.poly([(0.10, 0.64), (0.52, 0.64), (0.52, 0.84), (0.06, 0.84)], t)
        for y in (0.70, 0.77):
            c.line([(0.12, y), (0.50, y)], shade(t, 0.75), 0.025)
        c.line([(0.56, 0.74), (0.80, 0.18)], hexc("#7a5130"), 0.05)
        c.poly([(0.50, 0.70), (0.64, 0.72), (0.60, 0.80), (0.50, 0.78)], hexc("#9aa0a8"))
    return draw


def chore_gather_water():
    """A stone well with a full bucket on its rim."""
    stone, water = hexc("#8a8680"), hexc("#5a9ad0")

    def draw(c):
        c.ellipse(0.06, 0.80, 0.94, 0.96, (0, 0, 0, 70))
        c.rect(0.14, 0.54, 0.86, 0.90, shade(stone, 0.8))
        for y in (0.62, 0.72, 0.82):
            c.line([(0.14, y), (0.86, y)], shade(stone, 0.6), 0.015)
        c.ellipse(0.12, 0.48, 0.88, 0.60, stone)
        c.ellipse(0.20, 0.50, 0.80, 0.58, hexc("#1c2a38"))
        c.line([(0.18, 0.52), (0.18, 0.12)], hexc("#7a5130"), 0.04)
        c.line([(0.82, 0.52), (0.82, 0.12)], hexc("#7a5130"), 0.04)
        c.poly([(0.10, 0.14), (0.50, 0.02), (0.90, 0.14), (0.86, 0.18), (0.14, 0.18)], hexc("#8a4a32"))
        c.line([(0.50, 0.18), (0.50, 0.34)], hexc("#c8b088"), 0.015)
        c.rect(0.58, 0.34, 0.80, 0.50, hexc("#8a6237"))  # bucket on the rim
        c.rect(0.60, 0.34, 0.78, 0.38, water)
        c.line([(0.58, 0.34), (0.69, 0.26), (0.80, 0.34)], hexc("#5a5e66"), 0.015)
    return draw


def chore_plant_seeds():
    """A fresh furrowed bed with seeds in a row and the seed sack beside it."""
    def draw(c):
        soil_bed(c)
        for x in (0.20, 0.36, 0.52):
            c.ellipse(x - 0.03, 0.70, x + 0.03, 0.74, hexc("#e6d4a0"))
        sack = hexc("#c8b088")
        c.ellipse(0.58, 0.36, 0.92, 0.80, shade(sack, 0.75))
        c.ellipse(0.60, 0.34, 0.90, 0.76, sack)
        c.poly([(0.64, 0.36), (0.75, 0.24), (0.86, 0.36)], shade(sack, 0.9))
        c.line([(0.66, 0.38), (0.84, 0.38)], hexc("#7a5130"), 0.03)
        for x, y in ((0.70, 0.52), (0.78, 0.60)):
            c.circle(x, y, 0.025, hexc("#6b4426"))
    return draw


def chore_mend_fences():
    """A fence section with a loose rail and a hammer."""
    wood = hexc("#a8784a")

    def draw(c):
        c.ellipse(0.04, 0.82, 0.96, 0.96, (0, 0, 0, 60))
        c.rect(0.02, 0.84, 0.98, 0.92, hexc("#5f8a3a"))
        for x in (0.14, 0.50, 0.86):
            c.rect(x - 0.05, 0.30, x + 0.05, 0.90, shade(wood, 0.85))
            c.poly([(x - 0.05, 0.30), (x, 0.24), (x + 0.05, 0.30)], shade(wood, 0.85))
        c.rect(0.10, 0.40, 0.54, 0.48, wood)
        c.rect(0.10, 0.62, 0.90, 0.70, wood)
        c.poly([(0.52, 0.40), (0.92, 0.50), (0.90, 0.58), (0.50, 0.48)], shade(wood, 1.15))  # the loose rail
        c.line([(0.34, 0.80), (0.62, 0.74)], hexc("#7a5130"), 0.04)
        c.rect(0.58, 0.68, 0.68, 0.80, hexc("#6a6e76"))
    return draw


def chore_pick_vegetables():
    """A wicker basket heaped with mixed vegetables."""
    wicker = hexc("#b8884a")

    def draw(c):
        c.ellipse(0.06, 0.82, 0.94, 0.96, (0, 0, 0, 70))
        for x, y, r, col in ((0.30, 0.46, 0.12, "#e07a26"), (0.52, 0.40, 0.13, "#8cc05a"), (0.70, 0.48, 0.10, "#c8743a"),
                             (0.42, 0.52, 0.10, "#c49a5a")):
            c.circle(x, y, r, shade(hexc(col), 0.75))
            c.circle(x - 0.02, y - 0.02, r * 0.85, hexc(col))
        c.line([(0.60, 0.44), (0.66, 0.14)], hexc("#e0b24a"), 0.03)  # a wheat ear
        c.ellipse(0.62, 0.10, 0.70, 0.22, hexc("#e0b24a"))
        c.poly([(0.10, 0.54), (0.90, 0.54), (0.80, 0.88), (0.20, 0.88)], wicker)
        for y in (0.62, 0.70, 0.78):
            c.line([(0.14, y), (0.86, y)], shade(wicker, 0.7), 0.02)
        for x in (0.30, 0.50, 0.70):
            c.line([(x, 0.56), (x, 0.86)], shade(wicker, 0.8), 0.015)
        c.rect(0.08, 0.52, 0.92, 0.57, shade(wicker, 1.2))
    return draw


# Chores (ContentDb.Farming): node id -> (draw fn, colours that fly off on each go).
CHORES = {
    "pull_weeds": (chore_pull_weeds, ("#7ab04a", "#9ac85a", "#5a3c26")),
    "sift_weeds": (chore_sift_weeds, ("#8a9a4a", "#c9b48a", "#c9a46a")),
    "till_soil": (chore_till_soil, ("#5a3c26", "#8a6a48", "#3a2616")),
    "gather_water": (chore_gather_water, ("#5a9ad0", "#8fd0f0", "#eef6ff")),
    "plant_seeds": (chore_plant_seeds, ("#e6d4a0", "#6b4426", "#5a3c26")),
    "mend_fences": (chore_mend_fences, ("#a8784a", "#d8b078", "#6a6e76")),
    "pick_vegetables": (chore_pick_vegetables, ("#e07a26", "#8cc05a", "#c49a5a")),
}
