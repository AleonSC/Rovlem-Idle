"""Inscription's library in "living light" (mockups/inscription-living, redrawn in mockups/inscription-fancy): library.py's room
(shelves round tall arched windows, the ladder, the rune rug, a floating grimoire and candles, books on the wing) at the detail of
Sailing's and Woodcutting's places. Drawn on Crafting's canvas (living_crafting_kit.py), whose pixels know which way they face and how
far they stand out, so the candles and windows shape the books and throw their shadows; dithered per channel (17 levels). A 4 s loop
per look (living_looks.py writes "inscription_living_<look>", living_tall.py's frames the "..._portrait" ones), wide (432x150) and
tall (144x256). Its pieces are in living_inscription_props.py, the valley outside in living_inscription_view.py. Shown at 45%
(SkillPanel.LivingBright), its cards' blurs at 20%.

Only + - * / sqrt floor on numpy arrays, so the art check matches on any CPU.
"""

import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import living_inscription_props as P
from .backdrop_styles import BAYER
from .living_crafting import feather
from .living_crafting_kit import TAU, Cv, lit, vn
from .living_inscription_view import View

N, FPS, LEVELS = 48, 12, 17
LOOKS = ("dawn", "day", "dusk", "night")
WARM, ARC = np.array((1.0, .70, .38)), np.array((.46, .58, 1.0))
# ambient; the windows' colour and strength; how far the beams lean by the floor; the candles' strength; the magic's
LIGHT = {
    "dawn": ((.66, .58, .72), (1.0, .70, .58), 1.05, 60, .78, .80),
    "day": ((.90, .86, .88), (1.0, .94, .80), .94, 26, .52, .62),
    "dusk": ((.62, .48, .66), (1.0, .56, .34), 1.05, -60, .96, .85),
    "night": ((.52, .52, .86), (.50, .66, 1.0), .82, 24, 1.16, 1.10)}

WIDE = {
    "size": (432, 150), "fl": 132, "wins": [(70, 22, 98, 104), (202, 14, 230, 104), (334, 22, 362, 104)],
    "bays": [(0, 64), (104, 196), (236, 328), (368, 431)], "rows": list(range(26, 127, 20)), "view": (216, 84),
    "orb": {"dawn": (-123, -36), "day": (-7, -37), "dusk": (127, -23), "night": (-7, -36)},
    "candles": [(36, 34), (128, 26), (176, 44), (268, 30), (300, 50), (396, 36)],
    "ladder": 155, "rug": (216, 141, 66, 8), "grimoire": (216, 122), "home": (302, 79), "loop": (47, 21, 3),
    "lane": (47, 12, .034, 152), "ringed": (50, 6),
    "things": {(0, 1): [(24, "globe")], (0, 3): [(40, "scrolls")], (0, 4): [(18, "skull")], (0, 5): [(30, "casket")],
               (1, 0): [(170, "hourglass")], (1, 1): [(114, "fern")], (1, 2): [(160, "glyphs")], (1, 3): [(112, "crystal")], (1, 4): [(168, "inks")], (1, 5): [(118, "scrolls")],
               (2, 0): [(244, "casket")], (2, 1): [(312, "orrery")], (2, 2): [(262, "scrolls")], (2, 3): [(300, "slot")], (2, 4): [(244, "amethyst"), (306, "skull")], (2, 5): [(282, "glyphs")],
               (3, 1): [(404, "fern")], (3, 2): [(376, "crystal")], (3, 4): [(394, "globe")], (3, 5): [(376, "inks")]}}
TALL = {
    "size": (144, 256), "fl": 226, "wins": [(58, 40, 86, 150)],
    "bays": [(0, 52), (92, 143)], "rows": list(range(26, 207, 20)), "view": (72, 126),
    "orb": {"dawn": (-9, -30), "day": (-6, -58), "dusk": (-9, -24), "night": (-6, -54)},
    "candles": [(20, 60), (124, 80), (40, 120), (110, 160)],
    "ladder": 28, "rug": (72, 239, 54, 9), "grimoire": (72, 196), "home": (105, 139), "loop": (26, 26, 8),
    "lane": (92, 16, .05, 86), "ringed": (40, 6),
    "things": {(0, 1): [(34, "globe")], (0, 3): [(36, "crystal")], (0, 5): [(34, "fern")], (0, 7): [(32, "scrolls")], (0, 8): [(8, "skull")],
               (1, 0): [(120, "casket")], (1, 2): [(100, "scrolls")], (1, 4): [(118, "orrery")], (1, 5): [(116, "hourglass")], (1, 6): [(103, "slot"), (124, "amethyst")], (1, 8): [(104, "glyphs")], (1, 9): [(126, "inks")]}}


class Library:
    def __init__(self, tall=False):
        self.L, self.tall = (TALL if tall else WIDE), tall
        L = self.L
        self.w, self.h = L["size"]
        self.fl = L["fl"]
        self.Y, self.X = np.mgrid[0:self.h, 0:self.w].astype(float)
        self.D = np.tile(BAYER - .5, (self.h // 4 + 1, self.w // 4 + 1))[:self.h, :self.w][..., None]
        self.c = Cv(self.w, self.h)
        self.gems, self.spines = [], []
        self._draw(self.c)
        r = random.Random(5)
        self.motes = [(r.uniform(-1.3, 1.3), r.random(), r.random(), r.random(), r.randrange(len(L["wins"]))) for _ in range(46 * len(L["wins"]))]
        self.magic = [(r.uniform(8, self.w - 8), r.uniform(16, self.fl - 8), r.random()) for _ in range(self.w * self.h // 2100)]
        self._ready()

    # ------------------------------------------------------------ the still parts, back to front
    def _draw(self, c):
        L, fl = self.L, self.fl
        P.floor(c, fl, self.w / 2, fl - 92)
        for k, (x0, y0, x1, y1) in enumerate(L["wins"]):
            P.stone(c, x0 - 7, 0, x1 + 7, fl - 1, k + 2)
            c.box(x0 - 7, fl - 5, x1 + 7, fl - 1, P.STONE, 6, .40, "n", .3, 4, .3, .1)
        for i, (a, b) in enumerate(L["bays"]):
            P.case(c, a, b, L["rows"], fl)
            xa, xb = a + (6 if a else 2), b - (6 if b < self.w - 2 else 2)
            for j, y in enumerate(L["rows"]):
                li, gl = P.fill(c, xa, xb, y - 1, 14 if j else 13, 100 * i + j * 7 + (61 if self.tall else 3), L["things"].get((i, j), ()))
                self.gems += li; self.spines += gl
            for x in ([a] if a else []) + ([b - 4] if b < self.w - 2 else []):
                P.post(c, x, fl)
        P.cornice(c, L["bays"])
        for k, win in enumerate(L["wins"]):
            P.window(c, *win, k=k)
        self.lamps2 = []
        if self.tall:
            self._relief(c, 72, 186, 15)
            P.ladder(c, L["ladder"], 11, fl, -8)
            P.rug(c, *L["rug"])
            self.owl, self.desk = (75, 151), None
            P.lying(c, 59, 151, [(12, 3, P.RED), (10, 3, P.BLUE)], 2)
            P.basket(c, 100, 232)
        else:
            self._relief(c, 216, 121, 12)
            self.owl, self.desk = (347, 105), (66, 114)
            P.lying(c, 71, 105, [(13, 3, P.GREEN), (11, 3, P.WINE)], 2)
            P.desk(c, *self.desk, fl)
            P.basket(c, 338, 138)
            self.lamps2.append(P.tomes(c, 350, 139))
            P.ladder(c, L["ladder"], 11, fl, -8)
            P.lying(c, 112, 138, [(15, 4, P.PLUM), (13, 3, P.OCHRE), (11, 3, P.BLUE)], 4)
            P.rug(c, *L["rug"])

    def _relief(self, c, x, y, r):
        """A rune circle cut into the wall behind the grimoire."""
        for q in range(120):
            a = TAU * q / 120
            for rr, col in ((r, P.STONE[0]), (r + 1, P.STONE[5]), (r - 4, P.STONE[1])):
                xx, yy = x + math.cos(a) * rr, y + math.sin(a) * rr
                if int(yy) < self.fl - 6 and c.z[int(yy + .5), int(xx + .5)] < 5:
                    c.dots([(xx, yy)], col)

    def _ready(self):
        c = self.c
        self.glass = c.e > 1.5
        c.e[self.glass] = 1
        self.stain, self.stained = P.roundel(self.w, self.h, self.L["wins"])
        self.leads = P.leads(self.w, self.h, self.L["wins"])
        z = Image.fromarray(np.clip(c.z * 4, 0, 255).astype(np.uint8))
        near = np.asarray(z.filter(ImageFilter.GaussianBlur(3))).astype(float) / 4
        far = np.asarray(z.filter(ImageFilter.GaussianBlur(9))).astype(float) / 4
        self.ao = np.clip(1 - np.clip(near - c.z, 0, 14) * .036 - np.clip(far - c.z, 0, 20) * .012, .35, 1)
        self.ao[self.fl:] = np.clip(.60 + (self.Y[self.fl:] - self.fl) * .06, 0, 1)
        dx, dy = (self.X - self.w / 2) / (self.w / 2), (self.Y - self.h / 2) / (self.h / 2)
        self.vig = 1 - np.clip((np.sqrt(dx * dx * .8 + dy * dy * .5) - .60), 0, 1) * .40
        self.zwin = c.z.copy()
        for x0, y0, x1, y1 in self.L["wins"]:
            self.zwin[max(0, y0 - 10):y1 + 16, x0 - 8:x1 + 9] = 0
        self.beam = {k: self.beams(k) for k in LIGHT}
        self.views = {}

    def view(self, look):
        if look not in self.views:
            L = self.L
            self.views[look] = [View(look, x0, y0, x1 - x0 + 1, y1 - y0 + 1, *L["view"], L["orb"][look]) for x0, y0, x1, y1 in L["wins"]]
        return self.views[look]

    # ------------------------------------------------------------ what moves
    def flights(self, t):
        """The books on the wing: (x, y, flap, cover, how shut, way)."""
        L, out = self.L, []
        base, amp, f, gap = L["lane"]
        for k in range(-1, self.w // gap + 2):  # a line of them crossing; each comes to where the next one was
            x = (k + t) * gap - 20
            if -20 < x < self.w + 20:
                out.append((x, base + amp * math.sin(x * f + 1) + 1.5 * math.sin(TAU * (t * 2 + .1)), math.sin(TAU * t * 4), P.BLUE, 0, 1))
        hx, hy = L["home"]
        A, B, C = L["loop"]

        def at(s):
            a = TAU * s
            return hx - A * (1 - math.cos(a)), hy - B * math.sin(a) - C * (1 - math.cos(a))
        s = min(1, max(0, (t - .06) / .88))
        s = s * .55 + (s * s * (3 - 2 * s)) * .45
        x, y = at(s)
        shut = max(0, 1 - min(t - .03, .97 - t) / .07) if .03 < t < .97 else 1
        out.append((x, y, math.sin(TAU * t * 5) * (1 - min(1, shut)), P.RED, min(1, shut), 1 if at(min(1, s + .01))[0] >= x else -1))
        return out

    def dyn(self, c, t, i):
        self.flying = self.flights(t)
        for x, y, fl, r, shut, face in self.flying:
            P.flybook(c, x, y, fl, r, shut, face)
        gx, gy = self.L["grimoire"]
        gy += 2.4 * math.sin(TAU * t)
        P.grimoire(c, gx, int(math.floor(gy + .5)), t)
        self.zshade = c.z.copy()
        fl = []
        for j, (x, y) in enumerate(self.L["candles"]):
            yy = int(math.floor(y + 1.9 * math.sin(TAU * (t + j * .17)) + .5))
            P.candle(c, x, yy)
            fl.append((x, yy))
        ox, oy = self.owl
        turn = -1 if .20 < t < .42 else 1 if .62 < t < .80 else 0
        P.owl(c, ox, oy, turn, i in (4, 5, 26, 27, 44))
        if self.desk:
            x, y = self.desk
            p = (t - .04) / .78
            if 0 <= p < 1:  # writing three lines
                k = int(p * 3); q = p * 3 - k
                nx, ny = x + 12 + min(1, q / .85) * 13, y + 2 + k * 1.6 + (0 if q < .85 else -2)
                if q > .85:
                    nx = x + 25 - (q - .85) / .15 * 13
            else:  # to the ink and back
                q = (t + .18) % 1
                u = min(1, abs(q - .11) / .10)
                nx, ny = (x + 31) * (1 - u) + (x + (12 if q > .11 else 25)) * u, (y - 5) * (1 - u) + (y + 2) * u - 3 * u * (1 - u)
            for k in range(3):
                n = 13 * min(1, max(0, p * 3 - k) / .85)
                a = .9 if t < .84 else max(0, .9 - (t - .84) / .12)
                for m in range(int(n)):
                    if (m * 5 + k) % 4 and a > 0:
                        c.dots([(x + 12 + m, y + 2 + k * 1.6)], np.array((84, 124, 255)) * a + np.array((220, 200, 160)) * (1 - a), None, .8 * a)
            P.quill(c, nx, ny, .8 * math.sin(TAU * t * 12) if 0 <= p < 1 else 0)
        return fl, (gx, gy - 6)

    # ------------------------------------------------------------ light
    def beams(self, look):
        """How much of the windows' light hangs in the air, and where it lands on the floor."""
        lean = LIGHT[look][3] * (1.35 if self.tall else 1)
        X, Y, fl = self.X, self.Y, self.fl
        bot = fl + 13
        air, land = np.zeros(X.shape), np.zeros(X.shape)
        for x0, y0, x1, y1 in self.L["wins"]:
            w, h = x1 - x0 + 1, y1 - y0 + 1
            top = y0 + h * .28
            k = np.clip((Y - top) / (bot - top), 0, 1)
            for a, b in ((0, .47), (.53, 1)):
                wide = 1 + .45 * k
                mid = (x0 + x1) / 2 + lean * k
                lo, hi = mid + (a - .5) * w * wide, mid + (b - .5) * w * wide
                e = np.clip(np.minimum(X - lo, hi - X) / (2 + 3 * k), 0, 1)
                air = np.maximum(air, e * (Y > top) * np.clip((Y - top) / 24, 0, 1) * (1 - .40 * k) * np.clip((bot - Y) / 10, 0, 1))
                for p, q in ((0, .30), (.36, .64), (.70, 1)):
                    ya, yb = fl + 1 + p * 19, fl + 1 + q * 19
                    m = (x0 + x1) / 2 + lean * (1 + (Y - fl - 13) * .018)
                    ww = w * (1.40 + (Y - fl - 13) * .022)
                    ex = np.clip(np.minimum(X - m - (a - .5) * ww, m + (b - .5) * ww - X) / 2, 0, 1)
                    land = np.maximum(land, ex * np.clip(np.minimum(Y - ya, yb - Y) / 1.5 + .5, 0, 1))
        return air, land

    def rising(self, t):
        """Runes lifting off the rug and winding up round the grimoire: (x, y, which, how bright, in front)."""
        gx = self.L["grimoire"][0]
        ry0 = self.L["rug"][1] - 1
        rx, ry = self.L["ringed"]
        out = []
        for j in range(12):
            p = (t + j / 12) % 1
            a = TAU * (j * 5 % 12) / 12 + p * 1.9
            rr = rx * (1 - .35 * p)
            y = ry0 + math.sin(a) * ry * (1 - .3 * p) - p * (52 if not self.tall else 84)
            out.append((gx + math.cos(a) * rr - 1, y - 4, j * 7 % 10, min(1, p * 8) * min(1, (1 - p) * 3) * (1 if math.sin(a) > 0 else .55), math.sin(a) > 0))
        return out

    def frame(self, look, i):
        t = i / N
        amb, sun, ks, lean, kl, km = LIGHT[look]
        amb, sun = np.array(amb), np.array(sun)
        c = self.c.copy()
        for v, (x0, y0, x1, y1) in zip(self.view(look), self.L["wins"]):
            m = self.glass[y0:y1 + 1, x0:x1 + 1]
            a = v.frame(t)
            st, on = self.stain[y0:y1 + 1, x0:x1 + 1], self.stained[y0:y1 + 1, x0:x1 + 1]
            lum = (v.sky.mean(-1) / 255)[..., None]
            glow = np.clip(.46 + lum * .85, 0, 1.15)
            k = np.clip(on, 0, 1)[..., None]
            a = a * (1 - k) + (st * glow + np.array(sun) * 34 * lum) * k
            hot = on > 1  # the rune itself is never dark
            a[hot] = np.maximum(a[hot], np.array((214, 196, 140)))
            a = a * (1.22 if look == 'night' else 1) * (1 - (.20 if look == 'night' else .15) * self.leads[y0:y1 + 1, x0:x1 + 1])[..., None]
            c.a[y0:y1 + 1, x0:x1 + 1][m] = a[m]
        view_px = self.glass.copy()
        before = c.z.copy()
        flames, grim = self.dyn(c, t, i)
        view_px &= (c.z == before) & (c.e == 1)
        flames2 = self.lamps2
        X, Y = self.X, self.Y
        rx, ry, rw, rh = self.L["rug"]
        # the rug's runes turn: pictures of them sliding round its band
        for j in range(16):
            a = TAU * (j / 16 + t / 8)
            x, y = rx + math.cos(a) * rw * .77, ry + math.sin(a) * rh * .77
            for dx, dy in (((0, 0), (1, 0), (1, 1)), ((0, 0), (0, 1), (-1, 0)), ((0, 0), (1, 1), (-1, 1)), ((0, 0), (0, 1)))[(j % 2)]:
                c.dots([(x + dx, y + dy * .8)], (190, 210, 255), None, .85)
        up = np.clip(.80 - .26 * c.n[..., 1] + .10 * c.n[..., 2], 0, 1.3)[..., None]
        L = np.zeros((self.h, self.w, 3)) + amb * up * self.ao[..., None]
        shine = np.zeros_like(L)

        def lamp(*a, zmap=None, **k):
            r = lit(c, X, Y, L, *a, zmap=self.zshade if zmap is None else zmap, **k)
            if r:
                shine[r[0]] += r[1]
        air, land = self.beam[look]
        br = 1 + .05 * math.sin(TAU * t)
        for x0, y0, x1, y1 in self.L["wins"]:
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            lamp(cx + lean * .2, cy + 4, 40, sun, .90 * ks, 104, 96 if not self.tall else 128, wrap=.22, shadow=.55, zmap=self.zwin)
        L += (land * 1.15 * ks * br * np.where(Y >= self.fl, 1, 0))[..., None] * sun
        L += (air * .34 * ks * br)[..., None] * sun
        for j, (kx, ky) in enumerate(flames + flames2):
            f = 1 + .10 * math.sin(TAU * (t * 3 + j * .4)) + .05 * math.sin(TAU * (t * 8 + j * .7))
            small = j >= len(flames)
            lamp(kx, ky - 1, 33, WARM, (1.35 if not small else .9) * kl * f, 78 if not small else 40, 62 if not small else 32, wrap=.2, shadow=.75, steps=(1, 2, 3, 4, 6, 9, 13, 18, 25))
        gx, gy = grim
        pul = 1 + .12 * math.sin(TAU * t * 2)
        lamp(gx, gy - 4, 40, ARC, 1.05 * km * pul, 74, 52, wrap=.3, shadow=.5, steps=(2, 4, 7, 11, 16, 23))
        for x, y, col, k, r in self.gems:
            lamp(x, y, 16, np.array(col), k * km * pul, r, r * .8, wrap=.3, shadow=.4, steps=(1, 3, 6))
        q = np.clip(1 - np.sqrt(((X - rx) / (rw + 22)) ** 2 + ((Y - ry) / 20) ** 2), 0, 1)
        L += (q * .9 * km * pul)[..., None] * ARC
        e = c.e[..., None]
        rgb = c.a * L * (1 - e) + c.a * e * np.where(view_px[..., None], 1.0, 1.05) + shine * (1 - e)
        for x, y, k, b, front in self.rising(t):  # the runes in the air
            for jj, row in enumerate(P.RUNES[k]):
                for ii, ch in enumerate(row):
                    px, py = int(math.floor(x + ii + .5)), int(math.floor(y + jj + .5))
                    if ch == "#" and 0 <= px < self.w and 0 <= py < self.h and (front or c.z[py, px] < 26):
                        rgb[py, px] += (np.array((176, 204, 255)) - rgb[py, px]) * min(1, b * 1.1)
            q = np.clip(1 - np.sqrt(((X - x - 1) / 8) ** 2 + ((Y - y - 2) / 8) ** 2), 0, 1)
            rgb += (q * q * b * (62 if front else 34))[..., None] * ARC
        # bloom: what glows spills over
        src = c.a * e * np.where(view_px, .30 if look != "night" else .16, 1.0)[..., None]
        si = Image.fromarray(np.clip(src, 0, 255).astype(np.uint8))
        for r, k in ((2, .30), (7, .50)):
            rgb += np.asarray(si.filter(ImageFilter.GaussianBlur(r))).astype(float) * k * (1 - e * .8)
        for j, (x, y) in enumerate(flames + flames2):  # halos in the air
            q = np.clip(1 - np.sqrt(((X - x) / 26) ** 2 + ((Y - y + 2) / 24) ** 2), 0, 1)
            rgb += (q * q * q * 74 * (.35 + .65 * kl) * (1 if j < len(flames) else .7))[..., None] * WARM
        q = np.clip(1 - np.sqrt(((X - gx) / 58) ** 2 + ((Y - gy) / 38) ** 2), 0, 1)
        rgb += (q * q * 46 * km * pul)[..., None] * ARC
        dusty = .72 + .56 * vn(X * .045 - Y * .02, Y * .03, 6)
        a = air * dusty * ks * br * {"dawn": 84, "day": 78, "dusk": 84, "night": 58}[look]
        rgb += (a * np.where(view_px, .15, 1))[..., None] * sun
        fl = self.fl  # the boards' polish: the room, faint and upside down
        n = self.h - fl
        ys = np.clip(fl - 1 - np.floor(np.arange(n) * 3.2).astype(int), 0, self.h - 1)
        on_rug = (((X[fl:] - rx) / rw) ** 2 + ((Y[fl:] - ry) / rh) ** 2 < 1.05) | (c.z[fl:] > (Y[fl:] - fl) * 2.4 + .5)
        rgb[fl:] += rgb[ys] * (.20 * (1 - np.arange(n) / n * .5))[:, None, None] * np.where(on_rug, .1, 1)[..., None]
        rgb *= self.vig[..., None]
        rgb = np.clip(rgb, 0, 255)
        rgb = rgb + (rgb.mean(-1, keepdims=True) - rgb) * -.10
        out = Image.fromarray((np.clip(np.floor(np.clip(rgb, 0, 255) / 255 * LEVELS + self.D * np.clip(.30 + rgb.max(-1, keepdims=True) / 80, 0, 1) + .5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8))
        self.post(out, look, t, air, flames + flames2, c)
        return feather(out)

    def flame(self, d, x, y, t, ph):
        f, b = math.sin(TAU * (t * 3 + ph)), math.sin(TAU * (t * 8 + ph))
        o = 1 if f > .6 else -1 if f < -.75 else 0
        d.line((x, y, x, y - 3), fill=(255, 246, 204))
        d.point([(x - 1, y - 1), (x + 1, y - 1), (x - 1, y - 2)], fill=(255, 196, 92))
        d.point([(x + 1, y - 2)], fill=(255, 170, 70))
        d.point((x, y), fill=(255, 214, 130))
        d.point((x + (o if b > 0 else 0), y - 4), fill=(255, 214, 112))
        if f > -.3:
            d.point((x + o, y - 5), fill=(255, 150, 58))

    def post(self, out, look, t, air, flames, c):
        d = ImageDraw.Draw(out)
        sun = np.array(LIGHT[look][1]) * 255
        lean, bot = LIGHT[look][3] * (1.35 if self.tall else 1), self.fl + 10
        for u, v, ph, s, k in self.motes:  # dust turning over in the beams
            x0, y0, x1, y1 = self.L["wins"][k]
            top = y0 + (y1 - y0) * .5
            y = top + ((v + t * (1 if s < .5 else -1)) % 1) * (bot - top)
            q = (y - y0) / (bot - y0)
            x = (x0 + x1) / 2 + lean * q + u * (x1 - x0) * .5 * (1 + .4 * q) + 4 * math.sin(TAU * (t + ph))
            if 0 <= x < self.w and 0 <= y < self.h and air[int(y), int(x)] > .25 and not self.glass[int(y), int(x)]:
                tw = .5 + .5 * math.sin(TAU * (t * 2 + ph))
                if tw > .4:
                    d.point((x, y), fill=tuple(int(min(255, a * (.60 + .34 * tw) + 20 * tw)) for a in sun))
        for j, (x, y) in enumerate(flames):
            self.flame(d, x, y, t, j * .4)
        for (x, y), ph in self.spines:  # the marked spines catch
            q = math.sin(TAU * (t * 2 + ph))
            if q > .82 and c.z[y, x] < 20:
                d.point((x, y), fill=(255, 255, 255)); d.point([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], fill=(190, 210, 255))
        for x, y, ph in self.magic:  # motes of magic adrift
            b = math.sin(TAU * (t * 2 + ph))
            if b > 0:
                mx, my = x + 4 * math.sin(TAU * (t + ph)), y - 3 * math.sin(TAU * (t * 2 + ph))
                d.point((mx, my), fill=(214, 226, 255) if b > .6 else (120, 142, 226))
        for n, (x, y, fl, r, shut, face) in enumerate(self.flying):  # sparks off the flying books
            if shut:
                continue
            for k in range(1, 6):
                p = (t * 6 + k * .37) % 1
                xx, yy = x - face * (8 + k * 3.2), y + 5 + 3 * math.sin(k * 2.1 + n) + p * 3
                if p < .7 and 0 <= xx < self.w and 0 <= yy < self.h:
                    d.point((xx, yy), fill=(226, 234, 255) if k < 3 else (124, 146, 230))


def frames(look, tall=False):
    lib = Library(tall)
    return [lib.frame(look, i) for i in range(N)]
