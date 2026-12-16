"""Thieving"""

from .core import hexc, shade
from .basics import _sword


def npc(cloth, skin="#e0b48e", hat=None, prop=None):
    """Townsperson facing the viewer: tunic, head, a hat style and a hand prop."""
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


def _straw_hat(c):
    c.ellipse(0.24, 0.20, 0.76, 0.30, hexc("#d9b65a"))
    c.poly([(0.36, 0.24), (0.40, 0.12), (0.60, 0.12), (0.64, 0.24)], hexc("#e6c873"))
    c.rect(0.38, 0.20, 0.62, 0.23, hexc("#a8413a"))


def _pitchfork(c):
    c.line([(0.80, 0.92), (0.80, 0.22)], hexc("#7a5130"), 0.04)
    for x in (0.74, 0.80, 0.86):
        c.line([(x, 0.26), (x, 0.10)], hexc("#a9b0ba"), 0.025)
    c.line([(0.74, 0.26), (0.86, 0.26)], hexc("#a9b0ba"), 0.03)


def _sou_wester(c):
    c.poly([(0.30, 0.28), (0.36, 0.14), (0.64, 0.14), (0.70, 0.28)], hexc("#e2b23f"))
    c.ellipse(0.26, 0.24, 0.74, 0.32, shade(hexc("#e2b23f"), 0.8))


def _rod(c):
    c.line([(0.74, 0.86), (0.94, 0.10)], hexc("#7a5130"), 0.03)
    c.line([(0.94, 0.10), (0.94, 0.40)], hexc("#d8d8d8"), 0.012)


def _helmet(c):
    steel = hexc("#a9b0ba")
    c.poly([(0.33, 0.33), (0.36, 0.16), (0.50, 0.10), (0.64, 0.16), (0.67, 0.33)], steel)
    c.poly([(0.50, 0.10), (0.64, 0.16), (0.67, 0.33), (0.56, 0.33)], shade(steel, 0.75))
    c.rect(0.48, 0.28, 0.52, 0.42, steel)


def _spear(c):
    c.line([(0.82, 0.92), (0.82, 0.12)], hexc("#7a5130"), 0.035)
    c.poly([(0.82, 0.02), (0.77, 0.14), (0.87, 0.14)], hexc("#c9ced6"))


def _turban(c):
    c.ellipse(0.32, 0.14, 0.68, 0.30, hexc("#d9ad55"))
    c.circle(0.50, 0.20, 0.03, hexc("#a8413a"))


def _coin_bag(c):
    c.circle(0.80, 0.70, 0.11, hexc("#8a6a3a"))
    c.rect(0.76, 0.56, 0.84, 0.60, hexc("#5a3b1f"))
    c.circle(0.80, 0.72, 0.035, hexc("#e2b23f"))


def _noble_hat(c):
    c.ellipse(0.28, 0.22, 0.72, 0.30, hexc("#2a2230"))
    c.rect(0.36, 0.08, 0.64, 0.25, hexc("#2a2230"))
    c.rect(0.36, 0.19, 0.64, 0.22, hexc("#d9ad55"))
    c.line([(0.60, 0.16), (0.78, 0.02)], hexc("#efe3cc"), 0.03)  # feather


def _knight_helm(c):
    steel = hexc("#c9ced6")
    c.ellipse(0.33, 0.14, 0.67, 0.46, steel)
    c.ellipse(0.50, 0.14, 0.67, 0.46, shade(steel, 0.78))
    c.rect(0.38, 0.32, 0.62, 0.35, (28, 22, 18, 255))  # visor slit
    c.poly([(0.48, 0.14), (0.56, 0.00), (0.62, 0.04), (0.54, 0.16)], hexc("#c2483f"))  # plume


def _knight_sword(c):
    _sword(c, (0.80, 0.80), (0.84, 0.30), blade="#c9ced6")


def _wizard_hat(c):
    c.ellipse(0.26, 0.22, 0.74, 0.30, hexc("#2f3a7a"))
    c.poly([(0.34, 0.26), (0.54, -0.02), (0.66, 0.26)], hexc("#3a4a9a"))
    c.circle(0.52, 0.16, 0.025, hexc("#f2d23c"))
    c.ellipse(0.40, 0.42, 0.60, 0.56, hexc("#e6e6ea"))  # beard


def _staff(c):
    c.line([(0.82, 0.92), (0.82, 0.18)], hexc("#5a3b1f"), 0.035)
    c.circle(0.82, 0.14, 0.06, hexc("#7fe3e0"))
    c.circle(0.80, 0.12, 0.02, hexc("#eafaff"))


def _chain_cap(c):
    c.ellipse(0.32, 0.14, 0.68, 0.28, hexc("#7a2f2a"))
    c.rect(0.34, 0.20, 0.66, 0.24, hexc("#e2b23f"))
    c.ellipse(0.40, 0.48, 0.60, 0.54, hexc("#e2b23f"))  # chain of office


def _key_ring(c):
    c.circle(0.80, 0.70, 0.06, hexc("#e2b23f"))
    c.circle(0.80, 0.70, 0.03, (0, 0, 0, 0))
    c.line([(0.84, 0.74), (0.90, 0.86)], hexc("#e2b23f"), 0.025)
    c.line([(0.88, 0.82), (0.92, 0.80)], hexc("#e2b23f"), 0.02)


def _cane(c):
    c.line([(0.80, 0.92), (0.78, 0.50)], hexc("#2a2230"), 0.03)
    c.circle(0.78, 0.49, 0.035, hexc("#e2b23f"))


def bread():
    crust = hexc("#c98a3d")

    def draw(c):
        c.ellipse(0.10, 0.36, 0.90, 0.82, shade(crust, 0.7))
        c.ellipse(0.10, 0.30, 0.90, 0.76, crust)
        c.ellipse(0.18, 0.34, 0.70, 0.56, shade(crust, 1.3))
        for x in (0.32, 0.50, 0.68):
            c.line([(x - 0.05, 0.62), (x + 0.05, 0.40)], shade(crust, 0.65), 0.03)
    return draw


def stew():
    """A wooden bowl of fish stew: chunks of fish and mushroom, steam rising."""
    wood, broth = hexc("#8a5a32"), hexc("#c9893f")

    def draw(c):
        c.ellipse(0.10, 0.84, 0.90, 0.96, (0, 0, 0, 70))
        c.poly([(0.08, 0.50), (0.92, 0.50), (0.78, 0.86), (0.22, 0.86)], wood)
        c.poly([(0.14, 0.64), (0.86, 0.64), (0.80, 0.80), (0.20, 0.80)], shade(wood, 0.8))
        c.ellipse(0.08, 0.42, 0.92, 0.58, shade(wood, 1.2))
        c.ellipse(0.13, 0.44, 0.87, 0.56, broth)
        for x, y, r, col in ((0.32, 0.49, 0.05, "#f0dcc0"), (0.50, 0.47, 0.045, "#a06a4a"), (0.66, 0.50, 0.05, "#f0dcc0"),
                             (0.42, 0.52, 0.03, "#5f8f3f")):
            c.circle(x, y, r, hexc(col))
        for x in (0.36, 0.56):
            c.line([(x, 0.36), (x + 0.04, 0.26), (x, 0.16)], (236, 236, 236, 150), 0.03)
    return draw


def plated(items, plate="#e8e4dc", sparkle=None):
    """A plate seen from the side with food on it. items: draw functions called in order (each draws within the plate)."""
    plate = hexc(plate)

    def draw(c):
        c.ellipse(0.04, 0.80, 0.96, 0.96, (0, 0, 0, 70))
        c.ellipse(0.04, 0.66, 0.96, 0.90, shade(plate, 0.75))
        c.ellipse(0.06, 0.64, 0.94, 0.86, plate)
        c.ellipse(0.18, 0.68, 0.82, 0.82, shade(plate, 0.92))
        for f in items:
            f(c)
        if sparkle:
            sp = hexc(sparkle)
            for x, y in ((0.18, 0.20), (0.84, 0.16)):
                c.line([(x - 0.05, y), (x + 0.05, y)], sp, 0.02)
                c.line([(x, y - 0.05), (x, y + 0.05)], sp, 0.02)
    return draw


def _plate_fish(body, glaze, x0=0.14, x1=0.78, y=0.56):
    body, glaze = hexc(body), hexc(glaze)

    def draw(c):
        c.poly([(x1 - 0.04, y), (x1 + 0.12, y - 0.14), (x1 + 0.10, y + 0.08)], shade(body, 0.7))  # tail
        c.ellipse(x0, y - 0.16, x1, y + 0.14, body)
        c.ellipse(x0 + 0.06, y - 0.14, x1 - 0.06, y - 0.02, glaze)
        for x in (x0 + 0.18, x0 + 0.32, x0 + 0.46):
            c.line([(x, y - 0.12), (x - 0.05, y + 0.10)], (60, 34, 18, 255), 0.025)
        c.circle(x0 + 0.08, y - 0.03, 0.03, hexc("#f4efe6"))
    return draw


def _fruit_slice(x, y, r=0.07, skin="#f0a020", flesh="#ffd860"):
    def draw(c):
        c.circle(x, y, r, hexc(skin))
        c.circle(x, y, r * 0.7, hexc(flesh))
        c.circle(x, y, r * 0.2, shade(hexc(skin), 0.8))
    return draw


def _small_cap(x, y, cap="#3a5aa8", glow="#7fe3e0"):
    def draw(c):
        c.rect(x - 0.025, y, x + 0.025, y + 0.10, hexc("#c8d8f0"))
        c.ellipse(x - 0.08, y - 0.06, x + 0.08, y + 0.04, hexc(cap))
        c.circle(x - 0.03, y - 0.02, 0.015, hexc(glow))
        c.circle(x + 0.03, y - 0.03, 0.015, hexc(glow))
    return draw


def gem(color):
    g = hexc(color)

    def draw(c):
        c.poly([(0.28, 0.30), (0.72, 0.30), (0.88, 0.46), (0.50, 0.88), (0.12, 0.46)], shade(g, 0.7))
        c.poly([(0.28, 0.30), (0.72, 0.30), (0.88, 0.46), (0.12, 0.46)], g)
        c.poly([(0.36, 0.30), (0.64, 0.30), (0.58, 0.46), (0.42, 0.46)], shade(g, 1.5))
        c.poly([(0.12, 0.46), (0.42, 0.46), (0.50, 0.88)], shade(g, 0.85))
    return draw


def ring():
    gold = hexc("#e2b23f")

    def draw(c):
        c.ellipse(0.16, 0.36, 0.84, 0.92, shade(gold, 0.65))
        c.ellipse(0.16, 0.34, 0.84, 0.88, gold)
        c.ellipse(0.28, 0.46, 0.72, 0.78, (0, 0, 0, 0))
        c.ellipse(0.28, 0.46, 0.72, 0.78, (0, 0, 0, 0))
        c.poly([(0.38, 0.30), (0.50, 0.12), (0.62, 0.30), (0.50, 0.40)], hexc("#d0405a"))
        c.circle(0.46, 0.24, 0.03, hexc("#ffd6de"))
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


def tool_gloves(metal):
    m = hexc(metal)
    leather = hexc("#6b4426")

    def draw(c):
        c.poly([(0.24, 0.90), (0.20, 0.44), (0.30, 0.18), (0.40, 0.40), (0.44, 0.12), (0.54, 0.40), (0.60, 0.16), (0.68, 0.44), (0.80, 0.36), (0.74, 0.66), (0.68, 0.90)], leather)
        c.rect(0.22, 0.78, 0.70, 0.90, m)  # metal cuff shows the tier
        c.rect(0.22, 0.78, 0.70, 0.81, shade(m, 1.4))
        for x in (0.34, 0.48, 0.60):
            c.circle(x, 0.58, 0.035, m)  # studs
    return draw


# ---- Thieving jobs beyond pickpockets: lockpicks, crowbar, chests, break-ins, heists ----

def lockpick(metal):
    """One lockpick and a tension wrench in the tier's metal, on a scrap of leather."""
    m = hexc(metal)

    def draw(c):
        c.ellipse(0.10, 0.80, 0.90, 0.94, (0, 0, 0, 60))
        c.poly([(0.14, 0.72), (0.80, 0.60), (0.88, 0.80), (0.22, 0.90)], hexc("#7a4a2a"))
        c.line([(0.20, 0.78), (0.72, 0.22)], shade(m, 0.7), 0.06)  # the pick's handle and shaft
        c.line([(0.20, 0.78), (0.72, 0.22)], m, 0.035)
        c.line([(0.72, 0.22), (0.80, 0.20), (0.82, 0.12)], m, 0.03)  # the hook
        c.circle(0.20, 0.78, 0.06, shade(m, 0.8))
        c.circle(0.20, 0.78, 0.025, hexc("#7a4a2a"))
        c.line([(0.40, 0.84), (0.84, 0.56), (0.90, 0.62)], shade(m, 1.25), 0.03)  # the wrench
    return draw


def crowbar():
    iron = hexc("#7a8088")

    def draw(c):
        c.ellipse(0.10, 0.82, 0.90, 0.94, (0, 0, 0, 60))
        c.line([(0.18, 0.84), (0.72, 0.20)], shade(iron, 0.6), 0.09)
        c.line([(0.18, 0.84), (0.72, 0.20)], iron, 0.06)
        c.line([(0.72, 0.20), (0.82, 0.12), (0.88, 0.18)], iron, 0.06)  # the bent claw
        c.line([(0.18, 0.84), (0.10, 0.86)], iron, 0.06)  # the flat end
        c.line([(0.30, 0.66), (0.62, 0.30)], shade(iron, 1.5), 0.02)  # shine
    return draw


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


def _cap(c):
    c.ellipse(0.32, 0.16, 0.68, 0.30, hexc("#3a5a8a"))
    c.rect(0.58, 0.24, 0.74, 0.28, hexc("#3a5a8a"))  # peak


def _satchel(c):
    c.line([(0.36, 0.50), (0.74, 0.74)], hexc("#5a3b1f"), 0.03)
    c.rect(0.70, 0.66, 0.90, 0.82, hexc("#8a5a32"))
    c.rect(0.70, 0.66, 0.90, 0.71, hexc("#6b4426"))


def _top_hat(c):
    c.ellipse(0.30, 0.22, 0.70, 0.29, hexc("#1f1a22"))
    c.rect(0.38, 0.04, 0.62, 0.25, hexc("#1f1a22"))
    c.rect(0.38, 0.18, 0.62, 0.21, hexc("#7a2f2a"))
    c.circle(0.56, 0.36, 0.035, (0, 0, 0, 0))
    c.circle(0.56, 0.36, 0.04, hexc("#e2b23f"))  # monocle


def _ledger(c):
    c.rect(0.70, 0.60, 0.90, 0.80, hexc("#5a2f2a"))
    c.rect(0.72, 0.62, 0.88, 0.78, hexc("#efe3cc"))
    c.line([(0.74, 0.66), (0.86, 0.66)], hexc("#7a6a5a"), 0.012)
    c.line([(0.74, 0.70), (0.86, 0.70)], hexc("#7a6a5a"), 0.012)


# ---- Stealth gear: unique finds from Thieving jobs, at least one per gear slot (Stealth.cs), shadowy tones with a hint of the mark ----

def burlap_hood():
    """Farmer: a sack with two eye holes."""
    sack = hexc("#b08a5a")

    def draw(c):
        c.ellipse(0.16, 0.84, 0.84, 0.94, (0, 0, 0, 60))
        c.poly([(0.22, 0.88), (0.18, 0.40), (0.30, 0.16), (0.50, 0.10), (0.70, 0.16), (0.82, 0.40), (0.78, 0.88)], sack)
        c.poly([(0.50, 0.10), (0.70, 0.16), (0.82, 0.40), (0.78, 0.88), (0.58, 0.88)], shade(sack, 0.8))
        c.ellipse(0.30, 0.40, 0.44, 0.52, hexc("#1f1a16"))
        c.ellipse(0.56, 0.40, 0.70, 0.52, hexc("#1f1a16"))
        c.line([(0.20, 0.72), (0.80, 0.72)], hexc("#7a5a32"), 0.04)  # drawstring
        for x in (0.30, 0.46, 0.62):
            c.line([(x, 0.22), (x + 0.04, 0.32)], shade(sack, 0.65), 0.015)  # weave
    return draw


def eelskin_gloves():
    """Fisherman: slick blue-green gloves with a sheen."""
    skin = hexc("#3a6a6a")

    def draw(c):
        c.ellipse(0.10, 0.84, 0.90, 0.94, (0, 0, 0, 60))
        c.poly([(0.14, 0.86), (0.12, 0.46), (0.20, 0.24), (0.26, 0.44), (0.30, 0.20), (0.36, 0.44), (0.42, 0.26), (0.46, 0.52), (0.44, 0.86)], skin)
        c.poly([(0.52, 0.88), (0.54, 0.50), (0.60, 0.28), (0.66, 0.46), (0.70, 0.22), (0.76, 0.46), (0.82, 0.30), (0.88, 0.50), (0.84, 0.88)], shade(skin, 0.8))
        c.line([(0.20, 0.56), (0.30, 0.74)], hexc("#a8e0d8"), 0.025)  # sheen
        c.line([(0.62, 0.58), (0.70, 0.74)], hexc("#8ac8c0"), 0.02)
        c.rect(0.14, 0.78, 0.44, 0.86, shade(skin, 0.6))
        c.rect(0.52, 0.80, 0.84, 0.88, shade(skin, 0.5))
    return draw


def shuttered_lantern():
    """Guard: an iron lantern with its shutter half drawn."""
    iron, glow = hexc("#4a4e56"), hexc("#ffd060")

    def draw(c):
        c.ellipse(0.20, 0.86, 0.80, 0.96, (0, 0, 0, 60))
        c.line([(0.38, 0.14), (0.50, 0.04), (0.62, 0.14)], iron, 0.03)  # handle
        c.poly([(0.30, 0.20), (0.70, 0.20), (0.62, 0.12), (0.38, 0.12)], shade(iron, 1.2))
        c.rect(0.28, 0.20, 0.72, 0.84, iron)
        c.rect(0.34, 0.28, 0.66, 0.76, glow)
        c.circle(0.50, 0.54, 0.08, shade(glow, 1.5))
        c.rect(0.34, 0.28, 0.66, 0.50, shade(iron, 0.7))  # the shutter
        c.line([(0.34, 0.50), (0.66, 0.50)], shade(iron, 1.4), 0.02)
        c.rect(0.24, 0.80, 0.76, 0.88, shade(iron, 0.8))
    return draw


def decoy_purse():
    """Merchant: a fat coin purse full of pebbles."""
    leather = hexc("#7a4a2a")

    def draw(c):
        c.ellipse(0.14, 0.84, 0.86, 0.94, (0, 0, 0, 60))
        c.ellipse(0.16, 0.36, 0.84, 0.90, leather)
        c.ellipse(0.48, 0.40, 0.84, 0.88, shade(leather, 0.8))
        c.poly([(0.36, 0.40), (0.30, 0.18), (0.50, 0.28), (0.70, 0.18), (0.64, 0.40)], shade(leather, 1.2))
        c.line([(0.34, 0.38), (0.66, 0.38)], hexc("#e2b23f"), 0.03)  # drawstring
        for x, y in ((0.36, 0.62), (0.52, 0.70), (0.44, 0.78)):
            c.circle(x, y, 0.05, hexc("#8a8a8a"))  # pebbles bulging through
            c.circle(x - 0.015, y - 0.015, 0.02, hexc("#b8b8b8"))
    return draw


def felt_slippers():
    """Courier: a pair of soft grey slippers, side on."""
    felt = hexc("#6a6a78")

    def shoe(c, dx, dy, col):
        c.poly([(0.06 + dx, 0.62 + dy), (0.12 + dx, 0.46 + dy), (0.30 + dx, 0.44 + dy), (0.44 + dx, 0.54 + dy),
                (0.58 + dx, 0.58 + dy), (0.62 + dx, 0.66 + dy), (0.56 + dx, 0.72 + dy), (0.08 + dx, 0.72 + dy)], col)
        c.rect(0.06 + dx, 0.68 + dy, 0.60 + dx, 0.74 + dy, hexc("#3a3030"))  # thin felt sole
        c.ellipse(0.12 + dx, 0.44 + dy, 0.30 + dx, 0.52 + dy, shade(col, 0.5))  # opening
        c.circle(0.52 + dx, 0.56 + dy, 0.045, hexc("#a8413a"))  # pompom

    def draw(c):
        c.ellipse(0.06, 0.84, 0.94, 0.96, (0, 0, 0, 60))
        shoe(c, 0.30, -0.16, shade(felt, 0.8))
        shoe(c, 0.02, 0.12, felt)
    return draw


def masquerade_mask():
    """Noble: a purple masquerade mask with a gold trim and a feather."""
    purple, gold = hexc("#5a2a6a"), hexc("#e2b23f")

    def draw(c):
        c.line([(0.78, 0.36), (0.92, 0.06)], hexc("#d04060"), 0.06)  # feather
        c.line([(0.78, 0.36), (0.92, 0.06)], hexc("#f0a0b0"), 0.015)
        c.poly([(0.06, 0.40), (0.50, 0.48), (0.94, 0.40), (0.86, 0.66), (0.62, 0.72), (0.50, 0.62), (0.38, 0.72), (0.14, 0.66)], gold)
        c.poly([(0.10, 0.42), (0.50, 0.50), (0.90, 0.42), (0.83, 0.63), (0.62, 0.68), (0.50, 0.59), (0.38, 0.68), (0.17, 0.63)], purple)
        c.ellipse(0.20, 0.50, 0.40, 0.62, (0, 0, 0, 0))
        c.ellipse(0.20, 0.50, 0.40, 0.62, hexc("#1a1020"))
        c.ellipse(0.60, 0.50, 0.80, 0.62, hexc("#1a1020"))
        c.line([(0.50, 0.66), (0.50, 0.92)], hexc("#3a2a1a"), 0.03)  # handle stick
    return draw


def forged_seal():
    """Banker: a brass signet ring whose seal is a forged crest, with a fleck of red wax."""
    brass, wax = hexc("#c8a040"), hexc("#b02a2a")

    def draw(c):
        c.ellipse(0.14, 0.82, 0.86, 0.94, (0, 0, 0, 60))
        c.ellipse(0.18, 0.40, 0.82, 0.90, brass)  # the band
        c.ellipse(0.30, 0.52, 0.70, 0.80, (0, 0, 0, 0))
        c.ellipse(0.30, 0.52, 0.70, 0.80, hexc("#1a1612"))
        c.ellipse(0.56, 0.44, 0.82, 0.88, shade(brass, 0.75))
        c.ellipse(0.30, 0.08, 0.70, 0.46, shade(brass, 0.8))  # the seal face
        c.ellipse(0.34, 0.12, 0.66, 0.42, brass)
        c.line([(0.42, 0.20), (0.50, 0.34), (0.58, 0.20)], shade(brass, 0.55), 0.035)  # the crest
        c.circle(0.50, 0.18, 0.03, shade(brass, 0.55))
        c.circle(0.74, 0.26, 0.05, wax)
        c.circle(0.73, 0.25, 0.02, shade(wax, 1.4))
    return draw


def midnight_cloak():
    """Knight: a deep blue-black hooded cloak with a silver clasp."""
    cloth = hexc("#1e2440")

    def draw(c):
        c.ellipse(0.12, 0.86, 0.88, 0.96, (0, 0, 0, 70))
        c.poly([(0.50, 0.06), (0.70, 0.14), (0.76, 0.34), (0.88, 0.90), (0.12, 0.90), (0.24, 0.34), (0.30, 0.14)], cloth)
        c.poly([(0.50, 0.06), (0.70, 0.14), (0.76, 0.34), (0.88, 0.90), (0.56, 0.90), (0.52, 0.36)], shade(cloth, 0.7))
        c.ellipse(0.36, 0.18, 0.64, 0.40, hexc("#080a14"))  # inside the hood
        for x in (0.34, 0.50, 0.66):
            c.line([(x, 0.50), (x - 0.04, 0.88)], shade(cloth, 1.35), 0.015)  # folds
        c.circle(0.50, 0.44, 0.045, hexc("#c9ced6"))
    return draw


def hushstone():
    """Archmage: a smooth grey stone with a faint violet rune, hung on a cord."""
    stone, rune, cord = hexc("#7a7884"), hexc("#a888e8"), hexc("#4a3a2a")

    def draw(c):
        c.ellipse(0.16, 0.84, 0.84, 0.96, (0, 0, 0, 60))
        c.line([(0.20, 0.06), (0.36, 0.34), (0.50, 0.42)], cord, 0.03)
        c.line([(0.80, 0.06), (0.64, 0.34), (0.50, 0.42)], cord, 0.03)
        c.circle(0.50, 0.42, 0.05, hexc("#c9ced6"))  # silver bail
        c.ellipse(0.24, 0.44, 0.76, 0.92, stone)
        c.ellipse(0.46, 0.46, 0.76, 0.90, shade(stone, 0.8))
        c.ellipse(0.32, 0.50, 0.48, 0.60, shade(stone, 1.3))
        c.circle(0.50, 0.68, 0.13, (168, 136, 232, 70))
        c.line([(0.41, 0.60), (0.50, 0.78), (0.59, 0.60)], rune, 0.045)
        c.line([(0.50, 0.55), (0.50, 0.82)], shade(rune, 1.3), 0.035)
    return draw


def cutpurse_knife():
    """Farmhouse Chest: a short curved blade with a cord-wrapped grip."""
    steel, grip = hexc("#9aa0aa"), hexc("#5a3b1f")

    def draw(c):
        c.ellipse(0.10, 0.84, 0.90, 0.94, (0, 0, 0, 60))
        c.poly([(0.40, 0.56), (0.62, 0.30), (0.82, 0.10), (0.78, 0.26), (0.50, 0.62)], steel)  # blade
        c.line([(0.44, 0.58), (0.78, 0.18)], shade(steel, 1.35), 0.015)  # edge
        c.line([(0.34, 0.50), (0.54, 0.68)], hexc("#3a3a40"), 0.05)  # guard
        c.line([(0.42, 0.62), (0.20, 0.86)], grip, 0.08)
        for t in (0.25, 0.5, 0.75):
            x, y = 0.42 - 0.22 * t, 0.62 + 0.24 * t
            c.line([(x - 0.04, y - 0.03), (x + 0.04, y + 0.03)], shade(grip, 1.4), 0.015)  # cord wraps
        c.circle(0.19, 0.87, 0.04, hexc("#3a3a40"))
    return draw


def smoke_pellets():
    """Guardhouse Chest: a little pouch of grey clay pellets, one already puffing."""
    pouch, clay = hexc("#7a5a3a"), hexc("#9a9aa6")

    def draw(c):
        c.ellipse(0.10, 0.84, 0.90, 0.96, (0, 0, 0, 60))
        c.circle(0.62, 0.30, 0.16, (200, 200, 210, 110))  # smoke
        c.circle(0.76, 0.18, 0.10, (200, 200, 210, 80))
        c.circle(0.50, 0.20, 0.08, (200, 200, 210, 70))
        c.ellipse(0.12, 0.46, 0.58, 0.90, pouch)
        c.ellipse(0.34, 0.48, 0.58, 0.88, shade(pouch, 0.8))
        c.line([(0.20, 0.50), (0.50, 0.50)], hexc("#a8413a"), 0.03)  # tie
        for x, y in ((0.68, 0.76), (0.84, 0.68), (0.80, 0.86)):
            c.circle(x, y, 0.08, clay)
            c.circle(x - 0.025, y - 0.025, 0.03, shade(clay, 1.3))
        c.circle(0.62, 0.46, 0.07, clay)
        c.circle(0.60, 0.44, 0.025, shade(clay, 1.3))
    return draw


def padded_breeches():
    """Townhouse: dark quilted breeches, padded at the knees."""
    cloth = hexc("#3a3440")

    def draw(c):
        c.ellipse(0.12, 0.86, 0.88, 0.96, (0, 0, 0, 60))
        c.rect(0.22, 0.10, 0.78, 0.22, shade(cloth, 0.7))  # waistband
        c.poly([(0.22, 0.20), (0.78, 0.20), (0.82, 0.88), (0.56, 0.88), (0.50, 0.40), (0.44, 0.88), (0.18, 0.88)], cloth)
        c.poly([(0.50, 0.20), (0.78, 0.20), (0.82, 0.88), (0.56, 0.88), (0.50, 0.40)], shade(cloth, 0.8))
        c.ellipse(0.20, 0.54, 0.42, 0.70, shade(cloth, 1.35))  # knee pads
        c.ellipse(0.58, 0.54, 0.80, 0.70, shade(cloth, 1.15))
        for y in (0.30, 0.42):
            c.line([(0.26, y), (0.44, y)], shade(cloth, 1.4), 0.012)  # quilting
        c.circle(0.50, 0.16, 0.03, hexc("#8a7a5a"))
    return draw


def shadowweave_vest():
    """Warehouse: a sleeveless black vest that drinks the light, with dull buttons."""
    cloth = hexc("#34303e")

    def draw(c):
        c.ellipse(0.12, 0.86, 0.88, 0.96, (0, 0, 0, 70))
        c.poly([(0.30, 0.10), (0.42, 0.10), (0.50, 0.36), (0.58, 0.10), (0.70, 0.10), (0.82, 0.30),
                (0.80, 0.88), (0.20, 0.88), (0.18, 0.30)], cloth)
        c.poly([(0.50, 0.36), (0.58, 0.10), (0.70, 0.10), (0.82, 0.30), (0.80, 0.88), (0.50, 0.88)], shade(cloth, 0.7))
        c.line([(0.50, 0.36), (0.50, 0.88)], hexc("#0a080e"), 0.02)
        for y in (0.48, 0.62, 0.76):
            c.circle(0.46, y, 0.025, hexc("#4a4650"))  # buttons
        c.line([(0.28, 0.40), (0.36, 0.80)], (120, 110, 150, 90), 0.015)  # a faint sheen
    return draw


def shadow_key():
    """Royal Treasurer: a black key with a gold ring and a dark gem."""
    black, gold = hexc("#2a2430"), hexc("#e2b23f")

    def draw(c):
        c.ellipse(0.10, 0.82, 0.90, 0.94, (0, 0, 0, 60))
        c.circle(0.28, 0.32, 0.18, gold)
        c.circle(0.28, 0.32, 0.12, black)
        c.circle(0.28, 0.32, 0.06, hexc("#6a3aa8"))  # the gem
        c.line([(0.40, 0.44), (0.82, 0.86)], black, 0.07)
        c.line([(0.40, 0.44), (0.82, 0.86)], shade(black, 1.6), 0.015)
        c.line([(0.70, 0.74), (0.62, 0.84)], black, 0.06)  # bit
        c.line([(0.80, 0.84), (0.72, 0.94)], black, 0.06)
    return draw


STEALTH_ITEMS = {
    "burlap_hood": burlap_hood, "eelskin_gloves": eelskin_gloves, "shuttered_lantern": shuttered_lantern,
    "decoy_purse": decoy_purse, "felt_slippers": felt_slippers, "masquerade_mask": masquerade_mask,
    "forged_seal": forged_seal, "midnight_cloak": midnight_cloak, "hushstone": hushstone, "shadow_key": shadow_key,
    "cutpurse_knife": cutpurse_knife, "smoke_pellets": smoke_pellets, "padded_breeches": padded_breeches,
    "shadowweave_vest": shadowweave_vest,
}
