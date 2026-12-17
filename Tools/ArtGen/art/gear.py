"""Gear and higher monsters"""

from .core import hexc, shade
from .basics import _sword
from .shop import METALS
from .thieving import npc


# Smithed gear metals, one per armour tier: the tool tiers plus the gear-only ones (no shop tool).
GEAR_METALS = {"copper": "#d06a3c", **METALS, "titanium": "#b8b2a6", "starforged": "#3f9fd8", "aurorite": "#8ff0b0", "astralite": "#5a5ab8"}


def gear_sword(metal):
    def draw(c):
        _sword(c, (0.20, 0.82), (0.84, 0.16), blade=metal)
    return draw


def wooden_sword():
    """Tier 0 Melee: a carved practice sword, pale wood, a cross-bar guard and a cloth-wrapped grip."""
    def draw(c):
        w = hexc("#c2a070")
        c.line([(0.20, 0.82), (0.32, 0.70)], hexc("#7a5130"), 0.09)  # grip
        c.line([(0.38, 0.64), (0.84, 0.16)], shade(w, 0.6), 0.13)  # blade
        c.line([(0.38, 0.64), (0.84, 0.16)], w, 0.09)
        c.line([(0.42, 0.58), (0.80, 0.20)], shade(w, 1.25), 0.02)  # grain
        c.line([(0.24, 0.58), (0.44, 0.78)], shade(w, 0.55), 0.08)  # guard
        c.circle(0.18, 0.84, 0.045, hexc("#7a5130"))  # pommel
    return draw


def _plate_palette(metal):
    m = hexc(metal)
    return m, shade(m, 1.45), shade(m, 0.78), shade(m, 0.58)


def gear_helmet(metal):
    """Great helm with a T visor, breathing holes, centre ridge, rivets, flared rim and a red plume."""
    m, hi, lo, dk = _plate_palette(metal)
    ink, red = (28, 22, 18, 255), hexc("#c2483f")

    def draw(c):
        c.poly([(0.46, 0.12), (0.56, -0.02), (0.86, 0.04), (0.92, 0.20), (0.70, 0.14), (0.54, 0.16)], red)  # plume
        c.poly([(0.56, 0.08), (0.86, 0.06), (0.90, 0.18), (0.70, 0.12)], shade(red, 0.75))
        c.ellipse(0.18, 0.10, 0.82, 0.62, m)  # dome
        c.rect(0.18, 0.36, 0.82, 0.86, m)
        c.ellipse(0.50, 0.10, 0.82, 0.62, lo)
        c.rect(0.50, 0.36, 0.82, 0.86, lo)
        c.poly([(0.18, 0.80), (0.82, 0.80), (0.76, 0.90), (0.24, 0.90)], dk)  # flared rim
        c.line([(0.50, 0.08), (0.50, 0.86)], hi, 0.04)  # ridge
        c.line([(0.52, 0.10), (0.52, 0.86)], dk, 0.015)
        c.rect(0.24, 0.42, 0.76, 0.50, ink)  # eye slit
        c.rect(0.46, 0.42, 0.54, 0.70, ink)  # breath slot
        for x in (0.30, 0.36):
            for y in (0.60, 0.68):
                c.rect(x, y, x + 0.03, y + 0.03, ink)  # breathing holes
        c.ellipse(0.26, 0.16, 0.40, 0.32, hi)  # shine
        for x, y in ((0.24, 0.56), (0.24, 0.74), (0.76, 0.56), (0.76, 0.74)):
            c.circle(x, y, 0.022, hi)  # rivets
    return draw


def gear_shield(metal, face=None, boss=None):
    m = hexc(metal)
    face = hexc(face) if face else shade(m, 0.85)
    boss = hexc(boss) if boss else shade(m, 1.3)

    def draw(c):
        c.poly([(0.16, 0.14), (0.84, 0.14), (0.82, 0.54), (0.50, 0.92), (0.18, 0.54)], m)
        c.poly([(0.22, 0.20), (0.78, 0.20), (0.76, 0.52), (0.50, 0.84), (0.24, 0.52)], face)
        c.poly([(0.50, 0.20), (0.78, 0.20), (0.76, 0.52), (0.50, 0.84)], shade(face, 0.8))
        c.circle(0.50, 0.44, 0.09, boss)
        c.circle(0.47, 0.41, 0.03, shade(boss, 1.4))
    return draw


def gear_platelegs(metal):
    """Hip plate with a belt and buckle, thigh plates, round knee cops, greaves and pointed feet."""
    m, hi, lo, dk = _plate_palette(metal)

    def draw(c):
        c.rect(0.22, 0.10, 0.78, 0.30, m)  # hip plate
        c.rect(0.50, 0.10, 0.78, 0.30, lo)
        c.rect(0.22, 0.10, 0.78, 0.16, hexc("#6b4426"))  # belt
        c.rect(0.46, 0.09, 0.54, 0.17, hexc("#d9a83f"))  # buckle
        for side in (0, 1):
            f = (lambda pts: pts) if side == 0 else (lambda pts: [(1 - x, y) for x, y in pts])
            col = m if side == 0 else lo
            c.poly(f([(0.24, 0.30), (0.46, 0.30), (0.45, 0.54), (0.27, 0.54)]), col)  # thigh
            c.poly(f([(0.28, 0.60), (0.44, 0.60), (0.43, 0.84), (0.29, 0.84)]), col)  # greave
            kx = 0.36 if side == 0 else 0.64
            c.circle(kx, 0.57, 0.075, dk)  # knee cop
            c.circle(kx, 0.56, 0.06, col)
            c.circle(kx - 0.02, 0.54, 0.025, hi)
            c.poly(f([(0.28, 0.84), (0.44, 0.84), (0.44, 0.92), (0.14, 0.92), (0.20, 0.86)]), dk if side else lo)  # foot
        c.line([(0.48, 0.30), (0.50, 0.40), (0.52, 0.30)], (28, 22, 18, 255), 0.02)  # crotch seam
        c.line([(0.31, 0.32), (0.31, 0.50)], hi, 0.025)
        c.line([(0.32, 0.64), (0.32, 0.80)], hi, 0.025)
    return draw


def gear_platebody(metal):
    """Cuirass: domed pauldrons, a dark neck opening, ridged chest and two fauld bands."""
    m, hi, lo, dk = _plate_palette(metal)

    def draw(c):
        c.ellipse(0.06, 0.14, 0.40, 0.46, m)  # pauldrons
        c.ellipse(0.60, 0.14, 0.94, 0.46, lo)
        c.ellipse(0.06, 0.32, 0.40, 0.48, dk)
        c.ellipse(0.60, 0.32, 0.94, 0.48, dk)
        c.ellipse(0.12, 0.18, 0.24, 0.28, hi)
        c.poly([(0.26, 0.18), (0.74, 0.18), (0.76, 0.64), (0.24, 0.64)], m)  # torso
        c.poly([(0.50, 0.18), (0.74, 0.18), (0.76, 0.64), (0.50, 0.64)], lo)
        c.poly([(0.38, 0.14), (0.62, 0.14), (0.58, 0.24), (0.42, 0.24)], (28, 22, 18, 255))  # neck
        c.line([(0.50, 0.26), (0.50, 0.62)], hi, 0.035)  # ridge
        c.poly([(0.30, 0.26), (0.42, 0.28), (0.40, 0.46), (0.30, 0.44)], hi)  # shine
        c.poly([(0.24, 0.64), (0.76, 0.64), (0.78, 0.76), (0.22, 0.76)], dk)  # fauld
        c.poly([(0.24, 0.64), (0.50, 0.64), (0.50, 0.76), (0.22, 0.76)], lo)
        c.poly([(0.22, 0.76), (0.78, 0.76), (0.80, 0.88), (0.20, 0.88)], lo)
        c.poly([(0.22, 0.76), (0.50, 0.76), (0.50, 0.88), (0.20, 0.88)], m)
        c.line([(0.26, 0.64), (0.74, 0.64)], dk, 0.025)
    return draw


def bone_helmet():
    ivory = hexc("#e6dcc4")

    def draw(c):
        c.ellipse(0.18, 0.18, 0.82, 0.82, ivory)  # skull dome
        c.rect(0.18, 0.50, 0.82, 0.80, ivory)
        c.ellipse(0.50, 0.18, 0.82, 0.82, shade(ivory, 0.82))
        c.rect(0.50, 0.50, 0.82, 0.80, shade(ivory, 0.82))
        c.ellipse(0.28, 0.46, 0.44, 0.62, (28, 22, 18, 255))  # eye sockets
        c.ellipse(0.56, 0.46, 0.72, 0.62, (28, 22, 18, 255))
        for x in (0.34, 0.44, 0.54, 0.64):  # teeth
            c.rect(x, 0.72, x + 0.06, 0.82, shade(ivory, 1.1))
        c.poly([(0.16, 0.30), (0.04, 0.10), (0.26, 0.24)], shade(ivory, 0.9))  # horns
        c.poly([(0.84, 0.30), (0.96, 0.10), (0.74, 0.24)], shade(ivory, 0.75))
    return draw


def troll_club():
    wood = hexc("#7a5130")

    def draw(c):
        c.line([(0.20, 0.86), (0.46, 0.50)], shade(wood, 0.85), 0.08)  # handle
        c.circle(0.20, 0.86, 0.05, hexc("#4a3423"))
        c.poly([(0.40, 0.56), (0.52, 0.30), (0.70, 0.12), (0.88, 0.24), (0.80, 0.44), (0.56, 0.62)], wood)
        c.poly([(0.70, 0.12), (0.88, 0.24), (0.80, 0.44), (0.62, 0.48)], shade(wood, 0.75))
        for x, y in ((0.58, 0.30), (0.72, 0.22), (0.66, 0.44), (0.80, 0.36)):  # spikes
            c.poly([(x - 0.04, y), (x, y - 0.08), (x + 0.04, y)], hexc("#c9ced6"))
        c.line([(0.40, 0.56), (0.56, 0.62)], hexc("#4a3423"), 0.03)  # strap
    return draw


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
