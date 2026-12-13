"""Mockup: skill backdrop under a solid overlay in the background colour (a 'filter'), at several strengths.
Renders the node area (1265x540, as in a 1534-wide landscape window) with group headers or node cards on top."""
import os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "Tools", "ArtGen"))
from art.core import font

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
OUT = os.path.dirname(os.path.abspath(__file__))
W, H = 1265, 540
BG = (17, 16, 14)          # the panel behind the scene (sampled from the game)
CARD = (38, 32, 27)        # --panel-2
WELL = (25, 21, 17)        # --well
BORDER = (62, 52, 43)
GOLD = (217, 173, 85)
TEXT = (239, 227, 204)
DIM = (168, 151, 126)


def cover(path, smooth):
    im = Image.open(path).convert("RGBA")
    s = max(W / im.width, (H - 14) / im.height)
    big = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.BILINEAR if smooth else Image.NEAREST)
    x, y = (big.width - W) // 2, big.height - (H - 14)
    c = Image.new("RGBA", (W, H), BG + (255,))
    c.alpha_composite(big.crop((x, y, x + W, y + H - 14)), (0, 0))
    return c


def filtered(img, a):
    out = img.copy()
    out.alpha_composite(Image.new("RGBA", (W, H), BG + (int(255 * a),)))
    return out


def glass(base, blur, box, fill, a, radius):
    """A solid box showing the blurred scene through the same filter."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    piece = blur.crop(box)
    tint = Image.new("RGBA", (w, h), fill + (255,))
    tint = Image.blend(tint, piece, 1 - a)
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius, fill=255)
    base.paste(tint, (x0, y0), m)
    ImageDraw.Draw(base).rounded_rectangle(box, radius, outline=BORDER + (255,))


def scene(skill, a):
    img = filtered(cover(os.path.join(ROOT, "Assets/Resources/Art/Backdrops/%s.png" % skill), False), a)
    blur = cover(os.path.join(ROOT, "Assets/Resources/Art/BackdropBlur/%s.png" % skill), True)
    d = ImageDraw.Draw(img)
    if skill == "sailing":
        for i, (name, info) in enumerate((("Deckhand", "1 / 3 UNLOCKED"), ("Skipper", "NEEDS SKIPPER RANK · FROM LEVEL 40"),
                                          ("Captain", "NEEDS CAPTAIN RANK · FROM LEVEL 60"))):
            y = 14 + i * 66
            glass(img, blur, (14, y, W - 14, y + 46), WELL, a, 6)
            d.text((50, y + 13), name, font=font(17, True), fill=GOLD if i == 0 else DIM)
            d.text((W - 380, y + 15), info, font=font(12, True), fill=DIM)
    else:
        names = ("Normal Tree", "Birch Tree", "Oak Tree", "Willow Tree", "Silverbark Tree", "Maple Tree", "Yew Tree",
                 "Ironwood Tree", "Elderwood Tree")
        for k, name in enumerate(names):
            x, y = 14 + (k % 5) * 234, 14 + (k // 5) * 74
            glass(img, blur, (x, y, x + 220, y + 60), CARD, a, 10)
            glass(img, blur, (x + 8, y + 6, x + 58, y + 54), WELL, a, 4)
            d.text((x + 80, y + 12), name, font=font(14, True), fill=TEXT)
            d.rounded_rectangle([x + 66, y + 32, x + 204, y + 48], 4, fill=(13, 11, 9))
            d.text((x + 100, y + 34), "3.0s  /  +10 xp", font=font(11, True), fill=GOLD)
    return img


def sheet(levels):
    tw, th = W // 2, H // 2
    pad, head = 16, 34
    out = Image.new("RGB", (pad + 2 * (tw + pad), pad + len(levels) * (th + head + pad)), (10, 9, 8))
    d = ImageDraw.Draw(out)
    for r, a in enumerate(levels):
        y = pad + r * (th + head + pad)
        d.text((pad, y + 6), "Filter %d%%  (scene shows at %d%%)" % (round(a * 100), round((1 - a) * 100)),
               font=font(18, True), fill=GOLD)
        for c, sk in enumerate(("sailing", "woodcutting")):
            out.paste(scene(sk, a).resize((tw, th), Image.LANCZOS).convert("RGB"), (pad + c * (tw + pad), y + head))
    path = os.path.join(OUT, "backdrop_filter_levels.png")
    out.save(path)
    print(path)


if __name__ == "__main__":
    sheet((0.5, 0.65, 0.75, 0.85))
    for a in (0.75, 0.85):  # full size, for a close look
        scene("sailing", a).convert("RGB").save(os.path.join(OUT, "sailing_filter_%d.png" % round(a * 100)))
