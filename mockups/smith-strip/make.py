"""Smithing's work scene as a living strip: one forge over the lava works for every recipe; you work a furnace (bars) or an
anvil (gear). Run from the repo's root: python3 mockups/smith-strip/make.py [quick]. Mockup only: the game reads none of it."""
import functools
import math
import os
import random
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw

OUT = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = ["mockups/farm-chores", "Tools/ArtGen"]
import make as m  # noqa: E402  (the farm chores' sheet helpers, not this file)
import anim  # noqa: E402
from art import arms, library  # noqa: E402
from art.craft_strip import DITHER, INK, XX, YY, box, c3, mul  # noqa: E402
from art.forge import SHELF_METALS, heat_col, heated  # noqa: E402
from artgen import hexc, shade  # noqa: E402

W, H, G, N, FPS, TAU = 960, 72, 50, 48, 12, math.tau
SECS, OFF = 4.0, 17
LOOKS = {  # ambient, window, candles, lava, how the smiths are tinted
    "night": ((.36, .34, .48), .5, 1.0, 1.0, (214, 198, 200)),
    "dawn": ((.60, .54, .58), .8, .6, .8, (244, 224, 216)),
    "day": ((.80, .76, .74), .9, .35, .65, (255, 255, 255)),
    "dusk": ((.58, .48, .50), .85, .8, .9, (240, 208, 192)),
}
HOUR = {"night": 23.0, "dawn": 6.5, "day": 12.0, "dusk": 19.0}
WINDOWS = [40, 208, 386, 544, 726, 884]
WIN_W, WIN_Y0, WIN_Y1 = 34, 22, 40
LIFTS = [126, 302, 646, 826]
SHELVES = [(4, 34), (84, 114), (150, 200), (252, 288), (326, 374), (592, 632), (672, 716), (770, 814), (850, 878), (926, 958)]
CANDLES = [78, 144, 246, 320, 380, 428, 536, 586, 666, 720, 766, 844, 922]
GRATES = [30, 176, 352, 404, 612, 700, 900]
CH0, CH1 = 47, 49  # the lava channel along the wall's foot


def stone(d, r, x0, x1, y0, y1, bw, bh, cols, mortar):
    d.rectangle((x0, y0, x1, y1), fill=mortar)
    for j, y in enumerate(range(y0, y1 + 1, bh)):
        x = x0 - (j % 2) * bw // 2
        while x <= x1:
            w = bw + r.choice((-3, 0, 0, 3))
            c = mul(r.choice(cols), r.uniform(.92, 1.08))
            a, b, e = max(x0, x), min(x1, x + w - 2), min(y1, y + bh - 2)
            if b > a:
                d.rectangle((a, y, b, e), fill=c)
                d.line((a, y, b, y), fill=mul(c, 1.2))
                d.line((a, e, b, e), fill=mul(c, .82))
                if r.random() < .3:
                    p = r.randint(a, b)
                    d.line((p, y + 1, p + 1, y + 2), fill=mul(c, .72))
            x += w


def bars(d, x, y, n, c):
    """A little pyramid of ingots standing on y."""
    for row, k in enumerate((n, n - 1) if n > 1 else (n,)):
        for i in range(k):
            a, b = x + i * 7 + row * 3, y - 3 - row * 3
            d.rectangle((a - 1, b - 1, a + 6, b + 3), fill=INK)
            d.rectangle((a, b, a + 5, b + 2), fill=c)
            d.line((a, b, a + 5, b), fill=mul(c, 1.35))
            d.line((a + 5, b + 1, a + 5, b + 2), fill=mul(c, .65))


@functools.lru_cache(None)
def room():
    r = random.Random(12)
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    stone(d, r, 0, W - 1, 18, G, 15, 6, [(80, 67, 66), (88, 74, 71), (74, 62, 64), (92, 78, 72)], (44, 34, 34))
    metals = [c3(SHELF_METALS[k]) for k in ("bronze", "iron", "steel", "gold", "silver")] + [c3("#58a8d8"), c3("#7a58b0"), c3("#d06a3c")]
    for x0, x1 in SHELVES:
        for y in (30, 41):
            x = x0 + 3
            while x + 13 < x1:
                n = 3 if x + 20 < x1 and r.random() < .4 else 2
                bars(d, x, y - 1, n, r.choice(metals))
                x += n * 7 + r.choice((2, 3, 5))
            box(d, x0, y, x1, y + 1, (134, 88, 52))
            for bx in (x0 + 3, x1 - 3):
                d.line((bx, y + 3, bx, y + 4), fill=INK)
    for w in WINDOWS:
        box(d, w - 4, WIN_Y0 - 3, w + WIN_W + 3, WIN_Y1 + 2, (132, 114, 104))
        for y in range(WIN_Y0 - 3, WIN_Y1 + 2, 5):
            d.line((w - 4, y, w - 2, y), fill=(74, 60, 56))
            d.line((w + WIN_W + 1, y + 2, w + WIN_W + 3, y + 2), fill=(74, 60, 56))
        box(d, w - 6, WIN_Y1 + 2, w + WIN_W + 5, WIN_Y1 + 4, (150, 130, 116))
    for x in LIFTS:  # the lava works' bucket shaft, up through the forge
        d.rectangle((x - 13, 18, x + 13, G), fill=INK)
        d.rectangle((x - 9, 18, x + 9, G), fill=(30, 20, 20))
        for a in (x - 12, x + 10):
            d.rectangle((a, 18, a + 2, G), fill=(92, 92, 102))
            d.line((a, 18, a, G), fill=(138, 138, 148))
            for y in range(21, G, 6):
                d.point((a + 1, y), fill=(188, 186, 190))
    for x in CANDLES:
        d.line((x - 3, 30, x + 3, 30), fill=INK)
        d.line((x - 2, 29, x + 2, 29), fill=(104, 104, 114))
        d.line((x, 31, x, 33), fill=(58, 56, 62))
        d.rectangle((x - 1, 25, x + 1, 28), fill=(236, 226, 204))
        d.line((x + 1, 26, x + 1, 28), fill=(196, 178, 150))
    # flagstones, wider as they come nearer
    d.rectangle((0, G, W, H), fill=(52, 42, 42))
    y = G + 1
    for k, h in enumerate((3, 4, 5, 6, 6)):
        x = -r.randint(0, 20)
        while x < W:
            w = 18 + k * 5 + r.randint(-3, 5)
            c = mul(r.choice([(102, 90, 86), (110, 96, 90), (94, 84, 84)]), r.uniform(.92, 1.06))
            d.rectangle((x, y, x + w - 2, y + h - 2), fill=c)
            d.line((x, y, x + w - 2, y), fill=mul(c, 1.16))
            if r.random() < .35:
                a = x + r.randint(3, w - 5)
                d.line((a, y + 1, a + r.randint(-2, 2), y + h - 2), fill=mul(c, .7))
            x += w
        y += h
    for _ in range(200):
        d.point((r.randrange(W), r.randrange(G + 2, H)), fill=(58, 48, 48))
    d.rectangle((0, CH0 - 2, W, CH1 + 2), fill=INK)  # the channel's kerbs
    d.line((0, CH0 - 2, W, CH0 - 2), fill=(142, 122, 110))
    d.line((0, CH1 + 1, W, CH1 + 1), fill=(150, 130, 116))
    for x in range(0, W, 19):
        d.point([(x, CH0 - 2), (x + 8, CH1 + 1)], fill=(70, 56, 54))
    d.rectangle((0, 17, W, 19), fill=INK)  # the beam
    d.rectangle((0, 0, W, 18), fill=(86, 56, 38))
    d.line((0, 18, W, 18), fill=(120, 80, 52))
    for x in range(20, W, 48):
        d.rectangle((x, 17, x + 4, 20), fill=INK)
        d.rectangle((x + 1, 17, x + 3, 19), fill=(96, 98, 108))
    for x in GRATES:
        d.rectangle((x - 12, 57, x + 12, 63), fill=INK)
    return im


@functools.lru_cache(None)
def masks():
    """What glows by itself (lava, windows): never shaded."""
    a = Image.new("L", (W, H))
    d = ImageDraw.Draw(a)
    for w in WINDOWS:
        d.rectangle((w, WIN_Y0, w + WIN_W - 1, WIN_Y1), fill=255)
    return np.asarray(a) > 0


def view(li, look, t):
    """Out of the window: the smoking mountain the lava comes from."""
    h = WIN_Y1 - WIN_Y0 + 1
    im = Image.new("RGB", (WIN_W, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        d.line((0, y, WIN_W, y), fill=tuple(int(li.top[i] + (li.bot[i] - li.top[i]) * y / h) for i in range(3)))
    if look == "night":
        r = random.Random(3)
        for j in range(10):
            if math.sin(TAU * (t * 2 + j * .37)) > -.5:
                d.point((r.randrange(WIN_W), r.randrange(9)), fill=(206, 216, 246))
    k = {"night": .4, "dawn": .8, "day": 1.15, "dusk": .7}[look]
    sm = {"night": (74, 66, 84), "dawn": (206, 170, 176), "day": (222, 222, 228), "dusk": (150, 104, 116)}[look]
    for j in range(5):  # its smoke leans off on the wind
        p = (t + j / 5) % 1
        x, y, q = 17 + p * 13, 6 - p * 6 + math.sin(TAU * p) * .7, 1 + p * 2.4
        d.ellipse((x - q, y - q * .7, x + q, y + q * .7), fill=sm)
    d.polygon([(0, 13), (6, 11), (12, 7), (15, 5), (19, 5), (22, 8), (28, 11), (34, 13), (34, h), (0, h)], fill=mul((104, 88, 96), k))
    d.polygon([(19, 5), (22, 8), (28, 11), (34, 13), (34, h), (20, h)], fill=mul((78, 66, 78), k))
    hot = .5 + .5 * math.sin(TAU * t * 2)
    d.line((15, 5, 19, 5), fill=(255, 150 + int(60 * hot), 70))
    d.line([(17, 6), (16, 8), (18, 10), (17, 12)], fill=(255, 118 + int(40 * hot), 48))
    d.polygon([(0, 15), (8, 13), (20, 15), (34, 13), (34, h), (0, h)], fill=mul((58, 78, 58), k))
    for x in (3, 7, 27, 31):
        d.polygon([(x, 10 + x % 3), (x - 2, 16), (x + 2, 16)], fill=mul((40, 62, 50), k))
    d.line((WIN_W // 2 - 1, 0, WIN_W // 2 - 1, h), fill=(70, 68, 76))
    d.line((WIN_W // 2, 0, WIN_W // 2, h), fill=(40, 38, 44))
    d.line((0, 9, WIN_W, 9), fill=(58, 56, 64))
    return im


def lava(v):
    v = max(0, min(.999, v))
    return ((196, 52, 28), (232, 92, 34), (252, 146, 48), (255, 198, 84), (255, 240, 168))[int(v * 5)]


def moving(im, look, t):
    li = library.Light(HOUR[look])
    v = view(li, look, t)
    for w in WINDOWS:
        im.paste(v, (w, WIN_Y0))
    d = ImageDraw.Draw(im)
    for x in LIFTS:
        for j in range(-1, 5):  # full buckets up the left, empty ones down the right (one spacing in a half loop)
            y = G - 1 - (j + t * 2 % 1) * 11
            if 16 < y < G + 6:
                d.rectangle((x - 8, y - 4, x - 2, y + 1), fill=INK)
                d.rectangle((x - 7, y - 2, x - 3, y), fill=(104, 104, 114))
                d.line((x - 7, y - 3, x - 3, y - 3), fill=(255, 214, 110))
            y = 19 + (j + t * 2 % 1) * 11
            if 16 < y < G:
                d.rectangle((x + 2, y - 3, x + 8, y + 2), fill=INK)
                d.rectangle((x + 3, y - 2, x + 7, y), fill=(82, 82, 92))
        for y in range(19, G):
            up = (y + int(t * 2 * 12)) % 3
            if up:
                d.point((x - 5, y), fill=(120, 116, 118) if im.getpixel((x - 5, y)) == (30, 20, 20) else im.getpixel((x - 5, y)))
        d.rectangle((x - 13, 17, x + 13, 18), fill=(120, 80, 52))
        d.rectangle((x - 13, CH0 - 2, x + 13, CH0 - 2), fill=(142, 122, 110))


def flow(a, look, t, f):
    """The lava: along the channel and under the floor's grates."""
    px = a.load()
    for x in range(W):
        for y in range(CH0, CH1 + 1):
            u = x - t * 80  # 80 px a loop: every wave below divides it
            v = .56 + .2 * math.sin(TAU * u / 40 + y) + .14 * math.sin(TAU * u / 16 + y * 2.1) + .12 * math.sin(TAU * (x / 60 + t * 2))
            crust = math.sin(TAU * u / 80 + y * .9) + math.sin(TAU * u / 20 + y * 2.6) > .95
            px[x, y] = (92, 34, 26) if crust else lava(v - (.04 if y == CH0 + 1 else .26))
    for i, x in enumerate(GRATES):
        for gx in range(x - 11, x + 12):
            for y in range(58, 63):
                if (gx - x) % 3 == 1 or y == 60:
                    px[gx, y] = (70, 66, 74) if y != 58 else (112, 108, 116)
                else:
                    px[gx, y] = lava(.3 + .2 * math.sin(TAU * (t * 2 + gx / 14 + i * .3)) + .18 * math.sin(TAU * (t * 3 - gx / 9 + y / 7)))


@functools.lru_cache(None)
def lava_mask():
    a = np.zeros((H, W), bool)
    a[CH0:CH1 + 1] = True
    for x in GRATES:
        a[58:63, x - 11:x + 12] = True
    return a


def salamander(d, x, y, t):
    """The forge's pet, basking on a warm grate: it breathes, blinks and its tail curls."""
    br = 1 if math.sin(TAU * t * 2) > 0 else 0
    c, spot = (214, 92, 48), (255, 206, 92)
    tail = [(x - 7, y), (x - 11, y), (x - 14, y - 1 - (math.sin(TAU * t) > 0) * 1), (x - 16, y - 3 - (math.sin(TAU * t) > .5))]
    d.line(tail, fill=INK, width=4)
    d.rectangle((x - 8, y - 4 - br, x + 5, y + 1), fill=INK)
    d.rectangle((x + 4, y - 6, x + 11, y), fill=INK)
    d.line(tail, fill=c, width=2)
    d.rectangle((x - 7, y - 3 - br, x + 4, y), fill=c)
    d.line((x - 6, y - 3 - br, x + 3, y - 3 - br), fill=(240, 130, 66))
    d.rectangle((x + 5, y - 5, x + 10, y - 1), fill=c)
    d.line((x + 5, y - 5, x + 9, y - 5), fill=(240, 130, 66))
    d.point([(x - 5, y - 2), (x - 1, y - 2), (x + 2, y - 1), (x + 6, y - 4)], fill=spot)
    d.point((x + 9, y - 3), fill=INK if (t * 4) % 1 > .12 else c)
    for a in (x - 5, x + 3):
        d.line((a, y + 1, a + 1, y + 1), fill=(160, 62, 36))


@functools.lru_cache(None)
def fields(look):
    li = library.Light(HOUR[look])
    glow = np.zeros((H, W))
    for w in WINDOWS:
        q = np.sqrt(((XX - w - 17) / 50) ** 2 + ((YY - 32) / 34) ** 2)
        glow = np.maximum(glow, np.clip(1 - q, 0, 1) ** 1.6)
    chan = np.clip(1 - np.abs(YY - 48) / 20, 0, 1) ** 2
    return glow, chan, np.array(li.ray[:3], np.float64) / 255


@functools.lru_cache(8)
def back(look, f):
    """Room frame f of N: 960 x 72."""
    t = f / N
    im = room().copy()
    moving(im, look, t)
    lv = Image.new("RGB", (W, H))
    flow(lv, look, t, f)
    alb = np.asarray(im, np.float64)
    amb, win, cand, hot, _ = LOOKS[look]
    glow, chan, ray = fields(look)
    L = np.zeros((H, W, 3)) + amb
    L += (glow * .5 * win)[..., None] * ray
    warm, fire = np.array((1, .74, .44)), np.array((1, .46, .18))
    for j, x in enumerate(CANDLES):
        x0, x1 = max(0, x - 44), min(W, x + 45)
        q = np.sqrt(((XX[:, x0:x1] - x) / 42) ** 2 + ((YY[:, x0:x1] - 24) / 30) ** 2)
        fl = 1 + .08 * math.sin(TAU * (t * 3 + j * .3)) + .05 * math.sin(TAU * (t * 7 + j))
        L[:, x0:x1] += (np.clip(1 - q, 0, 1) ** 2 * fl * cand * 1.0)[..., None] * warm
    wave = 1 + .13 * np.sin(TAU * (XX / 80 - t)) + .08 * np.sin(TAU * (XX / 32 - t * 3))
    L += (chan * wave * hot * .95)[..., None] * fire
    for j, x in enumerate(GRATES):
        x0, x1 = max(0, x - 46), min(W, x + 47)
        q = np.sqrt(((XX[:, x0:x1] - x) / 44) ** 2 + ((YY[:, x0:x1] - 60) / 24) ** 2)
        L[:, x0:x1] += (np.clip(1 - q, 0, 1) ** 1.7 * (1 + .12 * math.sin(TAU * (t * 2 + j * .3))) * hot * 1.1)[..., None] * fire
    for x in LIFTS:
        q = np.sqrt(((XX - x + 4) / 22) ** 2 + ((YY - 36) / 34) ** 2)
        L += (np.clip(1 - q, 0, 1) ** 1.5 * hot * .7)[..., None] * fire
    rgb = np.where(masks()[..., None], alb, alb * L)
    rgb = np.where(lava_mask()[..., None], np.asarray(lv, np.float64), rgb)
    q = np.clip(rgb, 0, 255) / 255 * 15 + DITHER * .9
    out = Image.fromarray((np.clip(np.floor(q + .5), 0, 15) * 17).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(out)
    for j, x in enumerate(CANDLES):
        s = math.sin(TAU * (t * 3 + j * .37))
        d.line((x, 22, x, 24), fill=(255, 158, 60))
        d.point((x, 23), fill=(255, 244, 190))
        d.point((x + (1 if s > .6 else -1 if s < -.7 else 0), 21), fill=(255, 206, 110))
    r = random.Random(4)  # embers off the lava
    for i in range(150):
        x, s, ph = r.uniform(0, W - 1), r.choice((1, 2)), r.random()
        if i % 3 == 0:
            x = r.choice(GRATES) + r.uniform(-10, 10)
        p = (t * s + ph) % 1
        y = (59 if i % 3 == 0 else 47) - p * r.uniform(14, 34)
        x += 2.5 * math.sin(TAU * (p * 2 + ph))
        if y > 19 and p < .85:
            d.point((int(x) % W, int(y)), fill=(255, 216, 120) if p < .3 else (255, 142, 56) if p < .6 else (180, 66, 40))
    salamander(d, 404, 57, t)
    return out


# ---------------------------------------------------------------- the smiths

STEPS = 12  # frames in one loop of the hands: a second
RECIPES = {  # name, kind, finished item, ore
    "bar_copper": ("Copper Bar", "smelt", "bar_copper", "ore_copper"),
    "bar_steel": ("Steel Bar", "smelt", "bar_steel", "ore_iron"),
    "bar_gold": ("Gold Bar", "smelt", "bar_gold", "ore_gold"),
    "bar_starforged": ("Starforged Bar", "smelt", "bar_starforged", "ore_skyshard"),
    "bar_astralite": ("Astralite Bar", "smelt", "bar_astralite", "ore_astralite"),
    "bronze_sword": ("Bronze Sword", "smith", "bronze_sword", "bar_bronze"),
    "iron_helmet": ("Iron Helmet", "smith", "iron_helmet", "bar_iron"),
    "steel_platebody": ("Steel Platebody", "smith", "steel_platebody", "bar_steel"),
    "duskite_shield": ("Duskite Shield", "smith", "duskite_shield", "bar_duskite"),
    "starsteel_sword": ("Starsteel Sword", "smith", "starsteel_sword", "bar_starsteel"),
    "aurorite_platelegs": ("Aurorite Platelegs", "smith", "aurorite_platelegs", "bar_aurorite"),
    "nails_iron": ("Iron Nails", "smith", "nails_iron", "bar_iron"),
}
KINDS = ["smelt", "smith"]
PARTS = 5
ST, BX, TOP = 22, 23, 34  # the station's x in the lane; the anvil's middle and face on the 48 px station frame
FX0, FX1, FTOP = 20, 41, 19  # the furnace on that frame
MOUTH, POUR, MOULD = (25, 34), (12, 29), (10, 44)


def sprite(name, flip=False):
    a = np.asarray(m.art("Items/" + name)).copy()
    a[a[..., 3] < 200] = 0  # its painted shadow
    a = Image.fromarray(a, "RGBA")
    return a.crop(a.getbbox())


def cooling(a, k):
    """Its own colours under a last red glow (a multiply, so pale steel goes ember red and not pink)."""
    q = np.asarray(a).astype(np.float64)
    q[..., :3] *= np.array((1 - .08 * k, 1 - .62 * k, 1 - .8 * k))
    return Image.fromarray(q.astype(np.uint8), "RGBA")


def pull(f):
    """The bellows chain, 0 up .. 1 pulled down."""
    return .5 - .5 * math.cos(TAU * min(1, f / 5) / 2) if f <= 5 else .5 + .5 * math.cos(math.pi * (f - 5) / 7)


HAMMER = [(0, 31, 18, 29, 10, 0), (3, 30, 17, 26, 10, 0), (5, 35, 0, 42, 0, 1), (6, 35, 0, 42, 0, 1), (8, 33, 19, 35, 11, 0)]


def heights(rid, s):
    """How tall the work stands at part s."""
    h = sprite(RECIPES[rid][2]).height
    return max(8, round(h * (.3, .45, .66, .86, 1)[s]))


@functools.lru_cache(None)
def smith(who, kind, s, f):
    """A smith at part s of the work, frame f of the hands' loop."""
    look = anim.LOOKS[who]
    skin = hexc(look["skin"])
    steel, wood = hexc(anim.AXE_METALS["iron"]), hexc("#7a5130")
    n = lambda p: (p[0] / 48.0, p[1] / 48.0)
    if kind == "smelt":
        dip = 1 if pull(f) > .6 and s < 4 else 0
    else:  # the blow lands on the work's top, higher as it takes shape (one pose a part, whatever the recipe)
        y = TOP - (9, 11, 15, 19, 21)[s]
        keys = []
        for k in HAMMER:
            keys.append((k[0], k[1], k[2] or y + 2, k[3], k[4] or y - 1, k[5]))
        i = max(j for j, k in enumerate(keys) if k[0] <= f)
        a, b = keys[i], keys[(i + 1) % len(keys)]
        e = b[0] if b[0] > a[0] else STEPS
        q = (f - a[0]) / (e - a[0])
        hx, hy, tx, ty = [round(u + (v - u) * q) for u, v in zip(a[1:5], b[1:5])]
        dip = 1 if f in (5, 6) else 0
    body = arms.nearer(anim.player_pose(0, dip, who, None, "chop", arm=False), 5)

    def grip(c, h, far=False):
        arms.arm(c, [(.36, .60 + dip / 48), n(h)], skin, far=far)

    def tongs(c, h, t):
        dx, dy = t[0] - h[0], t[1] - h[1]
        ln = math.hypot(dx, dy)
        ox, oy = -dy / ln * .9, dx / ln * .9
        for k in (1, -1):
            c.line([n((h[0] + ox * k, h[1] + oy * k)), n((t[0] - ox * k, t[1] - oy * k))], (62, 64, 74, 255), .03)
        c.line([n(h), n(t)], (150, 154, 166, 255), .014)

    def draw(c):
        if kind == "smelt":
            if s < 4:
                far = (33, 17 + round(5 * pull(f)))
                grip(c, far, True)
                body(c)
                h = (31, 31)
                tongs(c, h, (MOUTH[0] + ST - 4, MOUTH[1]))
            else:
                grip(c, (29, 27), True)
                body(c)
                h = (29, 21)
                tongs(c, h, (POUR[0] + ST, POUR[1] - 3))
            grip(c, h)
            return
        hold = (32, 32)
        grip(c, hold, True)
        body(c)
        tongs(c, hold, (38, TOP - 3))
        arms.hand(c, hold[0] / 48, hold[1] / 48, skin, True)
        grip(c, (hx, hy))
        dx, dy = tx - hx, ty - hy
        ln = math.hypot(dx, dy) or 1
        c.line([n((hx - dx / ln * 2, hy - dy / ln * 2)), n((tx, ty))], wood, .045)
        px, py = -dy / ln, dx / ln  # the head lies across the handle
        a, b = (tx - px * 2.6, ty - py * 2.6), (tx + px * 2.6, ty + py * 2.6)
        c.line([n(a), n(b)], steel, .1)
        c.line([n((a[0] - .5, a[1] - 1)), n((b[0] - .5, b[1] - 1))], shade(steel, 1.35), .02)
        arms.hand(c, hx / 48, hy / 48, skin)
    return anim.render48(draw)


def halo(im, cx, cy, rx, ry, k):
    """Firelight on the wall behind the work: flat steps of orange, like the strips' own dithered glows."""
    px = im.load()
    for y in range(48):
        for x in range(48):
            q = 1 - math.hypot((x - cx) / rx, (y - cy) / ry)
            if q > 0:
                v = q * k * 4 + (DITHER[y, x, 0]) * .9
                a = int(max(0, min(3, math.floor(v + .5)))) * 30
                if a:
                    px[x, y] = (255, 128, 44, a)


@functools.lru_cache(None)
def station(kind, s, f):
    im = Image.new("RGBA", (48, 48))
    d = ImageDraw.Draw(im)
    if kind == "smith":
        halo(im, BX, 26, 24, 22, (.9, .85, .75, .6, .35)[s])
        d.ellipse((5, 42, 41, 47), fill=(0, 0, 0, 80))
        box(d, 14, 41, 32, 45, (122, 80, 50))  # the stump, iron banded
        for x in (18, 23, 28):
            d.line((x, 42, x, 45), fill=(86, 54, 36))
        d.line((14, 43, 32, 43), fill=(96, 98, 108))
        iron = (92, 96, 110)
        d.polygon([(4, 34), (37, 34), (37, 37), (32, 39), (28, 39), (28, 41), (18, 41), (18, 39), (14, 39), (8, 37)], fill=iron, outline=INK)
        d.rectangle((19, 38, 27, 41), fill=(68, 70, 82))
        d.line((6, 35, 36, 35), fill=(178, 182, 196))
        d.line((9, 36, 36, 36), fill=(116, 120, 136))
        d.line((36, 36, 36, 37), fill=(60, 62, 72))
        return im
    p = pull(f) if s < 4 else 0
    halo(im, 24, 33, 26, 24, .7 + .3 * p)
    d.ellipse((0, 42, 46, 47), fill=(0, 0, 0, 80))
    br = (150, 134, 126)
    # chimney, then the body
    box(d, 31, 0, 38, FTOP, mul(br, .82))
    for y in range(3, FTOP, 4):
        d.line((31, y, 37, y), fill=(74, 60, 58))
    d.polygon([(FX0 - 1, 46), (FX0 - 1, 25), (FX0 + 5, FTOP - 1), (FX1 - 3, FTOP - 1), (FX1 + 1, 24), (FX1 + 1, 46)], fill=INK)
    d.polygon([(FX0, 45), (FX0, 25), (FX0 + 5, FTOP), (FX1 - 4, FTOP), (FX1, 24), (FX1, 45)], fill=br)
    for j, y in enumerate(range(FTOP + 4, 45, 5)):
        d.line((FX0, y, FX1, y), fill=(82, 66, 64))
        d.line((FX0, y + 1, FX1, y + 1), fill=mul(br, 1.2))
        for x in range(FX0 + 3 + j % 2 * 4, FX1, 8):
            d.line((x, y - 4, x, y), fill=(82, 66, 64))
    d.line((FX1, 25, FX1, 45), fill=mul(br, .66))
    for y in (24, 42):  # iron bands
        d.line((FX0, y, FX1, y), fill=(66, 66, 76))
        d.line((FX0, y - 1, FX1, y - 1), fill=(118, 120, 132))
    d.rectangle((FX0 - 1, 28, FX0 + 12, 40), fill=INK)  # the mouth
    d.polygon([(FX0 - 1, 28), (FX0 + 9, 28), (FX0 + 12, 31), (FX0 + 12, 40), (FX0 - 1, 40)], fill=(60, 22, 18), outline=INK)
    r = random.Random(7)
    for x in range(FX0, FX0 + 12):
        h = 3.5 + 3 * p + 2.2 * math.sin(TAU * (f / STEPS * r.choice((1, 2, 3)) + r.random()))
        for y in range(int(max(2, h))):
            d.point((x, 39 - y), fill=(255, 238, 160) if y < h * .35 else (255, 172, 62) if y < h * .7 else (224, 86, 40))
    # the bellows on top, squeezed by the chain
    top = 11 + round(3 * p)
    d.polygon([(17, 17), (29, 18), (29, top + 3), (17, top)], fill=(134, 78, 50), outline=INK)
    for x in (20, 23, 26):
        d.line((x, top + 2, x, 16), fill=(94, 52, 36))
    d.line((16, top, 29, top + 3), fill=INK, width=3)
    d.line((16, top, 29, top + 3), fill=(176, 122, 74))
    d.line((16, 18, 29, 18), fill=(176, 122, 74))
    d.line((11, top - 1, 17, top), fill=INK, width=3)
    d.line((11, top - 1, 17, top), fill=(150, 152, 164))
    for y in range(top + 1, 17 + round(5 * p) - (0 if s < 4 else 0)):
        if y % 2:
            d.point((11, y), fill=(176, 178, 188))
        else:
            d.point((11, y), fill=(86, 88, 98))
    # the ingot mould
    x, y = MOULD
    box(d, x - 9, y - 1, x + 9, y + 1, (112, 96, 90))
    box(d, x - 8, y - 5, x + 8, y - 2, (84, 86, 98), 1.5)
    d.line((x - 6, y - 5, x + 6, y - 5), fill=INK)
    return im


def crucible(ore, melt, tilt):
    c = Image.new("RGBA", (20, 20))
    d = ImageDraw.Draw(c)
    d.polygon([(4, 6), (15, 6), (13, 15), (6, 15)], fill=INK + (255,))
    d.polygon([(5, 7), (14, 7), (12, 14), (7, 14)], fill=(176, 112, 84))
    d.line((6, 8, 7, 13), fill=(214, 150, 112))
    d.line((13, 8, 12, 13), fill=(122, 72, 58))
    if melt < 1:  # lumps of the recipe's ore, sinking and reddening as they melt
        lump = sprite(ore).resize((8, 6), 0)
        lump = heated(lump, .25 + .5 * melt, melt * .9)
        c.alpha_composite(lump, (6, 1 + round(melt * 4)))
    if melt > 0:
        d.rectangle((5, 6, 14, 6 + (melt > .6)), fill=heat_col(.4 + .55 * melt))
    else:
        d.line((5, 7, 14, 7), fill=(122, 72, 58))
    return c.rotate(-tilt, resample=Image.NEAREST, center=(10, 10))


@functools.lru_cache(None)
def finished(rid):
    """The finished item on the station frame: on the anvil, or in the mould."""
    a = sprite(RECIPES[rid][2])
    im = Image.new("RGBA", (48, 48))
    if RECIPES[rid][1] == "smelt":
        a = a.resize((20, 13), Image.NEAREST)
        im.alpha_composite(a, (MOULD[0] - 10, MOULD[1] - 14))
    else:
        im.alpha_composite(a, (BX - a.width // 2, TOP - a.height + 1))
    return im


@functools.lru_cache(None)
def piece(rid, s):
    """The work at part s of 5; 5 the finished item."""
    _, kind, item, raw = RECIPES[rid]
    if s >= 5:
        return finished(rid)
    im = Image.new("RGBA", (48, 48))
    if kind == "smelt":
        if s < 4:
            im.alpha_composite(crucible(raw, (0, .35, .7, 1)[s], 0), (MOUTH[0] - 10, MOUTH[1] - 9))
        else:
            im.alpha_composite(crucible(raw, 1, -62), (POUR[0] - 10, POUR[1] - 11))
        return im
    a = sprite(item)
    h = heights(rid, s)
    if s == 0:  # the bar itself, white hot
        a = sprite(raw)
    elif s < 4:  # beaten up into the shape
        w = round(a.width * (0, .8, .9, 1)[s])
        a = a.resize((w, h), Image.NEAREST)
    # white, yellow, orange, then a dull red with its own colours showing through
    a = cooling(a, .9) if s == 4 else heated(a, (.92, .84, .68, .5)[s], (1, 1, 1, .92)[s])
    if s and s < 4:  # plain metal yet: its details come up as it nears done
        q = np.asarray(a).copy()
        g = np.array(heat_col((0, .84, .68, .5)[s])[:3], float)
        k = (0, .8, .55, .2)[s]
        body = (q[..., 3] > 0) & (q[..., :3].sum(axis=2) > 130)
        q[body, :3] = (q[body, :3] * (1 - k) + g * k).astype(np.uint8)
        a = Image.fromarray(q, "RGBA")
    im.alpha_composite(a, (BX - a.width // 2, TOP - a.height + 1))
    return im


@functools.lru_cache(None)
def fx(rid, s, f):
    """What flies off the work: sparks and a flash on the blow; flames, the pour, smoke."""
    _, kind, item, _ = RECIPES[rid]
    im = Image.new("RGBA", (48, 48))
    d = ImageDraw.Draw(im)
    if kind == "smith":
        y0, x0 = TOP - (9, 11, 15, 19, 21)[s] + 2, 20
        p = (f - 5) % STEPS
        if p < 7:
            r = random.Random(s * 7 + 3)
            for i in range((16, 16, 14, 12, 9)[s]):
                a, v = r.uniform(-math.pi * 1.02, .02), r.uniform(1.5, 3.8)
                at = lambda q: (x0 + math.cos(a) * v * q, y0 + math.sin(a) * v * q * .8 + .3 * q * q)
                q = p + .8
                if at(q)[1] < 46 and p < r.randint(4, 7):
                    d.line(at(q - .8) + at(q), fill=heat_col(1.0 - p * .13)[:3] + (255,))
        if p < 2:
            for a in range(0, 360, 45):
                ln = (7 if a % 90 == 0 else 4) - p * 3
                d.line((x0, y0, x0 + math.cos(math.radians(a)) * ln, y0 + math.sin(math.radians(a)) * ln), fill=(255, 248, 208))
            d.rectangle((x0 - 1, y0 - 1, x0 + 1, y0 + 1), fill=(255, 255, 255))
        for j in range(3):  # heat rising off it
            q = (f / STEPS + j / 3) % 1
            if s < 4:
                d.point((17 + j * 6 + round(math.sin(q * 7 + j)), TOP - heights(rid, s) - 1 - int(q * 7)), fill=(255, 178, 92, int(220 * (1 - q))))
        return im
    p = pull(f) if s < 4 else 0
    if s < 4:  # flames lick up in front of the crucible
        r = random.Random(3)
        for x in range(FX0, FX0 + 11):
            h = 1.6 + 2 * p + 1.5 * math.sin(TAU * (f / STEPS * r.choice((2, 3)) + r.random()))
            for y in range(int(max(0, h))):
                d.point((x, 39 - y), fill=(255, 236, 150) if y < 1 else (255, 164, 58) if y < 3 else (224, 86, 40))
        if f >= 3 and f < 10:  # the squeeze drives sparks out of the mouth
            r = random.Random(11)
            for i in range(7):
                q = f - 3 + r.random()
                x, y = 20 - q * r.uniform(.5, 1.5), 33 - q * r.uniform(.3, 1.8) + q * q * .16
                d.point((x, y), fill=heat_col(1 - q * .09)[:3] + (255,))
    else:  # the pour
        x, y = POUR[0] - 6, POUR[1] - 2
        d.line((x, y, x, MOULD[1] - 5), fill=(255, 190, 76), width=2)
        for q in range(y, MOULD[1] - 5):
            if (q - f * 2) % 4 < 2:
                d.point((x, q), fill=(255, 250, 210))
        w = 3 + f
        d.line((max(MOULD[0] - 7, x - w), MOULD[1] - 5, min(MOULD[0] + 7, x + w), MOULD[1] - 5), fill=(255, 226, 130))
        r = random.Random(f)
        for i in range(5):
            d.point((x + r.randint(-6, 7), MOULD[1] - 6 - r.randint(0, 6)), fill=r.choice([(255, 240, 170), (255, 170, 66)]))
    return im


@functools.lru_cache(None)
def hop(rid, k):
    """The finished piece on its way to the pile, frame k of 6: still glowing as it leaves, its own colours as it lands."""
    a = finished(rid)
    return cooling(a, max(0, .75 - k * .17))


@functools.lru_cache(None)
def pile(rid, n):
    """Beside the station, on a 24 x 24 frame, feet at 23: bars stack up on a pallet, gear fills a crate."""
    im = Image.new("RGBA", (24, 24))
    d = ImageDraw.Draw(im)
    a = sprite(RECIPES[rid][2])
    d.ellipse((1, 20, 23, 23), fill=(0, 0, 0, 70))
    if RECIPES[rid][1] == "smelt":
        q = np.asarray(a)
        q = q[(q[..., 3] > 0) & (q[..., :3].sum(axis=2) > 130)][:, :3]
        c = tuple(int(v) for v in np.median(q, axis=0))
        box(d, 1, 19, 22, 20, (146, 98, 58))
        for x in (3, 11, 19):
            d.rectangle((x, 21, x + 1, 22), fill=INK)
        for i in range(n):
            x, y = [(1, 15), (8, 15), (15, 15), (5, 11), (12, 11)][i]
            d.rectangle((x - 1, y - 1, x + 7, y + 3), fill=INK)
            d.rectangle((x, y, x + 6, y + 2), fill=c)
            d.line((x + 1, y, x + 5, y), fill=mul(c, 1.4))
            d.line((x + 6, y + 1, x + 6, y + 2), fill=mul(c, .65))
        return im
    a = a.resize((max(4, a.width // 2), max(4, a.height // 2)), 0)
    d.rectangle((3, 11, 20, 15), fill=(58, 36, 24))
    for i in range(n):
        im.alpha_composite(a, (max(0, min(24 - a.width, 3 + (i * 7) % 15 - a.width // 6)), max(0, 17 - a.height + (i % 2))))
    box(d, 3, 14, 20, 21, (128, 86, 54))
    d.line((3, 18, 20, 18), fill=(84, 54, 36))
    for x in (4, 19):
        d.line((x, 14, x, 21), fill=(104, 106, 118))
    return im


# ---------------------------------------------------------------- the bar

def tint(im, look):
    if look == "day":
        return im
    a = np.asarray(im).astype(np.float64)
    a[..., :3] *= np.array(LOOKS[look][4]) / 255
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def bar(w, rid, crew=1, look="day", f=20, S=1, card=True):
    """f: frame at 12 a second. Laid out with the built strips' numbers (craft-strip/make.py)."""
    Hh, portrait, Z = 144, w < 700, 3
    t = f / FPS
    bg = back(look, f % N).resize((W * Z, H * Z), 0)
    ox = (W * Z - w) // 2
    im = bg.crop((ox, OFF * Z, ox + w, OFF * Z + Hh)).convert("RGBA")
    pad = 4 if portrait else 12
    ww = w - 2 * pad
    scales = [3] + [2] * (crew - 1)
    spare = ww - sum(70 * s for s in scales)
    fits = crew == 1 or spare >= 0
    gap = spare / (crew + 1) if fits else spare / (crew - 1)
    x = gap if fits else 0
    d = ImageDraw.Draw(im)
    kind = RECIPES[rid][1]
    for i, sc in enumerate(scales):
        X, floor = int(pad + x), Hh - (18 if i == 0 else 26)
        step = ww if crew == 1 else 70 * sc + gap - 32 * (sc - 2)
        at = t + i * 1.7 * SECS
        cuts, since = int(at / SECS), at % SECS
        p, k = since / SECS, int(at * FPS) % STEPS
        s = min(4, int(p * 5))

        def al(a, left, up=0, lit=False):
            a = (a if lit else tint(a, look)).resize((a.width * sc, a.height * sc), 0)
            y, l = floor - a.height - int(up * sc), X + int(left * sc)
            if l < w and l + a.width > 0 and y + a.height > 0:
                im.alpha_composite(a, (max(0, l), max(0, y)), (max(0, -l), max(0, -y)))
        fly = cuts and since < .5
        n = cuts - 1 if fly else cuts
        al(station(kind, s, k), ST)
        if i == 0 or step >= 150:
            al(pile(rid, 0 if n == 0 else (n - 1) % 5 + 1), 64)
        if not (fly and kind == "smith"):
            al(piece(rid, s), ST, lit=kind == "smith")
        al(smith(m.WHO[i], kind, s, k), 0)
        al(fx(rid, s, k), ST, lit=True)
        if fly:
            q = since / .5
            far = 44 if kind == "smelt" else 30
            al(hop(rid, int(q * 6)), ST + far * q, (32 if kind == "smelt" else 14) * q * (1 - q) - (0 if kind == "smelt" else 6) * q, lit=q < .5)
        if i:
            pw = math.floor(min(72, step - 4))
            px, y = X + 32 * sc - pw // 2, floor - 4
            d.rectangle((px, y, px + pw - 1, y + 19), fill=(13, 11, 9), outline=(138, 106, 44))
            d.rectangle((px + 1, y + 1, px + 1 + int((pw - 3) * p), y + 18), fill=(110, 88, 45))
            ic = m.item(RECIPES[rid][2], 16)
            im.paste(ic, (px + pw // 2 - 8, y + 2), ic)
        x += 70 * sc + gap
    im = im.resize((w * S, Hh * S), 0)
    if not portrait:
        d = ImageDraw.Draw(im)
        fo, tx = m.font(11 * S), RECIPES[rid][0].upper()
        tw = d.textlength(tx, font=fo) + 34 * S
        x1 = (w - 54) * S
        d.rectangle((x1 - tw, 16 * S, x1, 40 * S), fill=(13, 11, 9), outline=(138, 106, 44), width=S)
        gx = x1 - tw + 13 * S
        d.polygon([(gx - 4 * S, 28 * S), (gx, 24 * S), (gx + 4 * S, 28 * S), (gx, 32 * S)], fill=(217, 173, 85))
        d.text((gx + 11 * S, 21 * S), tx, font=fo, fill=(243, 205, 117))
    return m.frame_card(im.convert("RGB"), S) if card else im.convert("RGB")


def today(w, rid, S=1):
    verb = RECIPES[rid][1]
    im = Image.new("RGBA", (w, 144))
    bg = m.art("Anim/bg_smithing").resize((384, 144), 0)
    for x in range(0, w, 384):
        im.paste(bg, (x, 0))
    x = (w - 210) // 2
    node = "smelt_" + rid[4:] if verb == "smelt" else "smith_" + rid
    tg = m.art("Anim/%s_idle" % node).crop((0, 0, 48, 48)).resize((144, 144), 0)
    me = m.art("Anim/player_" + verb).crop((96, 0, 144, 48)).resize((144, 144), 0)
    im.alpha_composite(tg, (x + 66, -8))
    im.alpha_composite(me, (x, -8))
    d = ImageDraw.Draw(im)
    d.rectangle((x + 8, 135, x + 76, 142), fill=INK, outline=(0, 0, 0))
    d.rectangle((x + 9, 136, x + 50, 141), fill=(217, 173, 85))
    return m.frame_card(im.convert("RGB").resize((w * S, 144 * S), 0), S)


def one(a):
    return (today if a[0] == "today" else bar)(*a[1])


def gif_frame(f):
    f += 48 * 2
    ims = [bar(760, "bar_gold", 1, "night", f), bar(760, "steel_platebody", 1, "day", f), bar(760, "starsteel_sword", 3, "dusk", f)]
    o = Image.new("RGB", (ims[0].width, sum(i.height + 8 for i in ims) - 8), (18, 16, 14))
    y = 0
    for i in ims:
        o.paste(i, (0, y))
        y += i.height + 8
    return o


def sheet(rows, path, S, cols=1):
    g = 10 * S
    w, h = max(r.width for r in rows), max(r.height for r in rows)
    n = (len(rows) + cols - 1) // cols
    o = Image.new("RGB", (cols * (w + g) + g, n * (h + g) + g), (18, 16, 14))
    for i, r in enumerate(rows):
        o.paste(r, (g + i % cols * (w + g), g + i // cols * (h + g)))
    o.save(os.path.join(OUT, path))


def main(quick):
    S = 1 if quick else 2
    F = 48 * 3
    new = lambda w, r, c, l, f: ("new", (w, r, c, l, f, S))
    jobs = {
        "1-before-after.png": (1, [("today", (1250, "bar_gold", S)), new(1250, "bar_gold", 1, "day", F + 17), ("today", (1250, "steel_platebody", S)), new(1250, "steel_platebody", 1, "day", F + 30)]),
        "2-times-of-day.png": (1, [new(1250, "bar_starforged", 1, "dawn", F + 41), new(1250, "duskite_shield", 1, "day", F + 29), new(1250, "bronze_sword", 1, "dusk", F + 30), new(1250, "aurorite_platelegs", 1, "night", F + 17)]),
        "3-full-crew.png": (1, [new(1250, "bar_copper", 5, "night", F + 29), new(1250, "iron_helmet", 5, "day", F + 29)]),
        "4-phone.png": (3, [new(374, "bar_gold", 1, "night", F + 28), new(374, "starsteel_sword", 1, "day", F + 29), new(374, "steel_platebody", 5, "dusk", F + 29)]),
        "5-a-piece.png": (6, [new(374, r, 1, "dusk", F + k) for r in ("bar_gold", "steel_platebody") for k in (6, 17, 22, 30, 43, 51)]),
    }
    flat = [j for _, (_, js) in jobs.items() for j in js]
    with Pool(4) as p:
        res = iter(p.map(one, flat, 1))
        for name, (cols, js) in jobs.items():
            sheet([next(res) for _ in js], name, S, cols)
        if not quick:
            fr = p.map(gif_frame, range(0, 48), 4)
            big = Image.new("RGB", (fr[0].width, fr[0].height * 2))
            big.paste(fr[0], (0, 0))
            big.paste(fr[24], (0, fr[0].height))
            pal = big.quantize(256, Image.MEDIANCUT, dither=0)
            q = [i.quantize(palette=pal, dither=0) for i in fr]
            q[0].save(os.path.join(OUT, "6-moving.gif"), save_all=True, append_images=q[1:], duration=80, loop=0, optimize=False)


if __name__ == "__main__":
    main("quick" in sys.argv)
