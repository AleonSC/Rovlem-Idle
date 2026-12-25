"""python3 sheet.py: the pictures beside it. Every tier's bow and staff, in your hand and in the bag, with the game's own renderer."""
import os

from PIL import Image, ImageDraw

import new_weapons as N
from art.core import font
from art.worn import looks as L
from art.worn.pixels import palette

ITEMS = os.path.join(N.HERE, "..", "..", "Assets", "Resources", "Art", "Items")
BACK, CARD, SLOT, LINE, GOLD, TEXT, DIM = "#1c181f", "#29242e", "#1f1b23", "#3b3442", "#d6a83c", "#f1e8d6", "#a79d90"
TIERS = [("normal", "Wooden", "leather", "linen"), ("oak", "Oak", "hardleather", "cotton"), ("willow", "Willow", "snakeskin", "wool"),
         ("hickory", "Hickory", "pigskin", "thistledown"), ("maple", "Maple", "crocskin", "lotus"), ("mahogany", "Mahogany", "frostfur", "seasilk"),
         ("yew", "Yew", "stonehide", "mothsilk"), ("ebony", "Ebony", "shadowhide", "nightbloom"), ("ironwood", "Ironwood", "mammoth", "emberweave"),
         ("elderwood", "Elderwood", "rifthide", "astral")]


def look(kind, wood):
    """The weapon's look: the game's, or a new wood's."""
    if wood not in N.WOOD:
        return L.LOOKS[("bow_" if kind == "ranged" else "staff_") + wood]
    col, stone = N.WOOD[wood]
    if kind == "ranged":
        rows, at, own = N.BOW[wood]
        return L.Look("ranged", rows, palette(col, own), at, string=N.STRING.get(wood, "#e8e0c8"))
    rows, own = N.STAFF[wood]
    return L._staff_look(col, stone, rows, own)


def figure(kind, wood, armour):
    legs, body, head, gloves, boots = (("_chaps", "_body", "_coif") if kind == "ranged" else ("_robe_bottom", "_robe_top", "_hat")) + ("_gloves", "_boots")
    im = L.ground()
    for p in (legs, boots, body, head):
        im.alpha_composite(L._worn(L.LOOKS[armour + p], 0))
    im.alpha_composite(L.HELD[kind](look(kind, wood), 0, 0))
    im.alpha_composite(L.hands(kind, 0, 0, L.GLOVES[armour + gloves]))
    return im


def picture(kind, wood):
    name = ("bow_" if kind == "ranged" else "staff_") + wood
    return N.icon(name) if wood in N.WOOD else Image.open(os.path.join(ITEMS, name + ".png")).convert("RGBA")


def big(im, k):
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def sheet(name, kind, k=5, q=4, w=270, h=440, gap=12):
    out = Image.new("RGB", (5 * w + 6 * gap, 2 * h + 3 * gap), BACK)
    d = ImageDraw.Draw(out)
    for i, (wood, label, leather, robe) in enumerate(TIERS):
        x, y, new = gap + i % 5 * (w + gap), gap + i // 5 * (h + gap), wood in N.WOOD
        d.rectangle([x, y, x + w - 1, y + h - 1], fill=CARD, outline=GOLD if new else LINE, width=4 if new else 2)
        f = big(figure(kind, wood, leather if kind == "ranged" else robe), k)
        out.paste(f, (x + w // 2 - 24 * k, y + 4), f)
        s = 32 * q + 8
        d.rectangle([x + 40, y + 246, x + 40 + s, y + 246 + s], fill=SLOT, outline=LINE, width=2)
        im = picture(kind, wood)
        out.paste(big(im, q), (x + 44, y + 250), big(im, q))
        out.paste(im, (x + 200, y + 298), im)
        d.text((x + w / 2, y + h - 38), label, font=font(24, True), fill=TEXT, anchor="mm")
        d.text((x + w / 2, y + h - 14), "worn at %d" % max(1, i * 10) + (" · new" if new else ""), font=font(15), fill=GOLD if new else DIM, anchor="mm")
    out.save(os.path.join(N.HERE, name))


if __name__ == "__main__":
    sheet("1-bows.png", "ranged")
    sheet("2-staves.png", "magic")
