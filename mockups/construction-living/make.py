"""Mockup: Construction in "living light", a building site that grows with your level. The shack you learned the skill
at, in ruins at level 1, is rebuilt stage by stage behind the list until it stands as a manor at 99:

  1 ruins (charred posts, fallen beams, weeds)  ·  10 cleared, the foundation laid, stakes and string, the site camp
  20 the timber frame raised, scaffolding, a hoist  ·  35 the walls going in  ·  50 the roof timbers on
  65 a finished cottage (tiled roof, door, windows, chimney smoke, a garden)  ·  80 a new wing, a fence and a well
  99 a manor: a tower with a flag, lanterns, lit windows, flowers along the path

Each stage is drawn unlit and lit per pixel by a low golden-hour sun, ordered-dithered per channel (11 levels), as one
4 s loop, wide (432x150) and tall for portrait (144x256). Only the stage you are at would load.

What moves: clouds drift and their shadows slide over the site; grass sways; birds cross; on the site, a builder
hammers on the scaffold (dust puffs off each blow), another carries planks along, the hoist's rope swings its beam and
the camp fire smokes; once built, the chimney smokes, the flag waves, butterflies visit the flowers and the lanterns
and windows glow.

Run: python3 mockups/construction-living/make.py   (Pillow + numpy)
"""

import base64
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))
from art.backdrop_kit import finish  # noqa: E402
from art.backdrop_styles import BAYER  # noqa: E402
from art.core import hexc  # noqa: E402

N, FPS = 48, 12
TAU = math.tau
LEVELS = 11
OUT = os.path.dirname(os.path.abspath(__file__))
STAGES = [1, 10, 20, 35, 50, 65, 80, 99]  # the level each stage starts at
SUN = np.array((1.0, 0.8, 0.55))
WARM = np.array((1.0, 0.72, 0.42))
WIDE = {"size": (432, 150), "ground": 128, "cx": 222, "sun": (60, 30)}
TALL = {"size": (144, 256), "ground": 214, "cx": 76, "sun": (24, 40)}

PLASTER, TIMBER, STONE, TILE = "#e4d6b4", "#6a4426", "#8a8478", "#a8482e"


def c(h):
    return hexc(h)[:3]


def shade(col, k):
    return tuple(max(0, min(255, int(v * k))) for v in col)


class Site:
    def __init__(self, lay, stage):
        self.L, self.s = lay, stage
        self.w, self.h = lay["size"]
        self.wide = self.w > self.h
        self.yy, self.xx = np.mgrid[0:self.h, 0:self.w].astype(np.float64)
        self.D = np.tile(BAYER - 0.5, (self.h // 4 + 1, self.w // 4 + 1))[:self.h, :self.w][..., None]
        g, cx = lay["ground"], lay["cx"]
        self.x0, self.g = cx - 46, g  # the main house: x0 .. x0+64, walls 34 high, roof 26 more
        self.lights = []  # (x, y, strength) warm lights: windows, lanterns, the fire
        self._draw()

    def blob(self, x, y, rx, ry):
        px, py = (self.xx - x) / rx, (self.yy - y) / ry
        q = np.clip(1 - np.sqrt(px * px + py * py), 0, 1)
        return q * q

    # ------------------------------------------------------------------ the land

    def _land(self, d, r):
        w, h, g = self.w, self.h, self.g
        hzy = g - (34 if self.wide else 56)
        for y in range(g):  # a golden-hour sky, warm at the horizon
            k = min(1.0, y / hzy)
            k = k * k
            d.line([0, y, w, y], fill=(int(104 + 140 * k), int(146 + 64 * k), int(206 - 70 * k)))
        hz = g - (34 if self.wide else 56)
        pts = [(x, hz - 8 - 7 * math.sin(x / 31 + 1) - 3 * math.sin(x / 11)) for x in range(0, w + 1, 4)]
        d.polygon(pts + [(w, g), (0, g)], fill=c("#8aa0b4"))  # far hills, hazy
        pts = [(x, hz + 4 - 5 * math.sin(x / 23 + 2)) for x in range(0, w + 1, 4)]
        d.polygon(pts + [(w, g), (0, g)], fill=c("#6a9a56"))
        for _ in range(w // 30):  # trees on the hills
            tx = r.randint(0, w)
            ty = hz + 2 - 5 * math.sin(tx / 23 + 2)
            d.rectangle([tx - 1, ty - 4, tx + 1, ty + 2], fill=c("#4a3a2a"))
            d.ellipse([tx - 5, ty - 12, tx + 5, ty - 2], fill=c(r.choice(["#3e6e3a", "#4a7a40", "#36603a"])))
        d.rectangle([0, g, w, h], fill=c("#6a9a48"))  # the meadow
        for _ in range(w * (h - g) // 6):
            x, y = r.randint(0, w), r.randint(g, h)
            d.point((x, y), fill=c(r.choice(["#5a8a3e", "#7aaa52", "#628e42"])))
        cx = self.L["cx"]  # a cart track up to the site
        for y in range(g, h):
            k = (y - g) / max(1, h - g)
            half = 6 + 10 * k
            mid = cx - 14 + 20 * k
            d.line([mid - half, y, mid + half, y], fill=c("#a8885a") if (y + int(mid)) % 5 else c("#98784e"))
        if 1 <= self.s <= 4:  # the site's trodden earth
            d.ellipse([self.x0 - 30, g - 4, self.x0 + 110, g + 10], fill=c("#9a7a50"))
        for tx in ((14, w - 16) if self.wide else (4,)):  # big oaks framing the scene
            th = 70 if self.wide else 110
            d.rectangle([tx - 3, g - th // 2, tx + 3, g], fill=c("#4a3422"))
            d.line([tx, g - th // 2, tx + 10, g - th // 2 - 12], fill=c("#4a3422"), width=2)
            for ox, oy, rr in ((-12, -th + 18, 16), (8, -th + 14, 18), (-2, -th + 2, 16), (16, -th + 28, 12), (-18, -th + 30, 12)):
                d.ellipse([tx + ox - rr, g + oy - rr, tx + ox + rr, g + oy + rr], fill=c("#3e6a34"))
                d.ellipse([tx + ox - rr + 3, g + oy - rr + 2, tx + ox + rr - 5, g + oy + rr - 6], fill=c("#4e7e3e"))
        for _ in range(w // 8):  # flowers in the grass
            d.point((r.randint(0, w), r.randint(g + 4, h - 2)), fill=c(r.choice(["#f0e060", "#ffffff", "#e07090", "#c0a0f0"])))

    # ------------------------------------------------------------------ the house, by stage

    def _house(self, d, r):
        s, x0, g = self.s, self.x0, self.g
        x1, top = x0 + 64, g - 34
        if s == 0:  # ruins
            d.rectangle([x0, g - 4, x1, g], fill=c("#6a665e"))
            for k, (px, ph) in enumerate(((x0, 22), (x0 + 16, 9), (x0 + 40, 16), (x1, 27))):
                d.rectangle([px - 2, g - ph, px + 1, g - 4], fill=c("#3a2a1e"))
                d.point((px - 1, g - ph), fill=c("#1a1410"))
            d.rectangle([x0 + 2, g - 14, x0 + 15, g - 5], fill=c("#b8a888"))  # a stub of old wall
            d.line([x0 + 2, g - 14, x0 + 15, g - 14], fill=c("#8a7a5a"))
            d.line([x0 - 4, g - 2, x0 + 30, g - 20], fill=c("#5a3a22"), width=3)  # fallen beams
            d.line([x0 + 34, g - 1, x1 + 6, g - 12], fill=c("#4a3020"), width=3)
            d.polygon([(x1 - 20, g - 4), (x1 + 2, g - 26), (x1 + 6, g - 22), (x1 - 14, g - 4)], fill=c("#7a3a26"))  # a sagging bit of roof
            for _ in range(30):  # rubble and weeds
                x, y = r.randint(x0 - 6, x1 + 8), r.randint(g - 4, g + 2)
                d.point((x, y), fill=c(r.choice(["#8a8478", "#6a665e", "#4a7a3a", "#5a8a3a"])))
            for k in range(8):
                wx = x0 + k * 9 + r.randint(-2, 2)
                d.line([wx, g, wx + r.randint(-2, 2), g - r.randint(4, 9)], fill=c("#4a7a32"))
            self.door = None
            return
        d.rectangle([x0 - 2, g - 4, x1 + 2, g], fill=c(STONE))  # the foundation
        for x in range(x0 - 2, x1 + 2, 6):
            d.line([x, g - 4, x, g], fill=c("#6a665e"))
        d.line([x0 - 2, g - 4, x1 + 2, g - 4], fill=c("#a8a296"))
        if s == 1:  # stakes and string marking the rest
            for px in (x0 - 6, x1 + 6):
                d.line([px, g, px, g - 8], fill=c("#8a6a42"))
            d.line([x0 - 6, g - 7, x1 + 6, g - 7], fill=c("#e0d8c0"))
            return
        if s >= 3:  # walls: half at 35, whole from 50
            wt = top if s >= 4 else g - 18
            d.rectangle([x0, wt, x1, g - 4], fill=c(PLASTER))
            d.rectangle([x1 - 10, wt, x1, g - 4], fill=shade(c(PLASTER), 0.82))  # the shaded end
        for px in range(x0, x1 + 1, 16):  # the timber frame
            d.rectangle([px - 1, top, px + 1, g - 4], fill=c(TIMBER))
        d.rectangle([x0 - 1, top - 2, x1 + 1, top], fill=c(TIMBER))
        d.line([x0, top + 17, x1, top + 17], fill=c(TIMBER), width=2)
        for k in range(4):  # braces
            a = x0 + k * 16
            if k % 2 == 0:
                d.line([a + 1, g - 5, a + 15, top + 18], fill=c(TIMBER), width=2)
            else:
                d.line([a + 1, top + 16, a + 15, top + 1], fill=c(TIMBER), width=2)
        ridge = (x0 + x1) // 2, top - 26
        if s == 4:  # rafters
            for k in range(0, 33, 6):
                d.line([x0 - 4 + k, top - 1 - k * 26 // 34, x0 - 4 + k, top - 1], fill=c("#8a6040"))
            d.line([x0 - 4, top, ridge[0], ridge[1]], fill=c("#8a6040"), width=2)
            d.line([x1 + 4, top, ridge[0], ridge[1]], fill=c("#8a6040"), width=2)
            for k in range(8):
                xx = x0 - 2 + k * 9
                yy = top - (min(xx - x0 + 4, x1 + 4 - xx)) * 26 / 34
                d.line([xx, top, xx, yy], fill=c("#7a5436"))
        if s >= 5:  # the roof, door, windows, chimney
            d.rectangle([x1 - 16, top - 30, x1 - 9, top - 8], fill=c("#8a6a5a"))  # chimney
            d.rectangle([x1 - 17, top - 32, x1 - 8, top - 30], fill=c("#6a5048"))
            self.chimney = (x1 - 12, top - 33)
            d.polygon([(x0 - 5, top + 1), ridge, (x1 + 5, top + 1)], fill=c(TILE))
            for k in range(1, 7):  # tile courses
                y = top + 1 - k * 4
                half = (x1 - x0 + 10) / 2 * (1 - k * 4 / 27)
                d.line([ridge[0] - half, y, ridge[0] + half, y], fill=shade(c(TILE), 0.78))
            d.polygon([(ridge[0], ridge[1]), (x1 + 5, top + 1), (ridge[0] + 8, top + 1)], fill=shade(c(TILE), 0.8))
            dx = x0 + 26  # the door
            d.rectangle([dx, g - 22, dx + 10, g - 4], fill=c("#5a3a22"))
            d.arc([dx, g - 27, dx + 10, g - 17], 180, 360, fill=c(TIMBER), width=2)
            d.point((dx + 8, g - 13), fill=c("#e0b040"))
            self.door = (dx + 5, g - 13)
            self.wins = [(x0 + 6, top + 6, x0 + 16, top + 14), (x0 + 46, top + 6, x0 + 56, top + 14),
                         (x0 + 6, top + 22, x0 + 16, top + 28), (x0 + 46, top + 22, x0 + 56, top + 28)]
            for a, b, e, f in self.wins:
                d.rectangle([a - 1, b - 1, e + 1, f + 1], fill=c(TIMBER))
                d.rectangle([a, b, e, f], fill=c("#4a5a6a"))
                d.line([(a + e) // 2, b, (a + e) // 2, f], fill=c(TIMBER))
                d.rectangle([a - 4, b, a - 2, f], fill=c("#4a6a3a"))  # shutters
                d.rectangle([e + 2, b, e + 4, f], fill=c("#4a6a3a"))
            for k in range(5):  # a path to the door
                d.rectangle([dx + 1 - k, g + 1 + k * 3, dx + 9 + k, g + 2 + k * 3], fill=c("#b0a080"))
        if s >= 6:  # a wing to the right, lower
            wx0, wx1, wt = x1 + 2, x1 + 36, g - 24
            d.rectangle([wx0, g - 4, wx1, g], fill=c(STONE))
            d.rectangle([wx0, wt, wx1, g - 4], fill=shade(c(PLASTER), 0.95))
            d.rectangle([wx1 - 8, wt, wx1, g - 4], fill=shade(c(PLASTER), 0.8))
            for px in (wx0, wx0 + 17, wx1):
                d.rectangle([px - 1, wt, px + 1, g - 4], fill=c(TIMBER))
            d.polygon([(wx0 - 2, wt + 1), (wx0 - 2, wt - 12), (wx1 + 4, wt + 1)], fill=c(TILE))
            d.line([wx0 - 2, wt - 12, wx1 + 4, wt + 1], fill=shade(c(TILE), 0.7))
            self.wins.append((wx0 + 5, wt + 6, wx0 + 13, wt + 13))
            self.wins.append((wx0 + 22, wt + 6, wx0 + 30, wt + 13))
            for a, b, e, f in self.wins[-2:]:
                d.rectangle([a - 1, b - 1, e + 1, f + 1], fill=c(TIMBER))
                d.rectangle([a, b, e, f], fill=c("#4a5a6a"))
        if s >= 7:  # the tower and its flag
            tx0, tx1, tt = x0 - 18, x0 - 2, top - 30
            d.rectangle([tx0, g - 4, tx1, g], fill=c(STONE))
            d.rectangle([tx0, tt, tx1, g - 4], fill=c("#c8bca0"))
            d.rectangle([tx1 - 4, tt, tx1, g - 4], fill=shade(c("#c8bca0"), 0.82))
            for y in range(tt + 4, g - 4, 8):
                d.line([tx0, y, tx1, y], fill=c("#a89c80"))
            d.polygon([(tx0 - 3, tt + 1), ((tx0 + tx1) / 2, tt - 22), (tx1 + 3, tt + 1)], fill=c("#5a6a8a"))
            d.polygon([((tx0 + tx1) / 2, tt - 22), (tx1 + 3, tt + 1), ((tx0 + tx1) / 2 + 3, tt + 1)], fill=c("#465470"))
            self.pole = ((tx0 + tx1) // 2, tt - 22)
            d.line([self.pole[0], self.pole[1], self.pole[0], self.pole[1] - 12], fill=c("#4a3a2a"))
            self.wins.append((tx0 + 5, tt + 8, tx0 + 10, tt + 16))
            self.wins.append((tx0 + 5, tt + 30, tx0 + 10, tt + 38))
            for a, b, e, f in self.wins[-2:]:
                d.rectangle([a, b, e, f], fill=c("#4a5a6a"))
                d.arc([a, b - 3, e, b + 3], 180, 360, fill=c("#a89c80"))

    # ------------------------------------------------------------------ the site and the garden

    def _site(self, d, r):
        s, x0, g, w = self.s, self.x0, self.g, self.w
        x1 = x0 + 64
        self.scaffold = None
        self.hoist = None
        self.fire = None
        if 1 <= s <= 4:
            lx = x0 - 40 if self.wide else 6  # the lumber stack
            for k in range(5):
                d.rectangle([lx, g - 3 - k * 3, lx + 26, g - 1 - k * 3], fill=c(r.choice(["#c89a5c", "#dcb47c", "#b8884a"])))
                d.line([lx, g - 1 - k * 3, lx + 26, g - 1 - k * 3], fill=c("#7a5430"))
            if self.wide:  # the builders' camp: a tent and a fire
                tx = 70
                d.polygon([(tx - 16, g), (tx, g - 20), (tx + 16, g)], fill=c("#d8c8a0"))
                d.polygon([(tx, g - 20), (tx + 16, g), (tx + 4, g)], fill=c("#b8a880"))
                d.polygon([(tx - 3, g), (tx, g - 10), (tx + 3, g)], fill=c("#4a3a2a"))
                self.fire = (tx + 30, g - 1)
                d.rectangle([tx + 25, g - 1, tx + 35, g + 1], fill=c("#4a3020"))
                d.ellipse([tx + 22, g - 1, tx + 38, g + 3], outline=c("#7a7468"))
                self.lights.append((tx + 30, g - 4, 0.6))
                cxr = 370  # a cart of stone
                d.rectangle([cxr - 18, g - 12, cxr + 18, g - 6], fill=c("#7a5430"))
                for k in range(6):
                    d.ellipse([cxr - 16 + k * 6, g - 18, cxr - 10 + k * 6, g - 11], fill=c(r.choice(["#8a8478", "#9a948a", "#7a7468"])))
                for wx in (cxr - 11, cxr + 11):
                    d.ellipse([wx - 6, g - 10, wx + 6, g + 2], outline=c("#4a3020"), width=2)
                    d.point((wx, g - 4), fill=c("#4a3020"))
        if 2 <= s <= 4:  # scaffolding along the right end, the hoist beyond it
            sx = x1 + 4
            for px in (sx, sx + 10):
                d.line([px, g, px, g - 40], fill=c("#9a7448"))
            for y in (g - 12, g - 26, g - 38):
                d.rectangle([sx - 2, y, sx + 12, y + 1], fill=c("#c8a070"))
                d.line([sx, y + 12, sx + 10, y], fill=c("#8a6440"))
            self.scaffold = (sx + 5, g - 38)
            hx = x1 + 28
            d.line([hx, g, hx + 2, g - 50], fill=c("#7a5430"), width=2)  # the gin pole and its boom
            d.line([hx + 2, g - 50, hx - 16, g - 46], fill=c("#7a5430"), width=2)
            d.line([hx + 2, g - 50, hx + 10, g], fill=c("#c8c0a8"))
            self.hoist = (hx - 14, g - 46)
        if s >= 5:  # a flowerbed and a bench
            for k in range(10):
                fx = x0 + 2 + k * 3
                d.line([fx, g + 2, fx, g - 2], fill=c("#3a6a2a"))
                d.point((fx, g - 3), fill=c(r.choice(["#e05a6a", "#f0d040", "#c87ae0", "#ffffff"])))
            self.flowers = (x0 + 16, g - 4)
        if s >= 6:  # a fence and a well
            for fx in range(x1 + 40, min(w - 4, x1 + 40 + (60 if self.wide else 20)), 6):
                d.rectangle([fx, g - 7, fx + 1, g + 1], fill=c("#b8a080"))
            if self.wide:
                d.line([x1 + 40, g - 6, x1 + 100, g - 6], fill=c("#c8b090"))
                d.line([x1 + 40, g - 3, x1 + 100, g - 3], fill=c("#c8b090"))
                wx = x0 - 34
                d.ellipse([wx - 8, g - 6, wx + 8, g], fill=c("#8a8478"))
                d.rectangle([wx - 8, g - 12, wx + 8, g - 3], fill=c("#9a948a"))
                for px in (wx - 7, wx + 6):
                    d.line([px, g - 12, px, g - 24], fill=c(TIMBER))
                d.polygon([(wx - 10, g - 23), (wx, g - 30), (wx + 10, g - 23)], fill=c(TILE))
        if s >= 7:  # lanterns along the path
            for lx in (x0 + 18, x0 + 44):
                d.line([lx, g + 8, lx, g - 6], fill=c("#3a3a3a"))
                d.rectangle([lx - 2, g - 10, lx + 2, g - 6], fill=c("#f0c870"))
                self.lights.append((lx, g - 8, 0.9))

    def _draw(self):
        r = random.Random("construction-%d-%d" % (self.w, self.s))
        img = Image.new("RGBA", (self.w, self.h))
        d = ImageDraw.Draw(img)
        self._land(d, r)
        self.wins, self.chimney, self.pole, self.flowers = [], None, None, None
        self._site(d, r)
        self._house(d, r)
        if self.s >= 5:
            k = 0.35 if self.s < 7 else 0.8
            for a, b, e, f in self.wins:
                self.lights.append(((a + e) / 2, (b + f) / 2, k))
        self.base = img
        self.grass = [(x, self.g + r.randint(0, self.h - self.g), r.randint(2, 4), r.random()) for x in range(0, self.w, 2)]
        self.clouds = [(r.uniform(0, self.w), r.uniform(6, 30 if self.wide else 60), r.uniform(14, 26)) for _ in range(max(2, self.w // 110))]

    # ------------------------------------------------------------------ a frame

    def frame(self, t):
        s, g, w, h = self.s, self.g, self.w, self.h
        img = self.base.copy()
        d = ImageDraw.Draw(img)
        span = w + 80
        cl = []
        for x, y, rr in self.clouds:  # clouds drifting
            cx = (x + t * span) % span - 40
            cl.append((cx, y, rr))
            d.ellipse([cx - rr, y - 4, cx + rr, y + 4], fill=(246, 236, 222))
            d.ellipse([cx - rr * 0.5, y - 8, cx + rr * 0.4, y + 2], fill=(252, 246, 236))
        for x, y, ln, ph in self.grass:  # grass swaying in waves
            sw = 1.2 * math.sin(TAU * t - x / 40 + ph)
            d.line([x, y, x + sw, y - ln], fill=(120, 170, 80) if ph > 0.5 else (90, 140, 60))
        if self.scaffold:  # the builder hammering on the scaffold
            bx, by = self.scaffold
            d.rectangle([bx - 1, by - 7, bx + 1, by - 3], fill=c("#3a5a8a"))
            d.rectangle([bx - 1, by - 3, bx + 1, by - 1], fill=c("#4a3a2a"))
            d.ellipse([bx - 2, by - 11, bx + 2, by - 7], fill=c("#e0b890"))
            d.point((bx, by - 11), fill=c("#c8a040"))
            up = (t * 8) % 1 < 0.5
            hx, hy = (bx - 5, by - 10) if up else (bx - 5, by - 5)
            d.line([bx - 1, by - 6, hx, hy], fill=c("#e0b890"))
            d.rectangle([hx - 1, hy - 1, hx + 1, hy], fill=c("#6a6a72"))
        if self.hoist:  # the hoist's rope swinging a beam
            hx, hy = self.hoist
            a = 0.12 * math.sin(TAU * t)
            ex, ey = hx + 22 * math.sin(a), hy + 22 * math.cos(a)
            d.line([hx, hy, ex, ey], fill=c("#c8c0a8"))
            d.line([ex - 8, ey + 1, ex + 8, ey + 1], fill=c("#b8884a"), width=2)
        if 1 <= s <= 4 and self.wide:  # a builder carrying a plank across
            p = t
            x = -10 + p * (w + 20)
            if not (self.x0 - 4 < x < self.x0 + 70):
                yb = g - (1 if int(t * 32) % 2 else 0)
                d.rectangle([x - 1, yb - 7, x + 1, yb - 3], fill=c("#8a3a2a"))
                d.line([x - 1, yb - 3, x - 1 - (int(t * 32) % 2), yb], fill=c("#3a2a1e"))
                d.line([x + 1, yb - 3, x + 1 + (int(t * 32) % 2), yb], fill=c("#3a2a1e"))
                d.ellipse([x - 2, yb - 11, x + 2, yb - 7], fill=c("#e0b890"))
                d.line([x - 9, yb - 10, x + 7, yb - 12], fill=c("#dcb47c"), width=2)
        if self.pole:  # the flag waving
            px, py = self.pole
            for k in range(10):
                y = py - 12 + 0.8 * math.sin(TAU * t * 2 - k / 2)
                d.line([px + 1 + k, y, px + 1 + k, y + 5], fill=c("#c83a3a") if k % 4 else c("#e0b040"))
        alb = np.asarray(img.convert("RGB")).astype(np.float64)
        Lf = np.zeros((h, w, 3)) + np.array((0.70, 0.66, 0.76))
        sx, sy = self.L["sun"]
        Lf += (np.clip(1 - (self.yy / h) * 0.3, 0, 1) * 0.5)[..., None] * SUN
        Lf += (self.blob(sx, sy, w * 0.7, h * 1.0) * 0.45)[..., None] * SUN
        for cx, cy, rr in cl:  # cloud shadows sliding over the land below them
            sh = self.blob(cx + 30, g + (h - g) * 0.4, rr * 2.2, 26 if self.wide else 40) * (self.yy > cy + 20)
            Lf -= (sh * 0.28)[..., None] * SUN
        if s >= 2:  # the house's long evening shadow, stretching right over the grass
            top = g - (34 if s < 7 else 64) - (26 if s >= 4 else 0)
            x_a, x_b = self.x0 - (18 if s >= 7 else 0), self.x0 + (100 if s >= 6 else 66)
            ln = (g - top) * 1.3
            k = np.clip((self.xx - x_a) / max(1, x_b - x_a), 0, 1)
            under = (self.yy >= g - 1) * (self.yy <= g + 8) * (self.xx >= x_a + 10) * (self.xx <= x_b + ln)
            fade = np.clip(1 - (self.xx - x_b) / ln, 0, 1) * np.clip(1 - (self.yy - g) / 9, 0, 1)
            Lf -= (under * fade * 0.35)[..., None] * SUN
        for x, y, k in self.lights:
            fk = 1 + 0.1 * math.sin(TAU * (t * 3 + x / 37))
            Lf += (self.blob(x, y, 18, 14) * k * fk)[..., None] * WARM
        sel = np.zeros((h, w))
        sel[:g - (34 if self.wide else 56) - 14] = 0.7  # the sky lights itself
        rgb = alb * Lf * (1 - sel[..., None]) + alb * sel[..., None]
        x = np.clip(rgb, 0, 255) / 255 * LEVELS + self.D
        out = Image.fromarray((np.clip(np.floor(x + 0.5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8), "RGB").convert("RGBA")
        self.post(out, t)
        e = np.clip(np.minimum(np.minimum(self.xx, self.yy), np.minimum(w - 1 - self.xx, h - 1 - self.yy)) / 18, 0, 1)
        out.putalpha(Image.fromarray(((e * e * (3 - 2 * e)) * 255).astype(np.uint8), "L"))
        return out

    def post(self, out, t):
        s, g, w = self.s, self.g, self.w
        d = ImageDraw.Draw(out)
        if self.s >= 5:  # lit windows: warm panes
            for k, (a, b, e, f) in enumerate(self.wins):
                if self.s >= 7 or k % 2 == 0:
                    fl = 0.85 + 0.15 * math.sin(TAU * (t * 2 + k * 0.3))
                    col = (int(255 * fl), int(206 * fl), int(120 * fl))
                    d.rectangle([a, b, e, f], fill=col)
                    d.line([(a + e) // 2, b, (a + e) // 2, f], fill=(90, 60, 36))
        if self.s >= 7:
            for x, y, k in self.lights:
                if k == 0.9:
                    d.point((x, y), fill=(255, 250, 200))
        sm = Image.new("RGBA", out.size)  # smoke: the camp fire, then the chimney
        sd = ImageDraw.Draw(sm)
        src = self.chimney if self.chimney else self.fire
        if src:
            for j in range(6):
                p = (t + j / 6) % 1
                x, y = src[0] + 8 * p + 2 * math.sin(TAU * (p + t)), src[1] - p * 36
                rr = 1 + p * 4
                sd.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(220, 214, 206, int(110 * (1 - p))))
        out.alpha_composite(sm)
        d = ImageDraw.Draw(out)
        if self.fire and not self.chimney:
            fx, fy = self.fire
            for j in range(4):
                hh = 3 + 2 * math.sin(TAU * (t * 4 + j * 0.3))
                d.line([fx - 3 + j * 2, fy, fx - 3 + j * 2, fy - hh], fill=(255, 150, 50))
                d.point((fx - 3 + j * 2, fy - 1), fill=(255, 230, 140))
        if self.scaffold and (t * 8) % 1 < 0.25:  # a dust puff off each blow
            bx, by = self.scaffold
            for k in range(3):
                d.point((bx - 6 - k, by - 5 - k), fill=(230, 220, 200))
        for j in range(3):  # birds crossing
            p = (t + j / 3) % 1
            x = p * (w + 40) - 20
            y = 16 + j * 9 + 3 * math.sin(TAU * (t * 2 + j))
            flap = (int(t * 24) + j) % 2
            d.line([x - 2, y - flap, x, y], fill=(60, 50, 50))
            d.line([x, y, x + 2, y - flap], fill=(60, 50, 50))
        if self.flowers:  # butterflies at the flowers
            fx, fy = self.flowers
            for j in range(2):
                a = TAU * (t + j / 2)
                x, y = fx + 14 * math.cos(a) + j * 6, fy - 4 + 4 * math.sin(a * 2)
                up = math.sin(TAU * (t * 8 + j / 2)) > 0
                col = ((240, 200, 90), (230, 140, 200))[j]
                d.point((x - 1, y - up), fill=col)
                d.point((x + 1, y - up), fill=col)


def flat(img, bg=(18, 16, 14, 255)):
    b = Image.new("RGBA", img.size, bg)
    b.alpha_composite(img.convert("RGBA"))
    return b.convert("RGB")


def gif(frames, scale, name):
    big = [f.resize((f.width * scale, f.height * scale), Image.NEAREST) for f in frames]
    big[0].save(os.path.join(OUT, name), save_all=True, append_images=big[1:], duration=1000 // FPS, loop=0, disposal=1)


def main():
    from art import backdrop_workshops as ws
    W, H = WIDE["size"]
    pad = 8
    sheet = Image.new("RGB", (W * 2 + pad * 2, (H + pad) * 9 + pad), (13, 11, 9))
    sheet.paste(flat(finish(ws.construction(random.Random("construction")))), (pad, pad))
    tsheet = Image.new("RGB", ((144 + pad) * 8 + pad, 256 + pad * 2), (13, 11, 9))
    grow = []
    for k in range(len(STAGES)):
        wf = [flat(Site(WIDE, k).frame(i / N)) for i in range(N)] if k in (0, 2, 5, 7) else None
        site = Site(WIDE, k)
        f0 = flat(site.frame(0.1))
        x, y = pad + (k % 2) * (W + pad), pad + (H + pad) * (1 + k // 2)
        sheet.paste(f0, (x, y))
        ImageDraw.Draw(sheet).text((x + 22, y + 18), "Lv %d" % STAGES[k], fill=(255, 255, 255))
        tsheet.paste(flat(Site(TALL, k).frame(0.1)), (pad + (144 + pad) * k, pad))
        grow += [f0] * 6
        if wf:
            gif(wf, 2, "construction-lv%02d.gif" % STAGES[k])
    sheet = sheet.crop((0, 0, sheet.width, pad + (H + pad) * 5))
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(os.path.join(OUT, "0-today-then-stages.png"))
    tsheet.resize((tsheet.width * 2, tsheet.height * 2), Image.NEAREST).save(os.path.join(OUT, "1-tall-stages.png"))
    gif(grow, 2, "construction-growing.gif")
    gif([flat(Site(TALL, 7).frame(i / N)) for i in range(N)], 2, "construction-lv99-tall.gif")

    def b64(n):
        return base64.b64encode(open(os.path.join(OUT, n), "rb").read()).decode()
    html = ['<!DOCTYPE html><html><head><meta charset="utf-8"><title>Construction - living light</title><style>'
            'body{background:#0d0b09;color:#d8c8a8;font-family:sans-serif;margin:16px}'
            'img{image-rendering:pixelated;margin:8px 8px 20px 0;max-width:100%}</style></head><body>'
            '<h3>Every stage, level 1 to 99 (2x)</h3><img src="data:image/gif;base64,' + b64("construction-growing.gif") + '">']
    for lv in (1, 20, 65, 99):
        html.append('<h3>Level %d (2x)</h3><img src="data:image/gif;base64,%s">' % (lv, b64("construction-lv%02d.gif" % lv)))
    html.append('<h3>Portrait, level 99 (2x)</h3><img src="data:image/gif;base64,' + b64("construction-lv99-tall.gif") + '">')
    with open(os.path.join(OUT, "preview.html"), "w") as f:
        f.write("".join(html) + "</body></html>")


if __name__ == "__main__":
    main()
