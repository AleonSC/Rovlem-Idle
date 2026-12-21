"""Cartography: the terrain survey nodes, skill icon, pet, spyglass tools and the raft (Surveyor's workplace)."""

import math

from .core import hexc, shade
from .pets import _eye

# Survey nodes (ContentDb.CartographySkill): node id -> (ground, feature colour, feature kind).
# Each sprite is a patch of that land with a surveyor's red pennant staked in it.
TERRAINS = {
    "survey_grassland": ("#6aa04a", "#8cc05a", "grass"),
    "survey_farmland": ("#7a9a4a", "#e0b24a", "fields"),
    "survey_kingswood": ("#4f7a3a", "#2f5a2a", "trees"),
    "survey_river": ("#6aa04a", "#4f97bd", "river"),
    "survey_copper_hills": ("#8a9a5a", "#c47a42", "hills"),
    "survey_marsh": ("#4a5a3a", "#2f4a4a", "pools"),
    "survey_troll_hills": ("#7a7a5a", "#8a8478", "boulders"),
    "survey_pines": ("#3f5a3a", "#24402a", "pines"),
    "survey_lake": ("#3a7fa0", "#6ab0c8", "lake"),
    "survey_sunken_coast": ("#3a6a80", "#8a8070", "ruins"),
    "survey_lake_isle": ("#3a7fa0", "#7a7468", "isle"),
    "survey_crater": ("#5a4a5a", "#9ad8e8", "crater"),
    "survey_whitepeaks": ("#8a94a0", "#f0f4f8", "peaks"),
    "survey_tower_isle": ("#2a6390", "#b8ac98", "tower"),
    # The edge of the world (WorldEdge): the ice wall round the map. Tried, never charted.
    "survey_ice_wall": ("#c6d6e2", "#bcd8e8", "icewall"),
}


def _pennant(c, x, y):
    """A surveyor's stake with a red pennant, its foot at (x, y)."""
    c.line([(x, y), (x, y - 0.36)], hexc("#5a3b1f"), 0.035)
    c.poly([(x + 0.01, y - 0.36), (x + 0.20, y - 0.30), (x + 0.01, y - 0.24)], hexc("#c8402e"))
    c.poly([(x + 0.01, y - 0.30), (x + 0.20, y - 0.30), (x + 0.01, y - 0.24)], shade(hexc("#c8402e"), 0.75))


def terrain(node_id):
    """A survey node: an oval patch of the terrain, its feature, and a pennant staked at the front."""
    ground, feat, kind = TERRAINS[node_id]
    g, f = hexc(ground), hexc(feat)

    def draw(c):
        c.ellipse(0.04, 0.46, 0.96, 0.96, shade(g, 0.7))
        c.ellipse(0.04, 0.44, 0.96, 0.92, g)
        if kind == "grass":
            for x, y in ((0.20, 0.62), (0.36, 0.74), (0.58, 0.60), (0.74, 0.76), (0.46, 0.84), (0.84, 0.62)):
                c.line([(x, y), (x - 0.03, y - 0.07)], f, 0.025)
                c.line([(x, y), (x + 0.03, y - 0.07)], f, 0.025)
            c.ellipse(0.24, 0.30, 0.72, 0.62, shade(g, 1.15))  # a gentle hill
        elif kind == "fields":
            for i, col in enumerate((f, shade(g, 1.2), shade(f, 0.85), shade(g, 0.9))):
                x0 = 0.12 + i * 0.19
                c.poly([(x0, 0.86), (x0 + 0.06, 0.50), (x0 + 0.24, 0.50), (x0 + 0.18, 0.86)], col)
            c.line([(0.08, 0.50), (0.92, 0.50)], hexc("#8a6a3e"), 0.025)  # fence rail
        elif kind in ("trees", "pines"):
            for x, y, s in ((0.26, 0.62, 0.9), (0.50, 0.54, 1.1), (0.74, 0.64, 0.95), (0.40, 0.80, 0.8)):
                c.line([(x, y + 0.10 * s), (x, y + 0.02)], hexc("#5a3b1f"), 0.04)
                if kind == "pines":
                    c.poly([(x, y - 0.26 * s), (x + 0.12 * s, y + 0.04), (x - 0.12 * s, y + 0.04)], f)
                    c.poly([(x, y - 0.26 * s), (x + 0.12 * s, y + 0.04), (x, y + 0.04)], shade(f, 0.75))
                else:
                    c.circle(x, y - 0.06 * s, 0.13 * s, f)
                    c.circle(x - 0.03, y - 0.10 * s, 0.06 * s, shade(f, 1.3))
        elif kind == "river":
            c.poly([(0.30, 0.44), (0.46, 0.44), (0.56, 0.62), (0.50, 0.92), (0.32, 0.92), (0.40, 0.62)], f)
            c.line([(0.42, 0.56), (0.46, 0.66)], shade(f, 1.4), 0.02)
            c.line([(0.40, 0.76), (0.44, 0.84)], shade(f, 1.4), 0.02)
        elif kind == "hills":
            c.poly([(0.10, 0.82), (0.34, 0.30), (0.58, 0.82)], shade(g, 0.85))
            c.poly([(0.40, 0.84), (0.66, 0.36), (0.92, 0.84)], g)
            for x, y in ((0.30, 0.56), (0.66, 0.54), (0.72, 0.70)):
                c.line([(x, y), (x + 0.06, y + 0.05)], f, 0.03)  # copper streaks
        elif kind == "pools":
            for x0, y0, x1, y1 in ((0.14, 0.58, 0.46, 0.74), (0.50, 0.70, 0.86, 0.86), (0.56, 0.50, 0.80, 0.62)):
                c.ellipse(x0, y0, x1, y1, f)
                c.line([(x0 + 0.06, (y0 + y1) / 2), (x0 + 0.14, (y0 + y1) / 2)], shade(f, 1.5), 0.02)
            c.circle(0.30, 0.48, 0.03, hexc("#c8f07a"))  # a marsh light
        elif kind == "boulders":
            for x, y, r in ((0.30, 0.64, 0.15), (0.60, 0.56, 0.18), (0.72, 0.78, 0.11)):
                c.circle(x, y, r, shade(f, 0.7))
                c.circle(x - 0.02, y - 0.02, r * 0.9, f)
                c.circle(x - r * 0.4, y - r * 0.4, r * 0.25, shade(f, 1.3))
        elif kind in ("lake", "isle"):
            c.line([(0.14, 0.62), (0.28, 0.62)], shade(f, 1.3), 0.02)
            c.line([(0.60, 0.80), (0.76, 0.80)], shade(f, 1.3), 0.02)
            if kind == "isle":
                c.ellipse(0.30, 0.46, 0.80, 0.74, shade(f, 0.8))
                c.poly([(0.36, 0.62), (0.52, 0.32), (0.74, 0.62)], f)
                c.ellipse(0.48, 0.50, 0.58, 0.62, hexc("#1a1414"))  # the cave mouth
            else:
                c.ellipse(0.30, 0.56, 0.62, 0.72, f)
                c.line([(0.40, 0.64), (0.52, 0.60)], hexc("#a8784a"), 0.06)  # a raft
        elif kind == "ruins":
            for x, h in ((0.24, 0.26), (0.44, 0.36), (0.66, 0.22)):
                c.rect(x, 0.70 - h, x + 0.12, 0.74, f)
                c.rect(x + 0.03, 0.70 - h + 0.06, x + 0.08, 0.70 - h + 0.12, shade(f, 0.5))
            c.rect(0.10, 0.70, 0.90, 0.76, shade(g, 1.3))  # the waterline
        elif kind == "crater":
            c.ellipse(0.16, 0.50, 0.84, 0.86, shade(g, 0.55))
            c.ellipse(0.24, 0.56, 0.76, 0.82, shade(g, 0.35))
            c.poly([(0.50, 0.58), (0.56, 0.68), (0.50, 0.76), (0.44, 0.68)], f)  # the star's shard
            c.circle(0.48, 0.64, 0.02, shade(f, 1.5))
        elif kind == "peaks":
            c.poly([(0.08, 0.84), (0.36, 0.22), (0.64, 0.84)], shade(g, 0.8))
            c.poly([(0.36, 0.84), (0.66, 0.14), (0.96, 0.84)], g)
            c.poly([(0.27, 0.42), (0.36, 0.22), (0.45, 0.42), (0.36, 0.38)], f)
            c.poly([(0.55, 0.40), (0.66, 0.14), (0.77, 0.40), (0.66, 0.34)], f)
        elif kind == "icewall":  # a cliff of ice across the patch, jagged on top, cracks running down it
            top = [(0.06, 0.30), (0.14, 0.16), (0.22, 0.26), (0.30, 0.10), (0.40, 0.22), (0.50, 0.12), (0.58, 0.24),
                   (0.68, 0.08), (0.78, 0.22), (0.86, 0.14), (0.94, 0.28)]
            c.poly(top + [(0.94, 0.78), (0.06, 0.78)], shade(f, 0.82))
            c.poly(top[:6] + [(0.50, 0.78), (0.06, 0.78)], f)
            c.poly([(0.14, 0.16), (0.22, 0.26), (0.30, 0.10), (0.30, 0.20), (0.22, 0.32), (0.14, 0.22)], hexc("#f4fbff"))
            for x in (0.20, 0.44, 0.62, 0.84):
                c.line([(x, 0.30), (x + 0.02, 0.50), (x - 0.01, 0.72)], hexc("#5d86a6"), 0.025)
            c.line([(0.06, 0.78), (0.94, 0.78)], hexc("#8fb4cc"), 0.03)
        else:  # tower: a tall stone tower on a rock in the sea
            c.ellipse(0.26, 0.60, 0.86, 0.84, hexc("#d9c38a"))
            c.rect(0.46, 0.12, 0.66, 0.74, f)
            c.rect(0.58, 0.12, 0.66, 0.74, shade(f, 0.75))
            for x in (0.44, 0.52, 0.60):
                c.rect(x, 0.06, x + 0.05, 0.14, f)
            c.rect(0.53, 0.30, 0.58, 0.38, hexc("#f3cd75"))  # a lit window
        _pennant(c, 0.18 if kind not in ("tower", "peaks") else 0.20, 0.88)
    return draw


def flat_pebble():
    """The ice wall's first-try gift (WorldEdge.WallItem): a pebble with a dead-level top and a ruler-straight edge."""
    def draw(c):
        c.ellipse(0.08, 0.48, 0.92, 0.74, hexc("#5e5a52"))  # its edge, seen below the top
        c.rect(0.08, 0.52, 0.92, 0.62, hexc("#5e5a52"))
        c.ellipse(0.08, 0.36, 0.92, 0.62, hexc("#9a9488"))
        c.ellipse(0.16, 0.40, 0.84, 0.58, hexc("#b4ad9e"))
        c.line([(0.24, 0.44), (0.40, 0.42)], hexc("#d6d0c2"), 0.04)  # a glint on the flat
    return draw


def firmament_chip():
    """The firmament's first-try gift (WorldEdge.SkyItem): a shard of night-blue sky glass, stars still in it."""
    sky, deep, edge, star = hexc("#16244a"), hexc("#0c1630"), hexc("#9fe0ff"), hexc("#fff6d8")

    def draw(c):
        pts = [(0.50, 0.08), (0.84, 0.36), (0.64, 0.90), (0.24, 0.70), (0.18, 0.32)]
        c.poly(pts, edge)
        c.poly([(0.50, 0.14), (0.78, 0.37), (0.62, 0.83), (0.28, 0.66), (0.23, 0.35)], sky)
        c.poly([(0.50, 0.14), (0.78, 0.37), (0.62, 0.83)], deep)
        c.line([(0.32, 0.40), (0.46, 0.28)], hexc("#5a78b0"), 0.03)  # a glint
        for x, y in ((0.40, 0.50), (0.58, 0.36), (0.52, 0.66), (0.66, 0.56)):
            c.circle(x, y, 0.025, star)
    return draw


def icon_map():
    """Cartography: an unrolled map with a dotted route, an X, and a compass rose."""
    paper, edge, ink, red = hexc("#e6d4a6"), hexc("#b89a5a"), hexc("#5a4a3a"), hexc("#c8402e")

    def draw(c):
        c.poly([(0.10, 0.20), (0.36, 0.14), (0.64, 0.22), (0.90, 0.16), (0.90, 0.80), (0.64, 0.86), (0.36, 0.78), (0.10, 0.84)], shade(paper, 0.6))
        c.poly([(0.12, 0.22), (0.36, 0.16), (0.36, 0.76), (0.12, 0.82)], paper)
        c.poly([(0.36, 0.16), (0.64, 0.24), (0.64, 0.84), (0.36, 0.76)], shade(paper, 0.88))
        c.poly([(0.64, 0.24), (0.88, 0.18), (0.88, 0.78), (0.64, 0.84)], paper)
        c.ellipse(0.16, 0.30, 0.34, 0.46, hexc("#8cc05a"))  # land
        c.ellipse(0.44, 0.52, 0.60, 0.66, hexc("#6ab0c8"))  # a lake
        for i in range(6):
            x, y = 0.22 + i * 0.09, 0.62 - 0.06 * math.sin(i * 0.9)
            c.circle(x, y, 0.018, ink)
        c.line([(0.71, 0.36), (0.79, 0.44)], red, 0.035)
        c.line([(0.79, 0.36), (0.71, 0.44)], red, 0.035)
        c.poly([(0.76, 0.56), (0.79, 0.66), (0.76, 0.76), (0.73, 0.66)], ink)  # compass needle
        c.poly([(0.76, 0.56), (0.79, 0.66), (0.73, 0.66)], red)
        c.line([(0.12, 0.22), (0.12, 0.82)], edge, 0.02)
    return draw


def pet_tortoise():
    """Compass the Tortoise: a tortoise with a compass rose on its shell."""
    shell, scute, skin = hexc("#7a6a3a"), hexc("#a8904a"), hexc("#8aa06a")

    def draw(c):
        c.ellipse(0.06, 0.80, 0.90, 0.96, (0, 0, 0, 60))
        for x in (0.22, 0.66):
            c.rect(x, 0.70, x + 0.12, 0.90, skin)
        c.circle(0.86, 0.62, 0.12, skin)  # head
        _eye(c, 0.90, 0.58, 0.03)
        c.ellipse(0.10, 0.32, 0.80, 0.80, shade(shell, 0.7))
        c.ellipse(0.12, 0.30, 0.78, 0.76, shell)
        c.ellipse(0.26, 0.38, 0.64, 0.66, scute)
        c.poly([(0.45, 0.36), (0.49, 0.52), (0.45, 0.68), (0.41, 0.52)], hexc("#efe3cc"))
        c.poly([(0.45, 0.36), (0.49, 0.52), (0.41, 0.52)], hexc("#c8402e"))
        c.poly([(0.29, 0.52), (0.45, 0.48), (0.61, 0.52), (0.45, 0.56)], shade(hexc("#efe3cc"), 0.85))
    return draw


def tool_spyglass(metal):
    """A spyglass with tier-metal rings (the Cartography shop tools)."""
    m = hexc(metal)
    leather = hexc("#6b4426")

    def draw(c):
        c.line([(0.14, 0.82), (0.50, 0.46)], leather, 0.20)
        c.line([(0.50, 0.46), (0.82, 0.14)], shade(leather, 1.2), 0.14)
        for (x, y), r in (((0.14, 0.82), 0.12), ((0.50, 0.46), 0.10), ((0.82, 0.14), 0.08)):
            c.line([(x - 0.04, y + 0.04), (x + 0.04, y - 0.04)], m, r * 2.2)
        c.circle(0.85, 0.11, 0.05, hexc("#bfe6f2"))  # the lens
        c.line([(0.24, 0.62), (0.44, 0.42)], shade(m, 1.5), 0.02)
    return draw


def raft():
    """The Surveyor's raft (Crafting): logs lashed with thread, and a pole."""
    wood, dark, rope = hexc("#a8784a"), hexc("#6b4426"), hexc("#e0d0a0")

    def draw(c):
        c.line([(0.20, 0.14), (0.78, 0.86)], dark, 0.04)  # the pole
        for i in range(5):
            y = 0.40 + i * 0.09
            c.rect(0.10, y, 0.90, y + 0.08, wood if i % 2 else shade(wood, 0.88))
            c.circle(0.10, y + 0.04, 0.04, shade(wood, 1.3))
        for x in (0.26, 0.74):
            c.line([(x, 0.38), (x, 0.86)], rope, 0.035)
    return draw
