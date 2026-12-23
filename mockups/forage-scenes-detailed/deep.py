"""Foraging's deeper plants: the mushroom ring, the sea cliff, the glowcap hollow, the herb marsh, the silverbark thicket and
the starbloom glade. Each is the place it is today (Tools/ArtGen/art/forage_scenes.py), redrawn on the trees' kit."""

from plants import *  # noqa: F401,F403
from plants import _new


def trunk(p, x, w, base, seed, bark, moss, lit=1.0, top=0):
    """An old trunk going up out of sight: furrowed bark lit from the left, moss up its sides, a flared foot."""
    r, bk, n = random.Random(seed), ramp(bark), len(bark.split())
    for y in range(top, base + 1):
        k = max(0, (y - base + 30) / 30)
        flare = w * .62 * k * k
        lean = 2.2 * math.sin(y * .03 + seed)
        a, b = x - w / 2 - flare + lean, x + w / 2 + flare + lean
        for e in range(int(a), int(b) + 1):
            if not 0 <= e < W:
                continue
            u = (e - a) / (b - a)
            g = math.sin(u * w * .75 + 1.5 * math.sin(y * .05 + seed) + .5 * math.sin(y * .15 + u * 9)) + .5 * math.sin(u * w * 1.9 + y * .08)
            if k > .8 and math.sin(u * 17 + seed) < (k - .8) * 8 - 1.1:
                continue
            p.dot(e, y, bk[max(0, min(n - 1, int((n - 1) * (.92 - .95 * u) + g * .75 + .5)))], 0, lit)
        for e, s in ((a, 1), (b, -1)):
            m = 2 + 2 * math.sin(y * .21 + seed) + max(0, (y - base + 42) / 6) + (3 if math.sin(y * .047 + seed * 2 + s) > .55 else 0)
            for q in range(int(m)):
                if r.random() < .8 and 0 <= int(e + s * q) < W:
                    p.dot(e + s * q, y, r.choice(moss[:3] if s > 0 else moss[2:]), 0, lit)


def litter(p, r, n, y0, y1, cols):
    for _ in range(n):
        x, y = r.randint(0, W), r.randint(y0, y1)
        p.line([(x, y), (x + r.randint(0, 2), y - (r.random() < .3))], r.choice(cols))


def mushroom(p, x, y, h, cap, stem=("#c0ac8c", "#f4e8cc"), em=0.0, spots=None, w=None):
    """A mushroom h px tall: a domed cap with a lit crown, gills under it, a stem with a skirt."""
    dk, md, hi = cap
    w = w or h * .72
    s = max(.6, h * .11)
    p.rect(x - s, y - h * .7, x + s, y, stem[0], em * .6); p.rect(x - s, y - h * .7, x - s + max(0, s * .7), y, stem[1], em * .6)
    top, foot = y - h, y - h * .52
    if h > 7:
        p.line([(x - s - 1, y - h * .36), (x + s + 1, y - h * .36)], stem[1], em * .6)
        p.poly([(x - w * .8, foot), (x + w * .8, foot), (x + s, foot + h * .12), (x - s, foot + h * .12)], mixc(stem[0], dk, .3), em * .8)
    p.ell(x - w, top, x + w, foot + (foot - top) * .55, dk, em)
    p.ell(x - w, top, x + w - 1, foot + (foot - top) * .2, md, em)
    p.ell(x - w * .7, top, x + w * .25, top + (foot - top) * .62, hi, em)
    if spots and h > 5:
        for a, b in ((-.45, .45), (.1, .22), (.55, .5), (-.05, .7)):
            p.rect(x + a * w, int(top + b * (foot - top)), x + a * w + (h > 9), int(top + b * (foot - top)), spots, em)


# ================================================================== 6
class MushroomRing(Scene):
    """Deep in the old woods: mossy trunks, one shaft of light on a fairy ring of pale caps, small lights dancing round it."""
    amb = (.54, .62, .50)
    bloom = .5
    MOSS = ("#8cb848", "#6c9c3c", "#4c7c34", "#345c2c", "#28482a")

    def build(self, p):
        r = self.rng
        p.rect(0, 0, W, H, "#2c4c30", 0, .1)
        for col, n, w, base in (("#7ca068", 17, (6, 11), 101), ("#54784c", 10, (11, 18), 107)):  # trunks lost in green air
            for i in range(n):
                x, ww = (i + r.random() * .7) * W / n, r.randint(*w)
                a, b = mixc(col, "#182c1c", .30), c(col)
                p.poly([(x - ww / 2, 0), (x + ww / 2, 0), (x + ww / 2 + 1, base - 8), (x + ww * .9, base + 3), (x - ww * .9, base + 3), (x - ww / 2 - 1, base - 8)], a, 0, .15)
                p.rect(x - ww / 2, 0, x - ww / 2 + ww * .3, base - 5, b, 0, .15)
                for _ in range(3):
                    yy, s = r.randint(8, 74), r.choice((-1, 1))
                    p.line([(x, yy + 5), (x + s * r.randint(9, 17), yy)], a, 0, .15); p.line([(x + s * 9, yy + 2), (x + s * 14, yy - 5)], a, 0, .15)
            p.rect(0, base, W, H, mixc(col, "#182c1c", .25), 0, .2)
            underwood(p, r, base + 1, col, .55, (6, 13), .2, leaf="1c3c24 2c5430 44743c 6c9c4c a0c868")
        ground(p, ridge(65, 109, (12, 3), (50, 1)), "#24401f", "#64883c", 65, "#86a84c", tex=(70, 5))
        for x, y, rx in ((216, 135, 86), (60, 139, 40), (378, 138, 46)):  # moss cushions
            for _ in range(rx * 5):
                a, b = r.gauss(0, .42), r.gauss(0, .4)
                p.dot(x + a * rx, y + b * 9, r.choice(("#6c9c3c", "#8cb848", "#4c7c34")))
        for x, w, b, s in ((120, 25, 120, 3), (326, 29, 121, 4), (31, 40, 131, 1), (418, 44, 132, 2)):
            p.ell(x - w * 1.2, b - 4, x + w * 1.3, b + 5, "#1c301c")
            trunk(p, x, w, b, s, "1c1410 38281c 5c4229 84643c b08c54", self.MOSS)
        litter(p, r, 330, 112, 149, ("#a87434", "#c89048", "#7c5428", "#5c4024", "#d8a850"))
        grass(p, r, 260, 112, 149, ("#2c5024", "#4c7c30", "#74a43c", "#a4c858"), (2, 5), keep=lambda x, y: ((x - 216) / 74) ** 2 + ((y - 131) / 13) ** 2 < 1)
        for x, y, s in ((76, 131, 16), (98, 139, 13), (150, 124, 9), (286, 125, 10), (352, 133, 15), (374, 140, 14), (8, 140, 14), (300, 140, 11)):
            fern(p, x, y, s, "#34682c", "#98c850")
        for x, y, h in ((56, 133, 9), (62, 136, 6), (50, 137, 5), (390, 134, 9), (384, 137, 6), (141, 124, 6), (146, 125, 4), (304, 124, 6)):  # toadstools by the roots
            mushroom(p, x, y, h, ("#8c1c1c", "#d83c28", "#ff7850"), spots="#fff4e4")
        for x, y, n in ((44, 78, 3), (130, 66, 3), (312, 84, 3), (400, 58, 3)):  # brackets on the bark
            for i in range(n):
                a, w = x + (i % 2) * 2, 9 - i * 2
                p.ell(a - w * .6, y + i * 7, a + w * .6, y + 3 + i * 7, "#7c5430"); p.ell(a - w * .6, y - 1 + i * 7, a + w * .6, y + 1 + i * 7, "#e8c890"); p.line([(a - w * .4, y - 1 + i * 7), (a + w * .2, y - 1 + i * 7)], "#fff0c8")
        self.ring = []
        for i in range(24):
            a = i / 24 * TAU
            x, y = 216 + 62 * math.cos(a), 131 + 9.5 * math.sin(a)
            self.ring.append((x + r.uniform(-1.5, 1.5), y, (6.5 + 3.4 * (math.sin(a) + 1) / 2) * r.uniform(.8, 1.2), r.randint(0, 2), r.random()))
        self.ring.sort(key=lambda q: q[1])
        self.bough = []
        for x, y, s in ((60, -2, 1), (170, -8, 2), (268, -8, 3), (376, -3, 4)):  # leaves hanging in from above
            im, d = _new(120, 44)
            leaves(d, [(60 + r.uniform(-44, 44), 12 + r.uniform(-8, 12), 17, 8) for _ in range(9)], ramp("16301c 24482a 3c6c30 6c9c3c b0d060"), random.Random(s), (1.8, 3.0), 1.1)
            self.bough.append((im, x - 60, y))
        self.fg = [(r.uniform(150, 282), r.uniform(20, 126), r.random()) for _ in range(34)]

    def hare(self, p, x, y, t):
        a, b, e = "#94704c", "#c8a074", "#5c4430"
        tw = 1 if (t * 2) % 1 > .82 else 0
        p.ell(x - 9, y - 2, x + 10, y + 2, "#304820")
        p.ell(x - 8, y - 11, x + 4, y, a); p.ell(x - 7, y - 11, x + 2, y - 5, b); p.ell(x - 10, y - 4, x - 6, y, "#fff8ec")
        p.poly([(x, y - 9), (x + 5, y - 13), (x + 6, y), (x + 1, y)], b); p.rect(x + 3, y - 2, x + 7, y, a)
        p.ell(x + 1, y - 17, x + 9, y - 10, b); p.ell(x + 5, y - 14, x + 10, y - 10, "#e4c49c")
        p.line([(x + 3, y - 16), (x + 1 - tw, y - 25)], a, w=2); p.line([(x + 6, y - 16), (x + 7, y - 26)], b, w=2); p.line([(x + 6, y - 17), (x + 7, y - 24)], "#f0b8a0")
        p.dot(x + 6, y - 14, "#1c1210"); p.dot(x + 10, y - 12, "#5c3830"); p.line([(x - 7, y - 3), (x - 1, y - 2)], e)

    def sky(self, t):
        return self.grad("#2c4c30", "#7ca068")

    def dyn(self, p, t):
        caps = (("#94703c", "#e0c088", "#fff4d0"), ("#84582c", "#d0a064", "#fce0a8"), ("#a08c60", "#f0e0b8", "#ffffff"))
        done = False
        for x, y, h, k, ph in self.ring:
            if not done and y > 131:
                self.hare(p, 214, 131, t); done = True
            p.ell(x - h * .7, y - 1, x + h * .8, y + 1, "#2c4420")
            mushroom(p, x, y, h, caps[k], em=.10 + .08 * sin(t + ph), spots="#ffffff" if k == 1 else None)
        for im, x, y in self.bough:
            p.stamp(swayed(im, 2.2, t, x * .01, True), x, y, .8)

    def lights(self, t):
        g = 1 + .10 * sin(t)
        return [(216, 126, 112, 48, (1.0, .98, .72), .52 * g, .03), (206, 50, 60, 110, (.9, 1.0, .6), .30 * g, .03)]

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 65, "#c0e098", 103, 8, .55, 30)
        k = np.clip(1 - np.abs(XX - (204 + YY * .10)) / (22 + YY * .32), 0, 1)
        k = smooth(0, .55, k) * (.80 + .20 * lc.dsin(XX * .16 - YY * .016 + TAU * t) * (.6 + .4 * sin(t))) * np.clip((146 - YY) / 16, 0, 1) * np.clip(1.15 - YY / 300, 0, 1)
        rgb = rgb + arr("#f8f4a0") * (k * (.30 - .17 * smooth(96, 122, YY)))[..., None]
        return mist(rgb, L, t, 66, "#d8f0a8", 128, 6, .20, 40)

    def post(self, d, t):
        for i in range(9):  # the dance: lights going round the ring, each with a tail
            for q in range(7):
                a = TAU * (t / 3 + i / 9 - q * .008)  # a third of the way round a loop, nine of them: no jump
                x, y = 216 + 70 * math.cos(a), 118 + 12 * math.sin(a) + 5 * math.sin(a * 3)
                if q == 0:
                    for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        d.point((x + u, y + v), fill=(236, 232, 130))
                d.point((x, y), fill=[(255, 255, 230), (250, 248, 170), (226, 226, 124), (190, 200, 100), (156, 176, 86), (128, 154, 74), (104, 132, 64)][q])
        for x, y, ph in self.fg:  # motes sinking through the shaft
            q = (y - 20 + t * 106) % 106
            b = min(1, q / 12, (106 - q) / 12) * (.6 + .4 * sin(t * 2 + ph))
            if b > .3:
                d.point((x + 3 * sin(t + ph), 20 + q), fill=(255, 252, 196) if b > .6 else (204, 210, 136))
        fireflies(d, t, 18, (16, 60, 416, 132), "#e8f8a0", 21, (150, 180, 80))
        falling(d, t, 7, ("#c89048", "#d8a850", "#8cb848"), 22, 136, 20)


# ================================================================== 9
class CliffsideNests(Scene):
    """A sea cliff on a windy day: ledges of nests on the rock face, seabirds wheeling, surf below, a lighthouse past the bay."""
    amb = (.82, .84, .86)
    shore = 96
    water = ("#2c78ac", .46)
    LEDGES = ((104, 33), (150, 60), (66, 76), (128, 100), (46, 119))

    def build(self, p):
        r = self.rng
        x = np.arange(lc.W)
        head = np.where(x > 262, 96 - 18 * smooth(262, 330, x) + 5 * smooth(380, 440, x), 120) + ridge(94, 0, (50, 1.4))
        ground(p, head, "#8c8478", "#d0c0a4", 94, "#a8cc68", lit=.2, tex=(80, 3), haze=("#dce4dc", .35), rough=1.2)
        for i in range(262, W):  # grass along the headland's top
            p.line([(i, head[i]), (i, head[i] + 3 + 1.5 * math.sin(i * .5))], "#78a850" if i % 3 else "#94c05c", 0, .2)
        self.house(p, 352, int(head[352]) + 1)
        p.rect(0, 97, W, H, WATER)
        for a, b, w, h in ((236, 116, 22, 26), (258, 121, 13, 13), (222, 122, 12, 9)):  # stacks in the bay
            self.stack(p, a, b, w, h)
        self.cliff(p)
        ground(p, 135 - 5 * smooth(150, 60, x) + 3 * smooth(170, 260, x) + ridge(98, 0, (24, 1.6)), "#3c6c30", "#8cbc4c", 98, "#cce470", tex=(70, 5))
        grass(p, r, 380, 131, 150, ("#3a6a2a", "#5a8c34", "#88b444", "#b8d85c"), (2, 6), keep=lambda a, b: b < 138 and a > 200)
        for _ in range(56):  # thrift: round pink heads in tufts
            a, b = r.randint(4, W - 4), r.randint(137, 148)
            for _ in range(r.randint(2, 4)):
                u, h = a + r.randint(-4, 4), r.randint(4, 8)
                p.line([(u, b), (u, b - h)], "#5c8c3c")
                p.rect(u - 1, b - h - 2, u + 1, b - h, "#e070a8"); p.rect(u - 1, b - h - 2, u, b - h - 1, "#ffb0d4"); p.dot(u + 1, b - h, "#b04880")
        self.sky_ = [(cumulus(91, 92, 25), 208, 6), (cumulus(92, 56, 15), 262, 40), (cumulus(93, 66, 18), 372, 44), (cumulus(94, 40, 10), 196, 52), (cumulus(95, 44, 11), 318, 8)]
        self.wheel = [(r.uniform(196, 400), r.uniform(20, 84), r.uniform(10, 26), r.uniform(4, 10), r.random(), r.choice((3, 4, 4, 5)), i % 4 == 3) for i in range(11)]

    def edge(self, y):
        return 181 + 10 * np.sin(np.asarray(y) / 14.0) + 5 * (noise(97, np.asarray(y) * 7.0 % W, 0, 40, 1) - .5) * 2

    def cliff(self, p):
        """Beds of rock, a little tilted, broken into blocks: each lit on its upper edge and the side that faces the sea."""
        X, Y = V.X, V.Y
        s = Y + X * .055 + 5 * (noise(90, X, 0, 9, 1) - .5) + 1.6 * (noise(91, X, Y, 60, 6) - .5)
        b = np.floor(s / 8.5 + .35 * np.sin(np.floor(s / 8.5) * 2.4)).astype(int)
        f = s / 8.5 + .35 * np.sin(np.floor(s / 8.5) * 2.4) - b
        rnd = np.random.RandomState(92).rand(64, 64)
        big = fbm(93, X + Y * .25, Y, 20, 46, 3)                               # buttresses: tall bulges and hollows of the face
        slope = big - fbm(93, X + 3 + Y * .25, Y + 1, 20, 46, 3)
        fine = fbm(89, X, Y + X * .05, 120, 3, 2)
        v = .50 + 2.0 * slope + .30 * (big - .5) + .20 * (fine - .5) + .20 * (rnd[b % 64, 2] - .5)
        run = noise(88, X + b * 37.0, 0, 16, 1)                                # a bed's edge shows, then is lost again
        v = v + .20 * (f < .15) * (run > .30) - .30 * (f > .85) * (run > .24)
        for i, (a, amp, y0, y1) in enumerate(((22, 5, 0, 74), (84, 6, 0, 52), (96, 5, 84, 140), (118, 5, 40, 90), (168, 4, 66, 128), (30, 5, 90, 118), (158, 4, 0, 46))):
            e = a + amp * (noise(80 + i, 0 * X, Y, 1, 9) - .5) * 2 + (Y - y0) * .06 * (1 if i % 2 else -1)
            wide = 1.5 * np.sqrt(np.clip(np.minimum(Y - y0, y1 - Y) / 12.0, 0, 1))
            v = v - .55 * (np.abs(X - e) < wide) + .16 * ((X - e > wide) & (X - e < wide + 2) & (Y > y0) & (Y < y1))
        v = v + .16 * np.clip((X - 130) / 50, 0, 1)
        q = np.clip(v, 0, .999) * 6
        pal = np.array([c("#" + h) for h in "4c4450 6c6068 8c7c78 b09c8c d4bfa4 f4e4c8".split()], np.float64)
        rgb = pal[np.floor(q).astype(int)]
        stain = (noise(96, X, Y * .12, 90, 6) > .80) & (f > .2)
        rgb = np.where(stain[..., None], rgb * .55 + arr("#f0ece0") * .45, rgb)
        lichen = noise(99, X, Y, 70, 9) > .82
        rgb = np.where(lichen[..., None], rgb * .55 + arr("#c8a840") * .45, rgb)
        e = self.edge(Y)
        rgb = np.where(((X > e - 3) & (X <= e))[..., None], np.minimum(255, rgb * 1.22 + 10), rgb)
        p.paste(X <= e, rgb)
        for x, y in self.LEDGES:
            w = 21
            for i in range(-w, w + 6):
                k = abs(i) / w
                th = 5 * (1 - .5 * min(1, k) ** 2) + 1.2 * math.sin(i * .8)
                p.line([(x + i, y), (x + i, y + th)], "#a8947c"); p.dot(x + i, y, "#fff0d0"); p.dot(x + i, y + 1, "#dcc8a8")
                p.line([(x + i, y + th + 1), (x + i, y + th + 4 + 2 * math.sin(i * .5))], "#463c48")
            r = random.Random(x)
            for _ in range(15):  # grass and pinks on the ledge's ends
                a = x + r.choice((-1, 1)) * r.uniform(10, 21)
                p.line([(a, y), (a + r.choice((-1, 0, 1)), y - r.randint(2, 5))], r.choice(("#5a8c34", "#88b444")))
            for _ in range(4):
                a = x + r.choice((-1, 1)) * r.uniform(14, 21)
                p.rect(a, y - 5, a + 1, y - 4, "#ff9cc8"); p.dot(a + 1, y - 4, "#c85c94")

    def stack(self, p, x, y, w, h):
        p.poly([(x - w / 2, y), (x - w * .42, y - h * .6), (x - w * .2, y - h), (x + w * .15, y - h * .94), (x + w * .4, y - h * .5), (x + w / 2, y)], "#5c5460")
        p.poly([(x - w * .05, y), (x + w * .02, y - h * .55), (x - w * .02, y - h * .96), (x + w * .15, y - h * .94), (x + w * .4, y - h * .5), (x + w / 2, y)], "#a4948c")
        for i in range(3):
            p.line([(x - w * .4, y - h * (.2 + i * .22)), (x + w * .42 - i * 2, y - h * (.16 + i * .22))], ("#3c3848", "#7c7070", "#3c3848")[i])
        p.line([(x - w * .2, y - h), (x + w * .15, y - h * .94)], "#f4e8d4"); p.line([(x + w * .15, y - h * .94), (x + w * .4, y - h * .5)], "#e4d0b4")

    def house(self, p, x, y):
        for i in range(24):
            w = 3.4 + i * .06
            p.rect(x - w, y - 24 + i, x + w, y - 24 + i, ("#f8f4ec", "#d84c40")[(i // 6) % 2], 0, .3); p.rect(x - w, y - 24 + i, x - w + 1, y - 24 + i, ("#b8bcc8", "#94343c")[(i // 6) % 2], 0, .3)
        p.rect(x - 5, y - 26, x + 5, y - 25, "#54586c", 0, .3); p.rect(x - 2, y - 31, x + 2, y - 27, "#fff0a8", .8); p.poly([(x - 4, y - 31), (x, y - 36), (x + 4, y - 31)], "#94343c", 0, .3)
        p.rect(x + 7, y - 7, x + 20, y, "#f4ece0", 0, .3); p.poly([(x + 5, y - 7), (x + 9, y - 12), (x + 18, y - 12), (x + 22, y - 7)], "#6c7084", 0, .3); p.rect(x + 11, y - 5, x + 13, y - 3, "#54607c", 0, .3)

    def sky(self, t):
        rgb = sun(self.grad("#3c80c4", "#78b4e0", "#b4dcec", "#e0f0ec", bottom=98), 360, 24, 9, "#fffbe4", "#fff6d8", .85, 9)
        return cloudy(rgb, t, self.sky_)

    def dyn(self, p, t):
        for i, (x, y) in enumerate(self.LEDGES):
            nest(p, x - 5, y - 1, 19, ("#e8e4d4", "#b8dcd8")[i % 2], 3 if i != 3 else 2)
            gull(p, x + 13, y, t, i * .23, i % 2 == 0, .95)
        sx, sy = 292 + 2 * sin(t), 100  # a sail on the bay
        p.poly([(sx - 8, sy - 1), (sx + 8, sy - 1), (sx + 5, sy + 2), (sx - 5, sy + 2)], "#7c4c38"); p.line([(sx, sy - 1), (sx, sy - 17)], "#5c4034")
        p.poly([(sx + 1, sy - 17), (sx + 1, sy - 3), (sx + 9, sy - 3)], "#fffaf0"); p.poly([(sx - 1, sy - 15), (sx - 1, sy - 3), (sx - 6, sy - 3)], "#e0d8d4")
        for x, y, w, q in ((236, 117, 17, 0), (258, 122, 11, .3), (222, 123, 9, .6)):  # surf round the stacks
            g = .5 + .5 * sin(t * 2 + q)
            for i in range(int(-w - 3 * g), int(w + 3 * g) + 1):
                if (i * 7 + int(t * 24)) % 5:
                    p.dot(x + i, y + 1.4 * math.sin(i * .6 + TAU * t * 2) + 1, "#f8ffff", .25)
        for y in range(100, 136):  # and up the cliff's foot
            e = float(self.edge(y))
            g = 3 + (y - 100) * .26 + 2.4 * math.sin(TAU * (t * 2) + y * .55) + 1.6 * math.sin(TAU * t - y * .9)
            for i in range(int(max(0, g))):
                if (i * 5 + y * 3 + int(t * 12)) % 4 or i < 2:
                    p.dot(e + i, y, "#ffffff" if i < g * .6 else "#b8e4f0", .2)
        self.puffin(p, 330, 139, t); self.puffin(p, 348, 141, t + .4, True)
        for i in range(24):  # the turf's tall grass in the wind
            a = 8 + i * 18
            q = 2.6 * sin(t - a / W * 1.5) + 1.5
            p.line([(a, 142), (a + q * .4, 136), (a + q, 131 + i % 3)], ("#88b444", "#b8d85c", "#5a8c34")[i % 3])

    def puffin(self, p, x, y, t, flip=False):
        e, n = (-1 if flip else 1), (1 if t % 1 > .6 else 0)
        X = lambda a, b: (x + e * a, y - b)
        bx = lambda a, b, u, v: (min(x + e * a, x + e * u), y - b, max(x + e * a, x + e * u), y - v)
        p.rect(*bx(-1, 1, 3, 0), "#f08030")
        p.ell(*bx(-4, 12, 4, 1), "#24242c"); p.ell(*bx(0, 10, 5, 1), "#ffffff"); p.line([X(-4, 6), X(-6, 2)], "#24242c")
        p.ell(*bx(-3, 17 + n, 4, 10 + n), "#24242c"); p.ell(*bx(0, 16 + n, 4, 11 + n), "#f4f0f0"); p.dot(*X(2, 14 + n), "#1c1210")
        p.poly([X(4, 15 + n), X(8, 13 + n), X(4, 11 + n)], "#f06830"); p.line([X(5, 14 + n), X(5, 12 + n)], "#ffd060")

    def lights(self, t):
        return [(360, 40, 240, 130, (1.0, .95, .78), .40, 0), (196, 70, 90, 100, (1.0, .92, .74), .28, 0)]

    def ripple(self, rgb, t):
        k = np.clip(1 - np.abs(XX - 352 - 4 * lc.dsin(YY * .8 + TAU * t)) / (12 + np.clip(YY - 96, 0, 99) * 1.1), 0, 1) * (lc.dsin(YY * 1.7 - TAU * t * 2 + 2 * lc.dsin(XX * .3)) > .15)
        w = (lc.dsin(XX * .11 + 2 * lc.dsin(YY * .35 + TAU * t) - TAU * t * 2 + YY * .9) > .86) & (lc.dsin(YY * 1.1 + XX * .02) > .2)
        return rgb + arr("#fff4d0") * (k * .5)[..., None] + arr("#d8f8ff") * (w * .34)[..., None]

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 95, "#f0fafc", 97, 4, .40, 34)
        return rays(rgb, 360, 24, "#fff0c0", .13, t, 1.0)

    def post(self, d, t):
        for x, y, rx, ry, ph, s, dark in self.wheel:
            flier(d, t, x + rx * sin(t + ph), y + ry * sin(t + ph + .25), (255, 255, 255) if not dark else (70, 76, 96), (150, 164, 184) if not dark else (44, 48, 64), s, 3, ph, .5)
        feathers(d, t, 5, 9, ("#ffffff", "#e0e8f0"), 24, 132, 12)


# ================================================================== 10
class GlowcapHollow(Scene):
    """Night in a hollow under giant roots: glowcaps on every arch, their light on the bark, spores climbing past the stars."""
    amb = (.46, .54, .62)
    bloom = .42
    ARCHES = ((-20, 198, 68, 13, 1), (234, 452, 62, 14, 2), (108, 342, 98, 10, 3))
    SPOTS = ((50, 0, 11), (137, 0, 14), (338, 1, 15), (403, 1, 11), (263, 2, 12), (212, None, 21), (101, None, 13), (302, None, 15), (371, None, 13))

    def build(self, p):
        r = self.rng
        self.add_stars(70, 50)
        mk = lambda h, s: broad("round", h, "10282c 183c3c 24544c 387464 5c9c84", "101c20 1c3034 2c4c4c 44706c", s, .08, dab=(1.8, 2.8))
        woods(p, r, mk, 100, (66, 84), 26, "#2c6468", .55, .15)
        woods(p, r, mk, 110, (75, 93), 44, "#1c484c", .35, .25)
        underwood(p, r, 111, "#1c484c", .35, (8, 15), .3, leaf="10282c 183c3c 24544c 387464 5c9c84")
        ground(p, ridge(105, 112, (12, 3), (50, 1)), "#0c2424", "#2c5c50", 105, "#3c7c6c", tex=(70, 5))
        for a in self.ARCHES:
            self.arch(p, *a)
        grass(p, r, 330, 118, 150, ("#103430", "#1c4c44", "#34786c", "#64b8a0"), (2, 6))
        for x, y, s in ((20, 137, 14), (76, 139, 13), (160, 138, 12), (252, 138, 13), (336, 139, 14), (420, 137, 15)):
            fern(p, x, y, s, "#1c5048", "#64c0a4")
        self.caps = []
        for i, (x, a, h) in enumerate(self.SPOTS):
            y = 133 if a is None else self.crown(a, x)
            for j in range((5, 4)[a is not None]):
                u = (0, -.72, .78, -1.32, 1.36)[j] * h
                hh = h * (1.45, .92, 1.08, .58, .68)[j] * r.uniform(.92, 1.08)
                yy = (133 + abs(u) * .10 + (j % 2)) if a is None else self.crown(a, x + u) + 1
                self.caps.append((x + u, yy, hh, i * .13 + j * .07))
        self.caps.sort(key=lambda q: (q[1], q[2]))
        self.small = [(r.randint(8, W - 8), r.randint(126, 138), r.random()) for _ in range(46)]
        self.spores = [(r.uniform(0, W), r.uniform(0, 1), r.random(), r.choice((1, 1, 2))) for _ in range(64)]

    def crown(self, i, x):
        """The top of arch i at x."""
        x0, x1, top, th, _ = self.ARCHES[i]
        u = (x - (x0 + x1) / 2) / ((x1 - x0) / 2 + th * .5)
        return 134 - (134 - top + th * .5) * math.sqrt(max(0, 1 - u * u)) + 1

    def arch(self, p, x0, x1, top, th, seed):
        """A root as thick as a tree, arching out of the ground and back: streaked along its length, moss on its back."""
        cx, rx, ry, cy = (x0 + x1) / 2, (x1 - x0) / 2, 134 - top, 134
        dx, dy = (V.X - cx) / rx, (V.Y - cy) / ry
        q = np.sqrt(dx * dx + dy * dy)
        a = lc.datan2(V.Y - cy, V.X - cx)
        wob = 1.6 * lc.dsin(a * 9 + seed) + 1.0 * lc.dsin(a * 23 + seed * 2)
        g = np.sqrt((V.X - cx) ** 2 + (V.Y - cy) ** 2)
        dist = (q - 1) * g / np.maximum(q, .01) + wob * .5              # px out from the middle of the root
        half = th / 2 * (1 + .55 * np.clip((V.Y - 104) / 30, 0, 1))
        m = (np.abs(dist) < half) & (V.Y <= 136)
        u = dist / half                                                 # -1 underside, 1 its back
        s = lc.dsin(u * 5.2 + 1.6 * lc.dsin(a * 13 + seed) + seed) + .5 * lc.dsin(u * 11 + a * 31)
        v = .44 + .30 * u + .16 * s + .16 * (noise(100 + seed, V.X, V.Y, 90, 5) - .5)
        pal = np.array([c("#" + h) for h in "10181c 1c2c2c 30443c 4c6450 74906c a4c094".split()], np.float64)
        p.paste(m, pal[np.floor(np.clip(v, 0, .999) * 6).astype(int)])
        moss = m & (u > .42 - .5 * noise(110 + seed, V.X, V.Y, 70, 7))
        t = noise(120 + seed, V.X, V.Y, 200, 2)
        mp = np.array([c("#" + h) for h in "1c4c3c 2c7050 4ca070 84d8a0".split()], np.float64)
        p.paste(moss, mp[np.floor(np.clip(t * .7 + .3 * u, 0, .999) * 4).astype(int)])
        r = random.Random(seed)
        for _ in range(17):  # rootlets hanging from it
            x = r.uniform(max(4, x0 + 26), min(W - 4, x1 - 26))
            e = (x - cx) / (rx - th * .5)
            if abs(e) < 1:
                y, n = 134 - (ry - th * .5) * math.sqrt(1 - e * e), r.randint(5, 22)
                p.line([(x, y - 1), (x + r.uniform(-1, 1), y + n * .5), (x + r.uniform(-2, 2), min(130, y + n))], r.choice(("#30443c", "#4c6450", "#1c2c2c")))

    def sky(self, t):
        rgb = self.star_field(self.grad("#081428", "#0c2438", "#164450", "#2c6c6c", bottom=112), t)
        return clouds(rgb, t, 101, "#0c2030", "#2c5c68", .55, 20, y1=60, cells=6, cy=9, amount=.5)

    def dyn(self, p, t):
        for x, y, ph in self.small:
            g = .55 + .45 * sin(t + ph)
            p.line([(x, y), (x, y - 2)], "#4c9c90", .3); p.rect(x - 1, y - 4, x + 1, y - 3, mixc("#1c8c88", "#a0fff0", g), .5 + .5 * g)
        for x, y, h, ph in self.caps:
            self.cap(p, x, y, h, .55 + .45 * sin(t + ph))

    def cap(self, p, x, y, h, g):
        w, top, foot = h * .46, y - h, y - h * .56
        s = max(.6, h * .065)
        for i in range(int(h * .62) + 1):  # the stem, curving
            k = i / (h * .62)
            xx = x + math.sin(k * 2.4) * h * .07
            p.rect(xx - s, int(y) - i, xx + s, int(y) - i, mixc("#58a8a0", "#d8fff4", .35 + .5 * k * g), .5 + .3 * k)
        p.ell(x - w, top, x + w, foot + (foot - top) * .9, mixc("#083c54", "#0c5c74", g), .30)
        yy = foot + (foot - top) * .10
        p.ell(x - w * .92, yy - h * .08, x + w * .92, yy + h * .13, mixc("#50d8c8", "#d8fff4", g), .9)  # its lit gills
        for q in np.arange(-w * .7, w * .8, max(2, w * .28)):
            p.line([(x + q, yy + h * .02), (x + q * .6, yy + h * .10)], mixc("#1c98a0", "#64e8d8", g), .8)
        p.ell(x - w, top, x + w, yy + h * .02, mixc("#0c5470", "#148098", g), .35)
        p.ell(x - w * .78, top + h * .02, x + w * .42, top + (foot - top) * .72, mixc("#1c8498", "#40c0c0", g), .45)
        if h > 8:
            for a, b in ((-.42, .30), (.12, .16), (.50, .46), (-.06, .60)):
                p.rect(x + a * w, int(top + b * (foot - top)), x + a * w + (h > 13), int(top + b * (foot - top)) + (h > 17), "#e0fff8", 1)

    def lights(self, t):
        out = []
        for i, (x, a, h) in enumerate(self.SPOTS):
            y = 128 if a is None else self.crown(a, x) - h * .4
            out.append((x, y, 26 + h * 2.4, 22 + h * 1.8, (.30, 1.0, .92), (.62 + .016 * h) * (.80 + .20 * sin(t + i * .13)), .06))
        return out

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 105, "#58b0a8", 106, 9, .42, 30)
        return mist(rgb, L, t, 106, "#4ca098", 126, 6, .22, 44)

    def post(self, d, t):
        for x, q0, ph, sp in self.spores:  # spores climbing
            q = (q0 + t * sp / 2) % 1 if sp == 2 else (q0 + t) % 1
            b = min(1, q * 7, (1 - q) * 4) * (.6 + .4 * sin(t * 2 + ph))
            if b > .25:
                a, e = x + 6 * sin(q * 2 + ph), 134 - q * 118
                d.point((a, e), fill=(220, 255, 246) if b > .55 else (84, 190, 178))
                if b > .8:
                    for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        d.point((a + u, e + v), fill=(60, 150, 146))
        for i in range(4):  # moths at the caps
            x, y = (137, 214, 340, 300)[i] + 18 * sin(t + i * .3), (54, 98, 40, 104)[i] + 8 * sin(t * 2 + i * .2)
            w = 2 if sin(t * 12 + i * .3) > 0 else 1
            d.line((x - w, y - 1, x, y), fill=(196, 236, 228)); d.line((x, y, x + w, y - 1), fill=(196, 236, 228))


# ================================================================== 11
class MarshHerbBeds(Scene):
    """A marsh at the end of the day: still pools holding the sky, bulrushes, mint and lilac herbs on the tussocks, a heron."""
    amb = (.68, .70, .68)
    shore = 74  # so the pools mirror the sky over the trees, not the trees' feet
    water = ("#4c8098", .16)
    POOLS = ((54, 118, 40, 5), (216, 123, 62, 6), (371, 116, 40, 5), (137, 136, 50, 6), (317, 137, 56, 6))

    def build(self, p):
        r = self.rng
        ground(p, ridge(113, 88, (5, 6), (22, 2)), "#7c8c84", "#a8a890", 113, lit=.05, haze=("#f0d8a0", .6))
        mk = lambda h, s: broad("round", h, "2c4c38 446840 648450 90a85c c8cc80", OAKB, s, .08, dab=(1.6, 2.4))
        woods(p, r, mk, 101, (24, 33), 14, "#dcc894", .52, .2)
        wl = lambda h, s: (lambda w: (self.join(w), w[1]))(willow(h, "34503c 4c6c40 749048 a0b458 d4d484", OAKB, s))
        woods(p, r, wl, 107, (36, 48), 62, "#b8b47c", .28, .35)
        underwood(p, r, 107, "#b8b47c", .34, (5, 9), .3, leaf="2c4c38 446840 648450 90a85c c8cc80")
        ground(p, ridge(115, 107, (14, 1.0), (60, .7)), "#3c5434", "#8c9c50", 115, "#dcd888", tex=(70, 4))
        for x, y, a, b in self.POOLS:
            p.ell(x - a - 3, y - b - 1, x + a + 3, y + b + 2, "#5c4c38"); p.ell(x - a - 1, y - b, x + a + 1, y + b + 1, "#2c3c34"); p.ell(x - a, y - b, x + a, y + b, WATER)
        wet = lambda x, y: any(((x - q[0]) / (q[2] + 2)) ** 2 + ((y - q[1]) / (q[3] + 1.5)) ** 2 < 1 for q in self.POOLS)
        grass(p, r, 640, 109, 150, ("#3c5c30", "#5c7c38", "#889c48", "#c0c468"), (2, 6), keep=wet)
        for x, y, a, b in self.POOLS:
            for _ in range(int(a * .13)):  # lily pads, the odd one in flower
                u, v = r.uniform(-.8, .8), r.uniform(-.7, .7)
                if u * u + v * v < .75 and not (x == 216 and 20 < u * a < 66):
                    xx, yy, w = x + u * a, y + v * b, 3 + y // 60
                    p.ell(xx - w, yy - 1, xx + w, yy + 1, "#4c7c40"); p.line([(xx - w + 1, yy - 1), (xx + w - 2, yy - 1)], "#9cbc5c")
                    if r.random() < .35:
                        p.rect(xx - 1, yy - 3, xx + 1, yy - 2, "#fce0ec"); p.dot(xx, yy - 4, "#ffffff"); p.dot(xx, yy - 2, "#ffd870")
        self.herbs = []
        for _ in range(26):
            x, y = r.randint(6, W - 6), r.randint(113, 140)
            if not wet(x, y) and not wet(x, y - 3):
                self.herbs.append((self.herb(r.randint(0, 2), r.randint(1, 4)), x, y, r.random()))
        self.herbs.sort(key=lambda q: q[2])
        for _ in range(70):  # marsh marigolds
            x, y = r.randint(4, W - 4), r.randint(112, 144)
            if not wet(x, y):
                p.rect(x, y - 2, x + 1, y - 1, "#ffcc38"); p.dot(x, y - 2, "#fff0a0"); p.dot(x, y, "#5c8c38")
        self.reeds = [q for q in reeds(r, 110, ((14, 124, 7), (104, 121, 6), (150, 116, 6), (292, 121, 7), (330, 121, 6), (420, 122, 7), (72, 133, 7), (196, 137, 8), (258, 137, 7), (384, 138, 8)), (13, 28)) if not wet(q[0], q[1] - 1)]

    @staticmethod
    def join(w):
        im = w[0].copy(); im.alpha_composite(w[2])
        return im

    @staticmethod
    @lru_cache(None)
    def herb(kind, seed):
        """A tussock of herbs: mint with lilac spikes, white yarrow, or purple loosestrife."""
        r, (im, d) = random.Random("herb%d%d" % (kind, seed)), _new(30, 22)
        for i in range(15):
            x0, h, u = 15 + r.uniform(-6, 6), r.uniform(8, 18), r.uniform(-1, 1)
            x1, y1 = x0 + u * 4, 21 - h
            ln(d, [(x0, 21), (x1, y1)], r.choice(("#447040", "#5c8c48")))
            for q in range(2, int(h) - 3, 3):
                e = q / h
                a, s = x0 + (x1 - x0) * e, 1 if q % 2 else -1
                px(d, a + s, 21 - q, "#74ac58"); px(d, a + 2 * s, 20 - q, "#a4d470")
            if kind == 1:
                ln(d, [(x1 - 2, y1), (x1 + 2, y1)], "#f4f0e4"); px(d, x1, y1 - 1, "#ffffff"); px(d, x1 + 1, y1 + 1, "#c8c4b0")
            else:
                a, b = (("#b494e0", "#e4ccff"), None, ("#c0508c", "#f490c0"))[kind]
                for q in range(5):
                    px(d, x1 + (q % 2), y1 + q - 1, a if q % 2 else b)
        return im, 15

    def sky(self, t):
        rgb = sun(self.grad("#587890", "#8ca4a4", "#ccc89c", "#f8dc94", "#ffe8a4", bottom=104), 360, 90, 13, "#fffbdc", "#ffe08c", .9, 11)
        return clouds(rgb, t, 111, "#788c94", "#f8e4b4", .47, 14, y1=80, cells=6, cy=8, amount=.75)

    def dyn(self, p, t):
        items = [(y, 0, (sp, x, ph)) for sp, x, y, ph in self.herbs] + [(q[1], 1, q) for q in self.reeds] + [(122, 2, None)]
        for y, k, q in sorted(items, key=lambda i: (i[0], i[1])):
            if k == 0:
                p.tree((swayed(q[0][0], 1.6, t, q[2]), q[0][1]), q[1], y)
            elif k == 1:
                reed(p, *q, t)
            else:
                self.heron(p, 258, 124, t)

    def heron(self, p, x, y, t):
        """Standing in the shallows; once a loop it looks down at the water."""
        k = smooth(.55, .68, np.array(t)) * (1 - smooth(.86, .97, np.array(t)))
        k = float(k)
        a, b, e = "#8c9cb0", "#c4d0dc", "#54627c"
        p.line([(x - 1, y), (x, y - 9), (x - 1, y - 16)], "#5c5048"); p.line([(x + 4, y), (x + 4, y - 16)], "#7c6c5c")
        p.line([(x - 5, y), (x + 9, y)], "#e8ecd8", .1)
        p.poly([(x - 14, y - 13), (x - 7, y - 24), (x + 4, y - 27), (x + 9, y - 22), (x + 6, y - 15), (x - 3, y - 13)], a)
        p.poly([(x - 8, y - 22), (x + 3, y - 26), (x + 7, y - 22), (x, y - 19)], b); p.poly([(x - 16, y - 11), (x - 9, y - 19), (x + 1, y - 17), (x - 6, y - 13)], e)
        p.line([(x - 6, y - 17), (x + 3, y - 20)], e)
        hx, hy = x + 13 + 6 * k, y - 43 + 17 * k
        neck = [(x + 6, y - 22), (x + 12, y - 27), (x + 9 + 2 * k, y - 34 + 8 * k), (hx - 2, hy + 1)]
        p.line(neck, b, w=3); p.line([(u - 1, v) for u, v in neck], "#f4f8f8"); p.line([(x + 7, y - 20), (x + 9, y - 15)], "#f4f8f8")
        p.ell(hx - 3, hy - 2, hx + 3, hy + 2, "#f4f8f8"); p.line([(hx - 6, hy + 2 - k), (hx, hy - 2)], "#2c3448"); p.dot(hx + 1, hy, "#1c1c24")
        p.line([(hx + 3, hy), (hx + 12, hy + 1 + 5 * k)], "#f0a840"); p.line([(hx + 3, hy + 1), (hx + 9, hy + 1 + 4 * k)], "#b87430")

    def lights(self, t):
        return [(360, 92, 260, 90, (1.0, .80, .50), .75 + .04 * sin(t), .03)]

    def ripple(self, rgb, t):
        k = np.clip(1 - np.abs(XX - 360 - 3 * lc.dsin(YY * .9 + TAU * t)) / 26, 0, 1) * (lc.dsin(YY * 2.1 - TAU * t * 2) > -.2)
        out = rgb + arr("#ffd880") * (k * .5)[..., None]
        for x, y, ph in ((262, 124, 0), (110, 136, .4), (340, 137, .7)):  # rings spreading
            q = (t + ph) % 1
            d = np.sqrt((XX - x) ** 2 + ((YY - y) * 4.2) ** 2)
            out = out + arr("#f8f0c8") * ((np.abs(d - 3 - q * 26) < 1.3) * (1 - q) * .5)[..., None]
        return out

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 115, "#fcecc0", 103, 6, .60, 34)
        rgb = mist(rgb, L, t, 116, "#e4e4c0", 119, 5, .26, 50)
        return rays(rgb, 360, 90, "#ffdc88", .20, t, 1.8)

    def post(self, d, t):
        fireflies(d, t, 34, (14, 70, 418, 142), "#fff8a8", 31, (206, 200, 100))
        birds(d, t, 6, 60, 34, (72, 76, 84), span=170)
        for i, (x, y) in enumerate(((196, 112), (118, 124), (330, 126))):  # dragonflies: they dart, then hang
            q = (t * 3 + i * .3) % 3
            j = int(q)
            f = float(smooth(.55, .95, np.array(q - j)))
            pts = ((0, 0), (16, -7), (-9, -12), (0, 0))
            x, y = x + pts[j][0] + (pts[j + 1][0] - pts[j][0]) * f, y + pts[j][1] + (pts[j + 1][1] - pts[j][1]) * f
            d.line((x - 3, y, x + 2, y), fill=((64, 190, 210), (220, 90, 80), (96, 200, 140))[i]); d.point((x + 3, y), fill=(40, 60, 70))
            o = 1 if int(t * 48) % 2 else 0
            d.line((x, y - 1, x - 2, y - 3 + o), fill=(236, 250, 250)); d.line((x + 1, y - 1, x + 3, y - 3 + o), fill=(236, 250, 250))


# ================================================================== 12
class SilverbarkThicket(Scene):
    """A misty dawn among slender silver trees, rank after rank going back into the fog, silver leaves falling, a stag."""
    amb = (.82, .85, .92)
    LEAF = "7088a0 8ca4b4 acc0c8 ccdcdc f4fcf8"
    BARK = "5c6880 a0b0c4 dce6f0 ffffff"

    def build(self, p):
        r = self.rng
        p.rect(0, 0, W, H, "#c4d0dc", 0, .1)
        for y in range(H):  # the fog, brightest where the sun will come up
            p.line([(0, y), (W, y)], mixc("#8ca0bc", "#f4ece4", min(1, y / 96)), 0, .1)
        mk = lambda tw: (lambda h, s: broad("birch", h, self.LEAF, self.BARK, s, tw, dab=(1.3, 2.1)))
        for base, hs, step, k, tw in ((101, (96, 111), 11, .78, .028), (108, (111, 126), 17, .55, .032)):
            rows, x = [], -6
            while x < W + 8:
                tr = mk(tw)(r.randint(*hs) // 3 * 3, r.randint(1, 5))
                rows.append((hazed(tr[0], "#d4dce4", k), tr[1], x, base + r.randint(-2, 2))); x += r.randint(int(step * .7), int(step * 1.3))
            for im, m, x, b in rows:
                p.stamp(im, x - m, b - im.height + 1, .2)
            for im, m, x, b in rows:  # every trunk under the leaves
                p.stamp(im.crop((0, 0, im.width, int(im.height * .58))), x - m, b - im.height + 1, .2)
            ground(p, ridge(120 + base, base, (14, 1.6), (50, .8)), mixc("#6c8088", "#d4dce4", k), mixc("#a8b8b0", "#e4e8e8", k), base, lit=.2, tex=(70, 4))
            underwood(p, r, base + 1, "#d4dce4", k * .9, (5, 10), .2, leaf="4c6470 6c8890 94acb0 bcd0cc ecf8f0")
        self.stag(p, 246, 121)
        ground(p, ridge(125, 119, (12, 2.4), (50, 1)), "#4c6468", "#a0b4a8", 125, "#b8ccc0", tex=(70, 5))
        grass(p, r, 480, 119, 150, ("#54706c", "#7c9890", "#acc4b8", "#e0f0e8"), (2, 6))
        for x, y, s in ((36, 137, 14), (104, 139, 13), (196, 137, 11), (292, 139, 12), (352, 136, 14), (404, 139, 13)):
            fern(p, x, y, s, "#64807c", "#d0e8dc")
        litter(p, r, 230, 121, 149, ("#f4ffff", "#c8d8e4", "#94a8bc", "#ffffff"))
        for x, y in ((74, 137), (170, 136), (330, 138)):  # frosty bells
            for q, h in ((-3, 8), (1, 11), (5, 7)):
                p.line([(x + q, y), (x + q + 1, y - h)], "#64807c"); p.rect(x + q + 1, y - h, x + q + 3, y - h + 2, "#a8a4ec"); p.dot(x + q + 1, y - h, "#e4e0ff")
        self.near = []
        for i, (x, y, h, s) in enumerate(((14, 135, 150, 1), (47, 126, 138, 2), (82, 133, 148, 3), (121, 125, 134, 4), (160, 131, 146, 5), (199, 124, 130, 1), (284, 126, 136, 3), (322, 133, 148, 2), (358, 125, 134, 5), (390, 132, 146, 4), (424, 127, 140, 1))):
            tr = broad("birch", h, self.LEAF, self.BARK, s, .042, dab=(1.5, 2.5))
            self.near.append(((rimmed(tr[0], "#fff4e4", 1 if x < 240 else -1, -1, .5), tr[1]), x, y, i))

    def stag(self, p, x, y):
        a, b, e = "#6c7488", "#98a0b0", "#505a70"
        for q in (-12, -8, 9, 13):
            p.line([(x + q, y - 13), (x + q + (q in (-8, 13)), y - 6), (x + q, y)], e if q in (-8, 9) else a, 0, .2, w=2)
        p.ell(x - 16, y - 24, x + 15, y - 11, a, 0, .2); p.ell(x - 14, y - 24, x + 13, y - 16, b, 0, .2)
        p.poly([(x + 8, y - 22), (x + 15, y - 35), (x + 21, y - 33), (x + 15, y - 14)], b, 0, .2); p.poly([(x + 13, y - 38), (x + 19, y - 40), (x + 27, y - 35), (x + 25, y - 32), (x + 17, y - 32)], b, 0, .2)
        p.line([(x + 12, y - 38), (x + 9, y - 40)], a, 0, .2); p.dot(x + 20, y - 36, "#20283c"); p.line([(x - 16, y - 20), (x - 18, y - 16)], "#e8eef0", 0, .2)
        for pts in (((14, -39), (8, -44), (5, -51), (7, -58)), ((8, -44), (12, -50)), ((5, -51), (0, -55)), ((17, -40), (22, -45), (25, -52), (24, -59)), ((21, -44), (28, -46)), ((25, -52), (30, -56)), ((23, -47), (19, -52))):
            p.line([(x + u, y + v) for u, v in pts], "#58627a", 0, .2)

    def sky(self, t):
        return self.grad("#8ca0bc", "#f4ece4")

    def dyn(self, p, t):
        cuts = []
        for tr, x, y, i in self.near:
            im = swayed(tr[0], 2.2, t, i * .17)
            p.ell(x - 8, y - 2, x + 11, y + 2, "#5c7478")
            p.tree((im, tr[1]), x, y)
            cuts.append((im, x - tr[1], y - im.height + 1))
        for im, x, y in cuts:  # every trunk under the crowns
            p.stamp(im.crop((0, 0, im.width, int(im.height * .56))), x, y)

    def lights(self, t):
        return [(240, 92, 210, 90, (1.0, .90, .78), .30 + .03 * sin(t), .05)]

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 125, "#f0f2f4", 101, 12, .40, 34)
        rgb = shafts(rgb, "#fff0d4", .22, t, ((96, 9), (170, 14), (232, 18), (292, 11), (346, 13)), -.38, 134)
        return mist(rgb, L, t, 126, "#e8eef4", 126, 6, .42, 48)

    def post(self, d, t):
        falling(d, t, 52, ("#ffffff", "#dce8f4", "#b4c8dc", "#f4fbff"), 41, 144, 30)
        fireflies(d, t, 16, (20, 60, 410, 136), "#fffdf0", 42, (226, 232, 236))


# ================================================================== 13
class StarbloomGlade(Scene):
    """A clearing under a sky thick with stars: the river of them overhead, dark pines all round, starblooms alight in the grass."""
    amb = (.44, .46, .72)
    bloom = .62
    PINE = "0c1434 142450 20386c 34548c 5c84b8"
    BARK = "0c1028 182044 283460 40508c"

    def build(self, p):
        r = self.rng
        self.stars = [(r.uniform(0, W), r.uniform(0, 100), r.random(), r.random() * .8) for _ in range(190)]
        for _ in range(420):  # thickest along the river
            q = r.random()
            self.stars.append((q * W, 12 + 50 * q + r.gauss(0, 9), r.random(), r.random() ** 2))
        ground(p, peaks(133, 104, ((60, 74, 80), (170, 84, 60), (290, 78, 76), (400, 70, 84)), 3), "#1c2458", "#38488c", 133, lit=.05, rim="#6c84d0", haze=("#5460b0", .5))
        mk = lambda h, s: fir(h, self.PINE, self.BARK, s, .22)
        woods(p, r, mk, 106, (30, 42), 12, "#3c4c9c", .50, .1)
        woods(p, r, mk, 113, (48, 66), 26, "#283880", .28, .3, skip=(150, 286))
        ground(p, ridge(135, 111, (10, 2.4), (50, 1)), "#141c48", "#3c5890", 135, "#4c6cac", tex=(70, 5))
        grass(p, r, 560, 112, 150, ("#18285c", "#28447c", "#4470a8", "#80b0e0"), (2, 6))
        self.blooms = []
        while len(self.blooms) < 19:
            x, y = r.uniform(74, 358), r.uniform(114, 141)
            if all(abs(x - b[0]) + 1.6 * abs(y - b[1]) > 21 for b in self.blooms):
                self.blooms.append((x, y, 2.4 + (y - 114) / 27 * 4.2 * r.uniform(.8, 1.15), r.random(), r.randint(0, 2)))
        self.blooms.sort(key=lambda b: b[1])
        for x, y, s, ph, k in self.blooms:  # stalks and leaves
            h = 4 + s * 2.2
            p.line([(x, y), (x + 1, y - h)], "#3c7c84"); p.line([(x, y), (x - s, y - h * .45)], "#4c9c94"); p.line([(x, y), (x + s + 1, y - h * .55)], "#2c6470")
        self.near = [((rimmed(tr[0], "#90b4f0", 1 if x < 216 else -1, -1, .5), tr[1]), x, y) for tr, x, y in
                     ((fir(126, self.PINE, self.BARK, 1, .22), 16, 134), (fir(105, self.PINE, self.BARK, 2, .22), 58, 125), (fir(108, self.PINE, self.BARK, 3, .22), 376, 126), (fir(129, self.PINE, self.BARK, 4, .22), 418, 135))]
        self.big = [(r.uniform(20, W - 20), r.uniform(6, 66), r.random(), i % 3) for i in range(13)]

    def sky(self, t):
        rgb = self.grad("#080a28", "#141848", "#2c2c78", "#5c4c9c", "#8468a8", bottom=108)
        mid = 12 + 50 * XX / W + 5 * lc.dsin(XX * .016)
        d = (YY - mid) / 17
        n = fbm(131, XX + YY * .6, YY * 1.4, 26, 13, 4)
        k = dexp(-d * d) * smooth(.22, .72, n) * (1 + .06 * sin(t))
        lane_ = dexp(-((YY - mid - 2 - 6 * (noise(132, XX, 0, 18, 1) - .5)) / 4.2) ** 2) * smooth(.35, .7, fbm(134, XX, YY, 40, 7, 3))
        rgb = rgb + (arr("#7470dc") * .62 + arr("#c890e0") * (dexp(-d * d * 4) * .46)[..., None]) * k[..., None]
        rgb = rgb * (1 - .55 * lane_ * dexp(-d * d))[..., None]
        g = dexp(-((XX - 300) / 70.0) ** 2 - ((YY - 52) / 22.0) ** 2) * n
        rgb = rgb + arr("#40a8c8") * (g * .34)[..., None]
        return self.star_field(rgb, t)

    def dyn(self, p, t):
        for tr, x, y in self.near:
            p.ell(x - 24, y - 3, x + 26, y + 3, "#0c1030")
            p.tree((swayed(tr[0], 1.6, t, x * .003), tr[1]), x, y)
        for x, y, s, ph, k in self.blooms:
            self.bloom_(p, x + 1, y - 4 - s * 2.2, s, .55 + .45 * sin(t + ph), k)

    def bloom_(self, p, x, y, s, g, k):
        """A five-pointed flower giving its own light, brightest at the heart."""
        out, mid, hot = (("#d8a840", "#ffe48c", "#fffce4"), ("#8c9cf0", "#d0e0ff", "#ffffff"), ("#d88cc0", "#ffd0e8", "#ffffff"))[k]
        for q, col, e in ((1.0, mixc(out, mid, g * .5), .8), (.72, mixc(mid, hot, g * .5), 1), (.34, hot, 1)):
            pts = []
            for i in range(10):
                a, rr = math.pi * (i / 5) - math.pi / 2, s * q * (1.18 if i % 2 == 0 else .52)
                pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
            p.poly(pts, col, e)

    def lights(self, t):
        cols = ((1.0, .86, .50), (.70, .80, 1.0), (1.0, .70, .90))
        return [(x, y - 5, 16 + s * 5.5, 9 + s * 2.6, cols[k], .75 * (.75 + .25 * sin(t + ph)), .05) for x, y, s, ph, k in self.blooms] + [(216, 100, 250, 80, (.62, .66, 1.0), .30, 0)]

    def air(self, rgb, L, t):
        return mist(rgb, L, t, 135, "#8c94e0", 108, 6, .42, 32)

    def post(self, d, t):
        for x, y, ph, k in self.big:  # the bright ones, with their crosses
            b = .55 + .45 * sin(t * 2 + ph)
            col = ((255, 250, 224), (214, 228, 255), (255, 226, 240))[k]
            d.point((x, y), fill=col)
            for n in (1, 2) if b > .6 else (1,):
                e = tuple(int(v * (.72 if n == 1 else .42) * b + 30) for v in col)
                for u, v in ((n, 0), (-n, 0), (0, n), (0, -n)):
                    d.point((x + u, y + v), fill=e)
        if .18 < t < .46:  # a shooting star
            q = (t - .18) / .28
            x, y = 104 + q * 190, 10 + q * 44
            for i in range(26):
                a = (1 - i / 26) * min(1, (1 - q) * 3, q * 6 + .2)
                if a > .12:
                    d.point((x - i * 1.5, y - i * .35), fill=tuple(int(40 + v * a) for v in (215, 210, 200)))
            d.rectangle((x, y, x + 1, y + 1), fill=(255, 255, 255))
        r = random.Random(5)
        for i in range(26):  # sparks rising from the flowers
            b, q = self.blooms[i % len(self.blooms)], (t + r.random()) % 1
            x, y = b[0] + r.uniform(-5, 5) + 4 * sin(q * 2 + i * .1), b[1] - 10 - q * 34
            if .06 < q < .85:
                d.point((x, y), fill=((255, 240, 170), (206, 222, 255), (255, 206, 236))[b[4]] if q < .55 else ((170, 150, 110), (120, 136, 200), (170, 120, 170))[b[4]])
        fireflies(d, t, 12, (70, 70, 366, 134), "#fff4c0", 51, (170, 150, 150))
