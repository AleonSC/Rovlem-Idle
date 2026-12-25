"""Woodcutting in the strip over the list (WorkScene.cs strip mode; mockups/wood-strip): the farm strips' look, each tree in
its own forest at 2x, and a tree to fell, whole under the bar's top edge, in the game's own time of day.

- fx(): each forest per look, "farmstrip_<tree>_living_<look>" (BackdropFx, cross-faded by LivingLooks): a still, a slow
  loop of only what a gust and the light through the crowns change, small loops where the place moves (deer, a banner,
  water, runes) and tiles of drifting motes or falling leaves. The sky behind is FarmStripSky.cs.
- clips(): the tree being cut, in a TALL px frame with its trunk TRUNK px in (WorkScene.TallTrunk: keep the two in step):
  "tall" (0-4 cuts in it), "shake0".."shake4", "fell", "stump", "grow", and "burst", the chips and leaves (48 px).
A new tree needs a row in TREES and a place in place() (CONTENT_RULES.md).
Only + - * / sqrt floor on numpy arrays, python's math for the rest, so the art check matches on any CPU."""
import math
import random
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw

from . import farm_strip as fs
from .chore_poses import INK, outline, shade

W, H, TAU = fs.W, fs.H, math.tau
CX = W // 2
SLOW, FAST, FPS = 8, 24, 6  # frames of the gust (2 fps) and of the place (6 fps): both 4 s, LivingLooks' clock


def hx(s):
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def T(leaf, bark, grass, shape, **k):
    d = dict(leaf=[hx(x) for x in leaf.split()], bark=[hx(x) for x in bark.split()], grass=hx(grass), shape=shape, mist=0, fall=None,
             fly=None, flower="f0e6c8 e8c04c", soil=(1, 1, 1), wood=(236, 200, 140))
    d.update(k)
    return d


OAKB, YEWB = "4a3022 6e4a30 946844", "4a2a20 74402e 9a5a3c"
TREES = {
    "tree_normal": T("2c5c34 42803c 64a448 96c862", OAKB, "62963a", "round"),
    "tree_birch": T("4c7c30 6ca23c 94c450 c4e078", "a8a498 dcd8cc f6f4ea", "78a640", "birch", flower="7c7ce0 a49cf0"),
    "tree_oak": T("28502c 3c7030 5a903a 88b450", OAKB, "5c8a38", "oak", flower="c89048 e0b060"),
    "tree_royal_oak": T("345a24 54802c 80a438 d8c454", OAKB, "749a38", "oak", fly=(255, 224, 128), flower="f0c850 fff0b0"),
    "tree_willow": T("4c6430 6c8838 92aa48 bccc68", "50402c 746040 98805a", "648c48", "willow", mist=.35, flower="a8c8e8 e8e0f0"),
    "tree_silverbark": T("5078a0 7ca4c8 a8cce4 e0f2fc", "8088a0 b8c4d8 e8f0fa", "6c98a4", "birch", mist=.25,
                                                            fly=(216, 236, 255), flower="d8ecff ffffff", soil=(.72, .86, 1.08), wood=(214, 228, 244)),
    "tree_maple": T("8c3420 c05028 e47c34 f8b050", OAKB, "a08c3c", "maple", fall=[(224, 105, 46), (240, 170, 64), (192, 64, 42)], flower="e05a2a f0a040"),
    "tree_yew": T("1c4030 2c5c40 407c50 689e68", YEWB, "4c7848", "conifer", mist=.35, flower="d04848 b83a3a"),
    "tree_old_growth_yew": T("183828 285440 3c7450 68a074", YEWB, "406c48", "conifer", mist=.45, fly=(168, 232, 192), flower="8ce0b0 c8f8d8"),
    "tree_ironwood": T("34485c 4c667c 70909f a8c4d0", "343840 565e6a 808a98", "66806c", "iron", flower="d8dce4 a8aeb8", soil=(.72, .78, .86), wood=(196, 206, 216)),
    "tree_elderwood": T("50307c 7448a8 9c70cc d0a8f0", "30243c 50405c 786080", "5c5488", "elder", mist=.3, fly=(228, 200, 255),
                                                           flower="e0c8ff c890f0", soil=(.72, .62, 1.0), wood=(226, 200, 240)),
    "tree_hickory": T("8c5c1c c08a28 e8b83c fce078", OAKB, "8ca040", "hickory", fall=[(240, 192, 64), (216, 144, 40), (255, 224, 120)], flower="fff4d8 f08848"),
    "tree_mahogany": T("1c5030 2c7038 50983c 94cc54", "581e18 8c3828 c06040", "4c8c3c", "mahogany", mist=.2, flower="ff6c88 ffb840", wood=(226, 134, 104)),
    "tree_ebony": T("2c3418 465024 6c7434 a09848", "1c1822 342c38 5c5060", "b08c40", "ebony", flower="ffe0a0 e8a050", soil=(1.12, .86, .70), wood=(222, 204, 172)),
    "tree_driftwood_cove": T("7a6448 a08866 ccb890 f0e4c8", "76685a a8987e d8ccb0", "dec48c", "drift", flower="fff4e4 f4b0a0", soil=(1.42, 1.72, 1.8),
                             wood=(240, 206, 150)),
}

KINDS = dict(TREES)  # what tree(), floor() and _leaves() draw: these, Foraging's woods (forage_strip.py) and Hunter's places (hunt_strip.py)
MORE = {}  # another skill's places in this kit (hunt_strip.py): id -> (place(d, t, r), behind(far): what stands behind the far woods, or None)

# ---------------------------------------------------------------- a tree at any size

CLUMPS = {
    "round": [(-.17, .56, .13), (.17, .56, .13), (0, .56, .15), (-.13, .72, .15), (.14, .71, .15), (0, .84, .14)],
    "oak": [(-.30, .55, .12), (.30, .55, .12), (-.14, .54, .14), (.13, .54, .14), (-.24, .70, .15), (.24, .69, .15), (0, .70, .16), (-.10, .84, .14), (.12, .84, .13)],
    "birch": [(.10, .46, .075), (-.10, .54, .09), (.11, .62, .10), (-.09, .70, .11), (.07, .78, .11), (-.02, .88, .10)],
    "maple": [(-.27, .56, .11), (.27, .56, .11), (0, .54, .14), (-.20, .70, .14), (.20, .70, .14), (0, .74, .16), (0, .88, .11)],
    "willow": [(-.24, .66, .13), (.24, .66, .13), (0, .66, .16), (-.12, .81, .15), (.13, .81, .15)],
    "hickory": [(-.15, .52, .10), (.16, .55, .10), (0, .56, .13), (-.14, .69, .12), (.14, .72, .12), (0, .74, .14), (-.03, .88, .11)],
    "mahogany": [(-.28, .68, .10), (.29, .71, .10), (0, .69, .12), (-.17, .80, .12), (.17, .82, .12), (0, .88, .11)],
    "ebony": [(-.33, .66, .11), (.34, .70, .11), (-.14, .72, .10), (.14, .75, .10), (-.18, .84, .12), (.18, .87, .11), (0, .90, .12)],
    "elder": [(-.34, .70, .10), (.36, .74, .10), (-.18, .78, .12), (.18, .81, .12), (0, .86, .13), (0, .70, .10)],
}


@lru_cache(None)
def tree(tid, h, seed, tw, wide=1):
    """(image, the trunk's middle x): the whole tree, h px tall, its trunk tw px wide at the base; wide: a conifer's or
    ironwood's boughs this much wider (and the trunk ends lower, hidden in them)."""
    t = KINDS[tid]
    r, shape, half = random.Random(seed * 31 + h), t["shape"], int(h * .5) + 3
    a = np.zeros((h + 2, half * 2 + 1, 4), np.uint8)
    base = h + 1

    def put(x, y, c):
        if 0 <= int(y) < a.shape[0] and 0 <= int(x) < a.shape[1]:
            a[int(y), int(x)] = tuple(c) + (255,)

    def limb(x0, y0, x1, y1, w0, w1):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n + 1):
            k = i / n
            x, y, w = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, max(1, w0 + (w1 - w0) * k)
            for j in range(int(round(w))):
                q = (j + .5) / w
                put(round(x - w / 2) + j, y, t["bark"][2 if q < .3 and w > 2 else 1 if q < .68 else 0])

    top = {"conifer": .8, "iron": .85, "birch": .86, "elder": .55, "drift": .93}.get(shape, .62) if wide == 1 else .55
    if shape == "elder":
        limb(half, base, half - tw * .5, base - h * .3, tw, tw * .8)
        limb(half - tw * .5, base - h * .3, half + 1, base - h * .56, tw * .8, tw * .6)
        for x, y in ((-.3, .72), (.32, .75), (0, .8)):
            limb(half + 1, base - h * .54, half + x * h, base - h * y, tw * .5, 1)
    else:
        limb(half, base, half, base - h * top, tw, max(1, tw * (.75 if shape == "conifer" else .6)))
        if shape in ("oak", "maple", "round", "willow", "hickory", "mahogany", "ebony") and tw > 3:
            up = .12 if shape in ("mahogany", "ebony") else 0  # these two keep their crowns high
            for x in (-.22, .2):
                limb(half, base - h * (.36 + up), half + x * h, base - h * (.56 + up), tw * .4, 1)
    if tw > 3:  # root flare, bark marks
        for j, (dx, c) in enumerate(((-1, 1), (-2, 1), (tw, 0), (tw + 1, 0))):
            x = round(half - tw / 2) + dx
            put(x, base, t["bark"][c])
            if j in (0, 2):
                put(x, base - 1, t["bark"][c])
        for i in range(int(h * .5 / 3)):
            y, x = base - 2 - r.random() * h * .55, half - tw / 2 + r.random() * (tw - 2)
            for j in range(3 if shape == "birch" else 1):
                put(x + j, y, (60, 56, 58) if shape == "birch" else t["bark"][0])
                if shape != "birch":
                    put(x, y - 1, t["bark"][0])

    leaf, r2 = t["leaf"], random.Random(seed + h)

    noise = [[r2.uniform(-.13, .13) for _ in range(a.shape[1])] for _ in range(a.shape[0])]

    def blob(cx, cy, rad, ky=.86):
        """A lump of leaves lit from the upper left, its rim uneven."""
        p, q = r.random() * 6, r.random() * 6
        for y in range(max(0, int(cy - rad * 1.2)), min(a.shape[0], int(cy + rad * 1.2) + 2)):
            for x in range(max(0, int(cx - rad * 1.2)), min(a.shape[1], int(cx + rad * 1.2) + 2)):
                nx, ny = (x - cx) / rad, (y - cy) / (rad * ky)
                ang, dd = math.atan2(ny, nx), math.sqrt(nx * nx + ny * ny)
                if dd < 1 + .10 * math.sin(ang * 5 + p) + .06 * math.sin(ang * 9 + q):
                    v = .56 - .34 * nx - .52 * ny - .18 * dd * dd + noise[y][x]
                    put(x, y, leaf[max(0, min(3, int(v * 4)))])

    if shape == "conifer":
        n = max(4, h // 9)
        for i in range(n):  # boughs, from the lowest up
            k = i / (n - 1)
            y0, w, th = base - h * (.27 + .60 * k), h * (.29 - .235 * k) * wide, h * (.20 - .06 * k)
            for y in range(int(y0 - th), int(y0) + 1):
                u = (y - (y0 - th)) / th
                ww = w * max(0, u) ** .8 + r.uniform(-.6, .6)
                for x in range(int(half - ww), int(half + ww) + 1):
                    q = (x - half) / max(ww, 1)
                    v = .74 - .32 * q - .55 * u + r.uniform(-.14, .14)
                    if u > .86 and (x + i) % 3 == 0:
                        continue
                    put(x, y, leaf[max(0, min(3, int(v * 4)))])
        limb(half, base - h * .93, half, base - h, 1, 1)
        put(half, base - h, leaf[2])
    elif shape == "iron":
        n = max(5, h // 7)
        for i in range(n):  # flat plates up a column
            k = i / (n - 1)
            y, w = base - h * (.26 + .66 * k), h * (.20 - .12 * k) * (1 if i % 2 else .82) * wide
            th = max(2, h * .085)
            for yy_ in range(int(y - th), int(y) + 1):
                u = (yy_ - (y - th)) / th
                for x in range(int(half - w * (.8 + .2 * u)), int(half + w * (.8 + .2 * u)) + 1):
                    v = .95 - .85 * u - .25 * (x - half) / w + r.uniform(-.06, .06)
                    put(x, yy_, leaf[max(0, min(3, int(v * 4)))])
        limb(half, base - h * .9, half, base - h, 1, 1)
    elif shape == "drift":  # stripped by the sea: a broken top, bare boughs, the grain showing
        for x, y, x1, y1, w in ((0, .46, -.30, .72, .5), (0, .60, .30, .84, .45), (-.19, .625, -.34, .60, .22), (.20, .76, .19, 1.0, .25), (0, .84, -.15, .99, .34)):
            limb(half + x * h, base - h * y, half + x1 * h, base - h * y1, tw * w, 1)
        put(half - 1, base - h * .95, t["bark"][2])
        put(half + 1, base - h * .97, t["bark"][1])
        for i in range(int(h * .8)):  # long pale streaks
            if (i // 5) % 3:
                put(half - tw * .2 + round(math.sin(i * .2)), base - 3 - i, t["bark"][2])
            if (i // 4) % 4 == 1:
                put(half + tw * .18, base - 3 - i, t["bark"][0])
    else:
        for x, y, q in CLUMPS[shape]:
            blob(half + x * h + r.uniform(-.02, .02) * h, base - y * h, max(1.5, q * h), {"elder": .72, "mahogany": .66, "ebony": .42}.get(shape, .86))
        if shape == "willow":
            for x in range(int(-.36 * h), int(.36 * h) + 1):
                e = (1 - (x / (.40 * h)) ** 2) ** .5
                y1 = base - h * (.66 + .02 * e)
                L = h * r.uniform(.20, .40) * (.65 + .35 * abs(x) / (.36 * h))
                c = leaf[r.choice((0, 1, 1, 2, 2, 3))]
                for y in range(int(y1 - h * .06), int(y1 + L)):
                    if (x % 4 or y < y1 + L * .4):
                        put(half + x, y, c if (y + x) % 5 else shade(c, .85))
        if tid == "tree_royal_oak":
            for _ in range(h // 3):
                x, y = r.randint(0, half * 2), r.randint(0, int(h * .6))
                if a[y, x, 3]:
                    put(x, y, (255, 232, 130))
    return Image.fromarray(a, "RGBA"), half


# ---------------------------------------------------------------- each tree's place

def cabin(d, x, b=50):
    d.rectangle((x, b - 17, x + 34, b), fill=(134, 92, 58))
    for y in range(b - 17, b, 3):
        d.line((x, y, x + 34, y), fill=(98, 66, 44))
    d.polygon([(x - 5, b - 16), (x + 7, b - 29), (x + 28, b - 29), (x + 39, b - 16)], fill=(96, 74, 62))
    for i in range(4):
        d.line((x + 5 - i * 3, b - 27 + i * 3, x + 30 + i * 3, b - 27 + i * 3), fill=(124, 98, 78))
    d.rectangle((x + 24, b - 34, x + 28, b - 26), fill=(130, 122, 118))
    d.rectangle((x + 6, b - 11, x + 13, b), fill=(74, 48, 36))
    d.rectangle((x + 20, b - 12, x + 27, b - 6), fill=(255, 214, 120))
    d.line((x + 23, b - 12, x + 23, b - 6), fill=(98, 66, 44))


def logs(d, x, b, c=(150, 104, 66), wood=(226, 186, 126), n=4):
    for row in range(n):
        for i in range(n - row):
            X, Y = x + i * 5 + row * 2.5, b - row * 4
            d.ellipse((X, Y - 4, X + 4, Y), fill=wood, outline=shade(c, .7))


def rock(d, x, b, w, h, c, r):
    p = [(x, b), (x + w * .1, b - h * .6), (x + w * .35, b - h), (x + w * .7, b - h * .85), (x + w * .95, b - h * .4), (x + w, b)]
    d.polygon(p, fill=c)
    d.polygon([p[2], p[3], (x + w * .5, b - h * .45), (x + w * .2, b - h * .5)], fill=shade(c, 1.28))
    d.polygon([p[3], p[4], p[5], (x + w * .6, b)], fill=shade(c, .74))


def pond(d, x0, x1, t, c1=(76, 142, 170), c2=(130, 190, 206), pads=True):
    for y in range(43, 53):
        k = math.sqrt(max(0, 1 - ((y - 48) / 5.4) ** 2))
        mm, h = (x0 + x1) / 2, (x1 - x0) / 2 * k
        d.line((mm - h - 2, y, mm + h + 2, y), fill=(62, 86, 56))
        d.line((mm - h, y, mm + h, y), fill=c1 if y > 46 else c2)
    r = random.Random(x0)
    for _ in range(9):
        x, y, ph = r.randint(x0 + 14, x1 - 24), r.randint(45, 50), r.random()
        b = math.sin(((t + ph) % 1) * math.pi)
        if b > .35:
            d.line((x, y, x + int(b * 6), y), fill=(222, 242, 246))
    for _ in range(5 if pads else 0):
        x, y = r.randint(x0 + 16, x1 - 24), r.randint(46, 50)
        d.ellipse((x, y, x + 5, y + 1), fill=(98, 156, 74))
        d.point((x + 2, y - 1), fill=(248, 190, 214))


def palm(d, x, b, h, t, lean=6, k=1.0):
    """A palm on the shore, its foot at y b, its crown stirring."""
    top = b - h
    for i in range(h + 1):
        u = i / h
        X = x + lean * u * u
        c = shade((150, 112, 74), k * (.8 if i % 4 == 0 else 1.05))
        w = 3 if u < .25 else 2
        d.line((X, b - i, X + w - 1, b - i), fill=c)
        d.point((X + w - 1, b - i), fill=shade((98, 70, 50), k))
    X, s = x + lean, math.sin(TAU * t + x * .02)
    for j, (dx, up, dn, c) in enumerate(((-15, 2, 10, (44, 98, 62)), (15, 2, 10, (38, 84, 56)), (-17, 6, 3, (74, 138, 66)), (17, 6, 3, (58, 116, 60)),
                                         (-10, 9, -3, (108, 170, 76)), (10, 9, -3, (84, 146, 66)))):
        n = abs(dx)
        for i in range(n + 1):  # a frond: up out of the crown, then drooping, leaflets hanging under it
            u = i / n
            px, py = X + (dx * u), top - up * math.sin(u * 2.2) + dn * u * u + round(s * u * 1.2)
            d.point((px, py), fill=shade(c, k * 1.2))
            d.line((px, py + 1, px, py + 1 + (3 if i % 2 else 1) * math.sin(min(1, u * 1.6) * 2.4)), fill=shade(c, k * (.95 if i % 2 else .8)))
    for q in (-1, 2):
        d.rectangle((X + q, top + 1, X + q + 1, top + 2), fill=shade((112, 74, 48), k))


def drift(d, x, b, w, c, cut, bow=0):
    """A log on the sand, its sawn end to the left."""
    for i in range(w + 1):
        y = b - 5 + round(bow * math.sin(i / w * math.pi))
        d.line((x + i, y, x + i, y + 5), fill=shade(c, .72))
        d.line((x + i, y, x + i, y + 2), fill=shade(c, 1.0 if (i * 7) % 11 else .84))
        d.point((x + i, y), fill=shade(c, 1.28))
    d.line((x + w * .6, b - 5 + bow, x + w * .6 + 4, b - 9 + bow), fill=shade(c, .9))
    d.ellipse((x - 2, b - 5, x + 2, b), fill=cut)
    d.point((x, b - 3), fill=shade(cut, .66))


DRIFT = (((146, 98, 58), (232, 192, 130)), ((222, 214, 196), (246, 234, 206)), ((132, 62, 44), (232, 154, 104)), ((128, 122, 78), (220, 210, 150)))


def cove(d, t):
    """The sea to the horizon, a wreck's ribs, palms, and logs of every kind the tide brought."""
    a, b, c = (150, 206, 214), (44, 142, 168), (28, 108, 146)
    for y in range(31, 52):
        k = (y - 31) / 16
        d.line((0, y, W, y), fill=tuple(int(p + (q - p) * min(1, k * 2)) if k < .5 else int(q + (z - q) * min(1, k * 2 - 1)) for p, q, z in zip(a, b, c)))
    for x in spread(CX - 250, CX + 170):  # islands far out
        for i in range(70):
            hh = 7 * math.sin(i / 70 * math.pi) * (.7 + .3 * math.sin(i * .23))
            d.line((x + i, 31 - hh, x + i, 31), fill=(122, 164, 168) if i < 40 else (106, 150, 160))
    r = random.Random(9)
    for _ in range(110):  # light on the swell
        x, y, ph = r.randrange(W), r.randint(32, 44), r.random()
        q = math.sin(((t + ph) % 1) * math.pi)
        if q > .4:
            d.line((x, y, x + int(q * (2 + (y - 31) * .35)), y), fill=(206, 240, 240))
    run = 2.2 * math.sin(TAU * t)
    for x in range(W):  # the last wave, up the sand and back
        y = 47 + run + 1.4 * math.sin(x / 23) + .8 * math.sin(x / 9 + 1)
        d.line((x, y, x, 53), fill=(196, 168, 118))
        d.line((x, y - 1 - (x * 7 % 5 == 0), x, y), fill=(246, 252, 250))
        if (x * 13) % 7 == 0:
            d.point((x, y - 4), fill=(170, 222, 224))
    for x in spread(CX + 60, CX - 260):  # what is left of a ship
        for i in range(7):
            hh = 12 + 9 * math.sin((i + 1) / 8 * math.pi)
            X = x + i * 9
            for j in range(int(hh)):
                q = X + 5 * (j / hh) ** 2
                d.line((q, 51 - j, q + 1, 51 - j), fill=(112, 82, 60) if j % 5 else (150, 114, 82))
                d.point((q + 2, 51 - j), fill=(66, 46, 40))
        d.line((x - 4, 50, x + 64, 47), fill=(112, 82, 60))
        d.line((x - 4, 51, x + 64, 48), fill=(70, 50, 42))
    for x, hh, lean in ((CX - 312, 38, 8), (CX - 176, 41, -9), (CX - 158, 33, 6), (CX + 34, 36, 8), (CX + 152, 41, -8), (CX + 288, 37, 9), (CX - 452, 40, 8), (CX + 440, 36, -8)):
        palm(d, x, 51, hh, t, lean)
    for i, x in enumerate(spread(CX - 222, CX - 128, CX - 26, CX + 100, CX + 176, CX + 250)):
        for z in (range(2) if i % 2 else (0,)):
            drift(d, x + z * 9, 53 - z * 5, 32 - z * 10 - i % 3 * 3, *DRIFT[(i * 3 + z) % 4], bow=1)
    for i, x in enumerate(spread(CX - 70, CX + 214)):  # a crab going sideways
        X = x + round(10 * math.sin(TAU * t + i))
        d.rectangle((X, 50, X + 5, 52), fill=(226, 92, 58))
        d.line((X + 1, 49, X + 4, 49), fill=(250, 140, 96))
        for q in (-1, 6):
            d.point((X + q, 49 if (t * 6 + q) % 1 < .5 else 48), fill=(226, 92, 58))
            d.point((X + q, 53), fill=(150, 54, 44))


def butt(d, x, b, r, arrows=()):
    """A straw target on its easel, today's arrows in it (their feathers to the left, each quivering by its last number)."""
    for q in (-1, 1):
        d.line((x + q * r * .4, b - r, x + q * r * .9, b), fill=(120, 80, 48), width=2)
    y = b - r - 3
    for k, c in ((1, (214, 170, 84)), (.82, (250, 244, 228)), (.62, (78, 122, 186)), (.42, (214, 72, 54)), (.2, (255, 214, 76))):
        d.ellipse((x - r * k, y - r * k, x + r * k, y + r * k), fill=c)
    d.arc((x - r, y - r, x + r, y + r), 170, 290, fill=(244, 212, 132))
    for a, e, w in arrows:
        d.line((x + a - 7, y + e - 2 + w, x + a, y + e), fill=(112, 74, 44))
        d.line((x + a - 8, y + e - 4 + w, x + a - 5, y + e - 2 + w), fill=(248, 244, 234))
        d.line((x + a - 8, y + e - 1 + w, x + a - 5, y + e - 2 + w), fill=(214, 72, 54))


def green(d, t):
    """Hickory: the archers' green, a striped tent behind the targets, an arrow coming in."""
    for x in spread(CX - 184, CX + 200):
        for i in range(-20, 21):
            red = (i + 20) // 5 % 2
            c = (190, 62, 54) if red else (244, 232, 208)
            d.line((x + i, 34, x + i, 51), fill=c if i < 9 else shade(c, .8))
            d.line((x + i * .08, 17, x + i * 1.15, 34), fill=shade(c, 1.06) if i < 7 else shade(c, .86))
        d.polygon([(x - 4, 51), (x - 1, 37), (x + 3, 37), (x + 6, 51)], fill=(66, 46, 48))
        d.line((x, 9, x, 17), fill=(110, 74, 46))
        for i in range(9):
            q = round(math.sin(TAU * t * 2 - i * .6) * i / 8)
            d.line((x + 1 + i, 9 + q, x + 1 + i, 9 + q + 4 - i // 3), fill=(255, 208, 76))
    for x in spread(CX + 92, CX - 100):
        u = (t - .15) / .16  # it flies, sticks, and is pulled before the next
        hit = [(4, 5, round(2 * math.sin(u * 9) / max(1, u)))] if 1 <= u and t < .95 else []
        butt(d, x, 52, 13, [(-3, -4, 0), (5, -1, 0)] + hit)
        if 0 < u < 1:
            X, Y = x - 74 + 70 * u, 34 - 7 * math.sin(u * math.pi) + 7 * u
            d.line((X - 8, Y - 1 - u, X, Y), fill=(112, 74, 44))
            d.line((X - 9, Y - 3 - u, X - 7, Y - u), fill=(248, 244, 234))
    for x in spread(CX + 64, CX - 128):
        butt(d, x, 49, 8, [(1, 1, 0)])


def ruin(d, t):
    """Mahogany: an old stepped temple with a river let out through its door."""
    for x in spread(CX - 226, CX + 148):
        c = (166, 158, 128)
        for i in range(3):
            w, y = 44 - i * 10, 50 - i * 9
            d.rectangle((x - w, y - 9, x + w, y), fill=c)
            d.line((x - w, y - 9, x + w, y - 9), fill=shade(c, 1.28))
            d.rectangle((x + w * .55, y - 8, x + w, y), fill=shade(c, .8))
            for q in range(-w + i % 2 * 4, w, 8):
                d.line((x + q, y - 8, x + q, y - 1), fill=shade(c, .84))
            for j, q in enumerate(range(-w + 2, w, 5)):  # creepers
                if abs(q) > 7 and (j * 7 + i * 3) % 5 < 3:
                    d.line((x + q, y - 9, x + q, y - 6 + (j * 5) % 5), fill=[(70, 128, 62), (108, 164, 72)][j % 2])
        d.rectangle((x - 13, 10, x + 13, 23), fill=c)
        d.rectangle((x + 8, 11, x + 13, 23), fill=shade(c, .8))
        d.rectangle((x - 16, 8, x + 16, 10), fill=shade(c, 1.2))
        for q in range(-14, 15, 7):
            d.rectangle((x + q - 1, 5, x + q + 1, 8), fill=shade(c, 1.1))
        d.rectangle((x - 6, 13, x + 6, 23), fill=(44, 56, 50))
        for y in range(22, 52):  # the water, over every step
            w = 5 + (y - 22) // 8
            for q in range(-w, w + 1):
                v = math.sin(q * 1.9) + math.sin((y * 6 / 30 - t * 4 + q * .17) * TAU)
                d.point((x + q, y), fill=(240, 254, 250) if (50 - y) % 9 == 0 or v > 1 else (150, 226, 222) if v > -.2 else (96, 188, 194))
        for i in range(10):
            u = (t * 3 + i * .31) % 1
            d.point((x + (i * 7 % 23) - 11, 51 - 6 * math.sin(u * math.pi)), fill=(240, 254, 250))


def elephant(d, x, b, k, t, e=1, drink=True):
    """An elephant k times 24 px long, facing e, its trunk down to drink and its ears going."""
    c = (134, 116, 116)
    X, Y = lambda v: x + e * v * k, lambda v: b - v * k
    box = lambda a, y0, q, y1, col: d.ellipse((min(X(a), X(q)), Y(y0), max(X(a), X(q)), Y(y1)), fill=col)
    for q, s in ((-6, .66), (4, .66), (-9, .9), (6.5, .9)):
        d.rectangle((min(X(q), X(q + 3.6)), Y(9), max(X(q), X(q + 3.6)), b), fill=shade(c, s))
    box(-11, 22, 9, 7, c)
    box(-9, 21.6, 6, 14, shade(c, 1.14))
    nod = .8 * math.sin(TAU * t) if drink else 0
    box(6, 23 - nod, 15, 12 - nod, shade(c, 1.08))
    sw = .9 * math.sin(TAU * t * 2)
    d.line((X(14), Y(16 - nod), X(16.4), Y(9), X(15.4 + sw), Y(1.4 if drink else 5)), fill=shade(c, 1.02), width=max(2, round(2.6 * k)))
    d.line((X(13.6), Y(13 - nod), X(18), Y(11 - nod)), fill=(250, 240, 218))
    f = 1.2 * (.5 + .5 * math.sin(TAU * t * 2 + 1))
    d.polygon([(X(9), Y(22 - nod)), (X(4.4 - f), Y(20.6 - nod)), (X(3.6 - f), Y(14 - nod)), (X(8), Y(11.4 - nod))], fill=shade(c, .78))
    d.point((X(12), Y(18 - nod)), fill=(36, 26, 32))
    d.line((X(-11), Y(16), X(-12.4), Y(9)), fill=shade(c, .7))


def waterhole(d, t):
    """Ebony: where the elephants come down to drink."""
    for x in spread(CX - 250, CX + 82):
        pond(d, x, x + 130, t, (96, 132, 150), (168, 188, 178), False)
        for q in (3, 9, 118, 124, 129):
            d.line((x + q, 51, x + q + (1 if math.sin(t * TAU + q) > 0 else 0), 40 + q % 5), fill=(150, 128, 66))
        elephant(d, x + 10, 47, 1.05, t, 1)
        elephant(d, x + 118, 48, 1.15, t + .4, -1)
        elephant(d, x + 88, 46, .6, t + .2, -1, False)


def spread(*xs):
    return [x + s for s in (-600, 0, 600) for x in xs if -80 < x + s < W + 10]


def place(tid, d, t, r):
    """The tree's own place, on the forest floor behind the workers."""
    if tid in MORE:
        MORE[tid][0](d, t, r)
    elif tid == "tree_normal":
        for x in spread(CX + 96):
            cabin(d, x)
            for i in range(4):  # its chimney smoking
                u = (t + i / 4) % 1
                X, Y, q = x + 26 + u * 8 + math.sin(u * 7), 14 - u * 12, 1 + u * 2
                d.ellipse((X - q, Y - q, X + q, Y + q), fill=shade((214, 212, 216), 1 - u * .15))
        for x in spread(CX - 200, CX + 142, CX + 288):
            logs(d, x, 52)
    elif tid == "tree_birch":
        for i, x in enumerate(spread(CX - 40, CX + 200, CX + 226)):  # deer
            g = (t + i * .37) % 1 < .55
            c = (178, 122, 76)
            d.rectangle((x, 40, x + 12, 44), fill=c)
            d.line((x, 44, x + 12, 44), fill=(222, 190, 150))
            for q in (1, 3, 9, 11):
                d.line((x + q, 45, x + q, 50), fill=shade(c, .7))
            hy = 46 if g else 34
            d.line((x + 12, 41, x + 15, hy + 1), fill=c, width=2)
            d.rectangle((x + 14, hy, x + 18, hy + 2), fill=c)
            d.point((x + 16, hy), fill=(30, 20, 18))
            if i % 2 == 0:
                for q in (0, 2):
                    d.line((x + 14 + q, hy - 1, x + 13 + q * 2, hy - 5), fill=(226, 204, 166))
            d.point((x - 1, 41), fill=(250, 246, 236))
    elif tid == "tree_oak":
        for i, x in enumerate(spread(CX - 60, CX + 60, CX + 96, CX + 236)):  # pigs after the acorns
            s = 1 if (t * 3 + i * .3) % 1 < .5 else 0
            c = [(226, 156, 146), (112, 82, 74)][i % 2]
            d.ellipse((x, 42, x + 13, 49), fill=c)
            d.line((x + 2, 43, x + 9, 43), fill=shade(c, 1.12))
            d.rectangle((x + 11, 44 + s, x + 15, 47 + s), fill=c)
            d.point((x + 15, 46 + s), fill=shade(c, .6))
            d.rectangle((x + 10, 42 + s, x + 11, 43 + s), fill=shade(c, .75))
            for q in (3, 9):
                d.line((x + q, 49, x + q, 51), fill=shade(c, .65))
        for x in spread(CX - 220, CX + 150):  # a mossy fallen trunk
            d.rectangle((x, 45, x + 40, 51), fill=(104, 72, 50))
            d.rectangle((x, 45, x + 38, 46), fill=(108, 152, 66))
            d.ellipse((x + 37, 45, x + 42, 51), fill=(214, 174, 118))
            for q in (8, 13, 24):
                d.line((x + q, 44, x + q, 43), fill=(232, 220, 200))
                d.line((x + q - 1, 42, x + q + 1, 42), fill=(206, 84, 58))
    elif tid == "tree_royal_oak":
        for x in spread(CX + 180, CX - 170):  # the kings' standing arch, banners up
            c = (190, 180, 160)
            for q in (0, 30):
                d.rectangle((x + q, 22, x + q + 6, 50), fill=c)
                d.line((x + q + 6, 22, x + q + 6, 50), fill=shade(c, .72))
                for y in range(26, 50, 5):
                    d.line((x + q, y, x + q + 5, y), fill=shade(c, .84))
                d.rectangle((x + q - 1, 20, x + q + 7, 22), fill=shade(c, 1.15))
            d.rectangle((x - 2, 15, x + 38, 20), fill=c)
            d.line((x - 2, 15, x + 38, 15), fill=shade(c, 1.2))
            for j in range(12):  # the banner in the wind
                sw = round(math.sin(t * TAU - j * .5) * j / 12)
                d.line((x + 13 + sw, 21 + j, x + 23 + sw, 21 + j), fill=(150, 44, 52) if j not in (4, 5, 6) else (222, 178, 84))
    elif tid == "tree_willow":
        for x in spread(CX - 280, CX + 40):
            pond(d, x, x + 180, t)
            for i in range(9):
                q = x + 4 + (i * 7) % 26 if i % 2 else x + 176 - (i * 5) % 26
                hh = 8 + i * 5 % 7
                d.line((q, 51, q + (1 if math.sin(t * TAU + i) > .2 else 0), 51 - hh), fill=(104, 142, 70))
                if i % 3 == 0:
                    d.rectangle((q, 49 - hh, q + 1, 52 - hh), fill=(124, 82, 50))
            q = x + 74 + round(5 * math.sin(t * TAU))
            d.rectangle((q, 45, q + 6, 47), fill=(240, 236, 224))
            d.rectangle((q + 5, 42, q + 6, 45), fill=(240, 236, 224))
            d.point((q + 7, 42), fill=(232, 150, 60))
    elif tid == "tree_silverbark":
        for x in spread(CX - 270, CX + 60):
            pond(d, x, x + 130, t, (120, 160, 204), (180, 212, 240), False)
        for x in spread(CX - 60, CX + 220):  # moon stones
            for q, hh in ((0, 20), (12, 26), (26, 17)):
                d.polygon([(x + q, 50), (x + q + 1, 50 - hh), (x + q + 5, 48 - hh), (x + q + 8, 50)], fill=(124, 138, 164))
                d.line((x + q + 1, 50, x + q + 1, 51 - hh), fill=(176, 192, 216))
                if math.sin(t * TAU + q) > -.4:
                    d.rectangle((x + q + 3, 46 - hh // 2, x + q + 4, 49 - hh // 2), fill=(214, 244, 255))
    elif tid == "tree_maple":
        for x in spread(CX - 220, CX + 60):  # a red gate and stone lanterns
            for q in (0, 28):
                d.rectangle((x + q, 24, x + q + 3, 50), fill=(196, 60, 44))
                d.line((x + q + 3, 24, x + q + 3, 50), fill=(144, 40, 36))
            d.rectangle((x - 3, 27, x + 34, 29), fill=(196, 60, 44))
            d.polygon([(x - 8, 18), (x + 39, 18), (x + 36, 23), (x - 5, 23)], fill=(76, 48, 50))
            d.line((x - 8, 18, x + 39, 18), fill=(120, 80, 74))
        for x in spread(CX - 156, CX + 124, CX + 250, CX - 40):
            d.rectangle((x + 2, 43, x + 4, 50), fill=(146, 140, 134))
            d.rectangle((x, 38, x + 6, 43), fill=(166, 160, 152))
            d.rectangle((x + 2, 39, x + 4, 42), fill=(255, 210, 116))
            d.polygon([(x - 2, 38), (x + 3, 34), (x + 8, 38)], fill=(118, 112, 110))
    elif tid == "tree_yew":
        for x in spread(CX - 190, CX + 180):  # a chapel left to the yews
            c = (138, 136, 130)
            d.polygon([(x, 50), (x, 28), (x + 12, 16), (x + 24, 28), (x + 24, 50)], fill=c)
            d.polygon([(x + 24, 50), (x + 24, 32), (x + 36, 36), (x + 48, 34), (x + 50, 50)], fill=shade(c, .82))
            d.ellipse((x + 8, 22, x + 16, 32), fill=(60, 66, 72))
            d.rectangle((x + 8, 36, x + 16, 50), fill=(52, 50, 52))
            d.line((x + 1, 28, x + 12, 17), fill=shade(c, 1.25))
            for q in (0, 3, 20, 22):
                d.line((x + q, 30, x + q, 40 + q % 7), fill=(74, 118, 74))
        for i, x in enumerate(spread(CX - 110, CX - 86, CX - 20, CX + 60, CX + 84, CX + 260, CX + 290)):
            d.rectangle((x, 43, x + 7, 51), fill=(150, 150, 146))
            d.line((x + 1, 42, x + 6, 42), fill=(174, 174, 168))
            d.line((x + 7, 43, x + 7, 51), fill=(104, 106, 106))
            d.line((x + 2, 45, x + 4, 45), fill=(104, 106, 106))
    elif tid == "tree_old_growth_yew":
        for x, w in ((CX - 330, 26), (CX - 176, 30), (CX - 8, 22), (CX + 150, 34), (CX + 318, 26), (CX - 460, 28), (CX + 440, 26)):
            for q in range(w):  # trunks too big for the bar
                k = q / w
                c = (134, 82, 58) if k < .2 else (108, 62, 46) if k < .62 else (78, 44, 38)
                fl = 5 if q in (0, w - 1) else 0
                d.line((x + q, 0, x + q, 50 + fl // 3), fill=shade(c, .84 if (q * 5) % 7 < 2 else 1))
            d.polygon([(x - 7, 51), (x, 40), (x, 51)], fill=(108, 62, 46))
            d.polygon([(x + w + 7, 51), (x + w - 1, 40), (x + w - 1, 51)], fill=(78, 44, 38))
            for y in range(6, 50, 7):  # moss, glowing brackets
                d.line((x + 2, y, x + 5 + y % 4, y), fill=(76, 124, 78))
            for q in (30, 36, 43):
                d.line((x + w - 6, q, x + w + 2, q), fill=(140, 236, 190) if math.sin(t * TAU + q + x) > -.3 else (96, 180, 146))
    elif tid == "tree_ironwood":
        for x in spread(CX - 262, CX - 70, CX + 92, CX + 224):
            rock(d, x, 51, 44, 20 + x % 9, (112, 122, 134), r)
            rock(d, x + 34, 52, 24, 12, (98, 108, 120), r)
            d.line((x + 14, 40, x + 20, 44), fill=(206, 134, 84))  # rust in the seams
            d.line((x + 20, 44, x + 21, 47), fill=(206, 134, 84))
    elif tid in OWN:
        OWN[tid](d, t)
    else:  # elderwood
        for x in spread(CX - 230, CX - 30, CX + 130, CX + 270):  # rune stones, breathing light
            g = .5 + .5 * math.sin(t * TAU + x)
            d.polygon([(x, 51), (x + 2, 25), (x + 9, 21), (x + 14, 28), (x + 15, 51)], fill=(82, 74, 108))
            d.line((x + 2, 50, x + 3, 26), fill=(124, 112, 156))
            c = tuple(int(a + (b - a) * g) for a, b in zip((150, 96, 210), (246, 218, 255)))
            for p in (((7, 28), (7, 36)), ((7, 28), (10, 31)), ((5, 39), (10, 43)), ((10, 39), (5, 43))):
                d.line((x + p[0][0], p[0][1], x + p[1][0], p[1][1]), fill=c)


OWN = {"tree_driftwood_cove": cove, "tree_hickory": green, "tree_mahogany": ruin, "tree_ebony": waterhole}
NO_TREE = {  # how close to CX the big trees may not stand: the place shows there
    "tree_normal": [(80, 150)], "tree_royal_oak": [(170, 230), (-182, -120)], "tree_maple": [(50, 104), (-230, -180)],
    "tree_hickory": [(-218, -150), (56, 128), (176, 226)], "tree_mahogany": [(-282, -170), (92, 204)], "tree_ebony": [(-274, -96), (58, 236)],
    "tree_yew": [(172, 236), (-200, -136)], "tree_willow": [(50, 210), (-270, -110)], "tree_silverbark": [(-66, -20), (214, 262)]}


OPEN = ("tree_driftwood_cove",)  # no woods behind: its own place is all there is


@lru_cache(None)
def layers(tid):
    """(far woods, near trees), unlit; the near ones sway."""
    t = KINDS[tid]
    if tid in OPEN:
        return Image.new("RGBA", (W, H)), Image.new("RGBA", (W, H))
    r = random.Random(tid)
    far = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(far)
    ridge = tuple(int(a * .45 + b * .55) for a, b in zip(t["leaf"][1], (138, 172, 186)))
    for x in range(W):
        d.line((x, int(fs.HILL_Y(x + len(tid) * 60)) - 3, x, H), fill=ridge)
    for row, (b, h0, h1, step, k) in enumerate(((37, 13, 19, 9, .5), (45, 20, 29, 15, .24))):
        lay = Image.new("RGBA", (W, H))
        for x in range(-6, W, step):
            im, half = tree(tid, r.randint(h0, h1), r.randint(0, 5), 1 + row)
            lay.alpha_composite(im, (max(0, x + r.randint(-3, 3) - half + 8), b + r.randint(-1, 2) - im.height + 1)) if x - half + 5 > 0 and x + im.width < W else None
        ImageDraw.Draw(lay).rectangle((0, b + 1, W, H), fill=shade(t["grass"], .74 + row * .12))
        a = np.asarray(lay).astype(float)
        a[..., :3] += (np.array(ridge) * 1.12 - a[..., :3]) * k
        far.alpha_composite(Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA"))
    if tid in MORE and MORE[tid][1]:
        far = MORE[tid][1](far)
    near = Image.new("RGBA", (W, H))
    x = 14
    while x < W - 40:
        if not any(a - 14 < (x - CX + s) < b + 14 for a, b in NO_TREE.get(tid, ()) for s in (-600, 0, 600)) and tid != "tree_old_growth_yew":
            im, half = tree(tid, r.randint(40, 47), r.randint(0, 7), 4)
            near.alpha_composite(im, (max(0, x - half), 50 - im.height + r.randint(0, 1)))
        x += r.randint(34, 62)
    a = np.asarray(near).astype(float)
    a[..., :3] += (np.array(ridge) * .9 - a[..., :3]) * .13
    return far, Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")


@lru_cache(None)
def floor(tid):
    """The forest floor the workers stand on: the farm's ground in this wood's colours, with its undergrowth."""
    t = KINDS[tid]
    g = np.asarray(fs.GROUND).astype(float)
    lum = g[..., :3].mean(axis=2, keepdims=True)
    grass = (g[..., 1] >= g[..., 0])[..., None]
    rgb = np.where(grass, np.array(t["grass"]) * lum / 98, g[..., :3] * np.array(t["soil"]) * .92)
    im = Image.fromarray(np.dstack([rgb.clip(0, 255), g[..., 3]]).astype(np.uint8), "RGBA")
    d, r = ImageDraw.Draw(im), random.Random(tid + "floor")
    for x in range(0, W, 3):  # grass blades along the back edge, ferns, flowers
        hh = r.randint(1, 4)
        d.line((x, 49, x + r.choice((-1, 0, 1)), 49 - hh), fill=shade(t["grass"], r.choice((.8, 1, 1.25))))
    for _ in range(46):
        x, y = r.randrange(W), r.randint(50, 57)
        if r.random() < .4:
            for q in (-4, -2, 0, 2, 4):
                d.line((x, y, x + q, y - 5 + abs(q) // 2), fill=shade(t["leaf"][1], r.choice((.9, 1.1))))
        else:
            for q in range(3):
                d.point((x + q * 2, y - q % 2), fill=hx(r.choice(t["flower"].split())))
    cols = t["fall"] or [t["leaf"][1], t["leaf"][2], (150, 108, 64)]
    for _ in range(420 if t["fall"] else 110):  # leaf litter
        x, y = r.randrange(W), r.randint(50, 70)
        d.line((x, y, x + r.randint(0, 1), y), fill=r.choice(cols))
    return im


COL = lambda fn: np.array([fn(x) for x in range(W)], np.float64)[None, :]
BEAMS = [np.clip(1 - np.abs(i * 83 + 20 + fs.YY * .55 - fs.XX) / (5 + i * 7 % 6), 0, 1) * np.clip((62 - fs.YY) / 40, 0, 1) for i in range(12)]
BEAM = {"day": .22, "dawn": .3, "dusk": .24, "night": .13}


def _lit(tid, look, slow, t):
    """The forest under the sky (RGBA, the sky see-through) at step slow of the gust and time t of its place."""
    th = KINDS[tid]
    _, amb, (sx, sc, strength), lamps = fs.LOOKS[look]
    g = slow / SLOW
    far, near = layers(tid)
    land = far.copy()
    wave = COL(lambda x: .75 * math.sin(TAU * g - x / 46))  # a gust rolling through
    sway = np.floor(wave * np.clip((44 - fs.YY) / 24, 0, 1) + .5).astype(int)
    a = np.asarray(near)
    land.alpha_composite(Image.fromarray(a[fs.YY.astype(int), np.clip(fs.XX.astype(int) + sway, 0, W - 1)], "RGBA"))
    place(tid, ImageDraw.Draw(land), t, random.Random(4))
    land.alpha_composite(floor(tid))
    front = Image.new("RGBA", (W, H))  # what stands on the near grass goes over it
    place(tid, ImageDraw.Draw(front), t, random.Random(4))
    land.alpha_composite(front.crop((0, 46, W, 54)), (0, 46))
    px = np.asarray(land).astype(np.float64)
    pool = np.clip(1 - fs._dist(sx, 26, 1.6) / 420, 0, 1)[..., None]
    col = px[..., :3] * (np.array(amb) + np.array(sc) * strength * pool)
    beam = sum(b * (.5 + .5 * math.sin(TAU * (g + i * .37))) for i, b in enumerate(BEAMS))  # light through the crowns
    col = col + np.array(sc) * 255 * BEAM[look] * beam[..., None]
    mist = th["mist"] + (.14 if look == "dawn" else 0)
    if mist:
        k = np.clip(1 - np.abs(fs.YY - 42) / 11, 0, 1) * mist * COL(lambda x: .8 + .2 * math.sin(x / 31))
        col = col + (np.array((214, 226, 226)) * np.array(amb) - col) * k[..., None]
    if lamps > .3:  # lit windows and lanterns keep their own light
        lamp = (px[..., 0] > 250) & (px[..., 2] < 125) & (px[..., 1] > 205) & (px[..., 1] < 218)
        col[lamp] = (255, 214, 120)
    if tid in GLOWING:  # runes, moon stones, fungus
        glow = (px[..., :3].min(axis=2) > 135) & (fs.YY > 24) & (fs.YY < 47) & (px[..., 2] > 180)
        col[glow] = px[..., :3][glow]
    out = np.dstack([fs._dither(col), px[..., 3].astype(np.uint8)])
    out[out[..., 3] == 0] = 0
    return out


GLOWING = ("tree_elderwood", "tree_silverbark", "tree_old_growth_yew")
MOTE_W, LEAF_W = 320, 240


def motes(tid, look, colour):
    """Drifting lights, a tile of the strip: FAST frames."""
    r, out = random.Random(tid + "bits"), []
    spots = [(r.randint(6, MOTE_W - 8), r.randint(8, 46), r.random()) for _ in range(15)]
    for i in range(FAST):
        im = Image.new("RGBA", (MOTE_W, 50))
        for x, y, ph in spots:
            u = (i / FAST + ph) % 1
            b = math.sin(u * math.pi) * (1 if look in ("night", "dusk") else .75)
            if b > .3:
                im.putpixel((x + round(4 * math.sin(TAU * u)), y - round(5 * u)), colour + (int(b * 255),))
        out.append(im)
    return out


def _leaves(tid, look):
    """Falling leaves, a tile of the strip: 48 frames at 12 fps."""
    amb = fs.LOOKS[look][1]
    r, out = random.Random(tid + "fall"), []
    spots = [(r.randrange(LEAF_W), r.random(), r.choice(KINDS[tid]["fall"])) for _ in range(20)]
    for i in range(48):
        im = Image.new("RGBA", (LEAF_W, 66))
        for x, ph, c in spots:
            u = (i / 48 + ph) % 1
            X = int(x + 10 * math.sin(TAU * u * 2) + 14 * u)
            for q in (0, 1):
                im.putpixel(((X + q) % LEAF_W, int(2 + u * 62)), tuple(int(v * k) for v, k in zip(c, amb)) + (255,))
        out.append(im)
    return out


def fx(ids):
    """Spec name -> its BackdropFx loops, as farm_strip.fx(), for these ids (backdrops.py draws one per job)."""
    from .farm_chores import _boxes
    out = {}
    pic = lambda a: Image.fromarray(a, "RGBA")
    for tid in ids:
        for look in fs.LOOKS:
            name = "farmstrip_%s_%s" % (tid, look)
            fast = np.stack([_lit(tid, look, i * SLOW // FAST, i / FAST) for i in range(FAST)])
            slow = np.stack([_lit(tid, look, k, 0) for k in range(SLOW)])
            moving = (fast != slow[[i * SLOW // FAST for i in range(FAST)]]).any(axis=(0, 3))
            boxes = _boxes(moving) if moving.any() else []
            parts = [[pic(f[y0:y1, x0:x1].copy()) for f in fast] for x0, y0, x1, y1 in boxes]
            for x0, y0, x1, y1 in boxes:
                slow[:, y0:y1, x0:x1] = 0
            still = slow[0].copy()
            still[slow[..., 3].min(axis=0) == 0] = 0  # where the sky ever shows through, only the loops draw
            gust = slow.copy()
            gust[(slow == still).all(axis=3)] = 0
            ys = np.flatnonzero(gust[..., 3].any(axis=(0, 2)))
            y0, y1 = int(ys[0]), int(ys[-1]) + 1
            loops = [(name, 0, 0, FPS, [pic(still)]), (name + "_gust", 0, y0, 2, [pic(g[y0:y1].copy()) for g in gust])]
            loops += [("%s_%d" % (name, i), b[0], b[1], FPS, p) for i, (b, p) in enumerate(zip(boxes, parts))]
            if KINDS[tid]["fly"]:
                frames = motes(tid, look, KINDS[tid]["fly"])
                loops += [(name + "_motes", x, 10, FPS, frames) for x in range(0, W, MOTE_W)]
            if KINDS[tid]["fall"]:
                frames = _leaves(tid, look)
                loops += [(name + "_leaves", x, 4, 12, frames) for x in range(0, W, LEAF_W)]
            out["farmstrip_%s_living_%s" % (tid, look)] = {"scene_w": W, "scene_h": H, "loops": loops}
    return out


# ---------------------------------------------------------------- the tree being cut

TALL, TRUNK, TREE_H, TW, CUT = 96, 32, 42, 9, 13  # frame, the trunk's middle in it, the tree, its trunk, the notch's height
# TREE_H is all the bar has room for over the ground line at your 3x (144 px less portrait.uss's 18): no crown may pass it.
STEM, SLIM = 7, 1.55  # bare trunk added under the crown so the notch shows, and how much wider a narrow tree's boughs are


@lru_cache(None)
def target(tid, h=TREE_H):
    """(image, the trunk's middle x): the tree with its outline, no taller than h px."""
    k, slim = h / TREE_H, TREES[tid]["shape"] in ("conifer", "iron")
    stem = round(STEM * k)
    im, half = tree(tid, h - stem - (4 if slim else 2), 3, max(2, round(TW * k)), SLIM if slim else 1)
    o, cut = Image.new("RGBA", (im.width + 4, im.height + 2 + stem)), im.height - 4
    o.alpha_composite(im.crop((0, 0, im.width, cut)), (2, 1))
    for i in range(stem):
        o.alpha_composite(im.crop((0, cut - 1 - i % 5, im.width, cut - i % 5)), (2, 1 + cut + i))
    o.alpha_composite(im.crop((0, cut, im.width, im.height)), (2, 1 + cut + stem))
    o = outline(o)
    return o.crop((0, max(0, o.height - h), o.width, o.height)), half + 2


def notched(tid, n):
    """The tree with n cuts in it (0-4), pale wood showing."""
    im, half = target(tid)
    im = im.copy()
    if n:
        d = ImageDraw.Draw(im)
        x, y, w = half - TW // 2 - 1, im.height - CUT, TREES[tid]["wood"]
        for i in range(1 + n * 2):
            hh = max(0, round((n + 1) * .5 * (1 - i / (1 + n * 2)) + .3))
            d.line((x + i, y - hh, x + i, y + hh), fill=w if i > n else shade(w, .84))
        d.point((x + 1 + n * 2, y), fill=INK[:3])
    return im, half


def _frame(im, half, top=None):
    """A picture of the tree (its trunk's middle at half) standing in the TALL frame, with its shadow."""
    o = Image.new("RGBA", (TALL, TALL))
    ImageDraw.Draw(o).ellipse((TRUNK - 13, TALL - 3, TRUNK + 15, TALL), fill=(20, 24, 14, 110))
    o.alpha_composite(im, (TRUNK - half, TALL - im.height if top is None else top))
    return o


def _shaken(tid, n, k):
    im, half = notched(tid, n)
    a = np.asarray(im)
    ys, xs = np.mgrid[0:im.height, 0:im.width]
    off = np.floor(k * np.clip(1 - ys / 28, 0, 1) + .5).astype(int)  # more at the top
    return _frame(Image.fromarray(a[ys, np.clip(xs - off, 0, im.width - 1)], "RGBA"), half)


def _felling(tid, i):
    """Frame i of 14: hinged at the notch, over it goes, it settles and clears; the stump stays."""
    full, half = notched(tid, 4)
    cy = full.height - CUT
    o = _frame(full.crop((0, cy, full.width, full.height)), half)
    if i > 13:
        return o
    ang = min(86, 1.1 * i ** 2.1) if i < 9 else 84 if i == 9 else 86
    big = Image.new("RGBA", (140, 140))
    big.alpha_composite(full.crop((0, 0, full.width, cy)), (70 - half - 3, 70 - cy))
    a = np.asarray(big.rotate(-ang, Image.NEAREST, center=(70, 70))).copy()
    if i > 10:
        yy, xx = np.mgrid[0:140, 0:140]
        a[((xx * 3 + yy * 5) % 8) < (i - 10) * 2.2] = 0
    x, y = TRUNK + 3 - 70, TALL - CUT - 70 + (10 if ang > 80 else int(ang / 9))
    part = Image.fromarray(a, "RGBA").crop((-x, -y, -x + TALL, -y + TALL))
    o.alpha_composite(part)
    return o


def _burst(tid, k):
    """Chips out of the notch and leaves drifting down, k frames after the cut (the 48 px target frame, chore_poses.AT in)."""
    t, r, im = TREES[tid], random.Random(tid + "chips"), Image.new("RGBA", (48, 48))
    d = ImageDraw.Draw(im)
    for i in range(12):
        vx, vy = -r.uniform(.3, 2.0), -r.uniform(.8, 2.4)
        x, y = int(17 + vx * (k + 1) * 1.4), int(34 + vy * (k + 1) * 1.6 + .30 * (k + 1) ** 2)
        if y < 46:
            d.rectangle((x, y, x + i % 2, y), fill=[t["wood"], shade(t["wood"], .8), t["bark"][1]][i % 3])
    for i in range(9):
        q, x, y = k - i % 3, r.randint(3, 42), r.randint(2, 14)
        if q >= 0:
            x += int(2 * math.sin(q * .8 + i))
            d.line((x, y + int(q * 3), x + 1, y + int(q * 3)), fill=t["leaf"][2 + i % 2])
    return im


def clips(tid):
    out = {"tall": [_frame(*notched(tid, n)) for n in range(5)],
           "fell": [_felling(tid, i) for i in range(14)], "stump": [_felling(tid, 99)],
           "grow": [_frame(*target(tid, h)) for h in (10, 17, 25, 33, 39)], "burst": [_burst(tid, k) for k in range(9)]}
    for n in range(5):
        out["shake%d" % n] = [_shaken(tid, n, k) for k in (2, -2, 1, -1, 0)]
    return out
