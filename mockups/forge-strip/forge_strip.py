"""Mockup: a more detailed Smithing work-scene backdrop (Anim/bg_smithing, 128x48, tiled every 384 px at 3x).
A forge built over the lava works: timber ceiling, stone walls, shelves of bars and
candles on sconces, all above the hired workers' heads (no hearth: the furnace in
the lane is the fire), and a floor kept flat (lanes stand anywhere) with an iron vent glowing with the lava below. Run: python3 forge_strip.py"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))
from artgen import hexc, shade, OUTLINE  # noqa: E402
from art.forge import glow  # noqa: E402

W, H = 128, 48
FLOOR = H - 8
A = os.path.join(ROOT, "Assets", "Resources", "Art")
HEARTH = 108
METALS = {"bronze": "#b87a44", "iron": "#8c8f96", "steel": "#aab3c0", "gold": "#e0b640", "silver": "#d0d4dc"}


def wall(img, rng):
    """Stone block wall, sooty towards the ceiling, with a timber ceiling beam and joists."""
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, FLOOR], fill=hexc("#221815"))
    for row in range(8):
        y = 4 + row * 5
        off = (row % 2) * 7
        for x in range(-off, W, 14):
            base = hexc(rng.choice(["#3e2c24", "#44302a", "#3a2a22", "#48342c"]))
            soot = max(0.55, min(1.0, 0.55 + y / 60))
            c = shade(base, soot)
            d.rectangle([x + 1, y, x + 12, y + 3], fill=c)
            d.line([(x + 1, y), (x + 12, y)], fill=shade(c, 1.15))  # lit top edge
            if rng.random() < 0.25:  # chips and cracks
                d.point((x + rng.randint(3, 10), y + rng.randint(1, 3)), fill=shade(c, 0.7))
    d.rectangle([0, 0, W, 3], fill=hexc("#3a2616"))  # ceiling beam
    d.line([(0, 3), (W, 3)], fill=hexc("#1c120a"))
    d.line([(0, 0), (W, 0)], fill=hexc("#5a3e24"))
    for x in range(6, W, 32):  # joist ends and a hanging chain with a hook
        d.rectangle([x, 0, x + 3, 4], fill=hexc("#4a3220"))
        d.point((x + 1, 1), fill=hexc("#6a4a2e"))
    for x, ln in ():
        for y in range(4, 4 + ln, 2):
            d.point((x, y), fill=hexc("#5c616b"))
            d.point((x, y + 1), fill=hexc("#3e424a"))
        d.line([(x, 4 + ln), (x + 1, 5 + ln)], fill=hexc("#8c929c"))
        d.point((x - 1, 4 + ln), fill=hexc("#8c929c"))


# Everything on the wall sits in the band above the hired workers' heads (their lanes are drawn at 2x, so they stand
# 32 art px tall: y 16 and down); your own lane (3x) stands in front of all of it.
TOP, BAND = 5, 16


def shelf(d, x0, stock=(("bronze", 3), ("iron", 2), ("gold", 1))):
    """A shelf of finished bars and a jar of rivets."""
    x1, y = x0 + 20, 13
    d.rectangle([x0, y, x1, y + 1], fill=hexc("#6a4a2a"))
    d.line([(x0, y), (x1, y)], fill=hexc("#8a6440"))
    for bx in (x0 + 2, x1 - 2):
        d.line([(bx, y + 2), (bx - 1, y + 3)], fill=hexc("#4a3018"))
    for k, (m, n) in enumerate(stock):
        for j in range(n):
            bx = x0 + 1 + k * 6 + j % 2 * 2
            by = y - 2 - (j == 1) * 2 - (j == 2) * 0
            col = hexc(METALS[m])
            d.rectangle([bx, by, bx + 4, by + 1], fill=col)
            d.line([(bx, by), (bx + 4, by)], fill=shade(col, 1.3))
    d.rectangle([x1 - 4, y - 4, x1 - 1, y - 1], fill=hexc("#3a3e44"))  # rivet jar
    d.point((x1 - 3, y - 3), fill=hexc("#8c929c"))


def candle(img, x, y):
    """A candle on an iron wall sconce: drip plate at y, the flame above it."""
    glow(img, x, y - 5, 8, (255, 190, 90), 65)
    d = ImageDraw.Draw(img)
    d.line([(x - 2, y + 1), (x + 2, y + 1)], fill=hexc("#3e424a"))  # drip plate
    d.line([(x, y + 2), (x, y + 4)], fill=hexc("#2c2f35"))  # bracket into the wall
    d.point((x - 1, y + 4), fill=hexc("#2c2f35"))
    d.rectangle([x - 1, y - 3, x, y], fill=hexc("#efe8da"))  # the candle
    d.point((x - 1, y - 3), fill=hexc("#ffffff"))
    d.point((x + 1, y), fill=hexc("#d8cfbe"))  # a drip of wax
    d.point((x, y - 5), fill=hexc("#ffd36a"))  # flame
    d.point((x, y - 4), fill=hexc("#ff8a2a"))
    d.point((x, y - 6), fill=hexc("#fff2b0"))


def tool_rack(d):
    """Tongs, hammers and a file on a rack."""
    x0 = 86
    d.line([(x0, TOP), (x0 + 26, TOP)], fill=hexc("#5a3b25"), width=2)
    for k, kind in enumerate(("tongs", "hammer", "tongs", "file", "hammer", "tongs")):
        tx = x0 + 3 + k * 4
        d.point((tx, TOP + 2), fill=hexc("#2a2420"))
        if kind == "tongs":
            d.line([(tx - 1, TOP + 2), (tx - 1, BAND - 1)], fill=hexc("#2c2f35"))
            d.line([(tx + 1, TOP + 2), (tx + 1, BAND - 1)], fill=hexc("#3e424a"))
        elif kind == "hammer":
            d.line([(tx, TOP + 2), (tx, BAND - 2)], fill=hexc("#6a4a30"))
            d.rectangle([tx - 2, BAND - 4, tx + 2, BAND - 2], fill=hexc("#6a6e76"))
            d.line([(tx - 2, BAND - 4), (tx + 2, BAND - 4)], fill=hexc("#9aa0aa"))
        else:
            d.line([(tx, TOP + 2), (tx, BAND - 2)], fill=hexc("#8c8a86"))


def hearth(img, rng):
    """Hooded hearth with a bed of coals, chimney up through the beam, bellows at its side."""
    d = ImageDraw.Draw(img)
    fx = HEARTH
    d.rectangle([fx - 5, 0, fx + 5, 8], fill=hexc("#2e2724"))  # chimney through the beam
    d.polygon([(fx - 16, 18), (fx + 16, 18), (fx + 7, 8), (fx - 7, 8)], fill=hexc("#3a3532"))  # hood
    d.line([(fx - 16, 18), (fx + 16, 18)], fill=hexc("#6a625a"))
    d.line([(fx - 7, 8), (fx + 7, 8)], fill=hexc("#57504a"))
    for k in range(3):  # rivets on the hood
        d.point((fx - 10 + k * 10, 16), fill=hexc("#8c929c"))
    for row in range(4):  # stone hearth body
        y = 26 + row * 4
        for x in range(fx - 14 + (row % 2) * 3, fx + 14, 6):
            d.rectangle([x, y, x + 4, y + 2], fill=hexc(rng.choice(["#4e423a", "#463a34", "#544840"])))
    d.rectangle([fx - 12, 26, fx + 12, 29], fill=hexc("#1a0e08"))  # the fire bed
    for i, c in enumerate(("#c8401a", "#e2512b", "#f59a2f", "#ffe27a")):
        d.ellipse([fx - 11 + i * 3, 22 + i, fx + 11 - i * 3, 29], fill=hexc(c))
    for _ in range(10):  # coals
        x = rng.randint(fx - 10, fx + 10)
        d.point((x, rng.randint(27, 29)), fill=hexc(rng.choice(["#3a1a10", "#ff8a2a", "#ffd36a"])))
    bx = fx - 22  # bellows hung at its side
    d.polygon([(bx - 5, 25), (bx + 5, 27), (bx + 5, 28), (bx - 5, 27)], fill=hexc("#6a4426"))
    d.polygon([(bx - 5, 33), (bx + 5, 30), (bx + 5, 31), (bx - 5, 34)], fill=hexc("#5a3a20"))
    d.polygon([(bx - 4, 27), (bx + 5, 28), (bx + 5, 30), (bx - 4, 33)], fill=hexc("#3a2414"))
    d.line([(bx + 5, 29), (bx + 9, 28)], fill=hexc("#4a4e54"))
    d.line([(bx - 8, 24), (bx - 5, 26)], fill=hexc("#6a4426"))


def floor(img, rng):
    """Flagstones with soot and coal, and an iron vent glowing with the lava works below."""
    d = ImageDraw.Draw(img)
    d.rectangle([0, FLOOR, W, H], fill=hexc("#3a3532"))
    d.line([(0, FLOOR), (W, FLOOR)], fill=hexc("#5a524a"))
    for y, off in ((FLOOR + 1, 0), (FLOOR + 4, 8)):
        d.line([(0, y + 2), (W, y + 2)], fill=hexc("#2c2826"))
        for x in range(off, W, 16):
            d.line([(x, y), (x, y + 2)], fill=hexc("#2c2826"))
    for _ in range(22):  # soot and grit
        d.point((rng.randrange(W), rng.randint(FLOOR + 1, H - 1)), fill=hexc(rng.choice(["#2a2624", "#4a443e"])))
    vx = 44  # iron floor vent over the lava works
    d.rectangle([vx - 6, FLOOR + 2, vx + 6, FLOOR + 5], fill=hexc("#1a0c06"))
    for x in range(vx - 5, vx + 6, 2):
        d.line([(x, FLOOR + 3), (x, FLOOR + 4)], fill=hexc("#e2512b"))
        d.point((x, FLOOR + 3), fill=hexc("#ffb050"))
    d.rectangle([vx - 6, FLOOR + 2, vx + 6, FLOOR + 5], outline=hexc("#3e424a"))
    glow(img, vx, FLOOR + 2, 10, (245, 110, 40), 55)
    d = ImageDraw.Draw(img)
    for k in range(6):  # a flat scatter of coal (nothing stands on the floor: the lanes stand everywhere)
        d.point((70 + k * 3 + k % 2, FLOOR + 1 + k % 3), fill=hexc("#1a1816"))


def backdrop():
    rng = random.Random("forge_strip")
    img = Image.new("RGBA", (W, H))
    wall(img, rng)
    d = ImageDraw.Draw(img)
    shelf(d, 32)
    shelf(d, 96, (("steel", 2), ("silver", 3), ("bronze", 1)))
    candle(img, 16, 13)
    candle(img, 80, 13)
    floor(img, rng)
    return img


def lane(who="player", scale=3, clip="smelt_bronze_idle"):
    """One lane as WorkScene builds it: the worker's frame, the target 22 units right (70 units wide), at its scale
    (yours 3, hired workers 2), standing on the strip's bottom."""
    fur = Image.open(os.path.join(A, "Anim", clip + ".png")).convert("RGBA").crop((0, 0, 48, 48))
    path = os.path.join(A, "Outfits", "knight", "Anim", "player_smith_idle.png") if who == "player" else \
        os.path.join(A, "Anim", who + "_smith_idle.png")
    pl = Image.open(path).convert("RGBA").crop((0, 0, 48, 48))
    l = Image.new("RGBA", (70, 48))
    l.alpha_composite(fur, (22, 0))
    l.alpha_composite(pl, (0, 0))
    return l.resize((70 * scale, 48 * scale), Image.NEAREST)


def strip(bg, width, hired=0, clip="smelt_bronze_idle"):
    """The bar at this width with you and `hired` workers, spread like WorkScene.PlaceLanes (equal gaps; when they
    don't fit, pinned to the edges and overlapping)."""
    big = bg.resize((384, 144), Image.NEAREST)
    out = Image.new("RGBA", (width, 144))
    for x in range(0, width, 384):
        out.alpha_composite(big, (x, 0))
    looks = ["worker2", "worker3", "worker4", "worker5"]
    lanes = [lane("player", 3, clip)] + [lane(looks[i % 4], 2, clip) for i in range(hired)]
    w = width - 24
    n = len(lanes)
    spare = w - sum(l.width for l in lanes)
    fits = spare >= 0 or n == 1
    gap = spare / (n + 1) if fits else spare / (n - 1)
    x = gap if fits else 0
    for l in lanes:
        out.alpha_composite(l, (int(12 + x), 144 - l.height))
        x += l.width + gap
    return out


def label(img, text):
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 8 + 7 * len(text), 16], fill=(18, 16, 14, 220))
    d.text((4, 2), text, fill=hexc("#d9ad55"))
    return img


if __name__ == "__main__":
    new = backdrop()
    new.save(os.path.join(HERE, "bg_smithing_detailed.png"))
    old = Image.open(os.path.join(A, "Anim", "bg_smithing.png")).convert("RGBA")
    pad = 16
    tiles = Image.new("RGBA", (384, 144 * 2 + pad), hexc("#12100e"))
    tiles.alpha_composite(old.resize((384, 144), Image.NEAREST), (0, 0))
    tiles.alpha_composite(new.resize((384, 144), Image.NEAREST), (0, 144 + pad))
    tiles.resize((768, (144 * 2 + pad) * 2), Image.NEAREST).save(os.path.join(HERE, "tile_before_after.png"))
    rows = [label(strip(old, 1000), "current, alone"), label(strip(new, 1000), "new, alone"),
            label(strip(new, 1000, 2), "new, 2 hired"), label(strip(new, 1000, 1, "smith_bronze_sword_idle"), "new, at the anvil")]
    sheet = Image.new("RGBA", (1000, sum(r.height for r in rows) + pad * 3), hexc("#12100e"))
    y = 0
    for r in rows:
        sheet.alpha_composite(r, (0, y))
        y += r.height + pad
    sheet.save(os.path.join(HERE, "strips.png"))
    five = [label(strip(new, 1000, 5), "1000 px: you + 5 hired"), label(strip(new, 1000, 4), "1000 px: 5 smiths (you + 4)"),
            label(strip(new, 800, 5), "800 px: you + 5 hired (squeezed)"), label(strip(new, 1600, 5), "1600 px: you + 5 hired")]
    sheet = Image.new("RGBA", (1600, sum(r.height for r in five) + pad * 3), hexc("#12100e"))
    y = 0
    for r in five:
        sheet.alpha_composite(r, (0, y))
        y += r.height + pad
    sheet.save(os.path.join(HERE, "five_workers.png"))
