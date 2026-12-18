"""Mockup: simple tall skill backdrops (144x256) used only in portrait, where the wide 432x150 scenes crop to a narrow
zoomed sliver. Flat sky/wall gradient, two or three silhouette layers and one motif low in the frame, so cards sit on
calm colour. Run: python3 mockups/portrait-backdrops/make.py (writes the PNGs next to this file)."""

import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))

from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

from art.backdrop_kit import finish  # noqa: E402
from art.backdrop_portrait import H, SCENES, W  # noqa: E402
from art.core import font, hexc  # noqa: E402


# ------------------------------------------------------------------ phone preview (how it reads in game)

PW, PH = 390, 640  # the portrait node area on a phone, in screen px
PANEL = hexc("#1c1815")


def cover(art, w, h):
    """CSS background-size: cover, centred, bottom-aligned (as .node-backdrop), nearest-neighbour."""
    s = max(w / art.width, h / art.height)
    big = art.resize((round(art.width * s), round(art.height * s)), Image.NEAREST)
    x = (big.width - w) // 2
    return big.crop((x, big.height - h, x + w, big.height))


def screen(art, title):
    out = Image.new("RGBA", (PW, PH + 40), hexc("#12100e"))
    d = ImageDraw.Draw(out)
    d.text((10, 12), title, font=font(15, True), fill=hexc("#d9ad55"))
    area = Image.new("RGBA", (PW, PH), PANEL)
    scene = cover(art, PW, PH - 14)
    faint = Image.blend(Image.new("RGBA", scene.size, PANEL), Image.alpha_composite(Image.new("RGBA", scene.size, PANEL), scene), 0.2)
    area.paste(faint, (0, 0))
    blur = faint.filter(ImageFilter.GaussianBlur(10))
    ad = ImageDraw.Draw(area)
    ad.rectangle([10, 10, PW - 10, 40], fill=hexc("#26201b"), outline=hexc("#3e342b"))  # fold strip
    y = 52
    for i in range(2):  # two node cards, frosted over the scene
        box = (10, y, PW - 10, y + 210)
        area.paste(blur.crop(box), box[:2])
        ad.rectangle([box[0] + 1, box[1] + 1, box[2] - 1, box[1] + 120], fill=hexc("#191511", 90))
        ad.rectangle(box, outline=hexc("#8a6a2c"))
        ad.rectangle([PW // 2 - 50, y + 135, PW // 2 + 50, y + 145], fill=hexc("#efe3cc", 60))
        ad.rectangle([PW // 2 - 70, y + 160, PW // 2 + 70, y + 166], fill=hexc("#a8977e", 50))
        y += 222
    out.paste(area, (0, 40))
    return out


def main():
    old_dir = os.path.join(ROOT, "Assets", "Resources", "Art", "Backdrops")
    arts = {sid: finish(fn(random.Random(sid))) for sid, fn in SCENES.items()}
    for sid, a in arts.items():
        a.save(os.path.join(HERE, "art_" + sid + ".png"))

    # 1. every new portrait backdrop at full strength, 2x
    cols, pad = 5, 16
    rows = (len(arts) + cols - 1) // cols
    sheet = Image.new("RGBA", (pad + cols * (W * 2 + pad), 56 + rows * (H * 2 + 30)), hexc("#12100e"))
    d = ImageDraw.Draw(sheet)
    d.text((pad, 16), "Portrait skill backdrops (144x256, at 2x, full strength)", font=font(20, True), fill=hexc("#d9ad55"))
    for i, (sid, a) in enumerate(arts.items()):
        x, y = pad + (i % cols) * (W * 2 + pad), 56 + (i // cols) * (H * 2 + 30)
        sheet.alpha_composite(a.resize((W * 2, H * 2), Image.NEAREST), (x, y))
        d.text((x, y + H * 2 + 6), sid, font=font(13), fill=hexc("#a8977e"))
    sheet.save(os.path.join(HERE, "1-all-portrait.png"))

    # 2. before / after on a phone, as the game shows it (20% opacity, frosted cards)
    picks = ["woodcutting", "mining", "fishing", "smithing"]
    pair = Image.new("RGBA", (len(picks) * (PW * 2 + 40) + 20, PH + 100), hexc("#0d0b09"))
    d = ImageDraw.Draw(pair)
    d.text((20, 14), "Before (wide scene cropped) / After (portrait scene), in-game strength", font=font(20, True), fill=hexc("#d9ad55"))
    for i, sid in enumerate(picks):
        x = 20 + i * (PW * 2 + 40)
        pair.alpha_composite(screen(Image.open(os.path.join(old_dir, sid + ".png")).convert("RGBA"), sid + " - now"), (x, 50))
        pair.alpha_composite(screen(arts[sid], sid + " - new"), (x + PW + 8, 50))
    pair.save(os.path.join(HERE, "2-before-after.png"))

    # 3. the same, full strength, so the shapes are easy to judge
    full = Image.new("RGBA", (len(picks) * (PW * 2 + 40) + 20, PH + 70), hexc("#0d0b09"))
    for i, sid in enumerate(picks):
        x = 20 + i * (PW * 2 + 40)
        old = Image.open(os.path.join(old_dir, sid + ".png")).convert("RGBA")
        full.alpha_composite(cover(old, PW, PH), (x, 50))
        full.alpha_composite(cover(arts[sid], PW, PH), (x + PW + 8, 50))
        ImageDraw.Draw(full).text((x, 20), sid + ": now | new  (full strength)", font=font(16, True), fill=hexc("#d9ad55"))
    full.save(os.path.join(HERE, "3-before-after-full.png"))
    print("done")


if __name__ == "__main__":
    main()
