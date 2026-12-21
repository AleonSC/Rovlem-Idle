"""Fishing's underwater backdrops: the water under the spot you fish, behind the node list in place of the skill's lake
scene while you fish (SkillPanel, Scenes/UnderwaterFish.cs). One scene per water, 432x150 like the skill backdrops
(backdrop_kit), with the same finish and a blurred copy for the cards:
  Art/Underwater/<water>.png      coast, lake, river: a fishing node's Group, lower case
  Art/Underwater/<node id>.png    a node whose water is its own (the deep spots), tried first
  Art/Underwater/empty.png        plain water, shown while you aren't fishing (the spot's water fades in when you start)
  Art/UnderwaterBlur/<same>.png   the blurred copy
The fish are not drawn here: UnderwaterFish.cs swims the node's own catch (its raw fish item sprites) over the scene.
Also the bubbles a tap on the water lets out (Scenes/TapBubbles.cs; mockups/tap-bubbles):
  Art/Bubbles/bubble_<r>.png      r = 1..4 scene px: a light rim, a faint fill and (r > 1) one highlight pixel
  Art/Bubbles/pop_<k>.png         k = 0, 1: four specks flying out where a bubble bursts at the surface (9x9)
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

from .core import ART, OUT, font, hexc
from .backdrop_kit import H, W, finish, mix

BLUR = 4  # as backdrops.BLUR


def _water(img, top, bot, bands):
    """Banded water, light at the surface and dark below."""
    d = ImageDraw.Draw(img)
    a, b = hexc(top), hexc(bot)
    for y in range(H):
        t = min(bands - 1, int(y / H * bands)) / (bands - 1)
        d.line([0, y, W, y], fill=mix(a, b, t))
    return d


def _surface(d, line, glint):
    """The underside of the surface: a bright line and a broken row of glints under it."""
    d.line([0, 0, W, 0], fill=hexc(line))
    for x in range(0, W, 2):
        if (x // 7) % 2 == 0:
            d.point((x, 1), fill=hexc(glint))


def _rays(img, col, rng, n):
    """Slanting shafts of light from the surface, dithered and fading with depth."""
    px, c = img.load(), hexc(col)
    for _ in range(n):
        x0, w, length = rng.randint(10, W - 50), rng.randint(6, 13), rng.randint(60, 115)
        for y in range(2, length):
            for x in range(w):
                xx = x0 + x + y // 3
                if 0 <= xx < W and (x + y) % 2 == 0 and rng.random() < 0.9 * (1 - y / length):
                    px[xx, y] = mix(px[xx, y], c, 0.18)


def _specks(img, col, rng, n, y0=2, y1=H):
    """Silt or marine snow hanging in the water."""
    px, c = img.load(), hexc(col)
    for _ in range(n):
        x, y = rng.randrange(W), rng.randrange(y0, y1)
        px[x, y] = mix(px[x, y], c, 0.6)


def _floor(img, base, top, y0, amp, rng, dots=()):
    """A wavy bed from y0 down, a lit top edge, flecks of other colours in it. Returns the bed's height per column."""
    px, b, t = img.load(), hexc(base), hexc(top)
    tops = []
    for x in range(W):
        h = y0 + int(amp * math.sin(x / 23.0) + amp / 2 * math.sin(x / 9.0 + 1))
        tops.append(h)
        for y in range(h, H):
            px[x, y] = t if y == h else b
    for col, n in dots:
        for _ in range(n):
            x, y = rng.randrange(W), rng.randrange(y0 + 3, H)
            if px[x, y] == b:
                px[x, y] = hexc(col)
    return tops


def _blade(d, x, base, height, cols, lean=0.0, wid=2, wave=1.5):
    """A kelp or weed strand: waves side to side as it climbs, banded in two greens."""
    for y in range(height):
        xx = x + int(lean * y + wave * math.sin(y / 6.0))
        d.line([xx, base - y, xx + wid - 1, base - y], fill=hexc(cols[(y // 4) % 2]))


def _rock(d, x, y, w, h, dark, mid, lit):
    d.ellipse([x, y, x + w, y + h * 2], fill=hexc(dark))
    d.ellipse([x + 2, y + 1, x + w - 3, y + h], fill=hexc(mid))
    d.line([x + 3, y + 2, x + w // 3, y + 2], fill=hexc(lit))


def coast(rng):
    """Sea water over sand: kelp at both sides, rocks, a starfish and shells."""
    img = Image.new("RGBA", (W, H))
    d = _water(img, "#2c7486", "#10384e", 8)
    _surface(d, "#86a8ac", "#6496a0")
    _rays(img, "#98b0b4", rng, 7)
    _specks(img, "#5a8c98", rng, 90, 10, 125)
    d = ImageDraw.Draw(img)
    for x in (12, 22, 33, 44, 380, 392, 404, 418):
        _blade(d, x, 140, rng.randint(55, 110), ["#20502a", "#2c6230"])
    for x, w in ((100, 30), (250, 40), (340, 24)):
        _rock(d, x, 122, w, 9, "#343c44", "#434c56", "#5c6670")
    _floor(img, "#988662", "#a49670", 134, 3, rng, (("#8a765a", 120), ("#aaa088", 40)))
    d = ImageDraw.Draw(img)
    for sx, sy in ((172, 141), (300, 144)):  # starfish
        for dx, dy in ((0, -2), (0, 2), (-2, 0), (2, 0), (0, 0), (-1, -1), (1, 1), (1, -1), (-1, 1)):
            d.point((sx + dx, sy + dy), fill=hexc("#9e4e34"))
    for sx, sy in ((70, 146), (210, 145), (360, 147)):  # shells
        d.point((sx, sy), fill=hexc("#aa969a"))
        d.point((sx + 1, sy), fill=hexc("#a2808a"))
    return img


def lake(rng):
    """Green, murky lake water over mud: lily pads at the surface with their stems, reed beds, a sunken log."""
    img = Image.new("RGBA", (W, H))
    d = _water(img, "#38604a", "#142822", 8)
    _surface(d, "#76967c", "#588064")
    _rays(img, "#98a88c", rng, 5)
    _specks(img, "#60806a", rng, 140, 6, 132)
    d = ImageDraw.Draw(img)
    for x0, w in ((60, 22), (190, 30), (300, 18)):  # lily pads seen from below, stems down to the mud
        d.rectangle([x0, 0, x0 + w, 1], fill=hexc("#2c5628"))
        d.line([x0 + 2, 2, x0 + w - 2, 2], fill=hexc("#1e3e1e"))
        d.line([x0 + w // 2, 3, x0 + w // 2 + rng.randint(-4, 4), 134], fill=hexc("#34562a"))
    for x in list(range(4, 64, 4)) + list(range(360, 430, 4)):  # reed beds
        _blade(d, x, 138, rng.randint(45, 100), ["#3e5622", "#4e652c"], 0.05, 1)
    d.rectangle([228, 124, 296, 131], fill=hexc("#34241a"))  # sunken log
    d.line([228, 124, 296, 124], fill=hexc("#4a3524"))
    d.ellipse([292, 123, 300, 131], fill=hexc("#4a3524"))
    d.point((296, 127), fill=hexc("#34241a"))
    _floor(img, "#282216", "#362e22", 134, 4, rng, (("#201a10", 140), ("#423826", 50)))
    return img


def river(rng):
    """Clear running water over pebbles: current streaks, weed streaming with the flow, smooth boulders."""
    img = Image.new("RGBA", (W, H))
    d = _water(img, "#3e707c", "#183c4a", 6)
    _surface(d, "#9cacae", "#7698a0")
    _rays(img, "#a4b4b4", rng, 6)
    d = ImageDraw.Draw(img)
    for _ in range(40):  # the current
        x, y, n = rng.randrange(W), rng.randrange(8, 118), rng.randint(8, 22)
        d.line([x, y, x + n, y], fill=mix(img.getpixel((x % W, y)), hexc("#90a8aa"), 0.35))
    for x in range(20, W, 44):  # weed bent downstream
        for k in range(3):
            d.line([x + k * 2, 140, x + k * 2 + 26, 124 - k * 4], fill=hexc("#38602a" if k % 2 else "#2c5222"))
    _floor(img, "#4a463e", "#5e584e", 137, 1, rng)
    d = ImageDraw.Draw(img)
    for _ in range(120):  # pebbles
        x, y, w = rng.randrange(W), rng.randrange(136, H), rng.randint(2, 6)
        d.ellipse([x, y, x + w, y + 2], fill=hexc(rng.choice(["#6c6454", "#56524a", "#7c735e", "#423f3a", "#70563e"])))
    for x, w in ((110, 30), (290, 38)):
        _rock(d, x, 124, w, 9, "#3c434a", "#4c545c", "#68727a")
    return img


def deep(rng):
    """A trench far below the light: near-black water between rock walls, marine snow, specks of glowing life."""
    img = Image.new("RGBA", (W, H))
    d = _water(img, "#102234", "#03060b", 9)
    _surface(d, "#203446", "#182c3e")
    for side in (0, 1):
        for y in range(H):
            w = int(30 + 14 * math.sin(y / 11.0 + side * 2) + 8 * math.sin(y / 4.5))
            x0, x1 = (0, w) if side == 0 else (W - w, W)
            d.line([x0, y, x1, y], fill=hexc("#080e16"))
            d.point((w if side == 0 else W - w, y), fill=hexc("#152030"))
    _specks(img, "#64748a", rng, 160, 2, 146)
    d = ImageDraw.Draw(img)
    for _ in range(22):
        x = rng.choice([rng.randrange(4, 40), rng.randrange(W - 40, W - 4)])
        d.point((x, rng.randrange(10, 140)), fill=hexc(rng.choice(["#42a89e", "#7a56b4", "#4e92b4"])))
    _floor(img, "#06090f", "#121822", 142, 2, rng, (("#0c121a", 60),))
    return img


def empty(rng):
    """Plain open water, nothing in it: shown while you aren't fishing. Neutral blue so each spot's own water (its
    colours, plants and fish) reads as a change when you start."""
    img = Image.new("RGBA", (W, H))
    d = _water(img, "#3a6078", "#13283a", 8)
    _surface(d, "#8aa4b4", "#6a8aa0")
    _rays(img, "#a0b4c0", rng, 4)
    _specks(img, "#5a7a8e", rng, 60, 8, 136)
    _floor(img, "#2a2e30", "#3a4042", 140, 2, rng, (("#232628", 80),))
    return img


# file name -> draw(rng): one per water (a fishing node's Group, lower case), then nodes with water of their own.
SCENES = {
    "coast": coast,
    "lake": lake,
    "river": river,
    "empty": empty,
    "spot_anglerfish": deep,
    "spot_leviathan_pool": deep,
}


BUBBLE_RIM, BUBBLE_FILL, BUBBLE_HI = (205, 240, 255, 210), (190, 235, 255, 45), (255, 255, 255, 255)


def bubble(r):
    """A round bubble of radius r scene px: rim, faint fill, a highlight up and left of the centre."""
    s = 2 * r + 1
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    px = img.load()
    for y in range(s):
        for x in range(s):
            d = math.hypot(x - r, y - r)
            if d <= r + 0.35:
                px[x, y] = BUBBLE_RIM if d > r - 0.75 else BUBBLE_FILL
    if r == 1:  # a plus sign: too small for a ring
        for x, y in ((0, 0), (2, 0), (0, 2), (2, 2)):
            px[x, y] = (0, 0, 0, 0)
        px[1, 1] = BUBBLE_FILL
    else:
        px[r - r // 2, r - r // 2] = BUBBLE_HI
    return img


def bubble_pop(k):
    """Frame k (0, 1) of a bubble bursting: four specks flying out from the middle of a 9x9."""
    img = Image.new("RGBA", (9, 9), (0, 0, 0, 0))
    px, d = img.load(), 2 + 2 * k
    for dx, dy in ((-d, 0), (d, 0), (0, -d), (0, d)):
        px[4 + dx, 4 + dy] = (225, 248, 255, 200 - 90 * k)
    return img


def bubbles():
    """Art/Bubbles/bubble_<r> and pop_<k> (see the module notes); returns them for the sheet."""
    d = os.path.join(ART, "Bubbles")
    os.makedirs(d, exist_ok=True)
    out = [("bubble_%d" % r, bubble(r)) for r in (1, 2, 3, 4)] + [("pop_%d" % k, bubble_pop(k)) for k in (0, 1)]
    for name, img in out:
        img.save(os.path.join(d, name + ".png"))
    return out


def underwater():
    """Art/Underwater/<name>, its blurred copy Art/UnderwaterBlur/<name>, Art/Bubbles, and out/underwater_sheet.png
    (each at 2x, the bubbles at 6x)."""
    d, db = os.path.join(ART, "Underwater"), os.path.join(ART, "UnderwaterBlur")
    os.makedirs(d, exist_ok=True)
    os.makedirs(db, exist_ok=True)
    imgs = []
    for name, fn in SCENES.items():
        img = finish(fn(random.Random(name)))
        img.save(os.path.join(d, name + ".png"))
        img.filter(ImageFilter.GaussianBlur(BLUR)).save(os.path.join(db, name + ".png"))
        imgs.append((name, img))
    pad = 18
    bubs = bubbles()
    sheet = Image.new("RGBA", (pad + 2 * (W * 2 + pad), 60 + 3 * (H * 2 + 30) + 90), hexc("#12100e"))
    dr = ImageDraw.Draw(sheet)
    dr.text((pad, 16), "Fishing underwater backdrops (at 2x)", font=font(22, True), fill=hexc("#d9ad55"))
    for i, (name, img) in enumerate(imgs):
        x, y = pad + (i % 2) * (W * 2 + pad), 60 + (i // 2) * (H * 2 + 30)
        sheet.alpha_composite(img.resize((W * 2, H * 2), Image.NEAREST), (x, y))
        dr.text((x, y + H * 2 + 6), name, font=font(13), fill=hexc("#a8977e"))
    bx, by = pad, 60 + 3 * (H * 2 + 30)
    for name, img in bubs:  # on the coast water, so the light rims show
        cell = Image.new("RGBA", (11, 11), hexc("#1f6f8f"))
        cell.alpha_composite(img, ((11 - img.width) // 2, (11 - img.height) // 2))
        sheet.alpha_composite(cell.resize((66, 66), Image.NEAREST), (bx, by))
        dr.text((bx, by + 70), name, font=font(13), fill=hexc("#a8977e"))
        bx += 90
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "underwater_sheet.png")
    sheet.save(path)
    print(path)
