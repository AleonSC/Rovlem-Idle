"""The 11 combat areas and the dungeons (Core ContentDb.Monsters.cs) in living light, each with one clear light: drawn in scene units
(576x72, the ground at y 60) by living_combat.py's kit, which plays them as the fight's backdrop and, twice as large,
as the scene behind the Combat page. mockups/combat-areas-living. Add an area: a Scene class and its line in AREAS.
Only + - * / sqrt floor on numpy arrays (dsin, dexp and friends), so the art check matches on any CPU."""

import math

import numpy as np

from .living_combat import (G, H, TAU, V, W, Scene, arr, boulder, c, datan2, dexp, dhyp, dlog, dsin, flow, noise,
                            peaks, pine, ridge, sin, smooth, terrain, tufts)

FIRE, LAMP = (1.0, 0.58, 0.26), (1.0, 0.75, 0.45)


def flick(t, ph=0.0):
    return 1 + 0.13 * sin(t * 3 + ph) + 0.08 * sin(t * 7 + ph * 3) + 0.05 * sin(t * 11 + ph * 5)


def flame(p, x, y, t, ph=0.0, s=1.0, cols=("#ff7a24", "#ffc04a", "#fff2b0")):
    """A dancing flame standing on (x, y)."""
    for k, (col, w, h) in enumerate(zip(cols, (3.0, 2.0, 1.0), (8, 5.5, 3))):
        hh = h * s * (1 + 0.18 * sin(t * 4 + ph + k * 0.2) + 0.1 * sin(t * 9 + ph))
        tip = 1.6 * s * sin(t * 5 + ph + k * 0.1)
        p.poly([(x - w * s, y), (x - w * s * 0.8, y - hh * 0.4), (x + tip, y - hh), (x + w * s * 0.8, y - hh * 0.4), (x + w * s, y)], col, 1)


def sparks(d, x, y, t, n, spread, rise, cols, seed=0, speed=1):
    """Embers rising from (x, y), each on its own beat."""
    for k in range(n):
        q = (t * speed + (k * 0.618 + seed) % 1) % 1
        sx = x + (((k * 7.31 + seed) % 1) - 0.5) * spread + 3 * sin(q * 2 + k * 0.3)
        sy = y - q * rise * (0.6 + 0.4 * ((k * 3.7) % 1))
        if q < 0.9 and V.top <= sy < H:
            d.point((int(sx) % W, int(sy)), fill=c(cols[min(len(cols) - 1, int(q * len(cols)))]))


def clouds(rgb, t, seed, dark, light, cover=0.5, v=26, soft=0.22, y0=0, y1=46, cells=9, cy=13, amount=0.9):
    n = flow(seed, t, v, 0, cells, cy, 4)
    k = smooth(cover, cover + soft, n) * (1 - smooth(y1 - 16, y1, V.Y)) * (smooth(y0 - 1, y0 + 4, V.Y + 1) if y0 else 1.0) * amount
    up = flow(seed, t, v, 0, cells, cy, 2)
    lit = np.clip((up - np.roll(up, -3, 0)) * 5 + 0.45, 0, 1)[..., None]
    return rgb * (1 - k[..., None]) + (arr(dark) + (arr(light) - arr(dark)) * lit) * k[..., None]


def mist(rgb, L, t, seed, col, y, spread, amount, v=40, cells=8):
    """A bank of mist round height y, lit by whatever lights the scene."""
    n = flow(seed, t, v, 0, cells, 7, 3)
    k = (dexp(-((V.Y - y) / spread) ** 2) * smooth(0.28, 0.75, n) * amount)[..., None]
    return rgb * (1 - k) + arr(col) * np.clip(L, 0, 1.7) * k


def disc(rgb, x, y, r, col, halo, hk=0.6, hr=5.0):
    q = np.sqrt((V.X - x) ** 2 + (V.Y - y) ** 2)
    h = np.clip(1 - q / (r * hr), 0, 1)[..., None] ** 2 * hk
    rgb = rgb + arr(halo) * h
    return np.where((q < r)[..., None], arr(col), rgb)


# ------------------------------------------------------------------------------------------------ 1
class TrainingYard(Scene):
    """The keep's courtyard at dusk: torches on the wall, a brazier, banners in the wind, a lit hall window."""
    amb = (0.56, 0.52, 0.68)
    TORCH = (72, 200, 376, 504)

    def build(self, p):
        r = self.rng
        self.add_stars(30, 14)
        for x, w, h in ((250, 76, 52), (24, 34, 44), (520, 34, 46)):       # towers behind the wall
            p.rect(x, G - h, x + w, G, "#3a3650", 0, 0.35)
            for k in range(x - 2, x + w, 8):
                p.rect(k, G - h - 4, k + 4, G - h, "#3a3650", 0, 0.35)
            p.rect(x - 2, G - h, x + w + 2, G - h + 1, "#565070", 0, 0.35)
            for y in range(G - h + 6, G - 34, 7):
                p.rect(x + w // 2 - 1, y, x + w // 2 + 1, y + 3, "#ffc060", 1, 0.35)
        p.rect(0, 24, W, G, "#38332f")
        for row in range(7):                                             # the wall, stone by stone
            y = 25 + row * 5
            x = -(row % 2) * 7
            while x < W:
                w = 14 if W % 14 == 0 else 12
                v = r.choice(["#6d655c", "#655d55", "#756c62", "#5e5750"])
                p.rect(x, y, x + w - 2, y + 3, v)
                p.line([(x, y), (x + w - 2, y)], "#857b6f")
                x += w
        for x in range(0, W, 12):                                        # battlements
            p.rect(x, 17, x + 7, 24, "#6d655c")
            p.line([(x, 17), (x + 7, 17)], "#968b7e")
            p.line([(x + 7, 18), (x + 7, 24)], "#4a4440")
        p.poly([(268, G), (268, 38), (276, 30), (300, 30), (308, 38), (308, G)], "#4a433e")  # gate
        p.poly([(271, G), (271, 39), (278, 33), (298, 33), (305, 39), (305, G)], "#4e321e")
        for x in range(275, 305, 5):
            p.line([(x, 34), (x, G)], "#36200f")
        for y in (41, 52):
            p.rect(271, y, 305, y + 1, "#2c2c34")
        for x, n in ((452, 4), (40, 3)):                                 # weapon racks
            p.rect(x, 47, x + n * 6 + 2, 48, "#6a4626")
            p.rect(x, 56, x + n * 6 + 2, 57, "#6a4626")
            for k in range(n):
                p.line([(x + 4 + k * 6, 37), (x + 4 + k * 6, 58)], "#8a6238")
                p.poly([(x + 3 + k * 6, 39), (x + 4 + k * 6, 34), (x + 5 + k * 6, 39)], "#c8ccd4")
        for x in (232, 352):                                             # archery butts
            p.ell(x - 9, 41, x + 9, 59, "#c8a860")
            for q, col in ((7, "#e8e0cc"), (5, "#a83a30"), (2, "#f0d060")):
                p.ell(x - q, 50 - q, x + q, 50 + q, col)
            p.line([(x + 1, 49), (x + 7, 45)], "#e8e0cc")
        for x, y in ((430, G), (438, G), (434, G - 7), (140, G)):         # barrels
            p.rect(x - 4, y - 8, x + 4, y, "#7a5230")
            p.line([(x - 4, y - 6), (x + 4, y - 6)], "#4a4a54")
            p.line([(x - 4, y - 2), (x + 4, y - 2)], "#4a4a54")
            p.line([(x - 2, y - 8), (x - 2, y)], "#96683e")
        terrain(p, np.full(W, float(G)), "#4e3c2c", "#a07c56", 1, 11, tex=(60, 3), slope=0, rim="#b08a60")
        for _ in range(46):
            x, y = r.randint(0, W), r.randint(G + 2, H - 1)
            p.line([(x, y), (x + r.randint(1, 4), y)], r.choice(["#5a4430", "#b8946a", "#d0b070"]))
        for x in self.TORCH:
            p.rect(x - 1, 37, x + 1, 44, "#4a2e1a")
            p.rect(x - 3, 35, x + 3, 37, "#2a2a32")
        p.poly([(281, 58), (277, 50), (299, 50), (295, 58)], "#2a2a32")   # brazier
        p.line([(281, 58), (278, 63)], "#2a2a32")
        p.line([(295, 58), (298, 63)], "#2a2a32")

    def sky(self, t):
        rgb = self.star_field(self.grad("#1c2148", "#3e3c72", "#8a5a86", "#e08a6a", bottom=30), t, 0.7)
        return clouds(rgb, t, 21, "#4a3a66", "#f09a78", 0.52, 18, y1=34)

    def dyn(self, p, t):
        for k, x in enumerate((128, 256, 320, 448)):                     # banners rippling
            for y in range(20):
                o = 1.3 * sin(t * 2 - y * 0.07 + k * 0.3) * y / 20
                cut = 0 if y < 16 else (y - 15) * 2
                col = c("#a03028")
                sh = 0.86 + 0.24 * sin(t * 2 - y * 0.07 + k * 0.3 + 0.25)
                w = 6
                for side in (-1, 1):
                    if cut <= w:
                        p.line([(x + o + side * w, 27 + y), (x + o + side * (cut if y >= 16 else 0), 27 + y)], [min(255, v * sh) for v in col])
                if 5 <= y <= 12:
                    q = 3 - abs(y - 8.5) * 0.7
                    p.line([(x + o - q, 27 + y), (x + o + q, 27 + y)], [min(255, v * sh) for v in c("#e8bc5a")])
            p.rect(x - 8, 26, x + 8, 27, "#c89a48")
        for k, x in enumerate(self.TORCH):
            flame(p, x, 35, t, k * 0.27, 0.9)
        flame(p, 285, 50, t, 0.1, 1.2)
        flame(p, 291, 50, t, 0.6, 1.4)

    def lights(self, t):
        out = [(x, 36, 78, 46, FIRE, 1.35 * flick(t, k * 0.27), 0.10) for k, x in enumerate(self.TORCH)]
        return out + [(288, 48, 110, 50, FIRE, 1.3 * flick(t, 0.5), 0.14)]

    def post(self, d, t):
        sparks(d, 288, 46, t, 12, 14, 42, ["#fff0a0", "#ffb040", "#e05a20", "#8a3018"], 0.2)
        for k, x in enumerate(self.TORCH):
            sparks(d, x, 30, t, 3, 5, 22, ["#ffc050", "#e05a20"], k * 0.17)


# ------------------------------------------------------------------------------------------------ 2
class TownOutskirts(Scene):
    """Farmland at sunset: a low sun behind a turning windmill, its rays over the barn, wheat rolling, a hen pecking."""
    amb = (0.78, 0.60, 0.62)
    SUN = (300, 34)

    def build(self, p):
        r = self.rng
        terrain(p, ridge(31, 38, (5, 5), (17, 2)), "#5a4a5c", "#8a6a64", 0.25, 31, 1, haze=("#c88068", 0.5))
        terrain(p, ridge(35, 44, (4, 4), (13, 2)), "#3e4a34", "#8a8a48", 0.5, 36, 1, rim="#d8b060")
        for x in (12, 24, 38, 196, 210, 492, 508, 560):                   # round trees on the hill
            y = 45
            p.ell(x - 7, y - 13, x + 7, y, "#33442c", 0, 0.5)
            p.ell(x - 4, y - 13, x + 6, y - 4, "#64703a", 0, 0.5)
            p.rect(x - 1, y - 2, x, y + 3, "#33241c", 0, 0.5)
        for y, a, b in ((47, "#6e7a3a", "#5a6632"), (50, "#7e8440", "#66703a"), (53, "#8a8c46", "#707640")):   # field rows
            for x in range(0, W, 6):
                p.line([(x, y + (x // 6) % 2), (x + 4, y + (x // 6) % 2)], a if x % 12 else b)
        p.poly([(110, G), (110, 38), (156, 38), (156, G)], "#97382a")      # barn
        p.poly([(133, 38), (133, G), (156, G), (156, 38)], "#b8482f")
        for x in range(113, 156, 4):
            p.line([(x, 38), (x, G)], "#7a2a22")
        p.poly([(105, 39), (116, 27), (133, 20), (150, 27), (161, 39)], "#5a2c2c")
        p.poly([(133, 20), (150, 27), (161, 39), (133, 39)], "#8a4438")
        p.line([(133, 20), (150, 27), (161, 39)], "#f0a860")
        p.rect(123, 45, 143, G, "#3a1c16")
        p.line([(123, 45), (143, G)], "#d8c0a0")
        p.line([(143, 45), (123, G)], "#d8c0a0")
        p.line([(123, 45), (143, 45)], "#d8c0a0")
        p.rect(130, 29, 136, 35, "#ffd070", 1)
        p.line([(133, 29), (133, 35)], "#6a3a20")
        p.rect(430, 43, 468, G, "#c0a888")                                 # cottage
        p.poly([(425, 44), (434, 31), (464, 31), (473, 44)], "#7a4a34")
        p.line([(434, 31), (464, 31)], "#c88850")
        p.line([(425, 44), (434, 31)], "#e0a060")
        p.rect(456, 24, 461, 33, "#806a5e")
        for x in (435, 456):
            p.rect(x, 48, x + 6, 53, "#ffd070", 1)
            p.line([(x + 3, 48), (x + 3, 53)], "#5a3a24")
        p.rect(445, 49, 451, G, "#5a3620")
        self.mill = (330, 27)
        p.poly([(322, G), (325, 28), (335, 28), (338, G)], "#b49a80")
        p.poly([(322, G), (325, 28), (329, 28), (327, G)], "#ecc890")
        p.poly([(323, 29), (330, 20), (337, 29)], "#6a3a30")
        p.rect(328, 40, 331, 44, "#ffd070", 1)
        p.rect(328, 53, 333, G, "#4a2c1c")
        terrain(p, ridge(39, G - 0.5, (30, 1)), "#38502a", "#7e9640", 1, 41, tex=(70, 4), slope=0, rim="#c8c060")
        tufts(p, r, 120, G + 1, H, ["#93a84a", "#4e6a30", "#c0b858"], (1, 3))
        for _ in range(40):
            p.dot(r.randint(0, W), r.randint(G + 2, H - 1), r.choice(["#f0e080", "#f8f0e0", "#e88a70"]))
        for x in range(0, W, 16):                                          # fence
            if not 270 < x < 306:
                p.rect(x, 49, x + 1, G + 1, "#6a4830")
                p.line([(x, 49), (x, G)], "#d09a60")
                for y in (52, 56):
                    p.line([(x, y), (x + 16, y)], "#8a6040")
        self.wheat = [(x, r.randint(6, 9), r.random()) for x in list(range(170, 268, 2)) + list(range(352, 422, 2))]

    def sky(self, t):
        rgb = self.grad("#3a3a78", "#7a508a", "#d86a70", "#f8a860", "#ffd888", bottom=48)
        x, y = self.SUN
        rgb = disc(rgb, x, y, 11, "#fff4c0", "#ffb060", 0.55, 11)
        ang = datan2(V.Y - y, V.X - x)                                   # slow rays
        ray = (0.5 + 0.5 * dsin(ang * 14 + TAU * t)) * (0.5 + 0.5 * dsin(ang * 9 - TAU * t))
        rgb = rgb + arr("#ffb870") * (ray * np.clip(1 - dhyp(V.X - x, (V.Y - y) * 1.6) / 230, 0, 1) * 0.30)[..., None]
        return clouds(rgb, t, 44, "#8a4a78", "#ffd09a", 0.53, 16, y1=36, cells=7, cy=7)

    def dyn(self, p, t):
        for x, h, ph in self.wheat:
            s = 1.8 * sin(t - x * 0.012) + 0.6 * sin(t * 2 + ph)
            p.line([(x, G), (x + s, G - h)], "#c89a40")
            p.line([(x + s, G - h), (x + s * 1.2, G - h - 3)], "#ffd870" if s > 0.6 else "#e8b450")
        mx, my = self.mill                                                 # sails: a quarter turn a loop
        for k in range(4):
            a = TAU * (k / 4 + t / 4)
            dx, dy = math.cos(a), math.sin(a)
            p.poly([(mx + dx * 5, my + dy * 5), (mx + dx * 21, my + dy * 21), (mx + dx * 21 - dy * 5, my + dy * 21 + dx * 5), (mx + dx * 6 - dy * 5, my + dy * 6 + dx * 5)], "#f4dcb0")
            for q in (10, 15, 20):
                p.line([(mx + dx * q, my + dy * q), (mx + dx * q - dy * 5, my + dy * q + dx * 5)], "#a07850")
            p.line([(mx, my), (mx + dx * 22, my + dy * 22)], "#5a3a2a")
        p.ell(mx - 1, my - 1, mx + 2, my + 2, "#4a2c20")
        for x0, ph in ((286, 0.0), (398, 0.4)):                             # hens pecking
            q = (t * 2 + ph) % 1
            peck = 3 if q < 0.12 or 0.2 < q < 0.32 else 0
            p.ell(x0 - 4, G - 4, x0 + 3, G + 1, "#f0e4d0")
            p.poly([(x0 - 3, G - 2), (x0 - 7, G - 6), (x0 - 2, G - 4)], "#c89a70")
            p.rect(x0 + 2, G - 7 + peck, x0 + 4, G - 4 + peck, "#fff4e0")
            p.dot(x0 + 3, G - 8 + peck, "#e04030")
            p.dot(x0 + 5, G - 5 + peck, "#f0b040")
            p.line([(x0 - 1, G + 1), (x0 - 1, G + 2)], "#e0a040")
            p.line([(x0 + 1, G + 1), (x0 + 1, G + 2)], "#e0a040")

    def lights(self, t):
        return [(300, 40, 300, 60, (1.0, 0.62, 0.32), 0.85, 0.05), (133, 34, 30, 26, LAMP, 0.6 * flick(t), 0.05),
                (448, 52, 44, 22, LAMP, 0.7 * flick(t, 0.4), 0.05)]

    def air(self, rgb, L, t):
        for k in range(9):                                                 # chimney smoke
            q = (t + k / 9) % 1
            x, y, s = 458 + 16 * q + 2 * sin(q + k * 0.3), 23 - 22 * q, 1.5 + 4 * q
            a = np.clip(1 - dhyp(V.X - x, V.Y - y) / s, 0, 1)[..., None] * (1 - q) * 0.8
            rgb = rgb * (1 - a) + arr("#e8b8a0") * a
        return mist(rgb, L, t, 48, "#ffc080", 46, 9, 0.28, 24)

    def post(self, d, t):
        for k in range(16):                                                # chaff in the sun
            y = 34 + (k * 13) % 26 + 2 * sin(t * 2 + k * 0.4)
            if sin(t + k * 0.37) > -0.1:
                d.point((int(k * 97 + 9 * sin(t + k * 0.21)) % W, int(y)), fill=(255, 226, 150))
        for k in range(3):                                                 # birds going home, crossing once a loop
            x = 180 + k * 9 + 30 * sin(t) ; y = 10 + (k % 2) * 3 + 2 * sin(t * 2)
            f = 1 if sin(t * 5 + k * 0.3) > 0 else -1
            d.line([x - 2, y - f, x, y, x + 2, y - f], fill=(70, 40, 70))


# ------------------------------------------------------------------------------------------------ 3
class ForestRoad(Scene):
    """The trade road under tall pines: green-gold shafts sliding through mist, a signpost lantern, a wrecked cart."""
    amb = (0.50, 0.64, 0.60)

    def build(self, p):
        r = self.rng
        terrain(p, ridge(51, 26, (30, 6), (90, 4)), "#4e7a70", "#74a088", 0.15, 51, haze=("#b0cc9c", 0.6))
        for x in range(0, W, 11):
            pine(p, x + r.randint(-3, 3), 54, r.randint(28, 42), "#3c6a60", "#5c8c74", 0, 0.3)
        p.rect(0, 53, W, G, "#2c4a3a", 0, 0.6)
        self.mid = [(x + r.randint(-6, 6), G - 1, r.randint(42, 60), r.random()) for x in range(14, W - 6, 34) if not 262 < x < 322]
        self.trunks = [(6, 9), (92, 7), (182, 10), (238, 7), (352, 8), (408, 10), (500, 8)]
        terrain(p, ridge(55, G - 1, (40, 1.5)), "#223c26", "#5a8238", 1, 56, tex=(80, 4), slope=0, rim="#9ab84a")
        for y, col in ((63, "#7a6446"), (64, "#8e7652"), (65, "#8e7652"), (66, "#846c4a"), (67, "#84704e"), (68, "#6a563a")):
            w = 0 if y in (63, 68) else 1
            for x in range(W):
                if w or r.random() < 0.6:
                    p.dot(x, y, col if r.random() < 0.8 else "#a58a60")
        for y in (64, 67):                                                 # cart ruts
            p.line([(0, y), (W, y)], "#5a462e")
        tufts(p, r, 150, G, G + 3, ["#6e9a3e", "#3a6030", "#a8c050"], (1, 4))
        tufts(p, r, 90, H - 1, H + 1, ["#3a6030", "#2a4a28", "#86a840"], (2, 4))

    def trunk(self, p, x, w):
        p.poly([(x - w / 2, V.top), (x + w / 2, V.top), (x + w / 2 + 1, G - 4), (x + w / 2 + 4, G + 1), (x - w / 2 - 4, G + 1), (x - w / 2 - 1, G - 4)], "#4a3428")
        p.rect(x - w / 2 + 1, V.top, x - w / 2 + 2, G - 2, "#9a7048")
        for k in range(-(-V.top // 5) * 5, G - 4, 5):
            p.line([(x + (k * 3) % 4 - 1, k), (x + (k * 3) % 4 - 1, k + 3)], "#2e2018")
        for k in range(4):                                                 # moss
            p.dot(x - w / 2 + (k * 3) % 3, 40 + k * 5, "#7a9a3a")

    def sky(self, t):
        return self.grad("#7aa88c", "#a8c890", "#e0e4a0", "#f4eeb0", bottom=54)

    def dyn(self, p, t):
        for x, b, h, ph in self.mid:
            pine(p, x, b, h, "#1f4436", "#4c7c46", 1.6 * sin(t + ph * 0.3 - x / W), 0.8)
        for x, w in self.trunks:
            self.trunk(p, x, w)
        p.poly([(420, G), (428, 48), (466, 50), (462, G)], "#7a5434")          # the ambushed cart
        for k in range(431, 464, 7):
            p.line([(k, 49), (k - 3, G)], "#54361f")
        p.line([(428, 48), (466, 50)], "#b88a54")
        p.ell(432, 50, 448, 66, "#2c1e16")
        p.ell(434, 52, 446, 64, "#5a8040")
        for a in range(6):
            p.line([(440, 58), (440 + 7 * math.cos(a * TAU / 6 + 0.3), 58 + 7 * math.sin(a * TAU / 6 + 0.3))], "#8a6238")
        p.line([(430, 53), (424, 43)], "#e0d8c8")                               # arrows left in it
        p.line([(452, 52), (458, 42)], "#e0d8c8")
        p.dot(424, 42, "#c04030"); p.dot(458, 41, "#c04030")
        p.rect(290, 28, 292, G + 2, "#6a4a2e")                                  # signpost and lantern
        p.line([(290, 28), (290, G)], "#b08450")
        p.poly([(293, 33), (314, 33), (318, 36), (314, 39), (293, 39)], "#9a7044")
        p.poly([(289, 42), (270, 42), (266, 45), (270, 48), (289, 48)], "#8a623a")
        p.line([(297, 36), (311, 36)], "#5a3a20"); p.line([(272, 45), (285, 45)], "#5a3a20")
        p.line([(291, 28), (280, 28)], "#3a2a1c")
        s = 1.6 * sin(t)
        self.lamp = (280 + s, 34)
        p.line([(280, 28), (280 + s, 31)], "#2a2420")
        p.rect(278 + s, 31, 282 + s, 37, "#2a2420")
        p.rect(279 + s, 32, 281 + s, 36, "#ffd880", 1)

    def lights(self, t):
        x, y = self.lamp
        return [(x, y + 6, 62, 44, LAMP, 1.0 * flick(t), 0.14)]

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 58, "#c8e0a0", 48, 13, 0.50, 34)
        for k in range(10):                                                 # shafts leaning left, breathing
            x0 = 30 + k * 57.6 + 5 * sin(t + k * 0.37)
            q = np.abs(((V.X + (V.Y * 0.75) - x0 + W / 2) % W) - W / 2) / (5 + (k * 5) % 9)
            b = (0.20 + 0.12 * sin(t + k * 0.29)) * np.clip(1 - V.Y / 74, 0, 1.2)
            rgb = rgb + arr("#fff0a0") * (np.clip(1 - q, 0, 1) * b)[..., None] * 0.95
        return rgb

    def post(self, d, t):
        for k in range(12):                                                 # needles and leaves falling
            q = (t + k * 0.618) % 1
            x, y = k * 48 + 12 + 10 * sin(q * 2 + k * 0.2) - 14 * q, V.top + q * (62 - V.top)
            d.line([x, y, x + (1 if sin(q * 6) > 0 else 0), y + 1], fill=c(["#d8b040", "#a8b848", "#e08a3a"][k % 3]))
        for k in range(18):                                                 # motes in the light
            if sin(t * 2 + k * 0.23) > 0.1:
                d.point((int(k * 33 + 6 * sin(t + k * 0.4)) % W, int(18 + (k * 17) % 38 + 3 * sin(t + k * 0.13))), fill=(250, 246, 180))


# ------------------------------------------------------------------------------------------------ 4
class OldBarrow(Scene):
    """Burial mounds under a green moon: grave light breathing in the doorways, runes waking along the stones, bats."""
    amb = (0.42, 0.52, 0.54)
    GRAVE = (0.35, 1.0, 0.62)
    MOON = (372, 15)
    DOORS = ((288, 24, 1.0), (72, 17, 0.8), (512, 18, 0.8))
    STONES = ((186, 26, 7), (206, 31, 8), (232, 22, 6), (346, 24, 7), (372, 32, 8), (398, 27, 7), (136, 18, 6), (446, 20, 6))

    def build(self, p):
        r = self.rng
        self.add_stars(45, 34)
        terrain(p, ridge(61, 42, (5, 5), (19, 2)), "#1e3238", "#34504e", 0.2, 61, 1, haze=("#4a7468", 0.5))
        for x in (30, 156, 262, 420, 552):                                    # bare trees
            self.tree(p, x, 50, 24 + (x * 7) % 9)
        for (x, h, _), w in zip(self.DOORS, (64, 48, 50)):                    # mounds
            q = np.arange(W)
            top = G + 1 - (h + 7) * np.sqrt(np.clip(1 - ((q - x) / w) ** 2, 0, 1))
            top = np.where(top > G, 999, top)
            terrain(p, top, "#1c3226", "#4a7446", 0.9, 63 + x, 1, tex=(90, 4), rim="#8ab878")
            dw = h * 0.36
            p.poly([(x - dw - 5, G), (x - dw - 4, G - h + 4), (x + dw + 4, G - h + 4), (x + dw + 5, G)], "#5e6a66")
            p.rect(x - dw - 7, G - h, x + dw + 7, G - h + 5, "#7c8a84")
            p.line([(x - dw - 7, G - h), (x + dw + 7, G - h)], "#b0c4b4")
            for k in (-1, 1):
                p.line([(x + k * (dw + 3), G - h + 6), (x + k * (dw + 3), G)], "#8a9a92")
            p.rect(x - dw, G - h + 6, x + dw, G, "#060c0c")
        for x, h, w in self.STONES:
            lean = ((x * 13) % 5 - 2) * 0.8
            p.poly([(x, G + 1), (x + lean, G - h + 2), (x + lean + 2, G - h), (x + lean + w - 1, G - h + 1), (x + w, G + 1)], "#4c5a5c")
            p.poly([(x + w - 3, G + 1), (x + lean + w - 3, G - h + 1), (x + lean + w - 1, G - h + 1), (x + w, G + 1)], "#93a89c")
            p.line([(x + 1, G - 4), (x + 3, G - 6)], "#5a8048")
        terrain(p, ridge(66, G, (36, 1)), "#182a1e", "#466a3c", 1, 67, tex=(80, 4), slope=0, rim="#6e9a62")
        tufts(p, r, 170, G + 1, H, ["#4e7842", "#2a4a30", "#86a86a"], (2, 4))
        for x in (118, 324, 336, 470):                                         # bones
            p.line([(x, 65), (x + 5, 66)], "#c8d0b8")
            p.dot(x, 64, "#e0e8d0"); p.dot(x + 5, 67, "#e0e8d0")
        p.ell(252, 62, 258, 67, "#d8dcc4"); p.dot(254, 64, "#1a2420"); p.dot(256, 64, "#1a2420")

    def tree(self, p, x, y, h):
        p.line([(x, y), (x + 1, y - h * 0.6), (x - 1, y - h)], "#16242a", 0, 0.4, 2)
        for a, b, q in ((0.45, -9, 0.72), (0.58, 9, 0.9), (0.72, -6, 0.98), (0.78, 6, 1.08)):
            p.line([(x, y - h * a), (x + b * 0.6, y - h * (a + q) / 2), (x + b, y - h * q)], "#16242a", 0, 0.4)

    def sky(self, t):
        rgb = self.star_field(self.grad("#0a1820", "#14303a", "#2a5450", "#4a7a62", bottom=52), t, 0.8)
        x, y = self.MOON
        rgb = disc(rgb, x, y, 9, "#e4f4c4", "#9ad89a", 0.55, 9)
        for a, b, r in ((-3, -2, 2.2), (3, 2, 1.7), (1, -5, 1.3)):
            rgb = np.where((dhyp(V.X - x - a, V.Y - y - b) < r)[..., None], arr("#bcd4a0"), rgb)
        return clouds(rgb, t, 64, "#1a3238", "#6a9a86", 0.55, 26, y1=40, cells=7, cy=7, amount=0.8)

    def breath(self, t, k):
        return 0.62 + 0.38 * sin(t + k * 0.33)

    def dyn(self, p, t):
        for k, (x, h, s) in enumerate(self.DOORS):                             # light at the end of the passage
            b = self.breath(t, k)
            dw = h * 0.36
            for q, col in ((0.9, (10, 46, 34)), (0.62, (30, 110, 74)), (0.36, (110, 220, 140)), (0.16, (225, 255, 205))):
                m = [v * (0.45 + 0.55 * b) for v in col]
                p.rect(x - dw * q, G - (h - 7) * (0.25 + q * 0.75), x + dw * q, G, m, 1 if q < 0.8 else 0.6)
        x = 288 + 3 * sin(t)                                                   # something standing in the big one
        p.ell(x - 2, G - 15, x + 2, G - 11, "#04100c")
        p.poly([(x - 3, G), (x - 4, G - 9), (x, G - 11), (x + 4, G - 9), (x + 3, G)], "#04100c")
        for k, (x, h, w) in enumerate(self.STONES):                            # runes waking one after another
            b = max(0.0, sin(t - k * 0.125)) ** 1.5
            col = [30 + 90 * b, 70 + 185 * b, 60 + 110 * b]
            for y in range(G - h + 6, G - 6, 6):
                z = (y + k) % 3
                p.line([(x + 2, y), (x + 4, y + (z - 1))], col, 0.25 + 0.75 * b)
                p.line([(x + 3, y), (x + 3, y + 3)], col, 0.25 + 0.75 * b)

    def lights(self, t):
        out = [(x, G - 5, 74 * s, 38 * s, self.GRAVE, 1.5 * self.breath(t, k), 0.10) for k, (x, h, s) in enumerate(self.DOORS)]
        out += [(x + 4, G - h / 2, 26, 26, self.GRAVE, 0.8 * max(0, sin(t - k * 0.125)), 0.03) for k, (x, h, w) in enumerate(self.STONES)]
        return out + [(372, 20, 260, 70, (0.7, 0.95, 0.75), 0.45, 0)]

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 68, "#90c4a4", 55, 8, 0.55, 44)
        return mist(rgb, L, t, 69, "#a4d8b4", 67, 5, 0.6, -52)

    def post(self, d, t):
        for k in range(5):                                                      # bats round the moon
            a = TAU * (t + k * 0.21)
            x, y = 330 + (60 + k * 9) * math.cos(a), 17 + 8 * math.sin(a * 2 + k)
            f = 2 if sin(t * 8 + k * 0.3) > 0 else -1
            d.line([x - 3, y - f, x, y, x + 3, y - f], fill=(8, 18, 22))
            d.point((x, y + 1), fill=(8, 18, 22))
        for k, (x, h, s) in enumerate(self.DOORS):
            sparks(d, x, G - 3, t, 7, h, 34, ["#d8ffc0", "#80e8a0", "#3a9a70"], k * 0.3)


# ------------------------------------------------------------------------------------------------ 5
class TrollHills(Scene):
    """Rolling hills on a bright windy day: cloud shadows sweep the grass, and one boulder is awake."""
    amb = (0.92, 0.92, 0.88)

    def build(self, p):
        r = self.rng
        terrain(p, peaks(71, 44, [(60, 22, 110), (200, 14, 130), (330, 25, 90), (452, 12, 140), (560, 24, 90)], 2), "#5c7690", "#a0b8c4", 0, 71, -1, haze=("#c0d4cc", 0.6))
        terrain(p, ridge(75, 40, (4, 6), (11, 2)), "#4c7048", "#98b45c", 0.2, 76, -1, tex=(40, 5), rim="#c8d880", haze=("#a8c084", 0.3))
        for _ in range(26):                                                      # far flock
            x = r.randint(0, W - 1); p.dot(x, r.randint(45, 50), "#f0ece0", 0, 0.2)
        terrain(p, ridge(79, 50, (5, 4), (14, 1.5)), "#3c6430", "#84a83c", 0.6, 80, -1, tex=(50, 5), rim="#c0d460")
        for x, y, w, h in ((30, 54, 20, 13), (168, 53, 15, 10), (222, 57, 13, 8), (382, 55, 17, 12), (486, 53, 24, 16), (548, 58, 14, 9)):
            boulder(p, x, y, w, h, "#565a5c", "#8a8c86", "#c0beb0")
        # the sleeper: a troll curled up like a boulder
        boulder(p, 290, G, 50, 31, "#4c5450", "#7c867a", "#b0b6a0")
        p.ell(264, G - 17, 284, G + 1, "#6c766c"); p.ell(266, G - 16, 279, G - 5, "#8a9486")   # shoulder
        for x in (274, 278, 300, 304, 308):
            p.line([(x, G - 24 + abs(x - 290) * 0.3), (x + 1, G - 28 + abs(x - 290) * 0.3)], "#6a9a38")
        p.line([(280, G - 30), (302, G - 29)], "#7aa840"); p.line([(283, G - 31), (297, G - 31)], "#9cc050")
        terrain(p, ridge(83, G, (24, 1.2)), "#34582a", "#84aa3c", 1, 84, tex=(80, 4), slope=0, rim="#b8d050")
        for x in (150, 162, 420):                                                 # gnawed bones and a club
            p.line([(x, 65), (x + 7, 63)], "#ece4cc"); p.dot(x - 1, 65, "#fff8e0"); p.dot(x + 8, 63, "#fff8e0")
        p.line([(322, G + 2), (346, G - 6)], "#6a4426", 0, 1, 3); p.ell(341, G - 12, 353, G - 2, "#7a5230")
        p.dot(345, G - 10, "#d8d8d8"); p.dot(350, G - 7, "#d8d8d8"); p.dot(346, G - 5, "#d8d8d8")
        self.grass = [(r.randint(0, W - 1), r.randint(G + 1, H + 1), r.randint(3, 6), r.choice(["#8ab83c", "#5a8a30", "#b8d058"])) for _ in range(230)]
        self.flowers = [(r.randint(0, W - 1), r.randint(G + 2, H - 1), r.choice(["#f8f4e0", "#f0d050", "#c890e0"])) for _ in range(46)]

    def sky(self, t):
        rgb = self.grad("#3a7ac0", "#68a4d8", "#a8d0e0", "#e0ecd8", bottom=44)
        return clouds(rgb, t, 72, "#8ea6c0", "#ffffff", 0.48, 52, 0.12, y1=38, cells=6, cy=13, amount=1)

    def shade(self, t):
        return smooth(0.46, 0.60, flow(73, t, 150, 0, 5, 60, 2))

    def ambient(self, t):
        s = self.shade(t)[..., None]
        return np.array([1.10, 1.04, 0.90]) * (1 - s) + np.array([0.52, 0.62, 0.78]) * s

    def dyn(self, p, t):
        for x, y, h, col in self.grass:
            s = 2.2 * sin(t * 2 - x / W * 6) + 1
            p.line([(x, y), (x + s, y - h)], col)
        for x, y, col in self.flowers:
            p.dot(x + 0.8 * sin(t * 2 - x / W * 6), y - 2, col)
        breath = 0.7 * sin(t)                                                     # it breathes, and looks
        q = t % 1
        openk = 0 if q < 0.25 or q > 0.85 or 0.52 < q < 0.56 else 1
        look = -2 if q < 0.5 else (2 if q < 0.75 else 0)
        y = G - 15 - breath
        p.poly([(287, y - 4), (308, y - 4), (310, y - 2), (286, y - 2)], "#4a544c")   # brow
        for x in (291, 302):
            if openk:
                p.rect(x - 2, y - 1, x + 2, y + 1, "#ffd84a", 1); p.rect(x + look * 0.5 - 0.5, y - 1, x + look * 0.5 + 0.5, y + 1, "#2a1a08")
            else:
                p.line([(x - 2, y), (x + 2, y)], "#343c36")
        p.ell(294, y + 1, 300, y + 6, "#6e7a6e"); p.line([(290, y + 9), (304, y + 9)], "#343c36")
        p.poly([(292, y + 9), (293, y + 6), (294, y + 9)], "#f0e8c8"); p.poly([(300, y + 9), (301, y + 6), (302, y + 9)], "#f0e8c8")

    def air(self, rgb, L, t):
        return mist(rgb, L, t, 74, "#dce8d4", 40, 7, 0.3, 40)

    def post(self, d, t):
        for k in range(3):                                                        # crows riding the wind
            x, y = 392 + k * 15 + 16 * sin(t + k * 0.1), 11 + k * 4 + 3 * sin(t * 2 + k * 0.3)
            f = 2 if sin(t * 4 + k * 0.4) > 0 else 0
            d.line([x - 3, y - f, x, y, x + 3, y - f], fill=(40, 48, 62))
        for k in range(10):                                                       # seeds on the wind
            q = (t + k * 0.618) % 1
            d.point((int(k * 58 + 70 * q) % W, int(58 - 20 * q + 3 * sin(q * 2 + k))), fill=(255, 255, 240))


# ------------------------------------------------------------------------------------------------ 6
class WyvernCrags(Scene):
    """Jagged cliffs in a storm: rain, one slow swell of lightning behind the peaks a loop, a wyvern circling, a nest."""
    amb = (0.52, 0.54, 0.72)

    def flash(self, t):
        """Two soft swells, never a strobe."""
        return max(0.0, 1 - abs(t - 0.30) / 0.075) * 0.8 + max(0.0, 1 - abs(t - 0.46) / 0.10) * 0.6

    def build(self, p):
        r = self.rng
        terrain(p, peaks(81, 58, [(30, 20, 46), (110, 10, 60), (196, 24, 40), (270, 7, 60), (350, 20, 50), (428, 9, 56), (520, 15, 54)], 4), "#34364e", "#5c607e", 0.15, 81, 1, haze=("#6a6e8c", 0.6))
        terrain(p, peaks(85, 62, [(-4, 14, 40), (150, 27, 46), (222, 34, 30), (366, 24, 44), (478, 28, 42), (572, 14, 40)], 5), "#2c2834", "#80748a", 0.7, 86, 1, tex=(70, 7), rim="#b0a4b8")
        x = 288                                                                     # the nest on its stack
        p.poly([(262, G + 1), (270, 47), (268, 40), (308, 40), (305, 48), (314, G + 1)], "#4c4250")
        p.poly([(296, G + 1), (294, 48), (298, 40), (308, 40), (305, 48), (314, G + 1)], "#8a7c90")
        for y in (45, 50, 55):
            p.line([(268, y), (302, y + 1)], "#322a38")
        for k in range(22):
            a = r.uniform(-20, 20)
            p.line([(x + a - 5, 40 - r.randint(0, 5)), (x + a + 5, 40 - r.randint(0, 5))], r.choice(["#7a5630", "#a07844", "#5a3c22"]))
        for q in (-8, 0, 8):
            p.ell(x + q - 4, 28, x + q + 4, 38, "#8a9a78"); p.ell(x + q - 1, 29, x + q + 3, 34, "#d0dcb0")
            p.dot(x + q - 2, 33, "#5a6a50"); p.dot(x + q + 1, 36, "#5a6a50")
        for k in range(14):
            a = r.uniform(-19, 19)
            p.line([(x + a - 5, 40 - r.randint(-1, 3)), (x + a + 6, 40 - r.randint(-1, 3))], r.choice(["#7a5630", "#b88c54", "#5a3c22"]))
        for bx, by, w, h in ((180, G, 22, 12), (404, G, 26, 14), (60, G, 14, 8), (524, G, 18, 9)):
            boulder(p, bx, by, w, h, "#36303e", "#6a6074", "#a89cb0", 1, 1)
        terrain(p, ridge(88, G, (30, 1.6)), "#342e38", "#8a7e86", 1, 89, tex=(90, 3), slope=0, rim="#a89ca6")
        for x in (132, 246, 346, 450):                                               # old kills
            p.line([(x, 64), (x + 9, 65)], "#d8d0c0")
            for k in range(3):
                p.line([(x + 2 + k * 3, 65), (x + 1 + k * 3, 61)], "#d8d0c0")
        self.puddles = [(x, r.randint(64, 69), r.randint(12, 22)) for x in (40, 210, 310, 380, 500)]
        for x, y, w in self.puddles:
            p.ell(x, y, x + w, y + 2, "#566084")

    def sky(self, t):
        f = self.flash(t)
        rgb = self.grad("#1e2038", "#363854", "#5c5a7a", "#8a8098", bottom=54)
        rgb = clouds(rgb, t, 82, "#20223a", "#6a6a8c", 0.42, 70, 0.2, y1=52, cells=7, cy=12, amount=0.95)
        glow = dexp(-(((V.X - 400) / 90) ** 2 + ((V.Y - 12) / 26) ** 2))[..., None]
        return rgb * (1 + 0.35 * f) + arr("#c8d0ff") * glow * f * 0.75

    def ambient(self, t):
        f = self.flash(t)
        fall = dexp(-((V.X - 400) / 260) ** 2)[..., None]
        return np.array(self.amb) + np.array([0.62, 0.68, 0.95]) * f * (0.35 + 0.65 * fall)

    def dyn(self, p, t):
        a = TAU * t                                                                   # the wyvern circling behind the stack
        x, y = 288 + 96 * math.cos(a), 15 + 5 * math.sin(a)
        s = 1 if math.sin(a) < 0 else -1
        f = math.sin(TAU * t * 4)
        body = "#15141f"
        p.line([(x - 11 * s, y + 2), (x - 5 * s, y + 1), (x + 5 * s, y), (x + 9 * s, y - 2)], body, 0, 0.1, 2)
        p.poly([(x + 8 * s, y - 4), (x + 14 * s, y - 2), (x + 8 * s, y)], body, 0, 0.1)
        p.poly([(x - 11 * s, y + 2), (x - 16 * s, y), (x - 14 * s, y + 4)], body, 0, 0.1)
        for q in (1, -1):
            wy = y - 9 * f * (1 if q > 0 else 0.8)
            p.poly([(x + 4 * s, y), (x + q * 5 - 1 * s, wy - 1), (x + q * 13 - 4 * s, wy + 1 + 4 * f), (x + q * 7 - 4 * s, y + 1), (x - 3 * s, y + 1)], body if q > 0 else "#24222f", 0, 0.1)

    def lights(self, t):
        return [(288, 34, 50, 30, (0.8, 0.95, 0.6), 0.25 + 0.15 * sin(t), 0.02)]

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 87, "#8c90b0", 50, 10, 0.5, 80)
        for seed, dens, v, k in ((5, 97, 2, 0.16), (9, 61, 3, 0.28)):                  # rain, two depths, slanting left
            lane = np.floor((V.X + V.Y * 0.35) % W)
            h = (lane * 7919 + seed * 131) % dens
            ph = (lane * 0.6180339 + seed * 0.37) % 1
            q = (V.Y / H - v * t + ph) % 1
            rgb = rgb + arr("#c0ccf0") * ((h < 5) & (q < 0.14))[..., None] * k
        return rgb

    def post(self, d, t):
        q = t
        if 0.27 < q < 0.35 or 0.45 < q < 0.50:                                         # the bolt
            pts = [(388, V.top), (398, 0), (404, 7), (399, 12), (408, 19), (403, 25), (411, 33)] if q < 0.4 else [(446, V.top), (440, 0), (436, 6), (443, 11), (437, 17), (441, 22)]
            d.line(pts, fill=(236, 240, 255))
            d.line([pts[3], (pts[3][0] - 8, pts[3][1] + 6), (pts[3][0] - 6, pts[3][1] + 11)], fill=(170, 184, 240))
        for k, (x, y, w) in enumerate(self.puddles):
            for j in range(2):
                r = (t * 3 + k * 0.23 + j * 0.5) % 1
                cx = x + w * (0.3 + 0.4 * ((k + j) % 2))
                d.ellipse([cx - 1 - r * 4, y + 1 - r, cx + 1 + r * 4, y + 1 + r], outline=(150, 164, 206))
        for k in range(34):                                                             # drops bursting on the rock
            q = (t * 4 + k * 0.618) % 1
            if q < 0.25:
                x, y = (k * 53) % W, G + 2 + (k * 7) % 10
                d.point((x - 1, y - 1), fill=(170, 180, 214)); d.point((x + 1, y - 1), fill=(170, 180, 214))


# ------------------------------------------------------------------------------------------------ 7
class DeepQuarry(Scene):
    """The abandoned quarry: lanterns still burning over cut terraces, a block turning on its crane, eyes in the rock."""
    amb = (0.40, 0.38, 0.48)
    LAMPS = (46, 196, 380, 530)

    def build(self, p):
        r = self.rng
        p.rect(0, V.top, W, H, "#1c1820", 0, 0.5)
        terrain(p, ridge(91, min(4, V.top), (20, 3)), "#2c2630", "#5c5058", 0.45, 91, tex=(40, 8))
        for k, (y, da, li) in enumerate(((16, "#3a323a", "#6c5f62"), (30, "#443a3e", "#84736e"), (45, "#4c4040", "#988272"))):   # cut steps
            step = np.repeat(np.array([r.choice([-3, 0, 0, 2]) for _ in range(12)]), W // 12)
            top = np.full(W, float(y)) + step
            terrain(p, top, da, li, 0.65 + k * 0.17, 92 + k * 5, tex=(64, 5), slope=0, rim="#b8a08a")
            for x in range(0, W, 24):                                                   # chisel lines and block joints
                x0 = x + r.randint(-6, 6)
                yy = top[x0 % W]
                p.line([(x0, yy + 2), (x0, yy + 11)], da, 0, 0.7 + k * 0.1)
                p.line([(x0 + 1, yy + 2), (x0 + 1, yy + 11)], li, 0, 0.7 + k * 0.1)
            p.line([(0, y + 7), (W, y + 7)], da, 0, 0.7)
        self.gems = []
        for x, y, col in ((104, 38, "#58d8e8"), (150, 24, "#c070f0"), (244, 52, "#58d8e8"), (338, 24, "#f0b040"), (424, 38, "#c070f0"), (482, 23, "#58d8e8"), (560, 40, "#f0b040")):
            for q, h in ((-4, 4), (0, 7), (4, 5)):
                p.poly([(x + q - 2, y + 1), (x + q + q * 0.3, y - h), (x + q + 2, y + 1)], col, 0.55)
                p.line([(x + q + q * 0.3, y - h), (x + q, y)], "#ffffff", 0.7)
            self.gems.append((x, y, [v / 255 for v in c(col)]))
        for x in self.LAMPS:                                                             # props with a lantern arm
            p.rect(x - 3, 6, x + 2, G, "#5e3e24"); p.line([(x - 3, 6), (x - 3, G)], "#a87444")
            p.line([(x + 3, 12), (x + 13, 12)], "#6e4a2c", 0, 1, 2); p.line([(x + 2, 20), (x + 9, 13)], "#6e4a2c")
        p.rect(0, 3, W, 6, "#5e3e24"); p.line([(0, 3), (W, 3)], "#9a6a3c")
        p.poly([(318, G), (322, 12), (326, 12), (330, G)], "#6e4a2c")                     # the crane
        p.line([(324, 12), (276, 9)], "#8a5e36", 0, 1, 3); p.line([(324, 26), (300, 11)], "#6e4a2c", 0, 1, 2)
        for x, w, h in ((150, 26, 14), (170, 16, 9), (430, 30, 13), (442, 16, 24), (92, 14, 8)):     # cut blocks
            p.rect(x, G - h, x + w, G, "#7c6c66"); p.rect(x, G - h, x + w, G - h + 2, "#c0aa94")
            p.rect(x + w - 3, G - h + 3, x + w, G, "#54484a"); p.line([(x + 4, G - h + 5), (x + 10, G - h + 5)], "#5e5250")
        terrain(p, ridge(97, G, (40, 1)), "#3a3032", "#8a7668", 1, 98, tex=(90, 3), slope=0, rim="#a8927c")
        for _ in range(60):
            x, y = r.randint(0, W), r.randint(G + 2, H - 2); p.rect(x, y, x + r.randint(0, 3), y + 1, r.choice(["#a8947e", "#54464a", "#c0aa90"]))
        for y in (64, 68):                                                                # rails
            p.line([(0, y), (W, y)], "#8a8c98")
        for x in range(0, W, 9):
            p.line([(x, 63), (x - 2, 69)], "#5a3c26")
        p.line([(0, 64), (W, 64)], "#a4a8b4"); p.line([(0, 68), (W, 68)], "#a4a8b4")

    def lampat(self, k, t):
        a = 0.28 * sin(t + k * 0.3)
        x = self.LAMPS[k] + 12
        return x + 9 * math.sin(a), 13 + 9 * math.cos(a), x

    def sky(self, t):
        return V.zeros() + arr("#1c1820")

    def dyn(self, p, t):
        for k in range(4):
            x, y, x0 = self.lampat(k, t)
            p.line([(x0, 13), (x, y - 3)], "#1a1618")
            p.rect(x - 3, y - 3, x + 3, y + 5, "#2a2226"); p.rect(x - 2, y - 1, x + 2, y + 3, "#ffd478", 1); p.dot(x, y - 4, "#2a2226")
        s = 2.5 * sin(t)                                                                   # the block on its chain
        for y in range(10, 27):
            p.dot(278 + s * (y - 10) / 20, y, "#a8a8b4" if y % 2 else "#5a5a66")
        x, y = 278 + s, 27
        w = 11 + 2 * sin(t + 0.25)
        p.poly([(x, y - 3), (x - w, y + 2), (x + w, y + 2)], "#8a8a96")
        p.rect(x - w, y + 2, x + w, y + 14, "#8c7a70"); p.rect(x - w, y + 2, x + w, y + 3, "#ccb49c")
        p.rect(x + w * 0.45, y + 4, x + w, y + 14, "#5c4e4e")
        q = t % 1                                                                          # a face in the rock wall opens its eyes
        b = float(np.clip(math.sin(math.pi * (q - 0.35) / 0.5), 0, 1)) if 0.35 < q < 0.85 else 0.0
        for x in (228, 238):
            col = [70 + 185 * b, 58 + 122 * b, 60 + 10 * b]
            p.rect(x - 2, 36, x + 2, 38, col, b)
        p.line([(224, 33), (242, 33)], "#332a2e"); p.line([(228, 43), (238, 43)], "#332a2e")
        self.eye = b

    def lights(self, t):
        out = []
        for k in range(4):
            x, y, _ = self.lampat(k, t)
            out.append((x, y + 8, 96, 58, (1.0, 0.7, 0.38), 1.55 * flick(t, k * 0.31), 0.15))
        for k, (x, y, col) in enumerate(self.gems):
            out.append((x, y - 2, 30, 22, col, 0.75 + 0.35 * sin(t + k * 0.23), 0.07))
        return out + [(233, 38, 36, 24, (1.0, 0.6, 0.15), self.eye * 0.9, 0.05), (288, 40, 130, 50, (0.9, 0.7, 0.55), 0.5, 0)]

    def air(self, rgb, L, t):
        return mist(rgb, L, t, 99, "#8a7a78", 64, 6, 0.25, 30)

    def post(self, d, t):
        for k in range(26):                                                                # dust in the lamplight
            q = (t + k * 0.618) % 1
            if 0.1 < q < 0.9:
                x = self.LAMPS[k % 4] + 12 + ((k * 37) % 60) - 30 + 4 * sin(q + k * 0.1)
                d.point((int(x) % W, int(20 + (k * 11) % 24 + 12 * q)), fill=(214, 176, 124))
        for k, (x, y, col) in enumerate(self.gems):                                        # a glint on each gem in turn
            if abs(((t * 1 - k / 7) % 1) - 0.5) < 0.04:
                d.line([x - 2, y - 5, x + 2, y - 5], fill=(255, 255, 255)); d.line([x, y - 7, x, y - 3], fill=(255, 255, 255))
        for k, x in enumerate((302, 470)):                                                  # grit trickling off a ledge
            for j in range(5):
                q = (t * 2 + j * 0.2 + k * 0.4) % 1
                d.point((x + j % 2, int(31 + q * q * 28)), fill=(168, 148, 124))


# ------------------------------------------------------------------------------------------------ 8
class HollowMarsh(Scene):
    """Mist, black water and reeds; the wisps you shouldn't follow are the light, mirrored in the water as they drift."""
    amb = (0.34, 0.46, 0.48)
    WISP = (0.45, 1.0, 0.80)
    HOMES = ((288, 30, 34, 0.0), (120, 26, 30, 0.35), (222, 38, 18, 0.6), (376, 24, 26, 0.8), (462, 34, 30, 0.15), (30, 36, 20, 0.5), (548, 28, 20, 0.9))

    def build(self, p):
        r = self.rng
        self.add_stars(24, 22)
        terrain(p, ridge(101, 34, (8, 4), (60, 4)), "#1c343a", "#32524e", 0.15, 101, haze=("#5a8478", 0.6))
        for x in range(4, W, 23):                                                          # drowned far trees
            h = r.randint(14, 26)
            p.line([(x, 44), (x + r.randint(-2, 2), 44 - h)], "#1a3036", 0, 0.3)
            p.line([(x, 44 - h * 0.6), (x + r.choice([-6, 6]), 44 - h * 0.95)], "#1a3036", 0, 0.3)
        self.water0 = 43
        p.rect(0, self.water0, W, G, "#1c3a40", 0, 0.8)
        for x, w in ((60, 44), (238, 26), (330, 36), (500, 50)):                            # hummocks
            p.ell(x, 46, x + w, 55, "#1e3222"); p.ell(x + 2, 45, x + w - 2, 51, "#466440")
        self.tree(p, 176, 1); self.tree(p, 412, -1)
        for x in (250, 262, 274, 296, 310, 322, 336):                                       # a broken boardwalk
            p.rect(x, 53 + (x * 3) % 2, x + 9, 54 + (x * 3) % 2, "#7a6a50"); p.line([(x + 2, 54), (x + 2, 59)], "#3c3428")
        terrain(p, ridge(106, G, (26, 1.6)), "#1c2c1c", "#4e6a38", 1, 107, tex=(80, 4), slope=0, rim="#7a9a54")
        tufts(p, r, 130, G + 1, H, ["#5a7a40", "#30482c", "#86a45a"], (2, 4))
        self.reeds = [(r.randint(0, W - 1), r.randint(9, 19), r.random(), r.random() < 0.4) for _ in range(120)]
        for x in (146, 354, 516):                                                            # toadstools
            p.rect(x, 63, x + 1, 66, "#d8d0b0"); p.ell(x - 3, 60, x + 4, 64, "#a04a5a"); p.dot(x - 1, 61, "#f0d8d0"); p.dot(x + 2, 62, "#f0d8d0")

    def tree(self, p, x, s):
        col, hi = "#26282a", "#5a665c"
        p.poly([(x - 7, G), (x - 4, 40), (x - 3 * s, 22), (x + 2 - 3 * s, 22), (x + 4, 40), (x + 8, G)], col)
        p.line([(x + 3, 56), (x + 1, 40), (x + 1 - 3 * s, 24)], hi)
        for (a, b), (e, f), (g, h) in (((0, 34), (14, 26), (24, 27)), ((-2, 28), (8, 16), (18, 10)), ((-2, 26), (-12, 16), (-20, 15)), ((0, 38), (-14, 32), (-22, 34)), ((-3, 23), (-2, 12), (4, 5))):
            p.line([(x + a * s, b), (x + e * s, f), (x + g * s, h)], col, 0, 1, 2)
            p.line([(x + g * s, h), (x + (g + 5) * s, h - 4)], col)
        for q, y, n in ((18, 27, 9), (12, 20, 7), (-16, 16, 9), (-18, 33, 6)):                 # hanging moss
            for k in range(3):
                p.line([(x + (q + k * 2) * s, y), (x + (q + k * 2) * s, y + n - k * 2)], "#48604c")

    def wisps(self, t):
        for x, y, a, ph in self.HOMES:
            yield x + a * sin(t + ph), y + 5 * sin(t * 2 + ph), 0.75 + 0.25 * sin(t * 3 + ph)

    def sky(self, t):
        rgb = self.star_field(self.grad("#0e1e2a", "#1c3a42", "#3a6260", "#64907e", bottom=44), t, 0.5)
        return clouds(rgb, t, 102, "#1c343c", "#5a8a80", 0.5, 24, y1=40, cells=7, cy=8, amount=0.7)

    def dyn(self, p, t):
        for k in range(110):                                                                  # ripples
            x, y = (k * 89.3) % W, self.water0 + 1 + (k * 7.7) % 15
            if sin(t + k * 0.271) > 0.1:
                p.line([(x, y), (x + 3 + k % 5, y)], "#34606a", 0, 1)
        for x, y, b in self.wisps(t):                                                          # their reflections, broken by the water
            for j in range(8):
                yy = self.water0 + 2 + j * 2
                o = 1.6 * sin(t * 3 + j * 0.31)
                w = (3 - j * 0.3) * b
                if yy < G and w > 0.5:
                    p.line([(x + o - w, yy), (x + o + w, yy)], [90 * b, (230 - j * 14) * b, (180 - j * 8) * b], 0.85 - j * 0.08)
        for x, h, ph, head in self.reeds:
            s = 2.0 * sin(t - x / W * 2 + ph * 0.2)
            base = G + 2
            p.line([(x, base), (x + s * 0.4, base - h * 0.6), (x + s, base - h)], "#4a6a3c" if ph < 0.6 else "#6a8a48")
            if head:
                p.rect(x + s - 0.5, base - h - 3, x + s + 0.5, base - h + 1, "#7a5638")
        for x, y, b in self.wisps(t):
            p.ell(x - 2, y - 2, x + 2, y + 2, [170, 255, 220], 1)
            p.poly([(x - 1.5, y - 1), (x + 1.5 * sin(t * 4 + x), y - 6 - b * 2), (x + 1.5, y - 1)], [90, 220, 170], 1)
            p.dot(x, y, "#ffffff", 1)

    def lights(self, t):
        return [(x, y + 4, 74, 44, self.WISP, 1.25 * b, 0.20) for x, y, b in self.wisps(t)]

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 103, "#8cb8ac", 43, 7, 0.62, 46)
        return mist(rgb, L, t, 104, "#9ccabc", 58, 7, 0.55, -58)

    def post(self, d, t):
        for k in range(4):                                                                      # bubbles breaking
            q = (t * 2 + k * 0.29) % 1
            x, y = (96, 208, 356, 440)[k], 56
            if q < 0.6:
                d.ellipse([x - q * 8, y - q * 2, x + q * 8, y + q * 2], outline=(110, 168, 160))
        q = t % 1                                                                               # eyes in the reeds
        if 0.55 < q < 0.92 and not 0.72 < q < 0.75:
            for x in (322, 327):
                d.point((x, 50), fill=(255, 226, 110))


# ------------------------------------------------------------------------------------------------ 9
class Frostreach(Scene):
    """Snowfields under the aurora: its curtains ripple and colour the snow, snow blows past, footprints too big."""
    amb = (0.52, 0.58, 0.78)

    def build(self, p):
        r = self.rng
        self.add_stars(80, 40)
        terrain(p, peaks(111, 50, [(40, 22, 70), (130, 14, 80), (236, 26, 60), (330, 12, 86), (438, 20, 70), (530, 10, 80)], 3), "#3c5480", "#b8cce8", 0.55, 111, -1, tex=(50, 6), slope=1.6, rim="#e8f4ff", haze=("#7a98c4", 0.6))
        terrain(p, ridge(115, 48, (5, 4), (14, 1.5)), "#7c98c8", "#d8e6f8", 0.8, 116, -1, tex=(26, 5), rough=0.6, rim="#f4faff")
        for x, h in ((22, 26), (36, 20), (96, 23), (148, 28), (206, 18), (356, 21), (424, 28), (440, 19), (552, 24)):       # snowed pines
            pine(p, x, 57, h, "#28485a", "#e8f2fc", 0, 0.9)
        self.ice = ((286, 32), (268, 20), (304, 24), (314, 13), (258, 11), (474, 18), (484, 12), (174, 14))
        for x, h in self.ice:
            k = 1 if x > 286 else -1
            tip = x + k * h * 0.18
            p.poly([(x - h * 0.17, G), (x - h * 0.16, G - h * 0.6), (tip, G - h), (x + h * 0.17, G - h * 0.55), (x + h * 0.19, G)], "#3a78b4", 0.12)
            p.poly([(x - h * 0.17, G), (x - h * 0.16, G - h * 0.6), (tip, G - h), (x - h * 0.02, G - h * 0.5), (x - h * 0.03, G)], "#90ccec", 0.2)
            p.line([(tip, G - h), (x - h * 0.02, G - h * 0.5), (x - h * 0.03, G)], "#e8fcff", 0.5)
        terrain(p, ridge(119, G, (18, 1.6)), "#8aa4d0", "#f0f6ff", 1, 120, -1, tex=(30, 4), rough=0.6, slope=0.4, rim="#ffffff")
        for k, x in enumerate(range(196, 420, 34)):                                        # giant footprints
            y = 64 + (k % 2) * 4
            p.ell(x, y, x + 13, y + 3, "#6c88bc"); p.line([(x + 1, y + 3), (x + 12, y + 3)], "#ffffff")
            for j in range(3):
                p.dot(x + 14 + j % 2, y + j, "#6c88bc")

    def curtain(self, t, X, Y):
        x = X / W * TAU
        out = np.zeros((Y.shape[0], X.shape[1], 3))
        for k, (y0, col, col2) in enumerate(((24, "#30f0a0", "#3080f0"), (18, "#40e8c8", "#9050f0"), (30, "#50f088", "#30b0e0"))):
            w = TAU * t
            base = y0 + 5 * dsin(x * (2 + k) + w + k * 2) + 2.5 * dsin(x * (5 + k) - w + k)
            up = base - Y
            ray = 0.55 + 0.45 * dsin(x * (23 + 6 * k) + 2.2 * dsin(x * 4 + w) + w * (1 if k % 2 else -1))
            sweep = 0.5 + 0.5 * dsin(x * (1 + k % 2) - w + k * 2.1)
            v = np.where(up > 0, dexp(-np.abs(up) / 13), dexp(-np.abs(up) / 1.6)) * ray * (0.25 + 0.75 * sweep)
            m = np.clip(up / 22, 0, 1)[..., None]
            out += v[..., None] * (arr(col) * (1 - m) + arr(col2) * m)
        return out * 0.85

    def sky(self, t):
        return self.star_field(self.grad("#0a1238", "#142a5c", "#2a5080", "#5a86a8", bottom=50), t) + self.curtain(t, V.X, V.Y)

    def ambient(self, t):
        a = self.curtain(t, np.arange(W)[None, :] + 0.0, np.arange(4, 34)[:, None] + 0.0).mean(0)  # the aurora's light on the snow below
        a = sum(np.roll(a, k, 0) for k in range(-40, 41, 8)) / 11
        return np.array(self.amb) + np.stack([np.interp(V.X[0] % W, np.arange(W), a[:, k]) for k in range(3)], -1)[None] / 255 * 0.7

    def lights(self, t):
        return [(286, 46, 80, 40, (0.45, 0.85, 1.0), 0.35 + 0.15 * sin(t), 0.05), (478, 52, 46, 26, (0.45, 0.85, 1.0), 0.4 + 0.15 * sin(t + 0.4), 0.04)]

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 113, "#b8d0f0", 54, 7, 0.45, 90)
        return mist(rgb, L, t, 114, "#d8e8ff", 66, 5, 0.5, 130)                                # ground drift

    def post(self, d, t):
        for k in range(150):                                                                   # snow, three depths, leaving at one side and entering at the other
            z = k % 3
            q = (t * (1 + (z == 2)) + (k * 0.6180339)) % 1
            x = (k * 53.7) % W + (30 + 22 * z) * q + 3 * sin(t + k * 0.17)
            y = V.top + q * (H + 6 - V.top) - 3
            col = ((132, 160, 206), (190, 212, 244), (255, 255, 255))[z]
            d.point((int(x) % W, int(y)), fill=col)
            if z == 2 and k % 2:
                d.point((int(x + 1) % W, int(y)), fill=col)
        for k, (x, h) in enumerate(self.ice[:6]):
            if abs(((t - k * 0.17) % 1) - 0.5) < 0.05:
                y = G - h * 0.7
                d.line([x - 2, y, x + 2, y], fill=(255, 255, 255)); d.line([x, y - 2, x, y + 2], fill=(255, 255, 255))


# ------------------------------------------------------------------------------------------------ 10
class DrakesSpire(Scene):
    """The volcano: lava crawling down the peak and through the ground, a lit ash plume, embers, a drake on its ledge."""
    amb = (0.44, 0.32, 0.38)
    LAVA = (1.0, 0.42, 0.14)
    PEAK = (288, 15)

    def build(self, p):
        r = self.rng
        terrain(p, peaks(121, 56, [(50, 26, 70), (150, 32, 60), (430, 30, 66), (530, 22, 70)], 4), "#2e1a26", "#5a3038", 0.4, 121, 1, haze=("#8a3a28", 0.5))
        x = np.arange(W)
        q = np.abs(x - 288) / 128
        top = 15 + 47 * np.array([min(1.0, v) ** 0.72 for v in q.tolist()]) + (noise(125, x, 0, 90, 1) - 0.5) * 4
        top = np.where(np.abs(x - 288) < 11, 18 + np.abs(x - 288) * -0.15, top)
        terrain(p, np.where(q < 1, top, 999), "#140c14", "#5a3c40", 0.8, 126, 1, tex=(60, 8), rim="#e0703a")
        self.streams = []
        for pts in (((288, 17), (285, 24), (291, 31), (283, 40), (288, 49), (280, G + 1)), ((291, 18), (298, 26), (305, 32), (318, 41), (324, 50), (338, G + 1)),
                    ((284, 18), (274, 27), (266, 33), (250, 44), (240, 52), (226, G + 1))):
            self.streams.append(pts)
        terrain(p, ridge(128, G, (32, 1.6)), "#241a1e", "#64484a", 1, 129, tex=(90, 3), slope=0, rim="#8a5c50")
        for bx, w, h in ((170, 24, 20), (396, 28, 25), (66, 18, 13), (500, 22, 15)):           # basalt teeth
            for k in range(4):
                xx = bx - w / 2 + k * w / 4
                hh = h * (0.55 + 0.45 * ((k * 7 + bx) % 5) / 4)
                p.poly([(xx, G + 1), (xx, G - hh + 2), (xx + w / 8, G - hh), (xx + w / 4, G - hh + 2), (xx + w / 4, G + 1)], "#3a2a30")
                p.line([(xx + (w / 4 if bx < 288 else 0), G - hh + 2), (xx + (w / 4 if bx < 288 else 0), G)], "#a05a44")
        self.crack = 65 + 2.0 * dsin(x / W * TAU * 5) + (noise(130, x, 0, 60, 1) - 0.5) * 3
        self.cw = np.clip(2.6 * noise(133, x, 0, 24, 1) - 0.7, -1, 1.6)     # < 0: crusted over

    def pulse(self, t, ph=0):
        return 0.85 + 0.15 * sin(t + ph) + 0.05 * sin(t * 3 + ph)

    def sky(self, t):
        rgb = self.grad("#1a0e1e", "#3a1626", "#7a2a24", "#c8562a", bottom=56)
        rgb = clouds(rgb, t, 122, "#22141e", "#a84a32", 0.45, 34, y1=50, cells=7, cy=10, amount=0.9)
        n = flow(124, t, 14, -34, 30, 9, 3)                                                       # the plume, lit from under
        wid = 9 + np.clip(20 - V.Y, 0, 30) * 1.7
        lean = 288 + np.clip(20 - V.Y, 0, 30) * 1.2
        k = (np.clip(1.25 - np.abs(V.X - lean) / wid, 0, 1) * smooth(0.25, 0.55, n) * (V.Y < 22))[..., None]
        glow = np.clip((V.Y - 2) / 18, 0, 1)[..., None]
        return rgb * (1 - k) + (arr("#3a2630") * (1 - glow) + arr("#ff8a3a") * glow * self.pulse(t)) * (0.6 + 0.8 * n[..., None]) * k

    def lava(self, s, t):
        """Colour by distance along the flow s (px), crawling."""
        v = 0.5 + 0.3 * math.sin(TAU * (s / 19 - t * 2)) + 0.16 * math.sin(TAU * (s / 7.3 - t * 3))
        return (255, 236, 140) if v > 0.82 else (255, 176, 56) if v > 0.5 else (246, 104, 28) if v > 0.2 else (200, 56, 22)

    def dyn(self, p, t):
        p.ell(278, 15, 298, 19, "#ffb040", 1)
        for i, pts in enumerate(self.streams):
            s = i * 5
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                n = int(abs(y1 - y0)) + 1
                for k in range(n):
                    x, y = x0 + (x1 - x0) * k / n, y0 + k
                    w = 0.6 + (y - 15) / 26
                    p.line([(x - w - 1, y), (x + w + 1, y)], "#8a2414", 0.8)
                    p.line([(x - w, y), (x + w, y)], self.lava(s + k, t), 1)
                s += n
        crawl = np.clip(flow(134, t, 40, 0, 40, 9, 2, np.arange(W), 40) * 1.6 - 0.4, 0, 1)
        for x in range(W):                                                                        # the crack across the ground
            y, w = self.crack[x], self.cw[x]
            if w < -0.35:
                continue
            p.line([(x, y - w - 1), (x, y + w + 1)], "#6a2014", 0.55)
            if w > 0:
                v = crawl[x]
                p.line([(x, y - w), (x, y + w)], [235 + 20 * v, 70 + 130 * v, 20 + 60 * v], 0.95)
        f = sin(t)                                                                                 # the drake on the shoulder, tail swaying
        col = "#120a10"
        x, y = 350, 40
        p.poly([(x - 8, y + 3), (x - 6, y - 4), (x, y - 7), (x + 6, y - 3), (x + 8, y + 4)], col, 0, 0.3)
        p.line([(x - 4, y - 4), (x - 9, y - 12), (x - 14 , y - 13 + f)], col, 0, 0.3, 2)
        p.poly([(x - 13, y - 15 + f), (x - 21, y - 11 + f), (x - 13, y - 11 + f)], col, 0, 0.3)
        p.line([(x + 7, y + 2), (x + 15, y + 5), (x + 22 + 2 * f, y + 1 - 3 * f)], col, 0, 0.3, 2)
        p.poly([(x - 2, y - 5), (x + 5, y - 20 - 2 * f), (x + 14, y - 14 - 2 * f), (x + 17, y - 5 - f), (x + 9, y - 6), (x + 5, y - 2)], "#1e1018", 0, 0.3)
        p.line([(x - 2, y - 5), (x + 5, y - 20 - 2 * f), (x + 14, y - 14 - 2 * f), (x + 17, y - 5 - f)], "#ff8a4a", 0.6, 0.3)
        p.line([(x - 8, y + 2), (x - 6, y - 4), (x - 10, y - 12), (x - 20, y - 12 + f)], "#ff8a4a", 0.6, 0.3)
        p.dot(x - 15, y - 13 + f, "#ffe060", 1)

    def lights(self, t):
        out = [(288, 18, 130, 40, self.LAVA, 1.0 * self.pulse(t), 0.20)]
        out += [(x, 48, 66, 34, self.LAVA, 1.1 * self.pulse(t, k * 0.3), 0.10) for k, x in enumerate((282, 326, 236))]
        return out + [(x, 67, 90, 34, self.LAVA, 1.0 * self.pulse(t, x * 0.0031), 0.05) for x in range(36, W, 72)]

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 127, "#a85038", 50, 9, 0.38, 36)
        return rgb

    def post(self, d, t):
        sparks(d, 288, 17, t, 16, 14, 24, ["#fff4b0", "#ffb040", "#ff6a20"], 0.1, 2)
        for k in range(16):
            sparks(d, 18 + k * 36, 64, t, 3, 30, 60, ["#ffe080", "#ff9a30", "#e04a18", "#7a2414"], k * 0.137)


# ------------------------------------------------------------------------------------------------ 11
class AstralRift(Scene):
    """The sky torn open: the rift pulses and pours light over broken ground, islands bob, stars fall into it."""
    amb = (0.42, 0.40, 0.66)
    R = (288, 26)

    def build(self, p):
        r = self.rng
        self.add_stars(110, 50)
        terrain(p, peaks(131, 56, [(30, 34, 50), (120, 28, 60), (214, 40, 40), (366, 38, 44), (462, 26, 64), (550, 36, 44)], 4), "#1e1a44", "#483c80", 0.5, 131, 1, haze=("#6a4cb0", 0.5))
        terrain(p, ridge(136, G, (28, 2)), "#1e1a36", "#5c5090", 1, 137, tex=(80, 3), slope=0, rim="#9a84e0")
        self.isles = ((92, 24, 40, 0.0), (186, 36, 24, 0.4), (394, 35, 26, 0.7), (482, 22, 42, 0.25), (20, 42, 16, 0.6), (556, 44, 14, 0.1))
        self.cracks = []
        for k in range(9):                                                                         # cracks running from under the rift
            x, y = 288 + (k - 4) * 14, G + 1
            pts = [(x, y)]
            for j in range(4):
                x += (k - 4) * r.uniform(5, 13) + r.uniform(-3, 3); y += r.uniform(1.6, 3.4)
                pts.append((x, y))
            self.cracks.append(pts)
        for x, h in ((150, 14), (160, 20), (424, 18), (436, 12), (62, 10), (520, 13)):               # crystals
            p.poly([(x - 3, G + 1), (x - 2, G - h * 0.7), (x + 1, G - h), (x + 3, G - h * 0.6), (x + 3, G + 1)], "#5a48c0", 0.35)
            p.line([(x + 1, G - h), (x, G - h * 0.5), (x, G)], "#a0f8f0", 0.8)

    def pulse(self, t):
        return 0.85 + 0.15 * sin(t) + 0.06 * sin(t * 3)

    def field(self, t):
        """Signed 'inside' of the tear: a ragged vertical split, widest in the middle."""
        x, y = self.R
        v = (V.Y - y) / 30
        mid = x + 7 * dsin(v * 3.1) + 3 * dsin(v * 7 + 1)
        wid = 11 * np.sqrt(np.clip(1 - v * v, 0, 1)) * (0.9 + 0.1 * sin(t)) + 1.4 * dsin(V.Y * 0.55 + TAU * t) * np.clip(1 - v * v, 0, 1)
        return wid - np.abs(V.X - mid), mid, np.abs(v) < 1

    def sky(self, t):
        rgb = self.grad("#0a0820", "#171244", "#2e2272", "#5a3a9c", bottom=56)
        n = flow(132, t, 30, 8, 7, 16, 4)[..., None]
        m = flow(140, t, -26, 5, 6, 18, 4)[..., None]
        rgb = rgb + arr("#7a30c0") * smooth(0.48, 0.82, n) * 0.7 + arr("#1a90b0") * smooth(0.52, 0.85, m) * 0.6      # nebulae
        rgb = self.star_field(rgb, t)
        x, y = self.R
        dx, dy = V.X - x, (V.Y - y) * 1.35                                                             # arms winding into the tear
        rr = dhyp(dx, dy) + 1
        a = datan2(dy, dx)
        arm = np.clip(dsin(a * 3 + dlog(rr) * 5 + TAU * t), 0, 1) ** 2 * dexp(-rr / 62)
        rgb = rgb + (arr("#b068ff") * arm[..., None]) * 0.95
        f, mid, ok = self.field(t)
        edge = dexp(-np.clip(-f, 0, 99) / 7) * ok
        rgb = rgb + arr("#8a50ff") * edge[..., None] * 0.9 * self.pulse(t)
        inside = (f > 0) & ok
        k = np.clip(f / 11, 0, 1)[..., None]
        w = flow(141, t, 0, -40, 60, 8, 3)[..., None]
        core = arr("#38d8e0") * (1 - k) + arr("#f4ffff") * k
        core = core * (0.72 + 0.5 * w)
        rgb = np.where(inside[..., None], core, rgb)
        rim = (np.abs(f) < 1.1) & ok
        return np.where(rim[..., None], arr("#d8b0ff"), rgb)

    def dyn(self, p, t):
        for x, y, w, ph in self.isles:                                                                # floating islands
            y = y + 2.2 * sin(t + ph)
            s = -1 if x > 288 else 1
            p.poly([(x - w / 2, y), (x + w / 2, y), (x + w * 0.3, y + w * 0.18), (x + w * 0.1, y + w * 0.42), (x - w * 0.08, y + w * 0.3), (x - w * 0.34, y + w * 0.16)], "#342c60", 0, 0.8)
            p.poly([(x + s * w / 2, y), (x + s * w * 0.3, y + w * 0.18), (x + s * w * 0.1, y + w * 0.36), (x + s * w * 0.12, y)], "#6a5ab0", 0, 0.8)
            p.line([(x - w / 2, y), (x + w / 2, y)], "#b8a4f0", 0, 0.8)
            if w > 30:                                                                                  # a broken arch on the big ones
                for q in (-9, 7):
                    p.rect(x + q, y - 11, x + q + 3, y - 1, "#7a6cb8", 0, 0.8); p.line([(x + q + (3 if s > 0 else 0), y - 11), (x + q + (3 if s > 0 else 0), y - 1)], "#d0c0ff", 0, 0.8)
                p.rect(x - 11, y - 14, x + (12 if s > 0 else 3), y - 12, "#8a7cc8", 0, 0.8)
            else:
                p.poly([(x - 2, y - 1), (x, y - 7), (x + 2, y - 1)], "#50e8e0", 0.8, 0.8)
            for k in range(3):                                                                          # crumbs under it
                p.dot(x - 5 + k * 5, y + w * 0.45 + 3 + 2 * sin(t + ph + k * 0.3), "#8a7cd0", 0, 0.8)
        b = self.pulse(t)
        for k, pts in enumerate(self.cracks):
            q = 0.6 + 0.4 * sin(t * 2 - k * 0.2)
            p.line(pts, [120 + 100 * q, 90 + 130 * q, 255], 0.6 + 0.4 * q)
        p.ell(262, G, 314, G + 4, [90 * b, 200 * b, 225 * b], 0.7)
        p.ell(270, G + 1, 306, G + 3, [200 * b, 250 * b, 255 * b], 1)

    def lights(self, t):
        b = self.pulse(t)
        return [(288, 34, 250, 64, (0.62, 0.45, 1.0), 1.35 * b, 0.05), (288, 50, 110, 44, (0.35, 0.95, 1.0), 1.25 * b, 0.10)] + \
               [(x, G - 6, 32, 24, (0.5, 0.7, 1.0), 0.6 + 0.2 * sin(t + x * 0.01), 0.04) for x in (156, 430, 62, 520)]

    def air(self, rgb, L, t):
        q = np.clip(1 - np.abs(V.X - 288) / (7 + np.clip(V.Y - 30, 0, 40) * 0.8), 0, 1) * smooth(38, 58, V.Y) * (V.Y < G + 3)
        rgb = rgb + arr("#60e0f0") * (q * 0.42 * self.pulse(t))[..., None]                               # light pouring down
        return mist(rgb, L, t, 134, "#8a70d8", 58, 7, 0.42, 44)

    def post(self, d, t):
        x0, y0 = self.R
        for k in range(26):                                                                              # stars falling into the tear
            q = (t + k * 0.618) % 1
            r = 8 + (1 - q) ** 1.6 * (60 + (k * 31) % 70)
            a = k * 2.4 + q * q * 3
            x, y = x0 + r * math.cos(a), y0 + r * math.sin(a) * 0.5
            if 0 <= y < G - 2 and q > 0.08:
                d.point((x, y), fill=(255, 255, 255) if q > 0.6 else (190, 160, 255))
        if 0.12 < t % 1 < 0.20 or 0.62 < t % 1 < 0.70:                                                     # an arc earthing on an island
            left = t % 1 < 0.4
            tx, ty = (108, 24) if left else (466, 22)
            pts = [(x0 + (tx - x0) * k / 9, y0 + (ty - y0) * k / 9 + (0 if k in (0, 9) else ((k * 37 + int(t * 48)) % 7) - 3)) for k in range(1, 10)]
            d.line(pts, fill=(170, 250, 250))
        for k in range(12):                                                                               # motes lifting off the ground
            q = (t + k * 0.41) % 1
            d.point((int(k * 48 + 20 + 3 * sin(q + k * 0.2)), int(G + 4 - q * 30)), fill=(140, 240, 240) if q < 0.6 else (120, 96, 210))


# ------------------------------------------------------------------------------------------------ dungeons
class TrollCave(Scene):
    """The Troll Cave (a dungeon, off the Troll Hills): heaped rock round a cook fire, lanterns on chains, what the trolls
    dug up, bones, glowing mushrooms, a passage going down with something blinking in it."""
    amb = (0.30, 0.29, 0.38)
    LAMPS = (52, 178, 398, 524)
    FIRE_X = 288
    SHROOMS = ((226, 47), (346, 40), (14, 50), (560, 44), (446, 33), (134, 30), (268, -14), (304, -34))

    def build(self, p):
        r = self.rng
        self.stones(p, r)
        for x, n in ((22, 10), (92, 15), (112, 8), (150, 19), (214, 12), (238, 24), (262, 9), (318, 13), (342, 22), (366, 9), (432, 18), (456, 10), (492, 14), (556, 17)):
            top = min(0, V.top)
            w = n * 0.24
            p.poly([(x - w - 1, top), (x + w + 1, top), (x + 0.4, top + n)], "#2e2628", 0, 0.7)
            p.poly([(x - w - 1, top), (x + w * 0.2, top), (x + 0.2, top + n)], "#54464a", 0, 0.7)
            p.line([(x - w, top), (x, top + n - 1)], "#7e6c66", 0, 0.7)
        # the passage down, its mouth ringed with propped timber
        p.ell(262, 16, 314, 90, "#17121a", 0, 0.45); p.ell(266, 22, 310, 90, "#0e0a10", 0, 0.3)
        for x0, x1 in ((258, 263), (318, 313)):
            p.line([(x0, G), (x1, 19)], "#4a3220", 0, 1, 4); p.line([(x0 - 1, G), (x1 - 1, 19)], "#8a5e38")
        p.line([(254, 18), (322, 16)], "#4a3220", 0, 1, 4); p.line([(254, 16), (322, 14)], "#94683e")
        terrain(p, ridge(141, G, (22, 1.4)), "#2e2628", "#7a6a5c", 1, 142, tex=(80, 3), slope=0, rim="#9a8670")
        for _ in range(70):
            x, y = r.randint(0, W), r.randint(G + 2, H - 2); p.rect(x, y, x + r.randint(0, 3), y + 1, r.choice(["#8e7c6a", "#4a3e3c", "#a89480"]))
        for x, n in ((116, 25), (440, 28), (6, 14)):                                         # what they dug up
            self.heap(p, r, x, n)
        for x, y, w, h in ((206, G, 18, 11), (372, G, 22, 13), (498, G, 16, 9), (64, G, 20, 12), (332, G + 1, 10, 6)):
            boulder(p, x, y, w, h, "#3a3234", "#776a64", "#b0a090")
        # leaning tools, a barrel, a troll's furs, a giant ribcage
        p.line([(150, G), (158, 40)], "#6e4a2c", 0, 1, 2); p.line([(148, 43), (156, 39), (166, 42)], "#b0b8c4", 0, 1, 2)
        p.line([(410, G), (404, 42)], "#6e4a2c", 0, 1, 2); p.poly([(398, 38), (410, 38), (409, 45), (399, 45)], "#98a0ac")
        p.rect(168, 47, 181, G, "#5a3c26"); p.rect(168, 47, 171, G, "#8a6038"); p.rect(168, 50, 181, 51, "#9aa0a8"); p.rect(168, 56, 181, 57, "#9aa0a8")
        p.poly([(226, G + 1), (232, 55), (246, 54), (254, G + 1)], "#5a4030"); p.poly([(230, 58), (234, 55), (246, 54), (249, 57)], "#94704c")
        for k in range(5):
            x = 470 + k * 6
            p.line([(x, G + 1), (x + 1, 49 - (2 - abs(k - 2)) * 2), (x + 5, 45 - (2 - abs(k - 2)) * 2)], "#d8ccac", 0, 1, 1)
        p.line([(472, 47), (484, 42), (502, 46)], "#ece2c4", 0, 1, 2)
        for x in (190, 338, 420, 90, 538):                                                   # gnawed bones
            p.line([(x, 66), (x + 8, 64)], "#e4dabc"); p.dot(x - 1, 66, "#fff6dc"); p.dot(x + 9, 64, "#fff6dc")
        for a in range(-17, 18, 5):                                                          # hearth stones
            h = 5 - abs(a) // 7
            p.ell(self.FIRE_X + a - 3, G - h + 3, self.FIRE_X + a + 3, G + 4, "#4a4040"); p.ell(self.FIRE_X + a - 3, G - h + 3, self.FIRE_X + a + 1, G + 1, "#8a7a6e")
        for x, y in self.SHROOMS:                                                            # a ledge under each clump
            p.ell(x - 9, y, x + 9, y + 4, "#3c3634"); p.line([(x - 7, y + 1), (x + 6, y + 1)], "#7a8a4a")

    def stones(self, p, r):
        """Heaped rock: a stone round each point, its joints dark, its face turned to the nearest light."""
        pts = [(r.uniform(0, W), r.uniform(-60, G + 6), r.uniform(0.74, 1.12)) for _ in range(900)]
        d1, d2 = V.zeros()[..., 0] + 1e9, V.zeros()[..., 0] + 1e9
        cx, cy, tone = V.zeros()[..., 0], V.zeros()[..., 0], V.zeros()[..., 0]
        for x, y, k in pts:
            if y < V.top - 16:
                continue
            dx, dy = (V.X - x + W / 2) % W - W / 2, V.Y - y
            q = dx * dx + dy * dy * 1.8
            near = q < d1
            d2 = np.where(near, d1, np.minimum(d2, q))
            d1 = np.where(near, q, d1)
            cx, cy, tone = np.where(near, dx, cx), np.where(near, dy, cy), np.where(near, k, tone)
        edge = np.clip((np.sqrt(d2) - np.sqrt(d1)) / 2.4, 0.3, 1)
        face = V.zeros()[..., 0] + 0.62
        for x, y, k in [(self.FIRE_X, 52, 1.0)] + [(x, 18, 0.6) for x in self.LAMPS]:
            dx, dy = (x - V.X + W / 2) % W - W / 2, y - V.Y
            far = np.sqrt(dx * dx + dy * dy) + 8
            face = face + np.clip((cx * dx / 9 + cy * dy / 7) / far, -1, 1) * k * np.clip(1.3 - far / 150, 0, 1)
        v = np.clip(edge * tone * np.clip(face, 0.2, 1.5) * (0.84 + 0.32 * noise(143, V.X, V.Y, 190, 2)), 0, 1.5)
        v = np.floor(v * 9 + 0.5) / 9
        moss = (noise(144, V.X, V.Y, 26, 11) > 0.66) & (cy < -1)
        rgb = np.where(moss[..., None], arr("#6a7a4c"), arr("#8c7e78")) * v[..., None]
        p.paste(V.Y < G + 3, rgb, 0, 0.95)

    def heap(self, p, r, x, n):
        for _ in range(n * 7):
            a = r.gauss(0, n * 0.36)
            y = G + 2 - r.uniform(0, max(0, 1 - abs(a) / n) * n * 0.5)
            col = r.choice(["#86684a", "#5e4a3c", "#5a6878", "#a07c50", "#7a5ea8"])
            p.rect(x + a, y - 1, x + a + 2, y, col); p.dot(x + a, y - 1, [min(255, v + 46) for v in c(col)])
        self.glints = getattr(self, "glints", []) + [(x + r.uniform(-n * 0.5, n * 0.5), G - r.uniform(1, n * 0.28)) for _ in range(4)]

    def lampat(self, k, t):
        a = 0.2 * sin(t + k * 0.3)
        return self.LAMPS[k] + 18 * math.sin(a), 18 * math.cos(a)

    def sky(self, t):
        return V.zeros() + arr("#141014")

    def dyn(self, p, t):
        top = min(0, V.top)
        for k in range(4):
            x, y = self.lampat(k, t)
            for j in range(int(top), int(y) - 3, 2):
                q = max(0, j) / max(1, y)
                p.dot(self.LAMPS[k] + (x - self.LAMPS[k]) * q, j, "#a08050" if j % 4 else "#6a5030")
            p.rect(x - 3, y - 3, x + 3, y + 5, "#4a3422"); p.rect(x - 2, y - 1, x + 2, y + 3, "#ffd478", 1); p.line([(x - 4, y + 5), (x + 4, y + 5)], "#8a6438")
        q = t % 1                                                                             # something in the passage
        if 0.18 < q < 0.72 and not 0.43 < q < 0.46:
            for x in (280, 296):
                p.rect(x - 1, 33, x + 1, 34, "#ffb43c", 1)
        for x, y in self.SHROOMS:
            g = 0.55 + 0.3 * sin(t + x * 0.07)
            for a, h, w in ((-5, 3, 2), (0, 6, 3), (5, 4, 2)):
                p.line([(x + a, y), (x + a, y - h)], "#b8c8b0", 0.2); p.poly([(x + a - w, y - h), (x + a - 1, y - h - 2), (x + a + 1, y - h - 2), (x + a + w, y - h)], "#5ae0c0", g)
        x = self.FIRE_X
        for a in (-10, -4, 5, 11):                                                            # logs, fire, the pot over it
            p.line([(x + a, G + 1), (x + a * 0.3, G - 6)], "#3a261a", 0, 1, 2)
        for k, (a, s) in enumerate(((-9, 1.0), (-4, 1.5), (1, 1.9), (6, 1.4), (10, 0.9))):
            flame(p, x + a, G, t, k * 0.37, s)
        p.line([(x - 17, G + 2), (x, 27)], "#4a3220", 0, 1, 2); p.line([(x + 17, G + 2), (x, 27)], "#6a4a2c", 0, 1, 2)
        p.line([(x, 27), (x, 35)], "#8a8a94")
        p.ell(x - 9, 34, x + 9, 47, "#262226"); p.line([(x - 7, 38), (x - 7, 43)], "#564c50"); p.line([(x - 6, 43), (x - 3, 45)], "#564c50"); p.rect(x - 10, 34, x + 10, 36, "#4e464c"); p.line([(x - 8, 33), (x + 8, 33)], "#7a9a4a")
        b = (t * 4) % 1
        p.dot(x - 4 + 7 * (int(t * 4) % 2), 32 - (1 if b < 0.5 else 0), "#b0d070")

    def lights(self, t):
        out = [(self.FIRE_X, 50, 190, 74, (1.0, 0.58, 0.27), 1.9 * flick(t), 0.16)]
        for k in range(4):
            x, y = self.lampat(k, t)
            out.append((x, y + 12, 100, 72, (1.0, 0.72, 0.40), 1.5 * flick(t, 0.2 + k * 0.31), 0.12))
        for k, (x, y) in enumerate(self.SHROOMS):
            out.append((x, y - 4, 30, 22, (0.25, 0.95, 0.78), 0.6 + 0.25 * sin(t + x * 0.07), 0.06))
        return out

    def air(self, rgb, L, t):
        rgb = mist(rgb, L, t, 145, "#8a7a70", 63, 6, 0.28, 30)
        dx = V.X - self.FIRE_X - 5 * dsin(TAU * (V.Y / 40 + t))                                # steam and smoke going up
        k = np.clip(1 - np.abs(dx) / (5 + np.clip(32 - V.Y, 0, 90) * 0.28), 0, 1) * smooth(33, 26, V.Y) * (0.35 + 0.65 * flow(146, t, 0, -40, 40, 12, 2)) * 0.34
        return rgb * (1 - k[..., None]) + arr("#b8a898") * k[..., None]

    def post(self, d, t):
        sparks(d, self.FIRE_X, G - 14, t, 12, 26, 44, ["#fff0b0", "#ffb040", "#e8602a", "#7a3020"], 0.2)
        for k, (x, y) in enumerate(self.glints):                                              # a glint of ore in turn
            if abs(((t - k / len(self.glints)) % 1) - 0.5) < 0.04:
                d.line([x - 2, y, x + 2, y], fill=(255, 250, 220)); d.line([x, y - 2, x, y + 2], fill=(255, 250, 220))
        for k, x in enumerate((92, 238, 342, 492)):                                           # water dripping off the rock
            q = (t + k * 0.27) % 1
            if q < 0.35:
                d.point((x, int(16 + (G - 14) * (q / 0.35) ** 2)), fill=(150, 200, 220))
            elif q < 0.45:
                d.line([x - 2, G + 3, x + 2, G + 3], fill=(150, 200, 220))
        for k in range(14):                                                                   # dust in the light
            q = (t + k * 0.618) % 1
            if 0.1 < q < 0.9:
                d.point((int(self.LAMPS[k % 4] + ((k * 37) % 56) - 28 + 4 * sin(q + k * 0.1)) % W, int(24 + (k * 11) % 20 + 10 * q)), fill=(200, 160, 112))


AREAS = {
    "training_yard": TrainingYard, "town_outskirts": TownOutskirts, "forest_road": ForestRoad, "old_barrow": OldBarrow,
    "troll_hills": TrollHills, "wyvern_crags": WyvernCrags, "deep_quarry": DeepQuarry, "hollow_marsh": HollowMarsh,
    "frostreach": Frostreach, "drakes_spire": DrakesSpire, "astral_rift": AstralRift, "troll_cave": TrollCave,
}
# Where the Combat page's scene is centred (scene x): the area's landmark.
CENTRE = {"town_outskirts": 312, "old_barrow": 324, "hollow_marsh": 214}
TALL_CENTRE = {"town_outskirts": 314, "hollow_marsh": 194, "deep_quarry": 300}
