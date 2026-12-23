"""Out of the windows of Inscription's living library (living_inscription.py): one wide valley seen from high in a tower, so each window shows its own part of it. A snow peak
with a waterfall to the left, the scribes' spire over a lake in the middle, the town to the right; one sun or moon crosses all
three. Only + - * / sqrt floor on numpy arrays, so the art check matches on any CPU."""

import math
import random

import numpy as np
from PIL import Image, ImageDraw

from .living_crafting import CLOUD, HAZE, SKY, SUN, TINT
from .living_crafting_kit import TAU, ramp, vn

FARK = {"dawn": .36, "day": .34, "dusk": .40, "night": .20}  # the far peaks: how hazy, and the haze's colour, cooler than the sky
FARC = {"dawn": (158, 116, 176), "day": (176, 212, 234), "dusk": (112, 64, 132), "night": (60, 84, 150)}


def tri(x, peaks):
    """A ridge line's height at x."""
    return max(h * (1 - abs(x - p) / w) for p, h, w in peaks)


FAR = [(-150, 26, 30), (-133, 47, 34), (-112, 24, 26), (-70, 30, 50), (-26, 22, 24), (-9, 33, 24), (16, 25, 30), (60, 34, 50), (112, 26, 30), (134, 36, 30), (156, 28, 26)]
NEAR = [(-160, 12, 40), (-120, 9, 50), (-60, 14, 60), (0, 7, 40), (60, 15, 60), (120, 10, 40), (150, 13, 40)]


class View:
    """The part of the valley behind one window: x0, y0 is its corner, cx and hz where the valley's middle and horizon are."""

    def __init__(self, look, x0, y0, w, h, cx, hz, orb):
        self.look, self.w, self.h, self.ox, self.oy = look, w, h, x0 - cx, y0 - hz
        self.orb = (orb[0] - self.ox, orb[1] - self.oy)
        self.seed = int(self.ox) + 999
        self.lit = look in ("night", "dusk")
        self.sky = self._sky()
        self.land, self.on = np.zeros((h, w, 3)), np.zeros((h, w))
        self.lamps, self.fall, self.lake, self.smoke = [], [], [], []
        self._land()

    # ---- helpers in valley coordinates
    def col(self, c, haze=0.0, hc=None):
        hc = hc or HAZE[self.look][1]
        t = TINT[self.look]
        v = [int(c[j:j + 2], 16) * t[n] for n, j in enumerate((0, 2, 4))]
        return [a + (b - a) * min(1, haze) for a, b in zip(v, hc)]

    def pt(self, x, y, c, haze=0.0, hc=None):
        i, j = int(math.floor(x - self.ox + .5)), int(math.floor(y - self.oy + .5))
        if 0 <= i < self.w and 0 <= j < self.h:
            self.land[j, i] = self.col(c, haze, hc) if isinstance(c, str) else c
            self.on[j, i] = 1

    def _sky(self):
        sky = ramp(" ".join(SKY[self.look]))
        Y, X = np.mgrid[0:self.h, 0:self.w].astype(float)
        k = np.clip((Y + self.oy + 74) / 70, 0, 1) * 4
        i = np.minimum(k.astype(int), 3)
        a = sky[i] + (sky[i + 1] - sky[i]) * (k - i)[..., None]
        core, halo = SUN[self.look]
        for r, q in ((26, .75), (150, .30)) if self.look != "night" else ((15, .5), (60, .18)):  # near glow, and across the valley
            g = np.clip(1 - np.sqrt((X - self.orb[0]) ** 2 + (Y - self.orb[1]) ** 2) / r, 0, 1)
            a = a + (g * g * q)[..., None] * (np.array(halo, float) - a * .3)
        if self.look == "night":  # the milky way
            gx, gy = X + self.ox, Y + self.oy
            band = np.clip(1 - np.abs(gy + 50 + gx * .5 - 9 * vn(gx * .06, gy * .06, 5)) / 15, 0, 1) * vn(gx * .21, gy * .21, 8)
            a = a + (band * 70)[..., None] * np.array((.75, .7, 1.1))
        return a

    def _land(self):
        hk = HAZE[self.look][0]
        sunny = -1 if self.look == "dawn" else 1  # the side the low light is on
        for i in range(self.w):
            x = i + self.ox
            y = -tri(x, FAR) - 2.6 * float(vn(x * .35, 0.0, 2)) + 3
            up = tri(x + 1.5, FAR) - tri(x - 1.5, FAR)  # which way the slope faces
            for yy in range(int(math.floor(y)), 30):
                d = yy - y
                n = float(vn(x * .30 + yy * .22 * (1 if up > 0 else -1), yy * .16, 3))
                face = .5 + (.30 if (up > 0) == (sunny < 0) else -.30) + (n - .5) * .9
                snow = y < -17 and d < 7 + 11 * n + (-y - 17) * .22
                c = ("8c9cc4", "b8c6e2", "e6eefa", "ffffff")[max(0, min(3, int(face * 4)))] if snow else ("46567c", "566a90", "6c82a6", "8498b8")[max(0, min(3, int(face * 4)))]
                self.pt(x, yy, c, FARK[self.look] + max(0, d - 12) * .014, FARC[self.look])
        r = random.Random(21)
        for i in range(self.w):  # wooded hills
            x = i + self.ox
            y = -tri(x, NEAR) + 4 - 1.8 * float(vn(x * .8, 1.0, 6))
            for yy in range(int(math.floor(y)), 40):
                n = float(vn(x * .7, yy * .9, 9)) + (.35 if yy - y < 1 else 0)
                self.pt(x, yy, ("2c5a4c", "3a6e52", "4c845a", "6ca066")[max(0, min(3, int(n * 4)))], hk * .85 - (yy - y) * .012)
        if self.ox < -90:
            self._falls()
        elif self.ox > 90:
            self._town()
        else:
            self._spire()
        for k in range(self.w // 3 + 3):  # treetops close below
            x = self.ox + k * 3 + r.uniform(-1, 1)
            self._pine(x, 28 + r.uniform(-2, 4), 9 + r.uniform(0, 7), r.random())
        self.lamps = [(x, y) for x, y in self.lamps if y < 9]

    def _pine(self, x, foot, ht, q, haze=0.0):
        for j in range(int(ht)):
            w = .4 + (j % 3) * .55 + j * .24
            for k in range(-int(w + .5), int(w + .5) + 1):
                v = .55 - k * .13 + (.25 if j % 3 == 0 else -.1) + (q - .5) * .3
                self.pt(x + k, foot - ht + j, ("173a30", "21503a", "2f6844", "4a8850", "7cb060")[max(0, min(4, int(v * 5)))], haze)

    def _falls(self):
        for i in range(self.w):  # a crag, and the water off it into a pool
            x = i + self.ox
            top = 1 - 13 * max(0, 1 - abs(x + 143) / 12) - 4 * float(vn(x * .5, 2.0, 4))
            if x < -127:
                for yy in range(int(top), 26):
                    n = float(vn(x * .5, yy * .35, 7)) + (.3 if yy - top < 1.5 else 0) - (.2 if x > -133 else 0)
                    self.pt(x, yy, ("3c4458", "525c72", "6e7a90", "98a2b2")[max(0, min(3, int(n * 4)))] if yy - top > 1.4 else "6ca054", .10)
        for y in range(-6, 19):
            for k in range(3 if y < 10 else 4):
                self.fall.append((-134 + k - (y > 10), y, k))
        for y in range(18, 23):
            for x in range(-141 - (y - 18), -122 + (y - 18)):
                self.lake.append((x, y))
        for x, f, h in ((-147, 2, 9), (-143, -5, 11), (-139, -3, 8), (-125, 17, 13), (-120, 16, 15), (-128, 18, 8)):
            self._pine(x, f + 1, h, .6, .08)

    def _tower(self, x0, x1, top, foot, roof, stone="d8d0dc", tile="3c62b0", flag=None):
        cx, hw = (x0 + x1) / 2, (x1 - x0) / 2 + .5
        side = -1 if self.look == "dawn" else 1 if self.look == "dusk" else -1
        sh = {"d8d0dc": ("746c8c", "a098b0", "ccc4d4", "f4eef2"), "e8d4b0": ("8c7460", "b89c7c", "dcc4a0", "f8ecd0")}[stone]
        rf = {"3c62b0": ("22386c", "2f4c90", "4a70c0", "86a8e4"), "a84838": ("6c2830", "94403a", "c06048", "e89468")}[tile]
        for y in range(top, foot):
            for x in range(x0, x1 + 1):
                v = .5 + side * (x - cx) / hw * .42 + (.10 if (x + y * 2) % 5 == 0 else 0)
                self.pt(x, y, sh[max(0, min(3, int(v * 4)))], .06)
        for x in range(x0 - 1, x1 + 2):  # a gallery under the eaves
            self.pt(x, top, sh[2], .06); self.pt(x, top + 1, sh[0], .06)
        for j in range(roof):
            w = (hw + 1.4) * (j + 1) / roof
            for x in range(int(math.floor(cx - w + .5)), int(math.floor(cx + w)) + 1):
                v = .5 + side * (x - cx) / (w + .5) * .45 + (.12 if j % 3 == 0 else 0)
                self.pt(x, top - roof + j, rf[max(0, min(3, int(v * 4)))], .04)
        self.pt(cx, top - roof - 1, "f0d070")
        if flag:
            self.flag = (cx, top - roof - 3)

    def _spire(self):
        for y in range(9, 20):  # the lake
            for x in range(-30, 30):
                self.lake.append((x, y))
        for i in range(self.w):  # the rock it stands on
            x = i + self.ox
            t = 15 - 9 * max(0, 1 - abs(x - 5) / 13) - 2 * float(vn(x * .6, 0.0, 4))
            if abs(x - 5) < 13:
                for yy in range(int(t), 24):
                    n = float(vn(x * .5, yy * .5, 7)) + (.4 if yy - t < 1 else 0) - (x - 5) * .02
                    self.pt(x, yy, ("3a3c56", "545874", "747a94", "8cb06c")[max(0, min(3, int(n * 4)))], .06)
                self.lake = [(a, b) for a, b in self.lake if not (a == x and b >= int(t))]
        self._tower(-4, 0, -4, 10, 8)
        self._tower(9, 12, -10, 10, 7)
        self._tower(1, 8, -23, 9, 14, flag=True)
        for x, y in ((3, -18), (6, -12), (3, -6), (6, 0), (-2, 1), (10, -5), (4, 6)):
            self.lamps.append((x, y)); self.lamps.append((x, y + 1))
        for x in range(-4, 13):
            self.pt(x, 4, "847c98" if x % 2 else "b8b0c4", .06)

    def _town(self):
        for x0, x1, top, r in ((113, 119, 9, "a84838"), (121, 126, 5, "b86048"), (129, 135, 10, "a84838"), (138, 143, 6, "8c4c60"), (145, 151, 10, "a84838"), (116, 123, 15, "b86048"), (126, 132, 16, "8c4c60"), (134, 141, 15, "a84838")):
            for y in range(top, top + 12):
                for x in range(x0, x1 + 1):
                    self.pt(x, y, "f0dcb8" if x < x1 - 1 else "bca084", .05)
            m = (x0 + x1) / 2
            for j in range(5):
                w = (x1 - x0) / 2 + 1.5 - (4 - j) * .75
                for x in range(int(m - w + .5), int(m + w) + 1):
                    self.pt(x, top - 5 + j, r if (x + j) % 3 else "d88060", .05)
            self.lamps.append((x0 + 1, top + 2)); self.lamps.append((x1 - 2, top + 3))
        self._tower(131, 134, -6, 12, 12, "e8d4b0")
        self.lamps += [(132, -3), (133, -3)]
        self.smoke = [(124, -1), (140, 0)]
        for x, f in ((112, 18), (128, 10), (137, 12), (148, 9)):
            self._pine(x, f, 8, .8)

    # ---- a frame
    def frame(self, t):
        w, h, look = self.w, self.h, self.look
        im = Image.fromarray(np.clip(self.sky, 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(im)
        core, _ = SUN[look]
        ox, oy = self.orb
        r = random.Random(self.seed)
        if look == "night":
            for _ in range(46):
                x, y, p, b = r.uniform(0, w), r.uniform(0, h * .7), r.random(), r.random()
                v = int(80 + (90 + 85 * math.sin(TAU * (t * 2 + p))) * b)
                d.point((x, y), fill=(v, v, min(255, v + 34)))
            d.ellipse((ox - 4.4, oy - 4.4, ox + 4.4, oy + 4.4), fill=core)
            sky = np.clip(self.sky, 0, 255).astype(np.uint8)
            for yy in range(int(oy) - 6, int(oy) + 6):  # the bite out of it is the sky behind
                for xx in range(int(ox) - 2, int(ox) + 8):
                    if 0 <= xx < w and 0 <= yy < h and (xx - ox - 2.6) ** 2 + (yy - oy + 1.6) ** 2 < 15:
                        im.putpixel((xx, yy), tuple(int(v) for v in sky[yy, xx]))
            q = (t * 1.0 - .55) / .10  # a shooting star
            if 0 < q < 1:
                sx, sy = -6 + q * (w + 14), 21 + q * 14
                for k in range(9):
                    v = 1 - k / 9
                    d.point((sx - k, sy - k * .4), fill=tuple(int(a * v + b * (1 - v)) for a, b in zip((255, 255, 255), (26, 36, 80))))
        else:
            d.ellipse((ox - 4.4, oy - 4.4, ox + 4.4, oy + 4.4), fill=core)
        top, low = CLOUD[look]
        for y, s, ph in ((h * .16, .8, .2), (h * .40, 1.15, .65)):  # clouds: each drifts to where the next one was
            for k in range(-1, 3):
                cx = (k + t + (ph + self.seed * .37) % 1) * 38 - 12
                yy = y + ((self.seed * 7) % 13)
                for part, c in ((0, low), (1, top)):
                    for px, py, rr in ((-8, 1.2, 2.0), (-4, -.6, 3.0), (0, -1.6, 3.6), (5, .2, 2.8), (9, 1.4, 1.8)):
                        rr = (rr - part * .3) * s
                        d.ellipse((cx + px * s - rr, yy + py * s - rr + (1 - part), cx + px * s + rr - part, yy + py * s + (rr * .7 + 1 if not part else rr * .15)), fill=c)
        a = np.asarray(im).astype(float)
        m = self.on > 0
        a[m] = self.land[m]
        for x, y in self.lake:  # water: the sky in it, glinting
            i, j = x - self.ox, y - self.oy
            if 0 <= i < w and 0 <= j < h:
                q = math.sin(TAU * (t * 2 + x * .13 + y * .37)) + math.sin(TAU * (t - x * .21 + y * .5))
                src = self.sky[max(0, int(h * .62) - (y - 9) * 3), int(i)]
                a[int(j), int(i)] = src * (.72 + .10 * q) + (46 if q > 1.5 else 0)
        for x, y, k in self.fall:
            i, j = x - self.ox, y - self.oy
            if 0 <= i < w and 0 <= j < h:
                q = (y * .17 - t * 4 + k * .37) % 1
                a[int(j), int(i)] = np.array(self.col("ffffff" if q < .4 else "c8dcf4" if q < .75 else "98b8e0"))
        for i in range(w):  # mist lying in the valley
            x = i + self.ox
            y = 8 + 1.6 * math.sin(TAU * (x / 29 + t)) + 1.1 * math.sin(TAU * (x / 13 - t))
            for yy in range(-3, 13):
                k = max(0, 1 - abs(yy - y + 4) / 5.5) * (.42 if look != "day" else .34)
                j = yy - self.oy
                if 0 <= j < h:
                    a[int(j), i] += (np.array(HAZE[look][1], float) * 1.18 - a[int(j), i]) * k
        if self.lit or look == "dawn":
            for n, (x, y) in enumerate(self.lamps):
                i, j = x - self.ox, y - self.oy
                if 0 <= i < w and 0 <= j < h:
                    f = .92 + .08 * math.sin(TAU * (t * 3 + n * .37))
                    a[int(j), int(i)] = np.array((255, 214, 120)) * f
                    for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        if 0 <= i + di < w and 0 <= j + dj < h and look != "dawn":
                            a[int(j + dj), int(i + di)] += np.array((70, 44, 12)) * f
        else:
            for x, y in self.lamps:
                i, j = x - self.ox, y - self.oy
                if 0 <= i < w and 0 <= j < h:
                    a[int(j), int(i)] = (74, 84, 122)
        for n, (x, y) in enumerate(self.smoke):
            for k in range(6):
                p = (t + k / 6 + n * .4) % 1
                i, j = x - self.ox + p * 5 + math.sin(TAU * p) * .8, y - self.oy - p * 12
                if 0 <= i < w and 0 <= j < h:
                    a[int(j), int(i)] += (np.array(self.col("e4e4ee")) - a[int(j), int(i)]) * .6 * (1 - p)
        if hasattr(self, "flag"):
            fx, fy = self.flag[0] - self.ox, self.flag[1] - self.oy
            for k in range(5):
                j = int(math.floor(fy + .8 * math.sin(TAU * (t * 3 - k * .2)) + .5))
                if 0 <= fx + k < w and 0 <= j < h - 1:
                    a[j, int(fx + k)] = self.col("e8c050"); a[j + 1, int(fx + k)] = self.col("b88830")
        if look != "night" and self.ox > -90:
            for k in range(3):  # birds
                x, y = (t * 48 + 5 * k + (30 if self.ox > 90 else 6)) % 48 - 8, h * (.30 if self.ox > 90 else .5) + 2.5 * k + math.sin(TAU * (t * 2 + k * .2))
                f = 1 if math.sin(TAU * (t * 8 + k * .3)) > 0 else 0
                for dx, dy in ((-1, -f), (0, 0), (1, -f)):
                    if 0 <= x + dx < w:
                        a[int(y + dy), int(x + dx)] = a[int(y + dy), int(x + dx)] * .3 + np.array((30, 30, 52)) * .7
        return a
