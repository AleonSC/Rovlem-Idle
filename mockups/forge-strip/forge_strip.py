"""Mockup: a more detailed Smithing work-scene backdrop (Anim/bg_smithing, 128x48, tiled every 384 px at 3x).
A forge built over the lava works: timber ceiling with chains, stone walls, a hooded hearth with bellows, a weapon
wall, a shelf of bars, a lantern, an iron floor vent glowing with the lava below, coal, a quench barrel.
The middle (where a lane's smith and furnace stand) is kept calm. Run: python3 forge_strip.py"""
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
    for x, ln in ((40, 9), (88, 6)):
        for y in range(4, 4 + ln, 2):
            d.point((x, y), fill=hexc("#5c616b"))
            d.point((x, y + 1), fill=hexc("#3e424a"))
        d.line([(x, 4 + ln), (x + 1, 5 + ln)], fill=hexc("#8c929c"))
        d.point((x - 1, 4 + ln), fill=hexc("#8c929c"))


def weapon_wall(d):
    """Finished work on display: a round shield, two crossed swords and an axe."""
    for a, b in (((3, 10), (25, 30)), ((25, 10), (3, 30))):  # crossed swords behind it
        d.line([a, b], fill=hexc("#aab3c0"))
        d.point(a, fill=hexc("#ffffff"))
    cx, cy = 14, 17  # shield
    d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=OUTLINE)
    d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=hexc("#7a3a2a"))
    d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], outline=hexc("#b87a44"))
    d.ellipse([cx - 1, cy - 1, cx + 1, cy + 1], fill=hexc("#d0d4dc"))
    d.line([(cx - 4, cy - 4), (cx - 2, cy - 4)], fill=hexc("#e0a870"))
    d.line([(4, 29), (6, 27)], fill=hexc("#6a4426"), width=2)  # hilts
    d.line([(24, 29), (22, 27)], fill=hexc("#6a4426"), width=2)
    d.line([(30, 11), (30, 30)], fill=hexc("#6a4426"))  # axe on a peg
    d.polygon([(31, 12), (35, 10), (35, 17), (31, 15)], fill=hexc("#8c8f96"))
    d.line([(35, 10), (35, 17)], fill=hexc("#d0d4dc"))
    d.point((30, 10), fill=hexc("#3e424a"))


def shelf(d):
    """A shelf of finished bars and a jar of rivets, under a lantern."""
    x0, x1, y = 40, 60, 22
    d.rectangle([x0, y, x1, y + 1], fill=hexc("#6a4a2a"))
    d.line([(x0, y), (x1, y)], fill=hexc("#8a6440"))
    for bx in (x0 + 2, x1 - 2):
        d.line([(bx, y + 2), (bx - 1, y + 4)], fill=hexc("#4a3018"))
    for k, (m, n) in enumerate((("bronze", 3), ("iron", 2), ("gold", 1))):
        for j in range(n):
            bx = x0 + 1 + k * 6 + j % 2 * 2
            by = y - 2 - j // 2 * 2 - (j == 1) * 2
            col = hexc(METALS[m])
            d.rectangle([bx, by, bx + 4, by + 1], fill=col)
            d.line([(bx, by), (bx + 4, by)], fill=shade(col, 1.3))
    d.rectangle([x1 - 4, y - 4, x1 - 1, y - 1], fill=hexc("#3a3e44"))  # rivet jar
    d.point((x1 - 3, y - 3), fill=hexc("#8c929c"))


def lantern(img, x, y):
    d = ImageDraw.Draw(img)
    glow(img, x, y + 4, 9, (255, 180, 80), 70)
    d = ImageDraw.Draw(img)
    d.line([(x - 2, y - 1), (x, y - 1)], fill=hexc("#1e1a18"))
    d.rectangle([x - 1, y, x + 1, y + 4], fill=hexc("#e8963a"))
    d.point((x, y + 2), fill=hexc("#fff0b0"))
    d.line([(x - 1, y), (x + 1, y)], fill=hexc("#2a2420"))
    d.line([(x - 1, y + 5), (x + 1, y + 5)], fill=hexc("#2a2420"))


def tool_rack(d):
    """Tongs, hammers, a file and a punch on a rack (quieter than the old one: the lane stands in front)."""
    d.line([(66, 9), (90, 9)], fill=hexc("#5a3b25"), width=2)
    for tx, kind in ((69, "tongs"), (74, "hammer"), (79, "tongs"), (84, "file"), (88, "hammer")):
        d.point((tx, 11), fill=hexc("#2a2420"))
        if kind == "tongs":
            d.line([(tx - 1, 11), (tx - 2, 22)], fill=hexc("#2c2f35"))
            d.line([(tx + 1, 11), (tx + 2, 22)], fill=hexc("#3e424a"))
        elif kind == "hammer":
            d.line([(tx, 11), (tx, 21)], fill=hexc("#6a4a30"))
            d.rectangle([tx - 2, 19, tx + 2, 22], fill=hexc("#6a6e76"))
            d.line([(tx - 2, 19), (tx + 2, 19)], fill=hexc("#9aa0aa"))
        else:
            d.line([(tx, 11), (tx, 21)], fill=hexc("#8c8a86"))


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
    """Flagstones with soot, an iron vent glowing with the lava works below, a coal bucket and a quench barrel."""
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
    cx = 58  # coal bucket and a scatter of coal
    d.polygon([(cx - 4, FLOOR - 6), (cx + 4, FLOOR - 6), (cx + 3, FLOOR), (cx - 3, FLOOR)], fill=hexc("#3e424a"))
    d.line([(cx - 4, FLOOR - 6), (cx + 4, FLOOR - 6)], fill=hexc("#6a707a"))
    d.arc([cx - 4, FLOOR - 10, cx + 4, FLOOR - 4], 180, 360, fill=hexc("#5c616b"))
    for k in range(5):
        d.point((cx - 3 + k * 2, FLOOR - 7 - k % 2), fill=hexc("#1a1816"))
    for k in range(4):
        d.point((cx + 5 + k * 2, FLOOR - 1), fill=hexc("#1a1816"))
    qx = 124  # quench barrel, half behind the tile edge (tiles meet seamlessly at x=0/128)
    for ox in (qx - W, qx):
        d.rounded_rectangle([ox - 5, FLOOR - 11, ox + 5, FLOOR], radius=2, fill=hexc("#5a3a20"))
        for y in (FLOOR - 9, FLOOR - 3):
            d.line([(ox - 5, y), (ox + 5, y)], fill=hexc("#3a3a3e"))
        d.ellipse([ox - 4, FLOOR - 13, ox + 4, FLOOR - 10], fill=hexc("#2a4a5a"))
        d.line([(ox - 2, FLOOR - 12), (ox + 1, FLOOR - 12)], fill=hexc("#6a9aaa"))


def backdrop():
    rng = random.Random("forge_strip")
    img = Image.new("RGBA", (W, H))
    wall(img, rng)
    d = ImageDraw.Draw(img)
    weapon_wall(d)
    shelf(d)
    tool_rack(d)
    lantern(img, 50, 8)
    hearth(img, rng)
    floor(img, rng)
    glow(img, HEARTH, 26, 30, (245, 130, 50), 70)
    return img


def lane(skill_clip="smelt_bronze_idle"):
    fur = Image.open(os.path.join(A, "Anim", skill_clip + ".png")).convert("RGBA").crop((0, 0, 48, 48))
    pl = Image.open(os.path.join(A, "Outfits", "knight", "Anim", "player_smith_idle.png")).convert("RGBA").crop((0, 0, 48, 48))
    l = Image.new("RGBA", (70, 48))
    l.alpha_composite(fur, (22, 0))
    l.alpha_composite(pl, (0, 0))
    return l.resize((210, 144), Image.NEAREST)


def strip(bg, width, n=1, clip="smelt_bronze_idle"):
    big = bg.resize((384, 144), Image.NEAREST)
    out = Image.new("RGBA", (width, 144))
    for x in range(0, width, 384):
        out.alpha_composite(big, (x, 0))
    w = width - 24
    gap = (w - n * 210) / (n + 1)
    for i in range(n):
        out.alpha_composite(lane(clip), (int(12 + gap + i * (210 + gap)), 0))
    return out


if __name__ == "__main__":
    new = backdrop()
    new.save(os.path.join(HERE, "bg_smithing_detailed.png"))
    old = Image.open(os.path.join(A, "Anim", "bg_smithing.png")).convert("RGBA")
    pad = 16
    tiles = Image.new("RGBA", (384, 144 * 2 + pad), hexc("#12100e"))
    tiles.alpha_composite(old.resize((384, 144), Image.NEAREST), (0, 0))
    tiles.alpha_composite(new.resize((384, 144), Image.NEAREST), (0, 144 + pad))
    tiles.resize((768, (144 * 2 + pad) * 2), Image.NEAREST).save(os.path.join(HERE, "tile_before_after.png"))
    rows = [strip(old, 1000), strip(new, 1000), strip(new, 1000, 3), strip(new, 1000, 1, "smith_bronze_sword_idle")]
    sheet = Image.new("RGBA", (1000, sum(r.height for r in rows) + pad * 3), hexc("#12100e"))
    y = 0
    for r in rows:
        sheet.alpha_composite(r, (0, y))
        y += r.height + pad
    sheet.save(os.path.join(HERE, "strips.png"))
