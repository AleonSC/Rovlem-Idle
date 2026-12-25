"""Fishing in the strip over the list (WorkScene.cs strip mode; mockups/fishing-strip): the farm strips' look, each spot a
living water at 2x that mirrors its own shore and sky, in the game's own time of day.

fx(): each spot per look, "farmstrip_<spot>_living_<look>" (BackdropFx, cross-faded by LivingLooks): a still, the water as
one loop, small loops where the shore moves (falls, sails, gulls) and tiles of fireflies. The sky behind is FarmStripSky.cs.
The anglers and their catch are fish_poses.py. A new spot needs a row in SPOTS and its place in far() and on()
(CONTENT_RULES.md).
Only + - * / sqrt floor on numpy arrays (sines from a table), python's math for the rest, so the art check matches on any CPU."""
import math
import random
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw

from . import farm_strip as fs
from . import wood_strip as ws
from .chore_poses import shade

W, H, TAU = fs.W, fs.H, math.tau
CX = W // 2
WL, BANK = 36, 57  # the waterline, the near bank's edge
FRAMES, FPS = 24, 6  # 4 s, LivingLooks' clock
TILE = 640  # the place repeats past this on the widest screens
SINE = np.array([math.sin(i * math.tau / 4096) for i in range(4096)])


def sn(a):
    """The sine of an array, the same on any CPU."""
    return SINE[np.floor(np.asarray(a) * (4096 / math.tau)).astype(np.int64) % 4096]


def both(rows):
    """Things placed across the middle, and again past its edges."""
    return [(x + s,) + tuple(q) for s in (0, TILE, -TILE) for x, *q in rows if -W / 2 - 100 < x + s < W / 2]


def hx(s):
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def S(top, deep, bank, ridge, **k):
    d = dict(top=hx(top), deep=hx(deep), bank=bank, ridge=hx(ridge), flow=0, chop=.5, mirror=.55, mist=0,
             glint=(255, 255, 255), sky=(1, 1, 1), shadow=1, dim=1.0)
    d.update(k)
    return d


SPOTS = {
    "spot_shrimp": S("8cd8d0", "3c9cb0", "sand", "8cb4c0", chop=.7, shadow=0),
    "spot_perch": S("7cb48c", "3c7460", "grass", "7ca87c", chop=.15, mirror=.7),
    "spot_trout": S("84ccd4", "3c849c", "grass", "7cac84", flow=3, chop=.6, mirror=.35),
    "spot_mackerel": S("5cacd8", "245c98", "sand", "88b0cc", chop=1.1, mirror=.4, shadow=4),
    "spot_salmon": S("90ccd8", "4488a0", "rock", "709884", flow=5, chop=1.0, mirror=.25),
    "spot_pike": S("94b478", "485c40", "grass", "94ac7c", chop=.15, mist=.4, mirror=.65),
    "spot_mirror_deeps": S("6c9cc8", "1c3868", "rock", "7c98bc", chop=.05, mirror=.88, shadow=2),
    "spot_sea_bass": S("5c98a8", "245468", "rock", "8ca4b0", chop=1.3, mirror=.35),
    "spot_clam_bed": S("84d8c8", "2c8498", "sand", "9cb8bc", chop=.6, mirror=.4),
    "spot_catfish": S("a89464", "54482c", "mud", "788c5c", chop=.2, mirror=.5, shadow=2, mist=.2),
    "spot_glimmerfin": S("6ce0dc", "2888a8", "grass", "80b898", chop=.15, glint=(255, 232, 128), mirror=.55),
    "spot_ferry_landing": S("68a4b8", "2c5c74", "plank", "80a094", chop=.5),
    "spot_sturgeon": S("5c8c98", "1c4050", "rock", "74888c", flow=1, chop=.4, shadow=2, mist=.15),
    "spot_moonray": S("a8c8f0", "5c7cc0", "pale", "a4b0d8", chop=.4, glint=(232, 240, 255), shadow=3),
    "spot_sturgeon_falls": S("a4d8e0", "4c90a4", "rock", "6c8c80", flow=2, chop=1.2, mirror=.2, mist=.55),
    "spot_anglerfish": S("284858", "040c18", "black", "3c4c5c", chop=.5, glint=(200, 255, 150), sky=(.55, .62, .7), mirror=.3,
                         mist=.25, dim=.8, shadow=2),
    "spot_leviathan_pool": S("584888", "100820", "black", "5c4c80", chop=.4, glint=(224, 180, 255), sky=(.72, .58, .92), mirror=.45,
                             mist=.35, dim=.85, shadow=0),
}
YY, XX = fs.YY, fs.XX


# ---------------------------------------------------------------- props

def stone(d, x, y, w, h, c):
    """A boulder, its foot at y."""
    d.polygon([(x, y), (x + w * .1, y - h * .6), (x + w * .35, y - h), (x + w * .7, y - h * .85), (x + w, y - h * .2), (x + w, y)], fill=c)
    d.polygon([(x + w * .1, y - h * .6), (x + w * .35, y - h), (x + w * .6, y - h * .9), (x + w * .4, y - h * .5)], fill=shade(c, 1.28))
    d.polygon([(x + w * .72, y - h * .8), (x + w, y - h * .2), (x + w, y), (x + w * .7, y)], fill=shade(c, .7))


def ring(d, x, y, r, c=(236, 248, 250)):
    if r > 0:
        d.arc((x - r, y - r * .35, x + r, y + r * .35), 0, 360, fill=c)


def boat(d, x, y, c, sail=None, sw=0):
    """A hull floating at y; a sail in two colours."""
    d.polygon([(x, y - 5), (x + 26, y - 5), (x + 22, y), (x + 4, y)], fill=c)
    d.line((x, y - 5, x + 26, y - 5), fill=shade(c, 1.4))
    d.line((x + 3, y - 2, x + 23, y - 2), fill=shade(c, .7))
    if sail:
        d.line((x + 12, y - 5, x + 12, y - 27), fill=(92, 64, 46))
        d.polygon([(x + 13, y - 26), (x + 24 + sw, y - 8), (x + 13, y - 8)], fill=sail)
        d.polygon([(x + 11, y - 23), (x + 4 + sw, y - 8), (x + 11, y - 8)], fill=shade(sail, .86))
        d.line((x + 13, y - 14, x + 20 + sw, y - 14), fill=shade(sail, .7))


def gull(d, x, y, t):
    k = round(1.4 * math.sin(t * TAU * 2 + x))
    d.line((x - 3, y - k, x, y), fill=(250, 250, 246))
    d.line((x, y, x + 3, y - k), fill=(232, 236, 238))


def reeds(d, x, y, n, t, h=15, c=(116, 146, 72), head=True):
    for i in range(n):
        q, hh = x + i * 2 + i % 2, h - (i * 5) % 7
        s = 1 if math.sin(t * TAU + (x + i) * .4) > .2 else 0
        d.line((q, y, q + s, y - hh), fill=shade(c, (.8, 1, 1.2)[i % 3]))
        if head and i % 3 == 0:
            d.rectangle((q + s, y - hh - 3, q + s + 1, y - hh), fill=(122, 80, 48))


def lilies(d, x, y, n, r):
    for i in range(n):
        q, w = x + i * 9 + r.randint(-2, 2), r.randint(4, 7)
        v = y + r.randint(-3, 3)
        d.ellipse((q, v, q + w, v + 2), fill=(88, 156, 78))
        d.line((q + 1, v, q + w - 2, v), fill=(136, 196, 98))
        if i % 3 == 1:
            d.rectangle((q + 2, v - 2, q + 3, v - 1), fill=(250, 190, 210))


def duck(d, x, y, c=(142, 104, 70), head=(48, 116, 84)):
    d.rectangle((x, y - 3, x + 7, y - 1), fill=c)
    d.point((x - 1, y - 4), fill=c)
    d.rectangle((x + 6, y - 6, x + 8, y - 3), fill=head)
    d.line((x + 9, y - 4, x + 10, y - 4), fill=(238, 176, 64))
    d.line((x - 2, y, x + 9, y), fill=(226, 240, 240))


def falls(d, x, y0, y1, w, t, seed=1, c=(206, 236, 244)):
    """Falling water, streaks running down it, foam at the foot."""
    r = random.Random(seed)
    d.rectangle((x, y0, x + w, y1), fill=shade(c, .82))
    for q in range(w + 1):
        k, ph = r.random(), r.random()
        for j in range(3):
            y = y0 + ((ph + j / 3 + t * 2) % 1) * (y1 - y0)
            d.line((x + q, y, x + q, min(y1, y + 4 + k * 8)), fill=(250, 254, 255) if k > .5 else c)
    for i in range(w // 2 + 3):
        q = x - 3 + i * 2 + r.randint(0, 1)
        z = 1 + round(1.4 * abs(math.sin(TAU * (t * 2 + i * .29))))
        d.ellipse((q, y1 - z, q + 4, y1 + 2), fill=(244, 252, 254))


def leap(d, x, y, t, c, belly, k=1.0):
    """A fish jumping: t 0..1 over its arc."""
    if t < 1:
        X, Y, up = x + 16 * t * k, y - 13 * k * math.sin(math.pi * t), math.cos(math.pi * t)
        dy = -up * 3
        d.line((X - 4, Y - dy, X + 4, Y + dy), fill=c, width=3)
        d.line((X - 3, Y - dy + 1, X + 3, Y + dy + 1), fill=belly)
        d.line((X - 6, Y - dy * 1.4 - 1, X - 5, Y - dy * 1.4 + 2), fill=c)
        ring(d, x if t < .5 else x + 16 * k, y, 3 + t % .5 * 8)


def clam(d, x, y, r, k):
    """A great clam on its rock, k open (0-1), its golden beard over the edge."""
    up = 2 + round(k * 4)
    d.pieslice((x - r, y - r * .8 - up, x + r, y + r * .8 - up), 180, 360, fill=(214, 196, 184))
    d.arc((x - r, y - r * .8 - up, x + r, y + r * .8 - up), 200, 300, fill=(250, 240, 228))
    for q in (-.55, -.18, .2, .56):
        d.line((x + r * q * .6, y - up, x + r * q, y - up - r * .55), fill=(174, 150, 148))
    d.rectangle((x - r + 1, y - up, x + r - 1, y), fill=(120, 56, 112))
    d.line((x - r + 2, y - 1, x + r - 2, y - 1), fill=(228, 128, 180))
    if k > .45:
        d.rectangle((x - 1, y - 3, x + 1, y - 1), fill=(255, 250, 240))
    d.pieslice((x - r, y - r * .6, x + r, y + r * .6), 0, 180, fill=(188, 166, 158))
    for q in (-.5, 0, .5):
        d.line((x + r * q, y + 1, x + r * q * .6, y + r * .5), fill=(150, 126, 128))
    for q in (-2, 0, 2):
        d.line((x + q, y + r * .4, x + q * 1.6, y + r * .4 + 5), fill=(240, 186, 70) if q else (255, 226, 130))


def pines(d, r, x0, x1, base, lo, hi):
    for x in range(x0, x1, 6):
        fs.pine(d, x + r.randint(-2, 2), base + r.randint(-1, 1), r.randint(lo, hi))


def wood(im, tid, xs, h=30, base=WL + 1):
    for i, (x,) in enumerate(both([(x,) for x in xs])):
        a, half = ws.tree(tid, h + (i * 7) % 9, i % 6, 3)
        if 0 <= CX + x - half < W:
            im.alpha_composite(a, (CX + x - half, max(0, base - a.height)))


def bush(d, xs, c, base=WL):
    r = random.Random(5)
    for x, in both([(x,) for x in xs]):
        for _ in range(4):
            q, w = CX + x + r.randint(-9, 9), r.randint(5, 9)
            d.ellipse((q - w, base - w, q + w, base + w), fill=shade(c, r.choice((.8, 1, 1.18))))
    d.rectangle((0, base + 1, W, H), fill=(0, 0, 0, 0))


# ---------------------------------------------------------------- each spot's own water: far (the shore, mirrored) and on it

def far(sid, im, t):
    d, r = ImageDraw.Draw(im), random.Random(sid)
    c = SPOTS[sid]["ridge"]
    sea = sid in ("spot_shrimp", "spot_mackerel", "spot_sea_bass", "spot_clam_bed", "spot_moonray", "spot_anglerfish")
    if sid == "spot_mirror_deeps":  # snowy peaks
        for x, hh, w in both(((-270, 26, 60), (-190, 33, 70), (-96, 24, 54), (-10, 30, 64), (74, 34, 74), (170, 25, 56), (256, 31, 70), (340, 24, 60))):
            x += CX
            d.polygon([(x - w, WL), (x, WL - hh), (x + w, WL)], fill=c)
            d.polygon([(x, WL - hh), (x + w, WL), (x + w * .15, WL)], fill=shade(c, .74))
            d.polygon([(x, WL - hh), (x - w * .3, WL - hh * .7), (x - w * .12, WL - hh * .74), (x, WL - hh * .6), (x + w * .14, WL - hh * .76), (x + w * .3, WL - hh * .7)], fill=(240, 246, 252))
        pines(d, r, 0, W, WL, 6, 12)
    elif sea:
        k = 7 if sid == "spot_anglerfish" else 3
        for x in range(W):  # a low coast far off
            z = max(0, 5 * math.sin(x / 90 + len(sid)) + 2 * math.sin(x / 23) - 1)
            d.line((x, WL - z * (1.6 if k == 7 else 1), x, WL), fill=c)
    else:
        for x in range(W):
            d.line((x, int(fs.HILL_Y(x + len(sid) * 70)) - 4, x, WL), fill=c)
        for x in range(0, W, 7):  # a line of far trees
            fs.tree(d, r, x + r.randint(-2, 2), WL - 2, r.randint(3, 5), [shade(c, k) for k in (.72, .84, .96)])
        for x in range(W):  # their undergrowth
            d.line((x, WL - 4 - round(1.5 * math.sin(x / 5) + math.sin(x / 2.3)), x, WL), fill=shade(c, .7))
    X = lambda *q: [CX + v for v, in both([(v,) for v in q])]
    if sid == "spot_shrimp":  # a fishing village's huts on stilts
        for x in X(-262, -20, 150):
            for j, (q, hh, col) in enumerate(((0, 13, (196, 116, 92)), (22, 16, (112, 158, 176)), (45, 12, (222, 194, 132)))):
                d.rectangle((x + q, WL - 5 - hh, x + q + 17, WL - 5), fill=col)
                d.polygon([(x + q - 2, WL - 5 - hh), (x + q + 8, WL - 13 - hh), (x + q + 19, WL - 5 - hh)], fill=(96, 66, 58))
                d.rectangle((x + q + 6, WL - 2 - hh + 2, x + q + 10, WL - 10), fill=(255, 210, 116))
                for p in (2, 15):
                    d.line((x + q + p, WL - 5, x + q + p, WL + 1), fill=(88, 64, 50))
            d.line((x - 4, WL - 5, x + 66, WL - 5), fill=(142, 106, 76))
    elif sid == "spot_perch":
        wood(im, "tree_willow", (-280, -205, -40, 30, 140, 262), 33)
        bush(d, (-240, -120, -10, 90, 200, 300), (98, 142, 72))
    elif sid == "spot_trout":
        wood(im, "tree_oak", (-290, -120, 28, 98, 292), 30)
        wood(im, "tree_birch", (-250, -160, -20, 130, 252), 30)
        for x in X(-226, 176):  # a stone bridge
            d.rectangle((x, WL - 14, x + 58, WL), fill=(150, 146, 136))
            d.line((x - 3, WL - 15, x + 61, WL - 15), fill=(188, 184, 172))
            for q in range(3, 58, 8):
                d.point([(x + q, WL - 11), (x + q + 3, WL - 6)], fill=(116, 112, 106))
            d.pieslice((x + 14, WL - 11, x + 44, WL + 15), 180, 360, fill=(84, 108, 104))
    elif sid == "spot_mackerel":
        for i, (x, s) in enumerate(both(((-250, (240, 232, 212)), (-20, (206, 84, 70)), (90, (240, 232, 212)), (236, (232, 178, 84))))):
            boat(d, CX + x + round(2 * math.sin(t * TAU + i)), WL + 1, (112, 72, 50), s, round(math.sin(t * TAU + i)))
        for i in range(18):
            gull(d, CX - 470 + i * 53 + round(8 * math.sin(t * TAU + i)), 9 + i * 7 % 17, t)
    elif sid == "spot_salmon":
        pines(d, r, 0, W, WL, 16, 27)
        for x in X(-236, 20, 190):  # the river coming down in steps
            for q, y0, w in ((8, 15, 30), (0, 25, 48)):
                stone(d, x + q - 11, y0 + 11, 14, 12, (124, 128, 126))
                stone(d, x + q + w - 2, y0 + 11, 15, 13, (112, 116, 116))
                falls(d, x + q, y0, y0 + 11, w, t, x + q)
    elif sid == "spot_pike":
        for x in range(-6, W, 9):
            reeds(d, x + r.randint(-2, 2), WL + 1, 5, t, r.randint(10, 24), (138, 152, 84))
    elif sid == "spot_sea_bass":
        for x, w, hh in both(((-262, 40, 24), (-226, 24, 14), (-34, 30, 20), (142, 28, 26), (262, 38, 20))):  # sea stacks
            stone(d, CX + x, WL + 1, w, hh, (84, 90, 100))
        for x in X(-150, 196):  # the light
            stone(d, x - 14, WL + 1, 38, 10, (84, 90, 100))
            for j in range(4):
                d.rectangle((x, WL - 25 + j * 4, x + 8, WL - 22 + j * 4), fill=(236, 232, 222) if j % 2 else (196, 72, 62))
            d.rectangle((x + 1, WL - 31, x + 7, WL - 26), fill=(255, 210, 116))
            d.polygon([(x - 1, WL - 31), (x + 4, WL - 35), (x + 9, WL - 31)], fill=(84, 54, 52))
        for i in range(11):
            gull(d, CX - 470 + i * 91 + round(6 * math.sin(t * TAU + i)), 7 + i * 5 % 13, t)
    elif sid == "spot_clam_bed":
        for x, w, hh in both(((-300, 92, 23), (-150, 60, 15), (24, 104, 26), (196, 70, 18))):  # chalk cliffs, grass on top
            X0 = CX + x
            top = [(X0 + w * k / 8, WL - hh * (.55 + .45 * math.sin(math.pi * k / 8)) - (k * 3 + w) % 3) for k in range(9)]
            d.polygon([(X0 - 4, WL + 1)] + top + [(X0 + w + 6, WL + 1)], fill=(226, 222, 208))
            d.polygon([top[5], top[6], top[7], top[8], (X0 + w + 6, WL + 1), (X0 + w * .62, WL + 1)], fill=(190, 190, 188))
            for q in range(5, w - 4, 7):
                d.line((X0 + q, WL - hh * .42 - q % 4, X0 + q + 1, WL - 1 - q % 5), fill=(204, 200, 190))
            d.line(top, fill=(116, 166, 82), width=2)
            d.line([(a, b - 1) for a, b in top], fill=(158, 200, 100))
        for i in range(9):
            gull(d, CX - 440 + i * 103 + round(7 * math.sin(t * TAU + i)), 6 + i * 5 % 11, t)
    elif sid == "spot_catfish":
        wood(im, "tree_willow", (-292, -106, 116, 300), 35)
        for x in X(-222, 10, 196):  # a great tree's roots down the bank, moss hanging off its boughs
            d.polygon([(x + 12, WL - 36), (x + 34, WL - 36), (x + 40, WL + 1), (x + 4, WL + 1)], fill=(92, 68, 46))
            d.line((x + 14, WL - 36, x + 9, WL), fill=(128, 98, 66), width=2)
            for q, w in ((-26, 3), (-12, 2), (52, 3), (66, 2)):
                d.line((x + 22, WL - 14, x + q + 6, WL - 9, x + q, WL + 1), fill=(92, 68, 46), width=w)
            d.ellipse((x + 14, WL - 9, x + 30, WL + 8), fill=(34, 26, 22))
            for q in range(-34, 80, 4):
                hh = 5 + (q * 7) % 11
                d.line((x + q, 0, x + q + (1 if math.sin(t * TAU + q) > .3 else 0), hh), fill=(122, 142, 88))
            d.rectangle((x - 36, 0, x + 82, 2), fill=(84, 104, 58))
    elif sid == "spot_glimmerfin":
        wood(im, "tree_birch", (-290, -110, -64, 88, 128, 298), 33)
        for x in X(-222, 182):  # a little fall into the pool
            stone(d, x - 24, WL + 1, 38, 25, (124, 134, 130))
            stone(d, x + 16, WL + 1, 38, 22, (112, 122, 122))
            falls(d, x + 9, WL - 22, WL, 10, t, 3, (190, 244, 244))
            for q in range(-22, 50, 6):
                d.line((x + q, WL - 14 - q % 5, x + q, WL - 8), fill=(104, 164, 92))
        bush(d, (-150, -20, 20, 62, 250), (98, 160, 92))
        for q in range(-W // 2, W // 2, 17):
            d.rectangle((CX + q, WL - 4 - q % 4, CX + q + 1, WL - 3 - q % 4), fill=[(250, 214, 110), (240, 150, 190), (250, 250, 240)][q % 3])
    elif sid == "spot_ferry_landing":
        wood(im, "tree_normal", (-296, -120, 100, 300), 28)
        for x in X(-240, 150):  # the ferry house on its jetty
            d.rectangle((x, WL - 19, x + 32, WL - 3), fill=(152, 104, 70))
            for y in range(WL - 17, WL - 3, 3):
                d.line((x, y, x + 32, y), fill=(124, 82, 56))
            d.polygon([(x - 4, WL - 19), (x + 5, WL - 29), (x + 27, WL - 29), (x + 36, WL - 19)], fill=(108, 58, 52))
            d.rectangle((x + 19, WL - 15, x + 26, WL - 9), fill=(255, 210, 116))
            d.rectangle((x + 5, WL - 14, x + 12, WL - 3), fill=(74, 50, 40))
            d.rectangle((x - 8, WL - 3, x + 90, WL - 1), fill=(170, 126, 86))
            for q in range(-6, 90, 12):
                d.line((x + q, WL - 1, x + q, WL + 3), fill=(92, 66, 50))
            for q in (46, 84):
                d.line((x + q, WL - 3, x + q, WL - 15), fill=(82, 60, 50))
                d.rectangle((x + q - 1, WL - 18, x + q + 1, WL - 15), fill=(255, 210, 116))
            for q in (56, 63):
                d.rectangle((x + q, WL - 9, x + q + 6, WL - 4), fill=(190, 144, 92))
    elif sid == "spot_sturgeon":
        for x, w, hh in both(((-330, 88, 34), (-212, 70, 29), (-84, 52, 21), (70, 58, 24), (146, 84, 34), (262, 90, 31))):  # the gorge
            X0 = CX + x
            d.polygon([(X0, WL + 1), (X0 + 5, WL - hh), (X0 + w - 9, WL - hh + 3), (X0 + w, WL + 1)], fill=(120, 124, 122))
            for y in range(WL - hh + 4, WL, 5):
                d.line((X0 + 3, y, X0 + w - 5, y + 1), fill=(98, 102, 104))
            d.polygon([(X0 + w * .7, WL - hh + 2), (X0 + w - 9, WL - hh + 3), (X0 + w, WL + 1), (X0 + w * .8, WL + 1)], fill=(90, 94, 98))
            d.line((X0 + 5, WL - hh, X0 + w - 9, WL - hh + 2), fill=(112, 148, 88), width=2)
        for x in X(-168, 186):  # the old fort watching the river
            y = WL - 24
            d.rectangle((x, y - 9, x + 22, y + 1), fill=(152, 148, 142))
            d.rectangle((x + 16, y - 15 + 5, x + 24, y + 1), fill=(168, 164, 156))
            for q in range(0, 24, 4):
                d.rectangle((x + q, y - 11, x + q + 1, y - 9), fill=(168, 164, 156))
            d.rectangle((x + 7, y - 6, x + 9, y - 3), fill=(255, 210, 116))
    elif sid == "spot_moonray":
        for x, w, hh in both(((-250, 46, 24), (-44, 38, 19), (156, 52, 26), (286, 40, 20))):  # pale sea arches
            X0 = CX + x
            d.polygon([(X0, WL + 1), (X0 + 3, WL - hh), (X0 + w - 4, WL - hh + 3), (X0 + w, WL + 1)], fill=(190, 194, 220))
            d.line((X0 + 3, WL - hh, X0 + w - 4, WL - hh + 3), fill=(230, 234, 250))
            d.line((X0 + w - 4, WL - hh + 3, X0 + w, WL), fill=(150, 154, 190), width=2)
            d.pieslice((X0 + 11, WL - hh + 8, X0 + w - 13, WL + hh - 8), 180, 360, fill=(0, 0, 0, 0))
    elif sid == "spot_sturgeon_falls":
        d.rectangle((0, 10, W, WL), fill=(98, 110, 108))
        for x in range(0, W, 13):
            stone(d, x + r.randint(-3, 3), 14 + r.randint(0, 22), 17, r.randint(10, 15), shade((112, 124, 120), r.uniform(.8, 1.12)))
        for x in range(0, W, 9):
            fs.tree(d, r, x, 12, r.randint(3, 6), [(52, 90, 66), (72, 116, 76), (104, 150, 90)])
        for i, (x, w) in enumerate(both(((-298, 52), (-222, 26), (-150, 30), (0, 74), (92, 24), (156, 68), (268, 40)))):
            falls(d, CX + x, 9, WL, w, t, i)
    elif sid == "spot_anglerfish":
        for x in range(-10, W, 15):  # jagged teeth of rock round the chasm
            hh = 6 + int(20 * abs(math.sin(x / 71)) ** 1.5 + r.randint(0, 6))
            q, w = x + r.randint(-3, 3), r.randint(16, 24)
            tip = q + w * r.uniform(.25, .6)
            d.polygon([(q, WL + 1), (q + w * .2, WL - hh * .55), (tip, WL - hh), (q + w * .75, WL - hh * .5), (q + w, WL + 1)], fill=(50, 60, 76))
            d.polygon([(q + w * .2, WL - hh * .55), (tip, WL - hh), (tip + 1, WL - hh * .3)], fill=(88, 104, 124))
            d.polygon([(tip, WL - hh), (q + w * .75, WL - hh * .5), (q + w, WL + 1), (tip + 2, WL + 1)], fill=(32, 40, 54))
    elif sid == "spot_leviathan_pool":
        for x in X(-290, -150, 60, 214):  # the ribs of the last one
            for j in range(5):
                q, hh = x + j * 14, 18 + 9 * math.sin(math.pi * (j + .5) / 5)
                pts = [(q + 7 * math.sin(k / 8 * 1.9), WL - hh * k / 8) for k in range(9)]
                d.line(pts, fill=(196, 184, 204), width=3)
                d.line([(a + 1, b) for a, b in pts], fill=(146, 132, 166))
        for x in range(0, W, 26):
            stone(d, x + r.randint(-6, 6), WL + 1, 22, r.randint(5, 11), (66, 54, 92))


def on(sid, im, t):
    """What floats, swims and stands in the water in front of the shore."""
    mid = Image.new("RGBA", (W, H))
    _on(sid, mid, t)
    for s in (TILE, -TILE, 0):
        im.alpha_composite(mid.crop((max(0, -s), 0, min(W, W - s), H)), (max(0, s), 0))


def _on(sid, im, t):
    d, r = ImageDraw.Draw(im), random.Random(sid + "on")
    X = lambda *q: [CX + v for v in q]
    bob = lambda i: round(math.sin(t * TAU + i))
    if sid == "spot_shrimp":
        for i, x in enumerate(X(-172, 60, 262)):
            boat(d, x, 47 + bob(i), ((176, 76, 62), (76, 122, 142), (212, 168, 92))[i])
        for i, x in enumerate(X(-226, -30, 18, 128, 200)):  # pot floats
            d.rectangle((x, 50 + bob(x), x + 2, 52 + bob(x)), fill=(236, 110, 70))
            d.line((x, 51 + bob(x), x + 2, 51 + bob(x)), fill=(250, 244, 230))
        for x in X(-120, 226):
            d.rectangle((x, 47, x + 1, 54), fill=(92, 68, 54))
            gull(d, x, 46, 0)
    elif sid == "spot_perch":
        for x in X(-262, -20, 96, 214):
            lilies(d, x, 49, 6, r)
        for i, x in enumerate(X(-196, -180, 60, 176, 190)):
            duck(d, x + round(5 * math.sin(t * TAU + i // 2)), 44 + i % 2 * 3, *(((142, 104, 70), (48, 116, 84)) if i % 2 == 0 else ((168, 136, 98), (150, 116, 82))))
        for x in X(-300, -130, 30, 150, 282):
            reeds(d, x, 57, 7, t)
    elif sid == "spot_trout":
        for x, y, w in ((-270, 48, 15), (-196, 54, 12), (-22, 47, 18), (26, 54, 12), (86, 49, 14), (152, 53, 17), (244, 47, 14)):
            stone(d, CX + x, y, w, 6, (142, 146, 142))
            d.line((CX + x - 3, y, CX + x + w + 5, y), fill=(238, 250, 250))
        for i, x in enumerate(X(-150, 120)):
            leap(d, x, 47, (t * 2 + i * .5) % 1 * 1.6, (96, 124, 74), (226, 212, 160), .8)
    elif sid == "spot_mackerel":
        for i in range(16):  # the shoal boiling at the surface
            q = CX + [-206, 40, 214][i % 3] + (i * 11) % 52
            leap(d, q, 44 + i % 4 * 3, (t * 2 + i * .23) % 1 * 2.2, (58, 116, 150), (240, 248, 252), .55)
    elif sid == "spot_salmon":
        for x, y, w in ((-262, 47, 18), (-140, 52, 16), (80, 48, 20), (170, 54, 14), (262, 47, 18)):
            stone(d, CX + x, y, w, 8, (122, 126, 124))
            d.line((CX + x - 4, y, CX + x + w + 8, y), fill=(244, 252, 252))
        for i, x in enumerate(X(-218, 30, 44, 204)):
            leap(d, x, 45, (t * 2 + i * .37) % 1 * 1.5, (150, 156, 166), (240, 132, 100), 1.2)
        for x in X(-134, 90):  # a bear with the same idea
            stone(d, x - 5, 49, 28, 7, (112, 116, 114))
            d.ellipse((x, 32, x + 16, 43), fill=(112, 76, 52))
            d.rectangle((x + 12, 31 + (bob(0) > 0), x + 19, 37 + (bob(0) > 0)), fill=(126, 88, 60))
            d.point([(x + 13, 30), (x + 16, 30), (x + 18, 33)], fill=(80, 52, 38))
            d.rectangle((x + 19, 34 + (bob(0) > 0), x + 21, 36 + (bob(0) > 0)), fill=(170, 130, 96))
            for q in (2, 11):
                d.rectangle((x + q, 42, x + q + 3, 45), fill=(92, 62, 44))
    elif sid == "spot_pike":
        for x in X(-300, -248, -130, 34, 86, 148, 236, 290):
            reeds(d, x, 57, 11, t, 20, (128, 152, 74))
        for x in X(-190, 200):  # a heron, just as patient
            for q in (0, 3):
                d.line((x + q, 52, x + q, 43), fill=(214, 168, 90))
            d.ellipse((x - 5, 35, x + 6, 43), fill=(150, 168, 188))
            d.line((x + 5, 37, x + 8, 31, x + 6, 27), fill=(226, 230, 234), width=2)
            d.rectangle((x + 5, 25, x + 8, 27), fill=(238, 240, 242))
            d.line((x + 9, 26, x + 14, 27), fill=(236, 176, 70))
        lilies(d, CX - 80, 47, 5, r)
    elif sid == "spot_mirror_deeps":
        for x, w in ((-252, 26), (106, 30), (270, 22)):
            stone(d, CX + x, 45, w, 7, (112, 122, 138))
            fs.pine(d, CX + x + w // 2, 38, 13)
        for i, x in enumerate(X(-60, 200)):  # sounding buoys from the chart
            d.polygon([(x, 50 + bob(i)), (x + 3, 40 + bob(i)), (x + 6, 50 + bob(i))], fill=(210, 84, 62))
            d.line((x + 1, 46 + bob(i), x + 5, 46 + bob(i)), fill=(246, 240, 226))
            d.point((x + 3, 39 + bob(i)), fill=(255, 210, 116))
    elif sid == "spot_sea_bass":
        for i, (x, y, w, hh) in enumerate(((-292, 50, 34, 13), (-120, 47, 26, 9), (54, 50, 34, 14), (130, 53, 20, 8), (236, 50, 36, 13))):
            stone(d, CX + x, y, w, hh, (74, 80, 92))
            k = (t * 1 + i * .3) % 1  # surf bursting up the rock
            hh2 = 15 * math.sin(math.pi * min(1, k * 1.6))
            for q in range(26):
                a = q / 25
                h2 = hh2 * (1 - (a * 2 - 1) ** 2) * (.6 + .4 * ((q * 7) % 5) / 4)
                if h2 > 1:
                    d.line((CX + x - 7 + a * 20, y, CX + x - 9 + a * 20, y - h2), fill=(240, 250, 252) if q % 3 else (190, 222, 230))
            d.line((CX + x - 8, y, CX + x + w + 7, y), fill=(240, 250, 252))
    elif sid == "spot_clam_bed":
        for x in X(-246, 128):  # beards hung up to dry
            for q in (0, 26, 52):
                d.line((x + q, 53, x + q, 34), fill=(104, 78, 58), width=2)
            d.line((x, 35, x + 53, 35), fill=(224, 204, 160))
            for q in range(4, 52, 6):
                if q % 26 > 2:
                    s, hh = bob(q) * .5, 8 + q % 5
                    d.polygon([(x + q - 2, 36), (x + q + 2, 36), (x + q + 1 + s, 36 + hh), (x + q - 1 + s, 36 + hh)], fill=(232, 178, 66))
                    d.line((x + q - 1, 37, x + q - 1 + s, 35 + hh), fill=(255, 226, 130))
        for i, (x, w) in enumerate(((-306, 30), (-150, 34), (-54, 28), (64, 36), (226, 32), (284, 26))):
            stone(d, CX + x, 54, w, 8, (120, 120, 128))
            clam(d, CX + x + w // 2, 48, 9 + i % 3 * 2, .5 + .5 * math.sin(TAU * (t + i * .29)))
            d.line((CX + x - 4, 54, CX + x + w + 5, 54), fill=(238, 250, 250))
        for i, x in enumerate(X(-104, 18, 200)):  # pot floats
            d.rectangle((x, 46 + bob(i), x + 2, 48 + bob(i)), fill=(236, 110, 70))
            d.line((x, 47 + bob(i), x + 2, 47 + bob(i)), fill=(250, 244, 230))
    elif sid == "spot_catfish":
        for x in X(-250, -20, 160):
            d.line((x, 51, x + 36, 47), fill=(82, 62, 44), width=3)
            d.line((x, 50, x + 34, 46), fill=(126, 100, 68))
            for q in (8, 15):
                d.ellipse((x + q, 43 - q // 8, x + q + 5, 47 - q // 8), fill=(104, 132, 70))  # turtles
                d.point((x + q + 6, 44 - q // 8), fill=(160, 176, 96))
        for i in range(7):
            q, y = CX - 280 + i * 92 + round(9 * math.sin(t * TAU + i)), 30 + (i * 5) % 14 + round(2 * math.sin(t * TAU * 2 + i))
            d.line((q, y, q + 4, y), fill=(80, 196, 200))
            d.point([(q + 1, y - 1), (q + 2, y + 1 if int(t * 24) % 2 else y - 2)], fill=(226, 244, 248))
        for x in X(-300, -150, 86, 270):
            reeds(d, x, 57, 6, t, 12, (122, 126, 68))
    elif sid == "spot_glimmerfin":
        for x in X(-276, 20, 236):
            lilies(d, x, 50, 5, r)
        for i in range(30):  # shimmering like tossed coins
            x, y = CX - 310 + i * 21 + r.randint(-5, 5), r.randint(40, 55)
            if math.sin(TAU * (t * 2 + i * .31)) > .1:
                d.line((x, y, x + 2, y), fill=(255, 226, 110))
                d.point((x + 1, y - 1), fill=(255, 252, 214))
    elif sid == "spot_ferry_landing":
        for i, x in enumerate(X(-90, 40)):
            z = bob(i)
            if i == 0:
                continue
            d.polygon([(x, 41 + z), (x + 66, 41 + z), (x + 60, 50 + z), (x + 6, 50 + z)], fill=(132, 62, 54))  # the ferry
            d.line((x, 41 + z, x + 66, 41 + z), fill=(232, 200, 130))
            d.line((x + 4, 46 + z, x + 62, 46 + z), fill=(96, 42, 42))
            d.rectangle((x + 16, 30 + z, x + 44, 40 + z), fill=(232, 220, 194))
            d.rectangle((x + 13, 27 + z, x + 47, 29 + z), fill=(76, 104, 122))
            for q in (19, 27, 35):
                d.rectangle((x + q, 32 + z, x + q + 4, 36 + z), fill=(255, 210, 116))
            for q, c in ((4, (92, 128, 84)), (9, (170, 98, 70)), (50, (96, 104, 160)), (56, (200, 160, 90))):  # passengers
                d.rectangle((x + q, 36 + z, x + q + 3, 40 + z), fill=c)
                d.rectangle((x + q, 33 + z, x + q + 2, 35 + z), fill=(224, 182, 142))
        for x in X(-190, -40, 160, 232):
            d.rectangle((x, 43, x + 3, 56), fill=(104, 76, 56))
            d.line((x, 43, x + 3, 43), fill=(172, 134, 96))
            d.line((x, 45, x + 3, 45), fill=(222, 198, 150))
    elif sid == "spot_sturgeon":
        for i, x in enumerate(X(-236, 60)):  # a barge going by
            q = x + round(6 * math.sin(t * TAU + i))
            d.polygon([(q, 42), (q + 56, 42), (q + 51, 49), (q + 5, 49)], fill=(88, 66, 54))
            d.line((q, 42, q + 56, 42), fill=(150, 114, 84))
            d.rectangle((q + 6, 34, q + 18, 41), fill=(142, 98, 68))
            d.rectangle((q + 9, 36, q + 12, 39), fill=(255, 210, 116))
            for k in range(4):
                d.ellipse((q + 22 + k * 7, 36, q + 29 + k * 7, 42), fill=(176, 142, 96) if k % 2 else (156, 122, 82))
        for i, x in enumerate(X(-120, 170)):  # an old back rolling over
            k = math.sin(TAU * (t + i * .5))
            if k > 0:
                d.pieslice((x, 52 - 5 * k, x + 30, 52 + 5 * k), 180, 360, fill=(70, 74, 78))
                for q in range(6, 26, 4):
                    d.point((x + q, 51 - 5 * k * math.sin(math.pi * q / 30)), fill=(150, 154, 152))
                d.line((x - 3, 52, x + 33, 52), fill=(214, 234, 236))
    elif sid == "spot_moonray":
        for x in X(-210, 0, 226):  # sand bars with pools
            d.ellipse((x, 47, x + 74, 53), fill=(222, 220, 214))
            d.ellipse((x + 12, 48, x + 40, 51), fill=(152, 186, 232))
            d.line((x + 48, 47, x + 50, 45), fill=(240, 170, 180), width=2)
        for i, (x, y) in enumerate(((-290, 45), (-120, 48), (-60, 43), (100, 44), (170, 52), (290, 47))):  # rays gliding by
            q, w = CX + x + round(12 * math.sin(TAU * (t + i * .2))), round(1.6 * math.sin(TAU * (t * 2 + i * .3)))
            d.polygon([(q, y), (q + 8, y - 3 + w), (q + 16, y), (q + 8, y + 3 - w)], fill=(224, 228, 255))
            d.line((q + 3, y, q + 12, y), fill=(168, 176, 234))
            d.line((q - 7, y, q, y), fill=(200, 206, 248))
    elif sid == "spot_sturgeon_falls":
        for x, y, w in ((-250, 51, 20), (-108, 47, 18), (106, 52, 20), (256, 48, 18)):
            stone(d, CX + x, y, w, 8, (104, 116, 114))
            d.line((CX + x - 4, y, CX + x + w + 6, y), fill=(246, 254, 254))
        for i, x in enumerate(X(-190, 40, 200)):
            leap(d, x, 47, (t * 2 + i * .4) % 1 * 1.7, (92, 94, 96), (222, 214, 196), 1.35)
    elif sid == "spot_anglerfish":
        for i in range(9):  # lures, waiting
            x, y = CX - 296 + i * 74 + round(6 * math.sin(TAU * (t + i * .27))), 42 + (i * 5) % 11
            g = .5 + .5 * math.sin(TAU * (t + i * .37))
            d.ellipse((x - 5, y - 1, x + 5, y + 3), fill=(24, 66, 66))
            d.ellipse((x - 2, y, x + 2, y + 2), fill=tuple(int(a + (b - a) * g) for a, b in zip((90, 150, 80), (226, 255, 176))))
        for x, w in ((-230, 24), (-70, 20), (60, 26), (196, 24)):
            stone(d, CX + x, 55, w, 10, (40, 46, 58))
            d.line((CX + x - 2, 55, CX + x + w + 3, 55), fill=(120, 160, 160))
    elif sid == "spot_leviathan_pool":
        for x0 in X(-236, 60):  # it goes under, and under, and under
            for j, (q, w, hh) in enumerate(((0, 38, 17), (46, 32, 13), (84, 24, 9))):
                k = hh * (.75 + .25 * math.sin(TAU * t - j * 1.1))
                b = (x0 + q, 49 - k, x0 + q + w, 49 + k)
                d.pieslice(b, 180, 360, fill=(36, 88, 104))
                d.arc((b[0] + 1, b[1] + 1, b[2] - 1, b[3]), 190, 300, fill=(104, 186, 184), width=2)
                for p in range(6, w - 5, 4):  # scales
                    d.point([(x0 + q + p, 47), (x0 + q + p + 2, 45)], fill=(22, 60, 78))
                for p in range(4, w - 3, 5):  # its spines
                    z = 49 - k * math.sin(math.acos(max(-1, min(1, (p - w / 2) / (w / 2)))))
                    d.polygon([(x0 + q + p - 2, z + 1), (x0 + q + p + 1, z - 4), (x0 + q + p + 2, z + 1)], fill=(214, 150, 232))
                d.line((x0 + q - 3, 49, x0 + q + w + 3, 49), fill=(226, 214, 250))


@lru_cache(None)
def bank(sid):
    """The near bank everyone stands on."""
    kind, r = SPOTS[sid]["bank"], random.Random(sid + "bank")
    im = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(im)
    top, body, dark = {"sand": ((250, 226, 166), (228, 194, 130), (198, 158, 102)), "grass": ((136, 184, 78), (132, 94, 62), (104, 72, 50)),
                       "rock": ((168, 172, 170), (122, 126, 128), (92, 96, 102)), "mud": ((138, 142, 76), (104, 76, 50), (78, 56, 40)),
                       "pale": ((240, 240, 248), (204, 202, 214), (168, 166, 190)), "black": ((92, 100, 124), (52, 54, 72), (34, 36, 50)),
                       "plank": ((206, 160, 108), (166, 120, 80), (124, 86, 60))}[kind]
    for x in range(W):
        y = BANK if kind == "plank" else BANK + round(1.3 * math.sin(x / 17 + len(sid)) + .9 * math.sin(x / 6))
        d.line((x, y, x, H), fill=body)
        d.line((x, y, x, y + (3 if kind in ("grass", "mud") else 1)), fill=top)
        d.point((x, y + (4 if kind in ("grass", "mud") else 2)), fill=dark)
        if kind in ("grass", "mud") and r.random() < .5:
            d.line((x, y, x, y - r.randint(1, 3)), fill=shade(top, r.choice((.8, 1, 1.15))))
    if kind == "plank":
        for y in (BANK + 5, BANK + 10):
            d.line((0, y, W, y), fill=dark)
        for x in range(0, W, 26):
            d.line((x, BANK + 1, x, H), fill=dark)
            d.point([(x + 2, BANK + 3), (x + 24, BANK + 3), (x + 2, BANK + 8)], fill=(84, 60, 48))
    else:
        for _ in range(420):
            x, y = r.randrange(W), r.randint(BANK + 5, H - 1)
            d.line((x, y, x + r.randint(0, 2), y), fill=r.choice((dark, shade(body, 1.12), shade(body, .88))))
        for _ in range(26):
            x, w = r.randrange(W), r.randint(3, 7)
            stone(d, x, r.randint(BANK + 4, H - 3), w, r.randint(2, 4), shade(body, 1.05) if kind in ("rock", "black") else (166, 158, 146))
    extra = {"sand": [(240, 150, 130), (250, 244, 236)], "pale": [(240, 170, 190), (170, 190, 250)], "grass": [(250, 240, 214), (246, 206, 90), (214, 130, 190)],
             "black": [SPOTS[sid]["glint"]]}.get(kind, [])
    for i in range(34 if extra else 0):  # shells, flowers, glowing moss
        x, y = r.randrange(W), r.randint(BANK + 1, BANK + 7)
        d.rectangle((x, y, x + (kind != "grass"), y), fill=extra[i % len(extra)])
    return im


# ---------------------------------------------------------------- the light

VEIL = {"spot_anglerfish": ((8, 16, 30), 105), "spot_leviathan_pool": ((62, 30, 116), 100)}  # over the sky: colour, alpha
WHITE = {"day": (255, 255, 255), "dawn": (255, 226, 206), "dusk": (255, 190, 140), "night": (150, 176, 236)}


@lru_cache(None)
def _light(look):
    _, amb, (sx, sc, strength), _ = fs.LOOKS[look]
    return np.array(amb) + np.array(sc) * strength * np.clip(1 - fs._dist(sx, 26, 1.6) / 420, 0, 1)[..., None]


def over(base, layer, look, dim):
    a = np.asarray(layer).astype(np.float64)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    col = a[..., :3] * _light(look) * dim
    if look != "day":  # lamps keep their own light
        col[(r > 248) & (g > 200) & (g < 220) & (b < 125)] = (255, 214, 120)
    glow = (g > 215) & (b < 190) & (r > 120) & (g > b * 1.3) & (r < 232)  # the anglers' lures
    col[glow] = a[..., :3][glow]
    return np.where(a[..., 3:] > 0, col, base)


@lru_cache(None)
def _plan(sid):
    """Where the ripples' crests, the glints and the fish under the surface are."""
    s, r = SPOTS[sid], random.Random(sid + "w")
    crests = []
    for _ in range(int(200 + 260 * s["chop"])):
        y = WL + 1 + int((BANK - WL) * r.random() ** 1.1)
        crests.append((min(H - 1, y), 2 + (y - WL) // 4 + r.randint(0, 3), r.random(), r.randrange(W)))
    glints = [(r.randrange(W), r.randint(WL + 2, BANK - 1), r.random()) for _ in range(90)] if s["glint"] != (255, 255, 255) else []
    n, size = {0: (0, 0), 1: (12, 3), 2: (16, 9), 3: (30, 5), 4: (60, 2)}[s["shadow"]]
    return crests, glints, [(r.randrange(W), r.randint(WL + 6, BANK - 3), r.random(), size) for _ in range(n)]


def frame(sid, look, t):
    """The whole strip at t (0-1 round its loop), the sky see-through."""
    s = SPOTS[sid]
    YY, XX = fs.YY, fs.XX
    _, amb, (ox, sc, _), _ = fs.LOOKS[look]
    amb, sc, tint = np.array(amb), np.array(sc), np.array(s["sky"])
    sky = fs._sky(look).astype(np.float64) * tint
    shore, things = Image.new("RGBA", (W, H)), Image.new("RGBA", (W, H))
    far(sid, shore, t)
    on(sid, things, t)
    scene = over(sky, shore, look, s["dim"])
    solid = (np.asarray(shore)[..., 3] > 0) | (np.asarray(things)[..., 3] > 0) | (YY >= WL)
    mist = s["mist"] + (.16 if look == "dawn" else 0)
    fog = np.array((216, 228, 232)) * amb * tint
    if mist:
        k = np.clip(1 - np.abs(YY - WL + 3) / 13, 0, 1) * mist * (.78 + .22 * sn(XX / 27))
        scene = scene + (fog - scene) * k[..., None]
    # the water: the scene above it upside down, broken up by the ripples, over its own colour
    dep = np.clip((YY - WL) / (BANK - WL), 0, 1)
    wave = sn(YY * 1.9 - TAU * t * 2 + sn(XX / 19) * 2) * (.4 + dep * 3.4) * s["chop"]
    sy = np.clip(WL - 1 - (YY - WL) * 1.45 + sn(XX / 7 + YY + TAU * t) * s["chop"], 0, WL - 1).astype(int)
    sx = np.clip(XX + np.floor(wave + .5), 0, W - 1).astype(int)
    top, deep = np.array(s["top"]), np.array(s["deep"])
    own = (top + (deep - top) * dep[..., None]) * (amb * .85 + sc * .13) * s["dim"]
    water = own + (scene[sy, sx] - own) * (s["mirror"] * (1 - dep * .55))[..., None]
    crests, glints, fish = _plan(sid)
    crest = np.zeros((H, W))  # broken light on the ripples: longer nearer, running with a current
    for y, ln, ph, x in crests:
        u = (t + ph) % 1
        x, ln = int(x + 24 * s["flow"] * u) % W, ln * (2 if s["flow"] else 1)
        crest[y, x:x + ln] = np.maximum(crest[y, x:x + ln], math.sin(math.pi * u) * (.3 + .3 * s["chop"]))
    white = np.array(WHITE[look])
    path = np.clip(1 - np.abs(XX - ox + wave) / (5 + np.clip(YY - WL, 0, H) * .9), 0, 1) * (sn(YY * 2.4 + sn(XX * 1.3 + TAU * t * 2) * 1.6) > .15)
    water = water + (white - water) * np.clip(crest + path * (.5 if s["dim"] == 1 else .25), 0, .85)[..., None]
    for x, y, ph in glints:
        if math.sin(TAU * (t + ph)) > .5:
            water[y, x] = s["glint"]
    for x, y, ph, ln in fish:  # fish under the surface
        q, hh = x + 22 * math.sin(TAU * (t + ph)), 1.2 + ln * .13
        x0, x1, y0, y1 = max(0, int(q) - ln - 1), int(q) + ln + 2, y - 3, y + 4
        k = 1 - (XX[y0:y1, x0:x1] - q) * (XX[y0:y1, x0:x1] - q) / (ln * ln) - (YY[y0:y1, x0:x1] - y) * (YY[y0:y1, x0:x1] - y) / (hh * hh) > .15
        water[y0:y1, x0:x1][k] *= .72
    water[WL] = water[WL] + (white - water[WL]) * .35
    scene = np.where((YY >= WL)[..., None], water, scene)
    if mist:  # and low over the water
        k = np.clip(1 - np.abs(YY - WL - 3) / 7, 0, 1) * mist * .6 * (.7 + .3 * sn(TAU * t + XX * TAU * 3 / W))
        scene = scene + (fog - scene) * k[..., None]
    scene = over(scene, things, look, s["dim"] if s["dim"] == 1 else .95)
    if sid == "spot_sturgeon_falls":  # a bow in the spray
        for x, in both(((-40,), (210,))):
            dd = fs._dist(CX + x, 44)
            for i, c in enumerate(((240, 120, 110), (246, 200, 110), (150, 220, 130), (120, 180, 240))):
                k = (np.abs(dd - 31 + i * 1.6) < .9) & (YY < 44)
                scene[k] = scene[k] + (np.array(c) - scene[k]) * (.42 if look != "night" else .14)
    wash = (YY == BANK - 1 + np.floor(.8 * sn(XX / 11 + TAU * t) * s["chop"] + .5)) & (YY >= WL)
    scene[wash] = scene[wash] + (white - scene[wash]) * .6
    scene = over(scene, bank(sid), look, .92 if s["dim"] == 1 else 1.0)
    out = np.dstack([fs._dither(scene), np.full((H, W), 255, np.uint8)])
    out[~solid] = tuple(int(c * v) for c, v in zip(VEIL[sid][0], amb)) + (VEIL[sid][1],) if sid in VEIL else 0
    return out


def fx(ids):
    """Spec name -> its BackdropFx loops, as farm_strip.fx(), for these ids (backdrops.py draws one per job)."""
    from .farm_chores import _boxes
    out, y1 = {}, BANK + 2
    pic = lambda a: Image.fromarray(a.copy(), "RGBA")
    for sid in ids:
        s = SPOTS[sid]
        for look in fs.LOOKS:
            name = "farmstrip_%s_%s" % (sid, look)
            fr = np.stack([frame(sid, look, i / FRAMES) for i in range(FRAMES)])
            still = fr[0].copy()
            moving = (fr != fr[0]).any(axis=(0, 3))
            moving[WL:y1] = False
            boxes = _boxes(moving) if moving.any() else []
            loops = [(name + "_water", 0, WL, FPS, [pic(f[WL:y1]) for f in fr])]
            for i, (a, b, c, d) in enumerate(boxes):
                loops.append(("%s_%d" % (name, i), a, b, FPS, [pic(f[b:d, a:c]) for f in fr]))
                still[b:d, a:c] = 0  # only the loops draw where it moves
            still[WL:y1] = 0
            loops.insert(0, (name, 0, 0, FPS, [pic(still)]))
            if look in ("night", "dusk") or s["dim"] < 1:  # fireflies, or what glows here
                frames = ws.motes(sid, look, s["glint"] if s["glint"] != (255, 255, 255) else (240, 236, 140))
                loops += [(name + "_motes", x, 10, FPS, frames) for x in range(0, W, ws.MOTE_W)]
            out["farmstrip_%s_living_%s" % (sid, look)] = {"scene_w": W, "scene_h": H, "loops": loops}
    return out
