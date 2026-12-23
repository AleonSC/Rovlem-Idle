"""Cartography's world map (Art/Ui/world_map), painted from the grid in Core's WorldMap at 32 px a tile, and the points of
interest's own sprites (Art/Sites/<poi id>, 64x64: two tiles each way, centred on their tile). MapScene shows a site once
its tile is charted, so the map itself never gives one away (only the clearing, or a road to it). Combat's areas have a
landmark each on the map (worldareas.py).

Each pixel takes the terrain that weighs most around it, broken up by noise, so lands meet in rounded natural edges; a
tile's centre is always its own terrain. Then the ground, water, fields, coasts, river and roads, and last the sprites
(trees, peaks, houses), lit from the top left and sorted by their foot. Everything is seeded and uses only + - * / on
arrays (no numpy sin or exp), so every machine paints the same picture (Tools/ArtGen/check.py compares pixels).
"""
import math
import random

import numpy as np
from PIL import Image

P = 32  # px a tile
SITE = 64  # px of a site's sprite
LAND, WATER = "GAFPMCHXSTKZI", "WLU"  # river tiles (R) are grassland with the river drawn through


def home(c, r):
    """A tile by its place on Homeland (Core's WorldMap.Home)."""
    return 20 + c, 15 + r


# Every point of interest's tile, as in ContentDb.Skills.cs (the core tests compare them).
SITES = {
    "poi_trading_post": home(4, 12), "poi_abandoned_shack": home(7, 10), "poi_old_barn": home(12, 11),
    "poi_watchtower": home(12, 10), "poi_old_mill": home(15, 6), "poi_sturgeon_falls": home(14, 7),
    "poi_old_pits": home(7, 8), "poi_barrow": home(17, 9), "poi_marsh_shrine": home(4, 7), "poi_troll_cave": home(10, 5),
    "poi_hermit": home(3, 3), "poi_drowned_bell": home(0, 12), "poi_lake_cave": home(10, 7), "poi_star_heart": home(8, 2),
    "poi_summit": home(12, 2), "poi_stormwatch": home(18, 2)}

FALLS = (34.6, 22)  # where the river leaps the falls: swung west to pass by their tile


def rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def ctr(c, r, j=0, s=0):
    """A tile's centre in px, off by up to half of j (fixed per tile and s)."""
    return (c * P + 16 + (random.Random(c * 97 + r * 13 + s).random() - .5) * j,
            r * P + 16 + (random.Random(c * 31 + r * 71 + s).random() - .5) * j)


def dist(mask, n):
    """Rough distance (px, up to n) from every pixel to the nearest one in mask."""
    d = np.where(mask, 0, n + 1).astype(np.float32)
    for _ in range(n):
        p = np.pad(d, 1, mode="edge")
        a = np.minimum(np.minimum(p[:-2, 1:-1], p[2:, 1:-1]), np.minimum(p[1:-1, :-2], p[1:-1, 2:])) + 1
        b = np.minimum(np.minimum(p[:-2, :-2], p[:-2, 2:]), np.minimum(p[2:, :-2], p[2:, 2:])) + 1.414
        d = np.minimum(d, np.minimum(a, b))
    return d


def spline(pts, step=.5):
    pts = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = (np.array(p, float) for p in pts[i - 1:i + 3])
        n = max(2, int(np.hypot(*(p2 - p1)) / step))
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    return out


def stamp(mask, pts, r0, r1):
    """Draws a line into a mask, its half-width going from r0 to r1."""
    H, W = mask.shape
    for i, (x, y) in enumerate(pts):
        r = r0 + (r1 - r0) * i / len(pts)
        x0, x1, y0, y1 = int(x - r - 1), int(x + r + 2), int(y - r - 1), int(y + r + 2)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
        yy_, xx_ = np.mgrid[y0:y1, x0:x1]
        mask[y0:y1, x0:x1] |= (xx_ - x) ** 2 + (yy_ - y) ** 2 <= r * r


def meander(cells, j, s=0):
    """Through the tiles, with a bend between each pair."""
    pts = [ctr(*cells[0], j, s)]
    for i in range(1, len(cells)):
        a, b_ = np.array(pts[-1]), np.array(ctr(*cells[i], j, s))
        d = b_ - a
        n = np.array([-d[1], d[0]]) / (np.hypot(*d) + .01)
        pts += [tuple((a + b_) / 2 + n * (5 if i % 2 else -5) * (j / 12)), tuple(b_)]
    return pts


# ---- sprites (lit from the top left) ----
def grid_(w, h): return np.zeros((h, w, 4), np.float32)


def dot(a, x, y, c):
    if 0 <= x < a.shape[1] and 0 <= y < a.shape[0]:
        a[y, x, :3] = rgb(c); a[y, x, 3] = 255


def ascii_(art, key):
    a = grid_(max(len(l) for l in art), len(art))
    for y, l in enumerate(art):
        for x, ch in enumerate(l):
            if ch in key: dot(a, x, y, key[ch])
    return a


def leafy(rs, ramp):
    r = rs.choice((3.6, 4.2, 4.8)); n = 11
    a = grid_(n, 13)
    blobs = [(5, 5, r)] + [(5 + rs.uniform(-2, 2), 5 + rs.uniform(-1.6, 1.6), r * .72) for _ in range(3)]
    for y in range(n):
        for x in range(n):
            if any((x - bx) ** 2 + (y - by) ** 2 <= br * br for bx, by, br in blobs):
                v = (x - 5) * .55 + (y - 5) * .85 + rs.uniform(-1.6, 1.6)
                dot(a, x, y, ramp[0 if v > 2.6 else 1 if v > .4 else 2 if v > -2.4 else 3])
    for y in (10, 11): dot(a, 5, y, "#4a3424") if a[y, 5, 3] == 0 else None
    return a


def pine(rs, ramp, snow=False):
    h = rs.choice((11, 12, 14)); a = grid_(9, h + 2)
    for y in range(h):
        tier = (y % 4) / 4
        w = min(4, int(y / h * 3.6 + tier * 1.3))
        for x in range(4 - w, 5 + w):
            k = 0 if x > 4 + w * .3 else 1 if x > 4 - w * .4 else 2
            if y % 4 == 3 and k: k -= 1
            c = ramp[k]
            if snow and y % 4 < 2 and x <= 4 + w * .2: c = "#eef4f8"
            dot(a, x, y, c)
    dot(a, 4, h, "#4a3424"); dot(a, 4, h + 1, "#38271b")
    return a


def peak(rs, big):
    h = rs.randint(17, 23) if big else rs.randint(10, 14)
    w = int(h * 1.05); a = grid_(2 * w + 1, h + 1)
    lft, rgt = [0.0], [0.0]
    for y in range(h): lft.append(min(w, lft[-1] + rs.uniform(.55, 1.5))); rgt.append(min(w, rgt[-1] + rs.uniform(.55, 1.5)))
    ridge = 0.0
    snowl = h * rs.uniform(.42, .55)
    for y in range(h + 1):
        ridge += rs.uniform(-.75, .8)
        for x in range(int(w - lft[y]), int(w + rgt[y]) + 1):
            d = x - w - ridge
            left = d < 0
            spur = (abs(d) * 1.15 + y * .5 + rs.uniform(0, 1.2)) % 7 < 1.7 and y > 3
            sl = snowl + math.sin(x * 1.3) * 2 + (0 if left else -1)
            if y < sl: c = ("#ffffff" if not spur else "#dfe8ef") if left else ("#b4c5d5" if not spur else "#98acc0")
            else: c = ("#978d83" if not spur else "#7b7168") if left else ("#5f564f" if not spur else "#4b433e")
            dot(a, x, y, c)
    return a


def hill(rs, ramp):
    w, h = rs.randint(7, 11), rs.randint(6, 9); a = grid_(2 * w + 1, h + 1)
    for y in range(h + 1):
        for x in range(2 * w + 1):
            e = ((x - w) / w) ** 2 + ((h - y) / h) ** 2
            if e <= 1:
                v = (x - w) / w * .9 + (y / h - .45) * .5 + rs.uniform(-.13, .13)
                k = 0 if v > .55 else 1 if v > .2 else 2 if v > -.3 else 3
                if e > .86 and x > w: k = 0
                dot(a, x, y, ramp[k])
    return a


def house(w, wall, roof, dark, thatch=False, lit_=False):
    h = 4; rh = 4; a = grid_(w, rh + h)
    for y in range(rh):
        for x in range(w):
            if x < (rh - 1 - y) // 2 or x >= w - (rh - 1 - y) // 2: continue
            dot(a, x, y, roof if (y + (x if thatch else 0)) % 2 == 0 else dark)
    for x in range(w): dot(a, x, 0, roof) if a[0, x, 3] else None
    for y in range(rh, rh + h):
        for x in range(w): dot(a, x, y, wall if x < w - 2 else "#a08a68")
    dot(a, w // 2, rh + h - 1, "#3b2a1d"); dot(a, w // 2, rh + h - 2, "#3b2a1d")
    dot(a, 1, rh + 1, "#ffd66e" if lit_ else "#4a3a2c")
    return a


def tower(h, w=7, c=("#c2bcae", "#9a9488", "#6c675e"), ruin=False, beacon=False):
    a = grid_(w + 2, h)
    for y in range(h):
        for x in range(1, w + 1):
            if ruin and y < 4 and (x > w * .55 - y): continue
            if y == 0 and x % 2 == 0 and not ruin: continue
            col = c[0] if x <= w * .35 else c[1] if x <= w * .7 else c[2]
            if (y % 4 == 3) and (x + y // 4) % 3: col = c[2] if x > 2 else c[1]
            dot(a, x, y, col)
    if not ruin:
        for x in range(w + 2): dot(a, x, 2, c[1] if x < w * .6 else c[2])
    for y in (6, h // 2 + 2): dot(a, w // 2 + 1, y, "#ffd66e" if beacon else "#2a221b"); dot(a, w // 2 + 1, y + 1, "#ffd66e" if beacon else "#2a221b")
    for y in (h - 1, h - 2, h - 3): dot(a, w // 2 + 1, y, "#241a14")
    return a




def stone(*rows):
    """A sprite from rows of STONE's letters."""
    return ascii_(rows, STONE)


STONE = {"l": "#c0baac", "m": "#97917f", "d": "#69645a", "k": "#17110d", "g": "#82a052", "G": "#b3cc78", "h": "#3f5b2f",
         "w": "#ffffff", "b": "#6a4a2e", "B": "#8d6640", "y": "#ffe28a", "p": "#c9b3ff", "r": "#b0402f", "c": "#d9d2bd", "f": "#cfe7ea"}


class Sprites:
    """The scattered things: a few variants of each."""

    def __init__(self):
        rs = random.Random(8)
        leaves = (("#23462a", "#2f5a32", "#417540", "#5d9350"), ("#28492a", "#365f33", "#4b7b41", "#6d9b52"),
                  ("#1f4030", "#2a5538", "#3a6f45", "#549058"))
        pines = (("#14301f", "#1d4029", "#2c5838"), ("#173424", "#22482f", "#356441"))
        self.leaf = [leafy(rs, r) for r in leaves for _ in range(5)]
        self.autumn = [leafy(rs, ("#6b4a24", "#8a6430", "#b0863c", "#cda650")) for _ in range(3)]
        self.pine = [pine(rs, r) for r in pines for _ in range(5)]
        self.snow_pine = [pine(rs, pines[0], True) for _ in range(4)]
        self.peak, self.small_peak = [peak(rs, True) for _ in range(14)], [peak(rs, False) for _ in range(10)]
        self.hill = [hill(rs, ("#5f6a3c", "#7c874d", "#99a361", "#b7bf79")) for _ in range(10)]
        self.copper = [hill(rs, ("#69472c", "#8a6240", "#b08455", "#cfa671")) for _ in range(8)]
        grey = {"l": "#b5b0a4", "m": "#8b867b", "d": "#5f5b54"}
        self.rock = [ascii_(a, grey) for a in ([" ll ", "llmd", "mmdd"], [" l ", "lmd", "mdd"], ["  ll  ", " llmm ", "llmmdd", "mmmddd"])]
        self.reed = ascii_(["b   b", "t b t", "t t t", " ttt "], {"b": "#7a5230", "t": "#9aa556"})
        self.dead = ascii_(["b   b ", " b b b", "  bb  ", "b b   ", " bb   ", "  b   ", "  b   "], {"b": "#4a4034"})
        self.crystal = ascii_(["  l  ", " lw  ", " lm l", "dlmdm", "dmmdm"], {"l": "#c9b3ff", "w": "#ffffff", "m": "#8f74dc", "d": "#5b4899"})
        self.palm = ascii_([" gg gg ", "gdgggdg", "g dtd g", "   t   ", "   t   ", "  t    "], {"g": "#5f9a4a", "d": "#3c6e34", "t": "#7a5736"})
        self.column = ascii_(["www", "lmd", "lmd", "lmd", "sss"], {"w": "#d6d2c2", "l": "#c2beae", "m": "#9d998b", "d": "#706d63", "s": "#cfe7ea"})
        self.sheep = ascii_(["ww ", "wwk"], {"w": "#efeade", "k": "#3a332c"})
        self.boat = stone("   b    ", "   bww  ", "   bwww ", "   bwwww", "   b    ", "BBBBBBBB", " bbbbbb ")


# Ground colours per terrain, dark to light.
GROUND = {
    "G": ("#557a3a", "#5f8641", "#698f48", "#74994f", "#80a457"),
    "F": ("#2f5630", "#355e34", "#3c6838", "#44713d", "#4e7b42"),
    "P": ("#1f3f28", "#24472c", "#294f30", "#305735", "#37603a"),
    "M": ("#47573a", "#506040", "#596946", "#63724a", "#6f7c50"),
    "C": ("#8a6640", "#997249", "#a77f52", "#b48c5c", "#c19b69"),
    "H": ("#74804a", "#808b52", "#8b965a", "#97a162", "#a5ad6c"),
    "X": ("#3a3150", "#423859", "#4a4063", "#54496f", "#5f547c"),
    "S": ("#bccbd8", "#ccd8e2", "#dbe4eb", "#e8eef2", "#f5f8fa"),
    "T": ("#8c7353", "#977d5a", "#a28762", "#ac916a", "#b69b73"),
    "K": ("#5d7c42", "#67874a", "#719151", "#7b9b58", "#86a55f"),
    "Z": ("#5b6a50", "#657458", "#6f7e60", "#7a8969", "#869473"),
    "I": ("#5d8044", "#698c4b", "#759752", "#81a25a", "#8dad63"),
    "A": ("#7f9148", "#8a9a4e", "#94a254", "#9eaa5a", "#a8b262")}
SEA = ("#132c45", "#15304a", "#18364f", "#1b3d59", "#204866", "#285876", "#346c8a", "#4682a0")  # deep .. shallow
LAKE = ("#205069", "#265c78", "#2e6a88", "#3b7d9a", "#589bb0")
SUNKEN = ("#2a6680", "#33748c", "#3f869b", "#5199aa", "#68adb8")
CROPS = (("#d8b654", "#c09a40", "v", 3), ("#7f9b45", "#6a8639", "u", 4), ("#8f6a44", "#7a5838", "v", 3),
         ("#e2c873", "#cfb05a", "u", 3), ("#93a950", "#7f9445", "v", 4), ("#a47f4e", "#6f8f42", "u", 4))  # ground, furrow, along, every


class World:
    """The map being painted: img (H x W x 3 floats), the terrain of each pixel, and where trees may not go."""

    def __init__(self, rows):
        from . import worldareas  # it draws with this module's helpers
        self.rows = rows
        self.R, self.C = len(rows), len(rows[0])
        self.H, self.W = self.R * P, self.C * P
        self.Y, self.X = np.mgrid[0:self.H, 0:self.W].astype(np.float32)
        self.img = np.zeros((self.H, self.W, 3), np.float32)
        self.blocked = np.zeros((self.H, self.W), bool)
        self.objs = []  # (foot y, x, sprite, throws a shadow)
        self.site_objs = {k: [] for k in SITES}
        self.rnd = random.Random(5)
        self.rand, self.rand2 = self.white(9), self.white(10)
        self.sprites = Sprites()
        self.terrain()
        self.water()
        self.ground()
        self.fields()
        self.marsh()
        self.high_land()
        self.coasts()
        self.river_and_roads()
        self.clearings()
        self.town()
        grown = len(self.objs)
        self.scatter_all()
        worldareas.place(self, grown)
        draw(sorted(self.objs, key=lambda o: o[0]), self.img)
        worldareas.sky(self)
        self.marsh_lights()

    # ---- helpers ----
    def tiles(self, ch):
        return [(c, r) for r in range(self.R) for c in range(self.C) if self.rows[r][c] == ch]

    def is_(self, chars):
        return np.isin(self.terr, list(chars))

    def white(self, seed):
        return np.random.default_rng(seed).random((self.H, self.W), np.float32)

    def noise(self, cell, seed):
        """Smooth value noise in 0..1."""
        g = np.random.default_rng(seed).random((int(self.H / cell) + 5, int(self.W / cell) + 5)).astype(np.float32)
        gx, gy = np.arange(self.W, dtype=np.float32) / cell + 1, np.arange(self.H, dtype=np.float32) / cell + 1
        x0, y0 = gx.astype(int), gy.astype(int)
        fx, fy = gx - x0, (gy - y0)[:, None]
        fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        a = g[:, x0] * (1 - fx) + g[:, x0 + 1] * fx  # across, then down
        return a[y0] * (1 - fy) + a[y0 + 1] * fy

    def fbm(self, cell, seed, octaves=3):
        t, amp, tot = 0, 1.0, 0
        for i in range(octaves):
            t = t + amp * self.noise(max(1.5, cell / 2 ** i), seed * 31 + i)
            tot += amp
            amp *= .5
        return t / tot

    def tone(self, mask, v, cols, dither=.06):
        """Fills a mask with a ramp of flat colours, picked by v (0..1), a little dithered between steps."""
        k = np.clip((v + (self.rand - .5) * dither) * len(cols), 0, len(cols) - 1).astype(int)
        self.img[mask] = np.array([rgb(c) for c in cols])[k][mask]

    def paint(self, mask, col):
        self.img[mask] = rgb(col)

    def around(self, chars):
        """How much of a terrain is around each pixel (1 at its tiles' centres), eased between tile centres."""
        m = np.pad(np.array([[1.0 if t in chars else 0.0 for t in row] for row in self.rows], np.float32), 1, mode="edge")
        gx, gy = (np.arange(self.W, dtype=np.float32) + .5) / P + .5, (np.arange(self.H, dtype=np.float32) + .5) / P + .5
        x0, y0 = gx.astype(int), gy.astype(int)
        fx, fy = gx - x0, (gy - y0)[:, None]
        a = m[:, x0] * (1 - fx) + m[:, x0 + 1] * fx
        return a[y0] * (1 - fy) + a[y0 + 1] * fy

    def pick(self, chars, amp):
        """The terrain that weighs most at each pixel, its edges broken up by noise."""
        best, out = np.full((self.H, self.W), -9, np.float32), np.full((self.H, self.W), chars[0])
        for i, ch in enumerate(chars):
            near = self.around("GR" if ch == "G" else ch)
            v = np.where(near > .02, near + (self.fbm(22, 40 + i, 4) - .5) * amp + (.14 if ch == "T" else 0), near - 8)
            better = v > best
            best, out = np.where(better, v, best), np.where(better, ch, out)
        return out

    def clear(self, x, y, r):
        """No trees here (nor just below, where their tops would reach in)."""
        self.blocked[max(0, int(y - r)):int(y + r + 7), max(0, int(x - r)):int(x + r)] = True

    # ---- the ground ----
    def terrain(self):
        own = np.array([list(row) for row in self.rows]).repeat(P, 0).repeat(P, 1)
        mid = (np.abs(self.X % P - 15.5) < 5) & (np.abs(self.Y % P - 15.5) < 5)  # a tile's centre is always its own
        land = self.around(LAND + "R") + (self.fbm(26, 1, 4) - .5) * .85 > .5
        land = np.where(mid, ~np.isin(own, list(WATER)), land)
        terr = np.where(land, self.pick(LAND, .9), self.pick(WATER, .7))
        self.terr = np.where(mid & (own != "R"), own, terr)
        self.land = self.is_(LAND)
        self.sea = self.is_("W")
        self.to_land, self.to_water = dist(self.land, 60), dist(~self.land, 26)
        self.to_sea = dist(self.is_("WU"), 14)

    def water(self):
        img, to_land, swell = self.img, self.to_land, self.fbm(60, 3, 3)
        self.tone(self.sea, 1 - np.clip((to_land + (swell - .5) * 26) / 58, 0, 1), SEA, .035)
        # Short swell lines, thinning out to sea: 1 on a wave's crest (every 9 px), falling off either side.
        t = ((self.Y + self.noise(18, 5) * 14) / 9) % 1 - .25
        t = t - (t > .5)
        self.ripple = rip = 1 - 19.7 * t * t
        img[self.sea & (rip > .93) & (self.noise(14, 6) > .66) & (to_land > 9)] += np.array([10, 16, 20])
        for d, seed, a in ((4.5, 7, .75), (9, 8, .45)):  # surf lines that follow the coast
            m = self.sea & (np.abs(to_land - d - (self.noise(16, seed) - .5) * 3) < .7) & (self.noise(9, seed + 20) > .36)
            img[m] = img[m] * (1 - a) + rgb("#b8dbe4") * a
        self.paint(self.sea & (to_land <= 1.5), "#d5ebee")
        sunk, lake = self.is_("U"), self.is_("L")
        self.tone(sunk, self.fbm(10, 11), SUNKEN, .1)
        self.paint(sunk & (to_land <= 1.5), "#d5ebee")
        self.tone(lake, 1 - np.clip((to_land + (swell - .5) * 6) / 20, 0, 1), LAKE, .05)
        img[lake & (rip > .9) & (self.noise(10, 6) > .6)] += np.array([26, 34, 36])
        self.paint(lake & (to_land <= 1.5), "#8ec3cc")

    def ground(self):
        relief = self.fbm(38, 12, 4)
        lit = np.clip(.5 + (np.roll(relief, (-3, -3), (0, 1)) - np.roll(relief, (3, 3), (0, 1))) * 3.2, 0, 1)
        mottle = .55 * lit + .45 * self.fbm(9, 13, 2)
        for ch, ramp in GROUND.items():
            self.tone(self.terr == ch, mottle, ramp, .16)
        # Fray the borders between lands: near one, some pixels take the colour a few steps away.
        ox, oy = (self.white(21) * 9).astype(int) - 4, (self.white(22) * 9).astype(int) - 4
        yy, xx = np.clip(self.Y.astype(int) + oy, 0, self.H - 1), np.clip(self.X.astype(int) + ox, 0, self.W - 1)
        there = self.terr[yy, xx]
        swap = self.land & self.land[yy, xx] & (there != self.terr) & (self.rand < .5) & (self.terr != "T") & (there != "T")
        self.img = np.where(swap[..., None], self.img[yy, xx], self.img)
        # Grass blades and flowers.
        grass = self.is_("GKI")
        blade = grass & (self.rand2 > .955)
        self.paint(blade, "#8fb463")
        self.paint(np.roll(blade, 1, 0) & grass, "#567a3a")
        flower, kind = self.is_("G") & (self.noise(20, 30) > .72) & (self.rand2 < .02), (self.white(31) * 3).astype(int)
        for i, col in enumerate(("#f0e6b8", "#e9c95a", "#d98a9c")):
            self.paint(flower & (kind == i), col)

    def fields(self):
        """Farmland: a crooked patchwork of crops with hedges between."""
        farm = self.is_("A")
        wx, wy = self.X + (self.noise(50, 33) - .5) * 22, self.Y + (self.noise(50, 34) - .5) * 22
        u, v = wx * .96 + wy * .28, wy * .96 - wx * .28
        col = (u // 21).astype(int)
        v = v + np.random.default_rng(3).integers(0, 14, 400)[col % 400]
        crop = np.random.default_rng(4).integers(0, 6, (400, 400))[col % 400, (v // 16).astype(int) % 400]
        du, dv = u % 21, v % 16
        for i, (soil, furrow, along, every) in enumerate(CROPS):
            m = farm & (crop == i)
            self.paint(m, soil)
            self.paint(m & ((dv if along == "v" else du) // 1 % every < 1), furrow)
            self.img[m & (self.rand > .93)] *= 1.07
        hedge = farm & ((du < 1.6) | (dv < 1.6)) & (self.rand2 > .12)
        self.paint(hedge, "#4c6a34")
        self.paint(hedge & (self.rand > .6), "#628244")
        self.img[farm & np.roll(hedge, 1, 0) & ~hedge] *= .82

    def marsh(self):
        pool = self.fbm(13, 35, 3) + (self.noise(50, 36) - .5) * .16
        m = self.is_("M") & (self.to_water > 3)
        deep = m & (pool > .625)
        self.paint(m & (pool > .585), "#6f7a48")  # a wet edge, then the water
        self.paint(m & (pool > .6), "#2c4f50")
        self.paint(deep, "#355f63")
        self.paint(m & (pool > .67), "#417277")
        self.paint(deep & (self.ripple > .93) & (self.noise(9, 43) > .62), "#6d9a98")
        self.paint(deep & (self.rand2 > .985), "#7da052")  # lily pads
        self.blocked |= m & (pool > .59)

    def high_land(self):
        """Snow's blue drift lines, and the craters: a rim, a slope and a cracked, glowing floor."""
        self.paint(self.is_("S") & (np.abs(self.fbm(22, 37, 2) - .5) < .012), "#a9bdce")
        crater = self.is_("X")
        d = dist(~crater, 22)
        self.paint(crater & (d <= 4), "#a08a72")
        self.paint(crater & (d <= 4) & (self.rand > .6), "#bba58a")
        self.paint(crater & (d <= 1.5), "#6e5f56")
        self.paint(crater & (d > 4) & (d <= 8), "#2a2239")
        crack = crater & (d > 8) & (np.abs(self.fbm(13, 38, 2) - .5) < .018)
        self.paint(np.roll(crack, 1, 0) & crater & (d > 8), "#8a6fd0")
        self.paint(crack, "#d9c8ff")
        self.blocked |= crater

    def coasts(self):
        """Beaches on low land; cliffs where high land drops south into the sea; the lake's reedy shore."""
        low, high, wet, rand = self.is_("GAFMTKIC"), self.is_("HSPZX"), self.is_("WU"), self.rand
        width = 2.2 + self.noise(24, 39) * 4.5
        beach = low & (self.to_sea <= width)
        self.paint(beach, "#dcc88f")
        self.paint(beach & (rand > .8), "#e9d9a6")
        self.paint(beach & (self.to_sea <= 1.5), "#bda571")
        self.img[low & (self.to_sea > width) & (self.to_sea <= width + 1.2)] *= .84
        face = np.zeros_like(high)
        for k in range(1, 8):
            m = high & np.roll(wet, -k, 0)
            m[-8:] = False  # the roll wraps round
            self.paint(m & (k <= 5 + (self.rand2 > .5)), "#6b5d50" if k < 6 else "#94836f")
            if k < 7:
                face |= m
        self.paint(face & (self.noise(2.5, 41) > .6), "#54483e")
        self.paint(face & (self.noise(3, 42) > .72), "#86766a")
        self.paint(high & (self.to_sea <= 2) & ~face, "#8d8478")
        shore = self.is_("GAFMCHK") & (dist(self.is_("L"), 3) <= 2.4)
        self.paint(shore, "#bfae78")
        self.paint(shore & (rand > .66), "#7f8c4a")
        self.blocked |= self.land & (self.to_water <= 4)

    def river_and_roads(self):
        img, land, rand = self.img, self.land, self.rand
        self.river = river = np.zeros((self.H, self.W), bool)
        # From the Whitepeaks to the sea, through Homeland's river tiles, with a stream from the east and one from the west.
        main = [(35, 17), (35, 18), (35, 19), (35, 20), (35, 21), FALLS, (35, 23), (36, 23), (37, 24), (38, 24), (39, 24)]
        stamp(river, spline(meander(main, 12)), 1.6, 4.6)
        stamp(river, spline(meander([(37, 19), (36, 19), (35, 20)], 10)), 1.1, 2.0)
        stamp(river, spline(meander([(34, 21), FALLS], 8)), 1.1, 1.8)
        river &= land
        inside, near = dist(~river, 6), dist(river, 6)
        self.paint(land & ~river & (near <= 1.5) & ~self.is_("S"), "#8d8a55")
        self.paint(river, "#3f7fa6")
        self.paint(river & (inside > 2), "#5596ba")
        self.paint(river & (inside > 1) & (self.ripple > .8) & (self.rand2 > .35), "#a5d0dd")
        self.blocked |= near <= 5

        road = np.zeros((self.H, self.W), bool)
        town, s = home(9, 11), SITES
        for cells in ([town, (28, 26), (27, 26), (26, 26), (25, 26), s["poi_trading_post"]],
                      [(27, 26), s["poi_abandoned_shack"], (27, 24), s["poi_old_pits"]],
                      [town, (30, 26), s["poi_old_barn"], s["poi_watchtower"], (33, 24), (34, 24), (35, 24), (36, 24), s["poi_barrow"]],
                      [(33, 24), (33, 23), (34, 22), (34, 21), s["poi_old_mill"]]):
            stamp(road, spline(meander(cells, 9, 5)), 1.5, 1.5)
        road &= land & ~self.is_("T")
        bridge = road & (near <= 1.5)
        edge = dist(road, 4)
        img[land & (edge > 0) & (edge <= 1.2) & ~river] *= .85
        self.paint(road & ~river, "#b99a68")
        self.paint(road & (rand > .7) & ~river, "#a78857")
        self.paint(bridge, "#7a5433")
        self.paint(bridge & (self.X % 3 < 1), "#a87a4c")
        self.blocked |= edge <= 3

    # ---- places ----
    def site(self, poi, sprite, dx=0, dy=0, shadow=True):
        """A piece of a point of interest, (dx, dy) px from its tile's centre to the sprite's middle."""
        x, y = ctr(*SITES[poi])
        self.site_objs[poi].append((y + dy + sprite.shape[0] / 2, x + dx, sprite, shadow))

    def clearings(self):
        """Every point of interest: a clearing on the map, and its building or feature on its own sprite."""
        for poi, tile in SITES.items():
            x, y = ctr(*tile)
            self.clear(x, y, 9 if poi in ("poi_marsh_shrine", "poi_hermit") else 14 if poi == "poi_lake_cave" else 12)
        site = self.site
        site("poi_trading_post", house(15, "#d2b98c", "#4f7fa3", "#3c6585", lit_=True))
        site("poi_trading_post", stone("rcrcrc", "crcrcr", "b    b", "bBBBBb"), 12, 6)
        site("poi_trading_post", stone("BBB", "BbB", "BBB"), -12, 6)
        site("poi_abandoned_shack", house(10, "#8d7a5e", "#6b6150", "#564d40", True))
        site("poi_old_barn", house(14, "#a5493a", "#7d5a3a", "#684a2f"))
        site("poi_watchtower", tower(19, ruin=True))
        self.mill()
        self.falls()
        pit = ascii_([" BBBBB ", "BkkkkkB", "bkkkkkb", " bbbbb "], {"B": "#c49a66", "b": "#6e4d30", "k": "#17100c"})
        for i in range(3):
            site("poi_old_pits", pit, i * 9 - 9, 1 + 5 * (i % 2), False)
        x, y = ctr(*SITES["poi_barrow"])
        self.clear(x - 10, y - 12, 12)  # the mound stands on the north bank
        site("poi_barrow", stone("      GGGGGGG      ", "    GGGGGgggggh    ", "   GGGGgggggggghh  ", "  GGGgglllllggghh  ",
                                  " GGGgglkkkkklgghhh ", " GGgggmkkkkkdgghhhh", "GGggggmkkkkkdggghhh", "hhhhhhhkkkkkhhhhhhh"), -10, -12)
        site("poi_marsh_shrine", stone("  y  ", " lll ", "lmmmd", " l d ", " lyd ", " l d ", "lmmmd"))
        site("poi_troll_cave", stone("     lllm     ", "   llllmmmd   ", "  lllkkkkmmdd ", " lllkkkkkkmdd ", "lllkkykkykkmdd", "llmkkkkkkkkddd"))
        site("poi_hermit", house(9, "#8d6a48", "#b08f55", "#8f7140", True, True))
        site("poi_drowned_bell", tower(18, 7, ("#a9b8ae", "#82938c", "#5b6b67")))
        site("poi_lake_cave", stone("       llll       ", "     llllmmmd     ", "   llllmmmmmmdd   ", "  lllmmkkkkmmmdd  ",
                                     " lllmmkkkkkkmmddd ", "lllmmkkkkkkkkmmddd", "llmmmkkkppkkkmmddd"), 0, 1)
        site("poi_star_heart", stone("   w   ", "   p   ", " p w p ", "wpwwwpw", " p w p ", "   p   ", "   w   "), shadow=False)
        x, y = ctr(*SITES["poi_summit"])
        self.objs.append((y + 12, x, peak(random.Random(3), True), True))
        site("poi_summit", stone("  brrr", "  brrr", "  b   ", " lbm  ", "llmdd "), 1, -12, False)
        site("poi_stormwatch", tower(34, 9, beacon=True), 0, -12)

    def mill(self):
        """The Old Mill: a stone house on the bank, its wheel in the river."""
        x, y = ctr(*SITES["poi_old_mill"])
        bank = int(np.where(self.river[int(y)])[0].min()) - x
        wheel = grid_(11, 11)
        for yy in range(11):
            for xx in range(11):
                d2 = (xx - 5) ** 2 + (yy - 5) ** 2
                if 13 <= d2 <= 28:
                    dot(wheel, xx, yy, "#a5794a" if xx + yy < 10 else "#6f4d2d")
                elif d2 < 13 and (xx == 5 or yy == 5 or abs(xx - 5) == abs(yy - 5)):
                    dot(wheel, xx, yy, "#5a3e26")
        self.site("poi_old_mill", house(13, "#c9c2b0", "#8a6a48", "#6f5439", lit_=True), bank - 7, 3)
        self.site("poi_old_mill", wheel, bank + 2, 2.5, False)
        self.clear(x + bank - 5, y, 13)

    def falls(self):
        """Sturgeon Falls: white water where the river drops, beside its tile."""
        x, y = ctr(*SITES["poi_sturgeon_falls"])
        fy = int(ctr(*FALLS, 12)[1])
        x0, x1 = int(x), int(x) + SITE // 2
        band = self.river[fy - 4:fy + 3, x0:x1]
        foam = grid_(x1 - x0, 7)
        for yy, xx in zip(*np.where(band)):
            dot(foam, xx, yy, "#9cc9da" if yy in (2, 3) and xx % 2 else "#e8f5f8")
        self.site_objs["poi_sturgeon_falls"].append((fy + 3, (x0 + x1) / 2, foam, False))

    def town(self):
        """Houses round a square with a well, a chapel, two jetties and boats."""
        town, rnd, spr = self.is_("T"), self.rnd, self.sprites
        sx, sy = 29 * P + 14, 27 * P - 1
        square = (((self.X - sx) / 13) ** 2 + ((self.Y - sy) / 8) ** 2 < 1) & town
        self.paint(square, "#c6b48e")
        self.paint(square & ((self.X + self.Y * 2) % 5 < 1), "#a99570")
        taken = [(sx, sy + 3, 12)]
        self.objs.append((sy + 3, sx, stone(" rrr ", "rrrrr", "b   b", "lffml", "lmmmd"), True))

        def place(x, y, sprite, r):
            if all(abs(x - q[0]) > r + q[2] - 3 or abs(y - q[1]) > 9 for q in taken):
                taken.append((x, y, r))
                self.objs.append((y, x, sprite, True))

        chapel = np.concatenate([stone("     b     ", "    bbb    ", "     b     "), house(11, "#e8dfc8", "#4f6f8f", "#3d5874", lit_=True)])
        place(sx, 26 * P + 16, chapel, 8)
        roofs = (("#b5523a", "#93402d"), ("#c0643f", "#9c4e31"), ("#a54a3a", "#83392d"), ("#8a6a48", "#6f5439"))
        for _ in range(900):
            x, y = rnd.uniform(28 * P + 4, 31 * P - 4), rnd.uniform(26 * P + 9, 28 * P - 6)
            xi, yi = int(x), int(y)
            if town[yi, xi - 5:xi + 6].all() and town[yi - 6, xi] and self.to_sea[yi, xi] > 5:
                place(x, y, house(rnd.choice((8, 9, 10)), "#dcc79c", *rnd.choice(roofs), lit_=rnd.random() < .5), 5)
        self.blocked |= town
        for x in (28 * P + 20, 30 * P + 6):  # jetties
            wet = np.where(self.sea[:, x] & (np.arange(self.H) > 27 * P))[0]
            y = int(wet[0])
            self.img[y - 3:y + 15, x:x + 4] = rgb("#8d6640")
            self.img[y - 3:y + 15:3, x:x + 4] = rgb("#6a4a2e")
            self.img[y - 3:y + 15, x + 4] = rgb(SEA[0])
        for x, y in ((29 * P + 8, 28 * P + 26), (31 * P + 14, 28 * P + 14), (25 * P, 32 * P), (44 * P + 8, 31 * P), (12 * P, 12 * P), (52 * P, 14 * P)):
            self.objs.append((y, x, spr.boat, False))

    # ---- what grows and stands on it ----
    def scatter(self, lands, step, sprites, keep, margin=4, jitter=.45, shadow=True, where=None):
        """Sprites on a loose grid over some terrains, at least margin px from water."""
        rnd = self.rnd
        for gy in np.arange(step / 2, self.H, step):
            for gx in np.arange(step / 2, self.W, step):
                x, y = gx + rnd.uniform(-jitter, jitter) * step, gy + rnd.uniform(-jitter, jitter) * step
                xi, yi = int(min(max(x, 0), self.W - 1)), int(min(max(y, 0), self.H - 1))
                if self.terr[yi, xi] not in lands or self.blocked[yi, xi] or rnd.random() > keep:
                    continue
                if (self.land[yi, xi] and self.to_water[yi, xi] < margin) or (where is not None and not where[yi, xi]):
                    continue
                self.objs.append((y, x, rnd.choice(sprites), shadow))

    def scatter_all(self):
        s, rnd, scatter = self.sprites, self.rnd, self.scatter
        chain = self.fbm(80, 62, 2)  # past Homeland, mountain chains with snowfields and snowy pines between them
        homeland = (self.X >= 20 * P) & (self.X < 40 * P) & (self.Y >= 15 * P) & (self.Y < 30 * P)
        clump, glade = self.noise(44, 60), self.noise(30, 61)
        scatter("S", 21, s.peak, .95, 9, .32, where=(chain < .6) | homeland)
        scatter("S", 14, s.small_peak, .45, 7, where=(chain < .68) | homeland)
        scatter("S", 9, s.snow_pine, .6, 5, where=np.where(homeland, clump > .6, (chain > .66) & (clump > .42)))
        scatter("H", 17, s.hill, .72, 7)
        scatter("H", 13, s.rock, .3)
        scatter("H", 14, s.pine, .5, where=clump > .62)
        scatter("C", 15, s.copper, .8, 6)
        scatter("C", 12, s.rock, .3)
        scatter("F", 7.4, s.leaf * 3 + s.autumn, .95, 5, where=glade < .8)
        scatter("P", 6.8, s.pine, .96, 5, where=glade < .84)
        scatter("G", 9, s.leaf, .75, 6, where=clump > .7)
        scatter("G", 26, s.leaf + s.rock, .5, 6)
        scatter("G", 40, [s.sheep], .35, 8, shadow=False)
        scatter("M", 12, [s.reed], .55, shadow=False)
        scatter("M", 24, [s.dead] + s.leaf[:2], .6)
        scatter("KI", 15, s.leaf[:4] + s.rock, .5, 5)
        scatter("Z", 15, s.rock, .7)
        scatter("W", 120, s.rock, .8, 0, shadow=False, where=(self.to_land > 7) & (self.to_land < 26))
        sites = set(SITES.values())
        put = lambda c, r, x, y, sprite, shadow=True: self.objs.append((r * P + y, c * P + x, sprite, shadow))
        for c, r in self.tiles("X"):
            if (c, r) not in sites:
                put(c, r, rnd.randint(8, 24), rnd.randint(12, 26), s.crystal)
        for c, r in self.tiles("I"):
            put(c, r, rnd.randint(10, 22), rnd.randint(14, 24), s.palm)
        for c, r in self.tiles("U"):  # drowned ruins
            for _ in range(0 if (c, r) in sites else 4):
                put(c, r, rnd.randint(5, 27), rnd.randint(8, 28), s.column, False)
        for c, r in self.tiles("A"):  # farmsteads
            if (c, r) not in sites and (c * 7 + r * 5) % 4 == 0 and self.to_water[r * P + 16, c * P + 16] > 7:
                put(c, r, 16, 20, house(10, "#dcc79c", "#c9a24e", "#a98438", True))
        mine = ascii_([" BBBBBBB ", "BBkkkkkBB", "BkkkkkkkB", "BkkkkkkkB"], {"B": "#8d6640", "k": "#17100c"})
        for c, r in self.tiles("C")[::2]:
            if (c, r) not in sites:
                put(c, r, 17, 24, mine, False)

    def marsh_lights(self):
        for c, r in self.tiles("M")[::5]:
            x, y = c * P + self.rnd.randint(6, 26), r * P + self.rnd.randint(6, 26)
            glow = self.img[y - 1:y + 2, x - 1:x + 2]
            glow[:] = glow * .5 + rgb("#ffe28a") * .5
            self.img[y, x] = rgb("#fff6cf")

    # ---- the pictures ----
    def map(self):
        return Image.fromarray(np.clip(self.img, 0, 255).astype(np.uint8)).convert("RGBA")

    def sites(self):
        """Each point of interest's sprite: SITE px square, its tile in the middle."""
        out = {}
        for poi, objs in self.site_objs.items():
            x, y = ctr(*SITES[poi])
            img, alpha = np.zeros((SITE, SITE, 3), np.float32), np.zeros((SITE, SITE), np.float32)
            draw(sorted(objs, key=lambda o: o[0]), img, int(x) - SITE // 2, int(y) - SITE // 2, alpha)
            out[poi] = Image.fromarray(np.dstack([img, alpha]).astype(np.uint8), "RGBA")
        return out


def draw(objs, img, ox=0, oy=0, alpha=None):
    """Draws sprites, each with a soft shadow to its lower right, on a picture whose corner is (ox, oy). On a clear one
    (alpha given) the shadow is see-through black."""
    H, W = img.shape[:2]
    for y, x, a, shadow in objs:
        x, y = x - ox, y - oy
        h, w = a.shape[:2]
        if shadow:
            sw, sh = max(3, w * .55), max(2, h * .16)
            X0, X1, Y0, Y1 = max(0, int(x - sw)), min(W, int(x + sw * 1.6) + 1), max(0, int(y - sh - 1)), min(H, int(y + sh) + 2)
            if X1 > X0 and Y1 > Y0:
                yy, xx = np.mgrid[Y0:Y1, X0:X1]
                e = ((xx - x - sw * .3) / sw) ** 2 + ((yy - y + .5) / sh) ** 2 < 1
                img[Y0:Y1, X0:X1][e] *= .74
                if alpha is not None:
                    alpha[Y0:Y1, X0:X1][e & (alpha[Y0:Y1, X0:X1] == 0)] = 66
        x0, y0 = int(round(x - w / 2)), int(round(y - h))
        X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
        if X1 <= X0 or Y1 <= Y0:
            continue
        s = a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
        m = s[..., 3] > 0
        img[Y0:Y1, X0:X1][m] = s[..., :3][m]
        if alpha is not None:
            alpha[Y0:Y1, X0:X1][m] = 255
