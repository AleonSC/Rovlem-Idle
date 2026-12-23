"""Thieving's job places in living light, the great houses (living_thieving.py): the noble's estate, the bank, the barracks, the archmage's tower and the palace."""

from .living_thieving_kit import *  # noqa: F401,F403

NIGHT = "0e2432 163a40 24564c 3a7654 64a068"


class Estate(Place):
    """A manor in its park: candles in tall windows where guests waltz past, clipped hedges and yews, a raked drive between
    two lamps, a coach waiting. The peacock on the lawn opens his tail, and the railings run along the road."""
    moon, far, B = (352, 22, 10), 104, 110
    skyc = ("#0c1a50", "#1a3a84", "#3c6cb8", "#88a8d4", "#d8c4cc")
    low = ("#90b4c8", .13)

    def paint(self, p):
        g = self.B
        ground(p, ridge(31, 90, (7, 8), (30, 2)), "#2c5478", "#44749c", 31, lit=.05, haze=("#88b0cc", .45), sun=1)
        for i, (x, h) in enumerate(((66, 40), (92, 50), (340, 48), (364, 42))):
            p.tree(broad("round", h, "18384c 24505c 34686c 4c8480", "20304c 2c4464", i + 1, .09, dab=(1.6, 2.4)), x, 104, .12)
        self.great = [(broad("oak", 118, NIGHT, "1c1620 32262c 4e3a38 70564a", 5, .13, .34, dab=(2.4, 4.2)), 24, 128, False), (broad("oak", 112, NIGHT, "1c1620 32262c 4e3a38 70564a", 8, .13, .34, dab=(2.4, 4.2)), 412, 127, True)]
        self.manor(p, g)
        # lawn, drive, terrace
        ground(p, np.full(576, float(g + 1)), "#1c4038", "#4c8854", 33, "#80b068", tex=(80, 5), sun=1)
        X, Y = V.X, V.Y
        m = (Y > g + 1) & (np.floor((X - 216) / (16 + (Y - g) * .9) + 40) % 2 == 0)  # mown stripes
        a = np.asarray(p.img).astype(np.float64)
        p.paste(m, a * 1.16, 0, 1)
        n = fbm(35, X, Y * 2, 30, 10, 3)
        hw = 13 + (Y - g) * 1.25
        drive = (np.abs(X - 216) < hw + 2 * (n - .5)) & (Y > g)
        p.paste(drive, shaded(ramp("5c5060 8c7c80 b8a49c d8c8b4 f0e4cc"), 1.1 + 2.4 * n + 1.3 * (noise(36, X, Y, 210, 74) - .5)), 0, 1)
        p.paste((np.abs(np.abs(X - 216) - hw) < 1.2) & (Y > g), full("#e0d8d0"), 0, 1)
        self.steps(p, 198, 234, g - 4, 3, 3, 3, SAND)
        for s in (-1, 1):  # the terrace's balustrade
            a, b = (118, 192) if s < 0 else (240, 314)
            p.rect(a, g - 9, b, g - 8, SAND[4]); p.rect(a, g - 7, b, g - 7, SAND[1]); p.rect(a, g - 1, b, g + 1, SAND[2]); p.line([(a, g - 1), (b, g - 1)], SAND[4])
            for x in range(a + 2, b, 4):
                p.rect(x, g - 6, x + 1, g - 2, SAND[3]); p.dot(x + 1, g - 4, SAND[4]); p.line([(x + 2, g - 6), (x + 2, g - 2)], SAND[0])
            for x in (a, b):
                p.rect(x - 2, g - 11, x + 2, g + 1, SAND[3]); p.line([(x + 2, g - 11), (x + 2, g + 1)], SAND[4]); p.line([(x - 2, g - 11), (x - 2, g + 1)], SAND[1])
                p.rect(x - 3, g - 13, x + 3, g - 11, SAND[4]); p.ell(x - 3, g - 18, x + 3, g - 13, SAND[3]); self.bush(p, x, g - 16, 4, 6, x, dab=(1.2, 1.8))
                for z in (-2, 1, 3):
                    p.dot(x + z, g - 20 - z % 2, "#f890a8")
        # clipped hedges and yews
        for a, b in ((36, 116), (316, 396)):
            self.hedge(p, a, b, 100, 117)
        for x, k in ((126, 0), (306, 0), (64, 1), (92, 2), (340, 2), (370, 1)):
            self.topiary(p, x, 119 if k else 121, k)
        for x, y, s in ((150, 126, 1), (282, 126, 1)):
            self.lamppost(p, x, y, 36, .62, x * .01)
        for i in range(70):  # roses along the drive
            s = 1 if i % 2 else -1
            y = 116 + (i * 7) % 26
            x = 216 + s * (15 + (y - g) * 1.25 + (i * 5) % 6)
            p.dot(x, y, ("#e84868", "#ff98a8", "#fff0f4")[i % 3]); p.dot(x, y + 1, IVY[1]); p.dot(x + 1, y + 1, IVY[2])
        self.tufts(p, 90, 136, 148, 7, lambda x, y: abs(x - 216) < 50)
        self.coach(p, 306, 137)
        self.railings(p)

    def manor(self, p, g):
        x0, x1, ev = 120, 312, 46
        self.wall(p, x0, ev, x1, g, SAND, 41, 13, 6, lit=.98)
        self.slope(p, x0, x1, 24, ev - 1, SLATE, 42, 1.15, 5, 6, 4, .05)
        for x in (134, 176, 246, 288):
            self.stack(p, x, 10, 30, 10, BRICK, 3, x in (134, 288))
        for x in (154, 270):  # dormers
            self.wall(p, x - 7, 30, x + 7, 42, SAND, x, 6, 5, eave=0, foot=0); self.sash(p, x - 4, 32, 8, 9, x == 154, 0, SAND, (2, 2), sill=False)
            self.gable(p, x - 8, x + 8, 23, 31, SLATE, 1, 3)
        # rows of tall windows, 3 storeys
        for r_, (y, h) in enumerate(((53, 12), (72, 14), (93, 13))):
            for i, x in enumerate((128, 145, 162, 179, 246, 263, 280, 297)):
                on = r_ == 1 or h2(i, r_, 9) < .62
                self.sash(p, x, y, 8, h, on, 0 if r_ != 1 else 3, SAND, (2, 3), glow=on and i % 4 == r_)
                if r_ == 1:
                    p.rect(x - 3, y - 4, x + 10, y - 3, SAND[4]); p.line([(x - 2, y - 2), (x + 9, y - 2)], SAND[1])
        for y in (68, 89):
            self.course(p, x0 - 1, x1 + 1, y, SAND)
        self.course(p, x0 - 4, x1 + 4, ev - 1, SAND, 3)
        for x in range(x0 - 2, x1 + 2, 5):
            p.rect(x, ev + 3, x + 2, ev + 4, SAND[3])
        self.corner(p, x0, ev + 5, g, True, SAND, (8, 5), 6, 1.08); self.corner(p, x1, ev + 5, g, False, SAND, (8, 5), 6, 1.08)
        # the middle bay: columns, a balcony, a pediment with the family's arms
        self.wall(p, 194, 40, 238, g, SAND, 43, 12, 6, lit=1.1)
        inside = np.abs(V.X - 216) < (V.Y - 22) / 18 * 25
        self.wall(p, 190, 22, 242, 40, SAND, 44, 12, 6, clip=inside, eave=0, foot=0, lit=1.04)
        self.gable(p, 194, 238, 20, 39, SAND, 5, 4); self.course(p, 189, 243, 39, SAND, 3)
        p.ell(211, 27, 221, 37, GOLD[2]); p.ell(212, 28, 220, 36, PLUM[1]); p.line([(216, 29), (216, 35)], GOLD[4]); p.line([(213, 32), (219, 32)], GOLD[4])
        for x in (195, 233):
            self.column(p, x, 46, g - 8, 5, SAND, 1.08)
        self.sash(p, 203, 48, 7, 15, True, 3, SAND, (2, 4)); self.sash(p, 222, 48, 7, 15, True, 3, SAND, (2, 4))
        self.ball = (204, 68, 25, 15)
        self.sash(p, 204, 68, 25, 15, True, 6, SAND, (5, 3), cur=False)
        self.panes = [q for q in self.panes if q[:2] != (204, 68)]
        p.rect(199, 84, 233, 86, SAND[3]); p.line([(199, 84), (233, 84)], SAND[4]); p.line([(199, 87), (233, 87)], SAND[0])
        for x in range(200, 234, 3):
            p.line([(x, 79), (x, 83)], IRON[1])
        p.line([(199, 78), (233, 78)], IRON[3])
        self.door(p, 216, g - 4, 8, 19, "#4c6c8c", True, SAND)
        self.light(216, 100, 40, 24, WARM, .45, .05)

    def hedge(self, p, x0, x1, y0, y1):
        X, Y = V.X, V.Y
        n = noise(37, X, Y, 200, 70)
        v = 1.5 + 1.8 * (n - .5) + 1.6 * np.clip(1 - (Y - y0) / 4, 0, 1) - 1.1 * np.clip((Y - y0) / (y1 - y0) - .5, 0, 1)
        p.paste((X >= x0) & (X <= x1) & (Y >= y0 + (h2(np.floor(X / 2), 1, 2) > .6)) & (Y <= y1), shaded(LEAF[:5], v), 0, 1)

    def topiary(self, p, x, y, k):
        """0 a spiral, 1 balls on a stem, 2 a cone."""
        self.tub(p, x, y) if k == 0 else p.ell(x - 9, y - 2, x + 9, y + 2, "#14302c")
        y -= 6 if k == 0 else 0
        h = (30, 32, 28)[k]
        for j in range(h):
            q = j / h
            if k == 1:
                r_ = max((math.sqrt(max(0, 1 - ((q - a) / b) ** 2)) * w for a, b, w in ((.17, .17, 8), (.52, .15, 6), (.82, .12, 4.4))), default=0)
            else:
                r_ = (1 - q) * 9 + 1
            hw = r_ if r_ > .6 else .6
            for i in range(-int(hw), int(hw) + 1):
                u = i / max(1, hw)
                v = 2.1 + 1.5 * u * self.sun + 1.0 * (h2(x + i, j, 3) - .5)
                if k == 0:
                    f = (q * 4 - u * .34) % 1
                    v += 1.2 * (f > .78) - 2.0 * (f < .20)
                p.dot(x + i, y - j, pick(LEAF, v) if r_ > .6 else BARK[2])

    def tub(self, p, x, y):
        p.rect(x - 6, y - 6, x + 6, y, STONE[2]); p.line([(x - 7, y - 7), (x + 7, y - 7)], STONE[4]); p.line([(x + 6, y - 6), (x + 6, y)], STONE[4]); p.line([(x - 6, y - 5), (x + 6, y - 5)], STONE[0])

    def coach(self, p, x, y):
        """The noble's coach by the drive, its lamps lit."""
        p.ell(x - 4, y - 2, x + 52, y + 3, "#14281e")
        for j in range(20):
            k = j / 19
            a, b = x + 9 + 3 * (1 - k) ** 2 * 0 + 5 * max(0, k - .7) * 2, x + 41 - 5 * max(0, k - .7) * 2
            for i in range(int(a), int(b) + 1):
                p.dot(i, y - 28 + j, pick(PLUM, 1.5 + 1.6 * (i - a) / (b - a) - (j == 9) * 1.2 + (j < 1)))
        p.rect(x + 7, y - 30, x + 43, y - 28, PLUM[0]); p.line([(x + 7, y - 31), (x + 43, y - 31)], GOLD[3])
        p.line([(x + 9, y - 18), (x + 41, y - 18)], GOLD[2])
        self.sash(p, x + 21, y - 26, 8, 7, True, 0, GOLD, (1, 1), glow=False, sill=False); p.rect(x + 13, y - 26, x + 17, y - 20, "#38467c"); p.rect(x + 33, y - 26, x + 37, y - 20, "#38467c")
        p.ell(x + 23, y - 16, x + 27, y - 12, GOLD[3])
        p.line([(x + 41, y - 20), (x + 52, y - 21), (x + 52, y - 13), (x + 42, y - 9)], PLUM[1], w=2); p.line([(x + 47, y - 22), (x + 53, y - 22)], "#a04848")
        for a, r_ in ((x + 9, 7), (x + 40, 9)):
            for i in range(70):
                q = TAU * i / 70
                p.dot(a + r_ * math.sin(q), y - r_ + r_ * math.cos(q), GOLD[3 if math.sin(q) > -.2 else 2])
            for i in range(8):
                p.line([(a, y - r_), (a + (r_ - 1) * math.sin(TAU * i / 8), y - r_ + (r_ - 1) * math.cos(TAU * i / 8))], GOLD[2])
            p.ell(a - 1, y - r_ - 1, a + 1, y - r_ + 1, GOLD[4])
        for a in (x + 6, x + 44):
            p.rect(a - 1, y - 26, a + 1, y - 22, "#ffcc68", .95); p.dot(a, y - 24, "#fffce8", 1)
            self.light(a, y - 23, 26, 22, LAMP, .8, .12, .2)

    def railings(self, p):
        """Along the road: gold-tipped bars, stone piers, the gates standing open."""
        top, g = 129, 150
        for x in range(0, W, 5):
            if 172 < x < 260:
                continue
            p.line([(x, top), (x, g)], IRON[1]); p.line([(x + 1, top + 1), (x + 1, g)], IRON[2]); p.dot(x, top - 1, GOLD[3]); p.dot(x, top - 2, GOLD[4])
        for y in (top + 3, g - 5):
            for a, b in ((0, 172), (260, W)):
                p.rect(a, y, b, y + 1, IRON[2]); p.line([(a, y), (b, y)], IRON[3])
        for x in (62, 170, 262, 370):
            h = 12 if x in (170, 262) else 4
            p.rect(x - 6, top - h, x + 6, g, STONE[2]); p.line([(x + 6, top - h), (x + 6, g)], STONE[4]); p.line([(x - 6, top - h), (x - 6, g)], STONE[0])
            for y in range(top - h + 5, g, 6):
                p.line([(x - 5, y), (x + 5, y)], STONE[1])
            p.rect(x - 8, top - h - 3, x + 8, top - h - 1, STONE[3]); p.line([(x - 8, top - h - 3), (x + 8, top - h - 3)], STONE[4]); p.line([(x - 7, top - h), (x + 7, top - h)], STONE[0])
            if h > 5:  # stone lions, sitting
                s = 1 if x < 216 else -1
                dots(p, x - 5, top - h - 14, ["...ddd....", "..dsssd...", "..dsesl...", "..ddsss...", "...ddss...", "..ssdss...", ".sssssss..", ".ssssssd..", "ssssslss..", "sssssdsss.", "sss.ssdss."], {"d": STONE[2], "s": STONE[3], "l": STONE[4], "e": STONE[0]}, s < 0)
            else:
                p.ell(x - 4, top - h - 11, x + 4, top - h - 3, STONE[3]); p.ell(x, top - h - 10, x + 3, top - h - 6, STONE[4])

    def dyn(self, p, t):
        for i, (tr, x, y, f) in enumerate(self.great):  # behind the railings
            p.tree((swayed(tr[0], 1.6, t, i * .4), tr[1]), x, y, 1, f)
        super().dyn(p, t)
        self.railings(p)

    def move(self, p, t):
        x, y, w, h = self.ball  # couples waltzing past the great window
        for i in range(3):
            q = (t + i / 3) % 1
            a = x - 4 + q * (w + 8)
            f = 1 if sin(t * 4 + i * .3) > 0 else 0
            for dx, dy, col in ((0, 5, "#6c2c48"), (1 + f, 5, "#3c2850")):
                for j in range(10):
                    hw = (1 if j < 5 else 1 + (j - 5) * .5) if dx == 0 else 1
                    for z in range(-int(hw), int(hw) + 1):
                        b = a + dx * 2 + z
                        if x <= b < x + w and j + dy < h and not (abs(b - x - w / 2) > w / 2 - 2 and j < 2):
                            p.dot(b, y + dy + j - (j == 0) * 0, col if j > 1 else "#a86c50", .30)
        for b in range(1, 5):
            p.line([(x + w * b // 5, y + 1), (x + w * b // 5, y + h - 1)], WOOD[1], .1)
        self.peacock(p, t)
        self.guard(p, 366, 138, t, -1, False, BLUE, False, False, False)  # the coachman, waiting

    def peacock(self, p, t):
        x, y = 104, 133
        fan = smooth(.18, .30, t) * (1 - smooth(.72, .84, t))
        fan = float(fan)
        if fan > .05:
            n = 15
            for i in range(n):
                a = (i / (n - 1) - .5) * math.pi * .98 * fan
                quiver = .03 * sin(t * 12 + i * .3) * fan
                L = 17 * (.55 + .45 * fan)
                for z in range(3, int(L)):
                    p.dot(x + z * math.sin(a + quiver), y - 6 - z * math.cos(a + quiver), TEAL[2 if (z + i) % 3 else 1])
                ex, ey = x + L * math.sin(a + quiver), y - 6 - L * math.cos(a + quiver)
                p.ell(ex - 1.5, ey - 1.5, ex + 1.5, ey + 1.5, "#58c878"); p.dot(ex, ey, "#2848c8"); p.dot(ex, ey - 1, GOLD[4])
        else:
            for i in range(5):
                p.line([(x + 3, y - 6 + i * .6), (x + 24, y - 3 + i * .9)], TEAL[1 + i % 2])
            for z in (12, 17, 22):
                p.dot(x + z, y - 4 + z * .08, "#58c878"); p.dot(x + z + 1, y - 3 + z * .08, GOLD[3])
        bob = 1 if sin(t * 4) > .5 and fan < .1 else 0
        p.ell(x - 5, y - 9, x + 4, y - 3, BLUE[2]); p.ell(x - 5, y - 9, x + 1, y - 6, BLUE[3]); p.line([(x - 4, y - 7), (x - 6 - bob, y - 14 + bob)], BLUE[2], w=2); p.ell(x - 8 - bob, y - 17 + bob, x - 5 - bob, y - 14 + bob, BLUE[3])
        p.dot(x - 9 - bob, y - 15 + bob, GOLD[4]); p.dot(x - 7 - bob, y - 16 + bob, "#101428")
        for z in (-1, 0, 1):
            p.line([(x - 6 - bob, y - 18 + bob), (x - 6 - bob + z * 2, y - 21 + bob)], TEAL[3])
        p.line([(x - 1, y - 3), (x - 1, y)], "#a89068"); p.line([(x + 1, y - 3), (x + 1, y)], "#a89068")

    def spark(self, d, t):
        self.moths(d, t, 150, 97); self.moths(d, t, 282, 97); self.flies(d, t, 14, 40, 130, 108, 128, 4); self.flies(d, t, 8, 300, 400, 106, 126, 5)
        self.bats(d, t, 250, 14, 130, 2)


class Bank(Place):
    """The bank by moonlight: eight fluted columns up broad steps, a great gold coin turning in its pediment, bronze doors
    between two lamps and two lions, tall houses either side, and the night watchman going by with his lantern."""
    moon, far, B = (356, 24, 9), 104, 132
    skyc = ("#0c1650", "#1c348c", "#3c60bc", "#7c98d8", "#c0c0e0")
    cloud = ("#2c4490", "#a0b8f0", .50, .62)
    puddles = ((70, 143, 30, 2.8), (330, 144, 44, 3))
    low = ("#90a4e0", .12)

    def paint(self, p):
        g = self.B
        for i, (x, w, h) in enumerate(((36, 34, 82), (60, 30, 90), (338, 30, 76), (364, 24, 84))):
            p.rect(x, g - h, x + w, g, mixc("#3c549c", "#5068ac", i % 2), 0, .06); p.poly([(x - 2, g - h), (x + w / 2, g - h - 14), (x + w + 2, g - h)], "#34488c", 0, .06)
            for a in range(x + 5, x + w - 4, 8):
                for b in range(g - h + 7, g - 40, 11):
                    if h2(a, b, 3) < .4:
                        p.rect(a, b, a + 2, b + 4, "#ffd488", .8, .06)
        # the neighbours
        for x0, x1, ev, cols, i in ((-6, 66, 56, BRICK2, 0), (366, 440, 50, BRICK, 1)):
            self.wall(p, x0, ev, x1, g, cols, 90 + i, 7, 4)
            self.corner(p, x0, ev, g, True); self.corner(p, x1, ev, g, False)
            self.slope(p, x0, x1, ev - 24, ev, TILE if i == 0 else SLATE, 92 + i, .55, 4, 6, 4, .06)
            for y in (ev + 9, ev + 30):
                for x in range(x0 + 12, x1 - 8, 21):
                    self.window(p, x, y, 9, 12, h2(x, y, 4) < .5, ("#4c7c8c", "#8c5474")[i], y > ev + 20, True)
            self.course(p, x0, x1, ev + 24, STONE)
            self.door(p, (38, 392)[i], g, 6, 25, ("#6c3c50", "#3c6458")[i], True)
            self.hanglamp(p, (50, 380)[i], g - 24, (1, -1)[i], .2 + i * .4, .6)
        self.stack(p, 14, 20, 38, 9); self.stack(p, 400, 14, 32, 9, BRICK2)
        self.temple(p, 90, 342, g)
        self.cobbles(p)
        self.lamppost(p, 175, g - 8, 42, .62, .2); self.lamppost(p, 257, g - 8, 42, .62, .7)
        for x, s in ((92, 1), (340, -1)):
            self.lion(p, x, g - 1, s)

    def temple(self, p, x0, x1, g):
        fl = g - 12
        self.wall(p, x0 + 4, 56, x1 - 4, fl, MARBLE, 81, 15, 8, lit=.66)
        for i in range(8):  # tall windows in the shade behind the columns
            if i not in (3, 4):
                x = x0 + 18 + i * 30
                self.sash(p, x, 74, 10, 28, i in (1, 2, 5, 6), 5, MARBLE, (2, 5), k=.78, cur=False, glow=i in (1, 6))
                p.rect(x - 1, 106, x + 10, 113, MARBLE[1]); p.line([(x - 1, 106), (x + 10, 106)], MARBLE[2])
        # the bronze doors, panels in relief
        m = 216
        p.rect(m - 19, 66, m + 19, fl, MARBLE[3]); p.line([(m - 19, 66), (m + 19, 66)], MARBLE[4]); p.rect(m - 15, 70, m + 15, fl, "#1c1424")
        br = ramp("3c2418 6c4424 a86c30 dca048 ffdc88")
        for s in (-1, 1):
            a = m - 14 if s < 0 else m + 1
            for x in range(a, a + 14):
                p.line([(x, 71), (x, fl)], pick(br, 1.7 + .8 * (x - m) / 14))
            for r_ in range(3):
                y = 74 + r_ * 15
                p.rect(a + 2, y, a + 11, y + 11, br[1]); p.line([(a + 2, y), (a + 11, y)], br[0]); p.line([(a + 2, y + 11), (a + 11, y + 11)], br[4]); p.line([(a + 11, y), (a + 11, y + 11)], br[3])
                p.ell(a + 4, y + 2, a + 9, y + 8, br[3]); p.ell(a + 5, y + 3, a + 7, y + 5, br[4])
            for y in range(73, fl, 6):
                p.dot(a, y, br[4]); p.dot(a + 13, y, br[3])
            p.ell(m + s * 4 - 1.5, 97, m + s * 4 + 1.5, 100, GOLD[4])
        p.line([(m, 71), (m, fl)], "#1c1424")
        p.poly([(m - 22, 66), (m, 58), (m + 22, 66)], MARBLE[3]); p.line([(m - 22, 66), (m, 58), (m + 22, 66)], MARBLE[4]); p.line([(m - 19, 67), (m + 19, 67)], MARBLE[0])
        self.light(m, 100, 56, 40, WARM, .7, .04)
        for i in range(8):
            x = x0 + 3 + i * 34 + (i > 3) * 0
            self.column(p, x + (i > 3) * 0, 58, fl - 3, 9)
            for z in (-1, 9):  # curled capitals
                p.ell(x + z - 1, 55, x + z + 1, 58, MARBLE[4]); p.dot(x + z, 56, MARBLE[1])
        # entablature, pediment
        p.rect(x0 - 5, 44, x1 + 5, 54, MARBLE[3]); p.line([(x0 - 5, 44), (x1 + 5, 44)], MARBLE[4]); p.line([(x0 - 5, 47), (x1 + 5, 47)], MARBLE[1]); p.line([(x0 - 5, 54), (x1 + 5, 54)], MARBLE[0])
        for x in range(x0 - 1, x1 + 2, 11):
            p.rect(x, 49, x + 4, 52, MARBLE[1]); p.line([(x + 1, 49), (x + 1, 52)], MARBLE[4]); p.line([(x + 3, 49), (x + 3, 52)], MARBLE[4]); p.dot(x + 8, 50, GOLD[3])
        pk = 11
        inside = np.abs(V.X - m) < (V.Y - pk) / 32 * 134
        self.wall(p, x0 - 8, pk, x1 + 8, 43, MARBLE, 83, 18, 8, clip=inside, eave=0, foot=0, lit=.84)
        self.gable(p, x0, x1, pk - 2, 42, MARBLE, 9, 6)
        p.rect(x0 - 10, 40, x1 + 10, 43, MARBLE[3]); p.line([(x0 - 10, 40), (x1 + 10, 40)], MARBLE[4])
        for s in (-1, 1):  # laurel round the coin, sacks and scrolls carved in the corners
            for i in range(9):
                a = .5 + i * .28
                p.ell(m + s * 16 * math.sin(a) - 1.5, 29 + 12 * math.cos(a) - 1, m + s * 16 * math.sin(a) + 1.5, 29 + 12 * math.cos(a) + 1, MARBLE[4 if i % 2 else 3])
            for z, w in ((36, 7), (50, 6), (63, 5)):
                p.ell(m + s * z - w, 39 - w * 1.4, m + s * z + w, 40, MARBLE[2]); p.ell(m + s * z - w + 2 * (self.sun > 0), 39 - w * 1.4, m + s * z + w, 38, MARBLE[3]); p.rect(m + s * z - 2, 38 - w * 1.7, m + s * z + 2, 39 - w * 1.4, MARBLE[4])
        for x, y in ((m, pk - 4), (x0 - 6, 38), (x1 + 6, 38)):
            if x != m:
                p.rect(x - 3, y - 3, x + 3, y, MARBLE[3]); p.ell(x - 3, y - 10, x + 3, y - 3, GOLD[2]); p.ell(x, y - 9, x + 3, y - 5, GOLD[4]); p.line([(x, y - 13), (x, y - 10)], GOLD[3])
        self.steps(p, x0 - 2, x1 + 2, fl, 4, 5, 3, MARBLE)

    def lion(self, p, x, g, s):
        """A bronze lion lying on a plinth."""
        p.rect(x - 13, g - 13, x + 13, g, STONE[2]); p.rect(x - 14, g - 15, x + 14, g - 13, STONE[3]); p.line([(x - 14, g - 15), (x + 14, g - 15)], STONE[4]); p.line([(x - 13, g - 12), (x + 13, g - 12)], STONE[0]); p.rect(x - 14, g - 2, x + 14, g, STONE[3])
        dots(p, x - 12, g - 28, [".......ddddd.......", "......dmmmmmd......", "......dmmhhhhd.....", ".....ddmmhehhhh....", ".....dmmmmhhhkk....", ".....dmmmmmhhh.....", "...dddmmmmmhd......", "..dhhhmmmmmd.......", ".dhhhhhmmmhd.......", ".dhhhhhhhhhhd......", "ddhhmhhhhhhhhhhhh..", "d.dhhhhhhddhhhhhhh.", "tt.ddddddddddddddd."], {"d": "#5c3c24", "m": "#a87038", "h": "#d8a058", "e": "#241814", "k": "#5c3c24", "t": "#a87038"}, s < 0)

    def move(self, p, t):
        m, y = 216, 29  # the great coin turns, and catches the light as it comes round
        a = math.cos(TAU * t)
        w = max(1.2, abs(a) * 10)
        for j in range(-10, 11):
            hw = w * math.sqrt(max(0, 1 - (j / 10.4) ** 2))
            for i in range(-int(hw) - 1, int(hw) + 2):
                if abs(i) > hw + .5:
                    continue
                d = math.sqrt((i / max(w, 1)) ** 2 + (j / 10.4) ** 2)
                v = 1.6 if d > .92 else 3.6 if d > .76 else 2.4 + .8 * (i / w) - .02 * j
                if d < .60 and (abs(i / w) < .13 or abs(abs(j) - 5) < 1 and abs(i / w) < .42 or abs(j) < 1 and abs(i / w) < .42):
                    v = 4.6
                gleam = abs((i / w * a + j / 16) - (t * 4 % 2 - 1) * 1.4) < .16
                p.dot(m + i, y + j, GOLD[4] if gleam else pick(GOLD, v), .30 if gleam else .12)
        k = t * 2 if t < .5 else 2 - t * 2
        self.guard(p, 118 + 196 * min(1, max(0, (k - .04) / .92)), 144, t, 1 if t < .5 else -1, .04 < k < .96, BLUE, False, True, True, 1.0, 12)

    def glow(self, t):
        return [(216, 29, 36, 24, (1, .84, .45), .35 + .3 * max(0, math.cos(TAU * t * 2)), .10)]

    def streaks(self):
        return ((175, 8, "#ffb458", .20), (257, 8, "#ffb458", .20), (216, 14, "#ffcc80", .08))

    def spark(self, d, t):
        for i, ph in enumerate((.02, .27, .52, .77)):  # a glint off the coin
            q = (t - ph) * 9
            if 0 < q < 1:
                r = int(5 * math.sin(math.pi * q))
                x, y = 216 + (6, -5, 4, -7)[i], 27 + (-6, -4, 5, 2)[i]
                d.line([(x - r, y), (x + r, y)], fill=(255, 248, 216)); d.line([(x, y - r), (x, y + r)], fill=(255, 248, 216))
        self.moths(d, t, 175, 87); self.moths(d, t, 257, 87); self.bats(d, t, 110, 16, 100, 2)


class Barracks(Place):
    """The barracks at watch-fire hour: a long stone hall with lamplit windows, blue flags and torches, the garrison's
    shield over the door. In the yard a recruit drills at a straw man, another warms himself, sparks go up from the fire."""
    moon, far, B = (38, 29, 10), 108, 114
    skyc = ("#170f3c", "#34205c", "#643470", "#a4586c", "#dc8c68")
    cloud = ("#4c2c64", "#d08c8c", .48, .64)
    low, rim = ("#a08098", .12), "#c0c4ff"

    def paint(self, p):
        g = self.B
        ground(p, ridge(61, 92, (8, 8), (36, 2)), "#4c3464", "#6c4c7c", 61, lit=.05, haze=("#b07084", .5), sun=-1)
        for i, x in enumerate((8, 20, 30, 404, 416, 428)):
            p.tree(fir(44 + i % 3 * 8, "2c2850 3c3860 504c74 6c6890", "241c3c 342c50", i), x, 112, .08)
        x0, x1, ev = 40, 392, 56
        self.wall(p, x0, ev, x1, g, GREY, 63, 12, 6)
        for x in range(x0, x1 + 1, 44):  # buttresses
            if 170 < x < 262:
                continue
            for y in range(ev + 6, g + 1):
                w = 4 + (y > ev + 24) * 2
                for i in range(-w, w + 1):
                    p.dot(x + i, y, sh(pick(GREY, 3.3 - 1.7 * (i + w) / (2 * w) - (y % 6 == 0) * 1.0 + (y in (ev + 6, ev + 25)) * 1.2), 1.0))
            p.line([(x + 7, ev + 8), (x + 7, g)], GREY[0])
        self.slope(p, x0, x1, 28, ev, SLATE, 65, 1.0, 6, 7, 4, .10)
        for x in (84, 128, 304, 348):  # vents in the roof
            self.boards(p, x - 6, 36, x + 6, 46, WOOD, 3, x, flat=True); self.gable(p, x - 6, x + 6, 29, 37, SLATE, 2, 3)
        self.stack(p, 104, 14, 34, 10, STONE, 2); self.stack(p, 322, 14, 34, 10, STONE, 2)
        self.course(p, x0 - 4, x1 + 4, ev, GREY, 3)
        for x in range(x0, x1, 6):
            p.rect(x, ev + 3, x + 2, ev + 5, GREY[2]); p.line([(x, ev + 3), (x, ev + 5)], GREY[4])
        for i, x in enumerate((57, 101, 145, 277, 321, 365)):
            self.sash(p, x, 70, 13, 16, i != 4, 6, GREY, (3, 3), cur=False)
            if i in (0, 2, 5):  # who's still up: a head, a helmet on the sill
                p.ell(x + 3, 78, x + 7, 83, "#5c3440", .3); p.rect(x + 2, 83, x + 9, 85, "#4c2c40", .3)
        # the middle: a tower porch with the garrison's shield
        a, b = 184, 248
        self.wall(p, a, 34, b, g, STONE, 67, 10, 6, lit=1.04)
        self.corner(p, a, 36, g, True); self.corner(p, b, 36, g, False)
        self.course(p, a - 3, b + 3, 34, STONE, 3); self.merlons(p, a - 2, b + 2, 34, 8, 5, 8, STONE)
        for x in range(a, b, 6):
            p.rect(x, 38, x + 2, 41, STONE[2]); p.line([(x, 38), (x, 41)], STONE[4])
        self.door(p, 216, g, 14, 40, "#6c4028", True, STONE, 5, True, True)
        dots(p, 206, 45, ["sssssssssssssssssssss", "sbbbbbbbbbgbbbbbbbbbs", "sbbbbbbbbbgbbbbbbbbbs", "sbblbbbbbgggbbbbblbbs", "sbbblbbbbbgbbbbblbbbs", "sbbbblbbbbgbbbblbbbbs", ".sbbbblbbbgbbblbbbbs.", ".sbbbbblbbgbblbbbbbs.", ".sbbbbbblbgblbbbbbbs.", "..sbbbbbblblbbbbbbs..", "..sbbbbbbblbbbbbbbs..", "...sbbbbblblbbbbbs...", "...sbbbblbgblbbbbs...", "....sbgbbbgbbbgbs....", ".....sbgbbgbbgbs.....", "......ssbbgbbss......", "........ssgss........", "..........s.........."], {"s": "#c8cce4", "b": BLUE[1], "g": GOLD[3], "l": "#e8ecff"})
        self.torch(p, 193, 82, .15, 1.15); self.torch(p, 239, 82, .65, 1.15)
        # the yard: packed earth, ruts, straw
        ground(p, np.full(576, float(g)), "#3c2c34", "#7c6054", 68, "#94786a", tex=(60, 5), sun=-1)
        X, Y = V.X, V.Y
        p.paste((Y > g + 1) & (h2(np.floor(X / 2), np.floor(Y), 9) > .965), full("#a08c80"), 0, 1)
        p.paste((np.abs(X - 216) < 16 + (Y - g) * .8 + 3 * h2(np.floor(X / 4), np.floor(Y / 3), 3)) & (Y > g), shaded(COBBLE, .9 + 2.6 * h2(np.floor(X / 6 + (np.floor(Y / 4) % 2) * .5), np.floor(Y / 4), 6) - 1.8 * (np.floor(Y) % 4 == 0)), 0, 1)
        r = random.Random(9)
        for _ in range(60):
            x, y = r.randint(10, 425), r.randint(118, 146)
            p.line([(x, y), (x + r.randint(-3, 3), y - 1)], "#c8a458")
        self.rack(p, 268, 116)
        self.target(p, 392, 134)
        self.dummy(p, 40, 128, 0); self.dummy(p, 340, 130, 0)
        # tents of the overflow, a drum, spare shields
        p.poly([(118, 128), (140, 102), (162, 128)], "#a898a8"); p.poly([(140, 102), (162, 128), (146, 128)], "#786880"); p.poly([(136, 128), (140, 104), (145, 128)], "#2c1c30")
        for z in range(6):
            p.line([(140, 102), (120 + z * 5, 128)], "#c0b4c4" if z < 3 else "#8c7c94")
        p.line([(118, 128), (113, 131)], "#c8b090"); p.line([(162, 128), (167, 131)], "#c8b090")
        self.light(140, 122, 16, 14, LAMP, .5, .06)
        self.barrel(p, 172, 124, .75); self.crate(p, 252, 124, 11, 0)
        self.hearth(p, 293, 138)
        for x in (270, 316):  # logs to sit on
            for j in range(5):
                p.line([(x - 9, 141 + j), (x + 9, 141 + j)], pick(BARK, 3.6 - j * .8)); p.dot(x + 9, 141 + j, BARK[4])
        self.tufts(p, 60, 116, 119, 6, lambda x, y: 190 < x < 244 or 112 < x < 182 or 246 < x < 268, (2, 4)); self.tufts(p, 70, 140, 149, 7, lambda x, y: 180 < x < 330)

    def rack(self, p, x, y):
        beam(p, x, y - 22, x, y, 2); beam(p, x + 26, y - 22, x + 26, y, 2); beam(p, x - 1, y - 18, x + 27, y - 18, 2); beam(p, x - 1, y - 6, x + 27, y - 6, 2)
        for i, a in enumerate(range(x + 4, x + 25, 5)):  # swords and an axe
            if i == 2:
                p.line([(a, y - 25), (a, y - 3)], WOOD[4]); p.poly([(a - 4, y - 25), (a, y - 23), (a, y - 17), (a - 4, y - 16)], "#7c84a4"); p.line([(a - 4, y - 25), (a - 4, y - 16)], "#b0b8d4")
            else:
                p.line([(a, y - 16), (a, y - 2)], "#949cbc"); p.line([(a + 1, y - 16), (a + 1, y - 3)], "#5c6484"); p.line([(a - 2, y - 17), (a + 3, y - 17)], GOLD[3]); p.line([(a, y - 21), (a, y - 18)], "#7c4c34"); p.dot(a, y - 22, GOLD[4])

    def target(self, p, x, y):
        for a in (-9, 9):
            p.line([(x + a, y), (x + a * .3, y - 34)], WOOD[2], w=2)
        for r_, col in ((13, "#c8a868"), (11.5, "#f0ece4"), (8.8, "#c43c40"), (6, "#f0ece4"), (3.4, "#e0a830")):
            p.ell(x - r_, y - 20 - r_, x + r_, y - 20 + r_, col)
        for a, b in ((-1, -21), (3, -17), (-5, -24)):
            p.line([(x + a, y + b), (x + a - 9, y + b - 2)], "#c89c6c"); p.line([(x + a - 9, y + b - 4), (x + a - 7, y + b - 2)], "#f4f4ff"); p.line([(x + a - 9, y + b), (x + a - 7, y + b - 2)], "#f4f4ff")

    def dummy(self, p, x, y, a):
        """A straw man on a post in an old helmet; a: how far he leans."""
        s = lambda j: a * j
        for j in range(12):
            p.rect(x - 1 + s(j), y - j, x + 1 + s(j), y - j, WOOD[2]); p.dot(x - 1 + s(j), y - j, WOOD[4])
        straw = ramp("6c4c28 9c7438 cca050 ecd084")
        for j in range(18):
            q = j / 17
            hw = 5.5 * math.sqrt(max(0, 1 - ((q - .45) / .62) ** 2)) + 1
            for i in range(-int(hw), int(hw) + 1):
                v = 2.6 - 1.7 * (i + hw) / (2 * hw) + .7 * (h2(i, j, 5) - .5) - (j in (4, 11)) * 1.4
                p.dot(x + i + s(12 + j), y - 12 - j, pick(straw, v))
        for i in range(-13, 14):
            if abs(i) > 4:
                p.rect(x + i + s(25), y - 26, x + i + s(25), y - 24, straw[2 if i < 0 else 1]); p.dot(x + i + s(25), y - 26, straw[3])
        for i in (-14, 14):
            for z in (-1, 0, 1):
                p.line([(x + i * .95 + s(25), y - 25), (x + i * 1.12 + s(25), y - 25 + z * 2)], straw[3])
        hx = x + s(34)
        p.ell(hx - 4, y - 39, hx + 4, y - 30, straw[2]); p.rect(hx - 5, y - 40, hx + 5, y - 36, "#8c4c34"); p.ell(hx - 5, y - 43, hx + 5, y - 36, "#a85c38"); p.ell(hx - 4, y - 43, hx + 1, y - 38, "#e09058"); p.rect(hx - 7, y - 36, hx + 7, y - 36, "#6c3428"); p.line([(hx - 7, y - 36), (hx, y - 36)], "#d08050"); p.dot(hx - 2, y - 33, "#2c1c1c"); p.dot(hx + 2, y - 33, "#2c1c1c")
        p.ell(x - 3 + s(20), y - 23, x + 3 + s(20), y - 17, RED[2]); p.ell(x - 1 + s(20), y - 21, x + 1 + s(20), y - 19, "#f0ece4")

    def hearth(self, p, x, g):
        for i in range(9):
            a = math.pi * (i / 8)
            sx, sy = x + 14 * math.cos(a), g + 3.4 * math.sin(a)
            p.ell(sx - 3, sy - 3, sx + 3, sy + 2, STONE[2]); p.ell(sx - 2, sy - 3, sx + 1, sy - 1, STONE[4])
        for a, b in ((-9, 8), (9, -8), (-4, 5), (5, -3)):
            p.line([(x + a, g), (x + b * .4, g - 9)], BARK[2], w=2)
        for i in range(16):
            p.dot(x - 8 + i, g - 1 - (i * 7) % 3, ("#ff7c28", "#ffb040", "#c03c20", "#ffe080")[i % 4], .95)
        self.fires += [(x - 5, g - 2, 1.5, .1), (x + 5, g - 2, 1.4, .6), (x, g - 3, 2.3, .35)]
        self.lamps += [(x, g - 12, 120, 80, FIRE, 1.7, .12, .2), (x, g - 10, 40, 38, FIRE, .7, .2, .5), (x, g + 2, 78, 15, FIRE, 1.0, 0, .2)]

    def move(self, p, t):
        for x, ph in ((61, .0), (371, .4)):
            self.pennant(p, x, 12, t, BLUE, 20, 10, ph, 1, True, 1.0, 24)
        self.drape(p, 170, 66, 9, 30, t, BLUE, .1, "sword"); self.drape(p, 254, 66, 9, 30, t, BLUE, .6, "sword")
        # the recruit: three blows, a breath, three more
        beat = (t * 8) % 1
        striking = t % .5 < .375
        blow = beat if striking else 0
        hit = striking and .35 < beat < .75
        lean = .10 * math.exp(-max(0, beat - .35) * 5) * math.cos((beat - .35) * 14) if striking and beat > .35 else 0
        self.dummy(p, 92, 134, lean)
        x, y = 70, 136
        self.guard(p, x, y, t, 1, False, BLUE, False, False, True)
        if hit:
            p.line([(x + 3, y - 12), (x + 8, y - 13)], "#a4a8c4", w=2); p.line([(x + 8, y - 13), (x + 19, y - 17)], "#f4f6ff"); p.line([(x + 8, y - 12), (x + 18, y - 16)], "#8c94b4")
        else:
            up = min(1, blow * 3) if striking else 0
            p.line([(x + 3, y - 13), (x + 6 - 2 * up, y - 14 - 4 * up)], "#a4a8c4", w=2); p.line([(x + 6 - 2 * up, y - 15 - 4 * up), (x + 7 - 8 * up, y - 27 - 4 * up)], "#f4f6ff"); p.line([(x + 7 - 2 * up, y - 15 - 4 * up), (x + 8 - 8 * up, y - 26 - 4 * up)], "#8c94b4")
        self.hit = (hit, beat)
        # two by the fire
        self.guard(p, 330, 141, t, -1, False, RED, True)
        self.sitter(p, 267, 141, t)
        self.guard(p, 176, 124, t, -1, False, BLUE, True)

    def sitter(self, p, x, y, t):
        nod = .5 + .5 * sin(t)
        p.ell(x - 4, y - 12, x + 4, y, BLUE[1]); p.ell(x - 4, y - 12, x + 1, y - 4, BLUE[2]); p.ell(x - 3, y - 18 + nod, x + 3, y - 11 + nod, "#e8b48c"); p.rect(x - 4, y - 19 + nod, x + 3, y - 16 + nod, "#6c4430")
        p.line([(x + 2, y - 1), (x + 8, y - 2), (x + 8, y + 3)], "#3c3048", w=2); up = 2 if sin(t * 2) > .5 else 0
        p.line([(x + 2, y - 8), (x + 7, y - 8 - up)], BLUE[3], w=2); p.rect(x + 7, y - 11 - up, x + 10, y - 7 - up, "#b88850"); p.line([(x + 7, y - 11 - up), (x + 10, y - 11 - up)], "#fff4dc")

    def spark(self, d, t):
        sparks(d, 293, 128, t, 26, 22, 70, [(255, 224, 130), (255, 150, 60), (230, 84, 44), (130, 50, 50)])
        hit, beat = self.hit
        if hit and beat < .62:  # straw flies
            for i in range(9):
                a = i * 2.4
                r = (beat - .33) * 50 * (.5 + i % 3 * .3)
                d.point((88 + r * math.cos(a) * .8, 116 + r * math.sin(a) * .6), fill=(244, 216, 140))
        self.bats(d, t, 150, 18, 110, 2)


class Tower(Place):
    """The archmage's tower on its crag: violet light in the windows, runes that wake one after another up the stones, three
    orbs circling the roof, a book turning its own pages. Below, a cauldron bubbles green among mushrooms and crooked trees."""
    moon, far, B = (338, 24, 11), 112, 120
    skyc = ("#140a40", "#30186c", "#5c2c98", "#9450b0", "#d07cb4")
    cloud = ("#48248c", "#c888e4", .50, .66)
    low, rim = ("#a070d0", .18), "#d0b0ff"
    X0 = 216

    def paint(self, p):
        g = self.B
        ground(p, peaks(73, 112, ((40, 62, 60), (130, 74, 50), (320, 66, 60), (410, 54, 70)), 4), "#3c2470", "#6844a0", 73, lit=.04, rim="#b080e0", haze=("#a45cb8", .5), slope=1.1, sun=1)
        ground(p, ridge(75, 104, (9, 6), (40, 2)), "#2c1c58", "#4c3480", 75, lit=.10, haze=("#8048a4", .35), sun=1)
        for i, x in enumerate((6, 20, 36, 60, 372, 392, 408, 424)):
            p.tree(fir(34 + i % 3 * 9, "241850 342464 48347c 6448a0", "1c1440 2c2058", i + 3), x, 112, .08)
        # the crag it stands on
        x = np.arange(576)
        top = 128 - 20 * dexp(-(((x - 216) / 62.0) ** 2) ** 2) + ridge(77, 0, (30, 2))
        ground(p, top, "#241c44", "#5c4c8c", 77, "#9c88d0", tex=(26, 9), sun=1, slope=1.2)
        self.spire(p)
        ground(p, 134 + ridge(81, 0, (40, 1.6)), "#1c2c3c", "#3c5c5c", 81, "#6c9484", tex=(70, 5), sun=1)
        for i in range(9):  # steps cut up the crag to the door
            y, x = 109 + i * 4, 217 + i * 2.2 + 2 * math.sin(i)
            w = 8 + i * 1.3
            p.rect(x - w, y, x + w, y + 3, STONE[2]); p.line([(x - w, y), (x + w, y)], STONE[4]); p.line([(x - w, y + 3), (x + w, y + 3)], STONE[0])
        # crooked trees
        self.bare(p, 92, 134, 72, 3, 1); self.bare(p, 372, 135, 84, 5, -1); self.bare(p, 30, 138, 58, 8, 1)
        self.cauldron(p, 300, 138)
        for i, (x, y, s, col) in enumerate(((120, 137, 5, 0), (129, 139, 3, 0), (113, 140, 3, 1), (268, 141, 4, 1), (276, 143, 3, 0), (336, 140, 5, 1), (345, 142, 3, 0), (62, 141, 4, 0), (70, 143, 3, 1), (400, 141, 4, 0), (178, 140, 4, 1), (186, 142, 3, 0))):
            a, b = (("#38c8c0", "#b8fff0"), ("#c858d8", "#ffc4ff"))[col]
            p.rect(x - 1, y - s, x, y, "#d8d0e8", .1); p.ell(x - s, y - s * 2, x + s, y - s + 1, a, .62); p.line([(x - s + 1, y - s), (x + s - 1, y - s)], sh(a, .6), .4); p.dot(x - 1, y - s * 2 + 1, b, 1); p.dot(x + s // 2, y - s * 2 + 2, b, 1)
            self.light(x, y - s, 20, 12, ((.3, 1, .9), (.9, .4, 1))[col], .55, .07, i * .17)
        self.tufts(p, 150, 137, 149, 9, cols=[mixc(LEAF[i], "#5c4c8c", .3) for i in (1, 2, 3, 4)])
        # a signpost that means it
        beam(p, 154, 122, 154, 140, 2); p.rect(143, 121, 165, 129, WOOD[2]); p.line([(143, 121), (165, 121)], WOOD[4]); p.line([(143, 130), (165, 130)], WOOD[0])
        dots(p, 150, 122, [".www.", "wwwww", "wkwkw", ".www.", ".wkw."], {"w": "#ece0d0", "k": "#2c1c20"})

    def spire(self, p):
        m, top, g = self.X0, 46, 112
        st = ramp("2c2050 4c3c80 6c5cac 9484d0 c8bcf4")
        # a turret hung on its left side, a stair window
        self.rounded(p, m - 38, m - 20, 66, 88, st, 85, 6, 5)
        for j in range(12):
            hw = 9 * (1 - j / 12)
            p.line([(m - 29 - hw + j * .5, 88 + j), (m - 29 + hw + j * .5, 88 + j)], pick(st, 2.4 - j * .12))
        self.cone(p, m - 29, 44, 65, 13, PLUM + [c("#e0b0f4")], 86, 1.0, 4, 3, 1.25)
        self.sash(p, m - 32, 71, 6, 9, True, 3, st, (2, 2), tint=("#fff0ff", "#e8a0ff", "#a848e0"), glow=False); self.light(m - 29, 76, 26, 24, VIOLET, .7, .10, .4)
        self.rounded(p, m - 20, m + 20, top, g, st, 87, 8, 6, 1.0, 7)
        for y in (top + 20, top + 43):  # string courses, following the curve
            for i in range(-23, 24):
                p.rect(m + i, y + 2.0 * math.sqrt(max(0, 1 - (i / 23.5) ** 2)), m + i, y + 2.0 * math.sqrt(max(0, 1 - (i / 23.5) ** 2)) + 1, st[4 if i > 4 else 2])
        # its gallery and roof
        p.rect(m - 26, top - 3, m + 26, top + 1, st[2]); p.line([(m - 26, top - 3), (m + 26, top - 3)], st[4]); p.line([(m - 25, top + 2), (m + 25, top + 2)], st[0])
        for x in range(m - 24, m + 25, 6):
            p.rect(x, top + 2, x + 2, top + 6, st[2]); p.line([(x + 2, top + 2), (x + 2, top + 6)], st[4])
        for x in range(m - 25, m + 26, 4):
            p.line([(x, top - 9), (x, top - 4)], GOLD[2])
        p.line([(m - 26, top - 10), (m + 26, top - 10)], GOLD[3])
        for x in range(m - 16, m + 17):  # the lantern room under the roof, all glass
            p.line([(x, top - 16), (x, top - 4)], mixc("#f4d0ff", "#8c38c8", abs(x - m) / 18), .62)
        for x in range(m - 16, m + 17, 8):
            p.line([(x, top - 16), (x, top - 4)], st[1], .1)
        self.light(m, top - 9, 70, 36, VIOLET, .55, .12, .1)
        self.cone(p, m, 3, top - 16, 25, PLUM + [c("#e0b0f4")], 88, 1.05, 5, 4, 1.3)
        for x, y in ((206, 24), (222, 18), (228, 27), (212, 14)):  # stars worked into its tiles
            p.dot(x, y, GOLD[4], .4); p.dot(x - 1, y, GOLD[3], .2); p.dot(x + 1, y, GOLD[3], .2); p.dot(x, y - 1, GOLD[3], .2); p.dot(x, y + 1, GOLD[3], .2)
        for y, w, h in ((top + 8, 9, 12), (top + 30, 9, 12)):
            self.sash(p, m - 4, y, w, h, True, 5, st, (2, 3), tint=("#fff4ff", "#f0b0ff", "#b050e8"), glow=False, cur=False)
            self.light(m, y + 6, 44, 36, VIOLET, .8, .09, y * .01)
        self.door(p, m, g - 2, 7, 20, "#5c3c8c", True, st, 3)
        self.runes = []
        for i in range(8):  # runes winding up the wall
            u = (-.72, -.42, .42, .70, -.60, .55, -.75, .66)[i]
            y = (104, 94, 90, 80, 74, 66, 58, 52)[i]
            self.runes.append((m + u * (20 + 7 * (y - top) / 66), y, i))
        # his telescope, out over the gallery
        p.line([(m + 21, top - 13), (m + 33, top - 21)], GOLD[2], w=3); p.line([(m + 21, top - 14), (m + 33, top - 22)], GOLD[4]); p.line([(m + 23, top - 12), (m + 22, top - 4)], IRON[3]); p.ell(m + 32, top - 24, m + 35, top - 19, "#a8d8ff", .4)

    def bare(self, p, x, y, h, seed, d):
        """A crooked tree with nothing on it but a few owls' thoughts."""
        im, dr = blank(h * 1.6, h + 6)
        r = random.Random(seed)
        bark = ramp("140e24 241a38 3c2e54 5c4a78 8c78a8")

        def grow(a, b, ang, L, w, n):
            e, f = a + math.sin(ang) * L, b - math.cos(ang) * L
            limb(dr, a, b, e, f, w, max(1, w * .62), bark, r, r.uniform(-.2, .2))
            if n:
                for s in (-1, 1) if n > 1 else (-1, 1, .2):
                    grow(e, f, ang + s * r.uniform(.35, .85) + d * .10, L * r.uniform(.58, .78), max(1, w * .60), n - 1)
        cx = h * .8
        grow(cx, h + 4, -d * .22, h * .33, h * .10, 4)
        for z in (-1.0, -.5, .5, 1.0):
            limb(dr, cx + z * h * .05, h - 2, cx + z * h * .17, h + 5, h * .05, 1, bark, r)
        p.stamp(im, x - cx, y - h - 4)
        p.ell(x - h * .02 - 2 + d * -3, y - h * .28, x - h * .02 + 2 + d * -3, y - h * .28 + 6, "#0c0818")

    def cauldron(self, p, x, g):
        for a, b in ((-10, 7), (10, -7), (-4, 2), (5, -3)):
            p.line([(x + a, g), (x + b * .4, g - 5)], BARK[3], w=2)
        for i in range(14):
            p.dot(x - 7 + i, g - 1 - (i * 5) % 3, ("#58ff90", "#c0ffd0", "#20a060")[i % 3], .9)
        for j in range(17):
            q = j / 16
            hw = 12 * math.sqrt(max(0, 1 - ((q - .42) / .62) ** 2)) + (1 if q < .1 else 0)
            for i in range(-int(hw), int(hw) + 1):
                v = 1.0 + 1.6 * i / 12 + .8 * (q < .25) - .5 * q + (abs(i - 5) < 2 and .3 < q < .6) * 1.2
                p.dot(x + i, g - 21 + j, pick(IRON, v))
        p.ell(x - 12, g - 25, x + 12, g - 18, IRON[3]); p.ell(x - 10, g - 24, x + 10, g - 19, "#2cb864", .85); p.ell(x - 7, g - 23.5, x + 6, g - 21, "#8cffb0", .95)
        for s in (-1, 1):
            p.line([(x + s * 12, g - 17), (x + s * 14, g - 14), (x + s * 12, g - 11)], IRON[3])
        self.lamps += [(x, g - 22, 78, 60, GREEN, 1.25, .13, .3), (x, g - 22, 26, 24, GREEN, .6, .20, .7), (x, g + 2, 44, 12, GREEN, .8, 0, .3)]
        self.pot = (x, g - 22)

    def orbs(self, t):
        for i in range(3):
            a = TAU * (t + i / 3)
            yield self.X0 + 47 * math.sin(a), 30 + 9 * math.cos(a) + 2 * sin(t * 2 + i / 3), math.cos(a), ((.75, .45, 1), (.4, .8, 1), (1, .5, .8))[i]

    def orb(self, p, x, y, z, col):
        s = 3.2 + .8 * z
        cc = tuple(int(255 * v) for v in col)
        p.ell(x - s, y - s, x + s, y + s, cc, 1); p.ell(x - s * .6, y - s * .7, x + s * .4, y + s * .3, mixc(cc, "#ffffff", .6), 1); p.dot(x - 1, y - 1, "#ffffff", 1)

    def dyn(self, p, t):
        back = [o for o in self.orbs(t) if o[2] < 0]
        if back:  # the far half of the circle passes behind the tower
            solid = (np.asarray(self.p.ca) > 0) | (np.asarray(self.p.em) > 0)
            q = P()
            for o in back:
                self.orb(q, *o)
            p.paste((np.asarray(q.em) > 0) & ~solid, np.asarray(q.img).astype(np.float64), 1.0, 1)
        super().dyn(p, t)
        for o in self.orbs(t):
            if o[2] >= 0:
                self.orb(p, *o)

    def move(self, p, t):
        for x, y, i in self.runes:
            k = max(0, sin(t * 2 - i / 8)) ** 2
            g = ("#.#.###.#", ".#.###.#.", "###.#.###", "#.##.##.#", ".###..##.", "#..###..#", "##..#..##", ".#.#.###.")[i]
            col = mixc("#6c4cb0", "#f8c8ff", k)
            for z, ch in enumerate(g):
                if ch == "#":
                    p.dot(x - 1 + z % 3, y - 2 + z // 3 * 2 - (z // 3 == 2), col, .2 + .8 * k)
        m = self.X0  # the archmage, up late, crossing his lantern room
        x = m + 11 * sin(t)
        d = 1 if math.cos(TAU * t) > 0 else -1
        for j in range(11):
            hw = .4 + j * .45 if j < 4 else 1.2 if j < 6 else 2 + (j - 6) * .3
            p.line([(x - hw, 31 + j), (x + hw, 31 + j)], "#3c1c60" if j != 4 else "#8c5c7c", .25)
        p.line([(x + d * 2, 38), (x + d * 5, 35)], "#3c1c60", .25)
        # the book, reading itself on the air
        bx, by = 262, 92 + 2.5 * sin(t)
        for s in (-1, 1):
            for i in range(11):
                yy = by + (1.5 if i == 0 else 0) - 2.2 * math.sin(i / 10 * math.pi * .75) - i * .12
                p.line([(bx + s * i, yy), (bx + s * i, yy + 7)], ("#b09cb8" if i < 2 else "#d8c4cc" if i < 4 or i > 8 else "#ece0dc") if i < 10 else "#8c2c6c", .10); p.rect(bx + s * i, yy + 8, bx + s * i, yy + 9, "#b0408c" if i > 1 else "#5c1c4c", .10)
                if 2 < i < 9:
                    for z in (2, 4, 6):
                        if (i + z) % 5:
                            p.dot(bx + s * i, yy + z, "#7c5c84", .1)
        q = (t * 4) % 1  # a page going over
        a = math.pi * q
        for i in range(8):
            p.line([(bx + i * math.cos(a), by - i * math.sin(a) * .7 - i * .2), (bx + i * math.cos(a), by - i * math.sin(a) * .7 - i * .2 + 5)], "#fff4f0", .2)
        x, y = self.pot  # bubbles
        for i in range(5):
            q = (t * 3 + i * .37) % 1
            r = 1 + 1.8 * q
            a = x - 7 + (i * 5) % 14
            if q < .85:
                p.ell(a - r, y - r - q * 2, a + r, y + r - q * 2, "#a8ffc0", 1); p.dot(a - 1, y - r - q * 2 + 1, "#ffffff", 1)
        hop = sin(t * 2) > .92  # a raven on the signpost
        dots(p, 150, 112 - hop, ["..kkk...", ".kekkk..", "ybkkkkk.", "..kkkkkk", "...kkkkkk", "....k.k.."], {"k": "#1c1238", "e": ("#ffe0a0", .9), "y": "#c8a050", "b": "#c8a050"}, t > .5)

    def glow(self, t):
        out = [(x, y, 32, 28, col, .45, .20) for x, y, z, col in self.orbs(t)]
        for x, y, i in self.runes:
            k = max(0, sin(t * 2 - i / 8)) ** 2
            if k > .05:
                out.append((x, y, 13, 11, VIOLET, .9 * k, .10 * k))
        return out + [(258, 94, 24, 18, (1, .75, 1), .35, .12)]

    def heaven(self, rgb, t):
        """Ribbons of violet and green light over the hills."""
        X, Y = V.X, V.Y
        for k, col, a in ((0, "#7c50f0", .55), (1, "#40d0b0", .34)):
            y0 = 40 + k * 14 + 9 * dsin(X * .018 + TAU * t + k * 2) + 5 * dsin(X * .041 - TAU * t + k)
            q = np.clip((y0 - Y) / 30, 0, 1)
            band = np.where(Y < y0, dexp(-q * 3), dexp(-((Y - y0) / 3) ** 2)) * (.45 + .55 * dsin(X * .22 + 3 * dsin(X * .03 + TAU * t)) ** 2) * a * np.clip(np.abs(X - 338) / 90, .1, 1)
            rgb = rgb + arr(col) * band[..., None]
        return rgb

    def breath(self, rgb, L, t):
        x, y = self.pot
        for i in range(10):  # its fumes
            q = (t + i / 10) % 1
            r_ = 3 + q * 11
            a, b = x + 6 * sin(q * 1.5 + t) + q * 9, y - 4 - q * 52
            k = np.clip(1.3 - np.sqrt((V.X - a) ** 2 + (V.Y - b) ** 2) / r_, 0, 1) * .42 * (1 - q)
            rgb = rgb * (1 - k[..., None]) + arr("#58e890") * k[..., None]
        return mist(rgb, L, t, 83, "#b080e0", 126, 9, .34, 40, 8)

    def spark(self, d, t):
        r = random.Random(3)
        for i in range(34):  # motes drifting up round the tower
            q = (t + r.random()) % 1
            x, y = 216 + r.uniform(-64, 64) + 5 * sin(q + i * .1), 118 - q * 96
            if sin(q * 3 + i * .2) > -.3:
                d.point((x, y), fill=((232, 190, 255), (180, 220, 255), (255, 190, 236))[i % 3])
        for x, y, z, col in self.orbs(t):  # sparks trailing the orbs
            if z > 0:
                for j in range(1, 6):
                    a = math.asin(max(-1, min(1, (x - 216) / 47))) - j * .13
                    d.point((216 + 47 * math.sin(a), 30 + 9 * math.cos(a) + (j % 3) - 1), fill=tuple(int(255 * v * (1 - j * .12)) for v in col))
        for i in range(8):
            q = (t * 2 + i / 8) % 1
            d.point((self.pot[0] - 9 + (i * 5) % 18, self.pot[1] - q * 22), fill=(190, 255, 210) if q < .6 else (70, 190, 120))


class Palace(Place):
    """The palace on its rise: gold domes over white towers, banners, rows of lit windows, the great door. Torches burn along
    the outer wall and two guards march past each other below, while the gold catches the moon."""
    moon, far, B = (300, 16, 9), 100, 132
    skyc = ("#0c1450", "#24308c", "#5c50b0", "#b474b0", "#f4a8a0")
    cloud = ("#483c94", "#f0b0c4", .50, .62)
    low, rim = ("#a898d0", .10), "#ccd0ff"
    puddles = ((110, 144, 34, 2.6), (320, 144, 36, 2.6))

    def paint(self, p):
        g = 116
        ground(p, ridge(91, 84, (8, 6), (30, 2)), "#4c4888", "#6c60a0", 91, lit=.04, haze=("#c084b0", .5), sun=1)
        for i, (x, h) in enumerate(((10, 48), (26, 60), (40, 44), (392, 46), (408, 62), (424, 50))):  # cypresses
            tr = fir(h, "182c44 24444c 346058 508468", "1c1c34 2c2c48", i + 1, .13)
            p.tree(tr, x, 118, .35)
        m = 216
        # the wings, two rows of windows and a balustrade of statues
        self.wall(p, 86, 58, 346, g, MARBLE, 93, 14, 6, lit=.92)
        self.course(p, 84, 348, 57, MARBLE, 3); self.course(p, 86, 346, 84, MARBLE)
        for x in range(88, 346, 4):
            p.rect(x, 51, x + 1, 55, MARBLE[3]); p.dot(x + 1, 53, MARBLE[4]); p.line([(x + 2, 51), (x + 2, 55)], MARBLE[0])
        p.rect(86, 49, 346, 50, MARBLE[4])
        for x in (122, 148, 284, 310):  # statues against the sky
            p.rect(x - 3, 46, x + 3, 49, MARBLE[3]); p.line([(x - 3, 46), (x + 3, 46)], MARBLE[4])
            dots(p, x - 4, 32, ["....ll..g", "...dsl.g.", "....sl.g.", "..dsslsg.", ".ddsslsg.", ".d.ssl.g.", "...dsl.g.", "...dssl..", "..ddssl..", "..ddssl..", "..ddssl..", "..dddssl.", "..dddssl.", ".dddddss."], {"d": MARBLE[1], "s": MARBLE[3], "l": MARBLE[4], "g": GOLD[3]}, x > m)
        for s in (-1, 1):
            for i in range(1, 5):
                x = m + s * (47 + i * 14) - 4
                self.sash(p, x, 63, 8, 15, h2(i, s, 3) < .8, 4, MARBLE, (2, 4), glow=i % 2 == 0)
                self.sash(p, x, 90, 8, 15, h2(i, s, 7) < .7, 4, MARBLE, (2, 4), glow=i % 2 == 1)
                if i < 4:
                    self.column(p, x + (9 if s > 0 else -4), 62, 114, 3, MARBLE, .98)
        # the two round towers with their domes
        for a in (56, 324):
            self.rounded(p, a, a + 52, 44, g + 4, MARBLE, a, 11, 6, 1.0, 2)
            p.rect(a - 4, 39, a + 56, 44, MARBLE[3]); p.line([(a - 4, 39), (a + 56, 39)], MARBLE[4]); p.line([(a - 4, 45), (a + 56, 45)], MARBLE[0])
            for x in range(a - 2, a + 56, 5):
                p.rect(x, 41, x + 1, 43, MARBLE[1])
            p.rect(a + 2, 35, a + 50, 38, MARBLE[2]); p.line([(a + 2, 35), (a + 50, 35)], MARBLE[4])
            self.dome(p, a + 26, 35, 24, 22)
            for i, (x, w) in enumerate(((a + 7, 6), (a + 22, 9), (a + 39, 6))):
                for y in (50, 72, 94):
                    self.sash(p, x, y, w, 14, h2(x, y, 5) < .74, w // 2, MARBLE, (2, 3), glow=i == 1)
            for y in (68, 90):
                for i in range(-26, 27):
                    yy = y + 2.4 * math.sqrt(max(0, 1 - (i / 26.5) ** 2))
                    p.rect(a + 26 + i, yy, a + 26 + i, yy + 1, MARBLE[4 if i > 2 else 2]); p.dot(a + 26 + i, yy + 2, MARBLE[0])
        # the middle: great dome on a drum, portico, door
        self.wall(p, 178, 44, 254, g, MARBLE, 95, 13, 6, lit=1.0)
        self.rounded(p, 186, 246, 26, 44, MARBLE, 97, 9, 6, 1.0)
        for i in range(5):
            x = 190 + i * 11 + (i > 2)
            self.sash(p, x, 31, 6, 10, True, 3, MARBLE, (2, 2), sill=False, glow=i == 2)
        p.rect(182, 24, 250, 27, MARBLE[3]); p.line([(182, 24), (250, 24)], MARBLE[4]); p.line([(182, 28), (250, 28)], MARBLE[0])
        self.dome(p, m, 24, 31, 18, ribs=7)
        self.course(p, 174, 258, 44, MARBLE, 4)
        pk = 48
        inside = np.abs(V.X - m) < (V.Y - pk) / 14 * 42
        self.wall(p, 176, pk, 256, 62, MARBLE, 98, 12, 6, clip=inside, eave=0, foot=0, lit=.9); self.gable(p, 178, 254, pk - 1, 62, MARBLE, 5, 4)
        dots(p, 210, 51, ["g..g.g..g", "gg.ggg.gg", "ggggggggg", ".ggrgrgg.", ".ggggggg."], {"g": GOLD[4], "r": RED[2]})
        self.course(p, 174, 258, 62, MARBLE, 3)
        for x in (180, 190, 236, 246):
            self.column(p, x, 67, g - 6, 6)
        for a in range(-17, 18):  # the great arch, coffered, light spilling out of it
            for y in range(70, g + 1):
                yy = min(0, y - 86)
                d = math.sqrt(a * a + yy * yy)
                if d <= 13:
                    col = mixc("#fff0c0", "#e08040", min(1, d / 14))
                    p.dot(m + a, y, col, .85)
                elif d <= 17:
                    p.dot(m + a, y, MARBLE[4 if d > 16 and a > 0 else 3 if a > -6 else 2] if (math.atan2(-yy, a) * 7) % 1 > .12 else MARBLE[1])
        for s in (-1, 1):  # its doors, half open: red leather and gold
            for i in range(9):
                x = m + s * (13 - i)
                y0 = 86 - math.sqrt(max(0, 13 ** 2 - (13 - i) ** 2))
                p.line([(x, y0 + 1), (x, g)], pick(RED, 2.4 - i * .14))
                for y in range(82, g, 9):
                    if y > y0 + 2 and i in (1, 2, 4, 5, 7):
                        p.dot(x, y, GOLD[4 if i in (2, 5) else 3])
                if i == 8:
                    p.line([(x, y0 + 1), (x, g)], GOLD[2])
        p.line([(m, 73), (m, 82)], GOLD[2], .3); p.ell(m - 4, 82, m + 4, 86, "#fff4c8", 1); p.line([(m - 5, 84), (m + 5, 84)], GOLD[2], .5)  # a chandelier in the hall
        self.light(m, 96, 56, 44, WARM, .55, .07, .2)
        self.steps(p, 196, 236, g - 4, 3, 5, 3, MARBLE)
        # the outer wall, battlements, torches
        y0, y1 = 118, self.B
        self.wall(p, -4, y0, 436, y1, GREY, 99, 11, 5, eave=.1, lit=1.02)
        self.course(p, -4, 436, y0, GREY, 2); self.merlons(p, 0, 194, y0, 8, 6, 7, GREY); self.merlons(p, 239, 436, y0, 8, 6, 7, GREY)
        for x in (190, 230):  # gate piers, gilt eagles on them
            p.rect(x, 104, x + 12, y1, MARBLE[2]); p.line([(x + 12, 104), (x + 12, y1)], MARBLE[4]); p.line([(x, 104), (x, y1)], MARBLE[1])
            for y in range(110, y1, 6):
                p.line([(x + 1, y), (x + 11, y)], MARBLE[1])
            p.rect(x - 2, 101, x + 14, 104, MARBLE[3]); p.line([(x - 2, 101), (x + 14, 101)], MARBLE[4])
            dots(p, x, 90, ["g...gg...g..", "gg.gggy.ggg.", "gggggg.gggg.", ".gggggggggg.", "..gggggggg..", "...gggggg...", "....gggg....", "....gggg....", "...gg..gg...", "..gggggggg.."], {"g": GOLD[3], "y": GOLD[4]})
        for x in range(204, 229, 4):  # the gates between them, gilded
            h = 6 - abs(x - 216) // 3
            p.line([(x, 112 - h), (x, y1)], IRON[2]); p.line([(x + 1, 112 - h), (x + 1, y1)], IRON[3]); p.rect(x, 110 - h, x + 1, 112 - h, GOLD[4])
        for y in (114, 126):
            p.rect(203, y, 229, y + 1, GOLD[2]); p.line([(203, y), (229, y)], GOLD[3])
        p.ell(211, 116, 221, 124, GOLD[3]); p.ell(213, 118, 219, 122, RED[1]); p.dot(216, 120, GOLD[4])
        self.cobbles(p)
        for i, x in enumerate((28, 86, 144, 288, 346, 404)):
            self.torch(p, x, 121, i * .17, .68)
        self.glints = ((92, 20), (228, 12), (352, 20), (76, 26), (206, 16), (338, 27), (100, 30), (236, 20))

    def move(self, p, t):
        for a in (56, 324):
            self.pennant(p, a + 26, 2, t, RED, 14, 6, a * .01, 1, True, 1, 4)
        for x, cr, ph in ((165, "crown", .0), (259, "crown", .5)):
            self.drape(p, x, 60, 9, 34, t, RED, ph, cr)
        self.drape(p, 77, 47, 11, 26, t, PLUM, .2, "sun"); self.drape(p, 345, 47, 11, 26, t, PLUM, .7, "sun")
        # two guards marching opposite ways, turning at each end
        k = t * 2 if t < .5 else 2 - t * 2
        q = min(1, max(0, (k - .04) / .92))
        d, go = 1 if t < .5 else -1, .04 < k < .96
        self.guard(p, 352 - 116 * q, 145, t, -d, go, RED, True, rate=12)
        self.guard(p, 80 + 116 * q, 147, t, d, go, RED, True, rate=12)

    def streaks(self):
        return tuple((x, 6, "#ff9848", .14) for x in (28, 86, 144, 288, 346, 404)) + ((216, 10, "#ffd488", .16),)

    def spark(self, d, t):
        for i, (x, y) in enumerate(self.glints):  # gold catching the moon
            q = ((t + i * .125) % 1) * 7
            if q < 1:
                r = int(4 * math.sin(math.pi * q))
                d.line([(x - r, y), (x + r, y)], fill=(255, 250, 220)); d.line([(x, y - r), (x, y + r)], fill=(255, 250, 220))
        for x in (28, 144, 288, 404):
            sparks(d, x, 114, t, 5, 6, 22, [(255, 210, 120), (255, 130, 60)], x)
        self.bats(d, t, 150, 14, 90, 2)
