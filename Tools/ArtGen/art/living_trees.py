"""Woodcutting's trees behind the node list: each one's own place (a cabin at sunrise, a dusk lake, a chapel...), shown
while you chop it (SkillPanel). 432x150, lit per pixel by its own light and ordered-dithered (15 levels), a 4 s loop:
one clear light, one landmark, one thing that moves. mockups/tree-scenes-fancy has the pictures the owner picked.
backdrops.py writes each as a still (Art/TreeBackdrops/<tree>, frame STILL) and as the loop played with living light on
(BackdropFx "woodcutting_living_<tree>", SkillPanel.LivingSpots), with their blurs. The kit is living_trees_kit.py.
The birch's and the silverbark's trunks stay under their leaves (the owner's rule).
A new tree needs a scene here, in SCENES (CONTENT_RULES.md)."""

from .living_trees_kit import *  # noqa: F401,F403
from .living_trees_kit import _new

OAKB, YEWB = "2c1c18 4a3022 6e4a30 946844 b88a58", "2c1614 502820 7c4030 a86048"
LEAF = {"normal": "1c4428 2c6434 44863c 6cac48 a4d468", "birch": "3c6c2c 5c942f 88bc40 b8dc60 e8f890", "oak": "1c3c24 2c5a2c 48802f 78a43c b4cc58",
        "royal": "34401c 5c6420 94902c d0b83c fce878", "willow": "38502c 547434 7c9840 a8bc54 d4dc80", "silver": "24406c 3c6498 6496c8 9ccaec e0f6ff",
        "maple": "6c2018 a03820 d05a28 f08c3c ffc860", "yew": "0c2c24 184434 286044 448058 74a878", "old": "0a241c 14382a 1f5038 347050 58986c",
        "iron": "1c2834 34485a 566e84 8ca8bc d8ecf8", "elder": "3c2468 5c3890 8854bc b888e0 ecccff",
        "hickory": "7c4c18 b47c20 e0a830 f8d458 fff4a8", "mahogany": "143c24 20602c 3c8c38 78bc48 c8ec78", "ebony": "20241c 34401f 54602c 848438 c8a850"}
BIRCHB, SILVERB = "6c6870 a8a4a8 dcd8d4 f8f6f0", "44547c 7c90b8 b8cce8 f0f8ff"
IRONB, ELDERB = "20242c 3a424e 606c7a 98a4b0", "1c1630 32264a 524070 7c64a0"
REDB, EBONYB = "3c1418 6c2420 a04430 cc7048 f0a474", "14101c 241c2c 3c3040 5c4c58 8c747c"
WARM, GOLD = (1.0, .72, .40), (1.0, .84, .5)


def woods(p, rng, make, base, h, step, col, k, lit=.3, x0=-6, x1=W + 6, skip=None):
    """A line of far trees sunk in the haze."""
    x = x0
    while x < x1:
        if not (skip and skip[0] < x < skip[1]):
            tr = make(rng.randint(*h) // 3 * 3, rng.randint(1, 4))
            p.tree((hazed(tr[0], col, k), tr[1]), x, base + rng.randint(-1, 2), lit, rng.random() < .5)
        x += rng.randint(int(step * .7), int(step * 1.3))


def birds(d, t, n, x0, y0, col, speed=1, span=150):
    for i in range(n):
        q = (t * speed + i * .06) % 1
        x, y = x0 + q * span + (i * 13) % 31, y0 + (i * 7) % 11 + 3 * sin(q * 2 + i * .3)
        f = 1 if sin(t * 8 + i * .37) > 0 else -1
        a = min(1, q * 8, (1 - q) * 8)
        if a > .4:
            d.line((x - 2, y - f, x, y), fill=col)
            d.line((x, y, x + 2, y - f), fill=col)


def falling(d, t, n, cols, seed, y1=140, drift=26, big=True):
    r = random.Random(seed)
    for _ in range(n):
        x0, ph, col, sp = r.uniform(-20, W), r.random(), c(r.choice(cols)), r.choice((1, 1, 2))
        q = (t * sp + ph) % 1
        x, y = x0 + drift * q + 7 * sin(q * 2 + ph), -4 + q * (y1 + 4)
        s = sin(q * 5 + ph)
        d.line((x, y, x + (1 if big or s > 0 else 0), y + (1 if s > .3 else 0)), fill=col)


def fireflies(img_d, t, n, box, col, seed, glow=None):
    r = random.Random(seed)
    for _ in range(n):
        x, y, ph = r.uniform(box[0], box[2]), r.uniform(box[1], box[3]), r.random()
        b = .5 + .5 * sin(t * 2 + ph)
        if b > .3:
            x, y = x + 7 * sin(t + ph), y + 4 * sin(t * 2 + ph)
            img_d.point((x, y), fill=c(col))
            if b > .7:
                for a, e in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    img_d.point((x + a, y + e), fill=glow or mixc(col, "#203028", .5))


def flowers(p, rng, n, y0, y1, cols, lit=1.0, keep=None):
    for _ in range(n):
        x, y, col = rng.randint(0, W), rng.randint(y0, y1), rng.choice(cols)
        if keep and keep(x, y):
            continue
        p.line([(x, y), (x, y - 2)], "#3c6a30", 0, lit)
        p.rect(x, y - 3, x + (y > (y0 + y1) / 2), y - 2, col, 0, lit)


def lantern_glow(t, ph=0.0):
    return 1 + .10 * sin(t * 3 + ph) + .06 * sin(t * 7 + ph * 3)


# ================================================================== 1
class Normal(Scene):
    """The woodcutter's clearing on a golden morning: a cabin with its fire lit, stacked logs, an axe left in the block."""
    amb = (.80, .78, .74)

    def build(self, p):
        r = self.rng
        ground(p, ridge(3, 78, (10, 10), (30, 3)), "#7c9c78", "#b0c484", 3, lit=.1, haze=("#f4e0a8", .5))
        mk = lambda h, s: broad("round", h, LEAF["normal"], OAKB, s, .09, dab=(1.6, 2.4))
        woods(p, r, mk, 98, (36, 50), 17, "#d8d49c", .52)
        woods(p, r, mk, 107, (48, 66), 27, "#a8bc80", .26, .5, skip=(238, 352))
        ground(p, ridge(5, 107, (12, 4), (50, 1)), "#3c6c2c", "#94bc48", 5, "#cce068", tex=(70, 5))
        for y in range(112, H):  # the path to the door
            k = (y - 112) / 38
            x, w = 268 - 60 * k * k - 6 * math.sin(k * 5), 4 + 26 * k
            p.line([(x - w, y), (x + w, y)], "#a88454" if y % 3 else "#987448")
            p.line([(x - w, y), (x - w + 2, y)], "#6c5034")
            for _ in range(2):
                p.dot(x + r.uniform(-w, w), y, r.choice(("#c4a070", "#84643c")))
        self.cabin(p, 262, 114)
        for x, n in ((352, 5), (212, 4)):
            self.logs(p, x, 121, n)
        self.block(p, 164, 131)
        grass(p, r, 420, 110, 150, ("#3a6a2a", "#5a8c34", "#88b444", "#b4d058"), (2, 6), keep=lambda x, y: (y < 117 and 254 < x < 332) or (abs(x - (268 - 60 * ((y - 112) / 38) ** 2)) < 6 + 26 * (y - 112) / 38 and y > 112))
        flowers(p, r, 46, 118, 148, ("#fff4d8", "#f8d048", "#e87858", "#b8a0f0"), keep=lambda x, y: abs(x - (268 - 60 * ((y - 112) / 38) ** 2)) < 8 + 26 * (y - 112) / 38)
        self.big = [(broad("round", 128, LEAF["normal"], OAKB, 2, .10), 44, 132, False), (broad("round", 112, LEAF["normal"], OAKB, 3, .10), 404, 127, True),
                    (broad("round", 84, LEAF["normal"], OAKB, 4, .10), 118, 118, False)]
        self.big = [((rimmed(a[0], "#fff0a0", 1, -1, .55), a[1]), x, y, f) for a, x, y, f in self.big]

    def cabin(self, p, x, y):
        p.rect(x, y - 30, x + 66, y, "#7a5236")
        for i in range(8):  # round logs, lit from the left
            yy = y - 30 + i * 4
            p.line([(x, yy), (x + 66, yy)], "#a87a4c")
            p.line([(x, yy + 3), (x + 66, yy + 3)], "#4c3020")
            for e in (x - 2, x + 66):
                p.ell(e, yy, e + 3, yy + 3, "#d8a868")
        p.poly([(x - 9, y - 29), (x + 12, y - 54), (x + 58, y - 54), (x + 76, y - 29)], "#6a4438")
        for i in range(6):  # shingles
            yy, a = y - 53 + i * 4.4, i * 4.4 / 25
            p.line([(x + 12 - 21 * a, yy), (x + 58 + 18 * a, yy)], "#945f48")
            for q in range(int(x + 12 - 21 * a) + (i % 2) * 3, int(x + 58 + 18 * a), 6):
                p.line([(q, yy), (q, yy + 3)], "#4c3030")
        p.line([(x - 9, y - 29), (x + 12, y - 54)], "#d8a070")
        for q in range(6):  # moss on the thatch
            p.line([(x + 14 + q * 8, y - 54), (x + 18 + q * 8, y - 54)], "#8cac48")
        p.rect(x + 44, y - 66, x + 52, y - 46, "#8c8480")
        p.rect(x + 44, y - 66, x + 45, y - 47, "#c0b8ac")
        p.rect(x + 42, y - 68, x + 54, y - 66, "#a49c94")
        for q in range(4):
            p.line([(x + 46 + q % 2 * 3, y - 63 + q * 4), (x + 49 + q % 2 * 2, y - 63 + q * 4)], "#645c5c")
        p.rect(x + 8, y - 21, x + 20, y, "#4c2e1e")
        p.rect(x + 10, y - 19, x + 18, y, "#8c5c34")
        p.dot(x + 17, y - 9, "#f8d048")
        for q in (30, 48):
            p.rect(x + q - 1, y - 21, x + q + 11, y - 9, "#4c2e1e")
            p.rect(x + q, y - 20, x + q + 10, y - 10, "#ffd070", .9)
            p.line([(x + q + 5, y - 20), (x + q + 5, y - 10)], "#4c2e1e")
            p.line([(x + q, y - 15), (x + q + 10, y - 15)], "#4c2e1e")
            p.rect(x + q - 2, y - 8, x + q + 12, y - 6, "#6c442c")
            for f in range(5):
                p.dot(x + q + f * 3 - 1, y - 9, ("#e86050", "#f8d048")[f % 2])

    def logs(self, p, x, y, n):
        for row in range(n):
            for i in range(n - row):
                a, b = x + i * 8 + row * 4, y - row * 7
                p.ell(a, b - 7, a + 7, b, "#6c4630")
                p.ell(a + 1, b - 6, a + 6, b - 1, "#e4bc7c")
                p.ell(a + 2, b - 5, a + 5, b - 2, "#c89858")
                p.dot(a + 3, b - 4, "#f4d89c")

    def block(self, p, x, y):
        p.ell(x - 12, y - 4, x + 14, y + 3, "#2c4c24")
        p.rect(x - 9, y - 12, x + 9, y, "#6e4a30")
        p.rect(x - 9, y - 12, x - 6, y, "#a87a4c")
        p.ell(x - 9, y - 15, x + 9, y - 9, "#e4bc7c")
        p.ell(x - 5, y - 14, x + 5, y - 10, "#c89858")
        p.line([(x, y - 14), (x + 21, y - 33)], "#5c3820", w=3); p.line([(x, y - 15), (x + 21, y - 34)], "#e0a868")  # the axe
        p.poly([(x - 6, y - 12), (x - 7, y - 20), (x + 1, y - 25), (x + 7, y - 19), (x + 1, y - 14)], "#98a8b8")
        p.line([(x - 6, y - 12), (x - 7, y - 20), (x + 1, y - 25)], "#f4fcff"); p.line([(x + 1, y - 14), (x + 7, y - 19)], "#506070")
        for q, a in enumerate((-20, -15, 17, 22, 26)):
            p.rect(x + a, y + q % 3, x + a + 3, y + q % 3, "#f0cc90")

    def sky(self, t):
        rgb = disc(self.grad("#6cb0dc", "#a0cfe0", "#f0e4b4", "#ffe09c", bottom=96), 168, 60, 11, "#fffbe0", "#ffe08c", .7, 9)
        return clouds(rgb, t, 11, "#e4d8c0", "#ffffff", .52, 18, y1=64, cells=7, cy=15, amount=.75)

    def dyn(self, p, t):
        for i, (tr, x, y, f) in enumerate(self.big):
            p.ell(x - 26, y - 3, x + 30, y + 3, "#2c5424")
            p.tree((swayed(tr[0], 2.2, t, i * .3), tr[1]), x, y, 1, f)

    def lights(self, t):
        return [(296, 108, 46, 26, WARM, .5 * lantern_glow(t), .10), (168, 60, 150, 90, GOLD, .35, .10)]

    def air(self, rgb, L, t):
        for i in range(9):  # chimney smoke
            q = (t + i / 9) % 1
            x, y, s = 310 + q * 34 + 5 * sin(q * 1.5 + t), 46 - q * 48, 2.5 + q * 10
            k = np.clip(1.3 - np.sqrt((XX - x) ** 2 + (YY - y) ** 2) / s, 0, 1) * .85 * (1 - q)
            rgb = rgb * (1 - k[..., None]) + arr("#fdf0dc") * k[..., None]
        rgb = mist(rgb, L, t, 5, "#fff0c0", 104, 9, .35, 30)
        return rays(rgb, 168, 60, "#ffd880", .26, t, 1.0)

    def post(self, d, t):
        birds(d, t, 5, 200, 18, (70, 84, 96))
        fireflies(d, t, 26, (20, 70, 410, 140), "#fff4b0", 4, (222, 220, 130))


# ================================================================== 2
class Birch(Scene):
    """A birch grove in spring: white trunks under a green roof, a brook under a plank bridge, deer come to drink."""
    amb = (.86, .88, .80)
    water = ("#4c98a4", .34)
    shore = 114

    def build(self, p):
        r = self.rng
        ground(p, ridge(23, 84, (9, 5), (40, 2)), "#a0c078", "#cce090", 23, lit=.1, haze=("#f8f4b8", .6))
        mk = lambda h, s: broad("birch", h, LEAF["birch"], BIRCHB, s, .035, dab=(1.8, 2.8))
        woods(p, r, mk, 98, (69, 84), 11, "#e8f0b0", .55)
        woods(p, r, mk, 106, (90, 104), 19, "#c8dc88", .24, .5, skip=(196, 250))
        ground(p, ridge(25, 106, (10, 3), (50, 1)), "#4c842c", "#a4cc48", 25, "#dcf070", tex=(70, 5))
        for y in range(109, H):  # the brook
            x, w = self.bed(y)
            p.line([(x - w - 3, y), (x + w + 3, y)], "#8c7c5c")
            p.line([(x - w - 1, y), (x + w + 1, y)], "#5c5440")
            p.line([(x - w, y), (x + w, y)], WATER)
        for y, s in ((116, -1), (122, 1), (131, -1), (139, 1), (146, -1), (143, 1)):
            x, w = self.bed(y)
            a = x + s * (w + 3)
            lc.boulder(p, a, y + 2, 12 + y % 5, 7 + y % 3, "#6c7468", "#a0a894", "#dce0c4")
        keep = lambda x, y: abs(x - self.bed(y)[0]) < self.bed(y)[1] + 5
        grass(p, r, 420, 108, 150, ("#4c842c", "#70a438", "#a4cc48", "#d0e868"), (2, 6), keep=keep)
        flowers(p, r, 150, 112, 149, ("#7c78f0", "#9c94ff", "#6460d0", "#c8c0ff", "#ffffff"), keep=keep)
        for x, y, s in ((24, 142, 13), (96, 146, 11), (404, 146, 14), (330, 143, 10)):
            fern(p, x, y, s, "#3c7428", "#a0d050")
        self.bridge(p, 208, 113)
        self.deer(p, 301, 129, 1.1, True)
        self.deer(p, 326, 119, .72, False)
        # trunks first, every crown over them: the owner wants the trunks under the leaves
        self.near = []
        for i, (x, y, h, s) in enumerate(((16, 134, 140, 1), (62, 126, 132, 2), (98, 130, 138, 3), (150, 121, 124, 4), (263, 119, 122, 1), (346, 128, 136, 2), (384, 122, 128, 3), (420, 133, 140, 4))):
            self.near.append((broad("birch", h, LEAF["birch"], BIRCHB, s, .055, dab=(2.4, 3.8)), x, y, i))

    def bed(self, y):
        k = max(0, y - 109) / 41
        return 222 - 14 * math.sin(k * 4.2) - 20 * k, 5 + 40 * k ** 1.3

    def bridge(self, p, x, y):
        for i in range(37):
            a = i / 36
            yy = y - 7 * math.sin(a * math.pi)
            p.line([(x - 4 + i, yy), (x - 4 + i, yy + 3)], "#b08858" if i % 4 else "#6c4c30")
            p.dot(x - 4 + i, yy, "#e8c890")
            p.dot(x - 4 + i, yy - 9, "#c49c68")
            if i % 9 == 0:
                p.line([(x - 4 + i, yy - 10), (x - 4 + i, yy)], "#8c6844")

    def deer(self, p, x, y, s, drink):
        body, lite, dark = "#b87440", "#e0a468", "#7c4828"
        X = lambda a, b: (x - a * s, y - b * s)
        for a in (-9, -6, 6, 9):
            p.line([X(a, 12), X(a, 0)], dark if a in (-6, 6) else body, w=1)
        p.ell(*X(11, 19), *X(-11, 10), body)
        p.ell(*X(9, 19), *X(-10, 14), lite)
        p.line([X(-11, 17), X(-13, 14)], "#fff4e0")
        for a, b in ((-6, 17), (-2, 18), (2, 17), (5, 16), (-4, 15)):
            p.dot(*X(a, b), "#fff0d0")
        if drink:
            p.line([X(9, 16), X(17, 6)], body, w=3)
            p.ell(*X(21, 7), *X(15, 3), body)
            p.line([X(16, 7), X(13, 12)], "#f0dcb4"); p.line([X(18, 7), X(18, 13)], "#f0dcb4"); p.line([X(18, 11), X(21, 13)], "#f0dcb4")
        else:
            p.line([X(9, 16), X(13, 27)], body, w=2)
            p.ell(*X(18, 29), *X(11, 25), body)
            p.line([X(11, 29), X(9, 32)], body)
            p.dot(*X(14, 28), "#2c1c18")

    def sky(self, t):
        return disc(self.grad("#a8dcd8", "#c4e4a8", "#dcec98", bottom=90), 226, 34, 2, "#fffde8", "#fff8b8", .38, 60)

    def dyn(self, p, t):
        sp = [((swayed(tr[0], 2.4, t, i * .17), tr[1]), x, y) for tr, x, y, i in self.near]
        cuts = [(tr, x, y, int(tr[0].height * .60)) for tr, x, y in sp]
        for tr, x, y, k in cuts:
            p.ell(x - 9, y - 2, x + 13, y + 2, "#3c7028")
            p.tree(tr, x, y)
        for tr, x, y, k in cuts:
            p.stamp(tr[0].crop((0, 0, tr[0].width, k)), x - tr[1], y - tr[0].height + 1)

    def lights(self, t):
        return [(226, 70, 190, 90, (1.0, .96, .62), .45, .08)]

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 25, "#fcfad0", 104, 8, .30, 26)
        return shafts(rgb, "#fff8a8", .30, t, ((60, 7), (118, 10), (182, 14), (236, 9), (292, 12)), .5)

    def post(self, d, t):
        fireflies(d, t, 24, (20, 60, 410, 130), "#ffffd8", 7, (220, 236, 150))
        falling(d, t, 12, ("#e8f890", "#b8dc60", "#ffffff"), 3, 140, 22)
        for i in range(3):  # butterflies
            x, y = 110 + i * 120 + 26 * sin(t + i * .3), 100 + 10 * sin(t * 2 + i * .4) + i * 6
            w = 2 if sin(t * 10 + i) > 0 else 1
            for s in (-1, 1):
                d.line((x + s, y - 1, x + s * w, y - 1), fill=("#ffb040", "#88c8ff", "#ffffff")[i])
                d.point((x + s, y), fill=("#ffb040", "#88c8ff", "#ffffff")[i])


# ================================================================== 3
class Oak(Scene):
    """The great oak: a thousand years wide, a swing on its bough, pigs after the acorns, the afternoon behind it."""
    amb = (.74, .76, .68)

    def build(self, p):
        r = self.rng
        ground(p, ridge(33, 80, (8, 8), (30, 3)), "#789870", "#a8bc78", 33, lit=.1, haze=("#ecdc98", .5))
        mk = lambda h, s: broad("oak", h, LEAF["oak"], OAKB, s, .08, dab=(1.6, 2.6))
        woods(p, r, mk, 99, (39, 54), 27, "#d0cc88", .50)
        woods(p, r, mk, 107, (54, 72), 42, "#98a860", .24, .5, skip=(130, 310))
        ground(p, 108 - 9 * dexp(-((np.arange(lc.W) - 216) / 90.0) ** 2) + (ridge(35, 0, (40, 1)) + 0), "#38602a", "#88ac40", 35, "#c8d860", tex=(70, 5))
        grass(p, r, 380, 108, 150, ("#38602a", "#58842f", "#84a83c", "#b4c850"), (2, 6))
        self.great = broad("oak", 162, LEAF["oak"], OAKB, 5, .19, .34, dab=(2.8, 4.8))
        self.great = (rimmed(self.great[0], "#f8f090", 1, -1, .5), self.great[1])
        self.root = _new(190, 64)  # its foot: the trunk swells into the roots, which run out over the grass (it stands still)
        bole(self.root[1], 94, 38, 27, 34, ((-84, 4, 6), (82, 3, 6), (-60, 12, 8), (62, 13, 8), (-34, 20, 9), (36, 21, 9)), ramp(OAKB), random.Random(5))
        g = random.Random(6)
        for _ in range(46):  # grass grown up round it
            x = g.uniform(-34, 34)
            y = 38 + g.uniform(0, 4) + abs(x) * .28
            self.root[1].line((95 + x, y, 95 + x + g.choice((-1, 0, 1)), y - g.randint(2, 6)), fill=c(g.choice(("#38602a", "#4c7830", "#58842f", "#84a83c"))) + (255,))
        self.side = [(broad("oak", 100, LEAF["oak"], OAKB, 6, .10), -8, 128), (broad("oak", 106, LEAF["oak"], OAKB, 7, .10), 440, 130)]
        self.pigs = [(96, 134, 0), (126, 142, 1), (330, 137, 0), (300, 144, 1), (352, 145, 0)]
        for _ in range(170):  # last year's leaves and acorns
            x, y = r.gauss(216, 95), r.randint(116, 149)
            p.line([(x, y), (x + r.randint(0, 2), y)], r.choice(("#a87434", "#c89048", "#7c5428", "#e0b060")))
        for x, y in ((62, 139), (378, 139), (268, 142)):
            for q, h in ((0, 6), (6, 4), (-5, 3)):  # mushrooms
                p.rect(x + q, y - h, x + q + 1, y, "#f4e4cc")
                p.ell(x + q - 3, y - h - 3, x + q + 4, y - h + 1, "#d04c34")
                p.dot(x + q - 1, y - h - 2, "#fff0e0"); p.dot(x + q + 2, y - h - 1, "#fff0e0")

    def sky(self, t):
        rgb = disc(self.grad("#88bcc8", "#c8dcb0", "#fce8a0", "#ffdc88", bottom=100), 318, 62, 12, "#fffbdc", "#ffe48c", .75, 9)
        return clouds(rgb, t, 31, "#e0d4a8", "#fffbe8", .55, 16, y1=60, cells=7, cy=14, amount=.7)

    def dyn(self, p, t):
        for i, (tr, x, y) in enumerate(self.side):
            p.tree((swayed(tr[0], 2, t, i * .4), tr[1]), x, y, 1, i == 1)
        p.ell(142, 113, 298, 134, "#2c4c24")
        im = swayed(self.great[0], 1.6, t, .1)
        k = int(im.height * .52)  # the trunk alone, then the swing, then the crown
        p.tree((im, self.great[1]), 216, 122)
        p.stamp(self.root[0], 216 - 95, 122 - 38)
        a = .16 * sin(t)  # the swing
        for q in (0, 13):
            p.line([(283 + q, 44), (283 + q + 48 * a, 112 - 2 * abs(a) * 8)], "#d8bc84")
        x, y = 283 + 48 * a, 112 - 16 * abs(a)
        p.rect(x - 2, y, x + 15, y + 2, "#a87444"); p.line([(x - 2, y), (x + 15, y)], "#e8bc80")
        p.stamp(im.crop((0, 0, im.width, k)), 216 - self.great[1], 122 - im.height + 1)
        p.ell(209, 72, 219, 86, "#1c1210")  # the owl's hollow
        p.ell(210, 73, 220, 87, "#2c1c18")
        shut = (t * 4) % 1 > .86
        p.ell(211, 76, 218, 86, "#a88860")
        for q in (212, 216):
            p.rect(q, 78, q + 1, 79 if not shut else 78, "#ffe070" if not shut else "#5c4430", 0 if shut else .7)
        p.dot(214, 80, "#e09040")
        for i, (x, y, k) in enumerate(self.pigs):
            self.pig(p, x + 5 * sin(t + i * .21), y, k, 1 if sin(t * 3 + i * .3) > 0 else 0, i % 2)

    def pig(self, p, x, y, kind, dip, flip):
        a, b, e = (("#e89c90", "#ffc8b8", "#a8645c"), ("#6c4c44", "#94706c", "#3c2828"))[kind]
        s = -1 if flip else 1
        bx = lambda x0, y0, x1, y1: (min(x + s * x0, x + s * x1), y + y0, max(x + s * x0, x + s * x1), y + y1)
        for q in (-7, -4, 4, 7):
            p.rect(*bx(q, -4, q + 1, 0), e)
        p.ell(*bx(-10, -14, 9, -3), a); p.ell(*bx(-8, -14, 6, -8), b)
        p.ell(*bx(6, -11 + dip * 3, 15, -3 + dip * 2), a)
        p.rect(*bx(14, -7 + dip * 3, 16, -4 + dip * 2), b)
        p.poly([(x + s * 7, y - 11 + dip * 3), (x + s * 11, y - 13 + dip * 3), (x + s * 10, y - 8 + dip * 3)], e)
        p.dot(x + s * 12, y - 8 + dip * 3, "#1c1210")
        p.line([(x - s * 10, y - 10), (x - s * 12, y - 12)], e)

    def lights(self, t):
        return [(318, 78, 170, 100, GOLD, .55, .06)]

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 35, "#fff0b0", 102, 8, .28, 26)
        return rays(rgb, 318, 62, "#ffdc80", .26, t, 2.0)

    def post(self, d, t):
        fireflies(d, t, 26, (20, 70, 410, 140), "#fff0a0", 9, (220, 200, 110))
        falling(d, t, 14, ("#b4cc58", "#e0b060", "#c89048"), 5, 140, 20)


# ================================================================== 4
class RoyalOak(Scene):
    """The kings' avenue: gold-leafed oaks in two rows, banners between them, the castle against the setting sun."""
    amb = (.70, .60, .58)

    def build(self, p):
        r = self.rng
        ground(p, ridge(43, 92, (8, 7), (30, 3)), "#94604c", "#d09458", 43, lit=.1, haze=("#ffc070", .55))
        self.castle(p, 216, 92)
        mk = lambda h, s: broad("oak", h, LEAF["royal"], OAKB, s, .08, dab=(1.6, 2.6))
        woods(p, r, mk, 101, (30, 42), 20, "#f0a860", .50, skip=(176, 256))
        ground(p, ridge(45, 102, (10, 1), (50, 1)), "#5c5820", "#b49c34", 45, "#fcdc68", tex=(70, 5))
        for y in range(102, H):  # the paved avenue
            k = (y - 102) / 48
            w = 5 + 72 * k ** 1.15
            for x in range(int(216 - w), int(216 + w) + 1):
                u = (x - 216) / w
                q = (int((u + 1) * 5 + (int(k * k * 9 + k * 5) % 2) * .5) * 7 + int(k * k * 9 + k * 5) * 13) % 5
                edge = abs(u) > .92
                p.dot(x, y, "#fce0a0" if edge else ("#c89868", "#d8a874", "#b88858", "#e0b47c", "#c49460")[q])
        for k in (.10, .26, .46, .70, .94):
            y = 102 + 48 * k
            p.line([(216 - 5 - 72 * k ** 1.15, y), (216 + 5 + 72 * k ** 1.15, y)], "#8c5c44")
        keep = lambda x, y: abs(x - 216) < 8 + 72 * max(0, (y - 102) / 48) ** 1.15
        grass(p, r, 330, 106, 150, ("#5c5820", "#84782a", "#b49c34", "#ecc850"), (2, 5), keep=keep)
        flowers(p, r, 60, 110, 149, ("#f8d048", "#ffffff", "#e04c50", "#ffe898"), keep=keep)
        self.rows = []
        for y, h, off, s in ((107, 54, 38, 1), (113, 78, 66, 2), (122, 112, 112, 3), (136, 156, 182, 4)):
            tr = broad("oak", h, LEAF["royal"], OAKB, s, .10, dab=(2, 3) if h < 80 else (2.6, 4.6))
            self.rows.append((tr, y, off, h))

    def castle(self, p, x, y):
        wall, lite, dark = "#a86458", "#f0a068", "#784450"
        for a, w, h, roof in ((-34, 9, 26, 12), (34, 9, 26, 12), (-19, 11, 38, 15), (19, 11, 38, 15), (0, 16, 50, 20)):
            p.rect(x + a - w // 2, y - h, x + a + w // 2, y + 8, wall, 0, .25)
            p.rect(x + a - w // 2, y - h, x + a - w // 2 + 1, y + 8, lite, 0, .25)
            p.rect(x + a + w // 2 - 1, y - h, x + a + w // 2, y + 8, dark, 0, .25)
            for q in range(-w // 2 - 1, w // 2 + 1, 3):
                p.rect(x + a + q, y - h - 3, x + a + q + 1, y - h, wall, 0, .25)
            p.poly([(x + a - w / 2 - 1, y - h - 2), (x + a, y - h - roof), (x + a + w / 2 + 1, y - h - 2)], "#7c3c54", 0, .25)
            p.line([(x + a - w / 2 - 1, y - h - 2), (x + a, y - h - roof)], "#f08c70", 0, .25)
            p.rect(x + a - 1, y - h + 6, x + a, y - h + 9, "#ffe890", .9)
        p.rect(x - 40, y - 14, x + 40, y + 8, wall, 0, .25)
        for q in range(-40, 40, 5):
            p.rect(x + q, y - 17, x + q + 2, y - 14, wall, 0, .25)
        p.line([(x - 40, y - 14), (x + 40, y - 14)], lite, 0, .25)
        p.ell(x - 6, y - 8, x + 6, y + 8, "#4c2c3c", 0, .25)
        p.rect(x - 6, y, x + 6, y + 10, "#4c2c3c", 0, .25)
        for q in (-28, -10, 10, 28):
            p.rect(x + q, y - 8, x + q + 1, y - 5, "#ffe890", .9)

    def sky(self, t):
        rgb = disc(self.grad("#50407c", "#a05484", "#f0806c", "#ffc070", "#ffe490", bottom=94), 216, 66, 25, "#fff4c0", "#ffc868", .7, 6)
        return clouds(rgb, t, 41, "#a04c78", "#ffcc8c", .46, 16, y1=74, cells=6, cy=9, amount=.8)

    def dyn(self, p, t):
        for x, y, h in ((-34, 66, 0), (34, 66, 1), (0, 22, 2)):  # pennants on the towers
            top = 92 - (38 if x else 70)
            p.line([(216 + x, top - 8), (216 + x, top)], "#5c3444", 0, .2)
            for i in range(9):
                yy = top - 8 + round(1.2 * sin(t * 2 - i * .14))
                p.line([(216 + x + i, yy), (216 + x + i, yy + 3 - i // 4)], "#e03c48", 0, .2)
        for i, (tr, y, off, h) in enumerate(self.rows):
            for s in (-1, 1):
                x = 216 + s * off
                p.ell(x - h * .22, y - 2, x + h * .22, y + h * .03, "#4c4418")
                im = swayed(tr[0], h / 70, t, i * .13 + (s > 0) * .3)
                im = rimmed(im, "#fff4a0", 1, -1, .7) if s < 0 else rimmed(im.transpose(Image.FLIP_LEFT_RIGHT), "#fff4a0", -1, -1, .7)
                p.stamp(im, x - (tr[1] if s < 0 else im.width - 1 - tr[1]), y - im.height + 1)
            if i < 3:  # a banner on its pole in front of each pair
                q, bx = (.45, .7, 1.1)[i], (50, 86, 142)[i]
                for s in (-1, 1):
                    self.banner(p, 216 + s * bx, y + (3, 5, 10)[i], q, t + i * .1)

    def banner(self, p, x, y, q, t):
        p.line([(x, y), (x, y - 58 * q)], "#8c5c34", w=2 if q > .6 else 1)
        p.ell(x - 1, y - 60 * q - 1, x + 2, y - 60 * q + 2, "#ffe070")
        p.line([(x - 9 * q, y - 55 * q), (x + 9 * q + 1, y - 55 * q)], "#ffe070")
        for j in range(int(34 * q)):
            k = j / (34 * q)
            sw = 2.4 * q * k * sin(t * 2 - k * .8)
            w = 8 * q * (1 if k < .82 else 1 - (k - .82) * 0)
            yy = y - 54 * q + j
            p.line([(x - w + sw, yy), (x + w + sw, yy)], "#c42c40" if sin(t * 2 - k * .8) > -.3 else "#9c2038")
            for e in (-w, w):
                p.dot(x + e + sw, yy, "#ffd860")
            if .30 < k < .62:  # the crown on it: three points over a band
                e = (k - .30) / .32
                for g in range(-4, 5):
                    if e > .55 or abs((g % 4) - 2) > 2 - 3.4 * e:
                        p.dot(x + g * q * 1.1 + sw, yy, "#ffe070")

    def lights(self, t):
        return [(216, 74, 210, 100, (1.0, .74, .40), .80, .10)]

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 45, "#ffc880", 100, 7, .35, 26)
        return rays(rgb, 216, 66, "#ffb860", .30, t, .7, 24, 260)

    def post(self, d, t):
        birds(d, t, 6, 90, 14, (92, 44, 76), span=200)
        falling(d, t, 26, ("#fce878", "#f0c040", "#ffd860"), 8, 142, 24)


# ================================================================== 5
class Willow(Scene):
    """A willow over a still lake at dusk: a lantern on the jetty, a rowing boat, swans, the evening doubled in the water."""
    amb = (.60, .60, .70)
    shore = 98
    water = ("#4c5c94", .26)

    def build(self, p):
        r = self.rng
        ground(p, ridge(53, 82, (7, 8), (26, 3)), "#74648c", "#a8809c", 53, lit=.05, haze=("#ffb494", .55))
        mk = lambda h, s: (lambda w: (self.join(w), w[1]))(willow(h, LEAF["willow"], OAKB, s))
        woods(p, r, mk, 98, (27, 39), 24, "#c88c94", .55, .1)
        ground(p, ridge(55, 96, (20, 1)), "#5c6040", "#949058", 55, "#e4c078", lit=.4)
        p.rect(0, 99, W, H, WATER)
        x = np.arange(lc.W)
        bank = 128 - 24 * dexp(-(((x - 60) / 74.0) ** 2) ** 2) + 26 * smooth(120, 210, x) - 22 * smooth(350, 450, x)
        ground(p, bank + ridge(57, 0, (40, 1.2)), "#38502c", "#84984c", 57, "#d0c870", tex=(70, 5))
        above = lambda x, y: y < bank[int(min(max(x, 0), 575))] + 1
        grass(p, r, 520, 100, 150, ("#38502c", "#587038", "#8c9c4c", "#c4c468"), (2, 7), keep=above)
        flowers(p, r, 60, 106, 149, ("#a8c8ff", "#e8d8ff", "#ffb8c8", "#ffffff"), keep=above)
        for _ in range(17):  # lily pads
            x, y = r.randint(150, 420), r.randint(112, 146)
            if above(x, y) and not (268 < x < 372 and y < 134):
                w = 4 + (y - 100) // 7
                p.ell(x - w, y - w // 3, x + w, y + w // 3, "#4c7840"); p.line([(x - w + 1, y - w // 3), (x + w // 2, y - w // 3)], "#90b458")
                if r.random() < .5:
                    p.poly([(x - 2, y - 1), (x - 3, y - 4), (x, y - 3), (x + 1, y - 5), (x + 2, y - 3), (x + 5, y - 4), (x + 3, y - 1)], "#ffc4dc"); p.dot(x + 1, y - 2, "#fff0a0")
        for i in range(15):  # the jetty
            a = 432 - i * 8
            p.rect(a, 118 - i // 5, a + 6, 122 - i // 5, ("#8c6448", "#a07854")[i % 2]); p.line([(a, 118 - i // 5), (a + 6, 118 - i // 5)], "#dca878")
            if i % 4 == 1:
                p.rect(a + 2, 114 - i // 5, a + 4, 132, "#5c4034"); p.rect(a + 2, 114 - i // 5, a + 2, 132, "#a07854")
        self.reeds = [(r.choice((r.uniform(112, 176), r.uniform(384, 430), r.uniform(0, 14))), r.randint(128, 146), r.randint(14, 28), r.random()) for _ in range(46)]
        self.big = willow(136, LEAF["willow"], OAKB, 2, .56)

    @staticmethod
    def join(w):
        im = w[0].copy(); im.alpha_composite(w[2])
        return im

    def sky(self, t):
        rgb = disc(self.grad("#3c3c70", "#7c5c94", "#e08c94", "#ffc090", "#ffe0a0", bottom=96), 262, 80, 10, "#fff4cc", "#ffc080", .8, 11)
        return clouds(rgb, t, 51, "#805c94", "#ffc0a0", .46, 14, y1=78, cells=6, cy=9, amount=.8)

    def dyn(self, p, t):
        im, x, st = self.big
        bx = 262 + 1.5 * sin(t); by = 128 + round(.8 * sin(t * 2))  # the boat
        p.poly([(bx, by - 7), (bx + 58, by - 9), (bx + 48, by + 3), (bx + 8, by + 3)], "#6c3c30")
        p.poly([(bx, by - 7), (bx + 58, by - 9), (bx + 55, by - 5), (bx + 3, by - 4)], "#c47850")
        p.line([(bx, by - 7), (bx + 58, by - 9)], "#ffc48c")
        for q in (16, 34):
            p.rect(bx + q, by - 9, bx + q + 5, by - 7, "#8c5438")
        p.line([(bx + 24, by - 14), (bx + 44, by + 4)], "#e0b080"); p.line([(bx + 58, by - 9), (330, 116)], "#c8b090")
        for i, (sx, sy, f) in enumerate(((196, 121, 1), (222, 112, 1))):
            self.swan(p, sx + 6 * sin(t + i * .12), sy, 1 if i == 0 else .75, t)
        p.rect(337, 82, 339, 118, "#5c4034"); p.line([(337, 82), (337, 118)], "#b88858")  # the lantern
        p.line([(338, 82), (347, 82)], "#5c4034")
        s = 1.2 * sin(t)
        p.line([(347, 82), (347 + s, 86)], "#3c2c30")
        p.rect(344 + s, 86, 350 + s, 95, "#3c2c30"); p.rect(345 + s, 88, 349 + s, 93, "#ffe090", 1)
        p.poly([(343 + s, 87), (347 + s, 83), (351 + s, 87)], "#3c2c30")
        for x0, y0, h, ph in self.reeds:
            q = 2.2 * sin(t + ph * .4)
            p.line([(x0, y0), (x0 + q * .3, y0 - h * .5), (x0 + q, y0 - h)], "#7c8c44")
            if ph > .5:
                p.rect(x0 + q, y0 - h - 1, x0 + q + 1, y0 - h + 5, "#8c5434")
            else:
                p.line([(x0, y0), (x0 + 5 + q, y0 - h * .7)], "#a8a854")
        p.stamp(im, 66 - x, 112 - 136)
        p.stamp(rimmed(swayed(st, 7, t, .1, True), "#ffdc98", 1, 0, .4), 66 - x, 112 - 136)

    def swan(self, p, x, y, s, t):
        p.ell(x - 9 * s, y - 7 * s, x + 7 * s, y + 1, "#f4e8f0"); p.poly([(x - 7 * s, y - 5 * s), (x - 13 * s, y - 9 * s), (x - 3 * s, y - 8 * s)], "#ffffff")
        p.line([(x - 6 * s, y), (x + 5 * s, y)], "#b0a0c0")
        p.line([(x + 5 * s, y - 3 * s), (x + 9 * s, y - 9 * s), (x + 6 * s, y - 14 * s), (x + 9 * s, y - 16 * s)], "#ffffff", w=2 if s > .9 else 1)
        p.rect(x + 10 * s, y - 16 * s, x + 12 * s, y - 15 * s, "#f08040")

    def lights(self, t):
        g = lantern_glow(t)
        return [(347, 94, 74, 46, WARM, 1.3 * g, .22), (262, 92, 200, 60, (1.0, .70, .52), .45, .05), (84, 40, 130, 90, (1.0, .86, .62), 1.0, 0)]

    def ripple(self, rgb, t):
        k = np.clip(1 - np.abs(XX - 262 - 3 * lc.dsin(YY * .9 + TAU * t)) / (7 + np.clip(YY - 98, 0, 99) * .35), 0, 1) * (lc.dsin(YY * 2.1 - TAU * t * 2) > -.2)
        g = np.clip(1 - np.abs(XX - 347 - 2 * lc.dsin(YY * 1.1 - TAU * t)) / 5, 0, 1) * (lc.dsin(YY * 1.7 + TAU * t * 2) > -.1) * np.clip(1 - (YY - 120) / 30, 0, 1)
        return rgb + arr("#ffc080") * (k * .42)[..., None] + arr("#ffc060") * (g * .6)[..., None]

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 55, "#f0c0c8", 99, 5, .55, 36)
        return mist(rgb, L, t, 56, "#c8b0d8", 116, 6, .25, 50)

    def post(self, d, t):
        fireflies(d, t, 26, (10, 60, 420, 138), "#fff0a0", 12, (220, 170, 110))


# ================================================================== 6
class Silverbark(Scene):
    """The moon mere: a full moon on black water, silver birches, old stones that answer it."""
    amb = (.62, .68, .86)
    shore = 104
    water = ("#143060", .22)
    bloom = 1.0

    def build(self, p):
        r = self.rng
        self.add_stars(110, 76)
        ground(p, peaks(63, 100, ((40, 66, 70), (140, 72, 60), (300, 58, 80), (400, 66, 70)), 3), "#28406c", "#5c80b0", 63, lit=.05, rim="#a0c8f0", haze=("#6c98cc", .55))
        mk = lambda h, s: broad("birch", h, LEAF["silver"], SILVERB, s, .035, dab=(1.6, 2.4))
        woods(p, r, mk, 104, (36, 51), 10, "#4c70a8", .50, .1)
        ground(p, ridge(65, 103, (20, .8)), "#24446c", "#4c7ca4", 65, "#b0dcf8", lit=.4)
        p.rect(0, 105, W, H, WATER)
        x = np.arange(lc.W)
        self.bank = bank = 156 - 40 * (1 - smooth(70, 170, x)) - 42 * smooth(290, 390, x) + ridge(67, 0, (40, 1.4))
        ground(p, bank, "#18345c", "#4c80a8", 67, "#c0ecff", tex=(70, 5))
        above = lambda x, y: y < bank[int(min(max(x, 0), 575))] + 1
        grass(p, r, 460, 110, 150, ("#18345c", "#2c5880", "#5890b8", "#a0d8f0"), (2, 6), keep=above)
        for _ in range(60):
            x, y = r.randint(0, W), r.randint(114, 149)
            if not above(x, y):
                p.dot(x, y - 2, "#e0f8ff", .8); p.line([(x, y - 1), (x, y)], "#2c5880")
        self.near = []
        for i, (x, y, h, s) in enumerate(((14, 136, 140, 1), (50, 124, 128, 2), (84, 130, 136, 3), (118, 122, 112, 4), (346, 126, 126, 2), (378, 132, 138, 1), (420, 128, 134, 3))):
            tr = broad("birch", h, LEAF["silver"], SILVERB, s, .055, dab=(2.4, 3.8))
            f = x < 200
            self.near.append(((rimmed(tr[0], "#ffffff", 1 if f else -1, -1, .6), tr[1]), x, y, i))
        self.stones = [(150, 132, 11, 30), (172, 140, 13, 38), (304, 138, 13, 40), (326, 130, 10, 28)]

    def sky(self, t):
        rgb = self.star_field(self.grad("#0c1440", "#1c3470", "#3c68a8", "#78acd8", bottom=100), t)
        rgb = disc(rgb, 236, 40, 27, "#dcecff", "#a0d0ff", .75, 4.6)
        q = (XX - 236) ** 2 + (YY - 40) ** 2 < 27 ** 2
        n = fbm(66, XX, YY, 50, 11, 3)
        rgb = np.where((q & (n > .56))[..., None], arr("#a8c8ec"), rgb)
        return clouds(rgb, t, 61, "#24448c", "#c8e4ff", .52, 20, y1=76, cells=6, cy=8, amount=.62)

    def dyn(self, p, t):
        for i, (x, y, w, h) in enumerate(self.stones):
            g = .55 + .45 * sin(t + i * .2)
            p.poly([(x - w / 2, y), (x - w * .42, y - h * .8), (x - w * .1, y - h), (x + w * .34, y - h * .92), (x + w / 2, y)], "#3c5480")
            p.poly([(x - w / 2, y), (x - w * .42, y - h * .8), (x - w * .1, y - h), (x - w * .05, y)], "#88a8d0")
            p.line([(x - w * .42, y - h * .8), (x - w * .1, y - h), (x + w * .34, y - h * .92)], "#e8f8ff")
            col = mixc("#4c98d8", "#e8ffff", g)
            for a, b, e, f in ((0, .74, 0, .38), (0, .66, .22, .56), (-.2, .5, .2, .5)):
                p.line([(x + a * w, y - b * h), (x + e * w, y - f * h)], col, .5 + .5 * g)
        cuts = []
        for tr, x, y, i in self.near:
            im = swayed(tr[0], 2.2, t, i * .19)
            p.ell(x - 9, y - 2, x + 13, y + 2, "#14284c")
            p.tree((im, tr[1]), x, y)
            cuts.append((im, x - tr[1], y - im.height + 1))
        for im, x, y in cuts:  # every trunk under the crowns
            p.stamp(im.crop((0, 0, im.width, int(im.height * .60))), x, y)

    def lights(self, t):
        return [(236, 60, 210, 110, (.62, .84, 1.0), .75, .04)] + [(x, y - h * .5, 34, 26, (.5, .85, 1.0), .6 + .3 * sin(t + i * .2), .16) for i, (x, y, w, h) in enumerate(self.stones)]

    def ripple(self, rgb, t):
        k = np.clip(1 - np.abs(XX - 236 - 4 * lc.dsin(YY * .8 + TAU * t)) / (17 + np.clip(YY - 104, 0, 99) * .35), 0, 1) * (lc.dsin(YY * 1.9 - TAU * t * 2) > -.1)
        return rgb + arr("#c8e8ff") * (k * .55)[..., None]

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 65, "#a8d0f8", 105, 5, .55, 40)
        return rays(rgb, 236, 40, "#90c8ff", .14, t, .4, 22, 230)

    def post(self, d, t):
        fireflies(d, t, 30, (10, 70, 420, 144), "#f0fcff", 15, (120, 190, 240))


# ================================================================== 7
class Maple(Scene):
    """The autumn shrine: red gates climbing a stone stair, lanterns lit, a white mountain past the pagoda."""
    amb = (.94, .82, .74)

    def build(self, p):
        r = self.rng
        self.mount(p)
        ground(p, ridge(73, 90, (8, 6), (30, 3)), "#b06454", "#e09c60", 73, lit=.1, haze=("#ffd490", .5))
        self.pagoda(p, 318, 98)
        mk = lambda h, s: broad("maple", h, LEAF["maple"], OAKB, s, .08, dab=(1.6, 2.4))
        woods(p, r, mk, 101, (36, 48), 19, "#f4b070", .46, skip=(196, 242))
        woods(p, r, mk, 109, (51, 66), 32, "#d87c48", .18, .5, skip=(150, 286))
        x = np.arange(lc.W)
        ground(p, 109 - 9 * dexp(-((x - 219) / 60.0) ** 2) + ridge(75, 0, (30, 1)), "#7c4424", "#c88c38", 75, "#f8c860", tex=(70, 5))
        for i in range(17):  # the stair
            k = i / 16
            y0, w = 99 + 51 * k ** 1.25, 9 + 40 * k
            y1 = 99 + 51 * ((i + 1) / 16) ** 1.25
            p.rect(219 - w, y0, 219 + w, y1, "#8c7c80"); p.rect(219 - w, y0, 219 + w, y0 + max(0, (y1 - y0) * .5), "#c8b4ac")
            p.line([(219 - w, y0), (219 + w, y0)], "#f4e0c8")
            for q in range(4):
                a = 219 + r.uniform(-w, w)
                p.line([(a, y0), (a + 1, y0)], r.choice(("#e05a2c", "#f0a040", "#b83420")))
        keep = lambda x, y: abs(x - 219) < 11 + 40 * max(0, (y - 99) / 51) ** .8
        grass(p, r, 300, 108, 150, ("#7c4424", "#a86c2c", "#d89c40", "#f0c458"), (2, 5), keep=keep)
        for _ in range(420):  # the fallen leaves
            x, y = r.randint(0, W), r.randint(110, 149)
            if not keep(x, y) or r.random() < .1:
                p.line([(x, y), (x + r.randint(0, 2), y)], r.choice(("#e05a2c", "#f08c3c", "#b83420", "#ffc860", "#d04828")))
        for k, s in ((0, .34), (.16, .50), (.40, .74), (.80, 1.12)):
            self.gate(p, 219, 100 + 50 * k ** 1.2, s)
        self.lamps = [(219 + s * a, b, q) for a, b, q in ((38, 112, .55), (62, 123, .8), (98, 143, 1.2)) for s in (-1, 1)]
        self.big = [(broad("maple", 138, LEAF["maple"], OAKB, 2, .10), 34, 136, False), (broad("maple", 132, LEAF["maple"], OAKB, 5, .10), 408, 134, True),
                    (broad("maple", 72, LEAF["maple"], OAKB, 3, .09), 112, 117, False)]

    def mount(self, p):
        top = peaks(71, 96, ((166, 14, 120),), 1.5)
        ground(p, top, "#8c7098", "#c494a0", 71, lit=.02, haze=("#ffcc98", .6), rough=.5)
        x = np.arange(W)
        for i in range(W):  # snow, ragged at its foot
            foot = 40 + 5 * math.sin(i * .5) + 4 * math.sin(i * .23 + 1)
            if top[i] < foot:
                p.line([(i, top[i]), (i, foot)], "#fff8f0" if i < 167 + 3 * math.sin(i) else "#d8c0d4", 0, .02)

    def pagoda(self, p, x, y):
        for i in range(4):
            w, yy = 21 - i * 4, y - i * 15
            p.rect(x - w * .6, yy - 9, x + w * .6, yy, "#c85c44", 0, .3); p.rect(x - 2, yy - 7, x + 2, yy, "#ffd880", .8)
            for q in (-.5, .5):
                p.rect(x + q * w - 1, yy - 7, x + q * w, yy - 3, "#ffd880", .7)
            p.poly([(x - w - 5, yy - 8), (x - w * .55, yy - 15), (x + w * .55, yy - 15), (x + w + 5, yy - 8)], "#6c3c50", 0, .3)
            p.line([(x - w - 6, yy - 9), (x - w - 3, yy - 8), (x + w + 3, yy - 8), (x + w + 6, yy - 9)], "#f0a078", 0, .3)
        p.line([(x, y - 76), (x, y - 58)], "#6c3c50", 0, .3)

    def gate(self, p, x, y, s):
        red, lite, dark = "#d83c28", "#ff8050", "#8c2024"
        w, h = 36 * s, 62 * s
        if s > 1:
            w, h = 41 * s, 64 * s
        for q in (-1, 1):
            a = x + q * w
            p.rect(a - 2.6 * s, y - h, a + 2.6 * s, y, red); p.rect(a - 2.6 * s, y - h, a - 1.6 * s, y, lite); p.rect(a + 1.7 * s, y - h, a + 2.6 * s, y, dark)
            p.rect(a - 3.4 * s, y - 5 * s, a + 3.4 * s, y, "#3c2830")
        p.rect(x - w - 5 * s, y - h * .80, x + w + 5 * s, y - h * .80 + 4 * s, red); p.line([(x - w - 5 * s, y - h * .8), (x + w + 5 * s, y - h * .8)], lite)
        p.poly([(x - w - 13 * s, y - h - 8 * s), (x - w * .5, y - h - 5 * s), (x + w * .5, y - h - 5 * s), (x + w + 13 * s, y - h - 8 * s), (x + w + 10 * s, y - h), (x - w - 10 * s, y - h)], red)
        p.line([(x - w - 14 * s, y - h - 9 * s), (x - w * .5, y - h - 6 * s), (x + w * .5, y - h - 6 * s), (x + w + 14 * s, y - h - 9 * s)], "#3c2830", w=max(1, int(2.4 * s)))
        p.line([(x - w - 10 * s, y - h), (x + w + 10 * s, y - h)], dark)
        p.rect(x - 3 * s, y - h, x + 3 * s, y - h * .8, "#3c2830"); p.rect(x - 1.6 * s, y - h + 2 * s, x + 1.6 * s, y - h * .84, "#ffd060")

    def stone_lamp(self, p, x, y, s):
        a, b, e = "#9c8c90", "#d8c8bc", "#5c4c58"
        p.rect(x - 5 * s, y - 3 * s, x + 5 * s, y, a); p.rect(x - 2 * s, y - 14 * s, x + 2 * s, y - 3 * s, a); p.line([(x - 2 * s, y - 14 * s), (x - 2 * s, y - 3 * s)], b)
        p.rect(x - 5 * s, y - 24 * s, x + 5 * s, y - 14 * s, a); p.rect(x - 3 * s, y - 22 * s, x + 3 * s, y - 16 * s, "#ffe490", 1)
        p.poly([(x - 9 * s, y - 23 * s), (x, y - 31 * s), (x + 9 * s, y - 23 * s)], e); p.line([(x - 9 * s, y - 23 * s), (x, y - 31 * s)], b)

    def sky(self, t):
        rgb = disc(self.grad("#6888b8", "#c0a0b4", "#ffc894", "#ffe4a4", bottom=96), 276, 52, 13, "#fff8dc", "#ffd890", .7, 8)
        return clouds(rgb, t, 72, "#e8a88c", "#fff0dc", .50, 16, y1=70, cells=6, cy=9, amount=.75)

    def dyn(self, p, t):
        for i, (tr, x, y, f) in enumerate(self.big):
            p.ell(x - 26, y - 3, x + 30, y + 3, "#5c2c1c")
            p.tree((swayed(tr[0], 2.2, t, i * .3), tr[1]), x, y, 1, f)
        for x, y, s in self.lamps:
            self.stone_lamp(p, x, y, s)

    def lights(self, t):
        return [(x, y - 18 * s, 52 * s, 36 * s, WARM, 1.0 * lantern_glow(t, i * .3), .16) for i, (x, y, s) in enumerate(self.lamps)] + [(262, 62, 180, 100, GOLD, .35, .05)]

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 75, "#ffdcac", 101, 7, .40, 28)
        return rays(rgb, 276, 52, "#ffcc78", .17, t, 1.6)

    def post(self, d, t):
        falling(d, t, 44, ("#e05a2c", "#f08c3c", "#ffc860", "#c83c24"), 21, 146, 40)


# ================================================================== 8
class Yew(Scene):
    """The chapel in the yews: rose window lit from inside, leaning graves, crows, a thin moon in the fog."""
    amb = (.58, .70, .72)
    bloom = 1.0

    def build(self, p):
        r = self.rng
        self.add_stars(50, 50)
        ground(p, ridge(83, 86, (8, 7), (30, 3)), "#24504c", "#4c8474", 83, lit=.05, haze=("#90c8a8", .5))
        mk = lambda h, s: yew(h, LEAF["yew"], YEWB, s, .28)
        woods(p, r, mk, 102, (42, 60), 17, "#78ac94", .50, .2)
        woods(p, r, mk, 110, (63, 81), 34, "#487c6c", .22, .5, skip=(196, 330))
        ground(p, ridge(85, 109, (12, 3), (50, 1)), "#183c30", "#4c7c50", 85, "#94c07c", tex=(70, 5))
        self.chapel(p, 262, 118)
        for y in range(118, H):
            k = (y - 118) / 32
            x, w = 262 - 40 * k * k, 6 + 22 * k
            for a in range(int(x - w), int(x + w)):
                if (a * 5 + y * 11) % 17 > 3:
                    p.dot(a, y, ("#6c7c70", "#84948 4".replace(" ", ""), "#5c6c64")[(a // 5 + y // 3) % 3])
        for x, y, s, lean, kind in ((96, 134, 1.1, -1, 0), (130, 126, .8, 1, 1), (160, 141, 1.2, 1, 2), (332, 131, 1, 1, 1), (362, 141, 1.2, -1, 0), (190, 127, .75, 0, 0), (306, 143, 1.1, 0, 2), (68, 145, 1.1, 1, 1)):
            self.grave(p, x, y, s, lean, kind)
        keep = lambda x, y: y > 118 and abs(x - (262 - 40 * ((y - 118) / 32) ** 2)) < 7 + 22 * (y - 118) / 32
        grass(p, r, 440, 112, 150, ("#183c30", "#2c5840", "#4c7c50", "#80ac68"), (2, 6), keep=keep)
        for _ in range(90):  # red yew berries
            p.dot(r.randint(0, W), r.randint(116, 149), "#e83c40")
        self.big = [(yew(146, LEAF["yew"], YEWB, 2, .36, .13), 30, 138), (yew(132, LEAF["yew"], YEWB, 3, .36, .12), 404, 134)]
        a = np.asarray(self.big[0][0][0]).copy()

    def chapel(self, p, x, y):
        a, b, e, dk = "#6c7c84", "#a8b8b0", "#44545c", "#28343c"
        def blocks(x0, y0, x1, y1):
            for j, yy in enumerate(range(int(y0), int(y1), 4)):
                for xx in range(int(x0) + (j % 2) * 3, int(x1), 7):
                    if (xx * 7 + yy * 3) % 5 < 2:
                        p.line([(xx, yy), (min(xx + 4, x1), yy)], e if (xx + yy) % 3 else b)
        p.poly([(x + 26, y), (x + 26, y - 38), (x + 40, y - 34), (x + 52, y - 26), (x + 64, y - 28), (x + 78, y - 14), (x + 82, y)], "#54646c")  # the fallen nave
        blocks(x + 28, y - 24, x + 72, y)
        for q in (36, 54):
            p.rect(x + q, y - 20, x + q + 7, y - 5, dk); p.ell(x + q, y - 24, x + q + 7, y - 16, dk)
        p.rect(x - 28, y - 46, x + 28, y, a); blocks(x - 28, y - 46, x + 28, y)
        p.poly([(x - 32, y - 45), (x, y - 86), (x + 32, y - 45)], a)
        p.line([(x - 32, y - 45), (x, y - 86)], "#e0ecd8", w=2); p.line([(x, y - 86), (x + 32, y - 45)], e, w=2)
        for q in (-1, 1):  # buttresses with their spires
            c0 = x + q * 31
            p.rect(c0 - 4, y - 58, c0 + 4, y, a); p.rect(c0 - 4, y - 58, c0 - 3, y, b); p.rect(c0 + 3, y - 58, c0 + 4, y, e)
            p.poly([(c0 - 5, y - 58), (c0, y - 74), (c0 + 5, y - 58)], e); p.line([(c0 - 5, y - 58), (c0, y - 74)], b)
        p.line([(x, y - 98), (x, y - 86)], b); p.line([(x - 4, y - 94), (x + 4, y - 94)], b)
        p.ell(x - 15, y - 65, x + 15, y - 35, e); p.ell(x - 13, y - 63, x + 13, y - 37, dk)  # the rose window
        for i in range(8):
            g = i * TAU / 8
            cx, cy = x + 8.2 * math.cos(g), y - 50 + 8.2 * math.sin(g)
            p.ell(cx - 3, cy - 3, cx + 2.6, cy + 2.6, ("#ff6c50", "#ffd060", "#60c8ff", "#70f0a0")[i % 4], 1)
        p.ell(x - 3.4, y - 53.4, x + 3, y - 47, "#fff0b0", 1)
        p.rect(x - 10, y - 20, x + 10, y, e); p.ell(x - 10, y - 30, x + 10, y - 12, e)
        p.rect(x - 7, y - 18, x + 7, y, "#ffb858", .55); p.ell(x - 7, y - 27, x + 7, y - 12, "#ffb858", .55)
        p.rect(x - 7, y - 20, x - 2, y, "#3c2820"); p.line([(x - 2, y - 26), (x - 2, y)], "#6c4838")
        r = random.Random(8)
        for q in (-27, -20, 17, 24, 33, 60, 70):  # ivy
            for j in range(r.randint(12, 34)):
                p.dot(x + q + 2 * math.sin(j * .5) + r.randint(-1, 1), y - 44 * (q < 30) - 22 * (q >= 30) + j, r.choice(("#2c6444", "#4c8c58", "#1c4834")))

    def grave(self, p, x, y, s, lean, kind):
        a, b, e = "#7c8c8c", "#c0ccc0", "#4c5c60"
        h, w = 20 * s, 6 * s
        X = lambda q, v: (x + q + lean * v * .12, y - v)
        p.ell(x - w * 1.6, y - 2, x + w * 2, y + 3, "#14302c")
        if kind == 2:  # a cross
            p.poly([X(-2 * s, 0), X(-2 * s, h * 1.25), X(2 * s, h * 1.25), X(2 * s, 0)], a)
            p.poly([X(-w, h * .75), X(-w, h), X(w, h), X(w, h * .75)], a); p.line([X(-2 * s, 0), X(-2 * s, h * 1.25)], b); p.line([X(-w, h), X(w, h)], b)
            return
        top = [X(-w, h * .8), X(-w * .6, h), X(w * .6, h), X(w, h * .8)] if kind == 0 else [X(-w, h * .7), X(0, h * 1.1), X(w, h * .7)]
        p.poly([X(-w, 0)] + top + [X(w, 0)], a); p.line([X(-w, 0)] + top[:-1], b); p.line([top[-1], X(w, 0)], e)
        for q in (.62, .48, .34):
            p.line([X(-w * .5, h * q), X(w * .5, h * q)], e)
        p.line([X(-w, 1), X(-w * .3, 3)], "#5c8c50")

    def sky(self, t):
        rgb = self.star_field(self.grad("#10283c", "#20504c", "#4c8c74", "#a0d0a0", bottom=98), t, .8)
        m = ((XX - 148) ** 2 + (YY - 30) ** 2 < 13 ** 2) & ~((XX - 142) ** 2 + (YY - 27) ** 2 < 12 ** 2)
        q = np.clip(1 - np.sqrt((XX - 148) ** 2 + (YY - 30) ** 2) / 60, 0, 1)[..., None]
        rgb = np.where(m[..., None], arr("#f8fcd8"), rgb + arr("#a0d8a0") * q * q * .55)
        return clouds(rgb, t, 81, "#1c4848", "#90c0a0", .48, 20, y1=74, cells=6, cy=9, amount=.7)

    def dyn(self, p, t):
        for i, (tr, x, y) in enumerate(self.big):
            p.ell(x - 40, y - 4, x + 44, y + 4, "#0c2820")
            p.tree((swayed(tr[0], 1.6, t, i * .3), tr[1]), x, y)
        for i, (x, y) in enumerate(((130, 109), (275, 49), (366, 113))):  # crows
            up = sin(t * 2 + i * .3) > .3
            p.ell(x - 3, y - 4, x + 3, y, "#141820"); p.ell(x + (1 if up else 2), y - (7 if up else 5), x + (5 if up else 6), y - (3 if up else 1), "#141820")
            p.line([(x - 6, y + 1), (x - 3, y - 2)], "#141820"); p.dot(x + 6, y - (5 if up else 2), "#c8a048")

    def lights(self, t):
        g = lantern_glow(t)
        return [(262, 112, 74, 40, WARM, 1.0 * g, .14), (262, 68, 52, 44, (.9, .8, .6), .5 * g, .12), (240, 138, 60, 20, WARM, .5 * g, 0), (148, 40, 170, 100, (.6, 1.0, .8), .28, 0)]

    def air(self, rgb, L, t):
        for i, col in enumerate(("#ff7850", "#ffd870", "#60c0ff", "#70f0a0")):  # the window's colours on the fog
            x0 = 262 - 26 - i * 9
            q = np.clip(1 - np.abs(XX - (262 - (YY - 68) * (.35 + i * .22))) / 6, 0, 1) * smooth(78, 100, YY) * np.clip((146 - YY) / 40, 0, 1)
            rgb = rgb + arr(col) * (q * (.20 + .05 * sin(t + i * .25)))[..., None]
        rgb = mist(rgb, L, t, 85, "#a8d8c0", 108, 9, .55, 40)
        return mist(rgb, L, t, 86, "#80b8a0", 132, 9, .40, 60, 6)

    def post(self, d, t):
        fireflies(d, t, 18, (30, 90, 400, 140), "#c8ffd0", 25, (90, 160, 120))


# ================================================================== 9
class OldGrowth(Scene):
    """Under the old growth: trunks as wide as houses going up out of sight, glowing shelves, a white stag in the one shaft of light."""
    amb = (.56, .72, .64)
    bloom = 1.0

    def build(self, p):
        r = self.rng
        p.rect(0, 0, W, H, "#1c4c40", 0, .1)
        for col, n, w, base in (("#58a084", 15, (7, 13), 104), ("#36745c", 9, (14, 22), 110)):  # trunks lost in green air
            for i in range(n):
                x, ww = (i + r.random() * .7) * W / n, r.randint(*w)
                b, a = c(col), mixc(col, "#0c2820", .22)
                p.poly([(x - ww / 2, 0), (x + ww / 2, 0), (x + ww / 2 + 1, base - 8), (x + ww * .9, base + 3), (x - ww * .9, base + 3), (x - ww / 2 - 1, base - 8)], a, 0, .1)
                p.rect(x - ww / 2, 0, x - ww / 2 + ww * .3, base - 6, b, 0, .1)
                for q in range(3):
                    yy = r.randint(6, 70)
                    p.poly([(x, yy), (x + r.choice((-1, 1)) * r.randint(14, 26), yy + 3), (x, yy + 5)], a, 0, .1)
            p.rect(0, base, W, H, mixc(col, "#0c2820", .15), 0, .2)
        ground(p, ridge(95, 111, (12, 4), (50, 1)), "#12382a", "#3c7848", 95, "#80b868", tex=(70, 5))
        self.trunk(p, 66, 66, 134, 1)
        self.trunk(p, 372, 78, 138, 2)
        self.trunk(p, 168, 34, 119, 3)
        self.trunk(p, 298, 28, 117, 4)
        for x0, y0, x1, y1, w in ((106, 128, 176, 143, 8), (320, 132, 250, 147, 8), (30, 132, -10, 148, 8)):  # roots over the floor
            im, d = _new(abs(x1 - x0) + 20, 40)
            s = min(x0, x1) - 10
            limb(d, x0 - s, 8, x1 - s, 8 + y1 - y0, w, 2, ramp(YEWB), r, 5)
            p.stamp(im, s, y0 - 8)
            for q in range(0, abs(x1 - x0), 3):
                a = x0 + (1 if x1 > x0 else -1) * q
                p.dot(a, y0 + (y1 - y0) * q / abs(x1 - x0) + 5 * math.sin(q / abs(x1 - x0) * math.pi) - w * .4, "#68a850")
        grass(p, r, 330, 112, 150, ("#12382a", "#24583c", "#3c7848", "#70a858"), (2, 6))
        for x, y, s in ((118, 141, 17), (142, 149, 13), (30, 147, 15), (322, 147, 16), (420, 149, 14), (262, 147, 11), (206, 148, 12), (288, 124, 9)):
            fern(p, x, y, s, "#1c5038", "#68b068")
        self.caps = []
        for x, y, n in ((94, 60, 3), (96, 86, 4), (44, 104, 3), (338, 66, 4), (342, 98, 3), (180, 82, 3), (398, 52, 3), (290, 78, 2)):
            for i in range(n):
                self.caps.append((x + (i % 2) * 3, y + i * 7, 11 - i * 2, r.random()))
        self.shrooms = [(r.choice((r.uniform(100, 160), r.uniform(260, 330), r.uniform(4, 30))), r.randint(130, 147), r.randint(3, 7), r.random()) for _ in range(17)]

    def trunk(self, p, x, w, base, seed):
        r = random.Random(seed)
        bk = ramp("1c1014 3c1c1c 602c24 8c4834 b8704c")
        for y in range(0, base + 1):
            flare = w * .55 * max(0, (y - base + 34) / 34) ** 2.4
            a, b = x - w / 2 - flare, x + w / 2 + flare
            for xx in range(int(a), int(b) + 1):
                u = (xx - a) / (b - a)
                g = math.sin(u * w * .62 + 1.4 * math.sin(y * .045 + seed) + .5 * math.sin(y * .13 + u * 9))
                v = 3.6 - 3.6 * u + g * .95 + (.6 if (xx * 7 + y * 3) % 23 == 0 else 0)
                p.dot(xx, y, bk[max(0, min(4, int(v)))]) if 0 <= xx < W else None
            for e, sgn in ((a, 1), (b, -1)):  # moss up the sides
                n = int(3 + 2 * math.sin(y * .3 + seed) + max(0, (y - base + 30) / 8))
                for q in range(n):
                    if r.random() < .75:
                        X = int(e + sgn * q)
                        if 0 <= X < W:
                            p.dot(X, y, r.choice(("#3c7840", "#5c9c4c", "#28583a") if sgn > 0 else ("#24503a", "#386c44", "#1c4030")))

    def sky(self, t):
        return self.grad("#1c4c40", "#58a084")

    def dyn(self, p, t):
        for x, y, w, ph in self.caps:
            g = .6 + .4 * sin(t + ph)
            p.ell(x - w * .6, y - 1, x + w * .8, y + 3, mixc("#1c7868", "#50c0a0", g), .5)
            p.ell(x - w * .6, y - 2, x + w * .8, y + 1, mixc("#58d0a8", "#d8fff0", g), .75 + .25 * g)
        for x, y, h, ph in self.shrooms:
            g = .6 + .4 * sin(t + ph)
            p.line([(x, y), (x, y - h)], "#b0f0d8", .6); p.ell(x - h * .6, y - h - 2, x + h * .6, y - h + 1, mixc("#40c0a0", "#c8fff0", g), 1)
        self.stag(p, 232, 126, t)

    def stag(self, p, x, y, t):
        a, b, e = "#d8ecdc", "#9cc0b0", "#6c9488"
        n = round(.8 * sin(t))
        for q in (-13, -9, 10, 14):
            p.line([(x + q, y - 14), (x + q + (1 if q in (-9, 14) else 0), y - 7), (x + q, y)], e if q in (-9, 10) else b, .05, w=2)
        p.ell(x - 17, y - 25, x + 17, y - 11, b, .05); p.ell(x - 15, y - 25, x + 15, y - 16, a, .10)
        p.poly([(x + 9, y - 24), (x + 17, y - 38 + n), (x + 23, y - 36 + n), (x + 17, y - 15)], a, .10)
        p.poly([(x + 15, y - 41 + n), (x + 21, y - 43 + n), (x + 30, y - 37 + n), (x + 28, y - 35 + n), (x + 19, y - 35 + n)], a, .10)
        p.dot(x + 22, y - 39 + n, "#102820"); p.line([(x + 14, y - 41 + n), (x + 11, y - 43 + n)], b, .08); p.line([(x - 17, y - 21), (x - 20, y - 17)], a, .1)
        for s, dx in ((1, 0), (1, 5)):  # antlers, lit
            X, Y = x + 17 + dx * .6, y - 42 + n
            for pts in (((0, 0), (-5, -8), (-4, -17), (2, -22)), ((-5, -8), (-11, -12)), ((-4, -14), (-10, -20)), ((-4, -17), (-1, -24))) if dx == 0 else (((0, 0), (6, -7), (6, -16), (1, -21)), ((6, -8), (12, -12)), ((6, -14), (12, -19))):
                p.line([(X + u, Y + v) for u, v in pts], "#e8fff0", .7)

    def lights(self, t):
        out = [(232, 104, 90, 62, (.8, 1.0, .75), .6, .08)]
        for x, y in ((98, 92), (342, 88), (180, 92), (130, 140), (300, 140), (396, 58), (48, 110)):
            out.append((x, y, 34, 30, (.35, 1.0, .78), .7 + .25 * sin(t + x * .01), .10))
        return out

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 95, "#90d8b0", 106, 10, .50, 34)
        rgb = shafts(rgb, "#d8ffb8", .42, t, ((168, 26), (222, 9)), .45, 128)
        rgb = shafts(rgb, "#a8e8b0", .14, t + .3, ((76, 10), (300, 12), (372, 8)), .45, 118)
        return mist(rgb, L, t, 96, "#68b898", 134, 8, .28, 50, 6)

    def post(self, d, t):
        fireflies(d, t, 44, (10, 24, 420, 142), "#d8ffe8", 31, (90, 190, 150))


# ================================================================== 10
class Ironwood(Scene):
    """The iron vale: metal-leafed trees that draw the lightning, rust bleeding from the cliffs, a forge glow under the storm."""
    amb = (.74, .78, .88)
    bloom = 1.0
    BOLT = ((0, 1.0), (.05, .35), (.10, .85), (.16, .5), (.24, .2), (.32, .0))

    def flash(self, t):
        q = (t - .30) % 1
        return float(np.interp(q, [a for a, _ in self.BOLT], [b for _, b in self.BOLT])) if q < .32 else 0.0

    def build(self, p):
        r = self.rng
        ground(p, peaks(103, 104, ((70, 34, 90), (170, 62, 70), (330, 26, 100), (430, 50, 60)), 5), "#38465c", "#7888a0", 103, lit=.12, rim="#b0c4d8", haze=("#d88858", .55), slope=1.2)
        ground(p, peaks(105, 108, ((10, 62, 60), (120, 78, 60), (250, 82, 60), (390, 66, 80)), 4), "#28344a", "#5c6c84", 105, lit=.3, rim="#94a8c0", haze=("#a86850", .35), slope=1.2)
        for x, y, n in ((66, 52, 26), (336, 46, 34), (322, 58, 24), (386, 78, 18), (18, 78, 18)):  # rust seams, still hot
            for i in range(n):
                p.rect(x + 4 * math.sin(i * .45) + i * .3, y + i, x + 4 * math.sin(i * .45) + i * .3 + (i % 5 == 0), y + i, ("#ff9848", "#e8683c", "#b84c34")[(i // 4) % 3], .75)
        mk = lambda h, s: iron(h, LEAF["iron"], IRONB, s, .2)
        woods(p, r, mk, 108, (39, 54), 15, "#7c7484", .42, .3)
        ground(p, ridge(107, 109, (12, 3), (50, 1.5)), "#2c3844", "#6c7c80", 107, "#a8bcc0", tex=(70, 5))
        for x, y, w, h in ((150, 124, 38, 22), (178, 128, 22, 13), (296, 121, 30, 17), (258, 149, 20, 8), (84, 149, 18, 7), (350, 149, 24, 9)):
            lc.boulder(p, x, y, w, h, "#343e4c", "#647484", "#b8ccd8")
            for i in range(int(h * .6)):
                p.dot(x + w * .1 + 2 * math.sin(i * .8), y - h * .7 + i, "#e07840", .4)
        grass(p, r, 330, 111, 150, ("#2c3844", "#4c5c60", "#7c9094", "#b0c8c8"), (2, 5))
        self.cart(p, 218, 134)
        self.near = [(iron(146, LEAF["iron"], IRONB, 1, .22), 44, 137), (iron(118, LEAF["iron"], IRONB, 2, .22), 104, 123), (iron(150, LEAF["iron"], IRONB, 3, .22), 392, 138), (iron(112, LEAF["iron"], IRONB, 4, .22), 332, 121)]

    def cart(self, p, x, y):
        for i in range(-216, 216, 9):  # rails into the vale
            p.line([(x + i, y + 2), (x + i + 5, y + 5)], "#6c5448", w=2)
        for q in (1, 5):
            p.line([(0, y + q), (W, y + q)], "#94a4b0"); p.line([(0, y + q + 1), (W, y + q + 1)], "#38424c")
        p.poly([(x - 18, y - 19), (x + 18, y - 19), (x + 13, y - 4), (x - 13, y - 4)], "#5c5054"); p.poly([(x - 18, y - 19), (x - 9, y - 19), (x - 7, y - 4), (x - 13, y - 4)], "#8c8080")
        p.rect(x - 19, y - 21, x + 19, y - 18, "#a87050"); p.line([(x - 19, y - 21), (x + 19, y - 21)], "#f0b080")
        for q in (-9, 9):
            p.ell(x + q - 5, y - 6, x + q + 5, y + 4, "#28303c"); p.ell(x + q - 3, y - 4, x + q + 3, y + 2, "#94a4b0"); p.dot(x + q, y - 1, "#28303c")
        for a, b, s in ((-10, -23, 5), (0, -25, 6), (9, -23, 5), (4, -22, 4)):
            p.ell(x + a - s, y + b - s * .6, x + a + s, y + b + s * .6 + 1, "#ff8c44" if a != 0 else "#ffb868", .8)

    def sky(self, t):
        rgb = self.grad("#1c2438", "#34405c", "#7c6474", "#e0885c", "#ffb878", bottom=102)
        rgb = clouds(rgb, t, 101, "#28304a", "#8c94b0", .36, 34, y1=82, cells=5, cy=12, amount=.95)
        f = self.flash(t)
        if f:
            q = np.clip(1 - np.sqrt(((XX - 236) / 170) ** 2 + ((YY - 20) / 70) ** 2), 0, 1)
            rgb = rgb + arr("#c0d8ff") * (q * f * .8)[..., None]
        return rgb

    def dyn(self, p, t):
        for i, (tr, x, y) in enumerate(self.near):
            p.ell(x - 24, y - 3, x + 28, y + 3, "#1c2630")
            p.tree((swayed(tr[0], 1.0, t, i * .3), tr[1]), x, y)

    def lights(self, t):
        f = self.flash(t)
        g = lantern_glow(t)
        return [(218, 112, 70, 40, (1.0, .55, .28), 1.0 * g, .16), (216, 100, 230, 60, (1.0, .6, .4), .30, 0), (236, 40, 300, 130, (.75, .88, 1.0), .9 * f, 0)]

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 105, "#c89480", 106, 8, .45, 46)
        rn = lc.dsin((XX * .9 + YY * .45) * 1.7 + 3 * np.floor((XX + YY * .5) / 7)) * lc.dsin((YY - 150 * t * 3 + 31 * np.floor((XX + YY * .5) / 5)) * TAU / 37.5)
        return rgb + arr("#a0b8d0") * ((rn > .90) * .26)[..., None]

    def post(self, d, t):
        f = self.flash(t)
        if f > .3:  # the bolt, into the tallest crown's tip and out over the ridge
            r = random.Random(4)
            for pts, w in (([(262, 0), (250, 14), (258, 24), (240, 40), (247, 52), (232, 70), (236, 80)], 2), ([(250, 30), (226, 44), (216, 58)], 1), ([(244, 46), (268, 62), (272, 72)], 1)):
                d.line(pts, fill=(160, 196, 255), width=w + 1); d.line(pts, fill=(250, 252, 255), width=max(1, w - 1))
        for i, (tr, x, y) in enumerate(self.near):  # St Elmo's fire on the tips
            if sin(t * 3 + i * .31) > -.2:
                a, b = x, y - tr[0].height + 1
                for q, w in ((0, 0), (-1, 1), (1, 1), (0, -1), (0, 2)):
                    d.point((a + q, b + w + 2), fill=(220, 240, 255) if q == w == 0 else (130, 180, 250))
        r = random.Random(17)
        for i in range(30):  # sparks off the hot ore
            q = (t * r.choice((1, 2)) + r.random()) % 1
            x, y = 218 + r.uniform(-16, 16) + 18 * q + 4 * sin(q * 2 + i), 110 - q * r.uniform(30, 90)
            if q < .85:
                d.point((x, y), fill=c(("#fff0b0", "#ffb050", "#f06c38")[int(q * 3)]))


# ================================================================== 11
class Elderwood(Scene):
    """The elder circle: the first tree, its heart alight, rune stones and drifting lamps about it, the sky pouring in."""
    amb = (.62, .56, .82)
    bloom = 1.1

    def build(self, p):
        r = self.rng
        self.add_stars(130, 80)
        ground(p, peaks(113, 104, ((60, 60, 70), (160, 76, 60), (300, 70, 70), (400, 52, 80)), 4), "#30245c", "#6448a0", 113, lit=.05, rim="#b08cf0", haze=("#8c60d0", .5))
        mk = lambda h, s: broad("elder", h, LEAF["elder"], ELDERB, s, .07, dab=(1.6, 2.4))
        woods(p, r, mk, 104, (42, 57), 32, "#7450b0", .52, .1)
        x = np.arange(lc.W)
        ground(p, 111 - 7 * dexp(-((x - 216) / 70.0) ** 2) + ridge(115, 0, (30, 1.4)), "#241c4c", "#5c4898", 115, "#c0a0ff", tex=(70, 5))
        self.stones = [(62, 131, 14, 34), (112, 121, 11, 28), (320, 121, 11, 28), (370, 131, 14, 34), (142, 143, 15, 32), (292, 143, 15, 32)]
        for rx, ry, col in ((104, 19, "#7c5cd0"), (99, 17.6, "#3c2c70")):  # the ring in the turf
            for i in range(900):
                a = i / 900 * TAU
                p.dot(216 + rx * math.cos(a), 129 + ry * math.sin(a), col, .3 if ry > 18 else 0)
        grass(p, r, 380, 110, 150, ("#241c4c", "#3c2f74", "#6450a8", "#a488e0"), (2, 6))
        for _ in range(90):
            x, y = r.randint(0, W), r.randint(114, 149)
            p.dot(x, y - 2, r.choice(("#f0c8ff", "#a0f0ff", "#ffffff")), .7); p.line([(x, y - 1), (x, y)], "#4c3c88")
        for x, y, s in ((24, 146, 14), (404, 147, 14), (186, 148, 11), (250, 148, 11)):
            fern(p, x, y, s, "#3c2c78", "#9474d8")
        self.shrooms = [(r.choice((r.uniform(6, 50), r.uniform(384, 428), r.uniform(150, 190), r.uniform(244, 284))), r.randint(126, 147), r.randint(4, 9), r.random()) for _ in range(16)]
        self.great = broad("elder", 140, LEAF["elder"], ELDERB, 3, .18, dab=(2.6, 4.6))
        self.side = [(broad("elder", 104, LEAF["elder"], ELDERB, 5, .10), 8, 124), (broad("elder", 104, LEAF["elder"], ELDERB, 6, .10), 426, 124)]

    def sky(self, t):
        rgb = self.star_field(self.grad("#0c0830", "#281860", "#5c34a0", "#a868d0", bottom=102), t)
        for i, (col, y0, k) in enumerate((("#48f0d8", 30, .55), ("#c060ff", 20, .60), ("#ff80d0", 40, .32))):  # the aurora
            b = y0 + 12 * lc.dsin(XX * .016 + i * 2 + TAU * t) + 6 * lc.dsin(XX * .041 - TAU * t + i)
            d = YY - b
            q = np.where(d > 0, np.clip(1 - d / 10, 0, 1), np.clip(1 + d / 46, 0, 1) ** 2)
            q = q * (.62 + .38 * lc.dsin(XX * .33 + 3 * lc.dsin(XX * .05 + TAU * t) + i))
            rgb = rgb + arr(col) * (q * k)[..., None]
        return disc(rgb, 92, 26, 10, "#fff0ff", "#d0a0ff", .5, 5)

    def dyn(self, p, t):
        for i, (tr, x, y) in enumerate(self.side):
            p.tree((swayed(tr[0], 1.8, t, i * .4), tr[1]), x, y, 1, i == 1)
        for i, (x, y, w, h) in enumerate(self.stones[:4]):
            self.stone(p, x, y, w, h, i, t)
        p.ell(150, 114, 282, 130, "#1c143c")
        im = swayed(self.great[0], 1.4, t)
        p.tree((im, self.great[1]), 216, 126)
        g = .7 + .3 * sin(t)
        for s, hh in ((5.5, 32), (3.6, 25), (1.8, 16)):  # the heart between its trunks
            p.poly([(216 - s, 84), (216, 84 - hh * .5), (216 + s, 84), (216, 84 + hh * .5)], {5.5: "#a050f0", 3.6: "#f0a0ff", 1.8: "#ffffff"}[s], .6 + .4 * g)
        r = random.Random(3)
        for i in (0, 1, 2, 3, 4, 6, 7, 8, 9, 10):  # lamps hung in the crown
            x, y = 216 + (i - 5) * 15 + r.uniform(-3, 3), 62 - abs(i - 5) * 1.0
            ln = 8 + (i * 7) % 13
            q = 1.6 * sin(t + i * .17)
            p.line([(x, 28), (x + q, y + ln)], "#9c84c8"); b = .7 + .3 * sin(t * 2 + i * .23)
            p.ell(x + q - 2, y + ln, x + q + 2, y + ln + 4, mixc("#50c8e8", "#e0ffff", b) if i % 2 else mixc("#e090f0", "#fff0ff", b), 1)
        p.stamp(im.crop((0, 0, im.width, int(im.height * .42))), 216 - self.great[1], 126 - im.height + 1)
        for i in range(7):  # light running down the roots
            a = -66 + i * 22
            for q in range(18):
                k = q / 17
                if sin(t * 2 - k * .9 + i * .1) > .2:
                    p.dot(216 + a * (.16 + k * .84), 122 + 12 * k * (1 - abs(a) / 120) + 1.4 * math.sin(k * 9 + i), "#f0b0ff", 1)
        for i, (x, y, w, h) in enumerate(self.stones[4:]):
            self.stone(p, x, y, w, h, i + 4, t)
        for x, y, h, ph in self.shrooms:
            b = .6 + .4 * sin(t + ph)
            p.line([(x, y), (x, y - h)], "#d0b8ff", .5); p.poly([(x - h * .6, y - h + 1), (x, y - h - 4), (x + h * .6, y - h + 1)], mixc("#4890d8", "#a0f8ff", b), 1)

    def stone(self, p, x, y, w, h, i, t):
        g = .5 + .5 * sin(t - i * .16)
        p.ell(x - w * .8, y - 2, x + w * .9, y + 3, "#1c143c")
        p.poly([(x - w / 2, y), (x - w * .40, y - h * .82), (x + w * .05, y - h), (x + w * .42, y - h * .78), (x + w / 2, y)], "#483c78")
        p.poly([(x - w / 2, y), (x - w * .40, y - h * .82), (x + w * .05, y - h), (x - w * .08, y)], "#7c6cb8")
        p.line([(x - w * .40, y - h * .82), (x + w * .05, y - h), (x + w * .42, y - h * .78)], "#d0bcff")
        col = mixc("#a050f0", "#ffe8ff", g)
        marks = (((0, .78, 0, .42), (0, .78, .24, .64), (0, .62, .24, .48)), ((-.2, .74, .2, .54), (.2, .74, -.2, .54), (0, .5, 0, .3)), ((0, .78, 0, .36), (-.22, .66, .22, .66), (-.22, .5, .22, .42)))[i % 3]
        for a, b, e, f in marks:
            p.line([(x + a * w, y - b * h), (x + e * w, y - f * h)], col, .5 + .5 * g)

    def lights(self, t):
        out = [(216, 84, 110, 72, (.95, .62, 1.0), 1.1 + .15 * sin(t), .16), (216, 22, 190, 56, (.95, .75, 1.0), .75, 0), (216, 130, 130, 30, (.8, .5, 1.0), .5, 0)]
        return out + [(x, y - h * .5, 34, 28, (.8, .55, 1.0), .5 + .35 * sin(t - i * .16), .10) for i, (x, y, w, h) in enumerate(self.stones)]

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 115, "#b090f0", 106, 8, .45, 36)
        return mist(rgb, L, t, 116, "#8c70d8", 138, 7, .25, 50, 6)

    def post(self, d, t):
        fireflies(d, t, 34, (10, 50, 420, 142), "#f4e0ff", 41, (170, 110, 230))
        r = random.Random(5)
        for i in range(26):  # sparks climbing out of the heart
            q = (t + r.random()) % 1
            x, y = 216 + r.uniform(-60, 60) * (.3 + q) + 5 * sin(q * 2 + i * .1), 118 - q * 90
            if q < .9:
                d.point((x, y), fill=c(("#a0f8ff", "#f0c0ff")[i % 2]))


# ================================================================== 12
class DriftwoodCove(Scene):
    """A bay at the world's edge, bright noon: turquoise water running up white sand, a wreck's bow, palms, and the tide's
    logs heaped along the shore, every wood there is."""
    amb = (.86, .86, .92)
    shore = 78
    water = ("#0c8ca8", .40)
    bloom = .6
    PALM, TRUNK = "143c34 1f5c3c 3c8440 78b048 c8dc68", "3c2820 6c4a34 9c7450 cca478"
    WOODS = (("3c2418 6c442a 94663c c08c58", "#e4bc84"), ("8c8478 b8b0a0 dcd6c8 f8f4e8", "#f4e4c0"), ("3c1814 6c2c20 94442c c06c48", "#eca070"),
             ("40402c 6c6a44 94905c c0ba80", "#dcd094"), ("482410 844418 b86c28 e49c4c", "#f8cc88"), ("342820 584434 7c6448 a88c64", "#d4ac78"))

    def build(self, p):
        r = self.rng
        ground(p, peaks(121, 78, ((70, 56, 60), (106, 66, 50), (150, 72, 40)), 3), "#5c9cb0", "#8cc0c0", 121, lit=.05, haze=("#b8e4ec", .55))
        ground(p, peaks(122, 78, ((330, 66, 50), (372, 58, 60)), 3), "#5494ac", "#84bcbc", 122, lit=.05, haze=("#b8e4ec", .45))
        p.rect(0, 79, W, H, WATER)
        x = np.arange(lc.W)
        self.bank = bank = 124 - 21 * (1 - smooth(20, 170, x)) - 19 * smooth(250, 420, x) + 1.6 * lc.dsin(x * .05) + .8 * lc.dsin(x * .13 + 1)
        ground(p, bank, "#ecc888", "#fff6d4", 123, "#fffbe8", tex=(50, 4))
        lower = lambda X, Y: Y > bank[int(min(max(X, 0), 575))] + 5
        for _ in range(260):  # ripples and shells in the sand
            a, b = r.randint(0, W), r.randint(106, 149)
            if lower(a, b):
                p.line([(a, b), (a + r.randint(1, 5), b)], r.choice(("#dcb478", "#fffbe8", "#e4c088")))
        for _ in range(26):
            a, b = r.randint(0, W), r.randint(110, 148)
            if lower(a, b):
                p.dot(a, b, r.choice(("#ff9c8c", "#ffffff", "#f8c0d0"))); p.dot(a + 1, b, "#e8d0b8")
        bare = np.asarray(p.img).copy()
        self.wreck(p, 268, 120)
        for i, (a, b, ln, w, k, tilt) in enumerate(((150, 127, 62, 8, 5, -2), (54, 118, 50, 7, 3, 2), (28, 131, 74, 11, 0, -3), (96, 137, 82, 12, 1, 4), (70, 124, 56, 9, 4, -2),
                                                    (196, 142, 88, 13, 2, -4), (300, 146, 84, 12, 0, 3), (340, 134, 60, 10, 1, -3), (330, 126, 46, 8, 4, 2))):
            self.log(p, a, b, ln, w, k, tilt, i)
        self.snag(p, 232, 134)
        for a, b, s in ((12, 146, 9), (388, 143, 10), (420, 148, 11), (138, 148, 8)):  # sea oats
            for q in range(9):
                e = (q - 4) / 4
                p.line([(a + e * 3, b), (a + e * s * .6, b - s * (1.3 - abs(e) * .5)), (a + e * s, b - s * (1.3 - abs(e) * .3))], ("#6c8c48", "#a0b060", "#d8cc84")[q % 3])
        self.dry = ~(np.asarray(p.img) != bare).any(-1)  # the waves run round what stands on the beach
        self.palms = [(palm(96, self.PALM, self.TRUNK, 3, .10), 82, 116, .3), (palm(116, self.PALM, self.TRUNK, 1, .22), 18, 138, 0), (palm(92, self.PALM, self.TRUNK, 4, -.08), 366, 118, .55),
                      (palm(118, self.PALM, self.TRUNK, 2, -.20), 420, 136, .15)]

    def log(self, p, x, y, ln, w, k, tilt, seed):
        """A log lying on the sand, its cut end towards you: rings, a stub of a bough, the sand it has pushed up."""
        r, (bark, cut) = random.Random(seed), self.WOODS[k]
        im = Image.new("RGBA", (ln + 24, w * 3 + abs(tilt) + 8))
        d, y0 = ImageDraw.Draw(im), im.height - w / 2 - 3 - abs(tilt) / 2
        limb(d, 6, y0 + tilt / 2, ln + 6, y0 - tilt / 2, w, w * .82, ramp(bark), r, -1)
        a = ln * r.uniform(.45, .7)
        limb(d, a, y0 - w * .3, a + w * .9, y0 - w * 1.5, w * .4, 1.5, ramp(bark), r)
        d.ellipse((6 - w * .36, y0 + tilt / 2 - w * .5, 6 + w * .36, y0 + tilt / 2 + w * .5), fill=c(cut) + (255,), outline=ramp(bark)[0] + (255,))
        if w > 7:
            d.ellipse((6 - w * .17, y0 + tilt / 2 - w * .25, 6 + w * .17, y0 + tilt / 2 + w * .25), outline=tuple(int(v * .74) for v in c(cut)) + (255,))
        p.ell(x - 4, y - 3, x + ln + 6, y + 3, "#d0a468")
        p.stamp(im, x - 6, y - im.height + 3)
        for i in range(ln):  # drifted sand along its foot
            if r.random() < .6:
                p.dot(x + i, y + r.randint(-1, 1), r.choice(("#fff6d4", "#ecc888")))

    def snag(self, p, x, y):
        """A whole tree the sea has stripped, stuck where it stood when the water went out."""
        im = Image.new("RGBA", (90, 78))
        d, r, bk = ImageDraw.Draw(im), random.Random(4), ramp("6c6054 a0927c ccbea4 f4ead4")
        limb(d, 40, 76, 46, 8, 11, 4, bk, r, 3)
        for a, b, e, f, w in ((45, 44, 72, 20, 5), (43, 34, 16, 18, 4), (70, 22, 84, 24, 2), (64, 27, 66, 6, 2.5), (22, 21, 8, 24, 2), (28, 24, 26, 6, 2), (46, 16, 56, 2, 2)):
            limb(d, a, b, e, f, w, 1, bk, r)
        roots(d, 40, 76, 11, bk, r, 5, 1.5)
        p.ell(x - 16, y - 3, x + 22, y + 3, "#d0a468")
        p.stamp(im, x - 40, y - 76)

    def wreck(self, p, x, y):
        """A ship's bow, planks sprung, her ribs bare behind it."""
        for i in range(8):  # ribs
            hh, a = 30 - abs(i - 2) * 2.4, x + 34 + i * 9
            for s, col in ((1, "#4c342c"), (0, "#8c6448")):
                p.line([(a + s, y), (a + 3 + s, y - hh * .5), (a + 9 + s, y - hh)], col, w=2)
        p.line([(x + 20, y - 3), (x + 106, y + 1)], "#6c4838", w=2)
        for j in range(9):  # her side, plank by plank
            yy, a, b = y - j * 4, x - 6 - j * 2.2, x + 44 - (j * 7) % 13 - j
            for i in range(int(a), int(b)):
                v = (i * 5 + j * 11) % 17
                p.rect(i, yy - 3, i, yy, "#8c5c40" if v else "#5c3c30"); p.dot(i, yy - 3, "#c8906c" if j > 2 else "#a87454"); p.dot(i, yy, "#4c302a")
        p.line([(x - 4, y + 1), (x - 28, y - 40)], "#5c3c30", w=3); p.line([(x - 5, y), (x - 29, y - 40)], "#c8906c")
        p.line([(x - 28, y - 39), (x - 50, y - 50)], "#5c3c30", w=2); p.line([(x - 28, y - 40), (x - 50, y - 51)], "#b88460")
        for a, b in ((x + 4, y - 22), (x + 16, y - 11)):  # holes stove in her
            p.ell(a, b, a + 9, b + 6, "#241820"); p.line([(a + 2, b + 1), (a + 6, b + 5)], "#6c4838")
        p.line([(x + 30, y - 6), (x + 44, y - 66)], "#5c3c30", w=3); p.line([(x + 29, y - 6), (x + 43, y - 66)], "#c8906c")
        p.line([(x + 24, y - 54), (x + 62, y - 46)], "#8c6448", w=2)

    def sail(self, p, x, y, t):
        for i in range(34):  # a rag of sail on the broken yard
            k = i / 33
            ln = 26 - 16 * abs(k - .4) - (i * 7) % 6
            s = 2.4 * sin(t - k * .5)
            for j in range(int(ln)):
                q = j / ln
                p.dot(x + 26 + i + s * q, y - 53 + k * 7 + j, "#f4ead8" if (sin(t - k * .7 - q * .3) > -.2) else "#d0c0b0")

    def sky(self, t):
        rgb = disc(self.grad("#2478c4", "#4ca8e0", "#98d8ec", "#e4f4e8", bottom=78), 318, 18, 9, "#ffffff", "#fff0b8", .75, 9)
        return clouds(rgb, t, 125, "#a8cce4", "#ffffff", .40, 16, y1=70, cells=5, cy=8, amount=.85)

    def dyn(self, p, t):
        for n, (off, amp) in enumerate(((0, 3.4), (-11, 1.6), (-24, 1.0))):  # the wave running up the sand, and the next ones
            run = off + amp * sin(t + n * .33)
            top = self.bank[:W] + run + 1.2 * lc.dsin(np.arange(W) * .09 + n * 2) + .8 * lc.dsin(np.arange(W) * .23 + TAU * t)
            if n == 0:  # wet sand it has left, then the sheet of water
                low = self.bank[:W] + 4.6
                p.paste((V.Y >= self.bank[:W] - 4) & (V.Y < low) & (V.Y >= top) & self.dry, arr("#dcb47c") * np.ones((H, W, 1)), 0, 1)
                p.paste((V.Y >= self.bank[:W] - 6) & (V.Y < top) & self.dry, arr("#7cd0d0") * np.ones((H, W, 1)), 0, 1)
            broken = lc.dsin(np.arange(W) * .031 + n * 1.7) + .5 * lc.dsin(np.arange(W) * .17 + n) > (-9, -.1, .3)[n]
            p.paste((V.Y >= top - (2.2, 1, 1)[n]) & (V.Y < top + (.8, .3, 0)[n]) & broken & self.dry, arr("#ffffff") * np.ones((H, W, 1)), .25, 1)
        self.sail(p, 268, 120, t)
        for i, (tr, x, y, ph) in enumerate(self.palms):
            p.ell(x - 26, y - 3, x + 30, y + 3, "#d0a468")
            p.tree((swayed(tr[0], 4.6 if tr[0].height > 125 else 3.2, t, ph), tr[1]), x, y)
        x = 176 + 16 * sin(t)  # a crab
        p.rect(x, 147, x + 7, 149, "#e05a3c"); p.line([(x + 1, 146), (x + 6, 146)], "#ff9c74")
        for q in (-2, 9):
            p.rect(x + q, 145 - (sin(t * 6) > 0), x + q + 1, 146 - (sin(t * 6) > 0), "#ff7c54")
        self.gull(p, 106, 126, t, 1); self.gull(p, 362, 124, t + .4, -1)

    def gull(self, p, x, y, t, e):
        look = e if sin(t) > -.5 else -e
        p.line([(x - 1, y), (x - 1, y - 3)], "#e88c40"); p.line([(x + 2, y), (x + 2, y - 3)], "#e88c40")
        p.poly([(x - e * 9, y - 6), (x - e * 3, y - 9), (x + e * 5, y - 9), (x + e * 5, y - 4), (x - e * 3, y - 3)], "#ffffff")
        p.poly([(x - e * 10, y - 6), (x - e * 3, y - 9), (x + e * 2, y - 8), (x - e * 4, y - 5)], "#94a8bc"); p.line([(x - e * 11, y - 6), (x - e * 8, y - 6)], "#2c3440")
        p.ell(x + e * 5 - 2, y - 13, x + e * 5 + 2, y - 8, "#ffffff"); p.dot(x + e * 5 + look, y - 11, "#1c2028"); p.line([(x + e * 5 + 3 * look, y - 10), (x + e * 5 + 4 * look, y - 10)], "#ffb430")

    def lights(self, t):
        return [(318, 60, 300, 150, (1.0, .92, .70), .40, .02)]

    def ripple(self, rgb, t):
        """The shallows turn pale over the sand; light nets on them."""
        k = np.clip(1 - (self.bank[:W] - YY) / 26, 0, 1) * np.clip((YY - 80) / 8, 0, 1)
        rgb = rgb * (1 - .55 * k[..., None]) + arr("#8ce8dc") * (.55 * k)[..., None]
        net = (lc.dsin(XX * .11 + YY * .9 + TAU * t) + lc.dsin(XX * .07 - YY * 1.3 - TAU * t) > 1.55) * np.clip((YY - 80) / 20, .2, 1)
        g = np.clip(1 - np.abs(XX - 318 - 5 * lc.dsin(YY * .7 + TAU * t)) / (10 + np.clip(YY - 78, 0, 99) * .7), 0, 1) * (lc.dsin(YY * 2.0 - TAU * t * 2) > .1)
        return rgb + arr("#e8fff4") * (net * .30)[..., None] + arr("#fff8d8") * (g * .55)[..., None]

    def air(self, rgb, L, t):
        return rays(rgb, 318, 18, "#fff4c8", .12, t, .5, 20, 220)

    def post(self, d, t):
        birds(d, t, 5, 150, 22, (250, 252, 255), span=190)


# ================================================================== the woods of the tiers between (ContentDb.WoodWeapons)
class Hickory(Scene):
    """The archers' green on a golden afternoon: straw targets under the hickories, a striped tent, bows on their rack, and
    an arrow coming in."""
    amb = (.92, .85, .74)

    def build(self, p):
        r = self.rng
        ground(p, ridge(151, 84, (10, 6), (34, 3)), "#a08c50", "#dcc474", 151, lit=.1, haze=("#ffe8ac", .55))
        mk = lambda h, s: broad("hickory", h, LEAF["hickory"], OAKB, s, .07, dab=(1.6, 2.4))
        woods(p, r, mk, 99, (39, 54), 15, "#f8dc98", .50)
        woods(p, r, mk, 108, (54, 72), 27, "#e4bc60", .22, .5, skip=(120, 330))
        ground(p, ridge(153, 108, (12, 3), (50, 1)), "#4c6c2c", "#a4b444", 153, "#e4e078", tex=(70, 5))
        for y in range(116, H):  # the shooting lane, mown short
            k = (y - 116) / 34
            p.line([(222 - 26 - 92 * k, y), (222 + 22 + 74 * k, y)], "#8cac40" if (y // 3) % 2 else "#98b84c")
        self.tent(p, 146, 119)
        self.rack(p, 276, 128)
        self.fence(p, 0, 122, 74); self.fence(p, 352, 120, 80)
        for x, y, s in ((196, 116, .52), (256, 119, .62)):
            self.target(p, x, y, s, r)
        lane = lambda x, y: y > 114 and 222 - 30 - 92 * (y - 116) / 34 < x < 222 + 26 + 74 * (y - 116) / 34
        grass(p, r, 330, 110, 150, ("#4c6c2c", "#7c9438", "#b4bc4c", "#dcd470"), (2, 6), keep=lambda x, y: lane(x, y) or (272 < x < 326 and y < 131))
        flowers(p, r, 34, 118, 148, ("#fff4d8", "#f08848", "#b8a0f0"), keep=lane)
        for _ in range(300):  # what has come down already
            x, y = r.randint(0, W), r.randint(111, 149)
            if not lane(x, y) or r.random() < .16:
                p.line([(x, y), (x + r.randint(0, 2), y)], r.choice(("#f0c040", "#d89028", "#fff09c", "#b86c20")))
        self.target(p, 226, 139, 1.12, r)
        self.quiver(p, 334, 145)
        self.big = [(broad("hickory", 138, LEAF["hickory"], OAKB, 2, .09), 42, 137, False), (broad("hickory", 130, LEAF["hickory"], OAKB, 4, .09), 402, 135, True),
                    (broad("hickory", 84, LEAF["hickory"], OAKB, 3, .08), 102, 119, False), (broad("hickory", 78, LEAF["hickory"], OAKB, 6, .08), 352, 118, True)]
        self.big = [((rimmed(a[0], "#fffac0", -1, -1, .5), a[1]), x, y, f) for a, x, y, f in self.big]

    def target(self, p, x, y, s, r):
        """A straw butt on its easel, its rings painted on."""
        for a, b in ((-15, -10), (15, 10)):  # the legs
            p.line([(x + b * s, y - 40 * s), (x + a * s, y)], "#6c4828", w=max(1, int(2.6 * s))); p.line([(x + b * s - 1, y - 40 * s), (x + a * s - 1, y)], "#b08048")
        p.line([(x + 2 * s, y - 40 * s), (x + 9 * s, y - 3 * s)], "#54381f", w=max(1, int(2 * s)))
        cy, q = y - 25 * s, 21 * s
        p.ell(x - q + 2 * s, cy - q + 1, x + q + 3 * s, cy + q + 1, "#8c6428"); p.ell(x - q, cy - q, x + q, cy + q, "#e0b85c")
        for i in range(int(46 * s)):  # straw ends
            a = r.random() * TAU
            X, Y = x + math.cos(a) * q * .95, cy + math.sin(a) * q * .95
            p.line([(X, Y), (X + math.cos(a) * 2 * s, Y + math.sin(a) * 2 * s)], r.choice(("#f8dc88", "#c09038")))
        for k, col in ((.84, "#fff8e8"), (.66, "#4878b8"), (.48, "#d84434"), (.26, "#ffd848")):
            p.ell(x - q * k, cy - q * k, x + q * k, cy + q * k, col)
            p.line([(x - q * k * .6, cy - q * k * .76), (x, cy - q * k * .98)], mixc(col, "#ffffff", .5))
        for a, b in ((-.30, .22), (.36, -.34), (.05, .46)):  # today's shooting
            self.arrow(p, x + a * q, cy + b * q, s)

    def arrow(self, p, x, y, s, k=0.0, wob=0.0):
        """Stuck in at (x, y), its feathers to the left; k: faded that far."""
        n = 13 * s
        a, b, f = mixc("#5c3c20", "#e0b85c", k), mixc("#e0a868", "#e0b85c", k), mixc("#f4f0e4", "#e0b85c", k)
        p.line([(x - n, y - 3 * s + wob), (x, y)], a); p.line([(x - n, y - 3 * s - 1 + wob), (x - 1, y - 1)], b)
        for q in range(max(2, int(4 * s))):
            p.line([(x - n + q, y - 3 * s - 2 + wob), (x - n + q - 1, y - 3 * s + 2 + wob)], f if q % 2 else mixc("#d84434", "#e0b85c", k))

    def tent(self, p, x, y):
        """A striped shooting tent, its flap tied back."""
        for i in range(-34, 35):  # the walls
            top = y - 27 + abs(i) * .05
            red = (i + 34) // 7 % 2
            p.line([(x + i, top), (x + i * 1.04, y)], ("#c04038" if red else "#f8ecd4") if i < 14 else ("#94302c" if red else "#d4c4ac"))
        p.poly([(x - 9, y), (x - 3, y - 24), (x + 5, y - 24), (x + 11, y)], "#3c2830"); p.poly([(x - 9, y), (x - 3, y - 24), (x - 6, y - 24), (x - 14, y)], "#fff8e8")
        for i in range(-39, 40):  # the roof, in the same stripes
            k = i / 39
            red = int((i + 39) // 7.9) % 2
            p.line([(x + k * 3, y - 53), (x + i, y - 27 + 1.5 * abs(math.sin(i * .4)))], ("#d84c40" if red else "#fffaec") if k < .3 else ("#a03430" if red else "#dccdb4"))
        p.line([(x, y - 66), (x, y - 52)], "#6c4828")
        for a in (-44, 44):
            p.line([(x + a * .8, y - 27), (x + a * 1.22, y + 1)], "#c8a878")

    def rack(self, p, x, y):
        """Bows waiting for the next in line."""
        for a in (0, 40):
            p.rect(x + a, y - 28, x + a + 2, y, "#7c5430"); p.line([(x + a, y - 28), (x + a, y)], "#b88850")
        for b in (26, 12):
            p.rect(x - 2, y - b, x + 44, y - b + 2, "#8c6038"); p.line([(x - 2, y - b), (x + 44, y - b)], "#d0a468")
        for i, col in enumerate(("#d8a868", "#a86c3c", "#e8c488", "#8c5430")):
            a = x + 7 + i * 9
            pts = [(a - 3 * (1 - ((q - 8) / 8) ** 2) + 3, y - 34 + q * 2) for q in range(17)]
            p.line(pts, mixc(col, "#201010", .4), w=2); p.line([(u - 1, v) for u, v in pts], col); p.line([pts[0], pts[-1]], "#fff4dc")

    def fence(self, p, x, y, w):
        for b in (13, 6):
            p.line([(x, y - b), (x + w, y - b + 1)], "#7c5838", w=2); p.line([(x, y - b), (x + w, y - b + 1)], "#c89c64")
        for a in range(6, w, 22):
            p.rect(x + a, y - 18, x + a + 3, y, "#7c5838"); p.line([(x + a, y - 18), (x + a, y)], "#c89c64")

    def quiver(self, p, x, y):
        for i in range(5):  # arrows, feathers up
            p.line([(x + i * 2, y - 18), (x + 1 + i * 1.4, y - 28 - i % 2 * 2)], "#d8a868"); p.rect(x + i * 2 + 0, y - 31 - i % 2 * 2, x + i * 2 + 1, y - 27 - i % 2 * 2, ("#f4f0e4", "#d84434")[i % 2])
        p.poly([(x - 2, y - 20), (x + 11, y - 21), (x + 9, y), (x, y)], "#8c5430"); p.poly([(x - 2, y - 20), (x + 3, y - 20), (x + 3, y), (x, y)], "#c0824c")
        p.line([(x - 2, y - 17), (x + 11, y - 18)], "#ffd060")

    def sky(self, t):
        rgb = disc(self.grad("#5490c8", "#94bccc", "#f0dca8", "#ffd488", bottom=98), 300, 44, 12, "#fffbe0", "#ffdc88", .7, 9)
        return clouds(rgb, t, 152, "#e8c89c", "#fffaf0", .50, 16, y1=66, cells=6, cy=11, amount=.8)

    def dyn(self, p, t):
        for i, (tr, x, y, f) in enumerate(self.big):
            p.ell(x - 26, y - 3, x + 30, y + 3, "#5c6424")
            p.tree((swayed(tr[0], 2.0, t, i * .3), tr[1]), x, y, 1, f)
        for i in range(20):  # the tent's pennant
            b = 2.4 * sin(t * 2 - i * .07) * i / 19
            p.line([(147 + i, 53 + b), (147 + i, 53 + b + 8 * (1 - i / 21))], "#ffd048" if i % 6 < 4 else "#e8a830")
        tx, ty = 222, 111  # where this one hits
        q = (t - .12) / .13
        if 0 <= q < 1:  # in flight
            x, y = 46 + (tx - 46) * q, ty - 10 * math.sin(q * math.pi) - 6 * (1 - q)
            p.line([(x - 17, y - 3 + 5 * q), (x, y)], "#6c4828"); p.line([(x - 17, y - 4 + 5 * q), (x - 1, y - 1)], "#fff0c8", .3); p.rect(x - 19, y - 6 + 5 * q, x - 14, y - 1 + 5 * q, "#f4f0e4")
        elif q >= 1:  # in, quivering; pulled out before the next
            w = min(1, (q - 1) / 1.4)
            self.arrow(p, tx, ty, 1.12, max(0, (t - .92) / .08), 2.4 * sin(q * 3) * (1 - w))

    def lights(self, t):
        return [(300, 44, 190, 110, GOLD, .45, .08), (226, 112, 60, 44, GOLD, .25, 0)]

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 153, "#ffecb8", 104, 8, .35, 28)
        return rays(rgb, 300, 44, "#ffdc88", .22, t, 2.0)

    def post(self, d, t):
        falling(d, t, 38, ("#f0c040", "#ffe070", "#d89028", "#fff09c"), 43, 146, 34)
        birds(d, t, 4, 40, 20, (92, 84, 88))


class Mahogany(Scene):
    """The lost temple in the red forest: a river let out through its door and down its steps, lianas, parrots, hot light."""
    amb = (.80, .86, .78)
    water = ("#148878", .42)
    shore = 122

    def build(self, p):
        r = self.rng
        ground(p, peaks(161, 100, ((40, 52, 70), (120, 66, 60), (330, 48, 80), (420, 62, 60)), 6), "#64a48c", "#a0d0a4", 161, lit=.05, haze=("#e8f4c0", .6))
        mk = lambda h, s: broad("mahogany", h, LEAF["mahogany"], REDB, s, .06, .52, (1.6, 2.4))
        woods(p, r, mk, 104, (48, 63), 14, "#b8dca8", .52)
        self.temple(p, 224, 119, r)
        woods(p, r, mk, 114, (66, 87), 26, "#5ca078", .22, .5, skip=(126, 322))
        x = np.arange(lc.W)
        ground(p, 112 + 7 * dexp(-((x - 224) / 74.0) ** 2) + ridge(163, 0, (40, 1.6)), "#24582c", "#64a03c", 163, "#b4dc5c", tex=(70, 5))
        for y in range(122, H):  # the pool it fills
            k = (y - 122) / 28
            w, x = 66 + 62 * k ** .7 + 4 * math.sin(y * .7), 224 - 6 * k
            p.line([(x - w - 3, y), (x + w + 3, y)], "#5c4c34"); p.line([(x - w, y), (x + w, y)], WATER)
        pool = lambda x, y: y > 119 and abs(x - 224 + 6 * (y - 122) / 28) < 72 + 62 * max(0, (y - 122) / 28) ** .7
        for x, y, w, h in ((146, 128, 22, 11), (300, 127, 20, 10), (118, 141, 26, 12), (330, 143, 28, 13), (92, 149, 16, 7)):
            lc.boulder(p, x, y, w, h, "#4c5c4c", "#84947c", "#c8d8a4")
        grass(p, r, 360, 113, 150, ("#24582c", "#408438", "#7cb848", "#b8e068"), (2, 7), keep=pool)
        flowers(p, r, 40, 118, 149, ("#ff6c88", "#ffb840", "#fff4f0"), keep=pool)
        for x, y, s in ((20, 146, 16), (74, 142, 13), (110, 149, 12), (346, 148, 14), (380, 142, 15), (424, 148, 16)):
            fern(p, x, y, s, "#286834", "#90d050")
        self.big = [(broad("mahogany", 146, LEAF["mahogany"], REDB, 2, .11, .52), 40, 138, False), (broad("mahogany", 148, LEAF["mahogany"], REDB, 5, .11, .52), 398, 139, True),
                    (broad("mahogany", 112, LEAF["mahogany"], REDB, 3, .09, .52), 108, 122, False), (broad("mahogany", 108, LEAF["mahogany"], REDB, 4, .09, .52), 336, 121, True)]
        self.big = [((rimmed(a[0], "#f8ffb0", -1 if x > 200 else 1, -1, .5), a[1]), x, y, f) for a, x, y, f in self.big]

    def temple(self, p, x, y, r):
        """Six steps of old stone, a door at the top; creepers have most of it."""
        a, b, e = "#a49c7c", "#e4dcac", "#6c6c54"
        for i in range(6):
            w, yy = 76 - i * 11, y - i * 11
            p.rect(x - w, yy - 11, x + w, yy, a); p.rect(x - w, yy - 11, x + w, yy - 10, b); p.rect(x + w * .55, yy - 9, x + w, yy, e)
            p.line([(x - w, yy), (x + w, yy)], "#54543c")
            for q in range(int(-w) + (i % 2) * 5, int(w), 11):  # its blocks
                p.line([(x + q, yy - 9), (x + q, yy - 1)], "#88805f")
            for _ in range(int(w * .5)):  # creepers over the edges
                q, n = r.uniform(-w, w), r.randint(2, 9)
                if abs(q) > 13:
                    p.line([(x + q, yy - 11), (x + q + r.choice((-1, 0, 1)), yy - 11 + n)], r.choice(("#3c7c38", "#64a444", "#2c6034")))
        yy = y - 66
        p.rect(x - 19, yy - 21, x + 19, yy, a); p.rect(x + 11, yy - 19, x + 19, yy, e); p.rect(x - 23, yy - 25, x + 23, yy - 20, "#b8b08c"); p.line([(x - 23, yy - 25), (x + 23, yy - 25)], b)
        for i, q in enumerate(range(-18, 19, 6)):  # its comb
            p.rect(x + q - 1, yy - 31 + abs(q) // 6, x + q + 1, yy - 25, a if i % 2 else b)
        p.rect(x - 9, yy - 16, x + 9, yy, "#2c3830"); p.line([(x - 10, yy - 17), (x + 10, yy - 17)], b)
        for s in (-1, 1):  # two stone cats by the stair
            q = x + s * 30
            p.rect(q - 4, y - 20, q + 4, y - 11, "#c0b88c"); p.ell(q - 4, y - 28, q + 4, y - 19, "#d4cc9c"); p.poly([(q - 4, y - 26), (q - 3, y - 30), (q - 1, y - 27)], "#d4cc9c")
            p.poly([(q + 4, y - 26), (q + 3, y - 30), (q + 1, y - 27)], "#d4cc9c"); p.dot(q - 2, y - 24, "#40e0b8", 1); p.dot(q + 2, y - 24, "#40e0b8", 1)

    def fall(self, p, t):
        """The water: out of the door, over every step, into the pool."""
        x, y = 224, 119
        for yy in range(y - 68, y + 4):
            k = (yy - (y - 68)) / 72
            step = (y - yy) % 11
            w = 7 + 4 * k + (1.6 if step in (0, 10) else 0)
            for q in range(int(-w), int(w) + 1):
                v = math.sin(q * 1.7 + 2 * math.sin(q * .6)) + .8 * math.sin((yy * 5 / 37.5 - t * 4 + q * .13) * TAU)
                col = "#f4fffc" if step in (0, 10) or v > 1.0 else "#a4ece4" if v > .1 else "#64c4c4"
                p.dot(x + q, yy, col, .28)
        r = random.Random(8)
        for i in range(24):  # spray where it lands
            q = (t * 2 + r.random()) % 1
            a, b = x + r.uniform(-14, 14) * (1 + q), y + 4 - 9 * math.sin(q * math.pi) * r.uniform(.4, 1)
            p.rect(a, b, a + 1, b, "#f4fffc", .3)

    def sky(self, t):
        rgb = disc(self.grad("#4cb0c0", "#90d4c4", "#e4f0b8", "#fff4b8", bottom=104), 118, 24, 10, "#fffff0", "#fff4a0", .75, 8)
        return clouds(rgb, t, 162, "#b8dcc0", "#fffff4", .52, 18, y1=70, cells=6, cy=10, amount=.75)

    def dyn(self, p, t):
        self.fall(p, t)
        for i, (tr, x, y, f) in enumerate(self.big):
            p.ell(x - 30, y - 3, x + 32, y + 3, "#1c4424")
            p.tree((swayed(tr[0], 1.6, t, i * .3), tr[1]), x, y, 1, f)
        for i, (x, ln) in enumerate(((70, 54), (84, 40), (140, 30), (300, 34), (362, 58), (374, 42))):  # lianas
            for j in range(ln):
                q = j / ln
                a = x + 3.2 * sin(t + i * .21) * q * q + 1.5 * math.sin(j * .16 + i)
                p.dot(a, 30 + j, "#3c6c34" if j % 5 else "#90c850")
                if j % 7 == 3:
                    p.line([(a, 30 + j), (a + (3 if j % 2 else -3), 32 + j)], "#64a840")
        self.parrot(p, 152, 116, t)

    def parrot(self, p, x, y, t):
        """One on a rock by the pool, looking about."""
        e = 1 if sin(t) > -.3 else -1
        p.line([(x - 3, y + 5), (x - 8, y + 13)], "#e04838", w=2); p.line([(x - 4, y + 5), (x - 9, y + 12)], "#4890e8")
        p.ell(x - 5, y - 6, x + 3, y + 6, "#e84434"); p.ell(x - 5, y - 3, x, y + 6, "#f8c840"); p.line([(x - 5, y + 1), (x - 4, y + 7)], "#4890e8", w=2)
        p.ell(x - 3, y - 11, x + 4, y - 4, "#f05844"); p.rect(x + (2 if e > 0 else -3), y - 9, x + (4 if e > 0 else -1), y - 6, "#fff8f0"); p.dot(x + (3 if e > 0 else -2), y - 8, "#201018")
        p.poly([(x + e * 4, y - 9), (x + e * 8, y - 6), (x + e * 4, y - 4)], "#38303c")

    def lights(self, t):
        return [(118, 24, 260, 130, (1.0, .95, .62), .50, .04), (224, 96, 70, 60, (.75, 1.0, .92), .35, .05)]

    def air(self, rgb, L, t):
        for i in range(8):  # mist off the fall
            q = (t + i / 8) % 1
            x, y, s = 224 + (i * 37 % 40 - 20) * (.5 + q), 120 - q * 16, 6 + q * 12
            k = np.clip(1.2 - np.sqrt((XX - x) ** 2 + (YY - y) ** 2) / s, 0, 1) * .30 * (1 - q) * min(1, q * 5)
            rgb = rgb * (1 - k[..., None]) + arr("#f0fff4") * k[..., None]
        rgb = mist(rgb, L, t, 163, "#dcf4b8", 108, 8, .36, 30)
        return rays(rgb, 118, 24, "#fff4a8", .24, t, 1.2)

    def post(self, d, t):
        for i, (y0, ph, body, wing) in enumerate(((34, 0, (236, 72, 52), (72, 144, 232)), (44, .10, (72, 144, 232), (248, 200, 64)), (28, .17, (236, 72, 52), (248, 200, 64)))):  # macaws over
            q = (t + ph + .2) % 1
            x, y = 470 - 510 * q, y0 + 16 * math.sin(q * 5 + i)
            f = sin(t * 7 + i * .3)
            d.line((x + 2, y, x + 12, y + 1), fill=body); d.line((x - 2, y, x + 3, y), fill=body, width=3); d.point((x - 4, y), fill=(40, 32, 40))
            d.polygon([(x, y), (x + 5, y), (x + 5, y - 9 * f)], fill=wing); d.polygon([(x + 1, y), (x + 4, y), (x + 1, y - 6 * f)], fill=body)
        fireflies(d, t, 26, (20, 60, 420, 140), "#fffcc8", 47, (190, 220, 120))


class Ebony(Scene):
    """The waterhole at sundown: a sun as big as a hill behind the black trees, elephants come down to drink."""
    amb = (.80, .58, .54)
    water = ("#50243c", .22)
    shore = 121
    bloom = .9
    SUN = (246, 76, 33)

    def build(self, p):
        r = self.rng
        ground(p, peaks(171, 98, ((60, 70, 34), (92, 68, 30), (124, 72, 34), (372, 78, 40), (408, 74, 36)), 1.5), "#883c54", "#c86058", 171, lit=.05, haze=("#ff9c58", .5), slope=.5)
        mk = lambda h, s: broad("ebony", h, LEAF["ebony"], EBONYB, s, .05, .46, (1.4, 2.0))
        woods(p, r, mk, 103, (24, 36), 19, "#c85c48", .56, .1)
        ground(p, ridge(172, 102, (12, 1.6), (50, .8)), "#8c4830", "#d88444", 172, "#ffc468", lit=.4, tex=(80, 4))
        woods(p, r, mk, 111, (45, 63), 46, "#883838", .34, .3, skip=(150, 348))
        ground(p, ridge(173, 112, (14, 2), (50, 1)), "#5c3428", "#b87438", 173, "#ffc060", tex=(70, 5))
        for y in range(121, H):
            k = (y - 121) / 29
            w, x = 88 + 66 * k ** .6 + 5 * math.sin(y * .5), 236 - 8 * k
            p.line([(x - w - 4, y), (x + w + 4, y)], "#3c2024"); p.line([(x - w, y), (x + w, y)], WATER)
        pool = lambda x, y: y > 118 and abs(x - 236 + 8 * (y - 121) / 29) < 95 + 66 * max(0, (y - 121) / 29) ** .6
        grass(p, r, 460, 113, 150, ("#5c3428", "#9c5c30", "#d89848", "#ffd078"), (3, 9), keep=pool)
        for x, y, w, h in ((116, 134, 24, 11), (358, 132, 22, 10), (84, 148, 20, 9)):
            lc.boulder(p, x, y, w, h, "#3c2430", "#80484c", "#f08c58")
        for a, b, s in ((140, 146, 13), (150, 149, 10), (338, 146, 14), (326, 149, 10)):  # reeds
            for q in range(6):
                e = (q - 2.5) / 2.5
                p.line([(a + e * 3, b), (a + e * s * .5, b - s * (1.4 - abs(e) * .4))], ("#3c2428", "#8c5430")[q % 2])
        self.big = [(broad("ebony", 142, LEAF["ebony"], EBONYB, 2, .10, .46), 48, 138, False), (broad("ebony", 134, LEAF["ebony"], EBONYB, 4, .10, .46), 398, 136, True)]
        self.big = [((rimmed(a[0], "#ff9c54", 1 if x < 200 else -1, -1, .75), a[1]), x, y, f) for a, x, y, f in self.big]

    def elephant(self, p, x, y, s, t, e=1, ph=0.0, drink=True):
        """Dark against the sun, facing e, its back and brow edged with light."""
        A, B, C, R = "#38242f", "#523440", "#22161f", "#ffb468"
        X = lambda v: x + e * v * s
        Y = lambda v: y - v * s
        for q, col in ((-15, C), (7, C), (-19, A), (12, A)):  # legs
            p.poly([(X(q), Y(22)), (X(q + 8), Y(22)), (X(q + 7), Y(0)), (X(q + 1), Y(0))], col)
        p.ell(min(X(-22), X(17)), Y(44), max(X(-22), X(17)), Y(15), A); p.ell(min(X(-19), X(12)), Y(43), max(X(-19), X(12)), Y(24), B)
        dip = (4 + 1.5 * sin(t + ph)) * drink
        for q in range(9):  # the back's edge
            u = (q - 4) / 4
            p.line([(X(-3 + u * 16), Y(30 + 14.4 * math.sqrt(max(0, 1 - u * u * .9)))), (X(-3 + (u + .25) * 16), Y(30 + 14.4 * math.sqrt(max(0, 1 - min(1, abs(u + .25)) ** 2 * .9))))], R, .35)
        p.ell(min(X(12), X(30)), Y(45 - dip), max(X(12), X(30)), Y(23 - dip), B); p.line([(X(15), Y(43.6 - dip)), (X(21), Y(45 - dip)), (X(27), Y(42 - dip))], R, .35)
        sw = 2.2 * sin(t * 2 + ph)
        end = (30 + sw, 1.5) if drink else (34 + sw * 1.6, 12)
        pts = [(28, 34 - dip), (32, 26 - dip), (32, 14), end]
        for i in range(len(pts) - 1):  # the trunk
            p.line([(X(pts[i][0]), Y(pts[i][1])), (X(pts[i + 1][0]), Y(pts[i + 1][1]))], B, w=max(1, int((6 - i * 1.4) * s)))
        p.line([(X(27), Y(27 - dip)), (X(34), Y(21 - dip)), (X(38), Y(23 - dip))], "#ffe8c0", .2, w=max(1, int(2 * s)))
        fl = .5 + .5 * sin(t * 2 + ph + .3)  # the ear, fanning
        p.poly([(X(18), Y(43 - dip)), (X(9 - 3 * fl), Y(41 - dip)), (X(6 - 3 * fl), Y(30 - dip)), (X(13), Y(22 - dip)), (X(19), Y(29 - dip))], C)
        p.line([(X(18), Y(43 - dip)), (X(9 - 3 * fl), Y(41 - dip)), (X(6 - 3 * fl), Y(30 - dip))], "#94584c")
        p.dot(X(24), Y(36 - dip), "#fff0d0", .5)
        p.line([(X(-22), Y(33)), (X(-25), Y(24)), (X(-24 + 2 * sin(t * 2 + ph)), Y(16))], C)

    def sky(self, t):
        rgb = self.grad("#38244c", "#8c3454", "#e05c40", "#ff9c48", "#ffd070", bottom=106)
        rgb = disc(rgb, *self.SUN, "#fff4b8", "#ff9048", .8, 5)
        rgb = clouds(rgb, t, 174, "#782c50", "#ff9c60", .50, 18, y1=88, cells=4, cy=16, amount=.8)
        k = np.clip(1.15 - np.sqrt((XX - self.SUN[0]) ** 2 + (YY - self.SUN[1]) ** 2) / self.SUN[2], 0, 1) * 6
        band = lc.dsin(YY * .9 + .5 * lc.dsin(XX * .05 + TAU * t)) * np.clip((YY - self.SUN[1]) / 26, 0, 1)  # the heat cuts it into bars
        return rgb + (arr("#fff0a8") - rgb) * (np.clip(k, 0, 1) * np.clip(1 - band * 1.1, .15, 1) * .92)[..., None]

    def dyn(self, p, t):
        p.ell(150, 118, 330, 124, "#4c2828")
        self.elephant(p, 344, 117, .62, t, -1, .5, False)
        self.elephant(p, 172, 120, 1.0, t, 1, 0)
        self.elephant(p, 250, 121, .46, t, -1, .25)
        self.elephant(p, 296, 121, .94, t, -1, .8)
        for i, (tr, x, y, f) in enumerate(self.big):
            p.ell(x - 28, y - 3, x + 30, y + 3, "#3c2024")
            p.tree((swayed(tr[0], 1.2, t, i * .4), tr[1]), x, y, 1, f)

    def ripple(self, rgb, t):
        """The sun's road over the water, rings where they drink."""
        q = np.clip(1 - np.abs(XX - 246 - 4 * lc.dsin(YY * .9 + TAU * t)) / (26 + np.clip(YY - 121, 0, 99) * .5), 0, 1) * (lc.dsin(YY * 2.2 - TAU * t * 2 + 1.5 * lc.dsin(XX * .06)) > -.1)
        rgb = rgb + arr("#ffb860") * (q * .75)[..., None]
        for x, ph in ((203, 0), (266, .4)):
            u = (t * 2 + ph) % 1
            d = np.sqrt((XX - x) ** 2 + ((YY - 123) * 3.2) ** 2)
            rgb = rgb + arr("#ffd8a0") * (np.clip(1 - np.abs(d - 4 - 22 * u) / 1.6, 0, 1) * .5 * (1 - u))[..., None]
        return rgb

    def lights(self, t):
        return [(246, 84, 240, 120, (1.0, .62, .34), .75, .06), (246, 124, 150, 30, (1.0, .66, .36), .45, 0)]

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 172, "#ffb070", 106, 7, .40, 34)
        return rays(rgb, 246, 76, "#ff9c50", .14, t, .8, 22, 260)

    def post(self, d, t):
        birds(d, t, 7, 150, 40, (60, 28, 44), span=170)
        fireflies(d, t, 18, (20, 110, 420, 146), "#ffe0a0", 53, (210, 130, 70))


SCENES = {"tree_normal": ("Normal Tree", Normal), "tree_birch": ("Birch", Birch), "tree_oak": ("Oak", Oak), "tree_royal_oak": ("Royal Oak", RoyalOak),
          "tree_willow": ("Willow", Willow), "tree_silverbark": ("Silverbark", Silverbark), "tree_maple": ("Maple", Maple), "tree_yew": ("Yew", Yew),
          "tree_old_growth_yew": ("Old-Growth Yew", OldGrowth), "tree_ironwood": ("Ironwood", Ironwood), "tree_elderwood": ("Elderwood", Elderwood),
          "tree_driftwood_cove": ("Driftwood Cove", DriftwoodCove), "tree_hickory": ("Hickory", Hickory), "tree_mahogany": ("Mahogany", Mahogany),
          "tree_ebony": ("Ebony", Ebony)}

STILL = 18  # the frame shown with living light off


def frames(key):
    """The loop's N frames (edges feathered) for a tree in SCENES."""
    V.use(1, W, H, 0, 0)
    try:
        s = SCENES[key][1](key)
        return [feather(s.frame(i / N)) for i in range(N)]
    finally:
        V.use()
