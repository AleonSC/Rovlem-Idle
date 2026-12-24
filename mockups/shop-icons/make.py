"""The mockup's icons into art/ and the close-up sheets (1-shelf.png, 2-tiers-and-crew.png). python3 mockups/shop-icons/make.py"""
import os

from PIL import Image, ImageDraw, ImageFont

from icons import HERE, ICONS, ROOT

ART = os.path.join(ROOT, "Assets", "Resources", "Art")
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SHELF = [("Tools", "Upgrades/smithing_tool_iron", "a real smith's hammer"), ("Encyclopedia", "Upgrades/knowhow", "a set of volumes"), ("Treatise", "Upgrades/treatise", "one great tome"),
         ("Thrift", "Upgrades/thrift", "a mended sack of makings"), ("Surplus", "Upgrades/surplus", "a crate packed past its rim"), ("Abundance", "Upgrades/abundance", "the horn of plenty"),
         ("Crew Drills", "Upgrades/drill", "the crew's drum"), ("Outfit", "Items/outfit_smithing", "apron and tongs, on a stand"), ("Gloves", "Items/gloves_smithing", "a pair, with the badge")]
MORE = [(m.title() + " Hammer", "Upgrades/smithing_tool_" + m, "") for m in ("bronze", "iron", "steel", "duskite", "starsteel")] + [
    ("Second worker", "Upgrades/worker2", ""), ("Third worker", "Upgrades/worker3", ""), ("Fourth worker", "Upgrades/worker4", ""), ("Fifth worker", "Upgrades/worker5", ""), ("Foreman", "Upgrades/foreman", "")]
now = lambda k: Image.open(os.path.join(ART, k + ".png")).convert("RGBA")
new = lambda k: Image.open(os.path.join(HERE, "art", os.path.basename(k) + ".png"))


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


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "art"), exist_ok=True)
    for k, f in ICONS.items():
        f.picture().save(os.path.join(HERE, "art", os.path.basename(k) + ".png"), optimize=True)
    sheet(SHELF, 3, "1-shelf")
    sheet(MORE, 5, "2-tiers-and-crew", 4)
