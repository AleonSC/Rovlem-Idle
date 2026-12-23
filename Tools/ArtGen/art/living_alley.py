"""Thieving's own backdrop in living light: the alley behind the job list (mockups/thieving-fancy), at the detail of
Woodcutting's and Sailing's places and on the trees' kit. Brick houses either side, washing on a line, a lantern on its
bracket, the purse sign by a door, barrels and crates, wet cobbles, the town's roofs and clock tower under the moon, a
lookout with a rope, a cat on the eaves. Wide (432x150) and upright (144x256), a 4 s loop each; it shows at 45%
(SkillPanel.LivingStrength). Each job's own place is in living_thieving.py.
Only + - * / sqrt floor on numpy and python's math, so the art check matches on any CPU."""

import math
import random

import numpy as np
from PIL import Image, ImageDraw

from .living_combat import V, arr, c, dexp, dsin, fbm, noise, sin, smooth
from .living_combat_scenes import clouds, mist
from .living_construction_house import IVY, STONE, TILE, WOOD, beam, ivy, masonry, plaster, sh, tiles
from .living_trees_kit import N, P, TAU, Scene, feather, mixc, ramp, rays

BRICK = ramp("33202e 543440 764a50 986660 bd9078")
BRICK2 = ramp("2e2234 4c3a4c 6b5262 8b6e78 b29690")
SLATE = ramp("222c4a 34446c 4a6090 6c86b4 9cb4d8")
COBBLE = ramp("241f2e 464254 6a667c 938fa4 c4c2d0")
IRON = ramp("16141c 2a2832 484654 747286")
WARM, LAMP, MOON = (1.0, .64, .32), (1.0, .68, .36), (.55, .68, 1.0)
GLOW = ("#fff0b0", "#ffc860", "#f09038")


class Wide:
    """Where things stand. The fronts face you; each house's side goes back down the alley to the town's houses."""
    size = (432, 150)
    lw, rw, side = 118, 316, 15     # the two corners, and how wide the sides look
    g, b, h0 = 133, 120, 98         # the fronts' foot, the far houses' foot, eye level
    topl, topr = 34, 38             # under the eaves
    moon = (256, 24, 10)
    line, sag = (44, 47), 9
    wash = ((.13, "shirt", "#c84a58"), (.41, "sheet", "#ece6da"), (.535, "socks", "#e0b860"), (.66, "tunic", "#4c78c0"), (.78, "long", "#e8dcc4"), (.88, "scarf", "#5a9c78"))
    lamp = 68
    winl, winr, dark = (42, 53, 20, 21), (393, 55, 20, 21), (338, 54, 16, 17)
    cellar, poster, posterr, pipe = (30, 119), (78, 88), (374, 92), 104
    door, sign = 357, (327, 80)
    barrels = ((93, 132, 1.0), (75, 134, .92))
    crates = ((318, 133, 17), (336, 134, 13), (321, 116, 10))
    sacks = ((388, 134, 1.0), (401, 135, .8))
    ivyl, ivyr = (24, 26, 74), (420, 24, 80)
    cat, look, rat = (74, 106), 325, (322, 392)
    #        kind   x0   x1  floor eave peak  roof   haze
    houses = (("gable", 131, 159, 17, 38, 60, TILE), ("side", 187, 224, 16, 34, 52, SLATE), ("gable", 225, 256, 17, 42, 66, TILE), ("side", 257, 303, 17, 31, 49, TILE))
    lane = (160, 186, 38)
    clock = (173, 45)
    puddles = ((214, 139, 34, 3.4), (150, 144, 26, 3.0), (281, 144, 24, 2.6), (252, 130, 14, 1.4), (182, 131, 13, 1.3), (60, 144, 18, 2.2), (372, 145, 22, 2.2))
    town = ((126, 58, "keep"), (206, 44, "dome"), (232, 60, "roof"), (278, 40, "spires"), (308, 58, "keep"))
    smokes = ((217, 62), (296, 66), (152, 58))


class Tall:
    size = (144, 256)
    lw, rw, side = 30, 113, 9
    g, b, h0 = 237, 222, 196
    topl, topr = 40, 47
    moon = (80, 32, 11)
    line, sag = (84, 88), 12
    wash = ((.20, "shirt", "#c84a58"), (.42, "sheet", "#ece6da"), (.63, "tunic", "#4c78c0"), (.83, "socks", "#e0b860"))
    lamp = 152
    winl, winr, dark = (7, 66, 14, 20), (121, 134, 14, 20), (121, 76, 13, 18)
    cellar, poster, posterr, pipe = None, (10, 188), None, 5
    door, sign = 130, (103, 176)
    barrels = ((40, 238, 1.0), (24, 241, .95))
    crates = ((90, 238, 16), (95, 222, 12))
    sacks = ((80, 240, .8),)
    ivyl, ivyr = (12, 14, 74), (140, 12, 66)
    cat, look, rat = (6, 24), 126, (84, 44)
    houses = (("gable", 33, 61, 19, 50, 76, TILE), ("gable", 81, 109, 19, 44, 68, SLATE))
    lane = (62, 80, 44)
    clock = (71, 122)
    puddles = ((70, 246, 26, 3.4), (34, 250, 16, 2.4), (112, 250, 16, 2.4), (62, 229, 11, 1.3))
    town = ((36, 134, "keep"), (54, 130, "dome"), (92, 118, "spires"))
    smokes = ((47, 146), (97, 152))


# ------------------------------------------------------------------ kit

def h2(a, b, s=0):
    """0..1 from two whole numbers."""
    a, b = np.asarray(a).astype(np.int64), np.asarray(b).astype(np.int64)
    n = (a * 7349 + b * 9151 + s * 3571 + 40000) % 65521
    n = (n * 48271 + 11) % 65521
    n = (n * 30011 + a * 13 + 7) % 65521
    return n / 65521.0


def shaded(cols, v):
    """Ramp colours for an array of values, dithered between neighbours."""
    a = np.array(cols, np.float64)
    return a[np.clip(np.floor(v + .5 + V.dither[..., 0] * .5), 0, len(cols) - 1).astype(int)]


def brickwork(u, v, seed, cols, bw=8, bh=4, grain=1.0):
    """Running bond at (u across, v down): each brick its own tone, a lit top edge, dark joints, a few burnt or crumbled."""
    k = np.floor(v / bh)
    j = v - k * bh
    uu = u + (k % 2) * (bw // 2)
    q = np.floor(uu / bw)
    i = uu - q * bw
    tone = h2(q, k, seed)
    val = 1.55 + 1.5 * tone + .75 * (j < 1) + .35 * (i < 1) - .45 * (j >= bh - 2)
    val = np.where(h2(q, k, seed + 5) < .07, val - 1.3, val)
    val = np.where(h2(u, v, seed + 9) < .10 * grain, val - .7, val)
    joint = (j >= bh - 1) | (i >= bw - 1)
    val = np.where(joint, .35 + .5 * h2(u, v, seed + 3), val)
    return shaded(cols, val), joint


def dots(p, x, y, rows, pal, flip=False, lit=1.0):
    """A small sprite from rows of letters. pal: letter -> colour or (colour, its own light)."""
    for j, row in enumerate(rows):
        for i, ch in enumerate(row[::-1] if flip else row):
            if ch in pal:
                col, em = pal[ch] if isinstance(pal[ch], tuple) and len(pal[ch]) == 2 else (pal[ch], 0)
                if 0 <= x + i - V.x0 < V.w:
                    p.dot(x + i, y + j, col, em, lit)


class Alley(Scene):
    amb = (.66, .70, 1.02)
    bloom = .85

    def __init__(self, at):
        self.at = at
        Scene.__init__(self, "alley-" + at.__name__)

    # ---------------------------------------------------------------- what stands still
    def build(self, p):
        A, r = self.at, self.rng
        w, h = A.size
        self.wins, self.panes = [], []
        self.stars = [(r.uniform(0, w), r.uniform(0, A.g * .55), r.random(), r.random() ** 2) for _ in range(w * h // 700)]
        self.town(p)
        self.street(p)
        self.cobbles(p)
        self.flank(p, True)
        self.flank(p, False)
        self.front(p, True)
        self.front(p, False)
        self.dress(p)
        self.wet = self.wet * (np.asarray(p.img).astype(int) == self.floor).all(-1)

    def lay(self, p, q, haze, k, bright=1.0, lit=1.0, clip=None):
        """Stamp another pen's drawing into this one, sunk in haze."""
        m = np.asarray(q.ca) > 0
        if clip is not None:
            m = m & clip
        em = np.asarray(q.em).astype(np.float64) / 255
        a = np.asarray(q.img).astype(np.float64) * bright
        a = a + (arr(haze) - a) * k * (1 - em[..., None] * .8)
        p.paste(m, a, 0, lit)
        e = np.asarray(p.em).copy()
        e[m] = (em[m] * 255).astype(np.uint8)
        p.em = Image.fromarray(e)
        p.ds[1] = ImageDraw.Draw(p.em)

    # ................................................................ the town behind
    def town(self, p):
        """The old town's towers against the sky, then roof behind roof."""
        A, r = self.at, random.Random(5)
        foot = A.b - 20
        dk, md, hi = "#46528e", "#5a68a8", "#8c9ad4"
        for x, y, kind in A.town:
            if kind == "keep":
                p.rect(x, y, x + 17, foot, dk, 0, .04); p.rect(x, y, x + 5, foot, md, 0, .04)
                for i in range(0, 18, 4):
                    p.rect(x + i - (i == 0), y - 3, x + i + 1, y, dk if i > 5 else md, 0, .04)
                p.line([(x, y - 3), (x, foot)], hi, 0, .04)
                p.line([(x + 9, y - 3), (x + 9, y - 13)], md, 0, .04); p.poly([(x + 9, y - 13), (x + 16, y - 11), (x + 9, y - 8)], "#8a5c94", 0, .04)
                for i in range(3):
                    p.rect(x + 8 + (i % 2) * 4, y + 6 + i * 8, x + 9 + (i % 2) * 4, y + 8 + i * 8, "#ffcf80", .55, .04)
            elif kind == "dome":
                for dx, s in ((-12, .55), (12, .55), (0, 1)):
                    rr, yy = 9 * s, y + (1 - s) * 18
                    p.rect(x + dx - rr, yy + 8, x + dx + rr, foot, dk, 0, .04); p.rect(x + dx - rr, yy + 8, x + dx - rr * .3, foot, md, 0, .04)
                    p.ell(x + dx - rr - 1, yy - rr * .6, x + dx + rr + 1, yy + 9 + rr * .6, "#50609e", 0, .04)
                    p.ell(x + dx - rr, yy - rr * .5, x + dx, yy + 8, "#7486c4", 0, .04)
                    for z in (-.62, -.2, .25, .66):
                        for i in range(int(9 * s + rr * .6)):
                            u = i / (9 * s + rr * .6)
                            p.dot(x + dx + z * rr * math.sqrt(max(0, 1 - (1 - u) ** 2)), yy - rr * .6 + i, "#a4b4ec" if z < 0 else "#6474b4", 0, .04)
                    p.line([(x + dx, yy - rr * .6), (x + dx, yy - rr * .6 - 6 * s)], hi, 0, .04); p.dot(x + dx, yy - rr * .6 - 6 * s, "#ffe0a0", .3, .04)
                    p.line([(x + dx - rr - 1, yy + 8), (x + dx + rr + 1, yy + 8)], hi, 0, .04)
                    for i in (-1, 1):
                        p.rect(x + dx + i * rr * .5, yy + 12, x + dx + i * rr * .5 + 1, yy + 15, "#ffcf80", .5, .04)
            elif kind == "spires":
                for dx, s in ((-8, 1), (8, .9)):
                    a, yy = x + dx, y + (1 - s) * 40
                    p.rect(a - 4, yy + 18, a + 4, foot, dk, 0, .04); p.rect(a - 4, yy + 18, a - 1, foot, md, 0, .04)
                    p.poly([(a - 5, yy + 18), (a, yy - 2), (a + 5, yy + 18)], dk, 0, .04); p.poly([(a - 5, yy + 18), (a, yy - 2), (a - 1, yy + 18)], md, 0, .04)
                    p.line([(a - 5, yy + 18), (a, yy - 2)], hi, 0, .04); p.line([(a, yy - 2), (a, yy - 6)], hi, 0, .04); p.line([(a - 1, yy - 4), (a + 1, yy - 4)], hi, 0, .04)
                    p.rect(a - 1, yy + 22, a + 1, yy + 28, "#303a70", 0, .04)
                p.rect(x - 6, y + 34, x + 6, foot, dk, 0, .04); p.poly([(x - 6, y + 34), (x, y + 25), (x + 6, y + 34)], md, 0, .04)
                p.ell(x - 3, y + 34, x + 3, y + 40, "#ffcf80", .55, .04); p.line([(x, y + 34), (x, y + 40)], dk, 0, .04); p.line([(x - 3, y + 37), (x + 3, y + 37)], dk, 0, .04)
        # roofs behind the street's own houses
        for row, (up, hz, k) in enumerate(((46, "#5e68a6", .62), (34, "#565c98", .40))):
            q, x = P(), A.lw - 4 + row * 9
            while x < A.rw + 6:
                ww, dy = r.randint(16, 26), r.randint(-5, 6)
                y = A.b - up + dy
                cols = (TILE, SLATE)[r.random() < .5]
                x1 = min(x + ww, V.w - 2)
                plaster(q, x, y, x1, A.b - 14, int(x))
                if r.random() < .5:  # its gable to us
                    m = (x + x1) / 2
                    for yy in range(12):
                        hw = (yy + 1) / 12 * (x1 - x) / 2
                        q.line([(m - hw, y - 12 + yy), (m + hw, y - 12 + yy)], sh((232, 214, 180), .9))
                    for s in (-1, 1):
                        q.line([(m, y - 14), (m + s * ((x1 - x) / 2 + 2), y + 1)], cols[3 if s < 0 else 1], w=2)
                    q.rect(m - 1, y - 6, m + 1, y - 3, GLOW[1] if r.random() < .6 else "#3a4468", .8 * (r.random() < .6))
                else:
                    tiles(q, y - 9, y, lambda yy, a=x, b=x1, y=y: (a - 1 + (y - yy) * .25, b + 1 - (y - yy) * .25), int(x), cols, 4, 3)
                    a = x + r.randint(3, max(4, ww - 7))
                    q.rect(a, y - 14, a + 3, y - 6, "#8a6460"); q.line([(a, y - 14), (a, y - 6)], "#b88c80"); q.line([(a - 1, y - 14), (a + 4, y - 14)], "#a89098")
                for a in range(int(x) + 3, int(x1) - 3, 7):
                    on = r.random() < .5
                    q.rect(a, y + 4, a + 2, y + 7, GLOW[1] if on else "#2c3454", .8 * on)
                x += ww + r.randint(-1, 2)
            self.lay(p, q, hz, k, .62, .05)
        self.clock(p, *A.clock)

    def clock(self, p, x, y):
        """The clock tower at the end of the lane."""
        foot = self.at.b - 30
        q = P()
        masonry(q, x - 7, y + 14, x + 7, foot, 31, row=3, wide=(3, 6))
        for i in range(int(y + 14), int(foot) + 1):
            q.rect(x + 3, i, x + 7, i, sh(STONE[1], .85))
        q.rect(x - 9, y + 12, x + 9, y + 14, STONE[3]); q.line([(x - 9, y + 14), (x + 9, y + 14)], STONE[0])
        q.rect(x - 9, y + 32, x + 9, y + 33, STONE[3])
        tiles(q, y - 4, y + 11, lambda yy: (x - 1 - (yy - y + 4) * .58, x + 1 + (yy - y + 4) * .58), 33, SLATE, 4, 3, lambda a, b: 1.15 - .05 * (a - x))
        q.line([(x, y - 5), (x, y - 11)], IRON[3]); q.line([(x - 2, y - 9), (x + 3, y - 9)], "#d8b060")
        q.ell(x - 6, y + 16, x + 6, y + 28, STONE[0]); q.ell(x - 5, y + 17, x + 5, y + 27, "#ffe8a8", .85)
        for a in range(12):
            q.dot(x + 4.4 * sin(a / 12), y + 22 - 4.4 * math.cos(TAU * a / 12), "#8a5c30", .5)
        q.line([(x, y + 22), (x, y + 18)], "#4a2c20", .4); q.line([(x, y + 22), (x + 3, y + 23)], "#4a2c20", .4)
        self.lay(p, q, "#5c68a4", .26, .74, .05)

    # ................................................................ the houses at the alley's end
    def pane(self, q, x, y, w, h, on, seed):
        """A small far window."""
        q.rect(x - 1, y - 1, x + w, y + h, WOOD[0]); q.line([(x - 1, y + h + 1), (x + w, y + h + 1)], STONE[3])
        if on:
            for j in range(h):
                q.line([(x, y + j), (x + w - 1, y + j)], mixc(GLOW[0], GLOW[2], j / h), .95)
            self.panes.append((x, y, w, h, h2(int(x), int(y), seed)))
        else:
            q.rect(x, y, x + w - 1, y + h - 1, "#36446c"); q.line([(x, y + h - 1), (x + w - 1, y)], "#6478a8")
        if w > 3:
            q.line([(x + w // 2, y), (x + w // 2, y + h - 1)], WOOD[1], .2)
        q.line([(x, y + h // 2), (x + w - 1, y + h // 2)], WOOD[1], .2)

    def street(self, p):
        A = self.at
        p.rect(A.lw, A.b - 16, A.rw, A.b, "#2c2c4c", 0, .4)
        self.lane_(p, *A.lane)
        for i, (kind, x0, x1, fl, ev, pk, cols) in enumerate(A.houses):
            q = P()
            b, floor, eave, peak = A.b, A.b - fl, A.b - ev, A.b - pk
            m = (x0 + x1) / 2
            r = random.Random(40 + i)
            masonry(q, x0 - 1, floor, x1 + 1, b, 50 + i, row=3, wide=(4, 7), moss=.05)
            plaster(q, x0 - 1, eave, x1 + 1, floor - 1, 60 + i)
            if kind == "gable":
                for y in range(int(peak), int(eave)):
                    hw = (y - peak) / (eave - peak) * (x1 - x0) / 2
                    for x in range(int(m - hw), int(m + hw) + 1):
                        q.dot(x, y, sh((240, 224, 186), .92 + .05 * math.sin(x * .7 + y)))
                beam(q, m, peak + 5, m, eave, 2); beam(q, x0 + 5, eave - 6, x1 - 5, eave - 6, 2)
                for s in (-1, 1):  # tiled verges
                    for y in range(int(peak) - 3, int(eave) + 3):
                        hw = (y - peak + 3) / (eave - peak + 3) * ((x1 - x0) / 2 + 3)
                        for k in range(4):
                            v = (3.4 if k == 0 else 2.4 if k < 3 else .4) - (s > 0) * .9 - (y % 3 == 0) * .8
                            q.dot(m + s * (hw - k), y, cols[max(0, min(4, int(v)))])
                self.pane(q, int(m) - 5, int(eave) - 14 + (eave - peak < 24) * 3, 4, 6, False, i); self.pane(q, int(m) + 2, int(eave) - 14 + (eave - peak < 24) * 3, 4, 6, i % 2 == 1, i)
            else:
                tiles(q, peak, eave + 1, lambda y: (x0 - 2 + (eave - y) * .22, x1 + 2 - (eave - y) * .22), 70 + i, cols, 5, 3, lambda x, y: 1.12 - .3 * (x - x0) / (x1 - x0), .10)
                q.line([(x0 + 2, peak), (x1 - 2, peak)], cols[4]); q.line([(x0 - 2, eave + 2), (x1 + 2, eave + 2)], WOOD[0])
                cx = x0 + (x1 - x0) * .78  # its chimney
                masonry(q, cx, peak - 9, cx + 5, peak + 5, 80 + i, BRICK, 3, (3, 5)); q.line([(cx - 1, peak - 9), (cx + 6, peak - 9)], STONE[3])
                for a in (cx + 1, cx + 4):
                    q.rect(a, peak - 12, a + 1, peak - 10, TILE[2])
                if x1 - x0 > 40:  # a dormer
                    a = x0 + 13
                    q.rect(a - 5, peak + 6, a + 5, eave - 2, (222, 206, 172)); self.pane(q, a - 2, int(peak) + 8, 5, 6, True, i)
                    q.line([(a - 7, peak + 7), (a, peak + 1), (a + 7, peak + 7)], cols[3], w=2); q.line([(a - 6, eave - 1), (a + 6, eave - 1)], WOOD[1])
            n = 3 if x1 - x0 < 36 else 4
            for k in range(n + 1):
                a = x0 + (x1 - x0) * k / n
                beam(q, a, eave + 1, a, floor, 2)
            beam(q, x0 - 2, floor, x1 + 2, floor, 3); beam(q, x0 - 1, eave + 1, x1 + 1, eave + 1, 2)
            two = floor - eave > 26  # tall ones have a floor more
            if two:
                z = (floor + eave) / 2 + 1
                beam(q, x0 - 1, z, x1 + 1, z, 2)
            for k in range(n):  # upper floor: windows, a brace between
                a, z = x0 + (x1 - x0) * k / n, (x1 - x0) / n
                if (k + i) % 2 == 0 or n == 3 and k == 1:
                    ww = 5 if z > 9 else 4
                    for y in (int(eave) + 5, int((floor + eave) / 2) + 4)[:1 + two]:
                        self.pane(q, int(a + z / 2 - ww / 2 + .5), y, ww, 7 if two else max(6, int(floor - eave) - 13), r.random() < .62, i)
                elif two:
                    for y0, y1 in ((eave + 4, (floor + eave) / 2 - 1), ((floor + eave) / 2 + 3, floor - 2)):
                        beam(q, a + 2, y1, a + z - 2, y0, 2, WOOD, .95)
                else:
                    beam(q, a + 2, floor - 2, a + z - 2, eave + 4, 2, WOOD, .95)
            shop = i == len(A.houses) - 1 and kind == "side"
            d = x0 + (x1 - x0) * (.74 if shop else .30 if i % 2 else .68)  # a door
            q.rect(d - 5, b - 13, d + 4, b, STONE[3]); q.rect(d - 4, b - 12, d + 3, b, ("#3c6c74", "#8c3c3c", "#4c6c40", "#7c5430")[i % 4])
            if shop:  # its awning down
                self.awning(q, x0 + 5, x0 + 25, floor + 3)
            q.line([(d - 1, b - 12), (d - 1, b)], WOOD[0]); q.dot(d + 2, b - 6, "#f0c860"); q.rect(d - 6, b, d + 5, b + 1, STONE[2])
            a = x0 + (x1 - x0) * (.68 if i % 2 else .22)
            if not shop:
                self.pane(q, int(a) - 3, int(b) - 13, 6, 6, i % 3 != 1, i)
            self.lay(p, q, "#4e5690", .12 if i else .06, .74 if i else .80, .42)

    def awning(self, q, x0, x1, y):
        q.rect(x0 + 1, y + 6, x1 - 1, self.at.b - 3, "#ffc870", .85); q.rect(x0 + 1, self.at.b - 4, x1 - 1, self.at.b, WOOD[2]); q.line([(x0 + 1, self.at.b - 4), (x1 - 1, self.at.b - 4)], WOOD[4])
        for a in range(int(x0) + 1, int(x1), 5):
            q.line([(a, y + 6), (a, self.at.b - 4)], WOOD[1], .1)
        for j in range(6):
            for x in range(int(x0) - j // 2, int(x1) + j // 2 + 1):
                k = ((x - int(x0) + 20) // 4) % 2
                q.dot(x, y + j, sh(("#b04850", "#e8dcc0")[k], 1.1 - .07 * j))
        for x in range(int(x0) - 2, int(x1) + 3):
            if (x - int(x0) + 20) % 4 != 3:
                q.dot(x, y + 6, sh(("#b04850", "#e8dcc0")[((x - int(x0) + 20) // 4) % 2], .7))

    def lane_(self, p, x0, x1, up):
        """A lane climbing away between the houses, under an arch, a lamp burning at its top."""
        A = self.at
        b, m = A.b, (x0 + x1) / 2
        q = P()
        q.rect(x0 - 3, b - up, x1 + 3, b, "#2c2c50")
        for y in range(int(b - up), int(b) + 1):  # walls closing in on the far end
            k = (b - y) / up
            for x in range(int(x0) - 2, int(x1) + 3):
                e = abs(x - m) / ((x1 - x0) / 2)
                v = max(0, e - .35) / .65
                j = (y * 2 + int(e * 5)) % 5 == 0 or (x + y // 3 * 2) % 6 == 0
                q.dot(x, y, sh(mixc("#8c7cb0", "#5c4c68", v), (.9 if j else 1.1) * (1 - .25 * k)))
        far = b - up * .36
        q.rect(m - 5, far - 11, m + 4, far, "#7c86c4"); q.poly([(m - 5, far - 11), (m, far - 16), (m + 5, far - 11)], "#7c86c4")  # sky-lit gap
        q.rect(m - 5, far - 4, m + 4, far, "#5a5c94")
        self.gapbox = (int(m - 5), int(far - 9), int(m + 4), int(far))
        for i in range(9):  # steps up
            k = i / 8
            y, hw = b - (b - far) * k, (x1 - x0) / 2 * (1 - k * .62)
            q.rect(m - hw, y - 1, m + hw, y + 1, mixc("#a49cb4", "#8084b0", k)); q.line([(m - hw, y + 1), (m + hw, y + 1)], mixc("#443c54", "#50548c", k))
            q.line([(m - hw, y - 1), (m + hw, y - 1)], mixc("#dcd4dc", "#b0b4e0", k))
        top = b - up
        for a in range(int(x0) - 2, int(x1) + 3):  # the arch, a room with a window over it
            u = (a - m) / ((x1 - x0) / 2)
            ay = top + 17 - 9 * math.sqrt(max(0, 1 - min(1, u * u)))
            for y in range(int(top), int(ay) + 1):
                j = (y - int(top)) % 4 == 3 or (a + (y - int(top)) // 4 * 3) % 7 == 0
                q.dot(a, y, STONE[1] if j else STONE[3 if y > ay - 2 else 2])
        q.rect(x0 - 3, top - 2, x1 + 3, top, STONE[3]); q.line([(x0 - 3, top + 1), (x1 + 3, top + 1)], STONE[0])
        self.lanelamp = (m, top + 14)
        q.line([(m, top + 8), (m, top + 12)], IRON[0]); q.rect(m - 1, top + 12, m + 1, top + 15, GLOW[0], .95)
        self.lay(p, q, "#4e5690", .10, .78, .55)

    # ................................................................ the ground
    def foot(self):
        """Where the walls meet the ground, per column."""
        A = self.at
        x = np.arange(V.w, dtype=np.float64)
        kl, kr = np.clip((x - A.lw) / A.side, 0, 1), np.clip((A.rw - x) / A.side, 0, 1)
        return A.g + (A.b - A.g) * np.minimum(kl, kr)

    def cobbles(self, p):
        A = self.at
        w, h = A.size
        X, Y, cx = V.X, V.Y, A.lane[0] + 13
        rgb, wet = V.zeros(), np.zeros((h, w))
        y, row = float(A.b) + 1, 0
        while y < h:
            k = (y - A.b) / (h - A.b)
            s = .62 + .62 * k
            rh, sw = max(3.0, 5.4 * s), 11.0 * s
            m = (Y >= int(y)) & (Y < int(y + rh))
            a = (X - cx) / sw + .5 * (row % 2) + .18 * dsin(X * .02 + row * 2.1) + 100
            q = np.floor(a)
            n = max(1, int(y + rh) - int(y))
            fa, fb = (a - q) * 2 - 1, (Y - int(y) + 1) / n * 2 - 1 - .12
            tone = h2(q, row, 3)
            v = 1.7 + 1.4 * tone - 1.05 * fb - .7 * fa * fa * (fa > 0) + .3 * (h2(X, Y, 4) - .5)
            gap = (fa * fa) ** 2 + (fb * fb) ** 2 > .58
            v = np.where(gap, .25, v)
            col = shaded(COBBLE, v)
            col = np.where((h2(q, row, 8) < .16)[..., None], col * arr("#fff0e0") / 255 * [1.08, .98, .90], col)
            rgb = np.where(m[..., None], col, rgb)
            wet = np.where(m, np.where(gap, .08, .10 + .24 * np.clip(-fb, 0, 1)), wet)
            y += rh
            row += 1
        ft = self.foot()[None, :]
        n = fbm(77, X, Y * 2.2, 26, 12, 3)  # damp patches, moss in the joints
        rgb = rgb * (.80 + .34 * n)[..., None]
        shade = np.clip((Y - ft) / 5, 0, 1) * .45 + .55
        rgb = rgb * shade[..., None]
        moss = (fbm(78, X, Y * 2, 40, 9, 2) > .60) & (h2(X, Y, 6) < .16)
        rgb = np.where(moss[..., None], arr("#4c7048") * (.7 + .5 * h2(X, Y, 7))[..., None], rgb)
        rough = 5 * (noise(79, X, Y * 3, 60, 8) - .5)
        self.pool = np.zeros((h, w), bool)
        for x0, y0, a, b in A.puddles:
            e = ((X - x0) / a) ** 2 + ((Y - y0) / b) ** 2 + rough * .22
            rim = (e < 1.35)
            rgb = np.where(rim[..., None], rgb * .62, rgb)
            self.pool |= e < 1
        rgb = np.where(self.pool[..., None], arr("#2c3050"), rgb)
        wet = np.where(self.pool, .86, wet * (.5 + 1.1 * smooth(.35, .7, n)))
        m = Y > ft
        p.paste(m, rgb, 0, 1)
        self.wet, self.floor = wet * m, np.asarray(p.img).astype(int)
        self.ft = ft

    # ................................................................ the two near houses
    def grime(self, seed):
        """Soot, damp and streaks: how bright a wall is."""
        X, Y = V.X, V.Y
        return .84 + .30 * fbm(seed, X, Y, 16, 26, 3) - .22 * smooth(.56, .8, noise(seed + 7, X, Y, 90, 60)) * noise(seed + 8, X, Y, 30, 30)

    def flank(self, p, left):
        """A house's side, going back down the alley: moonlit bricks squeezed by the distance."""
        A = self.at
        X, Y = V.X, V.Y
        x0, d = (A.lw, 1) if left else (A.rw, -1)
        f = (X - x0) * d / A.side
        m = (f >= 0) & (f <= 1)
        top = A.topl if left else A.topr
        ft = A.g + (A.b - A.g) * f
        tp = top + (A.h0 - top) * f * .26
        far = 1 - np.clip(f, 0, 1)
        u, v = np.floor((1 - far * np.sqrt(np.sqrt(far))) * A.side * 1.5), np.floor((Y - tp) / np.maximum(1, ft - tp) * (A.g - top))
        rgb, _ = brickwork(u, v, 21 if left else 22, BRICK if left else BRICK2, 7, 5, 0)
        k = self.grime(23) * (1.22 - .34 * f) * (1 - .35 * np.clip(1 - (ft - Y) / 9, 0, 1)) * (1 - .45 * np.clip(1 - (Y - tp) / 7, 0, 1))
        m &= (Y >= tp) & (Y <= ft)
        p.paste(m, rgb * k[..., None] * arr("#e8f0ff") / 255 * 1.1, 0, .9)
        n = A.side
        for i in range(n + 1):  # the verge of its roof
            y = top + (A.h0 - top) * (i / n) * .26
            for j in range(5):
                p.dot(x0 + d * i, y - 4 + j, (TILE if left else SLATE)[(4, 3, 2, 1, 0)[j]], 0, .8)

    def front(self, p, left):
        A = self.at
        X, Y = V.X, V.Y
        x0, x1, top = (0, A.lw, A.topl) if left else (A.rw, V.w - 1, A.topr)
        r = random.Random(8 + left)
        cols = BRICK if left else BRICK2
        rgb, joint = brickwork(X + (0 if left else 3), Y + 1, 11 if left else 12, cols)
        k = self.grime(13 if left else 14)
        # old render, fallen away in patches
        n = fbm(16 if left else 25, X, Y, 11, 34, 3) + .16 * (fbm(18, X, Y, 80, 6, 2) - .5) - .3 * np.clip(1 - np.minimum(X, V.w - 1 - X) / 60, 0, 1)
        cut = .66 if left else .60
        coat = n > cut
        pl = shaded(ramp("4c4450 7c7078 a4968e c4b6a4 dcd0b8"), 2.5 + 2.2 * (n - cut - .04) - .5 * (h2(X, Y, 2) < .1))
        rgb = np.where(coat[..., None], pl, rgb)
        rgb = np.where(((n > cut - .012) & ~coat)[..., None], rgb * .55, rgb)  # its broken edge throws a shadow
        toward = (X - x0) / (x1 - x0) if left else (x1 - X) / (x1 - x0)
        k = k * (.86 + .20 * toward) * (1 - .42 * np.clip(1 - (Y - top) / 10, 0, 1)) * (1 - .30 * np.clip(1 - (A.g - Y) / 12, 0, 1))
        m = (X >= x0) & (X <= x1) & (Y >= top) & (Y <= A.g)
        p.paste(m, rgb * k[..., None], 0, 1)
        lit = lambda x, y: (.80 + .16 * ((x - x0) if left else (x1 - x)) / (x1 - x0)) * (1 - .3 * max(0, 1 - (A.g - y) / 6))
        masonry(p, x0, A.g - 17, x1, A.g, 17 + left, row=6, wide=(9, 15), lit=lit, moss=.14)  # a stone foot, a string course
        p.rect(x0, A.g - 19, x1, A.g - 18, sh(STONE[3], .86)); p.line([(x0, A.g - 19), (x1, A.g - 19)], sh(STONE[4], .92)); p.line([(x0, A.g - 16), (x1, A.g - 16)], sh(STONE[0], .8))
        q, y = (x1 if left else x0), A.g - 20  # corner stones
        i = 0
        while y > top + 2:
            hh, w = 7, (11, 7)[i % 2]
            b = r.choice((2, 2.4, 2.8))
            for yy in range(int(max(top, y - hh + 1)), int(y) + 1):
                for z in range(w):
                    x = q - z if left else q + z
                    v = 0 if yy == y or z == w - 1 else b + (yy == y - hh + 1) + .5 * (z == 0) - .6 * (r.random() < .12)
                    p.dot(x, yy, sh(STONE[max(0, min(4, int(v + .5)))], .92))
            y -= hh
            i += 1
        self.eaves(p, x0, x1, top, left)

    def eaves(self, p, x0, x1, top, left):
        """The foot of its roof: tiles, rafter ends, a gutter."""
        cols = TILE if left else SLATE
        a, b = (0, x1 + 4) if left else (x0 - 4, V.w - 1)
        tiles(p, top - 10, top - 2, lambda y: (a, b - (top - y) * .3) if left else (a + (top - y) * .3, b), 90 + left, cols, 7, 3, lambda x, y: .92 + .16 * ((x - x0) if left else (x1 - x)) / (x1 - x0), .12)
        z = (b - 5, a) if left else (a + 5, b)
        p.line([(min(z), top - 11), (max(z), top - 11)], cols[3])  # the ridge
        for x in range(int(min(z)), int(max(z)), 9):
            p.rect(x, top - 12, x + 6, top - 11, cols[3]); p.line([(x, top - 12), (x + 6, top - 12)], cols[4])
        p.rect(a, top - 1, b, top, IRON[2]); p.line([(a, top - 1), (b, top - 1)], IRON[3]); p.line([(a, top + 1), (b, top + 1)], IRON[0])
        for x in range(int(x0) + 4, int(x1) - 2, 9):
            p.rect(x, top + 2, x + 2, top + 5, WOOD[2]); p.line([(x, top + 2), (x, top + 5)], WOOD[3]); p.line([(x, top + 6), (x + 2, top + 6)], WOOD[0])

    def window(self, p, x, y, w, h, on, col, box=True, shut=True):
        """A near window: stone lintel and sill, leaded panes, curtains, shutters, a box of flowers."""
        r = random.Random(x * 7 + y)
        for a in range(x - 4, x + w + 4):  # lintel of set stones
            u = (a - x - w / 2) / (w / 2 + 4)
            for j in range(5):
                p.dot(a, y - 7 + j + 2 * u * u, STONE[1 if (a - x + 40) % 5 == 0 or j == 4 else 4 if j == 0 else 3])
        p.rect(x - 2, y - 2, x + w + 1, y + h + 1, WOOD[1]); p.line([(x - 2, y - 2), (x + w + 1, y - 2)], WOOD[0]); p.line([(x - 2, y - 2), (x - 2, y + h + 1)], WOOD[3])
        for j in range(h):
            for i in range(w):
                if on:
                    k = min(1, (abs(i - w * .5) / w * 1.1 + abs(j - h * .62) / h * .9))
                    cur = min(i, w - 1 - i) < 3 + 2 * (1 - j / h) ** 2 + (j < 3) * 9
                    cc = mixc("#e07838", "#a84428", (i % 3) / 3) if cur else mixc(GLOW[0], GLOW[2], k)
                    p.dot(x + i, y + j, cc, .78 if cur else .97)
                else:
                    p.dot(x + i, y + j, "#8c9cd0" if (i + j) % 11 < 2 and i + j < w else "#3c4874" if i + j < w * 1.2 else "#262c4c")
        self.bars(p, x, y, w, h)
        p.rect(x - 5, y + h + 2, x + w + 4, y + h + 4, STONE[3]); p.line([(x - 5, y + h + 2), (x + w + 4, y + h + 2)], STONE[4]); p.line([(x - 5, y + h + 5), (x + w + 4, y + h + 5)], sh(BRICK[0], .8))
        if shut:
            for s, a in ((0, x - 11), (1, x + w + 3)):
                if a < 0:
                    continue
                p.rect(a, y - 2, a + 7, y + h + 1, sh(col, .85 if s else 1)); p.line([(a, y - 2), (a, y + h + 1)], sh(col, 1.4)); p.line([(a + 7, y - 2), (a + 7, y + h + 1)], sh(col, .5)); p.line([(a, y - 2), (a + 7, y - 2)], sh(col, 1.4))
                for z in range(y + 1, y + h, 2):
                    if abs(z - y - h // 2) > 1:
                        p.line([(a + 2, z), (a + 5, z)], sh(col, .60))
                for z in (y + 2, y + h - 3):
                    p.line([(a if s else a + 4, z), (a + 3 if s else a + 7, z)], IRON[1])
        if box:
            p.rect(x - 1, y + h + 1, x + w, y + h + 5, WOOD[2]); p.line([(x - 1, y + h + 1), (x + w, y + h + 1)], WOOD[4]); p.line([(x - 1, y + h + 5), (x + w, y + h + 5)], WOOD[0])
            for a in range(x - 2, x + w + 2):
                for _ in range(2):
                    p.dot(a, y + h + r.randint(-3, 1), r.choice(IVY))
                if r.random() < .22:
                    for z in range(r.randint(2, 6)):
                        p.dot(a, y + h + 2 + z, IVY[1 + z % 2])
                if r.random() < .42:
                    z = y + h - r.randint(1, 4)
                    f = r.choice(("#f06078", "#ffd468", "#f4f0ff", "#c088f0"))
                    p.rect(a, z, a + 1, z + 1, f); p.dot(a, z, mixc(f, "#ffffff", .5))
        if on:
            self.wins.append((x, y, w, h))

    def bars(self, p, x, y, w, h):
        for a in (w // 3, w - 1 - w // 3):
            p.line([(x + a, y), (x + a, y + h - 1)], WOOD[1], .12)
        for a in (h // 3, h * 2 // 3):
            p.line([(x, y + a), (x + w - 1, y + a)], WOOD[1], .12)

    # ................................................................ what stands about
    def dress(self, p):
        A = self.at
        r = random.Random(61)
        if A.ivyr:
            x, w, h = A.ivyr
            self.creeper(p, x, A.g, w, h, 5, A.rw + 9)
        x, w, h = A.ivyl
        self.creeper(p, x, A.g, w, h, 2, 1, A.lw - 8)
        wide = A is Wide
        self.window(p, *A.winl, on=True, col="#4c7c80", shut=wide)
        self.window(p, *A.winr, on=True, col="#7c4c60", shut=wide)
        self.shutup(p, *A.dark)
        # the drainpipe and what hangs on the walls
        x = A.pipe
        p.rect(x - 1, A.topl + 1, x + 2, A.g - 18, IRON[2]); p.line([(x - 1, A.topl + 1), (x - 1, A.g - 18)], IRON[3]); p.line([(x + 2, A.topl + 1), (x + 2, A.g - 18)], IRON[0])
        for y in range(A.topl + 8, A.g - 20, 22):
            p.rect(x - 2, y, x + 3, y + 1, IRON[3]); p.line([(x - 2, y + 2), (x + 3, y + 2)], IRON[0])
        for i, at in enumerate((A.poster, A.posterr)):
            if at:
                self.bill(p, at[0], at[1], i)
        if A.cellar:
            x, y = A.cellar
            p.rect(x - 2, y - 2, x + 17, y + 10, STONE[1]); p.line([(x - 2, y - 2), (x + 17, y - 2)], STONE[4])
            for j in range(9):
                p.line([(x, y + j), (x + 15, y + j)], mixc("#ffb050", "#8a3c20", j / 9), .8)
            for a in range(x + 1, x + 16, 3):
                p.rect(a, y, a, y + 8, IRON[0])
        self.doorway(p, A.door, A.g)
        self.bracket(p)
        for x, y, s in A.barrels:
            self.barrel(p, x, y, s)
        for i, (x, y, s) in enumerate(A.crates):
            self.crate(p, x, y, s, i)
        for x, y, s in A.sacks:
            self.sack(p, x, y, s)
        for _ in range(26):  # weeds along the foot of the walls
            x = r.randint(4, V.w - 5)
            if A.lw < x < A.rw or abs(x - A.door) < 16:
                continue
            for a in (-1, 0, 1):
                p.line([(x, A.g + 1), (x + a * 2, A.g - r.randint(1, 4))], r.choice(("#3c6440", "#5c8c50", "#88ac60")), 0, 1)

    def creeper(self, p, x, y, w, h, seed, x0=1, x1=999):
        """Ivy, leaf by leaf: shadow first, then lit leaves."""
        r = random.Random(seed)
        stems = [(x + r.uniform(-.4, .4) * w, r.uniform(.6, 1.0)) for _ in range(5)]
        pts = []
        for a, k in stems:
            q = a
            for i in range(int(h * k)):
                q += r.uniform(-.9, .9)
                sp = w * .22 * (1 - i / (h * k)) ** .6 + 1.2
                for _ in range(2):
                    pts.append((q + r.gauss(0, 1) * sp, y - i + r.randint(-1, 1)))
        for a, b in pts:
            if x0 <= a < min(x1, V.w - 2):
                p.rect(a, b + 1, a + 1, b + 1, "#14202c")
        for a, b in pts:
            if x0 <= a < min(x1, V.w - 2):
                k = r.random()
                p.rect(a, b, a + 1, b, IVY[0 if k < .25 else 1 if k < .60 else 2 if k < .92 else 3])
                if k > .75:
                    p.dot(a, b - 1, IVY[2 if k < .92 else 3])

    def shutup(self, p, x, y, w, h):
        """The dark window: a casement left ajar, a rope down to it from the eaves."""
        self.window(p, x, y, w, h, on=False, col="#5c5478", box=False, shut=self.at is Wide)
        p.rect(x + w // 2 + 1, y, x + w - 1, y + h - 1, "#10101c")  # this half stands open
        p.poly([(x + w, y - 1), (x + w + 5, y + 2), (x + w + 5, y + h + 3), (x + w, y + h)], "#4c5c8c")
        p.line([(x + w, y - 1), (x + w + 5, y + 2), (x + w + 5, y + h + 3), (x + w, y + h)], WOOD[3]); p.line([(x + w, y + h // 2), (x + w + 5, y + h // 2 + 3)], WOOD[2]); p.line([(x + w + 2, y + 3), (x + w + 3, y + h // 2)], "#90a4dc")

    def bill(self, p, x, y, i):
        """A WANTED bill, curling at a corner."""
        p.rect(x + 1, y + 1, x + 14, y + 18, sh(BRICK[0], .7)); p.rect(x, y, x + 13, y + 17, "#e8d8a8"); p.line([(x, y), (x + 13, y)], "#fff4d0")
        for a in range(x + 2, x + 12, 2):
            p.rect(a, y + 2, a, y + 3, "#8a3428")
        p.rect(x + 3, y + 5, x + 10, y + 11, "#c4a878")
        p.ell(x + 3, y + 5, x + 10, y + 13, "#3c2c48"); p.rect(x + 5, y + 7, x + 8, y + 10, "#f0c8a0"); p.rect(x + 5, y + 8, x + 8, y + 8, "#241828"); p.dot(x + 6, y + 8, "#f8f0e0"); p.dot(x + 8, y + 8, "#f8f0e0"); p.rect(x + 3, y + 11, x + 10, y + 12, "#8c3440")
        p.line([(x + 3, y + 14), (x + 10, y + 14)], "#8a7450"); p.line([(x + 4, y + 16), (x + 9, y + 16)], "#c8962c")
        p.poly([(x + 13, y + 17), (x + 10, y + 17), (x + 13, y + 14)], "#a8946c"); p.dot(x + 6, y, "#a04040")

    def doorway(self, p, x, g):
        """The thieves' door: oak and iron in an arch of stone, a peephole that slides, two worn steps."""
        w, top = 11, g - 37
        for a in range(-w - 5, w + 6):
            for y in range(top - 5, g + 1):
                yy = min(0, y - (top + w))
                d = math.sqrt(a * a + yy * yy)
                if d < w + 5.4 and 0 <= x + a < V.w:
                    if d >= w + .4:
                        an = math.atan2(-yy, a) * 11 if yy < 0 else (y // 6) * 1.0 + (a > 0) * .5
                        fr = an % 1
                        edge = (fr < .16) if yy < 0 else (y % 6 == 0)
                        p.dot(x + a, y, sh(STONE[0 if edge or d > w + 4.6 else 4 if d < w + 1.4 and a < 0 else 3 if int(an) % 2 else 2], .95))
                    else:
                        z = (a + w) % 5
                        v = (3 if z == 0 else 0 if z == 4 else 2) - (1 if (y * 3 + (a + w) // 5 * 7) % 13 == 0 else 0)
                        p.dot(x + a, y, sh(ramp("241620 3e2830 5c3e3c 80584a a87c5c")[max(0, v)], .8 + .25 * (d < w - 1)))
        for y in (g - 27, g - 9):  # strap hinges
            p.rect(x - w + 1, y, x + 5, y + 1, IRON[2]); p.line([(x - w + 1, y), (x + 5, y)], IRON[3]); p.ell(x + 5, y - 1, x + 7, y + 2, IRON[2])
            for a in range(x - w + 2, x + 5, 4):
                p.dot(a, y, "#a8a8c0")
        p.ell(x + 5, g - 18, x + 9, g - 13, IRON[3]); p.ell(x + 6, g - 17, x + 8, g - 14, "#4a3034"); p.rect(x + 6, g - 19, x + 8, g - 18, "#d8a848")
        self.hatch = (x - 5, g - 23)
        p.rect(x - 6, g - 24, x + 4, g - 19, IRON[1]); p.rect(x - 5, g - 23, x + 3, g - 20, IRON[2]); p.line([(x - 6, g - 24), (x + 4, g - 24)], IRON[3])
        for i in range(2):
            a = w + 5 + i * 3
            p.rect(x - a, g + 1 + i * 2, x + a, g + 2 + i * 2, STONE[2]); p.line([(x - a, g + 1 + i * 2), (x + a, g + 1 + i * 2)], STONE[4])
            p.rect(x - 5, g + 1 + i * 2, x + 4, g + 1 + i * 2, STONE[3])
        p.line([(x - 19, g + 5), (x + 19, g + 5)], COBBLE[0])

    def bracket(self, p):
        """The ironwork: the lantern's arm and the sign's."""
        A = self.at
        x, y = A.lw, A.lamp
        p.rect(x - 1, y - 6, x + 1, y + 8, IRON[1]); p.line([(x + 1, y - 6), (x + 1, y + 8)], IRON[3])
        p.rect(x, y - 1, x + 15, y, IRON[1]); p.line([(x, y - 1), (x + 15, y - 1)], IRON[3])
        for i in range(10):  # a scroll under it
            k = i / 9
            p.dot(x + 2 + k * 9, y + 7 - 6 * math.sqrt(k), IRON[2]); p.dot(x + 2 + k * 9, y + 8 - 6 * math.sqrt(k), IRON[0])
        p.ell(x + 14, y - 3, x + 17, y, IRON[2]); p.dot(x + 15, y - 3, "#c89848")
        x, y = A.sign
        a = x - 10 if A is Wide else A.rw
        p.rect(min(a, x + 10), y, max(a, x + 10), y + 1, IRON[1]); p.line([(min(a, x + 10), y), (max(a, x + 10), y)], IRON[3])
        if A is not Wide:
            p.rect(x - 10, y, x + 10, y + 1, IRON[1]); p.line([(x - 10, y), (x + 10, y)], IRON[3])
        for q in (x - 10, x + 10):
            p.ell(q - 1, y - 1, q + 1, y + 1, IRON[2])

    def barrel(self, p, x, y, s=1.0):
        h, w = int(23 * s), 9 * s
        p.ell(x - w - 2, y - 2, x + w + 3, y + 3, COBBLE[0])
        for j in range(h + 1):
            k = j / h
            hw = w * (.80 + .22 * math.sin(math.pi * k))
            for i in range(-int(hw), int(hw) + 1):
                u = i / hw
                hoop = any(abs(k - z) < .045 for z in (.10, .32, .70, .92))
                st = math.sin((math.asin(max(-1, min(1, u))) * 5.4 + .4)) if abs(u) < 1 else 0
                v = 3.2 - 2.0 * abs(u + .28) ** 1.3 - (1.3 if abs(st) < .16 else 0)
                p.dot(x + i, y - h + j, (IRON if hoop else WOOD)[max(0, min(3 if hoop else 4, int(v + (.3 if hoop else .5))))])
        hw = w * .80
        p.ell(x - hw, y - h - 3, x + hw, y - h + 2, WOOD[3]); p.ell(x - hw + 1, y - h - 2, x + hw - 1, y - h + 2, "#28305c")  # rainwater to the brim
        p.line([(x - hw * .5, y - h), (x + hw * .3, y - h)], "#8ca0e0")
        self.brim = (x, y - h) if not hasattr(self, "brim") else self.brim

    def crate(self, p, x, y, s, i):
        p.line([(x - 1, y + 1), (x + s + 3, y + 1)], COBBLE[0], w=2)
        cols = ramp("3c2620 6a4630 94683e bc8c54 e4bc80")
        p.poly([(x, y - s), (x + 3, y - s - 4), (x + s + 3, y - s - 4), (x + s, y - s)], cols[3]); p.line([(x + 3, y - s - 4), (x + s + 3, y - s - 4)], cols[4])  # its lid
        p.line([(x + 6, y - s - 3), (x + 4, y - s - 1)], cols[1]); p.line([(x + s // 2 + 3, y - s - 3), (x + s // 2 + 1, y - s - 1)], cols[1])
        p.poly([(x + s, y - s), (x + s + 3, y - s - 4), (x + s + 3, y - 4), (x + s, y)], cols[1])
        for j in range(s + 1):
            for a in range(s + 1):
                e = min(a, s - a, j, s - j)
                di = abs(a - j) if i % 2 else abs(a - (s - j))
                if e < 3:
                    v = 4 if j == 0 or a == 0 else 1 if e == 2 else 3
                elif di < 2:
                    v = 3.4 - di
                else:
                    v = 0 if (j % 4) == 3 else 1.7 + .5 * h2(a // 5, j // 4, i)
                p.dot(x + a, y - s + j, cols[int(v)])
        for a, b in ((1, 1), (s - 1, 1), (1, s - 1), (s - 1, s - 1)):
            p.dot(x + a, y - s + b, IRON[0])
        if s > 14:  # a guild's brand on it
            p.ell(x + s // 2 - 3, y - s // 2 - 3, x + s // 2 + 3, y - s // 2 + 3, cols[1]); p.ell(x + s // 2 - 2, y - s // 2 - 2, x + s // 2 + 2, y - s // 2 + 2, cols[3]); p.dot(x + s // 2, y - s // 2, cols[0])

    def sack(self, p, x, y, s):
        cl = ramp("3c3038 6c5648 98805c c0a878 e4d4a4")
        p.ell(x - 9 * s, y - 2, x + 10 * s, y + 2, COBBLE[0])
        for j in range(int(18 * s)):
            k = j / (18 * s)
            hw = s * (9.4 * math.sin(min(1, (k + .06) * 1.15) * math.pi * .62) if k > .16 else 3.2 - k * 8)
            for i in range(-int(hw), int(hw) + 1):
                u = i / max(1, hw)
                v = 3.3 - 1.5 * abs(u + .3) - .9 * k + .8 * math.sin(i * .55 + j * .12 + x) * (k > .2) - .5 * (h2(i, j, 3) < .12)
                p.dot(x + i, y - 18 * s + j, cl[max(0, min(4, int(v + .5)))])
        p.line([(x - 3 * s, y - 15 * s), (x + 3 * s, y - 15 * s)], "#8c3440"); p.line([(x + 2 * s, y - 15 * s), (x + 5 * s, y - 12 * s)], "#c05058")
        if s >= 1:  # loot spilling out
            for a, b in ((-11, 1), (-13, 2), (-9, 2), (-15, 1)):
                p.rect(x + a, y + b, x + a + 1, y + b, "#ffd868", .25); p.dot(x + a, y + b - 1, "#fff4b8", .3)

    # ---------------------------------------------------------------- what moves
    def sky(self, t):
        A = self.at
        mx, my, mr = A.moon
        far = A.b - 26
        rgb = self.grad("#141a4c", "#22307a", "#4456a8", "#8c84c8", "#c49cc4", bottom=far)
        rgb = self.star_field(rgb, t, 1.0)
        q = np.sqrt((V.X - mx) ** 2 + (V.Y - my) ** 2)
        rgb = rgb + arr("#8ca4f0") * (np.clip(1 - q / (mr * 8.5), 0, 1) ** 2 * .62)[..., None] + arr("#c8d0ff") * (np.clip(1 - q / (mr * 2.4), 0, 1) ** 2 * .5)[..., None]
        sea = fbm(91, V.X * 5, V.Y, 24, 9, 2)
        face = arr("#fffbe8") * (1 - .16 * smooth(.50, .62, sea) - .10 * np.clip((V.X - mx + V.Y - my) / mr / 1.4, 0, 1))[..., None]
        rgb = np.where((q < mr + .3)[..., None], face, rgb)
        for i, (a, b, s) in enumerate(((-4, -3, 2.1), (3, 2, 2.6), (1, -5, 1.4), (-3, 5, 1.6), (6, -2, 1.3))):
            k = np.sqrt((V.X - mx - a) ** 2 + (V.Y - my - b) ** 2)
            rgb = np.where(((k < s) & (q < mr - .5))[..., None], arr("#d8d4d0"), rgb)
            rgb = np.where(((np.abs(k - s) < .6) & (q < mr - .5) & (V.X - mx - a + V.Y - my - b > s * .4))[..., None], arr("#fffff8"), rgb)
        return clouds(rgb, t, 311, "#3c4a94", "#a8b0ec", .50, 22, .20, y1=far, cells=6, cy=11, amount=.62)

    def dyn(self, p, t):
        A = self.at
        for x, y, w, h, ph in self.panes:  # now and then someone takes the candle away
            if ph < .34 and (t + ph * 3) % 1 < .16:
                p.rect(x, y, x + w - 1, y + h - 1, "#2c3458", 0, .4); p.line([(x, y + h // 2), (x + w - 1, y + h // 2)], WOOD[0])
        self.watch(p, t)
        x, y, w, h = self.wins[0]  # someone crosses the lit room
        k = (t * 1.25 - .1)
        if 0 < k < 1:
            a = x - 6 + (w + 12) * k
            for j in range(h - 3, 3, -1):
                hw = 2.6 if j < 9 else 1.6 if j < 10 else 4.4
                for i in range(int(a - hw), int(a + hw) + 1):
                    if x + 3 < i < x + w - 4 and not (j < 5 and abs(i - a) > 1.6):
                        p.dot(i, y + j, "#b05c2c", .72)
            self.bars(p, x, y, w, h)
        self.peep(p, t)
        self.rope(p, t)
        self.lookout(p, t)
        self.cat(p, t)
        self.rat(p, t)
        self.lantern(p, t)
        self.signboard(p, t)
        self.washing(p, t)

    def watch(self, p, t):
        """The night watch goes by at the top of the lane, lantern in hand."""
        x0, y0, x1, y1 = self.gapbox
        q = (t - .30) / .45
        if 0 < q < 1:
            x = x0 - 3 + (x1 - x0 + 6) * q
            for a, b, col, em in ((0, -8, "#50486c", 0), (0, -7, "#d8a888", 0), (0, -6, "#6c4060", 0), (0, -5, "#6c4060", 0), (0, -4, "#6c4060", 0), (0, -3, "#50486c", 0), (1, -6, "#6c4060", 0), (1, -5, "#6c4060", 0),
                                  (1, -4, "#6c4060", 0), (1, -8, "#50486c", 0), (1, -7, "#d8a888", 0), (3, -5, "#fff0a0", 1), (2, -6, "#50486c", 0), (int(t * 16) % 2, -2, "#38304c", 0), (1 - int(t * 16) % 2, -2, "#38304c", 0)):
                if x0 <= int(x) + a <= x1:
                    p.dot(int(x) + a, y1 + b + 1, col, em, .6)
        self.watchx = x0 - 3 + (x1 - x0 + 6) * q if 0 < q < 1 else None

    def peep(self, p, t):
        """The hatch slides; two eyes look left, right, blink, and it shuts."""
        x, y = self.hatch
        q = max(0.0, min(1.0, (t - .40) * 9)) * max(0.0, min(1.0, (.93 - t) * 9))
        n = int(9 * q + .5)
        if n:
            p.rect(x, y, x + n - 1, y + 3, "#0c0812")
            look = 1 if .52 < t < .66 else -1 if .66 <= t < .78 else 0
            if n > 7 and not .60 < t < .63:
                for a in (1, 5):
                    p.rect(x + a, y + 1, x + a + 2, y + 2, "#fff0c0", .9); p.rect(x + a + 1 + look, y + 1, x + a + 1 + look, y + 2, "#382010", 0)

    def rope(self, p, t):
        x, y, w, h = self.at.dark
        x += w - 4
        top = self.at.topr
        s = 1.4 * sin(t)
        for y1 in range(top - 2, y + h + 8):
            k = (y1 - top) / (y + h - top)
            p.dot(x + s * k * k + .5, y1, "#d8bc88" if y1 % 3 else "#8c6c48")
        k = (y + h + 8 - top) / (y + h - top)
        p.rect(x + s * k * k, y + h + 7, x + s * k * k + 1, y + h + 9, "#d8bc88")
        p.line([(x - 2, top - 3), (x + 2, top - 3)], IRON[3]); p.dot(x - 2, top - 2, IRON[3]); p.dot(x + 2, top - 2, IRON[3])

    def lookout(self, p, t):
        """The gang's lookout, hooded, crouched on the ridge; the cloak lifts in the wind."""
        x, y = self.at.look, self.at.topr - 12
        pal = {"b": "#a0b0f0", "k": "#3c2c60", "d": "#241a3c", "f": "#140e20", "e": ("#e8f0ff", .9), "r": "#c04858", "s": "#5c4888", "g": "#d8b060"}
        rows = ["......bss.....", ".....bskkd....", "....bskkkkd...", "....bfffkkd...", "....fefekkd...", "....bfffkkd...", ".....rrrrkd...", "....brrkkkkd..", "...bskkkkkkd..", "..bskkkkkkkkd.",
                "..bkkskkkkkkd.", ".bffkkskkkkkkd", ".bkkffkkkkkkkd", "..ddddkkkdddd."]
        turn = .15 < t < .45
        for j in range(4, 14):  # the cloak's hem, streaming
            k = (j - 4) / 10
            n = int(5 * k + 3.4 * k * (1 + dsin(np.array(TAU * (t * 2 - k * .5)))) / 2)
            for i in range(n):
                p.dot(x + 12 + i - (j < 8), y - 14 + j + int(1.2 * sin(t * 2 - i * .14)), "#4c3a78" if i % 3 else "#2c2048")
        dots(p, x, y - 13, rows, pal)
        if turn:
            p.rect(x + 4, y - 9, x + 7, y - 9, "#140e20"); p.dot(x + 4, y - 9, "#e8f0ff", .9)

    def cat(self, p, t):
        """Pads along the ridge, stops to look, pads back."""
        a, b = self.at.cat
        y = self.at.topl - 13
        go, face, walk = 0.0, 1, True
        if t < .40:
            go = t / .40
        elif t < .52:
            go, walk = 1.0, False
        elif t < .90:
            go, face = 1 - (t - .52) / .38, -1
        else:
            go, face, walk = 0.0, -1, False
        x = int(a + (b - a) * go + .5)
        k, rim = "#1c1628", "#8c9ce0"
        m = lambda dx: x + dx * face
        dark = lambda x0, y0, x1, y1, col: p.rect(min(m(x0), m(x1)), y0, max(m(x0), m(x1)), y1, col)
        dark(-5, y - 6, 5, y - 3, k); dark(-6, y - 5, -5, y - 3, k); dark(-5, y - 7, 3, y - 7, rim)
        dark(4, y - 9, 8, y - 5, k); dark(4, y - 10, 7, y - 10, rim); dark(4, y - 11, 4, y - 10, k); dark(7, y - 11, 7, y - 10, k); dark(9, y - 7, 9, y - 6, k)
        if not .44 < t < .46 and not .95 < t < .97:
            p.dot(m(7), y - 8, "#c8f070", 1)
        for i, (lx, ph) in enumerate(((-5, 0), (-3, .5), (2, .25), (4, .75))):  # legs
            s = round(1.5 * sin(t * 10 + ph)) if walk else 0
            up = 1 if walk and math.cos(TAU * (t * 10 + ph)) > .5 else 0
            p.line([(m(lx), y - 3), (m(lx + s), y - up)], k if i % 2 else "#2c2440")
        for i in range(9):  # tail
            q = i / 8
            p.dot(m(-6 - 4 * math.sin(q * 1.9)), y - 6 - q * 7 + .5, k); p.dot(m(-6 - 4 * math.sin(q * 1.9) + 1.6 * q * q * sin(t * 2 + q * .3)), y - 6 - q * 7, k if q < .8 else rim)

    def rat(self, p, t):
        """Out from behind the crates, a stop to sniff, and on."""
        a, b = self.at.rat
        q = (t - .02) / .34
        if not 0 < q < 1:
            return
        k = q * 1.6 if q < .3 else .48 if q < .5 else .48 + (q - .5) * 1.04
        f = 1 if b > a else -1
        x, y = a + (b - a) * k, self.at.g + 6
        m = lambda dx: x + dx * f
        run = not .3 < q < .5
        p.line([(m(-9), y - 1 - (int(t * 24) % 2) * run), (m(-6), y), (m(-4), y - 1)], "#a87888")
        p.ell(min(m(-4), m(2)), y - 4, max(m(-4), m(2)), y, "#5c5068"); p.ell(min(m(1), m(5)), y - 3, max(m(1), m(5)), y, "#5c5068"); p.line([(m(-3), y - 4), (m(1), y - 4)], "#a498c0")
        p.dot(m(2), y - 4, "#c890a0"); p.dot(m(4), y - 2, "#fff0a0", .9); p.dot(m(6), y - 1, "#e8a0a8")
        if run:
            p.dot(m(-3 + int(t * 24) % 2 * 2), y + 1, "#3c3448"); p.dot(m(2 - int(t * 24) % 2 * 2), y + 1, "#3c3448")

    def lantern(self, p, t):
        A = self.at
        x, y = A.lw + 13, A.lamp
        s = 1.3 * sin(t)
        cx = lambda q: x + s * q
        p.line([(x, y + 1), (cx(.3), y + 4)], IRON[2])
        a = cx(.6)
        p.poly([(a - 2, y + 5), (a + 2, y + 5), (a + 6, y + 9), (a - 6, y + 9)], IRON[1]); p.line([(a - 2, y + 5), (a - 6, y + 9)], IRON[3]); p.dot(a, y + 4, "#d8a848")
        a = cx(.9)
        p.rect(a - 5, y + 10, a + 5, y + 19, "#d87020", .75); p.ell(a - 4, y + 10, a + 4, y + 21, "#f49c38", .75); p.ell(a - 3, y + 12, a + 3, y + 20, "#ffcc68", .8); f = 1 if sin(t * 6 + .2) > 0 else 0; p.rect(a - 1, y + 14 - f, a + 1, y + 18, "#fffdf0", 1); p.dot(a, y + 13 - f, "#fffdf0", 1); p.rect(a - 1, y + 19, a + 1, y + 19, "#f4e4c0", .8)
        for q in (-5, 5):
            p.line([(a + q, y + 10), (a + q, y + 19)], IRON[1])
        a = cx(1.0)
        p.rect(a - 6, y + 20, a + 6, y + 21, IRON[1]); p.line([(a - 6, y + 20), (a + 6, y + 20)], "#c89048"); p.rect(a - 1, y + 22, a + 1, y + 23, IRON[2])
        self.lampat = (a, y + 15)

    def signboard(self, p, t):
        """The purse, painted on a board that creaks on its chains."""
        x, y = self.at.sign
        s = 1.6 * sin(t + .1)
        for q in (-7, 7):
            for j in range(5):
                p.dot(x + q + s * j / 14, y + 2 + j, IRON[3 if j % 2 else 1])
        for j in range(16):
            a = s * (j + 5) / 14
            hw = 9 if 0 < j < 13 else 8 if j == 0 else 9 - (j - 12) * 2
            for i in range(-hw, hw + 1):
                e = j in (0, 15) or abs(i) >= hw or (j > 12 and abs(i) >= hw - 2)
                v = 4 if e and (j == 0 or i < 0) else 3 if e else 1.6 + .6 * ((j * 3 + i // 7) % 5 == 0) - .6 * (j % 5 == 4)
                p.dot(x + i + a, y + 7 + j, "#d8a848" if e and (i + j) % 4 else WOOD[int(v)] if not e else "#a87830")
        a = x + s * .9
        p.ell(a - 5, y + 12, a + 5, y + 20, "#a04058"); p.ell(a - 4, y + 12, a + 1, y + 17, "#dc7080"); p.rect(a - 2, y + 9, a + 2, y + 11, "#c05068"); p.line([(a - 3, y + 11), (a + 3, y + 11)], "#ffd868")
        p.ell(a - 1, y + 14, a + 3, y + 18, "#ffd050"); p.dot(a, y + 15, "#fff8c8"); p.line([(a + 1, y + 15), (a + 1, y + 17)], "#a86c20")

    def rope_y(self, k, t):
        A = self.at
        return A.line[0] + (A.line[1] - A.line[0]) * k + (A.sag + 1.2 * sin(t)) * 4 * k * (1 - k)

    def washing(self, p, t):
        A = self.at
        for x in range(A.lw, A.rw + 1):
            y = self.rope_y((x - A.lw) / (A.rw - A.lw), t)
            p.dot(x, y, "#c8bcdc", 0, .7)
        for i, (k, kind, col) in enumerate(A.wash):
            self.garment(p, A.lw + (A.rw - A.lw) * k, k, kind, col, t, i)

    def garment(self, p, x, k, kind, col, t, i):
        """Cloth hung by its top edge, each row blown a little later than the one above; folds, a lit left, stitching."""
        A = self.at
        shapes = {"shirt": (13, 9, 6), "tunic": (17, 9, 6), "sheet": (18, 11, 0), "long": (18, 7, 3), "socks": (11, 6, 0), "scarf": (15, 4, 0)}
        h, hw, arm = shapes[kind]
        span = A.rw - A.lw
        for j in range(h):
            q = j / h
            blow = 3.2 * q * (.6 * sin(t - q * .30 + i * .21) + .4 * sin(t * 2 - q * .45 + i * .37))
            for a in range(-hw - arm, hw + arm + 1):
                u = a / hw
                inside = abs(a) <= hw
                if kind in ("shirt", "tunic"):
                    body = abs(a) <= (6 if kind == "shirt" else 6 + q * 2.6)
                    sleeve = 6 <= abs(a) <= 12 and (abs(a) - 6) * .8 <= j <= (abs(a) - 6) * .8 + 5
                    inside = (body or sleeve) and not (j < 2 and abs(a) < 3 - j)
                elif kind == "long":
                    inside = abs(a) <= 6 and (j < 7 or abs(a) >= 1 + (j - 7) * .12) or 6 < abs(a) <= 8 and 0 < j < 8
                elif kind == "socks":
                    b = abs(a) - 1
                    inside = 0 <= b < 3 or (j > 7 and 0 <= b < 5 and a > 0) or (j > 7 and -5 < a < 0 and b < 5)
                elif kind == "sheet":
                    inside = abs(a) <= hw - (j > h - 2)
                if not inside:
                    continue
                y0 = self.rope_y((x + a - A.lw) / span, t)
                fold = math.sin(a * .85 + blow * .9 + q * 1.4 + i)
                b = 1.0 + .16 * fold - .18 * u * .6 - .10 * (j < 1) + (.16 if fold > .8 else 0)
                cc = sh(col, b * .95)
                if kind == "socks" and j % 4 < 2:
                    cc = sh("#a85060", b)
                elif kind == "sheet" and j in (h - 4, h - 3):
                    cc = sh("#88a4d8", b)
                elif kind == "tunic" and (j == int(h * .55) and abs(a) < 8):
                    cc = sh("#e8c060", b)
                elif kind == "scarf" and j % 5 == 4:
                    cc = sh("#e8dcb0", b)
                elif kind == "shirt" and a == 0 and 2 < j and j % 3 == 0:
                    cc = sh("#f8e0c0", b)
                p.dot(x + a + blow, y0 + 1 + j, cc, 0, .7)
        for a in ((-hw + 2, hw - 2) if kind != "socks" else (-2, 2)):  # pegs
            y0 = self.rope_y((x + a - A.lw) / span, t)
            p.rect(x + a, y0 - 1, x + a, y0 + 1, "#e8c890", 0, .7)

    # ---------------------------------------------------------------- light and air
    def flick(self, t):
        return 1 + .07 * sin(t * 3 + .2) + .04 * sin(t * 7 + .6)

    def lights(self, t):
        A = self.at
        f = self.flick(t)
        x, y = self.lampat
        wide = A is Wide
        out = [(x, y, 104 if wide else 84, 92, LAMP, 1.75 * f, .10), (x, y, 44, 44, LAMP, .7 * f, .17 * f), (x, A.g + 6, 60, 16, LAMP, .75 * f, 0)]
        for a, b, w, h in self.wins:
            out.append((a + w / 2, b + h * .6, 40, 36, WARM, .95, .05))
        m, ly = self.lanelamp
        out.append((m, ly + 8, 30, 34, LAMP, 1.9 * (1 + .06 * sin(t * 5)), .10))
        out.append((A.houses[-1][1] + 14, A.b - 2, 30, 14, WARM, 1.0, .03))
        if self.watchx:
            out.append((self.watchx + 3, self.gapbox[3] - 4, 9, 9, LAMP, 1.6, .16))
        out.append((A.moon[0], A.moon[1] + 10, 230 if wide else 130, 130, MOON, .42, 0))
        if A.cellar:
            out.append((A.cellar[0] + 8, A.g + 3, 26, 12, WARM, .9, .03))
        out.append((A.door, A.g - 24, 34, 40, WARM, .30, 0))
        return out

    def smoke(self, rgb, x0, y0, t, col, k0, up, drift, n=8, r0=1.6):
        for i in range(n):
            q = (t + i / n) % 1
            x, y, r = x0 + q * q * drift + 2.5 * sin(q * 1.4 + t), y0 - q * up, r0 + q * 6.5
            k = np.clip(1.3 - np.sqrt((V.X - x) ** 2 + (V.Y - y) ** 2) / r, 0, 1) * k0 * (1 - q)
            rgb = rgb * (1 - k[..., None]) + arr(col) * k[..., None]
        return rgb

    def air(self, rgb, L, t):
        A = self.at
        w, h = A.size
        free = (V.X > A.lw + A.side) & (V.X < A.rw - A.side)
        smoky = rgb
        for i, (x, y) in enumerate(A.smokes):
            smoky = self.smoke(smoky, x, y, (t + i * .3) % 1, "#a8a8dc", .42, 30, 20)
        lines = np.zeros((h, w), bool)
        rgb = np.where((free & ~lines)[..., None], smoky, rgb)
        haze = mist(rgb, L, t, 341, "#a8a0d8", A.b - 3, 9, .30, 36, 9)  # a night mist along the street
        rgb = np.where((V.X > A.lw)[..., None] & (V.X < A.rw)[..., None], haze, rgb)
        # the wet stones carry what stands over them, stretched down
        ft = self.ft
        dep = np.clip(V.Y - ft, 0, 99)
        k = np.where(self.pool, 3.2, 3.6)
        wob = np.floor((.6 + dep * .05) * dsin(V.Y * 1.7 - TAU * t * 2 + 2 * dsin(V.X * .08 + TAU * t)) + .5).astype(int)
        soft = sum(np.roll(rgb, s, 0) for s in (-3, -1, 0, 1, 3)) / 5
        sy = np.clip(ft - dep * k, 0, h - 1).astype(int)
        ref = soft[sy, np.clip(V.X.astype(int) + wob, 0, w - 1)]
        ref = np.where(self.pool[..., None], ref * arr("#d0dcff") / 255 + 16, ref * 1.05)
        x, _ = self.lampat
        path = dexp(-((V.X - x) / 15) ** 2) * .85 * self.flick(t)
        ref = ref + arr("#ffb050") * (path * (.65 + .35 * dsin(V.Y * 2.1 + TAU * t * 2 + V.X * .3)))[..., None]
        path = dexp(-((V.X - A.moon[0]) / 17) ** 2) * .75
        ref = ref + arr("#c0d0ff") * (path * (.55 + .45 * dsin(V.Y * 2.6 - TAU * t * 2 + V.X * .4)))[..., None]
        for i, (x0, y0, a, b) in enumerate(A.puddles):  # drips ringing the puddles
            q = (t * 2 + i * .37) % 1
            d = np.sqrt((V.X - x0 - (i % 3 - 1) * a * .3) ** 2 + ((V.Y - y0) * 3.4) ** 2)
            ref = ref + (np.abs(d - q * a * .8) < 1.1)[..., None] * self.pool[..., None] * 90.0 * (1 - q)
        rgb = rgb * (1 - self.wet[..., None]) + ref * self.wet[..., None]
        rgb = mist(rgb, L, t, 342, "#8c88c8", h - 8, 9, .16, 44, 7)
        mx, my, mr = A.moon
        return rays(rgb, mx, my, "#8ca0e8", .13, t, 1.1, 18, 130 if A is Wide else 120, .6)

    def post(self, d, t):
        A = self.at
        x, y = self.lampat
        for i in range(5):  # moths round the lantern
            a = t * (1 if i % 2 else 2) + i * .21
            q = (x + (8 + i * 1.6) * sin(a), y - 1 + (6 + i) * sin(a * 2 + i * .3) * .8)
            col = (255, 236, 180) if sin(t * 12 + i * .4) > 0 else (190, 150, 110)
            d.point(q, fill=col); d.point((q[0] + 1, q[1] - (sin(t * 12 + i * .4) > 0)), fill=col)
        for i in range(3):  # bats across the moon
            q = (t + i * .085) % 1
            z = 128 if A is Wide else 92
            bx, by = A.moon[0] + z * (.48 - q), A.moon[1] - 6 + (i * 7) % 11 + 4 * sin(q * 2 + i * .3)
            f = 1 if sin(t * 10 + i * .3) > 0 else -1
            if .06 < q < .94:
                for a, b in ((0, 0), (-1, -f), (1, -f), (-2, 0 if f > 0 else 1), (2, 0 if f > 0 else 1), (-3, 1 if f > 0 else 2), (3, 1 if f > 0 else 2)):
                    d.point((bx + a, by + b), fill=(26, 24, 60))
        q = (t * 2) % 1  # the gutter drips into the barrel
        bx, by = self.brim
        if q < .6:
            z = A.pipe if A is Wide else bx
            yy = A.g - 17 + (by - A.g + 17) * (q / .6) ** 2 if A is Wide else by - 24 + 24 * (q / .6) ** 2
            d.point((min(z, bx + 5), yy), fill=(190, 206, 255))
        r = random.Random(4)
        for i in range(10 if A is Wide else 7):  # motes in the lantern's light
            q = (t + r.random()) % 1
            a, b = x + r.uniform(-34, 40) + 5 * sin(q + i * .3), y + 40 - 60 * q
            if .1 < q < .9 and a > 0 and sin(t * 3 + i * .27) > 0:
                d.point((a, b), fill=(236, 176, 110))


def view(at):
    V.use(1, at.size[0], at.size[1], 0, 0)


def frames(tall=False, only=None):
    """The loop's N frames, edges feathered."""
    at = Tall if tall else Wide
    view(at)
    try:
        s = Alley(at)
        return [feather(s.frame(i / N)) for i in (range(N) if only is None else only)]
    finally:
        V.use()
