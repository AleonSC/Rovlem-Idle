"""Devotion in the strip over the list (WorkScene.cs strip mode; mockups/devotion-strip): a shrine per god, on thief_strip.py's kit (its
Scene, lamps, windows and light), 960x72 drawn at 3x. "farmstrip_shrine_<god>" follows the patron, not the pyre ("none" before
there is one). What's worked there is rite_poses.py. A new god needs a function here, in PLACES."""
import math
import random

from . import thief_strip as ts
from .chore_poses import shade

W, CX, G, TAU = ts.W, ts.W // 2, ts.G, math.tau
STATUES = (CX - 330, CX + 66, CX + 420)  # the god; the middle one is what a phone shows
A, B, C = (CX - 84, CX + 292), (CX + 152, CX - 262, CX + 500), (CX - 168, CX + 226, CX - 420)  # what stands round them
GOLD, MARBLE = (238, 192, 84), (232, 224, 212)


def wave(t, ph=0, k=1):
    return math.sin(TAU * (t * k + ph))


def plinth(s, x, c, w=13):
    s.box(x - w, G - 4, x + w, G + 1, c)
    s.box(x - w + 2, G - 7, x + w - 2, G - 4, shade(c, 1.08))


def robed(s, x, c, w=7, sh=5, top=24, head=True):
    """A stone god on a plinth: robe with folds, shoulders, head; lit from the left."""
    d, b = s.d, G - 8
    d.polygon([(x - sh, top + 7), (x + sh, top + 7), (x + w, b), (x - w, b)], fill=c)
    d.polygon([(x + 1, top + 7), (x + sh, top + 7), (x + w, b), (x + 3, b)], fill=shade(c, .76))
    d.line((x - sh, top + 7, x - w, b), fill=shade(c, 1.25))
    for k in (-3, 0, 3):
        d.line((x + k * .6, top + 14, x + k * 1.4, b), fill=shade(c, .64 if k else .86))
    if head:
        d.ellipse((x - 3, top, x + 3, top + 7), fill=c)
        d.line((x + 2, top + 1, x + 2, top + 6), fill=shade(c, .76))
        d.point([(x - 1, top + 3), (x + 1, top + 3)], fill=shade(c, .4))


def limb(s, c, *p):
    s.d.line(p, fill=shade(c, 1.12), width=3)
    s.d.line([v + (1 if i % 2 else 0) for i, v in enumerate(p)], fill=shade(c, .84))


def tuft(d, r, x, y, c, h=5):
    for k in range(3):
        d.line((x + k, y, x + k + r.randint(-2, 2), y - r.randint(2, h)), fill=shade(c, r.choice((.8, 1, 1.25))))


def birds(s, y, c, n=5, ph=0):
    for i in range(n):
        x = (s.t * 1 + i * .21 + ph) % 1 * W
        z = y + i * 5 % 7 + 2 * wave(s.t, i * .3, 2)
        f = int(s.t * 24 + i) % 2
        s.d.line((x - 2, z - f, x, z, x + 2, z - f), fill=c)


# ---------------------------------------------------------------- no patron: a forgotten shrine

def none(s, r):
    d, t = s.d, s.t
    ts.hills(s, 30, (112, 146, 132), 5, 60)
    for i in range(46):  # a wood closing in
        x, h = i * 21 + r.randint(-6, 6), r.randint(14, 24)
        c = r.choice([(62, 104, 78), (76, 120, 84), (54, 92, 74)])
        d.polygon([(x - 9, 47), (x, 47 - h), (x + 9, 47)], fill=c)
        d.polygon([(x - 9, 47), (x, 47 - h), (x - 1, 47)], fill=shade(c, 1.18))
    d.rectangle((0, 45, W, G), fill=(92, 126, 78))
    st = (146, 146, 142)
    for x in A:  # a broken arch
        s.box(x - 26, 24, x - 19, G, st), s.box(x + 18, 29, x + 25, G, st)
        d.arc((x - 24, 18, x + 24, 58), 188, 290, fill=st, width=5)
        d.arc((x - 24, 18, x + 24, 58), 188, 290, fill=shade(st, 1.2), width=1)
        for k in range(26):  # ivy
            q, y = x - 25 + r.randint(0, 9), 23 + r.randint(0, 24)
            d.rectangle((q, y, q + 1, y), fill=r.choice([(74, 122, 66), (98, 150, 78)]))
    for i, x in enumerate(B + C + (CX - 128, CX + 110, CX + 340)):  # stumps of columns
        h = (18, 9, 22, 7, 14)[i % 5]
        s.box(x, G - h, x + 8, G, st)
        d.line((x + 3, G - h, x + 3, G), fill=shade(st, .84)), d.line((x + 6, G - h, x + 6, G), fill=shade(st, .84))
        d.polygon([(x, G - h), (x + 3, G - h - 3), (x + 5, G - h - 1), (x + 8, G - h - 4), (x + 8, G - h)], fill=st)
        s.box(x + 14, G - 4, x + 25, G + 1, shade(st, .9))
        tuft(d, r, x - 3, G + 1, (98, 150, 78))
    for x in STATUES:
        plinth(s, x, st)
        robed(s, x, (128, 128, 126), 8, 6)
        d.polygon([(x - 5, 32), (x - 4, 24), (x, 20), (x + 4, 24), (x + 5, 32)], fill=(136, 136, 134))
        d.ellipse((x - 2, 25, x + 2, 31), fill=(62, 62, 66))  # no face
        d.line((x + 2, 34, x - 1, 38, x + 2, 41), fill=(74, 74, 76))
        for k in range(12):
            d.point((x + r.randint(-11, 11), r.randint(38, 48)), fill=(98, 150, 78))
        q = x + 8 + (int(t * 8) % 8 == 3)  # a crow on the plinth
        d.ellipse((q, 38, q + 5, 41), fill=(38, 38, 50)), d.point((q + 6, 38), fill=(222, 176, 74))
    s.ground((104, 134, 78), (86, 116, 68), "grass", r)
    for x in range(8, W, 46):  # old flagstones
        s.box(x + r.randint(0, 9), G + 3 + x % 3 * 2, x + 22, G + 6 + x % 3 * 2, (150, 150, 144))
    birds(s, 20, (50, 50, 62), 4)


# ---------------------------------------------------------------- the seven

def solenne(s, r):
    d, t = s.d, s.t
    ts.hills(s, 28, (150, 176, 118), 6, 80), ts.hills(s, 34, (206, 186, 104), 4, 54, 2)
    lime = (240, 222, 184)
    for x in A:  # the sun gate: a great golden disc over the steps
        for k in range(4):
            s.box(x - 40 + k * 5, G - 3 - k * 3, x + 40 - k * 5, G - k * 3, shade(lime, .9 + k * .04))
        s.box(x - 22, 20, x - 15, G - 11, lime), s.box(x + 15, 20, x + 22, G - 11, lime)
        a0 = TAU * t / 12
        for k in range(12):
            a = a0 + k * TAU / 12
            d.line((x + 9 * math.cos(a), 28 + 9 * math.sin(a), x + 14 * math.cos(a), 28 + 14 * math.sin(a)), fill=GOLD, width=2)
        d.ellipse((x - 9, 19, x + 9, 37), fill=(198, 132, 44)), d.ellipse((x - 8, 20, x + 8, 36), fill=(250, 214, 100))
        d.arc((x - 6, 22, x + 6, 34), 180, 270, fill=(255, 246, 196))
        s.lamp(x, 28, 34, (1, .8, .4), .8)
    for x in B + C:  # a white barn chapel or a stook yard
        for k in range(4):
            q = x + k * 13
            d.polygon([(q, G), (q + 3, 35), (q + 8, 35), (q + 11, G)], fill=(226, 180, 84))
            d.line((q + 2, 41, q + 9, 41), fill=(168, 112, 52))
            for j in range(5):
                d.line((q + 5, 40, q + 1 + j * 2 + wave(t, k * .2) * .6, 32), fill=(246, 210, 116))
    for x in range(0, W, 2):  # the wheat, rippling
        if any(abs(x - q) < 40 for q in A):
            continue
        h = 9 + 2 * math.sin(x * 1.7) + 1.4 * wave(t, -x / 60, 2)
        lean = round(1.2 + 1.2 * wave(t, -x / 60, 2))
        d.line((x, G, x + lean, G - h), fill=(214, 164, 68) if x % 4 else (236, 192, 92))
        d.point((x + lean, G - h - 1), fill=(255, 226, 132))
    for x in STATUES:
        plinth(s, x, lime)
        for k in range(16):
            a = k * TAU / 16
            q = 11 if k % 2 else 9
            s.glow.append(("l", (x + 7 * math.cos(a), 26 + 7 * math.sin(a), x + q * math.cos(a), 26 + q * math.sin(a)), (255, 208, 96), True))
        s.d.ellipse((x - 7, 19, x + 7, 33), fill=(240, 184, 70))
        robed(s, x, (246, 228, 188))
        limb(s, (246, 228, 188), x - 5, 32, x - 9, 37, x - 3, 38), limb(s, (246, 228, 188), x + 5, 32, x + 9, 37, x + 3, 38)
        for k in range(-3, 4):  # her sheaf
            d.line((x + k * .4, 41, x + k * 1.6, 31), fill=GOLD)
        s.lamp(x, 26, 30, (1, .8, .4), .9)
    s.ground((186, 142, 82), (166, 122, 68), "earth", r)
    for x in range(14, W, 37):  # sunflowers
        if not any(abs(x - q) < 30 for q in A + STATUES):
            sw = round(wave(t, x * .01))
            d.line((x, G + 2, x + sw, 38), fill=(96, 138, 62)), d.line((x, 45, x + 3, 43), fill=(120, 162, 76))
            d.ellipse((x - 3 + sw, 33, x + 3 + sw, 39), fill=(252, 200, 56)), d.ellipse((x - 1 + sw, 35, x + 1 + sw, 37), fill=(112, 68, 40))
    for i in range(30):  # chaff on the wind
        u = (t + i * .137) % 1
        s.glow.append(("p", ((i * 71 + u * 80) % W, 20 + i * 7 % 26 + 2 * wave(u, i * .3)), (255, 236, 160), True))


def aurel(s, r):
    d, t = s.d, s.t
    ts.roofline(s, r, 32, (176, 160, 168))
    for x in A + (CX - 420,):  # the counting house: marble front, gold dome
        s.box(x - 44, 27, x + 44, G, MARBLE)
        s.d.pieslice((x - 20, 8, x + 20, 46), 180, 360, fill=GOLD), s.d.pieslice((x + 4, 9, x + 20, 46), 200, 360, fill=shade(GOLD, .78))
        d.arc((x - 16, 11, x + 8, 40), 190, 260, fill=(255, 244, 190))
        s.box(x - 47, 25, x + 47, 28, shade(MARBLE, 1.05))
        for q in range(x - 42, x + 40, 14):
            ts.column(s, q, 31, G, MARBLE, 4)
            if abs(q + 9 - x) > 8:
                s.win(q + 7, 33, 5, 10, frame=(206, 176, 118))
        d.rectangle((x - 5, 33, x + 7, G), fill=(96, 54, 50)), d.rectangle((x - 4, 34, x + 6, G), fill=(206, 152, 62))
        d.line((x + 1, 34, x + 1, G), fill=(120, 78, 40))
        s.lamp(x, 38, 34)
    for x in B:  # the great scales, tipping
        tip = 3 * wave(t)
        s.box(x - 9, G - 4, x + 9, G, MARBLE), s.box(x - 1, 21, x + 1, G - 4, GOLD)
        d.ellipse((x - 2, 17, x + 2, 21), fill=GOLD)
        d.line((x - 18, 23 + tip, x + 18, 23 - tip), fill=shade(GOLD, 1.15), width=2)
        for q, y in ((x - 18, 23 + tip), (x + 18, 23 - tip)):
            d.line((q, y, q - 6, y + 12), fill=(176, 128, 56)), d.line((q, y, q + 6, y + 12), fill=(176, 128, 56))
            d.pieslice((q - 8, y + 6, q + 8, y + 18), 0, 180, fill=GOLD)
            for k in range(3):
                d.ellipse((q - 6 + k * 4, y + 9 - k % 2 * 2, q - 3 + k * 4, y + 12 - k % 2 * 2), fill=(255, 226, 120), outline=(186, 128, 44))
    for x in C + (CX + 340,):  # heaps of coin in open strongboxes
        s.box(x, G - 10, x + 22, G + 1, (128, 72, 58)), d.rectangle((x + 9, G - 10, x + 13, G - 5), fill=GOLD)
        d.pieslice((x + 1, G - 18, x + 21, G - 2), 180, 360, fill=(246, 200, 84))
        for k in range(9):
            d.point((x + 3 + k * 2, G - 12 - k * 5 % 5), fill=(255, 240, 170) if (k + int(t * 12)) % 4 == 0 else (196, 138, 48))
        s.d.rectangle((x, G - 10, x + 22, G - 9), fill=GOLD)
    for x in STATUES:
        plinth(s, x, MARBLE)
        gold = (236, 184, 76)
        robed(s, x, gold, 7, 6)
        d.rectangle((x - 3, 22, x + 3, 24), fill=(255, 236, 150))
        limb(s, gold, x - 5, 32, x - 11, 29), limb(s, gold, x + 5, 32, x + 11, 29)
        for q, k in ((x - 12, 1), (x + 12, -1)):
            y = 30 + round(1.4 * wave(t) * k)
            d.line((q, y - 2, q - 3, y + 6), fill=(150, 104, 44)), d.line((q, y - 2, q + 3, y + 6), fill=(150, 104, 44))
            d.rectangle((q - 4, y + 6, q + 4, y + 7), fill=(255, 224, 122))
        s.lamp(x, 30, 28)
    s.ground((222, 208, 190), (194, 172, 158), "tile", r)
    for i in range(18):  # glints
        if (t * 3 + i * .37) % 1 < .22:
            x, y = (i * 53 + 20) % W, 22 + i * 11 % 30
            s.glow += [("l", (x - 1, y, x + 1, y), (255, 250, 214), True), ("l", (x, y - 1, x, y + 1), (255, 250, 214), True)]


def meridane(s, r):
    d, t = s.d, s.t
    for y in range(30, G + 1):  # the sea to the horizon
        k = (y - 30) / 20
        d.line((0, y, W, y), fill=tuple(int(a + (b - a) * k) for a, b in zip((112, 186, 204), (38, 120, 158))))
    rr = random.Random(4)
    for i in range(170):
        x, y, ph = rr.randrange(W), rr.randint(31, G), rr.random()
        b = wave(t, ph)
        if b > .2:
            d.line((x, y, x + b * (y - 26) * .4, y), fill=(196, 236, 236))
    st, coral = (158, 196, 192), [(236, 112, 124), (248, 164, 118), (186, 118, 196)]
    for x in A + (CX - 420,):  # the drowned temple's front
        s.box(x - 40, 27, x + 40, 31, st)
        d.polygon([(x - 44, 27), (x, 13), (x + 44, 27)], fill=st), d.polygon([(x - 34, 26), (x, 16), (x + 34, 26)], fill=shade(st, .7))
        d.line((x - 44, 27, x, 13), fill=shade(st, 1.2))
        d.pieslice((x - 7, 17, x + 7, 32), 180, 360, fill=(250, 222, 206))
        for k in (-4, 0, 4):
            d.line((x, 25, x + k, 19), fill=(214, 150, 150))
        for q in (-37, -21, -5, 11, 31):
            ts.column(s, x + q, 33, G, st, 5)
            d.rectangle((x + q, 45, x + q + 5, 46 + round(wave(t, q * .1))), fill=(104, 152, 128))
    for i, x in enumerate(B + C + (CX + 110, CX - 128, CX + 360)):  # sea stacks grown with coral
        d.polygon([(x - 13, G), (x - 8, 40), (x - 2, 36), (x + 6, 38), (x + 13, G)], fill=(84, 100, 124))
        d.polygon([(x - 13, G), (x - 8, 40), (x - 2, 36), (x - 3, G)], fill=(112, 132, 152))
        c = coral[i % 3]
        for q, h in ((-6, 9), (0, 13), (6, 8)):
            d.line((x + q, 40, x + q, 40 - h), fill=c, width=2), d.line((x + q, 40 - h // 2, x + q + 4, 37 - h), fill=c), d.line((x + q, 40 - h // 2, x + q - 3, 38 - h), fill=shade(c, 1.2))
        f = round(wave(t, i * .3) * 2)
        d.line((x - 16 - f, G - 1, x + 16 + f, G - 1), fill=(236, 252, 248))
    for i, x in enumerate((CX + 196, CX - 214, CX - 20)):  # a fish leaps
        u = (t * 2 + i * .35) % 1
        if u < .45:
            k = u / .45
            fx, fy = x + 26 * k, 46 - 22 * math.sin(math.pi * k)
            dy = -3 * math.cos(math.pi * k)
            d.line((fx - 3, fy - dy, fx + 3, fy + dy), fill=(226, 240, 246), width=3), d.line((fx - 5, fy - dy - 1, fx - 5, fy - dy + 2), fill=(150, 190, 212))
    for x in STATUES:
        plinth(s, x, st)
        c = (92, 176, 190)
        d.line((x + 11, 18, x + 11, G - 8), fill=(244, 206, 118))  # the trident
        d.line((x + 8, 18, x + 8, 22, x + 14, 22, x + 14, 18), fill=(244, 206, 118))
        robed(s, x, c, 9, 5)
        for k in (-3, 0, 3):
            d.line((x + k, 24, x + k * 1.4, 19), fill=(240, 118, 132))
        limb(s, c, x + 5, 32, x + 10, 33), limb(s, c, x - 5, 32, x - 9, 38)
        for k in range(3):  # her hem is a wave
            d.arc((x - 10 + k * 7, 38, x - 3 + k * 7, 45), 180, 360, fill=(226, 250, 246))
        s.lamp(x, 30, 32, (.5, .95, 1), .8)
    s.ground((222, 204, 162), (202, 180, 136), "sand", r)
    for x in range(0, W):  # foam at the sand's edge
        y = G + 1 + 1.4 * wave(t, x / 70) + math.sin(x * .3) * .6
        d.line((x, G, x, y), fill=(120, 196, 204)), d.point((x, y), fill=(244, 254, 250))
    for i in range(24):
        x, y, c = i * 41 % W, G + 6 + i * 5 % 9, coral[i % 3]
        d.pieslice((x, y, x + 5, y + 5), 180, 360, fill=shade(c, 1.1))


def varkhul(s, r):
    d, t = s.d, s.t
    ts.hills(s, 31, (112, 84, 92), 6, 38)
    for x in A + (CX - 420,):  # the fire mountain, lava down its face
        d.polygon([(x - 64, G), (x - 14, 13), (x + 14, 13), (x + 64, G)], fill=(78, 60, 68)), d.polygon([(x - 64, G), (x - 14, 13), (x - 4, 13), (x - 24, G)], fill=(98, 76, 82))
        s.glow.append(("poly", [(x - 13, 13), (x + 13, 13), (x + 9, 17), (x - 9, 17)], (255, 176, 66), True))
        for a in (-1, 0, 1):
            p = [(x + a * 5, 16)]
            for k in range(1, 9):
                p.append((x + a * (5 + k * 3.4) + 2 * math.sin(k * 1.9 + a), 16 + k * 4.2))
            for q in range(8):
                hot = (q - t * 8 + a) % 4 < 1.3
                s.glow.append(("l", p[q] + p[q + 1], (255, 214, 96) if hot else (240, 98, 36), True))
                s.glow.append(("l", (p[q][0] + 1,) + p[q][1:] + (p[q + 1][0] + 1,) + p[q + 1][1:], (255, 150, 52) if hot else (206, 62, 30), True))
        s.lamp(x, 22, 52, ts.FIRE, .7, True, True)
        s.smoke += [(x, 13)] * 1
    iron = (96, 100, 112)
    for i, x in enumerate(B + (CX + 372,)):  # the giants' forge: an anvil on basalt, a hammer falling
        s.box(x - 13, G - 7, x + 13, G, (74, 66, 76))
        d.polygon([(x - 20, 33), (x + 14, 33), (x + 14, 37), (x + 6, 39), (x + 8, 43), (x - 8, 43), (x - 6, 39), (x - 12, 37)], fill=iron)
        d.line((x - 20, 33, x + 14, 33), fill=shade(iron, 1.5))
        u = (t * 2 + i * .5) % 1
        y = 17 + (14 * min(1, (u / .15) ** 2) if u < .15 else 14 - 14 * min(1, (u - .15) / .6))
        s.box(x - 5, y - 6, x + 5, y + 1, (126, 130, 142)), d.line((x, 8, x, y - 6), fill=(134, 96, 62), width=2)
        if .13 < u < .3:
            for k in range(9):
                a = math.pi * k / 8
                q = 4 + (u - .13) * 70
                s.glow.append(("p", (x + math.cos(a) * q, 32 - math.sin(a) * q * .7), (255, 220, 120), True))
        s.glow.append(("r", (x - 4, 31, x + 4, 32), (255, 150, 56), True))
        s.lamp(x, 32, 28, ts.FIRE, .8, True, True)
    for x in C + (CX + 116, CX - 210):  # basalt columns, chains between
        for k, h in enumerate((16, 24, 20, 11)):
            c = shade((82, 72, 84), 1 - k % 2 * .12)
            s.box(x + k * 6, G - h, x + k * 6 + 5, G, c)
        for k in range(12):
            q = x + 24 + k * 3
            y = 30 + 7 * math.sin(math.pi * k / 11) + wave(t, x * .1) * (.5 if 2 < k < 9 else 0)
            d.rectangle((q, y, q + 1, y + (k % 2)), fill=(142, 146, 158))
    for x in STATUES:  # the smith: broad, bearded, both hands on his hammer
        c = (124, 126, 140)
        plinth(s, x, (92, 82, 92))
        d.polygon([(x - 10, 29), (x + 10, 29), (x + 8, G - 8), (x - 8, G - 8)], fill=c)
        d.polygon([(x + 2, 29), (x + 10, 29), (x + 8, G - 8), (x + 2, G - 8)], fill=shade(c, .74))
        d.ellipse((x - 5, 19, x + 5, 30), fill=c), d.polygon([(x - 5, 26), (x + 5, 26), (x + 3, 36), (x, 39), (x - 3, 36)], fill=(196, 122, 74))
        s.glow += [("p", (x - 2, 24), (255, 170, 60), True), ("p", (x + 2, 24), (255, 170, 60), True), ("l", (x - 6, 33, x - 4, 37, x - 6, 41), (255, 130, 44), True), ("l", (x + 6, 34, x + 5, 38), (255, 130, 44), True)]
        s.box(x - 6, 40, x + 6, 44, (86, 88, 100)), d.line((x, 34, x, 40), fill=(134, 96, 62), width=2)
        limb(s, c, x - 10, 31, x - 9, 37, x - 1, 38), limb(s, c, x + 10, 31, x + 9, 37, x + 1, 38)
        s.lamp(x, 34, 24, ts.FIRE, .4, True, True)
    s.ground((84, 74, 84), (70, 60, 72), "cobble", r)
    for i in range(15):  # cracks that glow
        x, y = i * 67 + 20, G + 4 + i * 5 % 8
        c = (255, 150, 56) if wave(t, i * .3) > 0 else (222, 92, 36)
        s.glow.append(("l", (x, y, x + 5, y + 2, x + 9, y + 1, x + 14, y + 3), c, True))
    for i in range(26):  # embers
        u = (t * 2 + i * .173) % 1
        s.glow.append(("p", ((i * 47 + 6 * math.sin(u * 6 + i)) % W, 52 - u * 40), (255, 176, 80) if i % 2 else (246, 110, 44), True))


def pellwick(s, r):
    d, t = s.d, s.t
    ts.hills(s, 30, (84, 128, 128), 5, 50), ts.hills(s, 38, (66, 106, 100), 3, 31, 1)
    bright = [(232, 90, 84), (250, 196, 78), (98, 190, 172), (186, 122, 214)]
    for i, x in enumerate(A + (CX - 420,)):  # a striped tent of chance, its wheel turning
        for k in range(8):
            q0, q1 = x - 36 + k * 9, x - 27 + k * 9
            c = (128, 72, 156) if k % 2 else (246, 226, 180)
            d.polygon([(x - 6 + k * 1.5, 14), (x - 4.5 + k * 1.5, 14), (q1, 32), (q0, 32)], fill=c)
            d.rectangle((q0 + 2, 32, q1 + (2 if k < 7 else -2), G), fill=shade(c, .86)), d.pieslice((q0, 29, q1, 36), 0, 180, fill=c)
        s.flag(x, 9, bright[1], 9, 4), d.line((x, 8, x, 15), fill=(96, 68, 52))
        for k in range(8):
            a = 45 * k + t * 45
            d.pieslice((x - 9, 34 - 1, x + 9, 51), a, a + 45, fill=bright[k % 4])
        d.ellipse((x - 9, 33, x + 9, 51), outline=GOLD), d.ellipse((x - 1, 41, x + 1, 43), fill=GOLD), d.polygon([(x - 2, 30), (x + 2, 30), (x, 35)], fill=(250, 246, 232))
        s.lamp(x, 36, 40)
    for i, x in enumerate(B + C + (CX + 340,)):  # crooked trees hung with lanterns
        p = [(x, G), (x + 3, 42), (x - 2, 34), (x + 4, 26), (x + 1, 18)]
        d.line(p, fill=(92, 66, 74), width=4), d.line([(a - 1, b) for a, b in p], fill=(124, 92, 92))
        for q, y, k in ((-14, 21, 8), (13, 20, 9), (0, 15, 10)):
            d.ellipse((x + q - k, y - 6, x + q + k, y + 5), fill=(62, 120, 98)), d.ellipse((x + q - k, y - 6, x + q + k * .4, y + 1), fill=(88, 150, 112))
        for k, (q, y) in enumerate(((-16, 29), (-7, 33), (12, 28), (19, 32))):
            sw = round(wave(t, k * .27 + i * .1))
            c = bright[(k + i) % 4]
            d.line((x + q, y - 6, x + q + sw, y), fill=(70, 54, 60))
            s.d.rectangle((x + q - 2 + sw, y, x + q + 2 + sw, y + 5), fill=c), s.glow.append(("r", (x + q - 2 + sw, y, x + q + 2 + sw, y + 5), c, False)), s.glow.append(("r", (x + q - 1 + sw, y + 1, x + q + sw, y + 4), shade(c, 1.4), True))
            s.lamp(x + q, y + 3, 17, tuple(v / 255 for v in c), .8)
    for i, x in enumerate((CX + 116, CX - 132, CX + 262, CX - 210)):  # dice as big as crates
        y = G - 12 - (4 if (t * 2 + i * .5) % 1 < .12 else 0)
        s.box(x, y, x + 12, y + 12, (246, 238, 220))
        for k in ((3, 3), (9, 9), (6, 6), (9, 3), (3, 9))[:(5, 3, 2, 5)[i]]:
            d.rectangle((x + k[0] - 1, y + k[1] - 1, x + k[0], y + k[1]), fill=(196, 58, 62))
    for x in STATUES:
        plinth(s, x, (150, 140, 156))
        c = (104, 168, 104)
        robed(s, x, c, 8, 6, head=False)
        d.polygon([(x - 5, 25), (x - 10, 18), (x - 3, 21)], fill=GOLD), d.polygon([(x + 5, 25), (x + 10, 18), (x + 3, 21)], fill=GOLD)
        d.ellipse((x - 6, 20, x + 6, 32), fill=(134, 204, 122))
        for q in (-3, 2):
            s.glow.append(("l", (x + q - 1, 25, x + q + 1, 25), (255, 240, 150), True))
        d.arc((x - 4, 23, x + 4, 30), 20, 160, fill=(36, 48, 40), width=2)
        limb(s, c, x + 5, 33, x + 11, 34), limb(s, c, x - 5, 33, x - 8, 38, x - 2, 39)
        u = (t * 2) % 1
        y = 31 - 15 * math.sin(math.pi * u)  # tossing a coin
        w = abs(math.cos(u * 14)) * 2
        s.glow.append(("e", (x + 12 - w, y - 2, x + 12 + w, y + 2), (255, 220, 110), True))
        s.lamp(x, 28, 28, (.7, 1, .55), .8)
    s.ground((92, 112, 88), (78, 98, 82), "grass", r)
    for i in range(20):  # fireflies
        s.glow.append(("p", (i * 49 % W + 6 * wave(t, i * .3), 30 + i * 7 % 22 + 3 * wave(t, i * .17, 2)), (228, 255, 140), False))


def korrath(s, r):
    d, t = s.d, s.t
    ts.hills(s, 29, (176, 126, 112), 5, 58), ts.hills(s, 37, (148, 98, 84), 3, 40, 2)
    red, wall = (196, 52, 46), (150, 118, 108)
    for x in A + (CX - 420,):  # the war gate, hung with a banner
        for q in (x - 40, x + 24):
            s.box(q, 18, q + 16, G, wall)
            for k in range(0, 17, 6):
                s.box(q + k, 14, q + k + 3, 18, wall)
            for y in range(22, G, 5):
                d.line((q + 1, y, q + 15, y), fill=shade(wall, .86))
            s.hang(q + 4, 21, 8, 15, red, GOLD)
        s.box(x - 24, 22, x + 24, G, shade(wall, .92))
        for k in range(-22, 22, 7):
            s.box(x + k, 19, x + k + 3, 22, wall)
        d.pieslice((x - 17, 29, x + 17, 63), 180, 360, fill=(74, 46, 48)), d.rectangle((x - 17, 46, x + 17, G), fill=(74, 46, 48))
        for k in range(-14, 16, 5):
            d.line((x + k, 31 + abs(k) * .5, x + k, G - 5), fill=(116, 112, 120))
        s.torch(x - 21, 33), s.torch(x + 21, 33)
    for i, x in enumerate(B + (CX + 360,)):  # the captured shields and swords
        d.rectangle((x - 17, 24, x - 16, G), fill=(112, 78, 54)), d.rectangle((x + 16, 24, x + 17, G), fill=(112, 78, 54)), d.rectangle((x - 18, 26, x + 18, 27), fill=(142, 100, 68))
        for k, c in enumerate(((66, 98, 150), (214, 172, 80), (92, 136, 84))):
            q = x - 12 + k * 12
            d.ellipse((q - 5, 29, q + 5, 40), fill=c, outline=(206, 204, 210)), d.ellipse((q - 1, 33, q + 1, 36), fill=(236, 232, 226))
        for k in range(7):
            q = x - 15 + k * 5
            d.line((q, 42, q + 1, G), fill=(204, 210, 220)), d.line((q - 1, 42, q + 2, 42), fill=GOLD), d.point((q, 41), fill=(112, 70, 48))
    for i, x in enumerate(C + (CX + 108, CX - 134, CX + 196, CX - 216, CX + 400)):  # banners streaming from spears
        d.line((x, 16, x, G + 1), fill=(120, 84, 56)), d.line((x + 1, 16, x + 1, G + 1), fill=(88, 60, 44)), d.polygon([(x - 1, 17), (x + 2, 17), (x + .5, 11)], fill=(214, 220, 228))
        s.flag(x + 2, 19, red if i % 2 else (142, 34, 40), 19, 11, GOLD)
    for i, x in enumerate((CX + 128, CX - 150, CX + 250)):  # braziers
        d.line((x - 4, G, x, 43, x + 4, G), fill=(66, 58, 62)), d.polygon([(x - 6, 40), (x + 6, 40), (x + 3, 45), (x - 3, 45)], fill=(84, 74, 78))
        s.flame(x, 40, 7), s.lamp(x, 37, 34, ts.FIRE, 1, True)
    for x in STATUES:  # armoured, both hands on a great sword
        plinth(s, x, (134, 112, 108))
        c = (164, 152, 158)
        k = round(wave(t))
        d.polygon([(x - 6, 30), (x + 6, 30), (x + 12 + k, G - 8), (x - 10 + k, G - 8)], fill=(178, 44, 42))
        d.polygon([(x - 6, 30), (x + 6, 30), (x + 4, 40), (x + 5, G - 8), (x - 5, G - 8), (x - 4, 40)], fill=c), d.polygon([(x + 1, 30), (x + 6, 30), (x + 4, 40), (x + 5, G - 8), (x + 1, G - 8)], fill=shade(c, .76))
        d.ellipse((x - 9, 28, x - 3, 34), fill=shade(c, 1.2)), d.ellipse((x + 3, 28, x + 9, 34), fill=shade(c, .9))
        d.rectangle((x - 3, 21, x + 3, 29), fill=c), d.line((x - 2, 25, x + 2, 25), fill=(46, 34, 38)), d.line((x, 25, x, 28), fill=(46, 34, 38))
        d.line((x, 20, x - 4 + k, 18, x - 8 + k, 22), fill=(222, 62, 50), width=2)
        d.line((x, 35, x, G - 8), fill=(232, 236, 244), width=2), d.line((x - 4, 35, x + 4, 35), fill=GOLD), d.line((x, 31, x, 34), fill=(112, 70, 48), width=2)
        s.lamp(x, 30, 26, ts.FIRE, .7)
    s.ground((158, 112, 86), (138, 94, 74), "earth", r)


def morvaine(s, r):
    d, t = s.d, s.t
    ts.hills(s, 30, (132, 126, 152), 5, 70), ts.hills(s, 38, (104, 98, 126), 3, 44, 1)
    st = (150, 146, 164)
    for x in A + (CX - 420,):  # the mausoleum, a cold light inside
        s.box(x - 26, 27, x + 26, G, st)
        d.polygon([(x - 31, 27), (x, 14), (x + 31, 27)], fill=shade(st, 1.08)), d.polygon([(x, 14), (x + 31, 27), (x, 27)], fill=shade(st, .84))
        for q in (-24, -14, 10, 20):
            ts.column(s, x + q, 30, G, st, 4)
        d.pieslice((x - 7, 31, x + 7, 45), 180, 360, fill=(46, 40, 62)), d.rectangle((x - 7, 38, x + 7, G), fill=(46, 40, 62))
        s.glow.append(("e", (x - 2, 39, x + 2, 46), (150, 210, 236), True)), s.glow.append(("p", (x, 38 - (t * 24 // 3) % 2), (226, 250, 255), True))
        s.lamp(x, 42, 34, ts.COLD, .8, True, True)
        for q in (-28, 28):  # mourning veils
            for k in range(20):
                sw = round(1.6 * wave(t, -k / 24) * k / 20)
                d.line((x + q - 3 + sw, 27 + k, x + q + 3 + sw, 27 + k), fill=shade((84, 66, 108), 1.0 if k % 5 else 1.25))
    for i, x in enumerate(B + (CX + 366, CX - 200)):  # bare willows
        d.line((x, G, x + 1, 36, x - 3, 24), fill=(66, 56, 72), width=4)
        for k, (q, y) in enumerate(((-18, 18), (-9, 13), (4, 14), (15, 19))):
            d.line((x, 34, x + q * .5, y + 3, x + q, y), fill=(78, 66, 84), width=2)
            for j in range(5):
                a = x + q - 4 + j * 3
                d.line((a, y + 1, a + wave(t, j * .2 + k * .3), y + 11 + j * 5 % 9), fill=(104, 92, 116))
    for x in (CX + 134, CX - 150):  # ravens
        f = (t * 3 + x * .01) % 1 < .3
        d.ellipse((x, 40, x + 6, 44), fill=(34, 30, 44)), d.ellipse((x + 4, 37 + f, x + 8, 41 + f), fill=(34, 30, 44)), d.point((x + 9, 39 + f), fill=(150, 140, 120))
        s.box(x - 1, 45, x + 8, G, shade(st, .8))
    for i in range(34):  # graves, a candle at every third
        x = i * 29 + r.randint(-5, 5)
        if any(abs(x - q) < 36 for q in A) or any(-20 < x - q < 14 for q in STATUES):
            continue
        h, c = r.randint(8, 13), shade(st, r.uniform(.78, 1.05))
        if i % 4 == 1:
            d.rectangle((x + 3, G - h - 3, x + 5, G), fill=c), d.rectangle((x, G - h + 1, x + 8, G - h + 3), fill=c)
        else:
            d.pieslice((x, G - h, x + 8, G - h + 8), 180, 360, fill=c), d.rectangle((x, G - h + 4, x + 8, G), fill=c), d.line((x + 2, G - h + 5, x + 6, G - h + 5), fill=shade(c, .65))
        if i % 3 == 0:
            d.rectangle((x + 11, G - 3, x + 12, G + 1), fill=(236, 228, 214))
            s.glow.append(("l", (x + 11, G - 6 + int(t * 12 + i) % 2, x + 11, G - 4), (178, 220, 255), True))
            s.lamp(x + 11, G - 5, 16, ts.COLD, .7, True, True)
    for x in STATUES:  # veiled head to foot, a flame in her hands
        plinth(s, x, st)
        c = (112, 92, 140)
        k = wave(t)
        d.polygon([(x, 20), (x + 5, 23), (x + 7, 32), (x + 11 + k, G - 8), (x - 11 + k, G - 8), (x - 7, 32), (x - 5, 23)], fill=c)
        d.polygon([(x + 1, 21), (x + 5, 23), (x + 7, 32), (x + 11 + k, G - 8), (x + 4, G - 8)], fill=shade(c, .72))
        for q in (-6, -2, 3):
            d.line((x + q * .4, 31, x + q + k, G - 8), fill=shade(c, 1.3))
        d.ellipse((x - 3, 23, x + 3, 30), fill=(222, 214, 224)), d.point([(x - 1, 26), (x + 1, 26)], fill=(56, 42, 70)), d.line((x - 4, 22, x + 4, 22), fill=shade(c, 1.4))
        d.rectangle((x - 3, 37, x + 3, 38), fill=(222, 214, 224))
        s.glow += [("e", (x - 1, 32, x + 1, 36), (150, 210, 255), True), ("p", (x, 31 - int(t * 12) % 2), (236, 250, 255), True)]
        s.lamp(x, 33, 34, ts.COLD, 1, True, True)
    s.ground((104, 100, 116), (90, 86, 104), "earth", r)
    for y, k, c in ((46, 1, 70), (51, -1, 60)):  # mist
        for i in range(12):
            x = (i * 90 + k * t * 90) % (W + 90) - 60
            s.im.alpha_composite(ts.Image.new("RGBA", (60, 2), (214, 210, 232, c)), (max(0, int(x)), y + i % 2 * 2))
    for i in range(34):  # ash falling
        u = (t + i * .29) % 1
        d.point(((i * 31 + 5 * math.sin(u * 8 + i)) % W, 14 + u * 44), fill=(206, 200, 210))


PLACES = dict(none=none, solenne=solenne, aurel=aurel, meridane=meridane, varkhul=varkhul, pellwick=pellwick, korrath=korrath, morvaine=morvaine)
ts.OTHERS.update(PLACES)
ts.HAZE.update(none=.12, pellwick=.06, varkhul=.06)
ts.VEIL.update(varkhul=(96, 34, 26, 90), morvaine=(66, 56, 92, 96))


def fx(ids):
    """Spec name -> its BackdropFx loops for these gods' shrines (backdrops.py draws one per job)."""
    return ts.fx(ids, "farmstrip_shrine_%s_%s", {god: ("shrine_" + god,) for god in ids})
