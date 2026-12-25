"""python3 sheet.py: the pictures beside it, with the game's own renderer (Tools/ArtGen)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "ArtGen"))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

from art.core import hexc  # noqa: E402
from art.worn import looks as L  # noqa: E402
from art.worn.pixels import SKIN, mix, palette  # noqa: E402
import new_sets as N  # noqa: E402

PIECES = {"leather": ("_chaps", "_body", "_coif"), "robe": ("_robe_bottom", "_robe_top", "_hat")}


def new_looks(t):
    style, _, base, trim, own, hair = N.SETS[t]
    tr = hexc(trim)
    p = palette(base, dict({"D": tr, "d": mix(tr, (20, 14, 30, 255), 0.35), "h": hexc(hair)}, **own))
    robe = style == "robe"
    glove = (SKIN, p["D"]) if robe else (mix(p["2"], (255, 248, 226, 255), 0.14), p["D"])
    return [L.Look("legs", N.LEGS[t], p), L.Look("body", N.BODY[t], p, glove=glove, robe=robe), L.Look("head", N.HEAD[t], p)]


def figure(t, style, weapon=None):
    """A set as the fight shows it at rest: worn, with a bow or staff in its hands."""
    ls = new_looks(t) if t in N.SETS else [L.LOOKS[t + p] for p in PIECES[style]]
    im = L.ground()
    for look in ls:
        im.alpha_composite(L._worn(look, 0))
    way = "ranged" if style == "leather" else "magic"
    if weapon:
        im.alpha_composite(L.HELD[way](L.LOOKS[weapon], 0, 0))
    im.alpha_composite(L.hands(way, 0, 0, ls[1].glove))
    return im


# (set, name, what it replaces), worn at 1, 10, 20 ... 90
LEATHER = [("leather", "Leather", ""), ("hardleather", "Hard Leather", ""), ("snakeskin", "Snakeskin", ""), ("pigskin", "Pigskin", ""), ("crocskin", "Crocskin", "Troll Hide"),
           ("frostfur", "Frostfur", ""), ("stonehide", "Stonehide", "Wyvern"), ("shadowhide", "Shadowhide", ""), ("mammoth", "Mammoth", "Drakehide"), ("rifthide", "Rifthide", "")]
ROBES = [("linen", "Linen", ""), ("cotton", "Cotton", ""), ("wool", "Wool", ""), ("thistledown", "Thistledown", "Shroud"), ("lotus", "Lotus", "Spider Silk"),
         ("seasilk", "Sea Silk", "Harpy Feather"), ("mothsilk", "Mothsilk", ""), ("nightbloom", "Nightbloom", "Wispweave"), ("emberweave", "Emberweave", "Phoenix"), ("astral", "Astral", "")]
BACK, CARD, GOLD, TEXT, DIM = "#1c181f", "#29242e", "#d6a83c", "#f1e8d6", "#a79d90"


def font(size, bold=False):
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if bold else ""), size)


def body(t, style):
    im = L.ground()
    for look in new_looks(t) if t in N.SETS else [L.LOOKS[t + p] for p in PIECES[style]]:
        im.alpha_composite(L._worn(look, 0))
    return im


def sheet(name, style, line, k=6, w=264, h=372, gap=12):
    out = Image.new("RGB", (5 * w + 6 * gap, 2 * h + 3 * gap), BACK)
    d = ImageDraw.Draw(out)
    for i, (t, label, was) in enumerate(line):
        x, y = gap + i % 5 * (w + gap), gap + i // 5 * (h + gap)
        d.rectangle([x, y, x + w - 1, y + h - 1], fill=CARD, outline=GOLD if was else "#3b3442", width=4 if was else 2)
        f = body(t, style)
        x0, _, x1, _ = f.getbbox()
        f = f.crop((0, 0, 48, 48)).resize((48 * k, 48 * k), Image.NEAREST)
        out.paste(f.crop((max(0, (x0 + x1) * k // 2 - w // 2 + 6), 0, (x0 + x1) * k // 2 + w // 2 - 6, 48 * k)), (x + 6 + max(0, w // 2 - 6 - (x0 + x1) * k // 2), y + 6),
                  f.crop((max(0, (x0 + x1) * k // 2 - w // 2 + 6), 0, (x0 + x1) * k // 2 + w // 2 - 6, 48 * k)))
        d.text((x + w / 2, y + h - 58), label, font=font(24, True), fill=TEXT, anchor="mm")
        d.text((x + w / 2, y + h - 26), "Worn at %d" % max(1, i * 10) + (" · was " + was if was else ""), font=font(15), fill=GOLD if was else DIM, anchor="mm")
    out.save(os.path.join(HERE, name))


if __name__ == "__main__":
    sheet("1-leather.png", "leather", LEATHER)
    sheet("2-robes.png", "robe", ROBES)
