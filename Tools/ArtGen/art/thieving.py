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
