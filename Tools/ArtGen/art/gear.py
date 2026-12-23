"""Gear and higher monsters"""

from .core import hexc, shade
from .basics import _sword
from .shop import METALS
from .thieving import npc


# Smithed gear metals, one per armour tier: the tool tiers plus the gear-only ones (no shop tool).
GEAR_METALS = {"copper": "#d06a3c", **METALS, "titanium": "#b8b2a6", "starforged": "#3f9fd8", "aurorite": "#8ff0b0", "astralite": "#5a5ab8"}


def wyvern():
    scale, belly, wing = hexc("#4f8a6a"), hexc("#c9b26a"), hexc("#356150")

    def draw(c):
        c.ellipse(0.18, 0.88, 0.82, 0.96, (0, 0, 0, 70))
        c.poly([(0.50, 0.40), (0.06, 0.12), (0.14, 0.42), (0.04, 0.46), (0.30, 0.60)], wing)  # wings
        c.poly([(0.56, 0.40), (0.96, 0.10), (0.90, 0.40), (0.98, 0.46), (0.70, 0.60)], shade(wing, 0.8))
        c.line([(0.62, 0.78), (0.84, 0.84), (0.94, 0.74)], scale, 0.06)  # tail
        c.poly([(0.92, 0.70), (0.99, 0.74), (0.92, 0.79)], shade(scale, 0.7))
        c.ellipse(0.30, 0.46, 0.70, 0.86, scale)  # body
        c.ellipse(0.38, 0.56, 0.62, 0.84, belly)
        c.rect(0.36, 0.80, 0.44, 0.92, shade(scale, 0.7))
        c.rect(0.56, 0.80, 0.64, 0.92, shade(scale, 0.7))
        c.line([(0.48, 0.52), (0.40, 0.30)], scale, 0.10)  # neck
        c.ellipse(0.24, 0.16, 0.50, 0.34, scale)  # head
        c.poly([(0.26, 0.24), (0.10, 0.30), (0.28, 0.32)], shade(scale, 0.85))  # snout
        c.poly([(0.40, 0.18), (0.46, 0.06), (0.48, 0.20)], belly)  # horn
        c.circle(0.34, 0.22, 0.03, hexc("#f2d23c"))
        c.circle(0.34, 0.22, 0.012, (20, 14, 10, 255))
    return draw


def skeleton():
    bone, dark = hexc("#e6dcc4"), (28, 22, 18, 255)

    def draw(c):
        c.ellipse(0.24, 0.88, 0.76, 0.96, (0, 0, 0, 70))
        c.line([(0.44, 0.62), (0.40, 0.92)], bone, 0.05)  # legs
        c.line([(0.56, 0.62), (0.60, 0.92)], shade(bone, 0.85), 0.05)
        c.ellipse(0.38, 0.56, 0.62, 0.66, shade(bone, 0.9))  # pelvis
        c.line([(0.50, 0.36), (0.50, 0.60)], bone, 0.05)  # spine
        for y in (0.40, 0.46, 0.52):  # ribs
            c.line([(0.38, y), (0.62, y)], bone, 0.035)
        c.line([(0.38, 0.38), (0.24, 0.62)], bone, 0.04)  # arms
        c.line([(0.62, 0.38), (0.74, 0.58)], shade(bone, 0.85), 0.04)
        _sword(c, (0.74, 0.62), (0.92, 0.24), blade="#8a8f96", guard="#5a4a3a")
        c.ellipse(0.36, 0.10, 0.64, 0.36, bone)  # skull
        c.ellipse(0.50, 0.10, 0.64, 0.36, shade(bone, 0.85))
        c.circle(0.44, 0.22, 0.04, dark)
        c.circle(0.56, 0.22, 0.04, dark)
        c.rect(0.44, 0.30, 0.56, 0.34, dark)
    return draw


def troll():
    skin, cloth = hexc("#7d8a6a"), hexc("#6a4a2e")

    def draw(c):
        c.ellipse(0.14, 0.88, 0.86, 0.97, (0, 0, 0, 70))
        c.rect(0.32, 0.76, 0.44, 0.92, shade(skin, 0.75))  # legs
        c.rect(0.56, 0.76, 0.68, 0.92, shade(skin, 0.75))
        c.ellipse(0.16, 0.30, 0.84, 0.84, skin)  # hulking body
        c.ellipse(0.50, 0.30, 0.84, 0.84, shade(skin, 0.82))
        c.rect(0.24, 0.62, 0.76, 0.78, cloth)  # loincloth
        c.line([(0.20, 0.44), (0.10, 0.74)], skin, 0.09)  # arms
        c.line([(0.80, 0.44), (0.88, 0.66)], shade(skin, 0.82), 0.09)
        c.line([(0.88, 0.70), (0.96, 0.30)], hexc("#5a3b1f"), 0.07)  # club
        c.circle(0.96, 0.26, 0.07, hexc("#6b4426"))
        c.circle(0.50, 0.24, 0.16, skin)  # small head
        c.ellipse(0.42, 0.26, 0.58, 0.36, shade(skin, 0.82))
        c.circle(0.45, 0.22, 0.025, (20, 14, 10, 255))
        c.circle(0.55, 0.22, 0.025, (20, 14, 10, 255))
        c.poly([(0.44, 0.33), (0.46, 0.38), (0.48, 0.33)], hexc("#f0ead8"))  # tusks
        c.poly([(0.52, 0.33), (0.54, 0.38), (0.56, 0.33)], hexc("#f0ead8"))
    return draw


def bandit():
    base = npc("#4a3a2e", skin="#d0a07a", hat=_hood, prop=_dagger)

    def draw(c):
        base(c)
        c.rect(0.38, 0.38, 0.62, 0.44, hexc("#2a2420"))  # face mask
    return draw


def _hood(c):
    hood = hexc("#3a302a")
    c.poly([(0.32, 0.36), (0.36, 0.18), (0.50, 0.12), (0.64, 0.18), (0.68, 0.36), (0.62, 0.26), (0.38, 0.26)], hood)


def _dagger(c):
    _sword(c, (0.72, 0.74), (0.86, 0.48), blade="#c9ced6", guard="#5a4a3a")
