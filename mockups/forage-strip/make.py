"""Mockup: Foraging's animation bar in the strips' style (mockups/wood-strip, fishing-strip; WorkScene strip mode): 2x pixels,
a living place per plant, and a proper plant to pick: five picks strip it bare part by part, each tossed over the
shoulder into the basket (which fills with the real item; a weed is thrown away past it), then it grows back.

The forager is the game's own kneeling clip (art/forage_pose.py). Trees, floor and light come from the wood strip's mockup.
Run: python3 mockups/forage-strip/make.py [quick]   (Pillow + numpy)."""
import importlib.util
import math
import os
import random
import sys
from functools import lru_cache
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("woodmock", os.path.join(OUT, "..", "wood-strip", "make.py"))
w = importlib.util.module_from_spec(_s)
_s.loader.exec_module(w)
from art import forage_pose as fp  # noqa: E402  (on the path once the wood mockup has loaded)

m, fs, art, shade, W, H, CX, TAU, hx, spread = w.m, w.fs, w.art, w.shade, w.W, w.H, w.CX, math.tau, w.hx, w.spread
m.OUT = OUT
PICKS, ACT = 5, 24             # picks to strip a plant; frames of 12 fps per pick (mockup pace)
LOOP = PICKS * ACT
XX, YY = fs.XX, fs.YY
OAKB, PALEB, DARKB = "4a3022 6e4a30 946844", "8c98a8 c4ccd8 eef2f8", "2c2026 463238 62484a"


def P(name, item, n, leaf, bark, grass, shape, **k):
    d = w.T(leaf, bark, grass, shape, **{q: k.pop(q) for q in list(k) if q in ("mist", "fall", "fly", "flower", "soil", "sky")})
    d.update(dict(rows=2, near=(40, 47), gap=(40, 80), clear=(), dim=1.0, beams=1.0))
    d.update(k)
    w.TREES[name[0]] = (name[1], item, d)
    return name[0], (name[1], item, n, d)


GREEN = "2c5c34 42803c 64a448 96c862"
PLANTS = dict([
    P(("flax_patch", "Flax Patch"), "flax", 1, GREEN, OAKB, "68a03e", "round", flower="6c8cf0 9cb4ff f6f2e0", clear=((-60, 150),)),
    P(("henhouse", "Henhouse"), "feather", 3, "3c6c34 5c9440 88b850 b8d870", OAKB, "c0a050", "round", flower="f0dc98 e4c870 fff4d0", near=(30, 38),
      clear=((-250, -110), (0, 130))),
    P(("berry_bush", "Berry Bush"), "wild_berries", 1, "2c5838 447c40 68a04c 9cc464", OAKB, "5c943c", "oak", flower="d84458 f0e6c8 e87088", gap=(60, 110),
      clear=((40, 90),)),
    P(("cotton_bush", "Cotton Bush"), "cotton", 2, "4c6c30 6c9038 94b04c c4d070", OAKB, "94a044", "round", flower="fffaf0 f0e8d8", rows=1, near=None),
    P(("nesting_hedge", "Nesting Hedge"), "feather", 4, "2c5c3c 40803f 60a050 90c46c", OAKB, "62983e", "birch", flower="f6f2e6 e8dcf0", rows=1, near=None),
    P(("marsh_herb_beds", "Marsh Herb Beds"), "mint", 1, "44603c 607c48 84985c a8b478", "443c34 645848 847460", "587c4c", "willow", mist=.4, near=(38, 44),
      gap=(70, 130), flower="a884d8 c8a8f0 8cc890", soil=(.72, .78, .8), sky=(.86, .93, .9), fly=(214, 244, 150)),
    P(("mushroom_ring", "Mushroom Ring"), "mushroom", 1, "1c4030 2c5838 44743c 689850", DARKB, "3c6c38", "oak", mist=.3, near=None, dim=.8,
      flower="d8a060 e8d8b0", soil=(.75, .74, .76), sky=(.7, .85, .74), fly=(240, 240, 170), beams=0),
    P(("flax_field", "Flax Field"), "flax", 4, GREEN, OAKB, "5c9848", "round", flower="6c8cf0 9cb4ff c0d0ff", rows=1, near=None),
    P(("sunfruit_bush", "Sunfruit Bush"), "sunfruit", 1, "4c6c2c 749438 a4b444 dcd468", OAKB, "a89c3c", "round", flower="ffc040 ffe890", near=(34, 42),
      gap=(70, 120), clear=((-90, -20), (50, 120)), sky=(1.2, 1.0, .92), fly=(255, 226, 120), beams=1.6),
    P(("cliffside_nests", "Cliffside Nests"), "bird_nest", 1, GREEN, OAKB, "70a454", "round", flower="f0a0c0 f8f0e0", rows=0, near=None, soil=(1, 1.05, 1.15), beams=.4),
    P(("glowcap_hollow", "Glowcap Hollow"), "glowcap", 1, "103038 1c4448 2c5c58 488078", "20282c 343c3c 50544c", "28504c", "oak", mist=.3, near=None, dim=.62,
      flower="58e8d8 98fff0", soil=(.55, .68, .8), sky=(.42, .58, .7), fly=(120, 255, 236), beams=0),
    P(("silverbark_thicket", "Silverbark Thicket"), "bark_silver", 1, "5c7890 84a0b8 b0c8dc e0f0fc", PALEB, "6c8c94", "birch", mist=.5, near=(56, 68), gap=(14, 26), clear=((38, 74),),
      flower="e0f0ff ffffff", soil=(.76, .84, .98), sky=(.88, .94, 1.0), fall=[(224, 238, 250), (180, 204, 224)]),
    P(("starbloom_glade", "Starbloom Glade"), "starbloom", 1, "182850 24406c 385c88 5c84ac", DARKB, "34508c", "conifer", mist=.2, near=(40, 54), gap=(26, 60),
      clear=((-70, 110),), dim=.72, flower="fff4c0 d8c8ff", soil=(.62, .62, .95), sky=(.5, .46, .8), fly=(255, 246, 200), beams=0),
])
IDS = list(PLANTS)

# ---------------------------------------------------------------- shared props


def ball(d, x, y, rx, ry, pal, seed=0, tex=.12):
    """A leafy mound, lit from the upper left, in four tones."""
    n = np.random.RandomState(seed)
    for j in range(int(y - ry), int(y + ry) + 1):
        for i in range(int(x - rx), int(x + rx) + 1):
            u, v = (i - x) / rx, (j - y) / ry
            a = math.atan2(v, u)
            q = u * u + v * v
            z = n.uniform(-tex, tex)
            if q < 1 + .14 * math.sin(a * 6 + seed) + .06 * math.sin(a * 11):
                d.point((i, j), fill=tuple(pal[max(0, min(3, int((.58 - .32 * u - .46 * v - .14 * q + z) * 4)))]))


def shrub(d, x, y, s, pal, dots, seed, t=0, n=8):
    """A fruiting bush: three mounds, its foot at y, s px high."""
    k = .6 * math.sin(TAU * t + x * .05)
    for q, (dx, dy, r) in enumerate(((-.5, .36, .42), (.5, .36, .42), (0, .52, .50))):
        ball(d, x + dx * s + k * dy, y - dy * s, r * s * 1.1, r * s, pal, seed * 7 + q)
    r = random.Random(seed)
    for i in range(n):
        a, b = r.uniform(-.8, .8), r.uniform(.12, .86)
        if abs(a) < 1.05 - b * .6:
            c = dots[i % len(dots)]
            d.rectangle((x + a * s, y - b * s, x + a * s + 1, y - b * s + 1), fill=c)
            d.point((x + a * s, y - b * s), fill=shade(c, 1.3))


def flax(d, x, y, h, t, c=(108, 140, 240), stem=(98, 146, 66)):
    s = round(1.2 * math.sin(TAU * t - x * .07))
    d.line((x, y, x + s, y - h), fill=shade(stem, (.8, 1, 1.18)[int(x) % 3]))
    d.line((x + s - 1, y - h, x + s + 1, y - h), fill=c)
    d.point((x + s, y - h - 1), fill=shade(c, 1.2))


def shroom(d, x, y, s, cap, stalk=(236, 226, 200)):
    """A mushroom, s px across, its foot at y."""
    q = s / 2
    d.rectangle((x - max(.5, s * .12), y - s * .7, x + max(.5, s * .12), y), fill=stalk)
    d.line((x + max(.5, s * .12), y - s * .5, x + max(.5, s * .12), y), fill=shade(stalk, .75))
    top = y - s * .7 - s * .5
    d.pieslice((x - q, top, x + q, top + s), 180, 360, fill=cap)
    d.line((x - q, top + s / 2, x + q, top + s / 2), fill=shade(cap, .62))
    d.arc((x - q + 1, top + 1, x + q - 1, top + s - 1), 195, 275, fill=shade(cap, 1.35))
    if s > 6:
        d.point((x + q * .4, top + s * .3), fill=(250, 240, 214))
        d.point((x - q * .1, top + s * .2), fill=(250, 240, 214))


def nest(d, x, y, eggs=True, wd=9):
    if eggs:
        for i, c in enumerate(((224, 240, 250), (196, 224, 240), (240, 246, 250))):
            d.rectangle((x - 3 + i * 2, y - 5 - i % 2, x - 2 + i * 2, y - 3), fill=c)
    d.pieslice((x - wd / 2, y - 7, x + wd / 2, y + 1), 0, 180, fill=(136, 92, 52))
    d.line((x - wd / 2, y - 3, x + wd / 2, y - 3), fill=(190, 142, 86))
    d.point((x - wd / 2 - 1, y - 4), fill=(136, 92, 52))
    d.point((x + wd / 2 + 1, y - 4), fill=(190, 142, 86))


def bird(d, x, y, t, c=(252, 250, 244), k=3):
    z = round(1.5 * math.sin(t * TAU * 3 + x))
    d.line((x - k, y - z, x, y), fill=c)
    d.line((x, y, x + k, y - z), fill=shade(c, .86))


def butterfly(d, x, y, t, c):
    if math.sin(t * TAU * 5 + x) > -.2:
        d.line((x - 1, y - 1, x + 1, y - 1), fill=c)
    d.point((x, y), fill=shade(c, .55))
    d.point((x, y - 1), fill=shade(c, 1.2))


def fence(d, y, c, xs):
    for x in xs:
        d.line((x, y - 6, x + 16, y - 6), fill=c)
        d.line((x, y - 2, x + 16, y - 2), fill=shade(c, .86))
        d.line((x, y - 1, x + 16, y - 1), fill=shade(c, .6))
        d.rectangle((x, y - 9, x + 1, y + 1), fill=shade(c, 1.12))
        d.line((x + 2, y - 9, x + 2, y + 1), fill=shade(c, .6))


# ---------------------------------------------------------------- each plant's own place (d: lit; e: gives its own light)

def place(pid, d, e, t):
    r = random.Random(pid)
    th = PLANTS[pid][3]
    pal = [shade(c, .95) for c in th["leaf"]]
    if pid == "flax_patch":
        for x in spread(CX + 84):  # a weaver's cottage, linen on the line
            d.rectangle((x, 30, x + 36, 50), fill=(232, 220, 194))
            for q in (0, 12, 24, 36):
                d.line((x + q, 30, x + q, 50), fill=(122, 88, 62))
            d.line((x, 40, x + 36, 40), fill=(122, 88, 62))
            d.polygon([(x - 5, 31), (x + 6, 15), (x + 30, 15), (x + 41, 31)], fill=(196, 158, 88))
            for i in range(4):
                d.line((x + 4 - i * 3, 18 + i * 4, x + 32 + i * 3, 18 + i * 4), fill=(168, 128, 70))
            d.rectangle((x + 25, 10, x + 29, 17), fill=(146, 134, 128))
            d.rectangle((x + 15, 41, x + 21, 50), fill=(92, 62, 48))
            e.rectangle((x + 4, 33, x + 8, 37), fill=(255, 214, 120))
            e.rectangle((x + 28, 33, x + 32, 37), fill=(255, 214, 120))
        for x in spread(CX + 8, CX - 250):
            for q in (0, 58):
                d.line((x + q, 31, x + q, 51), fill=(122, 86, 58))
            d.line((x, 32, x + 58, 32), fill=(226, 216, 196))
            for i, (q, c) in enumerate(((5, (250, 246, 234)), (18, (156, 180, 232)), (31, (250, 246, 234)), (43, (232, 206, 160)))):
                for j in range(12 - i % 2 * 3):
                    s = round(math.sin(TAU * t + i - j * .3) * j / 6)
                    d.line((x + q + s, 33 + j, x + q + 9 + s, 33 + j), fill=shade(c, 1 if (j + s) % 5 else .9))
        fence(d, 49, (160, 114, 74), [x for x in range(CX - 480, CX + 480, 16) if not any(a - 14 < x < a + 44 for a in spread(CX + 84))])
        for x in range(2, W, 3):
            if math.sin(x * .045) > -.1:
                flax(d, x, 53, r.randint(7, 13), t)
    elif pid == "henhouse":
        fence(d, 47, (172, 122, 78), range(0, W, 16))
        for x in spread(CX + 44, CX - 226):  # Odda's coop on its legs, the ramp down
            for q in (3, 45):
                d.rectangle((x + q, 44, x + q + 2, 51), fill=(96, 62, 44))
            d.rectangle((x, 26, x + 50, 45), fill=(190, 92, 58))
            for q in range(0, 51, 5):
                d.line((x + q, 26, x + q, 45), fill=(154, 70, 46))
            d.polygon([(x - 6, 27), (x + 7, 12), (x + 43, 12), (x + 56, 27)], fill=(122, 58, 48))
            for i in range(4):
                d.line((x + 5 - i * 3, 14 + i * 4, x + 45 + i * 3, 14 + i * 4), fill=(162, 82, 62))
            d.rectangle((x + 9, 31, x + 18, 45), fill=(56, 34, 30))
            d.line((x + 8, 30, x + 19, 30), fill=(238, 216, 176))
            for q in (8, 19):
                d.line((x + q, 30, x + q, 45), fill=(238, 216, 176))
            d.polygon([(x + 9, 45), (x + 18, 45), (x + 6, 53), (x - 3, 53)], fill=(166, 118, 74))
            for q in range(3):
                d.line((x + 6 - q * 4, 47 + q * 2, x + 14 - q * 4, 47 + q * 2), fill=(110, 74, 48))
            e.rectangle((x + 28, 31, x + 34, 36), fill=(255, 214, 120))
            d.rectangle((x + 38, 31, x + 44, 36), fill=(86, 52, 42))
        for x in spread(CX - 70, CX + 128):
            m.hay(d, x, 51)
            m.hay(d, x + 16, 51)
            m.hay(d, x + 8, 42)
        for x in spread(CX - 20, CX + 190):
            d.polygon([(x, 47), (x + 16, 47), (x + 14, 52), (x + 2, 52)], fill=(140, 96, 60))
            d.line((x + 1, 47, x + 15, 47), fill=(236, 208, 120))
        for i in range(40):
            x, y = r.randrange(W), r.randint(49, 56)
            d.line((x, y, x + r.randint(1, 3), y - r.randint(0, 1)), fill=(236, 212, 130))
    elif pid == "berry_bush":
        for x in spread(CX + 52):  # a stile and a fingerpost on the hedgerow lane
            d.rectangle((x + 10, 20, x + 12, 51), fill=(132, 96, 64))
            d.polygon([(x + 2, 22), (x + 25, 22), (x + 29, 25), (x + 25, 28), (x + 2, 28)], fill=(204, 168, 112))
            d.line((x + 6, 25, x + 22, 25), fill=(120, 84, 56))
            d.polygon([(x - 2, 33), (x + 2, 30), (x + 18, 30), (x + 18, 36), (x + 2, 36)], fill=(186, 148, 96))
            d.line((x + 4, 33, x + 14, 33), fill=(120, 84, 56))
        fence(d, 47, (146, 104, 70), range(0, W, 16))
        for i, x in enumerate(range(8, W, 31)):
            if not any(a - 6 < x < a + 30 for a in spread(CX + 52)):
                shrub(d, x + i * 7 % 9, 52, 13 + i * 5 % 7, pal, ((216, 52, 76), (176, 36, 68)), i, t, 13)
        for i, x in enumerate(spread(CX + 20, CX - 180, CX + 220)):  # Bramble's cousins
            x += round(6 * math.sin(TAU * t + i))
            d.pieslice((x, 46, x + 11, 58), 180, 360, fill=(110, 82, 62))
            for q in range(1, 11, 2):
                d.point((x + q, 47 + abs(q - 5) // 2), fill=(196, 164, 126))
            d.rectangle((x + 9, 49, x + 13, 51), fill=(222, 186, 146))
            d.point((x + 14, 50), fill=(30, 20, 18))
            d.point((x + 11, 49), fill=(30, 20, 18))
            d.point((x + 5, 46), fill=(216, 52, 76))
    elif pid == "cotton_bush":
        for y in range(36, 50):  # rows of it to the hills
            k = (y - 30) / 20
            for x in range(W):
                u = ((x - CX) / k / 17) % 1
                c = (120, 92, 58) if u < .3 else (112, 132, 60)
                d.point((x, y), fill=c)
                if u > .4 and (x * 7 + y * 13) % (9 - int(k * 4)) == 0:
                    d.point((x, y), fill=(250, 246, 236))
        for x in spread(CX + 70, CX - 230):  # the cart of bales
            for q, y in ((3, 40), (15, 40), (27, 40), (9, 32), (21, 32)):
                d.rectangle((x + q, y - 8, x + q + 11, y), fill=(246, 240, 226))
                d.line((x + q, y, x + q + 11, y), fill=(196, 184, 164))
                d.line((x + q + 11, y - 8, x + q + 11, y), fill=(206, 196, 178))
                d.line((x + q + 4, y - 8, x + q + 4, y), fill=(166, 122, 76))
            d.rectangle((x, 41, x + 42, 45), fill=(150, 98, 60))
            d.line((x, 41, x + 42, 41), fill=(196, 140, 90))
            d.line((x + 42, 44, x + 56, 49), fill=(126, 84, 54))
            for q in (6, 28):
                d.ellipse((x + q, 42, x + q + 10, 52), outline=(98, 62, 42), fill=(172, 124, 80))
                d.line((x + q + 5, 43, x + q + 5, 51), fill=(98, 62, 42))
                d.line((x + q + 1, 47, x + q + 9, 47), fill=(98, 62, 42))
        for i, x in enumerate(range(6, W, 27)):
            if not any(a - 8 < x < a + 54 for a in spread(CX + 70, CX - 230)):
                shrub(d, x + i * 5 % 8, 52, 11 + i * 5 % 5, pal, ((255, 252, 244),), i, t, 13)
        for i in range(26):  # fluff on the wind
            k = (t + r.random()) % 1
            x, y = (r.randrange(W) + 40 * k) % W, r.randint(20, 46) - 6 * math.sin(k * math.pi)
            d.rectangle((x, y, x + i % 2, y), fill=(255, 254, 248))
    elif pid == "nesting_hedge":
        lo = [tuple(c) for c in th["leaf"]]
        for x in range(W):  # one long hedge, taller than the workers
            top = 25 + round(1.6 * math.sin(x / 17) + 1.4 * math.sin(x / 7 + 1) + .6 * math.sin(TAU * t - x / 30))
            for y in range(top, 52):
                n = ((x * 73 + y * 151 + (x * y) % 17 * 31) % 100) / 100
                sc = ((x + (y // 6) * 5) % 12) / 12 + ((y - top) % 6) / 8
                v = .95 - sc * .42 - (y - top) / 62 + (n - .5) * .35 + (.18 if y == top else 0)
                d.point((x, y), fill=lo[max(0, min(3, int(v * 3.6)))])
            if (x * 37) % 23 == 0:
                d.rectangle((x, top + 5 + x * 13 % 17, x + 1, top + 5 + x * 13 % 17), fill=(250, 246, 240))
        for i, x in enumerate(spread(CX - 246, CX - 180, CX - 128, CX - 34, CX + 32, CX + 86, CX + 148, CX + 212, CX + 270)):
            y = 38 + (i * 5) % 9
            d.ellipse((x - 7, y - 8, x + 7, y + 2), fill=(30, 58, 42))
            up = 2 if math.sin(TAU * (2 * t + i * .3)) > 0 else 0
            for q in (-3, 1):  # chicks begging
                d.rectangle((x + q, y - 5 - up, x + q + 2, y - 2), fill=(238, 206, 110))
                d.point((x + q + 1, y - 6 - up), fill=(230, 110, 60))
            nest(d, x, y + 1, False, 13)
        for i in range(9):
            x, y = (r.randrange(W) + 120 * t * (1 if i % 2 else -1)) % W, r.randint(9, 22) + 3 * math.sin(TAU * t + i)
            bird(d, x, y, t + i * .2, (92, 76, 88))
        for i in range(16):
            k = (t + r.random()) % 1
            x, y = r.randrange(W) + 6 * math.sin(k * TAU * 2), 16 + k * 40
            d.line((x, y, x + 2, y + (1 if math.sin(k * TAU * 2) > 0 else 0)), fill=(252, 250, 244))
    elif pid == "marsh_herb_beds":
        for x in spread(CX - 260, CX - 20, CX + 150):
            w.pond(d, x, x + 120, t, (84, 116, 112), (150, 182, 168))
        for i in range(70):
            x, hh = r.randrange(W), r.randint(9, 20)
            s = 1 if math.sin(TAU * t + x * .06) > .2 else 0
            d.line((x, 53, x + s, 53 - hh), fill=shade((132, 146, 78), r.choice((.75, 1, 1.2))))
            if i % 3 == 0:
                d.rectangle((x + s, 50 - hh, x + s + 1, 54 - hh), fill=(120, 76, 46))
        for i, x in enumerate(range(10, W, 23)):  # mint and sage in their beds
            for q in range(5):
                X, hh = x + q * 3, 5 + (q * 3 + i) % 4
                d.line((X, 54, X, 54 - hh), fill=(76, 132, 88))
                for y in range(54 - hh, 54, 2):
                    d.line((X - 1, y, X + 1, y), fill=(120, 184, 124) if y < 51 else (86, 148, 98))
                if i % 2:
                    d.rectangle((X, 52 - hh, X, 54 - hh), fill=(176, 136, 224))
        for i, x in enumerate(spread(CX + 52, CX - 190)):  # a heron
            hy = 25 + (8 if (t + i * .5) % 1 > .8 else 0)
            for q in (0, 4):
                d.line((x + q, 41, x + q, 50), fill=(206, 164, 98))
            d.ellipse((x - 6, 34, x + 7, 42), fill=(184, 200, 214))
            d.line((x - 7, 39, x + 2, 41), fill=(98, 114, 140))
            d.line((x + 6, 36, x + 8, hy), fill=(228, 236, 240), width=2)
            d.rectangle((x + 7, hy - 2, x + 10, hy), fill=(240, 244, 246))
            d.line((x + 11, hy - 1, x + 15, hy), fill=(236, 176, 78))
            d.line((x + 4, hy - 3, x + 8, hy - 2), fill=(50, 56, 76))
    elif pid == "mushroom_ring":
        for x, wd in ((CX - 330, 22), (CX - 196, 26), (CX - 32, 18), (CX + 118, 28), (CX + 262, 22), (CX + 400, 26), (CX - 440, 24)):
            for q in range(wd):  # great trunks out of the bar's top
                k = q / wd
                c = (110, 78, 66) if k < .2 else (84, 58, 54) if k < .62 else (56, 40, 44)
                d.line((x + q, 0, x + q, 51), fill=shade(c, .82 if (q * 5) % 7 < 2 else 1))
            d.polygon([(x - 7, 52), (x, 40), (x, 52)], fill=(84, 58, 54))
            d.polygon([(x + wd + 7, 52), (x + wd - 1, 40), (x + wd - 1, 52)], fill=(56, 40, 44))
            d.rectangle((x, 44, x + 4, 50), fill=(84, 128, 68))
            for i in range(3):  # shelves of bracket fungus
                y = 20 + i * 8 + x % 5
                d.pieslice((x + wd - 6, y - 3, x + wd + 5, y + 4), 180, 360, fill=(216, 152, 90))
                d.line((x + wd - 6, y + 1, x + wd + 5, y + 1), fill=(246, 214, 160))
        for x in spread(CX + 62, CX - 116, CX + 212, CX - 262):  # fairy rings
            for i in range(13):
                a = i / 13 * TAU
                shroom(d, x + 23 * math.cos(a), 51 + 3 * math.sin(a), 4 + (i * 3) % 3, (188, 84, 56) if i % 3 else (218, 160, 100))
        for i, x in enumerate(spread(CX + 100, CX - 80)):  # a toad on a cap
            shroom(d, x, 52, 13, (196, 70, 54))
            y = 38 - (1 if math.sin(TAU * (t * 2 + i)) > 0 else 0)
            d.ellipse((x - 4, y - 3, x + 4, y + 3), fill=(122, 148, 74))
            d.rectangle((x + 2, y - 4, x + 3, y - 3), fill=(236, 214, 100))
            d.line((x - 2, y + 2, x + 3, y + 2), fill=(196, 206, 140))
    elif pid == "flax_field":
        for x in spread(CX + 60):  # the linen mill
            d.polygon([(x, 38), (x + 3, 16), (x + 15, 16), (x + 18, 38)], fill=(236, 226, 206))
            d.polygon([(x + 11, 16), (x + 15, 16), (x + 18, 38), (x + 13, 38)], fill=(198, 184, 168))
            d.polygon([(x + 1, 17), (x + 9, 8), (x + 17, 17)], fill=(92, 104, 156))
            d.rectangle((x + 7, 31, x + 11, 38), fill=(92, 60, 46))
            e.rectangle((x + 8, 21, x + 10, 24), fill=(255, 214, 120))
            for q in range(4):
                a = TAU * (t / 4 + q / 4)
                d.line((x + 9, 15, x + 9 + 14 * math.cos(a), 15 + 14 * math.sin(a)), fill=(120, 84, 60))
                for j in range(5, 14):
                    X, Y = x + 9 + j * math.cos(a), 15 + j * math.sin(a)
                    d.line((X, Y, X - 3 * math.sin(a), Y + 3 * math.cos(a)), fill=(250, 244, 230))
        for y in range(34, 50):  # an ocean of it, the wind running through
            k = (y - 30) / 20
            for x in range(W):
                g = math.sin(x / 26 / (.4 + k) + y * .5 - TAU * t) + .5 * math.sin(x / 9 + y)
                q = (x * 53 + y * 97 + (x * y) % 13 * 7) % 10
                c = (86, 140, 76) if q < 4 else (104, 134, 226) if g < .2 else (150, 174, 250)
                d.point((x, y), fill=shade(c, .86 + .1 * k))
        for x in range(1, W, 2):
            flax(d, x, 54, r.randint(6, 12), t)
        for x in spread(CX - 150, CX - 4, CX + 110, CX + 196, CX - 262):  # cut stooks, tied
            for i in range(-6, 7):
                c = shade((222, 184, 98), (1.12, .96, .82)[(i * 5) % 3])
                d.line((x + i, 54, x + i * .35, 41), fill=c)
                d.line((x + i * .35, 41, x + i * .75, 34 + abs(i) // 3), fill=shade(c, 1.1))
            d.rectangle((x - 2, 40, x + 2, 41), fill=(142, 92, 50))
    elif pid == "sunfruit_bush":
        for y0, k in ((37, .82), (44, 1)):  # dry-stone terraces
            for x in range(0, W, 5):
                for j in range(2):
                    c = shade((206, 176, 128), k * r.choice((.84, .94, 1.04)))
                    d.rectangle((x + j * 2, y0 + j * 3, x + j * 2 + 4, y0 + j * 3 + 2), fill=c)
                    d.line((x + j * 2 + 4, y0 + j * 3, x + j * 2 + 4, y0 + j * 3 + 2), fill=shade(c, .72))
            d.line((0, y0 - 1, W, y0 - 1), fill=shade((172, 164, 72), k))
        for x in spread(CX - 74, CX + 66, CX + 230):  # straw hives, bees
            for z in (0, 17):
                d.rectangle((x + z - 1, 49, x + z + 12, 50), fill=(122, 82, 52))
                for j in range(5):
                    q = (5, 5, 4, 3, 1)[j]
                    d.rectangle((x + z + 5 - q, 46 - j * 3, x + z + 6 + q, 48 - j * 3), fill=(222 - j % 2 * 24, 172 - j % 2 * 22, 84))
                d.rectangle((x + z + 4, 45, x + z + 7, 48), fill=(72, 46, 36))
            for i in range(6):
                a = TAU * (t * (1 + i % 2) + i / 6)
                d.point((x + 14 + 15 * math.cos(a), 36 + 7 * math.sin(a * 2 + i)), fill=(60, 40, 26))
                d.point((x + 15 + 15 * math.cos(a), 36 + 7 * math.sin(a * 2 + i)), fill=(255, 214, 80))
        for i, x in enumerate(range(12, W, 37)):
            if not any(a - 12 < x < a + 36 for a in spread(CX - 74, CX + 66, CX + 230)):
                shrub(d, x, 52, 13 + i * 5 % 6, pal, ((255, 176, 44), (255, 208, 84)), i, t, 11)
    elif pid == "cliffside_nests":
        for y in range(36, 54):  # the sea far below
            d.line((0, y, W, y), fill=tuple(int(a + (b - a) * (y - 36) / 12) for a, b in zip((120, 190, 216), (56, 122, 176))))
        for i in range(120):
            x, y, ph = r.randrange(W), r.randint(37, 50), r.random()
            b = math.sin(((t + ph) % 1) * math.pi)
            if b > .3:
                d.line((x, y, x + int(b * 5), y), fill=(214, 238, 246))
        for x in spread(CX + 48):  # a sail
            q = x + round(4 * math.sin(TAU * t))
            d.polygon([(q + 5, 27), (q + 12, 37), (q + 5, 37)], fill=(250, 244, 230))
            d.polygon([(q + 4, 29), (q, 37), (q + 4, 37)], fill=(222, 208, 190))
            d.polygon([(q - 1, 38), (q + 14, 38), (q + 11, 41), (q + 2, 41)], fill=(150, 66, 52))
        for n, (x0, wd, top) in enumerate((a, b, c) for a0, b, c in ((-262, 92, 5), (76, 46, 21), (142, 108, 3)) for a in spread(CX + a0) for _ in (0,)):
            q = random.Random(int(x0) % 600)
            edge = [0, 0]
            for y in range(top, 53):
                if y % 4 == 0 or y == top:
                    edge = [q.randint(-2, 3), q.randint(-2, 3)]
                k = (y - top) / (53 - top)
                a, b = int(x0 + 10 * (1 - k) ** 2 + edge[0]), int(x0 + wd - 10 * (1 - k) ** 2 + edge[1])
                for x in range(a, b):
                    u = (x - a) / max(1, b - a)
                    c = (208, 188, 160) if u < .22 else (180, 158, 134) if u < .68 else (138, 120, 112)
                    d.point((x, y), fill=shade(c, .8 if (y + x // 19) % 6 == 0 else 1.08 if (y + x // 19) % 6 == 1 else 1 if (x * 7 + y * 3) % 19 else .9))
                if y < top + 3:
                    d.line((a, y, b, y), fill=(126, 178, 86) if y < top + 2 else (88, 136, 68))
            for i in range(max(2, wd // 22)):
                x, y = x0 + 16 + (i * 23) % max(1, wd - 26), top + 14 + (i * 11) % max(6, 36 - top)
                d.line((x - 7, y + 1, x + 7, y + 1), fill=(226, 208, 180))
                d.line((x - 7, y + 2, x + 6, y + 2), fill=(112, 96, 92))
                nest(d, x, y)
                if i % 2 == 0:  # a gull sits on it
                    d.rectangle((x - 3, y - 7, x + 3, y - 4), fill=(250, 250, 248))
                    d.line((x - 5, y - 5, x, y - 6), fill=(150, 164, 180))
                    d.rectangle((x + 3, y - 9, x + 5, y - 7), fill=(250, 250, 248))
                    d.point((x + 6, y - 8), fill=(244, 176, 60))
        for i in range(14):
            x, y = (r.randrange(W) + 100 * t * (1 if i % 2 else -1)) % W, r.randint(6, 34) + 4 * math.sin(TAU * t + i)
            bird(d, x, y, t + i * .17)
    elif pid == "glowcap_hollow":
        for x0, wd, hh in [(a, b, c) for a0, b, c in ((-300, 150, 40), (-120, 170, 46), (90, 180, 38), (-30, 110, 24)) for a in spread(CX + a0)]:
            for q in range(0, wd * 2):  # giant roots arching over
                u = q / (wd * 2)
                x, y = x0 + wd * u, 53 - hh * math.sin(math.pi * u) ** .6
                th_ = 3 + round(2.5 * abs(u - .5) * 2)
                d.line((x, y, x, y + th_), fill=(86, 84, 76))
                d.point((x, y), fill=(112, 140, 104))
                d.line((x, y + th_ - 1, x, y + th_), fill=(48, 48, 52))
                if q % 13 == 0 and .15 < u < .85:
                    d.line((x, y + th_, x, y + th_ + 3 + q % 7), fill=(70, 96, 84))
            for u in (.22, .4, .63, .8):
                x, y = x0 + wd * u, 53 - hh * math.sin(math.pi * u) ** .6
                g = .72 + .28 * math.sin(TAU * t + x)
                shroom(e, x, y + 1, 7, shade((82, 226, 226), g), shade((190, 250, 240), g))
        for i in range(56):
            x, g = r.randrange(W), .7 + .3 * math.sin(TAU * t + i)
            shroom(e, x, r.randint(51, 55), r.choice((4, 5, 7)), shade((70, 214, 224), g), shade((180, 244, 234), g))
    elif pid == "silverbark_thicket":
        for i, x in enumerate(spread(CX + 46)):  # the white stag
            g = round(.5 + .5 * math.sin(TAU * t))
            c, dk = (250, 252, 255), (128, 150, 184)
            for q in (3, 6, 17, 20):
                d.line((x + q, 40, x + q, 51), fill=dk if q in (6, 20) else (214, 226, 242))
            d.rectangle((x + 2, 34, x + 21, 40), fill=c)
            d.rectangle((x + 1, 35, x + 1, 39), fill=c)
            d.line((x + 3, 41, x + 19, 41), fill=dk)
            d.point((x, 35), fill=c)
            d.polygon([(x + 17, 35), (x + 21, 28 + g), (x + 25, 29 + g), (x + 22, 39)], fill=c)
            d.line((x + 22, 39, x + 25, 31 + g), fill=dk)
            d.rectangle((x + 21, 26 + g, x + 26, 29 + g), fill=c)
            d.rectangle((x + 27, 28 + g, x + 28, 29 + g), fill=(214, 226, 242))
            d.point((x + 28, 28 + g), fill=(50, 60, 90))
            d.point((x + 24, 27 + g), fill=(30, 40, 70))
            d.point((x + 20, 26 + g), fill=dk)
            for ex, col in ((-1, (96, 112, 146)), (1, (140, 158, 190))):  # antlers
                X, Y = x + 23, 25 + g
                d.line((X, Y, X + 4 * ex, Y - 4), fill=col)
                d.line((X + 4 * ex, Y - 4, X + 5 * ex, Y - 12), fill=col)
                d.line((X + 4 * ex, Y - 5, X + 8 * ex, Y - 8), fill=col)
                d.line((X + 5 * ex, Y - 9, X + 8 * ex, Y - 13), fill=col)
                d.line((X + 2 * ex, Y - 2, X + 1 * ex, Y - 6), fill=col)
        for i in range(40):
            x, hh = r.randrange(W), r.randint(8, 17)
            d.line((x, 53, x, 53 - hh), fill=(214, 224, 236))
            for q in range(3):
                d.rectangle((x - 2 + q, 53 - hh - q % 2 * 2, x + q, 54 - hh), fill=th["leaf"][2 + (i + q) % 2])
    else:  # starbloom glade
        for x in spread(CX - 56, CX + 300):  # a tarn holding the stars
            w.pond(d, x, x + 150, t, (40, 56, 128), (84, 104, 188), False)
            for i in range(16):
                q, y = x + r.randint(16, 134), r.randint(44, 50)
                if math.sin(TAU * (t + r.random())) > -.3:
                    e.point((q, y), fill=(236, 236, 255))
        for x in spread(CX - 6):  # the old star stones
            for q, hh in ((0, 24), (17, 31), (36, 22)):
                d.polygon([(x + q, 45), (x + q + 1, 46 - hh), (x + q + 6, 43 - hh), (x + q + 10, 45)], fill=(96, 98, 150))
                d.line((x + q + 1, 45, x + q + 1, 46 - hh), fill=(150, 156, 212))
                k, y = .6 + .4 * math.sin(TAU * t + q), 46 - hh // 2
                c = shade((255, 240, 180), k)
                e.line((x + q + 5, y - 3, x + q + 5, y + 3), fill=c)
                e.line((x + q + 2, y, x + q + 8, y), fill=c)
        for i in range(70):
            x, hh, k = r.randrange(W), r.randint(3, 9), .72 + .28 * math.sin(TAU * t + i)
            d.line((x, 54, x, 54 - hh), fill=(76, 120, 128))
            c = shade((255, 244, 196) if i % 3 else (220, 200, 255), k)
            e.line((x - 1, 54 - hh, x + 1, 54 - hh), fill=c)
            e.line((x, 53 - hh, x, 55 - hh), fill=c)


def alive(pid, im, t):
    """Animals from the game's own art, and what crosses in front."""
    d = ImageDraw.Draw(im)
    if pid == "henhouse":
        for i, x in enumerate(spread(CX - 40, CX - 8, CX + 26, CX + 112, CX - 120, CX - 200, CX + 180, CX + 236)):
            peck = (t * 3 + i * .3) % 1 < .4
            m.paste(im, "Farm/chicken_%s_%s" % ("lr"[i % 2], "peck" if peck else "stand"), x, 47)
    if pid in ("flax_patch", "berry_bush", "cotton_bush", "flax_field", "sunfruit_bush", "cliffside_nests"):
        r = random.Random(pid + "b")
        for i in range(14):
            x, y = r.randrange(W) + 9 * math.sin(TAU * t + i), r.randint(30, 50) + 5 * math.sin(TAU * t * 2 + i)
            butterfly(d, x, y, t, r.choice(((255, 236, 130), (250, 250, 255), (255, 160, 90), (190, 170, 255))))


@lru_cache(None)
def layers(pid):
    """(far woods, near trees), unlit; the near ones sway."""
    t = PLANTS[pid][3]
    r = random.Random(pid)
    far = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(far)
    haze = (138, 172, 186) if t["dim"] == 1 else (70, 96, 120)
    ridge = tuple(int(a * .45 + b * .55) for a, b in zip(t["leaf"][1], haze))
    if pid != "cliffside_nests":
        for x in range(W):
            d.line((x, int(fs.HILL_Y(x + IDS.index(pid) * 137)) - 3, x, H), fill=ridge)
    else:  # headlands across the bay
        for x in range(W):
            d.line((x, 34 - int(max(0, 7 * math.sin(x / 71) + 2 * math.sin(x / 17))), x, 40), fill=(148, 178, 194))
    for row, (b, h0, h1, step, k) in enumerate(((37, 13, 19, 9, .5), (45, 20, 29, 15, .24))[:t["rows"]]):
        lay = Image.new("RGBA", (W, H))
        for x in range(-6, W, step):
            im, half = w.tree(pid, r.randint(h0, h1), r.randint(0, 5), 1 + row)
            x += r.randint(-3, 3) + 8
            if x - half > 0 and x + im.width < W:
                lay.alpha_composite(im, (x - half, b + r.randint(-1, 2) - im.height + 1))
        ImageDraw.Draw(lay).rectangle((0, b + 1, W, H), fill=shade(t["grass"], .74 + row * .12))
        a = np.asarray(lay).astype(float)
        a[..., :3] += (np.array(ridge) * 1.12 - a[..., :3]) * k
        far.alpha_composite(Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA"))
    near = Image.new("RGBA", (W, H))
    x = 14
    while t["near"] and x < W - 50:
        if not any(a - 14 < x - CX + s < b + 14 for a, b in t["clear"] for s in (-600, 0, 600)):
            im, half = w.tree(pid, r.randint(*t["near"]), r.randint(0, 7), r.randint(3, 5))
            y = 50 - im.height
            near.alpha_composite(im.crop((0, max(0, -y), im.width, im.height)), (max(0, x - half), max(0, y)))
        x += r.randint(*t["gap"])
    a = np.asarray(near).astype(float)
    a[..., :3] += (np.array(ridge) * .9 - a[..., :3]) * .15
    return far, Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")


ROOFED = ("mushroom_ring", "glowcap_hollow")  # deep under the crowns: no sky, only what leaks through


@lru_cache(None)
def crowns(pid):
    """The leaf roof along the top of the bar, ragged underneath."""
    im = Image.new("RGBA", (W, H))
    d, r, pal = ImageDraw.Draw(im), random.Random(pid), PLANTS[pid][3]["leaf"]
    for row, (y, k) in enumerate(((13, .55), (7, .72), (1, .9))):
        for x in range(-8, W + 8, 13):
            ball(d, x + r.randint(-4, 4), y + r.randint(-4, 3), r.randint(9, 14), r.randint(6, 9), [shade(c, k) for c in pal], r.randint(0, 99))
    d.rectangle((0, 0, W, 2), fill=shade(pal[0], .6))
    return im


def back(pid, look, f):
    """The bar's backdrop at frame f, lit for the look."""
    t, th = f / 40 % 1, PLANTS[pid][3]
    _, amb, (_, sc, strength), lamps = fs.LOOKS[look]
    sky = fs._sky(look).astype(float) * np.array(th["sky"])
    ox, oy = CX + 40, 22 if look in ("dawn", "dusk") else 11
    dist = fs._dist(ox, oy)
    sky += (np.array((255, 246, 214)) - sky) * (np.clip(1 - dist / 40, 0, 1) * (.25 if look == "night" else .6) * th["dim"] ** 2)[..., None]
    if pid not in ROOFED:
        sky[dist < 5.4] = (226, 232, 246) if look == "night" or pid == "starbloom_glade" else (255, 250, 224)
    im = Image.fromarray(sky.clip(0, 255).astype(np.uint8), "RGB").convert("RGBA")
    if look == "night" or pid == "starbloom_glade":
        im.alpha_composite(art("FarmStrip/stars_0"))
    if pid == "starbloom_glade":  # the stars are always out here, and one falls
        d, r = ImageDraw.Draw(im), random.Random(3)
        for _ in range(170):
            x, y = r.randrange(W), int(30 * r.random() ** 1.5)
            if math.sin(TAU * (t + r.random())) > -.6:
                d.point((x, y), fill=r.choice(((255, 255, 255), (200, 210, 255), (255, 240, 200))))
        if t < .22:
            x, y = CX - 40 + t * 420, 3 + t * 70
            for i in range(12):
                d.point((x - i, y - i * .17), fill=shade((255, 255, 255), 1 - i / 14))
    cl = {"night": (74, 90, 136), "dawn": (255, 226, 210), "day": (255, 255, 250), "dusk": (255, 190, 150)}[look]
    if th["dim"] == 1:
        im.paste(Image.new("RGBA", (W, H), cl + (255,)), (0, 0), art("FarmStrip/clouds_light").getchannel("A"))
    far, near = layers(pid)
    land = far.copy()
    sway = np.rint(.75 * np.sin(TAU * t - XX / 46) * np.clip((44 - YY) / 24, 0, 1)).astype(int)
    land.alpha_composite(Image.fromarray(np.asarray(near)[YY.astype(int), np.clip(XX.astype(int) + sway, 0, W - 1)], "RGBA"))
    if pid in ROOFED:
        land.alpha_composite(crowns(pid))
    thing, glow = Image.new("RGBA", (W, H)), Image.new("RGBA", (W, H))
    place(pid, ImageDraw.Draw(thing), ImageDraw.Draw(glow), t)
    land.alpha_composite(thing)
    land.alpha_composite(w.floor(pid))
    land.alpha_composite(thing.crop((0, 46, W, 55)), (0, 46))  # what stands on the near grass goes over it
    alive(pid, land, t)
    px = np.asarray(land).astype(float)
    dim = th["dim"] if look != "night" else (1 + th["dim"]) / 2
    light = (np.array(amb) + np.array(sc) * strength * np.clip(1 - fs._dist(ox, 26, 1.6) / 420, 0, 1)[..., None]) * dim
    col = px[..., :3] * light
    beam = np.zeros((H, W))
    for i in range(12):
        c = i * 83 + 20 + YY * .55 - XX
        beam += np.clip(1 - np.abs(c) / (5 + i * 7 % 6), 0, 1) * (.5 + .5 * math.sin(TAU * (t + i * .37)))
    warm = {"day": .22, "dawn": .3, "dusk": .24, "night": .13}[look]
    col += np.array(sc) * 255 * warm * th["beams"] * (beam * np.clip((62 - YY) / 40, 0, 1))[..., None]
    if pid == "mushroom_ring":  # shafts falling on the rings
        for x in spread(CX + 62, CX - 116, CX + 212, CX - 262):
            q = np.clip(1.15 - np.abs(XX - x + (52 - YY) * .22) / (9 + YY * .33), 0, 1) * (.8 + .2 * math.sin(TAU * t + x))
            col += np.array((210, 226, 140)) * (.42 if look != "night" else .24) * (q * np.clip((60 - YY) / 12, 0, 1))[..., None]
    mist = th["mist"] + (.14 if look == "dawn" else 0)
    if mist:
        k = np.clip(1 - np.abs(YY - 42) / 11, 0, 1) * mist * (.7 + .3 * np.sin(TAU * t + XX / 70) * np.sin(XX / 31))
        col += (np.array((214, 226, 226)) * np.array(amb) * np.array(th["sky"]) - col) * k[..., None]
    out = np.where(px[..., 3:] > 0, fs._dither(col), np.asarray(im)[..., :3]).astype(float)
    a = np.asarray(glow).astype(float)
    if a[..., 3].any():  # lamps, glowcaps and stars keep their own light and spill it
        lamp = pid in ("flax_patch", "henhouse", "flax_field")
        s = (.25 + .75 * lamps) if lamp else 1.0
        halo = np.asarray(glow.convert("RGBa").filter(ImageFilter.GaussianBlur(3.2))).astype(float)[..., :3]
        out += halo * (1.1 if not lamp else .9 * lamps)
        k = a[..., 3:] / 255
        out = out * (1 - k) + (a[..., :3] * s + np.array((96, 84, 80)) * (1 - s)) * k
    r = random.Random(pid + "bits")
    if th["fly"]:
        for i in range(64):
            x, y, ph = r.randrange(W), r.randint(12, 56), r.random()
            b = math.sin(((t + ph) % 1) * math.pi) * (1 if look in ("night", "dusk") or th["dim"] < 1 else .75)
            X, Y = (x + round(4 * math.sin(TAU * (t + ph)))) % W, y - round(7 * ((t + ph) % 1))
            if b > .3:
                out[Y, X] = out[Y, X] * (1 - b) + np.array(th["fly"]) * b
    if th["fall"]:
        for i in range(70):
            k = (t + r.random()) % 1
            x, y = int(r.randrange(W) + 10 * math.sin(TAU * k * 2) + 14 * k) % (W - 1), int(4 + k * 62)
            out[y, x:x + 2] = np.array(r.choice(th["fall"])) * np.array(amb)
    return Image.fromarray(out.clip(0, 255).astype(np.uint8), "RGB").convert("RGBA")


# ---------------------------------------------------------------- the plant you pick: five parts, each grown 0..1

LW, OX, BASE = 126, 26, 62     # a lane's canvas, the worker's frame in it, the ground
PX = OX + 54                   # the plant's middle
UNIT = (-11, -5, 1, 7, 13)     # its parts, the nearest picked first
GLOW = {"glowcap_hollow": (80, 236, 230), "starbloom_glade": (255, 236, 170), "sunfruit_bush": (255, 190, 70)}


def soil(d, c=(104, 70, 46), wd=19):
    d.ellipse((PX - wd, BASE - 4, PX + wd, BASE + 2), fill=c)
    d.line((PX - wd + 4, BASE - 4, PX + wd - 6, BASE - 4), fill=shade(c, 1.3))


def plant(pid, grown, k, t):
    """The plant with its parts grown so far; k: how hard it shakes (px at the top)."""
    im = Image.new("RGBA", (LW, H))
    leaf = PLANTS[pid][3]["leaf"]
    l = Image.new("RGBA", (LW, H))
    d = ImageDraw.Draw(l)
    sw = lambda h: round((k + .9 * math.sin(TAU * t)) * h / 26)
    if pid in ("flax_patch", "flax_field", "starbloom_glade", "marsh_herb_beds", "silverbark_thicket"):
        soil(d, {"starbloom_glade": (62, 56, 96), "silverbark_thicket": (84, 80, 88), "marsh_herb_beds": (70, 64, 54)}.get(pid, (104, 70, 46)))
        for i, (u, g) in reversed(list(enumerate(zip(UNIT, grown)))):
            x, y = PX + u, BASE - 1 - i % 2
            tall = {"flax_patch": 25, "flax_field": 30, "starbloom_glade": 23, "marsh_herb_beds": 19, "silverbark_thicket": 34}[pid] - (i * 5) % 7
            h = max(2, round(tall * g))
            if pid == "silverbark_thicket":  # saplings
                s = sw(h)
                for j in range(h):
                    q = round(s * j / h)
                    d.line((x + q - 1, y - j, x + q + 1, y - j), fill=(236, 242, 250))
                    d.point((x + q + 1, y - j), fill=(160, 176, 196))
                    if j % 6 == 3:
                        d.point((x + q - 1, y - j), fill=(84, 92, 112))
                if g < .1:
                    d.line((x - 1, y - 2, x + 1, y - 2), fill=(250, 226, 190))
                if g > .35:
                    ball(d, x + s, y - h, 5.5 * g, 5 * g, leaf, i + 3)
                    ball(d, x + s - 2, y - h + 7, 3.5 * g, 3 * g, leaf, i + 8)
                continue
            if g > .1:
                c = {"starbloom_glade": (58, 84, 104), "marsh_herb_beds": (52, 104, 74)}.get(pid, (66, 108, 54))
                for q in range(int(h * .74)):
                    z = round(sw(h) * q / h)
                    d.line((x - 3 + z, y - q, x + 3 + z, y - q), fill=c)
            for j, off in enumerate((-2, 0, 2)):
                hh = max(1, h - (j * 3 + i) % 4 * (g > .3))
                s = sw(hh) + round((off * hh) / 26)
                c = {"starbloom_glade": (104, 156, 140), "marsh_herb_beds": (84, 150, 96)}.get(pid, (112, 162, 72))
                d.line((x + off, y, x + off + s, y - hh), fill=shade(c, (.8, 1, 1.2)[j]))
                X, Y = x + off + s, y - hh
                if g < .1:
                    d.point((X, Y), fill=(226, 206, 140))
                elif pid == "marsh_herb_beds":
                    for q in range(1, hh, 3):
                        z = round(s * q / hh)
                        d.line((x + off + z - 2, y - q, x + off + z + 2, y - q), fill=(128, 204, 128) if q > hh * .5 else (88, 160, 100))
                    if j == 1 and g > .7:
                        d.rectangle((X, Y - 3, X + 1, Y), fill=(188, 146, 236))
                        d.point((X, Y - 4), fill=(222, 196, 255))
                elif g > .55:
                    c = (112, 146, 250) if pid != "starbloom_glade" else (255, 246, 206)
                    if pid == "starbloom_glade" and j != 1:
                        d.line((X - 1, Y, X + 1, Y), fill=(196, 180, 240))
                        continue
                    z = 2 if pid == "starbloom_glade" or j == 1 else 1
                    d.line((X - z, Y, X + z, Y), fill=c)
                    d.line((X, Y - z, X, Y + z), fill=shade(c, 1.15))
                    if z == 1 or pid != "starbloom_glade":
                        d.rectangle((X - 1, Y - 1, X + 1, Y + 1), fill=(128, 160, 255) if j != 1 else (168, 192, 255))
                    d.point((X, Y), fill=(255, 236, 150) if pid != "starbloom_glade" else (255, 255, 255))
                    if pid == "flax_field" and hh > 14:
                        d.rectangle((X - 1, Y + 4, X, Y + 5), fill=(146, 170, 255))
    elif pid in ("berry_bush", "cotton_bush", "sunfruit_bush"):
        s = sw(24)
        for q, (dx, dy, rx, ry) in enumerate(((-9, 9, 10, 9), (11, 9, 10, 9), (1, 14, 13, 13), (-5, 20, 8, 7), (7, 19, 8, 7))):
            ball(d, PX + dx + round(s * dy / 24), BASE - dy, rx, ry, leaf, 40 + q)
        for i, g in enumerate(grown):  # five clusters
            x, y = [(-12, 9), (-5, 20), (1, 9), (8, 19), (14, 9)][i]
            x, y = PX + x + round(s * y / 24), BASE - y
            if g < .25:
                d.point((x, y), fill=shade(leaf[0], .8))
                continue
            for j, (a, b) in enumerate(((-2, 0), (2, 1), (0, -3))):
                X, Y = x + a, y + b
                if pid == "berry_bush":
                    c = (222, 48, 78) if g > .8 else (196, 196, 96)
                    d.rectangle((X, Y, X + 2, Y + 2), fill=c)
                    d.point((X + 2, Y + 2), fill=shade(c, .65))
                    d.point((X, Y), fill=shade(c, 1.5))
                elif pid == "cotton_bush":
                    if g > .8:
                        d.ellipse((X - 1, Y - 1, X + 2, Y + 2), fill=(255, 252, 244))
                        d.point((X + 2, Y + 2), fill=(206, 200, 196))
                        if j == 1:
                            d.line((X - 1, Y + 3, X + 1, Y + 3), fill=(126, 88, 52))
                    else:
                        d.rectangle((X, Y, X + 1, Y + 1), fill=(150, 176, 90))
                elif j == 0:  # one fat sunfruit
                    c = (255, 170, 40) if g > .8 else (190, 196, 70)
                    q = 3.2 * g
                    d.ellipse((x - q, y - q, x + q, y + q), fill=c)
                    d.arc((x - q, y - q, x + q, y + q), 0, 110, fill=shade(c, .74))
                    d.rectangle((x - 2, y - 2, x - 1, y - 1), fill=(255, 236, 150))
                    d.point((x, y - q - 1), fill=(120, 150, 60))
    elif pid in ("mushroom_ring", "glowcap_hollow"):
        glow = pid == "glowcap_hollow"
        moss = [(36, 66, 60), (48, 92, 78), (66, 120, 96), (98, 160, 124)] if glow else [(44, 74, 44), (62, 102, 52), (88, 134, 62), (124, 168, 82)]
        for y in range(9):
            q = 20 * math.sqrt(1 - ((8 - y) / 9.0) ** 2) if y else 9
            for x in range(int(PX - q), int(PX + q) + 1):
                d.point((x, BASE - 7 + y), fill=moss[max(0, min(3, 3 - y // 2 + ((x * 7 + y * 3) % 5 == 0)))])
        size = (11, 14, 10, 15, 11)
        for i in (1, 3, 0, 2, 4):
            g = grown[i]
            x, y = PX + UNIT[i] * 1.12, BASE - (4 if i % 2 else 0)
            if g < .2:
                d.rectangle((x - 1, y - 1, x + 1, y), fill=(230, 218, 190))
                continue
            u = .8 + .2 * math.sin(TAU * t + i)
            shroom(d, x + (sw(20) if i % 2 else 0), y, max(3, size[i] * g), shade((64, 206, 226), u) if glow else ((184, 78, 52), (206, 98, 60))[i % 2],
                   (196, 250, 240) if glow else (240, 230, 206))
    elif pid == "nesting_hedge":
        s = sw(24)
        for y in range(BASE - 25, BASE + 1):  # a clipped end of the hedge
            z = round(s * (BASE - y) / 25)
            for x in range(PX - 17, PX + 18):
                if y < BASE - 23 and (x < PX - 15 or x > PX + 15 or (x * 5) % 7 < 2):
                    continue
                n = ((x * 73 + y * 151 + (x * y) % 17 * 31) % 100) / 100
                v = 1.18 - (x - PX + 17) / 80 - ((x + (y // 6) * 5) % 10) / 28 - ((y + 2) % 6) / 16 - (y - BASE + 25) / 80 + (n - .5) * .3
                d.point((x + z, y), fill=tuple(leaf[max(0, min(3, int(v * 4)))]))
        d.ellipse((PX - 8 + s, BASE - 31, PX + 9 + s, BASE - 21), fill=tuple(leaf[0]))
        hop = 2 if abs(k) > .5 else 0
        d.rectangle((PX - 4 + s, BASE - 30 - hop, PX + 4 + s, BASE - 25), fill=(164, 104, 72))  # the bird that lives there
        d.rectangle((PX + 2 + s, BASE - 33 - hop, PX + 6 + s, BASE - 29 - hop), fill=(182, 118, 80))
        d.point((PX + 7 + s, BASE - 31 - hop), fill=(248, 190, 80))
        d.point((PX + 5 + s, BASE - 32 - hop), fill=(24, 16, 12))
        d.rectangle((PX + 1 + s, BASE - 28 - hop, PX + 4 + s, BASE - 26), fill=(236, 206, 164))
        d.line((PX - 7 + s, BASE - 29 - hop, PX - 3 + s, BASE - 28 - hop), fill=(120, 74, 54))
        nest(d, PX + 1 + s, BASE - 22, False, 17)
        for i, g in enumerate(grown):
            feather(d, PX + (-12, -4, 2, 8, 14)[i] + s // 2, BASE - (15, 8, 17, 6, 14)[i], g, i)
    elif pid == "henhouse":
        for y in range(15):  # a heap of straw, a hen on the top
            q = 19 * math.sqrt((y + 2) / 16)
            for x in range(int(PX - q), int(PX + q) + 1):
                v = (x * 5 + y * 11 + (x * y) % 7) % 9
                d.point((x, BASE - 14 + y), fill=((206, 160, 74), (232, 192, 100), (250, 220, 136))[0 if v < 3 else 1 if v < 7 else 2])
        for i in range(12):
            x = PX - 19 + i * 3.4
            d.line((x, BASE - 1, x - 2 + i % 3 * 2, BASE - 5), fill=(250, 224, 144))
        flap = 3 if abs(k) > .5 else 0
        d.ellipse((PX - 8, BASE - 25 - flap, PX + 7, BASE - 13 - flap), fill=(250, 246, 236))
        d.polygon([(PX - 7, BASE - 20 - flap), (PX - 12, BASE - 26 - flap), (PX - 9, BASE - 16 - flap)], fill=(236, 226, 212))
        d.rectangle((PX + 4, BASE - 30 - flap, PX + 8, BASE - 20 - flap), fill=(250, 246, 236))
        d.rectangle((PX + 5, BASE - 32 - flap, PX + 7, BASE - 31 - flap), fill=(222, 58, 50))
        d.rectangle((PX + 9, BASE - 27 - flap, PX + 10, BASE - 26 - flap), fill=(246, 178, 60))
        d.rectangle((PX + 8, BASE - 25 - flap, PX + 8, BASE - 23 - flap), fill=(222, 58, 50))
        d.point((PX + 7, BASE - 28 - flap), fill=(24, 16, 12))
        if flap:
            d.polygon([(PX - 3, BASE - 21), (PX - 9, BASE - 33), (PX + 2, BASE - 22)], fill=(224, 214, 202))
        else:
            d.arc((PX - 5, BASE - 23, PX + 3, BASE - 15), 20, 170, fill=(204, 192, 180))
        for i, g in enumerate(grown):
            feather(d, PX + (-13, -7, 1, 8, 14)[i], BASE - (5, 9, 4, 8, 4)[i], g, i, (255, 252, 246), (206, 128, 74))
    else:  # cliffside: a spur of rock with five nests on its ledges
        for y in range(34):
            q = 18 - (33 - y) * .28 + (y // 7 % 2) * 2
            top = BASE - 33 + y
            for x in range(int(PX - q), int(PX + q * (.8 if y < 8 else 1)) + 1):
                u = (x - PX + q) / (2 * q)
                c = (176, 172, 170) if u < .26 else (142, 138, 140) if u < .7 else (102, 98, 108)
                d.point((x, top), fill=shade(c, .78 if y % 7 == 6 else 1.12 if y % 7 == 0 else 1))
        d.line((PX - 8, BASE - 33, PX + 7, BASE - 33), fill=(126, 178, 86))
        for q in (-14, 12, 4):
            d.rectangle((PX + q, BASE - 9 - q % 5 * 3, PX + q + 2, BASE - 8 - q % 5 * 3), fill=(112, 152, 84))
        for i, g in enumerate(grown):
            x, y = PX + (-11, -7, 5, 10, 1)[i], BASE - (4, 18, 11, 25, 33)[i]
            d.line((x - 6, y + 1, x + 6, y + 1), fill=(228, 210, 182))
            if g > .3:
                nest(d, x, y, g > .8, 9 if i < 4 else 11)
    im.alpha_composite(m.outline(l))
    return im


def feather(d, x, y, g, i, c=(250, 248, 242), q=(196, 186, 178)):
    if g > .3:
        s = 1 if i % 2 else -1
        n = round(9 * g)
        for j in range(n):
            z = round(s * j * .5)
            e = 1 if 1 < j < n - 1 else 0
            d.line((x + z - e, y - j, x + z + e + (1 < j < n - 3), y - j), fill=c)
            d.point((x + z, y - j), fill=q)


@lru_cache(None)
def forager(who, i):
    """The game's own kneeling forager; the pick in the fist is the real item, drawn apart."""
    fp.CARRY, fp.DROP = (), ()
    A = m.anim
    return A.render48(fp.pose(A.player_pose, i, 0, who, "iron" if who == "player" else None, steel=A.hexc("#9aa0a8"), look=A.LOOKS[who]))


@lru_cache(None)
def small(item, px):
    return m.anim.item_small(item, px)


def lane(pid, who, f, junk=None):
    """One worker and plant at frame f: (plant, worker, frames since the last pick, progress, the last pick's item)."""
    f %= LOOP
    since, p, cuts = f % ACT, (f % ACT) / ACT, f // ACT  # a pick lands as each action ends
    done = (cuts - 1) % PICKS + 1
    item = PLANTS[pid][1]
    last = "weeds" if junk == done else item
    grown = [0.0 if i < done else 1.0 for i in range(PICKS)]
    if done == PICKS:  # bare, then up again
        grown = [max(0.0, min(1.0, (since - 8 - i * 1.4) / 8)) for i in range(PICKS)]
    k = (4, -3, 2, -2, 1)[since] if since < 5 else 0
    pl = plant(pid, grown, k, f / 40)
    d = ImageDraw.Draw(pl)
    r, leaf = random.Random(f // ACT), PLANTS[pid][3]["leaf"]
    ux = PX + UNIT[done - 1]
    cols = [(255, 252, 244), (226, 218, 208)] if item in ("feather", "cotton") else [tuple(leaf[2]), tuple(leaf[3]), tuple(leaf[1])]
    if pid in GLOW:
        cols += [GLOW[pid]]
    for i in range(16):  # what flies off
        vx, vy = r.uniform(-1.6, 1.6), -r.uniform(.8, 2.6)
        x, y = ux + vx * (since + 1) * 1.4, BASE - 12 + vy * (since + 1) * 1.6 + .28 * (since + 1) ** 2
        if y < BASE and since < 10:
            d.rectangle((x, y, x + i % 2, y), fill=cols[i % len(cols)])
    im = Image.new("RGBA", (LW, H))
    top = BASE + 1 - 47
    inb = done - (1 if since < 10 else 0)
    if junk and junk <= done:
        inb = done - 1
    if done == PICKS and since >= 16:  # emptied into the bank
        inb = 0
    for i in range(inb):  # the basket fills with the real thing
        a = small(item, 11).rotate((20, -25, 40, -10, 15)[i], Image.NEAREST, expand=True)
        im.alpha_composite(a, (OX + 7 + (-4, 3, 0, -5, 4)[i] - a.width // 2, top + 27 - (0, 1, 4, 5, 6)[i] - a.height // 2))
    fr = 5 if since < 2 else 6 if since < 5 else 0 if p < .32 else 1 if p < .45 else 2 if p < .62 else 3 if p < .86 else 4
    im.alpha_composite(forager(who, fr), (OX, top))
    hand = (OX + 26, top + 33)
    a = small(last, 13)
    if since < 2:
        im.alpha_composite(a, (hand[0] - 6, hand[1] - 13))
    elif since < 10 or (last == "weeds" and since < 13):
        u = (since - 1) / 9
        end = (OX + 7, top + 24) if last != "weeds" else (OX - 12, BASE - 9)
        u = min(1, u if last != "weeds" else (since - 1) / 10)
        x, y = hand[0] + (end[0] - hand[0]) * u, hand[1] + (end[1] - hand[1]) * u - (34 if last != "weeds" else 40) * math.sin(math.pi * min(1, u * .96))
        b = a.rotate(since * 40, Image.NEAREST, expand=True)
        im.alpha_composite(b, (max(0, int(x - b.width / 2)), max(0, int(y - b.height / 2))))
    return pl, im, since, p, last


def halo(im, x, c, k):
    a = np.asarray(im).astype(float)
    yy, xx = np.mgrid[0:im.height, 0:im.width]
    q = np.clip(1 - np.sqrt((xx - x) ** 2 + ((yy - BASE + 12) * 1.2) ** 2) / 34, 0, 1) ** 1.6 * k
    a[..., :3] += np.array(c) * q[..., None]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")


def bar(wd, pid, crew=1, look="day", f=22, S=1, junk=None):
    """The bar, wd css px wide, S px per css px. No plate under you (DECISIONS, 2026-12-22); each hired worker has one."""
    name, loot, qty, _ = PLANTS[pid]
    aw, narrow = wd // 2, wd < 700
    im = back(pid, look, f).crop(((W - aw) // 2, 0, (W - aw) // 2 + aw, H))
    slot, plates, pops = aw / crew, [], []
    lanes = []
    for n in range(crew):
        cx = round(slot * (n + .5)) if crew > 1 else round(aw * (.5 if narrow else .36))
        if crew > 1 and slot < 64:
            cx = round(41 + n * (aw - 41 - 35) / (crew - 1))
        lanes.append((cx, n) + lane(pid, m.WHO[n], f + n * 53, junk if n == 0 else None))
    for cx, n, pl, wk, since, p, last in lanes:
        x0 = cx - OX - 38
        if pid in GLOW:
            im = halo(im, x0 + PX, GLOW[pid], (.4 if look != "day" else .28) * (.85 + .15 * math.sin(f / 40 * TAU)))
        sh = Image.new("RGBA", (LW, H))
        ImageDraw.Draw(sh).ellipse((OX + 4, BASE - 1, PX + 20, BASE + 3), fill=(20, 24, 14, 110))
        lit = m.tinted(pl, look)
        if pid in GLOW and look != "day":
            lit = Image.blend(lit, pl, .8 if pid != "sunfruit_bush" else .4)
        for a in (sh, lit, m.tinted(wk, look)):  # the worker kneels in front of the plant
            im.alpha_composite(a.crop((max(0, -x0), 0, LW, H)), (max(0, x0), 0))
        plates.append((cx * 2, n, p))
        if since < 13:
            pops.append((cx * 2 + (76 if crew == 1 else 14), since, last))
    im = im.convert("RGB").resize((wd * S, 144 * S), Image.NEAREST)
    d, font = ImageDraw.Draw(im, "RGBA"), m.font
    for cx, n, p in plates:
        if n:
            pw = min(72, slot * 2 - 5)
            x0, y0, x1, y1 = [int(v * S) for v in (cx - pw / 2, 124, cx + pw / 2, 142)]
            d.rectangle((x0, y0, x1, y1), fill=(13, 11, 9, 235), outline=(138, 106, 44), width=S)
            d.rectangle((x0 + S, y0 + S, x0 + S + int((x1 - x0 - 2 * S) * p), y1 - S), fill=(217, 173, 85, 90))
            ic = m.item(loot, 16 * S)
            im.paste(ic, (int((x0 + x1) / 2 - 8 * S), y0 + S), ic)
    for cx, k, last in pops:
        ic, y, x = m.item(last, 24 * S), int((46 - k * 2.4) * S), int(min(cx, wd - 66) * S)
        im.paste(ic, (x, y), ic)
        d.text((x + 27 * S, y + 3 * S), "+%d" % (1 if last == "weeds" else qty), font=font(16 * S), fill=(200, 190, 176) if last == "weeds" else (243, 205, 117),
               stroke_width=S, stroke_fill=(20, 14, 10))
    tx = name.upper()
    tw = d.textlength(tx, font=font(11 * S)) + 34 * S
    x1, y0 = (wd - 10) * S, 10 * S
    d.rectangle((x1 - tw, y0, x1, y0 + 24 * S), fill=(13, 11, 9), outline=(138, 106, 44), width=S)
    gy, gx = y0 + 12 * S, x1 - tw + 13 * S
    d.polygon([(gx - 4 * S, gy), (gx, gy - 4 * S), (gx + 4 * S, gy), (gx, gy + 4 * S)], fill=(217, 173, 85))
    d.text((gx + 11 * S, y0 + 5 * S), tx, font=font(11 * S), fill=(243, 205, 117))
    return m.frame_card(im, S)


def today(wd, pid, S=1):
    im = Image.new("RGBA", (wd, 144))
    bg = art("Anim/bg_" + pid).resize((384, 144), Image.NEAREST)
    for x in range(0, wd, 384):
        im.paste(bg, (x, 0))
    x = (wd - 210) // 2
    im.alpha_composite(art("Anim/%s_idle" % pid).crop((0, 0, 48, 48)).resize((144, 144), Image.NEAREST), (x + 78, -8))
    im.alpha_composite(art("Anim/player_forage_iron").crop((96, 0, 144, 48)).resize((144, 144), Image.NEAREST), (x, -8))
    return m.frame_card(im.convert("RGB").resize((wd * S, 144 * S), Image.NEAREST), S)


def one(a):
    kind, args = a
    return (today if kind == "today" else bar)(*args)


def gif_frame(f):
    ims = [bar(760, *a) for a in (("flax_patch", 1, "day", f, 1, 3), ("berry_bush", 3, "day", f), ("cliffside_nests", 1, "dawn", f + 48),
                                  ("mushroom_ring", 2, "day", f), ("glowcap_hollow", 2, "night", f))]
    o = Image.new("RGB", (ims[0].width, sum(i.height + 8 for i in ims) - 8), (18, 16, 14))
    for i, x in enumerate(ims):
        o.paste(x, (0, i * (x.height + 8)))
    return o


def main(quick):
    S = 1 if quick else 2
    names = lambda p: PLANTS[p][0]
    fr = [31, 54, 29, 75, 53, 28, 44, 76, 30, 52, 29, 77, 28]
    crew = [("flax_field", "day"), ("henhouse", "dawn"), ("sunfruit_bush", "dusk"), ("silverbark_thicket", "day"), ("starbloom_glade", "night")]
    phone = [("berry_bush", 1, "day"), ("cotton_bush", 5, "day"), ("marsh_herb_beds", 3, "dawn"), ("nesting_hedge", 1, "day"), ("glowcap_hollow", 5, "night"),
             ("cliffside_nests", 2, "dusk")]
    steps = [("ready", 20 + ACT * 5, None), ("1st pick", 24, None), ("tossed over the shoulder", 29, None), ("a weed: thrown away", 81, 3),
             ("5th: picked bare", 4, None), ("grows back", 16, None)]
    jobs = [(k, (1250, p) + ((S,) if k == "today" else (1, "day", 53, S))) for p in ("flax_patch", "cliffside_nests") for k in ("today", "new")]
    jobs += [("new", (1250, p, 1, "day", f, S)) for p, f in zip(IDS, fr)]
    jobs += [("new", (1250, p, 5, l, 88, S)) for p, l in crew]
    jobs += [("new", (374, p, n, l, 53, S)) for p, n, l in phone]
    jobs += [("new", (374, "flax_patch", 1, "day", f, S, j)) for _, f, j in steps]
    with Pool(4) as pool:
        r = pool.map(one, jobs, 1)
        frames = [] if quick else pool.map(gif_frame, range(LOOP), 4)
    m.sheet(list(zip(("Today · Flax Patch", "New · Flax Patch", "Today · Cliffside Nests", "New · Cliffside Nests"), r[:4])), "1-before-after.png", S)
    m.sheet([(names(p), i) for p, i in zip(IDS, r[4:17])], "2-every-plant.png", S)
    m.sheet([("%s · you and 4 workers · %s" % (names(p), l), i) for (p, l), i in zip(crew, r[17:22])], "3-full-crew.png", S)
    m.sheet([(names(p[0]), i) for p, i in zip(phone, r[22:28])], "4-phone.png", S, 3)
    m.sheet([(s[0], i) for s, i in zip(steps, r[28:])], "5-a-pick.png", S, 3)
    if frames:
        pal = Image.new("RGB", (frames[0].width, frames[0].height * 2))
        pal.paste(frames[3], (0, 0))
        pal.paste(frames[63], (0, frames[0].height))
        pal = pal.quantize(255)
        out = [x.quantize(palette=pal, dither=Image.Dither.NONE) for x in frames]
        out[0].save(os.path.join(OUT, "6-moving.gif"), save_all=True, append_images=out[1:], duration=80, loop=0)


if __name__ == "__main__":
    main("quick" in sys.argv)
