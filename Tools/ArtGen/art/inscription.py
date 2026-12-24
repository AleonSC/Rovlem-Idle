"""Inscription"""

from .core import hexc, shade
from .pets import _eye


# Glyph element colours (ContentDb.InscriptionRecipes).
GLYPHS = {"air": "#8fb4d8", "water": "#4f97d8", "earth": "#7aa04a", "fire": "#ee6a2a",
          "dust": "#6a5a7a", "mud": "#7a5a3a", "storm": "#f2d23c", "smoke": "#8a8a96", "steam": "#d8e8f0",
          "magma": "#e0482a", "void": "#9a5ad8", "soul": "#f06a9a"}


def glyph(element):
    """A square bark tablet with the element's sign glowing on it."""
    g = hexc(GLYPHS[element])
    tab = hexc("#c9a46a")

    def draw(c):
        c.rect(0.16, 0.18, 0.84, 0.86, shade(tab, 0.7))
        c.rect(0.16, 0.14, 0.80, 0.82, tab)
        c.rect(0.22, 0.20, 0.74, 0.76, shade(tab, 1.12))
        w = 0.05
        if element == "air":  # three wind lines
            for y, x1 in ((0.36, 0.66), (0.48, 0.60), (0.60, 0.66)):
                c.line([(0.30, y), (x1, y)], g, w)
        elif element == "water":  # droplet
            c.poly([(0.48, 0.24), (0.64, 0.52), (0.32, 0.52)], g)
            c.circle(0.48, 0.56, 0.16, g)
        elif element == "earth":  # triangle with a bar (alchemy sign)
            c.poly([(0.30, 0.30), (0.66, 0.30), (0.48, 0.66)], g)
            c.poly([(0.38, 0.36), (0.58, 0.36), (0.48, 0.54)], shade(tab, 1.12))
            c.line([(0.28, 0.42), (0.68, 0.42)], g, w)
        elif element == "fire":  # flame
            c.poly([(0.48, 0.22), (0.66, 0.56), (0.56, 0.70), (0.40, 0.70), (0.30, 0.56)], g)
            c.poly([(0.48, 0.42), (0.56, 0.60), (0.40, 0.60)], hexc("#ffd36a"))
        elif element == "storm":  # lightning bolt
            c.poly([(0.54, 0.22), (0.34, 0.50), (0.48, 0.50), (0.40, 0.74), (0.64, 0.42), (0.50, 0.42), (0.60, 0.22)], g)
        elif element == "dust":  # a swirl of specks
            for x, y, r in ((0.34, 0.60, 0.07), (0.48, 0.48, 0.08), (0.60, 0.36, 0.06), (0.62, 0.62, 0.05), (0.38, 0.36, 0.05), (0.50, 0.68, 0.04)):
                c.circle(x, y, r, g)
        elif element == "mud":  # a puddle with a bubble
            c.poly([(0.28, 0.58), (0.40, 0.50), (0.58, 0.50), (0.70, 0.60), (0.56, 0.70), (0.36, 0.70)], g)
            c.circle(0.50, 0.40, 0.08, g)
            c.circle(0.52, 0.38, 0.03, shade(tab, 1.12))
        elif element == "smoke":  # two rising puffs
            c.circle(0.42, 0.62, 0.12, g)
            c.circle(0.56, 0.44, 0.10, shade(g, 1.15))
            c.circle(0.46, 0.30, 0.07, shade(g, 1.25))
        elif element == "steam":  # wavy rising lines over a drop
            for x in (0.36, 0.48, 0.60):
                c.line([(x, 0.62), (x + 0.04, 0.48), (x, 0.36), (x + 0.04, 0.24)], g, w)
            c.circle(0.48, 0.68, 0.07, hexc("#4f97d8"))
        elif element == "magma":  # a cracked rock glowing from inside
            c.circle(0.48, 0.50, 0.20, hexc("#4a2a22"))
            c.line([(0.36, 0.40), (0.48, 0.52), (0.44, 0.64)], g, w)
            c.line([(0.48, 0.52), (0.62, 0.46)], g, w)
            c.circle(0.48, 0.52, 0.04, hexc("#ffd36a"))
        elif element == "void":  # ring around a dark core
            c.circle(0.48, 0.48, 0.18, g)
            c.circle(0.48, 0.48, 0.10, hexc("#1c1428"))
        else:  # soul: a flame-like wisp with an eye
            c.circle(0.48, 0.54, 0.16, g)
            c.poly([(0.36, 0.48), (0.48, 0.22), (0.60, 0.48)], g)
            c.circle(0.48, 0.54, 0.06, hexc("#fff0f6"))
    return draw


def icon_inkwell():
    """Inscription: parchment with a red rune, an inkwell beside it and a quill standing in the ink."""
    face, glass, ink = hexc("#e8d3a4"), hexc("#3a4a6a"), hexc("#25305a")
    rune, feather, vane = hexc("#c2483f"), hexc("#efe8da"), hexc("#c9c0ae")

    def draw(c):
        # Parchment, slightly skewed, with a curled bottom-right corner.
        c.poly([(0.06, 0.12), (0.62, 0.10), (0.64, 0.86), (0.08, 0.88)], shade(face, 0.7))
        c.poly([(0.08, 0.14), (0.60, 0.12), (0.62, 0.84), (0.10, 0.86)], face)
        c.poly([(0.52, 0.85), (0.62, 0.84), (0.61, 0.74)], shade(face, 0.85))
        cx, cy, sx, sy = 0.34, 0.48, 0.157, 0.228
        c.line([(cx, cy + sy), (cx, cy - sy)], rune, 0.045)  # forked rune
        c.line([(cx - sx, cy - sy), (cx, cy), (cx + sx, cy - sy)], rune, 0.045)
        # Inkwell.
        x0, y0, x1, y1 = 0.56, 0.58, 0.94, 0.94
        w, sh = x1 - x0, y0 + (y1 - y0) * 0.35
        c.poly([(x0, y1), (x0 + w * 0.06, sh), (x1 - w * 0.06, sh), (x1, y1)], glass)
        c.poly([(x0 + w * 0.5, sh), (x1 - w * 0.06, sh), (x1, y1), (x0 + w * 0.5, y1)], shade(glass, 0.72))
        c.line([(x0 + w * 0.18, y0 + (y1 - y0) * 0.5), (x0 + w * 0.16, y1 - 0.04)], shade(glass, 1.6), 0.025)
        c.rect(x0 + w * 0.26, y0, x1 - w * 0.26, sh + 0.01, shade(glass, 1.25))  # neck
        c.ellipse(x0 + w * 0.26, y0 - 0.02, x1 - w * 0.26, y0 + 0.05, ink)
        # Quill standing in the ink.
        nib, top = (0.70, 0.58), (0.98, 0.04)
        c.poly([top, (0.74, 0.12), (0.72, 0.54), (0.77, 0.57), (0.86, 0.28)], feather)
        c.poly([top, (0.86, 0.28), (0.77, 0.57), (0.78, 0.18)], vane)
        c.line([top, nib], shade(vane, 0.7), 0.02)
    return draw


def pet_octopus():
    body, dark = hexc("#7a5ad0"), hexc("#4f3a8a")

    def draw(c):
        for i in range(5):  # tentacles curling out
            x = 0.22 + i * 0.14
            c.line([(x, 0.60), (x - 0.04 + (i % 2) * 0.08, 0.84), (x + 0.04, 0.92)], shade(body, 0.85), 0.07)
        c.ellipse(0.20, 0.16, 0.80, 0.70, body)
        c.ellipse(0.26, 0.20, 0.56, 0.40, shade(body, 1.3))  # shine
        for x in (0.26, 0.44, 0.62):
            c.circle(x + 0.04, 0.56, 0.025, dark)  # spots
        _eye(c, 0.40, 0.42, 0.05)
        _eye(c, 0.60, 0.42, 0.05)
        c.line([(0.86, 0.20), (0.92, 0.44)], hexc("#2a2622"), 0.03)  # a quill held up
        c.poly([(0.84, 0.06), (0.80, 0.22), (0.90, 0.22)], hexc("#efe8da"))
    return draw
