"""Smithing's lava works (backdrop_lava.py) in "living light" (mockups/smithing-fancy): the cavern under the forge (two lava
falls, the river, the paddle wheel that drives a chain of buckets up a timber shaft to the furnace above, basalt columns,
glowing cracks) at the detail of the trees' places (living_trees_kit.py). Rock is a field of facets with a slope each, so
every slab catches the lava's light on the side that faces it.

Wide is 864x150 like the still (twice the others, so SkillPanel.AlignLavaShaft slides the shaft, x 432, under your furnace;
backdrops.py cuts it in two loops so each texture stays within backdrop_fx.MAX_TEX); tall (144x256) is the works upright.
Shown at 45% (SkillPanel.LivingBright), its cards' blurs at 20%.

What moves, in one 4 s loop: the river runs left with dark crust on it, so the wheel, its chain and the lift all turn the
right way for full buckets to go up; the falls break on ledges, spatter and steam; the lava's light ripples up the walls;
veins throb; lanterns sway; embers rise, the far lake shimmers and smoke rolls under the roof.

Only + - * / sqrt floor on numpy arrays, so the art check matches on any CPU."""

import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import living_combat as lc
from .living_combat import V, arr, c, fbm, flow, noise, sin, smooth
from .living_combat_scenes import mist
from .living_trees_kit import feather, mixc, ramp

N, FPS, TAU, LEVELS = 48, 12, math.tau, 15
HOT, LAMP = np.array((1.0, .50, .20)), np.array((1.0, .76, .42))
LAVA = ramp("4a140e 8c2412 cc3e18 f06a20 ff9c34 ffcc5c fff0ac")
WOOD = ramp("24150e 422818 68412a 8f5f3c b98654")
IRON = ramp("1c1c24 34343e 53535f 7c7c88 b0aeb4")
STONE = ramp("1c181e 322c34 4a424a 645a60 8a7e80")


class Wide:
    size, rt, rb, lift = (864, 150), 104, 121, 432
    # falls: x, the mouth's y, the ledges it breaks on
    falls = ((293, 21, (61,)), (628, 18, (50, 78)))
    wheel = (357, 86, 23)
    opens = ((100, 50, 28), (358, 33, 40), (532, 47, 26), (742, 46, 30))   # the deeper cavern shows through: x, half width, top
    far = ((78, 40), (122, 58), (512, 44), (557, 62), (722, 50), (768, 40))   # falls a long way off
    columns = ((150, 7, 46, 11), (505, 5, 58, 9), (768, 7, 40, 11), (6, 5, 60, 9))     # basalt: x, how many, top, each one's width
    veins, embers, quay = 12, 70, (386, 500)
    shards = ((240, 147, 13), (362, 148, 10), (566, 147, 14), (684, 149, 12), (126, 149, 13), (798, 149, 13))
    boulders = ((186, 149, 26, 19), (208, 150, 38, 29), (330, 150, 30, 17), (404, 151, 40, 15), (468, 150, 22, 17), (604, 150, 40, 27), (628, 151, 24, 17), (748, 150, 40, 25), (54, 150, 44, 28), (838, 150, 38, 27))
    salamander = (521, 137)
    lamps = ((402, 66), (462, 66))


class Tall:
    size, rt, rb, lift = (144, 256), 200, 220, 72
    falls = ((119, 30, (86, 142)),)
    wheel = (26, 183, 19)
    opens = ((22, 31, 104),)
    far = ((12, 128), (40, 146))
    columns = ((-3, 4, 44, 9),)
    veins, embers, quay = 5, 34, (48, 98)
    shards = ((134, 250, 12), (6, 251, 10))
    boulders = ((24, 250, 40, 26), (52, 252, 24, 14), (122, 253, 34, 19))
    salamander = (88, 238)
    lamps = ((50, 150), (94, 150))


# ---------------------------------------------------------------------------------------------- rock

def cells(seed, X, Y, cw, ch):
    """Voronoi over jittered cells cw x ch px: (id, offset from the seed x and y in cells, distance to the edge in px)."""
    gx, gy = X / cw, Y / ch
    ix, iy = np.floor(gx).astype(int), np.floor(gy).astype(int)
    R = np.random.RandomState(seed).rand(128, 128, 2)
    best = np.full(X.shape, 9e9); second = best.copy()
    bid, bx, by = np.zeros(X.shape, int), np.zeros(X.shape), np.zeros(X.shape)
    for j in (-2, -1, 0, 1, 2):
        for i in (-2, -1, 0, 1, 2):
            a, b = (iy + j) % 128, (ix + i) % 128
            dx, dy = gx - (ix + i + .1 + .8 * R[a, b, 0]), gy - (iy + j + .1 + .8 * R[a, b, 1])
            d = np.sqrt(dx * dx + dy * dy) + .22 * (np.abs(dx) + np.abs(dy))
            near = d < best
            second = np.where(near, best, np.minimum(second, d))
            best = np.where(near, d, best)
            bid, bx, by = np.where(near, a * 128 + b, bid), np.where(near, dx, bx), np.where(near, dy, by)
    return bid, bx, by, (second - best) * min(cw, ch) * .62


def crag(seed, X, Y, cw=30, ch=20):
    """Broken rock: (slope x, slope y, shade 0..1). Slabs with a tilt each, split into smaller facets, cracked between."""
    wx = X + (fbm(seed + 5, X, Y, 22, 26, 2) - .5) * 16
    wy = Y + (fbm(seed + 6, X, Y, 22, 26, 2) - .5) * 12
    R = np.random.RandomState(seed + 1).rand(128 * 128, 4) * 2 - 1
    a, ax, ay, ae = cells(seed, wx, wy, cw, ch)
    b, bx, by, be = cells(seed + 2, wx + ay * 3, wy, cw * .40, ch * .44)
    nx = R[a, 0] * .50 + ax * .75 + R[b, 1] * .72 + bx * .35
    ny = R[a, 2] * .40 + ay * .85 + R[b, 3] * .66 + by * .40
    g = fbm(seed + 9, X, Y, 150, 4, 2) - .5
    nx, ny = nx + g * .5, ny + (fbm(seed + 10, X, Y, 150, 4, 2) - .5) * .5
    v = .50 + R[a, 3] * .13 + R[b, 0] * .09 + g * .30
    v = np.where(be < .75, v * .66, v)
    v = np.where(ae < 1.9, v * .72, v)
    v = np.where(ae < .95, v * .42, v)
    return nx, ny, np.clip(v, 0, 1)


class Pen:
    """Colour, glow (its own light), catch (how far the lava's light reaches it), and whether a pixel has a slope (rock)."""

    def __init__(self, imgs=None):
        size = (V.w, V.h)
        self.im = imgs or [Image.new("RGB", size)] + [Image.new("L", size) for _ in range(3)]
        self.ds = [ImageDraw.Draw(i) for i in self.im]

    def copy(self):
        return Pen([i.copy() for i in self.im])

    def _do(self, fn, a, col, em, lit, **kw):
        for d, v in zip(self.ds, (c(col), int(em * 255), int(lit * 255), 255)):
            getattr(d, fn)(a, fill=v, **kw)

    def poly(self, pts, col, em=0, lit=1):
        self._do("polygon", [(float(x), float(y)) for x, y in pts], col, em, lit)

    def rect(self, x0, y0, x1, y1, col, em=0, lit=1):
        if x1 >= x0 and y1 >= y0:
            self._do("rectangle", (x0, y0, x1, y1), col, em, lit)

    def ell(self, x0, y0, x1, y1, col, em=0, lit=1):
        if x1 >= x0 and y1 >= y0:
            self._do("ellipse", (x0, y0, x1, y1), col, em, lit)

    def line(self, pts, col, em=0, lit=1, w=1):
        self._do("line", [(float(x), float(y)) for x, y in pts], col, em, lit, width=w)

    def dot(self, x, y, col, em=0, lit=1):
        self._do("point", (int(x), int(y)), col, em, lit)

    def paste(self, mask, rgb, em=0.0, lit=1.0, slope=False):
        out = []
        for i, v in zip(self.im, (np.clip(rgb, 0, 255).astype(np.uint8), em, lit, 0.0 if slope else 1.0)):
            a = np.asarray(i).copy()
            if a.ndim == 3:
                a[mask] = np.broadcast_to(v, a.shape)[mask]
            else:
                a[mask] = (np.broadcast_to(np.asarray(v, np.float64), a.shape)[mask] * 255).astype(np.uint8)
            out.append(Image.fromarray(a))
        self.im = out
        self.ds = [ImageDraw.Draw(i) for i in out]


def shade(cols, v):
    """A ramp indexed by v 0..1, in steps (pixel-art bands)."""
    a = np.array(cols, np.float64)
    return a[np.clip(np.floor(v * len(cols)), 0, len(cols) - 1).astype(int)]


class Works:
    def __init__(self, at):
        self.at, self.rng = at, random.Random("smithing-fancy-" + at.__name__)
        self.w, self.h = at.size
        self.nx, self.ny = np.zeros((self.h, self.w)), np.zeros((self.h, self.w))
        self.p = Pen()
        self.distance(self.p)
        self.wall(self.p)
        for a in at.columns:
            self.basalt(self.p, *a)
        self.mouths(self.p)
        self.cracks(self.p)
        self.bank(self.p)
        self.shaft(self.p)
        self.props(self.p)
        self.open = np.asarray(self.p.im[2]) < 40  # only the deep cavern shows here
        self.front = Pen()
        self.foreground(self.front)
        self.maps()

    # ------------------------------------------------------------------ what stands still
    HAZE = ("#170f1a", "#34182a", "#7c2e2a", "#d8662c", "#ffa848")

    def sky(self, t):
        """The deep cavern: dark smoke under its roof, down to the glow of a lava lake a long way off."""
        A = self.at
        ys = np.array((0, .30, .62, .90, 1.0)) * A.rt
        col = np.array([c(k) for k in self.HAZE], np.float64)
        rgb = np.stack([np.interp(V.Y, ys, col[:, k]) for k in range(3)], -1)
        n = flow(31, t, 40, -10, 14, 16, 4)
        k = (smooth(.46, .74, n) * np.clip(1.15 - V.Y / A.rt, 0, 1) * .8)[..., None]
        up = np.clip((n - np.roll(n, -3, 0)) * 6 + .4, 0, 1)[..., None]
        return rgb * (1 - k) + (arr("#1c1220") * (1 - up) + arr("#8a3c30") * up) * k

    def distance(self, p):
        """Rows of far pillars, floor and roof, each less sunk in the haze than the one behind."""
        A, x = self.at, np.arange(self.w)
        col = np.array([c(k) for k in self.HAZE], np.float64)
        ys = np.array((0, .30, .62, .90, 1.0)) * A.rt
        haze = np.stack([np.interp(V.Y, ys, col[:, k]) for k in range(3)], -1)
        for i, (k, cw, hi, lo) in enumerate(((.58, 15, .34, .22), (.24, 23, .40, .30))):
            R = np.random.RandomState(40 + i).rand(200, 5)
            floor, roof = np.full(self.w, A.rt - 4.0), np.zeros(self.w)
            for j in range(int(self.w / cw) + 3):  # spires: some from the floor, some from the roof, some meeting
                a, b, e, f, g = R[j]
                cx, hw = (j - 1 + a) * cw, cw * (.30 + .45 * b)
                q = np.clip(np.abs(x - cx) / hw, 0, 1)
                prof = 1 - np.sqrt(q)
                if g < .30:
                    floor = np.minimum(floor, np.where(q < .42, 0, A.rt - A.rt * .5 * prof))
                else:
                    floor = np.minimum(floor, A.rt - 4 - A.rt * lo * (.5 + e) * prof)
                    roof = np.maximum(roof, A.rt * hi * (.4 + f) * prof)
            j = (noise(50 + i, x, 0, 200, 1) - .5) * 4
            m = (V.Y >= (floor + j)[None]) | (V.Y <= (roof + j)[None])
            n = fbm(60 + i, V.X, V.Y, 90, 30, 3)
            d = np.where(m, 1.0, 0.0)
            edge = (d - np.roll(d, 2, 1) > 0) | (d - np.roll(d, -2, 1) > 0)
            rock = arr("#2a1a26") + (arr("#6a4448") - arr("#2a1a26")) * np.floor(n * 5)[..., None] / 5
            rock = np.where(edge[..., None], rock + arr("#5a2c1c"), rock)
            p.paste(m, rock * (1 - k) + haze * k, .55 * k + .30, .10)

    def wall(self, p):
        """The near rock, arched over the ways through to the deep cavern."""
        A = self.at
        nx, ny, v = crag(71, V.X, V.Y, 27, 19)
        solid, rim = np.ones(V.X.shape, bool), np.zeros(V.X.shape, bool)
        rough = (fbm(75, V.X, V.Y, 60, 11, 3) - .5) * .9
        for cx, hw, top in A.opens:
            q = np.sqrt((V.X - cx) ** 2) / hw
            r = np.clip((A.rt + 6 - V.Y) / (A.rt + 6 - top), 0, 9)
            f = q * q * q + r * r * r * r + rough
            solid &= f > 1
            rim |= (f > 1) & (f < 1.16)
            side = np.clip(1.9 - f, 0, 1) * (f > 1)  # the arch's edge turns towards the light behind it
            nx, ny = nx + (cx - V.X) / hw * side * .9, ny + side * .5
        deep = fbm(76, V.X, V.Y, 16, 34, 2)          # big bulges and hollows over the slabs
        ny = ny + (np.roll(deep, -4, 0) - np.roll(deep, 4, 0)) * -5
        nx = nx + (np.roll(deep, -4, 1) - np.roll(deep, 4, 1)) * -5
        v = np.clip(v + (deep - .5) * .5, 0, 1)
        self.nx, self.ny = nx, ny
        cols = ramp("1a161e 2e2832 463e48 625860 80747a a09490")
        rgb = shade(cols, v)
        ore = (noise(78, V.X, V.Y, 190, 3) > .93) & (noise(79, V.X, V.Y, 20, 24) > .62)
        rgb = np.where(ore[..., None], arr("#c89a5c"), rgb)
        rgb = np.where(rim[..., None], rgb * .75 + arr("#58281a"), rgb)
        p.paste(solid, rgb, 0, 1, True)
        self.solid = solid
        r = random.Random(12)
        x = 0
        while x < self.w:  # the roof's teeth, near ones long, lit from below
            ln, w = r.choice((8, 11, 14, 18, 26, 34)), r.randint(4, 7)
            if abs(x - A.lift) > 34 and all(abs(x - f[0]) > 18 for f in A.falls):
                w = max(w, ln * .34)
                y0 = 0 if A is Wide else 6
                self.spike(p, x, y0, w, ln + 12, 1)
            x += r.randint(7, 17)

    def spike(self, p, x, y, w, ln, down, lit=1.0, cols=("#2a242c", "#4a4048", "#6e5e60")):
        """A stalactite (down 1) or stalagmite (down -1): two faces and a wet edge."""
        for i in range(int(ln)):
            k = i / ln
            hw = w / 2 * (1 - k) ** .8 + .6 * math.sin(i * .9 + x) * (1 - k)
            yy = y + i * down
            p.line([(x - hw, yy), (x + hw, yy)], cols[1], 0, lit)
            p.line([(x + hw * .2, yy), (x + hw, yy)], cols[0], 0, lit)
            p.dot(x - hw, yy, cols[2], 0, lit)
            if i % 6 == 3 and hw > 1.5:
                p.line([(x - hw, yy), (x + hw * .4, yy + down)], cols[0], 0, lit)

    def basalt(self, p, x0, n, top, cw):
        """A stand of six-sided columns: a lit face, a front face and a dark one each, cracked across, broken-topped."""
        r, A = random.Random(int(x0) + 3), self.at
        order = sorted(range(n), key=lambda i: (i * 5) % n)
        tops = [top + abs(i - n * .45) * 5 + r.randint(-9, 12) for i in range(n)]
        for z, i in enumerate(order):
            x, y = x0 + i * (cw - 1) + (z % 2), tops[i] + (z % 2) * 5
            f1, f2 = int(cw * .28), int(cw * .72)
            base = A.rt - 6
            hue = r.random() * .5
            a, b, d = (mixc(k, "#5a4a50", hue * .4) for k in ("#6c6874", "#4c4854", "#2a2832"))
            p.rect(x, y, x + f1, base, a); p.rect(x + f1 + 1, y + 1, x + f2, base, b); p.rect(x + f2 + 1, y, x + cw - 1, base, d)
            p.poly([(x, y), (x + f1, y - 2), (x + f2, y - 2), (x + cw - 1, y), (x + f2, y + 2), (x + f1, y + 2)], "#8a8490")
            p.line([(x + f1, y - 2), (x + f2, y - 2)], "#a8a0a8")
            yy = y + r.randint(6, 14)
            while yy < base - 3:  # joints, a chip out of the edge here and there
                p.line([(x, yy), (x + f1, yy + 1), (x + f2, yy + 1), (x + cw - 1, yy)], "#1e1c26")
                p.line([(x + 1, yy + 1), (x + f1, yy + 2), (x + f2, yy + 2)], "#7c7682")
                if r.random() < .35:
                    p.rect(x + f1 - 1, yy + 2, x + f1 + 1, yy + 4, d)
                yy += r.randint(9, 19)
            p.line([(x + f1, y + 2), (x + f1, base)], "#7e7884"); p.line([(x + cw - 1, y), (x + cw - 1, base)], "#17151d")

    def mouths(self, p):
        """Where the falls pour out: a split in the rock glowing from within, a lip worn smooth, and the ledges under it."""
        A = self.at
        for x, y, ledges in A.falls:
            p.poly([(x - 15, y + 7), (x - 11, y - 5), (x - 3, y - 11), (x + 5, y - 10), (x + 13, y - 3), (x + 16, y + 8)], "#0e0809")
            p.poly([(x - 11, y + 7), (x - 8, y - 2), (x - 2, y - 7), (x + 4, y - 6), (x + 9, y - 1), (x + 12, y + 8)], "#8c2412", .8)
            p.poly([(x - 9, y + 7), (x - 5, y + 1), (x, y - 2), (x + 6, y + 1), (x + 9, y + 8)], "#f06a20", .95)
            for q in (-1, 1):  # the lip: broken stone, hot on the inside
                p.poly([(x + q * 17, y + 2), (x + q * 13, y), (x + q * 9, y + 5), (x + q * 9, y + 12), (x + q * 14, y + 17), (x + q * 19, y + 9)], "#3a3038")
                p.poly([(x + q * 13, y), (x + q * 9, y + 5), (x + q * 9, y + 12), (x + q * 12, y + 9)], "#6a5454")
                p.line([(x + q * 13, y), (x + q * 9, y + 5), (x + q * 9, y + 12)], "#f08a44", .6); p.line([(x + q * 17, y + 2), (x + q * 13, y)], "#8a7a7c")
                p.line([(x + q * 14, y + 6), (x + q * 15, y + 12)], "#1a141a")
            for yy in range(ledges[0], A.rt - 2):  # crusted black where the thin strands run
                a = 17 + 2.2 * math.sin(yy * .31 + x) + 1.3 * math.sin(yy * .83)
                p.line([(x - a, yy), (x + a + 1, yy)], "#2a1e22", 0, .45); p.dot(x - a, yy, "#6a4a44", 0, .8); p.dot(x + a + 1, yy, "#6a4a44", 0, .8)
                if yy % 5 == 0:
                    p.line([(x - a + 2, yy), (x - 8, yy + 1)], "#140d10", 0, .4); p.line([(x + 8, yy + 2), (x + a - 3, yy + 1)], "#140d10", 0, .4)
            for i, ly in enumerate(ledges):  # a shelf of rock, cracked, dripping at its ends
                g = 1 if i % 2 == 0 else -1
                p.poly([(x - 27, ly + 3), (x - 19, ly - 1), (x + 20, ly - 1), (x + 28, ly + 4), (x + 21, ly + 11), (x + 11, ly + 12), (x + 4 * g, ly + 19), (x - 10, ly + 13), (x - 20, ly + 11)], "#382e36")
                p.poly([(x - 27, ly + 3), (x - 19, ly - 1), (x + 20, ly - 1), (x + 28, ly + 4), (x + 18, ly + 6), (x - 17, ly + 5)], "#6e6064")
                p.line([(x - 27, ly + 3), (x - 19, ly - 1), (x + 20, ly - 1), (x + 28, ly + 4)], "#a8948c")
                for q in (-20, -9, 10, 19):
                    p.line([(x + q, ly + 5), (x + q + g, ly + 11)], "#1a141a"); p.line([(x + q + 1, ly + 6), (x + q + 1 + g, ly + 10)], "#5a4c52")
                p.line([(x - 20, ly + 11), (x - 10, ly + 13), (x + 4 * g, ly + 19), (x + 11, ly + 12), (x + 21, ly + 11)], "#8a5a48")

    def cracks(self, p):
        """Glowing cracks in the rock, forked, each in a burnt edge; they throb (dyn)."""
        A, r, self.veins = self.at, random.Random(5), []
        tries = 0
        while len(self.veins) < A.veins and tries < 9000:
            tries += 1
            x, y = r.randint(16, self.w - 16), r.randint(30, A.rt - 30)
            if not self.solid[y, x] or abs(x - A.lift) < 34 or any(abs(x - f[0]) < 26 for f in A.falls) or any(a - 6 < x < a + n * w + 6 for a, n, _, w in A.columns) \
                    or any(abs(x - v[0][0][0][0]) < 26 and abs(y - v[0][0][0][1]) < 34 for v in self.veins):
                continue
            lines, s = [], r.choice((-1, 1))
            for b in range(3):
                px, py = (x, y) if b == 0 else r.choice(lines[0][2:-1])
                pts, d = [(px, py)], s if b != 1 else -s
                for _ in range(r.randint(9, 14) if b == 0 else r.randint(3, 6)):
                    px, py = px + (d if r.random() < .72 else -d) * r.choice((0, 1, 1, 2)), py + r.choice((1, 2, 2, 3))
                    pts.append((px, py))
                lines.append(pts)
            if any(not (6 < a < self.w - 6 and b < A.rt - 16 and self.solid[b, a - 5] and self.solid[b, a + 5]) or abs(a - A.lift) < 44 or (A.quay[0] - 6 < a < A.quay[1] + 6 and b > A.rt - 44) or abs(a - A.falls[0][0]) < 30 for pts in lines for a, b in pts):
                continue
            self.veins.append((lines, r.random()))
            for pts in lines:
                p.line([(a - 1, b) for a, b in pts], "#140c10"); p.line([(a + 1, b) for a, b in pts], "#241418")

    def edge(self, x):
        """The river's far and near edges at x."""
        A = self.at
        a = A.rt + 1.6 * math.sin(x * .11) + 1.1 * math.sin(x * .29 + 1)
        for f in A.falls:  # it bellies in under each fall, and at the foot of the shaft
            a -= 5 * max(0, 1 - ((x - f[0]) / 26) ** 2)
        if A.quay[0] - 2 <= x <= A.quay[1] + 2:
            a = A.rt + 1
        if abs(x - A.lift) < 17:
            a = A.rt - 5
        return a, A.rb + 1.8 * math.sin(x * .083 + 2) + 1.3 * math.sin(x * .21)

    def bank(self, p):
        """The far bank: a shelf of rock and scree along the river, dressed stone where the works stand."""
        A, r = self.at, random.Random(8)
        for x in range(self.w):
            y = self.edge(x)[0]
            top = A.rt - 9 + 1.5 * math.sin(x * .17) + 1.2 * math.sin(x * .41)
            p.line([(x, top), (x, y + 2)], STONE[1])
            p.dot(x, top, STONE[3]); p.dot(x, top + 1, STONE[2])
        for _ in range(self.w // 4):  # boulders along it
            x, w = r.randint(0, self.w), r.randint(6, 13)
            if not (A.quay[0] - 8 < x < A.quay[1] + 8) and abs(x - A.wheel[0]) > A.wheel[2] + 6 and all(abs(x - f[0]) > 16 for f in A.falls):
                self.rock(p, x, A.rt - r.randint(-1, 5), w, w * r.uniform(.5, .8), r)
        x0, x1 = A.quay  # the quay: two courses of cut stone and a kerb
        p.rect(x0, A.rt - 12, x1, A.rt + 1, STONE[1])
        for row in range(2):
            y = A.rt - 9 + row * 5
            x = x0 - (4 if row else 0)
            while x < x1:
                w = r.randint(9, 14)
                a, b = max(x0, x), min(x1, x + w - 1)
                p.rect(a, y, b, y + 4, STONE[0]); p.rect(a, y, b - 1, y + 3, r.choice((STONE[2], STONE[2], mixc(STONE[2], STONE[1], .5))))
                p.line([(a, y), (b - 1, y)], STONE[3]); p.dot(a + 2 + r.randint(0, 4), y + 2, STONE[1])
                x += w
        p.rect(x0 - 2, A.rt - 12, x1 + 2, A.rt - 10, STONE[3]); p.line([(x0 - 2, A.rt - 12), (x1 + 2, A.rt - 12)], STONE[4]); p.line([(x0 - 2, A.rt - 9), (x1 + 2, A.rt - 9)], STONE[0])
        for x in range(x0 + 6, x1, 13):
            p.line([(x, A.rt - 12), (x, A.rt - 10)], STONE[1])

    def rock(self, p, x, y, w, h, r, cols=STONE, lit=1.0):
        """A boulder: under-lit at the foot (the lava's below it), a cool cap, a cleft."""
        a = [r.uniform(-.06, .06) for _ in range(6)]
        pts = [(x - w * .5, y), (x - w * (.46 + a[0]), y - h * .55), (x - w * (.20 + a[1]), y - h * (.95 + a[2])), (x + w * (.16 + a[3]), y - h),
               (x + w * (.42 + a[4]), y - h * (.60 + a[5])), (x + w * .5, y)]
        p.poly(pts, cols[1], 0, lit)
        p.poly([pts[0], pts[1], (x - w * .12, y - h * .52), (x - w * .06, y)], cols[2], 0, lit)
        p.poly([pts[1], pts[2], pts[3], (x + w * .06, y - h * .62), (x - w * .12, y - h * .52)], cols[3], 0, lit)
        p.line([pts[2], pts[3]], cols[4], 0, lit); p.line([(x + w * .06, y - h * .62), (x + w * .10, y - h * .2)], cols[0], 0, lit)
        p.line([(x - w * .4, y), (x + w * .4, y)], cols[3], 0, lit)

    def timber(self, p, x0, y0, x1, y1, w, seed=0, lit=1.0):
        """A squared beam, grain along it, lit from the left or from below."""
        r = random.Random(seed)
        if abs(x1 - x0) < abs(y1 - y0) and x0 == x1:
            for i in range(w):
                p.line([(x0 + i, y0), (x0 + i, y1)], WOOD[(4, 3, 3, 2, 2, 1, 0)[int(i * 6 / max(1, w - 1))]], 0, lit)
            for _ in range(int(abs(y1 - y0) / 7)):
                x, y = x0 + 1 + r.randint(0, max(0, w - 3)), r.randint(int(y0), int(y1))
                p.line([(x, y), (x, min(y1, y + r.randint(3, 9)))], WOOD[r.choice((1, 2, 4))], 0, lit)
            for _ in range(int(abs(y1 - y0) / 40)):
                x, y = x0 + w // 2, r.randint(int(y0), int(y1)); p.rect(x - 1, y, x, y + 1, WOOD[0], 0, lit)
        elif y0 == y1:
            for i in range(w):
                p.line([(x0, y0 + i), (x1, y0 + i)], WOOD[(3, 3, 2, 2, 4)[int(i * 4 / max(1, w - 1))]], 0, lit)
            for _ in range(int(abs(x1 - x0) / 6)):
                x, y = r.randint(int(x0), int(x1)), y0 + r.randint(0, max(0, w - 2))
                p.line([(x, y), (min(x1, x + r.randint(3, 8)), y)], WOOD[1], 0, lit)
        else:
            p.line([(x0, y0), (x1, y1)], WOOD[1], 0, lit, w + 1); p.line([(x0, y0), (x1, y1)], WOOD[2], 0, lit, max(1, w - 1))
            p.line([(x0, y0 + w / 2), (x1, y1 + w / 2)], WOOD[3], 0, lit)

    def shaft(self, p):
        """The lift's shaft up through the rock: a dark brick-lined slot, framed in timber, strapped and bolted."""
        A, r = self.at, random.Random(21)
        x, y1 = A.lift, A.rt - 4
        p.rect(x - 21, 0, x + 21, y1, "#0d090c")
        for y in range(0, y1, 5):  # its brick back wall
            for q in range(-22 + (y // 5 % 2) * 5, 22, 10):
                a, b = max(x - 18, x + q), min(x + 18, x + q + 8)
                if b > a:
                    p.rect(a, y, b, y + 3, r.choice(("#2c2024", "#33262a", "#271c22")), 0, .75); p.line([(a, y + 3), (b, y + 3)], "#483236", 0, .75)
        step = 34
        for i, y in enumerate(range(-10, y1 - 8, step)):  # braces behind the chain
            self.timber(p, x - 17, y + 6, x + 17, y + step, 2, i, .7); self.timber(p, x + 17, y + 6, x - 17, y + step, 2, i + 9, .7)
        for s in (-1, 1):
            p.rect(x + s * 17 - 1, 0, x + s * 17 + 1, y1, IRON[1]); p.line([(x + s * 17, 0), (x + s * 17, y1)], IRON[3])  # guide rails
        for i, y in enumerate(range(-10, y1 - 8, step)):
            self.timber(p, x - 24, y, x + 24, y, 5, i + 30)
            p.line([(x - 18, y + 5), (x + 18, y + 5)], "#120b0c")
        for s, q in ((-1, x - 26), (1, x + 20)):
            self.timber(p, q, 0, q, y1 + 1, 7, 50 + s)
            for y in range(-10, y1 - 8, step):  # straps, bolted
                p.rect(q - 1, y - 1, q + 7, y + 5, IRON[2]); p.line([(q - 1, y - 1), (q + 7, y - 1)], IRON[3]); p.line([(q - 1, y + 5), (q + 7, y + 5)], IRON[0])
                for a, b in ((1, 1), (5, 1), (1, 3), (5, 3)):
                    p.dot(q + a, y + b, IRON[4])
            p.rect(q - 2, y1 - 5, q + 8, y1 + 1, STONE[2]); p.line([(q - 2, y1 - 5), (q + 8, y1 - 5)], STONE[4]); p.line([(q - 2, y1 + 1), (q + 8, y1 + 1)], STONE[0])
        for (lx, ly), s in zip(A.lamps, (-1, 1)):  # brackets for the lamps
            q = x + s * 24
            p.line([(q, ly - 8), (lx, ly - 8)], IRON[3]); p.line([(q, ly - 2), (lx + s * -2, ly - 8)], IRON[2])

    def props(self, p):
        """On the quay: ingots, a barrel, a crucible and its tongs; the wheel's stand."""
        A = self.at
        y = A.rt - 13
        if A is Wide:
            bx = 464
            for i, col in enumerate(("#c87848", "#b0aeb4", "#e8bc50", "#6c8cc8", "#c87848", "#e8bc50")):  # bars, stacked
                row = 0 if i < 3 else 1 if i < 5 else 2
                k = i - (0, 3, 5)[row]
                xx, yy = bx + k * 7 + row * 3.5, y - row * 4
                p.poly([(xx, yy), (xx + 1, yy - 3), (xx + 5, yy - 3), (xx + 6, yy)], col); p.line([(xx + 1, yy - 3), (xx + 5, yy - 3)], mixc(col, "#ffffff", .45)); p.line([(xx, yy), (xx + 6, yy)], mixc(col, "#201018", .5))
            q = 492
            p.rect(q - 5, y - 12, q + 5, y, WOOD[2]); p.rect(q - 6, y - 9, q + 6, y - 3, WOOD[2]); p.rect(q - 5, y - 12, q - 3, y, WOOD[3]); p.rect(q + 4, y - 12, q + 6, y, WOOD[1])
            for k in (-1, 2):
                p.line([(q + k, y - 11), (q + k, y)], WOOD[1])
            for k in (-10, -3):
                p.line([(q - 6, y + k), (q + 6, y + k)], IRON[3]); p.line([(q - 6, y + k + 1), (q + 6, y + k + 1)], IRON[0])
            p.line([(q - 4, y - 13), (q + 4, y - 13)], WOOD[4])
            p.line([(q + 9, y), (q + 6, y - 20)], WOOD[3]); p.line([(q + 10, y), (q + 7, y - 20)], WOOD[1]); p.rect(q + 4, y - 22, q + 9, y - 20, WOOD[4])
        cx, cy, r = A.wheel
        for s in (-1, 1):  # the stand behind the wheel
            self.timber(p, cx + s * 2, cy, cx + s * (r - 3), A.rt - 2, 3, 70 + s)
        self.timber(p, cx - r + 6, A.rt - 8, cx + r - 6, A.rt - 8, 3, 74)

    def shard(self, p, x, y, s, seed):
        """A clump of obsidian, glassy, hot along its edges."""
        r = random.Random(seed)
        for dx, k in ((-.8, .7), (.9, .8), (-.3, 1.25), (.4, 1.05), (0, .6)):
            a, h, w = x + dx * s, s * 1.75 * k, s * .36
            tip = (a + dx * s * .45, y - h)
            m = (tip[0] - (tip[0] - a) * .3, y - h * .72)
            p.poly([(a - w, y), (m[0] - w * .8, m[1]), tip, (m[0] + w * .7, m[1] + 1), (a + w, y)], "#261e34"); p.poly([(a - w, y), (m[0] - w * .8, m[1]), tip, (a + w * .05, y)], "#54466e")
            p.line([(a - w, y), (m[0] - w * .8, m[1]), tip, (m[0] + w * .7, m[1] + 1)], "#ff9a4c", .45); p.line([(a + w * .3, y - 1), (tip[0], tip[1] + h * .4)], "#8a78a8")

    def foreground(self, p):
        """The near bank, over everything: scree and boulders against the river's light, edges glowing."""
        A, r = self.at, random.Random(33)
        for x in range(self.w):
            y = self.edge(x)[1]
            p.line([(x, y), (x, self.h)], "#2c2226", 0, .55)
            p.dot(x, y, "#e87a3c", .55); p.dot(x, y + 1, "#8a4a38", .25); p.dot(x, y + 2, "#523438", 0, .8)
        n = fbm(90, V.X, V.Y, 110, 4, 3)
        m = (np.asarray(p.im[2]) > 0) & (np.asarray(p.im[1]) == 0)
        p.paste(m & (n > .56), arr("#4e3e40"), 0, .7); p.paste(m & (n < .40), arr("#1c1418"), 0, .5)
        for _ in range(self.w // 5):
            x = r.randint(0, self.w); y = r.randint(int(self.edge(x)[1]) + 3, self.h)
            p.line([(x, y), (x + r.randint(0, 2), y)], r.choice(("#7a5c54", "#5e4844", "#8a6a5c")), 0, .9)
        for x, y, w, h in A.boulders:
            self.near_rock(p, x, y, w, h, r)
        for i, (x, y, s) in enumerate(A.shards):
            self.shard(p, x, y, s, i)

    def near_rock(self, p, x, y, w, h, r):
        """A boulder in front of the river: dark to you, its top edge burning with the light behind it."""
        a = [r.uniform(-.07, .07) for _ in range(6)]
        pts = [(x - w * .52, y + 3), (x - w * (.44 + a[0]), y - h * .5), (x - w * (.18 + a[1]), y - h * (.92 + a[2])), (x + w * (.14 + a[3]), y - h),
               (x + w * (.40 + a[4]), y - h * (.55 + a[5])), (x + w * .52, y + 3)]
        p.poly([(a, b - (1 if 0 < i < 5 else -2)) for i, (a, b) in enumerate(pts)], "#0e090c", 0, .3); p.poly(pts, "#2e252e", 0, .6)
        p.poly([pts[2], pts[3], (x + w * .10, y - h * .60), (x - w * .16, y - h * .52)], "#6a5660", 0, .9)
        p.poly([pts[1], pts[2], (x - w * .16, y - h * .52), (x - w * .30, y - h * .1)], "#4a3c46", 0, .8)
        p.line([(x + w * .10, y - h * .60), (x + w * .16, y - h * .2), (x + w * .08, y)], "#160f14", 0, .4)
        p.line([(x - w * .16, y - h * .52), (x - w * .12, y - h * .15)], "#1c141a", 0, .4)
        p.line(pts[1:5], "#f08a44", .55)
        p.line([(a, b + 1) for a, b in pts[1:5]], "#9a5238", .25)

    # ------------------------------------------------------------------ light
    def maps(self):
        """How far each light reaches each pixel, for rock (by its slope) and for everything else."""
        A = self.at
        self.lamp = []
        def put(dx, dy, fall):
            d = np.sqrt(dx * dx + dy * dy + 1)
            face = np.clip(.42 + .95 * (self.nx * dx + self.ny * dy) / d, 0, 1.9)
            self.lamp.append((fall * face, fall))
        up = np.clip((A.rt - V.Y) / (A.rt * (.80 if A is Wide else .62)), 0, 1)
        put(V.X * 0, V.X * 0 + 30, (1 - up) ** 2 * 1.5 * (V.Y < A.rb) + np.clip(1 - (V.Y - A.rb) / 30, 0, 1) * .55 * (V.Y >= A.rb))
        for x, y, _ in A.falls:
            dx, dy = x - V.X, np.clip(V.Y, y, A.rt) - V.Y
            q = np.clip(1 - np.sqrt((dx / 74) ** 2 + (dy / 46) ** 2), 0, 1)
            put(dx, dy, q * q * 2.0)
        for x, y in A.lamps:
            dx, dy = x - V.X, y - V.Y
            q = np.clip(1 - np.sqrt((dx / 40) ** 2 + (dy / 34) ** 2), 0, 1)
            put(dx, dy, q * q * 1.25)
        self.cool = np.clip(.30 - .55 * self.ny, 0, 1)

    def light(self, t, flat):
        A = self.at
        cold = np.zeros((self.h, self.w, 3)) + np.array((.30, .27, .38))
        L = np.zeros((self.h, self.w, 3))
        cold += (np.where(flat, .30, self.cool) * .38)[..., None] * np.array((.62, .62, .92))
        x = V.X[0]
        ripple = 1 + .13 * lc.dsin(x / 21 - TAU * t * 2) + .07 * lc.dsin(x / 8 + TAU * t * 3)
        k = [ripple[None]] + [1 + .08 * sin(t * 2 + f[0] * .013) + .05 * sin(t * 5 + f[0]) for f in A.falls] + [1 + .07 * sin(t * 3 + i * .4) + .05 * sin(t * 7 + i) for i in range(2)]
        for i, (rock, rest) in enumerate(self.lamp):
            L += (np.where(flat, rest * .74, rock) * k[i])[..., None] * (LAMP if i > len(A.falls) else HOT)
        for x, y, rx, ry, a in self.glows:
            q = np.clip(1 - np.sqrt(((V.X - x) / rx) ** 2 + ((V.Y - y) / ry) ** 2), 0, 1)
            L += (q * q * a)[..., None] * HOT
        L = L + cold * (1 - np.clip(L[..., :1] * .45, 0, .72))
        return L * np.minimum(1, 1.75 / np.maximum(L.max(-1), 1e-6))[..., None]

    # ------------------------------------------------------------------ what moves
    def river(self, t):
        """The lava's (mask, colours, glow): flowing left, bright veins winding between plates of dark crust, slower and finer far off."""
        A = self.at
        far, near = np.array([self.edge(x) for x in range(self.w)]).T
        k = np.clip((V.Y - A.rt) / (near - A.rt)[None], 0, 1)
        m = (V.Y >= far[None]) & (V.Y <= near[None])
        yy = (1 - (1 - k) * np.sqrt(1 - k)) * 40 + k * 14 + np.minimum(0, V.Y - A.rt) * 2.5                # rows close up far away
        n = flow(101, t, -62, 0, 34, 9, 3, V.X, yy)
        s = flow(111, t, -84, 0, 60, 4, 2, V.X * .7, yy)
        v = .60 + (n - .5) * 1.15 + (s - .5) * .75 - .20 * np.abs(k - .45)
        v = v + (V.Y < A.rt) * (np.abs(V.X - A.lift) < 18) * (.20 + .5 * (s - .5))  # stirred up where the buckets dip
        for f in A.falls:  # white hot under the falls, rings spreading
            q = np.sqrt(((V.X - f[0]) / 34) ** 2 + ((V.Y - A.rt) / 11) ** 2)
            v = v + np.clip(1 - q, 0, 1) * (.40 + .16 * lc.dsin(q * 16 - TAU * t * 4))
        cr = flow(121, t, -62, 0, 26, 12, 3, V.X, yy)            # crust: where it has cooled
        crust = (cr < .455) & (k > .05)
        rim = (cr >= .455) & (cr < .485)
        rgb = shade(LAVA, np.clip(v, .30, .999))
        rgb = np.where(rim[..., None], arr(LAVA[2]), rgb)
        plate = shade(ramp("5a2c22 3a1c1a 281418 34201e"), np.clip((.455 - cr) * 7 + (s - .5) * 1.4, 0, .99))
        split = np.abs(n - .5) < .022
        rgb = np.where(crust[..., None], np.where(split[..., None], arr(LAVA[2]), plate), rgb)
        em = np.where(crust, np.where(split, .8, .22), .96)
        top = m & (V.Y < far[None] + 1)
        rgb = np.where(top[..., None], arr(LAVA[2]), rgb)
        return m, rgb, em

    def fall(self, p, t, x, y0, ledges):
        """A fall in stages: a sheet with a white core, breaking on each ledge, thinner strands beside it below."""
        A = self.at
        stops = [y0 + 4] + [y - 1 for y in ledges] + [A.rt - 2]
        for i, (a, b) in enumerate(zip(stops, stops[1:])):
            strands = [(0, 6.0 + i * .8, 0)] + ([(-12.5, 1.1, .3), (12.5, 1.6, .7)] if i else [])
            for ox, hw, ph in strands:
                for y in range(a, b + 1):
                    k = (y - a) / (b - a)
                    w = hw * (1 + .28 * k) + .5 * math.sin(y * .7 - TAU * t * 4 + ph)
                    cx = x + ox * (1 + .14 * k) + (.8 * math.sin(y * .11 + i + ph) if ox == 0 else 0)
                    for q in range(int(round(cx - w)), int(round(cx + w)) + 1):
                        u = (q - cx) / max(1, w)
                        j = q - int(cx)
                        n, ln = 3 + (j * 7) % 3, 24.0 + 8 * (j % 2)
                        s = ((y - a) / ln - t * n + (j * .618) % 1) % 1
                        v = 4.6 - 3.0 * abs(u) ** 1.7 + (1.3 if s < .34 else -.9 if s > .82 else 0) + (1.0 if k < .06 else 0) - (.8 if ox else 0)
                        p.dot(q, y, LAVA[max(1, min(6, int(v)))], 1)
            if i < len(ledges):  # it pools on the ledge and spills
                yy = ledges[i]
                p.line([(x - 13, yy), (x + 14, yy)], LAVA[5], 1); p.line([(x - 14, yy + 1), (x + 15, yy + 1)], LAVA[4], 1); p.line([(x - 11, yy - 1), (x + 11, yy - 1)], LAVA[6], 1)
                for q in range(-8, 9, 4):
                    p.dot(x + q + 2 * sin(t * 2 + q), yy - 2 - ((t * 4 + q * .13) % 1) * 3, LAVA[6], 1)

    def foam(self, p, t, x):
        for i in range(20):  # white hot where it lands, rolling outwards
            a = (i * .618) % 1
            q = (t * 2 + a) % 1
            sx, sy = x + (a * 2 - 1) * (8 + 15 * q), self.at.rt - 2 + (i % 5) * 1.3
            p.ell(sx - 2 + q, sy - 1.4 + q, sx + 2 - q, sy + 1, LAVA[6 if q < .45 else 5 if q < .75 else 4], 1)

    def turn(self, p, t):
        """The paddle wheel: an iron tyre, timber spokes, scoops that come up out of the river still dripping."""
        cx, cy, r = self.at.wheel
        n = 12 if r > 20 else 8
        turn = TAU * t * (3 / n)  # the current runs left under it, so it and the lift's sprocket turn clockwise
        at = lambda q, d, side=0: (cx + math.cos(q) * d + math.sin(q) * side, cy + math.sin(q) * d - math.cos(q) * side)
        for i in range(n):  # scoops first: the tyre goes over their feet
            q = i * TAU / n + turn
            up = math.sin(q)
            hot = max(0.0, math.sin(q - .75)) if math.cos(q) < .35 else 0  # molten in the ones on their way up
            p.poly([at(q, r - 2, -4), at(q, r + 7, -5), at(q, r + 7, 2), at(q, r - 2, 2)], "#160e10")
            p.poly([at(q, r - 1, -3), at(q, r + 6, -4), at(q, r + 6, 1), at(q, r - 1, 1)], WOOD[2 if up > -.2 else 1])
            p.line([at(q, r, -3), at(q, r + 6, -4)], WOOD[4]); p.line([at(q, r, -1), at(q, r + 6, -1)], WOOD[1])
            p.line([at(q, r + 6, -4), at(q, r + 6, 1)], IRON[4]); p.line([at(q, r + 3, -4), at(q, r + 3, 1)], IRON[2])
            if hot > .2:
                h = LAVA[5 if hot > .75 else 4 if hot > .5 else 2]
                p.line([at(q, r, -4), at(q, r + 6, -5)], h, .4 + .6 * hot); p.line([at(q, r + 7, -4), at(q, r + 7, 1)], h, .4 + .6 * hot)
        for i in range(n):  # spokes
            q = i * TAU / n + turn
            p.line([at(q, 4), at(q, r - 2)], "#160e10", 0, 1, 4); p.line([at(q, 4), at(q, r - 2)], WOOD[2], 0, 1, 2); p.line([at(q, 5, -1), at(q, r - 3, -1)], WOOD[3])
        for i in range(260):  # the tyre: 4 px of iron, rounded, lit from the river below
            q = i * TAU / 260
            up = math.sin(q)
            for d, v in ((r + 1, 0), (r, 2.6 + up), (r - 1, 1.9 + up), (r - 2, 1.2), (r - 3, 2.8 - up), (r - 4, 0)):
                p.dot(*(round(k) for k in at(q, d)), IRON[max(0, min(4, int(v)))])
        for i in range(n):
            p.dot(*(round(k) for k in at(i * TAU / n + turn, r - 1)), IRON[4]); p.dot(*(round(k) for k in at((i + .5) * TAU / n + turn, r - 1)), IRON[0])
        p.ell(cx - 7, cy - 7, cx + 7, cy + 7, IRON[0]); p.ell(cx - 6, cy - 6, cx + 6, cy + 6, IRON[2]); p.ell(cx - 5, cy - 5, cx + 4, cy + 3, IRON[3]); p.ell(cx - 3, cy - 3, cx + 3, cy + 3, IRON[1]); p.ell(cx - 1, cy - 1, cx + 1, cy + 1, IRON[4])
        for i in range(6):
            p.dot(*at(i * TAU / 6 + turn, 4.6), IRON[0])

    def drive(self, p, t):
        """The chain from the wheel's hub to the lift's, its links running."""
        A = self.at
        cx, cy, _ = A.wheel
        lx, ly = A.lift, A.rt - 11
        for dy, d in ((-5, 1), (5, -1)):
            n = int(lx - cx)
            for i in range(n):
                k = i / n
                y = cy + dy + (ly - cy) * k + 2.2 * math.sin(math.pi * k) * (1 if dy > 0 else .4)
                j = int(i - d * t * 48) % 6
                p.dot(cx + i, y, IRON[4] if j in (0, 1) else IRON[2] if j < 4 else IRON[0])
                p.dot(cx + i, y + 1, IRON[1] if j in (0, 3) else IRON[3] if j in (1, 2) else IRON[0])

    BUCKET, TRAVEL = 21, 2

    def lift(self, p, t):
        """The buckets: down the right empty, round through the lava, up the left full and dripping."""
        A = self.at
        x, sy, r, g = A.lift, A.rt - 11, 10, self.BUCKET
        for s in (-1, 1):  # the two runs of chain
            for y in range(0, sy):
                j = int(y - s * t * g * self.TRAVEL + 400) % 6 if s > 0 else int(y + t * g * self.TRAVEL) % 6
                p.line([(x + s * r - 1, y), (x + s * r + 1, y)] if j < 3 else [(x + s * r, y), (x + s * r, y)], IRON[3 if j == 1 else 2])
                if j < 3:
                    p.dot(x + s * r, y, IRON[0] if j == 1 else IRON[3])
        turn = t * g * self.TRAVEL / r                     # the sprocket
        for i in range(10):
            q = i * TAU / 10 + turn * (TAU / 10 * 7) / (g * self.TRAVEL / r)
            p.poly([(x + 7 * math.cos(q - .25), sy + 7 * math.sin(q - .25)), (x + 11.5 * math.cos(q), sy + 11.5 * math.sin(q)), (x + 7 * math.cos(q + .25), sy + 7 * math.sin(q + .25))], IRON[3])
        p.ell(x - 8, sy - 8, x + 8, sy + 8, IRON[2]); p.ell(x - 6, sy - 6, x + 6, sy + 6, IRON[1]); p.ell(x - 2, sy - 2, x + 2, sy + 2, IRON[3])
        for i in range(5):
            q = i * TAU / 5 + turn * (TAU / 5 * 3) / (g * self.TRAVEL / r)
            p.ell(x + 4.6 * math.cos(q) - 1, sy + 4.6 * math.sin(q) - 1, x + 4.6 * math.cos(q) + 1, sy + 4.6 * math.sin(q) + 1, "#0d090c")
        self.full, off = [], (t * self.TRAVEL % 1) * g
        for y in np.arange(sy - 6 - off, -14, -g):          # full ones, highest last
            self.bucket(p, x - r, y, True, t)
            self.full.append((x - r, y))
        for y in np.arange(-g + off, sy - 2, g):
            self.bucket(p, x + r, y, False, t)
        for k in range(4):  # drips
            q = (t * 2 + k * .25) % 1
            y = (sy - 30) * ((k * .618 + .2) % 1) + 8
            p.dot(x - r + (k % 3) - 1, y + 26 * q * q, LAVA[5 if q < .4 else 3], 1)

    def bucket(self, p, x, y, full, t):
        """An iron bucket: a rolled rim, a band, rivets, a bail to the chain."""
        x, y = int(round(x)), int(round(y))
        if y > self.at.rt - 17 and not full:
            return
        p.poly([(x - 6, y), (x + 6, y), (x + 4, y + 9), (x - 4, y + 9)], IRON[1])
        p.poly([(x - 6, y), (x - 2, y), (x - 2, y + 9), (x - 4, y + 9)], IRON[2])
        p.line([(x - 5, y + 5), (x + 5, y + 5)], IRON[3]); p.dot(x - 3, y + 5, IRON[4]); p.dot(x + 1, y + 5, IRON[4]); p.dot(x + 4, y + 5, IRON[0])
        p.line([(x - 4, y + 9), (x + 4, y + 9)], IRON[3]); p.line([(x + 4, y + 9), (x + 6, y + 1)], IRON[0])
        p.line([(x - 7, y), (x + 7, y)], IRON[4]); p.line([(x - 7, y + 1), (x + 7, y + 1)], IRON[0])
        p.line([(x - 6, y - 1), (x, y - 5), (x + 6, y - 1)], IRON[3])
        if full:
            w = 1 if (t * 6 + y * .1) % 1 < .5 else 0
            p.line([(x - 5, y), (x + 5, y)], LAVA[5], 1); p.line([(x - 4, y - 1), (x + 4, y - 1)], LAVA[6], 1); p.line([(x - 2 + w, y - 2), (x + 1 + w, y - 2)], LAVA[5], 1)
            p.line([(x + 5, y + 1), (x + 5, y + 3 + w)], LAVA[4], 1); p.line([(x - 3, y + 1), (x - 3, y + 2 + w)], LAVA[4], 1)

    def lamps(self, p, t):
        for i, (x, y) in enumerate(self.at.lamps):
            s = 1.6 * sin(t + i * .4)
            p.line([(x, y - 8), (x + s * .6, y - 4)], IRON[2])
            x = round(x + s)
            p.rect(x - 3, y - 4, x + 3, y + 5, IRON[1]); p.rect(x - 2, y - 2, x + 2, y + 3, "#ffc860", 1); p.rect(x - 1, y - 1, x + 1, y + 2, "#fff4c0", 1)
            p.line([(x, y - 2), (x, y + 3)], "#c88830", .9); p.line([(x - 4, y + 5), (x + 4, y + 5)], IRON[3]); p.poly([(x - 4, y - 4), (x, y - 7), (x + 4, y - 4)], IRON[2]); p.line([(x - 4, y - 4), (x + 4, y - 4)], IRON[4])

    NEWT = ("......######.........................",
            "....##hhhhhh##...########............",
            "...#hoooEKooho###hhhhhhhh####.....##.",
            "..#oooooKKoosooohoosooohooooo##..#hh#",
            ".#ooooooooooooosooooooosooosooo##ohoo",
            ".#mmmooooosooooooosoooooooosoooooooo#",
            "..#aammmmmaaaooaaaaaaaaaooooaaoooos#.",
            "...##aaaaaa#oaa#aaaaaaaa#oaa##aaaa#..",
            ".....#####.#oa#.########.#oa#.####...",
            "..........#oo#..........#oo#.........",
            ".........#hoo#.........#hoo#.........")

    def newt(self, p, x, y, t):
        """The forge's fire salamander basking on a warm slab: it breathes, blinks and its tail lifts. Its colours are the
        ones it has in the scene above (forge_strip.salamander)."""
        for i, (a, b) in enumerate(((27, "#1c1418"), (25, "#4a3c46"), (24, "#38292f"))):  # the slab
            p.poly([(x - a, y + 1 + i), (x - a + 5, y - 2 + i), (x + a - 4, y - 2 + i), (x + a, y + 2 + i), (x + a - 6, y + 9), (x - a + 7, y + 9)], b, 0, .9)
        p.line([(x - 20, y - 1), (x + 21, y - 1)], "#8a5a48", .2)
        cols = {"#": ("#140a0c", 0), "h": ("#f08a48", .45), "o": ("#d65c30", .40), "a": ("#9a3e24", .35), "m": ("#6a2418", .3), "s": ("#ffce5c", .75 + .2 * sin(t * 2)), "E": ("#fff4b8", .9), "K": ("#140a0c", 0)}
        shut, up, br = .44 < t < .50, sin(t) > .3, sin(t * 2) > 0
        for j, row in enumerate(self.NEWT):
            for i, ch in enumerate(row):
                if ch == ".":
                    continue
                if shut and ch in "EK":
                    ch = "a" if ch == "K" and j == 3 else "o"
                dy = -1 if (i > 31 and up) or (br and j < 3 and 15 < i < 29) else 0
                p.dot(x - 18 + i, y - 10 + j + dy, *cols[ch])
                if dy and j == 2 and i < 30:
                    p.dot(x - 18 + i, y - 10 + j, *cols["h"])

    def frame(self, t):
        A = self.at
        p = self.p.copy()
        self.glows = []
        for lines, ph in self.veins:  # cracks throbbing
            g = .5 + .5 * sin(t + ph)
            for i, pts in enumerate(lines):
                p.line(pts, mixc(LAVA[1], LAVA[5 if i == 0 else 4], .25 + .75 * g), .5 + .5 * g)
            x, y = lines[0][len(lines[0]) // 2]
            self.glows.append((x, y, 22, 20, .30 + .70 * g))
        for i, (x, y) in enumerate(A.far):  # falls a long way off, only where the deep cavern shows
            for yy in range(y, A.rt - 6):
                for q in (0, 1) if i % 3 else (0, 1, 2):
                    if 0 <= x + q < self.w and self.open[yy, x + q]:
                        s = ((yy - y) / 16 - t * 2 + q * .4 + i * .3) % 1
                        p.dot(x + q, yy, "#f8b058" if s < .4 else "#e08444", .62, .1)
        m, rgb, em = self.river(t)
        self.wet = m
        self.lift(p, t)
        p.paste(m, rgb, em, 1)
        for f in A.falls:
            self.fall(p, t, *f)
            self.foam(p, t, f[0])
        self.turn(p, t)
        cx, cy, r = A.wheel
        p.paste(m & (V.Y > A.rt + 3 + .8 * lc.dsin(V.X * .5 + TAU * t * 2)) & (np.abs(V.X - cx) < r + 9), rgb, em, 1)
        self.drive(p, t)
        self.lamps(p, t)
        if A is Wide:
            self.crucible(p, t)
        f = self.front
        fm = np.asarray(f.im[2]) > 0
        for i in range(4):
            a, b = np.asarray(p.im[i]).copy(), np.asarray(f.im[i])
            a[fm] = b[fm]
            p.im[i] = Image.fromarray(a)
        p.ds = [ImageDraw.Draw(i) for i in p.im]
        self.newt(p, *A.salamander, t)
        self.glows += [(x, y + 2, 26, 22, .85) for x, y in self.full]
        return self.render(p, t)

    def crucible(self, p, t):
        """A crucible keeping hot on the quay, tongs across it."""
        x, y = 397, self.at.rt - 13
        p.poly([(x - 6, y - 9), (x + 6, y - 9), (x + 4, y), (x - 4, y)], "#2e2830"); p.poly([(x - 6, y - 9), (x - 2, y - 9), (x - 2, y), (x - 4, y)], "#4a4048"); p.line([(x - 5, y - 4), (x + 5, y - 4)], IRON[2])
        p.line([(x - 7, y - 9), (x + 7, y - 9)], IRON[3]); p.line([(x - 5, y - 10), (x + 5, y - 10)], LAVA[5], 1); p.line([(x - 3, y - 11), (x + 2, y - 11)], LAVA[6], 1)
        p.line([(x + 4, y - 11), (x + 10, y - 17)], IRON[3]); p.line([(x + 6, y - 10), (x + 12, y - 15)], IRON[2])
        self.glows.append((x, y - 12, 20, 16, .5 + .08 * sin(t * 3)))

    def render(self, p, t):
        A = self.at
        a, em, ca, fl = (np.asarray(i).astype(np.float64) for i in p.im)
        L = self.light(t, fl > 0)
        em, ca = em[..., None] / 255, ca[..., None] / 255
        amb = np.array((.42, .36, .46))
        L = amb + (L - amb) * ca
        rgb = np.where((ca > 0) | (em > 0), a * L * (1 - em) + a * 1.06 * em, self.sky(t))
        src = Image.fromarray(np.clip(a * em * (em > .34), 0, 255).astype(np.uint8))
        for r, k in ((2, .42), (9, .80)):
            rgb = rgb + np.asarray(src.filter(ImageFilter.GaussianBlur(r))).astype(np.float64) * k * (1 - em * .8) * np.where(self.wet, .40, 1.0)[..., None]
        deep = (ca[..., 0] < .2)  # heat shimmer over the far lake
        for y in range(A.rt - 24, A.rt - 4):
            s = int(math.floor(.9 * math.sin(TAU * (t * 2 + y / 13)) + .5))
            if s:
                row, d = np.roll(rgb[y], s, 0), deep[y] & np.roll(deep[y], s)
                rgb[y][d] = row[d]
        rgb = mist(rgb, np.ones(3), t, 141, "#c8603c", A.rt - 10, 9, .26, 40)
        for x, y, ledges in A.falls:  # steam and smoke rolling up off each fall's foot
            for j in range(9):
                q = (t + j / 9) % 1
                sx, sy, r = x + (j % 3 - 1) * 15 + 7 * sin(q + j * .31) + (j - 4) * 5 * q, A.rt - 2 - q * 46, 5 + 13 * q
                k = np.clip(1 - np.sqrt(((V.X - sx) / r) ** 2 + ((V.Y - sy) / (r * .72)) ** 2), 0, 1)
                k = (smooth(0, .8, k) * .34 * (1 - q) * min(1, q * 6))[..., None]
                rgb = rgb * (1 - k) + (arr("#ffb070") * (1 - q) + arr("#7a5a5c") * q) * k
        smoke = flow(151, t, 50, 0, 10, 12, 4)
        k = (smooth(.48, .76, smoke) * np.clip(1 - V.Y / 34, 0, 1) * .55)[..., None]
        rgb = rgb * (1 - k) + arr("#3c2a30") * k
        out = Image.fromarray((np.clip(np.floor(np.clip(rgb, 0, 255) / 255 * LEVELS + V.dither + .5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8))
        self.post(ImageDraw.Draw(out), t)
        return out

    def post(self, d, t):
        """Sparks and spatter, exact colours."""
        A, r = self.at, random.Random(61)
        for x, _, ledges in A.falls:
            for k in range(22):  # spatter where it lands
                ph, a, v = r.random(), r.uniform(-1, 1), r.uniform(.6, 1.2)
                q = (t * r.choice((2, 3)) + ph) % 1
                sx, sy = x + a * 24 * q, A.rt - 2 - v * 34 * q * (1 - q) * 1.6 + 5 * q
                if q < .92:
                    d.point((sx, sy), fill=LAVA[6 if q < .35 else 5 if q < .6 else 3])
        for _ in range(A.embers):  # embers, swaying up off the river
            x0, ph, w, s, top = r.random() * self.w, r.random(), r.random(), r.choice((1, 1, 2)), r.uniform(.4, .95)
            q = (t * s + ph) % 1
            x, y = x0 + 5 * sin(q * 2 + w) + 10 * q, A.rt - 2 - q * A.rt * top
            if q < .92 and sin(t * 5 + w) > -.55:
                col = LAVA[6 if q < .2 else 5 if q < .45 else 4 if q < .7 else 2]
                d.point((x, y), fill=col)
                if w > .8 and q < .6:
                    d.point((x + 1, y), fill=LAVA[4])


def frames(tall=False, only=None):
    """The loop's frames (all, or the numbers in only), edges feathered."""
    at = Tall if tall else Wide
    V.use(1, at.size[0], at.size[1], 0, 0)
    try:
        s = Works(at)
        return [feather(s.frame(i / N)) for i in (only or range(N))]
    finally:
        V.use()
