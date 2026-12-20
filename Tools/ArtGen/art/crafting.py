"""Crafting"""

from .core import hexc, shade
from .pets import _eye


TOTEM_WOOD = {"normal": "#8a5a32", "oak": "#6e4a2a", "willow": "#7a7444", "maple": "#7a4a2a", "yew": "#5a3a28",
              "ironwood": "#4f5560", "elderwood": "#4a3a5a"}


# The gem each wood's totem is carved with (ContentDb.CraftingRecipes): its eyes and the inlay on its front.
TOTEM_GEM = {"normal": None, "oak": "amethyst", "willow": "amethyst", "maple": "sapphire", "yew": "emerald",
             "ironwood": "ruby", "elderwood": "diamond"}


def totem_id(wood, bone):
    return ("bone_totem_" if bone else "totem_") + wood


def totem(wood, bone=False, gem=None):
    """Carved pole with a face; feather totems wear feathers, bone totems a skull. A gem totem gets gold bands, gem
    eyes and a gem set in its front; the diamond (elderwood) one a crown band and sparkles."""
    wood = hexc(wood)

    def draw(c):
        c.ellipse(0.26, 0.86, 0.74, 0.96, (0, 0, 0, 70))
        c.rect(0.34, 0.14, 0.66, 0.92, wood)
        c.rect(0.50, 0.14, 0.66, 0.92, shade(wood, 0.78))
        band = hexc("#e8b830") if gem else shade(wood, 1.3)
        c.rect(0.30, 0.48, 0.70, 0.54, band)  # carved bands (gold with a gem)
        c.rect(0.30, 0.76, 0.70, 0.82, band)
        eye = hexc(GEMS[gem]) if gem else (28, 22, 18, 255)
        c.rect(0.39, 0.24, 0.45, 0.30, eye)  # face
        c.rect(0.55, 0.24, 0.61, 0.30, eye)
        c.rect(0.42, 0.36, 0.58, 0.40, (28, 22, 18, 255))
        if gem:
            g = hexc(GEMS[gem])
            c.poly([(0.50, 0.58), (0.58, 0.65), (0.50, 0.72), (0.42, 0.65)], g)  # inlaid gem
            c.rect(0.47, 0.61, 0.50, 0.64, shade(g, 1.5))
        else:
            c.poly([(0.46, 0.58), (0.54, 0.58), (0.50, 0.70)], shade(wood, 1.45))  # carved arrow
        if gem == "diamond":
            c.rect(0.30, 0.18, 0.70, 0.22, band)  # gold crown band
            c.rect(0.30, 0.62, 0.70, 0.66, band)
            sp = hexc("#ffe680")
            c.circle(0.24, 0.40, 0.025, sp)  # sparkles
            c.circle(0.78, 0.30, 0.02, sp)
            c.circle(0.76, 0.86, 0.02, sp)
        if bone:
            ivory = hexc("#e6dcc4")
            c.ellipse(0.38, 0.02, 0.62, 0.20, ivory)  # skull cap
            c.circle(0.45, 0.11, 0.025, (28, 22, 18, 255))
            c.circle(0.55, 0.11, 0.025, (28, 22, 18, 255))
            c.line([(0.24, 0.60), (0.34, 0.66)], ivory, 0.04)
            c.line([(0.66, 0.66), (0.76, 0.60)], ivory, 0.04)
        else:
            fe = hexc("#efe8da")
            c.poly([(0.36, 0.16), (0.20, 0.00), (0.30, 0.18)], fe)  # feathers
            c.poly([(0.64, 0.16), (0.80, 0.00), (0.70, 0.18)], shade(fe, 0.85))
            c.poly([(0.46, 0.14), (0.50, -0.02), (0.54, 0.14)], hexc("#c2483f"))
    return draw


def amulet(metal, gem="#3f6fd0"):
    m, g = hexc(metal), hexc(gem)

    def draw(c):
        c.ellipse(0.18, 0.08, 0.82, 0.70, shade(m, 0.7))  # chain loop
        c.ellipse(0.24, 0.12, 0.76, 0.64, (0, 0, 0, 0))
        c.ellipse(0.24, 0.12, 0.76, 0.64, (0, 0, 0, 0))
        c.circle(0.50, 0.70, 0.20, m)  # pendant
        c.circle(0.50, 0.70, 0.20, m)
        c.circle(0.54, 0.74, 0.16, shade(m, 0.8))
        c.poly([(0.50, 0.58), (0.60, 0.70), (0.50, 0.82), (0.40, 0.70)], g)
        c.circle(0.47, 0.66, 0.025, shade(g, 1.6))
    return draw


# Gems (ContentDb.Gems): their colour, used for the gem, its rock, its ring and the amulets set with it.
GEMS = {"amethyst": "#9a5fd0", "sapphire": "#3f6fd0", "emerald": "#3fae6a", "ruby": "#d0405a", "diamond": "#dff2ff"}
# The gem each metal's amulet is set with (ContentDb.CraftingRecipes amulets).
AMULET_GEM = {"bronze": "amethyst", "iron": "amethyst", "steel": "sapphire", "duskite": "emerald", "starsteel": "ruby", "aurorite": "diamond"}


# Jewellery metals (ContentDb: bar_silver, bar_gold): the band or chain colour of skilling jewellery.
JEWEL_METALS = {"silver": "#d4dae2", "gold": "#e2b23f"}
# Skilling jewellery (ContentDb.JewelGems): <metal>_<gem>_band (ring) and _pendant (amulet).
JEWEL_GEMS = ["amethyst", "sapphire", "emerald", "ruby", "diamond"]


def gem_ring(color="#3f6fd0", metal="#e2b23f"):
    gold, g = hexc(metal), hexc(color)

    def draw(c):
        c.ellipse(0.16, 0.36, 0.84, 0.92, shade(gold, 0.65))
        c.ellipse(0.16, 0.34, 0.84, 0.88, gold)
        c.ellipse(0.28, 0.46, 0.72, 0.78, (0, 0, 0, 0))
        c.poly([(0.36, 0.30), (0.50, 0.10), (0.64, 0.30), (0.50, 0.42)], g)
        c.circle(0.46, 0.22, 0.03, shade(g, 1.8))
    return draw


def icon_spool():
    """Crafting: a spool of thread with a carving knife across the front."""
    wood, wood_dark, wood_light = hexc("#7a5130"), hexc("#5a3b1f"), hexc("#a8774a")
    steel, steel_dark, steel_light = hexc("#a9b0ba"), hexc("#6e757f"), hexc("#e6ebf0")
    thread, flange = hexc("#e6dcc4"), hexc("#8a5a32")

    def draw(c):
        x0, y0, x1, y1 = 0.14, 0.08, 0.66, 0.74
        w, h = x1 - x0, y1 - y0
        f = h * 0.13
        c.rect(x0 + w * 0.12, y0 + f, x1 - w * 0.12, y1 - f, thread)
        c.rect(x0 + w * 0.5, y0 + f, x1 - w * 0.12, y1 - f, shade(thread, 0.82))
        for k in range(1, 5):  # windings
            y = y0 + f + (h - 2 * f) * k / 5
            c.line([(x0 + w * 0.12, y - h * 0.03), (x1 - w * 0.12, y + h * 0.03)], shade(thread, 0.72), 0.018)
        for fy in (y0, y1 - f):  # flanges
            c.rect(x0, fy, x1, fy + f, flange)
            c.rect(x0 + w * 0.5, fy, x1, fy + f, shade(flange, 0.75))
        c.line([(0.48, 0.60), (0.60, 0.78), (0.80, 0.84), (0.92, 0.76)], thread, 0.03)  # loose end
        # Knife across the front: handle bottom-left, blade up to the right.
        a, b, tip = (0.14, 0.92), (0.38, 0.66), (0.90, 0.20)
        c.line([a, b], wood, 0.09)
        c.circle(a[0], a[1], 0.045, wood_dark)
        c.line([(0.17, 0.86), (0.35, 0.67)], wood_light, 0.02)
        c.rect(b[0] - 0.035, b[1] - 0.035, b[0] + 0.035, b[1] + 0.035, hexc("#c9a13a"))  # collar
        dx, dy = tip[0] - b[0], tip[1] - b[1]
        n = (dx * dx + dy * dy) ** 0.5
        px, py = -dy / n, dx / n
        c.poly([(b[0] + px * 0.06, b[1] + py * 0.06), tip, (b[0] - px * 0.04, b[1] - py * 0.04)], steel)
        c.poly([(b[0] + px * 0.06, b[1] + py * 0.06), tip, b], steel_dark)
        c.line([b, tip], steel_light, 0.015)
    return draw


def tool_knife(metal):
    m = hexc(metal)

    def draw(c):
        c.line([(0.16, 0.86), (0.42, 0.58)], hexc("#7a5130"), 0.09)
        c.circle(0.16, 0.86, 0.045, hexc("#5a3b1f"))
        c.poly([(0.38, 0.56), (0.48, 0.66), (0.88, 0.14), (0.74, 0.18)], m)
        c.poly([(0.48, 0.66), (0.88, 0.14), (0.62, 0.48)], shade(m, 0.75))
        c.line([(0.42, 0.58), (0.80, 0.18)], shade(m, 1.5), 0.02)
    return draw


def pet_magpie():
    black, white, blue = hexc("#24262e"), hexc("#eef1f4"), hexc("#3a5aa8")

    def draw(c):
        c.poly([(0.62, 0.62), (0.96, 0.86), (0.90, 0.92), (0.58, 0.72)], blue)  # long tail
        c.ellipse(0.22, 0.38, 0.70, 0.80, black)
        c.ellipse(0.30, 0.56, 0.62, 0.80, white)  # belly
        c.ellipse(0.40, 0.44, 0.72, 0.64, blue)  # wing
        c.circle(0.32, 0.32, 0.15, black)  # head
        c.poly([(0.18, 0.32), (0.04, 0.36), (0.18, 0.38)], hexc("#3a3a3a"))  # beak
        c.line([(0.40, 0.80), (0.38, 0.92)], hexc("#3a3a3a"), 0.025)
        c.line([(0.50, 0.80), (0.52, 0.92)], hexc("#3a3a3a"), 0.025)
        c.circle(0.10, 0.44, 0.03, hexc("#e2b23f"))  # shiny thing
        _eye(c, 0.28, 0.30)
    return draw
