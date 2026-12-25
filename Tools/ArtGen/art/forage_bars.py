"""Foraging's work scenes, one per plant (Anim/bg_<node>, anim.py NODE_BACKGROUNDS): the same places as the backdrops
behind the node list (living_forage.py), cut down to a 128x48 strip that tiles left-right, with the worker kneeling on
the bottom 8 rows. Day and night: DayNight swaps the 4 sky bands for the time of day's and grades the rest, so each
plant's sky bands and daytime lift are also in DayLight.Plants (DayLight.cs); check_daylight fails the build if they
drift. Land is drawn dusky (the day grade brightens it). Don't draw a moon or stars: DayNight adds its own."""

import math
import random

from PIL import Image, ImageDraw

from .core import hexc

BW, BH = 128, 48
TAU = 2 * math.pi / BW


class Bar:
    def __init__(self, sky, lift, draw):
        self.sky, self.lift, self.draw = sky, lift, draw


def _wave(x, base, amp, k1, k2, ph=0.0):
    """A hill line that tiles: whole waves across the strip."""
    return int(base - amp * (0.6 * math.sin(x * TAU * k1 + ph) + 0.4 * math.sin(x * TAU * k2 + ph * 2)))


def _hill(d, base, amp, col, k1=2, k2=5, ph=0.0):
    for x in range(BW):
        d.line([x, _wave(x, base, amp, k1, k2, ph), x, BH], fill=hexc(col))


def _wrap(fn, x, *args):
    """Draws something at x and again a strip-width to each side, so it tiles."""
    for xx in (x - BW, x, x + BW):
        fn(xx, *args)


def _blob_tree(d, rnd, col):
    for base in range(0, BW, 12):
        x0, top = base + rnd.randint(0, 6), rnd.randint(18, 24)
        r = rnd.randint(4, 6)

        def tree(xx):
            d.rectangle([xx - 1, top + r, xx, 40], fill=hexc(col))
            d.ellipse([xx - r, top, xx + r, top + 2 * r], fill=hexc(col))
            d.ellipse([xx - r - 2, top + r - 1, xx + 2, top + 2 * r], fill=hexc(col))
        _wrap(tree, x0)


def _ground(d, grass, light, soil, flowers=(), rnd=None, step=19):
    d.rectangle([0, BH - 8, BW, BH], fill=hexc(grass))
    d.line([0, BH - 8, BW, BH - 8], fill=hexc(light))
    d.rectangle([0, BH - 3, BW, BH], fill=hexc(soil))
    for x in range(0, BW, 3):
        d.line([(x, BH - 8), (x, BH - 8 - (1 + (x * 7) % 3))], fill=hexc(light))
    for i, x in enumerate(range(5, BW, step)):
        if flowers:
            d.point((x, BH - 6 - (i % 2)), fill=hexc(flowers[i % len(flowers)]))


def _bush(d, x, base, r, leaf, lit, fruit, rnd, big=False):
    def one(xx):
        d.ellipse([xx - r, base - 2 * r, xx + r, base], fill=hexc(leaf))
        d.ellipse([xx - r - 3, base - r - 2, xx, base], fill=hexc(leaf))
        d.ellipse([xx, base - r - 3, xx + r + 3, base], fill=hexc(leaf))
        d.ellipse([xx - r // 2 - 1, base - 2 * r, xx + 1, base - r], fill=hexc(lit))
    _wrap(one, x)
    if fruit:
        for _ in range(r + 2):
            fx, fy = x + rnd.randint(-r - 1, r + 1), base - rnd.randint(2, 2 * r - 1)
            for xx in (fx - BW, fx, fx + BW):
                if big:
                    d.rectangle([xx, fy, xx + 1, fy + 1], fill=hexc(fruit))
                else:
                    d.point((xx, fy), fill=hexc(fruit))


def _sky(d, bands):
    for i, c in enumerate(bands):
        d.rectangle([0, i * 6, BW, BH], fill=hexc(c))


# ------------------------------------------------------------------ the strips

def flax_patch(d, rnd):
    _hill(d, 28, 2, "#4a5e74", 2, 5, 1)
    _blob_tree(d, rnd, "#2e4a30")
    for x in range(0, BW, 16):  # a rail fence
        d.rectangle([x + 2, 33, x + 3, 40], fill=hexc("#5a3e24"))
    d.line([0, 35, BW, 35], fill=hexc("#7a5a34"))
    d.line([0, 38, BW, 38], fill=hexc("#6a4a2c"))
    _ground(d, "#3b5a2c", "#57803d", "#33261b")
    for cx in (12, 52, 92):  # clumps of flax in the grass
        for _ in range(10):
            x = cx + rnd.randint(-6, 6)
            h = rnd.randint(2, 5)
            for xx in (x, x + BW):
                d.line([xx, BH - 8, xx, BH - 8 - h], fill=hexc("#3f6a2c"))
                d.point((xx, BH - 9 - h), fill=hexc(rnd.choice(["#5a76d0", "#7a90e8"])))


def flax_field(d, rnd):
    _hill(d, 26, 2, "#4a5e74", 2, 5, 2)
    _blob_tree(d, rnd, "#2e4a30")
    for y in range(31, BH - 3):  # the field: blue far off, greener close up
        t = (y - 31) / (BH - 34)
        d.line([0, y, BW, y], fill=hexc("#4a5a96") if t < 0.4 else hexc("#3a5a3a"))
    for y in range(32, BH - 3, 2):
        for x in range(rnd.randint(0, 2), BW, 2 if y < 38 else 3):
            if rnd.random() < 0.75:
                h = 1 if y < 38 else 2
                d.line([x, y, x, y - h], fill=hexc("#3f6a2c"))
                d.point((x, y - h - 1), fill=hexc(rnd.choice(["#5a76d0", "#7a90e8", "#4a62b4"])))
    d.rectangle([0, BH - 3, BW, BH], fill=hexc("#33261b"))
    for sx in (30, 94):  # a stook of cut flax
        d.polygon([(sx, 30), (sx - 4, 38), (sx + 4, 38)], fill=hexc("#a88a48"))
        d.line([sx - 3, 35, sx + 3, 35], fill=hexc("#6a4a24"))


def _hedgerow(fruit, big, leaf="#2a4424", lit="#3a5a2e"):
    def draw(d, rnd):
        _hill(d, 28, 2, "#4e5a52", 2, 5, 0.5)
        _blob_tree(d, rnd, "#2e4430")
        _ground(d, "#3b5a2c", "#57803d", "#4a3624")
        d.rectangle([0, BH - 5, BW, BH - 3], fill=hexc("#6a5236"))  # the lane
        for i, x in enumerate(range(8, BW, 30)):
            _bush(d, x, BH - 7, 5 + (i % 2) * 2, leaf, lit, fruit, rnd, big)
    return draw


def nesting_hedge(d, rnd):
    _hill(d, 28, 2, "#5a6470", 2, 4, 1)
    _ground(d, "#3b5a2c", "#57803d", "#33261b")
    for x in range(0, BW, 7):  # one long hedge in blossom
        _bush(d, x, BH - 7, 6, "#284226", "#365a30", "#e8e0e4", rnd)
    for nx in (20, 84):  # nests tucked into it
        d.ellipse([nx - 3, 32, nx + 3, 35], fill=hexc("#5a3e22"))
        d.point((nx - 1, 32), fill=hexc("#9ab8c8"))
        d.point((nx + 1, 32), fill=hexc("#9ab8c8"))


def henhouse(d, rnd):
    _hill(d, 29, 2, "#4e6a44", 2, 5, 0.3)
    _blob_tree(d, rnd, "#3a5432")
    _ground(d, "#8a6e3c", "#a08448", "#5a4428")
    cx = 64  # the coop, once a strip
    d.rectangle([cx - 14, 26, cx + 14, BH - 8], fill=hexc("#6a4228"))
    for x in range(cx - 14, cx + 14, 4):
        d.line([x, 26, x, BH - 8], fill=hexc("#54341e"))
    d.polygon([(cx - 17, 27), (cx, 17), (cx + 17, 27)], fill=hexc("#5a2a1e"))
    d.rectangle([cx - 2, 33, cx + 2, BH - 9], fill=hexc("#1e140c"))
    d.rectangle([cx - 10, 29, cx - 6, 32], fill=hexc("#c8a050"))
    for x in range(0, BW, 14):  # the yard's fence, broken by the coop
        if abs(x + 2 - cx) > 16:
            d.rectangle([x + 2, 32, x + 3, 40], fill=hexc("#5a3e24"))
    for y in (34, 37):
        d.line([0, y, cx - 15, y], fill=hexc("#7a5a34"))
        d.line([cx + 15, y, BW, y], fill=hexc("#7a5a34"))
    for _ in range(30):  # straw and feathers
        x, y = rnd.randrange(BW), rnd.randrange(BH - 7, BH - 3)
        d.point((x, y), fill=hexc(rnd.choice(["#c0a048", "#d8b860", "#e8e4dc"])))


def mushroom_ring(d, rnd):
    d.rectangle([0, 10, BW, BH], fill=hexc("#1a261c"))  # deep wood all the way down: no sky under the canopy
    _hill(d, 30, 3, "#1e2c22", 3, 7)
    for base in range(0, BW, 10):  # a dark canopy
        x0, top = base + rnd.randint(0, 5), rnd.randint(-4, 6)
        _wrap(lambda xx: d.ellipse([xx - 9, top, xx + 9, top + 14], fill=hexc("#18241a")), x0)
    for tx in (10, 58, 100):  # old trunks
        _wrap(lambda xx: d.rectangle([xx, 0, xx + 5, BH - 8], fill=hexc("#2a2018")), tx)
        _wrap(lambda xx: d.line([xx + 1, 0, xx + 1, BH - 8], fill=hexc("#3a2e22")), tx)
    _ground(d, "#1e2c18", "#34502a", "#2a2418")
    for i in range(9):  # the fairy ring, pale caps in the moss
        x = 22 + i * 10 + (i % 2) * 3
        y = BH - 5 - (i % 2)
        d.line([x, y, x, y - 1], fill=hexc("#d8ccb0"))
        d.rectangle([x - 1, y - 3, x + 1, y - 2], fill=hexc("#c8b088"))


def cliffside_nests(d, rnd):
    d.rectangle([0, 30, BW, BH], fill=hexc("#2e5470"))  # the sea
    for _ in range(26):
        x, y = rnd.randrange(BW), rnd.randrange(32, BH - 8)
        d.line([x, y, x + 3, y], fill=hexc("#467090"))
    for x0, x1, top in ((0, 46, 6), (82, 128, 14)):  # cliff faces rising from the sea, strata in bands
        pts, x = [(x0, BH)], x0
        while x <= x1:  # a ragged top that slopes down to the sea at the edges
            edge = min(x - x0, x1 - x)
            pts.append((x, top + max(0, 10 - edge) + rnd.randint(0, 2)))
            x += 3
        pts.append((x1, BH))
        d.polygon(pts, fill=hexc("#5e544c"))
        for y in range(top + 12, BH, 5):
            d.line([x0 + 3, y, x1 - 3, y + rnd.randint(-1, 1)], fill=hexc("#766a5e"))
            d.line([x0 + 3, y + 3, x1 - 3, y + 3], fill=hexc("#4a423a"))
        for ly in (top + 8, top + 18):  # ledges with nests and a gull
            lx = x0 + 10
            d.rectangle([lx - 6, ly, lx + 10, ly + 1], fill=hexc("#8a7e70"))
            d.ellipse([lx - 2, ly - 3, lx + 4, ly], fill=hexc("#6a4a2a"))
            d.rectangle([lx + 6, ly - 3, lx + 8, ly - 1], fill=hexc("#d8dcdc"))
    _ground(d, "#3a5a2c", "#4e7a3a", "#4a4238", ("#d888a8", "#e8a0c0"), step=7)


def marsh_herb_beds(d, rnd):
    _hill(d, 28, 2, "#3e4c44", 2, 5, 1.2)
    _blob_tree(d, rnd, "#2c3a30")
    _ground(d, "#344a2c", "#4a6438", "#2a2a22")
    d.rectangle([0, 38, BW, BH - 8], fill=hexc("#344a2c"))
    for px, pw in ((10, 22), (62, 30), (104, 18)):  # still pools
        _wrap(lambda xx: d.ellipse([xx, 39, xx + pw, 43], fill=hexc("#5a6a70")), px)
    for _ in range(18):  # reeds with brown heads
        x = rnd.randrange(BW)
        h = rnd.randint(5, 10)
        for xx in (x, x + BW, x - BW):
            d.line([xx, BH - 7, xx, BH - 7 - h], fill=hexc(rnd.choice(["#5a6a30", "#6a7a3a"])))
            if h > 7:
                d.rectangle([xx, BH - 9 - h, xx, BH - 7 - h], fill=hexc("#5a3a20"))
    for x in range(7, BW, 13):  # herb tufts
        d.point((x, BH - 7), fill=hexc("#6aa05a"))
        d.point((x + 1, BH - 8), fill=hexc("#6aa05a"))
        d.point((x, BH - 9), fill=hexc("#a890c0"))


def glowcap_hollow(d, rnd):
    d.rectangle([0, 8, BW, BH], fill=hexc("#101a1c"))  # under the roots: no sky below the canopy
    _hill(d, 30, 3, "#121c1e", 2, 6)
    for base in range(0, BW, 9):  # a black canopy
        x0, top = base + rnd.randint(0, 5), rnd.randint(-6, 4)
        _wrap(lambda xx: d.ellipse([xx - 9, top, xx + 9, top + 14], fill=hexc("#0e1618")), x0)
    for x0, x1, top in ((-20, 70, 24), (44, 150, 20)):  # giant roots arching over the ground
        for t in range(3):
            d.arc([x0, top + t, x1, top + 40 + t], 180, 360, fill=hexc("#22281e"), width=1)
    _ground(d, "#0e1814", "#1e2e24", "#161e1a")
    for x in range(6, BW, 17):  # glowing caps
        y = BH - 7 - (x % 3)
        d.point((x, y + 1), fill=hexc("#7ac8c0"))
        d.rectangle([x - 1, y - 1, x + 1, y], fill=hexc("#6af0d8"))
    for x in (30, 86):  # caps up on the roots
        d.rectangle([x - 1, 26, x + 1, 27], fill=hexc("#6af0d8"))


def silverbark_thicket(d, rnd):
    for col, bark, n, w in (("#4a5868", "#6a7888", 14, 1), ("#3e4c5a", "#a8b4c0", 9, 1), ("#2e3a46", "#d4dce4", 6, 2)):
        for i in range(n):
            x = i * BW // n + rnd.randint(0, 4)
            top = rnd.randint(-2, 8)
            _wrap(lambda xx: d.ellipse([xx - 6, top, xx + 6, top + 8], fill=hexc(col)), x)
            _wrap(lambda xx: d.rectangle([xx, top + 6, xx + w, BH - 8], fill=hexc(bark)), x)
            for y in range(top + 10, BH - 9, 4):
                for xx in (x, x + BW, x - BW):
                    d.point((xx, y), fill=hexc("#2a323a"))
    _ground(d, "#3a4440", "#5a6a62", "#2a302e", ("#c8d0d8",))


def starbloom_glade(d, rnd):
    _hill(d, 28, 2, "#141a30", 2, 5, 0.7)
    for base in range(0, BW, 11):  # dark pines ringing the glade
        x0, top = base + rnd.randint(0, 5), rnd.randint(14, 22)
        for k in range(3):
            _wrap(lambda xx: d.polygon([(xx, top + k * 4), (xx - 3 - k * 2, top + 7 + k * 5), (xx + 3 + k * 2, top + 7 + k * 5)],
                                       fill=hexc("#0e1228")), x0)
    _ground(d, "#18223a", "#263452", "#121826")
    for x in range(4, BW, 9):  # starblooms in the grass
        y = BH - 6 - (x % 4)
        d.point((x, y), fill=hexc("#fff4c8"))
        for dx, dy in ((1, 0), (-1, 0), (0, -1)):
            d.point((x + dx, y + dy), fill=hexc("#e8d8a0"))


def wild_hive(d, rnd):
    _hill(d, 27, 3, "#5a7258", 2, 5, 1.5)
    d.rectangle([0, 34, BW, 38], fill=hexc("#5488a4"))  # the river
    for i in range(16):
        x, y = (i * 29) % BW, 34 + (i * 3) % 5
        d.line([x, y, min(BW - 1, x + 4), y], fill=hexc("#94bcc8"))
    _blob_tree(d, rnd, "#3a5a30")
    _ground(d, "#4a6a2c", "#7a9a40", "#3a2a1a", ("#f0d060", "#e8a0c0", "#f4f0e0"))
    for x in (26, 90):  # hollow oaks, golden comb inside
        d.polygon([(x - 8, 42), (x - 6, 12), (x - 3, 9), (x + 4, 11), (x + 7, 16), (x + 9, 42)], fill=hexc("#5a4028"))
        d.line([x - 6, 13, x - 7, 41], fill=hexc("#80603c"))
        d.ellipse([x - 4, 18, x + 5, 33], fill=hexc("#22140a"))
        d.ellipse([x - 3, 20, x + 4, 31], fill=hexc("#d8902c"))
        for i in range(9):
            d.point((x - 2 + i % 3 * 2, 22 + i // 3 * 3), fill=hexc("#ffd86a"))
        d.line([x, 31, x, 36], fill=hexc("#ffc84a"))
        for q, y in ((-13, 17), (13, 22), (-11, 28), (15, 14)):
            d.point((x + q, y), fill=hexc("#ffd23a"))
            d.point((x + q + 1, y), fill=hexc("#2a1c10"))


def thistle_patch(d, rnd):
    _hill(d, 26, 3, "#5c5a72", 2, 5, 1.5)
    _hill(d, 33, 1, "#7a5878", 3, 7, .6)  # heather
    for y in (35, 38):  # a dry-stone wall
        for x in range(0, BW, 8):
            d.rectangle([x + y % 4, y, x + y % 4 + 6, y + 2], fill=hexc(rnd.choice(["#8a8278", "#7a7268", "#968e84"])))
    _ground(d, "#4e6230", "#7e9042", "#33261b")
    for x in range(5, BW, 11):  # thistles, in flower and in down
        h = rnd.randint(5, 10)
        d.line([x, BH - 8, x, BH - 8 - h], fill=hexc("#567a42"))
        d.rectangle([x - 1, BH - 10 - h, x + 1, BH - 8 - h], fill=hexc("#eeeaf4" if x % 3 else "#a868cc"))


def lotus_pond(d, rnd):
    _hill(d, 27, 2, "#5c6a80", 2, 5, 1.2)
    _blob_tree(d, rnd, "#48684a")
    d.rectangle([0, 34, BW, BH], fill=hexc("#4c8094"))  # the water
    for _ in range(18):
        x, y = rnd.randrange(BW - 5), rnd.randrange(35, 41)
        d.line([x, y, x + 4, y], fill=hexc("#a4c8d0"))
    for x in range(8, BW - 6, 17):  # pads and lotuses
        y = 37 + x % 3
        d.ellipse([x - 5, y, x + 5, y + 2], fill=hexc("#4a8a60"))
        d.polygon([(x - 3, y - 2), (x, y - 4), (x + 3, y - 2), (x, y + 1)], fill=hexc("#f088ac"))
        d.point((x, y - 2), fill=hexc("#fff0f4"))
    _ground(d, "#3c5c34", "#64884a", "#2e2820")


def moth_cocoons(d, rnd):
    d.rectangle([0, 10, BW, BH], fill=hexc("#40284e"))
    _hill(d, 30, 3, "#4a3058", 3, 7)
    for base in range(0, BW, 10):  # the leaf roof
        x0, top = base + rnd.randint(0, 5), rnd.randint(-5, 3)
        _wrap(lambda xx: d.ellipse([xx - 9, top, xx + 9, top + 14], fill=hexc("#2c1c40")), x0)
    for tx in (22, 86):  # old mulberries
        d.rectangle([tx, 0, tx + 6, BH - 8], fill=hexc("#3c2a3c"))
        d.line([tx + 1, 0, tx + 1, BH - 8], fill=hexc("#5c4458"))
    for x in range(6, BW, 13):  # cocoons on their threads
        y = 18 + (x * 5) % 9
        d.line([x, 8, x, y], fill=hexc("#8a6894"))
        d.ellipse([x - 2, y, x + 2, y + 7], fill=hexc("#d078b4"))
        d.line([x - 1, y + 2, x - 1, y + 5], fill=hexc("#f8c0e0"))
    _ground(d, "#38284a", "#5c4468", "#2a1e30")


def nightbloom_dell(d, rnd):
    _hill(d, 28, 2, "#143044", 2, 5, 1)
    _blob_tree(d, rnd, "#123840")
    for x in (52, 72):  # a stone arch
        d.rectangle([x, 20, x + 4, BH - 8], fill=hexc("#4c6a72"))
        d.line([x, 20, x, BH - 8], fill=hexc("#7c9ca0"))
    d.arc([52, 10, 76, 32], 180, 360, fill=hexc("#4c6a72"), width=5)
    _ground(d, "#123834", "#22584c", "#12221e")
    for x in range(6, BW, 11):  # white blooms
        y = BH - 10 - (x * 3) % 6
        d.line([x, y, x, BH - 8], fill=hexc("#3c7a62"))
        d.line([x - 2, y, x + 2, y], fill=hexc("#dce8ff"))
        d.line([x, y - 2, x, y + 2], fill=hexc("#ffffff"))
        d.point((x, y), fill=hexc("#f8c04c"))


def rift_cocoons(d, rnd):
    _hill(d, 29, 3, "#241c54", 2, 5, 1.6)
    for y in range(2, 30):  # the tear
        q = 4 * (1 - abs(y - 16) / 14) + 1
        x = 64 + round(3 * math.sin(y * .3))
        d.line([x - q, y, x + q, y], fill=hexc("#b88cf8"))
        if q > 2:
            d.line([x - q + 1, y, x + q - 1, y], fill=hexc("#60dce4"))
    for x, h in ((22, 26), (104, 28)):  # bare trees, starry cocoons
        d.line([x, 40, x, 40 - h], fill=hexc("#5446a0"), width=2)
        for s, a, b in ((-1, 16, 24), (1, 14, 22), (-1, 22, 30), (1, 22, 28)):
            d.line([x, 40 - a, x + s * 12, 40 - b], fill=hexc("#5446a0"))
            d.ellipse([x + s * 10 - 1, 41 - b, x + s * 10 + 2, 47 - b], fill=hexc("#4c6ce0"))
            d.point((x + s * 10, 43 - b), fill=hexc("#80f4f0"))
    _ground(d, "#221c48", "#443a84", "#1a1632")
    for x in range(5, BW, 15):
        d.line([x, BH - 8, x + 1, BH - 13 + x % 3], fill=hexc("#7cecec"))


# node id -> its strip: drawn sky bands (DayLight.Plants keeps a copy), daytime lift (land drawn dark reads as day), draw.
BARS = {
    "flax_patch": Bar(("#4a6a8c", "#5a7a98", "#7a96ac", "#98b0bc"), 1.0, flax_patch),
    "berry_bush": Bar(("#4a5a80", "#6a6a8a", "#9a8090", "#c0a090"), 1.0, _hedgerow("#c0304a", False)),
    "cotton_bush": Bar(("#4a6488", "#5a7494", "#7a90a6", "#a0aeb4"), 1.0, _hedgerow("#e8e4dc", True)),
    "nesting_hedge": Bar(("#4e6690", "#6a7a9a", "#9a90a0", "#c8b0a4"), 1.0, nesting_hedge),
    "henhouse": Bar(("#486a90", "#58789a", "#7690a8", "#96aab6"), 1.0, henhouse),
    "mushroom_ring": Bar(("#1e2a26", "#222e2a", "#26342e", "#2a3a32"), 1.5, mushroom_ring),
    "flax_field": Bar(("#466890", "#56789c", "#7494ae", "#94aebe"), 1.0, flax_field),
    "sunfruit_bush": Bar(("#5a4a6a", "#8a5a6a", "#c07a62", "#e8a868"), 1.0, _hedgerow("#f0b030", True)),
    "cliffside_nests": Bar(("#44648a", "#547496", "#7290aa", "#90aaba"), 1.0, cliffside_nests),
    "marsh_herb_beds": Bar(("#3e4c5a", "#4c5a64", "#66706e", "#828a7a"), 1.1, marsh_herb_beds),
    "glowcap_hollow": Bar(("#101820", "#121c24", "#142028", "#16242c"), 1.6, glowcap_hollow),
    "silverbark_thicket": Bar(("#3a4454", "#46505e", "#56606c", "#6a7480"), 1.2, silverbark_thicket),
    "starbloom_glade": Bar(("#0c0e24", "#10122c", "#141834", "#1a1e3e"), 1.7, starbloom_glade),
    "wild_hive": Bar(("#4c6a92", "#64809c", "#8c9aa0", "#c4b494"), 1.0, wild_hive),
    "thistle_patch": Bar(("#4c6c98", "#6482a4", "#94a0ac", "#c8b8a4"), 1.0, thistle_patch),
    "lotus_pond": Bar(("#5a6a98", "#8084a8", "#b096a4", "#d8b09c"), 1.0, lotus_pond),
    "moth_cocoons": Bar(("#30204a", "#3a2654", "#442c5c", "#4e3264"), 1.4, moth_cocoons),
    "nightbloom_dell": Bar(("#0a1830", "#0e2038", "#122a42", "#18344c"), 1.7, nightbloom_dell),
    "rift_cocoons": Bar(("#120e30", "#18123c", "#201848", "#2a1e58"), 1.7, rift_cocoons),
}


def bar(node_id):
    """The work scene's background for one Foraging plant (Anim/bg_<node>), 128x48, tiling left-right."""
    b = BARS[node_id]
    img = Image.new("RGBA", (BW, BH))
    d = ImageDraw.Draw(img)
    _sky(d, b.sky)
    b.draw(d, random.Random(node_id))
    return img


def check_daylight(path):
    """DayLight.cs lists each plant strip's sky bands and lift (DayLight.Plants): fail the build if they drift."""
    import re
    src = open(path).read()
    for nid, b in BARS.items():
        m = re.search(r'\{ "%s", Forest\(new\[\] \{ ([^}]*) \}, null, ([0-9.]+)f\) \}' % nid, src)
        if not m:
            raise SystemExit("DayLight.cs has no Plants spec for %s (forage_bars.py)" % nid)
        sky = tuple(c.strip().strip('"') for c in m.group(1).split(","))
        if sky != b.sky or abs(float(m.group(2)) - b.lift) > 1e-6:
            raise SystemExit("DayLight.cs spec for %s doesn't match forage_bars.BARS (sky %s lift %s)" % (nid, b.sky, b.lift))
