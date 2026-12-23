"""Construction in "living light", built up as you level: the shack you learned the skill at, a ruin at level 1, goes up
stone by stone until it stands as a manor at 99 (STAGES: the level each stage starts at; keep Core's Home.BuildStages the
same). It stands in a lake valley, and the day goes by as it is built (DAY: a misty dawn over the ruin, dusk over the
manor), so it isn't tinted by the hour. Approved as mockups/construction-fancy. Drawn with the trees' kit
(living_trees_kit.py: lit per pixel, 15 levels, a 4 s loop), the house itself by living_construction_house.py; wide
(432x150) and tall (144x256): backdrops.py writes "construction_living_s<k>" and "..._portrait", and only the stage you
are at loads. SkillPanel shows it at 45%, as the trees' places.

What moves: builders hammer, haul and saw, a treadwheel crane swings its load, the camp fire burns; later the chimney
smokes, hens peck, a cat sleeps and the flag waves; mill, lake, mist, leaves, birds and fireflies."""

import math
import random

import numpy as np
from PIL import Image, ImageDraw

from . import living_combat as lc
from .living_combat import V, arr, peaks, ridge, sin
from .living_combat_scenes import clouds, disc, flame, mist, sparks
from .living_construction_house import CHAR, NEW, STONE, WOOD, House, beam, ivy, masonry, pick, sh, tiles
from .living_trees import LEAF, OAKB, birds, falling, fireflies, flowers, lantern_glow, woods
from .living_trees_kit import FPS, N, WATER, Scene, broad, feather, fern, fir, grass, ground, hazed, mixc, rays, rimmed, swayed  # noqa: F401 (FPS: backdrops.py)

STAGES = [1, 10, 20, 35, 50, 65, 80, 99]


class Wide:
    size, shore, lake, g, floor = (432, 150), 82, 98, 120, 99
    x0, step, bays, door, crossed = 162, 18, 6, 3, (2, 5)
    rise = (6, 26, 45, 73, 80)           # over the ground: plinth, upper floor, eaves, ridge, the gable's peak
    wing, tower, tall = 48, 20, (67, 93)
    big = ((20, 134, 124, 2, 0), (416, 136, 120, 3, 1))
    mid = ((66, 111, 62, 5, 0), (98, 107, 48, 6, 1), (352, 110, 60, 7, 1), (384, 113, 72, 4, 0))
    tops = ((120, 36, 92), (196, 58, 64), (330, 30, 104), (262, 54, 60), (420, 50, 70), (30, 56, 74))
    village, mill, sunx = (276, 334), 131, 76
    tent, fire, saw, lumber, cart, crane = 66, 101, 143, 120, 350, 318
    well, hens, beds = 110, (196, 128), (316, 366)


class Tall:
    size, shore, lake, g, floor = (144, 256), 160, 176, 208, 177
    x0, step, bays, door, crossed = 36, 16, 5, 2, (3,)
    rise = (6, 29, 51, 82, 90)
    wing, tower, tall = 34, 19, (88, 122)
    big = ((6, 203, 104, 2, 0), (137, 205, 112, 3, 1))
    mid = ((34, 188, 44, 5, 0), (104, 189, 40, 4, 1))
    tops = ((40, 92, 60), (106, 76, 78), (150, 104, 60), (72, 112, 44), (0, 112, 50))
    village, mill, sunx = (52, 90), 24, 32
    tent, fire, saw, lumber, cart, crane = None, 114, 4, 10, None, 127
    well, hens, beds = 20, (134, 227), None


# How the day stands at each stage. sky top to horizon; sun: (height 0..1 from the shore up, radius, disc, halo, strength);
# cloud: (shade, light, cover, amount); amb; key: the sun's light; haze: the far land's; mist, rays: how much; lamps; stars.
DAY = [
    dict(sky="#58707c #8ca0a4 #c0c8bc #e8dcb8", sun=(.26, 10, "#fff8e0", "#f0e0b0", .42), cloud=("#7c8c98", "#dce0dc", .40, .8), amb=(.60, .66, .72), key=(1, .90, .70), k=.26, haze="#b4c4c0", mist=.62, rays=.10, lamps=0, stars=0),
    dict(sky="#5078b8 #98a0cc #f0b4a4 #ffdc94", sun=(.14, 11, "#fff6d0", "#ffc880", .75), cloud=("#a88cac", "#ffdcc0", .50, .8), amb=(.70, .68, .76), key=(1, .74, .46), k=.46, haze="#e8bca8", mist=.34, rays=.24, lamps=0, stars=0),
    dict(sky="#4488cc #7cb4e0 #bce0e4 #f4f0cc", sun=(.50, 11, "#fffce8", "#fff0b0", .60), cloud=("#b0c4d8", "#ffffff", .50, .9), amb=(.84, .85, .86), key=(1, .92, .70), k=.30, haze="#c4dcdc", mist=.16, rays=.17, lamps=0, stars=0),
    dict(sky="#3480cc #60a8e4 #a4d4ec #dcf0e8", sun=(.84, 11, "#fffff0", "#fffcd0", .55), cloud=("#a8c4e0", "#ffffff", .44, .95), amb=(.92, .92, .92), key=(1, .96, .82), k=.20, haze="#bcdce4", mist=.08, rays=.12, lamps=0, stars=0),
    dict(sky="#4c90c8 #90c0d4 #e8e0b0 #ffdc90", sun=(.46, 12, "#fffae0", "#ffe49c", .70), cloud=("#c8c0b0", "#fffaec", .50, .85), amb=(.82, .79, .74), key=(1, .84, .52), k=.40, haze="#e0d8b0", mist=.14, rays=.22, lamps=0, stars=0),
    dict(sky="#5080b8 #a8b0b8 #f8d08c #ffc058", sun=(.24, 13, "#fff6cc", "#ffd070", .85), cloud=("#c89c84", "#ffe8bc", .48, .85), amb=(.74, .69, .66), key=(1, .76, .42), k=.54, haze="#f0cc94", mist=.18, rays=.26, lamps=.55, stars=0),
    dict(sky="#44488c #985c90 #ec7c64 #ffc068", sun=(.08, 13, "#fff0b8", "#ffa458", .95), cloud=("#84507c", "#ffac84", .46, .9), amb=(.60, .53, .63), key=(1, .60, .36), k=.60, haze="#e09078", mist=.24, rays=.24, lamps=.85, stars=0),
    dict(sky="#161e50 #38387c #84508c #f0906c", sun=None, cloud=("#383468", "#c87890", .50, .8), amb=(.45, .46, .68), key=(1, .56, .44), k=.26, haze="#80609c", mist=.30, rays=0, lamps=1.0, stars=1),
]


class Site(Scene):
    bloom = .8

    def __init__(self, at, stage):
        self.at, self.s, self.day, self.shore = at, stage, DAY[stage], at.shore
        self.amb = self.day["amb"]
        self.water = (mixc("#3c6c88", self.day["haze"], .25), .30)
        self.fires, self.smokes = [], []
        Scene.__init__(self, "construction-%s-%d" % (at.__name__, stage))

    def shade(self, p, poly, k):
        """Darkens what's painted inside a shape: a shadow on the ground."""
        m = Image.new("L", p.img.size)
        ImageDraw.Draw(m).polygon([(x, y) for x, y in poly], fill=255)
        a = np.asarray(p.img).astype(np.float64)
        q = (np.asarray(m) > 0) & ~(a == np.array(WATER)).all(-1)
        p.paste(q, a * np.array((k, k * 1.02, k * 1.08)), 0, .6)

    # ---------------------------------------------------------------- what stands still
    def build(self, p):
        A, D, s, r, (w, h) = self.at, self.day, self.s, self.rng, self.at.size
        if D["stars"]:
            self.stars = [(r.uniform(0, w), r.uniform(0, A.shore - 24), r.random(), r.random()) for _ in range(70 if w > h else 90)]
        self.valley(p)
        self.vale = np.asarray(p.img).copy()
        ground(p, ridge(5, A.floor, (12, 3), (50, 1)), "#3c6830", "#90b44c", 5, "#a8c060", tex=(70, 5), sun=-1)
        mk = [broad(("round", "oak")[i % 2], hh, LEAF[("normal", "oak")[i % 2]], OAKB, sd, .09, dab=(1.8, 3)) for i, (x, y, hh, sd, f) in enumerate(A.mid)]
        for (im, half), (x, y, hh, sd, f) in zip(mk, A.mid):
            p.ell(x - hh * .3, y - 2, x + hh * .36, y + 2, "#305428")
            p.tree((rimmed(hazed(im, D["haze"], .12), mixc("#fff0a0", D["haze"], .3), 1 if f else -1, -1, .4), half), x, y, .8, bool(f))
        keep = lambda x, y: self.bare(x, y)
        n = w * h // 110
        cols = ("#3a6a2a", "#5a8c34", "#80ac44", "#a8c854") if s else ("#40603a", "#5c7c40", "#84904c", "#a89c60")
        grass(p, r, n, A.floor + 5, h + 2, cols, (2, 6 if s else 9), keep=keep)
        self.yard(p)
        self.path(p)
        before = np.asarray(p.img).copy()
        back = before.copy()
        H = self.h = House(p, A, s, D["lamps"])
        self.house(p, H)
        self.lift(p, before)
        self.props(p, H)
        grass(p, r, w // 2, h - 10, h + 3, cols, (3, 7 if s else 10), keep=keep)
        if s != 1:
            flowers(p, r, (18, 0, 26, 30, 34, 60, 80, 90)[s] * w * (h - A.floor) // 23000 + 4, h - 14, h - 1, ("#fff4d8", "#f8d048", "#e87858", "#b8a0f0"), keep=keep)
        for x, y, z in ((w * .06, h - 3, 12), (w * .93, h - 4, 13), (w * .27, h - 1, 8), (w * .76, h, 9)):
            fern(p, x, y, z, "#2c5c30", "#80b04c")
        for x, y, z in ((w * .12, h - 5, 13), (w * .87, h - 7, 11), (w * .15, h - 3, 8)):
            lc.boulder(p, x, y, z, z * .62, "#5c625c", "#8c9284", "#ccd0b4", sun=-1)
        self.over = None
        if A is Tall:  # upright, the big trees stand behind the house: it is put back over them each frame
            m = Image.fromarray(((np.asarray(p.img) != back).any(-1) * 255).astype(np.uint8))
            self.over = (m, p.img.copy(), p.em.copy(), p.ca.copy())
        self.near = []
        for x, y, hh, sd, f in A.big:
            im, half = broad("oak", hh, LEAF["oak" if f else "normal"], OAKB, sd, .10)
            self.near.append((rimmed(im, "#fff0a0", 1 if f else -1, -1, .5), half, x, y, bool(f)))

    def valley(self, p):
        """The far shore: snow peaks, wooded hills, a village and its mill, and the lake that mirrors them."""
        A, D, r, (w, h) = self.at, self.day, random.Random(8), self.at.size
        hz = D["haze"]
        for sd, tops, dk, lt, k in ((31, A.tops, "#5c6c94", "#a8b0c8", .30),):
            top = peaks(sd, A.shore, tops, 4)
            ground(p, top, mixc(dk, hz, k), mixc(lt, hz, k), sd, lit=.12, haze=(hz, .85), slope=1.5, tex=(90, 12), sun=-1)
            y = np.interp(V.X, np.arange(lc.W), top)
            peak = min(a[1] for a in A.tops)
            dep = V.Y - y
            sl = np.roll(top, -4) - np.roll(top, 4)
            sl = np.interp((V.X - dep * .5) % lc.W, np.arange(lc.W), (sl + np.roll(sl, 3) + np.roll(sl, -3)) / 3)
            side = sl + 5 * (lc.fbm(37, V.X, V.Y, 110, 9) - .5) < 0
            snow = (dep >= 0) & (V.Y < peak + 15 + 14 * (lc.fbm(33, V.X, V.Y, 120, 30) - .5) * 2 + 3 * lc.dsin(V.X * .8 + V.Y * .3))
            p.paste(snow, np.where(side[..., None], arr(mixc("#ffffff", hz, .12)), arr(mixc("#a8b8dc", hz, .20))), 0, .2)
        ground(p, ridge(41, A.shore - 12, (10, 7), (32, 2)), mixc("#3c6858", hz, .42), mixc("#7ca070", hz, .42), 41, lit=.12, haze=(hz, .3))
        woods(p, r, lambda q, z: fir(q, "24483c 34604c 4c7c54 6c9c60 90b868", OAKB, z), A.shore - 9, (12, 18), 7, hz, .46, .1, -4, w + 4)
        ground(p, ridge(43, A.shore - 5, (12, 3), (40, 1)), mixc("#4c7c44", hz, .30), mixc("#98b860", hz, .30), 43, lit=.15)
        woods(p, r, lambda q, z: broad("round", q, LEAF["normal"], OAKB, z, .08, dab=(1.2, 1.8)), A.shore - 1, (9, 15), 10, hz, .30, .15, -4, w + 4, (A.village[0] - 5, A.village[1] + 6))
        a, b = A.village
        for i, x in enumerate(range(a, b, 9)):  # the village
            y, hh, ww = A.shore - 1 - (i * 5) % 3, 5 + (i * 3) % 3, 7
            p.rect(x, y - hh, x + ww, y, mixc(("#f0dcb8", "#e4c4a0", "#ece0d0")[i % 3], hz, .22), 0, .3)
            p.rect(x + ww - 1, y - hh, x + ww, y, mixc("#a88c78", hz, .22), 0, .3)
            p.poly([(x - 1, y - hh), (x + 3, y - hh - 4), (x + ww + 1, y - hh)], mixc(("#b4502f", "#8c3a2a", "#5c6488")[(i * 2) % 3], hz, .22), 0, .3)
            for q in (2, 5):
                p.rect(x + q, y - hh + 2, x + q, y - hh + 3, "#ffd880" if D["lamps"] > .2 else mixc("#5c5868", hz, .3), D["lamps"], .3)
        x, y = (a + b) // 2 - 3, A.shore - 3  # its church
        p.rect(x, y - 14, x + 5, y, mixc("#e0d4bc", hz, .22), 0, .3); p.rect(x + 4, y - 14, x + 5, y, mixc("#a89c90", hz, .22), 0, .3)
        p.poly([(x - 1, y - 14), (x + 2.5, y - 23), (x + 6, y - 14)], mixc("#5c6488", hz, .22), 0, .3); p.rect(x + 2, y - 11, x + 3, y - 9, "#ffd880" if D["lamps"] > .2 else mixc("#5c5868", hz, .3), D["lamps"], .3)
        x, y = A.mill, A.shore - 5  # the mill on its rise (its sails turn: dyn)
        p.poly([(x - 4, y + 2), (x - 3, y - 12), (x + 3, y - 12), (x + 4, y + 2)], mixc("#f0e4cc", hz, .22), 0, .3); p.poly([(x + 1, y + 2), (x + 1, y - 12), (x + 3, y - 12), (x + 4, y + 2)], mixc("#b8a898", hz, .22), 0, .3)
        p.poly([(x - 4, y - 12), (x, y - 17), (x + 4, y - 12)], mixc("#8c3a2a", hz, .2), 0, .3)
        p.rect(0, A.shore, w, A.lake + 8, WATER, 0, .4)
        for x in range(0, w):  # its shore line
            if math.sin(x * .7) + math.sin(x * .23) > -.6:
                p.dot(x, A.shore, mixc("#c8c08c", hz, .3), 0, .3)
        r2 = random.Random(12)
        for q in range(9 if w > h else 5):  # reeds on the near side
            x = r2.randint(0, w)
            for _ in range(7):
                a, hh = x + r2.gauss(0, 5), r2.randint(5, 10)
                p.line([(a, A.floor + 5), (a + r2.choice((-1, 0, 1)), A.floor + 4 - hh)], r2.choice(("#5c8440", "#88a850", "#3f6a38")), 0, .6)

    def mid(self, y):
        """The path's middle and half width at row y."""
        k = (y - self.at.g) / (self.at.size[1] - self.at.g)
        x = self.at.x0 + (self.at.door + .5) * self.at.step
        return x + (34 if self.at is Wide else 16) * k * k + 4 * math.sin(k * 4), 8 + 13 * k

    def bare(self, x, y):
        A = self.at
        n = A.bays * A.step
        if y < A.g + 6 and A.x0 - 26 < x < A.x0 + n + (A.wing + 2 if self.s >= 6 else 12) and self.s:
            return True
        m, hw = self.mid(max(A.g, y))
        if y > A.g and abs(x - m) < hw + 1:
            return self.s > 0 or random.Random(int(x) * 97 + y).random() < .4
        if 1 <= self.s <= 4:
            q = ((x - A.x0 - n * .5) / (n * .95)) ** 2 + ((y - A.g - 4) / 12) ** 2
            return q < .8
        return False

    def yard(self, p):
        """Trodden earth while it's a building site."""
        A, r = self.at, random.Random(4)
        n = A.bays * A.step
        if 1 <= self.s <= 4:
            for y in range(A.g - 6, A.g + 17):
                for x in range(0, A.size[0]):
                    q = ((x - A.x0 - n * .5) / (n * .95)) ** 2 + ((y - A.g - 4) / 12) ** 2 + .16 * math.sin(x * .31 + y) + .10 * math.sin(x * .13)
                    if q < 1:
                        v = r.random()
                        p.dot(x, y, "#a07c50" if v < .62 else "#8c6a44" if v < .86 else "#c09a68")

    def path(self, p):
        A, r = self.at, random.Random(6)
        for y in range(A.g + 2, A.size[1]):
            x, hw = self.mid(y)
            for q in range(int(x - hw), int(x + hw) + 1):
                v = r.random()
                if self.s == 0 and v < .30:
                    continue
                p.dot(q, y, ("#6c5438" if abs(q - x) > hw - 1.5 and not (1 <= self.s <= 4 and y < A.g + 15) else "#b08e5e" if v < .6 else "#9a7a50" if v < .86 else "#ccac78"))
        if self.s >= 5:  # flagstones
            y = A.g + 11
            while y < A.size[1] + 4:
                x, hw = self.mid(y)
                k = (y - A.g) / 30
                z = 4 + 3 * k
                q = x - hw + r.randint(0, 3)
                while q < x + hw - 3:
                    ww = r.uniform(5, 8) * (.8 + .5 * k)
                    p.ell(q, y - z * .55, q + ww, y + z * .4, "#74685c"); p.ell(q, y - z * .6, q + ww - 1, y + z * .2, r.choice(("#b8ae9c", "#a49a8c", "#ccc0a8")))
                    p.line([(q + 1.5, y - z * .55), (q + ww - 2.5, y - z * .55)], "#e8dcc0")
                    q += ww + 1
                y += z

    def lift(self, p, before):
        """The sun's edge on the house: whatever of it faces the open air on the left or above."""
        a = np.asarray(p.img).astype(np.float64)
        new = (a != before).any(-1)
        e = new & (~np.roll(new, 1, 1) | ~np.roll(np.roll(new, 1, 0), 1, 1))
        e[:, 0] = e[0] = False
        k = .16 + .55 * self.day["k"]
        a[e] += (arr(mixc("#ffffff", "#ffe08c", .6)) - a[e]) * k
        p.img = Image.fromarray(a.astype(np.uint8))
        p.ds = [ImageDraw.Draw(i) for i in (p.img, p.em, p.ca)]

    def house(self, p, H):
        A, s, g = self.at, self.s, self.at.g
        n = A.bays * A.step
        end = A.x0 + n + (A.wing if s >= 6 else 0)
        if s:  # its shadow, down the slope to the right
            top = {1: 6}.get(s, 52)
            self.shade(p, [(A.x0 - (A.tower if s > 6 else 0), g), (end, g), (end + top * .8, g + 9), (A.x0 + 26, g + 9)], .66)
        if s == 0:
            self.shade(p, [(A.x0 - 8, g - 2), (end, g - 2), (end + 26, g + 7), (A.x0 + 10, g + 7)], .7)
            H.ruin()
            return
        if s == 1:
            self.footings(p, H)
            return
        if s == 7:
            H.tower()
        if s <= 3:
            H.frame(.70, 6, -3, braces=False)
            H.hearth(H.rd - (0 if s == 3 else -10))
        if s == 4:
            H.rafters(.42)
            H.stack()
        if s >= 5:
            H.stack()
            H.roof()
        H.plinth()
        if s >= 3:
            H.walls(part=s == 3)
        H.frame(cols=NEW if s == 2 else WOOD)
        if s == 2:
            pass
        elif s == 3:
            H.gable("frame")
            H.entrance(False)
            for i in (0, A.bays - 2):  # window holes in the stone
                x = H.posts[i] + A.step // 2
                p.rect(x - 4, H.f2 + 5, x + 4, H.f1 - 5, "#3a3034"); p.rect(x - 5, H.f2 + 4, x + 5, H.f2 + 5, NEW[3]); p.rect(x - 5, H.f1 - 5, x + 5, H.f1 - 4, STONE[4])
        elif s == 4:
            H.gable("walled")
            H.entrance(False)
            self.openings(H, False)
        else:
            H.gable("done")
            self.openings(H, True)
            H.dormer(H.posts[A.bays - (3 if A.bays > 5 else 2)] + (A.step // 2 if A.bays > 5 else 1))
            H.entrance()
        if s >= 6:
            H.wing()
        if s >= 6:
            ivy(p, H.x0 + 4, g - 5, 10, 50, 3, "#f490b0" if s > 6 else None)
            ivy(p, H.x1 - 3, g - 5, 9, 34, 4)

    def openings(self, H, done):
        """Windows: a wide bay under the gable, a pair in it, and one a bay elsewhere."""
        A, p = self.at, H.p
        up, dn = int(H.ev) + 5, int(H.f2) + 6
        hh = int(H.f2 - H.ev) - 11
        spots = [(H.gm - 8, up, 16, hh, 4), (H.gm - 9, dn, 18, 8, 5)]
        for i in range(2, A.bays):
            x = H.posts[i] + A.step // 2
            if i not in A.crossed:
                spots.append((x - 3, up, 7, hh, 2))
            if i != A.door:
                spots.append((x - 3, dn, 7, 7, 2))
        for j, (x, y, w, h, b) in enumerate(spots):
            if done:
                H.window(x, y, w, h, on=self.s >= 7 or j % 3 != 2, bars=b, shut=w < 10 or y == up, box=y != up or w > 10)
            else:
                p.rect(x - 2, y - 2, x + w + 1, y + h + 1, NEW[1]); p.rect(x, y, x + w - 1, y + h - 1, "#342c34"); p.line([(x - 2, y - 2), (x + w + 1, y - 2)], NEW[4])

    def footings(self, p, H):
        """Level 10: the trench, the first stones, string on its stakes, and the old hearth mended."""
        g, r = self.at.g, random.Random(9)
        p.rect(H.x0 - 6, g - 1, H.x1 + 6, g + 3, "#5c4430"); p.line([(H.x0 - 6, g - 1), (H.x1 + 6, g - 1)], "#3c2c22")
        H.hearth(H.f2 - 6, .05)
        H.plinth(.62)
        masonry(p, H.x1 - 12, H.f1 + 2, H.x1 + 4, g, 44, wide=(6, 9))
        for q in (.0, .5, 1.0):
            x = H.x0 - 11 + (H.x1 - H.x0 + 22) * q
            beam(p, x, g - 15, x, g + 3, 2, NEW)
            p.rect(x - 1, g - 12, x + 1, g - 11, "#f0f0e4")
        for i in range(4):  # spoil heaps
            x = H.x0 + 20 + i * (H.x1 - H.x0 - 30) / 3 + r.randint(-4, 4)
            lc.boulder(p, x, g + 9, 18, 6, "#6c4e34", "#94704a", "#c09a68", sun=-1)

    # ---------------------------------------------------------------- the yard's things
    def lumber(self, p, x, y, n=5, w=34):
        for k in range(n):
            col = NEW[2 + (k * 7) % 2]
            p.rect(x + (k * 5) % 3, y - 3 - k * 3, x + w - (k * 3) % 4, y - 1 - k * 3, col); p.line([(x + (k * 5) % 3, y - 3 - k * 3), (x + w - (k * 3) % 4, y - 3 - k * 3)], NEW[4]); p.line([(x, y - 1 - k * 3), (x + w - 2, y - 1 - k * 3)], NEW[0])
            for q in (.2, .55, .8):
                p.dot(x + w * q + k % 3, y - 2 - k * 3, NEW[1])
        for q in (4, w - 7):
            p.rect(x + q, y, x + q + 3, y + 1, WOOD[1])

    def stones(self, p, x, y, n=4, cols=("#9a9488", "#b4ac98", "#847e76")):
        for row in range(n):
            for i in range(n - row):
                a, b = x + i * 7 + row * 3.5, y - row * 5
                p.rect(a, b - 4, a + 6, b, cols[(i * 2 + row) % 3]); p.line([(a, b - 4), (a + 6, b - 4)], "#e0d8c0"); p.line([(a, b), (a + 6, b)], "#5c5854"); p.line([(a + 6, b - 4), (a + 6, b)], "#5c5854")

    def tent(self, p, x, y):
        p.ell(x - 26, y - 3, x + 30, y + 4, "#345a2c")
        for i in range(-22, 23):  # canvas, seamed and sagging
            h = 27 * (1 - abs(i) / 23) ** .9
            for j in range(int(h) + 1):
                v = 1.06 if i < -1 else .78
                v -= .10 * (abs(i) % 8 == 7) + .05 * math.sin(j * .5 + i)
                p.dot(x + i, y - j, sh("#e8d8ac", v))
        p.line([(x - 22, y), (x, y - 28)], "#fff4cc")
        p.poly([(x - 6, y), (x + 1, y - 20), (x + 7, y)], "#4c3a34"); p.poly([(x - 6, y), (x + 1, y - 20), (x - 1, y)], "#c4b080")
        p.line([(x, y - 33), (x, y - 27)], WOOD[2]); p.poly([(x + 1, y - 33), (x + 8, y - 31), (x + 1, y - 29)], "#c84838")
        for s in (-1, 1):
            p.line([(x + s * 20, y - 3), (x + s * 28, y + 3)], "#d8cca8"); p.line([(x + s * 28, y + 1), (x + s * 28, y + 4)], WOOD[2])
        p.rect(x + 11, y - 6, x + 17, y + 1, "#8c5c38"); p.line([(x + 11, y - 6), (x + 17, y - 6)], "#c08c54"); p.line([(x + 11, y - 3), (x + 17, y - 3)], "#4c3020")

    def cart(self, p, x, y, load="stone"):
        p.ell(x - 22, y - 2, x + 24, y + 3, "#345a2c")
        if load == "stone":
            self.stones(p, x - 14, y - 14, 4)
        else:
            r = random.Random(2)
            for _ in range(60):
                a, b = x + r.uniform(-16, 16), y - 15 - r.random() * 7
                p.rect(a, b, a + 1, b + 1, r.choice(("#3c7030", "#5c9440", "#e86070", "#ffd050", "#fff4ec", "#c880f0")))
        beam(p, x - 20, y - 12, x + 20, y - 12, 4, WOOD); beam(p, x + 20, y - 11, x + 36, y - 2, 2, WOOD)
        for a in (-19, -7, 5, 17):
            p.rect(x + a, y - 17, x + a + 1, y - 10, WOOD[3])
        p.line([(x - 20, y - 17), (x + 20, y - 17)], WOOD[4])
        for a in (-11, 11):
            p.ell(x + a - 8, y - 14, x + a + 7, y + 1, WOOD[0]); p.ell(x + a - 6, y - 12, x + a + 5, y - 1, "#a8784c")
            for q in range(4):
                u, v = 6 * math.cos(q * math.pi / 4), 6 * math.sin(q * math.pi / 4)
                p.line([(x + a - u, y - 6.5 - v), (x + a - 1 + u, y - 6.5 + v)], WOOD[1])
            p.ell(x + a - 2, y - 8, x + a + 1, y - 5, WOOD[4])

    def barrel(self, p, x, y):
        for i in range(-4, 5):
            p.line([(x + i, y - 11 + (abs(i) == 4)), (x + i, y - (abs(i) == 4))], pick(WOOD, 3.6 - (i + 4) * .38))
        for q in (3, 8):
            p.line([(x - 4, y - q), (x + 4, y - q)], "#4c4c58")
        p.ell(x - 4, y - 13, x + 4, y - 10, "#54849c"); p.line([(x - 2, y - 12), (x + 1, y - 12)], "#b0dce4")

    def scaffold(self, p, x0, x1, y, tiers):
        """Poles lashed together, planks across, a ladder up."""
        for x in range(int(x0), int(x1) + 1, max(12, int((x1 - x0) / 3))):
            beam(p, x, y - tiers[-1] - 9, x, y, 2, NEW, .92)
        for i, t in enumerate(tiers):
            p.rect(x0 - 4, y - t, x1 + 4, y - t + 1, NEW[3]); p.line([(x0 - 4, y - t + 2), (x1 + 4, y - t + 2)], NEW[0])
            b = y - (tiers[i - 1] if i else 0)
            p.line([(x0 + 1, b), (x0 + 12, y - t + 2)] if i % 2 else [(x1 - 12, b), (x1 - 1, y - t + 2)], NEW[1])
        a = x1 - 9
        for q in (0, 5):
            p.line([(a + q + 5, y), (a + q, y - tiers[0] - 5)], NEW[1])
        for q in range(2, tiers[0] + 4, 3):
            e = 5 * (1 - q / (tiers[0] + 5))
            p.line([(a + e, y - q), (a + e + 5, y - q)], NEW[4])

    def props(self, p, H):
        A, s, g, wide = self.at, self.s, self.at.g, self.at is Wide
        if s == 0:
            x = A.x0 - 22 if wide else 24  # a board says it's yours now
            beam(p, x, g + 1, x, g + 13, 2, WOOD); p.rect(x - 9, g - 8, x + 10, g + 1, WOOD[2]); p.line([(x - 9, g - 8), (x + 10, g - 8)], WOOD[4]); p.line([(x - 9, g + 1), (x + 10, g + 1)], WOOD[0])
            p.poly([(x - 5, g - 3), (x, g - 7), (x + 5, g - 3)], "#e8d8a8"); p.rect(x - 3, g - 3, x + 3, g - 1, "#e8d8a8")
            self.barrow(p, A.x0 + A.bays * A.step + 20 if wide else 116, g + 13)
            for x, y, z, sd in ((A.x0 + 40, g + 14, 11, 3), (A.x0 + A.bays * A.step - 26, g + 16, 13, 5)):
                fern(p, x, y, z, "#34583a", "#7ca05c")
            self.crow = (H.hx + 1, H.rd + 10)
            return
        if s <= 4:
            if wide:
                self.tent(p, A.tent, g + 4)
                self.stones(p, 303, g + 12, 4, ("#b4502f", "#d4713f", "#984030") if s > 2 else ("#9a9488", "#b4ac98", "#847e76"))
                self.cart(p, A.cart + 14, g + 6)
                self.barrel(p, 288, g + 12)
                self.lumber(p, A.lumber - 4, g + 6, (5, 6, 5, 4, 3)[s], 30)
                self.fires.append((A.fire, g + 7))
            else:
                self.lumber(p, 4, g + 12, 5, 30)
                self.stones(p, 104, g + 13, 3, ("#b4502f", "#d4713f", "#984030") if s > 2 else ("#9a9488", "#b4ac98", "#847e76"))
                self.fires.append((A.fire, g + 28))
            for x, y in self.fires:
                p.ell(x - 8, y - 1, x + 8, y + 4, "#3a2c24")
                for q in range(8):
                    a = q * math.tau / 8
                    p.ell(x + 8 * math.cos(a) - 2, y + 2 + 3 * math.sin(a) - 1, x + 8 * math.cos(a) + 1, y + 2 + 3 * math.sin(a) + 1, ("#8c8880", "#b0a898")[q % 2])
                beam(p, x - 6, y + 2, x + 6, y, 2, CHAR); beam(p, x - 5, y, x + 6, y + 2, 2, WOOD)
            if s >= 2:
                x1 = H.x1
                t = (int(g - H.f2) + 1, int(g - H.ev) + 1)
                self.boards = (x1 - A.step * 2 + 4, x1 + 6, g + 2, t)
                if s != 4:
                    self.scaffold(p, x1 - A.step * 2 + 4, x1 + 6, g + 2, t)
                self.mast(p, A.crane, g + 6)
            # the trestles: a log on two crosses (the sawyers: dyn)
            x, y = A.saw + (0 if wide else 30), g + (19 if wide else 32)
            for q in (-13, 13):
                beam(p, x + q - 4, y, x + q + 4, y - 11, 2, WOOD); beam(p, x + q + 4, y, x + q - 4, y - 11, 2, WOOD)
            for j in range(6):
                p.line([(x - 21, y - 14 + j), (x + 21, y - 14 + j)], pick(NEW, 3.4 - j * .5))
            p.ell(x - 23, y - 14, x - 19, y - 9, NEW[4]); p.ell(x - 22, y - 13, x - 20, y - 10, NEW[2])
            self.log = (x, y)
            return
        # a garden, from the finished house on
        m = random.Random(21)
        for side in (-1, 1):  # beds along the front
            a = H.door + side * 18
            b = H.x0 - 3 if side < 0 else H.x1 + 2
            for x in range(int(min(a, b)), int(max(a, b))):
                p.rect(x, g + 1, x, g + 4, "#5c4030"); p.dot(x, g + 5, "#b0a48c" if x % 5 else "#6c6458")
                if x % 2 == 0:
                    hh = 3 + 3 * abs(math.sin(x * .41)) + m.random() * 2
                    p.line([(x, g + 3), (x + m.choice((-1, 0, 1)), g + 3 - hh)], m.choice(("#3c7434", "#5c9840")))
                    p.rect(x, g + 2 - hh, x + 1, g + 3 - hh, m.choice(("#f05868", "#ffd050", "#fff4ec", "#d880f0", "#ff9850")))
        if wide:
            self.cart(p, 350, g + 5, "flowers")  # the builders' cart, planted up
            self.bench(p, 142, g + 11)
            self.apple(p, 88, g + 2)
        if s >= 6:
            self.wellhead(p, A.well, g + (15 if wide else 25))
            if wide:
                for k in range(2):  # a row of cabbages, one of carrots
                    y, a, b = g + 10 + k * 6, A.beds[0] - k * 4, A.beds[1] - k * 4
                    p.rect(a, y - 1, b, y + 1, "#6c4a30"); p.line([(a, y + 2), (b, y + 2)], "#48301f")
                    for x in range(a + 3, b, 5 if k else 7):
                        if k:
                            p.line([(x, y), (x - 1, y - 5)], "#5c9840"); p.line([(x, y), (x + 1, y - 4)], "#84bc50"); p.dot(x, y, "#f08838")
                        else:
                            p.ell(x - 3, y - 5, x + 3, y, "#3f7c3c"); p.ell(x - 2, y - 5, x + 1, y - 2, "#8cc864"); p.dot(x - 1, y - 4, "#d0f098")
            self.fence(p, H, True)
        if s >= 7:
            for x, y in ((128, g + 4), (322, g + 5)) if wide else ():
                self.post_lamp(p, H, x, y)
            for sd in (-1, 1):  # clipped trees either side of the steps
                x = H.door + sd * 21
                p.rect(x - 3, g + 4, x + 3, g + 9, "#b4623c"); p.line([(x - 3, g + 4), (x + 3, g + 4)], "#e89860"); p.rect(x, g - 1, x, g + 4, WOOD[1])
                for q, z in ((-3, 4.5), (-10, 3.2), (-15, 2)):
                    p.ell(x - z, g + q - z, x + z, g + q + z, "#2c6034"); p.ell(x - z, g + q - z, x + z * .4, g + q + z * .3, "#5c9c44"); p.dot(x - z * .4, g + q - z * .6, "#a8d468")

    def barrow(self, p, x, y):
        p.ell(x - 16, y - 2, x + 14, y + 2, "#34502c")
        p.poly([(x - 10, y - 12), (x + 9, y - 12), (x + 5, y - 4), (x - 6, y - 4)], WOOD[2]); p.line([(x - 10, y - 12), (x + 9, y - 12)], WOOD[4])
        beam(p, x + 6, y - 9, x + 20, y - 13, 2, WOOD); p.line([(x + 6, y - 5), (x + 8, y)], WOOD[1])
        p.ell(x - 13, y - 7, x - 5, y + 1, WOOD[0]); p.ell(x - 11, y - 5, x - 7, y - 1, WOOD[3])
        beam(p, x - 4, y - 13, x - 9, y - 27, 2, WOOD); p.rect(x - 12, y - 32, x - 6, y - 26, "#98a8b8"); p.line([(x - 12, y - 32), (x - 12, y - 26)], "#e8f4fc")  # a spade
        beam(p, x + 3, y - 13, x + 6, y - 24, 2, WOOD); p.rect(x + 1, y - 27, x + 11, y - 23, "#6c7484"); p.line([(x + 1, y - 27), (x + 11, y - 27)], "#c8d4e0")  # a mallet

    def bench(self, p, x, y):
        p.ell(x - 12, y - 1, x + 13, y + 2, "#345a2c")
        for q in (-10, 8):
            p.rect(x + q, y - 6, x + q + 1, y, WOOD[1])
        for q in (-13, -10):
            p.line([(x - 11, y + q), (x + 10, y + q)], WOOD[3 if q == -10 else 4])
        p.rect(x - 11, y - 7, x + 10, y - 6, WOOD[4]); p.line([(x - 11, y - 5), (x + 10, y - 5)], WOOD[1])
        self.cat = (x + 3, y - 8)

    def apple(self, p, x, y):
        im, half = broad("round", 54, "24542c 387838 5c9c40 8cc450 c4e070", OAKB, 9, .10, dab=(2, 3.2))
        p.ell(x - 18, y - 2, x + 22, y + 3, "#345a2c")
        p.tree((rimmed(im, "#fff0a0", -1, -1, .45), half), x, y, .9)
        r = random.Random(14)
        for _ in range(17):
            a, b = x + r.gauss(0, 8), y - 38 + r.gauss(0, 7)
            p.rect(a, b, a + 1, b + 1, "#d83c34"); p.dot(a, b, "#ff9880")
        for a in (-9, 4, 12):
            p.rect(x + a, y + 1, x + a + 1, y + 2, "#d83c34")

    def fence(self, p, H, first=False):
        A = self.at
        y = A.size[1] - (11 if A is Wide else 18)
        m, hw = self.mid(y)
        for x in range(-2, A.size[0] + 4, 6):
            if abs(x - m) < hw + 7:
                continue
            p.rect(x, y - 11, x + 2, y + 1, "#ece0c8"); p.dot(x + 1, y - 12, "#ece0c8"); p.line([(x + 2, y - 11), (x + 2, y + 1)], "#a89880")
            if abs(x + 6 - m) >= hw + 7:
                for q in (9, 4):
                    p.line([(x + 3, y - q), (x + 5, y - q)], "#d0c4a8"); p.line([(x + 3, y - q + 1), (x + 5, y - q + 1)], "#8c7c68")
        for s in (-1, 1):
            x = m + s * (hw + 4)
            p.rect(x - 2, y - 15, x + 2, y + 2, STONE[3]); p.line([(x - 2, y - 15), (x - 2, y + 2)], STONE[4]); p.line([(x + 2, y - 15), (x + 2, y + 2)], STONE[1]); p.rect(x - 3, y - 17, x + 3, y - 15, STONE[4])
            if self.s >= 7:  # a lantern on each gatepost
                p.rect(x - 2, y - 24, x + 2, y - 18, "#34303c"); p.rect(x - 1, y - 23, x + 1, y - 19, "#ffe8a0", 1); p.poly([(x - 3, y - 24), (x, y - 27), (x + 3, y - 24)], "#34303c")
                if first:
                    H.lanterns.append((x, y - 21))

    def wellhead(self, p, x, y):
        p.ell(x - 15, y - 4, x + 17, y + 4, "#345a2c")
        clip = lambda a, b: b > y - 15 + 2 * math.sqrt(max(0, 1 - ((a - x) / 12) ** 2)) and b < y + 3 * math.sqrt(max(0, 1 - ((a - x) / 12) ** 2))
        masonry(p, x - 12, y - 15, x + 12, y + 3, 55, clip=clip, lit=lambda a, b: 1.14 - .022 * (a - x + 12), wide=(4, 6))
        p.ell(x - 12, y - 17, x + 12, y - 10, STONE[4]); p.ell(x - 9, y - 16, x + 9, y - 11, "#22303c"); p.line([(x - 5, y - 12), (x + 4, y - 12)], "#5c8ca0")
        for q in (-11, 10):
            beam(p, x + q, y - 34, x + q, y - 13, 2, WOOD)
        beam(p, x - 11, y - 27, x + 10, y - 27, 2, WOOD); p.line([(x, y - 26), (x, y - 19)], "#e0d0a0"); p.rect(x - 3, y - 19, x + 2, y - 15, WOOD[3]); p.line([(x - 3, y - 17), (x + 2, y - 17)], "#4c4c58")
        tiles(p, y - 42, y - 32, lambda yy: (x - 6 - (yy - y + 42) * 1.0, x + 6 + (yy - y + 42) * 1.0), 56, lit=lambda a, b: 1.14 - .014 * (a - x + 16), moss=.12)

    def post_lamp(self, p, H, x, y):
        p.rect(x, y - 15, x + 1, y, "#34303c"); p.line([(x, y - 15), (x, y)], "#6c6478"); p.rect(x - 1, y - 1, x + 2, y, "#34303c")
        p.rect(x - 2, y - 21, x + 3, y - 15, "#34303c"); p.rect(x - 1, y - 20, x + 2, y - 16, "#ffe8a0", 1); p.poly([(x - 3, y - 21), (x + .5, y - 25), (x + 4, y - 21)], "#34303c")
        H.lanterns.append((x, y - 18))

    def mast(self, p, x, y):
        """The crane: a mast on a braced foot, a boom to the house, a wheel to walk it round (it turns: dyn)."""
        A = self.at
        reach, up = (34, 88) if A is Wide else (20, 98)
        beam(p, x - 11, y + 1, x + 13, y + 1, 3, WOOD)
        beam(p, x, y - up, x, y, 4, WOOD)
        for q in (-9, 9):
            beam(p, x + q, y, x, y - 18, 2, WOOD)
        beam(p, x + 9, y - up + 12, x - reach, y - up - 4, 3, WOOD, 1.1)
        beam(p, x, y - up + 24, x - reach * .6, y - up + 1, 2, WOOD)
        p.line([(x + 9, y - up + 12), (x + 12, y - 12)], "#d8c898")
        p.ell(x - reach - 2, y - up - 4, x - reach + 2, y - up, "#4c4c58"); p.dot(x - reach, y - up - 2, "#c8d0d8")
        self.boom = (x - reach, y - up)
        self.wheel = (x + (12 if A is Wide else 5), y - 13)

    # ---------------------------------------------------------------- what moves
    def man(self, p, x, y, coat, t, hat="#e8b848", face=1, arms=(), legs=0, k=1.0):
        """A builder, 15 px tall, straw-hatted. arms: where the hands are."""
        x, y = int(x), int(y)
        for q, up in ((-2, legs > 0), (1, legs < 0)):
            p.rect(x + q, y - 5, x + q + 1, y - (1 if up else 0), "#4c3c44"); p.rect(x + q, y - (1 if up else 0), x + q + 1 + (face > 0), y - (1 if up else 0), "#2c2024")
        p.rect(x - 3, y - 11, x + 3, y - 5, coat); p.line([(x - 3, y - 11), (x - 3, y - 5)], sh(coat, 1.35)); p.line([(x + 3, y - 11), (x + 3, y - 5)], sh(coat, .66))
        p.line([(x - 3, y - 6), (x + 3, y - 6)], "#5c3c28")
        p.rect(x - 2, y - 15, x + 2, y - 12, "#f0c094"); p.line([(x + 2, y - 15), (x + 2, y - 12)], "#c89068"); p.dot(x + face, y - 14, "#34242c")
        p.rect(x - 4, y - 16, x + 4, y - 16, sh(hat, .82)); p.rect(x - 2, y - 18, x + 2, y - 17, hat); p.line([(x - 2, y - 17), (x + 2, y - 17)], "#a04838")
        for hx, hy in arms:
            p.line([(x + (2 if hx > x else -2), y - 10), (hx, hy)], sh(coat, 1.12), w=2); p.rect(hx, hy, hx + 1, hy + 1, "#f0c094")

    def sky(self, t):
        A, D = self.at, self.day
        rgb = self.grad(*D["sky"].split(), bottom=A.shore - 4)
        if D["stars"]:
            rgb = self.star_field(rgb.copy(), t, .9)
            q = np.sqrt((V.X - A.sunx) ** 2 + ((V.Y - A.shore) * 1.6) ** 2)
            rgb = rgb + arr("#ff9468") * (np.clip(1 - q / 170, 0, 1) ** 2 * .5)[..., None]
            mx, my = (322, 24) if A is Wide else (108, 34)  # a thin moon
            d = np.sqrt((V.X - mx) ** 2 + (V.Y - my) ** 2)
            rgb = rgb + arr("#a0b0f0") * (np.clip(1 - d / 40, 0, 1) ** 2 * .35)[..., None]
            rgb = np.where(((d < 8) & (np.sqrt((V.X - mx - 4) ** 2 + (V.Y - my + 2) ** 2) > 7.4))[..., None], arr("#fff8e4"), rgb)
        if D["sun"]:
            up, r, col, halo, k = D["sun"]
            self.sun = (A.sunx, A.shore - 8 - up * (A.shore - 24 if A is Wide else 100))
            rgb = disc(rgb, self.sun[0], self.sun[1], r, col, halo, k if A is Wide else k * .7, 9 if A is Wide else 7)
        dk, lt, cover, am = D["cloud"]
        return clouds(rgb, t, 311, dk, lt, cover, 20, y1=int(A.shore * .86), cells=8, cy=15 if A is Wide else 22, amount=am)

    def dyn(self, p, t):
        A, s, H = self.at, self.s, self.h
        x, y = A.mill, A.shore - 17  # the mill's sails, over the lake that mirrors them
        for q in range(4):
            a = math.tau * (q / 4 + t / 4 * 1)
            u, v = math.cos(a), math.sin(a)
            col = mixc("#fff4dc", self.day["haze"], .15)
            p.line([(x, y), (x + u * 10, y + v * 10)], mixc("#5c4438", self.day["haze"], .3), 0, .3)
            p.poly([(x + u * 3, y + v * 3), (x + u * 10, y + v * 10), (x + u * 10 - v * 3, y + v * 10 + u * 3), (x + u * 3 - v * 2, y + v * 3 + u * 2)], col, 0, .3)
        if self.over:
            self.trees(p, t)
            for im, was in zip((p.img, p.em, p.ca), self.over[1:]):
                im.paste(was, (0, 0), self.over[0])
        if s == 0:
            self.raven(p, *self.crow, t)
        if 1 <= s <= 4:
            self.work(p, t)
        if s >= 5:
            if A is Wide:
                self.sleeper(p, *self.cat, t)
            if s >= 6:
                for i in range(3):
                    self.hen(p, A.hens[0] - 32 + i * 17 + 3 * sin(t + i * .4), A.hens[1] + (i * 5) % 7, t, i)
                self.fence(p, H)  # they're behind it
        for q, (x, y) in enumerate(self.fires):
            flame(p, x, y + 1, t, q * .3, 1.25)
        if H.pole:
            x, y = H.pole
            for i in range(17):  # the banner, streaming
                q = 1.7 * math.sin(math.tau * (t * 2 - i / 11)) * i / 9
                hh = 7 - i * .18 - (2 if i > 13 and i % 2 else 0)
                p.line([(x + 1 + i, y + q), (x + 1 + i, y + q + hh)], "#ffd050" if 6 <= i <= 8 else sh("#d83c3c", 1.08 + .25 * math.sin(math.tau * (t * 2 - i / 11) + 1)))
        if not self.over:
            self.trees(p, t)
        self.far = (np.asarray(p.img) == self.vale).all(-1)[..., None]  # what the lake's mist can reach

    def trees(self, p, t):
        for i, (im, half, x, y, f) in enumerate(self.near):
            p.ell(x - im.width * .22, y - 3, x + im.width * .24, y + 3, "#2c5026")
            p.tree((swayed(im, 2.2, t, i * .35), half), x, y, 1, f)

    def work(self, p, t):
        s, g, H, wide = self.s, self.at.g, self.h, self.at is Wide
        x, y = self.log  # two at the long saw
        q = 4 * sin(t * 4)
        self.man(p, x - 13 + q * .3, y + 2, "#3c6cb0", t, arms=((x - 7 + q, y - 10),), face=1)
        self.man(p, x + 15 + q * .3, y + 2, "#b84c3c", t, arms=((x + 9 + q, y - 10),), face=-1, hat="#d89848")
        for i in range(-8, 9):
            p.line([(x + i + q, y - 12 + abs(i) // 5), (x + i + q, y - 9)], "#d8e4ec" if i % 2 else "#8898a8")
        p.rect(x - 9 + q, y - 14, x - 8 + q, y - 8, WOOD[1]); p.rect(x + 8 + q, y - 14, x + 9 + q, y - 8, WOOD[1])
        if s == 1:  # a mason setting stones, and one digging
            a = H.x0 + (H.x1 - H.x0) * .66
            dn = max(0, sin(t * 2))
            self.man(p, a, g + 2, "#5c9048", t, arms=((a - 8, g - 7 - 4 * dn),), face=-1)
            p.rect(a - 12, g - 9 - 4 * dn, a - 5, g - 5 - 4 * dn, STONE[3]); p.line([(a - 12, g - 9 - 4 * dn), (a - 5, g - 9 - 4 * dn)], STONE[4])
            a, b = H.x0 + 24, 3 * sin(t * 2)
            self.man(p, a, g + 13, "#c08838", t, arms=((a + 6, g + 5 + b), (a + 3, g + 7 + b)), face=1, hat="#c8a058")
            p.line([(a + 1, g - 1 + b), (a + 12, g + 11 + b)], WOOD[4]); p.poly([(a + 10, g + 11 + b), (a + 13, g + 8 + b), (a + 16, g + 13 + b)], "#b8c8d4")
            return
        x0, x1, y0, tiers = self.boards
        up = (t * 8) % 1 < .5
        if s in (2, 3):  # on the scaffold: one hammers, one hauls or trowels
            y = y0 - tiers[1]
            a = x0 + 8
            hx, hy = (a - 8, y - 17) if up else (a - 9, y - 8)
            self.man(p, a, y, "#3c6cb0", t, arms=((hx + 2, hy + 2),), face=-1)
            p.line([(hx + 2, hy + 3), (hx - 1, hy)], WOOD[4]); p.rect(hx - 4, hy - 2, hx, hy + 1, "#8898a8"); p.line([(hx - 4, hy - 2), (hx, hy - 2)], "#e8f0f8")
            self.hit = None if up else (hx - 4, hy + 2)
            y, a = y0 - tiers[0], x0 + 22
            q = 3 * sin(t * 3)
            self.man(p, a, y, "#5c9048", t, arms=((a - 6 + q, y - 9 + q * .5),), face=-1, hat="#d89848")
            p.rect(a - 10 + q, y - 9 + q * .5, a - 6 + q, y - 8 + q * .5, "#d0d8e0")
        else:  # on the roof: one nails tiles, one passes them up
            k = .45
            a = H.x0 + (H.x1 - H.x0) * .56
            y = H.rd + (H.ev - H.rd) * k + 3
            hx, hy = (a - 7, y - 15) if up else (a - 9, y - 4)
            self.man(p, a, y, "#3c6cb0", t, arms=((hx + 2, hy + 2),), face=-1)
            p.line([(hx + 2, hy + 3), (hx, hy)], WOOD[4]); p.rect(hx - 3, hy - 2, hx + 1, hy + 1, "#8898a8"); p.line([(hx - 3, hy - 2), (hx + 1, hy - 2)], "#e8f0f8")
            self.hit = None if up else (hx - 3, hy + 1)
            a, y = H.x0 + (H.x1 - H.x0) * .76, H.ev - 4
            q = 2 * sin(t * 2)
            self.man(p, a, y, "#c08838", t, arms=((a - 5, y - 13 + q), (a + 4, y - 13 + q)), face=-1, hat="#d89848")
            p.rect(a - 6, y - 17 + q, a + 6, y - 14 + q, "#d4713f"); p.line([(a - 6, y - 17 + q), (a + 6, y - 17 + q)], "#f0a068"); p.line([(a - 6, y - 14 + q), (a + 6, y - 14 + q)], "#8c3a2a")
        (bx, by), a = self.boom, .10 * sin(t)  # the load, swinging
        ln = (30 if s < 4 else 14) + 3 * sin(t + .25)
        ex, ey = bx + ln * math.sin(a), by + ln * math.cos(a)
        p.line([(bx, by), (ex, ey)], "#e8dcb0")
        for q in (-1, 1):
            p.line([(ex, ey), (ex + q * 9, ey + 6 + q * a * 14)], "#e8dcb0")
        if s == 3:
            p.rect(ex - 8, ey + 6, ex + 8, ey + 7, WOOD[3]); self.stones(p, ex - 7, ey + 5, 2)
        elif s == 4:
            p.rect(ex - 8, ey + 9, ex + 8, ey + 10, WOOD[3]); self.stones(p, ex - 7, ey + 8, 2, ("#b4502f", "#d4713f", "#984030"))
        else:
            beam(p, ex - 15, ey + 6 - a * 22, ex + 15, ey + 6 + a * 22, 4, NEW)
        (wx, wy), z = self.wheel, 13 if wide else 10  # the treadwheel, and who walks it
        p.ell(wx - z, wy - z, wx + z, wy + z, WOOD[1]); p.ell(wx - z + 2, wy - z + 2, wx + z - 2, wy + z - 2, mixc("#5c4a38", self.day["haze"], .25))
        for q in range(12):
            b = math.tau * (q + t * 3) / 12
            p.line([(wx + (z - 1) * math.cos(b), wy + (z - 1) * math.sin(b)), (wx + (z - 4) * math.cos(b), wy + (z - 4) * math.sin(b))], NEW[3])
        for q in range(4):
            b = math.tau * (q / 8 + t / 4)
            p.line([(wx - (z - 2) * math.cos(b), wy - (z - 2) * math.sin(b)), (wx + (z - 2) * math.cos(b), wy + (z - 2) * math.sin(b))], WOOD[3])
        if wide:
            self.man(p, wx, wy + z - 3, "#8c5cb0", t, arms=((wx - 5, wy - 1),), face=-1, legs=1 if (t * 8) % 1 < .5 else -1)

    def raven(self, p, x, y, t):
        dip = 2 if (t * 2) % 1 > .8 else 0
        p.ell(x - 4, y - 6, x + 5, y, "#1c1c2c"); p.line([(x - 2, y - 5), (x + 4, y - 2)], "#48506c"); p.line([(x + 4, y - 2), (x + 8, y + 1)], "#1c1c2c")
        p.ell(x - 7, y - 10 + dip, x - 2, y - 5 + dip, "#1c1c2c"); p.line([(x - 9, y - 7 + dip), (x - 7, y - 7 + dip)], "#5c5c6c"); p.dot(x - 5, y - 8 + dip, "#fff0b0")

    def sleeper(self, p, x, y, t):
        """A ginger cat asleep on the bench."""
        b = .5 + .5 * sin(t * 2)
        p.ell(x - 4, y - 3 - b, x + 4, y, "#c8742f"); p.ell(x - 3, y - 3 - b, x + 3, y - 2, "#eca456")
        for q in (0, 2):
            p.dot(x + q, y - 3 - b, "#a85c28")
        p.rect(x - 6, y - 3, x - 3, y, "#eca456"); p.dot(x - 6, y - 4, "#c8742f"); p.dot(x - 3, y - 4, "#c8742f"); p.dot(x - 5, y - 1, "#5c3020")
        tip = 1 if (t * 2) % 1 > .75 else 0
        p.line([(x + 4, y - 1), (x + 6, y + 1), (x + 6 - tip, y + 4)], "#c8742f")

    def hen(self, p, x, y, t, i):
        peck = (t * 2 + i * .37) % 1 < .4
        a, b = ("#f8f0e0", "#c0b0a0") if i % 2 == 0 else ("#c0683c", "#7c3c28")
        x, y = int(x), int(y)
        p.ell(x - 5, y + 1, x + 5, y + 3, "#345a2c")
        p.line([(x, y - 1), (x, y + 2)], "#e8a040"); p.line([(x + 2, y - 1), (x + 2, y + 2)], "#e8a040")
        p.ell(x - 4, y - 6, x + 4, y, a); p.poly([(x + 2, y - 4), (x + 7, y - 9), (x + 6, y - 2)], a); p.line([(x - 1, y - 2), (x + 4, y - 2)], b)
        hx, hy = (x - 6, y - 1) if peck else (x - 4, y - 9)
        p.line([(x - 3, y - 4), (hx + 1, hy + 1)], a, w=2); p.rect(hx - 1, hy - 1, hx + 1, hy + 1, a); p.dot(hx, hy - 2, "#e03c34"); p.dot(hx - 2, hy, "#f0a838"); p.dot(hx - 1, hy, "#2c1c20")

    # ---------------------------------------------------------------- light and air
    def lights(self, t):
        A, D, H, (w, h) = self.at, self.day, self.h, self.at.size
        out = [(A.sunx, A.shore - 10, w * .95, h * .95, D["key"], D["k"], .03)]
        out.append((A.sunx - 20, A.g + 10, w * .6, 60, D["key"], D["k"] * .5, 0))
        for i, (x, y) in enumerate(self.fires):
            out.append((x, y - 4, 44, 26, (1.0, .62, .30), .75 * lantern_glow(t, i), .12))
        if D["lamps"] > .2:
            for i, (x, y, z) in enumerate(H.wins):
                out.append((x, y + 4, 14 + z, 13 + z * .5, (1.0, .74, .38), D["lamps"] * .55 * lantern_glow(t, i * .37), .05))
            for i, (x, y) in enumerate(H.lanterns):
                out.append((x, y + 3, 26, 20, (1.0, .76, .42), D["lamps"] * .85 * lantern_glow(t, i * .23), .14))
        return out

    def smoke(self, rgb, x0, y0, t, col, k0=.7, up=46, drift=30, n=9, r0=2.2):
        for i in range(n):
            q = (t + i / n) % 1
            x, y, r = x0 + q * drift + 4 * sin(q * 1.5 + t), y0 - q * up, r0 + q * 9
            k = np.clip(1.3 - np.sqrt((V.X - x) ** 2 + (V.Y - y) ** 2) / r, 0, 1) * k0 * (1 - q)
            rgb = rgb * (1 - k[..., None]) + arr(col) * k[..., None]
        return rgb

    def air(self, rgb, L, t):
        A, D, H = self.at, self.day, self.h
        rgb = np.where(self.far, mist(rgb, L, t, 321, mixc("#ffffff", D["haze"], .4), A.shore + 6, 9, D["mist"], 26), rgb)
        if self.s == 0:
            rgb = mist(rgb, L, t, 323, "#d4dcd8", A.g + 6, 13, .42, 34)
        for x, y in self.fires:
            rgb = self.smoke(rgb, x, y - 9, t, "#d8d4cc", .42, 48, 18, 7, 1.4)
        if H.chimney and self.s >= 5:
            rgb = self.smoke(rgb, H.chimney[0], H.chimney[1], t, mixc("#fdf4e4", D["haze"], .3), .75, 40, 34)
        if D["rays"]:
            rgb = rays(rgb, self.sun[0], self.sun[1], D["sun"][3], D["rays"] * (1 if A is Wide else .62), t, 1.2, 24, 240 if A is Wide else 190)
        return rgb

    def post(self, d, t):
        A, s, (w, h) = self.at, self.s, self.at.size
        if s < 7:
            birds(d, t, (3, 5, 5, 5, 5, 5, 6)[s], w * .35, h * .07, (52, 58, 80), 1, w * .35)
        for x, y in self.fires:
            sparks(d, x, y - 6, t, 8, 9, 26, ("#ffe08c", "#ff9c40", "#c84c28"), .2)
        if 1 <= s <= 4:
            x, y = self.log  # sawdust
            for i in range(9):
                q = (t * 4 + i / 9) % 1
                d.point((x + (i * 5) % 9 - 4 + q * 3 * (1 if i % 2 else -1), y - 9 + q * 10), fill=(250, 220, 160))
            for a, b in ((-6, 1), (-2, 2), (3, 1), (6, 2), (0, 1)):
                d.point((x + a, y + b), fill=(240, 208, 148))
        if 2 <= s <= 4 and self.hit:
            x, y = self.hit
            for a, b in ((-1, -2), (-3, 0), (-2, 2), (1, -3)):
                d.point((x + a, y + b), fill=(255, 244, 200))
        if s >= 5:
            for i in range(4 if s < 7 else 0):  # butterflies over the beds
                x0 = self.h.x0 + 10 + i * 34
                x, y = x0 + 12 * sin(t + i * .3), A.g - 2 + 6 * sin(t * 2 + i * .4)
                col = ("#ffb040", "#88c8ff", "#ffffff", "#f490d0")[i]
                z = 2 if sin(t * 10 + i) > 0 else 1
                for q in (-1, 1):
                    d.line((x + q, y - 1, x + q * z, y - 1), fill=col); d.point((x + q, y), fill=col)
            if s >= 6:
                fireflies(d, t, (0, 26, 44)[s - 5], (10, A.floor, w - 10, h - 6), "#fff4a0", 4, (200, 190, 110))
        if s == 0:
            falling(d, t, 9, ("#a88848", "#8c6c3c", "#c0a058"), 3, h - 8, 24)
        elif s in (3, 4, 5):
            fireflies(d, t, 14, (10, A.floor, w - 10, h - 8), "#fffce0", 6, (220, 220, 160))


def view(at):
    V.use(1, at.size[0], at.size[1], 0, 0)


def frames(stage, tall=False):
    at = Tall if tall else Wide
    view(at)
    try:
        s = Site(at, stage)
        return [feather(s.frame(i / N)) for i in range(N)]
    finally:
        V.use()
