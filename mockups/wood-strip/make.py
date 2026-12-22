"""Mockup: Woodcutting's animation bar in the farm strips' style (mockups/farm-chores; built as WorkScene strip mode): 2x
pixels, a living forest per tree, progress plates, and a proper tall tree to fell (today's is as tall as the worker).

The chopper is the game's own player_chop clip. The tree: a notch that deepens with every cut, chips and leaves flying,
then on the 5th (WorkScene.FellEvery) it goes over, lies, and a sapling grows back up.
Run: python3 mockups/wood-strip/make.py [quick]   (Pillow + numpy)."""
import importlib.util
import math
import os
import random
import sys
from functools import lru_cache
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw

OUT = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("chores", os.path.join(OUT, "..", "farm-chores", "make.py"))
m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(m)
fs, art, shade, W, H, CX, TAU = m.fs, m.art, m.shade, m.W, m.H, m.CX, math.tau
m.OUT = OUT
FELL, ACT = 5, 20              # cuts to fell a tree; frames of 12 fps per cut (mockup pace)
LOOP = FELL * ACT


def hx(s):
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def T(leaf, bark, grass, shape, **k):
    d = dict(leaf=[hx(x) for x in leaf.split()], bark=[hx(x) for x in bark.split()], grass=hx(grass), shape=shape, mist=0, fall=None,
             fly=None, flower="f0e6c8 e8c04c", soil=(1, 1, 1), sky=(1, 1, 1), wood=(236, 200, 140))
    d.update(k)
    return d


OAKB, YEWB = "4a3022 6e4a30 946844", "4a2a20 74402e 9a5a3c"
TREES = {
    "tree_normal": ("Normal Tree", "log_normal", T("2c5c34 42803c 64a448 96c862", OAKB, "62963a", "round")),
    "tree_birch": ("Birch Tree", "bark_birch", T("4c7c30 6ca23c 94c450 c4e078", "a8a498 dcd8cc f6f4ea", "78a640", "birch", flower="7c7ce0 a49cf0")),
    "tree_oak": ("Oak Tree", "log_oak", T("28502c 3c7030 5a903a 88b450", OAKB, "5c8a38", "oak", flower="c89048 e0b060")),
    "tree_royal_oak": ("Royal Oak", "log_oak", T("345a24 54802c 80a438 d8c454", OAKB, "749a38", "oak", fly=(255, 224, 128), flower="f0c850 fff0b0")),
    "tree_willow": ("Willow Tree", "log_willow", T("4c6430 6c8838 92aa48 bccc68", "50402c 746040 98805a", "648c48", "willow", mist=.35, flower="a8c8e8 e8e0f0")),
    "tree_silverbark": ("Silverbark Tree", "bark_silver", T("5078a0 7ca4c8 a8cce4 e0f2fc", "8088a0 b8c4d8 e8f0fa", "6c98a4", "birch", mist=.25,
                                                            fly=(216, 236, 255), flower="d8ecff ffffff", soil=(.72, .86, 1.08), sky=(.9, .96, 1.04), wood=(214, 228, 244))),
    "tree_maple": ("Maple Tree", "log_maple", T("8c3420 c05028 e47c34 f8b050", OAKB, "a08c3c", "maple", fall=[(224, 105, 46), (240, 170, 64), (192, 64, 42)], flower="e05a2a f0a040")),
    "tree_yew": ("Yew Tree", "log_yew", T("1c4030 2c5c40 407c50 689e68", YEWB, "4c7848", "conifer", mist=.35, flower="d04848 b83a3a")),
    "tree_old_growth_yew": ("Old-Growth Yew", "log_yew", T("183828 285440 3c7450 68a074", YEWB, "406c48", "conifer", mist=.45, fly=(168, 232, 192), flower="8ce0b0 c8f8d8",
                                                          sky=(.86, .95, .92))),
    "tree_ironwood": ("Ironwood Tree", "log_ironwood", T("34485c 4c667c 70909f a8c4d0", "343840 565e6a 808a98", "66806c", "iron", flower="d8dce4 a8aeb8", soil=(.72, .78, .86),
                                                        sky=(.92, .95, .98), wood=(196, 206, 216))),
    "tree_elderwood": ("Elderwood Tree", "log_elderwood", T("50307c 7448a8 9c70cc d0a8f0", "30243c 50405c 786080", "5c5488", "elder", mist=.3, fly=(228, 200, 255),
                                                           flower="e0c8ff c890f0", soil=(.72, .62, 1.0), sky=(.92, .84, 1.06), wood=(226, 200, 240))),
}
IDS = list(TREES)

# ---------------------------------------------------------------- a tree at any size

CLUMPS = {
    "round": [(-.17, .56, .13), (.17, .56, .13), (0, .56, .15), (-.13, .72, .15), (.14, .71, .15), (0, .84, .14)],
    "oak": [(-.30, .55, .12), (.30, .55, .12), (-.14, .54, .14), (.13, .54, .14), (-.24, .70, .15), (.24, .69, .15), (0, .70, .16), (-.10, .84, .14), (.12, .84, .13)],
    "birch": [(.10, .46, .075), (-.10, .54, .09), (.11, .62, .10), (-.09, .70, .11), (.07, .78, .11), (-.02, .88, .10)],
    "maple": [(-.27, .56, .11), (.27, .56, .11), (0, .54, .14), (-.20, .70, .14), (.20, .70, .14), (0, .74, .16), (0, .88, .11)],
    "willow": [(-.24, .66, .13), (.24, .66, .13), (0, .66, .16), (-.12, .81, .15), (.13, .81, .15)],
    "elder": [(-.34, .70, .10), (.36, .74, .10), (-.18, .78, .12), (.18, .81, .12), (0, .86, .13), (0, .70, .10)],
}


@lru_cache(None)
def tree(tid, h, seed, tw):
    """(image, the trunk's middle x): the whole tree, h px tall, its trunk tw px wide at the base."""
    t = TREES[tid][2]
    r, shape, half = random.Random(seed * 31 + h), t["shape"], int(h * .5) + 3
    a = np.zeros((h + 2, half * 2 + 1, 4), np.uint8)
    yy, xx = np.mgrid[0:h + 2, 0:half * 2 + 1].astype(float)
    base = h + 1

    def put(x, y, c):
        if 0 <= int(y) < a.shape[0] and 0 <= int(x) < a.shape[1]:
            a[int(y), int(x)] = tuple(c) + (255,)

    def limb(x0, y0, x1, y1, w0, w1):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n + 1):
            k = i / n
            x, y, w = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, max(1, w0 + (w1 - w0) * k)
            for j in range(int(round(w))):
                q = (j + .5) / w
                put(round(x - w / 2) + j, y, t["bark"][2 if q < .3 and w > 2 else 1 if q < .68 else 0])

    top = {"conifer": .8, "iron": .85, "birch": .86, "elder": .55}.get(shape, .62)
    if shape == "elder":
        limb(half, base, half - tw * .5, base - h * .3, tw, tw * .8)
        limb(half - tw * .5, base - h * .3, half + 1, base - h * .56, tw * .8, tw * .6)
        for x, y in ((-.3, .72), (.32, .75), (0, .8)):
            limb(half + 1, base - h * .54, half + x * h, base - h * y, tw * .5, 1)
    else:
        limb(half, base, half, base - h * top, tw, max(1, tw * (.75 if shape == "conifer" else .6)))
        if shape in ("oak", "maple", "round", "willow") and tw > 3:
            for x in (-.22, .2):
                limb(half, base - h * .36, half + x * h, base - h * .56, tw * .4, 1)
    if tw > 3:  # root flare, bark marks
        for j, (dx, c) in enumerate(((-1, 1), (-2, 1), (tw, 0), (tw + 1, 0))):
            x = round(half - tw / 2) + dx
            put(x, base, t["bark"][c])
            if j in (0, 2):
                put(x, base - 1, t["bark"][c])
        for i in range(int(h * .5 / 3)):
            y, x = base - 2 - r.random() * h * .55, half - tw / 2 + r.random() * (tw - 2)
            for j in range(3 if shape == "birch" else 1):
                put(x + j, y, (60, 56, 58) if shape == "birch" else t["bark"][0])
                if shape != "birch":
                    put(x, y - 1, t["bark"][0])

    leaf = np.array(t["leaf"])

    def blob(cx, cy, rad, ky=.86):
        nx, ny = (xx - cx) / rad, (yy - cy) / (rad * ky)
        ang = np.arctan2(ny, nx)
        rim = 1 + .10 * np.sin(ang * 5 + r.random() * 6) + .06 * np.sin(ang * 9 + r.random() * 6)
        dd = np.sqrt(nx * nx + ny * ny)
        inside = dd < rim
        v = .56 - .34 * nx - .52 * ny - .18 * dd * dd + noise
        a[inside] = np.concatenate([leaf[np.clip((v * 4).astype(int), 0, 3)], np.full(a.shape[:2] + (1,), 255)], 2)[inside]

    noise = np.random.RandomState(seed + h).uniform(-.13, .13, a.shape[:2])
    if shape == "conifer":
        n = max(4, h // 9)
        for i in range(n):  # boughs, from the lowest up
            k = i / (n - 1)
            y0, w, th = base - h * (.27 + .60 * k), h * (.29 - .235 * k), h * (.20 - .06 * k)
            for y in range(int(y0 - th), int(y0) + 1):
                u = (y - (y0 - th)) / th
                ww = w * max(0, u) ** .8 + r.uniform(-.6, .6)
                for x in range(int(half - ww), int(half + ww) + 1):
                    q = (x - half) / max(ww, 1)
                    v = .74 - .32 * q - .55 * u + r.uniform(-.14, .14)
                    if u > .86 and (x + i) % 3 == 0:
                        continue
                    put(x, y, leaf[max(0, min(3, int(v * 4)))])
        limb(half, base - h * .93, half, base - h, 1, 1)
        put(half, base - h, leaf[2])
    elif shape == "iron":
        n = max(5, h // 7)
        for i in range(n):  # flat plates up a column
            k = i / (n - 1)
            y, w = base - h * (.26 + .66 * k), h * (.20 - .12 * k) * (1 if i % 2 else .82)
            th = max(2, h * .085)
            for yy_ in range(int(y - th), int(y) + 1):
                u = (yy_ - (y - th)) / th
                for x in range(int(half - w * (.8 + .2 * u)), int(half + w * (.8 + .2 * u)) + 1):
                    v = .95 - .85 * u - .25 * (x - half) / w + r.uniform(-.06, .06)
                    put(x, yy_, leaf[max(0, min(3, int(v * 4)))])
        limb(half, base - h * .9, half, base - h, 1, 1)
    else:
        for x, y, q in CLUMPS[shape]:
            blob(half + x * h + r.uniform(-.02, .02) * h, base - y * h, max(1.5, q * h), .72 if shape == "elder" else .86)
        if shape == "willow":
            for x in range(int(-.36 * h), int(.36 * h) + 1):
                e = (1 - (x / (.40 * h)) ** 2) ** .5
                y1 = base - h * (.66 + .02 * e)
                L = h * r.uniform(.20, .40) * (.65 + .35 * abs(x) / (.36 * h))
                c = leaf[r.choice((0, 1, 1, 2, 2, 3))]
                for y in range(int(y1 - h * .06), int(y1 + L)):
                    if (x % 4 or y < y1 + L * .4):
                        put(half + x, y, c if (y + x) % 5 else shade(tuple(c), .85))
        if tid == "tree_royal_oak":
            for _ in range(h // 3):
                x, y = r.randint(0, half * 2), r.randint(0, int(h * .6))
                if a[y, x, 3]:
                    put(x, y, (255, 232, 130))
    return Image.fromarray(a, "RGBA"), half


# ---------------------------------------------------------------- each tree's place

def cabin(d, x, b=50):
    d.rectangle((x, b - 17, x + 34, b), fill=(134, 92, 58))
    for y in range(b - 17, b, 3):
        d.line((x, y, x + 34, y), fill=(98, 66, 44))
    d.polygon([(x - 5, b - 16), (x + 7, b - 29), (x + 28, b - 29), (x + 39, b - 16)], fill=(96, 74, 62))
    for i in range(4):
        d.line((x + 5 - i * 3, b - 27 + i * 3, x + 30 + i * 3, b - 27 + i * 3), fill=(124, 98, 78))
    d.rectangle((x + 24, b - 34, x + 28, b - 26), fill=(130, 122, 118))
    d.rectangle((x + 6, b - 11, x + 13, b), fill=(74, 48, 36))
    d.rectangle((x + 20, b - 12, x + 27, b - 6), fill=(255, 214, 120))
    d.line((x + 23, b - 12, x + 23, b - 6), fill=(98, 66, 44))


def logs(d, x, b, c=(150, 104, 66), wood=(226, 186, 126), n=4):
    for row in range(n):
        for i in range(n - row):
            X, Y = x + i * 5 + row * 2.5, b - row * 4
            d.ellipse((X, Y - 4, X + 4, Y), fill=wood, outline=shade(c, .7))


def rock(d, x, b, w, h, c, r):
    p = [(x, b), (x + w * .1, b - h * .6), (x + w * .35, b - h), (x + w * .7, b - h * .85), (x + w * .95, b - h * .4), (x + w, b)]
    d.polygon(p, fill=c)
    d.polygon([p[2], p[3], (x + w * .5, b - h * .45), (x + w * .2, b - h * .5)], fill=shade(c, 1.28))
    d.polygon([p[3], p[4], p[5], (x + w * .6, b)], fill=shade(c, .74))


def pond(d, x0, x1, t, c1=(76, 142, 170), c2=(130, 190, 206), pads=True):
    for y in range(43, 53):
        k = math.sqrt(max(0, 1 - ((y - 48) / 5.4) ** 2))
        mm, h = (x0 + x1) / 2, (x1 - x0) / 2 * k
        d.line((mm - h - 2, y, mm + h + 2, y), fill=(62, 86, 56))
        d.line((mm - h, y, mm + h, y), fill=c1 if y > 46 else c2)
    r = random.Random(x0)
    for _ in range(9):
        x, y, ph = r.randint(x0 + 14, x1 - 24), r.randint(45, 50), r.random()
        b = math.sin(((t + ph) % 1) * math.pi)
        if b > .35:
            d.line((x, y, x + int(b * 6), y), fill=(222, 242, 246))
    for _ in range(5 if pads else 0):
        x, y = r.randint(x0 + 16, x1 - 24), r.randint(46, 50)
        d.ellipse((x, y, x + 5, y + 1), fill=(98, 156, 74))
        d.point((x + 2, y - 1), fill=(248, 190, 214))


def spread(*xs):
    return [x + s for s in (-600, 0, 600) for x in xs if -80 < x + s < W + 10]


def place(tid, d, t, r):
    """The tree's own place, on the forest floor behind the workers."""
    if tid == "tree_normal":
        for x in spread(CX + 96):
            cabin(d, x)
        for x in spread(CX - 200, CX + 142, CX + 288):
            logs(d, x, 52)
    elif tid == "tree_birch":
        for i, x in enumerate(spread(CX - 40, CX + 200, CX + 226)):  # deer
            g = (t + i * .37) % 1 < .55
            c = (178, 122, 76)
            d.rectangle((x, 40, x + 12, 44), fill=c)
            d.line((x, 44, x + 12, 44), fill=(222, 190, 150))
            for q in (1, 3, 9, 11):
                d.line((x + q, 45, x + q, 50), fill=shade(c, .7))
            hy = 46 if g else 34
            d.line((x + 12, 41, x + 15, hy + 1), fill=c, width=2)
            d.rectangle((x + 14, hy, x + 18, hy + 2), fill=c)
            d.point((x + 16, hy), fill=(30, 20, 18))
            if i % 2 == 0:
                for q in (0, 2):
                    d.line((x + 14 + q, hy - 1, x + 13 + q * 2, hy - 5), fill=(226, 204, 166))
            d.point((x - 1, 41), fill=(250, 246, 236))
    elif tid == "tree_oak":
        for i, x in enumerate(spread(CX - 60, CX + 60, CX + 96, CX + 236)):  # pigs after the acorns
            s = 1 if (t * 3 + i * .3) % 1 < .5 else 0
            c = [(226, 156, 146), (112, 82, 74)][i % 2]
            d.ellipse((x, 42, x + 13, 49), fill=c)
            d.line((x + 2, 43, x + 9, 43), fill=shade(c, 1.12))
            d.rectangle((x + 11, 44 + s, x + 15, 47 + s), fill=c)
            d.point((x + 15, 46 + s), fill=shade(c, .6))
            d.rectangle((x + 10, 42 + s, x + 11, 43 + s), fill=shade(c, .75))
            for q in (3, 9):
                d.line((x + q, 49, x + q, 51), fill=shade(c, .65))
        for x in spread(CX - 220, CX + 150):  # a mossy fallen trunk
            d.rectangle((x, 45, x + 40, 51), fill=(104, 72, 50))
            d.rectangle((x, 45, x + 38, 46), fill=(108, 152, 66))
            d.ellipse((x + 37, 45, x + 42, 51), fill=(214, 174, 118))
            for q in (8, 13, 24):
                d.line((x + q, 44, x + q, 43), fill=(232, 220, 200))
                d.line((x + q - 1, 42, x + q + 1, 42), fill=(206, 84, 58))
    elif tid == "tree_royal_oak":
        for x in spread(CX + 180, CX - 170):  # the kings' standing arch, banners up
            c = (190, 180, 160)
            for q in (0, 30):
                d.rectangle((x + q, 22, x + q + 6, 50), fill=c)
                d.line((x + q + 6, 22, x + q + 6, 50), fill=shade(c, .72))
                for y in range(26, 50, 5):
                    d.line((x + q, y, x + q + 5, y), fill=shade(c, .84))
                d.rectangle((x + q - 1, 20, x + q + 7, 22), fill=shade(c, 1.15))
            d.rectangle((x - 2, 15, x + 38, 20), fill=c)
            d.line((x - 2, 15, x + 38, 15), fill=shade(c, 1.2))
            for j in range(12):  # the banner in the wind
                sw = round(math.sin(t * TAU - j * .5) * j / 12)
                d.line((x + 13 + sw, 21 + j, x + 23 + sw, 21 + j), fill=(150, 44, 52) if j not in (4, 5, 6) else (222, 178, 84))
    elif tid == "tree_willow":
        for x in spread(CX - 280, CX + 40):
            pond(d, x, x + 180, t)
            for i in range(9):
                q = x + 4 + (i * 7) % 26 if i % 2 else x + 176 - (i * 5) % 26
                hh = 8 + i * 5 % 7
                d.line((q, 51, q + (1 if math.sin(t * TAU + i) > .2 else 0), 51 - hh), fill=(104, 142, 70))
                if i % 3 == 0:
                    d.rectangle((q, 49 - hh, q + 1, 52 - hh), fill=(124, 82, 50))
            q = x + 74 + round(5 * math.sin(t * TAU))
            d.rectangle((q, 45, q + 6, 47), fill=(240, 236, 224))
            d.rectangle((q + 5, 42, q + 6, 45), fill=(240, 236, 224))
            d.point((q + 7, 42), fill=(232, 150, 60))
    elif tid == "tree_silverbark":
        for x in spread(CX - 270, CX + 60):
            pond(d, x, x + 130, t, (120, 160, 204), (180, 212, 240), False)
        for x in spread(CX - 60, CX + 220):  # moon stones
            for q, hh in ((0, 20), (12, 26), (26, 17)):
                d.polygon([(x + q, 50), (x + q + 1, 50 - hh), (x + q + 5, 48 - hh), (x + q + 8, 50)], fill=(124, 138, 164))
                d.line((x + q + 1, 50, x + q + 1, 51 - hh), fill=(176, 192, 216))
                if math.sin(t * TAU + q) > -.4:
                    d.rectangle((x + q + 3, 46 - hh // 2, x + q + 4, 49 - hh // 2), fill=(214, 244, 255))
    elif tid == "tree_maple":
        for x in spread(CX - 220, CX + 60):  # a red gate and stone lanterns
            for q in (0, 28):
                d.rectangle((x + q, 24, x + q + 3, 50), fill=(196, 60, 44))
                d.line((x + q + 3, 24, x + q + 3, 50), fill=(144, 40, 36))
            d.rectangle((x - 3, 27, x + 34, 29), fill=(196, 60, 44))
            d.polygon([(x - 8, 18), (x + 39, 18), (x + 36, 23), (x - 5, 23)], fill=(76, 48, 50))
            d.line((x - 8, 18, x + 39, 18), fill=(120, 80, 74))
        for x in spread(CX - 156, CX + 124, CX + 250, CX - 40):
            d.rectangle((x + 2, 43, x + 4, 50), fill=(146, 140, 134))
            d.rectangle((x, 38, x + 6, 43), fill=(166, 160, 152))
            d.rectangle((x + 2, 39, x + 4, 42), fill=(255, 210, 116))
            d.polygon([(x - 2, 38), (x + 3, 34), (x + 8, 38)], fill=(118, 112, 110))
    elif tid == "tree_yew":
        for x in spread(CX - 190, CX + 180):  # a chapel left to the yews
            c = (138, 136, 130)
            d.polygon([(x, 50), (x, 28), (x + 12, 16), (x + 24, 28), (x + 24, 50)], fill=c)
            d.polygon([(x + 24, 50), (x + 24, 32), (x + 36, 36), (x + 48, 34), (x + 50, 50)], fill=shade(c, .82))
            d.ellipse((x + 8, 22, x + 16, 32), fill=(60, 66, 72))
            d.rectangle((x + 8, 36, x + 16, 50), fill=(52, 50, 52))
            d.line((x + 1, 28, x + 12, 17), fill=shade(c, 1.25))
            for q in (0, 3, 20, 22):
                d.line((x + q, 30, x + q, 40 + q % 7), fill=(74, 118, 74))
        for i, x in enumerate(spread(CX - 110, CX - 86, CX - 20, CX + 60, CX + 84, CX + 260, CX + 290)):
            d.rectangle((x, 43, x + 7, 51), fill=(150, 150, 146))
            d.line((x + 1, 42, x + 6, 42), fill=(174, 174, 168))
            d.line((x + 7, 43, x + 7, 51), fill=(104, 106, 106))
            d.line((x + 2, 45, x + 4, 45), fill=(104, 106, 106))
    elif tid == "tree_old_growth_yew":
        for x, w in ((CX - 330, 26), (CX - 176, 30), (CX - 8, 22), (CX + 150, 34), (CX + 318, 26), (CX - 460, 28), (CX + 440, 26)):
            for q in range(w):  # trunks too big for the bar
                k = q / w
                c = (134, 82, 58) if k < .2 else (108, 62, 46) if k < .62 else (78, 44, 38)
                fl = 5 if q in (0, w - 1) else 0
                d.line((x + q, 0, x + q, 50 + fl // 3), fill=shade(c, .84 if (q * 5) % 7 < 2 else 1))
            d.polygon([(x - 7, 51), (x, 40), (x, 51)], fill=(108, 62, 46))
            d.polygon([(x + w + 7, 51), (x + w - 1, 40), (x + w - 1, 51)], fill=(78, 44, 38))
            for y in range(6, 50, 7):  # moss, glowing brackets
                d.line((x + 2, y, x + 5 + y % 4, y), fill=(76, 124, 78))
            for q in (30, 36, 43):
                d.line((x + w - 6, q, x + w + 2, q), fill=(140, 236, 190) if math.sin(t * TAU + q + x) > -.3 else (96, 180, 146))
    elif tid == "tree_ironwood":
        for x in spread(CX - 262, CX - 70, CX + 92, CX + 224):
            rock(d, x, 51, 44, 20 + x % 9, (112, 122, 134), r)
            rock(d, x + 34, 52, 24, 12, (98, 108, 120), r)
            d.line((x + 14, 40, x + 20, 44), fill=(206, 134, 84))  # rust in the seams
            d.line((x + 20, 44, x + 21, 47), fill=(206, 134, 84))
    else:  # elderwood
        for x in spread(CX - 230, CX - 30, CX + 130, CX + 270):  # rune stones, breathing light
            g = .5 + .5 * math.sin(t * TAU + x)
            d.polygon([(x, 51), (x + 2, 25), (x + 9, 21), (x + 14, 28), (x + 15, 51)], fill=(82, 74, 108))
            d.line((x + 2, 50, x + 3, 26), fill=(124, 112, 156))
            c = tuple(int(a + (b - a) * g) for a, b in zip((150, 96, 210), (246, 218, 255)))
            for p in (((7, 28), (7, 36)), ((7, 28), (10, 31)), ((5, 39), (10, 43)), ((10, 39), (5, 43))):
                d.line((x + p[0][0], p[0][1], x + p[1][0], p[1][1]), fill=c)


NO_TREE = {  # how close to CX the big trees may not stand: the place shows there
    "tree_normal": [(80, 150)], "tree_royal_oak": [(170, 230), (-182, -120)], "tree_maple": [(50, 104), (-230, -180)],
    "tree_yew": [(172, 236), (-200, -136)], "tree_willow": [(50, 210), (-270, -110)], "tree_silverbark": [(-66, -20), (214, 262)]}


@lru_cache(None)
def layers(tid):
    """(far woods, near trees), unlit; the near ones sway."""
    t = TREES[tid][2]
    r = random.Random(tid)
    far = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(far)
    ridge = tuple(int(a * .45 + b * .55) for a, b in zip(t["leaf"][1], (138, 172, 186)))
    for x in range(W):
        d.line((x, int(fs.HILL_Y(x + len(tid) * 60)) - 3, x, H), fill=ridge)
    for row, (b, h0, h1, step, k) in enumerate(((37, 13, 19, 9, .5), (45, 20, 29, 15, .24))):
        lay = Image.new("RGBA", (W, H))
        for x in range(-6, W, step):
            im, half = tree(tid, r.randint(h0, h1), r.randint(0, 5), 1 + row)
            lay.alpha_composite(im, (max(0, x + r.randint(-3, 3) - half + 8), b + r.randint(-1, 2) - im.height + 1)) if x - half + 5 > 0 and x + im.width < W else None
        ImageDraw.Draw(lay).rectangle((0, b + 1, W, H), fill=shade(t["grass"], .74 + row * .12))
        a = np.asarray(lay).astype(float)
        a[..., :3] += (np.array(ridge) * 1.12 - a[..., :3]) * k
        far.alpha_composite(Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA"))
    near = Image.new("RGBA", (W, H))
    x = 14
    while x < W - 40:
        if not any(a - 14 < (x - CX + s) < b + 14 for a, b in NO_TREE.get(tid, ()) for s in (-600, 0, 600)) and tid != "tree_old_growth_yew":
            im, half = tree(tid, r.randint(40, 47), r.randint(0, 7), 4)
            near.alpha_composite(im, (max(0, x - half), 50 - im.height + r.randint(0, 1)))
        x += r.randint(34, 62)
    a = np.asarray(near).astype(float)
    a[..., :3] += (np.array(ridge) * .9 - a[..., :3]) * .13
    return far, Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")


@lru_cache(None)
def floor(tid):
    """The forest floor the workers stand on: the farm's ground in this wood's colours, with its undergrowth."""
    t = TREES[tid][2]
    g = np.asarray(fs.GROUND).astype(float)
    lum = g[..., :3].mean(axis=2, keepdims=True)
    grass = (g[..., 1] >= g[..., 0])[..., None]
    rgb = np.where(grass, np.array(t["grass"]) * lum / 98, g[..., :3] * np.array(t["soil"]) * .92)
    im = Image.fromarray(np.dstack([rgb.clip(0, 255), g[..., 3]]).astype(np.uint8), "RGBA")
    d, r = ImageDraw.Draw(im), random.Random(tid + "floor")
    for x in range(0, W, 3):  # grass blades along the back edge, ferns, flowers
        hh = r.randint(1, 4)
        d.line((x, 49, x + r.choice((-1, 0, 1)), 49 - hh), fill=shade(t["grass"], r.choice((.8, 1, 1.25))))
    for _ in range(46):
        x, y = r.randrange(W), r.randint(50, 57)
        if r.random() < .4:
            for q in (-4, -2, 0, 2, 4):
                d.line((x, y, x + q, y - 5 + abs(q) // 2), fill=shade(t["leaf"][1], r.choice((.9, 1.1))))
        else:
            for q in range(3):
                d.point((x + q * 2, y - q % 2), fill=hx(r.choice(t["flower"].split())))
    cols = t["fall"] or [t["leaf"][1], t["leaf"][2], (150, 108, 64)]
    for _ in range(420 if t["fall"] else 110):  # leaf litter
        x, y = r.randrange(W), r.randint(50, 70)
        d.line((x, y, x + r.randint(0, 1), y), fill=r.choice(cols))
    return im


def back(tid, look, f):
    """The bar's backdrop at frame f (loops every LOOP), lit for the look."""
    t, th = f / 40 % 1, TREES[tid][2]
    _, amb, (_, sc, strength), lamps = fs.LOOKS[look]
    sky = fs._sky(look).astype(float) * np.array(th["sky"])
    ox, oy = CX + 40, 22 if look in ("dawn", "dusk") else 11
    dist = fs._dist(ox, oy)
    sky += (np.array((255, 246, 214)) - sky) * (np.clip(1 - dist / 40, 0, 1) * (.25 if look == "night" else .6))[..., None]
    sky[dist < 5.4] = (226, 232, 246) if look == "night" else (255, 250, 224)
    im = Image.fromarray(sky.clip(0, 255).astype(np.uint8), "RGB").convert("RGBA")
    if look == "night":
        im.alpha_composite(art("FarmStrip/stars_0"))
    cl = {"night": (74, 90, 136), "dawn": (255, 226, 210), "day": (255, 255, 250), "dusk": (255, 190, 150)}[look]
    im.paste(Image.new("RGBA", (W, H), cl + (255,)), (0, 0), art("FarmStrip/clouds_light").getchannel("A"))
    far, near = layers(tid)
    land = far.copy()
    sway = np.rint(.75 * np.sin(TAU * t - fs.XX / 46) * np.clip((44 - fs.YY) / 24, 0, 1)).astype(int)  # a gust rolling through
    a = np.asarray(near)
    land.alpha_composite(Image.fromarray(a[fs.YY.astype(int), np.clip(fs.XX.astype(int) + sway, 0, W - 1)], "RGBA"))
    place(tid, ImageDraw.Draw(land), t, random.Random(4))
    land.alpha_composite(floor(tid))
    front = Image.new("RGBA", (W, H))  # what stands on the near grass goes over it
    place(tid, ImageDraw.Draw(front), t, random.Random(4))
    land.alpha_composite(front.crop((0, 46, W, 54)), (0, 46))
    px = np.asarray(land).astype(float)
    light = np.array(amb) + np.array(sc) * strength * np.clip(1 - fs._dist(ox, 26, 1.6) / 420, 0, 1)[..., None]
    col = px[..., :3] * light
    beam = np.zeros((H, W))  # light through the crowns
    for i in range(12):
        c = (i * 83 + 20 + fs.YY * .55 - (fs.XX))
        w = 5 + i * 7 % 6
        beam += np.clip(1 - np.abs(c) / w, 0, 1) * (.5 + .5 * math.sin(TAU * (t + i * .37)))
    col += (np.array(sc) * 255 * {"day": .22, "dawn": .3, "dusk": .24, "night": .13}[look] * (beam * np.clip((62 - fs.YY) / 40, 0, 1))[..., None])
    mist = th["mist"] + (.14 if look == "dawn" else 0)
    if mist:
        drift = .7 + .3 * np.sin(TAU * t + fs.XX / 70) * np.sin(fs.XX / 31)
        k = np.clip(1 - np.abs(fs.YY - 42) / 11, 0, 1) * mist * drift
        col += (np.array((214, 226, 226)) * np.array(amb) * np.array(th["sky"]) - col) * k[..., None]
    if lamps > .3:  # lit windows and lanterns keep their own light
        lamp = (px[..., 0] > 250) & (px[..., 2] < 125) & (px[..., 1] > 205) & (px[..., 1] < 218)
        col[lamp] = (255, 214, 120)
    if tid in ("tree_elderwood", "tree_silverbark", "tree_old_growth_yew"):
        glow = (px[..., :3].min(axis=2) > 135) & (fs.YY > 24) & (fs.YY < 47) & (px[..., 2] > 180)
        col[glow] = px[..., :3][glow]
    out = np.where(px[..., 3:] > 0, fs._dither(col), np.asarray(im)[..., :3])
    r = random.Random(tid + "bits")
    if th["fly"]:
        for i in range(44):
            x, y, ph = r.randrange(W), r.randint(18, 56), r.random()
            b = math.sin(((t + ph) % 1) * math.pi) * (1 if look in ("night", "dusk") else .75)
            X, Y = (x + round(4 * math.sin(TAU * (t + ph)))) % W, y - round(5 * ((t + ph) % 1))
            if b > .3:
                out[Y, X] = out[Y, X] * (1 - b) + np.array(th["fly"]) * b
    if th["fall"]:
        for i in range(80):
            k = (t + r.random()) % 1
            x, y = int(r.randrange(W) + 10 * math.sin(TAU * k * 2) + 14 * k) % (W - 1), int(4 + k * 62)
            out[y, x:x + 2] = np.array(r.choice(th["fall"])) * np.array(amb)
    return Image.fromarray(out.clip(0, 255).astype(np.uint8), "RGB").convert("RGBA")


# ---------------------------------------------------------------- the chopper and the tree

LW, OX, BASE, TX = 130, 24, 62, 43  # a lane's canvas, the worker's frame in it, the ground, the trunk's middle in his frame
CUT = 24                            # the notch, px above the ground... in the target's own frame, from the bottom
TREE_H, TW = 60, 9


@lru_cache(None)
def target(tid, h=TREE_H):
    im, half = tree(tid, h, 3, TW if h == TREE_H else max(2, round(TW * h / TREE_H)))
    o = Image.new("RGBA", (im.width + 4, im.height + 2))
    o.alpha_composite(im, (2, 1))
    return m.outline(o), half + 2


def notched(tid, n):
    """The tree with n cuts in it (0-4), pale wood showing."""
    im, half = target(tid)
    im = im.copy()
    if n:
        d = ImageDraw.Draw(im)
        x, y, w = half - TW // 2 - 1, im.height - 13, TREES[tid][2]["wood"]
        for i in range(1 + n * 2):
            hh = max(0, round((n + 1) * .5 * (1 - i / (1 + n * 2)) + .3))
            d.line((x + i, y - hh, x + i, y + hh), fill=w if i > n else shade(w, .84))
        d.point((x + 1 + n * 2, y), fill=m.INK[:3])
    return im, half


def lane(tid, who, f):
    """One worker and tree at frame f of the loop: (picture, frames since the last cut, progress, cuts in the tree)."""
    im = Image.new("RGBA", (LW, H))
    f %= LOOP
    since, p, cuts = (f % ACT), (f % ACT) / ACT, f // ACT  # a cut lands as each action ends
    done = (cuts - 1) % FELL + 1                          # 5 = just felled
    tx, th = OX + TX, TREES[tid][2]
    d = ImageDraw.Draw(im)
    d.ellipse((tx - 13, BASE - 1, tx + 15, BASE + 2), fill=(20, 24, 14, 110))
    if done == FELL and since < 15:  # going over: hinged at the notch, lands, settles, clears
        full, half = notched(tid, 4)
        cy = full.height - 13
        stump, top = full.crop((0, cy, full.width, full.height)), full.crop((0, 0, full.width, cy))
        ang = min(86, 1.1 * since ** 2.1) if since < 9 else 86 - (2 if since == 9 else 0)
        S = 140
        big = Image.new("RGBA", (S, S))
        big.alpha_composite(top, (S // 2 - half - 3, S // 2 - cy))
        big = big.rotate(-ang, Image.NEAREST, center=(S // 2, S // 2))
        a = np.asarray(big).copy()
        if since > 11:
            yy, xx = np.mgrid[0:S, 0:S]
            a[((xx * 3 + yy * 5) % 8) < (since - 11) * 2.4] = 0
        big = Image.fromarray(a, "RGBA")
        y0 = BASE + 1 - 13 - S // 2 + (10 if ang > 80 else int(ang / 9))
        im.alpha_composite(stump, (tx - half, BASE + 1 - 12))
        im.alpha_composite(big.crop((0, 0, min(S, LW - (tx + 3 - S // 2)), min(S, H - y0))) if y0 >= 0 else big.crop((0, -y0, min(S, LW - (tx + 3 - S // 2)), min(S, H - y0))),
                           (tx + 3 - S // 2, max(0, y0)))
        if 8 <= since < 13:
            r = random.Random(since)
            for _ in range(14):
                q = r.randint(6, 58)
                y = BASE - r.randint(0, 5)
                d.rectangle((tx + q, y, tx + q + 1, y + 1), fill=(206, 190, 160, 190))
    elif done == FELL:  # a sapling shoots up
        h = (16, 28, 42, 54, 60)[since - 15]
        full, half = target(tid, h)
        im.alpha_composite(full, (tx - half, BASE + 1 - full.height + 1))
    else:
        full, half = notched(tid, done % FELL if cuts else 0)
        a = np.asarray(full)
        if cuts and since < 5:  # it shudders, more at the top
            k = (2, -2, 1, -1, 0)[since]
            ys, xs = np.mgrid[0:full.height, 0:full.width]
            a = a[ys, np.clip(xs - np.rint(k * np.clip(1 - ys / 40, 0, 1)).astype(int), 0, full.width - 1)]
        im.alpha_composite(Image.fromarray(a, "RGBA"), (tx - half, BASE + 1 - full.height + 1))
    if cuts or f == 0:
        r = random.Random(f // ACT)
        for i in range(12):  # chips out of the notch
            vx, vy = -r.uniform(.3, 2.0), -r.uniform(.8, 2.4)
            x, y = tx - 4 + vx * (since + 1) * 1.4, BASE - 13 + vy * (since + 1) * 1.6 + .30 * (since + 1) ** 2
            if y < BASE and since < 9:
                d.rectangle((x, y, x + i % 2, y), fill=[th["wood"], shade(th["wood"], .8), th["bark"][1]][i % 3])
        for i in range(9):  # and leaves drift down
            k, x = since - i % 4, tx + r.randint(-20, 20)
            y = r.randint(12, 26) + k * 2.6
            if 0 <= k and y < BASE:
                d.line((x + 2 * math.sin(k * .8 + i), y, x + 1 + 2 * math.sin(k * .8 + i), y), fill=th["leaf"][2 + i % 2])
    a = art("Anim/%s_chop_iron" % who)
    fr = 5 if since < 2 else 6 if since < 4 else 0 if p < .3 else 1 if p < .42 else 2 if p < .6 else 3 if p < .88 else 4
    im.alpha_composite(a.crop((fr * 48, 0, fr * 48 + 48, 48)), (OX, BASE + 1 - 47))
    return im, since, p, done


def bar(w, tid, crew=1, look="day", f=22, S=1):
    """The bar, w css px wide, S px per css px. Plates and caption as the farm chores'."""
    name, loot, _ = TREES[tid]
    aw, narrow = w // 2, w < 700
    im = back(tid, look, f).crop(((W - aw) // 2, 0, (W - aw) // 2 + aw, H))
    slot, plates, pops = aw / crew, [], []
    for n in range(crew):
        cx = round(slot * (n + .5)) if crew > 1 else round(aw * (.5 if narrow else .36))
        if crew > 1 and slot < 64:
            cx = round(27 + n * (aw - 27 - 34) / (crew - 1))
        l, since, p, _ = lane(tid, m.WHO[n], f + n * 47)
        x = cx - OX - 32
        cut = l.crop((max(0, -x), 0, LW, H))
        im.alpha_composite(m.tinted(cut, look), (max(0, x), 0)) if x < aw else None
        plates.append((cx * 2, n, p))
        if since < 12:
            pops.append((cx * 2 + 14, since))
    im = im.convert("RGB").resize((w * S, 144 * S), Image.NEAREST)
    d, font = ImageDraw.Draw(im, "RGBA"), m.font
    for cx, n, p in plates:
        pw = min(104 if n == 0 else 72, slot * 2 - 5)
        x0, y0, x1, y1 = [int(v * S) for v in (cx - pw / 2, 122, cx + pw / 2, 141)]
        d.rectangle((x0, y0, x1, y1), fill=(13, 11, 9, 235), outline=(217, 173, 85) if n == 0 else (138, 106, 44), width=S)
        d.rectangle((x0 + S, y0 + S, x0 + S + int((x1 - x0 - 2 * S) * p), y1 - S), fill=(217, 173, 85, 150 if n == 0 else 90))
        ic, bare = m.item(loot, 16 * S), n == 0 and pw < 66
        tw = (0 if bare else 16 * S) + (d.textlength("YOU", font=font(11 * S)) + (0 if bare else 4 * S) if n == 0 else 0)
        gx = int((x0 + x1) / 2 - tw / 2)
        if not bare:
            im.paste(ic, (gx, y0 + 2 * S), ic)
            gx += 20 * S
        if n == 0:
            d.text((gx, y0 + 3 * S), "YOU", font=font(11 * S), fill=(239, 227, 204))
    tx = name.upper()
    tw = d.textlength(tx, font=font(11 * S)) + 34 * S
    x1, y0 = (w - 10) * S, 10 * S
    d.rectangle((x1 - tw, y0, x1, y0 + 24 * S), fill=(13, 11, 9), outline=(138, 106, 44), width=S)
    gy, gx = y0 + 12 * S, x1 - tw + 13 * S
    d.polygon([(gx - 4 * S, gy), (gx, gy - 4 * S), (gx + 4 * S, gy), (gx, gy + 4 * S)], fill=(217, 173, 85))
    d.text((gx + 11 * S, y0 + 5 * S), tx, font=font(11 * S), fill=(243, 205, 117))
    for cx, k in pops:
        ic, y, x = m.item(loot, 28 * S), int((44 - k * 2.6) * S), int(min(max(4, cx - 78), w - 70) * S)
        im.paste(ic, (x, y), ic)
        d.text((x + 32 * S, y + 4 * S), "+1", font=font(18 * S), fill=(243, 205, 117), stroke_width=S, stroke_fill=(20, 14, 10))
    return m.frame_card(im, S)


def today(w, tid, S=1):
    im = Image.new("RGBA", (w, 144))
    bg = art("Anim/bg_" + tid).resize((384, 144), Image.NEAREST)
    for x in range(0, w, 384):
        im.paste(bg, (x, 0))
    x = (w - 210) // 2
    im.alpha_composite(art("Anim/%s_idle" % tid).crop((0, 0, 48, 48)).resize((144, 144), Image.NEAREST), (x + 66, -8))
    im.alpha_composite(art("Anim/player_chop_iron").crop((96, 0, 144, 48)).resize((144, 144), Image.NEAREST), (x, -8))
    d = ImageDraw.Draw(im)
    d.rectangle((x + 8, 135, x + 76, 142), fill=(27, 21, 16), outline=(0, 0, 0))
    d.rectangle((x + 9, 136, x + 50, 141), fill=(217, 173, 85))
    return m.frame_card(im.convert("RGB").resize((w * S, 144 * S), Image.NEAREST), S)


def one(a):
    kind, args = a
    return (today if kind == "today" else bar)(*args)


def gif_frame(f):
    ims = [bar(760, t, c, l, f) for t, c, l in (("tree_normal", 1, "day"), ("tree_maple", 3, "day"), ("tree_willow", 2, "dawn"), ("tree_elderwood", 2, "night"))]
    o = Image.new("RGB", (ims[0].width, sum(i.height + 8 for i in ims) - 8), (18, 16, 14))
    for i, x in enumerate(ims):
        o.paste(x, (0, i * (x.height + 8)))
    return o


def main(quick):
    S = 1 if quick else 2
    looks = ["day"] * 11
    fr = [44, 21, 62, 41, 24, 82, 63, 35, 22, 55, 43]  # a telling moment of each
    crew_l = ["dusk", "day", "day", "dusk", "dawn", "night", "day", "dusk", "day", "day", "night"]
    pick = ["tree_normal", "tree_maple", "tree_willow", "tree_silverbark", "tree_ironwood", "tree_elderwood"]
    jobs = [("today", (1250, "tree_oak", S)), ("new", (1250, "tree_oak", 1, "day", 62, S)), ("today", (1250, "tree_maple", S)), ("new", (1250, "tree_maple", 1, "day", 63, S))]
    jobs += [("new", (1250, t, 1, l, f, S)) for t, l, f in zip(IDS, looks, fr)]
    jobs += [("new", (1250, t, 5, crew_l[IDS.index(t)], 88, S)) for t in pick]
    jobs += [("new", (374, t, n, l, 66, S)) for t, n, l in zip(pick, (1, 5, 3, 1, 5, 2), ("day", "day", "dawn", "night", "day", "dusk"))]

    jobs += [("new", (374, "tree_normal", 1, "day", f, S)) for f in (22, 62, 84, 6, 9, 17)]
    with Pool(4) as p:
        r = p.map(one, jobs, 1)
        frames = [] if quick else p.map(gif_frame, range(0, LOOP), 4)
    name = lambda t: TREES[t][0]
    m.sheet(list(zip(("Today · Oak", "New · Oak", "Today · Maple", "New · Maple"), r[:4])), "1-before-after.png", S)
    m.sheet([(name(t), i) for t, i in zip(IDS, r[4:15])], "2-every-tree.png", S)
    m.sheet([("%s · you and 4 workers · %s" % (name(t), crew_l[IDS.index(t)]), i) for t, i in zip(pick, r[15:21])], "3-full-crew.png", S)
    m.sheet([(name(t), i) for t, i in zip(pick, r[21:27])], "4-phone.png", S, 3)
    m.sheet(list(zip(("1st cut", "3rd cut", "4th cut", "5th: over it goes", "down", "a new one grows"), r[27:])), "5-felling.png", S, 3)
    if frames:
        pal = Image.new("RGB", (frames[0].width, frames[0].height * 2))
        pal.paste(frames[3], (0, 0))
        pal.paste(frames[63], (0, frames[0].height))
        pal = pal.quantize(255)
        out = [x.quantize(palette=pal, dither=Image.Dither.NONE) for x in frames]
        out[0].save(os.path.join(OUT, "6-moving.gif"), save_all=True, append_images=out[1:], duration=80, loop=0)


if __name__ == "__main__":
    main("quick" in sys.argv)
