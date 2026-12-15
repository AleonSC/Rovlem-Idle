"""Gear slot art (Widgets/GearDoll): a faded silhouette per slot type shown in an empty slot, and the slot's fill.

slot_<slot>.png: 32x32, white with grey shading (USS tints and fades it). Most are the outline of an item sprite of
that slot (so they follow the item art); boots and the pouch (pockets) have no item yet, so they are drawn here.
slot_fill.png: 1x32 vertical ramp, white at the top to grey at the bottom (USS tints it: a slight gradient).
"""
import os
from PIL import Image

from .core import ART

# Slot -> the item sprite whose outline marks it (Art/Items/<id>.png, written before ui_assets runs).
FROM_ITEMS = {
    "head": "iron_helmet", "cape": "midnight_cloak", "amulet": "iron_amulet", "ammo": "arrow_iron",
    "weapon": "iron_sword", "body": "iron_platebody", "shield": "iron_shield", "legs": "iron_platelegs",
    "gloves": "eelskin_gloves", "ring": "gold_ring",
}

# Drawn slots: W light, G mid, D dark (all greys: USS tints them).
BOOTS = [
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
    "......WWWWWW......WWWWWW........",
    "......GGGGGG......GGGGGG........",
    "......WWWWWW......WWWWWW........",
    "......WWWWWG......WWWWWG........",
    "......WWWWWG......WWWWWG........",
    "......WWWWWG......WWWWWG........",
    "......WWWWWG......WWWWWG........",
    "......WWWWWG......WWWWWG........",
    "......WWWWWG......WWWWWG........",
    "......WWWWWG......WWWWWG........",
    "......WWWWWG......WWWWWG........",
    "......WWWWWGWW....WWWWWGWW......",
    "......WWWWWWWWW...WWWWWWWWW.....",
    "......WWWWWWWWWW..WWWWWWWWWW....",
    "......WWWWWWWWWW..WWWWWWWWWW....",
    "......DDDDDDDDDD..DDDDDDDDDD....",
]
POUCH = [
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
    "................................",
    "..............WWWW..............",
    ".............WGGGGW.............",
    "............DDDDDDDD............",
    "...........WWWWWWWWWW...........",
    ".........WWWWWWWWWWWWWW.........",
    "........WWWWWWWWWWWWWWWW........",
    ".......WWWWWWWWWWWWWWWWWG.......",
    ".......WWWWWWGGGGWWWWWWWG.......",
    "......WWWWWWWGWWGWWWWWWWWG......",
    "......WWWWWWWWGGWWWWWWWWWG......",
    "......WWWWWWWWWWWWWWWWWWWG......",
    "......WWWWWWWWWWWWWWWWWWWG......",
    "......WWWWWWWWWWWWWWWWWWGG......",
    ".......WWWWWWWWWWWWWWWWGG.......",
    "........GWWWWWWWWWWWWWGG........",
    ".........DDDDDDDDDDDDDD.........",
]
SHADES = {"W": 255, "G": 200, "D": 150}


def _silhouette(src):
    """The item's shape in greys: its own light and shade kept, its colour dropped."""
    src = src.convert("RGBA")
    out = Image.new("RGBA", src.size, (0, 0, 0, 0))
    for y in range(src.height):
        for x in range(src.width):
            r, g, b, a = src.getpixel((x, y))
            if a:
                v = int(150 + 105 * (0.3 * r + 0.59 * g + 0.11 * b) / 255)
                out.putpixel((x, y), (v, v, v, a))
    return out


def _drawn(rows):
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in SHADES:
                v = SHADES[ch]
                img.putpixel((x, y + 2), (v, v, v, 255))  # rows start 6 blank: art sits rows 8-23
    return img


def gear_slots(d):
    for slot, item in FROM_ITEMS.items():
        _silhouette(Image.open(os.path.join(ART, "Items", item + ".png"))).save(os.path.join(d, "slot_" + slot + ".png"))
    _drawn(BOOTS).save(os.path.join(d, "slot_boots.png"))
    _drawn(POUCH).save(os.path.join(d, "slot_pocket.png"))
    fill = Image.new("RGBA", (1, 32))
    for y in range(32):
        v = int(255 - 90 * y / 31)
        fill.putpixel((0, y), (v, v, v, 255))
    fill.save(os.path.join(d, "slot_fill.png"))
