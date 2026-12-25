"""What Foraging picks in the strip over the list (WorkScene.cs strip mode; mockups/forage-strip): clips(), per plant.

- In a TALL px frame, the plant's middle PX px in (it stands under the forager's hand once WorkScene has placed the frame as
  a tall tree's): "tall" (0-4 picked), "sway0".."sway4", "shake0".."shake4", "fell" (the fifth pick: bare), "stump", "grow".
- In a TALL px frame that starts TOSS px left of the forager's own (WorkScene.TossAt: keep the two in step): "burst" (leaves
  flying off), "find" (and the pick, from the fist over the shoulder into the basket), "weed" (thrown away past it).
- "creel": 0-5 of the real item in the basket on the forager's back, drawn behind them.
A new plant needs its branch in plant() (CONTENT_RULES.md). The places are forage_strip.py, the forager forage_pose.py."""
import math
import random

from PIL import Image, ImageDraw

from .chore_poses import outline, shade
from . import forage_fibres
from .forage_strip import FIBRES, PLANTS, TAU, ball, bees, comb, nest, shroom

TALL, BASE, PX = 96, 94, 43    # the frame, the ground in it, the plant's middle
TOSS = -24                     # where the toss's frame starts, in the forager's
PICKS = 5
UNIT = (-11, -5, 1, 7, 13)     # its parts, the nearest picked first
GLOW = {"glowcap_hollow": (80, 236, 230), "starbloom_glade": (255, 236, 170), "sunfruit_bush": (255, 190, 70), "wild_hive": (255, 190, 70),
        "nightbloom_dell": (176, 208, 255), "rift_cocoons": (90, 200, 255)}


def soil(d, c=(104, 70, 46), wd=19):
    d.ellipse((PX - wd, BASE - 4, PX + wd, BASE + 2), fill=c)
    d.line((PX - wd + 4, BASE - 4, PX + wd - 6, BASE - 4), fill=shade(c, 1.3))


def plant(pid, grown, k, t):
    """The plant with its parts grown so far; k: how hard it shakes (px at the top)."""
    im = Image.new("RGBA", (TALL, TALL))
    leaf = PLANTS[pid]["leaf"]
    l = Image.new("RGBA", (TALL, TALL))
    d = ImageDraw.Draw(l)
    sw = lambda h: round((k + .9 * math.sin(TAU * t)) * h / 26)
    if pid in FIBRES:
        forage_fibres.PLANTS[pid](d, PX, BASE, grown, sw, t, leaf)
    elif pid in ("flax_patch", "flax_field", "starbloom_glade", "marsh_herb_beds", "silverbark_thicket"):
        soil(d, {"starbloom_glade": (62, 56, 96), "silverbark_thicket": (84, 80, 88), "marsh_herb_beds": (70, 64, 54)}.get(pid, (104, 70, 46)))
        for i, (u, g) in reversed(list(enumerate(zip(UNIT, grown)))):
            x, y = PX + u, BASE - 1 - i % 2
            tall = {"flax_patch": 25, "flax_field": 30, "starbloom_glade": 23, "marsh_herb_beds": 19, "silverbark_thicket": 34}[pid] - (i * 5) % 7
            h = max(2, round(tall * g))
            if pid == "silverbark_thicket":  # saplings
                s = sw(h)
                for j in range(h):
                    q = round(s * j / h)
                    d.line((x + q - 1, y - j, x + q + 1, y - j), fill=(236, 242, 250))
                    d.point((x + q + 1, y - j), fill=(160, 176, 196))
                    if j % 6 == 3:
                        d.point((x + q - 1, y - j), fill=(84, 92, 112))
                if g < .1:
                    d.line((x - 1, y - 2, x + 1, y - 2), fill=(250, 226, 190))
                if g > .35:
                    ball(d, x + s, y - h, 5.5 * g, 5 * g, leaf, i + 3)
                    ball(d, x + s - 2, y - h + 7, 3.5 * g, 3 * g, leaf, i + 8)
                continue
            if g > .1:
                c = {"starbloom_glade": (58, 84, 104), "marsh_herb_beds": (52, 104, 74)}.get(pid, (66, 108, 54))
                for q in range(int(h * .74)):
                    z = round(sw(h) * q / h)
                    d.line((x - 3 + z, y - q, x + 3 + z, y - q), fill=c)
            for j, off in enumerate((-2, 0, 2)):
                hh = max(1, h - (j * 3 + i) % 4 * (g > .3))
                s = sw(hh) + round((off * hh) / 26)
                c = {"starbloom_glade": (104, 156, 140), "marsh_herb_beds": (84, 150, 96)}.get(pid, (112, 162, 72))
                d.line((x + off, y, x + off + s, y - hh), fill=shade(c, (.8, 1, 1.2)[j]))
                X, Y = x + off + s, y - hh
                if g < .1:
                    d.point((X, Y), fill=(226, 206, 140))
                elif pid == "marsh_herb_beds":
                    for q in range(1, hh, 3):
                        z = round(s * q / hh)
                        d.line((x + off + z - 2, y - q, x + off + z + 2, y - q), fill=(128, 204, 128) if q > hh * .5 else (88, 160, 100))
                    if j == 1 and g > .7:
                        d.rectangle((X, Y - 3, X + 1, Y), fill=(188, 146, 236))
                        d.point((X, Y - 4), fill=(222, 196, 255))
                elif g > .55:
                    c = (112, 146, 250) if pid != "starbloom_glade" else (255, 246, 206)
                    if pid == "starbloom_glade" and j != 1:
                        d.line((X - 1, Y, X + 1, Y), fill=(196, 180, 240))
                        continue
                    z = 2 if pid == "starbloom_glade" or j == 1 else 1
                    d.line((X - z, Y, X + z, Y), fill=c)
                    d.line((X, Y - z, X, Y + z), fill=shade(c, 1.15))
                    if z == 1 or pid != "starbloom_glade":
                        d.rectangle((X - 1, Y - 1, X + 1, Y + 1), fill=(128, 160, 255) if j != 1 else (168, 192, 255))
                    d.point((X, Y), fill=(255, 236, 150) if pid != "starbloom_glade" else (255, 255, 255))
                    if pid == "flax_field" and hh > 14:
                        d.rectangle((X - 1, Y + 4, X, Y + 5), fill=(146, 170, 255))
    elif pid in ("berry_bush", "cotton_bush", "sunfruit_bush"):
        s = sw(24)
        for q, (dx, dy, rx, ry) in enumerate(((-9, 9, 10, 9), (11, 9, 10, 9), (1, 14, 13, 13), (-5, 20, 8, 7), (7, 19, 8, 7))):
            ball(d, PX + dx + round(s * dy / 24), BASE - dy, rx, ry, leaf, 40 + q)
        for i, g in enumerate(grown):  # five clusters
            x, y = [(-12, 9), (-5, 20), (1, 9), (8, 19), (14, 9)][i]
            x, y = PX + x + round(s * y / 24), BASE - y
            if g < .25:
                d.point((x, y), fill=shade(leaf[0], .8))
                continue
            for j, (a, b) in enumerate(((-2, 0), (2, 1), (0, -3))):
                X, Y = x + a, y + b
                if pid == "berry_bush":
                    c = (222, 48, 78) if g > .8 else (196, 196, 96)
                    d.rectangle((X, Y, X + 2, Y + 2), fill=c)
                    d.point((X + 2, Y + 2), fill=shade(c, .65))
                    d.point((X, Y), fill=shade(c, 1.5))
                elif pid == "cotton_bush":
                    if g > .8:
                        d.ellipse((X - 1, Y - 1, X + 2, Y + 2), fill=(255, 252, 244))
                        d.point((X + 2, Y + 2), fill=(206, 200, 196))
                        if j == 1:
                            d.line((X - 1, Y + 3, X + 1, Y + 3), fill=(126, 88, 52))
                    else:
                        d.rectangle((X, Y, X + 1, Y + 1), fill=(150, 176, 90))
                elif j == 0:  # one fat sunfruit
                    c = (255, 170, 40) if g > .8 else (190, 196, 70)
                    q = 3.2 * g
                    d.ellipse((x - q, y - q, x + q, y + q), fill=c)
                    d.arc((x - q, y - q, x + q, y + q), 0, 110, fill=shade(c, .74))
                    d.rectangle((x - 2, y - 2, x - 1, y - 1), fill=(255, 236, 150))
                    d.point((x, y - q - 1), fill=(120, 150, 60))
    elif pid in ("mushroom_ring", "glowcap_hollow"):
        glow = pid == "glowcap_hollow"
        moss = [(36, 66, 60), (48, 92, 78), (66, 120, 96), (98, 160, 124)] if glow else [(44, 74, 44), (62, 102, 52), (88, 134, 62), (124, 168, 82)]
        for y in range(9):
            q = 20 * math.sqrt(1 - ((8 - y) / 9.0) ** 2) if y else 9
            for x in range(int(PX - q), int(PX + q) + 1):
                d.point((x, BASE - 7 + y), fill=moss[max(0, min(3, 3 - y // 2 + ((x * 7 + y * 3) % 5 == 0)))])
        size = (11, 14, 10, 15, 11)
        for i in (1, 3, 0, 2, 4):
            g = grown[i]
            x, y = PX + UNIT[i] * 1.12, BASE - (4 if i % 2 else 0)
            if g < .2:
                d.rectangle((x - 1, y - 1, x + 1, y), fill=(230, 218, 190))
                continue
            u = .8 + .2 * math.sin(TAU * t + i)
            shroom(d, x + (sw(20) if i % 2 else 0), y, max(3, size[i] * g), shade((64, 206, 226), u) if glow else ((184, 78, 52), (206, 98, 60))[i % 2],
                   (196, 250, 240) if glow else (240, 230, 206))
    elif pid == "nesting_hedge":
        s = sw(24)
        for y in range(BASE - 25, BASE + 1):  # a clipped end of the hedge
            z = round(s * (BASE - y) / 25)
            for x in range(PX - 17, PX + 18):
                if y < BASE - 23 and (x < PX - 15 or x > PX + 15 or (x * 5) % 7 < 2):
                    continue
                n = ((x * 73 + y * 151 + (x * y) % 17 * 31) % 100) / 100
                v = 1.18 - (x - PX + 17) / 80 - ((x + (y // 6) * 5) % 10) / 28 - ((y + 2) % 6) / 16 - (y - BASE + 25) / 80 + (n - .5) * .3
                d.point((x + z, y), fill=tuple(leaf[max(0, min(3, int(v * 4)))]))
        d.ellipse((PX - 8 + s, BASE - 31, PX + 9 + s, BASE - 21), fill=tuple(leaf[0]))
        hop = 2 if abs(k) > .5 else 0
        d.rectangle((PX - 4 + s, BASE - 30 - hop, PX + 4 + s, BASE - 25), fill=(164, 104, 72))  # the bird that lives there
        d.rectangle((PX + 2 + s, BASE - 33 - hop, PX + 6 + s, BASE - 29 - hop), fill=(182, 118, 80))
        d.point((PX + 7 + s, BASE - 31 - hop), fill=(248, 190, 80))
        d.point((PX + 5 + s, BASE - 32 - hop), fill=(24, 16, 12))
        d.rectangle((PX + 1 + s, BASE - 28 - hop, PX + 4 + s, BASE - 26), fill=(236, 206, 164))
        d.line((PX - 7 + s, BASE - 29 - hop, PX - 3 + s, BASE - 28 - hop), fill=(120, 74, 54))
        nest(d, PX + 1 + s, BASE - 22, False, 17)
        for i, g in enumerate(grown):
            feather(d, PX + (-12, -4, 2, 8, 14)[i] + s // 2, BASE - (15, 8, 17, 6, 14)[i], g, i)
    elif pid == "henhouse":
        for y in range(15):  # a heap of straw, a hen on the top
            q = 19 * math.sqrt((y + 2) / 16)
            for x in range(int(PX - q), int(PX + q) + 1):
                v = (x * 5 + y * 11 + (x * y) % 7) % 9
                d.point((x, BASE - 14 + y), fill=((206, 160, 74), (232, 192, 100), (250, 220, 136))[0 if v < 3 else 1 if v < 7 else 2])
        for i in range(12):
            x = PX - 19 + i * 3.4
            d.line((x, BASE - 1, x - 2 + i % 3 * 2, BASE - 5), fill=(250, 224, 144))
        flap = 3 if abs(k) > .5 else 0
        d.ellipse((PX - 8, BASE - 25 - flap, PX + 7, BASE - 13 - flap), fill=(250, 246, 236))
        d.polygon([(PX - 7, BASE - 20 - flap), (PX - 12, BASE - 26 - flap), (PX - 9, BASE - 16 - flap)], fill=(236, 226, 212))
        d.rectangle((PX + 4, BASE - 30 - flap, PX + 8, BASE - 20 - flap), fill=(250, 246, 236))
        d.rectangle((PX + 5, BASE - 32 - flap, PX + 7, BASE - 31 - flap), fill=(222, 58, 50))
        d.rectangle((PX + 9, BASE - 27 - flap, PX + 10, BASE - 26 - flap), fill=(246, 178, 60))
        d.rectangle((PX + 8, BASE - 25 - flap, PX + 8, BASE - 23 - flap), fill=(222, 58, 50))
        d.point((PX + 7, BASE - 28 - flap), fill=(24, 16, 12))
        if flap:
            d.polygon([(PX - 3, BASE - 21), (PX - 9, BASE - 33), (PX + 2, BASE - 22)], fill=(224, 214, 202))
        else:
            d.arc((PX - 5, BASE - 23, PX + 3, BASE - 15), 20, 170, fill=(204, 192, 180))
        for i, g in enumerate(grown):
            feather(d, PX + (-13, -7, 1, 8, 14)[i], BASE - (5, 9, 4, 8, 4)[i], g, i, (255, 252, 246), (206, 128, 74))
    elif pid == "wild_hive":  # a hollow stump, five tongues of comb hanging in it
        s, bark = sw(30), ((58, 38, 28), (98, 68, 46), (138, 100, 66), (178, 136, 90))
        for y in range(38):
            z, q = round(s * y / 38 * .5), 18 + max(0, 5 - y) * .9 - y * .06
            for x in range(int(PX - q), int(PX + q) + 1):
                if y > 33 and math.sin(x * 1.3) * 2.4 + 35 < y:
                    continue
                u = (x - PX + q) / (2 * q)
                v = 3.2 - 3.1 * u + .8 * math.sin(x * 1.9 + math.sin(y * .2 + x) * 1.2)
                d.point((x + z, BASE - y), fill=bark[max(0, min(3, int(v)))])
        z = round(s * .3)
        d.ellipse((PX - 14 + z, BASE - 33, PX + 13 + z, BASE - 3), fill=(98, 68, 46))
        d.ellipse((PX - 13 + z, BASE - 32, PX + 12 + z, BASE - 4), fill=(34, 18, 12))
        for i, g in enumerate(grown):
            x, y, w, h = ((-8, 25, 6, 13), (-4, 28, 6, 17), (1, 30, 7, 21), (5, 28, 6, 17), (9, 25, 5, 12))[i]
            if g > .1:
                comb(d, PX + x + z, BASE - y, w, max(2, h * g))
                if g > .9 and i % 2 == 0:  # honey running off it
                    d.line((PX + x + z, BASE - y + h - 1, PX + x + z, BASE - y + h + 1 + round(1 + math.sin(TAU * t + i))), fill=(255, 206, 84))
            else:
                d.line((PX + x + z - 1, BASE - y, PX + x + z + 1, BASE - y), fill=(150, 82, 22))
        ball(d, PX - 17, BASE - 4, 5, 4, leaf, 4)
        ball(d, PX + 18, BASE - 3, 4, 3, leaf, 7)
        bees(d, PX, BASE - 24, t if not k else t + k * .06, 9, 25, 17, 5)
    else:  # cliffside: a spur of rock with five nests on its ledges
        for y in range(34):
            q = 18 - (33 - y) * .28 + (y // 7 % 2) * 2
            top = BASE - 33 + y
            for x in range(int(PX - q), int(PX + q * (.8 if y < 8 else 1)) + 1):
                u = (x - PX + q) / (2 * q)
                c = (176, 172, 170) if u < .26 else (142, 138, 140) if u < .7 else (102, 98, 108)
                d.point((x, top), fill=shade(c, .78 if y % 7 == 6 else 1.12 if y % 7 == 0 else 1))
        d.line((PX - 8, BASE - 33, PX + 7, BASE - 33), fill=(126, 178, 86))
        for q in (-14, 12, 4):
            d.rectangle((PX + q, BASE - 9 - q % 5 * 3, PX + q + 2, BASE - 8 - q % 5 * 3), fill=(112, 152, 84))
        for i, g in enumerate(grown):
            x, y = PX + (-11, -7, 5, 10, 1)[i], BASE - (4, 18, 11, 25, 33)[i]
            d.line((x - 6, y + 1, x + 6, y + 1), fill=(228, 210, 182))
            if g > .3:
                nest(d, x, y, g > .8, 9 if i < 4 else 11)
    im.alpha_composite(outline(l))
    return im


def feather(d, x, y, g, i, c=(250, 248, 242), q=(196, 186, 178)):
    if g > .3:
        s = 1 if i % 2 else -1
        n = round(9 * g)
        for j in range(n):
            z = round(s * j * .5)
            e = 1 if 1 < j < n - 1 else 0
            d.line((x + z - e, y - j, x + z + e + (1 < j < n - 3), y - j), fill=c)
            d.point((x + z, y - j), fill=q)


def _frame(pid, n, k=0, t=0, grown=None):
    """The plant with n parts picked (or grown so far) in its frame: its shadow, and the light a glowing one throws."""
    im = Image.new("RGBA", (TALL, TALL))
    d = ImageDraw.Draw(im)
    d.ellipse((PX - 20, BASE - 1, PX + 20, BASE + 1), fill=(20, 24, 14, 110))
    grown = grown or [0.0 if i < n else 1.0 for i in range(PICKS)]
    if pid in GLOW:
        lit = 30 + 80 * sum(grown) / PICKS
        for y in range(TALL - 48, TALL):
            for x in range(TALL):
                q = 1 - math.sqrt((x - PX) ** 2 + ((y - BASE + 12) * 1.2) ** 2) / 34
                if q > 0:
                    im.putpixel((x, y), GLOW[pid] + (int(lit * q * math.sqrt(q) * (.88 + .12 * math.sin(TAU * t))) // 8 * 8,))
    im.alpha_composite(plant(pid, grown, k, t))
    return im


HAND, BACK, GROUND = (26, 33), (7, 24), (-12, 37)  # in the forager's frame: the fist, the basket, where a weed lands


def _toss(pid, k, item=None, weed=False):
    """Frame k after the pick: what flies off the plant, and the item from the fist to the basket (a weed: past it)."""
    im = Image.new("RGBA", (TALL, TALL))
    d, r = ImageDraw.Draw(im), random.Random(pid + "bits")
    leaf, x0, y0 = PLANTS[pid]["leaf"], -TOSS, TALL - 48
    cols = [(255, 252, 244), (226, 218, 208)] if pid in ("cotton_bush", "nesting_hedge", "henhouse", "thistle_patch", "moth_cocoons") else [tuple(leaf[2]), tuple(leaf[3]), tuple(leaf[1])]
    if pid in GLOW:
        cols += [GLOW[pid]]
    for i in range(16):
        vx, vy, x = r.uniform(-1.6, 1.6), -r.uniform(.8, 2.6), r.uniform(-9, 7)
        x, y = x0 + 54 + x + vx * (k + 1) * 1.4, BASE - 12 + vy * (k + 1) * 1.6 + .28 * (k + 1) ** 2
        if y < BASE and k < 10:
            d.rectangle((x, y, x + i % 2, y), fill=cols[i % len(cols)])
    if item is None:
        return im
    if k < 2:
        im.alpha_composite(item, (x0 + HAND[0] - 6, y0 + HAND[1] - 13))
        return im
    end, n, up = (GROUND, 10, 24) if weed else (BACK, 9, 19)  # up: just clear of your head, or at 3x it leaves the scene
    u = min(1, (k - 1) / n)
    x = x0 + HAND[0] + (end[0] - HAND[0]) * u
    y = y0 + HAND[1] + (end[1] - HAND[1]) * u - up * math.sin(math.pi * min(1, u * .96))
    b = item.rotate(k * 40, Image.NEAREST, expand=True)
    im.alpha_composite(b, (max(0, int(x - b.width / 2)), max(0, int(y - b.height / 2))))
    return im


def _basket(n, item):
    im = Image.new("RGBA", (48, 48))
    for i in range(n):
        a = item.rotate((20, -25, 40, -10, 15)[i], Image.NEAREST, expand=True)
        im.alpha_composite(a, (max(0, 7 + (-4, 3, 0, -5, 4)[i] - a.width // 2), 27 - (0, 1, 4, 5, 6)[i] - a.height // 2))
    return im


def toss_clips(pid, small):
    """What flies off it, and the basket (a quest step's too: quest_work.py). small: as clips()."""
    return {"burst": [_toss(pid, k) for k in range(10)],
            "find": [_toss(pid, k, small(None, 13)) for k in range(10)],
            "weed": [_toss(pid, k, small("weeds", 13), True) for k in range(13)],
            "creel": [_basket(n, small(None, 11)) for n in range(PICKS + 1)]}


def clips(pid, small):
    """The plant's clips in strip mode. small(item, px): an item as a sprite that size (item None: what the plant gives)."""
    grow = [[max(0.0, min(1.0, (f * 1.2 - i * 1.4) / 8)) for i in range(PICKS)] for f in range(1, 12)]
    out = {"tall": [_frame(pid, n) for n in range(PICKS)],
           "fell": [_frame(pid, PICKS, k) for k in (4, -3, 2, -2, 1, 0)], "stump": [_frame(pid, PICKS)],
           "grow": [_frame(pid, 0, grown=g) for g in grow]}
    out.update(toss_clips(pid, small))
    for n in range(PICKS):
        out["sway%d" % n] = [_frame(pid, n, 0, q / 8) for q in range(8)]
        out["shake%d" % n] = [_frame(pid, n, k) for k in (4, -3, 2, -2, 1)]
    return out
