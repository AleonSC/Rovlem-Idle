"""Arcana's sanctum in living light, redrawn at the detail of the trees' places and Sailing's (mockup). Drawn with the
trees' kit (Tools/ArtGen/art/living_trees_kit.py: lit per pixel, 15 levels, a 4 s loop), wide (432x150) and tall (144x256).

A vaulted hall at the top of a tower: a great traceried window on the night (moon, aurora, floating isles), a library on
its galleries to the left, the stillroom to the right, and a polished floor that mirrors it all round the rune circle.
Kept from the sanctum in the game: the rose window, the rune circle and its pillar of light, the orrery, the glyph stones,
bookcase and ladder, grimoire, candelabra, potions, scrying basin, crystal, violet brazier and floating candles."""

import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Tools", "ArtGen"))
from art import living_combat as lc  # noqa: E402
from art.living_combat import V, arr, datan2, dexp, dsin, fbm, flow, peaks, sin, smooth  # noqa: E402
from art.living_combat_scenes import clouds, disc, flame, sparks  # noqa: E402
from art.living_trees_kit import FPS, N, Scene, c, feather, mixc, ramp  # noqa: E402,F401

TAU = math.tau
STONE = ramp("191428 2a2342 41365f 5e5084 8574ac b3a3d2")
WOOD = ramp("1c100e 341d18 543020 7a4a2c a87042 d29c60")
GOLD = ramp("4a2c14 86561e c48c30 f0c458 fff0a8")
IRON = ramp("16141e 2c2a3a 4a485c 74728a")
MARBLE = (ramp("221b3c 332a58 443872"), ramp("4a3f72 65588f 8274ac"))
BOOKS = [ramp(s) for s in ("3c1220 74223a b04458", "14284e 244a86 4478bc", "183a26 2c6440 549460", "4a3410 86621c c89c38",
                           "2c164c 52308a 8458c8", "4a2212 8a4424 c87444", "123c42 20686c 48a49c", "38323c 6a6070 a89cac")]
GLASS = [c(s) for s in ("#ff6cc0", "#6c8cff", "#b46cff", "#54e4e4", "#ffb85c", "#8c58f4")]
RUNES = ["10001 01010 00100 00100 01010 10001 00000", "00100 01110 10101 00100 00100 00100 00100", "11110 10010 10010 11110 10000 10000 10000",
         "00100 01010 10001 01010 00100 01010 10001", "10000 11000 10100 10010 10100 11000 10000", "00100 00100 11111 00100 01010 10001 00000",
         "10001 11001 10101 10011 10001 10001 10001", "01110 10001 00001 00110 00100 00000 00100", "11111 00010 00100 01000 11111 00100 00100",
         "00100 01010 11111 01010 00100 00100 01110"]
RUNES = [[[int(v) for v in row] for row in r.split()] for r in RUNES]
WATERY, FIERY, GREEN, WINDY, STORMY = "#6cc4ff", "#ff9c4c", "#8cf088", "#e8f4ff", "#ffe060"
SIGNS = [  # the five wells' glyphs: water, fire, growth, wind, sight
    (WATERY, "00100 01110 11111 11011 01110"), (FIERY, "00100 01101 11110 11011 01110"), (GREEN, "00011 01110 11110 11100 10000"),
    (WINDY, "11110 00001 11110 00000 11111"), (STORMY, "01110 10101 11011 10101 01110")]
SIGNS = [(col, [[int(v) for v in row] for row in s.split()]) for col, s in SIGNS]


class Wide:
    size, cx, g, yh = (432, 150), 216, 104, 60
    cap, cols = 44, (72, 155, 277, 360)
    bays = ((4, 65, 38, "glass"), (79, 148, 38, "books"), (162, 270, 62, "great"), (284, 353, 38, "still"), (367, 428, 38, "glass"))
    win = (44, 66, 55, 96, 35, 19)             # half width, springing, rise, sill, the rose's middle and radius
    lights3 = ((-29, 12, 60, 15), (0, 12, 70, 12), (29, 12, 60, 15))  # its three openings: off the middle, half width, springing, rise
    slim = (13, 40, 20, 88)
    floors = (62,)
    circle, orrery, stones, ring = (216, 125, 62, 13), (216, 73, 25), (216, 96, 50, 7), (216, 113, 54, 9)
    lectern, cat, basin, crystal, brazier, globe = (117, 124), (91, 127), (311, 125), (341, 124), (392, 124), (36, 124)
    candelabra = ((143, 118), (289, 118))
    lamps = ((113, 34), (318, 34))
    ladder = (86, 63)
    owl, scope = (134, 51), (332, 61)
    floating = ((174, 34), (258, 30), (59, 34), (374, 30), (128, 22), (299, 20))
    banners = ((166, 46), (266, 46))
    signs = ((72, 21), (155, 19), (277, 19), (360, 21))
    moon, tops = (186, 63, 7), ((172, 80, 26), (193, 74, 20), (214, 84, 20), (238, 79, 22), (262, 74, 26), (330, 40, 50))
    isles, lift = ((246, 70, 14), (183, 84, 5)), 13


class Tall:
    size, cx, g, yh = (144, 256), 72, 194, 126
    cap, cols = 74, (36, 108)
    bays = ((-28, 29, 34, "books"), (43, 101, 40, "great"), (115, 172, 34, "still"))
    win = (24, 98, 40, 180, 80, 13)
    lights3 = ((-16, 6, 101, 9), (0, 6, 107, 9), (16, 6, 101, 9))
    slim = None
    floors = (112, 154)
    circle, orrery, stones, ring = (72, 217, 43, 12), (72, 128, 20), (72, 162, 32, 6), (72, 205, 38, 7)
    lectern, cat, basin, crystal, brazier, globe = (20, 212), (24, 238), (120, 241), (127, 205), None, None
    candelabra = ()
    lamps = ((14, 92), (130, 92))
    ladder = (25, 113)
    owl, scope = (14, 101), None
    floating = ((52, 58), (93, 64), (29, 56), (117, 52))
    banners = ()
    signs = tuple((14 + i * 29, 25) for i in range(5))
    moon, tops = (56, 113, 5), ((46, 164, 26), (66, 156, 30), (84, 166, 22), (100, 160, 28))
    isles, lift = ((88, 142, 11), (55, 156, 6)), 9


def sh(col, k):
    return tuple(max(0, min(255, int(v * k))) for v in c(col))


def rampat(cols, v):
    """Each pixel's colour from a ramp (v: whole steps, so the material stays pixel art)."""
    a = np.array(cols, np.float64)
    return a[np.clip(np.floor(v + .5), 0, len(cols) - 1).astype(int)]


def blocks(seed, rh, bw, x=None, y=None):
    """Coursed stone: each block its own tone, a lit top and left edge, a dark foot."""
    x, y = V.X if x is None else x, V.Y if y is None else y
    r = np.random.RandomState(seed)
    row = np.floor(y / rh).astype(int)
    u = x + r.rand(64)[row % 64] * bw + (row % 2) * bw / 2 + 400
    k = np.floor(u / bw).astype(int)
    fx, fy = u - k * bw, y - row * rh
    v = 1.45 + r.rand(64, 64)[row % 64, k % 64] * .95 + (fy < 1) * .95 + (fx < 1) * .4 - (fy >= rh - 1) * 1.3 - (fx >= bw - 1) * 1.1
    return v + (fbm(seed, x, y, 190, 3, 2) - .5) * 1.5


def under(cx, hw, ys, rise, foot):
    """Inside a pointed arch (hw < rise) or a flat one, down to foot."""
    dx = np.abs(V.X - cx)
    if rise > hw:
        o = (rise * rise - hw * hw) / (2 * hw)
        top = ys - np.sqrt(np.clip((hw + o) ** 2 - (dx + o) ** 2, 0, None))
    else:
        top = ys - rise * np.sqrt(np.clip(1 - (dx / hw) ** 2, 0, None))
    return (dx <= hw) & (V.Y >= top) & (V.Y <= foot)


class Sanctum(Scene):
    amb = (.44, .39, .64)
    bloom = .62

    def __init__(self, at):
        self.at, self.casts, self.flames, self.pots = at, [], [], []
        Scene.__init__(self, "sanctum-" + at.__name__)

    # ================================================================ what stands still
    def build(self, p):
        A, r = self.at, self.rng
        self.floor(p)
        self.walls(p)
        for x0, x1, rise, kind in A.bays:
            getattr(self, "bay_" + kind)(p, x0, x1, rise)
        self.arcade(p)
        self.great(p)
        base = np.asarray(p.img).copy()
        self.dais(p)
        for fn, spot in ((self.globe, A.globe), (self.brazier, A.brazier), (self.crystal, A.crystal), (self.basin, A.basin), (self.lectern, A.lectern), (self.pile, A.cat)):
            if spot:
                self.stand(p, fn, *spot)
        for x, y in A.candelabra:
            self.stand(p, self.candelabrum, x, y)
        self.outside()
        a = np.asarray(p.img)
        self.bare = (a == base).all(-1) & (V.Y > A.g)  # floor that still shows
        self.r = r

    def stand(self, p, fn, x, y):
        """Draws a thing on the floor at (x, y), with its shadow, and notes its mirror image under it."""
        was = np.asarray(p.img).copy()
        fn(p, x, y)
        self.casts.append(((np.asarray(p.img) != was).any(-1), y))

    def floor(self, p):
        """Polished marble in perspective, a gold star where four slabs meet."""
        A = self.at
        d = np.maximum(V.Y - A.yh, 1)
        near = A.size[1] - A.yh
        u = (V.X - A.cx) / d * near / 30 + .5
        v = near * 5.6 / d
        iu, iv = np.floor(u).astype(int), np.floor(v).astype(int)
        odd = (iu + iv) % 2 == 0
        fu, fv = u - iu, v - iv
        vein = np.abs(fbm(41, V.X * 1.3 + V.Y * 2, V.Y * 2.4, 40, 12, 3) - .5) < .022
        tone = 1 + (fbm(43, V.X, V.Y * 2, 60, 9, 2) - .5) * 2.4 + vein * 1.0
        rgb = np.where(odd[..., None], rampat(MARBLE[1], tone), rampat(MARBLE[0], tone))
        px = near / d / 30
        joint = (np.minimum(fu, 1 - fu) < px * .5) | (np.minimum(fv, 1 - fv) * d * d / near / 5.6 < .5)
        rgb = np.where(joint[..., None], arr(STONE[0]), rgb)
        self.gloss = np.where(odd, .34, .46)
        p.paste(V.Y > A.g, rgb, 0, 1)

    def walls(self, p):
        A = self.at
        v = blocks(5, 6, 13)
        k = .62 + .30 * smooth(A.cap - 40, A.g, V.Y)
        p.paste(V.Y <= A.g, rampat(STONE, v - .5) * k[..., None], 0, .85)

    def arcade(self, p):
        """The front of the hall: ashlar over the arches, a moulding round each, clustered columns between."""
        A = self.at
        front = V.Y < A.cap + 1
        for x0, x1, rise, _ in A.bays:
            front &= ~under((x0 + x1) / 2, (x1 - x0) / 2 + 5, A.cap, rise + 5, A.g)
        p.paste(front, rampat(STONE, blocks(9, 7, 17) + .5), 0, 1)
        for x0, x1, rise, _ in A.bays:  # voussoirs: wedge stones, a gold bead inside
            m, hw = (x0 + x1) / 2, (x1 - x0) / 2
            was = under(m, hw, A.cap, rise, A.g)
            for i, b in enumerate((.6, 3.1, 4.2, 2.6, 1.2)):
                now = under(m, hw + i + 1, A.cap, rise + i + 1, A.cap)
                edge = now & ~was
                if i == 0:
                    p.paste(edge, rampat(GOLD, 1.6 + dsin(V.X * 1.7 + V.Y * 1.7) * .9), 0, 1)
                else:
                    seg = np.floor((datan2(V.Y - A.cap - 8, V.X - m) / TAU * 44) * (1 if hw < 40 else 1.5)).astype(int)
                    joint = seg != np.roll(seg, 1, 1)
                    p.paste(edge, rampat(STONE, b - joint * 1.6 + ((seg * 7) % 5) * .12), 0, 1)
                was |= now
        if A is Tall:  # the frieze over them
            for y, col in ((30, STONE[4]), (31, STONE[3]), (32, STONE[1]), (18, STONE[4]), (19, STONE[1])):
                p.line([(0, y), (A.size[0], y)], col)
        for i, (x, y) in enumerate(A.signs):  # the wells' glyphs, cut in roundels
            p.ell(x - 5, y - 5, x + 5, y + 5, STONE[1]); p.ell(x - 4, y - 4, x + 4, y + 4, STONE[0]); self.hoop(p, x, y, 5, 5, GOLD[2], 0, 40)
            col, g = SIGNS[i]
            for j, row in enumerate(g):
                for q, on in enumerate(row):
                    if on:
                        p.dot(x - 2 + q, y - 2 + j, col, .7)
        for x in A.cols:
            self.column(p, x, -1 if x > A.cx else 1)

    def column(self, p, x, s):
        """Three shafts bundled, lit from the hall's middle; a leafy gilt capital, a moulded foot."""
        A = self.at
        prof = (1.6, 3.0, 2.2, .4, 2.6, 3.8, 4.8, 5.2, 4.2, .8, 3.2, 4.8, 2.6)
        top, foot = A.cap, A.g + 5
        for i, b in enumerate(prof):
            xx = x + (i - 6) * s
            for y in range(top, foot + 1):
                v = b - (1.4 if (y - top) % 17 == 16 else 0) + (.5 if (y - top) % 17 == 0 else 0) - (.5 if (y * 13 + i * 7) % 29 == 0 else 0)
                p.dot(xx, y, STONE[max(0, min(5, int(v + .5)))])
        for j in range(9):  # the capital
            w = 6 + (9 - j) * .55
            for i in range(-int(w), int(w) + 1):
                v = 2.2 + (i * s) * .16 + (1.3 if j == 0 else 0) - (1.6 if j == 2 else 0)
                leaf = j > 2 and (i * 3 + j) % 5 < 2 + (j < 6)
                p.dot(x + i, top - 5 + j, GOLD[max(0, min(4, int(v + .9)))] if leaf or j == 1 else STONE[max(0, min(5, int(v + .9)))])
        for j, w in enumerate((7, 7, 8, 8, 9, 10, 10)):  # the foot
            y = foot - 6 + j
            for i in range(-w, w + 1):
                v = 2.4 + i * s * .15 + (1.4 if j in (0, 4) else 0) - (1.2 if j in (3, 6) else 0)
                p.dot(x + i, y, STONE[max(0, min(5, int(v)))])
        y = (top + foot) // 2 + 4
        for i in range(-6, 7):
            for j, b in enumerate((3, 2, 1)):
                p.dot(x + i, y + j, GOLD[max(0, min(4, int(b + i * s * .14)))])

    def great(self, p):
        """The great window: moulded frame, a rose in its head, three lights open to the night."""
        A = self.at
        hw, ys, rise, sill, ry, rr = A.win
        big = rr > 15
        for i, b in ((5, 1.0), (4, 3.4), (3, 4.4), (2, 2.4), (1, 1.0)):
            p.paste(under(A.cx, hw + i, ys, rise + i, sill), rampat(STONE, b + np.where(np.floor(V.Y / 9) != np.floor((V.Y + 1) / 9), -1.2, 0)), 0, 1)
        whole = under(A.cx, hw, ys, rise, sill)
        p.paste(whole, rampat(STONE, 2.2 + 0 * V.X), 0, 1)
        dx, dy = V.X - A.cx, V.Y - ry
        q = np.sqrt(dx * dx + dy * dy)
        ang = datan2(dy, dx) / TAU % 1
        # deep blue panes in the spandrels, leaded
        gap = under(A.cx, hw - 2, ys, rise - 2, sill) & (q > rr + 3)
        for ox, w, s, u in A.lights3:
            gap &= ~under(A.cx + ox, w + 2, s, u + 2, sill)
        lead = (np.floor((V.X + V.Y) / 5) != np.floor((V.X + V.Y + 1) / 5)) | (np.floor((V.X - V.Y) / 5) != np.floor((V.X - V.Y + 1) / 5))
        p.paste(gap & ~lead, np.where((np.floor((V.X + V.Y) / 5) % 2 == 0)[..., None], arr("#4838b0"), arr("#2c50b8")), .55, 1)
        p.paste(gap & lead, arr("#17122a") + V.zeros(), 0, 1)
        for ox, w, s, u in A.lights3:  # the three lights
            p.paste(under(A.cx + ox, w + 1, s, u + 1, sill), rampat(STONE, 4.4 + 0 * V.X), 0, 1)
            m = under(A.cx + ox, w, s, u, sill)
            p.paste(m, V.zeros(), 0, 0)
            edge = m & ~under(A.cx + ox, w - 2, s, u - 2, sill + 9) if big else m & False
            pane = np.floor(V.Y / 5).astype(int)
            cols = np.array(GLASS)[(pane * 5 + int(ox)) % 6]
            bar = np.floor(V.Y / 5) != np.floor((V.Y + 1) / 5)
            p.paste(edge & ~bar, cols * .8, .62, 1)
            p.paste(edge & bar, arr("#17122a") + V.zeros(), 0, 1)
        # the rose: a boss, twelve petals, twelve roundels between two stone rings
        p.paste(q < rr + 2.4, rampat(STONE, 2.6 + (q > rr + .6) * 1.8 - (q > rr + 1.7) * 1.6), 0, 1)
        k = np.floor(ang * 12).astype(int)
        f = np.abs(ang * 12 - k - .5) * 2  # 0 in a petal's middle, 1 at the stone between two
        shine = .80 + .35 * (fbm(61, V.X, V.Y, 190, 3, 2)) + .15 * (dy < 0)
        inner = (q > rr * .24) & (q < rr * .60) & (f < 1 - 1.5 / np.maximum(q, 1))
        p.paste(inner, np.array(GLASS)[np.where(k % 2 == 0, 0, 2)] * shine[..., None], .95, 1)
        for j in range(12):
            a = (j + .5) / 12 * TAU
            d = np.sqrt((dx - math.cos(a) * rr * .80) ** 2 + (dy - math.sin(a) * rr * .80) ** 2)
            p.paste(d < rr * .165, arr(GLASS[(1, 3, 5)[j % 3]]) * shine[..., None], .95, 1)
        p.paste(q < rr * .17, arr("#fff4ff") + V.zeros(), 1, 1)
        for i, (w, y, b) in enumerate(((hw + 8, sill + 1, 5), (hw + 8, sill + 2, 3), (hw + 7, sill + 3, 2), (hw + 5, sill + 4, 1))):  # the sill
            p.line([(A.cx - w, y), (A.cx + w, y)], STONE[b])

    def back(self, p, x0, x1, rise, k=.55):
        """A bay's own shadowed wall, behind its arch."""
        A = self.at
        m = under((x0 + x1) / 2, (x1 - x0) / 2, A.cap, rise, A.g)
        p.paste(m, rampat(STONE, blocks(x0 + 77, 6, 12) - .6) * k, 0, .9)
        return m

    def bay_great(self, p, x0, x1, rise):
        pass

    def bay_glass(self, p, x0, x1, rise):
        """A tall lancet of stained glass: a star over the sea, in leaded panes."""
        A = self.at
        self.back(p, x0, x1, rise, .9)
        m, (hw, ys, u, sill) = (x0 + x1) // 2, A.slim
        for i, b in ((4, 1.0), (3, 3.4), (2, 4.2), (1, 1.4)):
            p.paste(under(m, hw + i, ys, u + i, sill + (i > 1)), rampat(STONE, b + 0 * V.X), 0, 1)
        g = under(m, hw, ys, u, sill)
        dx, dy = V.X - m, V.Y - (ys + 7)
        q = np.sqrt(dx * dx + dy * dy)
        k = np.floor((datan2(dy, dx) / TAU % 1) * 16).astype(int)
        wave = V.Y - (ys + 27) + 2.5 * dsin(V.X * .42)
        band = np.floor(wave / 4).astype(int)
        cell = (np.floor((V.X + 99) / 4) + np.floor(V.Y / 7)).astype(int)
        col = np.where((q < 9)[..., None], np.where((k % 2 == 0)[..., None], arr("#ffe48c"), arr("#ff9c5c")), np.where((cell % 3 == 0)[..., None], arr("#5c3cc4"), np.where((cell % 3 == 1)[..., None], arr("#3c4cd0"), arr("#8c44c8"))))
        col = np.where((wave > 0)[..., None], np.where((band % 3 == 0)[..., None], arr("#38c8dc"), np.where((band % 3 == 1)[..., None], arr("#2c6cd0"), arr("#48a0f0"))), col)
        col = np.where((q < 3.4)[..., None], arr("#fffce0"), col)
        rim = g & ~under(m, hw - 3, ys, u - 3, sill - 3)
        col = np.where(rim[..., None], np.array(GLASS)[(np.floor(V.Y / 6).astype(int) * 5 + (V.X > m)) % 6], col)
        key = np.where(rim, 40 + np.floor(V.Y / 6), np.where(wave > 0, 100 + band * 9 + np.floor((V.X + band * 3) / 9), np.where(q < 9, np.where(q < 3.4, 290, 200 + k), 300 + np.floor((V.X + 99) / 4) * 20 + np.floor(V.Y / 7))))
        lead = (key != np.roll(key, 1, 0)) | (key != np.roll(key, 1, 1))
        shine = .62 + .5 * fbm(x0 + 5, V.X, V.Y, 190, 4, 2)
        p.paste(g, col * shine[..., None], .88, 1)
        p.paste(g & lead, arr("#120e22") + V.zeros(), 0, 1)
        for j, b in enumerate((5, 3, 2, 1)):
            p.line([(m - hw - 6 + (j > 1), sill + 1 + j), (m + hw + 6 - (j > 1), sill + 1 + j)], STONE[b])

    # ---------------------------------------------------------------- the library and the stillroom
    def clipped(self, p, m, fn):
        """Draws fn, keeping only what falls inside m."""
        was = [np.asarray(i).copy() for i in (p.img, p.em, p.ca)]
        fn(p)
        for name, w in zip(("img", "em", "ca"), was):
            a = np.asarray(getattr(p, name)).copy()
            a[~m] = w[~m]
            setattr(p, name, Image.fromarray(a))
        p.ds = [ImageDraw.Draw(i) for i in (p.img, p.em, p.ca)]

    def shelves(self, p, x0, x1, y0, y1, pitch, rng, fill, back=WOOD[0]):
        """A case from y0 to y1: uprights, boards with a lit edge, each board filled by fill(p, x, x1, y, room)."""
        p.rect(x0, y0, x1, y1, back)
        for y in range(y0, y1, 2):
            p.line([(x0, y), (x1, y)], sh(back, .8))
        ups = [x0 + (x1 - x0) * i // 3 for i in range(4)] if x1 - x0 > 50 else [x0, x0 + (x1 - x0) // 2, x1]
        y = y1
        while y - 6 > y0:
            for a, b in zip(ups, ups[1:]):
                fill(p, a + 2, b - 1, y - 1, min(pitch - 3, y - y0 - 3))
            p.line([(x0, y), (x1, y)], WOOD[4]); p.line([(x0, y + 1), (x1, y + 1)], WOOD[2])
            p.line([(x0, y + 2), (x1, y + 2)], sh(WOOD[0], .7))
            y -= pitch
        for x in ups:
            p.line([(x, y0), (x, y1)], WOOD[3]); p.line([(x - 1, y0), (x - 1, y1)], WOOD[4]); p.line([(x + 1, y0), (x + 1, y1)], WOOD[1])

    def books(self, p, x, x1, y, room):
        r = self.rng
        while x < x1 - 1:
            q = r.random()
            if q < .05 and x < x1 - 7:  # lying flat
                for j in range(r.randint(2, 3)):
                    b = r.choice(BOOKS)
                    p.rect(x, y - j * 2 - 1, x + 6 - j, y - j * 2, b[1]); p.line([(x, y - j * 2 - 1), (x + 6 - j, y - j * 2 - 1)], b[2]); p.dot(x + 6 - j, y - j * 2, "#e8dcc0")
                x += 8; continue
            if q < .08 and x < x1 - 6:  # a skull
                p.ell(x, y - 5, x + 4, y - 1, "#d8cfb8"); p.rect(x + 1, y - 1, x + 3, y, "#b0a48c"); p.dot(x + 1, y - 3, "#2a2028"); p.dot(x + 3, y - 3, "#2a2028")
                x += 6; continue
            if q < .11 and x < x1 - 5:  # a crystal
                p.poly([(x, y), (x + 1, y - 6), (x + 2, y - 8), (x + 4, y)], "#50c8e8", .5); p.line([(x + 1, y - 5), (x + 1, y)], "#d0fcff", .8)
                x += 6; continue
            if q < .14:
                x += r.randint(2, 3); continue
            b, w, h = r.choice(BOOKS), min(r.choice((2, 2, 3, 3, 4)), x1 - x), max(4, int(room * r.uniform(.62, .98)))
            if q > .95 and x < x1 - 6 and h > 6:  # leaning on its neighbour
                p.poly([(x + 3, y), (x + 5, y), (x + 2, y - h), (x, y - h)], b[1]); p.line([(x + 3, y), (x, y - h)], b[2])
                x += 6; continue
            p.rect(x, y - h, x + w - 1, y, b[1])
            p.line([(x, y - h), (x, y)], b[2])
            if w > 2:
                p.line([(x + w - 1, y - h), (x + w - 1, y)], b[0])
            p.line([(x, y - h), (x + w - 1, y - h)], mixc(b[2], "#f0e4c8", .35))
            if r.random() < .75:
                for yy in (y - h + 2, y - 2):
                    p.line([(x, yy), (x + w - 1, yy)], GOLD[2 if b is not BOOKS[3] else 0])
            elif w > 2 and h > 6:
                p.rect(x + 1, y - h // 2 - 1, x + w - 2, y - h // 2, GOLD[3])
            x += w

    def bottles(self, p, x, x1, y, room):
        r = self.rng
        while x < x1 - 4:
            col = r.choice(("#ff5c9c", "#4ce4b0", "#5cb0ff", "#ffc850", "#c078ff", "#ff7c50", "#a8f060"))
            q, dk, lt = r.random(), sh(col, .5), mixc(col, "#ffffff", .55)
            room = min(room, 11)
            if q < .38 and x < x1 - 6:  # a round flask
                p.ell(x, y - 6, x + 6, y, "#50607c"); p.ell(x + 1, y - 5, x + 5, y - 1, col, .75); p.line([(x + 1, y - 4), (x + 5, y - 4)], lt, .9)
                p.rect(x + 2, y - 9, x + 4, y - 7, "#8ca0bc"); p.rect(x + 2, y - 10, x + 4, y - 10, WOOD[4]); p.dot(x + 1, y - 5, "#ffffff", .8)
                self.pots.append((x + 3, y - 3)); x += 8
            elif q < .62:  # a phial
                h = r.randint(6, max(6, room - 1))
                p.rect(x, y - h, x + 2, y, dk); p.rect(x, y - h + 3, x + 2, y, col, .65); p.line([(x, y - h + 2), (x, y - 1)], lt, .7); p.rect(x, y - h - 1, x + 2, y - h, WOOD[4])
                x += 4
            elif q < .80 and x < x1 - 5:  # a jar of something dried
                p.rect(x, y - 6, x + 5, y, "#48587c"); p.rect(x + 1, y - 4, x + 4, y, r.choice(("#7c9c4c", "#a86844", "#b8a068")))
                p.line([(x, y - 6), (x, y)], "#a8bcd8"); p.rect(x, y - 8, x + 5, y - 7, WOOD[3]); p.line([(x, y - 8), (x + 5, y - 8)], WOOD[5])
                x += 7
            elif x < x1 - 7:  # rolled scrolls
                for a, b in ((0, 0), (3, 0), (1, 3)):
                    p.ell(x + a, y - 2 - b, x + a + 3, y - b, "#d8c698"); p.dot(x + a + 1, y - 1 - b, "#8c7448")
                x += 8
            else:
                x += 3

    def gallery(self, p, x0, x1, y):
        """A gallery along the bay: carved brackets, a gilt edge, turned balusters."""
        p.rect(x0, y, x1, y + 3, WOOD[2]); p.line([(x0, y), (x1, y)], GOLD[3]); p.line([(x0, y + 1), (x1, y + 1)], WOOD[4]); p.line([(x0, y + 3), (x1, y + 3)], WOOD[0])
        p.rect(x0, y + 4, x1, y + 5, sh(WOOD[0], .7))
        for x in range(x0 + 6, x1, 14):
            p.poly([(x - 2, y + 4), (x + 2, y + 4), (x + 1, y + 7), (x - 1, y + 9)], WOOD[3]); p.dot(x, y + 5, GOLD[3])
        for x in range(x0 + 1, x1, 4):
            p.line([(x, y - 9), (x, y - 1)], WOOD[3]); p.dot(x, y - 6, WOOD[5]); p.dot(x, y - 3, WOOD[5]); p.dot(x + 1, y - 5, WOOD[2]); p.dot(x + 1, y - 4, WOOD[2])
        p.line([(x0, y - 11), (x1, y - 11)], WOOD[5]); p.line([(x0, y - 10), (x1, y - 10)], WOOD[2])

    def bay_books(self, p, x0, x1, rise):
        A = self.at
        m = self.back(p, x0, x1, rise)

        def fill(p):
            tops = [A.cap - rise + 12] + [f + 6 for f in A.floors]
            for y0, y1 in zip(tops, list(A.floors) + [A.g]):
                self.shelves(p, x0 + 1, x1 - 1, y0, y1 - 1, 14 if y1 - y0 > 40 else 12, self.rng, self.books)
            for y in A.floors:
                self.gallery(p, x0, x1, y)
            x, top = A.ladder  # the ladder on its rail
            p.line([(x0, top + 7), (x1, top + 7)], GOLD[3]); p.line([(x0, top + 8), (x1, top + 8)], GOLD[1])
            n = A.g - top - 4
            for i in range(n):
                q = i / n
                a = x + 5 - q * 6
                p.dot(a, top + 5 + i, WOOD[5]); p.dot(a + 1, top + 5 + i, WOOD[2]); p.dot(a + 7, top + 5 + i, WOOD[5]); p.dot(a + 8, top + 5 + i, WOOD[2])
                if i % 5 == 3:
                    p.line([(a + 1, top + 5 + i), (a + 7, top + 5 + i)], WOOD[4])
            self.arch_shade(p, x0, x1, rise)
        self.clipped(p, m, fill)

    def arch_shade(self, p, x0, x1, rise):
        """The arch's own shadow on what stands behind it."""
        A = self.at
        far = under((x0 + x1) / 2, (x1 - x0) / 2 - 5, A.cap + 2, rise - 5, A.g)
        near = under((x0 + x1) / 2, (x1 - x0) / 2 - 2, A.cap + 2, rise - 2, A.g)
        a = np.asarray(p.img).astype(np.float64)
        a = np.where(near[..., None], np.where(far[..., None], a, a * .72), a * .46)
        a *= (.80 + .20 * smooth(A.cap - rise, A.cap + 6, V.Y))[..., None]
        p.img = Image.fromarray(a.astype(np.uint8))
        p.ds = [ImageDraw.Draw(i) for i in (p.img, p.em, p.ca)]

    def bay_still(self, p, x0, x1, rise):
        """Bottles under the gallery, a still at work on its bench; over it more books and a telescope at an open window."""
        A = self.at
        m = self.back(p, x0, x1, rise)

        def fill(p):
            tops = [A.cap - rise + 12] + [f + 6 for f in A.floors]
            for i, (y0, y1) in enumerate(zip(tops, list(A.floors) + [A.g])):
                low = i == len(A.floors)
                self.shelves(p, x0 + 1, x1 - 1, y0, y1 - (1 if not low else 16), 14 if y1 - y0 > 40 else 12, self.rng, self.bottles if low or (i and A is Tall) else self.books)
            if A.scope:  # the window the telescope looks out of
                wx, wy = A.scope[0] + 5, A.cap - 8
                for i, b in ((3, 1), (2, 4), (1, 2)):
                    p.paste(under(wx, 9 + i, wy + 6, 11 + i, A.floors[0] - 1), rampat(STONE, b + 0 * V.X), 0, 1)
                p.paste(under(wx, 9, wy + 6, 11, A.floors[0] - 1), V.zeros(), 0, 0)
            for y in A.floors:
                self.gallery(p, x0, x1, y)
            y, a, b = A.g, (x0 if A is Wide else x0) + 3, x1 - 3  # the bench and its still
            p.rect(a, y - 13, b, y - 11, WOOD[3]); p.line([(a, y - 13), (b, y - 13)], WOOD[5]); p.rect(a + 2, y - 10, b - 2, y, sh(WOOD[0], .8))
            for x in (a + 2, (a + b) // 2, b - 4):
                p.rect(x, y - 10, x + 2, y, WOOD[2]); p.line([(x, y - 10), (x, y)], WOOD[4])
            self.still(p, a + 6 if A is Wide else a + 2, y - 14)
            self.arch_shade(p, x0, x1, rise)
        self.clipped(p, m, fill)

    def still(self, p, x, y):
        """A copper still, its coil, and the flask it drips into."""
        cu = ramp("5c2414 a04c28 dc8448 ffc488")
        p.rect(x + 1, y - 2, x + 11, y, IRON[1]); p.line([(x + 1, y - 2), (x + 11, y - 2)], IRON[3])
        p.ell(x, y - 13, x + 12, y - 2, cu[1]); p.ell(x + 1, y - 13, x + 9, y - 4, cu[2]); p.ell(x + 2, y - 12, x + 5, y - 8, cu[3])
        p.poly([(x + 3, y - 12), (x + 5, y - 18), (x + 8, y - 18), (x + 9, y - 12)], cu[1]); p.line([(x + 5, y - 17), (x + 4, y - 12)], cu[3])
        p.line([(x + 7, y - 18), (x + 13, y - 19), (x + 18, y - 15), (x + 22, y - 10)], cu[2]); p.line([(x + 7, y - 19), (x + 13, y - 20), (x + 19, y - 15)], cu[3])
        p.ell(x + 18, y - 7, x + 26, y, "#5c6c90"); p.ell(x + 19, y - 5, x + 25, y - 1, "#c078ff", .8); p.line([(x + 19, y - 4), (x + 25, y - 4)], "#ecc8ff", .9); p.rect(x + 21, y - 10, x + 23, y - 7, "#8ca0bc")
        self.drip = (x + 22, y - 10, y - 4)
        self.burner = (x + 6, y - 1)
        if self.at is Wide:
            a = x + 32
            p.poly([(a, y), (a + 1, y - 5), (a + 9, y - 5), (a + 10, y)], STONE[4]); p.line([(a, y - 6), (a + 10, y - 6)], STONE[5]); p.line([(a + 7, y - 6), (a + 12, y - 12)], "#e0d8c8")  # a mortar
            p.rect(a + 15, y - 1, a + 25, y, "#e8dcc0"); p.line([(a + 16, y - 1), (a + 23, y - 1)], "#a08c68")  # an open recipe
            p.ell(a + 14, y - 8, a + 18, y - 2, "#48587c"); p.ell(a + 15, y - 6, a + 17, y - 3, "#4ce4b0", .8); p.rect(a + 15, y - 10, a + 17, y - 9, "#8ca0bc")

    # ---------------------------------------------------------------- what stands on the floor
    def shadow(self, p, x, y, w, h=2):
        p.ell(x - w, y - h, x + w, y + h, "#120e20")

    def dais(self, p):
        """Two round steps, and the circle cut in the top one."""
        cx, cy, rx, ry = self.at.circle
        p.ell(cx - rx - 13, cy - ry + 3, cx + rx + 13, cy + ry + 9, "#120e20")
        for grow, dy, lift in ((9, 4, 4), (2, 0, 4)):
            for j in range(lift, 0, -1):
                p.ell(cx - rx - grow, cy - ry - grow * .2 + dy + j, cx + rx + grow, cy + ry + grow * .2 + dy + j, STONE[1] if j > 1 else STONE[5])
            m = ((V.X - cx) / (rx + grow + .5)) ** 2 + ((V.Y - cy - dy) / (ry + grow * .2 + .5)) ** 2 <= 1
            a = datan2((V.Y - cy - dy) / ry, (V.X - cx) / rx) / TAU % 1
            seg = np.floor(a * (22 if grow > 5 else 1)).astype(int)
            joint = seg != np.roll(seg, 1, 1)
            p.paste(m, rampat(STONE, 2.1 - joint * 1.6 + (fbm(71 + dy, V.X, V.Y * 2, 80, 7, 2) - .5) * 1.8 + (seg % 3) * .2), 0, 1)
            y = cy + dy + ry + grow * .2 + lift
        for k, b in ((.97, 1), (.71, 1), (.43, 1)):
            self.hoop(p, cx, cy, rx * k, ry * k, STONE[b])
        self.dais_mask = ((V.X - cx) / (rx + 2)) ** 2 + ((V.Y - cy) / (ry + .5)) ** 2 <= 1

    def hoop(self, p, cx, cy, rx, ry, col, em=0, n=120):
        p.line([(cx + rx * math.cos(TAU * i / n), cy + ry * math.sin(TAU * i / n)) for i in range(n + 1)], col, em)

    def lectern(self, p, x, y):
        """An eagle-footed desk with the great grimoire open on it."""
        self.shadow(p, x, y, 10)
        p.rect(x - 8, y - 2, x + 8, y, WOOD[2]); p.line([(x - 8, y - 2), (x + 8, y - 2)], WOOD[5]); p.rect(x - 5, y - 4, x + 5, y - 3, WOOD[3])
        for i, b in enumerate((1, 3, 5, 4, 2, 1)):
            p.line([(x - 3 + i, y - 22), (x - 3 + i, y - 5)], WOOD[b])
        for yy in (y - 9, y - 18):
            p.rect(x - 4, yy, x + 3, yy + 1, GOLD[2]); p.line([(x - 4, yy), (x + 3, yy)], GOLD[3])
        p.poly([(x - 13, y - 27), (x + 13, y - 27), (x + 9, y - 21), (x - 9, y - 21)], WOOD[2]); p.line([(x - 13, y - 27), (x + 13, y - 27)], WOOD[5]); p.line([(x - 9, y - 21), (x + 9, y - 21)], GOLD[2])
        p.rect(x - 15, y - 30, x + 15, y - 28, "#5c2448"); p.line([(x - 15, y - 28), (x + 15, y - 28)], GOLD[2])  # its cover
        for s in (-1, 1):  # the pages, curling up from the spine
            for i in range(14):
                q = i / 13
                top = y - 33 - 3.2 * math.sin(q * 2.6)
                for yy in range(int(top), y - 29):
                    p.dot(x + s * (i + (s > 0)), yy, "#fff4d8" if yy == int(top) else "#ecdcb4" if (yy + i) % 3 or i in (0, 13) else "#a48c74", .42)
        p.line([(x, y - 34), (x, y - 29)], "#a08050", .2)
        p.line([(x + 3, y - 28), (x + 5, y - 23)], "#e04c6c")  # the ribbon
        self.page = (x, y - 35)

    def candelabrum(self, p, x, y):
        self.shadow(p, x, y, 7, 1)
        for i in (-5, 0, 5):
            p.line([(x, y - 4), (x + i, y)], GOLD[2])
        p.line([(x, y - 30), (x, y - 2)], GOLD[3]); p.line([(x + 1, y - 30), (x + 1, y - 2)], GOLD[1])
        for yy in (y - 10, y - 20):
            p.rect(x - 1, yy, x + 2, yy + 1, GOLD[3])
        for a, b in ((8, 27), (4, 30)):
            for s in (-1, 1):
                p.line([(x, y - 21), (x + s * a * .6, y - 21), (x + s * a, y - b + 3), (x + s * a, y - b)], GOLD[3 if s < 0 else 2])
        for a, b in ((-8, 27), (-4, 30), (0, 32), (4, 30), (8, 27)):
            p.line([(x + a - 1, y - b), (x + a + 1, y - b)], GOLD[4])
            p.rect(x + a, y - b - 5, x + a, y - b - 1, "#fff0d8", .3); p.dot(x + a, y - b - 2, "#d8c0a0")
            self.flames.append((x + a, y - b - 6, .55, a * .13))
        self.flames.append((x, y - 34, 0, 0))

    def pile(self, p, x, y):
        """Tomes stacked on the floor, for the cat."""
        self.shadow(p, x, y, 15)
        r = random.Random(4)
        for j, (w, h, b, o) in enumerate(((12, 4, 0, 0), (11, 3, 6, 1), (12, 4, 4, -1), (10, 3, 3, 0))):
            y1 = y - sum((4, 3, 4, 3)[:j])
            b = BOOKS[b]
            p.rect(x - w + o, y1 - h + 1, x + w + o, y1, b[1]); p.line([(x - w + o, y1 - h + 1), (x + w + o, y1 - h + 1)], b[2]); p.line([(x - w + o, y1), (x + w + o, y1)], b[0])
            if h > 3:
                p.rect(x - w + 6 + o, y1 - h + 2, x + w + o, y1 - 1, "#e0d0a8"); p.line([(x - w + 6 + o, y1 - 2), (x + w + o, y1 - 2)], "#a89470")
            for q in (3, 5):
                p.line([(x - w + q + o, y1 - h + 1), (x - w + q + o, y1)], GOLD[3])
        self.perch = (x, y - 14)

    def basin(self, p, x, y):
        """The scrying basin: a fluted foot, a rim of carved runes, water that shows far places."""
        self.shadow(p, x, y, 11)
        p.rect(x - 8, y - 2, x + 8, y, STONE[2]); p.line([(x - 8, y - 2), (x + 8, y - 2)], STONE[5])
        for i in range(-5, 6):
            w = 3.4 + abs(i) * .0
            for yy in range(y - 14, y - 2):
                e = abs(yy - (y - 8)) / 6
                if abs(i) <= 2.6 + e * e * 2.6:
                    p.dot(x + i, yy, STONE[max(0, min(5, int(3.2 - i * .4 + (1 if i % 2 else -.6))))])
        for j in range(8):  # the bowl
            w = 17 * math.sqrt(max(0, 1 - (j / 8.6) ** 2))
            for i in range(-int(w), int(w) + 1):
                v = 3.0 - i * .07 - j * .24 + (.9 if (i * 2 + j) % 7 == 0 else 0)
                p.dot(x + i, y - 21 + j, STONE[max(0, min(5, int(v)))])
        p.ell(x - 18, y - 26, x + 18, y - 17, STONE[4]); p.ell(x - 18, y - 25, x + 18, y - 17, STONE[3]); self.hoop(p, x, y - 21.5, 17.5, 4, STONE[5])
        for i in range(-14, 15, 4):
            p.dot(x + i, y - 18 + int(.5 - abs(i) * .10), GOLD[4], .5)
        p.ell(x - 15, y - 24, x + 15, y - 19, "#1c3c80", .3)
        self.pool = (x, y - 21.5)

    def crystal(self, p, x, y):
        """The great crystal, on a carved plinth bound in gold."""
        self.shadow(p, x, y, 12)
        for j in range(15):
            w = (10, 10, 9, 8, 7, 7, 7, 7, 7, 7, 8, 9, 10, 11, 11)[14 - j]
            for i in range(-w, w + 1):
                v = 3.2 + i * -.12 + (1.4 if j in (0, 12, 4) else 0) - (1.3 if j in (2, 14, 11) else 0)
                p.dot(x + i, y - 14 + j, GOLD[max(0, min(4, int(v)))] if j in (1, 12) else STONE[max(0, min(5, int(v)))])
        b = y - 15
        for a, tip, w, k in ((-8, 13, 2.6, .8), (9, 15, 2.6, .72), (-4, 24, 3.4, .9), (6, 21, 3, .8), (1, 35, 4.4, 1)):  # spires: a lit face, a clear one, a deep one
            m = x + a * .8
            tx, ty = m + a * .55, b - tip
            lx, rx, mx, sy = m - w + a * .42, m + w + a * .42, m + a * .42 + w * .2, ty + w * 1.7
            p.poly([(m - w, b), (lx, sy), (tx, ty), (rx, sy), (m + w, b)], sh("#1c5ca4", k), .45)  # the deep side
            p.poly([(m - w, b), (lx, sy), (tx, ty), (mx, sy + w * .7), (m + w * .3, b)], sh("#3cb4dc", k), .5)
            p.poly([(m - w, b), (lx, sy), (mx - w * .5, sy + w * .3), (m - w * .4, b)], sh("#8cecf8", k), .55)
            p.line([(lx, sy), (tx, ty)], sh("#d8ffff", k), .7); p.line([(tx, ty), (mx, sy + w * .7), (m + w * .3, b)], sh("#74d4f0", k), .55)
            p.line([(m - w - 1, b), (lx - 1, sy)], "#14386c", .1)  # stands clear of the one behind
        for a, h2 in ((-3, 16), (2, 22), (4, 9)):  # light caught inside
            p.line([(x + a, b - h2), (x + a, b - h2 + 4)], "#f0ffff", .8)
        self.gem = (x + 1, y - 32)

    def brazier(self, p, x, y):
        self.shadow(p, x, y, 10)
        for s in (-1, 0, 1):
            p.line([(x + s * 5, y - 13), (x + s * 9, y)], IRON[3 if s < 0 else 2]); p.line([(x + s * 5 + 1, y - 13), (x + s * 9 + 1, y)], IRON[0])
        p.line([(x - 6, y - 6), (x + 6, y - 6)], GOLD[2])
        for j in range(8):
            w = 13 * math.sqrt(1 - (j / 9) ** 2)
            for i in range(-int(w), int(w) + 1):
                p.dot(x + i, y - 20 + j, GOLD[3 if i < 0 else 2] if j == 3 and i % 3 == 0 else IRON[max(0, min(3, int(2.6 - i * .10 - j * .22)))])
        p.ell(x - 13, y - 22, x + 13, y - 18, GOLD[2]); p.ell(x - 11, y - 21, x + 11, y - 19, "#5c2c9c", .8)
        self.fire = (x, y - 20)

    def globe(self, p, x, y):
        """A celestial globe in its stand."""
        self.shadow(p, x, y, 11)
        for s in (-1, 1):
            p.line([(x, y - 8), (x + s * 9, y)], WOOD[4]); p.line([(x + 1, y - 8), (x + s * 9 + 1, y)], WOOD[1])
        p.rect(x - 1, y - 10, x + 1, y - 4, WOOD[3]); self.hoop(p, x, y - 22, 14, 14, GOLD[2]); self.hoop(p, x, y - 22, 13, 13, GOLD[4])
        q = np.sqrt((V.X - x) ** 2 + (V.Y - y + 22) ** 2)
        v = 2.6 - (V.X - x + V.Y - y + 22) * .11
        p.paste(q < 11.5, rampat(ramp("101c40 1c3470 2c5498 4c84c4 90c0e8"), v), 0, 1)
        self.orb = (x, y - 22, 11)

    # ================================================================ the night outside
    def outside(self):
        A, (w, h) = self.at, self.at.size
        foot = A.win[3] + 4
        top = np.interp(V.X, np.arange(lc.W), peaks(31, foot, A.tops, 3))
        dep = V.Y - top
        s = np.roll(top, -3, 1) - np.roll(top, 3, 1)
        side = s + 5 * (fbm(37, V.X, V.Y, 120, 8) - .5) < 0
        snow = dep < 9 + 9 * (fbm(33, V.X, V.Y, 130, 20) - .5) * 2
        rock = np.where(side[..., None], arr("#5464ac"), arr("#283070"))
        rock = np.where(snow[..., None], np.where(side[..., None], arr("#c8d4ff"), arr("#6c7cc8")), rock)
        k = np.clip(dep / 34, 0, .8)[..., None]
        self.hills = dep >= 0, rock * (1 - k) + arr("#5c509c") * k
        self.lands = [self.isle(s, i) for i, (_, _, s) in enumerate(A.isles)]
        r = self.rng
        self.stars = [(r.uniform(0, w), r.uniform(0, foot), r.random(), r.random()) for _ in range(w * foot // 90)]

    def isle(self, s, seed):
        """A floating isle: grass and pines (or a small tower) over hanging rock."""
        im = Image.new("RGBA", (s * 2 + 8, s * 3))
        d, r, m, y = ImageDraw.Draw(im), random.Random(seed), s + 4, s + 6
        for i in range(-s, s + 1):
            q = abs(i) / s
            dep = int((1 - q ** 1.5) * s * 1.1 * r.uniform(.7, 1.05)) + 1
            for j in range(dep):
                v = (j / dep) * .6 + (.3 if i > 0 else 0) + r.uniform(-.1, .1)
                d.point((m + i, y + j), fill=mixc("#9088d0", "#302c70", max(0, min(1, v))) + (255,))
            d.point((m + i, y), fill=c("#5cb890") + (255,)); d.point((m + i, y - 1), fill=c("#a8f0c0" if r.random() < .6 else "#5cb890") + (255,))
            if r.random() < .5:
                d.point((m + i, y + 1), fill=c("#348068") + (255,))
        if s > 9:
            a = m - s // 3  # its tower, a window lit
            d.rectangle((a - 2, y - 11, a + 2, y - 2), fill=c("#9890cc")); d.line((a - 2, y - 11, a - 2, y - 2), fill=c("#d0ccf8")); d.line((a + 2, y - 11, a + 2, y - 2), fill=c("#5c5498"))
            d.polygon((a - 4, y - 11, a, y - 18, a + 4, y - 11), fill=c("#5438a8")); d.line((a - 4, y - 11, a, y - 18), fill=c("#9c78f0")); d.point((a, y - 8), fill=c("#ffe48c")); d.point((a, y - 7), fill=c("#ffc05c"))
        for a, hh in (((m + s // 3, 8), (m + s // 3 + 4, 6), (m + s // 3 - 4, 5)) if s > 9 else ((m, 6), (m + 3, 4))):
            for j in range(hh):
                ww = (j * .5) % 2 + j * .25
                d.line((a - ww, y - 1 - hh + j, a + ww, y - 1 - hh + j), fill=c("#2c6c68")); d.point((a - ww, y - 1 - hh + j), fill=c("#6cd0b0"))
        a = np.asarray(im).astype(np.float64)
        return a[..., :3], a[..., 3] > 0, m, y

    def sky(self, t):
        A = self.at
        foot = A.win[3] + 4
        rgb = self.grad("#070722", "#10103c", "#242266", "#4c3c94", "#9868b8", bottom=foot)
        rgb = self.star_field(rgb.copy(), t, 1.0)
        ribbon = A.win[4] + (18 if A is Wide else 30) + 7 * dsin(V.X * .06 + TAU * t) + 4 * dsin(V.X * .15 - TAU * t)
        band = np.clip((V.Y - ribbon + 22) / 22, 0, 1) * np.clip((ribbon + 5 - V.Y) / 5, 0, 1)
        fold = .55 + .45 * dsin(V.X * .5 + 3 * dsin(V.X * .07 + TAU * t))
        mix = (.5 + .5 * dsin(V.X * .05 + TAU * t))[..., None]
        rgb = rgb + (arr("#40f0b8") * mix + arr("#b060ff") * (1 - mix)) * (band * fold * .55)[..., None]
        rgb = disc(rgb, *A.moon, "#fffbe8", "#8c98f0", .5, 4.2)
        mx, my, mr = A.moon
        sea = np.sqrt((V.X - mx - 2) ** 2 + (V.Y - my + 1) ** 2) < mr * .34
        rgb = np.where((sea | (np.sqrt((V.X - mx + 3) ** 2 + (V.Y - my - 3) ** 2) < 1.6))[..., None], arr("#dcd8e8"), rgb)
        q = (t + .5) % 1  # a shooting star, once a loop
        if q < .16:
            x, y = A.cx + 34 - q * 260, A.win[1] - 6 + q * 90
            tail = np.clip(1 - np.sqrt((V.X - x - (V.Y - y) * -2.8) ** 2) / 1.2, 0, 1) * np.clip(1 - np.abs(V.Y - y + 3) / 5, 0, 1) * (V.Y < y)
            rgb = rgb + arr("#ffffff") * (tail * 1.2)[..., None]
        m, rock = self.hills
        rgb = np.where(m[..., None], rock, rgb)
        rgb = clouds(rgb, t, 311, "#50449c", "#c8a0e0", .42, 26, y0=foot - 17, y1=foot + 30, cells=14, cy=7, amount=.8)
        for i, ((x, y, s), (a, on, ax, ay)) in enumerate(zip(A.isles, self.lands)):
            yy = y + int(round(1.6 * sin(t + i * .4)))
            X, Y = V.X.astype(int) - x + ax, V.Y.astype(int) - yy + ay
            ok = (X >= 0) & (Y >= 0) & (X < a.shape[1]) & (Y < a.shape[0])
            Xc, Yc = np.clip(X, 0, a.shape[1] - 1), np.clip(Y, 0, a.shape[0] - 1)
            hit = ok & on[Yc, Xc]
            rgb = np.where(hit[..., None], a[Yc, Xc] * .92 + arr("#3830a0") * .10, rgb)
            if s > 9:  # a fall off its edge
                fx = x + s * 2 // 3
                k = np.clip(1 - np.abs(V.X - fx) / 1.6, 0, 1) * (V.Y > yy) * np.clip(1 - (V.Y - yy) / 26, 0, 1) * (.6 + .4 * dsin(V.Y * 1.1 - TAU * t * 4))
                rgb = rgb + (arr("#d8f0ff") - rgb) * (k * .85)[..., None]
        return rgb

    # ================================================================ what moves
    def rune(self, p, x, y, i, col, em=1.0, squash=1.0):
        g = RUNES[i % len(RUNES)]
        for j, row in enumerate(g):
            for a, on in enumerate(row):
                if on and (squash > .75 or a in ((1, 2, 3) if squash > .45 else (2,))):
                    p.dot(int(x) + int(round((a - 2) * squash)), int(y) - 3 + j, col, em)

    def dyn(self, p, t):
        A = self.at
        self.still_img = p.img.copy()
        for x, y in A.banners:
            self.banner(p, x, y, t)
        for x in A.cols:  # runes cut in the columns, waking one after another
            for j in range(3):
                b = .5 + .5 * sin(t + j * .28 + x * .013)
                y = A.cap + 13 + j * 9
                self.rune(p, x + (1 if x < A.cx else -1), y, x + j * 3, mixc(STONE[2], "#c89cff", b), b * .9)
        self.circle(p, t)
        self.life(p, t)
        self.wheel(p, t, -1)
        self.orrery(p, t)
        self.wheel(p, t, 1)
        for i, (x, y) in enumerate(A.floating):
            y = int(round(y + 2 * sin(t + i * .37)))
            p.rect(x - 1, y, x + 1, y + 7, "#f4e4c8", .30); p.line([(x + 1, y), (x + 1, y + 7)], "#b89c84", .2); p.dot(x - 1, y + 1, "#ffffff", .5); p.dot(x - 1, y - 1 + 3, "#fff8e8", .5)
            flame(p, x, y, t, i * .37, .62)
        for x, y, s, ph in self.flames:
            if s:
                flame(p, x, y + 1, t, ph, s)
        for i, (x, y) in enumerate(A.lamps):
            self.lamp(p, x, y, t, i)
        for q, (cols, s, ox) in enumerate(((("#7c2cd8", "#c070ff", "#ffe4ff"), 1.9, 0), (("#5c24b8", "#a058f0", "#f0c0ff"), 1.3, -6), (("#5c24b8", "#a058f0", "#f0c0ff"), 1.3, 6))):
            if A.brazier:
                flame(p, self.fire[0] + ox, self.fire[1], t, q * .31, s, cols)
        flame(p, *self.burner, t, .2, .5, ("#2c5cff", "#60b0ff", "#e0f8ff"))
        x, y0, y1 = self.drip
        q = (t * 4) % 1
        p.dot(x, y0 + (y1 - y0) * q * q, "#ecc8ff", .9)

    def lamp(self, p, x, y, t, i):
        """A hanging lantern on its chain."""
        A = self.at
        for yy in range(A.cap - 38, y - 5, 2):
            p.dot(x, yy, GOLD[2])
        p.poly([(x - 4, y - 2), (x, y - 6), (x + 4, y - 2)], GOLD[2]); p.line([(x - 4, y - 2), (x, y - 6)], GOLD[4])
        p.rect(x - 3, y - 1, x + 3, y + 6, "#ffb84c", .95); p.rect(x - 1, y + 1, x + 1, y + 5, "#fff4c0", 1)
        for a in (-3, 0, 3):
            p.line([(x + a, y - 1), (x + a, y + 6)], GOLD[1], .2 if a else 0) if a else None
        p.rect(x - 4, y + 7, x + 4, y + 7, GOLD[3]); p.dot(x, y + 8, GOLD[3]); p.dot(x, y + 9, GOLD[2])

    def banner(self, p, x, y, t):
        """A narrow banner: a gold star over a crescent."""
        for j in range(38):
            o = 1.3 * math.sin(TAU * (t - j / 40)) * j / 38
            w = 4
            for i in range(-w, w + 1):
                if j > 33 and abs(i) < (j - 33):
                    continue
                f = 1 + .22 * math.sin(TAU * (t - j / 40) + i * .5)
                col = GOLD[3] if abs(i) == w or j in (1, 30) else sh("#6c2ca8", f)
                p.dot(x + i + o, y + j, col)
            if 9 <= j <= 13:
                k = (0, 1, 3, 1, 0)[j - 9]
                p.line([(x + o - k, y + j), (x + o + k, y + j)], GOLD[4], .25)
            if 17 <= j <= 23:
                a = (1, 2, 3, 3, 3, 2, 1)[j - 17]
                p.line([(x + o - a, y + j), (x + o - a + (2 if j in (17, 23) else 1), y + j)], GOLD[4], .25)
        p.line([(x - 6, y), (x + 6, y)], GOLD[4]); p.dot(x - 6, y - 1, GOLD[3]); p.dot(x + 6, y - 1, GOLD[3])

    def circle(self, p, t):
        """The rune circle alight: its rings, the runes turning between them, a star turning the other way."""
        cx, cy, rx, ry = self.at.circle
        pulse = .5 + .5 * sin(t)
        for k, col, em in ((.97, "#e4bcff", .75), (.93, "#8c48e8", .6), (.71, "#c890ff", .7), (.43, "#a868f8", .6)):
            self.hoop(p, cx, cy, rx * k, ry * k, col, em * (.86 + .14 * pulse))
        n = 28
        for i in range(n):
            a = TAU * (i + 7 * t) / n
            x, y = cx + rx * .82 * math.cos(a), cy + ry * .82 * math.sin(a)
            g = i % 7
            for u, v in (((-1, 0), (0, 0), (1, 0), (0, -1)), ((0, -1), (0, 0), (0, 1)), ((-1, 0), (0, -1), (1, 0)), ((-1, 0), (1, 0), (0, 1)), ((-1, -1), (0, 0), (1, 0)), ((0, 0), (1, -1), (1, 0)), ((-1, 0), (0, 0), (1, -1)))[g]:
                p.dot(int(round(x)) + u, int(round(y)) + v, "#ffd8ff" if g % 2 else "#d0a0ff", .85)
        pts = [(cx + rx * .69 * math.cos(TAU * (i / 6 - t / 6)), cy + ry * .69 * math.sin(TAU * (i / 6 - t / 6))) for i in range(6)]
        for q in ((0, 2, 4, 0), (1, 3, 5, 1)):
            p.line([pts[i] for i in q], "#b470ff", .6)
        for x, y in pts:
            p.ell(x - 2, y - 1, x + 2, y + 1, "#f4d8ff", .8)
        p.ell(cx - 7, cy - 2, cx + 7, cy + 2, "#c088ff", .7); p.ell(cx - 4, cy - 1, cx + 4, cy + 1, "#ffe8ff", .9)

    def wheel(self, p, t, side):
        """Tall runes circling over the ring, and the five glyph stones above them; side: behind (-1) or before the light."""
        A = self.at
        cx, cy, rx, ry = A.ring
        n = 15
        for i in range(n):
            a = TAU * (i / n - t / 3)
            if (math.sin(a) >= 0) != (side > 0):
                continue
            b = .5 + .5 * math.sin(a)
            y = cy + ry * math.sin(a) + sin(t + i / 5)
            self.rune(p, cx + rx * math.cos(a), y, i % 5 * 2, mixc("#7c4cd8", "#fff0ff", b), .55 + .45 * b, abs(math.sin(a)) * .8 + .2)
        cx, cy, rx, ry = A.stones
        for i, (col, g) in enumerate(SIGNS):
            a = TAU * (i / 5 + t / 5 * 1)
            a = TAU * (i / 5 + t)
            if (math.sin(a) >= 0) != (side > 0):
                continue
            b = .5 + .5 * math.sin(a)
            x, y = int(round(cx + rx * math.cos(a))), int(round(cy + ry * math.sin(a) + 2 * sin(t * 2 + i / 5)))
            w, h = 4, 6
            body = [(x - w, y - h + 2), (x - w + 2, y - h), (x + w - 2, y - h), (x + w, y - h + 2), (x + w, y + h - 2), (x + w - 2, y + h), (x - w + 2, y + h), (x - w, y + h - 2)]
            k = .66 + .34 * b
            p.poly(body, sh(STONE[2], k), .35); p.line(body[7:] + body[:4], sh(STONE[5], k), .5); p.line(body[3:7], sh(STONE[3], k), .3)
            for j, row in enumerate(g):
                for q, on in enumerate(row):
                    if on:
                        p.dot(x - 2 + q, y - 2 + j, sh(col, k), .95)

    def orrery(self, p, t):
        """Brass rings turning about a small sun, a world on each."""
        x, y, r = self.at.orrery
        parts = []
        for k, (a, b, turns, tilt, col, z) in enumerate(((1.0, .30, 1, -.22, "#5cb4f8", 3), (.74, .30, -1, .42, "#ff8c58", 2), (.52, .22, 2, -.62, "#8cf0a0", 2), (.90, .88, 1, 0, None, 0))):
            tl = tilt + .10 * sin(t + k / 3)
            ct, st = math.cos(tl), math.sin(tl)
            pt = lambda q: (x + r * a * math.cos(q) * ct - r * b * math.sin(q) * st, y + r * a * math.cos(q) * st + r * b * math.sin(q) * ct)
            n = 72
            for i in range(n):
                q0, q1 = TAU * i / n, TAU * (i + 1) / n
                front = math.sin(q0) > 0
                tick = i % 6 == 0
                parts.append((-2 if col is None else (1 if front else -1), "line", (pt(q0), pt(q1)), GOLD[4 if tick else 3] if front else GOLD[2 if tick or col is None else 1]))
            if col:
                q = TAU * (t * turns + k / 3)
                parts.append((math.sin(q) * 2, "ball", (*pt(q), z), col))
        parts.append((0, "sun", None, None))
        for _, kind, a, col in sorted(parts, key=lambda v: v[0]):
            if kind == "line":
                p.line(a, col, .30)
            elif kind == "sun":
                s = 5 if r > 21 else 4
                p.ell(x - s - 1, y - s - 1, x + s + 1, y + s + 1, "#ffa83c", 1); p.ell(x - s, y - s, x + s, y + s, "#ffe48c", 1); p.ell(x - s + 2, y - s + 2, x + s - 2, y + s - 2, "#fffce8", 1)
            else:
                u, v, z = a
                p.ell(u - z, v - z, u + z, v + z, sh(col, .62), .35); p.ell(u - z, v - z, u + z - 1, v + z - 1, col, .5); p.dot(u - 1, v - 1, "#ffffff", .8)
        p.line([(x, y - r * .88 - 5), (x, y - r * .88)], GOLD[4], .3); p.ell(x - 1, y - r * .88 - 7, x + 1, y - r * .88 - 5, GOLD[4], .5)

    def life(self, p, t):
        A = self.at
        if A.owl:
            self.owlet(p, *A.owl, t)
        self.catnap(p, *self.perch, t)
        if A.scope:
            x, y = A.scope
            p.line([(x, y - 1), (x + 3, y - 8), (x + 6, y - 1)], WOOD[4])
            for i in range(-7, 12):
                w = 2 if i > 4 else 1
                p.rect(x + 3 + i, y - 10 - i * .8 - w, x + 3 + i, y - 10 - i * .8 + w, GOLD[3 if i % 6 else 4]); p.dot(x + 3 + i, y - 10 - i * .8 + w, GOLD[1])
        for i, (x0, y0, rx, ry, ph, b) in enumerate(((A.cx - 78, 58, 26, 9, .0, 0), (A.cx + 84, 46, 22, 10, .45, 1), (A.cx - 40, 30, 60, 7, .7, 6)) if A is Wide else ((30, 104, 16, 12, .0, 0), (112, 128, 14, 12, .5, 1))):
            a = TAU * (t + ph)
            self.flier(p, x0 + rx * math.cos(a), y0 + ry * math.sin(a * 2), t * 6 + ph, BOOKS[b], -math.sin(a) > 0)
        x, y = self.page  # the quill writes on by itself
        q = (t * 3) % 1
        a, b = x + 3 + q * 8, y + 3 + ((t * 3) // 1) - .8 * abs(sin(t * 12))
        p.line([(a, b), (a + 5, b - 9)], "#f8f4ff", .4); p.line([(a + 1, b - 1), (a + 7, b - 8)], "#c8b8f0", .3); p.dot(a, b, GOLD[4], .8)
        for i in range(4):  # words lifting off the page
            k = (t + i / 4) % 1
            if k < .85:
                self.rune(p, x - 7 + i * 3 + 3 * sin(k + i * .3), y - 5 - k * 20, i * 3 + 1, mixc("#ffe8a0", "#c088ff", k), .9 * (1 - k) + .1, .5)
        if A.globe:
            x, y, r = self.orb
            for i in range(9):  # its painted stars go round
                a = (i * .37 + t) % 1
                if a < .5:
                    u = math.cos(a * TAU) * -1
                    yy = ((i * 5) % 15) - 7
                    p.dot(x + u * math.sqrt(max(0, r * r - yy * yy)) * .9, y + yy, "#fff0b0", .7)

    def flier(self, p, x, y, wing, b, right):
        """A book on the wing: covers beating, pages between."""
        f = math.sin(TAU * wing)
        x, y = int(round(x)), int(round(y))
        for s in (-1, 1):
            tip = (x + s * 6, y - 4 * f)
            p.poly([(x, y + 1), (x, y - 1), (tip[0], tip[1] - 1), (tip[0], tip[1] + 2)], b[2], .30)
            p.line([(x, y - 1), (tip[0] - s, tip[1] - 1)], "#fff0d0", .6); p.line([(x, y), (tip[0] - s, tip[1])], "#d8c8a8", .5); p.line([(x, y + 2), (tip[0], tip[1] + 2)], b[1], .2)
        p.rect(x, y - 1, x, y + 2, b[0]); p.dot(x, y, GOLD[3])

    def owlet(self, p, x, y, t):
        """An eagle owl on the gallery's rail; it looks about and blinks."""
        look = -1 if .2 < t < .45 else 1 if .6 < t < .85 else 0
        dk, md, lt, pale = "#4c3020", "#805434", "#b88450", "#e4c89c"
        p.poly([(x - 4, y - 8), (x + 4, y - 8), (x + 5, y - 3), (x + 2, y + 1), (x - 2, y + 1), (x - 5, y - 3)], md)
        for a, b in ((-2, -6), (0, -6), (2, -6), (-3, -4), (-1, -4), (1, -4), (3, -4), (-2, -2), (0, -2), (2, -2), (0, 0)):
            p.dot(x + a, y + b, pale if a < 2 else lt)
        p.line([(x + 4, y - 8), (x + 5, y - 3), (x + 3, y + 3)], dk); p.line([(x - 4, y - 8), (x - 5, y - 3)], lt)
        h = x + look
        p.rect(h - 4, y - 15, h + 4, y - 9, md); p.rect(h - 3, y - 14, h + 3, y - 9, lt)
        for s in (-1, 1):
            p.line([(h + s * 4, y - 15), (h + s * 5, y - 18)], dk); p.dot(h + s * 3, y - 16, md)  # ear tufts
            e = h + s * 2
            p.rect(e - 1, y - 14, e + 1, y - 12, "#ffc83c", .55)
            if .50 < t < .54 or .92 < t < .96:
                p.rect(e - 1, y - 14, e + 1, y - 12, lt); p.line([(e - 1, y - 12), (e + 1, y - 12)], dk)
            else:
                p.dot(e + look * (s == look) * 0, y - 13, "#140c10")
        p.line([(h, y - 12), (h, y - 11)], "#2c2020"); p.line([(h - 1, y - 15), (h + 1, y - 15)], pale)
        p.dot(x - 2, y + 1, "#e8a848"); p.dot(x + 1, y + 1, "#e8a848")

    def catnap(self, p, x, y, t):
        """The tower's cat on its books: breathes, blinks, flicks its tail."""
        b = 1 if sin(t * 2) > 0 else 0
        dk, fur, lt = "#2a2044", "#443864", "#a08cd4"
        flick = 3 * max(0, sin(t * 2 + .1))
        tail = [(x + 8, y - 2), (x + 13, y), (x + 14 + flick * .5, y + 5), (x + 12 + flick, y + 9 - flick)]
        p.line(tail, fur, w=2); p.line([(a + 1, q - 1) for a, q in tail], lt)
        p.ell(x - 9, y - 9 - b, x + 9, y, fur); p.ell(x - 7, y - 6 - b, x + 7, y, dk)
        p.line([(x - 4, y - 9 - b), (x + 4, y - 9 - b), (x + 8, y - 6)], lt, .3); p.line([(x + 3, y - 1), (x + 7, y - 4), (x + 4, y - 6)], fur)
        p.ell(x - 14, y - 10, x - 4, y - 1, fur)  # its head, chin on its paws
        p.poly([(x - 14, y - 6), (x - 13, y - 13), (x - 10, y - 9)], fur); p.poly([(x - 8, y - 9), (x - 5, y - 13), (x - 4, y - 6)], fur)
        p.line([(x - 13, y - 13), (x - 11, y - 10)], lt, .35); p.line([(x - 5, y - 13), (x - 7, y - 10)], lt, .35); p.line([(x - 10, y - 10), (x - 8, y - 10)], lt, .35); p.dot(x - 12, y - 10, "#c07ca0"); p.dot(x - 5, y - 10, "#c07ca0")
        for a in (-12, -7):
            if t < .55 or t > .62:
                p.rect(x + a, y - 7, x + a + 1, y - 6, "#ffe04c", .9); p.dot(x + a + (a > -9) * 0 + 1, y - 6, "#c89020", .6)
            else:
                p.line([(x + a, y - 6), (x + a + 1, y - 6)], lt)
        p.dot(x - 9, y - 4, "#e08ca8"); p.rect(x - 12, y - 1, x - 5, y, fur); p.line([(x - 12, y - 1), (x - 9, y - 1)], lt)

    # ================================================================ light and air
    def lights(self, t):
        A, (w, h) = self.at, self.at.size
        fl = lambda ph: 1 + .10 * sin(t * 3 + ph) + .06 * sin(t * 7 + ph * 3)
        cx, cy, rx, ry = A.circle
        br = 1 + .10 * sin(t)
        out = [(cx, cy - 8, rx * 2.7, 74, (.72, .46, 1.0), .85 * br, .03), (cx, cy - 6, rx * 1.2, 26, (.86, .66, 1.0), .30 * br, .02),
               (A.cx, A.win[1] + 6, 105, 84, (.52, .60, 1.0), .55, 0), (A.orrery[0], A.orrery[1], 66, 50, (1.0, .84, .50), .55 * fl(.1), .06)]
        for i, (x, y) in enumerate(A.lamps):
            out += [(x, y + 3, 52, 46, (1.0, .70, .36), 1.55 * fl(i * .4), .12), (x, y + 34, 48, 52, (1.0, .66, .36), .75 * fl(i * .4), 0)]
        for i, (x, y) in enumerate(A.floating):
            out.append((x, y + 2 * sin(t + i * .37), 25, 22, (1.0, .72, .40), .50 * fl(i * .37), .07))
        for x, y in A.candelabra:
            out.append((x, y - 34, 48, 44, (1.0, .72, .40), .95 * fl(x), .10))
        out.append((*self.gem, 52, 46, (.36, .86, 1.0), .90 * (1 + .18 * sin(t * 2)), .10))
        out.append((self.pool[0], self.pool[1] - 7, 34, 28, (.40, .70, 1.0), .75 * (1 + .12 * sin(t * 2 + .3)), .10))
        out.append((self.page[0], self.page[1] - 2, 30, 24, (1.0, .84, .56), .70 * fl(.6), .08))
        out.append((self.burner[0] + 8, self.burner[1] - 6, 30, 20, (.8, .60, 1.0), .75, .04))
        if A.brazier:
            out.append((self.fire[0], self.fire[1] - 8, 60, 52, (.74, .36, 1.0), 1.25 * fl(.8), .14))
        if A.slim:
            for x0, x1, _, kind in A.bays:
                if kind == "glass":
                    out.append(((x0 + x1) / 2, 58, 44, 56, (.50, .52, 1.0), .60, .03))
        return out

    def air(self, rgb, L, t):
        A, (w, h) = self.at, self.at.size
        # the floor mirrors the hall, and each thing on it from its own foot
        Y, X = V.Y.astype(int), V.X.astype(int)
        src = np.clip(2 * A.g - Y + 1, 0, h - 1)
        img = np.asarray(self.now)
        clean = self.bare & (img == np.asarray(self.still_img)).all(-1)
        k = self.gloss * (1 - .45 * np.clip((V.Y - A.g) / (h - A.g), 0, 1))
        for m, foot in self.casts:
            up = 2 * foot - Y + 1
            hit = (up < foot) & (up >= 0) & (Y >= foot) & m[np.clip(up, 0, h - 1), X]
            src = np.where(hit, up, src)
            k = np.where(hit, k * 1.15, k)
        cx, cy, rx, ry = A.circle
        ref = rgb[np.clip(src, 0, h - 1), X]
        ref = (ref + rgb[np.clip(src - 1, 0, h - 1), X]) / 2
        rgb = np.where(clean[..., None], rgb * (1 - k[..., None] * .5) + ref * k[..., None], rgb)
        if A.slim:  # stained light from the lancets, thrown across the floor towards the middle
            for x0, x1, _, kind in A.bays:
                if kind == "glass":
                    m, (hw, ys, u, sill) = (x0 + x1) / 2, A.slim
                    s = 1 if m < A.cx else -1
                    q = (V.Y - sill) / 30
                    e = (V.X - (m + s * 26 * q)) / (hw + 4 * q)
                    on = smooth(1.05, .75, np.abs(e)) * (V.Y > A.g) * smooth(h - 2, h - 18, V.Y) * self.bare
                    pane = (np.floor(e * 3).astype(int) * 2 + np.floor(q * 5).astype(int)) % 6
                    rgb = rgb + np.array(GLASS)[pane] * (on * .20)[..., None]
                    beam = smooth(1.05, .3, np.abs(e)) * smooth(ys, sill + 6, V.Y) * (V.Y <= A.g + 18) * (.8 + .2 * dsin(e * 9 + TAU * t))
                    rgb = rgb + arr("#8090ff") * (beam * .13)[..., None]
        # the pillar of light: soft, streaked, two ribbons winding up it
        top = A.win[4]
        q = np.clip((V.Y - top) / (cy - top), 0, 1)
        half = A.win[5] * .75 + (rx * .62 - A.win[5] * .75) * q
        e = np.abs(V.X - cx) / half
        on = (V.Y <= cy) | (((V.X - cx) / (rx * .62)) ** 2 + ((V.Y - cy) / (ry * .62)) ** 2 < 1)
        streak = .72 + .5 * (flow(51, t, 0, -46, 150, 26, 2) - .3)
        body = np.clip(1 - e, 0, 1)
        k = (body * (2 - body)) * streak * (.05 + .30 * q * q) * on * (V.Y > top)
        rgb = rgb + arr("#b484ff") * (k * (1 + .12 * sin(t)))[..., None]
        for ph, col in ((0, "#ffd8ff"), (.5, "#a8c8ff")):
            a = TAU * (V.Y / 46 + t * 2 + ph)
            xs = cx + half * .86 * dsin(a)
            front = .35 + .65 * (dsin(a + TAU / 4) > 0)
            k = np.clip(1.5 - np.abs(V.X - xs) / (1 + .5 * q), 0, 1) * front * smooth(0, .25, q) * (V.Y < cy) * .52
            rgb = rgb + arr(col) * k[..., None]
        # the basin: water stirring, and the far place it shows hanging over it
        x, y = self.pool
        d = np.sqrt(((V.X - x) / 15) ** 2 + ((V.Y - y) / 2.7) ** 2)
        a = datan2((V.Y - y) / 2.7, (V.X - x) / 15) / TAU
        sw = .5 + .5 * dsin(TAU * (a * 3 + d * 1.6 - t * 2))
        rgb = np.where((d < 1)[..., None], arr("#2c5cc0") + (arr("#b8f4ff") - arr("#2c5cc0")) * (sw * (1.15 - d))[..., None], rgb)
        oy, r = y - A.lift + 1.2 * sin(t), 9
        d = np.sqrt((V.X - x) ** 2 + (V.Y - oy) ** 2) / r
        z = np.sqrt(np.clip(1 - d * d, 0, 1))
        land = fbm(83, (V.X - x) * (1.5 - .5 * z) + 576 * t, V.Y + 40, 64, 7, 2) > .52
        ball = np.where(land[..., None], arr("#74e49c"), arr("#3c84e8")) * (.45 + .75 * z)[..., None] + arr("#ffffff") * (np.clip(1 - np.sqrt((V.X - x + 3) ** 2 + (V.Y - oy + 4) ** 2) / 3, 0, 1) * .7)[..., None]
        k = (d < 1) * .84
        rgb = rgb * (1 - k[..., None]) + ball * k[..., None]
        rgb = rgb + arr("#70b0ff") * ((np.clip(1.7 - d, 0, .7) * (d >= 1) * .5)[..., None])
        cone = np.clip(1 - np.abs(V.X - x) / (4 + (y - V.Y) * .5), 0, 1) * (V.Y < y) * (V.Y > oy + 5)
        rgb = rgb + arr("#80c8ff") * (cone * .4)[..., None]
        if A.brazier:
            for i in range(7):  # violet smoke
                q = (t + i / 7) % 1
                sx, sy, sr = self.fire[0] + 5 * sin(q * 1.4 + t) + q * 6, self.fire[1] - 16 - q * 46, 2 + q * 7
                k = np.clip(1.2 - np.sqrt((V.X - sx) ** 2 + (V.Y - sy) ** 2) / sr, 0, 1) * .28 * (1 - q)
                rgb = rgb + (arr("#a888e0") - rgb) * k[..., None]
        return rgb

    def frame(self, t):
        keep, me = self.dyn, self

        def dyn(p, tt):  # air() needs to know what moved over the floor
            keep(p, tt)
            me.now = p.img
        self.dyn = dyn
        try:
            return Scene.frame(self, t)
        finally:
            self.dyn = keep

    def post(self, d, t):
        A = self.at
        cx, cy, rx, ry = A.circle
        r, top = random.Random(3), A.win[4] + 8
        for i in range(54 if A is Wide else 48):  # motes winding up the light
            y0, ph, sp = r.random(), r.random(), r.choice((1, 1, 2))
            q = (y0 + t * sp) % 1
            y = cy - q * (cy - top)
            a = TAU * (ph + t + q)
            x = cx + (rx * .60 * (1 - q) + A.win[5] * .7 * q) * math.sin(a)
            col = (255, 248, 224) if math.cos(a) > 0 else (184, 140, 255)
            if min(q, 1 - q) > .04:
                d.point((x, y), fill=col)
                if i % 9 == 0 and math.cos(a) > 0:
                    for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        d.point((x + u, y + v), fill=(200, 160, 255))
        gx, gy = self.gem  # the crystal's glints
        for i in range(7):
            b = sin(t * 2 + i / 7)
            if b > .45:
                x, y = gx + 13 * math.sin(i * 2.4), gy + 13 * math.cos(i * 1.7)
                d.point((x, y), fill=(255, 255, 255))
                z = 2 if b > .85 else 1
                for u, v in ((z, 0), (-z, 0), (0, z), (0, -z)):
                    d.point((x + u, y + v), fill=(140, 224, 248))
                    if z > 1:
                        d.point((x + u // 2, y + v // 2), fill=(208, 248, 255))
        r = random.Random(9)
        w, h = A.size
        for _ in range(26):  # dust in the lamplight
            x, y, ph = r.uniform(14, w - 14), r.uniform(18, A.g + 14), r.random()
            b = .5 + .5 * sin(t + ph)
            if b > .55:
                d.point((x + 6 * sin(t + ph), y - 5 * sin(t * 2 + ph)), fill=(232, 200, 160) if b > .8 else (150, 124, 150))
        if A.brazier:
            sparks(d, self.fire[0], self.fire[1] - 8, t, 9, 14, 40, ("#f8d8ff", "#c070ff", "#6c2cb8"), .3)


def view(at):
    V.use(1, at.size[0], at.size[1], 0, 0)


def frames(tall=False, only=None):
    at = Tall if tall else Wide
    view(at)
    try:
        s = Sanctum(at)
        return [feather(s.frame(i / N)) for i in (range(N) if only is None else only)]
    finally:
        V.use()
