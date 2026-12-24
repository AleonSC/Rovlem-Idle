"""The sheets the owner looks at: python3 make.py. Before (the game's icon) over after, with the name; and the new ones as small as the game shows them."""
import os

from PIL import Image, ImageDraw

import all as gear
from art.core import ART, font

HERE = os.path.dirname(os.path.abspath(__file__))
BACK, CARD, INK, GOLD = "#15110f", "#231d1a", "#cbbfae", "#ecc468"
METALS = "copper bronze iron steel titanium duskite starsteel starforged aurorite astralite".split()
HIDES = "leather studded hardleather bogleather trollhide scaleleather wyvernhide frostfur drakehide rifthide".split()
CLOTHS = "apprentice initiate adept scholar mystic sage arcane archmage void astral".split()
WOODS = "normal oak willow maple yew ironwood elderwood astral horn titanhorn starhorn".split()
S = 3


def now(k):
    return Image.open(os.path.join(ART, "Items", k + ".png")).convert("RGBA")


def rows(tiers, parts):
    return [[t + "_" + p for t in tiers] for p in parts]


SHEETS = {
    "1-plate": ("Plate and swords: copper to astralite", rows(METALS, ("sword", "shield", "helmet", "platebody", "platelegs"))),
    "2-leather-and-robes": ("Leather and robes, first tier to last", rows(HIDES, ("coif", "body", "chaps")) + rows(CLOTHS, ("hat", "robe_top", "robe_bottom"))),
    "3-bows-staves-arrows": ("Bows, staves and arrows", [["bow_" + w for w in WOODS], ["staff_" + w for w in WOODS],
                             ["arrow_" + a for a in "wooden bronze iron steel duskite starsteel ironwood elderwood barbed_yew barbed_ironwood barbed_elderwood".split()]]),
    "4-rare-and-stealth": ("Rare drops, Hunter's gear, stealth and training gear", [
        "troll_club wraith_blade drakefang reapers_scythe wyvern_shield starward_aegis lamplighter_lantern bone_helmet golem_helm frostplate".split(),
        "bearhide_helmet bearhide_coat bearhide_leggings wolfpelt_coif wolfpelt_body wolfpelt_chaps staghorn_hat staghorn_robe_top staghorn_robe_bottom foxtail_cape".split(),
        "golden_mantle whitestag_cloak harefoot_boots crocskin_boots frostpaw_boots boartusk_gloves ramhorn_gloves sabreclaw_gloves midnight_cloak masquerade_mask".split(),
        "burlap_hood shadowweave_vest padded_breeches felt_slippers eelskin_gloves cutpurse_knife shuttered_lantern crude_bow crude_staff slingshot".split(),
        "wooden_sword training_sword training_helmet training_platebody training_platelegs training_coif training_body training_chaps training_hat simple_wand".split()]),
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
            for q, a in enumerate((now(k), gear.ICONS[k].picture())):
                im.alpha_composite(a.resize((32 * S, 32 * S), 0), (left + i * cell + 2, y + q * cell + 2))
    im.convert("RGB").save(os.path.join(HERE, name + ".png"))


def small():
    """At the bank's sizes (32 and 64 px), as in a slot."""
    ks = [k for k in gear.ICONS if not k.startswith(("unstrung_", "blank_"))]
    for name, s, n in (("5-small", 2, 20),):
        c = 32 * s + 8
        im = Image.new("RGBA", (n * c + 8, -(-len(ks) // n) * c + 8), BACK)
        d = ImageDraw.Draw(im)
        for i, k in enumerate(ks):
            x, y = 8 + i % n * c, 8 + i // n * c
            d.rectangle([x - 1, y - 1, x + 32 * s, y + 32 * s], fill=CARD, outline="#4a3d2c")
            im.alpha_composite(gear.ICONS[k].picture().resize((32 * s, 32 * s), 0), (x, y))
        im.convert("RGB").save(os.path.join(HERE, name + ".png"))


if __name__ == "__main__":
    for k, v in SHEETS.items():
        sheet(k, *v)
    small()
