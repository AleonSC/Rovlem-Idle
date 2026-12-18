"""Mockup: three takes on Foraging's base backdrop (behind the plant list when you're not foraging).
Run from the repo root: python3 mockups/forage-base-backdrop/options.py -> options.png, ingame.png
A: golden-hour meadow at the forest edge. B: the forager's camp in a clearing. C: today's dusk forest edge, redrawn."""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))

from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from art.backdrop_kit import H, W, finish, glow, hills, round_tree, vgrad, wn, wx  # noqa: E402
from art.core import hexc  # noqa: E402
from art.forage_scenes import (bush, butterflies, clouds, fireflies, flax_plant, grass, ground, mist, sun,  # noqa: E402
                               treeline)


def _flowers(d, rng, n, y0, y1, cols):
    for _ in range(n):
        x, y = rng.randint(0, W), rng.randint(y0, y1)
        d.line([x, y, x, y + 3], fill=hexc("#3a5a2e"))
        c = hexc(rng.choice(cols))
        for dx, dy in ((0, -1), (-1, 0), (1, 0)):
            d.point((x + dx, y + dy), fill=c)


def _mushrooms(d, x, base, cols=("#b07a50", "#c88a5a", "#a06a44")):
    for i, c in enumerate(cols):
        mx = x + i * 4
        d.line([mx, base, mx, base - 3], fill=hexc("#e0d0b0"))
        d.ellipse([mx - 3, base - 6, mx + 3, base - 2], fill=hexc(c))
        d.point((mx - 1, base - 5), fill=hexc("#f0d8b0"))


def _basket(d, bx, by, finds=True):
    d.arc([bx - 11, by - 26, bx + 11, by - 4], 180, 360, fill=hexc("#5a3e20"), width=2)
    d.ellipse([bx - 9, by - 17, bx + 9, by - 11], fill=hexc("#3a2614"))
    if finds:
        for ox, oy, c in ((-5, -16, "#c0304a"), (-2, -17, "#c0304a"), (2, -16, "#6a7ae0"), (5, -15, "#c88a5a"),
                          (0, -14, "#3a5a2e"), (-4, -14, "#f0eee8")):
            d.ellipse([bx + ox - 2, by + oy - 2, bx + ox + 2, by + oy + 2], fill=hexc(c))
    d.polygon([(bx - 12, by - 13), (bx + 12, by - 13), (bx + 9, by), (bx - 9, by)], fill=hexc("#8a6a3c"))
    for y in range(by - 12, by, 3):
        for x in range(bx - 11, bx + 11, 4):
            o = 2 if (y // 3) % 2 else 0
            d.line([x + o, y, x + 1 + o, y], fill=hexc("#6a4e28"))
    d.line([bx - 12, by - 13, bx + 12, by - 13], fill=hexc("#b08a50"))


def meadow(rng):
    """A: golden hour at the forest edge. Warm low sun through the far trees, a wide meadow of grass and wildflowers
    with the plants of the skill scattered through it (flax, a berry bush, mushrooms by a trunk), a path in, a basket."""
    img = Image.new("RGBA", (W, H))
    vgrad(img, "#5a5a86", "#f0b880")
    sun(img, wx(176), 92, 9, "#fff0c0", (255, 200, 120))
    d = ImageDraw.Draw(img)
    clouds(d, rng, wn(4), "#e8b8a0", 10, 50)
    hills(d, 100, 5, "#7a6a7a", rng, 70)
    treeline(d, rng, 112, 40, "#3a4a34", 13)
    # light glancing through the tree line
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    for x in (wx(140), wx(160), wx(190)):
        sd.polygon([(wx(176), 92), (x - 30, H), (x - 14, H)], fill=(255, 210, 140, 18))
    img.alpha_composite(sh)
    d = ImageDraw.Draw(img)
    ground(d, rng, 116, "#5a7a3a", "#8aa24a", ["#4a6a30", "#a8b858"])
    # the path in, from the bottom to the trees
    cx = wx(120)
    d.polygon([(cx - 3, 116), (cx + 3, 116), (cx + 30, H), (cx - 40, H)], fill=hexc("#a08458"))
    # a near tree on the left with mushrooms at its foot
    tx = wx(18)
    round_tree(d, tx, 134, 84, hexc("#2c3a24"), rng)
    d.rectangle([tx - 2, 90, tx + 2, 134], fill=hexc("#3a2a1a"))
    _mushrooms(d, tx + 8, 134)
    bush(d, wx(62), 134, 12, rng, "#2e4a28", "#4a6e36", "#c0304a", 1, 20)
    bush(d, wx(214), 136, 14, rng, "#2e4a28", "#4a6e36", "#f0b030", 2, 3)
    for x in range(wx(150), wx(196), 2):  # a drift of flax
        flax_plant(d, x + rng.randint(-1, 1), rng.randint(124, 132), rng.randint(3, 7), rng, rng.random() < 0.5)
    grass(d, rng, 126, ["#6a8a3a", "#8aa24a", "#a8b858"], 0.7, 5)
    _flowers(d, rng, wn(30), 118, 144, ["#f2d23c", "#f0f0f0", "#e080a8", "#8aa0f0"])
    _basket(d, wx(98), 142)
    butterflies(d, rng, wn(5), ["#f0e0a0", "#ffffff", "#e8a0c8"], 70, 120)
    fireflies(img, rng, wn(10), "#ffe8a0", 60, 120, 1)  # motes in the sun
    return img


def camp(rng):
    """B: the forager's camp in a clearing in late afternoon: a lean-to of branches, bundles of herbs and flax drying
    on a line between two trees, baskets and sacks of finds, a small fire with a kettle, the woods all round."""
    img = Image.new("RGBA", (W, H))
    vgrad(img, "#4a5a78", "#d8b890")
    sun(img, wx(60), 48, 7, "#fff0c8", (255, 210, 150))
    d = ImageDraw.Draw(img)
    treeline(d, rng, 104, 54, "#34463a", 12)
    mist(img, 70, 108, (230, 200, 160, 40), soft=True)
    d = ImageDraw.Draw(img)
    treeline(d, rng, 116, 70, "#2a3a2c", 8)
    ground(d, rng, 122, "#4a6a34", "#6a8a44", ["#3a5a2e", "#7a8a4a", "#5a4a2e"])
    # two near trunks with the drying line between them
    for tx in (wx(40), wx(204)):
        d.rectangle([tx - 4, 0, tx + 4, 134], fill=hexc("#3a2a1a"))
        d.line([tx - 4, 0, tx - 4, 134], fill=hexc("#5a4028"))
    y0 = 52
    pts = [(wx(40) + 4 + i, y0 + int(10 * math.sin(math.pi * i / (wx(204) - wx(40) - 8)))) for i in range(0, wx(204) - wx(40) - 7, 2)]
    d.line(pts, fill=hexc("#c8b080"))
    for i, (x, y) in enumerate(pts[5::7]):  # bundles of herbs and flax hanging upside down to dry
        leaf = ["#4a6a34", "#8a7a44", "#5a7a3a", "#6a6a3a", "#9a8a50"][i % 5]
        tip = ["#5a6aa8", None, "#a890c0", None, "#c8a858"][i % 5]
        d.line([x, y, x, y + 2], fill=hexc("#6a4a2a"))
        d.line([x - 1, y + 3, x + 1, y + 3], fill=hexc("#5a3a20"))  # the tie
        L = 8 + (i * 5) % 6
        for k in range(-2, 3):  # stalks fanning down
            d.line([x, y + 3, x + k, y + 3 + L - abs(k)], fill=hexc(leaf))
            if tip and k % 2 == 0:
                d.point((x + k, y + 4 + L - abs(k)), fill=hexc(tip))
    # a lean-to of branches on the right
    lx = wx(164)
    d.polygon([(lx - 20, 134), (lx + 8, 88), (lx + 24, 134)], fill=hexc("#4a3820"))
    for k in range(-18, 24, 4):
        d.line([lx + k, 134, lx + 8, 88], fill=hexc("#5a4428"))
    d.polygon([(lx - 6, 134), (lx + 8, 108), (lx + 14, 134)], fill=hexc("#1e160c"))
    # the fire and kettle
    fx = wx(110)
    glow(img, fx, 128, (255, 170, 80), 0.8)
    d = ImageDraw.Draw(img)
    for k in (-6, 0, 6):
        d.line([fx + k - 3, 134, fx + k + 3, 130], fill=hexc("#4a3420"))
    d.polygon([(fx - 4, 131), (fx, 122), (fx + 4, 131)], fill=hexc("#f0a040"))
    d.polygon([(fx - 2, 131), (fx, 125), (fx + 2, 131)], fill=hexc("#ffe080"))
    d.line([fx - 9, 112, fx - 9, 134], fill=hexc("#4a3420"))
    d.line([fx + 9, 112, fx + 9, 134], fill=hexc("#4a3420"))
    d.line([fx - 9, 112, fx + 9, 112], fill=hexc("#4a3420"))
    d.line([fx, 112, fx, 116], fill=hexc("#2a2a2a"))
    d.ellipse([fx - 4, 115, fx + 4, 121], fill=hexc("#3a3a40"))
    for k in range(3):  # steam
        d.point((fx + 3 + k, 112 - k * 3), fill=hexc("#d8d8d8"))
    # baskets and sacks of finds
    _basket(d, wx(70), 140)
    d.ellipse([wx(84) - 7, 128, wx(84) + 7, 142], fill=hexc("#b89a68"))
    d.rectangle([wx(84) - 2, 126, wx(84) + 2, 129], fill=hexc("#8a6a40"))
    for i in range(5):  # cotton spilling from it
        d.point((wx(84) - 2 + i, 126 - (i % 2)), fill=hexc("#f0eee8"))
    _basket(d, wx(140), 142)
    _mushrooms(d, wx(196), 136)
    grass(d, rng, 134, ["#4a6a34", "#6a8a44"], 0.6, 4)
    _flowers(d, rng, wn(16), 124, 146, ["#f2d23c", "#e080a8", "#f0f0f0"])
    butterflies(d, rng, wn(3), ["#f0e0a0", "#e8a0c8"], 80, 120)
    return img


def dusk_edge(rng):
    """C: today's idea redrawn. The forest edge at dusk with depth: far blue hills, two ranks of trees with lit rims,
    a mossy fallen log with mushrooms, berry bushes, the basket on a stump, foxgloves, fireflies coming out."""
    img = Image.new("RGBA", (W, H))
    vgrad(img, "#2e2a4a", "#c07a6a")
    sun(img, wx(130), 104, 10, "#ffd8a0", (255, 170, 120))
    d = ImageDraw.Draw(img)
    hills(d, 98, 6, "#5a4a64", rng, 60)
    for col, rim, base, h_, n in (("#34344a", "#6a5a6a", 110, 50, 12), ("#22281e", "#5a5a3a", 124, 74, 8)):
        for i in range(wn(n)):
            x = int((i + rng.random() * 0.6) * W / (wn(n) - 1)) - 10
            if abs(x - wx(130)) < 24 and base == 124:
                continue  # keep the low sun showing through a gap
            hh = h_ + rng.randint(-10, 10)
            round_tree(d, x, base, hh, hexc(col), random.Random(x))
        d.rectangle([0, base, W, H], fill=hexc(col))
    ground(d, rng, 130, "#1e2c18", "#3a5228", ["#2a3a20", "#4a5a2e"])
    # a fallen log with moss and mushrooms
    d.rounded_rectangle([wx(20), 128, wx(78), 136], radius=4, fill=hexc("#3a2a1a"))
    d.ellipse([wx(76), 128, wx(82), 136], fill=hexc("#6a5030"))
    for x in range(wx(22), wx(76), 3):
        d.point((x, 128 + (x % 2)), fill=hexc("#5a7a36"))
    _mushrooms(d, wx(40), 128)
    bush(d, wx(100), 134, 11, rng, "#24381e", "#3a5228", "#c0304a", 1, 20)
    bush(d, wx(222), 134, 12, rng, "#24381e", "#3a5228", "#6a6ad8", 1, 20)
    # the basket on a stump
    sx = wx(164)
    d.rectangle([sx - 9, 130, sx + 9, 142], fill=hexc("#4a3420"))
    d.ellipse([sx - 9, 127, sx + 9, 133], fill=hexc("#a08458"))
    _basket(d, sx, 128)
    for fx in (wx(140), wx(196), wx(208)):  # foxgloves
        d.line([fx, 134, fx, 116], fill=hexc("#3a5228"))
        for y in range(117, 130, 3):
            d.point((fx - 1, y), fill=hexc("#d070b0"))
            d.point((fx + 1, y + 1), fill=hexc("#b05090"))
    grass(d, rng, 132, ["#2c4226", "#3a5a2e"], 0.6, 4)
    _flowers(d, rng, wn(14), 132, 146, ["#e08ab8", "#f0d8e8", "#e8c860"])
    fireflies(img, rng, wn(10), "#f0e890", 70, 128, 1)
    return img


OPTIONS = [("A: golden-hour meadow", meadow), ("B: the forager's camp", camp), ("C: dusk forest edge, redrawn", dusk_edge)]


def font(size):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    return ImageFont.truetype(p, size) if os.path.exists(p) else ImageFont.load_default()


def main():
    now = Image.open(os.path.join(ROOT, "Assets", "Resources", "Art", "Backdrops", "foraging.png")).convert("RGBA")
    picks = [("Now", now)] + [(n, finish(fn(random.Random("foraging")))) for n, fn in OPTIONS]
    s, pad, lab = 2, 10, 24
    out = Image.new("RGB", (2 * (W * s + pad) + pad, 2 * (H * s + pad + lab) + pad), (18, 16, 14))
    d = ImageDraw.Draw(out)
    for i, (name, img) in enumerate(picks):
        x, y = pad + (i % 2) * (W * s + pad), pad + (i // 2) * (H * s + pad + lab)
        d.text((x, y + 2), name, fill=(217, 173, 85), font=font(16))
        bg = Image.new("RGBA", img.size, (28, 24, 21, 255))
        bg.alpha_composite(img)
        out.paste(bg.resize((W * s, H * s), Image.NEAREST).convert("RGB"), (x, y + lab))
    out.save(os.path.join(HERE, "options.png"))
    # in game: 20% over the panel with cards on top
    out = Image.new("RGB", (2 * (W * s + pad) + pad, 2 * (H * s + pad + lab) + pad), (13, 11, 9))
    d = ImageDraw.Draw(out)
    for i, (name, img) in enumerate(picks):
        x, y = pad + (i % 2) * (W * s + pad), pad + (i // 2) * (H * s + pad + lab)
        d.text((x, y + 2), name + " (in game)", fill=(217, 173, 85), font=font(16))
        panel = Image.new("RGBA", (W, H), hexc("#1c1815"))
        f = img.copy()
        f.putalpha(f.getchannel("A").point(lambda a: a * 20 // 100))
        panel.alpha_composite(f)
        big = panel.resize((W * s, H * s), Image.NEAREST)
        bd = ImageDraw.Draw(big, "RGBA")
        for k in range(3):
            cx = 40 + k * 270
            bd.rectangle([cx, 60, cx + 240, 230], fill=(38, 32, 27, 215), outline=(217, 173, 85, 255), width=2)
            bd.rectangle([cx + 14, 190, cx + 226, 216], fill=(217, 173, 85, 255))
        out.paste(big.convert("RGB"), (x, y + lab))
    out.save(os.path.join(HERE, "ingame.png"))
    print("ok")


if __name__ == "__main__":
    main()
