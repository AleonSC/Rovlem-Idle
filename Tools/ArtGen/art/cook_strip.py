"""Cooking's work scene (WorkScene.cs strip mode, FarmStripSky.ShowLand "farmstrip_kitchen"; mockups/cook-strip): one inn
kitchen for every recipe, 960x72 as the other strips' places, following the time of day. Only the station changes with
the recipe (cook_station.py). Lit as Crafting's workshop (craft_strip.back).

What moves: the roast on the spit, the hearth's fire, the lanterns, the garlic and herbs on the beam, the windmill and
clouds outside, dust in the light, a moth at night, and a mouse after crumbs (by the fire after dark)."""
import functools
import math
import random

import numpy as np
from PIL import Image, ImageDraw

from . import craft_strip as cs
from . import library
from .craft_strip import G, H, INK, TAU, W, WIN_Y0, WIN_Y1, box, mul

BRASS, WALNUT, COPPER = (216, 168, 64), (112, 68, 40), (182, 98, 54)
LOOKS = {  # as craft_strip's; paler walls, so less lamplight on them
    "night": ((.36, .36, .52), .5, .62, cs.LOOKS["night"][3]), "dawn": ((.66, .60, .62), .7, .36, cs.LOOKS["dawn"][3]),
    "day": ((.90, .87, .80), .62, .14, cs.LOOKS["day"][3]), "dusk": ((.62, .52, .54), .7, .46, cs.LOOKS["dusk"][3])}
WINDOWS = [40, 214, 372, 706, 836]
LAMPS = [140, 359, 424, 541, 690, 900]
HEARTH = 580
HANGERS = [(438, "garlic"), (450, "herb"), (672, "herb"), (682, "garlic"), (196, "ham"), (184, "herb"), (766, "ham"), (778, "herb")]


def plate(d, x, y, r, c):
    d.ellipse((x - r - 1, y - 2 * r - 1, x + r + 1, y + 1), fill=INK)
    d.ellipse((x - r, y - 2 * r, x + r, y), fill=(226, 220, 204))
    d.ellipse((x - r + 1, y - 2 * r + 1, x + r - 1, y - 1), outline=c)


def dresser(d, x0, x1, r):
    """A walnut dresser: plates and preserves on two shelves, drawers below."""
    box(d, x0, 21, x1, G + 1, WALNUT)
    d.rectangle((x0 + 3, 23, x1 - 3, 40), fill=(66, 40, 27))
    for y in (31, 41):
        x = x0 + 5
        while x < x1 - 8:
            k = r.randrange(4)
            if k == 0:
                plate(d, x + 3, y - 1, 3, r.choice([(88, 122, 176), (188, 84, 72)]))
                x += 10
            elif k == 3:
                box(d, x, y - 6, x + 5, y - 1, (212, 200, 172))
                d.line((x, y - 4, x + 5, y - 4), fill=(80, 108, 160))
                x += 9
            else:
                c = r.choice([(186, 56, 52), (222, 138, 48), (228, 184, 72), (110, 146, 66), (136, 70, 122)])
                box(d, x, y - 5, x + 3, y - 1, c, 1.4)
                d.rectangle((x - 1, y - 7, x + 4, y - 6), fill=r.choice([(206, 72, 66), (232, 222, 200), (76, 116, 170)]))
                x += 7
        d.rectangle((x0 + 2, y, x1 - 2, y + 1), fill=(158, 104, 62))
        d.line((x0 + 2, y + 2, x1 - 2, y + 2), fill=(44, 26, 18))
    for a in range(x0 + 4, x1 - 12, 17):
        d.rectangle((a, 45, a + 13, 49), outline=(74, 44, 28))
        d.line((a + 6, 47, a + 7, 47), fill=BRASS)


def pan(d, x, y, r):
    """A copper pan hung by its handle."""
    d.line((x, y, x, y + 5), fill=INK, width=3)
    d.line((x, y, x, y + 5), fill=(120, 74, 44))
    d.ellipse((x - r - 1, y + 4, x + r + 1, y + 6 + 2 * r), fill=INK)
    d.ellipse((x - r, y + 5, x + r, y + 5 + 2 * r), fill=COPPER)
    d.ellipse((x - r + 2, y + 7, x + r - 1, y + 4 + 2 * r), fill=mul(COPPER, .78))
    d.arc((x - r, y + 5, x + r, y + 5 + 2 * r), 180, 280, fill=(255, 196, 140))


def hearth(d, x):
    """The big stone hearth: a mantel with plates on it, a black mouth where the spit turns."""
    st = (150, 138, 126)
    box(d, x - 22, 8, x + 22, 26, st)
    box(d, x - 30, 28, x - 20, G + 1, st)
    box(d, x + 20, 28, x + 30, G + 1, st)
    r = random.Random(3)
    d.rectangle((x - 19, 28, x + 19, G + 1), fill=(30, 20, 18))
    for i in range(20):  # sooty bricks at the back
        a, b = x + r.randint(-18, 14), 30 + r.randint(0, 5) * 3
        d.line((a, b, a + 4, b), fill=(48, 32, 27))
    for y in range(20, G + 1, 5):
        for a in range(x - 30 + (y // 5 % 2) * 4, x + 30, 9):
            if y < 27 and abs(a - x) < 18 or y > 28 and (a < x - 21 or a > x + 20):
                d.line((a, y, a + 5, y), fill=(112, 102, 94))
                d.point((a + 1, y + 1), fill=(178, 166, 152))
    d.polygon([(x - 20, 28), (x - 11, 28), (x - 20, 35)], fill=st)
    d.polygon([(x + 20, 28), (x + 11, 28), (x + 20, 35)], fill=st)
    box(d, x - 33, 26, x + 33, 28, (142, 90, 52))
    plate(d, x - 24, 25, 2, (88, 122, 176))
    box(d, x + 21, 20, x + 25, 25, (188, 84, 72))
    for a in (x - 14, x + 14):  # the spit's forks
        d.line((a, 37, a, G), fill=(104, 104, 116))
    d.line((x - 11, G + 1, x + 11, G + 1), fill=(92, 60, 40), width=2)


def stores(d, x):
    """Flour sacks, a crate of vegetables, a cheese wheel on a barrel."""
    for a, h in ((x, 13), (x + 11, 10)):
        d.ellipse((a - 1, G - h - 1, a + 11, G + 3), fill=INK)
        d.ellipse((a, G - h, a + 10, G + 2), fill=(214, 192, 150))
        d.ellipse((a + 1, G - h + 1, a + 6, G - 3), fill=(232, 214, 176))
        d.line((a + 3, G - h, a + 7, G - h), fill=(150, 104, 66))
    box(d, x + 25, G - 8, x + 42, G + 2, (156, 104, 62))
    for i, c in enumerate([(226, 122, 44), (118, 164, 74), (196, 66, 54), (226, 122, 44), (150, 184, 90)]):
        d.ellipse((x + 25 + i * 3, G - 12 + i % 2, x + 29 + i * 3, G - 8 + i % 2), fill=c)
        d.point((x + 26 + i * 3, G - 11 + i % 2), fill=mul(c, 1.4))
    d.line((x + 25, G - 3, x + 42, G - 3), fill=(104, 66, 40))
    box(d, x + 48, G - 13, x + 61, G + 2, (134, 84, 48))
    for y in (G - 10, G - 1):
        d.line((x + 48, y, x + 61, y), fill=(110, 112, 122))
    box(d, x + 49, G - 19, x + 60, G - 15, (236, 188, 78), 1.3)


def bread(d, x0, x1):
    """A board of loaves."""
    for y in (30, 40):
        for i, a in enumerate(range(x0 + 2, x1 - 9, 12)):
            d.ellipse((a - 1, y - 7, a + 10, y + 2), fill=INK)
            d.ellipse((a, y - 6, a + 9, y + 1), fill=(206, 138, 66))
            d.line((a + 2, y - 5, a + 6, y - 5), fill=(244, 196, 116))
            d.point([(a + 3, y - 3), (a + 6, y - 3)], fill=(150, 90, 44))
        box(d, x0, y, x1, y + 1, (152, 98, 58))


@functools.lru_cache(None)
def room():
    r = random.Random(12)
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, G), fill=(188, 158, 114))  # warm plaster
    for _ in range(900):
        x, y = r.randrange(W), r.randrange(18, 40)
        d.line((x, y, x + r.randint(1, 4), y), fill=r.choice([(180, 149, 106), (197, 168, 124)]))
    for y in range(30, 43, 4):  # a glazed tile splashback behind the stations
        for x in range(424 + y // 4 % 2 * 4, 548, 8):
            c = mul((214, 196, 158), r.uniform(.94, 1.05)) if r.random() > .13 else (104, 142, 168)
            d.rectangle((x, y, x + 6, y + 2), fill=c)
            d.point((x, y), fill=mul(c, 1.14))
            d.line((x, y + 3, x + 7, y + 3), fill=(150, 124, 90))
    d.rectangle((0, 43, W, G - 1), fill=(104, 62, 38))  # wainscot
    d.line((0, 42, W, 42), fill=INK)
    d.line((0, 43, W, 43), fill=(158, 104, 62))
    for x in range(0, W, 9):
        d.line((x, 45, x, G - 1), fill=(78, 45, 29))
    px = im.load()
    for y in range(G, H):  # a chequered floor running back to the wall
        k = 1 + (y - G) * .016
        row = sum(y >= v for v in (53, 57, 62, 68))
        for x in range(W):
            u = (x - 480) / k / 13
            j = math.floor(u)
            c = (196, 166, 124) if (j + row) % 2 else (142, 82, 58)
            c = mul(c, .95 + .1 * (((j * 7 + row * 13) % 5) / 4))
            if y in (G, 53, 57, 62, 68) or (u - j) * k * 13 < 1:
                c = mul(c, .82)
            px[x, y] = c
    d.line((0, G, W, G), fill=(66, 38, 26))
    for w in WINDOWS:  # arched, stone round them, herbs on the sill
        d.rounded_rectangle((w - 4, 18, w + 43, 43), 9, fill=INK)
        d.rounded_rectangle((w - 3, 19, w + 42, 42), 8, fill=(164, 152, 138))
        d.arc((w - 3, 19, w + 13, 35), 180, 270, fill=(206, 194, 178))
        box(d, w - 5, 41, w + 44, 42, (182, 170, 154))
    dresser(d, 276, 350, r)
    d.line((503, 21, 537, 21), fill=INK, width=3)
    d.line((503, 21, 537, 21), fill=(150, 152, 162))
    for x, s in ((509, 3), (519, 4), (531, 5)):
        pan(d, x, 22, s)
    hearth(d, HEARTH)
    stores(d, 618)
    bread(d, 620, 664)
    dresser(d, 92, 172, r)
    stores(d, 268 - 62)
    bread(d, -4, 28)
    bread(d, 784, 828)
    stores(d, 772)
    dresser(d, 884, 952, r)
    d.rectangle((0, 17, W, 19), fill=INK)  # the beam everything hangs from
    d.rectangle((0, 0, W, 18), fill=(96, 58, 36))
    d.line((0, 18, W, 18), fill=(136, 86, 52))
    return im


@functools.lru_cache(None)
def glass_mask():
    a = Image.new("L", (W, H))
    d = ImageDraw.Draw(a)
    for w in WINDOWS:
        d.rounded_rectangle((w, WIN_Y0 - 1, w + 39, WIN_Y1), 7, fill=255)
        d.rectangle((w, 32, w + 39, WIN_Y1), fill=255)
    return np.asarray(a) > 0


def hanger(d, x, kind, t):
    s = round(1.3 * math.sin(TAU * (t + x * .13)))
    d.line((x, 19, x + s, 23), fill=INK)
    x += s
    if kind == "ham":
        d.ellipse((x - 5, 22, x + 5, 36), fill=INK)
        d.ellipse((x - 4, 23, x + 4, 35), fill=(164, 74, 52))
        d.ellipse((x - 3, 24, x + 1, 31), fill=(200, 108, 78))
        d.line((x - 3, 31, x + 3, 27), fill=(236, 214, 178))
    elif kind == "garlic":
        for i in range(4):
            a = x + (i % 2) * 3 - 2
            d.ellipse((a - 2, 21 + i * 4, a + 3, 26 + i * 4), fill=INK)
            d.ellipse((a - 1, 22 + i * 4, a + 2, 25 + i * 4), fill=(236, 226, 206))
    else:
        d.polygon([(x, 21), (x + 5, 34), (x, 37), (x - 5, 34)], fill=INK)
        d.polygon([(x, 23), (x + 4, 33), (x, 35), (x - 4, 33)], fill=(92, 134, 66))
        d.line((x, 25, x - 2, 33), fill=(136, 178, 92))
        d.line((x - 1, 24, x + 1, 24), fill=(206, 170, 110))


def moving(im, look, t):
    li = library.Light(cs.HOUR[look])
    v = cs.view(li, look, t)
    g = Image.fromarray((glass_mask() * 255).astype(np.uint8))
    for w in WINDOWS:
        im.paste(v, (w, WIN_Y0), g.crop((w, WIN_Y0, w + 40, WIN_Y1 + 1)))
        d = ImageDraw.Draw(im)
        for a in (w + 5, w + 30):
            box(d, a, 38, a + 4, 40, (186, 98, 62))
            d.ellipse((a - 1, 34, a + 5, 38), fill=(92, 144, 70))
            d.point((a + 1, 35), fill=(160, 204, 110))
    d = ImageDraw.Draw(im)
    for x, k in HANGERS:
        hanger(d, x, k, t)
    x, a = HEARTH, TAU * t  # the roast turns on the spit
    d.line((x - 17, 37, x + 18, 37), fill=(150, 150, 162))
    d.ellipse((x - 9, 32, x + 9, 42), fill=INK)
    d.ellipse((x - 8, 33, x + 8, 41), fill=(172, 92, 48))
    for j in range(3):
        y = 37 + 3.4 * math.cos(a + j * TAU / 3)
        if math.sin(a + j * TAU / 3) > 0:
            d.line((x - 5, y, x + 5, y), fill=(226, 150, 84))
    d.line((x + 18, 37, x + 18, 37 + 3 * math.cos(a)), fill=(190, 190, 200), width=2)
    for j in range(len(LAMPS)):
        lantern_x, y = cs.lamp_at(j, t, LAMPS)
        cs.lantern(d, LAMPS[j], lantern_x, y)


def mouse(im, look, t, f):
    """A mouse comes out from behind the dresser, nibbles a crumb in the window's light and goes back; after dark it sits by the fire."""
    c = mul((150, 134, 124), {"night": .8, "dawn": .85, "day": 1, "dusk": .85}[look])
    a = Image.new("RGBA", (22, 12))
    d = ImageDraw.Draw(a)
    home = look in ("night", "dusk")
    run = not home and not .4 <= t < .6
    b = f % 2 if run or not home and f % 4 == 0 else 0
    x, y = 7, 10 - b
    d.line((x - 7, y - 3 + 2 * b, x - 4, y - 1, x, y - 1), fill=mul((214, 150, 142), .9))
    d.ellipse((x - 1, y - 6, x + 9, y + 1), fill=INK)
    d.polygon([(x + 6, y - 5), (x + 13, y - 1), (x + 7, y + 1)], fill=INK)
    d.ellipse((x, y - 5, x + 8, y), fill=c)
    d.polygon([(x + 7, y - 4), (x + 11, y - 1), (x + 7, y)], fill=c)
    d.line((x + 2, y - 4, x + 5, y - 4), fill=mul(c, 1.25))
    d.rectangle((x + 4, y - 7, x + 7, y - 5), fill=INK)
    d.rectangle((x + 5, y - 6, x + 6, y - 5), fill=(226, 158, 152))
    d.point((x + 9, y - 3), fill=INK)
    d.point((x + 12, y - 1), fill=(226, 140, 140))
    if home:
        im.paste(a, (538, 45), a)
        return
    if t >= .6:
        a = a.transpose(Image.FLIP_LEFT_RIGHT)
    left = 330 + int(76 * min(1, t / .4, (1 - t) / .4))
    hid = max(0, 352 - left)  # the dresser's side
    if hid < a.width:
        a = a.crop((hid, 0, a.width, a.height))
        im.paste(a, (left + hid, 45), a)


KITCHEN = cs.Indoors(room, glass_mask, moving, mouse, WINDOWS, LAMPS, HEARTH, LOOKS)


def fx(ids):
    return cs.fx(ids, "kitchen", KITCHEN)
