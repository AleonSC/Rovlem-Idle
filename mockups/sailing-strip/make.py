"""Mockup: Sailing's bar as living strips (run from the repo's root: python3 mockups/sailing-strip/make.py [1-6]; the GIF
takes a few minutes). The quay for the dock chores, a deck for each crew job, your skiff, your ship."""
import functools
import math
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path[:0] = ["mockups/farm-chores", "Tools/ArtGen"]
import anim  # noqa: E402
import make as m  # noqa: E402  the farm chores' sheet helpers
from art import arms, forage_pose  # noqa: E402
from art.chore_poses import lerp, outline, shade as sh  # noqa: E402
from artgen import hexc  # noqa: E402

import importlib.util  # noqa: E402
_s = importlib.util.spec_from_file_location("sail_places", "mockups/sailing-strip/places.py")
places = importlib.util.module_from_spec(_s)
_s.loader.exec_module(places)

A, OUT, TAU = "Assets/Resources/Art/", "mockups/sailing-strip/", math.tau
op = functools.lru_cache(None)(lambda p: Image.open(A + p).convert("RGBA"))
NODES = [("dock_scrub_deck", "Scrubbing the Deck", "coins"), ("dock_coil_rope", "Coiling Rope", "coins"),
         ("dock_top_off_kegs", "Topping Off the Kegs", "coins"), ("dock_load_ship", "Loading the Ship", "coins"),
         ("dock_tar_hull", "Tarring the Hull", "coins"),
         ("crew_ferry", "Harbour Ferry Shiphand", "coins"), ("crew_fishing_boat", "Fishing Boat Shiphand", "raw_shrimp"),
         ("crew_merchant_ship", "Merchant Ship Shiphand", "ore_copper"),
         ("sail_coastal_run", "Coastal Run", "raw_trout"), ("sail_chart_waters", "Chart the Waters", "coins"),
         ("sail_island_hop", "Island Hop", "sunfruit"), ("sail_river_trade", "River Trade", "log_maple"),
         ("sail_trade_route", "Trade Route", "ore_gold"), ("sail_firmament", "The Firmament", "coins"),
         ("sail_far_isles", "Far Isles", "ore_duskite"), ("sail_edge_of_map", "Edge of the Map", "ore_starsteel")]
BY = {n[0]: n for n in NODES}
SECS, CW, PX = 3.6, 112, 12
WOOD, STEEL, ROPE, PALE, INK = (150, 104, 66), (176, 184, 198), (226, 202, 152), (240, 232, 214), (24, 16, 12)


def lay(*fns, size=(CW, 48)):
    im = Image.new("RGBA", size)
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
    stand_ = anim.player_pose(0, dy + (forage_pose.KNEEL if kneel else 0), who, None, "harvest", arm=False)

    def draw(c):
        stand_(c)
        if kneel:
            forage_pose.knee(c, who, hexc(look["cloth"]), dy / 48)
    return anim.render48(draw)


def hand(im, who, x, y):
    """A floating hand at x, y of the worker's frame."""
    px = arms.hand_pixels(x + PX, y, hexc(anim.LOOKS[who]["skin"]), way=(1, 0))
    im.alpha_composite(lay(lambda d: [d.point(q, fill=c) for q, c in px.items()]))


def stand(im, who, dy=0, kneel=False, dx=0):
    im.alpha_composite(body(who, dy, kneel), (PX + dx, 0))


def shadow(im, x0, x1):
    ImageDraw.Draw(im).rectangle((x0, 45, x1, 47), fill=(24, 20, 18, 255))


def icon(name, px=12):
    return outline(op("Items/%s.png" % name).resize((px, px), Image.NEAREST))


def lit(im, look):
    """The hour's tint; lanterns and lit windows keep their own light."""
    a, o = np.asarray(im), np.asarray(m.tinted(im, look)).copy()
    k = (a[..., :3] == (255, 214, 120)).all(axis=-1)
    o[k] = a[k]
    return Image.fromarray(o, "RGBA")


def cv():
    return Image.new("RGBA", (CW, 48))


# ---- each job: (who, frame 0-25, done of five, seconds since the last landed or None, time) -> one lane's canvas

def scrub(who, f, n, fly, t):
    im = cv()
    shadow(im, 24, 104)

    def planks(d):  # the grimy boards, one more bright each go
        for k in range(5):
            x = 46 + k * 11
            clean = k < n
            c = (232, 192, 134) if clean else (110, 88, 62)
            d.polygon([(x, 41), (x + 10, 41), (x + 10, 46), (x, 46)], fill=c)
            d.line((x, 43, x + 10, 43), fill=sh(c, .82))
            if not clean:
                d.point([(x + 2, 42), (x + 6, 44), (x + 8, 42), (x + 4, 45)], fill=(70, 62, 44))
            elif fly is not None and k == n - 1 and fly < 1:
                d.line((x + 5, 38, x + 5, 44), fill=(255, 255, 240))
                d.line((x + 2, 41, x + 8, 41), fill=(255, 255, 240))
    im.alpha_composite(lay(planks))

    def bucket(d):
        d.polygon([(14, 36), (25, 36), (23, 46), (16, 46)], fill=(146, 100, 62))
        d.line((15, 40, 24, 40), fill=STEEL)
        for k in range(4):
            d.ellipse((13 + k * 3, 33 - k % 2, 17 + k * 3, 37 - k % 2), fill=(236, 248, 252))
    s = (0, 4, 8, 4)[f // 2 % 4] if f < 22 else 9
    x = 46 + min(n, 4) * 6 + s
    stand(im, who, 1 if s > 5 else 0, True, min(n, 4) * 3)
    im.alpha_composite(lay(bucket))
    im.alpha_composite(lay(lambda d: (d.rectangle((x, 38, x + 13, 40), fill=(180, 126, 76)), d.rectangle((x + 1, 41, x + 12, 43), fill=(244, 232, 196)))))
    im.alpha_composite(lay(lambda d: [d.ellipse((x + 12 - k * 5 % 23, 41 - k * 3 % 5, x + 15 - k * 5 % 23, 44 - k * 3 % 5), fill=(240, 250, 255)) for k in range(6)]))
    for q in (3, 9):
        hand(im, who, x + q - PX, 36)
    return im


def rope(who, f, n, fly, t):
    im = cv()
    shadow(im, 24, 92)
    stand(im, who, 1 if f % 8 > 3 and f < 23 else 0)
    k = n + (f / 24 if f < 24 else 0)

    def heap(d):  # the coil, a turn higher each go
        for j in range(2 + n):
            w = 32 - j * 2
            d.ellipse((74 - w // 2, 41 - j * 3, 74 + w // 2, 46 - j * 3), fill=sh(ROPE, .8 if j % 2 else 1.0), outline=(150, 114, 70))
        w = 30 - n * 2
        d.arc((74 - w // 2, 35 - n * 3, 74 + w // 2, 40 - n * 3), 0, 360 * (k - n), fill=ROPE, width=2)
    im.alpha_composite(lay(heap))
    a, b = f % 8 / 8, (f + 4) % 8 / 8
    h1, h2 = (30 + 5 * a, 34 - 13 * a), (30 + 5 * b, 34 - 13 * b)
    top = 37 - n * 3
    im.alpha_composite(lay(lambda d: d.line((66, 0, h1[0] + PX, min(h1[1], h2[1])), fill=ROPE, width=2),
                           lambda d: d.line((h1[0] + PX, h1[1], h2[0] + PX, h2[1]), fill=ROPE, width=2),
                           lambda d: d.line((h1[0] + PX, max(h1[1], h2[1]), 60 + 6 * math.cos(f / 24 * TAU), top), fill=ROPE, width=2)))
    hand(im, who, *map(round, h1))
    hand(im, who, *map(round, h2))
    return im


def kegs(who, f, n, fly, t):
    im = cv()
    shadow(im, 24, 110)
    im.alpha_composite(lay(lambda d: [places.keg(d, 90 + k % 2 * 10, 46 - k // 2 * 11, 9, 10) for k in range(n)]))
    stand(im, who)
    fill = f / 23 if f < 24 else 1

    def keg(d):
        places.keg(d, 58, 46, 22, 21, (164, 108, 62))
        d.ellipse((60, 23, 78, 28), fill=(92, 58, 38))
        d.ellipse((61, 27 - 3 * fill, 77, 30 - 3 * fill), fill=(238, 176, 66))
        if fill > .6:
            for k in range(5):
                d.ellipse((60 + k * 3, 22 - k % 2 - 2 * fill, 65 + k * 3, 27 - k % 2), fill=(255, 248, 226))
    im.alpha_composite(lay(keg))
    if fly is not None and fly < .3:
        im.alpha_composite(lay(lambda d: [d.ellipse((60 + k * 5, 19 - 6 * math.sin(fly / .3 * math.pi) + k % 2 * 3, 62 + k * 5, 21 - 6 * math.sin(fly / .3 * math.pi) + k % 2 * 3), fill=(255, 248, 226)) for k in range(4)]))
    tip = 0 if f < 3 or f > 22 else 1

    def jug(d):
        if tip:
            d.polygon([(43, 9), (54, 5), (62, 14), (52, 20)], fill=STEEL)
            d.line((44, 9, 54, 5), fill=sh(STEEL, 1.25))
            d.line((61, 15, 64, 16), fill=STEEL, width=2)
        else:
            d.rectangle((46, 13, 57, 27), fill=STEEL)
            d.line((46, 13, 46, 27), fill=sh(STEEL, 1.25))
    im.alpha_composite(lay(jug))
    if tip:
        d = ImageDraw.Draw(im)
        d.line((64, 17, 66, 20, 66, 25), fill=(238, 176, 66), width=3)
        d.line((65, 18, 66, 25), fill=(255, 222, 130))
    hand(im, who, 32, 16 if tip else 22)
    hand(im, who, 40 if tip else 34, 20 if tip else 28)
    return im


def load(who, f, n, fly, t):
    im = cv()
    shadow(im, 24, 108)
    SL = [(66, 46), (80, 46), (94, 46), (73, 33), (87, 33)]
    up = min(f, 20) / 20
    flying = f >= 24
    done = n - 1 if flying and n else n
    im.alpha_composite(lay(*[functools.partial(places.crate, x=x, y=y, s=12) for x, y in SL[:done]]))
    stand(im, who, 1 if f % 8 > 3 and f < 21 else 0)
    x, y = 82, 44 - 26 * up
    if f > 20:  # swung over its place and let down
        k = (f - 20) / 5
        sx, sy = SL[min(4, done)]
        x, y = lerp(82, sx + 6, k), lerp(18, sy, k * k)
    s = round(1.4 * math.sin(f))
    im.alpha_composite(lay(lambda d: (d.line((84, 0, x + s, y - 17), fill=ROPE), d.line((x + s, y - 17, x - 6 + s, y - 12), fill=ROPE), d.line((x + s, y - 17, x + 6 + s, y - 12), fill=ROPE)),
                           lambda d: places.crate(d, round(x) - 6 + s, round(y), 12, (208, 152, 92))))
    a, b = f % 8 / 8, (f + 4) % 8 / 8
    im.alpha_composite(lay(lambda d: d.line((62, 0, 44, 18, 42, 36), fill=ROPE), lambda d: d.ellipse((36, 41, 50, 46), fill=ROPE, outline=(150, 114, 70))))
    hand(im, who, 32, round(17 + 14 * a))
    hand(im, who, 31, round(17 + 14 * b))
    return im


def tar(who, f, n, fly, t):
    im = cv()
    shadow(im, 24, 110)

    def hull(d):
        c = (186, 130, 82)
        d.polygon([(52, 6), (111, 3), (111, 46), (68, 46), (57, 34)], fill=c)
        for k, y in enumerate((11, 19, 27, 35, 43)):
            if k < n:
                d.line((54 + max(0, k - 2) * 5, y, 111, y - 1), fill=(48, 38, 40), width=7)
                d.line((62 + k * 3, y - 2, 82 + k * 4, y - 2), fill=(112, 100, 112))
            d.line((52 + max(0, k - 2) * 5, y + 4, 111, y + 3), fill=sh(c, .62))
        d.line((52, 6, 111, 3), fill=(226, 182, 92), width=2)
    im.alpha_composite(lay(hull))
    k = min(n, 4)
    y = (11, 19, 27, 35, 43)[k]
    x0 = 57 + max(0, k - 2) * 5
    x = x0 + (f / 23 * (42 - max(0, k - 2) * 5) if f < 24 else 42)
    if n < 5:
        d = ImageDraw.Draw(im)
        d.line((x0, y, x, y), fill=(48, 38, 40), width=7)
        d.line((x0 + 3, y - 2, x, y - 2), fill=(112, 100, 112))
    stand(im, who, 0, k > 2, round((x - x0) * .3))
    hy = lerp(20, 36, k / 4)
    hx = 34 + PX + (x - x0) * .3
    bx = x + (f % 4 > 1)
    im.alpha_composite(lay(lambda d: d.line((hx - 6, hy + 2, bx - 4, y), fill=WOOD, width=2), lambda d: d.rectangle((bx - 4, y - 3, bx + 2, y + 3), fill=(60, 48, 48))))
    hand(im, who, round(hx) - PX - 4, round(hy))
    hand(im, who, round(lerp(hx, bx, .45)) - PX, round(lerp(hy, y, .45)))
    im.alpha_composite(lay(lambda d: (d.rectangle((12, 37, 23, 45), fill=(84, 86, 98)), d.ellipse((12, 35, 23, 39), fill=(40, 32, 34)))))
    d = ImageDraw.Draw(im)
    for q in range(3):
        u = (t * .8 + q / 3) % 1
        d.ellipse((15 + 3 * math.sin(u * 6 + q), 32 - 14 * u, 18 + 3 * math.sin(u * 6 + q), 35 - 14 * u), fill=(214, 210, 212, int(190 * (1 - u))))
    return im


def ferry(who, f, n, fly, t):
    """Working the long sweep; fares drop in the box."""
    im = cv()
    shadow(im, 24, 60)
    a = f / 24 * TAU * 2 if f < 24 else 0
    dx = round(2 * math.sin(a))
    stand(im, who, 1 if math.cos(a) > .3 else 0, dx=dx)
    hx, hy = 47 + 5 * math.sin(a), 25 + 2.5 * math.cos(a)
    im.alpha_composite(lay(lambda d: (d.rectangle((70, 32, 73, 46), fill=(110, 74, 48)), d.rectangle((68, 30, 75, 33), fill=STEEL))))
    tx, ty = 108 - 6 * math.sin(a), 43 - 4 * math.cos(a)
    im.alpha_composite(lay(lambda d: d.line((hx - 5, hy - 2, 71, 31, tx - 10, ty - 5), fill=(206, 158, 100), width=2),
                           lambda d: d.line((tx - 12, ty - 6, tx, ty), fill=(222, 178, 118), width=5)))
    hand(im, who, round(hx) - PX - 2, round(hy))
    hand(im, who, round(hx) - PX + 6, round(hy) + 2)
    im.alpha_composite(lay(lambda d: (d.rectangle((80, 38, 95, 46), fill=(150, 62, 56)), d.line((80, 38, 95, 38), fill=(226, 182, 92)), d.rectangle((86, 41, 89, 43), fill=(226, 182, 92))),
                           *[functools.partial(lambda d, k: d.ellipse((80 + k * 3, 34 - k % 2 * 2, 84 + k * 3, 38 - k % 2 * 2), fill=(250, 206, 92)), k=k) for k in range(n)]))
    if fly is not None and fly < .45:
        u = fly / .45
        x, y = lerp(108, 88, u), lerp(24, 34, u) - 16 * math.sin(math.pi * u)
        im.alpha_composite(lay(lambda d: d.ellipse((x - 2, y - 3, x + 3, y + 2), fill=(255, 224, 120))))
    return im


def net(who, f, n, fly, t):
    """Hauling the net in over the rail, then tipping it in the box."""
    im = cv()
    shadow(im, 24, 104)
    stand(im, who, 1 if f % 8 > 3 and f < 22 else 0)
    up = min(1, f / 21)
    box = (90, 34)

    def catch(d):
        cols = [(236, 140, 112), (150, 190, 206), (220, 232, 236)]
        for k in range(n * 3):
            d.ellipse((87 + k * 7 % 18, 35 - k // 5 * 3, 93 + k * 7 % 18, 38 - k // 5 * 3), fill=cols[k % 3])

    def crate_(d):
        d.rectangle((86, 37, 109, 46), fill=(196, 146, 92))
        for y in (40, 43):
            d.line((86, y, 109, y), fill=(140, 98, 60))
        d.line((86, 37, 109, 37), fill=(232, 186, 124))
    im.alpha_composite(lay(catch))
    im.alpha_composite(lay(crate_))
    x, y = (68, lerp(46, 14, up)) if f < 24 else (92, 18)
    a, b = f % 8 / 8, (f + 4) % 8 / 8

    def bag(d):
        h = 12 + 6 * up
        d.polygon([(x - 2, y - 2), (x + 2, y - 2), (x + 9, y + h * .6), (x + 5, y + h), (x - 5, y + h), (x - 9, y + h * .6)], fill=(120, 142, 132))
        r = random.Random(4)
        for _ in range(9):
            qx, qy = x + r.randint(-6, 4), y + h * r.uniform(.4, .9)
            d.ellipse((qx, qy, qx + 4, qy + 2), fill=r.choice([(236, 140, 112), (166, 202, 214), (224, 234, 236)]))
        for k in range(-9, 10, 4):
            d.line((x, y - 2, x + k, y + h * .7), fill=(214, 200, 160))
        d.line((x - 8, y + h * .5, x + 8, y + h * .5), fill=(214, 200, 160))
    if f < 24:
        im.alpha_composite(lay(lambda d: d.line((66, 0, x, y - 2), fill=ROPE), lambda d: d.line((66, 0, 47, 19, 45, 38), fill=ROPE)))
        im.alpha_composite(lay(bag))
        d = ImageDraw.Draw(im)
        for k in range(5):  # dripping
            u = (t * 1.6 + k * .23) % 1
            if up > .2:
                d.line((x - 6 + k * 3, y + 18 + u * 14, x - 6 + k * 3, y + 20 + u * 14), fill=(206, 234, 244))
    elif fly is not None:
        r = random.Random(2)
        im.alpha_composite(lay(*[functools.partial(lambda d, qx, qy, c: d.ellipse((qx, qy, qx + 6, qy + 3), fill=c), qx=r.randint(86, 102), qy=r.randint(12, 32), c=c) for c in [(236, 140, 112), (166, 202, 214), (224, 234, 236)] * 3]))
    hand(im, who, 34, round(18 + 13 * a))
    hand(im, who, 33, round(18 + 13 * b))
    return im


def hoist(who, f, n, fly, t):
    """Hoisting a square sail, which cracks open as the wind takes it."""
    im = cv()
    shadow(im, 24, 108)
    stand(im, who, 1 if f % 8 > 3 and f < 23 else 0)
    up = min(1, f / 22)
    full = 1 if f >= 24 or (fly is not None and fly < .5) else 0
    if fly is not None and fly < .5:
        up = 1
    y0 = round(lerp(30, 3, up))
    b = (6 if full else 1) + math.sin(t * 5)

    def pole(d):
        d.rectangle((76, 0, 79, 46), fill=(120, 80, 52))
        d.line((76, 0, 76, 46), fill=(168, 118, 76))

    def sail(d):
        y1 = y0 + (28 if up > .5 else 28 * max(.25, up * 2))
        y1 = min(y1, 33)
        d.polygon([(60, y0), (98, y0), (98 + b, (y0 + y1) / 2), (97, y1), (59, y1), (60 + b, (y0 + y1) / 2)], fill=PALE)
        for q in (69, 79, 89):
            d.line((q, y0, q + b, (y0 + y1) / 2, q - 1, y1), fill=sh(PALE, .86))
        if y1 - y0 > 14:
            m_ = (y0 + y1) / 2
            d.ellipse((74 + b, m_ - 5, 85 + b, m_ + 5), fill=(204, 74, 64))
            d.ellipse((77 + b, m_ - 2, 82 + b, m_ + 2), fill=PALE)
        d.line((57, y0, 101, y0), fill=(110, 72, 46), width=2)
    im.alpha_composite(lay(pole))
    im.alpha_composite(lay(sail))
    im.alpha_composite(lay(lambda d: d.line((77, 0, 48, 14, 45, 40), fill=ROPE)))
    im.alpha_composite(lay(*[functools.partial(places.crate, x=62 + k % 4 * 11 + k // 4 * 5, y=46 - k // 4 * 9, s=9) for k in range(n)]))
    if full:
        d = ImageDraw.Draw(im)
        for k in range(3):
            d.line((96 + (fly or 0) * 20, 8 + k * 9, 108, 8 + k * 9), fill=(255, 255, 255, 220))
    a, b_ = f % 8 / 8, (f + 4) % 8 / 8
    hand(im, who, 35, round(16 + 14 * a))
    hand(im, who, 34, round(16 + 14 * b_))
    return im


def heave(im, pitch, bob, mid=56):
    """The boat tipped by pitch px at its ends (bow right), and lifted."""
    a = np.asarray(im)
    o = np.zeros_like(a)
    for x in range(a.shape[1]):
        s = int(round(bob - pitch * (x - mid) / mid))
        if s >= 0:
            o[s:, x] = a[:a.shape[0] - s, x]
        else:
            o[:s, x] = a[-s:, x]
    return o


def float_(a, wl, t, x0, x1, speed, burst=0.0, dark=(20, 50, 74)):
    """Sinks the boat to its waterline and draws its foam, wake and bow wave."""
    h, w = a.shape[:2]
    for x in range(w):
        y = wl + int(round(math.sin(x / 6 + t * 5) * .8))
        solid = a[y - 2:y + 1, x, 3].max() > 0 if y < h else False
        a[y:, x] = 0
        if solid:
            a[y, x] = (240, 250, 252, 255) if (x * 3 + int(t * 14)) % 7 < 5 else (176, 214, 226, 255)
            for k in range(1, 5):  # her shadow on the water
                if y + k < h and (x + k) % 3:
                    a[y + k, x] = dark + (120 - k * 18,)
    im = Image.fromarray(a, "RGBA")
    d = ImageDraw.Draw(im)
    white, pale = (244, 252, 254, 255), (190, 224, 234, 255)
    for k in range(7):  # wake
        u = (t * 1.6 + k / 7) % 1
        x = x0 - u * 26
        d.line((x, wl + 1 + k % 3, x + 5 - 3 * u, wl + 1 + k % 3), fill=white if k % 2 else pale)
    for k in range(6):  # the bow wave
        d.line((x1 - 10 + k * 2, wl - max(0, 2 - abs(k - 3)) - (int(t * 9 + k) % 2), x1 - 10 + k * 2, wl + 1), fill=white)
    if burst > 0:
        r = random.Random(3)
        for _ in range(26):
            q, v = r.uniform(-14, 9), r.uniform(5, 19)
            x, y = x1 - 4 + q * (1.3 - burst), wl - v * math.sin(burst * math.pi)
            d.rectangle((x, y, x + r.randint(0, 1), y + r.randint(0, 1)), fill=white if r.random() < .6 else pale)
    return im


def skiff(node, who, f, n, fly, t):
    """Your own boat: at the tiller, the sail filling over the run, the cargo piling up amidships."""
    im = cv()
    gust = max(0, 1 - fly / .8) if fly is not None else 0
    fill = max(gust, .25 + .7 * min(1, f / 23))
    flap = math.sin(t * 9) * (1 - fill) * 1.5
    red = {"sail_river_trade": (206, 156, 84), "sail_chart_waters": (92, 142, 178), "sail_island_hop": (232, 122, 82)}.get(node, (240, 232, 214))

    def sails(d):
        c = 45 - 6 * fill
        d.polygon([(65, 1), (65, 24), (c, 24), (c - 2 - 2 * fill + flap, 15)], fill=red)
        d.line((63, 4, c + 4, 22), fill=sh(red, .86))
        d.line((64, 12, c, 20), fill=sh(red, .8))
        d.polygon([(69, 3), (103, 29), (72, 29), (76 + 5 * fill + flap, 16)], fill=sh(PALE, .97))
        d.line((71, 8, 84 + 3 * fill, 27), fill=sh(PALE, .84))
    im.alpha_composite(lay(sails))
    im.alpha_composite(lay(lambda d: (d.rectangle((66, 0, 68, 34), fill=(128, 86, 54)), d.line((66, 0, 66, 34), fill=(172, 122, 78)), d.line((42 - 6 * fill, 25, 67, 25), fill=(150, 104, 66), width=2))))
    im.alpha_composite(lay(lambda d: d.polygon([(66, 0), (56, 1 + (math.sin(t * 8) > 0)), (66, 4)], fill=(63, 143, 168))))
    loot = "sea_chart" if node == "sail_chart_waters" else BY[node][2]
    ic = icon(loot, 14)
    flying = fly is not None and fly < .5
    for k in range(n - 1 if flying else n):
        im.alpha_composite(ic, (50 + k % 4 * 10 + k // 4 * 5, 23 - k // 4 * 7 + k % 2))
    lean = round(2 * math.sin(min(f, 23) / 23 * math.pi))
    stand(im, who, 0, dx=-lean)
    im.alpha_composite(lay(lambda d: d.line((13, 32, 30 - lean, 29), fill=(206, 158, 100), width=2), lambda d: d.line((42 - 6 * fill, 25, 43, 30), fill=ROPE)))
    hand(im, who, 17 - lean, 29)

    def hull(d):
        c = (164, 104, 62)
        d.polygon([(9, 32), (15, 33), (90, 33), (106, 27), (98, 42), (90, 46), (18, 46), (11, 41)], fill=c)
        d.polygon([(10, 37), (100, 37), (98, 42), (90, 46), (18, 46), (11, 41)], fill=sh(c, .8))
        for y in (36, 40):
            d.line((11, y, 101, y - 1), fill=sh(c, .62))
        d.line((9, 32, 15, 33, 90, 33, 106, 27), fill=(238, 194, 100), width=2)
        d.rectangle((5, 33, 9, 46), fill=(116, 76, 50))
        d.ellipse((92, 32, 95, 35), fill=(238, 194, 100))
    im.alpha_composite(lay(hull))
    hand(im, who, 31, 30)
    if flying:
        u = fly / .5
        x, y = lerp(104, 50 + (n - 1) % 4 * 10, u), lerp(34, 23, u) - 20 * math.sin(math.pi * u)
        im.alpha_composite(ic, (max(0, min(CW - 14, round(x))), max(0, round(y))))
    a = heave(im, 1.2 + 2.2 * gust + 1.0 * math.sin(t * 2.2), round(math.sin(t * 2.2 + 1)))
    return float_(a, 42, t, 8, 104, 1, 1 - gust if gust else 0)


DRAW = dict(dock_scrub_deck=scrub, dock_coil_rope=rope, dock_top_off_kegs=kegs, dock_load_ship=load, dock_tar_hull=tar,
            crew_ferry=ferry, crew_fishing_boat=net, crew_merchant_ship=hoist)


def state(at):
    cuts, since = int(at / SECS), at % SECS
    f = min(23, int(since / SECS * 24))
    if cuts and since < .3:
        f = 24 if since < .15 else 25
    n = cuts % 5
    if cuts and n == 0 and since < .9:
        n = 5
    return f, n, since if cuts else None, since


def lane(node, who, at):
    f, n, fly, since = state(at)
    a = skiff(node, who, f, n, fly, at) if node.startswith("sail") else DRAW[node](who, f, n, fly, at)
    return a, since


# ---- the ship

SHIPS = {"sail_trade_route": ((150, 92, 56), (242, 234, 214), (204, 74, 64)), "sail_far_isles": ((156, 72, 54), (250, 226, 176), (62, 132, 122)),
         "sail_edge_of_map": ((84, 76, 96), (196, 188, 184), (112, 74, 140)), "sail_firmament": ((66, 82, 128), (222, 234, 250), (238, 200, 110))}
RED = (238, 194, 100)


def ship(node, L, t, f, n, gust, part):
    """Your ship at 2x, L px long (bow right), 72 high: part 0 behind the crew (masts, sails, cargo), 1 before them (the hull)."""
    hull, cloth, mark = SHIPS[node]
    size = (L + 40, 72)
    fill = max(gust, .3 + .65 * f / 23) if f < 24 else 1
    flap = math.sin(t * 8) * (1 - fill) * 2
    ox = 14
    qd = 64  # the quarterdeck's length
    if part == 0:
        im = Image.new("RGBA", size)
        masts = [qd + 34 + k * 74 for k in range(3) if qd + 34 + k * 74 < L - 36]
        im.alpha_composite(lay(lambda d: [(d.line((ox + a, 3, ox + a - 30, 50), fill=(92, 72, 62)), d.line((ox + a, 3, ox + a + 28, 52), fill=(92, 72, 62)),
                                           [d.line((ox + a - 5 - q * 5, 10 + q * 8, ox + a - 2 - q * 3, 10 + q * 8), fill=(130, 104, 82)) for q in range(5)]) for a in masts], size=size))
        for i, a in enumerate(masts):
            x = ox + a
            im.alpha_composite(lay(lambda d: (d.rectangle((x - 1, 1, x + 2, 60), fill=(116, 76, 50)), d.line((x - 1, 1, x - 1, 60), fill=(164, 114, 74))), size=size))
            for y0, y1, w in ((4, 17, 20), (20, 41, 29)):
                b = 2 + 8 * fill + flap
                ym = (y0 + y1) / 2

                def sail(d):
                    d.polygon([(x - w, y0), (x + w, y0), (x + w + b, ym), (x + w + 1, y1), (x - w - 1, y1), (x - w + b, ym)], fill=cloth)
                    for q in range(-w + 9, w, 10):
                        d.line((x + q, y0, x + q + b, ym, x + q, y1), fill=sh(cloth, .88))
                    d.line((x - w, y1 - 1, x + w, y1 - 1), fill=sh(cloth, .78))
                    if y0 > 10:  # your mark
                        cx = x + b
                        d.ellipse((cx - 8, ym - 7, cx + 8, ym + 7), fill=mark)
                        d.polygon([(cx, ym - 6), (cx + 2, ym - 1), (cx + 6, ym), (cx + 2, ym + 1), (cx, ym + 6), (cx - 2, ym + 1), (cx - 6, ym), (cx - 2, ym - 1)], fill=cloth)
                    d.line((x - w - 3, y0, x + w + 3, y0), fill=(110, 72, 46), width=2)
                im.alpha_composite(lay(sail, size=size))
            s = math.sin(t * 7 + i)
            im.alpha_composite(lay(lambda d: d.polygon([(x, 0), (x - 13, 1 + (s > 0)), (x, 4)], fill=(63, 143, 168)), size=size))
        jx = ox + masts[-1]
        im.alpha_composite(lay(lambda d: (d.polygon([(jx + 34, 14), (ox + L + 12, 42), (jx + 38, 46), (jx + 42 + 6 * fill, 30)], fill=sh(cloth, .95)), d.line((jx + 36, 18, ox + L, 42), fill=sh(cloth, .8))), size=size) if L - masts[-1] > 60 else Image.new("RGBA", size))
        ic = icon(BY[node][2], 14)  # the hold filling, on deck
        x = ox + masts[0] + 14
        im.alpha_composite(lay(*[functools.partial(places.crate, x=x + k * 15, y=58, s=13) for k in range(3)], size=size))
        for k in range(n):
            im.alpha_composite(ic, (x - 1 + k % 3 * 15 + k // 3 * 7, 34 - k // 3 * 8))
        # the great stern lantern
        im.alpha_composite(lay(lambda d: (d.line((ox + 2, 46, ox + 2, 34), fill=(120, 96, 60), width=2), d.rectangle((ox - 2, 24, ox + 6, 34), fill=(255, 214, 120)), d.polygon([(ox - 4, 24), (ox + 2, 19), (ox + 8, 24)], fill=RED)), size=size))
        return im

    def body_(d):
        x = ox
        d.line((x + L - 10, 52, x + L + 22, 40), fill=(116, 76, 50), width=3)
        d.polygon([(x - 4, 47), (x + qd, 48), (x + qd + 4, 53), (x + L - 22, 53), (x + L, 47), (x + L - 7, 60), (x + L - 16, 72), (x + 6, 72), (x - 1, 62)], fill=hull)
        d.polygon([(x - 1, 62), (x + L - 8, 61), (x + L - 16, 72), (x + 6, 72)], fill=sh(hull, .78))
        for y in (57, 61, 65):
            d.line((x, y + 1, x + L - 8, y), fill=sh(hull, .66))
        d.line((x - 4, 47, x + qd, 48, x + qd + 4, 53, x + L - 22, 53, x + L, 47), fill=RED, width=2)
        for q in range(qd + 14, L - 26, 17):
            d.rectangle((x + q, 57, x + q + 5, 61), fill=(46, 30, 32))
            d.line((x + q, 56, x + q + 5, 56), fill=RED)
        for q in range(6, qd - 6, 13):  # the cabin's lit windows
            d.rectangle((x + q, 53, x + q + 7, 58), fill=(255, 214, 120))
            d.line((x + q + 3, 53, x + q + 3, 58), fill=sh(hull, .6))
        d.ellipse((x + L - 6, 43, x + L + 3, 51), fill=RED)  # the figurehead
        d.point([(x + L, 46), (x + L + 1, 46)], fill=INK)
    return lay(body_, size=size)


def wheel(t, a, k=3):
    im = Image.new("RGBA", (24, 34))

    def draw(d):
        d.rectangle((10, 14, 13, 33), fill=(116, 76, 50))
        for q in range(8):
            u = a + q * TAU / 8
            d.line((11.5, 12, 11.5 + 11 * math.cos(u), 12 + 11 * math.sin(u)), fill=(220, 172, 108), width=2 if q % 2 else 1)
        d.ellipse((4, 4, 19, 20), outline=(178, 122, 74), width=2)
        d.ellipse((9, 9, 14, 15), fill=RED)
    draw(ImageDraw.Draw(im))
    return outline(im)


def crewman(who, job, f, n, fly, t):
    """One of your sailors at a station, in a lane's canvas."""
    im = cv()
    if job == "brace":  # hauling a line hand over hand
        stand(im, who, 1 if f % 8 > 3 else 0)
        a, b = f % 8 / 8, (f + 4) % 8 / 8
        im.alpha_composite(lay(lambda d: d.line((66, 0, 45, 18, 43, 40), fill=ROPE)))
        hand(im, who, 33, round(17 + 14 * a))
        hand(im, who, 32, round(17 + 14 * b))
    elif job == "swab":
        s = round(5 * math.sin(f / 24 * TAU * 3))
        stand(im, who, 0, dx=s // 3)
        im.alpha_composite(lay(lambda d: d.line((38, 18, 62 + s, 42), fill=WOOD, width=2), lambda d: [d.line((62 + s, 41, 57 + s + k * 3, 46), fill=(236, 230, 214), width=2) for k in range(5)]))
        hand(im, who, 30 + s // 3, 22)
        hand(im, who, 38 + s // 2, 31)
    elif job == "crate":  # stowing cargo
        stand(im, who, 1 if 6 < f < 12 else 0)
        y = keys(f, [(0, 40), (7, 40), (15, 25), (22, 22), (24, 34), (25, 38)])[0]
        im.alpha_composite(lay(lambda d: places.crate(d, 46, y, 13, (208, 152, 92))))
        hand(im, who, 34, y - 3)
        hand(im, who, 44, y - 2)
    else:  # the lookout: glass up, then waving at landfall
        wave = fly is not None and fly < 1.2
        stand(im, who)
        if wave:
            hand(im, who, 29 + round(2 * math.sin(t * 16)), 8)
            hand(im, who, 32, 29)
        else:
            im.alpha_composite(lay(lambda d: (d.line((42, 21, 56, 18), fill=(206, 158, 78), width=3), d.line((54, 18, 62, 17), fill=(238, 200, 120), width=4))))
            hand(im, who, 34, 22)
            hand(im, who, 41, 20)
    return im


def bar(w, node, crew, look, t, OFF=17, plates=True):
    """You at 3x, workers at 2x further back, the place at 3x: WorkScene.PlaceLanes' close-up numbers."""
    nid, name, loot = BY[node]
    H, portrait, Z = 144, w < 700, 3
    im = Image.new("RGBA", (w, H))
    bg = Image.new("RGBA", (960, 72))
    bg.alpha_composite(op("FarmStrip/sky_%s.png" % look))
    if look == "night":
        bg.alpha_composite(op("FarmStrip/stars_0.png"))
    bg.alpha_composite(m.tinted(op("FarmStrip/clouds_light.png"), look))
    moving = nid.startswith(("sail", "crew"))
    bg.alpha_composite(places.scene(nid, look, t / 4 % 1, t * (0 if not moving else 9 if nid.startswith("crew") else 13)))
    vis = w / Z
    x0 = int(480 - vis / 2)
    im.paste(bg.crop((x0, OFF, x0 + int(vis) + 2, OFF + 48)).resize(((int(vis) + 2) * Z, H), 0))
    d = ImageDraw.Draw(im)

    def put(a, l, y):
        a = lit(a, look)
        im.alpha_composite(a.crop((max(0, -l), max(0, -y), max(1, min(a.width, w - l)), max(1, min(a.height, H - y)))), (max(0, l), max(0, y)))

    def plate(cx, y, pw, since):
        px = cx - pw // 2
        d.rectangle((px, y, px + pw - 1, y + 19), fill=(13, 11, 9), outline=(138, 106, 44))
        d.rectangle((px + 1, y + 1, px + 1 + int((pw - 3) * since / SECS), y + 18), fill=(110, 88, 45))
        ic = m.item(loot, 16)
        im.paste(ic, (cx - 8, y + 2), ic)
    if nid in SHIPS:
        L = 292 if not portrait else 164
        f, n, fly, since = state(t)
        gust = max(0, 1 - fly / .9) if fly is not None else 0
        X = (w - L * 2) // 2 - 28 - (10 if not portrait else 0)
        by = round(2 * math.sin(t * 1.9))
        rock = 2 + 2 * math.sin(t * 1.9 + 1) + 5 * gust
        full = Image.new("RGBA", ((L + 40) * 2, 144))
        back = ship(nid, L, t, f, n, gust, 0)
        full.alpha_composite(back.resize((back.width * 2, 144), 0))
        jobs = ["brace", "crate", "swab", "lookout"]
        spots = []
        xs = [168, 292, 410, 498] if not portrait else [132, 176, 220, 262]
        for i in range(crew - 1):
            fi, ni, fl, si = state(t + (i + 1) * 1.63 * SECS)
            job = jobs[i]
            a = crewman(m.WHO[i + 1], job, fi, ni, fl, t + i)
            full.alpha_composite(a.resize((CW * 2, 96), 0).crop((0, 0, min(CW * 2, full.width - xs[i]), 96)), (xs[i], 22))
            spots.append((xs[i] + 28 + 32, si))
        # you at the wheel, 3x, on the quarterdeck
        turn = f / 24 * 1.4 + .15 * math.sin(t * 3)
        me = Image.new("RGBA", (CW, 48))
        me.alpha_composite(body("player", 0, False), (PX, 0))
        me.alpha_composite(wheel(t, turn), (40, 14))
        for q in (3.6, 2.4):
            hand(me, "player", round(51 - PX + 7 * math.cos(q + turn * .3)), round(26 + 8 * math.sin(q + turn * .3)))
        full.alpha_composite(me.resize((CW * 3, 144), 0).crop((36, 30, min(CW * 3, full.width), 144)), (22, 0))
        front = ship(nid, L, t, f, n, gust, 1)
        full.alpha_composite(front.resize((front.width * 2, 144), 0))
        a = heave(full, rock, by, full.width // 2)
        lo = np.asarray(Image.fromarray(a, "RGBA"))
        fl_ = float_big(lo.copy(), 132, t, 28, L * 2 + 14, 1 - gust if gust else 0)
        put(fl_, X, 0)
        for cx, si in spots:
            if plates:
                pw = 72 if not portrait else 40
                yy = 116 + by - int(rock * (cx - full.width / 2) / (full.width / 2))
                plate(X + cx, yy, pw, si)
    else:
        pad = 4 if portrait else 12
        Wd = w - 2 * pad
        scales = [3] + [2] * (crew - 1)
        units = 98
        if portrait and crew > 1:
            units = 70
        spare = Wd - sum(units * s for s in scales)
        fits = crew == 1 or spare >= 0
        gap = spare / (crew + 1) if fits else spare / (crew - 1)
        x = gap if fits else 0
        boat = nid.startswith("sail")
        for i, sc in enumerate(scales):
            X, floor = int(pad + x), 144 - ((0 if i == 0 else 16) if boat else 18 if i == 0 else 26)
            step = Wd if crew == 1 else units * sc + gap - 32 * (sc - 2)
            a, since = lane(nid, m.WHO[i], t + i * 1.63 * SECS)
            put(a.resize((CW * sc, 48 * sc), 0), X - PX * sc + (8 if boat and portrait and i == 0 else 0), floor - 48 * sc)
            if i and plates:
                plate(X + (44 if boat else 32) * sc, floor - (16 if boat else 4), math.floor(min(72, step - 4)), since)
            x += units * sc + gap
    if node == "sail_edge_of_map" and t % 2 < .12:
        im = Image.blend(im, Image.new("RGBA", im.size, (226, 232, 255, 255)), .25)
        d = ImageDraw.Draw(im)
    if not portrait:
        fo, tx = m.font(11), name.upper()
        x1 = w - 54
        x0 = x1 - d.textlength(tx, font=fo) - 34
        d.rectangle((x0, 16, x1, 40), fill=(13, 11, 9), outline=(138, 106, 44))
        gx = x0 + 13
        d.polygon([(gx - 4, 28), (gx, 24), (gx + 4, 28), (gx, 32)], fill=(217, 173, 85))
        d.text((gx + 11, 21), tx, font=fo, fill=(243, 205, 117))
    return m.frame_card(im.convert("RGB"), 1)


def float_big(a, wl, t, x0, x1, burst):
    """float_() on the ship's 2x pixels."""
    s = np.asarray(Image.fromarray(a, "RGBA").resize((a.shape[1] // 2, a.shape[0] // 2), 0)).copy()
    low = float_(s, wl // 2, t, x0 // 2, x1 // 2, 1, burst)
    up = low.resize((a.shape[1], a.shape[0]), 0)
    top = Image.fromarray(a, "RGBA").crop((0, 0, a.shape[1], wl - 6))  # the 3x sprites keep their pixels above the water
    cut = up.copy()
    cut.paste(top, (0, 0))
    if burst:
        cut.alpha_composite(up.crop((x1 - 60, 0, up.width, wl - 6)), (x1 - 60, 0))
    return cut


def today(w, node, t):
    """Today's scene, as WorkScene lays it out."""
    im = Image.new("RGBA", (w, 144))
    b = op("Anim/bg_%s.png" % (node if not node.startswith("dock") else "sailing")).resize((384, 144), 0)
    for x in range(0, w, 384):
        im.paste(b, (x, 0))
    f = state(t)[0]
    k = min(4, f // 5) if f < 24 else f - 19
    if node in SHIPS:
        a = op("Anim/%s_ship4.png" % node).crop((k * 160, 0, k * 160 + 160, 160)).resize((480, 480), 0)
        im.alpha_composite(a.crop((0, 336, 480, 480)), ((w - 480) // 2, 0))
    elif node.startswith("sail"):
        a = op("Anim/player_steer_iron.png").crop((k * 70, 0, k * 70 + 70, 70)).resize((210, 210), 0)
        im.alpha_composite(a.crop((0, 66, 210, 210)), ((w - 210) // 2, 0))
    else:
        x = (w - 210) // 2
        im.alpha_composite(op("Anim/player_sail_iron.png").crop((k * 48, 0, k * 48 + 48, 48)).resize((144, 144), 0), (x, 0))
        im.alpha_composite(op("Anim/%s_idle.png" % node).crop((0, 0, 48, 48)).resize((144, 144), 0), (x + 66, 0))
    return m.frame_card(im.convert("RGB"), 1)


LOOK = dict(zip(BY, ["day", "dawn", "dusk", "day", "day", "day", "dawn", "day", "day", "dawn", "day", "dusk", "day", "night", "dusk", "day"]))

if __name__ == "__main__":
    m.OUT = OUT[:-1]
    T = SECS * 3
    what = sys.argv[1:] or list("123456")
    if "1" in what:
        rows = []
        for n, c in (("dock_load_ship", 1), ("sail_coastal_run", 1), ("sail_trade_route", 5)):
            rows += [("Today: " + BY[n][1], today(1250, n, T + 2)), ("New", bar(1250, n, c, "day", T + 2.2))]
        m.sheet(rows, "1-before-after.png", 1)
    if "2" in what:
        m.sheet([(b[1], bar(1250, n, 1 if n not in SHIPS else 5, LOOK[n], T + SECS * .6 + i * .37)) for i, (n, b) in enumerate(BY.items())], "2-every-voyage.png", 1)
    if "3" in what:
        m.sheet([(BY[n][1], bar(1250, n, k, l, T + SECS * .1 + i * .7)) for i, (n, k, l) in enumerate((
            ("dock_load_ship", 5, "dawn"), ("dock_tar_hull", 3, "night"), ("crew_fishing_boat", 4, "day"), ("crew_merchant_ship", 5, "dusk"),
            ("sail_island_hop", 5, "day"), ("sail_coastal_run", 3, "night"), ("sail_trade_route", 1, "dusk"), ("sail_far_isles", 3, "day")))], "3-crews.png", 1)
    if "4" in what:
        o = Image.new("RGB", (3 * 400 + 12, 3 * 170 + 12), (18, 16, 14))
        for i, (n, k) in enumerate((("dock_scrub_deck", 1), ("dock_top_off_kegs", 1), ("crew_ferry", 1), ("sail_river_trade", 1), ("sail_coastal_run", 3), ("dock_coil_rope", 5),
                                    ("sail_trade_route", 1), ("sail_far_isles", 3), ("sail_edge_of_map", 5))):
            o.paste(bar(374, n, k, ("day", "dusk", "day", "day", "dawn", "day", "day", "night", "day")[i], T + SECS * .55 + i * .3), (12 + i % 3 * 400, 12 + i // 3 * 170))
        o.save(OUT + "4-phone.png")
    if "5" in what:
        ns = [n for n in BY if n not in SHIPS and n not in ("sail_chart_waters", "sail_island_hop", "sail_river_trade")]
        o = Image.new("RGB", (5 * 236 + 12, len(ns) * 124 + 12), (84, 122, 140))
        d = ImageDraw.Draw(o)
        for j, n in enumerate(ns):
            d.text((12, 8 + j * 124), BY[n][1].upper(), font=m.font(11), fill=(250, 230, 180))
            for i, (k, s) in enumerate(((0, .5), (1, 1.6), (2, .2), (4, 3.0), (5, .4))):
                a = lane(n, "player", SECS * k + s)[0].resize((CW * 2, 96), 0)
                o.paste(a, (12 + i * 236, 24 + j * 124), a)
        o.save(OUT + "5-a-job.png")
    if "6" in what:
        ns = ["dock_load_ship", "crew_fishing_boat", "sail_coastal_run", "sail_trade_route", "sail_edge_of_map"]
        frames = []
        for k in range(90):  # 18 s: a whole job of five, at 10 fps and double speed
            rows = [bar(700, n, 1 if n not in SHIPS else 4, "day", SECS * 5 + k * .2) for n in ns]
            o = Image.new("RGB", (rows[0].width, sum(r.height + 6 for r in rows)), (18, 16, 14))
            for i, r in enumerate(rows):
                o.paste(r, (0, i * (r.height + 6)))
            frames.append(o)
        pal = frames[3].quantize(255, dither=0)
        fr = [f.quantize(palette=pal, dither=0) for f in frames]
        fr[0].save(OUT + "6-moving.gif", save_all=True, append_images=fr[1:], duration=100, loop=0)
