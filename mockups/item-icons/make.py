"""The sheets the owner looks at: python3 make.py. Before (the icon the group replaces) over after; and the new ones at a bank slot's size."""
import io
import os
import subprocess

from PIL import Image, ImageDraw

import gamekit  # noqa: F401
from art.core import font
from art.item_icons import magic, potions

HERE = os.path.dirname(os.path.abspath(__file__))
BEFORE = "6a795a7eb"  # the last commit with this group's first icons
BACK, CARD, INK, GOLD = "#15110f", "#231d1a", "#cbbfae", "#ecc468"
S = 3


def old(k):
    png = subprocess.check_output(["git", "-C", HERE, "show", "%s:Assets/Resources/Art/Items/%s.png" % (BEFORE, k)])
    return Image.open(io.BytesIO(png)).convert("RGBA")


W = lambda s: s.split()
SHEETS = {
    "16-potions-and-incense": ("Potions, philters and incense", [
        W("nettle_draught berry_brawn barkskin_tonic mint_mending mushroom_might lavender_focus glowcap_fury starbloom_elixir"),
        W("ashen_draught sage_focus thyme_haste moonleaf_fortune sunfruit_vigor starfruit_swiftness vial"),
        [k + "_philter" for k in W("storm mist mirror midas void star")], ["incense_" + k for k in W("ash sage thyme lavender moonleaf glowcap starbloom")]]),
    "17-glyphs-and-relics": ("Glyphs, relics and wish orbs", [
        ["glyph_" + k for k in W("air water earth fire dust mud storm")], ["glyph_" + k for k in W("smoke steam magma void soul training")],
        ["relic_" + k for k in W("sun_disc gilded_coin drowned_crown anvil_heart loaded_die red_standard widow_veil")], ["wish_orb_%d" % n for n in range(1, 8)]]),
}


NEW = dict(potions.ICONS, **magic.ICONS)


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
    small("18-small", NEW, n=11)
