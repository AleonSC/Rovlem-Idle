"""Thieving"""

from .core import hexc, shade


def npc(cloth, skin="#e0b48e", hat=None, prop=None):
    """The bandit's body (gear.py), facing the viewer: tunic, head, a hat and a hand prop. The marks are townsfolk.py."""
    cloth, skin = hexc(cloth), hexc(skin)

    def draw(c):
        c.ellipse(0.22, 0.88, 0.78, 0.96, (0, 0, 0, 70))
        c.rect(0.38, 0.78, 0.46, 0.92, hexc("#4a3423"))
        c.rect(0.54, 0.78, 0.62, 0.92, hexc("#4a3423"))
        c.poly([(0.28, 0.84), (0.34, 0.48), (0.66, 0.48), (0.72, 0.84)], cloth)
        c.poly([(0.50, 0.48), (0.66, 0.48), (0.72, 0.84), (0.50, 0.84)], shade(cloth, 0.75))
        c.circle(0.50, 0.34, 0.15, skin)
        c.circle(0.44, 0.36, 0.02, (20, 14, 10, 255))
        c.circle(0.56, 0.36, 0.02, (20, 14, 10, 255))
        if hat:
            hat(c)
        if prop:
            prop(c)
    return draw


def icon_mask():
    """Thieving: a domino mask over a heap of coins."""
    gold, gold_d, gold_l = hexc("#e2b23f"), hexc("#a8781e"), hexc("#fff0a8")
    mask = hexc("#2a2230")

    def draw(c):
        c.poly([(0.08, 0.92), (0.22, 0.70), (0.40, 0.60), (0.60, 0.60), (0.78, 0.70), (0.92, 0.92)], gold_d)
        c.poly([(0.12, 0.88), (0.24, 0.70), (0.40, 0.62), (0.60, 0.62), (0.76, 0.70), (0.88, 0.88)], gold)
        for x, y in ((0.30, 0.74), (0.50, 0.66), (0.66, 0.76), (0.42, 0.84), (0.60, 0.88), (0.22, 0.86), (0.78, 0.86)):
            c.ellipse(x - 0.07, y - 0.03, x + 0.07, y + 0.03, gold_d)
            c.ellipse(x - 0.06, y - 0.035, x + 0.05, y + 0.01, gold_l)
        y = -0.02
        c.poly([(0.06, 0.24 + y), (0.50, 0.30 + y), (0.94, 0.24 + y), (0.88, 0.46 + y), (0.62, 0.50 + y), (0.50, 0.42 + y), (0.38, 0.50 + y), (0.12, 0.46 + y)], mask)
        c.ellipse(0.20, 0.32 + y, 0.40, 0.42 + y, hexc("#efe3cc"))
        c.ellipse(0.60, 0.32 + y, 0.80, 0.42 + y, hexc("#efe3cc"))
        c.circle(0.32, 0.37 + y, 0.03, mask)
        c.circle(0.68, 0.37 + y, 0.03, mask)
    return draw


def pet_ferret():
    fur, light = hexc("#c9a477"), hexc("#efe3cc")

    def draw(c):
        c.ellipse(0.10, 0.84, 0.90, 0.94, (0, 0, 0, 70))
        c.line([(0.20, 0.70), (0.06, 0.52)], shade(fur, 0.7), 0.08)  # tail
        c.ellipse(0.14, 0.52, 0.74, 0.86, fur)  # long body
        c.ellipse(0.22, 0.66, 0.66, 0.86, light)
        c.circle(0.72, 0.48, 0.17, fur)  # head
        c.ellipse(0.60, 0.42, 0.84, 0.54, hexc("#4a3423"))  # bandit mask
        c.circle(0.66, 0.47, 0.025, light)
        c.circle(0.78, 0.47, 0.025, light)
        c.circle(0.88, 0.54, 0.03, hexc("#2a1a12"))  # nose
        c.circle(0.62, 0.32, 0.05, shade(fur, 0.8))  # ear
        c.circle(0.56, 0.80, 0.07, hexc("#e2b23f"))  # stolen coin
    return draw


# ---- Thieving jobs beyond pickpockets: lockpicks, crowbar, chests, break-ins, heists ----

def chest(wood, band, gold=None, lock="#e2b23f"):
    """A locked chest seen from the front: lid, metal bands and a lock plate. gold: coins peeking out."""
    wood, band = hexc(wood), hexc(band)

    def draw(c):
        c.ellipse(0.08, 0.86, 0.92, 0.96, (0, 0, 0, 70))
        c.rect(0.12, 0.46, 0.88, 0.88, wood)
        c.rect(0.12, 0.74, 0.88, 0.88, shade(wood, 0.8))
        c.ellipse(0.12, 0.26, 0.88, 0.62, shade(wood, 1.15))  # the curved lid
        c.rect(0.12, 0.44, 0.88, 0.50, shade(wood, 0.6))
        if gold:
            for x in (0.30, 0.46, 0.62):
                c.circle(x, 0.46, 0.05, hexc(gold))
        for x in (0.22, 0.78):
            c.rect(x - 0.04, 0.28, x + 0.04, 0.88, band)
        c.rect(0.12, 0.62, 0.88, 0.66, band)
        c.rect(0.42, 0.52, 0.58, 0.72, hexc(lock))
        c.rect(0.48, 0.58, 0.52, 0.66, (30, 22, 16, 255))  # keyhole
    return draw


def building(wall, roof, door="#5a3b1f", windows=2, extra=None):
    """A building front: wall, pitched roof, door and lit windows. extra(c) adds the job's details."""
    wall, roof = hexc(wall), hexc(roof)

    def draw(c):
        c.ellipse(0.04, 0.86, 0.96, 0.96, (0, 0, 0, 70))
        c.rect(0.12, 0.42, 0.88, 0.90, wall)
        c.rect(0.50, 0.42, 0.88, 0.90, shade(wall, 0.85))
        c.poly([(0.06, 0.44), (0.50, 0.10), (0.94, 0.44)], roof)
        c.poly([(0.50, 0.10), (0.94, 0.44), (0.50, 0.44)], shade(roof, 0.8))
        c.rect(0.42, 0.64, 0.58, 0.90, hexc(door))
        c.circle(0.55, 0.78, 0.015, hexc("#e2b23f"))
        xs = (0.24, 0.76) if windows == 2 else (0.22, 0.50, 0.78)
        for x in xs:
            if windows == 3 and x == 0.50:
                continue
            c.rect(x - 0.07, 0.50, x + 0.07, 0.62, hexc("#f2d27a"))
            c.line([(x, 0.50), (x, 0.62)], shade(wall, 0.5), 0.015)
        if extra:
            extra(c)
    return draw


def _crates(c):
    for x0, y0, s in ((0.70, 0.72, 0.16), (0.04, 0.74, 0.14), (0.74, 0.58, 0.12)):
        c.rect(x0, y0, x0 + s, y0 + s, hexc("#a8763f"))
        c.line([(x0, y0), (x0 + s, y0 + s)], hexc("#6b4426"), 0.015)


def _gem_sign(c):
    """A dark shop board over the door, between the windows, with a big blue gem on it."""
    c.rect(0.33, 0.47, 0.67, 0.63, hexc("#e2b23f"))  # gold frame
    c.rect(0.35, 0.49, 0.65, 0.61, hexc("#2a2230"))
    c.poly([(0.42, 0.52), (0.58, 0.52), (0.62, 0.55), (0.50, 0.60), (0.38, 0.55)], hexc("#5aa8e0"))
    c.poly([(0.44, 0.52), (0.50, 0.52), (0.48, 0.55), (0.40, 0.55)], hexc("#cfeaff"))  # glint


def _banners(c):
    for x in (0.18, 0.82):
        c.line([(x, 0.40), (x, 0.12)], hexc("#4a3423"), 0.02)
        c.poly([(x, 0.12), (x + 0.10, 0.16), (x, 0.22)], hexc("#c2483f"))
    c.line([(0.66, 0.70), (0.70, 0.56)], hexc("#c9ced6"), 0.02)  # spears by the door
    c.line([(0.34, 0.70), (0.30, 0.56)], hexc("#c9ced6"), 0.02)


def _ivy(c):
    for x, y in ((0.14, 0.70), (0.18, 0.58), (0.84, 0.66), (0.86, 0.80), (0.16, 0.82)):
        c.circle(x, y, 0.04, hexc("#4f7a3a"))


def vault():
    """Heist: a round steel vault door with a wheel, in a stone wall, coins glinting at its foot."""
    stone, steel = hexc("#6a6672"), hexc("#a9b0ba")

    def draw(c):
        c.ellipse(0.04, 0.86, 0.96, 0.96, (0, 0, 0, 70))
        c.rect(0.06, 0.10, 0.94, 0.90, stone)
        for y in (0.30, 0.50, 0.70):
            c.line([(0.06, y), (0.94, y)], shade(stone, 0.8), 0.015)
        c.circle(0.50, 0.50, 0.34, shade(steel, 0.6))
        c.circle(0.50, 0.50, 0.30, steel)
        c.circle(0.50, 0.50, 0.12, shade(steel, 0.75))
        for a, b in (((0.50, 0.30), (0.50, 0.70)), ((0.30, 0.50), (0.70, 0.50)), ((0.36, 0.36), (0.64, 0.64)), ((0.36, 0.64), (0.64, 0.36))):
            c.line([a, b], shade(steel, 0.55), 0.025)
        c.circle(0.50, 0.50, 0.05, hexc("#e2b23f"))
        for x in (0.20, 0.30, 0.74):
            c.ellipse(x - 0.06, 0.84, x + 0.06, 0.90, hexc("#e2b23f"))
    return draw


def tower():
    """Heist: a wizard's tower, a tall stone cylinder with a pointed blue roof and a glowing window."""
    stone, roof = hexc("#8a8494"), hexc("#3a4a9a")

    def draw(c):
        c.ellipse(0.16, 0.88, 0.84, 0.97, (0, 0, 0, 70))
        c.rect(0.30, 0.30, 0.70, 0.92, stone)
        c.rect(0.50, 0.30, 0.70, 0.92, shade(stone, 0.8))
        for y in (0.44, 0.60, 0.76):
            c.line([(0.30, y), (0.70, y)], shade(stone, 0.7), 0.012)
        c.poly([(0.24, 0.32), (0.50, 0.00), (0.76, 0.32)], roof)
        c.poly([(0.50, 0.00), (0.76, 0.32), (0.50, 0.32)], shade(roof, 0.8))
        c.circle(0.52, 0.12, 0.025, hexc("#f2d23c"))
        c.ellipse(0.42, 0.40, 0.58, 0.54, hexc("#7fe3e0"))  # glowing window
        c.circle(0.50, 0.46, 0.02, hexc("#eafaff"))
        c.rect(0.43, 0.76, 0.57, 0.92, hexc("#3a2a1a"))
        for x, y in ((0.16, 0.30), (0.84, 0.40), (0.20, 0.60)):
            c.circle(x, y, 0.02, hexc("#cfe8ff"))  # sparkles of the wards
    return draw


def treasury():
    """Heist: the palace treasury, a domed vault building with columns, heaped with gold."""
    marble, gold = hexc("#e6e0d4"), hexc("#e2b23f")

    def draw(c):
        c.ellipse(0.04, 0.86, 0.96, 0.96, (0, 0, 0, 70))
        c.rect(0.10, 0.44, 0.90, 0.88, marble)
        c.ellipse(0.24, 0.16, 0.76, 0.56, gold)  # golden dome
        c.ellipse(0.24, 0.16, 0.50, 0.56, shade(gold, 1.2))
        c.rect(0.06, 0.40, 0.94, 0.46, shade(marble, 0.85))
        for x in (0.20, 0.36, 0.64, 0.80):
            c.rect(x - 0.04, 0.46, x + 0.04, 0.86, shade(marble, 0.9))
        c.rect(0.42, 0.62, 0.58, 0.88, hexc("#3a2a1a"))
        for x, y in ((0.46, 0.84), (0.54, 0.82), (0.50, 0.78)):
            c.circle(x, y, 0.035, gold)
        c.rect(0.06, 0.86, 0.94, 0.90, shade(marble, 0.7))
        c.poly([(0.48, 0.16), (0.50, 0.06), (0.52, 0.16)], gold)  # spire
    return draw


# ---- Stealth gear: unique finds from Thieving jobs, at least one per gear slot (Stealth.cs), shadowy tones with a hint of the mark ----
