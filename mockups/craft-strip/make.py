"""Crafting's work scene as a living strip: one workshop for every recipe, only the bench changes with the craft.
Run from the repo's root: python3 mockups/craft-strip/make.py [quick]. Mockup only: nothing here is read by the game."""
import functools
import math
import os
import random
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = ["mockups/farm-chores", "Tools/ArtGen"]
import make as m  # noqa: E402  (the farm chores' sheet helpers, not this file)
import anim  # noqa: E402
from art import arms, library  # noqa: E402
from art.backdrop_styles import BAYER  # noqa: E402
from artgen import hexc, shade  # noqa: E402

W, H, G, N, FPS, TAU = 960, 72, 50, 48, 12, math.tau
SECS, OFF, INK = 4.0, 17, (27, 17, 12)
YY, XX = np.mgrid[0:H, 0:W].astype(np.float64)
DITHER = np.tile(BAYER - 0.5, (H // 4, W // 4))[..., None]

# ---------------------------------------------------------------- the workshop

LOOKS = {  # ambient, window, lamps, how the crafters are tinted (indoors: lamplight softens the hour)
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


def lamp_at(j, t):
    a = .13 * math.sin(TAU * (t + j * .23))
    return LAMPS[j] + round(6 * math.sin(a)), 25


def moving(im, look, t):
    li = library.Light(HOUR[look])
    v = view(li, look, t)
    for w in WINDOWS:
        im.paste(v, (w, WIN_Y0))
    d = ImageDraw.Draw(im)
    for j in range(len(LAMPS)):
        x, y = lamp_at(j, t)
        d.line((LAMPS[j], 19, x, y - 4), fill=INK)
        d.rectangle((x - 3, y - 4, x + 3, y - 3), fill=(52, 50, 54))
        d.rectangle((x - 3, y - 2, x + 3, y + 3), fill=(40, 34, 32))
        d.rectangle((x - 2, y - 2, x + 2, y + 3), fill=(255, 206, 118))
        d.rectangle((x - 3, y + 4, x + 3, y + 4), fill=(52, 50, 54))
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


@functools.lru_cache(None)
def fields(look):
    """What the light does that doesn't move: window shafts, glow round the glass."""
    li = library.Light(HOUR[look])
    lean = (.5 - li.p) * 44
    a = Image.new("L", (W, H))
    d = ImageDraw.Draw(a)
    for w in WINDOWS:
        for x0, x1 in ((w, w + 18), (w + 21, w + 39)):
            d.polygon([(x0, WIN_Y1 - 8), (x1, WIN_Y1 - 8), (x1 + lean + 5, 66), (x0 + lean - 3, 66)], fill=120)
            d.polygon([(x0 + lean * .55, G + 1), (x1 + lean * .55 + 2, G + 1), (x1 + lean + 5, 66), (x0 + lean - 3, 66)], fill=215)
    sh = np.asarray(a.filter(ImageFilter.GaussianBlur(1.4)), np.float64) / 255
    glow = np.zeros((H, W))
    for w in WINDOWS:
        q = np.sqrt(((XX - w - 20) / 58) ** 2 + ((YY - 32) / 36) ** 2)
        glow = np.maximum(glow, np.clip(1 - q, 0, 1) ** 2)
    ray = np.array(li.ray[:3], np.float64) / 255
    return sh, glow, ray


def back(look, f):
    """Room frame f of N: 960 x 72."""
    t = f / N
    im = room().copy()
    moving(im, look, t)
    alb = np.asarray(im, np.float64)
    amb, win, lamps, _ = LOOKS[look]
    sh, glow, ray = fields(look)
    L = np.zeros((H, W, 3)) + amb
    L += ((sh * .55 * (1 + .06 * math.sin(TAU * t)) + glow * .4) * win)[..., None] * ray
    warm, fire = np.array((1, .72, .42)), np.array((1, .5, .22))
    for j in range(len(LAMPS)):
        x, y = lamp_at(j, t)
        q = np.sqrt(((XX - x) / 92) ** 2 + ((YY - y - 6) / 58) ** 2)
        fl = 1 + .07 * math.sin(TAU * (t * 3 + j * .3)) + .04 * math.sin(TAU * (t * 7 + j))
        L += (np.clip(1 - q, 0, 1) ** 2 * fl * lamps * 1.15)[..., None] * warm
    q = np.sqrt(((XX - 486) / 80) ** 2 + ((YY - 36) / 44) ** 2)  # lamplight falls on the bench after dark
    L += (np.clip(1 - q, 0, 1) ** 2 * lamps * .8)[..., None] * warm
    q = np.sqrt(((XX - KILN) / 52) ** 2 + ((YY - 48) / 26) ** 2)
    fl = 1 + .14 * math.sin(TAU * t * 5) + .08 * math.sin(TAU * t * 11)
    L += (np.clip(1 - q, 0, 1) ** 2 * fl * (.35 + lamps * .6))[..., None] * fire
    rgb = alb * L
    rgb = np.where(glass_mask()[..., None], alb, rgb)
    for j in range(len(LAMPS)):
        x, y = lamp_at(j, t)
        rgb[y - 2:y + 4, x - 2:x + 3] = alb[y - 2:y + 4, x - 2:x + 3]
    q = np.clip(rgb, 0, 255) / 255 * 15 + DITHER * .9
    out = Image.fromarray((np.clip(np.floor(q + .5), 0, 15) * 17).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(out)
    for j in range(len(LAMPS)):
        x, y = lamp_at(j, t)
        d.line((x, y, x, y + 2), fill=(255, 150, 60))
        d.point((x + (1 if math.sin(TAU * (t * 3 + j * .3)) > .5 else 0), y - 1), fill=(255, 246, 196))
    r = random.Random(4)  # the kiln's fire
    for i in range(-6, 7):
        h = 2.6 + 2.6 * (1 - abs(i) / 7) + 1.7 * math.sin(TAU * (t * r.choice((3, 4, 5)) + r.random()))
        for y in range(int(max(1, h))):
            c = (255, 236, 150) if y < h * .35 else (255, 164, 60) if y < h * .7 else (214, 82, 40)
            d.point((KILN + i, G - y), fill=c)
    for i in range(3):
        p = (t * 2 + i / 3) % 1
        if p < .7:
            d.point((KILN - 3 + i * 3 + round(math.sin(p * 9)), 46 - int(p * 10)), fill=(255, 170, 70))
    r = random.Random(5)  # dust in the shafts
    for _ in range(260):
        x, y0, s = r.uniform(0, W - 1), r.uniform(0, 1), r.random()
        y = 34 + ((y0 + t) % 1) * 31
        x += 3 * math.sin(TAU * (t + s))
        xi, yi = int(x) % W, int(y)
        if sh[yi, xi] > .3 and math.sin(TAU * (t * 3 + s)) > -.1:
            d.point((xi, yi), fill=mul(tuple(ray * 255), .95 if s > .6 else .75))
    if look == "night":
        x, y = lamp_at(2, t)
        a = TAU * t * 2
        mx, my = x + 9 * math.cos(a), y + 4 * math.sin(a) + 2
        d.point((mx, my), fill=(222, 206, 170))
        d.point([(mx - 1, my - f % 2), (mx + 1, my - f % 2)], fill=(180, 164, 130))
    cat(out, look, t, f)
    return out


def cat(im, look, t, f):
    """The workshop's cat: asleep by the kiln after dark, sat in the window's sun by day."""
    if look in ("night", "dusk"):
        p, x, y = "sleep_%d_l" % (f // 24 % 2), 566, 56
    elif look == "day":
        p, x, y = ("sit_r", 398, 56)
    else:
        p, x, y = "walk_%d_r" % (f // 4 % 2), 386 + int(t * 40), 56
    a = np.asarray(m.art("Workshop/cat_" + p)).astype(np.float64)
    a[..., :3] *= np.array(LOOKS[look][3]) / 255 * (1.15 if look == "day" else 1)
    a = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    im.paste(a, (x - 20, y - 24), a)


# ---------------------------------------------------------------- the crafts

STEPS = 12  # frames in one stroke: a second
# recipe: name, kind, finished item, colours of what it's made from (dark, mid, light), mirrored
WOODS = {"oak": ("#6b4326", "#94623a", "#bd8a56"), "yew": ("#5a2f22", "#83483a", "#b0705a"), "normal": ("#74502e", "#a37542", "#cfa268")}
RECIPES = {
    "bow_yew": ("Yew Bow", "wood", "unstrung_bow_yew", WOODS["yew"], True),
    "staff_oak": ("Oak Staff", "wood", "blank_staff_oak", WOODS["oak"], False),
    "totem_oak": ("Oak Totem", "wood", "totem_oak", WOODS["oak"], False),
    "bone_totem": ("Bone Totem", "wood", "bone_totem_yew", ("#8f8670", "#c2b99c", "#ebe4cc"), False),
    "ring": ("Gold Ring", "jewel", "gold_ring", ("#8a6420", "#c4922e", "#f0c95a"), False),
    "pendant": ("Ruby Pendant", "jewel", "gold_ruby_pendant", ("#8a6420", "#c4922e", "#f0c95a"), False),
    "leather": ("Leather Body", "leather", "leather_body", ("#6a4426", "#8d5f38", "#ab7a4c"), False),
    "chaps": ("Wyvernhide Chaps", "leather", "wyvernhide_chaps", None, False),
    "robe": ("Arcane Robe", "cloth", "arcane_robe_top", None, False),
    "robe2": ("Apprentice Robe", "cloth", "apprentice_robe_top", None, False),
    "dish": ("Cooking Dish", "clay", "cooking_dish", ("#6c6260", "#948884", "#b8aca6"), False),
    "vial": ("Vial", "glass", "vial", ("#d8641e", "#ff9c38", "#ffe08a"), False),
}
KINDS = ["wood", "jewel", "leather", "cloth", "clay", "glass"]
BX, TOP = 23, 37  # the bench's middle and top on the 48 px station frame (which stands at lane x 22)
ST = 22


def lerp(keys, f):
    """keys: (frame, value...), looping over STEPS."""
    n = len(keys)
    for i in range(n):
        a, b = keys[i], keys[(i + 1) % n]
        f0, f1 = a[0], b[0] if i + 1 < n else STEPS + keys[0][0]
        if f0 <= f < f1:
            k = (f - f0) / (f1 - f0)
            return [u + (v - u) * k for u, v in zip(a[1:], b[1:])]
    return list(keys[0][1:])


# near hand x, y, tool tip x, y, body dip: worker frame px
STROKE = {
    "wood": [(0, 31, 28, 36, 30, 0), (2, 31, 28, 36, 30, 0), (6, 37, 21, 42, 23, 1), (8, 36, 19, 41, 18, 0)],
    "jewel": [(0, 33, 18, 38, 14, 0), (3, 32, 16, 36, 11, 0), (5, 35, 23, 41, 22, 1), (7, 34, 20, 39, 17, 0), (9, 35, 23, 41, 22, 1), (10, 34, 20, 39, 17, 0)],
    "leather": [(0, 36, 25, 40, 25, 0), (3, 37, 25, 42, 25, 1), (5, 35, 23, 39, 22, 0), (8, 27, 12, 30, 9, 0), (9, 27, 12, 30, 9, 0)],
    "cloth": [(0, 37, 26, 41, 27, 0), (3, 38, 26, 42, 26, 1), (5, 36, 23, 40, 22, 0), (8, 29, 11, 32, 8, 0), (9, 29, 11, 32, 8, 0)],
    "clay": [(0, 34, 33, 0, 0, 0), (6, 35, 28, 0, 0, 0), (8, 35, 28, 0, 0, 0)],
    "glass": [(0, 30, 21, 0, 0, 0), (3, 31, 20, 0, 0, 0), (6, 30, 21, 0, 0, 1), (9, 29, 20, 0, 0, 0)],
}
HOLD = {"wood": (32, 31), "jewel": (34, 30), "leather": (34, 30), "cloth": (34, 30), "clay": None, "glass": (24, 19)}


@functools.lru_cache(None)
def crafter(who, kind, f):
    hx, hy, tx, ty, bob = [round(v) for v in lerp(STROKE[kind], f)]
    look = anim.LOOKS[who]
    skin, cloth = hexc(look["skin"]), hexc(look["cloth"])
    steel, wood = hexc(anim.AXE_METALS["iron"]), hexc("#7a5130")
    if kind in ("leather", "cloth"):
        thread = hexc("#e8dcb8" if kind == "leather" else "#ff9a62")
    body = arms.nearer(anim.player_pose(0, bob, who, None, "chop", arm=False), cloth, 5)
    n = lambda p: (p[0] / 48.0, p[1] / 48.0)

    def limb(c, h, far=False):
        arms.arm(c, [(.36, .60 + bob / 48), n(h)], skin, cloth, far=far)

    def fist(c, h, far=False):
        arms.hand(c, h[0] / 48, h[1] / 48, skin, cloth, far)

    def draw(c):
        hold = HOLD[kind] or (hx + 1, hy - 1)
        limb(c, hold, True)
        if kind != "clay":
            fist(c, hold, True)
        body(c)
        if kind == "glass":  # the blowpipe, from the lips to the bubble
            c.line([n((20, 19)), n((41, 21))], (58, 60, 66, 255), .05)
            c.line([n((20, 18.6)), n((41, 20.6))], (150, 154, 162, 255), .018)
        limb(c, (hx, hy))
        if kind == "wood":
            c.line([n((hx - 2, hy)), n((hx, hy))], wood, .05)
            c.line([n((hx, hy)), n((tx, ty))], steel, .05)
            c.line([n((hx, hy - .5)), n((tx, ty - .5))], shade(steel, 1.4), .014)
        elif kind == "jewel":
            c.line([n((hx - 2, hy + 2)), n((tx, ty))], wood, .035)
            c.line([n((tx - 1, ty - 2)), n((tx + 2, ty + 1))], steel, .085)
        elif kind in ("leather", "cloth"):
            c.line([n((hx, hy)), n((tx, ty))], steel, .02 if kind == "cloth" else .035)
        fist(c, (hx, hy))
    im = anim.render48(draw)
    if kind in ("leather", "cloth") and 4 <= f <= 11:  # the thread drawn through and pulled tight
        d = ImageDraw.Draw(im)
        d.line((hx + 2, hy, 41, 26), fill=thread)
    return im


@functools.lru_cache(None)
def bench(kind, f):
    im = Image.new("RGBA", (48, 48))
    d = ImageDraw.Draw(im)
    wd = (150, 98, 57)
    d.ellipse((4, 42, 43, 47), fill=(0, 0, 0, 70))
    if kind == "clay":  # the potter's wheel: the head and the flywheel turn
        box(d, 21, 37, 25, 43, (112, 72, 44))
        box(d, 8, 41, 38, 43, wd)
        for a in (9, 36):
            box(d, a, 41, a + 1, 45, (112, 72, 44))
        box(d, 10, TOP, 36, TOP + 1, (128, 118, 112))
        for j in range(3):
            a = TAU * (f / STEPS * 2 + j / 3)
            if math.sin(a) > -.2:
                x = 23 + 12 * math.cos(a)
                d.line((x, TOP + 1, x + 1, TOP + 1), fill=(204, 196, 188))
                d.line((x * 1.0, 41, x + 3, 41), fill=(206, 154, 96))
        jar(d, 42, 45, 5, 7, (92, 120, 140))
        return im
    box(d, 5, TOP, 41, TOP + 2, wd)
    d.line((5, TOP + 1, 40, TOP + 1), fill=(132, 84, 48))
    for a in (8, 36):
        box(d, a, TOP + 4, a + 2, 45, (112, 72, 44))
    d.line((12, 41, 34, 41), fill=INK, width=3)
    d.line((12, 41, 34, 41), fill=(112, 72, 44))
    if kind == "jewel":
        box(d, 12, TOP - 3, 33, TOP - 1, (92, 96, 106), 1.5)
        for i, c in enumerate([(206, 58, 80), (76, 176, 120), (88, 128, 220)]):
            d.point((36 + i * 2, TOP - 1), fill=c)
            d.point((36 + i * 2, TOP - 2), fill=mul(c, 1.5))
    elif kind == "glass":
        box(d, 16, TOP - 4, 30, TOP - 1, (104, 108, 116), 1.4)
    elif kind == "cloth":
        box(d, 37, TOP - 5, 40, TOP - 1, (206, 84, 60))
        d.line((36, TOP - 5, 41, TOP - 5), fill=(206, 170, 118))
    elif kind == "leather":
        box(d, 37, TOP - 4, 40, TOP - 1, (214, 200, 160))
    return im


@functools.lru_cache(None)
def finished(rid):
    """The finished item on the station frame, its feet on the bench."""
    _, kind, item, _, flip = RECIPES[rid]
    a = m.art("Items/" + item)
    if flip:
        a = a.transpose(Image.FLIP_LEFT_RIGHT)
    a = np.asarray(a).copy()
    a[a[..., 3] < 200] = 0  # its painted shadow
    a = Image.fromarray(a, "RGBA")
    a = a.crop(a.getbbox())
    b = np.asarray(a).astype(int)
    dark = [(b[y][b[y][:, 3] > 0][:, :3].sum(axis=1).mean() < 135) for y in range(len(b))]
    n = len(b)
    while n > 2 and dark[n - 1] and dark[n - 2]:  # a shadow painted under it: one dark row is its edge
        n -= 1
    a = a.crop((0, 0, a.width, n))
    top = TOP - 3 if kind == "jewel" else TOP
    im = Image.new("RGBA", (48, 48))
    im.alpha_composite(a, (BX - a.width // 2, max(0, top - a.height)))
    return im


def grow(mask, n):
    im = Image.fromarray((mask * 255).astype(np.uint8), "L")
    for _ in range(n):
        im = im.filter(ImageFilter.MaxFilter(3))
    return np.asarray(im) > 0


@functools.lru_cache(None)
def piece(rid, s):
    """The work after s of 5 parts: 0 the raw stuff, 5 the finished item."""
    _, kind, item, cols, _ = RECIPES[rid]
    fin = finished(rid)
    if s >= 5:
        return fin
    a = np.asarray(fin).copy()
    mask = a[..., 3] > 0
    ys, xs = np.nonzero(mask)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    if cols:
        cols = [c3(c) for c in cols]
    else:
        px = a[mask][:, :3]
        px = px[px.sum(axis=1) > 110]
        md = np.median(px, axis=0)
        cols = [mul(md, .8), mul(md, 1.0), mul(md, 1.3)]
    if kind == "clay":  # the walls rise
        k = (.34, .5, .66, .82, 1)[s]
        w = (.62, .74, .84, .93, 1)[s]
        g = np.asarray(fin.crop((x0, y0, x1 + 1, y1 + 1)).convert("L"), np.float64)
        al = Image.fromarray((mask[y0:y1 + 1, x0:x1 + 1] * 255).astype(np.uint8))
        size = (max(4, int((x1 - x0 + 1) * w)), max(6, int((y1 - y0 + 1) * k)))
        al, g = al.resize(size, 0), np.asarray(Image.fromarray(g.astype(np.uint8)).resize(size, 0)).astype(float)
        c = np.where((g > 118)[..., None], cols[2], np.where((g > 62)[..., None], cols[1], cols[0]))
        c = np.where((g < 34)[..., None], INK, c).astype(np.uint8)
        out = Image.new("RGBA", (48, 48))
        out.paste(Image.fromarray(c, "RGB"), (BX - size[0] // 2, TOP - size[1]), al)
        return m.outline(out) or out
    if kind == "glass":  # the bubble on the pipe's end swells
        out = Image.new("RGBA", (48, 48))
        d = ImageDraw.Draw(out)
        r = 2.5 + s * 1.1
        cx, cy = 20 + r, 21
        d.ellipse((cx - r - 1, cy - r - 1, cx + r + 1.5, cy + r + 1), fill=INK + (255,))
        d.ellipse((cx - r, cy - r, cx + r + .5, cy + r), fill=cols[0] + (255,))
        d.ellipse((cx - r + 1, cy - r, cx + r - .5, cy + r - 1.5), fill=cols[1] + (255,))
        d.rectangle((cx - r / 2, cy - r / 2 - .5, cx - r / 2 + 1, cy - r / 2 + .5), fill=cols[2] + (255,))
        return out
    # wood, metal and hide: a rough blank of the shape, worked into the finished thing part by part
    rough = grow(mask, 2 if kind == "wood" else 1) if kind != "cloth" else grow(mask, 1)
    rough[(TOP if kind != "jewel" else TOP - 3):] = False
    rough[:y0] = False
    core = rough & ~(grow(~rough, 1))
    out = np.zeros((48, 48, 4), np.uint8)
    r = np.random.RandomState(6)
    for y in range(48):
        for x in range(48):
            if not rough[y, x]:
                continue
            if not core[y, x]:
                c = INK
            elif kind == "wood":
                c = cols[2] if not core[y - 1, x] else cols[0] if not core[y, min(47, x + 1)] or (x * 3 + y // 3) % 11 == 0 else cols[1]
            else:
                c = cols[2] if not core[y - 1, x] or not core[y, x - 1] else cols[0] if not core[y, min(47, x + 1)] else cols[1]
                if kind in ("leather", "cloth") and (x + y) % 5 == 0 and not (core[y - 2:y + 3, x - 2:x + 3].all()):
                    c = (240, 232, 214)  # chalk marks round the cut
            out[y, x] = tuple(c) + (255,)
    k = s / 5
    for y in range(48):
        for x in range(48):
            u = (y - y0) / (y1 - y0 + 1) if kind in ("wood", "jewel") else (x - x0) / (x1 - x0 + 1)
            if s and u < k + r.uniform(-.03, .03):
                out[y, x] = a[y, x]
    return Image.fromarray(out, "RGBA")


@functools.lru_cache(None)
def fx(rid, s, f):
    """What flies off the work: curls and shavings, sparks, a glint, the wheel's shine."""
    _, kind, _, cols, _ = RECIPES[rid]
    im = Image.new("RGBA", (48, 48))
    d = ImageDraw.Draw(im)
    if kind == "wood":
        lite = c3(cols[2])
        for i in range(min(9, s * 2)):  # the pile grows
            x = 7 + (i * 5) % 13
            d.line((x, TOP - 1 - (i > 5), x + 1, TOP - 1 - (i > 5)), fill=mul(lite, 1.12 if i % 2 else .92))
        for j in range(2):
            p = (f - 3 - j * 3) % STEPS
            if p < 7:
                x, y = 18 - p * 1.3 - j * 2, 20 - 5 * p / 2 + p * p * .75 + j * 3
                if y < TOP - 1:
                    d.point([(x, y), (x + 1, y - 1), (x + 2, y - 1), (x + 3, y)], fill=mul(lite, 1.2))
                    d.point((x + 3, y + 1), fill=mul(lite, .85))
    elif kind == "jewel":
        for h in (5, 9):
            p = f - h
            if 0 <= p < 4:
                r = random.Random(h)
                for _ in range(8):
                    a = r.uniform(-math.pi, 0)
                    v = r.uniform(1.5, 3.2)
                    x, y = 20 + math.cos(a) * v * (p + 1), 22 + math.sin(a) * v * (p + 1) * .8 + p * p * .5
                    d.point((x, y), fill=(255, 246, 190) if p < 2 else (255, 176, 70))
                if p == 0:
                    d.line((17, 22, 23, 22), fill=(255, 250, 216))
                    d.line((20, 19, 20, 25), fill=(255, 250, 216))
    elif kind == "clay":
        b = piece(rid, s).getbbox()
        for j in range(3):  # wet clay shines as it turns
            a = TAU * (f / STEPS * 2 + j / 3)
            if math.sin(a) > 0:
                x = 23 + (b[2] - b[0]) * .36 * math.cos(a)
                y = b[3] - 4 - j * max(1, (b[3] - b[1] - 9) // 3)
                d.line((x, y, x + 2, y), fill=(222, 214, 206))
    elif kind == "glass":
        for j in range(3):
            p = (f / STEPS + j / 3) % 1
            d.point((22 + j * 3 + round(math.sin(p * 7 + j)), 13 - int(p * 8)), fill=(255, 190, 100, int(230 * (1 - p))))
    return im


@functools.lru_cache(None)
def crate(rid, n):
    """The crate beside the bench: up to five finished pieces, on a 24 x 24 frame, feet at 23."""
    im = Image.new("RGBA", (24, 24))
    d = ImageDraw.Draw(im)
    ic = finished(rid)
    ic = ic.crop(ic.getbbox())
    ic = ic.resize((max(4, ic.width // 2), max(4, ic.height // 2)), 0)
    d.ellipse((1, 20, 23, 23), fill=(0, 0, 0, 70))
    d.rectangle((3, 11, 20, 15), fill=(58, 36, 24))
    for i in range(n):
        im.alpha_composite(ic, (max(0, min(24 - ic.width, 3 + (i * 7) % 15 - ic.width // 6)), max(0, 17 - ic.height + (i % 2))))
    box(d, 3, 14, 20, 21, (152, 102, 60))
    d.line((3, 18, 20, 18), fill=(98, 62, 38))
    return im


# ---------------------------------------------------------------- the bar

def tint(im, look):
    if look == "day":
        return im
    a = np.asarray(im).astype(np.float64)
    a[..., :3] *= np.array(LOOKS[look][3]) / 255
    return Image.fromarray(a.astype(np.uint8), "RGBA")


@functools.lru_cache(8)
def back_cached(look, f):
    return back(look, f)


def bar(w, rid, crew=1, look="day", f=20, S=1, card=True):
    """f: frame at 12 a second. Laid out with the built strips' numbers (thieving-strip/built.py)."""
    Hh, portrait, Z = 144, w < 700, 3
    t = f / FPS
    bg = back_cached(look, f % N).resize((W * Z, H * Z), 0)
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

        def al(a, left, up=0):
            a = tint(a, look).resize((a.width * sc, a.height * sc), 0)
            y, l = floor - a.height - int(up * sc), X + int(left * sc)
            if l < w and l + a.width > 0 and y + a.height > 0:
                im.alpha_composite(a, (max(0, l), max(0, y)), (max(0, -l), max(0, -y)))
        fly = cuts and since < .5
        side = i == 0 or step >= 150
        n = cuts - 1 if fly else cuts
        al(bench(kind, k), ST)
        if side:
            al(crate(rid, 0 if n == 0 else (n - 1) % 5 + 1), 64)
        al(piece(rid, s), ST)
        al(crafter(m.WHO[i], kind, k), 0)
        al(fx(rid, s, k), ST)
        if fly:  # the finished piece hops into the crate
            q = since / .5
            a = finished(rid)
            al(a, ST + 30 * q, 16 * 4 * q * (1 - q) * .5 - 6 * q)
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
    im = Image.new("RGBA", (w, 144))
    bg = m.art("Anim/bg_crafting").resize((384, 144), 0)
    for x in range(0, w, 384):
        im.paste(bg, (x, 0))
    x = (w - 210) // 2
    im.alpha_composite(m.art("Anim/player_carve").crop((96, 0, 144, 48)).resize((144, 144), 0), (x, -8))
    im.alpha_composite(m.art("Anim/craft_%s_idle" % RECIPES[rid][2]).crop((0, 0, 48, 48)).resize((144, 144), 0), (x + 66, -8))
    d = ImageDraw.Draw(im)
    d.rectangle((x + 8, 135, x + 76, 142), fill=INK, outline=(0, 0, 0))
    d.rectangle((x + 9, 136, x + 50, 141), fill=(217, 173, 85))
    return m.frame_card(im.convert("RGB").resize((w * S, 144 * S), 0), S)


def one(a):
    return (today if a[0] == "today" else bar)(*a[1])


def gif_frame(f):
    f += 48 * 2
    ims = [bar(760, "totem_oak", 1, "day", f), bar(760, "ring", 3, "night", f), bar(760, "dish", 1, "dusk", f), bar(760, "robe", 2, "dawn", f)]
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
    ids = list(RECIPES)
    looks = ["day", "dawn", "day", "night", "dusk", "night", "day", "dusk", "night", "dawn", "day", "dusk"]
    jobs = {
        "1-before-after.png": (1, [("today", (1250, "totem_oak", S)), ("new", (1250, "totem_oak", 1, "day", F + 32, S))]),
        "2-every-craft.png": (1, [("new", (1250, r, 1, l, F + 30 + i % 3, S)) for i, (r, l) in enumerate(zip(ids, looks))]),
        "3-full-crew.png": (1, [("new", (1250, r, 5, l, F + 29, S)) for r, l in (("bow_yew", "day"), ("pendant", "night"), ("chaps", "dusk"), ("dish", "dawn"))]),
        "4-phone.png": (3, [("new", (374, r, n, l, F + 30, S)) for r, n, l in (("staff_oak", 1, "day"), ("ring", 1, "night"), ("robe", 1, "dusk"), ("vial", 1, "dawn"), ("totem_oak", 3, "night"), ("leather", 5, "day"))]),
        "5-a-piece.png": (3, [("new", (374, r, 1, "day", F + k, S)) for r in ("totem_oak", "dish", "leather") for k in (8, 28, 51)]),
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
