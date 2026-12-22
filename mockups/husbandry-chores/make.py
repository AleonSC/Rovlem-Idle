"""Mockup: Husbandry's barn chores as living strips (run from the repo's root, about a minute)."""
import functools
import math
import random
import sys

from PIL import Image, ImageDraw

sys.path[:0] = ["mockups/farm-chores", "Tools/ArtGen"]
import anim  # noqa: E402
import make as m  # noqa: E402  the farm chores' sheet helpers
from art import arms, forage_pose  # noqa: E402
from art.chore_poses import lerp, outline  # noqa: E402
from artgen import hexc  # noqa: E402

import places  # noqa: E402

A, OUT = "Assets/Resources/Art/", "mockups/husbandry-chores/"
op = functools.lru_cache(None)(lambda p: Image.open(A + p).convert("RGBA"))
CHORES = [("muck_out", "Mucking Out", "coins"), ("carry_hay", "Carrying Hay", "coins"), ("collect_eggs", "Collecting Eggs", "egg"),
          ("brush_horses", "Brushing Horses", "coins"), ("shear_sheep", "Shearing Sheep", "wool")]
SECS, CW, PX = 3.2, 112, 12  # a lane's canvas, and where the worker's 48 px frame starts on it
STEEL, HAY, WOODC = (176, 184, 198), (226, 186, 92), (150, 104, 66)
sh = places.shade


def lay(*fns):
    im = Image.new("RGBA", (CW, 48))
    d = ImageDraw.Draw(im)
    for f in fns:
        f(d)
    return outline(im)


def keys(f, ks):
    for a, b in zip(ks, ks[1:]):
        if f <= b[0]:
            k = (f - a[0]) / (b[0] - a[0])
            return [round(lerp(p, q, k)) for p, q in zip(a[1:], b[1:])]
    return list(ks[-1][1:])


@functools.lru_cache(None)
def body(who, dy, kneel):
    look = anim.LOOKS[who]
    stand = anim.player_pose(0, dy + (forage_pose.KNEEL if kneel else 0), who, None, "harvest", arm=False)

    def draw(c):
        stand(c)
        if kneel:
            forage_pose.knee(c, who, hexc(look["cloth"]), dy / 48)
    return anim.render48(draw)


def hand(im, who, x, y, kneel=False):
    """A hand at x, y of the worker's frame (the player's floats; the others' have an arm)."""
    look = anim.LOOKS[who]
    skin, cloth = hexc(look["skin"]), hexc(look["cloth"])
    sx, sy = 17 + PX, 29 + (4 if kneel else 0)
    x += PX
    if arms.floats(cloth):
        px = arms.hand_pixels(x, y, skin, way=(x - sx, y - sy))
        im.alpha_composite(lay(lambda d: [d.point(q, fill=c) for q, c in px.items()]))
        return
    al = lambda t: (sx + (x - sx) * t, sy + (y - sy) * t)
    im.alpha_composite(lay(lambda d: d.line((sx, sy, x, y), fill=skin, width=2), lambda d: d.line((sx, sy) + al(0.7), fill=cloth, width=3),
                           lambda d: d.rectangle((x - 1, y - 1, x + 1, y + 1), fill=skin)))


def shadow(d, x0, x1):
    d.rectangle((x0, 45, x1, 47), fill=(20, 24, 14, 255))


def stand(im, who, dy=0, kneel=False):
    im.alpha_composite(body(who, dy, kneel), (PX, 0))


# ---- each chore: (who, frame 0-25, times done of five, seconds since the last landed or None) -> one lane's canvas

def muck(who, f, n, fly):
    im = Image.new("RGBA", (CW, 48))
    shadow(ImageDraw.Draw(im), 40, 98)
    bx = 66  # the barrow, heaped a little higher each time
    red = (190, 70, 52)

    def load(d):
        for k in range(n * 5):
            x, y = bx + 4 + k * 7 % 22, 31 - k // 6 * 2 + (k * 7 % 22 > 18)
            d.rectangle((x, y - 1, x + 4, y + 2), fill=[(112, 82, 50), (206, 166, 88), (90, 64, 42)][k % 3])

    def barrow(d):
        d.polygon([(bx, 31), (bx + 31, 31), (bx + 25, 40), (bx + 7, 40)], fill=red)
        d.line((bx, 31, bx + 31, 31), fill=sh(red, 1.35))
        d.line((bx + 8, 40, bx + 24, 40), fill=sh(red, 0.65))
        d.line((bx + 1, 33, bx - 7, 36), fill=WOODC, width=2)
        d.line((bx + 7, 40, bx + 5, 46), fill=(70, 62, 66), width=2)
    im.alpha_composite(lay(load))
    im.alpha_composite(lay(barrow))
    im.alpha_composite(lay(lambda d: (d.ellipse((bx + 20, 37, bx + 29, 46), fill=(74, 66, 70)), d.rectangle((bx + 24, 41, bx + 25, 42), fill=(190, 180, 170)))))

    def heap(d):
        d.polygon([(42, 46), (46, 40), (52, 36), (57, 39), (63, 46)], fill=(104, 76, 46))
        for k in range(12):
            d.line((44 + k * 19 % 17, 45 - k * 5 % 8, 46 + k * 19 % 17, 44 - k * 5 % 8), fill=(212, 172, 92) if k % 2 else (78, 56, 36))
    im.alpha_composite(lay(heap))
    lean = 1 if 5 <= f < 14 else 0
    stand(im, who, lean)
    #          butt     tines
    x0, y0, x1, y1 = keys(f, [(0, 10, 32, 38, 34), (4, 8, 26, 38, 40), (6, 10, 28, 42, 43), (12, 10, 29, 42, 42), (18, 9, 36, 40, 24), (23, 8, 34, 39, 20), (24, 17, 26, 53, 22), (25, 17, 25, 52, 27)])
    ux, uy = (x1 - x0) / math.hypot(x1 - x0, y1 - y0), (y1 - y0) / math.hypot(x1 - x0, y1 - y0)
    im.alpha_composite(lay(lambda d: d.line((x0 + PX, y0, x1 + PX, y1), fill=WOODC, width=2),
                           lambda d: [d.line((x1 + PX - uy * s, y1 + ux * s, x1 + PX + ux * 7 - uy * s, y1 + uy * 7 + ux * s), fill=STEEL) for s in (-3, 0, 3)] + [d.line((x1 + PX + uy * 3, y1 - ux * 3, x1 + PX - uy * 3, y1 + ux * 3), fill=STEEL)]))
    if 7 <= f <= 23:
        cx, cy = x1 + PX + ux * 4, y1 + uy * 4 - 2
        im.alpha_composite(lay(lambda d: (d.ellipse((cx - 5, cy - 4, cx + 5, cy + 3), fill=(112, 82, 50)), [d.line((cx - 5 + k * 2, cy - 3 + k % 3, cx - 3 + k * 2, cy - 5 + k % 3), fill=(226, 186, 100)) for k in range(5)])))
    for q in (0.24, 0.52):
        hand(im, who, round(lerp(x0, x1, q)), round(lerp(y0, y1, q)))
    if fly is not None and fly < 0.5:
        r = random.Random(5)
        d = ImageDraw.Draw(im)
        k = fly * 14
        for i in range(16):
            x, y = 80 + r.uniform(-9, 9) + r.uniform(-.8, .8) * k, 22 + r.uniform(-3, 3) - r.uniform(0, 1.2) * k + 0.45 * k * k
            if y < 33:
                d.rectangle((x, y, x + 1 + i % 2, y), fill=[(112, 82, 50), (226, 186, 100), (90, 64, 42)][i % 3])
    return im


SLOT = [(62, 32), (76, 32), (90, 32), (69, 24), (83, 24)]


def hay_bale(x, y):
    return lay(lambda d: places.bale(d, x, y, 13, 8, HAY))


def hay(who, f, n, fly):
    im = Image.new("RGBA", (CW, 48))
    shadow(ImageDraw.Draw(im), 42, 108)
    flying = fly is not None and fly < 0.4
    for i in range(n - (1 if flying else 0)):
        im.alpha_composite(hay_bale(*SLOT[i]))
    im.alpha_composite(lay(lambda d: (d.rectangle((60, 33, 105, 36), fill=WOODC), d.line((60, 33, 105, 33), fill=sh(WOODC, 1.4)), d.rectangle((103, 22, 105, 33), fill=WOODC))))
    for wx in (65, 91):
        im.alpha_composite(lay(lambda d: (d.ellipse((wx, 35, wx + 11, 46), fill=(120, 80, 50)), d.ellipse((wx + 2, 37, wx + 9, 44), fill=(66, 46, 36)),
                                          d.line((wx + 5, 37, wx + 5, 44), fill=(150, 104, 66)), d.line((wx + 2, 40, wx + 9, 40), fill=(150, 104, 66)))))
    im.alpha_composite(hay_bale(41, 45))
    if f < 24:
        bx, by, dy = keys(f, [(0, 29, 37, 0), (5, 29, 45, 3), (8, 29, 45, 3), (15, 20, 32, 0), (19, 19, 33, 1), (23, 22, 27, 0)])
    else:
        bx, by, dy = 34, 20, -1
    held = 5 <= f < 24
    stand(im, who, dy)
    if held:
        im.alpha_composite(hay_bale(bx + PX, by))
    if held or f < 5:
        hand(im, who, bx + 1, by - 1 if held else by - 3)
        hand(im, who, bx + 11, by - 1 if held else by - 3)
    else:
        hand(im, who, bx - 2, by + 2)
        hand(im, who, bx + 3, by)
    if flying:
        u = min(1, fly / 0.36)
        ex, ey = SLOT[(n - 1) % 5]
        im.alpha_composite(hay_bale(round(lerp(48, ex, u)), round(lerp(20, ey, u) - 8 * math.sin(math.pi * u))))
    elif fly is not None and fly < 0.8:
        d = ImageDraw.Draw(im)
        ex, ey = SLOT[(n - 1) % 5]
        for i in range(9):
            k = (fly - 0.4) * 14
            x, y = ex + 6 + (i - 4) * (1.5 + k * 0.6), ey - 2 - (i % 3) * k * 0.7 + 0.2 * k * k
            d.rectangle((x, y, x + 1, y), fill=(246, 214, 124))
    return im


def hen(d, x, y, c, up):
    d.ellipse((x, y - 7, x + 11, y + 1), fill=c)
    d.polygon([(x + 8, y - 4), (x + 13, y - 9), (x + 12, y - 1)], fill=sh(c, 0.8))
    d.rectangle((x, y - 11 - up, x + 3, y - 4), fill=c)
    d.rectangle((x + 1, y - 13 - up, x + 3, y - 12 - up), fill=(222, 58, 48))
    d.rectangle((x - 2, y - 9 - up, x - 1, y - 9 - up), fill=(246, 176, 60))
    d.point((x + 1, y - 9 - up), fill=(24, 16, 12))


def egg_px(d, x, y):
    d.rectangle((x, y, x + 2, y + 3), fill=(250, 240, 220))
    d.point((x + 2, y + 3), fill=(214, 196, 168))
    d.point((x + 1, y - 1), fill=(250, 240, 220))


def eggs(who, f, n, fly):
    im = Image.new("RGBA", (CW, 48))
    shadow(ImageDraw.Draw(im), 44, 92)
    row = n % 2  # the shelf being worked
    red = (196, 78, 56)

    def rack(d):
        d.rectangle((46, 6, 88, 44), fill=red)
        d.rectangle((44, 2, 90, 6), fill=(112, 82, 62))
        d.line((44, 2, 90, 2), fill=(156, 120, 88))
        for y in (9, 27):
            for x in (48, 69):
                d.rectangle((x, y, x + 17, y + 14), fill=(54, 34, 32))
        for y in (24, 42):
            d.line((46, y, 88, y), fill=(238, 226, 206))
    im.alpha_composite(lay(rack))
    cols = [(196, 118, 62), (240, 234, 220), (240, 234, 220), (106, 74, 60)]
    reach = 6 <= f < 21
    for i in range(4):
        r, c = i // 2, i % 2
        y = 22 + r * 18
        up = 0
        if c == 0 and r == row:
            up = 2 if 9 <= f < 21 and f % 4 < 2 else 1 if reach else 0
        elif int(f / 6 + i) % 4 == 0:
            up = 1
        im.alpha_composite(lay(lambda d: hen(d, 52 + c * 21, y - (2 if up > 1 else 0), cols[i], min(up, 1))))
        d = ImageDraw.Draw(im)
        for k in range(15):
            d.line((49 + c * 21 + k, y, 48 + c * 21 + k, y + 1 - k % 3), fill=HAY if k % 2 else sh(HAY, 0.8))
    stand(im, who, 1 if reach and row else 0)
    ty = 19 + row * 18
    x, y = keys(f, [(0, 27, 30), (6, 33, ty), (9, 38, ty + 1), (17, 38, ty + 1), (21, 31, ty - 3), (23, 27, 24), (24, 25, 28), (25, 26, 27)])
    # the basket on the near arm
    bx, by = 15 + PX, 38
    done = n if fly is None or fly > 0.1 else max(0, n - 1)
    im.alpha_composite(lay(lambda d: d.arc((bx + 1, by - 8, bx + 14, by + 8), 180, 360, fill=(140, 96, 58))))
    im.alpha_composite(lay(lambda d: [egg_px(d, bx + 2 + (k % 3) * 4 + k // 3 * 2, by - 2 - k // 3 * 3) for k in range(done)]))
    im.alpha_composite(lay(lambda d: (d.polygon([(bx - 1, by), (bx + 16, by), (bx + 13, by + 7), (bx + 2, by + 7)], fill=(196, 146, 84)),
                                      [d.line((bx + k, by + 2 + k % 2, bx + k + 1, by + 2 + k % 2), fill=(146, 100, 56)) for k in range(1, 14, 3)], d.line((bx - 1, by, bx + 16, by), fill=(226, 180, 112)))))
    hand(im, who, 22, 31)
    if 17 <= f < 24:
        im.alpha_composite(lay(lambda d: egg_px(d, x + PX + 1, y - 4)))
    hand(im, who, x, y)
    if fly is not None and fly < 0.6:  # feathers from the hen just robbed
        d = ImageDraw.Draw(im)
        pr = (n - 1) % 2
        for i in range(5):
            u = fly / 0.6
            fx, fy = 54 + i * 4 + 3 * math.sin(u * 7 + i), 14 + pr * 18 - 6 * math.sin(u * 2.4) + i % 2 * 4 + u * 6
            d.line((fx, fy, fx + 2, fy - 1), fill=(255, 250, 238))
    return im


def horse(d, dip, tail, n):
    c, mane = (164, 100, 56), (62, 38, 30)
    dark = sh(c, 0.72)
    for x, k in ((67, dark), (89, dark), (61, c), (84, c)):  # legs
        d.rectangle((x, 32, x + 4, 45), fill=k)
        d.rectangle((x - (k == c), 43, x + 4, 46), fill=(50, 36, 32))
        if k == c:
            d.rectangle((x, 39, x + 4, 42), fill=(240, 230, 214))
    d.line([(92, 20), (96, 24), (97 + tail, 32), (95 + tail, 40)], fill=mane, width=4)
    d.ellipse((57, 17, 78, 36), fill=c)
    d.rectangle((66, 18, 86, 34), fill=c)
    d.ellipse((74, 16, 95, 36), fill=c)
    d.line((64, 35, 88, 35), fill=dark)
    d.line((62, 33, 90, 33), fill=sh(c, 0.86))
    y = dip
    d.polygon([(70, 18), (59, 4 + y), (52, 6 + y), (52, 14 + y), (57, 27), (63, 31)], fill=c)  # neck
    d.polygon([(60, 4 + y), (52, 3 + y), (47, 9 + y), (42, 14 + y), (42, 18 + y), (47, 19 + y), (54, 14 + y), (60, 12 + y)], fill=c)
    d.polygon([(42, 14 + y), (45, 12 + y), (47, 18 + y), (43, 18 + y)], fill=(120, 74, 52))  # muzzle
    d.line((51, 4 + y, 47, 10 + y), fill=(244, 236, 222), width=2)  # blaze
    d.polygon([(55, 4 + y), (56, 0 + y), (59, 4 + y)], fill=c)
    d.line([(57, 3 + y), (62, 5 + y), (66, 11 + y // 2), (71, 17)], fill=mane, width=3)
    d.point((50, 9 + y), fill=(24, 16, 12))
    d.point((51, 9 + y), fill=(24, 16, 12))
    d.point((43, 16 + y), fill=(40, 26, 24))


def brush(who, f, n, fly):
    im = Image.new("RGBA", (CW, 48))
    ax = -5 - (min(n, 4) if f < 25 else n) * 4  # it steps up after each stroke, so the next patch comes to hand
    shadow(ImageDraw.Draw(im), 58 + ax, 98 + ax)
    coat = lay(lambda d: horse(d, 1 if f % 12 < 6 else 0, (0, 1, 2, 1)[f // 3 % 4], n))
    d = ImageDraw.Draw(coat)
    px = coat.load()
    spots = [(60, 23), (66, 28), (72, 21), (78, 28), (84, 22)]
    for i, (x, y) in enumerate(spots):
        if i >= n:  # still muddy here
            for a, b, w in ((0, 0, 5), (-1, 1, 7), (0, 2, 6), (2, 3, 3), (4, -1, 2)):
                for q in range(w):
                    if px[x + a + q, y + b][3]:
                        px[x + a + q, y + b] = (108, 82, 56, 255)
        else:  # clean: it shines
            d.line((x, y, x + 5, y), fill=(206, 142, 88))
            d.line((x + 1, y - 1, x + 3, y - 1), fill=(232, 178, 122))
    moved = Image.new("RGBA", (CW, 48))
    moved.paste(coat, (ax, 0))
    im.alpha_composite(moved)
    stand(im, who, 0)
    hx, hy = keys(f, [(0, 30, 24), (3, 41, 20), (7, 43, 27), (10, 41, 20), (14, 43, 28), (17, 41, 20), (20, 41, 19), (23, 42, 24), (24, 45, 30), (25, 36, 27)])
    if f < 25:
        hx += min(n, 4) * 2 + 4
        hy += min(n, 4) % 2 * 3
    im.alpha_composite(lay(lambda d: (d.rectangle((hx + PX - 1, hy - 3, hx + PX + 2, hy + 4), fill=(180, 122, 72)), d.line((hx + PX + 3, hy - 3, hx + PX + 3, hy + 4), fill=(240, 224, 176)))))
    hand(im, who, 35 if n < 2 else 31, 31)
    hand(im, who, hx - 2, hy)
    if fly is not None and fly < 0.7:
        d = ImageDraw.Draw(im)
        x, y = spots[(n - 1) % 5]
        x += ax
        u = fly / 0.7
        for i in range(10):
            a = i * 0.63
            d.rectangle((x + 3 + math.cos(a) * (3 + 11 * u), y - 3 + math.sin(a) * (2 + 6 * u) - 7 * u, x + 3 + math.cos(a) * (3 + 11 * u) + (u < 0.5), y - 3 + math.sin(a) * (2 + 6 * u) - 7 * u), fill=(206, 178, 134) if i % 2 else (150, 118, 80))
        if n == 5 or n == 0:
            for x, y in ((44, 14), (56, 12), (68, 16)):
                d.line((x - 2, y, x + 2, y), fill=(255, 250, 220))
                d.line((x, y - 2, x, y + 2), fill=(255, 250, 220))
    return im


def shear(who, f, n, fly):
    im = Image.new("RGBA", (CW, 48))
    wool, skin, face = (242, 238, 226), (246, 208, 192), (70, 56, 58)
    done = min(31, n * 6 + (keys(f, [(0, 0), (6, 0), (23, 5), (25, 6)])[0] if n < 5 else 6))
    ax = 48 - (min(n, 4) if f < 25 else n) * 3  # the sheep steps back to the shears after each strip
    shadow(ImageDraw.Draw(im), ax + 1, ax + 40)
    b = 1 if f % 8 < 3 else 0

    def beast(d):
        for x in (4, 9, 19, 24):
            d.rectangle((ax + x, 38, ax + x + 2, 45), fill=face)
        for x in range(31):
            u = (x - 15) / 15.5
            h = math.sqrt(max(0, 1 - u * u))
            X = ax + x
            if x < done:
                d.line((X, 32 - 6 * h, X, 33 + 6 * h), fill=skin)
                d.line((X, 31 + 6 * h, X, 33 + 6 * h), fill=sh(skin, 0.84))
            else:
                puff = 1.4 * math.sin(x * 1.25)
                d.line((X, 30 - 12 * h - puff * h, X, 32 + 8 * h + puff * h), fill=wool)
                d.line((X, 28 + 8 * h, X, 32 + 8 * h + puff * h), fill=sh(wool, 0.84))
        for k in range(14):
            x, y = 3 + k * 11 % 25, 22 + k * 7 % 14
            if x > done:
                d.arc((ax + x, y, ax + x + 3, y + 3), 180, 360, fill=(206, 198, 184))

    def head(d):
        d.ellipse((ax + 29, 21 + b, ax + 39, 33 + b), fill=face)
        d.rectangle((ax + 35, 27 + b, ax + 41, 32 + b), fill=face)
        d.rectangle((ax + 26, 24 + b, ax + 30, 26 + b), fill=face)
        d.rectangle((ax + 35, 25 + b, ax + 36, 26 + b), fill=(250, 246, 236))
        d.point((ax + 36, 26 + b), fill=(20, 14, 12))
        if n < 5:
            d.ellipse((ax + 28, 18 + b, ax + 35, 23 + b), fill=wool)
    im.alpha_composite(lay(beast))
    im.alpha_composite(lay(head))
    im.alpha_composite(lay(lambda d: [d.ellipse((92 + k % 3 * 5 + k // 3 * 2, 39 - k // 3 * 5, 99 + k % 3 * 5 + k // 3 * 2, 46 - k // 3 * 5), fill=sh(wool, 1 - k % 2 * 0.06)) for k in range(n)]))
    stand(im, who, 0, True)
    x = ax + done
    y = keys(f, [(0, 24), (4, 22), (9, 36), (13, 22), (18, 36), (23, 21), (24, 18), (25, 22)])[0]
    s = f % 2
    im.alpha_composite(lay(lambda d: (d.line((x - 8, y - 1 - s, x + 2, y - 1 - s * 2), fill=STEEL, width=2), d.line((x - 8, y + 2 + s, x + 2, y + 2 + s * 2), fill=sh(STEEL, 0.8), width=2))))
    hand(im, who, ax + 3 - PX if n else 38, 31, True)
    hand(im, who, x - 9 - PX, y + 1, True)
    if fly is not None and fly < 0.6:
        u = fly / 0.6
        x, y = lerp(ax + n * 6, 97, u), 20 - 16 * math.sin(math.pi * u) + 18 * u
        im.alpha_composite(lay(lambda d: [d.ellipse((x + a, y + q, x + a + 6, y + q + 5), fill=wool) for a, q in ((-5, 0), (0, -2), (3, 1))]))
    return im


DRAW = dict(muck_out=muck, carry_hay=hay, collect_eggs=eggs, brush_horses=brush, shear_sheep=shear)


def lane(node, who, at):
    """A worker at time `at`: five goes finish a load (or an animal), then a new one."""
    cuts, since = int(at / SECS), at % SECS
    f = 24 if since < .1 else 25 if since < .22 else min(23, int(since / SECS * 24))
    if cuts and since >= .22:
        f = max(f, 0)
    elif not cuts:
        f = min(23, int(since / SECS * 24))
    n = cuts % 5
    if cuts and n == 0 and since < 0.9:
        n = 5  # the finished job is shown a moment before the next starts
    return DRAW[node](who, f, n, since if cuts else None), since


@functools.lru_cache(400)
def place(node, look, i):
    im = Image.new("RGBA", (960, 72))
    im.alpha_composite(op("FarmStrip/sky_%s.png" % look))
    if look == "night":
        im.alpha_composite(op("FarmStrip/stars_0.png"))
    im.alpha_composite(m.tinted(op("FarmStrip/clouds_light.png"), look))
    im.alpha_composite(places.scene(node, look, i / 16))
    return im


def bar(w, chore, crew, look, t, OFF=17, bt=None):
    """You at 3x, workers at 2x further back, the place at 3x: WorkScene.PlaceLanes' close-up numbers."""
    node, name, loot = chore
    H, portrait, Z = 144, w < 700, 3
    im = Image.new("RGBA", (w, H))
    bg = place(node, look, int((t if bt is None else bt) * 8) % 16)
    vis = w / Z
    x0 = int(480 - vis / 2)
    im.paste(bg.crop((x0, OFF, x0 + int(vis) + 2, OFF + 48)).resize(((int(vis) + 2) * Z, H), 0))
    pad = 4 if portrait else 12
    W = w - 2 * pad
    scales = [3] + [2] * (crew - 1)
    units = 92
    if portrait and crew > 1:
        units = 70
    total = sum(units * s for s in scales)
    spare = W - total
    fits = crew == 1 or spare >= 0
    gap = spare / (crew + 1) if fits else spare / (crew - 1)
    x = gap if fits else 0
    d = ImageDraw.Draw(im)
    for i, sc in enumerate(scales):
        X, floor = int(pad + x), 144 - (18 if i == 0 else 26)
        step = W if crew == 1 else units * sc + gap - 32 * (sc - 2)
        a, since = lane(node, m.WHO[i], t + i * 1.63 * SECS)
        a = m.tinted(a.resize((CW * sc, 48 * sc), 0), look)
        l, y = X - PX * sc, floor - 48 * sc
        im.alpha_composite(a.crop((max(0, -l), max(0, -y), min(a.width, w - l), a.height)), (max(0, l), max(0, y)))
        if i:
            pw = math.floor(min(72, step - 4))
            px, y = X + 32 * sc - pw // 2, floor - 4
            d.rectangle((px, y, px + pw - 1, y + 19), fill=(13, 11, 9), outline=(138, 106, 44))
            d.rectangle((px + 1, y + 1, px + 1 + int((pw - 3) * since / SECS), y + 18), fill=(110, 88, 45))
            ic = m.item(loot, 16)
            im.paste(ic, (px + pw // 2 - 8, y + 2), ic)
        x += units * sc + gap
    if not portrait:
        f, tx = m.font(11), name.upper()
        x1 = w - 54
        x0 = x1 - d.textlength(tx, font=f) - 34
        d.rectangle((x0, 16, x1, 40), fill=(13, 11, 9), outline=(138, 106, 44))
        gx = x0 + 13
        d.polygon([(gx - 4, 28), (gx, 24), (gx + 4, 28), (gx, 32)], fill=(217, 173, 85))
        d.text((gx + 11, 21), tx, font=f, fill=(243, 205, 117))
    return m.frame_card(im.convert("RGB"), 1)


def today(w, chore, t):
    """Today's scene: the barn wall at 3x, the prop shaking on a hit."""
    im = Image.new("RGBA", (w, 144), (30, 20, 16, 255))
    b = op("Anim/bg_husbandry.png").resize((128 * 3, 144), 0)
    for x in range(0, w, 384):
        im.paste(b, (x, 0))
    a = op("Anim/player_tend_iron.png")
    since = t % SECS
    k = 5 if since < .1 else 6 if since < .22 else min(4, int(since / SECS * 5))
    x = w // 2 - 105
    im.alpha_composite(a.crop((k * 48, 0, k * 48 + 48, 48)).resize((144, 144), 0), (x, 0))
    n = op("Anim/%s_%s.png" % (chore[0], "hit" if since < .3 else "idle")).crop((0, 0, 48, 48)).resize((144, 144), 0)
    im.alpha_composite(n, (x + 78, 0))
    return m.frame_card(im.convert("RGB"), 1)


if __name__ == "__main__":
    m.OUT = OUT[:-1]
    L = ["day", "dusk", "dawn", "day", "day"]
    T = SECS * 3
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("all", "2"):
        m.sheet([(c[1], bar(1250, c, 1, l, T + SECS * .55 + i * .2)) for i, (c, l) in enumerate(zip(CHORES, L))], "2-every-chore.png", 1)
    if what in ("all", "1"):
        m.sheet([("Today", today(1250, CHORES[0], T + 1.5)), ("New", bar(1250, CHORES[0], 1, "day", T + 1.9))], "1-before-after.png", 1)
    if what in ("all", "3"):
        m.sheet([(c[1] + ", full crew", bar(1250, c, k, l, T + SECS * 1.02 + i * .5)) for i, (c, k, l) in enumerate(zip(CHORES, (5, 4, 5, 3, 5), ("dawn", "day", "day", "dusk", "night")))], "3-full-crew.png", 1)
    if what in ("all", "4"):
        im = Image.new("RGB", (3 * 400 + 12, 2 * 170 + 12), (18, 16, 14))
        for i, (c, k) in enumerate([(CHORES[0], 1), (CHORES[3], 1), (CHORES[4], 1), (CHORES[1], 3), (CHORES[2], 3), (CHORES[4], 5)]):
            im.paste(bar(374, c, k, "day", T + SECS * .6 + .3 * i), (12 + i % 3 * 400, 12 + i // 3 * 170))
        im.save(OUT + "4-phone.png")
    if what in ("all", "5"):  # one job from start to finish
        fr = [(c, [lane(c[0], "player", SECS * k + s)[0].resize((CW * 2, 96), 0) for k, s in ((0, .5), (1, 1.4), (2, .2), (4, 2.4), (5, .3))]) for c in CHORES]
        im = Image.new("RGB", (5 * 236 + 12, 5 * 124 + 12), (92, 128, 72))
        d = ImageDraw.Draw(im)
        for j, (c, r) in enumerate(fr):
            d.text((12, 8 + j * 124), c[1].upper(), font=m.font(11), fill=(250, 230, 180))
            for i, a in enumerate(r):
                im.paste(a, (12 + i * 236, 24 + j * 124), a)
        im.save(OUT + "5-a-job.png")
    if what in ("all", "gif"):
        frames = []
        for k in range(80):
            t = SECS * 5 + k * .2  # work at double speed: one whole job a loop
            rows = [bar(540, c, 1, l, t, bt=k * .1) for c, l in zip(CHORES, L)]
            im = Image.new("RGB", (rows[0].width, sum(r.height + 6 for r in rows)), (18, 16, 14))
            for i, r in enumerate(rows):
                im.paste(r, (0, i * (r.height + 6)))
            frames.append(im)
        pal = frames[3].quantize(255, dither=0)
        fr = [f.quantize(palette=pal, dither=0) for f in frames]
        fr[0].save(OUT + "6-moving.gif", save_all=True, append_images=fr[1:], duration=100, loop=0, optimize=False)
