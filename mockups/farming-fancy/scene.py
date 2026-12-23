"""Farming's living light farm (mockup): today's scene, the windmill on its hill, the wheat, the scarecrow, the red barn,
the silo and the farmhouse, redrawn at the detail of the trees' places and Sailing's. A look per time of day, as today
(night, dawn, day, dusk: LivingLooks cross-fades them, so nothing that stands still moves between looks). Wide (432x150)
and upright (144x256), a 4 s loop of 48 frames each. The pieces are in parts.py."""

import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Tools", "ArtGen"))
from art import living_combat as lc  # noqa: E402
from art.living_combat import V, arr, ridge, sin  # noqa: E402
from art.living_combat_scenes import clouds, disc, mist  # noqa: E402
from art.living_trees import LEAF, OAKB, BIRCHB, birds, fireflies, lantern_glow, woods  # noqa: E402
from art.living_trees_kit import N, P, Scene, broad, feather, fir, grass, ground, hazed, mixc, ramp, rays, rimmed, swayed  # noqa: E402
import parts as F  # noqa: E402

TAU = math.tau
LOOKS = ("night", "dawn", "day", "dusk")
LEAFS = dict(LEAF, autumn="6c2c14 a4481c d8742c f4a044 ffd070", poplar="24502c 3c7434 60983c 90bc4c c4dc70", apple="24542c 387838 5c9c40 8cc450 c4e070",
             pine="10281c 1c4030 2c5c38 488040 78a84c")

# sky, top to horizon; side: where the light comes from (-1 left, 1 right); amb, key, k: its strength; haze: the far land's
# colour and how much; cloud: shade to light; lamps; rays
SKY = {
    "night": dict(sky="#0a0f2c #141d4a #26386e #42598c", side=-1, amb=(.36, .42, .68), key=(.62, .76, 1.0), k=.50, haze="#33467c", far=.62, mist=.20,
                  cloud="1c2850 2a3a6c 40548c 6078ac 8ca4cc", wisp=("#22305c", "#4c6094", .35), lamps=1.0, rays=0, rim="#a8c0f0"),
    "dawn": dict(sky="#5460b4 #9c84c8 #f0a4b4 #ffd89c", side=1, amb=(.72, .65, .74), key=(1, .74, .50), k=.52, haze="#e8b4bc", far=.52, mist=.52,
                 cloud="a07cb4 c890b8 eca8b4 ffccb8 fff0d4", wisp=("#c48cb8", "#ffd8c0", .7), lamps=.30, rays=.26, rim="#ffd8a0"),
    "day": dict(sky="#2c78d0 #4e9ce2 #8cccf0 #d4f0ec", side=1, amb=(.92, .92, .92), key=(1, .95, .78), k=.24, haze="#a8d0e4", far=.40, mist=0,
                cloud="8cb4d8 b0d0e8 d4e8f4 f0f8fc ffffff", wisp=("#b8d8f0", "#ffffff", .55), lamps=0, rays=.08, rim="#f8f4b0"),
    "dusk": dict(sky="#38347c #84488c #e86c64 #ffb858", side=-1, amb=(.62, .53, .62), key=(1, .60, .34), k=.72, haze="#d88070", far=.48, mist=.14,
                 cloud="5c3c78 94507c d0707c f89c7c ffd49c", wisp=("#8c4c80", "#ffac80", .7), lamps=.85, rays=.30, rim="#ffb870"),
}


class Wide:
    size, hz, floor = (432, 150), 92, 103
    orbs = {"night": (188, 19, 9), "dawn": (274, 66, 12), "day": (338, 21, 9), "dusk": (170, 62, 13)}
    puffs = ((62, 12, 104, 33, 1), (168, 27, 56, 24, 2), (352, 18, 66, 22, 3), (290, 50, 24, 11, 4), (100, 51, 46, 11, 5), (228, 8, 40, 11, 6), (4, 44, 34, 13, 7))
    hill = (76, 25, 58)                   # the windmill's hill: middle, height, half width
    mill, sails = (76, 87, 40, 11), 28    # x, foot, height, half width at the foot
    trees = (  # kind, x, foot, height, seed, how far in the haze; back to front
        ("pine", 40, 90, 30, 3, .22), ("round", 106, 91, 27, 4, .22), ("poplar", 118, 96, 34, 2, .18), ("round", 16, 98, 36, 2, .14), ("pine", 30, 99, 32, 1, .12), ("birch", 131, 101, 30, 3, .10),
        ("round", 146, 103, 18, 6, .16), ("pine", 190, 103, 22, 2, .16), ("autumn", 204, 104, 27, 2, .10), ("round", 219, 104, 19, 7, .16),
        ("pine", 262, 104, 32, 5, .12), ("poplar", 273, 104, 36, 1, .10), ("round", 283, 107, 34, 3, .06),
        ("birch", 377, 104, 38, 2, .08), ("autumn", 372, 109, 34, 4, .03), ("round", 428, 108, 46, 6, .06))
    cows = ((160, 97, 0), (174, 99, 1), (231, 98, 1))
    barn, silo, house = (288, 109), (369, 109, 52, 8), dict(x0=384, x1=421, g=111, ev=89, rd=69, door=.48, wins=((.16, 95, 6, 7), (.82, 95, 6, 7)), dorm=.46, chim=.78)
    far, near = 105, 123                  # the wheat's far edge, left of the scarecrow and right (before the farmyard)
    rows = ((105, 6), (108, 7), (111, 9), (114, 10), (117, 12), (121, 14), (125, 16), (129, 17), (133, 18))
    thick, ear = 1.1, 3.6
    low = .66                             # how tall the corn before the farmyard stands
    man, clear = (244, 133), (38, 16)
    pumpkins = ((214, 128, 6), (224, 132, 8), (267, 132, 9), (279, 129, 6), (414, 133, 7))
    fence, lamp, verge = (-8, 440, 146, 24), (196, 143, 40), 140
    suns = ((34, 143, 47), (47, 144, 38))
    hens, bales, flowers = ((338, 108), (351, 109), (258, 124), (230, 123)), ((271, 112, 5), (280, 116, 6)), 60
    track = (76, 88, 108, 105)            # from the mill's door down to the wheat


class Tall:
    size, hz, floor = (144, 256), 152, 166
    orbs = {"night": (92, 38, 9), "dawn": (96, 136, 12), "day": (68, 30, 10), "dusk": (78, 134, 13)}
    puffs = ((22, 32, 74, 28, 1), (92, 60, 56, 21, 2), (-10, 72, 42, 16, 3), (60, 98, 38, 11, 5))
    hill = (114, 18, 40)
    mill, sails = (114, 160, 48, 12), 31
    trees = (("pine", 74, 158, 30, 3, .24), ("round", 88, 160, 28, 4, .20), ("birch", 136, 164, 36, 3, .10), ("poplar", 2, 168, 52, 2, .12), ("autumn", 82, 168, 28, 2, .08), ("round", 142, 171, 28, 6, .06))
    cows = ((66, 153, 1),)
    barn, silo, house = None, None, dict(x0=11, x1=59, g=178, ev=151, rd=123, door=.50, wins=((.18, 160, 7, 7), (.83, 160, 7, 7)), dorm=.46, chim=.80)
    far = near = 187
    rows = ((190, 9), (195, 11), (201, 14), (208, 17), (216, 20), (225, 23), (235, 26), (246, 29), (258, 32), (271, 35), (285, 38))
    thick, ear = 2.6, 6.5                 # how the stalks thin out and the ears grow towards us
    low = 1.0
    man, clear = (88, 238), (0, 0)
    pumpkins = ((121, 188, 7), (133, 187, 5), (26, 189, 6))
    fence, lamp, verge = (-5, 150, 185, 22), (57, 188, 32), None
    suns = ()
    hens, bales, flowers = ((72, 180), (88, 183), (98, 180)), (), 0
    track = (114, 161, 92, 186)


class Farm(Scene):
    bloom = .8

    def __init__(self, at, look):
        self.at, self.look, self.day = at, look, SKY[look]
        self.amb, self.side = self.day["amb"], self.day["side"]
        Scene.__init__(self, "farm-" + at.__name__)  # the same dice for every look

    def lit(self, q):
        """How bright a wall is q of the way across it, by where the light comes from."""
        return 1.13 - .28 * q if self.side < 0 else .87 + .27 * q

    def shade(self, p, poly, k):
        m = Image.new("L", p.img.size)
        ImageDraw.Draw(m).polygon([(x, y) for x, y in poly], fill=255)
        p.paste(np.asarray(m) > 0, np.asarray(p.img).astype(np.float64) * np.array((k, k * 1.02, k * 1.08)), 0, .6)

    def cast(self, p, x0, x1, g, n):
        """A shadow over the grass, away from the light."""
        s = -self.side * n
        self.shade(p, [(x0, g - 1), (x1, g - 1), (x1 + s, g + 5), (x0 + s, g + 5)], .70)

    # ---------------------------------------------------------------- what stands still
    def build(self, p):
        A, D, r, (w, h) = self.at, self.day, self.rng, self.at.size
        self.stars = [(r.uniform(0, w), r.uniform(0, A.hz - 8), r.random(), r.random()) for _ in range(110)]
        self.puffs = [(F.cumulus(cw, ch, sd, ramp(D["cloud"]), (self.side * .55, -.62)), x, y, sd) for x, y, cw, ch, sd in A.puffs]
        self.country(p)
        self.hillside(p)
        lamps, (mx, mg, mh, mw) = D["lamps"], A.mill
        self.wins, self.lanterns = [], []
        for kind, x, y, hh, sd, k in A.trees:
            self.tree(p, kind, x, y, hh, sd, k)
        self.cast(p, mx - mw, mx + mw, mg + 2, 16)
        self.wins += F.windmill(p, mx, mg, mh, mw, self.lit, lamps)
        self.yard(p)
        if A.silo:
            x, g, hh, ww = A.silo
            self.cast(p, x - ww, x + ww, g, 12)
            F.silo(p, x, g, hh, ww, self.lit)
        if A.barn:
            self.cast(p, A.barn[0], A.barn[0] + 74, A.barn[1], 20)
            wins, self.vane, lan = F.barn(p, A.barn[0], A.barn[1], self.lit, lamps)
            self.wins += wins
        self.cast(p, A.house["x0"], A.house["x1"], A.house["g"], 14)
        wins, self.chimney, lan = F.farmhouse(p, lit=self.lit, lamps=lamps, **A.house)
        self.wins += wins
        self.lanterns.append(lan)
        self.garden(p)
        for x, y, z in A.bales:
            F.bale(p, x, y, z, self.side)
        self.soil(p)
        make = lambda: P()
        if A is Wide:
            self.front = F.layer(self.foreground, make)
        else:  # upright, the fence runs behind the wheat
            self.foreground(p)
            self.front = None
        self.sow()

    def country(self, p):
        """Blue hills, then a patchwork of far fields between its hedges."""
        A, D, (w, h) = self.at, self.day, self.at.size
        hz, far = D["haze"], D["far"]
        ground(p, ridge(61, A.hz - 21, (11, 7), (30, 2)), mixc("#4c74a4", hz, far * 1.15), mixc("#88b0d0", hz, far * 1.15), 61, lit=.55, haze=(hz, .5), sun=self.side)
        top = ridge(63, A.hz - 15, (13, 5), (30, 1.5))
        ground(p, top, mixc("#38644c", hz, far * .9), mixc("#7ca468", hz, far * .9), 63, lit=.55, haze=(hz, .3), sun=self.side)
        r = random.Random(12)
        for x in range(-4, w + 4, 2):  # woods along its crest and down its folds
            for y, q in ((top[x % lc.W], r.randint(1, 3)), (top[x % lc.W] + r.randint(2, 9), r.randint(0, 2))):
                if math.sin(x * .11 + y * .4) > -.35:
                    p.ell(x - q, y - q * 1.3, x + q, y + q * .6, mixc("#345c48", hz, far * .9), 0, .5)
                    p.dot(x + self.side * q * .5, y - q, mixc("#88b068", hz, far * .9), 0, .5)
        base = ridge(65, A.hz - 10, (10, 3.5), (18, 1))
        ground(p, base, mixc("#4c7c40", hz, far * .55), mixc("#98b858", hz, far * .55), 65, lit=.6, sun=self.side)
        dep = V.Y - np.interp(V.X, np.arange(lc.W), base)
        # each field its own crop, in strips that widen towards us
        v = np.sqrt(np.clip(dep, 0, 99)) * 1.05
        row = np.floor(v)
        u = (V.X + 14 * lc.dsin(V.X / 40 + row * 2) + dep * 1.6 + row * 17) / (26 + 5 * row)
        col = np.floor(u)
        kind = ((col * 7 + row * 5) % 6).astype(int)
        crop = np.array([lc.c(q) for q in ("#8cb04c", "#d8b448", "#6c9840", "#a87c48", "#c4c060", "#548840")], np.float64)[kind]
        furrow = lc.dsin((V.X * .9 + V.Y * (1.4 - 2.8 * (col % 2))) * 1.3) > .2
        crop = crop * np.where(furrow, 1.06, .90)[..., None]
        hedge = ((u - col) * (26 + 5 * row) < 1.6) | ((v - row) * np.maximum(1, np.sqrt(np.clip(dep, 0, 99))) < .9)
        crop = np.where(hedge[..., None], arr("#34602c") * (.9 + .3 * (lc.dsin(V.X * 1.9) > .3))[..., None], crop)
        k = far * .55
        p.paste(dep >= 0, crop * (1 - k) + arr(hz) * k, 0, .6)
        for _ in range(w // 9):  # hedgerow trees
            x = r.randint(0, w - 1)
            y, q = base[x] + r.randint(1, 9), r.randint(1, 3)
            p.ell(x - q, y - q * 2, x + q, y, mixc("#386430", hz, k), 0, .6); p.ell(x - q, y - q * 2, x + q * .3, y - q, mixc("#84ac4c", hz, k), 0, .6)

    def hillside(self, p):
        A, D, r, (w, h) = self.at, self.day, self.rng, self.at.size
        x = np.arange(lc.W)
        cx, up, hw = A.hill
        q = np.clip(1 - np.abs(x - cx) / (hw * 1.9), 0, 1)
        land = ridge(67, A.floor - 1, (12, 2.5), (40, .8)) - up * q * q * (3 - 2 * q)
        self.land = land
        ground(p, land, mixc("#33642c", D["haze"], .06), mixc("#8cb848", D["haze"], .06), 67, mixc("#c4dc70", D["rim"], .4), tex=(64, 5), haze=(D["haze"], 0), sun=self.side, slope=.8)
        a, b, c0, d = A.track  # the track from the mill down to the corn
        for i in range(61):
            q = i / 60
            y = b + (d - b) * q
            m = a + (c0 - a) * q + 9 * math.sin(q * 5.2) * (1 - q * .4)
            z = 1.2 + 3.2 * q
            p.line([(m - z, y), (m + z, y)], "#b8905c"); p.dot(m - z, y, "#7c5c38"); p.dot(m + z, y, "#8c6840")
            if i % 3 == 0:
                p.dot(m + r.uniform(-z, z), y, "#dcb880")
        for _ in range(w // 2):  # tufts
            i = r.randint(0, w - 1)
            y = land[i] + r.randint(2, 14)
            p.line([(i, y), (i + r.choice((-1, 0, 1)), y - r.randint(1, 3))], r.choice(("#4c8034", "#78a840", "#a8cc58")), 0, .8)
        for x0, y, i in A.cows:
            F.cow(p, x0, y, 0, i, D["haze"], .2)

    def tree(self, p, kind, x, y, hh, sd, k):
        D = self.day
        if kind == "pine":
            im, half = fir(hh, LEAFS["pine"], OAKB, sd, .27)
        elif kind == "birch":
            im, half = broad("birch", hh, LEAFS["birch"], BIRCHB, sd, .07, dab=(1.5, 2.4))
        elif kind == "poplar":
            im, half = broad("birch", hh, LEAFS["poplar"], OAKB, sd, .07, dab=(1.4, 2.2))
        else:
            im, half = broad("oak" if sd % 2 else "round", hh, LEAFS["autumn" if kind == "autumn" else "apple" if sd % 3 == 0 else "normal"], OAKB, sd, .10, dab=(1.7, 2.8))
        p.ell(x - hh * .25 - self.side * hh * .12, y - 1.5, x + hh * .25 - self.side * hh * .12, y + 1.5, "#2c5426", 0, .7)
        p.tree((rimmed(hazed(im, D["haze"], k), mixc(D["rim"], D["haze"], k), self.side, -1, .42), half), x, y, .75)
        if kind == "round" and sd % 3 == 0:  # apples
            r = random.Random(x)
            for _ in range(int(hh * .4)):
                p.dot(x + r.gauss(0, hh * .17), y - hh * .68 + r.gauss(0, hh * .11), "#e04838", 0, .8)

    def yard(self, p):
        """Trodden earth before the barn and the house."""
        A, r = self.at, random.Random(4)
        if A.barn:
            for y in range(A.barn[1] - 3, A.near + 2):
                for x in range(272, 432):
                    if abs(y - A.barn[1] - 3) < 6 + 1.8 * math.sin(x * .13) + 1.2 * math.sin(x * .37) - max(0, 284 - x) * .3:
                        v = r.random()
                        p.dot(x, y, "#a88458" if v < .62 else "#94704a" if v < .86 else "#c8a474")

    def garden(self, p):
        """Flowers along the farmhouse's foot, a stack of logs."""
        A, r = self.at, random.Random(21)
        H = A.house
        d = H["x0"] + (H["x1"] - H["x0"]) * H["door"]
        for x in range(H["x0"] - 2, H["x1"] + 3):
            if abs(x - d) < 10:
                continue
            q = 3 + 2.5 * abs(math.sin(x * .5)) + r.random() * 1.5
            p.line([(x, H["g"] + 1), (x + r.choice((-1, 0, 1)), H["g"] + 1 - q)], r.choice(("#3c7434", "#5c9840")))
            if r.random() < .55:
                p.rect(x, H["g"] - q, x + (r.random() < .5), H["g"] - q + 1, r.choice(("#f05868", "#ffd050", "#fff4ec", "#d880f0")))
        if A is Tall:
            for y in range(H["g"] + 1, 188):  # the garden path
                z = 5 + (y - H["g"]) * .7
                p.line([(d - z, y), (d + z, y)], "#b08e5e"); p.dot(d + r.uniform(-z, z), y, "#dcbc88"); p.dot(d + r.uniform(-z, z), y, "#8c6a44")

    def edge(self, x):
        """The wheat's far edge at x."""
        A = self.at
        q = max(0.0, min(1.0, (x - 236) / 44))
        return A.far + (A.near - A.far) * q * q * (3 - 2 * q) + 1.2 * math.sin(x * .09)

    def bare(self, x, y):
        A = self.at
        return A.clear[0] and ((x - A.man[0] - 2) / A.clear[0]) ** 2 + ((y - A.man[1] + 3) / A.clear[1]) ** 2 < 1

    def soil(self, p):
        """The field under the wheat, and the patch where the scarecrow stands among his pumpkins."""
        A, r, (w, h) = self.at, random.Random(8), self.at.size
        for x in range(w):
            for y in range(int(self.edge(x)), h):
                v = r.random()
                if self.bare(x, y):
                    furrow = (y + int(1.5 * math.sin(x * .12))) % 4
                    p.dot(x, y, ("#5c4026", "#74522e", "#8c653a", "#6a4a2a")[furrow] if v < .8 else "#a47c4c", 0, .9)
                else:
                    p.dot(x, y, "#5c5420" if v < .5 else "#74682a" if v < .85 else "#4a5a24", 0, .8)

    def sow(self):
        """Every stalk: its foot, height and colours."""
        A, r, w = self.at, random.Random(15), self.at.size[0]
        self.stalks = []
        n = len(A.rows)
        for i, (y, hh) in enumerate(A.rows):
            step, x, out = 1.7 + A.thick * i / n, -4.0, []
            while x < w + 4:
                yy = y + r.uniform(-1.4, 1.4)
                if yy > self.edge(x) and not self.bare(x, yy):
                    q = hh * r.uniform(.84, 1.14) * (1 - (1 - A.low) * max(0.0, min(1.0, (x - 262) / 24)))
                    out.append((x, yy, q, r.random(), r.choice((0, 0, 1, 1, 1, 2))))
                x += step * r.uniform(.7, 1.3)
            self.stalks.append((i / (n - 1), out))

    def foreground(self, p):
        """The verge, the fence and the gate lantern."""
        A, D, (w, h) = self.at, self.day, self.at.size
        r = random.Random(33)
        if A.verge:
            ground(p, ridge(71, A.verge, (16, 1.2), (50, .8)), "#2f5c28", "#84b044", 71, mixc("#b8d468", D["rim"], .3), tex=(80, 4), sun=self.side)
            grass(p, r, 170, A.verge + 1, h + 2, ("#2f5c28", "#4c8034", "#78a840", "#a4c854"), (2, 5))
        x0, x1, y, step = A.fence
        if A is Tall:
            F.fence(p, x0, 13, y, step, self.side, 18, (14, 7)); F.fence(p, 57, x1, y, step, self.side, 18, (14, 7))
        else:
            F.fence(p, x0, x1, y, step, self.side, 22, (15, 7))
        lx, ly = F.lantern_post(p, *A.lamp, D["lamps"], self.side)
        self.lanterns.append((lx, ly)); self.gate = (lx, ly)
        if A.verge:
            grass(p, r, 120, A.verge + 4, h + 3, ("#2f5c28", "#5c9038", "#90bc4c", "#b8d868"), (3, 7))
            for _ in range(A.flowers):  # poppies, daisies and cornflowers
                x, y = r.randint(0, w), r.randint(A.verge + 1, h)
                k = r.randint(3, 6)
                col = r.choice(("#f04838", "#f04838", "#fff8ec", "#6c90f0", "#ffd848"))
                p.line([(x, y), (x, y - k)], "#4c8034"); p.rect(x - 1, y - k - 1, x + 1, y - k, col); p.dot(x, y - k - 2, mixc(col, "#ffffff", .3)); p.dot(x, y - k, "#3c2820" if col != "#fff8ec" else "#ffc840")

    # ---------------------------------------------------------------- what moves
    def sky(self, t):
        A, D = self.at, self.day
        rgb = self.grad(*D["sky"].split(), bottom=A.hz - 2)
        x, y, r = A.orbs[self.look]
        if self.look == "night":
            rgb = self.star_field(rgb.copy(), t, 1.0)
            d = np.sqrt((V.X - x) ** 2 + (V.Y - y) ** 2)
            rgb = rgb + arr("#8ca8f0") * (np.clip(1 - d / 74, 0, 1) ** 2 * .52)[..., None]
            m = lc.fbm(91, V.X * 5, V.Y * 5, 30, 14)
            face = np.where((m > .54)[..., None], arr("#d0d8ec"), arr("#fffbe8")) * (1.0 - .16 * np.clip((V.X - x + V.Y - y) / r, 0, 1))[..., None]
            rgb = np.where((d < r)[..., None], face, rgb)
        else:
            col, halo, k = {"dawn": ("#fff8dc", "#ffc890", .85), "day": ("#fffff4", "#fff8c8", .62), "dusk": ("#fff2c0", "#ffa858", .95)}[self.look]
            rgb = disc(rgb, x, y, r, col, halo, k, 8)
        dk, lt, am = D["wisp"]
        rgb = clouds(rgb, t, 311, dk, lt, .52, 14, y1=int(A.hz * .92), cells=7, cy=9, amount=am)
        for spr, x, y, sd in self.puffs:  # the heaped ones ride out and back, so the loop has no seam
            rgb = F.overlay(rgb, spr, x + 3.5 * sin(t + sd * .31), y, .94 if self.look != "night" else .86)
        return rgb

    def wheat(self, p, t, lo, hi):
        """Rows lo to hi, bending as the gusts cross the field; what bends catches the light."""
        haze = self.day["haze"]
        w = self.at.size[0]
        for z, row in self.stalks[lo:hi]:
            k = .20 * (1 - z)
            stem = [mixc(q, haze, k) for q in ("#6c6c28", "#94862e", "#b89c3c")]
            ears = [mixc(q, haze, k) for q in ("#a87420", "#d09a2c", "#ecc048", "#ffe07c", "#fff4b4")]
            for x, y, h, ph, tone in row:
                g = math.sin(TAU * (x / (w * .5 if w > 200 else 110) - t * 2 + z * .35)) * .5 + .5
                g = g * g * g
                b = (.35 * math.sin(TAU * (t * 2 + ph)) + 3.0 * g) * (.35 + .65 * z)
                tx, ty = x + b, y - h + abs(b) * .25
                p.line([(x, y), (x + b * .35, y - h * .5), (tx, ty)], stem[tone], 0, .85)
                n = 2 + int(self.at.ear * z + .5)
                c = min(3, tone + (g > .55) + (z > .5) * (ph > .7))
                if n < 4:
                    p.line([(tx, ty), (tx + b * .15, ty - n)], ears[c], 0, .95)
                    continue
                for j in range(n):  # the ear, grain by grain
                    a, q = tx + b * .10 * j, ty - j
                    p.dot(a, q, ears[min(4, c + (j % 2))], 0, .95)
                    p.dot(a + (1 if j % 2 else -1), q, ears[max(0, c - (j % 2 == (self.side < 0)))], 0, .95)
                a, q = tx + b * .10 * n, ty - n
                p.dot(a, q, ears[min(4, c + 1)], 0, .95)
                if z > .4:  # its beard
                    p.line([(a - 1, q), (a - 2, q - 2)], ears[c], 0, .95); p.line([(a + 1, q), (a + 2, q - 2)], ears[c], 0, .95)

    def dyn(self, p, t):
        A, D = self.at, self.day
        mx, mg, mh, mw = A.mill
        F.sails(p, mx, mg - mh - 2, A.sails, t, 6, -self.side)
        if A.barn:
            F.rooster(p, *self.vane, t)
        if self.look != "night":
            for i, (x, y) in enumerate(A.hens):
                F.hen(p, x + 2 * sin(t + i * .4), y, t, i)
        x, g = A.man
        back = sum(1 for y, h in A.rows if y < g - (12 if A is Wide else 2))
        self.wheat(p, t, 0, back)
        for i, (a, b, z) in enumerate(sorted(A.pumpkins, key=lambda q: q[1])):
            if b < g:
                F.pumpkin(p, a, b, z, self.side, seed=i)
        a, b = F.scarecrow(p, x, g, t, self.side)
        if self.look == "night":
            F.owl(p, a, b, t)
        else:
            F.crow(p, a, b, t)
        self.wheat(p, t, back, len(A.rows))
        if self.front:
            F.put(p, self.front)
        for i, (a, b, hh) in enumerate(A.suns):
            F.sunflower(p, a, b, hh, t, self.side, i)

    # ---------------------------------------------------------------- light and air
    def lights(self, t):
        A, D, (w, h) = self.at, self.day, self.at.size
        x, y, _ = A.orbs[self.look]
        out = [(x, y + 14, w * .85, h * .95, D["key"], D["k"], .03 if self.look != "night" else 0)]
        if self.look in ("dawn", "dusk"):
            out.append((x, A.floor + 12, w * .42, 40, D["key"], D["k"] * .55, 0))
        L = D["lamps"]
        if L > .2:
            for i, (a, b, z) in enumerate(self.wins):
                out.append((a, b + 3, 13 + z, 13 + z * .6, (1.0, .72, .36), L * .62 * lantern_glow(t, i * .37), .06))
            for i, (a, b) in enumerate(self.lanterns):
                big = (a, b) == self.gate
                out.append((a, b + 3, 52 if big else 24, 34 if big else 18, (1.0, .74, .38), L * (1.25 if big else .8) * lantern_glow(t, i * .23), .20 if big else .12))
        return out

    def smoke(self, rgb, x0, y0, t, col, k0=.7, up=44, drift=26, n=9, r0=1.8):
        for i in range(n):
            q = (t + i / n) % 1
            x, y, r = x0 + q * drift + 3 * sin(q * 1.5 + t), y0 - q * up, r0 + q * 7
            k = np.clip(1.3 - np.sqrt((V.X - x) ** 2 + (V.Y - y) ** 2) / r, 0, 1) * k0 * (1 - q)
            rgb = rgb * (1 - k[..., None]) + arr(col) * k[..., None]
        return rgb

    def air(self, rgb, L, t):
        A, D, wide = self.at, self.day, self.at is Wide
        if D["mist"]:
            rgb = mist(rgb, L, t, 321, mixc("#ffffff", D["haze"], .45), A.floor - 4, 8, D["mist"], 26)
            if self.look == "dawn":
                rgb = mist(rgb, L, t, 323, "#fbdccc", A.floor + (18 if wide else 40), 10, .40, 34)
        rgb = self.smoke(rgb, self.chimney[0], self.chimney[1], t, mixc({"night": "#8c98c0", "dawn": "#fbe4dc", "day": "#ffffff", "dusk": "#f0b8a0"}[self.look], D["haze"], .2), .62)
        if D["rays"]:
            x, y, _ = A.orbs[self.look]
            col = {"dawn": "#ffd8a0", "day": "#fff8d0", "dusk": "#ffb464"}[self.look]
            rgb = rays(rgb, x, y, col, D["rays"] * (1 if wide else .7), t, 1.2, 24, 230 if wide else 170)
        return rgb

    def post(self, d, t):
        A, look, (w, h) = self.at, self.look, self.at.size
        area = 1.0 if A is Wide else .6
        if look != "night":
            birds(d, t, 5, w * .38, h * .10, {"dawn": (92, 72, 120), "day": (52, 76, 112), "dusk": (76, 40, 76)}[look], 1, w * .32)
        if look in ("night", "dusk"):
            fireflies(d, t, int((40 if look == "night" else 18) * area), (12, A.floor, w - 12, h - 8), "#fff4a0", 4, (196, 200, 100))
        if look in ("day", "dawn"):
            r = random.Random(4)
            for _ in range(int(46 * area)):  # chaff and pollen on the wind
                x0, y0, sp, ph = r.uniform(0, w), r.uniform(A.hz - 24, h - 8), r.choice((1, 1, 2)), r.random()
                x, y = (x0 + sp * w * t * .5) % w, y0 + 3 * sin(t * sp + ph)
                q = (x / w) % 1
                b = .5 + .5 * sin(t * 3 + ph)
                if b > .5 and .04 < (x0 / w + sp * t * .5) % 1 < .96 and (sp == 2 or (t > .06 and t < .94)):
                    d.point((x, y), fill=(255, 250, 214) if b > .85 else (232, 212, 150))
        if look == "day":
            for i, col in enumerate(((255, 255, 255), (255, 214, 72), (150, 196, 255))):  # butterflies
                x0, y0 = ((150, 122), (300, 128), (62, 126))[i] if A is Wide else ((34, 196), (110, 206), (60, 236))[i]
                x, y = x0 + 13 * sin(t + i * .3), y0 + 5 * sin(t * 2 + i * .4)
                z = 2 if sin(t * 10 + i) > 0 else 1
                for q in (-1, 1):
                    d.line((x + q, y - 1, x + q * z, y - 1), fill=col); d.point((x + q, y), fill=col)


def frames(look, tall=False, only=None):
    at = Tall if tall else Wide
    V.use(1, at.size[0], at.size[1], 0, 0)
    try:
        s = Farm(at, look)
        return [feather(s.frame(i / N)) for i in (range(N) if only is None else only)]
    finally:
        V.use()
