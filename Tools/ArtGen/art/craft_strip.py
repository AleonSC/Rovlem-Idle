"""Crafting's work scene (WorkScene.cs strip mode, FarmStripSky.ShowLand "farmstrip_workshop"; mockups/craft-strip): one
workshop for every recipe, 960x72 as the other strips' places, following the time of day. Only what's on the bench
changes with the recipe (craft_bench.py).

Drawn unlit, lit per pixel (the windows' shafts, the lanterns, the kiln's fire), then ordered-dithered. What moves: the
lanterns, the fire, the loom, the spinning wheel, the windmill and clouds outside, dust in the light, a moth at night,
and the cat (sat in the sun by day, on its way across at dawn, asleep by the kiln after dark).
Only + - * / sqrt floor on numpy, so the art check matches on any CPU."""
import functools
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import library, workshop
from .backdrop_styles import BAYER
from .core import hexc

W, H, G, N, FPS, TAU = 960, 72, 50, 24, 6, math.tau  # G: the wall's foot
INK = (27, 17, 12)
YY, XX = np.mgrid[0:H, 0:W].astype(np.float64)
DITHER = np.tile(BAYER - 0.5, (H // 4, W // 4))[..., None]

LOOKS = {  # ambient, window, lamps, the light on the cat (FarmStripSky.IndoorTints: the crafters')
    "night": ((.44, .42, .56), .55, 1.0, (212, 200, 206)),
    "dawn": ((.70, .63, .64), .8, .5, (246, 228, 220)),
    "day": ((.92, .87, .78), .8, .22, (255, 255, 255)),
    "dusk": ((.68, .57, .56), .85, .65, (238, 208, 192)),
}
HOUR = {"night": 23.0, "dawn": 6.5, "day": 12.0, "dusk": 19.0}
WINDOWS = [34, 196, 388, 710, 806]
WIN_W, WIN_Y0, WIN_Y1 = 40, 23, 40
LAMPS = [140, 306, 433, 584, 700, 900]
KILN = 594


def c3(h):
    return hexc(h)[:3]


def mul(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3])


def box(d, x0, y0, x1, y1, c, hi=1.22, lo=.68):
    """A solid with a dark edge, lit from the top left."""
    d.rectangle((x0 - 1, y0 - 1, x1 + 1, y1 + 1), fill=INK)
    d.rectangle((x0, y0, x1, y1), fill=c)
    d.line((x0, y0, x1, y0), fill=mul(c, hi))
    if x1 - x0 > 2:
        d.line((x1, y0 + 1, x1, y1), fill=mul(c, lo))


def jar(d, x, y, w, h, c):
    box(d, x, y - h + 1, x + w - 1, y, c, 1.35)
    d.line((x + 1, y - h, x + w - 2, y - h), fill=(202, 176, 132))


def shelf(d, x0, x1, r):
    """Two boards of what the recipes use: pots, spools, folded cloth, vials, a small totem."""
    for y in (30, 41):
        x = x0 + 2
        while x < x1 - 7:
            k = r.randrange(5)
            if k == 0:
                c = r.choice([(176, 98, 62), (150, 82, 54), (120, 116, 112)])
                jar(d, x, y - 1, 6, 6, c)
                x += 9
            elif k == 1:
                c = r.choice([(170, 66, 60), (72, 104, 150), (196, 156, 72), (96, 128, 82)])
                box(d, x, y - 5, x + 3, y - 1, c)
                d.line((x - 1, y - 5, x + 4, y - 5), fill=(196, 160, 110))
                x += 7
            elif k == 2:
                for j, c in enumerate(r.sample([(154, 72, 66), (84, 100, 142), (208, 194, 160), (112, 84, 132)], 2)):
                    d.rectangle((x - 1, y - 6 + j * 3, x + 8, y - 4 + j * 3), fill=INK)
                    d.rectangle((x, y - 6 + j * 3, x + 7, y - 5 + j * 3), fill=c)
                x += 11
            elif k == 3:
                for j in range(2):
                    d.rectangle((x + j * 4, y - 5, x + 2 + j * 4, y - 1), fill=(120, 158, 168))
                    d.point((x + j * 4, y - 5), fill=(214, 236, 240))
                    d.point((x + 1 + j * 4, y - 6), fill=(168, 116, 70))
                x += 10
            else:
                box(d, x, y - 7, x + 4, y - 1, (116, 76, 48))
                d.line((x, y - 4, x + 4, y - 4), fill=(222, 172, 60))
                d.point([(x + 1, y - 6), (x + 3, y - 6)], fill=(120, 210, 150))
                x += 9
        box(d, x0, y, x1, y + 1, (136, 90, 54))
        for bx in (x0 + 3, x1 - 3):
            d.line((bx, y + 3, bx, y + 5), fill=INK)


def pegboard(d, x):
    box(d, x, 24, x + 54, 42, (104, 68, 42))
    st, wd = (172, 180, 188), (164, 110, 62)
    for i in range(0, 54, 6):
        d.point((x + 3 + i, 26), fill=(58, 36, 24))
    d.line((x + 6, 27, x + 6, 33), fill=wd, width=2)          # hammer
    d.rectangle((x + 3, 27, x + 9, 29), fill=st)
    d.polygon([(x + 14, 27), (x + 24, 27), (x + 24, 32), (x + 14, 30)], fill=st)  # saw
    d.rectangle((x + 25, 27, x + 28, 31), fill=wd)
    for i, n in enumerate((8, 7, 6)):                         # chisels
        d.line((x + 34 + i * 4, 27, x + 34 + i * 4, 30), fill=wd, width=2)
        d.line((x + 34 + i * 4, 31, x + 34 + i * 4, 30 + n - 2), fill=st)
    d.line((x + 48, 27, x + 52, 34), fill=st)                 # shears
    d.line((x + 52, 27, x + 48, 34), fill=st)
    d.point([(x + 48, 35), (x + 52, 35)], fill=(170, 66, 60))
    for i, c in enumerate([(170, 66, 60), (72, 104, 150), (196, 156, 72), (96, 128, 82), (206, 196, 170), (112, 84, 132)]):
        d.rectangle((x + 6 + i * 6, 37, x + 9 + i * 6, 40), fill=c)
        d.line((x + 6 + i * 6, 37, x + 9 + i * 6, 37), fill=mul(c, 1.3))


def hide(d, x):
    for a in (x, x + 26):
        box(d, a, 22, a + 1, G + 1, (124, 82, 50))
    box(d, x - 1, 23, x + 28, 24, (124, 82, 50))
    pts = [(x + 6, 28), (x + 10, 26), (x + 17, 26), (x + 21, 28), (x + 23, 33), (x + 20, 37), (x + 22, 43), (x + 17, 42),
           (x + 13, 45), (x + 10, 42), (x + 5, 43), (x + 7, 37), (x + 4, 33)]
    d.polygon(pts, fill=(178, 124, 78), outline=INK)
    d.polygon([(x + 9, 29), (x + 18, 29), (x + 19, 36), (x + 13, 41), (x + 8, 36)], fill=(196, 144, 94))
    for a, b in (((x + 2, 27), (x + 5, 29)), ((x + 25, 27), (x + 22, 29)), ((x + 2, 44), (x + 5, 42)), ((x + 25, 44), (x + 22, 42))):
        d.line(a + b, fill=(214, 196, 150))


def rack(d, x, r):
    """Unstrung bows and staves leaning in a barrel."""
    for i in range(6):
        a = x + 2 + i * 2
        t = r.randint(24, 30)
        c = r.choice([(150, 98, 58), (112, 70, 44), (182, 136, 82), (96, 62, 60)])
        d.line((a, 42, a + (i - 3), t), fill=INK, width=3)
        d.line((a, 42, a + (i - 3), t), fill=c)
        if i % 3 == 1:
            d.rectangle((a + i - 4, t - 2, a + i - 2, t), fill=(200, 84, 74) if i == 1 else (92, 156, 190))
    box(d, x, 40, x + 13, G + 2, (128, 82, 48))
    for y in (42, G):
        d.line((x, y, x + 13, y), fill=(96, 100, 108))


def logs(d, x):
    for k, (i, j) in enumerate(((0, 0), (1, 0), (2, 0), (.5, 1), (1.5, 1), (1, 2))):
        a, b = x + int(i * 8), G - 5 - j * 6
        d.ellipse((a - 1, b - 1, a + 8, b + 8), fill=INK)
        d.ellipse((a, b, a + 7, b + 7), fill=(196, 146, 92) if k % 2 else (178, 122, 74))
        d.ellipse((a + 2, b + 2, a + 5, b + 5), outline=(136, 88, 52))


def counter(d, x0, x1):
    box(d, x0, 41, x1, 43, (154, 102, 60))
    box(d, x0 + 2, 45, x1 - 2, G + 1, (104, 66, 42))
    for a in range(x0 + 5, x1 - 9, 14):
        d.rectangle((a, 46, a + 9, 49), outline=(76, 46, 30))
        d.line((a + 4, 47, a + 5, 47), fill=(214, 168, 76))


def loom(d, x):
    wd = (146, 98, 58)
    for a in (x, x + 34):
        box(d, a, 21, a + 2, G + 1, wd)
    for i in range(x + 5, x + 33, 2):
        d.line((i, 25, i, 36), fill=(206, 192, 160))
    for i in range(4):
        c = [(162, 62, 58), (206, 176, 96), (80, 104, 150), (162, 62, 58)][i]
        d.rectangle((x + 4, 38 + i * 2, x + 32, 39 + i * 2), fill=c)
        d.line((x + 4 + i % 2, 38 + i * 2, x + 32, 38 + i * 2), fill=mul(c, 1.18))
    box(d, x - 1, 22, x + 37, 24, wd)
    box(d, x - 1, 46, x + 37, 48, wd)


def kiln(d, x):
    br = (142, 80, 60)
    box(d, x + 9, 10, x + 19, 26, br)
    d.polygon([(x - 1, G + 2), (x - 1, 32), (x + 5, 25), (x + 23, 25), (x + 29, 32), (x + 29, G + 2)], fill=INK)
    d.polygon([(x, G + 1), (x, 32), (x + 6, 26), (x + 22, 26), (x + 28, 32), (x + 28, G + 1)], fill=br)
    for y in range(12, G + 1, 4):
        for a in range(x - 1 + (y // 4 % 2) * 4, x + 28, 8):
            if (y > 32 or y > 27 and x + 5 < a < x + 20 or x + 9 <= a <= x + 14) and a >= x:
                d.line((a, y, min(a + 6, x + 27), y), fill=(110, 58, 46))
                d.point((a, y + 1), fill=(172, 106, 80))
    d.pieslice((x + 6, 33, x + 22, 53), 180, 360, fill=INK)
    d.rectangle((x + 6, 43, x + 22, G), fill=INK)


def wheel(d, x):
    """The spinning wheel's frame; its spokes turn in moving()."""
    wd = (150, 100, 58)
    d.line((x, 38, x - 8, G + 1), fill=INK, width=3)
    d.line((x, 38, x + 8, G + 1), fill=INK, width=3)
    d.line((x, 38, x - 8, G + 1), fill=wd)
    d.line((x, 38, x + 8, G + 1), fill=wd)
    d.ellipse((x - 11, 27, x + 11, 49), outline=INK, width=3)
    d.ellipse((x - 10, 28, x + 10, 48), outline=wd)
    box(d, x + 15, 34, x + 16, G + 1, wd)
    box(d, x + 13, 30, x + 18, 34, (226, 220, 204))


def bolts(d, x):
    for i, c in enumerate([(150, 62, 60), (76, 96, 144), (198, 178, 132), (104, 76, 128), (92, 124, 84)]):
        a, t = x + i * 6, 31 + (i * 5) % 6
        box(d, a, t, a + 4, G + 1, c)
        d.line((a + 2, t + 2, a + 2, G + 1), fill=mul(c, .84))


def skeins(d, x0, cs):
    d.line((x0 - 3, 24, x0 + len(cs) * 8 - 2, 24), fill=INK, width=2)
    d.line((x0 - 3, 23, x0 + len(cs) * 8 - 2, 23), fill=(134, 90, 54))
    for i, c in enumerate(cs):
        a = x0 + i * 8
        d.rectangle((a - 1, 24, a + 4, 33), fill=INK)
        d.rectangle((a, 25, a + 3, 32), fill=c)
        d.line((a, 25, a, 32), fill=mul(c, 1.25))
        d.line((a, 29, a + 3, 29), fill=mul(c, .6))


def crate_box(d, x, y, w=16, h=9):
    box(d, x, y - h, x + w, y, (146, 98, 58))
    d.line((x, y - h // 2, x + w, y - h // 2), fill=(92, 58, 36))
    d.line((x + 3, y - h, x + 3, y), fill=(112, 72, 44))
    d.line((x + w - 3, y - h, x + w - 3, y), fill=(112, 72, 44))


@functools.lru_cache(None)
def room():
    r = random.Random(8)
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for x in range(0, W, 12):  # plank wall
        c = (112, 73, 45) if x // 12 % 2 else (104, 67, 41)
        c = mul(c, r.uniform(.94, 1.07))
        d.rectangle((x, 0, x + 11, G), fill=c)
        d.line((x, 0, x, G), fill=mul(c, .68))
        d.line((x + 1, 0, x + 1, G), fill=mul(c, 1.13))
        for _ in range(3):
            a, y = x + r.randint(3, 10), r.randint(18, 44)
            d.line((a, y, a, y + r.randint(3, 8)), fill=mul(c, .86))
    d.rectangle((0, 46, W, G - 1), fill=(84, 52, 34))
    d.line((0, 45, W, 45), fill=(58, 36, 25))
    d.line((0, 46, W, 46), fill=(122, 80, 50))
    for y in range(G, H):  # floorboards, wider as they come nearer
        d.line((0, y, W, y), fill=mul((128, 86, 54), .9 + (y - G) * .012))
    for k, y in enumerate((G, 53, 57, 62, 68)):
        d.line((0, y, W, y), fill=(74, 46, 31))
        d.line((0, y + 1, W, y + 1), fill=(148, 102, 65))
        for x in range(r.randint(0, 40), W, 52 + k * 6):
            d.line((x, y, x, y + (3, 4, 5, 6, 4)[k]), fill=(74, 46, 31))
    for _ in range(330):
        x, y = r.randrange(W), r.randrange(G + 2, H)
        d.line((x, y, x + r.randint(2, 6), y), fill=r.choice([(116, 76, 47), (140, 96, 61)]))
    for w in WINDOWS:
        box(d, w - 2, WIN_Y0 - 2, w + WIN_W + 1, WIN_Y1 + 2, (142, 94, 56))
        box(d, w - 4, WIN_Y1 + 2, w + WIN_W + 3, WIN_Y1 + 3, (164, 112, 68))
    # the middle: what you see on every screen
    loom(d, 276)
    shelf(d, 324, 376, r)
    counter(d, 322, 378)
    skeins(d, 758, [(158, 66, 62), (196, 160, 82), (76, 102, 148), (204, 192, 164), (100, 126, 84), (118, 88, 136)])
    pegboard(d, 518)
    kiln(d, KILN - 14)
    for i, (px, c) in enumerate(((614, (176, 98, 62)), (622, (150, 120, 96)))):
        jar(d, px, G + 1, 7 - i, 8 - i * 2, c)
    hide(d, 632)
    wheel(d, 678)
    rack(d, 436, r)
    # further out: only a wide window shows it
    bolts(d, 88)
    hide(d, 122)
    pegboard(d, 0 - 30)
    logs(d, 160)
    shelf(d, 246, 268, r)
    crate_box(d, 206, G + 2)
    crate_box(d, 226, G + 2)
    logs(d, 760)
    shelf(d, 858, 940, r)
    counter(d, 858, 940)
    rack(d, 788, r)
    d.rectangle((0, 17, W, 19), fill=INK)  # the beam the lanterns hang from
    d.rectangle((0, 0, W, 18), fill=(92, 58, 36))
    d.line((0, 18, W, 18), fill=(128, 84, 52))
    for x in range(7, W, 41):
        d.point((x, 17), fill=(60, 38, 26))
    # a rag rug where you stand
    for y in range(54, 66):
        k = math.sqrt(max(0, 1 - ((y - 59.5) / 6.2) ** 2))
        a = int(62 * k)
        t = abs(y - 59.5)
        c = (128, 58, 52) if t > 4 else (178, 138, 84) if t > 3 else (92, 66, 80) if t > 1.6 else (138, 66, 56)
        d.line((480 - a, y, 480 + a, y), fill=c)
        for x in range(480 - a + (y % 2), 480 + a, 3):
            d.point((x, y), fill=mul(c, .88))
        if a:
            d.point([(480 - a - 1, y), (480 + a + 1, y)], fill=(66, 38, 32))
    return im


@functools.lru_cache(None)
def glass_mask():
    a = Image.new("L", (W, H))
    d = ImageDraw.Draw(a)
    for w in WINDOWS:
        d.rectangle((w, WIN_Y0, w + WIN_W - 1, WIN_Y1), fill=255)
    return np.asarray(a) > 0


def view(li, look, t):
    """The hills and the windmill outside, the sky by the hour."""
    h = WIN_Y1 - WIN_Y0 + 1
    im = Image.new("RGB", (WIN_W, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        k = y / h
        d.line((0, y, WIN_W, y), fill=tuple(int(li.top[i] + (li.bot[i] - li.top[i]) * k) for i in range(3)))
    if look == "night":
        r = random.Random(3)
        for j in range(9):
            if math.sin(TAU * (t * 2 + j * .37)) > -.5:
                d.point((r.randrange(WIN_W), r.randrange(9)), fill=(206, 216, 246))
        d.ellipse((29, 1, 33, 5), fill=(238, 236, 214))
        d.ellipse((31, 0, 35, 4), fill=tuple(int(v) for v in li.top[:3]))
    else:
        for j, y in enumerate((2, 5)):
            x = (8 + 26 * j + t * 54) % 54 - 12
            c = {"day": (250, 252, 255), "dawn": (255, 226, 214), "dusk": (250, 190, 160)}[look]
            d.rectangle((x, y, x + 9, y + 1), fill=c)
            d.rectangle((x + 2, y - 1, x + 6, y - 1), fill=c)
    k = {"night": .42, "dawn": .8, "day": 1.25, "dusk": .72}[look]
    d.polygon([(0, 12), (8, 9), (17, 12), (27, 9), (40, 12), (40, h), (0, h)], fill=mul((66, 104, 62), k))
    d.polygon([(0, 15), (14, 13), (28, 15), (40, 13), (40, h), (0, h)], fill=mul((48, 80, 46), k))
    d.rectangle((9, 7, 12, 12), fill=mul((152, 132, 112), k))
    d.line((9, 6, 12, 6), fill=mul((130, 70, 54), k))
    for j in range(4):
        a = TAU * (t + j / 4)
        d.line((10, 7, 10 + 5 * math.cos(a), 7 + 5 * math.sin(a)), fill=mul((214, 196, 164), k))
    if look == "night":
        d.point((10, 10), fill=(255, 208, 112))
    sw = round(.6 * math.sin(TAU * t))
    d.rectangle((33, 9, 33, 14), fill=mul((84, 58, 40), k))
    d.rectangle((30 + sw, 6, 36 + sw, 10), fill=mul((60, 100, 54), k))
    d.rectangle((31 + sw, 5, 35 + sw, 5), fill=mul((78, 122, 66), k))
    d.line((WIN_W // 2 - 1, 0, WIN_W // 2 - 1, h), fill=(150, 102, 62))
    d.line((WIN_W // 2, 0, WIN_W // 2, h), fill=(104, 66, 40))
    d.line((0, 8, WIN_W, 8), fill=(136, 90, 54))
    return im


def lamp_at(j, t, lamps=LAMPS):
    a = .13 * math.sin(TAU * (t + j * .23))
    return lamps[j] + round(6 * math.sin(a)), 25


def lantern(d, x0, x, y):
    """A lantern swung to x, y, hung from the beam at x0."""
    d.line((x0, 19, x, y - 4), fill=INK)
    d.rectangle((x - 3, y - 4, x + 3, y - 3), fill=(52, 50, 54))
    d.rectangle((x - 3, y - 2, x + 3, y + 3), fill=(40, 34, 32))
    d.rectangle((x - 2, y - 2, x + 2, y + 3), fill=(255, 206, 118))
    d.rectangle((x - 3, y + 4, x + 3, y + 4), fill=(52, 50, 54))


def moving(im, look, t):
    li = library.Light(HOUR[look])
    v = view(li, look, t)
    for w in WINDOWS:
        im.paste(v, (w, WIN_Y0))
    d = ImageDraw.Draw(im)
    for j in range(len(LAMPS)):
        x, y = lamp_at(j, t)
        lantern(d, LAMPS[j], x, y)
    k = round(1.4 * math.sin(TAU * t * 2))  # the loom's heddle rocks, the shuttle runs
    box(d, 282, 30 + k, 308, 31 + k, (178, 126, 76))
    s = 283 + int(22 * (.5 + .5 * math.sin(TAU * t)))
    d.line((s, 37, s + 4, 37), fill=(238, 214, 150))
    for j in range(4):  # the spinning wheel
        a = TAU * (t * .5 + j / 8)
        dx, dy = 9 * math.cos(a), 9 * math.sin(a)
        d.line((678 - dx, 38 - dy, 678 + dx, 38 + dy), fill=(170, 118, 70))
    d.rectangle((677, 37, 679, 39), fill=(110, 72, 44))
    d.line((678, 28, 693, 32), fill=(226, 220, 204))


class Indoors:
    """A room lit by back(): what's in it, its windows and lanterns (x), its fire (x), its looks (as LOOKS), and what's
    drawn over the light (the cat). Cooking's kitchen is one too (cook_strip.py)."""

    def __init__(self, room, glass_mask, moving, pet, windows, lamps, fire, looks):
        self.room, self.glass_mask, self.moving, self.pet = room, glass_mask, moving, pet
        self.windows, self.lamps, self.fire, self.looks = windows, lamps, fire, looks


@functools.lru_cache(None)
def fields(look, windows):
    """What the light does that doesn't move: window shafts, glow round the glass."""
    li = library.Light(HOUR[look])
    lean = (.5 - li.p) * 44
    a = Image.new("L", (W, H))
    d = ImageDraw.Draw(a)
    for w in windows:
        for x0, x1 in ((w, w + 18), (w + 21, w + 39)):
            d.polygon([(x0, WIN_Y1 - 8), (x1, WIN_Y1 - 8), (x1 + lean + 5, 66), (x0 + lean - 3, 66)], fill=120)
            d.polygon([(x0 + lean * .55, G + 1), (x1 + lean * .55 + 2, G + 1), (x1 + lean + 5, 66), (x0 + lean - 3, 66)], fill=215)
    sh = np.asarray(a.filter(ImageFilter.GaussianBlur(1.4)), np.float64) / 255
    glow = np.zeros((H, W))
    for w in windows:
        q = np.sqrt(((XX - w - 20) / 58) ** 2 + ((YY - 32) / 36) ** 2)
        glow = np.maximum(glow, np.clip(1 - q, 0, 1) ** 2)
    ray = np.array(li.ray[:3], np.float64) / 255
    return sh, glow, ray


def back(look, f, place=None):
    """Room frame f of N: 960 x 72."""
    place = place or WORKSHOP
    lamps_x, fire_x = place.lamps, place.fire
    t = f / N
    im = place.room().copy()
    place.moving(im, look, t)
    alb = np.asarray(im, np.float64)
    amb, win, lamps, _ = place.looks[look]
    sh, glow, ray = fields(look, tuple(place.windows))
    L = np.zeros((H, W, 3)) + amb
    L += ((sh * .55 * (1 + .06 * math.sin(TAU * t)) + glow * .4) * win)[..., None] * ray
    warm, fire = np.array((1, .72, .42)), np.array((1, .5, .22))
    for j in range(len(lamps_x)):
        x, y = lamp_at(j, t, lamps_x)
        q = np.sqrt(((XX - x) / 92) ** 2 + ((YY - y - 6) / 58) ** 2)
        fl = 1 + .07 * math.sin(TAU * (t * 3 + j * .3)) + .04 * math.sin(TAU * (t * 7 + j))
        L += (np.clip(1 - q, 0, 1) ** 2 * fl * lamps * 1.15)[..., None] * warm
    q = np.sqrt(((XX - 486) / 80) ** 2 + ((YY - 36) / 44) ** 2)  # lamplight falls on the bench after dark
    L += (np.clip(1 - q, 0, 1) ** 2 * lamps * .8)[..., None] * warm
    q = np.sqrt(((XX - fire_x) / 52) ** 2 + ((YY - 48) / 26) ** 2)
    fl = 1 + .14 * math.sin(TAU * t * 5) + .08 * math.sin(TAU * t * 11)
    L += (np.clip(1 - q, 0, 1) ** 2 * fl * (.35 + lamps * .6))[..., None] * fire
    rgb = alb * L
    rgb = np.where(place.glass_mask()[..., None], alb, rgb)
    for j in range(len(lamps_x)):
        x, y = lamp_at(j, t, lamps_x)
        rgb[y - 2:y + 4, x - 2:x + 3] = alb[y - 2:y + 4, x - 2:x + 3]
    q = np.clip(rgb, 0, 255) / 255 * 15 + DITHER * .9
    out = Image.fromarray((np.clip(np.floor(q + .5), 0, 15) * 17).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(out)
    for j in range(len(lamps_x)):
        x, y = lamp_at(j, t, lamps_x)
        d.line((x, y, x, y + 2), fill=(255, 150, 60))
        d.point((x + (1 if math.sin(TAU * (t * 3 + j * .3)) > .5 else 0), y - 1), fill=(255, 246, 196))
    r = random.Random(4)  # the kiln's fire
    for i in range(-6, 7):
        h = 2.6 + 2.6 * (1 - abs(i) / 7) + 1.7 * math.sin(TAU * (t * r.choice((3, 4, 5)) + r.random()))
        for y in range(int(max(1, h))):
            c = (255, 236, 150) if y < h * .35 else (255, 164, 60) if y < h * .7 else (214, 82, 40)
            d.point((fire_x + i, G - y), fill=c)
    for i in range(3):
        p = (t * 2 + i / 3) % 1
        if p < .7:
            d.point((fire_x - 3 + i * 3 + round(math.sin(p * 9)), 46 - int(p * 10)), fill=(255, 170, 70))
    r = random.Random(5)  # dust in the shafts
    for _ in range(260):
        x, y0, s = r.uniform(0, W - 1), r.uniform(0, 1), r.random()
        y = 34 + ((y0 + t) % 1) * 31
        x += 3 * math.sin(TAU * (t + s))
        xi, yi = int(x) % W, int(y)
        if sh[yi, xi] > .3 and math.sin(TAU * (t * 3 + s)) > -.1:
            d.point((xi, yi), fill=mul(tuple(ray * 255), .95 if s > .6 else .75))
    if look == "night":
        x, y = lamp_at(2, t, lamps_x)
        a = TAU * t * 2
        mx, my = x + 9 * math.cos(a), y + 4 * math.sin(a) + 2
        d.point((mx, my), fill=(222, 206, 170))
        d.point([(mx - 1, my - f % 2), (mx + 1, my - f % 2)], fill=(180, 164, 130))
    place.pet(out, look, t, f)
    return out


def cat(im, look, t, f):
    """The workshop's cat: asleep by the kiln after dark, sat in the window's sun by day."""
    if look in ("night", "dusk"):
        p, x, y = "sleep_%d_l" % (f // 12 % 2), 566, 56
    elif look == "day":
        p, x, y = ("sit_r", 398, 56)
    else:
        p, x, y = "walk_%d_r" % (f // 2 % 2), 386 + int(t * 40), 56
    a = np.asarray(workshop.cat(p[:-2], p[-1])).astype(np.float64)
    a[..., :3] *= np.array(LOOKS[look][3]) / 255 * (1.15 if look == "day" else 1)
    a = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    im.paste(a, (x - 20, y - 24), a)


WORKSHOP = Indoors(room, glass_mask, moving, cat, WINDOWS, LAMPS, KILN, LOOKS)


def fx(ids, name="workshop", place=None):
    """Spec name -> its BackdropFx loops, as farm_strip.fx(), one job per look (backdrops.py). The light moves everywhere,
    so the whole scene is one loop."""
    out = {}
    for look in ids:
        loop = "farmstrip_%s_%s" % (name, look)
        out["farmstrip_%s_living_%s" % (name, look)] = {"scene_w": W, "scene_h": H, "loops": [(loop, 0, 0, FPS, [back(look, f, place).convert("RGBA") for f in range(N)])]}
    return out
