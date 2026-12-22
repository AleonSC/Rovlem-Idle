"""Mockup: the work-scene bar for Farming's seven chores, in the plot strip's style (Tools/ArtGen art/farm_strip.py): the
same living farm at 2x pixels, but each chore has its own place and its own motion (today all seven swing a hoe).

Each lane is one worker and what they work, 7 poses like every worker verb (ready, raise, raise, high, swing, impact,
recover), wound up by the action's progress and landed when it completes.
Run: python3 mockups/farm-chores/make.py   (Pillow + numpy). About a minute.
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(OUT, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))
import anim  # noqa: E402
from art import farm_strip as fs  # noqa: E402

ART = os.path.join(ROOT, "Assets", "Resources", "Art")
W, H, TAU, N = fs.W, fs.H, math.tau, 36  # 36 frames at 12 fps: one action
CX = W // 2
INK = (24, 16, 12, 255)
WHO = ["player", "worker2", "worker3", "worker4", "worker5"]
CHORES = [("pull_weeds", "Pulling Weeds", "weeds"), ("sift_weeds", "Sift Weeds", "potato_seed"), ("till_soil", "Tilling Soil", "coins"),
          ("gather_water", "Gathering Water", "coins"), ("plant_seeds", "Planting Seeds", "coins"),
          ("mend_fences", "Mending Fences", "coins"), ("pick_vegetables", "Picking Vegetables", "cabbage")]
TINT = {"night": (168, 180, 220), "dawn": (243, 220, 216), "day": (255, 255, 255), "dusk": (230, 184, 176)}
_cache = {}


def art(p):
    if p not in _cache:
        _cache[p] = Image.open(os.path.join(ART, p + ".png")).convert("RGBA")
    return _cache[p]


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3])


def outline(im):
    """A 1px dark edge round everything drawn, like the game's sprites."""
    a = np.asarray(im).copy()
    m = a[..., 3] > 0
    p = np.pad(m, 1)
    near = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    a[near & ~m] = INK
    return Image.fromarray(a, "RGBA")


# ---------------------------------------------------------------- the places

def weed(d, x, y, h, r, c=(104, 154, 62)):
    for k in range(r.randint(2, 4)):
        lean = r.randint(-3, 3)
        d.line((x + k - 1, y, x + k - 1 + lean, y - h + r.randint(0, 3)), fill=shade(c, r.choice((0.75, 1, 1.2))))


def hay(d, x, y, w=15, h=9):
    d.rectangle((x, y - h, x + w, y), fill=(214, 172, 84))
    d.rectangle((x, y - h, x + w, y - h + 1), fill=(240, 208, 124))
    for i in range(2, h, 3):
        d.line((x + 1, y - h + i, x + w - 1, y - h + i), fill=(186, 142, 62))
    for i in (4, w - 4):
        d.line((x + i, y - h, x + i, y), fill=(140, 92, 48))


def crate(d, x, y, cols, w=14, r=None):
    r = r or random.Random(x)
    for i in range(6):
        cx, c = x + 2 + i * (w - 4) // 5, r.choice(cols)
        d.ellipse((cx - 2, y - 11 - i % 2, cx + 2, y - 7 - i % 2), fill=c)
        d.point((cx - 1, y - 10 - i % 2), fill=shade(c, 1.35))
    d.rectangle((x, y - 7, x + w, y), fill=(168, 118, 72))
    for i in (0, 3, 6):
        d.line((x, y - 7 + i, x + w, y - 7 + i), fill=(200, 150, 96) if i == 0 else (126, 84, 52))
    d.line((x, y - 7, x, y), fill=(110, 72, 46))
    d.line((x + w, y - 7, x + w, y), fill=(110, 72, 46))


def sack(d, x, y, c=(206, 180, 134)):
    d.ellipse((x, y - 10, x + 10, y), fill=c)
    d.rectangle((x + 1, y - 4, x + 9, y), fill=c)
    d.polygon([(x + 3, y - 9), (x + 2, y - 13), (x + 8, y - 13), (x + 7, y - 9)], fill=shade(c, 0.9))
    d.line((x + 3, y - 9, x + 7, y - 9), fill=(120, 80, 48))
    d.line((x + 9, y - 7, x + 9, y - 1), fill=shade(c, 0.75))


def barrow(d, x, y, heap):
    for i in range(10):
        d.line((x + 5 + i, y - 8, x + 3 + i + (i % 3), y - 13 - (i * 7) % 5), fill=shade(heap, 0.8 + 0.1 * (i % 5)))
    d.polygon([(x + 2, y - 9), (x + 18, y - 9), (x + 15, y - 3), (x + 5, y - 3)], fill=(150, 72, 52))
    d.line((x + 2, y - 9, x + 18, y - 9), fill=(196, 104, 76))
    d.line((x - 5, y - 7, x + 5, y - 5), fill=(122, 82, 50))
    d.line((x + 4, y - 3, x + 3, y), fill=(122, 82, 50))
    d.ellipse((x + 14, y - 5, x + 19, y), fill=(70, 56, 50))
    d.point((x + 17, y - 2), fill=(180, 170, 160))


def rows(d, y0, y1, a, b, step=13):
    """A field in furrows running to the horizon."""
    for y in range(y0, y1):
        k = (y - y0 + 6) / (y1 - y0 + 6)
        for x in range(W):
            u = (x - CX) / k / step
            d.point((x, y), fill=a if (u % 1) < 0.55 else b)


def post_fence(d, y=45, c=(150, 104, 68), gap=()):
    for x in range(6, W, 18):
        if any(a < x < b for a, b in gap):
            continue
        for yy, k in ((y - 3, 1.0), (y + 1, 0.9)):
            if not any(a < x + 9 < b for a, b in gap):
                d.line((x, yy, x + 18, yy), fill=shade(c, k))
                d.line((x, yy + 1, x + 18, yy + 1), fill=shade(c, 0.6))
        d.rectangle((x, y - 6, x + 2, 49), fill=c)
        d.line((x + 2, y - 6, x + 2, 49), fill=shade(c, 0.62))


def paste(im, name, x, y, tint=None):
    s = art(name)
    im.alpha_composite(s, (int(x), int(y)))


def place_weeds(im, d, t):
    r = random.Random(3)
    rows(d, 38, 49, (112, 78, 50), (92, 62, 42))
    for x in range(0, W, 5):
        weed(d, x + r.randint(0, 3), 49, r.randint(5, 12), r)
        if r.random() < 0.22:
            c = r.choice([(176, 112, 206), (246, 208, 84), (240, 236, 224)])
            y = 49 - r.randint(9, 14)
            d.line((x, 49, x, y), fill=(86, 128, 56))
            d.rectangle((x - 1, y - 1, x + 1, y), fill=c)
    for x in (CX - 238, CX + 52, CX + 262):
        barrow(d, x, 53, (120, 168, 70))
    x = CX - 120  # a potting shed
    d.rectangle((x, 26, x + 30, 49), fill=(138, 112, 88))
    for i in range(0, 31, 5):
        d.line((x + i, 26, x + i, 49), fill=(112, 88, 70))
    d.polygon([(x - 4, 27), (x + 8, 16), (x + 34, 21), (x + 34, 27)], fill=(98, 118, 108))
    d.line((x + 8, 16, x + 34, 21), fill=(140, 162, 148))
    d.rectangle((x + 5, 34, x + 13, 49), fill=(86, 62, 50))
    d.rectangle((x + 18, 31, x + 25, 37), fill=(190, 214, 214))
    d.line((x + 21, 31, x + 21, 37), fill=(112, 88, 70))


def place_sift(im, d, t):
    post_fence(d)
    for x in (CX - 300, CX - 34, CX + 210):  # the threshing yard: bales, sacks
        hay(d, x, 50)
        hay(d, x + 16, 50)
        hay(d, x + 8, 41)
    for x in (CX - 214, CX + 62, CX + 140, CX + 290):
        sack(d, x, 51)
        sack(d, x + 9, 52, (188, 160, 118))
    x = CX - 178  # the barn's end wall, close by
    d.rectangle((x, 14, x + 60, 50), fill=(170, 54, 44))
    for i in range(0, 61, 4):
        d.line((x + i, 14, x + i, 50), fill=(146, 44, 38))
    d.polygon([(x - 5, 15), (x + 6, 3), (x + 30, -5), (x + 54, 3), (x + 65, 15)], fill=(104, 54, 46))
    d.line((x - 5, 15, x + 65, 15), fill=(232, 218, 198))
    d.rectangle((x + 17, 24, x + 43, 50), fill=(58, 34, 32))
    d.rectangle((x + 17, 24, x + 43, 25), fill=(232, 218, 198))
    d.line((x + 17, 24, x + 17, 50), fill=(232, 218, 198))
    d.line((x + 43, 24, x + 43, 50), fill=(232, 218, 198))
    hay(d, x + 22, 50, 15, 8)
    for i, x in enumerate((CX - 80, CX + 30, CX + 120, CX + 186, CX - 250)):  # hens after the seeds
        peck = (t * 3 + i * 0.3) % 1 < 0.4
        paste(im, "Farm/chicken_%s_%s" % ("l" if i % 2 else "r", "peck" if peck else "stand"), x, 47)


def place_till(im, d, t):
    rows(d, 33, 50, (128, 84, 54), (98, 62, 42), 15)
    d.line((0, 33, W, 33), fill=(146, 176, 84))
    r = random.Random(8)
    for i in range(16):  # stones turned up
        x, y = r.randrange(W), r.randint(42, 50)
        d.rectangle((x, y, x + r.randint(1, 3), y + 1), fill=(156, 146, 134))
    for i, x in enumerate((CX - 120, CX - 90, CX + 132, CX + 170)):  # crows after the worms
        y = 44 + i % 2 * 3 + (1 if (t * 4 + i * 0.4) % 1 < 0.3 else 0)
        d.rectangle((x, y, x + 4, y + 2), fill=(38, 36, 50))
        d.point((x + 5, y), fill=(38, 36, 50))
        d.point((x + 6, y + (y + i) % 2), fill=(222, 176, 74))
        d.line((x + 2, y + 3, x + 2, y + 4), fill=(222, 176, 74))


def place_water(im, d, t):
    post_fence(d, gap=((CX - 308, CX - 122), (CX + 88, CX + 308)))
    for px0, px1 in ((CX - 300, CX - 130), (CX + 96, CX + 300)):  # ponds
        for y in range(40, 52):
            k = math.sqrt(max(0, 1 - ((y - 46) / 6.2) ** 2))
            m, h = (px0 + px1) / 2, (px1 - px0) / 2 * (0.55 + 0.45 * k) if k else 0
            if h:
                d.line((m - h - 2, y, m + h + 2, y), fill=(74, 112, 58))
                d.line((m - h, y, m + h, y), fill=(76, 142, 184) if y > 43 else (120, 184, 210))
        r = random.Random(px0)
        for i in range(16):
            x, y, ph = r.randint(px0 + 24, px1 - 30), r.randint(43, 50), r.random()
            b = math.sin(((t + ph) % 1) * math.pi)
            if b > 0.35:
                d.line((x, y, x + int(b * 6), y), fill=(214, 240, 246))
        for i in range(12):  # reeds
            x = px0 + r.randint(0, 22) if i % 2 else px1 - r.randint(0, 22)
            h = r.randint(8, 14)
            d.line((x, 50, x + (1 if math.sin(t * TAU + i) > 0.3 else 0), 50 - h), fill=(94, 142, 66))
            if i % 3 == 0:
                d.rectangle((x, 49 - h, x + 1, 52 - h), fill=(122, 78, 48))
        x = px0 + 60 + int(6 * math.sin(t * TAU))  # a duck
        d.rectangle((x, 45, x + 6, 47), fill=(240, 236, 224))
        d.rectangle((x + 5, 42, x + 7, 45), fill=(52, 122, 82))
        d.point((x + 8, 44), fill=(232, 164, 60))
        d.line((x - 1, 48, x + 8, 48), fill=(196, 226, 236))
    x = CX - 86  # a willow
    d.polygon([(x, 50), (x + 2, 24), (x + 7, 24), (x + 9, 50)], fill=(108, 78, 54))
    r = random.Random(2)
    d.ellipse((x - 17, 6, x + 26, 28), fill=(96, 142, 70))
    d.ellipse((x - 12, 6, x + 16, 20), fill=(126, 170, 84))
    for i in range(26):
        sx = x - 18 + i * 1.75
        sw = math.sin(t * TAU + i * 0.5)
        e = r.randint(32, 45)
        d.line((sx, 18, sx + sw, e), fill=r.choice([(110, 158, 74), (88, 134, 64), (138, 182, 92)]))
    for x in (CX - 28, CX + 62, CX + 320):  # pails waiting
        for k in (0, 9):
            d.polygon([(x + k, 45), (x + k + 7, 45), (x + k + 6, 52), (x + k + 1, 52)], fill=(158, 110, 68))
            d.line((x + k, 45, x + k + 7, 45), fill=(120, 184, 216))
            d.line((x + k, 48, x + k + 7, 48), fill=(112, 116, 124))


def place_plant(im, d, t):
    rows(d, 34, 50, (118, 78, 50), (92, 60, 40), 14)
    d.line((0, 34, W, 34), fill=(146, 176, 84))
    for j, y in enumerate((37, 40, 44, 49)):  # sown rows coming up, nearer ones bigger
        k = (y - 34 + 6) / 22
        n = int(W / (14 * k)) + 2
        for i in range(-n // 2, n // 2):
            x = int(CX + (i + 0.78) * 14 * k)
            c = (134, 190, 82) if (i + j) % 3 else (108, 164, 68)
            d.point((x, y), fill=c)
            if j > 0:
                d.point((x - 1, y - 1), fill=c)
                d.point((x + 1, y - 1), fill=c)
            if j > 2:
                d.line((x - 2, y - 2, x - 1, y - 1), fill=c)
                d.line((x + 2, y - 2, x + 1, y - 1), fill=c)
    f = int(t * 12) % 12
    for x in (CX - 250, CX + 60):
        paste(im, "Farm/scarecrow_%02d" % f, x, 5)
    for x in (CX - 120, CX + 116):
        sack(d, x, 51)
        sack(d, x + 10, 52, (190, 160, 116))
        d.polygon([(x + 24, 46), (x + 36, 46), (x + 34, 52), (x + 26, 52)], fill=(176, 126, 74))
        d.line((x + 24, 46, x + 36, 46), fill=(232, 212, 160))


def place_fence(im, d, t):
    d.rectangle((0, 38, W, 50), fill=(108, 156, 68))
    r = random.Random(11)
    for i in range(420):
        x, y = r.randrange(W), r.randint(38, 49)
        d.point((x, y), fill=r.choice([(130, 178, 80), (88, 134, 58)]))
    for i, x in enumerate((CX - 190, CX + 96, CX + 214)):  # the herd that got out
        g = (t + i * 0.33) % 1
        paste(im, "Farm/cow_graze_%d" % (int(t * 6 + i) % 2) if g < 0.7 else "Farm/cow_look", x, 32)
    for i, x in enumerate((CX - 74, CX - 48, CX + 40, CX + 290, CX - 276)):  # sheep
        y = 35 + i % 3 * 2
        d.rectangle((x + 2, y + 6, x + 2, y + 8), fill=(62, 50, 48))
        d.rectangle((x + 8, y + 6, x + 8, y + 8), fill=(62, 50, 48))
        d.ellipse((x, y, x + 11, y + 7), fill=(238, 232, 218))
        d.line((x + 1, y + 6, x + 9, y + 6), fill=(204, 196, 184))
        hy = y + (3 if (t * 2 + i * 0.4) % 1 < 0.5 else 1)
        d.rectangle((x + 10, hy, x + 13, hy + 2), fill=(72, 58, 56))
    gaps = [(CX + a, CX + a + 44) for a in (-262, -30, 150)]
    post_fence(d, 45, (166, 116, 74), gaps)
    for a, b in gaps:  # the broken stretches, planks ready beside them
        d.line((a - 2, 42, a + 12, 49), fill=(150, 104, 66), width=2)
        d.line((b - 8, 49, b + 4, 44), fill=(150, 104, 66), width=2)
        for k in range(4):
            d.rectangle((a + 14 + k, 49 - k * 2, a + 34 - k, 50 - k * 2), fill=shade((204, 156, 100), 1 - k % 2 * 0.15))


def place_pick(im, d, t):
    rows(d, 36, 50, (118, 78, 50), (94, 62, 42), 15)
    for j, y in enumerate((38, 41, 45, 50)):  # rows of cabbages and pumpkins
        k = (y - 36 + 6) / 20
        s = max(1, round(3.4 * k))
        for i in range(-int(W / (15 * k)) // 2 - 1, int(W / (15 * k)) // 2 + 2):
            x = int(CX + (i + 0.78) * 15 * k)
            c = (232, 134, 46) if i % 4 == 0 else (128, 188, 92)
            d.ellipse((x - s, y - s * 1.5, x + s, y), fill=shade(c, 0.8))
            d.ellipse((x - s, y - s * 1.5, x + s - 1, y - 1), fill=c)
            d.point((x - 1, y - s), fill=shade(c, 1.3))
    x = CX - 60  # a glasshouse
    d.rectangle((x, 24, x + 62, 44), fill=(166, 208, 206))
    d.polygon([(x - 2, 24), (x + 10, 12), (x + 52, 12), (x + 64, 24)], fill=(194, 228, 222))
    for i in range(0, 63, 9):
        d.line((x + i, 24, x + i, 44), fill=(236, 240, 232))
        d.line((x + i, 24, x + 10 + i * 0.68, 12), fill=(236, 240, 232))
        d.ellipse((x + i + 2, 33, x + i + 7, 42), fill=(96, 152, 82))
        d.point((x + i + 4, 35), fill=(220, 70, 54))
    d.line((x, 24, x + 62, 24), fill=(236, 240, 232))
    d.rectangle((x - 1, 43, x + 63, 45), fill=(152, 100, 78))
    for x in (CX - 290, CX - 160, CX + 60, CX + 190, CX + 310):  # bean poles
        for k in range(4):
            d.line((x + k * 7, 49, x + 4 + k * 6, 21), fill=(150, 112, 70))
            for y in range(24, 47, 3):
                sw = 1 if math.sin(t * TAU + y * 0.4 + k) > 0.6 else 0
                bx = x + k * 7 + (49 - y) * 0.14 + sw
                d.rectangle((bx - 1, y, bx + 1, y + 1), fill=[(94, 150, 66), (120, 176, 80)][(y + k) % 2])
                if (y + k) % 5 == 0:
                    d.point((bx + 1, y + 2), fill=(222, 72, 58))
        d.line((x, 24, x + 27, 24), fill=(150, 112, 70))
    veg = [(232, 134, 46), (140, 196, 96), (206, 118, 62), (196, 154, 90)]
    for x in (CX - 226, CX - 96, CX + 24, CX + 136, CX + 262):
        crate(d, x, 53, veg)


PLACES = dict(pull_weeds=place_weeds, sift_weeds=place_sift, till_soil=place_till, gather_water=place_water,
              plant_seeds=place_plant, mend_fences=place_fence, pick_vegetables=place_pick)
# The far land behind each place, so no two bars share a skyline: (flipped, shifted px).
# Shifts stay under 160 so the join never shows in the widest bar drawn here.
FAR = dict(pull_weeds=(0, 150), sift_weeds=(1, 60), till_soil=(0, 0), gather_water=(1, 150), plant_seeds=(0, -130),
           mend_fences=(1, 0), pick_vegetables=(1, -140))


def back(chore, look, t):
    """The bar's backdrop at loop time t, lit for the look."""
    stops, amb, (sx, sc, strength), _ = fs.LOOKS[look]
    im = Image.fromarray(np.asarray(Image.fromarray(fs._sky(look), "RGB").convert("RGBA")).copy(), "RGBA")
    d = ImageDraw.Draw(im)
    ox, oy = CX + 40, (24 if look in ("dawn", "dusk") else 13)
    glow = np.clip(1 - fs._dist(ox, oy) / 40, 0, 1)[..., None] * (0.25 if look == "night" else 0.6)
    a = np.asarray(im).astype(np.float64)
    a[..., :3] += (np.array((255, 246, 214)) - a[..., :3]) * glow
    im = Image.fromarray(a.astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(im)
    d.ellipse((ox - 5, oy - 5, ox + 5, oy + 5), fill=(255, 250, 224) if look != "night" else (226, 232, 246))
    if look == "night":
        im.alpha_composite(art("FarmStrip/stars_0"))
    cl = {"night": (74, 90, 136), "dawn": (255, 226, 210), "day": (255, 255, 250), "dusk": (255, 190, 150)}[look]
    m = art("FarmStrip/clouds_light").getchannel("A")
    im.paste(Image.new("RGBA", (W, H), cl + (255,)), (0, 0), m)
    flip, shift = FAR[chore]
    key = ("far", chore)
    if key not in _cache:
        far = np.asarray(fs.LAND)
        far = np.roll(far[:, ::-1] if flip else far, shift, axis=1)
        _cache[key] = Image.fromarray(far.copy(), "RGBA")
    near = _cache[key].copy()
    PLACES[chore](near, ImageDraw.Draw(near), t)
    near.alpha_composite(fs.GROUND)
    if chore in ("sift_weeds", "gather_water", "pull_weeds", "pick_vegetables"):
        front = Image.new("RGBA", (W, H))  # what stands on the near grass goes over it
        PLACES[chore](front, ImageDraw.Draw(front), t)
        near.alpha_composite(front.crop((0, 48, W, 56)), (0, 48))
    px = np.asarray(near).astype(np.float64)
    pool = np.clip(1 - fs._dist(ox, 26, 1.6) / 420, 0, 1)[..., None]
    light = np.array(amb) + np.array(sc) * strength * pool
    lit = fs._dither(px[..., :3] * light)
    base = np.asarray(im)[..., :3]
    base = np.where(px[..., 3:] > 0, lit, base)
    return Image.fromarray(base.astype(np.uint8), "RGB").convert("RGBA")


# ---------------------------------------------------------------- the workers

LW, LH, OX, OY = 76, 60, 6, 12  # a lane's canvas, and where the worker's 48px frame sits in it
SKIN = {w: anim.hexc(anim.LOOKS[w]["skin"]) for w in WHO}
CLOTH = {w: anim.hexc(anim.LOOKS[w]["cloth"]) for w in WHO}
METAL = "iron"


def body(who, dy=0, kneel=False):
    b = anim.player_pose(0, dy + (4 if kneel else 0), who, METAL, "harvest", arm=False)

    def draw(c):
        b(c)
        if kneel:
            k, lg = 4 / 48, anim.hexc("#4a3423")
            c.line([(0.37, 0.83 + k), (0.49, 0.80 + k)], lg, 0.08)
            c.line([(0.49, 0.80 + k), (0.49, 0.94)], lg, 0.075)
            c.rect(0.46, 0.92, 0.56, 0.96, anim.shade(lg, 0.6))
    return anim.render48(draw)


def arm(im, who, hx, hy, sy=29, sx=17):
    """An arm from the shoulder to the hand (worker-frame px), outlined."""
    l = Image.new("RGBA", im.size)
    d = ImageDraw.Draw(l)
    a, b = (OX + sx, OY + sy), (OX + hx, OY + hy)
    m = (a[0] + (b[0] - a[0]) * 0.5, a[1] + (b[1] - a[1]) * 0.5)
    d.line((*a, *b), fill=SKIN[who], width=2)
    d.line((*a, *m), fill=CLOTH[who], width=3)
    d.rectangle((b[0] - 1, b[1] - 1, b[0] + 1, b[1] + 1), fill=SKIN[who])
    im.alpha_composite(outline(l))


def layer(fn):
    l = Image.new("RGBA", (LW, LH))
    fn(ImageDraw.Draw(l))
    return outline(l)


def shadow(im, x0, x1, y=46):
    ImageDraw.Draw(im).rectangle((OX + x0, OY + y, OX + x1, OY + y + 1), fill=(20, 24, 14, 255))


def soil(d, x0, x1, y0=38, y1=45, c=(112, 74, 48)):
    d.polygon([(OX + x0 + 2, OY + y0), (OX + x1 - 2, OY + y0), (OX + x1, OY + y1), (OX + x0, OY + y1)], fill=c)
    for y in range(y0 + 2, y1, 3):
        d.line((OX + x0 + 2, OY + y, OX + x1 - 2, OY + y), fill=shade(c, 0.78))
    d.line((OX + x0, OY + y1, OX + x1, OY + y1), fill=(166, 116, 72))


def tuft(d, x, y, h=9, c=(126, 184, 76)):
    x, y = OX + x, OY + y
    d.line((x, y, x - 3, y - h + 2), fill=shade(c, 0.8))
    d.line((x, y, x + 3, y - h + 3), fill=shade(c, 0.9))
    d.line((x, y, x, y - h), fill=c)
    d.line((x + 1, y - 2, x + 1, y - h + 2), fill=shade(c, 1.2))


def bits(im, cols, cx, cy, k, n=9, seed=1, up=1.9):
    """Specks thrown up on the impact: k = frames since it landed."""
    r = random.Random(seed)
    d = ImageDraw.Draw(im)
    for i in range(n):
        vx, vy = r.uniform(-1.5, 1.5), -r.uniform(0.8, up)
        x, y = cx + vx * k * 1.6, cy + vy * k * 1.8 + 0.28 * k * k
        if y < 46:
            d.rectangle((OX + x, OY + y, OX + x + (i % 3 == 0), OY + y), fill=cols[i % len(cols)])


def pull_weeds(who, i, k, t):
    im = Image.new("RGBA", (LW, LH))
    shadow(im, 24, 58)
    held = i in (4, 5, 6) and k < 7

    def bed(d):
        soil(d, 23, 59)
        for x, h in ((43, 9), (50, 11), (56, 8)):
            tuft(d, x + (1 if math.sin(t * TAU + x) > 0.5 else 0), 40, h)
        if not held and k > 3:  # the next one, straining as it's pulled
            lean = (0, 0, -1, -2)[i] if i < 4 else 0
            tuft(d, 32 + lean, 41, 10 + (i == 3), (142, 196, 84))
        else:
            d.rectangle((OX + 30, OY + 40, OX + 35, OY + 41), fill=(70, 44, 30))
    im.alpha_composite(layer(bed))
    im.alpha_composite(body(who, 1 if i in (2, 3) else 0, True), (OX - (1 if i == 3 else 0), OY))
    hx, hy = [(27, 37), (31, 37), (30, 36), (28, 35), (29, 26), (22, 17), (12, 19)][i]
    if held:
        def pulled(d):
            x, y = OX + hx, OY + hy
            s = -1 if i == 6 else 1
            for dx in (-3, 0, 3):
                d.line((x, y, x + (dx + 2) * s, y - 9 + abs(dx)), fill=(142, 196, 84) if dx else (164, 214, 100))
            for dx in (-2, 0, 2):
                d.line((x, y, x + dx, y + 6), fill=(222, 196, 150))
            d.rectangle((x - 1, y + 3, x + 1, y + 4), fill=(112, 74, 48))
        im.alpha_composite(layer(pulled))
    arm(im, who, hx, hy, 33)
    if k < 6:
        bits(im, [(112, 74, 48), (150, 106, 68), (142, 196, 84)], 32, 38, k + 1, 10)
    return im


def sift_weeds(who, i, k, t):
    im = Image.new("RGBA", (LW, LH))
    shadow(im, 26, 56)
    shake = int(round(2 * math.sin(t * TAU * 6))) if i < 4 else 0
    lift = (0, 0, 0, -1, -4, -6, -2)[i]

    def bin_(d):
        d.rectangle((OX + 27, OY + 38, OX + 53, OY + 45), fill=(168, 118, 72))
        d.line((OX + 27, OY + 38, OX + 53, OY + 38), fill=(206, 158, 100))
        d.line((OX + 27, OY + 42, OX + 53, OY + 42), fill=(126, 84, 52))
        d.rectangle((OX + 29, OY + 36, OX + 51, OY + 37), fill=(142, 152, 84))
    im.alpha_composite(layer(bin_))
    d = ImageDraw.Draw(im)
    r = random.Random(4)
    for j in range(12):  # chaff falling through
        x, ph = r.randint(31, 49), (t * 3 + r.random()) % 1
        d.point((OX + x + shake, OY + 28 + ph * 8), fill=r.choice([(214, 200, 130), (150, 170, 90)]))
    im.alpha_composite(body(who), (OX, OY))
    sx, sy = OX + 26 + shake, OY + 26 + lift

    def sieve(d):
        hop = (0, 0, 0, 0, 2, 5, 1)[i]
        rr = random.Random(9)
        for j in range(11):
            x = sx + 3 + j * 2
            d.line((x, sy - hop, x + rr.randint(-2, 2), sy - hop - rr.randint(3, 7)), fill=rr.choice([(124, 168, 78), (152, 160, 86), (96, 134, 62)]))
        d.rectangle((sx, sy, sx + 26, sy + 3), fill=(176, 122, 72))
        d.line((sx, sy, sx + 26, sy), fill=(214, 164, 104))
        for j in range(2, 26, 2):
            d.point((sx + j, sy + 3), fill=(226, 212, 176))
    im.alpha_composite(layer(sieve))
    arm(im, who, 28 + shake, 28 + lift)
    if k < 9:  # a seed drops out, shining
        d = ImageDraw.Draw(im)
        x, y = OX + 41, OY + min(35, 24 + k * 2)
        d.rectangle((x, y, x + 1, y + 1), fill=(255, 232, 150))
        if k in (4, 5, 6):
            d.line((x - 2, y, x + 3, y), fill=(255, 250, 214))
            d.line((x, y - 2, x, y + 3), fill=(255, 250, 214))
    return im


def till_soil(who, i, k, t):
    im = Image.new("RGBA", (LW, LH))
    shadow(im, 26, 60)

    def bed(d):
        soil(d, 25, 61, 38, 45, (142, 104, 70))
        n = 4 if k < 40 else 3
        for j in range(n):  # turned furrows
            x = OX + 58 - j * 6
            d.polygon([(x - 4, OY + 45), (x - 3, OY + 37), (x, OY + 36), (x + 2, OY + 45)], fill=(104, 66, 42))
            d.line((x - 3, OY + 37, x, OY + 36), fill=(150, 104, 66))
    im.alpha_composite(layer(bed))
    deg = anim.VERB_POSES["harvest"][i]
    im.alpha_composite(anim.render48(anim.player_pose(deg, 0, who, METAL, "harvest")), (OX, OY))
    if k < 7:
        bits(im, [(104, 66, 42), (150, 104, 66), (84, 52, 34)], 36, 38, k + 1, 13, 3, 2.3)
    return im


def gather_water(who, i, k, t):
    im = Image.new("RGBA", (LW, LH))
    shadow(im, 30, 60)
    by = (39, 34, 26, 19, 18, 19, 21)[i]  # the bucket coming up on its rope

    def well(d):
        for x in (32, 57):
            d.rectangle((OX + x, OY + 10, OX + x + 1, OY + 34), fill=(136, 92, 58))
        d.rectangle((OX + 31, OY + 12, OX + 59, OY + 13), fill=(156, 108, 68))
        d.ellipse((OX + 42, OY + 10, OX + 47, OY + 15), fill=(112, 116, 124))
        d.line((OX + 45, OY + 14, OX + 45, OY + by), fill=(222, 198, 150))
        d.polygon([(OX + 41, OY + by), (OX + 50, OY + by), (OX + 49, OY + by + 7), (OX + 42, OY + by + 7)], fill=(168, 116, 70))
        d.line((OX + 41, OY + by, OX + 50, OY + by), fill=(140, 206, 236))
        d.line((OX + 41, OY + by + 3, OX + 50, OY + by + 3), fill=(112, 116, 124))
        d.rectangle((OX + 30, OY + 33, OX + 60, OY + 45), fill=(140, 136, 130))
        d.rectangle((OX + 29, OY + 32, OX + 61, OY + 34), fill=(176, 172, 164))
        for j, y in enumerate((37, 41)):
            d.line((OX + 30, OY + y, OX + 60, OY + y), fill=(104, 100, 98))
            for x in range(33 + j * 4, 60, 8):
                d.line((OX + x, OY + y - 3, OX + x, OY + y), fill=(104, 100, 98))
        d.polygon([(OX + 27, OY + 9), (OX + 36, OY + 1), (OX + 54, OY + 1), (OX + 63, OY + 9)], fill=(170, 78, 56))
        d.line((OX + 36, OY + 1, OX + 54, OY + 1), fill=(214, 116, 84))
        d.line((OX + 31, OY + 6, OX + 59, OY + 6), fill=(136, 58, 44))
    im.alpha_composite(layer(well))
    im.alpha_composite(body(who, 1 if i in (1, 3) else 0), (OX, OY))
    hand = [(26, 22), (25, 31), (26, 21), (24, 32), (24, 33), (25, 32), (26, 27)][i]  # hand over hand
    other = (26, 28) if i % 2 == 0 else (27, 22)
    d = ImageDraw.Draw(im)
    d.line((OX + 43, OY + 12, OX + 27, OY + 20), fill=(222, 198, 150))
    d.line((OX + 27, OY + 20, OX + 25, OY + 42), fill=(222, 198, 150))
    d.line((OX + 24, OY + 43, OX + 29, OY + 43), fill=(222, 198, 150))
    arm(im, who, *other)
    arm(im, who, *hand)
    d = ImageDraw.Draw(im)
    for j in range(4):  # drips off the bucket
        ph = (t * 4 + j / 4) % 1
        if i in (2, 3, 4, 5):
            d.point((OX + 43 + j * 2, OY + by + 8 + ph * 6), fill=(168, 220, 242))
    if k < 7:
        bits(im, [(140, 206, 236), (230, 246, 252), (92, 164, 210)], 45, 19, k + 1, 14, 5, 2.0)
    return im


def plant_seeds(who, i, k, t):
    im = Image.new("RGBA", (LW, LH))
    shadow(im, 28, 62)

    def bed(d):
        soil(d, 27, 63)
        for j, x in enumerate((33, 40, 47, 54, 60)):
            grown = min(3, max(0, int((t * N) / 8) - j % 2)) if t < 0.86 else 3
            d.point((OX + x, OY + 39), fill=(74, 46, 32))
            if grown > 0:
                d.line((OX + x, OY + 38, OX + x, OY + 39 - grown), fill=(126, 186, 78))
            if grown > 1:
                d.point((OX + x - 1, OY + 38 - grown), fill=(156, 210, 98))
                d.point((OX + x + 1, OY + 38 - grown), fill=(156, 210, 98))
    im.alpha_composite(layer(bed))
    im.alpha_composite(body(who), (OX, OY))

    def bag(d):
        d.line((OX + 10, OY + 27, OX + 20, OY + 34), fill=(108, 72, 46))
        d.ellipse((OX + 15, OY + 32, OX + 24, OY + 40), fill=(214, 188, 140))
        d.line((OX + 16, OY + 33, OX + 23, OY + 33), fill=(240, 220, 160))
    im.alpha_composite(layer(bag))
    hx, hy = [(21, 33), (20, 32), (17, 34), (13, 33), (26, 25), (31, 24), (30, 28)][i]
    arm(im, who, hx, hy)
    if k < 9:  # a fan of seeds landing along the row
        d = ImageDraw.Draw(im)
        for j in range(11):
            u = min(1, (k + 1) / 7 + j % 3 * 0.05)
            x = 31 + (j * 2.9) * u
            y = 24 - 7 * math.sin(math.pi * u) + 15 * u * u
            d.rectangle((OX + x, OY + y, OX + x + (j % 2), OY + y), fill=[(246, 226, 158), (214, 176, 104)][j % 2])
    return im


def mend_fences(who, i, k, t):
    im = Image.new("RGBA", (LW, LH))
    shadow(im, 28, 62)
    fixed = i in (5, 6)

    def panel(d):
        c = (172, 120, 76)
        for x in (31, 45, 59):
            d.rectangle((OX + x - 2, OY + 22, OX + x + 1, OY + 45), fill=shade(c, 0.85))
            d.line((OX + x - 2, OY + 22, OX + x - 2, OY + 45), fill=shade(c, 1.1))
            d.line((OX + x - 1, OY + 21, OX + x, OY + 21), fill=shade(c, 1.2))
        d.rectangle((OX + 29, OY + 37, OX + 61, OY + 39), fill=c)
        drop = 0 if fixed else (6, 5, 4, 3, 2)[i]
        d.polygon([(OX + 29, OY + 27), (OX + 61, OY + 27 + drop), (OX + 61, OY + 30 + drop), (OX + 29, OY + 30)], fill=(214, 164, 106))
        d.line((OX + 29, OY + 27, OX + 61, OY + 27 + drop), fill=(238, 196, 138))
        d.point((OX + 31, OY + 28), fill=(70, 70, 78))
        if fixed:
            d.point((OX + 45, OY + 28), fill=(70, 70, 78))
    im.alpha_composite(layer(panel))
    im.alpha_composite(anim.render48(anim.player_pose(anim.VERB_POSES["build"][i], 0, who, METAL, "build")), (OX, OY))
    if k < 6:
        d = ImageDraw.Draw(im)
        x, y = OX + 33, OY + 27
        if k < 3:
            for dx, dy in ((0, -3), (3, -2), (-3, -2), (4, 1)):
                d.line((x + dx, y + dy, x + dx * (1.4 + k * 0.4), y + dy * (1.4 + k * 0.4)), fill=(255, 240, 170))
        bits(im, [(232, 190, 130), (255, 236, 160)], 33, 27, k + 1, 7, 6)
    return im


VEG = [((140, 200, 96), (104, 160, 74)), ((236, 138, 48), (190, 98, 36)), ((214, 122, 66), (166, 86, 48))]


def pick_vegetables(who, i, k, t):
    im = Image.new("RGBA", (LW, LH))
    shadow(im, 24, 64)

    def ball(d, x, y, c, r=4):
        d.ellipse((OX + x - r, OY + y - r + 1, OX + x + r, OY + y + r - 1), fill=c[1])
        d.ellipse((OX + x - r, OY + y - r + 1, OX + x + r - 2, OY + y + r - 2), fill=c[0])
        d.point((OX + x - 1, OY + y - 2), fill=shade(c[0], 1.25))
        d.point((OX + x, OY + y - r), fill=(86, 134, 58))

    def bed(d):
        soil(d, 24, 45)
        ball(d, 40, 37, VEG[1])
        if k > 8:
            ball(d, 32, 37, VEG[0])
        else:
            d.rectangle((OX + 29, OY + 39, OX + 35, OY + 40), fill=(74, 46, 32))
    im.alpha_composite(layer(bed))

    def box(d):
        for j in range(5):
            ball(d, 50 + j * 3, 33 + j % 2 * 2, VEG[(j * 2) % 3], 3)
        d.rectangle((OX + 47, OY + 36, OX + 64, OY + 45), fill=(184, 132, 80))
        for y in (36, 41):
            d.line((OX + 47, OY + y, OX + 64, OY + y), fill=(218, 168, 110))
            d.line((OX + 47, OY + y + 3, OX + 64, OY + y + 3), fill=(134, 90, 56))
    im.alpha_composite(layer(box))
    im.alpha_composite(body(who, 1 if i in (2, 3) else 0, True), (OX, OY))
    hx, hy = [(25, 34), (29, 36), (30, 36), (30, 35), (30, 26), (34, 22), (32, 28)][i]
    arm(im, who, hx, hy, 33)
    if k < 8:
        u = k / 7
        x, y = 34 + 22 * u, 21 - 12 * math.sin(math.pi * min(1, u * 1.1)) + 11 * u
        im.alpha_composite(layer(lambda d: ball(d, x, y, VEG[0])))
        bits(im, [(112, 74, 48), (126, 184, 76)], 32, 37, k + 1, 7, 8)
    return im


DO = dict(pull_weeds=pull_weeds, sift_weeds=sift_weeds, till_soil=till_soil, gather_water=gather_water, plant_seeds=plant_seeds,
          mend_fences=mend_fences, pick_vegetables=pick_vegetables)
IMPACT = 27  # the loop frame the action completes on


def lane(chore, who, f):
    """A lane at loop frame f: the wind-up follows the progress, then the swing lands."""
    f %= N
    k = (f - IMPACT) % N  # frames since the action landed
    i = 4 if f == IMPACT - 1 else 5 if k < 3 else 6 if k < 6 else min(3, int(((f - 33) % N) / (N - 7) * 4))
    key = (chore, who, f)
    if key not in _cache:
        _cache[key] = DO[chore](who, i, k, f / N)
    return _cache[key], k


# ---------------------------------------------------------------- the bar

def font(px, name="Inter-Bold"):
    return ImageFont.truetype("/usr/share/fonts/opentype/inter/%s.otf" % name, px)


def tinted(im, look):
    c = TINT[look]
    if look == "day":
        return im
    a = np.asarray(im).astype(np.float64)
    a[..., :3] *= np.array(c) / 255
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def frame_card(im, S):
    w, h = im.size
    o = Image.new("RGB", (w + 12 * S, h + 12 * S), (28, 24, 21))
    d = ImageDraw.Draw(o)
    d.rectangle((0, 0, o.width - 1, o.height - 1), outline=(217, 173, 85), width=S)
    d.rectangle((3 * S, 3 * S, o.width - 1 - 3 * S, o.height - 1 - 3 * S), outline=(90, 75, 60), width=S)
    o.paste(im, (6 * S, 6 * S))
    return o


def item(name, px):
    return art("Items/" + name).resize((px, px), Image.NEAREST)


def bar(w, chore, crew=1, look="day", f=20, S=1):
    """The new bar, w css px wide, drawn at S px per css px."""
    cid, name, loot = chore
    aw = w // 2
    im = back(cid, look, (f % N) / N).crop(((W - aw) // 2, 0, (W - aw) // 2 + aw, H))
    slot, narrow = aw / max(crew, 1), w < 700
    pops, plates = [], []
    for n in range(crew):  # in order, so each worker stands in front of the last one's work
        cx = round(slot * (n + 0.5)) if crew > 1 else round(aw * (0.5 if narrow else 0.36))
        if crew > 1 and slot < 64:  # a phone: spread edge to edge, nobody cut off
            cx = round(30 + n * (aw - 30 - 32) / (crew - 1))
        ff = f + (N - n * 7) % N  # everyone keeps their own pace
        l, k = lane(cid, WHO[n], ff)
        x = cx - 38
        im.alpha_composite(tinted(l, look), (max(0, x), 14 - OY + 1), (max(0, -x), 0))
        plates.append((cx * 2, n, ((ff - 27) % N) / N))
        if k < 13 and (cid != "sift_weeds" or n in (0, 3)):  # a seed is only a 25% chance
            pops.append((cx * 2 + 14, k, n))
    im = im.convert("RGB").resize((w * S, 144 * S), Image.NEAREST)
    d = ImageDraw.Draw(im, "RGBA")
    for cx, n, p in plates:
        pw = min(104 if n == 0 else 72, slot * 2 - 6)
        x0, y0, x1, y1 = [int(v * S) for v in (cx - pw / 2, 121, cx + pw / 2, 121 + 19)]
        d.rectangle((x0, y0, x1, y1), fill=(13, 11, 9, 235), outline=(217, 173, 85) if n == 0 else (138, 106, 44), width=S)
        d.rectangle((x0 + S, y0 + S, x0 + S + int((x1 - x0 - 2 * S) * p), y1 - S), fill=(217, 173, 85, 150) if n == 0 else (217, 173, 85, 90))
        tx, ic = "YOU" if n == 0 else "", item(loot, 16 * S)
        tw = d.textlength(tx, font=font(11 * S)) + (4 * S if tx else 0)
        gx = int((x0 + x1) / 2 - (tw + 16 * S) / 2)
        im.paste(ic, (gx, y0 + 2 * S), ic)
        d.text((gx + 20 * S, y0 + 3 * S), tx, font=font(11 * S), fill=(239, 227, 204))
    # what's being done, left of the compost bin
    tx = name.upper()
    tw = d.textlength(tx, font=font(11 * S)) + 34 * S
    x1 = (w - 54) * S if not narrow else 8 * S + tw
    y0 = (16 if not narrow else 8) * S
    d.rectangle((x1 - tw, y0, x1, y0 + 24 * S), fill=(13, 11, 9), outline=(138, 106, 44), width=S)
    gy, gx = y0 + 12 * S, x1 - tw + 13 * S
    d.polygon([(gx - 4 * S, gy), (gx, gy - 4 * S), (gx + 4 * S, gy), (gx, gy + 4 * S)], fill=(217, 173, 85))
    d.text((gx + 11 * S, y0 + 5 * S), tx, font=font(11 * S), fill=(243, 205, 117))
    bx = (w - 46) * S
    d.rectangle((bx, 10 * S, bx + 36 * S, 46 * S), fill=(13, 11, 9), outline=(138, 106, 44), width=S)
    ic = art("Ui/icon_compost_bin").resize((28 * S, 28 * S), Image.NEAREST)
    im.paste(ic, (bx + 4 * S, 14 * S), ic)
    for cx, k, n in pops:
        ic, y = item(loot, 28 * S), int((40 - k * 2.6) * S)
        x = int(min(cx - 24, w - 118) * S)
        im.paste(ic, (x, y), ic)
        d.text((x + 32 * S, y + 4 * S), "+1", font=font(18 * S), fill=(243, 205, 117), stroke_width=S, stroke_fill=(20, 14, 10))
    return frame_card(im, S)


def today(w, chore, S=1):
    """Today's bar as WorkScene lays it out: 3x sprites, everyone with a hoe."""
    im = Image.new("RGBA", (w, 144))
    bg = art("Anim/bg_farming").resize((384, 144), Image.NEAREST)
    for x in range(0, w, 384):
        im.paste(bg, (x, 0))
    x = (w - 210) // 2
    me = art("Anim/player_harvest_iron").crop((96, 0, 144, 48)).resize((144, 144), Image.NEAREST)
    tg = art("Anim/%s_idle" % chore[0]).crop((0, 0, 48, 48)).resize((144, 144), Image.NEAREST)
    im.alpha_composite(me, (x, -8))
    im.alpha_composite(tg, (x + 66, -8))
    d = ImageDraw.Draw(im)
    d.rectangle((x + 8, 135, x + 76, 142), fill=(27, 21, 16), outline=(0, 0, 0))
    d.rectangle((x + 9, 136, x + 50, 141), fill=(217, 173, 85))
    ic = art("Ui/icon_compost_bin").resize((28, 28), Image.NEAREST)
    d.rectangle((w - 46, 10, w - 10, 46), fill=(13, 11, 9), outline=(138, 106, 44))
    im.paste(ic, (w - 42, 14), ic)
    return frame_card(im.convert("RGB").resize((w * S, 144 * S), Image.NEAREST), S)


def sheet(rows_, path, S=2, cols=1):
    """rows_: (title, image)."""
    cw, ch = rows_[0][1].size
    n = (len(rows_) + cols - 1) // cols
    o = Image.new("RGB", (24 * S + cols * (cw + 24 * S), 16 * S + n * (ch + 34 * S)), (18, 16, 14))
    d = ImageDraw.Draw(o)
    for i, (title, im) in enumerate(rows_):
        x, y = 24 * S + i % cols * (cw + 24 * S), 12 * S + i // cols * (ch + 34 * S)
        d.text((x, y), title.upper(), font=font(12 * S), fill=(217, 173, 85))
        o.paste(im, (x, y + 20 * S))
    o.save(os.path.join(OUT, path), optimize=True)


def main():
    LOOK = ["day", "day", "dawn", "day", "day", "dusk", "day"]
    best = [29, 10, 28, 24, 30, 28, 30]  # a telling moment of each
    sheet([("Today · Gathering Water (every chore swings a hoe at 3x)", today(1250, CHORES[3], 2)),
           ("New · Gathering Water", bar(1250, CHORES[3], 1, "day", 24, 2)),
           ("Today · Mending Fences", today(1250, CHORES[5], 2)),
           ("New · Mending Fences", bar(1250, CHORES[5], 1, "day", 28, 2))], "1-before-after.png")
    sheet([(c[1] + (" · dawn" if l == "dawn" else " · dusk" if l == "dusk" else ""), bar(1250, c, 1, l, b, 2))
           for c, l, b in zip(CHORES, LOOK, best)], "2-all-seven.png")
    sheet([(c[1] + " · you and %d workers" % 4, bar(1250, c, 5, l, b, 2))
           for c, l, b in zip(CHORES, ["dusk", "day", "day", "night", "dawn", "day", "day"], best)], "3-full-crew.png")
    sheet([(c[1], bar(374, c, n, l, b, 2)) for c, n, l, b in zip(CHORES + [CHORES[3]], (1, 3, 1, 1, 5, 1, 3, 5),
           ["day", "day", "dawn", "day", "day", "dusk", "day", "night"], best + [24])], "4-phone.png", cols=4)
    frames = []
    for f in range(N):
        ims = [bar(900, c, 2, "day", f, 1) for c in CHORES]
        o = Image.new("RGB", (ims[0].width, sum(i.height + 8 for i in ims) - 8), (18, 16, 14))
        y = 0
        for i in ims:
            o.paste(i, (0, y))
            y += i.height + 8
        frames.append(o)
    pal = frames[29].quantize(255)
    out = [x.quantize(palette=pal, dither=Image.Dither.NONE) for x in frames]
    out[0].save(os.path.join(OUT, "5-all-moving.gif"), save_all=True, append_images=out[1:], duration=80, loop=0)


if __name__ == "__main__":
    main()
