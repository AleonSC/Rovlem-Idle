"""The room itself, wide and upright: what stands where, what moves, and its light at each time of day."""

import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Tools", "ArtGen"))
import props as P  # noqa: E402
from art.backdrop_styles import BAYER  # noqa: E402
from kit import TAU, Cv, lit, vn  # noqa: E402
from view import view  # noqa: E402

N, FPS, LEVELS = 48, 12, 17
LOOKS = ("dawn", "day", "dusk", "night")
WARM = np.array((1.0, .70, .38))
# ambient; the window's colour and strength; how far its beams lean by the floor; the lamps' strength
LIGHT = {
    "dawn": ((.70, .58, .68), (1.0, .72, .56), 1.0, 62, .62),
    "day": ((.86, .80, .76), (1.0, .93, .76), 1.0, 16, .40),
    "dusk": ((.64, .48, .58), (1.0, .56, .32), 1.05, -40, .78),
    "night": ((.38, .40, .66), (.50, .66, 1.0), .80, 26, 1.10)}


class Room:
    def __init__(self, tall=False):
        self.tall = tall
        self.w, self.h = (144, 256) if tall else (432, 150)
        self.Y, self.X = np.mgrid[0:self.h, 0:self.w].astype(float)
        self.D = np.tile(BAYER - .5, (self.h // 4 + 1, self.w // 4 + 1))[:self.h, :self.w][..., None]
        c = self.c = Cv(self.w, self.h)
        (self._tall if tall else self._wide)(c)
        r = random.Random(5)
        x0, y0, x1, y1 = self.win
        self.motes = [(r.uniform(-1.3, 1.3), r.uniform(0, 1), r.random(), r.random()) for _ in range(90)]
        self.glass = np.zeros((self.h, self.w), bool)
        self.glass[y0:y1 + 1, x0:x1 + 1] = True

    # ------------------------------------------------------------ the still parts, back to front
    def _wide(self, c):
        self.fl, self.win = 122, (70, 22, 114, 68)
        self.lamp0, self.chain = (272, 14), 7
        self.wheel, self.bench = (44, 93, 17), (139, 281, 88)
        self.candles = [(275, 79), (108, 63)]
        self.herbs = [(129, 12, "sage"), (138, 12, "lavender"), (147, 12, "yarrow")]
        self.mote0 = 122
        fl = self.fl
        P.wall(c, fl); P.floor(c, fl, 216, 40); P.skirting(c, fl)
        for x, s in ((10, 1), (262, 3), (412, 4)):
            P.post(c, x, 10, 12, fl, s)
        P.brace(c, 20, 44, 44, 13); P.brace(c, 272, 38, 292, 13); P.brace(c, 411, 44, 388, 13)
        P.beam(c, 13, ((272, 12), (129, 9), (138, 9), (147, 9)))
        P.pegs(c, 26, 58, 32, (31, 42, 53))
        for x, r, n in ((31, P.RED, 25), (42, P.BLUE, 29), (53, P.GOLD, 23)):
            P.skein(c, x, 33, r, n)
        P.frame(c, *self.win); P.sill(c, 60, 124, 72)
        P.flowerpot(c, 73, 72); P.candle(c, 108, 72, 7)
        P.hide(c, 126, 39, 23, 34)
        P.pegboard(c, 158, 14); P.tools(c, 158, 14)
        P.shelf(c, 288, 368, 40); P.shelf(c, 288, 368, 70)
        P.pot(c, 298, 39, 13, 6); P.bottle(c, 309, 39, 15, 4.4, P.TEAL); P.bottle(c, 320, 39, 13, 5, P.PLUM, 9, .55); P.bowl(c, 332, 39)
        P.jar(c, 344, 39); P.pot(c, 358, 39, 14, 7, True, P.CLAY, 9, P.TEAL)
        P.bolts(c, 292, 69, ((18, 7, P.RED, 0), (16, 6, P.BLUE, 1), (14, 5, P.GOLD, 2)))
        P.bolts(c, 315, 69, ((14, 8, P.LINEN, 0), (12, 5, P.GREEN, 1))); P.casket(c, 333, 69); P.ringbox(c, 353, 69)
        P.apron(c, 380, 33); P.rope(c, 407, 40)
        P.pegs(c, 374, 412, 32, (391, 407))
        x0, x1, y = self.bench
        P.bench(c, x0, x1, y, 127)
        P.under(c, x0 + 16, 117)
        P.bench_front(c, x0, x1, y, 127)
        P.vise(c, 140, 88); P.shavings(c, 210, 88, 20, 26); P.chisel(c, 168, 88, P.RED); P.bow(c, 160, 236, 82, 9)
        P.totem(c, 247, 88); P.gems(c, 257, 88); P.candle(c, 275, 88, 7, 4)
        P.trunk(c, 290, 126); P.barrel(c, 376, 128)
        P.wools(c, 88, 129)
        P.wheel_still(c, *self.wheel, 128)
        P.rug(c, 240, 131, 143, 44, 54)
        P.cushion(c, 338, 128)
        P.shavings(c, 146, 136, 9, 26, 4, 20); P.shavings(c, 299, 140, 8, 26, 6, 40); P.shavings(c, 108, 141, 6, 22, 7, 50)

    def _tall(self, c):
        self.fl, self.win = 214, (24, 40, 68, 86)
        self.lamp0, self.chain = (108, 14), 8
        self.wheel, self.bench = None, (12, 132, 180)
        self.candles = [(124, 171), (62, 81)]
        self.herbs = [(80, 12, "sage"), (89, 12, "lavender"), (98, 12, "yarrow")]
        fl = self.fl
        P.wall(c, fl, 16, 8); P.floor(c, fl, 72, 130); P.skirting(c, fl)
        P.post(c, 2, 9, 12, fl, 1); P.post(c, 133, 9, 12, fl, 4)
        P.beam(c, 13, ((108, 12), (80, 9), (89, 9), (98, 9)))
        P.frame(c, *self.win); P.sill(c, 14, 78, 90)
        P.flowerpot(c, 27, 90); P.candle(c, 62, 90, 7)
        P.hide(c, 95, 50, 26, 44)
        P.pegboard(c, 24, 106); P.tools(c, 24, 106)
        x0, x1, y = self.bench
        P.bench(c, x0, x1, y, 219)
        P.under(c, x0 + 16, 209, False)
        P.bench_front(c, x0, x1, y, 219, 2)
        P.vise(c, 14, 180); P.shavings(c, 74, 180, 8, 18); P.chisel(c, 40, 180, P.RED); P.bow(c, 32, 98, 174, 9)
        P.totem(c, 103, 180); P.gems(c, 111, 180) if False else None
        P.candle(c, 124, 180, 7, 4)
        P.rug(c, 72, 226, 240, 44, 54)
        P.shavings(c, 20, 224, 5, 20, 4, 20)

    # ------------------------------------------------------------ what moves
    def dyn(self, c, t):
        for i, (x, y, kind) in enumerate(self.herbs):
            P.herb(c, x, y, kind, 1.7 * math.sin(TAU * (t + i * .13)))
        if self.wheel:
            x, y, r = self.wheel
            P.rim(c, x, y, r, TAU * t); P.wheel_front(c, x, y, r, 128, TAU * t)
        x0, y0, x1, y1 = self.win
        self.zshade = c.z.copy()  # the lantern throws no shadow of its own
        a = .13 * math.sin(TAU * t)
        return P.lantern(c, *self.lamp0, a, self.chain)

    # ------------------------------------------------------------ light
    def beams(self, look):
        """How much of the window's light hangs in the air, and where it lands (four panes of it)."""
        _, _, _, lean, _ = LIGHT[look]
        x0, y0, x1, y1 = self.win
        X, Y, fl = self.X, self.Y, self.fl
        w, h = x1 - x0 + 1, y1 - y0 + 1
        bot = fl + 13
        air, land = np.zeros(X.shape), np.zeros(X.shape)
        for a, b in ((0, .49), (.51, 1)):
            k = np.clip((Y - y0 - h * .3) / (bot - y0 - h * .3), 0, 1)
            wide = 1 + .55 * k
            mid = (x0 + x1) / 2 + lean * k
            lo, hi = mid + (a - .5) * w * wide, mid + (b - .5) * w * wide
            e = np.clip(np.minimum(X - lo, hi - X) / (2 + 3 * k), 0, 1)
            air = np.maximum(air, e * (Y > y0 + h * .3) * (1 - .45 * k) * np.clip((bot - Y) / 10, 0, 1))
            for p, q in ((0, .44), (.56, 1)):  # the panes on the floor
                ya, yb = fl + 3 + p * 19, fl + 3 + q * 19
                m = (x0 + x1) / 2 + lean * (1 + (Y - fl - 13) * .018)
                ww = w * (1.40 + (Y - fl - 13) * .022)
                ex = np.clip(np.minimum(X - m - (a - .5) * ww, m + (b - .5) * ww - X) / 2, 0, 1)
                land = np.maximum(land, ex * np.clip(np.minimum(Y - ya, yb - Y) / 1.5 + .5, 0, 1))
        return air, land

    def frame(self, look, i, cat=None):
        t = i / N
        amb, sun, ks, lean, kl = LIGHT[look]
        amb, sun = np.array(amb), np.array(sun)
        c = self.c.copy()
        x0, y0, x1, y1 = self.win
        c.a[y0:y1 + 1, x0:x1 + 1] = view(look, t, x1 - x0 + 1, y1 - y0 + 1)
        c.n[y0:y1 + 1, x0:x1 + 1] = (0, 0, 1); c.z[y0:y1 + 1, x0:x1 + 1] = 0; c.g[y0:y1 + 1, x0:x1 + 1] = 0
        c.e[y0:y1 + 1, x0:x1 + 1] = 1
        P.bars(c, x0, y0, x1, y1)
        m = self.sillmask  # what stands on the sill, over the glass
        for k in "anzeg":
            getattr(c, k)[m] = getattr(self.c, k)[m]
        view_px = self.glass & (c.e == 1)
        lx, ly = self.dyn(c, t)
        X, Y = self.X, self.Y
        up = np.clip(.80 - .26 * c.n[..., 1] + .10 * c.n[..., 2], 0, 1.3)[..., None]
        L = np.zeros((self.h, self.w, 3)) + amb * up * self.ao[..., None]
        shine = np.zeros_like(L)

        def lamp(*a, zmap=None, **k):
            r = lit(c, X, Y, L, *a, zmap=self.zshade if zmap is None else zmap, **k)
            if r:
                shine[r[0]] += r[1]
        air, land = self.beam[look]
        br = 1 + .06 * math.sin(TAU * t)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        lamp(cx + lean * .25, cy + 6, 46, sun, .95 * ks, 150, 105, wrap=.22, shadow=.5, zmap=self.zwin)
        L += (land * 1.25 * ks * br * np.where(Y >= self.fl, 1, .0))[..., None] * sun
        L += (air * .30 * ks * br)[..., None] * sun
        f = 1 + .05 * math.sin(TAU * t * 3) + .035 * math.sin(TAU * (t * 7 + .3))
        lamp(lx, ly, 34, WARM, 1.75 * kl * f, 175, 135 if not self.tall else 150, wrap=.18, shadow=.78)
        for j, (kx, ky) in enumerate(self.candles):
            f = 1 + .12 * math.sin(TAU * (t * 3 + j * .4)) + .06 * math.sin(TAU * (t * 8 + j * .7))
            lamp(kx, ky, 34, WARM, (.45 + .62 * kl) * f, 58, 48, wrap=.2, shadow=.7, steps=(1, 2, 3, 5, 8, 12, 17))
        e = c.e[..., None]
        rgb = c.a * L * (1 - e) + c.a * e * np.where(view_px[..., None], 1.0, 1.06) + shine * (1 - e)
        # bloom: what glows spills over
        src = c.a * e * np.where(view_px, .34 if look != "night" else .20, 1.0)[..., None]
        si = Image.fromarray(np.clip(src, 0, 255).astype(np.uint8))
        for r, k in ((2, .30), (7, .55)):
            rgb += np.asarray(si.filter(ImageFilter.GaussianBlur(r))).astype(float) * k * (1 - e * .8)
        q = np.clip(1 - np.sqrt(((X - lx) / 52) ** 2 + ((Y - ly) / 46) ** 2), 0, 1)
        rgb += (q * q * q * 58 * kl)[..., None] * WARM
        # the beams, seen in the dusty air
        dusty = .72 + .56 * vn(X * .045 - Y * .02, Y * .03, 6)
        a = air * dusty * ks * br * {"dawn": 62, "day": 58, "dusk": 62, "night": 40}[look]
        rgb += (a * np.where(view_px, .25, 1))[..., None] * sun
        rgb *= self.vig[..., None]
        rgb = np.clip(rgb, 0, 255)
        rgb = rgb + (rgb.mean(-1, keepdims=True) - rgb) * -.10  # a touch richer
        if cat is not None:
            m = cat[..., 3] > 0
            rgb[m] = (cat[..., :3] * np.clip(L * 1.05, .2, 1.25))[m]
        out = Image.fromarray((np.clip(np.floor(np.clip(rgb, 0, 255) / 255 * LEVELS + self.D + .5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8))
        self.post(ImageDraw.Draw(out), look, t, air, lx, ly)
        return out

    def ready(self):
        """Once: what stands before the glass, the corners' shade, the beams of each look."""
        c = self.c
        x0, y0, x1, y1 = self.win
        self.sillmask = np.zeros((self.h, self.w), bool)
        self.sillmask[y0:y1 + 1, x0:x1 + 1] = c.z[y0:y1 + 1, x0:x1 + 1] > 11
        z = Image.fromarray(np.clip(c.z * 4, 0, 255).astype(np.uint8))
        near = np.asarray(z.filter(ImageFilter.GaussianBlur(3))).astype(float) / 4
        far = np.asarray(z.filter(ImageFilter.GaussianBlur(9))).astype(float) / 4
        self.ao = np.clip(1 - np.clip(near - c.z, 0, 14) * .040 - np.clip(far - c.z, 0, 20) * .018, .35, 1)
        self.ao[self.fl:] = np.clip(.62 + (self.Y[self.fl:] - self.fl) * .05, 0, 1)
        dx, dy = (self.X - self.w / 2) / (self.w / 2), (self.Y - self.h / 2) / (self.h / 2)
        self.vig = 1 - np.clip((np.sqrt(dx * dx * .8 + dy * dy * .5) - .55), 0, 1) * .45
        self.zwin = c.z.copy()  # the window lights the room past its own sill and frame
        self.zwin[max(0, y0 - 12):y1 + 24, x0 - 13:x1 + 14] = 0
        self.beam = {k: self.beams(k) for k in LOOKS}
        return self

    def flame(self, d, x, y, t, ph, s=1):
        f, b = math.sin(TAU * (t * 3 + ph)), math.sin(TAU * (t * 8 + ph))
        o = 1 if f > .6 else -1 if f < -.75 else 0
        x, y = round(x), round(y)
        d.line((x, y + 1, x, y - 1), fill=(255, 244, 196))
        d.point([(x - 1, y), (x + 1, y)], fill=(255, 190, 84))
        d.point((x, y + 1), fill=(120, 150, 240) if s == 1 else (255, 214, 120))
        d.point((x + (o if b > 0 else 0), y - 2), fill=(255, 206, 104))
        if f > -.3:
            d.point((x + o, y - 3), fill=(255, 146, 54))

    def post(self, d, look, t, air, lx, ly):
        sun = np.array(LIGHT[look][1]) * 255
        x0, y0, x1, y1 = self.win
        lean, bot = LIGHT[look][3], self.fl + 10
        for u, v, ph, s in self.motes:  # dust turning over in the beams
            y = y1 + ((v + t * (1 if s < .5 else -1)) % 1) * (bot - y1)
            k = (y - y0) / (bot - y0)
            x = (x0 + x1) / 2 + lean * k + u * (x1 - x0) * .5 * (1 + .5 * k) + 5 * math.sin(TAU * (t + ph))
            if 0 <= x < self.w and 0 <= y < self.h and air[int(y), int(x)] > .25:
                tw = .5 + .5 * math.sin(TAU * (t * 2 + ph))
                if tw > .35:
                    d.point((x, y), fill=tuple(int(min(255, a * (.66 + .34 * tw) + 20 * tw)) for a in sun))
        for j, (x, y) in enumerate(self.candles):
            self.flame(d, x, y, t, j * .4)
        f = 1 if math.sin(TAU * t * 3) > .5 else 0  # the lantern's flame
        d.ellipse((lx - 2, ly - 2, lx + 2, ly + 3), fill=(255, 250, 222)); d.line((lx, ly - 4 - f, lx, ly), fill=(255, 255, 240)); d.point((lx + f, ly - 5 - f), fill=(255, 236, 170))
        d.point([(lx - 1, ly + 4), (lx, ly + 4), (lx + 1, ly + 4)], fill=(220, 120, 40))
        for (x, y), ph in self.glints:  # a gleam runs over metal and stones
            k = (t * 2 + ph) % 1
            if k < .16:
                d.point((x, y), fill=(255, 255, 255))
                if .04 < k < .12:
                    d.point([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], fill=(230, 236, 240))
        if look in ("night", "dusk"):  # a moth after dark
            a = TAU * t
            mx, my = lx + 15 * math.cos(a * 2), ly + 3 + 9 * math.sin(a * 2 + .6) + 2 * math.sin(a * 7)
            w = 1 if int(t * N) % 2 else 0
            d.point((mx, my), fill=(236, 220, 186)); d.point([(mx - 1, my - w), (mx + 1, my - w)], fill=(206, 186, 150)); d.point([(mx - 2, my - 2 * w), (mx + 2, my - 2 * w)], fill=(160, 140, 112))

    @property
    def glints(self):
        if self.tall:
            return [((50, 113), .1), ((103, 166), .45), ((20, 169), .7)]
        return [((184, 22), .1), ((247, 75), .42), ((263, 85), .7), ((357, 59), .3), ((137, 76), .85), ((305, 113), .55)]


def feather(im):
    w, h = im.size
    Y, X = np.mgrid[0:h, 0:w].astype(float)
    e = np.clip(np.minimum(np.minimum(X, Y), np.minimum(w - 1 - X, h - 1 - Y)) / 18, 0, 1)
    im = im.convert("RGBA")
    im.putalpha(Image.fromarray((e * e * (3 - 2 * e) * 255).astype(np.uint8)))
    return im
