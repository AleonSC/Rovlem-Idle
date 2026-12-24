"""The mockup's icons into art/first, art/a and art/b, and the close-up sheets (1-shelf, 2-tiers-and-crew, 5-simple). python3 mockups/shop-icons/make.py"""
import os

from PIL import Image, ImageDraw, ImageFont

from icons import HERE, ICONS, ROOT
from simple import SETS

ART = os.path.join(ROOT, "Assets", "Resources", "Art")
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SHELF = [("Tools", "Upgrades/smithing_tool_iron", "a real smith's hammer"), ("Encyclopedia", "Upgrades/knowhow", "a set of volumes"), ("Treatise", "Upgrades/treatise", "one great tome"),
         ("Thrift", "Upgrades/thrift", "a mended sack of makings"), ("Surplus", "Upgrades/surplus", "a crate packed past its rim"), ("Abundance", "Upgrades/abundance", "the horn of plenty"),
         ("Crew Drills", "Upgrades/drill", "the crew's drum"), ("Outfit", "Items/outfit_smithing", "apron and tongs, on a stand"), ("Gloves", "Items/gloves_smithing", "a pair, with the badge")]
MORE = [(m.title() + " Hammer", "Upgrades/smithing_tool_" + m, "") for m in ("bronze", "iron", "steel", "duskite", "starsteel")] + [
    ("Second worker", "Upgrades/worker2", ""), ("Third worker", "Upgrades/worker3", ""), ("Fourth worker", "Upgrades/worker4", ""), ("Fifth worker", "Upgrades/worker5", ""), ("Foreman", "Upgrades/foreman", "")]
now = lambda k: Image.open(os.path.join(ART, k + ".png")).convert("RGBA")
new = lambda k, look="first": Image.open(os.path.join(HERE, "art", look, os.path.basename(k) + ".png"))


def sheet(rows, cols, name, s=5):
    """Each good as it is (small arrow) and as it would be, on the cabinet's dark green."""
    w, h = 32 * s * 2 + 62, 32 * s + 66 + (20 if rows[0][2] else 0)
    im = Image.new("RGBA", (cols * w + 16, -(-len(rows) // cols) * h + 16), (17, 13, 11, 255))
    d = ImageDraw.Draw(im)
    big, small = ImageFont.truetype(FONT, 19), ImageFont.truetype(FONT, 13)
    for i, (title, key, note) in enumerate(rows):
        x, y = 8 + i % cols * w, 8 + i // cols * h
        d.rectangle((x + 5, y + 5, x + w - 6, y + h - 6), fill=(19, 32, 31, 255), outline=(138, 104, 52, 255), width=2)
        d.text((x + w / 2, y + 25), title, font=big, fill=(236, 196, 104), anchor="mm")
        im.alpha_composite(now(key).resize((32 * s, 32 * s), 0), (x + 13, y + 42))
        im.alpha_composite(new(key).resize((32 * s, 32 * s), 0), (x + w - 32 * s - 13, y + 42))
        cx, cy = x + w // 2, y + 42 + 16 * s
        d.polygon([(cx - 8, cy - 9), (cx + 8, cy), (cx - 8, cy + 9)], fill=(217, 173, 85, 255))
        if note:
            d.text((x + w / 2, y + h - 24), note, font=small, fill=(214, 200, 172), anchor="mm")
    im.convert("RGB").save(os.path.join(HERE, name + ".png"), optimize=True)


def compare(rows, name, s=4):
    """Now, A and B in three columns, a row for each good."""
    w, h, left = 32 * s + 40, 32 * s + 14, 190
    im = Image.new("RGBA", (left + 3 * w + 16, 52 + len(rows) * h + 10), (17, 13, 11, 255))
    d = ImageDraw.Draw(im)
    big, small = ImageFont.truetype(FONT, 22), ImageFont.truetype(FONT, 18)
    for i, t in enumerate(("NOW", "A", "B")):
        d.text((left + i * w + w / 2, 28), t, font=big, fill=(236, 196, 104), anchor="mm")
    for r, (title, key) in enumerate(rows):
        y = 52 + r * h
        d.rectangle((8, y + 3, im.width - 9, y + h - 4), fill=(19, 32, 31, 255), outline=(94, 72, 40, 255))
        d.text((24, y + h / 2), title, font=small, fill=(240, 226, 198), anchor="lm")
        for i, art in enumerate((now(key), new(key, "a"), new(key, "b"))):
            im.alpha_composite(art.resize((32 * s, 32 * s), 0), (left + i * w + 20, y + 7))
    im.convert("RGB").save(os.path.join(HERE, name + ".png"), optimize=True)


if __name__ == "__main__":
    for look, icons in (("first", ICONS), ("a", SETS["a"]), ("b", SETS["b"])):
        os.makedirs(os.path.join(HERE, "art", look), exist_ok=True)
        for k, f in icons.items():
            f.picture().save(os.path.join(HERE, "art", look, os.path.basename(k) + ".png"), optimize=True)
    sheet(SHELF, 3, "1-shelf")
    sheet(MORE, 5, "2-tiers-and-crew", 4)
    compare([r[:2] for r in SHELF[:6]] + [("2nd worker", "Upgrades/worker2"), ("3rd worker", "Upgrades/worker3"), ("4th worker", "Upgrades/worker4"), ("5th worker", "Upgrades/worker5"),
                                          ("Foreman", "Upgrades/foreman")] + [r[:2] for r in SHELF[6:]], "5-simple")
