"""Arcana (ContentDb.ArcanaSkill): the skill icon, wand tools, the pet (a moon moth), the Arcane Lectern, the wells' spell sprites
(Nodes/cast_*), the backdrops (node list, portrait, work-scene bar) and the alchemy circle the worker casts over."""
import math

from PIL import Image, ImageDraw

from .core import hexc, shade
from .philters import RECIPES
from .pets import _eye

VIOLET, VIOLET_LT = "#a98be8", "#d6c4ff"
RUNE = "#cdb6ff"


def _spark(c, x, y, r=0.035, col=(255, 250, 220, 255)):
    c.rect(x - r, y - r * 0.3, x + r, y + r * 0.3, col)
    c.rect(x - r * 0.3, y - r, x + r * 0.3, y + r, col)


def icon_orb():
    """Arcana's skill icon: a violet crystal orb on a wooden stand, with sparks."""
    def draw(c):
        c.poly([(0.28, 0.92), (0.72, 0.92), (0.62, 0.72), (0.38, 0.72)], hexc("#7a5130"))
        c.rect(0.30, 0.88, 0.70, 0.92, shade(hexc("#7a5130"), 0.7))
        c.circle(0.50, 0.42, 0.30, shade(hexc(VIOLET), 0.6))
        c.circle(0.50, 0.42, 0.27, hexc(VIOLET))
        c.circle(0.50, 0.42, 0.18, hexc(VIOLET_LT))
        c.circle(0.42, 0.34, 0.07, (250, 245, 255, 255))
        _spark(c, 0.12, 0.14)
        _spark(c, 0.88, 0.26)
        _spark(c, 0.82, 0.06, 0.025)
    return draw


def tool_wand(metal):
    """Arcana's tool tiers: a wooden wand with a tip of the tier's metal and a spark at its end."""
    m = hexc(metal)

    def draw(c):
        c.line([(0.20, 0.86), (0.72, 0.26)], shade(hexc("#5a3b1f"), 0.8), 0.10)
        c.line([(0.20, 0.86), (0.72, 0.26)], hexc("#8a5a32"), 0.06)
        c.line([(0.66, 0.33), (0.80, 0.17)], shade(m, 0.7), 0.11)
        c.line([(0.66, 0.33), (0.80, 0.17)], m, 0.07)
        c.circle(0.84, 0.13, 0.06, hexc(VIOLET_LT))
        _spark(c, 0.90, 0.06, 0.03)
    return draw


def pet_moth():
    """Glimmer the Moon Moth: a plump violet moth with pale spotted wings and feathery antennae."""
    body, wing, spot = hexc("#5a3e8a"), hexc(VIOLET), hexc(VIOLET_LT)

    def draw(c):
        c.ellipse(0.28, 0.86, 0.72, 0.96, (0, 0, 0, 50))
        for side in (-1, 1):  # wings: a big upper and a small lower pair
            c.poly([(0.50, 0.46), (0.50 + side * 0.44, 0.18), (0.50 + side * 0.46, 0.50), (0.50 + side * 0.10, 0.58)], shade(wing, 0.75))
            c.poly([(0.50, 0.48), (0.50 + side * 0.40, 0.22), (0.50 + side * 0.41, 0.47), (0.50 + side * 0.10, 0.55)], wing)
            c.poly([(0.50, 0.58), (0.50 + side * 0.32, 0.62), (0.50 + side * 0.24, 0.84), (0.50 + side * 0.06, 0.70)], shade(wing, 0.85))
            c.circle(0.50 + side * 0.26, 0.34, 0.06, spot)
            c.circle(0.50 + side * 0.26, 0.34, 0.025, body)
            c.line([(0.47 + side * 0.03, 0.30), (0.50 + side * 0.14, 0.10)], spot, 0.02)  # antennae
        c.ellipse(0.42, 0.36, 0.58, 0.82, body)
        c.circle(0.50, 0.36, 0.09, shade(body, 1.2))
        _eye(c, 0.46, 0.36, 0.025)
        _eye(c, 0.54, 0.36, 0.025)
        _spark(c, 0.12, 0.76, 0.025)
        _spark(c, 0.88, 0.72, 0.025)
    return draw


def arcane_lectern():
    """Arcana's workplace: an oak lectern carved with a rune, an open book on it and a candle."""
    wood, dark = hexc("#8a5a32"), hexc("#5a3b1f")

    def draw(c):
        c.rect(0.42, 0.50, 0.58, 0.88, dark)
        c.rect(0.44, 0.50, 0.56, 0.86, wood)
        c.rect(0.30, 0.86, 0.70, 0.94, dark)
        c.poly([(0.14, 0.36), (0.86, 0.26), (0.86, 0.34), (0.14, 0.50)], dark)
        c.poly([(0.16, 0.36), (0.84, 0.27), (0.84, 0.32), (0.16, 0.46)], wood)
        c.poly([(0.20, 0.28), (0.48, 0.24), (0.50, 0.34), (0.22, 0.40)], hexc("#efe3c8"))  # the open book
        c.poly([(0.50, 0.24), (0.80, 0.20), (0.80, 0.30), (0.50, 0.34)], hexc("#e2d4b4"))
        for y in (0.29, 0.32):
            c.line([(0.25, y + 0.02), (0.44, y - 0.01)], hexc("#7a6aa0"), 0.015)
        c.circle(0.50, 0.68, 0.05, hexc(VIOLET))  # carved rune
        c.rect(0.80, 0.08, 0.86, 0.22, hexc("#efe8da"))  # candle
        c.circle(0.83, 0.05, 0.03, hexc("#ffd060"))
    return draw


# ---- the wells' spells (Nodes/<id>: the node card shows them; ContentDb.WellRows) ----

def _cloud(c, x, y, s=1.0):
    col = hexc("#dce6f0")
    for dx, dy, r in ((0, 0, 0.13), (0.15, -0.06, 0.16), (0.30, 0, 0.13)):
        c.circle(x + dx * s, y + dy * s, (r + 0.02) * s, shade(col, 0.6))
    for dx, dy, r in ((0, 0, 0.13), (0.15, -0.06, 0.16), (0.30, 0, 0.13)):
        c.circle(x + dx * s, y + dy * s, r * s, col)
    c.rect(x - 0.08 * s, y, x + 0.38 * s, y + 0.10 * s, col)


def spell_hydrate():
    """Hydrate Plots: a rain cloud over a sprouting bed."""
    def draw(c):
        _cloud(c, 0.26, 0.24)
        for x, y in ((0.26, 0.48), (0.42, 0.56), (0.58, 0.48), (0.72, 0.58)):
            c.line([(x, y), (x - 0.03, y + 0.09)], hexc("#5aa0e6"), 0.05)
        c.rect(0.12, 0.82, 0.88, 0.94, hexc("#5a3b22"))
        c.rect(0.12, 0.82, 0.88, 0.85, hexc("#7a5434"))
        c.line([(0.50, 0.82), (0.50, 0.66)], hexc("#4e8a3a"), 0.05)
        c.poly([(0.50, 0.70), (0.34, 0.62), (0.44, 0.76)], hexc("#6ab04a"))
        c.poly([(0.50, 0.70), (0.66, 0.62), (0.56, 0.76)], hexc("#6ab04a"))
    return draw


def spell_kindle():
    """Kindle the Forge: a tall violet-cored flame over an anvil."""
    def draw(c):
        c.poly([(0.50, 0.04), (0.74, 0.40), (0.66, 0.62), (0.34, 0.62), (0.26, 0.40)], hexc("#e0602a"))
        c.poly([(0.50, 0.20), (0.62, 0.42), (0.56, 0.58), (0.44, 0.58), (0.38, 0.42)], hexc("#ffc850"))
        c.poly([(0.50, 0.34), (0.56, 0.46), (0.50, 0.56), (0.44, 0.46)], hexc(VIOLET_LT))
        c.poly([(0.12, 0.64), (0.88, 0.64), (0.76, 0.74), (0.64, 0.74), (0.66, 0.88), (0.34, 0.88), (0.36, 0.74), (0.24, 0.74)], hexc("#6e6e78"))
        c.rect(0.12, 0.64, 0.88, 0.67, hexc("#9a9aa6"))
        c.rect(0.28, 0.88, 0.72, 0.94, hexc("#4a4a52"))
    return draw


def spell_roots():
    """Quicken Roots: a seedling over glowing roots in the soil."""
    def draw(c):
        c.rect(0.06, 0.56, 0.94, 0.94, hexc("#5a3b22"))
        c.rect(0.06, 0.56, 0.94, 0.60, hexc("#7a5434"))
        glow = hexc("#a8f0a0")
        for pts in ([(0.50, 0.58), (0.38, 0.72), (0.22, 0.80)], [(0.50, 0.58), (0.62, 0.74), (0.80, 0.82)], [(0.50, 0.58), (0.50, 0.88)]):
            c.line(pts, glow, 0.03)
        c.line([(0.50, 0.58), (0.50, 0.30)], hexc("#4e8a3a"), 0.05)
        c.poly([(0.50, 0.34), (0.28, 0.18), (0.40, 0.40)], hexc("#6ab04a"))
        c.poly([(0.50, 0.34), (0.72, 0.18), (0.60, 0.40)], hexc("#6ab04a"))
        _spark(c, 0.18, 0.28, 0.03, glow)
        _spark(c, 0.82, 0.40, 0.03, glow)
    return draw


def spell_winds():
    """Fair Winds: a full sail on a little hull, with gusts blowing into it."""
    def draw(c):
        c.line([(0.58, 0.08), (0.58, 0.80)], hexc("#6a4426"), 0.04)
        c.poly([(0.60, 0.10), (0.90, 0.66), (0.60, 0.66)], hexc("#efe6d0"))
        c.poly([(0.60, 0.10), (0.70, 0.40), (0.60, 0.40)], hexc("#d8ccb0"))
        c.poly([(0.16, 0.76), (0.94, 0.76), (0.82, 0.92), (0.26, 0.92)], hexc("#8a5a32"))
        gust = hexc("#a8dcf0")
        for y in (0.22, 0.38, 0.54):
            c.line([(0.04, y + 0.04), (0.22, y), (0.40, y + 0.02)], gust, 0.035)
    return draw


def spell_scry():
    """Scrying: an eye opening in a deep-blue orb of still water."""
    def draw(c):
        c.circle(0.50, 0.50, 0.40, hexc("#24405a"))
        c.circle(0.50, 0.50, 0.37, hexc("#3e6a90"))
        c.ellipse(0.22, 0.36, 0.78, 0.64, hexc("#eef2f6"))
        c.circle(0.50, 0.50, 0.12, hexc("#3a8a6a"))
        c.circle(0.50, 0.50, 0.05, (20, 16, 24, 255))
        c.circle(0.46, 0.46, 0.02, (255, 255, 255, 255))
        _spark(c, 0.20, 0.18, 0.03)
        _spark(c, 0.82, 0.84, 0.03)
    return draw


SPELLS = {"cast_hydrate_plots": spell_hydrate, "cast_kindle_forge": spell_kindle, "cast_quicken_roots": spell_roots,
          "cast_fair_winds": spell_winds, "cast_scrying": spell_scry}
# Alchemy (ContentDb.ArcanaSkill Transmute): recipe -> (what goes in, what comes out); the circle shows both.
ALCHEMY = {"transmute_copper_tin": ("ore_copper", "ore_tin"), "transmute_sand_glass": ("sand", "molten_glass"),
           "transmute_logs_coal": ("log_normal", "coal"), "transmute_bones_compost": ("bones", "compost"),
           "transmute_iron_silver": ("ore_iron", "ore_silver"), "transmute_silver_gold": ("ore_silver", "ore_gold"),
           **{recipe: (potion, recipe[len("distill_"):]) for recipe, (potion, _, _) in RECIPES.items()}}  # and the philters
# What each well's circle glows (its spell's colour).
SPELL_GLOW = {"cast_hydrate_plots": "#6ab0f0", "cast_kindle_forge": "#ff9a40", "cast_quicken_roots": "#8ee08a",
              "cast_fair_winds": "#b8e8f8", "cast_scrying": "#7ab8e0"}


# ---- the work scene's target: a rune circle on the floor, the spell (or the transmutation) floating over it ----

def circle_frame(frame, pivot, piece, col, t=0, glow=0.0, before=None):
    """One frame: the circle (runes turning with t), a pillar of light while glow > 0, the piece bobbing over it and,
    for alchemy, what goes in shrinking into the light (before)."""
    f = frame()
    d = ImageDraw.Draw(f)
    cx, base = pivot[0], pivot[1]
    ring = hexc(col)
    d.ellipse([cx - 13, base - 5, cx + 12, base + 1], outline=shade(ring, 0.7))
    d.ellipse([cx - 10, base - 4, cx + 9, base], outline=ring)
    for k in range(6):  # runes on the rim, turning
        a = (k / 6.0 + t / 24.0) * 2 * math.pi
        x, y = cx - 0.5 + 11.5 * math.cos(a), base - 2 + 3 * math.sin(a)
        d.point((round(x), round(y)), fill=hexc(RUNE))
    if glow > 0:
        pillar = Image.new("RGBA", f.size, (0, 0, 0, 0))
        ImageDraw.Draw(pillar).rectangle([cx - 7, base - 30, cx + 6, base - 2], fill=ring[:3] + (int(70 * glow),))
        f.alpha_composite(pillar)
    bob = round(math.sin(t / 8.0 * 2 * math.pi) * 1.2)
    if before is not None:
        f.alpha_composite(before, (cx - 16, base - 20 + bob))
        f.alpha_composite(piece, (cx + 2, base - 20 - bob))
    else:
        f.alpha_composite(piece, (cx - 8, base - 22 + bob))
    return f


def circle_clips(frame, burst, pivot, piece, col, before=None):
    """idle: the runes turn and the piece bobs; hit: a pillar of light and a ring of sparks as the spell lands."""
    c = hexc(col)
    hit = []
    for i in range(4):
        f = circle_frame(frame, pivot, piece, col, i * 2, 1.0 - i * 0.25, before)
        burst(f, pivot[0], pivot[1] - 14, i + 1, [shade(c, 1.3), c, (255, 255, 255, 230)], n=10, speed=2.4, grav=-0.15, size=1, seed=29)
        hit.append(f)
    return {"idle": [circle_frame(frame, pivot, piece, col, t, 0.0, before) for t in range(8)], "hit": hit}


# ---- backdrops ----

def backdrop(rng, W, H, bricks, glow, wx, wn):
    """The arcanist's sanctum (Backdrops/arcana, 432x150): violet stone, night-sky arched windows, shelves of books and
    crystals, a lectern and a stone basin either side, and a rune circle on the floor with a pillar of light and glyph
    stones floating round it."""
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)
    bricks(d, 0, 0, W, 124, ["#221e2c", "#262132", "#1e1a28", "#2a2436"], "#14101c", rng, 16, 7)
    for x0 in (wx(8), wx(40), wx(186), wx(218)):  # arched windows on a starry sky
        d.rectangle([x0, 28, x0 + 26, 74], fill=hexc("#141c3a"))
        d.pieslice([x0, 15, x0 + 26, 41], 180, 360, fill=hexc("#141c3a"))
        d.line([x0 + 13, 18, x0 + 13, 74], fill=hexc("#3a2c22"), width=2)
        d.line([x0, 48, x0 + 26, 48], fill=hexc("#3a2c22"), width=2)
        for _ in range(4):
            d.point((x0 + rng.randint(2, 24), rng.randint(22, 72)), fill=hexc("#e8e8ff"))
    for sx in (wx(64), wx(146)):  # shelves of books and crystals
        for sy in (52, 78):
            d.rectangle([sx, sy, sx + wx(30), sy + 3], fill=hexc("#4a3220"))
            x = sx + 3
            while x < sx + wx(30) - 6:
                if rng.random() < 0.55:
                    w, h = rng.choice((4, 5, 6)), rng.choice((10, 13, 16))
                    d.rectangle([x, sy - h, x + w, sy - 1], fill=hexc(rng.choice(["#6a2a2a", "#2a3e6a", "#3e5a2e", "#6a5a2a", "#4e2e6a"])))
                else:
                    w, h = 6, rng.choice((7, 10))
                    d.polygon([(x, sy - 1), (x + w // 2, sy - h), (x + w, sy - 1)], fill=hexc(rng.choice([VIOLET_LT, "#9ad8f0", "#f0b890"])))
                x += w + rng.choice((1, 2, 3))
    d.rectangle([0, 124, W, H], fill=hexc("#1c1824"))
    d.line([0, 124, W, 124], fill=hexc("#3a3048"))
    for x in range(0, W, 24):
        d.line([x, 125, x - 10, H], fill=hexc("#16121e"))
    cx = W // 2
    pillar = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(pillar).polygon([(cx - 34, 136), (cx - 20, 0), (cx + 20, 0), (cx + 34, 136)], fill=(170, 130, 255, 34))
    img.alpha_composite(pillar)
    glow(img, cx, 132, (170, 130, 255), 1.4)
    d = ImageDraw.Draw(img)
    d.ellipse([cx - 60, 126, cx + 60, 146], outline=hexc(VIOLET_LT), width=2)
    d.ellipse([cx - 46, 129, cx + 46, 143], outline=hexc(VIOLET))
    for k in range(10):
        a = k * math.pi / 5
        x, y = cx + 53 * math.cos(a), 136 + 9 * math.sin(a)
        d.rectangle([x - 1, y, x + 1, y + 1], fill=hexc(VIOLET_LT))
    for k, col in enumerate(("#6ab0f0", "#ff9a40", "#8ee08a", "#dce6f0", "#f0c850")):  # glyph stones floating round it
        x, y = cx - 44 + k * 22, 60 + (k % 2) * 18
        d.polygon([(x, y - 5), (x + 4, y), (x, y + 5), (x - 4, y)], fill=hexc(col))
        d.point((x, y), fill=(255, 255, 255, 255))
    lx = wx(78)  # the lectern
    d.rectangle([lx - 3, 100, lx + 3, 128], fill=hexc("#3e2814"))
    d.polygon([(lx - 16, 90), (lx + 16, 90), (lx + 13, 100), (lx - 13, 100)], fill=hexc("#5a3b1f"))
    d.rectangle([lx - 12, 85, lx - 1, 91], fill=hexc("#e8dcc0"))
    d.rectangle([lx + 1, 85, lx + 12, 91], fill=hexc("#d8ccb0"))
    bx = wx(162)  # the stone basin of water
    d.rectangle([bx - 4, 108, bx + 4, 128], fill=hexc("#4a4658"))
    d.ellipse([bx - 20, 96, bx + 20, 112], fill=hexc("#4a4658"))
    d.ellipse([bx - 16, 98, bx + 16, 106], fill=hexc("#3e7ab0"))
    for _ in range(wn(60)):  # motes
        d.point((rng.randint(0, W - 1), rng.randint(4, 120)), fill=hexc(rng.choice([VIOLET_LT, "#b8dcff", "#fff0c8"])))
    return img


def portrait(rng, W, H, grad, glow, stars):
    """The tall portrait scene (144x256): a violet night, a rune circle low in the frame with a pillar of light."""
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)
    grad(d, 0, H, "#1c1630", "#120e1c")
    stars(d, rng, 40, 150, "#d6c4ff")
    cx = W // 2
    pillar = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(pillar).polygon([(cx - 26, 222), (cx - 14, 60), (cx + 14, 60), (cx + 26, 222)], fill=(170, 130, 255, 50))
    img.alpha_composite(pillar)
    glow(img, cx, 214, 34, VIOLET, 100)
    d = ImageDraw.Draw(img)
    d.ellipse([cx - 44, 208, cx + 44, 228], outline=hexc(VIOLET_LT), width=2)
    d.ellipse([cx - 32, 212, cx + 32, 224], outline=hexc(VIOLET))
    for k, col in enumerate(("#6ab0f0", "#ff9a40", "#8ee08a")):
        x, y = cx - 22 + k * 22, 150 + (k % 2) * 16
        d.polygon([(x, y - 5), (x + 4, y), (x, y + 5), (x - 4, y)], fill=hexc(col))
    d.rectangle([0, 228, W, H], fill=hexc("#16121e"))
    return img


def bar(w, h, sky):
    """The work-scene bar (Anim/bg_arcana, 128x48): violet stone, two arched windows, shelves of crystals, a floor."""
    img = Image.new("RGBA", (w, h))
    d = sky(img, ["#1e1a28", "#221d2e", "#262034", "#2a2438"])
    for x0 in (10, w - 26):
        d.rectangle([x0, 8, x0 + 14, 26], fill=hexc("#141c3a"))
        d.pieslice([x0, 2, x0 + 14, 16], 180, 360, fill=hexc("#141c3a"))
        d.line([(x0 + 7, 4), (x0 + 7, 26)], fill=hexc("#3a2c22"))
        d.point((x0 + 3, 12), fill=hexc("#e8e8ff"))
        d.point((x0 + 11, 20), fill=hexc("#e8e8ff"))
    cols = [hexc(c) for c in (VIOLET_LT, "#9ad8f0", "#f0b890", "#8ee08a")]
    for sx in (32, 70):
        d.rectangle([sx, 24, sx + 26, 25], fill=hexc("#4a3220"))
        for k in range(5):
            x = sx + 2 + k * 5
            d.polygon([(x, 23), (x + 1, 19 - k % 2), (x + 3, 23)], fill=cols[(k + sx) % len(cols)])
    d.rectangle([0, h - 8, w, h], fill=hexc("#221d2c"))
    d.line([(0, h - 8), (w, h - 8)], fill=hexc("#3e3450"))
    for x in range(0, w, 12):
        d.line([(x, h - 7), (x - 3, h)], fill=hexc("#1a1622"))
    return img
