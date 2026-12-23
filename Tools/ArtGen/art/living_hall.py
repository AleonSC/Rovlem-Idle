"""The Reaper's Hall page in "living light" (Settings > Living light backdrops; mockups/hall-post-living): his hall past
the tear in the sky, one 4 s loop, wide (480x270, "reaperhall_living") and upright ("..._portrait", 160x284), played behind the
page at 60% by PageScene. It has no time of day.

What moves: the tear and its nebula, islands adrift, souls streaming from it to the jars, the scales and the great
hourglass (always running), cyan braziers, violet candles, his robe and breath, swinging lanterns, mist, and the hall
given back by the polished floor. His Keep hangs behind bars at the right (the game's own item sprites)."""

import math

import numpy as np
from PIL import Image, ImageFilter

from .living_pages import BLUR, N, TAU, Scene, arr, decay, item, mix, mul, sin, sines, spec

CY, VI, LAV = np.array((0.45, 1.0, 0.92)), np.array((0.56, 0.34, 1.0)), np.array((0.72, 0.62, 1.0))
SOUL, SOULHI = "#5fe6d4", "#dcfff8"

WIDE = {"size": (480, 270), "floor": 212, "cx": 240, "half": 68, "spring": 92, "sill": 200,
        "pillars": [(150, 13), (330, 13)], "edges": [(4, 11), (476, 11)],
        "shelf": (24, 40, 130, 206), "rows": 6, "keep": (350, 40, 456, 206),
        "reaper": (240, 206), "scales": (188, 214), "glass": (297, 222), "braziers": [(150, 216), (330, 216)],
        "lamps": [(203, 62, 0.0), (277, 54, 0.5)], "candles": [(120, 224), (360, 226), (20, 232), (452, 234)]}
TALL = {"size": (160, 284), "floor": 232, "cx": 80, "half": 44, "spring": 92, "sill": 220,
        "pillars": [(24, 9), (136, 9)], "edges": [],
        "shelf": None, "rows": 0, "keep": None,
        "reaper": (80, 226), "scales": (42, 250), "glass": (120, 254), "braziers": [(16, 236), (144, 236)],
        "lamps": [(54, 74, 0.0), (107, 66, 0.5)], "candles": [(14, 268), (148, 270)]}


class Hall(Scene):
    bloom = 0.62

    def __init__(self, lay):
        self.L = lay
        super().__init__(*lay["size"], "reapers-hall-%d" % lay["size"][0])

    def pointed(self, cx, half, spring, bot):
        """A gothic arch's mask."""
        R = half * 1.5
        dx, dy = self.XX - cx, np.minimum(self.YY - spring, 0)
        inside = ((dx + (R - half)) ** 2 + dy ** 2 <= R * R) & ((dx - (R - half)) ** 2 + dy ** 2 <= R * R)
        return inside & (self.YY <= bot)

    # ------------------------------------------------------------------ the still hall
    def build(self, p):
        L, W, H, r = self.L, self.W, self.H, self.rng
        fl, cx = L["floor"], L["cx"]
        # wall: cold cut stone
        p.rect(0, 0, W, H, "#2b2838")
        for row, y in enumerate(range(-3, fl, 12)):
            x = -(row % 2) * 13
            while x < W:
                w = r.choice((22, 26, 30))
                col = r.choice(("#5d5872", "#565169", "#645f7a", "#504b62"))
                p.rect(x + 1, y + 1, x + w - 1, y + 11, col)
                p.line([(x + 1, y + 1), (x + w - 2, y + 1)], mul(col, 1.22))
                p.line([(x + 1, y + 11), (x + w - 1, y + 11)], mul(col, 0.78))
                if r.random() < 0.22:   # a crack
                    k = x + r.randint(5, w - 5)
                    p.line([(k, y + 2), (k + r.randint(-2, 2), y + 6), (k + r.randint(-3, 3), y + 10)], mul(col, 0.6))
                x += w
        # vault ribs, springing from the pillars over the wall
        xs = [x for x, _ in L["edges"][:1] + L["pillars"] + L["edges"][1:]]
        for a, b in zip(xs, xs[1:]):
            m, hw = (a + b) / 2, (b - a) / 2
            for k, col in ((4, "#3a364a"), (3, "#7d7796"), (2, "#8f89a8"), (1, "#5a5570")):
                rr = hw * 1.5 + k
                out = ~(((self.XX - m + (rr - hw)) ** 2 + (self.YY - 40) ** 2 <= rr * rr) & ((self.XX - m - (rr - hw)) ** 2 + (self.YY - 40) ** 2 <= rr * rr))
                inn = ((self.XX - m + (rr - hw)) ** 2 + (self.YY - 40) ** 2 <= (rr + 2) ** 2) & ((self.XX - m - (rr - hw)) ** 2 + (self.YY - 40) ** 2 <= (rr + 2) ** 2)
                p.fill(out & inn & (self.YY < 41), col)
        self.floor(p)
        # the great arch onto the rift: moulded stone, then the opening (painted per frame)
        hf, sp, sill = L["half"], L["spring"], L["sill"]
        for g, col in ((13, "#2c2839"), (12, "#8a84a4"), (11, "#6b6584"), (8, "#3a354a"), (7, "#9c96b8"), (6, "#77718f"), (3, "#3a354a"), (2, "#aaa4c6"), (1, "#5a5570")):
            p.fill(self.pointed(cx, hf + g, sp, sill), col)
        for s in (-1, 1):   # voussoir joints down the jambs
            for y in range(sp, sill, 13):
                x0, x1 = sorted((cx + s * (hf + 1), cx + s * (hf + 12)))
                p.line([(x0, y), (x1, y)], "#2f2b3c")
        self.sky = self.pointed(cx, hf, sp, sill)
        self.notsky = Image.fromarray(((~self.sky) * 255).astype(np.uint8))
        p.fill(self.sky, "#0a0716", 1, 0)
        # its keystone: a skull
        ky = int(sp - math.sqrt((hf * 1.5) ** 2 - (hf * 0.5) ** 2)) - 7
        self.skull(p, cx, ky, 1.3)
        # threshold steps
        for k, (g, y) in enumerate(((10, sill), (16, sill + 5))):
            y1 = min(fl + 6, y + 6)
            p.rect(cx - hf - g, y, cx + hf + g, y1, ("#6d6786", "#5f5975")[k])
            p.line([(cx - hf - g, y), (cx + hf + g, y)], "#aaa4c6")
            p.line([(cx - hf - g, y1), (cx + hf + g, y1)], "#2c2839")
        if L["shelf"]:
            self.shelves(p)
        if L["keep"]:
            self.keep(p)
        for x, w in L["edges"] + L["pillars"]:
            self.pillar(p, x, w, fl + 5)
        for x, y in L["braziers"]:
            self.brazier(p, x, y)
        for i, (x, y) in enumerate(L["candles"]):
            for j, (dx, h) in enumerate(((-5, 9), (0, 14), (5, 7))):
                p.ell(x + dx - 4, y - 1, x + dx + 4, y + 2, "#4a4560")
                p.rect(x + dx - 1, y - h, x + dx + 1, y, "#b9b0d0")
                p.line([(x + dx + 1, y - h + 1), (x + dx + 1, y)], "#7d7496")
                p.dot(x + dx - 1, y - h + 2, "#ece6ff")
        # paths: souls out of the tear to the shelves, the scales and the glass
        self.stream = [(r.random(), r.random(), r.random()) for _ in range(22 if L["shelf"] else 14)]
        self.stars = [(r.randint(0, W - 1), r.randint(0, sill), r.random(), r.random()) for _ in range(330)]
        self.rocks = [(cx - hf * 0.62, sp + 50, 17, 0.1), (cx + hf * 0.66, sp + 18, 13, 0.6), (cx + hf * 0.42, sp + 74, 9, 0.35), (cx - hf * 0.5, sp - 6, 7, 0.8)]
        self.tear = [(2, sp - hf * 0.98), (9, sp - hf * 0.74), (-6, sp - hf * 0.52), (8, sp - hf * 0.22), (-7, sp + hf * 0.08), (6, sp + hf * 0.40), (-6, sp + hf * 0.72), (1, sp + hf * 1.05)]
        self.wid = [0, 2.2, 5.4, 3.4, 7.4, 4.2, 5.0, 0]

    def floor(self, p):
        fl, W, H, cx = self.L["floor"], self.W, self.H, self.L["cx"]
        r = self.rng
        p.rect(0, fl, W, H, "#3d394e")
        rows, y, k = [], fl, 0
        while y < H:
            h = 5 + k * 3
            rows.append((y, min(H, y + h)))
            y, k = y + h, k + 1
        vy = fl - 70
        for i, (y0, y1) in enumerate(rows):
            for j in range(-26, 27):
                def X(j_, y_):
                    return cx + (j_ + (0.5 if i % 2 else 0)) * 26 * (y_ - vy) / 90
                col = r.choice(("#454158", "#3d394f", "#4b4760", "#413d53"))
                p.poly([(X(j, y0), y0), (X(j + 1, y0), y0), (X(j + 1, y1), y1), (X(j, y1), y1)], col)
                p.line([(X(j, y0), y0), (X(j, y1), y1)], "#2a2738")
                p.line([(X(j, y0) + 1, y0 + 1), (X(j + 1, y0) - 1, y0 + 1)], mul(col, 1.3))
            p.line([(0, y0), (W, y0)], "#2a2738")
        # a runner up to the threshold: violet, silver at its hems
        a, b = self.L["half"] * 0.42, self.L["half"] * 0.78
        p.poly([(cx - a, fl), (cx + a, fl), (cx + b, H), (cx - b, H)], "#4c2f7a")
        for g, col in ((0, "#2c1a4c"), (2, "#b7aed2"), (3, "#8d84ac"), (6, "#6a47a4")):
            for s in (-1, 1):
                p.line([(cx + s * (a - g), fl), (cx + s * (b - g * 1.4), H)], col)
        for k, y in enumerate((fl + 12, fl + 26, fl + 44)):   # hourglasses woven in
            s = 3 + k * 1.4
            p.poly([(cx - s, y - s), (cx + s, y - s), (cx, y)], "#a58fd8")
            p.poly([(cx - s, y + s), (cx + s, y + s), (cx, y)], "#8169bd")

    def skull(self, p, x, y, k=1.0, col="#cfc8e0"):
        w, h = 5 * k, 5 * k
        p.ell(x - w, y - h, x + w, y + h * 0.7, col)
        p.rect(x - w * 0.55, y + h * 0.3, x + w * 0.55, y + h * 1.25, mul(col, 0.85))
        for s in (-1, 1):
            p.ell(x + s * w * 0.45 - 1.1 * k, y - 0.8 * k, x + s * w * 0.45 + 1.1 * k, y + 1.4 * k, "#14101e")
        p.dot(x, y + h * 0.5, "#14101e")
        for dx in (-1, 1):
            p.line([(x + dx * w * 0.28, y + h * 0.75), (x + dx * w * 0.28, y + h * 1.2)], "#3a3448")

    def pillar(self, p, x, w, base):
        """A cluster of shafts, each rounded, with a skull at the capital."""
        for px in range(int(x - w), int(x + w) + 1):
            u = (px - x) / w
            v = (u * 1.5 + 1.5) % 1 * 2 - 1                      # three shafts across
            k = 0.62 + 0.5 * math.sqrt(max(0, 1 - v * v)) - 0.12 * abs(u)
            p.line([(px, 0), (px, base)], mul("#6f6988", k))
        for y, e, h in ((44, 3, 3), (47, 5, 4), (51, 2, 2)):
            p.rect(x - w - e, y, x + w + e, y + h, "#7b7596")
            p.line([(x - w - e, y), (x + w + e, y)], "#b6b0d0")
            p.line([(x - w - e, y + h), (x + w + e, y + h)], "#38344a")
        self.skull(p, x, 58, 1.2)
        for y, e, h in ((base - 12, 2, 4), (base - 8, 4, 8)):
            p.rect(x - w - e, y, x + w + e, y + h, "#69637f")
            p.line([(x - w - e, y), (x + w + e, y)], "#a8a2c2")
        p.line([(x - w - 5, base + 1), (x + w + 5, base + 1)], "#1b1826")

    def shelves(self, p):
        """The ledger of the dead: souls in jars, shelf over shelf, in a pointed recess."""
        x0, y0, x1, y1 = self.L["shelf"]
        cx, hf = (x0 + x1) / 2, (x1 - x0) / 2
        r = self.rng
        for g, col in ((4, "#2c2839"), (3, "#8a84a4"), (1, "#4e4964"), (0, "#191624")):
            p.fill(self.pointed(cx, hf + g, 78, y1), col)
        self.jars = []
        n = self.L["rows"]
        for i in range(n):
            y = y1 - 6 - i * 29
            top = np.nonzero(self.pointed(cx, hf, 78, y1)[max(0, int(y) - 21)])[0]
            half = (top[-1] - top[0]) / 2
            x = cx - half + 5
            while x < cx + half - 7:
                kind = r.choice(("jar", "jar", "jar", "tall", "books", "round", "skull"))
                if kind == "books":
                    for _ in range(r.randint(3, 4)):
                        h, col = r.randint(13, 19), r.choice(("#5a3a7a", "#3a4a78", "#6a5a48", "#73406a", "#3c5a62"))
                        p.rect(x, y - h, x + 3, y, col)
                        p.line([(x, y - h), (x, y)], mul(col, 1.4))
                        p.line([(x + 1, y - h + 3), (x + 2, y - h + 3)], "#c8b070")
                        x += 4
                    x += 2
                elif kind == "skull":
                    self.skull(p, x + 6, y - 7, 1.1, "#d2c9b8")
                    x += 15
                else:
                    w, h = {"jar": (11, 17), "tall": (9, 21), "round": (13, 15)}[kind]
                    self.jars.append((x, y, w, h, kind, r.random(), 0.55 + 0.45 * r.random()))
                    x += w + 3
            hs = np.nonzero(self.pointed(cx, hf, 78, y1)[int(y) + 2])[0]
            full, hf = hf, (hs[-1] - hs[0]) / 2
            p.rect(cx - hf, y, cx + hf, y + 4, "#5b4a5e")
            p.line([(cx - hf, y), (cx + hf, y)], "#93809a")
            p.line([(cx - hf, y + 4), (cx + hf, y + 4)], "#1c1622")
            for bx in (cx - hf + 8, cx + hf - 8):   # iron brackets
                p.poly([(bx - 2, y + 4), (bx + 2, y + 4), (bx, y + 9)], "#3a3548")
            hf = full

    def keep(self, p):
        """His Keep, behind bars: what he took from those who fell."""
        x0, y0, x1, y1 = self.L["keep"]
        cx, hf = (x0 + x1) / 2, (x1 - x0) / 2
        for g, col in ((4, "#2c2839"), (3, "#8a84a4"), (1, "#4e4964"), (0, "#1c1828")):
            p.fill(self.pointed(cx, hf + g, 78, y1), col)
        inside = self.pointed(cx, hf, 78, y1)
        for y in range(56, y1, 11):    # its back wall
            p.line([(cx - hf + 1, y), (cx + hf - 1, y)], "#282338")
        p.fill(~self.pointed(cx, hf, 78, y1) & (np.abs(self.XX - cx) < hf + 1) & (self.YY < 78) & (self.YY > 30) & self.pointed(cx, hf + 1, 78, y1), "#4e4964")
        # a stand with a full suit, weapons on the wall, a heap of the rest
        p.line([(cx, 96), (cx, 192)], "#6a5040", w=2)
        for nm, x, y in (("astralite_shield", cx - 47, 72), ("aurorite_sword", cx + 14, 66), ("bow_yew", cx - 46, 108), ("bone_helmet", cx + 18, 104), ("midnight_cloak", cx - 16, 38)):
            p.sprite(item(nm), x, y, k=0.95)
        p.line([(cx + 17, 137), (cx + 48, 137)], "#6a5040", w=2)
        for nm, x, y in (("duskite_platelegs", cx - 16, 125), ("duskite_platebody", cx - 16, 106), ("duskite_helmet", cx - 14, 82)):  # the suit, top piece in front
            p.sprite(item(nm), x, y)
        for nm, x, y in (("iron_shield", cx - 50, 160), ("crate", cx + 16, 168), ("starsteel_helmet", cx + 16, 146), ("bronze_platebody", cx - 30, 170), ("coins", cx - 6, 174), ("gold_ring", cx - 48, 178)):
            p.sprite(item(nm), x, y)
        # the bars
        bars = self.pointed(cx, hf, 78, y1)
        for bx in np.arange(cx - hf + 5, cx + hf, 12):
            m = bars & (np.abs(self.XX - bx) <= 1)
            p.fill(m, "#4b465c")
            p.fill(bars & (np.abs(self.XX - bx + 1) < 0.6), "#a19abb")
        for y in (90, 150):
            p.fill(bars & (np.abs(self.YY - y) <= 1.2), "#565069")
            p.fill(bars & (np.abs(self.YY - y + 1) < 0.6), "#a19abb")
        # its lock: a violet eye
        p.rect(cx - 8, 143, cx + 8, 158, "#5d5674")
        p.rect(cx - 7, 144, cx + 7, 145, "#b0a8cc")
        p.ell(cx - 5, 147, cx + 5, 155, "#17121f")
        p.ell(cx - 3, 148, cx + 3, 154, "#a06bff", 1)
        p.line([(cx, 148), (cx, 154)], "#17121f")

    def brazier(self, p, x, y):
        for s in (-1, 1):
            p.line([(x, y - 14), (x + s * 9, y + 6)], "#2f2b3c", w=2)
        p.line([(x, y - 14), (x, y + 7)], "#4a4560", w=2)
        p.poly([(x - 13, y - 26), (x + 13, y - 26), (x + 8, y - 15), (x - 8, y - 15)], "#4d475f")
        p.line([(x - 14, y - 26), (x + 14, y - 26)], "#a8a2c2", w=2)
        p.line([(x - 8, y - 15), (x + 8, y - 15)], "#24202e")

    def scales_base(self, p):
        x, y = self.L["scales"]
        p.ell(x - 13, y + 2, x + 13, y + 8, "#1b1826")
        for k, (w, col) in enumerate(((11, "#8d7440"), (8, "#b3934f"), (5, "#d8b765"))):
            p.rect(x - w, y + 3 - k * 3, x + w, y + 5 - k * 3, col)
            p.line([(x - w, y + 3 - k * 3), (x + w, y + 3 - k * 3)], "#f2dc98")
        p.rect(x - 1, y - 52, x + 1, y - 4, "#b3934f")
        p.line([(x - 1, y - 52), (x - 1, y - 4)], "#f2dc98")
        for yy in (y - 38, y - 18):
            p.ell(x - 3, yy - 2, x + 3, yy + 2, "#d8b765")

    def glass_base(self, p):
        """The great hourglass: its frame (the sand is per frame)."""
        x, y = self.L["glass"]
        p.ell(x - 19, y - 2, x + 19, y + 5, "#1b1826")
        for yy in (y - 50, y - 3):
            p.rect(x - 15, yy - 2, x + 15, yy + 2, "#6b4a6e")
            p.line([(x - 15, yy - 2), (x + 15, yy - 2)], "#b592b8")
            p.line([(x - 15, yy + 2), (x + 15, yy + 2)], "#2e1f32")
        self.skull(p, x, y - 56, 0.9)

    # ------------------------------------------------------------------ what moves
    def tear_rows(self, t):
        ys = [q[1] for q in self.tear]
        y = np.arange(self.H, dtype=np.float64)
        x = np.interp(y, ys, [q[0] for q in self.tear]) + self.L["cx"]
        w = np.interp(y, ys, self.wid, left=-1, right=-1) * (1 + 0.14 * sin(t)) * (self.L["half"] / 68)
        x = x + 0.9 * sines(TAU * (t + y / 47))
        return x, w

    def dyn(self, p, t):
        L, cx = self.L, self.L["cx"]
        # the rift: drifting nebula, stars, the tear
        n1, n2 = self.flow(3, t, 26, -10, 58, 40), self.flow(23, t, -20, 14, 36, 30)
        a = np.clip((n1 - 0.38) * 2.6, 0, 1)[..., None]
        b = np.clip((n2 - 0.46) * 2.8, 0, 1)[..., None]
        rgb = arr("#0b0820") + a * (arr("#4a2596") - arr("#0b0820")) + b * a * (arr("#b04ac0") - arr("#4a2596")) * 0.7
        tx, tw = self.tear_rows(t)
        dx = np.abs(self.XX - tx[:, None])
        w = tw[:, None]
        near = np.where(w >= 0, 1, 0) * 1.0
        ys = np.array([self.tear[0][1], self.tear[-1][1]])
        dy = np.maximum(np.maximum(ys[0] - self.YY, self.YY - ys[1]), 0)
        dist = np.sqrt(np.maximum(dx - np.maximum(w, 0), 0) ** 2 + dy ** 2)
        pulse = 0.92 + 0.08 * sin(t * 2 + 0.2)
        rgb = rgb + (decay(dist / 24) * 105 * pulse)[..., None] * VI + (decay(dist / 3.2) * 150 * pulse)[..., None] * CY
        rgb = np.where(((dx <= w) & (near > 0))[..., None], arr("#7df5e6"), rgb)
        rgb = np.where(((dx <= w - 1.6) & (near > 0))[..., None], arr("#f2fffd"), rgb)
        # thin branching cracks off it
        for k, (yy, s, ln) in enumerate(((0.18, 1, 20), (0.34, -1, 26), (0.52, 1, 30), (0.68, -1, 18), (0.8, 1, 15))):
            y = int(ys[0] + (ys[1] - ys[0]) * yy)
            x = tx[y]
            for j in range(int(ln * L["half"] / 68)):
                yj = int(y + (j * 0.45 + 2.2 * math.sin(j * 0.9 + k)) * (1 if k % 2 else -1))
                xj = int(x + s * (tw[y] + j))
                if 0 <= yj < self.H and 0 <= xj < self.W:
                    rgb[yj, xj] = rgb[yj, xj] * 0.25 + arr("#a8fff0") * 0.85 * (1 - j / ln)
        for x, y, ph, br in self.stars:
            if self.sky[y, x]:
                v = (0.25 + 0.75 * br) * (0.7 + 0.3 * sin(t * 2 + ph))
                rgb[y, x] = np.maximum(rgb[y, x], arr("#dfe2ff") * v)
        p.fill(self.sky, rgb, 1, 0)
        clean = p.copy()
        # broken islands adrift, lit on the tear's side
        for x, y, s, ph in self.rocks:
            y = y + 2.2 * sin(t + ph)
            f = 1 if x < cx else -1      # the side the tear lights
            def Q(u, v):
                return x + f * u * s, y + v * s
            p.poly([Q(-1, 0), Q(-0.55, 0.55), Q(-0.1, 1.15), Q(0.3, 0.7), Q(0.7, 0.45), Q(1, -0.05)], "#2a2052", 0.85, 0)
            p.poly([Q(0.1, 0.05), Q(0.2, 0.75), Q(0.7, 0.45), Q(1, -0.05)], "#5a46a4", 0.85, 0)
            p.poly([Q(-1, 0), Q(-0.6, -0.22), Q(0.3, -0.26), Q(1, -0.05), Q(0.2, 0.1)], "#6d58b8", 0.85, 0)
            p.line([Q(0.3, -0.26), Q(1, -0.05), Q(0.7, 0.45)], "#8ff0e4", 0.9, 0)
            if s > 12:                   # a broken pillar still stands on it
                p.rect(x - 2, y - s * 0.24 - 10, x + 2, y - s * 0.2, "#4a3c86", 0.85, 0)
                p.line([(x + f * 2, y - s * 0.24 - 9), (x + f * 2, y - s * 0.24)], "#8ff0e4", 0.9, 0)
        for im, old in zip((p.img, p.em, p.ca), (clean.img, clean.em, clean.ca)):
            im.paste(old, (0, 0), self.notsky)
        self.reaper(p, t)
        self.scales_base(p)
        self.scales(p, t)
        self.glass_base(p)
        self.sand(p, t)
        if L["shelf"]:
            for x, y, w, h, kind, ph, br in self.jars:
                self.jar(p, x, y, w, h, kind, ph, br, t)
        for x, y in L["braziers"]:
            self.flame(p, x, y - 26, 11, 22, t, x * 0.013, ("#1f8f9c", "#4fe0d0", "#d8fff6"))
        for i, (x, y) in enumerate(L["candles"]):
            for j, (dx, h) in enumerate(((-5, 9), (0, 14), (5, 7))):
                f = sin(t * (3 + j % 2) + i * 0.31 + j * 0.4)
                p.line([(x + dx, y - h - 1), (x + dx, y - h - 4 - (f > 0.2))], "#b58bff", 1)
                p.dot(x + dx, y - h - 2, "#f4ecff", 1)
        for x, ln, ph in L["lamps"]:
            self.lamp(p, x, ln, ph, t)

    def flame(self, p, x, y, w, h, t, ph, cols):
        for col, kw, kh in zip(cols, (1, 0.66, 0.3), (1, 0.7, 0.42)):
            pts = [(x - w * kw, y)]
            for i in range(-3, 4):
                u = i / 3
                tip = h * kh * (1 - u * u * 0.8) * (0.74 + 0.26 * math.sin(TAU * (t * 3 + ph + i * 0.21)) + (0.1 if i % 2 else -0.05))
                pts.append((x + u * w * kw * 0.85 + 1.3 * sin(t * 2 + ph + u * 0.3) * kh, y - tip))
            pts.append((x + w * kw, y))
            p.poly(pts, col, 1)
        p.line([(x - w, y), (x + w, y)], cols[1], 1)

    def jar(self, p, x, y, w, h, kind, ph, br, t):
        k = br * (0.78 + 0.22 * sin(t + ph))
        gx, gy = x + w / 2, y - h * 0.42
        body = mix("#142a38", "#2c8f90", k * 0.8)
        if kind == "round":
            p.ell(x, y - h + 3, x + w, y, body, 0.25 + 0.3 * k)
        else:
            p.rect(x, y - h + 4, x + w, y, body, 0.25 + 0.3 * k)
            p.rect(x + 1, y - h + 3, x + w - 1, y - h + 3, body, 0.3)
        p.rect(gx - 3, y - h, gx + 3, y - h + 3, "#8a6a4a")
        p.line([(gx - 3, y - h), (gx + 3, y - h)], "#c8a070")
        # the soul: a small face that bobs and turns
        oy = gy + 1.6 * sin(t + ph) - 1
        ox = gx + 1.0 * sin(t + ph + 0.25)
        col = mix("#1f7f84", SOUL, k)
        p.ell(ox - 3, oy - 3, ox + 3, oy + 2, col, 0.55 + 0.45 * k)
        p.line([(ox - 1 - sin(t + ph), oy + 3), (ox + sin(t * 2 + ph), oy + 5)], col, 0.5 + 0.3 * k)
        p.dot(ox, oy - 2, SOULHI, k)
        p.dot(ox - 1.4, oy - 0.4, "#0c2a30", 0.3)
        p.dot(ox + 1.4, oy - 0.4, "#0c2a30", 0.3)
        p.line([(x + 1, y - h + 5), (x + 1, y - 3)], "#b8f4ee", 0.35)

    def lamp(self, p, x, ln, ph, t):
        s = 0.09 * sin(t + ph)
        ox, oy = x + ln * math.sin(s), ln * math.cos(s)
        for k in range(0, int(ln), 3):
            q = k / ln
            p.line([(x + (ox - x) * q, k), (x + (ox - x) * q, k + 1)], "#8d86a6" if k % 2 else "#4a4560")
        p.poly([(ox - 6, oy + 3), (ox, oy - 2), (ox + 6, oy + 3)], "#5d5674")
        p.rect(ox - 5, oy + 3, ox + 5, oy + 15, "#1c4a52", 0.5)
        b = 1.2 * sin(t * 2 + ph)
        p.ell(ox - 3, oy + 6 + b, ox + 3, oy + 11 + b, SOUL, 1)
        p.dot(ox - 1, oy + 7 + b, SOULHI, 1)
        for dx in (-5, 5):
            p.line([(ox + dx, oy + 3), (ox + dx, oy + 15)], "#3a3548")
        p.rect(ox - 6, oy + 15, ox + 6, oy + 16, "#7b7596")

    def scales(self, p, t):
        """Weighing: a soul against a feather, the beam tipping gently."""
        x, y = self.L["scales"]
        s = 0.13 * sin(t)
        yb = y - 50
        ends = [(x + k * 17 * math.cos(s), yb + k * 17 * math.sin(s)) for k in (-1, 1)]
        p.line(ends, "#d8b765", w=2)
        p.line([(ends[0][0], ends[0][1] - 1), (ends[1][0], ends[1][1] - 1)], "#f8e8b0")
        p.ell(x - 3, yb - 3, x + 3, yb + 3, "#f2dc98")
        for i, (ex, ey) in enumerate(ends):
            sw = 0.8 * sin(t + 0.25)
            for k in (-7, 7):
                p.line([(ex, ey), (ex + k + sw, ey + 20)], "#9b8350")
            p.poly([(ex - 8 + sw, ey + 20), (ex + 8 + sw, ey + 20), (ex + 4 + sw, ey + 24), (ex - 4 + sw, ey + 24)], "#c09c50")
            p.line([(ex - 8 + sw, ey + 20), (ex + 8 + sw, ey + 20)], "#f8e8b0")
            if i == 0:
                b = 1.0 * sin(t * 2)
                p.ell(ex - 4 + sw, ey + 11 + b, ex + 4 + sw, ey + 18 + b, SOUL, 1)
                p.poly([(ex - 3 + sw, ey + 13 + b), (ex + sw + 1.5 * sin(t * 2 + 0.3), ey + 5 + b), (ex + 3 + sw, ey + 13 + b)], SOUL, 0.9)
                p.ell(ex - 2 + sw, ey + 12 + b, ex + 1 + sw, ey + 15 + b, SOULHI, 1)
            else:
                p.line([(ex - 5 + sw, ey + 19), (ex + 1 + sw, ey + 15), (ex + 7 + sw, ey + 13)], "#e8e4f2", w=2)
                p.line([(ex - 6 + sw, ey + 19), (ex + 7 + sw, ey + 13)], "#a59fc0")

    def sand(self, p, t):
        """The great hourglass, always running, always half full."""
        x, y = self.L["glass"]
        top, bot, mid = y - 47, y - 6, y - 26.5
        for yy in range(int(top), int(bot) + 1):
            q = abs(yy - mid) / 20.5
            hw = 1.2 + 10.5 * min(1, q * 1.25) ** 0.8
            p.line([(x - hw, yy), (x + hw, yy)], "#22263c", 0.12)
            if yy < mid and yy > top + 9:                               # upper bulb: a dished surface
                p.line([(x - hw + 1.5, yy), (x + hw - 1.5, yy)], "#3fb8ae" if (yy + int(t * 48)) % 3 else "#55d6c8", 0.75)
            heap = (yy - (bot - 13)) / 13
            if heap > 0:                                                # lower bulb: a heap
                k = min(hw - 1.5, heap * 13)
                p.line([(x - k, yy), (x + k, yy)], "#46c4b8", 0.75)
                p.dot(x - k, yy, "#a4fff2", 0.9)
            p.dot(x - hw, yy, "#c9c4ea", 0.35)
            p.dot(x + hw, yy, "#8f88b4", 0.2)
        for k in range(9):
            yy = mid - 1 + ((k / 9 + t * 4) % 1) * 15
            p.dot(x, yy, "#d8fff8", 1)
        p.line([(x, mid), (x, bot - 13)], "#6fe8da", 0.8)
        for s in (-1, 1):
            p.line([(x + s * 13, y - 48), (x + s * 13, y - 5)], "#7a567e", w=2)
            p.line([(x + s * 13 - 1, y - 48), (x + s * 13 - 1, y - 5)], "#c49cc6")

    def reaper(self, p, t):
        """The keeper on his threshold, dark against the tear, its light down both his sides."""
        x, y = self.L["reaper"]
        b = 0.8 * sin(t)                # breath
        dk, md, hi = "#0d0b16", "#1a1628", "#2a2440"
        # scythe, held upright at his left hand; the blade arcs over his head
        sx = x + 26
        p.line([(sx + 2, y - 2), (sx - 2, y - 104)], "#5b4438", 0, w=3)
        p.line([(sx + 3, y - 2), (sx - 1, y - 104)], "#a08068", 0.25)
        blade = [(sx - 1, y - 106), (sx - 16, y - 112), (sx - 34, y - 109), (sx - 50, y - 96), (sx - 34, y - 102), (sx - 16, y - 103), (sx - 1, y - 99)]
        p.poly(blade, "#8f93b4", 0.3)
        p.line(blade[:4], "#e6eaff", 0.8)
        p.line(blade[3:], "#c4fff6", 0.9)
        p.rect(sx - 4, y - 107, sx + 2, y - 98, "#4b465c")
        # robe: shoulders to a ragged hem that drifts
        hem = []
        for i in range(-8, 9):
            u = i / 8
            hem.append((x + u * 29 + 1.8 * sin(t + u * 0.6), y - (3.5 if i % 2 else 0) + 1.2 * sin(t + i * 0.17)))
        body = [(x - 16, y - 62 + b), (x - 20, y - 44 + b), (x - 23, y - 22)] + hem + [(x + 23, y - 22), (x + 21, y - 44 + b), (x + 16, y - 62 + b), (x + 8, y - 72 + b), (x - 8, y - 72 + b)]
        p.poly(body, md)
        for u in (-0.62, -0.3, 0.08, 0.42, 0.72):    # folds
            top = (x + u * 13, y - 50 + b)
            bot = (x + u * 28 + 1.8 * sin(t + u * 0.6), y - 4)
            p.poly([top, (bot[0] - 3, bot[1]), (bot[0] + 2, bot[1])], dk if u < 0.4 else hi)
            p.line([top, (bot[0] - 3, bot[1])], hi)
        # sleeves; the right one reaches out toward you, palm up
        p.poly([(x + 13, y - 62 + b), (x + 22, y - 54 + b), (x + 29, y - 50 + b), (x + 27, y - 36 + b), (x + 17, y - 42 + b)], hi)
        p.poly([(x + 27, y - 50 + b), (x + 29, y - 50 + b), (x + 27, y - 35 + b), (x + 24, y - 37 + b)], dk)
        p.poly([(x - 13, y - 62 + b), (x - 24, y - 50 + b), (x - 34, y - 45 + b), (x - 31, y - 32 + b), (x - 17, y - 38 + b)], hi)
        p.poly([(x - 33, y - 45 + b), (x - 35, y - 44 + b), (x - 32, y - 31 + b), (x - 29, y - 33 + b)], dk)
        for k in range(4):
            p.line([(sx - 3, y - 50 + b + k * 2.4), (sx + 3, y - 50 + b + k * 2.4)], "#d8d2c6", 0.15)
        for k in range(4):
            p.line([(x - 34, y - 39 + b + k * 0.6), (x - 41 + k, y - 41 + b + k * 1.5)], "#d8d2c6", 0.2)
        # a soul over his palm
        by = y - 51 + 1.8 * sin(t + 0.3)
        p.ell(x - 42, by - 3, x - 35, by + 4, SOUL, 1)
        p.poly([(x - 41, by - 1), (x - 38 + 1.5 * sin(t * 2), by - 9), (x - 36, by - 1)], SOUL, 0.9)
        p.ell(x - 40, by - 2, x - 37, by + 1, SOULHI, 1)
        # mantle and hood
        p.poly([(x - 19, y - 58 + b), (x - 12, y - 72 + b), (x + 12, y - 72 + b), (x + 19, y - 58 + b), (x + 8, y - 53 + b), (x, y - 50 + b), (x - 8, y - 53 + b)], "#231e36")
        p.line([(x - 19, y - 58 + b), (x - 8, y - 53 + b), (x, y - 50 + b), (x + 8, y - 53 + b), (x + 19, y - 58 + b)], "#4a4168")
        p.poly([(x - 13, y - 66 + b), (x - 14, y - 78 + b), (x - 9, y - 89 + b), (x + 1, y - 95 + b), (x + 10, y - 89 + b), (x + 14, y - 78 + b), (x + 13, y - 66 + b), (x, y - 60 + b)], "#1e1a30")
        p.ell(x - 9, y - 86 + b, x + 9, y - 64 + b, "#06050b")
        self.skull(p, x, y - 76 + b, 1.3, "#d9d3c4")
        g = 0.8 + 0.2 * sin(t * 2)
        for s in (-1, 1):
            p.rect(x + s * 3 - 1, y - 77 + b, x + s * 3, y - 76 + b, mix("#1a5a5c", "#9ffff0", g), 1)
        p.line([(x - 9, y - 84 + b), (x, y - 89 + b), (x + 9, y - 84 + b)], "#0a0812")
        # the tear's light round his edges
        rim, glow = "#7ce9dc", 0.75
        for s in (-1, 1):
            p.line([(x + s * 13, y - 67 + b), (x + s * 14, y - 78 + b), (x + s * 9.5, y - 89 + b), (x + (1 if s > 0 else 0), y - 95 + b)], rim, glow)
            p.line([(x + s * 13, y - 70 + b), (x + s * 19, y - 58 + b)], rim, glow * 0.7)
        p.line([(x - 23, y - 51 + b), (x - 34, y - 46 + b)], rim, glow * 0.6)
        for s in (-1, 1):
            p.line([(x + s * 20, y - 36), (x + s * 23.5, y - 20), (x + s * 28, y - 6)], rim, glow * 0.45)

    # ------------------------------------------------------------------ light
    def ambient(self, t):
        return np.array((0.30, 0.28, 0.42))

    def lights(self, t):
        L, cx = self.L, self.L["cx"]
        k = L["half"] / 68
        pulse = 1 + 0.07 * sin(t) + 0.04 * sin(t * 2 + 0.2)
        out = [(cx, L["spring"] + 6, 190 * k, 170, LAV, 0.75 * pulse, 0.05), (cx, L["spring"] + 10, 120 * k, 130, CY, 0.55 * pulse, 0.03),
               (cx, L["floor"] + 14, 120 * k, 54, CY, 0.75 * pulse, 0.02)]
        for x, y in L["braziers"]:
            f = 0.9 + 0.1 * sin(t * 3 + x * 0.01) + 0.05 * sin(t * 7)
            out.append((x, y - 36, 84, 92, CY, 1.05 * f, 0.10))
        for i, (x, y) in enumerate(L["candles"]):
            f = 0.88 + 0.12 * sin(t * 4 + i * 0.3)
            out.append((x, y - 14, 62, 46, VI, 1.25 * f, 0.10))
        for x, ln, ph in L["lamps"]:
            out.append((x + ln * 0.09 * sin(t + ph), ln + 8, 52, 52, CY, 0.7, 0.07))
        if L["shelf"]:
            x0, y0, x1, y1 = L["shelf"]
            out.append(((x0 + x1) / 2, 130, 86, 116, CY, 0.8 + 0.06 * sin(t), 0.03))
            x0, y0, x1, y1 = L["keep"]
            out.append(((x0 + x1) / 2, 150, 82, 104, VI, 1.7 + 0.1 * sin(t + 0.5), 0.05))
            out.append(((x0 + x1) / 2, 110, 80, 90, LAV, 0.75, 0))
        gx, gy = L["glass"]
        out.append((gx, gy - 20, 40, 40, CY, 0.45, 0.03))
        return out

    def air(self, rgb, light, t):
        fl, W, H = self.L["floor"] + 6, self.W, self.H
        # the polished floor gives the hall back, broken by a slow ripple
        ys = np.arange(fl, H)
        src = np.clip(2 * fl - ys - 4 - ((ys - fl) * 0.7).astype(int), 0, fl - 1)
        off = np.round(1.6 * sines(TAU * (t + ys / 9.0)) * (ys - fl) / 26).astype(int)
        for y, s, o in zip(ys, src, off):
            row = np.roll(rgb[s], o, 0)
            row = sum(np.roll(row, j, 0) for j in range(-3, 4)) / 7
            rgb[y] += row * 0.30 * max(0, 1 - (y - fl) / (H - fl) * 0.7)
        # low mist, lit by what's near
        n = self.flow(71, t, 44, 3, 60, 14)
        band = np.clip(1 - np.abs(self.YY - (fl + 8)) / 30, 0, 1)
        m = (np.clip((n - 0.4) * 2.2, 0, 1) * band * 0.5)[..., None]
        rgb = rgb * (1 - m) + (np.clip(light, 0, 1.6) * np.array((120, 128, 168.0))) * m
        return rgb

    def post(self, d, t):
        """Souls: out of the tear, over his shoulders, to the shelves, the scales and the great glass."""
        L, cx = self.L, self.L["cx"]
        sx, sy = L["scales"]
        gx, gy = L["glass"]
        for u, v, ph in self.stream:
            p0 = (cx + (u - 0.5) * 8, L["spring"] - 20 + v * 60)
            if L["shelf"] and u < 0.42:
                x0, y0, x1, y1 = L["shelf"]
                p2, p1 = (x0 + 14 + v * (x1 - x0 - 28), 62 + ph * 120), (cx - 78, 34 + ph * 60)
            elif u < 0.72:
                p2, p1 = (sx - 17, sy - 38), (sx - 6 + ph * 20, L["spring"] - 34 + v * 30)
            else:
                p2, p1 = (gx, gy - 52), (gx + 10 - v * 20, L["spring"] - 30 + v * 50)
            for k in range(11):
                q = (t + ph) % 1 - k * 0.012
                if q < 0:
                    continue
                a = min(1, q * 7, (1 - (t + ph) % 1) * 7) * (1 - k / 11)
                x = (1 - q) ** 2 * p0[0] + 2 * q * (1 - q) * p1[0] + q * q * p2[0] + 2.4 * sin(q * 2 + ph)
                y = (1 - q) ** 2 * p0[1] + 2 * q * (1 - q) * p1[1] + q * q * p2[1] + 1.6 * sin(q * 3 + v)
                if k == 0:
                    d.ellipse([x - 1, y - 1, x + 1, y + 1], fill=(220, 255, 248, int(255 * a)))
                else:
                    d.point((x, y), fill=(110, 240, 224, int(200 * a)))


def frames(tall=False):
    s = Hall(TALL if tall else WIDE)
    return [s.frame(i / N) for i in range(N)]


def specs(draw):
    """Yields (spec name, its BackdropFx spec, blur name, first frame blurred, frames)."""
    for tall in (False, True):
        f = draw(frames, tall)
        yield ("reaperhall_living" + ("_portrait" if tall else ""), spec("living_reaperhall", f),
               "reaperhall%s_blur" % ("_tall" if tall else ""), f[0].filter(ImageFilter.GaussianBlur(BLUR)), f)
