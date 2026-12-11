"""Quests (The Hen Thief)"""

from .core import hexc, shade
from .basics import chicken


def _footprints(c, pts, mud):
    for x, y in pts:
        c.ellipse(x, y, x + 0.07, y + 0.10, mud)
        c.circle(x + 0.035, y - 0.02, 0.018, mud)


def quest_hen_thief():
    """Quest icon: a hen looking back at a trail of small muddy footprints."""
    hen = chicken()

    def draw(c):
        _footprints(c, [(0.62, 0.84), (0.76, 0.72), (0.66, 0.58), (0.82, 0.46)], hexc("#6b4a2a"))
        hen(c)
    return draw


def follow_feathers():
    """Quest node: a hedge gap with a trail of feathers leading through it."""
    leaf, body = hexc("#3f6b3a"), hexc("#efe8da")

    def draw(c):
        c.ellipse(0.00, 0.20, 0.42, 0.80, leaf)
        c.ellipse(0.58, 0.20, 1.00, 0.80, leaf)
        c.ellipse(0.04, 0.26, 0.34, 0.60, shade(leaf, 1.25))
        c.ellipse(0.64, 0.26, 0.94, 0.60, shade(leaf, 1.25))
        c.ellipse(0.02, 0.78, 0.98, 0.98, hexc("#6b5a3c"))  # path
        for x, y, a in ((0.16, 0.86, 0.10), (0.40, 0.80, -0.08), (0.62, 0.72, 0.08), (0.50, 0.52, -0.06)):
            c.poly([(x, y), (x + 0.10, y - 0.06 + a), (x + 0.14, y - 0.02 + a), (x + 0.04, y + 0.03)], body)
            c.line([(x, y + 0.01), (x + 0.14, y - 0.03 + a)], hexc("#9c8f78"), 0.015)
    return draw


def hen_coop():
    """Quest node: a wooden hen coop with straw, a dish of shrimp bait in front."""
    wood, roof, straw = hexc("#8a5a32"), hexc("#a8413a"), hexc("#e0c060")

    def draw(c):
        c.ellipse(0.06, 0.86, 0.94, 0.97, (0, 0, 0, 60))
        c.rect(0.16, 0.38, 0.84, 0.88, wood)
        c.rect(0.50, 0.38, 0.84, 0.88, shade(wood, 0.8))
        for y in (0.50, 0.62, 0.74):
            c.line([(0.16, y), (0.84, y)], shade(wood, 0.6), 0.015)
        c.poly([(0.08, 0.40), (0.50, 0.10), (0.92, 0.40)], roof)
        c.poly([(0.50, 0.10), (0.92, 0.40), (0.50, 0.40)], shade(roof, 0.8))
        c.rect(0.38, 0.58, 0.58, 0.88, (30, 20, 12, 255))  # door
        c.ellipse(0.36, 0.80, 0.62, 0.90, straw)
        c.ellipse(0.66, 0.84, 0.96, 0.94, hexc("#8a8a90"))  # dish
        for x in (0.72, 0.80, 0.88):
            c.circle(x, 0.86, 0.03, hexc("#f08a6a"))  # shrimp
    return draw


def henhouse():
    """Odda's henhouse: the coop with straw spilling out and feathers in it."""
    wood, roof, straw = hexc("#8a5a32"), hexc("#d8a040"), hexc("#e0c060")

    def draw(c):
        c.ellipse(0.06, 0.86, 0.94, 0.97, (0, 0, 0, 60))
        c.rect(0.16, 0.38, 0.84, 0.88, wood)
        c.rect(0.50, 0.38, 0.84, 0.88, shade(wood, 0.8))
        c.poly([(0.08, 0.40), (0.50, 0.10), (0.92, 0.40)], roof)
        c.poly([(0.50, 0.10), (0.92, 0.40), (0.50, 0.40)], shade(roof, 0.8))
        c.rect(0.38, 0.58, 0.58, 0.88, (30, 20, 12, 255))
        c.ellipse(0.04, 0.80, 0.70, 0.94, straw)
        c.circle(0.48, 0.70, 0.07, hexc("#efe9de"))  # a hen in the doorway
        c.poly([(0.45, 0.62), (0.48, 0.60), (0.51, 0.62)], hexc("#d23b30"))
        for x, y in ((0.10, 0.84), (0.24, 0.82), (0.58, 0.86)):
            c.line([(x, y), (x + 0.08, y - 0.04)], hexc("#efe8da"), 0.03)
    return draw


def grubb():
    """Quest boss: a knee-high goblin with a sack of stolen hens over his shoulder."""
    skin, cloth, sack = hexc("#7aae48"), hexc("#6a4a2a"), hexc("#c8a878")

    def draw(c):
        c.ellipse(0.24, 0.88, 0.76, 0.96, (0, 0, 0, 70))
        c.ellipse(0.50, 0.24, 0.96, 0.74, sack)  # sack behind
        c.ellipse(0.62, 0.30, 0.90, 0.62, shade(sack, 1.12))
        c.line([(0.66, 0.24), (0.58, 0.18)], hexc("#efe8da"), 0.04)  # feather poking out
        c.rect(0.36, 0.82, 0.44, 0.92, shade(skin, 0.7))
        c.rect(0.52, 0.82, 0.60, 0.92, shade(skin, 0.7))
        c.poly([(0.28, 0.86), (0.34, 0.60), (0.62, 0.60), (0.68, 0.86)], cloth)
        c.poly([(0.20, 0.38), (0.06, 0.28), (0.24, 0.48)], skin)  # ears
        c.poly([(0.70, 0.38), (0.84, 0.28), (0.66, 0.48)], skin)
        c.circle(0.46, 0.46, 0.20, skin)  # head
        c.circle(0.39, 0.44, 0.05, hexc("#f2d23c"))
        c.circle(0.54, 0.44, 0.05, hexc("#f2d23c"))
        c.circle(0.40, 0.45, 0.022, (20, 14, 10, 255))
        c.circle(0.53, 0.45, 0.022, (20, 14, 10, 255))
        c.line([(0.38, 0.56), (0.54, 0.56)], shade(skin, 0.45), 0.02)
        c.poly([(0.44, 0.56), (0.46, 0.60), (0.48, 0.56)], hexc("#f0ead8"))  # the lucky tooth
        c.line([(0.62, 0.66), (0.70, 0.40)], skin, 0.05)  # arm holding the sack
    return draw


def grubbs_tooth():
    """Grubb's Lucky Tooth: one tooth on a leather cord."""
    cord, tooth = hexc("#7a5130"), hexc("#f0ead8")

    def draw(c):
        c.line([(0.20, 0.12), (0.30, 0.42), (0.50, 0.56), (0.70, 0.42), (0.80, 0.12)], cord, 0.04)
        c.poly([(0.40, 0.54), (0.60, 0.54), (0.56, 0.78), (0.50, 0.92), (0.44, 0.78)], tooth)
        c.poly([(0.50, 0.54), (0.60, 0.54), (0.56, 0.78), (0.50, 0.92)], shade(tooth, 0.82))
        c.circle(0.50, 0.54, 0.04, shade(cord, 0.8))
    return draw


def portrait(skin, hair, cloth, scarf=None, cap=None, hat=None, glow=None, beard=False):
    """Quest NPC portrait: head and shoulders facing the viewer."""
    skin, hair, cloth = hexc(skin), hexc(hair), hexc(cloth)

    def draw(c):
        c.poly([(0.10, 1.00), (0.18, 0.72), (0.82, 0.72), (0.90, 1.00)], cloth)
        c.poly([(0.50, 0.72), (0.82, 0.72), (0.90, 1.00), (0.50, 1.00)], shade(cloth, 0.8))
        c.rect(0.42, 0.60, 0.58, 0.74, shade(skin, 0.85))  # neck
        if scarf:
            c.ellipse(0.20, 0.14, 0.80, 0.70, hexc(scarf))  # headscarf behind the face
        else:
            c.ellipse(0.24, 0.14, 0.76, 0.58, hair)
        c.ellipse(0.30, 0.22, 0.70, 0.66, skin)
        c.ellipse(0.50, 0.22, 0.70, 0.66, shade(skin, 0.9))
        if scarf:
            c.poly([(0.28, 0.32), (0.34, 0.16), (0.66, 0.16), (0.72, 0.32)], hexc(scarf))
            c.rect(0.30, 0.26, 0.70, 0.30, shade(hexc(scarf), 0.75))
        else:
            c.poly([(0.28, 0.36), (0.34, 0.18), (0.66, 0.18), (0.72, 0.36)], hair)
        if cap:
            c.poly([(0.26, 0.26), (0.32, 0.10), (0.68, 0.10), (0.74, 0.26)], hexc(cap))
            c.rect(0.22, 0.24, 0.62, 0.30, shade(hexc(cap), 0.75))
        if hat:
            c.rect(0.18, 0.18, 0.82, 0.24, hexc(hat))
            c.poly([(0.30, 0.20), (0.36, 0.02), (0.64, 0.02), (0.70, 0.20)], hexc(hat))
        eye = hexc(glow) if glow else (20, 14, 10, 255)
        c.circle(0.42, 0.42, 0.03, eye)
        c.circle(0.58, 0.42, 0.03, eye)
        c.line([(0.44, 0.54), (0.56, 0.54)], shade(skin, 0.6), 0.02)
        if beard:
            c.poly([(0.34, 0.52), (0.66, 0.52), (0.60, 0.68), (0.50, 0.72), (0.40, 0.68)], hair)
    return draw
