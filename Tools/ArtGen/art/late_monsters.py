"""Fish, late monsters and their gear"""

from .core import hexc, shade
from .basics import _sword
from .gear import gear_platebody


def fish(body, belly, fin, cooked=False, spots=None, stripes=None):
    """A fish lying left-to-right; cooked ones are browned with grill marks."""
    body, belly, fin = hexc(body), hexc(belly), hexc(fin)
    if cooked:
        body, belly, fin = shade(body, 0.72), shade(belly, 0.8), shade(fin, 0.7)

    def draw(c):
        c.poly([(0.74, 0.50), (0.94, 0.30), (0.90, 0.50), (0.94, 0.70)], fin)  # tail
        c.ellipse(0.10, 0.32, 0.80, 0.70, body)
        c.ellipse(0.16, 0.50, 0.76, 0.70, belly)
        c.poly([(0.36, 0.34), (0.48, 0.20), (0.60, 0.34)], fin)  # dorsal fin
        c.poly([(0.40, 0.58), (0.50, 0.74), (0.54, 0.60)], shade(fin, 0.85))
        if stripes:  # dark bars across the back (perch, mackerel)
            for x in (0.30, 0.42, 0.54, 0.66):
                c.line([(x, 0.36), (x + 0.03, 0.52)], hexc(stripes), 0.03)
        if spots:
            for x, y in ((0.40, 0.42), (0.52, 0.46), (0.62, 0.40), (0.30, 0.46)):
                c.circle(x, y, 0.025, hexc(spots))
        c.circle(0.22, 0.44, 0.04, hexc("#f4efe6"))
        c.circle(0.215, 0.44, 0.02, (20, 14, 10, 255))
        c.line([(0.14, 0.54), (0.20, 0.55)], shade(body, 0.55), 0.015)  # mouth
        if cooked:
            for x in (0.36, 0.48, 0.60):
                c.line([(x, 0.34), (x - 0.06, 0.66)], (60, 34, 18, 255), 0.025)
    return draw


def fish_spot(water, fishc, foam="#bfe2f0"):
    """Fishing spot with a fish leaping out (colour per catch)."""
    water, foam, fishc = hexc(water), hexc(foam), hexc(fishc)

    def draw(c):
        c.ellipse(0.04, 0.40, 0.96, 0.94, shade(water, 0.7))
        c.ellipse(0.06, 0.40, 0.94, 0.90, water)
        c.ellipse(0.20, 0.50, 0.80, 0.80, shade(water, 1.15))
        c.ellipse(0.30, 0.56, 0.70, 0.74, water)
        c.ellipse(0.40, 0.60, 0.60, 0.70, shade(water, 1.25))
        for x, y, r in [(0.26, 0.30, 0.04), (0.34, 0.20, 0.03), (0.72, 0.26, 0.035), (0.66, 0.14, 0.025)]:
            c.circle(x, y, r, foam)
        c.ellipse(0.38, 0.26, 0.66, 0.42, fishc)  # leaping fish
        c.poly([(0.64, 0.34), (0.76, 0.24), (0.74, 0.44)], shade(fishc, 0.8))
        c.circle(0.43, 0.32, 0.018, (20, 14, 10, 255))
    return draw


def golem_helm():
    stone, glow = hexc("#7d776e"), hexc("#f2a33c")

    def draw(c):
        c.rect(0.18, 0.18, 0.82, 0.84, stone)
        c.rect(0.50, 0.18, 0.82, 0.84, shade(stone, 0.8))
        c.rect(0.18, 0.18, 0.82, 0.28, shade(stone, 1.2))
        c.rect(0.28, 0.46, 0.44, 0.56, glow)  # glowing eyes
        c.rect(0.56, 0.46, 0.72, 0.56, glow)
        c.line([(0.30, 0.30), (0.40, 0.40), (0.36, 0.70)], shade(stone, 0.55), 0.025)  # cracks
        c.line([(0.70, 0.66), (0.62, 0.78)], shade(stone, 0.55), 0.025)
    return draw


def wraith_blade():
    def draw(c):
        _sword(c, (0.20, 0.82), (0.86, 0.14), blade="#8fd6c2", guard="#3a3046", grip="#2a2230")
        for x, y in ((0.60, 0.30), (0.70, 0.22), (0.50, 0.42)):
            c.circle(x + 0.06, y + 0.04, 0.025, hexc("#c8fff0", 180))  # wisps
    return draw


def frostplate():
    base = gear_platebody("#a9d8f0")

    def draw(c):
        base(c)
        for x, y in ((0.20, 0.22), (0.80, 0.22), (0.50, 0.60)):  # ice crystals
            c.poly([(x, y - 0.08), (x + 0.04, y), (x, y + 0.08), (x - 0.04, y)], hexc("#eafaff"))
    return draw


def drakefang():
    def draw(c):
        c.line([(0.18, 0.84), (0.34, 0.66)], hexc("#5a2a22"), 0.07)  # grip
        c.circle(0.18, 0.84, 0.05, hexc("#c9a13a"))
        c.line([(0.26, 0.60), (0.42, 0.76)], hexc("#c9a13a"), 0.06)  # guard
        c.poly([(0.32, 0.64), (0.40, 0.70), (0.88, 0.12), (0.70, 0.22)], hexc("#efe6d2"))  # curved fang blade
        c.poly([(0.40, 0.70), (0.88, 0.12), (0.62, 0.42)], hexc("#c9bca4"))
        c.line([(0.40, 0.62), (0.74, 0.24)], hexc("#d23b30"), 0.02)  # blood groove
    return draw


def stone_golem():
    stone, glow = hexc("#7d776e"), hexc("#f2a33c")

    def draw(c):
        c.ellipse(0.10, 0.88, 0.90, 0.97, (0, 0, 0, 70))
        c.rect(0.28, 0.72, 0.44, 0.92, shade(stone, 0.75))  # legs
        c.rect(0.56, 0.72, 0.72, 0.92, shade(stone, 0.75))
        c.rect(0.20, 0.34, 0.80, 0.76, stone)  # body block
        c.rect(0.50, 0.34, 0.80, 0.76, shade(stone, 0.82))
        c.rect(0.06, 0.38, 0.20, 0.74, shade(stone, 0.9))  # arms
        c.rect(0.80, 0.38, 0.94, 0.74, shade(stone, 0.7))
        c.rect(0.34, 0.12, 0.66, 0.36, stone)  # head
        c.rect(0.40, 0.20, 0.47, 0.26, glow)
        c.rect(0.53, 0.20, 0.60, 0.26, glow)
        c.circle(0.50, 0.52, 0.06, glow)  # core
        c.line([(0.30, 0.42), (0.40, 0.60)], shade(stone, 0.55), 0.02)
    return draw


def wraith():
    cloak, glow = hexc("#3a3046"), hexc("#8fd6c2")

    def draw(c):
        c.ellipse(0.24, 0.88, 0.76, 0.96, (0, 0, 0, 50))
        c.poly([(0.30, 0.20), (0.70, 0.20), (0.80, 0.86), (0.66, 0.78), (0.56, 0.90), (0.44, 0.78), (0.32, 0.90), (0.20, 0.86)], cloak)
        c.poly([(0.50, 0.20), (0.70, 0.20), (0.80, 0.86), (0.66, 0.78), (0.56, 0.90), (0.50, 0.82)], shade(cloak, 0.75))
        c.ellipse(0.32, 0.10, 0.68, 0.44, cloak)  # hood
        c.ellipse(0.38, 0.18, 0.62, 0.42, (14, 10, 18, 255))
        c.circle(0.45, 0.30, 0.03, glow)
        c.circle(0.55, 0.30, 0.03, glow)
        c.line([(0.30, 0.44), (0.12, 0.60)], shade(cloak, 0.9), 0.06)  # reaching arms
        c.line([(0.70, 0.44), (0.88, 0.58)], shade(cloak, 0.7), 0.06)
        c.circle(0.11, 0.61, 0.035, hexc("#c8d0d4"))
        c.circle(0.89, 0.59, 0.035, hexc("#c8d0d4"))
    return draw


def reaper():
    """The Reaper (Characters): a hooded black robe, a skull in the hood, a scythe held upright."""
    robe, bone, wood, steel = hexc("#2a2430"), hexc("#e6dcc4"), hexc("#6a4a2e"), hexc("#b8c0c8")

    def draw(c):
        c.ellipse(0.20, 0.88, 0.80, 0.97, (0, 0, 0, 70))
        c.line([(0.78, 0.94), (0.70, 0.08)], wood, 0.045)  # scythe shaft, behind him
        c.poly([(0.70, 0.08), (0.74, 0.14), (0.52, 0.16), (0.30, 0.26), (0.40, 0.16), (0.56, 0.08)], steel)  # blade
        c.poly([(0.70, 0.08), (0.74, 0.14), (0.56, 0.14), (0.62, 0.09)], shade(steel, 1.3))
        c.poly([(0.34, 0.26), (0.62, 0.26), (0.74, 0.92), (0.60, 0.86), (0.50, 0.94), (0.40, 0.86), (0.24, 0.92)], robe)
        c.poly([(0.50, 0.26), (0.62, 0.26), (0.74, 0.92), (0.60, 0.86), (0.50, 0.94)], shade(robe, 0.7))
        c.ellipse(0.32, 0.14, 0.66, 0.50, robe)  # hood
        c.ellipse(0.50, 0.14, 0.66, 0.50, shade(robe, 0.75))
        c.ellipse(0.38, 0.22, 0.60, 0.46, (12, 9, 14, 255))
        c.ellipse(0.41, 0.25, 0.57, 0.43, bone)  # skull
        c.circle(0.455, 0.32, 0.025, (20, 14, 18, 255))
        c.circle(0.525, 0.32, 0.025, (20, 14, 18, 255))
        c.rect(0.46, 0.38, 0.52, 0.41, (20, 14, 18, 255))
        c.line([(0.58, 0.44), (0.72, 0.52)], shade(robe, 0.85), 0.07)  # sleeve to the shaft
        c.circle(0.73, 0.52, 0.035, bone)  # bony hand
        c.line([(0.40, 0.44), (0.30, 0.62)], robe, 0.07)
        c.circle(0.30, 0.63, 0.03, bone)
    return draw


def frost_giant():
    skin, beard, cloth = hexc("#8fb6d0"), hexc("#eef6fb"), hexc("#4a5f7a")

    def draw(c):
        c.ellipse(0.12, 0.88, 0.88, 0.97, (0, 0, 0, 70))
        c.rect(0.32, 0.74, 0.46, 0.92, cloth)
        c.rect(0.54, 0.74, 0.68, 0.92, shade(cloth, 0.8))
        c.poly([(0.20, 0.40), (0.80, 0.40), (0.74, 0.78), (0.26, 0.78)], skin)  # torso
        c.poly([(0.50, 0.40), (0.80, 0.40), (0.74, 0.78), (0.50, 0.78)], shade(skin, 0.82))
        c.rect(0.26, 0.64, 0.74, 0.76, cloth)  # belt kilt
        c.line([(0.22, 0.44), (0.10, 0.72)], skin, 0.09)
        c.line([(0.78, 0.44), (0.90, 0.70)], shade(skin, 0.82), 0.09)
        c.circle(0.50, 0.26, 0.15, skin)  # head
        c.poly([(0.38, 0.30), (0.62, 0.30), (0.56, 0.52), (0.50, 0.56), (0.44, 0.52)], beard)
        c.circle(0.45, 0.24, 0.022, (20, 14, 10, 255))
        c.circle(0.55, 0.24, 0.022, (20, 14, 10, 255))
        for x in (0.40, 0.50, 0.60):  # ice crown
            c.poly([(x - 0.04, 0.14), (x, 0.02), (x + 0.04, 0.14)], beard)
    return draw


def elder_drake():
    scale, belly, wing = hexc("#8a2f2a"), hexc("#d9a64a"), hexc("#5a1f1c")

    def draw(c):
        c.ellipse(0.10, 0.88, 0.90, 0.97, (0, 0, 0, 70))
        c.poly([(0.46, 0.40), (0.02, 0.06), (0.10, 0.40), (0.00, 0.46), (0.30, 0.62)], wing)
        c.poly([(0.58, 0.40), (0.98, 0.04), (0.92, 0.40), (1.00, 0.46), (0.72, 0.62)], shade(wing, 0.8))
        c.line([(0.66, 0.80), (0.88, 0.86), (0.98, 0.70)], scale, 0.07)
        c.ellipse(0.24, 0.44, 0.76, 0.88, scale)
        c.ellipse(0.34, 0.56, 0.66, 0.86, belly)
        c.rect(0.32, 0.80, 0.42, 0.93, shade(scale, 0.7))
        c.rect(0.58, 0.80, 0.68, 0.93, shade(scale, 0.7))
        c.line([(0.48, 0.50), (0.36, 0.26)], scale, 0.12)  # neck
        c.ellipse(0.16, 0.10, 0.48, 0.32, scale)  # head
        c.poly([(0.18, 0.20), (0.02, 0.26), (0.20, 0.30)], shade(scale, 0.85))  # snout
        for x in (0.30, 0.40):
            c.poly([(x, 0.14), (x + 0.06, 0.00), (x + 0.08, 0.14)], belly)  # horns
        c.circle(0.28, 0.18, 0.03, hexc("#f2d23c"))
        c.circle(0.28, 0.18, 0.012, (20, 14, 10, 255))
        c.poly([(0.04, 0.27), (0.10, 0.31), (0.06, 0.34)], hexc("#ff8a2a"))  # ember breath
    return draw


def rift_stalker():
    """Astral Rift: a lean, long-limbed hunter of void-black hide, its edges flickering violet, with a rift on its back."""
    hide, edge, glow = hexc("#241a3a"), hexc("#7a4ad8"), hexc("#7ff0e0")

    def draw(c):
        c.ellipse(0.10, 0.88, 0.90, 0.97, (0, 0, 0, 70))
        c.line([(0.78, 0.58), (0.94, 0.40), (0.98, 0.20)], shade(hide, 1.2), 0.05)  # whip tail
        c.circle(0.98, 0.19, 0.03, glow)
        for x0, x1 in ((0.28, 0.20), (0.40, 0.36), (0.62, 0.66), (0.74, 0.82)):  # four thin legs
            c.line([(x0, 0.62), (x1, 0.92)], shade(hide, 0.8), 0.05)
        c.ellipse(0.20, 0.44, 0.84, 0.70, hide)  # body
        c.ellipse(0.24, 0.44, 0.80, 0.52, edge)  # violet ridge
        c.poly([(0.40, 0.46), (0.48, 0.34), (0.56, 0.46)], glow)  # the rift on its back
        c.poly([(0.44, 0.46), (0.48, 0.38), (0.52, 0.46)], hexc("#f4fffc"))
        c.line([(0.28, 0.52), (0.18, 0.36)], hide, 0.10)  # neck
        c.ellipse(0.02, 0.22, 0.30, 0.42, hide)  # head
        c.poly([(0.06, 0.24), (0.10, 0.10), (0.14, 0.24)], edge)  # ears
        c.poly([(0.18, 0.24), (0.24, 0.10), (0.26, 0.24)], edge)
        c.circle(0.10, 0.31, 0.03, glow)  # eyes
        c.circle(0.20, 0.31, 0.03, glow)
        c.line([(0.06, 0.38), (0.20, 0.38)], hexc("#e6e0f4"), 0.02)  # fangs
        for x, y in ((0.34, 0.60), (0.56, 0.64), (0.70, 0.56)):  # flickering edges
            c.circle(x, y, 0.02, edge)
    return draw


def astral_titan():
    """Astral Rift: a giant of dark starstone, stars glittering in its body, a burning star for a heart."""
    stone, light, star = hexc("#2a2e52"), hexc("#4a5490"), hexc("#fff0c4")

    def draw(c):
        c.ellipse(0.10, 0.88, 0.90, 0.97, (0, 0, 0, 70))
        c.rect(0.30, 0.72, 0.44, 0.93, shade(stone, 0.85))  # legs
        c.rect(0.56, 0.72, 0.70, 0.93, shade(stone, 0.7))
        c.poly([(0.16, 0.30), (0.84, 0.30), (0.76, 0.76), (0.24, 0.76)], stone)  # torso
        c.poly([(0.50, 0.30), (0.84, 0.30), (0.76, 0.76), (0.50, 0.76)], shade(stone, 0.8))
        c.circle(0.16, 0.34, 0.10, light)  # shoulder boulders
        c.circle(0.84, 0.34, 0.10, shade(light, 0.8))
        c.line([(0.14, 0.40), (0.08, 0.74)], stone, 0.11)  # arms and fists
        c.line([(0.86, 0.40), (0.92, 0.72)], shade(stone, 0.8), 0.11)
        c.circle(0.08, 0.78, 0.07, light)
        c.circle(0.92, 0.76, 0.07, shade(light, 0.8))
        c.circle(0.50, 0.50, 0.09, hexc("#f0a040"))  # star heart
        c.circle(0.50, 0.50, 0.05, star)
        for x, y in ((0.30, 0.40), (0.64, 0.62), (0.36, 0.66), (0.70, 0.40), (0.24, 0.56)):  # stars in the stone
            c.circle(x, y, 0.016, star)
        c.ellipse(0.38, 0.10, 0.62, 0.32, stone)  # small head
        c.rect(0.42, 0.18, 0.58, 0.22, hexc("#7ff0e0"))  # glowing visor
        for x in (0.42, 0.50, 0.58):  # crown of shards
            c.poly([(x - 0.03, 0.12), (x, 0.02), (x + 0.03, 0.12)], light)
    return draw
