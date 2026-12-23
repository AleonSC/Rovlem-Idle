"""Foraging's own backdrop in "living light" (Settings > Graphics > Living light; mockups/forage-tent-detailed), behind the
plant list while you aren't foraging: the inside of the forager's tent, as detailed as Woodcutting's and Sailing's places
(the owner's call; the plainer one before it was drawn like Arcana's sanctum). Lit per pixel by its own lights, as one 4 s
loop, wide (432x150) and tall (144x256), each with its own layout (Wide, Tall). What stands in it is living_tent_props.py;
the frame, pines and noise are the trees' kit (living_trees_kit.py). living_backdrops.py hands it to backdrops.py as
"foraging_living"; the still one is forage_tent.py.

- The flap stands open on a low sun over pines and a path, its beams laid across a round rug, a lantern on the ridge above.
- Shelves of jars and books; a bench with an open journal, a mortar and a candle; glowcaps on a stump; four baskets of
  finds (flax, berries, mushrooms, sunfruit) with room between them; herbs drying on a rope.
- Moving: the lantern swings and flickers, herbs and flax sway, grass, clouds and birds outside, the sunbeams and the dust in
  them, the glowcaps pulse and their spores rise, a robin on the berries looks about, a butterfly crosses.

Only + - * / sqrt floor on numpy arrays (dsin, datan2, dexp for the rest), so the art check matches on any CPU.
"""

import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import living_tent_props as Q
from .living_combat import V, arr, c, datan2, dexp, dsin, flow, noise, peaks, ridge, sin, smooth
from .living_combat_scenes import clouds, disc, flick
from .living_trees import birds
from .living_trees_kit import LEVELS, N, TAU, P, feather, fir, ground, hazed, ramp, rays, rimmed, swayed

SUNSET, LAMP, GLOW = np.array((1.0, .62, .36)), np.array((1.0, .72, .38)), np.array((.34, .80, 1.0))
CANVAS = ramp("4e4038 6a5848 84705a 9c876c b49e80 cab596 decbac")
CURTAIN = ramp("5c3026 86482f ac653c cc8850 e6ac70 f8d09a")
ROPE = ramp("6c5030 9c7c4c c8a870 ecd4a0")


class Wide:
    """Where things stand. slope: the roof's height at the ridge and at the sides. door: x, top, half width. shelves: x, y, w, h,
    gap, rows. bench: x, y, w, h. baskets: x, foot, w, h, find."""
    size, floor, cx, slope, poles, panel = (432, 150), 122, 216, (4, 40), (122, 304), 36
    door, sun, rug, lantern = (216, 37, 45), (219, 86, 9), (216, 136, 68, 11), (216, 4)
    shelves = (11, 53, 55, 69, 22, (("honey", "berry", "plum"), ("books", ((5, 15, 0), (4, 17, 3), (6, 14, 1), (4, 16, 2), (5, 13, 4), (0, 0, 0), (4, 15, 0), (6, 16, 1), (4, 13, 3))), ("leaves", "seeds", "honey")))
    ivy, bench, stump = (40, 54), (321, 94, 58, 29), (405, 124)
    ropes = (((62, 46), (124, 40)), ((308, 40), (384, 49)))
    herbs = ((76, 48, "sage"), (94, 47, "lavender"), (112, 44, "yarrow"), (320, 45, "lavender"), (338, 47, "yarrow"), (358, 49, "sage"))
    baskets = ((95, 128, 38, 19, "flax"), (145, 128, 36, 18, "berries"), (287, 128, 36, 18, "mushrooms"), (350, 134, 38, 18, "sunfruit"))
    patches = ((268, 50, 14, 13),)


class Tall:
    size, floor, cx, slope, poles, panel = (144, 256), 214, 72, (8, 82), (), 36
    door, sun, rug, lantern = (72, 100, 33), (75, 170, 9), (72, 234, 46, 12), (72, 28)
    shelves = (3, 132, 37, 80, 25, (("honey", "berry"), ("books", ((5, 15, 0), (4, 18, 3), (6, 14, 1), (4, 16, 2), (5, 13, 4))), ("leaves", "seeds")))
    ivy, bench, stump = None, None, (120, 214)
    ropes = (((4, 88), (140, 88)),)
    herbs = ((18, 92, "sage"), (37, 95, "lavender"), (107, 95, "yarrow"), (126, 92, "sage"))
    baskets = ((23, 241, 36, 18, "berries"), (121, 241, 36, 18, "sunfruit"))
    patches = ((108, 122, 13, 13),)


def put(p, mask, rgb, em=0.0, lit=1.0):
    """Paint where mask, with a glow that may vary."""
    a, e, k = (np.asarray(i).copy() for i in (p.img, p.em, p.ca))
    a[mask] = np.clip(rgb, 0, 255).astype(np.uint8)[mask]
    e[mask] = (np.broadcast_to(np.asarray(em, np.float64), mask.shape) * 255).astype(np.uint8)[mask]
    k[mask] = int(lit * 255)
    return P(Image.fromarray(a), Image.fromarray(e), Image.fromarray(k))


def pick(rm, v):
    """Ramp colours for an array of values 0..1."""
    return np.array(rm, np.float64)[np.clip(np.floor(v * len(rm)), 0, len(rm) - 1).astype(int)]


class Tent:
    amb = np.array((.50, .40, .56))

    def __init__(self, at):
        self.at, (self.w, self.h) = at, at.size
        self.rng = random.Random("tent-detailed")
        self.top = at.slope[0] + (at.slope[1] - at.slope[0]) * np.abs(V.X - at.cx) / (self.w - at.cx)  # the ridge beam's height
        self.grain = np.random.RandomState(5).rand(self.h, self.w)
        self.occ = np.ones((self.h, self.w))  # where light is kept off
        self.door()
        self.p = self.tent(P())
        self.far = self.land(P())
        self.blades = self.meadow()

    # ---------------------------------------------------------------- the opening and its curtains
    def door(self):
        x, y0, hw = self.at.door
        fl = self.at.floor
        self.tie = ty = y0 + (fl - y0) * .66
        k, m = np.clip((V.Y - y0) / (ty - y0), 0, 1), np.clip((V.Y - ty) / (fl - ty), 0, 1)
        s = np.sqrt(k)
        self.inner = hw * (.90 * k * (.35 + .65 * s) + .08 * m) + .4 * dsin(V.Y * .35 + np.sign(V.X - x))
        self.outer = (hw + 13) * s * (.55 + .45 * s) + 3 * (1 - k) + 9 * m * m - 2.5 * np.clip(1 - np.abs(V.Y - ty - 2) / 6, 0, 1)
        self.ax = np.abs(V.X - x)
        rows = (V.Y >= y0) & (V.Y < fl)
        self.hole = rows & (self.ax < self.inner)
        self.cloth = (V.Y >= y0 - 5) & (V.Y < fl + 2) & (self.ax < self.outer) & ~self.hole & (self.ax >= self.inner - 1)

    def curtains(self, p):
        x, y0, hw = self.at.door
        fl, ty = self.at.floor, self.tie
        u = np.clip((self.ax - self.inner) / np.maximum(self.outer - self.inner, 1), 0, 1)
        side = np.sign(V.X - x)
        ph = u * 4.2 + .18 * dsin(V.Y * .07 + side) + .12 * side
        f = .5 + .5 * dsin(TAU * ph)  # the folds, gathered at the tie and falling loose below it
        fine = .5 + .5 * dsin(TAU * (u * 11 + .3 * dsin(V.Y * .05)))
        v = .18 + .46 * f + .12 * fine + .22 * (1 - u) + (self.grain - .5) * .08
        v -= .30 * np.clip(1 - np.abs(V.Y - ty - 2) / 5, 0, 1) * (1 - f)
        v -= .18 * np.clip((V.Y - fl + 8) / 10, 0, 1)
        v = np.where(self.ax < self.inner + 1.2, .97, v)
        em = np.clip(.34 * (1 - u) * np.sqrt(1 - u) + .10 * f, 0, .5)  # the sun shines through it
        p = put(p, self.cloth, pick(CURTAIN, v), em)
        for s in (-1, 1):  # the red ties: a sash, a knot, two tails
            a, b = x + s * (hw * .88), x + s * (hw + 12)
            for i in range(int(abs(b - a)) + 1):
                q = i / abs(b - a)
                y = ty + 1.5 + 2.2 * math.sin(q * math.pi)
                xx = a + (b - a) * q
                for j, col in enumerate(("#f06848", "#c83c34", "#a02830", "#6c1a28")):
                    p.dot(xx, y + j - (i % 4 == 0 and j == 0), col)
            kx = a + (b - a) * .72
            p.ell(kx - 2, ty + 1, kx + 2, ty + 6, "#c83c34"); p.dot(kx, ty + 2, "#ff9070"); p.line([(kx - 1, ty + 6), (kx + 1, ty + 6)], "#6c1a28")
            for j, n in ((-1.5, 13), (1.5, 10)):
                p.line([(kx + j * .5, ty + 6), (kx + j, ty + 6 + n * .5), (kx + j * 1.6, ty + 6 + n)], "#c83c34" if j < 0 else "#a02830", w=2)
                p.line([(kx + j * 1.6 - 1, ty + 7 + n), (kx + j * 1.6 + 1, ty + 7 + n)], "#f0b850")
                p.line([(kx + j * 1.6 - 1, ty + 8 + n), (kx + j * 1.6 + 1, ty + 9 + n)], "#a87028")
        return p

    # ---------------------------------------------------------------- the tent
    def tent(self, p):
        A = self.at
        w, fl, cx, X, Y = self.w, A.floor, A.cx, V.X, V.Y
        # the wall: cloth bellied out between its seams, creased, hung from the beam
        u = (X - cx) / A.panel + .5
        k = np.floor(u)
        f = u - k
        away = np.where(X < cx, 1 - f, f)  # 0 at the seam nearer the door
        tone = (np.floor(noise(9, k * 48 + 24, 0, 12, 1) * 3) - 1) * .035
        d = Y - self.top
        crease = noise(12, X + d * .10 * np.sign(f - .5), Y, 110, 46) - .5
        sag = noise(13, X, d - 26 * f * (1 - f), 40, 6) - .5
        v = .56 + tone + .20 * (away - .5) + .10 * dsin(TAU * f - .6) + .34 * crease + .30 * sag * dexp(-np.clip(d, 0, 200) / 26)
        v += (self.grain - .5) * .07 + ((X + Y) % 2 - .5) * .02
        px = f * A.panel
        v = np.where(px < 1, .20, np.where(px < 2, .84, v))
        st = (np.floor(Y) % 5 < 3)
        v = np.where(st & ((np.floor(px) == 4) | (np.floor(px) == A.panel - 4)), v - .20, v)
        v = np.where(st & ((np.floor(px) == 5) | (np.floor(px) == A.panel - 3)), v + .10, v)
        damp = np.clip((Y - fl + 13 + 6 * (noise(14, X, 0, 60, 1) - .5)) / 13, 0, 1)
        rgb = pick(CANVAS, v) * (1 - .32 * damp[..., None]) + arr("#3c3424") * .14 * damp[..., None]  # rain-splashed at the foot
        p = put(p, Y < fl, rgb)
        # the roof, sloping up and out over you
        q = np.clip(-d, 0, 99) / 60
        r = (X - cx) / (1 + 1.1 * q)
        ru = r / A.panel
        rf = ru - np.floor(ru)
        v = .30 + .16 * dsin(TAU * rf) + .34 * (noise(15, r * 1.0 + 200, -d, 60, 30) - .5) + (self.grain - .5) * .08
        v = np.where(rf * A.panel < 1.2, .02, np.where(rf * A.panel < 2.4, .52, v))
        p = put(p, d < 0, pick(CANVAS, v) * np.array((.74, .68, .74)))
        for x, y, a, b in A.patches:  # mended with a square of blanket
            p.rect(x, y, x + a, y + b, "#a8683c"); p.line([(x, y), (x + a, y), (x + a, y + b)], "#d8985c"); p.line([(x, y), (x, y + b), (x + a, y + b)], "#6c3c28")
            for i in (4, 9):
                p.line([(x + i, y + 1), (x + i, y + b - 1)], "#8c4c30"); p.line([(x + 1, y + i), (x + a - 1, y + i)], "#c48450")
            for i in range(2, a, 4):
                p.line([(x + i, y - 1), (x + i, y + 1)], "#f0dcb0"); p.line([(x + i, y + b - 1), (x + i, y + b + 1)], "#f0dcb0")
                p.line([(x - 1, y + i), (x + 1, y + i)], "#f0dcb0"); p.line([(x + a - 1, y + i), (x + a + 1, y + i)], "#f0dcb0")
        # the ridge beams: round logs, the cloth lashed to them
        j = np.floor(d + 3)
        g = noise(16, X, d * 9, 60, 5) - .5
        v = np.array((.34, .62, .74, .56, .36, .16, .04))[np.clip(j, 0, 6).astype(int)] + g * .30 - .5 * (noise(17, X, d * 6, 26, 9) > .90)
        p = put(p, (j >= 0) & (j < 7), pick(Q.WOOD, v))
        low = np.clip(1 - np.abs(d - 5) / 5, 0, 1) * (d > 3) * .45
        for x in range(int(cx % 12), w, 12):
            if abs(x - cx) > 8:
                y = float(self.top[0, x])
                s = 1 if x < cx else -1
                p.line([(x, y - 4), (x + s * 2, y + 6)], ROPE[1]); p.line([(x + 1, y - 4), (x + 1 + s * 2, y + 6)], ROPE[3]); p.ell(x + s * 2 - 1, y + 6, x + s * 2 + 1, y + 8, ROPE[1]); p.dot(x + s * 2, y + 7, "#2c1c18")
        for x in A.poles:
            self.pole(p, x)
        y = A.slope[0]
        for i in range(9):  # the ridge's lashing
            p.line([(cx - 6, y - 4 + i), (cx + 6, y - 4 + i + 1)], ROPE[(3, 1, 2)[i % 3]])
        self.occ *= 1 - low
        self.occ *= 1 - .34 * dexp(-np.clip(fl - Y, 0, 200) / 6) * (Y < fl)
        p = self.boards(p)
        p = self.curtains(p)
        a = np.clip(1 - np.abs(self.ax - self.outer - 3) / 7, 0, 1) * (self.ax >= self.outer) * (Y > A.door[1]) * (Y < fl)
        self.occ *= 1 - .36 * a  # the curtains' own shade on the wall
        p = self.carpet(p)
        self.furnish(p)
        em, ca = np.asarray(p.em).copy(), np.asarray(p.ca).copy()
        em[self.hole] = ca[self.hole] = 0  # the open flap: outside gives its own light
        return P(p.img, Image.fromarray(em), Image.fromarray(ca))

    def pole(self, p, x):
        fl, s = self.at.floor, Q.S(10, 150)
        y = int(self.top[0, x + 3])
        Q.post(s, 1, 0, 8, fl - y + 1, k=2, seed=x)
        for a in (9, 10, 11, 12, 13, 14, 52, 53, 54, 55):  # its lashings, an iron hook
            s.line(1, a, 8, a - 1, ROPE[(3, 1, 2)[a % 3]])
        s.rect(0, fl - y - 3, 9, fl - y + 1, Q.WOOD[1]); s.line(0, fl - y - 3, 9, fl - y - 3, Q.WOOD[4])
        o = s if x < self.at.cx else s.flip()
        self.shadow(x - 1, y, o.im, 5 if x > self.at.cx else -5, 1, .40, 1.6)
        self.stamp(p, o, x - 1, y)

    def boards(self, p):
        """Worn boards running to the door, polished down the middle."""
        A, X, Y = self.at, V.X, V.Y
        fl = A.floor
        vy = fl - 44
        dep = np.maximum(Y - vy, 1)
        u = (X - A.cx) / dep * 44 / 17 + .5
        k = np.floor(u)
        f = u - k
        z = 1500 / dep
        tone = (noise(21, k * 32 + 16, 0, 18, 1) - .5) * .34
        g = noise(22, k * 71 + f * 18, z * 2.2, 288, 4) - .5
        g2 = noise(23, k * 37 + f * 40, z, 288, 9) - .5
        v = .48 + tone + .22 * g + .16 * g2 + (self.grain - .5) * .04
        wide = dep / 44 * 17  # a board's width here
        v = np.where(f * wide < 1, .02, np.where(f * wide < 2, v + .18, v))
        cut = (z + noise(24, k * 48 + 24, 0, 12, 1) * 40) % 13
        v = np.where(cut < z * z / 1500 * 1.0, .04, v)
        nail = (np.abs(cut - z * z / 1500 * 3) < z * z / 3000) & (np.abs(f - .5) > .22) & (np.abs(f - .5) < .22 + 1.3 / wide)
        v = np.where(nail, .08, v)
        p = put(p, Y >= fl, pick(ramp("2c1a14 4a2e1e 684228 845834 a07040 bc8a50"), v))
        x, _, hw = A.door
        p.rect(x - hw - 8, fl, x + hw + 8, fl + 2, Q.WOOD[3]); p.line([(x - hw - 8, fl), (x + hw + 8, fl)], Q.WOOD[5]); p.line([(x - hw - 8, fl + 2), (x + hw + 8, fl + 2)], Q.WOOD[0])  # the sill
        return p

    def carpet(self, p):
        x, y, rx, ry = self.at.rug
        a, b = (V.X - x) / rx, (V.Y - y) / ry
        q = np.sqrt(a * a + b * b)
        an = datan2(b, a) / TAU % 1
        p.ell(x - rx - 1, y - ry + 2, x + rx + 1, y + ry + 2, "#1a0e0e")
        R, G, T = ramp("5c1824 84242c b03a38 cc5444"), ramp("8c6028 c0903c ecc064 fce494"), ramp("1c4038 28584a 38705c 508c70")
        tex = (np.floor(V.Y) % 2) * .10 + (self.grain - .5) * .12
        out = pick(R, .45 + tex)
        s = np.abs(an * 12 % 1 - .5) * 2  # twelve lozenges round the border, a green heart in each
        r = np.abs(q - .76) / .135
        out = np.where((s * 1.7 + r < 1.0)[..., None], pick(G, .60 + tex), out)
        out = np.where((s * 1.7 + r < .42)[..., None], arr(T[1]), out)
        out = np.where((((1 - s) * 4 + r) < .55)[..., None], arr("#f4d8a0"), out)
        field = pick(T, .30 + tex)
        pet = .46 * (.30 + .70 * np.abs(dsin(TAU * an * 3)))  # a six-petalled rose
        field = np.where((q < pet)[..., None], pick(G, .52 + tex), field)
        field = np.where((q < pet - .13)[..., None], pick(R, .70 + tex), field)
        out = np.where((q < .60)[..., None], pick(G, .50 + tex), out)
        out = np.where((q < .54)[..., None], field, out)
        out = np.where((q > .91)[..., None], pick(G, .50 + tex), out)
        out = np.where((q > .965)[..., None], arr(R[0]), out)
        p = put(p, q < 1, out)
        for i in range(int(rx * 1.4)):  # its fringe
            g = TAU * (i + .5) / int(rx * 1.4)
            if abs(math.cos(g)) > .55:
                ex, ey = x + rx * math.cos(g), y + ry * math.sin(g)
                p.line([(ex, ey), (ex + 4 * math.cos(g), ey + 1.5 * math.sin(g) + 1)], "#e8cc98" if i % 2 else "#a88458")
        return p

    # ---------------------------------------------------------------- what stands in it
    def shadow(self, x, y, im, dx, dy, k, blur):
        """A sprite's shade, thrown (dx, dy) away from the light."""
        m = Image.new("L", (self.w, self.h))
        m.paste(im.getchannel("A"), (int(x + dx), int(y + dy)))
        self.occ *= 1 - np.asarray(m.filter(ImageFilter.GaussianBlur(blur))).astype(np.float64) / 255 * k

    def pool(self, x, y, rx, ry, k):
        q = np.clip(1 - np.sqrt(((V.X - x) / rx) ** 2 + ((V.Y - y) / ry) ** 2), 0, 1)
        self.occ *= 1 - k * np.clip(q * 1.8, 0, 1) * (V.Y >= self.at.floor - 1)

    def stamp(self, p, s, x, y, lit=1.0):
        x, y = int(round(x)), int(round(y))
        m = s.im.getchannel("A").point(lambda v: 255 if v > 90 else 0)
        p.img.paste(s.im.convert("RGB"), (x, y), m)
        p.em.paste(s.em, (x, y), m)
        p.ca.paste(int(lit * 255), (x, y, x + s.w, y + s.h), m)
        return x, y

    def lit(self, s, x, k=.55):
        """Rimmed by the sunset, and turned to it."""
        s = s.rim("#ffc888", 1, -1, k)
        return s if x < self.at.cx else s.flip()

    def furnish(self, p):
        A = self.at
        fl = A.floor
        x, y, w, h, gap, rows = A.shelves
        s = Q.shelves(w, h, gap, rows)
        self.shadow(x - 3, y, s.im, 9, 3, .30, 3)
        self.shadow(x - 3, y, s.im, -6, 3, .45, 2.5)
        self.stamp(p, s.rim("#ffc888", 1, 0, .4), x - 3, y)
        self.pool(x + w * .4, fl + 3, w * .75, 7, .55)
        if A.ivy:
            s = Q.ivy(52, 3)
            self.stamp(p, s.rim("#ffd890", 1, -1, .25), A.ivy[0] - 8, A.ivy[1] - 15)
        self.wick = None
        if A.bench:
            x, y, w, h = A.bench
            s = self.lit(Q.bench(w, h), x)
            self.shadow(x, y, s.im, 7, 3, .45, 2.5)
            self.pool(x + w * .55, fl + 3, w * .62, 8, .6)
            self.stamp(p, s, x, y)
            for t, dx in ((Q.journal(), 2), (Q.mortar(), 29), (Q.candle(), 46)):
                t = self.lit(t, x, .3) if dx == 29 else t
                self.stamp(p, t, x + dx, y - t.h + 1)
            self.wick = x + 50.5, y - 12
        if A.stump:
            x, y = A.stump
            s = self.lit(Q.stump(), x, .3)
            self.pool(x + 4, y + 2, 28, 7, .6)
            self.stamp(p, s, x - s.w / 2, y - 21)
            g = Q.glowcaps()
            self.caps = g, x - 20, y - 21 + 5 - 45
        self.hung = []
        for x, y, kind in A.herbs:
            s = Q.bundle(kind, 24, x)
            self.shadow(x - s.w // 2, y, s.im, 4 if x > A.cx else -4, 3, .38, 1.5)
            self.hung.append((self.lit(s, x, .4), x - s.w // 2, y, x))
        for (x0, y0), (x1, y1) in A.ropes:  # twisted cord
            n = int(abs(x1 - x0))
            for i in range(n + 1):
                q = i / n
                yy = y0 + (y1 - y0) * q + (4 if n < 100 else 7) * math.sin(math.pi * q)
                p.dot(x0 + (x1 - x0) * q, yy, ROPE[3 if i % 3 else 1]); p.dot(x0 + (x1 - x0) * q, yy + 1, ROPE[0 if i % 3 else 1])
        self.pots = []
        for x, y, w, h, kind in A.baskets:
            b, sway, fr = Q.basket(w, h, getattr(Q, kind), kind)
            at = x - w // 2 - 9, y - h - 36
            self.pool(x + (7 if x > A.cx else -7), y, w * .72, 7, .62)
            self.pots.append((self.lit(b, x), self.lit(sway, x, .4) if sway else None, self.lit(fr, x, .5), at, kind, x, y, h))

    # ---------------------------------------------------------------- the evening outside
    def land(self, p):
        x, (sx, sy, _), fl = self.at.door[0], self.at.sun, self.at.floor
        self.hz = hz = sy + 9
        top = peaks(31, hz - 2, ((sx - 34, hz - 25, 27), (sx + 36, hz - 21, 27), (sx + 3, hz - 5, 30), (sx + 70, hz - 32, 40), (sx - 74, hz - 34, 44)), 2)
        ground(p, top, "#8c5088", "#c47c90", 31, "#f8b088", tex=(110, 4), sun=-1)
        r = random.Random(12)
        for base, hs, step, col, k, leafs, a, b in ((hz + 1, (12, 18), 5, "#c0688c", .62, "3c1e44 5c2c54 803c5c a85868 d88070 f8b080", 13, 60),
                                                  (hz + 3, (21, 33), 9, "#7c3c74", .30, "24183c 382048 542c50 7c4054 b8685c f0a068", 19, 60),
                                                  (hz + 6, (33, 48), 12, "#3c1c4c", .10, "18122c 261a3a 3a2444 5a3448 985044 e08c54", 30, 62)):
            for sd in (-1, 1):  # they close in from both sides on the sun
                q = float(a)
                while q < b:
                    im, half = fir(r.randint(*hs) // 3 * 3, leafs, "24141c 3c2024 5c3028 844838", r.randint(1, 4), .25)
                    im = rimmed(hazed(im, col, k), "#f0a468", 1, -1, .38)
                    p.tree((im, half), sx + sd * q, base + r.randint(-1, 1), 1, sd > 0)
                    q += r.uniform(step * .75, step * 1.25)
        t = ridge(33, hz + 3, (30, 1.2), (80, .6))
        ground(p, t, "#947428", "#cc983a", 33, "#ffc864", tex=(60, 5), rough=.5, sun=-1)
        # low light down the meadow, a trodden path to the door
        gl = np.clip(1 - np.abs(V.X - sx - (V.Y - hz) * -.12) / (7 + (V.Y - hz) * .9), 0, 1) * (V.Y > hz + 2)
        a = np.asarray(p.img).astype(np.float64)
        a = a + (arr("#ffcc68") - a) * (gl * .50)[..., None]
        for i, (off, wd) in enumerate(((-30, 3), (-20, 2.4), (21, 2.6), (31, 3.4))):  # the pines' long shadows
            z = np.clip((V.Y - hz - 4) / (fl - hz), 0, 1)
            q = np.clip(1.6 - np.abs(V.X - sx - off * (1 + z * 1.1)) / (wd * (1 + z)), 0, 1) * (V.Y > hz + 3) * (1 - .4 * z)
            a = a + (arr("#4c4030") - a) * (q * .50)[..., None]
        k = np.clip((V.Y - hz - 3) / (fl - hz - 3), 0, 1)
        mid = sx + 9 * dsin(k * 4.4 + .3) * (1 - k * .4) + (x - sx) * k
        half = 1.2 + 15 * k * k + 3 * k + 1.2 * (noise(35, V.X, V.Y, 70, 3) - .5)
        e = np.abs(V.X - mid) - half
        dirt = pick(ramp("6c4428 94623a b88450 dcae70 f4d090"), .56 + .5 * (noise(36, V.X, V.Y, 90, 2.5) - .5) + (self.grain - .5) * .12 - .10 * k)
        a = np.where(((e < 0) & (V.Y > hz + 3))[..., None], dirt, a)
        a = np.where(((e >= 0) & (e < 1.2) & (V.Y > hz + 5))[..., None], arr("#6c5028"), a)
        p.img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        p.ds = [ImageDraw.Draw(i) for i in (p.img, p.em, p.ca)]
        self.path = mid, half
        return p

    def meadow(self):
        (x, _, hw), fl, r = self.at.door, self.at.floor, random.Random(4)
        out = []
        for _ in range(int(hw * 4.5)):
            gx, gy = x + r.uniform(-1, 1) * hw, self.hz + 4 + (fl + 4 - self.hz - 4) * r.random() ** .8
            k = (gy - self.hz) / (fl - self.hz)
            yy, xx = min(self.h - 1, int(gy)), min(self.w - 1, int(gx))
            if abs(gx - self.path[0][yy, xx]) < self.path[1][yy, xx] + 1 - 2 * r.random():
                continue
            out.append((gy, gx, 1.5 + 5.0 * k * r.uniform(.6, 1.1), r.choice(("#7c6c24", "#a08428", "#c09830", "#e0b040", "#ffd468", "#6c5c22")), r.random(), r.choice(("#ff8c94", "#fff0c0", "#b494f0", "#ff7458")) if r.random() < .07 else None))
        return sorted(out)

    def outside(self, t):
        A = self.at
        sx, sy, sr = A.sun
        y0, hz = A.door[1], self.hz
        ys = np.linspace(y0 - 4, hz, 6)
        cols = np.array([c(k) for k in ("#35307c", "#6a4098", "#b0528e", "#ec7474", "#ffa860", "#ffdc88")], np.float64)
        rgb = np.stack([np.interp(V.Y, ys, cols[:, k]) for k in range(3)], -1)
        for i, (a, b, ph) in enumerate(((-9, 12, .1), (5, 7, .5), (-3, 20, .8), (12, 18, .3))):  # first stars
            v = .6 + .4 * sin(t * 2 + ph)
            rgb[int(y0 + b), int(sx + a * (b / 22))] += np.array((150, 150, 170)) * v
        rgb = clouds(rgb, t, 41, "#9c4c8c", "#ffb884", .54, 14, .16, y1=hz + 2, cells=24, cy=7, amount=.85)
        rgb = disc(rgb, sx, sy, sr + 4, "#ffb45c", "#ff8c3c", .30, 3)
        rgb = disc(rgb, sx, sy, sr + 1.5, "#ffd47c", "#ff9c48", 0, 2)
        rgb = disc(rgb, sx, sy, sr, "#fff4c4", "#ff9c48", 0, 2)
        rgb = rays(rgb, sx, sy, "#ffc070", .20, t, 1.2, 18, 70)
        img = self.far.img.copy()
        d = ImageDraw.Draw(img)
        for gy, gx, n, col, ph, head in self.blades:
            lean = n * .22 * math.sin(TAU * (t + gx / 70)) + n * .10 * math.sin(TAU * (t * 2 + ph))
            d.line([gx, gy, gx + lean * .4, gy - n * .5, gx + lean, gy - n], fill=c(col))
            if head:
                d.point((gx + lean, gy - n), fill=c(head)); d.point((gx + lean + 1, gy - n), fill=c(head))
        on = np.asarray(self.far.ca) > 0
        rgb = np.where(on[..., None], np.asarray(img).astype(np.float64), rgb)
        g = np.clip(1 - np.sqrt(((V.X - sx) / 46) ** 2 + ((V.Y - sy) / 30) ** 2), 0, 1)
        rgb = rgb + arr("#ff9040") * (g * g * (.12 + .05 * sin(t)))[..., None]
        m = dexp(-((V.Y - hz - 1) / 5) ** 2) * (.30 + .5 * (flow(43, t, 24, 0, 24, 5, 2) - .5))  # evening haze over the grass
        rgb = rgb + (arr("#ffb07c") - rgb) * np.clip(m * .7, 0, 1)[..., None]
        im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
        birds(ImageDraw.Draw(im), t, 4, sx - 26, y0 + (hz - y0) * .40, (74, 36, 76), 1, 44)
        return np.asarray(im).astype(np.float64)

    # ---------------------------------------------------------------- what moves, inside
    def swing(self, s, amp, t, ph, hang):
        return Q.S(s.w, s.h, swayed(s.im, amp, t, ph, hang), swayed(s.em.convert("RGBA"), amp, t, ph, hang).convert("L") if s.em.getbbox() else s.em)

    def dyn(self, p, t):
        A = self.at
        for s, x, y, k in self.hung:
            self.stamp(p, self.swing(s, 2.6, t, k / 90, True), x, y)
        for back, sway, fr, (x, y), kind, bx, foot, bh in self.pots:
            self.stamp(p, back, x, y)
            if sway:
                self.stamp(p, self.swing(sway, 2.6, t, .2, False), x, y)
            self.stamp(p, fr, x, y)
            if kind == "berries":
                turn = .50 < t < .82
                dip = 2 if .16 < t < .22 or .28 < t < .33 else 0
                r = Q.robin(turn, dip)
                self.stamp(p, r, bx - 7, foot - bh - 13 - 15 - (1 if .88 < t < .92 else 0))
        g, x, y = self.caps
        self.stamp(p, g, x, y)
        a = .085 * math.sin(TAU * t)
        x, y = A.lantern
        s = Q.lantern()
        im, em = Image.new("RGBA", (61, 61)), Image.new("L", (61, 61))
        im.paste(s.im, (21, 14))
        em.paste(s.em, (21, 14))
        im, em = (i.rotate(-math.degrees(a) * .6, Image.Resampling.NEAREST, center=(30, 14)) for i in (im, em))
        lx = x + 5 * math.sin(a)
        if A is Tall or y > 6:
            for i in range(7):
                p.line([(x, y - 14 + i * 2), (x, y - 13 + i * 2)], "#8a7a5a" if i % 2 else "#4c4034")
        self.stamp(p, Q.S(61, 61, im, em), lx - 30, y - 14)
        self.lamp = lx + 18 * math.sin(a), y + 18

    # ---------------------------------------------------------------- light
    def lights(self, t):
        A = self.at
        (x, y0, hw), fl = A.door, A.floor
        X, Y = V.X, V.Y
        br = 1 + .04 * sin(t)

        def pool(x, y, rx, ry, k, col):
            q = np.clip(1 - np.sqrt(((X - x) / rx) ** 2 + ((Y - y) / ry) ** 2), 0, 1)
            return (q * q * k)[..., None] * col

        L = np.zeros((self.h, self.w, 3)) + self.amb
        out = pool(x, (y0 + fl) / 2 + 12, hw * 4.0, (fl - y0) * 1.5, .98 * br, SUNSET)
        k = np.clip((Y - fl) / (self.h - fl), 0, 1)  # the sunset, laid from the door over the boards
        beam = np.clip((hw * (.92 + .95 * k) - np.abs(X - x)) / 14, 0, 1) * (Y >= fl) * (1 - .45 * k)
        out += (beam * .72 * br)[..., None] * SUNSET
        lx, ly = self.lamp
        out += pool(lx, ly, 250, 120, .74 * (1 + .5 * (flick(t) - 1)), LAMP)
        L += out * self.occ[..., None]
        L *= (.72 + .28 * self.occ)[..., None]
        if self.wick:
            L += pool(*self.wick, 70, 56, 1.25 * flick(t, .3), LAMP)
        gx, gy = A.stump
        L += pool(gx, gy - 38, 60, 54, (1.0 if A is Wide else .55) * (1 + .16 * sin(t * 2)), GLOW)
        return L

    def frame(self, t):
        A = self.at
        p = self.p.copy()
        self.dyn(p, t)
        a, em, ca = (np.asarray(i).astype(np.float64) for i in (p.img, p.em, p.ca))
        hole = (ca == 0) & (em == 0)
        em = em[..., None] / 255
        grey = a.mean(-1, keepdims=True)
        a = np.clip((grey + (a - grey) * 1.30) * 1.10, 0, 255)  # the props' colours, held up against the violet dusk
        out = self.outside(t)
        L = self.lights(t)
        pulse = 1 + .10 * sin(t * 2) * (V.X > A.stump[0] - 24)[..., None]
        rgb = np.where(hole[..., None], out, a * L * (1 - em) + a * 1.10 * em * pulse)
        src = a * em * pulse * .9 + out * hole[..., None] * .34
        src = Image.fromarray(np.clip(src, 0, 255).astype(np.uint8))
        for r, k in ((2, .34), (7, .50), (18, .55)):  # light bleeding into the air
            rgb = rgb + np.asarray(src.filter(ImageFilter.GaussianBlur(r))).astype(np.float64) * k * np.where(hole[..., None], .15, 1 - em * .6)
        # the sun's beams, reaching in through the door
        sx, sy, _ = A.sun
        x, y0, hw = A.door
        fan = np.zeros_like(rgb)
        fan = rays(fan, sx, sy, "#ffb468", .74, t, 2.1, 22, 190 if A is Wide else 150, .42)
        dy = V.Y - sy
        inside = smooth(-12, 26, dy) * np.where(hole, .25, 1.0) * np.clip(1.25 - np.abs(V.X - sx) / (hw * 1.25 + np.clip(dy, 0, 99) * 1.4), 0, 1)
        rgb = rgb + fan * inside[..., None]
        dust = flow(51, t, 30, -6, 20, 16, 3)  # and the dust they light
        air = np.clip(1 - np.sqrt(((V.X - x) / (hw * 2.6)) ** 2 + ((V.Y - A.floor) / 60) ** 2), 0, 1) * (~hole)
        rgb = rgb + arr("#ff9c58") * (air * smooth(.42, .78, dust) * .16)[..., None]
        img = Image.fromarray((np.clip(np.floor(np.clip(rgb, 0, 255) / 255 * LEVELS + V.dither + .5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8))
        self.post(ImageDraw.Draw(img), t)
        return feather(img)

    def post(self, d, t):
        """Sparks in their exact colours: dust, flames, spores, a butterfly."""
        A, r = self.at, random.Random(3)
        (x, y0, hw), fl = A.door, A.floor
        for _ in range(34):
            px, py, ph = x + r.uniform(-1.7, 1.7) * hw, r.uniform(y0, self.h - 12), r.random()
            px, py = px + 6 * sin(t + ph), py + 4 * sin(t + ph * 2)
            b = sin(t * 2 + ph)
            if b > -.1:
                d.point((px, py), fill=(255, 236, 180) if b > .55 else (232, 170, 104))
        lx, ly = self.lamp
        s = .8 * sin(t * 3) + .5 * sin(t * 7)
        d.polygon([(lx - 2, ly + 3), (lx + 2, ly + 3), (lx + 1 + s * .4, ly - 1), (lx + s, ly - 4)], fill=(255, 250, 214))
        d.point((lx + s, ly - 5), fill=(255, 236, 170))
        if self.wick:
            kx, ky = self.wick
            s = sin(t * 3)
            d.point((kx, ky + 1), fill=(90, 110, 220)); d.line((kx - 1, ky, kx + 1, ky), fill=(255, 226, 130)); d.line((kx, ky, kx, ky - 3), fill=(255, 250, 220))
            d.point((kx + (1 if s > .3 else 0), ky - 4 - (s > -.2)), fill=(255, 190, 90))
        gx, gy = A.stump
        for j in range(13):  # spores off the glowcaps
            q = (t + j * .618) % 1
            sx, sy = gx + (j * 11) % 37 - 18 + 3 * sin(q + j / 9), gy - 34 - 44 * q
            if q < .85:
                d.point((sx, sy), fill=(214, 252, 255) if q < .35 else (120, 206, 244) if q < .6 else (72, 128, 186))
                if j % 4 == 0 and q < .4:
                    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        d.point((sx + a, sy + b), fill=(72, 150, 210))
        bx, by = A.rug[0] + hw * 1.15 * sin(t), fl - 9 + 7 * sin(t * 2)
        s = 3 if int(t * N) % 4 < 2 else 1
        for sd, col, hi in ((-1, (120, 170, 255), (206, 226, 255)), (1, (84, 128, 240), (150, 190, 255))):
            d.line((bx + sd, by, bx + sd * s, by - 2), fill=col); d.point((bx + sd * s, by - 1), fill=hi); d.point((bx + sd, by + 1), fill=col)
        d.line((bx, by - 1, bx, by + 1), fill=(30, 24, 40))


def frames(tall=False):
    """The loop's N frames (edges feathered), wide or tall."""
    at = Tall if tall else Wide
    V.use(1, at.size[0], at.size[1], 0, 0)
    try:
        s = Tent(at)
        return [s.frame(i / N) for i in range(N)]
    finally:
        V.use()
