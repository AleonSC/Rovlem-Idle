"""The quest steps with a place of their own in the strip over the list (WorkScene.cs; mockups/quest-strip), the steps of
living_quests.py: the farm strips' look, 960x72 in 4 s loops, drawn unlit on thief_strip.py's kit and lit per pixel.

fx(steps): Foraging's and Thieving's as "farmstrip_<step>_living_<look>" like any node's place. The Reeds, the lighthouse and the
coop are always at night, as on their pages, so their four looks are one picture with its own sky (FarmStripSky.Nights has the light
on who stands there); the feather trail follows the hour, the game's sky behind it. Mining's (the Spire) is a still in
Art/MineStrip and "minestrip_<step>", under the open sky (MineStrip.cs). A new one needs a function here and a row in STEPS; who
works there and what they work is quest_work.py.
You stand at 3x there, so the top 17 rows are cut off and what matters stands between rows 18 and 60.
Only + - * / sqrt floor on numpy arrays (sines from fish_strip.py's table), python's math for the rest, so the art check
matches on any CPU."""
import math
import os
import random
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import farm_strip as fs, forage_strip as fo, thief_strip as ts, wood_strip as ws
from .chore_poses import shade
from .core import ART
from .fish_strip import sn

W, H, G, CX, TAU = fs.W, fs.H, ts.G, 480, math.tau
FRAMES, FPS = ts.FRAMES, ts.FPS  # 4 s, LivingLooks' clock
YY, XX = fs.YY, fs.XX
WARM, LIME, GOLD = (1.0, .66, .32), (.55, 1.0, .42), (1.0, .8, .42)
spread = ws.spread


def sin(t):
    return math.sin(TAU * t)


def lerp3(stops, y0, y1):
    y = np.clip((YY - y0) / (y1 - y0), 0, 1)[..., None] * (len(stops) - 1)
    out = np.zeros((H, W, 3))
    for i, (a, b) in enumerate(zip(stops, stops[1:])):
        k = np.clip(y - i, 0, 1)
        out = np.where(y >= i, np.array(a, float) + (np.array(b, float) - np.array(a, float)) * k, out)
    return out


def disc(rgb, x, y, r, c, halo, reach=46, k=.5):
    q = fs._dist(x, y)
    rgb = rgb + np.array(halo, float) * (np.clip(1 - q / reach, 0, 1) ** 2 * k)[..., None]
    rgb[q < r] = c
    rgb[(fs._dist(x + r * .3, y - r * .2) < r * .28) & (q < r)] = shade(c, .88)
    return rgb


def stars(rgb, t, n, seed, low):
    """n of them down to row low; the rows over the bar's edge (the title screen shows those too) get their share."""
    r, high = random.Random(seed), random.Random(seed + 1)
    at = [(r.randrange(W), int(17 + (low - 17) * r.random() ** 1.4), r.random()) for _ in range(n)]
    at += [(high.randrange(W), high.randrange(17), high.random()) for _ in range(n // 2)]
    for x, y, ph in at:
        if sin(t + ph) > -.6:
            rgb[y, x] = rgb[y, x] * .3 + np.array(((255, 255, 255), (200, 214, 255), (255, 240, 200))[(x + y) % 3]) * .7
    return rgb


def wisps(rgb, t, c, seed, n=9, k=.3, y0=18, y1=36):
    r = random.Random(seed)
    for _ in range(n):
        x, y, w = r.randrange(W), r.uniform(y0, y1), r.uniform(26, 60)
        x = x + 5 * sin(t + r.random())
        q = np.clip(1 - ((XX - x) / w) ** 2 - ((YY - y) / 1.9) ** 2, 0, 1)
        rgb = rgb + (np.array(c, float) - rgb) * (q * k)[..., None]
    return rgb


def mist(rgb, t, y, c, k, h=7):
    q = np.clip(1 - np.abs(YY - y) / h, 0, 1) * k * (.62 + .38 * sn(XX / 41 + TAU * t) * sn(XX / 17 - 1))
    return rgb + (np.array(c, float) - rgb) * np.clip(q, 0, 1)[..., None]


def cone(rgb, x, y, way, slope, c, k, reach=70, w0=2, w=.24):
    dx, dy = (XX - x) * way, YY - y
    q = np.clip(1 - np.abs(dy - dx * slope) / (w0 + np.clip(dx, 0, 99) * w), 0, 1) * np.clip(1 - dx / reach, 0, 1) * (dx > 0)
    return rgb + np.array(c, float) * (q * k)[..., None]


def marshlight(s, x, y, z=1.0, b=1.0):
    """A little green hand lantern (its foot at y), carried by nobody."""
    d, w, h = s.d, 2 * z, 5 * z
    d.line((x - w * .5, y - h - 2, x, y - h - 3 - z, x + w * .5, y - h - 2), fill=(108, 128, 98))
    d.rectangle((x - w - .5, y - h - 1, x + w + .5, y + 1), fill=(34, 48, 42))
    s.glow += [("r", (x - w, y - h, x + w, y), shade((112, 214, 84), b), True), ("r", (x - w + 1, y - h + 1, x + w - 1, y - 1), shade((206, 255, 150), b), True)]
    s.lamp(x, y - 3, 22 * z, LIME, .5 * b, False, True)


# ---------------------------------------------------------------- Wade the Hollow Reeds

LIGHTS = ((-74, 47, 1.3, .1), (-104, 44, 1, .5), (26, 46, 1.2, .7), (86, 43.5, .9, .3), (122, 45, 1, .9), (-196, 45, 1.2, .35), (190, 46, 1.2, .6), (-10, 43, .8, .8))


def reed(d, x, y, h, lean, c, head):
    X = lambda q: x + lean * q * q
    pts = [(X(j / 4), y - h * j / 4) for j in range(5)]
    d.line(pts, fill=c)
    if head:
        d.rectangle((X(.93) - .5, y - h - 1, X(.93) + .5, y - h + 4), fill=(126, 82, 50))
        d.point((X(1), y - h - 2), fill=c)
    else:  # a bent blade
        d.line((X(.5), y - h * .5, X(.5) + (3 if lean > 0 else -3), y - h * .78), fill=shade(c, 1.12))


def reeds(s, r):
    t, d = s.t, s.d
    sky = lerp3([(10, 20, 46), (22, 46, 76), (52, 96, 104), (118, 152, 116)], 16, 42)
    sky = stars(sky, t, 110, 5, 32)
    sky = wisps(sky, t, (112, 156, 150), 3, 10, .34, 20, 38)
    for x in spread(CX + 58):
        sky = disc(sky, x, 26, 5, (246, 244, 210), (170, 200, 150), 60, .55)
    s.sky = sky
    for x in range(W):  # reeds across the water, far off
        h = 3 + 2.4 * math.sin(x / 19) + 1.6 * math.sin(x / 7 + 1) + x * 7 % 3
        d.line((x, 42 - h, x, 42), fill=(38, 74, 74) if x % 3 else (46, 88, 82))
    for y in range(42, H):  # black water
        k = (y - 42) / 24
        d.line((0, y, W, y), fill=tuple(int(a + (b - a) * min(1, k)) for a, b in zip((44, 88, 88), (12, 32, 42))))
    for _ in range(420):
        x, y, ph = r.randrange(W), int(43 + 25 * r.random() ** 1.3), r.random()
        b = sin(t + ph)
        if b > 0:
            w = 1 + b * (y - 40) * .34
            d.line((x - w, y, x + w, y), fill=(58, 106, 102) if y < 54 else (30, 66, 72))
    for x in spread(CX + 58):  # the moon on it
        for y in range(43, 66):
            w = 2 + (y - 42) * .24 + 1.6 * sin(t * 2 + y * .37)
            if (y + int(t * 8)) % 3:
                d.line((x - w, y, x + w, y), fill=(150, 176, 132))
    s.beams = []
    for x in spread(CX + 104):  # the drowned lighthouse
        for y in range(25, 45):
            w = 3 + (y - 25) * .11
            c = (150, 92, 88) if (y - 25) // 5 % 2 else (164, 176, 164)
            d.line((x - w, y, x + w, y), fill=shade(c, .62))
            d.line((x - w, y, x - w + 1, y), fill=shade(c, .84))
            d.line((x + w - 1, y, x + w, y), fill=shade(c, .4))
        d.rectangle((x - 5, 24, x + 5, 25), fill=(52, 66, 70))
        d.polygon([(x - 4, 20), (x, 17), (x + 4, 20)], fill=(70, 44, 52))
        s.glow += [("r", (x - 3, 21, x + 3, 23), (170, 250, 130), True), ("r", (x - 1, 21, x + 1, 23), (250, 255, 224), True)]
        s.lamp(x, 22, 30, LIME, .7, False, True)
        for y in range(46, 62):
            w = 2.4 + 1.6 * sin(t * 2 + y * .4)
            if y % 3:
                d.line((x - w, y, x + w, y), fill=(78, 132, 92))
        s.beams.append((x, 22))
    for i, (a, y, z, ph) in enumerate(LIGHTS):
        for x in spread(CX + a):
            Y = y + 1.6 * sin(t + ph)
            X = x + 3 * sin(t * (1 if i % 2 else 2) + ph * 2)
            for j in range(int(y) + 3, int(y) + 14):  # its light on the water
                w = 1.6 * z + 1.2 * sin(t * 2 + j * .35 + ph)
                if j % 3 and w > 0:
                    d.line((X - w, j, X + w, j), fill=(92, 176, 82) if j < y + 8 else (56, 116, 74))
            s.pending.append((X, Y, z, .86 + .14 * sin(t * 2 + ph)))
    for a, b, n, y0, y1 in ((-232, -118, 170, 44, 52), (-118, -52, 34, 44, 47), (128, 236, 170, 44, 52), (72, 128, 12, 43, 45), (300, 470, 230, 44, 52)):  # walls of them, a channel between
        for x0 in spread(CX + a):
            for i in sorted(range(n), key=lambda i: i * 7 % 9):
                q = r.random()
                x = x0 + (b - a) * q
                y = y0 + (y1 - y0) * (i * 7 % 9) / 8
                edge = min(q, 1 - q) * (b - a)
                h = min(33, 13 + edge * .5) * r.uniform(.7, 1.05)
                c = ((40, 78, 60), (58, 108, 68), (86, 142, 78), (120, 170, 92))[min(3, int((y - 43) / 3) + (r.random() < .3))]
                reed(d, x, y, h, r.uniform(-3, 3) + 1.4 * sin(t + x / 50), c, r.random() < .24)
    for x, y, z, b in s.pending:
        marshlight(s, x, y, z, b)
    for i in range(34):  # lily pads
        x, y = r.randrange(W), r.randint(52, 66)
        w = 2 + (y - 48) * .22
        d.ellipse((x - w, y, x + w, y + w * .34 + 1), fill=(56, 112, 66))
        d.line((x - w + 1, y, x + w - 1, y), fill=(96, 158, 88))
        if i % 4 == 0:
            d.rectangle((x, y - 2, x + 2, y), fill=(238, 236, 220))
            d.point((x + 1, y - 1), fill=(250, 214, 110))

    def post(rgb):
        for x, y in s.beams:
            a = sin(t)
            rgb = cone(rgb, x, y, 1 if a > 0 else -1, .05, (140, 210, 120), abs(a) * .5, 130, 1.5, .10)
        return mist(rgb, t, 43, (150, 190, 164), .34, 6)
    s.post = post


# ---------------------------------------------------------------- Slip past the Lightkeepers

STEP_W, STEP_H = 7, 2


def tread(a, way, x):
    """The stair's top at x: from the floor at x = a, up towards way."""
    return G - STEP_H * max(0, int((x - a) * way // STEP_W))


def keeper(s, x, y, way, t, ph):
    """One of them on the stair, further off."""
    d = s.d
    for j in range(14):
        w = 1.6 + 1.6 * min(1, j / 4) + 1.2 * max(0, j - 8) / 5
        q = -way * (j / 13) ** 2 * 1.6 + .5 * sin(t * 4 + ph)
        d.line((x - w + q, y - 14 + j, x + w + q, y - 14 + j), fill=(22, 32, 42))
        d.point((x + (w if way > 0 else -w) + q, y - 14 + j), fill=(120, 190, 108))
    d.line((x + way * 2, y - 11, x + way * 6, y - 9 + sin(t * 2 + ph)), fill=(34, 50, 56))
    marshlight(s, x, y - 15, .9, .9 + .1 * sin(t * 3 + ph))
    s.lamp(x, y - 17, 40, LIME, .8, False, True)


def lighthouse(s, r):
    t, d = s.t, s.d
    for y in range(0, G, 5):  # courses of stone, slimy below the tide mark
        row = y // 5
        for x in range(-(row * 5) % 11 - 11, W, 11):
            k = r.uniform(.78, 1.14) * (1 - .12 * (row < 4))
            c = shade((74, 98, 104), k)
            m = max(0, min(1, (y - 32 + 5 * math.sin(x / 23)) / 16))
            c = tuple(int(a + (b - a) * m * .6) for a, b in zip(c, shade((62, 112, 70), k)))
            d.rectangle((x, y, x + 9, y + 3), fill=c)
            d.line((x, y, x + 9, y), fill=shade(c, 1.24))
            d.line((x, y + 4, x + 10, y + 4), fill=shade(c, .5))
            d.line((x + 10, y, x + 10, y + 4), fill=shade(c, .5))
    s.shafts = []
    for x in spread(CX - 72, CX + 226, CX - 262):  # the sea halfway up its windows
        d.pieslice((x - 9, 17, x + 9, 35), 180, 360, fill=(120, 146, 146))
        d.rectangle((x - 9, 26, x + 9, 41), fill=(120, 146, 146))
        s.glow += [("poly", [(x - 6, 41), (x - 6, 26), (x - 5, 22), (x - 2, 20), (x + 2, 20), (x + 5, 22), (x + 6, 26), (x + 6, 41)], (56, 96, 142), True),
                   ("e", (x - 1, 23, x + 4, 28), (232, 238, 226), True), ("r", (x - 6, 33, x + 6, 41), (26, 70, 88), True)]
        for i in range(4):
            q = x - 5 + (i * 5 + t * 12) % 9
            s.glow.append(("l", (q, 34 + i * 2, q + 2, 34 + i * 2), (110, 170, 170), True))
        s.glow += [("l", (x - 2, 20, x - 2, 41), (32, 42, 48), True), ("l", (x + 3, 21, x + 3, 38), (32, 42, 48), True), ("l", (x - 6, 31, x + 6, 31), (32, 42, 48), True)]
        d.rectangle((x - 11, 42, x + 11, 43), fill=(146, 170, 164))
        for i in range(6):
            d.line((x - 9 + i * 4, 44, x - 9 + i * 4, 45 + i * 5 % 4), fill=(56, 112, 74))
        s.shafts.append(x)
    s.keep = []
    for a, way, n, ph in ((52, 1, 17, .15), (-104, -1, 17, .6), (300, 1, 14, .4)):
        for x0 in spread(CX + a):
            for i in range(n):  # the stair, its underside in shadow
                X = x0 + way * i * STEP_W
                y = G - STEP_H * i
                l, q = min(X, X + way * (STEP_W - 1)), max(X, X + way * (STEP_W - 1))
                d.rectangle((l, y, q, y + 7), fill=(82, 104, 108))
                d.line((l, y, q, y), fill=(164, 190, 180))
                d.line((l, y + 1, q, y + 1), fill=(112, 136, 134))
                d.line((X, y, X, y + 2), fill=(52, 68, 74))
                d.rectangle((l, min(G, y + 8), q, min(G, y + 12)), fill=(26, 38, 46))
                if i % 5 == 3 and y < 40:  # an arch
                    d.rectangle((l + 1, y + 9, q - 1, G), fill=(70, 92, 96))
                    d.line((l + 1, y + 9, l + 1, G), fill=(104, 130, 128))
                if i % 3 == 1:  # a rope on pins
                    d.line((X, y - 8, X, y), fill=(48, 60, 66))
            d.line([(x0 + way * (i * 3 + 1) * STEP_W, G - STEP_H * (i * 3 + 1) - 7 + (0 if i % 2 else 1)) for i in range(n // 3 + 1)], fill=(150, 128, 88))
            c = x0 + way * (21 + 17 * sin(t + ph))
            w = way * (1 if math.cos(TAU * (t + ph)) > 0 else -1)
            s.keep.append((c, tread(x0, way, c), w, ph))
    for x in spread(CX - 8, CX + 190):  # a bell on its chain
        d.line((x, 0, x, 20), fill=(128, 140, 140))
        for j in range(9):
            w = 2 + 3.4 * (j / 8) ** 1.6
            d.line((x - w, 20 + j, x + w, 20 + j), fill=(84, 140, 112))
            d.point((x - w + 1, 20 + j), fill=(176, 220, 160))
        d.rectangle((x - 1, 29, x + 1, 30), fill=(60, 96, 80))
    s.ground((84, 104, 108), (70, 92, 96), "tile", random.Random(4), (150, 176, 168))
    for i, x in enumerate(spread(CX - 150, CX - 40, CX + 80, CX + 176, CX + 262)):  # puddles, a drip in each
        w, y = 17 + i % 3 * 5, 55 + i % 2 * 5
        d.ellipse((x - w, y - 2, x + w, y + 3), fill=(26, 52, 58))
        d.line((x - w * .6, y - 1, x + w * .2, y - 1), fill=(82, 128, 120))
        q = (t * 2 + i * .37) % 1
        if q < .45:
            y0 = 18 + (y - 18) * (q / .45) ** 2
            d.line((x, y0 - 2, x, y0), fill=(170, 210, 206))
        else:
            z = (q - .45) / .55
            d.ellipse((x - w * .7 * z, y - 2 * z, x + w * .7 * z, y + 2 * z), outline=shade((150, 196, 186), 1 - z * .5))
    for x in spread(CX - 176, CX + 34):
        ts.barrel(d, x, G + 2, (112, 92, 66))
    for x in spread(CX - 160, CX + 20, CX + 244):
        ts.crate(d, x, G + 2, 11, (134, 112, 78))
    for c in s.keep:
        keeper(s, c[0], c[1], c[2], t, c[3])

    def post(rgb):
        for x in s.shafts:  # moonlight slanting in
            q = np.abs(XX - x - (YY - 30) * .8) / (6 + np.clip(YY - 30, 0, 99) * .1)
            rgb = rgb + np.array((86, 130, 150.)) * (np.clip(1.1 - q, 0, 1) * (YY > 24) * np.clip(1 - (YY - 30) / 44, 0, 1) * .34)[..., None]
        for x, y, w, ph in s.keep:
            rgb = cone(rgb, x, y - 17, w, .22, (140, 226, 100), .55, 74, 2, .3)
        return mist(rgb, t, 50, (130, 176, 156), .22, 6)
    s.post = post


# ---------------------------------------------------------------- Follow the Feathers

def feather(d, x, y, a=0, c=(252, 250, 244)):
    d.line((x + 1, y, x + 4, y - 1 + a), fill=c)
    d.line((x + 2, y + 1, x + 4, y + a), fill=shade(c, .8))
    d.point((x + 5, y - 2 + a), fill=c)
    d.point((x, y + 1), fill=(150, 112, 84))


@lru_cache(None)
def oaks():
    r, far = random.Random(6), Image.new("RGBA", (W, H))
    for b, h0, h1, step, k in ((40, 12, 18, 10, .5), (46, 18, 27, 17, .22)):
        lay = Image.new("RGBA", (W, H))
        for x in range(-6, W, step):
            im, half = ws.tree("berry_bush", r.randint(h0, h1), r.randint(0, 5), 2)
            x += r.randint(-3, 3) + 8
            if x - half > 0 and x + im.width < W and not (b == 46 and any(a - 30 < x < a + 34 for a in spread(CX + 92))):
                lay.alpha_composite(im, (x - half, b + r.randint(-1, 2) - im.height + 1))
        ImageDraw.Draw(lay).rectangle((0, b + 1, W, H), fill=(82, 122, 58))
        a = np.asarray(lay).astype(float)
        a[..., :3] += (np.array((126, 162, 150)) - a[..., :3]) * k
        far.alpha_composite(Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA"))
    return far


def feathers(s, r):
    t, d = s.t, s.d
    ts.hills(s, 33, (126, 162, 156), 3, 60)
    s.im.alpha_composite(oaks())
    for x in spread(CX + 92):  # the old mill on its hill
        for q in range(-46, 47):
            y = 45 - 5.5 * math.cos(q / 46 * math.pi / 2) ** 1.5
            d.line((x + q, y, x + q, G), fill=(104, 148, 70))
            d.point((x + q, y), fill=(146, 188, 92))
        for y in range(22, 41):
            w = 6 + (y - 22) * .17
            for q in range(int(-w), int(w) + 1):
                k = (1.08 if q < -w * .4 else .96 if q < w * .4 else .74) * (.8 if (y % 4 == 0 or (q + y // 4 * 3) % 6 == 0) else 1)
                d.point((x + q, y), fill=shade((206, 194, 172), k))
            if y > 24:  # ivy up its shady side
                e = w - 5 - 2 * math.sin(y * .7)
                for q in range(int(e), int(w) + 2):
                    d.point((x + q, y), fill=((62, 104, 52), (88, 138, 64))[(q * 3 + y * 5) % 7 < 3])
        d.polygon([(x - 8, 22), (x - 5, 18), (x, 16), (x + 5, 18), (x + 8, 22)], fill=(132, 86, 58))
        d.line((x - 8, 22, x + 8, 22), fill=(84, 54, 40))
        d.rectangle((x - 2, 34, x + 2, 41), fill=(58, 42, 40))
        d.rectangle((x - 2, 27, x, 29), fill=(58, 42, 40))
        for q in range(4):  # four sails, slats missing
            a = TAU * (t / 4 + q / 4) + .3
            ca, sa = math.cos(a), math.sin(a)
            d.line((x, 21, x + 20 * ca, 21 + 20 * sa), fill=(94, 66, 50))
            for j in range(6, 20, 2):
                if (j * 5 + q * 3) % 7 > 1:
                    X, Y = x + j * ca, 21 + j * sa
                    d.line((X, Y, X - 4 * sa, Y + 4 * ca), fill=(226, 214, 190))
        d.rectangle((x - 1, 20, x + 1, 22), fill=(70, 50, 42))
    leaf = [shade(c, .98) for c in fo.PLANTS["berry_bush"]["leaf"]]
    fo.fence(d, 48, (156, 118, 80), [x for x in range(0, W, 16) if x // 16 % 7 not in (2, 3)])
    for i, x in enumerate(range(6, W, 23)):  # hedges
        if not any(a - 22 < x < a + 24 for a in spread(CX + 92, CX - 40)):
            fo.shrub(d, x + i * 5 % 8, 52, 11 + i * 5 % 7, leaf, ((250, 246, 236),), i, t, 3)
    s.im.alpha_composite(ws.floor("berry_bush"))
    for x in range(W):  # the lane
        y = 55.5 + 1.8 * math.sin(x / 37) + .7 * math.sin(x / 9)
        d.line((x, y, x, y + 6), fill=(150, 116, 78))
        d.point((x, y), fill=(112, 84, 56))
        d.point((x, y + 6), fill=(178, 142, 98))
        if (x * 7) % 11 < 3:
            d.point((x, y + 2 + x * 5 % 4), fill=(124, 94, 62))
    for x in range(4, W, 9):  # little bootprints
        y = 57.5 + 1.8 * math.sin(x / 37) + (x // 9 % 2) * 2
        d.line((x, y, x + 1, y), fill=(92, 66, 46))
    for i, x in enumerate(range(10, W, 31)):  # and the feathers
        feather(d, x + i * 11 % 13, 55 + i * 5 % 7, i % 2)
    for i in range(20):  # nettles
        x = r.randrange(W)
        h = r.randint(5, 9)
        for j in range(h):
            z = 2 if j % 2 else 1
            d.line((x - z, 53 - j, x + z, 53 - j), fill=(70, 122, 56) if j % 2 else (104, 160, 76))
    for i in range(16):  # more on the wind
        q = (t + r.random()) % 1
        x, y = (r.randrange(W) + q * 90) % W, r.uniform(24, 48) + 4 * sin(q * 2)
        feather(d, x, y, round(sin(q * 3)))
    for i, x in enumerate(spread(CX + 60, CX + 124, CX - 150)):
        fo.bird(d, x + 18 * sin(t + i * .3), 23 + 3 * sin(t * 2 + i), t + i * .2, (54, 48, 60))


# ---------------------------------------------------------------- Stake out the Coop

SHRIMP = [".oo..", "ohho.", "k..oo", "...ot"]


def shrimp(d, x, y, flip=False):
    c = {"o": (244, 132, 84), "h": (255, 192, 146), "k": (92, 40, 32), "t": (206, 88, 54)}
    for j, row in enumerate(SHRIMP):
        for i, ch in enumerate(row):
            if ch != ".":
                d.point((x + (4 - i if flip else i), y - 3 + j), fill=c[ch])


def coop(s, r):
    t, d = s.t, s.d
    sky = lerp3([(10, 16, 58), (24, 44, 106), (52, 92, 146), (120, 150, 166)], 16, 44)
    sky = stars(sky, t, 150, 9, 36)
    sky = wisps(sky, t, (120, 146, 196), 8, 9, .34, 20, 36)
    for x in spread(CX - 84):
        sky = disc(sky, x, 24, 6, (244, 242, 220), (140, 160, 200), 70, .5)
    s.sky = sky
    for x in range(W):
        y = 38 + 2.5 * math.sin(x / 44) + 1.2 * math.sin(x / 13)
        d.line((x, y, x, G), fill=(52, 78, 118))
    for x in spread(CX + 178):  # the old mill, far off
        d.polygon([(x - 5, 40), (x - 3, 24), (x + 3, 24), (x + 5, 40)], fill=(38, 58, 98))
        for q in range(4):
            a = .5 + q * TAU / 4
            d.line((x, 24, x + 12 * math.cos(a), 24 + 12 * math.sin(a)), fill=(38, 58, 98))
    pal = [(24, 46, 70), (34, 62, 84), (48, 82, 98), (70, 108, 116)]
    for i, x in enumerate(range(-4, W, 19)):  # trees
        h = 9 + i * 5 % 6
        if not any(a - 14 < x < a + 60 for a in spread(CX + 62)):
            d.rectangle((x + 1, 40, x + 3, 47), fill=(30, 34, 58))
            fo.ball(d, x + 2, 47 - h, h * .95, h * .72, pal, i)
    d.rectangle((0, 46, W, G), fill=(44, 82, 70))
    for x in range(0, W, 2):
        d.line((x, 46 - x * 7 % 3, x, 48), fill=(60, 104, 82))
    fo.fence(d, 48, (118, 92, 84), range(0, W, 16))
    for x in spread(CX + 62):  # Odda's coop, shut up for the night
        for q in (3, 45):
            d.rectangle((x + q, 46, x + q + 2, 52), fill=(80, 54, 44))
        d.rectangle((x, 29, x + 50, 47), fill=(150, 92, 66))
        for q in range(0, 51, 5):
            d.line((x + q, 29, x + q, 47), fill=(116, 68, 52))
        d.polygon([(x - 6, 30), (x + 7, 17), (x + 43, 17), (x + 56, 30)], fill=(126, 52, 52))
        for i in range(4):
            d.line((x + 5 - i * 3, 19 + i * 3, x + 45 + i * 3, 19 + i * 3), fill=(166, 78, 70))
        d.line((x - 6, 30, x + 56, 30), fill=(70, 32, 36))
        d.rectangle((x + 9, 34, x + 18, 47), fill=(104, 62, 42))  # the pop hole, barred
        d.line((x + 13, 34, x + 13, 47), fill=(70, 42, 32))
        d.line((x + 7, 40, x + 20, 40), fill=(176, 180, 192))
        d.polygon([(x + 9, 47), (x + 18, 47), (x + 8, 54), (x - 1, 54)], fill=(150, 108, 74))
        for q in range(3):
            d.line((x + 6 - q * 3, 49 + q * 2, x + 14 - q * 3, 49 + q * 2), fill=(100, 70, 50))
        d.rectangle((x + 25, 33, x + 45, 43), fill=(84, 52, 40))
        s.glow += [("r", (x + 26, 34, x + 44, 42), (250, 176, 82), True), ("l", (x + 35, 34, x + 35, 42), (104, 62, 40), True)]
        for q, c in ((30, (134, 66, 44)), (40, (232, 214, 196))):  # two hens asleep
            b = round(.5 + .5 * sin(t + q))
            s.glow += [("e", (x + q - 4, 37 + b, x + q + 3, 44), c, True), ("r", (x + q + 1, 36 + b, x + q + 3, 38 + b), c, True), ("p", (x + q + 2, 35 + b), (206, 60, 50), True), ("p", (x + q + 4, 38 + b), (250, 200, 90), True), ("p", (x + q + 2, 37 + b), (50, 30, 26), True)]
        s.lamp(x + 35, 40, 24, WARM, .35, False, True)
        for i in range(3):
            q = (t + i / 3) % 1
            a, b = x + 46 + q * 9 + sin(q * 2), 32 - q * 13
            if q < .85:
                for u, v in ((0, 0), (1, 0), (2, 0), (1, 1), (0, 2), (1, 2), (2, 2)):
                    s.glow.append(("p", (a + u, b + v), (214, 224, 255), True))
        X = x - 18  # the lantern
        d.rectangle((X, 24, X + 1, 52), fill=(132, 94, 68))
        d.line((X, 24, X + 9, 24), fill=(154, 112, 80))
        d.line((X + 1, 29, X + 6, 24), fill=(104, 72, 54))
        q = X + 8 + 1.2 * sin(t)
        d.line((X + 8, 24, q, 27), fill=(60, 56, 62))
        d.rectangle((q - 2, 27, q + 2, 33), fill=(58, 50, 52))
        s.glow += [("r", (q - 1, 28, q + 1, 32), (255, 206, 104), True), ("p", (q, 30), (255, 250, 214), True)]
        s.lamp(q, 33, 62, WARM, .8, False, True)
        for i in range(3):  # moths
            a = TAU * (t * (1 + i % 2) + i / 3)
            s.glow.append(("p", (q + 6 * math.cos(a), 30 + 4 * math.sin(a * 2 + i)), (240, 224, 190), True))
    s.ground((116, 98, 84), (98, 82, 74), "dirt", random.Random(2), (150, 128, 96))
    for i in range(420):  # straw everywhere
        x, y = r.randrange(W), r.randint(G + 1, H - 1)
        d.line((x, y, x + r.choice((-3, -2, 2, 3)), y - r.randint(0, 1)), fill=r.choice(((222, 188, 112), (176, 142, 84), (240, 212, 140), (136, 106, 70))))
    for x in spread(CX - 164, CX - 146, CX - 155, CX + 136, CX + 154):
        top = 41 if x in spread(CX - 155) else 50
        d.rectangle((x, top - 7, x + 16, top + 2), fill=(206, 170, 92))
        for i in range(12):
            q, y = x + i * 7 % 15, top - 6 + i * 5 % 8
            d.line((q, y, q + 2, y), fill=(168, 130, 70) if i % 2 else (236, 204, 124))
        d.line((x, top + 2, x + 16, top + 2), fill=(124, 94, 56))
        for q in (4, 12):
            d.line((x + q, top - 7, x + q, top + 2), fill=(134, 92, 56))
    for i, x in enumerate(spread(*(CX + a for a in range(8, 60, 13)))):  # the trail to the door
        shrimp(d, x, 54 + i % 2 * 2, i % 2)
        s.lamp(x + 2, 53, 9, (1, .9, .7), .35, False, True)
    for i in range(12):
        x, y, ph = r.randrange(W), r.randint(34, 50), r.random()
        if sin(t + ph) > .3:
            s.glow.append(("p", (x + 5 * sin(t + ph), y), (222, 255, 130), True))
    s.post = lambda rgb: mist(rgb, t, 46, (150, 176, 210), .2, 6)


# ---------------------------------------------------------------- Dig up Fallen Starstone

RX, RY = 100, 29  # the rift, from the middle


def blade(d, x, y, w, h, lean, k=1.0, glow=None):
    """A splinter of the star, its foot at (x, y): a lit face, a shaded one."""
    tip, l, m, q = (x + lean, y - h), (x - w / 2, y), (x + w * .12, y + 1), (x + w / 2, y)
    a, b = (x - w * .5 + lean * .5, y - h * .55), (x + w * .5 + lean * .6, y - h * .5)
    for pts, c in (([l, a, tip, m], (255, 246, 208)), ([m, tip, b, q], (242, 178, 84))):
        if glow is None:
            d.polygon(pts, fill=shade(c, k))
        else:
            glow.append(("poly", pts, shade(c, k), True))
    if glow is None:
        d.line([q, b, tip], fill=(168, 98, 52))
    else:
        glow.append(("l", [q, b, tip], (168, 98, 52), True))


def starstone(s, r):
    t, d = s.t, s.d
    sky = lerp3([(14, 10, 48), (38, 26, 96), (88, 54, 158), (164, 98, 186)], 14, 46)
    sky = wisps(sky, t, (150, 96, 214), 2, 14, .4, 20, 40)
    sky = stars(sky, t, 210, 4, 40)
    for x in spread(CX + RX):
        q = np.sqrt((XX - x) ** 2 + ((YY - RY) * 1.4) ** 2)
        sky = sky + np.array((118, 88, 226.)) * (np.clip(1 - q / 84, 0, 1) ** 2 * .9)[..., None]
        sky = sky + np.array((150, 130, 240.)) * ((sn(q * .3 + TAU * t) > .84) * np.clip(1 - q / 74, 0, 1) * .4)[..., None]
        v = (YY - RY) / 13
        mid = x + 3.4 * sn(v * 2.6) + 1.6 * sn(v * 7 + 1)
        f = 5.4 * np.sqrt(np.clip(1 - v * v, 0, 1)) * (.9 + .1 * sin(t)) - np.abs(XX - mid)
        ok = np.abs(v) < 1
        sky[(f > 0) & ok] = (12, 14, 40)
        inner = (f > 0) & ok & (sn(XX * .9 + YY * .7 + TAU * t) > .3)
        sky[inner] = (46, 150, 196)
        sky[(np.abs(f) < .8) & ok] = (236, 250, 255)
        sky[(np.abs(f + 1.6) < .7) & ok] = (160, 140, 250)
    s.sky = sky
    for base, amp, c, p, ph in ((42, 7, (62, 52, 124), 17, 0), (47, 9, (44, 40, 98), 27, 2)):  # the Spire's crags
        for x in range(W):
            q = abs(((x + ph * 40) / p) % 2 - 1) * amp + abs(((x + ph * 13) / (p * .43)) % 2 - 1) * amp * .5
            if any(a - 26 < x < a + 26 for a in spread(CX + RX)) and base < 45:
                q *= .5
            d.line((x, base - q, x, G), fill=c)
            d.point((x, base - q), fill=shade(c, 1.6))
            d.point((x, base - q + 1), fill=shade(c, 1.25))
    for i, (a, y, w) in enumerate(((52, 27, 9), (72, 39, 6), (136, 24, 7), (150, 36, 11), (32, 21, 5), (-92, 23, 7), (190, 26, 8))):  # rocks that have stopped obeying
        for x in spread(CX + a):
            Y = y + 1.8 * sin(t + i * .23)
            d.polygon([(x - w, Y), (x - w * .4, Y - 2), (x + w * .8, Y - 1), (x + w, Y + 1), (x + w * .3, Y + w * .8), (x - w * .3, Y + w * .6)], fill=(82, 72, 142))
            d.line((x - w, Y, x - w * .4, Y - 2, x + w * .8, Y - 1), fill=(156, 142, 220))
            d.line((x + w, Y + 1, x + w * .3, Y + w * .8), fill=(48, 40, 98))
            s.glow.append(("l", (x, Y, x + 1, Y + w * .4), (255, 214, 120), True))
    s.ground((92, 84, 148), (76, 70, 130), "tile", random.Random(3), (160, 148, 220))
    for _ in range(90):  # broken slabs
        x, y, w = r.randrange(W), r.randint(G + 1, 68), r.randint(3, 8)
        d.polygon([(x, y), (x + w, y - 1), (x + w + 1, y + 1), (x + 1, y + 2)], fill=r.choice(((110, 100, 168), (72, 64, 122), (126, 116, 186))))
        d.line((x, y + 2, x + w, y + 2), fill=(48, 42, 90))
    for x in spread(CX - 134):  # Seren's camp
        d.polygon([(x - 17, 52), (x - 2, 29), (x + 14, 52)], fill=(94, 80, 168))
        d.polygon([(x - 17, 52), (x - 2, 29), (x - 6, 52)], fill=(132, 118, 206))
        s.glow += [("poly", [(x - 4, 52), (x - 2, 34), (x + 6, 52)], (255, 200, 108), True), ("poly", [(x - 2, 52), (x - 1, 41), (x + 3, 52)], (255, 240, 180), True)]
        s.lamp(x, 47, 34, WARM, .9, False, True)
        for a, b in ((-10, 47), (-7, 42), (-4, 36)):
            d.point((x + a, b), fill=(255, 236, 160))
        X = x + 33  # her telescope, trained on the hole
        for z in (-5, 0, 5):
            d.line((X, 41, X + z, 53), fill=(146, 104, 74))
        for i in range(17):
            w = 1 + (i > 5) + (i > 11)
            d.line((X - 6 + i, 43 - i * .62 - w / 2, X - 6 + i, 43 - i * .62 + w / 2), fill=(228, 180, 88) if i not in (5, 11) else (142, 98, 52))
        s.glow.append(("p", (X + 11, 32), (210, 244, 255), True))
    s.home = []
    for i, (a, y, z) in enumerate(((-64, 52, .8), (64, 53, 1), (118, 52, .7), (152, 55, 1.1), (-190, 54, 1), (212, 53, .8), (-86, 60, .6), (30, 51, .5))):  # pieces of the Anchor
        for x in spread(CX + a):
            R = min(spread(CX + RX), key=lambda q: abs(q - x))
            way = max(-1, min(1, (R - x) / 60))
            d.ellipse((x - 11 * z, y - 2, x + 11 * z, y + 3), fill=(46, 38, 86))
            d.arc((x - 11 * z, y - 2, x + 11 * z, y + 3), 180, 360, fill=(156, 142, 214))
            k = .92 + .08 * sin(t * 2 + i * .23)
            for o, w, h, l in ((-7, 4, 9, -.35), (7, 4, 8, .4), (-3, 5, 15, -.12), (4, 5, 12, .22), (0, 6, 20, 0)):
                blade(None, x + o * z, y + 1, w * z, h * z, (way * .35 + l) * h * z, k, s.glow)
            s.lamp(x, y - 8, 30 * z, GOLD, .95, False, True)
            for j in range(5):  # dust going home
                q = (t + j * .2 + i * .13) % 1
                X = x + (R - x) * (q * .45 + .55 * q * q) + 2 * sin(q * 2 + j * .3) * (1 - q)
                Y = y - 16 * z + (RY - y + 16 * z) * q
                if q < .9:
                    s.glow.append(("p", (X, Y), ((255, 244, 200), (255, 216, 130), (206, 196, 255))[int(q * 3)], True))
    s.post = lambda rgb: mist(rgb, t, 48, (170, 150, 230), .18, 6)


# ---------------------------------------------------------------- the light

# step -> its place, and the light on it (None: the hour's, farm_strip.LOOKS)
STEPS = {"quest_wade_reeds": (reeds, (.92, .98, .96)), "quest_slip_past": (lighthouse, (.66, .78, .80)), "quest_follow_feathers": (feathers, None),
         "quest_stake_out": (coop, (.62, .68, .92)), "quest_mine_starstone": (starstone, (.70, .68, .92))}
MINED = ("quest_mine_starstone",)  # Mining's: MineStrip.cs


def frame(step, look, t):
    return paint(step, STEPS[step], look, t)


def paint(name, place, look, t):
    """The whole strip at t (0-1 round its loop); see-through where the hour's own sky shows. place: (its drawing, the light
    on it or None) as in STEPS (also Divination's: divine_strip.py)."""
    fn, amb = place
    s = ts.Scene(t)
    s.sky, s.post, s.pending = None, None, []
    fn(s, random.Random(name))
    light = np.ones((H, W, 3)) * np.array(amb if amb else fs.LOOKS[look][1])
    if amb is None:
        _, _, (sx, sc, strength), _ = fs.LOOKS[look]
        light = light + np.array(sc) * strength * np.clip(1 - fs._dist(sx, 26, 1.6) / 420, 0, 1)[..., None]
    for x, y, r, c, k, _, _ in s.lamps:
        g = np.clip(1 - fs._dist(x, y) / r, 0, 1)
        p = np.clip(1 - fs._dist(x, G + 6, 3.2) / (r * 1.1), 0, 1) * (.5 if y > 30 else .3)
        light = light + np.array(c) * (k * (1.15 * g * g + .8 * p * p))[..., None]
    a = np.asarray(s.im).astype(np.float64)
    solid = a[..., 3] > 0
    rgb = np.where(solid[..., None], a[..., :3] * light, s.sky if s.sky is not None else 0.0)
    if s.post:
        rgb = s.post(rgb)
    if s.glow:
        l = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(l)
        shapes = {"e": d.ellipse, "r": d.rectangle, "p": d.point, "l": d.line, "poly": d.polygon}
        for kind, p, c, _ in s.glow:
            shapes[kind](p, fill=c)
        halo = np.asarray(l.convert("RGBa").filter(ImageFilter.GaussianBlur(3.4))).astype(np.float64)[..., :3]
        rgb = rgb + halo * .8
        g = np.asarray(l).astype(np.float64)
        rgb = np.where(g[..., 3:] > 0, g[..., :3], rgb)
    out = np.dstack([fs._dither(rgb), np.full((H, W), 255, np.uint8)])
    if amb is None:
        out[~solid] = 0
    else:  # its whole width, opaque
        assert s.sky is not None or solid.all(), name + ": a place that is always at night draws its own sky"
    return out


def _loops(name, step, look, places=STEPS):
    """A place as its first frame without what moves, and a loop per box of what does (as thief_strip.fx)."""
    from .farm_chores import _boxes
    fr = np.stack([paint(step, places[step], look, i / FRAMES) for i in range(FRAMES)])
    still, loops = fr[0].copy(), []
    for i, (a, b, c, d) in enumerate(_boxes((fr != fr[0]).any(axis=(0, 3)))):
        loops.append(("%s_%d" % (name, i), a, b, FPS, [Image.fromarray(f[b:d, a:c].copy(), "RGBA") for f in fr]))
        still[b:d, a:c] = 0  # only the loops draw where it moves
    return Image.fromarray(fr[0].copy(), "RGBA"), Image.fromarray(still, "RGBA"), loops


def fx(steps):
    """Spec name -> its BackdropFx content (backdrops.py draws one per job); Mining's still goes in Art/MineStrip on the way."""
    out = {}
    for step in steps:
        if step in MINED:
            first, _, loops = _loops("minestrip_" + step, step, "night")
            first.convert("RGB").quantize(128, dither=Image.Dither.NONE).convert("RGB").save(os.path.join(ART, "MineStrip", step + ".png"), optimize=True)
            out["minestrip_" + step] = {"scene_w": W, "scene_h": H, "loops": loops}
            continue
        for look in fs.LOOKS:
            if STEPS[step][1] is None or look == "night":
                spec = _strip(step, look, STEPS)
            out["farmstrip_%s_living_%s" % (step, look)] = dict(spec)
    return out


def _strip(step, look, places):
    """A place's BackdropFx content in one look; an always-night place is one picture, whatever the hour."""
    name = "farmstrip_%s" % step + ("_" + look if places[step][1] is None else "")
    _, still, loops = _loops(name, step, look, places)
    return {"scene_w": W, "scene_h": H, "loops": [(name, 0, 0, FPS, [still])] + loops}


def strips(places):
    """Another skill's places drawn with this kit (id -> its drawing and light), as fx()."""
    out = {}
    for p in places:
        for look in fs.LOOKS:
            if places[p][1] is None or look == "night":
                spec = _strip(p, look, places)
            out["farmstrip_%s_living_%s" % (p, look)] = dict(spec)
    return out
