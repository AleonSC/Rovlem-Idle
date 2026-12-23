"""The Hen Thief's two places: the feather trail to the old mill, and the coop by night (../../Tools/ArtGen kits)."""

from art.living_areas_kit import Area
from art.living_forage_fields import Henhouse, hedgerow, round_
from art.living_forage_kit import bush, butterflies, cloudy, cumulus, fence, flier, gust, lane, shrub, smoke, underwood, woods  # noqa: F401
from art.living_thieving_kit import *  # noqa: F401,F403
from art.living_trees_kit import YY, XX, hazed, rimmed  # noqa: F401
from art.living_construction_house import masonry
from PIL import Image
import os

ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Assets", "Resources", "Art")
WHITE = ("#8c94a8", "#d8dce8", "#ffffff")


def sprite(path):
    return Image.open(os.path.join(ART, path + ".png")).convert("RGBA")


BIG = ["........www", ".....wwwwwg", "...wwwwwgg.", ".wwwwgwgg..", ".wggwgg....", "q.gg......."]
MID = [".....ww", "..wwwwg", ".wwwgg.", "qggg..."]
SMALL = ["..ww", "wwwg", "qgg."]


def plume(p, x, y, s=1.0, flip=False, lit=1.0, em=.16):
    """A hen's feather lying on the ground: a curved vane, a quill, its shadow."""
    rows = BIG if s > 1.15 else MID if s > .75 else SMALL
    w = len(rows[0])
    p.line([(x - w * .4, y + 1), (x + w * .3, y + 1)], "#3c3424", 0, lit)
    dots(p, x - w // 2, y - len(rows) + 1, rows, {"w": (WHITE[2], em), "g": (WHITE[1], em * .6), "q": WHITE[0]}, flip, lit)


def boots(p, pts, col="#4c3824", lit=1.0):
    """Little muddy footprints, left and right by turns."""
    for i, (x, y) in enumerate(pts):
        s = 1 + (y > 128)
        o = (3 + s) * (1 if i % 2 else -1)
        p.ell(x + o - s, y - 1, x + o + s, y + s - 1, col, 0, lit)
        p.dot(x + o, y + s + 1, col, 0, lit)


# ================================================================== Follow the Feathers
class Feathers(Scene):
    """Behind Odda's farm, a grey-gold blustery afternoon: white feathers down a hedged lane to the old mill, its sails in rags,
    and under it a burrow that looks back."""
    amb = (.80, .80, .76)
    SUNL = (1.0, .86, .54)

    def build(self, p):
        r = self.rng
        ground(p, ridge(13, 82, (6, 8), (26, 2)), "#74889c", "#a4b0b0", 13, lit=.05, haze=("#e8e0b8", .6))
        ground(p, ridge(14, 94, (7, 6), (40, 1)), "#7c9058", "#b4b870", 14, lit=.1, tex=(26, 5), haze=("#e8dca0", .5))
        mk = lambda h, s: broad("round", h, "3c5430 5c7434 8c9040 bcae54 e8d680", "2c2420 4c3a2c 745a40 9c8058", s, .09, dab=(1.6, 2.4))
        woods(p, r, mk, 104, (27, 40), 15, "#ccc890", .42, skip=(238, 372))
        # the knoll, and the mill on it
        x = np.arange(576)
        knoll = 110 - 27 * dexp(-((x - 304) / 62.0) ** 2) + ridge(15, 0, (9, 2), (50, .8))
        ground(p, knoll, "#3c5c2c", "#90a848", 15, "#d4d878", tex=(60, 5))
        self.top = knoll
        self.mill(p, 312, 86)
        underwood(p, r, 110, "#98a058", .16, (6, 11), skip=(196, 432), leaf="3c5430 5c7434 8c9040 bcae54 e8d680")
        fence(p, -8, 200, 118, 28, 14, ("#4c3a30", "#7c6450", "#c0a478"), skip=(136, 170))
        self.burrow(p, 262, 112)
        self.path(p, r)
        grass(p, r, 430, 104, 150, ("#3c5c2c", "#5c7c34", "#8c9c44", "#c0c464"), (2, 6), keep=self.trod)
        self.nettles(p, r)
        boots(p, [self.at(q) for q in (.12, .19, .26, .33, .40, .47, .54, .61, .68, .75, .82, .89)])
        for i, q in enumerate((.03, .15, .28, .40, .53, .66, .79, .92)):  # the trail
            a, b = self.at(q)
            plume(p, a + (9, -10, 6, -8)[i % 4] * (1 - q * .55), b, 1.5 - q * .8, i % 2 == 1)
        for i in range(5):  # a tuft caught on the fence
            plume(p, 96 + i * 3 % 7, 105 + i * 2, .8, i % 2 == 0)
        self.rows = [(bush("plain", int(w), int(w * .74), 60 + i, "2c4c28 44682c 6c8834 9ca840 d0cc68", (1.7, 3.0) if b < 126 else (2.3, 3.9)), a, b) for i, (a, b, w) in enumerate(
            ((116, 122, 38), (66, 124, 44), (18, 128, 52), (392, 124, 46), (424, 130, 48), (366, 134, 40), (352, 146, 50), (404, 147, 62), (44, 146, 60)))]
        cl = "5c6c80 8490a0 b0b4b4 dcd4b8 fff4d0"
        self.sky_ = [(cumulus(11, 120, 30, cl), 6, 8), (cumulus(12, 96, 24, cl), 172, 2), (cumulus(13, 110, 28, cl), 330, 14), (cumulus(14, 60, 13, cl), 128, 44), (cumulus(15, 52, 11, cl), 388, 52)]

    def at(self, q):
        """The trail: from the bottom left (0) to the burrow's mouth (1)."""
        x = 128 + 78 * q + 34 * math.sin(q * 4.6) * (1 - q) + 52 * q * q
        return x, 148 - 32 * q ** .82

    def path(self, p, r):
        X, Y = V.X, V.Y
        self.mask = np.zeros((H, W), bool)
        n = fbm(77, X, Y, 40, 4, 3)
        for y in range(112, H):
            k = (148 - y) / 32
            q = 0 if k <= 0 else min(1, k ** (1 / .82))
            x, w = self.at(q)[0], 6 + 19 * (1 - q)
            for e in range(int(x - w), int(x + w) + 1):
                u = (e - x) / w
                v = 2.2 + 3.2 * (n[min(H - 1, y), max(0, min(W - 1, e))] - .5) - .9 * (abs(u) > .82) + .5 * (abs(u) < .3)
                if 0 <= e < W:
                    p.dot(e, y, ("#5c4830", "#84683e", "#a88c54", "#c8ac70")[max(0, min(3, int(v)))]); self.mask[y, e] = True
        for _ in range(40):
            y = r.randint(114, 148); k = (148 - y) / 32; q = 0 if k <= 0 else min(1, k ** (1 / .82))
            a = self.at(q)[0] + r.uniform(-.8, .8) * (6 + 19 * (1 - q))
            p.dot(a, y, "#e0cc98"); p.dot(a, y + 1, "#4c3c28")

    def trod(self, x, y):
        return bool(self.mask[min(H - 1, max(0, y)), min(W - 1, max(0, x))]) or (232 < x < 296 and 96 < y < 118) or y < self.top[max(0, min(575, x))] + 1

    def mill(self, p, x, g):
        """Stone, leaning, its boards gone; ivy up the shaded side."""
        st = ramp("3c3a40 5c5a5c 848078 aca490 d8ccac")
        top = g - 50
        leafy = random.Random(2)
        ivy = fbm(23, V.X, V.Y, 58, 17, 3)
        for y in range(top, g + 5):
            k = (y - top) / 50
            hw = 11.5 + 7 * k
            lean = (g - y) * .045
            for e in range(-int(hw), int(hw) + 1):
                u = e / hw
                row = (y - top) // 4
                q = (e + (row % 2) * 4 + 40) // 8
                v = 2.7 - 1.5 * u + 1.1 * (h2(q, row, 7) - .5) - (1.4 if (y - top) % 4 == 3 or (e + (row % 2) * 4 + 40) % 8 == 7 else 0) - .9 * max(0, abs(u) - .8) * 5
                if ivy[y, min(W - 1, int(x + e))] > .60 - .22 * u - .16 * k:
                    p.dot(x + e + lean, y, ("#2c4c28", "#44682c", "#5c7c30", "#84983c")[max(0, min(3, int(1.7 - 1.1 * u + leafy.gauss(0, .9))))], 0, .55)
                else:
                    p.dot(x + e + lean, y, pick(st, v), 0, .55)
        a = x + 2.4
        for j in range(17):  # the cap: boards gone, ribs showing
            hw = 13 * math.sqrt(max(0, 1 - ((16 - j) / 17) ** 2)) + 1
            for e in range(-int(hw), int(hw) + 1):
                hole = 2 < e < 9 and 5 < j < 13 and (e + j) % 5 != 0
                p.dot(a + e, top - 16 + j, "#241c1c" if hole else pick(ramp("3c2824 5c3c30 845840 ac7c54 d4a878"), 2.7 - 1.6 * e / hw - (e % 4 == 0) * 1.0 - (j == 16)), 0, .55)
        p.rect(x - 3, g - 34, x + 1, g - 27, "#1c1818", 0, .5); p.line([(x - 4, g - 35), (x + 2, g - 35)], st[4], 0, .5); p.line([(x - 4, g - 26), (x + 2, g - 26)], st[4], 0, .5); p.line([(x - 3, g - 33), (x + 1, g - 28)], "#845840", 0, .5)
        p.poly([(x - 8, g + 4), (x - 8, g - 9), (x - 5, g - 13), (x, g - 13), (x + 3, g - 9), (x + 3, g + 4)], "#241c1c", 0, .5); p.line([(x - 9, g + 4), (x - 9, g - 9), (x - 5, g - 14), (x, g - 14), (x + 4, g - 9), (x + 4, g + 4)], st[3], 0, .5)
        p.poly([(x - 8, g + 4), (x - 8, g - 9), (x - 4, g - 6), (x - 4, g + 6)], "#6c4a34", 0, .5); p.line([(x - 8, g - 9), (x - 4, g - 6), (x - 4, g + 6)], "#ac7c54", 0, .5)  # the door, off a hinge
        self.hub = (x - 1, top - 5)

    def sails(self, p, t):
        """Four arms, one snapped, the cloth in rags; they creak a little and fall back."""
        x, y = self.hub
        a0 = .34 + .05 * sin(t) + .02 * sin(t * 2)
        for i in range(4):
            a = a0 + math.pi / 2 * i
            sx, sy, ln = math.sin(a), -math.cos(a), (35, 33, 18, 34)[i]
            for z in range(0, ln):
                p.dot(x + sx * z, y + sy * z, "#5c4030", 0, .7); p.dot(x + sx * z + 1, y + sy * z, "#a07c58", 0, .7)
                if z > 7 and i != 2:
                    for w in range(1, 8):
                        px, py = x + sx * z - sy * w, y + sy * z + sx * w
                        if z % 5 == 0 or w == 7:
                            p.dot(px, py, "#84644a", 0, .7)
                        elif h2(z // 3, w // 3 + i * 9, 5) < .52:
                            p.dot(px, py, ("#c8bc98", "#e4d8b0", "#a89c7c")[(z // 2 + w) % 3], 0, .7)
            if i != 2:
                for q in (12, 21, 28):  # loose rags
                    b = 3 + 2 * sin(t * 3 + q * .1 + i * .2)
                    px, py = x + sx * q - sy * 7, y + sy * q + sx * 7
                    p.line([(px, py), (px + 4, py + b), (px + 7, py + b * .4)], "#dcd0a8", 0, .7)
        p.ell(x - 2, y - 2, x + 2, y + 2, "#4c3428", 0, .7); p.dot(x - 1, y - 1, "#c8a070", 0, .7)

    def burrow(self, p, x, y):
        """A hole dug under the roots, spoil at its mouth, one of Odda's eggs."""
        for i in range(26):
            a = math.pi * i / 25
            for k in range(3):
                p.ell(x - 21 * math.cos(a) - 3, y - 17 * math.sin(a) - 2 + k, x - 21 * math.cos(a) + 3, y - 17 * math.sin(a) + 3 + k, ("#6c5030", "#8c6c40", "#5c4228")[(i + k) % 3])
        p.ell(x - 17, y - 14, x + 17, y + 12, "#1c1410"); p.ell(x - 13, y - 10, x + 13, y + 10, "#0c0808")
        X, Y = V.X, V.Y
        m = (((X - x) / 29) ** 2 + ((Y - y - 6) / 7.5) ** 2 < 1 + .3 * (h2(np.floor(X / 3), 1, 4) - .5)) & (Y > y + 1 + .8 * dsin(X * .4))
        p.paste(m, shaded(ramp("5c4830 84683e a88c54 c8ac70"), 1.4 + 2.6 * (fbm(5, X, Y, 60, 6, 2) - .3)), 0, 1)
        for a, b, e in ((-18, -9, -7), (-8, -15, 5), (8, -15, -4), (17, -8, 6)):  # roots across it
            p.line([(x + a, y + b), (x + a + e * .4, y + b + 6), (x + a + e, y + b + 11)], "#8c6844"); p.line([(x + a + 1, y + b), (x + a + 1 + e * .4, y + b + 6)], "#5c4028")
        for a, b in ((-19, 6), (15, 7), (21, 4), (-24, 8)):
            p.ell(x + a - 3, y + b - 3, x + a + 3, y + b + 2, "#8c8478"); p.line([(x + a - 2, y + b - 3), (x + a + 1, y + b - 3)], "#c8c0ac")
        p.poly([(x + 5, y + 5), (x + 6, y + 1), (x + 8, y + 3), (x + 9, y), (x + 11, y + 3), (x + 12, y + 5)], "#f4e8d0"); p.line([(x + 5, y + 6), (x + 12, y + 6)], "#c0ac88")  # a broken shell
        plume(p, x - 11, y + 6, .9); plume(p, x - 1, y + 10, .9, True)
        self.eyes = (x, y - 3)

    def nettles(self, p, r):
        for _ in range(46):
            x, y = r.choice(((214, 119), (312, 117), (330, 121), (252, 142), (296, 138)))
            x, y = x + r.gauss(0, 13), y + r.uniform(-5, 7)
            if self.trod(int(x), int(y)):
                continue
            h = r.randint(8, 15)
            p.line([(x, y), (x + r.choice((-1, 0, 1)), y - h)], "#345424")
            for j in range(2, h, 3):
                w = 3.5 * (1 - j / h) + 1
                p.line([(x - w, y - j + 1), (x, y - j)], "#4c7030"); p.line([(x, y - j), (x + w, y - j + 1)], "#7c9838"); p.dot(x - w, y - j + 1, "#a8bc50")

    def sky(self, t):
        rgb = self.grad("#4c6484", "#788ca0", "#b8b8a4", "#f4dc9c", bottom=102)
        q = np.sqrt((XX - 62) ** 2 + ((YY - 70) * 1.3) ** 2)
        rgb = rgb + arr("#ffd880") * (np.clip(1 - q / 150, 0, 1) ** 2 * .55)[..., None]
        return cloudy(rgb, t, self.sky_)

    def dyn(self, p, t):
        self.sails(p, t)
        x, y = self.eyes
        if not (.42 < t < .47 or .80 < t < .97):  # it blinks, then thinks better of it
            look = 1 if .15 < t < .42 else -1 if t > .6 else 0
            for s in (-4, 4):
                p.rect(x + s - 1 + look, y, x + s + 1 + look, y + 1, "#ffd84c", 1); p.dot(x + s + look * 2, y + 1, "#2c1808")
        for sp, a, b in self.rows:
            shrub(p, sp, a, b, t, .9 + (b - 120) * .04, -a / W * 1.2, "#2c4420", ("#f4e490", -1, -1, .40))

    def lights(self, t):
        return [(62, 70, 250, 130, self.SUNL, .44 + .05 * sin(t), .0), (264, 118, 60, 26, self.SUNL, .22, 0)]

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 15, "#f0e4b4", 104, 6, .26, 34)
        return gust(rays(rgb, 62, 58, "#ffe09c", .16, t, 1.4, reach=280), t, 108, "#ffeca8", .15)

    def post(self, d, t):
        r = random.Random(4)
        for _ in range(11):  # feathers bowling along on the wind
            q0, y0 = r.random(), r.uniform(84, 138)
            q = (t + q0) % 1
            x, y = -20 + q * 480, y0 + 9 * sin(q * 3 + q0) - 10 * q
            s = sin(q * 5 + q0)
            d.line((x - 2, y - s, x, y), fill=(255, 255, 255)); d.line((x, y, x + 2, y + .7 * s), fill=(228, 232, 240)); d.point((x, y + 1), fill=(150, 156, 172))
        for i in range(5):  # crows over the mill
            q = (t + i * .2) % 1
            flier(d, t, 262 + i * 32 + 13 * sin(q + i * .13), 24 + (i * 17) % 34 + 4 * sin(q * 2), (40, 36, 48), (64, 58, 72), 4 if i % 2 else 5, 4, i * .23, .3)


# ================================================================== Stake out the Coop
class Coop(Place):
    """Odda's yard after dark, seen from the straw: the coop shut up for the night, a lantern, a trail of shrimp to its door,
    and something small with a big sack coming round the hay."""
    moon, far, B = (96, 30, 12), 104, 122
    skyc = ("#0c1440", "#182c68", "#2c5488", "#5c84a4", "#a8a89c")
    low, ray = ("#90a8c8", .12), .13
    coop, bale, trough = Henhouse.coop, Henhouse.bale, Henhouse.trough
    amb = (.50, .56, .88)

    def paint(self, p):
        r = random.Random(3)
        ground(p, ridge(43, 84, (6, 8), (26, 2)), "#34507c", "#4c7098", 43, lit=.05, haze=("#8094b0", .5), sun=-1)
        x, y = 386, 88  # the old mill on its hill
        p.poly([(x - 8, y + 6), (x - 5, y - 22), (x + 5, y - 22), (x + 8, y + 6)], "#2c4068", 0, .05); p.ell(x - 6, y - 29, x + 6, y - 18, "#24365c", 0, .05)
        for a in (.35, 1.92, 5.06):
            p.line([(x, y - 22), (x + 19 * math.sin(a), y - 22 - 19 * math.cos(a))], "#24365c", 0, .05, 2)
        leaf = "1c3c50 28505c 386c68 548c78 80a888"
        mk = lambda h, s: broad("round", h, leaf, "20304c 2c4464", s, .09, dab=(1.6, 2.4))
        woods(p, r, mk, 106, (30, 48), 27, "#48708c", .30, .16, skip=(214, 340))
        underwood(p, r, 106, "#48708c", .28, (6, 10), .16, skip=(218, 330), leaf=leaf)
        ground(p, ridge(45, 107, (9, 1.6), (50, .8)), "#1c3c34", "#4c7c54", 45, "#7ca078", tex=(70, 5), sun=-1)
        fence(p, -8, 440, 119, 27, 17, ("#3c3034", "#6c5448", "#a88c70"))
        ground(p, ridge(47, 120, (14, 1.6), (60, .7)), "#5c4c44", "#947c5c", 47, "#b8a078", tex=(80, 4), sun=-1)
        for _ in range(420):
            x, y, q = r.randint(0, W), r.randint(122, 149), r.choice((-1, 1))
            p.line([(x, y), (x + q * r.randint(2, 4), y + r.choice((-1, 0, 0, 1)))], r.choice(("#d8bc78", "#b89450", "#8c6c38", "#ecd898", "#6c5030")))
        self.coop(p, 268, 125)
        p.rect(236, 91, 252, 103, "#f0a848", .8); p.line([(244, 91), (244, 103)], "#6c3c20"); p.line([(236, 97), (252, 97)], "#6c3c20")
        for a, b, w in ((239, 103, 4), (247, 103, 4)):  # two hens asleep on the sill
            p.ell(a - w + 1, b - 5, a + w - 1, b, "#5c2c18")
        self.light(244, 97, 40, 30, WARM, .5, .05, .4)
        p.rect(262, 107, 274, 121, "#84502c"); p.line([(262, 107), (274, 107)], "#c89060"); p.line([(268, 107), (268, 121)], "#54301c"); p.line([(261, 113), (275, 113)], "#a0a4b8"); p.rect(267, 112, 269, 115, "#e8b850")  # the pop hole, barred
        self.lamppost_(p, 202, 126)
        for x, y in ((384, 125), (410, 127), (397, 115), (423, 116)):
            self.bale(p, x, y)
        self.trough(p, 170, 134)
        self.trail = [(284, 128), (296, 131), (308, 130), (321, 134), (334, 133), (347, 137), (361, 136), (376, 140)]
        self.straw(p)

    def lamppost_(self, p, x, g):
        p.rect(x - 1, g - 44, x + 1, g, WOOD[2]); p.line([(x - 1, g - 44), (x - 1, g)], WOOD[4]); p.line([(x - 1, g - 42), (x + 9, g - 42)], WOOD[3]); p.line([(x + 1, g - 36), (x + 6, g - 42)], WOOD[1])
        self.lamp = (x + 9, g - 41)

    def straw(self, p):
        """The heap you're hidden in, close by and dark, along the bottom left."""
        self.heap = []
        r = random.Random(8)
        for _ in range(1500):
            x = r.uniform(-6, 176) if r.random() < .8 else r.uniform(-6, 90)
            top = 150 - 46 * math.exp(-((x - 14) / 66) ** 2) - 16 * math.exp(-((x - 118) / 44) ** 2)
            y = r.uniform(top, 156)
            a, l = r.gauss(0, .9), r.uniform(5, 13)
            k = (y - top) / 40
            self.heap.append((x, y, x + l * math.cos(a), y - abs(l * math.sin(a)) * .8, ("#1c1a2c", "#2c2838", "#443c44", "#5c5048", "#8c784c", "#c8ac68")[max(0, min(5, int(4.6 - k * 5 + r.uniform(-1.4, 1.2))))]))
        self.heap.sort(key=lambda q: q[1])

    def move(self, p, t):
        x, y = self.lamp  # the lantern swings
        s = 1.6 * sin(t)
        p.line([(x, y), (x + s * .5, y + 5)], IRON[3]); self.head(p, x + s, y + 9); self.swing = x + s, y + 13
        for i, (a, b) in enumerate(self.trail):  # shrimp, in a line to the door
            p.ell(a - 3, b + 1, a + 4, b + 3, "#4c3c38")
            dots(p, a - 3, b - 3, [".ooo..", "ohhoo.", "ko..oo", "....oo", "..too."], {"o": ("#f07c48", .35), "h": ("#ffb888", .5), "k": "#5c2820", "t": ("#c85430", .3)}, i % 2 == 1)
        # Grubb: out from behind the hay, a look round, a shrimp, and back
        q = float(smooth(.10, .32, np.array(t)) * (1 - smooth(.74, .92, np.array(t))))
        gx = 420 - 62 * q
        hop = abs(sin(t * 5)) * 1.5 if .10 < t < .32 or .74 < t < .92 else 0
        self.grubb(p, gx, 142 - hop, t)
        for a, b, c_, d_, col in self.heap:
            p.line([(a, b), (c_, d_)], col, 0, .45)

    def grubb(self, p, x, y, t):
        """Knee-high, with a sack bigger than he is."""
        p.ell(x - 9, y - 1, x + 22, y + 2, "#382c30")
        p.ell(x + 1, y - 25, x + 21, y - 2, "#6c5438"); p.ell(x + 1, y - 25, x + 18, y - 5, "#a08454"); p.ell(x + 3, y - 23, x + 12, y - 10, "#c8a870"); p.poly([(x + 3, y - 21), (x - 2, y - 17), (x + 4, y - 14)], "#a08454"); p.line([(x + 2, y - 20), (x + 3, y - 15)], "#e8d0a0")
        for a, b in ((14, -26), (17, -22), (9, -27)):  # feathers sticking out
            p.line([(x + a - 1, y + b + 3), (x + a + 1, y + b)], "#ffffff"); p.dot(x + a, y + b + 1, "#c8ccd8")
        dots(p, x - 11, y - 15, ["....y.y.y...", "....yyyyy...", "g...gGGGg..g", "gg.gGGGGGggg", ".ggGeGGeGgg.", ".LGGkGGkGg..", "LLGGGGGGg...", ".L.GddddG...", "...rGGGr....", "..GrrrrrG...", "..Grrrrrg...", "..G.rrr.g...", "...bbbbb....", "...gg.gg....", "..bbb.bbb..."],
             {"y": "#ffd050", "g": "#4c8c34", "G": "#84c048", "L": "#b0e068", "e": ("#fff4a0", 1), "k": "#24300c", "d": "#2c3c14", "r": "#a83c34", "b": "#5c4028"})

    def lights(self, t):
        x, y = self.swing
        return super().lights(t) + [(x, y, 96, 72, LAMP, 1.3 + .08 * sin(t * 3), .10), (x, y, 26, 26, LAMP, .5, .22), (x, 130, 74, 16, LAMP, .55, 0), (372, 134, 70, 36, (1.0, .84, .5), .55, 0)]

    def breath(self, rgb, L, t):
        return mist(rgb, L, t, 41, "#a8c0dc", 105, 6, .30, 30, 8)

    def spark(self, d, t):
        x, y = self.swing
        self.moths(d, t, x, y)
        self.flies(d, t, 18, 10, 210, 92, 126)
        for i in range(3):  # hens asleep
            q = (t + i / 3) % 1
            if q < .8:
                a, b = 238 - q * 8 + 1.5 * sin(q * 2), 86 - q * 16
                for u, v in ((0, 0), (1, 0), (2, 0), (3, 0), (2, 1), (1, 2), (0, 3), (1, 3), (2, 3), (3, 3)):
                    d.point((a + u, b + v), fill=(210, 222, 255))
