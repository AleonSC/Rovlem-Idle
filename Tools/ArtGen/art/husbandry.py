"""Husbandry: animals kept in pens (ContentDb.Husbandry), their produce and a stablehand's barn chores."""

from PIL import Image, ImageDraw, ImageOps

from .core import hexc, shade
from .pets import _eye

INK = (20, 14, 10, 255)


def _shadow(c, x0=0.18, x1=0.82, y=0.90):
    c.ellipse(x0, y - 0.04, x1, y + 0.05, (0, 0, 0, 70))


def _legs(c, xs, top, bottom, col, w=0.05):
    for x in xs:
        c.line([(x, top), (x, bottom)], col, w)


# ---------------- Animals (each faces left, like the chicken) ----------------

def hen():
    """A speckled brown hen."""
    body, red, beak = hexc("#a8683a"), hexc("#d23b30"), hexc("#e8a533")

    def draw(c):
        _shadow(c, 0.24, 0.76)
        c.line([(0.42, 0.70), (0.40, 0.88)], beak, 0.03)
        c.line([(0.56, 0.70), (0.58, 0.88)], beak, 0.03)
        c.poly([(0.66, 0.40), (0.88, 0.22), (0.84, 0.50)], shade(body, 0.7))  # tail
        c.ellipse(0.20, 0.36, 0.78, 0.78, body)
        c.ellipse(0.24, 0.58, 0.76, 0.78, shade(body, 0.82))
        c.ellipse(0.40, 0.46, 0.68, 0.64, shade(body, 0.75))  # wing
        for x, y in ((0.30, 0.56), (0.52, 0.68), (0.62, 0.54), (0.36, 0.70)):
            c.circle(x, y, 0.02, hexc("#e8c89a"))
        c.circle(0.32, 0.32, 0.14, body)
        c.poly([(0.24, 0.18), (0.28, 0.12), (0.32, 0.18), (0.36, 0.13), (0.38, 0.22), (0.26, 0.22)], red)
        c.poly([(0.16, 0.32), (0.06, 0.36), (0.17, 0.39)], beak)
        c.ellipse(0.18, 0.38, 0.24, 0.48, red)
        c.circle(0.28, 0.30, 0.025, INK)
    return draw


def duck():
    """A white duck with a green head."""
    white, green, beak = hexc("#eeeae0"), hexc("#3f8a4a"), hexc("#e8a533")

    def draw(c):
        _shadow(c, 0.20, 0.82)
        c.line([(0.44, 0.76), (0.42, 0.88)], beak, 0.04)
        c.line([(0.58, 0.76), (0.60, 0.88)], beak, 0.04)
        c.poly([(0.74, 0.50), (0.92, 0.42), (0.86, 0.62)], shade(white, 0.85))
        c.ellipse(0.18, 0.46, 0.84, 0.82, white)
        c.ellipse(0.22, 0.64, 0.80, 0.82, shade(white, 0.85))
        c.ellipse(0.42, 0.52, 0.74, 0.68, shade(white, 0.88))
        c.rect(0.26, 0.38, 0.36, 0.52, white)
        c.circle(0.30, 0.30, 0.12, green)
        c.ellipse(0.06, 0.30, 0.22, 0.38, beak)
        c.rect(0.24, 0.40, 0.38, 0.43, white)  # collar
        _eye(c, 0.28, 0.27, 0.03)
    return draw


def rabbit():
    """A fluffy cream angora rabbit."""
    fur, pink = hexc("#e8dcc8"), hexc("#e8a0a8")

    def draw(c):
        _shadow(c, 0.18, 0.86)
        c.ellipse(0.28, 0.46, 0.88, 0.88, shade(fur, 0.8))
        c.ellipse(0.30, 0.44, 0.86, 0.84, fur)
        for x, y in ((0.40, 0.48), (0.58, 0.46), (0.74, 0.52), (0.82, 0.66)):  # fluff
            c.circle(x, y, 0.07, fur)
        c.circle(0.88, 0.70, 0.07, hexc("#fffaf0"))
        c.ellipse(0.10, 0.40, 0.46, 0.76, fur)
        for x0 in (0.16, 0.28):
            c.ellipse(x0, 0.06, x0 + 0.11, 0.46, shade(fur, 0.88))
            c.ellipse(x0 + 0.03, 0.10, x0 + 0.08, 0.40, pink)
        _eye(c, 0.22, 0.54, 0.035)
        c.circle(0.10, 0.62, 0.025, hexc("#d07080"))
    return draw


def goat():
    """A white nanny goat with curved horns and a beard."""
    coat, horn, hoof = hexc("#e4ddd0"), hexc("#a8946e"), hexc("#4a3a2c")

    def draw(c):
        _shadow(c)
        _legs(c, (0.32, 0.42, 0.64, 0.74), 0.62, 0.90, shade(coat, 0.85))
        for x in (0.32, 0.42, 0.64, 0.74):
            c.rect(x - 0.025, 0.86, x + 0.025, 0.90, hoof)
        c.ellipse(0.24, 0.38, 0.84, 0.70, coat)
        c.ellipse(0.28, 0.54, 0.80, 0.70, shade(coat, 0.88))
        c.poly([(0.82, 0.44), (0.92, 0.36), (0.88, 0.50)], coat)  # tail
        c.poly([(0.22, 0.46), (0.30, 0.22), (0.40, 0.44)], coat)  # neck
        c.ellipse(0.08, 0.18, 0.34, 0.40, coat)
        c.line([(0.24, 0.20), (0.34, 0.06), (0.44, 0.10)], horn, 0.04)
        c.poly([(0.12, 0.36), (0.18, 0.52), (0.22, 0.36)], shade(coat, 0.75))  # beard
        c.ellipse(0.28, 0.22, 0.40, 0.28, shade(coat, 0.8))  # ear
        _eye(c, 0.20, 0.26, 0.03)
    return draw


def sheep():
    """A woolly ewe: a fluffy white fleece, a dark face and legs."""
    wool, face = hexc("#efeae0"), hexc("#3a3030")

    def draw(c):
        _shadow(c)
        _legs(c, (0.34, 0.44, 0.62, 0.72), 0.66, 0.90, face)
        for x, y, r in ((0.40, 0.44, 0.16), (0.58, 0.40, 0.17), (0.74, 0.48, 0.14), (0.48, 0.60, 0.16), (0.66, 0.62, 0.15), (0.32, 0.58, 0.12)):
            c.circle(x, y + 0.02, r, shade(wool, 0.8))
            c.circle(x, y, r, wool)
        c.ellipse(0.08, 0.30, 0.30, 0.58, face)
        c.ellipse(0.04, 0.34, 0.14, 0.42, face)  # ear
        c.circle(0.22, 0.32, 0.07, wool)  # topknot
        c.circle(0.14, 0.42, 0.025, (240, 232, 210, 255))
    return draw


def pig():
    """A pink pig with a curly tail."""
    pinkc, snout = hexc("#e8a2a8"), hexc("#d07a86")

    def draw(c):
        _shadow(c)
        _legs(c, (0.32, 0.44, 0.62, 0.74), 0.66, 0.90, shade(pinkc, 0.8), 0.06)
        c.ellipse(0.18, 0.36, 0.86, 0.78, pinkc)
        c.ellipse(0.22, 0.58, 0.82, 0.78, shade(pinkc, 0.88))
        c.line([(0.86, 0.48), (0.92, 0.42), (0.88, 0.38), (0.94, 0.34)], snout, 0.03)
        c.ellipse(0.06, 0.48, 0.22, 0.66, snout)
        c.circle(0.11, 0.57, 0.02, shade(snout, 0.6))
        c.circle(0.17, 0.57, 0.02, shade(snout, 0.6))
        c.poly([(0.22, 0.38), (0.30, 0.26), (0.34, 0.42)], shade(pinkc, 0.85))
        _eye(c, 0.26, 0.48, 0.03)
    return draw


def cow():
    """A black and white milking cow."""
    white, black, muzzle = hexc("#f0ece4"), hexc("#2a2624"), hexc("#e8a8a0")

    def draw(c):
        _shadow(c, 0.10, 0.90)
        _legs(c, (0.30, 0.40, 0.66, 0.78), 0.62, 0.90, white, 0.06)
        for x in (0.30, 0.40, 0.66, 0.78):
            c.rect(x - 0.03, 0.86, x + 0.03, 0.90, black)
        c.rect(0.24, 0.34, 0.86, 0.66, white)
        c.ellipse(0.36, 0.38, 0.54, 0.54, black)
        c.ellipse(0.62, 0.48, 0.80, 0.64, black)
        c.line([(0.86, 0.38), (0.92, 0.64)], white, 0.025)
        c.circle(0.92, 0.66, 0.025, black)
        c.ellipse(0.56, 0.62, 0.66, 0.72, muzzle)  # udder
        c.ellipse(0.06, 0.24, 0.32, 0.54, white)
        c.ellipse(0.04, 0.42, 0.24, 0.58, muzzle)
        c.ellipse(0.16, 0.26, 0.30, 0.38, black)
        c.line([(0.12, 0.24), (0.08, 0.16)], hexc("#d8ccb0"), 0.03)
        c.line([(0.26, 0.24), (0.30, 0.16)], hexc("#d8ccb0"), 0.03)
        _eye(c, 0.14, 0.36, 0.03)
    return draw


def yak():
    """A shaggy brown yak with long horns."""
    coat, horn = hexc("#5a3e2a"), hexc("#d8ccb0")

    def draw(c):
        _shadow(c, 0.10, 0.90)
        _legs(c, (0.30, 0.42, 0.66, 0.78), 0.70, 0.90, shade(coat, 0.7), 0.06)
        c.ellipse(0.20, 0.28, 0.88, 0.76, coat)
        c.ellipse(0.30, 0.20, 0.56, 0.44, coat)  # hump
        for x in range(6):  # shaggy fringe
            xx = 0.26 + x * 0.11
            c.poly([(xx - 0.05, 0.66), (xx + 0.05, 0.66), (xx, 0.80)], shade(coat, 0.85))
        c.ellipse(0.04, 0.36, 0.30, 0.64, shade(coat, 0.8))
        c.line([(0.10, 0.38), (0.02, 0.26), (0.06, 0.18)], horn, 0.04)
        c.line([(0.24, 0.38), (0.32, 0.26), (0.28, 0.18)], horn, 0.04)
        c.ellipse(0.06, 0.54, 0.20, 0.64, shade(coat, 0.55))
        _eye(c, 0.12, 0.46, 0.03)
    return draw


def golden_ram():
    """A ram with a shining golden fleece and curled horns."""
    gold, face, horn = hexc("#e8b84a"), hexc("#f0e2c0"), hexc("#a87a3a")

    def draw(c):
        _shadow(c)
        _legs(c, (0.34, 0.44, 0.62, 0.72), 0.66, 0.90, face)
        for x, y, r in ((0.40, 0.44, 0.16), (0.58, 0.40, 0.17), (0.74, 0.48, 0.14), (0.48, 0.60, 0.16), (0.66, 0.62, 0.15), (0.32, 0.58, 0.12)):
            c.circle(x, y + 0.02, r, shade(gold, 0.75))
            c.circle(x, y, r, gold)
        for x, y in ((0.50, 0.34), (0.66, 0.42), (0.42, 0.56)):  # glints
            c.circle(x, y, 0.025, hexc("#fff4c0"))
        c.ellipse(0.08, 0.30, 0.30, 0.58, face)
        c.circle(0.22, 0.30, 0.09, shade(horn, 0.75))
        c.circle(0.22, 0.30, 0.06, horn)
        c.circle(0.22, 0.30, 0.025, shade(horn, 0.6))
        _eye(c, 0.14, 0.40, 0.03)
    return draw


def bison():
    """A bison: a dark woolly hump and mane over a brown body, short curved horns."""
    body, mane, horn = hexc("#6a4a32"), hexc("#3e2a1c"), hexc("#d8ccb0")

    def draw(c):
        _shadow(c, 0.08, 0.92)
        _legs(c, (0.30, 0.42, 0.68, 0.80), 0.66, 0.90, shade(body, 0.6), 0.06)
        c.ellipse(0.40, 0.38, 0.92, 0.74, body)  # haunch
        c.ellipse(0.16, 0.20, 0.60, 0.76, mane)  # hump and mane
        for x in range(4):  # shaggy beard under the chest
            xx = 0.20 + x * 0.10
            c.poly([(xx - 0.05, 0.68), (xx + 0.05, 0.68), (xx, 0.82)], shade(mane, 0.85))
        c.line([(0.90, 0.48), (0.95, 0.66)], body, 0.025)
        c.circle(0.95, 0.68, 0.025, mane)
        c.ellipse(0.04, 0.38, 0.28, 0.68, shade(mane, 0.9))  # head
        c.ellipse(0.04, 0.56, 0.16, 0.68, shade(mane, 0.6))  # muzzle
        c.line([(0.10, 0.40), (0.04, 0.34), (0.08, 0.26)], horn, 0.035)
        c.line([(0.24, 0.40), (0.30, 0.34), (0.26, 0.26)], horn, 0.035)
        _eye(c, 0.12, 0.48, 0.03)
    return draw


# Animals (ContentDb.Husbandry): id -> (draw fn, colours of its produce that fly off at a harvest).
ANIMALS = {
    "hen": (hen, ("#efe8da", "#f2e6c8", "#a8683a")),
    "duck": (duck, ("#efe8da", "#f2e6c8", "#3f8a4a")),
    "rabbit": (rabbit, ("#e8dcc8", "#fffaf0", "#d8ccb8")),
    "goat": (goat, ("#f4f4ee", "#e4ddd0", "#a8c8e8")),
    "sheep": (sheep, ("#efeae0", "#ffffff", "#d8d0c0")),
    "pig": (pig, ("#3a2a20", "#6a5040", "#e8a2a8")),
    "cow": (cow, ("#f4f4ee", "#a8c8e8", "#8a5a38")),
    "yak": (yak, ("#5a3e2a", "#8a6a4a", "#efeae0")),
    "bison": (bison, ("#6a4a32", "#3e2a1c", "#efeae0")),
}



# ---------------- Rare variants (bred in the breeding pen) ----------------
# Each animal's rare: its own drawing recoloured (dark/light ends of a ramp blended over it) with a few sparkles.
# id -> (base animal, dark, light, sparkle).
RARES = {
    "golden_hen": ("hen", "#7a4a00", "#ffe040", "#fffbe0"),
    "jade_duck": ("duck", "#0f4a34", "#a8f0c8", "#e8fff0"),
    "moon_rabbit": ("rabbit", "#2a2e5a", "#e0e4ff", "#ffffff"),
    "silver_goat": ("goat", "#22304a", "#b8d4ff", "#ffffff"),
    "rose_pig": ("pig", "#7a0040", "#ff70b8", "#fff0f8"),
    "starry_cow": ("cow", "#1a1a4a", "#c8d0ff", "#fff4b0"),
    "frost_yak": ("yak", "#1a3a5a", "#d8f0ff", "#ffffff"),
    "white_bison": ("bison", "#9a9088", "#ffffff", "#fff4c0"),
}


def _variant(base, dark, light, sparkle):
    def make():
        inner = base()

        def draw(c):
            inner(c)
            img = c.img
            alpha = img.getchannel("A")
            tinted = ImageOps.colorize(ImageOps.grayscale(img.convert("RGB")), black=dark, white=light).convert("RGBA")
            out = Image.blend(img, tinted, 0.88)
            out.putalpha(alpha)
            c.img = out
            c.d = ImageDraw.Draw(out)
            col = hexc(sparkle)
            for x, y, r in ((0.18, 0.20, 0.07), (0.84, 0.30, 0.06), (0.60, 0.10, 0.05)):
                c.rect(x - r, y - r * 0.22, x + r, y + r * 0.22, col)
                c.rect(x - r * 0.22, y - r, x + r * 0.22, y + r, col)
        return draw
    return make


RARE_ANIMALS = {rid: (_variant(ANIMALS[b][0], d, l, sp), ANIMALS[b][1]) for rid, (b, d, l, sp) in RARES.items()}
# The Sheep's rare is drawn on its own: a ram with a golden fleece.
RARE_ANIMALS["golden_ram"] = (golden_ram, ("#e8b84a", "#fff4c0", "#c8902a"))


# ---------------- Produce ----------------

def egg():
    shell = hexc("#f2e6c8")

    def draw(c):
        _shadow(c, 0.28, 0.72, 0.86)
        c.ellipse(0.28, 0.18, 0.72, 0.86, shade(shell, 0.8))
        c.ellipse(0.30, 0.18, 0.70, 0.82, shell)
        c.ellipse(0.38, 0.28, 0.48, 0.42, hexc("#fffaf0"))
    return draw


def wool():
    w = hexc("#efeae0")

    def draw(c):
        _shadow(c, 0.16, 0.84, 0.84)
        for x, y, r in ((0.32, 0.56, 0.16), (0.52, 0.46, 0.18), (0.70, 0.58, 0.15), (0.46, 0.66, 0.15), (0.62, 0.70, 0.12)):
            c.circle(x, y + 0.02, r, shade(w, 0.78))
            c.circle(x, y, r, w)
        c.line([(0.24, 0.60), (0.78, 0.50)], hexc("#c8a060"), 0.02)  # a tie of twine
    return draw


def milk():
    """A wooden pail of milk."""
    wood, cream = hexc("#8a6237"), hexc("#f6f2e8")

    def draw(c):
        _shadow(c, 0.16, 0.84, 0.88)
        c.poly([(0.18, 0.34), (0.82, 0.34), (0.74, 0.86), (0.26, 0.86)], wood)
        for x in (0.34, 0.50, 0.66):
            c.line([(x, 0.36), (x - (x - 0.5) * 0.16, 0.84)], shade(wood, 0.75), 0.015)
        c.rect(0.20, 0.48, 0.80, 0.52, hexc("#5a5e66"))
        c.rect(0.24, 0.72, 0.76, 0.76, hexc("#5a5e66"))
        c.ellipse(0.18, 0.28, 0.82, 0.40, shade(wood, 0.8))
        c.ellipse(0.22, 0.30, 0.78, 0.38, cream)
        c.line([(0.18, 0.34), (0.50, 0.10), (0.82, 0.34)], hexc("#5a5e66"), 0.02)
    return draw


def truffle():
    t = hexc("#3a2a24")

    def draw(c):
        _shadow(c, 0.18, 0.82, 0.86)
        c.circle(0.42, 0.58, 0.22, shade(t, 0.8))
        c.circle(0.40, 0.56, 0.20, t)
        c.circle(0.66, 0.66, 0.15, shade(t, 0.85))
        for x, y in ((0.34, 0.50), (0.46, 0.62), (0.62, 0.62), (0.40, 0.66)):
            c.circle(x, y, 0.02, hexc("#6a5448"))
        c.line([(0.58, 0.40), (0.66, 0.30)], hexc("#5f8a3e"), 0.03)  # a sprig of earth's green
    return draw


def golden_fleece():
    g = hexc("#e8b84a")

    def draw(c):
        _shadow(c, 0.12, 0.88, 0.86)
        c.poly([(0.14, 0.40), (0.86, 0.34), (0.80, 0.78), (0.20, 0.82)], shade(g, 0.75))
        for x, y, r in ((0.30, 0.48, 0.13), (0.50, 0.44, 0.14), (0.70, 0.46, 0.12), (0.36, 0.66, 0.13), (0.58, 0.66, 0.13)):
            c.circle(x, y, r, g)
        for x, y in ((0.30, 0.42), (0.56, 0.40), (0.62, 0.64)):
            c.circle(x, y, 0.03, hexc("#fff4c0"))
    return draw


# ---------------- A stablehand's chores (Husbandry rank 0) ----------------

def _barn_floor(c):
    c.ellipse(0.04, 0.80, 0.96, 0.98, (0, 0, 0, 70))
    c.rect(0.04, 0.82, 0.96, 0.92, hexc("#6a4a2e"))
    for x in (0.12, 0.30, 0.52, 0.74, 0.88):
        c.line([(x, 0.82), (x + 0.06, 0.80)], hexc("#d8b860"), 0.02)  # loose straw


def chore_muck_out():
    """A stall's dirty straw and a shovel in a full barrow."""
    def draw(c):
        _barn_floor(c)
        c.ellipse(0.10, 0.62, 0.56, 0.86, hexc("#5a4428"))  # muck
        c.ellipse(0.16, 0.60, 0.50, 0.78, hexc("#7a5e38"))
        c.poly([(0.52, 0.52), (0.92, 0.52), (0.86, 0.76), (0.56, 0.76)], hexc("#8a6237"))  # barrow
        c.ellipse(0.54, 0.46, 0.90, 0.58, hexc("#5a4428"))
        c.circle(0.60, 0.82, 0.07, hexc("#3a2a1c"))
        c.line([(0.70, 0.50), (0.84, 0.10)], hexc("#7a5130"), 0.04)
        c.poly([(0.64, 0.48), (0.76, 0.48), (0.74, 0.60), (0.66, 0.60)], hexc("#9aa0a8"))
    return draw


def chore_carry_hay():
    """A stack of hay bales with a pitchfork stuck in the top one."""
    hay = hexc("#d8b860")

    def draw(c):
        _barn_floor(c)
        for x0, y0 in ((0.08, 0.60), (0.48, 0.60), (0.28, 0.36)):
            c.rect(x0, y0, x0 + 0.42, y0 + 0.24, shade(hay, 0.8))
            c.rect(x0, y0, x0 + 0.42, y0 + 0.20, hay)
            for k in (0.12, 0.30):
                c.line([(x0 + k, y0), (x0 + k, y0 + 0.24)], hexc("#a87a3a"), 0.02)
        c.line([(0.58, 0.40), (0.78, 0.06)], hexc("#7a5130"), 0.04)
        for d in (-0.04, 0.0, 0.04):
            c.line([(0.58 + d, 0.40), (0.56 + d, 0.30)], hexc("#9aa0a8"), 0.02)
    return draw


def chore_collect_eggs():
    """A nesting box of straw with eggs, and a basket."""
    straw, wood = hexc("#d8b860"), hexc("#8a6237")

    def draw(c):
        _barn_floor(c)
        c.rect(0.08, 0.40, 0.56, 0.84, wood)
        c.rect(0.12, 0.46, 0.52, 0.80, hexc("#3a2a1c"))
        c.ellipse(0.12, 0.62, 0.52, 0.82, straw)
        for x in (0.22, 0.32, 0.42):
            c.ellipse(x - 0.05, 0.60, x + 0.05, 0.72, hexc("#f2e6c8"))
        wicker = hexc("#b8884a")
        c.poly([(0.58, 0.62), (0.94, 0.62), (0.88, 0.86), (0.64, 0.86)], wicker)
        c.line([(0.60, 0.62), (0.76, 0.40), (0.92, 0.62)], shade(wicker, 0.8), 0.03)
        c.ellipse(0.66, 0.56, 0.76, 0.66, hexc("#f2e6c8"))
        c.ellipse(0.76, 0.56, 0.86, 0.66, hexc("#e8d4a8"))
    return draw


def chore_brush_horses():
    """A brush and a horse's flank with its tail."""
    coat = hexc("#8a5a32")

    def draw(c):
        _barn_floor(c)
        c.ellipse(0.06, 0.20, 0.86, 0.66, coat)
        c.ellipse(0.10, 0.36, 0.82, 0.66, shade(coat, 0.85))
        c.line([(0.84, 0.30), (0.94, 0.66)], hexc("#3a2418"), 0.06)  # tail
        c.line([(0.30, 0.60), (0.30, 0.84)], coat, 0.07)
        c.line([(0.68, 0.60), (0.68, 0.84)], coat, 0.07)
        c.rect(0.36, 0.12, 0.60, 0.22, hexc("#7a5130"))  # brush
        for x in range(8):
            c.line([(0.38 + x * 0.03, 0.22), (0.38 + x * 0.03, 0.28)], hexc("#e8d4a8"), 0.015)
    return draw


def chore_shear_sheep():
    """Shears beside a sheared fleece."""
    w = hexc("#efeae0")

    def draw(c):
        _barn_floor(c)
        for x, y, r in ((0.24, 0.66, 0.14), (0.40, 0.60, 0.15), (0.56, 0.66, 0.13), (0.34, 0.74, 0.12)):
            c.circle(x, y + 0.02, r, shade(w, 0.8))
            c.circle(x, y, r, w)
        steel = hexc("#b8bec8")
        c.poly([(0.66, 0.20), (0.72, 0.18), (0.80, 0.56), (0.76, 0.58)], steel)
        c.poly([(0.84, 0.20), (0.90, 0.22), (0.80, 0.58), (0.76, 0.56)], shade(steel, 0.85))
        c.ellipse(0.70, 0.56, 0.86, 0.70, hexc("#7a5130"))
    return draw


# Chores (ContentDb.Husbandry): node id -> (draw fn, colours that fly off on each go).
BARN_CHORES = {
    "muck_out": (chore_muck_out, ("#7a5e38", "#d8b860", "#5a4428")),
    "carry_hay": (chore_carry_hay, ("#d8b860", "#f0d080", "#a87a3a")),
    "collect_eggs": (chore_collect_eggs, ("#f2e6c8", "#d8b860", "#e8d4a8")),
    "brush_horses": (chore_brush_horses, ("#8a5a32", "#c89060", "#e8d4a8")),
    "shear_sheep": (chore_shear_sheep, ("#efeae0", "#ffffff", "#d8d0c0")),
}


# ---------------- Icons, pet, tools ----------------

def icon_husbandry():
    """The skill icon: a sheep's face in front of a horseshoe."""
    wool, face, shoe = hexc("#efeae0"), hexc("#3a3030"), hexc("#b8bec8")

    def draw(c):
        c.line([(0.20, 0.86), (0.12, 0.40), (0.30, 0.10), (0.70, 0.10), (0.88, 0.40), (0.80, 0.86)], shade(shoe, 0.7), 0.10)
        c.line([(0.20, 0.86), (0.12, 0.40), (0.30, 0.10), (0.70, 0.10), (0.88, 0.40), (0.80, 0.86)], shoe, 0.06)
        for x, y in ((0.36, 0.34), (0.50, 0.28), (0.64, 0.34)):
            c.circle(x, y, 0.12, wool)
        c.ellipse(0.32, 0.34, 0.68, 0.84, face)
        c.ellipse(0.20, 0.40, 0.36, 0.50, face)
        c.ellipse(0.64, 0.40, 0.80, 0.50, face)
        _eye(c, 0.42, 0.52, 0.04)
        _eye(c, 0.58, 0.52, 0.04)
        c.ellipse(0.44, 0.70, 0.56, 0.76, hexc("#5a4848"))
    return draw


def pet_sheepdog():
    """Patch the Sheepdog: black and white, one ear up."""
    black, white = hexc("#2a2624"), hexc("#efeae0")

    def draw(c):
        _shadow(c, 0.14, 0.88)
        c.ellipse(0.30, 0.46, 0.88, 0.80, black)
        c.ellipse(0.34, 0.60, 0.70, 0.80, white)
        c.line([(0.86, 0.56), (0.96, 0.40)], black, 0.06)
        c.circle(0.96, 0.40, 0.03, white)
        for x in (0.38, 0.50, 0.70, 0.80):
            c.line([(x, 0.74), (x, 0.90)], white if x < 0.6 else black, 0.05)
        c.ellipse(0.10, 0.26, 0.44, 0.60, black)
        c.ellipse(0.18, 0.36, 0.36, 0.60, white)  # blaze
        c.poly([(0.12, 0.30), (0.16, 0.10), (0.24, 0.28)], black)  # the ear up
        c.poly([(0.34, 0.30), (0.46, 0.28), (0.40, 0.40)], black)  # the ear down
        c.ellipse(0.06, 0.46, 0.16, 0.54, black)
        _eye(c, 0.20, 0.40, 0.03)
        _eye(c, 0.34, 0.40, 0.03)
        c.ellipse(0.18, 0.56, 0.26, 0.64, hexc("#e8707a"))  # tongue
    return draw


def tool_pitchfork(metal):
    """Three tines on a long wooden handle (the Husbandry shop tools)."""
    m = hexc(metal)

    def draw(c):
        c.line([(0.14, 0.94), (0.60, 0.40)], hexc("#7a5130"), 0.07)
        c.line([(0.16, 0.90), (0.58, 0.42)], shade(hexc("#7a5130"), 1.3), 0.02)
        c.line([(0.52, 0.36), (0.70, 0.52)], shade(m, 0.7), 0.06)  # the crossbar
        for k in (0.0, 0.09, 0.18):
            x0, y0 = 0.52 + k, 0.36 + k * 0.9
            c.line([(x0, y0), (x0 + 0.20, y0 - 0.26)], shade(m, 0.7), 0.045)
            c.line([(x0, y0), (x0 + 0.20, y0 - 0.26)], m, 0.025)
    return draw


def hay_rack():
    """The Herder's workplace: a wooden rack full of hay."""
    wood, hay = hexc("#8a6237"), hexc("#d8b860")

    def draw(c):
        _shadow(c, 0.08, 0.92)
        c.poly([(0.12, 0.30), (0.88, 0.30), (0.76, 0.76), (0.24, 0.76)], shade(hay, 0.8))
        c.ellipse(0.14, 0.16, 0.86, 0.44, hay)
        for x in (0.26, 0.40, 0.54, 0.68):
            c.line([(x, 0.30), (x + 0.04, 0.76)], wood, 0.035)
        c.rect(0.10, 0.28, 0.90, 0.34, wood)
        c.rect(0.20, 0.72, 0.80, 0.78, wood)
        c.line([(0.14, 0.30), (0.14, 0.92)], shade(wood, 0.8), 0.05)
        c.line([(0.86, 0.30), (0.86, 0.92)], shade(wood, 0.8), 0.05)
    return draw
