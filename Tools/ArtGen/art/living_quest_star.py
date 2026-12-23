"""The Hollow Star's place: the Spire's slopes under the rift, where the Anchor's pieces came down (living_quests.py), on the areas' kit."""

from .living_areas_kit import (COL, Area, V, arr, blank, dexp, dots, dsin, fbm, flame, flow, h2, math, mist, mixc, np, peaks, pick, ramp, random, ridge, shaded,  # noqa: F401
                                  sin, smooth, sparks, W, H, TAU)
from .living_thieving_kit import GOLD, IRON, WARM, WOOD

GLOW = (1.0, .84, .52)


class Starstone(Area):
    """High on the Spire at night. Pieces of the Anchor stand where they fell, in craters still warm, and every one leans towards the
    hole in the sky it fell from; dust lifts off them and goes that way. Seren's camp keeps its lamp lit beside them."""
    body, moon = None, (300, 30, 9)
    skyc, far = ("#080820", "#141848", "#2c3078", "#5c4c98", "#a878a8"), 104
    cloud, stars_n, ray, low = ("#1c2050", "#6c68b0", .56, .5), 210, 0, ("#8c80c0", .16)
    fall, fallk = (.70, .64, 1.0), .42
    amb, rim, rimk, bloom = (.52, .52, .84), "#b0a8f0", .5, .85
    S = ramp("14142c 262a4c 40466c 646a90 98a0c4")
    STAR = ramp("a85c28 e8a040 ffd878 fff4c0 ffffff")
    R = (300, 30)
    CR = ((150, 124, 30, 1.25), (232, 116, 20, .8), (352, 128, 34, 1.45), (290, 138, 18, .7), (402, 112, 15, .6), (92, 141, 14, .55))   # craters: x, y, half width, how big the shard
    ROCKS = ((214, 62, 20, .0), (356, 66, 26, .4), (258, 82, 12, .7), (394, 40, 14, .2), (168, 44, 13, .55), (330, 88, 9, .85))

    def paint(self, p):
        self.crag(p, peaks(3, 112, ((26, 74, 40), (86, 84, 36), (180, 90, 40)), 7), ramp("1c1c44 2c3060 484c84 7074a8"), 3, (13, 12), .95, ("#6c5ca0", .2, .6), .15, 1.6)
        far = np.maximum(0, (432 - COL) / 74.0)
        top = 128 - 70 * dexp(-far * np.sqrt(np.sqrt(far))) + ridge(9, 0, (9, 4), (33, 2.5))  # the Spire goes up to the right
        self.crag(p, top - 8, ramp("1a1c40 2a2e58 444a7c 6c72a4"), 5, (18, 13), 1.0, ("#54509c", .05, .4), .4, 1.4)
        g = 118 + ridge(11, 0, (8, 3), (40, 1.5)) - 12 * dexp(-((COL - 432) / 90.0) ** 2) - 5 * dexp(-((COL - 20) / 60.0) ** 2)
        self.g = g
        self.crag(p, g, self.S, 13, (19, 8), .95, None, 1, .8)
        self.shards = []
        for i, (x, y, w, s) in enumerate(sorted(self.CR, key=lambda q: q[1])):
            self.crater(p, x, y, w, i)
            self.shards.append((x, y - 1, s))
            self.light(x, y - 12 * s, 58 * s + 16, 38 * s + 10, GLOW, 1.0, .08, x * .37)
        self.camp(p, 44, 129)
        self.tools(p)
        for x, y, w, h in ((190, 133, 20, 9), (318, 145, 26, 11), (252, 146, 14, 6), (128, 146, 18, 8), (414, 140, 30, 15), (208, 119, 9, 5)):
            self.rock(p, x, y, w, h, self.S, x)
        self.art = [self.lump(w, i) for i, (x, y, w, ph) in enumerate(self.ROCKS)]

    def crater(self, p, x, y, w, i):
        """Thrown-up lip, a scorched bowl, cracks of light in it."""
        X, Y = V.X, V.Y
        ry = w * .24
        q = np.sqrt(((X - x) / w) ** 2 + ((Y - y) / ry) ** 2) + .16 * (fbm(30 + i, X, Y, 60, 9, 2) - .5)
        lip = (q < 1.22) & (Y > y - ry * 1.3)
        v = 2.6 - 1.7 * np.clip(q - 1, 0, 1) * 4 + 1.0 * (Y < y) * (q < 1.1) + 1.0 * (h2(np.floor(X / 3), np.floor(Y / 2), i) - .5)
        p.paste(lip, shaded(self.S, v), 0, 1)
        p.paste(q < .92, shaded(ramp("1c1018 3c1c20 6c3024 a85028 e88c3c"), 3.9 - 4.2 * q + .8 * (h2(X, Y, i) - .5)), .45, 1)
        r = random.Random(i)
        for j in range(7):
            a = TAU * (j + r.random() * .6) / 7
            pts, l = [(x, y)], r.uniform(.8, 1.5)
            for k in range(1, 5):
                pts.append((x + w * l * k / 4 * math.cos(a + r.uniform(-.25, .25)), y + ry * l * k / 4 * math.sin(a + r.uniform(-.25, .25))))
            p.line(pts, "#ffb050", .7)

    def star(self, p, x, y, s, k):
        """A piece of the Anchor: a clutch of pale gold blades, all leaning towards the rift."""
        d = max(-1, min(1, (self.R[0] - x) / 90))
        for a, w, h, l in ((-8, 6, 14, -.10), (8, 6, 13, .12), (-4, 7, 23, -.05), (5, 7, 20, .07), (0, 9, 31, 0)):
            lean = (d * .55 + l) * h * s
            self.shard(p, x + a * s, y + 1, w * s, h * s, lean, self.STAR, .42 + .16 * k, .7)

    def lump(self, w, seed):
        """A rock that has stopped obeying."""
        im, d = blank(w + 8, int(w * 1.1) + 10)
        r = random.Random(seed)
        cx, cy = (w + 8) / 2, 7
        for yy in range(im.height):
            for xx in range(im.width):
                u, v = (xx - cx) / (w / 2), (yy - cy) / (w * .8)
                e = math.sqrt(max(0, 1 - abs(u) ** 1.6)) if abs(u) < 1 else 0
                if abs(u) < 1 and -.16 * e <= v <= e * (.62 + .5 * float(h2(xx // 3, seed, 3))):
                    t = 2.7 + 1.3 * u * (1 if self.ROCKS[seed][0] < 300 else -1) - 1.8 * v + 1.4 * (float(h2(xx // 5 + yy // 6 * 3, yy // 6, seed)) - .5) - (1.2 if (xx + yy * 2 + seed) % 11 == 0 else 0)
                    d.point((xx, yy), fill=tuple(pick(self.S, t)) + (255,))
        if w > 13:
            for _ in range(3):
                x = cx + r.uniform(-.3, .3) * w
                d.line((x, cy, x + 1, cy + 4), fill=(255, 216, 120, 255))
        return im, cx, cy

    def camp(self, p, x, g):
        """Seren's: a lit tent, a brass telescope trained on the hole, a fire, charts under a stone."""
        p.poly([(x - 30, g), (x - 6, g - 32), (x + 20, g), (x - 4, g + 3)], "#3c3470"); p.poly([(x - 30, g), (x - 6, g - 32), (x - 12, g + 2)], "#5c54a0"); p.line([(x - 30, g), (x - 6, g - 32), (x + 20, g)], "#a49ce0")
        p.poly([(x - 8, g + 2), (x - 6, g - 26), (x + 8, g + 1)], "#ffc868", .75); p.poly([(x - 5, g + 1), (x - 5, g - 18), (x + 3, g + 1)], "#fff0b0", .85); p.line([(x - 6, g - 32), (x - 6, g - 37)], WOOD[3])
        for a, b in ((-24, -4), (-20, -9), (-17, -15), (-15, -5)):  # stars sewn on it
            p.dot(x + a, g + b, "#ffe8a0", .5)
        p.line([(x - 30, g), (x - 37, g + 4)], "#8c84b0"); p.line([(x + 20, g), (x + 25, g + 4)], "#8c84b0")
        self.light(x, g - 8, 60, 44, WARM, .9, .08, .3)
        a, b = x + 45, g - 2  # the telescope
        for z in (-8, 0, 8):
            p.line([(a, b - 17), (a + z, b + 4)], WOOD[3]); p.line([(a + 1, b - 17), (a + z + 1, b + 4)], WOOD[1])
        for i in range(34):
            q = i / 33
            w = 1.6 + 1.6 * (q > .35) + 1.2 * (q > .72)
            for j in range(-int(w), int(w) + 1):
                p.dot(a - 13 + 29 * q + j * .5, b - 11 - 17 * q + j, pick(GOLD, 2.6 - j * .8 - (i in (11, 12, 23, 24)) * 1.4), .12)
        p.dot(a + 17, b - 29, "#c8f0ff", .9); p.dot(a + 16, b - 30, "#ffffff", .9)
        self.fire = (x + 24, g + 11)
        for z in range(-6, 7, 3):
            p.ell(x + 24 + z - 2, g + 10, x + 24 + z + 1, g + 13, self.S[3 - (z % 2)])
        p.line([(x + 19, g + 11), (x + 29, g + 8)], WOOD[2], 0, 1, 2); p.line([(x + 19, g + 8), (x + 29, g + 11)], WOOD[1], 0, 1, 2)
        self.light(x + 24, g + 6, 54, 34, (1.0, .56, .24), .9, .10, .7)
        p.poly([(x - 20, g + 10), (x - 6, g + 8), (x - 3, g + 14), (x - 18, g + 16)], "#e8dcb4"); p.line([(x - 16, g + 12), (x - 11, g + 11), (x - 8, g + 13)], "#6c50a8"); p.ell(x - 20, g + 9, x - 17, g + 12, self.S[3])

    def tools(self, p):
        """Yours: a pick stood in the ground, a barrow of what you've dug."""
        x, y = 190, 141
        p.poly([(x - 14, y - 12), (x + 13, y - 12), (x + 9, y - 3), (x - 9, y - 3)], WOOD[2]); p.line([(x - 14, y - 12), (x + 13, y - 12)], WOOD[4]); p.line([(x - 9, y - 3), (x + 9, y - 3)], WOOD[0]); p.line([(x + 9, y - 8), (x + 25, y - 13)], WOOD[3], 0, 1, 2); p.line([(x + 8, y - 3), (x + 12, y + 2)], WOOD[2])
        p.ell(x - 14, y - 6, x - 5, y + 3, IRON[1]); p.ell(x - 13, y - 5, x - 6, y + 2, WOOD[2]); p.ell(x - 10, y - 2, x - 9, y - 1, IRON[4])
        for a, h, l in ((-9, 7, 3), (-4, 10, 4), (2, 8, 4), (7, 6, 3)):
            self.shard(p, x + a, y - 11, 5, h, l, self.STAR, .5, .7)
        self.light(x, y - 15, 34, 22, GLOW, .6, .05, .1)
        x, y = 262, 134
        p.line([(x, y), (x + 7, y - 25)], WOOD[3], 0, 1, 2); p.line([(x, y), (x + 7, y - 25)], WOOD[4])
        p.line([(x - 5, y - 21), (x + 1, y - 27), (x + 8, y - 28), (x + 15, y - 25), (x + 19, y - 19)], IRON[3], 0, 1, 2); p.line([(x - 5, y - 22), (x + 1, y - 28), (x + 8, y - 29), (x + 15, y - 26)], "#d8dcf4")

    def field(self, t):
        x, y = self.R
        v = (V.Y - y) / 25
        mid = x + 5 * dsin(v * 2.4) + 2.6 * dsin(v * 7 + 1)
        keep = np.clip(1 - v * v, 0, 1)
        return 7.5 * np.sqrt(keep) * (.92 + .08 * sin(t)) + 1.2 * dsin(V.Y * .9 - TAU * t * 2) * keep - np.abs(V.X - mid), np.abs(v) < 1

    def heaven(self, rgb, t):
        n, m = flow(132, t, 26, 6, 6, 34, 4)[..., None], flow(140, t, -22, 4, 5, 40, 4)[..., None]
        rgb = rgb + arr("#5c34a8") * smooth(.48, .82, n) * .62 + arr("#28589c") * smooth(.50, .84, m) * .5
        x, y = self.R
        q = np.sqrt((V.X - x) ** 2 + ((V.Y - y) * 1.5) ** 2)
        rgb = rgb + arr("#7c58e0") * (np.clip(1 - q / 120, 0, 1) ** 2 * .75)[..., None]
        rgb = rgb + arr("#a898ff") * ((dsin(q * .17 + TAU * t) > .86) * np.clip(1 - q / 105, 0, 1) * .26)[..., None]
        f, ok = self.field(t)
        w = flow(141, t, 0, -60, 40, 14, 3)[..., None]
        rgb = np.where(((f > 0) & ok)[..., None], arr("#0a0818") + arr("#3cb8e8") * w * .75, rgb)
        rgb = np.where(((np.abs(f) < 1.3) & ok)[..., None], arr("#e8f8ff"), rgb)
        return np.where(((np.abs(f + 2.4) < .9) & ok)[..., None], arr("#8c78f8"), rgb)

    def move(self, p, t):
        for (x, y, w, ph), (im, cx, cy) in zip(self.ROCKS, self.art):
            p.stamp(im, x - cx, y - cy + 3 * sin(t + ph), .8)
        for i, (x, y, s) in enumerate(self.shards):
            self.star(p, x, y, s, sin(t * 2 + i * .23))
        flame(p, self.fire[0], self.fire[1] - 1, t, .3, .95)

    def glow(self, t):
        return [(300, 34, 190, 100, (.60, .56, 1.0), .75 + .08 * sin(t), .02)]

    def breath(self, rgb, L, t):
        for i, (x, y, s) in enumerate(self.shards):  # a thread of light from each piece to the hole it fell from
            y0 = y - 28 * s
            k = np.clip((y0 - V.Y) / max(1, y0 - self.R[1]), 0, 1)
            mid = x + (self.R[0] - x) * (k * .45 + .55 * k * k)
            w = 1.2 + 2.2 * (1 - k)
            on = (V.Y < y0) & (V.Y > self.R[1])
            a = np.clip(1 - np.abs(V.X - mid) / w, 0, 1) * on * (.30 + .30 * dsin(V.Y * .16 + TAU * t * 2 + i))
            rgb = rgb + arr("#ffd890") * (np.clip(a, 0, 1) * .55 * min(1, s))[..., None]
        return mist(rgb, L, t, 83, "#9088d0", 118, 8, .26, 36, 8)

    def spark(self, d, t):
        for i, (x, y, s) in enumerate(self.shards):  # dust going home
            y0 = y - 24 * s
            for j in range(int(9 * s) + 3):
                q = (t + j * .618 + i * .21) % 1
                k = q ** 1.2
                a = x + (self.R[0] - x) * (k * .45 + .55 * k * k) + 3 * sin(q * 2 + j * .3) * (1 - k)
                b = y0 + (self.R[1] - y0) * k
                if q < .94:
                    d.point((a, b), fill=((255, 244, 200), (255, 216, 130), (200, 190, 255))[0 if q < .3 else 1 if q < .65 else 2])
        sparks(d, self.fire[0], self.fire[1] - 8, t, 7, 8, 26, ((255, 190, 90), (255, 130, 60)), .3)
        q = (t + .55) % 1  # one more piece, coming down
        if q < .30:
            x, y = 286 - q * 520, 40 + q * 120
            for i in range(16):
                d.point((x + i * 1.9, y - i * .44), fill=tuple(int(v * (1 - i / 17)) for v in (255, 236, 190)))
