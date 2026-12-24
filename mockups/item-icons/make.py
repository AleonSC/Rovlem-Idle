"""The sheets the owner looks at: python3 make.py. Before (the icon the group replaces) over after; and the new ones at a bank slot's size."""
import io
import os
import subprocess

from PIL import Image, ImageDraw

import fabrics
import new_sets
from art.core import font

HERE = os.path.dirname(os.path.abspath(__file__))
BEFORE = "3ed71346c"  # the last commit with these sets' first icons
BACK, CARD, INK, GOLD = "#15110f", "#231d1a", "#cbbfae", "#ecc468"
S = 3
NEW = dict(new_sets.ICONS)


def old(k):
    png = subprocess.check_output(["git", "-C", HERE, "show", "%s:Assets/Resources/Art/Items/%s.png" % (BEFORE, k)])
    return Image.open(io.BytesIO(png)).convert("RGBA")


ROBES = "linen cotton shroud wool spidersilk harpy mothsilk wispweave phoenix".split()
SHEETS = {
    "9-new-leather-and-robes": ("The new leather, robes and hides", [[t + "_" + p for t in ROBES] for p in ("hat", "robe_top", "robe_bottom")]
                                + [["%s_%s" % (t, p) for t in ("snakeskin", "pigskin", "shadowhide") for p in ("coif", "body", "chaps")], ["hide_" + h for h in "snake pig shadow fox".split()]]),
}


def sheet(name, title, lines):
    n, cell, gap = max(map(len, lines)), 32 * S + 8, 18
    left = 74
    im = Image.new("RGBA", (left + n * cell + 10, 50 + len(lines) * (2 * cell + gap)), BACK)
    d = ImageDraw.Draw(im)
    d.text((12, 12), title, font=font(20, True), fill=GOLD)
    for j, ks in enumerate(lines):
        y = 46 + j * (2 * cell + gap)
        d.rectangle([left - 4, y + cell - 2, im.width - 8, y + 2 * cell], fill=CARD)
        d.text((12, y + cell // 2 - 8), "Now", font=font(16, True), fill=INK)
        d.text((12, y + cell + cell // 2 - 8), "New", font=font(16, True), fill=GOLD)
        for i, k in enumerate(ks):
            for q, a in enumerate((old(k), NEW[k].picture())):
                im.alpha_composite(a.resize((32 * S, 32 * S), 0), (left + i * cell + 2, y + q * cell + 2))
    im.convert("RGB").save(os.path.join(HERE, name + ".png"))


def small(name, icons, s=2, n=15):
    """As in a bank slot."""
    c = 32 * s + 8
    im = Image.new("RGBA", (n * c + 8, -(-len(icons) // n) * c + 8), BACK)
    d = ImageDraw.Draw(im)
    for i, icon in enumerate(icons.values()):
        x, y = 8 + i % n * c, 8 + i // n * c
        d.rectangle([x - 1, y - 1, x + 32 * s, y + 32 * s], fill=CARD, outline="#4a3d2c")
        im.alpha_composite(icon.picture().resize((32 * s, 32 * s), 0), (x, y))
    im.convert("RGB").save(os.path.join(HERE, name + ".png"))


NAMES = "Linen|Cloth|Shroud|Wool Cloth|Spider Silk|Harpy Feather|Mothsilk|Wispweave|Phoenix Plume|Astral Silk".split("|")


def fabric_sheet(name):
    """What the game has, and the two ways to draw it, large; then both at a bank slot's size."""
    s, left, top = 4, 108, 44
    cell = 32 * s + 6
    im = Image.new("RGBA", (left + 10 * cell + 8, top + 3 * (cell + 8) + 22 + 2 * 78), BACK)
    d = ImageDraw.Draw(im)
    d.text((12, 10), "The fabrics, two ways", font=font(20, True), fill=GOLD)
    rows = (("Now", INK, old), ("A: bolt", GOLD, lambda k: fabrics.SETS["A"][k].picture()), ("B: folded", GOLD, lambda k: fabrics.SETS["B"][k].picture()))
    for j, (label, col, pic) in enumerate(rows):
        y = top + j * (cell + 8)
        if j:
            d.rectangle([left - 4, y - 2, im.width - 6, y + cell - 2], fill=CARD)
        d.text((12, y + cell // 2 - 12), label, font=font(16, True), fill=col)
        for i, k in enumerate(fabrics.ORDER):
            im.alpha_composite(pic(k).resize((32 * s, 32 * s), 0), (left + i * cell, y))
    y = top + 3 * (cell + 8) - 4
    for i, n in enumerate(NAMES):
        d.text((left + i * cell + 32 * s // 2, y + 8), n, font=font(13), fill=INK, anchor="mm")
    for j, way in enumerate("AB"):
        y = top + 3 * (cell + 8) + 22 + j * 78
        d.text((12, y + 24), way + ", small", font=font(16, True), fill=GOLD)
        for i, k in enumerate(fabrics.ORDER):
            x = left + i * 74
            d.rectangle([x - 1, y - 1, x + 64, y + 64], fill=CARD, outline="#4a3d2c")
            im.alpha_composite(fabrics.SETS[way][k].picture().resize((64, 64), 0), (x, y))
    im.convert("RGB").save(os.path.join(HERE, name + ".png"))


if __name__ == "__main__":
    shown = [k for _, lines in SHEETS.values() for ks in lines for k in ks]
    assert sorted(shown) == sorted(NEW), set(shown) ^ set(NEW)
    for k, v in SHEETS.items():
        sheet(k, *v)
    small("11-small", NEW, n=13)
    fabric_sheet("10-fabrics")
