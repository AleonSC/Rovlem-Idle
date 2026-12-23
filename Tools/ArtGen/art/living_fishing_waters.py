"""Fishing's shallow waters in living light, on living_fishing_kit.py: the coast, the lake, the river, and the open water
you see while no spot is worked (wide, and upright for phones). living_spots.py hands them on; mockups/fishing-fancy."""

import math
import random

import numpy as np

from .living_combat import ridge
from .living_fishing_kit import (Water, anemone, blades, brain, conga, crags, fan, fish, kelp, ring, rock, shade,
                                 shell, staghorn, starfish, table, tubes)
from .living_trees_kit import TAU, V, _new, arr, c, flow, hazed, limb, mixc, noise, ramp, sin, smooth

STONE = "1c2a38 2c3e4c 445a66 627a82 8a9c9c b8c4b8"
WEED = "24482c 38683a 5a8c44 8cb458"


class Coast(Water):
    """bright sea over a reef: kelp forests, a turtle, a wreck in the haze, a giant clam and a crab"""
    column = ("#a8f0ea", "#38acc0", "#1d7898", "#12506e")
    light = "#f4fff0"
    sun, ceil, bed = .53, 42, 107
    ray_k = .40

    def build(self, p):
        r = self.rng
        far = "#2c8fae"
        crags(p, 11, STONE, ridge(41, 104, (5, 12), (17, 7), (60, 3)), far, .80, .15)
        self.wreck(p, 178, 113, "#2787a6")
        crags(p, 12, STONE, ridge(47, 115, (6, 14), (21, 6), (70, 3)) + 6, "#2383a2", .62, .25)
        for x, h, s in ((60, 34, 1), (92, 26, 2), (300, 30, 3), (334, 22, 4), (268, 18, 5)):
            p.tree((hazed(staghorn(h, "5a3a58 8c5674 b87a8c dca8a4", s)[0], "#2383a2", .58), int(h * 1.7) // 2), x, 118 + s % 3, .3)
        self.floor(p, "94845c b8a470 d4c28c e8d8a4 fbf0c4", far="#2a86a4", k=.8)
        self.reef(p, r)

    def wreck(self, p, x, y, far):
        """An old ship on her side in the haze: ribs, a broken mast, a torn sail."""
        def m(col, k):
            return tuple(int(a + (b - a) * k) for a, b in zip(c(col), c(far)))
        dark, mid, lit = m("#101c24", .46), m("#34302c", .46), m("#8c7a5c", .46)
        p.poly([(x - 62, y - 20), (x - 50, y - 2), (x - 30, y + 6), (x + 40, y + 6), (x + 58, y - 8), (x + 66, y - 26), (x + 48, y - 19), (x + 10, y - 14), (x - 30, y - 15)], mid, 0, .25)
        for i in range(5):
            p.line([(x - 57 + i * 3, y - 17 + i * 4), (x - 20, y - 11 + i * 4), (x + 30, y - 11 + i * 4), (x + 62 - i * 3, y - 21 + i * 5)], dark if i % 2 else lit, 0, .25)
        p.poly([(x - 14, y - 9), (x + 2, y - 11), (x + 6, y - 2), (x - 6, y + 2), (x - 16, y - 2)], dark, 0, .2)  # the hole that sank her
        for i in range(6):  # ribs above the broken planks
            xx = x + 8 + i * 8
            p.line([(xx, y - 14), (xx + 2, y - 23 + abs(i - 2)), (xx + 5, y - 28 + abs(i - 2) * 2)], lit if i % 2 else mid, 0, .25, 1)
        p.line([(x - 26, y - 14), (x - 40, y - 62)], mid, 0, .25, 2)
        p.line([(x - 27, y - 14), (x - 41, y - 62)], lit, 0, .25, 1)
        p.line([(x - 54, y - 44), (x - 18, y - 53)], mid, 0, .25, 1)
        p.poly([(x - 52, y - 43), (x - 20, y - 51), (x - 23, y - 38), (x - 30, y - 34), (x - 33, y - 40), (x - 40, y - 30), (x - 48, y - 33)], m("#b8b498", .55), 0, .3)
        p.line([(x - 40, y - 60), (x - 62, y - 20)], dark, 0, .2)
        p.line([(x - 40, y - 60), (x + 8, y - 16)], dark, 0, .2)
        p.line([(x + 64, y - 25), (x + 82, y - 36)], mid, 0, .25, 1)  # the bowsprit

    def reef(self, p, r):
        moss = "3a5a3a 5c7c44 8aa454"
        for x, w, h, s in ((100, 46, 30, 3), (264, 60, 36, 5), (346, 40, 25, 8)):  # the three rocks
            y = 131 + s % 3
            shade(p, x, y, w * .75, 7, .55)
            p.tree((rock(w, h, s, STONE, 8, moss, 4), w // 2), x, y, .85)
        put_ = [(staghorn(26, "8c3450 c04c5c e8786a ffc0a0", 7, .6, "#fff0dc"), 86, 116), (brain(24, "6c5a20 9c8430 ccb44c ecdc84", 4), 118, 129),
                (tubes(24, "5a2c78 8648a0 b474c4 e4b0e4", 3), 238, 126), (table(34, 17, "a85a34 d88248 f4b46c ffe0a8", 2), 272, 106),
                (staghorn(20, "2c5a90 3c84b8 6cb8d8 c4f0f4", 9, .6, "#ffffff"), 292, 127), (fan(34, "6c1c54 a03070 d85890 f8a0b8", 4), 252, 108),
                (brain(18, "6c2c4c 9c4464 cc7084 f0acac", 6), 226, 132), (tubes(17, "a86a1c d8982c f4c850 fff0a0", 5, 5), 336, 114),
                (staghorn(17, "8c3450 c04c5c e8786a ffc0a0", 12, .6, "#fff0dc"), 360, 130), (fan(24, "a86a1c d8982c f4c850 fff0a0", 8), 112, 108),
                (brain(15, "1c5c54 2c8874 58b894 a4e4b8", 8), 76, 131)]
        for im, x, y in put_:
            p.tree(im, x, y, .9)
        for x, y, q, col, hi in ((172, 139, 6, "#c8482c", "#ff9c64"), (300, 142, 5, "#d8782c", "#ffc878"), (62, 137, 4, "#9c3c6c", "#e88cac")):
            shade(p, x, y + 1, q + 2, 3, .4)
            starfish(p, x, y, q, col, hi, 1, q * .3)
        for x, y in ((206, 143), (152, 134), (380, 139), (78, 143)):
            shade(p, x, y + 1, 5, 2, .4)
            shell(p, x, y, "#f4e0d4" if x % 4 else "#f0c8cc")
        # an anchor, half in the sand, with its chain
        shade(p, 196, 131, 18, 4, .5)
        for dx, col in ((0, "#2c3438"), (-1, "#6c6458")):
            p.line([(190 + dx, 131), (199 + dx, 106)], col, 0, .9, 2 + dx)
            p.line([(192 + dx, 109), (204 + dx, 113)], col, 0, .9, 1)
            p.line([(178 + dx, 124), (182 + dx, 131), (190 + dx, 132)], col, 0, .9, 1)
        p.poly([(176, 126), (178, 119), (182, 125)], "#4c4a44", 0, .9)
        p.ell(198, 101, 202, 105, "#6c6458", 0, .9)
        p.ell(199, 102, 201, 104, "#1c5870", 0, .3)
        for i in range(9):
            p.dot(204 + i * 2, 105 + int(i * i * .33), "#8a7c68" if i % 2 else "#3a3c3c", 0, .9)
            p.dot(205 + i * 2, 105 + int(i * i * .33), "#3a3c3c", 0, .9)

    def dyn(self, p, t):
        cols = ramp("1c4a4a 2a6a52 3c8a54 64b05c")
        for x, h, ph, w in ((52, 78, .1, .6), (74, 64, .5, .6), (376, 82, .3, .6), (356, 60, .8, .6)):  # far kelp, hazed
            kelp(p, x, 117, h, t, ph, [tuple(int(a * .45 + b * .55) for a, b in zip(q, c("#2383a2"))) for q in cols], 1.5, .3, w, "#6fa88c")
        # a silver shoal streams past the wreck
        r = random.Random(4)
        for lane in range(9):
            y0, off = 52 + lane * 3.4, r.uniform(0, 26)
            path = [(40 + off + i * 26, y0 + 6 * math.sin(i * .55 + lane * .2) + r.uniform(-1, 1)) for i in range(15)]
            for i, (x, y, way) in enumerate(conga(path, t)):
                if 0 < i < 13:
                    f = sin(t * 2 + i * .13 + lane * .08) > .72
                    fish(p, x, y, 2, way, ("#2c7c98", "#e8fff8" if f else "#6cc0cc", "#c8f0ec"), t, i * .3, .4, .5 if f else 0)
        self.turtle(p, 308 + 7 * sin(t), 60 + 4 * sin(t + .2), t)
        for i, (x, y, s, col) in enumerate(((228, 96, 4, "y"), (246, 88, 3.4, "y"), (286, 92, 4, "b"), (128, 100, 3.6, "b"), (92, 92, 3.4, "y"), (352, 98, 3.6, "y"))):  # reef fish
            q = ("#b87c1c", "#ffd44c", "#fff4b0") if col == "y" else ("#283c9c", "#4c8cf0", "#ffe060")
            way = 1 if sin(t + i * .37) > 0 else -1
            fish(p, x + 7 * math.sin(TAU * (t + i * .37) - TAU / 4) * -1, y + 2 * sin(t * 2 + i * .2), s, way, q, t, i * .4, .9)
        anemone(p, 150, 131, 20, 17, t, .2, ramp("7c3c58 b05c84 e890b4 ffd8e4"))
        for i in (0, 1):  # clownfish at home
            x, y, way = 148 + i * 9 + 3 * sin(t + i * .5), 115 + i * 5 + 1.5 * sin(t * 2 + i * .4), -1 if i else 1
            fish(p, x, y, 3.4, way, ("#c84c14", "#ff8c30", "#ffb45c"), t, i * .5, 1)
            p.line([(x + way, y - 1), (x + way, y + 1)], "#ffffff", 0, 1)
        self.clam(p, 206, 133, .5 + .5 * sin(t + .1))
        self.crab(p, 318 + 10 * sin(t), 141, t)
        cols = ramp("16381c 24582a 3e8238 7cb84c")
        for x, y, h, ph, w in ((14, 140, 122, .0, 1.0), (32, 143, 104, .35, 1.1), (50, 138, 74, .6, .9), (420, 141, 120, .5, 1.0), (400, 144, 108, .15, 1.1), (384, 139, 70, .8, .9)):
            kelp(p, x, y, h, t, ph, cols, 2.4 if x < 200 else -2.4, .75, w)
        gr, g = random.Random(8), ramp("1c4a2c 2c6c38 4c9448 88c464")
        for x, y in ((66, 146), (128, 141), (236, 147), (284, 141), (368, 147), (188, 148), (24, 147), (408, 148)):
            blades(p, x, y, 9, 15, t, x * .01, g, gr, .9, 8)

    def turtle(self, p, x, y, t):
        s, b = sin(t * 2), "#2c5c54"
        for dx, dy, k in ((14, 3, 1), (-15, 2, .6)):  # far flippers
            p.poly([(x + dx * .5, y + 2), (x + dx * 1.1, y + 4 - s * 5 * k), (x + dx * .9 - 5, y + 9 - s * 8 * k), (x + dx * .3, y + 5)], "#24504c", 0, .6)
        p.ell(x - 17, y - 8, x + 15, y + 8, "#1c3c34", 0, .8)
        p.ell(x - 16, y - 8, x + 14, y + 5, "#4c6a34", 0, .8)
        p.ell(x - 13, y - 8, x + 10, y + 1, "#7c9444", 0, .8)
        for a, bb in ((-10, -3), (-3, -5), (5, -4), (-6, 1), (2, 1), (9, 0), (-13, 1)):  # scutes
            p.line([(x + a - 3, y + bb), (x + a, y + bb - 3), (x + a + 3, y + bb)], "#2c4824", 0, .8)
            p.dot(x + a, y + bb - 1, "#b4c468", 0, .9)
        p.line([(x - 14, y + 6), (x + 12, y + 6)], "#d8cc94", 0, .8)
        p.ell(x + 14, y - 5, x + 23, y + 2, "#5c8464", 0, .8)
        p.line([(x + 15, y - 5), (x + 21, y - 5)], "#a4c48c", 0, .8)
        p.dot(x + 20, y - 3, "#0c1814", 0, .8)
        p.line([(x + 20, y), (x + 23, y)], b, 0, .8)
        p.poly([(x + 6, y + 3), (x + 13, y + 4), (x + 6, y + 13 + s * 6), (x - 4, y + 17 + s * 9), (x + 1, y + 9 + s * 2)], "#5c8464", 0, .8)
        p.line([(x + 13, y + 4), (x + 6, y + 13 + s * 6), (x - 4, y + 17 + s * 9)], "#a4c48c", 0, .8)
        p.poly([(x - 12, y + 4), (x - 17, y + 5), (x - 24, y + 8 - s * 3), (x - 16, y + 9)], "#5c8464", 0, .8)
        p.poly([(x - 16, y + 1), (x - 21, y + 2), (x - 16, y + 4)], b, 0, .8)

    def clam(self, p, x, y, k):
        """A giant clam breathing, its pearl lit when open."""
        g = 3 + 7 * smooth(.35, .9, k)
        shade(p, x, y + 1, 18, 4, .3)
        for i in range(-3, 4):  # the lid, behind
            p.poly([(x - 12, y - 6), (x + i * 4 - 3, y - 8 - g + abs(i) * 1.2), (x + i * 4 + 3, y - 8 - g + abs(i) * 1.2), (x + 12, y - 6)], "#a08c9c" if i % 2 else "#ccb8c0", 0, .9)
        p.poly([(x - 12, y - 5), (x - 11, y - 5 - g * .6), (x, y - 5 - g * .9), (x + 11, y - 5 - g * .6), (x + 12, y - 5)], "#3c1c4c", 0, .9)
        for i in range(-10, 11, 2):
            p.dot(x + i, y - 6 - g * .25 * (1 - abs(i) / 12) + (i // 2) % 2, "#5cc8d8" if i % 4 else "#2c70c0", .3, .9)
        if g > 5:
            p.ell(x - 2, y - 9, x + 2, y - 5, "#e8e0f0", .55, 1)
            p.dot(x - 1, y - 8, "#ffffff", 1, 1)
        for i in range(-3, 4):  # the cup in front, fluted
            p.poly([(x + i * 4 - 2, y - 6 + (i % 2)), (x + i * 4 + 2, y - 6 + (i % 2)), (x + i * 2.4 + 1, y + 1), (x + i * 2.4 - 1, y + 1)], "#e4d4cc" if i % 2 else "#b8a4ac", 0, .95)

    def crab(self, p, x, y, t):
        step = int(t * 16) % 2
        x = round(x)
        for s in (-1, 1):
            for i in range(3):
                p.line([(x + s * 3, y - 2), (x + s * (7 + i), y - 4 + i), (x + s * (8 + i), y + 1 - (step + i) % 2)], "#a83420", 0, 1)
            up = 2 * (sin(t * 2) > .2)
            p.line([(x + s * 4, y - 3), (x + s * 8, y - 6 - up)], "#d84c2c", 0, 1)
            p.ell(x + s * 9 - 2, y - 10 - up, x + s * 9 + 1, y - 6 - up, "#f0683c", 0, 1)
        p.ell(x - 5, y - 6, x + 5, y, "#d84c2c", 0, 1)
        p.line([(x - 3, y - 5), (x + 2, y - 5)], "#ff9c6c", 0, 1)
        for s in (-2, 2):
            p.line([(x + s, y - 6), (x + s, y - 8)], "#a83420", 0, 1)
            p.dot(x + s, y - 9, "#101418", 0, 1)

    def lights(self, t):
        k = smooth(.35, .9, .5 + .5 * sin(t + .1))
        return [(206, 125, 24, 16, (.9, .85, 1.0), .5 * k, .10 * k)]

    def post(self, d, t):
        self.motes(d, t, 60, ("#6cc4cc", "#d8fff4"))
        self.bubbles(d, t, 212, 122, 7, 14, 3)
        self.bubbles(d, t, 344, 106, 6, 16, 5)
        x = 318 + 10 * sin(t)  # the crab kicks up sand where it turns
        for q0 in (.25, .75):
            q = (t - q0) % 1
            if q < .22:
                for j in range(7):
                    d.point((x + (j - 3) * (1 + q * 14), 140 - q * 34 * ((j * .37) % 1) - 1), fill=c("#f0e0b4" if j % 2 else "#c8b484"))


class Lake(Water):
    """golden, murky water under lily pads: reed beds, a sunken log, a duck's feet, a frog and an old boot"""
    column = ("#e4f0a8", "#84ac58", "#3f7446", "#1d4030")
    light = "#fdffc8"
    sun, ceil, bed = .56, 44, 110
    ray_k, ray_n, net_k = .30, 11, .5
    amb = (.90, .94, .82)
    PADS = ((60, 24, 26, 5), (100, 33, 13, 2), (178, 21, 34, 7), (226, 34, 12, 2), (300, 23, 27, 6), (345, 32, 14, 3), (266, 38, 7, 1), (136, 38, 7, 1))

    def build(self, p):
        r = self.rng
        far = "#5a9050"
        crags(p, 21, "1c2c20 2c4028 40582e 587038", ridge(61, 108, (5, 9), (19, 5), (70, 2)), far, .72, .15)
        bk = ramp("2a2a1c 443e26 605634 80744a")
        for x, h, lean, w in ((112, 96, 14, 5), (322, 104, -10, 6), (262, 70, 8, 3)):  # drowned trees, far off
            im, d = _new(80, h)
            limb(d, 40, h, 40 + lean, 0, w, w * .6, bk, r, 3)
            for i in range(4):
                y = h * (.18 + .19 * i)
                limb(d, 40 + lean * (1 - y / h), y, 40 + lean * (1 - y / h) + (-1) ** i * r.uniform(14, 26), y - r.uniform(9, 20), 2.4, 1, bk, r)
            p.tree((hazed(im, "#5a9050", .66), 40), x, 116, .2)
        self.floor(p, "282212 383018 4c4022 62542c 7a6a3c", far="#4a7c48", k=.8, rip=.45, seed=9, grain=.35)
        for x, y, w, h, s in ((150, 128, 30, 14, 21), (352, 132, 38, 20, 22), (64, 133, 30, 15, 24)):
            shade(p, x, y, w * .7, 6, .5)
            p.tree((rock(w, h, s, "1e261c 323c2a 4c563a 6c744c 929866", 8, "34501e 507428 7ca03c", 6), w // 2), x, y, .8)
        self.log(p, r)
        self.boot(p, 116, 139)
        for i in range(46):  # leaves gone brown on the mud
            x, y = r.randint(16, V.w - 16), r.randint(118, 146)
            col = r.choice(("#8c6428", "#a87c30", "#6c4a20", "#7c7c34"))
            p.line([(x - 2, y), (x + 1, y)], col, 0, .9)
            p.dot(x, y - 1, col, 0, .9)
        for x, y in ((196, 142), (204, 144), (330, 143), (92, 145)):  # mussels
            shade(p, x, y + 1, 5, 2, .4)
            p.poly([(x - 4, y), (x - 2, y - 3), (x + 2, y - 3), (x + 4, y), (x, y + 1)], "#2c3440", 0, 1)
            p.line([(x - 2, y - 3), (x + 2, y - 3)], "#7c8c9c", 0, 1)

    def log(self, p, r):
        shade(p, 262, 134, 56, 7, .6)
        bk = ramp("20160e 3c281a 60422a 8a6440 b48c5c d4b080")
        im, d = _new(110, 44)
        limb(d, 6, 32, 96, 27, 13, 16, bk, r, 1)
        limb(d, 40, 27, 30, 6, 4, 1.5, bk, r, 2)   # a snag
        limb(d, 34, 14, 42, 5, 2, 1, bk, r)
        limb(d, 70, 25, 78, 12, 4, 2.5, bk, r)
        p.stamp(im, 210, 98, .9)
        x, y = 306, 125  # the sawn end: rings
        p.ell(x - 5, y - 8, x + 5, y + 8, "#38261a", 0, .9)
        p.ell(x - 4, y - 7, x + 4, y + 7, "#b08c58", 0, .9)
        p.ell(x - 3, y - 5, x + 3, y + 5, "#8c6a40", 0, .9)
        p.ell(x - 2, y - 3, x + 2, y + 3, "#b08c58", 0, .9)
        p.ell(x - 1, y - 1, x + 1, y + 1, "#6c4c2c", 0, .9)
        g = ramp("2c4a1c 44702a 6c9c38 98c44c")
        for i in range(86):  # moss on its back, hanging down
            xx = 217 + i
            y0 = 129 - 13 / 2 - (xx - 218) * .088
            k = int(2 + 4 * noise(5, xx * 3, 0, 60, 9))
            for j in range(k):
                p.dot(xx, y0 + j, g[max(0, 3 - j)] if r.random() < .8 else g[1], 0, .9)
        for a, b in ((246, 121), (251, 119), (284, 116)):  # bracket fungus
            p.ell(a - 3, b - 1, a + 3, b + 1, "#c88c3c", 0, .9)
            p.line([(a - 3, b - 1), (a + 2, b - 1)], "#f4d08c", 0, .9)

    def boot(self, p, x, y):
        shade(p, x, y + 1, 16, 4, .6)
        p.poly([(x - 9, y - 21), (x + 1, y - 19), (x + 1, y - 9), (x + 10, y - 6), (x + 12, y), (x - 10, y), (x - 9, y - 10)], "#4c3018", 0, .95)
        p.poly([(x - 8, y - 20), (x - 4, y - 19), (x - 5, y - 9), (x + 2, y - 3), (x - 9, y - 3)], "#7c5228", 0, .95)
        p.line([(x + 2, y - 8), (x + 9, y - 5)], "#94683a", 0, .95)
        p.line([(x - 10, y), (x + 12, y)], "#20140c", 0, .95)
        p.line([(x - 10, y - 1), (x + 12, y - 1)], "#94683a", 0, .95)
        p.ell(x - 9, y - 22, x + 1, y - 18, "#1c120c", 0, .8)
        for i in range(3):
            p.line([(x - 1, y - 15 + i * 3), (x + 2, y - 14 + i * 3)], "#d8bc84", 0, .95)

    def pads(self, p, t):
        for i, (x, y, rx, ry) in enumerate(self.PADS):
            x = x + 2.0 * sin(t + i * .3)
            tilt = .6 * sin(t + i * .41)
            p.ell(x - rx - 1, y - ry - 1, x + rx + 1, y + ry + 1, "#f4ffb0", .55, .3)   # light leaking round the edge
            p.ell(x - rx, y - ry, x + rx, y + ry, "#2c5c24", .10, .3)
            p.ell(x - rx * .82, y - ry * .8 + tilt * .4, x + rx * .82, y + ry * .62 + tilt * .4, "#468430", .22, .3)
            if rx > 9:
                for a in range(12):
                    b = TAU * a / 12 + .2
                    p.line([(x, y), (x + math.sin(b) * rx * .92, y + math.cos(b) * ry * .92)], "#7cb844" if a % 2 else "#2c5c24", .25, .3)
            p.poly([(x + rx * .1, y), (x + rx * .75, y + ry + 1), (x + rx * .98, y + ry * .55)], "#d8f09c", .5, .3)
            p.ell(x - 1, y - 1, x + 1, y + 1, "#1c4020", 0, .3)

    def stems(self, p, t):
        for i, (x, y, rx, ry) in enumerate(self.PADS):
            if rx < 8:
                continue
            foot, pts = x + (i * 37 % 23) - 11, []
            for j in range(15):
                k = j / 14
                q = 6 * math.sin(k * 5 + i) * k * (1 - k) * 3 + 2 * (1 - k) * sin(t + i * .3) + 1.4 * sin(t + k + i * .2) * k * (1 - k) * 4
                pts.append((x + (foot - x) * k + q, y + (124 - y) * k))
            far = rx < 16
            p.line(pts, "#4c7c3c" if far else "#2c5428", 0, .4 if far else .8, 1)
            if not far:
                p.line([(a + 1, b) for a, b in pts], "#8cb84c", 0, .8, 1)

    def dyn(self, p, t):
        rnd = random.Random(5)
        for x in list(range(66, 104, 6)) + list(range(330, 372, 6)):  # reeds behind, in the haze
            h = rnd.randint(86, 110)
            q = 1.5 * sin(t + x * .05)
            p.line([(x, 118), (x + q * .5, 118 - h * .5), (x + q * 2 + 2, 118 - h)], "#4c7c40", 0, .3, 1)
            p.line([(x + q * .4, 80), (x + 5 + q, 60)], "#588a46", 0, .3, 1)
        self.stems(p, t)
        self.pads(p, t)
        self.duck(p, 238 + 5 * sin(t), 24, t)
        # minnows in a loose stream
        for lane in range(5):
            y0, off = 62 + lane * 6, rnd.uniform(0, 30)
            path = [(360 - off - i * 30, y0 + 5 * math.sin(i * .7 + lane) + rnd.uniform(-2, 2)) for i in range(11)]
            for i, (x, y, way) in enumerate(conga(path, t)):
                if 0 < i < 9:
                    fl = sin(t * 2 + i * .2 + lane * .1) > .75
                    fish(p, x, y, 2, way, ("#4c6c34", "#f8ffc4" if fl else "#a4b85c", "#dce89c"), t, i * .3, .6, .4 if fl else 0)
        self.frog(p, 172 + 8 * sin(t), 76 + 5 * sin(t + .25), t)
        # two lily buds on their way up
        for x, y, ph in ((214, 58, .2), (330, 66, .6)):
            q = 2.5 * sin(t + ph)
            p.line([(x + 7, 124), (x + 2 + q * .4, 96), (x + q, y)], "#3c6c2c", 0, .7, 1)
            p.poly([(x + q - 3, y + 1), (x + q - 2, y - 5), (x + q, y - 9), (x + q + 2, y - 5), (x + q + 3, y + 1)], "#e078a4", .1, .9)
            p.line([(x + q - 1, y), (x + q, y - 8)], "#ffd0e0", .2, .9)
            p.line([(x + q - 3, y + 1), (x + q - 2, y - 2)], "#5c9438", 0, .9)
            p.line([(x + q + 3, y + 1), (x + q + 2, y - 2)], "#5c9438", 0, .9)
        # someone lives in the boot
        k = smooth(.1, .8, sin(t + .1))
        if k > 0:
            fish(p, 112, 119 - 5 * k, 3.2, -1, ("#8c5c20", "#e8a43c", "#ffe08c"), t, 0, .9)
        self.newt(p, 268 + 3 * sin(t), 115, t)
        # reed beds in front
        rnd = random.Random(12)
        g = ramp("1c3416 2e5020 4c7a2c 7caa3c b4d058")
        for x in [6 + i * 6.5 for i in range(9)] + [V.w - 62 + i * 6.5 for i in range(9)]:
            x += rnd.uniform(-2, 2)
            h, q, lean = rnd.uniform(104, 150), 2.2 * sin(t + x * .03), rnd.uniform(-5, 5)
            y = rnd.randint(136, 148)
            pts = [(x + (lean + q) * k * k, y - h * k) for k in (0, .25, .5, .75, 1)]
            k = rnd.random() < .5
            p.line(pts, g[1 if k else 2], 0, .8, 2)
            p.line(pts, g[3 if k else 4], 0, .8, 1)
            for j in range(3):  # nodes and leaves
                u = .22 + j * .22 + rnd.uniform(-.05, .05)
                a, b = x + (lean + q) * u * u, y - h * u
                p.line([(a, b), (a + 1, b)], g[0], 0, .8)
                s, ln, col = rnd.choice((-1, 1)), rnd.uniform(16, 30), g[rnd.choice((2, 3))]
                arc = [(a + s * ln * .62 * v ** 1.5 + q * .6 * v, b - ln * (1.25 * v - .55 * v * v)) for v in (0, .2, .4, .6, .8, 1)]  # a long leaf, bowing over
                p.line(arc, col, 0, .8, 1)
                p.line([(e + 1, f) for e, f in arc[:4]], g[1], 0, .8, 1)
        for x, y, n in ((78, 146, 3), (156, 147, 4), (206, 148, 2), (330, 147, 3), (364, 145, 3)):  # milfoil: feathery plumes
            for i in range(n):
                h = rnd.uniform(18, 34)
                q, x0 = sin(t + x * .02 + i * .1), x + (i - n / 2) * 9
                for j in range(0, int(h)):
                    k = j / h
                    a, b = x0 + q * 4 * k * k + 1.2 * math.sin(j * .3 + i), y - j
                    p.dot(a, b, g[1], 0, .9)
                    if j % 3 == 0:
                        w = 3.4 * (1 - k) ** .6 + .6
                        p.line([(a - w, b - 2), (a - 1, b)], g[2], 0, .9, 1)
                        p.line([(a + 1, b), (a + w, b - 2)], g[4 if k > .7 else 3], 0, .9, 1)

    def duck(self, p, x, y, t):
        """A duck from below: her keel in a ring of light, feet paddling by turns."""
        for r in (0, 1):
            q = (t * 2 + r * .5) % 1
            ring(p, x, y - 1, 22 + 14 * q, 5 + 3 * q, mixc("#fbffd0", "#a4c868", q), .30 * (1 - q), .3)
        p.ell(x - 19, y - 9, x + 14, y + 4, "#5c4a34", 0, .4)
        p.ell(x - 18, y - 9, x + 13, y + 3, "#94805c", 0, .5)
        p.ell(x - 12, y - 6, x + 12, y + 3, "#c8b68c", 0, .5)
        p.ell(x + 4, y - 8, x + 15, y + 3, "#84502c", 0, .5)
        p.poly([(x - 16, y - 5), (x - 27, y - 8), (x - 25, y - 3), (x - 16, y + 1)], "#3c3428", 0, .4)
        p.line([(x - 25, y - 3), (x - 17, y + 1)], "#f0ecd0", 0, .5)
        for i, s in enumerate((0, .5)):
            a = sin(t * 2 + s)
            fx, fy = x - 7 + i * 5 + a * 6, y + 12 - abs(a) * 2
            p.line([(x - 6 + i * 3, y + 3), (fx, fy)], "#d87c20", 0, .8, 1)
            w = 4 if a < 0 else 2
            p.poly([(fx, fy - 1), (fx - 5, fy + w), (fx, fy + w - 1), (fx + 2, fy + w)], "#ff9c30", 0, .9)
        k = 1.5 * sin(t * 2 + .1)  # her head under, looking for weed
        hx, hy = x + 17 + k * .6, y + 15 + k
        p.line([(x + 10, y - 1), (x + 15, y + 5), (hx - 1, hy - 3)], "#1c4c38", 0, .8, 4)
        p.line([(x + 11, y + 3), (x + 14, y + 6)], "#f4f4e0", 0, .9, 2)
        p.ell(hx - 4, hy - 4, hx + 3, hy + 3, "#1c5c40", 0, .9)
        p.line([(hx - 3, hy - 3), (hx, hy - 3)], "#54b078", 0, .9)
        p.poly([(hx + 1, hy), (hx + 4, hy + 5), (hx + 2, hy + 7), (hx - 1, hy + 3)], "#f0c038", 0, .9)
        p.dot(hx + 1, hy - 1, "#08100c", 0, 1)

    def frog(self, p, x, y, t):
        """Kick and glide."""
        k = max(0, sin(t * 2))
        g, hi, dk = "#6cac38", "#b8e868", "#2c5a20"
        for sg, col, edge in ((-1, "#447c2c", dk), (1, g, dk)):  # the far leg, then the near one: folded, or straight out behind
            hip, knee = (x - 6, y + 1 + sg), (x - 10 - 5 * k, y - 4 + 5 * k + sg * 2 + (1 - k) * 9 * (sg > 0))
            foot = (x - 14 - 11 * k, y + 5 - 2 * k + sg * 2)
            p.line([hip, knee], edge, 0, .9, 4)
            p.line([hip, knee], col, 0, .9, 3)
            p.line([knee, foot], col, 0, .9, 2)
            fx, fy = foot
            p.poly([(fx, fy), (fx - 6, fy - 3), (fx - 5, fy - 1), (fx - 8, fy), (fx - 5, fy + 1), (fx - 6, fy + 3)], hi if sg > 0 else col, 0, .9)
        hx = x + 8 - 7 * k
        p.line([(x + 3, y + 2), (hx, y + 7)], g, 0, .9, 2)
        p.line([(hx, y + 7), (hx + 3, y + 8)], hi, 0, .9, 1)
        p.poly([(x - 10, y), (x - 6, y - 5), (x + 2, y - 6), (x + 9, y - 3), (x + 11, y), (x + 7, y + 4), (x - 4, y + 5)], dk, 0, .9)
        p.poly([(x - 9, y), (x - 5, y - 4), (x + 2, y - 5), (x + 8, y - 2), (x + 10, y), (x + 5, y + 2), (x - 5, y + 3)], g, 0, .9)
        p.line([(x - 4, y + 4), (x + 7, y + 3)], "#e8f4b0", 0, .9)
        p.line([(x - 5, y - 4), (x + 3, y - 5)], hi, 0, .9)
        p.ell(x + 4, y - 8, x + 7, y - 5, hi, 0, .9)
        p.dot(x + 6, y - 6, "#101808", 0, 1)
        p.line([(x + 7, y), (x + 10, y)], dk, 0, .9)
        for a, b in ((-5, -1), (-2, -2), (1, 0), (-7, 1)):
            p.dot(x + a, y + b, dk, 0, .9)

    def newt(self, p, x, y, t):
        pts = [(x + 10 - i * 2.4, y + 1.5 * math.sin(i * .8 - TAU * t * 2) * (i / 9) - i * .12) for i in range(10)]
        p.line(pts, "#7c4418", 0, .9, 2)
        p.line(pts, "#f08830", 0, .9, 1)
        p.ell(x + 9, y - 2, x + 13, y + 1, "#c06420", 0, .9)
        p.dot(x + 12, y - 1, "#101008", 0, .9)

    def air(self, rgb, L, t):
        """Silt hanging in slow clouds."""
        n = flow(17, t, 40, 0, 12, 26)
        k = smooth(.44, .80, n) * smooth(30, 110, V.Y) * .22
        return rgb * (1 - k[..., None]) + arr("#9cb45c") * k[..., None]

    def post(self, d, t):
        self.motes(d, t, 170, ("#b4c474", "#fbffc4"), sway=8)
        self.bubbles(d, t, 190, 132, 6, 20, 4, "#e4f4b4")
        self.bubbles(d, t, 116, 116, 3, 40, 7, "#e4f4b4", 1)


class River(Water):
    """clear, quick water: a fall plunging in, weed streaming, an otter, a crayfish, leaves riding the current"""
    column = ("#dcf8f0", "#6cbcbc", "#33828c", "#1c5462")
    light = "#ffffff"
    sun, ceil, bed = .60, 40, 106
    ray_k, ray_n, net_k = .34, 13, .9
    run = 2

    def build(self, p):
        r = self.rng
        far = "#4a9ca4"
        crags(p, 31, "28343a 3c4a50 56666a 748486 98a69e", ridge(71, 96, (6, 18), (19, 8), (64, 3)), far, .74, .2)
        crags(p, 32, "28343a 3c4a50 56666a 748486 98a69e", ridge(77, 108, (7, 10), (23, 6), (80, 2)), "#3c8c96", .55, .3)
        self.floor(p, "4c4c42 646254 807c68 a09a80 c0b898", far="#3c8c96", k=.8, rip=.2, seed=14)
        kinds = [ramp(s) for s in ("4a4a46 6c6a62 928e80 bcb6a0", "3c444a 566268 7c8a8e a8b4b0", "5c4636 806450 a88a6c d0b492", "4c5444 6c7660 909a7c b8c09c", "6c625c 94887c bcb0a0 e4dcc8")]
        for i in range(640):  # cobbles, small and hazy far off, big in front
            k = (i / 640) ** 1.5
            y = self.bed + 2 + k * 44
            x, w = r.uniform(0, V.w), (1.2 + 5.6 * k) * r.uniform(.6, 1.35)
            col = [mixc(q, "#3c8c96", max(0, .62 - k * 1.5)) for q in r.choice(kinds)]
            h = w * .52
            p.ell(x - w - 1, y - h + 1, x + w + 1, y + h + 1, mixc("#22282a", "#3c8c96", max(0, .5 - k * 1.3)), 0, .9)
            p.ell(x - w, y - h, x + w, y + h, col[1], 0, 1)
            if w > 2:
                p.ell(x - w * .8, y - h, x + w * .5, y + h * .3, col[2], 0, 1)
                p.line([(x - w * .4, y - h), (x + w * .2, y - h)], col[3], 0, 1)
        moss = "2c5220 4a7c2c 7cb03c"
        for x, y, w, h, s in ((122, 134, 62, 38, 41), (166, 137, 26, 14, 36), (298, 135, 72, 42, 35), (252, 139, 24, 12, 38), (376, 136, 44, 30, 39)):
            shade(p, x, y, w * .72, 8, .6)
            p.tree((rock(w, h, s, "20282e 323e46 4c5a60 6c7c80 98a8a4 c8d4c8", 9, moss, 5), w // 2), x, y, .9)
        # an old willow's roots reach in from the bank
        bk = ramp("2a1c12 44301e 64482e 8a6844 b08c60")
        im, d = _new(130, 104)
        for a, b, e, f, w, bend in ((128, 0, 64, 62, 11, 12), (130, 14, 88, 100, 9, -8), (118, 0, 30, 34, 6, 9), (92, 34, 58, 92, 4, 6), (70, 52, 38, 74, 3, 5), (54, 24, 26, 62, 2.4, -4), (104, 60, 110, 103, 5, 5)):
            limb(d, a, b, e, f, w, 1.2, bk, r, bend)
        p.stamp(im, V.w - 130, 6, .8)
        for i in range(40):  # root hairs
            x = V.w - r.uniform(14, 96)
            y = 14 + r.uniform(0, 40)
            p.line([(x, y), (x - r.uniform(0, 3), y + r.uniform(5, 14))], "#7c5c3c", 0, .7)

    def weed(self, p, x, y, n, ln, t, ph, lit=.9, bloom=True):
        """Water crowfoot, combed downstream by the current."""
        g = ramp("1c4420 2e6a2c 54983a 94cc54")
        for i in range(n):
            l, up = ln * (1 - .10 * (i % 4)), .30 + .16 * i / n
            pts = []
            for j in range(9):
                k = j / 8
                fl = math.sin(TAU * (t * 2 + ph) - k * 5.5 + i * .5) * 3.2 * k
                pts.append((x + i * 1.6 + l * k, y - i * .6 - l * up * (1 - (1 - k) ** 2) + fl))
            p.line(pts, g[i % 3], 0, lit, 2 if i % 2 else 1)
            for j in range(2, 9):
                a, b = pts[j]
                p.line([(a, b), (a + 4, b - 2)], g[2 + (i + j) % 2], 0, lit, 1)
            if bloom and i % 3 == 0:
                a, b = pts[8]
                p.ell(a - 1, b - 2, a + 1, b, "#ffffff", .15, 1)
                p.dot(a, b - 1, "#ffd84c", .2, 1)

    def dyn(self, p, t):
        self.weed(p, 138, 106, 5, 40, t, .2)
        self.weed(p, 304, 104, 6, 46, t, .6)
        for i, (x, y, n, ln) in enumerate(((26, 143, 7, 52), (70, 146, 5, 38), (236, 145, 6, 44), (330, 145, 6, 44), (372, 147, 5, 36))):
            self.weed(p, x, y, n, ln, t, i * .37)
        self.otter(p, 226 + 6 * sin(t), 66 + 4 * sin(t + .3), t)
        # fry holding their place in the slack water behind the boulder
        for i in range(16):
            a = i * 2.4
            x, y = 200 + 26 * math.sin(a) + 3 * sin(t + i * .21), 106 + 9 * math.cos(a * 1.3) + 1.5 * sin(t * 2 + i * .17)
            fl = sin(t * 2 + i * .23) > .8
            fish(p, x, y, 2, -1, ("#2c5c60", "#ffffff" if fl else "#a8d0c8", "#e4f4ec"), t, i * .3, .7, .4 if fl else 0)
        self.crayfish(p, 212 + 3 * sin(t), 139, t)
        # leaves riding downstream
        for lane, (y0, gap, col, hi) in enumerate(((24, 62, "#d8842c", "#ffc860"), (34, 74, "#c04c24", "#ff9450"), (52, 96, "#c8a430", "#fff090"), (84, 108, "#a85c24", "#f0a050"))):
            pts = [(-60 + gap * i + lane * 17, y0 + 5 * math.sin(i * 1.3 + lane)) for i in range(int(560 / gap) + 1)]
            for i, (x, y, _) in enumerate(conga(pts, t)):
                a = 1.1 * math.sin(TAU * (t + i * .31 + lane * .2)) + i * 1.7 + lane  # rocking as it goes
                u, v = math.cos(a), math.sin(a) * .8
                p.poly([(x - 4 * u, y - 4 * v), (x - .5 * u - 2 * v, y - .5 * v + 2 * u), (x + 4 * u, y + 4 * v), (x - .5 * u + 2 * v, y - .5 * v - 2 * u)], col, .05, .9)
                p.line([(x - 6 * u, y - 6 * v), (x + 3 * u, y + 3 * v)], hi, .1, .9)

    def otter(self, p, x, y, t):
        """Nose down after a fish, body and tail rolling behind."""
        pts = []
        for i in range(41):
            k = i / 40
            pts.append((x + 20 - 66 * k, y + 9 - 26 * k + 12 * k * k + 4.2 * k * math.sin(TAU * t * 2 - k * 5)))
        bk, md, hi, be = "#38241a", "#644230", "#9c7250", "#d0ac80"
        def rad(k):
            return 4.2 + 2.4 * math.sin(min(1, k * 1.9) * math.pi) if k < .53 else max(.8, 4.2 * (1 - (k - .53) / .47) ** .8)
        s = sin(t * 2)
        for j, sg in ((20, .7), (8, 1)):  # paws
            a, b = pts[j]
            p.line([(a, b + 4), (a - 4 - 3 * s * sg, b + 10 + 2 * s * sg)], bk, 0, .9, 3)
            p.line([(a - 4 - 3 * s * sg, b + 10 + 2 * s * sg), (a - 7 - 3 * s * sg, b + 11 + 2 * s * sg)], md, 0, .9, 2)
        for q, col, o in ((1.0, bk, 0), (.84, md, -.6), (.5, hi, -2.0)):
            for i, (a, b) in enumerate(pts[::-1]):
                rr = rad(1 - i / 40) * q
                if q < .6 and (i % 4 == 0 or i < 18):
                    continue
                p.ell(a - rr, b - rr + o, a + rr, b + rr + o, col, 0, .9)
        for i in range(2, 18):
            a, b = pts[i]
            p.ell(a - 1.5, b + rad(i / 40) - 2.4, a + 1.5, b + rad(i / 40) - .8, be, 0, .9)
        a, b = pts[0]
        p.ell(a - 5, b - 6, a + 6, b + 4, bk, 0, .9)
        p.ell(a - 4, b - 5, a + 5, b + 3, md, 0, .9)
        p.ell(a + 1, b - 1, a + 8, b + 4, be, 0, .9)
        p.line([(a - 2, b - 5), (a + 3, b - 4)], hi, 0, .9)
        p.ell(a + 6, b - 1, a + 8, b + 1, "#1c1210", 0, .9)
        p.line([(a + 4, b + 3), (a + 7, b + 3)], bk, 0, .9)
        p.ell(a + 2, b - 3, a + 3, b - 2, "#0c0808", 0, 1)
        p.dot(a + 2, b - 3, "#ffffff", 0, 1)
        p.ell(a - 4, b - 6, a - 2, b - 4, md, 0, .9)

    def crayfish(self, p, x, y, t):
        x, r, hi = round(x), "#a03c24", "#e87c4c"
        shade(p, x, y + 1, 14, 3, .4)
        s = int(t * 12) % 2
        for i in range(4):
            p.line([(x - 2 + i * 2, y - 3), (x - 4 + i * 3, y + 1 - (i + s) % 2)], "#702818", 0, 1)
        for i in range(5):
            p.ell(x - 12 + i * 2.4, y - 5 - i * .2, x - 8 + i * 2.4, y - 1, hi if i % 2 else r, 0, 1)
        p.poly([(x - 12, y - 4), (x - 17, y - 6), (x - 17, y), (x - 12, y - 2)], r, 0, 1)
        p.ell(x - 3, y - 7, x + 8, y - 1, r, 0, 1)
        p.line([(x - 1, y - 6), (x + 5, y - 6)], hi, 0, 1)
        up = 1.5 * sin(t * 2)
        for dy, k in ((0, 1), (3, -1)):
            p.line([(x + 6, y - 4 + dy * .5), (x + 11, y - 7 + dy + up * k)], r, 0, 1, 1)
            p.ell(x + 11, y - 10 + dy + up * k, x + 16, y - 6 + dy + up * k, hi, 0, 1)
            p.line([(x + 14, y - 8 + dy + up * k), (x + 17, y - 8 + dy + up * k)], "#4c1810", 0, 1)
        p.line([(x + 7, y - 6), (x + 14, y - 14 + up), (x + 20, y - 16 + up)], hi, 0, 1)
        p.dot(x + 6, y - 7, "#100c0c", 0, 1)

    def air(self, rgb, L, t):
        """The fall's plume, and the current's long pale threads."""
        lean = 62 + (V.Y * .34)
        w = 25 + V.Y * .16
        q = np.clip(1 - np.abs(V.X - lean) / w, 0, 1)
        n = flow(23, t, 14, 150, 60, 13)
        k = smooth(.30, .62, n * .75 + q * .42 - V.Y / V.h * .26) * smooth(0, .35, q) * np.clip(1.25 - V.Y / 104, 0, 1)
        up = np.clip((n - np.roll(n, -2, 0)) * 6 + .62, .35, 1)
        rgb = rgb * (1 - k[..., None] * .92) + arr("#f4ffff") * (k * .92 * up)[..., None] + arr("#7cc4cc") * (k * .92 * (1 - up))[..., None]
        s = flow(29, t, 260, 0, 7, 3.2, 2)
        k = smooth(.60, .80, s) * (.20 + .12 * smooth(40, 0, V.Y)) * (V.Y < 128)
        return rgb + arr("#e4fffc") * k[..., None]

    def post(self, d, t):
        r = random.Random(31)
        for i in range(90):  # bubbles torn out of the plume, carried off downstream
            q = (t + r.random()) % 1
            x0, y0 = 64 + r.uniform(-14, 34), r.uniform(26, 100)
            x, y = x0 + q * r.uniform(40, 130), y0 - q * r.uniform(4, 30) + 2 * sin(q * 2 + i)
            if r.random() < 1 - q:
                if i % 6 == 0:
                    d.ellipse((x - 1, y - 1, x + 1, y + 1), outline=(214, 246, 246))
                else:
                    d.point((x, y), fill=(236, 255, 252) if i % 2 else (176, 224, 224))
        self.motes(d, t, 30, ("#8cccc8", "#ffffff"))
        self.bubbles(d, t, 216, 58, 7, 22, 4, "#e8ffff", 2, 24)


class Open(Water):
    """the open water while no spot is worked: a whale and her calf, a ball of fish, a rowing boat overhead, a lost chest"""
    column = ("#b4dcec", "#4c8cb0", "#2a5f84", "#173c58")
    light = "#f0fcff"
    sun, ceil, bed = .58, 42, 110
    ray_k, net_k = .36, .8
    WHALE, CALF, BALL, BOAT = (128, 66, 1.0), (196, 84, .42), (318, 74, 34, 20), (238, 24)
    CHEST, ROCKS = (112, 137), ((52, 133, 44, 24, 1), (184, 131, 30, 14, 2), (286, 134, 54, 28, 6), (330, 137, 24, 12, 4), (396, 134, 42, 22, 9))

    def build(self, p):
        r, w = self.rng, V.w
        far = "#3a789c"
        base = self.bed
        crags(p, 41, "1a2834 2a3c4a 40566a 5c7488", ridge(81, base - 5, (4, 12), (15, 6), (60, 2)), far, .74, .15)
        crags(p, 42, "1a2834 2a3c4a 40566a 5c7488", ridge(87, base + 4, (6, 9), (23, 5), (70, 2)), "#2c6488", .58, .25)
        self.floor(p, "3a4c56 54686e 72868a 94a6a2 b8c8bc", far="#2f688c", k=.8, seed=6)
        for x, y, rw, rh, s in self.ROCKS:
            shade(p, x, y, rw * .72, 7, .5)
            p.tree((rock(rw, rh, s, "18222e 283640 3e505c 5a6e78 829696 b0c0b4", 8, "20483c 38705a 60a07c", 3), rw // 2), x, y, .85)
        for x, y, q in ((150, 141, 5), (252, 143, 4), (356, 140, 5)):
            if x < w - 10:
                shade(p, x, y + 1, q + 2, 3, .4)
                starfish(p, x, self.foot(y), q, "#a85c50", "#e09c80", 1, q * .3)
        for i in range(int(40 * w / 432)):  # pebbles
            x, y = r.uniform(12, w - 12), self.foot(r.uniform(116, 146))
            p.line([(x - 1, y), (x + 1, y)], "#46565c", 0, 1)
            p.dot(x, y - 1, "#a4b4ae", 0, 1)
        self.chest(p, *self.CHEST)

    def foot(self, y):
        """A bed height given for the wide view, in this one."""
        return y - 110 + self.bed if V.h == 150 else self.bed + (y - 110) * 1.15

    def chest(self, p, x, y):
        """Half sunk in the silt, its lid sprung, gold still in it."""
        shade(p, x, y + 1, 24, 5, .6)
        p.poly([(x - 15, y - 13), (x - 13, y - 24), (x - 9, y - 28), (x + 10, y - 26), (x + 15, y - 21), (x + 16, y - 11)], "#2c1c14", 0, .9)  # the lid, open
        p.poly([(x - 13, y - 14), (x - 11, y - 23), (x - 8, y - 26), (x + 9, y - 24), (x + 13, y - 20), (x + 14, y - 12)], "#4a3020", 0, .9)
        for a in (-9, 9):
            p.line([(x + a - 2, y - 13), (x + a - 1, y - 25)], "#8c7440", 0, .9, 1)
        for i in range(30):  # coins, heaped
            a = (i * 7 % 27) - 13
            b = 13 + max(0, 5 - abs(a) * .42) * ((i * 5 % 7) / 7)
            p.line([(x + a - 1, y - b), (x + a + 1, y - b)], ("#a87820", "#e8b838", "#ffe480")[i % 3], .10 * (i % 3), 1)
        p.poly([(x - 16, y - 12), (x + 17, y - 10), (x + 16, y + 1), (x - 14, y)], "#2c1c14", 0, 1)
        for i in range(3):
            p.poly([(x - 15, y - 11 + i * 4), (x + 16, y - 9 + i * 4), (x + 16, y - 6 + i * 4), (x - 15, y - 8 + i * 4)], ("#7c5434", "#68442a", "#543622")[i], 0, 1)
            p.line([(x - 15, y - 11 + i * 4), (x + 16, y - 9 + i * 4)], "#9c7048", 0, 1)
        for a in (-13, 12):
            p.line([(x + a, y - 11), (x + a, y)], "#a08848", 0, 1, 2)
        p.rect(x - 2, y - 10, x + 3, y - 5, "#c8a850", 0, 1)
        p.rect(x, y - 8, x + 1, y - 7, "#20180c", 0, 1)
        p.poly([(x - 17, y + 2), (x - 12, y - 3), (x - 3, y - 1), (x + 8, y - 2), (x + 18, y + 2)], "#72868a", 0, 1)  # silt drifted up its side
        p.line([(x - 13, y - 2), (x - 3, y - 1), (x + 8, y - 2)], "#a4b6b0", 0, 1)
        for a, b in ((22, 1), (26, -2), (-21, 1)):  # spilled
            p.line([(x + a - 1, y + b), (x + a + 1, y + b)], "#e8b838", .1, 1)

    def whale(self, p, x, y, k, t, ph, far):
        """Far off in the blue: a long back, a pale grooved throat, flukes beating slowly."""
        def m(col, q):
            return mixc(col, far, q)
        b = sin(t + ph)
        body, back, belly = m("#183448", .52), m("#0c2436", .46), m("#9cb4bc", .62)
        n = 46
        up, dn, mid = [], [], []
        for i in range(n + 1):  # head at the right
            u = i / n
            th = 13.5 * k * (math.sin(min(1, u * 1.28 + .02) * math.pi * .5) ** .8 if u < .72 else math.sqrt(max(0, 1 - ((u - .72) / .28) ** 2)) * 1.0)
            cy = y + 6 * k * (1 - u) ** 2 * b - 2 * k * math.sin(u * math.pi)
            xx = x + (u - .5) * 104 * k
            up.append((xx, cy - th * .86))
            dn.append((xx, cy + th))
            mid.append((xx, cy + th * .18))
        p.poly(up + dn[::-1], body, 0, .28)
        p.poly(up + [(a, c_ - 4 * k) for a, c_ in mid[::-1]], back, 0, .28)
        pale = [(a, d_ - (d_ - c_) * min(1, (j - 12) / 14) ** .7) for j, ((a, c_), (_, d_)) in enumerate(zip(mid, dn)) if j >= 12]
        p.poly(pale + dn[12:][::-1], belly, 0, .28)
        for j in range(1, 6):  # throat grooves
            q = j / 6
            p.line([(a, c_ + (d_ - c_) * q) for (a, c_), (_, d_) in list(zip(mid, dn))[24 + j:44 - j // 2]], body, 0, .28)
        p.line(up[8:42], m("#7ca4b8", .5), 0, .4)
        a, c_ = up[0][0], (up[0][1] + dn[0][1]) / 2  # the flukes
        f = 7 * k * b
        for s in (-1, 1):
            p.poly([(a + 4 * k, c_), (a - 7 * k, c_ + s * 3 * k + f * .5), (a - 17 * k, c_ + s * 9 * k + f), (a - 12 * k, c_ + s * 1.5 * k + f * .7)], back if s < 0 else body, 0, .28)
        a, c_ = mid[31][0], dn[31][1] - 3 * k  # the long flipper
        p.poly([(a, c_ - 2 * k), (a + 7 * k, c_), (a - 6 * k, c_ + (15 + 4 * b) * k), (a - 14 * k, c_ + (19 + 5 * b) * k), (a - 8 * k, c_ + 8 * k)], back, 0, .28)
        p.line([(a + 6 * k, c_ + 1), (a - 6 * k, c_ + (15 + 4 * b) * k)], m("#7ca4b8", .5), 0, .3)
        a, c_ = up[16]
        p.poly([(a, c_ + 1), (a - 6 * k, c_ - 5 * k), (a - 7 * k, c_ + 1)], back, 0, .28)
        a, c_ = mid[40]
        p.dot(a, c_ - 1, m("#dcecf0", .3), 0, .3)

    def boat(self, p, x, y, t):
        """A rowing boat from below: lapped planks, the keel, two oars at rest, a line going down."""
        y, tilt = y + 1.2 * sin(t), 1.0 * sin(t + .2)
        for r in (0, 1):
            q = (t + r * .5) % 1
            ring(p, x + 2, y - 5, 42 + 14 * q, 7 + 4 * q, mixc("#e4f8ff", "#7cb4d0", q), .30 * (1 - q), .3)
        for s in (-1, 1):  # oars trailing
            p.line([(x + s * 8 - 10, y), (x + s * 8 - 30, y + 9 + s * tilt)], "#6c4c34", 0, .5, 1)
            p.poly([(x + s * 8 - 29, y + 8 + s * tilt), (x + s * 8 - 40, y + 11 + s * tilt), (x + s * 8 - 38, y + 14 + s * tilt), (x + s * 8 - 28, y + 10 + s * tilt)], "#9c7450", 0, .6)
        hull = [(x - 36, y - 7 - tilt), (x - 30, y + 2), (x - 14, y + 8), (x + 8, y + 9), (x + 28, y + 4 + tilt), (x + 41, y - 7 + tilt)]
        p.poly(hull, "#24180f", 0, .5)
        for i, col in enumerate(("#3c2a1c", "#54392a", "#3c2a1c", "#6a4a32", "#4a3222")):
            k = 1 - i * .19
            p.poly([(x + (a - x) * (.97 - i * .02), y - 7 + (b - y + 7) * k) for a, b in hull], col, 0, .6)
            p.line([(x + (a - x) * (.97 - i * .02), y - 7 + (b - y + 7) * k) for a, b in hull], "#86603e" if i % 2 else "#24180f", 0, .6)
        p.line([(x - 24, y + 5), (x + 4, y + 10), (x + 25, y + 6 + tilt)], "#9c7450", 0, .7, 1)
        # the line, the hook and its worm; a small fish thinks about it
        lx, ly = x + 30 + 1.5 * sin(t + .1), y + 62 + 2 * sin(t + .15)
        p.line([(x + 38, y - 6), (x + 34 + sin(t), y + 28), (lx, ly - 5)], "#d8ecf0", .15, .8, 1)
        p.ell(lx - 1, ly - 8, lx + 1, ly - 6, "#5c6870", 0, 1)
        p.line([(lx, ly - 5), (lx, ly), (lx - 1, ly + 2), (lx - 3, ly + 2), (lx - 4, ly)], "#e4ecf0", .1, 1, 1)
        w = 1.5 * sin(t * 4)
        p.line([(lx - 5, ly - 1), (lx - 3, ly + 2), (lx - 2, ly + 5), (lx - 3 + w, ly + 8)], "#e07c70", .1, 1, 1)
        k = .5 + .5 * sin(t)
        fish(p, lx - 15 - 9 * k, ly + 4 + 1.5 * sin(t * 2), 5, 1, ("#2c5a78", "#7cb4c8", "#dcf0f0"), t * 1, 0, .9)

    def dyn(self, p, t):
        x, y, k = self.WHALE
        self.whale(p, x + 5 * sin(t), y + 2 * sin(t + .2), k, t, 0, "#3f80a4")
        x, y, k = self.CALF
        self.whale(p, x + 6 * sin(t + .1), y + 2 * sin(t + .4), k, t * 1, .35, "#3a789c")
        cx, cy, rx, ry = self.BALL  # a ball of small fish, turning
        r = random.Random(3)
        n = int(150 * rx * ry / 680)
        fs = []
        for i in range(n):
            a0, lat, rr = r.uniform(0, TAU), r.uniform(-1, 1), r.uniform(.55, 1)
            a = a0 + TAU * t
            w = math.sqrt(1 - lat * lat) * rr
            fs.append((math.sin(a), cx + math.cos(a) * w * rx, cy + lat * ry * rr + 2.5 * math.sin(a) * w + 1.5 * sin(t), -math.sin(a)))
        for z, x, y, way in sorted(fs):
            hot = z > .2 and abs(math.sin(x * .19 + y * .31 - TAU * t * 2)) > .93
            col = mixc("#9cccdc", "#3a789c", .80 - .32 * (z + 1))
            fish(p, x, y, 2, 1 if way * -1 < 0 else -1, (mixc("#24506c", "#3a789c", .5 - .25 * z), "#ffffff" if hot else col, "#d0ecf4"), t, x * .1, .3 + .2 * z, .5 if hot else 0)
        self.boat(p, *self.BOAT, t)
        rnd, g = random.Random(8), ramp("1c4438 2c6450 4c8c68 80bc88")
        n = 17 if V.w > 200 else 8
        for i in range(n):  # seagrass
            x, y = V.w * (i + rnd.uniform(.2, .8)) / n, rnd.uniform(118, 148)
            if abs(x - self.CHEST[0]) < 27:
                x += 54 if x > self.CHEST[0] else -30
            blades(p, x, self.foot(y), rnd.randint(6, 10), rnd.uniform(12, 30) * (.6 + (y - 110) / 60), t, x * .012, g, rnd, .85, 7, 1)

    def lights(self, t):
        x, y = self.CHEST
        return [(x, y - 14, 26, 18, (1.0, .82, .4), .25 + .08 * sin(t * 2), .05)]

    def post(self, d, t):
        k = V.w * V.h / 64800
        self.motes(d, t, int(80 * k), ("#8cbcd0", "#eafcff"))
        x, y = self.CHEST
        self.bubbles(d, t, x + 4, y - 22, 9, 16, 4)
        self.bubbles(d, t, V.w * .70, self.bed + 10, 8, 18, 6)
        for i, ph in enumerate((0, .33, .66)):  # a glint off the gold
            q = (t + ph) % 1
            if q < .14:
                a, b = x - 6 + i * 7, y - 15 - (i == 1) * 2
                d.line((a - 2, b, a + 2, b), fill=(255, 244, 190))
                d.line((a, b - 2, a, b + 2), fill=(255, 244, 190))
                d.point((a, b), fill=(255, 255, 255))


class OpenTall(Open):
    """The same water, upright."""
    ceil, bed, ray_n = 58, 206, 13
    WHALE, CALF, BALL, BOAT = (66, 126, .92), (104, 156, .40), (44, 176, 24, 15), (66, 32)
    CHEST, ROCKS = (46, 238), ((14, 226, 34, 20, 1), (110, 230, 48, 26, 6), (84, 236, 20, 10, 4))
