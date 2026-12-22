"""Mockup: Arcana's work scene as living strips (run from the repo's root, about a minute; add 1-6 for one picture)."""
import functools
import math
import random
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image, ImageDraw

sys.path[:0] = ["mockups/farm-chores", "Tools/ArtGen"]
import anim  # noqa: E402
import make as m  # noqa: E402  the farm chores' sheet helpers
from art import arcana, arms  # noqa: E402
from art.chore_poses import lerp, outline  # noqa: E402
from artgen import hexc  # noqa: E402

import places  # noqa: E402

A, OUT = "Assets/Resources/Art/", "mockups/arcana-strip/"
op = functools.lru_cache(None)(lambda p: Image.open(A + p).convert("RGBA"))
#   id, name, place, seconds, the glyph's colour, plate icon
SPELLS = [("cast_hydrate_plots", "Hydrate Plots", "gardens", 3.0, (96, 184, 250), "glyph_water"),
          ("cast_kindle_forge", "Kindle the Forge", "forge", 3.5, (255, 142, 56), "glyph_fire"),
          ("cast_quicken_roots", "Quicken Roots", "grove", 4.0, (132, 232, 128), "glyph_mud"),
          ("cast_fair_winds", "Fair Winds", "cape", 4.2, (206, 244, 255), "glyph_air"),
          ("cast_scrying", "Scrying", "observatory", 5.0, (120, 206, 255), "glyph_storm")]
ALCHEMY = [("transmute_copper_tin", "Copper to Tin", "lab", 4.0, (150, 206, 120), "ore_tin"),
           ("transmute_sand_glass", "Sand to Glass", "lab", 4.2, (255, 150, 70), "molten_glass"),
           ("transmute_logs_coal", "Logs to Coal", "lab", 4.5, (255, 142, 56), "coal"),
           ("transmute_bones_compost", "Bones to Compost", "lab", 4.8, (176, 214, 110), "compost"),
           ("transmute_iron_silver", "Iron to Silver", "lab", 6.0, (190, 224, 250), "ore_silver"),
           ("transmute_silver_gold", "Silver to Gold", "lab", 7.5, (255, 206, 84), "ore_gold")]
ALL = SPELLS + ALCHEMY
CW, PX = 116, 12  # a lane's canvas, and where the worker's 48 px frame starts on it
WOODC, STONE, GOLD = (150, 104, 66), (156, 150, 164), (226, 178, 84)
WHITE = (255, 252, 236)
sh = places.shade


def canvas():
    im = Image.new("RGBA", (CW, 48))
    return im, ImageDraw.Draw(im)


def lay(f):
    im, d = canvas()
    f(d)
    return outline(im)


def keys(f, ks):
    for a, b in zip(ks, ks[1:]):
        if f <= b[0]:
            k = (f - a[0]) / (b[0] - a[0])
            return [round(lerp(p, q, k)) for p, q in zip(a[1:], b[1:])]
    return list(ks[-1][1:])


@functools.lru_cache(None)
def body(who, dy):
    return anim.render48(anim.player_pose(0, dy, who, None, "harvest", arm=False))


def hand(im, who, x, y, spread=False):
    look = anim.LOOKS[who]
    skin, cloth = hexc(look["skin"]), hexc(look["cloth"])
    sx, sy = 17 + PX, 29
    x += PX
    if arms.floats(cloth):
        px = arms.hand_pixels(x, y, skin, way=(x - sx, y - sy), spread=spread)
        im.alpha_composite(lay(lambda d: [d.point(q, fill=c) for q, c in px.items()]))
        return
    ex, ey = sx + (x - sx) * .7, sy + (y - sy) * .7
    im.alpha_composite(lay(lambda d: (d.line((sx, sy, x, y), fill=skin, width=2), d.line((sx, sy, ex, ey), fill=cloth, width=3),
                                      d.rectangle((x - 1, y - 1, x + 1, y + 1), fill=skin))))


def shadow(im, x0, x1):
    ImageDraw.Draw(im).rectangle((x0, 45, x1, 47), fill=(20, 20, 22, 255))


def star(d, x, y, r, c):
    d.line((x - r, y, x + r, y), fill=c)
    d.line((x, y - r, x, y + r), fill=c)
    d.point((x, y), fill=(255, 255, 255))


def burst(d, x, y, u, c, n=14, reach=15, up=5):
    """Sparks thrown from x, y; u 0-1."""
    for i in range(n):
        a = i * TAU / n + 0.4
        k = reach * (0.5 + (i * 7 % 5) / 8) * u ** 0.6
        q = (x + k * math.cos(a), y + k * math.sin(a) * 0.8 - up * u)
        if u < 0.55:
            d.rectangle((q[0], q[1], q[0] + 1, q[1] + 1), fill=c if i % 3 else WHITE)
        else:
            d.point(q, fill=c if i % 3 else WHITE)


TAU = math.tau


# ---- the five wells: (canvas, overlay for light, times cast of five, clock, seconds since the last landed or None)

def soil_bed(im, wet):
    def f(d):
        d.polygon([(56, 38), (106, 38), (103, 46), (59, 46)], fill=(178, 124, 80))
        d.line((56, 38, 106, 38), fill=(220, 166, 112))
        for x in (68, 81, 94):
            d.line((x, 39, x, 46), fill=(130, 86, 56))
        d.line((59, 42, 103, 42), fill=(146, 98, 64))
        c = [(196, 160, 112), (168, 128, 88), (138, 98, 68), (112, 78, 56), (96, 66, 50), (84, 58, 46)][wet]
        d.rectangle((58, 35, 104, 38), fill=c)
        d.line((58, 35, 104, 35), fill=sh(c, 1.2))
        if wet < 2:  # parched
            for x in (63, 72, 84, 97):
                d.line((x, 35, x + 2, 38), fill=sh(c, 0.6))
    im.alpha_composite(lay(f))


def plant(d, x, n):
    g, lt = (86, 152, 66), (136, 200, 88)
    if n == 0:  # wilted
        d.line([(x, 34), (x, 31), (x + 3, 30), (x + 4, 32)], fill=(170, 146, 82))
        return
    h = (0, 3, 6, 9, 11, 13)[n]
    d.line((x, 34, x, 34 - h), fill=g, width=2 if n > 3 else 1)
    for k in range(min(n, 4)):
        y, s = 33 - k * 3 - (n > 3), 1 + (n > 1) + (n > 3)
        d.polygon([(x, y), (x - 2 - s, y - 2), (x - 1 - s, y)], fill=lt if k % 2 else g)
        d.polygon([(x + 1, y - 1), (x + 3 + s, y - 3), (x + 2 + s, y - 1)], fill=g if k % 2 else lt)
    if n >= 4:
        r, c = 2 + (n > 4) * 2, (250, 200, 74)
        y = 34 - h
        d.ellipse((x - r, y - r, x + r + 1, y + r), fill=c)
        d.rectangle((x, y - 1, x + 1, y), fill=(146, 90, 48))


def hydrate(im, li, n, t, since):
    shadow(im, 55, 108)
    soil_bed(im, n)
    im.alpha_composite(lay(lambda d: [plant(d, x, max(0, min(5, n - (i == 1) + (n in (0, 5) and i == 1)))) for i, x in enumerate((65, 80, 95))]))
    raining = since is not None and since < 1.3
    b = round(math.sin(t * 2.2))
    c = (128, 156, 204) if raining else (226, 236, 248)
    s = 0.56 + 0.05 * n

    def cloud(d):
        for dx, dy, r in ((-15, 1, 6), (-6, -2, 8), (5, -1, 8), (15, 1, 6)):
            d.ellipse((81 + dx * s - r * s, 13 + b + (dy - r) * s, 81 + dx * s + r * s, 13 + b + (dy + r * .8) * s), fill=c)
        d.line((81 - 16 * s, 13 + b + 5 * s, 81 + 16 * s, 13 + b + 5 * s), fill=sh(c, 0.82), width=2)
        for dx in (-7, 4):
            d.line((81 + dx * s - 3, 13 + b - 7 * s, 81 + dx * s + 2, 13 + b - 7 * s), fill=sh(c, 1.15))
    im.alpha_composite(lay(cloud))
    if raining:
        d = ImageDraw.Draw(li)
        for i in range(22):
            x = 66 + i * 11 % 31
            y = 18 + (random.Random(i).random() * 18 + t * 45) % 18
            d.line((x, y, x - 1, y + 2), fill=(122, 200, 255))
        for i in range(5):
            p = (t * 3 + i / 5) % 1
            d.point((62 + i * 9 + p * 3, 35 - 4 * math.sin(p * math.pi)), fill=(214, 242, 255))


def kindle(im, li, n, t, since):
    shadow(im, 55, 107)
    r = random.Random(1)

    def hearth(d):
        d.polygon([(58, 46), (58, 27), (104, 27), (104, 46)], fill=(120, 108, 122))
        for y in range(29, 46, 4):
            for x in range(58 + (y // 4 % 2) * 4, 103, 9):
                d.rectangle((x, y, min(103, x + 7), y + 2), fill=sh((142, 128, 142), r.uniform(.88, 1.1)))
        d.rectangle((55, 25, 107, 28), fill=(172, 158, 168))
        d.line((55, 25, 107, 25), fill=(212, 200, 206))
        d.pieslice((68, 30, 94, 58), 180, 360, fill=(44, 26, 32))
    im.alpha_composite(lay(hearth))
    fl = ImageDraw.Draw(li)
    heat = [(120, 44, 40), (206, 72, 40), (250, 112, 44), (255, 146, 56), (255, 180, 76), (255, 214, 120)][n]
    for k in range(9):  # the coals in the mouth
        x = 71 + k * 2.4
        fl.ellipse((x - 1, 42 - k % 2, x + 2, 45), fill=heat if (k + int(t * 5)) % 3 else sh(heat, 0.7))
    H = (0, 4, 8, 12, 15, 18)[n] + (4 if since is not None and since < 0.5 else 0)
    if n:  # the fire over it, violet at heart
        for w, hh, c in ((17, 1.0, (232, 86, 42)), (12, 0.78, (255, 158, 54)), (7, 0.56, (255, 226, 128)), (3, 0.36, (206, 170, 255))):
            for x in range(-w, w + 1):
                h = H * hh * (1 - (abs(x) / (w + 1)) ** 1.6) * (0.78 + 0.22 * math.sin(x * 1.3 + t * 11 + w))
                if h >= 1:
                    fl.line((81 + x, 24, 81 + x, 24 - h), fill=c)
        for i in range(n * 2):
            p = (t * 0.9 + i * 0.29) % 1
            fl.point((70 + i * 13 % 24 + 2 * math.sin(p * 6 + i), 22 - p * 20), fill=(255, 204, 100))
    else:
        for i in range(3):
            p = (t * 0.5 + i / 3) % 1
            fl.ellipse((79 + p * 4, 20 - p * 14, 82 + p * 4, 23 - p * 14), fill=(150, 144, 156, int(170 * (1 - p))))
    im.alpha_composite(lay(lambda d: [d.line((x, 21, x - s, 25), fill=(92, 88, 102), width=2) for x, s in ((63, -2), (99, 2))] + [d.rectangle((62, 22, 100, 24), fill=(84, 80, 94))]))


def roots(im, li, n, t, since):
    shadow(im, 54, 108)

    def mound(d):
        d.polygon([(54, 46), (57, 39), (66, 35), (81, 33), (96, 35), (105, 39), (108, 46)], fill=(112, 78, 58))
        for x in range(56, 107):
            y = 33 + ((x - 81) / 26) ** 2 * 7
            d.line((x, y, x, y + 1 + x % 3), fill=(112, 168, 78))
        for x, y in ((61, 43), (72, 42), (90, 44), (101, 43), (84, 39)):
            d.rectangle((x, y, x + 2, y + 1), fill=(142, 106, 80))
    im.alpha_composite(lay(mound))
    d = ImageDraw.Draw(li)  # the roots, alight, further with each cast
    reach = 0.15 + 0.17 * n
    for i, (ex, ey) in enumerate(((58, 45), (67, 46), (77, 46), (86, 46), (96, 46), (104, 45))):
        for q in range(24):
            u = q / 23
            if u > reach:
                break
            x, y = lerp(81, ex, u) + 1.5 * math.sin(u * 9 + i), lerp(36, ey, u ** 0.7)
            on = (u * 2 - t * 1.4 + i * .2) % 1 < 0.35
            d.rectangle((x, y, x + (u < .5), y), fill=(226, 255, 196) if on else (112, 214, 118))
    bark = (140, 98, 68)

    def tree(d):
        h = (4, 7, 11, 14, 16, 17)[n]
        w = (1, 1, 2, 3, 4, 5)[n]
        d.line((81, 34, 81, 34 - h), fill=bark if n > 1 else (110, 160, 80), width=w)
        if n > 2:
            d.polygon([(81 - w, 35), (81 - w // 2, 30), (81 + w // 2, 30), (81 + w, 35)], fill=bark)
            d.line((81, 34 - h * .5, 74, 34 - h * .8), fill=bark, width=2)
            d.line((81, 34 - h * .45, 89, 34 - h * .75), fill=bark, width=2)
        top = 34 - h
        if n < 2:
            d.polygon([(81, top + 1), (76 - n, top - 2), (79, top + 2)], fill=(132, 200, 92))
            d.polygon([(82, top + 1), (87 + n, top - 3), (84, top + 2)], fill=(100, 172, 78))
            return
        R = (0, 0, 5, 8, 10, 12)[n]
        for dx, dy, k, c in ((-.8, .3, .7, (70, 134, 66)), (.8, .3, .7, (70, 134, 66)), (0, 0, .85, (92, 160, 72)), (-.35, -.25, .45, (134, 200, 90))):
            x, y = 81 + dx * R, top + 2 + dy * R
            d.ellipse((x - k * R, y - k * R * .8, x + k * R, y + k * R * .8), fill=c)
        if n >= 4:
            for i, (dx, dy) in enumerate(((-11, 4), (-4, 6), (4, 2), (11, 5), (0, -3), (-8, -1), (8, -2))):
                if n == 5 or i % 2:
                    d.rectangle((81 + dx, top + 2 + dy, 82 + dx, top + 3 + dy), fill=(246, 96, 84) if n == 5 else (255, 214, 226))
    im.alpha_composite(lay(tree))


def winds(im, li, n, t, since):
    shadow(im, 56, 108)
    gust = since is not None and since < 0.9
    b = round(math.sin(t * 3)) if n > 3 else 0
    im.alpha_composite(lay(lambda d: ([d.polygon([(x, 46), (x + 3, 38), (x + 6, 46)], fill=(120, 82, 56)) for x in (64, 91)], d.line((60, 45, 103, 45), fill=WOODC, width=2))))

    def boat(d):
        d.line((78, 34 + b, 78, 8 + b), fill=(126, 86, 58), width=2)
        d.polygon([(56, 31 + b), (108, 29 + b), (101, 40 + b), (65, 40 + b)], fill=(188, 78, 58))
        d.polygon([(58, 34 + b), (106, 33 + b), (105, 35 + b), (60, 36 + b)], fill=(244, 226, 190))
        d.line((56, 31 + b, 108, 29 + b), fill=(232, 178, 96))
        d.line((65, 40 + b, 101, 40 + b), fill=(134, 50, 44))
    im.alpha_composite(lay(boat))
    # the sail: rolled on its yard, then higher and fuller with each cast
    top, belly = (27, 23, 18, 14, 12, 11)[n] + b, (0, 5, 10, 15, 19, 23)[n] + (3 if gust else round(math.sin(t * 4)) if n else 0)
    cream, blue = (250, 240, 216), (92, 170, 220)

    def sail(d):
        if not n:
            d.rectangle((80, 24, 100, 28), fill=cream)
            for x in (84, 90, 96):
                d.line((x, 24, x, 28), fill=WOODC)
            return
        for y in range(top, 28 + b):
            u = (y - top) / max(1, 27 + b - top)
            w = 3 + 5 * u + belly * math.sin(math.pi * (0.12 + 0.8 * u)) ** 0.8
            d.line((80, y, 80 + w, y), fill=blue if 0.34 < u < 0.62 else cream)
            d.line((80 + w - 2 - w * 0.12, y, 80 + w, y), fill=sh(blue if 0.34 < u < 0.62 else cream, 0.82))
    im.alpha_composite(lay(sail))
    L = 5 + n
    im.alpha_composite(lay(lambda d: [d.line((79 + k, 7 + b + round(math.sin(k * .8 - t * 9) * min(1, n) + (0 if n else k * .7)), 79 + k, 9 + b + round(math.sin(k * .8 - t * 9) * min(1, n) + (0 if n else k * .7))), fill=(238, 84, 70)) for k in range(L)]))
    if gust:
        d = ImageDraw.Draw(li)
        for i in range(6):
            p = since / 0.9
            x, y = 48 + p * 46 - i * 5 % 12, 11 + i * 4
            d.line((x, y, x + 11, y), fill=(240, 252, 255))
            d.line([(x + 11, y), (x + 13, y - 1), (x + 12, y - 3)], fill=(240, 252, 255))


# the chart the fog clears from, 29x29: land by height
@functools.lru_cache(None)
def orb_map():
    out = {}
    for y in range(-14, 15):
        for x in range(-14, 15):
            if x * x + y * y <= 14.4 ** 2:
                v = math.sin(x * .42 + 1) + math.cos(y * .5 - .6) + .6 * math.sin((x + y) * .55) + .3 * math.sin(x * 1.7 + y)
                out[x, y] = (238, 214, 150) if .55 < v < .85 else (112, 186, 92) if .85 <= v < 1.7 else (74, 138, 78) if v >= 1.7 else (70, 154, 206) if v > -.4 else (46, 112, 176)
    return out


def scry(im, li, n, t, since):
    shadow(im, 58, 104)

    def base(d):
        d.polygon([(63, 46), (67, 40), (95, 40), (99, 46)], fill=(196, 146, 72))
        d.rectangle((66, 39, 96, 41), fill=(246, 206, 118))
        d.rectangle((72, 34, 90, 39), fill=(164, 114, 58))
        for s in (-1, 1):
            d.line([(81 + s * 8, 38), (81 + s * 16, 33), (81 + s * 17, 27), (81 + s * 14, 24)], fill=GOLD, width=2)
    im.alpha_composite(lay(base))

    def orb(d):
        fog = [(196, 202, 226), (168, 176, 210), (216, 220, 238)]
        for (x, y), c in orb_map().items():
            a = (math.atan2(y, x) / TAU + 0.25) % 1  # it clears like a clock's hand sweeps
            if a * 5 >= n:
                c = fog[int(math.sin(x * .35 + t * 1.6 + math.sin(y * .4 + t)) * 1.4 + 1.5) % 3]
            r = math.hypot(x, y)
            if r > 12.5:
                c = sh(c, 0.72)
            d.point((81 + x, 21 + y), fill=c)
        d.line((73, 13, 76, 10), fill=(255, 255, 255), width=2)
        d.point((71, 16), fill=(255, 255, 255))
    im.alpha_composite(lay(orb))
    d = ImageDraw.Draw(li)
    for i in range(3):  # stars round it
        a = t * 0.9 + i * TAU / 3
        if math.sin(a) > -.2:
            star(d, round(81 + 20 * math.cos(a)), round(22 + 5 * math.sin(a)), 1, (196, 232, 255))
    if n == 5:  # found: the place is marked
        k = int(t * 5) % 2
        d.line((78, 19, 84, 25), fill=(232, 56, 52), width=2)
        d.line((84, 19, 78, 25), fill=(232, 56, 52), width=2)
        d.arc((73 - k, 14 - k, 89 + k, 30 + k), 0, 360, fill=(255, 236, 160))


# ---- alchemy: what goes in circles over the plinth, the light takes it, and what comes out drops in the crate

@functools.lru_cache(None)
def small(name, px=15):
    im = op("Items/%s.png" % name)
    im = im.crop(im.getbbox())
    k = px / max(im.size)
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.BOX)
    q = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = q[x, y]
            q[x, y] = (r, g, b, 255) if a > 110 else (0, 0, 0, 0)
    return outline(ps_pad(im))


def ps_pad(im):
    o = Image.new("RGBA", (im.width + 2, im.height + 2))
    o.paste(im, (1, 1))
    return o


def put(im, s, x, y):
    x, y = round(x - s.width / 2), round(y - s.height / 2)
    if x > -s.width and y > -s.height:
        im.alpha_composite(s.crop((max(0, -x), max(0, -y), s.width, s.height)), (max(0, x), max(0, y)))


CRATE = [(94, 34), (103, 34), (98, 28), (107, 29), (102, 24)]


def alchemy(im, li, n, t, since, u=0.0, node="", col=(255, 206, 84)):
    before, after = arcana.ALCHEMY[node]
    shadow(im, 53, 112)
    flying = since is not None and since < 0.7
    for i in range(n - (1 if flying else 0)):
        put(im, small(after, 10), *CRATE[i])

    def crate(d):
        d.rectangle((90, 34, 111, 46), fill=(168, 116, 72))
        for y in (34, 38, 42):
            d.line((90, y, 111, y), fill=(210, 154, 100) if y == 34 else (122, 80, 52))
        for x in (90, 109):
            d.rectangle((x, 34, x + 2, 46), fill=(196, 146, 76))
    im.alpha_composite(lay(crate))

    def plinth(d):
        d.rectangle((58, 40, 82, 46), fill=(116, 100, 140))
        d.ellipse((53, 34, 87, 43), fill=(148, 130, 176))
        d.ellipse((53, 33, 87, 41), fill=(186, 170, 214))
        d.ellipse((56, 34, 84, 40), fill=(72, 54, 100))
    im.alpha_composite(lay(plinth))
    d = ImageDraw.Draw(li)
    d.ellipse((57, 34, 83, 40), outline=sh(col, 0.9))
    for k in range(6):  # runes turning
        a = k * TAU / 6 + t * 0.9
        d.rectangle((70 + 10 * math.cos(a), 37 + 2 * math.sin(a), 71 + 10 * math.cos(a), 37 + 2 * math.sin(a)), fill=WHITE)
    count = {"copper_tin": 3, "sand_glass": 2, "logs_coal": 3, "bones_compost": 2, "iron_silver": 4, "silver_gold": 3}[node[10:]]
    if since is None or since > 0.55:  # as many pieces as the recipe takes, drawn in and faster as the cast builds
        rad = 13 * (1 - u ** 3)
        ph = t * 1.2 + u * u * 5
        its = [(math.sin(ph + k * TAU / count), 70 + rad * math.cos(ph + k * TAU / count)) for k in range(count)]
        rise = min(1, ((since if since is not None else 9) - 0.55) * 3)
        if u > 0.5:
            k = (u - 0.5) * 14
            for q, c in ((1, col), (.6, WHITE)):
                d.ellipse((70 - k * q, 19 - k * q, 70 + k * q, 19 + k * q), fill=c + (int(150 * u),))
        for s, x in sorted(its):
            put(im, small(before, 11 if s > -.2 else 9), x, 34 - rise * 15 + 3.5 * s)
    if flying:
        for w, a in ((9, 90), (6, 140), (3, 220)):  # the pillar of light
            d.rectangle((70 - w * (1 - since), 0, 70 + w * (1 - since), 37), fill=(col if w > 3 else WHITE) + (int(a * (1 - since / 0.7)),))
        p = max(0, (since - 0.15) / 0.55)
        ex, ey = CRATE[(n - 1) % 5]
        put(li, small(after, round(15 - 4 * p)), lerp(70, ex, p), lerp(20, ey, p) - 5 * math.sin(math.pi * p))


DRAW = dict(cast_hydrate_plots=hydrate, cast_kindle_forge=kindle, cast_quicken_roots=roots, cast_fair_winds=winds, cast_scrying=scry)
AIM = dict(cast_hydrate_plots=(75, 13), cast_kindle_forge=(76, 22), cast_quicken_roots=(76, 32), cast_fair_winds=(82, 18), cast_scrying=(72, 20))
RUNES = dict(glyph_water=[(1, 1), (2, 2), (1, 3), (2, 4)], glyph_fire=[(2, 1), (1, 2), (3, 2), (1, 3), (2, 3), (3, 3), (2, 4)], glyph_mud=[(1, 1), (2, 2), (3, 1), (2, 3), (2, 4)],
             glyph_air=[(1, 2), (2, 1), (3, 2), (1, 4), (2, 3), (3, 4)], glyph_storm=[(3, 1), (2, 2), (1, 3), (2, 3), (3, 3), (2, 4), (1, 5)])


def lane(spell, who, at):
    """A caster at time `at`: five casts finish a job, then a new one. Returns (lit art, light that night doesn't dim, since)."""
    node, _, _, secs, col, icon = spell
    cuts, since = int(at / secs), at % secs
    u = since / secs
    n = cuts % 5
    if cuts and n == 0 and since < 1.3:
        n = 5  # the finished job is shown a moment before the next starts
    im, _ = canvas()
    li, d = canvas()
    s = since if cuts else None
    if node in DRAW:
        DRAW[node](im, li, n, at, s)
        aim = AIM[node]
    else:
        alchemy(im, li, n, at, s, u, node, col)
        aim = (70, 22)
    ImageDraw.Draw(im).rectangle((PX + 9, 45, PX + 30, 47), fill=(20, 20, 22, 255))
    landed = since < .24 and cuts
    f = 24 if since < .12 and cuts else 25 if landed else min(23, u * 24)
    #         wand hand  open hand  bob  wand's tip from the hand
    wx, wy, ox, oy, dy, tx, ty = keys(f, [(0, 31, 32, 4, 32, 0, 7, -4), (6, 31, 29, 4, 31, 0, 7, -5), (14, 32, 24, 4, 29, 0, 5, -8), (20, 30, 18, 4, 28, -1, 1, -9), (23, 28, 17, 4, 28, -1, -2, -9),
                                          (24, 36, 25, 6, 31, 1, 9, -1), (25, 35, 28, 5, 32, 1, 8, -3)])
    hand(im, who, ox, oy, True)
    im.alpha_composite(body(who, dy), (PX, 0))
    tip = (wx + tx + PX, wy + ty)
    hx, hy = wx + PX, wy
    im.alpha_composite(lay(lambda q: (q.line((hx - tx * .35, hy - ty * .35) + tip, fill=(142, 94, 60), width=2), q.line((hx + tx * .6, hy + ty * .6) + tip, fill=(206, 212, 224), width=2))))
    hand(im, who, wx, wy)
    # the glyph over the open hand crumbles into light, which streams to the wand
    gx, gy = ox + PX - 4, oy - 12 + round(math.sin(at * 3))
    if not landed and u > .06:
        gone = max(0, (u - .45) / .5)

        def glyph(q):
            for yy in range(7):
                for xx in range(6):
                    if yy >= gone * 8 and not (yy in (0, 6) and xx in (0, 5)):
                        q.point((gx + xx, gy + yy), fill=(134, 128, 148) if yy else (178, 172, 190))
        im.alpha_composite(lay(glyph))
        for x, y in RUNES.get(icon, [(1, 1), (3, 1), (2, 2), (2, 3), (1, 4), (3, 4)]):
            if y >= gone * 8:
                d.point((gx + x, gy + y), fill=col)
        for i in range(12):
            p = (at * 1.1 + i / 12) % 1
            if gone > 0 and i / 12 < gone * 1.6:
                d.point((lerp(gx + 3, tip[0], p) + 3 * math.sin(p * 6 + i), lerp(gy + gone * 6, tip[1], p) - 9 * math.sin(p * math.pi)), fill=col if i % 2 else WHITE)
        r = 1 + int(u * 2.4)
        if u > .3:
            star(d, tip[0], tip[1], r + int(at * 9) % 2, col)
    if cuts and since < .3:  # the spell flies
        p = min(1, since / .2)
        for i in range(12):
            q = p * i / 11
            x, y = lerp(tip[0], aim[0], q), lerp(tip[1], aim[1], q) - 5 * math.sin(q * math.pi)
            d.rectangle((x, y, x + 1 + (i > 8), y + 1 + (i > 8)), fill=col if i % 3 else WHITE)
        star(d, tip[0], tip[1], 3, WHITE)
    if cuts and .12 <= since < .75:
        burst(d, aim[0] + 4, aim[1], (since - .12) / .63, col)
    return im, li, since


@functools.lru_cache(400)
def place(name, look, i, tone=None):
    im = Image.new("RGBA", (960, 72))
    im.alpha_composite(op("FarmStrip/sky_%s.png" % look))
    if look == "night":
        im.alpha_composite(op("FarmStrip/stars_0.png"))
    im.alpha_composite(m.tinted(op("FarmStrip/clouds_light.png"), look))
    im.alpha_composite(places.scene(name, look, i / 16, **({"tone": tone} if tone else {})))
    return im


def tag(d, w, name):
    f, tx = m.font(11), name.upper()
    x1 = w - 54
    x0 = x1 - d.textlength(tx, font=f) - 34
    d.rectangle((x0, 16, x1, 40), fill=(13, 11, 9), outline=(138, 106, 44))
    gx = x0 + 13
    d.polygon([(gx - 4, 28), (gx, 24), (gx + 4, 28), (gx, 32)], fill=(217, 173, 85))
    d.text((gx + 11, 21), tx, font=f, fill=(243, 205, 117))


def bar(w, spell, crew, look, t, OFF=17, bt=None):
    """You at 3x, workers at 2x further back, the place at 3x: WorkScene.PlaceLanes' close-up numbers."""
    node, name, where, secs, col, icon = spell
    H, portrait, Z = 144, w < 700, 3
    im = Image.new("RGBA", (w, H))
    bg = place(where, look, int((t if bt is None else bt) * 8) % 16, col if where == "lab" else None)
    vis = w / Z
    x0 = int(480 - vis / 2)
    im.paste(bg.crop((x0, OFF, x0 + int(vis) + 2, OFF + 48)).resize(((int(vis) + 2) * Z, H), 0))
    pad = 4 if portrait else 12
    W = w - 2 * pad
    scales = [3] + [2] * (crew - 1)
    units = 70 if portrait and crew > 1 else 98
    total = sum(units * s for s in scales)
    spare = W - total
    fits = crew == 1 or spare >= 0
    gap = spare / (crew + 1) if fits else spare / (crew - 1)
    x = gap if fits else 0
    d = ImageDraw.Draw(im)
    for i, sc in enumerate(scales):
        X, floor = int(pad + x), 144 - (18 if i == 0 else 26)
        step = W if crew == 1 else units * sc + gap - 32 * (sc - 2)
        a, li, since = lane(spell, m.WHO[i], t + i * 1.37 * secs)
        a = m.tinted(a, look)
        a.alpha_composite(li)
        a = a.resize((CW * sc, 48 * sc), 0)
        l, y = X - PX * sc, floor - 48 * sc
        im.alpha_composite(a.crop((max(0, -l), max(0, -y), min(a.width, w - l), a.height)), (max(0, l), max(0, y)))
        if i:
            pw = math.floor(min(72, step - 4))
            px, y = X + 32 * sc - pw // 2, floor - 4
            d.rectangle((px, y, px + pw - 1, y + 19), fill=(13, 11, 9), outline=(138, 106, 44))
            d.rectangle((px + 1, y + 1, px + 1 + int((pw - 3) * since / secs), y + 18), fill=(110, 88, 45))
            ic = m.item(icon, 16)
            im.paste(ic, (px + pw // 2 - 8, y + 2), ic)
        x += units * sc + gap
    if not portrait:
        tag(d, w, name)
    return m.frame_card(im.convert("RGB"), 1)


def today(w, spell, t):
    """Today's scene: the violet wall at 3x, the spell bobbing over a small rune circle."""
    im = Image.new("RGBA", (w, 144), (30, 26, 40, 255))
    b = op("Anim/bg_arcana.png").resize((384, 144), 0)
    for x in range(0, w, 384):
        im.paste(b, (x, 0))
    since = t % spell[3]
    k = 5 if since < .1 else 6 if since < .22 else min(4, int(since / spell[3] * 5))
    x = w // 2 - 105
    n = op("Anim/%s_%s.png" % (spell[0], "hit" if since < .3 else "idle")).crop((0, 0, 48, 48)).resize((144, 144), 0)
    im.alpha_composite(n, (x + 78, 0))
    im.alpha_composite(op("Anim/player_cast_iron.png").crop((k * 48, 0, k * 48 + 48, 48)).resize((144, 144), 0), (x, 0))
    return m.frame_card(im.convert("RGB"), 1)


LOOKS = ["day", "dusk", "dawn", "day", "night", "day"]


def gif_frame(k):
    rows = [bar(560, c, 1, l, c[3] * 5 + k / 80 * c[3] * 5, bt=k * .1) for c, l in zip(SPELLS + ALCHEMY[-1:], LOOKS)]  # sped up: one whole job a loop
    im = Image.new("RGB", (rows[0].width * 2 + 6, sum(r.height + 6 for r in rows[:3])), (18, 16, 14))
    for i, r in enumerate(rows):
        im.paste(r, (i % 2 * (r.width + 6), i // 2 * (r.height + 6)))
    return im


def picture(what):
    at = lambda c, casts, u: c[3] * (casts + u)
    if what == "1":
        a, b = SPELLS[0], ALCHEMY[5]
        m.sheet([("Today: every spell, one wall", today(1250, a, at(a, 0, .5))), ("New: Hydrate Plots", bar(1250, a, 1, "day", at(a, 3, .2))),
                 ("Today: alchemy", today(1250, b, at(b, 0, .5))), ("New: Silver to Gold", bar(1250, b, 1, "day", at(b, 3, .6)))], "1-before-after.png", 1)
    elif what == "2":
        m.sheet([(c[1], bar(1250, c, 1, l, at(c, 4, u))) for c, l, u in zip(SPELLS + ALCHEMY[-1:], LOOKS, (.3, .85, .8, .1, .7, .045))], "2-every-place.png", 1)
    elif what == "3":
        m.sheet([("%s, you and %d hired · %s" % (c[1], k - 1, l), bar(1250, c, k, l, at(c, 3, u))) for c, k, l, u in
                 zip(SPELLS + ALCHEMY[4:5], (5, 4, 5, 3, 5, 5), ("dusk", "night", "day", "dawn", "day", "night"), (.12, .5, .6, .1, .8, .5))], "3-full-crew.png", 1)
    elif what == "4":
        im = Image.new("RGB", (3 * 400 + 12, 2 * 170 + 12), (18, 16, 14))
        for i, (c, k, l) in enumerate([(SPELLS[0], 1, "day"), (SPELLS[2], 1, "day"), (ALCHEMY[0], 1, "dusk"), (SPELLS[1], 3, "night"), (SPELLS[4], 3, "day"), (ALCHEMY[5], 5, "day")]):
            im.paste(bar(374, c, k, l, at(c, 3, .55 + .05 * i)), (12 + i % 3 * 400, 12 + i // 3 * 170))
        im.save(OUT + "4-phone.png")
    elif what == "5":  # one job from start to finish, and the six recipes
        im = Image.new("RGB", (6 * 244 + 12, 7 * 124 + 24), (70, 78, 96))
        d = ImageDraw.Draw(im)
        for j, c in enumerate(SPELLS + ALCHEMY[-1:]):
            d.text((12, 8 + j * 124), c[1].upper(), font=m.font(11), fill=(250, 230, 180))
            for i, (k, u) in enumerate(((0, .5), (1, .3), (2, .7), (3, .04), (4, .6), (5, .16))):
                a, li, _ = lane(c, "player", at(c, k, u))
                a.alpha_composite(li)
                a = a.resize((CW * 2, 96), 0)
                im.paste(a, (12 + i * 244, 24 + j * 124), a)
        d.text((12, 8 + 6 * 124), "THE SIX RECIPES", font=m.font(11), fill=(250, 230, 180))
        for i, c in enumerate(ALCHEMY):
            a, li, _ = lane(c, "player", at(c, 3, .4))
            a.alpha_composite(li)
            a = a.resize((CW * 2, 96), 0)
            im.paste(a, (12 + i * 244, 24 + 6 * 124), a)
        im.save(OUT + "5-a-job.png")
    return what


if __name__ == "__main__":
    m.OUT = OUT[:-1]
    want = sys.argv[1:] or list("123456")
    with ProcessPoolExecutor(3) as ex:
        jobs = [ex.submit(picture, k) for k in want if k != "6"]
        frames = list(ex.map(gif_frame, range(80), chunksize=8)) if "6" in want else []
        for j in jobs:
            j.result()
    if frames:
        pal = Image.new("RGB", (frames[0].width, frames[0].height * 3))
        for i, k in enumerate((3, 30, 62)):
            pal.paste(frames[k], (0, i * frames[0].height))
        pal = pal.quantize(255, dither=0)
        fr = [f.quantize(palette=pal, dither=0) for f in frames]
        fr[0].save(OUT + "6-moving.gif", save_all=True, append_images=fr[1:], duration=100, loop=0, optimize=False)
