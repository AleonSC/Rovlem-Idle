"""Herblore's six brewing places in strip mode (WorkScene.cs; mockups/herblore-strip), on Thieving's kit and light
(art/thief_strip.py: the same 960x72 strip, loops and look files). Each potion plays its place's, "farmstrip_brew_<potion>_living_<look>".
At 3x the top 17 rows are cut off, and the middle 416 or so show on a PC, 125 on a phone. The brewing is art/brew_poses.py."""
import math
import random

from . import forage_strip as fo
from . import thief_strip as ts
from .chore_poses import shade

W, H, G, TAU, CX = ts.W, ts.H, ts.G, math.tau, 480
WOOD, DARK = (134, 92, 60), (84, 56, 40)
LEAF = [(40, 84, 52), (60, 118, 60), (94, 156, 70), (146, 194, 98)]


def crown(d, x, y, r, pal, seed):
    for q, (a, b, k) in enumerate(((-.7, .3, .7), (.7, .3, .7), (0, -.2, .9))):
        fo.ball(d, x + a * r, y + b * r, r * k, r * k * .8, pal, seed + q)


def bunch(d, x, y, c, t, h=7):
    """Herbs tied to dry, swaying."""
    s = round(math.sin(TAU * t + x * .2))
    d.line((x, y, x, y + 1), fill=(206, 180, 130))
    for k in (-2, -1, 0, 1, 2):
        d.line((x, y + 2, x + k + s, y + h - abs(k)), fill=shade(c, 1.2 - .15 * (k % 3)))


def bed(d, x, x1, y, kind, t):
    """A plank-edged bed of one herb."""
    r = random.Random(x)
    stem, bloom, h = kind
    for q in range(x + 1, x1, 2):
        s = round(math.sin(TAU * t + q * .15) * .8)
        k = h - r.randint(0, 2)
        d.line((q, y, q + s, y - k), fill=shade(stem, r.choice((.8, 1, 1.2))))
        if bloom:
            d.line((q + s, y - k, q + s, y - k + 2), fill=shade(bloom, r.choice((.9, 1.1))))
        else:
            d.line((q + s - 1, y - k + 1, q + s + 1, y - k + 1), fill=shade(stem, 1.25))
    d.rectangle((x, y - 1, x1, y + 2), fill=WOOD)
    d.line((x, y - 1, x1, y - 1), fill=shade(WOOD, 1.3))
    d.line((x, y + 2, x1, y + 2), fill=DARK)


NETTLE, MINT, SAGE = ((82, 132, 62), None, 9), ((84, 172, 110), None, 7), ((142, 168, 132), None, 8)
THYME, LAV = ((104, 142, 82), (222, 150, 200), 6), ((104, 140, 96), (160, 120, 222), 11)


def cottage(s, r):
    """The hedge witch's: a crooked thatched cottage, nettles and berries, herbs on the line, skeps and a cat."""
    t, d = s.t, s.d
    ts.hills(s, 29, (120, 166, 150)), ts.hills(s, 36, (104, 152, 82), 3, 48, 2)
    for i in range(24):
        crown(d, 16 + i * 41 + i * 13 % 11, 33 + i % 3, 8 + i * 5 % 4, LEAF, i * 9)
    for x in range(0, W, 16):
        fo.fence(d, G - 1, (150, 110, 74), [x])
    for x in (36, 306, 786):
        top = 30
        s.box(x, top, x + 62, G, (236, 222, 192))
        for q in (x, x + 20, x + 42, x + 61):
            d.line((q, top, q + (q % 3) - 1, G), fill=DARK)
        d.line((x + 20, top + 10, x + 42, top + 1), fill=DARK)
        for i in range(20):  # thatch, sagging
            k = i / 19
            a, b = x - 7 + (1 - k) * 18, x + 69 - (1 - k) * 18
            sag = lambda u: 2.4 * math.sin(math.pi * u)
            for q in range(int(a), int(b) + 1):
                u = (q - a) / (b - a)
                d.point((q, top - 18 + i + sag(u)), fill=shade((206, 168, 96), (1.12 if (q * 3 + i) % 7 < 3 else .92) * (1 if i % 6 else .78)))
        d.line((x - 6, top + 2, x + 68, top + 2), fill=(126, 92, 52))
        s.box(x + 48, 5, x + 55, 18, (150, 132, 128))
        s.smoke.append((x + 51, 4)), s.smoke.append((x + 51, 6)), s.smoke.append((x + 51, 5))
        d.ellipse((x + 5, top + 4, x + 15, top + 14), fill=DARK)
        s.win(x + 7, top + 6, 7, 7)
        s.win(x + 47, top + 6, 9, 7)
        d.pieslice((x + 25, top + 3, x + 37, top + 15), 180, 360, fill=(70, 104, 84))
        d.rectangle((x + 25, top + 9, x + 37, G), fill=(70, 104, 84))
        for q in (x + 28, x + 31, x + 34):
            d.line((q, top + 6, q, G), fill=(52, 82, 68))
        d.point((x + 35, 42), fill=(244, 210, 110))
        s.lamp(x + 10, 38, 28), s.lamp(x + 52, 38, 28)
        cat = x + 74  # the cat on the fence, its tail going
        k = round(1.5 * math.sin(TAU * t * 2))
        d.ellipse((cat, 34, cat + 8, 41), fill=(44, 38, 48))
        d.rectangle((cat + 6, 31, cat + 10, 35), fill=(44, 38, 48))
        d.point([(cat + 6, 30), (cat + 10, 30)], fill=(44, 38, 48))
        s.glow.append(("p", (cat + 9, 33), (232, 220, 96), True))
        d.line((cat, 40, cat - 2, 44, cat - 2 + k, 47), fill=(44, 38, 48))
    for x0 in (170, 556, 890):  # herbs drying on a line
        for x in (x0, x0 + 62):
            d.rectangle((x, 21, x + 1, G), fill=DARK)
        d.line((x0, 23, x0 + 31, 25, x0 + 62, 23), fill=(226, 208, 168))
        for i in range(7):
            bunch(d, x0 + 7 + i * 8, 24, [(108, 160, 84), (166, 122, 196), (206, 174, 96)][i % 3], t, 11)
    for x in (152, 436, 640, 712):
        for i in range(3):  # skeps
            d.ellipse((x + 1 + i // 2, 36 + i * 4, x + 13 - i // 2, 43 + i * 4), fill=shade((218, 176, 96), 1.08 - i * .1))
        d.rectangle((x + 5, 46, x + 8, 48), fill=DARK)
        for k in range(3):
            a = TAU * (t + k / 3)
            d.point((x + 7 + 10 * math.cos(a), 38 + 6 * math.sin(a * 2)), fill=(250, 214, 80))
    for i, x in enumerate((4, 118, 236, 398, 520, 628, 676, 754, 866)):
        if i % 2:
            fo.shrub(d, x + 12, G + 2, 13, LEAF, [(214, 56, 92), (170, 40, 90)], i, t, 12)
        else:
            bed(d, x, x + 32, G, NETTLE, t)
    s.ground((104, 156, 74), (86, 136, 64), "grass", r)
    for i in range(12):
        fo.butterfly(d, 30 + i * 82 + 8 * math.sin(TAU * t + i), 34 + i * 7 % 10 + 3 * math.sin(TAU * t * 2 + i), t, [(250, 246, 230), (250, 196, 90), (150, 190, 250)][i % 3])


def burners(s, r):
    """The charcoal burners' clearing: turf kilns smoking, embers at their foot, stacked cordwood, bare trees."""
    t, d = s.t, s.d
    ts.hills(s, 27, (134, 140, 148)), ts.hills(s, 35, (106, 112, 104), 3, 44, 1)
    for i in range(46):
        x = i * 21 + i * i % 9
        c = shade((92, 82, 84), 1 + (i % 3) * .1)
        d.line((x, G, x, 8 + i * 7 % 12), fill=c, width=1 + i % 2)
        for k in range(4):
            y = 14 + i * 7 % 12 + k * 6
            d.line((x, y + 4, x + (5 if k % 2 else -5), y), fill=c)
    for x in (70, 330, 596, 800):  # the kilns
        for y in range(24, G + 1):
            h = 27 * math.sqrt(max(0, 1 - ((G + 1 - y) / 28) ** 2))
            d.line((x - h, y, x + h, y), fill=shade((104, 92, 74), 1.1 - (y - 24) * .012))
        for k in range(70):
            a, b = r.uniform(-22, 22), r.uniform(0, 22)
            if abs(a) < 26 * math.sqrt(max(0, 1 - (b / 26) ** 2)) - 1:
                d.line((x + a, G - b, x + a + 2, G - b), fill=r.choice([(122, 138, 78), (82, 72, 60), (136, 118, 90)]))
        for k in range(4):
            s.smoke += [(x - 4 + k * 3, 23)]
            for j in range(3):
                p = (t + k / 4 + j / 3) % 1
                q, X, Y = 1.5 + p * 3.5, x - 8 + k * 5 + p * 10 + 2 * math.sin(p * 6 + k), 25 - p * 22
                d.ellipse((X - q, Y - q, X + q, Y + q), fill=(206, 204, 210, int(150 * (1 - p))))
        for k in range(-2, 3):  # vents
            f = .6 + .4 * math.sin(TAU * (t * 2 + k * .3 + x))
            s.glow.append(("r", (x + k * 9 - 1, G - 5, x + k * 9 + 1, G - 3), (int(190 + 65 * f), int(70 + 90 * f), 34), True))
        s.lamp(x, G - 5, 30, ts.FIRE, .9, True, True)
    for x in (150, 246, 404, 676, 890):  # cordwood
        for row in range(4):
            for k in range(8 - row % 2):
                q, y = x + k * 5 + row % 2 * 2, G - 4 - row * 4
                d.ellipse((q, y, q + 4, y + 4), fill=(116, 78, 52))
                d.rectangle((q + 1, y + 1, q + 3, y + 3), fill=(218, 178, 122))
                d.point((q + 2, y + 2), fill=(160, 116, 74))
        d.line((x - 2, G, x - 2, G - 19), fill=DARK), d.line((x + 42, G, x + 42, G - 19), fill=DARK)
    for x in (200, 470, 540, 730):  # sacks of ash
        for k in (0, 9):
            d.ellipse((x + k, G - 10, x + k + 9, G + 1), fill=(170, 160, 146))
            d.line((x + k + 3, G - 10, x + k + 6, G - 10), fill=(110, 84, 60))
            d.line((x + k + 2, G - 11, x + k + 7, G - 11), fill=(98, 96, 104))
    s.ground((116, 106, 96), (92, 84, 80), "dirt", r, (146, 136, 120))
    for i in range(30):  # sparks
        p = (t + i * .137) % 1
        s.glow.append(("p", (i * 33 % W + 5 * math.sin(p * 7 + i), 46 - p * 34), (255, 176, 80), i % 2 == 0))


def trunk(d, x, w, c, r):
    for y in range(0, G + 3):
        f = max(0, (y - 38) / 12) ** 2 * w * .5
        d.line((x - f, y, x + w + f, y), fill=c)
        d.line((x - f, y, x - f + w * .25, y), fill=shade(c, 1.25))
        d.line((x + w * .72 + f, y, x + w + f, y), fill=shade(c, .72))
    for _ in range(w * 3):
        a, b = x + r.randint(1, w - 1), r.randint(0, 42)
        d.line((a, b, a, b + r.randint(2, 6)), fill=shade(c, r.choice((.78, 1.18))))


def deepwood(s, r):
    """The deep wood: great trunks, a door in one, rings of red caps and glowing blue ones."""
    t, d = s.t, s.d
    ts.hills(s, 18, (84, 132, 116), 5, 40), ts.hills(s, 28, (66, 112, 92), 4, 33, 2)
    for i in range(40):
        d.rectangle((i * 25 + i * 7 % 9, 0, i * 25 + i * 7 % 9 + 3, G), fill=(66, 92, 82) if i % 2 else (78, 104, 90))
    for i in range(26):
        crown(d, i * 38 + 8, 6 + i * 5 % 6, 13, [shade(c, .84) for c in LEAF], i * 4)
    for i, (x, w) in enumerate(((40, 30), (176, 24), (296, 36), (404, 20), (572, 34), (716, 26), (834, 34))):
        trunk(d, x, w, (112, 82, 62), r)
        for k in range(3):  # brackets
            y = 20 + k * 7
            d.pieslice((x + w - 5, y - 3, x + w + 8, y + 5), 180, 360, fill=(230, 176, 104))
            d.line((x + w - 5, y + 1, x + w + 8, y + 1), fill=(156, 104, 64))
        if w > 32:  # someone lives here
            q = x + w // 2
            d.pieslice((q - 6, 33, q + 6, 45), 180, 360, fill=(70, 46, 38))
            d.rectangle((q - 6, 39, q + 6, G + 1), fill=(70, 46, 38))
            d.pieslice((q - 5, 34, q + 5, 44), 180, 360, fill=(170, 74, 56))
            d.rectangle((q - 5, 39, q + 5, G + 1), fill=(170, 74, 56))
            d.point((q + 3, 44), fill=(250, 216, 120))
            d.ellipse((q - 4, 21, q + 4, 29), fill=(70, 46, 38))
            s.win(q - 2, 23, 5, 5)
            s.lamp(q, 26, 28)
    for i, x in enumerate((14, 98, 142, 238, 268, 352, 382, 446, 520, 552, 626, 662, 694, 768, 806, 900, 936)):
        if i % 3 == 1:
            for k, (a, z) in enumerate(((0, 13), (9, 8), (-8, 6))):
                y, cc = G + 1, (110, 226, 246)
                d.line((x + a, y, x + a, y - z * .8), fill=(176, 214, 216), width=2)
                s.glow.append(("poly", [(x + a - z * .55, y - z * .7), (x + a - z * .3, y - z * 1.15), (x + a + z * .3, y - z * 1.15), (x + a + z * .55, y - z * .7)], cc, True))
                s.glow.append(("l", (x + a - z * .3, y - z * 1.1, x + a, y - z * 1.1), (222, 252, 255), True))
            s.lamp(x, 42, 24, ts.COLD, .7 + .2 * math.sin(TAU * t + i), False, True)
        else:
            for a, z in ((0, 13), (10, 9), (-9, 7)):
                fo.shroom(d, x + a, G + 2, z, [(214, 66, 54), (222, 140, 62)][i % 2])
    s.ground((70, 122, 78), (54, 100, 68), "grass", r)
    for i in range(34):  # spores
        p = (t + i * .171) % 1
        s.glow.append(("p", (i * 29 % W + 6 * math.sin(p * TAU + i), 48 - p * 30), (170, 240, 236) if i % 2 else (246, 232, 150), True))


def physic(s, r):
    """The physic garden: a white glasshouse, clipped beds of sage, mint, thyme and lavender, a fountain."""
    t, d = s.t, s.d
    ts.hills(s, 31, (130, 172, 160)), ts.hills(s, 37, (118, 164, 96), 2, 60, 1)
    d.rectangle((0, 38, W, G), fill=(188, 126, 100))  # the garden wall
    for _ in range(1500):
        x, y = r.randrange(W), 39 + r.randrange(4) * 3
        d.line((x, y, x + 3, y), fill=shade((188, 126, 100), r.choice((.86, 1.12))))
    d.rectangle((0, 36, W, 37), fill=(226, 212, 190))
    for x in range(20, W, 74):
        fo.ball(d, x, 41, 12, 6, LEAF, x)
        for k in range(6):
            d.point((x - 9 + k * 4, 38 + k * 5 % 7), fill=(246, 176, 196))
    white, pane = (244, 246, 240), (166, 208, 206)
    for x in (56, 290, 760):  # the glasshouse
        w, mid = 104, x + 52
        d.rectangle((x, 28, x + w, G), fill=pane)
        d.pieslice((x + 22, 3, x + w - 22, 53), 180, 360, fill=pane)
        d.polygon([(x - 2, 28), (x + 8, 19), (x + w - 8, 19), (x + w + 2, 28)], fill=pane)
        for k in range(8):  # what grows inside
            q = x + 8 + k * 13
            fo.ball(d, q, 41 - k % 3 * 2, 6, 8, [shade(c, 1.1) for c in LEAF], x + k)
            d.point((q, 38 - k % 3 * 2), fill=[(250, 180, 90), (240, 120, 150)][k % 2])
        for q in range(x, x + w + 1, 8):
            top = 28 if q < x + 22 or q > x + w - 22 else 28 - 25 * math.sqrt(max(0, 1 - ((q - mid) / 30) ** 2))
            d.line((q, max(19, top) if abs(q - mid) > 30 else top, q, G), fill=white)
        d.arc((x + 22, 3, x + w - 22, 53), 180, 360, fill=white)
        d.line((x - 2, 28, x + 8, 19, x + 24, 19), fill=white), d.line((x + w + 2, 28, x + w - 8, 19, x + w - 24, 19), fill=white)
        for y in (28, 38):
            d.line((x - 2, y, x + w + 2, y), fill=white)
        d.rectangle((x, 46, x + w, G), fill=(214, 206, 192))
        d.rectangle((mid - 7, 31, mid + 7, G), fill=white)
        d.rectangle((mid - 5, 33, mid - 1, G - 1), fill=(120, 160, 156)), d.rectangle((mid + 1, 33, mid + 5, G - 1), fill=(120, 160, 156))
        gl = int(t * 130) - 14  # a glint slides over the panes
        for k in range(18):
            if 0 < gl + k // 2 < w:
                d.point((x + gl + k // 2, 46 - k), fill=(236, 250, 250))
        for q in (x + 16, mid, x + w - 16):
            s.lamp(q, 34, 34)
            s.glow.append(("r", (q - 1, 30, q + 1, 33), (255, 226, 150), False))
    for x in (212, 584, 906):  # the fountain
        c = (206, 204, 206)
        d.rectangle((x - 14, 44, x + 14, G + 1), fill=c), d.line((x - 15, 44, x + 15, 44), fill=shade(c, 1.2))
        d.line((x - 12, 45, x + 12, 45), fill=(116, 184, 210))
        d.rectangle((x - 1, 33, x + 1, 44), fill=c), d.line((x - 7, 34, x + 7, 34), fill=shade(c, 1.2)), d.line((x - 5, 35, x + 5, 35), fill=shade(c, .8))
        for k in range(22):
            p = (t * 3 + k / 11) % 1
            way = 1 if k % 2 else -1
            d.point((x + way * p * 11, 30 - 10 * p * (1 - p) * 2 + 15 * p * p), fill=(222, 244, 252))
    kinds = [LAV, SAGE, THYME, MINT]
    for i, x in enumerate(range(4, W, 44)):
        if not any(abs(x + 18 - q) < 30 for q in (212, 584, 906)):
            bed(d, x, x + 34, G + 1, kinds[i % 4], t)
            if i % 2:
                ts.topiary(d, x + 39, G + 1, i % 4 == 1)
    s.ground((222, 204, 168), (202, 182, 148), "tile", r)
    for i in range(10):
        fo.butterfly(d, 50 + i * 96 + 9 * math.sin(TAU * t + i), 32 + i * 5 % 9 + 3 * math.sin(TAU * t * 2 + i), t, [(255, 250, 240), (184, 150, 250), (255, 204, 96)][i % 3])


def stillhouse(s, r):
    """The sun terraces: copper stills under a tiled porch, fruit trees in rows, the sea below."""
    t, d = s.t, s.d
    d.rectangle((0, 33, W, G), fill=(92, 164, 196))
    d.line((0, 33, W, 33), fill=(176, 220, 230))
    for i in range(70):
        x = (i * 47 + int(3 * math.sin(TAU * t + i))) % W
        d.line((x, 35 + i * 5 % 9, x + 4, 35 + i * 5 % 9), fill=(190, 230, 238))
    for x, h in ((0, 16), (250, 10), (470, 7), (640, 13), (930, 15)):  # headlands
        for q in range(-70, 71):
            y = 36 - h * (1 - (q / 70) ** 2)
            d.line((x + q, y, x + q, 36), fill=(170, 160, 148) if q < 20 else (146, 138, 136))
            d.point((x + q, y), fill=(150, 176, 110))
    for row, y in enumerate((42, 47)):  # terrace walls
        d.rectangle((0, y, W, G), fill=(214, 190, 146))
        for x in range(0, W, 6):
            d.rectangle((x + row * 3, y + 1, x + 4 + row * 3, y + 3), fill=shade((214, 190, 146), .84 + (x * 7 % 5) * .06))
        d.line((0, y, W, y), fill=(164, 178, 88))
    gold = [(76, 104, 52), (112, 142, 60), (158, 180, 74), (204, 212, 104)]
    for i, x in enumerate((26, 66, 208, 262, 430, 520, 552, 700, 744, 920)):
        d.rectangle((x - 1, 32, x + 1, 47), fill=(132, 96, 70))
        crown(d, x, 27, 11, gold, i * 5)
        for k in range(9):
            fx, fy = x - 11 + k * 11 % 23, 22 + k * 5 % 13
            d.rectangle((fx, fy, fx + 1, fy + 1), fill=(255, 176, 56) if i % 2 else (252, 232, 104))
    copper = (214, 126, 78)
    for x in (106, 300, 594, 800):  # the still house
        d.rectangle((x, 24, x + 78, G), fill=(150, 104, 84))
        for q in (x, x + 25, x + 51, x + 76):
            s.box(q, 20, q + 3, G, (246, 234, 212))
        s.roof(x, x + 79, 21, 13, (212, 104, 72), 5, 26)
        for k, q in enumerate((x + 14, x + 40, x + 65)):
            if k == 1:
                for a in range(4):  # shelves of finished oils
                    d.line((q - 9, 28 + a * 6, q + 9, 28 + a * 6), fill=DARK)
                    for b in range(5):
                        c = [(250, 180, 60), (246, 230, 120), (232, 120, 70)][(a + b) % 3]
                        d.rectangle((q - 8 + b * 4, 25 + a * 6, q - 7 + b * 4, 27 + a * 6), fill=c)
                continue
            d.ellipse((q - 8, 32, q + 8, 47), fill=copper)
            d.ellipse((q - 7, 33, q, 40), fill=shade(copper, 1.28))
            d.polygon([(q - 4, 33), (q + 4, 33), (q + 1, 26), (q - 1, 26)], fill=copper)
            d.line((q, 26, q + 9, 25, q + 10, 42), fill=shade(copper, 1.15))
            d.rectangle((q - 7, 45, q + 7, G), fill=(112, 92, 90))
            s.flame(q, G, 4)
            s.lamp(q, 44, 26, ts.FIRE, .8, True, True)
            p = (t * 3 + k * .3) % 1
            s.glow.append(("p", (q + 10, 42 + p * 7), (255, 214, 110), True))
        s.lamp(x + 40, 26, 30)
    s.ground((226, 196, 142), (206, 172, 120), "dirt", r, (246, 224, 172))
    for i in range(8):
        fo.bird(d, i * 131 + 40 + 14 * math.sin(TAU * t + i), 21 + i * 3 % 8 + 2 * math.cos(TAU * t + i), t)


def circle(s, r):
    """The moon circle: carved standing stones lighting in turn round a still tarn, moonleaf and starblooms."""
    t, d = s.t, s.d
    ts.hills(s, 26, (108, 116, 168), 6, 52), ts.hills(s, 35, (84, 98, 142), 3, 36, 2)
    d.rectangle((0, 41, W, G), fill=(86, 124, 176))  # the tarn
    d.line((0, 41, W, 41), fill=(150, 184, 222))
    for i in range(80):
        x = (i * 37 + int(3 * math.sin(TAU * t + i))) % W
        d.line((x, 43 + i * 3 % 7, x + 5, 43 + i * 3 % 7), fill=(152, 190, 230))
    ice, leaf = (190, 232, 255), (196, 214, 250)
    stones = ((24, 17), (62, 22), (110, 14), (160, 20), (214, 16), (284, 21), (322, 12), (362, 18), (408, 23), (556, 22), (600, 15), (640, 19), (676, 24), (742, 15), (790, 21), (846, 13), (896, 19), (940, 23))
    for i, (x, top) in enumerate(stones):
        c, w = (134, 134, 158), 13 + i % 3 * 2
        for y in range(top, G + 2):
            q = round((y - top) * .06 * (1 if i % 2 else -1))
            a = 3 - min(3, y - top)
            d.line((x + q + a, y, x + w + q - a * .4, y), fill=shade(c, 1 if y * 7 % 5 else .92))
            d.line((x + q + a, y, x + 2 + q + a, y), fill=shade(c, 1.28))
            d.line((x + w - 3 + q, y, x + w + q - a * .4, y), fill=shade(c, .7))
        d.line((x + 1, G, x + 6, G - 3), fill=(98, 142, 104))
        f = max(0, math.sin(TAU * (t - i / 6)))  # they light one after another
        cc = tuple(int(a + (b - a) * f) for a, b in zip((112, 128, 176), ice))
        m, y = x + w // 2, top + 8
        rune = [[(m, y, m, y + 9), (m, y, m + 3, y + 3), (m, y + 5, m - 3, y + 2)], [(m - 3, y, m + 3, y + 6), (m + 3, y, m - 3, y + 6)],
                [(m, y, m, y + 8), (m - 3, y + 4, m + 3, y + 4), (m - 3, y + 8, m, y + 5)]][i % 3]
        for q in rune:
            s.glow.append(("l", q, cc, True))
        s.lamp(m, y + 4, 26, (.5, .72, 1.0), .25 + .7 * f, False, True)
    for x in (330, 606, 118, 800):  # lintels
        d.rectangle((x - 9, 9, x + 45, 14), fill=(148, 148, 170)), d.line((x - 9, 9, x + 45, 9), fill=(196, 198, 216)), d.line((x - 9, 14, x + 45, 14), fill=(96, 96, 120))
    s.ground((92, 122, 128), (72, 100, 116), "grass", r, (138, 170, 164))
    for i in range(58):  # flowers that shine
        x, y = i * 17 + i * i % 11, G + 2 - i % 3
        d.line((x, y, x, y - 6), fill=(98, 148, 124))
        if i % 3:
            d.polygon([(x, y - 9), (x + 3, y - 5), (x, y - 2), (x - 2, y - 5)], fill=leaf)
        else:
            c = (250, 234, 150) if (t * 2 + i * .21) % 1 < .7 else (255, 255, 236)
            s.glow += [("l", (x - 2, y - 7, x + 2, y - 7), c, True), ("l", (x, y - 9, x, y - 5), c, True)]
    for i in range(26):
        p = (t + i * .19) % 1
        s.glow.append(("p", (i * 37 % W + 5 * math.sin(p * TAU + i), 46 - p * 28), (214, 228, 255), True))


PLACES = dict(brew_cottage=cottage, brew_burners=burners, brew_deepwood=deepwood, brew_physic=physic, brew_stillhouse=stillhouse, brew_circle=circle)
BREWED = {  # what is brewed where: every potion once (artgen's POTIONS)
    "brew_cottage": ("nettle_draught", "berry_brawn"), "brew_burners": ("ashen_draught",),
    "brew_deepwood": ("barkskin_tonic", "mushroom_might", "glowcap_fury"),
    "brew_physic": ("sage_focus", "mint_mending", "thyme_haste", "lavender_focus"),
    "brew_stillhouse": ("sunfruit_vigor", "starfruit_swiftness"), "brew_circle": ("moonleaf_fortune", "starbloom_elixir"),
}
ts.MORE.update(PLACES)
ts.VEIL.update(brew_circle=(44, 36, 110, 96), brew_deepwood=(34, 66, 60, 150))


def fx(places):
    """As thief_strip.fx(), for these places."""
    return ts.fx(places, {p: ["brew_" + potion for potion in BREWED[p]] for p in places})
