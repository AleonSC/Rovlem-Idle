"""The sheets the owner looks at: python3 make.py. Before (the icon the group replaces) over after; and the new ones at a bank slot's size."""
import io
import os
import subprocess

from PIL import Image, ImageDraw

import gamekit  # noqa: F401
from art.core import font
from art.item_icons import finds, jewels

HERE = os.path.dirname(os.path.abspath(__file__))
BEFORE = "6a795a7eb"  # the last commit with this group's first icons
BACK, CARD, INK, GOLD = "#15110f", "#231d1a", "#cbbfae", "#ecc468"
S = 3


def old(k):
    png = subprocess.check_output(["git", "-C", HERE, "show", "%s:Assets/Resources/Art/Items/%s.png" % (BEFORE, k)])
    return Image.open(io.BytesIO(png)).convert("RGBA")


W = lambda s: s.split()
CUTS = W("amethyst sapphire emerald ruby diamond")
TOTEMS = W("totem_normal totem_oak totem_willow totem_maple totem_yew totem_ironwood totem_elderwood")
SHEETS = {
    "19-jewellery": ("Rings, bands, amulets and pendants", [
        [k + "_ring" for k in CUTS] + W("gold_ring rift_ring smoke_ring forged_seal"), ["%s_%s_band" % (m, g) for m in ("silver", "gold") for g in CUTS],
        [k + "_amulet" for k in W("bronze iron steel duskite starsteel aurorite")] + W("titan_heart hushstone slayers_charm grubbs_tooth"),
        ["%s_%s_pendant" % (m, g) for m in ("silver", "gold") for g in CUTS]]),
    "20-totems-and-finds": ("Totems, lockpicks and Thieving's finds", [
        TOTEMS, ["bone_" + k for k in TOTEMS], W("lockpick_copper lockpicks lockpick_iron lockpick_steel lockpick_duskite lockpick_starsteel crowbar"),
        W("decoy_purse shadow_key smoke_pellets mossback_tusk")]),
}


NEW = dict(jewels.ICONS, **finds.ICONS)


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


if __name__ == "__main__":
    for k, v in SHEETS.items():
        sheet(k, *v)
    small("21-small", NEW, n=13)
