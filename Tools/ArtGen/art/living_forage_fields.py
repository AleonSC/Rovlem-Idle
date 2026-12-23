"""Foraging's plants of the open country: flax, berries, cotton, a nesting hedge, the henhouse, sunfruit, the wild hive. A field, lane
or farmyard by daylight, on the trees' kit. living_forage.py lists them."""

from .living_forage_kit import *  # noqa: F401,F403
from .living_forage_kit import _new

MEADOW = ("#3a6a2a", "#5a8c34", "#88b444", "#b8d85c")
SUN = (1.0, .92, .66)
round_ = lambda leaf, tw=.09, dab=(1.6, 2.4): (lambda h, s: broad("round", h, leaf, OAKB, s, tw, dab=dab))


def stook(p, x, y, h=26, w=20):
    """Cut flax stood up to dry: sheaves leaning together, tied round the middle."""
    p.ell(x - w * .55, y - 3, x + w * .75, y + 3, "#2c4c5c")
    r = random.Random(int(x))
    tie = y - h * .66
    for i in range(int(h) + 1):  # the body: a skirt of straw gathered at the tie, a brush of heads above it
        yy = y - i
        k = i / h
        hw = w * (.50 - .34 * (k / .66) ** .8) if k < .66 else w * (.16 + .16 * ((k - .66) / .34) ** .8)
        for e in range(int(x - hw), int(x + hw) + 1):
            u = (e - x) / max(1, hw)
            v = 2.2 - 1.5 * u + 1.2 * math.sin(e * 1.7 + (e - x) * i * .02) + r.uniform(-.5, .5) - (.9 if k < .12 else 0)
            p.dot(e, yy, ("#6c5028", "#94703a", "#c09a50", "#e0c070", "#f8e4a0")[max(0, min(4, int(v)))])
    for i in range(16):
        a = r.uniform(-1, 1)
        p.line([(x + a * w * .30, y - h + 1), (x + a * w * .40, y - h - r.randint(1, 4))], r.choice(("#c09a50", "#f0d890", "#94703a"))); p.dot(x + a * w * .4, y - h - 3, r.choice(("#e0b860", "#a8844c")))
    p.rect(x - w * .17, tie - 1, x + w * .17, tie + 1, "#7c4c24"); p.line([(x - w * .17, tie - 1), (x + w * .17, tie - 1)], "#d09c60")


# ================================================================== 1
class FlaxPatch(Scene):
    """A meadow corner at midday: five stands of flax in flower by the rail fence, the weaver's cottage past it."""
    amb = (.84, .85, .82)

    def build(self, p):
        r = self.rng
        ground(p, ridge(3, 84, (6, 9), (26, 2)), "#6c94bc", "#98bcd4", 3, lit=.05, haze=("#cce4ec", .6))
        ground(p, ridge(4, 95, (7, 5), (40, 1)), "#7ca070", "#b4c888", 4, lit=.1, tex=(26, 5), haze=("#dce8b8", .5))
        mk = round_(TREES)
        woods(p, r, mk, 103, (27, 36), 13, "#b4d0b4", .46)
        woods(p, r, mk, 109, (36, 51), 25, "#8cb478", .20, .5, skip=(84, 156))
        underwood(p, r, 109, "#8cb478", .20, skip=(92, 146))
        cottage(p, 104, 109, .95)
        ground(p, ridge(5, 108, (9, 2), (50, 1)), "#3c7430", "#94c44c", 5, "#c8e470", tex=(70, 5))
        for i, x in enumerate((60, 68, 76, 84)):  # linen bleaching on the grass
            p.poly([(x, 113), (x + 5, 113), (x + 3, 118), (x - 3, 118)], ("#f8f4ec", "#dce4f0")[i % 2])
        grass(p, r, 160, 110, 120, MEADOW, (1, 3))
        fence(p, -8, 440, 125, 28, 17)
        grass(p, r, 470, 122, 150, MEADOW, (2, 6))
        flowers(p, r, 90, 124, 149, ("#fffcf0", "#f8d048", "#f07860", "#fffcf0", "#e8a8e0"))
        self.beds = [(flax_clump(i + 1, 66, 31, 92), x, y) for i, (x, y) in enumerate(((43, 144), (130, 139), (212, 146), (306, 140), (400, 145)))]
        basket(p, 260, 146, 22, 11, self.cut)
        self.sky_ = [(cumulus(1, 74, 22), 118, 8), (cumulus(2, 92, 26), 236, 2), (cumulus(3, 50, 15), 20, 26), (cumulus(4, 58, 17), 368, 34), (cumulus(5, 34, 9), 206, 42)]

    @staticmethod
    def cut(p, x, y):
        r = random.Random(4)
        for i in range(22):
            a = r.uniform(-1, 1)
            p.line([(x + a * 5, y + 3), (x + a * 11, y - 10 - r.uniform(0, 5))], r.choice(STEM))
            p.rect(x + a * 11, y - 12 - (i % 4), x + a * 11 + 1, y - 11 - (i % 4), r.choice(("#7ca0f8", "#a8c4ff", "#5070d0")))

    def sky(self, t):
        rgb = sun(self.grad("#3c88d0", "#74b8e8", "#b8e0ec", "#ecf4d4", bottom=100), 353, 22, 9, "#fffbe0", "#fff4c8", .85, 9)
        return cloudy(rgb, t, self.sky_)

    def dyn(self, p, t):
        for i, (sp, x, y) in enumerate(self.beds):
            p.ell(x - 28, y - 3, x + 32, y + 3, "#2c5c28")
            p.tree((rolling(sp[0], 3.2, t, 1.5, -x / W * 1.5, .16), sp[1]), x, y)

    def lights(self, t):
        return [(353, 40, 230, 130, SUN, .42, .0), (216, 142, 190, 40, SUN, .16 + .04 * sin(t), 0)]

    def air(self, rgb, L, t):
        rgb = smoke(rgb, t, 128, 78, "#f4f4ec", 30, 16, .55, 6, 1.4, 4)
        rgb = mist(rgb, L, t, 5, "#f4f4d4", 103, 6, .22, 30)
        return gust(rays(rgb, 353, 22, "#fff0b0", .13, t, 1.0), t, 108)

    def post(self, d, t):
        butterflies(d, t, ((92, 104), (176, 116), (262, 106), (348, 112), (60, 118)), ("#fff4b0", "#ffffff", "#a8d0ff", "#ffb458"), 3)
        birds(d, t, 4, 150, 46, (70, 92, 120))
        fireflies(d, t, 14, (20, 90, 410, 140), "#fffce0", 4, (210, 226, 150))


# ================================================================== 2
def hedgerow(p, r, scene, kind, leaf, seed0, spots=((24, 120, 6), (52, 126, 9), (96, 134, 12), (150, 142, 15), (200, 150, 17))):
    """The lane's bushes, both sides, where they stand today, larger towards you. Far ones first."""
    out = []
    for i, (off, base, q) in enumerate(spots):
        for s in (-1, 1):
            w = int(q * 3.6)
            out.append((bush(kind, w, int(w * .72), seed0 + i * 2 + (s > 0), leaf, (1.5, 2.5) if q < 10 else (2.2, 3.8)), 216 + s * (off + 14 + q * .4 + (i * 5 + (s > 0) * 3) % 5), base, i))
    return out


class BerryBush(Scene):
    """A country lane late in the afternoon: berry bushes down both sides, a robin on the gatepost, a village spire far off."""
    amb = (.84, .78, .78)

    def build(self, p):
        r = self.rng
        ground(p, ridge(13, 84, (6, 8), (26, 2)), "#8c80a8", "#b8a4b8", 13, lit=.05, haze=("#ffd8b8", .6))
        ground(p, ridge(14, 95, (7, 5), (40, 1)), "#84a068", "#c0c480", 14, lit=.1, tex=(26, 5), haze=("#fce0a8", .5))
        self.spire(p, 238, 98)
        mk = round_(TREES)
        woods(p, r, mk, 103, (27, 36), 13, "#dcc8a0", .46, skip=(214, 262))
        woods(p, r, mk, 109, (39, 57), 27, "#a8b478", .20, .5, skip=(176, 256))
        underwood(p, r, 109, "#a8b478", .20, skip=(170, 262))
        ground(p, ridge(15, 109, (9, 2), (50, 1)), "#3c6c2c", "#94bc48", 15, "#d8e478", tex=(70, 5))
        fence(p, -8, 440, 122, 28, 14, ("#4c3430", "#84604c", "#d0a070"), skip=(178, 254))
        self.lane = lane(p, r, 216, 109, 6, 74)
        keep = lambda x, y: abs(x - self.lane(y)[0]) < self.lane(y)[1] + 2
        grass(p, r, 460, 111, 150, MEADOW, (2, 6), keep=keep)
        flowers(p, r, 76, 116, 149, ("#fffcf0", "#f8c848", "#f8b0c8", "#b8a0f0"), keep=keep)
        for x, y in ((183, 121), (249, 121)):  # the gateposts, and the gate swung back
            p.rect(x, y - 21, x + 3, y, "#84604c"); p.rect(x, y - 21, x, y, "#d8a878"); p.rect(x - 1, y - 23, x + 4, y - 21, "#c89468")
        self.rows = hedgerow(p, r, self, "berry", GREEN, 10)
        basket(p, 166, 146, 22, 11, self.picked)
        self.sky_ = [(cumulus(11, 80, 20, "b094b8 d4acc0 f0c8c0 ffe4d0 fff8e8"), 250, 8), (cumulus(12, 58, 15, "b094b8 d4acc0 f0c8c0 ffe4d0 fff8e8"), 10, 10), (cumulus(13, 44, 11, "b094b8 d4acc0 f0c8c0 ffe4d0 fff8e8"), 372, 30), (cumulus(14, 40, 9, "b094b8 d4acc0 f0c8c0 ffe4d0 fff8e8"), 176, 38)]

    def spire(self, p, x, y):
        a, b, e = "#a88c98", "#e0b8a4", "#7c6480"
        p.rect(x - 4, y - 24, x + 4, y, a, 0, .2); p.rect(x - 4, y - 24, x - 3, y, b, 0, .2)
        p.poly([(x - 6, y - 24), (x, y - 46), (x + 6, y - 24)], e, 0, .2); p.line([(x - 6, y - 24), (x, y - 46)], b, 0, .2)
        p.rect(x - 1, y - 20, x + 1, y - 16, "#ffe0a0", .5)
        for i, (q, w, h) in enumerate(((-24, 14, 7), (9, 15, 8), (27, 11, 6))):
            p.rect(x + q, y - h, x + q + w, y, b, 0, .2); p.poly([(x + q - 2, y - h), (x + q + 3, y - h - 6), (x + q + w - 3, y - h - 6), (x + q + w + 2, y - h)], ("#b06c64", "#94606c", "#b06c64")[i], 0, .2)
            p.rect(x + q + 4, y - h + 2, x + q + 5, y - h + 4, "#ffe0a0", .5)

    @staticmethod
    def picked(p, x, y):
        r = random.Random(3)
        for i in range(34):
            a = r.uniform(-1, 1)
            b = y - 1 - (1 - a * a) * 4 * r.random()
            p.rect(x + a * 9, b, x + a * 9 + 1, b + 1, r.choice(("#b01c3c", "#d83450", "#8c1434"))); p.dot(x + a * 9, b, r.choice(("#ff7c84", "#d83450")))

    def sky(self, t):
        rgb = sun(self.grad("#5c7cc0", "#a4a4d8", "#f0c4c8", "#ffe4b8", bottom=100), 108, 36, 11, "#fffbe0", "#ffdc9c", .9, 9)
        return cloudy(rgb, t, self.sky_)

    def dyn(self, p, t):
        for i, (sp, x, y, k) in enumerate(self.rows):
            shrub(p, sp, x, y, t, .5 + k * .4, -x / W * 1.2, "#2c5024", ("#f8f0a0", 1 if x < 108 else -1, -1, .42))
        self.robin(p, 249 + 1, 98, t)

    def robin(self, p, x, y, t):
        n = 1 if (t * 2) % 1 > .6 else 0
        p.ell(x - 2, y - 5, x + 3, y - 1, "#84604c"); p.rect(x - 3, y - 4, x - 1, y - 1, "#f07840"); p.ell(x - 3, y - 7 + n, x, y - 4 + n, "#a87c54")
        p.dot(x - 2, y - 6 + n, "#1c1210"); p.dot(x - 4, y - 5 + n, "#e8b040"); p.line([(x + 3, y - 3), (x + 6, y - 5 - n)], "#6c4c38")

    def lights(self, t):
        return [(108, 50, 230, 120, (1.0, .82, .56), .50 + .04 * sin(t), .0)]

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 15, "#ffe8c4", 104, 6, .30, 30)
        return gust(rays(rgb, 108, 36, "#ffdc94", .20, t, 1.4), t, 110, "#ffe098")

    def post(self, d, t):
        butterflies(d, t, ((120, 108), (302, 112), (356, 100)), ("#fff4b0", "#f8a8d0", "#ffffff"), 5)
        birds(d, t, 5, 200, 26, (92, 76, 108))
        fireflies(d, t, 20, (20, 80, 410, 142), "#fff4c0", 5, (232, 210, 140))


# ================================================================== 3
class CottonBush(Scene):
    """The same country at noon: rows of cotton in boll either side of the lane, a handcart of picked cotton."""
    amb = (.86, .85, .82)

    def build(self, p):
        r = self.rng
        ground(p, ridge(23, 82, (6, 8), (26, 2)), "#7c98b4", "#a8bcc8", 23, lit=.05, haze=("#ece8d0", .6))
        mk = round_(TREES)
        woods(p, r, mk, 101, (27, 36), 13, "#c8d0b4", .46)
        woods(p, r, mk, 107, (39, 57), 27, "#98b078", .20, .5, skip=(150, 282))
        underwood(p, r, 107, "#98b078", .20, skip=(156, 252))
        self.barn(p, 164, 107)
        ground(p, ridge(25, 106, (9, 1.4), (50, .8)), "#5c5c30", "#94944c", 25, "#c8cc70", tex=(70, 5))
        self.lane = lane(p, r, 216, 107, 6, 74, ("#84603c", "#b08850", "#d0a870", "#ecd098"))
        self.crop = []
        for k in range(9):  # rows of cotton running to the lane's far end
            y = 109 + 43 * (k / 8) ** 1.45
            s = 1 + 5.4 * (k / 8) ** 1.3
            im, d = _new(W, int(s * 2.4 + 6))
            for x in range(-4, W + 8, max(3, int(s * 2.8))):
                xx, m = x + r.uniform(-.8, .8) * s * .5, self.lane(y)
                if abs(xx - m[0]) < m[1] + s or (240 < xx < 330 and 118 < y < 140):
                    continue
                self.plant(d, r, xx, im.height - 1, s)
            self.crop.append((im, y, s))
        self.rows = [q for q in hedgerow(p, r, self, "cotton", GREEN, 40) if q[3] > 0]
        self.sky_ = [(cumulus(21, 96, 27), 96, 6), (cumulus(22, 60, 17), 212, 28), (cumulus(23, 44, 12), 22, 36), (cumulus(24, 52, 14), 376, 38), (cumulus(25, 36, 9), 268, 8)]

    @staticmethod
    def plant(d, r, x, y, s):
        ln(d, [(x, y), (x, y - s * 1.7)], "#7c5834")
        if s < 2.4:
            for _ in range(5):
                px(d, x + r.uniform(-.8, .8) * s, y - r.uniform(.3, 1.9) * s, r.choice(("#3c6c30", "#5c9444", "#7cac4c")))
            px(d, x + r.uniform(-.5, .5) * s, y - r.uniform(1.2, 2.2) * s, "#ffffff")
            return
        for q, col in ((1.0, "#2c5828"), (.92, "#44783a"), (.74, "#64984a")):  # a dome of leaves, darker below
            for i in range(int(4 + s)):
                u = r.uniform(-1, 1) * q
                a, b = x + u * s * 1.0, y - s * (.5 + 1.35 * q * r.random()) + (1 - q) * -s * .5
                d.polygon([(a - s * .34, b), (a, b - s * .26), (a + s * .34, b), (a, b + s * .22)], fill=c(col) + (255,))
        for i in range(2):
            a, b = x + (i - .5 + r.uniform(-.2, .2)) * s * 1.0, y - s * (1.0 + .9 * r.random())
            if s < 4:
                d.rectangle((a, b, a + 1, b + 1), fill=c("#f4f0f8") + (255,)); px(d, a, b, "#ffffff"); px(d, a + 1, b + 2, "#94703c")
            else:
                boll(d, a, b)

    def barn(self, p, x, y):
        p.rect(x, y - 17, x + 34, y, "#a8503c", 0, .5)
        for q in range(0, 35, 4):
            p.line([(x + q, y - 17), (x + q, y)], "#84382c", 0, .5)
        p.poly([(x - 3, y - 16), (x + 4, y - 27), (x + 17, y - 32), (x + 30, y - 27), (x + 37, y - 16)], "#7c6c70", 0, .5)
        p.line([(x - 3, y - 16), (x + 4, y - 27), (x + 17, y - 32), (x + 30, y - 27), (x + 37, y - 16)], "#c8bcb8", 0, .5)
        p.rect(x + 11, y - 13, x + 23, y, "#4c2420", 0, .5); p.line([(x + 11, y - 13), (x + 23, y - 13), (x + 23, y), (x + 11, y), (x + 11, y - 13)], "#f0dcc8", 0, .5)
        p.rect(x + 14, y - 24, x + 20, y - 19, "#4c2420", 0, .5); p.rect(x + 13, y - 4, x + 21, y, "#f4f0ec", 0, .5)

    def cart(self, p, x, y):
        p.ell(x - 28, y - 3, x + 30, y + 3, "#6c4c30")
        p.line([(x + 22, y - 12), (x + 45, y - 4)], "#6c4428", w=2); p.line([(x + 22, y - 13), (x + 45, y - 5)], "#c08c58")
        r = random.Random(7)
        for i in range(46):  # the heap of cotton
            u = r.uniform(-1, 1)
            a, b, s = x + u * 21, y - 20 - (1 - u * u) * 13 * r.random(), r.uniform(2, 3.6)
            p.ell(a - s, b - s, a + s, b + s, "#ccc8dc"); p.ell(a - s, b - s, a + s - 1, b + s - 1.6, ("#ffffff", "#f0ecf4")[i % 2])
        for j in range(4):
            p.rect(x - 24, y - 20 + j * 3, x + 24, y - 18 + j * 3, ("#a8744c", "#94623c")[j % 2]); p.line([(x - 24, y - 20 + j * 3), (x + 24, y - 20 + j * 3)], "#d8a470")
        for q in (-24, 0, 23):
            p.rect(x + q, y - 23, x + q + 1, y - 9, "#6c4428")
        a = lambda k: (x - 6 + 9 * math.cos(k), y - 8 + 9 * math.sin(k))
        p.ell(x - 16, y - 18, x + 4, y + 1, "#4c2c1c"); p.ell(x - 14, y - 16, x + 2, y - 1, "#c89c70"); p.ell(x - 13, y - 15, x + 1, y - 2, "#6c6440")
        for k in range(4):
            u, v = a(k * math.pi / 4), a(k * math.pi / 4 + math.pi)
            p.line([u, v], "#a87850")
        p.ell(x - 8, y - 10, x - 4, y - 6, "#4c2c1c")

    def sky(self, t):
        rgb = sun(self.grad("#3c80c8", "#80b8e0", "#c8dcdc", "#f4ecc8", bottom=98), 324, 28, 9, "#fffbe0", "#fff0c0", .85, 9)
        return cloudy(rgb, t, self.sky_)

    def dyn(self, p, t):
        for i, (im, y, s) in enumerate(self.crop):
            for sp, x, yy, k in self.rows:
                if (self.crop[i - 1][1] if i else 0) < yy <= y:
                    shrub(p, sp, x, yy, t, .5 + k * .35, -x / W * 1.2, "#3c4c20", ("#fcf4b0", 1 if x < 324 else -1, -1, .4))
            p.stamp(rolling(im, .5 + s * .3, t, 1.5, 0, .10), 0, int(y) - im.height + 1)
        self.cart(p, 284, 137)

    def lights(self, t):
        return [(324, 44, 230, 130, SUN, .46, .0), (216, 142, 190, 40, SUN, .14 + .04 * sin(t), 0)]

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 25, "#f8f0d0", 102, 6, .26, 30)
        return gust(rays(rgb, 324, 28, "#fff0b0", .14, t, 2.0), t, 108)

    def post(self, d, t):
        butterflies(d, t, ((108, 104), (150, 116), (330, 106)), ("#fff4b0", "#ffb8dc", "#a8d0ff"), 7)
        r = random.Random(3)
        for i in range(22):  # cotton fluff on the air
            q, x0, y0 = (t + r.random()) % 1, r.uniform(-20, W - 60), r.uniform(70, 140)
            if .05 < q < .95:
                x, y = x0 + 80 * q, y0 - 10 * q + 4 * sin(q * 2 + i * .1)
                d.point((x, y), fill=(255, 255, 255)); d.point((x + 1, y), fill=(226, 226, 236))
        birds(d, t, 4, 120, 40, (70, 92, 120))


# ================================================================== 4
class NestingHedge(Scene):
    """Early morning: a hawthorn hedge white with may along a ploughed field, four nests in it, the birds already up."""
    amb = (.80, .77, .82)
    NESTS = ((54, 119), (173, 116), (288, 120), (385, 117))

    def build(self, p):
        r = self.rng
        ground(p, ridge(33, 82, (5, 8), (22, 2)), "#8c94bc", "#b8b4cc", 33, lit=.05, haze=("#fcdcc8", .65))
        ground(p, ridge(34, 92, (7, 5), (40, 1)), "#98a490", "#ccc8a0", 34, lit=.1, tex=(26, 5), haze=("#fce4c0", .55))
        woods(p, r, round_(TREES), 97, (18, 27), 17, "#e0ccc0", .60)
        ground(p, ridge(35, 97, (8, 1.4)), "#74904c", "#b8c46c", 35, "#e4e08c", tex=(70, 5))
        for y in range(98, 118):  # the field beyond: young rows running away
            k = (y - 97) / 20
            for i in range(-30, 31):
                x = 150 + i * (4 + 22 * k)
                if 0 <= x < W:
                    p.rect(x, y, x + 1 + 3 * k, y, "#84643c" if y % 2 else "#94744c")
        self.hedge = self.grow(r)
        ground(p, ridge(37, 134, (20, 1.2)), "#3c6c30", "#88b44c", 37, "#c4dc70", tex=(70, 5))
        grass(p, r, 330, 133, 150, MEADOW, (2, 6))
        for _ in range(64):  # primroses and violets at its foot
            x, y = r.randint(4, W - 4), r.randint(137, 149)
            col = r.choice((("#d8b848", "#fff09c", "#fffcd8"), ("#d8b848", "#fff09c", "#fffcd8"), ("#6c4cb0", "#9c7ce0", "#c8b4ff")))
            for q in (-2, 2):
                p.line([(x, y), (x + q, y - 1)], "#4c8c3c")
            p.rect(x - 1, y - 4, x + 1, y - 3, col[1]); p.dot(x, y - 5, col[2]); p.dot(x, y - 2, col[0]); p.dot(x, y - 3, "#e89030")
        self.tufts, d = _new(W, 20)  # grass over the hedge's foot
        for _ in range(330):
            x, y = r.randint(0, W), r.randint(10, 19)
            ln(d, [(x, y), (x + r.choice((-1, 0, 1)), y - r.randint(3, 8))], r.choice(MEADOW))
        cl = "a89cc0 ccb4cc ecccd0 ffe4dc fff8f0"
        self.sky_ = [(cumulus(31, 84, 18, cl), 112, 12), (cumulus(32, 66, 15, cl), 300, 20), (cumulus(33, 90, 20, cl), 356, 0), (cumulus(34, 40, 9, cl), 214, 44)]

    def grow(self, r):
        """The hedge: overlapping domes of leaves, may in drifts over them, dark hollows for the nests."""
        im, d = _new(W + 40, 62)
        lf = ramp(HEDGE)
        d.rectangle((0, 30, W + 40, 61), fill=c("#163420") + (255,))
        for x in range(4, W + 40, 7):  # stems and shade at its foot
            ln(d, [(x + r.randint(-2, 2), 61), (x + r.randint(-5, 5), 44)], r.choice(("#4c3428", "#2c2420", "#64483a")))
        lumps = [(x + r.uniform(-4, 4), 34 + r.uniform(-5, 5), 15, 12) for x in range(0, W + 44, 17)] + [(x + r.uniform(-4, 4), 24 + r.uniform(-7, 4), 15, 11) for x in range(8, W + 44, 21)] + \
                [(x + r.uniform(-4, 4), 45 + r.uniform(-2, 3), 16, 9) for x in range(0, W + 44, 19)]
        leaves(d, lumps, lf, r, (2.2, 3.8), 1.15)
        im = im.crop((0, 0, im.width, 58))
        d = ImageDraw.Draw(im)
        for _ in range(150):  # grass grown up into it
            x = r.randint(0, W + 39)
            ln(d, [(x, 57), (x + r.choice((-1, 0, 1)), 57 - r.randint(2, 7))], r.choice(MEADOW))
        a = np.asarray(im)
        for _ in range(62):  # sprays of blossom
            x, y = r.randint(0, W + 39), r.randint(12, 48)
            if any(abs(x - 20 - nx) < 15 and abs(y - (ny - 78)) < 11 for nx, ny in self.NESTS):
                continue
            for _ in range(r.randint(7, 17)):
                u, v = int(x + r.gauss(0, 6)), int(y + r.gauss(0, 3.4))
                if 2 < u < W + 37 and 2 < v < 56 and a[v, u, 3]:
                    if r.random() < .6:
                        may(d, u, v, r)
                    else:
                        px(d, u, v, "#ffffff"); px(d, u + 1, v + 1, "#dcb8d4")
        for nx, ny in self.NESTS:
            d.ellipse((nx + 20 - 12, ny - 78 - 11, nx + 20 + 12, ny - 78 + 5), fill=c("#16301c") + (255,))
            d.ellipse((nx + 20 - 9, ny - 78 - 9, nx + 20 + 9, ny - 78 + 5), fill=c("#0e2014") + (255,))
        return im

    def sky(self, t):
        rgb = sun(self.grad("#5478bc", "#98a8dc", "#e8c4d0", "#ffe0bc", bottom=94), 72, 46, 12, "#fffbe4", "#ffdca4", .92, 9)
        return cloudy(rgb, t, self.sky_)

    def dyn(self, p, t):
        im = self.hedge
        sw = np.asarray(im)
        k = np.arange(im.height)[:, None]
        x = np.arange(im.width)[None, :]
        s = np.floor(1.5 * np.clip(1 - k / 40, 0, 1) * lc.dsin(TAU * t - x * .018 + k * .05) + .5).astype(int)
        p.stamp(Image.fromarray(sw[np.broadcast_to(k, s.shape), np.clip(x - s, 0, im.width - 1)], "RGBA"), -20, 78)
        p.stamp(self.tufts, 0, 124)
        for i, (x, y) in enumerate(self.NESTS):
            if i == 1:  # chicks, all mouth when a parent comes
                g = .5 + .5 * sin(t * 2)
                for q in (-6, 0, 6):
                    h = 7 + 3 * g + 2 * (q == 0)
                    p.rect(x + q - 1, y - h, x + q + 1, y, "#8c6858"); p.line([(x + q - 1, y - h), (x + q - 1, y)], "#c09c84")
                    p.ell(x + q - 2, y - h - 2, x + q + 2, y - h + 2, "#a88470"); p.dot(x + q - 1, y - h, "#1c1210")
                    p.poly([(x + q - 2, y - h - 3 - 2 * g), (x + q + 2, y - h - 3 - 2 * g), (x + q, y - h)], "#ffc040"); p.dot(x + q, y - h - 2, "#e04840")
                nest(p, x, y + 2, 21, n=0)
            else:
                nest(p, x, y + 2, 21, ("#a8dcec", "", "#a8dcec", "#f0e4cc")[i])
        self.songbird(p, 292, 100, t, False)
        self.songbird(p, 128, 98, t + .4, True)

    def songbird(self, p, x, y, t, flip):
        e, n = (-1 if flip else 1), (1 if (t * 3) % 1 > .6 else 0)
        X = lambda a, b: (x + e * a, y - b)
        bx = lambda a, b, u, v: (min(x + e * a, x + e * u), y - b, max(x + e * a, x + e * u), y - v)
        p.line([X(-5, 4), X(-11, 1)], "#4c5c84", w=2)
        p.ell(*bx(-6, 9, 5, 0), "#5c74a8"); p.ell(*bx(-3, 6, 6, 0), "#f0b484"); p.line([X(-5, 5), X(1, 3)], "#344468")
        p.ell(*bx(1, 13 + n, 8, 6 + n), "#6c88c0"); p.dot(*X(6, 10 + n), "#141420"); p.line([X(9, 10 + n), X(10, 10 + n + n)], "#f0c050")
        p.line([X(-1, 0), X(-1, -2)], "#7c5c44"); p.line([X(2, 0), X(2, -2)], "#7c5c44")

    def lights(self, t):
        return [(72, 60, 250, 120, (1.0, .80, .60), .52 + .03 * sin(t), .0)]

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 35, "#fff0dc", 100, 7, .50, 30)
        return gust(rays(rgb, 72, 46, "#ffdca0", .20, t, .5), t, 112, "#ffe4a8", .12)

    def post(self, d, t):
        for i in range(9):  # swallows over the field
            q = (t + i * .37) % 1
            x, y = 40 + (i * 53) % 370 + 26 * sin(t + i * .23), 26 + (i * 29) % 50 + 6 * sin(t * 2 + i * .4)
            flier(d, t, x, y, (60, 52, 84), (92, 80, 116), 3 if i % 3 else 4, 6, i * .19)
        feathers(d, t, 7, 6, ("#ffffff", "#f0e4dc", "#c8d0e8"), 30, 132)
        fireflies(d, t, 16, (20, 84, 410, 140), "#fff8d8", 5, (240, 220, 180))


# ================================================================== 5
class Henhouse(Scene):
    """The farmyard on a bright morning: the coop with its ramp and lit window, hens in the straw, a cock on the ridge."""
    amb = (.86, .84, .80)

    def build(self, p):
        r = self.rng
        ground(p, ridge(43, 86, (6, 8), (26, 2)), "#7c9cac", "#acc4b8", 43, lit=.05, haze=("#e8ecc8", .6))
        ground(p, ridge(44, 97, (7, 4), (40, 1)), "#74a454", "#b8d078", 44, lit=.1, tex=(26, 5), haze=("#e4ecac", .45))
        for x, y in ((40, 96), (58, 98), (350, 95), (372, 98), (394, 96)):  # sheep on the hill
            p.ell(x, y, x + 6, y + 4, "#f8f4ec", 0, .3); p.dot(x + 6, y + 1, "#4c4044", 0, .3)
        mk = round_(TREES)
        woods(p, r, mk, 108, (33, 51), 30, "#a4c080", .24, .5, skip=(156, 276))
        underwood(p, r, 108, "#a4c080", .24, (6, 10), skip=(160, 272))
        ground(p, ridge(45, 109, (9, 1.6), (50, .8)), "#3c7430", "#94c44c", 45, "#c8e470", tex=(70, 5))
        fence(p, -8, 440, 121, 27, 17, ("#5c3c28", "#94683f", "#d0a068"))
        ground(p, ridge(47, 121, (14, 1.6), (60, .7)), "#a07840", "#dcb870", 47, "#f0d890", tex=(80, 4))
        for _ in range(420):  # straw
            x, y, q = r.randint(0, W), r.randint(123, 149), r.choice((-1, 1))
            p.line([(x, y), (x + q * r.randint(2, 4), y + r.choice((-1, 0, 0, 1)))], r.choice(("#f8dc88", "#e0b854", "#c89840", "#fff0b0", "#a87c34")))
        grass(p, r, 90, 121, 126, MEADOW, (2, 5))
        self.coop(p, 216, 126)
        self.bale(p, 312, 131); self.bale(p, 338, 133); self.bale(p, 325, 121)
        self.trough(p, 118, 137)
        for x, col in ((146, "#e8dcc0"), (156, "#d8c8a4")):  # sacks of corn by the wall
            p.poly([(x - 6, 129), (x - 7, 118), (x - 3, 112), (x + 3, 112), (x + 7, 118), (x + 6, 129)], col); p.line([(x - 6, 128), (x - 7, 118), (x - 3, 112)], "#fffcec")
            p.line([(x - 3, 113), (x + 3, 113)], "#a87848"); p.line([(x + 6, 128), (x + 7, 118)], "#a89468"); p.rect(x - 2, 119, x + 2, 122, "#c87840")
        for _ in range(26):  # corn spilt round them
            p.dot(150 + r.gauss(0, 12), 131 + r.randint(0, 5), "#ffc840")
        self.sky_ = [(cumulus(41, 78, 21), 116, 10), (cumulus(42, 60, 17), 258, 18), (cumulus(43, 46, 12), 48, 34), (cumulus(44, 84, 22), 346, 4), (cumulus(45, 40, 10), 330, 44)]

    def coop(self, p, x, y):
        """Plank walls on a stone foot, a shingled roof, the pop hole and its ramp, a lit window, nest boxes on the side."""
        w0, w1, top = x - 38, x + 38, y - 44
        p.ell(x - 46, y - 3, x + 60, y + 5, "#8c6434")
        p.rect(w0, top, w1, y - 3, "#a86838")
        for i, q in enumerate(range(w0, w1, 6)):
            col = ("#b87440", "#a06034", "#ac6a3a")[i % 3]
            p.rect(q, top, q + 5, y - 3, col); p.line([(q, top), (q, y - 3)], "#6c3c20"); p.line([(q + 1, top), (q + 1, y - 3)], "#d89860")
            for j in range(3):
                yy = top + (i * 11 + j * 15) % 40
                p.line([(q + 3, yy), (q + 3, yy + 5)], "#84502c")
            p.dot(q + 3, top + 2, "#f0d0a0"); p.dot(q + 3, y - 6, "#f0d0a0")
        p.poly([(w0 - 6, top + 1), (x, y - 76), (w1 + 6, top + 1)], "#94582f")
        for i in range(-34, 35, 6):
            p.line([(x + i, top + 1), (x + i, y - 71 + abs(i) * .72)], "#6c3c20")
        for i in range(w0 - 1, w1 + 1, 7):  # stones under it
            p.rect(i, y - 4, i + 5, y, "#8c8484"); p.line([(i, y - 4), (i + 5, y - 4)], "#c8bcb0"); p.line([(i, y), (i + 5, y)], "#5c5458")
        for s in (-1, 1):  # the roof: rows of shingles down each slope
            for i in range(9):
                k = i / 8
                a, b = x + s * (4 + 44 * k), y - 76 + 31 * k
                for j in range(7):
                    p.line([(a - s * 6, b - 3 + j * .9), (a + s * .5, b + 1 + j * .9)], ("#d86448", "#b84834", "#9c3828", "#842c24")[min(3, j // 2 + (s > 0))])
                p.line([(a + s * .5, b + 1), (a + s * .5, b + 6)], "#6c201c")
            p.line([(x, y - 80), (x + s * 48, y - 45)], "#f09468" if s < 0 else "#d86448")
            p.line([(x + s * 4, y - 70), (x + s * 48, y - 38)], "#54201c")
        p.rect(x - 3, y - 82, x + 3, y - 77, "#d86448"); p.line([(x - 3, y - 82), (x + 3, y - 82)], "#ffb088")
        p.ell(x - 5, y - 60, x + 5, y - 50, "#54301c"); p.ell(x - 4, y - 59, x + 4, y - 51, "#ffd070", .8)  # a round vent, lamp behind it
        p.line([(x - 4, y - 55), (x + 4, y - 55)], "#54301c"); p.line([(x, y - 59), (x, y - 51)], "#54301c")
        p.rect(x - 32, y - 36, x - 16, y - 22, "#f0dcc0"); p.rect(x - 30, y - 34, x - 18, y - 24, "#ffd884", .85)  # the window
        p.ell(x - 28, y - 29, x - 21, y - 23, "#8c4c24"); p.rect(x - 22, y - 32, x - 20, y - 27, "#8c4c24"); p.poly([(x - 28, y - 27), (x - 30, y - 31), (x - 26, y - 28)], "#8c4c24")  # someone still sitting
        p.rect(x - 22, y - 33, x - 21, y - 33, "#c83028"); p.dot(x - 19, y - 30, "#e09030"); p.rect(x - 34, y - 21, x - 14, y - 19, "#c89060")
        for q in range(5):
            p.dot(x - 32 + q * 4, y - 23, ("#f05c60", "#ffd048", "#ffffff")[q % 3]); p.dot(x - 31 + q * 4, y - 22, "#5c9c40")
        p.rect(x + 13, y - 31, x + 40, y - 14, "#8c5430"); p.poly([(x + 11, y - 31), (x + 14, y - 37), (x + 42, y - 37), (x + 46, y - 31)], "#b84834"); p.line([(x + 14, y - 37), (x + 42, y - 37)], "#f09468")
        for q in (0, 9, 18):  # the nest boxes
            p.rect(x + 15 + q, y - 28, x + 21 + q, y - 17, "#3c2014"); p.rect(x + 15 + q, y - 20, x + 21 + q, y - 17, "#f0d078"); p.line([(x + 14 + q, y - 16), (x + 22 + q, y - 16)], "#d89860")
        for a, b in ((17, 21), (19, 21), (36, 21)):
            p.ell(x + a, y - b, x + a + 1, y - b + 1, "#fff8ec")
        p.poly([(x + 24, y - 20), (x + 24, y - 24), (x + 27, y - 26), (x + 28, y - 28), (x + 30, y - 26), (x + 30, y - 20)], "#f4f0ec"); p.dot(x + 29, y - 28, "#e03028"); p.dot(x + 29, y - 26, "#1c1210")
        p.rect(x - 8, y - 20, x + 8, y - 4, "#e0b080"); p.rect(x - 6, y - 18, x + 6, y - 4, "#24140c")  # the pop hole
        for i in range(17):  # its ramp, cleats across it
            a, b = x - 6 + i * .8, y - 4 + i * .82
            p.line([(a, b), (a + 12, b)], "#e8b878" if i % 4 == 0 else ("#b07c48", "#a06c3c")[i % 2])
            p.dot(a, b, "#f8d8a0"); p.dot(a + 12, b, "#6c4424")

    def bale(self, p, x, y):
        p.ell(x - 14, y - 2, x + 18, y + 2, "#8c6434")
        r = random.Random(x)
        p.rect(x - 13, y - 13, x + 13, y, "#c89840")
        for _ in range(110):
            a, b = r.uniform(-13, 10), r.uniform(-13, 0)
            p.line([(x + a, y + b), (x + a + r.uniform(1, 4), y + b)], r.choice(("#f8dc88", "#e0b854", "#a87c34", "#fff0b0") if b < -4 else ("#a87c34", "#c89840", "#e0b854")))
        for q in (-6, 5):
            p.line([(x + q, y - 13), (x + q, y)], "#84502c")
        p.line([(x - 13, y - 13), (x + 13, y - 13)], "#fff0b0")

    def trough(self, p, x, y):
        p.ell(x - 16, y - 2, x + 19, y + 2, "#8c6434")
        p.poly([(x - 16, y - 9), (x + 16, y - 9), (x + 13, y), (x - 13, y)], "#84807c"); p.line([(x - 16, y - 9), (x - 13, y)], "#c8c4bc"); p.line([(x + 16, y - 9), (x + 13, y)], "#54504c")
        p.ell(x - 16, y - 11, x + 16, y - 7, "#b4b0a8"); p.ell(x - 14, y - 10, x + 14, y - 8, "#5c9cc8"); p.line([(x - 9, y - 9), (x + 2, y - 9)], "#d0f0ff")

    def sky(self, t):
        rgb = sun(self.grad("#3c88d0", "#78b8e8", "#bce0e8", "#f0f4d0", bottom=100), 40, 28, 9, "#fffbe0", "#fff4c8", .85, 9)
        return cloudy(rgb, t, self.sky_)

    def dyn(self, p, t):
        hen(p, 216, 45, "red", t, .3, True, 1.0, True)  # the cock on the ridge
        hen(p, 72, 135, "red", t, .0)
        hen(p, 162 + 8 * sin(t), 143, "white", t, .35, sin(t + .25) < 0)
        hen(p, 270 + 7 * sin(t + .4), 139, "gold", t, .6, sin(t + .65) < 0)
        hen(p, 353, 146, "red", t, .5, True)
        hen(p, 385, 138, "dark", t, .2)
        hen(p, 100, 146, "gold", t, .8, True, .9)
        for i in range(5):  # chicks after their mother
            a = 236 + i * 7 + 6 * sin(t + i * .12)
            b = 146 - (i % 2) * 3 - (1 if (t * 6 + i * .3) % 1 > .5 else 0)
            p.ell(a - 2, b - 4, a + 2, b, "#ffd850"); p.ell(a, b - 6, a + 3, b - 3, "#ffe888"); p.dot(a + 2, b - 5, "#1c1210"); p.dot(a + 4, b - 4, "#f08030"); p.dot(a, b + 1, "#e08030")

    def lights(self, t):
        return [(36, 40, 260, 140, SUN, .45, .0), (192, 97, 30, 22, WARMTH, .4 + .05 * sin(t * 3), .10)]

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 45, "#f4f4d4", 104, 6, .24, 30)
        return gust(rays(rgb, 40, 28, "#fff0b0", .16, t, 1.0), t, 118)

    def post(self, d, t):
        feathers(d, t, 8, 9, ("#ffffff", "#f0a860", "#fff4e0"), 92, 146, 7)
        butterflies(d, t, ((56, 112), (300, 104)), ("#ffffff", "#fff4b0"), 8)
        birds(d, t, 4, 220, 40, (70, 92, 120))
        fireflies(d, t, 16, (20, 80, 410, 140), "#fffce0", 6, (226, 210, 150))


WARMTH = (1.0, .72, .40)


# ================================================================== 7
class FlaxField(Scene):
    """A sea of flax in flower to the foot of the trees, rippling in the wind, three stooks of the first cut, a windmill."""
    amb = (.84, .86, .86)

    def build(self, p):
        r = self.rng
        ground(p, ridge(73, 82, (6, 9), (26, 2)), "#6c94c0", "#98bcdc", 73, lit=.05, haze=("#cce4f0", .6))
        ground(p, ridge(74, 94, (7, 5), (40, 1)), "#7ca478", "#b0cc8c", 74, lit=.1, tex=(26, 5), haze=("#d8e8bc", .5))
        mk = round_(TREES)
        woods(p, r, mk, 102, (24, 33), 12, "#b4d0c0", .46, skip=(100, 142))
        woods(p, r, mk, 107, (33, 48), 24, "#8cb480", .20, .5, skip=(90, 154))
        underwood(p, r, 106, "#8cb480", .20, skip=(104, 136))
        self.mill(p, 120, 105)
        p.rect(0, 106, W, H, "#4c6cb0")
        self.beds = []
        for k in range(12):  # beds of flax, each taller than the one behind
            q = k / 11
            y, h = 108 + 46 * q ** 1.5, 3 + 21 * q ** 1.35
            im, d = _new(W + 24, int(h * 1.25) + 5)
            n = int((W + 24) / (.9 + 1.7 * q))
            foot = im.height - 1
            for x in range(W + 24):  # the green under the flowers
                hh = h * (.62 + .10 * math.sin(x * .13 + k) + .08 * math.sin(x * .41 + k * 2))
                ln(d, [(x, foot), (x, foot - hh)], mixc("#7898d8", ("#3c7044", "#4c8048", "#447844")[(x * 7 + k) % 3], min(1, .25 + q * 1.1)))
            for _ in range(n):
                x, u = r.uniform(0, W + 24), r.random()
                hh = h * r.uniform(.66, 1.08)
                back = u < .3
                if q > .28:
                    ln(d, [(x, foot), (x + r.uniform(-1, 1), foot - hh)], mixc("#6c9ca8", r.choice(STEM), min(1, q * 1.6)))
                if q > .55 and u > .5:
                    for a in range(3, int(hh) - 2, 5):
                        px(d, x + (1 if a % 2 else -1), foot - a, "#94c060")
                cols = FLAXES[int(u * 2.99)]
                if q < .3:
                    px(d, x, foot - hh, r.choice(("#8cacf4", "#b0c8ff", "#6c8ce0", "#dce8ff")))
                elif u > .93:
                    px(d, x, foot - hh, "#d8b868"); px(d, x + 1, foot - hh, "#94703c")
                else:
                    blossom(d, x, foot - hh, cols if not back else ("#3450b0", "#5070d0", "#7c9ce8"), 1 if q < .5 else (3 if u > .72 and q > .75 else 2))
            self.beds.append((im, int(y), h))
        self.sky_ = [(cumulus(71, 70, 19), 70, 10), (cumulus(72, 60, 16), 30, 32), (cumulus(73, 90, 25), 196, 6), (cumulus(74, 48, 13), 384, 36), (cumulus(75, 40, 10), 300, 44)]

    def mill(self, p, x, y):
        p.poly([(x - 9, y + 2), (x - 6, y - 32), (x + 6, y - 32), (x + 9, y + 2)], "#d8d0c8", 0, .4); p.poly([(x - 9, y + 2), (x - 6, y - 32), (x - 3, y - 32), (x - 4, y + 2)], "#fffaf0", 0, .4)
        p.poly([(x + 9, y + 2), (x + 6, y - 32), (x + 3, y - 32), (x + 4, y + 2)], "#a8a4ac", 0, .4)
        p.poly([(x - 8, y - 32), (x - 4, y - 40), (x + 3, y - 41), (x + 8, y - 32)], "#94503c", 0, .4); p.line([(x - 8, y - 32), (x - 4, y - 40), (x + 3, y - 41)], "#e08c64", 0, .4)
        p.rect(x - 2, y - 6, x + 2, y + 2, "#6c4430", 0, .4); p.rect(x - 1, y - 21, x + 1, y - 17, "#54606c", 0, .4)

    def sails(self, p, x, y, t):
        for i in range(4):
            a = TAU * (t / 4 + i / 4)  # a quarter turn a loop: it comes round unnoticed
            u, v = math.cos(a), math.sin(a)
            tip = (x + u * 25, y + v * 25)
            for q in range(6, 25, 2):  # the lattice
                p.line([(x + u * q, y + v * q), (x + u * q - v * 5, y + v * q + u * 5)], "#fffaf0", 0, .4)
            p.line([(x + u * 5 - v * 5, y + v * 5 + u * 5), (tip[0] - v * 5, tip[1] + u * 5)], "#d8c8b0", 0, .4)
            p.line([(x, y), tip], "#7c5440", 0, .4)
        p.ell(x - 1, y - 1, x + 1, y + 1, "#54382c", 0, .4)

    def sky(self, t):
        rgb = sun(self.grad("#3480d0", "#6cb4ec", "#b0dcf0", "#e4f0dc", bottom=100), 353, 24, 9, "#fffbe0", "#fff4c8", .85, 9)
        return cloudy(rgb, t, self.sky_)

    def dyn(self, p, t):
        self.sails(p, 120, 71, t)
        st = [(54, 128), (252, 127), (378, 131)]
        for k, (im, y, h) in enumerate(self.beds):
            for x, sy in st:
                if (self.beds[k - 1][1] if k else 0) < sy <= y:
                    stook(p, x, sy + 2, 38, 26)
            p.stamp(rolling(im, .6 + h * .16, t, 2, k * .035, .26), -12, y - im.height + 1)

    def lights(self, t):
        return [(353, 40, 230, 130, SUN, .40, .0), (216, 142, 190, 44, SUN, .14 + .04 * sin(t), 0)]

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 75, "#e4f0f0", 104, 5, .28, 30)
        for i in range(2):  # gusts, one behind the other
            rgb = gust(rgb, (t + i * .5) % 1, 106, "#d8e8ff", .15, 60)
        return rays(rgb, 353, 24, "#fff0b0", .12, t, 1.0)

    def post(self, d, t):
        butterflies(d, t, ((100, 118), (190, 112), (320, 120), (150, 130)), ("#ffffff", "#fff4b0", "#ffb458", "#ffffff"), 9)
        birds(d, t, 4, 180, 44, (70, 92, 120))


# ================================================================== 8
class SunfruitBush(Scene):
    """The lane at sunset: sunfruit glowing on every bush, pollen hanging in the gold, the sun going down at its end."""
    amb = (.74, .60, .58)
    bloom = .9

    def build(self, p):
        r = self.rng
        ground(p, ridge(83, 84, (6, 8), (26, 2)), "#a85c78", "#d88880", 83, lit=.05, haze=("#ffc078", .6))
        ground(p, ridge(84, 95, (7, 5), (40, 1)), "#a87048", "#e0a858", 84, lit=.1, tex=(26, 5), haze=("#ffd080", .5))
        mk = round_("4c4428 74602c a48838 dcb848 fce878")
        woods(p, r, mk, 103, (27, 36), 13, "#fcb468", .46, skip=(192, 240))
        woods(p, r, mk, 109, (42, 60), 28, "#d89850", .20, .5, skip=(162, 270))
        underwood(p, r, 109, "#d89850", .20, skip=(170, 262), leaf="4c4428 74602c a48838 dcb848 fce878")
        ground(p, ridge(85, 109, (9, 2), (50, 1)), "#4c5820", "#a8a03c", 85, "#f8dc6c", tex=(70, 5))
        self.wall(p, r)
        self.lane = lane(p, r, 216, 109, 6, 74, ("#7c4c30", "#b07840", "#d89c54", "#f8cc7c"))
        keep = lambda x, y: abs(x - self.lane(y)[0]) < self.lane(y)[1] + 2
        grass(p, r, 460, 111, 150, ("#4c5820", "#788028", "#b4a83c", "#ecd45c"), (2, 6), keep=keep)
        flowers(p, r, 60, 116, 149, ("#fff0c0", "#ffb038", "#f87850", "#ffd868"), keep=keep)
        self.rows = hedgerow(p, r, self, "sunfruit", ROSY, 80)
        basket(p, 262, 146, 24, 12, self.picked)
        cl = "9c4c70 cc6470 f48c70 ffb878 ffe0a0"
        self.sky_ = [(cumulus(81, 90, 16, cl), 22, 14), (cumulus(82, 60, 12, cl), 118, 4), (cumulus(83, 84, 16, cl), 290, 12), (cumulus(84, 50, 10, cl), 366, 38), (cumulus(85, 44, 8, cl), 74, 46)]

    def wall(self, p, r):
        """A dry stone wall along the back of the bushes, open where the lane goes through."""
        for x0, x1 in ((-4, 176), (256, 436)):
            p.rect(x0, 111, x1, 122, "#6c4440")
            for j in range(3):
                x = x0 - r.randint(0, 6)
                while x < x1:
                    w = r.randint(6, 12)
                    a, b = max(x0, x), min(x1, x + w - 1)
                    y = 111 + j * 4
                    col = r.choice(("#a87864", "#94685c", "#bc8c70"))
                    p.rect(a, y, b, y + 2, col); p.line([(a, y), (b, y)], "#f0bc84" if j == 0 else "#d09c78")
                    x += w
            for x in range(x0, x1, 9):  # cope stones on edge
                p.rect(x, 107, x + 6, 110, r.choice(("#b08070", "#9c7060"))); p.line([(x, 107), (x + 6, 107)], "#fccc8c")

    @staticmethod
    def picked(p, x, y):
        for a, b, q in ((-7, 0, 3), (0, -1, 3), (7, 0, 3), (-4, -5, 3), (4, -5, 3)):
            p.ell(x + a - q, y + b - q, x + a + q, y + b + q, "#c86418"); p.ell(x + a - q, y + b - q, x + a + q - 1, y + b + q - 1, "#f8a02c", .25); p.ell(x + a - q + 1, y + b - q + 1, x + a, y + b, "#ffd860", .4)

    def sky(self, t):
        rgb = sun(self.grad("#5c4488", "#b05884", "#f07c6c", "#ffb464", "#ffe08c", bottom=100), 216, 76, 19, "#fff8d0", "#ffdc80", .9, 7)
        return cloudy(rgb, t, self.sky_)

    def dyn(self, p, t):
        for i, (sp, x, y, k) in enumerate(self.rows):
            shrub(p, sp, x, y, t, .5 + k * .4, -x / W * 1.2, "#4c3c1c", ("#ffe890", 1 if x < 216 else -1, -1, .6))

    def lights(self, t):
        g = 1 + .10 * sin(t)
        out = [(216, 84, 240, 110, (1.0, .72, .36), .85, .03)]
        return out + [(x, y - sp[0].height * .45, sp[0].width * .62, sp[0].height * .8, (1.0, .74, .28), .34 * g, .07) for sp, x, y, k in self.rows if k > 1]

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 85, "#ffc880", 104, 7, .40, 28)
        return gust(rays(rgb, 216, 76, "#ffbc5c", .30, t, .9, 24, 260), t, 110, "#ffc860", .13)

    def post(self, d, t):
        fireflies(d, t, 44, (16, 60, 416, 144), "#fff0a0", 11, (240, 170, 84))
        butterflies(d, t, ((112, 106), (322, 110)), ("#fff0b0", "#ffb878"), 12)
        birds(d, t, 5, 150, 30, (92, 44, 84))


# ================================================================== 14
class WildHive(Scene):
    """Two ancient oaks above a bend in the river, hollow and humming: slabs of comb glowing in their sides, honey running
    down the bark, bees going out over the wildflowers in the last hour of sun."""
    amb = (.78, .72, .62)
    bloom = .9
    shore = 97
    water = ("#4c8ca0", .34)
    BARK, WAX = "2c1c18 4c3024 6c4830 906440 b88858 e0b47c", "783c0c b0661c e09428 f8c048 ffe888"

    def build(self, p):
        r = self.rng
        ground(p, ridge(141, 82, (7, 9), (26, 2)), "#8c8c84", "#c8b890", 141, lit=.05, haze=("#ffe0a0", .6))
        ground(p, ridge(142, 91, (7, 5), (40, 1)), "#7c8c4c", "#c0b860", 142, lit=.1, tex=(26, 5), haze=("#ffe098", .45))
        mk = round_("3c4c20 5c7028 88983c b8bc50 e8dc74")
        woods(p, r, mk, 96, (22, 32), 12, "#f0cc88", .48)
        p.rect(0, 97, W, 114, WATER)
        x = np.arange(lc.W)
        self.bank = bank = 111 + 4.5 * lc.dsin(x * .016 + 2.2) + 1.4 * lc.dsin(x * .06)
        ground(p, bank, "#4c6424", "#a8b444", 143, "#f0e078", tex=(70, 5))
        for a in range(4, W, 5):  # sedge along the water
            if r.random() < .5:
                b = bank[a] + 2
                for q in range(3):
                    p.line([(a + q, b), (a + q * 2 - 1, b - r.randint(4, 9))], r.choice(("#5c7c30", "#94a848", "#d0c868")))
        self.halls = []
        for x0, base, w, h, seed, side in ((330, 142, 74, 154, 5, -1), (70, 134, 54, 144, 2, 1)):
            im, x1, hall = self.oak(w, h, seed, side)
            p.ell(x0 - w * .9, base - 4, x0 + w * 1.05, base + 5, "#3c4c1c")
            y0 = base - im.height + 8
            p.stamp(im, x0 - x1, y0)
            self.halls.append((x0 - x1 + hall[0], y0 + hall[1], hall[2], hall[3], seed))
        for hx, hy, a, b, seed in self.halls:
            self.combs(p, hx, hy, a, b, seed)
        grass(p, r, 640, 114, 150, ("#446020", "#6c8428", "#a4ac40", "#dcd060"), (2, 7), keep=lambda a, b: b < bank[min(max(a, 0), 431)] + 3 or any(abs(a - x0) < w * .5 and b < y + 1 for x0, y, w in ((330, 142, 74), (70, 134, 54))))
        for _ in range(230):  # the meadow in flower, thick and near
            a, b = r.randint(0, W), r.randint(118, 149)
            if b < bank[min(a, 431)] + 6 or any(abs(a - x0) < w * .55 and b < y + 2 for x0, y, w in ((330, 142, 74), (70, 134, 54))):
                continue
            s, k = r.randint(4, 10), r.randrange(5)
            col, hi = (("#f4b030", "#ffe078"), ("#e078b0", "#ffc0dc"), ("#f4ecd8", "#ffffff"), ("#9c7ce0", "#d4c0ff"), ("#e0543c", "#ff9c78"))[k]
            p.line([(a, b), (a + r.choice((-1, 0, 1)), b - s)], r.choice(("#5c7c2c", "#8c9c3c")))
            if k == 3:  # a spike of lavender blue
                for q in range(4):
                    p.rect(a - (q % 2), b - s - q, a + 1 - (q % 2), b - s - q, col if q < 2 else hi)
            else:
                p.line([(a - 2, b - s), (a + 2, b - s)], col); p.line([(a - 1, b - s - 1), (a + 1, b - s - 1)], hi); p.line([(a - 1, b - s + 1), (a + 1, b - s + 1)], col)
                p.dot(a, b - s, "#7c4c1c" if k in (0, 2) else "#fff0a0")
        self.bushes = [(bush("may", 54, 30, 3, "3c5420 5c7830 8ca040 bcc058 ece488"), 206, 124, .2), (bush("plain", 40, 22, 4, "3c5420 5c7830 8ca040 bcc058 ece488"), 156, 119, .6)]
        basket(p, 256, 145, 28, 13, self.slabs)
        self.smoker(p, 226, 146)
        cl = "b87c70 dc9c7c f8c48c ffe0a8 fff8d8"
        self.sky_ = [(cumulus(141, 92, 17, cl), 120, 10), (cumulus(142, 58, 12, cl), 226, 30), (cumulus(143, 46, 9, cl), 170, 48)]

    def oak(self, w, h, seed, side):
        """A trunk as wide as a hut, open on one side. Returns (sprite, its middle, the hollow: middle x, y, half sizes)."""
        r, bark = random.Random("hive%d" % seed), ramp(self.BARK)
        im, d = _new(w * 3.4, h + 8)
        x, y, lf = im.width // 2, h, ramp("2c4018 4c6424 7c8c34 b0b04c ecdc74")
        for a, b, e, f, q in ((0, .62, -1.25, .92, .30), (0, .70, 1.2, .98, .28), (0, .55, side * 1.05, .66, .20)):  # great boughs
            limb(d, x + a * w, y - b * h, x + e * w, y - f * h, w * q, w * q * .4, bark, r, side * 4)
        for i in range(int(h * .66), h + 1):
            k = (i - h * .66) / (h * .34)
            hw = w * (.40 + .10 * k)
            for j in range(int(x - hw), int(x + hw) + 1):
                u = (j - x + hw) / (2 * hw)
                g = (u - .5) * w
                s = math.sin(g * 2.4 + 1.1 * math.sin(i * .13)) + .6 * math.sin(i * .5 + g * 1.9)
                v = (.95 - u * .95) * 5 + (.9 if s > 1.05 else -1.0 if s < -.7 else 0)  # as bole() lights it
                d.point((j, y - i), fill=bark[max(0, min(5, int(v + .5)))] + (255,))
        bole(d, x, y, w * .8, h * .68, ((-w * .95, 5, w * .16), (w * .95, 4, w * .15), (-w * .55, 7, w * .20), (w * .6, 7, w * .18), (0, 8, w * .2)), bark, r)
        lumps = [(x + a * w, y - b * h, e * w, f * h) for a, b, e, f in ((-1.25, .94, .5, .10), (1.2, .98, .5, .10), (-.6, 1.0, .5, .09), (.5, 1.02, .55, .09), (side * 1.1, .68, .30, .055))]
        leaves(d, lumps, lf, r, (2.0, 3.4), 1.1)
        cx, cy, a, b = x - side * -w * .02, y - h * .41, w * .30, h * .175
        for j in range(int(cy - b - 5), int(cy + b + 6)):  # the hollow: a thick healed lip, then the dark
            for i in range(int(cx - a - 5), int(cx + a + 6)):
                g = lc.datan2(j - cy, i - cx) if hasattr(lc, "datan2") else math.atan2(j - cy, i - cx)
                q = math.sqrt(((i - cx) / a) ** 2 + ((j - cy) / b) ** 2) + .05 * math.sin(3 * g + seed) + .03 * math.sin(7 * g)
                if q < .96:
                    d.point((i, j), fill=c("#28140c") + (255,))
                elif q < 1.24:
                    v = 3.2 - 2.0 * ((i - cx) / a * .7 + (j - cy) / b * .7) * (1 if q > 1.1 else -1) + .5 * math.sin(g * 19)
                    d.point((i, j), fill=bark[max(0, min(5, int(v)))] + (255,))
        return im, x, (cx, cy, a, b)

    def combs(self, p, x, y, a, b, seed):
        """Slabs hanging side by side in the hollow, lit from inside."""
        r, wax = random.Random(seed), [("#%02x%02x%02x" % q) for q in ramp(self.WAX)]
        for q, ln, w in ((-.62, .9, .32), (.64, .85, .32), (-.30, 1.35, .36), (.34, 1.25, .36), (.02, 1.6, .40)):
            top, cx, hw = y - b * .92 * math.sqrt(1 - q * q * .8), x + q * a, w * a * .62
            n = int(ln * b)
            for j in range(n):
                k = j / n
                e = hw * (min(1, .72 + k) if k < .5 else math.sqrt(max(0, 1 - ((k - .5) / .52) ** 2)))
                for i in range(int(cx - e), int(cx + e) + 1):
                    cell = (i + (j // 3 % 2) * 2) % 4 != 0 and j % 3 != 0
                    v = 2.6 - 1.3 * (i - cx) / max(1, hw) - .8 * k + (.8 if cell else -1.2) + (.7 if (i * 7 + j // 3 * 5) % 11 == 0 and cell else 0)
                    p.dot(i, top + j, wax[max(0, min(4, int(v)))], .34 if cell else .16)
        for q in (-.35, .05, .5):  # what runs out over the lip and down the bark
            cx, ln = x + q * a, r.randint(8, 20)
            for j in range(ln):
                p.rect(cx - (j < 4), y + b * .86 + j, cx + 1, y + b * .86 + j, "#f0a024" if j % 5 else "#ffe088", .3)
            p.ell(cx - 1, y + b * .86 + ln - 1, cx + 2, y + b * .86 + ln + 2, "#f8b838", .4); p.dot(cx, y + b * .86 + ln, "#fff4c0", .6)

    def slabs(self, p, x, y):
        wax = [("#%02x%02x%02x" % q) for q in ramp(self.WAX)]
        for a, w, h in ((-9, 10, 8), (3, 12, 10), (-2, 9, 5)):
            for j in range(h):
                for i in range(w - (j < 2) * 2):
                    cell = (i + (j // 2 % 2)) % 3 and j % 2
                    p.dot(x + a + i + (j < 2), y - h + 3 + j, wax[4 if cell and i < w * .4 else 3 if cell else 2 if i < w * .7 else 1], .12)

    def smoker(self, p, x, y):
        """A clay pot of smouldering moss, to keep them drowsy."""
        p.ell(x - 7, y - 1, x + 9, y + 3, "#3c4c1c")
        for j in range(9):
            hw = (3, 4, 5, 6, 6, 6, 6, 5, 4)[j]
            p.line([(x - hw, y - 8 + j), (x + hw, y - 8 + j)], "#a05c3c"); p.line([(x - hw, y - 8 + j), (x - hw + 2, y - 8 + j)], "#dc9468"); p.line([(x + hw - 2, y - 8 + j), (x + hw, y - 8 + j)], "#643424")
        p.line([(x - 4, y - 9), (x + 4, y - 9)], "#e8a478"); p.line([(x - 2, y - 9), (x + 2, y - 9)], "#ff8c3c", .7)

    def sky(self, t):
        rgb = sun(self.grad("#5c80b8", "#98a4b8", "#e8bc88", "#ffd88c", "#ffecb4", bottom=94), 206, 66, 13, "#fffbe0", "#ffdc80", .85, 9)
        return cloudy(rgb, t, self.sky_)

    def dyn(self, p, t):
        for i, (sp, x, y, ph) in enumerate(self.bushes):
            shrub(p, sp, x, y, t, 1.6, ph, "#4c5c1c", ("#fff0a0", 1, -1, .5))
        for hx, hy, a, b, seed in self.halls:  # bees crawling on the comb
            r = random.Random(seed + 9)
            for _ in range(int(a * .9)):
                q, w = r.random(), r.uniform(-.75, .75)
                x, y = hx + a * w + 2 * sin(t + q), hy - b * .5 + b * r.random() * .9 + 1.5 * sin(t * 2 + q)
                p.dot(x, y, "#3c2010"); p.dot(x + 1, y, "#ffd850", .4); p.dot(x + 2, y, "#3c2010")

    def lights(self, t):
        out = [(206, 66, 250, 130, (1.0, .84, .52), .62, .03)]
        for i, (x, y, a, b, _) in enumerate(self.halls):
            g = 1 + .12 * sin(t * 2 + i * .4)
            out += [(x, y, a * 2.6, b * 2.2, (1.0, .68, .22), .85 * g, .16), (x, y + b * 2.2, a * 2.4, b * 1.0, (1.0, .72, .3), .45 * g, .03)]
        return out

    def ripple(self, rgb, t):
        g = np.clip(1 - np.abs(XX - 206 - 5 * lc.dsin(YY * .9 + TAU * t)) / (8 + np.clip(YY - 97, 0, 99) * 1.3), 0, 1) * (lc.dsin(YY * 2.2 - TAU * t * 2) > -.2)
        return rgb + arr("#ffe89c") * (g * .6)[..., None]

    def air(self, rgb, L, t):
        rgb = smoke(rgb, t, 226, 136, "#e8dcc8", 40, 16, .5, 7, 1.6, 7)
        rgb = mist(rgb, L, t, 141, "#ffe0a0", 100, 6, .28, 30)
        return gust(rays(rgb, 206, 66, "#ffd47c", .24, t, .8, 24, 260), t, 114, "#ffe08c", .14)

    def post(self, d, t):
        r = random.Random(4)
        for i in range(74):  # bees: some round a hollow, some out over the flowers and home again
            hx, hy, a, b, _ = self.halls[i % 2]
            q, k, w = r.random(), r.uniform(.5, 1.3), r.choice((1, 2, -1, -2))
            if i % 3:
                x, y = hx + a * 1.9 * k * sin(t * w + q), hy + b * 1.3 * k * sin(t * w * 2 + q * 3)
            else:
                e = .5 - .5 * sin(t + q + .25)
                fx, fy = r.randint(130, 290), r.randint(112, 136)
                x, y = hx + (fx - hx) * e, hy + (fy - hy) * e - 26 * e * (1 - e) * 4 * r.random()
            x, y = x + 2.5 * sin(t * 6 + q), y + 1.8 * sin(t * 8 + q * 2)
            big = i % 4 == 0
            d.point((x, y), fill=(255, 212, 66)); d.point((x + 1, y), fill=(48, 28, 18))
            if big:
                d.point((x + 2, y), fill=(255, 196, 50)); d.point((x + 3, y), fill=(48, 28, 18))
            if (int(t * 48) + i) % 2:
                d.point((x + big, y - 1), fill=(255, 255, 255)); d.point((x + 1 + big, y - 2), fill=(232, 240, 250))
        fireflies(d, t, 30, (16, 60, 416, 144), "#fff0a0", 14, (236, 180, 96))
        butterflies(d, t, ((176, 118), (270, 122), (132, 128)), ("#ffffff", "#ffc060", "#c8b0ff"), 7)
        birds(d, t, 4, 150, 30, (112, 78, 84))
