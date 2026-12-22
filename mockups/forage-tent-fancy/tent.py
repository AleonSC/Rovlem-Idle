"""The forager's tent, redrawn: a big canvas marquee in true perspective, lit per pixel by the sunset at its open flap and
the lantern on its beam. Wide (432x150) and tall (144x256), a 4 s loop. The finds and furniture are props.py's."""

import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import props as P
from kit import N, TAU, Scene, arr, c, dsin, sin

LAMP, SUNSET, GLOW = np.array((1.0, .70, .38)), np.array((1.0, .52, .28)), np.array((.30, .72, 1.0))
LEVELS = 15
# camera: cx, horizon, focal length, eye height; tent: half width, eave and ridge heights, its back; the door's height, half width
WIDE = dict(size=(432, 150), cx=216, hz=59, f=194, eye=1.7, wg=4.2, he=1.35, hr=3.45, back=7.0, dh=2.62, dw=1.5, lamp=(0, 2.05, 5.0), ribs=(6.0, 4.9, 3.9, 3.05))
TALL = dict(size=(144, 256), cx=72, hz=128, f=194, eye=1.7, wg=2.9, he=1.6, hr=4.3, back=7.0, dh=2.7, dw=1.2, lamp=(0, 2.5, 5.2), ribs=(6.0, 4.9, 3.9, 3.05, 2.4))
B = P.WICKER, P.WILLOW, P.STRAW


class Tent(Scene):
    def __init__(self, tall=False):
        self.L, self.tall = TALL if tall else WIDE, tall
        super().__init__(*self.L["size"], "fancy-tent")

    def at(self, x, y, z):
        """Screen place of a point in the tent (metres; z away from us)."""
        k = self.L["f"] / z
        return self.L["cx"] + x * k, self.L["hz"] - (y - self.L["eye"]) * k

    # ------------------------------------------------------------------ the canvas
    def shell(self):
        L, X, Y = self.L, (self.XX + .5 - self.L["cx"]) / self.L["f"], (self.L["hz"] - self.YY - .5) / self.L["f"]
        ax, slope, big = np.maximum(np.abs(X), 1e-6), (L["hr"] - L["he"]) / L["wg"], 1e9
        zf = np.where(Y < 0, L["eye"] / np.maximum(-Y, 1e-6), big)
        zw = L["wg"] / ax
        den = Y + slope * ax
        zr = np.where(den > 0, (L["hr"] - L["eye"]) / np.maximum(den, 1e-6), big)
        z = np.minimum(np.minimum(np.minimum(zf, zw), zr), L["back"])
        self.z, self.px, self.py = z, X * z, L["eye"] + Y * z
        self.floor, self.gable = z == zf, z == L["back"]
        self.roof = (z == zr) & ~self.gable & ~self.floor
        self.wall = ~(self.floor | self.gable | self.roof)
        sg = np.where(X > 0, 1.0, -1.0)
        nl = math.sqrt(1 + slope * slope)
        nx = np.where(self.roof, -sg * slope / nl, np.where(self.wall, -sg, 0.0))
        ny = np.where(self.roof, -1 / nl, np.where(self.floor, 1.0, 0.0))
        nz = np.where(self.gable, -1.0, 0.0)
        # cloth: it sags between the poles, hangs in folds, and has a weave
        gap = 1.0
        u = np.where(self.gable, self.px + .5, z + .5)
        rib = [L["back"]] + list(L["ribs"]) + [L["ribs"][-1] - .8, .5]
        w = np.zeros_like(z)
        for a, b in zip(rib, rib[1:]):
            w = np.where((z <= a) & (z > b), (a - z) / (a - b), w)
        sag = 1 - 2 * w  # 1 at the far pole, -1 at the near one: which way the cloth's belly faces
        v = np.where(self.roof, np.abs(self.px) * nl, np.where(self.gable, L["hr"] - self.py, L["wg"] * nl + L["he"] - self.py))
        fold = (self.fbm(3, u, v, .22, 2.6, 3) - .5) * 2 + .8 * (self.fbm(23, u + v * .12, v, .55, 3.5, 2) - .5)
        cloth = ~self.floor
        tilt = np.where(cloth, fold * .42 + np.where(self.gable, .10 * dsin(u * TAU / gap), (.62 if self.tall else .38) * sag), 0)
        nz = nz + np.where(self.roof | self.wall, tilt, 0)
        nx = nx + np.where(self.gable, tilt, 0)
        nn = np.sqrt(nx * nx + ny * ny + nz * nz)
        self.n = nx / nn, ny / nn, nz / nn
        n1, n2 = self.fbm(7, u, v, .9, .9, 3), self.fbm(9, self.XX, self.YY, 2.0, 2.0, 1)
        alb = arr("#dcb884") * (.84 + .22 * n1 + .07 * n2 + .15 * fold + np.where(self.gable, 0, .20 * (4 * w * (1 - w)) - .10))[..., None]
        near = np.clip((6.5 - z) / 3, 0, 1)
        thick = .012 + .010 * near
        s = np.abs((u / gap + .5) % 1 - .5) * gap  # seams, sewn twice
        seam = cloth & (s < thick * 1.6)
        faint = np.where(self.gable, 1.0, .5)[..., None]
        alb = np.where(seam[..., None], alb * (1 - .34 * faint), alb)
        alb = np.where((cloth & (s >= thick * 1.6) & (s < thick * 3.4))[..., None], alb * (1 + .14 * faint), alb)
        alb = np.where((cloth & (s > .07) & (s < .07 + thick * 1.5) & ((v * 14) % 1 < .5))[..., None], alb * (1 - .22 * faint), alb)
        hem = self.wall & (self.py < .16)
        alb = np.where(hem[..., None], alb * .7, alb)
        # trodden earth and straw
        g = self.fbm(12, self.px, z, .5, .5, 3)
        dirt = arr("#6e4c34") + (arr("#a47a50") - arr("#6e4c34")) * (np.floor(np.clip((g - .22) * 1.8, 0, 1) * 5) / 5)[..., None]
        self.cloth = cloth
        return np.where(self.floor[..., None], dirt, alb)

    def rug(self, a, z0, z1, hw):
        """A woven rug from the flap towards us."""
        u, v = self.px / hw, (self.z - z0) / (z1 - z0)
        on = self.floor & (np.abs(u) < 1) & (v > 0) & (v < 1)
        moss, red, cream, gold, ink = (arr(x) for x in ("#5c7444", "#a03c34", "#e8d4a4", "#d49c40", "#3c2c30"))
        ln = (z1 - z0) / hw
        col = np.where((np.floor(v * 30 * ln / 2) % 2 == 0)[..., None], moss, moss * .92)
        dv, du = (v * ln * 1.15) % 1 - .5, u
        dia = np.abs(du) / .62 + np.abs(dv) / .46
        for lim, cc in ((1, ink), (.88, cream), (.72, red), (.46, gold), (.24, ink)):
            col = np.where((dia < lim)[..., None], cc, col)
        side = np.abs(u) > .80
        end = np.minimum(v, 1 - v) * (z1 - z0) < .20
        zig = (v * ln * 9) % 1 - .5
        col = np.where(side[..., None], red, col)
        col = np.where((side & (np.abs(np.abs(u) - .90) < .05 * np.abs(zig) * 2 + .012))[..., None], cream, col)
        col = np.where(((np.abs(u) > .955) | (np.abs(np.abs(u) - .80) < .02))[..., None], ink, col)
        col = np.where(end[..., None], red, col)
        col = np.where((end & (np.abs((u * 9) % 1 - .5) < .22))[..., None], gold, col)
        col = col * (.86 + .28 * self.fbm(31, self.px, self.z, .10, .10, 2))[..., None]
        a[on] = col[on]
        for k in range(int(hw * 2 / .075)):  # its fringe
            x = -hw + k * .075 + .03
            for z, d in ((z0, -.13), (z1, .10)):
                self.fringe.append((self.at(x, 0, z), self.at(x + .02 * sin(k * .37), 0, z + d)))
        return a

    # ------------------------------------------------------------------ the flap and the evening outside
    def flap(self):
        L = self.L
        x, y = self.px, self.py
        h = np.clip(1 - y / L["dh"], 0, 1)
        tie = .40  # tied back at this share of its height
        q = 1 - y / L["dh"]
        up = np.clip(q / (1 - tie), 0, 1)
        half = np.where(q < 1 - tie, L["dw"] * (.05 + .95 * up * (.35 + .65 * up)), L["dw"] * (1 - .14 * np.clip((q - 1 + tie) / tie, 0, 1) * 1.2))
        ax = np.abs(x - .02)
        self.hole = self.gable & (y < L["dh"]) & (ax < half) & (h > 0)
        width = np.where(q < 1 - tie, .10 + .42 * up ** 1.4 * (1 - .45 * up), .29 + .55 * np.clip((q - 1 + tie) / tie, 0, 1))
        self.curt = self.gable & (y < L["dh"]) & ~self.hole & (ax < half + width)
        self.cu = np.clip((ax - half) / width, 0, 1)
        self.door_y0, self.door_y1 = self.at(0, L["dh"], L["back"])[1], self.at(0, 0, L["back"])[1]
        self.dcx = self.at(0, 0, L["back"])[0]
        return half

    def outside(self, t):
        """Sunset over the pines, seen through the flap: an RGB picture of the whole canvas (only the hole shows)."""
        W, H, x0, y0, y1 = self.W, self.H, self.dcx, self.door_y0, self.door_y1
        k = np.clip((self.YY - y0) / (y1 - y0), 0, 1)
        stops = [(0, "#3a3470"), (.22, "#74488c"), (.40, "#d06a78"), (.54, "#ff9c54"), (.66, "#ffdc88"), (1, "#ffe8a0")]
        sky = np.zeros((H, W, 3))
        for (a, ca), (b, cb) in zip(stops, stops[1:]):
            m = (k >= a) & (k <= b)
            q = ((k - a) / (b - a))[..., None]
            sky = np.where(m[..., None], arr(ca) + (arr(cb) - arr(ca)) * q, sky)
        sx, sy = x0 + 9, y0 + (y1 - y0) * .565
        self.sun = sx, sy
        r = np.sqrt((self.XX - sx) ** 2 + (self.YY - sy) ** 2)
        cl = self.flow(40, t, 10, 0, 15, 3.4, 3)
        band = np.clip((cl - .50) * 5, 0, 1) * np.clip(1 - np.abs(k - .30) / .26, 0, 1)
        lit = np.clip((k - .12) * 3, 0, 1)[..., None]
        sky = sky + (arr("#7c4a86") * (1 - lit) + arr("#ffc088") * lit - sky) * (band * .75)[..., None]
        sky = sky + arr("#ffb860") * (np.clip(1 - r / 30, 0, 1) ** 2 * (.62 + .05 * sin(t)))[..., None]
        sky = np.where((r < 6.2)[..., None], arr("#fff8d0"), sky)
        im = Image.fromarray(np.clip(sky, 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(im)
        for i in range(7):  # the first stars
            if sin(t + i / 7) > -.2:
                d.point((x0 - 13 + (i * 11) % 27, y0 + 4 + (i * 5) % 13), fill=c("#f4ecff"))
        gy = y0 + (y1 - y0) * .70
        rng = random.Random(3)
        for x in range(int(x0 - 50), int(x0 + 51)):  # far hills in the haze
            d.line((x, gy - 7 - 5 * math.sin(x * .07 + 1) - 2 * math.sin(x * .19), x, gy + 3), fill=c("#c0686c"))
            d.line((x, gy - 3 - 3 * math.sin(x * .11 + 4), x, gy + 3), fill=c("#8c4c68"))
        for back in (1, 0):  # pines, hazed, then dark with the sun behind them
            x = x0 - 50
            while x < x0 + 50:
                h = rng.randint(9, 15) if back else rng.randint(13, 27)
                off = abs(x - x0 - 6) / 38
                h = h * (.55 + .75 * off) if not back else h
                if back or abs(x - x0 - 6) > 13:
                    h = h * (.8 if back else 1.25)
                    lean = .7 * sin(t + x * .05) * (0 if back else 1)
                    col = "#6c3c58" if back else "#2c2440"
                    for i in range(int(h)):
                        w = (i % 4) * .62 + i * (.13 if not back else .17) + (.4 if (i * 7 + int(x)) % 3 == 0 else 0)
                        xx = x + lean * (1 - i / h) ** 2
                        d.line((xx - w, gy + 3 - h + i, xx + w, gy + 3 - h + i), fill=c(col))
                        if not back and i % 4 == 3:
                            d.point((xx + (w if x < sx else -w), gy + 3 - h + i), fill=c("#e88850"))
                x += rng.randint(3, 5) if back else rng.randint(5, 8)
        px = np.asarray(im).astype(np.float64)  # the meadow, a path coming up to the flap
        n = self.fbm(50, self.XX, self.YY * 2, 7, 5, 3)
        q = np.clip((self.YY - gy) / (y1 - gy), 0, 1)
        grass = arr("#8a6034") + (arr("#ffb860") - arr("#8a6034")) * np.clip((n - .3) * 1.8 * (1.15 - q * .6), 0, 1)[..., None]
        bend = x0 + 6 + 7 * dsin(q * 3.4 + .4) * (1 - q)
        path = np.abs(self.XX - bend) < 1.0 + 11 * q * q + 2 * (n - .5)
        grass = np.where(path[..., None], arr("#f0b070") * (.92 - .25 * q)[..., None], grass)
        grass = grass + arr("#ffb060") * (np.clip(1 - np.sqrt((self.XX - sx) ** 2 / 3 + (self.YY - gy) ** 2 * 2) / 22, 0, 1) * .55)[..., None]
        px = np.where((self.YY > gy)[..., None], grass, px)
        im = Image.fromarray(np.clip(px, 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(im)
        for x in range(int(x0 - 46), int(x0 + 47)):  # the meadow's far edge, ragged
            if abs(x - x0 - 6) > 2:
                d.line((x, gy + 1, x + .8 * sin(t * 2 - x * .03), gy - (x * 7 % 5) * .7), fill=c("#4c3440" if x % 3 else "#d88848"))
        for i in range(110):  # long grass and flowers, leaning together
            x, yy = x0 + rng.uniform(-44, 44), gy + 2 + rng.random() ** .8 * (y1 - gy)
            q = (yy - gy) / (y1 - gy)
            if abs(x - x0 - 6 * (1 - q)) < 2 + 11 * q * q:
                continue
            h = 2 + 6 * q
            tx = x + (.5 + 1.6 * q) * sin(t * 2 - x * .02 + .1 * (i % 3))
            d.line((x, yy, tx, yy - h), fill=c(rng.choice(("#54482c", "#746430", "#b48440", "#ffc870"))))
            if i % 2 == 0:
                d.point((tx, yy - h - 1), fill=c(rng.choice(("#ffe0d8", "#9c98ff", "#fff0a0", "#ff6c70"))))
        for i in range(4):  # birds going home
            q = (t + i * .045) % 1
            bx, by = x0 - 44 + q * 88, y0 + (y1 - y0) * .33 + 3 * sin(q + i * .2) + i * 2.4
            f = 1 if sin(t * 8 + i * .3) > 0 else -1
            d.line((bx - 2, by - f, bx, by), fill=c("#3c2444"))
            d.line((bx, by, bx + 2, by - f), fill=c("#3c2444"))
        return im

    # ------------------------------------------------------------------ setting things down
    def shadow(self, mask, k):
        a = np.asarray(self.p.img).astype(np.float64) * (1 - k * np.clip(mask, 0, 1))[..., None]
        self.p.img.paste(Image.fromarray(a.astype(np.uint8)))

    def cast(self, s, x, y, off, blur, k):
        m = Image.new("L", (self.W, self.H))
        m.paste(255, (int(x + off[0]), int(y + off[1])), s.im.getchannel("A"))
        self.shadow(np.asarray(m.filter(ImageFilter.GaussianBlur(blur))) / 255.0, k)

    def rim(self, s, side, col="#ffc478", k=.6):
        """The edge that faces the light (side: 1 it is to the right, -1 to the left) takes its colour."""
        a = np.asarray(s.im).astype(np.float64).copy()
        m = np.pad(a[..., 3] > 0, 4)
        h, w = m.shape
        e = m.copy()
        for n in (1, 2, 3):
            e &= ~np.roll(np.roll(m, n, 0), -side * n, 1)
        e = e[4:h - 4, 4:w - 4] & (np.asarray(s.em) < 60)
        a[e, :3] += (arr(col) - a[e, :3]) * k
        s.im = Image.fromarray(a.astype(np.uint8), "RGBA")
        s.d = ImageDraw.Draw(s.im)
        return s

    def put(self, s, x, y, lit=1.0, side=None, rim=.55, pen=None):
        """Stamp a sprite with its top left at (x, y)."""
        p = pen or self.p
        if side is not None:
            s = self.rim(s, side, k=rim)
        x, y, a = int(round(x)), int(round(y)), s.im.getchannel("A")
        p.img.paste(s.im.convert("RGB"), (x, y), a)
        p.em.paste(s.em, (x, y), a)
        p.ca.paste(int(max(lit, .01) * 255), (x, y, x + s.w, y + s.h), a)

    def stand(self, s, x, foot, lit=1.0, flip=None, hw=None, wall=True):
        """Something on the floor: x its middle, foot its bottom row. Lit from the middle of the tent."""
        side = 1 if x < self.L["cx"] else -1
        if side < 0 if flip is None else flip:
            s = s.flip()
        x0, y0, hw = x - s.w / 2, foot - s.h + 1, hw or s.w * .46
        if wall:
            self.cast(s, x0, y0, (-side * 5, 1), 2.6, .42)
        d = np.sqrt(((self.XX - x + side * 3) / (hw * 1.18)) ** 2 + ((self.YY - foot) / 4.2) ** 2)
        self.shadow(np.clip((1.25 - d) * 1.6, 0, 1), .62)
        self.put(s, x0, y0, lit, side)
        return x0, y0

    def bskt(self, x, foot, w, h, find, seed, kind=0, handle=False, lit=1.0):
        back, sway, front = P.basket(w, h, find, seed, B[kind], handle)
        both = P.S(back.w, back.h, back.im.copy(), back.em.copy())
        both.stamp(front, 0, 0)
        side = 1 if x < self.L["cx"] else -1
        if side < 0:
            back, front, both = back.flip(), front.flip(), both.flip()
            sway = sway and sway.flip()
        x0, y0 = self.stand(both, x, foot, lit, False, w * .46)
        if sway:
            self.sways.append((self.rim(sway, side, k=.5), self.rim(front, side, k=.4), x0, y0, (seed * .37) % 1, lit))
        if find in (P.glowcaps, P.starblooms):
            self.glows.append((x, foot - h - 6, w * 1.25, (seed * .29) % 1, GLOW if find is P.glowcaps else np.array((.80, .74, 1.0)), .75 if find is P.glowcaps else .42))

    # ------------------------------------------------------------------ the room
    def pole(self, a, b, w, k=2, lit=1.0):
        """A round pole between two points in the tent; w metres thick."""
        (x0, y0), (x1, y1) = self.at(*a), self.at(*b)
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        flat = abs(x1 - x0) > abs(y1 - y0)
        for i in range(n + 1):
            q = i / n
            z = 1 / ((1 - q) / a[2] + q / b[2])
            m = max(2, round(w * self.L["f"] / z))
            x, y = x0 + (x1 - x0) * q, y0 + (y1 - y0) * q
            for j in range(m):
                u = (j + .5) / m
                v = u if flat else (1 - u if x < self.L["cx"] else u)  # the lantern side is the lit one
                col = P.WOOD[max(0, min(5, int(k + 2.2 - v * 3.4 + (.5 if (i // 5 + j) % 4 == 0 else 0)) if not flat else int(k + v * 2.6 - .8)))]
                self.p.dot(x if flat else x - m / 2 + j, y - m / 2 + j if flat else y, col, 0, lit)

    def lash(self, x, y, r):
        """Rope wound where two poles meet."""
        for j in range(-r, r + 1):
            self.p.line([(x - r - 1, y + j), (x + r + 1, y + j + (1 if j % 2 else 0))], P.STRAW[(4, 2, 3)[j % 3]], 0, 1)

    def build(self, p):
        L, cx, r = self.L, self.L["cx"], self.rng
        self.sways, self.glows, self.hung, self.fringe, self.steam = [], [], [], [], []
        a = self.shell()
        self.flap()
        a = self.rug(a, *((3.45, 6.35, 1.22) if not self.tall else (2.75, 6.2, .95)))
        # the flap's cloth, drawn back in folds to its ties
        f = .5 + .5 * dsin(self.cu * 15 + self.py * 2.2)
        a = np.where(self.curt[..., None], arr("#d8a468") * (.55 + .6 * f)[..., None], a)
        a = np.where((self.curt & (self.cu < .12))[..., None], arr("#ffd898"), a)
        p.fill(np.ones((self.H, self.W), bool), a, 0, 0)
        p.fill(self.hole, "#000000", 1, 0)
        for (x0, y0), (x1, y1) in self.fringe:
            p.line([(x0, y0), (x1, y1)], "#e8d4a4", 0, 0)
        # straw and petals trodden into the floor
        for _ in range(260 if not self.tall else 220):
            x, z = r.uniform(-L["wg"], L["wg"]), 1 / r.uniform(1 / 6.8, 1 / 2.6)
            sx, sy = self.at(x, 0, z)
            n = 14 / z
            col = r.choice(("#d8b468", "#b08c48", "#f0d890", "#8c6c3c") if r.random() < .86 else ("#e88890", "#8c9cf0", "#7c9c50", "#fff0d8"))
            p.line([(sx, sy), (sx + r.uniform(-n, n), sy + r.uniform(-1, 1))], col, 0, 0)
        # the frame: back rafters, ribs, eave rails, the ridge pole, the beam the lantern hangs from
        wg, he, hr, bk = L["wg"], L["he"], L["hr"], L["back"]
        for s in (-1, 1):
            self.pole((0, hr, bk), (s * wg, he, bk), .075)
            self.pole((s * wg, he, bk), (s * wg, 0, bk), .075)
        for z in L["ribs"]:
            for s in (-1, 1):
                self.pole((0, hr - .04, z), (s * (wg - .04), he, z), .072)
                self.pole((s * (wg - .04), he, z), (s * (wg - .04), 0, z), .072)
        for s in (-1, 1):
            self.pole((s * (wg - .03), he, bk), (s * (wg - .03), he, 2.0), .06, 2)
        self.pole((0, hr - .03, bk), (0, hr - .03, 2.0), .10, 2)
        for z in L["ribs"]:
            x, y = self.at(0, hr - .05, z)
            if y > 1:
                self.lash(int(x), int(y), 2 if z > 5 else 3)
        lx, lh, lz = L["lamp"]
        by = lh + (.62 if not self.tall else .72)
        bw = (hr - by) / ((hr - he) / wg)
        self.pole((-bw, by, lz), (bw, by, lz), .10, 3)
        for s in (-1, 1):
            x, y = self.at(s * bw * .985, by, lz)
            self.lash(int(x), int(y), 2)
        self.hook = self.at(0, by - .05, lz)
        self.furnish()
        self.herbs(by, bw)
        # leaf shadows on the canvas: a bough outside, swinging
        im = Image.new("L", (self.W + 80, self.H + 40))
        d = ImageDraw.Draw(im)
        q = random.Random(12)
        for bx, y0, dx, dy, n in (((330, 0, .9, .52, 90), (372, -4, -1.1, .62, 74), (300, 26, .8, .3, 60), (120, -8, -.7, .5, 60)) if not self.tall else ((150, 20, -.9, .5, 62), (30, 50, .6, .5, 40))):
            for i in range(n):
                x, y = bx + 40 + dx * i, y0 + 20 + dy * i + 5 * math.sin(i * .09)
                d.ellipse((x - 1, y - 1, x + 1, y + 1), fill=220)
                if i % 3 == 0:
                    for sd in (-1, 1):
                        ln = q.uniform(5, 11) * (1 - .5 * i / n)
                        ex, ey = x + sd * ln * .6 + dx * 4, y + sd * ln * .8 + 2
                        d.line((x, y, ex, ey), fill=200)
                        d.ellipse((ex - 3.4, ey - 1.9, ex + 3.4, ey + 1.9), fill=235)
                        d.ellipse((x + (ex - x) * .5 - 2.6, y + (ey - y) * .5 - 2, x + (ex - x) * .5 + 2.6, y + (ey - y) * .5 + 2), fill=235)
        self.bough = np.asarray(im.filter(ImageFilter.GaussianBlur(1.1))).astype(np.float64) / 255
        self.prelight()
        self.motes = [(r.random(), r.random(), r.random(), r.choice((1, 1, 2))) for _ in range(64 if not self.tall else 44)]

    def furnish(self):
        L, cx = self.L, self.L["cx"]
        if not self.tall:
            for x, y, k in ((264, 48, "star"), (282, 45, "fern")):
                s = P.sheet(k)
                self.cast(s, x, y, (3, 2), 1.4, .35)
                self.put(s, x, y, .95)
            self.put(P.sickle(), 338, 70, 1)
            self.put(P.hat(), 352, 82, 1)
            self.stand(P.shelves(72, 56), 137, 114, .95, False)
            self.stand(P.bench(74, 32), 298, 116, 1, False)
            y = 85
            for s, x in ((P.kettle(), 262), (P.journal(), 281), (P.mortar(), 307)):
                self.put(s, x, y - s.h + 1, 1, -1, .5)
            self.steam.append((281, y - 13))
            self.candle = 327, y - 12
            self.put(P.candle(7), 324, y - 12, 1, None)
            self.stand(P.rack(66, 70), 50, 129, 1, False)
            self.stand(P.cot(92, 32), 388, 125, 1, False)
            self.stand(P.pack(), 349, 126, 1, False)
            # the finds: a back row, then the big ones
            for x, f, w, h, fd, sd, k, hd in ((86, 124, 30, 14, P.glowcaps, 1, 1, False), (171, 122, 28, 14, P.cotton, 2, 0, False), (268, 126, 32, 15, P.feathers, 3, 2, False),
                                            (62, 134, 38, 17, P.sunfruit, 5, 1, True), (19, 139, 42, 20, P.herbs, 4, 0, False), (145, 135, 38, 18, P.berries, 7, 0, True), (105, 141, 46, 21, P.flax, 6, 2, False),
                                            (334, 135, 40, 18, P.starblooms, 9, 0, False), (411, 138, 42, 21, P.bark, 10, 2, False), (294, 141, 44, 19, P.mushrooms, 8, 1, True), (372, 142, 38, 11, P.mint, 11, 1, False)):
                self.bskt(x, f, w, h, fd, sd, k, hd)
            self.bird = 139, 135 - 18 - 28 - 9
        else:
            for x, y, k in ((116, 104, "star"), (122, 126, "fern")):
                s = P.sheet(k)
                self.cast(s, x, y, (3, 2), 1.4, .35)
                self.put(s, x, y, .95)
            self.stand(P.shelves(50, 62), 22, 180, .95, False)
            self.stand(P.bench(52, 30), 124, 182, 1, False)
            y = 153
            for s, x in ((P.journal(), 99), (P.mortar(), 124)):
                self.put(s, x, y - s.h + 1, 1, -1, .5)
            self.candle = 142, y - 12
            self.put(P.candle(7), 139, y - 12, 1, None)
            for x, f, w, h, fd, sd, k, hd in ((11, 200, 30, 15, P.glowcaps, 1, 1, False), (42, 197, 26, 13, P.cotton, 2, 0, False), (106, 199, 30, 15, P.feathers, 3, 2, False), (135, 203, 28, 14, P.mint, 11, 1, False),
                                            (20, 221, 38, 19, P.sunfruit, 5, 1, True), (125, 224, 40, 19, P.mushrooms, 8, 0, True),
                                            (12, 246, 40, 20, P.starblooms, 9, 0, False), (50, 249, 40, 20, P.berries, 7, 2, True), (92, 250, 42, 21, P.flax, 6, 1, False), (134, 249, 38, 19, P.bark, 10, 2, False)):
                self.bskt(x, f, w, h, fd, sd, k, hd)
            self.bird = 44, 249 - 20 - 28 - 9

    def herbs(self, by, bw):
        """Bunches on the beam and on the lines strung from pole to pole along each side, smaller as they go."""
        L, kinds, items = self.L, ("lavender", "flax", "sage", "shrooms", "yarrow", "rose", "bulbs", "fern", "grass"), []
        lz = L["lamp"][2]
        for i, x in enumerate((-.80, -.60, -.41, -.22, .22, .41, .60, .80)):
            items.append((x * bw, by - .05, lz, ("yarrow", "rose", "lavender", "fern", "sage", "fern", "lavender", "rose")[i], .40 + .07 * (i % 3)))
        self.lines = []
        sides = ((2.75, 2.02, 6.6, 2.35),) if not self.tall else ((1.72, 2.62, 6.6, 2.3), (1.25, 3.15, 5.6, 2.6))
        for rx, ry, z0, z1 in sides:
            for s in (-1, 1):
                pts = []
                for i in range(41):
                    q = i / 40
                    z = z0 + (z1 - z0) * q
                    pts.append(self.at(s * rx, ry - .07 * abs(math.sin(q * math.pi * 4)), z))
                self.lines.append(pts)
                z, i = z0 - .3, 0 if s < 0 else 4
                while z > z1:
                    items.append((s * rx, ry - .05, z, kinds[(i * 5 + (3 if s > 0 else 0)) % 9], .46 + .08 * (i % 3)))
                    z -= .44 if not self.tall else .52
                    i += 1
        for pts in self.lines:
            self.p.line(pts, "#d0b480", 0, .9)
        items.sort(key=lambda q: -q[2])
        for k, (x, y, z, kind, ln) in enumerate(items):
            sx, sy = self.at(x, y, z)
            n = int(ln * L["f"] / z)
            if n < 7 or not -20 < sx < self.W + 20:
                continue
            s = P.bundle(kind, min(36, n), k)
            if sx >= L["cx"]:
                s = s.flip()
            self.rim(s, 1 if sx < L["cx"] else -1, k=.42)
            self.cast(s, sx - s.w // 2, sy, (-4 if sx < L["cx"] else 4, 3), 2, .22)
            self.hung.append((s, sx - s.w // 2, sy, (k * .31) % 1, max(1.0, n / 12)))

    # ------------------------------------------------------------------ light
    def prelight(self):
        L = self.L
        lx, ly, lz = L["lamp"]
        nx, ny, nz = self.n
        dx, dy, dz = lx - self.px, ly - self.py, lz - self.z
        dist = np.sqrt(dx * dx + dy * dy + dz * dz)
        lam = np.clip((nx * dx + ny * dy + nz * dz) / dist, 0, 1)
        self.lampL = (.18 + .82 * lam) * 2.5 / (1 + (dist / 1.75) ** 2)
        # the sun on the outside of the cloth: strongest on the back wall round the flap and the right-hand slope
        sx, sy = self.dcx + 9, self.door_y0 + (self.door_y1 - self.door_y0) * .565
        d = np.sqrt((self.XX - sx) ** 2 + ((self.YY - sy) * 1.15) ** 2)
        k = np.clip(1 - d / (170 if not self.tall else 120), 0, 1)
        fold = np.clip(.5 + nz * .55, .25, 1.0)
        self.trans = np.where(self.gable, .30 + .75 * k, np.where(self.px > 0, .30 + .50 * k, .16 + .30 * k)) * np.where(self.cloth, 1, 0)
        self.trans = self.trans * np.where(self.roof | self.wall, .55 + .7 * fold, 1)
        self.trans = np.where(self.curt, .55 + .75 * (1 - self.cu), self.trans)
        # its light through the flap, laid along the floor towards us
        w = L["dw"] * (.62 + .17 * (L["back"] - self.z))
        off = self.px + .16 * (L["back"] - self.z)
        self.patch = np.where(self.floor, np.clip((w - np.abs(off)) / .55, 0, 1) * np.clip(1.15 - (L["back"] - self.z) / 4.6, 0, 1), 0)
        cn = np.clip(1 - np.minimum(self.z - 1.5, 9) / 9, 0, 1)
        self.occl = np.where(self.floor, .55 + .45 * np.clip((L["wg"] - np.abs(self.px)) / 1.4, 0, 1), 1) * (1 - .30 * cn)

    def flick(self, t):
        return 1 + .05 * sin(t * 7) + .035 * sin(t * 11 + .2)

    def swing(self, t):
        return 2.0 * sin(t)

    def dyn(self, p, t):
        p.img.paste(self.outside(t), (0, 0), Image.fromarray((self.hole * 255).astype(np.uint8)))
        for sway, front, x, y, ph, lit in self.sways:
            self.put(self.lean(sway, t, ph, 1.5), x, y, lit, pen=p)
            self.put(front, x, y, lit, pen=p)
        for s, x, y, ph, amp in self.hung:
            self.put(self.lean(s, t, ph, amp, True), x, y, 1, pen=p)
        hx, hy = self.hook  # the lantern
        s, sw = P.lantern(), self.swing(t)
        x, y = hx - 8 + sw, hy + (5 if not self.tall else 9)
        p.line([(hx, hy), (hx + sw, y + 1)], "#3c2c28", 0, .5)
        self.put(s, x, y, .02, pen=p)
        fx, fy = round(x) + 8, round(y) + 20
        h = 5 + (1 if sin(t * 7) > .2 else 0) + (1 if sin(t * 5 + .3) > .6 else 0)
        p.line([(fx, fy), (fx, fy - h)], "#ffffff", 1, 1, 2)
        p.dot(fx + (1 if sin(t * 6) > 0 else -1), fy - h, "#ffe0a0", 1)
        p.rect(fx - 2, fy - 1, fx + 2, fy, "#ffb040", 1)
        cx, cy = self.candle
        h = 3 + (1 if sin(t * 9 + .4) > 0 else 0)
        p.line([(cx, cy + 3), (cx, cy + 3 - h)], "#ffe890", 1)
        p.dot(cx + (1 if sin(t * 6 + .1) > .5 else 0), cy + 2 - h, "#ffb050", 1)
        bx, by = self.bird  # a robin on the berry basket's handle: looks about, hops along, dips for one, hops back
        q = t * 12
        there = 1 if 3.5 <= q < 9 else 0
        hop = max(0, 1 - abs(q - 3.5) * 2) + max(0, 1 - abs(q - 9) * 2)
        s = P.robin(5 <= q < 5.6 or 6.4 <= q < 7, 10.4 <= q < 10.7)
        self.put(s.flip() if q >= 9 or 1.5 <= q < 2.6 else s, bx + there * 5, by - round(hop * 3), 1, pen=p)

    def lean(self, s, t, ph, amp, hang=False):
        def f(im):
            a = np.asarray(im)
            h, w = a.shape[:2]
            y = np.arange(h)
            k = (y / h if hang else 1 - y / h) ** 1.6
            off = np.floor(amp * k * (.65 * sin(t + ph) + .35 * sin(t * 2 + ph * 3)) + .5).astype(int)
            sx = np.arange(w)[None, :] - off[:, None]
            out = a[y[:, None], np.clip(sx, 0, w - 1)].copy()
            out[(sx < 0) | (sx >= w)] = 0
            return Image.fromarray(out)
        return P.S(s.w, s.h, f(s.im), f(s.em) if s.em.getbbox() else s.em)

    def frame(self, t):
        p = self.p.copy()
        self.dyn(p, t)
        a, em, ca = (np.asarray(i).astype(np.float64) for i in (p.img, p.em, p.ca))
        prop, em, ca = (ca > 0)[..., None], em[..., None] / 255, ca[..., None] / 255
        fl, sw = self.flick(t), self.swing(t)
        # the canvas and floor, lit in the round
        dx = np.floor(3.2 * dsin(TAU * t + self.YY * .035) + 1.4 * dsin(TAU * t * 2 + self.XX * .05) + .5).astype(int)
        iy, ix = np.mgrid[0:self.H, 0:self.W]
        shade = self.bough[iy + 20, np.clip(ix + 40 + dx, 0, self.W + 79)] * self.cloth * np.where(self.curt, .25, 1)
        breathe = 1 + .05 * dsin(self.XX * .05 - self.YY * .03 - TAU * t)
        tr = self.trans * (1 - .66 * shade) * breathe
        lamp = self.lampL * fl * (1 + .05 * dsin((self.XX - self.L["cx"]) * .02 + TAU * t))
        dap = .80 + .30 * dsin(self.px * 5 + self.z * 3 + 1.2 * sin(t)) * dsin(self.z * 6 - self.px * 2 + 1.1 * sin(t + .3))
        amb = np.array((.25, .215, .29))
        shell = amb * self.occl[..., None] + lamp[..., None] * LAMP * .50 + tr[..., None] * SUNSET * .92 + (self.patch * dap)[..., None] * np.array((1.0, .60, .34)) * 1.05
        # what stands in it
        hx, hy = self.hook
        ly = hy + 22
        q1 = self.blob(hx + sw, ly, self.W * .62 if not self.tall else 130, 150)
        sx, sy = self.sun if hasattr(self, "sun") else (self.dcx, self.door_y1)
        q2 = self.blob(self.dcx, self.door_y1 + 6, 150 if not self.tall else 100, 74)
        cq = self.blob(self.candle[0], self.candle[1], 34, 26)
        lp = np.array((.44, .39, .47)) + (q1 ** 1.5 * 1.05 * fl)[..., None] * LAMP + (q2 ** 2 * .62)[..., None] * SUNSET + (cq ** 2 * .8 * self.flick(t + .3))[..., None] * LAMP
        shell = shell + (cq ** 2 * .55 * self.flick(t + .3))[..., None] * LAMP
        air = np.zeros_like(a)
        for x, y, r, ph, col, k in self.glows:
            g = self.blob(x, y, r, r * .8) ** 2 * k * (.72 + .28 * sin(t + ph))
            lp = lp + g[..., None] * col * .8
            shell = shell + g[..., None] * col * .8
            air = air + (g * 26)[..., None] * col
        light = np.where(prop, lp * (.45 + .55 * ca), shell)
        rgb = a * light * (1 - em) + a * 1.04 * em
        src = np.where(self.hole[..., None] & (ca == 0), .42, 1.0) * a * em
        src = Image.fromarray(np.clip(src, 0, 255).astype(np.uint8))
        for r, k in ((1.6, .40), (8, .95)):
            rgb = rgb + np.asarray(src.filter(ImageFilter.GaussianBlur(r))).astype(np.float64) * k * (1 - em * .8)
        # lamp haze, and the sunset's beams coming in low through the flap
        rgb = rgb + (self.blob(hx + sw, ly - 6, 84, 62) ** 3 * 52 * fl)[..., None] * LAMP
        ex, ey = self.sun
        dy, ddx = self.YY - ey, self.XX - ex
        ang = ddx / np.maximum(dy + 14, 3)
        beam = .5 + .5 * dsin(ang * 9 + .5 * sin(t)) * dsin(ang * 5.3 - TAU * t + 1)
        d = np.sqrt(ddx * ddx + dy * dy)
        k = np.clip((beam - .34) * 1.5, 0, 1) * np.clip(1 - d / 118, 0, 1) * np.clip(d / 26, 0, 1) * np.clip((dy + 8) / 14, 0, 1) * np.clip(2.6 - np.abs(ang), 0, 1)
        self.beam = k
        rgb = rgb + air + arr("#ff9c50") * (k * .27)[..., None] * np.where(self.hole, .3, 1)[..., None]
        x = np.clip(rgb, 0, 255) / 255 * LEVELS + self.D
        out = Image.fromarray((np.clip(np.floor(x + .5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8)).convert("RGBA")
        lay = Image.new("RGBA", out.size)
        self.post(ImageDraw.Draw(lay), t)
        out.alpha_composite(lay)
        out.putalpha(self.edge)
        return out

    def post(self, d, t):
        hx, hy = self.hook
        lx, ly = hx + self.swing(t), hy + 20
        for i, (a, b, ph, sp) in enumerate(self.motes):  # dust in the light
            far = a * 1.0
            x = self.dcx + (b - .5) * self.W * (.35 + .5 * far) + 6 * sin(t * sp + ph)
            y = self.H * .16 + ((a * 1.7 + t * sp * .18) % 1) * self.H * .66
            q = (a * 1.7 + t * sp * .18) % 1
            wrap = min(1, q * 6, (1 - q) * 6)
            near = max(0, 1 - math.hypot(x - lx, (y - ly) * 1.2) / (self.W * .30 + 20))
            tw = .5 + .5 * sin(t * 2 + ph)
            v = tw * wrap * (.35 + near)
            if v > .34 and not self._dark(x, y):
                d.point((x, y), fill=c("#fff0c0" if v > .7 else "#e0b070") + (255 if v > .5 else 150,))
        for i, (rx, ry, sp, ph) in enumerate(((13, 7, 2, 0), (17, 9, 1, .4))):  # moths round the lantern
            x, y = lx + rx * math.cos(TAU * (t * sp + ph)), ly + ry * sin(t * sp * 2 + ph) - 2
            w = int(t * N) % 2
            d.point([(x, y), (x - 1, y - w), (x + 1, y - w)], fill=c("#fff0d0") + (255,))
        for sx, sy in self.steam:
            for i in range(7):
                q = (t + i / 7) % 1
                x, y = sx + 3 * sin(q * 1.5 + i * .3) * q + 2 * q, sy - 22 * q
                al = int(120 * min(1, q * 5) * (1 - q))
                r = 1 + q * 2.2
                d.ellipse((x - r, y - r, x + r, y + r * .7), fill=(255, 226, 196, al))
        r = random.Random(6)
        for i in range(7):  # fireflies out in the grass
            x = self.dcx + r.uniform(-.8, .8) * 34
            y = self.door_y1 - r.uniform(3, 18)
            ph = r.random()
            x, y = x + 4 * sin(t + ph), y + 2 * sin(t * 2 + ph)
            xi, yi = int(x), int(y)
            if sin(t * 2 + ph) > .1 and 0 <= xi < self.W and self.hole[yi, xi]:
                d.point((x, y), fill=c("#f8ffa0") + (255,))
        # a blue butterfly over the flax
        q = t
        bx, by = (self.dcx - 66, self.door_y1 - 2) if not self.tall else (self.dcx + 22, self.door_y1 + 32)
        x, y = bx + 24 * sin(q), by + 9 * sin(q * 2 + .1)
        w = 2 if int(t * N) % 4 < 2 else 1
        d.line((x - w, y - 1, x - 1, y), fill=c("#8cb8ff") + (255,))
        d.line((x + 1, y, x + w, y - 1), fill=c("#5c88f0") + (255,))
        d.point((x, y), fill=c("#241c30") + (255,))

    def _dark(self, x, y):
        xi, yi = int(x), int(y)
        return not (0 <= xi < self.W and 0 <= yi < self.H) or self.hole[yi, xi]

