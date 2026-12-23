"""Kit for Thieving's job places (places_a.py, places_b.py): the alley's bricks, tiles, stones and wet cobbles, plus walls,
windows, columns, lamps, fires, banners and people. Every place is 432x150, at night, a 4 s loop; `moon` says where the
moonlight comes from, and everything that meets the sky gets its rim.
Only + - * / sqrt floor on numpy and python's math, so the art check would match on any CPU."""

import math
import os
import random
import sys
from types import SimpleNamespace

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Tools", "ArtGen"))
from art.living_alley import BRICK, BRICK2, COBBLE, GLOW, IRON, LAMP, MOON, SLATE, WARM, Alley, brickwork, dots, h2, shaded  # noqa: E402,F401
from art.living_combat import V, arr, c, dexp, dsin, fbm, noise, peaks, ridge, sin, smooth  # noqa: E402,F401
from art.living_combat_scenes import clouds, flame, mist, sparks  # noqa: E402,F401
from art.living_construction_house import IVY, STONE, TILE, WOOD, beam, masonry, pick, plaster, sh, tiles  # noqa: E402,F401
from art.living_trees_kit import N, P, TAU, WATER, Scene, broad, feather, fern, fir, grass, ground, leaves, limb, mixc, ramp, rays, swayed  # noqa: E402,F401

W, H = 432, 150
FIRE, VIOLET, GREEN = (1.0, .56, .24), (.78, .46, 1.0), (.34, 1.0, .52)
MARBLE = ramp("5c5a74 8886a0 b0aec4 d4d2e0 f6f4fa")
GREY = ramp("3a3848 565468 747288 9896ac c0bed0")
SAND = ramp("5c4c50 86726c ac9688 d0bca4 f0e2c8")
GOLD = ramp("6c4020 a86c24 dca038 fcd060 fff4b8")
RED, BLUE, PLUM, TEAL = (ramp("4c1420 8c2430 c43c40 e86c58"), ramp("16285c 28489c 4870d0 84a8f0"), ramp("341848 5c2c74 8848a4 bc80d4"), ramp("0c3c44 186470 2c94a0 6cccc8"))
IRON = list(IRON) + ["#b8bcdc"] if len(IRON) < 5 else IRON
LEAF = ramp("0e2430 17383a 245244 387050 5c9458 94bc68")
BARK = ramp("1c1620 32262c 4e3a38 70564a 947660")
BOARD = ramp("33221e 53362a 7a5238 a0744c c89c68")


class Place(Alley):
    """paint(p): what stands still. move(p, t), glow(t), breath(rgb, L, t), spark(d, t): what doesn't."""
    amb = (.66, .70, 1.02)
    bloom = .85
    B = 126                          # the foot of the buildings: the ground starts here
    moon = (330, 24, 9)
    skyc = ("#141a4c", "#22307a", "#4456a8", "#8c84c8", "#c49cc4")
    far = 100                        # where the sky's last colour lies
    cloud = ("#3c4a94", "#a8b0ec", .50, .62)
    puddles, smokes = (), ()
    stars_n, ray, low = 90, .12, ("#8c88c8", .16)
    rim, rimk = "#b8c8ff", .46

    def __init__(self, name):
        self.at = SimpleNamespace(size=(W, H), lw=-60, rw=W + 60, side=1, g=self.B, b=self.B, moon=self.moon, lane=(203, 0, 0), puddles=self.puddles)
        self.sun = 1 if self.moon[0] > W / 2 else -1
        Scene.__init__(self, "job-" + name)

    def build(self, p):
        self.wins, self.panes, self.lamps, self.fires, self.wet = [], [], [], [], None
        r = self.rng
        self.stars = [(r.uniform(0, W), r.uniform(0, self.far * .8), r.random(), r.random() ** 2) for _ in range(self.stars_n)]
        self.paint(p)
        if self.wet is not None:
            self.wet = self.wet * (np.asarray(p.img).astype(int) == self.floor).all(-1)
        self.edge(p)

    def edge(self, p):
        """Moonlight along every edge that meets the sky on the moon's side."""
        a, ca, em = np.asarray(p.img).astype(np.float64).copy(), np.asarray(p.ca), np.asarray(p.em)
        solid = (ca > 0) | (em > 0)
        up = np.ones_like(solid); up[1:] = solid[:-1]
        lf = np.ones_like(solid); lf[:, 1:] = solid[:, :-1]
        rt = np.ones_like(solid); rt[:, :-1] = solid[:, 1:]
        e = solid & (em < 60) & (~up | np.where(V.X < self.moon[0], ~rt, ~lf)) & ~(a == np.array(WATER)).all(-1)
        k = self.rimk * (.55 + .45 * (ca[e] > 60))[:, None] * np.clip(1.25 - np.abs(V.X[e] - self.moon[0]) / 520, 0, 1)[:, None]
        a[e] += (arr(self.rim) - a[e]) * k
        keep = p.ca.copy(), p.em.copy()
        p.paste(e, a)
        p.ca, p.em = keep
        p.ds = P(p.img, p.em, p.ca).ds

    def foot(self):
        return np.full(W, float(self.B))

    # ---------------------------------------------------------------- walls and roofs
    def tone(self, x, x0, x1):
        """Brighter towards the moon."""
        k = (x - x0) / max(1, x1 - x0)
        return 1.08 - .22 * (k if self.sun < 0 else 1 - k)

    def wall(self, p, x0, y0, x1, y1, cols=GREY, seed=1, bw=11, bh=5, clip=None, lit=1.0, eave=.38, foot=.25, catch=1.0, grain=1.0, damp=True):
        """Bricks or dressed stone, with soot and damp, dark under the eaves."""
        X, Y = V.X, V.Y
        rgb, _ = brickwork(X - x0 + 440, Y - np.floor(y1) + bh * 60, seed, cols, bw, bh, grain)
        k = lit * self.tone(X, x0, x1) * (self.grime(seed + 3) if damp else 1.0)
        k = k * (1 - eave * np.clip(1 - (Y - y0) / 9, 0, 1)) * (1 - foot * np.clip(1 - (y1 - Y) / 10, 0, 1))
        m = (X >= x0) & (X <= x1) & (Y >= y0) & (Y <= y1)
        p.paste(m & clip if clip is not None else m, rgb * k[..., None], 0, catch)

    def boards(self, p, x0, y0, x1, y1, cols=BOARD, w=5, seed=1, lit=1.0, flat=False, catch=1.0, clip=None):
        """Planks, upright or (flat) lapped one over the next."""
        X, Y = np.floor(V.X), np.floor(V.Y)
        u, v = (Y - y0, X - x0) if flat else (X - x0, Y - y0)
        q = np.floor(u / w)
        i = u - q * w
        val = 1.75 + 1.3 * h2(q, 3, seed) + .9 * (i < 1) - 1.7 * (i >= w - 1) - .7 * (h2(q * 9 + i, np.floor((v + 20 * h2(q, 1, seed)) / 7), seed + 1) < .28)
        k = lit * self.tone(X, x0, x1)
        k = k * (1 - .30 * np.clip(1 - (Y - y0) / 7, 0, 1)) * (.88 + .24 * fbm(seed + 5, X, Y, 20, 22, 2))
        m = (X >= x0) & (X <= x1) & (Y >= y0) & (Y <= y1)
        p.paste(m & clip if clip is not None else m, shaded(cols, val) * k[..., None], 0, catch)

    def corner(self, p, x, y0, y1, left, cols=STONE, w=(9, 6), h=6, lit=1.0):
        """Long-and-short corner stones."""
        y, i = int(y1), 0
        while y > y0:
            ww = w[i % 2]
            for yy in range(max(int(y0), y - h + 1), y + 1):
                for z in range(ww):
                    v = 0 if yy == y or z == ww - 1 else 2.2 + .8 * h2(i, 1, int(x)) + (yy == y - h + 1) - .6 * (h2(z, yy, 7) < .10)
                    p.dot(x + z if left else x - z, yy, sh(pick(cols, v), lit))
            y -= h
            i += 1

    def course(self, p, x0, x1, y, cols=STONE, h=2, k=1.0):
        """A string course or cornice: lit on top, a shadow under it."""
        p.rect(x0, y, x1, y + h - 1, sh(cols[3], k)); p.line([(x0, y), (x1, y)], sh(cols[4], k)); p.line([(x0, y + h), (x1, y + h)], sh(cols[0], k))

    def slope(self, p, x0, x1, y0, y1, cols=TILE, seed=1, pitch=.5, over=3, tw=6, rh=4, moss=.08, lit=1.0, right=None):
        """A tiled roof seen from the front; pitch: how far its ends lean in per px up."""
        right = pitch if right is None else right
        tiles(p, y0, y1, lambda y: (x0 - over + (y1 - y) * pitch, x1 + over - (y1 - y) * right), seed, cols, tw, rh, lambda x, y: lit * self.tone(x, x0, x1) * (.92 + .16 * (y - y0) / max(1, y1 - y0)), moss)
        a, b = x0 - over + (y1 - y0) * pitch, x1 + over - (y1 - y0) * right
        for x in range(int(a), int(b), 7):
            p.rect(x, y0 - 2, min(b, x + 5), y0, sh(cols[3], lit)); p.line([(x, y0 - 2), (min(b, x + 5), y0 - 2)], sh(cols[4], lit))
        p.line([(x0 - over, y1 + 1), (x1 + over, y1 + 1)], WOOD[0])

    def gable(self, p, x0, x1, peak, eave, cols=TILE, over=3, deep=4, lit=1.0):
        """The tiled verges of a gable that faces you."""
        m, hw = (x0 + x1) / 2, (x1 - x0) / 2 + over
        n = int(eave - peak) * 2
        for s in (-1, 1):
            bright = s == self.sun
            for i in range(n + 1):
                x, y = m + s * hw * i / n, peak + (eave - peak) * i / n
                for j in range(deep):
                    p.dot(x, y + j, sh(cols[max(0, min(4, int((3.6 if bright else 2.6) - (j > 0) * .8 - (j == deep - 1) * 1.6 - (i // 2 % 4 == 3) * .8)))], lit))
        return lambda x, y: abs(x - m) < (y - peak) / (eave - peak) * hw

    def stack(self, p, x, y0, y1, w=8, cols=BRICK, pots=2, smoke=True):
        """A chimney."""
        self.wall(p, x, y0, x + w, y1, cols, int(x), 5, 3, eave=0, foot=0)
        self.course(p, x - 1, x + w + 1, y0 - 2, h=2)
        for i in range(pots):
            a = x + 1 + i * (w - 2) // max(1, pots - 1) - (i > 0) * 1
            p.rect(a, y0 - 5, a + 2, y0 - 3, TILE[2]); p.line([(a, y0 - 5), (a, y0 - 3)], TILE[3])
        if smoke:
            self.smokes = tuple(self.smokes) + ((x + w / 2, y0 - 6),)

    # ---------------------------------------------------------------- openings
    def sash(self, p, x, y, w, h, on=True, arch=0, cols=STONE, bars=(2, 3), glow=True, sill=True, wood=WOOD, tint=GLOW, cur=True, k=1.0):
        """A window in a stone frame. arch: how high its rounded head rises (0: flat)."""
        x, y = int(x), int(y)
        top = lambda i: 0 if not arch else arch - arch * math.sqrt(max(0, 1 - ((i - (w - 1) / 2) / (w / 2 + .3)) ** 2))
        for i in range(-2, w + 2):
            t0 = top(max(0, min(w - 1, i)))
            for j in range(int(t0) - 2, h + 1):
                v = 3.2 if i < 0 or j < t0 else 2.0
                p.dot(x + i, y + j, sh(cols[4] if j == int(t0) - 2 or i == (-2 if self.sun < 0 else w + 1) else cols[int(v)], k))
        for i in range(w):
            for j in range(int(math.ceil(top(i))), h):
                if on:
                    q = min(1, abs(i - w * .5) / w * 1.1 + abs(j - h * .6) / h * .8)
                    cc = mixc(tint[0], tint[2], q)
                    if cur and w > 6 and min(i, w - 1 - i) < 1.5 + 2 * (1 - j / h) ** 2:
                        cc = mixc(tint[2], "#a03c28", .55)
                    p.dot(x + i, y + j, cc, .95)
                else:
                    p.dot(x + i, y + j, "#7c90cc" if (i + j) % 9 < 2 and i + j < (w + h) * .6 else "#38467c" if i + j < (w + h) * .5 else "#242c50", 0, .6)
        for b in range(1, bars[0]):
            a = x + w * b // bars[0]
            p.line([(a, y + top(a - x)), (a, y + h - 1)], wood[1], .10)
        for b in range(1, bars[1]):
            p.line([(x, y + h * b // bars[1]), (x + w - 1, y + h * b // bars[1])], wood[1], .10)
        if sill:
            p.line([(x - 3, y + h), (x + w + 2, y + h)], sh(cols[4], k)); p.line([(x - 3, y + h + 1), (x + w + 2, y + h + 1)], sh(cols[2], k)); p.line([(x - 2, y + h + 2), (x + w + 1, y + h + 2)], sh(cols[0], k))
        if on:
            self.panes.append((x, y, w, h, h2(x, y, 5)))
            if glow:
                self.lamps.append((x + w / 2, y + h, w * 2.4 + 12, h * 1.4 + 12, WARM, .7, .03, None))

    def door(self, p, x, g, w, h, col="#7a5030", arch=True, cols=STONE, frame=3, ring=True, studs=False):
        """A boarded door in a stone arch; x: its middle, w: half its width."""
        cc = ramp("") if not col else [sh(col, k) for k in (.36, .62, .86, 1.08, 1.35)]
        top = g - h
        for a in range(-w - frame, w + frame + 1):
            for y in range(top - frame, g + 1):
                yy = min(0, y - (top + w)) if arch else (-99 if y < top else 0)
                d = math.sqrt(a * a + yy * yy) if arch else (abs(a) if y >= top else 99 if y < top - frame else w + 1)
                if d <= w + .4:
                    z = (a + w) % 4
                    p.dot(x + a, y, cc[max(0, min(4, int((3 if z == 0 else .4 if z == 3 else 2.1) - .8 * (h2(a, y // 5, int(x)) < .16) + .3)))])
                elif d <= w + frame + .4:
                    an = math.atan2(-yy, a) * 9 if yy < 0 and arch else y / 5
                    p.dot(x + a, y, sh(cols[0 if d > w + frame - .4 or an % 1 < .2 else 4 if d < w + 1.4 and a * self.sun < 0 else 3], .98))
        for y in (g - int(h * .72), g - int(h * .22)):
            p.rect(x - w + 1, y, x + w - 3, y + 1, IRON[2]); p.line([(x - w + 1, y), (x + w - 3, y)], IRON[3])
            if studs:
                for a in range(x - w + 2, x + w - 3, 3):
                    p.dot(a, y, "#b4b4cc")
        if ring:
            p.ell(x + w - 4, g - h * .5, x + w - 2, g - h * .5 + 2, "#e8b850")

    def steps(self, p, x0, x1, y, n, out=3, h=3, cols=STONE):
        """Steps down towards you."""
        for i in range(n):
            a, b, yy = x0 - i * out, x1 + i * out, y + i * h
            p.rect(a, yy, b, yy + h - 1, cols[2]); p.rect(a, yy, b, yy, cols[4]); p.line([(a, yy + 1), (b, yy + 1)], cols[3]); p.line([(a, yy + h - 1), (b, yy + h - 1)], cols[0])
            for z in range(int(a) + 7 + i * 5, int(b), 23):
                p.line([(z, yy + 1), (z, yy + h - 2)], cols[1])

    def column(self, p, x, y0, y1, w, cols=MARBLE, lit=1.0):
        """Fluted, on a base, a capital over it."""
        for i in range(w):
            u = (i + .5) / w
            u = u if self.sun < 0 else 1 - u
            v = 4.3 - 3.7 * u - (1.0 if i % 3 == 2 else 0) + .3 * (u < .1)
            p.line([(x + i, y0), (x + i, y1)], sh(pick(cols, v), lit))
        for y, o, hh in ((y0, 1, 1), (y0 - 2, 2, 2), (y1 - 1, 1, 1), (y1, 2, 2)):
            p.rect(x - o, y, x + w - 1 + o, y + hh - 1, sh(cols[3], lit)); p.line([(x - o, y), (x + w - 1 + o, y)], sh(cols[4], lit)); p.line([(x - o, y + hh), (x + w - 1 + o, y + hh)], sh(cols[1], lit))

    def rounded(self, p, x0, x1, y0, y1, cols=GREY, seed=1, bw=7, bh=5, lit=1.0, taper=0.0, catch=1.0, light=None):
        """A round tower: stones squeezed towards its edges, lit from the moon. taper: how much wider it is at its foot."""
        X, Y = V.X, V.Y
        m, hw = (x0 + x1) / 2, (x1 - x0) / 2 + taper * np.clip((Y - y0) / max(1, y1 - y0), 0, 1)
        u = np.clip((X - m) / hw, -1, 1)
        s = u * (1 + .22 * u * u + .35 * u * u * u * u)       # near enough an arcsine
        rgb, _ = brickwork(np.floor(s * hw) + 440, Y - np.floor(y1) + bh * 60, seed, cols, bw, bh)
        z = u * (light or self.sun)
        k = lit * (.90 + .34 * z - .50 * np.clip(-z - .35, 0, 1) - .40 * np.clip(z - .82, 0, 1)) * self.grime(seed + 2)
        k = k * (1 - .4 * np.clip(1 - (Y - y0) / 8, 0, 1)) * (1 - .2 * np.clip(1 - (y1 - Y) / 9, 0, 1))
        p.paste((np.abs(X - m) <= hw) & (Y >= y0) & (Y <= y1), rgb * k[..., None], 0, catch)

    def merlons(self, p, x0, x1, y, w=7, gap=5, h=7, cols=GREY, lit=1.0):
        """Battlements standing on y."""
        x = int(x0)
        while x <= x1:
            b = min(int(x1), x + w - 1)
            p.rect(x, y - h, b, y, sh(cols[2], lit)); p.line([(x, y - h), (b, y - h)], sh(cols[4], lit)); p.line([(x, y - h + 1), (b, y - h + 1)], sh(cols[3], lit))
            p.line([(b if self.sun > 0 else x, y - h), (b if self.sun > 0 else x, y)], sh(cols[3], lit)); p.line([(x if self.sun > 0 else b, y - h + 1), (x if self.sun > 0 else b, y)], sh(cols[1], lit))
            p.line([(x, y - h // 2), (b, y - h // 2)], sh(cols[1], lit))
            x += w + gap

    def cone(self, p, x, y0, y1, hw, cols=SLATE, seed=1, lit=1.0, tw=4, rh=3, curve=1.0):
        """A tower's pointed roof."""
        def edge(y):
            q = hw * ((y - y0) / (y1 - y0)) ** curve
            return x - q, x + q
        tiles(p, y0, y1, edge, seed, cols, tw, rh, lambda a, y: lit * (1.0 + .34 * self.sun * (a - x) / hw))
        p.line([(x - hw, y1 + 1), (x + hw, y1 + 1)], WOOD[0])
        p.line([(x, y0 - 5), (x, y0)], IRON[3]); p.ell(x - 1, y0 - 6, x + 1, y0 - 4, "#f0c050")

    def dome(self, p, x, y, w, h, cols=GOLD, ribs=5, lit=1.0):
        """An onion dome on y, w half its width, ribbed."""
        for j in range(h + 1):
            k = j / h
            hw = w * math.sqrt(max(0, 1 - (1 - min(1, k * 1.18)) ** 2)) * (1 - .16 * max(0, k - .75) * 4 * .5) if k > .16 else w * k * k * 9
            for i in range(-int(hw), int(hw) + 1):
                u = i / max(1, hw)
                a = math.asin(max(-1, min(1, u)))
                rib = abs(math.sin(a * ribs)) < .20
                v = 2.0 + 1.9 * u * self.sun - 1.3 * max(0, -u * self.sun - .4) - (.9 if rib else 0) + (1.2 if abs(u * self.sun - .45) < .13 and .2 < k < .75 else 0) - .8 * (k > .93)
                p.dot(x + i, y - h + j, sh(pick(cols, v), lit))
        p.line([(x, y - h - 9), (x, y - h + 1)], cols[3]); p.ell(x - 1, y - h - 5, x + 1, y - h - 3, cols[4]); p.dot(x, y - h - 10, cols[4])

    # ---------------------------------------------------------------- lamps and fires
    def lamppost(self, p, x, g, h, k=1.0, ph=0.0):
        top = g - h
        p.rect(x - 3, g - 3, x + 3, g, IRON[1]); p.line([(x - 3, g - 3), (x + 3, g - 3)], IRON[3]); p.rect(x - 2, g - 7, x + 2, g - 4, IRON[1])
        p.rect(x - 1, top + 9, x, g - 6, IRON[1]); p.line([(x, top + 9), (x, g - 6)], IRON[3])
        p.rect(x - 4, top + 12, x + 3, top + 12, IRON[2]); p.ell(x - 5, top + 11, x - 4, top + 12, IRON[3]); p.ell(x + 3, top + 11, x + 4, top + 12, IRON[3])
        self.head(p, x, top)
        self.lamps += [(x, top + 5, 78, 66, LAMP, 1.35 * k, .10, ph), (x, top + 5, 26, 26, LAMP, .5 * k, .20, ph), (x, g + 2, 40, 12, LAMP, .7 * k, 0, ph)]

    def head(self, p, x, y):
        """A lantern's glass and ironwork, top at y."""
        p.poly([(x - 1, y - 3), (x + 1, y - 3), (x + 4, y), (x - 4, y)], IRON[1]); p.line([(x - 1, y - 3), (x - 4, y)], IRON[3]); p.dot(x, y - 4, "#d8a848")
        p.rect(x - 3, y + 1, x + 3, y + 7, "#e88c2c", .8); p.rect(x - 2, y + 1, x + 2, y + 7, "#ffc860", .85); p.rect(x - 1, y + 2, x + 1, y + 6, "#fffce0", 1)
        for a in (-4, 4):
            p.line([(x + a, y + 1), (x + a * .8, y + 7)], IRON[1])
        p.rect(x - 3, y + 8, x + 3, y + 8, IRON[2])

    def hanglamp(self, p, x, y, d=1, ph=0.0, k=1.0):
        """A lantern on a wall bracket at (x, y), reaching out by d."""
        p.rect(x, y - 3, x, y + 5, IRON[2]); p.line([(x, y - 2), (x + d * 7, y - 2)], IRON[3]); p.line([(x + d, y + 3), (x + d * 5, y - 1)], IRON[1])
        self.head(p, x + d * 7, y + 3)
        self.lamps += [(x + d * 7, y + 7, 60, 52, LAMP, 1.25 * k, .10, ph), (x + d * 7, y + 7, 22, 22, LAMP, .5 * k, .18, ph)]

    def torch(self, p, x, y, ph=0.0, k=1.0):
        p.poly([(x - 2, y), (x + 2, y), (x + 1, y + 8), (x - 1, y + 8)], WOOD[2]); p.line([(x - 1, y), (x - 1, y + 8)], WOOD[4]); p.rect(x - 3, y - 2, x + 3, y, IRON[2]); p.line([(x - 3, y - 2), (x + 3, y - 2)], IRON[3]); p.rect(x - 2, y + 5, x + 2, y + 6, IRON[1])
        self.fires.append((x, y - 2, .9, ph))
        self.lamps += [(x, y - 6, 60, 54, FIRE, 1.35 * k, .10, ph), (x, y - 6, 24, 26, FIRE, .6 * k, .20, ph)]

    def brazier(self, p, x, g, s=1.0, ph=0.0):
        h = 13 * s
        for a, b in ((-6, -3), (6, 3), (0, 0)):
            p.line([(x + a * s, g), (x + b * s, g - h * .6)], IRON[2])
        p.poly([(x - 7 * s, g - h), (x + 7 * s, g - h), (x + 4 * s, g - h * .5), (x - 4 * s, g - h * .5)], IRON[1]); p.line([(x - 7 * s, g - h), (x + 7 * s, g - h)], "#c06030", .5)
        for a in (-4, 0, 4):
            p.line([(x + a * s, g - h + 1), (x + a * .7 * s, g - h * .5)], IRON[3])
        for i in range(9):
            p.dot(x - 5 * s + i * 1.25 * s, g - h - 1 - i % 2, ("#ff8c30", "#c84020", "#ffd060")[i % 3], .9)
        self.fires.append((x, g - h - 1, 1.5 * s, ph))
        self.lamps += [(x, g - h - 6, 92, 70, FIRE, 1.6, .12, ph), (x, g - h - 6, 34, 34, FIRE, .7, .22, ph), (x, g + 3, 56, 13, FIRE, 1.0, 0, ph)]

    def light(self, x, y, rx, ry, col, k, g=.05, ph=None):
        self.lamps.append((x, y, rx, ry, col, k, g, ph))

    # ---------------------------------------------------------------- cloth and people
    def pennant(self, p, x, y, t, cols=RED, w=16, h=8, ph=0.0, d=1, tail=True, lit=1.0, mast=0):
        """A flag streaming from its pole at (x, y)."""
        if mast:
            p.rect(x - 1, y - 2, x, y + mast, WOOD[2], 0, lit); p.line([(x - 1, y - 2), (x - 1, y + mast)], WOOD[4], 0, lit); p.ell(x - 2, y - 5, x + 1, y - 2, "#f0c050", 0, lit)
        for i in range(w):
            q = i / w
            wave = math.sin(TAU * (t * 2 - q * .9 + ph))
            y0 = y + 2.4 * q * wave + q * 1.5
            for j in range(h):
                if tail and i > w * .66 and abs(j - (h - 1) / 2) < (i - w * .66) * h / w * 1.5:
                    continue
                v = 1.7 + 1.0 * math.sin(TAU * (t * 2 - q * .9 + ph) + 1.2) - .5 * (j == h - 1) + .4 * (j == 0)
                p.dot(x + d * (i + 1), y0 + j, pick(cols, v) if j not in (1,) else GOLD[3], 0, lit)

    def drape(self, p, x, y, w, h, t, cols=RED, ph=0.0, crest=None, lit=1.0, rod=True):
        """A long banner hung from a rod, forked at its foot; crest: 'sun', 'key', 'sword' or 'coin'."""
        if rod:
            p.line([(x - 2, y - 1), (x + w + 1, y - 1)], GOLD[2], 0, lit); p.dot(x - 2, y - 1, GOLD[4], 0, lit); p.dot(x + w + 1, y - 1, GOLD[4], 0, lit)
        for j in range(h):
            q = j / h
            s = 1.7 * q * q * (.7 * sin(t + ph - q * .2) + .3 * sin(t * 2 + ph * 2 - q * .4))
            for i in range(w):
                if j > h - w * .45 and abs(i - (w - 1) / 2) < (j - (h - w * .45)) * 1.1:
                    continue
                v = 1.8 + .9 * math.sin(i * 1.0 + q * 2.4 + 2.0 * s) - .6 * (j < 1)
                col = pick(cols, v)
                if i in (0, w - 1):
                    col = GOLD[2 if v < 2 else 3]
                p.dot(x + i + s, y + j, col, 0, lit)
        if crest:
            s, a, b = 1.7 * .16 * sin(t + ph), x + (w - 1) / 2, y + h * .38
            g, k = GOLD[3], GOLD[4]
            if crest == "sun":
                for i in range(8):
                    p.dot(a + s + 3.4 * sin(i / 8), b + 3.4 * math.cos(TAU * i / 8), g, 0, lit)
                p.ell(a + s - 1.5, b - 1.5, a + s + 1.5, b + 1.5, k, 0, lit)
            elif crest == "sword":
                p.line([(a + s, b - 5), (a + s, b + 4)], "#e8ecff", 0, lit); p.line([(a + s - 2, b + 1), (a + s + 2, b + 1)], g, 0, lit); p.dot(a + s, b + 5, k, 0, lit)
            elif crest == "crown":
                p.rect(a + s - 3, b, a + s + 3, b + 2, g, 0, lit)
                for i in (-3, 0, 3):
                    p.rect(a + s + i, b - 3, a + s + i, b, k, 0, lit)
            else:
                p.ell(a + s - 2.5, b - 3, a + s + 2.5, b + 3, g, 0, lit); p.dot(a + s, b, cols[0], 0, lit)

    def guard(self, p, x, y, t, d=1, walk=True, cols=RED, spear=True, lamp=False, helm=True, lit=1.0, rate=10):
        """A watchman, 22 px tall, feet on y, facing d; his spear over his shoulder or a lantern in his hand."""
        x, y = int(x + .5), int(y)
        bob = 1 if walk and abs(sin(t * rate)) > .7 else 0
        pal = {"h": "#c8cce4", "H": "#6c7090", "f": "#ecc098", "F": "#b88468", "e": "#2c1c28", "c": cols[2], "l": cols[3], "C": cols[1], "D": cols[0], "b": "#7c5030", "g": GOLD[3], "s": "#a4a8c4", "S": "#5c6080", "u": "#4a3024"}
        rows = ["...hhh....", "..HhhhH...", "..HHhhhH..", "..HHfeff..", "..HHffff..", "...HFff...", "..sslls...", ".CccclsS..", ".CcccllS..", ".CccclSf..", ".Dcccll...", ".Dbbgbb...", ".Dcccll...", ".DCccll...", ".DCcccl..."]
        if not helm:
            rows[:3] = ["..uuuu....", "..uuuuu...", "..uuuuf..."]; rows[3:6] = ["..uffeff..", "...fffff..", "....Fff..."]
        s = 2.4 * sin(t * rate / 2) if walk else 1.4
        for q, col in ((-s, "#2c2434"), (s, "#453850")):  # legs
            a = x - 1 + (q > 0)
            up = 1 if walk and abs(q) > 1.6 and q * math.cos(TAU * t * rate / 2) > 0 else 0
            p.line([(a, y - 7), (a + q * d, y - 1 - up)], col, 0, lit); p.line([(a + 1, y - 7), (a + 1 + q * d, y - 1 - up)], col, 0, lit); p.rect(min(a + q * d, a + q * d + 2 * d), y - up, max(a + q * d, a + q * d + 2 * d), y - up, "#241c28", 0, lit)
        if spear:
            a = x + 5 * d
            p.line([(a - d, y - 30 - bob), (a, y - 1)], WOOD[4], 0, lit)
            p.poly([(a - d - 2, y - 30 - bob), (a - d, y - 36 - bob), (a - d + 2, y - 30 - bob)], "#e4e8fc", 0, lit); p.dot(a - d, y - 29 - bob, cols[2], 0, lit)
        dots(p, x - 5, y - 21 - bob, rows, pal, d < 0, lit)
        if lamp:
            a = x + 7 * d
            p.line([(x + 4 * d, y - 12), (a, y - 12)], "#8c6048", 0, lit); p.rect(a - 1, y - 11, a + 1, y - 7, "#ffcc68", .9); p.rect(a, y - 10, a, y - 8, "#fffce8", 1); p.line([(a - 1, y - 12), (a + 1, y - 12)], IRON[2]); p.line([(a - 1, y - 6), (a + 1, y - 6)], IRON[2])
            self.handlamp = (a, y - 9)

    # ---------------------------------------------------------------- nature
    def bush(self, p, x, y, w, h, seed, leaf=LEAF, dab=(1.6, 2.6)):
        im, d = _blank(w * 2 + 12, h + 10)
        leaves(d, [(w + 6, h + 5 - h * .45, w * .9, h * .5), (w * .5 + 6, h + 5 - h * .35, w * .5, h * .38), (w * 1.5 + 6, h + 5 - h * .35, w * .5, h * .38)], leaf, random.Random(seed), dab, 1.2, (.5 * self.sun, -.8))
        p.stamp(im, x - w - 6, y - h - 5)

    def tufts(self, p, n, y0, y1, seed=5, keep=None, h=(2, 5), cols=None):
        grass(p, random.Random(seed), n, y0, y1, cols or [mixc(LEAF[i], "#4c6c50", .2) for i in (1, 2, 3, 4, 5)], h, keep=keep)

    # ---------------------------------------------------------------- the frame
    def sky(self, t):
        mx, my, mr = self.moon
        rgb = self.star_field(self.grad(*self.skyc, bottom=self.far), t, 1.0)
        q = np.sqrt((V.X - mx) ** 2 + (V.Y - my) ** 2)
        rgb = rgb + arr("#8ca4f0") * (np.clip(1 - q / (mr * 8.5), 0, 1) ** 2 * .58)[..., None] + arr("#c8d0ff") * (np.clip(1 - q / (mr * 2.4), 0, 1) ** 2 * .5)[..., None]
        face = arr("#fffbe8") * (1 - .14 * smooth(.50, .62, fbm(91, V.X * 5, V.Y, 24, 9, 2)) - .10 * np.clip((V.X - mx + V.Y - my) / mr / 1.4, 0, 1))[..., None]
        rgb = np.where((q < mr + .3)[..., None], face, rgb)
        for a, b, s in ((-.4, -.3, .21), (.3, .2, .26), (.1, -.5, .14), (-.3, .5, .16)):
            k = np.sqrt((V.X - mx - a * mr) ** 2 + (V.Y - my - b * mr) ** 2)
            rgb = np.where(((k < s * mr) & (q < mr - .5))[..., None], arr("#dcd8d4"), rgb)
        dk, lt, cover, amount = self.cloud
        return clouds(self.heaven(rgb, t), t, 311 + int(mx), dk, lt, cover, 22, .20, y1=self.far, cells=6, cy=11, amount=amount)

    def dyn(self, p, t):
        for x, y, w, h, ph in self.panes:  # now and then someone takes the candle away
            if ph < .16 and (t + ph * 5) % 1 < .16:
                p.rect(x, y + 1, x + w - 1, y + h - 1, "#38446c", 0, .5); p.line([(x + w // 2, y + 1), (x + w // 2, y + h - 1)], WOOD[0]); p.line([(x, y + h // 2), (x + w - 1, y + h // 2)], WOOD[0])
        self.handlamp = None
        self.move(p, t)
        for x, y, s, ph in self.fires:
            flame(p, x, y, t, ph, s)

    def lights(self, t):
        out = []
        for x, y, rx, ry, col, k, g, ph in self.lamps:
            f = 1.0 if ph is None else 1 + .08 * sin(t * 3 + ph) + .05 * sin(t * 7 + ph * 3)
            out.append((x, y, rx, ry, col, k * f, g * f))
        if self.handlamp:
            out += [(*self.handlamp, 34, 30, LAMP, .85, .14), (self.handlamp[0], self.handlamp[1] + 9, 26, 8, LAMP, .7, 0)]
        mx, my, _ = self.moon
        return out + [(mx, my + 10, 240, 130, MOON, .42, 0)] + self.glow(t)

    def air(self, rgb, L, t):
        for i, (x, y) in enumerate(self.smokes):
            rgb = self.smoke(rgb, x, y, (t + i * .3) % 1, "#a8a8dc", .40, 28, 18)
        if self.wet is not None:
            rgb = self.mirror(rgb, t)
        rgb = self.breath(rgb, L, t)
        if self.low:
            rgb = mist(rgb, L, t, 342, self.low[0], H - 8, 9, self.low[1], 44, 7)
        mx, my, _ = self.moon
        return rays(rgb, mx, my, "#8ca0e8", self.ray, t, 1.1, 18, 130, .6) if self.ray else rgb

    def mirror(self, rgb, t):
        """The wet stones carry what stands over them, stretched down."""
        dep = np.clip(V.Y - self.ft, 0, 99)
        k = np.where(self.pool, 3.0, 3.4)
        wob = np.floor((.6 + dep * .05) * dsin(V.Y * 1.7 - TAU * t * 2 + 2 * dsin(V.X * .08 + TAU * t)) + .5).astype(int)
        soft = sum(np.roll(rgb, s, 0) for s in (-3, -1, 0, 1, 3)) / 5
        ref = soft[np.clip(self.ft - dep * k, 0, H - 1).astype(int), np.clip(V.X.astype(int) + wob, 0, W - 1)]
        ref = np.where(self.pool[..., None], ref * arr("#d0dcff") / 255 + 14, ref * 1.05)
        for x, w, col, a in self.streaks():
            path = dexp(-((V.X - x) / w) ** 2) * a
            ref = ref + arr(col) * (path * (.6 + .4 * dsin(V.Y * 2.1 + TAU * t * 2 + V.X * .3)))[..., None]
        for i, (x0, y0, a, b) in enumerate(self.puddles):
            q = (t * 2 + i * .37) % 1
            d = np.sqrt((V.X - x0 - (i % 3 - 1) * a * .3) ** 2 + ((V.Y - y0) * 3.4) ** 2)
            ref = ref + (np.abs(d - q * a * .8) < 1.1)[..., None] * self.pool[..., None] * 80.0 * (1 - q)
        return rgb * (1 - self.wet[..., None]) + ref * self.wet[..., None]

    def post(self, d, t):
        self.spark(d, t)

    def bats(self, d, t, x, y, z=110, n=3):
        for i in range(n):
            q = (t + i * .085) % 1
            bx, by = x + z * (.5 - q), y + (i * 7) % 11 + 4 * sin(q * 2 + i * .3)
            f = 1 if sin(t * 10 + i * .3) > 0 else -1
            if .06 < q < .94:
                for a, b in ((0, 0), (-1, -f), (1, -f), (-2, 0 if f > 0 else 1), (2, 0 if f > 0 else 1), (-3, 1 if f > 0 else 2), (3, 1 if f > 0 else 2)):
                    d.point((bx + a, by + b), fill=(26, 24, 60))

    def moths(self, d, t, x, y, n=4):
        for i in range(n):
            a = t * (1 if i % 2 else 2) + i * .21
            q = (x + (7 + i * 1.6) * sin(a), y - 1 + (5 + i) * sin(a * 2 + i * .3) * .8)
            col = (255, 236, 180) if sin(t * 12 + i * .4) > 0 else (190, 150, 110)
            d.point(q, fill=col); d.point((q[0] + 1, q[1] - (sin(t * 12 + i * .4) > 0)), fill=col)

    def flies(self, d, t, n, x0, x1, y0, y1, seed=9, col=(214, 255, 120)):
        """Fireflies, each blinking on its own beat."""
        r = random.Random(seed)
        for _ in range(n):
            x, y, ph = r.uniform(x0, x1), r.uniform(y0, y1), r.random()
            b = sin(t * 2 + ph)
            if b > -.2:
                q = (x + 7 * sin(t + ph), y + 3 * sin(t * 2 + ph * 2))
                d.point(q, fill=col if b > .4 else tuple(v * 2 // 3 for v in col))

    def streaks(self): return ()       # lights drawn down into the wet stones: (x, width, colour, strength)
    def heaven(self, rgb, t): return rgb
    def paint(self, p): pass
    def move(self, p, t): pass
    def glow(self, t): return []
    def breath(self, rgb, L, t): return rgb
    def spark(self, d, t): pass


def full(col):
    return np.broadcast_to(arr(col), (H, W, 3))


def _blank(w, h):
    from PIL import ImageDraw
    im = Image.new("RGBA", (int(w), int(h)))
    return im, ImageDraw.Draw(im)


def view():
    V.use(1, W, H, 0, 0)
