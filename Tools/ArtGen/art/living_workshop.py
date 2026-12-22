"""Fletching's "living light" backdrop (living_backdrops.py; mockups/fletching-fancy): the bowyer's workshop, as detailed as
Sailing's places and Woodcutting's forest. Each prop is drawn unlit and throws a shadow on what is behind it (Canvas.put);
the whole is then lit per pixel by the sun through the window, the coals and the lantern, bloomed and dithered as the
trees' kit does (living_trees_kit.py, 15 levels). Wide (432x150) and upright (144x256), each with its own layout, a
48-frame 4 s loop. SkillPanel shows it at 45%, as the trees' places. It isn't tinted by the hour: always a bright afternoon.

- A window onto an archery range, its panes thrown on the floor by the sun; five longbows, one a wood, and a recurve on a
  rack; quivers; goose feathers drying on a cord; a lantern; a bow's drawing and a hank of strings.
- A bench: a stave in the vise, drawknife, spokeshave, a crate of shafts, a jar of feathers, a fletching jig and a copper
  glue pot over coals. Logs, a barrel of arrows, a straw target on its easel, raw staves tied up.
- Moving: trees, clouds and pennons outside, a robin on the ledge, sunbeams and dust, feathers swaying (one slips loose,
  lies on the boards, and another is hung in its place), the lantern, coals, steam and sparks.

Only + - * / sqrt floor on numpy arrays, so the art check matches on any CPU."""

import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import living_combat as lc
from .living_combat import V, arr, c, flow, noise, smooth
from .living_combat_scenes import clouds
from .living_trees_kit import broad, feather, hazed, mixc, ramp, swayed

N, TAU, LEVELS = 48, math.tau, 15
WALL = ramp("2c1a1e 472b26 633c2c 7d5034 97643e b27c4c")
FLOOR = ramp("33252a 4e3a38 6c5146 8a6a54 a68666 c4a480")
TIMBER = ramp("24161a 3e2622 5a3828 784c30 986440 bc8652")
BENCH = ramp("341c18 5a3220 824a28 aa6a36 d0924e f0c07c")
PINE = ramp("5c3a24 8c6034 b88848 dcb06c f4d498 fff0c4")
IRON = ramp("1a1a24 2e3040 484e60 6a7488 98a4b4 d8e4ec")
COPPER = ramp("3a161a 642820 94402a b85c34 d88448 f8cc88")
BRASS = ramp("4a2c18 80541e b8842c e4b848 ffe890")
TAN = ramp("2c141a 502422 7c3c2a a65a38 cc8450 ecb47c")
MOSS = ramp("14221e 22382c 36563a 507648 749a5c a4c480")
PANEL = ramp("16242a 223832 30503e 42684a 5a8258")
STRAW = ramp("6a4a2a 94703a bc964c dcbc6c f6e4a0")
PAPER = ramp("8a6c4c b89868 dcc08c f0dcb0 fff4d4")
STRING = ramp("8c7450 c4ac7c ecdcb0")
WHITE, RED, BLUE, GOLD, GREEN = (ramp(s) for s in (
    "7c7488 b4acb4 e4dcd4 fffaf0", "641828 a42c34 dc5444 f89474", "22305c 38589a 6090cc a0ccf0",
    "7a4a20 b87c2c e8b84c fce494", "1e4434 34704a 64a45c acd884"))
WOODS = {"normal": ramp("5a3820 8e5e34 bc8850 e4b87c"), "oak": ramp("4a2a18 7c4a26 a86c38 d49c5c"), "willow": ramp("4c4424 7c7038 ac9c54 dcd08c"),
         "maple": ramp("5c2414 984020 cc6a30 f4a45c"), "yew": ramp("5c1c1c 983428 cc5a38 f8a068"), "elder": ramp("38204c 5c3c80 8c64b8 cca4ec")}
SUN, LAMP, COAL = (1.0, .84, .56), (1.0, .72, .38), (1.0, .50, .22)

# Each layout: floor, wainscot rail, window glass, how far the shafts lean, posts, the boards' rows, bows (x, top, bottom), the
# recurve, their rack, quivers, the feather line (x0, x1, y, how many), the bench (x0, x1, top) and the x of what is on it, the
# lantern's hook, the barrel (x, foot, half width, height), the target (x, y, r; on its easel or hung), staves, the wall's
# drawing and strings, logs, and where the sun lands (x, y, w, h).
WIDE = dict(
    size=(432, 150), floor=124, rail=108, win=(38, 30, 86, 78), lean=72, posts=(24, 196, 408), rows=(125, 128, 132, 137, 143, 151),
    bows=[(108 + 14 * k, 24, 92) for k in range(5)], recurve=(180, 28, 86), rack=(100, 189, 35, 80), quivers=((209, 39), (229, 39)),
    line=(246, 324, 23, 8), bench=(146, 304, 100), vise=158, stave=(136, 216), knife=190, shave=213, box=228, jar=257, jig=272, pot=290,
    lantern=(340, 15), barrel=(326, 128, 12, 27), target=(366, 93, 17), stand=True, staves=(389, 413), plan=(359, 32), hank=(315, 50),
    logs=(36, 88), patch=(98, 125, 62, 17))
TALL = dict(
    size=(144, 256), floor=226, rail=206, win=(14, 32, 56, 80), lean=60, posts=(4, 139), rows=(227, 230, 234, 239, 246, 257),
    bows=[(77 + 16 * k, 26, 90) for k in range(3)], recurve=None, rack=(70, 124, 36, 79), quivers=((30, 137),),
    line=(10, 134, 100, 12), bench=(54, 138, 194), vise=66, stave=(46, 92), knife=None, shave=None, box=None, jar=90, jig=105, pot=123,
    lantern=(128, 13), barrel=(22, 230, 11, 28), target=(104, 142, 17), stand=False, staves=None, plan=None, hank=None,
    logs=None, patch=(66, 230, 46, 21))


def pick(rmp, v):
    return rmp[max(0, min(len(rmp) - 1, int(v * len(rmp))))] + (255,)


def shaded(v, rmp):
    """0..1 per pixel to the ramp's colours, in flat steps."""
    r = np.array(rmp, np.float64)
    return r[np.clip(np.floor(v * len(rmp)), 0, len(rmp) - 1).astype(int)]


class Canvas:
    """The unlit picture, what gives its own light (em) and where the open air shows (hole)."""

    def __init__(self, a, em, hole):
        self.a, self.em, self.hole = a, em, hole

    def copy(self):
        return Canvas(self.a.copy(), self.em.copy(), self.hole.copy())

    def shade(self, mask, k):
        self.a[mask] *= k

    def put(self, layer, shadow=(3, 3, .58), halo=.62, em=0.0):
        """A prop: its shadow on what is behind it, a dark edge round it, then itself."""
        s = np.asarray(layer).astype(np.float64)
        m = s[..., 3] > 90
        if not m.any():
            return
        free = ~m & ~self.hole
        if shadow:
            dx, dy, k = shadow
            sh = np.zeros_like(m)
            h, w = m.shape
            sh[dy:, max(0, dx):w + min(0, dx)] = m[:h - dy, max(0, -dx):w - max(0, dx)]
            self.a[sh & free] *= k
        if halo:
            e = np.zeros_like(m)
            e[1:] |= m[:-1]; e[:-1] |= m[1:]; e[:, 1:] |= m[:, :-1]; e[:, :-1] |= m[:, 1:]
            self.a[e & free] *= halo
        self.a[m] = s[m][:, :3]
        self.em[m] = em
        self.hole[m] = False


def limbs(d, pts, widths, rmp, seed=0):
    """A stick through pts (one a pixel row), lit from the left."""
    for i, ((x, y), w) in enumerate(zip(pts, widths)):
        w = max(1, int(round(w)))
        x0 = int(math.floor(x - w / 2 + .5))
        for j in range(w):
            v = .86 - .66 * (j + .3) / w + (.12 if (i * 7 + j * 5 + seed) % 11 == 0 else -.14 if (i * 5 + j * 3 + seed) % 13 == 0 else 0)
            d.point((x0 + j, y), fill=pick(rmp, v))


def plume(d, x, y, a, ln, w, rmp, bare=3):
    """A feather, its quill's end at (x, y), pointing at angle a (0: down, in turns)."""
    ux, uy = math.sin(a * TAU), math.cos(a * TAU)
    n = int(ln * 2)
    for i in range(n + 1):
        s = i / 2
        cx, cy = x + ux * s, y + uy * s
        if s >= bare:
            q = (s - bare) / (ln - bare)
            hw = w / 2 * min(1, 2.6 * q ** .8) * math.sqrt(max(0, 1 - max(0, (q - .55) / .47) ** 2))
            for j in range(-int(hw * 2 + .5), int(hw * 2 + .5) + 1):
                o = j / 2
                v = (.90 if o * (1 if uy >= 0 else -1) < 0 else .58) - (.24 if (int(s) + int(abs(o))) % 4 == 0 and abs(o) > .6 else 0) - .10 * (q > .8)
                d.point((cx + uy * o, cy - ux * o), fill=pick(rmp, v))
        d.point((cx, cy), fill=(PAPER[1] if s < ln * .75 else rmp[1]) + (255,))


def arrow_up(d, x0, y0, x1, y1, rmp, vane=7, wide=1):
    """An arrow from its foot (x0, y0) to its nock (x1, y1), feathered at the top end."""
    ln = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / ln, (y1 - y0) / ln
    for i in range(int(ln) + 1):
        d.point((x0 + ux * i, y0 + uy * i), fill=PINE[4 if i % 5 else 3] + (255,))
    for i in range(int((vane + 1) * 2)):
        s = ln - 2 - i / 2
        hw = 1 if i < 3 or i >= vane * 2 - 3 else wide
        for o in range(-hw, hw + 1):
            if o:
                d.point((round(x0 + ux * s) + o, y0 + uy * s), fill=pick(rmp, .92 if o == -1 else .70 if o == -2 else .56 if o == 1 else .32))
    d.point((x1, y1), fill=(40, 26, 30, 255))


CURLS = ((".00.", "1..1", "2..."), ("00..", "..12"), ("1...", ".00.", "...2"), (".001", "1..."))


def curl(d, x, y, k, flip=False):
    """A curl of shaved wood."""
    rows = CURLS[k % len(CURLS)]
    for j, r in enumerate(rows):
        for i, ch in enumerate(r[::-1] if flip else r):
            if ch != ".":
                d.point((x + i, y - len(rows) + 1 + j), fill=PINE[(5, 4, 2)[int(ch)]] + (255,))


class Shop:
    def __init__(self, lay):
        self.L, (self.w, self.h) = lay, lay["size"]
        self.rng = random.Random("fletching-fancy")
        self.cv = Canvas(np.zeros((self.h, self.w, 3)), np.zeros((self.h, self.w)), np.zeros((self.h, self.w), bool))
        for part in (self.wall, self.panels, self.floor, self.timbers, self.window, self.rack, self.quivers, self.extras, self.logs,
                     self.bench, self.on_bench, self.target, self.staves, self.barrel, self.litter):
            part()
        r = random.Random(5)
        self.dust = [(r.uniform(16, self.w - 16), r.uniform(0, 1), r.choice((1, 1, 2)), r.random()) for _ in range(150 * self.w * self.h // 64800)]

    def layer(self):
        im = Image.new("RGBA", (self.w, self.h))
        return im, ImageDraw.Draw(im)

    # ---------------------------------------------------------------- the room
    def wall(self):
        """Broad upright planks: each its own tone, long grain, knots, nails, gaps between."""
        r, x, fl = self.rng, -3, self.L["floor"]
        X, Y = V.X, V.Y
        v = .50 + (noise(301, X, Y, 288, 38) - .5) * .46 + (noise(302, X, Y, 190, 11) - .5) * .20 + (noise(303, X, Y, 14, 60) - .5) * .20
        nails, knots = [], []
        while x < self.w:
            wd = r.randint(10, 15)
            q = (X >= x) & (X < x + wd)
            v = np.where(q, v + r.uniform(-.10, .10), v)
            v = np.where(X == x + 1, v + .16, v)
            v = np.where(X == x + wd - 1, v - .16, v)
            v = np.where(X == x, -1, v)
            for y in ((22, fl - 20) if self.h < 200 else (22, 92, fl - 24)):
                nails += [(x + 3, y + r.randint(0, 1)), (x + wd - 3, y + r.randint(0, 1))]
            for _ in range(1 if self.h < 200 else 2):
                if r.random() < .55:
                    knots.append((x + wd / 2 + r.uniform(-1.5, 1.5), r.uniform(28, fl - 26), r.uniform(1.2, 1.9)))
            x += wd
        for kx, ky, kr in knots:  # the grain parts round a knot
            q = np.sqrt((X - kx) ** 2 + ((Y - ky) * .55) ** 2)
            v = np.where((q < kr + 2.2) & (v >= 0), v + np.where(q < kr * .5, -.36, np.where(q < kr, -.10, np.where(q < kr + 1.1, -.22, .10))), v)
        self.cv.a[:] = np.where((v < 0)[..., None], arr("#26161c"), shaded(v, WALL))
        for nx, ny in nails:
            if 0 <= nx < self.w - 1:
                self.cv.a[ny, nx] = IRON[0]; self.cv.a[ny - 1, nx] = IRON[3]

    def panels(self):
        """Green tongue-and-groove below a rail, as in the strip above the recipes."""
        X, Y, y0, fl = V.X, V.Y, self.L["rail"], self.L["floor"]
        u = X % 8
        v = .56 + (noise(311, X, Y, 288, 9) - .5) * .34 + np.where(u == 0, -.50, np.where(u == 1, .16, np.where(u == 7, -.12, 0)))
        a = shaded(v, PANEL)
        worn = (noise(312, X, Y, 150, 4) > .80) & (Y > fl - 8) & (u > 0)
        a = np.where(worn[..., None], arr(WALL[3]), a)
        g = (noise(313, X, Y, 40, 1.5) - .5) * .4
        for dy, q in enumerate((.92, .66, .50, .20)):  # the rail
            a = np.where((Y == y0 + dy)[..., None], shaded(q + g, BENCH), a)
        a = np.where(((Y > y0 + 3) & (Y < y0 + 6))[..., None], a * .62, a)
        for dy, q in enumerate((.80, .52, .40)):  # the skirting
            a = np.where((Y == fl - 3 + dy)[..., None], shaded(q + g, TIMBER), a)
        m = (Y >= y0) & (Y < fl)
        self.cv.a[m] = a[m]

    def floor(self):
        X, Y, rows, r = V.X, V.Y, self.L["rows"], self.rng
        fl = self.L["floor"]
        self.cv.a[fl:] = arr(FLOOR[0])
        for i, (a, b) in enumerate(zip(rows, rows[1:])):
            x = -r.randint(0, 50)
            while x < self.w:
                wd = r.randint(48, 78) + i * 5
                m = (Y >= a) & (Y < b) & (X >= x) & (X < x + wd)
                v = .50 + r.uniform(-.13, .13) + (noise(320 + i, X + x * 7, Y, 40, 1.3) - .5) * .50 + (noise(330 + i, X, Y, 16, 3) - .5) * .20
                v = np.where(Y == a, v + .15, np.where(Y == b - 1, -1, v))
                v = np.where(X == x, -1, np.where(X == x + 1, v + .10, v))
                self.cv.a[m] = np.where((v < 0)[..., None], arr(FLOOR[0]), shaded(v, FLOOR))[m]
                if b - a > 4:
                    for nx in (x + 4, x + wd - 4):
                        if 0 <= nx < self.w:
                            self.cv.a[min(self.h - 1, a + 2), nx] = IRON[1]
                x += wd
        self.cv.a[fl:fl + 3] *= np.array((.66, .80, .92))[:, None, None]

    def timbers(self):
        """The posts, their braces and the beam they carry."""
        L, r, fl = self.L, random.Random(8), self.L["floor"]
        for x in L["posts"]:
            im, d = self.layer()
            for s in (-1, 1):  # a brace up to the beam on each side
                for i in range(15):
                    for j in range(5):
                        d.point((x + s * (4 + i) + 0, 33 - i + j), fill=pick(TIMBER, .74 - .13 * j + (.08 if (i * 3 + j) % 7 == 0 else 0)))
            self.cv.put(im, (2, 3, .60), .6)
            im, d = self.layer()
            for y in range(12, fl + 2):
                for j in range(-4, 5):
                    g = math.sin(j * 2.1 + 1.4 * math.sin(y * .07 + x) + x) * .10 + (.10 if (y * 3 + j * 7) % 17 == 0 else 0)
                    d.point((x + j, y), fill=pick(TIMBER, (.90 if j == -4 else .62 - .055 * (j + 3)) + g if j < 4 else .10))
            for y in (31, fl - 22):  # pegs
                d.rectangle((x - 1, y, x, y + 1), fill=TIMBER[5] + (255,)); d.point((x, y + 1), fill=TIMBER[1] + (255,))
            d.rectangle((x - 5, fl - 5, x + 5, fl + 1), fill=IRON[2] + (255,)); d.line((x - 5, fl - 5, x + 5, fl - 5), fill=IRON[4] + (255,))
            d.point((x - 3, fl - 2), fill=IRON[5] + (255,)); d.point((x + 3, fl - 2), fill=IRON[5] + (255,))
            self.cv.put(im, (4, 1, .62), .7)
        X, Y = V.X, V.Y
        v = .44 + (noise(341, X, Y, 26, 2.2) - .5) * .62 + np.where(Y == 17, -.5, np.where(Y == 16, -.22, np.where(Y == 8, .3, np.where(Y == 7, -.5, 0))))
        m = Y <= 17
        self.cv.a[m] = shaded(v, TIMBER)[m]
        self.cv.shade((Y > 17) & (Y < 22) & ~m, .62)

    # ---------------------------------------------------------------- the window
    def window(self):
        x0, y0, x1, y1 = self.L["win"]
        im, d = self.layer()
        for k, v in enumerate((.95, .70, .52, .30)):  # a moulded frame, each step lit on its own side
            a, b = 5 - k, .30 + .10 * k
            d.rectangle((x0 - a, y0 - a, x1 + a, y1 + a), fill=pick(BENCH, b))
            d.line((x0 - a, y1 + a, x0 - a, y0 - a, x1 + a, y0 - a), fill=pick(BENCH, v))
        d.rectangle((x0 - 1, y0 - 1, x1 + 1, y1 + 1), fill=TIMBER[1] + (255,))
        for y, v in enumerate((.98, .82, .60, .46, .20)):  # the deep sill
            d.line((x0 - 9 + (y > 3), y1 + 4 + y, x1 + 9 - (y > 3), y1 + 4 + y), fill=pick(BENCH, v))
        for sx in (x0 - 4, x1 + 1):  # its brackets
            d.polygon([(sx, y1 + 9), (sx + 4, y1 + 9), (sx, y1 + 15)], fill=BENCH[1] + (255,)); d.line((sx, y1 + 9, sx, y1 + 14), fill=BENCH[3] + (255,))
        self.cv.put(im, (4, 4, .60), .6)
        self.cv.hole[y0:y1 + 1, x0:x1 + 1] = True
        im, d = self.layer()
        mx = (x0 + x1) // 2
        for y in (y0 + (y1 - y0) // 3, y0 + (y1 - y0) * 2 // 3 + 1):
            d.line((x0, y, x1, y), fill=BENCH[4] + (255,)); d.line((x0, y + 1, x1, y + 1), fill=BENCH[1] + (255,))
        d.rectangle((mx - 2, y0, mx + 1, y1), fill=BENCH[2] + (255,)); d.line((mx - 2, y0, mx - 2, y1), fill=BENCH[5] + (255,)); d.line((mx + 1, y0, mx + 1, y1), fill=BENCH[0] + (255,))
        self.cv.put(im, None, 0)
        im, d = self.layer()  # on the sill: a pot of herbs
        px, py = x1 - 8, y1 + 3
        for i in range(9):
            hw = 5 - i * .22
            for j in range(-int(hw + .5), int(hw + .5) + 1):
                d.point((px + j, py - 8 + i), fill=pick(COPPER[:5], .78 - .52 * (j + hw) / (2 * hw) + (.12 if i < 2 else 0) - (.3 if i == 2 else 0)))
        r = random.Random(3)
        for k in range(46):
            a, q = r.uniform(-1, 1), r.random()
            lx, ly = px + a * 7 * (1 - q * .45), py - 9 - q * 11
            col = GREEN[max(0, min(3, int(.8 + q * 1.5 - a * .9)))]
            d.line((lx, ly, lx + (1 if a > 0 else -1), ly - 1), fill=col + (255,))
        for a, b in ((-4, 15), (2, 19), (5, 14)):
            d.point((px + a, py - b), fill=(236, 168, 220, 255)); d.point((px + a + 1, py - b), fill=(196, 112, 188, 255))
        self.cv.put(im, (3, 1, .7), 0)

    def view(self, t):
        """Out of the window: the archery range on a bright afternoon, trees in the breeze."""
        x0, y0, x1, y1 = self.L["win"]
        ys = np.linspace(y0, y1 - 8, 4)
        cols = np.array([c(k) for k in ("#4c98dc", "#7cbcec", "#b4dcf0", "#f4ecc8")], np.float64)
        rgb = np.stack([np.interp(V.Y, ys, cols[:, k]) for k in range(3)], -1)
        rgb = clouds(rgb, t, 351, "#b8cce4", "#ffffff", .50, 14, y0=y0 - 6, y1=y1 - 10, cells=26, cy=9, amount=.95)
        im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).convert("RGBA")
        d = ImageDraw.Draw(im)
        w = x1 - x0
        d.polygon([(x0, y1 - 17), (x0 + w * .22, y1 - 24), (x0 + w * .46, y1 - 18), (x0 + w * .74, y1 - 26), (x1 + 1, y1 - 19), (x1 + 1, y1), (x0, y1)], fill=(134, 172, 184, 255))
        d.polygon([(x0, y1 - 14), (x0 + w * .3, y1 - 17), (x0 + w * .66, y1 - 13), (x1 + 1, y1 - 17), (x1 + 1, y1), (x0, y1)], fill=(112, 164, 124, 255))
        r = random.Random(4)
        for i in range(13):  # the far wood
            tx = x0 + i * 4 + r.randint(-1, 1)
            tr, half = broad("round", r.randint(10, 14), "2c5c48 407850 5c9858 8cbc6c", "3c2a24 6c5038", i % 3)
            im.alpha_composite(hazed(tr, "#8cb8a0", .30), (int(tx - half), y1 - 10 - tr.height))
        for y in range(y1 - 11, y1 + 1):  # the range's mown grass
            for x in range(x0, x1 + 1):
                s = (x - (x0 + x1) / 2) / (4 + (y - y1 + 13) * .8)
                g = MOSS[4] if int(math.floor(s)) % 2 else (100, 152, 82)
                d.point((x, y), fill=mixc(g, "#d8e890", .22 if (x * 7 + y * 13) % 11 == 0 else 0) + (255,))
        for bx, s in ((x0 + w * .41, 4), (x0 + w * .60, 3)):  # a butt or two down the range, a pennon by each
            by = y1 - 9 + (s - 3) * 2
            d.line((bx - s + 1, by + 3, bx - s, by + s + 3), fill=(96, 64, 44, 255)); d.line((bx + s - 1, by + 3, bx + s, by + s + 3), fill=(96, 64, 44, 255))
            for q, col in ((s, (244, 232, 192, 255)), (s - 1, (216, 68, 56, 255)), (s - 2, (250, 240, 214, 255)), (s - 3, (64, 104, 172, 255))):
                d.ellipse((bx - q, by - q, bx + q, by + q), fill=col)
            f = 1 if lc.sin(t * 2 + s * .3) > 0 else 0
            d.line((bx + 7, by + s + 1, bx + 7, by - 9), fill=(104, 76, 56, 255)); d.polygon([(bx + 8, by - 9), (bx + 13, by - 8 + f), (bx + 8, by - 5)], fill=(224, 72, 60, 255))
        for tx, hh, s, ph in ((x0 - 1, 43, 2, .1), (x1 - 2, 38, 5, .5)):  # two near trees frame it
            tr, half = broad("oak", hh, "1c4434 2c6440 4a8a48 7cb450 b8dc6c", "38221c 6a4630 9c7048", s, .11, .34, (2.0, 3.2))
            sw = swayed(tr, 1.7, t, ph)
            im.alpha_composite(sw.crop((max(0, half - int(tx)), 0, sw.width, sw.height)), (max(0, int(tx) - half), y1 + 2 - sw.height))
        self.robin(d, x0 + 7, y1, t)
        for i in range(0, 60):  # old glass: a slant of light in each pane
            for q in (12, 14, 15, 33, 35):
                gx, gy = x0 + q + 16 - i, y0 + i
                if x0 <= gx <= x1 and gy <= y1 and (i // 15) % 2 == 0:
                    im.putpixel((gx, gy), mixc(im.getpixel((gx, gy))[:3], "#ffffff", .30) + (255,))
        a = np.asarray(im.convert("RGB")).astype(np.float64)
        return a

    def robin(self, d, x, y, t):
        """On the ledge outside: looks about, bobs."""
        f = 1 if .35 < t < .62 else 0
        b = 1 if .30 < t < .34 or .62 < t < .66 or .84 < t < .87 else 0
        k = -1 if f else 1  # it faces right, then left
        put = lambda a, u, col: d.point((x + a * k, y - b - u), fill=col + (255,))
        rows = ((9, "..bbb..."), (8, ".bbkbb.."), (7, ".bboobyy"), (6, "bbooooo."), (5, "bboooo.."), (4, "bbbooo.."), (3, "bdbwow.."), (2, "ddbbww.."), (1, "d.bww..."))
        cols = {"b": (132, 96, 74), "d": (92, 66, 58), "k": (22, 16, 22), "o": (236, 112, 56), "y": (240, 196, 96), "w": (244, 228, 206)}
        for u, r in rows:
            for a, ch in enumerate(r):
                if ch != ".":
                    put(a - 3, u, cols[ch])
        for a in (0, 1):
            d.point((x + a * 2 - 1, y), fill=(112, 72, 56, 255))

    # ---------------------------------------------------------------- on the wall
    def rack(self):
        x0, x1, ya, yb = self.L["rack"]
        im, d = self.layer()
        for y in (ya, yb):
            for x in range(x0, x1 + 1):
                for j, v in enumerate((.92, .66, .50, .24)):
                    d.point((x, y + j), fill=pick(TIMBER, v + (.10 if (x * 5 + j * 11) % 23 == 0 else 0)))
            for x in (x0 + 2, x1 - 2):
                d.point((x, y + 1), fill=IRON[5] + (255,)); d.point((x, y + 2), fill=IRON[1] + (255,))
        self.cv.put(im, (2, 3, .60), .6)
        binds = (RED, BLUE, GREEN, WHITE, BLUE)
        for (x, y0, y1), wood, b in zip(self.L["bows"], ("normal", "oak", "willow", "maple", "yew") if len(self.L["bows"]) > 3 else ("oak", "maple", "yew"), binds):
            for y in (ya, yb):  # its pegs
                im, d = self.layer()
                d.rectangle((x - 3, y - 1, x - 1, y + 1), fill=PINE[3] + (255,)); d.line((x - 3, y + 1, x - 1, y + 1), fill=PINE[1] + (255,)); d.point((x - 3, y - 1), fill=PINE[5] + (255,))
                self.cv.put(im, (1, 2, .6), .6)
            self.longbow(x, y0, y1, WOODS[wood], b, {"oak": MOSS, "yew": BLUE}.get(wood, TAN))
        if self.L["recurve"]:
            self.recurve(*self.L["recurve"])

    def grip(self, d, pts, rmp):
        for i, (x, y, w) in enumerate(pts):
            for j in range(-1, w + 1):
                d.point((x + j, y), fill=PAPER[2 if j < 1 else 0] + (255,) if i % 4 == 1 else pick(rmp, .56 - .13 * (j + 1)))

    def string(self, d, x, y0, y1):
        for y in range(y0, y1 + 1):
            d.point((x, y), fill=STRING[2] + (255,))
        m = (y0 + y1) // 2
        d.line((x, m - 5, x, m + 4), fill=RED[1] + (255,))  # the serving

    def longbow(self, x, y0, y1, rmp, bind, leather):
        im, d = self.layer()
        cy, hh, mid = (y0 + y1) / 2, (y1 - y0) / 2, []
        self.string(d, x, y0 + 2, y1 - 2)
        for y in range(y0, y1 + 1):
            u = abs(y - cy) / hh
            k = 1 - u * u * (.72 + .28 * u)
            px, w = int(round(x + 8.6 * k)), 4 if u < .35 else 3 if u < .90 else 2
            for j in range(w):
                g = .16 if (y * 5 + j * 3) % 13 == 0 else -.14 if (y * 3 + j * 7) % 17 == 0 else 0
                d.point((px + j, y), fill=pick(rmp, (.94, .68, .46, .16)[j if w == 4 else j + (j == 2)] + g))
            if u < .125:
                mid.append((px, y, w))
            for q in (.44, .50, .80):  # silk bindings
                if abs(u - q) < .025:
                    for j in range(w):
                        d.point((px + j, y), fill=pick(bind, .9 - .22 * j))
        self.grip(d, mid, leather)
        for y in (y0, y1):  # horn nocks
            s = 1 if y == y0 else -1
            d.line((x - 1, y, x + 1, y), fill=PAPER[4] + (255,)); d.point((x + 1, y + s), fill=PAPER[2] + (255,)); d.point((x - 1, y - s), fill=PAPER[3] + (255,))
        self.cv.put(im, (4, 3, .58), .55)

    def recurve(self, x, y0, y1):
        im, d = self.layer()
        cy, hh, mid = (y0 + y1) / 2, (y1 - y0) / 2, []
        self.string(d, x, int(cy - hh * .82), int(cy + hh * .82))
        last = None
        for y in range(y0, y1 + 1):
            u = abs(y - cy) / hh
            k = 8 * (1 - (u / .80) ** 2) if u < .8 else 5.5 * (u - .8) / .2
            px, w = int(round(x + k)), 3
            if last is not None and abs(px - last) > 1:
                d.line((min(px, last), y, max(px, last), y), fill=WOODS["elder"][2] + (255,))
            last = px
            for j in range(w):
                d.point((px + j, y), fill=pick(WOODS["elder"], (.95, .62, .26)[j]))
            if u < .15:
                mid.append((px, y, w))
            if min(abs(u - q) for q in (.22, .52, .78)) < .03:
                for j in range(w):
                    d.point((px + j, y), fill=pick(BRASS, .95 - .25 * j))
        self.grip(d, mid, BLUE)
        self.cv.put(im, (4, 3, .58), .55)

    def quivers(self):
        for k, (x, y) in enumerate(self.L["quivers"]):
            rmp, trim = ((TAN, BRASS), (MOSS, TAN))[k]
            r = random.Random(20 + k)
            im, d = self.layer()  # its peg and strap
            d.line((x - 6, y + 10, x - 1, y - 7, x + 3, y - 8, x + 8, y + 14), fill=trim[1] + (255,), width=2)
            d.line((x - 6, y + 9, x - 1, y - 8), fill=trim[3] + (255,))
            d.rectangle((x - 1, y - 10, x + 2, y - 7), fill=PINE[2] + (255,)); d.line((x - 1, y - 10, x + 2, y - 10), fill=PINE[5] + (255,))
            self.cv.put(im, (3, 3, .60), .6)
            im, d = self.layer()
            for i, (a, b, v) in enumerate(((-5, 9, WHITE), (5, 10, BLUE if k else RED), (-2, 13, RED if k else BLUE), (2, 14, WHITE))):
                arrow_up(d, x + a * .8 + 1, y + 6, x + a * 1.1 - 1, y - b + 2, v)
            self.cv.put(im, (3, 3, .60), .6)
            im, d = self.layer()
            ln = 40
            for i in range(ln):
                cx, hw = x + i * .17, 7 - i * .045 - (0 if i < ln - 3 else (i - ln + 4) * 1.4)
                for j in range(int(-hw), int(hw) + 1):
                    u = (j + hw) / (2 * hw)
                    v = .86 - .78 * abs(u - .28) ** 1.1 + (r.random() - .5) * .10
                    col = pick(rmp, v)
                    if i < 4:  # a fleece cuff
                        col = pick(PAPER, .92 - .55 * u - (.20 if (i + j) % 3 == 0 else 0))
                    elif i in (4, 25, 33):
                        col = pick(rmp, v - .34)
                    elif i in (26, 27, 28, 29, 30, 31, 32) or i in (5, 6):  # bands
                        col = pick(trim, v + (.12 if i in (26, 5) else -.18 if i in (32, 6) else 0))
                    elif abs(j) == int(hw) - 2 and i % 2 == 0:  # stitches
                        col = STRING[1] + (255,)
                    d.point((cx + j, y + i), fill=col)
            cx = x + 15 * .17  # a tooled badge
            for b in range(-5, 6):  # a leaf, or a lozenge
                q = (5 - abs(b)) * (.62 if k else .5) + .3
                d.point((cx - q, y + 15 + b), fill=BRASS[4] + (255,)); d.point((cx + q, y + 15 + b), fill=BRASS[2] + (255,))
            d.line((cx, y + 12, cx, y + 18), fill=BRASS[3] + (255,))
            for a in (-4, 0, 4):
                d.point((x + 29 * .17 + a, y + 29), fill=(IRON[5] if k else TAN[1]) + (255,))
            self.cv.put(im, (4, 3, .55), .5)

    def extras(self):
        """On the bare stretch of wall: a bow's drawing and a hank of strings."""
        if self.L["plan"]:
            x, y = self.L["plan"]
            im, d = self.layer()
            for j in range(25):
                for i in range(31):
                    if (i > 26 and j > 24 - (i - 26)) or (i < 2 and j < 2 - i):
                        continue
                    d.point((x + i, y + j), fill=pick(PAPER, .72 - .010 * j - (.18 if j in (0, 24) else 0) + (.12 if i == 0 else 0) - (.12 if (i * 3 + j * 7) % 29 == 0 else 0)))
            ink = (108, 72, 70, 255)
            for i in range(-10, 11):
                u = abs(i) / 10
                d.point((x + 15 + i, y + 6 + 6 * u * u), fill=(148, 60, 48, 255)); d.point((x + 15 + i, y + 7 + 6 * u * u), fill=(148, 60, 48, 255) if u < .7 else ink)
            d.line((x + 5, y + 13, x + 25, y + 13), fill=ink); d.line((x + 15, y + 3, x + 15, y + 17), fill=(74, 96, 140, 255)); d.point([(x + 14, y + 4), (x + 16, y + 4)], fill=(74, 96, 140, 255))
            for j, (a, b) in enumerate(((4, 13), (4, 10), (18, 26))):
                for i in range(a, b):
                    if i % 4:
                        d.point((x + i, y + 18 + (j % 2) * 3), fill=ink)
            for a in (3, 27):
                d.rectangle((x + a, y + 1, x + a + 1, y + 2), fill=RED[2] + (255,)); d.point((x + a, y + 1), fill=RED[3] + (255,))
            self.cv.put(im, (2, 3, .60), .6)
        if self.L["hank"]:
            x, y = self.L["hank"]
            im, d = self.layer()
            for k in range(5):
                for i in range(60):
                    a = i / 60 * TAU
                    q = 2.2 + k * .8
                    d.point((x + q * math.sin(a), y + 11 - (9 + k * .6) * math.cos(a)), fill=STRING[(k + (1 if math.sin(a) < 0 else 0)) % 3] + (255,))
            d.rectangle((x - 3, y + 9, x + 3, y + 12), fill=RED[1] + (255,)); d.line((x - 3, y + 9, x + 3, y + 9), fill=RED[3] + (255,)); d.line((x - 3, y + 11, x + 3, y + 11), fill=RED[2] + (255,))
            d.rectangle((x - 1, y - 1, x + 1, y + 2), fill=PINE[3] + (255,)); d.line((x - 1, y - 1, x + 1, y - 1), fill=PINE[5] + (255,))
            self.cv.put(im, (3, 3, .60), .6)

    # ---------------------------------------------------------------- on the floor
    def log_end(self, d, x, y, s, r):
        """A log's cut end: bark, rings, a crack."""
        for j in range(-s, s + 1):
            for i in range(-s, s + 1):
                q = math.sqrt(i * i + j * j * 1.15)
                if q > s + .3:
                    continue
                if q > s - 1:
                    d.point((x + i, y + j), fill=pick(TIMBER, .62 - (i + j) / s * .30))
                else:
                    d.point((x + i, y + j), fill=pick(PINE, .66 - (i + j) / s * .12 - (.20 if int(q * 1.0 + .4) % 2 else 0)))
        a = r.random() * TAU
        for q in range(1, s - 1):
            d.point((x + math.cos(a) * q, y + math.sin(a) * q), fill=PINE[0] + (255,))

    def logs(self):
        if not self.L["logs"]:
            return
        x0, x1 = self.L["logs"]
        fl, r = self.L["floor"], random.Random(12)
        self.pool(x0 - 3, x1 + 6, fl + 1, 3)
        im, d = self.layer()
        for row, (y, a, b) in enumerate(((fl - 4, 0, 0), (fl - 12, 5, 5), (fl - 20, 14, 18))):
            x = x0 + a + 4
            while x < x1 - b:
                s = r.choice((4, 4, 5))
                self.log_end(d, x, y - (s - 4), s, r)
                x += s * 2 + 1
        self.cv.put(im, (4, 2, .50), .45)

    def pool(self, x0, x1, y, ry, k=.52):
        """The shadow something throws on the boards."""
        q = np.sqrt(((V.X - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2 + ((V.Y - y) / ry) ** 2)
        self.cv.shade((q < 1) & (V.Y >= self.L["floor"] - 1), k)
        self.cv.shade((q >= 1) & (q < 1.25) & (V.Y >= self.L["floor"] - 1), .80)

    def bench(self):
        L, r = self.L, random.Random(31)
        x0, x1, top = L["bench"]
        fl = L["floor"]
        foot = fl + 5
        X, Y = V.X, V.Y
        self.cv.shade((X > x0) & (X < x1 + 3) & (Y > top) & (Y < fl), .66)  # the dark under it
        self.pool(x0 - 2, x1 + 6, foot - 1, 4)
        shelf = fl - 1
        im, d = self.layer()  # what lies on the low shelf: billets, a hide rolled up, a basket of feathers
        x = x0 + 16
        for k in range(5 if x1 - x0 > 100 else 2):
            self.log_end(d, x, shelf - 4, 4, r); x += 9
        if x1 - x0 > 100:
            bx = x0 + 104
            for j in range(9):
                for i in range(-11 + j // 3, 12 - j // 3):
                    d.point((bx + i, shelf - 8 + j), fill=pick(STRAW, .74 - .022 * (i + 11) - (.26 if (i // 2 + j) % 2 else 0) + (.2 if j == 0 else 0)))
            for k, (a, rm) in enumerate(((124, TAN), (134, MOSS))):
                hx = x0 + a
                for q in range(5, 0, -1):
                    d.ellipse((hx - q, shelf - 1 - q * 2, hx + q, shelf - 1), fill=pick(rm, .30 + .13 * (5 - q) if q % 2 else .20))
        self.cv.put(im, None, .5)
        im, d = self.layer()
        for y, v in ((shelf, .70), (shelf + 1, .46), (shelf + 2, .18)):
            for x in range(x0 + 5, x1 - 4):
                d.point((x, y), fill=pick(BENCH[:5], v + (.12 if (x * 3 + y) % 19 == 0 else 0)))
        legs = (x0 + 3, x1 - 8) if x1 - x0 < 100 else (x0 + 3, (x0 + x1) // 2 - 3, x1 - 8)
        for lx in legs:
            for y in range(top + 6, foot + 1):
                for j in range(6):
                    d.point((lx + j, y), fill=pick(BENCH[:5], (.92, .70, .60, .52, .40, .14)[j] + (.12 if (y * 3 + j * 5) % 11 == 0 else 0)))
        self.cv.put(im, None, .5)
        im, d = self.layer()
        for y in range(top + 6, top + 13):  # the apron, two drawers in it
            for x in range(x0 + 3, x1 - 2):
                d.point((x, y), fill=pick(BENCH, .44 - .05 * (y - top - 6) + (.12 if (x + y * 5) % 17 == 0 else 0)))
        for a, b in (((.16, .44), (.56, .84)) if x1 - x0 > 100 else ((.30, .74),)):
            a, b = int(x0 + (x1 - x0) * a), int(x0 + (x1 - x0) * b)
            d.rectangle((a, top + 7, b, top + 11), fill=BENCH[2] + (255,)); d.line((a, top + 11, a, top + 7, b, top + 7), fill=BENCH[4] + (255,)); d.line((a, top + 12, b, top + 12, b, top + 8), fill=BENCH[0] + (255,))
            m = (a + b) // 2
            d.line((m - 2, top + 9, m + 2, top + 9), fill=BRASS[3] + (255,)); d.point([(m - 2, top + 10), (m + 2, top + 10)], fill=BRASS[2] + (255,)); d.line((m - 1, top + 11, m + 1, top + 11), fill=BRASS[1] + (255,))
        for y in range(top - 3, top + 6):  # the thick top, worn pale where the work is done
            for x in range(x0, x1 + 1):
                n = math.sin(x * .11 + y * 1.7 + 1.5 * math.sin(x * .031)) * .09 + (.09 if (x * 7 + y * 31) % 23 == 0 else 0)
                v = (.80 if y < top + 1 else .98 if y == top + 1 else .60 if y < top + 5 else .24) + n - (.22 if y == top - 3 else 0)
                d.point((x, y), fill=pick(BENCH, v))
        for k in range(7):  # knife cuts
            a = r.randint(x0 + 26, x1 - 30)
            d.line((a, top - 1, a + r.randint(2, 5), top - r.randint(0, 2)), fill=BENCH[2] + (255,))
        self.cv.put(im, (2, 2, .6), .5)

    def on_bench(self):
        L, r = self.L, random.Random(41)
        x0, x1, top = L["bench"]
        on = top - 1  # where things stand
        drop = (3, 1, .62)
        if L["box"]:
            x = L["box"]  # a crate of new shafts
            im, d = self.layer()
            for k in range(9):
                a, hh = x + 1 + k * 2, 14 + (k * 7) % 6
                b = a + (k - 4) * .45
                for i in range(hh):
                    q = a + (b - a) * i / hh
                    d.point((q, on - 11 - i), fill=PINE[4 if k % 3 else 3] + (255,)); d.point((q + 1, on - 11 - i), fill=PINE[1 if i % 6 else 2] + (255,))
                d.point((b, on - 11 - hh), fill=PINE[5] + (255,))
            self.cv.put(im, (4, 2, .62), .55)
            im, d = self.layer()
            for j in range(12):
                for i in range(19):
                    d.point((x + i, on - 11 + j), fill=pick(TIMBER, .74 - .012 * i - (.36 if j in (3, 7, 11) else 0) + (.18 if j in (0, 4, 8) else 0) + (.12 if (i * 3 + j) % 7 == 0 else 0)))
            for a in (0, 17):
                d.rectangle((x + a, on - 11, x + a + 1, on), fill=IRON[3] + (255,)); d.line((x + a, on - 11, x + a, on), fill=IRON[4] + (255,))
                d.point((x + a, on - 9), fill=IRON[5] + (255,)); d.point((x + a, on - 2), fill=IRON[5] + (255,))
            self.cv.put(im, drop, .5)
        # the vise, and a stave clamped in it: bark still on the near end, shaved white past the jaws
        x, (a, b) = L["vise"], L["stave"]
        im, d = self.layer()
        for j in range(12):  # the back jaw
            for i in range(14):
                d.point((x - 7 + i, on - 16 + j), fill=pick(IRON, .52 - .02 * i + (.24 if j == 0 else 0)))
        self.cv.put(im, drop, .5)
        im, d = self.layer()
        cut = x + 14
        for i in range(a, b + 1):
            y = on - 14 + int((i - a) * .03)
            th = 5 if i < cut else 4
            for j in range(th):
                if i < cut:
                    v = .80 - .17 * j + (.2 if (i * 5 + j * 3) % 7 == 0 else 0)
                    col = pick(TIMBER, v) if j < 3 else pick(PINE, .66 - .12 * j)
                else:
                    col = pick(PINE, .98 - .19 * j + (.10 if (i + j * 5) % 13 == 0 else -.14 if (i * 3 + j) % 19 == 0 else 0))
                d.point((i, y + j), fill=col)
        for j in range(5):
            d.point((a, on - 14 + j), fill=PINE[4 if j % 2 else 2] + (255,))
        curl(d, cut - 1, on - 14, 0); curl(d, cut + 2, on - 15, 3)
        self.cv.put(im, (3, 4, .60), .5)
        im, d = self.layer()
        for j in range(19):  # the front jaw and its screw
            for i in range(11):
                d.point((x - 6 + i, on - 12 + j), fill=pick(IRON, .74 - .045 * i + (.22 if j == 0 else 0) - (.3 if j in (6, 18) else 0)))
        for i in range(5):
            d.line((x - 2 + i, on + 1, x - 2 + i, on + 14), fill=pick(IRON, .92 - .2 * i))
        for j in range(3, 15, 2):
            d.line((x - 2, on + j, x + 2, on + j), fill=IRON[1] + (255,))
        d.line((x - 8, on + 12, x + 8, on + 11), fill=IRON[4] + (255,)); d.line((x - 8, on + 13, x + 8, on + 12), fill=IRON[2] + (255,))
        d.rectangle((x - 9, on + 11, x - 8, on + 14), fill=IRON[5] + (255,)); d.rectangle((x + 8, on + 10, x + 9, on + 13), fill=IRON[4] + (255,))
        self.cv.put(im, drop, .5)
        if L["knife"]:  # the drawknife: a bright edge between two turned handles
            x = L["knife"]
            im, d = self.layer()
            d.line((x - 8, on - 1, x + 8, on - 1), fill=IRON[3] + (255,)); d.line((x - 8, on, x + 8, on), fill=IRON[5] + (255,)); d.line((x - 7, on + 1, x + 7, on + 1), fill=IRON[4] + (255,))
            for s in (-1, 1):
                d.line((x + s * 9, on - 1, x + s * 9, on + 1), fill=IRON[2] + (255,))
                for k in range(5):
                    d.line((x + s * (10 + k), on - 2, x + s * (10 + k), on), fill=pick(TAN, (.8, .6, .9, .7, .5)[k])); d.point((x + s * (10 + k), on + 1), fill=TAN[1] + (255,))
            self.cv.put(im, (1, 1, .6), .6)
            x = L["shave"]  # the spokeshave
            im, d = self.layer()
            d.line((x - 7, on - 1, x + 7, on - 1), fill=PINE[4] + (255,)); d.line((x - 7, on, x + 7, on), fill=PINE[1] + (255,)); d.point([(x - 7, on - 2), (x + 7, on - 2)], fill=PINE[3] + (255,))
            d.rectangle((x - 2, on - 3, x + 2, on), fill=IRON[3] + (255,)); d.line((x - 2, on - 3, x + 2, on - 3), fill=IRON[5] + (255,)); d.point((x, on - 1), fill=BRASS[3] + (255,))
            self.cv.put(im, (1, 1, .6), .6)
        im, d = self.layer()  # shavings heaped by the work
        s0 = cut + 2
        for k in range(9 if L["knife"] else 4):
            curl(d, s0 - 7 + (k * 4) % 8 + (22 if k > 6 and L["knife"] else 0), top + r.randint(-2, 1), k % 4, k % 3 == 0)
        self.cv.put(im, (1, 1, .7), .7)
        self.jar(L["jar"], on)
        self.jig(L["jig"], on)
        self.glue(L["pot"], on)

    def jar(self, x, on):
        im, d = self.layer()
        for a, h, v in ((-5, 15, WHITE), (4, 16, BLUE), (-2, 19, RED), (6, 12, WHITE), (1, 20, GOLD), (-1, 14, WHITE)):
            plume(d, x + a * .35, on - 7, .5 - a * .020, h, 5, v, 4)
        self.cv.put(im, (4, 2, .62), .55)
        im, d = self.layer()
        for j in range(12):
            for i in range(-5, 6):
                if (j == 0 and abs(i) > 4) or (j == 11 and abs(i) > 4):
                    continue
                base = "#3c6478" if j > 2 else "#5c8ca0"
                k = .9 if i == -3 else .55 if i in (-4, 4) else .25 if j == 11 else .05
                col = mixc(base, "#e8fcff", k)
                if j > 2 and abs(i) < 3 and (i + j // 3) % 2 == 0:  # quills through the glass
                    col = mixc(col, "#fff0d0", .45)
                d.point((x + i, on - 11 + j), fill=col + (255,))
        d.line((x - 5, on - 11, x + 5, on - 11), fill=(208, 240, 244, 255)); d.line((x - 5, on - 9, x + 5, on - 9), fill=STRING[1] + (255,)); d.point((x + 2, on - 8), fill=STRING[2] + (255,))
        self.cv.put(im, (3, 1, .62), .5)

    def jig(self, x, on):
        """The fletching jig: an arrow stood in its clamp, two feathers on and the third held to the glue."""
        im, d = self.layer()
        for i in range(-6, 7):
            for j in range(3):
                d.point((x + i, on - 2 + j), fill=pick(BENCH, .74 - .2 * j - .02 * i))
        d.line((x - 4, on - 3, x - 4, on - 25), fill=IRON[4] + (255,)); d.line((x - 3, on - 3, x - 3, on - 25), fill=IRON[2] + (255,))
        d.line((x - 4, on - 25, x + 1, on - 25), fill=IRON[4] + (255,)); d.line((x - 4, on - 7, x + 1, on - 7), fill=IRON[3] + (255,))
        d.line((x, on - 3, x, on - 33), fill=PINE[4] + (255,)); d.line((x + 1, on - 3, x + 1, on - 32), fill=PINE[2] + (255,))
        for i in range(12):
            hw = min(4, 1 + i // 2) if i < 9 else 5 - (i - 7)
            for o in range(1, hw + 1):
                d.point((x - o, on - 30 + i), fill=pick(WHITE, .92 - (.24 if (i + o) % 4 == 0 else 0))); d.point((x + 1 + o, on - 30 + i), fill=pick(RED, .70 - (.24 if (i + o) % 4 == 0 else 0)))
        d.point([(x, on - 34), (x + 1, on - 34)], fill=(52, 32, 36, 255))
        d.rectangle((x + 5, on - 24, x + 7, on - 20), fill=BRASS[2] + (255,)); d.line((x + 5, on - 24, x + 5, on - 20), fill=BRASS[4] + (255,)); d.line((x + 4, on - 22, x + 8, on - 22), fill=BRASS[3] + (255,))
        d.rectangle((x - 6, on - 17, x - 3, on - 14), fill=BRASS[2] + (255,)); d.line((x - 6, on - 17, x - 3, on - 17), fill=BRASS[4] + (255,))
        self.cv.put(im, (4, 2, .62), .5)

    def glue(self, x, on):
        """The brazier (its coals glow: coals()) with the copper glue pot on it."""
        im, d = self.layer()
        for s in (-1, 1):
            d.line((x + s * 7, on - 5, x + s * 9, on + 1), fill=IRON[3 if s < 0 else 1] + (255,))
        for j in range(7):
            hw = 9 - (0, 0, 0, 1, 2, 4, 6)[j]
            for i in range(-hw, hw + 1):
                d.point((x + i, on - 8 + j), fill=pick(IRON, .60 - .030 * (i + hw) + (.28 if j == 0 else 0) - .04 * j))
        self.cv.put(im, (3, 2, .6), .5)
        im, d = self.layer()
        for j in range(12):
            hw = (6, 5, 5, 6, 6, 7, 7, 7, 7, 6, 6, 5)[j]
            for i in range(-hw, hw + 1):
                u = (i + hw) / (2 * hw)
                d.point((x + i, on - 22 + j), fill=pick(COPPER, .82 - .80 * abs(u - .26) - (.18 if j in (1, 2) else 0) + (.16 if j == 5 and i < 0 else 0)))
        d.ellipse((x - 6, on - 24, x + 6, on - 20), fill=COPPER[4] + (255,)); d.ellipse((x - 5, on - 23, x + 5, on - 21), fill=(150, 84, 24, 255)); d.line((x - 3, on - 22, x + 1, on - 22), fill=(236, 176, 72, 255))
        d.arc((x - 10, on - 20, x - 5, on - 13), 80, 280, fill=COPPER[4] + (255,)); d.arc((x + 5, on - 20, x + 10, on - 13), 260, 100, fill=COPPER[1] + (255,))
        d.line((x + 2, on - 23, x + 8, on - 33), fill=PINE[2] + (255,), width=2); d.line((x + 2, on - 23, x + 7, on - 33), fill=PINE[4] + (255,)); d.point((x + 8, on - 34), fill=PINE[5] + (255,))
        d.line((x + 1, on - 23, x + 3, on - 23), fill=(255, 220, 130, 255))
        self.cv.put(im, (4, 3, .58), .5)

    def target(self):
        x, y, R = self.L["target"]
        fl = self.L["floor"]
        if self.L["stand"]:
            self.pool(x - 20, x + 24, fl + 3, 4)
            im, d = self.layer()  # the easel
            for a, b, w in (((x + 2, y - 27), (x + 7, fl), 3), ((x - 3, y - 28), (x - 15, fl + 4), 4), ((x + 4, y - 28), (x + 17, fl + 4), 4)):
                n = b[1] - a[1]
                limbs(d, [(a[0] + (b[0] - a[0]) * i / n, a[1] + i) for i in range(n + 1)], [w] * (n + 1), TIMBER, w)
            for j, v in enumerate((.94, .66, .46, .2)):
                d.line((x - 15, y + 17 + j, x + 17, y + 17 + j), fill=pick(TIMBER, v))
            for j in range(4):
                d.line((x - 3, y - 24 + j, x + 4, y - 24 + j), fill=STRING[2 if j % 2 == 0 else 0] + (255,))
            self.cv.put(im, (4, 2, .58), .5)
        else:
            im, d = self.layer()
            d.line((x - 9, y - R + 2, x, y - R - 8, x + 9, y - R + 2), fill=STRING[2] + (255,)); d.line((x - 9, y - R + 3, x, y - R - 7, x + 9, y - R + 3), fill=STRING[0] + (255,))
            d.rectangle((x - 1, y - R - 10, x + 1, y - R - 7), fill=IRON[4] + (255,))
            self.cv.put(im, (2, 3, .6), .6)
        im, d = self.layer()
        for j in range(-R - 1, R + 2):  # its straw edge, seen from the left
            for i in range(-R, R + 5):
                q = math.sqrt((i - 3) ** 2 + j * j)
                if q <= R + .4:
                    d.point((x + i, y + j), fill=pick(STRAW, .34 - .010 * i + (.24 if (i + j * 2) % 3 == 0 else 0)))
        rings = ((2.9, GOLD), (5.9, RED), (8.9, BLUE), (11.9, WHITE), (14.9, RED), (99, STRAW))
        for j in range(-R - 1, R + 2):
            for i in range(-R - 1, R + 2):
                q = math.sqrt(i * i + j * j)
                if q > R + .4:
                    continue
                rm = next(m for lim, m in rings if q < lim)
                v = .80 - (i + j) / R * .14 - (.10 if int(q) % 2 else 0)  # coil by coil
                if int(math.atan2(j, i) / TAU * 40 + q * .25) % 4 == 0:
                    v -= .09
                d.point((x + i, y + j), fill=pick(rm, v))
        r = random.Random(6)
        for _ in range(9):  # old holes
            a, q = r.random() * TAU, r.uniform(2, 13)
            d.point((x + math.cos(a) * q, y + math.sin(a) * q), fill=(70, 40, 44, 255))
        self.cv.put(im, (5, 4, .52), .45)
        for ax, ay, dx, dy, v in ((0, -1, -12, -8, WHITE), (7, -6, -6, -13, GOLD)):
            im, d = self.layer()
            px, py = x + ax, y + ay
            ln = math.hypot(dx, dy)
            for i in range(int(ln) + 1):
                q = i / ln
                d.point((px + dx * q, py + dy * q), fill=PINE[4] + (255,)); d.point((px + dx * q, py + dy * q + 1), fill=PINE[1] + (255,))
            for i in range(6):
                q = 1 - (i + 1) / ln
                for o in (-2, -1, 1, 2):
                    if i and (abs(o) == 1 or i < 5):
                        d.point((px + dx * q - dy / ln * o, py + dy * q + dx / ln * o), fill=pick(v, .85 if o > 0 else .5))
            self.cv.put(im, (2, 4, .74), .66)

    def staves(self):
        if not self.L["staves"]:
            return
        x0, x1 = self.L["staves"]
        fl = self.L["floor"]
        self.pool(x0 - 4, x1 + 8, fl + 2, 4)
        for k, (a, b, hh, w, rm) in enumerate(((2, 14, 84, 3, TIMBER), (14, 20, 76, 3, PINE), (6, 9, 80, 4, TIMBER), (18, 15, 88, 3, TIMBER), (10, 19, 70, 3, PINE), (0, 6, 74, 3, PINE), (21, 25, 66, 4, TIMBER))):
            im, d = self.layer()
            foot = fl + (k % 3) + 1
            limbs(d, [(x0 + b + (a - b) * i / hh + .8 * math.sin(i * .05 + k * 2), foot - hh + i) for i in range(hh + 1)], [w] * (hh + 1), rm, k * 3)
            top = x0 + b + .8 * math.sin(k * 2)
            d.line((top - 1, foot - hh, top + 1, foot - hh), fill=PINE[5] + (255,)); d.line((top - 1, foot - hh - 1, top, foot - hh - 1), fill=PINE[3] + (255,))
            self.cv.put(im, (3, 2, .62), .5)
        im, d = self.layer()
        for j in range(4):
            d.line((x0 - 1, fl - 28 + j, x0 + 24, fl - 30 + j), fill=STRING[(2, 0, 2, 0)[j]] + (255,))
        d.line((x0 + 8, fl - 26, x0 + 5, fl - 19), fill=STRING[2] + (255,)); d.line((x0 + 9, fl - 26, x0 + 11, fl - 18), fill=STRING[1] + (255,))
        self.cv.put(im, (1, 1, .7), .5)

    def barrel(self):
        x, foot, hw0, hh = self.L["barrel"]
        r = random.Random(52)
        self.pool(x - hw0 - 3, x + hw0 + 8, foot, 4)
        top = foot - hh
        im, d = self.layer()
        for j in range(hh + 1):
            q = j / hh
            hw = hw0 + 2.2 * (1 - (2 * q - 1) ** 2)
            for i in range(-int(hw + .5), int(hw + .5) + 1):
                u = i / hw
                bow = int(2.2 * math.sqrt(max(0, 1 - u * u)))  # hoops curve round it
                s = u * (1 - .12 * u * u) * 4.2 + 50.5
                v = .86 - .60 * abs(u + .42) ** 1.2 + (.10 if (j * 3 + int(s) * 7) % 13 == 0 else 0) - (.30 if s % 1 < .16 else 0)
                col = pick(BENCH[:5], v)
                jj = j - bow
                if jj in (4, 5, 6, hh - 9, hh - 8, hh - 7):
                    col = pick(IRON, .84 - .62 * abs(u + .42) - (.24 if jj in (6, hh - 7) else 0) + (.2 if int(s) % 2 and s % 1 > .8 and jj in (5, hh - 8) else 0))
                if j - bow <= hh - 2:
                    d.point((x + i, top + j), fill=col)
        d.ellipse((x - hw0, top - 3, x + hw0, top + 3), fill=BENCH[4] + (255,)); d.ellipse((x - hw0 + 1, top - 2, x + hw0 - 1, top + 2), fill=(38, 22, 26, 255))
        self.cv.put(im, (4, 1, .55), .45)
        im, d = self.layer()
        vanes = (RED, WHITE, BLUE, WHITE, GOLD, WHITE, RED)
        for a in (0, 2, 4, 6, 1, 3, 5):  # back row first
            sx = x - hw0 + 4 + a * (2 * hw0 - 8) / 6
            arrow_up(d, sx, top + (1 if a % 2 else -1), sx + (a - 3) * 1.5, top - (19 if a % 2 else 29) - (a * 5) % 3, vanes[a], 8, 2)
        self.cv.put(im, (4, 2, .6), .62)
        im, d = self.layer()  # the near rim over their feet
        d.arc((x - hw0, top - 3, x + hw0, top + 3), 5, 175, fill=BENCH[4] + (255,))
        self.cv.put(im, None, 0)

    def litter(self):
        """Shavings, a dropped feather or two and chips on the boards."""
        L, r = self.L, random.Random(61)
        fl, w, h = L["floor"], self.w, self.h
        x0, x1, _ = L["bench"]
        im, d = self.layer()
        for _ in range(34 if w > h else 20):
            q = r.gauss(0, 1)
            x, y = int((x0 * .72 + x1 * .28) + q * (x1 - x0) * .42), int(fl + 5 + r.random() ** .8 * (h - fl - 9))
            curl(d, x, y, r.randint(0, 3), r.random() < .5)
        for _ in range(w // 5):
            x, y = r.randint(8, w - 8), r.randint(fl + 3, h - 3)
            d.line((x, y, x + r.randint(0, 2), y), fill=PINE[r.choice((1, 2, 3))] + (255,))
        for x, y, a, v in (((262, 142, .22, WHITE), (118, 146, .27, RED), (346, 140, .24, BLUE)) if w > h else ((30, 246, .22, WHITE), (112, 250, .27, RED))):
            plume(d, x, y, a, 13, 5, v, 3)
        self.cv.put(im, (1, 1, .62), .75)

    # ---------------------------------------------------------------- what moves
    def feathers(self, cv, t):
        """Goose feathers drying on a cord, swaying; one slips loose and rocks down to the floor."""
        x0, x1, y, n = self.L["line"]
        fl = self.L["floor"]
        sag = lambda x: y + 4 * math.sin(math.pi * (x - x0) / (x1 - x0))
        im, d = self.layer()
        for x in range(x0, x1 + 1):
            d.point((x, sag(x)), fill=STRING[2 if x % 3 else 1] + (255,)); d.point((x, sag(x) + 1), fill=STRING[0] + (255,))
        for x in (x0, x1):
            d.rectangle((x - 1, y - 2, x + 1, y + 2), fill=IRON[4] + (255,)); d.point((x + 1, y + 2), fill=IRON[1] + (255,))
        cv.put(im, (2, 3, .66), .66)
        loose = n * 2 // 3
        step = (x1 - x0 - 14) / (n - 1)
        cols = (WHITE, RED, WHITE, BLUE, WHITE, GOLD, WHITE)
        for k in range(n):
            fx = x0 + 7 + k * step
            fy = sag(fx) + 1
            im, d = self.layer()
            if k != loose or t >= .84:
                a = .022 * math.sin(TAU * t + k * .8) + .009 * math.sin(TAU * t * 2 + k)
                plume(d, fx, fy, a, 17 + (k * 5) % 4, 6, cols[k % 7], 3)
            if k == loose:
                im = self.faded(im, (t - .84) / .12)
                d = ImageDraw.Draw(im)
            d.rectangle((fx - 1, fy - 2, fx, fy + 2), fill=PINE[3] + (255,)); d.line((fx, fy - 1, fx, fy + 2), fill=PINE[1] + (255,)); d.point((fx - 1, fy - 2), fill=PINE[5] + (255,))
            cv.put(im, (2, 3, .66), .62)
        if t < .84:  # it lies a moment on the boards, then is gone
            q = min(1, t / .70)
            fx = x0 + 7 + loose * step + 9 * math.sin(TAU * q * 2) * min(1, q * 4) - 4 * q
            fy = sag(x0 + 7 + loose * step) + 3 + q * (fl - y - 2)
            im, d = self.layer()
            a = .15 * math.sin(TAU * (q * 2 + .22)) * min(1, q * 4)
            a += (.21 - a) * smooth(.88, 1, q)
            plume(d, fx, fy, a, 17, 6, cols[loose % 7], 3)
            k = int(5 * (1 - smooth(.8, 1, q)))
            cv.put(self.faded(im, (.84 - t) / .10), (k, k + 1, .72), .7)

    def faded(self, im, k):
        """k of its pixels, in the dither's order."""
        if k >= 1:
            return im
        a = np.asarray(im).copy()
        a[V.dither[..., 0] + .5 >= max(0, k)] = 0
        return Image.fromarray(a, "RGBA")

    def lamp(self, cv, t):
        """The lantern on its chain, swinging from the beam."""
        hx, hy = self.L["lantern"]
        s = math.sin(TAU * t)
        x, y = hx + 2.4 * s, hy + 16
        im, d = self.layer()
        d.rectangle((hx - 2, hy, hx + 1, hy + 2), fill=IRON[4] + (255,)); d.point((hx + 1, hy + 2), fill=IRON[1] + (255,))
        for i in range(2, 13):
            d.point((hx + 2.4 * s * i / 16, hy + i), fill=IRON[4 if i % 3 else 2] + (255,))
        x = int(round(x))
        d.arc((x - 2, y - 5, x + 2, y - 1), 0, 360, fill=BRASS[3] + (255,))
        for j, hw in enumerate((1, 3, 5, 6)):  # the hood
            for i in range(-hw, hw + 1):
                d.point((x + i, y - 1 + j), fill=pick(BRASS, .62 - .05 * (i + hw) + (.2 if j == 3 else 0)))
        for j, v in enumerate((.9, .5, .3)):  # the foot
            d.line((x - 6 + j, y + 14 + j, x + 6 - j, y + 14 + j), fill=pick(BRASS, v))
        for i in (-5, 5):
            d.line((x + i, y + 3, x + i, y + 13), fill=BRASS[3 if i < 0 else 1] + (255,))
        cv.put(im, (5, 5, .72), .6)
        im, d = self.layer()
        d.rectangle((x - 4, y + 3, x + 4, y + 13), fill=(255, 176, 74, 255)); d.rectangle((x - 3, y + 5, x + 3, y + 12), fill=(255, 204, 104, 255))
        f = 1 if math.sin(TAU * t * 5) > .2 else 0
        g = 1 if math.sin(TAU * (t * 3 + .3)) > .4 else 0
        d.ellipse((x - 2, y + 6 - f, x + 2, y + 12), fill=(255, 240, 176, 255)); d.line((x + g, y + 4 - f, x, y + 10), fill=(255, 252, 226, 255)); d.point((x, y + 12), fill=(236, 132, 60, 255))
        cv.put(im, None, 0, .95)
        im, d = self.layer()
        d.line((x, y + 3, x, y + 4), fill=BRASS[1] + (255,)); d.line((x - 4, y + 8, x - 4, y + 8), fill=BRASS[2] + (255,))
        cv.put(im, None, 0)
        return x, y + 8

    def coals(self, cv, t):
        """The coals breathing under the pot."""
        x, on = self.L["pot"], self.L["bench"][2] - 1
        im, d = self.layer()
        for i in range(-8, 9):
            for j in range(3 if abs(i) < 7 else 2):
                q = math.sin(TAU * (t * (1 + (i * 5 + j * 3) % 3) + (i * .37 + j * .61) % 1))
                d.point((x + i, on - 10 + j), fill=(((150, 40, 30), (222, 82, 34), (255, 148, 52), (255, 220, 120))[int(max(0, min(3, 1.7 + 1.3 * q - .4 * (i % 3 == 0))))]) + (255,))
        cv.put(im, None, 0, .95)
        im, d = self.layer()
        for i, ph in ((-7, 0), (-4, .4), (0, .7), (5, .2), (8, .55)):  # little tongues up the pot's sides
            k = math.sin(TAU * (t * 4 + ph))
            if k > -.1:
                hh = 1 + int(2.4 * k)
                d.line((x + i, on - 11, x + i, on - 10 - hh), fill=(255, 150, 54, 255)); d.point((x + i, on - 11), fill=(255, 226, 130, 255))
        cv.put(im, None, 0, .9)

    # ---------------------------------------------------------------- light
    def frame(self, t):
        L, X, Y = self.L, V.X, V.Y
        x0, y0, x1, y1 = L["win"]
        fl = L["floor"]
        cv = self.cv.copy()
        self.feathers(cv, t)
        self.coals(cv, t)
        lx, ly = self.lamp(cv, t)
        k = np.clip((Y - y0) / (fl - y0), 0, 1)
        breath = 1 + .07 * math.sin(TAU * t)
        # where the sun lands: the window's panes thrown on the boards
        px, py, pw, ph = L["patch"]
        v = (Y - py) / ph
        u = (X - px - v * 24) / (pw * (1 + .16 * v))
        inside = np.clip(np.minimum(np.minimum(u, 1 - u) * pw / 1.6, np.minimum(v, 1 - v) * ph / 1.4), 0, 1)
        bars = np.clip(np.minimum(np.abs(u - .5) * pw / 1.6 - .9, np.minimum(np.abs(v - .32), np.abs(v - .66)) * ph / .6 - .8), 0, 1)
        patch = inside * (.10 + .90 * bars) * breath
        ell = lambda x, y, rx, ry: np.clip(1 - np.sqrt(((X - x) / rx) ** 2 + ((Y - y) / ry) ** 2), 0, 1) ** 2
        f = 1 + .07 * math.sin(TAU * t * 3) + .05 * math.sin(TAU * t * 7 + 1)
        g = 1 + .04 * math.sin(TAU * t * 2 + 1) + .03 * math.sin(TAU * t * 5)
        cx, on, wide = L["pot"], L["bench"][2], self.w > self.h
        light = np.zeros((self.h, self.w, 3)) + np.array((.68, .62, .70))
        z = 1 if wide else .62
        for m, col, q in ((patch, SUN, 1.6), (ell((x0 + x1) / 2, (y0 + y1) / 2, 210 * z, 120), SUN, .62), (ell(px + pw * .7, py + 8, 120 * z, 62), SUN, .55 * breath),
                          (ell(lx, ly, 120 * z, 96), LAMP, .86 * g), (ell(cx, on - 9, 88 * z, 60), COAL, .78 * f)):
            light = light + (m * q)[..., None] * np.array(col)
        a = cv.a
        em = cv.em[..., None]
        rgb = a * light * (1 - em) + a * 1.1 * em
        view = self.view(t)
        rgb = np.where(cv.hole[..., None], view * 1.04, rgb)
        src = np.where(cv.hole[..., None], view * .40, a * em)
        src = Image.fromarray(np.clip(src, 0, 255).astype(np.uint8))
        for r, q in ((2, .40), (7, .75)):
            rgb = rgb + np.asarray(src.filter(ImageFilter.GaussianBlur(r))).astype(np.float64) * q * np.where(cv.hole[..., None], .15, 1 - em * .7)
        # the shafts in the air, one a casement, smoke-thin and drifting
        haze = .72 + .56 * flow(361, t, 20, 6, 16, 22, 2)
        for a0, b0, ph0 in ((x0, (x0 + x1) / 2 - 2, 0), ((x0 + x1) / 2 + 2, x1, .45)):
            lo, hi = a0 + L["lean"] * k, b0 + (L["lean"] + 4) * k
            e = np.clip(np.minimum(X - lo, hi - X) / 5, 0, 1)
            s = smooth(0, 1, e) * (Y >= y0) * (.9 + .10 * math.sin(TAU * (t + ph0))) * (1.0 - .45 * k) * np.clip((py + ph * .7 - Y) / 14, 0, 1)
            s = s * np.where(cv.hole, .25, 1)
            rgb = rgb + (s * haze * 112)[..., None] * np.array((1.0, .76, .42))
        out = Image.fromarray((np.clip(np.floor(np.clip(rgb, 0, 255) / 255 * LEVELS + V.dither + .5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8))
        self.air(out, t)
        return out

    def air(self, out, t):
        """Steam off the glue, sparks, and dust where the sun crosses it."""
        L = self.L
        x0, y0, x1, y1 = L["win"]
        x, on, fl = L["pot"], L["bench"][2], L["floor"]
        st = Image.new("RGBA", out.size)
        d = ImageDraw.Draw(st)
        for j in range(9):
            p = (t + j / 9) % 1
            sx, sy, rr = x - 1 + (1.5 + 4 * p) * math.sin(TAU * (p * 1.2 - t + j * .35)), on - 25 - p * 34, 1.2 + p * 3.4
            d.ellipse((sx - rr, sy - rr, sx + rr, sy + rr), fill=(240, 228, 220, int(150 * (1 - p) * min(1, p * 6))))
        out.paste(st, (0, 0), st)
        d = ImageDraw.Draw(out)
        for j in range(4):
            p = (t * 2 + j * .29) % 1
            if p < .7:
                d.point((x - 7 + j * 5 + 3 * math.sin(TAU * p + j), on - 11 - p * 24), fill=(255, 206, 110) if p < .35 else (232, 112, 48))
        for dx, q, sp, ph in self.dust:
            y = 20 + ((q + t * sp) % 1) * (fl - 12)
            xx = dx + 3 * math.sin(TAU * (t + ph))
            k = (y - y0) / (fl - y0)
            if 0 < k < 1.1 and x0 + L["lean"] * k < xx < x1 + L["lean"] * k and xx < self.w and y < self.h and not (y < y1 + 4 and xx < x1 + 4):
                b = math.sin(TAU * (t * 3 + ph))
                if b > -.3:
                    d.point((xx, y), fill=(255, 250, 220) if b > .5 else (240, 208, 150))


def frames(tall=False):
    """The loop's N frames, edges feathered."""
    lay = TALL if tall else WIDE
    V.use(1, lay["size"][0], lay["size"][1], 0, 0)
    try:
        s = Shop(lay)
        return [feather(s.frame(i / N)) for i in range(N)]
    finally:
        V.use()
