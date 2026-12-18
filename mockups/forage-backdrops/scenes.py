"""Mockup: a scene for every Foraging node behind the node list (like Woodcutting's per-tree forests).
Run from the repo root: python3 mockups/forage-backdrops/scenes.py
Writes sheet.png (every scene, full strength) and ingame.png (as the game shows them: 20% over the panel, cards on top).
Uses the game's own backdrop kit (Tools/ArtGen/art/backdrop_kit.py) and finishing pass."""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))

from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from art.backdrop_kit import H, W, finish, glow, hills, mix, pine, round_tree, vgrad, wn, wx  # noqa: E402
from art.core import hexc  # noqa: E402

GROUND = 131  # where the scene meets the ground, as in the other backdrops


# ------------------------------------------------------------------ shared bits

def stars(d, rng, n, y1, cols=("#8a8aa8", "#c8c8d8", "#e8e8f0")):
    for _ in range(n):
        d.point((rng.randint(0, W), rng.randint(0, y1)), fill=hexc(rng.choice(cols)))


def grass(d, rng, y, cols, chance=0.6, tall=4):
    for x in range(0, W, 2):
        if rng.random() < chance:
            d.line([x, y, x + rng.choice((-1, 0, 1)), y - rng.randint(1, tall)], fill=hexc(rng.choice(cols)))


def ground(d, rng, top, col, edge, specks):
    d.rectangle([0, top, W, H], fill=hexc(col))
    d.line([0, top, W, top], fill=hexc(edge))
    for _ in range(wn(40)):
        d.point((rng.randint(0, W), rng.randint(top + 2, H - 1)), fill=hexc(rng.choice(specks)))


def bush(d, cx, base, r, rng, leaf, lit, fruit=None, fruit_size=1, n_fruit=None):
    for _ in range(8):
        bx, by = cx + rng.randint(-r, r), base - rng.randint(r // 2, r + 2)
        rr = rng.randint(r // 2, max(r // 2 + 1, r - 1))
        d.ellipse([bx - rr, by - rr, bx + rr, by + rr], fill=hexc(leaf))
    for _ in range(5):
        bx, by = cx + rng.randint(-r, r // 2), base - rng.randint(r, r + 4)
        rr = rng.randint(2, max(3, r // 2))
        d.ellipse([bx - rr, by - rr, bx + rr, by + rr], fill=hexc(lit))
    if fruit:
        for _ in range(n_fruit or r + 2):
            bx, by = cx + rng.randint(-r, r), base - rng.randint(2, r + 4)
            if fruit_size == 1:
                d.rectangle([bx, by, bx + 1, by], fill=hexc(fruit))
            else:
                d.ellipse([bx - fruit_size, by - fruit_size, bx + fruit_size, by + fruit_size], fill=hexc(fruit))
                d.point((bx - 1, by - 1), fill=(255, 255, 255, 140))


def butterflies(d, rng, n, cols, y0=70, y1=120):
    for _ in range(n):
        x, y = rng.randint(wx(20), wx(220)), rng.randint(y0, y1)
        c = hexc(rng.choice(cols))
        d.point((x - 1, y), fill=c)
        d.point((x + 1, y), fill=c)
        d.point((x, y + 1), fill=hexc("#2a2018"))


def bird(d, x, y, col, s=2):
    d.line([x - s, y - 1, x, y], fill=hexc(col))
    d.line([x, y, x + s, y - 1], fill=hexc(col))


def fireflies(img, rng, n, col, y0=40, y1=128, r=2):
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    c = hexc(col)
    for _ in range(n):
        x, y = rng.randint(0, W), rng.randint(y0, y1)
        gd.ellipse([x - r, y - r, x + r, y + r], fill=c[:3] + (60,))
        gd.point((x, y), fill=c)
    img.alpha_composite(g)


def mist(img, y0, y1, rgba):
    m = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(m).rectangle([0, y0, W, y1], fill=rgba)
    img.alpha_composite(m)


def sun(img, cx, cy, r, col, halo):
    glow(img, cx, cy, halo, 1.8)
    ImageDraw.Draw(img).ellipse([cx - r, cy - r, cx + r, cy + r], fill=hexc(col))


def clouds(d, rng, n, col, y0=8, y1=40):
    for _ in range(n):
        x, y = rng.randint(-20, W), rng.randint(y0, y1)
        for k in range(rng.randint(3, 5)):
            r = rng.randint(4, 8)
            d.ellipse([x + k * 7 - r, y - r // 2, x + k * 7 + r, y + r // 2 + 1], fill=hexc(col))


def treeline(d, rng, base, h, col, n, kind="round"):
    for i in range(wn(n)):
        x = int((i + rng.random() * 0.6) * W / (wn(n) - 1)) - 10
        if kind == "pine":
            pine(d, x, base + rng.randint(-3, 3), h + rng.randint(-8, 8), hexc(col))
        else:
            round_tree(d, x, base + rng.randint(-3, 3), h + rng.randint(-8, 8), hexc(col), rng)
    d.rectangle([0, base, W, H], fill=hexc(col))


# ------------------------------------------------------------------ the scenes

def flax_plant(d, x, y, h, rng, big):
    """A flax stalk with a blue five-petal flower (big) or a blue dot."""
    d.line([x, y, x, y - h], fill=hexc(rng.choice(["#4a7a32", "#5a8a3a", "#3f6a2c"])))
    c = hexc(rng.choice(["#5a7ae0", "#7a96f0", "#4a66c8", "#9ab0f4"]))
    if big:
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, -1), (0, 1)):
            d.point((x + dx, y - h - 1 + dy), fill=c)
        d.point((x, y - h - 1), fill=hexc("#f0e8a0"))
    else:
        d.point((x, y - h - 1), fill=c)


def flax(rng, dense):
    """Open fields at midday: blue sky, far hills, flax in bloom. The patch is a meadow corner by a fence with clumps
    of flax; the field is a sea of blue flowers to the horizon, with stooks of cut flax drying."""
    img = Image.new("RGBA", (W, H))
    vgrad(img, "#46689a", "#a8c0d0")
    sun(img, wx(196), 22, 6, "#fff4c8", (255, 240, 180))
    d = ImageDraw.Draw(img)
    clouds(d, rng, wn(4), "#d8e4ec")
    hills(d, 90, 6, "#5f7890", rng, 70)
    hills(d, 102, 5, "#4f7046", rng, 50)
    treeline(d, rng, 110, 24, "#3a5a32", 14)
    if dense:
        top = 110
        for y in range(top, H):  # the field: blue far off, greener close up
            t = (y - top) / (H - top)
            d.line([0, y, W, y], fill=mix(hexc("#6a80c0"), hexc("#3f6a34"), t ** 0.7))
        for y in range(top + 1, H, 2):
            t = (y - top) / (H - top)
            step = max(1, int(1 + t * 4))
            for x in range(rng.randint(0, step), W, step):
                if rng.random() < 0.8:
                    flax_plant(d, x, y, 1 + int(t * 7) + rng.randint(0, 1), rng, t > 0.55)
        for sx in (wx(30), wx(140), wx(210)):  # stooks of cut flax drying
            sy = 124 + (sx % 7)
            d.polygon([(sx, sy - 14), (sx - 7, sy), (sx + 7, sy)], fill=hexc("#c8a860"))
            for k in range(-6, 7, 2):
                d.line([sx, sy - 14, sx + k, sy], fill=hexc("#a88a48"))
            d.line([sx - 5, sy - 5, sx + 5, sy - 5], fill=hexc("#6a4a24"))
    else:
        ground(d, rng, 116, "#4f7a3a", "#6a9a48", ["#3f6a30", "#6a9a48"])
        for x in range(0, W, 18):  # a rail fence
            d.rectangle([x + 2, 108, x + 3, 122], fill=hexc("#5a3e24"))
        d.line([0, 111, W, 111], fill=hexc("#8a6a3e"))
        d.line([0, 116, W, 116], fill=hexc("#7a5a34"))
        grass(d, rng, 126, ["#4f7a3a", "#6a9a48", "#3f6a30"], 0.7, 3)
        for cx in (wx(24), wx(72), wx(118), wx(170), wx(222)):  # clumps of flax in the meadow
            cy = rng.randint(130, 142)
            for _ in range(26):
                x, y = cx + int(rng.gauss(0, 9)), cy + rng.randint(-3, 3)
                flax_plant(d, x, y, rng.randint(4, 9), rng, rng.random() < 0.6)
        grass(d, rng, H - 2, ["#3f6a30", "#5a8a42"], 0.5, 5)
    butterflies(d, rng, wn(4), ["#f0e0a0", "#ffffff", "#a8c8f0"], 70, 110)
    return img


def hedgerow(rng, fruit, fruit_size, sky, sunpos, warm, n_fruit=None, crop=None):
    """A country lane between hedges in afternoon sun: the node's bushes line the lane, heavy with its fruit."""
    img = Image.new("RGBA", (W, H))
    vgrad(img, sky[0], sky[1])
    sun(img, wx(sunpos), 30, 7, warm, (255, 210, 150))
    d = ImageDraw.Draw(img)
    clouds(d, rng, wn(3), "#f0e8e0", 10, 34)
    hills(d, 96, 6, "#6a7a6a", rng, 60)
    treeline(d, rng, 108, 30, "#3f5a34", 10)
    ground(d, rng, 116, "#4f7a3a", "#6a9a48", ["#3f6a30", "#6a9a48"])
    # the lane, narrowing to a point by the far trees
    cx = W // 2
    d.polygon([(cx - 6, 116), (cx + 6, 116), (cx + 70, H), (cx - 70, H)], fill=hexc("#8a6e48"))
    d.polygon([(cx - 4, 116), (cx + 4, 116), (cx + 40, H), (cx - 40, H)], fill=hexc("#9a7e54"))
    for _ in range(wn(30)):  # pebbles and ruts
        y = rng.randint(118, H - 1)
        hw = 6 + (y - 116) * 64 // (H - 116)
        d.point((cx + rng.randint(-hw, hw), y), fill=hexc(rng.choice(["#6a5236", "#b09068"])))
    if crop:
        crop(d, rng)
    # bushes along both sides, bigger near the bottom
    for side in (-1, 1):
        for i, (off, base, r) in enumerate(((24, 120, 6), (52, 126, 9), (96, 134, 12), (150, 142, 15), (200, 150, 17))):
            x = cx + side * (off + 10 + rng.randint(-4, 4))
            bush(d, x, base, r, rng, "#2e4a28", "#4a6e36", fruit, fruit_size if r > 8 else 1, n_fruit and n_fruit * r // 10)
    grass(d, rng, GROUND + 6, ["#3a5a2e", "#5a8a42"], 0.35, 3)
    butterflies(d, rng, wn(3), ["#f0e0a0", "#e8a0c8"], 80, 120)
    return img


def berry(rng):
    return hedgerow(rng, "#c0304a", 1, ("#5a6e98", "#d8b090"), 60, "#ffe8b0", n_fruit=8)


def cotton(rng):
    def field(d, rng):  # rows of cotton plants either side of the lane, white bolls
        for y in range(118, H, 3):
            for x in range(rng.randint(0, 3), W, 4):
                if abs(x - W // 2) < 8 + (y - 116) * 70 // (H - 116):
                    continue
                d.line([x, y, x, y - 2], fill=hexc("#4a6a32"))
                if rng.random() < 0.6:
                    d.point((x, y - 3), fill=hexc(rng.choice(["#f4f0e8", "#e0dcd0"])))
    return hedgerow(rng, "#f4f0e8", 2, ("#5a7aa8", "#d0c4b0"), 180, "#fff8e0", n_fruit=2, crop=field)


def sunfruit(rng):
    img = hedgerow(rng, "#f0a830", 2, ("#8a5a6a", "#f0b070"), 120, "#ffe090", n_fruit=2)
    # warm haze over everything and a glow off the ripest fruit
    rnd = random.Random(7)
    for _ in range(wn(8)):
        glow(img, rnd.randint(0, W), rnd.randint(110, 145), (255, 190, 80), 0.25)
    mist(img, 0, H, (255, 170, 80, 22))
    return img


def nesting_hedge(rng):
    """Early morning: a hawthorn hedge in blossom along a field edge, nests tucked into it, birds out over the field."""
    img = Image.new("RGBA", (W, H))
    vgrad(img, "#5a74a4", "#d8b8a0")
    sun(img, wx(40), 40, 7, "#fff0d0", (255, 220, 170))
    d = ImageDraw.Draw(img)
    clouds(d, rng, wn(4), "#f4e4dc")
    hills(d, 100, 5, "#8a9aa0", rng, 70)
    ground(d, rng, 108, "#6a8a4a", "#7a9e52", ["#5a7a3e", "#8ab25a"])
    # the long hedge: one thick band of overlapping bushes, white blossom dotted over it
    for x in range(-10, W + 10, 9):
        bush(d, x, 128 + rng.randint(-2, 2), 11, rng, "#2e4a2a", "#43663a")
    for _ in range(wn(140)):
        x, y = rng.randint(0, W), rng.randint(104, 128)
        if d.im.getpixel((x, y))[3] and d.im.getpixel((x, y))[1] > 60:
            d.point((x, y), fill=hexc(rng.choice(["#f4eef0", "#f0d8e0"])))
    # nests tucked in
    for nx in (wx(30), wx(96), wx(160), wx(214)):
        ny = rng.randint(114, 122)
        d.ellipse([nx - 5, ny - 2, nx + 5, ny + 3], fill=hexc("#6a4a2a"))
        d.line([nx - 5, ny, nx + 5, ny], fill=hexc("#8a6a3e"))
        for ex in (-2, 0, 2):
            d.point((nx + ex, ny - 1), fill=hexc("#a8c8d8"))
    ground(d, rng, 132, "#4a6a36", "#5a8a42", ["#3a5a2e"])
    grass(d, rng, 133, ["#3a5a2e", "#5a8a42"], 0.6, 4)
    for _ in range(wn(9)):  # birds over the field
        bird(d, rng.randint(0, W), rng.randint(20, 80), "#3a3040", rng.choice((2, 3)))
    for _ in range(wn(6)):  # a feather or two drifting down
        x, y = rng.randint(0, W), rng.randint(40, 100)
        d.line([x, y, x + 2, y + 1], fill=hexc("#f0ece4"))
    return img


def cliffside_nests(rng):
    """A sea cliff on a windy day: the rock face with ledges of nests on the left, the sea far below on the right,
    seabirds wheeling, thrift flowers on the grassy top."""
    img = Image.new("RGBA", (W, H))
    vgrad(img, "#4a6c94", "#a8bcc8")
    d = ImageDraw.Draw(img)
    clouds(d, rng, wn(6), "#e4ecf0", 6, 50)
    d.rectangle([0, 96, W, H], fill=hexc("#3a6a8a"))  # the sea
    d.line([0, 96, W, 96], fill=hexc("#8ab0c8"))
    for _ in range(wn(50)):
        x, y = rng.randint(0, W), rng.randint(98, H)
        d.line([x, y, x + rng.randint(2, 5), y], fill=hexc(rng.choice(["#5a8aa8", "#2e5a78"])))
    # a far headland
    d.polygon([(wx(150), 96), (wx(176), 80), (wx(200), 78), (wx(230), 90), (W, 92), (W, 96)], fill=hexc("#6a7a84"))
    # the near cliff: from the left edge out to an uneven face
    face = []
    for y in range(0, H + 1, 6):
        face.append((wx(100) + int(10 * math.sin(y / 14.0)) + rng.randint(-3, 3), y))
    d.polygon([(0, 0)] + face + [(0, H)], fill=hexc("#7a6e64"))
    for y in range(0, H, 3):  # strata
        x1 = wx(100) + int(10 * math.sin(y / 14.0)) - 2
        d.line([0, y, x1, y + rng.randint(-1, 1)], fill=hexc(rng.choice(["#6a5e56", "#8a7e72", "#72665c"])))
    for _ in range(wn(30)):  # cracks
        x, y = rng.randint(0, wx(95)), rng.randint(0, H)
        d.line([x, y, x + rng.randint(-2, 2), y + rng.randint(3, 8)], fill=hexc("#4a423c"))
    # ledges with nests, birds sitting
    for lx, ly in ((wx(60), 30), (wx(82), 58), (wx(40), 74), (wx(74), 100), (wx(30), 118)):
        d.rectangle([lx - 12, ly, lx + 10, ly + 2], fill=hexc("#5a5048"))
        d.line([lx - 12, ly, lx + 10, ly], fill=hexc("#b0a494"))
        d.ellipse([lx - 4, ly - 3, lx + 4, ly + 1], fill=hexc("#8a6a3e"))
        d.point((lx - 1, ly - 3), fill=hexc("#e8e4dc"))
        d.rectangle([lx + 5, ly - 4, lx + 7, ly - 1], fill=hexc("#f0f0f0"))  # a gull on the ledge
        d.point((lx + 8, ly - 3), fill=hexc("#e8b040"))
    for _ in range(wn(10)):  # seabirds wheeling
        bird(d, rng.randint(wx(80), W), rng.randint(14, 90), rng.choice(["#f4f4f4", "#e0e4e8", "#4a4e58"]), rng.choice((2, 3)))
    # grassy cliff top along the bottom with sea pinks
    d.rectangle([0, 136, W, H], fill=hexc("#4a7a3a"))
    grass(d, rng, 137, ["#5a8a42", "#3a6a30"], 0.7, 4)
    for _ in range(wn(30)):
        x, y = rng.randint(0, W), rng.randint(134, H - 3)
        d.point((x, y), fill=hexc(rng.choice(["#f0a0c0", "#e080a8"])))
    return img


def henhouse(rng):
    """A farmyard on a bright morning: the coop with its ramp, a fence, straw and scattered feathers."""
    img = Image.new("RGBA", (W, H))
    vgrad(img, "#5a7cac", "#c0ccd0")
    d = ImageDraw.Draw(img)
    clouds(d, rng, wn(4), "#f0f4f4")
    hills(d, 104, 5, "#7a9a5a", rng, 60)
    treeline(d, rng, 112, 24, "#4f6e3e", 8)
    ground(d, rng, 118, "#a88a52", "#c0a060", ["#8a6e40", "#d8b870"])
    # the coop: plank walls, a sloped roof, a pop hole with a ramp
    cx0, cx1, top = wx(120) - 36, wx(120) + 36, 82
    d.rectangle([cx0, top, cx1, 124], fill=hexc("#8a5a36"))
    for x in range(cx0, cx1, 6):
        d.line([x, top, x, 124], fill=hexc("#6a4228"))
    d.polygon([(cx0 - 6, top + 2), (wx(120), top - 18), (cx1 + 6, top + 2)], fill=hexc("#7a3a2a"))
    for k in range(4):
        d.line([cx0 - 6 + k * 4, top + 2 - k * 5, cx1 + 6 - k * 4, top + 2 - k * 5], fill=hexc("#5a2a1e"))
    d.rectangle([wx(120) - 5, 108, wx(120) + 5, 120], fill=hexc("#2a1a10"))
    d.polygon([(wx(120) - 5, 120), (wx(120) + 5, 120), (wx(120) + 14, 132), (wx(120) + 4, 132)], fill=hexc("#a07a48"))
    d.rectangle([cx0 + 8, 92, cx0 + 18, 100], fill=hexc("#e8c070"))  # a lit window in the coop
    # rail fence across the yard
    for x in range(0, W, 16):
        d.rectangle([x + 2, 110, x + 3, 126], fill=hexc("#7a5a36"))
    d.line([0, 114, W, 114], fill=hexc("#a07a48"))
    d.line([0, 120, W, 120], fill=hexc("#8a6a3e"))
    # straw and feathers, a couple of hens
    for _ in range(wn(120)):
        x, y = rng.randint(0, W), rng.randint(128, H - 1)
        d.line([x, y, x + rng.choice((-2, 2)), y + rng.choice((-1, 0))], fill=hexc(rng.choice(["#d8b860", "#c0a048", "#e8cc78"])))
    for _ in range(wn(14)):
        x, y = rng.randint(0, W), rng.randint(126, H - 2)
        d.line([x, y, x + 2, y - 1], fill=hexc(rng.choice(["#f4f0e8", "#c87a3a"])))
    for hx_ in (wx(40), wx(196), wx(214)):
        d.ellipse([hx_ - 4, 128, hx_ + 4, 135], fill=hexc("#c8733a"))
        d.ellipse([hx_ + 2, 125, hx_ + 6, 129], fill=hexc("#c8733a"))
        d.point((hx_ + 4, 124), fill=hexc("#d03028"))
        d.point((hx_ + 7, 127), fill=hexc("#e8b040"))
    return img


def mushroom_ring(rng):
    """Deep in old woods: thick mossy trunks, a shaft of light on a clearing, a fairy ring of pale caps, damp mist."""
    img = Image.new("RGBA", (W, H))
    vgrad(img, "#1e2a22", "#2a3426")
    d = ImageDraw.Draw(img)
    treeline(d, rng, 104, 70, "#243224", 10)
    mist(img, 84, 108, (150, 170, 150, 26))
    d = ImageDraw.Draw(img)
    treeline(d, rng, 116, 90, "#1c281c", 7)
    # thick near trunks with moss
    for tx, tw in ((wx(14), 16), (wx(64), 11), (wx(178), 13), (wx(228), 18)):
        d.rectangle([tx, 0, tx + tw, 132], fill=hexc("#2a2018"))
        d.line([tx + 1, 0, tx + 1, 132], fill=hexc("#3a2e22"))
        for _ in range(10):
            by = rng.randint(0, 124)
            d.line([tx + rng.randint(2, tw - 2), by, tx + rng.randint(2, tw - 2), by + 6], fill=hexc("#1a140d"))
        for _ in range(16):
            d.point((tx + rng.randint(0, tw // 2), rng.randint(60, 130)), fill=hexc(rng.choice(["#4a6a2e", "#5a7a36"])))
        d.polygon([(tx - 5, 132), (tx + 3, 120), (tx + 3, 132)], fill=hexc("#2a2018"))  # roots
        d.polygon([(tx + tw + 5, 132), (tx + tw - 3, 120), (tx + tw - 3, 132)], fill=hexc("#2a2018"))
    # a shaft of light onto the clearing
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).polygon([(wx(104), 0), (wx(124), 0), (wx(140), 134), (wx(100), 134)], fill=(220, 230, 180, 24))
    img.alpha_composite(sh)
    d = ImageDraw.Draw(img)
    ground(d, rng, 131, "#1e2c18", "#34502a", ["#2a2418", "#3a5a2e"])
    for _ in range(wn(20)):  # moss cushions and leaf litter
        x, y = rng.randint(0, W), rng.randint(133, H - 2)
        d.line([x, y, x + 2, y], fill=hexc(rng.choice(["#3a5a2a", "#6a4a2a", "#7a5a30"])))
    # the fairy ring: an ellipse of caps on the lit ground
    cx, cy, rx, ry = wx(120), 138, 34, 6
    for i in range(22):
        a = i / 22 * 2 * math.pi
        x, y = int(cx + rx * math.cos(a)), int(cy + ry * math.sin(a))
        s = 2 if y > cy else 1
        d.line([x, y, x, y - s - 1], fill=hexc("#e8dcc0"))
        d.ellipse([x - s - 1, y - s - 3, x + s + 1, y - s], fill=hexc(rng.choice(["#d8c8a0", "#c8a878", "#e8d8b8"])))
    fireflies(img, rng, wn(8), "#d8e8a0", 50, 128, 1)
    return img


def glowcap_hollow(rng):
    """Night in a hollow under giant roots: glowing teal caps on every root and stump, spores drifting up."""
    img = Image.new("RGBA", (W, H))
    vgrad(img, "#0e1620", "#142026")
    d = ImageDraw.Draw(img)
    stars(d, rng, wn(16), 30)
    treeline(d, rng, 90, 70, "#121c1e", 10)
    treeline(d, rng, 110, 80, "#0e1618", 8)
    # giant arching roots across the front
    for x0, x1, top in ((-20, wx(110), 70), (wx(130), W + 20, 64), (wx(60), wx(190), 100)):
        for t in range(0, 7):
            d.arc([x0, top + t, x1, top + 120 + t], 180, 360, fill=hexc("#1e2420" if t else "#2e3a32"), width=2)
    ground(d, rng, 130, "#0e1814", "#1e2e24", ["#162420", "#22342a"])
    # glowcaps: clusters on the roots and ground, each with its glow
    spots = [(wx(28), 104), (wx(76), 76), (wx(118), 130), (wx(146), 104), (wx(188), 72), (wx(224), 98),
             (wx(56), 132), (wx(168), 134), (wx(206), 132)]
    for sx, sy in spots:
        glow(img, sx, sy - 2, (90, 230, 210), 0.45)
    d = ImageDraw.Draw(img)
    for sx, sy in spots:
        for k in range(rng.randint(2, 4)):
            x, s = sx + rng.randint(-6, 6), rng.choice((1, 2))
            d.line([x, sy, x, sy - s - 1], fill=hexc("#a8d8d0"))
            d.ellipse([x - s - 1, sy - s - 3, x + s + 1, sy - s], fill=hexc(rng.choice(["#6af0d8", "#48d0c0", "#a0fff0"])))
    fireflies(img, rng, wn(26), "#80f0e0", 20, 128, 1)  # spores
    return img


def silverbark_thicket(rng):
    """A misty dawn among slender silver trees, rank after rank fading into fog, pale leaves falling."""
    img = Image.new("RGBA", (W, H))
    vgrad(img, "#4a5464", "#8a94a0")
    d = ImageDraw.Draw(img)
    layers = (("#5c6676", "#7a8494", "#6e7888", 24, 1, 100), ("#3e4856", "#9aa4b2", "#4e5a68", 16, 2, 114),
              ("#262e38", "#d4dce4", "#36404c", 9, 3, 134))
    for i, (crown, bark, mark, n, w_, base) in enumerate(layers):
        for k in range(wn(n)):
            x = int((k + rng.random()) * W / wn(n))
            top = rng.randint(-20, 20)
            r = 7 + i * 4
            for _ in range(5):  # silvery-grey crowns
                cx, cy = x + rng.randint(-r, r), top + rng.randint(0, r)
                d.ellipse([cx - r, cy - r // 2, cx + r, cy + r // 2], fill=hexc(crown))
            d.rectangle([x, top + r, x + w_, base], fill=hexc(bark))
            for y in range(top + r + 4, base - 2, rng.randint(5, 9)):  # dark bark marks
                d.line([x, y, x + w_, y], fill=hexc(mark))
            if i == 2:
                d.line([x, top + r, x, base], fill=hexc("#f4f8fc"))  # lit edge
        d.rectangle([0, base, W, H], fill=hexc(crown))
        if i < 2:
            mist(img, base - 30, base + 4, (200, 210, 220, 50))
            d = ImageDraw.Draw(img)
    ground(d, rng, 131, "#3a4440", "#6a7470", ["#4a5450", "#8a9490"])
    grass(d, rng, 132, ["#5a6a5e", "#7a8a80"], 0.5, 3)
    for _ in range(wn(40)):  # falling silver leaves
        x, y = rng.randint(0, W), rng.randint(10, 145)
        d.line([x, y, x + 1, y], fill=hexc(rng.choice(["#e8eef4", "#c8d0d8"])))
    mist(img, 118, 140, (210, 218, 228, 40))
    return img


def starbloom_glade(rng):
    """A clearing at night under a sky thick with stars: the glade ringed by dark trees, starblooms glowing in the grass."""
    img = Image.new("RGBA", (W, H))
    vgrad(img, "#0c0c24", "#20204a")
    d = ImageDraw.Draw(img)
    # a band of stars across the sky
    for _ in range(wn(260)):
        t = rng.random()
        x = int(t * W)
        y = int(10 + 50 * t + rng.gauss(0, 10))
        d.point((x, y), fill=hexc(rng.choice(["#6a6a98", "#9a9ac8", "#c8c8e8"])))
    stars(d, rng, wn(60), 100)
    for _ in range(wn(6)):  # bright stars with crosses
        x, y = rng.randint(0, W), rng.randint(4, 80)
        c = hexc("#f4f0d8")
        d.point((x, y), fill=c)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            d.point((x + dx, y + dy), fill=c[:3] + (140,))
    treeline(d, rng, 108, 54, "#0e1024", 9, "pine")
    # the ring of trees closing in at both sides
    for side_x in (wx(10), wx(30), wx(212), wx(232)):
        pine(d, side_x, 134, 110 + rng.randint(-10, 10), hexc("#080a18"))
    ground(d, rng, 126, "#141c30", "#22304a", ["#1a2440", "#283a58"])
    grass(d, rng, 128, ["#1e2c48", "#2a3c5a"], 0.6, 4)
    blooms = [(rng.randint(wx(40), wx(200)), rng.randint(128, 146)) for _ in range(wn(14))]
    for bx, by in blooms:
        glow(img, bx, by, (230, 220, 150), 0.3)
    d = ImageDraw.Draw(img)
    for bx, by in blooms:  # five-point blooms
        c = hexc(rng.choice(["#fff4c8", "#f0e0a0", "#ffffff"]))
        d.point((bx, by), fill=c)
        for dx, dy in ((1, 0), (-1, 0), (0, -1), (1, 1), (-1, 1)):
            d.point((bx + dx, by + dy), fill=c)
        d.line([bx, by + 2, bx, by + 4], fill=hexc("#3a5a48"))
    fireflies(img, rng, wn(14), "#f0e8b0", 60, 126, 1)
    return img


# node id -> (name, scene)
NODES = [
    ("flax_patch", "Flax Patch", lambda r: flax(r, False)),
    ("berry_bush", "Berry Bush", berry),
    ("cotton_bush", "Cotton Bush", cotton),
    ("nesting_hedge", "Nesting Hedge", nesting_hedge),
    ("henhouse", "Henhouse", henhouse),
    ("mushroom_ring", "Mushroom Ring", mushroom_ring),
    ("flax_field", "Flax Field", lambda r: flax(r, True)),
    ("sunfruit_bush", "Sunfruit Bush", sunfruit),
    ("cliffside_nests", "Cliffside Nests", cliffside_nests),
    ("glowcap_hollow", "Glowcap Hollow", glowcap_hollow),
    ("silverbark_thicket", "Silverbark Thicket", silverbark_thicket),
    ("starbloom_glade", "Starbloom Glade", starbloom_glade),
]


def font(size):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def sheet(scenes):
    """Every scene at full strength, 2x, two columns, with its node's name."""
    s, pad, lab = 2, 10, 22
    cols = 2
    rows = (len(scenes) + 1) // cols
    out = Image.new("RGB", (cols * (W * s + pad) + pad, rows * (H * s + pad + lab) + pad), (18, 16, 14))
    d = ImageDraw.Draw(out)
    f = font(15)
    for i, (name, img) in enumerate(scenes):
        x, y = pad + (i % cols) * (W * s + pad), pad + (i // cols) * (H * s + pad + lab)
        d.text((x, y), name, fill=(217, 173, 85), font=f)
        bg = Image.new("RGBA", img.size, (28, 24, 21, 255))
        bg.alpha_composite(img)
        out.paste(bg.resize((W * s, H * s), Image.NEAREST), (x, y + lab))
    return out


def ingame(old, scenes):
    """As the game shows it: the scene at 20% over the panel colour, node cards on top. Old next to three new ones."""
    s, pad, lab = 2, 10, 22
    picks = [("Now (every node)", old)] + scenes
    out = Image.new("RGB", (2 * (W * s + pad) + pad, 2 * (H * s + pad + lab) + pad), (13, 11, 9))
    d = ImageDraw.Draw(out)
    f, fs = font(15), font(12)
    for i, (name, img) in enumerate(picks[:4]):
        x, y = pad + (i % 2) * (W * s + pad), pad + (i // 2) * (H * s + pad + lab)
        d.text((x, y), name, fill=(217, 173, 85), font=f)
        panel = Image.new("RGBA", (W, H), hexc("#1c1815"))
        faded = img.copy()
        faded.putalpha(faded.getchannel("A").point(lambda a: a * 20 // 100))
        panel.alpha_composite(faded)
        big = panel.resize((W * s, H * s), Image.NEAREST)
        bd = ImageDraw.Draw(big, "RGBA")
        for k in range(3):  # three node cards
            cx = 40 + k * 270
            bd.rectangle([cx, 60, cx + 240, 230], fill=(38, 32, 27, 215), outline=(217, 173, 85, 255), width=2)
            bd.rectangle([cx + 14, 76, cx + 78, 140], fill=(28, 24, 21, 255), outline=(120, 96, 50, 255))
            bd.text((cx + 92, 80), "Node name", fill=(236, 226, 206), font=fs)
            bd.text((cx + 92, 100), "Lv 1  ·  3.2s", fill=(170, 160, 140), font=fs)
            bd.rectangle([cx + 14, 190, cx + 226, 216], fill=(217, 173, 85, 255))
        out.paste(big.convert("RGB"), (x, y + lab))
    return out


def main():
    scenes = [(name, finish(fn(random.Random(nid)))) for nid, name, fn in NODES]
    sheet(scenes).save(os.path.join(HERE, "sheet.png"))
    old = Image.open(os.path.join(ROOT, "Assets", "Resources", "Art", "Backdrops", "foraging.png")).convert("RGBA")
    pick = dict(scenes)
    ingame(old, [(n, pick[n]) for n in ("Flax Field", "Glowcap Hollow", "Starbloom Glade")]).save(os.path.join(HERE, "ingame.png"))
    print("wrote sheet.png and ingame.png")


if __name__ == "__main__":
    main()
