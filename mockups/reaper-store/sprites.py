"""Placeholder sprites for the Reaper's store mockup (the real ones go through Tools/ArtGen)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'Tools', 'ArtGen'))
from art.core import hexc, shade, render, STYLES

D = os.path.dirname(__file__)
SOUL, SOUL2, ROBE, BONE, STEEL, WOOD = hexc("#bfe8f4"), hexc("#7ff0e0"), hexc("#2a2430"), hexc("#e6dcc4"), hexc("#b8c0c8"), hexc("#6a4a2e")
DARK = (20, 14, 18, 255)


def soul(c):
    """A soul: a pale wisp with a tail."""
    c.poly([(0.50, 0.92), (0.34, 0.70), (0.44, 0.74), (0.40, 0.56), (0.60, 0.62)], shade(SOUL2, 0.7))
    c.circle(0.52, 0.42, 0.26, SOUL2)
    c.circle(0.50, 0.40, 0.20, SOUL)
    c.circle(0.43, 0.38, 0.035, hexc("#2a4a5a"))
    c.circle(0.57, 0.38, 0.035, hexc("#2a4a5a"))


def skull(c, x, y, r):
    c.circle(x, y, r, BONE)
    c.rect(x - r * 0.55, y + r * 0.5, x + r * 0.55, y + r * 1.05, BONE)
    c.circle(x - r * 0.4, y + r * 0.05, r * 0.26, DARK)
    c.circle(x + r * 0.4, y + r * 0.05, r * 0.26, DARK)


def mark(c):
    """Mark for Death: a skull inside a red target ring."""
    c.circle(0.50, 0.50, 0.44, hexc("#a8413a"))
    c.circle(0.50, 0.50, 0.36, hexc("#1c1815"))
    c.circle(0.50, 0.50, 0.30, hexc("#a8413a"))
    c.circle(0.50, 0.50, 0.24, hexc("#1c1815"))
    skull(c, 0.50, 0.46, 0.15)


def hunger(c):
    """Reaper's Hunger: a dark flame with a soul at its heart."""
    c.poly([(0.50, 0.06), (0.74, 0.44), (0.80, 0.70), (0.66, 0.92), (0.34, 0.92), (0.20, 0.70), (0.28, 0.40), (0.40, 0.52)], hexc("#5a3a8a"))
    c.poly([(0.50, 0.30), (0.64, 0.56), (0.60, 0.84), (0.40, 0.84), (0.36, 0.58)], hexc("#7a4ad8"))
    c.circle(0.50, 0.68, 0.10, SOUL)


def hourglass(c):
    """Borrowed Time: an hourglass of bone with pale sand."""
    c.rect(0.22, 0.08, 0.78, 0.16, WOOD)
    c.rect(0.22, 0.84, 0.78, 0.92, WOOD)
    c.poly([(0.28, 0.16), (0.72, 0.16), (0.54, 0.50), (0.72, 0.84), (0.28, 0.84), (0.46, 0.50)], hexc("#3a4a5a"))
    c.poly([(0.36, 0.22), (0.64, 0.22), (0.50, 0.46)], SOUL)
    c.poly([(0.50, 0.60), (0.66, 0.80), (0.34, 0.80)], SOUL)
    c.line([(0.50, 0.46), (0.50, 0.62)], SOUL, 0.02)


def ward(c):
    """Soul Ward: a kite shield with a soul on it."""
    c.poly([(0.18, 0.12), (0.82, 0.12), (0.80, 0.52), (0.50, 0.92), (0.20, 0.52)], hexc("#3a3448"))
    c.poly([(0.24, 0.18), (0.76, 0.18), (0.74, 0.50), (0.50, 0.84), (0.26, 0.50)], hexc("#5a4a78"))
    c.circle(0.50, 0.44, 0.14, SOUL2)
    c.circle(0.50, 0.42, 0.10, SOUL)


def scythe(c):
    """Reaper's Scythe: a long shaft and a pale curved blade."""
    c.line([(0.24, 0.94), (0.66, 0.08)], WOOD, 0.06)
    c.poly([(0.62, 0.08), (0.70, 0.14), (0.40, 0.18), (0.10, 0.34), (0.26, 0.18), (0.46, 0.08)], STEEL)
    c.poly([(0.62, 0.08), (0.70, 0.14), (0.48, 0.14), (0.54, 0.09)], shade(STEEL, 1.3))
    c.circle(0.62, 0.14, 0.04, SOUL2)


def hood(c):
    """Gravecloth Hood: a black hood, empty inside but for two pale eyes."""
    c.ellipse(0.16, 0.10, 0.84, 0.86, ROBE)
    c.ellipse(0.50, 0.10, 0.84, 0.86, shade(ROBE, 0.75))
    c.poly([(0.16, 0.70), (0.84, 0.70), (0.90, 0.94), (0.10, 0.94)], ROBE)
    c.ellipse(0.28, 0.26, 0.72, 0.78, (8, 6, 10, 255))
    c.circle(0.42, 0.50, 0.04, SOUL2)
    c.circle(0.58, 0.50, 0.04, SOUL2)


def pet(c):
    """Pet: a tiny hooded shade carrying a lantern."""
    c.ellipse(0.24, 0.86, 0.76, 0.96, (0, 0, 0, 70))
    c.poly([(0.30, 0.40), (0.62, 0.40), (0.70, 0.88), (0.24, 0.88)], ROBE)
    c.ellipse(0.28, 0.18, 0.64, 0.54, ROBE)
    c.ellipse(0.34, 0.26, 0.58, 0.50, (8, 6, 10, 255))
    c.circle(0.42, 0.38, 0.03, SOUL2)
    c.circle(0.52, 0.38, 0.03, SOUL2)
    c.line([(0.66, 0.50), (0.78, 0.60)], WOOD, 0.03)
    c.circle(0.80, 0.68, 0.08, SOUL2)
    c.circle(0.80, 0.68, 0.05, SOUL)


def frame(c):
    """Portrait frame: bone corners, a pale soul-glow edge."""
    c.rect(0.10, 0.10, 0.90, 0.90, ROBE)
    c.rect(0.18, 0.18, 0.82, 0.82, (8, 6, 10, 255))
    c.rect(0.14, 0.14, 0.86, 0.18, SOUL2)
    c.rect(0.14, 0.82, 0.86, 0.86, SOUL2)
    c.rect(0.14, 0.14, 0.18, 0.86, SOUL2)
    c.rect(0.82, 0.14, 0.86, 0.86, SOUL2)
    for x, y in ((0.14, 0.14), (0.86, 0.14), (0.14, 0.86), (0.86, 0.86)):
        skull(c, x, y - 0.03, 0.08)


for name, fn in (("soul", soul), ("mark", mark), ("hunger", hunger), ("hourglass", hourglass), ("ward", ward),
                 ("scythe", scythe), ("hood", hood), ("pet_shade", pet), ("frame_grave", frame)):
    render(fn, STYLES["pixel"]).save(os.path.join(D, name + ".png"))
