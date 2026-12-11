"""Quests (The Lantern in the Reeds)"""

from .core import hexc, shade
from .pets import _eye
from .late_monsters import fish_spot


def _lantern(c, x0, y0, x1, y1, metal, flame, glass=None, glyphs=None, gems=None):
    """A hanging lantern in the box x0..x1, y0..y1: ring, cap, glass with a flame, base."""
    w, h = x1 - x0, y1 - y0
    cx = (x0 + x1) / 2
    c.ellipse(cx - w * 0.14, y0, cx + w * 0.14, y0 + h * 0.14, (0, 0, 0, 0))
    c.line([(cx - w * 0.12, y0 + h * 0.12), (cx, y0), (cx + w * 0.12, y0 + h * 0.12)], metal, w * 0.07)
    c.poly([(x0 + w * 0.18, y0 + h * 0.26), (cx, y0 + h * 0.10), (x1 - w * 0.18, y0 + h * 0.26)], metal)  # cap
    glass = glass or shade(flame, 0.55)
    c.rect(x0 + w * 0.22, y0 + h * 0.26, x1 - w * 0.22, y0 + h * 0.82, glass)
    c.ellipse(cx - w * 0.16, y0 + h * 0.36, cx + w * 0.16, y0 + h * 0.76, shade(flame, 0.85))
    c.ellipse(cx - w * 0.08, y0 + h * 0.46, cx + w * 0.08, y0 + h * 0.72, flame)
    c.circle(cx, y0 + h * 0.62, w * 0.04, shade(flame, 1.6))
    for x in (x0 + w * 0.22, x1 - w * 0.26):  # bars
        c.rect(x, y0 + h * 0.26, x + w * 0.05, y0 + h * 0.82, metal)
    if glyphs:
        for gx, gy in ((0.32, 0.36), (0.66, 0.44), (0.34, 0.66)):
            c.rect(x0 + w * gx, y0 + h * gy, x0 + w * (gx + 0.06), y0 + h * (gy + 0.05), glyphs)
    if gems:
        c.circle(x0 + w * 0.22, y0 + h * 0.54, w * 0.07, gems)
        c.circle(x1 - w * 0.22, y0 + h * 0.54, w * 0.07, gems)
    c.rect(x0 + w * 0.16, y0 + h * 0.82, x1 - w * 0.16, y0 + h * 0.94, shade(metal, 0.8))


def icon_quest():
    """Questing: a rolled quest scroll with a red wax seal and a ribbon."""
    paper, seal = hexc("#e9d6a8"), hexc("#b8382e")

    def draw(c):
        c.rect(0.18, 0.20, 0.82, 0.80, paper)
        c.rect(0.50, 0.20, 0.82, 0.80, shade(paper, 0.9))
        c.ellipse(0.10, 0.14, 0.26, 0.30, shade(paper, 0.8))  # rolled ends
        c.ellipse(0.74, 0.70, 0.90, 0.86, shade(paper, 0.8))
        for y in (0.32, 0.42, 0.52):
            c.line([(0.28, y), (0.70, y)], hexc("#8a7050"), 0.025)
        c.line([(0.52, 0.66), (0.44, 0.92)], hexc("#c8a040"), 0.05)  # ribbon
        c.line([(0.60, 0.66), (0.66, 0.92)], hexc("#c8a040"), 0.05)
        c.circle(0.56, 0.64, 0.11, seal)
        c.circle(0.56, 0.64, 0.06, shade(seal, 1.35))
    return draw


def pet_wisp():
    """Wisp the Marsh-light: a small green flame with eyes, trailing sparks."""
    glow = hexc("#9fe870")

    def draw(c):
        c.ellipse(0.30, 0.86, 0.70, 0.94, (0, 0, 0, 50))
        c.poly([(0.50, 0.10), (0.70, 0.44), (0.74, 0.62), (0.62, 0.80), (0.38, 0.80), (0.26, 0.62), (0.30, 0.44)], shade(glow, 0.7))
        c.poly([(0.50, 0.22), (0.64, 0.48), (0.66, 0.62), (0.58, 0.74), (0.42, 0.74), (0.34, 0.62), (0.36, 0.48)], glow)
        c.ellipse(0.40, 0.52, 0.60, 0.72, shade(glow, 1.5))
        _eye(c, 0.44, 0.58, 0.03)
        _eye(c, 0.56, 0.58, 0.03)
        for x, y in ((0.18, 0.34), (0.82, 0.28), (0.86, 0.60), (0.14, 0.66)):
            c.circle(x, y, 0.025, shade(glow, 1.3))
    return draw


def lamplighter_lantern():
    def draw(c):
        c.line([(0.50, 0.02), (0.50, 0.14)], hexc("#3a3a42"), 0.05)
        _lantern(c, 0.18, 0.10, 0.82, 0.96, hexc("#4a4f5a"), hexc("#9fe870"), glyphs=hexc("#e8fff0"))
    return draw


def ferry_landing():
    """Fishing spot by a wooden jetty with a mooring post."""
    base = fish_spot("#2f7a8a", "#4fb0c8")
    wood = hexc("#7a5130")

    def draw(c):
        base(c)
        c.rect(0.02, 0.62, 0.40, 0.74, wood)  # jetty planks
        c.rect(0.02, 0.70, 0.40, 0.74, shade(wood, 0.7))
        for x in (0.10, 0.22, 0.34):
            c.line([(x, 0.62), (x, 0.74)], shade(wood, 0.6), 0.015)
        c.rect(0.32, 0.46, 0.40, 0.90, shade(wood, 0.85))  # post
        c.line([(0.40, 0.52), (0.56, 0.60)], hexc("#c8b080"), 0.02)  # rope
    return draw


def reeds_wade():
    """Quest node: tall reeds standing in dark marsh water, a green light bobbing among them."""
    water, reed = hexc("#2a3a3a"), hexc("#7a8a4a")

    def draw(c):
        c.ellipse(0.04, 0.62, 0.96, 0.96, water)
        c.ellipse(0.16, 0.70, 0.84, 0.88, shade(water, 1.2))
        for k, x in enumerate((0.14, 0.24, 0.36, 0.62, 0.74, 0.86)):
            top = 0.10 + (k % 3) * 0.08
            c.line([(x, 0.84), (x + 0.02, top)], reed if k % 2 else shade(reed, 0.8), 0.035)
            c.ellipse(x - 0.02, top, x + 0.05, top + 0.16, hexc("#6a4a2a"))
        c.circle(0.50, 0.40, 0.07, hexc("#9fe870"))
        c.circle(0.50, 0.40, 0.03, shade(hexc("#9fe870"), 1.6))
    return draw


def lantern_glyphs():
    """Quest node: Tobin's cold lantern with glyphs glowing on the glass."""
    def draw(c):
        _lantern(c, 0.16, 0.06, 0.84, 0.96, hexc("#6a5a48"), hexc("#d8c89a"), glass=hexc("#3a4a4a"), glyphs=hexc("#7fe3e0"))
    return draw


def lantern_warded():
    """Quest node: the warded lantern, burning blue with a sapphire either side."""
    def draw(c):
        _lantern(c, 0.16, 0.06, 0.84, 0.96, hexc("#6a5a48"), hexc("#6aa8f0"), gems=hexc("#3a6ad8"))
    return draw


def drowned_lighthouse():
    """Quest node: a lighthouse half under the water, a green lamp in its top."""
    stone, water = hexc("#8a8478"), hexc("#2f4a5a")

    def draw(c):
        c.poly([(0.36, 0.86), (0.42, 0.22), (0.58, 0.22), (0.64, 0.86)], stone)
        c.poly([(0.50, 0.22), (0.58, 0.22), (0.64, 0.86), (0.50, 0.86)], shade(stone, 0.8))
        c.rect(0.39, 0.44, 0.61, 0.50, hexc("#a8413a"))
        c.rect(0.40, 0.12, 0.60, 0.22, hexc("#3a3a42"))
        c.rect(0.44, 0.14, 0.56, 0.21, hexc("#9fe870"))
        c.poly([(0.38, 0.12), (0.50, 0.04), (0.62, 0.12)], hexc("#3a3a42"))
        c.rect(0.47, 0.58, 0.53, 0.66, (20, 14, 10, 255))  # window
        c.ellipse(0.04, 0.70, 0.96, 0.98, water)
        c.ellipse(0.20, 0.76, 0.80, 0.90, shade(water, 1.25))
    return draw


def drowned_lamplighter():
    """Quest boss: a gaunt drowned figure in a dripping coat, holding a lantern full of green lights on a hooked pole."""
    coat, skin, glow = hexc("#2f4a48"), hexc("#a8c4b0"), hexc("#9fe870")

    def draw(c):
        c.ellipse(0.18, 0.88, 0.82, 0.97, (0, 0, 0, 60))
        c.poly([(0.30, 0.34), (0.58, 0.34), (0.66, 0.90), (0.22, 0.90)], coat)
        c.poly([(0.44, 0.34), (0.58, 0.34), (0.66, 0.90), (0.44, 0.90)], shade(coat, 0.75))
        for x in (0.26, 0.38, 0.52, 0.62):  # dripping hem
            c.rect(x, 0.88, x + 0.03, 0.95, shade(coat, 0.6))
        c.circle(0.44, 0.24, 0.11, skin)
        c.poly([(0.30, 0.20), (0.44, 0.06), (0.58, 0.20)], shade(coat, 0.9))  # hat
        c.rect(0.28, 0.18, 0.60, 0.22, shade(coat, 0.6))
        c.circle(0.40, 0.25, 0.022, glow)
        c.circle(0.48, 0.25, 0.022, glow)
        c.line([(0.34, 0.30), (0.40, 0.33)], hexc("#5a7a6a"), 0.02)  # weed
        c.line([(0.62, 0.92), (0.76, 0.08)], hexc("#5a4030"), 0.04)  # pole
        c.line([(0.76, 0.08), (0.86, 0.10), (0.86, 0.18)], hexc("#3a3a42"), 0.025)
        c.line([(0.56, 0.46), (0.68, 0.44)], skin, 0.05)  # arm to the pole
        _lantern(c, 0.74, 0.16, 0.98, 0.46, hexc("#3a3a42"), glow, glyphs=hexc("#e8fff0"))
    return draw


def quest_lantern_reeds():
    """Quest icon: a lantern hanging among reeds."""
    reed = hexc("#7a8a4a")

    def draw(c):
        for k, x in enumerate((0.10, 0.20, 0.80, 0.90)):
            c.line([(x, 0.96), (x + 0.02, 0.14 + (k % 2) * 0.10)], reed, 0.04)
            c.ellipse(x - 0.02, 0.14 + (k % 2) * 0.10, x + 0.05, 0.30 + (k % 2) * 0.10, hexc("#6a4a2a"))
        _lantern(c, 0.24, 0.04, 0.76, 0.92, hexc("#6a5a48"), hexc("#9fe870"))
    return draw
