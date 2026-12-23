"""Thieving's job places in living light, out in the streets and beyond (living_thieving.py): the farmstead, the docks, the guardhouse, the market and the warehouses."""

from .living_thieving_kit import *  # noqa: F401,F403

WHEAT = ramp("4c3820 7c5c2c b08838 dcb850 f8e490")


class Farmstead(Place):
    """A farm asleep under a low moon: a thatched farmhouse with its porch lantern lit, a red barn, a windmill on the hill.
    The wheat rolls in the wind, the scarecrow's coat flaps, the dog's tail thumps and fireflies blink over the field."""
    moon, far, B = (90, 24, 11), 104, 126
    skyc = ("#10184a", "#1c3478", "#3464a4", "#7c98c0", "#e0b8a8")
    low, ray = ("#90a8c8", .14), .14

    def paint(self, p):
        ground(p, ridge(3, 88, (6, 9), (30, 2)), "#34507c", "#4c7098", 3, lit=.06, haze=("#8c9cc0", .5), sun=-1)
        for i, (x, h) in enumerate(((12, 13), (24, 17), (34, 12), (288, 15), (300, 19), (311, 14), (408, 18), (421, 22))):
            p.tree(broad("round", h + 6, "20405c 2c5470 3c6c84 5488a0", "20304c 2c4464", i, .09, dab=(1.4, 2)), x, 91 + i % 3, .05)
        ground(p, ridge(5, 101, (8, 5), (40, 1)), "#244058", "#40688c", 5, lit=.12, haze=("#5c84a0", .3), sun=-1)
        self.mill = (205, 92)
        x, y = self.mill  # the windmill's body
        for j in range(30):
            hw = 5 + j * .13
            for i in range(-int(hw), int(hw) + 1):
                p.dot(x + i, y - 30 + j, sh(pick(STONE, 3.2 - 2.2 * (i + hw) / (2 * hw) - (j % 4 == 3) * .8), .62), 0, .1)
        self.cone(p, x, y - 39, y - 30, 7, SLATE, 9, .62)
        p.rect(x - 1, y - 18, x + 1, y - 15, GLOW[1], .8); p.rect(x - 2, y - 6, x + 1, y, "#2c2030", 0, .1)
        for a, b in ((222, 101), (184, 104)):  # hedgerows
            for i in range(16):
                p.ell(a - 24 + i * 5, b - 3 - i % 3, a - 18 + i * 5, b + 2, mixc(LEAF[1 + i % 2], "#40688c", .4), 0, .15)
        # the yard and the field
        ground(p, ridge(7, 110, (9, 2), (50, .8)), "#26402c", "#5c8048", 7, "#7c9c60", tex=(70, 5), sun=-1)
        X, Y = V.X, V.Y
        n = fbm(21, X, Y * 2, 40, 10, 3)
        path = (np.abs(X - (268 + (Y - 126) * .9)) < 7 + (Y - 124) * .95 + 6 * (n - .5)) & (Y > 124) | (np.abs(Y - 131 - 5 * (n - .5)) < 4.5) & (X > 262) & (X < 432)
        p.paste(path, shaded(ramp("4a3830 6c5444 8c7058 ac9070 c8b08c"), .6 + 3.2 * n), 0, 1)
        self.field = []
        r = random.Random(4)
        for row in range(8):
            k = row / 7
            y = 107 + 19 * k
            p.line([(0, y), (222 - 5 * (1 - k), y)], mixc("#5c4c30", "#3c3020", k), 0, 1)
            for x in range(-2, int(224 - 6 * (1 - k)), 3 if row < 4 else 4):
                self.field.append((x + r.uniform(-1, 1), y + r.uniform(-1, 1), (5 + 7 * k) * r.uniform(.8, 1.15), r.uniform(-.5, .5), k))
        self.house(p)
        self.barn(p)
        # things about the yard
        for i, (x, y, s) in enumerate(((322, 125, 4), (329, 127, 5))):  # pumpkins
            for a in range(-s, s + 1):
                hh = s * .75 * math.sqrt(max(0, 1 - (a / (s + .5)) ** 2))
                p.line([(x + a, y - s * .75 - hh), (x + a, y - s * .75 + hh)], pick(ramp("6c2c18 a84c1c dc7424 f8a440"), 2.6 - 1.6 * (a + s) / (2 * s) - (a % 3 == 0) * .9))
            p.line([(x, y - s * 1.5), (x + 1, y - s * 1.5 - 2)], IVY[2])
        self.wheel(p, 398, 124, 9)
        for q in range(3):  # hay: a stook against the barn, bales by it
            p.rect(405 + q * 2, 113 + q * 6, 428, 118 + q * 6, WHEAT[2]); p.line([(405 + q * 2, 113 + q * 6), (428, 113 + q * 6)], WHEAT[4]); p.line([(405 + q * 2, 118 + q * 6), (428, 118 + q * 6)], WHEAT[0])
            for a in range(406 + q * 2, 428, 2):
                p.dot(a, 114 + q * 6 + (a * 7 + q) % 4, WHEAT[(a + q) % 3 + 1])
            p.rect(413 + q, 113 + q * 6, 413 + q, 118 + q * 6, WHEAT[0])
        self.crate(p, 222, 127, 9, 1)
        for i, (a, b) in enumerate(((223, 117), (226, 116), (229, 117), (225, 114))):
            p.ell(a, b, a + 2, b + 2, ("#d04038", "#e86048")[i % 2]); p.dot(a, b, "#ffb090")
        self.fence(p)
        self.tufts(p, 260, 118, 149, 8, lambda x, y: 0 <= x < W and 0 <= y < H and path[min(H - 1, y), min(W - 1, x)])
        for x, y in ((236, 142), (330, 143), (344, 138), (222, 137), (396, 141)):
            fern(p, x, y, 6, IVY[1], IVY[2])
        for i in range(26):  # daisies and poppies
            x, y = r.randint(200, 430), r.randint(134, 146)
            if not path[y, min(W - 1, x)]:
                p.dot(x, y, ("#f4f0ff", "#f08078", "#ffe080")[i % 3]); p.dot(x, y + 1, IVY[1])

    def house(self, p):
        x0, x1, ev, g = 232, 302, 90, 127
        self.stack(p, 284, 46, 66, 8)
        plaster(p, x0, ev - 4, x1, g - 7, 5, .96, 8)
        masonry(p, x0 - 1, g - 7, x1 + 1, g, 6, row=4, wide=(5, 9), moss=.16)
        for x in (x0, 250, 283, x1):
            beam(p, x, ev - 4, x, g - 7, 3)
        beam(p, x0, ev + 13, x1, ev + 13, 2); beam(p, x0, g - 8, x1, g - 8, 3)
        beam(p, 235, g - 10, 248, ev + 15, 2); beam(p, 300, g - 10, 285, ev + 15, 2)
        self.window(p, 237, 95, 10, 10, True, "#4c7c80", True, False)
        self.window(p, 288, 95, 10, 10, True, "#4c7c80", True, False)
        self.door(p, 267, g, 7, 25, "#5c7c4c", False, WOOD)
        X, Y = V.X, V.Y  # thatch: straw in combed courses, a scalloped ridge, a shaggy foot
        top, foot = 54, ev + 1 + 1.6 * h2(np.floor(X / 2), 3, 5) + 2.2 * dsin((X - x0) * .09) ** 2 * 0
        slope = (Y - top) / (ev - top)
        m = (X > x0 + 9 - 17 * slope) & (X < x1 - 9 + 17 * slope) & (Y >= top) & (Y <= foot)
        st = np.floor(X + (Y - top) * .34 * (X - 267) / 40)
        v = 2.2 + 1.5 * (h2(st, np.floor((Y + 6 * h2(st, 1, 2)) / 6), 3) - .5) - 1.0 * (((Y - top) % 11) > 9) + .5 * (((Y - top) % 11) < 2) - 1.2 * (slope > .93)
        p.paste(m, shaded(ramp("3c3028 6c5438 a08454 cca86c ecd49c"), v) * self.tone(X, x0, x1)[..., None], 0, 1)
        for x in range(x0 + 9, x1 - 8):
            z = 3 + 2 * abs(((x - x0) % 10) - 5) / 5
            p.line([(x, top - 2), (x, top + z)], pick(ramp("6c5438 a08454 cca86c ecd49c"), 2.4 - (x % 3 == 0))); p.dot(x, top + z + 1, "#4c3c2c")
        a, y = 254, 68  # a little window in an eyebrow of thatch
        self.sash(p, a, y + 4, 9, 7, True, 0, WOOD, (3, 2), sill=False)
        for i in range(-5, 15):
            z = 3.6 * math.sqrt(max(0, 1 - ((i - 4.5) / 10) ** 2))
            p.line([(a + i, y + 3 - z), (a + i, y + 5 - z)], "#ecd49c"); p.line([(a + i, y + 5 - z), (a + i, y + 5 - z + 1)], "#6c5438")
        # the porch
        self.slope(p, 252, 283, 92, 99, SLATE, 8, .5, 2, 4, 3, 0)
        for x in (252, 283):
            beam(p, x, 100, x, g + 1, 2)
        p.rect(250, g, 285, g + 2, WOOD[2]); p.line([(250, g), (285, g)], WOOD[4]); p.line([(250, g + 3), (285, g + 3)], WOOD[0])
        self.hanglamp(p, 252, 103, -1, .3)
        self.creeper(p, 301, 126, 7, 30, 6, 290, 306)
        for i in range(9):
            p.dot(296 + (i * 5) % 10, 100 + (i * 7) % 24, ("#f080a0", "#ffd0dc")[i % 2])

    def barn(self, p):
        x0, x1, g, m = 328, 402, 126, 365
        X, Y = V.X, V.Y
        half = np.interp(Y, (52, 68, 84), (0, 31, 39))
        front = (np.abs(X - m) <= half) & (Y >= 52)
        self.boards(p, x0 - 2, 52, x1 + 2, g, ramp("3c141c 6c2024 a03030 cc4c40 e87860"), 5, 3, clip=front | (Y > 84) & (X >= x0) & (X <= x1))
        masonry(p, x0, g - 5, x1, g, 9, row=5, wide=(6, 11), moss=.2)
        pts = [(m, 52), (31, 68), (39, 84)]
        for s in (-1, 1):  # white boards along the roof's edge, tiles over it
            a = [(m, 51), (m + s * 31, 67), (m + s * 40, 85)]
            for (ax, ay), (bx, by) in zip(a, a[1:]):
                n = int(max(abs(bx - ax), abs(by - ay))) * 2
                for i in range(n + 1):
                    x, y = ax + (bx - ax) * i / n, ay + (by - ay) * i / n
                    for j, col in enumerate((SLATE[4 if s < 0 else 3], SLATE[2 if (i // 5) % 2 else 3], SLATE[1], "#e8e0d8", "#b8aeb4")):
                        p.dot(x, y - 3 + j, col)
        for x in (x0, x1):
            p.rect(x - 1, 86, x, g - 5, "#dcd4d0" if x == x0 else "#a8a0ac")
        p.line([(x0, 86), (x1, 86)], "#dcd4d0"); p.line([(x0, 87), (x1, 87)], "#6c2024")
        # the loft, a lantern in the hay
        p.rect(355, 65, 376, 82, "#e8e0d8"); p.rect(357, 67, 374, 81, "#5c3018")
        for j in range(14):
            p.line([(357, 67 + j), (374, 67 + j)], mixc("#c87830", "#5c2c18", abs(j - 6) / 8), .55)
        for i in range(60):
            a, b = 357 + (i * 7) % 18, 82 - (i * 5) % (5 + abs((i * 7) % 18 - 8))
            p.line([(a, b), (a + (i % 3) - 1, b + 2)], WHEAT[2 + i % 3], .35)
        self.head(p, 366, 69); self.light(366, 74, 40, 34, LAMP, 1.0, .10, .6)
        p.rect(364, 56, 367, 58, WOOD[2]); p.line([(366, 58), (366, 64)], "#b89868")
        # the great doors
        for s in (0, 1):
            a = 347 + s * 19
            p.rect(a - 1, 92, a + 18, g, "#e8e0d8"); self.boards(p, a + 1, 94, a + 16, g - 2, ramp("2c1018 541c20 84282c b04038 d06850"), 4, 7 + s)
            for q in range(17):
                y = 94 + q * (g - 96) / 16
                for z in (0, 1):
                    p.dot(a + (q if s else 16 - q) + 1, y + z, "#e8e0d8" if not z else "#a8a0ac")
            p.rect(a, 108, a + 17, 109, "#e8e0d8"); p.line([(a, 110), (a + 17, 110)], "#541c20")
        p.rect(364, 111, 367, 113, IRON[3])
        p.line([(m, 41), (m, 49)], IRON[3]); p.line([(m - 4, 44), (m + 4, 44)], IRON[3])  # a cockerel for a vane
        dots(p, m - 4, 35, ["..r.....", ".ggg...g", "yggg..gg", "..gggggg", "...gggg.", "....g..."], {"r": "#e05048", "g": "#f0c050", "y": "#fff0b0"})

    def wheel(self, p, x, y, r):
        for a in range(90):
            q = TAU * a / 90
            for z in (0, 1):
                p.dot(x + (r - z) * math.sin(q), y - (r - z) * math.cos(q), WOOD[4 if q > TAU * .6 and z == 0 else 2])
        for a in range(8):
            q = TAU * a / 8
            p.line([(x, y), (x + (r - 1) * math.sin(q), y - (r - 1) * math.cos(q))], WOOD[3])
        p.ell(x - 2, y - 2, x + 2, y + 2, WOOD[1]); p.dot(x, y, "#c89048")

    def fence(self, p):
        for x in range(4, 224, 22):
            beam(p, x, 121, x, 134, 3); p.line([(x - 1, 120), (x + 1, 120)], WOOD[4]); p.rect(x - 2, 134, x + 3, 135, "#1c2c20")
        for y in (124, 129):
            for x in range(0, 224):
                yy = y + round(math.sin(x * .13 + y)) * .6
                for j in range(2):
                    p.dot(x, yy + j, pick(WOOD, 3.6 - j * 2 - ((x * 7 + y) % 13 == 0)))

    def move(self, p, t):
        x, y = self.mill  # the sails go round
        for i in range(4):
            a = TAU * (t / 4 + i / 4 + .06)
            sx, sy = math.sin(a), -math.cos(a)
            for z in range(3, 21):
                p.dot(x + sx * z, y - 27 + sy * z, "#a09cbc", 0, .1)
                if z > 5:
                    for w in range(1, 4):
                        if z % 3 == 0 or w == 3:
                            p.dot(x + sx * z - sy * w, y - 27 + sy * z + sx * w, "#8c94c0", 0, .1)
                        else:
                            p.dot(x + sx * z - sy * w, y - 27 + sy * z + sx * w, "#c8c4dc", 0, .1)
        self.scare(p, t)
        for x, y, h, ph, k in self.field:
            s = (1.0 + 1.6 * k) * (.65 * sin(t - x * .006 + ph * .2) + .35 * sin(t * 2 - x * .011 + ph * .3)) + ph
            base = WHEAT[1] if ph < 0 else WHEAT[2]
            p.line([(x, y), (x + s * .5, y - h * .55), (x + s, y - h)], base)
            gust = sin(t - x * .006) > .55
            tip = WHEAT[4 if gust and ph > -.2 else 3 if ph > -.3 else 2]
            p.line([(x + s, y - h), (x + s * 1.3 + 1, y - h - 2 - k * 1.5)], tip); p.dot(x + s + 1, y - h, WHEAT[2])
        self.fence(p)
        self.dog(p, t)
        self.hens(p, t)

    def scare(self, p, t):
        x, g = 150, 124
        beam(p, x, 84, x, g, 2); beam(p, x - 15, 92, x + 15, 92, 2)
        for j in range(24):  # the coat
            q = j / 24
            s = 2.2 * q * (.6 * sin(t - q * .3) + .4 * sin(t * 2 - q * .5))
            hw = 5 + 3 * q
            for i in range(-int(hw), int(hw) + 1):
                if j > 20 and (i + j) % 4 == 0 or abs(i) < 1 and j > 8:
                    continue
                v = 2.4 - 1.4 * (i + hw) / (2 * hw) + .8 * math.sin(i * .9 + s)
                p.dot(x + i + s, 90 + j, pick(PLUM, v))
        p.rect(x - 3, 101, x - 1, 103, "#d8a848"); p.line([(x - 5, 100), (x + 5, 100)], GOLD[2])
        for d in (-1, 1):  # sleeves, straw at the cuffs
            f = 1.6 * sin(t * 2 + d * .2)
            for i in range(5, 14):
                k = (i - 5) / 9
                p.line([(x + d * i, 90), (x + d * i, 94 + 3 * k + f * k)], pick(PLUM, 2.4 - (i % 3 == 0) - (d > 0) * .5))
            for i in range(3):
                p.line([(x + d * 14, 91 + i), (x + d * (17 + i % 2), 90 + i * 2)], WHEAT[3 + i % 2])
        p.ell(x - 5, 78, x + 5, 89, "#c8a058"); p.ell(x - 5, 78, x + 2, 86, "#e8c880"); p.rect(x - 3, 82, x - 2, 83, "#2c1c18"); p.rect(x + 2, 82, x + 3, 83, "#2c1c18"); p.line([(x - 3, 86), (x + 3, 86)], "#5c3c20")
        for i in (-2, 0, 2):
            p.dot(x + i, 87, "#5c3c20")
        p.rect(x - 9, 78, x + 9, 79, "#4c3428"); p.line([(x - 9, 78), (x + 8, 78)], "#84604c"); p.poly([(x - 5, 78), (x - 3, 70), (x + 2, 67), (x + 5, 78)], "#5c4030"); p.line([(x - 5, 77), (x + 5, 77)], "#c04848")
        # a crow on his arm
        hop = 2 if .30 < t < .36 or .40 < t < .46 else 0
        turn = t > .7
        dots(p, x + 7, 83 - hop, [".kkk...", "ykekk..", "..kkkk.", "...kkkkk", "...kkk.."] if not turn else ["...kkk.", "..kkeky", ".kkkk..", "kkkkk..", "..kkk.."], {"k": "#1c1830", "e": ("#fff0b0", .7), "y": "#e8a840"})
        p.dot(x + 11, 88 - hop, "#c88840")

    def dog(self, p, t):
        """Curled on the path, ribs rising, tail thumping in a dream."""
        x, y = 304, 131
        b = 1 if sin(t * 2) > .2 else 0
        p.ell(x - 9, y - 1, x + 11, y + 1, "#2c2428")
        dots(p, x - 8, y - 6 - b, ["....dddd.......", "..ddmmmmdd.....", ".dmmmmmmmmd....", "dmmmmmmmmmmd...", "dmmmmmmmmmmd...", "ddmmwwmmmddd..."][:6], {"d": "#a06c3c", "m": "#cc9456", "w": "#ecd0a0"})
        p.rect(x - 7, y, x + 5, y, "#7c4c28")
        dots(p, x + 2, y - 5, ["..mmm...", ".dmmmm..", ".ddkmmwk", ".ddmmwww", "..dwwww."], {"d": "#7c4c28", "m": "#d8a468", "w": "#f0dcb8", "k": "#2c1c20"})
        up = t * 8 % 1 < .45 and (t < .3 or .5 < t < .8)
        p.line([(x - 8, y - 2), (x - 11, y - 1 - 3 * up), (x - 13, y - 1 - 5 * up)], "#cc9456"); p.dot(x - 13, y - 1 - 5 * up, "#f0dcb8")

    def hens(self, p, t):
        for i, (x, y) in enumerate(((346, 134), (362, 137))):
            down = sin(t * 3 + i * .37) > .35
            col = ("#f0e4d8", "#c86c3c")[i]
            p.ell(x - 4, y - 7, x + 3, y - 2, col); p.poly([(x - 4, y - 5), (x - 7, y - 9), (x - 3, y - 7)], sh(col, .8)); p.line([(x - 1, y - 2), (x - 1, y)], "#e8a840"); p.line([(x + 1, y - 2), (x + 1, y)], "#e8a840")
            hx, hy = (x + 6, y - 2) if down else (x + 4, y - 10)
            p.line([(x + 2, y - 5), (hx, hy)], col, w=2); p.rect(hx, hy - 1, hx + 1, hy, col); p.dot(hx + 2, hy, "#f0b040"); p.dot(hx, hy - 2, "#e04038"); p.dot(hx + 1, hy - 1, "#241820")

    def breath(self, rgb, L, t):
        return mist(rgb, L, t, 41, "#a8c0dc", 103, 6, .34, 30, 8)

    def spark(self, d, t):
        self.flies(d, t, 26, 8, 226, 92, 132)
        self.flies(d, t, 6, 306, 420, 120, 142, 3)
        self.moths(d, t, 245, 110)
        for i in range(3):  # the dog's dreams
            q = (t + i / 3) % 1
            if q < .8:
                x, y = 312 + q * 7 + 1.5 * sin(q * 2), 120 - q * 16
                for a, b in ((0, 0), (1, 0), (2, 0), (3, 0), (2, 1), (1, 2), (0, 3), (1, 3), (2, 3), (3, 3)):
                    d.point((x + a, y + b), fill=(196, 210, 255))


class Docks(Place):
    """A pier under a bright moon: a fishing boat rocks at its mooring, nets dry on the rack, a fisherman nods over his line
    with his tackle box beside him. The lighthouse sweeps the bay and the water carries every light."""
    moon, far, B = (300, 22, 10), 92, 112
    skyc = ("#0c1a48", "#143c78", "#2c74a4", "#64a8bc", "#b8d0c8")
    cloud = ("#285084", "#9cc8dc", .50, .60)
    low, shore, water = ("#7ca8c8", .10), 92, ("#163c60", .40)
    ray = .12

    def paint(self, p):
        # across the bay: hills, a town with its lights on
        ground(p, ridge(13, 82, (7, 6), (30, 2)), "#2c5478", "#3c6c90", 13, lit=.04, haze=("#7cb0c0", .45))
        r = random.Random(6)
        for i in range(24):
            x, h, w = 120 + i * 13 + r.randint(-3, 3), r.randint(5, 12), r.randint(7, 11)
            base = 91
            p.rect(x, base - h, x + w, base, mixc("#38587c", "#4c7094", r.random()), 0, .04)
            p.poly([(x - 1, base - h), (x + w / 2, base - h - 5), (x + w + 1, base - h)], "#2c4468", 0, .04)
            for a in range(x + 1, x + w - 1, 3):
                if r.random() < .55:
                    p.rect(a, base - h + 2 + (a % 2) * 2, a + (r.random() < .5), base - h + 3 + (a % 2) * 2, "#ffd488", .85, .04)
        for x, h in ((206, 20), (330, 17)):
            p.rect(x, 91 - h, x + 4, 91, "#3c5c84", 0, .04); p.poly([(x - 1, 91 - h), (x + 2, 82 - h), (x + 5, 91 - h)], "#2c4468", 0, .04); p.rect(x + 2, 95 - h, x + 2, 97 - h, "#ffd488", .85, .04)
        for x, s in ((166, 1.0), (268, .8)):  # ships riding at anchor
            for a, hh in ((-7, 20), (0, 25), (8, 18)):
                p.line([(x + a * s, 90), (x + a * s, 90 - hh * s)], "#24406c", 0, .04)
                for z in (.45, .75):
                    p.line([(x + (a - 4) * s, 90 - hh * s * z), (x + (a + 4) * s, 90 - hh * s * z)], "#24406c", 0, .04)
            p.line([(x - 14 * s, 82), (x, 90 - 25 * s), (x + 15 * s, 84)], "#2c4c78", 0, .04)
            p.poly([(x - 14 * s, 85), (x + 14 * s, 85), (x + 11 * s, 92), (x - 11 * s, 92)], "#20385c", 0, .04); p.dot(x - 12 * s, 83, "#ffd070", 1); p.dot(x + 12 * s, 83, "#ffd070", 1)
        self.head_(p)
        p.rect(0, 92, W, H, WATER)
        for i in range(30):  # rocks at the headland's foot, foam on them
            x = r.randint(0, 108); w = r.randint(3, 9)
            p.ell(x, 91 - w * .3, x + w, 92 + w * .35, mixc("#38485c", "#6c8494", r.random())); p.line([(x + 1, 91 - w * .3), (x + w - 2, 91 - w * .3)], "#a4bccc")
        self.pier(p)

    def head_(self, p):
        """The headland and its lighthouse."""
        x = np.arange(576)
        top = 92 - 17 * smooth(-10, 40, x) * (1 - smooth(74, 112, x)) + ridge(17, 0, (40, 1.5))
        ground(p, np.where(x < 114, top, 99), "#2c4450", "#64886c", 17, "#a0c090", lit=.5, sun=1)
        self.cottage = (24, 78)
        a, b = self.cottage
        plaster(p, a, b - 8, a + 17, b, 8, .74); self.slope(p, a, a + 17, b - 15, b - 8, TILE, 4, .4, 2, 4, 3, 0, .8); p.rect(a + 3, b - 6, a + 6, b - 3, GLOW[1], .9); p.rect(a + 11, b - 6, a + 13, b, WOOD[1])
        self.smokes = ((a + 14, b - 18),); p.rect(a + 13, b - 18, a + 15, b - 13, STONE[2])
        x, g, t = 62, 78, 33
        for y in range(t + 9, g + 1):  # white and red bands
            k = (y - t) / (g - t)
            hw = 4.2 + 2.8 * k
            for i in range(-int(hw), int(hw) + 1):
                u = (i + hw) / (2 * hw)
                band = int((y - t - 9) / 9) % 2
                p.dot(x + i, y, pick(RED if band else MARBLE, (1.0 if band else 1.4) + 2.2 * u - (y % 4 == 0) * .5), 0, .6)
        p.rect(x - 7, t + 8, x + 7, t + 9, IRON[2]); p.line([(x - 7, t + 5), (x + 7, t + 5)], IRON[3])
        for i in range(-7, 8, 2):
            p.line([(x + i, t + 5), (x + i, t + 8)], IRON[3])
        p.rect(x - 3, t, x + 3, t + 7, "#fff0b0", 1); p.rect(x - 1, t, x + 1, t + 7, "#ffffff", 1)
        for i in (-4, 4):
            p.line([(x + i, t), (x + i, t + 7)], IRON[1])
        p.poly([(x - 5, t), (x, t - 6), (x + 5, t)], RED[2]); p.line([(x, t - 6), (x + 5, t)], RED[3]); p.line([(x, t - 9), (x, t - 6)], IRON[3])
        for y in (52, 64):
            p.rect(x - 1, y, x, y + 3, "#ffd488", .8)
        p.rect(x - 2, g - 7, x + 2, g, WOOD[1])

    def pier(self, p):
        r = random.Random(12)
        X, Y = V.X, V.Y
        for x in range(170, W, 30):  # far posts, near posts
            p.rect(x + 9, 118, x + 11, 136, "#28283c", 0, .5)
        q = np.floor((X - 160 + (Y - 107) * .5 * ((X - 216) / 216)) / 6)  # planks laid across
        i = (X - 160 + (Y - 107) * .5 * ((X - 216) / 216)) - q * 6
        v = 1.9 + 1.6 * h2(q, 1, 3) - 1.9 * (i < 1) - .7 * (h2(np.floor(X), np.floor(Y / 3), 5) < .16) + .4 * (Y < 108)
        p.paste((X >= 158) & (Y >= 107) & (Y <= 116), shaded(BOARD, v), 0, 1)
        for x in range(158, W):
            for y in range(117, 122):
                p.dot(x, y, pick(WOOD, 3.4 if y == 117 else .4 if y == 121 else 1.9 - (h2(x // 5, y, 4) < .25)))
        for x in range(164, W, 6):
            p.dot(x, 109, IRON[1]); p.dot(x + 1, 115, IRON[1])
        for x in range(166, W, 30):  # the piles, weed and barnacles at the water
            for y in range(118, H):
                for i in range(6):
                    v = 1.0 + 2.4 * i / 5 - (y % 7 == 0) * .4
                    col = pick(WOOD, v) if y < 134 else mixc(pick(WOOD, v), "#2c5c50", .55)
                    p.dot(x + i, y, sh(col, 1 if y < 137 else .62))
            p.rect(x - 1, 121, x + 6, 122, IRON[2]); p.line([(x - 1, 138), (x + 6, 138)], "#a0c8dc")
        self.lamppost(p, 176, 110, 34, 1.0, .2)
        # bollards, ropes, a gull asleep
        for x in (163, 290):
            p.rect(x - 2, 101, x + 3, 109, WOOD[2]); p.line([(x + 3, 101), (x + 3, 109)], WOOD[4]); p.rect(x - 3, 100, x + 4, 101, WOOD[3]); p.line([(x - 3, 100), (x + 4, 100)], WOOD[4])
            for y in (103, 105):
                p.line([(x - 3, y), (x + 4, y)], "#d8bc88"); p.line([(x - 3, y + 1), (x + 4, y + 1)], "#8c6c48")
                # the net rack: a net hung to dry, corks along its edge
        beam(p, 218, 82, 218, 110, 3); beam(p, 262, 82, 262, 110, 3); beam(p, 214, 82, 266, 82, 3)
        for x in range(220, 261):
            sag = 4 * math.sin((x - 220) / 40 * math.pi * 3) ** 2
            for y in range(84, int(103 + sag)):
                if (x + y) % 4 == 0 or (x - y) % 4 == 0:
                    p.dot(x, y, "#c0b48c" if (x // 6 + y // 5) % 3 else "#8c8868")
            if x % 5 == 0:
                p.rect(x, 103 + sag, x + 1, 104 + sag, "#e06848")
        # what the boats brought in
        self.crate(p, 300, 111, 13, 0); self.crate(p, 317, 111, 11, 1); self.crate(p, 304, 98, 9, 1)
        for i, (x, y) in enumerate(((318, 98), (322, 98), (326, 98), (320, 97), (324, 97))):  # fish on ice
            p.ell(x, y - 1, x + 4, y + 1, ("#a8c8e0", "#7ca0c8")[i % 2]); p.dot(x, y, "#1c2440"); p.poly([(x + 4, y), (x + 6, y - 2), (x + 6, y + 1)], "#7ca0c8")
        self.barrel(p, 273, 111, .74)
        x, y = 204, 111  # lobster pots
        for z, hh in ((0, 0), (3, 8)):
            for j in range(8):
                hw = 6 * math.sqrt(max(0, 1 - (j / 9 - .1) ** 2 * .2))
                for i in range(-6, 7):
                    if (i + j) % 3 == 0 or j in (0, 7) or abs(i) == 6:
                        p.dot(x + z + i, y - j - hh, WOOD[4 if j == 7 else 3])
        # the harbour master's hut at the far end
        x0, x1, g = 372, 424, 110
        self.boards(p, x0, 74, x1, g, ramp("1c3040 2c4c60 40708a 6498ac 98c4cc"), 5, 8, flat=True)
        for x in (x0, x1):
            beam(p, x, 73, x, g, 3)
        self.stack(p, 408, 50, 62, 6, STONE, 1)
        self.slope(p, x0, x1, 60, 74, SLATE, 11, .4, 4, 5, 3, .1)
        self.sash(p, 380, 82, 12, 11, True, 0, WOOD, (3, 2))
        self.door(p, 409, g, 6, 24, "#8c4438", False, WOOD)
        self.hanglamp(p, 399, 80, -1, .7, .8)
        p.ell(377, 98, 387, 108, "#f0ece0"); p.ell(380, 101, 384, 105, ramp("1c3040 2c4c60")[1])  # a lifebelt
        for a in ((377, 102), (386, 102), (381, 98), (381, 107)):
            p.rect(a[0], a[1], a[0] + 1, a[1] + 1, "#d84c40")
        p.rect(361, 106, 370, 110, "#c83c38"); p.line([(361, 106), (370, 106)], "#f07c68"); p.line([(361, 108), (370, 108)], "#8c2430"); p.rect(364, 104, 367, 105, IRON[3]); p.rect(365, 108, 366, 109, GOLD[3])  # the tackle box
        self.crate(p, 346, 111, 8, 0)

    def move(self, p, t):
        self.boat(p, t)
        self.angler(p, t)
        x, y = 291, 100  # the gull on the bollard, head under its wing; it looks up once
        up = .55 < t < .72
        p.ell(x - 5, y - 6, x + 4, y - 1, "#f0f0f8"); p.poly([(x - 2, y - 5), (x + 7, y - 2), (x - 1, y - 2)], "#9ca4c0"); p.dot(x + 7, y - 2, "#2c2c40"); p.line([(x, y - 1), (x, y)], "#e89848")
        if up:
            p.ell(x - 6, y - 10, x - 2, y - 5, "#f8f8ff"); p.line([(x - 8, y - 7), (x - 6, y - 7)], "#f0a840"); p.dot(x - 5, y - 8, "#1c1c30")
        else:
            p.ell(x - 5, y - 8, x - 1, y - 4, "#f8f8ff"); p.dot(x - 3, y - 6, "#7c84a0")

    def boat(self, p, t):
        b, a = 1.4 * sin(t), .035 * sin(t + .2)
        x0, y0 = 92, 124 + b
        at = lambda x, y: (x0 + x - y * a * 0 + y * a, y0 + y + x * a)
        dot = lambda x, y, col, em=0: p.dot(*at(x, y), col, em)
        for x in range(-31, 32):  # the hull, plank by plank
            top = -7 - 5.0 * (abs(x) / 31) ** 2.2 - (3 if x > 24 else 0) * (x - 24) / 8
            foot = 9 * math.sqrt(max(0, 1 - (abs(x + 1) / 33) ** 2.6))
            for y in range(int(top), int(foot) + 1):
                j = (y - top) / max(1, foot - top)
                col = pick(RED, 2.3 - 1.4 * j - (int(j * 5 + .2) != int(j * 5 - .1)) * .8) if j > .30 else pick(MARBLE, 3.2 - j * 3) if j > .10 else pick(WOOD, 4)
                if y > 5:
                    col = mixc(col, "#1c4054", .5)
                dot(x, y, col)
        for x in range(-26, 24):  # the well, thwarts, a coil, a basket
            dot(x, -8 - 3.0 * (abs(x) / 31) ** 2, WOOD[1])
        for x in range(8, 17):
            for y in range(-14, -7):
                dot(x, y, WHEAT[2 if (x + y) % 2 else 1] if y > -14 else WHEAT[4])
        for y in range(-62, -7):  # mast, boom, stays
            dot(-3, y, WOOD[4]); dot(-2, y, WOOD[2])
        for x in range(-2, 28):
            dot(x, -15 - x * .10, WOOD[3])
        for i in range(60):
            q = i / 59
            dot(-3 + 33 * q, -61 + 50 * q, "#7c6c60") if i % 2 else dot(-3 - 26 * q, -61 + 52 * q, "#7c6c60")
        belly = 3.2 + 1.2 * sin(t + .3)
        for y in range(-57, -17):  # the sail, patched
            q = (y + 57) / 40
            w = 26 * q ** .8
            for x in range(int(w) + 1):
                u = x / max(1, w)
                v = 3.3 - 1.2 * u + .7 * math.sin(u * 5 + q * 2 + sin(t)) - (int(y) % 10 == 0) * .8
                dx = belly * math.sin(u * math.pi) * q
                patch = 7 < x < 14 and -31 < y < -24
                dot(x + dx, y + u * 2, pick(ramp("5c5064 8c7c84 bcaaa0 e0d0b8 f8ecd0"), v) if not patch else pick(ramp("6c3430 a05444 cc7c60"), v - 1))
        pen = at(-3, -62)
        self.pennant(p, pen[0], pen[1] - 1, t, BLUE, 10, 4, .3, 1)
        lx, ly = at(-29, -20)
        p.line([at(-29, -21), at(-29, -11)], WOOD[2]); p.rect(lx - 1, ly - 2, lx + 1, ly + 2, "#ffcc68", .95); p.dot(lx, ly, "#fffce8", 1); p.line([(lx - 1, ly - 3), (lx + 1, ly - 3)], IRON[2])
        self.boatlamp = (lx, ly)
        for i in range(47):  # the mooring line
            u = i / 46
            hx, hy = at(31, -14)
            p.dot(hx + (163 - hx) * u, hy + (104 - hy) * u + 7 * u * (1 - u), "#d8bc88" if i % 3 else "#8c6c48")

    def angler(self, p, t):
        """Asleep on a crate with his line in the water; now and then something tugs it."""
        x, y = 350, 103
        nod = .8 + .8 * sin(t)
        tug = .62 < t < .70
        p.poly([(x - 1, y), (x + 8, y), (x + 7, y - 10 + nod * .4), (x + 1, y - 11 + nod * .4)], "#3c6c8c"); p.line([(x + 7, y - 10), (x + 8, y)], "#6ca4c0"); p.line([(x + 1, y - 10), (x - 1, y)], "#28485c")
        p.line([(x, y), (x - 6, y + 1), (x - 7, y + 7)], "#4c4058", w=2); p.rect(x - 10, y + 6, x - 7, y + 7, "#2c2030")
        hy = y - 17 + nod
        p.ell(x - 2, hy, x + 5, hy + 7, "#e0b088"); p.rect(x - 2, hy + 4, x + 3, hy + 8, "#d8d4dc"); p.rect(x - 4, hy + 1, x + 6, hy + 2, "#e8c868"); p.rect(x - 1, hy - 2, x + 5, hy, "#d8b050"); p.line([(x - 1, hy + 4), (x, hy + 4)], "#5c3428")
        p.line([(x + 1, y - 7), (x - 6, y - 5)], "#5890ac", w=2); p.dot(x - 7, y - 5, "#e0b088")
        tx, ty = x - 30, y - 24 + (5 if tug else 0)
        p.line([(x - 5, y - 5), (x - 18, y - 16 + tug), (tx, ty)], "#b88850")
        self.line_ = (tx, ty, 124 + (3 if tug else 0))

    def glow(self, t):
        x, y = self.boatlamp
        return [(x, y, 44, 38, LAMP, 1.1, .12), (62, 37, 22, 20, (1, .9, .65), .8, .34)]

    def ripple(self, rgb, t):
        X, Y = V.X, V.Y
        dep = Y - 92
        for x, w, col, a, y0 in ((300, 7 + dep * .42, "#e8f4ff", .95, 92), (176, 4 + dep * .10, "#ffb450", .80, 118), (62, 3 + dep * .12, "#ffe8a8", .45, 92), (63, 3 + dep * .06, "#ffb850", .6, 126), (392, 5, "#ffb450", .35, 122)):
            k = dexp(-((X - x - 2 * dsin(Y * .8 + TAU * t)) / np.maximum(w, 1)) ** 2) * a * (Y > y0) * (.42 + .58 * (dsin(Y * 2.3 - TAU * t * 2 + X * .22) > -.1))
            rgb = rgb + (arr(col) - rgb) * k[..., None]
        under = (X > 158) & (Y > 121)
        rgb = np.where(under[..., None], rgb * (.52 + .20 * smooth(121, 150, Y))[..., None], rgb)
        sh_ = dexp(-(((X - 92) / 27) ** 2) ** 2) * (Y > 128) * smooth(152, 128, Y) * .62  # under the boat
        return rgb * (1 - sh_)[..., None]

    def breath(self, rgb, L, t):
        a = TAU * t  # the beam, sweeping the bay: long when it points along the picture
        cs, sn = math.cos(a), math.sin(a)
        dx, dy = V.X - 62, (V.Y - 37)
        for s in (1, -1):
            along = dx * s
            reach = 60 + 330 * abs(cs)
            half = 1.5 + np.maximum(along, 0) * .085
            facing = max(0.0, s * cs)
            k = np.clip(1 - np.abs(dy + along * .012) / half, 0, 1) * (along > 2) * np.clip(1 - along / reach, 0, 1) * facing
            rgb = rgb + arr("#ffeebc") * (k * .62)[..., None]
        near = max(0.0, sn) ** 6  # and it looks straight at you once
        q = np.sqrt(dx * dx + dy * dy)
        return mist(rgb + arr("#fff4c8") * (np.clip(1 - q / 46, 0, 1) ** 2 * near * .9)[..., None], L, t, 51, "#a8d0dc", 92, 5, .36, 34, 8)

    def spark(self, d, t):
        x, y, w = self.line_
        for yy in range(int(y), int(w)):
            if yy % 2:
                d.point((x, yy), fill=(200, 216, 236))
        q = (t * 2) % 1
        d.arc([x - 2 - q * 7, w - 1 - q * 2, x + 2 + q * 7, w + 1 + q * 2], 0, 360, fill=(140, 190, 220) if q < .7 else (70, 110, 150))
        self.moths(d, t, 176, 81)
        self.bats(d, t, 236, 26, 130, 2)


class Guardhouse(Place):
    """The city gate: a stone gatehouse with its portcullis down, torches either side, banners on the walls. A guard paces
    before it, another warms his hands at the brazier, and a third nods in the lit window of the guardroom."""
    moon, far, B = (352, 26, 10), 112, 126
    skyc = ("#160f42", "#2c1f6c", "#54409c", "#8c6cb8", "#c890b0")
    cloud = ("#443484", "#b8a0e4", .50, .62)
    puddles = ((74, 139, 30, 3.4), (250, 143, 38, 3.6), (376, 137, 22, 2.6))
    low = ("#9080c0", .15)

    def paint(self, p):
        g = self.B
        for i, (x, h, w) in enumerate(((2, 44, 26), (30, 56, 20), (322, 40, 24), (344, 54, 22), (366, 44, 26), (392, 60, 20), (412, 46, 24))):  # the city beyond the wall
            p.rect(x, g - h, x + w, g, mixc("#4c4488", "#6454a0", i % 3 / 2), 0, .06); p.poly([(x - 2, g - h), (x + w / 2, g - h - 13), (x + w + 2, g - h)], "#3c3474", 0, .06)
            for a in range(x + 4, x + w - 3, 6):
                for b in range(g - h + 5, g - 30, 8):
                    if h2(a, b, 5) < .5:
                        p.rect(a, b, a + 1, b + 2, "#ffd080", .85, .06)
        p.rect(332, 44, 343, g, "#54488c", 0, .06); p.poly([(330, 44), (337.5, 22), (345, 44)], "#3c3474", 0, .06); p.ell(334, 50, 341, 57, "#ffe8a8", .9, .06); p.line([(337, 51), (337, 54), (339, 55)], "#3c2c50")
        # the curtain wall running off both ways, a walk along its top
        for a, b in ((-4, 122), (308, 436)):
            self.wall(p, a, 78, b, g, GREY, 21 + a, 11, 6, eave=.2, lit=.82)
            self.course(p, a, b, 80, GREY, 2, .9); self.merlons(p, a + 2, b, 78, 8, 6, 7, GREY, .85)
        for x in (324, 398):
            p.rect(x, 96, x + 2, 108, "#181430"); p.line([(x + 3, 96), (x + 3, 108)], GREY[4])
        # two towers and the gate between them
        for x0, x1 in ((122, 160), (272, 310)):
            self.rounded(p, x0, x1, 34, g, GREY, x0, 8, 6, 1.06, 3)
            p.rect(x0 - 3, 30, x1 + 3, 34, GREY[2]); self.course(p, x0 - 3, x1 + 3, 30, GREY)
            for x in range(x0 - 2, x1 + 2, 5):
                p.rect(x, 34, x + 2, 37, GREY[2]); p.rect(x, 38, x + 1, 38, GREY[1]); p.line([(x, 34), (x, 37)], GREY[3])
            self.merlons(p, x0 - 3, x1 + 3, 30, 7, 5, 8, GREY)
            self.course(p, x0 - 1, x1 + 1, 92, GREY)
            m = (x0 + x1) // 2
            self.sash(p, m - 5, 46, 10, 13, True, 5, GREY, (2, 3), k=1.05)
            for y in (104,):
                p.rect(m - 1, y, m, y + 12, "#141028"); p.rect(m - 3, y + 4, m + 2, y + 5, "#141028"); p.line([(m + 1, y), (m + 1, y + 3)], GREY[4])
        self.wall(p, 160, 42, 272, g, GREY, 23, 11, 6, lit=1.0)
        self.course(p, 158, 274, 44, GREY, 3)
        for x in range(162, 272, 7):
            p.rect(x, 47, x + 2, 50, GREY[2]); p.line([(x, 47), (x, 50)], GREY[3]); p.dot(x + 1, 51, GREY[0])
        self.merlons(p, 161, 270, 42, 9, 6, 8, GREY)
        self.arch(p, 216, g, 30, 64)
        for x in (180, 252):  # murder holes over the arch
            p.rect(x - 1, 58, x + 1, 64, "#141028"); p.line([(x + 2, 58), (x + 2, 64)], GREY[4])
        # the city's arms over the gate
        dots(p, 208, 47, ["ggggggggggggggggg", "grrrrrrrgbbbbbbbg", "grrryrrrgbbwwwbbg", "gryyyyyrgbwbbbwbg", "grrryrrrgbbwwwbbg", "grrryrrrgbbbwbbbg", ".grrrrrrgbbbwbbg.", ".gggggggggggggggg", ".gbbbbbbgrrrrrrg.", "..gbwwwbgryyyrg..", "...gbbbbgrrrrg...", "....ggbbgrrgg....", "......ggggg......"], {"g": GOLD[3], "r": RED[2], "b": BLUE[2], "y": GOLD[4], "w": "#e8ecff"})
        self.torch(p, 172, 84, .1, 1.1); self.torch(p, 260, 84, .6, 1.1)
        # the guardroom, leaning on the wall
        x0, x1 = 18, 104
        self.wall(p, x0, 92, x1, g, STONE, 31, 9, 5, lit=1.0)
        self.corner(p, x0, 92, g, True, STONE); self.corner(p, x1, 92, g, False, STONE)
        self.slope(p, x0, x1, 70, 92, SLATE, 33, .55, 4, 6, 4, .12)
        self.stack(p, 82, 56, 74, 8, STONE, 1)
        self.sash(p, 32, 101, 16, 12, True, 0, STONE, (3, 2), cur=False)
        p.ell(36, 105, 42, 113, "#8c4c2c", .5); p.rect(36, 104, 42, 106, "#5c5870", .4); p.rect(35, 109, 43, 112, RED[1], .4)  # a guard asleep at the table
        self.door(p, 68, g, 7, 27, "#6c4430", True, STONE, studs=True)
        self.hanglamp(p, 82, 100, 1, .4, .9)
        # the weapon rack
        beam(p, 106, 101, 106, g, 2); beam(p, 125, 101, 125, g, 2); beam(p, 105, 105, 126, 105, 2); beam(p, 105, 119, 126, 119, 2)
        for i, x in enumerate((108, 112, 116, 120, 123)):
            p.line([(x, 92), (x, 123)], WOOD[4]); p.line([(x + 1, 92), (x + 1, 123)], WOOD[2])
            if i % 2:  # halberds and spears
                p.poly([(x - 3, 91), (x, 88), (x, 95), (x - 3, 95)], "#8c94b4"); p.poly([(x, 92), (x, 82), (x + 1, 92)], "#a8b0cc"); p.line([(x + 1, 90), (x + 4, 92)], "#8c94b4")
            else:
                p.poly([(x - 1, 92), (x + .5, 83), (x + 2, 92)], "#9ca4c4"); p.line([(x - 1, 93), (x + 2, 93)], RED[2])
        for x, cols in ((14, RED), (6, BLUE)):  # shields propped on the wall
            p.ell(x - 7, g - 13, x + 5, g, IRON[3]); p.ell(x - 6, g - 12, x + 4, g - 1, cols[2]); p.ell(x - 6, g - 12, x + 1, g - 5, cols[3]); p.ell(x - 3, g - 8, x + 1, g - 4, GOLD[3])
        self.cobbles(p)
        self.brazier(p, 366, 132, 1.25, .3)
        self.barrel(p, 414, 128, .85); self.barrel(p, 398, 127, .75); self.crate(p, 316, 127, 12, 0); self.crate(p, 320, 111, 8, 1)
        self.tufts(p, 46, g + 1, g + 3, 6, lambda x, y: 160 < x < 272 or 58 < x < 80, (2, 4))

    def arch(self, p, m, g, hw, h):
        """The gate: a deep arch of dressed stones, the dark passage, the far end's lamp, the portcullis."""
        top = g - h
        for a in range(-hw - 8, hw + 9):
            for y in range(top - 8, g + 1):
                yy = min(0, y - (top + hw))
                d = math.sqrt(a * a + yy * yy)
                if d <= hw:
                    q = math.sqrt((a / 13) ** 2 + ((y - g + 16) / 26) ** 2)
                    p.dot(m + a, y, mixc("#5c3c4c", "#110d24", min(1, q)))
                elif d <= hw + 8:
                    an = math.atan2(-yy, a) * (hw + 4) / 8 if yy < 0 else y / 7
                    f = an - math.floor(an)
                    v = 0 if f < .13 or d > hw + 7.3 else 4 if d > hw + 6.2 and a > 0 else 2.6 + .9 * h2(math.floor(an), a > 0, 3) + (.5 if a > 0 else -.3)
                    p.dot(m + a, y, pick(STONE, v))
                    if d < hw + 2:
                        p.dot(m + a, y, GREY[0 if a > 0 else 1])
        p.rect(m - 2, g - 20, m + 2, g - 14, "#ffb850", .9); p.rect(m - 1, g - 19, m + 1, g - 15, "#fff0b8", 1); self.light(m, g - 16, 30, 26, LAMP, .8, .08, .9)
        for a in range(-hw + 3, hw, 7):  # the portcullis
            y0 = top + hw - math.sqrt(max(0, hw * hw - a * a))
            for y in range(int(y0), g - 1):
                p.dot(m + a, y, IRON[4 if (y - top) % 9 == 1 else 3]); p.dot(m + a + 1, y, IRON[1])
            p.poly([(m + a - 1, g - 2), (m + a + 2, g - 2), (m + a + .5, g + 1)], "#c4c8e0")
        for y in range(top + 5, g - 3, 9):
            z = int(math.sqrt(max(0, hw * hw - min(0, y - top - hw) ** 2)))
            p.line([(m - z, y), (m + z, y)], IRON[3]); p.line([(m - z, y + 1), (m + z, y + 1)], IRON[1])

    def move(self, p, t):
        self.drape(p, 137, 63, 9, 27, t, RED, .1, "sword"); self.drape(p, 287, 63, 9, 27, t, RED, .5, "sword")
        self.pennant(p, 141, 8, t, RED, 17, 8, .0, 1, True, 1.0, 15); self.pennant(p, 291, 8, t, RED, 17, 8, .4, 1, True, 1.0, 15)
        k = t * 2 if t < .5 else 2 - t * 2   # there and back
        hold = lambda q: min(1, max(0, (q - .06) / .88))
        x = 176 + 88 * hold(k)
        self.guard(p, x, 136, t, 1 if t < .5 else -1, .06 < k < .94, RED, True, False, True, 1.0, 10)
        self.guard(p, 388, 134, t, -1, False, BLUE, False)
        r = 1 if sin(t * 3) > 0 else 0  # hands to the fire
        p.line([(385, 122), (380, 121 - r)], BLUE[3], w=2); p.rect(378, 120 - r, 380, 121 - r, "#ecc098")

    def streaks(self):
        return ((172, 7, "#ff9440", .16), (260, 7, "#ff9440", .16), (366, 9, "#ff8c38", .22), (89, 6, "#ffb050", .14), (352, 12, "#a0b0ff", .10))

    def spark(self, d, t):
        sparks(d, 366, 112, t, 16, 13, 34, [(255, 214, 120), (255, 140, 56), (220, 80, 40)])
        self.bats(d, t, 250, 16, 120, 3); self.moths(d, t, 89, 107)


class Market(Place):
    """The market square on a warm night: striped stalls between tall townhouses, the columned counting house with a
    strongbox on its steps, lanterns swaying over the fountain, a merchant counting and a cat after the fish."""
    moon, far, B = (356, 22, 9), 104, 124
    skyc = ("#1c1248", "#3c2474", "#74449c", "#b86ca4", "#f0a098")
    cloud = ("#50307c", "#d898c4", .50, .60)
    puddles = ((96, 139, 26, 3), (300, 142, 40, 3.6))
    low, rim = ("#b080b0", .12), "#c8b8ff"

    def paint(self, p):
        g = self.B
        for i, (x, h) in enumerate(((-6, 84), (62, 92), (150, 88), (300, 90), (372, 96))):  # roofs behind
            p.poly([(x, g - h + 14), (x + 26, g - h - 6), (x + 54, g - h + 14)], "#54387c", 0, .06); p.rect(x + 2, g - h + 14, x + 52, g, "#5c4084", 0, .06)
        x = 112  # the bell tower
        p.rect(x, 26, x + 13, g, "#6c4c90", 0, .08); p.rect(x + 9, 26, x + 13, g, "#8460a4", 0, .08); p.poly([(x - 2, 26), (x + 6.5, 4), (x + 15, 26)], "#4c3074", 0, .08); p.rect(x + 3, 31, x + 9, 40, "#ffd890", .8, .08); p.poly([(x + 4, 38), (x + 6, 33), (x + 8, 38)], "#8c5c2c", .3)
        self.houses(p, g)
        self.hall(p, 196, 296, g)
        self.cobbles(p)
        self.stall(p, 12, 60, g, RED, 0); self.stall(p, 106, 154, g, BLUE, 1); self.stall(p, 322, 370, g, ramp("6c4418 b07820 e8b030 fcdc70"), 2)
        self.fountain(p, 182, 135)
        self.crate(p, 66, 128, 10, 0); self.sack(p, 86, 129, .55); self.sack(p, 94, 130, .5); self.barrel(p, 312, 128, .7); self.crate(p, 376, 128, 11, 1); self.barrel(p, 398, 129, .75)
        # the strongbox on the counting house steps
        x, y = 262, 121
        p.rect(x, y - 9, x + 16, y, WOOD[2]); p.rect(x, y - 13, x + 16, y - 9, WOOD[3]); p.line([(x + 1, y - 14), (x + 15, y - 14)], WOOD[4])
        for a in (x, x + 7, x + 8, x + 16):
            p.line([(a, y - 13), (a, y)], GOLD[3 if a != x + 8 else 2])
        p.line([(x, y - 9), (x + 16, y - 9)], GOLD[2]); p.line([(x, y), (x + 16, y)], GOLD[2]); p.rect(x + 6, y - 10, x + 9, y - 6, GOLD[4]); p.dot(x + 7, y - 8, "#2c1c20"); p.dot(x + 8, y - 8, "#2c1c20")

    def houses(self, p, g):
        specs = ((-6, 54, 58, "plum", 3, 0), (56, 110, 46, "ochre", 3, 1), (112, 192, 62, "rose", 2, 2), (300, 366, 52, "teal", 3, 3), (368, 440, 66, "plum", 2, 4))
        tint = {"plum": (.92, .80, 1.10), "ochre": (1.12, .96, .72), "rose": (1.10, .80, .82), "teal": (.74, 1.0, 1.04)}
        for x0, x1, ev, c_, floors, i in specs:
            q = P()
            if i in (1, 3):
                self.wall(q, x0, ev, x1, g, BRICK2 if i == 1 else BRICK, 40 + i, 7, 4)
                self.corner(q, x0, ev, g, True); self.corner(q, x1, ev, g, False)
            else:
                plaster(q, x0, ev, x1, g, 40 + i, .92, 8)
                for x in range(x0, x1 + 1, max(1, (x1 - x0) // 4)):
                    beam(q, x, ev, x, g, 3)
                for f in range(1, floors + 1):
                    y = ev + (g - ev) * f // (floors + 0)
                    if y < g - 4:
                        beam(q, x0, y, x1, y, 3)
                w = (x1 - x0) // 4
                for f in range(floors):
                    y0, y1 = ev + (g - ev) * f // floors, ev + (g - ev) * (f + 1) // floors
                    beam(q, x0 + 2, y1 - 2, x0 + w - 1, y0 + 4, 2); beam(q, x1 - 2, y1 - 2, x1 - w + 1, y0 + 4, 2)
            self.lay_(p, q, tint[c_] if i not in (1, 3) else (1, 1, 1))
            n, ww = (2 if x1 - x0 < 60 else 3), 9
            fh = (g - ev) // floors
            for f in range(floors):
                y = ev + fh * f + max(5, fh // 2 - 7)
                if y > g - 30:
                    continue
                for a in range(n):
                    x = x0 + (x1 - x0) * (2 * a + 1) // (2 * n) - ww // 2
                    self.window(p, x, y, ww, 11, h2(x, y, 6) < .72, ("#5c8c84", "#a04c44", "#5470a8", "#b8843c", "#6c8c50")[i], f == floors - 1 or h2(x, y, 8) < .4, True)
            if i in (0, 2, 4):
                self.slope(p, x0, x1, ev - 22, ev, TILE if i != 4 else SLATE, 50 + i, .35, 4, 6, 4, .07)
                for a in ((x0 + x1) // 2,):  # a dormer
                    plaster(p, a - 6, ev - 14, a + 6, ev - 3, 5, .9, 6); self.sash(p, a - 3, ev - 12, 6, 7, i != 0, 0, WOOD, (2, 2), sill=False); self.gable(p, a - 6, a + 6, ev - 22, ev - 12, TILE if i != 4 else SLATE, 2, 3)
            else:
                pk = ev - 26
                inside = (np.abs(V.X - (x0 + x1) / 2) < (V.Y - pk) / 26 * ((x1 - x0) / 2 + 1))
                self.wall(p, x0, pk, x1, ev, BRICK2 if i == 1 else BRICK, 40 + i, 7, 4, clip=inside, eave=0, foot=0)
                self.gable(p, x0, x1, pk, ev, SLATE, 3, 4)
                m = (x0 + x1) // 2
                self.sash(p, m - 4, ev - 14, 8, 10, True, 4, STONE, (2, 2))
                self.course(p, x0, x1, ev, STONE)
        self.stack(p, 18, 26, 40, 8); self.stack(p, 164, 32, 46, 9, BRICK2); self.stack(p, 398, 34, 48, 9)
        # signs: a loaf, a boot, a goblet
        for x, y, k in ((82, 88, 0), (318, 84, 1)):
            p.line([(x, y - 8), (x + 13, y - 8)], IRON[3]); p.rect(x + 3, y - 5, x + 12, y + 4, WOOD[2]); p.rect(x + 4, y - 4, x + 11, y + 3, WOOD[4]); p.line([(x + 4, y - 8), (x + 4, y - 5)], IRON[2]); p.line([(x + 11, y - 8), (x + 11, y - 5)], IRON[2])
            dots(p, x + 5, y - 3, ["..rr..", ".rwrr.", "rrwrrr", ".rrrr."] if k == 0 else ["yyyyy", ".yyy.", "..y..", ".yyy."], {"r": "#a85c28", "w": "#f0c890", "y": "#c88c1c"})

    def lay_(self, p, q, tint):
        m = (np.asarray(q.ca) > 0) | (np.asarray(q.em) > 0)
        p.paste(m, np.asarray(q.img).astype(np.float64) * np.array(tint), 0, 1)

    def hall(self, p, x0, x1, g):
        """The counting house: six columns, a pediment with scales in gold, light behind the columns."""
        self.wall(p, x0 + 3, 58, x1 - 3, g - 6, MARBLE, 61, 12, 7, lit=.62)
        for i in range(5):
            a = x0 + 8 + i * 19
            if i != 2:
                self.sash(p, a, 72, 9, 26, True, 4, MARBLE, (2, 5), k=.8, cur=False)
        self.door(p, 246, g - 6, 8, 38, "#8c5c2c", True, MARBLE, studs=True)
        self.light(246, 92, 60, 34, WARM, .9, .05)
        for i in range(6):
            self.column(p, x0 + 1 + i * 18 + (i > 2) * 1, 60, g - 9, 7)
        p.rect(x0 - 3, 49, x1 + 3, 57, MARBLE[3]); p.line([(x0 - 3, 49), (x1 + 3, 49)], MARBLE[4]); p.line([(x0 - 3, 57), (x1 + 3, 57)], MARBLE[0])
        for x in range(x0, x1 + 1, 7):
            p.rect(x, 52, x + 2, 55, MARBLE[1]); p.line([(x + 3, 52), (x + 3, 55)], MARBLE[4])
        pk, m = 22, (x0 + x1) / 2
        inside = np.abs(V.X - m) < (V.Y - pk) / 27 * 56
        self.wall(p, x0 - 6, pk, x1 + 6, 49, MARBLE, 62, 14, 7, clip=inside, eave=0, foot=0, lit=.86)
        self.gable(p, x0, x1, pk - 2, 48, MARBLE, 7, 5)
        p.rect(x0 - 7, 46, x1 + 7, 49, MARBLE[3]); p.line([(x0 - 7, 46), (x1 + 7, 46)], MARBLE[4]); p.line([(x0 - 7, 50), (x1 + 7, 50)], MARBLE[0])
        dots(p, 239, 30, ["......y......", "ggggggyggggggg"[:13], "g.....y.....g", ".g....y....g.", "g.g...y...g.g", "ggg...y...ggg", ".g....y....g.", "......y......", "......y......", "....yyyyy...."], {"g": GOLD[3], "y": GOLD[4]})
        for x in (m, x0 - 5, x1 + 5):
            yy = pk - 4 if x == m else 45
            p.rect(x - 1, yy - 3, x + 1, yy, GOLD[2]); p.ell(x - 2, yy - 8, x + 2, yy - 3, GOLD[3]); p.dot(x + 1, yy - 6, GOLD[4])
        self.steps(p, x0 - 2, x1 + 2, g - 7, 3, 3, 3, MARBLE)

    def stall(self, p, x0, x1, g, cols, kind):
        """A stall: striped awning, wares by lamplight, crates under its board."""
        r = random.Random(kind + 2)
        g += 3
        for x in (x0 + 1, x1 - 2):
            beam(p, x, g - 38, x, g, 2)
        p.rect(x0 + 3, g - 36, x1 - 3, g - 12, "#2c1c2c")
        self.boards(p, x0, g - 12, x1, g, BOARD, 6, 9 + kind)
        p.rect(x0 - 2, g - 14, x1 + 2, g - 12, WOOD[3]); p.line([(x0 - 2, g - 14), (x1 + 2, g - 14)], WOOD[4]); p.line([(x0 - 2, g - 11), (x1 + 2, g - 11)], WOOD[0])
        wares = (("d83c34", "f07050"), ("f0a030", "ffd070"), ("6cb048", "b0e070"), ("a04c9c", "d888d0"))
        if kind != 1:
            for i, x in enumerate(range(x0 + 2, x1 - 7, 11)):  # heaps in trays
                dk, lt = ("#" + v for v in wares[(i + kind) % 4])
                p.rect(x, g - 17, x + 9, g - 14, WOOD[2]); p.line([(x, g - 17), (x + 9, g - 17)], WOOD[4])
                for j in range(3):
                    for a in range(4 - j):
                        z = x + 1 + a * 2 + j
                        p.rect(z, g - 19 - j * 2, z + 1, g - 18 - j * 2, dk); p.dot(z, g - 19 - j * 2, lt)
        else:  # fish on ice, and more hung over it
            p.rect(x0 + 2, g - 17, x1 - 2, g - 14, "#a8c4e0"); p.line([(x0 + 2, g - 17), (x1 - 2, g - 17)], "#e8f8ff")
            for i in range(6):
                x = x0 + 4 + i * 7
                p.ell(x, g - 19, x + 5, g - 16, ("#90b4d4", "#e09880")[i % 3 == 1]); p.dot(x + 1, g - 18, "#1c2440"); p.poly([(x + 5, g - 18), (x + 7, g - 20), (x + 7, g - 16)], "#90b4d4")
        for i, x in enumerate(range(x0 + 6, x1 - 4, 8)):  # hanging: sausages, fish, garlic
            col = ("#a84838", "#90b4d4", "#ece0c8")[kind]
            p.line([(x, g - 33), (x, g - 30)], "#8c7050"); p.ell(x - 1, g - 31, x + 1, g - 27, col); p.dot(x, g - 30, "#fff0e0")
        x = (x0 + x1) // 2 + (6, -8, 8)[kind]
        self.head(p, x, g - 31); self.lamps += [(x, g - 26, 52, 40, LAMP, 1.3, .09, kind * .3), (x, g - 26, 20, 20, LAMP, .5, .15, kind * .3)]
        self.awn = getattr(self, "awn", []) + [(x0 - 5, x1 + 5, g - 48, cols, kind)]

    def fountain(self, p, x, y):
        for a, b, c_, h in ((25, 5.5, 2, 6), ):
            p.ell(x - a, y - b, x + a, y + b, STONE[0]); 
            for j in range(h + 1):
                p.ell(x - a, y - b - j, x + a, y + b - j, STONE[1 + (j > 1) + (j > 4)])
            for i in range(-a, a + 1):
                yy = y + b * math.sqrt(max(0, 1 - (i / a) ** 2))
                if i % 7 == 0:
                    p.line([(x + i, yy - h + 2), (x + i, yy - 1)], STONE[0])
                p.dot(x + i, yy - h, pick(STONE, 3 + i / a))
            p.ell(x - a + 3, y - b - h + 1.5, x + a - 3, y + b - h - 1, "#2c5c98"); p.ell(x - a + 8, y - b - h + 2.5, x + a - 8, y + b - h - 2, "#4888c0")
        for j in range(18):
            w = 3 - (4 < j < 13)
            for i in range(-w, w + 1):
                p.dot(x + i, y - 5 - j, pick(STONE, 2.3 + 1.7 * i / w))
        p.ell(x - 13, y - 26, x + 13, y - 20, STONE[1]); p.ell(x - 13, y - 27, x + 13, y - 22, STONE[3]); p.ell(x - 11, y - 26.5, x + 11, y - 23, "#5c98d0")
        for j in range(8):
            for i in range(-1, 2):
                p.dot(x + i, y - 26 - j, pick(STONE, 2.6 + i))
        p.ell(x - 3, y - 37, x + 3, y - 33, STONE[3]); p.line([(x - 2, y - 37), (x + 2, y - 37)], STONE[4])
        self.basin = (x, y)

    def move(self, p, t):
        for x0, x1, y, cols, k in self.awn:  # the awnings lift in the wind
            n = (x1 - x0) // 6
            for x in range(x0, x1 + 1):
                i = (x - x0) * n // (x1 - x0 + 1)
                pal = cols if i % 2 == 0 else ramp("5c5070 a898b0 e0d4dc fff8f0")
                z = 1.2 * sin(t * 2 - x * .02 + k * .3)
                u = ((x - x0) * n / (x1 - x0 + 1)) % 1
                p.line([(x + (3 if x < (x0 + x1) / 2 else -3) * 0, y), (x, y + 10)], pal[2])
                p.dot(x, y, pal[3]); p.dot(x, y + 1, pal[3] if x % 3 else pal[2]); p.dot(x, y + 9, pal[1])
                low = y + 11 + z + 3.2 * math.sqrt(max(0, 1 - (2 * u - 1) ** 2))
                p.line([(x, y + 10), (x, low)], pal[2 if u < .75 else 1]); p.dot(x, low, pal[1])
        self.merchant(p, t)
        self.guard(p, 408 - 26 * (1 - abs(2 * t - 1)), 139, t, -1 if t < .5 else 1, True, TEAL, False, True, False, 1.0, 8)
        self.puss(p, t)
        # lanterns on a line right across the square
        for a, b, y0, y1 in ((-2, 116, 50, 44), (116, 210, 44, 40), (284, 372, 40, 46), (372, 436, 46, 52)):
            n = b - a
            for i in range(n + 1):
                u = i / n
                p.dot(a + i, y0 + (y1 - y0) * u + 44 * u * (1 - u) + 1.0 * math.sin(math.pi * u) * sin(t + a * .01), "#5c4860")
        self.strung = []
        for i, (x, y) in enumerate(((24, 57), (54, 60), (86, 55), (140, 51), (176, 51), (308, 49), (340, 53), (394, 52), (420, 52))):
            s = 2.2 * sin(t + i * .23)
            col = (("#ff9838", "#ffd880"), ("#f05848", "#ffb098"), ("#ffc848", "#fff4b0"))[i % 3]
            p.line([(x, y), (x + s * .5, y + 4)], "#5c4860"); a, b = x + s, y + 8
            p.ell(a - 3.5, b - 4, a + 3.5, b + 4, col[0], .92); p.ell(a - 1.5, b - 3, a + 1.5, b + 3, col[1], 1); p.line([(a - 2, b - 5), (a + 2, b - 5)], "#5c3428"); p.line([(a - 1, b + 5), (a + 1, b + 5)], "#d89048"); p.line([(a, b + 6), (a, b + 8)], "#d86848")
            self.strung.append((a, b, i))

    def merchant(self, p, t):
        """Behind the red stall, holding a coin up to his lamp."""
        x, y = 27, 112
        up = 2 if sin(t * 2) > .1 else 0
        dots(p, x - 5, y - 18, ["..pppp...", ".pppppp..", ".ppPyPpp.", "..ffeff..", "..fffff..", "..bbbbb..", ".ggbbbgg.", "gggbbgggg", "ggggggggg", "Gggyygggg", "Gggyygggg"], {"p": PLUM[2], "P": PLUM[3], "y": GOLD[3], "f": "#e8b890", "e": "#2c1c28", "b": "#c8c0c8", "g": TEAL[1], "G": TEAL[0]})
        p.line([(x + 3, y - 9), (x + 7, y - 11 - up)], TEAL[2], w=2); p.rect(x + 7, y - 13 - up, x + 8, y - 12 - up, "#e8b890"); p.ell(x + 7, y - 16 - up, x + 9, y - 14 - up, GOLD[4], .5)

    def puss(self, p, t):
        """A cat under the fish stall, a paw up for the counter now and then."""
        x, y = 148, 131
        tail = 2 * sin(t * 2)
        p.line([(x + 4, y - 1), (x + 8, y - 2), (x + 10, y - 5 - tail)], "#3c3450", w=1)
        p.ell(x - 3, y - 7, x + 4, y, "#4c4460"); p.ell(x - 5, y - 11, x + 1, y - 6, "#5c5478"); p.dot(x - 5, y - 12, "#5c5478"); p.dot(x, y - 12, "#5c5478"); p.dot(x - 4, y - 9, "#d8ff78", 1); p.dot(x - 2, y - 9, "#d8ff78", 1)
        up = .3 < t < .42 or .5 < t < .6
        p.line([(x - 3, y - 4), (x - 7, y - 10) if up else (x - 3, y)], "#6c6488", w=2)

    def glow(self, t):
        return [(x, y, 46, 40, LAMP if i % 3 != 1 else (1, .55, .40), .75 + .05 * sin(t * 2 + i * .3), .11) for x, y, i in self.strung]

    def streaks(self):
        return ((44, 9, "#ffa848", .16), (124, 8, "#ffa848", .15), (246, 22, "#ffc878", .10), (354, 8, "#ffa848", .16))

    def spark(self, d, t):
        x, y = self.basin
        for i in range(46):  # the fountain: a plume, and the bowl running over
            q = (t * 4 + i / 46 * 4) % 1
            a = (i * 2.39996) % TAU
            r = q * (6 + (i % 5))
            px, py = x + r * math.cos(a), y - 38 - 34 * q * (1 - q) * (1 + i % 3 * .15) + 12 * q * q
            d.point((px, py), fill=(224, 240, 255) if i % 3 else (150, 196, 244))
        for i, a in enumerate((-13, -10, -6, 6, 10, 13)):
            for j in range(16):
                if (j + int(t * 48) + i * 3) % 4 < 3:
                    d.point((x + a + (1 if a > 0 else -1) * j * .12, y - 22 + j), fill=(188, 220, 255) if (j + int(t * 48)) % 4 else (240, 250, 255))
        for i in range(4):
            q = (t * 4 + i / 4) % 1
            d.ellipse([x - 13 - 7 * q + (i % 2) * 2, y - 7 - q, x + 13 + 7 * q, y - 5 + 2 * q], outline=(150, 200, 244) if q < .7 else (90, 144, 200))
        self.bats(d, t, 300, 12, 90, 2)


class Warehouses(Place):
    """The dock road past midnight, fog over wet stones: two brick warehouses with great doors and lamps, a hoist with its
    hook swinging, crates, a loaded cart, a watchman on his round and a rat along the wall."""
    moon, far, B = (246, 24, 10), 110, 125
    skyc = ("#0e1838", "#1c2f5c", "#3c5884", "#7090ac", "#b0b8bc")
    cloud = ("#344c74", "#a8bcd4", .56, .70)
    puddles = ((60, 141, 30, 3.4), (212, 139, 26, 3), (322, 143, 40, 3.8))
    low, stars_n = ("#a8bcd0", .30), 50

    def paint(self, p):
        g = self.B
        # ships' masts and cranes behind
        for x, h in ((206, 84), (220, 96), (418, 80), (3, 74)):
            p.line([(x, g), (x, g - h)], "#3c5478", 0, .05, 2)
            for k in (.55, .78):
                p.line([(x - 9, g - h * k), (x + 10, g - h * k - 1)], "#3c5478", 0, .05)
            p.line([(x, g - h), (x - 14, g - 30)], "#4c6488", 0, .05); p.line([(x, g - h), (x + 15, g - 30)], "#4c6488", 0, .05)
        for x, w, h in ((190, 24, 46), (212, 24, 40), (404, 30, 44)):
            p.rect(x, g - h, x + w, g, "#4c6488", 0, .06); p.poly([(x - 2, g - h), (x + w / 2, g - h - 10), (x + w + 2, g - h)], "#3c5478", 0, .06)
            for a in range(x + 4, x + w - 3, 7):
                p.rect(a, g - h + 6, a + 1, g - h + 8, "#ffd488", .8, .06)
        self.depot(p, 16, 190, 50, g, 100, 44, BRICK, 71, "VOSS & SONS", RED)
        self.depot(p, 232, 406, 58, g, 324, 39, BRICK2, 72, "HARBOUR Co", TEAL)
        # the hoist
        beam(p, 203, 28, 203, g + 1, 4); beam(p, 200, 28, 229, 28, 4); beam(p, 205, 46, 219, 30, 3); p.rect(199, g - 2, 208, g + 2, STONE[2]); p.line([(199, g - 2), (208, g - 2)], STONE[4]); p.ell(222, 29, 228, 35, IRON[3]); p.ell(224, 31, 226, 33, IRON[1])
        p.rect(201, 96, 206, 104, WOOD[1]); p.ell(207, 97, 212, 103, IRON[3]); p.dot(209, 100, IRON[1]); p.line([(205, 95), (222, 33)], "#c8a878")
        self.cobbles(p)
        self.crate(p, 138, 128, 15, 0); self.crate(p, 156, 129, 13, 1); self.crate(p, 142, 109, 11, 1); self.sack(p, 178, 130, .6); self.barrel(p, 28, 129, .85); self.barrel(p, 44, 130, .8); self.crate(p, 246, 128, 13, 0); self.barrel(p, 270, 129, .75); self.sack(p, 226, 131, .55)
        self.cart(p, 374, 131)
        for x in (60, 128, 290, 358):  # bollards by the doors
            p.rect(x - 2, g - 4, x + 2, g + 5, IRON[1]); p.line([(x + (2 if x < 246 else -2), g - 4), (x + (2 if x < 246 else -2), g + 5)], IRON[3]); p.ell(x - 3, g - 7, x + 3, g - 3, IRON[2])

    def depot(self, p, x0, x1, ev, g, dx, dh, cols, seed, name, paint):
        m = (x0 + x1) // 2
        self.wall(p, x0, ev, x1, g, cols, seed, 8, 4)
        for x in range(x0, x1 + 1, (x1 - x0) // 4):  # brick piers
            self.wall(p, x - 4, ev, x + 4, g, cols, seed + x, 9, 4, lit=1.18, damp=False)
            p.line([(x + 5, ev), (x + 5, g)], cols[0]); p.line([(x + (4 if x < self.moon[0] else -4), ev + 3), (x + (4 if x < self.moon[0] else -4), g)], cols[3]); self.course(p, x - 5, x + 5, g - 7, STONE)
        self.slope(p, x0, x1, ev - 24, ev, SLATE, seed, 1.0, 5, 7, 4, .12)
        for x in (x0 + 46, x1 - 46):  # skylights
            p.rect(x - 8, ev - 17, x + 8, ev - 7, SLATE[0]); p.rect(x - 7, ev - 16, x + 7, ev - 8, "#5c78a8"); p.line([(x - 7, ev - 8), (x + 7, ev - 16)], "#a8c4e8"); p.line([(x - 2, ev - 16), (x - 2, ev - 8)], SLATE[1]); p.line([(x + 3, ev - 16), (x + 3, ev - 8)], SLATE[1])
        self.course(p, x0 - 3, x1 + 3, ev + 2, STONE)
        for x in range(x0 + 2, x1, 5):
            p.rect(x, ev + 5, x + 2, ev + 6, cols[3])
        self.stack(p, x1 - 24 if x0 < 100 else x1 - 34, ev - 34, ev - 16, 9, cols, 2)
        w = (x1 - x0) // 4
        for i in range(4):  # arched windows high up, barred
            x = x0 + w * i + w // 2 - 6
            if abs(x + 6 - dx) < 34:
                continue
            on = (i + seed) % 3 != 0
            self.sash(p, x, ev + 13, 12, 13, on, 5, STONE, (3, 3), cur=False)
        # the name over the doors, on a painted board
        s = 4 * len(name) + 4
        p.rect(dx - s // 2 - 1, ev + 6, dx + s // 2 + 1, ev + 15, WOOD[0]); p.rect(dx - s // 2, ev + 7, dx + s // 2, ev + 14, paint[1]); p.line([(dx - s // 2, ev + 7), (dx + s // 2, ev + 7)], paint[2])
        self.letters(p, dx - s // 2 + 3, ev + 8, name.upper(), "#f0dcb0")
        # the doors
        top = g - dh
        for a in range(-27, 28):
            for y in range(top - 9, g + 1):
                yy = min(0, (y - (top + 7)) * 2.2)
                d = math.sqrt(a * a + yy * yy) if yy < 0 else abs(a)
                if 23 < d <= 27.4:
                    z = (math.atan2(-yy, a) * 6 if yy < 0 else y / 6) % 1
                    p.dot(dx + a, y, STONE[0 if z < .15 else 4 if d > 26 and a > 0 else 3 if a > 0 else 2])
        clip = np.where(V.Y < top + 7, np.sqrt((V.X - dx) ** 2 + ((V.Y - top - 7) * 2.2) ** 2) <= 23.4, np.abs(V.X - dx) <= 23)
        self.boards(p, dx - 23, top - 5, dx + 23, g, ramp("2c1a14 5c361c 94582c c4803c f0b468"), 5, seed, clip=clip)
        p.line([(dx, top - 3), (dx, g)], WOOD[0]); p.line([(dx + 1, top - 3), (dx + 1, g)], WOOD[4])
        for s in (0, 1):
            a = dx - 22 + s * 24
            for q in range(21):
                for j in range(2):
                    p.dot(a + (q if s else 20 - q), top + 13 + q * (dh - 24) / 20 + j, WOOD[4 - 2 * j])
            for y in (top + 10, g - 10):
                p.rect(a, y, a + 20, y + 2, WOOD[3]); p.line([(a, y), (a + 20, y)], WOOD[4]); p.line([(a, y + 3), (a + 20, y + 3)], WOOD[0])
                p.rect(a + (17 if s else 0), y, a + (20 if s else 3), y + 2, IRON[3])
        p.rect(dx - 4, g - 24, dx + 5, g - 23, IRON[4]); p.rect(dx - 2, g - 22, dx + 3, g - 17, GOLD[2]); p.line([(dx - 2, g - 22), (dx + 3, g - 22)], GOLD[4]); p.rect(dx, g - 20, dx + 1, g - 19, "#2c1c1c")
        # the lamp on its arm over the doors
        y = top - 13
        p.line([(dx, y - 1), (dx, y + 2)], IRON[3]); p.poly([(dx - 2, y + 1), (dx + 2, y + 1), (dx + 7, y + 5), (dx - 7, y + 5)], IRON[2]); p.line([(dx - 7, y + 5), (dx + 7, y + 5)], IRON[4]); p.rect(dx - 3, y + 6, dx + 3, y + 8, "#ffd070", .95); p.rect(dx - 1, y + 6, dx + 1, y + 8, "#fffce8", 1)
        self.lamps += [(dx, y + 12, 60, 64, LAMP, 1.5, .09, seed * .3), (dx, y + 8, 22, 20, LAMP, .6, .2, seed * .3), (dx, g + 5, 46, 13, LAMP, 1.0, 0, seed * .3)]
        self.bill(p, dx + 31, g - 32, 0)

    def letters(self, p, x, y, s, col):
        f = {"V": "101101101101010", "O": "111101101101111", "S": "111100111001111", "&": "010101010101011", "N": "110101101101101", "H": "101101111101101", "A": "010101111101101", "R": "110101110101101", "B": "110101110101110", "U": "101101101101111", "C": "111100100100111", " ": "0" * 15}
        for ch in s:
            for i, b in enumerate(f[ch]):
                if b == "1":
                    p.dot(x + i % 3, y + i // 3, col)
            x += 4

    def cart(self, p, x, y):
        self.boards(p, x - 4, y - 19, x + 38, y - 9, BOARD, 5, 4, flat=True)
        for a in (x - 4, x + 10, x + 24, x + 38):
            beam(p, a, y - 22, a, y - 8, 2)
        p.line([(x - 5, y - 20), (x + 39, y - 20)], WOOD[4]); beam(p, x + 38, y - 11, x + 58, y - 2, 2)
        self.sack(p, x + 6, y - 19, .55); self.sack(p, x + 17, y - 19, .6); self.crate(p, x + 25, y - 20, 10, 1)
        for a in (x + 6, x + 29):
            for i in range(80):
                q = TAU * i / 80
                for z in (0, 1):
                    p.dot(a + (9 - z) * math.sin(q), y - 8 + (9 - z) * math.cos(q), WOOD[4 if z == 0 and math.sin(q) < .3 and math.cos(q) < 0 else 1 if z else 3])
            for i in range(8):
                p.line([(a, y - 8), (a + 8 * math.sin(TAU * i / 8), y - 8 + 8 * math.cos(TAU * i / 8))], WOOD[3])
            p.ell(a - 2, y - 10, a + 2, y - 6, IRON[2]); p.dot(a, y - 8, IRON[4])

    def move(self, p, t):
        a = .13 * sin(t)  # the hook and its load
        x0, y0, n = 225, 34, 44
        x, y = x0 + n * math.sin(a), y0 + n * math.cos(a)
        p.line([(x0, y0), (x, y)], "#d8bc88"); p.line([(x0 + 1, y0), (x + 1, y)], "#7c6448")
        p.rect(x - 1, y, x + 2, y + 3, IRON[3])
        for z in (-8, 8):
            p.line([(x, y + 3), (x + z, y + 12)], "#c8a878")
        p.rect(x - 9, y + 12, x + 9, y + 26, BOARD[2]); p.rect(x - 9, y + 12, x + 9, y + 13, BOARD[4]); p.rect(x - 9, y + 25, x + 9, y + 26, BOARD[1])
        for z in (-9, 0, 8):
            p.rect(x + z, y + 12, x + z + 1, y + 26, BOARD[3])
        p.line([(x - 7, y + 24), (x + 7, y + 14)], BOARD[4]); p.line([(x - 9, y + 27), (x + 9, y + 27)], BOARD[0])
        k = t * 2 if t < .5 else 2 - t * 2
        self.guard(p, 176 + 104 * min(1, max(0, (k - .05) / .9)), 140, t, 1 if t < .5 else -1, .05 < k < .95, BLUE, False, True, False, 1.0, 10)
        q = (t - .05) / .5  # the rat along the wall
        if 0 < q < 1:
            k = q * 1.7 if q < .3 else .51 if q < .5 else .51 + (q - .5) * .98
            x, y = 120 - 80 * k, 134
            dots(p, x - 6, y - 4, ["..rrrr...", ".rRRRRrr.", "errrrrrr.", ".prrprr.t"], {"r": "#5c5068", "R": "#8c7c94", "e": "#ffb0a0", "p": "#a87c78", "t": "#a87c78"})
            p.line([(x + 2, y - 1), (x + 7, y - 1 + sin(q * 8))], "#a87c78")

    def streaks(self):
        return ((100, 11, "#ffb050", .22), (324, 11, "#ffb050", .22), (246, 12, "#a8c0e8", .12))

    def breath(self, rgb, L, t):
        rgb = mist(rgb, L, t, 71, "#a8bcd4", 127, 11, .46, 50, 9)
        return mist(rgb, L, t, 73, "#90a8c8", 104, 14, .22, 60, 12)

    def spark(self, d, t):
        self.moths(d, t, 100, 72, 5); self.moths(d, t, 324, 74, 5)
