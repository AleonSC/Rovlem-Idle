"""The dungeons behind the Combat page and on their Slayer posters, in detail: the Troll Cave."""

import math
import random

import numpy as np

from .living_areas_kit import (COL, FIRE, GOLD, IRON, LAMP, TAU, V, W, WOOD, Area, arr, beam, dots, dsin, fbm, flow, ground,
                               h2, mist, mixc, noise, pick, pw, ramp, ridge, sh, shaded, sin, smooth)

GLOW = (.25, .95, .85)


class TrollCave(Area):
    """Under the Troll Hills: Old Mossback sits asleep behind the cook fire, mushrooms in his moss, and now and then opens an eye
    on his soup. The diggers' shaft goes down on the left, with something in it; glowing mushrooms stand round the
    falls on the right."""
    body, moon = None, (216, 0, 9)
    cloud, stars_n, ray, low, fallk = ("#000000", "#000000", 1, 0), 0, 0, ("#6c8c94", .12), 0
    skyc, far = ("#0c1018", "#0c1018"), 100
    amb, rimk, smokec = (.44, .52, .70), .0, "#c4c8b8"
    R = ramp("1c2230 343c4c 545e6c 7c8888 a8b0a4 d0d0bc")
    MOSS = ramp("1c3828 345c30 5c8c34 90b844 c8dc68")
    at_ = 216
    tall = {"cx": 216, "fall": (.62, .78, 1.0), "beam_": "#a8c8ff"}
    side = -1
    # x, foot, how tall, half its cap, which way it leans
    SHROOMS = ((318, 121, 37, 13, -2), (334, 124, 22, 9, 3), (300, 126, 15, 7, -2), (416, 122, 31, 11, 3), (402, 125, 17, 7, -1), (146, 122, 17, 7, -2), (157, 124, 10, 5, 2), (12, 122, 26, 9, 2))

    def edge(self, p):
        pass

    # ---------------------------------------------------------------- the rock
    def tooth(self, p, x, y, w, n, seed, k=1.0, up=False):
        """A stalactite hanging from y, n long (up: a stalagmite standing on y), ringed as the drips left it."""
        d = (y - V.Y) if up else (V.Y - y)
        hw = w * pw(np.clip(1 - np.clip(d, 0, n) / n, 0, 1), .8) * (.92 + .16 * h2(np.floor(d / 4), 1, seed))
        u = (V.X - x) / np.maximum(hw, .4)
        m = (np.abs(u) <= 1) & (d >= -2) & (d < n)
        v = 2.5 - 1.5 * u - 1.0 * (np.floor(d) % 5 == 0) + .8 * (h2(V.X // 2, V.Y // 2, seed) - .5) + .6 * (d > n * .6)
        p.paste(m, shaded(self.R, v) * k, 0, 1)

    def pillar(self, p, x, w, y0, y1, seed, k=1.0):
        """Where a stalactite met its stalagmite: narrow in the middle."""
        q = np.clip((V.Y - y0) / (y1 - y0), 0, 1)
        hw = w * (.62 + 1.1 * (q - .45) ** 2 * 2) * (.94 + .12 * noise(seed, V.X * 0, V.Y, 20, 5))
        u = (V.X - x) / hw
        m = (np.abs(u) < 1) & (V.Y >= y0) & (V.Y <= y1)
        self.stone(p, m, self.R, seed, (10, 9), 2.0, k, 1, -1.3 * u - .9 * (np.floor(V.Y + 2 * dsin(V.X * .4)) % 9 < 1), .8)

    def paint(self, p):
        X, Y = V.X, V.Y
        self.sun = -1
        self.eyes, self.drips = [], ((60, 26), (188, 30), (268, 26), (346, 34))
        # the far wall, sunk in the dark, and two halls going on behind it
        self.stone(p, Y > V.top - 1, self.R, 3, (19, 15), 1.7, .46, .6, .9 * (fbm(4, X, Y, 9, 30, 2) - .5))
        for x, w, h, g in ((250, 40, 66, 118), (356, 46, 74, 120)):
            u = np.sqrt(((X - x) / w) ** 2 + (np.minimum(0, Y - g + h * .4) / (h * .6)) ** 2) + .12 * (noise(7, X, Y, 60, 8) - .5)
            p.paste((u < 1) & (Y < g + 4), shaded(ramp("080c14 101824 1c2838 2c3c4c"), 3.4 * np.clip(u - .45, 0, 1) + .6 * h2(X // 4, Y // 3, 3) - .2), 0, .8)
        # the near wall: heaped rock on both flanks and over the middle
        roof = 18 + ridge(12, 0, (9, 8), (26, 4)) + 15 * pw(np.clip(np.abs(COL - 216) / 216.0, 0, 1), 2.0)
        T = roof[np.clip(X.astype(int), 0, 575)]
        flank = np.maximum(108 - X * 1.0, 0) * .5
        d = T - Y
        if self.up:  # no roof here: the shaft goes up to a hole in the hill
            side = 50 + 9 * noise(5, X * 0, Y, 20, 24) + 7 * noise(6, X * 0, Y, 30, 9) - 24 * smooth(20, -60, Y)
            q = np.abs(X - 216) - side
            self.stone(p, (q > 0) & (Y < 112), self.R, 21, (15, 13), 2.0, 1.0, .9, -1.1 * np.sign(X - 216) * (X < 216) + 1.5 * np.clip(1 - q / 5, 0, 1) - .5)
            hole = np.sqrt(((X - 224) / 34) ** 2 + ((Y + 100) / 17) ** 2) + .25 * (noise(8, X, Y, 70, 7) - .5)
            lid = Y < -78 + 10 * noise(9, X, Y * 0, 40, 1)
            self.stone(p, lid & (hole > 1), self.R, 23, (13, 9), 1.9, .9, .9, 1.4 * np.clip(1 - (hole - 1) / .3, 0, 1))
            p.paste(hole <= 1, shaded(ramp("2c4c94 4c78c0 7ca4e0 b4d0f4"), 3.2 * np.clip((Y + 114) / 30, 0, 1) + .5 * h2(X // 6, Y // 2, 4)), .55, .2)
            self.hole = hole <= 1
        else:
            self.stone(p, (d > 0), self.R, 21, (15, 12), 2.0, .92, .9, 1.3 * np.clip(1 - d / 5, 0, 1) - .8 * np.clip(d / 40, 0, 1))
            for i, (x, w, n) in enumerate(((22, 7, 26), (42, 5, 15), (58, 8, 32), (76, 5, 17), (116, 6, 22), (134, 4, 13), (148, 8, 34), (170, 5, 17), (252, 5, 16), (268, 8, 32), (284, 5, 18), (304, 6, 24), (330, 5, 15), (346, 8, 34), (398, 7, 26), (414, 5, 15))):
                self.tooth(p, x, roof[x] - 3, w, n, 60 + i, (.9, 1.0, .8)[i % 3])
        for i, (x, w, k) in enumerate(((128, 15, .92), (282, 14, .84), (432, 26, 1.0), (0, 22, .95))):
            if self.up:
                continue
            self.pillar(p, x, w, 0, 122, 31 + i, k)
        self.shaft(p, 74, 122)
        if self.up:
            self.chimney(p)
        else:
            self.falls(p, 366, 121)
        # the floor
        ground(p, 120 + ridge(17, 0, (26, 1.6)), "#262e3a", "#66706c", 17, "#98a48c", tex=(70, 4), sun=-1)
        r = random.Random(8)
        flat = self.stone
        flat(p, (Y > 124 + 2 * noise(18, X, Y * 0, 50, 1)), self.R, 19, (17, 5), 1.9, .86, 1, -.4 * np.clip((Y - 128) / 20, 0, 1), .7)
        for i in range(120):  # moss and grit
            x, y = r.randint(2, 430), r.randint(124, 147)
            p.line([(x, y), (x + r.randint(1, 5), y)], (self.MOSS[1], self.MOSS[2], self.R[4], self.R[1])[i % 4], 0, .9)
        if not self.up:
            self.pool(p, 372, 134)
        self.boss(p, self.at_, 122)
        self.pot(p, self.at_, 138)
        for i, (x, y, w, h) in enumerate(((112, 128, 24, 13), (276, 129, 26, 14), (182, 140, 16, 8), (256, 141, 13, 7), (430, 138, 30, 18), (4, 140, 26, 15))):
            self.rock(p, x, y, w, h, self.R, 70 + i, 1.0, (8, 6), self.MOSS[1:])
        for i, (x, y, w, n) in enumerate(((290, 126, 5, 17), (134, 127, 4, 14), (424, 128, 6, 20))):
            self.tooth(p, x, y, w, n, 80 + i, 1.0, True)
        for s in self.SHROOMS:
            self.shroom(p, *s)
        if not self.up:
            self.loot(p, 36, 137)
            self.ribs(p, 298, 142)
        for a, b in ((180, 147), (240, 146), (262, 133), (112, 146)):  # gnawed bones
            p.line([(a, b), (a + 9, b - 2)], "#dcd4b8"); p.ell(a - 1, b - 1, a + 1, b + 1, "#fff8dc"); p.ell(a + 8, b - 3, a + 10, b - 1, "#fff8dc")
        self.totem(p, 170, 130); self.barrel(p, 262, 128, .8); self.crate(p, 103, 131, 12, 0)
        self.hound(p, 146, 144)
        self.hang = ((170, -2, 40, .0), (264, -34, 34, .35), (186, -70, 20, .7)) if self.up else ((40, 12, 30, .0), (110, 8, 40, .3), (168, 2, 46, .55), (300, 8, 42, .8))

    def shaft(self, p, x, g):
        """The way down, dug and propped by trolls: crooked logs, a skull over it, a lamp a long way in."""
        X, Y = V.X, V.Y
        self.rock(p, x, g + 3, 128, 92, self.R, 41, 1.0, (15, 12), self.MOSS[:3], square=3.4)
        u = np.maximum(np.abs(X - x) / 25, np.sqrt(((X - x) / 25) ** 2 + (np.minimum(0, Y - g + 26) / 26) ** 2))
        p.paste((u < 1) & (Y < g + 3) & (Y > g - 54), shaded(ramp("06080e 101420 241e24 443028 6c4830"), 4.4 * np.clip(u - .25, 0, 1) + .8 * h2(X // 4, Y // 3, 3) - .3), 0, 1)
        for i in range(4):  # steps going down into it
            p.rect(x - 17 + i * 3, g - 1 - i * 4, x + 17 - i * 3, g + 1 - i * 4, sh(self.R[3], .95 - i * .2)); p.line([(x - 17 + i * 3, g - 1 - i * 4), (x + 17 - i * 3, g - 1 - i * 4)], sh(self.R[4], .95 - i * .2))
        p.rect(x + 5, g - 30, x + 7, g - 26, "#ffb84c", .8); p.dot(x + 6, g - 28, "#fff4c0", 1); self.light(x + 6, g - 28, 24, 24, LAMP, .8, .10, .1)
        beam(p, x - 27, g - 46, x - 24, g + 3, 6); beam(p, x + 27, g - 46, x + 25, g + 3, 6); beam(p, x - 36, g - 48, x + 35, g - 51, 7)
        p.line([(x - 23, g - 32), (x - 10, g - 47)], WOOD[2], w=4); p.line([(x - 23, g - 33), (x - 10, g - 48)], WOOD[4]); p.line([(x + 24, g - 32), (x + 12, g - 47)], WOOD[1], w=4); p.line([(x + 24, g - 33), (x + 12, g - 48)], WOOD[3])
        for a, b in ((-27, -46), (26, -48)):  # rope lashing
            for j in range(4):
                p.line([(x + a - 4, g + b - 3 + j * 2), (x + a + 4, g + b - 5 + j * 2)], ("#c8a868", "#8c6c40")[j % 2])
        dots(p, x - 7, g - 62, ["h.............h", "hh...bbbbb...hh", ".hhbbbbbbbbbhh.", "..hbbbbbbbbbh..", "...bkkbbbkkb...", "...bkkbbbkkb...", "...bbbbkbbbb...", "....bbkkkbb....", "....bbbbbbb....", ".....b.b.b....."], {"b": "#ece4c8", "h": "#a89470", "k": "#1c1420"})
        for s, col in ((-1, "#c4482c"), (1, "#c4482c")):  # a rag on either horn
            p.poly([(x + s * 30 - 3, g - 47), (x + s * 30 + 3, g - 47), (x + s * 30 + 1, g - 33), (x + s * 30 - 2, g - 36)], col); p.line([(x + s * 30 - 3, g - 47), (x + s * 30 - 2, g - 36)], "#ec7848")
        self.eyes = [(x - 9, g - 15, .0), (x + 9, g - 9, .45)]

    def falls(self, p, x, g):
        """Water out of a crack in the rock, over a lip, into a pool."""
        self.rock(p, x, g + 3, 104, 86, self.R, 51, .9, (14, 11), self.MOSS[:3], square=3.0)
        self.fallx, self.fally = x, 40
        X, Y = V.X, V.Y
        for y, w in ((40, 13), (73, 17)):  # its lips
            p.paste((np.abs(X - x) < w) & (np.abs(Y - y) < 2.5 + 1.5 * h2(X // 3, 1, y)), shaded(self.R, 3.4 - (Y - y) * .6), 0, 1)
            p.paste((np.abs(X - x) < w) & (Y < y - 1) & (Y > y - 4), shaded(self.MOSS, 2.0 + 1.6 * h2(X, Y, 3)), 0, 1)

    def pool(self, p, x, y):
        X, Y = V.X, V.Y
        self.pond = q = ((X - x) / 50) ** 2 + ((Y - y) / 9) ** 2 + .18 * (noise(29, X, Y, 60, 5) - .5)
        p.paste(q < 1.28, shaded(self.R, 3.4 + .8 * (h2(X // 4, Y // 3, 5) - .5) - 1.8 * (Y > y + 2)), 0, 1)
        p.paste(q < 1, shaded(ramp("08283c 0c4458 187488 38a8b0"), 2.6 - 2.2 * (1 - np.clip(q, 0, 1)) + .4 * h2(X // 6, Y, 2)), .16, 1)

    def chimney(self, p):
        """The upright view: up the shaft to the hole in the hill, a rope bridge, mushrooms on their ledges, roots."""
        r = random.Random(4)
        for i, (x, y, w) in enumerate(((160, -6, 34), (276, -26, 38), (156, -58, 30))):
            self.rock(p, x, y + 9, w * 1.6, 13, self.R, 90 + i, .95, (9, 6), self.MOSS[1:], base=2.4)
        for s in ((168, -3, 17, 7, 2), (178, 1, 10, 5, 3), (268, -23, 20, 8, -2), (258, -19, 11, 5, -2), (164, -55, 13, 6, 2)):
            self.shroom(p, *s)
            self.up_shrooms = getattr(self, "up_shrooms", ()) + (s,)
        y = lambda x: 22 + 11 * (1 - ((x - 216) / 62) ** 2)  # the bridge, sagging
        for x in range(156, 278, 5):
            p.poly([(x, y(x)), (x + 4, y(x + 4)), (x + 4, y(x + 4) + 3), (x, y(x) + 3)], WOOD[2 + (x // 5) % 2]); p.line([(x, y(x)), (x + 3, y(x + 3))], WOOD[4])
            if x % 2:
                p.line([(x + 1, y(x) - 11), (x + 1, y(x))], "#a08858")
        for o, c in ((-11, "#c8ac70"), (-10, "#7c6040")):
            for x in range(154, 280):
                p.dot(x, y(x) + o, c)
        for x in (184, 200, 214, 233, 248, 262):  # roots from the hill
            a, b = x, -92.0
            for j in range(r.randint(14, 40)):
                p.dot(a, b, "#6c5038"); p.dot(a + 1, b, "#3c2c28"); b += 1; a += r.choice((-.5, 0, 0, .5))
        self.light(222, -86, 90, 70, (.55, .74, 1.0), 1.5, .16); self.light(218, -30, 70, 90, (.45, .62, 1.0), .7, .03)

    # ---------------------------------------------------------------- what stands in it
    def shroom(self, p, x, y, h, w, lean):
        """A glowing mushroom: pale stem, lit gills, a spotted cap."""
        C = ramp("0c4c5c 148c94 30c8bc 7cf0d8 d4fff0")
        for j in range(h):
            q = j / h
            a = x + lean * q * q
            hw = max(1, w * (.30 - .12 * q))
            for i in range(-int(hw), int(hw) + 1):
                p.dot(a + i, y - j, pick(("#5c8c8c", "#94c0b4", "#d0ecd8", "#f0fff0"), 2.2 - 1.6 * i / (hw + 1) - .8 * (q > .8)), .12)
        a, b = x + lean, y - h
        ch = w * .85
        for i in range(-w, w + 1):  # gills
            p.line([(a + i, b), (a + i, b + 1.5 - 1.5 * (i / w) ** 2)], C[4 if i % 2 else 3], .75)
        for j in range(int(ch) + 1):
            hw = w * math.sqrt(max(0, 1 - (j / (ch + .5)) ** 2))
            for i in range(-int(hw), int(hw) + 1):
                p.dot(a + i, b - 1 - j, pick(C, 1.4 - 1.0 * i / w + 1.5 * j / ch - .8 * (abs(i) >= int(hw) and i > 0)), .42)
        for u, v, s in ((-.45, .35, .15), (.1, .62, .18), (.5, .28, .13), (-.1, .2, .1)):
            p.ell(a + u * w - s * w, b - 1 - v * ch - s * w * .7, a + u * w + s * w, b - 1 - v * ch + s * w * .7, "#e8fff4", .7)

    def boss(self, p, x, g):
        """Old Mossback, sitting: a hill of a troll, moss and two mushrooms on his head, his fists on the floor."""
        X, Y = V.X, V.Y
        S = ramp("141c20 2c4040 486058 6c8874 94ac88 c0cc9c")
        def part(cx, cy, rx, ry, seed, base=2.3, sq=2.0, k=1.0):
            u, v = (X - cx) / rx, (Y - cy) / ry
            q = pw(np.abs(u), sq) + pw(np.abs(v), sq)
            m = (q < 1) & (Y < g + 2)
            lit = -.7 * u + .35 * v - 2.2 * (q > .90) + .5 * (fbm(seed, X, Y, 120, 4, 2) - .5) - .5 * (h2(X // 2, Y // 2, seed) > .9)
            p.paste(m, shaded(S, base + lit) * k, 0, 1)
            return m
        part(x, g - 26, 50, 42, 41, 1.7, 2.6, .9)                                  # his back
        part(x - 45, g - 32, 19, 23, 42, 2.1); part(x + 45, g - 32, 19, 23, 43, 1.7)
        belly = part(x, g - 13, 36, 24, 44, 2.7)
        m = belly & (np.abs(Y - g + 9) < 4.5)
        p.paste(m, shaded(ramp("2c1c18 5c3824 8c5c34 c08c4c"), 2.2 - .4 * np.abs(Y - g + 10) - .5 * (X % 7 < 1)), 0, 1)
        p.rect(x - 5, g - 14, x + 5, g - 4, GOLD[2]); p.rect(x - 4, g - 14, x + 4, g - 13, GOLD[4]); p.poly([(x, g - 12), (x + 3, g - 9), (x, g - 6), (x - 3, g - 9)], "#5c3820")
        for s in (-1, 1):                                                          # arms, down to the floor
            part(x + s * 51, g - 16, 11, 17, 45 + s, 2.3 - .3 * s)
            part(x + s * 52, g - 3, 14, 9, 47 + s, 2.6 - .3 * s)
            for i in range(4):
                a = x + s * 52 - 10 + i * 6
                p.ell(a, g - 4, a + 5, g + 2, S[3 if s < 0 else 2]); p.line([(a + 1, g - 4), (a + 3, g - 4)], S[5 if s < 0 else 4]); p.line([(a + 5, g - 3), (a + 5, g + 1)], S[0]); p.rect(a + 1, g + 1, a + 3, g + 2, "#d8d0a8")
        hy = g - 50
        for s in (-1, 1):                                                          # ears
            p.poly([(x + s * 24, hy - 8), (x + s * 41, hy - 14), (x + s * 27, hy + 5)], S[1]); p.poly([(x + s * 25, hy - 6), (x + s * 37, hy - 12), (x + s * 27, hy + 2)], S[4 if s < 0 else 3]); p.poly([(x + s * 27, hy - 5), (x + s * 34, hy - 10), (x + s * 28, hy)], S[2])
        p.ell(x + 34, hy - 6, x + 38, hy - 1, GOLD[3])
        part(x, hy, 29, 22, 49, 2.8, 2.5)                                          # head
        part(x, hy + 14, 25, 11, 50, 3.0, 2.4)                                     # jaw
        p.poly([(x - 24, hy - 5), (x - 6, hy - 1), (x + 6, hy - 1), (x + 24, hy - 5), (x + 22, hy - 11), (x - 22, hy - 11)], S[3]); p.line([(x - 22, hy - 11), (x + 22, hy - 11)], S[4]); p.line([(x - 23, hy - 4), (x - 6, hy), (x + 6, hy), (x + 23, hy - 4)], S[0])
        for s in (-1, 1):
            p.ell(x + s * 13 - 7, hy - 3, x + s * 13 + 7, hy + 5, S[0]); p.ell(x + s * 13 - 6, hy - 2, x + s * 13 + 6, hy + 4, S[2]); p.line([(x + s * 13 - 5, hy + 3), (x + s * 13 + 5, hy + 3)], S[0])
            p.line([(x + s * 13 - 4, hy + 6), (x + s * 13 + 5, hy + 7)], S[1])
        p.poly([(x - 4, hy - 2), (x + 4, hy - 2), (x + 8, hy + 9), (x + 3, hy + 12), (x - 3, hy + 12), (x - 8, hy + 9)], S[3]); p.poly([(x - 4, hy - 2), (x, hy - 2), (x - 1, hy + 10), (x - 8, hy + 9)], S[5]); p.line([(x + 4, hy - 1), (x + 9, hy + 9), (x + 4, hy + 13), (x - 4, hy + 13), (x - 9, hy + 9)], S[1]); p.line([(x - 6, hy + 8), (x - 3, hy + 3)], "#dce4b4"); p.rect(x - 5, hy + 10, x - 3, hy + 11, S[0]); p.rect(x + 3, hy + 10, x + 5, hy + 11, S[0])
        p.line([(x - 19, hy + 16), (x - 8, hy + 15), (x + 8, hy + 15), (x + 19, hy + 16)], S[0], w=2)
        for s in (-1, 1):
            p.poly([(x + s * 13 - 3, hy + 16), (x + s * 13 + 3, hy + 16), (x + s * 15, hy + 5)], "#e8dcb8"); p.line([(x + s * 13 - 2, hy + 16), (x + s * 15 - 1, hy + 6)], "#fffbe4")
        # the moss: a mat over his head and shoulders, hanging in strands
        top = lambda q: hy - 21 * np.sqrt(np.clip(1 - (q / 31) ** 2, 0, 1))
        head = top(X - x)
        d = Y - head
        hang = 7 + 9 * pw(np.clip(np.abs(X - x) / 31, 0, 1), 2.0) + 7 * h2(X // 2, 1, 5)
        m = (np.abs(X - x) < 31) & (d > -4 - 3 * noise(52, X, Y * 0, 90, 1)) & (d < hang)
        for cx, cy, rx in ((x - 42, g - 47, 20), (x + 43, g - 46, 19)):
            e = (np.abs(X - cx) < rx) & (Y > cy - 9 * np.sqrt(np.clip(1 - ((X - cx) / rx) ** 2, 0, 1)) - 2 * h2(X // 2, 2, 6)) & (Y < cy + 9 * h2(X // 2, 3, 8) + 1)
            m = m | e
        n = fbm(53, X, Y, 90, 5, 3)
        p.paste(m, shaded(self.MOSS, 1.2 + 3.0 * (n - .28) + .9 * (h2(X, Y, 7) - .5) + 1.0 * np.clip(1 - (d + 3) / 7, 0, 1) - .9 * (h2(X // 2, 1, 5) > .7) * (d > 5)), 0, 1)
        for a, h, w, cols in ((-12, 9, 9, "7c1c1c b8342c e85c44 ffa07c"), (15, 7, 7, "8c4014 cc6c24 f09c48 ffd08c")):  # and his mushrooms
            cc, b = ramp(cols), hy - 21 + abs(a) * .18
            p.rect(x + a - 2, b - h, x + a + 2, b + 2, "#d8ccb0"); p.rect(x + a + 1, b - h, x + a + 2, b + 2, "#a08c74")
            for j in range(int(w * .85) + 1):
                hw = w * math.sqrt(max(0, 1 - (j / (w * .85 + .5)) ** 2))
                for i in range(-int(hw), int(hw) + 1):
                    p.dot(x + a + i, b - h - j, pick(cc, 1.6 - 1.2 * i / w + 1.0 * j / w))
            for u, v in ((-.5, .3), (.1, .55), (.5, .2)):
                p.rect(x + a + u * w - 1, b - h - v * w - 1, x + a + u * w, b - h - v * w, "#fff4dc")
        for a, b in ((-46, -56), (38, -54), (50, -50), (-34, -53)):                # little ones on his shoulders
            p.rect(x + a, g + b, x + a, g + b + 2, "#d8ccb0"); p.line([(x + a - 1, g + b - 1), (x + a + 1, g + b - 1)], "#f0a850"); p.dot(x + a, g + b - 2, "#ffd890")
        self.eye = (x, hy + 1)
        self.S = S

    def pot(self, p, x, g):
        """The soup: a black iron pot on a ring of stones."""
        for a in range(-22, 23, 7):
            p.ell(x + a - 4, g - 3 - (22 - abs(a)) // 9, x + a + 4, g + 3, self.R[1]); p.ell(x + a - 4, g - 3 - (22 - abs(a)) // 9, x + a + 2, g, self.R[3])
        for a, b in ((-15, 5), (14, -5), (-8, 9), (9, -9)):
            p.line([(x + a, g - 1), (x + b, g - 6)], WOOD[1], w=3); p.line([(x + a, g - 2), (x + b, g - 7)], WOOD[3])
        for i in range(27):
            p.dot(x - 13 + i, g - 2 - (i * 5) % 4, ("#ff7c28", "#ffc050", "#c03c20")[i % 3], .95)
        for s in (-1, 1):
            p.line([(x + s * 21, g), (x + s * 17, g - 27)], IRON[1], w=2); p.line([(x + s * 21 - 1, g), (x + s * 17 - 1, g - 27)], IRON[3])
        for j in range(18):
            q = j / 17
            hw = 16 * math.sqrt(max(0, 1 - ((q - .36) / .70) ** 2))
            for i in range(-int(hw), int(hw) + 1):
                p.dot(x + i, g - 26 + j, pick(IRON, 1.7 - 1.3 * i / 16 - .4 * q + (abs(i + 8) < 2 and .2 < q < .6) * 1.6 + (q > .85) * .5))
        p.ell(x - 17, g - 29, x + 17, g - 23, IRON[2]); p.line([(x - 15, g - 28), (x + 5, g - 29)], "#c0c8dc"); p.ell(x - 14, g - 28, x + 14, g - 24, "#788c30"); p.ell(x - 11, g - 28, x + 8, g - 25, "#a8c048")
        p.line([(x + 6, g - 26), (x + 15, g - 42)], "#d8d0b4", w=2); p.ell(x + 13, g - 45, x + 17, g - 41, "#fff8e0")  # a bone in it
        for i, (a, s) in enumerate(((-13, 1.0), (-7, 1.5), (0, 1.7), (7, 1.5), (13, 1.0))):
            self.fires.append((x + a, g - 1, s, i * .23))
        self.lamps += [(x, g - 12, 128, 88, FIRE, 1.85, .10, .1), (x, g - 8, 48, 34, FIRE, .8, .20, .4), (x, g + 4, 80, 16, FIRE, 1.0, 0, .2)]
        self.smokes = ((x - 5, g - 28), (x + 7, g - 28))
        self.pot_ = (x, g - 27)

    def totem(self, p, x, g):
        beam(p, x, g - 42, x, g, 3)
        for i, y in enumerate((g - 40, g - 30)):
            dots(p, x - 4, y, [".bbbbbbb.", "bbbbbbbbb", "bkkbbbkkb", "bkkbbbkkb", "bbbbkbbbb", ".bbbbbbb.", "..b.b.b.."], {"b": ("#f0e8cc", "#d4c8a4")[i], "k": "#241c20"})
        for s, col in ((-1, "#d85838"), (1, "#38a898")):
            p.poly([(x + s * 2, g - 41), (x + s * 10, g - 53), (x + s * 6, g - 41)], col); p.line([(x + s * 2, g - 41), (x + s * 10, g - 53)], mixc(col, "#ffffff", .4))

    def loot(self, p, x, g):
        """What the diggers brought up: a heap of ore and coin, gems in it, a pick across it."""
        r = random.Random(5)
        for i in range(520):
            a = r.gauss(0, 13)
            top = 21 * max(0, 1 - (abs(a) / 34) ** 1.4)
            y = g - r.uniform(0, 1) ** .7 * top
            p.rect(x + a, y, x + a + 1, y + 1, r.choice((GOLD[1], GOLD[2], GOLD[3], GOLD[2])), .10); p.dot(x + a, y, r.choice((GOLD[4], GOLD[3], "#fff4c0")), .25)
        self.gems = []
        for a, b, cols, em in ((-11, -8, "0c5068 28a8c8 70e8f4 b8fcff ffffff", (.35, .9, 1)), (3, -16, "442070 8c44d0 c488f8 e8c8ff ffffff", (.76, .45, 1)), (14, -6, "701c28 c43440 f87870 ffc8b8 ffffff", (1, .4, .4))):
            for c, w, h, l in ((-3, 4, 7, -3), (3, 4, 8, 3), (0, 5, 11, 0)):
                self.shard(p, x + a + c, g + b + 2, w, h, l, ramp(cols), .3, .7)
            self.gems.append((x + a, g + b - 5, em))
        p.line([(x + 26, g + 1), (x + 12, g - 27)], WOOD[2], w=2); p.line([(x + 25, g + 1), (x + 11, g - 27)], WOOD[4]); p.line([(x + 2, g - 26), (x + 11, g - 30), (x + 21, g - 26)], "#b4bcd4", w=2)

    def ribs(self, p, x, g):
        """What's left of something larger."""
        p.line([(x - 4, g - 15), (x + 12, g - 20), (x + 34, g - 13)], "#c4bc9c", w=3); p.line([(x - 4, g - 16), (x + 12, g - 21), (x + 34, g - 14)], "#f4ecd0")
        for i in range(5):
            a, h = x + 2 + i * 7, 17 - abs(i - 1.6) * 1.6
            p.line([(a, g - 17), (a - 4, g - h * .5), (a - 1, g)], "#a89c80", w=2); p.line([(a - 1, g - 17), (a - 5, g - h * .5), (a - 2, g)], "#ece4c4")

    def hound(self, p, x, g):
        """A cave hound asleep in the warm, chin on its paws, facing the fire."""
        F = ramp("1c1418 4c3830 7c5c48 ac8464 dcb890")
        rows = ["........................aa....", ".......................abba...", "......sss.s.s..........abca.aa", "....sscccccscs.s......acccaabb", "...scddddddccccsccaaaacdddccba", "..accddddddddcccccccccddddddca", ".acccdddccddddccbccccddkkddddca", ".accddcccccddddcbcbccdddkddeedka",
                "accddccbccccdddcbbcbccddddddddda", "accdcccbbcccccdcbbbcbccccccceeca", "accccccbbbcccccbbbbbccddddeccca.", ".abbbbccccbbbbbbbccddddeaddde...", "..aaaaaaaaaaaaaaaaaaaaaaaaaaa..."]
        p.ell(x - 18, g - 2, x + 18, g + 2, "#14121a")
        dots(p, x - 16, g - 12, rows, {"a": F[0], "b": F[1], "c": F[2], "d": F[3], "e": F[4], "k": "#1c1014", "s": "#2c2024"})

    # ---------------------------------------------------------------- what moves
    def swing(self, i, t):
        x, y, l, ph = self.hang[i]
        a = .16 * sin(t + ph)
        return x, y, math.floor(x + l * math.sin(a)), math.floor(y + l * math.cos(a))

    def move(self, p, t):
        for i in range(len(self.hang)):
            x0, y0, x, y = self.swing(i, t)
            top = y0 - (30 if y0 > -60 else 14)
            p.line([(x0, top), (x0, y0)], "#8c7048"); p.line([(x0, y0), (x, y - 4)], "#b09060"); self.head(p, x, y)
        q = t % 1
        # one eye, then both, look down at the soup
        x, y = self.eye
        l = float(smooth(.10, .17, np.array(q)) * (1 - smooth(.80, .87, np.array(q)))) * (0 if .44 < q < .47 else 1)
        r = float(smooth(.30, .37, np.array(q)) * (1 - smooth(.74, .81, np.array(q)))) * (0 if .44 < q < .47 else 1)
        self.o = (l, r)
        for s, o in ((-1, l), (1, r)):
            hh = 3.4 * o
            if hh > .6:
                p.ell(x + s * 13 - 5, y - hh + 1, x + s * 13 + 5, y + hh, "#ffb428", .95); p.ell(x + s * 13 - 3, y - hh * .7 + 1, x + s * 13 + 3, y + hh * .6, "#ffec80", 1)
                p.rect(x + s * 13 - s, y - hh * .3 + 1, x + s * 13 - s + 1, y + hh * .8, "#201410")
        # breath from his nose
        for i in range(2):
            b = (t * 2 + .1 + i * .02) % 1
            if b < .4:
                for s in (-1, 1):
                    p.dot(x + s * (5 + b * 16), y + 12 + b * 9, "#a8b8b0")
        for a, b, ph in self.eyes:  # something on the stairs
            e = (t + ph) % 1
            if .08 < e < .40 and not .22 < e < .245:
                p.rect(a - 4, b, a - 3, b + 1, "#ffa030", 1); p.rect(a + 2, b, a + 3, b + 1, "#ffa030", 1)
        x, y = self.pot_
        for i in range(5):
            b = (t * 4 + i * .37) % 1
            if b < .75:
                a = x - 10 + (i * 9) % 19
                p.ell(a - 1 - b, y - b * 2, a + 1 + b, y + 2 - b * 2, "#d0e070"); p.dot(a, y - b * 2, "#f8ffc0")
        if self.up:
            return
        x, y0 = self.fallx, self.fally
        X, Y = V.X, V.Y
        for y, w, h in ((y0, 7, 33), (y0 + 33, 11, 62)):
            m = (np.abs(X - x + 1.2 * dsin(Y * .13 + y)) < w + (Y - y) * .05 + 1.4 * (h2(X, np.floor(Y / 5), 3) - .5)) & (Y > y) & (Y < y + h - 1)
            n = flow(63, t, 0, 60, 150, 15, 2)
            p.paste(m, shaded(ramp("0c3c54 1c7088 4cb0c4 b0ecec f8ffff"), 1.2 + 7.5 * (n - .40) + .8 * (Y > y + h - 9) - 1.0 * (np.abs(X - x) > w - 1)), .18, 1)
        for i in range(3):  # rings on the pool
            b = (t * 3 + i / 3) % 1
            e = np.sqrt(((X - x) / 1.0) ** 2 + ((Y - 133) * 4.6) ** 2)
            p.paste((np.abs(e - 6 - b * 36) < 1.3) & (self.pond < .96), arr(mixc("#c4f8f4", "#187488", b)) + 0 * X[..., None], .3, 1)

    def glow(self, t):
        out = []
        for i in range(len(self.hang)):
            _, _, x, y = self.swing(i, t)
            f = 1 + .07 * sin(t * 3 + i * .3) + .04 * sin(t * 7 + i)
            out += [(x, y + 6, 76, 62, (1, .74, .42), .85 * f, .06), (x, y + 4, 28, 28, LAMP, .5 * f, .16)]
        for i, (x, y, h, w, l) in enumerate(self.SHROOMS + getattr(self, "up_shrooms", ())):
            f = .82 + .18 * sin(t + i * .29)
            out += [(x + l, y - h + 2, 26 + w * 3.6, 24 + w * 2.8, GLOW, (.34 + w * .05) * f, .05), (x + l, y - h, w * 2.2, w * 2.2, GLOW, .4 * f, .14)]
        for i, (x, y, col) in enumerate(getattr(self, "gems", ())):
            out.append((x, y, 26, 20, col, .5 + .2 * sin(t + i * .3), .10))
        if not self.up:
            out += [(self.fallx, 126, 70, 26, (.3, .85, .95), .7, .05), (self.fallx, 70, 40, 60, (.35, .75, .95), .5, .03)]
        x, y = self.eye
        return out + [(x - 13, y, 26, 18, (1, .7, .25), .6 * self.o[0], .08), (x + 13, y, 26, 18, (1, .7, .25), .6 * self.o[1], .08), (216, 70, 260, 110, (.62, .74, .95), .26, 0)]

    def breath(self, rgb, L, t):
        rgb = mist(rgb, L, t, 99, "#7c9c9c", 118, 11, .22, 26)
        if not self.up:  # spray at the foot of the falls
            k = np.clip(1 - np.sqrt(((V.X - self.fallx) / 30) ** 2 + ((V.Y - 126) / 13) ** 2), 0, 1) * (.35 + .5 * flow(65, t, 14, -16, 40, 9, 2))
            return rgb * (1 - k[..., None]) + arr("#c4f0f0") * k[..., None]
        # the shaft of daylight
        w = 15 + (V.Y + 100) * .16
        k = np.clip(1 - np.abs(V.X - 226 + (V.Y + 100) * .06) / w, 0, 1) * np.clip(1 - (V.Y + 100) / 190, 0, 1) * (.75 + .5 * (flow(66, t, 6, 0, 70, 60, 2) - .5)) * .42
        return rgb * (1 - k[..., None] * .5) + arr("#a8ccff") * k[..., None] * .8

    def spark(self, d, t):
        for i in range(24):  # embers
            q = (t * 2 + i * .618) % 1
            if q < .85:
                a = self.at_ + ((i * 7) % 27 - 13) * (1 + q) + 4 * sin(q * 2 + i * .3)
                d.point((a, 128 - q * 74), fill=((255, 240, 170), (255, 176, 70), (232, 100, 40), (130, 56, 40))[int(q * 4)])
        for i, s in enumerate(self.SHROOMS + getattr(self, "up_shrooms", ())):  # spores off the mushrooms
            for j in range(5):
                q = (t + i * .37 + j * .21) % 1
                if .06 < q < .94:
                    d.point((s[0] + s[4] + ((j * 11 + i * 5) % 25) - 12 + 4 * sin(q + j * .3), s[1] - s[2] + 6 - q * 26), fill=(150, 255, 226) if j % 2 else (74, 190, 176))
        for i, (x, y) in enumerate(self.drips):
            q = (t * 2 + i * .27) % 1
            if q < .3 and not self.up:
                d.line([x, y + 8 + (q / .3) ** 2 * 86, x, y + 10 + (q / .3) ** 2 * 86], fill=(160, 216, 232))
            elif q < .4 and not self.up:
                d.line([x - 2, 124, x + 2, 124], fill=(160, 216, 232))
        for i, (x, y, _) in enumerate(getattr(self, "gems", ())):
            if abs(((t - i / 3) % 1) - .5) < .045:
                d.line([x - 3, y - 2, x + 3, y - 2], fill=(255, 255, 255)); d.line([x, y - 5, x, y + 1], fill=(255, 255, 255))
        self.bats(d, t, 226 if self.up else 300, -48 if self.up else 46, 110 if self.up else 170, 4)
