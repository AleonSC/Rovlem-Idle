"""Style armour: Ranged leather, Magic robes"""

from .core import hexc, shade


# Leather tiers (ContentDb.LeatherTiers): hide colour, stitching/trim colour
LEATHER = {"leather": ("#9a6a3c", "#e6dcc4"), "hardleather": ("#5a3520", "#a8b0b8"), "snakeskin": ("#8a7c34", "#2e2226"), "pigskin": ("#d08a7c", "#6a3a34"), "trollhide": ("#6a7a52", "#3a3226"),
           "frostfur": ("#d4e2ea", "#5a8ab0"), "wyvernhide": ("#3f7a62", "#c9b26a"), "shadowhide": ("#3a3454", "#8fd8c8"), "drakehide": ("#9a3a2a", "#f0c04a"),
           "rifthide": ("#2a1e44", "#7ff0e0")}
# Each hide's own colours, marks and kind of pelt (hide(), below)
HIDES = {"hide_leather": ("#9a6a3c", "#e6dcc4"), "hide_hard": ("#5a3520", "#a8b0b8"), "hide_snake": ("#a3923e", "#33262a", "snake"), "hide_pig": ("#dc9688", "#7a443c", "pig"),
         "hide_troll": ("#6a7a52", "#3a3226"), "hide_frost": ("#d4e2ea", "#5a8ab0"), "hide_wyvern": ("#3f7a62", "#c9b26a"), "hide_scale": ("#4a6e80", "#c4d4dc"),
         "hide_shadow": ("#453e66", "#8fd8c8", "shadow"), "hide_drake": ("#9a3a2a", "#f0c04a"), "hide_rift": ("#2a1e44", "#7ff0e0"),
         "hide_bog": ("#4e6a3a", "#a8b868"), "hide_fox": ("#cc6428", "#fff0dc", "fox")}
# Robe tiers (ContentDb.RobeTiers): cloth colour, the tier's glyph for the trim
ROBES = {"apprentice": ("#5a6aa8", "air"), "initiate": ("#6a5a3a", "earth"), "adept": ("#a83a3a", "fire"), "scholar": ("#3a6a5a", "dust"), "mystic": ("#3a4a8a", "storm"),
         "sage": ("#6a7a3a", "steam"), "arcane": ("#4a2a5a", "magma"), "archmage": ("#6a2a3a", "void"), "void": ("#22182e", "void"),
         "astral": ("#1e2a5a", "soul")}


def hide(col, trim, kind="pelt"):
    """A stretched-out pelt: four legs and a scruffy edge; or a shed snakeskin, a pig's hide, a wraith's, a fox's with its brush."""
    h, t = hexc(col), hexc(trim)
    if kind != "pelt":
        return {"snake": snakeskin, "pig": pigskin, "shadow": shadowhide, "fox": foxpelt}[kind](h, t)

    def draw(c):
        c.poly([(0.20, 0.20), (0.36, 0.26), (0.64, 0.26), (0.80, 0.20), (0.74, 0.40), (0.78, 0.62), (0.86, 0.82), (0.66, 0.76),
                (0.50, 0.86), (0.34, 0.76), (0.14, 0.82), (0.22, 0.62), (0.26, 0.40)], h)
        c.poly([(0.50, 0.26), (0.64, 0.26), (0.80, 0.20), (0.74, 0.40), (0.78, 0.62), (0.86, 0.82), (0.66, 0.76), (0.50, 0.86)], shade(h, 0.8))
        c.ellipse(0.34, 0.36, 0.66, 0.70, shade(h, 1.15))
        c.line([(0.50, 0.30), (0.50, 0.80)], shade(h, 0.65), 0.025)  # spine
        for x, y in ((0.40, 0.44), (0.58, 0.56), (0.44, 0.64)):
            c.circle(x, y, 0.025, shade(t, 0.9))  # markings
    return draw


def snakeskin(h, t):
    """A long shed skin laid in an S, dark diamonds down it."""
    way = [(0.80, 0.14), (0.52, 0.13), (0.24, 0.22), (0.24, 0.40), (0.50, 0.48), (0.77, 0.57), (0.78, 0.76), (0.52, 0.84), (0.20, 0.85)]

    def draw(c):
        c.line(way, h, 0.19)
        c.line([(x, y + 0.05) for x, y in way], shade(h, 0.78), 0.07)  # its far edge, in shade
        for (x0, y0), (x1, y1) in zip(way, way[1:]):
            for k in (0.0, 0.5):
                x, y = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
                c.poly([(x - 0.075, y), (x, y - 0.06), (x + 0.075, y), (x, y + 0.06)], t)
                c.circle(x, y, 0.018, shade(h, 1.3))
        c.poly([(0.78, 0.05), (0.94, 0.10), (0.94, 0.18), (0.78, 0.23)], shade(h, 1.12))  # the head's end
        c.circle(0.86, 0.12, 0.02, t)
    return draw


def pigskin(h, t):
    """Wide and pink, the ears still on, a curl of tail."""
    def draw(c):
        c.poly([(0.30, 0.14), (0.40, 0.22), (0.60, 0.22), (0.70, 0.14), (0.74, 0.30), (0.88, 0.32), (0.82, 0.50), (0.88, 0.78), (0.72, 0.76),
                (0.50, 0.84), (0.28, 0.76), (0.12, 0.78), (0.18, 0.50), (0.12, 0.32), (0.26, 0.30)], h)
        c.poly([(0.50, 0.22), (0.60, 0.22), (0.70, 0.14), (0.74, 0.30), (0.88, 0.32), (0.82, 0.50), (0.88, 0.78), (0.72, 0.76), (0.50, 0.84)], shade(h, 0.84))
        c.ellipse(0.32, 0.32, 0.64, 0.66, shade(h, 1.12))
        for x in (0.345, 0.655):
            c.circle(x, 0.22, 0.03, shade(h, 0.66))  # inside the ears
        for x, y in ((0.40, 0.42), (0.56, 0.50), (0.44, 0.62), (0.62, 0.66), (0.30, 0.60)):
            c.line([(x, y), (x + 0.02, y + 0.05)], t, 0.02)  # bristles
        c.line([(0.50, 0.82), (0.56, 0.88), (0.50, 0.92), (0.46, 0.88)], shade(h, 0.8), 0.03)
    return draw


def shadowhide(h, t):
    """A ragged dark sheet coming apart at the hem, a cold light in its seams."""
    def draw(c):
        c.poly([(0.28, 0.14), (0.50, 0.22), (0.74, 0.12), (0.84, 0.34), (0.78, 0.56), (0.86, 0.80), (0.74, 0.70), (0.66, 0.92), (0.56, 0.72),
                (0.46, 0.94), (0.38, 0.72), (0.26, 0.90), (0.24, 0.66), (0.12, 0.74), (0.20, 0.46), (0.14, 0.30)], h)
        c.poly([(0.50, 0.22), (0.74, 0.12), (0.84, 0.34), (0.78, 0.56), (0.86, 0.80), (0.74, 0.70), (0.66, 0.92), (0.56, 0.72)], shade(h, 0.72))
        c.ellipse(0.30, 0.28, 0.58, 0.56, shade(h, 1.28))
        c.line([(0.34, 0.24), (0.42, 0.44), (0.38, 0.68)], t, 0.025)
        c.line([(0.64, 0.26), (0.60, 0.46), (0.68, 0.70)], shade(t, 0.8), 0.025)
        for x, y in ((0.14, 0.88), (0.90, 0.62), (0.52, 0.10)):
            c.circle(x, y, 0.02, t)  # wisps let go
    return draw


def foxpelt(h, t):
    """A small red pelt, white down the belly, dark paws and a white-tipped brush."""
    def draw(c):
        dark = hexc("#3a2424")
        c.poly([(0.24, 0.16), (0.38, 0.24), (0.56, 0.24), (0.70, 0.16), (0.66, 0.36), (0.68, 0.52), (0.76, 0.68), (0.60, 0.64), (0.34, 0.64), (0.18, 0.68), (0.26, 0.52), (0.28, 0.36)], h)
        c.poly([(0.47, 0.24), (0.56, 0.24), (0.70, 0.16), (0.66, 0.36), (0.68, 0.52), (0.76, 0.68), (0.60, 0.64), (0.47, 0.64)], shade(h, 0.8))
        c.ellipse(0.38, 0.32, 0.56, 0.58, t)
        for x, y in ((0.26, 0.19), (0.68, 0.19), (0.21, 0.66), (0.73, 0.66)):
            c.circle(x, y, 0.045, dark)
        c.line([(0.47, 0.62), (0.52, 0.74), (0.66, 0.84)], h, 0.14)
        c.line([(0.50, 0.76), (0.64, 0.87)], shade(h, 0.8), 0.05)
        c.circle(0.76, 0.87, 0.065, t)
    return draw


def thread():
    """A wooden spool wound with pale flax thread, a loose end hanging off."""
    wood, cord = hexc("#8a6237"), hexc("#e6dcc4")

    def draw(c):
        c.rect(0.26, 0.16, 0.74, 0.26, wood)  # top and bottom flanges
        c.rect(0.26, 0.74, 0.74, 0.84, shade(wood, 0.8))
        c.rect(0.32, 0.26, 0.68, 0.74, cord)
        c.rect(0.50, 0.26, 0.68, 0.74, shade(cord, 0.82))
        for y in (0.34, 0.44, 0.54, 0.64):
            c.line([(0.32, y), (0.68, y + 0.04)], shade(cord, 0.7), 0.015)
        c.line([(0.68, 0.60), (0.80, 0.72), (0.76, 0.90)], cord, 0.025)
    return draw


def cotton():
    """Three fluffy white bolls on a brown husk."""
    husk, fluff = hexc("#7a5130"), hexc("#f4f0e8")

    def draw(c):
        c.line([(0.50, 0.90), (0.50, 0.62)], hexc("#5f7a3a"), 0.05)
        c.poly([(0.30, 0.66), (0.50, 0.56), (0.70, 0.66), (0.50, 0.76)], husk)
        for x, y, r in ((0.34, 0.46, 0.17), (0.66, 0.46, 0.17), (0.50, 0.34, 0.19)):
            c.circle(x, y, r, shade(fluff, 0.85))
            c.circle(x - 0.02, y - 0.02, r - 0.03, fluff)
    return draw


def cloth():
    """A folded bolt of woven cotton cloth."""
    cl = hexc("#e8dcc0")

    def draw(c):
        c.poly([(0.14, 0.40), (0.62, 0.24), (0.86, 0.36), (0.38, 0.54)], shade(cl, 1.1))  # top fold
        c.poly([(0.14, 0.40), (0.38, 0.54), (0.38, 0.80), (0.14, 0.66)], shade(cl, 0.9))
        c.poly([(0.38, 0.54), (0.86, 0.36), (0.86, 0.62), (0.38, 0.80)], shade(cl, 0.75))
        for y in (0.60, 0.68):
            c.line([(0.40, y), (0.84, y - 0.16)], shade(cl, 0.6), 0.015)  # layers
        c.line([(0.30, 0.38), (0.70, 0.26)], hexc("#c9a678"), 0.02)  # weave
    return draw
