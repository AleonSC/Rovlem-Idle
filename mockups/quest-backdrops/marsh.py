"""The Lantern in the Reeds' two places: deep in the Hollow Reeds, and inside the drowned lighthouse (../../Tools/ArtGen kits)."""

from art.living_areas_kit import Area
from art.living_thieving_kit import *  # noqa: F401,F403
from art.living_areas_kit import GREEN  # noqa: F401
from hen import sprite  # noqa: F401

LIME = (.62, 1.0, .46)
REED = ("#1c3428", "#34543a", "#54784a", "#84a45c", "#bcd080")


def marshlight(p, x, y, s=1.0, b=1.0):
    """A little hand lantern with a green light in it, carried by nobody."""
    w, h = 3.2 * s, 7 * s
    p.poly([(x - w * .4, y - h - 2 * s), (x + w * .4, y - h - 2 * s), (x + w + 1, y - h), (x - w - 1, y - h)], "#28342c")
    p.line([(x - w * .6, y - h - 2 * s), (x, y - h - 5 * s), (x + w * .6, y - h - 2 * s)], "#5c6c54")
    p.rect(x - w, y - h + 1, x + w, y, "#5cc04c", .9 * b); p.rect(x - w + 1, y - h + 2, x + w - 1, y - 1, "#b0f878", b); p.rect(x - w * .3, y - h * .75, x + w * .3, y - 1, "#f8ffd8", b)
    p.line([(x - w, y - h + 1), (x - w, y)], "#28342c"); p.line([(x + w, y - h + 1), (x + w, y)], "#28342c")
    p.rect(x - w - 1, y + 1, x + w + 1, y + 1, "#5c6c54")


# ================================================================== Wade the Hollow Reeds
class Reeds(Area):
    """Waist deep where the reeds grow tallest. A black channel winds off between them, green lanterns bob along it with no one
    holding them, and at the end of it the drowned lighthouse shows its lamp. Tobin's own lantern lies cold in the near water."""
    body, moon = "moon", (318, 24, 8)
    skyc, far = ("#0c1430", "#182c50", "#2c5068", "#5c8474", "#a4b488"), 96
    cloud, stars_n, ray, low = ("#243c54", "#8cac9c", .50, .62), 70, .08, ("#a0c4a0", .16)
    facec, halo, beam_ = "#f4f4d0", ("#7ca890", "#c8dcb0"), "#a0c8a0"
    fall, fallk = (.80, 1.0, .84), .32
    amb, rim, rimk = (.56, .70, .72), "#b8dcb0", .30
    shore, water = 97, ("#102c38", .30)
    LAMPS = ((226, 104, .62, .0), (258, 100, .48, .3), (196, 113, .9, .55), (246, 122, 1.25, .8), (170, 101, .5, .2), (286, 109, .75, .65))

    def paint(self, p):
        r = random.Random(6)
        ground(p, ridge(3, 90, (8, 4), (40, 2)), "#2c5460", "#4c7c78", 3, lit=.06, haze=("#8cb49c", .5), sun=1)
        self.tower(p, 224, 95)
        # reeds, rank after rank, closing in
        for y, col, n, h0, h1, gap in ((97, "#40706c", 260, 10, 20, 26), (99, "#2c5850", 260, 16, 30, 40)):
            for _ in range(n):
                x = r.uniform(-4, W + 4)
                if abs(x - 226) < gap + r.uniform(-8, 8):
                    continue
                h = r.uniform(h0, h1) * (.8 + .4 * min(1, abs(x - 226) / 160))
                l = r.uniform(-2, 2)
                p.line([(x, y + 1), (x + l, y - h)], col, 0, .15)
                if r.random() < .22:
                    p.rect(x + l - 1, y - h - 3, x + l, y - h + 1, mixc(col, "#2c2420", .6), 0, .15)
        X, Y = V.X, V.Y
        p.paste(Y > 97 + 1.2 * dsin(X * .06), full(WATER), 0, 1)
        self.banks = []
        for x, y, w, h in ((70, 109, 150, 7), (372, 108, 150, 7), (22, 124, 110, 9), (420, 122, 100, 9)):  # mud the reeds stand on
            m = ((X - x) / (w / 2)) ** 2 + (np.minimum(0, Y - y) / h) ** 2 < 1
            p.paste(m & (Y <= y + 1), shaded(ramp("10201c 1c3428 34543a 54784a"), .8 + 2.0 * fbm(9, X, Y, 80, 4, 2)), 0, 1); p.line([(x - w / 2 + 2, y + 1), (x + w / 2 - 2, y + 1)], "#081414")
        for x, y, w in ((150, 118, 8), (164, 122, 6), (300, 120, 9), (283, 125, 6), (196, 134, 9), (318, 132, 8), (268, 138, 9)):
            p.ell(x - w, y - 2, x + w, y + 2, "#1c4430"); p.ell(x - w + 1, y - 2, x + w - 1, y + 1, "#3c7444"); p.poly([(x, y), (x + w, y - 1), (x + w, y + 1)], WATER); p.line([(x - w + 2, y - 2), (x + w - 4, y - 2)], "#84b468")
        for x, y in ((164, 120), (318, 130)):
            p.poly([(x - 4, y), (x - 2, y - 4), (x, y - 1), (x + 2, y - 4), (x + 4, y), (x, y + 1)], "#d8c0e8"); p.poly([(x - 2, y), (x, y - 5), (x + 2, y)], "#fff4fc"); p.dot(x, y - 1, "#ffe070")
        self.tobin(p, 222, 137)
        # what stirs: (x, foot, height, phase, kind, depth)
        self.stand = []
        for n, cx, sp, y0, y1, h0, h1, k in ((66, 66, 42, 106, 112, 34, 60, 1), (66, 376, 40, 106, 112, 34, 60, 1), (15, 142, 9, 110, 113, 26, 40, 1), (15, 305, 8, 109, 112, 26, 40, 1),
                                             (46, 30, 26, 120, 130, 62, 92, 2), (46, 408, 24, 120, 130, 62, 92, 2), (34, 6, 20, 146, 154, 96, 138, 3), (34, 428, 18, 146, 154, 96, 138, 3), (9, 100, 9, 146, 154, 58, 84, 3), (9, 345, 9, 146, 154, 58, 84, 3)):
            for _ in range(n):
                x = r.gauss(cx, sp)
                self.stand.append((x, r.uniform(y0, y1), r.uniform(h0, h1), r.random(), r.random(), k))
        self.stand.sort(key=lambda q: q[1])

    def tower(self, p, x, g):
        """The lighthouse, far off, leaning, with a green lamp."""
        for j in range(34):
            hw = 2.6 + 2.2 * j / 33
            a = x + (33 - j) * .07
            p.line([(a - hw, g - 34 + j), (a + hw, g - 34 + j)], "#3c5c68" if not 12 < j < 18 else "#5c4c5c", 0, .05); p.line([(a + hw * .3, g - 34 + j), (a + hw, g - 34 + j)], "#6c948c" if not 12 < j < 18 else "#8c6c70", 0, .05)
        a = x + 2.5
        p.rect(a - 4, g - 36, a + 4, g - 35, "#284450", 0, .05); p.rect(a - 2, g - 41, a + 2, g - 37, "#c8ff90", 1); p.poly([(a - 4, g - 41), (a, g - 46), (a + 4, g - 41)], "#284450", 0, .05)
        self.beacon = (a, g - 39)
        self.light(a, g - 39, 60, 40, LIME, .4, .16)
        for i, (b, h) in enumerate(((x - 14, 5), (x - 9, 3), (x + 13, 4))):  # rocks and a broken mast
            p.poly([(b - 5, g + 2), (b - 1, g - h), (b + 5, g + 2)], "#3c5c68", 0, .05)

    def tobin(self, p, x, y):
        """Tobin's lantern: brass, dark, on its side in the shallows, glyphs still faintly warm."""
        p.ell(x - 17, y - 2, x + 17, y + 5, "#0c2028")
        br = ramp("241c1c 40342c 645038 8c7450 bca878")
        c0, s0 = math.cos(-.42), math.sin(-.42)
        for v in range(-15, 13):
            for u in range(-9, 10):
                k = abs(u)
                if v < -13: ok, col = k <= 2, pick(br, 2.6 - u * .3)
                elif v < -7: ok, col = k <= 2 + (v + 13) * 1.3, pick(br, 2.8 - u * .25 - (v == -8) * 1.4)
                elif v < 7: ok, col = k <= 7, (pick(br, 2.8 - u * .2) if k == 7 or v in (-7, 6) or u == 0 else "#14303c" if u > -4 else "#40707c")
                else: ok, col = k <= 8 - (v > 9), pick(br, 2.6 - u * .22 - (v > 9) * 1.2)
                if ok:
                    a, b = x + u * c0 - v * s0, y - 6 + u * s0 + v * c0
                    if b < y + 3:
                        p.dot(a, b, col); p.dot(a + .5, b, col)
        for u, v in ((-4, -4), (-3, -4), (-4, -3), (-3, -2), (-4, 0), (-4, 1), (-3, 1), (-5, 3), (-4, 4), (3, -5), (4, -4), (3, -3), (4, -1), (3, 0), (4, 0), (5, 1), (3, 3), (4, 3)):  # glyphs on the glass
            p.dot(x + u * c0 - v * s0, y - 6 + u * s0 + v * c0, "#7ce8dc", .9)
        q = [(x + u * c0 - v * s0, y - 6 + u * s0 + v * c0) for u, v in ((-5, -10), (-6, -16), (-3, -20), (3, -20), (6, -16), (5, -10))]
        p.line(q, br[3])
        self.light(x, y - 6, 34, 20, (.5, 1.0, .94), .5, .08, .3)

    def lamps_(self, t):
        for x, y, s, ph in self.LAMPS:
            yield x + 7 * s * sin(t + ph), y - 7 * s + 3.4 * s * sin(t * 2 + ph), s, .82 + .18 * sin(t * 3 + ph)

    def move(self, p, t):
        for x, y, s, b in sorted(self.lamps_(t), key=lambda q: q[2]):
            marshlight(p, x, y, s, b)
        for x, y, h, ph, kind, k in self.stand:
            s = h * .055 * (sin(t - x / W * 1.6 + ph * .2) + .4 * sin(t * 2 + ph)) + (ph - .5) * h * .10
            i = int(ph * 2.99)
            col = (REED[1 + i], REED[(1, 2, 2)[i]], REED[(0, 1, 1)[i]])[k - 1]
            lit = (1, .8, .55)[k - 1]
            p.line([(x, y), (x + s * .25, y - h * .5), (x + s, y - h)], col, 0, lit, 2 if k == 3 else 1)
            if k > 1:
                p.line([(x - 1, y), (x - 1 + s * .25, y - h * .5), (x - 1 + s, y - h)], REED[2 + i] if k == 2 else REED[1 + i], 0, lit)
            if kind < .36:
                w = (.01, .5, 1)[k - 1]
                p.rect(x + s - w, y - h - 5 - 2 * k, x + s + w, y - h + 1, "#5c3828", 0, lit); p.line([(x + s - w, y - h - 4 - 2 * k), (x + s - w, y - h)], "#a87450", 0, lit); p.line([(x + s, y - h - 9 - 2 * k), (x + s, y - h - 6 - 2 * k)], REED[3], 0, lit)
            for z, a in ((-1, .5), (1, .72), (-1, .86)):
                b = h * a
                e = 3 + h * .11
                p.line([(x + s * .1, y - b * .35), (x + z * e * .5 + s * .4, y - b * .9), (x + z * e + s * .8, y - b * .96 + 2)], col, 0, lit)

    def glow(self, t):
        out = []
        for x, y, s, b in self.lamps_(t):
            out += [(x, y, 84 * s + 14, 56 * s + 8, LIME, .95 * b, .09), (x, y - 3, 18 * s + 5, 16 * s + 5, LIME, .5 * b, .26)]
        return out

    def ripple(self, rgb, t):
        for x, y, s, b in self.lamps_(t):
            w = 3 + 4 * s + np.clip(V.Y - y, 0, 60) * .10
            k = np.clip(1 - np.abs(V.X - x - 2 * dsin(V.Y * .9 + TAU * t * 2)) / w, 0, 1) * np.clip(1 - (V.Y - y - 4) / (20 + 34 * s), 0, 1) * (V.Y > y + 3) * (.35 + .65 * (dsin(V.Y * 1.7 - TAU * t * 2 + x) > -.1)) * b
            rgb = rgb + arr("#78d850") * (k * .62)[..., None]
        for i, (x, y, a) in enumerate(((222, 140, 46), (180, 126, 18), (292, 130, 20))):  # rings, from the lantern and from something else
            for j in range(2):
                q = (t + j * .5 + i * .3) % 1
                d = np.sqrt((V.X - x) ** 2 + ((V.Y - y) * 3.4) ** 2)
                rgb = rgb + (np.abs(d - 8 - q * a) < 1.1)[..., None] * 62.0 * (1 - q)
        return rgb

    def breath(self, rgb, L, t):
        rgb = mist(rgb, L, t, 103, "#a8ccb0", 96, 7, .52, 36)
        return mist(rgb, L, t, 104, "#a8ccac", 116, 7, .22, -46)

    def spark(self, d, t):
        self.flies(d, t, 26, 30, 400, 60, 130, 5, (206, 255, 140))
        for i in range(3):  # a dragonfly pair, a moth
            x, y = 130 + i * 90 + 14 * sin(t + i * .3), 84 + 6 * sin(t * 2 + i * .4)
            d.point((x, y), fill=(200, 240, 220)); d.point((x + 1, y), fill=(120, 180, 170)); d.point((x + (1 if t * 24 % 1 < .5 else 0), y - 1), fill=(230, 255, 240))


# ================================================================== Slip past the Lightkeepers
class Lighthouse(Area):
    """Inside the drowned lighthouse: a stair climbing the round wall out of black water, and the Lightkeepers walking it, robes
    dripping, a lamp where each head should be. Between their lights it is dark enough to climb."""
    body, moon = "moon", (113, 37, 7)
    skyc, far = ("#0c1838", "#1c3c60", "#3c7084", "#84ac9c", "#b8c8a4"), 92
    cloud, stars_n, ray, low = ("#2c4860", "#9cbcb4", .52, .6), 60, 0, None
    fall, fallk = (.62, .84, 1.0), .16
    amb, rim, rimk, bloom = (.40, .50, .58), "#88b4b0", 0, .8
    shore, water = 121, ("#0c2830", .22)
    ST = ramp("14202c 26363f 3e5257 60787a 94aca4")
    WINS = ((111, 60, 13, 40), (330, 34, 10, 30))
    KEEP = ((148, .10, 1, .0), (258, .12, -1, .42), (350, .07, 1, .75))   # x, how far each walks, which way first, phase

    def edge(self, p): pass

    def near(self, rgb, t):
        """The sea outside, with the moon's road on it."""
        sea = V.Y > 55
        k = np.clip(1 - np.abs(V.X - 113) / (3 + np.maximum(0, V.Y - 55) * .5), 0, 1) * (dsin(V.Y * 2.2 - TAU * t * 2 + V.X * .5) > -.2)
        return np.where(sea[..., None], arr("#1c4c5c") + arr("#a8d8d0") * (k * .7)[..., None] + 14.0 * (dsin(V.X * .4 + V.Y * 1.9 + TAU * t) > .8)[..., None], rgb)

    def tread(self, x):
        """The stair's height at x: one long flight up the wall, a landing in the middle."""
        n = np.clip((x - 66) / 9.0, 0, 99)
        k = math.floor(n)
        k = k if k < 15 else 15 if k < 21 else k - 6
        return 121 - 2.45 * k

    def paint(self, p):
        X, Y = V.X, V.Y
        # the round wall: courses that bow, dark at the ends
        u = (X - 216) / 236
        bow = 9 * u * u
        s = 216 + 236 * u * (1 + .16 * u * u)
        rgb, _ = brickwork(np.floor(s) + 440, np.floor(Y + bow) + 60, 31, self.ST, 15, 7)
        k = (1.08 - .62 * u * u) * (.80 + .4 * fbm(8, X, Y, 60, 40, 3)) * (1 - .30 * np.clip((Y - 92) / 40, 0, 1))
        green = np.clip((Y - 78 - 14 * fbm(12, X, Y * 0, 30, 9, 2)) / 40, 0, 1)[..., None] * .55  # tide mark: weed and slime
        rgb = rgb * k[..., None]
        rgb = rgb * (1 - green) + rgb * arr("#5c9068") / 118 * green
        op = np.zeros_like(X, bool)
        for x, y, w, h in self.WINS:
            op |= (np.abs(X - x) < w) & (Y > y - h + w * (1 - np.sqrt(np.clip(1 - ((X - x) / w) ** 2, 0, 1)))) & (Y < y + 10)
        self.open = op
        p.paste(~op, rgb, 0, 1)
        for x, y, w, h in self.WINS:
            self.window_(p, x, y, w, h)
        for x in (28, 404):  # ribs
            for j in range(0, 124):
                for e in range(-5, 6):
                    p.dot(x + e, j, pick(self.ST, 2.8 - abs(e - (1 if x < 216 else -1)) * .45 - (j % 9 == 8) * 1.3), 0, .8)
        self.stair(p)
        p.paste(Y > 121 + .8 * dsin(X * .07), full(WATER), 0, 1)
        self.things(p)

    def window_(self, p, x, y, w, h):
        n = 60
        for i in range(n + 1):  # its stones
            a = math.pi * i / n
            for z in range(4):
                p.dot(x - (w + z) * math.cos(a), y - h + w - (w + z) * math.sin(a), pick(self.ST, 3.6 - z * .5 - (i % 8 == 0) * 2))
        for j in range(int(y - h + w), y + 11):
            for z in range(4):
                for q in (-1, 1):
                    p.dot(x + q * (w + z), j, pick(self.ST, 3.4 - z * .5 - ((j // 1) % 7 == 0) * 2 - (q > 0) * .6))
        p.rect(x - w - 5, y + 10, x + w + 5, y + 13, self.ST[3]); p.line([(x - w - 5, y + 10), (x + w + 5, y + 10)], self.ST[4]); p.line([(x - w - 5, y + 14), (x + w + 5, y + 14)], self.ST[0])
        for q in (-w // 3, w // 3):  # iron, rusted through in places
            p.line([(x + q, y - h + 3), (x + q, y + (9 if q > 0 else -6))], "#1c2428")
        p.line([(x - w + 1, y - h // 2), (x + w - 1, y - h // 2)], "#1c2428")
        for i in range(7):  # weed hanging off the sill
            a = x - w - 3 + i * (2 * w + 6) / 6
            p.line([(a, y + 14), (a + (i % 3 - 1), y + 18 + (i * 5) % 9)], ("#2c5c44", "#4c8454")[i % 2])

    def stair(self, p):
        X, Y = V.X, V.Y
        xs = range(66, 432)
        for x in xs:
            y = int(self.tread(x))
            n = (x - 66) % 9
            land = 66 + 15 * 9 <= x < 66 + 21 * 9
            deep = 9
            for j in range(0, deep):  # the steps' faces
                v = 4.2 if j == 0 else 3.2 if j == 1 else 2.2 - (j > 6) * 1.0
                if n == 0 and not land:
                    v -= 1.2
                p.dot(x, y + j, pick(self.ST, v))
            for j in range(deep, 5 + deep):
                p.dot(x, y + j, sh(self.ST[0], .8), 0, .6)
        # corbels under it, and arches where it is high
        for a in range(150, 432, 36):
            y = int(self.tread(a)) + 9
            for j in range(9):
                p.rect(a - 5 + j * .6, y + j, a + 5 - j * .6, y + j, pick(self.ST, 3.0 - j * .28))
            p.line([(a - 5, y), (a - 2, y + 8)], self.ST[4])
        r = random.Random(5)
        for x in range(70, 432, 27):  # a rope rail on iron pins
            y = self.tread(x)
            p.line([(x, y - 13), (x, y)], "#2c3438"); p.dot(x, y - 14, "#84949c")
            if 70 < x < 420 and x not in (205, 340):
                y1 = self.tread(x + 27)
                p.line([(x + 27 * q / 8, (y - 12) * (1 - q / 8) + (y1 - 12) * q / 8 + 3.4 * math.sin(math.pi * q / 8)) for q in range(9)], "#a08c64")
        for _ in range(46):  # wet weed and barnacles on the low steps
            x = r.randint(66, 200)
            y = self.tread(x)
            p.line([(x, y), (x + r.choice((-1, 0, 1)), y + r.randint(2, 6))], r.choice(("#2c5c44", "#4c8454", "#1c4434")))
        for _ in range(60):
            x, y = r.randint(8, 424), r.randint(96, 118)
            p.dot(x, y, "#c8d0b8"); p.dot(x + 1, y + 1, "#5c6c64")

    def things(self, p):
        """What the water brought in."""
        p.poly([(268, 122), (276, 114), (330, 112), (344, 118), (338, 124), (276, 126)], BARK[1]); p.poly([(272, 119), (280, 114), (328, 112), (338, 116), (326, 118), (284, 120)], BARK[3]); p.line([(276, 114), (330, 112), (344, 118)], BARK[4])  # a rowing boat, keel up
        for i in range(5):
            p.line([(284 + i * 11, 114 + (i % 2)), (281 + i * 12, 121)], BARK[1])
        self.barrel(p, 372, 126); self.crate(p, 228, 126, 11, 1)
        for x, s in ((250, 1), (392, -1)):
            p.ell(x - 4, 123, x + 4, 125, "#2c5c44")
        p.line([(216, 0), (216, 30)], "#5c6c70"); p.line([(217, 0), (217, 30)], "#2c3438")  # the bell on its chain
        for j in range(15):
            hw = 3 + 6 * (j / 14) ** 1.6 + (j > 12) * 1.5
            for e in range(-int(hw), int(hw) + 1):
                p.dot(216 + e, 30 + j, pick(ramp("20403c 3c6c5c 6c9c7c b0d09c f0f8c8"), 2.8 - 1.8 * e / hw - (j == 10) * 1))
        p.ell(214, 45, 218, 48, "#3c6c5c")
        for x, y in ((66, 40), (378, 74), (172, 28), (268, 34)):  # iron sconces, long out
            p.rect(x - 3, y, x + 3, y + 1, "#2c3438"); p.line([(x, y + 1), (x, y + 7)], "#4c585c"); p.rect(x - 1, y - 4, x + 1, y - 1, "#b0b8a4")

    def keepers(self, t):
        for x, a, d, ph in self.KEEP:
            xx = x + 30 * d * sin(t + ph)
            face = 1 if d * math.cos(TAU * (t + ph)) > 0 else -1
            yield xx, self.tread(xx), face, ph

    def move(self, p, t):
        for x, y, f, ph in self.keepers(t):
            bob = 1 if sin(t * 8 + ph) > .5 else 0
            top = y - 29 - bob
            for j in range(30):  # the robe: narrow shoulders, a cape over them, the hem dragging wet behind
                q = j / 29
                hw = 2.6 + 3.4 * min(1, j / 5) + (.9 if 5 < j < 12 else 0) + 2.8 * max(0, q - .45) ** 1.2 * 1.6
                s = -f * 3.6 * q * q + .8 * sin(t * 4 + q)
                for e in range(-int(hw), int(hw) + 1):
                    if j > 26 and (e + j) % 3 == 0:
                        continue
                    u = e / hw * f  # 1: the side it walks towards
                    v = .9 + .7 * u + .8 * (math.sin(e * 1.3 + j * .10) > .55) - (j == 12) * 1.2
                    edge = u > .84 or j < 2 or (j == 11 and abs(u) < .9)
                    p.dot(x + e + s, top + j, "#a4e890" if edge and j < 24 else pick(ramp("080c14 101a26 1e303c 34505a"), v), .30 if edge and j < 24 else 0, .45)
            hx, hy = x + f * 12, top + 9 + sin(t * 2 + ph)  # one long arm held out, feeling the dark
            p.line([(x + f * 5, top + 7), (hx, hy)], "#101a26", 0, .45, 3); p.line([(x + f * 5, top + 6), (hx, hy - 1)], "#a4e890", .3, .45)
            for z in (-1, 0, 1):
                p.line([(hx, hy), (hx + f * 3, hy + z * 1.5 + 1)], "#b8d8b0", .2)
            marshlight(p, x + f * .6, top - 1, 1.35, .9 + .1 * sin(t * 3 + ph))
        for i, (x, a) in enumerate(((130, .1), (302, .6))):  # what is left of the crew's supper
            q = (t + a) % 1
            fx = x + 40 * q
            if .1 < q < .9:
                p.poly([(fx, 134), (fx + 7, 132), (fx + 9, 134), (fx + 7, 136)], "#1c4c50"); p.poly([(fx, 134), (fx - 3, 132), (fx - 3, 136)], "#1c4c50")

    def glow(self, t):
        out = []
        for x, y, f, ph in self.keepers(t):
            out += [(x, y - 32, 62, 50, LIME, 1.25, .10), (x + f * 34, y - 18, 56, 30, LIME, .85, .05), (x, y - 32, 18, 17, LIME, .6, .30)]
        return out

    def ripple(self, rgb, t):
        for x, y, f, ph in self.keepers(t):
            k = np.clip(1 - np.abs(V.X - x - 2 * dsin(V.Y * .9 + TAU * t * 2)) / (7 + (V.Y - 121) * .16), 0, 1) * np.clip(1 - (V.Y - 121) / 34, 0, 1) * (.35 + .65 * (dsin(V.Y * 1.7 - TAU * t * 2 + x) > -.1))
            rgb = rgb + arr("#78d850") * (k * .5)[..., None]
        for i, (x, y) in enumerate(((96, 130), (184, 136), (356, 138), (250, 142))):  # drips
            q = (t * 2 + i * .29) % 1
            d = np.sqrt((V.X - x) ** 2 + ((V.Y - y) * 3.2) ** 2)
            rgb = rgb + (np.abs(d - q * 17) < 1.0)[..., None] * 66.0 * (1 - q)
        return rgb

    def breath(self, rgb, L, t):
        for x, y, w, h in self.WINS:  # moonlight slanting in
            q = np.abs(V.X - (x + (V.Y - y + h / 2) * .62)) / (w * (1 + np.clip(V.Y - y, 0, 99) / 130))
            k = np.clip(1.15 - q, 0, 1) * smooth(y - h, y - h + 14, V.Y) * np.clip(1 - (V.Y - y) / 88, 0, 1) * (.8 + .2 * dsin(V.X * .4 + TAU * t))
            rgb = rgb + arr("#7cb0c8") * (k * .26)[..., None]
        for x, y, f, ph in self.keepers(t):  # each lamp's beam, down the stair ahead of it
            dx, dy = (V.X - x) * f, V.Y - (y - 32)
            k = np.clip(1 - np.abs(dy - dx * .30) / (3 + np.clip(dx, 0, 99) * .34), 0, 1) * np.clip(1 - dx / 86, 0, 1) * (dx > 2)
            rgb = rgb + arr("#8ce860") * (k * .30)[..., None]
        return mist(rgb, L, t, 103, "#9cc4ac", 119, 6, .34, 36)

    def spark(self, d, t):
        r = random.Random(3)
        for i in range(9):  # drips falling
            x, q = r.uniform(30, 400), (t * 2 + r.random()) % 1
            y = 4 + q * q * 116
            d.line((x, y, x, y + 2), fill=(150, 200, 200))
        for i in range(24):  # motes in the lamplight
            q = (t + r.random()) % 1
            d.point((r.uniform(20, 412) + 5 * sin(q + i * .2), 112 - q * 80), fill=(176, 230, 140) if q < .5 else (90, 130, 100))
