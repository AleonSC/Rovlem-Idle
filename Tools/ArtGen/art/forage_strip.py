"""Foraging in the strip over the list (WorkScene.cs strip mode; mockups/forage-strip): the farm strips' look, each plant in
its own living place at 2x, in the game's own time of day.

fx(): each place per look, "farmstrip_<plant>_living_<look>" (BackdropFx, cross-faded by LivingLooks): a still, a slow
loop of what a gust and the light through the crowns change, a fast one of what moves (hens, birds, flax, glowcaps) and
tiles of drifting motes or falling leaves. The sky behind is FarmStripSky.cs; deep woods and the starry glade veil it.
Trees, floor and light are wood_strip.py's. The plants you pick and the toss into the basket are forage_plants.py.
A new plant needs a row in PLANTS and its place in place() (CONTENT_RULES.md).
Only + - * / sqrt floor on numpy arrays, python's math for the rest, so the art check matches on any CPU."""
import math
import random
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import farm_chores as fc
from . import farm_strip as fs
from . import wood_strip as ws
from .chore_poses import shade

W, H, CX, TAU, COL, spread = ws.W, ws.H, ws.CX, math.tau, ws.COL, ws.spread
SLOW, FAST, FPS = ws.SLOW, ws.FAST, ws.FPS
OAKB, PALEB, DARKB = "4a3022 6e4a30 946844", "8c98a8 c4ccd8 eef2f8", "2c2026 463238 62484a"


def P(pid, leaf, bark, grass, shape, **k):
    """wood_strip.T's row, and: rows of far trees, the near trees' heights and gaps and where they may not stand (clear,
    from CX), dim (how dark it is under the crowns), beams (how much light falls through)."""
    d = dict(rows=2, near=(40, 47), gap=(40, 80), clear=(), dim=1.0, beams=1.0, sky=(1, 1, 1))
    d.update(ws.T(leaf, bark, grass, shape, **k))
    return pid, d


GREEN = "2c5c34 42803c 64a448 96c862"
PLANTS = dict([  # node id: its colours, trees and light (P)
    P("flax_patch", GREEN, OAKB, "68a03e", "round", flower="6c8cf0 9cb4ff f6f2e0", clear=((-60, 150),)),
    P("henhouse", "3c6c34 5c9440 88b850 b8d870", OAKB, "c0a050", "round", flower="f0dc98 e4c870 fff4d0", near=(30, 38),
      clear=((-250, -110), (0, 130))),
    P("berry_bush", "2c5838 447c40 68a04c 9cc464", OAKB, "5c943c", "oak", flower="d84458 f0e6c8 e87088", gap=(60, 110),
      clear=((40, 90),)),
    P("cotton_bush", "4c6c30 6c9038 94b04c c4d070", OAKB, "94a044", "round", flower="fffaf0 f0e8d8", rows=1, near=None),
    P("nesting_hedge", "2c5c3c 40803f 60a050 90c46c", OAKB, "62983e", "birch", flower="f6f2e6 e8dcf0", rows=1, near=None),
    P("marsh_herb_beds", "44603c 607c48 84985c a8b478", "443c34 645848 847460", "587c4c", "willow", mist=.4, near=(38, 44),
      gap=(70, 130), flower="a884d8 c8a8f0 8cc890", soil=(.72, .78, .8), sky=(.86, .93, .9), fly=(214, 244, 150)),
    P("mushroom_ring", "1c4030 2c5838 44743c 689850", DARKB, "3c6c38", "oak", mist=.3, near=None, dim=.8,
      flower="d8a060 e8d8b0", soil=(.75, .74, .76), sky=(.7, .85, .74), fly=(240, 240, 170), beams=0),
    P("flax_field", GREEN, OAKB, "5c9848", "round", flower="6c8cf0 9cb4ff c0d0ff", rows=1, near=None),
    P("sunfruit_bush", "4c6c2c 749438 a4b444 dcd468", OAKB, "a89c3c", "round", flower="ffc040 ffe890", near=(34, 42),
      gap=(70, 120), clear=((-90, -20), (50, 120)), sky=(1.2, 1.0, .92), fly=(255, 226, 120), beams=1.6),
    P("cliffside_nests", GREEN, OAKB, "70a454", "round", flower="f0a0c0 f8f0e0", rows=0, near=None, soil=(1, 1.05, 1.15), beams=.4),
    P("glowcap_hollow", "103038 1c4448 2c5c58 488078", "20282c 343c3c 50544c", "28504c", "oak", mist=.3, near=None, dim=.62,
      flower="58e8d8 98fff0", soil=(.55, .68, .8), sky=(.42, .58, .7), fly=(120, 255, 236), beams=0),
    P("silverbark_thicket", "5c7890 84a0b8 b0c8dc e0f0fc", PALEB, "6c8c94", "birch", mist=.5, near=(56, 68), gap=(14, 26), clear=((38, 74),),
      flower="e0f0ff ffffff", soil=(.76, .84, .98), sky=(.88, .94, 1.0), fall=[(224, 238, 250), (180, 204, 224)]),
    P("starbloom_glade", "182850 24406c 385c88 5c84ac", DARKB, "34508c", "conifer", mist=.2, near=(40, 54), gap=(26, 60),
      clear=((-70, 110),), dim=.72, flower="fff4c0 d8c8ff", soil=(.62, .62, .95), sky=(.5, .46, .8), fly=(255, 246, 200), beams=0),
    P("wild_hive", "4c6c2c 6c943c 98b84c ccdc78", OAKB, "7ca444", "oak", flower="ffd050 f0a0c8 fff4e0 b89cf0", near=(36, 44), gap=(110, 170),
      clear=((-130, -40), (34, 100)), rows=1, sky=(1.1, 1.02, .92), fly=(255, 226, 120), beams=1.3),
    P("thistle_patch", "4c6c3c 6c8c48 94ac5c c4cc80", OAKB, "94a04c", "round", flower="c07cdc e8c8f8 fffaf0", rows=1, near=None, beams=1.2),
    P("lotus_pond", "3c6448 5c8450 88a85c bccc80", "50402c 746040 98805a", "6c9854", "willow", mist=.3, near=(38, 44), gap=(90, 160),
      clear=((20, 100),), flower="f8b0c8 fff0f4 a8d090", sky=(1.06, .96, .98), fly=(255, 240, 220)),
    P("moth_cocoons", "34244c 5c3c70 8c5c94 c490c0", DARKB, "705c84", "oak", mist=.3, near=None, dim=.8, flower="e898cc ffd4ec",
      soil=(.9, .72, .98), sky=(.9, .64, .86), fly=(255, 214, 238), beams=.5),
    P("nightbloom_dell", "123c40 205c50 3c8468 7cc094", DARKB, "2c6c58", "round", mist=.35, near=(40, 48), gap=(60, 110), clear=((30, 110),), dim=.72,
      flower="d8e8ff ffffff", soil=(.5, .74, .78), sky=(.44, .66, .78), fly=(224, 255, 236), beams=0),
    P("rift_cocoons", "28204c 443878 7060b0 b0a0f0", DARKB, "4c4494", "conifer", mist=.25, near=None, rows=0, dim=.76, flower="70e8f0 c090ff",
      soil=(.56, .52, .98), sky=(.56, .5, .9), fly=(150, 244, 250), beams=0),
])
IDS = list(PLANTS)
FIBRES = ("thistle_patch", "lotus_pond", "moth_cocoons", "nightbloom_dell", "rift_cocoons")  # their places: forage_fibres.py
ws.KINDS.update(PLANTS)  # so wood_strip draws their trees, floors and falling leaves

def ball(d, x, y, rx, ry, pal, seed=0, tex=.12):
    """A leafy mound, lit from the upper left, in four tones."""
    n = random.Random(seed)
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


HONEY = ((150, 82, 22), (214, 138, 36), (250, 186, 58), (255, 226, 122))


def comb(d, x, y, w, h):
    """A slab of comb hanging from y: a round-bottomed tongue of wax, its cells full of honey."""
    for j in range(int(h)):
        q = w / 2 * (1 if j < h * .5 else math.sqrt(max(0, 1 - ((j - h * .5) / (h * .55)) ** 2)))
        for i in range(int(x - q), int(x + q) + 1):
            cell = (i + (j // 2 % 2)) % 3 and j % 2 == 0
            d.point((i, y + j), fill=HONEY[3 if cell and i < x else 2 if cell else 1 if i < x + q * .6 else 0])


def bees(d, x, y, t, n, rx, ry, seed=1):
    """A swarm going round (x, y), each in loops of its own."""
    r = random.Random(seed)
    for i in range(n):
        a, k, w = r.random(), r.uniform(.35, 1), r.choice((1, 2, -1, -2))
        X = x + rx * k * math.sin(TAU * (t * w + a)) + 2 * math.sin(TAU * (t * 5 + a))
        Y = y + ry * k * math.sin(TAU * (t * w * 2 + a * 3)) + math.sin(TAU * (t * 7 + a))
        d.point((X, Y), fill=(255, 208, 62)); d.point((X + 1, Y), fill=(52, 34, 22))
        if (int(t * 40) + i) % 2:
            d.point((X, Y - 1), fill=(236, 244, 255))


def hollow(d, e, x, b, h, w, seed=0):
    """An ancient trunk broken off at the top, the bees' hall in its side."""
    r, bark = random.Random(seed), ((58, 38, 28), (98, 68, 46), (138, 100, 66), (180, 138, 92))
    for i in range(h + 1):
        k = i / h
        hw = w / 2 * (1 + .55 * max(0, .16 - k) / .16) * (1 - .12 * k)
        for j in range(int(x - hw), int(x + hw) + 1):
            u = (j - x + hw) / (2 * hw)
            if k > .9 and math.sin(j * 1.9 + seed) * .06 + .95 < k:  # its broken top
                continue
            v = 3.1 - 2.9 * u + .9 * math.sin(j * 1.7 + math.sin(i * .16 + j) * 1.4) + r.uniform(-.3, .3)
            d.point((j, b - i), fill=bark[max(0, min(3, int(v)))])
    for q, y in ((-1, b - h * .62), (1, b - h * .74)):  # stubs of boughs, a spray of leaves on each
        d.line((x + q * w * .4, y, x + q * w * .95, y - 6), fill=bark[1], width=3)
        ball(d, x + q * w * 1.05, y - 9, 8, 6, PLANTS["wild_hive"]["leaf"], seed + q)
    y = b - h * .46
    e.ellipse((x - w * .30, y - h * .20, x + w * .30, y + h * .22), fill=(44, 22, 12))
    for i, (q, z, a, f) in enumerate(((-.17, 0, .19, .30), (.17, .01, .19, .27), (0, -.02, .22, .36))):
        comb(e, x + q * w, y - h * (.17 - z), w * a, h * f)


# ---------------------------------------------------------------- each plant's own place (d: lit; e: gives its own light)

def place(pid, d, e, t):
    r = random.Random(pid)
    th = PLANTS[pid]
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
            fc.hay(d, x, 51)
            fc.hay(d, x + 16, 51)
            fc.hay(d, x + 8, 42)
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
            top = 25 + round(1.6 * math.sin(x / 17) + 1.4 * math.sin(x / 7 + 1))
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
            x, y = r.randrange(W) + 30 * math.sin(TAU * t + i * 2), r.randint(9, 22) + 3 * math.sin(TAU * t + i)
            bird(d, x, y, t + i * .2, (92, 76, 88))
        for i in range(16):
            k = (t + r.random()) % 1
            x, y = r.randrange(W) + 6 * math.sin(k * TAU * 2), 16 + k * 40
            d.line((x, y, x + 2, y + (1 if math.sin(k * TAU * 2) > 0 else 0)), fill=(252, 250, 244))
    elif pid == "marsh_herb_beds":
        for x in spread(CX - 260, CX - 20, CX + 150):
            ws.pond(d, x, x + 120, t, (84, 116, 112), (150, 182, 168))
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
            x, y = r.randrange(W) + 26 * math.sin(TAU * t + i * 2), r.randint(6, 34) + 4 * math.sin(TAU * t + i)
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
    elif pid == "wild_hive":
        for y in range(38, 47):  # the river past the meadow
            d.line((0, y, W, y), fill=(96 - (y - 38) * 4, 164 - (y - 38) * 4, 184 - (y - 38) * 3))
        d.line((0, 38, W, 38), fill=(72, 104, 62))
        for i in range(130):
            x, y, q = r.randrange(W), r.randint(39, 46), math.sin(TAU * (t + r.random()))
            if q > .2:
                d.line((x, y, x + 1 + int(q * 4), y), fill=(222, 238, 226))
        for x in range(W):
            d.line((x, 46 + int(1.4 * math.sin(x / 13) + math.sin(x / 5)), x, 53), fill=(112, 150, 66))
        for x in spread(CX - 86, CX + 66, CX + 262):
            hollow(d, e, x, 53, 46, 24, x)
        for x in range(1, W, 3):  # wildflowers for them to work
            hh, s = r.randint(3, 10), round(math.sin(TAU * t + x * .05) * .7)
            d.line((x, 54, x + s, 54 - hh), fill=(86, 134, 58) if x % 2 else (118, 162, 72))
            c = ((255, 208, 80), (240, 150, 200), (255, 246, 228), (176, 150, 240), (244, 110, 92))[r.randrange(5)]
            d.line((x - 1 + s, 53 - hh, x + 1 + s, 53 - hh), fill=c)
            d.point((x + s, 52 - hh), fill=shade(c, 1.15))
            d.point((x + s, 53 - hh), fill=(255, 232, 130) if x % 5 else shade(c, .7))
    elif pid in FIBRES:
        from .forage_fibres import PLACES  # it draws with this file's leaves
        PLACES[pid](d, e, t, r, th)
    else:  # starbloom glade
        for x in spread(CX - 56, CX + 300):  # a tarn holding the stars
            ws.pond(d, x, x + 150, t, (40, 56, 128), (84, 104, 188), False)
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
            fc.paste(im, "Farm/chicken_%s_%s" % ("lr"[i % 2], "peck" if peck else "stand"), x, 47)
    if pid == "wild_hive":
        for i, x in enumerate(spread(CX - 86, CX + 66, CX + 262)):
            bees(d, x, 31, t, 15, 27, 13, i)
        bees(d, CX, 43, t, 14, 120, 5, 9)
    if pid in ("moth_cocoons", "rift_cocoons"):
        from .forage_fibres import moth
        for i, x in enumerate(spread(CX - 70, CX - 20, CX + 46, CX + 118, CX - 140, CX + 230)):
            moth(d, x + 14 * math.sin(TAU * t + i), 32 + i * 5 % 14 + 4 * math.sin(TAU * t * 2 + i), t, (255, 240, 230) if pid == "moth_cocoons" else (150, 190, 255), 3 + i % 2)
    if pid == "thistle_patch":  # down on the wind
        r = random.Random(4)
        for i in range(60):
            q = (t + r.random()) % 1
            x, y = (r.randrange(W) + q * 90) % W, r.randint(8, 48) - 8 * math.sin(q * math.pi)
            if .05 < q < .95:
                d.point((x, y), fill=(255, 255, 255)); d.point((x, y + 1), fill=(214, 204, 214))
    if pid in ("flax_patch", "berry_bush", "cotton_bush", "flax_field", "sunfruit_bush", "cliffside_nests", "wild_hive", "thistle_patch", "lotus_pond"):
        r = random.Random(pid + "b")
        for i in range(14):
            x, y = r.randrange(W) + 9 * math.sin(TAU * t + i), r.randint(30, 50) + 5 * math.sin(TAU * t * 2 + i)
            butterfly(d, x, y, t, r.choice(((255, 236, 130), (250, 250, 255), (255, 160, 90), (190, 170, 255))))


@lru_cache(None)
def layers(pid):
    """(far woods, near trees), unlit; the near ones sway."""
    t = PLANTS[pid]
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
            im, half = ws.tree(pid, r.randint(h0, h1), r.randint(0, 5), 1 + row)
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
            im, half = ws.tree(pid, r.randint(*t["near"]), r.randint(0, 7), r.randint(3, 5))
            y = 50 - im.height
            near.alpha_composite(im.crop((0, max(0, -y), im.width, im.height)), (max(0, x - half), max(0, y)))
        x += r.randint(*t["gap"])
    a = np.asarray(near).astype(float)
    a[..., :3] += (np.array(ridge) * .9 - a[..., :3]) * .15
    return far, Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")


ROOFED = ("mushroom_ring", "glowcap_hollow", "moth_cocoons")  # deep under the crowns: no sky, only what leaks through


@lru_cache(None)
def crowns(pid):
    """The leaf roof along the top of the bar, ragged underneath."""
    im = Image.new("RGBA", (W, H))
    d, r, pal = ImageDraw.Draw(im), random.Random(pid), PLANTS[pid]["leaf"]
    for row, (y, k) in enumerate(((13, .55), (7, .72), (1, .9))):
        for x in range(-8, W + 8, 13):
            ball(d, x + r.randint(-4, 4), y + r.randint(-4, 3), r.randint(9, 14), r.randint(6, 9), [shade(c, k) for c in pal], r.randint(0, 99))
    d.rectangle((0, 0, W, 2), fill=shade(pal[0], .6))
    return im


# ---------------------------------------------------------------- the light

VEIL = {"mushroom_ring": ((34, 56, 44), 190), "glowcap_hollow": ((16, 34, 48), 215), "starbloom_glade": ((26, 26, 78), 222),
        "moth_cocoons": ((150, 74, 124), 190), "nightbloom_dell": ((18, 52, 84), 222), "rift_cocoons": ((44, 28, 104), 232)}  # over the sky
STARRY = {"starbloom_glade": True, "nightbloom_dell": True, "rift_cocoons": False}  # always night there; does the moon show?
LAMPLIT = ("flax_patch", "henhouse", "flax_field")  # their own light is windows: out by day


@lru_cache(None)
def _things(pid, i):
    """What stands and moves in the place at step i of FAST: (behind and on the grass, what gives its own light, animals)."""
    thing, glow, live = (Image.new("RGBA", (W, H)) for _ in range(3))
    place(pid, ImageDraw.Draw(thing), ImageDraw.Draw(glow), i / FAST)
    alive(pid, live, i / FAST)
    halo = None
    if glow.getbbox():
        halo = np.asarray(glow.convert("RGBa").filter(ImageFilter.GaussianBlur(3.2))).astype(np.float64)[..., :3]
    return thing, np.asarray(glow), live, halo


def _stars(out, bare, t, moon):
    """The glade's own sky, over the veil: always starry, a moon, a star falling."""
    r = random.Random(3)
    im = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(im)
    for _ in range(170):
        x, y = r.randrange(W), int(30 * r.random() ** 1.5)
        ph, c = r.random(), r.choice(((255, 255, 255), (200, 210, 255), (255, 240, 200)))
        if math.sin(TAU * (t + ph)) > -.6:
            d.point((x, y), fill=c)
    if moon:
        d.ellipse((CX + 35, 5, CX + 45, 15), fill=(226, 232, 246))
    if t < .22:
        x, y = CX - 40 + t * 420, 3 + t * 70
        for i in range(12):
            d.point((x - i, y - i * .17), fill=shade((255, 255, 255), 1 - i / 14))
    a = np.asarray(im)
    k = bare & (a[..., 3] > 0)
    out[k] = a[k]


def _lit(pid, look, slow, i):
    """The place under the sky (RGBA, the sky see-through) at step slow of the gust and step i of what moves."""
    th, g = PLANTS[pid], slow / SLOW
    _, amb, (sx, sc, strength), lamps = fs.LOOKS[look]
    amb, sc = np.array(amb), np.array(sc)
    far, near = layers(pid)
    thing, glow, live, halo = _things(pid, i)
    land = far.copy()
    wave = COL(lambda x: .75 * math.sin(TAU * g - x / 46))
    sway = np.floor(wave * np.clip((44 - fs.YY) / 24, 0, 1) + .5).astype(int)
    land.alpha_composite(Image.fromarray(np.asarray(near)[fs.YY.astype(int), np.clip(fs.XX.astype(int) + sway, 0, W - 1)], "RGBA"))
    if pid in ROOFED:
        land.alpha_composite(crowns(pid))
    land.alpha_composite(thing)
    land.alpha_composite(ws.floor(pid))
    land.alpha_composite(thing.crop((0, 46, W, 55)), (0, 46))  # what stands on the near grass goes over it
    land.alpha_composite(live)
    px = np.asarray(land).astype(np.float64)
    dim = th["dim"] if look != "night" else (1 + th["dim"]) / 2
    pool = np.clip(1 - fs._dist(sx, 26, 1.6) / 420, 0, 1)[..., None]
    col = px[..., :3] * (amb + sc * strength * pool) * dim
    beam = sum(b * (.5 + .5 * math.sin(TAU * (g + n * .37))) for n, b in enumerate(ws.BEAMS))
    col = col + sc * 255 * ws.BEAM[look] * th["beams"] * beam[..., None]
    if pid == "mushroom_ring":  # shafts falling on the rings
        for x in spread(CX + 62, CX - 116, CX + 212, CX - 262):
            q = np.clip(1.15 - np.abs(fs.XX - x + (52 - fs.YY) * .22) / (9 + fs.YY * .33), 0, 1) * (.8 + .2 * math.sin(TAU * g + x))
            col = col + np.array((210, 226, 140)) * (.42 if look != "night" else .24) * (q * np.clip((60 - fs.YY) / 12, 0, 1))[..., None]
    mist = th["mist"] + (.14 if look == "dawn" else 0)
    if mist:
        k = np.clip(1 - np.abs(fs.YY - 42) / 11, 0, 1) * mist * COL(lambda x: .7 + .3 * math.sin(TAU * g + x / 70) * math.sin(x / 31))
        col = col + (np.array((214, 226, 226)) * amb * np.array(th["sky"]) - col) * k[..., None]
    bare = (px[..., 3] == 0) & (glow[..., 3] == 0)
    out = fs._dither(col).astype(np.float64)
    if halo is not None:  # lamps, glowcaps and stars keep their own light and spill it
        lamp = pid in LAMPLIT
        s = .25 + .75 * lamps if lamp else 1.0
        out = out + np.floor(halo * (.9 * lamps if lamp else 1.1) / 8) * 8
        k = glow[..., 3:] / 255
        out = out * (1 - k) + (glow[..., :3] * s + np.array((96, 84, 80)) * (1 - s)) * k
    out = np.dstack([np.clip(out, 0, 255), np.full((H, W), 255)]).astype(np.uint8)
    out[bare] = 0
    if pid in VEIL:
        c, a = VEIL[pid]
        out[bare] = tuple(int(v * (.55 + .45 * k)) for v, k in zip(c, amb)) + (a,)
    if pid in STARRY:
        _stars(out, bare, i / FAST, STARRY[pid])
    return out


def fx(ids):
    """Spec name -> its BackdropFx loops, as farm_strip.fx(), for these ids (backdrops.py draws one per job)."""
    from .farm_chores import _boxes
    out = {}
    pic = lambda a: Image.fromarray(a, "RGBA")
    for pid in ids:
        th = PLANTS[pid]
        for look in fs.LOOKS:
            name = "farmstrip_%s_%s" % (pid, look)
            slow = np.stack([_lit(pid, look, k, 0) for k in range(SLOW)])
            fast = np.stack([_lit(pid, look, i * SLOW // FAST, i) for i in range(FAST)])
            moving = (fast != slow[[i * SLOW // FAST for i in range(FAST)]]).any(axis=(0, 3))
            slow[:, moving] = 0  # each pixel is drawn by one loop: what moves by the fast one, ...
            fast[:, ~moving] = 0
            still = slow[0].copy()
            swaying = (slow != still).any(axis=(0, 3))  # ... what the gust changes by the slow one, the rest by the still
            still[swaying] = 0
            slow[:, ~swaying] = 0
            loops = [(name, 0, 0, FPS, [pic(still)])]
            if swaying.any():
                ys = np.flatnonzero(swaying.any(axis=1))
                y0, y1 = int(ys[0]), int(ys[-1]) + 1
                loops.append((name + "_gust", 0, y0, 2, [pic(g[y0:y1].copy()) for g in slow]))
            for i, (x0, y0, x1, y1) in enumerate(_boxes(moving) if moving.any() else []):
                loops.append(("%s_%d" % (name, i), x0, y0, FPS, [pic(f[y0:y1, x0:x1].copy()) for f in fast]))
            if th["fly"]:
                frames = ws.motes(pid, look, th["fly"])
                loops += [(name + "_motes", x, 10, FPS, frames) for x in range(0, W, ws.MOTE_W)]
            if th["fall"]:
                frames = ws._leaves(pid, look)
                loops += [(name + "_leaves", x, 4, 12, frames) for x in range(0, W, ws.LEAF_W)]
            out["farmstrip_%s_living_%s" % (pid, look)] = {"scene_w": W, "scene_h": H, "loops": loops}
        _things.cache_clear()
    return out
