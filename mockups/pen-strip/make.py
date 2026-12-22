"""Mockup: Husbandry's living pen strip, in the farm strips' style (Farming's plot strip, art/farm_strip.py): the pen you
have open below, its slots as paddocks with your animals living in them, at the same 2x pixels and time of day.
Run: python3 mockups/pen-strip/make.py   (Pillow, numpy). About 15 s."""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(OUT, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))
from art import farm_strip as fs  # noqa: E402
from art import farm_chores as fc  # noqa: E402

ART = os.path.join(ROOT, "Assets", "Resources", "Art")
W, H, TAU, N = fs.W, fs.H, math.tau, 96  # 8 s at 12 fps
CX, FY, INK = W // 2, 15, (24, 16, 12, 255)  # FY: the top of a 48px frame (feet at 59)
GOLD, GOLD_DK, DEEP, TEXT, DIM = (217, 173, 85), (138, 106, 44), (13, 11, 9), (239, 227, 204), (150, 138, 118)
NEED = [(217, 173, 85), (240, 130, 170), (96, 170, 220)]  # fed, fun, clean, as on the slot cards
RED = (226, 88, 70)
TINT = {"night": (168, 180, 220), "dawn": (243, 220, 216), "day": (255, 255, 255), "dusk": (230, 184, 176)}
FEED = dict(hen="potato", duck="onion", rabbit="cabbage", goat="cabbage", sheep="wheat", pig="pumpkin", cow="wheat", yak="pumpkin", bison="starwheat")
MASH = dict(potato=(196, 150, 86), onion=(214, 158, 82), cabbage=(122, 180, 80), wheat=(232, 194, 96), pumpkin=(232, 128, 44), starwheat=(150, 190, 240))
GIVES = dict(hen=("egg", 4), duck=("egg", 6), rabbit=("wool", 6), goat=("milk", 8), sheep=("wool", 18), pig=("truffle", 2),
             cow=("milk", 20), yak=("wool", 30), bison=("wool", 24), golden_hen=("egg", 8))
_c = {}


def art(p):
    if p not in _c:
        _c[p] = Image.open(os.path.join(ART, p + ".png")).convert("RGBA")
    return _c[p]


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3])


def font(px):
    return ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", px)


# ---------------------------------------------------------------- the four places

def rail_fence(d, y=45, c=(150, 104, 68)):
    fc.post_fence(d, y, c)


def stone_wall(d):
    r = random.Random(4)
    d.rectangle((0, 41, W, 49), fill=(104, 104, 104))
    for row in range(3):
        x = -r.randint(0, 5)
        while x < W:
            w = r.randint(4, 8)
            c = shade((156, 154, 146), r.uniform(0.82, 1.12))
            d.rectangle((x, 41 + row * 3, x + w - 2, 42 + row * 3), fill=c)
            d.line((x, 41 + row * 3, x + w - 2, 41 + row * 3), fill=shade(c, 1.12))
            x += w
    for x in range(0, W, 5):  # cope stones and moss
        d.rectangle((x, 39 - x % 2, x + 3, 40), fill=shade((168, 166, 156), 0.9 + (x * 7 % 5) * 0.05))
        if x % 35 == 0:
            d.line((x, 40, x + 6, 40), fill=(104, 142, 72))


def picket(d):
    d.rectangle((0, 43, W, 44), fill=(206, 198, 182))
    d.rectangle((0, 47, W, 47), fill=(186, 178, 164))
    for x in range(2, W, 5):
        d.rectangle((x, 41, x + 2, 49), fill=(238, 232, 218))
        d.point((x + 1, 40), fill=(238, 232, 218))
        d.line((x + 2, 42, x + 2, 49), fill=(184, 174, 160))


def far_beast(d, x, y, c, legs, k):
    d.rectangle((x, y - 4, x + 7, y - 2), fill=c)
    d.rectangle((x - 2, y - 5 + k, x, y - 3 + k), fill=legs)
    for i in (1, 6):
        d.line((x + i, y - 1, x + i, y), fill=legs)


def bird_house(d, x):  # the henhouse, on legs with a ramp
    d.rectangle((x + 2, 38, x + 3, 49), fill=(92, 60, 42))
    d.rectangle((x + 27, 38, x + 28, 49), fill=(92, 60, 42))
    d.rectangle((x, 20, x + 30, 38), fill=(196, 78, 56))
    for i in range(3, 30, 4):
        d.line((x + i, 20, x + i, 38), fill=(164, 60, 46))
    d.polygon([(x - 4, 21), (x + 5, 11), (x + 25, 11), (x + 34, 21)], fill=(110, 82, 62))
    for i in range(3):
        d.line((x + 3 - i * 3, 13 + i * 3, x + 27 + i * 3, 13 + i * 3), fill=(146, 112, 80))
    d.rectangle((x + 4, 27, x + 11, 37), fill=(240, 226, 204))
    d.rectangle((x + 5, 28, x + 10, 37), fill=(58, 36, 32))
    d.rectangle((x + 17, 26, x + 25, 32), fill=(240, 226, 204))
    d.rectangle((x + 18, 27, x + 24, 31), fill=(70, 62, 66))
    d.polygon([(x + 5, 38), (x + 10, 38), (x - 3, 50), (x - 8, 50)], fill=(168, 120, 76))
    for i in range(5):
        d.line((x + 4 - i * 3, 40 + i * 2, x + 8 - i * 3, 40 + i * 2), fill=(112, 76, 50))


def yard(im, d, t):
    bird_house(d, 322)
    # duck pond, in front of the rails
    d.ellipse((446, 37, 528, 51), fill=(70, 128, 158))
    d.ellipse((449, 38, 525, 48), fill=(96, 172, 204))
    for i in range(6):
        x = 456 + i * 11 + int(2 * math.sin(t * TAU + i))
        d.line((x, 40 + i * 3 % 7, x + 4, 40 + i * 3 % 7), fill=(200, 232, 240))
    for x in (446, 449, 522, 525, 528):
        d.line((x, 46, x + (x % 3) - 1, 32 + x % 4), fill=(76, 124, 56))
        d.rectangle((x - 1, 32 + x % 4, x, 35 + x % 4), fill=(122, 76, 44))
    # hutches
    for k, y in ((0, 27), (1, 38)):
        d.rectangle((624, y, 656, y + 9), fill=(176, 126, 80))
        for i in range(2):
            d.rectangle((626 + i * 16, y + 2, 638 + i * 16, y + 8), fill=(64, 46, 38))
            for q in range(0, 12, 3):
                d.line((626 + q + i * 16, y + 2, 626 + q + i * 16, y + 8), fill=(150, 146, 138))
    d.polygon([(620, 27), (625, 22), (655, 22), (660, 27)], fill=(92, 118, 84))
    d.rectangle((625, 47, 627, 50), fill=(92, 60, 42))
    d.rectangle((653, 47, 655, 50), fill=(92, 60, 42))
    fc.hay(d, 668, 49)
    fc.hay(d, 300, 49, 13, 8)
    rail = Image.new("RGBA", (W, H))
    rail_fence(ImageDraw.Draw(rail))
    ImageDraw.Draw(rail).rectangle((444, 0, 530, 60), fill=(0, 0, 0, 0))
    ImageDraw.Draw(rail).rectangle((312, 0, 356, 60), fill=(0, 0, 0, 0))
    ImageDraw.Draw(rail).rectangle((620, 0, 660, 60), fill=(0, 0, 0, 0))
    im.alpha_composite(rail)


def hills(im, d, t):
    for x in range(W):  # steep downs
        y = int(24 - 8 * math.sin(x / 70.0 + 0.6) - 3 * math.sin(x / 27.0))
        for yy in range(y, 44):
            c = (122, 168, 82) if (x + yy * 2) // 40 % 2 else (110, 156, 76)
            d.point((x, yy), fill=shade(c, 1.16) if yy == y else shade(c, 1 - (yy - y) * 0.006))
    r = random.Random(8)
    for i in range(16):
        x = 150 + i * 42 + r.randint(-9, 9)
        y = int(24 - 8 * math.sin(x / 70.0 + 0.6) - 3 * math.sin(x / 27.0)) + r.randint(5, 9)
        far_beast(d, x, y, (240, 236, 226), (66, 56, 58), int((t * 2 + i * 0.37) % 1 < 0.4))
    # the shepherd's hut
    x = 462
    d.rectangle((x, 24, x + 42, 42), fill=(168, 162, 150))
    for i in range(22):
        a, b = x + (i * 17) % 38, 25 + (i * 5) % 16
        d.rectangle((a, b, a + 4, b + 1), fill=shade((186, 180, 166), 0.85 + i % 4 * 0.08))
    d.polygon([(x - 4, 25), (x + 5, 13), (x + 37, 13), (x + 46, 25)], fill=(142, 112, 66))
    for i in range(0, 46, 3):
        d.line((x + 4 + i * 0.75, 14, x - 2 + i, 24), fill=(182, 148, 88))
    d.rectangle((x + 30, 7, x + 35, 16), fill=(142, 136, 128))
    d.rectangle((x + 6, 29, x + 12, 42), fill=(92, 58, 42))
    d.rectangle((x + 22, 29, x + 30, 35), fill=(70, 62, 66))
    # wind-bent thorn and hay rack
    d.line((336, 42, 332, 24), fill=(84, 60, 44), width=3)
    for a, b, q in ((322, 20, 9), (333, 15, 10), (344, 19, 8), (350, 23, 5)):
        d.ellipse((a - q, b - q * 0.6, a + q, b + q * 0.6), fill=(66, 112, 58))
        d.ellipse((a - q, b - q * 0.6, a + q * 0.4, b + q * 0.1), fill=(98, 146, 70))
    stone_wall(d)


def ranch(im, d, t):
    for i, (px, h) in enumerate(((180, 26), (262, 31), (352, 25), (440, 33), (532, 27), (610, 32), (700, 28), (790, 31))):
        for y in range(h):  # snowy mountains, lit from the left
            w = y * 1.45 + math.sin(y * 1.3 + i) * 1.5
            yy = 36 - h + y
            snow = y < 7 + (i % 3)
            d.line((px - w, yy, px, yy), fill=(236, 242, 246) if snow else (138, 156, 178))
            d.line((px, yy, px + w, yy), fill=(188, 204, 224) if snow else (106, 124, 152))
    for x in range(W):  # the range
        y = int(35 + 1.5 * math.sin(x / 60.0))
        d.line((x, y, x, 50), fill=(206, 176, 92))
        d.point((x, y), fill=(230, 204, 124))
        if x % 3 == 0:
            d.line((x, y + 3 + x % 5, x, y + 5 + x % 5), fill=(180, 146, 72))
    for i in range(13):
        far_beast(d, 160 + i * 51 + i * i % 13, 40 + i % 3, (106, 70, 50), (62, 42, 36), int((t * 2 + i * 0.29) % 1 < 0.5))
    # the great barn
    x = 452
    d.rectangle((x, 20, x + 62, 49), fill=(186, 58, 46))
    for i in range(3, 62, 4):
        d.line((x + i, 20, x + i, 49), fill=(158, 46, 40))
    d.polygon([(x - 5, 21), (x + 6, 9), (x + 31, 2), (x + 56, 9), (x + 67, 21)], fill=(92, 52, 46))
    d.line([(x - 5, 21), (x + 6, 9), (x + 31, 2), (x + 56, 9), (x + 67, 21)], fill=(238, 226, 206))
    d.rectangle((x + 26, 9, x + 36, 16), fill=(238, 226, 206))
    d.rectangle((x + 27, 10, x + 35, 16), fill=(66, 38, 34))
    d.rectangle((x + 18, 25, x + 44, 49), fill=(238, 226, 206))
    d.rectangle((x + 20, 27, x + 42, 49), fill=(150, 42, 38))
    for a in (x + 20, x + 32):
        d.line((a, 27, a + 10, 49), fill=(238, 226, 206))
        d.line((a + 10, 27, a, 49), fill=(238, 226, 206))
    # wind pump
    x = 333
    for a in (-7, 7):
        d.line((x + a, 49, x, 14), fill=(120, 110, 104))
    for y in (22, 30, 38):
        d.line((x - (y - 14) * 0.2, y, x + (y - 14) * 0.2, y), fill=(120, 110, 104))
    for k in range(8):
        a = k * TAU / 8 + t * TAU / 4
        d.line((x, 13, x + math.cos(a) * 9, 13 + math.sin(a) * 9), fill=(226, 222, 212) if k % 2 else (190, 70, 54), width=2)
    d.polygon([(x + 3, 13), (x + 14, 9), (x + 14, 16)], fill=(190, 70, 54))
    # ranch gate
    for a in (620, 660):
        d.rectangle((a, 14, a + 3, 49), fill=(112, 76, 50))
        d.line((a, 14, a, 49), fill=(156, 110, 72))
    d.rectangle((614, 12, 669, 15), fill=(134, 92, 58))
    d.line((614, 12, 669, 12), fill=(176, 126, 80))
    d.rectangle((631, 17, 652, 25), fill=(156, 110, 72))
    d.arc((637, 17, 646, 26), 160, 20, fill=(236, 222, 196))
    fc.hay(d, 696, 49, 18, 10)
    fc.hay(d, 380, 49, 16, 10)
    fence = Image.new("RGBA", (W, H))
    rail_fence(ImageDraw.Draw(fence), 45, (134, 94, 62))
    ImageDraw.Draw(fence).rectangle((452, 0, 514, 60), fill=(0, 0, 0, 0))
    im.alpha_composite(fence)


def nursery(im, d, t):
    r = random.Random(6)
    for i in range(24):  # blossom orchard
        x, b, q = 120 + i * 31 + r.randint(-5, 5), 42 + i % 2 * 3, r.randint(8, 11)
        if 440 < x < 520:
            continue
        d.rectangle((x - 1, b - 16, x + 1, b + 5), fill=(98, 68, 58))
        for a, e, c in ((0, 0, (218, 128, 156)), (-2, -2, (242, 170, 190)), (-4, -4, (255, 212, 220))):
            z = q + a
            d.ellipse((x - z + a / 2, b - 24 - z * 0.7 + 4 + e / 2, x + z + a / 2, b - 24 + z * 0.7 + 4 + e / 2), fill=c)
    x = 450  # the nursery
    d.rectangle((x, 22, x + 60, 49), fill=(232, 214, 184))
    for i in (0, 19, 40, 59):
        d.rectangle((x + i, 22, x + i + 1, 49), fill=(122, 80, 54))
    d.rectangle((x, 34, x + 60, 35), fill=(122, 80, 54))
    d.polygon([(x - 5, 23), (x + 8, 8), (x + 52, 8), (x + 65, 23)], fill=(160, 82, 64))
    for i in range(4):
        d.line((x + 6 - i * 3, 11 + i * 3, x + 54 + i * 3, 11 + i * 3), fill=(194, 110, 82))
    d.rectangle((x + 22, 26, x + 38, 49), fill=(122, 80, 54))
    d.rectangle((x + 24, 28, x + 36, 49), fill=(92, 56, 44))
    for a in (x + 6, x + 46):
        d.rectangle((a, 25, a + 8, 32), fill=(104, 128, 140))
        d.line((a + 4, 25, a + 4, 32), fill=(122, 80, 54))
    heart(d, x + 30, 15, (255, 190, 200))
    picket(d)
    for i in range(26):  # petals
        p = (t + i * 0.137) % 1
        d.point((int(140 + (i * 61) % 660 + p * 22 + 3 * math.sin(p * 9)), int(16 + p * 42)), fill=(255, 206, 216))


def heart(d, x, y, c):
    d.rectangle((x - 2, y - 1, x + 2, y), fill=c)
    d.point([(x - 2, y - 2), (x - 1, y - 2), (x + 1, y - 2), (x + 2, y - 2), (x - 1, y + 1), (x, y + 1), (x + 1, y + 1), (x, y + 2)], fill=c)


#         place, land (seed, phase), ground tint, lamps (x, y, reach), windows
PLACES = {
    "small": (yard, (21, 300), (1, 1, 1), [(343, 29, 30), (333, 32, 22)], [(340, 27, 346, 31)]),
    "medium": (hills, (33, 700), (0.98, 1.04, 0.96), [(488, 32, 34)], [(484, 29, 492, 35)]),
    "large": (ranch, (5, 90), (1.30, 1.06, 0.86), [(483, 13, 34)], [(479, 10, 487, 16)]),
    "breeding": (nursery, (47, 1200), (1.0, 1.05, 1.0), [(460, 28, 34), (500, 28, 34)], [(456, 25, 459, 32), (461, 25, 464, 32), (496, 25, 499, 32), (501, 25, 504, 32)]),
}


def ground(k):
    a = np.asarray(fs.GROUND).astype(np.float64)
    a[..., :3] = np.clip(a[..., :3] * np.array(k), 0, 255)
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def back(pen, look, t, posts):
    """The lit place. posts: x of the dividers between paddocks (a lantern hangs on each)."""
    place, (seed, phase), gk, lamps, windows = PLACES[pen]
    key = (pen, "land")
    if key not in _c:
        _c[key] = (fs.land(seed, phase, 5000), ground(gk))
    near = _c[key][0].copy()
    place(near, ImageDraw.Draw(near), t)
    near.alpha_composite(_c[key][1])
    if pen == "small":  # the pond's near bank and what stands on the grass
        front = Image.new("RGBA", (W, H))
        yard(front, ImageDraw.Draw(front), t)
        near.alpha_composite(front.crop((0, 48, W, 53)), (0, 48))
    d = ImageDraw.Draw(near)
    for x in posts:
        divider(d, x)
    stops, amb, _, on = fs.LOOKS[look]
    _, _, (_, sc, strength), _ = fs.LOOKS[look]
    ox, oy = CX + 78, 24 if look in ("dawn", "dusk") else 11
    sky = fs._sky(look).astype(np.float64)
    glow = np.clip(1 - fs._dist(ox, oy) / 40, 0, 1)[..., None] * (0.25 if look == "night" else 0.6)
    sky += (np.array((255, 246, 214)) - sky) * glow
    im = Image.fromarray(sky.astype(np.uint8), "RGB").convert("RGBA")
    ImageDraw.Draw(im).ellipse((ox - 5, oy - 5, ox + 5, oy + 5), fill=(255, 250, 224) if look != "night" else (226, 232, 246))
    if look == "night":
        im.alpha_composite(art("FarmStrip/stars_0"))
    cl = {"night": (74, 90, 136), "dawn": (255, 226, 210), "day": (255, 255, 250), "dusk": (255, 190, 150)}[look]
    im.paste(Image.new("RGBA", (W, H), cl + (255,)), (0, 0), art("FarmStrip/clouds_light").getchannel("A"))
    px = np.asarray(near).astype(np.float64)
    light = np.array(amb) + np.array(sc) * strength * np.clip(1 - fs._dist(ox, 26, 1.6) / 420, 0, 1)[..., None]
    flick = 1 + 0.06 * math.sin(t * TAU * 5)
    for lx, ly, rad in lamps + [(x, 44, 26) for x in posts]:
        g = np.clip(1 - fs._dist(lx, ly) / rad, 0, 1)[..., None]
        light = light + np.array((1.0, 0.66, 0.3)) * on * 0.85 * flick * g * g
    lit = px[..., :3] * light
    if on > 0.3:
        for x0, y0, x1, y1 in windows:
            lit[y0:y1 + 1, x0:x1 + 1] = (255, 214, 120)
        for x in posts:
            lit[43:46, x:x + 2] = (255, 226, 140)
    lit = fs._dither(lit)
    base = np.where(px[..., 3:] > 0, lit, np.asarray(im)[..., :3])
    return Image.fromarray(base.astype(np.uint8), "RGB").convert("RGBA")


def divider(d, x):
    """Rails running from the back fence to the path, parting two paddocks, with a lantern on the back post."""
    for (y0, y1, c) in ((46, 52, (150, 104, 68)), (50, 57, (134, 90, 58))):
        d.line((x, y0, x + 1, y1), fill=c, width=2)
    for y, h in ((49, 9), (55, 10), (61, 11)):
        k = (y - 49) // 6
        d.rectangle((x - 1, y - h, x + 1 + k // 2, y), fill=(150, 104, 68))
        d.line((x + 1 + k // 2, y - h, x + 1 + k // 2, y), fill=(92, 60, 42))
        d.line((x - 1, y - h, x + k // 2, y - h), fill=(196, 148, 100))
    d.rectangle((x - 1, 42, x + 2, 46), fill=(58, 44, 38))
    d.rectangle((x, 43, x + 1, 45), fill=(190, 160, 110))


# ---------------------------------------------------------------- the animals

def ink_shadow(a):
    """Rows the ground shadow fills (it stays put while the animal hops)."""
    m = np.zeros(a.shape[:2], bool)
    m[41:] = (a[41:, :, 3] > 0) & (a[41:, :, :3].astype(int).sum(axis=2) < 70)
    return m


def beast(kind, act, f, dirty=0, sad=False, flip=False):
    """The game's own sprite, moved: stand, walk, eat, sleep. 48x48, facing left (flip: right)."""
    src = art("Anim/%s_idle" % kind)
    k = (f // 5) % 4 if act != "sleep" else (f // 12) % 2
    a = np.asarray(src.crop((k * 48, 0, k * 48 + 48, 48))).copy()
    base = kind.split("_")[-1]
    if dirty:
        r = random.Random(3)
        ys, xs = np.nonzero((a[..., 3] > 0) & (a[..., :3].astype(int).sum(axis=2) > 90) & (np.mgrid[0:48, 0:48][0] > 26))
        for _ in range(int(9 * dirty)):
            i = r.randrange(len(ys))
            for dy, dx in ((0, 0), (0, 1), (1, 0), (1, 1)):
                y, x = min(47, ys[i] + dy), min(47, xs[i] + dx)
                if a[y, x, 3] and int(a[y, x, :3].astype(int).sum()) > 90:
                    a[y, x, :3] = (112, 78, 48)
    out = np.zeros_like(a)
    if act == "walk":
        sh = ink_shadow(a)
        p = f % 6
        if base in ("rabbit",):
            up = (0, 2, 4, 4, 2, 0)[p]
            out[sh] = a[sh]
            b = a.copy()
            b[sh] = 0
            b = np.roll(b, -up, axis=0)
            out[b[..., 3] > 0] = b[b[..., 3] > 0]
        else:
            s = 1 if p < 3 else -1
            legs = a[37:].copy()
            mid = 18
            out[37:, :mid] = np.roll(legs, s, axis=1)[:, :mid]
            out[37:, mid:] = np.roll(legs, -s, axis=1)[:, mid:]
            up = 1 if p in (1, 4) else 0
            body = np.roll(a[:38], -up, axis=0)
            m = body[..., 3] > 0
            out[:38][m] = body[m]
    elif act == "eat" or sad:  # the head goes down: the front of the sprite slides, more towards the nose
        depth = (3, 6, 7, 6, 7, 6, 7, 4)[(f // 3) % 8] if act == "eat" else 3
        if base in ("rabbit", "pig"):
            depth = min(depth, 3)
        sh = ink_shadow(a)
        out[:] = a
        out[:41, :15] = 0
        for x in range(15):
            dy = round(depth * (15 - x) / 15)
            col = a[:41, x]
            n = np.zeros((48, 4), a.dtype)
            n[dy:41 + dy] = col
            n[45:] = 0
            m = n[:, 3] > 0
            out[m, x] = n[m]
        del sh
    elif act == "sleep":  # legs tucked under
        sh = ink_shadow(a)
        cut = 36 if base not in ("rabbit", "duck", "hen") else 38
        body = a[:cut + 1]
        n = 43 - cut
        out[sh] = a[sh]
        m = body[..., 3] > 0
        out[n:n + cut + 1][m] = body[m]
    else:
        out = a
    im = Image.fromarray(out, "RGBA")
    if flip:  # turn about the body's middle (x 18), not the frame's
        im = Image.fromarray(np.roll(np.asarray(im)[:, ::-1], -11, axis=1).copy(), "RGBA")
    return im


def trough(feed, full):
    im = Image.new("RGBA", (26, 14))
    d = ImageDraw.Draw(im)
    if full > 0.05:
        c = MASH[feed]
        h = 1 + round(full * 3)
        for x in range(3, 23):
            q = h - (x < 5 or x > 20) + (x * 5 % 3 == 0)
            d.line((x, 6 - q, x, 6), fill=shade(c, 0.85 + (x * 7 % 4) * 0.1))
    d.polygon([(1, 5), (24, 5), (22, 11), (3, 11)], fill=(150, 104, 66))
    d.line((1, 5, 24, 5), fill=(196, 146, 96))
    d.line((3, 8, 22, 8), fill=(116, 78, 50))
    for x in (4, 20):
        d.rectangle((x, 10, x + 1, 13), fill=(98, 64, 44))
    a = np.asarray(im).copy()
    m = a[..., 3] > 0
    p = np.pad(m, 1)
    near = (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~m
    a[near] = INK
    return Image.fromarray(a, "RGBA")


def straw(w=44):
    im = Image.new("RGBA", (w, 9))
    d, r = ImageDraw.Draw(im), random.Random(w)
    for _ in range(w * 3):
        a = r.random() * TAU
        q = math.sqrt(r.random())
        x, y = w / 2 + math.cos(a) * q * (w / 2 - 4), 4 + math.sin(a) * q * 3
        d.line((x, y, x + r.randint(2, 4), y + r.randint(-1, 1)), fill=r.choice([(226, 188, 96), (198, 154, 72), (244, 214, 132)]))
    return im


def tinted(im, look):
    a = np.asarray(im).astype(np.float64)
    a[..., :3] *= np.array(TINT[look]) / 255
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def life(f, seed, reach, trough_at):
    """Where the animal is and what it does at frame f: potters about its paddock, eats at its trough, looks round."""
    f = (f + seed * 29) % N
    a, b = -reach, trough_at
    #      until, from, to, act
    for end, x0, x1, act in ((12, a, a, "eat"), (20, a, a, "stand"), (44, a, b, "walk"), (66, b, b, "eat"), (72, b, b, "stand"), (96, b, a, "walk")):
        if f < end:
            start = {12: 0, 20: 12, 44: 20, 66: 44, 72: 66, 96: 72}[end]
            return round(x0 + (x1 - x0) * (f - start) / (end - start)), act, x1 > x0 or (x0 == b and act != "walk")
    return a, "stand", False


# ---------------------------------------------------------------- the bar

def A(kind, fed=80, fun=80, clean=80, tend=None):
    return dict(kind=kind, needs=(fed, fun, clean), tend=tend)


def bar(w, pen, slots, look="day", f=0, S=2, note=None, harvest=None, baby=None):
    """slots: A(...), "empty" or a lock text. harvest: the frame the produce pops at. note: the caption."""
    aw, narrow = w // 2, w < 700
    left, n = (W - aw) // 2, len(slots)
    lead = 0 if narrow else 6
    sw = (aw - lead) / n
    mids = [round(lead + sw * (i + 0.5)) for i in range(n)]
    posts = [round(lead + sw * i) + left for i in range(1, n)] if n > 2 else []
    im = back(pen, look, (f % N) / N, posts).crop((left, 0, left + aw, H))
    d = ImageDraw.Draw(im)

    def put(s, x, y):
        x, y = int(x), int(y)
        im.alpha_composite(s, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))
    over, heads = [], []
    for i, s in enumerate(slots):
        m = mids[i]
        if isinstance(s, str):
            if s == "empty":
                put(tinted(straw(), look), m - 22, 51)
                if not narrow:
                    put(tinted(trough("wheat", 0), look), m + 34, 46)
            else:
                put(tinted(art("FarmStrip/plot_locked"), look), m - 18, FY)
            heads.append(m)
            continue
        kind, needs = s["kind"], s["needs"]
        base = kind.split("_")[-1]
        feed = FEED[{"ram": "sheep"}.get(base, base)]
        low = min(range(3), key=lambda q: needs[q])
        sad = needs[low] < 35
        put(tinted(straw(40 if narrow else 56), look), m - (20 if narrow else 44), 52)
        if not narrow:
            put(tinted(trough(feed, needs[0] / 100), look), m + 34, 46)
        dirty = max(0, (60 - needs[2]) / 60)
        if s["tend"]:
            verb = s["tend"]
            step = f % 24
            i7 = 0 if step < 8 else 1 if step < 11 else 2 if step < 14 else 3 if step < 18 else 4 if step < 19 else 5 if step < 22 else 6
            worker = art("Anim/player_" + verb).crop((i7 * 48, 0, i7 * 48 + 48, 48))
            dx, act, flip = (4 if narrow else 0), ("eat" if verb == "feed" and (step < 8 or step > 20) else "stand"), False
            animal = beast(kind, "walk" if verb == "play" and 17 < step < 23 else act, f, dirty)
            wx = m + dx - 18 - (22 if not narrow else 17)
            put(tinted(worker, look), wx, FY)
        elif look == "night":
            dx, act, flip = (-8 if not narrow else 0), "sleep", False
            animal = beast(kind, act, f, dirty)
            for z in range(2):
                p = (f / 48 + z / 2) % 1
                zx, zy = m + dx - 14 + int(p * 5), int(34 - p * 14)
                d.line([(zx, zy), (zx + 3, zy), (zx, zy + 3), (zx + 3, zy + 3)], fill=(214, 224, 250))
        elif sad:
            dx, act, flip = (-6 if not narrow else 0), "stand", False
            animal = beast(kind, act, f, dirty, sad=True)
        else:
            dx, act, flip = life(f, i + 1, 4 if narrow else 30, 4 if narrow else 16)
            animal = beast(kind, act, f, dirty, flip=flip)
        put(tinted(animal, look), m + dx - 18, FY)
        d = ImageDraw.Draw(im)
        heads.append(m + dx)
        if dirty > 0.5:  # flies
            for q in range(3):
                a = f / 9 + q * 2.1
                d.point((int(m + dx + math.cos(a) * 13), int(34 + math.sin(a * 1.7) * 6)), fill=(30, 24, 22))
        if min(needs) >= 85 and look != "night":
            p = ((f + i * 31) % 48) / 48
            if p < 0.6:
                heart(d, int(m + dx - 8 + 2 * math.sin(p * 9)), int(28 - p * 14), (255, 112, 142))
        if sad and not s["tend"]:
            over.append((m + dx - 9, low, feed))
    if baby and n == 2:  # the nest between the pair
        mid = aw // 2
        put(tinted(straw(34), look), mid - 17, 53)
        put(tinted(straw(26), look), mid - 13, 50)
        if harvest is not None and f >= harvest:
            b = beast(baby, "stand", f)
            bx = b.getbbox()
            b = b.crop(bx).resize(((bx[2] - bx[0]) // 2, (bx[3] - bx[1]) // 2), Image.NEAREST)
            put(tinted(b, look), mid - b.width // 2, 57 - b.height)
        else:
            d = ImageDraw.Draw(im)
            y = 40 + round(math.sin(f / 48 * TAU))
            heart(d, mid, y, (255, 112, 142))
            put(tinted(straw(30), look), mid - 15, 52)
    im = im.convert("RGB").resize((w * S, 144 * S), Image.NEAREST)
    d = ImageDraw.Draw(im, "RGBA")
    # what an unhappy animal wants, over its head
    for hx, low, feed in over if harvest is None or not harvest <= f < harvest + 22 else []:
        x, y = (hx * 2 - 13) * S, (31 + round(1.5 * math.sin(f / 24 * TAU))) * S
        d.rectangle((x, y, x + 26 * S, y + 24 * S), fill=(244, 234, 212), outline=INK[:3], width=S)
        d.polygon([(x + 9 * S, y + 24 * S), (x + 17 * S, y + 24 * S), (x + 13 * S, y + 30 * S)], fill=INK[:3])
        d.polygon([(x + 11 * S, y + 23 * S), (x + 15 * S, y + 23 * S), (x + 13 * S, y + 27 * S)], fill=(244, 234, 212))
        ic = care_icon(low, feed, 20 * S)
        im.paste(ic, (x + 3 * S, y + 2 * S), ic)
    for i, s in enumerate(slots):
        plate(im, d, mids[i] * 2, min(116, sw * 2 - 4), s, S, f, narrow)
    # caption
    note = note or ("Harvest in 4m 12s", "\u00d70.%02d" % happiness(slots))
    f11 = font(11 * S)
    tw = d.textlength(note[0].upper(), font=f11) + (d.textlength("  " + note[1], font=f11) if note[1] else 0) + 34 * S
    x1 = (w - 10) * S if not narrow else 8 * S + tw
    y0 = (10 if not narrow else 6) * S
    d.rectangle((x1 - tw, y0, x1, y0 + 24 * S), fill=DEEP, outline=GOLD_DK, width=S)
    gx, gy = x1 - tw + 13 * S, y0 + 12 * S
    d.polygon([(gx - 4 * S, gy), (gx, gy - 4 * S), (gx + 4 * S, gy), (gx, gy + 4 * S)], fill=GOLD)
    d.text((gx + 11 * S, y0 + 5 * S), note[0].upper(), font=f11, fill=TEXT)
    if note[1]:
        d.text((x1 - 10 * S, y0 + 5 * S), note[1], font=f11, fill=(243, 205, 117), anchor="ra")
    if harvest is not None and harvest <= f < harvest + 22:
        k = f - harvest
        share = happiness(slots) / 100
        pops = []
        if baby and n == 2:
            pops = [(aw // 2, baby, 1)]
        else:
            pops = [(heads[i], GIVES[s["kind"]][0], max(1, int(GIVES[s["kind"]][1] * share * (1 + 0.1 * sum(v >= 100 for v in s["needs"]))))) for i, s in enumerate(slots) if isinstance(s, dict)]
        for i, (hx, it, q) in enumerate(pops):
            kk = k - i * 2
            if kk < 0:
                continue
            y = int((46 - min(kk, 10) * 2.4) * S)
            ic = art("Items/" + it).resize((28 * S, 28 * S), Image.NEAREST)
            im.paste(ic, (int((hx * 2 - 30) * S), y), ic)
            d.text(((hx * 2) * S, y + 4 * S), "+%d" % q, font=font(18 * S), fill=(243, 205, 117), stroke_width=S, stroke_fill=(20, 14, 10))
    return framed(im, S)


def happiness(slots):
    v = [sum(s["needs"]) / 3 for s in slots if isinstance(s, dict)]
    return min(99, round(sum(v) / len(v))) if v else 0


def care_icon(k, feed, px):
    if k == 0:
        return art("Items/" + feed).resize((px, px), Image.NEAREST)
    im = Image.new("RGBA", (16, 16))
    d = ImageDraw.Draw(im)
    if k == 1:  # the feather wand
        d.line((2, 13, 9, 4), fill=INK, width=3)
        d.line((2, 13, 9, 4), fill=(166, 112, 66))
        d.line((9, 4, 12, 8), fill=(110, 96, 84))
        d.polygon([(11, 7), (15, 9), (14, 14), (11, 11)], fill=(214, 72, 72), outline=INK)
    else:  # the brush
        d.rectangle((2, 4, 13, 7), fill=(176, 118, 70), outline=INK)
        d.line((3, 5, 12, 5), fill=(214, 156, 100))
        for x in range(3, 13):
            d.line((x, 8, x, 11 + x % 2), fill=(236, 220, 172) if x % 2 else (198, 176, 124))
    return im.resize((px, px), Image.NEAREST)


def plate(im, d, cx, pw, s, S, f, narrow):
    x0, y0, x1, y1 = [int(v * S) for v in (cx - pw / 2, 120, cx + pw / 2, 140)]
    f11, icon, bg, edge, fg, fill = font(11 * S), None, DEEP, GOLD_DK, TEXT, None
    segs = None
    if s == "empty":
        tx, bg, edge, fg = "ANIMAL", (30, 44, 24), (110, 160, 84), (150, 208, 116)
        icon = art("Ui/icon_plus").resize((14 * S, 14 * S), Image.NEAREST)
        icon = Image.composite(Image.new("RGBA", icon.size, fg + (255,)), Image.new("RGBA", icon.size), icon.getchannel("A"))
    elif isinstance(s, str):
        tx, edge, fg = s, (90, 78, 62), DIM
        icon = art("Ui/lock").resize((16 * S, 16 * S), Image.NEAREST)
    else:
        needs = s["needs"]
        segs, low = needs, min(range(3), key=lambda q: needs[q])
        feed = FEED[s["kind"].split("_")[-1]]
        hap = round(sum(needs) / 3)
        if s["tend"]:
            q = ("feed", "play", "groom").index(s["tend"])
            v = min(100, int(needs[q] + (f // 24) * 3))
            segs = tuple(v if j == q else needs[j] for j in range(3))
            tx = (("FEEDING", "PLAYING", "GROOMING")[q] if not narrow else "") + " %d%%" % v
            tx, icon, edge, fg = tx.strip(), care_icon(q, feed, 16 * S), GOLD, (243, 205, 117)
        elif min(needs) >= 100:
            tx, bg, edge, fg, segs = "MAXED", GOLD, (246, 222, 160), (36, 26, 12), None
        elif needs[low] < 35:
            tx, bg, edge, fg = ("FEED", "PLAY", "GROOM")[low], (30, 44, 24), (110, 160, 84), (150, 208, 116)
            icon = care_icon(low, feed, 16 * S)
        else:
            tx = "%d%%" % hap
            h = Image.new("RGBA", (9, 8))
            hd = ImageDraw.Draw(h)
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                heart(hd, 4 + ox, 3 + oy, INK)
            heart(hd, 4, 3, (255, 112, 142) if hap >= 60 else (222, 150, 90))
            icon = h.resize((18 * S, 16 * S), Image.NEAREST)
    d.rectangle((x0, y0, x1, y1), fill=bg, outline=edge, width=S)
    ty = y0 + (3 if segs else 4) * S
    tw = d.textlength(tx, font=f11) + (icon.width + 4 * S if icon else 0)
    gx = int((x0 + x1) / 2 - tw / 2)
    if icon:
        im.paste(icon, (gx, int(ty + 6.5 * S - icon.height / 2)), icon)
        gx += icon.width + 4 * S
    d.text((gx, ty), tx, font=f11, fill=fg)
    if segs:  # fed, fun, clean
        g, a = 2 * S, x0 + 3 * S
        q = (x1 - x0 - 6 * S - 2 * g) / 3
        for j, v in enumerate(segs):
            sx = a + j * (q + g)
            d.rectangle((sx, y1 - 4 * S, sx + q, y1 - 2 * S), fill=(52, 44, 36))
            d.rectangle((sx, y1 - 4 * S, sx + max(S, q * v / 100), y1 - 2 * S), fill=RED if v < 35 else NEED[j])


def framed(im, S):
    w, h = im.size
    o = Image.new("RGB", (w + 12 * S, h + 12 * S), (28, 24, 21))
    d = ImageDraw.Draw(o)
    d.rectangle((0, 0, o.width - 1, o.height - 1), outline=GOLD, width=S)
    d.rectangle((3 * S, 3 * S, o.width - 1 - 3 * S, o.height - 1 - 3 * S), outline=(90, 75, 60), width=S)
    o.paste(im, (6 * S, 6 * S))
    return o


def today(w, kind, verb, S=2):
    """Today's scene as WorkScene lays it out while you tend: 3x sprites on the barn wall, only that animal."""
    im = Image.new("RGBA", (w, 144))
    bg = art("Anim/bg_husbandry").resize((384, 144), Image.NEAREST)
    for x in range(0, w, 384):
        im.paste(bg, (x, 0))
    x = (w - 210) // 2
    for n, i, ox in (("Anim/player_" + verb, 2, 0), ("Anim/%s_idle" % kind, 0, 66)):
        im.alpha_composite(art(n).crop((i * 48, 0, i * 48 + 48, 48)).resize((144, 144), Image.NEAREST), (x + ox, -8))
    d = ImageDraw.Draw(im)
    d.rectangle((x + 8, 135, x + 76, 142), fill=(27, 21, 16), outline=(0, 0, 0))
    d.rectangle((x + 9, 136, x + 50, 141), fill=GOLD)
    return framed(im.convert("RGB").resize((w * S, 144 * S), Image.NEAREST), S)


def sheet(rows, path, S=2, cols=1):
    cw, ch = rows[0][1].size
    n = (len(rows) + cols - 1) // cols
    o = Image.new("RGB", (24 * S + cols * (cw + 24 * S), 16 * S + n * (ch + 34 * S)), (18, 16, 14))
    d = ImageDraw.Draw(o)
    for i, (title, im) in enumerate(rows):
        x, y = 24 * S + i % cols * (cw + 24 * S), 12 * S + i // cols * (ch + 34 * S)
        d.text((x, y), title.upper(), font=font(12 * S), fill=GOLD)
        o.paste(im, (x, y + 20 * S))
    o.save(os.path.join(OUT, path), optimize=True)


START = [A("hen", 58, 72, 80, "feed"), "Lv 5", "Lv 12", "Lv 20"]
SMALL = [A("hen", 58, 72, 80, "feed"), A("duck", 90, 88, 92), A("rabbit", 74, 22, 70), A("golden_hen", 100, 100, 100)]
MEDIUM = [A("goat", 82, 76, 64), A("pig", 70, 66, 14), A("sheep", 78, 52, 60, "play"), "empty"]
LARGE = [A("cow", 95, 90, 88), A("yak", 16, 60, 74), A("bison", 80, 74, 66), A("cow", 72, 60, 55, "groom")]
BREED = [A("rabbit", 92, 90, 88), A("rabbit", 95, 86, 90)]
BABY = ("Baby 35% \u00b7 rare 2%", "4M 12S")


def main():
    sheet([("Today \u00b7 only the animal you tend", today(1250, "hen", "feed")),
           ("New \u00b7 your first hen (the other slots are staked out)", bar(1250, "small", START, "day", 40)),
           ("New \u00b7 a full small pen", bar(1250, "small", SMALL, "day", 40))], "1-before-after.png")
    sheet([("Small pen \u00b7 the farmyard", bar(1250, "small", SMALL, "day", 64)),
           ("Medium pen \u00b7 the hill pasture \u00b7 dawn", bar(1250, "medium", MEDIUM, "dawn", 43)),
           ("Large pen \u00b7 the open range \u00b7 dusk", bar(1250, "large", LARGE, "dusk", 46)),
           ("Breeding pen \u00b7 the nursery", bar(1250, "breeding", BREED, "day", 30, note=BABY, baby="rabbit")),
           ("Night \u00b7 they sleep", bar(1250, "large", [A("cow", 95, 90, 88), A("yak", 66, 60, 74), A("bison", 80, 74, 66), A("cow", 72, 60, 55)], "night", 20))],
          "2-every-pen.png")
    now = ("Harvested", "\u00d70.%02d" % happiness(SMALL))
    sheet([("Harvest", bar(1250, "small", SMALL, "day", 80, note=now, harvest=66)),
           ("A baby", bar(1250, "breeding", BREED, "dusk", 80, note=("A baby rabbit", ""), harvest=66, baby="rabbit"))], "3-harvest.png")
    sheet([("Small pen", bar(374, "small", SMALL, "day", 40)), ("Medium pen", bar(374, "medium", MEDIUM, "dawn", 43)),
           ("Large pen", bar(374, "large", LARGE, "dusk", 46)), ("Breeding pen", bar(374, "breeding", BREED, "day", 30, note=BABY, baby="rabbit"))],
          "4-phone.png", cols=2)
    frames = []
    for f in range(N):
        cap = ("Harvested", now[1]) if f >= 66 else ("Harvest in %ds" % (6 - f // 12), now[1])
        ims = [bar(900, "small", SMALL, "day", f, 1, cap, 66), bar(900, "medium", MEDIUM, "dawn", f, 1),
               bar(900, "large", LARGE, "dusk", f, 1), bar(900, "breeding", BREED, "day", f, 1, BABY if f < 66 else ("A baby rabbit", ""), 66, "rabbit")]
        o = Image.new("RGB", (ims[0].width, sum(i.height + 8 for i in ims) - 8), (18, 16, 14))
        y = 0
        for i in ims:
            o.paste(i, (0, y))
            y += i.height + 8
        frames.append(o)
    pal = frames[70].quantize(255)
    out = [x.quantize(palette=pal, dither=Image.Dither.NONE) for x in frames]
    out[0].save(os.path.join(OUT, "5-moving.gif"), save_all=True, append_images=out[1:], duration=80, loop=0)


if __name__ == "__main__":
    main()
