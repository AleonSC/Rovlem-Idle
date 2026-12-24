"""Style armour: Ranged leather, Magic robes, and what they are sewn from"""
import math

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
# Robe tiers (ContentDb.RobeTiers): cloth colour, trim
ROBES = {"linen": ("#d3c298", "#6f8fd0"), "cotton": ("#5a86bc", "#e9e4da"), "shroud": ("#74776c", "#d6ceb2"), "wool": ("#4c7a4e", "#f1e7cf"),
         "spidersilk": ("#bcc0d8", "#3c2e52"), "harpy": ("#b26c34", "#f0e2c4"), "mothsilk": ("#b86aa0", "#f0c86a"), "wispweave": ("#2c6a68", "#8fd0a0"),
         "phoenix": ("#cc3626", "#ffc24a"), "astral": ("#1e2a5a", "#f06a9a")}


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


def lit(draw, *cols):
    """The draw function, its pixels of these colours shedding a soft light."""
    cols = {hexc(x)[:3] for x in cols}

    def glow(img):
        from .worn.pixels import halo  # (worn.looks reads this file)
        px = img.load()
        return halo(img, {(x, y): px[x, y] for x in range(img.width) for y in range(img.height) if px[x, y][3] == 255 and px[x, y][:3] in cols})
    draw.glow = glow
    return draw


def folded(c, col, edge=None):
    """Cloth folded into a thick square: its top, its two sides, the layers down the front; edge: the selvedge along the fold."""
    c.poly([(0.10, 0.42), (0.58, 0.24), (0.90, 0.38), (0.42, 0.58)], shade(col, 1.14))
    c.poly([(0.10, 0.42), (0.42, 0.58), (0.42, 0.86), (0.10, 0.70)], col)
    c.poly([(0.42, 0.58), (0.90, 0.38), (0.90, 0.66), (0.42, 0.86)], shade(col, 0.74))
    for y in (0.665, 0.76):
        c.line([(0.11, y - 0.155), (0.42, y), (0.89, y - 0.20)], shade(col, 0.56), 0.02)
    if edge:
        c.line([(0.11, 0.425), (0.42, 0.58), (0.89, 0.385)], edge, 0.035)


def linen_cloth():
    """Oat-coloured linen tied up with twine, a sprig of blue flax tucked in."""
    cl, twine, blue = hexc("#d3c298"), hexc("#8a6234"), hexc("#6f93dc")

    def draw(c):
        folded(c, cl)
        c.line([(0.26, 0.50), (0.26, 0.78)], twine, 0.04)
        c.line([(0.26, 0.50), (0.74, 0.31)], twine, 0.04)
        c.line([(0.66, 0.48), (0.66, 0.75)], shade(twine, 0.8), 0.04)
        c.line([(0.34, 0.33), (0.66, 0.48)], twine, 0.04)
        c.line([(0.40, 0.44), (0.56, 0.18)], hexc("#6a8a48"), 0.035)
        for x, y in ((0.58, 0.15), (0.45, 0.22), (0.66, 0.26)):
            c.circle(x, y, 0.07, blue)
            c.circle(x, y, 0.022, hexc("#ffe08a"))
    return draw


def shroud_cloth():
    """A roll of grave wrappings, its end trailing and frayed."""
    cl = hexc("#aaa68e")

    def draw(c):
        c.poly([(0.30, 0.70), (0.92, 0.66), (0.88, 0.72), (0.94, 0.76), (0.87, 0.80), (0.92, 0.86), (0.30, 0.90)], shade(cl, 0.84))
        c.line([(0.40, 0.80), (0.82, 0.77)], shade(cl, 0.62), 0.02)
        c.poly([(0.40, 0.14), (0.74, 0.14), (0.74, 0.70), (0.40, 0.90)], shade(cl, 0.72))
        c.ellipse(0.56, 0.14, 0.90, 0.74, shade(cl, 0.72))
        c.ellipse(0.10, 0.14, 0.72, 0.90, cl)
        c.ellipse(0.19, 0.25, 0.63, 0.79, shade(cl, 0.66))
        c.ellipse(0.23, 0.30, 0.59, 0.74, shade(cl, 1.12))
        c.ellipse(0.31, 0.40, 0.51, 0.64, shade(cl, 0.66))
        c.ellipse(0.355, 0.455, 0.465, 0.585, hexc("#3a3830"))
        for x, y in ((0.74, 0.30), (0.79, 0.50), (0.17, 0.42)):
            c.line([(x, y), (x + 0.03, y + 0.09)], hexc("#7a6a4c"), 0.03)  # stains
    return draw


def wool_cloth():
    """Thick green wool, the fleece still on its underside where the corner is turned back."""
    cl, fl = hexc("#4c7a4e"), hexc("#f1e7cf")

    def draw(c):
        folded(c, cl)
        for x, y in ((0.14, 0.45), (0.21, 0.485), (0.28, 0.52), (0.35, 0.555), (0.42, 0.575), (0.51, 0.54), (0.60, 0.505), (0.69, 0.465), (0.78, 0.43), (0.86, 0.395)):
            c.circle(x, y, 0.05, fl if x < 0.44 else shade(fl, 0.84))
        for x, y in ((0.30, 0.37), (0.42, 0.33), (0.54, 0.29), (0.44, 0.45), (0.56, 0.41), (0.68, 0.37)):
            c.line([(x, y), (x + 0.05, y + 0.02)], shade(cl, 0.8), 0.022)  # the knit
        for x in (0.18, 0.28):
            c.line([(x, 0.62 + x * 0.4), (x, 0.70 + x * 0.4)], shade(cl, 0.72), 0.022)
    return draw


def spider_silk():
    """A bundle of silver silk wound on a black twig, a small spider let down from it."""
    silk, dark = hexc("#c4c8de"), hexc("#2e2240")

    def draw(c):
        c.line([(0.10, 0.80), (0.90, 0.14)], shade(hexc("#5a4632"), 0.8), 0.06)
        c.poly([(0.18, 0.62), (0.34, 0.34), (0.60, 0.18), (0.78, 0.16), (0.82, 0.32), (0.70, 0.56), (0.44, 0.76), (0.24, 0.78)], silk)
        c.poly([(0.24, 0.78), (0.44, 0.76), (0.70, 0.56), (0.82, 0.32), (0.78, 0.16), (0.74, 0.32), (0.58, 0.52), (0.36, 0.68)], shade(silk, 0.72))
        for a, b in (((0.30, 0.40), (0.50, 0.72)), ((0.42, 0.29), (0.62, 0.62)), ((0.55, 0.21), (0.74, 0.50)), ((0.22, 0.56), (0.36, 0.77))):
            c.line([a, b], shade(silk, 0.56), 0.022)
        for a, b in (((0.36, 0.50), (0.56, 0.32)), ((0.44, 0.62), (0.66, 0.42))):
            c.line([a, b], shade(silk, 1.3), 0.03)
        c.line([(0.80, 0.34), (0.80, 0.66)], shade(silk, 1.2), 0.018)
        for x, y in ((0.67, 0.68), (0.66, 0.78), (0.93, 0.68), (0.94, 0.78)):
            c.line([(0.80, 0.74), (x, y)], dark, 0.028)
        c.circle(0.80, 0.75, 0.075, dark)
        c.line([(0.775, 0.77), (0.825, 0.77)], hexc("#ff4a4a"), 0.03)
    return draw


def plume(way, col, tip, wide=0.13, bars=None):
    """A long feather up the way (points from quill to tip): a dark half, a light half, notches in its edge, a pale tip."""
    def at(t):
        i = min(int(t * (len(way) - 1)), len(way) - 2)
        k = t * (len(way) - 1) - i
        (x0, y0), (x1, y1) = way[i], way[i + 1]
        d = math.hypot(x1 - x0, y1 - y0)
        return x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, (y1 - y0) / d, -(x1 - x0) / d

    def draw(c):
        for side, k in ((-1, 1.0), (1, 0.76)):
            pts = [at(0.16)[:2]]
            for i in range(9):
                t = 0.18 + i / 8 * 0.76
                x, y, nx, ny = at(t)
                w = wide * math.sin(min(1, (t - 0.1) * 1.9) * math.pi / 2) * (1 if t < 0.7 else 1 - (t - 0.7) * 2.1)
                w *= 0.80 if i in (3, 6) else 1  # where the barbs have parted
                pts.append((x + nx * w * side, y + ny * w * side))
            pts.append(at(1.0)[:2])
            c.poly(pts + [at(t)[:2] for t in (0.8, 0.6, 0.4)], shade(col, k))
            for t0 in bars or ():
                (x, y, nx, ny), (u, v, _, _) = at(t0), at(t0 + 0.05)
                c.line([(x, y), (u + nx * wide * 0.86 * side, v + ny * wide * 0.86 * side)], shade(tip, k), 0.045)
            (x, y, nx, ny), end = at(0.80), at(1.0)
            c.poly([(x, y), (x + nx * wide * 0.72 * side, y + ny * wide * 0.72 * side), end[:2]], shade(tip, k))
        c.line([at(0)[:2], at(0.3)[:2], at(0.6)[:2], at(0.92)[:2]], shade(col, 0.5), 0.028)
    return draw


def harpy_feather():
    """A big russet flight feather barred with cream, a smaller one behind it."""
    a = plume([(0.62, 0.92), (0.66, 0.62), (0.76, 0.36), (0.90, 0.16)], hexc("#7c4a2c"), hexc("#d8c49a"), 0.10)
    b = plume([(0.40, 0.94), (0.36, 0.68), (0.32, 0.38), (0.40, 0.06)], hexc("#b26c34"), hexc("#f4e8cc"), 0.17, bars=(0.36, 0.56))

    def draw(c):
        a(c)
        b(c)
    return draw


def moth_silk():
    """Rose silk with a gem moth's eye woven in, its edge all down."""
    cl, fl, gold, blue = hexc("#b86aa0"), hexc("#f3e6d8"), hexc("#f0c86a"), hexc("#3f74e0")

    def draw(c):
        folded(c, cl)
        for x, y in ((0.13, 0.70), (0.20, 0.74), (0.27, 0.77), (0.34, 0.81), (0.42, 0.85), (0.51, 0.82), (0.60, 0.78), (0.69, 0.74), (0.78, 0.70), (0.87, 0.66)):
            c.circle(x, y, 0.045, fl if x < 0.44 else shade(fl, 0.82))
        c.ellipse(0.31, 0.27, 0.69, 0.53, gold)
        c.ellipse(0.37, 0.31, 0.63, 0.49, blue)
        c.poly([(0.50, 0.33), (0.58, 0.40), (0.50, 0.47), (0.42, 0.40)], hexc("#8fd0ff"))
        c.circle(0.47, 0.375, 0.022, hexc("#ffffff"))
    return draw


def wispweave_cloth():
    """Marsh-dark cloth with lights moving in the weave and one that got out."""
    cl = hexc("#2c6a68")

    def draw(c):
        folded(c, cl, edge=hexc("#8fd0a0"))
        for x, y in ((0.36, 0.42), (0.62, 0.36), (0.24, 0.66), (0.58, 0.68), (0.78, 0.54)):
            c.circle(x, y, 0.04, hexc("#8af5b4"))
        c.poly([(0.42, 0.26), (0.42, 0.17), (0.50, 0.06), (0.53, 0.13), (0.60, 0.17), (0.58, 0.27), (0.50, 0.31)], hexc("#8af5b4"))
        c.circle(0.50, 0.23, 0.04, hexc("#f2fff0"))
    return lit(draw, "#8af5b4", "#f2fff0")


def phoenix_plume():
    """A tail plume still alight: red to gold, an eye at its end, sparks coming off it."""
    red, fire, gold = hexc("#cc3626"), hexc("#f0822a"), hexc("#ffc24a")

    def draw(c):
        c.poly([(0.34, 0.72), (0.18, 0.60), (0.24, 0.56), (0.12, 0.40), (0.24, 0.42), (0.18, 0.20), (0.34, 0.28), (0.40, 0.06), (0.52, 0.18), (0.68, 0.04), (0.68, 0.20), (0.88, 0.20),
                (0.78, 0.34), (0.90, 0.44), (0.72, 0.48), (0.74, 0.60), (0.56, 0.62), (0.48, 0.76)], fire)
        c.poly([(0.36, 0.70), (0.28, 0.48), (0.32, 0.30), (0.50, 0.18), (0.70, 0.24), (0.74, 0.38), (0.62, 0.54), (0.46, 0.70)], red)
        c.poly([(0.40, 0.70), (0.62, 0.54), (0.74, 0.38), (0.70, 0.24), (0.62, 0.40), (0.46, 0.60)], shade(red, 0.74))
        c.ellipse(0.38, 0.22, 0.66, 0.48, gold)
        c.ellipse(0.44, 0.27, 0.60, 0.43, hexc("#7a2a6a"))
        c.circle(0.50, 0.33, 0.035, hexc("#fff6c8"))
        c.line([(0.28, 0.94), (0.36, 0.76), (0.46, 0.52)], gold, 0.045)
        for x, y in ((0.82, 0.68), (0.14, 0.76), (0.66, 0.78)):
            c.circle(x, y, 0.025, gold)
    return lit(draw, "#ffc24a", "#fff6c8")


def astral_silk():
    """A fold of night sky, its stars still shining."""
    cl = hexc("#28387a")

    def draw(c):
        folded(c, cl, edge=hexc("#f06a9a"))
        for x, y in ((0.30, 0.40), (0.60, 0.32), (0.72, 0.40), (0.18, 0.56), (0.32, 0.70), (0.54, 0.64), (0.80, 0.52)):
            c.circle(x, y, 0.02, hexc("#fff0c4"))
        for a, b in (((0.46, 0.33), (0.46, 0.47)), ((0.39, 0.40), (0.53, 0.40))):
            c.line([a, b], hexc("#fff0c4"), 0.03)
        c.circle(0.46, 0.40, 0.03, hexc("#ffffff"))
    return lit(draw, "#fff0c4", "#ffffff")


# Sorcery's fabrics (ContentDb.RobeTiers), one a tier, in the colours of its robes; plain cloth() is the second.
FABRICS = {"cloth_linen": linen_cloth, "cloth_shroud": shroud_cloth, "cloth_wool": wool_cloth, "cloth_spider": spider_silk, "cloth_harpy": harpy_feather,
           "cloth_moth": moth_silk, "cloth_wisp": wispweave_cloth, "cloth_phoenix": phoenix_plume, "cloth_astral": astral_silk}
