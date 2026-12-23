"""Devotion's temple redrawn: one hall, dressed by each god (statues.py, things.py, skies.py). An arcade of carved columns with the
round window high in the middle, stained glass round the god's sky; the statue on its plinth over the altar, a brazier either side,
hangings in the side bays. Lit per pixel by the window, the braziers and the candles, which throw shadows; the floor mirrors it."""

import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import skies
import statues
import things
from kit import BONE, CREST, GOLD, IRON, SILVER, TAU, Cv, P, Q, column, crest, frieze, lit, pick, ramp, ring, riser, rnd, slab, turn, unit, vn, wave
from art.backdrop_styles import BAYER
from art.living_crafting import feather

N, FPS, LEVELS = 48, 12, 17
GODS = ["none", "solenne", "aurel", "meridane", "varkhul", "pellwick", "korrath", "morvaine"]


class Wide:
    size, cx, fl, spring, rise = (432, 150), 216, 114, 42, 40
    pillars, hw = (40, 140, 292, 392), 7
    win = (216, 38, 32)
    hangs, braziers = (90, 342), (171, 261)
    base, vy = 100, 14           # the statue's feet; where the floor's lines run to
    bays = ((-60, 40), (40, 140), (140, 292), (292, 392), (392, 492))
    tall = False


class Tall:
    size, cx, fl, spring, rise = (144, 256), 72, 218, 74, 56
    pillars, hw = (7, 137), 7
    win = (72, 126, 40)
    hangs, braziers = (28, 116), (29, 115)
    base, vy = 204, 112
    bays = ((-123, 7), (7, 137), (137, 267))
    tall = True


F = {  # flames, from their edge to their heart
    "gold": ramp("a8300c e0641a f89c30 ffcc58 fff0a0 fffde0"), "fire": ramp("8a1c0c c43a10 ee6c18 fca032 ffd060 fff6c0"), "blood": ramp("6c0c0c a81c10 e4441a fa7c2c ffb850 fff0b0"),
    "sea": ramp("0c4a78 1880ac 38b8d8 7ce4ee c8fbff ffffff"), "luck": ramp("1c6a2c 349a34 68d048 a8f468 e0ffa8 ffffe4"), "grave": ramp("125a50 22907a 4cd0a4 94f4cc d4ffec ffffff")}

DRESS = {
    "none": dict(wall=ramp("1a1a22 2c2c36 42424c 5a5a62 747478 92928e b4b2a8"), pil=ramp("22222c 3a3a46 565660 72727a 90908f b0aeaa d0cec6"), trim=ramp("2a2a34 484852 686870 888888 aaa8a0 ccc8bc"),
                 floor=ramp("1c1c24 303038 464650 5e5e64 7a7a7a 989690"), cloth=None, light=(.80, .90, 1.0), sun=.62, amb=(.50, .54, .62), flame=None, fl=(0, 0, 0), glass=((96, 112, 132), (120, 132, 140), (84, 96, 120)), mirror=.05, warm=0),
    "solenne": dict(wall=ramp("3c2618 5e4028 86603c ac8252 cca26c e6c48c f8e2b4"), pil=ramp("4a3220 745238 a07a52 c8a272 e4c696 f6e2ba fff6dc"), trim=GOLD,
                    floor=ramp("3e2a1c 60442c 86643e aa8454 caa672 e6c896"), cloth=ramp("5c2408 94420e c86c18 ec9a30 fcc860"), light=(1.0, .86, .58), sun=.84, amb=(.62, .52, .46), flame="gold", fl=(1.0, .70, .36), glass=((255, 190, 60), (240, 120, 50), (255, 226, 130), (210, 80, 56)), mirror=.10, warm=.4),
    "aurel": dict(wall=ramp("22100a 3c1e12 5c3420 7c4c2c 9c683c bc8a54 dcb27a"), pil=ramp("5a4c48 84746c ac9c90 d0c2b2 ece0d0 fcf6ea ffffff"), trim=GOLD,
                  floor=ramp("42342a 6a5846 988466 c0ac88 e0d0ac f8ecd0"), cloth=ramp("40060e 6c0e18 9c1c24 c83632 ea6a50"), light=(1.0, .88, .54), sun=.86, amb=(.60, .50, .42), flame="gold", fl=(1.0, .72, .38), glass=((255, 206, 70), (226, 60, 50), (255, 236, 160), (170, 26, 40)), mirror=.26, warm=.3),
    "meridane": dict(wall=ramp("081c28 10303e 1c4a56 2c6670 44868c 6caaaa a4d2cc"), pil=ramp("123640 1e505a 327078 4e9498 78b8b6 aadad2 dcf6ee"), trim=ramp("0c4048 1a6c70 36a09a 6cd0c0 b4f2e0 f0fffa"),
                     floor=ramp("0a2430 143a48 225662 367880 549c9e 84c2be"), cloth=ramp("082c50 10487a 1c70a4 3aa0c8 84d8e8"), light=(.70, .95, 1.0), sun=.85, amb=(.44, .55, .62), flame="sea", fl=(.58, .92, 1.0), glass=((60, 190, 220), (40, 110, 200), (150, 240, 230), (255, 130, 150)), mirror=.55, warm=0),
    "varkhul": dict(wall=ramp("120a0c 22161a 362428 4c3638 664c4a 846660 a88a80"), pil=ramp("180e12 2c1e22 443236 5e484a 7a6260 9a8078 bca496"), trim=ramp("2c1408 5a2c12 8e4c1e c07832 e8a858 ffdc9c"),
                    floor=ramp("140c10 241a1e 382a2e 4e3e40 685654 847068"), cloth=ramp("3c0c04 701c08 ac3a10 e06a20 fca44c"), light=(1.0, .56, .28), sun=.90, amb=(.48, .36, .38), flame="fire", fl=(1.0, .54, .24), glass=((255, 130, 30), (200, 50, 20), (255, 196, 80), (110, 24, 20)), mirror=.12, warm=.2),
    "pellwick": dict(wall=ramp("160c2c 281a48 3e2a66 563c84 7252a2 9474be bca2dc"), pil=ramp("241640 3a2860 563f84 745aa4 967cc0 bca6dc e2d4f6"), trim=ramp("4a2a0c 84541a c0862a e8b848 fce08a fffbd8"),
                     floor=ramp("180e2e 2c1e4a 443268 5e4a86 7e68a4 a490c4"), cloth=ramp("0c3414 185a22 2c8a34 58bc4c a0e87c"), light=(.86, .86, 1.0), sun=.72, amb=(.48, .42, .68), flame="luck", fl=(.56, 1.0, .42), glass=((90, 210, 90), (240, 90, 190), (250, 206, 80), (120, 70, 210)), mirror=.18, warm=0),
    "korrath": dict(wall=ramp("240e0e 3e1c1a 5c2e2a 7c443c 9c5e52 bc7e6e daa492"), pil=ramp("2c1614 4c2a26 70443c 926054 b28072 d0a294 ecc8ba"), trim=GOLD,
                    floor=ramp("261210 42241e 623a30 825446 a27260 c29680"), cloth=ramp("40060a 700e12 a41c1c d43c30 f4745a"), light=(1.0, .62, .42), sun=.95, amb=(.54, .40, .40), flame="blood", fl=(1.0, .50, .26), glass=((220, 40, 36), (255, 130, 40), (150, 16, 28), (255, 206, 90)), mirror=.12, warm=.2),
    "morvaine": dict(wall=ramp("16161e 26262f 3a3a46 52525e 6c6c78 8c8c96 b0b0b8"), pil=ramp("1e1e28 32323e 4a4a58 666674 848492 a6a6b2 cacad4"), trim=ramp("26262e 44444e 666672 8c8c98 b6b6c0 e0e0e8"),
                     floor=ramp("18181f 282830 3c3c46 54545e 707078 90909a"), cloth=ramp("1a1030 302050 4c3678 6e54a0 9c84c8"), light=(.86, .84, 1.0), sun=.72, amb=(.46, .45, .58), flame="grave", fl=(.52, 1.0, .78), glass=((130, 100, 200), (190, 180, 230), (90, 70, 150), (150, 240, 200)), mirror=.20, warm=0),
}

FACE = {"none": .84, "solenne": .92, "aurel": 1.0, "meridane": .84, "varkhul": .92, "pellwick": .94, "korrath": .92, "morvaine": .98}  # how lit each statue stands before its window


class Temple:
    def __init__(self, god, tall=False):
        self.god, self.at, self.d = god, Tall if tall else Wide, DRESS[god]
        A = self.at
        self.w, self.h = A.size
        self.Y, self.X = np.mgrid[0:self.h, 0:self.w].astype(float)
        self.D = np.tile(BAYER - .5, (self.h // 4 + 1, self.w // 4 + 1))[:self.h, :self.w][..., None]
        c = self.c = Cv(self.w, self.h)
        self.candles, self.lamps, self.glints = [], [], []
        self._wall(c); self._window(c); self._arcade(c); self._floor(c)
        things.back(c, god, A, self)
        self._dais(c)
        zb = c.z.copy()
        before = c.a.copy()
        statues.still(c, god, A.cx, A.base, self)
        self.figure = (c.z != zb) | (np.abs(c.a - before).sum(-1) > 0)
        self._altar(c)
        self._braziers(c)
        things.front(c, god, A, self)
        self._ready()
        r = random.Random("motes" + god)
        self.motes = [(r.uniform(-1.1, 1.1), r.random(), r.random(), r.random()) for _ in range(110 if not tall else 80)]
        self.bits = [(r.random(), r.random(), r.random(), r.random()) for _ in range(90)]

    # ------------------------------------------------------------ the stone
    def _wall(self, c):
        A, d = self.at, self.d
        fl = A.fl
        Q.stones(c, 0, 0, c.w - 1, fl - 1, 0, 9, 19, 11, d["wall"], .44, None, 1.4)
        sl, X, Y = c.reg(0, 0, c.w - 1, fl - 1)  # big slow stains
        c.a[sl] *= (.86 + .30 * vn(X * .035, Y * .05, 4))[..., None]
        # the dado: a carved band over sunk panels
        y = fl - 25
        c.box(0, y, c.w - 1, fl - 1, d["wall"], 4, .50, None, 0, 0, .2, .12)
        sl, X, Y = c.reg(0, y, c.w - 1, fl - 1)
        c.a[sl] *= (.90 + (vn(X * .4, Y * .4, 7) - .5) * .32)[..., None]
        c.box(0, y - 2, c.w - 1, y - 1, d["wall"], 7, .72, None, 0, 0, .3, .2)
        c.box(0, y + 10, c.w - 1, y + 11, d["wall"], 6, .66, None, 0, 0, .3, .2)
        c.box(0, y + 1, c.w - 1, y + 9, d["wall"], 2.6, .30, None, 0, 0, .15)
        frieze(c, 5 if not A.tall else 7, c.w, y + 5, CREST[self.god], d["trim"], 4, 13, .62 if self.god not in ("none",) else .7)
        for x in range(-4, c.w, 22):  # panels
            c.box(x + 2, y + 14, x + 19, fl - 5, d["wall"], 2.6, .36, None, 0, 0, -.3)
            sl, X, Y = c.reg(x + 3, y + 15, x + 18, fl - 6)
            c.a[sl] *= (.92 + (vn(X * .5, Y * .5, x + 40) - .5) * .3)[..., None]
        c.box(0, fl - 3, c.w - 1, fl - 1, d["wall"], 6, .56, None, 0, 0, .3, .1)

    def _window(self, c):
        d = self.d
        x, y, R = self.at.win
        self.ri = ri = R * .70
        s = c.reg(x - R, y - R, x + R, y + R)
        sl, X, Y = s
        dx, dy = X - x, Y - y
        dd = np.sqrt(dx * dx + dy * dy)
        n = 12
        a = turn(dx, dy) * n + .5
        f, k = a % 1 - .5, np.floor(a).astype(int) % n
        rm = (ri + R) / 2 + .4
        # petals: a round light in each, a small three-cornered one between
        px, py = dd - rm, f / n * TAU * dd
        rr = (R - ri) / 2 - 1.0
        petal = np.sqrt(px * px + py * py) < rr
        tri = ~petal & (dd > ri + 1.2) & (dd < R - .6) & (np.sqrt(px * px + py * py) > rr + 1.4) & (np.abs(f) > .20)
        cols = np.array(d["glass"], float)
        a_ = cols[k % len(cols)] if len(cols) != 3 else cols[k % 3]
        tone = .74 + .50 * vn(X * .5, Y * .5, 9) - .16 * (px + py) / rr
        b_ = cols[(k + 1) % len(cols)] * .72
        sky = dd < ri - .8
        inside = dd < R
        c.put(sl, inside, d["trim"][0] * .55, (0, 0, 1), 5, .2)
        c.a[sl][petal] = np.clip(a_ * tone[..., None], 0, 255)[petal]; c.e[sl][petal] = .92 if self.god != "none" else .55
        c.a[sl][tri] = np.clip(b_ * tone[..., None], 0, 255)[tri]; c.e[sl][tri] = .85 if self.god != "none" else .45
        eye = np.sqrt(px * px + py * py) < 1.3
        c.a[sl][eye] = np.array((255, 252, 232.)); c.e[sl][eye] = 1 if self.god != "none" else .4
        self.petals = np.zeros((self.h, self.w), bool); self.petals[sl] = petal | tri
        self.sky = np.zeros((self.h, self.w), bool); self.sky[sl] = sky
        if self.god == "none":  # weather has got in: some of the glass is gone
            r = random.Random(3)
            for q in (1, 4, 5, 9):
                gone = (petal | tri) & (k == q) & (vn(X * .6, Y * .6, q) > .34)
                c.a[sl][gone] = (150, 162, 172); c.e[sl][gone] = .8
        ring(c, x, y, ri - 1, ri + 1.6, d["trim"], 6, .60, 0, g=.6)
        ring(c, x, y, R - 1, R + 2.4, d["trim"], 8, .60, 0, g=.6)
        ring(c, x, y, R + 2.6, R + 9, d["pil"], 9, .60, 28)
        ring(c, x, y, R + 9, R + 11, d["wall"], 7, .64, 0)

    def _arcade(self, c):
        A, d = self.at, self.d
        sp, hw = A.spring, A.hw

        def q(X, Y, m, w, g=0.0):
            return ((X - m) / (w + g)) ** 2 + ((Y - sp) / (A.rise + g)) ** 2
        opens = [((a + b) / 2, (b - a) / 2 - hw - 1) for a, b in A.bays]

        def solid(X, Y):
            on = np.ones(X.shape, bool)
            for m, w in opens:
                on &= q(X, Y, m, w, 6) > 1
            return on
        Q.stones(c, 0, 0, c.w - 1, sp, 11, 8, 15, 23, d["wall"], .54, solid, 1.4)
        for m, w in opens:  # the arch itself: a roll, then its stones
            s = c.reg(m - w - 8, 0, m + w + 8, sp)
            if not s:
                continue
            sl, X, Y = s
            e0 = np.sqrt(q(X, Y, m, w)); e1 = np.sqrt(q(X, Y, m, w, 7))
            band = (e0 >= 1) & (e1 < 1)
            dx, dy = (X - m) / w, (Y - sp) / A.rise
            dd = np.sqrt(dx * dx + dy * dy) + 1e-6
            k = np.clip((e0 - 1) / np.maximum(e0 - 1 + 1 - e1, 1e-6), 0, 1)
            a = turn(dx, dy) * round(w / 2.6)
            t = .60 + ((np.floor(a) * 5) % 3 - 1) * .06 - .30 * (a % 1 < .10) + (vn(X * .5, Y * .5, 5) - .5) * .22 + dy / dd * .10
            roll = k < .28
            t = np.where(roll, .72 - .3 * np.abs(k / .28 - .4), t)
            t = np.where((k >= .28) & (k < .40), .22, t)
            nx, ny = dx / dd, dy / dd
            nn = unit(np.stack([np.where(roll, -nx * .6, nx * .1), np.where(roll, -ny * .6, ny * .1), np.ones(X.shape)], -1))
            c.put(sl, band, np.where(roll[..., None], pick(d["trim"], t), pick(d["pil"], t)), nn, 13 + roll * 1.5, .3)
            under = (e0 < 1) & (np.sqrt(q(X, Y, m, w, -4)) >= 1)  # shade just inside
            c.a[sl][under & ~self.win_mask(sl)] *= .74
        for x in A.pillars:  # a boss over each column with the god's sign
            if not A.tall:
                ring(c, x, 14, 0, 9, d["pil"], 13, .52, 0); ring(c, x, 14, 7.4, 9.4, d["trim"], 14, .62, 0, g=.8)
                crest(c, x, 14, CREST[self.god], d["trim"], 16)
        if A.tall:  # and a keystone in the upright one
            m, y = A.cx, sp - A.rise - 3
            c.poly([(m - 9, y - 7), (m + 9, y - 7), (m + 7, y + 9), (m - 7, y + 9)], d["pil"], 18, .66, "x", .2, 3, .3, .2)
            crest(c, m, y + 1, CREST[self.god], d["trim"], 20)
        things.columns(c, self.god, A, self, lambda x, **k: column(c, x, hw, sp - 2, A.fl + 3, d["pil"], d["trim"], 18, seed=x % 7 + 1, **k))

    def win_mask(self, sl):
        return (self.petals | self.sky)[sl]

    def _floor(self, c):
        A, d = self.at, self.d
        fl = A.fl
        sl, X, Y = c.reg(0, fl, c.w - 1, c.h - 1)
        rnd_ = np.array([random.Random("f%d" % i).random() for i in range(997)])
        dep = (Y + .5 - A.vy) / (c.h - A.vy)
        RW = (c.h - A.vy) / 11  # rows 11 px deep at the front
        v = 1 / dep  # how far off: even rows of flags in it
        row = np.floor((1 / ((fl - A.vy) / (c.h - A.vy)) - v) * RW + .02)
        fr = ((1 / ((fl - A.vy) / (c.h - A.vy)) - v) * RW + .02) % 1
        u = (X - A.cx) / dep / 27 + (0 if self.god in ("aurel", "pellwick") else (row % 2) * .5) + 40.5
        i = np.floor(u); fu = (u % 1)
        tone = rnd_[((i * 31 + row * 57) % 997).astype(int)]
        check = (i + row) % 2
        t = .50 + (tone - .5) * .36 + (vn(u * 5, v * 9, 4) - .5) * .30 + (vn(u * 16, v * 22, 6) - .5) * .16
        if self.god in ("aurel",):
            t = t + (check - .5) * .34
        elif self.god in ("pellwick",):
            t = t + (check - .5) * .22
        gx = np.minimum(fu, 1 - fu) * 27 * dep
        rp = dep * dep * 11  # a row's height in pixels
        fy = fr * rp
        gap = (gx < .62) | (fy < .95)
        t = np.where(gap, t - .36, np.where((fy < 1.9) | (fu * 27 * dep < 1.7), t + .13, np.where((rp - fy < 1) , t - .10, t)))
        n = np.zeros(X.shape + (3,)); n[...] = (0, -.82, .57); n[..., 0] = (vn(u * 3, v * 5, 8) - .5) * .3
        c.put(sl, np.ones(X.shape, bool), pick(d["floor"], t), n, (Y - fl) * 2.4, .5 if d["mirror"] > .15 else .3)

    def _dais(self, c):
        A, d = self.at, dict(self.d, pil=self.d["pil"] * (.80 if self.god != "none" else 1))
        m, b = A.cx, A.base
        W = 1.0 if not A.tall else .86
        slab(c, m - 62 * W, m + 62 * W, b + 23, b + 30, d["pil"], 40, 5, .54, 3, 21)
        riser(c, m - 62 * W, m + 62 * W, b + 31, b + 34, d["pil"], 56, .46, 4, 21)
        slab(c, m - 48 * W, m + 48 * W, b + 15, b + 20, d["pil"], 30, 4, .56, 5, 19)
        riser(c, m - 48 * W, m + 48 * W, b + 21, b + 24, d["pil"], 40, .48, 6, 19)
        # the plinth, a carved band round it
        slab(c, m - 25, m + 25, b - 3, b + 1, d["pil"], 18, 3, .62, 7)
        c.box(m - 26, b + 2, m + 26, b + 4, d["trim"], 28, .56, None, 0, 0, .3, .7)
        riser(c, m - 24, m + 24, b + 5, b + 20, d["pil"] * .84, 26, .42, 8)

    def _altar(self, c):
        A, d = self.at, dict(self.d, pil=self.d["pil"] * (.80 if self.god != "none" else 1))
        m, b = A.cx, A.base
        y = self.altar = b + 11           # its top's back edge; things stand at y + 3
        slab(c, m - 33, m + 33, y, y + 4, d["pil"], 40, 3, .66, 9, None, .3)
        c.box(m - 34, y + 5, m + 34, y + 7, d["pil"], 52, .60, None, 0, 0, .34, .2)
        c.box(m - 34, y + 8, m + 34, y + 8, d["trim"], 52, .50, None, 0, 0, .1, .7)
        riser(c, m - 31, m + 31, y + 9, y + 21, d["pil"], 49, .46, 10)
        for s in (-1, 1):  # little arches down its front
            for q in range(2):
                x = m + s * (17 + q * 9)
                ring(c, x, y + 14, 3, 4, d["trim"], 50, .56, 0, True)
                c.box(x - 3, y + 14, x + 3, y + 19, d["pil"], 47, .24, None, 0, 0, 0)
                crest(c, x, y + 16, (".5.", "545", ".4."), d["trim"], 49, 0, .8)
            c.box(m + s * 31 - 1, y + 9, m + s * 31 + 1, y + 21, d["trim"], 51, .52, None, 0, 0, .3, .7)
        c.box(m - 33, y + 20, m + 33, y + 22, d["pil"], 53, .54, None, 0, 0, .3, .1)
        if d["cloth"] is not None:  # the cloth over it
            sl, X, Y = c.reg(m - 11, y, m + 11, y + 20)
            top = Y <= y + 4
            u = np.abs(X - m) / 11.5
            t = np.where(top, .66, .54) + .14 * wave((X - m) * .11 + .1 + (Y - y) * .004) * (~top) + (vn(X * .9, Y * .9, 3) - .5) * .12
            col = pick(d["cloth"], t)
            edge = (u > .86) | ((Y > y + 16.5) & (Y < y + 18))
            col = np.where(edge[..., None], pick(d["trim"], t + .08), col)
            fr = (Y >= y + 18) & (np.floor(X) % 2 == 0)
            col = np.where((Y >= y + 18)[..., None], pick(d["trim"], t), col)
            c.put(sl, (u <= 1) & ((Y < y + 18) | fr), col, np.where(top[..., None], np.array((0, -.84, .54)), np.array((0, 0, 1.))), np.where(top, 43 + (Y - y) * 2, 55), .06)
            crest(c, m, y + 12, CREST[self.god], d["trim"], 56, .06)

    def _braziers(self, c):
        A = self.at
        metal = {"none": IRON, "solenne": P.BRASS, "aurel": GOLD, "meridane": ramp("0c3440 1a5a62 348c8c 62bcb0 a8e4d0 ecfff6"), "varkhul": IRON, "pellwick": P.BRASS, "korrath": IRON, "morvaine": SILVER * .8}[self.god]
        self.bowls = []
        for x in A.braziers:
            y = A.base + 35  # its feet
            z = 60
            for s in (-1, 0, 1):  # three legs, clawed
                c.tube([(x + s * 6, y - 21), (x + s * 3.4, y - 13), (x + s * 5, y - 6), (x + s * 8.6, y)], [2.2, 1.8, 1.8, 2.4], metal, z + (s == 0) * 3, .50, .8)
                c.ball(x + s * 9, y, 1.8, 1.3, metal, z + 4, .62, .9)
            c.tube([(x - 5, y - 9), (x + 5, y - 9)], 1.4, metal, z + 2, .56, .8)
            c.ball(x, y - 9, 2, 2, metal, z + 5, .66, 1)
            c.lathe(x, [(y - 29, 11), (y - 28, 11.6), (y - 27, 10.6), (y - 25, 10), (y - 23, 8.2), (y - 21, 5), (y - 20, 3), (y - 19, 3.6), (y - 18, 2.6)], metal, z, .56, .9, 0, "x", .16, int(x))
            for k in range(-8, 9, 4):  # studs
                c.dots([(x + k, y - 25)], metal[-1], None, 0, 1); c.dots([(x + k + 1, y - 24)], metal[0])
            for s in (-1, 1):  # ring handles
                ring(c, x + s * 11.6, y - 24, 1.4, 2.6, metal, z + 3, .62, 0, g=1)
            c.ball(x, y - 29.4, 10, 2, IRON, z + 3, .16)
            r = rnd("coal", x)
            for _ in range(20):
                q = r.uniform(-8.4, 8.4)
                c.ball(x + q, y - 29.6 - r.random() * (2.4 - abs(q) * .16), 1.7, 1.3, IRON if self.d["flame"] is None else ramp("1c0a08 3c140c 7a2a10 c8541c"), z + 5 + r.random(), .4 + .3 * r.random(), 0, 0 if self.d["flame"] is None else .25)
            self.bowls.append((x, y - 30))

    # ------------------------------------------------------------ light
    def _ready(self):
        c, A = self.c, self.at
        z = Image.fromarray(np.clip((c.z + 8) * 2.6, 0, 255).astype(np.uint8))
        near = np.asarray(z.filter(ImageFilter.GaussianBlur(2.6))).astype(float) / 2.6 - 8
        far = np.asarray(z.filter(ImageFilter.GaussianBlur(8))).astype(float) / 2.6 - 8
        self.ao = np.clip(1 - np.clip(near - c.z, 0, 14) * .040 - np.clip(far - c.z, 0, 24) * .014, .34, 1)
        X, Y, fl = self.X, self.Y, A.fl
        self.floor = (Y >= fl) & (c.n[..., 1] < -.5) & (np.abs(c.z - (Y - fl) * 2.4) < .01)
        self.ao = np.where(self.floor, np.clip(.62 + (Y - fl) * .02, 0, 1), self.ao)
        # what stands on the floor darkens it at its foot
        solid = Image.fromarray((((Y >= fl - 2) & ~self.floor) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2))
        self.ao = np.where(self.floor, self.ao * (1 - np.asarray(solid).astype(float) / 255 * .55), self.ao)
        dx, dy = (X - self.w / 2) / (self.w / 2), (Y - self.h / 2) / (self.h / 2)
        self.vig = 1 - np.clip(np.sqrt(dx * dx * .8 + dy * dy * .5) - .62, 0, 1) * .40
        x, y, R = A.win
        # the window's light in the air: a broad shaft, split by its tracery
        bot = A.base + 34
        k = np.clip((Y - y) / (bot - y), 0, 1.2)
        half = R * (.80 + .72 * k)
        u = (X - x - 10 * k * (0 if A.tall else 1)) / half
        e = np.clip((1 - np.abs(u)) * 3.2, 0, 1)
        rays = .62 + .38 * wave(u * 2.6 + .25) * .6 + .28 * (vn(u * 7 + 3, 0 * u, 5) - .5)
        self.air = e * e * (3 - 2 * e) * (Y > y - R * .4) * np.clip((Y - y + R * .4) / 26, 0, 1) * (1 - .40 * k) * np.clip(rays, 0, 1.2) * np.clip((bot + 8 - Y) / 14, 0, 1)
        self.land = np.clip((1 - np.sqrt(((X - x) / (R * 2.4)) ** 2 + ((Y - bot) / 34) ** 2)) * 1.6, 0, 1)
        self.zwin = c.z.copy(); self.zwin[Y < y + R + 12] = 0

        # the statue's edge against the bright glass
        g = (self.sky | self.petals) & ~self.figure
        im = Image.fromarray((g * 255).astype(np.uint8))
        near = np.asarray(im.filter(ImageFilter.MaxFilter(3))) > 0
        soft = np.asarray(im.filter(ImageFilter.GaussianBlur(2.4))).astype(float) / 255
        self.rim = np.where(self.figure, near * .40 + soft * .16, 0)

    def heat(self, x, y, t, ph, s=1.0):
        """How hot each pixel over a brazier is, and the box it fills."""
        sl = (slice(max(0, int(y - 30 * s)), int(y + 4)), slice(max(0, int(x - 14 * s)), min(self.w, int(x + 15 * s))))
        X, Y = self.X[sl], self.Y[sl]
        f = np.zeros(X.shape)
        for ox, w, h, n, p in ((-6, 3.6, 13, 3, .1), (-3, 4.6, 19, 2, .55), (.5, 5.4, 24, 3, .8), (4, 4.6, 18, 2, .25), (6.6, 3.4, 12, 4, .4), (-1, 3.6, 16, 5, .6)):
            hh = h * s * (.82 + .18 * math.sin(TAU * (n * t + p + ph)) + .06 * math.sin(TAU * (7 * t + p * 3 + ph)))
            u = (y + 1 - Y) / hh
            belly = np.clip(1 - u, 0, 1) * (.72 + 1.5 * np.clip(u, 0, 1) * np.clip(1 - u, 0, 1))
            off = (1.6 * wave(2 * t - u * .8 + p + ph) + .9 * wave(5 * t - u * 1.6 + p * 2)) * np.clip(u, 0, 1) * s
            q = np.sqrt(np.clip(1 - np.abs(X - x - ox * s - off) / np.maximum(w * s * belly, .01), 0, 1))
            f = np.maximum(f, np.where((u > -.1) & (u < 1), q * (.45 + .55 * q) * (1 - .50 * np.clip(u, 0, 1)), 0))
        for k in range(4):  # tongues that tear off
            p = (t * 3 + k / 4 + ph) % 1
            px, py, r = x + (k * 5 % 9) - 4 + 2 * math.sin(TAU * (p + k * .3)), y - 14 * s - p * 15 * s, 1.9 * (1 - p)
            q = 1 - np.sqrt(((X - px) / max(r * .8, .4)) ** 2 + ((Y - py) / max(r * 1.5, .6)) ** 2)
            f = np.maximum(f, np.clip(q, 0, 1) * (.62 - .3 * p))
        return sl, f

    def frame(self, i):
        t, A, d = i / N, self.at, self.d
        c = self.c.copy()
        X, Y = self.X, self.Y
        wx, wy, R = A.win
        # the sky in the window
        n = int(self.ri * 2) + 2
        v = skies.SKY[self.god](t, n)
        x0, y0 = wx - n // 2, wy - n // 2
        full = np.zeros_like(c.a); full[y0:y0 + n, x0:x0 + n] = v
        sky = self.sky & ~self.figure
        c.a[sky] = full[sky]; c.e[sky] = 1; c.z[sky] = 0; c.g[sky] = 0
        bars = sky & ((np.abs(X - wx) < .6) | (np.abs(Y - wy) < .6))
        if self.god == "none":
            bars |= sky & (vn(X * .13, Y * .13, 3) > .82) & False
        c.a[bars] = d["trim"][1]; c.e[bars] = .1; c.z[bars] = 3
        if self.god == "none":  # grey daylight, no glory in it
            c.e[sky] = .8
        things.move(c, self.god, A, self, t)
        statues.move(c, self.god, A.cx, A.base, self, t)
        fires = []
        if d["flame"]:
            pal = F[d["flame"]]
            for j, (x, y) in enumerate(self.bowls):
                sl, heat = self.heat(x, y, t, j * .37)
                on = heat > .12
                c.a[sl][on] = pick(pal, np.clip(heat * 1.12 - .10, 0, 1))[on]; c.e[sl][on] = 1; c.z[sl][on] = 60
                fires.append((x, y - 7, j))
        LT, FL = np.array(d["light"]), np.array(d["fl"])
        up = np.clip(.80 - .26 * c.n[..., 1] + .10 * c.n[..., 2], 0, 1.3)[..., None]
        L = np.zeros((self.h, self.w, 3)) + np.array(d["amb"]) * 1.14 * up * self.ao[..., None]
        shine = np.zeros_like(L)

        def lamp(*a, zmap=None, **k):
            r = lit(c, X, Y, L, *a, zmap=zmap, **k)
            if r:
                shine[r[0]] += r[1]
        br = 1 + .06 * math.sin(TAU * t)
        S = 1.0
        lamp(wx, wy + 26, 74, LT, .74 * d["sun"], 190 * S, 120 * S, wrap=.24, shadow=.45, zmap=self.zwin)
        L += (self.air * .34 * br * d["sun"])[..., None] * LT * np.where(c.n[..., 1:2] < -.3, 1.0, .8)
        L += (self.land * self.floor * .35 * br * d["sun"])[..., None] * LT
        for x, y, j in fires:
            f = 1 + .08 * math.sin(TAU * (t * 3 + j * .4)) + .05 * math.sin(TAU * (t * 7 + j * .2)) + .03 * math.sin(TAU * (t * 11 + j * .7))
            ox = 1.5 * math.sin(TAU * (t * 3 + j * .5))
            lamp(x + ox, y, 84, FL, 1.10 * f, 170, 110, wrap=.20, shadow=.70)
            lamp(x + ox, y + 2, 66, FL, .46 * f, 46, 40, wrap=.4, shadow=0)
        for j, (x, y, z, col, k, rad) in enumerate(self.lamps + things.lights(self.god, A, self, t)):
            lamp(x, y, z, np.array(col), k, rad, rad * .9, wrap=.25, shadow=.5, steps=(1, 2, 3, 5, 8, 12, 17))
        for j, (x, y, z, col, k) in enumerate(self.candles):
            f = 1 + .12 * math.sin(TAU * (t * 3 + j * .4)) + .06 * math.sin(TAU * (t * 8 + j * .7))
            lamp(x, y - 1, z + 8, np.array(col), k * f, 34, 30, wrap=.25, shadow=.6, steps=(1, 2, 3, 5, 8))
        fig = (self.figure | (c.z > 40) & (Y < A.base - 2) & (np.abs(X - A.cx) < 60) & ~((c.e == 1) & (c.z == 60))) & (Y < A.base + 2)
        L *= np.where(fig, FACE[self.god], 1)[..., None]  # the figure stands dark before its window
        L = np.where(L > .86, .86 + (L - .86) * .42, L)
        shine *= np.where(fig, .7, 1)[..., None]
        e = np.clip(c.e, 0, 1)[..., None]
        rgb = c.a * L * (1 - e) + c.a * e * 1.04 + shine * (1 - e)
        rgb += (self.rim * (.9 + .1 * br) * d["sun"] * 118)[..., None] * LT * (.35 + .65 * (1 - e))
        src = c.a * e * np.where(self.sky & ~self.figure, .55, 1.0)[..., None]
        si = Image.fromarray(np.clip(src, 0, 255).astype(np.uint8))
        for r, k in ((1.6, .26), (7, .55)):
            rgb += np.asarray(si.filter(ImageFilter.GaussianBlur(r))).astype(float) * k * (1 - e * .85) * np.where(fig, .22, 1)[..., None]
        for x, y, j in fires:
            q = np.clip(1 - np.sqrt(((X - x) / 38) ** 2 + ((Y - y + 4) / 36) ** 2), 0, 1)
            rgb += (q * q * 62)[..., None] * FL * (1 - .8 * e) * np.where(fig, .3, 1)[..., None]
        for x, y, z, col, k in self.candles:  # each small flame's halo
            f = 1 + .10 * math.sin(TAU * (t * 3 + x * .37)) + .05 * math.sin(TAU * (t * 8 + x * .61))
            x0, y0 = max(0, int(x) - 11), max(0, int(y) - 13)
            sl = (slice(y0, int(y) + 11), slice(x0, int(x) + 12))
            q = np.clip(1 - np.sqrt((X[sl] - x) ** 2 + (Y[sl] - y + 1) ** 2) / 10.5, 0, 1)
            rgb[sl] += (q * q * 150 * k * f)[..., None] * np.asarray(col)
        dusty = .70 + .60 * vn(X * .045 - Y * .02, Y * .03 - 0 * t, 6)
        rgb += (self.air * dusty * br * d["sun"] * 50 * np.where(sky, .2, np.where(fig, .10, 1)))[..., None] * LT
        im = Image.fromarray((fig * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))
        lead = (np.asarray(im) > 0) & ~fig & (Y < A.base - 3)  # a dark line round the figure, so the bright glass doesn't eat it
        rgb = np.where(lead[..., None], rgb * .34, rgb)
        rgb = self.mirror(rgb, c, t)
        rgb = things.wash(rgb, c, self.god, A, self, t)
        rgb *= self.vig[..., None]
        out = Image.fromarray((np.clip(np.floor(np.clip(rgb, 0, 255) / 255 * LEVELS + self.D + .5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8))
        self.post(out, t)
        return feather(out)

    def mirror(self, rgb, c, t):
        A, m = self.at, self.d["mirror"]
        if m <= 0:
            return rgb
        fl = A.fl
        water = self.god == "meridane"
        fy, fx = np.nonzero(self.floor)
        k = (fy - fl) / (self.h - fl)
        amp = 2.4 if water else .5
        ox = amp * (wave(fy * .21 + t * (1 if water else 0) + fx * .011) + .5 * wave(fy * .47 - 2 * t * (1 if water else 0) + fx * .027)) * (.4 + k)
        sy = np.clip(np.floor(2 * fl - fy - 2 - k * 10 + .5), 0, self.h - 1).astype(int)
        sx = np.clip(np.floor(fx + ox + .5), 0, self.w - 1).astype(int)
        q = (m * (1 - .35 * k))[..., None]
        tint = np.array((.62, .90, .96)) if water else np.array((1, 1, 1.))
        out = rgb.copy()
        out[fy, fx] = rgb[fy, fx] * (1 - q * (.75 if water else .45)) + rgb[sy, sx] * tint * q
        return out

    # ------------------------------------------------------------ on top, undithered
    def flame(self, d, x, y, t, ph, pal=None):
        pal = pal if pal is not None else F["fire"]
        col = lambda k: tuple(int(v) for v in pal[k])
        f, b = math.sin(TAU * (t * 3 + ph)), math.sin(TAU * (t * 8 + ph))
        o = 1 if f > .6 else -1 if f < -.75 else 0
        x, y = round(x), round(y)
        d.line((x, y + 1, x, y - 2), fill=col(5)); d.line((x - 1, y + 1, x - 1, y - 1), fill=col(3)); d.line((x + 1, y + 1, x + 1, y - 1), fill=col(2))
        d.point((x + (o if b > 0 else 0), y - 3), fill=col(3))
        if f > -.3:
            d.point((x + o, y - 4), fill=col(1))

    def post(self, out, t):
        d = ImageDraw.Draw(out, "RGBA")
        A = self.at
        wx, wy, R = A.win
        bot = A.base + 32
        col = tuple(int(255 * min(1, .45 + .6 * v)) for v in self.d["light"])
        for u, v, ph, s in self.motes:
            y = wy + ((v + t * (1 if s < .5 else -1) * .5 + (0 if t < 1 else 0)) % 1) * (bot - wy)
            # half the way in a loop: two of them, half a run apart, take turns, so the end meets the start
            for half in (0, .5):
                q = (v + half + t * .5 * (1 if s < .5 else -1)) % 1
                y = wy + 6 + q * (bot - wy - 6)
                x = wx + u * R * (.8 + .7 * q) + 4 * math.sin(TAU * (t + ph))
                if 0 <= x < self.w and 0 <= y < self.h and self.air[int(y), int(x)] > .2:
                    tw = .5 + .5 * math.sin(TAU * (t * 2 + ph + half))
                    if tw > .45:
                        d.point((x, y), fill=col + (int(60 + 150 * tw * (.4 + .6 * s)),))
        for j, (x, y, z, c_, k) in enumerate(self.candles):
            self.flame(d, x, y, t, j * .4, F[things.CANDLE.get(self.god, "fire")])
        if self.d["flame"]:
            pal = F[self.d["flame"]]
            for j, (x, y) in enumerate(self.bowls):  # sparks, and smoke that curls away
                for u, v, ph, b in self.bits[j * 10:j * 10 + (14 if self.god in ("korrath", "varkhul") else 8)]:
                    p = (v + t * (2 if b > .5 else 1)) % 1
                    px, py = x + (u - .5) * 12 + 6 * math.sin(TAU * (p * 1.2 + ph)) * p, y - 10 - p * 62
                    if math.sin(TAU * (p * 4 + ph)) > -.4:
                        d.point((px, py), fill=tuple(int(q) for q in pal[4 if p < .3 else 3 if p < .6 else 2]) + (int(255 * (1 - p)),))
                for s in range(6):
                    p = (t + s / 6) % 1
                    px, py, r = x + 5 * math.sin(TAU * (p * 1.3 + j * .5 + s * .17)) * p, y - 24 - p * 58, 1.4 + p * 4.6
                    a = int(34 * (1 - p) * min(1, p * 5))
                    d.ellipse((px - r, py - r * .7, px + r, py + r * .7), fill=(210, 204, 210, a))
        things.over(d, self.god, A, self, t)
        statues.over(d, self.god, A.cx, A.base, self, t)
        for (x, y), ph in self.glints:
            k = (t * 2 + ph) % 1
            if k < .16:
                d.point((x, y), fill=(255, 255, 255))
                if .04 < k < .12:
                    d.point([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], fill=(236, 236, 230, 200))


def frames(god, tall=False, only=None):
    s = Temple(god, tall)
    return [s.frame(i) for i in (range(N) if only is None else only)]


if __name__ == "__main__":
    import sys
    from multiprocessing import Pool
    dst, z = sys.argv[1], int(sys.argv[2])
    pick_ = [g for g in (sys.argv[3].split(",") if len(sys.argv) > 3 else GODS)]
    talls = (True,) if "tall" in sys.argv else (False,)
    fr = [int(sys.argv[-1])] if sys.argv[-1].isdigit() and len(sys.argv) > 4 else [6]
    with Pool() as p:
        out = p.starmap(frames, [(g, k, fr) for k in talls for g in pick_], 1)
    ims = [f[0] for f in out]
    w, h = ims[0].size
    cols = 1 if not talls[0] and len(ims) < 4 else 2 if not talls[0] else 4
    rows = (len(ims) + cols - 1) // cols
    if "mid" in sys.argv:
        ims = [im.crop((146, 0, 286, 142)) for im in ims]; w, h = ims[0].size; cols = 3; rows = (len(ims) + 2) // 3
    sheet = Image.new("RGB", (cols * (w * z + 6), rows * (h * z + 6)), (18, 16, 14))
    for i, im in enumerate(ims):
        im = im.resize((w * z, h * z), 0)
        sheet.paste(im, (i % cols * (w * z + 6), i // cols * (h * z + 6)), im)
    sheet.save(dst)
