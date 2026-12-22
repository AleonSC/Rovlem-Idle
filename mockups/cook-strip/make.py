"""Cooking's work scene as a living strip: one inn kitchen for every recipe, only the station changes with what's cooked.
Run from the repo's root: python3 mockups/cook-strip/make.py [quick]. Mockup only: nothing here is read by the game.
The room is lit by Crafting's own code (craft_strip.back) with the kitchen put in its place."""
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
from art import arms, craft_strip as cs, library  # noqa: E402
from artgen import hexc, shade  # noqa: E402

W, H, G, N, FPS, TAU, INK = cs.W, cs.H, cs.G, cs.N, cs.FPS, math.tau, cs.INK
box, mul = cs.box, cs.mul
SECS, OFF, STEPS, HANDS = 4.0, 17, 12, 12  # an action; rows cut off the top; a stroke's frames, at 12 a second
IRON, IRON2, BRASS = (46, 46, 54), (74, 74, 86), (216, 168, 64)
WALNUT, COPPER = (112, 68, 40), (182, 98, 54)

# ---------------------------------------------------------------- the kitchen

cs.WINDOWS = [40, 214, 372, 706, 836]
cs.LAMPS = [140, 359, 424, 541, 690, 900]
cs.KILN = 580
cs.LOOKS = {  # paler walls than the workshop's: less lamplight on them
    "night": ((.36, .36, .52), .5, .62, (208, 198, 210)), "dawn": ((.66, .60, .62), .7, .36, (246, 228, 220)),
    "day": ((.90, .87, .80), .62, .14, (255, 255, 255)), "dusk": ((.62, .52, .54), .7, .46, (238, 208, 192))}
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
    for w in cs.WINDOWS:  # arched, stone round them, herbs on the sill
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
    for w in cs.WINDOWS:
        d.rounded_rectangle((w, cs.WIN_Y0 - 1, w + 39, cs.WIN_Y1), 7, fill=255)
        d.rectangle((w, 32, w + 39, cs.WIN_Y1), fill=255)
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
    for w in cs.WINDOWS:
        im.paste(v, (w, cs.WIN_Y0), g.crop((w, cs.WIN_Y0, w + 40, cs.WIN_Y1 + 1)))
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
    for j in range(len(cs.LAMPS)):
        x, y = cs.lamp_at(j, t)
        d.line((cs.LAMPS[j], 19, x, y - 4), fill=INK)
        d.rectangle((x - 3, y - 4, x + 3, y - 3), fill=(52, 50, 54))
        d.rectangle((x - 3, y - 2, x + 3, y + 3), fill=(40, 34, 32))
        d.rectangle((x - 2, y - 2, x + 2, y + 3), fill=(255, 206, 118))
        d.rectangle((x - 3, y + 4, x + 3, y + 4), fill=(52, 50, 54))


def mouse(im, look, t, f):
    """A mouse makes a run for the hearth's crumbs; after dark it sits by the fire."""
    d = ImageDraw.Draw(im)
    c, y = mul((150, 134, 124), {"night": .8, "dawn": .85, "day": 1, "dusk": .85}[look]), 55
    if look in ("night", "dusk"):
        x, run = 545, False
    else:
        x, run = 360 + int(((t * 1.6) % 1.6) * 60) if t < .62 else 420, t < .62
    b = f % 2 if run else 0
    y -= b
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


cs.room, cs.glass_mask, cs.moving, cs.cat = room, glass_mask, moving, mouse


# ---------------------------------------------------------------- the dishes

# recipe: name, station, what goes in, what comes out
RECIPES = {
    "salmon": ("Salmon", "pan", "raw_salmon", "salmon"),
    "steak": ("Beef Steak", "pan", "raw_beef", "beef_steak"),
    "shrimp": ("Shrimp", "pan", "raw_shrimp", "shrimp"),
    "stew": ("Hearty Fish Stew", "pot", "sturgeon", "fish_stew"),
    "curry": ("Goat Curry", "pot", "raw_goat", "goat_curry"),
    "pie": ("Pumpkin Pie", "oven", None, "pumpkin_pie"),
    "bread": ("Starbread", "oven", None, "starbread"),
    "tea": ("Berry Tea", "tea", None, "berry_tea"),
    "tonic": ("Starbloom Tonic", "tea", None, "starbloom_tonic"),
    "beef": ("Butcher Cow", "block", "raw_beef", "raw_beef"),
    "chicken": ("Butcher Chicken", "block", "raw_chicken", "raw_chicken"),
}
BX, TOP, ST = 23, 37, 22


@functools.lru_cache(None)
def sprite(item):
    """An item's art without its painted shadow, steam and sparkles, cropped."""
    a = np.asarray(m.art("Items/" + item)).copy()
    a[a[..., 3] < 200] = 0
    on, best = {(x, y) for y, x in zip(*np.nonzero(a[..., 3]))}, set()
    while on:  # the biggest piece: sparkles float free of it
        todo, got = [on.pop()], set()
        while todo:
            x, y = q = todo.pop()
            got.add(q)
            for e in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if e in on:
                    on.remove(e)
                    todo.append(e)
        best = max(best, got, key=len)
    keep = np.zeros((32, 32), bool)
    for x, y in best:
        keep[y, x] = True
    if item.endswith(("_tea", "_brew", "_stew", "_curry", "_soup", "burnt_food", "potato")):
        for y in range(32):  # the wisps over a cup or bowl
            if keep[y].sum() > 9:
                break
            keep[y] = False
    a[~keep] = 0
    a = Image.fromarray(a, "RGBA")
    a = a.crop(a.getbbox())
    b = np.asarray(a).astype(int)
    n = len(b)
    dark = [b[y][b[y][:, 3] > 0][:, :3].sum(axis=1).mean() < 135 if (b[y][:, 3] > 0).any() else False for y in range(n)]
    while n > 2 and dark[n - 1] and dark[n - 2]:
        n -= 1
    return a.crop((0, 0, a.width, n))


def colour(item):
    """What a dish looks like overall: the middle of its brighter pixels, plate and bowl left out."""
    a = np.asarray(sprite(item)).astype(int)
    p = a[a[..., 3] > 0][:, :3]
    p = p[(p.sum(axis=1) > 150) & (p.max(axis=1) - p.min(axis=1) > 45)]
    return np.median(p, axis=0)


def broth(item):
    """The row of soup across the top of a bowl."""
    a = np.asarray(m.art("Items/" + item)).astype(int)[15, 6:26, :3]
    return tuple(int(v) for v in np.median(a, axis=0))


@functools.lru_cache(None)
def food(rid, s):
    """What's on the station after s of 5 parts of the action."""
    _, kind, src, out = RECIPES[rid]
    k = s / 4
    if kind == "pan":  # raw browns into cooked
        a = np.asarray(sprite(src)).astype(np.float64)
        b = np.asarray(sprite(out)).astype(np.float64)
        rgb = a[..., :3]
        if a.shape == b.shape:
            rgb = rgb + (b[..., :3] - rgb) * k
        else:
            lum = rgb.sum(axis=2, keepdims=True) / 330
            rgb = rgb + (np.clip(colour(out) * lum, 0, 255) - rgb) * k * .85
        return Image.fromarray(np.dstack([rgb, a[..., 3]]).astype(np.uint8), "RGBA")
    if kind == "oven":  # pale dough turns golden
        a = np.asarray(sprite(out)).astype(np.float64)
        lum = a[..., :3].sum(axis=2, keepdims=True) / 765
        dough = np.clip(np.array((255, 236, 200)) * (lum * .75 + .32), 0, 255)
        rgb = np.where(lum < .16, a[..., :3], dough + (a[..., :3] - dough) * k)
        return Image.fromarray(np.dstack([rgb, a[..., 3]]).astype(np.uint8), "RGBA")
    if kind == "tea":  # clear water takes the leaf's colour as it steeps
        a = np.asarray(sprite(out)).astype(np.float64)
        sat = (a[..., :3].max(axis=2) - a[..., :3].min(axis=2) > 48)[..., None]
        lum = a[..., :3].sum(axis=2, keepdims=True) / 765
        water = np.clip(np.array((196, 222, 232)) * (lum * .5 + .62), 0, 255)
        rgb = np.where(sat, water + (a[..., :3] - water) * k, a[..., :3])
        return Image.fromarray(np.dstack([rgb, a[..., 3]]).astype(np.uint8), "RGBA")
    a = sprite(src)  # the joint falls into cuts
    n = s + 1
    im = Image.new("RGBA", (a.width + s * 2, a.height))
    for i in range(n):
        x0, x1 = a.width * i // n, a.width * (i + 1) // n
        im.paste(a.crop((x0, 0, x1, a.height)), (x0 + i * 2, 0))
    return im


# ---------------------------------------------------------------- the stations: 48 px frames, feet at 45

def legs(d, c=(112, 72, 44)):
    box(d, 5, TOP, 41, TOP + 2, (158, 104, 62))
    for a in (8, 36):
        box(d, a, TOP + 4, a + 2, 45, c)
    d.line((12, 41, 34, 41), fill=INK, width=3)
    d.line((12, 41, 34, 41), fill=c)


def flames(d, x0, x1, y, f, h=4):
    for x in range(x0, x1 + 1):
        n = h * (.55 + .45 * math.sin(TAU * (f / STEPS * (1 + x % 2) + x * .37)))
        for j in range(int(n) + 1):
            d.point((x, y - j), fill=(255, 236, 150) if j < n * .35 else (255, 164, 60) if j < n * .7 else (226, 84, 40))


def steam(d, x, y, f, n=3, c=(244, 240, 232), up=13):
    for j in range(n):
        p = (f / STEPS + j / n) % 1
        a = int(170 * (1 - p))
        sx, sy = x + j * 4 - n * 2 + round(1.6 * math.sin(p * 6 + j)), y - p * up
        d.ellipse((sx, sy, sx + 1 + p * 2, sy + 1 + p * 2), fill=c + (a,))


@functools.lru_cache(None)
def station(rid, s, f):
    """The station with the food on it: part s, stroke frame f."""
    _, kind, src, out = RECIPES[rid]
    im = Image.new("RGBA", (48, 48))
    d = ImageDraw.Draw(im)
    d.ellipse((4, 42, 43, 47), fill=(0, 0, 0, 70))
    fd = food(rid, max(0, s)) if kind != "pot" else None
    if fd and s < 0:  # just taken off: empty for a moment
        fd = Image.new("RGBA", fd.size)
    s = max(0, s)
    if kind == "pan":  # a cast-iron range; the food is tossed once a stroke
        box(d, 6, TOP, 41, 44, IRON, 1.6)
        box(d, 5, TOP - 1, 42, TOP, IRON2, 1.4)
        d.line((6, TOP + 2, 41, TOP + 2), fill=BRASS)
        d.rectangle((11, TOP + 4, 26, 43), fill=(24, 16, 16))
        flames(d, 12, 25, 43, f, 3)
        for a in range(14, 26, 4):
            d.line((a, TOP + 4, a, 43), fill=IRON)
        box(d, 30, TOP + 4, 38, 43, IRON2)
        d.line((32, TOP + 5, 36, TOP + 5), fill=BRASS)
        flames(d, 13, 34, TOP - 2, f, 2)
        up = {4: 3, 5: 8, 6: 11, 7: 11, 8: 7, 9: 2}.get(f, 0)
        lift = {3: 1, 4: 2, 5: 1}.get(f, 0)
        a = fd.rotate({5: 12, 6: 25, 7: 335, 8: 348}.get(f, 0), Image.NEAREST, expand=True) if up else fd
        im.alpha_composite(a, (BX + 1 - a.width // 2, max(0, TOP - 4 - a.height - up - lift + 2)))
        steel = hexc(anim.AXE_METALS["iron"])[:3]
        d.polygon([(8, TOP - 7 - lift), (39, TOP - 7 - lift), (36, TOP - 2 - lift), (11, TOP - 2 - lift)], fill=INK)
        d.polygon([(10, TOP - 6 - lift), (37, TOP - 6 - lift), (35, TOP - 3 - lift), (12, TOP - 3 - lift)], fill=mul(steel, .62))
        d.line((9, TOP - 6 - lift, 38, TOP - 6 - lift), fill=mul(steel, 1.15))
        if f % 3 != 1:  # the fat spits
            r = random.Random(f)
            for _ in range(3):
                d.point((r.randint(12, 35), TOP - 9 - r.randint(0, 4)), fill=(255, 226, 140))
        steam(d, 24, 14, f, 3, up=11)
    elif kind == "pot":  # a cauldron over logs: what went in bobs, the broth takes its colour
        c0, c1 = np.array((150, 184, 196)), np.array(broth(out))
        br = tuple(int(v) for v in c0 + (c1 - c0) * (.25 + s / 4 * .75))
        for a, b in ((9, 14), (37, 32)):
            d.line((a, 45, b, 36), fill=INK, width=3)
            d.line((a, 45, b, 36), fill=IRON2)
        flames(d, 14, 32, 44, f, 6)
        d.line((13, 45, 33, 45), fill=(112, 70, 42), width=2)
        d.ellipse((6, 14, 40, 41), fill=INK)
        d.ellipse((7, 15, 39, 40), fill=IRON)
        d.ellipse((9, 18, 20, 34), fill=(66, 66, 78))
        d.arc((8, 16, 38, 39), 35, 110, fill=(190, 92, 50))  # firelight under its belly
        d.ellipse((6, 13, 40, 23), fill=INK)
        d.ellipse((7, 14, 39, 21), fill=IRON2)
        d.ellipse((9, 15, 37, 21), fill=mul(br, .7))
        d.ellipse((9, 16, 37, 21), fill=br)
        a0 = TAU * f / STEPS
        ing = sprite(src)
        px = np.asarray(ing).astype(int)
        px = px[(px[..., 3] > 0) & (px[..., :3].sum(axis=2) > 200)][:, :3]
        ing_c = tuple(int(v) for v in np.median(px, axis=0))
        for j, c in enumerate((ing_c, (238, 160, 64), ing_c, (112, 160, 76), (240, 226, 190))[:2 + s]):  # chunks carried round by the ladle
            a = a0 + j * TAU / 5
            x, y = 23 + 10 * math.cos(a), 18.5 + 1.7 * math.sin(a)
            d.rectangle((x - 1, y - 1, x + 1, y), fill=c)
            d.point((x - 1, y - 1), fill=mul(c, 1.3))
        for j in range(3):  # bubbles
            if (f + j * 4) % STEPS < 5:
                x = 14 + j * 8
                d.ellipse((x, 16, x + 2, 18), fill=mul(br, 1.35), outline=mul(br, .75))
        steam(d, 23, 12, f, 4, up=12)
    elif kind == "oven":  # a brick oven: it bakes on the peel in the glow
        br = (170, 92, 64)
        d.pieslice((5, 5, 43, 57), 180, 360, fill=INK)
        d.rectangle((5, 30, 43, 45), fill=INK)
        d.pieslice((6, 6, 42, 56), 180, 360, fill=br)
        d.rectangle((6, 31, 42, 44), fill=br)
        px = im.load()
        for y in range(7, 45):
            for x in range(6, 43):
                if px[x, y][:3] == br and (y % 4 == 0 or (x + y // 4 % 2 * 4) % 8 == 0):
                    px[x, y] = (128, 64, 48, 255)
                elif px[x, y][:3] == br and y % 4 == 1:
                    px[x, y] = (200, 120, 86, 255)
        fl = .5 + .5 * math.sin(TAU * f / STEPS * 2)
        d.pieslice((8, 12, 40, 54), 180, 360, fill=(214, 176, 138))
        d.rectangle((8, 33, 40, 38), fill=(214, 176, 138))
        d.pieslice((10, 14, 38, 52), 180, 360, fill=(74, 26, 16))
        d.rectangle((10, 33, 38, 37), fill=(74, 26, 16))
        d.pieslice((12, 17 + round(fl), 36, 52), 180, 360, fill=(138, 48, 22))
        d.rectangle((12, 34, 36, 37), fill=(138, 48, 22))
        d.pieslice((15, 21 - round(fl), 33, 50), 180, 360, fill=(206, 84, 32))
        d.rectangle((15, 35, 33, 37), fill=(206, 84, 32))
        flames(d, 11, 15, 36, f, 7)
        flames(d, 33, 37, 36, f + 3, 7)
        q = max(12, round(fd.width * .74))
        a = fd.resize((q, max(8, round(fd.height * .74))), Image.NEAREST)
        dx = PEEL[f]
        im.alpha_composite(a, (24 - a.width // 2 + dx, 36 - a.height))
        d.line((8, 36, 24 + dx + q // 2, 36), fill=(196, 146, 90))
        box(d, 5, 38, 43, 39, (152, 140, 128))
        d.rectangle((16, 42, 32, 45), fill=(30, 18, 16))
        flames(d, 17, 31, 45, f, 2)
        steam(d, 24, 10, f, 2, (120, 110, 106), 10)
    elif kind == "tea":  # a table set for tea: the kettle pours, the cup takes colour
        legs(d)
        d.rectangle((15, TOP - 1, 40, TOP), fill=(226, 218, 200))
        im.alpha_composite(fd, (BX + 6 - fd.width // 2, TOP - fd.height))
        top = TOP - fd.height
        if 4 <= f <= 9:  # water off the spout, a splash
            d.line((25, 13, 25, top + 4), fill=(120, 184, 220))
            d.line((26, 13, 26, top + 4), fill=(224, 242, 250))
            d.point([(22 + f % 3, top + 1), (29 - f % 2, top)], fill=(236, 248, 252))
        steam(d, 33, top + 1, f, 3, up=14)
    else:  # the butcher's block
        box(d, 7, TOP, 40, 43, (186, 130, 80), 1.25)
        for a in range(10, 40, 6):
            d.line((a, TOP + 2, a, 42), fill=(146, 96, 56))
        for y in (39, 42):
            d.line((7, y, 40, y), fill=(92, 94, 104))
        for a in (9, 36):
            box(d, a, 44, a + 2, 45, (112, 72, 44))
        j = 1 if f in (6, 7) else 0  # the block jumps
        im.alpha_composite(fd, (max(0, BX + 1 - fd.width // 2), TOP - fd.height - j))
        if f in (6, 7):
            for x, y in ((12, 20), (30, 19), (16, 15), (27, 14)):
                d.point((x + (f - 6) * (1 if x > 20 else -1), y - (f - 6)), fill=(255, 240, 200))
    return im


PEEL = [0, 0, 1, 1, 2, 2, 2, 2, 1, 1, 0, 0]

# near hand x, y, tool tip x, y, body dip: worker frame px (the station's x + 22)
STROKE = {
    "pan": [(0, 28, 32, 0, 0, 0), (2, 28, 33, 0, 0, 1), (4, 28, 29, 0, 0, 0), (6, 28, 31, 0, 0, 0)],
    "pot": [(0, 32, 9, 36, 18, 0), (3, 36, 10, 41, 19, 1), (6, 38, 8, 44, 18, 0), (9, 35, 7, 40, 16, 0)],
    "oven": [(0, 27, 34, 0, 0, 0), (4, 29, 34, 0, 0, 1), (7, 29, 34, 0, 0, 1), (10, 27, 34, 0, 0, 0)],
    "tea": [(0, 31, 13, 0, 0, 0), (3, 35, 9, 0, 0, 0), (9, 35, 9, 0, 0, 0), (11, 31, 13, 0, 0, 0)],
    "block": [(0, 32, 20, 38, 17, 0), (4, 30, 9, 33, 3, 0), (5, 31, 11, 36, 5, 0), (6, 35, 22, 42, 23, 1), (8, 35, 22, 42, 23, 1)],
}


@functools.lru_cache(None)
def cook(who, kind, f):
    hx, hy, tx, ty, bob = [round(v) for v in cs_lerp(STROKE[kind], f)]
    look = anim.LOOKS[who]
    skin, steel, wood = hexc(look["skin"]), hexc(anim.AXE_METALS["iron"]), hexc("#8a5a32")
    body = arms.nearer(anim.player_pose(0, bob, who, None, "chop", arm=False), 5)
    n = lambda p: (p[0] / 48.0, p[1] / 48.0)
    tilt = kind == "tea" and 4 <= f <= 9

    def hand(c, h, far=False):
        arms.arm(c, [(.36, .60 + bob / 48), n(h)], skin, far=far)
        return lambda: arms.hand(c, h[0] / 48, h[1] / 48, skin, far)

    def draw(c):
        far = {"pan": (35, 21), "pot": (29, 20), "oven": (23, 32), "tea": (31, 32), "block": (30, 31)}[kind]
        hand(c, far, True)()
        if kind == "pan":  # the far hand holds a fork ready
            c.line([n((35, 21)), n((40, 18))], steel, .03)
        body(c)
        grip = hand(c, (hx, hy))
        if kind == "pan":
            c.line([n((hx - 2, hy)), n((32, hy - 1))], wood, .055)
        elif kind == "pot":  # the ladle
            c.line([n((hx - 1, hy - 3)), n((tx, ty))], wood, .045)
            c.line([n((tx - 1, ty)), n((tx + 2, ty))], steel, .07)
        elif kind == "oven":
            c.line([n((15, hy)), n((37, hy))], wood, .045)
            c.line([n((31, hy + .4)), n((38, hy + .4))], steel, .05)
        elif kind == "block":
            c.line([n((hx - 1, hy + 1)), n((hx + 2, hy))], wood, .055)
            dx, dy = tx - hx, ty - hy
            q = math.hypot(dx, dy)
            dx, dy = dx / q, dy / q
            a, b = (hx + dx * 3, hy + dy * 3), (hx + dx * 12, hy + dy * 12)
            c.poly([n(a), n(b), n((b[0] - dy * 5, b[1] + dx * 5)), n((a[0] - dy * 5, a[1] + dx * 5))], steel)
            c.line([n((a[0] - dy * 5, a[1] + dx * 5)), n((b[0] - dy * 5, b[1] + dx * 5))], shade(steel, 1.4), .02)
        grip()
    im = anim.render48(draw)
    if kind == "tea":  # the kettle hangs from the hand and tips
        k = Image.new("RGBA", (22, 16))
        d = ImageDraw.Draw(k)
        d.arc((4, 0, 12, 8), 180, 360, fill=INK, width=2)
        d.line((11, 9, 16, 5), fill=INK, width=4)
        d.ellipse((2, 4, 14, 13), fill=INK)
        d.ellipse((3, 5, 13, 12), fill=COPPER)
        d.ellipse((4, 6, 8, 9), fill=(246, 172, 112))
        d.line((11, 8, 15, 5), fill=COPPER, width=2)
        d.line((5, 5, 11, 5), fill=mul(COPPER, .7))
        if tilt:
            k = k.rotate(-25, Image.NEAREST)
        im2 = Image.new("RGBA", (48, 48))
        im2.alpha_composite(k, (hx - 7, hy))
        im2.alpha_composite(im)
        im = im2
    return im


from art.craft_bench import lerp as cs_lerp  # noqa: E402


@functools.lru_cache(None)
def table(rid, n):
    """The serving table beside the station: a cloth, up to five dishes."""
    im = Image.new("RGBA", (24, 24))
    d = ImageDraw.Draw(im)
    a = sprite(RECIPES[rid][3])
    a = a.resize((max(4, a.width // 2), max(4, a.height // 2)), Image.NEAREST)
    d.ellipse((1, 20, 23, 23), fill=(0, 0, 0, 70))
    for x in (4, 18):
        box(d, x, 16, x + 1, 21, (112, 72, 44))
    box(d, 2, 12, 21, 16, (232, 224, 206), 1.1, .8)
    for x in range(3, 21, 3):
        d.point((x, 15), fill=(196, 72, 64))
        d.point((x + 1, 14), fill=(196, 72, 64))
    for i in range(n):
        x, y = ((0, 12), (12, 12), (6, 14), (2, 7), (10, 6))[i]
        im.alpha_composite(a, (max(0, min(24 - a.width, x + 6 - a.width // 2)), max(0, y - a.height + 1)))
    return im


# ---------------------------------------------------------------- the bar

def tint(im, look):
    if look == "day":
        return im
    a = np.asarray(im).astype(np.float64)
    a[..., :3] *= np.array(cs.LOOKS[look][3]) / 255
    return Image.fromarray(a.astype(np.uint8), "RGBA")


@functools.lru_cache(16)
def back(look, f):
    return cs.back(look, f)


def bar(w, rid, crew=1, look="day", t=5.0, S=1, burnt=False):
    """The bar at t seconds, laid out with WorkScene's numbers (as craft-strip/built.py)."""
    Hh, portrait, Z = 144, w < 700, 3
    ox = (W * Z - w) // 2
    im = back(look, int(t * FPS) % N).resize((W * Z, H * Z), 0).crop((ox, OFF * Z, ox + w, OFF * Z + Hh)).convert("RGBA")
    pad = 4 if portrait else 12
    ww = w - 2 * pad
    scales = [3] + [2] * (crew - 1)
    spare = ww - sum(70 * s for s in scales)
    fits = crew == 1 or spare >= 0
    gap = spare / (crew + 1) if fits else spare / (crew - 1)
    x = gap if fits else 0
    d = ImageDraw.Draw(im)
    name, kind, src, out = RECIPES[rid]
    for i, sc in enumerate(scales):
        X, floor = int(pad + x), Hh - (18 if i == 0 else 26)
        step = ww if crew == 1 else 70 * sc + gap - 32 * (sc - 2)
        at = t + i * 1.7 * SECS
        cuts, since = int(at / SECS), at % SECS
        p, k = since / SECS, int(at * HANDS) % STEPS

        def al(a, left, up=0):
            a = tint(a, look).resize((a.width * sc, a.height * sc), 0)
            y, l = floor - a.height - int(up * sc), X + int(left * sc)
            if l < w and l + a.width > 0 and y + a.height > 0:
                im.alpha_composite(a, (max(0, l), max(0, y)), (max(0, -l), max(0, -y)))
        fly = cuts and since < .5
        side = i == 0 or step >= 150
        n = cuts - 1 if fly or burnt else cuts
        if side:
            al(table(rid, 0 if n == 0 else (n - 1) % 5 + 1), 64)
        al(station(rid, -1 if cuts and since < (1.2 if burnt else .5) else min(4, int(p * 5)), k), ST)
        al(cook(m.WHO[i], kind, k), 0)
        if fly:  # the dish hops onto the table; a burnt one goes up in smoke
            q = since / .5
            a = sprite("burnt_food" if burnt else out)
            o = Image.new("RGBA", (48, 48))
            o.alpha_composite(a, (BX - a.width // 2, max(0, TOP - a.height - 4)))
            al(o, ST + (12 if burnt else 30) * q, 32 * q * (1 - q) + (10 if burnt else -2) * q)
        if burnt and since < 1.4:
            o = Image.new("RGBA", (48, 48))
            od, r = ImageDraw.Draw(o), random.Random(2)
            for j in range(16 if since > .3 else 6):
                q = since / 1.4 * r.uniform(.7, 1.1)
                sx, sy, sr = 30 + r.uniform(-9, 9) * (.5 + q), 24 - q * 24 + r.uniform(-6, 6), 2 + 3 * q
                g = r.randint(38, 74)
                od.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(g, g - 3, g - 4, int(225 * max(0, 1 - q))))
            al(o, ST)
        if i:
            pw = math.floor(min(72, step - 4))
            px, y = X + 32 * sc - pw // 2, floor - 4
            d.rectangle((px, y, px + pw - 1, y + 19), fill=(13, 11, 9), outline=(138, 106, 44))
            d.rectangle((px + 1, y + 1, px + 1 + int((pw - 3) * p), y + 18), fill=(110, 88, 45))
            ic = m.item(out, 16)
            im.paste(ic, (px + pw // 2 - 8, y + 2), ic)
        x += 70 * sc + gap
    im = im.resize((w * S, Hh * S), 0)
    if not portrait:
        d = ImageDraw.Draw(im)
        fo, tx = m.font(11 * S), name.upper()
        tw = d.textlength(tx, font=fo) + 34 * S
        x1 = (w - 54) * S
        d.rectangle((x1 - tw, 16 * S, x1, 40 * S), fill=(13, 11, 9), outline=(138, 106, 44), width=S)
        gx = x1 - tw + 13 * S
        d.polygon([(gx - 4 * S, 28 * S), (gx, 24 * S), (gx + 4 * S, 28 * S), (gx, 32 * S)], fill=(217, 173, 85))
        d.text((gx + 11 * S, 21 * S), tx, font=fo, fill=(243, 205, 117))
    return m.frame_card(im.convert("RGB"), S)


def today(w, S=1):
    im = Image.new("RGBA", (w, 144))
    bg = m.art("Anim/bg_cooking").resize((384, 144), 0)
    for x in range(0, w, 384):
        im.paste(bg, (x, 0))
    x = (w - 210) // 2
    im.alpha_composite(m.art("Anim/cook_shrimp_idle").crop((0, 0, 48, 48)).resize((144, 144), 0), (x + 66, -8))
    im.alpha_composite(m.art("Anim/player_cook_iron").crop((96, 0, 144, 48)).resize((144, 144), 0), (x, -8))
    return m.frame_card(im.convert("RGB").resize((w * S, 144 * S), 0), S)


def one(a):
    return (today if a[0] == "today" else bar)(*a[1])


def sheet(rows, path, S, cols=1):
    g = 10 * S
    w, h = max(r.width for r in rows), max(r.height for r in rows)
    n = (len(rows) + cols - 1) // cols
    o = Image.new("RGB", (cols * (w + g) + g, n * (h + g) + g), (18, 16, 14))
    for i, r in enumerate(rows):
        o.paste(r, (g + i % cols * (w + g), g + i // cols * (h + g)))
    o.save(os.path.join(OUT, path))


def gif_frame(f):
    t = 8 + f / 12
    ims = [bar(760, "salmon", 1, "day", t), bar(760, "stew", 3, "night", t), bar(760, "pie", 1, "dusk", t),
           bar(760, "tea", 2, "dawn", t), bar(760, "beef", 1, "day", t)]
    o = Image.new("RGB", (ims[0].width, sum(i.height + 8 for i in ims) - 8), (18, 16, 14))
    for j, i in enumerate(ims):
        o.paste(i, (0, j * (i.height + 8)))
    return o


def main(quick):
    S = 1 if quick else 2
    looks = ["day", "dusk", "dawn", "night", "day", "dusk", "night", "dawn", "night", "day", "dusk"]
    n = lambda *a: ("new", a)
    jobs = {
        "1-before-after.png": (1, [("today", (1250, S)), n(1250, "salmon", 1, "day", 14.1, S)]),
        "2-every-station.png": (1, [n(1250, r, 1, l, 14.0 + (i % 4) * .25, S) for i, (r, l) in enumerate(zip(RECIPES, looks))]),
        "3-full-crew.png": (1, [n(1250, r, 5, l, 14.6, S) for r, l in (("salmon", "day"), ("curry", "night"), ("bread", "dusk"), ("beef", "dawn"))]),
        "4-phone.png": (3, [n(374, r, c, l, 14.1, S) for r, c, l in (("salmon", 1, "day"), ("stew", 1, "night"), ("pie", 1, "dusk"), ("tea", 1, "dawn"), ("steak", 3, "night"), ("beef", 5, "day"))]),
        "5-a-dish.png": (4, [n(374, r, 1, "day", 12 + q, S) for r in ("salmon", "stew", "pie", "tea", "beef") for q in (.75, 2.0, 3.5, 4.3)]),
        "6-burnt.png": (3, [n(374, "steak", 1, "day", 12 + q, S, True) for q in (.12, .42, .85)]),
    }
    flat = [j for _, js in jobs.values() for j in js]
    with Pool(4) as p:
        res = iter(p.map(one, flat, 1))
        for name, (cols, js) in jobs.items():
            sheet([next(res) for _ in js], name, S, cols)
        if not quick:
            fr = p.map(gif_frame, range(48), 4)
            big = Image.new("RGB", (fr[0].width, fr[0].height * 2))
            big.paste(fr[0], (0, 0))
            big.paste(fr[24], (0, fr[0].height))
            pal = big.quantize(256, Image.MEDIANCUT, dither=0)
            q = [i.quantize(palette=pal, dither=0) for i in fr]
            q[0].save(os.path.join(OUT, "7-moving.gif"), save_all=True, append_images=q[1:], duration=80, loop=0, optimize=False)


if __name__ == "__main__":
    main("quick" in sys.argv)
