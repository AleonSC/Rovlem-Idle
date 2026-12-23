"""The combat areas near town, in detail: the Training Yard, Lemrov Outskirts, the Forest Road and the Old Barrow."""

import math
import random

import numpy as np

from .living_areas_kit import (BARK, BLUE, COL, GOLD, H, IRON, LAMP, RED, STONE, TAU, TILE, V, W, WARM, WOOD, Area, arr,
                               beam, blank, broad, dots, dsin, fern, fir, flame, ground, h2, hazed, leaves, limb, masonry,
                               mist, mixc, noise, on, peaks, pick, pw, ramp, ridge, sh, shaded, shafts, sin, smooth, sparks)
from .living_areas_wilds import HollowMarsh

EARTH = ramp("3a2a2c 5c4438 80604a a88464 c8a880")


class TrainingYard(Area):
    """The keep's courtyard at dusk: torches along the wall, the brazier before the great door, banners stirring. Two recruits
    cross swords, an archer looses at the butts, the captain walks the wall."""
    body, moon = None, (420, 60, 9)
    skyc, far, B = ("#1a1a50", "#40307c", "#86488c", "#d86c7c", "#ffb27c"), 84, 121
    cloud = ("#4c3474", "#f0988c", .47, .75)
    stars_n, ray, low, fall, fallk = 50, 0, ("#a08090", .12), (1.0, .62, .56), .34
    amb, rim, rimk = (.74, .66, .92), "#ffc4a4", .5
    wallc = ramp("3a3040 5c4c58 7c6a70 a08c8c c8b4a8")
    wallfront, walk = None, 90              # the captain's beat: its middle
    tall = {"walk": 216}

    def paint(self, p):
        g, st = self.B, self.wallc
        if self.up:
            self.great(p, st)
        # the town and the hills beyond the wall
        ground(p, ridge(3, 60, (7, 8), (30, 2)), "#5c3c78", "#7c5088", 3, lit=.05, haze=("#c4708c", .5), sun=1)
        for i, (x, w, h) in enumerate(((58, 12, 22), (76, 18, 14), (98, 14, 18), (300, 16, 16), (318, 12, 26), (338, 20, 14), (364, 13, 19))):
            p.rect(x, 62 - h, x + w, 66, "#5a3f74", 0, .06); p.poly([(x - 2, 62 - h), (x + w / 2, 52 - h), (x + w + 2, 62 - h)], "#4c3468", 0, .06)
            if i % 2:
                p.rect(x + w // 2 - 1, 58 - h // 2, x + w // 2, 60 - h // 2, "#ffc870", .8)
        # the keep
        self.wall(p, 156, 22, 276, 70, st, 11, 9, 5, lit=.80, catch=.5)
        self.merlons(p, 154, 278, 22, 7, 5, 6, st, .84); self.course(p, 153, 279, 23, st, 2, .85)
        for x in (150, 262):
            self.rounded(p, x, x + 20, 14, 70, st, 13 + x, 6, 5, .84, 0, .5); self.course(p, x - 2, x + 22, 15, st, 2, .9)
            for q in range(x - 2, x + 22, 6):
                p.rect(q, 9, q + 3, 14, sh(st[2], .85)); p.line([(q, 9), (q + 3, 9)], sh(st[4], .95))
            self.sash(p, x + 8, 28, 5, 9, True, 2, st, (1, 2), sill=False, k=.8, glow=False, cur=False)
        for i, x in enumerate((184, 201, 224, 241)):
            self.sash(p, x, 32, 7, 13, i != 3, 4, st, (2, 3), sill=False, k=.85, cur=False)
        self.light(216, 40, 80, 40, WARM, .45, .03, .3)
        # the curtain wall: walk, stones, slits, buttresses
        self.wall(p, 0, 60, W, g, st, 21, 12, 6)
        self.course(p, 0, W, 66, st, 2); self.course(p, 0, W, 100, st, 2, .9)
        self.merlons(p, 0, W, 60, 9, 6, 8, st)
        for x in (60, 124, 302, 372):
            p.rect(x, 76, x + 1, 88, "#1c1622"); p.rect(x - 2, 81, x + 3, 82, "#1c1622"); p.line([(x - 1, 75), (x + 2, 75)], st[4])
        for x0, x1 in ((6, 40), (392, 426)):
            self.rounded(p, x0, x1, 46, g, st, 31 + x0, 9, 6, 1.0, 3); self.course(p, x0 - 3, x1 + 3, 47, st, 3)
            for q in range(x0 - 3, x1, 9):
                p.rect(q, 38, q + 5, 46, st[2]); p.line([(q, 38), (q + 5, 38)], st[4]); p.line([(q + 5, 39), (q + 5, 46)], st[3]); p.line([(q, 39), (q, 46)], st[1])
            self.sash(p, (x0 + x1) // 2 - 4, 60, 8, 14, True, 4, st, (2, 3), cur=False)
        self.creeper(p, 146, g, 16, 40, 5, 130, 160); self.creeper(p, 384, g, 14, 34, 6, 366, 394)
        # the great door, its arch, the garrison's sun over it
        self.door(p, 216, g, 21, 45, "#7a4a2c", True, STONE, 6, True, True)
        for a, s in ((-15, 1), (15, -1)):
            p.line([(216 + a, g - 26), (216 + a + s * 7, g - 26)], IRON[3])
        p.ell(207, 62, 225, 76, GOLD[1]); p.ell(209, 63, 223, 75, GOLD[2]); p.ell(212, 65, 220, 73, GOLD[4])
        for i in range(12):
            a = TAU * i / 12
            p.line([(216 + 8 * math.cos(a), 69 + 6 * math.sin(a)), (216 + 11 * math.cos(a), 69 + 8 * math.sin(a))], GOLD[3])
        for x, ph in ((88, .1), (156, .35), (276, .6), (346, .85)):
            self.torch(p, x, 86, ph, 1.15)
        # the yard
        ground(p, np.full(576, float(g)), "#4a3434", "#947058", 41, "#b08868", tex=(56, 5), sun=1)
        X, Y = V.X, V.Y
        q = (np.abs(X - 216) < 30 + (Y - g) * 1.5 + 3 * h2(np.floor(X / 5), np.floor(Y / 4), 3)) & (Y > g)
        from .living_alley import COBBLE
        p.paste(q, shaded(COBBLE, 1.2 + 2.6 * h2(np.floor(X / 8 + (np.floor(Y / 5) % 2) * .5), np.floor(Y / 5), 6) - 1.8 * (np.floor(Y) % 5 == 0) - 1.2 * (np.floor(X + (np.floor(Y / 5) % 2) * 4) % 8 == 0)) * arr("#fff0e4") / 255, 0, 1)
        r = random.Random(9)
        for _ in range(90):
            x, y = r.randint(8, 425), r.randint(g + 3, 146)
            if abs(x - 216) > 50:
                p.line([(x, y), (x + r.randint(-3, 3), y - 1)], r.choice(["#d8b060", "#a88448", "#64483c"]))
        # butts, racks, stores
        self.target(p, 116, 139); self.target(p, 326, 135)
        self.rack(p, 164, 126)
        self.barrel(p, 358, 127, .9); self.barrel(p, 374, 129, .8)
        self.crate(p, 262, 127, 12, 1); self.crate(p, 277, 128, 9, 0); self.crate(p, 266, 111, 8, 0)
        for j in range(3):  # straw bales
            x, y = 48 + j * 13 - (j == 2) * 19, 127 - (j == 2) * 8
            p.rect(x, y - 7, x + 12, y, "#b88c44"); p.line([(x, y - 7), (x + 12, y - 7)], "#ecc878"); p.line([(x, y), (x + 12, y)], "#6c4c2c")
            for a in range(x + 1, x + 12, 2):
                p.dot(a, y - 5 + (a * 7) % 4, "#dcb060")
            p.rect(x + 4, y - 7, x + 4, y, "#7c5830"); p.rect(x + 9, y - 7, x + 9, y, "#7c5830")
        self.dummy(p, 24, 142, 0)
        for x, col in ((304, RED), (312, BLUE)):  # shields leaning
            p.ell(x - 5, 117, x + 5, 129, col[1]); p.ell(x - 4, 118, x + 3, 127, col[2]); p.ell(x - 1, 121, x + 1, 124, GOLD[3]); p.line([(x - 4, 119), (x - 1, 117)], col[3])
        self.brazier(p, 216, 137, 1.35, .2)
        self.tufts(p, 60, g - 1, g + 2, 6, lambda x, y: 176 < x < 256, (2, 4))

    def great(self, p, st):
        """What only the upright view sees: the great tower over the keep, its two turrets, windows lit all the way up."""
        slate = ramp("2c2448 443868 64548c 8c78ac c09cc0")
        for x, y, w, hh in ((177, -26, 11, 30), (255, -14, 11, 28)):
            self.rounded(p, x - w, x + w, y, 30, st, 60 + x, 6, 5, .70, 0, .5); self.course(p, x - w - 2, x + w + 2, y, st, 2, .8)
            self.cone(p, x, y - hh, y - 1, w + 4, slate, 61, .82, 4, 3, 1.2)
            self.sash(p, x - 3, y + 9, 6, 10, True, 3, st, (2, 2), sill=False, k=.8, glow=False, cur=False)
        self.rounded(p, 194, 238, -44, 24, st, 71, 8, 6, .80, 0, .5)
        self.course(p, 191, 241, -44, st, 3, .92); self.course(p, 193, 239, -10, st, 2, .85)
        for q in range(191, 242, 6):
            p.rect(q, -41, q + 2, -37, sh(st[1], .8)); p.line([(q, -41), (q + 2, -41)], sh(st[3], .9))
        self.merlons(p, 191, 241, -45, 6, 4, 6, st, .92)
        self.cone(p, 216, -88, -52, 19, slate, 73, .9, 5, 3, 1.25)
        for x, y, w, h in ((212, -32, 9, 15), (200, -2, 7, 12), (213, -2, 7, 12), (226, -2, 7, 12)):
            self.sash(p, x, y, w, h, True, 4, st, (2, 3), sill=False, k=.85, cur=False)
        self.light(216, -22, 60, 40, WARM, .45, .03, .6)

    def move(self, p, t):
        if self.up:
            self.pennant(p, 216, -100, t, RED, 26, 12, .2, 1, True, .9, 14); self.pennant(p, 177, -63, t, BLUE, 13, 7, .6, 1, True, .7, 8); self.pennant(p, 255, -49, t, BLUE, 13, 7, .9, 1, True, .7, 8)
        for x, ph, cols in ((160, .0, RED), (272, .35, RED)):
            self.pennant(p, x, 0, t, cols, 17, 8, ph, 1, True, .6, 14)
        for x, ph in ((23, .2), (409, .6)):
            self.pennant(p, x, 26, t, BLUE, 18, 9, ph, 1 if x < 200 else -1, True, 1, 20)
        # the captain on the wall walk
        x = self.walk + 34 * -math.cos(TAU * t)
        self.guard(p, x, 66, t, 1 if t < .5 else -1, True, RED, True, False, True, .9, 12)
        if self.wallfront is None:
            self.wallfront = np.asarray(self.p.img).astype(np.float64), (np.asarray(self.p.ca) > 0) & ((V.Y >= 60) | (V.Y >= 52) & (V.X % 15 < 9)) & (V.X > self.walk - 48) & (V.X < self.walk + 60) & (V.Y < 67)
        p.paste(self.wallfront[1], self.wallfront[0], 0, 1)
        for x, ph in ((170, .0), (246, .4)):
            self.drape(p, x, 72, 15, 40, t, RED, ph, "sword")
        # two recruits: a cut, a parry, round again
        beat = (t * 4) % 1
        lunge = max(0.0, math.sin(TAU * beat)) * 3
        turn = int(t * 4) % 2
        a, b = 62 + (lunge if turn else -1), 92 - (lunge if not turn else -1)
        for x, d, cols in ((a, 1, BLUE), (b, -1, RED)):
            self.guard(p, x, 142, t, d, False, cols, False, False, True)
            up = 6 * math.sin(TAU * beat) if (d > 0) == bool(turn) else 2
            p.line([(x + 4 * d, 129), (x + 7 * d, 128 - up * .4)], "#c8ccdc", w=2)
            p.line([(x + 7 * d, 128 - up * .4), (x + 15 * d, 122 - up)], "#f4f6ff"); p.line([(x + 7 * d, 129 - up * .4), (x + 15 * d, 123 - up)], "#8c94b4")
        self.clash = (77 + (1 if turn else -1), 122, beat)
        # the archer, and his arrow
        x, y = 392, 143
        self.guard(p, x, y, t, -1, False, BLUE, False, False, False)
        q = (t * 2) % 1
        pull = 5 * min(1, q / .45) if q < .5 else 0
        for j in range(-9, 10):
            p.dot(x - 11 + abs(j) ** 1.6 * .10, y - 13 + j, "#c08850")
        p.line([(x - 8, y - 22), (x - 8 + pull, y - 13), (x - 8, y - 4)], "#e8e4f0")
        p.line([(x - 4, y - 14), (x - 10, y - 13)], "#ecc098")
        if q < .5:
            p.line([(x - 14 + pull, y - 13), (x - 6 + pull, y - 13)], "#f0dcb0")
        elif q < .62:
            k = (q - .5) / .12
            a = x - 14 - k * 46
            p.line([(a, y - 13 - k * 13), (a + 9, y - 13 - k * 13 + 2)], "#fff4d0")

    def spark(self, d, t):
        sparks(d, 216, 112, t, 26, 20, 76, [(255, 236, 160), (255, 168, 70), (232, 90, 44), (120, 48, 50)])
        x, y, beat = self.clash
        if .12 < beat < .34:
            for i in range(8):
                a = i * .8 + beat * 3
                r = (beat - .1) * 26
                d.point((x + r * math.cos(a), y + r * .7 * math.sin(a)), fill=(255, 248, 200))
        for i in range(3):  # swifts over the keep
            q = (t + i * .06) % 1
            self.bird(d, 330 - 260 * q + i * 9, (-62 if self.up else 20) + 7 * sin(q + i * .2) + i * 3, 1 if sin(t * 9 + i * .3) > 0 else -1, (50, 34, 78), 2)


class Outskirts(Area):
    """Farmland at sunset: the low sun beside the windmill, its rays over the wheat. The sails turn, sheep graze, the hens
    peck, a cart waits on the road to the village."""
    body, moon = "sun", (176, 60, 13)
    skyc, far, B = ("#34347c", "#7a4c94", "#d4627c", "#ff9c64", "#ffe09c"), 84, 118
    cloud, cy = ("#84487c", "#ffc890", .47, .85), 8
    stars_n, ray, low, fall, fallk = 0, .34, ("#ffc890", .14), (1.0, .66, .38), .60
    halo, facec, beam_ = ("#ff9c50", "#ffe0a0"), "#fff8d8", "#ffb868"
    tall = {"cx": 238, "moon": (200, 57, 13), "side": -1}
    amb, rim, rimk, smokec = (.80, .66, .76), "#ffdc94", .6, "#f0c0b0"

    def paint(self, p):
        ground(p, peaks(5, 84, ((40, 62, 80), (300, 58, 90), (410, 64, 70)), 2), "#8c5480", "#b06c7c", 5, lit=.05, haze=("#f0987c", .55), sun=-1)
        ground(p, ridge(7, 86, (7, 7), (26, 1.5)), "#5c4458", "#947050", 7, lit=.12, rim="#e8a868", haze=("#d88868", .35), sun=-1)
        # the village: roofs round a spire
        r = random.Random(4)
        for x, h, w in ((70, 9, 12), (84, 12, 13), (98, 8, 11), (118, 10, 13), (132, 8, 11), (56, 8, 11)):
            y = 90
            p.rect(x, y - h, x + w, y, "#8c6470", 0, .15); p.rect(x, y - h, x + w // 2, y, "#6c4c60", 0, .15)
            p.poly([(x - 2, y - h), (x + 2, y - h - 6), (x + w - 2, y - h - 6), (x + w + 2, y - h)], "#6a3444", 0, .15); p.line([(x + 2, y - h - 6), (x + w - 2, y - h - 6)], "#f0a070", 0, .15)
            p.rect(x + 3, y - h + 3, x + 4, y - h + 5, "#ffd880", .85); p.rect(x + w - 4, y - h + 3, x + w - 3, y - h + 5, "#ffd880", .85)
        p.rect(108, 64, 115, 90, "#7a5468", 0, .15); p.rect(113, 64, 115, 90, "#b87c74", 0, .15); p.poly([(106, 64), (111.5, 42), (117, 64)], "#5c3448", 0, .15); p.line([(112, 43), (117, 64)], "#f0a070", 0, .15); p.rect(110, 70, 112, 75, "#ffd880", .8)
        for i, (x, h) in enumerate(((44, 18), (30, 24), (14, 20), (150, 14), (226, 16), (240, 21), (330, 20), (346, 26), (420, 24))):
            p.tree(broad("round", h + 4, "4c3c48 6c5448 8c6c48 c09450 f0c068", "3c2838 5c3c40", i, .09, dab=(1.4, 2.2)), x, 92 + i % 3, .16)
        # fields, strip by strip
        ground(p, ridge(9, 93, (6, 3), (40, 1)), "#4c5434", "#94904c", 9, "#e0c068", lit=.4, tex=(60, 4), sun=-1)
        X, Y = V.X, V.Y
        for i, (x0, x1, y0, cols) in enumerate(((2, 120, 97, "6c5c30 988440 c8a850"), (228, 330, 96, "4c6034 6c8440 98a854"), (340, 432, 98, "7c5838 a47844 d0a058"))):
            m = (X > x0 + (Y - y0) * -.9) & (X < x1 + (Y - y0) * .5) & (Y > y0) & (Y < y0 + 9)
            p.paste(m, shaded(ramp(cols), 1.0 + 1.0 * dsin((X - 216) / np.maximum(1, Y - 60) * 22) + .4 * h2(X, Y, i)), 0, .5)
        self.barn2(p, 28, 118)
        self.cottage(p, 344, 117)
        self.tower(p)
        # the near ground, the road
        ground(p, ridge(11, self.B, (9, 1.6), (50, .8)), "#3c4c2c", "#8ca048", 11, "#d8c868", tex=(70, 5), sun=-1)
        self.road(p, ((116, 58, 12), (124, 66, 11), (134, 110, 12), (142, 170, 12)), ramp("5c4034 84604a b08860 d4b080 f0d4a0"), 15, 117, 141)
        path = self.road(p, ((92, 150, 1), (104, 166, 3), (118, 206, 9), (132, 214, 17), (149, 190, 30)), ramp("5c4034 84604a b08860 d4b080 f0d4a0"), 13, 96, H)
        self.wheat = []
        for row in range(6):
            k = row / 5
            y = 113 + 17 * k
            for x0, x1 in ((-2, 26), (92, 160 - 6 * k), (300, 338)) if row > 2 else ((-2, 26), (92, 174)):
                for x in range(int(x0), int(x1), 3 if row < 3 else 4):
                    self.wheat.append((x + r.uniform(-1, 1), y + r.uniform(-1, 1), (7 + 8 * k) * r.uniform(.85, 1.15), r.uniform(-.5, .5), k, r.random()))
        for x in (374, 392):  # stooks
            for i in range(-6, 7):
                p.line([(x + i * .4, 121 - 12), (x + i, 128)], ("#a87838", "#d8a850", "#f0cc78", "#8c6030")[i % 4])
                p.line([(x + i * .4, 110), (x + i * .8, 104 + abs(i) * .5)], "#f8dc90" if i < 2 else "#c89848")
            p.line([(x - 4, 115), (x + 4, 115)], "#8c4c30")
        self.cart(p, 246, 134)
        self.tufts(p, 260, self.B + 1, 149, 8, lambda x, y: on(path, x, y), (2, 5), ["#4c6430", "#748c3c", "#a4a848", "#d8c464", "#3c5030"])
        for i in range(60):
            x, y = r.randint(4, 428), r.randint(132, 147)
            if not on(path, x, y):
                p.dot(x, y, ("#f05c50", "#fff0c8", "#f0b0e0", "#ffd860")[i % 4]); p.dot(x, y + 1, "#4c6430")
        # a signpost where the road forks
        beam(p, 172, 112, 172, 136, 3); p.poly([(174, 114), (190, 114), (194, 117), (190, 120), (174, 120)], WOOD[3]); p.line([(174, 114), (190, 114)], WOOD[4]); p.line([(178, 117), (187, 117)], WOOD[1])

    def near(self, rgb, t):
        if self.up:  # great clouds, lit from below
            rgb = self.puffs(rgb, t, ((206, -18, 92, 38, 5), (286, 6, 70, 26, 8), (268, -64, 74, 24, 11), (180, 22, 46, 13, 3)), ramp("5c3c78 8c4c84 c8687c f49c70 ffd094"), True)
        x, y, r = self.moon
        q = np.sqrt((V.X - x) ** 2 + (V.Y - y) ** 2)
        k = np.clip(r + .8 - q, 0, 1)[..., None] * (.82 - .30 * np.clip((V.Y - y) / r, 0, 1))[..., None]
        return rgb * (1 - k) + arr("#fff6cc") * k

    def barn2(self, p, x, g):
        X, Y = V.X, V.Y
        w, m = 56, x + 28
        half = np.interp(Y, (58, 72, 88), (0, 23, 30))
        front = (np.abs(X - m) <= half) & (Y >= 58)
        self.boards(p, x - 3, 58, x + w + 3, g, ramp("4c1c24 7c2c2c b03c34 d85c44 f48860"), 5, 3, clip=front | (Y > 88) & (X >= x) & (X <= x + w))
        for s in (-1, 1):
            a = [(m, 57), (m + s * 23, 71), (m + s * 31, 89)]
            for (ax, ay), (bx, by) in zip(a, a[1:]):
                n = int(max(abs(bx - ax), abs(by - ay))) * 2
                for i in range(n + 1):
                    q, y = ax + (bx - ax) * i / n, ay + (by - ay) * i / n
                    for j, col in enumerate(("#6c4c5c", "#4c3448", "#f4dcc0", "#c8a898")):
                        p.dot(q, y - 2 + j, col)
        p.rect(m - 7, 70, m + 7, 83, "#f4dcc0"); p.rect(m - 5, 72, m + 5, 82, "#7c3c1c", .3); p.rect(m - 5, 78, m + 5, 82, "#e8a848", .3)
        for s in (0, 1):
            a = m - 15 + s * 16
            p.rect(a, 95, a + 14, g, "#f4dcc0"); self.boards(p, a + 1, 96, a + 13, g - 1, ramp("3c1820 641c24 942c2c b84038 d86048"), 4, 7 + s)
            for q in range(21):
                p.dot(a + 1 + (q * 12 / 20 if s else 12 - q * 12 / 20), 96 + q, "#f4dcc0")
        self.light(m, 78, 26, 22, LAMP, .5, .05, .4)

    def cottage(self, p, x, g):
        self.stack(p, x + 44, 64, 84, 7, STONE, 1)
        from .living_construction_house import plaster
        plaster(p, x, 92, x + 58, g - 5, 5, .94, 6); masonry(p, x - 1, g - 5, x + 59, g, 6, row=4, wide=(5, 9), moss=.2)
        for q in (x, x + 20, x + 38, x + 58):
            beam(p, q, 90, q, g - 5, 2)
        beam(p, x, 104, x + 58, 104, 2)
        self.sash(p, x + 6, 95, 8, 8, True, 0, WOOD, (2, 2)); self.sash(p, x + 44, 95, 8, 8, True, 0, WOOD, (2, 2))
        self.door(p, x + 29, g, 5, 19, "#4c6c5c", False, WOOD, 2)
        X, Y = V.X, V.Y
        top, ev = 74, 93
        sl = (Y - top) / (ev - top)
        m = (X > x + 9 - 13 * sl) & (X < x + 49 + 13 * sl) & (Y >= top) & (Y <= ev + 1.6 * h2(np.floor(X / 2), 3, 5))
        st = np.floor(X + (Y - top) * .3 * (X - x - 29) / 30)
        v = 2.4 + 1.5 * (h2(st, np.floor((Y + 6 * h2(st, 1, 2)) / 6), 3) - .5) - 1.0 * (((Y - top) % 8) > 6) - 1.2 * (sl > .9)
        p.paste(m, shaded(ramp("4c3430 7c5438 b08048 dcac64 fcd890"), v), 0, 1)
        self.creeper(p, x + 58, g, 6, 20, 6, x + 48, x + 64)

    def tower(self, p):
        """The windmill: a stone tower, a boarded cap, a gallery."""
        x, y = 268, 122
        st = ramp("5c4454 846870 b09484 dcc09c fce8bc")
        self.rounded(p, x - 12, x + 12, 54, y, st, 17, 7, 5, 1.05, 7)
        for j in range(16):
            hw = 14 * math.sqrt(max(0, 1 - ((15 - j) / 16.0) ** 2))
            for i in range(-int(hw), int(hw) + 1):
                p.dot(x + i, 39 + j, pick(TILE, 2.9 - 1.6 * (i + hw) / max(1, 2 * hw) - (j % 4 == 3) * 1.1 - ((i + j // 4 * 3) % 5 == 0) * .7 + (j % 4 == 0) * .5))
        p.rect(x - 14, 54, x + 14, 55, WOOD[1]); p.line([(x, 34), (x, 39)], IRON[3]); p.dot(x, 33, GOLD[4])
        self.sash(p, x - 3, 62, 6, 9, True, 3, st, (2, 2), cur=False)
        self.sash(p, x - 4, 82, 7, 10, True, 3, st, (2, 2), cur=False)
        p.rect(x - 21, 97, x + 21, 98, WOOD[3]); p.line([(x - 21, 97), (x + 21, 97)], WOOD[4]); p.line([(x - 21, 99), (x + 21, 99)], WOOD[0])
        for a in range(x - 21, x + 22, 6):
            p.line([(a, 91), (a, 96)], WOOD[3])
        p.line([(x - 21, 91), (x + 21, 91)], WOOD[4])
        for s in (-1, 1):
            p.line([(x + s * 20, 99), (x + s * 15, 106)], WOOD[2])
        self.door(p, x, y, 6, 18, "#6c4428", True, st, 3)
        self.sack(p, x + 22, y + 3, .6); self.sack(p, x + 30, y + 4, .5)
        self.hub = (x - 1, 50)

    def cart(self, p, x, g):
        im, d = blank(50, 26)  # heaped with hay
        leaves(d, [(25, 15, 19, 9), (16, 17, 12, 7), (34, 17, 12, 7)], ramp("8c6030 b88440 dcac58 f8d880 fff0b0"), random.Random(5), (1.6, 2.6))
        p.stamp(im, x - 25, g - 32)
        self.boards(p, x - 19, g - 15, x + 19, g - 7, WOOD, 4, 5, flat=True)
        for a in (-19, -6, 7, 19):
            p.line([(x + a, g - 19), (x + a, g - 7)], WOOD[4])
        p.line([(x + 19, g - 8), (x + 38, g - 3)], WOOD[3], w=2)
        for a in (-10,):
            self.wheel_(p, x + a, g - 7, 7)

    def wheel_(self, p, x, y, r):
        for a in range(72):
            q = TAU * a / 72
            for z in (0, 1):
                p.dot(x + (r - z) * math.sin(q), y - (r - z) * math.cos(q), WOOD[4 if q > TAU * .55 and z == 0 else 1])
        for a in range(8):
            q = TAU * a / 8
            p.line([(x, y), (x + (r - 1) * math.sin(q), y - (r - 1) * math.cos(q))], WOOD[3])
        p.ell(x - 1, y - 1, x + 1, y + 1, "#d8a058")

    def move(self, p, t):
        x, y = self.hub  # the sails: a quarter turn a loop
        for i in range(4):
            a = TAU * (t / 4 + i / 4 + .07)
            sx, sy = math.sin(a), -math.cos(a)
            for z in range(4, 38):
                p.dot(x + sx * z, y + sy * z, WOOD[2]); p.dot(x + sx * z - sy, y + sy * z + sx, WOOD[4])
                if z > 9:
                    for w in range(2, 8):
                        lat = z % 5 == 0 or w == 7
                        p.dot(x + sx * z - sy * w, y + sy * z + sx * w, "#a87c54" if lat else "#fff0cc" if sx < .2 else "#e4c49c")
        p.ell(x - 2, y - 2, x + 2, y + 2, WOOD[1]); p.dot(x, y, GOLD[3])
        for i, (a, b, ph, d) in enumerate(((196, 112, .0, 1), (214, 109, .3, -1), (306, 111, .6, 1), (322, 114, .1, -1))):
            self.sheep(p, a, b, t, ph, d, True, ("#a87c74", "#ecc8a8", "#fff0d0"))
        for a, b, h, ph, k, z in self.wheat:
            s = (1.0 + 1.6 * k) * (.65 * sin(t - a * .006 + ph * .2) + .35 * sin(t * 2 - a * .011 + ph * .3)) + ph
            gust = sin(t - a * .006) > .5
            p.line([(a, b), (a + s * .5, b - h * .55), (a + s, b - h)], "#a87434" if z < .5 else "#c8943c")
            p.line([(a + s, b - h), (a + s * 1.3 + 1, b - h - 3 - k)], "#fff0a8" if gust else "#f0c45c"); p.dot(a + s + 1, b - h, "#d8a040")
        for i, (a, b) in enumerate(((300, 138), (318, 142), (284, 143))):
            down = sin(t * 3 + i * .37) > .35
            col = ("#fff0dc", "#d8784c", "#fff0dc")[i]
            p.ell(a - 4, b - 7, a + 3, b - 2, col); p.poly([(a - 4, b - 5), (a - 7, b - 9), (a - 3, b - 7)], sh(col, .75)); p.line([(a - 4, b - 3), (a + 2, b - 2)], sh(col, .7)); p.line([(a - 1, b - 2), (a - 1, b)], "#f0b040"); p.line([(a + 1, b - 2), (a + 1, b)], "#f0b040")
            hx, hy = (a + 6, b - 2) if down else (a + 4, b - 10)
            p.line([(a + 2, b - 5), (hx, hy)], col, w=2); p.rect(hx, hy - 1, hx + 1, hy, col); p.dot(hx + 2, hy, "#ffb840"); p.dot(hx, hy - 2, "#f04838"); p.dot(hx + 1, hy - 1, "#241820")

    def spark(self, d, t):
        for i in range(24):  # chaff in the light
            x, y = (i * 61 + 9 * sin(t + i * .21)) % 420 + 6, 78 + (i * 17) % 50 + 3 * sin(t * 2 + i * .4)
            if sin(t + i * .37) > -.1:
                d.point((x, y), fill=(255, 236, 168))
        for i in range(5):  # rooks going home
            q = (t + i * .03) % 1
            self.bird(d, 60 + 300 * q + (i % 3) * 8, (-44 if self.up else 22) + (i % 2) * 6 + 4 * sin(q * 2 + i * .2), 1 if sin(t * 7 + i * .3) > 0 else -1, (84, 44, 84), 2 + i % 2)


class ForestRoad(Area):
    """The trade road under tall pines: green-gold shafts sliding through the mist, the signpost and its lantern. A cart lies
    ambushed in the ruts; somebody is still watching from behind the trunk."""
    body, moon = None, (330, 10, 8)
    skyc, far = ("#7cb090", "#a8cc94", "#dce8a0", "#fcf6bc"), 96
    cloud, stars_n, ray, low = ("#000000", "#000000", 1, 0), 0, 0, ("#d8ecac", .20)
    fall, fallk = (1.0, .98, .62), .42
    amb, rim, rimk = (.62, .76, .72), "#e4f4a0", .45
    tall = {"cx": 207, "pine": 262}         # the lookout's pine stands nearer the road there
    pine, deer = 370, (232, 104)

    def paint(self, p):
        r = random.Random(3)
        if self.up:
            self.deep(p)
        # the wood, going back into the light
        for k, (n, h0, h1, y, leaf, bk, hz) in enumerate(((22, 52, 74, 92, "8cb894 a0c89c b4d4a4 c8e0ac", "88b090 98bc98", .45), (17, 62, 88, 100, "4c8470 609878 7cac80 a0c488", "4c7468 5c8470", .28), (12, 74, 104, 108, "2c5c50 3c7258 548860 80a868", "34504c 446458", .10))):
            for i in range(n):
                x = i * W / n + r.uniform(-8, 8)
                if k == 2 and 176 < x < 262 or k == 1 and 196 < x < 240:
                    continue
                p.tree(hazed(fir(r.randint(h0, h1), leaf, bk, i + k * 40, .20)[0], "#cce4a4", hz) and (hazed(fir(r.randint(h0, h1), leaf, bk, i % 6 + k * 40, .20)[0], "#cce4a4", hz), fir(r.randint(h0, h1), leaf, bk, i % 6 + k * 40, .20)[1]), x, y + r.randint(-2, 3), .10 + .15 * k)
            ground(p, ridge(21 + k, y - 1 + k, (9, 3), (40, 1.5)), ("#84ac7c", "#4c7c58", "#2c5440")[k], ("#a8c888", "#7ca464", "#588450")[k], 21 + k, lit=(.1, .3, .6)[k], haze=(("#c8e4a0", .5), ("#a8cc88", .3), None)[k], sun=1)
        ground(p, ridge(27, 114, (10, 2), (50, 1)), "#1c3c2c", "#5c8c3c", 27, "#a8cc58", tex=(70, 5), sun=1)
        path = self.road(p, ((104, 218, 4), (110, 214, 9), (120, 200, 20), (134, 196, 40), (149, 214, 66)), ramp("4c3c30 70583e 98784e c09c68 dcc088"), 29, 103, H, 8)
        if self.up:
            self.great(p, 183, 9, 7, 112); self.great(p, 138, 15, 5, 118); self.great(p, self.pine, 26, 4, 126)
            self.boughs(p)
        else:
            self.great(p, 58, 22, 3); self.great(p, self.pine, 26, 4)
            self.great(p, 122, 12, 5, 116); self.great(p, 306, 12, 6, 116)
            self.wreck(p, 286, 137)
        self.lookout(p)
        # the signpost
        x, g = 160, 128
        beam(p, x, 74, x, g, 4); p.rect(x - 4, g - 1, x + 5, g + 1, "#2c4c30"); p.line([(x - 2, 73), (x + 1, 73)], WOOD[4])
        for y, d, col in ((82, 1, WOOD), (92, -1, WOOD)):
            a, b = x + 2 * d, x + 30 * d
            p.poly([(a, y), (b, y), (b + 5 * d, y + 4), (b, y + 8), (a, y + 8)], col[3]); p.line([(a, y), (b, y), (b + 5 * d, y + 4)], col[4]); p.line([(a, y + 8), (b, y + 8)], col[0]); p.line([(a + d * 5, y + 4), (b - d * 4, y + 4)], col[1]); p.line([(a + d * 5, y + 2), (a + d * 14, y + 2)], col[1])
            p.dot(a + d * 2, y + 2, IRON[3]); p.dot(a + d * 2, y + 6, IRON[3])
        p.line([(x, 75), (x - 15, 75)], IRON[2], w=2); p.line([(x, 82), (x - 9, 76)], IRON[2])
        for i, (x, y, s) in enumerate(((24, 126, 5), (30, 128, 3), (92, 124, 4), (98, 126, 3), (404, 128, 5), (411, 130, 3), (338, 127, 4))):  # toadstools
            p.rect(x - 1, y - s, x, y, "#ece0c0"); p.ell(x - s, y - s * 2, x + s - 1, y - s + 1, "#8c2c2c"); p.ell(x - s + 1, y - s * 2, x + s - 2, y - s, "#d84838"); p.dot(x - 2, y - s * 2 + 1, "#fff0e0"); p.dot(x + 1, y - s * 2 + 2, "#fff0e0")
        self.tufts(p, 420, 114, 149, 8, lambda x, y: on(path, x, y) or 236 < x < 350 and y < 144, (2, 6), ["#2c5434", "#48783c", "#74a444", "#a8cc58", "#1c4030"])
        for x, y, s in ((16, 142, 12), (92, 140, 10), (132, 132, 8), (344, 142, 11), (412, 143, 13), (38, 134, 8), (396, 132, 8), (268, 122, 6)):
            fern(p, x, y, s, "#3c7438", "#8cc058")
        for i in range(30):
            x, y = r.randint(4, 428), r.randint(120, 146)
            if not on(path, x, y):
                p.dot(x, y, ("#fff4d8", "#c8a8f0", "#ffe070")[i % 3])

    def great(self, p, x, w, seed, foot=124):
        """A great pine's trunk, running off the top."""
        from .living_trees_kit import bole
        off = V.top
        foot -= off
        im, d = blank(w * 4 + 40, foot + 8)
        bk = ramp("241c20 3c2c28 5c4232 806044 a88860 c8ac78")
        r = random.Random(seed)
        cx = w * 2 + 20
        limb(d, cx, foot - 10, cx + r.uniform(-3, 3), -4, w, w * .82, list(reversed(bk)) if self.sun > 0 else bk, r)
        bole(d, cx, foot, w, 16 if w > 15 else 9, ((-w * 1.2, 3, w * .28), (w * 1.3, 4, w * .28), (-w * .5, 6, w * .30), (w * .55, 6, w * .3)), list(reversed(bk)) if self.sun > 0 else bk, r)
        a = np.asarray(im).astype(np.float64).copy()
        yy, xx = np.mgrid[0:im.height, 0:im.width]
        moss = (a[..., 3] > 0) & (h2(xx // 2, yy // 3, seed) < np.clip((yy - foot + 52) / 90, 0, .5)) & (xx < cx)
        a[moss, :3] = np.array(ramp("2c4c2c 4c7434 7ca444"))[(h2(xx, yy, seed)[moss] * 2.99).astype(int)]
        from PIL import Image
        p.stamp(Image.fromarray(a.astype(np.uint8), "RGBA"), x - cx, off)
        for y, s in ((28, -1), (46, 1), (12, 1), (-20, -1), (-58, 1))[:5 if self.up else 3]:  # dead stubs
            if w > 14:
                p.line([(x + s * w * .4, y), (x + s * (w * .4 + 9), y - 4)], bk[1], w=2); p.line([(x + s * w * .4, y - 1), (x + s * (w * .4 + 9), y - 5)], bk[4])

    def deep(self, p):
        """The upright view: the wood going on up, row behind row, into the light."""
        r = random.Random(31)
        for n, h0, h1, y, leaf, bk, hz, lit in ((15, 104, 150, 94, "8cb894 a0c89c b4d4a4 c8e0ac", "88b090 98bc98", .52, .08), (11, 120, 176, 100, "4c8470 609878 7cac80 a0c488", "4c7468 5c8470", .36, .16)):
            for i in range(n):
                x = 118 + i * 190 / n + r.uniform(-5, 5)
                if abs(x - 219) < (12 if n < 15 else 5):
                    continue
                im, half = fir(r.randint(h0, h1), leaf, bk, i + n * 9, .17)
                p.tree((hazed(im, "#cce4a4", hz), half), x, y, lit)

    def boughs(self, p):
        """Pine boughs hanging into the upright view from both sides, over the road."""
        r = random.Random(12)
        cols = ramp("16342c 24503c 3c7444 6ca04c acd060")
        for x0, y0, x1, y1 in ((140, -84, 214, -66), (140, -52, 196, -28), (140, -20, 186, 6), (262, -92, 196, -80), (262, -62, 206, -36), (262, -30, 214, -6), (262, 2, 222, 22), (140, 14, 174, 32), (262, -78, 300, -60), (262, -14, 296, 6)):
            n = int(abs(x1 - x0))
            d = 1 if x1 > x0 else -1
            for i in range(n):
                q = i / n
                x, y = x0 + d * i, y0 + (y1 - y0) * q ** 1.5
                p.line([(x, y), (x, y + 2 * (1 - q) + .6)], BARK[2]); p.dot(x, y, BARK[4])
                for _ in range(3 if q > .12 else 0):
                    l = r.uniform(.45, 1) * (15 - 9 * abs(q - .4)) * (1.05 - q * .55)
                    k = r.uniform(-.15, .75)
                    p.line([(x, y), (x + d * l * .55 + r.uniform(-1, 1), y + l * k)], cols[min(4, max(0, int(3.3 - 3.0 * max(0, k) + r.uniform(-.8, .9))))])

    def lookout(self, p):
        """A bandit's platform in the great pine, its rope ladder, a red rag."""
        x, y = self.pine, 48
        p.rect(x - 34, y, x + 22, y + 3, WOOD[2]); p.line([(x - 34, y), (x + 22, y)], WOOD[4]); p.line([(x - 34, y + 4), (x + 22, y + 4)], WOOD[0])
        for a in range(x - 34, x + 22, 7):
            p.line([(a, y + 1), (a, y + 3)], WOOD[1])
        for s, a in ((-1, x - 30), (1, x + 19)):
            p.line([(a, y + 4), (x + s * 11, y + 20)], WOOD[2], w=2)
            p.line([(a, y - 10), (a, y)], WOOD[3])
        p.line([(x - 30, y - 8), (x - 14, y - 7)], "#c8a878")
        for z in range(62):  # the ladder
            p.dot(x - 28 + 1.4 * math.sin(z * .12), y + 4 + z, "#c8a878"); p.dot(x - 21 + 1.4 * math.sin(z * .12), y + 4 + z, "#a08458")
            if z % 6 == 2:
                p.line([(x - 28 + 1.4 * math.sin(z * .12), y + 4 + z), (x - 21 + 1.4 * math.sin(z * .12), y + 4 + z)], WOOD[4])

    def wreck(self, p, x, g):
        """The wagon, down on a broken axle: its cover torn, arrows in it, a wheel off, its load over the road."""
        p.ell(x - 36, g - 5, x + 40, g + 4, "#1c2c20")
        cv = ramp("6c5c4c a08c70 d0bc98 f4e4c0 fffce4")
        tilt = lambda a: (a + 30) * .13
        for a in range(-30, 31):  # the cover on its hoops
            q = tilt(a)
            hh = 25 * math.sqrt(max(0, 1 - abs(a / 31) ** 3.4))
            for j in range(int(hh) + 1):
                k = j / 25
                v = 1.2 + 2.6 * k + .5 * math.sin(a * .9) - (1.3 if (a + 30) % 12 == 0 else 0) + (.7 if (a + 30) % 12 == 1 else 0) - .9 * (a < -24)
                y = g - 18 + q - j
                torn = abs(a - 9 + (j - 10) * .4) < 7 - abs(j - 12) * .55 + 1.5 * math.sin(j * 1.7)
                p.dot(x + a, y, "#2c2020" if torn else pick(cv, v))
        self.boards(p, x - 32, g - 26, x + 32, g - 4, ramp("4a3020 6c4428 9c683c c89058 ecb878"), 4, 5, flat=True, clip=(V.Y > g - 19 + (V.X - x + 30) * .13) & (V.Y < g - 8 + (V.X - x + 30) * .13))
        for a in (-32, -11, 10, 31):
            q = tilt(a)
            p.rect(x + a, g - 21 + q, x + a + 1, g - 8 + q, WOOD[4]); p.line([(x + a + 2, g - 21 + q), (x + a + 2, g - 8 + q)], WOOD[0])
        for a in range(-32, 33):
            p.dot(x + a, g - 20 + tilt(a), "#f4c888"); p.dot(x + a, g - 7 + tilt(a), WOOD[0])
        p.line([(x - 32, g - 12), (x - 52, g - 4)], WOOD[4], w=2); p.line([(x - 32, g - 10), (x - 52, g - 2)], WOOD[1])
        Outskirts.wheel_(self, p, x - 20, g - 6, 10)
        a, b = x + 18, g + 4  # the wheel that came off, flat in the grass
        for z in range(90):
            q = TAU * z / 90
            p.dot(a + 11 * math.cos(q), b + 3.6 * math.sin(q), WOOD[4]); p.dot(a + 11 * math.cos(q), b + 1 + 3.6 * math.sin(q), WOOD[1])
        for z in range(6):
            q = TAU * z / 6 + .3
            p.line([(a, b), (a + 10 * math.cos(q), b + 3.3 * math.sin(q))], WOOD[4])
        for a, b, e, f in ((-18, -30, -28, -39), (2, -34, -4, -45), (22, -22, 33, -31), (-6, -12, -14, -20)):
            p.line([(x + a, g + b), (x + e, g + f)], "#f8e8c4"); p.poly([(x + e, g + f), (x + e + 3, g + f - 2), (x + e + 1, g + f - 4), (x + e - 2, g + f - 2)], "#e84c3c")
        self.crate(p, x + 38, g + 1, 13, 1); self.crate(p, x + 53, g + 3, 9, 0)
        for i, (a, b) in enumerate(((-34, 6), (-28, 8), (-40, 9), (-22, 7), (-46, 6), (34, 7), (30, 9))):
            p.ell(x + a, g + b - 2, x + a + 2, g + b, ("#d84838", "#f08040")[i % 2]); p.dot(x + a, g + b - 2, "#ffd0a0")

    def move(self, p, t):
        s = 2.2 * sin(t)  # the lantern
        x = 146
        p.line([(x, 76), (x + s, 80)], IRON[1])
        self.head(p, x + s, 83)
        self.lantern = (x + s, 88)
        # the bandit: his hood comes round the trunk, looks, goes back
        q = smooth(.10, .24, np.array(t)) * (1 - smooth(.70, .84, np.array(t)))
        a = self.pine - 20 - 8 * float(q) + 10
        dots(p, a - 7, 92, ["...gggg.", "..gGGGgg", ".gGkkkgg", ".gkekekg", ".gGfffgg", "..gmmmgg", ".ggmmggg", "gGGGggg.", "gGGGGgg.", "gGGggg..", "gGGGgg..", "gGGGgg..", "gGGGgg..", "gGGgg...", "gGGgg...", "gGGGgg..", "kk..kk.."], {"g": "#2c4038", "G": "#48644c", "k": "#181c1c", "e": ("#fff0b0", .8), "f": "#b88c6c", "m": "#8c3430"})
        self.again(p, self.pine, 26)
        # a second one, up on the platform, swinging his legs
        b = 1 if sin(t * 2) > 0 else 0
        b0 = self.pine - 28
        dots(p, b0, 35, ["..ggg...", ".gGGgg..", ".gkkkg..", ".gfefg..", "..mmm...", ".gGGGg..", "gGGGGgg.", "gGGGggg.", "bbbbbbb.", ".kk.kk..", ".kk.kk.."], {"g": "#3c3830", "G": "#5c5444", "k": "#241c1c", "f": "#c89c78", "e": "#241c1c", "m": "#a83c34", "b": "#7c5030"}); p.rect(b0 + 1, 46, b0 + 2, 49 + b, "#241c1c"); p.rect(b0 + 4, 46, b0 + 5, 50 - b, "#241c1c")
        # the deer at the far edge: up goes the head
        up = 5 if .30 < t < .72 else 0
        x, y = self.deer
        for z in (-6, -4, 4, 6):
            p.line([(x + z, y - 7), (x + z, y)], "#8c7450", 0, .4)
        p.ell(x - 8, y - 12, x + 8, y - 5, "#a88c5c", 0, .4); p.ell(x - 7, y - 12, x + 7, y - 8, "#c8ac74", 0, .4); p.dot(x + 9, y - 10, "#fff8e0", 0, .4)
        p.line([(x - 6, y - 9), (x - 11, y - 11 - up + (0 if up else 5))], "#b89c68", 0, .4, 3); p.rect(x - 15, y - 13 - up + (0 if up else 8), x - 11, y - 11 - up + (0 if up else 8), "#c8ac74", 0, .4)
        if up:
            p.line([(x - 11, y - 18), (x - 13, y - 24), (x - 17, y - 26)], "#e4d0a0", 0, .4); p.line([(x - 11, y - 18), (x - 9, y - 24), (x - 7, y - 27)], "#e4d0a0", 0, .4)

    def again(self, p, x, w):
        """The great trunk once more, over the one who hides behind it."""
        a = np.asarray(self.p.img); m = (np.abs(V.X - x) <= w * .5 + 1) & (V.Y > 80) & (V.Y < 125)
        p.paste(m, a.astype(np.float64), 0, 1)

    def glow(self, t):
        x, y = self.lantern
        return [(x, y + 2, 74, 58, LAMP, .9, .14), (x, y, 24, 24, LAMP, .5, .22)]

    def breath(self, rgb, L, t):
        rgb = mist(rgb, L, t, 58, "#dcf0b0", 101, 14, .52, 30)
        return shafts(rgb, "#fff4a0", .34, t, ((90, 9), (150, 6), (206, 13), (262, 7), (318, 11), (386, 8), (440, 12)), -.62, 128)

    def spark(self, d, t):
        for i in range(40 if self.up else 16):  # needles and leaves coming down
            q = (t + i * .618) % 1
            x, y = i * 27 % 432 + 10 + 9 * sin(q * 2 + i * .2) - 12 * q, V.top + 4 + q * (126 - V.top)
            d.line([x, y, x + (1 if sin(q * 6 + i) > 0 else 0), y + 1], fill=((236, 200, 84), (188, 208, 92), (240, 152, 72))[i % 3])
        for i in range(40):  # motes in the light
            if sin(t * 2 + i * .23) > .1:
                d.point(((i * 41 + 7 * sin(t + i * .4)) % W, 30 + (i * 23) % 84 + 4 * sin(t + i * .13)), fill=(255, 252, 200))
                if self.up:
                    d.point((144 + (i * 41) % 136 + 7 * sin(t + i * .4), 24 - (i * 23) % 100 + 4 * sin(t + i * .13)), fill=(255, 252, 200))


class OldBarrow(Area):
    """The burial mound under a green moon: grave light breathing in its doorway, runes waking stone by stone, bats across the
    moon. One of the dead has come to the door; another is only halfway out."""
    body, moon = "moon", (322, 32, 14)
    skyc, far = ("#081a24", "#123440", "#20564e", "#4c8868", "#90b880"), 104
    cloud, facec, halo, beam_ = ("#143440", "#78b498", .50, .70), "#f0fad0", ("#80d8a0", "#d8f4b0"), "#9ce0b0"
    stars_n, ray, low, fall, fallk = 90, .16, ("#a0dcc0", .22), (.72, 1.0, .78), .46
    amb, rim, rimk = (.62, .82, .82), "#c4f0c0", .5
    GRAVE = (.36, 1.0, .60)
    STONES = ((266, 42, 11, -.05), (300, 34, 12, .07), (346, 54, 14, -.03), (386, 40, 12, .06), (22, 38, 11, .05), (414, 26, 10, -.08))
    tall = {"cx": 134, "moon": (164, -38, 19), "side": 1, "fallk": .54, "STONES": ((78, 50, 13, .05), (190, 56, 13, -.04), (70, 26, 10, -.06), (202, 34, 10, .08))}

    def paint(self, p):
        st = ramp("26383c 40585a 648080 90aca0 c4dcc0")
        self.st = st
        ground(p, ridge(3, 94, (7, 7), (28, 2)), "#1c4048", "#34605c", 3, lit=.06, haze=("#5c9880", .5), sun=1)
        for i, x in enumerate((226, 238, 252, 268, 282, 296)):  # a ring of stones on the far hill
            h = (9, 12, 10, 13, 9, 11)[i]
            x = 262 + (x - 226) * .8
            p.poly([(x, 97), (x + 1, 97 - h), (x + 3, 96 - h), (x + 4, 97)], "#34585c", 0, .06)
        p.poly([(270, 86), (288, 85), (288, 87), (270, 88)], "#34585c", 0, .06)
        for i, (x, h) in enumerate(((386, 30), (402, 36), (420, 32), (432, 40))):
            p.tree(fir(h, "143038 1c4444 2c5c50 4c8064", "142830 1c3838", i), x, 98, .08)
        ground(p, ridge(5, 103, (8, 3), (40, 1)), "#183830", "#346048", 5, "#5c9470", lit=.25, haze=("#3c7460", .25), sun=1)
        # the mound
        q = COL
        top = 126 - 84 * np.sqrt(np.clip(1 - ((q - 132) / 128.0) ** 2, 0, 1)) + (noise(7, q, 0, 60, 1) - .5) * 3
        top = np.where(np.abs(q - 132) < 127, top, 999.0)
        ground(p, top, "#16302a", "#588450", 7, "#a4cc80", tex=(70, 6), sun=1, slope=1.5)
        if self.up:  # the dead oak on its crown, that only the upright view is high enough to see
            HollowMarsh.gnarl(self, p, 112, 50)
        r = random.Random(6)
        for _ in range(1500):  # turf, blade by blade
            x = r.randint(8, 256)
            y = top[x] + 2 + r.random() ** 1.4 * (128 - top[x])
            up = (x - 132) / 128 * .5 + .5 - (y - 42) / 170 + r.uniform(-.25, .25)
            p.line([(x, y), (x + r.choice((-1, 0, 1)), y - r.randint(2, 4))], ramp("1c3c30 2c5438 447444 6c9c58 a0cc78")[max(0, min(4, int(up * 5)))])
        for x, y, w in ((60, 92, 12), (196, 84, 14), (172, 66, 9), (222, 108, 11), (98, 60, 8), (44, 112, 9)):
            self.rock(p, x, y, w, w * .55, st, x, .9, (6, 5), ramp("2c4c34 4c7440 84ac5c"))
        self.bare(p, 72, 66, 40, 4, 1); self.bare(p, 396, 118, 74, 5, -1)
        # its kerb: great slabs round the foot
        for i in range(17):
            a = math.pi * (i + .5) / 17
            x = 132 - 124 * math.cos(a)
            if 86 < x < 178:
                continue
            hh = 9 + 5 * h2(i, 2, 4)
            self.rock(p, x, 126 + 6 * math.sin(a) * .6, 13, hh, st, 40 + i, 1.0, (7, 5), ramp("2c4c34 4c7440 84ac5c"), square=4)
        # the doorway
        self.doorway_(p, 132, 130)
        for i, (x, h, w, lean) in enumerate(self.STONES):
            self.menhir(p, x, 128 + i % 3 * 2, h, w, lean, i)
        ground(p, ridge(9, 129, (10, 2), (50, 1)), "#142c24", "#48704c", 9, "#7ca870", tex=(70, 5), sun=1)
        self.road(p, ((128, 132, 20), (149, 150, 40)), ramp("243834 3c5650 5c7c70 88a894"), 17, 128, H, 10)
        for i in range(4):
            y = 128 + i * 3
            p.rect(110 - i * 3, y, 154 + i * 3, y + 2, st[2]); p.line([(110 - i * 3, y), (154 + i * 3, y)], st[4]); p.line([(110 - i * 3, y + 2), (154 + i * 3, y + 2)], st[0])
        # grave goods: a sword in the turf, a helm, skulls, candles
        p.line([(214, 114), (214, 134)], "#a0b8b4", w=2); p.line([(215, 114), (215, 134)], "#e4f4e4"); p.rect(209, 113, 220, 114, GOLD[2]); p.line([(209, 113), (220, 113)], GOLD[4]); p.rect(214, 107, 215, 112, "#6c4838"); p.ell(213, 104, 216, 107, GOLD[3])
        for x, y in ((188, 138), (236, 141), (60, 140), (312, 142)):
            self.skull(p, x, y)
        for a, b in ((196, 142), (244, 144), (70, 144)):
            p.line([(a, b), (a + 9, b - 2)], "#d8e0c4"); p.ell(a - 1, b - 1, a + 1, b + 1, "#ecf4d8"); p.ell(a + 8, b - 3, a + 10, b - 1, "#ecf4d8")
        self.candles = ((98, 134, 5), (103, 136, 3), (166, 135, 6), (171, 137, 4), (161, 137, 3))
        for x, y, h in self.candles:
            p.rect(x - 1, y - h, x + 1, y, "#d8d4b0", .2); p.line([(x - 1, y - h), (x - 1, y)], "#fff8d8", .3)
            self.light(x, y - h - 2, 20, 15, LAMP, .5, .06, x * .13)
        self.tufts(p, 380, 128, 149, 8, lambda x, y: abs(x - 132 - (y - 128) * .8) < 20 + (y - 128) * .9, (2, 6), ["#1c4030", "#34603c", "#588450", "#88b468", "#142e28"])

    def skull(self, p, x, y):
        dots(p, x, y - 6, [".bbbbb.", "bbbbbbb", "bkkbkkb", "bkkbkkb", "bbbkbbb", ".bbbbb.", ".b.b.b."], {"b": "#e0ecc8", "k": "#14241c"})

    def menhir(self, p, x, g, h, w, lean, i):
        X, Y = V.X, V.Y
        up = g - Y
        cx = x + up * lean
        hw = w / 2 * (1 - .28 * np.clip(up / h, 0, 1)) + .8 * (noise(50 + i, Y * 5, X * 0, 40, 9) - .5)
        m = (np.abs(X - cx) <= hw) & (up >= 0) & (up <= h - 3 * np.abs((X - cx) / w + .2 * (-1) ** i) * 2)
        self.stone(p, m, self.st, 60 + i, (19, 24), 1.9, 1.0, 1, 1.5 * self.sun * np.where(X > cx, -1, 1) * -np.abs(X - cx) / hw - .8 * (up < 4), .7)
        q = m & (h2(X // 2, Y // 2, i) < np.clip(.6 - up / 14, 0, 1))
        p.paste(q, shaded(ramp("2c4c34 4c7440 84ac5c"), 2 * h2(X, Y, i)), 0, 1)

    def doorway_(self, p, x, g):
        st = self.st
        X, Y = V.X, V.Y
        for i, (a, w, h) in enumerate(((-32, 13, 44), (20, 13, 44))):  # the jambs
            m = (X >= x + a) & (X < x + a + w) & (Y > g - h) & (Y <= g)
            self.stone(p, m, st, 80 + i, (14, 16), 2.1, 1.02, 1, .9 * ((X - x - a) / w - .5) * self.sun * 1.6, .7)
        m = (np.abs(X - x) < 39 - 3 * (h2(np.floor(X / 6), 1, 3))) & (Y > g - 57 + 2 * noise(4, X, Y * 0, 80, 1)) & (Y <= g - 43)
        self.stone(p, m, st, 84, (20, 12), 2.5, 1.05, 1, -.6 * (Y - g + 50) / 7, .7)
        p.line([(x - 37, g - 43), (x + 37, g - 43)], st[0])
        # spirals cut in the lintel, waves down the jambs
        self.carved = []
        for a in (-25, 0, 25):
            for z in range(44):
                q = z * .34
                rr = .6 + q * .36
                self.carved.append((x + a + rr * math.cos(q + a), g - 50 + rr * .86 * math.sin(q + a), abs(a) / 50))
        for a in (-26, 26):
            for z in range(34):
                self.carved.append((x + a + 2.6 * math.sin(z * .55), g - 38 + z, .5 + z / 90))
        for a, b, _ in self.carved:
            p.dot(a, b, st[0])
        p.rect(x - 19, g - 42, x + 19, g, "#04100e")
        u, v = np.abs(X - x) / 19, np.clip((g - Y) / 42, 0, 1)
        d = np.maximum(u, v)  # the passage: slab after slab, the light beyond
        ring = np.floor(d * 6)
        val = pw(np.clip(1.1 - d, 0, 1), 1.5) * (1 - .35 * ((d * 6 - ring) > .72)) * (.9 + .2 * h2(ring, np.floor(np.where(u > v, Y / 7, X / 6)), 4))
        m = (u <= 1) & (Y >= g - 42) & (Y <= g)
        p.paste(m, arr("#06140f") + (arr("#58e8a0") - arr("#06140f")) * val[..., None], .42, 1)

    def breathing(self, t, ph=0.0):
        return .66 + .34 * sin(t + ph)

    def move(self, p, t):
        x, g = 132, 130
        for z, (a, e, ph) in enumerate(self.carved):
            k = max(0.0, sin(t - ph)) ** 2
            if k > .06:
                p.dot(a, e, mixc("#3c7860", "#c8ffd8", k), .15 + .8 * k)
        # the one at the door
        s = 1.2 * sin(t)
        dots(p, x - 8 + s, g - 27, [".....BBBb.......", "....BBBBbb......", "....BkBkbb......", "....BkBkbb......", ".....BBbb.......", ".....BkBk.......", "......Bb........", "..BBBBBBBBbb....", ".B...BBb...b....", ".B..BBBBb..b....", ".B...BBb....b...", ".b..BBBBb...b.s.", ".b...BBb....b.s.", "..b...Bb...ggggg", "..b..BBBb....s..", "..B..BkkBb...s..", "..b..B..b....S..", ".....B..b....s..", ".....B..b....S..", ".....b..b....s..", ".....B..b....S..", ".....B..b....s..", ".....B..b....S..", ".....b..b....s..", ".....B..b....s..", "....BB..bb......"], {"B": "#e8f8d4", "b": "#94b8a0", "k": ("#48ffa8", .5) if sin(t * 2) > -.7 else "#0c2018", "s": "#a8c8c0", "S": "#7c9c98", "g": GOLD[2]})
        # the runes on the standing stones
        for i, (sx, h, w, lean) in enumerate(self.STONES):
            k = max(0.0, sin(t - i * .15)) ** 1.6
            gy = 128 + i % 3 * 2
            for j in range(3 if h > 30 else 2):
                rune = ("#.##..#.#", "#.#.#.#.#", ".#.###.#.", "##.#.##..", "#..##.#.#", ".##.#.##.")[(i + j * 2) % 6]
                cy = gy - h * .80 + j * 9
                cx = sx + (gy - cy) * lean
                for z, ch in enumerate(rune):
                    if ch == "#":
                        p.dot(cx - 1 + z % 3, cy + z // 3 * 2, mixc("#345850", "#b8ffd0", k), .9 * k); p.dot(cx - 1 + z % 3, cy + z // 3 * 2 + 1, mixc("#345850", "#64e8a0", k), .8 * k)
        self.rk = [max(0.0, sin(t - i * .15)) ** 1.6 for i in range(len(self.STONES))]
        # a hand coming up through the turf
        up = 3 * float(smooth(0, 1, np.array(.5 + .5 * sin(t - .2))))
        x, y = 338, 141
        p.ell(x - 9, y - 2, x + 10, y + 4, "#1c3428"); p.ell(x - 7, y - 2, x + 7, y + 1, "#4c5c44")
        p.line([(x, y), (x + 1, y - 7 - up)], "#dce8c4", w=2)
        for a, e in ((-4, -13), (-1, -16), (2, -16), (5, -13), (6, -9)):
            cl = .7 + .3 * sin(t * 2 + a * .05)
            p.line([(x + 1, y - 7 - up), (x + a * .6, y + e * .8 - up), (x + a * cl, y + e - up)], "#f0f8dc")
        for x, y, h in self.candles:
            flame(p, x, y - h, t, x * .17, .45)

    def glow(self, t):
        b = self.breathing(t)
        return [(132, 118, 96, 66, self.GRAVE, 1.15 * b, .08), (132, 116, 30, 34, self.GRAVE, .35 * b, .10), (136, 138, 80, 16, self.GRAVE, 1.3 * b, 0)] + \
               [(x, 128 - h * .6, 30, 34, self.GRAVE, .9 * k, .07 * k) for (x, h, w, l), k in zip(self.STONES, self.rk) if k > .05]

    def breath(self, rgb, L, t):
        rgb = mist(rgb, L, t, 63, "#8cd0b0", 124, 10, .40, 36, 7)
        k = np.clip(1 - np.abs(V.X - 134 - (V.Y - 130) * .5) / (12 + np.clip(V.Y - 126, 0, 40) * 1.4), 0, 1) * smooth(122, 130, V.Y) * np.clip((150 - V.Y) / 20, 0, 1)
        return rgb + arr("#58f0a0") * (k * .30 * self.breathing(t))[..., None]

    def spark(self, d, t):
        x, y, _ = self.moon
        self.bats(d, t, x, y - 4, 190, 4)
        if self.up:
            self.bats(d, t + .4, 130, 6, 150, 3)
        r = random.Random(3)
        for i in range(30):  # souls rising off the mound
            q = (t + r.random()) % 1
            x, y = r.uniform(20, 410) + 5 * sin(q + i * .1), 138 - q * r.uniform(24, 60)
            if .08 < q < .8:
                d.point((x, y), fill=(200, 255, 216) if q < .4 else (100, 210, 150)); d.point((x, y + 1), fill=(60, 150, 110))
