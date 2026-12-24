"""The sheets the owner looks at: python3 make.py. Before (the icon the group replaces) over after; and the new ones at a bank slot's size."""
import io
import os
import subprocess

from PIL import Image, ImageDraw

import gamekit  # noqa: F401
from art.core import font
from art.item_icons import animals, furniture, places, ribbons

HERE = os.path.dirname(os.path.abspath(__file__))
BEFORE = "9b72322db"  # the last commit with this group's first icons
BACK, CARD, INK, GOLD = "#15110f", "#231d1a", "#cbbfae", "#ecc468"
S = 3


def old(k):
    png = subprocess.check_output(["git", "-C", HERE, "show", "%s:Assets/Resources/Art/Items/%s.png" % (BEFORE, k)])
    return Image.open(io.BytesIO(png)).convert("RGBA")


W = lambda s: s.split()
SHEETS = {
    "22-farm-animals": ("Farm animals, common and rare", [
        W("hen duck rabbit goat sheep pig cow yak bison"), W("golden_hen jade_duck moon_rabbit silver_goat golden_ram rose_pig starry_cow frost_yak white_bison")]),
    "23-furniture": ("Furniture", [
        W("wooden_stool crate wall_shelf plain_table oak_chair oak_bookshelf oak_door stone_hearth red_rug"),
        W("ribbon_board window potted_fern trapdoor hill_painting willow_chest armchair four_poster_bed staircase"),
        W("grand_bookcase grand_ribbon_board chandelier armour_stand great_hearth ironwood_throne elder_wardrobe golden_statue")]),
    "24-workplaces-boats-maps": ("Workplaces, boats and maps", [
        W("logging_camp mine_cart foragers_basket hunting_blind wheelbarrow hay_rack bellows iron_stove"),
        W("tool_chest scribes_desk fletchers_bench carpenters_bench apothecary_table arcane_lectern altar"),
        W("raft rowboat skiff ship treasure_map sea_chart scouting_report")]),
    "25-ribbons": ("Prize ribbons", [["ribbon_" + k for k in W(q)] for q in (
        "chicken goblin bandit skeleton troll wyvern stone_golem wraith frost_giant",
        "field_cow wild_ox barrow_viper snow_wolf giant_spider harpy gem_moth will_o_wisp phoenix",
        "elder_drake rift_stalker astral_titan cave_hound troll_digger old_mossback straw_dummy wooden_dummy armoured_dummy")]),
}


NEW = dict(animals.ICONS, **furniture.ICONS, **places.ICONS, **ribbons.ICONS)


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
    small("26-small", NEW, n=16)
