"""Divination in the strip over the list (WorkScene.cs strip mode; mockups/divination): five living places at 2x, one per group of
wisps and one for the omens, in quest_strip.py's kit and light.

fx(places): each as "farmstrip_<place>_living_<look>". The grove and the barrows stand under the game's own sky and hours; the
vents, the rift and the hill of omens draw their own sky and are one picture at any hour (FarmStripSky.Nights has the light on
who stands there). The diviner, the wisps and the bowl are divine_poses.py. A new group needs a function here, a row in PLACES,
its living backdrop (divine_backdrops.py) and its land in WorkScene.WispLand.
Only + - * / sqrt floor on numpy arrays (sines from fish_strip.py's table), python's math for the rest."""
import math
import random
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw

from . import farm_strip as fs
from . import quest_strip as qs
from . import thief_strip as ts
from . import wood_strip as ws
from .chore_poses import shade
from .fish_strip import sn

W, H, G, CX, TAU = qs.W, qs.H, qs.G, qs.CX, math.tau
YY, XX = qs.YY, qs.XX
sin, spread = qs.sin, qs.spread
GREEN, FIRE, SHADE, TEAL = (.42, 1.0, .5), (1.0, .46, .16), (.66, .5, 1.0), (.36, .94, .9)
ws.KINDS["div_grove"] = ws.T("1c4430 2c6a3c 4c9450 88c870", ws.OAKB, "5a9a48", "oak")


def blob(d, x, y, r, c, k=1.0):
    d.ellipse((x - r, y - r * k, x + r, y + r * k), fill=c)


def turf(d, r, y0, cs, n=1500, tall=3):
    """Grass from row y0 down: a tufted edge, then blades."""
    d.rectangle((0, y0, W, H), fill=cs[0])
    for x in range(W):
        h = (x * 7 + x * x // 5) % 4
        d.line((x, y0 - h * tall / 3, x, y0 + 1), fill=cs[1 + (x * 5 % 7 < 3)])
    for _ in range(n):
        x, y = r.randrange(W), r.randrange(y0 + 1, H)
        d.line((x, y, x, y - r.randint(1, 3)), fill=shade(r.choice(cs), r.uniform(.84, 1.12) * (1 - (y - y0) / 70)))


# ---------------------------------------------------------------- the living grove

@lru_cache(None)
def _far_grove():
    im = Image.new("RGBA", (W, H))
    d, r = ImageDraw.Draw(im), random.Random(3)
    for c, k, n in (((88, 134, 122), 1.0, 30), ((58, 104, 88), .8, 24)):  # trees behind trees, paler the further
        for i in range(n):
            x = i * W / n + r.randint(-9, 9)
            w = r.randint(2, 4)
            d.rectangle((x, 20, x + w, G), fill=shade(c, .82))
            for _ in range(7):
                blob(d, x + r.randint(-14, 14), r.randint(9, 27) - 4 * k, r.randint(6, 11), shade(c, r.uniform(.94, 1.12)), .7)
    return im


@lru_cache(None)
def _boughs():
    """Leaves overhead, in sprays lit from the upper left like the crowns of wood_strip.py's trees; each a loose ball of small leaves."""
    im = Image.new("RGBA", (W, H))
    d, r = ImageDraw.Draw(im), random.Random(12)
    low = [15 + 4 * math.sin(x / 37) + 3 * math.sin(x / 13 + 1) for x in range(W)]
    for x in range(W):
        d.line((x, 0, x, low[x] - 3), fill=(30, 72, 50))
    sprays = [(r.randrange(W), q) for q in (1.0, .72, .42, .1) for _ in range(74)]
    for x, q in sprays:  # the lowest first: those above hang over them
        y, R = low[x] * q - 1, r.uniform(6, 9.5)
        k = 1.12 - .3 * q
        for _ in range(46):
            a, z = r.uniform(0, TAU), R * math.sqrt(r.random())
            X, Y = x + z * math.cos(a), y + z * .55 * math.sin(a)
            u = (X - x) * .45 + (Y - y) * 1.5
            c = (34, 78, 52) if u > R * .42 else (48, 104, 58) if u > -R * .1 else (76, 142, 66) if u > -R * .55 else (122, 186, 84)
            d.line((X, Y, X + r.randint(1, 2), Y + r.randint(0, 1)), fill=shade(c, k))
    return im


def heartwood(s, x, b, w, seed, eye):
    """A great living trunk, roots spread, light running up its veins; eye: a hollow that breathes light."""
    d, t, r = s.d, s.t, random.Random(seed)
    for y in range(8, b + 1):
        k = max(0, (y - b + 13) / 13)
        half = w * (.5 + .12 * math.sin(y / 9 + seed)) + 13 * k * k * k
        for q in range(int(-half), int(half) + 1):
            u = q / half
            c = shade((112, 78, 56), 1.2 - .62 * (u * .5 + .5) + (.12 if (q * 3 + y // 5) % 7 == 0 else 0) - (.16 if (q * 5 + y // 7) % 6 == 0 else 0))
            if u < -.15 and (q // 3 * 37 + y // 3 * 101 + (q // 3) * (y // 3) * 13) % 97 < -78 * u or y > b - 5 and (q * 7 + y * 5) % 11 < 3:  # moss, in patches
                c = shade((74, 126, 62), 1.12 - .34 * (u * .5 + .5) + .12 * ((q * 3 + y * 5) % 7 < 2))
            d.point((x + q, y), fill=c)
    for side in (-1, 1):  # roots
        for n in (1, 2):
            p = [(x + side * (w * .4 + 6 * n * j / 3 + j * 4), b - 6 / (1 + j) + n) for j in range(5)]
            d.line(p, fill=(104, 72, 50), width=3)
            d.line([(a, y - 1) for a, y in p], fill=(150, 112, 74))
    for n in range(3):  # sap light climbing
        X = x - w * .3 + n * w * .3
        for j in range(18):
            y = b - 2 - j * 2
            q = (j / 18 - t - n * .33) % 1
            if q > .55:
                s.glow.append(("p", (X + 2.4 * math.sin(j * .7 + n * 2 + seed), y), (190, 255, 170) if q > .85 else (92, 214, 120), True))
    if eye:
        k = .8 + .2 * sin(t)
        d.ellipse((x - 6, b - 26, x + 6, b - 9), fill=(58, 36, 30))
        s.glow += [("e", (x - 4, b - 24, x + 4, b - 11), shade((62, 176, 96), k), True), ("e", (x - 2, b - 21, x + 2, b - 13), shade((190, 255, 170), k), True)]
        s.lamp(x, b - 17, 40, GREEN, .8 * k, False, True)


def fern(d, x, b, z, c, sway):
    for a in (-1.15, -.75, -.3, .2, .65, 1.1):
        n = int(9 * z)
        for j in range(n):
            q = j / n
            X, Y = x + math.sin(a) * j * 1.15 + sway * q, b - math.cos(a) * j * 1.2 + q * q * 5 * abs(a)
            w = (1 - q) * 2.4
            d.line((X - w, Y + w * .5, X + w, Y + w * .5), fill=shade(c, .84 + .4 * q))


def grove(s, r):
    t, d = s.t, s.d
    s.im.alpha_composite(_far_grove())
    for i, x in enumerate(spread(CX - 208, CX - 52, CX + 74, CX + 236)):
        tr, mid = ws.tree("div_grove", 44 + i * 5 % 8, 3 + i % 4, 5)
        s.im.alpha_composite(tr, (int(x - mid), 52 - tr.height)) if 0 <= x - mid < W - tr.width else None
    for i, x in enumerate(range(5, W, 26)):
        fern(d, x + i * 7 % 11, 52, .8 + (i * 5 % 4) * .12, ((58, 118, 66), (74, 138, 62), (48, 104, 74))[i % 3], .8 * sin(t + i * .17))
    for x in spread(CX - 134):
        heartwood(s, x, 53, 26, 1, True)
    for x in spread(CX + 146):
        heartwood(s, x, 52, 20, 5, False)
    turf(d, r, 52, ((58, 112, 54), (88, 150, 66), (120, 184, 78), (44, 92, 52)))
    for x in spread(CX - 10):  # the dew spring
        d.ellipse((x - 44, 52, x + 44, 60), fill=(70, 96, 74))
        d.ellipse((x - 41, 53, x + 41, 59), fill=(52, 128, 128))
        d.ellipse((x - 34, 54, x + 30, 57), fill=(96, 184, 170))
        for i in range(8):
            q = (t + i / 8) % 1
            X, w = x - 30 + i * 23 % 61, 1 + 4 * q
            if q < .7:
                s.glow.append(("l", (X - w, 55 + i % 3, X + w, 55 + i % 3), (200, 255, 226) if q < .3 else (130, 214, 190), True))
    for i, x in enumerate(spread(CX - 178, CX - 96, CX - 70, CX + 60, CX + 108, CX + 184, CX + 216, CX - 232)):  # glowcaps
        y, z = 53 + i * 5 % 4, 1 + i % 2
        d.line((x, y - 3 - z, x, y), fill=(216, 232, 200))
        k = .84 + .16 * sin(t + i * .29)
        s.glow += [("r", (x - 1 - z, y - 5 - z, x + 1 + z, y - 4 - z), shade((110, 236, 166), k), True), ("r", (x - z, y - 6 - z, x + z, y - 6 - z), shade((214, 255, 220), k), True)]
        s.lamp(x, y - 5, 16, GREEN, .5 * k, False, True)
    s.im.alpha_composite(_boughs())
    for i, x in enumerate(range(9, W, 31)):
        n = 6 + i * 7 % 11
        for j in range(n):
            X = x + 1.6 * math.sin(j * .3 + TAU * t + i) * j / n
            d.point((X, 19 + j), fill=(92, 156, 76))
            if j % 3 == 0:
                d.point((X + (1 if j % 2 else -1), 19 + j), fill=(134, 194, 92))
        if i % 2:
            s.glow.append(("r", (X - .5, 19 + n, X + .5, 20 + n), (190, 255, 180), True))
    for i in range(34):  # motes
        q = (t + r.random()) % 1
        x, y = (r.randrange(W) + 7 * sin(q + i * .1)) % W, r.uniform(26, 58) - 12 * q
        if .1 < q < .9:
            s.glow.append(("p", (x, y), ((214, 255, 180), (130, 240, 160))[i % 2], True))


# ---------------------------------------------------------------- the fire vents

def vents(s, r):
    t, d = s.t, s.d
    sky = qs.lerp3([(24, 14, 26), (66, 24, 32), (140, 48, 34), (232, 116, 48)], 14, 47)
    for i, (y, w, k) in enumerate(((20, 3, .5), (25, 2.4, .42), (31, 1.8, .34))):  # ash cloud, lit from below
        q = np.clip(1 - np.abs(YY - y - 2.4 * sn(XX / 47 + i * 2 + TAU * t * (i % 2)) - 1.3 * sn(XX / 15 + i)) / (w * 1.5), 0, 1) * k
        sky = sky + (np.array((40, 24, 32), float) - sky) * q[..., None]
    s.sky = sky
    for x in range(W):  # far crags
        d.line((x, 41 - 4 * abs(math.sin(x / 33)) - 2 * abs(math.sin(x / 9 + 1)), x, G + 2), fill=(76, 36, 40))
    for x in spread(CX + 52):  # the mountain that breathes
        for q in range(-76, 77):
            y = 22 + max(0, abs(q) - 9) * .42 + 1.4 * math.sin(q / 4) + (abs(q) < 9) * 1.5
            if y < G:
                d.line((x + q, y, x + q, G + 2), fill=shade((84, 46, 48), 1.14 - .5 * (q + 76) / 152))
                d.point((x + q, y), fill=(132, 74, 62))
        for a, n, ph in ((-5, 24, 0), (2, 27, 1.4), (6, 17, 3)):  # lava down its sides
            p = [(x + a + (a * .3 + .6) * j * .7 + 2 * math.sin(j * .5 + ph), 24 + j) for j in range(n)]
            s.glow.append(("l", [q for z in p for q in z], (206, 62, 26), True))
            for j in range(n):
                if (j / 9 - t * 2 + ph) % 1 < .4:
                    s.glow.append(("p", p[j], (255, 190, 80), True))
        s.glow.append(("r", (x - 7, 23, x + 7, 24), (255, 150, 52), True))
        s.lamp(x, 23, 34, FIRE, .7, True, True)
        for i in range(26):  # what it throws up
            q = (t + r.random()) % 1
            a = r.uniform(-1, 1)
            s.glow.append(("p", (x + a * 24 * q, 23 - 17 * q * (1.2 - q) * 2), ((255, 226, 130), (255, 140, 50), (190, 60, 40))[int(q * 3)], True))
    for x0, n, seed in [(x, n, k) for a, n, k in ((-222, 9, 1), (-86, 6, 2), (150, 8, 3)) for x, in ((q,) for q in spread(CX + a))]:  # basalt columns
        z = random.Random(seed)
        for i in range(n):
            x, h = x0 + i * 6 - n * 3, 10 + 17 * math.sin((i + .7) / (n + .4) * math.pi) + z.randint(-3, 3)
            d.rectangle((x, 52 - h, x + 5, 53), fill=(70, 58, 68))
            d.line((x, 52 - h, x, 53), fill=(118, 92, 96))
            d.line((x + 5, 52 - h, x + 5, 53), fill=(40, 32, 42))
            d.rectangle((x, 51 - h, x + 4, 52 - h), fill=(138, 106, 104))
            for y in range(int(56 - h) + i % 3 * 2, 52, 7):
                d.line((x, y, x + 5, y), fill=(48, 38, 48))
    d.rectangle((0, 51, W, H), fill=(62, 44, 50))
    for _ in range(900):
        x, y = r.randrange(W), r.randrange(52, H)
        d.line((x, y, x + r.randint(1, 5), y), fill=shade(r.choice(((62, 44, 50), (82, 60, 64), (46, 34, 42))), r.uniform(.9, 1.12)))
    d.line((0, 51, W, 51), fill=(126, 84, 78))
    z = random.Random(8)
    for i in range(24):  # cracks with fire under them
        x, y = i * 40 + z.randint(0, 22), z.randint(54, 64)
        p = [(x, y)]
        for j in range(5):
            p.append((p[-1][0] + z.randint(3, 8), max(53, min(68, p[-1][1] + z.randint(-2, 2)))))
        k = .74 + .26 * sin(t + i * .23)
        s.glow += [("l", [q + (0 if n % 2 == 0 else 1) for n, q in enumerate(q for a in p for q in a)], shade((150, 40, 24), k), True),
                   ("l", [q for a in p for q in a], shade((255, 132, 44), k), True)]
        if i % 3 == 0:
            s.lamp(x + 12, y, 24, FIRE, .5 * k, False, True)
    for i, x in enumerate(spread(CX - 156, CX - 34, CX + 104, CX + 212)):  # the vents
        d.polygon([(x - 13, 54), (x - 6, 45), (x + 6, 45), (x + 13, 54)], fill=(86, 62, 64))
        d.polygon([(x - 13, 54), (x - 6, 45), (x - 2, 45), (x - 6, 54)], fill=(124, 88, 82))
        d.polygon([(x + 13, 54), (x + 6, 45), (x + 3, 45), (x + 6, 54)], fill=(56, 40, 48))
        q = (t + i * .27) % 1
        h = 5 + 14 * max(0, math.sin(q * math.pi * 2)) ** 1.5
        for w, c, k in ((5, (200, 58, 28), 1), (3.4, (255, 136, 42), .8), (1.8, (255, 236, 150), .55)):
            lean = 1.4 * sin(t * 4 + i * .3)
            s.glow.append(("poly", [(x - w, 45), (x - w * .7 + lean * .4, 45 - h * k * .5), (x + lean, 45 - h * k), (x + w * .7 + lean * .4, 45 - h * k * .5), (x + w, 45)], c, True))
        s.lamp(x, 43, 34, FIRE, .5 + h * .03, True, True)
        for j in range(7):
            v = (t * 2 + j / 7 + i * .13) % 1
            s.glow.append(("p", (x + 9 * math.sin(j * 2.3) * v + 3 * sin(v * 2), 40 - h * .6 - 22 * v), ((255, 230, 140), (255, 150, 54), (196, 70, 40))[int(v * 3)], True))
    s.post = lambda rgb: qs.mist(rgb, t, 49, (180, 76, 48), .16, 6)


# ---------------------------------------------------------------- the old barrows

def barrow(s, x, b, w, h, door):
    """A grassed mound with a kerb of stones, and the way in."""
    d = s.d
    for q in range(-w, w + 1):
        y = b - h * math.sqrt(max(0, 1 - (q / w) ** 2)) ** 1.15
        k = 1.12 - .46 * (q + w) / (2 * w)
        d.line((x + q, y, x + q, b), fill=shade((82, 102, 82), k))
        d.line((x + q, y - (q * 7 % 3), x + q, y + 1), fill=shade((132, 150, 104), k))
        for j in range(3):
            Y = y + 3 + (q * 13 + j * 37) % max(3, int(b - y))
            if Y < b:
                d.line((x + q, Y, x + q, Y + 1), fill=shade((104, 122, 90), k))
    for i, q in enumerate(range(-w + 2, w - 1, 6)):
        z = 3 + i * 5 % 3
        d.rectangle((x + q, b - z, x + q + 4, b + 1), fill=shade((122, 118, 134), 1.05 - .4 * (q + w) / (2 * w)))
        d.line((x + q, b - z, x + q + 4, b - z), fill=(158, 154, 168))
    if door:
        for a, c in ((-11, (148, 144, 160)), (6, (104, 100, 118))):
            d.rectangle((x + a, b - 18, x + a + 5, b + 2), fill=c)
            d.line((x + a, b - 18, x + a, b + 2), fill=shade(c, 1.2))
        d.rectangle((x - 14, b - 23, x + 14, b - 18), fill=(130, 126, 144))
        d.line((x - 14, b - 23, x + 14, b - 23), fill=(178, 174, 192))
        d.rectangle((x - 5, b - 17, x + 5, b + 2), fill=(24, 18, 34))
        k = .8 + .2 * sin(s.t + x * .01)
        s.glow += [("r", (x - 4, b - 14, x + 4, b + 1), shade((62, 40, 112), k), True), ("r", (x - 2, b - 11, x + 2, b + 1), shade((128, 92, 200), k), True)]
        for q in (-7, 0, 7):  # spirals cut in the lintel
            s.glow += [("e", (x + q - 1, b - 22, x + q + 1, b - 20), shade((172, 134, 240), k), True)]
        s.lamp(x, b - 5, 36, SHADE, .8 * k, False, True)


def deadtree(d, x, b, h, seed, c=(84, 72, 84)):
    r = random.Random(seed)

    def limb(x, y, a, n, w):
        X, Y = x + n * math.sin(a), y - n * math.cos(a)
        d.line((x, y, X, Y), fill=c, width=max(1, int(w)))
        d.line((x - w * .4, y, X, Y), fill=shade(c, 1.3))
        if n > 4:
            for k in (-1, 1):
                limb(X, Y, a + k * r.uniform(.4, .9), n * r.uniform(.6, .82), w * .62)
    limb(x, b, r.uniform(-.12, .12), h * .3, 4)


def stone(d, x, b, w, h, lean, c, kind=0):
    """A headstone: round-topped, or a cross."""
    X = lambda y: x + lean * (b - y) / h
    if kind:
        d.line((x, b, X(b - h), b - h), fill=c, width=3)
        d.line((X(b - h * .66) - w * .6, b - h * .66, X(b - h * .66) + w * .6, b - h * .66 + lean * .3), fill=c, width=2)
        d.line((x - 1, b, X(b - h) - 1, b - h), fill=shade(c, 1.28))
        return
    d.polygon([(x - w / 2, b), (X(b - h * .8) - w / 2, b - h * .8), (X(b - h) - w * .22, b - h), (X(b - h) + w * .22, b - h), (X(b - h * .8) + w / 2, b - h * .8), (x + w / 2, b)], fill=c)
    d.line((x - w / 2, b, X(b - h * .8) - w / 2, b - h * .8, X(b - h) - w * .22, b - h, X(b - h) + w * .22, b - h), fill=shade(c, 1.32))
    d.line((x + w / 2, b, X(b - h * .8) + w / 2, b - h * .8), fill=shade(c, .66))
    for j in (.42, .58, .72):
        d.line((X(b - h * j) - w * .25, b - h * j, X(b - h * j) + w * .2, b - h * j), fill=shade(c, .7))


def barrows(s, r):
    t, d = s.t, s.d
    ts.hills(s, 34, (124, 128, 148), 4, 74)
    ts.hills(s, 39, (98, 110, 118), 3, 41, 2)
    d.rectangle((0, 48, W, 52), fill=(74, 90, 78))
    for x in spread(CX - 246, CX + 20, CX + 100):
        barrow(s, x, 47, 32, 11, False)
    for i, x in enumerate(spread(CX - 64, CX + 210)):
        deadtree(d, x, 52, 50, 4 + i % 2 * 3)
    for x in spread(CX - 140):
        barrow(s, x, 53, 52, 28, True)
    for x in spread(CX + 138):
        barrow(s, x, 52, 44, 23, True)
    turf(d, r, 52, ((78, 94, 78), (112, 130, 92), (142, 154, 104), (62, 78, 72)), tall=4)
    for x in range(W):  # the old way between them
        y = 57 + 1.8 * math.sin(x / 41) + .8 * math.sin(x / 11)
        d.line((x, y, x, y + 5), fill=(112, 100, 98) if (x * 7) % 11 > 3 else (92, 82, 84))
        d.point((x, y), fill=(76, 72, 74))
    for i, x in enumerate(spread(CX - 226, CX - 204, CX - 84, CX - 38, CX - 20, CX + 38, CX + 58, CX + 74, CX + 194, CX + 222)):
        stone(d, x, 54 + i * 5 % 3, 9 + i * 3 % 4, 12 + i * 7 % 7, (-2.5, 1, 0, 3, -1)[i % 5], shade((136, 134, 152), .9 + i % 3 * .08), i % 4 == 1)
    for i, x in enumerate(spread(CX - 190, CX - 92, CX + 90, CX + 186)):  # grave candles
        d.rectangle((x - 1, 52, x + 1, 55), fill=(214, 206, 220))
        s.flame(x, 51, 2, ((112, 74, 208), (170, 136, 250), (240, 230, 255)))
        s.lamp(x, 50, 26, SHADE, .8, True, True)
    for i, (x, y) in enumerate(((CX - 58, 27), (CX - 150, 24), (CX + 131, 28))):  # crows
        hop = (t * 4 + i * .4) % 4 < .5
        for X in spread(x):
            d.ellipse((X, y - hop, X + 4, y + 2 - hop), fill=(36, 30, 44))
            d.point((X + 5, y - hop), fill=(36, 30, 44))
            d.point((X - 1, y + 2 - hop), fill=(36, 30, 44))
    for i in range(18):
        q = (t + r.random()) % 1
        x, y = (r.randrange(W) + 8 * sin(q)) % W, r.uniform(34, 58) - 12 * q
        if .1 < q < .9:
            s.glow.append(("p", (x, y), ((206, 180, 255), (140, 108, 224))[i % 2], True))
    s.post = lambda rgb: qs.mist(qs.mist(rgb, t, 50, (176, 168, 214), .30, 7), 1 - t, 58, (150, 142, 196), .2, 6)


# ---------------------------------------------------------------- the rift

def island(s, x, y, w, c, seed):
    d, r = s.d, random.Random(seed)
    for q in range(-w, w + 1):
        u = 1 - abs(q) / w
        h = w * .75 * u ** .8 * (.75 + .25 * math.sin(q * .9 + seed)) + 1
        d.line((x + q, y, x + q, y + h), fill=shade(c, 1.1 - .5 * (q + w) / (2 * w)))
        d.line((x + q, y - (u > .1), x + q, y), fill=shade(c, 1.7))
    for _ in range(max(1, w // 7)):
        q, h = r.randint(-w // 2, w // 2), r.randint(5, 9)
        shard(s, x + q, y, 4, h, ((118, 84, 226), (108, 224, 234), (236, 254, 255)))


def shard(s, x, b, w, h, cs, lean=0):
    X = x + lean
    s.glow += [("poly", [(x - w / 2, b), (X - w / 2, b - h * .7), (X, b - h), (X + w / 2, b - h * .6), (x + w / 2, b)], cs[0], True),
               ("poly", [(x - w / 2, b), (X - w / 2, b - h * .7), (X, b - h), (x, b)], cs[1], True), ("l", (X - w / 2, b - h * .7, X, b - h), cs[2], True)]


def rift(s, r):
    t, d = s.t, s.d
    sky = qs.lerp3([(14, 10, 40), (34, 22, 88), (78, 40, 138), (150, 78, 176)], 14, 50)
    for i, (y, c, k) in enumerate((((23, (60, 190, 200), .5)), (30, (190, 90, 210), .45))):  # ribbons of light
        a = np.abs(YY - y - 4 * sn(XX / 53 + i * 2 + TAU * t) - 2 * sn(XX / 21 - i))
        sky = sky + np.array(c, float) * (np.clip(1 - a / 6, 0, 1) ** 2 * k * (.6 + .4 * sn(XX / 5 + TAU * t * 2)))[..., None]
    sky = qs.stars(sky, t, 190, 9, 46)
    for x in spread(CX + 34):  # its light
        q = np.sqrt(((XX - x) / 1.5) ** 2 + (YY - 32) ** 2)
        sky = sky + np.array((96, 200, 226), float) * (np.clip(1 - q / 42, 0, 1) ** 2 * (.85 + .1 * sin(t * 2)))[..., None]
    s.sky = sky
    for x in spread(CX + 34):  # the tear, and the first light inside
        for w, cs in ((7.5, (70, 60, 190)), (5, (92, 220, 232)), (2.6, (246, 255, 255))):
            L, R = [], []
            for j in range(13):
                y = 15 + j * 3
                k = math.sin((j + .3) / 12.6 * math.pi) ** .8
                jag = (0, 2, 5, 3, -1, 0, 3, 6, 4, 0, -2, 1, 0)[j] - 1
                f = 1 + .12 * sin(t * 2 + j * .21)
                L.append((x + jag - w * k * f, y))
                R.append((x + jag * .7 + w * k * f, y))
            s.glow.append(("poly", L + R[::-1], cs, True))
        s.lamp(x, 40, 90, TEAL, 1.1, False, True)
        for i in range(22):  # what it draws in
            q = (t + r.random()) % 1
            a, z = r.random() * TAU, 34 * (1 - q)
            s.glow.append(("p", (x + z * 1.7 * math.cos(a + q), 33 + z * .6 * math.sin(a + q)), ((150, 130, 240), (120, 226, 240), (255, 255, 255))[int(q * 3)], True))
    for i, (a, y, w) in enumerate(((-176, 29, 20), (-104, 24, 12), (-34, 32, 11), (104, 27, 15), (172, 32, 21), (232, 25, 12))):
        for x in spread(CX + a):
            island(s, x, y + 1.4 * sin(t + i * .19), w, (88, 72, 146), i)
    d.rectangle((0, 51, W, H), fill=(50, 40, 104))
    for i, y in enumerate((51, 55, 60, 66)):  # glass, stars under it
        for q in range(-30, 31):
            x = CX + q * (22 + i * 7) + i * 5
            c = shade((66, 54, 132), .84 + (q * 7 + i * 5) % 5 * .08)
            d.polygon([(x, y), (x + 20 + i * 6, y), (x + 19 + i * 6, y + 3 + i), (x - 2, y + 3 + i)], fill=c)
            d.line((x, y, x + 20 + i * 6, y), fill=(128, 112, 206))
    for i in range(120):
        x, y = r.randrange(W), r.randrange(53, H)
        if sin(t + r.random()) > -.3:
            s.glow.append(("p", (x, y), ((150, 140, 230), (120, 210, 230), (226, 230, 255))[i % 3], True))
    for x in spread(CX + 34):  # the tear in the glass
        for i in range(9):
            w = 13 - i + 2 * sin(t * 2 + i * .3)
            s.glow.append(("l", (x - w, 52 + i * 1.6, x + w, 52 + i * 1.6), shade((120, 214, 240), 1 - i * .07), True))
    for a, z in ((-218, 1), (-140, 1.3), (-72, .8), (86, .9), (136, 1.3), (206, 1.1)):
        for x in spread(CX + a):
            d.ellipse((x - 11 * z, 51, x + 13 * z, 56), fill=(40, 32, 84))
            for q, w, h, l in ((-6, 5, 13, -3), (6, 5, 11, 4), (0, 7, 23, 1)):
                shard(s, x + q * z, 54, w * z, h * z, ((92, 58, 196), (150, 124, 240), (226, 236, 255)) if h < 20 else ((72, 84, 206), (96, 206, 232), (240, 255, 255)), l * z)
            s.lamp(x, 46, 28, TEAL, .6, False, True)
    s.post = lambda rgb: qs.mist(rgb, t, 50, (150, 120, 226), .16, 6)


# ---------------------------------------------------------------- the hill of omens

def menhir(s, x, b, w, h, seed, rune=True):
    """A standing stone, moonlit down one side, a cut sign alight in it."""
    d, r = s.d, random.Random(seed)
    lean, cut = r.uniform(-2, 2), r.uniform(-3, 3)
    edge = [r.uniform(-.7, .7) for _ in range(12)]
    for y in range(int(b - h), b + 1):
        k = (b - y) / h
        half = w / 2 * (1.04 - .3 * k * k) + edge[int(k * 5)]
        m = x + lean * k
        for q in range(int(-half), int(half) + 1):
            if y < b - h + 2.5 + q * cut / max(3, w) + (abs(q) > half - 1.2):  # its top is broken off slantwise
                continue
            c = shade((124, 134, 168), 1.26 - .74 * (q + half) / (2 * half) + ((q * 7 + y * 5) % 9 == 0) * -.14 + ((q * 3 + y * 11) % 13 == 0) * .12)
            if y > b - 5 and (q + y * 3) % 4 == 0:
                c = (74, 104, 86)
            d.point((m + q, y), fill=c)
    if rune:
        k = .72 + .28 * sin(s.t + seed * .23)
        X, Y = x + lean * .6, b - h * .62
        lines = (((0, -4, 0, 4), (0, -4, 3, -1), (0, 1, -3, 4)), ((-2, -4, 2, 0), (2, 0, -2, 4), (0, -2, 0, 2)), ((-3, 3, 0, -3), (0, -3, 3, 3), (-2, 1, 2, 1)), ((0, -4, 0, 4), (-3, -1, 3, -1), (-2, 3, 2, 3)))[seed % 4]
        s.glow += [("l", (X + a, Y + p, X + c, Y + q), shade((92, 226, 214), k), True) for a, p, c, q in lines]
        s.lamp(X, Y, 18, TEAL, .5 * k, False, True)


def hill(s, r):
    t, d = s.t, s.d
    sky = qs.lerp3([(8, 10, 34), (18, 24, 70), (38, 42, 108), (84, 74, 146)], 12, 46)
    q = YY - 27 - (XX - CX) * .035 - 4 * sn(XX / 90)  # the river of stars
    sky = sky + np.array((92, 96, 170), float) * (np.clip(1 - np.abs(q) / 10, 0, 1) ** 1 * (.34 + .12 * sn(XX / 13 + 1) * sn(XX / 5 + YY)))[..., None]
    sky = qs.stars(sky, t, 420, 21, 42)
    for x in spread(CX - 44):
        sky = qs.disc(sky, x, 25, 6, (238, 242, 255), (130, 150, 226), 70, .6)
    s.sky = sky
    for x0 in spread(CX + 60):  # a star falls, once a round
        q = t * 5 - 1
        if 0 < q < 1:
            for j in range(12):
                s.glow.append(("p", (x0 + 60 * q - j * 1.6, 18 + 13 * q - j * .36), shade((236, 244, 255), 1 - j * .07), True))
    ts.hills(s, 39, (74, 82, 138), 6, 80)
    ts.hills(s, 44, (48, 58, 104), 3, 45, 1)
    for x in spread(CX - 210, CX + 30, CX + 170):  # a lake far below
        d.line((x - 26, 47, x + 26, 47), fill=(126, 146, 206))
        d.line((x - 18, 48, x + 30, 48), fill=(96, 114, 180))
    for x in range(W):  # the crown of the hill
        y = 50 - 2.4 * math.cos((x - CX) / 152 * math.pi) - .8 * math.sin(x / 13)
        d.line((x, y, x, 54), fill=(60, 88, 84))
        d.line((x, y - (x * 7 % 3), x, y), fill=(112, 146, 128))
    for i, (a, w, h) in enumerate(((-64, 8, 15), (-34, 7, 13), (-8, 7, 12), (20, 7, 12), (46, 8, 14), (74, 8, 15))):  # the far side of the ring
        for x in spread(CX + a):
            menhir(s, x, 50, w, h, i + 11, False)
    for a in (-126, 126):  # two pairs of them still capped
        for x in spread(CX + a):
            for n, q in enumerate((-13, 13)):
                menhir(s, x + q, 52, 10, 25, n * 6 + 20, False)
            d.polygon([(x - 21, 25), (x + 21, 25), (x + 22, 30), (x - 20, 30)], fill=(106, 116, 152))
            d.line((x - 21, 25, x + 21, 25), fill=(180, 192, 228))
            d.line((x - 20, 30, x + 22, 30), fill=(54, 60, 94))
            for q in (-13, -4, 6, 14):
                d.line((x + q, 27, x + q + 2, 28), fill=(84, 92, 128))
    turf(d, r, 52, ((56, 86, 80), (88, 124, 108), (112, 150, 124), (44, 70, 72)), tall=4)
    for i, (a, w, h) in enumerate(((-232, 13, 30), (-180, 15, 34), (-84, 12, 26), (92, 12, 27), (174, 15, 35), (222, 12, 29))):
        for x in spread(CX + a):
            d.ellipse((x - w, 53, x + w + 8, 58), fill=(36, 56, 62))
            menhir(s, x, 56, w, h, i + 2)
    for x0 in spread(CX):  # a circle cut in the turf
        for j in range(60):
            a = j * TAU / 60
            if j % 5:
                s.glow.append(("p", (x0 + 66 * math.cos(a), 60 + 5 * math.sin(a)), shade((92, 206, 196), .6 + .3 * sin(t + j / 60)), True))
    for i in range(26):
        q = (t + r.random()) % 1
        x, y = (r.randrange(W) + 7 * sin(q)) % W, r.uniform(36, 60) - 16 * q
        if .1 < q < .9:
            s.glow.append(("p", (x, y), ((170, 246, 234), (120, 150, 240))[i % 2], True))
    s.post = lambda rgb: qs.mist(rgb, t, 50, (120, 140, 206), .2, 5)


# id -> its drawing, and the light on it (None: the hour's, under the game's sky)
PLACES = {"div_grove": (grove, None), "div_vents": (vents, (.92, .78, .76)), "div_barrows": (barrows, None), "div_rift": (rift, (.82, .80, 1.0)),
          "div_hill": (hill, (.72, .78, 1.0))}


def frame(place, look, t):
    return qs.paint(place, PLACES[place], look, t)


def fx(places):
    """Spec name -> its BackdropFx loops (backdrops.py draws one place per job)."""
    return qs.strips({p: PLACES[p] for p in places})
