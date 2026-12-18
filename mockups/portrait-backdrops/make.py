"""Mockup: simple tall skill backdrops (144x256) used only in portrait, where the wide 432x150 scenes crop to a narrow
zoomed sliver. Flat sky/wall gradient, two or three silhouette layers and one motif low in the frame, so cards sit on
calm colour. Run: python3 mockups/portrait-backdrops/make.py (writes the PNGs next to this file)."""

import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))

from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

from art.backdrop_kit import finish, mix, pine  # noqa: E402
from art.core import font, hexc  # noqa: E402

W, H = 144, 256  # tall: one art px is about 2.7 screen px on a 390-wide phone, like the landscape scenes


# ------------------------------------------------------------------ shared pieces

def grad(d, y0, y1, top, bot):
    for y in range(y0, y1):
        t = (y - y0) / max(1, y1 - y0 - 1)
        d.line([0, y, W, y], fill=mix(hexc(top), hexc(bot), t))


def hills(d, base, amp, col, rng, step=None):
    """A soft ridge line filled down to the bottom."""
    ph, f = rng.random() * 6, rng.uniform(0.03, 0.06)
    pts = [(x, base - amp * (0.5 + 0.5 * math.sin(x * f + ph)) - rng.randint(0, 1)) for x in range(0, W + 1, 2)]
    d.polygon(pts + [(W, H), (0, H)], fill=hexc(col))


def stars(d, rng, n, y1, col="#d8d0b8"):
    for _ in range(n):
        d.point((rng.randrange(W), rng.randrange(y1)), fill=hexc(col, rng.randint(90, 220)))


def glow(img, cx, cy, r, col, a=110):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse([cx - r, cy - r, cx + r, cy + r], fill=hexc(col, a))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r / 2)))


def bricks(d, y0, y1, col, line):
    for y in range(y0, y1, 6):
        d.line([0, y, W, y], fill=hexc(line))
        off = 0 if (y // 6) % 2 else 6
        for x in range(off, W, 12):
            d.line([x, y, x, y + 5], fill=hexc(line))


def shelf(d, x0, x1, y, col="#3a2a1c"):
    d.rectangle([x0, y, x1, y + 2], fill=hexc(col))


def column(d, x, y0, y1, w, col, cap):
    d.rectangle([x, y0, x + w, y1], fill=hexc(col))
    d.rectangle([x - 2, y0 - 3, x + w + 2, y0], fill=hexc(cap))
    d.rectangle([x - 2, y1, x + w + 2, y1 + 3], fill=hexc(cap))


# ------------------------------------------------------------------ scenes

def woodcutting(rng):
    img = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(img)
    grad(d, 0, H, "#2b4a52", "#1d2a1c")
    for layer, (base, col, n) in enumerate([(170, "#243a2c", 9), (205, "#1c3022", 7), (250, "#132216", 5)]):
        for i in range(n):
            x = int((i + rng.random() * 0.6) * W / (n - 1)) - 6
            pine(d, x, base, rng.randint(50, 70) + layer * 12, hexc(col))
    d.rectangle([0, 238, W, H], fill=hexc("#132216"))
    return img


def mining(rng):
    img = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(img)
    grad(d, 0, H, "#1e1b1f", "#2e2620")
    glow(img, W // 2, 150, 44, "#c88a3a", 70)  # lantern light down the tunnel
    d = ImageDraw.Draw(img)
    for side in (0, 1):  # rough rock walls
        pts = [(0 if side == 0 else W, 0)]
        for y in range(0, H + 1, 12):
            x = 22 + rng.randint(-6, 8)
            pts.append((x if side == 0 else W - x, y))
        pts.append((0 if side == 0 else W, H))
        d.polygon(pts, fill=hexc("#16130f"))
    for _ in range(14):  # ore glints
        x = rng.choice([rng.randint(4, 24), rng.randint(W - 24, W - 4)])
        d.point((x, rng.randint(10, H - 20)), fill=hexc(rng.choice(["#d98a4a", "#b8c4cc", "#e8c860"])))
    for y in range(176, H, 8):  # rails into the dark
        w = 10 + (y - 176) // 3
        d.line([W // 2 - w, y, W // 2 + w, y], fill=hexc("#3a2c20"))
    d.line([W // 2 - 8, 176, W // 2 - 36, H], fill=hexc("#6a5a4a"))
    d.line([W // 2 + 8, 176, W // 2 + 36, H], fill=hexc("#6a5a4a"))
    return img


def fishing(rng):
    img = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(img)
    grad(d, 0, H, "#2c6a80", "#0c1e2c")
    for i in range(5):  # light shafts
        x = rng.randint(0, W)
        g = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(g).polygon([(x, 0), (x + 8, 0), (x + 30, H), (x + 14, H)], fill=hexc("#9ad8e8", 22))
        img.alpha_composite(g)
    d = ImageDraw.Draw(img)
    for _ in range(6):  # small fish silhouettes
        x, y = rng.randint(10, W - 20), rng.randint(60, 200)
        d.ellipse([x, y, x + 9, y + 4], fill=hexc("#0e2a38"))
        d.polygon([(x, y + 2), (x - 4, y), (x - 4, y + 4)], fill=hexc("#0e2a38"))
    hills(d, 236, 10, "#0a1820", rng)
    for i in range(7):  # weeds
        x = rng.randint(4, W - 4)
        for y in range(H - 1, H - rng.randint(20, 44), -1):
            d.point((x + int(2 * math.sin(y * 0.3 + i)), y), fill=hexc("#1c4030"))
    return img


def foraging(rng):
    img = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(img)
    grad(d, 0, 150, "#4a7a8a", "#a8b880")
    hills(d, 150, 14, "#4a6a3a", rng)
    hills(d, 190, 10, "#3a5a2c", rng)
    grad(d, 210, H, "#304a24", "#22361a")
    for _ in range(5):  # bushes with berries
        x, y = rng.randint(0, W - 20), rng.randint(196, 232)
        d.ellipse([x, y, x + 22, y + 14], fill=hexc("#284420"))
        for _ in range(4):
            d.point((x + rng.randint(4, 18), y + rng.randint(3, 10)), fill=hexc("#b8384a"))
    for _ in range(3):  # mushrooms
        x, y = rng.randint(6, W - 10), rng.randint(238, 250)
        d.rectangle([x + 2, y, x + 3, y + 4], fill=hexc("#e0d8c0"))
        d.ellipse([x, y - 3, x + 5, y + 1], fill=hexc("#c04a30"))
    return img


def thieving(rng):
    img = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(img)
    grad(d, 0, H, "#141a30", "#24203a")
    stars(d, rng, 40, 120)
    glow(img, 108, 40, 14, "#e8e0c0", 90)
    d = ImageDraw.Draw(img)
    d.ellipse([101, 33, 115, 47], fill=hexc("#e8e0c4"))
    x = -4
    while x < W:  # rooftops
        w, h = rng.randint(22, 34), rng.randint(70, 120)
        top = H - h
        d.rectangle([x, top, x + w, H], fill=hexc("#0e0e18"))
        d.polygon([(x - 2, top), (x + w // 2, top - 12), (x + w + 2, top)], fill=hexc("#0e0e18"))
        for _ in range(rng.randint(0, 2)):
            wx, wy = x + rng.randint(4, w - 6), top + rng.randint(8, h - 20)
            d.rectangle([wx, wy, wx + 3, wy + 4], fill=hexc("#e0a848"))
        x += w + 1
    return img


def sailing(rng):
    img = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(img)
    grad(d, 0, 140, "#3a6a98", "#e0b080")
    glow(img, 40, 126, 18, "#f8d890", 140)
    d = ImageDraw.Draw(img)
    grad(d, 140, H, "#2a5070", "#0e2236")
    for y in range(146, H, 7):  # wave glints
        for _ in range(3):
            x = rng.randint(0, W - 8)
            d.line([x, y, x + rng.randint(3, 8), y], fill=hexc("#6a98b8", 120))
    # ship silhouette
    d.polygon([(70, 146), (126, 146), (118, 156), (78, 156)], fill=hexc("#1a1410"))
    d.line([98, 146, 98, 96], fill=hexc("#1a1410"))
    d.polygon([(99, 100), (99, 140), (122, 140)], fill=hexc("#e8dcc0", 220))
    d.polygon([(97, 104), (97, 140), (78, 140)], fill=hexc("#d8ccb0", 220))
    return img


def cartography(rng):
    img = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(img)
    grad(d, 0, H, "#6a8aa0", "#c8b088")
    hills(d, 120, 26, "#6a7890", rng)
    hills(d, 160, 18, "#58685a", rng)
    hills(d, 200, 12, "#4a5a3a", rng)
    grad(d, 224, H, "#3e4a2e", "#2e3822")
    # a dotted route winding down to an X
    pts = [(30 + int(30 * math.sin(t * 0.09)) + t // 3, 100 + t) for t in range(0, 140, 4)]
    for p in pts[::2]:
        d.point(p, fill=hexc("#f0e0b0"))
    x, y = pts[-1]
    d.line([x - 3, y - 3, x + 3, y + 3], fill=hexc("#c03828"), width=2)
    d.line([x - 3, y + 3, x + 3, y - 3], fill=hexc("#c03828"), width=2)
    return img


def farming(rng):
    img = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(img)
    grad(d, 0, 120, "#78a8c8", "#e8d8a0")
    glow(img, 110, 70, 16, "#fff0b0", 150)
    d = ImageDraw.Draw(img)
    hills(d, 120, 8, "#6a8a48", rng)
    grad(d, 126, H, "#6a5430", "#3a2c18")
    for i in range(-8, 9):  # furrows converging on the horizon
        d.line([W // 2 + i * 3, 126, W // 2 + i * 26, H], fill=hexc("#4a7a2c"), width=2)
    return img


def husbandry(rng):
    img = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(img)
    grad(d, 0, 150, "#80b0d0", "#d8e0b0")
    hills(d, 150, 12, "#5a8a40", rng)
    d.polygon([(20, 150), (20, 112), (44, 96), (68, 112), (68, 150)], fill=hexc("#7a2a20"))  # barn
    d.rectangle([36, 128, 52, 150], fill=hexc("#3a1410"))
    grad(d, 160, H, "#4a7a30", "#2e5020")
    for x in range(0, W, 18):  # fence
        d.rectangle([x, 196, x + 2, 216], fill=hexc("#6a4a2a"))
    d.line([0, 201, W, 201], fill=hexc("#7a5a34"), width=2)
    d.line([0, 209, W, 209], fill=hexc("#7a5a34"), width=2)
    return img


def smithing(rng):
    img = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(img)
    grad(d, 0, H, "#1a1210", "#3a1a10")
    glow(img, W // 2, 230, 70, "#e05a1a", 120)
    d = ImageDraw.Draw(img)
    bricks(d, 0, 170, "#241812", "#1a100c")
    d.polygon([(40, 246), (104, 246), (96, 236), (48, 236)], fill=hexc("#0e0a08"))  # anvil
    d.rectangle([58, 222, 86, 236], fill=hexc("#0e0a08"))
    d.polygon([(44, 218), (100, 218), (108, 222), (40, 224)], fill=hexc("#0e0a08"))
    for _ in range(18):  # embers
        d.point((rng.randint(20, W - 20), rng.randint(140, 230)), fill=hexc(rng.choice(["#ffb040", "#ff7020"])))
    return img


def cooking(rng):
    img = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(img)
    grad(d, 0, H, "#3a2a1e", "#22180f")
    bricks(d, 0, H, "#3a2a1e", "#2a1c12")
    d.rectangle([30, 160, 114, H], fill=hexc("#1a120c"))  # hearth
    d.ellipse([30, 132, 114, 188], fill=hexc("#1a120c"))
    glow(img, W // 2, 228, 34, "#f08030", 160)
    d = ImageDraw.Draw(img)
    d.ellipse([54, 196, 90, 222], fill=hexc("#141010"))  # pot
    d.line([72, 140, 72, 198], fill=hexc("#2a2420"))
    return img


def crafting(rng):
    img = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(img)
    grad(d, 0, H, "#4a3626", "#2a1e14")
    for x in range(0, W, 16):  # planked wall
        d.line([x, 0, x, H], fill=hexc("#3a2a1c"))
    for y in (70, 120, 170):
        shelf(d, 10, W - 10, y)
        x = 14
        while x < W - 20:
            c = rng.choice(["#8a6a3a", "#a08050", "#6a7a8a", "#8a3a3a"])
            w = rng.randint(6, 14)
            d.rectangle([x, y - rng.randint(6, 14), x + w, y - 1], fill=hexc(c))
            x += w + rng.randint(3, 8)
    d.rectangle([0, 220, W, H], fill=hexc("#22180f"))  # bench
    return img


def fletching(rng):
    img = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(img)
    grad(d, 0, H, "#5a7a6a", "#2a3a22")
    hills(d, 160, 20, "#34502a", rng)
    for i in range(6):
        pine(d, rng.randint(0, W), 190, rng.randint(40, 60), hexc("#22381e"))
    grad(d, 210, H, "#3a5a28", "#263a1a")
    cx, cy = W // 2, 200  # target on a stand
    for r, c in ((18, "#e8dcc0"), (13, "#b83a2a"), (8, "#e8dcc0"), (3, "#b83a2a")):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=hexc(c))
    d.line([cx - 10, cy + 16, cx - 16, H], fill=hexc("#4a3420"), width=2)
    d.line([cx + 10, cy + 16, cx + 16, H], fill=hexc("#4a3420"), width=2)
    return img


def inscription(rng):
    img = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(img)
    grad(d, 0, H, "#2a2030", "#1a1418")
    d.rectangle([50, 30, 94, 120], fill=hexc("#7a90b0"))  # arched window
    d.ellipse([50, 10, 94, 54], fill=hexc("#7a90b0"))
    d.line([72, 12, 72, 120], fill=hexc("#2a2030"), width=2)
    d.line([50, 70, 94, 70], fill=hexc("#2a2030"), width=2)
    glow(img, 72, 150, 40, "#a0b8d8", 60)
    d = ImageDraw.Draw(img)
    for side in (0, W - 36):  # bookcases
        d.rectangle([side, 0, side + 36, H], fill=hexc("#2a1a12"))
        for y in range(14, H, 22):
            shelf(d, side, side + 36, y, "#1a0e08")
            x = side + 3
            while x < side + 32:
                w = rng.randint(2, 4)
                d.rectangle([x, y - rng.randint(10, 16), x + w - 1, y - 1],
                            fill=hexc(rng.choice(["#6a2a2a", "#2a4a6a", "#4a5a2a", "#7a6a3a"])))
                x += w + 1
    return img


def devotion(rng):
    img = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(img)
    grad(d, 0, H, "#2a2a3a", "#1a1820")
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))  # light from above onto the statue
    ImageDraw.Draw(g).polygon([(60, 0), (84, 0), (100, 230), (44, 230)], fill=hexc("#f0e0a0", 40))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(3)))
    d = ImageDraw.Draw(img)
    for x in (8, 118):
        column(d, x, 20, 236, 16, "#4a4658", "#5a5668")
    d.rectangle([56, 206, 88, 236], fill=hexc("#3a3648"))  # plinth
    d.ellipse([66, 140, 78, 152], fill=hexc("#6a667a"))  # statue
    d.polygon([(62, 154), (82, 154), (86, 206), (58, 206)], fill=hexc("#6a667a"))
    d.rectangle([0, 236, W, H], fill=hexc("#22202c"))
    return img


def herblore(rng):
    img = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(img)
    grad(d, 0, H, "#24302a", "#141c18")
    for y in (60, 110):
        shelf(d, 8, W - 8, y, "#2a2018")
        for x in range(14, W - 14, 14):
            c = rng.choice(["#4ab070", "#a04ab0", "#4a80c0", "#c0a040"])
            d.rectangle([x, y - 10, x + 6, y - 1], fill=hexc(c, 200))
            d.rectangle([x + 2, y - 13, x + 4, y - 10], fill=hexc("#8a7a6a"))
    glow(img, W // 2, 215, 36, "#5ad080", 110)
    d = ImageDraw.Draw(img)
    d.ellipse([42, 196, 102, 240], fill=hexc("#101412"))  # cauldron
    d.ellipse([46, 196, 98, 206], fill=hexc("#5ad080"))
    d.rectangle([0, 240, W, H], fill=hexc("#101412"))
    return img


def construction(rng):
    img = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(img)
    grad(d, 0, H, "#88a8c0", "#d0c0a0")
    hills(d, 200, 8, "#7a8a5a", rng)
    d.rectangle([30, 110, 114, 220], fill=hexc("#a08868"))  # half-built wall
    for y in range(110, 220, 6):
        d.line([30, y, 114, y], fill=hexc("#7a6448"))
    for x in (24, 120):  # scaffold poles
        d.rectangle([x, 60, x + 2, 230], fill=hexc("#5a3e22"))
    for y in (100, 150, 200):
        d.rectangle([20, y, 126, y + 2], fill=hexc("#6a4a28"))
    d.line([40, 60, 104, 60], fill=hexc("#5a3e22"), width=2)
    grad(d, 228, H, "#6a5a3a", "#4a3e28")
    return img


def melee(rng):
    img = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(img)
    grad(d, 0, 120, "#506a88", "#a89880")
    d.rectangle([0, 90, W, 190], fill=hexc("#4a4038"))  # arena wall
    for x in range(0, W, 12):
        d.rectangle([x, 84, x + 6, 90], fill=hexc("#4a4038"))
    for x in (20, 66, 112):  # banners
        d.rectangle([x, 96, x + 12, 136], fill=hexc("#8a2a20"))
        d.polygon([(x, 136), (x + 12, 136), (x + 6, 142)], fill=hexc("#8a2a20"))
    grad(d, 190, H, "#9a8060", "#6a5438")
    return img


def ranged(rng):
    img = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(img)
    grad(d, 0, 160, "#80a8b8", "#c8c898")
    hills(d, 150, 16, "#5a7a48", rng)
    for i in range(5):
        pine(d, rng.randint(0, W), 172, rng.randint(36, 50), hexc("#3a5a30"))
    grad(d, 172, H, "#5a7a38", "#34501e")
    for cx, cy, r in ((36, 190, 8), (108, 200, 10)):  # far targets
        for k, c in ((r, "#e8dcc0"), (r * 2 // 3, "#b83a2a"), (r // 3, "#e8dcc0")):
            d.ellipse([cx - k, cy - k, cx + k, cy + k], fill=hexc(c))
    return img


def magic(rng):
    img = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(img)
    grad(d, 0, H, "#1a1640", "#2a1a3a")
    stars(d, rng, 60, 200, "#c8c0f0")
    glow(img, 72, 70, 30, "#8a6af0", 70)
    d = ImageDraw.Draw(img)
    d.rectangle([60, 80, 84, H], fill=hexc("#120e22"))  # tower
    d.polygon([(54, 82), (90, 82), (72, 48)], fill=hexc("#120e22"))
    d.rectangle([69, 110, 75, 118], fill=hexc("#b89af8"))
    hills(d, 230, 10, "#100c1c", rng)
    return img


SCENES = {
    "woodcutting": woodcutting, "mining": mining, "fishing": fishing, "foraging": foraging,
    "thieving": thieving, "sailing": sailing, "cartography": cartography, "farming": farming,
    "husbandry": husbandry, "smithing": smithing, "cooking": cooking, "crafting": crafting,
    "fletching": fletching, "inscription": inscription, "devotion": devotion, "herblore": herblore,
    "construction": construction, "melee": melee, "ranged": ranged, "magic": magic,
}


# ------------------------------------------------------------------ phone preview (how it reads in game)

PW, PH = 390, 640  # the portrait node area on a phone, in screen px
PANEL = hexc("#1c1815")


def cover(art, w, h):
    """CSS background-size: cover, centred, bottom-aligned (as .node-backdrop), nearest-neighbour."""
    s = max(w / art.width, h / art.height)
    big = art.resize((round(art.width * s), round(art.height * s)), Image.NEAREST)
    x = (big.width - w) // 2
    return big.crop((x, big.height - h, x + w, big.height))


def screen(art, title):
    out = Image.new("RGBA", (PW, PH + 40), hexc("#12100e"))
    d = ImageDraw.Draw(out)
    d.text((10, 12), title, font=font(15, True), fill=hexc("#d9ad55"))
    area = Image.new("RGBA", (PW, PH), PANEL)
    scene = cover(art, PW, PH - 14)
    faint = Image.blend(Image.new("RGBA", scene.size, PANEL), Image.alpha_composite(Image.new("RGBA", scene.size, PANEL), scene), 0.2)
    area.paste(faint, (0, 0))
    blur = faint.filter(ImageFilter.GaussianBlur(10))
    ad = ImageDraw.Draw(area)
    ad.rectangle([10, 10, PW - 10, 40], fill=hexc("#26201b"), outline=hexc("#3e342b"))  # fold strip
    y = 52
    for i in range(2):  # two node cards, frosted over the scene
        box = (10, y, PW - 10, y + 210)
        area.paste(blur.crop(box), box[:2])
        ad.rectangle([box[0] + 1, box[1] + 1, box[2] - 1, box[1] + 120], fill=hexc("#191511", 90))
        ad.rectangle(box, outline=hexc("#8a6a2c"))
        ad.rectangle([PW // 2 - 50, y + 135, PW // 2 + 50, y + 145], fill=hexc("#efe3cc", 60))
        ad.rectangle([PW // 2 - 70, y + 160, PW // 2 + 70, y + 166], fill=hexc("#a8977e", 50))
        y += 222
    out.paste(area, (0, 40))
    return out


def main():
    old_dir = os.path.join(ROOT, "Assets", "Resources", "Art", "Backdrops")
    arts = {sid: finish(fn(random.Random(sid))) for sid, fn in SCENES.items()}
    for sid, a in arts.items():
        a.save(os.path.join(HERE, "art_" + sid + ".png"))

    # 1. every new portrait backdrop at full strength, 2x
    cols, pad = 5, 16
    rows = (len(arts) + cols - 1) // cols
    sheet = Image.new("RGBA", (pad + cols * (W * 2 + pad), 56 + rows * (H * 2 + 30)), hexc("#12100e"))
    d = ImageDraw.Draw(sheet)
    d.text((pad, 16), "Portrait skill backdrops (144x256, at 2x, full strength)", font=font(20, True), fill=hexc("#d9ad55"))
    for i, (sid, a) in enumerate(arts.items()):
        x, y = pad + (i % cols) * (W * 2 + pad), 56 + (i // cols) * (H * 2 + 30)
        sheet.alpha_composite(a.resize((W * 2, H * 2), Image.NEAREST), (x, y))
        d.text((x, y + H * 2 + 6), sid, font=font(13), fill=hexc("#a8977e"))
    sheet.save(os.path.join(HERE, "1-all-portrait.png"))

    # 2. before / after on a phone, as the game shows it (20% opacity, frosted cards)
    picks = ["woodcutting", "mining", "fishing", "smithing"]
    pair = Image.new("RGBA", (len(picks) * (PW * 2 + 40) + 20, PH + 100), hexc("#0d0b09"))
    d = ImageDraw.Draw(pair)
    d.text((20, 14), "Before (wide scene cropped) / After (portrait scene), in-game strength", font=font(20, True), fill=hexc("#d9ad55"))
    for i, sid in enumerate(picks):
        x = 20 + i * (PW * 2 + 40)
        pair.alpha_composite(screen(Image.open(os.path.join(old_dir, sid + ".png")).convert("RGBA"), sid + " - now"), (x, 50))
        pair.alpha_composite(screen(arts[sid], sid + " - new"), (x + PW + 8, 50))
    pair.save(os.path.join(HERE, "2-before-after.png"))

    # 3. the same, full strength, so the shapes are easy to judge
    full = Image.new("RGBA", (len(picks) * (PW * 2 + 40) + 20, PH + 70), hexc("#0d0b09"))
    for i, sid in enumerate(picks):
        x = 20 + i * (PW * 2 + 40)
        old = Image.open(os.path.join(old_dir, sid + ".png")).convert("RGBA")
        full.alpha_composite(cover(old, PW, PH), (x, 50))
        full.alpha_composite(cover(arts[sid], PW, PH), (x + PW + 8, 50))
        ImageDraw.Draw(full).text((x, 20), sid + ": now | new  (full strength)", font=font(16, True), fill=hexc("#d9ad55"))
    full.save(os.path.join(HERE, "3-before-after-full.png"))
    print("done")


if __name__ == "__main__":
    main()
