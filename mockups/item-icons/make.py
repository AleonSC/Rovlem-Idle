"""The sheets the owner looks at: python3 make.py. Before (the icon the group replaces) over after; and the new ones at a bank slot's size."""
import io
import os
import subprocess

from PIL import Image, ImageDraw

import materials
from art.core import font

HERE = os.path.dirname(os.path.abspath(__file__))
BEFORE = "063d0f6a8"  # the last commit with the old icons of every group from 2 on
BACK, CARD, INK, GOLD = "#15110f", "#231d1a", "#cbbfae", "#ecc468"
METALS = "copper bronze iron steel silver gold titanium duskite starsteel starforged aurorite astralite".split()
WOODS = "normal oak willow maple yew ironwood elderwood".split()
S = 3
NEW = dict(materials.ICONS)


def old(k):
    png = subprocess.check_output(["git", "-C", HERE, "show", "%s:Assets/Resources/Art/Items/%s.png" % (BEFORE, k)])
    return Image.open(io.BytesIO(png)).convert("RGBA")


SHEETS = {
    "6-wood-ore-bars": ("Logs, planks, ores and bars", [
        ["log_" + w for w in WOODS] + "bark_basic bark_birch bark_silver bark_inscription parchment".split(),
        ["plank" if w == "normal" else "plank_" + w for w in WOODS] + ["nails_" + m for m in ("copper", "bronze", "iron", "steel")],
        ["ore_" + m for m in "copper tin iron silver gold titanium duskite starsteel skyshard aurorite astralite".split()] + ["coal"],
        ["bar_" + m for m in METALS]]),
    "7-hides-gems-rest": ("Hides, gems, cloth and Hunter's finds", [
        ["hide_" + h for h in "leather tanned hard bog troll scale wyvern frost drake rift".split()] + ["fur"],
        "horn fang musk crowned_antler dire_pelt great_claw ghost_pelt sabre_tooth moonlit_antler feather bones".split(),
        "amethyst sapphire emerald ruby diamond cotton thread cloth flax bowstring coins".split(),
        "clay sand brick molten_glass window_pane ash bird_nest flat_pebble firmament_chip".split()]),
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


if __name__ == "__main__":
    shown = [k for _, lines in SHEETS.values() for ks in lines for k in ks]
    assert sorted(shown) == sorted(NEW), set(shown) ^ set(NEW)
    for k, v in SHEETS.items():
        sheet(k, *v)
    small("8-small", NEW)
