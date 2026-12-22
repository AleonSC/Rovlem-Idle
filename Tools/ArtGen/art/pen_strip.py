"""Husbandry's living pen strip (PenScene.cs; mockups/pen-strip): the open pen's slots as paddocks, your animals living in
them, on Farming's strip (art/farm_strip.py: the same 2x pixels, path, sky and light).
- fx(): each pen's own place along the valley, "farmstrip_pen_<pen>_living_<look>" (FarmStripSky.ShowLand): the farmyard,
  the hill pasture, the open range and the nursery. A still plus small loops where something moves.
- build(): Art/PenStrip: every animal's moves (<animal>: the strip MOVES lays out; <animal>_dirt: the mud on it, frame for
  frame, faded in as it gets dirty), a trough per feed (empty to heaped), straw, the nest, the rails and lantern between
  two paddocks, flies, hearts and z's, the wish bubble and the plates' icons.
Only + - * / sqrt floor on numpy (as living_looks.py), so the art check matches on any CPU."""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw

from . import farm_chores as fc
from . import farm_strip as fs
from .core import ART
from .husbandry import ANIMALS, RARE_ANIMALS

W, H, N, FPS, TAU = fs.W, fs.H, fs.N, fs.FPS, math.tau
INK = (24, 16, 12, 255)
MASH = dict(potato=(196, 150, 86), onion=(214, 158, 82), cabbage=(122, 180, 80), wheat=(232, 194, 96), pumpkin=(232, 128, 44), starwheat=(150, 190, 240))
# An animal's strip, in this order (PenScene.cs Moves must match): stand 0-3, walk 4-9, eat 10-17, sleep 18-19, sad 20-23.
MOVES = (("stand", 4), ("walk", 6), ("eat", 8), ("sleep", 2), ("sad", 4))


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3])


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
        far_beast(d, x, y, (240, 236, 226), (66, 56, 58), int((t + i * 0.37) % 1 < 0.4))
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
        far_beast(d, 160 + i * 51 + i * i % 13, 40 + i % 3, (106, 70, 50), (62, 42, 36), int((t + i * 0.29) % 1 < 0.5))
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
    for i in range(26):  # petals: each takes two loops to fall, and a second one is a loop behind it
        for p in ((t + i * 0.137) % 1 / 2, (t + i * 0.137) % 1 / 2 + 0.5):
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


def light(near, spec, look):
    """An unlit place (RGBA, the sky see-through) lit for the look: the low sun or moon, its lamps and windows."""
    _, _, _, lamps, windows = spec
    _, amb, (sx, sc, strength), on = fs.LOOKS[look]
    px = np.asarray(near).astype(np.float64)
    light = np.array(amb) + np.array(sc) * strength * np.clip(1 - fs._dist(sx, 26, 1.6) / 420, 0, 1)[..., None]
    for lx, ly, reach in lamps:
        g = np.clip(1 - fs._dist(lx, ly) / reach, 0, 1)[..., None]
        light = light + np.array((1.0, 0.66, 0.3)) * on * 0.85 * g * g
    lit = px[..., :3] * light
    if on > 0.3:
        for x0, y0, x1, y1 in windows:
            lit[y0:y1 + 1, x0:x1 + 1] = (255, 214, 120)
    out = np.dstack([fs._dither(lit), px[..., 3].astype(np.uint8)])
    out[out[..., 3] == 0] = 0
    return Image.fromarray(out, "RGBA")


def _place(pen, land, grass, t):
    place = PLACES[pen][0]
    near = land.copy()
    place(near, ImageDraw.Draw(near), t)
    near.alpha_composite(grass)
    if pen == "small":  # the pond's near bank and what stands on the grass
        front = Image.new("RGBA", (W, H))
        place(front, ImageDraw.Draw(front), t)
        near.alpha_composite(front.crop((0, 48, W, 53)), (0, 48))
    return near


def loops(land_id, spec, nears):
    """Spec name -> its BackdropFx loops for one place: its unlit frames (nears) in every look."""
    out = {}
    for look in fs.LOOKS:
        frames = [light(n, spec, look) for n in nears]
        a = np.stack([np.asarray(f) for f in frames])
        moving = (a.max(axis=0) != a.min(axis=0)).any(axis=2)
        still = a[0].copy()
        still[a[..., 3].min(axis=0) == 0] = 0  # where the sky ever shows through, only the loops draw
        name = "%s_%s" % (land_id, look)
        made = [(name, 0, 0, FPS, [Image.fromarray(still, "RGBA")])]
        made += [("%s_%d" % (name, i), b[0], b[1], FPS, [f.crop(b) for f in frames]) for i, b in enumerate(fc._boxes(moving))]
        out["%s_living_%s" % (land_id, look)] = {"scene_w": W, "scene_h": H, "loops": made}
    return out


def fx():
    """Spec name -> its BackdropFx loops, as farm_chores.fx()."""
    out = {}
    for pen, spec in PLACES.items():
        land, grass = fs.land(*spec[1], 5000), ground(spec[2])  # 5000: the farm's own buildings stay out of sight
        out.update(loops("farmstrip_pen_" + pen, spec, [_place(pen, land, grass, i / N) for i in range(N)]))
    return out


# ---------------------------------------------------------------- what stands in a paddock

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


def trough(feed, level):
    """level: 0 (empty) to 4 (heaped)."""
    im = Image.new("RGBA", (26, 14))
    d = ImageDraw.Draw(im)
    if level:
        c = MASH[feed]
        h = level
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


def _nest():
    im = Image.new("RGBA", (34, 13))
    im.alpha_composite(straw(34), (0, 3))
    im.alpha_composite(straw(26), (4, 0))
    return im


def _glow():
    """The divider's lantern, lit: white-hot glass and a warm pool (faded in with the lamps)."""
    y, x = np.mgrid[0:52, 0:52].astype(np.float64)
    g = np.clip(1 - np.sqrt((x - 25.5) ** 2 + (y - 25.5) ** 2) / 25, 0, 1)
    g = np.floor(g * g * 8) / 8  # stepped, as the dithered light
    a = np.zeros((52, 52, 4), np.uint8)
    a[..., :3] = (255, 176, 84)
    a[..., 3] = (g * 130).astype(np.uint8)
    a[24:27, 25:27] = (255, 226, 140, 255)
    a[a[..., 3] == 0] = 0
    return Image.fromarray(a, "RGBA")


# ---------------------------------------------------------------- the animals

def ink_shadow(a):
    """Rows the ground shadow fills (it stays put while the animal hops)."""
    m = np.zeros(a.shape[:2], bool)
    m[41:] = (a[41:, :, 3] > 0) & (a[41:, :, :3].astype(int).sum(axis=2) < 70)
    return m


def _pose(a, base, act, i):
    """One frame (48x48 array, facing left) of the animal's own standing sprite, moved."""
    out = np.zeros_like(a)
    if act == "walk":
        if base == "rabbit":  # a hop, its shadow left on the ground
            sh = ink_shadow(a)
            out[sh] = a[sh]
            b = a.copy()
            b[sh] = 0
            b = np.roll(b, -(0, 2, 4, 4, 2, 0)[i], axis=0)
            out[b[..., 3] > 0] = b[b[..., 3] > 0]
            return out
        s = 1 if i < 3 else -1  # front and back legs swing against each other
        out[37:, :18] = np.roll(a[37:], s, axis=1)[:, :18]
        out[37:, 18:] = np.roll(a[37:], -s, axis=1)[:, 18:]
        body = np.roll(a[:38], -(i in (1, 4)), axis=0)
        m = body[..., 3] > 0
        out[:38][m] = body[m]
        return out
    if act in ("eat", "sad"):  # the head goes down: the front of the sprite slides, more towards the nose
        depth = (3, 6, 7, 6, 7, 6, 7, 4)[i] if act == "eat" else 3
        if base in ("rabbit", "pig"):
            depth = min(depth, 3)
        out[:] = a
        out[:41, :15] = 0
        for x in range(15):
            dy = int(math.floor(depth * (15 - x) / 15 + 0.5))
            n = np.zeros((48, 4), a.dtype)
            n[dy:41 + dy] = a[:41, x]
            n[45:] = 0
            m = n[:, 3] > 0
            out[m, x] = n[m]
        return out
    if act == "sleep":  # legs tucked under
        cut = 38 if base in ("rabbit", "duck", "hen") else 36
        sh = ink_shadow(a)
        out[sh] = a[sh]
        body, n = a[:cut + 1], 43 - cut
        m = body[..., 3] > 0
        out[n:n + cut + 1][m] = body[m]
        return out
    return a


def _muddy(a):
    """The sprite with mud flecked over its lower half."""
    a, r = a.copy(), random.Random(3)
    rgb = a[..., :3].astype(int).sum(axis=2)
    ys, xs = np.nonzero((a[..., 3] > 0) & (rgb > 90) & (np.mgrid[0:48, 0:48][0] > 26))
    for _ in range(9):
        i = r.randrange(len(ys))
        for dy, dx in ((0, 0), (0, 1), (1, 0), (1, 1)):
            y, x = min(47, ys[i] + dy), min(47, xs[i] + dx)
            if a[y, x, 3] and rgb[y, x] > 90:
                a[y, x, :3] = (112, 78, 48)
    return a


def animal_strips(kind):
    """(the animal's strip, the mud on it frame for frame), from its _idle clip."""
    src = Image.open(os.path.join(ART, "Anim", kind + "_idle.png")).convert("RGBA")
    base = kind.split("_")[-1]
    clean, dirt = [], []
    for act, n in MOVES:
        for i in range(n):
            k = i % 4 if act in ("stand", "sad", "sleep") else 0
            a = np.asarray(src.crop((k * 48, 0, k * 48 + 48, 48)))
            p, q = _pose(a, base, act, i), _pose(_muddy(a), base, act, i)
            mud = np.where((p != q).any(axis=2)[..., None], q, 0).astype(np.uint8)
            clean.append(np.array(p))
            dirt.append(mud)
    return Image.fromarray(np.hstack(clean), "RGBA"), Image.fromarray(np.hstack(dirt), "RGBA")


# ---------------------------------------------------------------- loops over an animal, plates and bubbles

def _loop(n, draw):
    im = Image.new("RGBA", (48 * n, 48))
    for i in range(n):
        f = Image.new("RGBA", (48, 48))
        draw(ImageDraw.Draw(f), i / n)
        im.alpha_composite(f, (i * 48, 0))
    return im


def _flies(d, t):  # about the body's middle (18, 19)
    for q in range(3):
        a = (t + q / 3) * TAU
        d.point((int(18 + math.cos(a) * 13), int(19 + math.sin(a * 2 + q) * 6)), fill=(30, 24, 22, 255))


def _hearts(d, t):
    if t < 0.6:
        heart(d, int(11 + 2 * math.sin(t * 9)), int(14 - t * 14), (255, 112, 142))


def _zzz(d, t):
    for z in range(2):
        p = (t + z) / 2
        x, y = 4 + int(p * 5), int(19 - p * 14)
        d.line([(x, y), (x + 3, y), (x, y + 3), (x + 3, y + 3)], fill=(214, 224, 250))


def _icon(k):
    im = Image.new("RGBA", (16, 16))
    d = ImageDraw.Draw(im)
    if k == "play":  # the feather wand
        d.line((2, 13, 9, 4), fill=INK, width=3)
        d.line((2, 13, 9, 4), fill=(166, 112, 66))
        d.line((9, 4, 12, 8), fill=(110, 96, 84))
        d.polygon([(11, 7), (15, 9), (14, 14), (11, 11)], fill=(214, 72, 72), outline=INK)
    else:  # the brush
        d.rectangle((2, 4, 13, 7), fill=(176, 118, 70), outline=INK)
        d.line((3, 5, 12, 5), fill=(214, 156, 100))
        for x in range(3, 13):
            d.line((x, 8, x, 11 + x % 2), fill=(236, 220, 172) if x % 2 else (198, 176, 124))
    return im


def _heart_icon(c):
    im = Image.new("RGBA", (9, 9))
    d = ImageDraw.Draw(im)
    for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        heart(d, 4 + ox, 4 + oy, INK)
    heart(d, 4, 4, c)
    return im


def _bubble():
    im = Image.new("RGBA", (26, 30))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 25, 24), fill=(244, 234, 212), outline=INK)
    d.polygon([(9, 24), (17, 24), (13, 29)], fill=INK)
    d.polygon([(11, 23), (15, 23), (13, 27)], fill=(244, 234, 212))
    return im


def build():
    """Writes Art/PenStrip (after anim.py has drawn the animals' own clips)."""
    d = os.path.join(ART, "PenStrip")
    os.makedirs(d, exist_ok=True)
    for old in os.listdir(d):  # all generated: clear renamed ones
        if old.endswith(".png"):
            os.remove(os.path.join(d, old))
    out = {}
    for kind in list(ANIMALS) + list(RARE_ANIMALS):
        out[kind], out[kind + "_dirt"] = animal_strips(kind)
    for feed in MASH:
        im = Image.new("RGBA", (26 * 5, 14))
        for level in range(5):
            im.alpha_composite(trough(feed, level), (26 * level, 0))
        out["trough_" + feed] = im
    post = Image.new("RGBA", (6, 34))
    whole = Image.new("RGBA", (12, H))
    divider(ImageDraw.Draw(whole), 2)
    post.alpha_composite(whole.crop((0, 34, 6, 68)))
    out.update(divider=post, lantern=_glow(), straw=straw(56), straw_small=straw(40), nest=_nest(), nest_front=straw(30),
               flies=_loop(24, _flies), hearts=_loop(48, _hearts), zzz=_loop(24, _zzz), bubble=_bubble(),
               play=_icon("play"), groom=_icon("groom"), heart=_heart_icon((255, 112, 142)), heart_low=_heart_icon((222, 150, 90)))
    for name, img in out.items():
        img.save(os.path.join(d, name + ".png"))
    return len(out)
