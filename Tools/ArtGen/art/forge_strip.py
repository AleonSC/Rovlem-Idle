"""Smithing's work scene (WorkScene.cs strip mode, FarmStripSky.ShowLand "farmstrip_smithy"; mockups/smith-strip): one forge
over the lava works for every recipe, 960x72 as the other strips' places, following the time of day. What the smith works at
(a furnace for bars, an anvil for gear) is each lane's own: forge_bench.py. So no hearth, tool rack or weapons back here
(DECISIONS.md 2026-12-18, "shelves and candles, no hearth").

Drawn unlit, lit per pixel (the windows, the candles, the lava), then ordered-dithered. What moves: the lava in its channel
and under the grates, the bucket lifts from the lava works below, embers, candle flames, the smoking mountain outside and
a salamander basking on a grate.
Only + - * / sqrt floor on numpy, so the art check matches on any CPU."""
import functools
import math
import random

import numpy as np
from PIL import Image, ImageDraw

from . import library
from .craft_strip import DITHER, INK, XX, YY, box, c3, mul
from .forge import SHELF_METALS

W, H, G, N, FPS, TAU = 960, 72, 50, 24, 6, math.tau  # G: the wall's foot
LOOKS = {  # ambient, window, candles, lava (the smiths' own light: FarmStripSky.IndoorTints)
    "night": ((.36, .34, .48), .5, 1.0, 1.0),
    "dawn": ((.60, .54, .58), .8, .6, .8),
    "day": ((.80, .76, .74), .9, .35, .65),
    "dusk": ((.58, .48, .50), .85, .8, .9),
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
            if (y + int(t * 24)) % 3 and im.getpixel((x - 5, y)) == (30, 20, 20):  # the chain
                d.point((x - 5, y), fill=(120, 116, 118))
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
        glow = np.maximum(glow, np.clip(1 - q, 0, 1) ** 2 * 1.15)
    chan = np.clip(1 - np.abs(YY - 48) / 20, 0, 1) ** 2
    return glow, chan, np.array(li.ray[:3], np.float64) / 255


def back(look, f):
    """Room frame f of N: 960 x 72."""
    t = f / N
    im = room().copy()
    moving(im, look, t)
    lv = Image.new("RGB", (W, H))
    flow(lv, look, t, f)
    alb = np.asarray(im, np.float64)
    amb, win, cand, hot = LOOKS[look]
    glow, chan, ray = fields(look)
    L = np.zeros((H, W, 3)) + amb
    L += (glow * .5 * win)[..., None] * ray
    warm, fire = np.array((1, .74, .44)), np.array((1, .46, .18))
    for j, x in enumerate(CANDLES):
        x0, x1 = max(0, x - 44), min(W, x + 45)
        q = np.sqrt(((XX[:, x0:x1] - x) / 42) ** 2 + ((YY[:, x0:x1] - 24) / 30) ** 2)
        fl = 1 + .08 * math.sin(TAU * (t * 3 + j * .3)) + .05 * math.sin(TAU * (t * 7 + j))
        L[:, x0:x1] += (np.clip(1 - q, 0, 1) ** 2 * fl * cand * 1.0)[..., None] * warm
    wave = np.array([1 + .13 * math.sin(TAU * (x / 80 - t)) + .08 * math.sin(TAU * (x / 32 - t * 3)) for x in range(W)])[None, :]
    L += (chan * wave * hot * .95)[..., None] * fire
    for j, x in enumerate(GRATES):
        x0, x1 = max(0, x - 46), min(W, x + 47)
        q = np.sqrt(((XX[:, x0:x1] - x) / 44) ** 2 + ((YY[:, x0:x1] - 60) / 24) ** 2)
        L[:, x0:x1] += (np.clip(1 - q, 0, 1) ** 2 * 1.1 * (1 + .12 * math.sin(TAU * (t * 2 + j * .3))) * hot * 1.1)[..., None] * fire
    for x in LIFTS:
        q = np.sqrt(((XX - x + 4) / 22) ** 2 + ((YY - 36) / 34) ** 2)
        L += (np.clip(1 - q, 0, 1) ** 2 * 1.15 * hot * .7)[..., None] * fire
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


def fx(ids):
    """Spec name -> its BackdropFx loops, as craft_strip.fx(), one job per look (backdrops.py): the whole scene is one loop."""
    out = {}
    for look in ids:
        name = "farmstrip_smithy_" + look
        out["farmstrip_smithy_living_" + look] = {"scene_w": W, "scene_h": H, "loops": [(name, 0, 0, FPS, [back(look, f).convert("RGBA") for f in range(N)])]}
    return out
