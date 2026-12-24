"""The sheets the owner looks at: python3 make.py. Before (the icon the group replaces) over after; and the new ones at a bank slot's size."""
import io
import os
import subprocess

from PIL import Image, ImageDraw

import gamekit  # noqa: F401
from art.core import font
import farm
import food

HERE = os.path.dirname(os.path.abspath(__file__))
BEFORE = "6a795a7eb"  # the last commit with this group's first icons
BACK, CARD, INK, GOLD = "#15110f", "#231d1a", "#cbbfae", "#ecc468"
S = 3


def old(k):
    png = subprocess.check_output(["git", "-C", HERE, "show", "%s:Assets/Resources/Art/Items/%s.png" % (BEFORE, k)])
    return Image.open(io.BytesIO(png)).convert("RGBA")


W = lambda s: s.split()
FISH = "shrimp perch trout mackerel salmon pike sea_bass catfish sturgeon glimmerfin moonray anglerfish"
HERBS = "mint sage thyme lavender moonleaf"
CROPS = "potato onion cabbage wheat pumpkin moonmelon emberpepper starwheat"
SHEETS = {
    "12-fish-and-meat": ("Fish and meat", [["raw_" + k for k in W(FISH)], W(FISH), ["raw_" + k for k in W("chicken duck rabbit goat mutton pork beef yak bison")],
                                           W("roast_chicken roast_duck rabbit_stew goat_curry mutton_chop pork_roast beef_steak yak_stew bison_roast")]),
    "13-dishes-and-drinks": ("Dishes, rations and drinks", [W("bread baked_potato vegetable_soup omelette pumpkin_pie custard cheese fish_pie truffle_pie ember_stew fish_stew"),
                                                            W("starbread glazed_moonray starfeast burnt_food cooking_dish hardtack trail_biscuit trail_ration field_ration soldiers_ration"),
                                                            W("nettle_tea berry_tea sunfruit_tea mint_tea sage_tea thyme_tea lavender_tea mushroom_brew glowcap_brew starbloom_tonic moonleaf_tonic")]),
    "14-farm": ("Farm goods", [W(CROPS + " apple pear plum cherry starfruit"), W("wild_berries mushroom sunfruit glowcap starbloom weeds " + HERBS),
                               W("egg wool milk truffle golden_fleece honeycomb compost") + [k + "_sapling" for k in W("apple pear plum cherry starfruit")],
                               [k + "_seed" for k in W(CROPS + " " + HERBS)]]),
}


NEW = dict(food.ICONS, **farm.ICONS)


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
    small("15-small", NEW, n=13)
