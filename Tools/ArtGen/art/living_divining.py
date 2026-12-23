"""Divination's five lands in living light, behind the node list (divine_backdrops.py): the living grove, the fire vents, the old
barrows, the rift and the hill of omens. Each is 432x150 with an upright 144x256 view, a 4 s loop, on the combat areas' kit
(living_areas_kit.py); the strips over the list are their own art (divine_strip.py).
Only + - * / sqrt floor on numpy arrays, so the art check matches on any CPU."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .living_areas_kit import (COL, H, TAU, WATER, W, Area, V, arr, blank, broad, cells, datan2, dexp, dlog, dsin, fbm, feather, fern, flame, flow,
                               full, ground, h2, hazed, leaves, limb, mist, mixc, noise, on, peaks, pw, ramp, ridge, shaded, shafts, sin, smooth)
from .living_areas_lands import OldBarrow

LANDS = {}


def land(cls):
    LANDS[cls.__name__.lower()] = cls
    return cls


def wisp(d, x, y, t, cols, ph=0.0, r=3):
    """A wild wisp drifting: a bright heart, a ring of sparks, a short tail."""
    a = TAU * (t + ph)
    x, y = x + 9 * math.sin(a), y + 4 * math.sin(2 * a + 1)
    if y < V.top:
        return
    for j in range(5):
        d.point((x + 9 * math.sin(a - .22 * j) - 9 * math.sin(a), y + r + j), fill=cols[0])
    for q, col in ((0, cols[0]), (1, cols[1]), (2, cols[2])):
        d.ellipse((x - r + q, y - r + q, x + r - q, y + r - q), fill=col)
    for j in range(6):
        q = a * 2 + j * TAU / 6
        d.point((x + (r + 3) * math.cos(q), y + (r + 1) * .7 * math.sin(q)), fill=cols[1])


# ---------------------------------------------------------------- vital: a grove that is awake

@land
class Grove(Area):
    """A heart-tree older than the wood round it, light going up its veins like breath; a dew spring by its roots."""
    body, moon, side = None, (120, 6, 9), -1
    skyc, far = ("#5cb8b0", "#8cd8bc", "#c0f0c8", "#e8fcd0", "#f0ffd8"), 104
    cloud, stars_n, ray, low = ("#000000", "#000000", 1, 0), 0, 0, ("#c8f4d0", .20)
    fall, fallk = (.94, 1.0, .74), .52
    amb, rim, rimk = (.62, .80, .72), "#e8ffb8", .45
    shore, water = 126, ("#58d0b0", .34)
    LEAF, BARK = "143c34 1e5c3c 34844a 60b058 a8e078", "2c2024 4c3830 745440 a07c58 ccac7c"
    HEART = 236
    tall = {"cx": 226}

    def paint(self, p):
        r = random.Random(4)
        for n, (k, h0, y, col) in enumerate(((.70, 84, 104, "#a8e0c8"), (.46, 104, 109, "#74bca0"), (.22, 122, 114, "#4c9880"))):  # the wood, paler the further
            for i in range(9):
                x = i * 52 + n * 19 - 6
                if n == 2 and abs(x - self.HEART) < 60:
                    continue
                im, m = broad(("oak", "round", "oak")[(i + n) % 3], h0 + r.randint(-8, 14), self.LEAF, self.BARK, i + n * 9, .09)
                p.tree((hazed(im, col, k), m), x, y, .15 + n * .2)
        ground(p, ridge(5, 112, (7, 3), (40, 1)), "#24604a", "#78b860", 5, "#b8e47c", lit=.8, tex=(60, 5), sun=-1)
        self.heart(p, self.HEART, 130)
        top = 126 + ridge(9, 0, (6, 3), (44, 1)) + 5 * dexp(-((COL - 118) / 60.0) ** 2)
        ground(p, top, "#1c5040", "#68b050", 9, "#b4e878", tex=(70, 5), sun=-1)
        X, Y = V.X, V.Y
        q = ((X - 110) / 74) ** 2 + ((Y - 137) / 9.5) ** 2  # the spring
        p.paste((q < 1.16) & (Y > 126), shaded(ramp("24443c 3c6450 5c8c68 8cb884 c0e0a0"), 2 + 2 * h2(np.floor(X / 5), np.floor(Y / 3), 3) - 1.2 * (Y < 131)), 0, 1)
        self.lake = q < 1
        p.paste(self.lake, full(WATER), 0, 1)
        self.light(110, 134, 90, 34, (.4, 1.0, .8), .55, .06, .3)
        for x, y, w in ((40, 131, 17), (178, 134, 13), (190, 139, 18), (28, 141, 22), (330, 136, 26), (356, 141, 16)):
            self.rock(p, x, y, w, w * .62, ramp("2c4844 48686c 6c908c 9cc0b0 d4f0d0"), x, 1, (6, 5), ramp("24603c 409048 7cc458"))
        for x, y, s in ((62, 125, 1), (70, 128, .7), (166, 129, .9), (184, 146, 1.1), (204, 142, .8), (292, 134, 1.3), (302, 138, .9), (312, 134, .7),
                        (386, 138, 1.2), (398, 143, .8), (12, 146, 1.2), (262, 146, 1)):
            self.cap(p, x, y, s)
        for i in range(34):
            x, y = r.randint(0, W), r.choice((r.randint(124, 130), r.randint(144, 152)))
            if not on(self.lake, x, y) and abs(x - self.HEART) > (44 if y < 135 else 0):
                fern(p, x, y, r.randint(8, 15), r.choice(("#286c44", "#3c8c4c", "#1f5a48")), r.choice(("#74c45c", "#94dc6c")))
        self.tufts(p, 420, 126, 150, 8, lambda x, y: on(self.lake, x, y - 1), (2, 6), ["#1f5a40", "#348048", "#58a850", "#90d468", "#c4f088"])
        for i in range(46):  # flowers
            x, y = r.randint(0, W - 1), r.randint(128, 149)
            if not on(self.lake, x, y):
                p.dot(x, y - 3, ("#ffffff", "#c8ffe0", "#fff0a0", "#a8f0ff")[i % 4], .3); p.dot(x, y - 2, "#58a850")
        for x0, w in ((30, 110), (400, 120)) if not self.up else ((166, 70), (296, 70)):  # boughs overhead
            im, m = broad("oak", w, self.LEAF, self.BARK, x0 + 5, .08)
            im = im.crop((0, 0, im.width, int(im.height * .55)))
            p.stamp(im, x0 - im.width // 2, V.top - 20)
        self.vines = [(x, V.top + r.randint(8, 22), r.randint(16, 44), r.random()) for x in [r.randint(0, 80) for _ in range(9)] + [r.randint(344, 430) for _ in range(8)]]
        self.vines += [(self.HEART + r.randint(-86, 86), 46 + r.randint(-8, 6), r.randint(16, 40), r.random()) for _ in range(11)]

    def heart(self, p, x, g):
        """The heart-tree: a trunk like a tower, great boughs, the hollow with the light in it."""
        im, d = blank(300, 290)
        r, bk = random.Random(9), ramp(self.BARK)
        cx, cy = 150, 270
        for a, e, w in ((-20, -74, 13), (20, 70, 13), (-12, -48, 13), (12, 46, 13), (-4, -22, 14), (6, 24, 14)):
            limb(d, cx + a * .7, cy - 20, cx + e, cy + 2 - abs(e) * .06, w, 3, bk, r, -a * .3)
        limb(d, cx, cy, cx - 2, cy - 84, 56, 40, bk, r, 5)
        limb(d, cx - 2, cy - 80, cx + 2, cy - 160, 40, 20, bk, r, -4)
        for a, b, e, f, w in ((-12, -70, -92, -112, 15), (12, -76, 88, -120, 15), (-8, -100, -60, -160, 12), (8, -108, 58, -168, 12), (0, -150, -16, -214, 13), (2, -150, 24, -206, 11)):
            limb(d, cx + a, cy + b, cx + e, cy + f, w, 4, bk, r, 6 if a < 0 else -6)
        leaves(d, [(cx, cy - 226, 40, 22), (cx - 26, cy - 206, 48, 25), (cx + 30, cy - 208, 46, 25), (cx, cy - 172, 46, 24), (cx - 66, cy - 160, 46, 25), (cx + 64, cy - 166, 46, 25),
                   (cx, cy - 134, 46, 20), (cx - 48, cy - 122, 34, 15), (cx + 46, cy - 126, 34, 15), (cx - 100, cy - 100, 42, 19), (cx + 98, cy - 106, 42, 19)],
               ramp("1c4c3c 28703f 44984c 78c458 c0f080"), r, (2.6, 4.6), 1.1)
        for lump in ((cx - 58, cy - 92, 17, 7), (cx + 60, cy - 98, 17, 7), (cx + 2, cy - 106, 26, 10), (cx - 22, cy - 100, 18, 8), (cx + 24, cy - 102, 18, 8)):  # sprays in front of the wood
            leaves(d, [lump], ramp("28703f 44984c 78c458 c0f080"), r, (2.2, 3.8), 1.4)
        p.stamp(im, x - cx, g - cy)
        moss = random.Random(2)
        for _ in range(420):  # moss on its near side
            a, b = moss.uniform(-26, 6), moss.random() ** 1.6 * 84
            p.line([(x + a, g - b), (x + a, g - b + 1)], moss.choice(("#2c6c40", "#4c9848", "#84cc5c")))
        p.ell(x - 13, g - 52, x + 11, g - 14, "#1c1a1c"); p.ell(x - 11, g - 50, x + 9, g - 15, "#2c4434")
        for j in range(60):  # its lip
            q = TAU * j / 60
            a, b = x - 1 + 13 * math.cos(q), g - 33 + 20 * math.sin(q)
            p.rect(a - 1, b - 1, a + 1, b + 1, bk[4 if math.sin(q) > .3 or math.cos(q) < -.6 else 2])
        self.veins = []
        for a, b, way, n in ((-17, -8, -.10, 13), (14, -8, .06, 14), (-6, -58, -.2, 12), (6, -58, .25, 12), (-24, 0, -.5, 5), (25, 0, .5, 5)):
            pts, X, Y = [], x + a, g + b
            for j in range(n):
                pts.append((X, Y)); X += way * (6 if n > 6 else 14) + r.uniform(-2.4, 2.4); Y -= 7 if n > 6 else -1
            self.veins.append(pts)

    def cap(self, p, x, y, s):
        """A glowing toadstool."""
        p.rect(x - 1, y - 8 * s, x, y, "#e8f4d0")
        p.poly([(x - 6 * s, y - 7 * s), (x - 4 * s, y - 11 * s), (x, y - 13 * s), (x + 4 * s, y - 11 * s), (x + 6 * s, y - 7 * s)], "#3cc890", .7)
        p.line([(x - 4 * s, y - 11 * s), (x, y - 13 * s), (x + 3 * s, y - 11.6 * s)], "#d0ffe0", .9)
        p.dot(x - 2 * s, y - 9 * s, "#f0fff0", 1); p.dot(x + 2 * s, y - 9 * s, "#f0fff0", 1)
        self.light(x, y - 8 * s, 26 * s, 20 * s, (.4, 1.0, .66), .6, .10, x * .07)

    def move(self, p, t):
        k = .5 + .5 * sin(t)
        x, g = self.HEART, 130
        p.ell(x - 9, g - 46, x + 7, g - 17, mixc("#2c9058", "#48c878", k), .8); p.ell(x - 6, g - 42, x + 4, g - 20, mixc("#84ec94", "#b8ffb0", k), 1)
        p.ell(x - 3, g - 37, x + 1, g - 24, "#f4ffe0", 1)
        for i, pts in enumerate(self.veins):
            for j, (a, b) in enumerate(zip(pts, pts[1:])):
                q = max(0.0, sin(t * 2 - j / 11 - i * .17)) ** 2
                p.line([a, b], mixc("#3c8450", "#c8ffb4", q), .25 + .7 * q)
        for x, y, n, ph in self.vines:
            pts = [(x + 2.6 * sin(t + ph - j * .05) * j / 8, y + n * j / 8) for j in range(9)]
            p.line(pts, "#2c6c40", 0, .8)
            for j in range(1, 9, 2):
                p.dot(pts[j][0] + 1, pts[j][1], "#84cc5c"); p.dot(pts[j][0] - 1, pts[j][1] + 2, "#54a04c")
            if ph > .5:
                p.ell(pts[-1][0] - 1, pts[-1][1], pts[-1][0] + 1, pts[-1][1] + 2, "#d8ffc0", .9)

    def glow(self, t):
        b = .84 + .16 * sin(t)
        return [(self.HEART, 98, 110, 74, (.46, 1.0, .5), .9 * b, .10), (self.HEART, 134, 90, 18, (.5, 1.0, .5), .7 * b, 0)]

    def breath(self, rgb, L, t):
        rgb = shafts(rgb, "#f4ffc0", .30, t, ((40, 9), (92, 13), (150, 8), (300, 12), (356, 8)))
        return mist(rgb, L, t, 61, "#d8ffe0", 116, 8, .22, 40)

    def spark(self, d, t):
        for i in range(60 if self.up else 38):  # seeds of light, going up
            q = (t + i * .618) % 1
            x, y = (i * 61.7) % W + 7 * sin(q + i * .1), 146 - q * (240 if self.up else 126)
            d.point((x, y), fill=((240, 255, 190), (150, 255, 170), (255, 255, 255))[i % 3])
            if i % 5 == 0:
                d.point((x + 1, y), fill=(190, 255, 170))
        for i in range(12):  # leaves coming down
            q = (t + i * .41) % 1
            x, y = (i * 97 + 30) % W + 16 * sin(q * 2 + i * .2), V.top + q * (140 - V.top)
            d.line((x, y, x + 1 + (sin(q * 6 + i) > 0), y), fill=((150, 212, 96), (200, 240, 120))[i % 2])
        for x, y, ph in ((76, 92, 0), (168, 104, .4), (306, 84, .7), (384, 104, .25), (212, 4, .6)):
            wisp(d, x, y, t, ((60, 190, 110), (140, 246, 150), (244, 255, 224)), ph)


# ---------------------------------------------------------------- ember: where the ground lets its fire out

@land
class Vents(Area):
    """A cracked black plain under a mountain that never sleeps: rivers of fire, vents that take turns to roar, organ pipes of
    basalt, ash coming down like snow."""
    body, moon, side = None, (250, 40, 9), 1
    skyc, far = ("#160c1c", "#34141f", "#6c2424", "#b8442a", "#f08c3c"), 108
    cloud, stars_n, ray, low = ("#1c1018", "#8c3828", .42, .80), 0, 0, ("#d06838", .16)
    fall, fallk = (1.0, .58, .34), .42
    amb, rim, rimk = (.62, .50, .54), "#ff9c5c", .55
    R = ramp("1c141c 382830 5c4448 8c6864 c09480")
    PEAK = 262
    tall = {"cx": 232, "PEAK": 238}

    def paint(self, p):
        self.crag(p, peaks(3, 116, ((20, 76, 50), (90, 88, 40), (400, 74, 60), (340, 92, 40)), 6), ramp("30182c 4c2432 74383c a4584c"), 3, (13, 11), .95, ("#a04430", .15, .7), .2, 1.4)
        x0, off = self.PEAK, np.abs(COL - self.PEAK)
        self.top = lift = 4 if self.up else 44
        cone = lift + np.maximum(0, off - 13) * (.98 if self.up else .66) + 3 * (noise(31, COL, COL * 0, 60, 9) - .5) + 4 * np.clip(1 - off / 13.0, 0, 1)
        self.crag(p, cone, ramp("241620 402430 683a40 985c50 d08c68"), 7, (12, 10), 1.0, ("#7c3430", 0, .55), .8, 1.5)
        self.rivers, rr = [], random.Random(8)
        for a, way, n in ((-7, -.55, 13), (0, .12, 15), (6, .6, 12)):
            x, y, pts = x0 + a, lift + 4, []
            for j in range(n):
                pts.append((x, y)); x += way * 6 * rr.uniform(.4, 1.5) + rr.uniform(-2, 2); y += (118 - lift) / n
            self.rivers.append(pts)
        ground(p, ridge(5, 114, (8, 3), (44, 1.4)), "#2c1c26", "#6c4848", 5, "#c07850", lit=.9, tex=(60, 5), sun=1)
        for x, n, h, s in ((36, 13, 62, 1), (398, 11, 54, 2), (136, 6, 26, 3), (330, 5, 22, 4)):
            self.pipes(p, x, 126, n, h, s)
        ground(p, 125 + ridge(9, 0, (7, 2), (44, 1.2)), "#221620", "#5c3c40", 9, "#a86048", tex=(70, 6), sun=1)
        X, Y = V.X, V.Y
        q = ((X - 196 + (Y - 136) * .8) / (92 + 9 * dsin(Y * .5))) ** 2 + ((Y - 139) / 8.5) ** 2  # the lake of fire, crusted at its rim
        p.paste(q < 1.3, shaded(self.R, 1.4 + 2 * h2(np.floor(X / 6), np.floor(Y / 3), 4)), 0, 1)
        self.fire, self.crust = q < 1, cells(X, Y * 2.6, 17, 21, 21)[1]
        self.crack = []
        for i in range(17):
            x, y = rr.uniform(0, W), rr.uniform(128, 149)
            pts = [(x, y)]
            for _ in range(5):
                x += rr.uniform(5, 13) * (1 if i % 2 else -1); y += rr.uniform(-2.4, 2.4); pts.append((x, y))
            self.crack.append(pts)
        self.jets = ((74, 130, 1.0, 0.0), (312, 128, .8, .36), (354, 140, 1.05, .68), (118, 122, .6, .5))
        for x, y, s, ph in self.jets:
            for a, w, h in ((-13, 20, 13), (11, 20, 12), (0, 26, 9)):
                self.rock(p, x + a * s, y + 2, w * s, h * s, self.R, int(x + a), 1, (6, 5))
            p.ell(x - 6 * s, y - 9 * s, x + 6 * s, y - 5 * s, "#ff8c34", .9)
            self.light(x, y - 14 * s, 80 * s, 54 * s, (1.0, .5, .2), 1.0, .10, ph)
        for x, y, w in ((14, 146, 30), (270, 147, 24), (420, 145, 34), (196, 127, 16)):
            self.rock(p, x, y, w, w * .55, self.R, x, 1, (8, 6))
        r = random.Random(3)
        for x in (30, 160, 226, 290, 408):  # what grew here once
            im, d = blank(50, 50)
            for a in (-.5, 0, .45):
                limb(d, 25, 48, 25 + 30 * a, 48 - r.randint(16, 30), 3, 1, ramp("181018 30202a 54383c"), r)
            p.stamp(im, x - 25, 80)
        self.vapour = [(x, y - 14 * s) for x, y, s, ph in self.jets]
        self.light(196, 136, 170, 48, (1.0, .46, .16), 1.0, .08, .1)
        self.light(x0, lift, 110, 80, (1.0, .46, .2), .9, .10, .5)

    def pipes(self, p, x, g, n, h, seed):
        """Basalt columns, six-sided, broken off at different heights."""
        r = random.Random(seed)
        for i in range(n):
            a, hh = x + (i - n / 2) * 7, h * (.5 + .5 * math.sin((i + .8) / (n + .6) * math.pi)) + r.uniform(-6, 6)
            for z, k in enumerate((1, 1, 2, 2, 2, 3, 0) if i % 3 else (0, 1, 1, 2, 1, 3, 0)):
                p.line([(a + z, g - hh), (a + z, g + 2)], self.R[k])
            p.poly([(a, g - hh), (a + 1, g - hh - 1), (a + 5, g - hh - 1), (a + 6, g - hh), (a + 5, g - hh + 1), (a + 1, g - hh + 1)], self.R[3 + i % 2])
            y = g - hh + r.randint(6, 20)
            while y < g:
                b = r.randint(0, 3)
                p.line([(a + b, y), (a + b + r.randint(1, 3), y)], self.R[0]); y += r.randint(9, 24)

    def roar(self, t, ph):
        return max(0.0, sin(t + ph)) ** 1.4

    def heaven(self, rgb, t):
        X, Y = V.X, V.Y  # the plume, lit from under
        x0, y0 = self.PEAK, self.top
        up = np.clip((y0 - Y) / 60, 0, 3)
        n = flow(71, t, 14, -30, 14, 16, 4)
        q = np.clip(1 - np.abs(X - x0 - 13 * up * up - 8 * dsin(Y * .09 + TAU * t)) / (12 + 34 * up), 0, 1) * (Y < y0 + 3)
        k = smooth(.12, .7, q * (.5 + n))[..., None] * .92
        lit = np.clip(1.1 - up * .9, .06, 1)[..., None] * (.6 + .7 * n[..., None])
        halo = np.clip(1 - np.sqrt((X - x0) ** 2 + (Y - y0) ** 2) / 88, 0, 1) ** 2 * .8
        return rgb * (1 - k) + (arr("#2c1c28") * (1 - lit) + arr("#ff8440") * lit) * k + arr("#ff7030") * halo[..., None]

    def move(self, p, t):
        n = flow(73, t, 40, 0, 16, 14, 3)
        hot = np.clip(1.15 - self.crust * 3.6 + .5 * (n - .5) + .12 * sin(t), 0, 1)[..., None]
        p.paste(self.fire, arr("#4c1418") * (1 - hot) + arr("#ff6420") * hot + arr("#ffe070") * (np.clip(hot - .72, 0, 1) * 2.0), .85, 1)
        for i, pts in enumerate(self.rivers):
            for j, (a, b) in enumerate(zip(pts, pts[1:])):
                q = .5 + .5 * sin(t * 2 - j / 6 + i * .3)
                p.line([a, b], "#b83418", .8, 1, 4); p.line([a, b], mixc("#ff7424", "#ffe47c", q), 1, 1, 2)
        for i, pts in enumerate(self.crack):
            q = .5 + .5 * sin(t + i * .23)
            p.line([(a, b + 1) for a, b in pts], "#7c2018", .5); p.line(pts, mixc("#d84818", "#ffc050", q), .7 + .3 * q)
        p.ell(self.PEAK - 12, self.top - 1, self.PEAK + 12, self.top + 4, "#ffa040", 1); p.ell(self.PEAK - 8, self.top, self.PEAK + 8, self.top + 3, "#fff0a0", 1)
        for x, y, s, ph in self.jets:
            k = self.roar(t, ph)
            for j in range(int(5 + 34 * k * s)):  # a column of fire, its tongues tearing off
                q = j / (5 + 34 * k * s)
                w = (5.5 - 4.2 * q) * s * (1 + .25 * sin(t * 6 - j * .11 + ph))
                m = x + (.6 + 1.8 * q) * s * sin(t * 4 - j * .028 + ph)
                p.line([(m - w, y - 7 * s - j), (m + w, y - 7 * s - j)], mixc("#ff7a24", "#c03018", q), 1)
                if q < .86:
                    p.line([(m - w * .62, y - 7 * s - j), (m + w * .62, y - 7 * s - j)], mixc("#ffd060", "#ff7c28", q), 1)
                if q < .5:
                    p.line([(m - w * .3, y - 7 * s - j), (m + w * .3, y - 7 * s - j)], "#fff6c0", 1)
            for j in range(9):
                q = (t * 2 + j * .618 + ph) % 1
                if q < .3 + .7 * k:
                    p.dot(x + 14 * s * q * ((j * 37 % 19) / 9 - 1), y - 9 * s - (16 + 44 * k) * s * q, ("#fff0a0", "#ff9c3c", "#d84a24")[int(q * 3)], 1)
            flame(p, x - 3 * s, y - 6 * s, t, ph + .3, s); flame(p, x + 3 * s, y - 6 * s, t, ph + .6, s)

    def glow(self, t):
        return [(x, y - 18 * s, 90 * s, 66 * s, (1.0, .52, .2), 1.3 * self.roar(t, ph), .14 * self.roar(t, ph)) for x, y, s, ph in self.jets]

    def breath(self, rgb, L, t):
        for i, (x, y) in enumerate(self.vapour):
            rgb = self.smoke(rgb, x, y, (t + i * .3) % 1, "#5c3c44", .34, 40, 26)
        return mist(rgb, L, t, 62, "#ff9860", 122, 8, .22, 60)

    def spark(self, d, t):
        cols = ((255, 236, 150), (255, 160, 60), (206, 74, 40))
        for i in range(70 if self.up else 46):  # embers up, ash down
            q = (t + i * .618) % 1
            d.point(((i * 53.3) % W + 10 * sin(q + i * .13), 146 - q * (230 if self.up else 140)), fill=cols[int(q * 3)])
            y = V.top + ((t + i * .29) % 1) * (146 - V.top)
            d.point(((i * 71.9 + 20) % W + 8 * sin(t + i * .1), y), fill=(120, 92, 100) if i % 3 else (164, 130, 132))
        for i in range(26):  # what the crater throws up
            q = (t * 2 + i * .618) % 1
            a = ((i * 37) % 21 - 10) / 10
            x, y = self.PEAK + a * 46 * q, self.top - 46 * q * (1.1 - q) * (1 + i % 3 * .4)
            d.point((x, y), fill=cols[int(q * 3)]); d.point((x - a, y + 1), fill=(190, 70, 40))
        for x, y, ph in ((150, 98, 0), (232, 118, .5), (376, 96, .3), (214, -20, .6)):
            wisp(d, x, y, t, ((190, 50, 24), (255, 140, 46), (255, 244, 180)), ph)


# ---------------------------------------------------------------- shade: the old barrows

@land
class Barrows(Area):
    """Dusk over a field of kings: three barrows one behind the other, an avenue of stones up to them, violet light behind
    every door, candles somebody still lights."""
    body, moon = "moon", (96, 34, 12)
    skyc, far = ("#1c1844", "#3a2a6a", "#6c4488", "#b46c94", "#f0a88c"), 106
    cloud, facec, halo, beam_ = ("#4c3470", "#e09c9c", .52, .66), "#fff0e0", ("#c08cc8", "#f8d0d8"), "#c8a0e0"
    stars_n, ray, low, fall, fallk = 80, .14, ("#b098d8", .30), (.92, .82, 1.0), .46
    amb, rim, rimk = (.66, .60, .86), "#f4c8dc", .5
    ST = ramp("2c2840 4c4868 747094 a4a0c0 dcd8ec")
    DOORS = ((226, 129, 1.0), (62, 114, .55), (366, 116, .62))
    AVENUE = ((184, 133, 22, .05), (268, 133, 24, -.05), (160, 139, 32, .06), (290, 139, 34, -.04), (124, 147, 44, .07), (324, 147, 46, -.07))
    tall = {"cx": 226, "moon": (188, -46, 16), "side": -1, "fallk": .54}

    def paint(self, p):
        self.st = self.ST
        ground(p, ridge(3, 92, (6, 9), (30, 2)), "#3c3464", "#6c5490", 3, lit=.06, haze=("#a87098", .5), sun=-1)
        ground(p, ridge(5, 103, (8, 4), (40, 1)), "#2c3050", "#5c5c80", 5, "#8c80a0", lit=.25, haze=("#80608c", .28), sun=-1)
        for i, x in enumerate((16, 128, 150, 292, 308, 428)):  # stones on the skyline
            OldBarrow.menhir(self, p, x, 104, (13, 17, 12, 15, 11, 16)[i], 5, (.05, -.04, .1, 0, -.1, .04)[i], 30 + i)
        for x, y, w, h, seed in ((62, 117, 70, 40, 5), (366, 119, 78, 45, 6), (226, 133, 112, 76, 7)):
            self.mound(p, x, y, w, h, seed)
        for x, y, s in self.DOORS:
            self.door_(p, x, y, s)
        for x, g, h, seed in ((140, 124, 74, 3), (312, 122, 60, 8)) + (((158, 136, 190, 6),) if self.up else ((420, 134, 104, 5), (4, 136, 96, 6))):
            self.dead(p, x, g, h, seed)
        ground(p, 129 + ridge(9, 0, (8, 2), (50, 1)), "#24283c", "#5c6478", 9, "#9c98ac", tex=(70, 5), sun=-1)
        self.road(p, ((127, 226, 15), (140, 222, 30), (150, 212, 48)), ramp("343048 544c68 7c7490 a8a0b8"), 17, 127, H, 9)
        for i, (x, y, h, l) in enumerate(self.AVENUE):
            OldBarrow.menhir(self, p, x, y, h, h * .28, l, i)
        self.runes = [(x + h * .62 * l, y - h * .72, l) for x, y, h, l in self.AVENUE[2:]]
        for i, (x, y, w, h, l) in enumerate(((20, 134, 11, 16, .08), (44, 140, 12, 17, -.06), (78, 134, 10, 14, .02), (96, 143, 12, 18, .10), (352, 136, 11, 16, -.1),
                                             (378, 142, 12, 19, .04), (402, 136, 10, 14, -.03), (62, 148, 12, 16, .05))):
            self.grave(p, x, y, w, h, l, i)
        self.candles = ((206, 131, 5), (201, 133, 3), (246, 131, 6), (251, 133, 4), (170, 141, 4), (300, 141, 5), (30, 142, 4), (390, 144, 5), (84, 144, 3))
        for x, y, h in self.candles:
            p.rect(x - 1, y - h, x + 1, y, "#d8cce0", .2); p.line([(x - 1, y - h), (x - 1, y)], "#fff4ff", .3)
            self.light(x, y - h - 2, 24, 16, (.74, .52, 1.0), .38, .06, x * .13)
        self.tufts(p, 520, 128, 150, 8, lambda x, y: abs(x - 224 + (y - 128) * .5) < 16 + (y - 128) * 1.4, (2, 7), ["#2c3448", "#48546a", "#6c7488", "#a49cb0", "#242838"])

    def mound(self, p, x, g, w, h, seed):
        cols = COL
        q = np.clip(1 - ((cols - x) / float(w)) ** 2, 0, 1)
        top = np.where(np.abs(cols - x) < w, g - h * np.sqrt(q) + 2 * (noise(seed, cols, cols * 0, 60, 9) - .5), 999.0)
        ground(p, top, "#2c3450", "#74809c", seed, "#b8b0c8", tex=(70, 6), sun=-1, slope=1.6)
        r, turf = random.Random(seed), ramp("283048 40486a 606c8c 8c94ac c4bccc")
        for _ in range(int(w * h * .19)):
            a = r.uniform(-w + 3, w - 3)
            if not 0 <= int(a + x) < W:
                continue
            y = top[int(a + x)] + 2 + r.random() ** 1.4 * h * .9
            if y < g:
                k = .62 - a / w * .5 - (y - g + h) / h * .3 + r.uniform(-.25, .25)
                p.line([(x + a, y), (x + a + r.choice((-1, 0, 1)), y - r.randint(2, 4))], turf[max(0, min(4, int(k * 5)))])
        n = int(w / 5)
        for i in range(n):  # its kerb
            a = (i + .5) / n * 2 - 1
            if abs(a) > .24:
                self.rock(p, x + a * w * .97, g + 3 * (1 - a * a), w * .14, w * .07 + 4 * h2(i, 2, seed), self.ST, 40 + i + seed, 1.0, (7, 5), square=4)

    def door_(self, p, x, g, s):
        X, Y = V.X, V.Y
        for a in (-24, 13):
            m = (X >= x + a * s) & (X < x + (a + 11) * s) & (Y > g - 38 * s) & (Y <= g)
            self.stone(p, m, self.ST, 80 + x + a, (14 * s, 16 * s), 2.2, 1.02, 1, -.8 * ((X - x - a * s) / (11 * s) - .5), .7)
        m = (np.abs(X - x) < 30 * s) & (Y > g - 50 * s) & (Y <= g - 37 * s)
        self.stone(p, m, self.ST, 84 + x, (20 * s, 13 * s), 2.7, 1.05, 1, -.6 * (Y - g + 44 * s) / (6 * s), .7)
        p.rect(x - 13 * s, g - 37 * s, x + 12 * s, g, "#100c1c")

    def dead(self, p, x, g, h, seed):
        """A bare tree."""
        im, d = blank(h * 1.6, h * 1.2)
        r, bk = random.Random(seed), ramp("1c1828 302a40 504860 807890")
        cx, cy = im.width // 2, im.height - 2

        def grow(a, b, ang, l, w, n):
            e, f = a + math.sin(ang) * l, b - math.cos(ang) * l
            limb(d, a, b, e, f, w, max(1, w * .62), bk, r, r.uniform(-3, 3))
            if n:
                for k in (-1, 1):
                    grow(e, f, ang * .8 + k * r.uniform(.28, .72), l * r.uniform(.60, .80), max(1, w * .62), n - 1)
        grow(cx, cy, r.uniform(-.12, .12), h * .32, max(3, h * .10), 5)
        for a in (-1, 1):
            limb(d, cx, cy - 4, cx + a * h * .14, cy + 1, h * .06, 1, bk, r)
        p.stamp(im, x - cx, g - cy)

    def grave(self, p, x, g, w, h, lean, i):
        X, Y = V.X, V.Y
        up = g - Y
        a = np.abs(X - x - up * lean)
        if i % 4 == 1:  # a cross; a round head; a pointed one
            m = ((a < w * .16) | ((a < w * .46) & (np.abs(up - h * .68) < h * .12))) & (up >= 0) & (up < h * 1.15)
        elif i % 2:
            m = (up >= 0) & (a < w / 2) & ((up - h * .62) ** 2 * (up > h * .62) + a * a < (w / 2) ** 2 + .1)
        else:
            m = (up >= 0) & (a < w / 2) & (up < h - a * .5)
        self.stone(p, m, self.ST, 90 + i, (12, 12), 2.4, 1, 1, -1.2 * (X - x - up * lean) / w - .6 * (up < 3), .5)
        for j in range(3):
            b = h * .4 + j * 3
            p.line([(x + b * lean - w * .26, g - b), (x + b * lean + w * .2, g - b)], self.ST[1])

    def move(self, p, t):
        for i, (x, g, s) in enumerate(self.DOORS):
            k = .5 + .5 * sin(t + i * .3)
            for w, h, c0, c1, e in ((11, 34, "#34205c", "#4c3088", .6), (8, 29, "#5c3ca8", "#7c54d0", .8), (4.4, 23, "#a078ec", "#ccacff", 1), (1.6, 16, "#f0e4ff", "#ffffff", 1)):
                p.rect(x - w * s, g - h * s, x + (w - 1) * s, g, mixc(c0, c1, k), e)
            if i == 0:  # someone in the doorway, there and not there
                col = mixc("#a078ec", "#3c2468", max(0.0, sin(t - .1)))
                p.poly([(x - 5, g), (x - 4, g - 14), (x, g - 17), (x + 3, g - 14), (x + 4, g)], col, .8); p.ell(x - 3, g - 23, x + 2, g - 16, col, .8)
            for j in (-20, -7, 7, 20):  # spirals over the door
                q = max(0.0, sin(t - j * .012 + i * .2))
                a, b = x + j * s, g - 43.5 * s
                p.ell(a - 3 * s, b - 3 * s, a + 3 * s, b + 3 * s, mixc("#6c60a0", "#dcc4ff", q), .8 * q); p.ell(a - 1.6 * s, b - 1.6 * s, a + 1.6 * s, b + 1.6 * s, "#4c4870", .3 * q)
                p.dot(a, b, "#f0e0ff", q)
        for i, (x, y, l) in enumerate(self.runes):
            k = max(0.0, sin(t - i * .11))
            for z, ch in enumerate((".#.###.#.#.#", "##..#.##..##", "#.##.##.#..#", ".#.#.##.#.#.")[i]):
                if ch == "#":
                    p.rect(x - 3 + z % 3 * 2, y + z // 3 * 3, x - 2 + z % 3 * 2, y + z // 3 * 3 + 1, mixc("#54508c", "#e0c8ff", k), .9 * k)
        for x, y, h in self.candles:
            flame(p, x, y - h, t, x * .13, .62, ("#7c4ce0", "#b890ff", "#f8f0ff"))
        self.raven(p, 346, 122 - (2 if abs(sin(t * 3)) > .9 else 0), True); self.raven(p, 100, 122)

    def glow(self, t):
        return [(x, g - 18 * s, 100 * s, 66 * s, (.66, .46, 1.0), .82 + .24 * sin(t + i * .3), .10) for i, (x, g, s) in enumerate(self.DOORS)] + [
            (226, 138, 60, 14, (.66, .46, 1.0), .9 + .2 * sin(t), 0)]

    def breath(self, rgb, L, t):
        rgb = mist(rgb, L, t, 71, "#c8b0e8", 120, 7, .42, 60)
        return mist(rgb, L, t, 72, "#b0a0e0", 140, 8, .34, -50)

    def spark(self, d, t):
        self.bats(d, t, 250, 34, 170, 4)
        for i in range(34):
            q = (t + i * .618) % 1
            d.point(((i * 67.1) % W + 8 * sin(q + i * .11), 146 - q * 74), fill=((226, 200, 255), (160, 120, 240), (120, 90, 200))[int(q * 3)])
        for x, y, ph in ((150, 96, .2), (288, 92, .6), (30, 104, .8), (398, 96, .1), (262, -6, .5)):
            wisp(d, x, y, t, ((92, 58, 176), (176, 136, 250), (248, 240, 255)), ph)


# ---------------------------------------------------------------- astral: the rift

@land
class Rift(Area):
    """The far side of the sky: a broken ring of old stone with the first light standing in it, a still sea of stars underfoot,
    stepping stones out to it, and islands that have forgotten which way is down."""
    body, moon, side = None, (216, 60, 9), 1
    skyc, far = ("#060818", "#0c1440", "#1c2c74", "#3450a4", "#6c8cd0"), 112
    cloud, stars_n, ray, low = ("#000000", "#000000", 1, 0), 240, 0, None
    fall, fallk = (.74, .84, 1.0), .5
    amb, rim, rimk = (.54, .60, .92), "#fff0c0", .55
    shore, water = 113, ("#5c8cf0", .30)
    S = ramp("141c3c 283464 4c5c94 8494c4 ccd8f4")
    G = ramp("5c3c30 a06c38 e0a848 ffdc80 fffce0")
    C = ramp("1c5cb0 2ca0dc 64e0f0 c0ffff ffffff")
    GATE, SIZE = (216, 72), 47
    ISLES = ((58, 46, 62, 0.0, 1), (374, 50, 58, .4, 2), (122, 24, 24, .6, 3), (316, 20, 26, .2, 4), (22, 92, 24, .8, 5), (414, 96, 22, .1, 6))  # x, y, wide, beat, kind
    tall = {"GATE": (216, 60), "SIZE": 52, "ISLES": ((172, -44, 42, 0.0, 1), (262, -62, 36, .4, 2), (214, -88, 18, .6, 3), (158, 4, 16, .2, 4), (276, 0, 18, .8, 5))}

    def paint(self, p):
        X, Y = V.X, V.Y
        self.lake = Y > 113
        p.paste(self.lake, full(WATER), 0, 1)
        cx, cy = self.GATE
        R = self.SIZE
        q = np.sqrt((X - cx) ** 2 + (Y - cy) ** 2)
        a = datan2(Y - cy, X - cx) / TAU % 1
        gap = (np.abs(a - .845) < .040) | (np.abs(a - .10) < .022) | (np.abs(a - .60) < .014)
        seg = np.floor(a * 24)
        wob = 2.4 * (h2(seg, 1, 7) - .5)
        ring = (q > R - 6 + wob * .4) & (q < R + 6 + wob) & ~gap & (Y < 118)
        self.stone(p, ring, self.S, 5, (9, 8), 2.2, 1, 1, 1.4 * (R - q) / 6 + .9 * (h2(seg, 2, 7) - .5) - 1.6 * (a * 24 % 1 < .07), .7)
        p.paste(ring & (np.abs(q - R - 1) < 1.1), shaded(self.G, 2.4 + 1.6 * dsin(a * TAU * 12)), .35, 1)
        for b, far, w in ((.845, 13, 9), (.862, 20, 5), (.10, 11, 6), (.825, 22, 4)):  # what broke off, still near
            x, y = cx + (R + far) * math.cos(b * TAU), cy + (R + far) * math.sin(b * TAU)
            p.poly([(x - w, y - w * .4), (x + w * .3, y - w * .8), (x + w, y + w * .2), (x, y + w * .8)], self.S[2]); p.line([(x - w, y - w * .4), (x + w * .3, y - w * .8)], self.S[4])
        for x, w, h, seed in ((cx - R * .86, 26, 23, 1), (cx + R * .86, 26, 19, 2), (cx, 74, 7, 3)):  # its feet
            self.rock(p, x, 117, w, h, self.S, 11 + seed, 1, (8, 6))
        for x, y, s in ((128, 119, .9), (306, 120, 1.0), (30, 134, 1.3), (400, 136, 1.4), (78, 124, .6), (354, 125, .6)):
            for b, w, h, l in ((-9, 6, 13, -5), (9, 6, 15, 6), (-4, 7, 22, -3), (4, 7, 18, 3), (0, 9, 31, 1)):
                self.shard(p, x + b * s, y + 1, w * s, h * s, l * s, self.C, .30, .6)
            self.light(x, y - 10 * s, 50 * s, 34 * s, (.4, .85, 1.0), .7, .08, x * .003)
        for x, y, w in ((214, 124, 26), (224, 130, 34), (208, 137, 44), (222, 146, 60)):  # stepping stones
            p.ell(x - w / 2, y - w * .06, x + w / 2, y + w * .13, self.S[1]); p.ell(x - w / 2, y - w * .10, x + w / 2, y + w * .06, self.S[3])
            p.ell(x - w / 2 + 2, y - w * .08, x + w / 2 - 2, y + w * .045, self.S[2])
            p.ell(x - w * .16, y - w * .05, x + w * .16, y + w * .02, self.G[2], .3); p.ell(x - w * .11, y - w * .035, x + w * .11, y + w * .008, self.S[2])
        self.art = [self.isle(w, kind) for x, y, w, ph, kind in self.ISLES]

    def isle(self, w, seed):
        """A floating rock with pale grass and something standing on it: a white tree, a colonnade or crystals."""
        cx, y0, r = (w + 24) // 2, 44, random.Random(seed + 3)
        yy, xx = np.mgrid[0:w + 60, 0:w + 24].astype(np.float64)
        u = (xx - cx) / (w / 2)
        dep = w * .56 * np.clip(1 - pw(np.abs(u), 1.4), 0, 1) * (.5 + .8 * h2(np.floor((u + 2) * 5.3), seed, 3)) + 2
        m = (np.abs(u) < 1) & (yy >= y0) & (yy <= y0 + dep)
        tone, e, ox, oy = cells(xx + seed * 31, yy, 61 + seed, 9, 8)
        side = 1 if self.ISLES[seed - 1][0] < 216 else -1
        v = np.where(yy < y0 + 2, 4, 2.0 + 1.5 * (tone - .5) + 1.4 * side * u - .8 * oy - 1.2 * (e < .1) - .8 * (yy - y0) / w)
        a = np.zeros(xx.shape + (4,), np.uint8)
        a[m, :3] = np.array(self.S)[np.clip(np.floor(v + .5), 0, 4).astype(int)][m]
        a[m, 3] = 255
        im = Image.fromarray(a, "RGBA")
        d = ImageDraw.Draw(im)
        for _ in range(int(w * 1.6)):
            x = cx + r.uniform(-.5, .5) * w
            d.line((x, y0 + 1, x + r.choice((-1, 0, 1)), y0 - r.randint(1, 4)), fill=r.choice(("#2c7c9c", "#54b8c4", "#4468b4", "#a0f0e8")))
        S = [tuple(k) for k in self.S]
        if seed % 3 == 1:
            tr, mid = broad("oak", 42 if w > 30 else 24, "3458a0 4c8cc8 7cc8e8 c0f4f8 ffffff", "505c8c 7c8cb8 b4c0e0 e8f0ff", seed, .10, dab=(2.0, 3.2))
            im.alpha_composite(tr, (max(0, int(cx - mid)), max(0, y0 + 1 - tr.height)), (max(0, int(mid - cx)), 0))
        elif seed % 3 == 2:
            for i in range(5):
                x, h = cx - 20 * w / 50 + i * 9 * w / 50, (24, 24, 24, 17, 9)[i] * min(1, w / 50)
                for z in range(4 if w > 40 else 2):
                    d.line((x + z, y0 - h, x + z, y0), fill=S[(4, 3, 2, 1)[z if side < 0 else 3 - z]])
            if w > 30:
                z = w / 50
                d.rectangle((cx - 22 * z, y0 - 28 * min(1, z), cx + 3 * z, y0 - 25 * min(1, z)), fill=S[3])
                if w > 40:
                    d.pieslice((cx - 21 * z, y0 - 41, cx + 1 * z, y0 - 15), 180, 330, fill=S[2]); d.arc((cx - 21 * z, y0 - 41, cx + 1 * z, y0 - 15), 190, 290, fill=tuple(self.G[3]))
        else:
            for q, h in ((-5, 9), (0, 15), (5, 7)):
                d.polygon([(cx + q - 2, y0), (cx + q - 2, y0 - h * .7), (cx + q, y0 - h), (cx + q + 2, y0 - h * .6), (cx + q + 2, y0)], fill=(100, 224, 240))
                d.line((cx + q - 2, y0 - h * .7, cx + q, y0 - h), fill=(255, 255, 255))
        return im, cx, y0

    def pulse(self, t):
        return .88 + .12 * sin(t) + .04 * sin(t * 3)

    def heaven(self, rgb, t):
        X, Y = V.X, V.Y
        cx, cy = self.GATE
        n, m = flow(232, t, 24, 6, 7, 40, 4)[..., None], flow(240, t, -20, 4, 5, 46, 4)[..., None]
        rgb = rgb + arr("#2c78c8") * smooth(.46, .82, n) * .60 + arr("#28c0a8") * smooth(.52, .86, m) * .42
        dx, dy = X - cx, Y - cy
        q = np.sqrt(dx * dx + dy * dy) + .01
        a, out = datan2(dy, dx) / TAU % 1, np.clip(q - self.SIZE, 0, 999)
        beam = .5 + .5 * dsin(a * TAU * 18 + 2 * dsin(a * TAU * 5) + TAU * t)
        rgb = rgb + arr("#ffd890") * (beam * beam * dexp(-out / 60) * .42 * self.pulse(t))[..., None] + arr("#ffc878") * (dexp(-out / 26) * .5 * self.pulse(t))[..., None]
        k = np.clip(1 - q / self.SIZE, 0, 1)  # inside: dawn, turning
        sw = .5 + .5 * dsin(a * TAU * 3 + dlog(q + 1) * 4 - TAU * t)
        sw2 = pw(np.clip(.5 + .5 * dsin(a * TAU * 5 + dlog(q + 1) * 6 - TAU * t * 2 + 1), 0, 1), 3)
        w = flow(241, t, 0, -40, 40, 14, 3)
        col = arr("#3c58c8") * (1 - k)[..., None] + arr("#ff9c70") * (k * (1 - k) * 2.2)[..., None] + arr("#ffe8a8") * (k * k * 1.1)[..., None]
        col = col * (.62 + .5 * sw + .3 * w)[..., None] + arr("#ffffff") * (sw2 * .34 + np.clip(k - .66, 0, 1) * 2.4 * self.pulse(t))[..., None]
        return np.where((q < self.SIZE)[..., None], col, rgb)

    def move(self, p, t):
        for (x, y, w, ph, kind), (im, cx, y0) in zip(self.ISLES, self.art):
            yy = y + 3.2 * sin(t + ph)
            p.stamp(im, x - cx, yy - y0, .85)
            for i in range(3):  # crumbs beneath
                a, b = x + (i - 1) * w * .18, yy + w * .56 + 4 + 3 * sin(t + ph + i * .3) + (i % 2) * 4
                p.poly([(a - 2, b), (a, b - 2), (a + 2, b), (a, b + 3)], self.S[2 + i % 2], 0, .85)

    def glow(self, t):
        cx, cy = self.GATE
        return [(cx, cy, 260, 130, (1.0, .84, .56), .95 * self.pulse(t), .03), (cx, 126, 90, 60, (1.0, .86, .6), .8 * self.pulse(t), .05)]

    def ripple(self, rgb, t):
        X, Y = V.X, V.Y  # a sea so still the stars lie in it
        rgb, r = np.array(rgb), random.Random(77)
        for i in range(150):
            x, y, ph = r.uniform(0, W), 114 + r.random() ** 1.3 * 36, r.random()
            j, k = int(y) - V.y0, int(x) - V.x0
            if 0 <= j < V.h and 0 <= k < V.w and sin(t + ph) > -.4:
                rgb[j, k] = rgb[j, k] * .3 + arr(("#ffffff", "#b0d0ff", "#ffe8b0")[i % 3]) * .7
        path = np.clip(1 - np.abs(X - self.GATE[0] - 3 * dsin(Y * .7 + TAU * t * 2)) / (10 + (Y - 113) * .7), 0, 1) * (.5 + .5 * dsin(Y * 1.9 - TAU * t * 3 + X * .12)) * (Y > 113)
        return rgb + arr("#ffd890") * (path * .7 * self.pulse(t))[..., None]

    def breath(self, rgb, L, t):
        return mist(rgb, L, t, 83, "#90b8ff", 113, 6, .30, 40)

    def spark(self, d, t):
        cx, cy = self.GATE
        for i in range(50):  # light coming out, unhurried
            q = (t + i * .618) % 1
            a, r = TAU * (i * .381966 + q * .12), 10 + 170 * q
            x, y = cx + r * math.cos(a), cy + r * .7 * math.sin(a)
            if V.top <= y < 113 and q > .05:
                d.point((x, y), fill=(255, 250, 226) if q < .4 else (255, 214, 140) if q < .7 else (150, 170, 240))
                if i % 6 == 0 and q < .8:
                    d.line((x - 2, y, x + 2, y), fill=(255, 232, 180)); d.line((x, y - 2, x, y + 2), fill=(255, 232, 180))
        q = (t + .3) % 1
        if q < .3:  # a comet
            x, y = (150 + q * 420, -90 + q * 60) if self.up else (30 + q * 330, 6 + q * 40)
            for i in range(14):
                d.point((x - i * 1.4, y - i * .2), fill=tuple(int(v * (1 - i / 15)) for v in (230, 240, 255)))
        for x, y, ph in ((96, 92, 0), (336, 88, .5), (160, 34, .7), (282, 104, .3), (252, -34, .1)):
            wisp(d, x, y, t, ((60, 110, 210), (130, 214, 255), (255, 255, 255)), ph)


# ---------------------------------------------------------------- the hill of omens

@land
class Hill(Area):
    """A bare hill at midnight, its ring of stones older than any name; the bowl on its altar, and the omens themselves in the sky,
    lighting one after another: the stag, the eye, the star, the ear of corn and the pick."""
    body, moon = "moon", (352, 24, 10)
    skyc, far = ("#04071c", "#0a1238", "#162258", "#2c3a80", "#58609c"), 112
    cloud, facec, halo, beam_ = ("#101a44", "#4c5a98", .60, .55), "#f4f6ff", ("#7c94e8", "#c8d4ff"), "#90a4f0"
    stars_n, ray, low, fall, fallk = 300, .10, ("#8090d8", .22), (.78, .88, 1.0), .50
    amb, rim, rimk = (.52, .60, .92), "#c8d8ff", .5
    shore, water = 108, ("#7c98e8", .30)
    ST = ramp("20283c 384464 5c6c90 8c9cc0 ccd8f0")
    SKY = {"stag": (62, 38, 1.0), "eye": (142, 26, .8), "star": (232, 34, .9), "corn": (296, 58, .8), "pick": (400, 62, .8)}
    tall = {"moon": (264, -76, 11), "SKY": {"stag": (188, 6, 1.15), "eye": (180, -72, .9), "star": (222, -46, .9), "corn": (262, -14, .9), "pick": (262, 40, .8)}}
    SIGNS = {"stag": (((-14, -20), (-9, -10), (-3, -6), (0, 4), (3, -6), (9, -10), (14, -20)), ((-9, -10), (-16, -9)), ((9, -10), (16, -9)), ((-9, -10), (-6, -18)),
                      ((9, -10), (6, -18)), ((-3, -6), (-5, 8), (0, 18), (5, 8), (3, -6))),
             "eye": (((-18, 0), (-8, -9), (4, -10), (18, 0), (6, 9), (-8, 9), (-18, 0)), ((-4, 0), (0, -4), (4, 0), (0, 4), (-4, 0))),
             "star": (((0, -18), (0, 18)), ((-14, 0), (14, 0)), ((-8, -8), (8, 8)), ((8, -8), (-8, 8))),
             "corn": (((0, 18), (1, 4), (0, -16)), ((1, 4), (8, -2)), ((1, 4), (-7, -1)), ((0, -4), (8, -11)), ((0, -4), (-7, -10))),
             "pick": (((-10, 16), (6, -8)), ((-12, -10), (0, -14), (6, -8), (14, 0), (14, 9)))}
    NEAR = ((54, 141, 66, 18, .04), (378, 142, 72, 19, -.05), (14, 146, 52, 16, .07), (418, 147, 50, 16, -.08), (98, 146, 34, 13, .10), (336, 147, 30, 13, -.12))
    candles = ((178, 139, 4), (254, 139, 5), (150, 144, 4), (284, 144, 4))

    def paint(self, p):
        self.st = self.ST
        self.crag(p, peaks(3, 112, ((40, 78, 60), (120, 90, 40), (260, 86, 60), (380, 74, 70)), 4), ramp("141c44 202c5c 34447c 5468a0"), 3, (15, 12), .9, ("#4c5c9c", .15, .65), .1, 1.4)
        ground(p, ridge(5, 106, (6, 4), (30, 1)), "#141e44", "#2c3c70", 5, lit=.1, haze=("#4858a0", .3), sun=1)
        X, Y, cols = V.X, V.Y, COL
        self.lake = (np.abs(X - 196) < 92 - np.abs(Y - 112) * 9) & (Y > 108) & (Y < 117)
        p.paste(self.lake, full(WATER), 0, .2)
        for x, y in ((92, 108), (97, 109), (103, 108), (296, 108), (301, 107), (87, 110)):  # a village, long asleep
            p.poly([(x - 2, y), (x - 2, y - 2), (x, y - 4), (x + 2, y - 2), (x + 2, y)], "#101838"); p.dot(x, y - 1, "#ffd078", .9)
        ground(p, 122 - 9 * dexp(-((cols - 216) / 120.0) ** 2) + ridge(9, 0, (9, 2), (50, 1)), "#142430", "#3c5c68", 9, "#7c9ca8", tex=(70, 5), sun=1)
        for i, (x, y, h, w, l) in enumerate(((150, 119, 24, 8, .03), (176, 117, 22, 7, -.04), (256, 117, 22, 7, .05), (282, 119, 25, 8, -.03), (204, 116, 19, 6, 0), (230, 116, 20, 6, .02))):  # the far side of the ring
            OldBarrow.menhir(self, p, x, y, h, w, l, 20 + i)
        self.capped(p, 122, 126, 40, 1); self.capped(p, 312, 126, 40, 2)
        ground(p, 125 + ridge(11, 0, (8, 2), (50, 1)), "#101e28", "#34545c", 11, "#74949c", tex=(70, 5), sun=1)
        q = np.sqrt(((X - 216) / 118) ** 2 + ((Y - 137) / 13) ** 2)
        a = datan2((Y - 137) * 9, X - 216) / TAU % 1
        laid = (np.abs(q - .97) < .035) | (np.abs(q - .78) < .02) | ((q > .78) & (q < .97) & (np.abs(a * 24 % 1 - .5) < .05))
        p.paste(laid, shaded(self.ST, 2.4 + 1.6 * (h2(np.floor(a * 60), 1, 2) - .5)), 0, 1)  # a circle laid in the turf
        self.altar(p, 216, 137)
        for i, (x, y, h, w, l) in enumerate(self.NEAR):
            OldBarrow.menhir(self, p, x, y, h, w, l, i)
        self.tufts(p, 460, 122, 150, 8, lambda x, y: ((x - 216) / 118) ** 2 + ((y - 137) / 13) ** 2 < 1.1, (2, 6), ["#14242c", "#28444c", "#446870", "#7c9ca4", "#b0ccd0"])
        for x, y, h in self.candles:
            p.rect(x - 1, y - h, x + 1, y, "#d8e0f0", .2)
            self.light(x, y - h - 2, 26, 18, (.4, 1.0, .92), .6, .07, x * .13)

    def capped(self, p, x, g, h, seed):
        """Two stones and a third across them."""
        for i, a in enumerate((-15, 15)):
            OldBarrow.menhir(self, p, x + a, g, h, 12, .02 - .04 * i, 30 + seed * 2 + i)
        X, Y = V.X, V.Y
        m = (np.abs(X - x) < 26 - 2 * h2(np.floor(Y / 4), seed, 1)) & (Y > g - h - 6) & (Y <= g - h + 3)
        self.stone(p, m, self.ST, 70 + seed, (20, 12), 2.6, 1, 1, -.7 * (Y - g + h + 2) / 5, .7)

    def altar(self, p, x, g):
        st, gold = self.ST, ramp("6c4c28 b07c34 ecb850 ffe490")
        for w, y, h in ((30, g, 5), (23, g - 5, 5)):
            p.rect(x - w, y - h, x + w, y, st[2]); p.line([(x - w, y - h), (x + w, y - h)], st[4]); p.rect(x - w, y - 1, x + w, y, st[1])
            for i in range(-w + 7, w, 11):
                p.line([(x + i, y - h + 1), (x + i, y)], st[0])
        p.poly([(x - 9, g - 10), (x + 9, g - 10), (x + 6, g - 20), (x - 6, g - 20)], st[2]); p.poly([(x + 3, g - 10), (x + 9, g - 10), (x + 6, g - 20), (x + 2, g - 20)], st[3])
        p.line([(x - 9, g - 10), (x + 9, g - 10)], st[0])
        p.poly([(x - 19, g - 27), (x + 19, g - 27), (x + 9, g - 19), (x - 9, g - 19)], gold[1]); p.poly([(x + 4, g - 27), (x + 19, g - 27), (x + 9, g - 19), (x + 3, g - 19)], gold[2])
        p.ell(x - 20, g - 31, x + 20, g - 24, gold[2]); p.line([(x - 16, g - 30), (x + 16, g - 30)], gold[3])
        self.light(x, g - 28, 100, 60, (.38, 1.0, .92), 1.0, .10, .2)

    def heaven(self, rgb, t):
        X, Y = V.X, V.Y  # the river of stars
        u = Y + (30 if self.up else -30) + (X - 216) * (.9 if self.up else .20) - 7 * dsin(X * .02)
        n = fbm(31, X + Y * .4, Y, 22, 13, 4)
        band = dexp(-(u / (40 if self.up else 26)) ** 2)
        rgb = rgb + (arr("#4c5cc0") * .62 + arr("#c088d0") * .36 * n[..., None]) * (band * (.35 + 1.0 * smooth(.35, .75, n)))[..., None]
        rgb = rgb * (1 - .55 * (dexp(-((u - 5) / 7) ** 2) * smooth(.45, .7, fbm(33, X, Y, 26, 11, 3))))[..., None]
        return rgb + arr("#e0e8ff") * ((h2(np.floor(X), np.floor(Y), 5) > .982) * band * .8)[..., None]

    def near(self, rgb, t):
        """The omens, drawn star to star; each in turn lights up."""
        im = Image.new("RGB", (V.w, V.h))
        d, stars = ImageDraw.Draw(im), []
        for i, (k, (x, y, z)) in enumerate(self.SKY.items()):
            q = (t - i / 5) % 1
            b = .30 + .70 * (min(1.0, q * 9) if q < .34 else max(0.0, 1 - (q - .34) * 4))
            for line in self.SIGNS[k]:
                pts = [(x + a * z - V.x0, y + c * z - V.y0) for a, c in line]
                d.line(pts, fill=mixc("#0c1838", "#5ce4d8", b))
                stars += [(a, c, b) for a, c in pts]
        soft = np.asarray(im.filter(ImageFilter.GaussianBlur(3))).astype(np.float64)
        rgb = rgb + np.asarray(im).astype(np.float64) * .75 + soft * 1.5
        for x, y, b in stars:
            for u, v, k in ((0, 0, 1), (1, 0, .5 * b), (-1, 0, .5 * b), (0, 1, .5 * b), (0, -1, .5 * b)):
                i, j = int(y + v), int(x + u)
                if 0 <= i < V.h and 0 <= j < V.w:
                    rgb[i, j] = rgb[i, j] * (1 - k) + arr("#ffffff") * k * (.6 + .4 * b)
        return rgb

    def move(self, p, t):
        x, g, q = 216, 137, (t * 2) % 1
        p.ell(x - 17, g - 30, x + 17, g - 25, "#2c9c98", .8); p.ell(x - 13, g - 29, x + 13, g - 26, mixc("#5ce4d8", "#a0fff0", .5 + .5 * sin(t)), .95)
        p.ell(x - 13 * q, g - 27.6 - 1.4 * q, x + 13 * q, g - 27.4 + 1.4 * q, "#e8fffc", 1); p.ell(x - 11 * q, g - 27.6 - q, x + 11 * q, g - 27.4 + q, "#7cf0e4", 1)
        for i, (x, g, h, w, l) in enumerate(self.NEAR[:4]):
            k = max(0.0, sin(t - i * .2))
            for j in range(3):
                cy = g - h * .80 + j * 12
                cx = x + (g - cy) * l
                for z, ch in enumerate(("#.##..#.#", ".#.#.#.#.", "##..#..##", "#.#.#.###")[(i + j) % 4]):
                    if ch == "#":
                        p.rect(cx - 3 + z % 3 * 2, cy + z // 3 * 2, cx - 2 + z % 3 * 2, cy + z // 3 * 2 + 1, mixc("#44608c", "#b0fff4", k), .3 + .7 * k)
        for x, y, h in self.candles:
            flame(p, x, y - h, t, x * .13, .7, ("#20a0a0", "#6cf0e0", "#f0fffc"))

    def glow(self, t):
        return [(x, g - h * .55, 40, 46, (.4, 1.0, .94), .8 * max(0.0, sin(t - i * .2)), .06) for i, (x, g, h, w, l) in enumerate(self.NEAR[:4])]

    def breath(self, rgb, L, t):
        X, Y = V.X, V.Y  # what goes up from the bowl
        up = np.clip(108 - Y, 0, 300)
        q = np.clip(1 - np.abs(X - 216) / (7 + up * .20), 0, 1) * (Y < 109) * dexp(-up / 52)
        rgb = rgb + arr("#48e0d0") * (q * (.5 + .25 * dsin(X * .7 + TAU * t) * dsin(Y * .2 + TAU * t * 2)) * .8)[..., None]
        return mist(rgb, L, t, 72, "#90a8f0", 122, 7, .26, 60)

    def spark(self, d, t):
        for i in range(40):  # motes winding up out of the bowl
            q = (t + i * .618) % 1
            a, r = TAU * (q * 1.5 + i * .381966), 5 + 18 * q
            d.point((216 + r * math.cos(a), 108 - q * (190 if self.up else 96) + 3 * math.sin(a)), fill=(240, 255, 252) if i % 4 == 0 else (120, 236, 224) if q < .6 else (90, 130, 210))
        for i in range(22):
            q = (t + i * .41) % 1
            d.point(((i * 61.3) % W + 8 * sin(q + i * .1), 146 - q * 50), fill=(130, 160, 230) if q > .5 else (190, 250, 244))
        q = (t + .15) % 1  # a falling star
        if q < .3:
            x, y = (170 + q * 260, -98 + q * 120) if self.up else (196 + q * 420, 4 + q * 110)
            for i in range(16):
                d.point((x - i * 1.5, y - i * .5), fill=tuple(int(v * (1 - i / 17)) for v in (240, 246, 255)))


N, FPS, STILL = 48, 12, 26  # living_areas.py's
TW, TH = 144, 256


def frames(name, tall=False, only=None):
    """The land's loop, edges feathered (only: just these frames)."""
    cls = LANDS[name]
    if tall:
        V.use(1, TW, TH, cls.tall.get("cx", W // 2) - TW // 2, H - TH)
    else:
        V.use(1, W, H)
    try:
        s = cls("div_" + name)
        return [feather(s.frame(i / N)) for i in (range(N) if only is None else only)]
    finally:
        V.use()
