"""Thieving's hidden places in living light, under the rock (living_thieving.py): the smugglers' sea cave and the dragon's hoard.
On the kit of the Combat areas (living_areas_kit.py), for its stone."""

import math
import random

import numpy as np

from .living_areas_dungeons import TrollCave
from .living_areas_kit import (COL, GOLD, IRON, LAMP, TAU, V, W, WATER, WOOD, Area, arr, cells, dexp, dots, dsin, fbm, flow, ground, h2, mist,
                               mixc, noise, pick, pw, ramp, ridge, sh, shaded, sin, smooth)
from .living_thieving_kit import BOARD, BLUE, MOON, PLUM, RED, WARM

GEMS = ("#ff5468", "#58e08c", "#68b8ff", "#d890ff", "#f4ffff")


class Cave(Area):
    tooth, pillar = TrollCave.tooth, TrollCave.pillar
    cells_, fallk, stars_n = 6, 0, 0

    def coins(self, p, m, seed, light=0.0, k=1.0, catch=1.0, em=.10):
        """Mask m filled with coins: little lit lids lying every way, some on edge, a few gems between them."""
        tone, e, ox, oy = cells(V.X, V.Y, seed, 4.4, 2.7)
        big = fbm(seed + 1, V.X, V.Y, 26, 9, 2)
        v = 1.9 + 2.0 * (tone - .45) - 1.7 * oy - .5 * ox - 1.5 * (e < .13) + 1.3 * (big - .5) + .9 * (tone > .93) + light
        p.paste(m, shaded(HOARD, v) * k, em, catch)
        r = random.Random(seed)
        ys, xs = np.nonzero(m)
        for _ in range(len(xs) // 90):
            q = r.randrange(len(xs))
            x, y, col = int(xs[q]) + V.x0, int(ys[q]) + V.y0, r.choice(GEMS)
            p.rect(x, y, x + 1, y + 1, col, .35); p.dot(x, y, "#ffffff", .5); p.dot(x + 1, y + 1, sh(col, .6), .2)


HOARD = ramp("3c1c14 7c4418 bc7c20 ecb438 ffe07c fffbd8")


class SeaCave(Cave):
    """A cave only the tide knows: contraband stacked under hanging lanterns, a rowing boat drawn up on the sand, and out past the
    mouth the moon on the water and a black-sailed ship showing one light. Nobody is about."""
    moon, far, B = (246, 27, 11), 80, 106
    skyc = ("#0c1444", "#163478", "#2c70a4", "#6cb0c4", "#c0dcd0")
    cloud = ("#22447c", "#a4c8e0", .52, .62)
    stars_n, ray, low = 60, .16, ("#7ca8c0", .10)
    shore, water = 80, ("#10404c", .34)
    amb, rim, rimk = (.62, .64, .90), "#b8d8f4", .62
    fall, fallk = MOON, .30
    R = ramp("140f20 2a2236 463a4c 6c5a5c 968272 c4b090")

    def paint(self, p):
        X, Y = V.X, V.Y
        for x, s in ((206, .8),):  # their ship, no colours up
            for a, hh in ((-9, 22), (0, 29), (10, 20)):
                p.line([(x + a * s, 79), (x + a * s, 79 - hh * s)], "#141c3c", 0, .04)
                for z, w in ((.42, 7), (.74, 5)):
                    b = 79 - hh * s * z
                    p.poly([(x + (a - w * .7) * s, b), (x + (a + w * .7) * s, b), (x + (a + w * .85) * s, b + 6 * s), (x + (a - w * .85) * s, b + 6 * s)], "#1c284c", 0, .04)
            p.line([(x - 18 * s, 70), (x, 79 - 29 * s), (x + 17 * s, 73)], "#243458", 0, .04)
            p.poly([(x - 17 * s, 73), (x + 16 * s, 73), (x + 12 * s, 81), (x - 12 * s, 81)], "#10162e", 0, .04); p.dot(x + 15 * s, 71, "#ffb850", 1); p.dot(x + 15 * s, 70, "#ffe8a0", 1)
        ground(p, np.where((COL > 262) & (COL < 420), 80 - 11 * np.sqrt(np.clip(1 - ((COL - 336) / 62.0) ** 2, 0, 1)) + ridge(3, 0, (20, 1)), 999), "#1c3054", "#30507c", 3, lit=.05, sun=-1)
        p.rect(0, 80, W, 150, WATER)
        # the sand, wet where the water comes in under the arch
        self.bank = 104 + 8 * dexp(-((COL - 214) / 58.0) ** 2) + 1.2 * dsin(COL * .07)
        ground(p, self.bank, "#5c4c54", "#b89c84", 5, "#e8d4b0", tex=(50, 4), sun=-1)
        r = random.Random(5)
        for _ in range(170):
            a, b = r.randint(0, W), r.randint(112, 149)
            if b > self.bank[a] + 4:
                p.line([(a, b), (a + r.randint(1, 5), b)], r.choice(("#8c7470", "#d4b898", "#7c6468")))
        # the rock round the mouth, two pillars of it nearer
        n = noise(7, X, Y, 26, 9) * 11 + noise(8, X, Y, 8, 5) * 4
        q = np.sqrt(((X - 214) / 128) ** 2 + (np.minimum(0, Y - 70) / 62) ** 2 + (np.maximum(0, Y - 70) / 150) ** 2) + (n - 7) / 90
        wall = (q > 1) & (Y < self.bank[np.clip(X.astype(int), 0, 575)] + 5 + 3 * dsin(X * .11))
        self.stone(p, wall, self.R, 11, (15, 11), 2.3, .92, 1, 1.0 * (fbm(4, X, Y, 9, 26, 2) - .5) - 1.5 * np.clip((q - 1) * 1.1, 0, 1.3) + 1.4 * (q < 1.045))
        for x, y, w, ln, s in ((118, 24, 6, 26, 1), (142, 12, 5, 19, 2), (168, 7, 7, 25, 3), (190, 5, 4, 13, 4), (238, 4, 4, 11, 8), (270, 8, 7, 27, 5), (294, 13, 5, 18, 6), (316, 26, 6, 24, 7), (60, -2, 9, 34, 9), (384, -2, 10, 38, 10), (28, -2, 6, 22, 11), (412, -2, 6, 26, 12)):
            self.tooth(p, x, y, w, ln, s, 1.0)
        for x, y, w, h, s in ((104, 112, 26, 18, 21), (330, 113, 30, 21, 22), (88, 116, 18, 10, 23), (352, 116, 18, 11, 24)):
            self.rock(p, x, y, w, h, self.R, s, moss=ramp("1c3438 2c5450 487c60 78a878"))
        self.goods(p)
        self.boat(p, 236, 128)
        for i, (x, y) in enumerate(((66, 40), (372, 44), (128, 46))):  # lanterns on hooks and chains
            for b in range(0 if i < 2 else 20, y, 3):
                p.dot(x, b, IRON[3] if b % 2 else IRON[2])
            self.head(p, x, y + 3)
            self.lamps += [(x, y + 7, 104, 84, LAMP, 1.6, .10, i * .3), (x, y + 7, 28, 28, LAMP, .5, .20, i * .3), (x, 122, 96, 26, LAMP, .7, 0, i * .3)]

    def goods(self, p):
        """What they've brought in: kegs, crates, bolts of cloth, a chest left open."""
        self.keg(p, 22, 116, 11); self.keg(p, 47, 117, 11); self.keg(p, 35, 98, 11)
        for x, y, s, q in ((60, 118, 19, 1), (82, 120, 17, 2), (70, 101, 16, 3), (352, 120, 20, 4), (376, 121, 18, 5), (364, 102, 16, 6), (398, 122, 22, 7)):
            self.box_(p, x, y, s, q)
        for i, (x, y, col) in enumerate(((86, 106, RED), (84, 102, BLUE), (88, 98, PLUM), (394, 100, RED), (400, 96, BLUE))):  # bolts of cloth across the crates
            for j in range(4):
                p.line([(x - 10, y - j), (x + 9, y - j)], col[(1, 2, 3, 2)[j]])
            p.ell(x + 8, y - 4, x + 11, y, col[3]); p.dot(x + 9, y - 2, col[0]); p.line([(x - 6, y - 3), (x - 6, y)], GOLD[3]); p.line([(x + 3, y - 3), (x + 3, y)], GOLD[3])
        x, y = 124, 133  # the chest
        p.ell(x - 18, y - 2, x + 20, y + 3, "#4c3c48")
        p.poly([(x - 14, y - 12), (x + 14, y - 12), (x + 17, y - 23), (x - 17, y - 23)], BOARD[1]); p.line([(x - 17, y - 23), (x + 17, y - 23)], GOLD[3]); p.line([(x - 14, y - 14), (x + 14, y - 14)], BOARD[0])
        for a in range(-13, 14):
            h = 4 * math.sqrt(max(0, 1 - (a / 14) ** 2)) + (a * 7) % 3 * .6
            for j in range(int(h) + 1):
                p.dot(x + a, y - 12 - j, HOARD[(a * 5 + j * 3) % 3 + 2 + (j >= int(h))], .35)
        for a, b, g in ((-6, -15, 2), (5, -16, 0), (9, -14, 3)):
            p.rect(x + a, y + b, x + a + 1, y + b + 1, GEMS[g], .6); p.dot(x + a, y + b, "#ffffff", .8)
        self.boards(p, x - 14, y - 11, x + 14, y, w=4, seed=8, flat=True)
        for a in (-14, -1, 13):
            p.rect(x + a, y - 11, x + a + 1, y, GOLD[2]); p.line([(x + a, y - 11), (x + a, y)], GOLD[3])
        p.rect(x - 14, y - 12, x + 14, y - 11, GOLD[3]); p.rect(x - 2, y - 10, x + 2, y - 6, GOLD[3]); p.dot(x, y - 8, "#2c1c18")
        for a, b in ((-22, 1), (19, 2), (24, -1), (-18, 4), (9, 4), (28, 4)):
            p.line([(x + a, y + b), (x + a + 1, y + b)], HOARD[4], .3)
        x, y = 306, 136  # a small cask on its side, a mug, a lamp stood on the sand beside a map
        p.poly([(x - 16, y + 3), (x + 10, y + 2), (x + 14, y + 8), (x - 20, y + 9)], "#e8d4a4"); p.line([(x - 12, y + 5), (x - 4, y + 7), (x + 4, y + 4)], "#a03c30"); p.dot(x + 5, y + 4, "#a03c30"); p.line([(x - 20, y + 9), (x + 14, y + 8)], "#a88858")
        self.head(p, x + 20, y - 3); self.lamps += [(x + 20, y + 1, 58, 44, LAMP, 1.1, .08, .6)]

    def keg(self, p, x, y, r_):
        """A keg lying down, its head towards you."""
        p.ell(x - r_, y - 2, x + r_ + 2, y + 2, "#3c303c")
        for j in range(-r_, r_ + 1):
            hw = math.sqrt(max(0, (r_ + .4) ** 2 - j * j))
            for i in range(-int(hw), int(hw) + 1):
                d = math.sqrt(i * i + j * j)
                v = 1.2 - .8 * (j / r_) + .5 * (i / r_) + (1.0 if (i + 40) % 5 == 0 else -1.0 if (i + 40) % 5 == 4 else 0)
                p.dot(x + i, y - r_ + j, IRON[3 if j < 0 else 1] if d > r_ - 1.6 else pick(BOARD, v + 1))
        p.ell(x - 1.5, y - r_ * .7 - 1.5, x + 1.5, y - r_ * .7 + 1.5, "#e0b060"); p.dot(x, y - r_ * .7, "#3c2418")

    def box_(self, p, x, y, s, seed):
        self.boards(p, x - s / 2, y - s + 1, x + s / 2, y, w=4, seed=seed, flat=True)
        a, b = int(x - s / 2), int(x + s / 2)
        for u0, v0, u1, v1 in ((a, y - s + 1, b, y - s + 3), (a, y - 2, b, y), (a, y - s + 1, a + 2, y), (b - 2, y - s + 1, b, y)):
            p.rect(u0, v0, u1, v1, BOARD[3]); p.line([(u0, v0), (u1, v0)], BOARD[4])
        p.line([(a + 3, y - 3), (b - 3, y - s + 4)], BOARD[1], w=2); p.line([(a, y), (b, y)], BOARD[0]); p.line([(b, y - s + 1), (b, y)], BOARD[1])
        for u, v in ((a + 1, y - s + 2), (b - 1, y - s + 2), (a + 1, y - 1), (b - 1, y - 1)):
            p.dot(u, v, IRON[4])

    def boat(self, p, x, y):
        """A rowing boat on the sand, oars across it, her painter made fast to a stake."""
        p.ell(x - 40, y - 2, x + 42, y + 4, "#5c4850")
        for j in range(15):
            k = j / 14
            a, b = x - 44 + 13 * k * k + 2 * k, x + 40 - 9 * k * k
            y_ = y - 14 + j
            for i in range(int(a), int(b) + 1):
                u = (i - a) / (b - a)
                lift = 5 * (1 - k) * (abs(u - .5) * 2) ** 3
                v = 2.8 - 2.0 * k + (.8 if j % 4 == 0 else -1.0 if j % 4 == 3 else 0) - .5 * ((i * 7 + j) % 23 == 0)
                p.dot(i, y_ - lift, pick(ramp("1c2434 2c4454 3c6c78 68a09c b0d4c0"), v))
        for i in range(-44, 41):
            u = (i + 44) / 84
            lift = 5 * (abs(u - .5) * 2) ** 3
            p.rect(x + i, y - 16 - lift, x + i, y - 15 - lift, BOARD[3]); p.dot(x + i, y - 16 - lift, BOARD[4]); p.dot(x + i, y - 14 - lift, BOARD[0])
        for a in (-18, 4, 22):
            p.rect(x + a, y - 18, x + a + 5, y - 17, BOARD[2]); p.line([(x + a, y - 18), (x + a + 5, y - 18)], BOARD[4])
        for a, b, e in ((-30, 36, -5), (-26, 40, -1)):
            p.line([(x + a, y - 15), (x + b, y - 22 + e)], BOARD[4]); p.line([(x + a - 7, y - 13), (x + a, y - 15)], BOARD[4], w=3)
        p.line([(x + 40, y - 18), (x + 52, y - 4), (x + 62, y - 6)], "#c8b088"); p.rect(x + 62, y - 12, x + 64, y, WOOD[2]); p.line([(x + 62, y - 12), (x + 62, y)], WOOD[4])

    def move(self, p, t):
        for n, (off, amp) in enumerate(((-1, 2.4), (-9, 1.2))):  # the water, up the sand and back
            top = self.bank[:W] + off + amp * sin(t + n * .33) + .9 * dsin(np.arange(W) * .11 + n * 2)
            free = (np.asarray(self.p.img) == np.array(WATER)).all(-1) | (V.Y >= self.bank[:W] - 1) & (np.abs(V.X - 208) < 82)
            if n == 0:
                p.paste((V.Y >= self.bank[:W] - 2) & (V.Y < top) & free, np.broadcast_to(arr("#3c8494"), (150, W, 3)), 0, 1)
            broken = dsin(np.arange(W) * .05 + n * 1.7) > (-9, .1)[n]
            p.paste((V.Y >= top - 1) & (V.Y < top + .4) & broken & free, np.broadcast_to(arr("#d8f0f0"), (150, W, 3)), .12, 1)
        x = 172 + 13 * sin(t)  # a crab, the only one home
        p.rect(x, 143, x + 6, 145, "#d8583c"); p.line([(x + 1, 142), (x + 5, 142)], "#ff9870")
        for q in (-2, 8):
            p.rect(x + q, 141 - (sin(t * 6) > 0), x + q + 1, 142 - (sin(t * 6) > 0), "#f07450")

    def ripple(self, rgb, t):
        g = np.clip(1 - np.abs(V.X - self.moon[0] - 5 * dsin(V.Y * .9 + TAU * t)) / (6 + np.clip(V.Y - 80, 0, 99) * 1.2), 0, 1) * (dsin(V.Y * 2.2 - TAU * t * 2 + V.X * .1) > -.1)
        return rgb + arr("#dcecff") * (g * .55)[..., None]

    def breath(self, rgb, L, t):
        k = np.clip((60 - V.Y) / 40, 0, 1) * (dsin(V.X * .13 + V.Y * .5 + TAU * t) + dsin(V.X * .09 - V.Y * .7 - TAU * t) > 1.5) * ((np.asarray(self.p.ca) > 90) & (V.Y < 60))
        return rgb + arr("#58a8c0") * (k * .22)[..., None]  # the water's light, playing on the roof

    def spark(self, d, t):
        self.bats(d, t, 214, 34, 120, 4)
        for i, (x, y) in enumerate(((168, 32), (270, 35), (60, 32))):  # drips
            q = (t * 2 + i * .37) % 1
            if q < .55:
                d.point((x, y + (110 - y) * (q / .55) ** 2), fill=(196, 232, 244))


class DragonLair(Cave):
    """Behind Drake's Spire: a hall of old gold, and what sleeps on it. Its side goes up and down, smoke curls from its nose, the
    fire in its throat comes and goes. Moonlight falls through a hole in the roof; lava runs down the far wall."""
    body, moon, far, B = None, (262, 4, 9), 60, 118
    skyc = ("#1c2c6c", "#2c4c9c", "#6c8cd0")
    cloud, stars_n, ray, low, side = ("#000000", "#000000", 1, 0), 40, .0, ("#c08c50", .10), 1
    amb, rimk = (.64, .54, .68), 0
    R = ramp("160e1a 2c1e2c 4a3440 6e5054 987470 c8a490")
    HIDE = ramp("2c0c18 5c1622 98282a d04c34 f88850 ffd094")

    def edge(self, p):
        pass

    def heap(self, x):
        return 118 - 30 * dexp(-((x - 236) / 88.0) ** 2) - 13 * dexp(-((x - 30) / 44.0) ** 2) - 17 * dexp(-((x - 420) / 48.0) ** 2) + 1.6 * dsin(x * .09) + 1.0 * dsin(x * .23 + 1)

    def paint(self, p):
        X, Y = V.X, V.Y
        # the far wall, halls going on into the dark, the hole in the roof
        self.stone(p, Y > -1, self.R, 3, (21, 16), 2.0, .95, .9, 1.0 * (fbm(4, X, Y, 9, 30, 2) - .5))
        for x, w, h, g in ((78, 40, 72, 112), (336, 34, 62, 112)):
            u = np.sqrt(((X - x) / w) ** 2 + (np.minimum(0, Y - g + h * .4) / (h * .6)) ** 2) + .12 * (noise(7, X, Y, 60, 8) - .5)
            p.paste((u < 1) & (Y < g + 4), shaded(ramp("0c0812 1a1220 2e2030 4a3440"), 3.4 * np.clip(u - .45, 0, 1) + .6 * h2(X // 4, Y // 3, 3) - .2), 0, .7)
        for x, w, s, k in ((128, 12, 5, 1.0), (372, 12, 6, 1.0)):
            self.pillar(p, x, w, 0, 122, s, k)
        # old lords' things along the wall: a throne of bones it has knocked over, shields, a banner
        for x, w, ln, s in ((26, 10, 34, 1), (54, 6, 22, 2), (96, 7, 26, 3), (154, 8, 30, 4), (182, 5, 17, 5), (212, 7, 22, 6), (306, 6, 24, 7), (344, 9, 36, 8), (392, 7, 24, 9), (420, 10, 40, 10)):
            self.tooth(p, x, 0, w, ln, s, .95)
        q = np.sqrt(((X - 262) / 27) ** 2 + ((Y + 3) / 12) ** 2) + .25 * (noise(9, X, Y, 40, 5) - .5)
        self.hole = q < 1
        p.paste(self.hole, np.zeros(X.shape + (3,)), 0, 0)
        p.paste((q >= 1) & (q < 1.22), shaded(self.R, 4.4 - 6 * (q - 1)), 0, 1)
        # lava down the far wall into a pool behind the gold
        self.lava = ((36, 40), (40, 52), (34, 64), (39, 78), (36, 92), (40, 108)), ((398, 34), (394, 50), (400, 66), (396, 84), (400, 108))
        for (x, y), *_ in self.lava:  # where it breaks out
            for w, h, col, e in ((9, 6, "#5c1c18", .4), (6, 4, "#d85020", 1), (3, 2, "#ffd060", 1)):
                p.ell(x - w, y - h, x + w, y + h * .6, col, e)
        x = COL.astype(float)
        self.top = self.heap(x)
        ground(p, 116 + ridge(5, 0, (20, 2)), "#241822", "#6c4c4c", 6, tex=(50, 5), sun=1)
        gx = np.roll(self.top, -5) - np.roll(self.top, 5)
        slope = np.interp(X, COL, gx) * .10
        m = Y >= np.interp(X, COL, self.top)
        self.coins(p, m, 31, slope - np.clip((Y - np.interp(X, COL, self.top)) / 46, 0, 1) * .9 + 1.1 * (Y - np.interp(X, COL, self.top) < 1.5))
        self.gold = m
        r = random.Random(12)
        self.glints = [(gx_, r.uniform(0, 1) ** 1.3, r.random()) for gx_ in (r.uniform(0, W) for _ in range(120))]
        self.things(p)

    def things(self, p):
        """What the kings had: chests, crowns, cups, swords, a harp, a suit of mail with nobody left in it."""
        for x, y, s in ((62, 134, 1.2), (392, 128, 1.1), (322, 141, 1.0)):  # chests, spilling
            w, h = int(13 * s), int(11 * s)
            p.poly([(x - w, y - h), (x + w, y - h), (x + w + 2, y - h - 9 * s), (x - w - 2, y - h - 9 * s)], RED[1]); p.line([(x - w - 2, y - h - 9 * s), (x + w + 2, y - h - 9 * s)], GOLD[4]); p.line([(x - w, y - h - 2), (x + w, y - h - 2)], RED[0])
            for a in range(-w + 1, w):
                n = int(5 * math.sqrt(max(0, 1 - (a / w) ** 2)) + (a * 5) % 3 * .5)
                for j in range(n + 1):
                    p.dot(x + a, y - h - j, HOARD[(a * 7 + j * 5) % 3 + 2 + (j == n)], .3)
            self.boards(p, x - w, y - h + 1, x + w, y, w=4, seed=int(x), flat=True)
            for a in (-w, 0, w - 1):
                p.rect(x + a, y - h, x + a + 1, y, GOLD[3])
            p.rect(x - w, y - h, x + w, y - h + 1, GOLD[3]); p.line([(x - w, y - h), (x + w, y - h)], GOLD[4])
        for x, y, k in ((112, 126, 0), (348, 124, 2), (24, 122, 1), (288, 136, 3)):  # crowns
            p.rect(x - 6, y - 4, x + 6, y, GOLD[2]); p.line([(x - 6, y - 4), (x + 6, y - 4)], GOLD[4], .2); p.line([(x - 6, y), (x + 6, y)], GOLD[0])
            for a in (-6, -3, 0, 3, 6):
                p.line([(x + a, y - 4), (x + a, y - 8 - (a == 0) * 2)], GOLD[3]); p.dot(x + a, y - 9 - (a == 0) * 2, GEMS[(k + abs(a)) % 5], .8)
            p.rect(x - 1, y - 3, x + 1, y - 1, GEMS[k], .6)
        for x, y in ((90, 140), (366, 138), (152, 142)):  # cups
            p.poly([(x - 5, y - 13), (x + 5, y - 13), (x + 3, y - 7), (x - 3, y - 7)], GOLD[2]); p.line([(x - 5, y - 13), (x + 5, y - 13)], GOLD[4], .3); p.line([(x - 4, y - 12), (x - 3, y - 8)], GOLD[4], .2); p.rect(x - 1, y - 7, x, y - 3, GOLD[2]); p.rect(x - 4, y - 2, x + 4, y - 1, GOLD[3]); p.rect(x, y - 11, x + 1, y - 10, "#ff5468", .7)
        for x, y, l, n in ((136, 131, -7, 34), (12, 136, 6, 30), (412, 136, -5, 36), (300, 130, 8, 26)):  # swords stood in the gold
            p.line([(x, y), (x + l, y - n)], "#6c7490", w=2); p.line([(x, y), (x + l, y - n)], "#e4ecfc")
            a, b = x + l * .82, y - n * .82
            p.line([(a - 5, b - 1), (a + 5, b + 1)], GOLD[3], w=2); p.rect(x + l - 1, y - n - 2, x + l + 1, y - n, "#ff5468", .5); p.line([(a, b), (x + l, y - n)], "#5c2c20", w=2)

    # ---------------------------------------------------------------- the dragon
    def hulk(self, p, path, seed, belly=0.0, k=1.0):
        """A scaled body swept along path (x, y, radius): round, lit from above and by the gold under it."""
        h, u, v, s = np.full(V.X.shape, -1.0), np.zeros(V.X.shape), np.zeros(V.X.shape), np.zeros(V.X.shape)
        run = 0.0
        for i, (x, y, r) in enumerate(path):
            if i:
                run += math.sqrt((x - path[i - 1][0]) ** 2 + (y - path[i - 1][1]) ** 2)
            dx, dy = (V.X - x) / r, (V.Y - y) / r
            q = 1 - dx * dx - dy * dy
            z = np.sqrt(np.clip(q, 0, 1)) * r + i * .001
            m = (q > 0) & (z > h)
            h, u, v, s = np.where(m, z, h), np.where(m, dx, u), np.where(m, dy, v), np.where(m, run + dx * r * .6, s)
        m = h > 0
        a, b = np.floor(s / 4), np.floor((v * 9 + (np.floor(s / 4) % 2) * .5 * 1.6) / 1.6)
        fs_, fb = s / 4 - a, (v * 9 + (a % 2) * .8) / 1.6 - b
        scale = .7 * (h2(a, b, seed) - .5) + .55 * (fb < .3) - .75 * (fs_ > .74)
        val = 2.35 - 1.75 * v + .45 * u + scale * (.6 + .4 * (v < .5)) - 1.2 * np.clip(v - .5, 0, 1) + 1.7 * np.clip(v - .72, 0, 1) * 2
        col = shaded(self.HIDE, val)
        if belly:
            w = m & (v > 1 - belly)
            col = np.where(w[..., None], shaded(ramp("5c2c20 9c5c34 d8944c f8cc80 fff0b8"), 2.6 - 1.4 * (np.floor(s / 5) != np.floor((s + 1.2) / 5)) - 1.2 * (v - .6) + .6 * u), col)
        p.paste(m, col * k, 0, 1)
        return m

    def spine(self, p, path, step=9, tall=6, lean=3):
        """Plates standing along its back."""
        run, last = 0.0, 0.0
        for (x0, y0, r0), (x1, y1, r1) in zip(path, path[1:]):
            run += math.sqrt((x1 - x0) ** 2 + (y1 - y0) ** 2)
            if run - last >= step:
                last, h = run, tall * (.5 + .5 * min(1, r1 / 16))
                x, y = x1, y1 - r1 + 1
                p.poly([(x - 3, y + 1), (x + 3, y + 1), (x + lean, y - h)], self.HIDE[1]); p.line([(x - 3, y), (x + lean, y - h)], self.HIDE[4]); p.dot(x + lean, y - h, self.HIDE[5])

    @staticmethod
    def along(pts, n=70):
        """A smooth path through (x, y, radius) points."""
        out, m = [], len(pts) - 1
        for i in range(n + 1):
            q = i / n * m
            j = min(m - 1, int(q))
            f = q - j
            p0, p1, p2, p3 = pts[max(0, j - 1)], pts[j], pts[j + 1], pts[min(m, j + 2)]
            out.append(tuple(.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - e) * f * f + (3 * b - a - 3 * c + e) * f * f * f) for a, b, c, e in zip(p0, p1, p2, p3)))
        return out

    def move(self, p, t):
        for i, pts in enumerate(self.lava):
            s = 0.0
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                n = int(y1 - y0) * 2
                for z in range(n):
                    q = z / n
                    x, y = x0 + (x1 - x0) * q + 1.2 * math.sin(s * .5), y0 + (y1 - y0) * q
                    if y > self.top[int(x)]:
                        break
                    w = 1.8 + .5 * math.sin(s * .33 + i)
                    p.line([(x - w - 1.4, y), (x + w + 1.4, y)], "#8c2414", .7)
                    for a in range(-int(w + .5), int(w + .5) + 1):
                        v = .45 + .32 * math.sin(TAU * (s / 23 - t * 3) + a * .5) + .22 * math.sin(TAU * (s / 9.0 - t * 5) - a * .8) - .30 * abs(a) / (w + 1)
                        p.dot(x + a, y, (255, 240, 160) if v > .8 else (255, 188, 72) if v > .55 else (255, 128, 36) if v > .28 else (222, 70, 26), 1)
                    s += .5
        b = .5 + .5 * sin(t)  # a slow breath
        g = self.HIDE
        rise = 2.4 * b
        # the far wing, then the body on its bed, the tail round the front
        body = self.along([(336, 101, 13), (314, 92, 21), (286, 82 - rise * .6, 26 + rise * .6), (256, 78 - rise, 27 + rise), (228, 80 - rise * .7, 23 + rise * .5), (204, 80, 17), (184, 85, 13.5), (168, 93, 11.5), (156, 101, 10)], 90)
        self.spine(p, body, 10, 9, 5)
        self.hulk(p, body, 41, .30)
        self.sail(p, (236, 70 - rise), (262, 24 - rise), ((318, 30 - rise * .8), (346, 52 - rise * .5), (352, 80 - rise * .2), (328, 100), (296, 92 - rise * .6)))
        haunch = self.along([(326, 104, 12), (312, 104, 17), (300, 108, 15), (292, 116, 9)], 24)
        self.hulk(p, haunch, 43)
        self.foot_(p, 284, 121)
        fore = self.along([(226, 92 - rise * .4, 10), (216, 103, 8.5), (206, 110, 7)], 16)
        self.hulk(p, fore, 44); self.foot_(p, 200, 114)
        tail = self.along([(338, 103, 12), (356, 113, 10), (352, 127, 8.5), (322, 134, 7.5), (284, 135, 6.5), (246, 132, 5.5), (216, 134, 4.4), (194, 131, 3.2 + .4 * b), (178, 127 - 1.5 * b, 2.0)], 90)
        self.spine(p, tail[:70], 11, 5, 3); self.hulk(p, tail, 45)
        x, y = 176, 126 - 1.5 * b
        p.poly([(x + 3, y), (x - 4, y - 6), (x - 13, y + 1), (x - 4, y + 6)], g[2]); p.line([(x - 4, y - 6), (x - 13, y + 1)], g[5]); p.line([(x + 2, y), (x - 11, y + 1)], g[0])
        self.face(p, 148, 105 + b, t, b)
        for q, d, ph in self.glints:  # the gold winks
            y = float(np.interp(q, COL, self.top)) + 2 + d * 34
            k = sin(t * 2 + ph)
            if k > .82 and y < 149:
                p.dot(q, y, "#ffffff", 1)
                if k > .94:
                    for a, c_ in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        p.dot(q + a, y + c_, "#ffe890", .8)

    def sail(self, p, root, wrist, tips):
        """A folded wing: its arm up to the wrist, long fingers fanned from there, skin scalloped between them."""
        g, (x, y) = self.HIDE, wrist
        pts = [root, wrist]
        for i, (a, b) in enumerate(tips):
            pts.append((a, b))
            if i + 1 < len(tips):
                e, f = tips[i + 1]
                pts.append(((a + e) / 2 + (x - (a + e) / 2) * .16, (b + f) / 2 + (y - (b + f) / 2) * .16))
        p.poly(pts, g[1])
        for i, (a, b) in enumerate(tips):  # each web darker at one side, lit at the other
            a0, b0 = tips[i - 1] if i else (a - 26, b - 4)
            for q in (.25, .5):
                m = (a + (a0 - a) * q * .9, b + (b0 - b) * q * .9)
                p.poly([wrist, (a + (x - a) * .1, b + (y - b) * .1), (m[0] + (x - m[0]) * .16, m[1] + (y - m[1]) * .16)], mixc("#5c1622", "#7c2028" if q < .3 else "#6c1c26", .8))
        for a, b in tips:
            p.line([wrist, (a, b)], g[2], w=2); p.line([(x, y - 1), (a, b - 1)], g[4], .05); p.poly([(a - 2, b - 1), (a + 2, b + 1), (a + 3, b + 5)], "#f0dcb0")
        for z in range(40):  # the arm
            q = z / 39
            xx, yy, w = root[0] + (x - root[0]) * q - 5 * math.sin(q * math.pi), root[1] + (y - root[1]) * q, 5.5 - 2.6 * q
            p.line([(xx - w, yy), (xx + w, yy)], g[2]); p.line([(xx - w * .2, yy), (xx + w * .5, yy)], g[3]); p.dot(xx - w, yy, g[4]); p.dot(xx + w, yy, g[1])
        p.poly([(x - 3, y + 2), (x + 3, y + 2), (x + 5, y - 9)], "#f0dcb0"); p.line([(x - 2, y + 1), (x + 5, y - 9)], "#fff8e0")

    def foot_(self, p, x, y):
        for a in (0, 6, 12):
            p.ell(x + a - 4, y - 5, x + a + 4, y + 2, self.HIDE[2]); p.ell(x + a - 3, y - 5, x + a + 2, y - 2, self.HIDE[3])
            p.poly([(x + a - 3, y - 1), (x + a - 8, y + 4), (x + a - 2, y + 2)], "#fff0c8"); p.line([(x + a - 7, y + 4), (x + a - 2, y + 2)], "#a88860")

    def face(self, p, x, y, t, b):
        """Its head, chin on the gold, an eye shut (almost always)."""
        g = self.HIDE
        p.ell(x - 42, y + 8, x + 18, y + 15, "#5c3014")
        for a, c_, ln in ((6, -9, 30), (12, -4, 23)):  # horns swept back
            for z in range(26):
                q = z / 25
                xx, yy, w = x + a + ln * q, y + c_ - 9 * math.sin(q * 1.9), 3.4 * (1 - q) ** .8 + .5
                p.ell(xx - w, yy - w, xx + w, yy + w, pick(ramp("5c4030 9c7858 d8b888 fff0cc"), 2.0 - (z % 6 < 2) * 1.0)); p.dot(xx, yy - w, "#fff8e0")
        # jaw, then the long skull over it
        p.poly([(x + 12, y + 3), (x + 10, y + 11), (x - 8, y + 13), (x - 36, y + 12), (x - 40, y + 8), (x - 10, y + 6)], g[1]); p.line([(x - 38, y + 12), (x - 8, y + 13), (x + 9, y + 11)], g[0])
        top = [(x + 14, y - 8), (x + 6, y - 13), (x - 5, y - 11), (x - 12, y - 6), (x - 28, y - 3), (x - 36, y - 5), (x - 42, y - 1), (x - 43, y + 4), (x - 39, y + 8), (x - 18, y + 8), (x, y + 7), (x + 13, y + 6)]
        p.poly(top, g[2])
        p.poly([(x + 13, y - 8), (x + 6, y - 13), (x - 5, y - 11), (x - 12, y - 6), (x - 28, y - 3), (x - 26, y), (x - 10, y - 2), (x + 8, y - 4)], g[3]); p.line(top[:7], g[5]); p.line(top[7:10], g[1])
        p.line([(x - 40, y + 8), (x - 18, y + 8), (x + 2, y + 7), (x + 8, y + 4)], g[0])
        for a in range(-36, 0, 6):  # teeth over its lip
            p.poly([(x + a, y + 7), (x + a + 3, y + 7), (x + a + 1, y + 11)], "#fff4d8")
        for a, c_ in ((8, -4), (3, 0), (10, 1), (-3, 2), (-16, 2), (-24, 3), (-10, -3)):
            p.line([(x + a, y + c_), (x + a + 3, y + c_)], g[1]); p.line([(x + a, y + c_ - 1), (x + a + 2, y + c_ - 1)], g[4])
        p.ell(x - 40, y - 1, x - 37, y + 2, "#20080c")
        p.poly([(x - 13, y - 7), (x - 2, y - 10), (x + 4, y - 7), (x - 4, y - 5)], g[4])  # the brow
        peep = .60 < t < .70
        if peep:  # was that a step?
            p.ell(x - 9, y - 6, x - 2, y - 1, "#200808"); p.ell(x - 8, y - 5, x - 3, y - 2, "#ffd040", 1); p.line([(x - 6, y - 5), (x - 6, y - 2)], "#200808")
        else:
            p.ell(x - 9, y - 6, x - 2, y - 1, g[3]); p.line([(x - 10, y - 3), (x - 6, y - 1), (x - 1, y - 3)], "#200808")
        for a, c_ in ((14, -2), (15, 3), (12, 8)):  # frill
            p.poly([(x + a - 3, y + c_ - 2), (x + a + 12, y + c_ + 1), (x + a - 3, y + c_ + 3)], g[1]); p.line([(x + a - 3, y + c_ - 2), (x + a + 12, y + c_ + 1)], g[4])
        self.nose = (x - 40, y - 1)

    def glow(self, t):
        b = .5 + .5 * sin(t)
        out = [(262, 40, 86, 130, (.62, .74, 1.0), .75, 0), (256, 70, 80, 50, (.7, .8, 1.0), .5, 0), (140, 96, 70, 40, (1.0, .7, .4), .6, 0)]
        out += [(x, 128, 130, 62, (1.0, .74, .34), .85, .03) for x in (40, 150, 260, 380)]  # the gold gives it all back
        out += [(x, 70, 74, 70, (1.0, .44, .16), 1.2 + .1 * sin(t * 3 + i * .4), .07) for i, x in enumerate((38, 397))]
        return out + [(110, 112, 44, 28, (1.0, .48, .18), .9 * (1 - b), .10 * (1 - b))]  # the fire in it, breathing out

    def heaven(self, rgb, t):
        return rgb

    def breath(self, rgb, L, t):
        x0 = 262 - (V.Y - 6) * .10
        q = np.clip(1 - np.abs(V.X - x0) / (15 + V.Y * .16), 0, 1)  # moonlight through the roof
        k = smooth(0, .6, q) * np.clip(1 - V.Y / 104, 0, 1) * (.85 + .15 * dsin(V.X * .3 + TAU * t)) * ~self.hole
        rgb = rgb + arr("#9cb8ff") * (k * .30)[..., None]
        for i in range(7):  # smoke from its nose, curling up
            a = (t * 2 + i / 7) % 1
            x, y, r = 102 - 26 * a + 5 * sin(a * 1.3 + i * .2), 104 - 58 * a, 2 + 9 * a
            d = np.sqrt((V.X - x) ** 2 + ((V.Y - y) * 1.2) ** 2) / r
            k = (np.clip(1 - d, 0, 1) * .75 * (1 - a) * min(1, a * 8))[..., None]
            rgb = rgb * (1 - k) + (arr("#c8a498") * (1 - a) + arr("#8c8498") * a) * k
        return mist(rgb, L, t, 127, "#c08848", 116, 10, .16, 36)

    def spark(self, d, t):
        r = random.Random(8)
        for i in range(34):  # gold dust in the light
            x, y, ph = r.uniform(222, 300), r.uniform(8, 100), r.random()
            if sin(t * 2 + ph) > .2:
                d.point((x + 4 * sin(t + ph), y + 3 * sin(t * 2 + ph)), fill=(255, 236, 176))
        for i in range(10):  # embers off the lava
            q, x = (t + i * .1) % 1, (38, 397)[i % 2]
            d.point((x + 9 * sin(q * 2 + i * .3) + (i - 5), 104 - 80 * q), fill=(255, 196, 90) if q < .5 else (200, 84, 40))
