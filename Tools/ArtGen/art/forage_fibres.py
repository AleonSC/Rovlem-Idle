"""Foraging's fibre plants in the strip over the list (thistles, the lotus pond, the silk moths' grove, the nightbloom dell, the
cocoons at the Astral Rift): each one's place (PLACES, forage_strip.place()) and the plant itself (PLANTS, forage_plants.plant()).
Their scenes behind the list are living_forage_fibres.py."""
import math

from . import wood_strip as ws
from .chore_poses import shade
from .forage_strip import ball, shrub

W, CX, TAU, spread = ws.W, ws.CX, math.tau, ws.spread
SILK, STARRY = ((132, 58, 116), (196, 104, 168), (236, 156, 208), (255, 216, 238)), ((26, 32, 100), (50, 70, 176), (92, 118, 232), (176, 196, 255))
DOWN, PURPLE = (250, 248, 252), ((124, 60, 164), (172, 96, 212), (216, 152, 244))


# ---------------------------------------------------------------- small things

def thistle(d, x, y, h, lean, gone, g=1.0, big=False):
    """One thistle, its foot at y: a spiny stem and a purple brush, or a ball of down."""
    X, Y = x + lean, y - h
    d.line((x, y, X, Y), fill=(78, 116, 66), width=2 if big else 1)
    for q in range(1, int(h * .7), 3 if big else 4):  # spiny leaves
        z, s, n = lean * q / h, 1 if q % 2 else -1, max(1, round((h * .30 if big else 2.4) * (1 - q / h)))
        d.line((x + z, y - q, x + z + s * n, y - q - n * .7), fill=(104, 148, 82))
        d.point((x + z + s * n, y - q - n * .7 - 1), fill=(190, 206, 140))
    if g < .4:
        return
    r = (3.2 if big else 1.4) * g
    d.ellipse((X - r * .8, Y - r * .6, X + r * .8, Y + r), fill=(96, 136, 72))
    if gone:
        q = r * 1.35
        d.ellipse((X - q, Y - q * 2, X + q, Y), fill=(206, 200, 216)); d.ellipse((X - q, Y - q * 2, X + q * .6, Y - q * .4), fill=DOWN)
    else:
        for i in range(int(-r), int(r) + 1):
            d.line((X + i * .6, Y - r * .4, X + i * 1.2, Y - r * .4 - 2 * r + abs(i) * .5), fill=PURPLE[2 if i < 0 else 1 if i < r * .6 else 0])


def lotus(d, x, y, s, g=1.0):
    """A lotus on the water or on its stem, s px to each side."""
    s *= g
    for a, n, c in ((-.5, 1.25, (196, 76, 124)), (.5, 1.25, (196, 76, 124)), (0, 1.3, (214, 96, 142)), (-1, 1.05, (236, 128, 166)), (1, 1.05, (222, 108, 150)),
                    (-.6, .8, (255, 206, 222)), (.6, .8, (250, 180, 204)), (0, .85, (255, 232, 240))):
        up, w = s * n * (1.05 - abs(a) * .6), max(.6, s * .24)
        d.polygon([(x, y), (x + a * s * n - w, y - up * .55), (x + a * s * n * 1.12, y - up), (x + a * s * n + w, y - up * .55)], fill=c)
    if s > 3:
        d.line((x - 1, y - s * .3, x + 1, y - s * .3), fill=(255, 206, 80))


def pad(d, x, y, w):
    d.ellipse((x - w, y - w * .25, x + w, y + w * .25 + 1), fill=(34, 88, 66)); d.ellipse((x - w, y - w * .25, x + w * .7, y + w * .2), fill=(84, 160, 106))
    d.line((x - w * .6, y - w * .1, x + w * .2, y - w * .1), fill=(140, 206, 138))


def cocoon(d, x, y, h, cols, vein=None):
    """A cocoon hanging from (x, y), h px long, wound round and round; vein: the light cracking it."""
    w = h * .34
    for j in range(int(h) + 1):
        q = w * math.sqrt(max(0, 1 - (2 * j / h - 1) ** 2)) + .3
        for i in range(int(-q), int(q) + 1):
            v = 2.5 - 1.6 * i / max(1, q) - (1 if (j + int(i * .6)) % 4 == 0 else 0)
            d.point((x + i, y + j), fill=cols[max(0, min(3, int(v)))])
    if vein and h > 4:
        d.line([(x - w * .4, y + h * .15), (x + w * .3, y + h * .4), (x - w * .3, y + h * .62), (x + w * .1, y + h * .9)], fill=vein)


def nightbloom(d, x, y, s, g=1.0):
    """A six-petalled white flower, blue in its shade, a golden heart."""
    for q, c in ((1.0, shade((136, 164, 232), g)), (.8, shade((250, 252, 255), g))):
        for i in range(6):
            a = math.pi * i / 3 + math.pi / 6
            u, v = math.cos(a) * s * q, math.sin(a) * .88 * s * q
            d.polygon([(x, y), (x + u * .55 - v * .3, y + v * .55 + u * .3), (x + u * 1.1, y + v * 1.1), (x + u * .55 + v * .3, y + v * .55 - u * .3)], fill=c)
    k = max(.6, s * .24)
    d.ellipse((x - k, y - k, x + k, y + k), fill=(250, 190, 60))


def moth(d, x, y, t, c, k=3):
    z = 1.6 * math.sin(TAU * t * 4 + x)
    for e in (-1, 1):
        d.polygon([(x, y), (x + e * k, y - 1 - z), (x + e * k, y + 1 - z * .4)], fill=c if e < 0 else shade(c, .86))
    d.line((x, y - 1, x, y + 1), fill=(84, 62, 70))


# ---------------------------------------------------------------- each place (d: lit; e: gives its own light; r: its dice)

def thistle_patch(d, e, t, r, th):
    for x in range(W):  # heather on the hill
        y = 38 + round(1.6 * math.sin(x / 31) + math.sin(x / 11))
        d.line((x, y, x, 46), fill=(150, 104, 148) if (x * 7) % 5 else (186, 140, 184))
        d.line((x, 43 + round(math.sin(x / 19)), x, 53), fill=(134, 150, 72))
    for x in spread(CX + 40, CX - 86, CX + 188):  # sheep
        for q, z in ((0, 0), (11, 1)):
            d.ellipse((x + q, 37 + z, x + q + 7, 42 + z), fill=(250, 246, 238)); d.line((x + q + 1, 42 + z, x + q + 6, 42 + z), fill=(196, 188, 184))
            d.rectangle((x + q + 6, 38 + z, x + q + 8, 40 + z), fill=(74, 62, 62)); d.point((x + q + 2, 43 + z), fill=(74, 62, 62)); d.point((x + q + 5, 43 + z), fill=(74, 62, 62))
    for row in range(3):  # a dry-stone wall
        x = -row * 4
        while x < W:
            w = r.randint(5, 9)
            c = shade((156, 148, 140), r.choice((.8, .92, 1.04)))
            d.rectangle((x, 49 - row * 3, x + w - 1, 51 - row * 3), fill=c); d.line((x, 49 - row * 3, x + w - 2, 49 - row * 3), fill=shade(c, 1.18))
            d.line((x, 51 - row * 3, x + w - 1, 51 - row * 3), fill=(86, 80, 80)); d.line((x + w - 1, 49 - row * 3, x + w - 1, 51 - row * 3), fill=(98, 92, 90))
            x += w
    for i, x in enumerate(range(4, W, 9)):
        x += r.randint(-3, 3)
        thistle(d, x, 54, r.randint(9, 17), 1.4 * math.sin(TAU * t - x * .05), r.random() < .4)


def lotus_pond(d, e, t, r, th):
    for y in range(38, 53):  # the pond, bank to bank
        k = (y - 38) / 14
        d.line((0, y, W, y), fill=tuple(int(a + (b - a) * k) for a, b in zip((156, 196, 206), (56, 122, 146))))
    d.line((0, 38, W, 38), fill=(70, 104, 60))
    for i in range(90):
        x, y, b = r.randrange(W), r.randint(40, 51), math.sin(((t + r.random()) % 1) * math.pi)
        if b > .35:
            d.line((x, y, x + int(b * 6), y), fill=(226, 242, 244))
    for x in spread(CX + 58):  # a red-railed bridge
        for i in range(-24, 25):
            y = 39 - 11 * math.sqrt(max(0, 1 - (i / 25) ** 2))
            d.line((x + i, y, x + i, y + 2), fill=(112, 72, 50)); d.point((x + i, y), fill=(216, 168, 120)); d.point((x + i, y - 5), fill=(226, 92, 76))
            if i % 8 == 0:
                d.line((x + i, y - 6, x + i, y), fill=(186, 60, 56))
        for q in (-13, 13):
            d.line((x + q, 33, x + q, 42), fill=(78, 50, 42))
    for i, x in enumerate(range(6, W, 15)):
        x, y = x + r.randint(-5, 5), 41 + (i * 5) % 11
        pad(d, x, y, 3 + (y - 38) * .42)
        if i % 3 != 1:
            lotus(d, x + r.randint(-4, 4), y + round(.6 * math.sin(TAU * t + i)), 2.2 + (y - 38) * .24)
    for i in range(26):  # reeds at its ends
        x, h = r.choice((CX - 150, CX + 130, CX - 280, CX + 260)) + r.gauss(0, 9), r.randint(8, 16)
        s = round(math.sin(TAU * t + x * .06))
        d.line((x, 53, x + s, 53 - h), fill=shade((116, 148, 80), r.choice((.8, 1, 1.2))))
        if i % 3 == 0:
            d.rectangle((x + s, 50 - h, x + s + 1, 54 - h), fill=(120, 76, 46))


def moth_cocoons(d, e, t, r, th):
    bark = ((50, 34, 48), (92, 66, 80), (138, 108, 116))
    for x, wd in ((CX - 320, 15), (CX - 214, 18), (CX - 92, 14), (CX + 74, 17), (CX + 196, 15), (CX + 330, 18)):  # old mulberries
        for q in range(wd):
            d.line((x + q + round(math.sin(q)), 0, x + q, 52), fill=shade(bark[2 if q < wd * .25 else 1 if q < wd * .7 else 0], .84 if (q * 5) % 7 < 2 else 1))
        for s in (-1, 1):
            m = x + wd / 2
            d.line((m, 22, m + s * 34, 11), fill=bark[1], width=3); d.line((m, 21, m + s * 34, 10), fill=bark[2])
            d.polygon([(m + s * wd * .4, 44), (m + s * wd * .95, 53), (m, 53)], fill=bark[1 if s < 0 else 0])
    for i, x in enumerate(range(9, W, 17)):  # cocoons on their threads
        x, y, h = x + r.randint(-4, 4), r.randint(17, 32), r.randint(7, 11)
        s = round(1.2 * math.sin(TAU * t + i * .7))
        d.line((x, 8, x + s, y), fill=(214, 180, 214))
        cocoon(e if i % 2 else d, x + s, y, h, [shade(c, .84 + .1 * math.sin(TAU * t + i)) for c in SILK])
    for i in range(16):
        shrub(d, r.randrange(W), 54, r.randint(5, 9), [shade(c, .9) for c in th["leaf"]], ((226, 148, 200),), i, t, 3)


def nightbloom_dell(d, e, t, r, th):
    for x in spread(CX + 54, CX - 236):  # a broken arch
        for q in (0, 30):
            for y in range(17, 52, 5):
                c = shade((112, 148, 152), .82 + (y * 7 + q) % 5 * .06)
                d.rectangle((x + q, y, x + q + 8, y + 4), fill=c); d.line((x + q, y, x + q + 7, y), fill=shade(c, 1.3)); d.line((x + q + 8, y, x + q + 8, y + 4), fill=shade(c, .66))
        d.arc((x, 3, x + 38, 32), 180, 360, fill=(112, 148, 152), width=8); d.arc((x, 3, x + 38, 32), 180, 300, fill=(162, 196, 194), width=1)
        for i, (a, b) in enumerate(((3, 16), (12, 8), (25, 7), (35, 24), (3, 32))):
            ball(d, x + a, b, 7, 5, th["leaf"], i)
            nightbloom(e, x + a, b, 3.4, .84 + .14 * math.sin(TAU * t + i))
    for i, x in enumerate(range(10, W, 21)):
        x, h = x + r.randint(-6, 6), r.randint(6, 13)
        ball(d, x, 54, 7, 4, th["leaf"], i)
        d.line((x, 54, x, 54 - h), fill=(98, 160, 122))
        nightbloom(e, x, 53 - h, 3 + i % 3 * .8, .84 + .14 * math.sin(TAU * t + i * .8))
    for i in range(46):  # pollen
        x, k = r.randrange(W), (t + r.random()) % 1
        if .1 < k < .9:
            e.point((x + 3 * math.sin(TAU * k + i), 50 - k * 30), fill=(255, 244, 190))


def bare(d, x, y, h, c, seed):
    """A bare tree gone to crystal; gives back its boughs' ends."""
    ends = []
    d.line((x + seed % 3 - 1, y - h, x + 2, y - h - 8), fill=c[1], width=2)
    d.line((x, y, x + seed % 3 - 1, y - h), fill=c[0], width=5); d.line((x - 1, y, x + seed % 3 - 2, y - h), fill=c[1], width=2); d.line((x - 2, y, x - 1, y - h * .8), fill=c[2])
    for s, a, b, z in ((-1, .45, .62, .5), (1, .52, .74, .46), (-1, .7, .95, .3), (1, .76, 1.02, .32)):
        X, Y = x + s * z * h, y - b * h
        d.line((x, y - a * h, X, Y), fill=c[0], width=3); d.line((x, y - a * h - 1, X, Y - 1), fill=c[1 if s > 0 else 2])
        d.line((x + s * z * h * .6, y - (a + (b - a) * .6) * h, X + s * 3, Y - h * .16), fill=c[1])
        ends += [(X, Y), (x + s * z * h * .55, y - (a + (b - a) * .55) * h)]
    return ends


def rift_cocoons(d, e, t, r, th):
    for x in spread(CX - 14):  # the tear
        for y in range(1, 40):
            q = math.sqrt(max(0, 1 - ((y - 20) / 20) ** 2)) * (7 + .8 * math.sin(TAU * t)) + .5 * math.sin(y * .9 + TAU * t)
            m = x + 5 * math.sin(y * .16) + 2 * math.sin(y * .4)
            e.line((m - q - 1, y, m + q + 1, y), fill=(196, 150, 255))
            if q > 1:
                e.line((m - q + 1, y, m + q - 1, y), fill=(70, 214, 226))
                e.line((m - q * .5, y, m + q * .4, y), fill=(226, 255, 255))
    for i, x in enumerate(spread(CX - 120, CX + 34, CX + 160)):  # islands adrift
        y = 13 + i % 3 * 5 + round(1.6 * math.sin(TAU * t + i))
        d.polygon([(x, y), (x + 26, y), (x + 17, y + 6), (x + 12, y + 11), (x + 7, y + 6)], fill=(62, 52, 118)); d.polygon([(x, y), (x + 12, y), (x + 12, y + 11), (x + 7, y + 6)], fill=(98, 84, 170))
        d.line((x, y, x + 26, y), fill=(190, 170, 250)); e.polygon([(x + 11, y - 1), (x + 13, y - 6), (x + 15, y - 1)], fill=(90, 236, 230))
    c = ((44, 34, 78), (84, 70, 150), (146, 128, 226))
    for i, x in enumerate(spread(CX - 176, CX - 62, CX + 78, CX + 214)):
        for j, (X, Y) in enumerate(bare(d, x, 53, 44 - i % 2 * 5, c, i)):
            s = round(math.sin(TAU * t + i + j))
            d.line((X, Y, X + s, Y + 3), fill=(170, 186, 250))
            cocoon(e, X + s, Y + 3, 8 + j % 3, [shade(q, .86 + .12 * math.sin(TAU * t + j)) for q in STARRY], (120, 250, 240))
    for i in range(24):  # crystals, and light in the ground
        x, h = r.randrange(W), r.randint(3, 9)
        d.polygon([(x - 2, 54), (x - 1, 54 - h * .7), (x + 1, 54 - h), (x + 2, 54)], fill=(104, 90, 206)); e.line((x + 1, 54 - h, x, 54 - h * .4), fill=(150, 244, 240))


PLACES = {f.__name__: f for f in (thistle_patch, lotus_pond, moth_cocoons, nightbloom_dell, rift_cocoons)}


# ---------------------------------------------------------------- the plant you pick (as forage_plants.plant(): five parts)

def patch(d, x0, y0, grown, sw, t, leaf):
    """Thistles in full down."""
    d.ellipse((x0 - 19, y0 - 4, x0 + 19, y0 + 2), fill=(104, 78, 50)); d.line((x0 - 15, y0 - 4, x0 + 13, y0 - 4), fill=(136, 104, 66))
    for i, u in reversed(list(enumerate((-13, -6, 1, 8, 15)))):
        g, h = grown[i], (24, 31, 27, 33, 23)[i]
        n = max(3, round(h * max(g, .3)))
        thistle(d, x0 + u, y0 - 1 - i % 2, n, sw(n), True, 1.25 * g, True)
        if g > .7:  # a side shoot still in flower
            thistle(d, x0 + u, y0 - 1, round(n * (.72, .60, .50, .64, .74)[i]), sw(n) + (-5, -6, 4, 5, 5)[i], False, .85, True)


def pool(d, x0, y0, grown, sw, t, leaf):
    """Lotuses standing out of a corner of the pond."""
    d.ellipse((x0 - 22, y0 - 7, x0 + 22, y0 + 2), fill=(66, 92, 62)); d.ellipse((x0 - 20, y0 - 6, x0 + 20, y0 + 1), fill=(64, 134, 158)); d.ellipse((x0 - 18, y0 - 6, x0 + 8, y0 - 3), fill=(128, 190, 202))
    for x, y, w in ((-13, -1, 7), (12, 0, 8), (0, -4, 6)):
        pad(d, x0 + x, y0 + y, w)
    for i, u in reversed(list(enumerate((-14, -7, 1, 8, 15)))):
        g, h, y = grown[i], (17, 25, 20, 28, 16)[i], y0 - 2 - i % 2
        n = max(3, round(h * max(g, .15)))
        s = sw(n)
        d.line((x0 + u, y, x0 + u + s, y - n), fill=(78, 138, 86), width=2); d.line((x0 + u, y, x0 + u + s, y - n), fill=(136, 192, 118))
        if g > .3:
            lotus(d, x0 + u + s, y - n + 1, 6.4, g)


def bough(d, x0, y0, grown, sw, t, leaf, bark, cols, vein):
    """A low tree bent over, five cocoons under its boughs."""
    s = sw(30)
    for q, c in ((3, bark[0]), (0, bark[1]), (-2, bark[2])):
        d.line([(x0 - 3 + q, y0), (x0 - 2 + q, y0 - 18), (x0 + 1 + q + s * .5, y0 - 34)], fill=c, width=3 if q >= 0 else 2)
    for a, b in ((-20, 31), (21, 32), (-12, 38), (13, 39)):
        d.line((x0, y0 - 27 + abs(a) % 3, x0 + a + s, y0 - b), fill=bark[1], width=3); d.line((x0, y0 - 28 + abs(a) % 3, x0 + a + s, y0 - b - 1), fill=bark[2])
        if vein:
            d.line((x0 + a * .6 + s, y0 - b * .97, x0 + a * 1.1 + s, y0 - b - 7), fill=bark[1])
    if vein:
        d.line((x0 + s * .5, y0 - 34, x0 + 2 + s, y0 - 44), fill=bark[1], width=2); d.point((x0 + 2 + s, y0 - 45), fill=bark[2])
    if leaf:
        for i, (a, b, w) in enumerate(((-17, 36, 9), (18, 37, 9), (0, 41, 11), (-9, 44, 8), (10, 45, 8))):
            ball(d, x0 + a + s, y0 - b, w, w * .6, leaf, 30 + i)
    for q in (-7, 7):
        d.line((x0, y0 - 4, x0 + q, y0), fill=bark[1], width=2)
    for i, g in enumerate(grown):
        a, b, h = ((-19, 29, 13), (-10, 32, 15), (6, 26, 13), (12, 32, 16), (20, 30, 13))[i]
        z = s + round(math.sin(TAU * t + i) * .7)
        d.line((x0 + a + s, y0 - b - 3, x0 + a + z, y0 - b + 3), fill=(222, 204, 230))
        if g > .15:
            cocoon(d, x0 + a + z, y0 - b + 3, max(3, h * g), cols, vein if g > .6 else None)


def grove(d, x0, y0, grown, sw, t, leaf):
    bough(d, x0, y0, grown, sw, t, leaf, ((56, 38, 54), (98, 70, 84), (150, 118, 126)), SILK, None)


def rift(d, x0, y0, grown, sw, t, leaf):
    bough(d, x0, y0, grown, sw, t, None, ((44, 34, 78), (84, 70, 150), (150, 132, 230)), STARRY, (140, 252, 244))
    for q, h in ((-13, 8), (14, 10), (17, 6)):
        d.polygon([(x0 + q - 2, y0), (x0 + q - 1, y0 - h * .7), (x0 + q + 1, y0 - h), (x0 + q + 2, y0)], fill=(112, 98, 214)); d.line((x0 + q + 1, y0 - h, x0 + q, y0 - h * .4), fill=(160, 248, 244))


def vine(d, x0, y0, grown, sw, t, leaf):
    """A mound of nightbloom vines, its flowers open."""
    s = sw(24)
    for i, (a, b, w, h) in enumerate(((-10, 7, 11, 8), (11, 7, 11, 8), (0, 13, 14, 11), (-6, 21, 9, 7), (7, 22, 9, 7))):
        ball(d, x0 + a + round(s * b / 24), y0 - b, w, h, leaf, 50 + i)
    for i, g in enumerate(grown):
        a, b = ((-15, 10), (-8, 23), (1, 12), (9, 25), (16, 11))[i]
        x, y = x0 + a + round(s * b / 24), y0 - b
        if g < .3:
            d.point((x, y), fill=(196, 226, 176))
        else:
            nightbloom(d, x, y, 7 * g, .92 + .08 * math.sin(TAU * t + i))


PLANTS = {"thistle_patch": patch, "lotus_pond": pool, "moth_cocoons": grove, "nightbloom_dell": vine, "rift_cocoons": rift}
