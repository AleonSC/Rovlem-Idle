"""python3 make.py: the three pictures beside it. Each tier without and with its gloves and boots, and the set's five icons."""
import os

from PIL import Image, ImageDraw

import figures as F
import icons
from art.core import font

ITEMS = os.path.join(F.HERE, "..", "..", "Assets", "Resources", "Art", "Items")
BACK, CARD, SLOT, LINE, GOLD, TEXT, DIM = "#1c181f", "#29242e", "#1f1b23", "#3b3442", "#d6a83c", "#f1e8d6", "#a79d90"
SHEETS = {
    "1-plate": ("Plate", ("Helmet", "Platebody", "Platelegs", "Gauntlets", "Boots"), (("copper", "Copper", 1), ("titanium", "Titanium", 40), ("astralite", "Astralite", 90))),
    "2-leather": ("Leather", ("Coif", "Body", "Chaps", "Gloves", "Boots"), (("leather", "Leather", 1), ("crocskin", "Crocskin", 40), ("rifthide", "Rifthide", 90))),
    "3-robes": ("Robes", ("Hat", "Robe Top", "Robe Bottom", "Gloves", "Boots"), (("linen", "Linen", 1), ("lotus", "Lotus", 40), ("astral", "Astral", 90))),
}
K, Q, G = 7, 4, 16                # a figure's and an icon's pixel; the gap
FW, FH, IW = 40 * K, 48 * K, 32 * Q + 16
W, ROW = G * 9 + FW * 2 + IW * 3, FH + 96


def icon(t, i):
    if i > 2:
        return icons.ICONS["%s_%s" % (t, ("gloves", "boots")[i - 3])].picture()
    legs, body, head = F.PARTS[F.KIND[t]]
    return Image.open(os.path.join(ITEMS, "%s_%s.png" % (t, (head, body, legs)[i]))).convert("RGBA")


def big(im, k):
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def sheet(name, title, words, tiers):
    out = Image.new("RGB", (W, 70 + len(tiers) * (ROW + G)), BACK)
    d = ImageDraw.Draw(out)
    d.text((G, 36), title, font=font(30, True), fill=GOLD, anchor="lm")
    for r, (t, label, wear) in enumerate(tiers):
        y = 70 + r * (ROW + G)
        d.rectangle([G, y, W - G, y + ROW], fill=CARD, outline=LINE, width=2)
        d.text((G * 2, y + 28), label, font=font(24, True), fill=TEXT, anchor="lm")
        d.text((G * 2 + d.textlength(label + "  ", font=font(24, True)), y + 29), "worn at %d" % wear, font=font(18), fill=DIM, anchor="lm")
        for j, line in enumerate(("Three pieces", "With gloves and boots")):
            x = G * 2 + j * (FW + G)
            f = big(F.figure(t, j).crop((2, 0, 42, 48)), K)
            out.paste(f, (x, y + 40), f)
            d.text((x + FW // 2, y + ROW - 26), line, font=font(18, j), fill=GOLD if j else DIM, anchor="mm")
        x0 = G * 5 + FW * 2
        for i, word in enumerate(words):
            row, col = (0, i) if i < 3 else (1, i - 3)
            x, v = x0 + col * (IW + G), y + 30 + row * (IW + 46)
            d.rectangle([x, v, x + IW - 1, v + IW - 1], fill=SLOT, outline=GOLD if i > 2 else LINE, width=3 if i > 2 else 2)
            im = big(icon(t, i), Q)
            out.paste(im, (x + 8, v + 8), im)
            d.text((x + IW // 2, v + IW + 16), word, font=font(17, i > 2), fill=GOLD if i > 2 else DIM, anchor="mm")
        x, v = x0 + 2 * (IW + G), y + 30 + IW + 46  # the five at a bank slot's size
        for i in range(5):
            im = big(icon(t, i), 1)
            out.paste(im, (x + 8 + i % 3 * 44, v + 26 + i // 3 * 48), im)
        d.text((x + IW // 2, v + IW + 16), "Small", font=font(17), fill=DIM, anchor="mm")
    out.save(os.path.join(F.HERE, name + ".png"))


if __name__ == "__main__":
    for k, v in SHEETS.items():
        sheet(k, *v)
