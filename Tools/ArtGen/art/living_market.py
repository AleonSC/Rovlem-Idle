"""The Trading Post page in "living light" (Settings > Living light backdrops; mockups/hall-post-living): the market on the
grassland west of camp, a 4 s loop per time of day, wide (480x270, "trading_living_<look>") and upright ("..._portrait",
160x284), played behind the page at 60% by PageScene through LivingLooks.

What moves: striped awnings, bunting, lanterns, hung goods and the balance; the mill's sails, the horse grazing, clouds
and their shadows; pecking hens and butterflies by day, fireflies and moths at night (the hens roost)."""

import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import barn_poses
from . import market_goods as G
from .living_pages import BLUR, N, TAU, Scene, arr, c, decay, item, mix, mul, sin, sines, spec

LAMP = np.array((1.0, 0.70, 0.36))
LOOK_NAMES = ("night", "dawn", "day", "dusk")  # DayLight.Night .. Dusk
# sky top/middle/foot, ambient, direct light (colour, strength), lamps, cloud light/shade, far hills' tint, haze
LOOKS = {
    "day": dict(sky=("#3d88cc", "#74b6e2", "#c4e4ee"), amb=(0.66, 0.70, 0.78), sun=(0.42, 0.38, 0.28), lamp=0.18, cloud=("#ffffff", "#c4d8e8"), haze=("#b6d6e4", 0.55), orb=(0.71, 26)),
    "dusk": dict(sky=("#4a3672", "#b85a72", "#ffb060"), amb=(0.50, 0.38, 0.50), sun=(0.50, 0.26, 0.10), lamp=0.85, cloud=("#ffb884", "#8a4a78"), haze=("#d08068", 0.55), orb=(0.60, 84)),
    "night": dict(sky=("#0b1030", "#1a2450", "#35467c"), amb=(0.24, 0.28, 0.48), sun=(0.06, 0.08, 0.14), lamp=1.15, cloud=("#4a5a90", "#26305c"), haze=("#26325e", 0.6), orb=(0.68, 28)),
    "dawn": dict(sky=("#5f6cae", "#c890ac", "#f8c89c"), amb=(0.58, 0.52, 0.62), sun=(0.42, 0.30, 0.20), lamp=0.5, cloud=("#ffe4d0", "#b48cae"), haze=("#e0b4b4", 0.6), orb=(0.55, 92)),
}
WIDE = {"size": (480, 270), "horizon": 116, "ground": 208, "cx": 240,
        "stalls": [dict(x=(16, 172), top=56, cols=("#c23c34", "#f0e2c4"), kind="food"), dict(x=(308, 464), top=56, cols=("#2f7f86", "#f0e2c4"), kind="mine")],
        "rope": [(166, 52), (314, 52)], "sag": 20, "mill": (206, 104), "wagon": (268, 172), "horse": (196, 134),
        "sign": (240, 250), "fire": (240, 0), "hens": [(204, 226, "r", 0.0), (290, 240, "l", 0.4), (274, 222, "l", 0.7)],
        "front": True, "lamps": [(203, 0.25), (240, 0.5), (277, 0.75)]}
TALL = {"size": (160, 284), "horizon": 84, "aw": 28, "ground": 234, "cx": 80,
        "stalls": [dict(x=(12, 148), top=122, cols=("#c23c34", "#f0e2c4"), kind="mix")],
        "rope": [(-6, 40), (166, 40)], "sag": 22, "mill": (30, 92), "wagon": (104, 120), "horse": None,
        "sign": None, "hens": [(60, 238, "r", 0.0), (94, 246, "l", 0.5)],
        "front": True, "lamps": [(30, 0.2), (80, 0.5), (130, 0.8)]}


def farm(n):
    return item(n, "Farm")


class Post(Scene):
    bloom = 0.75

    def __init__(self, lay, look):
        self.L, self.look, self.K = lay, look, LOOKS[look]
        super().__init__(*lay["size"], "trading-post-%d" % lay["size"][0])

    # ------------------------------------------------------------------ the still market
    def build(self, p):
        L, W, H, r = self.L, self.W, self.H, self.rng
        hz, gr, cx = L["horizon"], L["ground"], L["cx"]
        self.shadow = np.ones((H, W))
        x = np.arange(W)
        haze, hk = self.K["haze"]
        # far mountains, then rolling hills, each nearer band less hazed
        def band(base, amp, cell, seed, dark, light, k, lit):
            top = base - amp * self.fbm(seed, x, np.zeros(W), cell, 9, 3)
            d = self.YY - top[None, :]
            sl = np.roll(top, -4) - np.roll(top, 4)
            v = 0.5 - 0.07 * sl[None, :] * decay(np.clip(d, 0, 99) / 14) + (self.fbm(seed + 9, self.XX + d * 0.8, self.YY, 16, 5) - 0.5) * 0.7
            v = np.floor(np.clip(v, 0, 1) * 4 + 0.5)[..., None] / 4
            rgb = arr(dark) + (arr(light) - arr(dark)) * v
            rgb = rgb * (1 - k) + arr(haze) * k
            p.fill((d >= 0) & (self.YY < gr + 4), rgb, 0 if lit else 0.85, lit)
            return top
        self.sky_bot = band(hz + 4, 62, 46, 31, "#5a6a8c", "#a4b0c8", hk * 1.3, 0)
        band(hz + 10, 34, 70, 47, "#4c7a56", "#8cb468", hk * 0.75, 0)
        hill = band(hz + 22, 24, 96, 63, "#4c7a3a", "#90b850", hk * 0.3, 0.12)
        self.hill = hill
        # little woods on the near hill
        for _ in range(W // 9):
            tx = r.randint(0, W - 1)
            ty = hill[tx] + r.randint(1, 8)
            s = r.randint(3, 6)
            col = mix(r.choice(("#35602e", "#3f6c34", "#2f5630")), haze, hk * 0.25)
            p.ell(tx - s, ty - s * 1.6, tx + s, ty + 1, col, 0, 0.12)
            p.ell(tx - s + 1, ty - s * 1.6, tx + s * 0.3, ty - s * 0.6, mul(col, 1.3), 0, 0.12)
        # meadow, then the trodden market ground
        n = self.fbm(5, self.XX, self.YY * 2.2, 22, 12)
        q = np.clip((self.YY - (hz + 20)) / (H - hz - 20), 0, 1)
        g = arr("#5f8c3c") + (np.floor(np.clip((n - 0.25) * 2, 0, 1) * 5) / 5)[..., None] * (arr("#94b850") - arr("#5f8c3c"))
        edge = hill[None, :] + 15 + 4 * self.fbm(8, self.XX, self.YY * 0, 30, 9)
        p.fill(self.YY > edge, g * (0.92 + 0.12 * q[..., None]), 0, 0.35)
        half = 7 + 150 * np.clip((self.YY - hz - 24) / (gr - hz - 14), 0, 9) ** 2.0 * (W / 480) ** 0.4
        bend = cx + 26 * sines((np.arange(H) - gr) / 24.0)[:, None] * np.clip((gr - self.YY) / 60, 0, 1)
        rag = (self.fbm(12, self.XX, self.YY, 9, 5) - 0.5) * 14
        m = np.floor(np.clip((self.fbm(15, self.XX, self.YY * 2.4, 18, 10) - 0.2) * 1.7, 0, 1) * 5) / 5
        dirt = arr("#a07a50") + m[..., None] * (arr("#cba878") - arr("#a07a50"))
        path = (np.abs(self.XX - bend) < half + rag) & (self.YY > edge + 3)
        p.fill(path, dirt, 0, 1)
        for s in (-1, 1):       # wheel ruts up the road
            p.fill(path & (np.abs(self.XX - bend - s * half * 0.34) < 0.6 + half * 0.03) & (self.YY < gr + 30), "#8a6844", 0, 1)
        for _ in range(W * 2):
            gx, gy = r.randint(0, W - 1), r.randint(int(hz + 40), H - 2)
            if not path[gy, gx]:
                col = r.choice(("#4f7a30", "#a4c65c", "#7ca244"))
                p.line([(gx, gy), (gx, gy - r.randint(1, 3))], col, 0, 0.7)
                if r.random() < 0.10:
                    p.dot(gx, gy - 3, r.choice(("#f4e8a0", "#f0f0ff", "#e08aa0")), 0, 0.7)
            elif gy > gr - 10 and r.random() < 0.35:
                p.line([(gx, gy), (gx + r.randint(1, 3), gy)], r.choice(("#86643f", "#dcc096", "#7c7468")))
        self.mill(p)
        self.wagon(p, *L["wagon"])
        for st in L["stalls"]:
            self.stall(p, st)
        if L["sign"]:
            self.sign(p, *L["sign"])
        self.front(p)
        self.far = (np.asarray(p.em) == 0) & (np.asarray(p.ca) == 0)
        self.blooms = np.where(self.YY < hz + 24, 0.0 if self.look in ("day", "dawn") else 0.35, 1.0)[..., None]
        self.stars = [(r.randint(0, W - 1), r.randint(0, hz), r.random(), r.random()) for _ in range(W // 3)]
        self.flies = [(r.random(), r.random(), r.random()) for _ in range(26 if W > 200 else 12)]
        self.motes = [(r.random(), r.random(), r.random()) for _ in range(30)]

    def foot(self, x0, x1, y, k=0.5, h=4):
        """A soft contact shadow, painted into the ground before the thing on it."""
        g = np.clip(1.25 - np.sqrt(((self.XX - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2 + ((self.YY - y) / h) ** 2), 0, 1)
        a = np.asarray(self.p.img).astype(np.float64) * (1 - np.clip(g * 2, 0, 1) * (1 - k))[..., None]
        self.p.img.paste(Image.fromarray(a.astype(np.uint8)))

    def mill(self, p):
        x, _ = self.L["mill"]
        y = self.hill[x] + 4
        self.hub = (x, y - 27)
        k = self.K["haze"][1] * 0.35
        for i in range(-6, 7):
            q = (i + 6) / 12
            col = mix(mix("#f0e4cc", "#8c7c70", q), self.K["haze"][0], k)
            p.line([(x + i, y), (x + i * 0.62, y - 24)], col, 0, 0.12)
        p.poly([(x - 5, y - 24), (x + 5, y - 24), (x + 2, y - 31), (x - 2, y - 31)], mix("#8a4a3a", self.K["haze"][0], k), 0, 0.12)
        p.rect(x - 1, y - 5, x + 1, y, "#5a4030", 0, 0.12)
        p.rect(x - 1, y - 16, x + 1, y - 13, "#ffd080" if self.look in ("night", "dusk") else "#4a4048", 1 if self.look in ("night", "dusk") else 0, 0.1)

    def wagon(self, p, x, y):
        """The merchant's covered wagon, side on, back from the stalls. x: its middle, y: the ground under it."""
        self.foot(x - 34, x + 34, y + 1, 0.55, 5)
        for wx in (x - 20, x + 20):
            p.ell(wx - 10, y - 19, wx + 10, y + 1, "#5a3a22", 0, 0.8)
            p.ell(wx - 8, y - 17, wx + 8, y - 1, "#3a2a20", 0, 0.8)
            for k in range(8):
                a = k * math.pi / 8
                p.line([(wx - 8 * math.cos(a), y - 9 - 8 * math.sin(a)), (wx + 8 * math.cos(a), y - 9 + 8 * math.sin(a))], "#8a5c34", 0, 0.8)
            p.ell(wx - 2, y - 11, wx + 2, y - 7, "#c89a58", 0, 0.8)
        p.poly([(x - 32, y - 27), (x + 32, y - 27), (x + 28, y - 13), (x - 28, y - 13)], "#8a5a30", 0, 0.8)
        for k in (0, 5, 10):
            p.line([(x - 31 + k * 0.3, y - 26 + k), (x + 31 - k * 0.3, y - 26 + k)], "#b07c46" if k == 0 else "#66401f", 0, 0.8)
        for i in range(-33, 34):        # the canvas over its hoops
            u = i / 33
            top = y - 28 - 29 * math.sqrt(max(0, 1 - abs(u) ** 3.2))
            hoop = abs(math.sin((u + 1) * math.pi * 2))
            col = mix("#c4b08c", "#fbf0d8", 0.35 + 0.65 * hoop)
            p.line([(x + i, top), (x + i, y - 28)], mul(col, 1 - 0.16 * max(0, u)), 0, 0.8)
            p.dot(x + i, top, "#fff8e8", 0, 0.8)
            p.line([(x + i, y - 34), (x + i, y - 28)], mul(col, 0.8), 0, 0.8)
        p.ell(x - 5, y - 50, x + 5, y - 40, "#c9a040", 0, 0.8)     # a painted coin on it
        p.ell(x - 4, y - 49, x + 4, y - 41, "#e8c860", 0, 0.8)
        p.rect(x - 1, y - 47, x + 1, y - 43, "#a87c28", 0, 0.8)

    def sign(self, p, x, y):
        """The crossroads sign from the page's own icon, with a balance hung under it."""
        self.foot(x - 16, x + 16, y + 1, 0.5, 4)
        p.rect(x - 2, y - 62, x + 2, y, "#7a5230")
        p.line([(x - 2, y - 62), (x - 2, y)], "#b07c4a")
        p.line([(x + 2, y - 62), (x + 2, y)], "#4a301c")
        p.poly([(x - 4, y - 62), (x + 4, y - 62), (x, y - 67)], "#8a5c34")
        for yy, s, w in ((y - 57, 1, 25), (y - 42, -1, 23)):
            pts = [(x - s * 15, yy), (x + s * w, yy), (x + s * (w + 7), yy + 5), (x + s * w, yy + 10), (x - s * 15, yy + 10)]
            p.poly(pts, "#a8703c")
            p.line([pts[0], pts[1], pts[2]], "#dca468")
            p.line([pts[2], pts[3], pts[4]], "#5c3a1e")
            for k, ln in ((3, 18), (6, 12)):    # carved words, suggested
                p.line([(x - 9, yy + k), (x - 9 + ln, yy + k)], "#5c3a1e")
            p.dot(x, yy + 2, "#e8c860")
            p.dot(x, yy + 8, "#e8c860")
        for i, gx in enumerate((-10, -6, 7, 10)):
            p.line([(x + gx, y + 1), (x + gx + (i % 2) * 2 - 1, y - 5)], "#6c9438")

    # stalls -------------------------------------------------------------------
    def crate(self, p, x, y, w, good, step, h=9, rows=3):
        """A tilted display crate on the counter, heaped with a good: the back rows higher and darker."""
        good = good if isinstance(good, tuple) else (good,)
        top = y - h - rows * 5
        p.poly([(x + 3, top), (x + w - 3, top), (x + w, y - h), (x, y - h)], "#3a2616")
        p.line([(x + 3, top), (x + w - 3, top)], "#7a5230")
        for row in range(rows):
            yy, k = y - h - (rows - 1 - row) * 5 + 2, 0.7 + 0.3 * (row + 1) / rows
            n = int((w - 6) // step) - (row % 2)
            for i in range(n):
                gx = x + w / 2 + (i - (n - 1) / 2) * step
                good[(i + row) % len(good)](p, gx, yy, k)
        p.rect(x, y - h, x + w, y - 1, "#96673a")
        p.line([(x, y - h), (x + w, y - h)], "#d29c60")
        p.line([(x, y - h // 2 - 1), (x + w, y - h // 2 - 1)], "#6a4424")
        p.line([(x, y - 1), (x + w, y - 1)], "#4a2e18")
        for bx in (x + 1, x + w - 3):
            p.rect(bx, y - h, bx + 2, y - 1, "#7a5230")
            p.dot(bx + 1, y - h + 2, "#e0c890")

    def stall(self, p, st):
        L, r = self.L, self.rng
        x0, x1 = st["x"]
        top, gr = st["top"], L["ground"]
        y_aw, y_ct = top + L.get("aw", 34), gr - 34          # the awning's hem, the counter's top
        st["hem"], st["counter"] = y_aw, y_ct
        self.foot(x0 - 6, x1 + 6, gr + 6, 0.45, 9)
        # the back: planks and shelves in the shade
        p.rect(x0 + 4, top + 10, x1 - 4, y_ct, "#5c4030")
        for x in range(x0 + 6, x1 - 6, 9):
            p.line([(x, top + 10), (x, y_ct)], "#432c20")
            p.line([(x + 1, top + 10), (x + 1, y_ct)], "#6e4e3a")
        w = x1 - x0
        shelf = y_aw + 42
        if shelf + 26 < y_ct:
            p.rect(x0 + 6, shelf, x1 - 6, shelf + 3, "#8a5c38")
            p.line([(x0 + 6, shelf), (x1 - 6, shelf)], "#bc8450")
            p.line([(x0 + 6, shelf + 4), (x1 - 6, shelf + 4)], "#2e1e14")
            back = {"food": (G.cheese, G.pot("#b85a3c"), G.loaves, G.pot("#4a7a9a", 5, 16), G.eggs, G.pot("#c8a050"), G.cheese),
                    "mine": (G.bolts("#8a3a5a", "#3a6a8a", "#c8a050"), G.helm, G.gems, G.pot("#6a4a8a", 5, 15), G.ingots, G.bolts("#4a7a4a", "#b85a3c"))}[st["kind"]]
            for i, g in enumerate(back):
                g(p, x0 + 21 + i * (w - 42) / (len(back) - 1), shelf - 1)
        lav, sage, mint = G.herb("#6c8a4c", "#a878e0"), G.herb("#8aa470"), G.herb("#4c9a4c", "#e8f0d8")
        hang = {"food": (lav, G.ham, sage, mint, G.pan, lav, G.ham, mint),
                "mine": (G.hide("#b07848"), G.shield, G.sword, G.hide("#8a5230"), G.sword, G.shield, G.hide("#c89868")),
                "mix": (lav, G.hide("#b07848"), sage, G.shield, mint, G.sword)}[st["kind"]]
        st["hang"] = [(g, x0 + 19 + i * (w - 38) / (len(hang) - 1), i * 0.17) for i, g in enumerate(hang)]
        # posts and counter
        for x in (x0 + 3, x1 - 7):
            p.rect(x, y_aw - 6, x + 4, gr + 5, "#7e5432")
            p.line([(x, y_aw - 6), (x, gr + 5)], "#b8804c")
            p.line([(x + 4, y_aw - 6), (x + 4, gr + 5)], "#4c301c")
        p.rect(x0 + 1, y_ct, x1 - 1, gr + 4, "#8c5c34")
        for i, x in enumerate(range(x0 + 1, x1 - 1, 13)):
            col = ("#94623a", "#875832", "#9c6a40")[i % 3]
            p.rect(x, y_ct + 5, min(x + 12, x1 - 1), gr + 4, col)
            p.line([(x, y_ct + 5), (x, gr + 4)], "#5a3a20")
            p.line([(x + 1, y_ct + 6), (x + 1, gr + 4)], mul(col, 1.2))
        p.rect(x0 - 3, y_ct - 1, x1 + 3, y_ct + 4, "#b07a46")
        p.line([(x0 - 3, y_ct - 1), (x1 + 3, y_ct - 1)], "#e8b878")
        p.line([(x0 - 3, y_ct + 5), (x1 + 3, y_ct + 5)], "#3e2816")
        # a cloth down its front with the guild's coin
        m = (x0 + x1) / 2
        a, b = st["cols"]
        p.poly([(m - 20, y_ct + 4), (m + 20, y_ct + 4), (m + 20, gr - 6), (m, gr + 1), (m - 20, gr - 6)], mul(a, 0.92))
        p.line([(m - 20, gr - 6), (m, gr + 1), (m + 20, gr - 6)], "#e8c860")
        p.line([(m - 20, gr - 8), (m, gr - 1), (m + 20, gr - 8)], "#a87c28")
        p.ell(m - 6, y_ct + 8, m + 6, y_ct + 20, "#a87c28")
        p.ell(m - 5, y_ct + 8, m + 5, y_ct + 18, "#f0cc64")
        p.rect(m - 1, y_ct + 11, m + 1, y_ct + 15, "#a87c28")
        # what's for sale
        red, plum, pear, onion = G.ball("#d83a34", "#5c9a3c"), G.ball("#7a4ab0", "#5c9a3c"), G.ball("#c8cc48", "#5c9a3c"), G.ball("#cc8040")
        salmon, perch = G.fish("#7c8ca4", "#f09080"), G.fish("#5c8a4c", "#e8d8a0")
        sale = {"food": [(4, 37, red, 7), (43, 37, (salmon, perch), 13), (82, 33, (plum, pear), 7), (117, 36, G.cabbage, 10)],
                "mine": [(4, 40, (G.ore("#f08040"), G.ore("#f0c840")), 10), (46, 36, G.log(), 9), (110, 43, (G.bar("#c86a3c"), G.bar("#a8b0c4"), G.bar("#e8b83c")), 13)],
                "mix": [(3, 32, (red, plum), 7), (37, 36, (salmon, perch), 13), (95, 38, (G.ore("#f08040"), G.ore("#f0c840")), 10)]}[st["kind"]]
        for dx, cw, g, step in sale:
            self.crate(p, x0 + dx, y_ct, cw, g, step)
        st["scale"] = {"mine": (x0 + 96, y_ct - 1), "mix": (x0 + 84, y_ct - 1)}.get(st["kind"])
        # shade under the awning, deepest at the back
        d = np.clip((self.YY - y_aw + 8) / 12, 0, 1) * np.clip((gr + 14 - self.YY) / 40, 0, 1)
        ins = (self.XX >= x0 + 1) & (self.XX <= x1 - 1) & (self.YY > y_aw - 8) & (self.YY < gr + 5)
        back_ = 0.66 + 0.24 * np.clip((self.YY - y_ct + 26) / 22, 0, 1)
        self.shadow = np.where(ins, np.minimum(self.shadow, 1 - d * (1 - back_)), self.shadow)

    def front(self, p):
        """Nearest us: barrels, sacks, crates and the merchant's rug at the stalls' feet."""
        L, W, gr = self.L, self.W, self.L["ground"]

        def barrel(x, y, w=22, h=30, top=None):
            self.foot(x - w * 0.62, x + w * 0.62, y, 0.45, 4)
            for i in range(-w // 2, w // 2 + 1):
                u = i / (w / 2)
                tone = 1.12 - 0.5 * abs(u + 0.3)
                bow = 2 * (1 - u * u)
                col = mul("#5c391f" if (i + 40) % 6 == 0 else "#a06a3c", tone)
                p.line([(x + i, y - h), (x + i, y + bow)], col)
                for hy in (5, h - 8):
                    p.line([(x + i, y - h + hy + bow), (x + i, y - h + hy + 2 + bow)], mul("#868a96", tone))
            p.ell(x - w / 2, y - h - 3, x + w / 2, y - h + 3, "#5a3a22")
            p.ell(x - w / 2 + 2, y - h - 2, x + w / 2 - 2, y - h + 2, "#2e1e14")
            for g, dx, dy in top or ():
                g(p, x + dx, y - h + dy)
            p.arc(x - w / 2, y - h - 3, x + w / 2, y - h + 3, 0, 180, "#c08a54")

        def sack(x, y, w, h, fillc, dots):
            self.foot(x - w * 0.6, x + w * 0.6, y, 0.5, 4)
            p.ell(x - w / 2, y - h, x + w / 2, y + 2, "#b8996a")
            p.rect(x - w / 2 + 1, y - h + 3, x + w / 2 - 1, y - 3, "#b8996a")
            p.ell(x - w / 2 + 2, y - h + 2, x, y - 2, "#d4b888")
            p.ell(x - w / 2 + 1, y - h - 3, x + w / 2 - 1, y - h + 5, "#8c7048")
            p.ell(x - w / 2 + 3, y - h - 4, x + w / 2 - 3, y - h + 3, fillc)
            for k in range(9):
                p.dot(x - w / 2 + 5 + (k * 5) % (w - 9), y - h - 2 + k % 4, dots)
            p.arc(x - w / 2 + 1, y - h - 3, x + w / 2 - 1, y - h + 5, 10, 170, "#e8d0a0")

        def box(x, y, w, h):
            self.foot(x - 2, x + w + 3, y + 1, 0.5, 4)
            p.rect(x, y - h, x + w, y, "#a4703e")
            for k in range(3):
                yy = y - h + k * h / 3
                p.line([(x, yy), (x + w, yy)], "#d8a264" if k == 0 else "#6a4424")
            p.line([(x + 2, y - 2), (x + w - 2, y - h + 2)], "#7c522e", w=3)
            for bx in (x, x + w - 3):
                p.rect(bx, y - h, bx + 3, y, "#8a5c34")
                p.line([(bx, y - h), (bx, y)], "#c89058")
            p.line([(x, y), (x + w, y)], "#3e2816")

        red = G.ball("#d83a34", "#5c9a3c", 4)
        heap = [(red, -5, -1), (red, 5, -1), (red, 0, -5), (red, -3, 2), (red, 4, 2)]

        def arms(p, x, y, k=1):
            for dx, ln, col in ((-6, 22, "#8a5c34"), (-2, 28, "#a8703c"), (3, 25, "#7a5030"), (6, 20, "#b8804c")):
                p.line([(x, y + 2), (x + dx * 1.5, y - ln)], col, w=2)
            p.line([(x - 9, y - 20), (x - 12, y - 24)], "#d8dce8", w=2)
            p.poly([(x - 5, y - 27), (x - 1, y - 27), (x - 3, y - 33)], "#c8d0e0")
            p.rect(x + 2, y - 26, x + 8, y - 23, "#8c94a6")

        if W > 200:
            barrel(36, 244, top=heap)
            sack(64, 247, 24, 20, "#e8c868", "#b8923c")
            sack(89, 251, 22, 17, "#c8584a", "#8a2e28")
            box(118, 245, 32, 17)
            for i, (dx, dy) in enumerate(((9, 0), (22, 0), (15, -5))):
                (G.fish("#7c8ca4", "#f09080"), G.fish("#5c8a4c", "#e8d8a0"))[i % 2](p, 118 + dx, 229 + dy)
            for i, x in enumerate((168, 180, 174)):
                G.pumpkin(p, x, 250 - (i == 2) * 8)
            box(326, 247, 32, 17)
            for dx, dy in ((8, 0), (17, 0), (25, 0), (12, -5), (21, -5), (16, -9)):
                G.coal(p, 326 + dx, 231 + dy)
            sack(376, 251, 22, 17, "#f0ead8", "#b8b09c")
            barrel(404, 246, top=[(arms, 0, 0)])
            self.foot(420, 462, 251, 0.5, 5)
            for x, y in ((428, 251), (440, 251), (452, 251), (434, 241), (446, 241), (440, 231)):
                G.log("#6a4426", 6)(p, x, y)
        else:
            barrel(22, 262, 20, 27, heap)
            sack(46, 266, 22, 17, "#e8c868", "#b8923c")
            box(108, 262, 30, 17)
            for dx, dy in ((8, 0), (16, 0), (24, 0), (12, -5), (20, -5)):
                G.coal(p, 108 + dx, 246 + dy)
            for i, x in enumerate((70, 82)):
                G.pumpkin(p, x, 264 + i)

    # ------------------------------------------------------------------ what moves
    def dyn(self, p, t):
        L, K, W = self.L, self.K, self.W
        hz = L["horizon"]
        far = self.far
        # sky
        ys = (0, hz * 0.55, hz + 2)
        a = np.array([c(k) for k in K["sky"]], np.float64)
        rgb = np.stack([np.interp(self.YY, ys, a[:, k]) for k in range(3)], -1)
        ox, oy = K["orb"][0] * W, K["orb"][1]
        d = np.sqrt((self.XX - ox) ** 2 + (self.YY - oy) ** 2)
        if self.look == "night":
            for x, y, ph, br in self.stars:
                v = (0.3 + 0.7 * br) * (0.75 + 0.25 * sin(t * 2 + ph))
                rgb[y, x] = np.maximum(rgb[y, x], arr("#e4e8ff") * v)
            rgb += (decay(d / 22) * 70)[..., None] * np.array((0.7, 0.8, 1))
            moon = (d < 8) & (np.sqrt((self.XX - ox - 4) ** 2 + (self.YY - oy + 3) ** 2) > 7)
            rgb = np.where(moon[..., None], arr("#f4f0dc"), rgb)
        else:
            col = {"day": (1, 0.95, 0.7), "dusk": (1, 0.55, 0.25), "dawn": (1, 0.8, 0.55)}[self.look]
            rgb += (decay(d / 30) * 70)[..., None] * np.array(col)
            rgb = np.where((d < 9)[..., None], arr({"day": "#fff6c8", "dusk": "#ffd890", "dawn": "#fff0cc"}[self.look]), rgb)
        # clouds: heaped, lit from the sun's side, drifting with no reset
        n = self.flow(81, t, 16, 0, 52, 17, 4)
        n2 = self.flow(81, t, 16, 0, 52, 17, 2)
        lane = np.clip(1.1 - np.abs(self.YY - hz * 0.42) / (hz * 0.55), 0, 1)
        m = np.clip((n * lane - 0.44) * 9, 0, 1)
        up = np.clip(0.5 + (n - np.roll(n, -4, 0)) * 7 + (n2 - 0.5), 0, 1)
        lit, dark = arr(K["cloud"][0]), arr(K["cloud"][1])
        cl = dark + (lit - dark) * (np.floor(up * 4 + 0.5) / 4)[..., None]
        rgb = rgb * (1 - m[..., None] * 0.92) + cl * m[..., None] * 0.92
        p.fill(far, rgb, 0.92, 0)
        if self.look != "night":            # birds, wheeling
            for k in range(3):
                an = TAU * (t + k * 0.09)
                bx, by = W * 0.40 + 34 * math.cos(an) + k * 7, hz * 0.42 + 9 * math.sin(an) + k * 3
                f = 2 if sin(t * 6 + k * 0.3) > 0 else -1
                p.line([(bx - 3, by - f), (bx, by), (bx + 3, by - f)], mix("#2a2c40", K["sky"][1], 0.25), 0.9, 0)
        # the mill's sails: a quarter turn a loop
        hx, hy = self.hub
        for k in range(4):
            an = TAU * (t / 4 + k / 4) + 0.3
            ux, uy = math.cos(an), math.sin(an)
            col = mix("#f8ecd4", K["haze"][0], 0.2)
            p.poly([(hx + ux * 3, hy + uy * 3), (hx + ux * 17, hy + uy * 17), (hx + ux * 17 - uy * 4, hy + uy * 17 + ux * 4), (hx + ux * 4 - uy * 4, hy + uy * 4 + ux * 4)], col, 0, 0.12)
            p.line([(hx, hy), (hx + ux * 18, hy + uy * 18)], "#5a4436", 0, 0.12)
        if L["horse"]:
            im = Image.new("RGBA", (110, 48))
            hd = ImageDraw.Draw(im)
            dip = 7 if 0.35 < t < 0.8 else 4 if 0.3 < t < 0.85 else 0
            barn_poses.horse(hd, dip, (0, 1, 2, 1, 0, -1, -2, -1)[int(t * 16) % 8], 0)
            hd.line([(64, 17), (68, 24), (66, 34)], fill=c("#4a2c1c"), width=2)       # harness
            hd.line([(66, 26), (97, 27)], fill=c("#4a2c1c"), width=1)
            hd.polygon([(76, 16), (88, 16), (89, 25), (76, 25)], fill=c("#a83a34"))
            hd.line([(76, 24), (89, 24)], fill=c("#e8c860"))
            x, y = L["horse"]
            p.sprite(im.crop((40, 0, 104, 48)), x - 22, y - 6, 0, 0.8)
        for st in L["stalls"]:
            self.hung(p, st, t)
            self.awning(p, st, t)
            if st["scale"]:
                self.scales(p, *st["scale"], t)
        self.rope(p, t)
        for x, y, side, ph in L["hens"] if self.look != "night" else ():     # they roost after dark
            u = (t + ph) % 1
            peck = u < 0.5 and (u * 8) % 1 < 0.5
            p.sprite(farm("chicken_%s_%s" % (side, "peck" if peck else "stand")), x, y)

    def hung(self, p, st, t):
        """Herbs, hides and arms swing from the awning's rail; a lantern hangs in the middle."""
        y = st["hem"] - 1
        p.rect(st["x"][0] + 6, y + 1, st["x"][1] - 6, y + 2, "#7e5432")
        for g, x, ph in st["hang"]:
            g(p, x, y + 2, 1.2 * sin(t + ph))

    def awning(self, p, st, t):
        """Striped canvas, its scalloped hem lifting in the breeze."""
        x0, x1 = st["x"]
        top, hem = st["top"], st["hem"]
        a, b = st["cols"]
        n = 11 if x1 - x0 > 140 else 9
        for x in range(x0 - 8, x1 + 9):
            u = (x - x0 + 8) / (x1 - x0 + 16)
            xt = x0 + 6 + u * (x1 - x0 - 12)
            k = u * n
            i, f = int(k), k % 1
            rip = 1.5 * math.sin(TAU * (t * 2 - u * 2.2)) + 0.6 * math.sin(TAU * (t * 3 + u * 5))
            sc = 5 * math.sqrt(max(0, 1 - (2 * f - 1) ** 2))
            col = c(a if i % 2 == 0 else b)
            shade = 1.0 + 0.10 * math.sin(TAU * (t * 2 - u * 2.2) + 1) - 0.12 * abs(2 * f - 1)
            for q0, q1, kk in ((0, 0.12, 1.22), (0.12, 0.55, 1.06), (0.55, 1, 0.94)):
                p.line([(xt + (x - xt) * q0, top + (hem - 8 - top) * q0), (xt + (x - xt) * q1, top + (hem - 8 - top) * q1 + (rip * 0.4 if q1 == 1 else 0))], mul(col, shade * kk))
            p.line([(x, hem - 8 + rip * 0.4), (x, hem - 6 + sc + rip)], mul(col, shade * 0.82))     # the hem
            p.dot(x, hem - 8 + rip * 0.4, mul(col, 0.62))
            p.dot(x, hem - 6 + sc + rip, "#e8c860")
        p.rect(x0 + 3, top - 3, x1 - 3, top, "#8a5c34")
        p.line([(x0 + 3, top - 3), (x1 - 3, top - 3)], "#c89058")
        for x in (x0 + 3, x1 - 3):          # finials
            p.ell(x - 3, top - 7, x + 3, top - 1, "#d8b050")
            p.dot(x - 1, top - 5, "#fff0b0")

    def scales(self, p, x, y, t):
        s = 0.16 * sin(t)
        p.rect(x - 7, y - 2, x + 7, y, "#a88440")
        p.line([(x - 7, y - 2), (x + 7, y - 2)], "#f0d890")
        p.line([(x, y - 27), (x, y - 2)], "#c8a050", w=2)
        for k in (-1, 1):
            ex, ey = x + k * 11 * math.cos(s), y - 26 + k * 11 * math.sin(s)
            p.line([(x, y - 26), (ex, ey)], "#f0d890", w=2)
            for j in (-4, 4):
                p.line([(ex, ey), (ex + j, ey + 11)], "#a88440")
            p.rect(ex - 5, ey + 11, ex + 5, ey + 12, "#e8c870")
            if k == 1:
                p.poly([(ex - 3, ey + 10), (ex + 3, ey + 10), (ex + 2, ey + 7), (ex - 2, ey + 7)], "#f0c040")
                p.dot(ex, ey + 7, "#fff4c0")
            else:
                p.rect(ex - 2, ey + 6, ex + 2, ey + 10, "#8a8e9a")
        p.ell(x - 2, y - 30, x + 2, y - 26, "#f0d890")

    def rope_y(self, x):
        (x0, y0), (x1, y1) = self.L["rope"]
        u = (x - x0) / (x1 - x0)
        return y0 + (y1 - y0) * u + self.L["sag"] * 4 * u * (1 - u)

    def rope(self, p, t):
        """Bunting and lanterns strung between the stalls."""
        (x0, _), (x1, _) = self.L["rope"]
        sway = lambda x: 1.0 * sin(t + x / 90)  # noqa: E731
        p.line([(x, self.rope_y(x) + sway(x)) for x in range(int(x0), int(x1) + 1, 3)], "#5a4030")
        cols = ("#c23c34", "#f0e2c4", "#2f7f86", "#e8b840")
        for i, x in enumerate(range(int(x0) + 6, int(x1) - 5, 12)):
            y = self.rope_y(x) + sway(x)
            f = 2.0 * sin(t * 2 + x / 60)
            p.poly([(x - 4, y), (x + 4, y), (x + f, y + 9)], cols[i % 4])
            p.line([(x + 4, y), (x + f, y + 9)], mul(cols[i % 4], 0.7))
        self.hot = []
        on = self.K["lamp"]
        spots = [(x, self.rope_y(x) + sway(x), 9, ph) for x, ph in self.L["lamps"]]
        for st in self.L["stalls"]:
            for k in ((0.26, 0.74) if st["x"][1] - st["x"][0] > 140 else (0.5,)):
                spots.append((st["x"][0] + k * (st["x"][1] - st["x"][0]), st["hem"] - 4, 11, k))
        for x, y, ln, ph in spots:
            s = 0.14 * sin(t + ph)
            ox, oy = x + ln * math.sin(s), y + ln * math.cos(s)
            p.line([(x, y), (ox, oy)], "#3a3038")
            p.poly([(ox - 4, oy + 2), (ox, oy - 2), (ox + 4, oy + 2)], "#4a4048")
            g = min(1, 0.35 + on)
            p.rect(ox - 3, oy + 2, ox + 3, oy + 10, mix("#c0a070", "#ffd27a", g), min(1, 0.2 + on))
            p.rect(ox - 1, oy + 5, ox + 1, oy + 9, "#fff2c0", min(1, 0.3 + on))
            p.line([(ox - 4, oy + 2), (ox - 4, oy + 10)], "#3a3038")
            p.line([(ox + 4, oy + 2), (ox + 4, oy + 10)], "#3a3038")
            p.rect(ox - 4, oy + 10, ox + 4, oy + 11, "#4a4048")
            self.hot.append((ox, oy + 6, ph))

    # ------------------------------------------------------------------ light
    def ambient(self, t):
        return np.array(self.K["amb"])

    def shade(self, t):
        return self.shadow * (1 - 0.10 * np.clip((self.YY - self.L["ground"] - 20) / 40, 0, 1))

    def lights(self, t):
        k = self.K["lamp"]
        out = []
        for x, y, ph in self.hot:
            f = 0.92 + 0.06 * sin(t * 3 + ph) + 0.04 * sin(t * 7 + ph)
            out.append((x, y, 74, 84, LAMP, 1.35 * k * f, 0.13 * k))
        for a in self.L["stalls"]:
            out.append(((a["x"][0] + a["x"][1]) / 2, a["counter"] - 6, 104, 62, LAMP, 0.75 * k, 0))
        return out

    def air(self, rgb, light, t):
        K = self.K
        # the sun itself, on everything out of the shade; a low sun rakes across from its side
        s = np.array(K["sun"])
        ox, oy = K["orb"][0] * self.W, K["orb"][1]
        reach = np.ones((self.H, self.W)) if self.look in ("day", "night") else np.clip(1.25 - np.abs(self.XX - ox) / (self.W * 0.75), 0.25, 1.2)
        land = ~self.far
        open_ = np.where(land, np.clip((self.shadow - 0.5) * 2, 0, 1) * reach, 0)
        cloud = 1 - 0.28 * np.clip((self.flow(91, t, 40, 6, 90, 40, 2) - 0.45) * 4, 0, 1)      # cloud shadows cross the green
        rgb = rgb * (1 + (open_ * cloud)[..., None] * s * 1.25)
        if self.look in ("dusk", "dawn"):       # long light spilling down the road
            d = np.clip(1 - np.abs(self.XX - ox - (self.YY - oy) * -0.35) / (24 + (self.YY - oy).clip(0) * 0.7), 0, 1) * np.clip((self.YY - oy) / 30, 0, 1) * np.clip(1 - (self.YY - oy) / 190, 0, 1)
            rgb = rgb + (d * 46)[..., None] * np.array((1, 0.62, 0.34) if self.look == "dusk" else (1, 0.8, 0.6))
        if self.look in ("dawn", "night"):      # ground mist over the meadow
            n = self.flow(71, t, 50, 2, 70, 12)
            band = np.clip(1 - np.abs(self.YY - self.L["horizon"] - 26) / 22, 0, 1)
            m = (np.clip((n - 0.36) * 2, 0, 1) * band * 0.45 * np.where(self.shadow < 0.8, 0, 1))[..., None]
            rgb = rgb * (1 - m) + np.array((236, 214, 214.0) if self.look == "dawn" else (92, 110, 168.0)) * m
        return rgb

    def post(self, d, t):
        W, H, gr = self.W, self.H, self.L["ground"]
        if self.look == "night":
            for u, v, ph in self.flies:
                x = u * W + 9 * sin(t + ph) + 4 * sin(t * 2 + v)
                y = self.L["horizon"] + 24 + v * (H - self.L["horizon"] - 40) + 5 * sin(t + ph + 0.25)
                a = max(0, sin(t * 2 + ph * 3))
                if a > 0.1:
                    d.point([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], fill=(190, 230, 90, int(120 * a)))
                    d.point((x, y), fill=(244, 255, 170, int(255 * a)))
            for k in range(2):              # moths round a lantern
                x, y, _ = self.hot[k % len(self.hot)]
                an = TAU * (t * 2 + k * 0.4)
                mx, my = x + 9 * math.cos(an), y + 5 * math.sin(an * 1.0 + 0.6)
                d.line([mx - 1, my - (sin(t * 12) > 0), mx + 1, my - (sin(t * 12) > 0)], fill=(240, 224, 190, 220))
        else:
            for u, v, ph in self.motes:     # pollen in the sun
                x = (u * W + 12 * sin(t + ph)) % W
                y = gr - 60 + v * 100 + 6 * sin(t + ph + 0.3)
                a = max(0, sin(t * 2 + ph * 3))
                d.point((x, y), fill=(255, 246, 200, int(170 * a)))
            for k, (bx, by, col) in enumerate(((0.44, 0.78, (240, 150, 60)), (0.60, 0.82, (240, 240, 255)))):    # butterflies
                an = TAU * (t + k * 0.5)
                x, y = bx * W + 16 * math.cos(an), by * H + 7 * math.sin(an * 2)
                w = 2 if sin(t * 12 + k * 0.4) > 0 else 1
                d.line([x - w, y - 1, x - w, y], fill=col + (255,))
                d.line([x + w, y - 1, x + w, y], fill=col + (255,))
                d.line([x, y - 1, x, y + 1], fill=(50, 36, 40, 255))


def frames(look, tall=False):
    s = Post(TALL if tall else WIDE, look)
    return [s.frame(i / N) for i in range(N)]


def specs(draw):
    """As living_hall.specs, per look."""
    for look in LOOK_NAMES:
        for tall in (False, True):
            f = draw(frames, look, tall)
            yield ("trading_living_%s%s" % (look, "_portrait" if tall else ""), spec("living_trading_" + look, f),
                   "trading_%s%s_blur" % (look, "_tall" if tall else ""), f[0].filter(ImageFilter.GaussianBlur(BLUR)), f)
