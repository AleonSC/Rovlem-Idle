"""Fishing's deep waters, redrawn: the Abyssal Trench, and Leviathan's Pool further down the same trench."""

import math
import random

import numpy as np

from kit import (TAU, V, Water, _new, anemone, arr, c, conga, crags, dsin, fbm, fish, flow, hazed, limb, mixc, noise, put,  # noqa: F401
                 ramp, rock, rockface, shade, sin, smooth, staghorn, tubes)
from art.living_combat import ridge

TEAL, VIOLET, BLUE, ROSE = "#42e8d0", "#b47aff", "#5ac8ff", "#ff7ab0"


def f(col):
    return tuple(v / 255 for v in c(col))


class Trench(Water):
    """far below the light: living walls, smoking vents and tube worms, a whale's bones, jellyfish, a lure in the dark"""
    column = ("#1c5470", "#0c2e48", "#07182a", "#030a14")
    light = "#7cc8e8"
    sun, ceil, bed = .50, 0, 116
    amb = (.50, .62, .80)
    net_k, ray_k, ray_n = 0, .13, 7
    WALL = "050a12 0a1622 12263a 1e3c54 34607a 5c94a8"
    FAR = "#0c2a42"
    GLOW = (TEAL, VIOLET, BLUE)
    JELLY = ((300, 62, 15, BLUE, 0.0), (142, 50, 8, VIOLET, .35), (350, 34, 6, TEAL, .6), (106, 84, 5, BLUE, .8), (232, 36, 6, VIOLET, .15))
    VENTS = ((136, 136, 34, 1), (156, 140, 20, 2), (298, 139, 28, 3))

    def build(self, p):
        r = self.rng
        self.wall_life = []
        for k, (off, haze, lit, seed) in enumerate(((44, .72, .1, 1), (20, .46, .3, 2), (0, 0, 1, 3))):  # walls beyond walls
            for side in (0, 1):
                self.wall(p, side, off, haze, lit, seed * 10 + side, r)
            if k == 0:
                crags(p, 51, self.WALL, ridge(91, 116, (5, 12), (17, 8), (60, 3)), self.FAR, .66, .1)
            if k == 1:
                self.floor(p, "060c14 0c1824 162a3a 223e50 34586a", far=self.FAR, k=.7, rip=.3, grain=.4, seed=11)
                self.props(p, r)
        for i in range(26):  # rubble at the feet of the walls
            side = i % 2
            x, y, w = (r.uniform(10, 96) if side else V.w - r.uniform(10, 96)), r.uniform(130, 148), r.randint(7, 20)
            p.tree((rock(w, int(w * .6), i % 9, self.WALL, 6), w // 2), x, y, .9)

    def edge(self, side, off, seed):
        """How far a wall reaches in, per row: shelves over hollows."""
        y = np.arange(V.h, dtype=np.float64)
        w = 40 + off + 30 * (noise(seed, 0, y, 9, 34) - .5) * 2 + 9 * (noise(seed + 3, 0, y, 9, 9) - .5) * 2
        w = w + 5 * (noise(seed + 6, 0, y, 9, 4) - .5) * 2
        return w + np.where(y > 104, (y - 104) * .55, 0) + np.where(y < 24, (24 - y) * .5, 0)

    def wall(self, p, side, off, haze, lit, seed, r):
        e = self.edge(side, off, seed)
        x = np.arange(V.w)
        x = x if side == 0 else V.w - 1 - x
        mask = x[None, :] < e[:, None]
        w = int(e.max()) + 1
        m = mask[:, :w] if side == 0 else mask[:, -w:]
        im = rockface(m, "wall%d" % seed, ramp(self.WALL), 12, None, .9)
        if haze:
            im = hazed(im, self.FAR, haze)
        p.stamp(im, 0 if side == 0 else V.w - w, 0, lit)
        if haze > .6:
            return
        n = 26 if haze else 40
        for _ in range(n):  # what grows on the shelves
            y = r.randrange(12, 140)
            tip = e[y]
            shelf = e[max(0, y - 4)] < tip - 1
            d = r.uniform(0, 5) if shelf or r.random() < .6 else r.uniform(5, 34)
            xx = (tip - 1 - d) if side == 0 else V.w - tip + d
            self.wall_life.append((xx, y, r.choice(self.GLOW), r.random(), r.randrange(4), 1 if side == 0 else -1, haze))

    def props(self, p, r):
        self.bones(p, 226, 136)
        for x, y, h, s in self.VENTS:
            self.vent(p, x, y, h, s)

    def vent(self, p, x, y, h, seed):
        """A chimney the hot water built."""
        shade(p, x, y, h * .8, 6, .5)
        g = np.mgrid[0:h, 0:h][::-1]
        u = (g[0] - h / 2 + .5) / (h / 2)
        k = g[1] / h
        half = .16 + .74 * k * k + .10 * (noise(seed, g[0] * 0 + 5, g[1] * 1.0, 9, 5) - .5)
        lean = .10 * np.sqrt(np.clip(1 - k, 0, 1))
        im = rockface(np.abs(u - lean) < half, "vent%d" % seed, ramp("120c10 2a1a1c 48302c 6c4a3c 947058 c49c78"), 6, None, .8)
        p.stamp(im, x - h // 2, y - h + 1, 1)
        mx = x + lean[0, 0] * h / 2
        p.line([(mx - h * .07, y - h + 1), (mx + h * .07, y - h + 1)], "#ff8c3c", .8, 1)
        for i in range(int(h * .5)):  # cracks that glow
            yy = y - h + 3 + i
            if noise(seed + 9, 0, i * 2, 9, 5) > .5:
                p.dot(mx + 2 * math.sin(i * .8 + seed), yy, "#ff6a24" if i < h * .25 else "#a83818", .7 * (1 - i / h), 1)

    def bones(self, p, x, y):
        """What the whale left: skull, spine and ribs, half in the silt."""
        dk, md, hi = "#3c5058", "#7c969c", "#cce0dc"
        shade(p, x + 6, y + 1, 58, 7, .55)
        spine = [(x - 26 + i * 6, y - 13 - 9 * math.sin((i + 2) / 15 * math.pi) + max(0, i - 8) * 1.5) for i in range(14)]
        for i, (a, b) in enumerate(spine[1:9]):  # far ribs
            p.line([(a + 3, b + 1), (a + 9, b + 7), (a + 8, y - 1)], dk, 0, .8)
        for i, (a, b) in enumerate(spine):
            w = 2.6 - i * .12
            p.ell(a - w, b - w * .8, a + w, b + w * .8, md, 0, 1)
            p.line([(a - 1, b - w * .8), (a + 1, b - w * .8)], hi, 0, 1)
            p.line([(a, b - 1), (a - 1, b - 4)], md, 0, 1)
        for i, (a, b) in enumerate(spine[1:9]):  # near ribs, bowed
            h = y + 2 - b
            q = [(a, b), (a - 5, b + h * .32), (a - 6, b + h * .66), (a - 3, y + 2 - (i == 5) * 6)]
            p.line([(u + 1, v) for u, v in q], dk, 0, 1)
            p.line(q, hi if i % 2 else "#a8c0c0", 0, 1)
        sx, sy = x - 42, y - 5  # the skull, long-jawed
        p.poly([(sx + 16, sy - 9), (sx + 6, sy - 11), (sx - 2, sy - 6), (sx - 25, sy + 1), (sx - 25, sy + 3), (sx - 2, sy + 1), (sx + 13, sy + 2)], md, 0, 1)
        p.line([(sx + 14, sy - 9), (sx + 6, sy - 11), (sx - 2, sy - 6), (sx - 25, sy + 1)], hi, 0, 1)
        p.ell(sx + 5, sy - 6, sx + 10, sy - 2, "#0a141c", 0, 1)
        p.poly([(sx - 24, sy + 6), (sx - 4, sy + 6), (sx + 12, sy + 3), (sx + 10, sy + 7), (sx - 5, sy + 9)], dk, 0, 1)
        p.line([(sx - 24, sy + 5), (sx - 4, sy + 5), (sx + 12, sy + 2)], "#a8c0c0", 0, 1)

    # -------------------------------------------------------------- what moves
    def growth(self, p, t):
        for x, y, col, ph, kind, s, hz in self.wall_life:
            b = .5 + .5 * sin(t + ph)
            hi = mixc(col, "#ffffff", .5 * b)
            if hz:
                p.dot(x, y, mixc(col, self.FAR, .5), .15 + .35 * b, .3)
                continue
            if kind == 0:  # glowing polyps
                for i, (a, u) in enumerate(((0, 0), (s * 2, 1), (-s, 2), (s, -2))):
                    p.dot(x + a, y + u, col if i else hi, .35 + .5 * b, 1)
            elif kind == 1:  # a frond of light
                q = [(x + s * i * 1.1, y - i * .9 + 1.2 * sin(t + ph + i * .07) * i / 6) for i in range(8)]
                p.line(q, mixc(col, "#0a1622", .5), .15 + .2 * b, 1)
                p.dot(q[-1][0], q[-1][1], hi, .5 + .5 * b, 1)
                p.dot(q[4][0], q[4][1], col, .4 * b + .2, 1)
            elif kind == 2:  # a cap, like a mushroom
                p.line([(x, y + 4), (x + s * 2, y)], "#2c4c60", 0, 1)
                p.line([(x - 2 + s * 2, y), (x + 2 + s * 2, y)], col, .3 + .4 * b, 1)
                p.line([(x - 1 + s * 2, y - 1), (x + 1 + s * 2, y - 1)], hi, .4 + .5 * b, 1)
            else:
                p.dot(x, y, hi, .3 + .7 * b, 1)

    def worms(self, p, t, x, y, n, seed, h=(10, 22)):
        """Tube worms: white pipes, red plumes that draw in and out."""
        r = random.Random(seed)
        for i in sorted(range(n), key=lambda i: -abs(i - n / 2)):
            u = (i - (n - 1) / 2)
            hh, ph = r.uniform(*h) * (1 - abs(u) / n * .8), r.random()
            bx, tx = x + u * 2.3, x + u * 3.2 + 1.3 * sin(t + ph)
            p.line([(bx, y), ((bx + tx) / 2 + u * .2, y - hh * .5), (tx, y - hh)], "#54707c", 0, 1, 2)
            p.line([(bx, y), ((bx + tx) / 2 + u * .2, y - hh * .5), (tx, y - hh)], "#c4d8d8", 0, 1, 1)
            k = 1 - .75 * smooth(.6, .95, sin(t + ph * 1.7))
            top = y - hh
            dk, md, hi = self.PLUME
            n_ = int(6.5 * k + r.random())
            for q in range(n_):  # a feather: barbs off a bright quill
                w = (1.8 if 0 < q < n_ - 1 else .6) * (.6 + .4 * k)
                p.line([(tx - w, top - q), (tx + w, top - q)], dk if q % 2 else md, .22 + .1 * (q % 2), 1)
            p.line([(tx, top), (tx, top - max(1, n_))], hi, .5, 1)

    def jelly(self, p, x, y, r, col, ph, t):
        b = sin(t * 2 + ph)
        x, y = x + 5 * sin(t + ph), y - 4 * sin(t + ph + .2) - b
        w, h = r * (1 + .13 * b), r * (.86 - .13 * b)
        rim, dk = mixc(col, "#ffffff", .6), mixc(col, "#061220", .55)
        n = max(3, int(r * .8))
        for i in range(n):  # the long threads
            u = (i - (n - 1) / 2) / (n / 2)
            ln = r * (2.0 + .7 * math.sin(i * 2.3))
            q = [(x + u * w * (.8 - .25 * j / 6) + 1.6 * math.sin(TAU * (t * 2 + ph) - j * .9 + i * .5) * j / 6, y + ln * j / 6) for j in range(7)]
            p.line(q, dk if i % 2 else mixc(col, "#061220", .3), .35, .5)
        if r > 7:
            for i in (-1, 0, 1):  # frilled arms
                q = [(x + i * w * .24 + 1.4 * math.sin(TAU * (t * 2 + ph) - j * .8 + i) * j / 5, y + r * 1.35 * j / 5) for j in range(6)]
                p.line(q, mixc(col, "#ffffff", .3), .45, .5, 2)
        dome = [(x - w * math.cos(math.pi * i / 14), y - h * math.sin(math.pi * i / 14)) for i in range(15)]
        p.poly(dome, mixc(col, "#0a2038", .45), .45, .5)
        p.poly([(a * .62 + x * .38, b_ * .7 + y * .3 - h * .06) for a, b_ in dome], mixc(col, "#0a2038", .15), .6, .5)
        p.line(dome, rim, .75, .5)
        for i in range(int(w * 2 / 3) + 1):  # the skirt's scallops
            p.dot(x - w + i * 3, y + (1 if i % 2 else 0), rim, .8, .5)
        p.line([(x - w * .5, y - h * .55), (x - w * .15, y - h * .8)], "#ffffff", .9, .5)

    def lure(self, p, x, y, t):
        """Something with a lamp, out in the dark: when it brightens you see the teeth."""
        k = smooth(-.1, .9, sin(t + .62))
        far = "#07182a"
        body, edge = mixc("#24465c", far, 1 - .85 * k), mixc("#78b4c0", far, 1 - .8 * k)
        x += 2 * sin(t)
        if k > .02:
            p.poly([(x + 32, y - 4), (x + 25, y), (x + 32, y + 6)], body, 0, .8)
            p.ell(x + 1, y - 10, x + 27, y + 11, body, 0, .8)
            p.poly([(x + 2, y - 3), (x - 3, y - 6), (x + 6, y - 10), (x + 14, y - 10)], body, 0, .8)
            p.poly([(x + 3, y + 4), (x - 5, y + 7), (x + 4, y + 11), (x + 14, y + 11)], body, 0, .8)
            p.poly([(x - 3, y - 5), (x + 10, y), (x - 4, y + 6), (x + 2, y)], "#02060c", 0, .8)
            for i in range(5):
                p.line([(x - 1 + i * 2.2, y - 4 + i * .8), (x - 1 + i * 2.2, y - 1 + i * .3)], mixc("#e4f4f0", far, 1 - k), 0, .8)
                p.line([(x - 2 + i * 2.2, y + 5 - i * .9), (x - 2 + i * 2.2, y + 2 - i * .3)], mixc("#e4f4f0", far, 1 - k), 0, .8)
            p.line([(x - 3, y - 6), (x + 5, y - 10), (x + 12, y - 11), (x + 21, y - 8), (x + 26, y - 1), (x + 32, y - 4)], edge, 0, .8)
            p.line([(x - 5, y + 7), (x + 4, y + 11), (x + 14, y + 11), (x + 22, y + 8), (x + 26, y + 2), (x + 32, y + 6)], mixc(edge, far, .45), 0, .8)
            for i in range(3):  # fins
                p.line([(x + 15 + i, y + 1 + i * 2), (x + 21 + i, y + 2 + i * 2.5)], edge, 0, .8)
                p.line([(x + 17 + i * 3, y - 10 + i), (x + 20 + i * 3, y - 14 + i * 1.5)], mixc(edge, far, .3), 0, .8)
            p.dot(x + 9, y - 5, mixc("#d8fff0", far, 1 - k), .5 * k, .8)
        p.line([(x + 9, y - 10), (x + 4, y - 18), (x - 5, y - 17), (x - 9, y - 11)], mixc("#5c8c9c", far, .75 - .6 * k), 0, .8)
        p.ell(x - 11, y - 12, x - 8, y - 9, mixc("#a4ffe0", far, .5 - .5 * k), .3 + .7 * k, .8)
        return x - 9.5, y - 10.5, k

    LURE = (196, 84)
    PLUME = ("#8c1430", "#e43850", "#ffa4b0")

    def dyn(self, p, t):
        self.lamp = self.lure(p, *self.LURE, t)
        self.growth(p, t)
        self.worms(p, t, 112, 141, 7, 3)
        self.worms(p, t, 180, 144, 5, 4, (8, 15))
        self.worms(p, t, 322, 143, 8, 5)
        self.worms(p, t, 276, 145, 4, 6, (7, 13))
        for j in self.JELLY:
            self.jelly(p, *j, t)
        for i in range(5):  # white crabs at the bones
            x = 206 + i * 17 + 5 * sin(t + i * .23)
            y = 141 + (i * 3 % 5)
            p.line([(x - 2, y), (x + 2, y)], "#dce8e8", .05, 1)
            p.dot(x - 3, y + int(t * 12 + i) % 2, "#a8bcc0", 0, 1)
            p.dot(x + 3, y + int(t * 12 + i + 1) % 2, "#a8bcc0", 0, 1)

    def lights(self, t):
        out = [(x, y - h * .8, 58, 44, (1.0, .46, .18), .95 * (1 + .12 * sin(t * 3 + s * .3)), .16) for x, y, h, s in self.VENTS]
        for x, y, r, col, ph in self.JELLY:
            x, y = x + 5 * sin(t + ph), y - 4 * sin(t + ph + .2)
            out.append((x, y, r * 4.6, r * 4.2, f(col), .8, .10 + .03 * sin(t * 2 + ph)))
        x, y, k = self.lamp
        out.append((x, y, 46, 36, f("#8cffd8"), 1.1 * k, .22 * k))
        return out

    def smoke(self, rgb, L, t, x, y, seed, h=112, dark="#0c0a10", hot="#5c3426"):
        """Black smoke boiling up off a chimney, lit from under."""
        up = np.clip((y - V.Y) / h, 0, 1)
        lean = x + 16 * up * up + 5 * up * dsin(up * 7 - TAU * t)
        q = np.clip(1 - np.abs(V.X - lean) / (3 + 24 * np.sqrt(up)), 0, 1)
        n = flow(seed, t, 6, -62, 70, 12)
        k = smooth(.42, .74, n * .8 + q * .42 - up * .24) * smooth(0, .3, q) * (V.Y < y) * (1 - up) ** .5
        lit = np.clip((n - np.roll(n, 2, 0)) * 5 + .35, 0, 1) * np.clip(1 - up * 1.7, 0, 1)
        col = arr(dark) + (arr(hot) * 1.5 - arr(dark)) * lit[..., None] + arr("#1c2c3c") * (up * .7)[..., None]
        return rgb * (1 - k[..., None] * .85) + col * (k * .85)[..., None]

    def air(self, rgb, L, t):
        for x, y, h, s in self.VENTS:
            rgb = self.smoke(rgb, L, t, x + 1, y - h, 40 + s)
        return rgb

    def post(self, d, t):
        self.motes(d, t, 150, ("#4c6c84", "#b4d4e4"), fall=26, y1=146, sway=3)
        for x, y, h, s in self.VENTS:  # sparks in the smoke
            for i in range(5):
                q = (t + i * .2 + s * .1) % 1
                if q < .6:
                    d.point((x + 2 + 5 * math.sin(i * 2 + q * 5), y - h - q * 34), fill=c("#ffb45c" if q < .25 else "#c8501c"))


class Pool(Trench):
    """the same trench, lower still: a drowned temple, its runes alight, and the Leviathan winding through it"""
    column = ("#2c3c7c", "#1a2358", "#0e1236", "#050618")
    light = "#a8a0ff"
    amb = (.58, .56, .86)
    WALL = "07060f 100e20 1e1a38 332c56 56487e 8c7cb4"
    FAR = "#1a2050"
    GLOW = (VIOLET, ROSE, BLUE)
    JELLY = ((92, 40, 7, VIOLET, .35), (350, 36, 6, ROSE, .6), (212, 30, 5, BLUE, .15))
    VENTS = ()
    PLUME = ("#5c2494", "#b454e0", "#f0c0ff")

    def props(self, p, r):
        x, y = np.meshgrid(np.arange(V.w), np.arange(V.h))
        self.coil(p)
        self.temple(p)

    # the serpent: a path, and for every pixel near it how far along (s) and across (d) it lies
    def coil(self, p):
        pts = []
        for i in range(520):
            k = i / 519
            if k < .5:
                q = k / .5
                pts.append((34 + 128 * q, 96 - 66 * math.sin(q * math.pi) + 24 * q))
            else:
                q = (k - .5) / .5
                pts.append((162 + 106 * q, 120 + 14 * math.sin(q * math.pi) - 50 * q * q))
        s = [0.0]
        for (a, b), (e, g) in zip(pts, pts[1:]):
            s.append(s[-1] + math.sqrt((e - a) ** 2 + (g - b) ** 2))
        best, along, across = np.full((V.h, V.w), 1e9), np.zeros((V.h, V.w)), np.zeros((V.h, V.w))
        for i, (a, b) in enumerate(pts):
            e, g = pts[min(519, i + 1)]
            a0, b0 = pts[max(0, i - 1)]
            n = math.sqrt((e - a0) ** 2 + (g - b0) ** 2) or 1
            nx, ny = (g - b0) / n, -(e - a0) / n   # to the back of the beast
            d = np.sqrt((V.X - a) ** 2 + (V.Y - b) ** 2)
            m = d < best
            best = np.where(m, d, best)
            along = np.where(m, s[i], along)
            across = np.where(m, (V.X - a) * nx + (V.Y - b) * ny, across)
        self.s, self.d, self.best, self.len = along, across, best, s[-1]
        self.fat = 6 + 9 * np.clip(along / self.len, 0, 1) ** .6

    def serpent(self, p, t):
        s, d, fat = self.s - 24 * t, self.d, self.fat   # the scales slide along the coil: 24 px a loop, 3 rows of them
        u = d / fat                                       # -1 belly .. 1 back
        inside = (self.best <= fat) & (self.s > 1)
        row = np.floor((u + 1) * 3.5)
        sc = ((s / 8 + row * .5) % 1)
        arc = np.abs(sc - .5) * 2
        fr = ((u + 1) * 3.5) % 1
        v = .34 + .34 * u - .24 * u * u * u
        v = v + np.where(fr > .30 + .55 * (1 - arc * arc), -.16, .05) + np.where((fr < .2) & (arc < .5), .10, 0)
        belly = u < -.45
        v = np.where(belly, .40 + .30 * (u + .45) + np.where((s / 4) % 1 < .3, -.18, .06), v)
        cols = np.array(ramp("0a1230 142250 1e3c74 2a6494 44a0b0 8ce4cc"), np.float64)
        bel = np.array(ramp("20183c 40305c 68507c 9c80a0 d4b8c4 f4e4dc"), np.float64)
        v = np.clip(v, 0, .999) * 6
        rgb = np.where(belly[..., None], bel[v.astype(int)], cols[v.astype(int)])
        hz = np.clip(.62 - self.s / self.len * .75, 0, .62)[..., None]
        rgb = rgb * (1 - hz) + arr(self.FAR) * hz
        # a sail along its back: spines with skin between, travelling with the scales
        tall = 7 + 7 * np.clip(self.s / self.len, 0, 1)
        q = (s / 12) % 1
        fin = (d > fat - 1) & (d < fat + tall * (1 - .55 * q)) & (self.best < fat + tall) & (self.s > 14) & (self.s < self.len - 14)
        fc = np.where((q < .16)[..., None], arr("#7cf0e0"), arr("#3c4c9c") + (arr("#8c5cd0") - arr("#3c4c9c")) * np.clip((d - fat) / tall, 0, 1)[..., None])
        fc = fc * (1 - hz) + arr(self.FAR) * hz
        put(p, fc, fin, .6, .10)
        put(p, rgb, inside, .8)
        lamp = inside & (np.abs(u - .02) < .10) & ((s / 24) % 1 < .10)  # lights down its side
        put(p, arr("#7cfff0"), lamp, .8, .75)
        self.head(p, 272, 76, t)

    def head(self, p, x, y, t):
        """The head, turned to you: brow, crest, long jaw, an eye that opens."""
        y += 1.5 * sin(t)
        jaw = 2.5 + 2 * sin(t + .1)
        dk, md, lt, hi = "#142250", "#1e3c74", "#2e6c9a", "#5cc4c0"
        p.poly([(x - 20, y + 5), (x + 6, y + 9), (x + 32, y + 8 + jaw), (x + 44, y + 7 + jaw), (x + 42, y + 11 + jaw), (x + 24, y + 16 + jaw), (x + 2, y + 18), (x - 16, y + 16)], "#40305c", 0, .9)  # the lower jaw
        p.line([(x - 14, y + 16), (x + 2, y + 18), (x + 24, y + 16 + jaw), (x + 42, y + 11 + jaw)], "#9c80a0", 0, .9)
        p.poly([(x + 2, y + 6), (x + 42, y + 4), (x + 40, y + 8 + jaw), (x + 8, y + 11)], "#2c0c28", 0, .7)
        for a, ln in ((10, 3), (16, 4), (22, 5), (28, 4), (34, 5), (39, 4)):
            p.poly([(x + a - 1, y + 5), (x + a + 2, y + 5), (x + a, y + 5 + ln)], "#f0f4e4", .10, 1)
            p.poly([(x + a + 2, y + 10 + jaw * a / 40), (x + a + 5, y + 10 + jaw * a / 40), (x + a + 4, y + 10 + jaw * a / 40 - ln * .8)], "#d0d4cc", .08, 1)
        for i, (a, b, ln) in enumerate(((-22, -2, 17), (-17, -9, 21), (-9, -14, 20), (0, -15, 14))):  # the crest
            w = 1.2 * sin(t + i * .12)
            tip = (x + a - ln * .85, y + b - ln * .62 + w)
            p.poly([(x + a - 2, y + b + 6), tip, (x + a + 6, y + b + 1)], ("#3c4c9c", "#6c4cb4")[i % 2], .05, .9)
            p.line([(x + a + 5, y + b + 1), tip], "#7cf0e0", .15, .9)
        p.poly([(x - 24, y - 4), (x - 14, y - 12), (x + 2, y - 15), (x + 14, y - 10), (x + 30, y - 5), (x + 45, y - 2), (x + 47, y + 3), (x + 42, y + 6), (x + 10, y + 7), (x - 12, y + 13), (x - 24, y + 12)], md, 0, .9)
        p.poly([(x - 14, y - 11), (x + 2, y - 14), (x + 14, y - 9), (x + 30, y - 4), (x + 45, y - 1), (x + 28, y + 1), (x + 10, y - 3), (x - 8, y - 5)], lt, 0, .9)
        p.line([(x - 14, y - 12), (x + 2, y - 15), (x + 14, y - 10), (x + 30, y - 5), (x + 45, y - 2)], hi, .05, .9)
        for i in range(16):  # cheek scales
            a, b = -18 + i % 4 * 5 + (i // 4) % 2 * 2, 0 + i // 4 * 3
            p.line([(x + a, y + b), (x + a + 1, y + b + 1), (x + a + 3, y + b)], dk, 0, .9)
        p.poly([(x + 36, y - 1), (x + 40, y - 2), (x + 41, y)], "#0a1230", 0, .9)
        o = 4.2 * (1 - smooth(.86, 1.0, sin(t + .45)))  # a slow blink
        self.eye = (x + 9, y - 3, o / 4.2)
        p.ell(x + 2, y - 8, x + 16, y + 2, "#0a1230", 0, .9)
        if o > .6:
            p.ell(x + 3, y - 3 - o, x + 15, y - 3 + o, "#ff9c1c", .9, 1)
            p.ell(x + 5, y - 3 - o * .75, x + 13, y - 3 + o * .75, "#ffe05c", 1, 1)
            p.poly([(x + 9, y - 3 - o), (x + 11, y - 3), (x + 9, y - 3 + o), (x + 8, y - 3)], "#180818", 0, .1)
            p.dot(x + 6, y - 5, "#ffffff", 1, 1)
        p.line([(x, y - 7), (x + 7, y - 10), (x + 18, y - 6)], dk, 0, .9, 2)

    # the temple
    def column_(self, p, x, y, h, w, seed, lean=0.0, cap=True):
        cols = ramp("120e24 241e42 3e3664 625890 9088bc c4c0e0")
        r = random.Random(seed)
        shade(p, x, y, w * 1.4, 4, .3)
        for i in range(int(h)):
            k = i / h
            for j in range(-w // 2, w // 2 + 1):
                u = j / (w / 2)
                v = .62 - .42 * u + (.12 if (j + 99) % 3 == 0 else -.08)
                if i % 17 == 0:
                    v -= .3
                if i > h - 5 and not cap and r.random() < (i - h + 6) / 6 + .15 * math.sin(j * 1.7):
                    continue
                p.dot(x + j + lean * k, y - i, cols[max(0, min(5, int(v * 6)))], 0, .9)
        for a, b, q in ((w * .8, 3, 3), (w * .66, 6, 2)):
            p.rect(x - a, y - b, x + a, y - b + q, cols[3], 0, .9)
            p.line([(x - a, y - b), (x + a, y - b)], cols[5], 0, .9)
        if cap:
            xx = x + lean
            p.rect(xx - w * .7, y - h - 1, xx + w * .7, y - h + 1, cols[3], 0, .9)
            p.rect(xx - w * .95, y - h - 4, xx + w * .95, y - h - 2, cols[4], 0, .9)
            p.line([(xx - w * .95, y - h - 4), (xx + w * .95, y - h - 4)], cols[5], 0, .9)

    def temple(self, p):
        cols = ramp("120e24 241e42 3e3664 625890 9088bc c4c0e0")
        for i, (a, b) in enumerate(((150, 350), (160, 340), (170, 330))):  # steps
            y = 142 - i * 4
            p.rect(a, y, b, y + 4, cols[2], 0, .9)
            p.line([(a, y), (b, y)], cols[4], 0, .9)
            for x in range(a + (i * 7) % 12, b, 17):
                p.line([(x, y + 1), (x, y + 4)], cols[1], 0, .9)
        self.columns = ((184, 131, 62, 11, 1, 0, True), (318, 131, 88, 11, 2, 0, True))

    def front(self, p):
        for x, y, h, w, s, lean, cap in ((190, 132, 40, 11, 1, 0, False), (326, 132, 96, 11, 2, 0, True), (116, 142, 58, 13, 3, -3, False), (356, 141, 30, 11, 4, 0, False)):
            self.column_(p, x, y, h, w, s, lean, cap)
        cols = ramp("120e24 241e42 3e3664 625890 9088bc c4c0e0")
        shade(p, 236, 146, 32, 5, .5)  # a drum fallen from the broken one
        p.poly([(212, 136), (252, 139), (252, 149), (212, 146)], cols[2], 0, 1)
        for i, q in enumerate((3, 5, 4, 2, 1)):
            p.line([(212, 136 + i * 2), (252, 139 + i * 2)], cols[q], 0, 1)
        p.ell(248, 138, 256, 149, cols[4], 0, 1)
        p.ell(250, 141, 254, 146, cols[2], 0, 1)

    RUNES = ((326, 60), (326, 78), (326, 96), (326, 114), (190, 104), (190, 118), (116, 98), (116, 116))

    def dyn(self, p, t):
        self.serpent(p, t)
        self.front_(p)
        self.growth(p, t)
        for i, (x, y) in enumerate(self.RUNES):  # they wake one after another
            b = smooth(-.3, 1, sin(t - i * .11))
            col = mixc("#6c4cd0", "#e8d0ff", b)
            for a, e in (((0, -4), (0, 4)), (((-3, -2), (0, -4)) if i % 2 else ((-3, 2), (0, 4))), (((0, 0), (3, -3)) if i % 3 else ((0, -1), (3, 2)))):
                p.line([(x + a[0], y + a[1]), (x + e[0], y + e[1])], col, .35 + .6 * b, 1)
        self.worms(p, t, 146, 146, 6, 3)
        self.worms(p, t, 372, 146, 7, 5)
        for j in self.JELLY:
            self.jelly(p, *j, t)

    def front_(self, p):
        """The columns stand before the beast: drawn once, stamped each frame."""
        if not hasattr(self, "_front"):
            from kit import P
            q = P()
            q.img.paste((1, 2, 3), (0, 0, V.w, V.h))
            self.front(q)
            a = np.asarray(q.img)
            self._front = (a.astype(np.float64), np.asarray(q.ca) > 0)
        put(p, self._front[0], self._front[1], .9)

    def lights(self, t):
        x, y, k = self.eye
        out = [(x, y, 74, 54, f("#ffb040"), .9 * k, .20 * k)]
        for j, (x, y) in enumerate(self.RUNES):
            b = smooth(-.3, 1, sin(t - j * .11))
            out.append((x, y, 26, 20, f("#a878ff"), .35 + .7 * b, .05 + .09 * b))
        for x, y, r, col, ph in self.JELLY:
            out.append((x + 5 * sin(t + ph), y - 4 * sin(t + ph + .2), r * 4.6, r * 4.2, f(col), .8, .10))
        return out

    def air(self, rgb, L, t):
        n = flow(61, t, 46, 0, 9, 16)
        k = smooth(.42, .80, n) * smooth(70, 146, V.Y) * .34
        return rgb * (1 - k[..., None]) + arr("#4c44a0") * k[..., None]

    def post(self, d, t):
        self.motes(d, t, 130, ("#6c6ca8", "#d4ccff"), fall=26, y1=146, sway=3)
        self.bubbles(d, t, 316, 82, 6, 14, 5, "#b4b8f0")
