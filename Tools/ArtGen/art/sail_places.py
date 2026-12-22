"""Sailing's backdrop scenes (living_sailing.py lights them, sail_light.py): the harbour and each voyage's own sea, unlit.
back_<id>(S, t): the land, far to near, drawn before the water, which mirrors it; front_<id>(S, t): what stands in the
water. t is 0..1 of the loop: everything must be back where it began at 1. A new voyage needs both (or just back_) and a
row in P."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw

from .voyage import STORM
from .sail_light import LAMP, TAU, W, Layer, mix, noise1, peaks, sh, sn

GRASS = [(168, 200, 92), (126, 172, 78), (94, 142, 70), (72, 116, 64), (58, 96, 60)]
ROCK = [(206, 190, 168), (168, 150, 138), (132, 116, 114), (102, 90, 98), (80, 70, 84)]
CHALK = [(252, 246, 228), (240, 230, 210), (222, 210, 194), (198, 186, 176), (170, 158, 156)]
FAR = [(150, 172, 190), (132, 156, 178), (118, 142, 168), (106, 130, 158)]
SAND = [(252, 230, 172), (236, 206, 146), (212, 178, 124)]
WALLS = [(244, 226, 190), (226, 196, 152), (238, 208, 196), (206, 214, 212), (232, 178, 130)]
ROOFS = [(206, 92, 62), (178, 76, 62), (222, 126, 72), (112, 104, 128)]


def house(l, x, b, w, h, wall, roof, lit=True, r=None, chim=True):
    r = r or max(4, w // 2)
    l.d.rectangle((x, b - h, x + w, b), fill=wall)
    l.d.rectangle((x + w - max(1, w // 5), b - h, x + w, b), fill=sh(wall, .8))
    if chim:
        l.d.rectangle((x + w - 4, b - h - r, x + w - 3, b - h), fill=(120, 92, 88))
    l.d.polygon([(x - 2, b - h), (x + w * .5, b - h - r), (x + w + 2, b - h)], fill=roof)
    l.d.line((x - 2, b - h, x + w * .5, b - h - r), fill=sh(roof, 1.25))
    l.d.line((x - 2, b - h, x + w + 2, b - h), fill=sh(roof, .72))
    n = max(1, (w - 3) // 5)
    for f in range(max(1, (h - 2) // 7)):
        for k in range(n):
            q, y = x + 2 + k * 5, b - h + 3 + f * 7
            if lit and (x * 3 + k * 5 + f * 7) % 5 < 3:
                l.glow((q, y, q + 1, y + 2), (255, 214, 130), 0)
            else:
                l.d.rectangle((q, y, q + 1, y + 2), fill=(78, 68, 84))
    if lit:
        l.lights.append((x + w / 2, b - 2, 9 + w * .6, LAMP, .3))


def tree(l, x, b, s, col=(98, 150, 72), seed=1):
    r = random.Random(seed + int(x) * 7)
    l.d.line((x, b, x, b - s * .6), fill=(92, 66, 50), width=max(1, int(s / 9)))
    for k, sc in ((0, .68), (1, 1.0), (2, 1.32)):
        for _ in range(7):
            q, rr = r.uniform(-.42, .42) * s * (1 - k * .16), s * r.uniform(.13, .22)
            y = b - s * (.72 + .13 * k) + r.uniform(-.12, .16) * s
            l.d.ellipse((x + q - rr - k, y - rr * .8 - k, x + q + rr - k, y + rr * .8 - k), fill=sh(col, sc))


def pine(l, x, b, s, col=(64, 112, 82)):
    for k in range(int(s)):
        w = (k % (s / 3.0) + k * .35) * .42
        l.d.line((x - w, b - s + k, x + w, b - s + k), fill=sh(col, 1.25 - .5 * (k % (s / 3.0)) / (s / 3.0)))


def palm(l, x, b, h, t, s=1):
    sw = 1.6 * math.sin(TAU * t + x)
    pts = [(x + s * (k / h) ** 2 * h * .3 + sw * (k / h) ** 2, b - k) for k in range(int(h) + 1)]
    for k, (a, y) in enumerate(pts):
        l.d.line((a, y, a + 1 + (k < h * .3), y), fill=(150, 108, 72) if k % 3 else (112, 78, 56))
    a, y = pts[-1]
    for j, g in enumerate((-2.9, -2.4, -1.9, -1.2, -.6, -.15, .35, 2.75)):
        n = h * .52
        for k in range(int(n)):
            u = k / n
            px, py = a + math.cos(g) * k + sw * u, y + math.sin(g) * k * .7 + u * u * h * .34
            l.d.line((px, py, px, py + 1.5 + 2 * u), fill=sh((92, 164, 74), 1.3 - .5 * u - .1 * (j % 2)))
    l.d.point((a, y + 2), fill=(150, 90, 50))
    l.d.point((a + 2, y + 2), fill=(150, 90, 50))


def tower(l, x, b, h, w=9, top=(178, 66, 58), bands=True):
    """A lighthouse on row b."""
    for y in range(h):
        k = w * (1 - .3 * y / h) / 2
        c = (246, 238, 222) if not bands or y // max(4, h // 5) % 2 == 0 else (206, 78, 62)
        for q in range(int(-k), int(k) + 1):
            l.d.point((x + q, b - y), fill=sh(c, 1.05 - .3 * (q + k) / (2 * k + 1)))
    l.d.rectangle((x - w * .55, b - h - 1, x + w * .55, b - h), fill=(74, 62, 72))
    l.glow((x - 2, b - h - 7, x + 2, b - h - 2), (255, 236, 170), 44, 1.1)
    l.d.polygon([(x - 4, b - h - 7), (x, b - h - 12), (x + 4, b - h - 7)], fill=top)
    l.d.line((x, b - h - 14, x, b - h - 12), fill=(74, 62, 72))


def far_ship(l, x, b, s, hull=(112, 74, 56), cloth=(248, 236, 208), t=0):
    b = b + round(.6 * math.sin(TAU * t + x))
    l.d.polygon([(x - s, b - s * .5), (x - s * .8, b), (x + s * .7, b), (x + s, b - s * .45), (x + s * .5, b - s * .25), (x - s * .5, b - s * .25)], fill=hull)
    for q, h in ((-.55, 1.35), (0, 1.75), (.5, 1.4)):
        a = x + q * s
        l.d.line((a, b - s * h, a, b), fill=(70, 50, 44))
        for j in range(3):
            y0, y1, w = b - s * h + j * s * h * .26 + 1, b - s * h + (j + 1) * s * h * .26 - .5, s * (.16 + .055 * j)
            l.d.polygon([(a - w, y0), (a + w, y0), (a + w + s * .1, y1), (a - w + s * .1, y1)], fill=sh(cloth, 1.04 - .1 * j))
    l.glow((x - s, b - s * .6, x - s + 1, b - s * .5), LAMP, 8, .7)


def smack(l, x, b, s, cloth, t):
    b = b + round(.7 * math.sin(TAU * t + x))
    l.d.polygon([(x - s, b - s * .3), (x - s * .7, b), (x + s * .7, b), (x + s, b - s * .4)], fill=(92, 72, 70))
    l.d.line((x, b - s * 1.7, x, b), fill=(70, 50, 44))
    l.d.polygon([(x - 1, b - s * 1.6), (x - 1, b - s * .4), (x - s * .85, b - s * .4)], fill=cloth)
    l.d.polygon([(x + 1, b - s * 1.4), (x + 1, b - s * .4), (x + s * .75, b - s * .4)], fill=sh(cloth, 1.14))
    l.glow((x - s, b - s * .55, x - s + 1, b - s * .4), LAMP, 10, .8)


def gulls(S, t, n, y0, y1, seed=2):
    if S.look == "night":
        return
    r = random.Random(seed)
    for i in range(n):
        x, y = r.uniform(20, W - 20) + 14 * math.sin(TAU * (t + i / n)), r.uniform(y0, y1) + 3 * math.sin(TAU * (t + i * .3))
        f = math.sin(TAU * (3 * t + i * .37)) > 0
        S.dots([(x, y), (x - 1, y - f), (x + 1, y - f), (x - 2, y - 1 + (not f)), (x + 2, y - 1 + (not f)), (x - 3, y - (not f)), (x + 3, y - (not f))], (250, 250, 250), .85 * (.6 if S.look != "day" else 1))


def surf(l, x0, x1, y, t):
    for x in range(int(x0), int(x1)):
        if math.sin(x * .9 + TAU * t) + math.sin(x * .37 - TAU * t) > -.2:
            l.d.line((x, y - (math.sin(x * .5 + TAU * 2 * t) > .3), x, y), fill=(244, 250, 250))


def rockpile(l, x, b, w, h, col=ROCK, seed=3):
    l.ridge(peaks((x, w, h, 1.3), (x - w * .5, w * .45, h * .55, 1.2), (x + w * .55, w * .4, h * .45, 1.2), seed=seed, jag=4, step=3), b, col, seed, facet=.35)


# ---------------------------------------------------------------- the harbour

def terrace(l, x0, x1, base, rows, seed):
    """Houses stacked up a hill: base(x, row) their foot."""
    r = random.Random(seed)
    for row in reversed(range(rows)):
        x = x0 + row * 9 + r.randint(0, 6)
        while x < x1 - row * 20:
            w, h = r.randint(10, 15), r.randint(9, 15) - row
            house(l, x, base(x, row), w, h, r.choice(WALLS), r.choice(ROOFS), r=r.randint(5, 7))
            x += w + r.randint(0, 4)


def back_moored(S, t):
    hz, h = S.hz, S.h
    a = Layer(W, h, .5)
    a.ridge(peaks((250, 190, 30, 1.4), (400, 120, 40, 1.3), (90, 150, 44, 1.5), seed=8, jag=6, step=18), hz, FAR, 2, facet=.2)
    b = Layer(W, h, .12)
    hill = peaks((56, 178, 46, 1.9), seed=4, jag=5, step=14)
    b.ridge(hill, hz, GRASS, 4)
    for x in range(8, 200, 9):  # woods over the roofs
        tree(b, x, hz - hill[x] + 4, 11 + x * 7 % 5, (92, 142, 72), x)
    terrace(b, -2, 214, lambda x, row: hz - 3 - int(row * 11 * max(.25, 1 - max(0, x - 60) / 190)), 3, 5)
    x = 64  # the bell tower
    b.d.rectangle((x, hz - 70, x + 12, hz - 28), fill=(232, 212, 178))
    b.d.rectangle((x + 9, hz - 70, x + 12, hz - 28), fill=(190, 166, 142))
    b.d.rectangle((x + 3, hz - 66, x + 8, hz - 58), fill=(76, 62, 76))
    b.glow((x + 4, hz - 63, x + 7, hz - 59), (255, 206, 120), 16, .7)
    b.d.polygon([(x - 2, hz - 70), (x + 6, hz - 81), (x + 14, hz - 70)], fill=(92, 142, 150))
    b.d.rectangle((0, hz - 4, 232, hz), fill=(158, 140, 128))  # the sea wall
    b.d.line((0, hz - 4, 232, hz - 4), fill=(216, 198, 172))
    for x in range(4, 232, 26):
        b.glow((x, hz - 9, x + 1, hz - 7), LAMP, 11, .7)
        b.d.line((x, hz - 6, x, hz - 4), fill=(66, 56, 64))
    for x, s, c in ((206, 10, (236, 224, 196)), (247, 8, (206, 96, 74)), (276, 12, (240, 228, 200))):
        smack(b, x, hz + 1, s, c, t)
    c = Layer(W, h, .04)
    c.ridge(peaks((392, 74, 27, 2.2), (330, 34, 9, 1.4), seed=12, jag=4, step=5), hz + 1, ROCK, 6, facet=.3, edge=(142, 182, 86))
    house(c, 396, hz - 22, 17, 10, WALLS[0], ROOFS[0])
    tower(c, 372, hz - 23, 38, 11)
    surf(c, 300, W, hz + 1, t)
    return [a, b, c]


def pier(h, hz):
    """The pier she lies at, in front of her (its own sprite in the wide scene: SailingBackdrop)."""
    l = Layer(W, h, 0, .4)
    top, d = hz + 42, l.d
    for x in range(8, 214, 26):
        d.rectangle((x, top + 4, x + 5, h), fill=(98, 66, 46))
        d.line((x, top + 4, x, h), fill=(142, 98, 64))
        d.line((x, top + 13, x + 5, top + 13), fill=(104, 142, 112))
    for x in range(0, 215):
        d.line((x, top - 2, x, top + 4), fill=sh((168, 118, 74), .62 if x % 9 == 0 else 1 + .1 * math.sin(x * 1.7)))
    d.line((0, top - 2, 214, top - 2), fill=(214, 164, 108))
    d.line((0, top + 5, 214, top + 5), fill=(74, 48, 36))
    for x in (90, 196):
        d.rectangle((x, top - 26, x + 1, top - 2), fill=(64, 54, 62))
        l.glow((x - 1, top - 31, x + 2, top - 27), LAMP, 38, 1.1)
        d.line((x - 2, top - 32, x + 3, top - 32), fill=(64, 54, 62))
    for x, w, h, c in ((26, 13, 11, (196, 142, 86)), (40, 11, 9, (170, 116, 70)), (31, 10, 20, (212, 162, 100)), (148, 12, 10, (196, 142, 86))):
        d.rectangle((x, top - 2 - h, x + w, top - 3 - max(0, h - 12)), fill=c)
        d.rectangle((x, top - 2 - h, x + w, top - 3 - max(0, h - 12)), outline=sh(c, .68))
        d.line((x + 1, top - 3 - h + 10 if h > 12 else top - 3, x + w - 1, top - 1 - h), fill=sh(c, .75))
    for x in (56, 65, 166):
        d.ellipse((x, top - 13, x + 8, top - 2), fill=(150, 96, 56))
        d.line((x + 2, top - 12, x + 2, top - 3), fill=(196, 138, 84))
        for q in (5, 10):
            d.line((x, top - q, x + 8, top - q), fill=(92, 84, 88))
    for q in range(3):
        d.ellipse((108, top - 5 - q * 2, 120, top - 2 - q * 2), outline=(226, 202, 154))
    for x in (134, 206):
        d.rectangle((x, top - 8, x + 4, top - 3), fill=(74, 66, 76))
        d.line((x - 1, top - 9, x + 5, top - 9), fill=(122, 112, 120))
    d.line((136, top - 6, 158, top - 11, 178, top - 14), fill=(226, 202, 154))
    return l


CAT = (72, 114)  # the harbour cat's sprite on the pier (SailingBackdrop.CatX/Y), its size
CAT_SIZE = (14, 9)


def cat(l, up, x=0, y=0):
    """The harbour cat curled up on the planks, the tip of its tail up or down."""
    c, x, y = (228, 142, 78), x + 4, y + 8
    l.d.ellipse((x, y - 3, x + 6, y), fill=c)
    l.d.rectangle((x + 5, y - 6, x + 8, y - 3), fill=c)
    l.d.point([(x + 5, y - 7), (x + 8, y - 7)], fill=c)
    l.d.point((x + 7, y - 5), fill=(60, 50, 46))
    l.d.line((x - 1, y - 2, x - 3, y - 5 - up), fill=sh(c, .85))


# ---------------------------------------------------------------- the voyages

def back_ferry(S, t):
    hz, h = S.hz, S.h
    a, b = Layer(W, h, .5), Layer(W, h, .14)
    a.ridge(peaks((120, 190, 34, 1.5), (350, 150, 42, 1.4), seed=21, jag=6, step=16), hz, FAR, 3, facet=.15)
    hill = peaks((60, 130, 24, 2), (230, 150, 14, 2.4), (400, 130, 30, 2), seed=22, jag=4, step=11)
    b.ridge(hill, hz, GRASS, 7)
    for x in (4, 18, 36, 98, 112, 172, 262, 330, 344, 372, 424):
        tree(b, x, hz - max(1, hill[x]) + 6, 15 + x * 5 % 8, (104, 154, 74), x)
    for x, w, k in ((52, 14, 9), (70, 12, 6), (128, 15, 2), (146, 12, 2), (190, 13, 2), (206, 16, 2), (278, 14, 2), (296, 12, 3), (386, 14, 12)):
        house(b, x, hz - k, w, 11 + x % 4, WALLS[x % 5], ROOFS[x % 4])
    x = 232  # the ferry chapel
    house(b, x, hz - 2, 22, 13, (240, 230, 208), (104, 116, 142), r=9)
    b.d.rectangle((x + 3, hz - 34, x + 10, hz - 2), fill=(232, 220, 196))
    b.d.polygon([(x + 1, hz - 34), (x + 6, hz - 47), (x + 12, hz - 34)], fill=(104, 116, 142))
    b.glow((x + 5, hz - 30, x + 7, hz - 26), (255, 214, 130), 12, .6)
    b.d.rectangle((152, hz - 2, 300, hz), fill=(156, 118, 82))
    for x in range(154, 300, 10):
        b.d.line((x, hz - 1, x, hz + 3), fill=(92, 66, 50))
    for x in (166, 222, 288):
        b.d.line((x, hz - 12, x, hz - 2), fill=(66, 56, 64))
        b.glow((x - 1, hz - 15, x + 1, hz - 12), LAMP, 18, .9)
    for x in (322, 340):
        smack(b, x, hz + 2, 8, WALLS[x % 5], t)
    return [a, b]


def back_fishing(S, t):
    hz, h = S.hz, S.h
    a, b, c = Layer(W, h, .55), Layer(W, h, .28), Layer(W, h, .06)
    a.ridge(peaks((60, 110, 20, 1.4), (300, 170, 26, 1.4), seed=31, jag=5, step=16), hz, FAR, 3, facet=.2)
    for x, s, cl in ((146, 11, (214, 118, 78)), (186, 8, (240, 226, 196)), (284, 12, (206, 170, 92)), (322, 8, (214, 118, 78))):
        smack(b, x, hz + 1, s, cl, t)
    c.ridge(peaks((42, 25, 62, 2.6), (74, 15, 36, 2.4), (14, 14, 24, 2), seed=33, jag=8, step=4), hz + 2, ROCK, 8, facet=.45, edge=(154, 186, 96))
    c.ridge(peaks((386, 23, 50, 2.6), (416, 18, 70, 2.8), (356, 9, 16, 1.6), seed=36, jag=8, step=4), hz + 2, ROCK, 9, facet=.45, edge=(154, 186, 96))
    r = random.Random(4)
    for x0, x1, y0 in ((26, 60, 50), (370, 400, 40), (402, 430, 58)):  # seabirds on every ledge
        for _ in range(16):
            x, y = r.randint(x0, x1), hz - r.randint(8, y0 - 8)
            c.d.point((x, y), fill=(255, 255, 250))
            c.d.point((x, y - 1), fill=(255, 255, 250))
    surf(c, 0, 92, hz + 2, t)
    surf(c, 344, W, hz + 2, t)
    return [a, b, c]


def front_fishing(S, t):
    l = Layer(W, S.h, 0)
    for i in range(12):  # the net's corks in a ring
        g = i * TAU / 12
        x, y = 122 + 44 * math.cos(g), S.hz + 32 + 7 * math.sin(g) + math.sin(TAU * t + i)
        l.d.rectangle((x, y - 1, x + 2, y + 1), fill=(238, 150, 76))
        l.d.point((x, y - 1), fill=(255, 216, 160))
    r = random.Random(3)
    for i in range(9):  # fish jumping inside it
        u = (t * 2 + r.random()) % 1
        if u < .4:
            x, y = 122 + r.uniform(-28, 28) + u * 14, S.hz + 32 - 11 * math.sin(math.pi * u / .4)
            l.d.line((x - 2, y + 1, x + 2, y - 1), fill=(222, 238, 246), width=2)
    return [l]


def back_merchant(S, t):
    hz, h = S.hz, S.h
    a, b, c = Layer(W, h, .5), Layer(W, h, .22), Layer(W, h, .1)
    a.ridge(peaks((80, 170, 26, 1.6), (380, 110, 34, 1.4), seed=41, jag=6, step=16), hz, FAR, 3, facet=.2)
    b.ridge(peaks((386, 62, 20, 2.4), seed=43, jag=4, step=5), hz + 1, ROCK, 6, facet=.3, edge=(142, 182, 86))
    x, y = 366, hz - 18  # the customs fort
    b.d.rectangle((x, y - 16, x + 42, y + 2), fill=(214, 192, 158))
    for q in range(0, 43, 6):
        b.d.rectangle((x + q, y - 19, x + q + 2, y - 16), fill=(214, 192, 158))
    for q in (0, 34):
        b.d.rectangle((x + q - 2, y - 28, x + q + 9, y + 2), fill=(230, 208, 172))
        b.d.rectangle((x + q + 6, y - 28, x + q + 9, y + 2), fill=(184, 160, 136))
        b.d.polygon([(x + q - 4, y - 28), (x + q + 3, y - 37), (x + q + 11, y - 28)], fill=(178, 76, 62))
        b.glow((x + q + 2, y - 23, x + q + 4, y - 19), LAMP, 14, .8)
    for q in range(12, 30, 6):
        b.glow((x + q, y - 10, x + q + 1, y - 7), LAMP, 0)
    for x, s, hl, cl in ((64, 24, (112, 74, 56), (250, 238, 210)), (300, 17, (92, 84, 112), (226, 178, 118)), (128, 14, (122, 66, 58), (240, 228, 206))):
        far_ship(c, x, hz + 2, s, hl, cl, t)
    return [a, b, c]


def back_coastal(S, t):
    hz, h = S.hz, S.h
    a, b, c = Layer(W, h, .45), Layer(W, h, .16), Layer(W, h, .02)
    a.ridge(peaks((210, 110, 24, 3), (290, 90, 18, 3), seed=51, jag=5, step=9), hz, CHALK, 3, edge=(160, 190, 120))
    top = peaks((56, 118, 58, 5), (190, 48, 32, 4), (430, 92, 48, 5), (336, 24, 22, 3), seed=53, jag=7, step=11)
    b.ridge(top, hz + 1, CHALK, 5, rough=.5, facet=.28)
    for x in range(W):  # turf along the top
        if top[x] > 8:
            y = hz + 1 - top[x]
            b.d.line((x, y - 1, x, y + 3 + 2 * math.sin(x * .31) * math.sin(x * .83)), fill=(122, 172, 76))
            b.d.point((x, y - 1), fill=(172, 206, 100))
    for x in range(6, 170, 7):  # cracks
        b.d.line((x, hz - top[x] * .8, x - 2, hz - top[x] * .35), fill=(190, 178, 172))
    for x, w, k in ((24, 14, 0), (42, 12, 3), (102, 15, 1), (406, 14, 0)):
        house(b, x, hz - top[x + 5] + 1, w, 11, WALLS[k], ROOFS[k])
    for x in (12, 60, 88, 122, 420):
        tree(b, x, hz - top[x] + 2, 13, (104, 154, 74), x)
    tower(b, 384, hz - top[384] + 1, 27, 9)
    c.ridge(peaks((224, 9, 20, 2), (238, 6, 11, 2), (330, 9, 7, 1.4), seed=57, jag=4, step=3), hz + 3, CHALK, 7, facet=.3)
    arch = peaks((290, 23, 32, 5), seed=58, jag=5, step=5)  # an arch the sea has cut
    c.ridge(arch, hz + 3, CHALK, 8, rough=.5, facet=.3, edge=(142, 186, 88))
    gap = Image.new("L", (W, h))
    ImageDraw.Draw(gap).ellipse((281, hz - 19, 302, hz + 30), fill=255)
    c.im.paste((0, 0, 0, 0), (0, 0), gap)
    surf(c, 0, 280, hz + 2, t)
    surf(c, 303, W, hz + 2, t)
    return [a, b, c]


def back_chart(S, t):
    """Land nobody has drawn: range behind range, a great fall out of the clouds."""
    hz, h = S.hz, S.h
    out = []
    for k, (haze, ps) in enumerate((
            (.66, ((70, 90, 58, 1.1), (200, 110, 66, 1.05), (330, 100, 60, 1.1), (430, 80, 50, 1.1))),
            (.4, ((20, 90, 46, 1.2), (140, 70, 40, 1.15), (290, 90, 52, 1.15), (400, 80, 34, 1.2))),
            (.14, ((40, 110, 24, 1.6), (240, 70, 13, 1.7), (390, 110, 30, 1.6))))):
        l = Layer(W, h, haze)
        top = peaks(*ps, seed=61 + k, jag=9 - k * 2, step=9)
        l.ridge(top, hz, [(238, 242, 248), (150, 160, 184), (118, 134, 166), (98, 118, 148), (84, 106, 132)] if k < 2 else GRASS[1:], 4 + k, facet=.5 if k < 2 else .1, rough=.3)
        if k == 1:
            for q in range(-4, 5):
                for y in range(int(hz - 40), hz):
                    if (y * 3 + q * 5 - int(t * 36)) % 12 > 2 or abs(q) < 2:
                        l.d.point((290 + q + round((y - hz + 40) * .05), y), fill=(236, 246, 252) if (y + q * 3 - int(t * 24)) % 8 > 2 else (178, 208, 230))
        if k == 2:
            for x in range(3, W, 7):
                if top[x] > 5:
                    pine(l, x, hz - top[x] + 5 + x % 3, 12 + x * 3 % 7, (76, 122, 88))
        out.append(l)
    return out


def front_chart(S, t):
    l = Layer(W, S.h, 0)
    x, y = 74, S.hz + 34  # a whale, and her blow
    k = .5 + .5 * math.sin(TAU * t)
    for q in range(-34, 30):
        e = max(0, 1 - (q / 32) ** 2) ** .5
        for j in range(int(-11 * e * (.6 + .4 * k)), 1):
            l.d.point((x + q, y + j), fill=sh((78, 102, 136), 1.3 + .05 * j + (.25 if j < -9 * e else 0)))
    f = y - 9 - 5 * k
    l.d.line((x - 42, y, x - 46, f), fill=(78, 102, 136), width=3)
    l.d.polygon([(x - 46, f + 2), (x - 58, f - 5), (x - 47, f - 1), (x - 38, f - 6), (x - 43, f + 2)], fill=(92, 118, 152))
    surf(l, x - 50, x + 36, y + 1, t)
    for q in range(26):
        u = (q / 26 + t * 2) % 1
        a = (q * 7 % 11 - 5) / 5
        l.d.point((x + 16 + a * 9 * u, y - 11 - 21 * math.sin(math.pi * min(1, u * .8 + .1))), fill=(244, 250, 252))
    return [l]


def back_island(S, t):
    hz, h = S.hz, S.h
    a, b, c = Layer(W, h, .42), Layer(W, h, .1), Layer(W, h, .02)
    v = peaks((292, 104, 56, .95), seed=71, jag=5, step=7)
    v = np.minimum(v, 50 + 2 * sn(np.arange(W)))
    a.ridge(v, hz, [(196, 168, 150), (150, 146, 128), (116, 144, 108), (96, 138, 100), (84, 126, 100)], 3, facet=.4)
    a.glow((284, hz - 50, 300, hz - 49), (255, 146, 84), 24, .9)
    for i in range(18):  # its plume
        u = (i / 18 + t) % 1
        r = 3 + 11 * u
        x, y = 292 + 46 * u + 3 * math.sin(i * 2.4), hz - 52 - 24 * u
        a.d.ellipse((x - r, y - r * .6, x + r, y + r * .6), fill=mix((226, 214, 214), (190, 190, 204), u) + (int(150 * (1 - u) * min(1, u * 6)),))
    for m, w, hh in ((66, 78, 15), (398, 60, 13)):
        b.ridge(peaks((m, w, 6, 2.6), seed=73, jag=1), hz + 2, SAND, 5)
        b.ridge(peaks((m - 4, w * .74, hh, 1.9), seed=74 + m, jag=5, step=5), hz - 2, GRASS, 6)
    for x, hh, s in ((18, 24, -1), (34, 33, 1), (56, 40, -1), (84, 35, 1), (104, 27, 1), (372, 30, -1), (398, 38, 1), (420, 28, 1)):
        palm(b, x, hz - 4, hh, t, s)
    for x in (112, 354):  # stilt huts
        for q in (0, 7, 15):
            b.d.line((x + q, hz - 5, x + q, hz + 3), fill=(118, 82, 56))
        b.d.rectangle((x - 2, hz - 6, x + 18, hz - 5), fill=(196, 146, 92))
        b.d.rectangle((x + 1, hz - 14, x + 15, hz - 6), fill=(206, 162, 104))
        b.glow((x + 6, hz - 12, x + 9, hz - 7), LAMP, 18, .9)
        b.d.polygon([(x - 4, hz - 13), (x + 8, hz - 24), (x + 20, hz - 13)], fill=(232, 198, 118))
        b.d.line((x - 4, hz - 13, x + 8, hz - 24), fill=(252, 226, 154))
    c.ridge(peaks((192, 26, 3, 2.4), seed=77, jag=1), hz + 2, SAND, 5)
    palm(c, 190, hz, 19, t, 1)
    surf(c, 0, 144, hz + 3, t)
    surf(c, 336, W, hz + 3, t)
    return [a, b, c]


def front_island(S, t):
    l = Layer(W, S.h, 0)
    for i, x0 in enumerate((44, 70, 98, 330)):  # dolphins
        u = (t + i * .17) % 1 * 1.6
        if u < 1:
            y0 = S.hz + 32 + i * 5 % 9
            pts = [(x0 + 36 * (u - .16 + .04 * k), y0 - 17 * math.sin(math.pi * max(0, min(1, u - .16 + .04 * k)))) for k in range(9)]
            for k, (x, y) in enumerate(pts):
                r = (1, 1, 2, 3, 3, 3, 2.4, 1.6, .8)[k]
                l.d.ellipse((x - r, y - r, x + r, y + r), fill=(92, 122, 160))
                l.d.point((x, y + r), fill=(226, 238, 244))
            x, y = pts[4]
            l.d.polygon([(x - 3, y - 2), (x - 5, y - 6), (x + 1, y - 3)], fill=(84, 116, 152))
            for q in range(7):
                l.d.point((x0 + q * 2 - 5 + (34 if u > .8 else 0), y0 + 1 - q * 5 % 4), fill=(240, 250, 252))
            x, y = pts[0]
            l.d.line((x - 3, y - 2, x, y, x - 3, y + 2), fill=(84, 116, 152))
    return [l]


def back_river(S, t):
    hz, h = S.hz, S.h
    a, b, c = Layer(W, h, .45), Layer(W, h, .2), Layer(W, h, .03)
    a.ridge(peaks((100, 170, 40, 1.5), (330, 180, 48, 1.4), seed=81, jag=7, step=17), hz, [(146, 178, 150), (128, 162, 146), (112, 148, 142)], 3)
    top = peaks((60, 150, 15, 2.5), (230, 120, 9, 2.5), (390, 130, 17, 2.4), seed=82, jag=4, step=12)
    b.ridge(top, hz, [(226, 206, 106), (198, 184, 92), (150, 170, 84), (110, 146, 76)], 5)  # barley
    for x in range(2, W, 13):
        tree(b, x, hz - top[x] + 5, 12 + x * 3 % 8, (108, 148, 74), x)
    x, y = 232, hz - 3  # a stone bridge
    for q in range(-44, 45):
        yy = y - 15 + (q / 44) ** 2 * 7
        c.d.line((x + q, yy, x + q, y + 4), fill=(188, 170, 148))
        c.d.line((x + q, yy - 3, x + q, yy), fill=(220, 202, 174) if q % 6 else (156, 138, 126))
    for q in (-26, 0, 26):
        c.d.pieslice((x + q - 10, y - 10, x + q + 10, y + 16), 180, 360, fill=(66, 86, 82))
        c.d.arc((x + q - 11, y - 11, x + q + 11, y + 17), 180, 360, fill=(150, 132, 122))
    for q in (-38, 38):
        c.glow((x + q - 1, y - 18, x + q + 1, y - 14), LAMP, 20, .9)
    x = 62  # the mill
    house(c, x, hz + 1, 32, 25, (232, 214, 182), (188, 84, 60), r=16)
    house(c, x + 33, hz + 1, 16, 14, (206, 176, 138), (150, 78, 62))
    g0 = t * TAU / 8 * 2
    mx, my = x - 11, hz - 9
    c.d.ellipse((mx - 13, my - 13, mx + 13, my + 13), outline=(112, 76, 52), width=2)
    for k in range(8):
        g = g0 + k * TAU / 8
        c.d.line((mx, my, mx + 14 * math.cos(g), my + 14 * math.sin(g)), fill=(158, 110, 70), width=2)
        c.d.point((mx + 14 * math.cos(g), my + 14 * math.sin(g)), fill=(236, 248, 250))
    for x, s in ((12, 38), (128, 34), (322, 36), (350, 28), (418, 40)):
        tree(c, x, hz + 2, s, (112, 164, 72), x)
    for x in (290, 376):  # sheaves and a barge
        house(c, x, hz + 1, 15, 11, WALLS[1], ROOFS[2])
    for x in range(W):
        if not 186 < x < 278:
            c.d.line((x, hz - 1 - (x * 7 % 3), x, hz + 1), fill=sh((132, 176, 84), .9 + .2 * (x * 5 % 3)))
    return [a, b, c]


def front_river(S, t):
    l = Layer(W, S.h, 0)
    r = random.Random(5)
    for x0, n in ((26, 24), (404, 26)):
        for i in range(n):
            x, hh = x0 + r.gauss(0, 15), r.uniform(20, 42)
            sw = 2.4 * math.sin(TAU * t + x * .07)
            for k in range(int(hh)):
                u = k / hh
                l.d.point((x + sw * u * u, S.h - 6 - k), fill=sh((110, 152, 72), .7 + .6 * u))
            if i % 3 == 0:
                l.d.rectangle((x + sw - 1, S.h - 6 - hh, x + sw, S.h - hh), fill=(150, 98, 62))
    for x, y in ((92, 40), (104, 43), (112, 40)):
        y = S.hz + y + math.sin(TAU * t + x)
        l.d.ellipse((x, y - 4, x + 8, y), fill=(196, 170, 132))
        l.d.rectangle((x + 7, y - 7, x + 9, y - 4), fill=(74, 142, 100))
        l.d.point((x + 10, y - 5), fill=(240, 180, 70))
    return [l]


def back_trade(S, t):
    hz, h = S.hz, S.h
    a, b, c = Layer(W, h, .48), Layer(W, h, .12), Layer(W, h, .04)
    a.ridge(peaks((150, 230, 46, 1.4), (400, 130, 30, 1.4), seed=91, jag=6, step=15), hz, [(214, 190, 170), (194, 166, 158), (170, 146, 152)], 3, facet=.35)
    hill = peaks((118, 150, 28, 2), seed=92, jag=3, step=12)
    b.ridge(hill, hz, [(226, 200, 158), (204, 176, 140), (178, 150, 128)], 5)
    r = random.Random(12)
    for row in (2, 1, 0):  # a white city, gold and blue domes
        x = 4 + row * 18
        while x < 236 - row * 24:
            w, hh = r.randint(9, 17), r.randint(11, 22)
            y = hz - 2 - row * 10
            b.d.rectangle((x, y - hh, x + w, y), fill=(250, 242, 224))
            b.d.rectangle((x + w - 2, y - hh, x + w, y), fill=(208, 194, 190))
            k = r.random()
            if k < .45:
                dc = (236, 176, 74) if k < .2 else (84, 160, 178)
                b.d.pieslice((x + 1, y - hh - w * .5, x + w - 1, y - hh + w * .5), 180, 360, fill=dc)
                b.d.arc((x + 1, y - hh - w * .5, x + w - 1, y - hh + w * .5), 190, 270, fill=sh(dc, 1.3))
                b.d.line((x + w / 2, y - hh - w * .5 - 3, x + w / 2, y - hh - w * .5), fill=(236, 176, 74))
            for q in range(x + 2, x + w - 3, 4):
                for f in range(3, hh - 3, 6):
                    if r.random() < .6:
                        b.glow((q, y - hh + f, q + 1, y - hh + f + 2), (255, 214, 130), 0)
                    else:
                        b.d.rectangle((q, y - hh + f, q + 1, y - hh + f + 2), fill=(122, 112, 136))
            b.lights.append((x + w / 2, y - 3, 15, LAMP, .28))
            x += w + r.randint(0, 3)
    for x in (52, 150):  # minarets
        b.d.rectangle((x, hz - 76, x + 4, hz - 22), fill=(250, 242, 224))
        b.d.line((x + 4, hz - 76, x + 4, hz - 22), fill=(208, 194, 190))
        b.d.rectangle((x - 1, hz - 64, x + 5, hz - 62), fill=(222, 206, 190))
        b.glow((x + 1, hz - 72, x + 3, hz - 69), LAMP, 14, .8)
        b.d.polygon([(x - 1, hz - 76), (x + 2, hz - 86 + (hz > 100) * 2), (x + 5, hz - 76)], fill=(236, 176, 74))
    x, st = 338, (246, 230, 202)  # the great light: three storeys and a fire
    c.ridge(peaks((x, 52, 10, 4), seed=95, jag=2), hz + 2, [(214, 190, 158), (184, 160, 140), (150, 130, 124)], 4, facet=.2)
    for w0, w1, y0, y1 in ((15, 12, 6, 33), (9, 8, 33, 52), (5, 4, 52, 64)):
        for y in range(y0, y1):
            w = w0 + (w1 - w0) * (y - y0) / (y1 - y0)
            for q in range(int(-w), int(w) + 1):
                k = 1.06 - .36 * (q + w) / (2 * w)
                c.d.point((x + q, hz - y), fill=sh(st, k * (.9 if y % 6 == 0 else 1)))
        c.d.rectangle((x - w1 - 2, hz - y1 - 1, x + w1 + 2, hz - y1), fill=(232, 176, 92))
    for q, y in ((-7, 12), (0, 12), (7, 12), (-7, 23), (0, 23), (7, 23), (-3, 40), (4, 40)):
        c.glow((x + q - 1, hz - y - 4, x + q, hz - y), (255, 214, 130), 0)
    c.d.rectangle((x - 3, hz - 7, x + 3, hz - 5), fill=(92, 66, 60))
    f = 1.5 * math.sin(TAU * 3 * t)
    c.glow((x - 4, hz - 67, x + 4, hz - 65), (255, 214, 120), 60, 1.2)
    for q, hh in ((-3, 3), (-1, 6), (1, 5), (3, 2)):
        c.glow((x + q, hz - 67 - hh - (f if q % 4 == 1 else -f), x + q + 1, hz - 66), (255, 176, 84), 0)
    for x, s, hl, cl in ((262, 14, (122, 66, 58), (240, 228, 206)), (394, 19, (92, 84, 112), (232, 150, 108))):
        far_ship(c, x, hz + 2, s, hl, cl, t)
    b.d.rectangle((0, hz - 3, 238, hz), fill=(214, 190, 158))
    return [a, b, c]


def back_isles(S, t):
    hz, h = S.hz, S.h
    a, b, c = Layer(W, h, .62), Layer(W, h, .34), Layer(W, h, .05)
    J = [(170, 206, 150), (128, 176, 146), (104, 152, 144), (86, 128, 138), (74, 108, 130)]
    a.ridge(peaks((40, 24, 60, 2.4), (100, 20, 44, 2.4), (178, 26, 66, 2.4), (250, 20, 50, 2.4), (318, 24, 62, 2.4), (376, 18, 40, 2.4), seed=101, jag=9, step=5), hz, J[1:], 3, facet=.45)
    b.ridge(peaks((12, 28, 50, 2.6), (134, 21, 48, 2.6), (222, 16, 32, 2.4), (346, 27, 58, 2.6), (412, 26, 42, 2.6), seed=103, jag=9, step=5), hz, J, 4, facet=.45)
    c.ridge(peaks((70, 38, 58, 3), (106, 18, 24, 2.4), (394, 42, 46, 3), seed=106, jag=9, step=5), hz + 2, J, 5, facet=.45, edge=(190, 220, 150))
    for bx, by, n in ((70, hz - 56, 4), (394, hz - 44, 3), (108, hz - 21, 2)):  # pagodas
        for j in range(n):
            ww, y = 22 - j * 5, by - j * 8
            c.d.rectangle((bx - ww // 2 + 2, y - 5, bx + ww // 2 - 2, y), fill=(220, 92, 70))
            for q in range(bx - ww // 2 + 4, bx + ww // 2 - 3, 4):
                c.glow((q, y - 4, q + 1, y - 1), (255, 210, 120), 0)
            c.d.polygon([(bx - ww // 2 - 4, y - 5), (bx - ww // 2 + 2, y - 8), (bx + ww // 2 - 2, y - 8), (bx + ww // 2 + 4, y - 5)], fill=(66, 92, 116))
            c.d.line((bx - ww // 2 - 5, y - 6, bx - ww // 2 - 2, y - 5), fill=(122, 156, 172))
            c.d.line((bx + ww // 2 + 2, y - 5, bx + ww // 2 + 5, y - 6), fill=(122, 156, 172))
        c.d.line((bx, by - n * 8 - 4, bx, by - n * 8), fill=(236, 186, 84))
        c.lights.append((bx, by - 6, 30, LAMP, .9))
    for x0, y0 in ((86, 46), (378, 34)):
        for y in range(hz - y0, hz + 1):
            for q in range(4):
                c.d.point((x0 + q + (y - hz + y0) // 14, y), fill=(240, 250, 252) if (y + q * 3 - int(t * 24)) % 8 > 2 else (176, 214, 226))
    for x, y in ((44, 40), (52, 47), (92, 52), (420, 30), (366, 24)):  # wind-bent pines
        c.d.line((x, hz - y + 6, x + 3, hz - y), fill=(96, 70, 60))
        for q in (0, 4):
            c.d.ellipse((x - 5 + q, hz - y - 4 - q, x + 6 + q, hz - y + 1 - q), fill=sh((72, 132, 96), 1 + q * .08))
    return [a, b, c]


def front_isles(S, t):
    l = Layer(W, S.h, 0)
    for i, (x, y) in enumerate(((28, 34), (64, 48), (112, 30), (132, 54), (318, 40), (352, 56), (384, 32), (408, 48))):
        y = S.hz + y + math.sin(TAU * t + i)
        x += 3 * math.sin(TAU * t + i * 2)
        l.d.line((x - 3, y + 1, x + 6, y + 1), fill=(150, 62, 58))
        l.glow((x, y - 6, x + 3, y), (255, 188, 104), 22, 1)
        l.glow((x - 1, y - 5, x + 4, y - 1), (255, 206, 128), 0)
        l.d.line((x - 1, y - 7, x + 4, y - 7), fill=(196, 76, 66))
    return [l]


def back_edge(S, t):
    hz, h = S.hz, S.h
    a, b, c = Layer(W, h, .1, 0), Layer(W, h, .22), Layer(W, h, .0)
    n = noise1(111, W, 26) * 16 + noise1(112, W, 9) * 7
    for x in range(W):  # the storm's belly
        z = 27 + n[x] + 2 * math.sin(x * TAU / 144 + TAU * t)
        for y in range(int(z)):
            k = y / z
            c0 = (58, 60, 82) if (y + int(n[(x + y * 3) % W])) % 15 < 9 else (74, 76, 100)
            a.d.point((x, y), fill=sh(c0, .7 + .6 * k))
        a.d.line((x, z - 1, x, z), fill=(118, 120, 146))
    m = 104  # a waterspout
    for y in range(22, hz + 1):
        u = (y - 22) / (hz - 22)
        w = 30 * (1 - u) ** 2.2 + 4 + 7 * max(0, u - .86) / .14
        cx = m + 7 * math.sin(u * 4 + TAU * t) * (1 - u * .4)
        for q in range(int(-w), int(w) + 1):
            k = .72 + .42 * math.sin(q / w * 2.6 + y * .55 - TAU * 3 * t) - .2 * q / w
            a.d.point((cx + q, y), fill=sh((126, 136, 164), k))
    c.ridge(peaks((30, 17, 44, 1.2), (54, 10, 22, 1.1), (350, 15, 34, 1.15), (392, 24, 64, 1.2), (424, 14, 38, 1.1), seed=115, jag=8, step=3), hz + 3, [(134, 138, 162), (98, 102, 126), (72, 76, 100), (54, 58, 80), (42, 44, 66)], 6, facet=.6)
    x, y = 392, hz - 36  # a wreck on the teeth, her lantern still lit
    c.d.polygon([(x - 34, y + 10), (x - 30, y + 24), (x - 4, y + 30), (x - 2, y + 16)], fill=(92, 66, 60))
    c.d.line((x - 22, y + 14, x - 32, y - 14), fill=(70, 52, 52), width=2)
    c.d.polygon([(x - 31, y - 10), (x - 16, y - 6), (x - 20, y + 2), (x - 27, y + 4)], fill=(170, 164, 164))
    c.glow((x - 34, y + 5, x - 32, y + 8), (150, 236, 190), 24, 1)
    surf(c, 4, 70, hz + 3, t)
    surf(c, 334, W, hz + 3, t)
    if t % 1 < .13 or .22 < t % 1 < .27:
        q = random.Random(7)
        x, y = 262, 30
        while y < hz:
            nx, ny = x + q.randint(-7, 7), y + q.randint(5, 9)
            b.d.line((x, y, nx, ny), fill=(255, 252, 226), width=2)
            b.e.line((x, y, nx, ny), fill=255, width=2)
            if q.random() < .4:
                b.d.line((nx, ny, nx + q.choice((-1, 1)) * 13, ny + 9), fill=(206, 214, 255))
            x, y = nx, ny
    return [a, b, c]


def tentacle(l, x, y, hh, t, s):
    p = (122, 74, 130)
    for k in range(int(hh)):
        u = k / hh
        w = 7.5 * (1 - u) ** .8 + 1
        cx = x + s * (30 * u ** 2.2 * math.sin(u * 3.4) + 5 * math.sin(k / 10 + TAU * t) * u)
        for q in range(int(-w), int(w) + 1):
            l.d.point((cx + q, y - k), fill=sh(p, 1.2 - .5 * (q * s + w) / (2 * w) + (.18 if k % 9 < 2 else 0)))
        if k % 5 == 1 and w > 2:
            l.d.ellipse((cx - s * w * .7 - 1, y - k - 1, cx - s * w * .7 + 1, y - k + 1), fill=(236, 178, 200))
    for q in range(-13, 14):
        if (q * 5 + int(t * 12)) % 3:
            l.d.point((x + q, y + (q % 2)), fill=(232, 242, 246))


def front_edge(S, t):
    l = Layer(W, S.h, 0)
    tentacle(l, 74, S.hz + 46, 62, t, 1)
    tentacle(l, 112, S.hz + 52, 34, t + .3, -1)
    tentacle(l, 344, S.hz + 49, 56, t + .6, -1)
    return [l]


def back_firmament(S, t):
    """The dome over the world, painted with stars, where it comes down to the sea; the crack leaks daylight."""
    hz, h = S.hz, S.h
    a, b, c = Layer(W, h, 0, 0), Layer(W, h, 0, .2), Layer(W, h, .04)
    r = random.Random(8)
    for _ in range(230):
        x, y = r.randrange(W), r.randrange(2, hz - 1)
        if math.sin(TAU * (t + r.random())) > -.7:
            col = r.choice([(255, 255, 250), (178, 208, 255), (255, 226, 178)])
            a.d.point((x, y), fill=col)
            a.e.point((x, y), fill=255)
            if r.random() < .13:
                for q in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    a.d.point((x + q[0], y + q[1]), fill=sh(col, .72))
                    a.e.point((x + q[0], y + q[1]), fill=255)
    for pts in (((52, 18), (70, 30), (92, 26), (104, 42), (84, 54), (62, 48), (70, 30)), ((300, 14), (318, 26), (344, 22), (356, 40), (336, 52))):  # gold-leaf constellations
        a.d.line([(x, y + hz - 82) for x, y in pts], fill=(150, 128, 92))
        for x, y in pts:
            a.d.ellipse((x - 1, y + hz - 83, x + 1, y + hz - 81), fill=(255, 222, 140))
            a.e.ellipse((x - 1, y + hz - 83, x + 1, y + hz - 81), fill=255)
    for i in range(-5, 6):  # brass ribs closing overhead
        pts = [(216 + i * 46 * (1 - .82 * (k / 20) ** 2.2), hz - k * (hz + 24) / 20) for k in range(21)]
        b.d.line(pts, fill=(158, 122, 70), width=3)
        b.d.line([(x - 1, y) for x, y in pts], fill=(232, 192, 112))
        for k in (3, 7, 11, 15):
            x, y = pts[k]
            b.d.rectangle((x - 2, y - 1, x + 2, y + 1), fill=(244, 206, 124))
    for y in (hz - 26, hz - 58):
        for x in range(W):
            yy = y + 9 * ((x - 216) / 216) ** 2
            b.d.line((x, yy, x, yy + 1), fill=(188, 148, 86) if x % 12 else (244, 206, 124))
    b.d.rectangle((0, hz - 5, W, hz), fill=(122, 98, 78))
    for x in range(0, W, 9):
        b.d.rectangle((x, hz - 5, x + 6, hz - 3), fill=(208, 166, 96))
    cr = [(330, hz), (322, hz - 16), (334, hz - 28), (324, hz - 42), (338, hz - 56), (331, hz - 68)]
    br = [((322, hz - 16), (302, hz - 24), (296, hz - 34)), ((334, hz - 28), (354, hz - 36), (360, hz - 47)), ((324, hz - 42), (308, hz - 50))]
    for w, col in ((5, (84, 160, 224)), (3, (168, 228, 255)), (1, (255, 255, 250))):
        b.d.line(cr, fill=col, width=w)
        b.e.line(cr, fill=255, width=w)
        for q in br:
            b.d.line(q, fill=col, width=max(1, w - 2))
            b.e.line(q, fill=255, width=max(1, w - 2))
    b.lights.append((328, hz - 30, 96, (150, 214, 255), 1.0))
    ice = [(250, 254, 255), (214, 234, 250), (172, 204, 236), (134, 170, 214)]
    c.ridge(peaks((26, 38, 30, 1.2), (86, 26, 14, 1.2), (386, 30, 20, 1.2), (424, 26, 36, 1.1), (282, 20, 9, 1.2), seed=122, jag=6, step=5), hz + 2, ice, 6, facet=.6)
    return [a, b, c]


def front_firmament(S, t):
    l = Layer(W, S.h, 0)
    for i, (x, y, w) in enumerate(((40, 32, 34), (104, 50, 24), (346, 36, 28), (386, 54, 40))):
        y = S.hz + y + math.sin(TAU * t + i)
        l.d.polygon([(x, y), (x + w * .2, y - 6), (x + w * .75, y - 8), (x + w, y)], fill=(222, 238, 252))
        l.d.polygon([(x, y), (x + w, y), (x + w * .8, y + 3), (x + w * .15, y + 3)], fill=(138, 178, 220))
        l.d.line((x + w * .2, y - 6, x + w * .75, y - 8), fill=(255, 255, 255))
    return [l]


# Each scene (its id: SailingBackdrop.Voyages): name, vessel, the sea's colour at the horizon and up close, its swell and how
# much it mirrors, portrait's left edge (crop); some: portrait's vessel (pboat), mist, a sky of its own (from, to, how far),
# dim (the light's strength), storm or dome (no sun or moon: SailingBackdrop.OwnLight).
P = {
    "moored": dict(name="Harbour", boat="ship", top=(86, 164, 184), deep=(26, 74, 108), chop=.7, mirror=.6, crop=62, pboat="skiff"),
    "ferry": dict(name="Ferry Hand", boat="ferry", top=(92, 172, 180), deep=(30, 88, 112), chop=.75, mirror=.6, crop=150),
    "fishing": dict(name="Fishing Boat", boat="fishing", top=(86, 148, 164), deep=(28, 68, 94), chop=1.05, mirror=.5, crop=140, mist=.3),
    "merchant": dict(name="Merchant Ship", boat="merchant", top=(74, 158, 206), deep=(20, 68, 126), chop=1.0, mirror=.5, crop=144),
    "coastal": dict(name="Coastal Run", boat="skiff", top=(98, 190, 200), deep=(24, 92, 140), chop=.95, mirror=.5, crop=120),
    "chart": dict(name="Chart the Waters", boat="skiff", top=(84, 152, 190), deep=(24, 70, 120), chop=.9, mirror=.58, crop=170, mist=.55),
    "island": dict(name="Island Hop", boat="skiff", top=(120, 236, 214), deep=(20, 138, 166), chop=.75, mirror=.42, crop=140),
    "river": dict(name="River Trade", boat="skiff", top=(140, 184, 140), deep=(44, 98, 88), chop=.5, mirror=.66, crop=140),
    "trade": dict(name="Trade Route", boat="ship", top=(78, 170, 206), deep=(20, 80, 138), chop=.9, mirror=.5, crop=144),
    "isles": dict(name="Far Isles", boat="ship", top=(116, 206, 196), deep=(26, 100, 126), chop=.6, mirror=.62, crop=144, mist=.7),
    "edge": dict(name="Edge of the Map", boat="ship", top=(76, 106, 124), deep=(16, 32, 54), chop=1.75, mirror=.34, sky=STORM, dim=.92, storm=True, crop=144),
    "firmament": dict(name="The Firmament", boat="ship", top=(74, 110, 184), deep=(12, 20, 74), chop=.5, mirror=.74, sky=((10, 14, 52), (52, 64, 136), .9), dim=1.45, dome=True, crop=144),
}
