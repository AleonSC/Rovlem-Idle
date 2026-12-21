"""Mockup: Arcana's sanctum redrawn in full, more detailed and fancy, in "living light" (like Fletching's workshop):
drawn unlit, lit per pixel by its own lights, ordered-dithered per channel (11 levels), as one 4 s loop, wide (432x150)
and tall for portrait (144x256).

The room: dressed violet stone between carved columns; a great rose window high in the middle pours a pillar of light
down onto a rune circle in the flagstones; tall lancet windows of stained glass throw coloured moonlight across the
floor; a floor-to-ceiling bookcase with a ladder; a lectern with an open grimoire and a candelabra; shelves of potions;
a scrying basin; a great crystal on a pedestal; a brazier of violet fire.

What moves: the rune circle turns and glows, its runes pulsing; an orrery floats over it, rings tilting and planets
circling a glowing core; glyph stones orbit the pillar; motes and sparks spiral up the light; floating candles bob;
the candelabra and floating candles flicker; a page of the grimoire turns; the crystal pulses and sparkles; violet
flames dance in the brazier with smoke curling up; the basin ripples; stars twinkle through the windows.

Run: python3 mockups/arcana-living/make.py   (Pillow + numpy)
"""

import base64
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))
from art.backdrop_kit import finish  # noqa: E402
from art.backdrop_styles import BAYER  # noqa: E402
from art.core import hexc  # noqa: E402

N, FPS = 48, 12
TAU = math.tau
LEVELS = 11
OUT = os.path.dirname(os.path.abspath(__file__))
VIOLET, VIOLET_LT, RUNE = "#a98be8", "#d6c4ff", "#cdb6ff"
PILLAR = np.array((0.75, 0.6, 1.0))
CANDLE = np.array((1.0, 0.72, 0.42))
MOON = np.array((0.55, 0.62, 1.0))
CRYSTAL = np.array((0.45, 0.9, 1.0))
FIRE = np.array((0.8, 0.45, 1.0))

WIDE = dict(
    size=(432, 150), floor=124, cx=216, rose=(216, 26, 19), columns=(136, 290), col_w=12,
    windows=[(82, 18, 112, 86), (318, 18, 348, 86)], bookcase=(8, 70, 16), ladder=(54, 30),
    lectern=(98, 124), candelabra=(122, 124), shelves=(360, 424, (48, 72)), basin=(378, 124), crystal=(410, 124),
    brazier=(160, 124), circle=(216, 136, 70, 11), orrery=(216, 66, 26), orbit=(216, 92, 54, 10),
    floating=[(40, 12), (176, 30), (258, 34), (370, 14), (96, 6)])
TALL = dict(
    size=(144, 256), floor=226, cx=72, rose=(72, 34, 18), columns=(), col_w=10,
    windows=[(104, 70, 130, 150)], bookcase=(4, 44, 80), ladder=(34, 96),
    lectern=(22, 226), candelabra=(46, 226), shelves=(98, 140, (170, 194)), basin=(118, 226), crystal=None,
    brazier=None, circle=(72, 238, 52, 9), orrery=(72, 150, 22), orbit=(72, 176, 40, 8),
    floating=[(20, 60), (122, 44), (54, 104), (92, 20)])


def c(h):
    return hexc(h)[:3]


class Sanctum:
    def __init__(self, lay):
        self.L = lay
        self.w, self.h = lay["size"]
        self.yy, self.xx = np.mgrid[0:self.h, 0:self.w].astype(np.float64)
        self.D = np.tile(BAYER - 0.5, (self.h // 4 + 1, self.w // 4 + 1))[:self.h, :self.w][..., None]
        self.rng = random.Random("arcana-living")
        self.base = Image.new("RGB", (self.w, self.h))
        self.glass = Image.new("L", (self.w, self.h))  # what glows by itself (windows' glass)
        self._draw()
        self.glass_a = np.asarray(self.glass).astype(np.float64)[..., None] / 255.0

    # ------------------------------------------------------------ the still room
    def _draw(self):
        L, d, r, w, h = self.L, ImageDraw.Draw(self.base), self.rng, self.w, self.h
        fl = L["floor"]
        for y in range(0, fl, 7):  # dressed stone, courses offset, each block a little different, chisel marks
            off = (y // 7) % 2 * 9
            for x in range(-off, w, 18):
                col = r.choice(["#3a3050", "#362c4a", "#3e3456", "#342a46"])
                d.rectangle([x, y, x + 17, y + 6], fill=c(col))
                d.line([x, y, x + 17, y], fill=c("#4a3e64"))
                d.line([x + 17, y, x + 17, y + 6], fill=c("#221c30"))
                if r.random() < 0.25:
                    d.point((x + r.randint(3, 14), y + r.randint(2, 4)), fill=c("#2a2238"))
        d.rectangle([0, 0, w, 5], fill=c("#241c32"))  # the vault's shadow
        rx, ry, rr = L["rose"]  # the rose window: tracery round a bright centre
        d.ellipse([rx - rr - 3, ry - rr - 3, rx + rr + 3, ry + rr + 3], fill=c("#5a4a70"))
        d.ellipse([rx - rr, ry - rr, rx + rr, ry + rr], fill=c("#1a2048"))
        self.glass_ellipse(rx, ry, rr)
        cols = ["#6a4ad8", "#3a7ad8", "#c85ab0", "#4ac0c8"]
        for k in range(12):
            a0 = TAU * k / 12
            pts = [(rx, ry)] + [(rx + rr * math.cos(a0 + a), ry + rr * math.sin(a0 + a)) for a in (0, TAU / 24, TAU / 12)]
            d.polygon(pts, fill=c(cols[k % 4]))
        for k in range(12):
            a = TAU * k / 12
            d.line([rx, ry, rx + rr * math.cos(a), ry + rr * math.sin(a)], fill=c("#2a2030"))
        d.ellipse([rx - rr // 2, ry - rr // 2, rx + rr // 2, ry + rr // 2], outline=c("#2a2030"))
        d.ellipse([rx - 4, ry - 4, rx + 4, ry + 4], fill=c("#f0e8ff"))
        d.ellipse([rx - rr - 3, ry - rr - 3, rx + rr + 3, ry + rr + 3], outline=c("#7a6a90"))
        for x0, y0, x1, y1 in L["windows"]:  # lancets of stained glass
            d.rectangle([x0 - 3, y0 + (x1 - x0) // 2 - 3, x1 + 3, y1 + 3], fill=c("#5a4a70"))
            d.pieslice([x0 - 3, y0 - 3, x1 + 3, y0 + (x1 - x0) + 3], 180, 360, fill=c("#5a4a70"))
            m = Image.new("L", (w, h))
            md = ImageDraw.Draw(m)
            md.rectangle([x0, y0 + (x1 - x0) // 2, x1, y1], fill=255)
            md.pieslice([x0, y0, x1, y0 + (x1 - x0)], 180, 360, fill=255)
            sky = Image.new("RGB", (w, h))
            sd = ImageDraw.Draw(sky)
            for y in range(y0, y1 + 1):
                k = (y - y0) / (y1 - y0)
                sd.line([x0, y, x1, y], fill=(int(24 + 20 * k), int(26 + 22 * k), int(70 + 30 * k)))
            panes = ["#5a3ab0", "#2a5ab0", "#8a3a8a", "#2a8a9a", "#3a4ac0"]
            for py in range(y0 + 6, y1, 9):  # coloured panes at the edges, clear in the middle for the stars
                for px, pw in ((x0, 5), (x1 - 4, 5)):
                    sd.rectangle([px, py, px + pw - 1, py + 7], fill=c(r.choice(panes)))
            for k in range(3):
                sd.ellipse([(x0 + x1) // 2 - 4, y0 + 4 + k * 0, (x0 + x1) // 2 + 4, y0 + 12], fill=c("#b080e0"))
            self.base.paste(sky, (0, 0), m)
            self.glass.paste(170, (0, 0), m)
            d.line([(x0 + x1) // 2, y0 + 12, (x0 + x1) // 2, y1], fill=c("#2a2030"))
            for yy in range(y0 + 12, y1, 13):
                d.line([x0, yy, x1, yy], fill=c("#2a2030"))
            d.rectangle([x0 - 4, y1 + 1, x1 + 4, y1 + 4], fill=c("#6a5a80"))  # the sill
        for cx_ in L["columns"]:  # carved columns with capitals and bases
            cw = L["col_w"]
            d.rectangle([cx_, 10, cx_ + cw, fl], fill=c("#5e5276"))
            for k in range(1, cw, 3):
                d.line([cx_ + k, 14, cx_ + k, fl - 6], fill=c("#4a3e60"))
            d.line([cx_, 10, cx_, fl], fill=c("#7a6e92"))
            d.rectangle([cx_ - 3, 6, cx_ + cw + 3, 12], fill=c("#5a4e70"))
            d.rectangle([cx_ - 4, 4, cx_ + cw + 4, 6], fill=c("#6a5e80"))
            d.rectangle([cx_ - 3, fl - 6, cx_ + cw + 3, fl], fill=c("#5a4e70"))
            d.point((cx_ + cw // 2, 9), fill=c(VIOLET_LT))
        bx0, bx1, by0 = L["bookcase"]  # the bookcase, floor to ceiling
        d.rectangle([bx0, by0, bx1, fl], fill=c("#3a2414"))
        d.rectangle([bx0 + 2, by0 + 2, bx1 - 2, fl], fill=c("#1e140c"))
        books = ["#7a2a2a", "#2a3e7a", "#3e6a2e", "#7a6a2a", "#5e2e7a", "#8a4a2a", "#2a6a6a"]
        for sy in range(by0 + 18, fl, 18):
            x = bx0 + 3
            while x < bx1 - 5:
                if r.random() < 0.08:  # a skull, a jar or a little crystal between the books
                    kind = r.choice(("jar", "crystal"))
                    if kind == "jar":
                        d.rectangle([x, sy - 7, x + 4, sy - 1], fill=c("#5a8a6a"))
                        d.rectangle([x + 1, sy - 9, x + 3, sy - 8], fill=c("#8a6a4a"))
                    else:
                        d.polygon([(x, sy - 1), (x + 2, sy - 9), (x + 4, sy - 1)], fill=c("#9ad8f0"))
                    x += 6
                    continue
                bw, bh = r.choice((2, 3, 3, 4)), r.randint(10, 15)
                col = c(r.choice(books))
                if r.random() < 0.15:  # leaning
                    d.polygon([(x, sy - 1), (x + bw, sy - 1), (x + bw + 3, sy - bh), (x + 3, sy - bh)], fill=col)
                    x += bw + 4
                    continue
                d.rectangle([x, sy - bh, x + bw, sy - 1], fill=col)
                d.point((x + bw // 2, sy - bh + 2), fill=c("#d8b860"))
                x += bw + 1
            d.rectangle([bx0 + 2, sy, bx1 - 2, sy + 2], fill=c("#4a2e18"))
        d.rectangle([bx0, by0 - 3, bx1, by0], fill=c("#5a3a20"))
        lx, ltop = L["ladder"]  # the ladder leaning on it
        for k in (0, 7):
            d.line([lx + k, fl, lx + k + 6, ltop], fill=c("#6a4426"), width=2)
        for y in range(ltop + 6, fl, 7):
            q = (fl - y) / (fl - ltop)
            d.line([lx + 6 * q, y, lx + 7 + 6 * q, y], fill=c("#7a5430"))
        d.rectangle([0, fl, w, h], fill=c("#2a2236"))  # flagstones
        d.line([0, fl, w, fl], fill=c("#4a3e5c"))
        for row, y in enumerate(range(fl + 1, h, 5)):
            d.line([0, y + 4, w, y + 4], fill=c("#1e1828"))
            for x in range((row * 13) % 22, w, 22):
                d.line([x, y, x, y + 4], fill=c("#1e1828"))
        lx, ly = L["lectern"]  # the lectern and its grimoire
        d.rectangle([lx - 2, ly - 26, lx + 2, ly], fill=c("#4a2e16"))
        d.rectangle([lx - 7, ly - 2, lx + 7, ly], fill=c("#4a2e16"))
        d.polygon([(lx - 14, ly - 34), (lx + 14, ly - 34), (lx + 11, ly - 26), (lx - 11, ly - 26)], fill=c("#6a4424"))
        d.rectangle([lx - 12, ly - 39, lx - 1, ly - 34], fill=c("#e8dcc0"))
        d.rectangle([lx + 1, ly - 39, lx + 12, ly - 34], fill=c("#e0d4b4"))
        for k in range(3):
            d.line([lx - 10, ly - 38 + k * 2, lx - 3, ly - 38 + k * 2], fill=c("#8a7a6a"))
            d.line([lx + 3, ly - 38 + k * 2, lx + 10, ly - 38 + k * 2], fill=c("#8a7a6a"))
        d.line([lx + 10, ly - 44, lx + 6, ly - 37], fill=c("#f0f0f0"))  # a quill
        self.page = (lx, ly - 39)
        cx_, cy_ = L["candelabra"]  # the candelabra: three candles on a stand
        d.rectangle([cx_ - 1, cy_ - 30, cx_ + 1, cy_], fill=c("#a8802a"))
        d.rectangle([cx_ - 5, cy_ - 2, cx_ + 5, cy_], fill=c("#a8802a"))
        d.line([cx_ - 7, cy_ - 30, cx_ + 7, cy_ - 30], fill=c("#c89a3a"))
        self.candles = []
        for k in (-7, 0, 7):
            top = cy_ - 37 - (3 if k == 0 else 0)
            d.rectangle([cx_ + k - 1, top, cx_ + k + 1, cy_ - 31], fill=c("#f0e8d0"))
            self.candles.append((cx_ + k, top - 1))
        sx0, sx1, sys_ = L["shelves"]  # shelves of potions
        for sy in sys_:
            d.rectangle([sx0, sy, sx1, sy + 2], fill=c("#4a2e18"))
            d.line([sx0 + 3, sy + 3, sx0 + 6, sy + 7], fill=c("#3a2414"))
            d.line([sx1 - 3, sy + 3, sx1 - 6, sy + 7], fill=c("#3a2414"))
            x = sx0 + 3
            while x < sx1 - 6:
                col = r.choice(["#c83a5a", "#3ac87a", "#3a8ae8", "#e8c03a", "#b04ae8"])
                kind = r.random()
                if kind < 0.4:  # round flask
                    d.ellipse([x, sy - 7, x + 6, sy - 1], fill=c(col))
                    d.rectangle([x + 2, sy - 10, x + 4, sy - 7], fill=c("#a8b8c8"))
                    d.point((x + 1, sy - 6), fill=(255, 255, 255))
                    x += 8
                elif kind < 0.75:  # tall bottle
                    d.rectangle([x, sy - 9, x + 3, sy - 1], fill=c(col))
                    d.rectangle([x + 1, sy - 12, x + 2, sy - 10], fill=c("#a8b8c8"))
                    d.point((x, sy - 8), fill=(255, 255, 255))
                    x += 5
                else:  # a scroll
                    d.rectangle([x, sy - 4, x + 7, sy - 1], fill=c("#e0d0a8"))
                    d.line([x, sy - 4, x, sy - 1], fill=c("#b8a070"))
                    x += 9
        bx, by = L["basin"]  # the scrying basin
        d.rectangle([bx - 3, by - 18, bx + 3, by], fill=c("#5a5468"))
        d.rectangle([bx - 7, by - 2, bx + 7, by], fill=c("#5a5468"))
        d.ellipse([bx - 15, by - 26, bx + 15, by - 14], fill=c("#6a6480"))
        d.ellipse([bx - 12, by - 24, bx + 12, by - 18], fill=c("#2a4a80"))
        self.basin_water = (bx, by - 21)
        if L["crystal"]:
            kx, ky = L["crystal"]  # the great crystal on its pedestal
            d.rectangle([kx - 6, ky - 16, kx + 6, ky], fill=c("#5a5468"))
            d.rectangle([kx - 8, ky - 18, kx + 8, ky - 15], fill=c("#6a6480"))
            d.polygon([(kx - 6, ky - 18), (kx - 4, ky - 34), (kx, ky - 44), (kx + 4, ky - 34), (kx + 6, ky - 18)], fill=c("#6ad8f0"))
            d.polygon([(kx - 1, ky - 18), (kx, ky - 44), (kx + 4, ky - 34), (kx + 6, ky - 18)], fill=c("#3aa8d0"))
            d.polygon([(kx - 10, ky - 18), (kx - 9, ky - 27), (kx - 6, ky - 18)], fill=c("#8ae8f8"))
            d.polygon([(kx + 7, ky - 18), (kx + 10, ky - 25), (kx + 12, ky - 18)], fill=c("#3aa8d0"))
            d.line([kx - 3, ky - 36, kx - 2, ky - 24], fill=(220, 250, 255))
        if L["brazier"]:
            zx, zy = L["brazier"]  # the brazier of violet fire
            d.polygon([(zx - 10, zy - 16), (zx + 10, zy - 16), (zx + 6, zy - 8), (zx - 6, zy - 8)], fill=c("#4a4252"))
            d.line([zx - 10, zy - 16, zx + 10, zy - 16], fill=c("#7a7088"))
            for k in (-5, 5):
                d.line([zx + k, zy - 8, zx + k * 1.6, zy], fill=c("#3a3242"), width=2)
        cx_, cy_, crx, cry = L["circle"]  # the rune circle's carved rings (lit and turned per frame)
        d.ellipse([cx_ - crx - 3, cy_ - cry - 2, cx_ + crx + 3, cy_ + cry + 2], fill=c("#242030"))

    def glass_ellipse(self, x, y, r):
        ImageDraw.Draw(self.glass).ellipse([x - r, y - r, x + r, y + r], fill=200)

    # ------------------------------------------------------------ what moves
    def dyn(self, img, t):
        L, d = self.L, ImageDraw.Draw(img)
        cx_, cy_, crx, cry = L["circle"]
        d.ellipse([cx_ - crx, cy_ - cry, cx_ + crx, cy_ + cry], outline=c(VIOLET_LT), width=2)
        d.ellipse([cx_ - crx + 14, cy_ - cry + 2, cx_ + crx - 14, cy_ + cry - 2], outline=c(VIOLET))
        n = 16
        for k in range(n):  # runes turning between the rings
            a = TAU * (k / n + t * 2 / n)
            x = cx_ + (crx - 7) * math.cos(a)
            y = cy_ + (cry - 1) * math.sin(a)
            g = k % 4
            if g == 0:
                d.line([x - 1, y, x + 1, y], fill=c(RUNE))
                d.point((x, y - 1), fill=c(RUNE))
            elif g == 1:
                d.line([x, y - 1, x, y + 1], fill=c(RUNE))
            elif g == 2:
                d.point((x - 1, y), fill=c(RUNE))
                d.point((x + 1, y - 1), fill=c(RUNE))
            else:
                d.rectangle([x - 1, y - 1, x, y], fill=c(RUNE))
        pts = []  # a six-point star inside, turning the other way
        for k in range(6):
            a = TAU * (k / 6 - t / 6)
            pts.append((cx_ + (crx - 20) * math.cos(a), cy_ + (cry - 3) * math.sin(a)))
        d.polygon([pts[0], pts[2], pts[4]], outline=c(VIOLET))
        d.polygon([pts[1], pts[3], pts[5]], outline=c(VIOLET))
        ox, oy, orr = L["orrery"]  # the orrery: rings tilting round a glowing core, planets circling
        items = []
        for k, (rx_, ry_, turns, col) in enumerate(((orr, orr * 0.32, 1, "#e8c050"), (orr * 0.68, orr * 0.5, -2, "#6ab0f0"),
                                                     (orr * 0.4, orr * 0.75, 2, "#f07a5a"))):
            tilt = 0.25 * math.sin(TAU * (t + k / 3))
            ring = [(ox + rx_ * math.cos(a) * math.cos(tilt) - ry_ * math.sin(a) * math.sin(tilt),
                     oy + rx_ * math.cos(a) * math.sin(tilt) + ry_ * math.sin(a) * math.cos(tilt)) for a in [TAU * j / 40 for j in range(41)]]
            d.line(ring, fill=c("#c8a040"))
            a = TAU * (t * turns + k / 3)
            px = ox + rx_ * math.cos(a) * math.cos(tilt) - ry_ * math.sin(a) * math.sin(tilt)
            py = oy + rx_ * math.cos(a) * math.sin(tilt) + ry_ * math.sin(a) * math.cos(tilt)
            items.append((math.sin(a), px, py, col))
        for z, px, py, col in sorted(items):
            if z < 0:
                d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=c(col))
        d.ellipse([ox - 4, oy - 4, ox + 4, oy + 4], fill=c("#fff0c8"))
        for z, px, py, col in sorted(items):
            if z >= 0:
                d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=c(col))
                d.point((px - 1, py - 1), fill=(255, 255, 255))
        gx, gy, grx, gry = L["orbit"]  # glyph stones orbiting the pillar
        for k, col in enumerate(("#6ab0f0", "#ff9a40", "#8ee08a", "#dce6f0", "#f0c850")):
            a = TAU * (t + k / 5)
            x, y = gx + grx * math.cos(a), gy + gry * math.sin(a) + 2 * math.sin(TAU * (t * 2 + k / 5))
            s = 4 if math.sin(a) > 0 else 3
            d.polygon([(x, y - s - 1), (x + s, y), (x, y + s + 1), (x - s, y)], fill=c(col))
            d.point((x, y), fill=(255, 255, 255))
        for fx, fy in L["floating"]:  # floating candles bobbing
            y = fy + 2 * math.sin(TAU * (t + fx / 97))
            d.rectangle([fx - 1, y, fx + 1, y + 8], fill=c("#f0e8d0"))
            d.line([fx, y - 1, fx, y], fill=c("#2a2018"))
        lx, ly = self.page  # a page of the grimoire turning
        p = (t * 1) % 1
        if p < 0.3:
            q = p / 0.3
            x = lx + 11 * math.cos(math.pi * q)
            top = ly - 5 * math.sin(math.pi * q)
            d.polygon([(lx, ly), (lx, ly + 5), (x, top + 5), (x, top)], fill=c("#f0e6cc"))
        return d

    def lights(self, t):
        L = self.L
        xx, yy = self.xx, self.yy
        Lf = np.zeros((self.h, self.w, 3)) + np.array((0.34, 0.31, 0.5))
        cx_, cy_, crx, cry = L["circle"]
        rx, ry, rr = L["rose"]
        br = 1 + 0.12 * math.sin(TAU * t) + 0.05 * math.sin(TAU * t * 3)
        k = np.clip((yy - ry) / (cy_ - ry), 0, 1)  # the pillar: from the rose window, widening to the circle
        half = rr * 0.9 + (crx * 0.55 - rr * 0.9) * k
        p = np.clip((half - np.abs(xx - cx_)) / 8, 0, 1) * (yy > ry) * (yy < cy_ + 4)
        Lf += (p * 0.55 * br)[..., None] * PILLAR
        px, py = (xx - cx_) / (crx * 1.6), (yy - cy_) / (cry * 4.5)
        g = np.clip(1 - np.sqrt(px * px + py * py), 0, 1)
        Lf += (g * g * 0.85 * br)[..., None] * PILLAR
        ox, oy, orr = L["orrery"]
        px, py = (xx - ox) / 44, (yy - oy) / 36
        g = np.clip(1 - np.sqrt(px * px + py * py), 0, 1)
        Lf += (g * g * 0.5 * br)[..., None] * np.array((1.0, 0.9, 0.7))
        for x0, y0, x1, y1 in L["windows"]:  # moonlight through the lancets, slanting to the floor
            fl = L["floor"]
            k = np.clip((yy - y1) / (fl + 10 - y1), 0, 1.2)
            c0 = (x0 + x1) / 2 + 30 * k
            m = np.clip(((x1 - x0) / 2 + 6 * k - np.abs(xx - c0)) / 5, 0, 1) * (yy > y1) * (yy < fl + 14)
            Lf += (m * 0.3 * (1 + 0.08 * math.sin(TAU * t)))[..., None] * MOON
        warm = []
        for j, (fx, fy) in enumerate(self.candles):
            warm.append((fx, fy, 40, 0.5, j * 0.3))
        for fx, fy in L["floating"]:
            warm.append((fx, fy + 2 * math.sin(TAU * (t + fx / 97)), 26, 0.3, fx / 50))
        for fx, fy, reach, s, ph_ in warm:
            f = 1 + 0.14 * math.sin(TAU * (t * 3 + ph_)) + 0.06 * math.sin(TAU * (t * 7 + ph_))
            px, py = (xx - fx) / reach, (yy - fy) / (reach * 0.85)
            g = np.clip(1 - np.sqrt(px * px + py * py), 0, 1)
            Lf += (g * g * s * f)[..., None] * CANDLE
        if L["crystal"]:
            kx, ky = L["crystal"]
            f = 1 + 0.3 * math.sin(TAU * t * 2)
            px, py = (xx - kx) / 50, (yy - ky + 30) / 44
            g = np.clip(1 - np.sqrt(px * px + py * py), 0, 1)
            Lf += (g * g * 0.7 * f)[..., None] * CRYSTAL
        if L["brazier"]:
            zx, zy = L["brazier"]
            f = 1 + 0.18 * math.sin(TAU * t * 4) + 0.08 * math.sin(TAU * t * 9)
            px, py = (xx - zx) / 46, (yy - zy + 20) / 40
            g = np.clip(1 - np.sqrt(px * px + py * py), 0, 1)
            Lf += (g * g * 0.8 * f)[..., None] * FIRE
        bx, by = self.basin_water
        px, py = (xx - bx) / 26, (yy - by + 8) / 20
        g = np.clip(1 - np.sqrt(px * px + py * py), 0, 1)
        Lf += (g * g * 0.35 * (1 + 0.2 * math.sin(TAU * t * 2)))[..., None] * np.array((0.5, 0.75, 1.0))
        return Lf

    def post(self, out, t):
        L, d = self.L, ImageDraw.Draw(out)
        r = random.Random(3)
        for x0, y0, x1, y1 in L["windows"]:  # stars through the clear glass
            for _ in range(5):
                sx, sy, ph_ = r.randint(x0 + 6, x1 - 6), r.randint(y0 + 14, y1 - 4), r.random()
                if math.sin(TAU * (t * 2 + ph_)) > -0.3:
                    d.point((sx, sy), fill=(240, 240, 255))
        cx_, cy_, crx, cry = L["circle"]
        rx, ry, rr = L["rose"]
        for _ in range(46):  # motes and sparks spiralling up the pillar
            y0, ph_ = r.uniform(ry, cy_), r.random()
            span = cy_ - ry
            y = cy_ - ((cy_ - y0) + t * span) % span
            k = (y - ry) / span
            x = cx_ + (rr * 0.6 + crx * 0.35 * k) * math.sin(TAU * (t * 2 + ph_))
            front = math.cos(TAU * (t * 2 + ph_)) > 0
            col = (255, 250, 220) if front else (200, 170, 255)
            d.point((x, y), fill=col)
        for j, (fx, fy) in enumerate(self.candles):  # flames
            fl = math.sin(TAU * (t * 3 + j * 0.3))
            d.point((fx, fy), fill=(255, 240, 180))
            d.point((fx, fy - 1), fill=(255, 200, 90))
            if fl > -0.3:
                d.point((fx + (1 if fl > 0.6 else 0), fy - 2), fill=(255, 150, 50))
        for fx, fy in L["floating"]:
            y = fy + 2 * math.sin(TAU * (t + fx / 97))
            fl = math.sin(TAU * (t * 3 + fx / 50))
            d.point((fx, y - 2), fill=(255, 240, 180))
            d.point((fx + (1 if fl > 0.5 else 0), y - 3), fill=(255, 170, 60))
        if L["crystal"]:  # the crystal's sparkles
            kx, ky = L["crystal"]
            for j in range(6):
                a = TAU * (t + j / 6)
                b = math.sin(TAU * (t * 3 + j / 6))
                if b > 0.5:
                    x, y = kx + 12 * math.cos(a), ky - 30 + 14 * math.sin(a * 2) * 0.6
                    d.point((x, y), fill=(220, 255, 255))
                    d.point((x + 1, y), fill=(140, 220, 240))
                    d.point((x - 1, y), fill=(140, 220, 240))
                    d.point((x, y + 1), fill=(140, 220, 240))
                    d.point((x, y - 1), fill=(140, 220, 240))
        if L["brazier"]:  # violet flames and smoke
            zx, zy = L["brazier"]
            for j in range(5):
                h = 5 + 3 * math.sin(TAU * (t * 4 + j * 0.37)) + (j % 2) * 2
                x = zx - 6 + j * 3
                lean = math.sin(TAU * (t * 2 + j * 0.2))
                d.line([x, zy - 17, x + lean, zy - 17 - h], fill=(190, 110, 255))
                d.point((x + lean, zy - 18 - h), fill=(240, 200, 255))
                d.point((x, zy - 17), fill=(255, 230, 255))
            sm = Image.new("RGBA", out.size)
            sd = ImageDraw.Draw(sm)
            for j in range(6):
                p = (t + j / 6) % 1
                sx, sy = zx + 4 * math.sin(TAU * (p + t) + j), zy - 24 - p * 40
                rr_ = 1 + p * 4
                sd.ellipse([sx - rr_, sy - rr_, sx + rr_, sy + rr_], fill=(150, 120, 190, int(80 * (1 - p))))
            out.alpha_composite(sm)
            d = ImageDraw.Draw(out)
        bx, by = self.basin_water  # ripples on the basin
        for j in range(2):
            p = (t * 2 + j * 0.5) % 1
            rx_ = 2 + p * 10
            d.ellipse([bx - rx_, by - rx_ / 3.5, bx + rx_, by + rx_ / 3.5], outline=(120, 170, 230, int(255 * (1 - p))))
        for j in range(3):
            if math.sin(TAU * (t * 2 + j / 3)) > 0.6:
                d.point((bx - 6 + j * 6, by - 1), fill=(230, 240, 255))

    def frame(self, t):
        img = self.base.copy()
        self.dyn(img, t)
        alb = np.asarray(ImageEnhance.Color(ImageEnhance.Brightness(img).enhance(1.3)).enhance(1.15)).astype(np.float64)
        Lf = self.lights(t)
        rgb = alb * Lf * (1 - self.glass_a) + alb * 1.1 * self.glass_a
        x = np.clip(rgb, 0, 255) / 255 * LEVELS + self.D
        out = Image.fromarray((np.clip(np.floor(x + 0.5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8), "RGB").convert("RGBA")
        self.post(out, t)
        xx, yy = self.xx, self.yy
        e = np.clip(np.minimum(np.minimum(xx, yy), np.minimum(self.w - 1 - xx, self.h - 1 - yy)) / 18, 0, 1)
        out.putalpha(Image.fromarray(((e * e * (3 - 2 * e)) * 255).astype(np.uint8), "L"))
        return out


def flat(img, bg=(18, 16, 14, 255)):
    b = Image.new("RGBA", img.size, bg)
    b.alpha_composite(img.convert("RGBA"))
    return b.convert("RGB")


def today():
    sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))
    from art import backdrop_workshops as ws
    return finish(ws.arcana(random.Random("arcana")))


def main():
    wide, tall = Sanctum(WIDE), Sanctum(TALL)
    wf = [flat(wide.frame(i / N)) for i in range(N)]
    tf = [flat(tall.frame(i / N)) for i in range(N)]
    W, H = WIDE["size"]
    TW, TH = TALL["size"]
    pad = 8
    cmp = Image.new("RGB", (W * 2 + pad * 2, H * 4 + pad * 3), (13, 11, 9))
    cmp.paste(flat(today()).resize((W * 2, H * 2), Image.NEAREST), (pad, pad))
    cmp.paste(wf[0].resize((W * 2, H * 2), Image.NEAREST), (pad, H * 2 + pad * 2))
    cmp.save(os.path.join(OUT, "0-today-vs-new.png"))
    big = [f.resize((W * 2, H * 2), Image.NEAREST) for f in wf]
    big[0].save(os.path.join(OUT, "arcana.gif"), save_all=True, append_images=big[1:], duration=1000 // FPS, loop=0, disposal=1)
    bigt = [f.resize((TW * 2, TH * 2), Image.NEAREST) for f in tf]
    bigt[0].save(os.path.join(OUT, "arcana-tall.gif"), save_all=True, append_images=bigt[1:], duration=1000 // FPS, loop=0, disposal=1)
    wf[0].resize((W * 3, H * 3), Image.NEAREST).save(os.path.join(OUT, "arcana-closeup.png"))
    with open(os.path.join(OUT, "preview.html"), "w") as f:
        f.write('<!DOCTYPE html><html><head><meta charset="utf-8"><title>Arcana - living light</title><style>'
                'body{background:#0d0b09;color:#d8c8a8;font-family:sans-serif;margin:16px}'
                'img{image-rendering:pixelated;display:block;margin:8px 0 20px;max-width:100%}</style></head><body>'
                '<h3>Wide (2x)</h3><img src="data:image/gif;base64,' + base64.b64encode(open(os.path.join(OUT, "arcana.gif"), "rb").read()).decode()
                + '"><h3>Tall, portrait (2x)</h3><img src="data:image/gif;base64,' + base64.b64encode(open(os.path.join(OUT, "arcana-tall.gif"), "rb").read()).decode()
                + '"></body></html>')


if __name__ == "__main__":
    main()
