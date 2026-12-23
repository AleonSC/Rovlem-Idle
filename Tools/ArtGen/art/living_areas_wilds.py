"""The combat areas out in the wilds, in detail: Troll Hills, Wyvern Crags, the Deep Quarry and Hollow Marsh."""

import math
import random

import numpy as np

from .living_areas_kit import (BARK, COL, FIRE, GOLD, GREEN, H, IRON, LAMP, RED, STONE, TAU, V, W, WARM, WATER, WOOD, Area,
                               arr, beam, blank, broad, datan2, dexp, dots, dsin, fbm, fir, flow, full, ground, h2, limb,
                               mist, mixc, noise, on, peaks, pick, pw, ramp, ridge, sh, shaded, sin, smooth)


class TrollHills(Area):
    """A bright day with cloud shadows sweeping the hills. The big boulder opens its eyes; a hill troll stirs his pot at the cave
    mouth, something waits under the old bridge, and the sheep haven't noticed either."""
    body, moon = None, (70, -6, 9)
    skyc, far = ("#2464c4", "#4c94e4", "#8cc4f4", "#d4ecf8"), 100
    cloud, stars_n, ray, low = ("#000000", "#000000", 1, 0), 0, .10, None
    beam_, fall, fallk = "#fff4c8", (1.0, .96, .80), .50
    amb, rim, rimk, smokec = (.80, .84, .90), "#f4fcd0", .45, "#ecf0f4"
    G = ramp("1c4430 2c6438 4c8c3c 84b444 c4dc68 f0f09c")
    R = ramp("3c4054 5c6478 848c98 b0b8b8 dce0d0")
    tall = {"cx": 222}

    def paint(self, p):
        if self.up:  # the great peak behind the hills
            self.crag(p, peaks(13, 98, ((246, -44, 104), (158, 6, 70), (300, 0, 60)), 6), ramp("6c90c4 88acd8 a8c8e8 cce0f4"), 13, (19, 17), 1.0, ("#a8d0f0", .10, .8), .04, 1.9, snow=(ramp("90b0dc c0d8f0 f0f8ff ffffff"), 44, 4.0), fade=90)
        self.crag(p, peaks(3, 96, ((30, 60, 70), (118, 42, 74), (210, 62, 60), (300, 38, 84), (404, 52, 70)), 4), ramp("5c7cac 7898c0 98b4d4 c0d4e8"), 3, (15, 12), 1.0, ("#b4d4ec", .18, .75), .06, 1.5, snow=(ramp("90b0dc c0d8f0 f0f8ff ffffff"), 15, 1.6))
        ground(p, ridge(5, 86, (5, 8), (22, 2)), "#5c9c7c", "#8cc088", 5, lit=.10, haze=("#a8d4b8", .5), sun=-1)
        for i, (x, h) in enumerate(((20, 13), (32, 17), (150, 12), (162, 15), (276, 13), (290, 18), (302, 13))):
            p.tree(fir(h + 8, "3c7c6c 509078 70a884 98c494", "3c5c5c 4c6c64", i), x, 91, .10)
        self.hills = (ridge(7, 94, (4, 7), (18, 1.5)), ridge(9, 106, (5, 6), (22, 1.2)))
        ground(p, self.hills[0], "#3c7c44", "#8cc458", 7, "#d0e880", lit=.5, tex=(50, 5), haze=("#8cc890", .25), sun=-1, slope=1.0)
        self.cave(p)
        ground(p, self.hills[1], "#2c6438", "#84b84c", 9, "#d8ec84", tex=(56, 5), sun=-1, slope=1.0)
        r = random.Random(4)
        # the brook, down from the hill and under the bridge
        X, Y = V.X, V.Y
        mid = np.interp(Y, (104, 116, 128, 149), (112, 92, 78, 34)) + 3 * dsin(Y * .35)
        hw = np.interp(Y, (104, 116, 128, 149), (2, 7, 13, 26))
        self.brook = (np.abs(X - mid) < hw + 2 * (h2(np.floor(Y / 2), 1, 3) - .5)) & (Y > 104)
        bank = (np.abs(X - mid) < hw + 4 + 3 * noise(5, X * 2, Y, 60, 5)) & (Y > 104)
        p.paste(bank, shaded(ramp("5c4838 7c6448 a48c60"), 2.2 * h2(X // 2, Y, 2)), 0, 1)
        p.paste(self.brook, shaded(ramp("1c5078 2c74a4 4c9cc8 84c8e4"), 1.4 + 1.2 * (fbm(9, X, Y * 3, 40, 9, 2) - .5) * 2), 0, 1)
        self.bmid = mid
        self.bridge(p, 82, 122)
        # boulders strewn about, then the big one
        for x, y, w, h, s in ((18, 122, 26, 16, 3), (150, 120, 20, 13, 5), (292, 134, 22, 13, 7), (404, 140, 32, 20, 9), (136, 138, 13, 7, 11), (262, 117, 15, 9, 12)):
            self.rock(p, x, y, w, h, self.R, s, 1.0, (8, 7), self.G[1:5])
        self.face(p, 212, 131)
        # the club he left
        for z in range(34):
            q = z / 33
            w = 1.5 + 4.2 * q ** 1.5
            for j in range(int(w * 2) + 1):
                p.dot(258 + z * .92, 140 - z * .30 - w + j, pick(BARK[1:] + [WOOD[4]], 4.2 - 3.4 * j / (w * 2)))
        for z, d in ((22, -1), (28, -1), (31, 1), (25, 1)):
            a, b = 258 + z * .92, 140 - z * .30
            p.poly([(a - 1.5, b + d * 4), (a + 1.5, b + d * 4), (a + .5, b + d * 9)], "#dce4e8")
        # a totem of skulls and feathers
        beam(p, 298, 92, 298, 128, 3)
        for i, y in enumerate((94, 103, 112)):
            dots(p, 294, y, [".bbbbbbb.", "bbbbbbbbb", "bkkbbbkkb", "bkkbbbkkb", "bbbbkbbbb", ".bbbbbbb.", "..b.b.b.."], {"b": ("#f4ecd4", "#dcd0b0", "#f4ecd4")[i], "k": "#3c2c2c"})
        for s, col in ((-1, "#e85848"), (1, "#f0b040")):
            p.poly([(298 + s * 2, 93), (298 + s * 9, 82), (298 + s * 5, 93)], col)
        self.pot(p, 326, 130)
        self.tufts(p, 520, 112, 149, 8, lambda x, y: on(bank, x, y) or 176 < x < 250 and y < 131, (2, 6), list(self.G[1:5]) + ["#3c7c3c"])
        for i in range(110):
            x, y = r.randint(4, 428), r.randint(116, 146)
            if not on(bank, x, y) and not (176 < x < 250 and y < 132):
                p.dot(x, y, ("#ffffff", "#ffe050", "#f07c9c", "#b48cf0", "#ffffff")[i % 5]); p.dot(x, y + 1, self.G[1])
        for a, b in ((352, 138), (364, 142), (274, 145)):  # bones
            p.line([(a, b), (a + 10, b - 2)], "#ece4cc"); p.ell(a - 1, b - 1, a + 1, b + 1, "#fffce8"); p.ell(a + 9, b - 3, a + 11, b - 1, "#fffce8")

    def bridge(self, p, x, g):
        X, Y = V.X, V.Y
        up = g - Y
        deck = 26 - ((X - x) / 11) ** 2
        arch = np.sqrt(((X - x) / 19) ** 2 + (np.minimum(0, Y - g - 3) / 18) ** 2) < 1
        m = (np.abs(X - x) < 47) & (up <= deck) & (Y <= g + 3 - np.clip(np.abs(X - x) - 30, 0, 99) * .4)
        p.paste(m & arch, full("#141c24"), 0, 1)
        self.stone(p, m & ~arch, self.R, 21, (10, 7), 2.2, 1.0, 1, -.5 * (X - x) / 47)
        ring = np.abs(np.sqrt(((X - x) / 21) ** 2 + (np.minimum(0, Y - g - 3) / 20) ** 2) - 1) < .10
        p.paste(m & ring & ~arch, shaded(self.R, 3.0 - 2.4 * (np.floor(datan2(np.minimum(0, Y - g - 3), X - x) * 7) % 2 == 0)), 0, 1)
        p.paste(m & (up > deck - 4), shaded(self.R, 3.4 - 1.5 * (X % 8 < 1) - .9 * (up < deck - 3)), 0, 1)
        q = m & ~arch & (h2(X // 2, Y // 2, 4) < np.clip(.5 - (deck - up) / 14, 0, .4) + np.clip((Y - g + 8) / 20, 0, .4))
        p.paste(q, shaded(self.G[1:5], 2.6 * h2(X, Y, 6)), 0, 1)

    def face(self, p, x, g):
        """The troll that sat down and was forgotten: brow, nose, tusks, a small tree on its head."""
        p.tree(broad("round", 26, "2c6434 4c8c3c 84b444 b8d860 e0f090", "3c2c28 5c4434", 3, .10, dab=(1.8, 2.8)), x + 8, g - 50, 1)
        self.rock(p, x, g, 88, 56, self.R, 41, 1.0, (15, 12), self.G[1:], square=3.0)
        self.rock(p, x - 44, g + 1, 26, 30, self.R, 43, .96, (10, 9), self.G[1:]); self.rock(p, x + 45, g + 1, 24, 26, self.R, 44, .92, (10, 9), self.G[1:])
        R = self.R
        p.poly([(x - 28, g - 34), (x - 6, g - 31), (x + 6, g - 31), (x + 26, g - 34), (x + 24, g - 39), (x - 26, g - 39)], R[3]); p.line([(x - 26, g - 39), (x + 24, g - 39)], R[4])
        for s in (-1, 1):
            p.ell(x + s * 16 - 7, g - 34, x + s * 16 + 7, g - 25, "#242838")
        p.poly([(x - 5, g - 33), (x + 4, g - 33), (x + 9, g - 19), (x + 3, g - 16), (x - 8, g - 17), (x - 9, g - 20)], R[2]); p.poly([(x - 5, g - 33), (x - 1, g - 33), (x - 2, g - 18), (x - 9, g - 20)], R[4]); p.rect(x - 5, g - 18, x - 4, g - 17, R[0]); p.rect(x + 3, g - 18, x + 4, g - 17, R[0])
        p.line([(x - 23, g - 10), (x - 12, g - 12), (x, g - 11), (x + 14, g - 12), (x + 24, g - 9)], "#242838", w=2)
        for s in (-1, 1):
            p.poly([(x + s * 13 - 3, g - 10), (x + s * 13 + 3, g - 10), (x + s * 14, g - 20)], "#e8e0c4"); p.line([(x + s * 13 - 2, g - 10), (x + s * 14, g - 20)], "#fffcec")
        for a, b, e, f in ((-32, -44, -28, -38), (30, -40, 34, -26), (-36, -20, -31, -14), (20, -48, 25, -42)):
            p.line([(x + a, g + b), (x + e, g + f)], R[0]); p.line([(x + a + 1, g + b), (x + e + 1, g + f)], R[4])
        self.eyes = (x, g - 30)

    def cave(self, p):
        """His cave in the hill's flank."""
        x = 390
        top = np.where(np.abs(COL - x) < 66, 122 - 58 * pw(np.clip(1 - pw(np.abs((COL - x) / 66.0), 2.6), 0, 1), .6) + (noise(31, COL, 0, 70, 1) - .5) * 6, 999)
        self.crag(p, top, self.R, 33, (15, 11), .98, None, 1, 1.3)
        X, Y = V.X, V.Y
        d = Y - np.interp(X, COL, np.where(top > 900, 130, top))
        p.paste((d >= 0) & (d < 6 + 5 * fbm(4, X, Y, 60, 6, 2)) & (np.abs(X - x) < 62), shaded(self.G[1:], 1.4 + 2.2 * h2(X, Y, 3) + (d < 1.5)), 0, 1)
        u = np.sqrt(((X - x) / 22) ** 2 + (np.minimum(0, Y - 116) / 31) ** 2)
        p.paste((u < 1) & (Y < 126), shaded(ramp("0c1018 181c28 2c3040"), 2.6 * np.clip(u - .35, 0, 1) + .6 * h2(X // 3, Y // 3, 3) - .4), 0, 1)
        for a, h in ((-15, 9), (-8, 6), (2, 8), (11, 6), (16, 10)):  # stone teeth over the mouth
            y = 116 - 31 * math.sqrt(1 - (a / 22) ** 2)
            p.poly([(x + a - 3, y - 1), (x + a + 3, y - 1), (x + a, y + h)], self.R[2]); p.line([(x + a - 2, y), (x + a, y + h)], self.R[4])
        self.light(x, 112, 22, 26, (1, .6, .3), .7, .08, .2)
        p.rect(x - 1, 108, x, 110, "#ffb040", .7)

    def pot(self, p, x, g):
        for a, b in ((-13, 1), (13, -1), (1, 1)):
            p.line([(x + a, g), (x + b, g - 30)], WOOD[3], w=2)
        p.line([(x, g - 29), (x, g - 21)], IRON[2])
        for j in range(15):
            q = j / 14
            hw = 10 * math.sqrt(max(0, 1 - ((q - .38) / .66) ** 2))
            for i in range(-int(hw), int(hw) + 1):
                p.dot(x + i, g - 20 + j, pick(IRON, 2.2 - 1.6 * i / 10 - .5 * q + (abs(i + 4) < 2 and .2 < q < .6) * 1.5))
        p.ell(x - 10, g - 22, x + 10, g - 17, IRON[3]); p.ell(x - 8, g - 21, x + 8, g - 18, "#8c9c3c"); p.ell(x - 6, g - 21, x + 4, g - 19, "#c4d060")
        for i in range(15):
            p.dot(x - 7 + i, g - 1 - (i * 5) % 3, ("#ff7c28", "#ffb040", "#c03c20")[i % 3], .9)
        self.fires += [(x - 4, g - 1, .9, .1), (x + 4, g - 1, 1.0, .6)]
        self.lamps += [(x, g - 5, 60, 34, FIRE, .8, .08, .2)]
        self.smokes = ((x, g - 24),)

    def troll(self, p, x, y, arm):
        """A hill troll facing left, 46 px of him: a hunch, long arms, a nose like a root."""
        g = ramp("24343c 48605c 6c8c7c 94b498 c4dcb4")
        f = ramp("1c2c34 385048 547464 749480 9cb898")
        hx, hy = arm
        self.blob(p, x + 7, y - 6, 6, 6, f); self.blob(p, x - 7, y - 6, 6, 6, g)  # legs, feet
        self.blob(p, x + 5, y - 1, 7, 2, f); self.blob(p, x - 9, y - 1, 7, 2, g)
        self.blob(p, x + 2, y - 23, 15, 15, g)
        self.blob(p, x + 4, y - 32, 13, 9, g, base=2.9)
        p.poly([(x - 13, y - 14), (x + 17, y - 14), (x + 14, y - 5), (x + 8, y - 7), (x + 2, y - 3), (x - 5, y - 6), (x - 10, y - 4)], "#7c4c2c"); p.line([(x - 13, y - 15), (x + 17, y - 15)], "#3c2420"); p.line([(x - 13, y - 14), (x + 16, y - 14)], "#d09858", w=2)
        dots(p, x - 3, y - 14, ["bbb", "bkb", ".b."], {"b": "#f4ecd4", "k": "#3c2c2c"})
        X, Y = x + 1, y - 9
        self.blob(p, X - 11, Y - 34, 9, 8, g, base=2.8)  # head, thrust forward
        self.blob(p, X - 13, Y - 28, 7, 4, g)
        p.poly([(X - 5, Y - 37), (X + 6, Y - 43), (X - 1, Y - 31)], g[0]); p.poly([(X - 4, Y - 36), (X + 4, Y - 41), (X - 1, Y - 32)], g[3])
        p.line([(X - 19, Y - 38), (X - 10, Y - 39)], g[0], w=2); p.rect(X - 16, Y - 36, X - 13, Y - 35, "#ffe050", .7); p.dot(X - 15, Y - 35, "#241c1c")
        p.poly([(X - 18, Y - 36), (X - 27, Y - 27), (X - 25, Y - 24), (X - 17, Y - 29)], g[0]); p.poly([(X - 18, Y - 35), (X - 26, Y - 27), (X - 24, Y - 25), (X - 17, Y - 30)], g[3]); p.dot(X - 25, Y - 27, g[4])
        p.line([(X - 19, Y - 27), (X - 9, Y - 26)], "#1c2428"); p.poly([(X - 17, Y - 27), (X - 14, Y - 27), (X - 16, Y - 32)], "#fff8dc"); p.dot(X - 10, Y - 28, "#fff8dc")
        for i in range(-3, 4):
            p.line([(X - 9 + i * 2, Y - 41 + abs(i) * .5), (X - 6 + i * 2.4, Y - 47 + abs(i))], ("#a84c2c", "#d8743c")[i % 2])
        e = (x + 3, y - 17)
        p.line([(x + 8, y - 32), e, (hx, hy)], g[0], w=8); p.line([(x + 8, y - 32), e, (hx, hy)], g[2], w=6); p.line([(x + 7, y - 33), (e[0] - 1, e[1] - 2), (hx, hy - 2)], g[3], w=2)
        self.blob(p, x + 8, y - 32, 6, 6, g); self.blob(p, hx, hy, 4, 4, g)

    def move(self, p, t):
        x, y = self.eyes  # the boulder wakes, looks left, looks right, and settles
        q = t % 1
        o = float(smooth(.08, .16, np.array(q)) * (1 - smooth(.86, .94, np.array(q)))) * (0 if .50 < q < .53 else 1)
        look = 2.6 * (-1 if .2 < q < .48 else 1 if .56 < q < .82 else 0)
        for s in (-1, 1):
            hh = 4 * o
            if hh > .5:
                p.ell(x + s * 16 - 5, y - hh + 1, x + s * 16 + 5, y + hh, "#ffc838", .9); p.ell(x + s * 16 - 3, y - hh * .7 + 1, x + s * 16 + 2, y + hh * .5, "#fff4a0", 1); p.rect(x + s * 16 + look - 1, y - hh * .8 + 1, x + s * 16 + look, y + hh * .8, "#241420")
            else:
                p.line([(x + s * 16 - 5, y), (x + s * 16 + 5, y)], self.R[2])
        self.o = o
        a = TAU * t * 2
        lx, ly = 326 + 5 * math.cos(a), 109 + 1.4 * math.sin(a)
        p.line([(lx, ly), (lx + 19, ly - 8)], WOOD[4], w=3); p.line([(lx, ly + 1), (lx + 19, ly - 7)], WOOD[1])
        self.troll(p, 360, 133, (lx + 15, ly - 4))
        for i in range(3):
            q = (t * 3 + i * .37) % 1
            if q < .8:
                p.ell(320 + i * 5 - 1 - q, 109 - q * 2, 320 + i * 5 + 1 + q, 111 - q * 2, "#d8e480")
        if not .44 < t < .47 and not .9 < t < .93:  # under the bridge
            for a in (76, 85):
                p.rect(a, 113, a + 3, 115, "#ffd040", .9); p.rect(a + 1 + (t > .5), 113, a + 1 + (t > .5), 115, "#241420")
        for x0, y0, ph, d in ((120, 100, .0, 1), (168, 104, .4, -1), (274, 103, .7, 1), (148, 98, .2, -1), (40, 104, .5, 1)):
            self.sheep(p, x0, y0, t, ph, d)
        for i in range(26):  # light running on the brook
            q = (t * 2 + i * .618) % 1
            yy = 106 + q * 42
            xx = np.interp(yy, (104, 116, 128, 149), (112, 92, 78, 34)) + 3 * math.sin(yy * .35) + ((i * 7) % 11 - 5) / 5 * np.interp(yy, (104, 149), (1, 20))
            if not (105 < yy < 124 and abs(xx - 82) < 47 and yy < 121):
                p.line([(xx, yy), (xx - 2 - 3 * q, yy)], "#e0f8ff")

    def glow(self, t):
        x, y = self.eyes
        return [(x, y, 40, 22, (1, .8, .3), .5 * self.o, .04)]

    def near(self, rgb, t):
        if self.up:
            rgb = self.puffs(rgb, t, ((176, -46, 88, 30, 9), (282, -72, 76, 26, 4), (300, -18, 50, 14, 6)), ramp("88b4e0 b0d0f0 d8e8f8 f4faff ffffff"))
        return self.puffs(rgb, t, ((40, 40, 104, 26, 3), (160, 26, 70, 16, 5), (262, 46, 110, 30, 8), (396, 30, 96, 24, 11), (330, 62, 60, 12, 14)), ramp("88b4e0 b0d0f0 d8e8f8 f4faff ffffff"))

    def breath(self, rgb, L, t):
        n = flow(61, t, 60, 0, 5, 40, 2)  # cloud shadows over the grass
        k = smooth(.50, .62, n) * smooth(86, 98, V.Y) * .30
        return rgb * (1 - k[..., None] * np.array([1.0, .85, .55]))

    def spark(self, d, t):
        for i in range(3):  # buzzards
            a = TAU * (t + i / 3)
            self.bird(d, (214 if self.up else 300) + (30 + i * 8) * math.cos(a), (-30 if self.up else 24) + 7 * math.sin(a) + i * 5, .6 * sin(t * 3 + i * .3) + .5, (44, 60, 96), 4)
        for i in range(5):  # butterflies
            x, y = 150 + i * 56 + 12 * sin(t + i * .31), 126 + 6 * sin(t * 2 + i * .17) + i % 3 * 4
            f = sin(t * 14 + i * .3) > 0
            col = ((255, 200, 60), (255, 255, 255), (240, 130, 190))[i % 3]
            d.point((x, y), fill=(60, 40, 40)); d.point((x - 1, y - f), fill=col); d.point((x + 1, y - f), fill=col)


class WyvernCrags(Area):
    """Storm light over the crags. The mother rides the wind round her nest while an egg gives way; her mate mantles on the far
    peak. A knight who came for the eggs is still sitting there."""
    body, moon = None, (330, 14, 9)
    skyc, far = ("#141a34", "#26345c", "#44648c", "#7ca0b4", "#c4d4cc"), 104
    cloud, cy, cells_, v = ("#1c2444", "#7088ac", .42, .92), 14, 7, 60
    stars_n, ray, low, fall, fallk = 0, 0, ("#a8b0d0", .28), (.72, .78, 1.0), .40
    amb, rim, rimk = (.72, .78, .94), "#d4e4f8", .55
    R = ramp("201e2c 3a3848 5c5868 8c8890 c4c0c0")
    fallat, sits = (66, 74, 124), 112       # the waterfall (x, from, to); where the knight sat down
    storm, circle = (292, 16), (116, 38, 40, 8)  # where the lightning swells; the mother's round (x, y, how far each way)
    tall = {"storm": (252, -52), "circle": (212, 8, 22, 12), "sits": 264, "fallat": (158, 20, 124)}

    def flash(self, t):
        a = lambda c0, w: max(0.0, 1 - abs(t - c0) / w)  # two soft swells, not a strobe
        return (.60 * a(.29, .10) + .42 * a(.44, .09)) * (.6 if self.up else 1)  # it fills the upright view

    def paint(self, p):
        self.crag(p, peaks(3, 108, ((20, 62, 40), (76, 40, 46), (150, 66, 40), (262, 52, 44), (330, 34, 50), (410, 50, 50)), 5), ramp("48688c 5c80a0 7c9cb8 a4c0d0"), 3, (22, 20), .95, ("#94b4c0", .35, .85), .10, 1.8)
        self.crag(p, peaks(5, 118, ((-6, 44, 60), (52, 70, 40), (116, 92, 50), (300, 88, 44), (356, 52, 46), (428, 70, 50)), 6), ramp("26304c 384868 546888 7890a8 a8bcc8"), 5, (17, 17), .95, ("#5c7890", .0, .55), .45, 1.8)
        if self.up:  # nearer crags, one each side
            self.crag(p, peaks(15, 126, ((140, -26, 42), (170, 34, 30), (292, -52, 46), (262, 26, 32)), 7), ramp("222840 343f60 4c5c80 6c80a0 98acc0"), 15, (15, 16), .95, ("#50688c", .0, .6), .5, 1.8)
        # the stack
        x = COL
        w = np.abs(x - 214)
        top = np.where(w < 34, 76 + (noise(9, x, 0, 80, 1) - .5) * 3 + np.clip(w - 27, 0, 9) ** 2 * .9, 999)
        self.crag(p, top, self.R, 11, (13, 15), 1.0, None, 1, 1.0, 90, 2.2)
        for s, a, b, h in ((-1, 180, 118, 24), (1, 250, 120, 28), (-1, 190, 124, 40)):
            self.rock(p, a, b + 8, 26, h, self.R, 13 + a, .95, (9, 10))
        g = ridge(13, 122, (8, 3), (40, 1.4))
        self.crag(p, g, self.R, 13, (12, 6), 1.0, None, 1, .8, 60, 2.0)
        for xx, y, ww, h in ((22, 136, 34, 24), (398, 138, 40, 28), (300, 132, 20, 12), (356, 144, 24, 11), (148, 142, 18, 9)):
            self.rock(p, xx, y, ww, h, self.R, xx, 1.0, (10, 8), ramp("3c4c5c 5c706c 849c84"))
        self.pools = ((170, 141, 26, 2.6), (268, 138, 22, 2.2), (330, 140, 20, 2.0), (90, 143, 24, 2.4))
        for a, b, w_, h in self.pools:
            p.ell(a - w_ / 2, b - h, a + w_ / 2, b + h, "#4c5484"); p.ell(a - w_ / 2 + 2, b - h + 1, a + w_ / 2 - 2, b + h - 1, "#8088b8")
        self.nest(p, 214, 78)
        self.knight(p, self.sits, 137)
        # a fallen one: ribs and spine along the rocks
        for i in range(9):
            a = 310 + i * 7
            hh = 13 * math.sin(math.pi * (i + 1.5) / 11)
            p.line([(a, 130), (a + 3, 130 - hh * .7), (a + 1, 130 - hh)], "#d4d4dc"); p.line([(a + 1, 130), (a + 4, 130 - hh * .7)], "#8c8ca4")
        p.line([(302, 130), (374, 131)], "#dcdce4", w=2)
        dots(p, 288, 122, ["....bbbb...", "..bbbbbbbb.", ".bbkkbbbbbb", "bbbkkbbbbbb", "bbbbbbbbbb.", "b.b.b.bbb..", ".bbbbbbb..."], {"b": "#dcdce4", "k": "#242840"})
        p.line([(297, 122), (303, 116)], "#dcdce4")
        for i in range(40):
            r = random.Random(i)
            x_, y_ = r.randint(6, 426), r.randint(127, 146)
            p.line([(x_, y_), (x_ + r.randint(1, 3), y_)], self.R[r.randint(2, 4)])
        self.tufts(p, 60, 122, 146, 5, None, (2, 4), ["#5c706c", "#84948c", "#3c4c5c"])

    def nest(self, p, x, y):
        r = random.Random(5)
        st = ramp("2c2430 54403c 84644c b48c60 dcb884")
        for i in range(150):  # branches, woven
            a = r.uniform(-34, 34)
            b = y - 1 - 11 * (1 - (a / 38) ** 2) * r.random() ** .8 + 3
            q = r.uniform(-.35, .35) + a * .006
            l = r.uniform(6, 13)
            p.line([(x + a - l, b + q * l), (x + a + l, b - q * l)], st[min(4, int(1 + r.random() * 3.6))])
        for a, s in ((-40, 1), (41, -1), (-30, 1), (33, -1)):
            p.line([(x + a, y - 12 + abs(a) % 5), (x + a + s * 14, y - 2)], st[3])
        self.shells = ((x - 15, y - 9, 8, 11), (x + 16, y - 9, 8, 11), (x + 1, y - 10, 9, 13))
        for i, (a, b, w, h) in enumerate(self.shells):
            for j in range(-h, h + 1):
                hw = w * math.sqrt(max(0, 1 - (j / h) ** 2)) * (1 + .10 * j / h)
                for k in range(-int(hw), int(hw) + 1):
                    v = 2.4 + 1.3 * k / w - 1.3 * j / h
                    col = pick(ramp("2c6470 4c9c94 7cccac b4ecc4 ecffdc"), v)
                    if h2((a + k) // 3, (b + j) // 3, i) < .16:
                        col = sh(col, .72)
                    p.dot(a + k, b + j, col, .10)
        for i in range(46):
            a = r.uniform(-32, 32)
            b = y + 1 - 3 * (1 - (a / 36) ** 2) + r.uniform(-1, 3)
            l = r.uniform(5, 11)
            p.line([(x + a - l, b + r.uniform(-2, 2)), (x + a + l, b + r.uniform(-2, 2))], st[min(4, int(1 + r.random() * 3.8))])
        self.light(x, y - 12, 62, 34, (.62, 1.0, .82), .42, .06, .3)

    def knight(self, p, x, y):
        """Sat against a stone, his lance and banner still up."""
        self.rock(p, x - 8, y, 26, 30, self.R, 77, .8, (12, 12))
        p.line([(x - 22, y), (x - 17, y - 52)], WOOD[3], w=2); p.line([(x - 22, y), (x - 17, y - 52)], WOOD[4]); p.poly([(x - 19, y - 52), (x - 17, y - 60), (x - 15, y - 52)], "#e0e4f8")
        m = ramp("2c3048 7c88a8 b8c4dc f4f8ff")
        p.line([(x + 3, y - 3), (x + 12, y - 7), (x + 17, y - 1)], m[1], w=3); p.line([(x + 3, y - 4), (x + 12, y - 8), (x + 17, y - 2)], m[3]); p.line([(x + 1, y - 2), (x + 14, y - 1)], m[2], w=2)
        p.ell(x - 5, y - 15, x + 5, y - 1, m[1]); p.ell(x - 4, y - 15, x + 4, y - 4, m[2]); p.line([(x + 1, y - 14), (x + 3, y - 6)], m[3])
        p.ell(x - 3, y - 23, x + 5, y - 14, m[1]); p.ell(x - 3, y - 23, x + 4, y - 16, m[2]); p.rect(x + 1, y - 19, x + 5, y - 18, "#14142c"); p.line([(x - 1, y - 23), (x + 3, y - 23)], m[3])
        p.line([(x - 1, y - 23), (x - 5, y - 27), (x - 7, y - 24)], RED[2], w=2)
        p.ell(x + 7, y - 12, x + 19, y + 3, RED[0]); p.ell(x + 8, y - 11, x + 18, y + 2, RED[2]); p.line([(x + 13, y - 11), (x + 13, y + 2)], GOLD[3]); p.line([(x + 8, y - 5), (x + 18, y - 5)], GOLD[3])

    def wyvern(self, p, x, y, d, f, cols, em=0.0, lit=1.0, rate=0.0):
        """On the wing: f, -1..1, how high the wings are."""
        k, m, l, e = cols
        far = [(x + d * 14, y - 26 * f - 6), (x + d * 1, y - 25 * f - 1), (x - d * 11, y - 14 * f + 2), (x - d * 9, y + 2)]
        self.wing(p, x + d * 5, y - 3, far, sh(k, .9), m, sh(k, .7), 0, lit)
        for i in range(74):  # tail
            q = i / 73
            a = -48 + 36 * q
            b = 5 - 2 * q + 2.6 * math.sin(q * 5 + rate * 3) * (1 - q)
            w = .8 + 3.2 * q
            p.line([(x + d * a, y + b - w), (x + d * a, y + b + w)], k, 0, lit); p.dot(x + d * a, y + b - w, l, 0, lit)
        b = 5 + 2.6 * math.sin(rate * 3)
        p.poly([(x - d * 48, y + b), (x - d * 56, y + b - 5), (x - d * 54, y + b), (x - d * 56, y + b + 5)], l, 0, lit)
        for i in range(-15, 14):  # body
            q = (i + 15) / 28
            w = 2.6 + 4.6 * math.sin(math.pi * (q * .86 + .10))
            for j in range(-int(w), int(w) + 1):
                p.dot(x + d * i, y + 1 + j - q * 1.5, l if j < -w * .55 else m if j < w * .3 else e if j < w * .8 else k, 0, lit)
        for i in range(17):  # neck
            q = i / 16
            a, b = 12 + 15 * q, -1 - 9 * math.sin(q * 1.9)
            w = 3.4 - 1.5 * q
            p.line([(x + d * a, y + b - w), (x + d * a, y + b + w)], m, 0, lit); p.dot(x + d * a, y + b - w, l, 0, lit); p.dot(x + d * a, y + b + w, e, 0, lit)
        hx, hy = x + d * 28, y - 10  # head
        p.poly([(hx - d * 3, hy - 4), (hx + d * 5, hy - 3), (hx + d * 13, hy + 1), (hx + d * 5, hy + 2), (hx - d * 3, hy + 3)], m, 0, lit); p.line([(hx - d * 2, hy - 4), (hx + d * 5, hy - 3), (hx + d * 13, hy + 1)], l, 0, lit)
        p.poly([(hx + d * 2, hy + 3), (hx + d * 11, hy + 5), (hx, hy + 5)], k, 0, lit)
        p.line([(hx - d * 2, hy - 4), (hx - d * 10, hy - 9)], e, 0, lit, 2); p.line([(hx - d * 1, hy - 2), (hx - d * 9, hy - 4)], e, 0, lit); p.rect(min(hx + d * 4, hx + d * 5), hy - 1, max(hx + d * 4, hx + d * 5), hy - 1, "#ffe860", 1)
        p.line([(x - d * 6, y + 6), (x - d * 12, y + 12), (x - d * 9, y + 14)], k, 0, lit, 2); p.line([(x - d * 1, y + 7), (x - d * 6, y + 13), (x - d * 3, y + 15)], m, 0, lit, 2)
        nearw = [(x + d * 10, y - 35 * f - 5), (x - d * 8, y - 33 * f + 1), (x - d * 23, y - 20 * f + 5), (x - d * 27, y - 5 * f + 8), (x - d * 14, y + 4)]
        self.wing(p, x + d * 3, y - 3, nearw, m, l, k, em, lit)

    def move(self, p, t):
        # his perch on the right-hand peak, half in the cloud: wings spread and fold
        q = .5 + .5 * sin(t)
        x, y = 356, 54
        cols = ("#24284c", "#3c446c", "#8c98cc", "#54608c")
        for s in (-1, 1):
            self.wing(p, x + s * 3, y - 11, [(x + s * (18 + 16 * q), y - 26 - 7 * q), (x + s * (21 + 19 * q), y - 12 - 4 * q), (x + s * (16 + 15 * q), y + 1), (x + s * 7, y + 2)], cols[0 if s > 0 else 1], cols[2], cols[0], 0, .7)
        p.poly([(x - 5, y + 3), (x - 6, y - 9), (x, y - 15), (x + 6, y - 9), (x + 5, y + 3)], cols[1], 0, .7); p.line([(x - 6, y - 9), (x, y - 15)], cols[2], 0, .7)
        p.line([(x - 1, y - 13), (x - 3, y - 21), (x - 6 - 2 * q, y - 25)], cols[1], 0, .7, 4); p.poly([(x - 4 - 2 * q, y - 29), (x - 15 - 2 * q, y - 25 - 2 * q), (x - 6 - 2 * q, y - 22)], cols[1], 0, .7); p.line([(x - 4 - 2 * q, y - 29), (x + 4, y - 32)], cols[2], 0, .7); p.dot(x - 8 - 2 * q, y - 26, "#ffe860", 1)
        p.line([(x + 4, y + 2), (x + 14, y + 7), (x + 16 + 3 * sin(t * 2), y + 15)], cols[1], 0, .7, 3)
        # the mother, round the nest
        a = TAU * t
        x, y, rx, ry = self.circle
        mx, my = x + rx * math.sin(a), y + ry * math.sin(a * 2)
        self.wyvern(p, mx, my, 1, .62 * math.sin(TAU * t * 4) + .12, ("#1c3444", "#2c6464", "#8cd4bc", "#4c9c84"), 0, 1.0, math.sin(TAU * t * 2))
        # the middle egg: rocks, cracks, somebody looks out
        ex, ey, w, h = self.shells[2]
        q = t % 1
        s = 1 if .1 < q < .3 and sin(t * 16) > 0 else 0
        p.line([(ex - 7 + s, ey - 3), (ex - 3 + s, ey - 6), (ex + s, ey - 2), (ex + 4 + s, ey - 6), (ex + 8 + s, ey - 3)], "#1c3c44"); p.line([(ex + s, ey - 2), (ex - 2 + s, ey + 3)], "#1c3c44")
        up = float(smooth(.34, .46, np.array(q)) * (1 - smooth(.88, .96, np.array(q)))) * 9
        if up > 1:
            p.poly([(ex - 7, ey - 3), (ex - 3, ey - 6), (ex, ey - 2), (ex + 4, ey - 6), (ex + 8, ey - 3), (ex + 5, ey - 13), (ex - 5, ey - 13)], "#14242c")
            b = ey - 1 - up
            p.rect(ex - 3, b + 3, ex + 3, ey - 2, "#4cb890"); p.ell(ex - 5, b - 3, ex + 5, b + 5, "#5ccca0"); p.ell(ex - 4, b - 3, ex + 2, b + 1, "#a0f4c8"); p.poly([(ex - 5, b + 1), (ex - 10, b + 3), (ex - 4, b + 5)], "#5ccca0")
            look = 1 if .6 < q < .75 else 0
            p.rect(ex - 3 + look, b, ex - 2 + look, b + 1, "#14142c"); p.rect(ex + 2 + look, b, ex + 3 + look, b + 1, "#14142c"); p.dot(ex - 3 + look, b, "#ffffff"); p.dot(ex + 2 + look, b, "#ffffff"); p.line([(ex + 1, b - 3), (ex + 2, b - 6)], "#e8f8c8"); p.line([(ex - 2, b - 3), (ex - 3, b - 6)], "#e8f8c8")
            p.poly([(ex - 6, b - 3), (ex - 4, b - 8), (ex + 1, b - 9), (ex + 4, b - 6), (ex + 2, b - 3), (ex, b - 5), (ex - 3, b - 3)], "#d4f8dc")
        self.pennant(p, self.sits - 17, 88, t, RED, 26, 13, .2, -1, True)

    def glow(self, t):
        f = self.flash(t)
        return [(300, 0, 420, 190, (.84, .90, 1.0), 1.0 * f, 0)]

    def heaven(self, rgb, t):
        return rgb

    def near(self, rgb, t):
        f = self.flash(t)
        g = dexp(-(((V.X - self.storm[0]) / 110) ** 2 + ((V.Y - self.storm[1]) / 46) ** 2))[..., None]
        return rgb * (1 + .30 * f) + arr("#d0d8ff") * g * f * .8

    def breath(self, rgb, L, t):
        x, y0, y1 = self.fallat
        X, Y = V.X, V.Y
        w = 5 + (Y - y0) * .07
        q = np.clip(1.2 - np.abs(X - x - 1.5 * dsin(Y * .12)) / w, 0, 1) * ((Y >= y0) & (Y <= y1))
        s = .62 + .38 * dsin(X * 2.3 + 1.7 * dsin(X)) * dsin(Y * .5 - TAU * t * 4 + X * 1.1)
        k = (np.clip(q * 1.6, 0, 1) * (.55 + .4 * s))[..., None]
        rgb = rgb * (1 - k) + arr("#c8d8f8") * np.clip(L, .5, 1.5) * k
        d = np.clip(1 - np.sqrt(((X - x) / 26) ** 2 + ((Y - y1) / 10) ** 2), 0, 1)[..., None] * (.55 + .12 * sin(t * 2))
        rgb = rgb * (1 - d) + arr("#d0dcf8") * d
        rgb = mist(rgb, L, t, 87, "#a4acd0", 104, 11, .42, 70)
        for seed, dens, v, k in ((5, 97, 3, .13), (9, 61, 4, .26)):  # rain, two depths, slanting
            lane = np.floor((X + Y * .34) % 576)
            h = (lane * 7919 + seed * 131) % dens
            ph = (lane * .6180339 + seed * .37) % 1
            q = (Y / H - v * t + ph) % 1
            rgb = rgb + arr("#d0dcff") * ((h < 7) & (q < .10))[..., None] * k
        return rgb

    def spark(self, d, t):
        if .26 < t < .33 or .42 < t < .46:  # the bolt
            pts = [(284, 0), (290, 9), (283, 17), (292, 28), (286, 36), (294, 47), (289, 56)] if t < .38 else [(270, 0), (264, 10), (270, 18), (262, 28), (266, 40)]
            if self.up:  # from higher up, and longer
                pts = [(a - 40 if t < .38 else a - 86, b * 1.45 - 100) for a, b in pts]
            for o, col in ((1, (150, 166, 240)), (0, (244, 248, 255))):
                d.line([(a + o, b) for a, b in pts], fill=col)
            a, b = pts[3]
            d.line([(a, b), (a - 10, b + 8), (a - 8, b + 15), (a - 14, b + 21)], fill=(196, 208, 255)); a, b = pts[1]; d.line([(a, b), (a + 11, b + 7), (a + 13, b + 14)], fill=(196, 208, 255))
        for i, (x, y, w, h) in enumerate(self.pools):
            for j in range(2):
                r = (t * 3 + i * .23 + j * .5) % 1
                cx = x + w * (.3 * (j * 2 - 1))
                d.ellipse([cx - 1 - r * 4, y - r, cx + 1 + r * 4, y + r], outline=(188, 200, 236))
        for i in range(46):  # drops bursting on the rock
            q = (t * 4 + i * .618) % 1
            if q < .25:
                x, y = (i * 53) % W, 124 + (i * 7) % 22
                d.point((x - 1, y - 1), fill=(196, 206, 238)); d.point((x + 1, y - 1), fill=(196, 206, 238))


class DeepQuarry(Area):
    """The abandoned quarry: lanterns still burning over the cut terraces, a block turning on its crane, gems in the seams, a
    cart nosing out of its tunnel. The masons left a giant half carved, and it has opened its eyes."""
    body, moon = None, (216, 0, 9)
    cloud, stars_n, ray, low, fallk = ("#000000", "#000000", 1, 0), 0, 0, ("#a08c80", .10), 0
    skyc, far = ("#1c1824", "#1c1824"), 100
    amb, rim, rimk = (.52, .50, .66), "#c8a890", .0
    R = ramp("2c2834 4c4450 74686c a08c80 ccb49c ecd8bc")
    at_, mast = 108, 276                    # the giant; the crane
    tall = {"cx": 154, "at_": 124, "mast": 266, "skyc": ("#0c1434", "#1c2c64", "#40549c", "#8088c8"), "far": -36, "stars_n": 60, "cloud": ("#2c3c78", "#98a8e0", .50, .7)}

    def edge(self, p):
        pass

    def shaft(self, p):
        """The upright view: up the walls to the open sky, the hoist's bridges, more lanterns and seams."""
        X, Y = V.X, V.Y
        rim = np.interp(X, (76, 92, 104, 118, 134, 156, 178, 192, 206, 218, 232), (-40, -52, -66, -78, -84, -86, -82, -74, -60, -52, -38)) + 7 * (noise(3, X, Y * 0, 80, 1) - .5)
        for i, (dy, k, cell) in enumerate(((0, .50, (15, 12)), (22, .60, (17, 14)))):  # a lip, then the wall under it
            self.stone(p, (Y >= rim + dy + (i * 7 * (noise(5, X, Y * 0, 50, 1) - .5))) & (Y < 3), self.R, 31 + i, cell, 1.5, k, .55, 1.6 * np.clip(1 - (Y - rim - dy) / 5, 0, 1))
        r = random.Random(4)
        for x in range(82, 230, 3):  # grass over the edge
            y = float(np.interp(x, X[0], rim[0])) if V.x0 <= x < V.x0 + V.w else 0
            if y:
                p.line([(x, y + 1), (x + r.choice((-1, 0, 1)), y - r.randint(1, 5))], r.choice(("#38544c", "#4c705c", "#2c443c")), 0, .3)
        for y, x0, x1 in ((-14, 76, 232), (-48, 100, 214)):  # bridges for the hoist
            self.boards(p, x0, y, x1, y + 3, WOOD, 9, 60 + y, catch=1); p.line([(x0, y + 4), (x1, y + 4)], WOOD[0]); p.line([(x0, y - 9), (x1, y - 9)], WOOD[3])
            for x in range(x0 + 6, x1, 16):
                p.line([(x, y - 9), (x, y)], WOOD[2])
        for x, y0, y1 in ((100, -14, 16), (192, -14, 16), (118, -48, -14), (186, -48, -14)):
            beam(p, x, y0 + 4, x, y1, 4); p.line([(x + 2, y0 + 14), (x + 10, y0 + 5)], WOOD[3], w=2); p.line([(x - 2, y0 + 14), (x - 10, y0 + 5)], WOOD[2], w=2)
        for a in (152, 160):  # a ladder between them
            p.line([(a, -46), (a, 12)], WOOD[4]); p.line([(a + 1, -46), (a + 1, 12)], WOOD[1])
        for y in range(-42, 12, 5):
            p.line([(152, y), (160, y)], WOOD[3])

    def paint(self, p):
        X, Y = V.X, V.Y
        self.sun = -1
        if self.up:
            self.shaft(p)
        # the deep wall, then three cut terraces, each nearer and lighter
        self.stone(p, Y >= -1, self.R, 3, (17, 13), 1.0, .62, .55)
        for i, (y0, k, seed) in enumerate(((34, .74, 5), (64, .88, 7), (94, 1.0, 9))):
            r = random.Random(seed)
            step = np.repeat([r.choice((-5, -2, 0, 0, 3)) for _ in range(16)], 36)
            top = y0 + step + (0 if i else -2)
            T = np.interp(X, COL, top)
            T = top[np.clip(X.astype(int), 0, 575)].astype(float)
            m = Y >= T
            d = Y - T
            u = np.floor(X / 18 + (np.floor(d / 15) % 2) * .5)
            joint = ((X + (np.floor(d / 15) % 2) * 9) % 18 < 1) | (d % 15 < 1)
            ch = .35 * (np.floor(X + d * .55) % 5 == 0)  # chisel marks
            v = 2.0 + 1.3 * (h2(u, np.floor(d / 15), seed) - .5) - 1.5 * joint + .7 * (((X + (np.floor(d / 15) % 2) * 9) % 18 < 2) | (d % 15 < 2)) - ch - 1.1 * np.clip(d / 34, 0, 1) + .9 * (fbm(seed, X, Y, 70, 8, 3) - .5)
            v = np.where(d < 4, 3.9 - .5 * d + .8 * (h2(X // 3, d, seed) - .5), v)
            p.paste(m, shaded(self.R, v) * k, 0, (.7, .9, 1)[i])
            p.paste(m & (d >= 4) & (d < 7), shaded(self.R, .3 + d * 0), 0, 1)
        self.giant(p, self.at_, 118)
        self.tunnel(p, 372, 122)
        # timber: the great frame overhead, props, a ladder, scaffold
        for x in (26, 178, 312, 420):
            beam(p, x, 12, x, 124, 5); p.rect(x - 4, 122, x + 5, 125, self.R[1])
            for s in (-1, 1):
                p.line([(x + s * 2, 32), (x + s * 14, 17)], WOOD[2], w=3); p.line([(x + s * 2, 31), (x + s * 14, 16)], WOOD[4])
        beam(p, 0, 13, W, 13, 6)
        for x in range(8, W, 34):
            p.rect(x, 11, x + 1, 15, IRON[3])
        for a in (232, 241):
            p.line([(a, 62), (a, 124)], WOOD[4]); p.line([(a + 1, 62), (a + 1, 124)], WOOD[1])
        for y in range(66, 124, 6):
            p.line([(232, y), (241, y)], WOOD[3]); p.line([(232, y + 1), (241, y + 1)], WOOD[0])
        for y in (58, 88):
            self.boards(p, 34, y, 78, y + 3, WOOD, 11, y, catch=1); p.line([(34, y + 4), (78, y + 4)], WOOD[0])
        for a in (36, 76):
            beam(p, a, 40, a, 124, 2)
        p.line([(36, 88), (76, 60)], WOOD[2]); p.line([(36, 122), (76, 92)], WOOD[2])
        self.crane(p, self.mast, 124)
        # gems in the seams
        self.gems = []
        for x, y, cols, em, s in ((self.mast - 78, 56, "0c5068 28a8c8 70e8f4 b8fcff ffffff", (.35, .9, 1), 1.0), (330, 56, "442070 8c44d0 c488f8 e8c8ff ffffff", (.76, .45, 1), 1.0), (156, 27, "442070 8c44d0 c488f8 e8c8ff ffffff", (.76, .45, 1), .7), (404, 88, "0c5068 28a8c8 70e8f4 b8fcff ffffff", (.35, .9, 1), 1.0),
                                  (252, 90, "6c3810 d08820 ffc848 ffeca0 ffffff", (1, .74, .3), 1.0), (22, 88, "6c3810 d08820 ffc848 ffeca0 ffffff", (1, .74, .3), .9), (292, 28, "0c5068 28a8c8 70e8f4 b8fcff ffffff", (.35, .9, 1), .7), (396, 30, "6c3810 d08820 ffc848 ffeca0 ffffff", (1, .74, .3), .7), (58, 30, "0c5068 28a8c8 70e8f4 b8fcff ffffff", (.35, .9, 1), .6)) + (((210, -28, "442070 8c44d0 c488f8 e8c8ff ffffff", (.76, .45, 1), .8), (96, -20, "0c5068 28a8c8 70e8f4 b8fcff ffffff", (.35, .9, 1), .8), (138, -20, "6c3810 d08820 ffc848 ffeca0 ffffff", (1, .74, .3), .5)) if self.up else ()):
            cr = ramp(cols)
            for a, w, h, l in ((-8, 5, 9, -4), (8, 5, 10, 5), (-4, 6, 14, -3), (4, 6, 13, 3), (0, 7, 18, 0)):
                self.shard(p, x + a * s, y + 1, w * s, h * s, l * s, cr, .26, .5)
            p.ell(x - 12 * s, y - 1, x + 12 * s, y + 3, self.R[2]); p.line([(x - 10 * s, y - 1), (x + 9 * s, y - 1)], self.R[4])
            self.gems.append((x, y - 7 * s, em, s))
        # the floor, rails, blocks waiting to go up
        ground(p, 122 + ridge(17, 0, (30, 1.2)), "#3c3440", "#9c8474", 17, "#c8ac90", tex=(70, 4), sun=-1)
        for x in range(-4, W, 11):
            p.poly([(x + 3, 130), (x + 8, 130), (x + 4, 142), (x - 2, 142)], WOOD[2]); p.line([(x + 3, 130), (x + 8, 130)], WOOD[4])
        for y in (132, 139):
            p.rect(0, y, W, y + 1, "#6c7090"); p.line([(0, y), (W, y)], "#c8d0ec")
        for x, y, w, h in ((206, 128, 30, 18), (222, 110, 20, 13), (150, 127, 20, 12), (326, 128, 22, 15)):
            self.block(p, x, y, w, h)
        r = random.Random(8)
        for _ in range(70):
            x, y = r.randint(4, 426), r.choice((r.randint(125, 129), r.randint(143, 147)))
            p.rect(x, y, x + r.randint(0, 3), y + 1, self.R[r.randint(2, 5)])
        for x, s in ((190, 1), (300, -1)):  # picks
            p.line([(x, 128), (x + s * 11, 110)], WOOD[4], w=2); p.line([(x + s * 5, 106), (x + s * 12, 109), (x + s * 16, 116)], "#b8c0dc", w=2)
        self.barrel(p, 60, 129, .75); self.crate(p, 72, 129, 11, 0)
        self.hang = ((82, 14, 22, .0), (178, 14, 18, .3), (132, -45, 20, .55), (206, -45, 18, .8)) if self.up else ((26, 14, 24, .0), (178, 14, 22, .3), (312, 14, 24, .55), (420, -14, 24, .8))

    def giant(self, p, x, g):
        """Head and shoulders out of the living rock, the chest still in the block."""
        X, Y = V.X, V.Y
        R = ramp("38343c 5c545c 887c7c b4a498 dcc8b0 f8e8d0")
        def part(m, seed, base, l):
            self.stone(p, m, R, seed, (15, 12), base, 1.0, 1, l, .8)
        sh_ = np.sqrt(np.clip(1 - pw(np.abs((X - x) / 45), 3.2), 0, 1))
        part((np.abs(X - x) < 45) & (Y > g - 46 * sh_) & (Y < g + 6), 41, 2.0, -.9 * (X - x) / 45 + 1.0 * np.clip((g - 34 - Y) / 14, -1, 1))
        for s in (-1, 1):  # pauldrons
            q = ((X - x - s * 38) / 15) ** 2 + ((Y - g + 34) / 14) ** 2
            part(q < 1, 43 + s, 2.6, -1.4 * (X - x - s * 38) / 15 - 1.4 * (Y - g + 34) / 14)
        m = (np.abs(X - x) < 19 - np.clip(g - 72 - Y, 0, 99) * .9) & (Y > g - 82) & (Y < g - 40)
        part(m, 47, 2.6, -1.3 * (X - x) / 19 - .5 * (Y - g + 62) / 20)
        p.poly([(x - 21, g - 70), (x + 21, g - 70), (x + 19, g - 64), (x + 3, g - 62), (x - 3, g - 62), (x - 19, g - 64)], R[4]); p.line([(x - 21, g - 70), (x + 21, g - 70)], R[5]); p.line([(x - 19, g - 63), (x - 3, g - 61), (x + 3, g - 61), (x + 19, g - 63)], R[0])
        for s in (-1, 1):
            p.rect(x + s * 10 - 5, g - 62, x + s * 10 + 4, g - 57, "#1c1420")
        p.poly([(x - 3, g - 62), (x + 3, g - 62), (x + 5, g - 52), (x - 5, g - 52)], R[3]); p.line([(x - 3, g - 62), (x - 5, g - 52)], R[5]); p.line([(x - 5, g - 51), (x + 5, g - 51)], R[0])
        p.rect(x - 11, g - 47, x + 11, g - 46, "#1c1420"); p.line([(x - 11, g - 45), (x + 11, g - 45)], R[4])
        for z in range(6):
            p.line([(x - 14 + z * 5.5, g - 44), (x - 14 + z * 5.5, g - 39)], R[1])
        self.sigil = [(x + 8 * math.sin(TAU * i / 8), g - 22 + 8 * math.cos(TAU * i / 8)) for i in range(8)]
        for a in range(60):
            q = TAU * a / 60
            p.dot(x + 11 * math.sin(q), g - 22 + 11 * math.cos(q), R[0]); p.dot(x + 11 * math.sin(q) + 1, g - 21 + 11 * math.cos(q), R[4])
        p.line([(x - 30, g - 30), (x - 24, g - 16), (x - 28, g - 4)], R[0]); p.line([(x + 26, g - 20), (x + 31, g - 8)], R[0]); p.line([(x + 6, g - 80), (x + 11, g - 71)], R[0])
        self.eye = (x, g - 60)

    def tunnel(self, p, x, g):
        X, Y = V.X, V.Y
        u = np.maximum(np.abs(X - x) / 24, np.sqrt(((X - x) / 24) ** 2 + (np.minimum(0, Y - g + 18) / 22) ** 2))
        m = (u < 1) & (Y < g + 2) & (Y > g - 42)
        p.paste(m, shaded(ramp("0c0a10 1c1820 3c3038 6c5448"), 3.2 * np.clip(u - .3, 0, 1) + .7 * h2(X // 4, Y // 3, 3) - .2), 0, 1)
        beam(p, x - 25, g - 36, x - 25, g + 2, 5); beam(p, x + 25, g - 36, x + 25, g + 2, 5); beam(p, x - 30, g - 39, x + 30, g - 39, 6)
        p.line([(x - 23, g - 26), (x - 13, g - 36)], WOOD[3], w=3); p.line([(x + 23, g - 26), (x + 13, g - 36)], WOOD[2], w=3)
        p.rect(x - 11, g - 53, x + 11, g - 44, WOOD[2]); p.line([(x - 11, g - 53), (x + 11, g - 53)], WOOD[4]); p.line([(x - 11, g - 43), (x + 11, g - 43)], WOOD[0])
        for a in (-7, -2, 3):
            p.rect(x + a, g - 50, x + a + 2, g - 47, "#f0dcb0")
        self.light(x + 4, g - 18, 26, 26, LAMP, .8, .08, .1); p.rect(x + 7, g - 22, x + 9, g - 18, "#ffd070", .9); p.rect(x + 8, g - 21, x + 8, g - 19, "#fffce0", 1)

    def crane(self, p, x, g):
        beam(p, x, 30, x, g, 7)
        p.poly([(x - 14, g), (x - 9, g - 8), (x + 10, g - 8), (x + 15, g)], self.R[2]); p.line([(x - 9, g - 8), (x + 10, g - 8)], self.R[4])
        beam(p, x - 62, 26, x + 22, 32, 5); p.line([(x - 2, 62), (x - 34, 30)], WOOD[3], w=3); p.line([(x - 2, 61), (x - 34, 29)], WOOD[4])
        p.line([(x, 20), (x - 58, 25)], IRON[3]); p.line([(x, 20), (x + 20, 30)], IRON[3]); p.rect(x - 2, 18, x + 2, 28, WOOD[2])
        self.block(p, x + 12, 44, 13, 11)
        self.wheelc = (x + 1, g - 24)
        p.ell(x - 65, 23, x - 57, 31, IRON[1]); p.ell(x - 63, 25, x - 59, 29, IRON[3])

    def block(self, p, x, y, w, h):
        R = self.R
        p.line([(x - 1, y + 1), (x + w + 2, y + 1)], "#1c1820", w=2)
        for j in range(h):
            for i in range(w):
                v = 2.9 - .9 * i / w - .5 * j / h + .7 * (h2((x + i) // 2, (y - j) // 2, 3) - .5) - .8 * ((i + j) % 7 == 0) + (j == h - 1) * .8 + (i == 0) * .8 - (i == w - 1) * 1.2
                p.dot(x + i, y - j, pick(R, v))
        p.poly([(x, y - h), (x + 4, y - h - 4), (x + w + 3, y - h - 4), (x + w - 1, y - h)], R[4]); p.line([(x + 4, y - h - 4), (x + w + 3, y - h - 4)], R[5]); p.poly([(x + w, y - h), (x + w + 3, y - h - 4), (x + w + 3, y - 4), (x + w, y)], R[1])

    def swing(self, i, t):
        x, y, l, ph = self.hang[i]
        a = .22 * sin(t + ph)
        x0 = x + (11 if y > 0 else -11)
        return x0, x0 + l * math.sin(a), (y if y < 0 and self.up else 14) + 2 + l * math.cos(a)

    def move(self, p, t):
        # the block on its chain, turning
        x = self.mast - 61 + 3 * sin(t)
        for y in range(30, 66):
            a = self.mast - 61 + 3 * sin(t) * (y - 30) / 36
            p.rect(a, y, a + (y % 4 < 2), y, "#b8bcd4" if y % 4 < 2 else "#5c6080")
        w = 17 + 3.5 * math.cos(TAU * t)
        p.line([(x, 65), (x - w, 73)], "#8c90ac"); p.line([(x, 65), (x + w, 73)], "#8c90ac")
        R, s = self.R, w * .42 * sin(t)
        for j in range(24):
            for i in range(-int(w), int(w) + 1):
                fa = i > s
                v = (3.6 if not fa else 2.2) - j / 24 * .8 + .7 * (h2(i // 3, j // 3, 5) - .5) - (abs(i - s) < .6) * -1.2 - ((i * 2 + j) % 9 == 0) * .7 + (j == 0) * .9
                p.dot(x + i, 73 + j, pick(R, v))
        p.rect(x - 1, 73, x + 1, 97, "#7c5c40"); p.line([(x - w, 97), (x + w, 97)], R[0])
        # the wheel that lifts it
        a0 = .25 * sin(t)
        wx, wy = self.wheelc
        for z in range(110):
            q = TAU * z / 110
            for r_ in (12, 13):
                p.dot(wx + r_ * math.sin(q), wy - r_ * math.cos(q), WOOD[4 if q > 3.6 and r_ == 13 else 2])
        for z in range(8):
            q = TAU * z / 8 + a0
            p.line([(wx, wy), (wx + 15 * math.sin(q), wy - 15 * math.cos(q))], WOOD[3])
        p.ell(wx - 2, wy - 2, wx + 2, wy + 2, IRON[3])
        for i in range(4):
            x0, lx, ly = self.swing(i, t)
            p.line([(x0, ly - 4 - self.hang[i][2] * .8), (lx, ly - 4)] if self.up else [(x0, 16), (lx, ly - 4)], IRON[2]); self.head(p, lx, ly)
        # his eyes
        q = t % 1
        self.b = b = float(np.clip(math.sin(math.pi * (q - .12) / .76), 0, 1)) if .12 < q < .88 else 0.0
        x, y = self.eye
        for s in (-1, 1):
            hh = 2.4 * min(1, b * 2.2)
            if b > .05:
                p.rect(x + s * 10 - 4, y - hh + 1, x + s * 10 + 3, y + hh, mixc("#5c2818", "#ffa830", b), .3 + .7 * b); p.rect(x + s * 10 - 2, y - hh * .5 + 1, x + s * 10 + 1, y + hh * .4, mixc("#5c2818", "#fff4b0", b), .3 + .7 * b)
        for i, (a, e) in enumerate(self.sigil):
            k = max(0, min(1, b * 1.6 - i * .06))
            p.rect(a - 1, e - 1, a, e, mixc("#4c444c", "#ffb040", k), k)
        p.poly([(x, y + 34), (x + 4, y + 38), (x, y + 43), (x - 4, y + 38)], mixc("#4c444c", "#ffd070", b), b)
        # the cart, rolling out and back
        cx = 358 + 24 * math.cos(TAU * t)
        a = cx / 5
        im = [(cx - 15, 112), (cx + 15, 112), (cx + 11, 128), (cx - 11, 128)]
        for i, (g, s) in enumerate(((-9, 4), (-2, 5), (5, 4), (10, 3), (-13, 3), (1, 4))):
            col = ("#58d8ec", "#a89484", "#c488f8", "#ffc848", "#8c7c74", "#ccb49c")[i]
            p.poly([(cx + g - s, 112), (cx + g - 1, 111 - s * 1.5), (cx + g + s, 112)], col, .3 if i in (0, 2, 3) else 0); p.line([(cx + g - s, 112), (cx + g - 1, 111 - s * 1.5)], mixc(col, "#ffffff", .5))
        p.poly(im, IRON[1]); p.poly([(cx - 13, 114), (cx - 3, 114), (cx - 4, 127), (cx - 10, 127)], "#545878"); p.rect(cx - 16, 111, cx + 16, 113, IRON[2]); p.line([(cx - 16, 111), (cx + 16, 111)], "#b8c0dc")
        for z in (-12, -4, 4, 12):
            p.dot(cx + z, 116, "#a8b0d0"); p.dot(cx + z * .8, 125, "#a8b0d0")
        for s in (-7, 7):
            p.ell(cx + s - 4, 125, cx + s + 4, 133, IRON[0]); p.ell(cx + s - 3, 126, cx + s + 3, 132, "#747ca0")
            for z in range(2):
                p.line([(cx + s - 3 * math.cos(a + z * 1.57), 129 - 3 * math.sin(a + z * 1.57)), (cx + s + 3 * math.cos(a + z * 1.57), 129 + 3 * math.sin(a + z * 1.57))], IRON[0])

    def glow(self, t):
        out = []
        for i in range(4):
            _, x, y = self.swing(i, t)
            f = 1 + .07 * sin(t * 3 + i * .3) + .04 * sin(t * 7 + i)
            f *= .72 if self.up else 1  # they hang closer together there
            out += [(x, y + 6, 122, 96, (1, .70, .40), 1.25 * f, .07), (x, y + 4, 34, 34, LAMP, .5 * f, .16)]
        for i, (x, y, col, s) in enumerate(self.gems):
            out.append((x, y, 48 * s, 34 * s, col, .55 + .25 * sin(t + i * .23), .10))
        x, y = self.eye
        return out + [(x, y + 2, 60, 34, (1, .6, .2), 1.0 * self.b, .10), (x, y + 38, 46, 34, (1, .65, .25), .9 * self.b, .06), (216, 90, 230, 90, (.95, .78, .66), .30, 0)]

    def breath(self, rgb, L, t):
        return mist(rgb, L, t, 99, "#b0988c", 116, 12, .20, 26)

    def spark(self, d, t):
        for i in range(44):  # dust in the lamplight
            q = (t + i * .618) % 1
            if .1 < q < .9:
                x = (37, 189, 323, 409)[i % 4] + (i * 37) % 84 - 42 + 5 * sin(q + i * .1)
                d.point((x, 30 + (i * 13) % 60 + 14 * q), fill=(236, 200, 150) if i % 3 else (180, 144, 110))
        for i, (x, y, col, s) in enumerate(self.gems):
            if abs(((t - i / 9) % 1) - .5) < .045:
                d.line([x - 3, y - 4, x + 3, y - 4], fill=(255, 255, 255)); d.line([x, y - 7, x, y - 1], fill=(255, 255, 255))
        for i, x in enumerate((144, 256, 344)):  # grit off the ledges
            for j in range(6):
                q = (t * 2 + j * .17 + i * .4) % 1
                d.point((x + j % 2, 64 + q * q * 58), fill=(200, 176, 148))


class HollowMarsh(Area):
    """Black water and mist, and the wisps you shouldn't follow, each with its double in the water. A witch's hut stands lit on
    its stilts, a boat went down half way there, and something hooded crosses the far bank."""
    body, moon = None, (120, 20, 9)
    skyc, far = ("#0c1c2c", "#143844", "#2c6464", "#5c988c", "#94c4a4"), 98
    cloud, stars_n, ray, low = ("#183c48", "#7cb4a8", .48, .70), 50, 0, ("#a0d4c0", .20)
    fall, fallk, smokec = (.60, 1.0, .88), .26, "#a4c8b8"
    amb, rim, rimk = (.56, .76, .78), "#a8e0c8", .34
    shore, water = 104, ("#143c44", .30)
    WISP = (.44, 1.0, .78)
    HOMES = ((222, 74, 34, .0), (290, 88, 20, .35), (62, 80, 24, .6), (172, 94, 16, .8), (398, 72, 22, .15), (256, 52, 24, .5), (18, 96, 12, .9), (330, 100, 18, .25))
    tree, crosses = (112, 126), (268, 26)   # the old tree; the hooded one: the middle of his walk, and how far
    tall = {"cx": 332, "body": "moon", "moon": (352, -50, 17), "side": -1, "facec": "#e4f8dc", "halo": ("#5cb8a4", "#b8f0d0"), "ray": .10, "beam_": "#8cdcc4", "tree": (284, 130), "crosses": (296, 24),
            "HOMES": ((300, 84, 12, .0), (320, 92, 16, .35), (390, 78, 14, .15), (346, -4, 26, .5), (306, -58, 16, .8), (330, 104, 22, .25), (384, -34, 12, .6))}

    def paint(self, p):
        ground(p, ridge(3, 84, (8, 7), (40, 3)), "#2c5c60", "#4c807c", 3, lit=.06, haze=("#80b4a4", .5), sun=-1)
        r = random.Random(5)
        for i in range(20):  # drowned trees, far off
            x = 8 + i * 22 + r.randint(-6, 6)
            h = r.randint(24, 44)
            col = "#2c5458"
            p.line([(x, 98), (x + r.randint(-3, 3), 98 - h)], col, 0, .08, 2)
            for z in range(3):
                q = r.uniform(.4, .9)
                s = r.choice((-1, 1))
                p.line([(x, 98 - h * q), (x + s * r.randint(5, 11), 98 - h * q - r.randint(4, 10))], col, 0, .08)
        ground(p, ridge(5, 97, (9, 4), (50, 1.5)), "#1c4040", "#3c6c58", 5, "#5c9478", lit=.25, haze=("#4c8474", .3), sun=-1)
        X, Y = V.X, V.Y
        self.wat = Y > 104 + 1.5 * dsin(X * .05) + 2 * (noise(7, X, Y * 0, 60, 1) - .5)
        p.paste(self.wat, full(WATER), 0, 1)
        self.hut(p, 352, 106)
        # hummocks
        for x, y, w, h in ((190, 112, 40, 6), (268, 118, 46, 7), (20, 116, 44, 8)):
            m = ((X - x) / (w / 2)) ** 2 + (np.minimum(0, Y - y) / h) ** 2 < 1
            p.paste(m & (Y <= y + 1), shaded(ramp("142c28 24483c 3c6c48 6c9c5c"), 1.6 + 1.6 * fbm(9, X, Y, 80, 4, 2) - .16 * (Y - y + h) + .4), 0, 1); p.line([(x - w / 2 + 2, y + 1), (x + w / 2 - 2, y + 1)], "#0c2020")
            for _ in range(w // 2):
                a = r.uniform(-w / 2, w / 2)
                b = y - h * math.sqrt(max(0, 1 - (a / (w / 2)) ** 2)) + 1
                p.line([(x + a, b + 1), (x + a + r.choice((-1, 0, 1)), b - r.randint(2, 6))], r.choice(("#3c6c48", "#6c9c5c", "#24483c")))
        if not self.up:
            self.gnarl(p, *self.tree)
        self.boat(p, 226, 124)
        # the walk, what's left of it
        for i, x in enumerate(range(262, 330, 9)):
            if i in (3, 4):
                continue
            y = 112 + (i % 3 == 1) + (i > 4) * -2
            p.rect(x, y - 3, x + 1, y + 6, BARK[1]); p.poly([(x - 1, y - 3), (x + 8, y - 3 + (i % 2)), (x + 8, y - 1 + (i % 2)), (x - 1, y - 1)], BARK[3]); p.line([(x - 1, y - 3), (x + 8, y - 3 + (i % 2))], BARK[4])
        for x, y, w in ((158, 128, 9), (174, 132, 7), (288, 130, 10), (304, 126, 7), (252, 134, 8), (60, 132, 8), (330, 134, 9), (200, 134, 6)):  # lily pads
            p.ell(x - w, y - 2, x + w, y + 2, "#24583c"); p.ell(x - w + 1, y - 2, x + w - 1, y + 1, "#4c8c50"); p.poly([(x, y), (x + w, y - 1), (x + w, y + 1)], WATER); p.line([(x - w + 2, y - 2), (x + w - 4, y - 2)], "#84bc70")
        for x, y in ((174, 129), (304, 123)):
            p.poly([(x - 4, y), (x - 2, y - 4), (x, y - 1), (x + 2, y - 4), (x + 4, y), (x, y + 1)], "#e8b8e0"); p.poly([(x - 2, y), (x, y - 5), (x + 2, y)], "#fff0fc"); p.dot(x, y - 1, "#ffe070")
        if self.up:
            self.arms(p); self.gnarl(p, *self.tree)
        # the near bank
        top = 140 - 9 * dexp(-(((COL - 40) / 70.0) ** 2) ** 1) - 8 * dexp(-((COL - 410) / 60.0) ** 2) + ridge(17, 0, (30, 2))
        ground(p, top, "#10241c", "#3c6444", 17, "#6c9c5c", tex=(70, 4), sun=-1)
        self.tufts(p, 200, 130, 149, 8, lambda x, y: y < top[max(0, min(575, x))], (2, 6), ["#1c3c2c", "#2c5c38", "#4c8448", "#7cac5c"])
        for x, y, s in ((74, 136, 5), (81, 139, 3), (66, 139, 4), (372, 137, 5), (380, 140, 4), (300, 142, 3)):  # mushrooms with a light of their own
            p.rect(x - 1, y - s, x, y, "#c8ece0", .2); p.ell(x - s, y - s * 2, x + s - 1, y - s + 1, "#38b8a0", .55); p.ell(x - s + 1, y - s * 2, x + s - 3, y - s, "#98fce0", .8)
            self.light(x, y - s, 22, 13, self.WISP, .5, .06, x * .17)
        self.reeds = [(x, r.randint(14, 28), r.random(), r.random() < .45, 134 + r.randint(0, 8)) for x in [r.gauss(26, 16) for _ in range(34)] + [r.gauss(414, 13) for _ in range(26)] + [r.gauss(140, 12) for _ in range(16)] + [r.gauss(270, 10) for _ in range(12)]]

    def arms(self, p):
        """The upright view: a greater tree over the hut, its boughs right across the sky."""
        im, d = blank(180, 262)
        r = random.Random(8)
        bk = ramp("101a20 1c2c30 304440 4c6858 749478")
        limb(d, 142, 250, 150, 100, 26, 20, bk, r, 7); limb(d, 150, 102, 134, 24, 20, 12, bk, r, -7)
        self.over = []
        def grow(a, b, ang, l, w, n):
            e, f = a + math.sin(ang) * l, b - math.cos(ang) * l
            limb(d, a, b, e, f, w, max(1, w * .6), bk, r, r.uniform(-3, 3))
            self.over.append((e, f, n))
            if n:
                for s in (-1, 1):
                    grow(e, f, ang + s * r.uniform(.25, .70), l * r.uniform(.58, .78), max(1, w * .6), n - 1)
        for a, b, ang, l, w in ((149, 112, -1.15, 40, 11), (146, 74, -1.35, 46, 10), (138, 40, -.95, 40, 9), (134, 28, .30, 26, 8)):
            grow(a, b, ang, l, w, 3)
        p.stamp(im, 246, V.top - 6, .7)
        self.over = [(246 + a, V.top - 6 + b, r.randint(9, 28), r.random()) for a, b, n in self.over if n < 3 and r.random() < .7]

    def hut(self, p, x, g):
        bd = ramp("241c24 3c3034 5c4c48 80706a a49484")
        for a, l in ((-26, 14), (-10, 17), (10, 17), (27, 14)):  # stilts
            p.line([(x + a, g - 22), (x + a + a * .12, g + l)], bd[1], w=3); p.line([(x + a - 1, g - 22), (x + a - 1 + a * .12, g + l)], bd[3])
        p.line([(x - 28, g + 2), (x + 10, g - 18)], bd[2]); p.line([(x + 28, g + 2), (x - 10, g - 18)], bd[2])
        self.boards(p, x - 26, g - 52, x + 26, g - 23, bd, 5, 3, 1.05)
        self.boards(p, x - 38, g - 23, x + 34, g - 20, BARK, 9, 5); p.line([(x - 38, g - 23), (x + 34, g - 23)], BARK[4]); p.line([(x - 38, g - 19), (x + 34, g - 19)], bd[0])
        for j in range(30):  # a crooked roof, shaggy with moss
            q = j / 29
            c0 = x + 7 * (1 - q) ** 2 * 1.6
            hw = 3 + 32 * q ** 1.15
            for i in range(-int(hw), int(hw) + 1):
                v = 2.3 - 1.1 * i / hw + .9 * (h2((c0 + i) // 2, j // 3, 3) - .5) - (j % 6 == 5) * 1.3
                moss = h2((c0 + i) // 3, j // 2, 9) < .34
                p.dot(c0 + i, g - 82 + j + (abs(i) > hw - 3) * 1, pick(ramp("1c3428 2c5038 4c7848 7ca45c a4c878") if moss else ramp("2c2430 44384a 645460 887680 a89498"), v))
        for i in range(-34, 35, 2):
            p.line([(x + i, g - 53), (x + i, g - 51 + (i * 7) % 4)], "#3c6444")
        p.rect(x - 18, g - 86, x - 12, g - 66, STONE[1]); p.line([(x - 18, g - 86), (x - 18, g - 66)], STONE[3]); p.rect(x - 19, g - 88, x - 11, g - 86, STONE[2])
        for y in range(g - 84, g - 66, 4):
            p.line([(x - 18, y), (x - 12, y)], STONE[0])
        self.smokes = ((x - 15, g - 90),)
        self.sash(p, x + 9, g - 45, 10, 12, True, 5, BARK, (2, 2), wood=bd, cur=False); self.light(x + 14, g - 38, 60, 44, WARM, .5, .05, .3)
        self.door(p, x - 10, g - 24, 6, 21, "#5c4840", True, BARK, 2)
        self.hanglamp(p, x - 26, g - 44, -1, .4, .9)
        for a, h in ((-3, 6), (0, 9), (3, 6)):  # herbs, a cauldron, a broom
            p.line([(x + 24 + a, g - 50), (x + 24 + a * .5, g - 50 + h)], ("#8cac5c", "#c87c9c", "#a4c878")[(a + 3) // 3])
        p.line([(x + 30, g - 24), (x + 26, g - 44)], WOOD[4]); p.poly([(x + 28, g - 24), (x + 33, g - 24), (x + 31, g - 32), (x + 29, g - 32)], "#c89c50")
        for y in range(g - 18, g + 12, 4):
            p.line([(x - 40, y), (x - 34, y)], bd[3])
        p.line([(x - 40, g - 20), (x - 40, g + 12)], bd[2]); p.line([(x - 34, g - 20), (x - 34, g + 12)], bd[2])

    def gnarl(self, p, x, g):
        """The old tree: a hollow with something in it, roots in the water, moss hanging."""
        im, d = blank(190, 134)
        r = random.Random(12)
        bk = ramp("141c20 243034 3c4c48 5c7464 88a488")
        cx, cy = 95, 126
        limb(d, cx, cy, cx - 6, cy - 46, 26, 17, bk, r, 5)
        limb(d, cx - 6, cy - 44, cx + 4, cy - 82, 17, 10, bk, r, -6)
        def grow(a, b, ang, l, w, n):
            e, f = a + math.sin(ang) * l, b - math.cos(ang) * l
            limb(d, a, b, e, f, w, max(1, w * .6), bk, r, r.uniform(-3, 3))
            tips.append((e, f, n))
            if n:
                for s in (-1, 1):
                    grow(e, f, ang + s * r.uniform(.30, .80), l * r.uniform(.56, .76), max(1, w * .6), n - 1)
        tips = []
        for a, b, ang, l, w in ((-6, -46, -1.15, 34, 9), (-2, -54, 1.05, 34, 9), (4, -80, -.55, 24, 7), (4, -80, .55, 26, 7), (-8, -30, 1.45, 22, 6)):
            grow(cx + a, cy + b, ang, l, w, 3)
        for a, e, w in ((-13, -34, 8), (12, 36, 8), (-6, -18, 7), (7, 20, 7), (0, 4, 8)):
            limb(d, cx + a * .6, cy - 10, cx + e, cy + 6, w, 2, bk, r, -a * .25)
        p.stamp(im, x - cx, g - cy)
        self.strands = [(x - cx + a, g - cy + b, r.randint(7, 20), r.random()) for a, b, n in tips if n in (0, 1, 2) and r.random() < .62 and 0 < g - cy + b < 100] + getattr(self, "over", [])
        p.ell(x - 12, g - 38, x - 1, g - 20, "#080c10"); p.line([(x - 12, g - 34), (x - 9, g - 38), (x - 4, g - 39)], bk[4])
        self.hollow = (x - 7, g - 30)
        for a, b in ((-15, -14), (14, -10), (-11, -52), (10, -20)):  # bracket fungus
            p.ell(x + a - 4, g + b - 2, x + a + 4, g + b + 1, "#c8945c"); p.line([(x + a - 3, g + b - 2), (x + a + 3, g + b - 2)], "#f4d49c")

    def boat(self, p, x, g):
        p.poly([(x - 26, g - 12), (x - 20, g - 9), (x + 14, g + 1), (x - 16, g + 2), (x - 23, g - 2)], BARK[1])
        p.poly([(x - 26, g - 12), (x - 22, g - 6), (x + 14, g + 1), (x - 4, g - 6)], "#14181c")
        p.line([(x - 26, g - 12), (x - 10, g - 9), (x + 14, g + 1)], BARK[4]); p.line([(x - 24, g - 7), (x - 14, g - 4), (x + 4, g + 1)], BARK[3]); p.line([(x - 23, g - 4), (x - 12, g)], BARK[2])
        p.line([(x - 26, g - 12), (x - 28, g - 18)], BARK[3], w=2); p.line([(x - 6, g - 7), (x + 8, g - 24)], BARK[4])
        p.ell(x + 6, g - 28, x + 11, g - 22, BARK[3])
        self.head(p, x - 28, g - 26); self.light(x - 28, g - 22, 40, 30, GREEN, .0, 0)

    def wisps(self, t):
        for x, y, a, ph in self.HOMES:
            yield x + a * sin(t + ph), y + 5 * sin(t * 2 + ph), .75 + .25 * sin(t * 3 + ph)

    def move(self, p, t):
        # the hooded one on the far bank
        x, y = self.crosses[0] - self.crosses[1] * math.cos(TAU * t), 98 + 1.2 * sin(t * 3)
        for j in range(26):
            q = j / 25
            s = 2.4 * q * q * sin(t * 2 - q * .4)
            hw = 3.2 * math.sqrt(max(0, 1 - ((j - 4) / 4.4) ** 2)) if j < 6 else 2.6 + 5.0 * (q - .2) + .5 * math.sin(j)
            for i in range(-int(hw), int(hw) + 1):
                if j > 21 and (i + j) % 3 == 0:
                    continue
                p.dot(x + i - s, y - 28 + j, "#1c2c38" if i > 0 else "#2c4450", 0, .5)
        p.rect(x - 1, y - 25, x + 1, y - 22, "#04080c"); p.dot(x - 1, y - 24, "#a0ffe0", 1); p.dot(x + 1, y - 24, "#a0ffe0", 1)
        for a, b, l, ph in self.strands:  # moss, hanging
            for i in range(l):
                s = 1.8 * (i / 18) * sin(t + ph)
                p.dot(a + s, b + i, ("#4c7458", "#6c9c70", "#3c5c4c")[(i + int(ph * 9)) % 3]); 
                if i < l * .6:
                    p.dot(a + 1 + s, b + i, "#3c5c4c")
        hx, hy = self.hollow
        if not .30 < t < .33 and not .72 < t < .75:
            look = 1 if .4 < t < .7 else 0
            p.rect(hx - 3 + look, hy, hx - 2 + look, hy + 1, "#ffd860", 1); p.rect(hx + 1 + look, hy, hx + 2 + look, hy + 1, "#ffd860", 1)
        for x, h, ph, head, b in self.reeds:
            s = 2.4 * sin(t - x / 432 * 2 + ph * .2)
            col = ("#3c6444", "#5c8c50", "#84ac60")[int(ph * 2.99)]
            p.line([(x, b), (x + s * .4, b - h * .6), (x + s, b - h)], col)
            if head:
                p.rect(x + s - 1, b - h - 5, x + s, b - h, "#6c4430"); p.line([(x + s - 1, b - h - 5), (x + s - 1, b - h)], "#a87450")
            else:
                p.line([(x + s * .3, b - h * .4), (x + s * .3 + (3 if ph > .5 else -3), b - h * .8)], col)
        self.heron(p, 46, 122, t)
        q = (t * 2) % 1  # a frog on his pad
        y = 126 - (1 if q < .5 else 0)
        dots(p, 284, y - 4, ["ge...", "gggg.", "lgggg", "ll.gg"], {"g": "#5cb054", "l": "#c8e484", "e": "#ffe060"}); 
        if q < .5:
            p.ell(281, y - 2, 284, y + 1, "#e0f4a8")
        for x, y, b in self.wisps(t):
            p.ell(x - 3, y - 3, x + 3, y + 3, [120, 250, 200], 1); p.ell(x - 2, y - 2, x + 2, y + 2, "#d0fff0", 1)
            p.poly([(x - 2.5, y - 1), (x + 2 * sin(t * 4 + x), y - 9 - b * 3), (x + 2.5, y - 1)], [96, 230, 180], 1); p.rect(x - 1, y - 1, x + 1, y + 1, "#ffffff", 1)

    def heron(self, p, x, y, t):
        c0, c1, c2 = "#8ca4b4", "#c8dce0", "#5c7484"
        up = float(smooth(.35, .45, np.array(t)) * (1 - smooth(.8, .92, np.array(t))))
        for a in (-1, 3):
            p.line([(x + a, y - 14), (x + a, y + 1)], "#c89c60")
        p.poly([(x - 10, y - 13), (x - 2, y - 21), (x + 6, y - 20), (x + 5, y - 14), (x - 1, y - 12)], c0); p.poly([(x - 10, y - 13), (x - 3, y - 19), (x + 3, y - 17)], c2); p.line([(x - 2, y - 21), (x + 6, y - 20)], c1)
        hx, hy = x + 10 + 2 * up, y - 27 - 6 * up
        p.line([(x + 5, y - 18), (x + 9, y - 22), (x + 6 + up, y - 26 - 3 * up), (hx, hy)], c1, w=2)
        p.rect(hx - 1, hy - 2, hx + 2, hy, c1); p.line([(hx + 3, hy - 1), (hx + 10, hy + 1 - 2 * up)], "#f0b850"); p.line([(hx - 1, hy - 2), (hx - 6, hy - 3)], "#1c2430"); p.dot(hx + 1, hy - 1, "#1c1c1c")

    def glow(self, t):
        out = []
        for x, y, b in self.wisps(t):
            out += [(x, y + 3, 76, 52, self.WISP, 1.0 * b, .10), (x, y, 22, 20, self.WISP, .5 * b, .22)]
        return out

    def ripple(self, rgb, t):
        for x, y, b in self.wisps(t):  # long lights on the water
            w = 5 + np.clip(V.Y - 104, 0, 60) * .10
            k = np.clip(1 - np.abs(V.X - x - 2 * dsin(V.Y * .9 + TAU * t * 2)) / w, 0, 1) * np.clip(1 - (V.Y - 104) / 46, 0, 1) * (.35 + .65 * (dsin(V.Y * 1.7 - TAU * t * 2 + x) > -.1)) * b
            rgb = rgb + arr("#48d8a4") * (k * .55)[..., None]
        for i, (x, y) in enumerate(((160, 122), (320, 128), (240, 132), (90, 134))):  # bubbles
            q = (t + i * .29) % 1
            d = np.sqrt((V.X - x) ** 2 + ((V.Y - y) * 3.2) ** 2)
            rgb = rgb + (np.abs(d - q * 15) < 1.0)[..., None] * 60.0 * (1 - q)
        return rgb

    def breath(self, rgb, L, t):
        rgb = mist(rgb, L, t, 103, "#a0d4c4", 100, 10, .50, 40)
        return mist(rgb, L, t, 104, "#a8dccc", 124, 8, .26, -50)

    def spark(self, d, t):
        self.flies(d, t, 30, 10, 420, 60, 140, 5, (180, 255, 210))
        for x, y, b in self.wisps(t):
            for j in range(1, 6):  # sparks they drop
                q = (t * 2 + j * .2 + x * .0) % 1
                d.point((x + 3 * math.sin(j * 2.1 + q * 3), y + 4 + q * 14), fill=(150, 250, 210) if q < .5 else (70, 150, 130))
