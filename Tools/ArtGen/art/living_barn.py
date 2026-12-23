"""Husbandry's barn in living light (approved as mockups/husbandry-fancy), at the detail of the trees' places, Sailing's and
Construction's house. barn.py's barn, every thing in its place: rafters, a loft of bales and the cat's bowl with its ladder, a
loft of crocks, two high windows, two lanterns, the big door open on the yard under its shelf of jars, tools, the cows at their
rack, pigs by the trough, sheep, hens on the roost by the nest boxes, the rails along the front.

Drawn unlit with the trees' kit (living_trees_kit.py), then lit per pixel by what lights it at each look (DAY): the doorway, the
shafts from the windows, the lanterns from dusk to dawn. Wide (432x150) and tall (144x256), a 4 s loop per look: backdrops.py
writes "husbandry_living_<look>" (living_looks.py) and "..._portrait" (living_tall.py), and SkillPanel shows them at 45%, as the
trees' places. The animals are living_barn_animals.py's. The wide barn's cat walks over the loop (living_barn_cat.py, BarnCat.cs),
and so does a swallow (extra()); the upright one has the cat dozing in it. Only + - * / sqrt floor on numpy, so the art check
matches on any CPU."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import barn
from . import living_barn_animals as animals
from . import living_barn_cat as tabby
from . import living_combat as lc
from .living_combat import V, arr, fbm, noise, ridge, sin, smooth
from .living_combat_scenes import clouds, disc
from .living_construction_house import pick, sh
from .living_trees import LEAF, OAKB, lantern_glow
from .living_trees_kit import LEVELS, N, P, TAU, broad, feather, fir, grass, ground, hazed, mixc, ramp, rimmed, swayed

HOLE = (1, 2, 3)  # painted where the yard and the sky show
BOARD, TIMBER = ramp("2c1b13 442b1d 5c3d29 745135 8e6846 aa8460"), ramp("2a1810 47291a 6b4127 8d5c36 b27f4c d4a468")
RED, IRON = ramp("431812 6a251a 8f3726 b24d33 d06e47 ea9a68"), ramp("1c1a20 33313a 53515c 7c7c88 b0b2bc e4e6ea")
HAY, EARTH = ramp("5c3e18 85601f b0862c d2aa42 ecce68 fbea9e"), ramp("2c1d13 40291a 573a24 6f4d30 8a6540")
CLAY, CREAM = ramp("5a2a1a 86422a b05f3c d08658 eeb488"), ramp("7c6448 ac9066 d4bc8c f0e0b4 fff6d8")
BLUE, POT = ramp("22344e 34547c 4c78a8 78a4d0 b4d4ee"), ramp("241e1e 3c3434 585050 7c7474")

# amb: inside, away from any light; sun: the daylight's colour, k: its strength; lamp: how lit the lanterns are; orb: the sun
# or moon through the door (0..1 across, 0..1 up, radius, disc, halo); land: the yard's light; rim: the edges facing the door.
DAY = {
    "night": dict(sky="#0a1030 #16245a #2a427e #4a6aa4", amb=(.42, .43, .68), sun=(.52, .66, 1.0), k=.50, lamp=1.0, orb=(.40, .74, 5, "#f4f0dc", "#7c98e0", .55),
                  cloud=("#24305c", "#6078b0", .54, .7), land=(.40, .50, .82), haze="#40589a", rim="#9cb8f0", rk=.35, stars=1.0),
    "dawn": dict(sky="#5a6cb8 #a088c4 #f0a8a8 #ffdca4", amb=(.70, .62, .70), sun=(1.0, .76, .64), k=.85, lamp=.45, orb=(.14, .20, 6, "#fff4d0", "#ffb890", .8),
                 cloud=("#a07cb0", "#ffd0c0", .50, .85), land=(.88, .78, .84), haze="#e8b4b4", rim="#ffd0b0", rk=.45, stars=.12),
    "day": dict(sky="#3a84d0 #62a8e6 #9cd0f0 #dcf2ec", amb=(.90, .83, .75), sun=(1.0, .90, .62), k=1.0, lamp=0, orb=(.46, .80, 6, "#fffff0", "#fff0b4", .34),
                cloud=("#a8c8e4", "#ffffff", .48, .95), land=(1.04, 1.04, .98), haze="#b4d8e0", rim="#fff0bc", rk=.50, stars=0),
    "dusk": dict(sky="#3a2e74 #8a4486 #e46a60 #ffb85c", amb=(.64, .50, .56), sun=(1.0, .60, .36), k=.95, lamp=.85, orb=(.84, .24, 7, "#fff0b4", "#ff9450", .95),
                 cloud=("#7c4478", "#ffa480", .48, .9), land=(.80, .60, .62), haze="#e08868", rim="#ffb070", rk=.50, stars=.10),
}


class Wide:
    size, floor = (432, 150), 128            # floor: where it meets the wall
    beam, roof = (24, 32), 26                # the tie beam, the rafters' foot
    door, hz = (196, 52, 236, 128), 103      # the opening; the yard's horizon
    leaf, shelf = 20, (183, 249, 40)
    windows, lean, land = ((70, 39), (350, 39)), (26, -26), (134, 134)
    lanterns = ((120, 32), (300, 32))
    loft = ((0, 121, 56), (329, 432, 62))    # x0, x1, floor's height
    bales = ((4, 56), (25, 56), (46, 56), (14, 43), (35, 43), (394, 62), (415, 62))
    ladder, posts = (125, 136, 52), ((99, 60), (333, 66))
    bowl, crocks, cat = (90, 56), (332, 62), None
    rack, trough, mud = (14, 84, 92), (139, 116, 33), (166, 133, 30, 5)
    nests, roost = (338, 80, 3), (330, 404, 112)
    walls = (101, 137, 191, 239, 323)
    rails, gate = ((0, 194), (239, 432)), (293, 321)
    stakes = (2, 51, 100, 136, 189, 239, 287, 323, 366, 409)
    rail, foot = (125, 132), 139
    cows, pigs = ((44, 131, 0, 0.0), (85, 133, 1, .37)), True
    sheep = ((286, 127, 0, .7, False, True), (263, 133, 0, 0.0, False, False), (304, 133, 1, .45, True, False))
    hens = ((342, 0.0, "red", False), (360, .23, "white", True), (381, .46, "brown", False), (398, .69, "red", True))
    roam = ((214, 144, 7, .1, "white"), (378, 132, 6, .6, "red"))
    aisle = (200, 232, 178, 254)
    glow, spill = (170, 100), 26


class Tall:
    size, floor = (144, 256), 212
    beam, roof = (33, 42), 35
    door, hz = (50, 118, 94, 212), 178
    leaf, shelf = 13, None
    windows, lean, land = ((66, 56),), (8,), (91,)
    lanterns = ((116, 42),)
    loft = ((0, 144, 92),)
    bales = ((4, 92), (25, 92), (14, 79), (100, 92), (121, 92))
    ladder, posts = (10, 22, 86), ()
    bowl, crocks, cat = None, None, (80, 92)
    rack = trough = mud = nests = None
    roost = (108, 144, 186)
    walls, rails, gate = (), ((0, 144),), None
    stakes = (4, 48, 92, 136)
    rail, foot = (229, 237), 246
    cows, pigs, sheep = ((46, 238, 0, 0.0),), False, ()
    hens = ((116, 0.0, "red", False), (127, .23, "white", True), (138, .46, "brown", False))
    roam = ((110, 240, 6, .1, "white"),)
    aisle = (52, 92, 40, 104)
    glow, spill = (110, 110), 24


class Barn:
    def __init__(self, at, look):
        self.at, self.look, self.D = at, look, DAY[look]
        self.w, self.h = at.size
        self.r = random.Random("barn-fancy")
        self.side = (at.door[0] + at.door[2]) / 2
        self.p = P()
        self.build(self.p)
        self.front = self._front()
        self.yard = self._yard()
        self.ao = self._shade()

    # ================================================================ how things are drawn
    def paint(self, p, m, v, col, lit=1.0):
        """Fills a mask from a ramp by v (0..1), in flat tones."""
        k = np.clip(np.floor(v * len(col)), 0, len(col) - 1).astype(int)
        p.paste(m, np.array(col, np.float64)[k], 0, lit)

    def box(self, x0, y0, x1, y1):
        return (V.X >= x0) & (V.X <= x1) & (V.Y >= y0) & (V.Y <= y1)

    def dim(self, p, m, k):
        a = np.asarray(p.img).astype(np.float64)
        q = m & ~(a == np.array(HOLE)).all(-1)
        k = k if np.isscalar(k) else k[..., None]
        p.paste(q, a * (1 - (1 - k) * np.array((1, .96, .86))), 0)

    def timber(self, p, x0, y0, x1, y1, col=TIMBER, seed=1, k=0.0, ends=False):
        """A squared beam, along whichever way it is longer: lit top (or door side), grain, knots, a dark underside."""
        m = self.box(x0, y0, x1, y1)
        if x1 - x0 >= y1 - y0:
            u, a, b = (V.Y - y0) / max(1, y1 - y0), V.X, V.Y
        else:
            u, a, b = (V.X - x0) / max(1, x1 - x0), V.Y, V.X
            if (x0 + x1) / 2 < self.side:  # the door's light is to its right
                u = 1 - u
        g = noise(seed, b * 2.2 + 1.1 * lc.dsin(a * .07 + seed), a, 288, 17) - .5
        self.paint(p, m, .74 - .50 * u + g * .34 + k + (u < .08) * .10, col)
        if ends:
            for q in (x0, x1):
                p.line([(q, y0), (q, y1)], sh(col[1], .9))

    def log(self, p, x0, y, x1, r=2, col=TIMBER, seed=3, k=0.0):
        """A round rail."""
        u = (V.Y - y) / (2 * r)
        g = noise(seed, V.X, V.Y * 2, 60, 2) - .5
        wob = noise(seed + 5, V.X, 0, 26, 1) * .9
        m = self.box(x0, y - 1, x1, y + 2 * r) & (V.Y >= y - .5 + wob)
        self.paint(p, m, .86 - .72 * u + g * .30 + k, col)

    def strands(self, p, n, x0, y0, x1, y1, cols=None, ln=(2, 5), up=.35, keep=None, r=None):
        r, cols = r or self.r, cols or [HAY[i] for i in (1, 2, 3, 3, 4, 5)]
        for y in sorted(r.uniform(y0, y1) for _ in range(n)):
            x, q = r.uniform(x0, x1), r.randint(*ln)
            if keep and keep(x, y):
                continue
            p.line([(x, y), (x + q * r.choice((-1, 1)), y + r.uniform(-up, up) * q)], r.choice(cols))

    def bale(self, p, x, y, seed):
        """A bale 21 wide, its foot at y: straw on straw, two twines biting in, a lit top, stalks sticking out."""
        r, y0 = random.Random(seed), y - 13
        m = self.box(x, y0, x + 20, y - 1)
        u = (V.Y - y0) / 12
        g = noise(seed, V.X * 1.3, V.Y, 190, 1.0) - .5 + .5 * (noise(seed + 9, V.X + V.Y * 2, V.Y, 288, 2) - .5)
        v = .66 - .34 * u + g * .56 + (u < .10) * .22
        for q in (5, 15):
            v = v - .24 * (np.abs(V.X - x - q) <= 1)
        self.paint(p, m, v, HAY)
        for q in (5, 15):
            p.line([(x + q, y0), (x + q, y - 1)], "#7c4a22"); p.dot(x + q, y0 + 1, "#c88a4c"); p.dot(x + q, y0 + 6, "#a86c38")
        p.line([(x + 20, y0 + 1), (x + 20, y - 1)], HAY[1]); p.line([(x, y0 + 1), (x, y - 1)], HAY[1])
        for _ in range(9):
            e = r.random()
            a, b = (x + r.randint(0, 20), y0) if e < .6 else (x if e < .8 else x + 20, y0 + r.randint(1, 11))
            p.line([(a, b), (a + r.randint(-3, 3), b - r.randint(0, 2))], r.choice(HAY[3:]))

    def jar(self, p, x, y, w, h, col, lid="#6a4a30"):
        """A round pot or jar standing on y, shaded across."""
        u = (V.X - x) / max(1, w - 1)
        s = 1 if x > self.side else -1
        for yy in range(h):
            q = yy / max(1, h - 1)
            inset = 1 if yy in (0, h - 1) else 0
            m = self.box(x + inset, y - 1 - yy, x + w - 1 - inset, y - 1 - yy)
            self.paint(p, m, .56 + .30 * s * (.5 - u) * 2 * .8 - .10 * (1 - q), col)
        p.rect(x + 1, y - h - 1, x + w - 2, y - h - 1, lid)
        p.dot(x + (1 if s > 0 else w - 2), y - h + 2, mixc(col[-1], "#ffffff", .5))

    # ================================================================ what stands still
    def build(self, p):
        A, (w, _) = self.at, self.at.size
        self.wall(p)
        self.roof(p)
        for i, (wx, wy) in enumerate(A.windows):
            self.window(p, wx, wy)
        self.doorway(p)
        self.tools(p)
        for i, (x0, x1, y) in enumerate(A.loft):
            self.loft(p, x0, x1, y, i)
        self.floor(p)
        if A.rack:
            self.hayrack(p, *A.rack)
        if A.nests:
            self.nestboxes(p, *A.nests)
        if A.roost:
            x0, x1, y = A.roost
            for q in (x0 + 3, x1 - 5) if x1 < w else (x0 + 2,):
                self.timber(p, q, y + 3, q + 3, A.floor + 3, TIMBER, 40 + q, -.12)
            self.dim(p, self.box(x0 + 3, y + 4, x1, y + 6), .72)
            self.log(p, x0, y, x1, 1.5, TIMBER, 44)
        for i, x in enumerate(A.walls):  # the low walls between the pens
            self.dim(p, self.box(x - 3, 110, x + 7, A.floor + 5), .74)
            self.timber(p, x, 107, x + 4, A.floor + 6, TIMBER, 60 + i, -.06); p.rect(x - 1, 106, x + 5, 107, TIMBER[4]); p.line([(x - 1, 108), (x + 5, 108)], TIMBER[0])
        if A.trough:
            self.trough(p, *A.trough)

    def wall(self, p):
        """Boards, each its own tone: grain, knots, nail heads along the framing behind, dark gaps with a worn edge."""
        A, r = self.at, random.Random(11)
        y0, y1 = A.beam[1], A.floor
        x, seed = 0, 0
        while x < self.w:
            bw = r.choice((9, 10, 10, 11, 12))
            tone, off = r.uniform(-.10, .08), r.random() * 40
            m = self.box(x, 0, x + bw - 1, y1)
            u = (V.X - x) / bw
            g = noise(100 + seed % 7, V.X * 3.1 + 1.4 * lc.dsin((V.Y + off) * .06), V.Y + off, 288, 26) - .5
            g = g + .7 * (noise(120 + seed % 5, V.X * 5, V.Y + off * 2, 288, 9) - .5)
            v = .50 + tone + g * .25 - .05 * u
            v = np.where(V.X - x < 1, v + .13, v)
            self.paint(p, m, v, BOARD)
            p.line([(x + bw - 1, y0), (x + bw - 1, y1)], "#20130d")
            for _ in range(r.choice((0, 1, 1, 2))):  # knots
                kx, ky = x + r.randint(3, bw - 5), r.uniform(y0 + 12, y1 - 14)
                p.ell(kx - 1, ky - 2, kx + 2, ky + 2, BOARD[3]); p.ell(kx, ky - 1, kx + 1, ky + 1, BOARD[0])
            for ny in ((A.beam[1] + 4, 68, 106) if A is Wide else (47, 104, 160, 204)):
                for nx in (x + 2, x + bw - 4):
                    p.dot(nx, ny, "#1a1010"); p.dot(nx, ny - 1, "#8c7460")
            if r.random() < .35:  # a split up from the foot
                sx, sy = x + r.randint(2, bw - 3), y1 - r.randint(8, 24)
                p.line([(sx, y1), (sx, sy + 6), (sx + 1, sy)], BOARD[0])
            x += bw
            seed += 1
        for i in range(self.w // 9):  # damp and dust at the foot
            q = r.randint(0, self.w)
            p.line([(q, y1), (q + r.randint(-1, 1), y1 - r.randint(2, 9))], r.choice((BOARD[0], BOARD[1])))
        self.dim(p, self.box(0, y0, self.w, y1), np.clip(.72 + .28 * smooth(y0 - 2, y0 + 14, V.Y), 0, 1) * (1 - .22 * smooth(y1 - 16, y1, V.Y)))

    def roof(self, p):
        """Under the shingles: boards across, trusses over a pegged tie beam."""
        A, (b0, b1) = self.at, self.at.beam
        m = self.box(0, 0, self.w, b0)
        g = noise(140, V.X, V.Y * 2, 60, 3) - .5
        self.paint(p, m, .24 + .10 * (V.Y / b0) + g * .26 - .30 * (V.Y % 6 < 1), BOARD)
        for x in range(0, self.w, 48):  # purlins' ends
            self.dim(p, self.box(x + 20, 0, x + 26, b0), .8)
        for x in range(-40, self.w + 40, 48):
            for a, b, k in ((x, x + 31, -.04), (x + 60, x + 29, .06)):
                self.slope(p, a, -2, b, A.roof + 1, 5, k, 150 + x % 9)
        self.dim(p, self.box(0, b1 + 1, self.w, b1 + 5), .55 + .09 * (V.Y - b1))
        self.timber(p, 0, b0, self.w, b1, TIMBER, 21)
        p.line([(0, b1), (self.w, b1)], "#1c100a")
        for x in range(-40, self.w + 40, 48):  # a plate and pegs where each truss stands
            q = x + 30
            p.rect(q - 6, b0 + 1, q + 6, b1 - 1, IRON[1]); p.line([(q - 6, b0 + 1), (q + 6, b0 + 1)], IRON[3])
            for a in (-4, 0, 4):
                p.dot(q + a, b0 + 4, IRON[4])
        for x0, y0, s in ((3, b1 + 1, 1), (self.w - 4, b1 + 1, -1)) if A is Wide else ((3, b1 + 1, 1),):  # cobwebs
            for a, b in ((16, 0), (13, 7), (6, 12), (0, 15)):
                p.line([(x0, y0), (x0 + s * a, y0 + b)], "#8c8078")
            for k in (.45, .8):
                p.line([(x0 + s * a * k, y0 + b * k) for a, b in ((16, 0), (12, 6), (6, 11), (0, 15))], "#746a64")

    def slope(self, p, x0, y0, x1, y1, w, k, seed):
        """A leaning beam, lit along its upper edge."""
        n = int(y1 - y0)
        s = math.sqrt((x1 - x0) ** 2 + (y1 - y0) ** 2) / abs(y1 - y0)
        hw = w * s / 2
        r = random.Random(seed)
        for i in range(n + 1):
            x, y = x0 + (x1 - x0) * i / n, y0 + i
            for j in range(int(2 * hw) + 1):
                u = j / (2 * hw) if x1 < x0 else 1 - j / (2 * hw)
                v = .62 - .5 * u + k - .12 * smooth(12, 0, y) - (.14 if r.random() < .10 else 0)
                p.dot(x - hw + j, y, TIMBER[max(0, min(5, int(v * 6)))])
            p.dot(x + hw + 1, y, "#140b08")

    def window(self, p, x, y):
        self.timber(p, x - 3, y - 3, x + 14, y + 13, TIMBER, 31)
        p.rect(x - 1, y - 1, x + 12, y + 11, "#1c100a")
        p.rect(x, y, x + 11, y + 10, HOLE)
        p.rect(x + 5, y, x + 6, y + 10, TIMBER[1]); p.rect(x, y + 5, x + 11, y + 5, TIMBER[1])
        p.line([(x + 5, y), (x + 5, y + 10)], TIMBER[3]); p.line([(x, y + 5), (x + 11, y + 5)], TIMBER[3])
        p.rect(x - 4, y + 12, x + 15, y + 13, TIMBER[4]); p.line([(x - 3, y + 14), (x + 14, y + 14)], "#1a0f0a")

    def doorway(self, p):
        A, (x0, y0, x1, y1), lw = self.at, self.at.door, self.at.leaf
        self.dim(p, self.box(x0 - lw - 10, y0 - 6, x1 + lw + 10, y1), .72)
        for s, lx in ((-1, x0 - 5 - lw), (1, x1 + 6)):
            self.leafdoor(p, lx, y0 - 1, lx + lw - 1, y1 - 1, s)
        for a in (x0 - 5, x1 + 1):  # posts and lintel
            self.timber(p, a, y0 - 4, a + 4, y1, TIMBER, 80 + a, .02)
            p.line([(a + (4 if a < x0 else 0), y0), (a + (4 if a < x0 else 0), y1)], TIMBER[5])
        self.timber(p, x0 - 8, y0 - 6, x1 + 8, y0 - 1, TIMBER, 82, .04)
        p.line([(x0 - 8, y0), (x1 + 8, y0)], "#1a0f0a")
        for a in (x0 - 3, x1 + 3):
            p.dot(a, y0 - 4, IRON[4]); p.dot(a, y0 - 2, IRON[1])
        p.rect(x0, y0, x1, y1, HOLE)
        if A.shelf:
            a, b, y = A.shelf
            self.dim(p, self.box(a + 2, y + 3, b - 2, y + 6), .6)
            for q in (a + 5, b - 8):
                p.poly([(q, y + 3), (q + 3, y + 3), (q + 3, y + 5), (q + 1, y + 7), (q, y + 7)], TIMBER[2]); p.line([(q, y + 3), (q, y + 7)], TIMBER[4])
            self.timber(p, a, y, b, y + 2, TIMBER, 84, .12, True)
            for x, w, h, col, lid in ((199, 5, 7, ramp("24443c 3c6c5c 5c9880 94ccb0 d8f4e0"), "#c8a878"), (206, 5, 6, ramp("5c2c14 8c4c20 c07c34 e8b058 ffe098"), "#c8a878"),
                                      (229, 6, 8, ramp("34344c 50506c 747490 a0a4b8 dcdcec"), "#6a4a30"), (237, 4, 5, CLAY, "#6a4a30")):
                self.jar(p, x, y, w, h, col, lid)

    def leafdoor(self, p, x0, y0, x1, y1, s):
        """A leaf of the big door, folded back on the wall: red boards in a frame, an X brace, strap hinges."""
        self.dim(p, self.box(x0 - 2, y0 + 2, x1 + 2, y1 + 1), .55)
        g = noise(90 + s, V.X * 4, V.Y, 288, 14) - .5
        bw = 5
        self.paint(p, self.box(x0, y0, x1, y1), .40 + g * .18 + .05 * ((V.X - x0) // bw % 2) - .22 * ((V.X - x0) % bw < 1), RED)
        def bar(a, b, c_, d, w=3):  # a frame board: lit above, dark below
            n = int(max(abs(c_ - a), abs(d - b)))
            for i in range(n + 1):
                x, y = a + (c_ - a) * i / n, b + (d - b) * i / n
                for j in range(w):
                    v = (4.4, 3.5, 2.4)[min(2, j * 3 // w)] - (.9 if (i * 7 + j * 5) % 13 == 0 else 0)
                    p.dot(x if abs(c_ - a) > abs(d - b) else x + j, y + j if abs(c_ - a) > abs(d - b) else y, pick(RED, v))
                if abs(c_ - a) <= abs(d - b):
                    p.dot(x + w, y, RED[0])
                else:
                    p.dot(x, y + w, RED[0])
        ym = (y0 + y1) // 2
        for a, b in ((y0 + 3, ym - 1), (ym + 2, y1 - 3)) if y1 - y0 > 84 else ((y0 + 3, y1 - 3),):
            bar(x0 + 2, a, x1 - 4, b) if s > 0 or x1 - x0 > 15 else None; bar(x1 - 4, a, x0 + 2, b) if s < 0 or x1 - x0 > 15 else None
        for y in (y0, y1 - 2) + ((ym,) if y1 - y0 > 84 else ()):
            bar(x0, y, x1, y)
        bar(x0, y0, x0, y1); bar(x1 - 2, y0, x1 - 2, y1)
        hx = x1 if s < 0 else x0
        for y in (y0 + 8, y1 - 10):  # strap hinges
            p.rect(min(hx, hx + s * 11), y, max(hx, hx + s * 11), y + 2, IRON[1]); p.line([(hx, y), (hx + s * 11, y)], IRON[3])
            for q in (2, 6, 10):
                p.dot(hx + s * q, y + 1, IRON[5])
        p.rect(x0 + 8, ym - 5, x0 + 9, ym + 4, IRON[1]); p.dot(x0 + 8, ym - 5, IRON[4]); p.dot(x0 + 8, ym + 4, IRON[4])

    def tools(self, p):
        """Each hung on its nail, with its shadow on the boards away from the door."""
        if self.at is not Wide:
            self.rope(p, 126, 116)
            return
        def haft(x, y0, y1):
            p.line([(x - 2, y0 + 2), (x - 2, y1 + 1)], "#1c110c", w=1)
            p.line([(x, y0), (x, y1)], TIMBER[5]); p.line([(x + 1, y0), (x + 1, y1)], TIMBER[2])
        haft(150, 71, 108)  # the pitchfork
        for k in (-4, 0, 4):
            p.line([(150 + k - 1, 64), (150 + k - 1, 70)], "#1c110c"); p.line([(150 + k, 62), (150 + k, 69)], IRON[4]); p.dot(150 + k, 61, IRON[5])
        p.line([(146, 70), (154, 70)], IRON[3]); p.line([(147, 71), (153, 71)], IRON[1]); p.rect(149, 71, 152, 74, IRON[2])
        haft(163, 70, 109)  # the rake
        p.rect(157, 67, 169, 69, TIMBER[3]); p.line([(157, 67), (169, 67)], TIMBER[5])
        for k in range(157, 170, 2):
            p.line([(k, 70), (k, 72)], IRON[4]); p.dot(k - 1, 73, "#1c110c")
        self.rope(p, 290, 70)
        for q, col in ((1, "#1a100c"), (0, None)):  # the horseshoe, points up over the peg board
            for a in range(0, 41):
                th = math.pi * (.06 + .88 * a / 40)
                for rr in (6.4, 7.4, 8.4):
                    x, y = 272 + q * 2 + rr * math.cos(th) * .86, 76 + q + rr * math.sin(th)
                    p.dot(x, y, col or IRON[4 if rr > 8 else 3 if rr > 7 else 2])
        for a in (1, 2, 4, 5):
            th = math.pi * (.06 + .88 * a / 6)
            p.dot(272 + 7.4 * math.cos(th) * .86, 76 + 7.4 * math.sin(th), IRON[0])

    def rope(self, p, x, y):
        p.rect(x - 1, y - 1, x + 1, y + 2, TIMBER[4]); p.dot(x, y - 1, IRON[4])
        cols = ramp("5c3e20 86602f b48a4c dcb878 f4dca4")
        for q in (1, 0):
            for i, (rx, ry) in enumerate(((7.6, 11.5), (6.6, 11), (5.6, 10.5))):
                for a in range(90):
                    th = TAU * a / 90
                    px, py = x + rx * math.sin(th) + q * 2, y + 1 + ry - ry * math.cos(th) + q
                    p.dot(px, py, "#1a100c" if q else pick(cols, 2.6 - 1.1 * math.sin(th) * (1 if x < self.side else -1) - i * .3 + (1.0 if (a + i * 3) % 7 < 3 else -.5)))
        for i in range(5):  # the whipping, and the loose end
            p.line([(x - 2, y + 1 + i), (x + 2, y + 1 + i)], cols[3 if i % 2 else 1])
        for i in range(12):
            p.dot(x + 5 + math.sin(i * .5), y + 20 + i, cols[3 if i % 3 else 1]); p.dot(x + 6 + math.sin(i * .5), y + 20 + i, cols[1])

    def loft(self, p, x0, x1, y, side):
        """A loft: joists' ends, a thick floor, posts and braces, the bales on it and hay hanging over the edge."""
        A, r = self.at, random.Random(70 + side)
        self.dim(p, self.box(x0, y + 5, x1, y + 24), .46 + .54 * smooth(y + 5, y + 24, V.Y))
        for i, (px, py) in enumerate(A.posts):
            if x0 <= px <= x1:
                self.timber(p, px, py, px + 5, A.floor + 2, TIMBER, 72 + i, -.04)
                s = -1 if side == 0 else 1
                q = px if s < 0 else px + 5
                for k in range(15):  # the brace
                    p.line([(q + s * k, y + 18 - k), (q + s * k, y + 21 - k)], TIMBER[2]); p.dot(q + s * k, y + 18 - k, TIMBER[4]); p.dot(q + s * k, y + 22 - k, "#170d09")
        self.timber(p, x0, y, x1, y + 5, TIMBER, 75 + side, .02)
        p.line([(x0, y + 6), (x1, y + 6)], "#170d09")
        for q in range(int(x0) + 7, int(x1) - 4, 15):  # joists
            p.rect(q, y + 2, q + 4, y + 7, TIMBER[2]); p.rect(q + 1, y + 3, q + 3, y + 6, TIMBER[3]); p.dot(q + 2, y + 4, TIMBER[1]); p.line([(q, y + 8), (q + 4, y + 8)], "#170d09")
        for i, (bx, by) in enumerate(A.bales):
            if by <= y and by > y - 30 and x0 <= bx < x1:
                self.dim(p, self.box(bx - 2, by - 12, bx + 23, by), .72)
        for i, (bx, by) in enumerate(A.bales):
            if by <= y and by > y - 30 and x0 <= bx < x1:
                self.bale(p, bx, by, 170 + i)
        spans = [(bx - 2, bx + 24) for bx, by in A.bales if by == y and x0 <= bx < x1]
        for a, b in spans:  # loose hay along the foot of the bales, hanging over the boards
            for _ in range(16):
                q = r.uniform(a, b)
                p.line([(q, y - r.randint(0, 2)), (q + r.randint(-2, 2), y + r.randint(1, 6))], r.choice(HAY[2:]))
        if A.ladder and side == 0:
            self.ladder(p, *A.ladder)
        if A.bowl and side == 0:
            x, _ = A.bowl
            self.paint(p, self.box(x, y - 4, x + 9, y - 1) & ~(self.box(x, y - 1, x, y - 1) | self.box(x + 9, y - 1, x + 9, y - 1)), .72 - .4 * (V.X - x) / 10 * -1 - .16 * (V.Y - y + 4), BLUE)
            p.line([(x - 1, y - 5), (x + 10, y - 5)], BLUE[4]); p.line([(x + 1, y - 3), (x + 8, y - 3)], "#f0ece0")
            for q in (2, 4, 5, 7):
                p.dot(x + q, y - 6, ("#a86c3c", "#d49858")[q % 2])
        if A.crocks and side == 1:
            x, _ = A.crocks
            self.jar(p, x, y, 12, 11, CLAY, "#7c5434"); p.rect(x + 1, y - 12, x + 10, y - 11, "#8c6038"); p.line([(x + 1, y - 12), (x + 10, y - 12)], "#c89058"); p.rect(x + 5, y - 14, x + 6, y - 13, "#a87444")
            p.line([(x + 1, y - 7), (x + 10, y - 7)], CLAY[4]); p.line([(x + 1, y - 6), (x + 10, y - 6)], CLAY[1])
            self.jar(p, x + 14, y, 9, 8, CREAM); self.jar(p, x + 16, y - 8, 5, 4, CREAM, "#7c5434")  # the jug
            for a, b in ((23, -10), (24, -9), (25, -7), (25, -6), (24, -4), (23, -3)):
                p.dot(x + a, y + b, CREAM[2])
            p.line([(x + 15, y - 4), (x + 21, y - 4)], "#5878a8")
            self.jar(p, x + 25, y, 8, 5, POT); p.line([(x + 25, y - 6), (x + 32, y - 6)], POT[3])

    def ladder(self, p, x0, x1, y0):
        A = self.at
        self.dim(p, self.box(x0 - 3, y0 + 8, x1 - 3, A.floor), .82)
        for y in range(y0 + 7, A.floor - 1, 7):
            p.line([(x0, y + 3), (x1, y + 3)], "#170d09"); p.line([(x0, y + 1), (x1, y + 1)], TIMBER[4]); p.line([(x0, y + 2), (x1, y + 2)], TIMBER[2])
        for x in (x0 - 1, x1 - 1):
            self.timber(p, x, y0, x + 2, A.floor + 2, TIMBER, 90 + x, .10)
            for y in range(y0 + 8, A.floor - 1, 7):
                p.dot(x + 1, y, IRON[4])

    def floor(self, p):
        """Trodden earth, straw strewn over it, thin along the aisle where feet have worn it."""
        A, r, (w, h) = self.at, random.Random(33), self.at.size
        f0 = A.floor
        a0, a1, b0, b1 = A.aisle
        k = np.clip((V.Y - f0) / (h - f0), 0, 1)
        lx, rx = a0 + (b0 - a0) * k, a1 + (b1 - a1) * k
        way = smooth(-6, 4, V.X - lx) * smooth(-6, 4, rx - V.X)
        v = .34 + .16 * k + (fbm(300, V.X, V.Y * 1.5, 70, 6, 3) - .5) * .9 + way * .16
        self.paint(p, self.box(0, f0, w, h), v, EARTH)
        p.line([(0, f0), (w, f0)], "#170d09"); self.dim(p, self.box(0, f0, w, f0 + 4), .62 + .09 * (V.Y - f0))
        inway = lambda x, y: a0 + (b0 - a0) * (y - f0) / (h - f0) - 2 < x < a1 + (b1 - a1) * (y - f0) / (h - f0) + 2 and r.random() < .86
        n = w * (h - f0) // 13
        self.strands(p, n, 0, f0 + 1, w, h, [HAY[i] for i in (0, 1, 1, 2, 2, 3)], (2, 5), .3, inway, r)
        self.strands(p, n // 3, 0, f0 + 4, w, h, [HAY[i] for i in (2, 3, 4, 5)], (2, 6), .4, inway, r)
        if A.mud:
            x, y, rx_, ry = A.mud
            q = ((V.X - x) / rx_) ** 2 + ((V.Y - y) / ry) ** 2 + (noise(310, V.X, V.Y, 60, 5) - .5) * .6
            g = noise(311, V.X, V.Y * 2, 70, 3)
            self.paint(p, q < 1, .10 + g * .5, ramp("22150e 33211a 4a3226 62463a"))
            p.paste((q < .62) & (g > .58), arr(mixc(self.D["haze"], "#5c4c44", .45)) + V.zeros(), .1)
        x0, y0, x1, _ = A.door  # the sill
        p.rect(x0 - 5, f0 - 1, x1 + 5, f0 + 1, "#8c8478"); p.line([(x0 - 5, f0 - 1), (x1 + 5, f0 - 1)], "#c8beac"); p.line([(x0 - 5, f0 + 2), (x1 + 5, f0 + 2)], "#2c1e16")
        for q in (x0 + 8, x0 + 23, x1 - 6):
            p.line([(q, f0 - 1), (q, f0 + 1)], "#5c564e")

    def hayrack(self, p, x0, y0, x1):
        """A slatted rack on the wall, stuffed with hay."""
        r = random.Random(50)
        self.dim(p, self.box(x0 - 2, y0 + 4, x1 + 2, y0 + 26), .6 + .4 * smooth(y0 + 12, y0 + 26, V.Y))
        top = y0 - 1 - 3.4 * np.abs(lc.dsin((V.X - x0) * .15)) - 3 * noise(52, V.X, 0, 90, 1)
        m = (V.X >= x0) & (V.X <= x1) & (V.Y >= top) & (V.Y <= y0 + 15)
        g = noise(53, V.X + V.Y * .6, V.Y, 190, 2) - .5
        self.paint(p, m, .70 - .030 * (V.Y - y0) + g * .7, HAY)
        for _ in range(60):
            q, b = r.uniform(x0, x1), r.uniform(y0 - 5, y0 + 13)
            p.line([(q, b), (q + r.randint(-3, 3), b - r.randint(1, 4))], r.choice(HAY[2:]))
        for i, q in enumerate(range(x0 + 1, x1, 6)):
            p.line([(q, y0 + 2), (q + 1, y0 + 14)], TIMBER[4]); p.line([(q + 1, y0 + 2), (q + 2, y0 + 14)], TIMBER[1])
        self.timber(p, x0 - 2, y0 + 1, x1 + 2, y0 + 3, TIMBER, 54, .08); self.timber(p, x0 - 2, y0 + 14, x1 + 2, y0 + 16, TIMBER, 55)

    def nestboxes(self, p, x0, y0, n):
        r = random.Random(56)
        w = n * 20
        self.dim(p, self.box(x0 - 1, y0 + 2, x0 + w + 1, y0 + 20), .7)
        self.timber(p, x0 - 1, y0, x0 + w - 2, y0 + 15, TIMBER, 57, -.08)
        p.poly([(x0 - 3, y0 + 1), (x0, y0 - 4), (x0 + w - 3, y0 - 4), (x0 + w, y0 + 1)], TIMBER[3])  # its sloping lid
        p.line([(x0, y0 - 4), (x0 + w - 3, y0 - 4)], TIMBER[5]); p.line([(x0 - 3, y0 + 2), (x0 + w, y0 + 2)], "#170d09")
        for q in range(x0 + 4, x0 + w - 4, 7):
            p.line([(q, y0 - 3), (q - 1, y0)], TIMBER[2])
        for k in range(n):
            a = x0 + 2 + k * 20
            p.rect(a, y0 + 3, a + 14, y0 + 13, "#140b08"); p.line([(a, y0 + 3), (a, y0 + 13)], TIMBER[1])
            for q in range(15):
                top = y0 + 10 - 2.2 * math.sin(math.pi * q / 14) + r.random() * .8
                p.line([(a + q, top), (a + q, y0 + 13)], HAY[2 if (q * 5 + k) % 4 else 1]); p.dot(a + q, top, HAY[3])
            for e in ((4, 9), (6, 10))[k % 2] if k != 1 else ():
                p.ell(a + e - 1, y0 + 7, a + e + 1, y0 + 9, ("#f4e4cc", "#d8a478")[k // 2]); p.dot(a + e - 1, y0 + 7, "#fffaf0")

    def trough(self, p, x, y, w):
        m = self.box(x, y, x + w, y + 9) & (V.X >= x + (V.Y - y) * .35) & (V.X <= x + w - (V.Y - y) * .35)
        self.dim(p, self.box(x - 1, y + 9, x + w, y + 12), .6)
        self.paint(p, m, .62 - .05 * (V.Y - y) + (noise(58, V.X, V.Y * 3, 60, 2) - .5) * .35, TIMBER)
        p.rect(x + 1, y - 1, x + w - 1, y, "#d8b060"); p.line([(x, y + 1), (x + w, y + 1)], TIMBER[5])
        r = random.Random(4)
        for _ in range(26):
            p.dot(x + 2 + r.random() * (w - 4), y - 1 - r.random() * 1.6, r.choice(("#f0d080", "#e8783c", "#8cb048", "#c89040")))
        for q in (x + 5, x + w - 7):
            p.rect(q, y + 1, q + 1, y + 9, IRON[2]); p.dot(q, y + 3, IRON[5])

    def _front(self):
        """The rails, posts and gate in front of the animals, and the straw at their foot: a sprite."""
        A, r, (w, h) = self.at, random.Random(80), self.at.size
        p = P()
        for x0, x1 in A.rails:
            for i, y in enumerate(A.rail):
                self.log(p, x0, y, x1, 1.5, TIMBER, 200 + i + x0 % 7, .04)
            for q in [q for q in A.stakes if x0 <= q < x1]:
                self.timber(p, q, A.rail[0] - 6, q + 5, A.foot, TIMBER, 210 + q, .02)
                p.rect(q, A.rail[0] - 7, q + 5, A.rail[0] - 6, TIMBER[5]); p.line([(q, A.rail[0] - 5), (q + 5, A.rail[0] - 5)], TIMBER[1])
                for y in A.rail:
                    p.dot(q + 2, y + 1, IRON[5]); p.dot(q + 3, y + 2, IRON[0])
        if A.gate:
            a, b = A.gate
            y0, y1 = A.rail
            for i in range(b - a + 1):
                yy = y0 + (y1 + 1 - y0) * i / (b - a)
                p.line([(a + i, yy), (a + i, yy + 2)], TIMBER[3]); p.dot(a + i, yy, TIMBER[5]); p.dot(a + i, yy + 3, TIMBER[0])
            for q in (a, b):
                p.rect(q - 1, y0 - 2, q + 1, y1 + 5, TIMBER[3]); p.line([(q - 1, y0 - 2), (q - 1, y1 + 5)], TIMBER[5]); p.line([(q + 1, y0 - 2), (q + 1, y1 + 5)], TIMBER[1])
            for y in (y0 + 1, y1 + 1):  # hinges, and the latch
                p.line([(a - 4, y), (a + 5, y)], IRON[1]); p.dot(a, y, IRON[5])
            p.rect(b - 3, y0 + 2, b + 4, y0 + 3, IRON[2]); p.dot(b + 4, y0 + 1, IRON[5])
        for x0, x1 in A.rails:  # straw heaped along the foot, and in front
            for _ in range((x1 - x0) * 6 // 10):
                q = r.uniform(x0, x1)
                b = A.foot + 1 + r.random() * 3
                p.line([(q, b), (q + r.randint(-3, 3), b - r.randint(0, 3))], r.choice(HAY[1:4]))
        keep = lambda x, y: any(a + 4 < x < b - 4 for a, b in ((x1, x0) for (_, x1), (x0, _) in zip(A.rails, A.rails[1:])))
        for _ in range(w * 2 // 5):
            q, b = r.uniform(0, w), r.uniform(A.foot + 4, h + 1)
            if not keep(q, b):
                p.line([(q, b), (q + r.randint(-5, 5), b - r.randint(0, 2))], r.choice(HAY[1:5]))
        im = p.img.convert("RGBA")
        im.putalpha(p.ca.point(lambda v: 255 if v else 0))
        return im

    def _shade(self):
        """How much of the room's light reaches each place: less under the roof and in the far corners."""
        A, (w, _) = self.at, self.at.size
        k = .52 + .48 * smooth(0, A.beam[1] + 10, V.Y)
        return k * (1 - .20 * smooth(.55, 1.05, np.abs(V.X - self.side) / (w / 2)))

    # ================================================================ the yard
    def _yard(self):
        """The land through the door, unlit but for its own light: hills, trees, a meadow, the path winding off to them."""
        A, D = self.at, self.D
        x0, y0, x1, y1 = A.door
        hz, r, p = A.hz, random.Random(17), P()
        big = 1.0 if A is Wide else 1.3
        ground(p, ridge(401, hz - 7 * big, (22, 5), (70, 1)), mixc("#5c8c98", D["haze"], .55), mixc("#88b0a8", D["haze"], .55), 401)
        ground(p, ridge(402, hz - 1, (30, 3), (80, 1)), mixc("#3c6c44", D["haze"], .28), mixc("#7ca458", D["haze"], .28), 402)
        ground(p, ridge(403, hz + 1, (24, 1), (70, .6)), "#3c7034", "#8cb84c", 403, "#b8d468", tex=(150, 4))
        self.trees = []
        for i, (q, base, hh, kind) in enumerate(((.02, 1, 24, "fir"), (.30, 0, 15, "round"), (.76, 1, 22, "round"), (.99, 1, 18, "fir"))):
            hh = int(hh * big)
            tr = fir(hh, "14301f 1f4c30 306a3a 4c8c44 88b858", OAKB, 3 + i, .30) if kind == "fir" else broad("round", hh, LEAF["normal"], OAKB, 4 + i, .12, dab=(1.1, 1.9))
            p.ell(x0 + (x1 - x0) * q - hh * .3, hz + base, x0 + (x1 - x0) * q + hh * .36, hz + base + 2, "#2c5828")
            self.trees.append(((hazed(tr[0], D["haze"], .10), tr[1]), x0 + (x1 - x0) * q, hz + base + 1, i))
        mid = (x0 + x1) / 2
        path = []
        for y in range(hz + 1, y1 + 1):
            f = (y - hz - 1) / (y1 - hz - 1)
            half, cx = 1.2 + f * (x1 - x0) * .34, mid + 7 * (1 - f) * math.sin(f * 4.2 + .4)
            path.append((y, cx, half, f))
            for x in range(int(cx - half), int(cx + half) + 1):
                u = (x - cx) / half
                v = 2.8 + (noise(410, x, y * 2, 120, 5) - .5) * 1.6 - 1.0 * (abs(abs(u) - .5) < .10 and half > 4) - (1 if abs(u) > .88 else 0)
                p.dot(x, y, pick(ramp("5c4028 7c5836 a07848 c49a60 e4c084"), v))
        self.path = path
        for s, k in ((-1, 0), (1, 0)):  # a fence each side of it
            last = None
            for i in range(6):
                f = (i / 5) ** 1.6
                y = hz + 3 + f * (y1 - hz - 12)
                x = mid + s * (4 + f * (x1 - x0) * .52)
                ph = 2 + f * 9
                if last:
                    for u in (.35, .8):
                        p.line([(last[0], last[1] - last[2] * u), (x, y - ph * u)], "#8c6844")
                p.line([(x, y), (x, y - ph)], "#a87c50"); p.line([(x + 1, y), (x + 1, y - ph + 1)], "#5c4028")
                last = x, y, ph
        on = lambda x, y: any(abs(x - cx) < half + 1 for yy, cx, half, f in path if abs(yy - y) < 1)
        grass(p, r, 55, hz + 5, y1 + 3, ("#3c7034", "#5c9440", "#88b84c", "#acd05c"), (2, 5), 1, x0 - 3, x1 + 3, on)
        for _ in range(18):
            x, y = r.uniform(x0, x1), r.uniform(hz + 5, y1)
            if not on(x, y):
                p.dot(x, y, r.choice(("#fff4e0", "#ffd84c", "#f08c9c", "#c8a0f0")))
        return p

    def outside(self, t):
        """The yard and the sky at this look."""
        A, D = self.at, self.D
        x0, y0, x1, y1 = A.door
        cols = D["sky"].split()
        ys = np.linspace(y0 - 14, A.hz, len(cols))
        a = np.array([lc.c(q) for q in cols], np.float64)
        rgb = np.stack([np.interp(V.Y, ys, a[:, k]) for k in range(3)], -1)
        r = random.Random(5)
        if D["stars"]:
            for _ in range(34 if D["stars"] > .5 else 10):
                x, y = r.randint(x0, x1), r.randint(y0, A.hz - 12)
                k = D["stars"] * (.55 + .45 * sin(t * 2 + r.random())) * r.uniform(.5, 1)
                rgb[y, x] = rgb[y, x] * (1 - k) + 245 * k
        ox, oy, rad, face, halo, hk = D["orb"]
        ox, oy = x0 + ox * (x1 - x0), A.hz - oy * (A.hz - y0)
        rgb = disc(rgb, ox, oy, rad, face, halo, hk, 6)
        if self.look == "night":  # the moon's seas
            for a_, b_ in ((-1, -1), (1, 1), (-2, 1), (0, 2)):
                rgb[int(oy + b_), int(ox + a_)] *= .84
        rgb = clouds(rgb, t, 421, *D["cloud"][:2], D["cloud"][2], 12, y0=y0 - 16, y1=A.hz - 2, cells=22, cy=9, amount=D["cloud"][3])
        p = self.yard.copy()
        for (im, half), x, y, i in self.trees:
            p.tree((swayed(im, 1.3, t, i * .23), half), x, y)
        land, on = np.asarray(p.img).astype(np.float64), np.asarray(p.ca)[..., None] > 0
        q = np.clip(1 - np.sqrt(((V.X - ox) / 60) ** 2 + ((V.Y - A.hz) / 34) ** 2), 0, 1)
        lit = land * (np.array(D["land"]) + (q * q * .6)[..., None] * np.array(D["sun"]))
        return np.where(on, lit, rgb)

    # ================================================================ what moves
    def stamp(self, p, spr, x, y, shadow=True):
        im, ax, ay = spr
        if shadow:
            hw = im.width * .34
            m = ((V.X - x) / hw) ** 2 + ((V.Y - y) / 2.6) ** 2 <= 1
            self.dim(p, m, .5)
        x, y = round(x - ax), round(y - ay)
        a = np.zeros((self.h + 100, self.w + 100), bool)  # a dark seam round it, so it stands off what is behind
        a[y + 50:y + 50 + im.height, x + 50:x + 50 + im.width] = np.asarray(im)[..., 3] > 0
        ring = a | np.roll(a, 1, 0) | np.roll(a, -1, 0) | np.roll(a, 1, 1) | np.roll(a, -1, 1)
        self.dim(p, ring[50:-50, 50:-50], .50)
        p.stamp(im, x, y, .72)

    def dyn(self, p, t):
        A, D = self.at, self.D
        k = dict(rim=D["rim"], k=D["rk"])
        side = lambda x: 1 if x < self.side else -1
        r = random.Random(91)
        for x0, x1, y in A.loft:  # wisps hanging from the loft, stirring
            for i in range(int((x1 - x0) / 7)):
                q, ln = r.uniform(x0, x1), r.randint(4, 9)
                sw = 1.6 * sin(t + q / 70)
                p.line([(q, y + 5), (q + sw * .4, y + 5 + ln * .6), (q + sw, y + 5 + ln)], HAY[2 + i % 3])
        for x, ph, col, flip in A.hens:
            self.stamp(p, animals.hen(t, ph, col, True, flip, side(x), **k), x, A.roost[2] + 2, False)
        for x, y, kind, ph in A.cows:
            self.stamp(p, animals.cow(t, ph, kind, side(x), **k), x, y)
        if A.pigs:
            self.stamp(p, animals.pig(t, 0, 1, **k), 180, 132)
            q = 2 * t if t < .5 else 2 - 2 * t
            self.stamp(p, animals.piglet(t, 1, flip=t < .5, **k), 147 + 11 * q * q * (3 - 2 * q), 136)
        for x, y, black, ph, flip, up in A.sheep:
            self.stamp(p, animals.sheep(t, ph, bool(black), flip, up, -1, **k), x, y)
        for (x, y, reach, ph, col) in A.roam:
            if y < A.foot:
                self.wander(p, t, x, y, reach, ph, col, k)
        if A.cat:
            im = rimmed(tabby.doze(t).transpose(Image.FLIP_LEFT_RIGHT), D["rim"], side(A.cat[0]), -1, D["rk"])
            self.stamp(p, (im, tabby.AX, tabby.AY), *A.cat, False)
        p.stamp(self.front, 0, 0)
        for (x, y, reach, ph, col) in A.roam:
            if y >= A.foot:
                self.wander(p, t, x, y, reach, ph, col, k)
        self.flames = []
        for i, (x, y) in enumerate(A.lanterns):
            self.lantern(p, x, y, t, i)

    def wander(self, p, t, x, y, reach, ph, col, k):
        """A hen that pecks, then walks on a little: out, back, and the other way."""
        a = ((t + ph) % 1) * 4
        leg, u = int(a), a % 1
        q = max(0.0, (u - .42) / .58)
        go = (leg + q * q * (3 - 2 * q)) / 4
        self.stamp(p, animals.hen(t, ph, col, False, leg in (0, 3), -1 if x > self.side else 1, walk=u > .42, **k), x + reach * math.sin(TAU * go), y)

    def lantern(self, p, x, y, t, i):
        """Hung on a chain from the beam, swinging a little: a caged glass, its flame lit from dusk to dawn."""
        lamp = self.D["lamp"]
        sw = 1.1 * sin(t + i * .4)
        for q in range(9):
            p.dot(x + sw * q / 12, y + q, IRON[3 if q % 2 else 1])
        lx, ly = x + sw, y + 9
        p.line([(lx - 3, ly + 3), (lx - 2, ly), (lx + 2, ly), (lx + 3, ly + 3)], IRON[3])
        p.poly([(lx - 4, ly + 5), (lx - 2, ly + 2), (lx + 2, ly + 2), (lx + 4, ly + 5)], IRON[2]); p.line([(lx - 2, ly + 2), (lx + 2, ly + 2)], IRON[4])
        p.rect(lx - 3, ly + 6, lx + 3, ly + 13, mixc("#54606c", "#ffbc54", min(1, lamp * 1.4)), .85 * lamp)
        if lamp:
            up = 1 if lantern_glow(t, i * .37) > 1.02 else 0
            p.rect(lx - 1, ly + 9, lx + 1, ly + 13, "#fff4c0", 1); p.line([(lx, ly + 8 - up), (lx, ly + 13)], "#fffdf0", 1)
        else:
            p.line([(lx - 2, ly + 7), (lx - 2, ly + 11)], "#c8d8e0"); p.rect(lx, ly + 11, lx, ly + 13, "#2c2420")
        for q in (-4, 4):
            p.line([(lx + q, ly + 5), (lx + q, ly + 14)], IRON[1])
        p.rect(lx - 4, ly + 14, lx + 4, ly + 15, IRON[2]); p.line([(lx - 4, ly + 14), (lx + 4, ly + 14)], IRON[4])
        self.flames.append((lx, ly + 10))

    # ================================================================ light and air
    def beams(self, t):
        """The windows' shafts: how much light hangs in the air at each pixel, and where they land."""
        A = self.at
        air, pool = np.zeros((self.h, self.w)), np.zeros((self.h, self.w))
        for i, ((x, y), lean, fl) in enumerate(zip(A.windows, A.lean, A.land)):
            k = (V.Y - y - 3) / (fl - y)
            half = 5 + 6 * k
            c = x + 6 + lean * k
            q = np.clip((half - np.abs(V.X - c)) / 3.0, 0, 1) * (V.Y > y + 2) * np.clip((fl + 3 - V.Y) / 5, 0, 1)
            cross = 1 - .42 * (np.abs(V.X - c) < 1.1 + k)  # the glazing bar's shadow
            br = .84 + .12 * sin(t + i * .4)
            air += q * cross * (.92 - .45 * np.clip(k, 0, 1)) * br
            c1 = x + 6 + lean
            pool += np.clip(1.25 - np.sqrt(((V.X - c1) / 17) ** 2 + ((V.Y - fl) / 6) ** 2), 0, 1) * (.95 + .08 * sin(t + i * .4))
        return air, pool

    def light(self, t):
        A, D = self.at, self.D
        x0, y0, x1, y1 = A.door
        L = np.array(D["amb"]) * self.ao[..., None]
        sun = np.array(D["sun"])
        gx, gy = A.glow
        g = np.clip(1 - np.sqrt(((V.X - self.side) / gx) ** 2 + ((V.Y - (y0 + y1) / 2 - 8) / gy) ** 2), 0, 1)
        k = np.clip((V.Y - y1) / (self.h - y1), 0, 1)
        lay = np.clip(((x1 - x0) / 2 + A.spill * k - np.abs(V.X - self.side)) / (3 + 7 * k), 0, 1) * (V.Y >= y1 - 1) * (1 - .30 * k)
        self.air_k, pool = self.beams(t)
        self.lay = lay
        side = np.clip(1 - np.abs(V.X - self.side) / (gx * .9), 0, 1) * np.clip((V.Y - y1 + 12) / 14, 0, 1)  # along the floor
        s = g * g * .85 + lay * (.76 + .04 * sin(t)) + pool * .95 + side * side * .35 + self.air_k * .22
        L = L + (s * D["k"])[..., None] * sun
        for i, (x, y) in enumerate(self.flames):
            if D["lamp"]:
                f = lantern_glow(t, i * .37) * D["lamp"]
                rx, ry = (118, 96) if A is Wide else (96, 100)
                q = np.clip(1 - np.sqrt(((V.X - x) / rx) ** 2 + ((V.Y - y - 6) / ry) ** 2), 0, 1)
                L = L + (q * q * 1.25 * f)[..., None] * np.array((1.0, .70, .36))
        return np.where(L > 1, 1 + (L - 1) * .62, L)  # the brightest places keep their colours

    def frame(self, t):
        D = self.D
        p = self.p.copy()
        self.dyn(p, t)
        a, em = np.asarray(p.img).astype(np.float64), np.asarray(p.em).astype(np.float64)[..., None] / 255
        hole = (a == np.array(HOLE)).all(-1)[..., None]
        L = self.light(t)
        amb, far = np.array(D["amb"]) * self.ao[..., None], np.asarray(p.ca).astype(np.float64)[..., None] / 255
        L = amb + (L - amb) * far
        out = self.outside(t)
        rgb = np.where(hole, out, a * L * (1 - em) + a * 1.1 * em)
        src = Image.fromarray(np.clip(np.where(hole, out * .30, a * em), 0, 255).astype(np.uint8))  # bright things bleed into the air
        for rad, k in ((2, .35), (9, .75)):
            rgb = rgb + np.asarray(src.filter(ImageFilter.GaussianBlur(rad))).astype(np.float64) * k * np.where(hole, .35, 1) * (1 - em * .7)
        sun = np.array(D["sun"]) * 255
        rgb = rgb + sun * (self.air_k * .40 * D["k"])[..., None] * ~hole
        dust = lc.flow(441, t, 18, -8, 40, 10, 2)  # haze hanging in the door's light
        rgb = rgb + sun * (self.lay * .13 * D["k"] * dust)[..., None]
        for i, (x, y) in enumerate(self.flames):
            q = np.clip(1 - np.sqrt((V.X - x) ** 2 + (V.Y - y) ** 2) / 34, 0, 1)
            rgb = rgb + (q * q * 74 * D["lamp"] * lantern_glow(t, i * .37))[..., None] * np.array((1.0, .66, .30))
        img = Image.fromarray((np.clip(np.floor(np.clip(rgb, 0, 255) / 255 * LEVELS + V.dither + .5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8))
        self.post(ImageDraw.Draw(img), t)
        return img

    def post(self, d, t):
        """Dust and chaff where a beam catches it, flies about the cows and pigs, a moth at each lit lantern."""
        A, D = self.at, self.D
        r = random.Random(6)
        hi = tuple(int(255 * v) for v in np.clip(np.array(D["sun"]) * 1.15, 0, 1))
        lo = tuple(int(v * .72) for v in hi)
        seen = self.air_k + self.lay * .8
        for _ in range(230 if A is Wide else 170):
            x0, y0, sp, ph = r.uniform(8, self.w - 8), r.random(), r.choice((1, 1, 2)), r.random()
            y = A.beam[1] + ((y0 + t * sp) % 1) * (self.h - A.beam[1] - 8)
            x = (x0 + 4 * sin(t * sp + ph)) % self.w
            tw = sin(t * 3 + ph)
            if seen[int(y), int(x)] > .30 and tw > -.3:
                d.point((x, y), fill=hi if tw > .55 else lo)
        for fx, fy, n in ((22, 104, 3), (92, 104, 2), (178, 112, 3)) if A is Wide else ((34, 206, 3),):
            for k in range(n):
                a = TAU * (t * (2 + k) + k / n)
                d.point((fx + 13 * math.cos(a) + 3 * math.sin(a * 3), fy + 5 * math.sin(a * 2)), fill=(16, 12, 14))
        if D["lamp"] > .6:
            for i, (x, y) in enumerate(self.flames):
                a = TAU * (t * 2 + i * .4)
                x, y = x + 11 * math.cos(a) + 3 * math.cos(a * 3), y + 6 * math.sin(a * 2)
                z = 1 if (t * 24) % 1 < .5 else 0
                d.point((x, y), fill=(255, 240, 200)); d.point((x - 1, y - z), fill=(214, 180, 130)); d.point((x + 1, y - z), fill=(214, 180, 130))


def frames(look, tall=False):
    """The loop's N frames, edges feathered."""
    at = Tall if tall else Wide
    V.use(1, at.size[0], at.size[1], 0, 0)
    try:
        s = Barn(at, look)
        return [feather(s.frame(i / N)) for i in range(N)]
    finally:
        V.use()


# ================================================================ the swallow, a walker over the wide loop
def swallow_frames():
    """Darting right: wings up, out, down and out, a forked tail streaming (backdrop_fx.py brightens walkers, so it's drawn dark)."""
    out = []
    for lift in (-5, -2, 3, -2):
        im = Image.new("RGBA", (20, 20), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        x, y = 11, 10
        d.line([(x - 4, y), (x - 9, y - 1)], fill="#141a30"); d.line([(x - 4, y), (x - 8, y + 1)], fill="#141a30")  # its fork
        d.polygon([(x, y), (x - 2, y), (x - 5, y + lift * .8)], fill="#10142a")  # the far wing
        d.line([(x - 4, y), (x + 3, y)], fill="#1c2848"); d.line([(x - 3, y - 1), (x + 2, y - 1)], fill="#2c3c68")
        d.line([(x - 3, y + 1), (x + 1, y + 1)], fill="#a08c74")  # a pale belly, a rust throat
        d.point((x + 2, y + 1), fill="#8c3c20"); d.point((x + 3, y), fill="#8c3c20"); d.point((x + 4, y), fill="#181418")
        d.polygon([(x + 1, y - 1), (x - 2, y - 1), (x - 6, y + lift)], fill="#1c2848"); d.line([(x + 1, y - 1), (x - 6, y + lift)], fill="#3c5084")
        out.append(im)
    return out


def extra():
    """BackdropFx's extras over the wide looks: the swallow on barn.py's path, in the hour's light."""
    steps = [(u, a, b, f and (0, 4, 14), 0) for u, a, b, f in barn.SWALLOW_PATH]
    return {"walkers": [("barn_swallow_living", swallow_frames(), barn.SWALLOW_SECONDS, (11, 10), steps)], "daytint": tabby.LIGHT}
