"""Farming's chores in the strip over the list (WorkScene.cs strip mode; mockups/farm-chores): the plot strip's farm
(farm_strip.py), each chore at its own place along the valley.

fx(): each place's land per look, "farmstrip_<node>_living_<look>" (BackdropFx, cross-faded by LivingLooks): a still, then
small loops wherever something moves (hens, ducks, the scarecrow, cows, the mill). The sky, sun, moon and clouds behind
are the plot strip's own (FarmStripSky.cs). The hens, cows and scarecrow are Art/Farm's sprites (farm_backdrop.py builds
them first). The workers and what they work are chore_poses.py."""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw

from . import farm_strip as fs
from .core import ART

W, H, N, FPS, TAU = fs.W, fs.H, fs.N, fs.FPS, math.tau
CX = W // 2


def art(name):
    return Image.open(os.path.join(ART, name + ".png")).convert("RGBA")


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3])


def spread(*xs):
    """Spots around the middle, repeated out to the ends of the strip (a very wide window shows it all)."""
    return list(xs) + [x + s for s in (-620, 620) for x in xs if -10 < x + s < W - 30]


# ---------------------------------------------------------------- props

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


def paste(im, name, x, y):
    im.alpha_composite(art(name), (int(x), int(y)))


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
    for x in spread(CX - 238, CX + 52, CX + 262):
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
    for x in spread(CX - 300, CX - 34, CX + 210):  # the threshing yard: bales, sacks
        hay(d, x, 50)
        hay(d, x + 16, 50)
        hay(d, x + 8, 41)
    for x in spread(CX - 214, CX + 62, CX + 140, CX + 290):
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
    for i, x in enumerate(spread(CX - 80, CX + 30, CX + 120, CX + 186, CX - 250)):  # hens after the seeds
        peck = (t * 3 + i * 0.3) % 1 < 0.4
        paste(im, "Farm/chicken_%s_%s" % ("l" if i % 2 else "r", "peck" if peck else "stand"), x, 47)


def place_till(im, d, t):
    rows(d, 33, 50, (128, 84, 54), (98, 62, 42), 15)
    d.line((0, 33, W, 33), fill=(146, 176, 84))
    r = random.Random(8)
    for i in range(16):  # stones turned up
        x, y = r.randrange(W), r.randint(42, 50)
        d.rectangle((x, y, x + r.randint(1, 3), y + 1), fill=(156, 146, 134))
    for i, x in enumerate(spread(CX - 120, CX - 90, CX + 132, CX + 170)):  # crows after the worms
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
    for x in spread(CX - 28, CX + 62, CX + 320):  # pails waiting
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
    for x in spread(CX - 250, CX + 60):
        paste(im, "Farm/scarecrow_%02d" % f, x, 5)
    for x in spread(CX - 120, CX + 116):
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
    for i, x in enumerate(spread(CX - 190, CX + 96, CX + 214)):  # the herd that got out
        g = (t + i * 0.33) % 1
        paste(im, "Farm/cow_graze_%d" % (int(t * 6 + i) % 2) if g < 0.7 else "Farm/cow_look", x, 32)
    for i, x in enumerate(spread(CX - 74, CX - 48, CX + 40, CX + 290, CX - 276)):  # sheep
        y = 35 + i % 3 * 2
        d.rectangle((x + 2, y + 6, x + 2, y + 8), fill=(62, 50, 48))
        d.rectangle((x + 8, y + 6, x + 8, y + 8), fill=(62, 50, 48))
        d.ellipse((x, y, x + 11, y + 7), fill=(238, 232, 218))
        d.line((x + 1, y + 6, x + 9, y + 6), fill=(204, 196, 184))
        hy = y + (3 if (t * 2 + i * 0.4) % 1 < 0.5 else 1)
        d.rectangle((x + 10, hy, x + 13, hy + 2), fill=(72, 58, 56))
    gaps = [(CX + a, CX + a + 44) for a in (-440, -262, -30, 150, 330)]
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
    for x in spread(CX - 290, CX - 160, CX + 60, CX + 190, CX + 310):  # bean poles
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
    for x in spread(CX - 226, CX - 96, CX + 24, CX + 136, CX + 262):
        crate(d, x, 53, veg)


# Per chore: its place, what of it stands on the near grass (over the ground), and its stretch of the valley (land()).
PLACES = {
    "pull_weeds": (place_weeds, True, (6, 300, 200)),
    "sift_weeds": (place_sift, True, (7, 120, 120)),
    "till_soil": (place_till, False, (8, 0, 160)),
    "gather_water": (place_water, True, (9, 520, 90)),
    "plant_seeds": (place_plant, False, (10, 400, 40)),
    "mend_fences": (place_fence, False, (11, 200, 100)),
    "pick_vegetables": (place_pick, True, (12, 640, 300)),
}


def _frame(node, land, look, t):
    place, front, (_, _, x0) = PLACES[node]
    near = land.copy()
    d = ImageDraw.Draw(near)
    fs.sails(d, t, x0)
    place(near, d, t)
    near.alpha_composite(fs.GROUND)
    if front:
        over = Image.new("RGBA", (W, H))
        place(over, ImageDraw.Draw(over), t)
        near.alpha_composite(over.crop((0, fs.GRASS, W, 56)), (0, fs.GRASS))
    return fs.light_land(near, look, t, x0)


def _boxes(moving):
    """Boxes (x, y, right, bottom) round everything that moves; near neighbours share one."""
    out = []
    cols = np.flatnonzero(moving.any(axis=0))
    for run in np.split(cols, np.flatnonzero(np.diff(cols) > 10) + 1):
        x0, x1 = int(run[0]), int(run[-1]) + 1
        rows = np.flatnonzero(moving[:, x0:x1].any(axis=1))
        out.append((x0, int(rows[0]), x1, int(rows[-1]) + 1))
    return out


def fx(ids):
    """Spec name -> its BackdropFx loops, as farm_strip.fx(), for these ids (backdrops.py draws one per job)."""
    out = {}
    for node in ids:
        spot = PLACES[node][2]
        land = fs.land(*spot)
        for look in fs.LOOKS:
            frames = [_frame(node, land, look, i / N) for i in range(N)]
            a = np.stack([np.asarray(f) for f in frames])
            moving = (a.max(axis=0) != a.min(axis=0)).any(axis=2)
            still = a[0].copy()
            still[a[..., 3].min(axis=0) == 0] = 0  # where the sky ever shows through, only the loops draw
            name = "farmstrip_%s_%s" % (node, look)
            loops = [(name, 0, 0, FPS, [Image.fromarray(still, "RGBA")])]
            loops += [("%s_%d" % (name, i), b[0], b[1], FPS, [f.crop(b) for f in frames]) for i, b in enumerate(_boxes(moving))]
            out["farmstrip_%s_living_%s" % (node, look)] = {"scene_w": W, "scene_h": H, "loops": loops}
    return out
