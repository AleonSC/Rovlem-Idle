"""The launch screen's backdrop (CityGate.cs; mockups/menu-rework): the city's gate seen from the road outside, in living
light at the hour. Two round towers with tiled cones, battlements, a raised portcullis over oak doors, the town and its
castle behind the wall, a cobbled road.

- calls(): the gate per look, "citygate_living_<look>" (480 x 180, wide enough for the widest screens; 5 screen px a pixel)
  and "..._portrait" (160 x 290, 3 px), played by LivingLooks: a still, and the banners and flags moving over it. Its sky is
  see-through, so the game's own sun, moon, stars and clouds show behind it (FarmStripSky.cs). "citygate_fire0" and
  "citygate_fire1" (and "..._portrait") are the two braziers, the same at every hour.
CityGate.cs stands the guards, sparks and wordmark on it: keep its numbers (PLACES) in step with these.
Only + - * / sqrt floor on numpy and python's math, so the art check matches on any CPU."""
import math

import numpy as np
from PIL import Image

from .backdrop_styles import BAYER

N, FPS, TAU = 48, 12, math.tau
INK, GOLD, PALE = (23, 17, 15), (217, 173, 85), (243, 205, 117)
LOOKS = ("night", "dawn", "day", "dusk")
AMBIENT = {"night": (.30, .36, .60), "dawn": (.80, .70, .78), "day": (1.0, .98, .95), "dusk": (.60, .44, .56)}
FIRE = {"night": 1.25, "dawn": .62, "day": .30, "dusk": 1.0}  # how far the braziers light the wall
GRASS = {"night": ((6, 9, 24), (17, 27, 60)), "dawn": ((30, 24, 40), (74, 58, 80)), "day": ((12, 38, 24), (35, 82, 48)), "dusk": ((23, 13, 28), (76, 34, 52))}
GLOW = {"night": (255, 208, 112), "dawn": (236, 198, 124), "day": None, "dusk": (255, 208, 112)}  # the towers' windows
# Behind the wall: the castle, then the near roofs: wall, its shade, roof, its shade; and a lit window.
TOWN = {
    "night": (((27, 36, 80), (22, 29, 68), (20, 26, 62), (16, 21, 58)), ((21, 28, 64), (16, 22, 52), (14, 19, 48), (11, 15, 40)), (255, 207, 106)),
    "dawn": (((183, 162, 196), (161, 141, 180), (154, 127, 166), (138, 112, 152)), ((148, 128, 159), (129, 111, 144), (125, 95, 128), (109, 82, 114)), (255, 224, 160)),
    "day": (((169, 198, 214), (151, 181, 200), (138, 163, 187), (123, 148, 173)), ((181, 185, 180), (160, 165, 164), (164, 104, 90), (143, 88, 78)), (108, 132, 148)),
    "dusk": (((148, 80, 126), (124, 66, 116), (111, 55, 108), (94, 47, 98)), ((102, 53, 95), (85, 43, 86), (74, 36, 80), (61, 30, 70)), (255, 198, 92)),
}
# Rows from the top, columns from the middle. floor: where the road starts. crown, tr, tower: a tower's top, half its width
# and how far out it stands. grate: the portcullis's teeth. brazier: how far out they stand; reach: of their light.
PLACES = {
    False: dict(w=480, h=180, floor=150, wall=88, house=48, arch=60, rise=28, gate=62, tower=74, tr=25, crown=46, cone=32, bands=(80, 124), ring=110,
                grate=76, castle=27, roofs=((122, 18, 12, 0), (139, 16, 20, 1), (155, 20, 14, 0), (176, 18, 22, 1), (196, 22, 12, 0), (217, 18, 18, 1), (236, 20, 12, 0)),
                slits=(), banner=(68, 42), ivy=46, bushes=((122, 7), (148, 9), (182, 7), (212, 10)), spread=1.5, brazier=80, reach=58, near=(86, 74)),
    True: dict(w=160, h=290, floor=225, wall=99, house=79, arch=103, rise=34, gate=50, tower=60, tr=22, crown=59, cone=38, bands=(169, 205), ring=183,
               grate=121, castle=35, roofs=((52, 16, 24, 0), (70, 14, 30, 1)),
               slits=((-11, 95, 9), (-11, 139, 9)), banner=None, ivy=0, bushes=((78, 7),), spread=.5, brazier=65, reach=74, near=(43, 37)),
}
_NOISE = np.random.RandomState(11).rand(4096).tolist()


def rnd(i):
    """0..1, always the same for the same whole number."""
    i = int(i)
    return _NOISE[(i * 1103 + (i >> 5) * 389 + 57) % 4096]


def dim(c, k):
    return (c[0] * k, c[1] * k, c[2] * k)


def stone(x, y, seed, moss=0.0):
    """Ashlar: courses 7 high of blocks 13 long, each its own shade, lit along the top; some mossy."""
    row = y // 7
    xx = x + 400 + (row & 1) * 6 + int(rnd(row + seed) * 5)
    n, a, b = xx // 13, xx % 13, y % 7
    if a < 1 or b < 1:
        return (70, 62, 60)
    k = .88 + .24 * rnd(n * 7 + row * 31 + seed)
    if b < 2:
        k += .13
    if b > 5:
        k -= .10
    if a > 11:
        k -= .06
    if rnd(x * 13 + y * 71) > .95:
        k -= .13
    return dim((104, 116, 82) if moss and rnd(n * 3 + row * 17) < moss else (142, 130, 121), k)


class Gate:
    def __init__(self, tall):
        self.o = o = PLACES[tall]
        self.w, self.h, self.cx = o["w"], o["h"], o["w"] // 2
        self.px = np.zeros((self.h, self.w, 4))
        self.poles, self.windows = [], []
        self.wall()
        self.house()
        self.gate()
        for s in (-1, 1):
            self.tower(s)
        self.ground()
        yy, xx = np.mgrid[0:self.h, 0:self.w].astype(np.float64)
        self.bayer = np.tile(BAYER, (self.h // 4 + 1, self.w // 4 + 1))[:self.h, :self.w]
        self.light = np.zeros((self.h, self.w))  # of both braziers
        for s in (-1, 1):
            dx, dy = xx - (self.cx + s * o["brazier"]), (yy - (o["floor"] - 32)) * np.where(yy > o["floor"], 1.4, 1.0)
            self.light += 1 / (1 + (dx * dx + dy * dy) / (o["reach"] * o["reach"]) * 4.2)
        self.falloff = 1 - .25 * np.clip((yy - o["floor"]) / (self.h - o["floor"]), 0, 1)

    def put(self, x, y, c, on=None):
        if 0 <= x < self.w and 0 <= y < self.h:
            (self.px if on is None else on)[y, x] = (c[0], c[1], c[2], 255)

    def teeth(self, x0, x1, y, w, gap, h, seed, f=lambda x: 1.0):
        """Battlements: merlons with a cap stone."""
        for x in range(x0, x1):
            a = (x - x0) % (w + gap)
            if a >= w:
                continue
            for j in range(h):
                self.put(x, y - h + j, INK if a in (0, w - 1) or j == 0 else dim((176, 163, 150) if j == 1 else stone(x, y - h + j, seed), f(x)))

    def wall(self):
        """The city wall to either side."""
        o, top = self.o, self.o["wall"]
        for x in range(self.w):
            for y in range(top, o["floor"]):
                e = max(0, y - o["floor"] + 26) / 26
                self.put(x, y, INK if y == top else (172, 159, 146) if y < top + 3 else (62, 54, 52) if y == top + 3 else dim(stone(x, y, 1, .05 + e * .4), .92))
        self.teeth(self.cx % 17 - 17 - 3, self.w, top, 11, 6, 8, 1)

    def house(self):
        """The gatehouse between the towers."""
        o, cx, g, top = self.o, self.cx, self.o["tower"] - 4, self.o["house"]
        for x in range(cx - g, cx + g):
            for y in range(top, o["floor"]):
                self.put(x, y, INK if y == top else (180, 167, 152) if y < top + 3 else (58, 51, 49) if y == top + 3 else stone(x, y, 2, .25 if y > o["floor"] - 14 else 0))
        self.teeth(cx - g - 2, cx + g, top, 12, 6, 8, 2)

    def inside(self, x, y, r):
        """Within the arch grown to half its width r."""
        o = self.o
        d, ry, sy = abs(x - self.cx + .5), o["rise"] + r - o["gate"], o["arch"] + o["rise"]
        return d < r and y < o["floor"] and (y >= sy or (d / r) ** 2 + ((y - sy) / ry) ** 2 < 1)

    def gate(self):
        """A ring of long stones, oak doors, the portcullis drawn up over them."""
        o, cx, aw = self.o, self.cx, self.o["gate"]
        ry, sy, inside = o["rise"], o["arch"] + o["rise"], self.inside
        for y in range(o["floor"]):
            for x in range(cx - aw - 12, cx + aw + 12):
                if inside(x, y, aw):
                    n, k = (x - cx + 200) // 9, (x - cx + 200) % 9
                    jamb = not (inside(x - 4, y, aw) and inside(x + 4, y, aw) and inside(x, y - 5, aw))
                    f = (34, 21, 14) if k == 0 else (128, 84, 54) if k == 1 else (104, 66, 42) if rnd(n * 3) > .5 else (92, 58, 36)
                    if rnd(x * 31 + (y >> 2)) > .9:
                        f = dim(f, .76)
                    if x in (cx, cx - 1):
                        f = (18, 11, 8)
                    self.put(x, y, dim(f, .5 if jamb else .86))
                elif inside(x, y, aw + 8):
                    if y >= sy:
                        a, b = (o["floor"] - y) // 9, (o["floor"] - y) % 9
                    else:
                        v = math.atan2((y - sy) / ry, (x - cx) / aw) * 9 + 90
                        a, b = math.floor(v), v % 1 * 9
                    self.put(x, y, (66, 58, 55) if b < 1 else dim((176, 161, 146), .86 + .2 * rnd(a + (40 if x > cx else 0))))
        for y in range(o["floor"]):  # ink round the ring, inside and out
            for x in range(cx - aw - 12, cx + aw + 12):
                if any(not inside(x, y, r) and inside(x, y, r + e) for r, e in ((aw, 1.3), (aw + 8, 1.2))):
                    self.put(x, y, INK)
        for by in o["bands"]:  # iron bands, gold nails
            for x in range(cx - aw + 1, cx + aw):
                if inside(x, by, aw) and x not in (cx, cx - 1):
                    for j, c in enumerate(((104, 98, 96), (58, 54, 54), (58, 54, 54), (58, 54, 54), (24, 21, 20))):
                        self.put(x, by + j, c)
                    if (x - cx + 200) % 9 == 4:
                        self.put(x, by + 1, (205, 164, 84))
                        self.put(x, by + 2, (138, 106, 44))
        for s in (-7, 6):  # the ring pulls
            for a in range(24):
                self.put(int(cx + s + 3.6 * math.cos(a / 3.8) + .5), int(o["ring"] + 4 + 4 * math.sin(a / 3.8) + .5), (138, 106, 44) if a < 12 else GOLD)
        for y in range(o["arch"], o["grate"]):
            for x in range(cx - aw, cx + aw):
                if not inside(x, y, aw):
                    continue
                a, up = (x - cx + 203) % 9, o["grate"] - y
                bar, tip = a < 3, up <= 5
                if (bar and abs(a - 1) <= (up - 1) / 2.5) if tip else (bar or up % 9 < 3):
                    self.put(x, y, (116, 112, 114) if a == 0 or not bar and up % 9 == 2 else (36, 33, 35) if a == 2 else (74, 70, 73))
                elif not tip:
                    self.put(x, y, (30, 19, 14))

    def tower(self, s):
        """A round tower: courses squeezed towards its edges, a wider crown on corbels, a tiled cone, a flag."""
        o, r = self.o, self.o["tr"]
        tx, floor, crown = self.cx + s * (o["tower"] + r - 6), o["floor"], o["crown"]

        def shade(u):
            return 1.12 - .62 * u * u - s * .10 * u
        for x in range(-r, r + 1):
            u = x / (r + .5)
            sx = int(math.asin(u) * r * 1.15 + 100.5) - 100
            for y in range(crown, floor + 2):
                self.put(tx + x, y, INK if abs(x) == r else dim(stone(sx + 60, y, 5 + s, .3 if y > floor - 30 else .04), shade(u)))
        R = r + 4
        for x in range(-R, R + 1):
            u = x / (R + .5)
            sx = int(math.asin(u) * R * 1.1 + 100.5) - 100
            for y in range(crown, crown + 13):
                self.put(tx + x, y, INK if abs(x) == R or y == crown else dim((182, 168, 154), shade(u)) if y < crown + 3 else dim(stone(sx + 90, y, 9), shade(u) * 1.03))
            if (x + 200) % 7 < 4:
                for j in range(4):
                    self.put(tx + x, crown + 13 + j, INK if j == 3 else dim((150, 137, 126), shade(u) * (1 - j * .1)))
            else:
                self.put(tx + x, crown + 13, INK)
        self.teeth(tx - R, tx + R + 1, crown, 9, 5, 7, 7, lambda x: shade((x - tx) / R))
        ch, cr, cy = o["cone"], r - 1, crown - 5
        for y in range(ch):
            w = int(1.5 + (cr + 2) * math.pow(y / ch, 1.12))
            for x in range(-w, w + 1):
                u, tile = x / (w + .5), x + (y >> 2) * 3 + 90
                k = (1.12 - .55 * u * u - s * .12 * u) * (.66 if y % 4 == 3 else .8 if tile % 6 == 0 else 1) * (.92 + .16 * rnd((y >> 2) * 9 + tile // 6))
                self.put(tx + x, cy - ch + y, INK if abs(x) == w or y == ch - 1 else dim((168, 66, 50), k))
        for j in range(9):
            self.put(tx, cy - ch - j, PALE if j > 7 else (120, 92, 52))
        self.poles.append((tx, cy - ch - 8))
        for wx, wy, h in o["slits"]:
            for y in range(-1, h + 1):
                for x in range(-2, 3):
                    X, Y, side, end = tx + s * wx + x, wy + y, abs(x) == 2, y in (-1, h)
                    self.put(X, Y, (142, 130, 121) if side and end else (92, 82, 78) if side or end else (20, 15, 16))
                    if not side and not end:
                        self.windows.append((X, Y))
        for i in range(90 if o["ivy"] else 0):
            k, q = rnd(i + s * 50 + 200), rnd(i + 3)
            ix, iy = tx + s * (r - 3 - int(rnd(i + 9) * 15 * (1 - k * .55))), floor - int(k * o["ivy"])
            for a, b in ((0, 0), (1, 0), (0, 1), (-1, 0), (1, 1)):
                self.put(ix + a, iy + b, (40, 68, 40) if b else (96, 134, 66) if q > .6 else (66, 102, 52))

    def ground(self):
        """A cobbled road out of the gate, grass, the wall's shadow, bushes at its foot."""
        o, cx, aw, floor = self.o, self.cx, self.o["gate"], self.o["floor"]

        def course(d):
            return math.floor(math.log2((d + 5) / 5) * 5.2)
        for y in range(floor, self.h):
            d = y - floor
            z, row, seam_row = (d + 5) / 5, course(d), d > 0 and course(d - 1) != course(d)
            half = aw * .86 + d * o["spread"] + 2.4 * math.sin(y * .55) * z * .25
            shadow = min(1, .62 + d * .07)
            for x in range(self.w):
                off = abs(x - cx + .5)
                if off < half:
                    u = (x - cx) / z / 6.5 + (row & 1) * .5 + 90
                    f = (74, 62, 54) if (u % 1) * z * 6.5 < 1 or seam_row else dim((150, 132, 114), .84 + .3 * rnd(math.floor(u) * 5 + row * 23))
                    if abs(off - half * .42) < 1.6 * z:  # wheel ruts
                        f = dim(f, .84)
                    if off > half - 2 * z and rnd(x * 3 + y * 7) > .5:
                        f = (92, 104, 58)
                else:
                    q = rnd((x >> 1) * 3 + y * 19)
                    f = (126, 150, 74) if q > .84 else (96, 124, 62) if q > .5 else (80, 108, 56)
                    if rnd(x * 7 + (y >> 1) * 5) > .986:
                        f = (240, 214, 130) if rnd(x) > .5 else (226, 120, 104)
                self.put(x, y, dim(f, shadow))
        for x in range(self.w):
            if abs(x - cx) < aw + 9:
                self.put(x, floor, INK)
                continue
            h = 1 + int(rnd(x + 31) * 4)
            for j in range(h):
                self.put(x, floor - j, (112, 140, 70) if j == h - 1 else (62, 88, 48))
        for s in (-1, 1):
            for bx, r in o["bushes"]:
                for j in range(-r, 3):
                    for i in range(-r - 3, r + 4):
                        lump = math.hypot(i / (r + 3), j / r) + .16 * math.sin(i * 1.3 + bx) * math.cos(j * 1.1)
                        if lump > 1:
                            continue
                        lit = -j / r - i / r * .3 + rnd(i * 7 + j * 13 + bx) * .7
                        self.put(cx + s * bx + i, floor + 1 + j, (28, 42, 28) if lump > .88 else (118, 148, 74) if lit > .95 else (78, 110, 56) if lit > .4 else (52, 80, 44))

    def town(self, look):
        """Roofs, spires and the castle over the wall, in the hour's own colours."""
        out, o, cx = np.zeros((self.h, self.w, 4)), self.o, self.cx
        far, near, win = TOWN[look]
        foot = o["wall"] + 6

        def box(x, y, w, h, c):
            x0, x1 = int(x + .5), int(x + w + .5)
            out[max(0, int(y)):max(0, int(y + h)), max(0, x0):max(0, x1)] = c + (255,)

        def build(x, w, top, rh, p, keep, spire, seed):
            box(x, top, w, foot - top, p[0])
            box(x + w * .6, top, w * .4, foot - top, p[1])
            for j in range(rh):
                hw = (w / 2 + 1.5) * (j + 1) / rh if spire else w / 2 + 2 - (rh - j) * .55
                box(x + w / 2 - hw, top - rh + j, hw * 2, 1, p[2])
                box(x + w / 2 + hw * .2, top - rh + j, hw * .8, 1, p[3])
            for i in range(0, w if keep else 0, 5):
                box(x + i, top - 3, 3, 3, p[0])
            if spire:
                box(x + w / 2 - .5, top - rh - 4, 1, 4, p[3])
            for y in range(top + 4, foot - 3, 6):
                for i in range(2, w - 2, 5):
                    if rnd(seed + y * 3 + i * 7) > .62:
                        box(x + i, y, 1.6, 2, win)
        cy = o["castle"]
        for x, w, top, rh, keep, seed in ((-34, 68, 14, 0, 1, 1), (-13, 26, 0, 0, 1, 2), (-40, 11, 4, 13, 0, 3), (29, 11, 4, 13, 0, 4), (-21, 8, 3, 10, 0, 6), (13, 8, 3, 10, 0, 7), (-5, 10, -8, 11, 0, 5)):
            build(cx + x, w, cy + top, rh, far, keep, not keep, seed)
        for s in (-1, 1):
            for i, (x, w, h, spire) in enumerate(o["roofs"]):
                build(cx + s * x - w // 2, w, foot - 20 - h, 14 if spire else 8, near, 0, spire, 20 + i * 5 + s)
        return out

    def banner(self, px, bx, t):
        """Red cloth with a gold hem and the seal, swaying from its rod."""
        y0, h = self.o["banner"]
        for x in range(-9, 10):
            self.put(bx + x, y0 - 2, (206, 164, 84), px)
            self.put(bx + x, y0 - 1, (104, 74, 32), px)
        for y in range(h):
            sway = math.sin(TAU * t + y * .05 + bx) * y / h * 1.6
            for x in range(-7, 8):
                if y > h - 6 and abs(x) < (y - h + 6) * 1.2:
                    continue
                fold = math.sin(x * .9 + y * .06 + TAU * t) * 13
                c = (214, 168, 82) if abs(x) > 5 else (172 + fold, 48 + fold * .4, 40 + fold * .3)
                d = math.hypot(x, y - h * .42)
                if d < 4.8:
                    c = PALE if d > 3.2 else (214, 92, 62)
                self.put(math.floor(bx + x + sway + .5), y0 + y, c, px)

    def flag(self, px, x, y, t):
        for i in range(1, 15):
            w, h = math.sin(TAU * 3 * t - i * .55) * min(1.5, i * .18), 7 - i * .34
            for j in range(math.ceil(h)):
                self.put(x + i, math.floor(y + 1 + j + w + i * .12 + .5), (222, 96, 70) if j < 1 else GOLD if i < 3 else (182, 54, 44), px)

    def moving(self):
        """Where the banners and flags are drawn: name -> (x, y, right, bottom)."""
        o, out = self.o, {}
        for i, (x, y) in enumerate(self.poles):
            out["flag%d" % i] = (max(0, x), max(0, y - 2), min(self.w, x + 16), y + 14)
            if o["banner"]:
                out["banner%d" % i] = (x - 11, o["banner"][0] - 3, x + 12, sum(o["banner"]) + 2)
        return out

    def lit(self, px, look):
        a, L = np.array(AMBIENT[look]), self.light * FIRE[look]
        s = np.maximum(0, np.floor((L - .10) * 9 + self.bayer)) / 9
        rgb = px[..., :3] * (a * self.falloff[..., None] + s[..., None] * np.array((.98, .60, .24)))
        out = np.dstack([np.clip(np.floor(rgb / 4 + .5) * 4, 0, 255), px[..., 3]])
        if GLOW[look]:
            for x, y in self.windows:
                out[y, x, :3] = GLOW[look]
        return out

    def near(self, out, look):
        """Grass close to the camera on both sides of the road."""
        dark, edge = GRASS[look]
        start, rise = self.o["near"]
        for x in range(-3, self.w + 3):
            e = min(1, max(0, (abs(x - self.cx) - start) / rise))
            if e <= 0:
                continue
            b = e * 11 + 1.6 * math.sin(x * .15)
            top = int(b + (rnd(x + 77) * (3 + e * 9) if rnd(x + 5) > .4 else 0) + .5)
            for j in range(top):
                k = (j - b) / 7 if j > b else 0
                X = x + math.floor((rnd(x) - .5) * 4 * k * k + .5)
                if 0 <= X < self.w:
                    out[self.h - 1 - j, X] = (edge if j >= top - 2 and top - b > 3 else dark) + (255,)

    def frames(self, look):
        """The whole gate at each of its N frames (RGBA, the sky see-through)."""
        town, out = self.town(look), []
        for i in range(N):
            px, t = self.px.copy(), i / N
            for x, y in self.poles:
                if self.o["banner"]:
                    self.banner(px, x, t)
                self.flag(px, x, y, t)
            a = self.lit(px, look)
            behind = a[..., 3] == 0
            a[behind] = town[behind]
            self.near(a, look)
            out.append(Image.fromarray(a.astype(np.uint8), "RGBA"))
        return out


def _look(tall, look):
    """One look's loops: the still, then the moving places over it."""
    gate = Gate(tall)
    frames = gate.frames(look)
    a = np.stack([np.asarray(f) for f in frames])
    still, rest = a[0].copy(), a.max(axis=0) != a.min(axis=0)
    still[a[..., 3].min(axis=0) == 0] = 0  # where the sky ever shows through, only the loops draw
    name = "citygate_%s%s" % (look, "_tall" if tall else "")
    loops = [(name, 0, 0, FPS, [Image.fromarray(still, "RGBA")])]
    for part, box in gate.moving().items():
        rest[box[1]:box[3], box[0]:box[2]] = False
        loops.append(("%s_%s" % (name, part), box[0], box[1], FPS, [f.crop(box) for f in frames]))
    assert not rest.any(), "city gate: something moves outside moving()"
    return {"citygate_living_%s%s" % (look, "_portrait" if tall else ""): {"scene_w": gate.w, "scene_h": gate.h, "loops": loops}}


FIRE_W, FIRE_H, FIRE_FOOT = 28, 66, 33  # a brazier's frame; the flames stand on its row FIRE_FOOT


def _flames(seed, n, lead=60):
    """Heat rising and cooling, 20 x 34 cells a frame; the last frames ease into the first, so it loops."""
    r = np.random.RandomState(seed)
    f, out = np.zeros((34, 20)), []
    cool = np.abs(np.arange(20) - 9.5) * .0045
    for _ in range(lead + n + n // 3):
        f[33] = 0
        f[33, 3:17] = .8 + .2 * r.rand(14)
        for y in range(33):  # each row from the one under it, the lowest from the last frame's
            src = np.clip(np.arange(20) + r.randint(-1, 2, 20), 0, 19)
            f[y] = np.maximum(0, f[y + 1][src] - r.rand(20) * .06 - cool)
        out.append(f.copy())
    out, blend = out[lead:], n // 3
    for i in range(blend):  # the frames past the end fade out over the first ones
        k = (i + 1) / (blend + 1)
        out[i] = out[i] * k + out[n + i] * (1 - k)
    return out[:n]


def _brazier(heat):
    im = Image.new("RGBA", (FIRE_W, FIRE_H))
    p = im.load()
    for y in range(34):
        for x in range(20):
            v = heat[y, x] + (BAYER[y % 4, x % 4] - .5) * .06
            if v >= .1:
                p[4 + x, y] = (255, 240, 196, 255) if v > .74 else (255, 211, 94, 255) if v > .58 else (255, 154, 46, 255) if v > .42 else (226, 84, 28, 255) if v > .26 else (140, 34, 16, 190)

    def box(x, y, w, h, c):
        for j in range(h):
            for i in range(w):
                p[14 + x + i, FIRE_FOOT + y + j] = c + (255,)
    box(-10, 0, 20, 1, (106, 98, 94))
    box(-10, 1, 20, 4, (43, 38, 36))
    box(-8, 5, 16, 2, (35, 31, 29))
    box(-5, 7, 10, 1, (26, 22, 21))
    for a in (-8, -4, 0, 4, 8):
        box(a - 1, 2, 1, 2, (255, 154, 46))
    legs = FIRE_H - FIRE_FOOT - 8
    for j in range(legs):
        k = int(j * .22 + .5)
        box(-4 - k, 8 + j, 2, 1, (43, 38, 36))
        box(2 + k, 8 + j, 2, 1, (29, 25, 24))
    box(-1, 8, 2, legs - 1, (35, 31, 29))
    return im


def fires():
    """The braziers, each on its own beat with its own sparks (so a spec each: "embers" takes one place)."""
    sheets = [[_brazier(h) for h in _flames(seed, N)] for seed in (5, 6)]
    out = {}
    for tall, o in PLACES.items():
        for i in (0, 1):
            x, top = o["w"] // 2 + (-1, 1)[i] * o["brazier"], o["floor"] - 24
            out["citygate_fire%d%s" % (i, "_portrait" if tall else "")] = {
                "scene_w": o["w"], "scene_h": o["h"], "loops": [("citygate_fire%d" % i, x - 14, top - FIRE_FOOT, FPS, sheets[i])],
                "embers": {"count": 14, "x0": x - 7, "x1": x + 7, "y_from": top - 8, "y_to": top - 110, "colours": ["#ffd678", "#ffb040", "#ff8a32"]}}
    return out


def calls():
    """Everything drawn here, as jobs.run calls."""
    return [(_look, tall, look) for tall in (False, True) for look in LOOKS] + [(fires,)]


def preview(look, tall, sky):
    """The gate at one look over a sky of its size, its braziers burning (the contact sheet)."""
    im = sky.copy()
    for _, x, y, _, frames in _look(tall, look).popitem()[1]["loops"]:
        im.alpha_composite(frames[0], (x, y))
    burning = fires()
    for i in (0, 1):
        for _, x, y, _, frames in burning["citygate_fire%d%s" % (i, "_portrait" if tall else "")]["loops"]:
            im.alpha_composite(frames[0], (x, y))
    return im
