"""The house on its hill (Art/Home/outside.png): sky, trees and fence, the earth cut through, and the house cut open so its
four rooms show. outside_shack.png is the same hill with only the Abandoned Shack on it. HomePanel puts the rooms
(construction.py) in the holes: the numbers below match HomePanel.Stage.cs. Also the light over a room (room_shade.png)
and round a fire (glow.png), and a preview sheet, out/home.png: the house furnished."""

import math
import os
import random

from PIL import Image, ImageDraw

from .core import ART, OUT, hexc, shade

W, H = 1760, 960  # the picture: wider than a desktop screen at 1x
HX, HY = 592, 134  # the house's top left corner
T = 8  # a timber
RW, RH, WALL = 272, 208, 96  # a room; its wall rows
SX, SY = RW + T, RH + T  # from one room to the next
G0, G1 = HY + SY + T + WALL, HY + 2 * SY + T  # the grass: from the Hall's wall line to its floor's edge

ROOM_AT = {"upstairs": (0, 0), "hall": (0, 1), "workshop": (1, 1), "cellar": (0, 2)}


def room_xy(rid):
    x, y = ROOM_AT[rid]
    return HX + T + x * SX, HY + T + y * SY


def _sky(d):
    sky = ["#5f8fb4", "#6a9abc", "#78a6c2", "#88b2c6", "#9abeca", "#aecbcc", "#c2d6ca", "#d4dec6"]
    for i, s in enumerate(sky):
        d.rectangle([0, i * G0 // 8, W, (i + 1) * G0 // 8], fill=hexc(s))
    for i in range(1, 8):  # dithered bands
        y = i * G0 // 8
        for x in range(0, W, 2):
            d.point((x, y - 1), fill=hexc(sky[i]))
            d.point((x + 1, y), fill=hexc(sky[i - 1]))


def _cloud(d, rng, x, y, w):
    for k in range(w // 7):
        cx, r = x + k * 7, rng.randint(5, 10) - abs(k - w // 14)
        d.ellipse([cx - r - 3, y - r, cx + r + 3, y + 3], fill=hexc("#e8eee4"))
    d.rectangle([x - 6, y + 1, x + w, y + 4], fill=hexc("#c6d6d6"))


def _land(d, rng):
    for base, amp, per, col, dk in ((44, 16, 150, "#7fa08e", "#769784"), (24, 13, 95, "#5f8a62", "#577f5a"), (9, 6, 60, "#4c7a48", "#446f41")):
        ph = rng.random() * 6
        for x in range(W):
            y = G0 - base - int(amp * (math.sin(x / per + ph) + .5 * math.sin(x / per * 2.3 + ph * 2)))
            d.line([x, y, x, G0], fill=hexc(col))
            d.line([x, y, x, y + 1], fill=hexc(dk))
    d.rectangle([0, G0, W, G1], fill=hexc("#5d8f43"))
    for y in range(G0, G1, 3):  # grass, coarser as it comes nearer
        for _ in range((60 + y - G0) // 2):
            x = rng.randrange(W)
            d.line([x, y, x + rng.randint(1, 4), y], fill=hexc(rng.choice(["#548439", "#689b4b", "#4f7d37", "#6fa352"])))
    for _ in range(180):  # flowers
        x, y = rng.randrange(W), rng.randint(G0 + 6, G1 - 3)
        d.point((x, y), fill=hexc(rng.choice(["#f0e08a", "#e8e8e0", "#d88a9a"])))
        d.point((x, y + 1), fill=hexc("#3f6a2c"))
    d.rectangle([0, G1, W, H], fill=hexc("#4a3526"))  # the earth, cut through
    d.rectangle([0, G1, W, G1 + 2], fill=hexc("#3f6a2c"))
    d.rectangle([0, G1 + 3, W, G1 + 6], fill=hexc("#5e4430"))
    for _ in range(2900):
        x, y = rng.randrange(W), rng.randint(G1 + 7, H - 1)
        d.line([x, y, x + rng.randint(1, 5), y], fill=hexc(rng.choice(["#433022", "#523b2a", "#3c2b1e"])))
    for _ in range(210):  # stones
        x, y, w = rng.randrange(W), rng.randint(G1 + 14, H - 8), rng.randint(4, 13)
        d.ellipse([x - 1, y - 1, x + w + 1, y + w * 2 // 3 + 1], fill=hexc("#2c1f16"))
        d.ellipse([x, y, x + w, y + w * 2 // 3], fill=hexc(rng.choice(["#6a625a", "#5c554f", "#77705f"])))
        d.line([x + 2, y + 1, x + w - 3, y + 1], fill=hexc("#8a8276"))


def _tree(d, rng, x, y, s, cols):
    d.ellipse([x - s, y - 3, x + s, y + 3], fill=hexc("#43702f"))
    d.rectangle([x - 4, y - s, x + 3, y], fill=hexc("#1c140e"))
    d.rectangle([x - 3, y - s, x + 2, y - 1], fill=hexc("#6a4a30"))
    d.line([x - 3, y - s, x - 3, y - 1], fill=hexc("#8a6442"))
    blobs = [(x + rng.randint(-s * 2 // 3, s * 2 // 3), y - s - rng.randint(0, s), rng.randint(s // 3, s * 3 // 5)) for _ in range(9)]
    for bx, by, r in blobs:
        d.ellipse([bx - r - 1, by - r - 1, bx + r + 1, by + r + 1], fill=hexc("#1f2c18"))
    for k, off in enumerate((0, 2, 5)):
        for bx, by, r in blobs:
            q = r - off
            if q > 1:
                d.ellipse([bx - q - k, by - q - k * 2, bx + q - k * 2, by + q - k * 3], fill=hexc(cols[k]))
    for _ in range(s * 4):
        bx, by, r = rng.choice(blobs)
        a, q = rng.random() * 6.3, rng.random() * r
        d.line([bx + math.cos(a) * q, by + math.sin(a) * q, bx + math.cos(a) * q + 1, by + math.sin(a) * q], fill=hexc(rng.choice(cols)))


def _fence(d, x0, x1):
    y = G1 - 22
    for r in (4, 11):
        d.rectangle([x0, y + r, x1, y + r + 2], fill=hexc("#7a5a3a"))
        d.line([x0, y + r + 3, x1, y + r + 3], fill=hexc("#2c2016"))
    for x in range(x0 + 6, x1 - 4, 14):
        d.rectangle([x - 1, y - 2, x + 4, y + 18], fill=hexc("#2c2016"))
        d.rectangle([x, y - 1, x + 3, y + 17], fill=hexc("#8e6a46"))
        d.line([x, y - 1, x, y + 17], fill=hexc("#a88258"))


def _shingles(img, rng, poly, col="#8a4636", dark="#4a221c", missing=0.0):
    mask = Image.new("L", (W, H))
    ImageDraw.Draw(mask).polygon(poly, fill=255)
    s = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(s)
    y0, y1 = min(p[1] for p in poly), max(p[1] for p in poly)
    for row, y in enumerate(range(y0, y1 + 1, 6)):
        for x in range(HX - 40 - 5 * (row % 2), HX + 640, 10):
            c = hexc("#2a1c14") if rng.random() < missing else shade(hexc(col), rng.uniform(.82, 1.12))
            d.rectangle([x, y, x + 9, y + 5], fill=c)
            d.line([x, y + 5, x + 9, y + 5], fill=hexc(dark))
            d.line([x + 9, y, x + 9, y + 5], fill=shade(hexc(dark), 1.2))
            d.line([x, y, x + 8, y], fill=shade(c, 1.15))
    img.paste(s, (0, 0), mask)
    ImageDraw.Draw(img).line(poly + [poly[0]], fill=hexc("#1c120c"), width=2)


def _timber(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=hexc("#1c120c"))
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=hexc("#5e4028"))
    d.line([x0 + 1, y0 + 1, x1 - 1, y0 + 1], fill=hexc("#80593a"))
    d.line([x0 + 1, y1 - 2, x1 - 1, y1 - 2], fill=hexc("#452e1c"))
    for x in range(x0 + 34, x1, 68):
        d.line([x, y0 + 2, x, y1 - 2], fill=hexc("#38251a"))
        d.point((x - 2, y0 + 3), fill=hexc("#aab0b8"))
        d.point((x + 2, y0 + 3), fill=hexc("#aab0b8"))


def outside(shack=False):
    rng = random.Random("home")
    o = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(o)
    _sky(d)
    for x, y, w in ((90, 60, 70), (250, 160, 100), (470, 250, 60), (400, 70, 60), (950, 60, 90), (1000, 270, 60), (1190, 130, 100), (1370, 220, 70), (1500, 70, 90), (1640, 190, 60)):
        _cloud(d, rng, x, y, w)
    _land(d, rng)
    green, gold = ("#2f5a30", "#41753a", "#5a9148"), ("#6e4a20", "#a06a28", "#c89238")
    for x, y, s, c in ((40, 12, 30, green), (108, 34, 36, green), (205, 6, 22, gold), (262, 20, 32, green), (400, 10, 26, green), (452, 36, 36, green),
                       (528, 8, 24, green), (1212, 10, 28, green), (1290, 32, 38, green), (1400, 12, 30, gold), (1455, 38, 36, green), (1590, 8, 26, green),
                       (1660, 30, 38, green), (1735, 14, 26, gold)):
        _tree(d, rng, x, G0 + y, s, c)
    left, wide = HX, 2 * SX + T
    if shack:
        for x, y, s, c in ((980, 8, 26, green), (1080, 26, 34, green)):
            _tree(d, rng, x, G0 + y, s, c)
    else:
        _fence(d, 0, HX - 4)
        _fence(d, HX + wide + 8, W)
    hall = HY + SY  # the Hall's ceiling
    if shack:
        _shingles(o, rng, [(left - 14, hall + 6), (left + 40, hall - 46), (left + 248, hall - 52), (left + 302, hall + 6)], "#6a5a4a", "#3a2e26", 0.12)
        _timber(d, left, hall, left + SX + T - 1, hall + SY + T - 1)
        return o
    d.rectangle([left + 48, HY - 54, left + 70, HY], fill=hexc("#1c120c"))  # the chimney
    d.rectangle([left + 49, HY - 53, left + 69, HY], fill=hexc("#7a7068"))
    for y in range(HY - 50, HY, 5):
        d.line([left + 49, y, left + 69, y], fill=hexc("#544c46"))
    d.rectangle([left + 46, HY - 56, left + 72, HY - 52], fill=hexc("#5c544e"))
    _shingles(o, rng, [(left - 14, HY + 6), (left + 50, HY - 48), (left + 238, HY - 48), (left + 302, HY + 6)])
    _shingles(o, rng, [(left + 284, hall - 58), (left + 420, hall - 58), (left + 584, hall + 6), (left + 284, hall + 6)])
    _timber(d, left, HY, left + SX + T - 1, hall + T - 1)
    _timber(d, left, hall, left + wide - 1, hall + SY + T - 1)
    _timber(d, left, hall + SY, left + SX + T - 1, hall + 2 * SY + T - 1)
    return o


def room_shade():
    """Over a room: darker at the ceiling and the side walls."""
    img = Image.new("RGBA", (RW, RH))
    px = img.load()
    for y in range(RH):
        for x in range(RW):
            side, top = min(x, RW - 1 - x), y
            a = 1 - (1 - .45 * max(0, 1 - side / 26)) * (1 - .4 * max(0, 1 - top / 22))
            px[x, y] = (8, 5, 3, round(a * 255))
    return img


def glow():
    """Fire light: drawn over the room round a hearth or the chandelier."""
    n = 156
    img = Image.new("RGBA", (n, n))
    px = img.load()
    for y in range(n):
        for x in range(n):
            r = math.hypot(x + .5 - n / 2, y + .5 - n / 2) / (n / 2)
            a = 0 if r >= 1 else (.26 - .32 * r if r < .5 else .1 * (1 - r) / .5)
            px[x, y] = (255, 150, 60, round(a * 255))
    return img


# The preview: item id, column, row (PlacedPiece), and "x" to flip it.
_SAMPLE = {
    "hall": [("window", 1, 1), ("ribbon_board", 4, 1), ("hill_painting", 11, 1), ("oak_door", 15, 5), ("stone_hearth", 7, 6), ("oak_bookshelf", 1, 6),
             ("red_rug", 7, 7), ("oak_chair", 10, 9), ("plain_table", 11, 9), ("oak_chair", 13, 9, "x"), ("potted_fern", 13, 6), ("wall_shelf", 14, 2),
             ("crate", 0, 12), ("wooden_stool", 5, 8), ("potted_fern", 16, 12)],
    "workshop": [("window", 3, 1), ("wall_shelf", 8, 2), ("grand_ribbon_board", 10, 1), ("plain_table", 7, 7), ("crate", 1, 7), ("crate", 2, 9),
                 ("oak_bookshelf", 13, 6), ("great_hearth", 3, 6), ("armour_stand", 11, 6), ("trapdoor", 14, 11), ("willow_chest", 9, 10)],
    "cellar": [("staircase", 1, 5), ("chandelier", 8, 0), ("crate", 5, 6), ("crate", 6, 6), ("ironwood_throne", 9, 7), ("golden_statue", 12, 7), ("red_rug", 8, 8)],
    "upstairs": [("four_poster_bed", 1, 7), ("grand_bookcase", 7, 6), ("elder_wardrobe", 12, 6), ("chandelier", 8, 0), ("red_rug", 5, 9), ("armchair", 10, 9)],
}


def furnish(img, rid, pieces):
    """Draws the pieces in a room as HomePanel does (sprite boxes: HomePanel.Box)."""
    from .construction import _WIDTH, _WALL
    ox, oy = room_xy(rid)

    def order(p):
        i = p[0]
        return (0, 0) if i == "red_rug" else (1, 0) if i == "trapdoor" else (2, 0) if i in _WALL or i in ("oak_door", "staircase") else (3, p[2])

    for p in sorted(pieces, key=order):
        i, col, row = p[:3]
        w = _WIDTH.get(i, 1)
        if i == "red_rug":
            img.alpha_composite(Image.open(os.path.join(ART, "Home", "piece_red_rug.png")), (ox + col * 16, oy + row * 16))
            continue
        size = max(2, w) * 16
        x = col * 16 + w * 8 - size // 2
        y = row * 16 if i in _WALL else WALL + 3 - size if i in ("oak_door", "staircase") else (row + 1) * 16 + (6 if i == "trapdoor" else -3) - size
        spr = Image.open(os.path.join(ART, "Home", "piece_%s.png" % i)).convert("RGBA").resize((size, size), Image.NEAREST)
        if len(p) > 3:
            spr = spr.transpose(Image.FLIP_LEFT_RIGHT)
        if row > 5 and i != "trapdoor":
            sh = Image.new("RGBA", (w * 16 - 2, 4), (0, 0, 0, 76))
            img.alpha_composite(sh, (ox + col * 16 + 1, oy + y + size - 3))
        img.alpha_composite(spr, (max(0, ox + x), oy + y))
        if "hearth" in i or i == "chandelier":
            g = glow()
            box = (ox + x + size // 2 - 78, oy + y + int(size * (.4 if i == "chandelier" else .75)) - 78)
            lit = Image.new("RGBA", img.size)
            lit.paste(g, box)
            keep = Image.new("L", img.size)
            ImageDraw.Draw(keep).rectangle([ox, oy, ox + RW - 1, oy + RH - 1], fill=255)
            img.alpha_composite(Image.composite(lit, Image.new("RGBA", img.size), keep))
    img.alpha_composite(Image.open(os.path.join(ART, "Home", "room_shade.png")), (ox, oy))


def build(dest):
    """Art/Home: outside.png, outside_shack.png, room_shade.png, glow.png; and out/home.png (needs the item sprites)."""
    out = outside()
    out.convert("RGB").save(os.path.join(dest, "outside.png"), optimize=True)
    old = outside(shack=True)
    old.convert("RGB").save(os.path.join(dest, "outside_shack.png"), optimize=True)
    room_shade().save(os.path.join(dest, "room_shade.png"))
    glow().save(os.path.join(dest, "glow.png"))
    decor = {"workshop": ("oak_panels", "flagstone"), "upstairs": ("red_damask", "parquet")}
    for rid, pieces in _SAMPLE.items():
        out.alpha_composite(Image.open(os.path.join(dest, "room_%s.png" % rid)).convert("RGBA"), room_xy(rid))
        if rid in decor:
            x, y = room_xy(rid)
            out.alpha_composite(Image.open(os.path.join(dest, "decor_wall_%s.png" % decor[rid][0])), (x, y))
            out.alpha_composite(Image.open(os.path.join(dest, "decor_floor_%s.png" % decor[rid][1])), (x, y + WALL))
        furnish(out, rid, pieces)
    old.alpha_composite(Image.open(os.path.join(dest, "room_shack_0.png")), room_xy("hall"))
    old.alpha_composite(Image.open(os.path.join(dest, "room_shade.png")), room_xy("hall"))
    # Every shack stage, wallpaper and floor, small, under the house.
    tiles = [Image.open(os.path.join(dest, "room_shack_%d.png" % k)).convert("RGBA") for k in range(4)]
    walls = sorted(f for f in os.listdir(dest) if f.startswith("decor_wall_"))
    floors = sorted(f for f in os.listdir(dest) if f.startswith("decor_floor_"))
    for i, w in enumerate(walls):
        t = Image.new("RGBA", (RW, RH))
        t.paste(Image.open(os.path.join(dest, w)), (0, 0))
        t.paste(Image.open(os.path.join(dest, floors[i % len(floors)])), (0, WALL))
        tiles.append(t)
    rows = (len(tiles) + 3) // 4
    sheet = Image.new("RGBA", (W, H * 2 + rows * (RH + 12) + 12), hexc("#12100e"))
    sheet.paste(out, (0, 0))
    sheet.paste(old, (0, H))
    for i, t in enumerate(tiles):
        sheet.paste(t, (12 + i % 4 * (RW + 24), 2 * H + 12 + i // 4 * (RH + 12)))
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "home.png")
    sheet.save(path)
    print(path)
