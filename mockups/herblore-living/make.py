"""Mockup: Herblore's apothecary cellar redrawn in full and fancy, in "living light": drawn unlit, lit per pixel by its
own lights (the cauldron's glow, the fire under it, candles, the moon through a barred window, glowing potions),
ordered-dithered per channel (11 levels), as 4 s loops, wide (432x150) and tall for portrait (144x256).

Two loops of the same room:
- idle (no recipe being brewed): the cauldron bubbles green over its fire: bubbles swell and pop, steam curls up, the
  fire flickers, herbs sway on the beam, potions on the shelves pulse softly, the alembic drips, dust drifts in the
  moonbeam, the toad on the hearth blinks.
- brew (a recipe being brewed): the same room, but the brew comes alive: the liquid swirls in a spiral shifting from
  green to violet to gold, a ring of runes turns round the cauldron, sparkles spiral up in a helix, a herb falls in with
  a splash, a glowing vapour rises and the whole room takes the brew's changing colour.

Run: python3 mockups/herblore-living/make.py   (Pillow + numpy)
"""

import base64
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))
from art.backdrop_kit import finish  # noqa: E402
from art.backdrop_styles import BAYER  # noqa: E402
from art.core import hexc  # noqa: E402

N, FPS = 48, 12
TAU = math.tau
LEVELS = 11
OUT = os.path.dirname(os.path.abspath(__file__))
FIRE = np.array((1.0, 0.62, 0.32))
CANDLE = np.array((1.0, 0.74, 0.46))
MOON = np.array((0.55, 0.65, 1.0))
GREEN = (90, 230, 120)
BREW = [(90, 230, 120), (180, 110, 255), (255, 200, 80)]  # green -> violet -> gold, round

WIDE = {"size": (432, 150), "floor": 124, "pot": (216, 120, 30), "hood": True,
        "shelves": [(10, 96, (44, 72, 100)), (336, 422, (44, 72, 100))],
        "window": (128, 18, 150, 40), "table": (262, 330, 104), "candles": [(108, 96), (318, 92), (176, 58), (256, 58)],
        "beam": 10, "herbs": range(14, 432, 20), "toad": (172, 122), "plants": [(118, 124), (300, 124)]}
TALL = {"size": (144, 256), "floor": 214, "pot": (72, 208, 30), "hood": True,
        "shelves": [(4, 34, (70, 100, 130, 160)), (110, 140, (70, 100, 130, 160))],
        "window": (60, 26, 84, 50), "table": None, "candles": [(46, 120), (98, 120)],
        "beam": 12, "herbs": range(10, 144, 18), "toad": (30, 212), "plants": [(120, 214)]}


def c(h):
    return hexc(h)[:3]


def lerp(a, b, k):
    return tuple(a[i] + (b[i] - a[i]) * k for i in range(3))


def brew_col(t):
    """The brew's colour, round the cycle once per loop."""
    p = (t % 1) * 3
    i = int(p)
    k = p - i
    k = k * k * (3 - 2 * k)
    return tuple(int(v) for v in lerp(BREW[i % 3], BREW[(i + 1) % 3], k))


class Cellar:
    def __init__(self, lay):
        self.L = lay
        self.w, self.h = lay["size"]
        self.yy, self.xx = np.mgrid[0:self.h, 0:self.w].astype(np.float64)
        self.D = np.tile(BAYER - 0.5, (self.h // 4 + 1, self.w // 4 + 1))[:self.h, :self.w][..., None]
        self.jars = []
        self.self_lit = np.zeros((self.h, self.w))
        self._draw()

    def blob(self, x, y, rx, ry):
        px, py = (self.xx - x) / rx, (self.yy - y) / ry
        g = np.clip(1 - np.sqrt(px * px + py * py), 0, 1)
        return g * g

    def _draw(self):
        L, w, h = self.L, self.w, self.h
        fl = L["floor"]
        r = random.Random("herblore-" + str(w))
        img = Image.new("RGBA", (w, h))
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, w, fl], fill=c("#1c181c"))  # stone blocks, mossy low down
        for row, y in enumerate(range(0, fl, 8)):
            off = (row % 2) * 9
            for x in range(-off, w, 18):
                col = r.choice(["#3a3438", "#36303a", "#3e383c", "#332e34"])
                if y > fl - 30 and r.random() < 0.35:
                    col = r.choice(["#34402e", "#2e3a2c"])
                d.rectangle([x, y, x + 17, y + 6], fill=c(col))
                d.line([x, y, x + 17, y], fill=c("#4a4448"))
                d.line([x + 17, y, x + 17, y + 6], fill=c("#201c20"))
                if r.random() < 0.2:
                    d.point((x + r.randint(3, 14), y + r.randint(2, 4)), fill=c("#2a262a"))
        for _ in range(w // 18):  # ivy creeping from the corners
            x = r.choice([r.randint(0, 30), r.randint(w - 30, w)])
            y = r.randint(fl - 60, fl - 4)
            for k in range(6):
                d.point((x + r.randint(-3, 3), y - k * 3), fill=c(r.choice(["#3a6a32", "#4a7a3a", "#2e5a2a"])))
        x0, y0, x1, y1 = L["window"]  # a barred window high up, moonlight
        d.rectangle([x0 - 3, y0 - 3, x1 + 3, y1 + 3], fill=c("#4a4448"))
        d.rectangle([x0, y0, x1, y1], fill=c("#1e2a50"))
        for k in range(4):
            d.point((x0 + 3 + k * 5, y0 + 3 + (k * 7) % 12), fill=c("#d0d8ff"))
        d.ellipse([x1 - 8, y0 + 2, x1 - 2, y0 + 8], fill=c("#f0f0e0"))
        for bx in range(x0 + 5, x1, 6):
            d.line([bx, y0, bx, y1], fill=c("#2a2a30"))
        d.line([x0, (y0 + y1) // 2, x1, (y0 + y1) // 2], fill=c("#2a2a30"))
        self.self_lit[y0:y1 + 1, x0:x1 + 1] = 0.85
        by = L["beam"]  # the beam
        d.rectangle([0, by - 4, w, by], fill=c("#4a3020"))
        d.line([0, by, w, by], fill=c("#24160c"))
        d.line([0, by - 4, w, by - 4], fill=c("#6a4a30"))
        jar_cols = ["#e04a6a", "#4ec0e0", "#7ad04c", "#f0b03a", "#b07ae2", "#5ae2b0", "#c8e2ff"]
        for sx0, sx1, ys in L["shelves"]:  # shelves of jars and bottles, some glowing
            d.rectangle([sx0, ys[0] - 26, sx1, ys[-1] + 3], fill=c("#24160c"))
            d.rectangle([sx0 - 2, ys[0] - 28, sx0, ys[-1] + 3], fill=c("#4a3020"))
            d.rectangle([sx1, ys[0] - 28, sx1 + 2, ys[-1] + 3], fill=c("#4a3020"))
            for sy in ys:
                x = sx0 + 3
                while x < sx1 - 6:
                    kind = r.random()
                    col = r.choice(jar_cols)
                    if kind < 0.45:  # a round flask
                        rr = r.choice((3, 4))
                        d.rectangle([x + rr - 1, sy - rr * 2 - 5, x + rr, sy - rr * 2], fill=c("#8a9aa2"))
                        d.ellipse([x, sy - rr * 2 - 1, x + rr * 2, sy - 1], fill=c("#6a7a82"))
                        d.ellipse([x + 1, sy - rr * 2 + 1, x + rr * 2 - 1, sy - 1], fill=c(col))
                        d.point((x + 1, sy - rr * 2), fill=c("#e8f4ff"))
                        cx_, cy_, ww = x + rr, sy - rr, rr * 2
                    elif kind < 0.8:  # a jar with a cork
                        ww, hh = r.choice((5, 6, 7)), r.choice((8, 10, 12))
                        d.rectangle([x, sy - hh, x + ww, sy - 1], fill=c("#6a7a82"))
                        d.rectangle([x + 1, sy - hh + 3, x + ww - 1, sy - 1], fill=c(col))
                        d.rectangle([x + 1, sy - hh - 2, x + ww - 1, sy - hh], fill=c("#8a6a42"))
                        d.point((x + 1, sy - hh + 1), fill=c("#e8f4ff"))
                        cx_, cy_ = x + ww / 2, sy - hh / 2
                    else:  # a tall bottle
                        ww = 4
                        d.rectangle([x, sy - 10, x + 4, sy - 1], fill=c(col))
                        d.rectangle([x + 1, sy - 14, x + 3, sy - 10], fill=c("#6a7a82"))
                        cx_, cy_ = x + 2, sy - 5
                    if r.random() < 0.3:
                        self.jars.append((cx_, cy_, np.array(c(col)) / 255.0, r.random()))
                    x += ww + r.choice((2, 3, 4)) + 1
                d.rectangle([sx0, sy, sx1, sy + 2], fill=c("#6a4a30"))
                d.line([sx0, sy + 3, sx1, sy + 3], fill=c("#1a100a"))
        cx, base, rx = L["pot"]
        if L["hood"]:  # a stone hearth arch and hood behind the cauldron
            hw = rx + 22
            d.rectangle([cx - hw, fl - 66, cx + hw, fl], fill=c("#5a5054"))
            d.pieslice([cx - hw, fl - 96, cx + hw, fl - 36], 180, 360, fill=c("#5a5054"))
            d.rectangle([cx - hw + 6, fl - 60, cx + hw - 6, fl], fill=c("#3a2c2a"))
            d.pieslice([cx - hw + 6, fl - 88, cx + hw - 6, fl - 32], 180, 360, fill=c("#3a2c2a"))
            for yy in range(fl - 80, fl, 7):  # soot-dark firebricks inside
                for xx in range(cx - hw + 8 + (yy // 7 % 2) * 5, cx + hw - 8, 10):
                    d.line([xx, yy, xx + 8, yy], fill=c("#2a1e1e"))
            for k in range(9):  # voussoirs
                a = math.pi + math.pi * (k + 0.5) / 9
                ax, ay = cx + (hw - 3) * math.cos(a), fl - 66 + 30 * math.sin(a)
                d.rectangle([ax - 2, ay - 2, ax + 2, ay + 2], fill=c("#6a6064"))
            d.rectangle([cx - 3, fl - 98, cx + 3, fl - 92], fill=c("#6a5a40"))  # a keystone with a leaf
            d.point((cx, fl - 95), fill=c("#7ad04c"))
        if L["table"]:  # the worktable: mortar, an open herbal, the alembic
            tx0, tx1, top = L["table"]
            d.rectangle([tx0, top, tx1, top + 4], fill=c("#7a5232"))
            d.line([tx0, top, tx1, top], fill=c("#a07048"))
            for lx in (tx0 + 3, tx1 - 6):
                d.rectangle([lx, top + 5, lx + 3, fl + 4], fill=c("#4a2e18"))
            d.pieslice([tx0 + 4, top - 10, tx0 + 20, top + 6], 180, 360, fill=c("#8a847c"))
            d.line([tx0 + 14, top - 14, tx0 + 10, top - 4], fill=c("#b8b0a4"), width=3)
            bx = tx0 + 26  # the book
            d.polygon([(bx, top), (bx + 12, top - 3), (bx + 24, top), (bx + 12, top + 1)], fill=c("#e8dcc0"))
            d.line([bx + 12, top - 3, bx + 12, top + 1], fill=c("#8a7a5a"))
            for k in range(3):
                d.line([bx + 3, top - 1 - k, bx + 9, top - 2 - k], fill=c("#8a7a6a"))
            d.point((bx + 17, top - 2), fill=c("#3a7a32"))
            ax = tx1 - 14  # alembic: a bulb over a burner, a tube to a flask
            d.ellipse([ax - 7, top - 18, ax + 7, top - 4], fill=c("#6a7a82"))
            d.ellipse([ax - 6, top - 13, ax + 6, top - 5], fill=c("#b07ae2"))
            d.rectangle([ax - 1, top - 26, ax + 1, top - 17], fill=c("#8a9aa2"))
            d.line([ax, top - 26, ax - 22, top - 14], fill=c("#8a9aa2"), width=2)
            d.ellipse([ax - 28, top - 12, ax - 18, top - 1], fill=c("#6a7a82"))
            d.ellipse([ax - 27, top - 8, ax - 19, top - 1], fill=c("#e04a6a"))
            d.rectangle([ax - 3, top - 4, ax + 3, top - 1], fill=c("#4a4a50"))
            self.alembic = (ax, top - 11, ax - 22, top - 13)
            self.jars.append((ax, top - 9, np.array((0.7, 0.48, 0.9)), 0.3))
            self.jars.append((ax - 23, top - 5, np.array((0.9, 0.3, 0.4)), 0.7))
            self.burner = (ax, top - 5)
        else:
            self.alembic = None
            self.burner = None
        d.rectangle([0, fl, w, h], fill=c("#2a2224"))  # flagstones
        d.line([0, fl, w, fl], fill=c("#120c0c"))
        for row, y in enumerate(range(fl + 1, h, 6)):
            d.line([0, y + 5, w, y + 5], fill=c("#1a1416"))
            for x in range((row * 13) % 26, w, 26):
                d.line([x, y, x, y + 5], fill=c("#1a1416"))
        for px, py in L["plants"]:  # a pot of mandrake-ish leaves and mushrooms
            d.polygon([(px - 6, py), (px + 6, py), (px + 5, py - 8), (px - 5, py - 8)], fill=c("#8a4a2a"))
            d.rectangle([px - 6, py - 9, px + 6, py - 8], fill=c("#a05a32"))
            for k in range(5):
                a = -math.pi / 2 + (k - 2) * 0.45
                d.line([px, py - 9, px + 9 * math.cos(a), py - 9 + 11 * math.sin(a)], fill=c("#4a8a3a"), width=2)
            for k in range(3):
                mx = px + 10 + k * 4
                d.line([mx, py, mx, py - 3 - k], fill=c("#e0d8c8"))
                d.ellipse([mx - 2, py - 5 - k, mx + 2, py - 2 - k], fill=c(("#c83a3a", "#d8a040", "#b07ae2")[k]))
        # the cauldron on its fire: logs, a squat iron pot, three legs
        d.rectangle([cx - 16, base - 2, cx + 16, base + 1], fill=c("#3a2414"))
        d.line([cx - 18, base, cx + 14, base - 4], fill=c("#4a3020"), width=2)
        pot_top = base - 32
        d.ellipse([cx - rx, pot_top - 4, cx + rx, base - 4], fill=c("#16141a"))
        d.arc([cx - rx + 2, pot_top - 2, cx + rx - 2, base - 6], 120, 200, fill=c("#4a4852"), width=2)  # a sheen
        d.arc([cx - rx + 2, pot_top - 2, cx + rx - 2, base - 6], 340, 380, fill=c("#3a3842"), width=1)
        d.ellipse([cx - rx - 3, pot_top - 5, cx + rx + 3, pot_top + 5], fill=c("#4a4852"))
        d.arc([cx - rx - 3, pot_top - 5, cx + rx + 3, pot_top + 5], 180, 360, fill=c("#6a6872"))
        for hx in (cx - rx - 4, cx + rx + 1):  # ring handles
            d.ellipse([hx, pot_top + 3, hx + 3, pot_top + 9], outline=c("#4a4852"))
        for lx in (cx - rx + 6, cx + rx - 8):
            d.line([lx, base - 10, lx - (3 if lx < cx else -3), base + 1], fill=c("#24222a"), width=3)
        for k in range(-2, 3):  # rivets
            d.point((cx + k * 10, pot_top + 8), fill=c("#4a4852"))
        d.arc([cx - rx + 4, pot_top + 2, cx + rx - 4, base - 10], 20, 160, fill=c("#3a3842"))
        self.surface = (cx, pot_top, rx - 1, 3)
        self.rim = (cx, pot_top, rx)  # the liquid's ellipse (centre, half-width, half-height)
        self.fire = (cx, base - 3)
        tx, ty = L["toad"]
        self.toad = (tx, ty)
        self.base = img
        self.base_flat = img
        self.herbs = [(x, r.choice(["#3e6a34", "#4e7a3e", "#6a5a8a", "#3a5a44", "#8a7a3a"]), r.random(), r.randint(10, 16))
                      for x in L["herbs"] if not (L["size"][0] > 200 and cx - 40 < x < cx + 40)]
        self.motes = [(r.random(), r.random(), r.random()) for _ in range(40)]

    # ------------------------------------------------------------------ moving parts drawn before the light

    def dyn(self, img, t, brew):
        d = ImageDraw.Draw(img)
        by = self.L["beam"]
        for k, (x, col, ph, ln) in enumerate(self.herbs):  # herb bundles swaying on the beam
            sw = 1.3 * math.sin(TAU * (t + ph))
            d.line([x, by, x + sw * 0.3, by + 4], fill=c("#7a6a4a"))
            dk = tuple(int(v * 0.7) for v in c(col))
            for j in range(9):  # stems fanning down from the tie, leaves along them
                ex = x + sw + (j - 4) * 1.3
                ey = by + 5 + ln - abs(j - 4) * 1.2
                d.line([x + sw * 0.3, by + 5, ex, ey], fill=dk if j % 2 else c(col))
                if j % 2 == 0:
                    d.point((ex + (1 if j > 4 else -1), ey - 3), fill=c(col))
            d.rectangle([x - 1 + sw * 0.3, by + 4, x + 1 + sw * 0.3, by + 6], fill=c("#c8a050"))
        cx, sy, srx, sry = self.surface
        col = brew_col(t) if brew else GREEN
        dark = tuple(int(v * 0.55) for v in col)
        d.ellipse([cx - srx, sy - sry, cx + srx, sy + sry], fill=dark)
        d.ellipse([cx - srx + 3, sy - sry + 1, cx + srx - 3, sy + sry], fill=tuple(int(v) for v in col))
        if brew:  # the swirl: two spiral arms turning
            for arm in range(2):
                for j in range(18):
                    q = j / 18
                    a = TAU * (q * 1.2 - t * 2) + arm * math.pi
                    x, y = cx + srx * q * math.cos(a), sy + sry * q * math.sin(a)
                    d.point((x, y), fill=tuple(min(255, int(v * 0.5 + 140)) for v in col))
        # bubbles on the surface, swelling and popping
        r = random.Random(3)
        for j in range(7 if brew else 5):
            ph = r.random()
            bx = cx + (r.random() * 2 - 1) * (srx - 6)
            p = (t * (3 if brew else 2) + ph) % 1
            rr = 1 + p * 2.5
            if p < 0.85:
                d.ellipse([bx - rr, sy - rr * 0.7 - 1, bx + rr, sy + rr * 0.3], outline=tuple(min(255, int(v * 0.6 + 110)) for v in col))
        rcx, rty, rrx = self.rim  # the rim's front lip over the liquid
        d.arc([rcx - rrx - 3, rty - 5, rcx + rrx + 3, rty + 5], 0, 180, fill=c("#4a4852"), width=2)
        d.arc([rcx - rrx - 3, rty - 4, rcx + rrx + 3, rty + 6], 20, 160, fill=c("#5a5862"))
        # the fire: tongues of flame flickering under the pot, embers in the logs
        fx, fy = self.fire
        for j in range(6):
            hh = 6 + 3 * math.sin(TAU * (t * 4 + j * 0.37)) + (j % 2) * 2
            x = fx - 12 + j * 5
            lean = 1.5 * math.sin(TAU * (t * 2 + j * 0.2))
            d.polygon([(x - 3, fy), (x + 3, fy), (x + lean, fy - hh)], fill=(230, 90, 30))
            d.polygon([(x - 1.5, fy), (x + 1.5, fy), (x + lean * 0.6, fy - hh * 0.6)], fill=(255, 190, 70))
            d.point((x, fy - 1), fill=(255, 240, 180))
        for j in range(5):
            if math.sin(TAU * (t * 3 + j * 0.31)) > 0:
                d.point((fx - 14 + j * 7, fy + 2), fill=(255, 120, 40))
        tx, ty = self.toad  # Bubbles the toad
        d.ellipse([tx - 6, ty - 7, tx + 6, ty], fill=c("#5a8a3a"))
        d.ellipse([tx - 5, ty - 4, tx + 5, ty], fill=c("#8ab85a"))
        blink = (t % 1) > 0.9
        for ex in (tx - 3, tx + 3):
            d.ellipse([ex - 2, ty - 10, ex + 2, ty - 6], fill=c("#5a8a3a"))
            if blink:
                d.line([ex - 1, ty - 8, ex + 1, ty - 8], fill=c("#2a4a1a"))
            else:
                d.point((ex, ty - 8), fill=c("#f0e040"))
                d.point((ex, ty - 7), fill=c("#101010"))
        throat = 1 if math.sin(TAU * t * 2) > 0.3 else 0
        d.ellipse([tx - 3, ty - 3 + throat, tx + 3, ty + throat], fill=c("#d8d8a0"))

    # ------------------------------------------------------------------ the light

    def lights(self, t, brew):
        L = self.L
        Lf = np.zeros((self.h, self.w, 3)) + np.array((0.40, 0.40, 0.50))
        cx, sy, srx, sry = self.surface
        col = np.array(brew_col(t) if brew else GREEN) / 255.0
        pulse = 1 + (0.18 if brew else 0.07) * math.sin(TAU * t * 2)
        reach = 1.35 if brew else 1.0
        Lf += (self.blob(cx, sy - 6, 150 * reach, 110 * reach) * 1.25 * pulse + self.blob(cx, sy, srx + 8, 14) * 0.8)[..., None] * col
        if brew:  # the brew's light rising in a column, and a pool of it on the floor
            Lf += (self.blob(cx, sy - 40, 26, 70) * 0.9 * pulse + self.blob(cx, L["floor"] + 2, srx + 40, 10) * 0.9)[..., None] * col
        fx, fy = self.fire
        fk = 1 + 0.12 * math.sin(TAU * t * 3) + 0.06 * math.sin(TAU * t * 7)
        Lf += (self.blob(fx, fy, 70, 40) * 1.0 * fk)[..., None] * FIRE
        for j, (x, y) in enumerate(L["candles"]):
            fl = 1 + 0.14 * math.sin(TAU * (t * 3 + j * 0.4)) + 0.06 * math.sin(TAU * (t * 7 + j))
            Lf += (self.blob(x, y, 46, 38) * 0.7 * fl)[..., None] * CANDLE
        for x, y, jc, ph in self.jars:  # glowing potions
            g = 0.55 + 0.35 * math.sin(TAU * (t + ph))
            Lf += (self.blob(x, y, 12, 10) * g)[..., None] * jc
        x0, y0, x1, y1 = L["window"]  # the moonbeam slanting down
        fl_ = L["floor"]
        k = np.clip((self.yy - y1) / (fl_ - y1), 0, 1)
        centre = (x0 + x1) / 2 + k * (fl_ - y1) * 0.55
        half = (x1 - x0) / 2 * (1 + 0.8 * k)
        shaft = np.clip((half - np.abs(self.xx - centre)) / 4, 0, 1) * (self.yy > y1) * (self.yy < fl_ + 4) * (1 - 0.45 * k)
        self.shaft = shaft
        Lf += (shaft * 0.45 * (1 + 0.06 * math.sin(TAU * t)) + self.blob((x0 + x1) / 2, (y0 + y1) / 2, 30, 26) * 0.4)[..., None] * MOON
        return Lf

    # ------------------------------------------------------------------ drawn after, self-lit

    def post(self, out, t, brew):
        d = ImageDraw.Draw(out)
        L = self.L
        cx, sy, srx, sry = self.surface
        col = brew_col(t) if brew else GREEN
        lite = tuple(min(255, int(v * 0.5 + 128)) for v in col)
        for j, (x, y) in enumerate(L["candles"]):  # candles: wax and flame
            d.rectangle([x - 1, y + 2, x + 1, y + 8], fill=(236, 228, 208))
            fl = math.sin(TAU * (t * 3 + j * 0.4))
            d.point((x, y + 1), fill=(255, 240, 180))
            d.point((x, y), fill=(255, 200, 90))
            if fl > -0.3:
                d.point((x + (1 if fl > 0.6 else 0), y - 1), fill=(255, 150, 50))
        if self.alembic:  # the alembic drips, its burner's blue flame
            ax, ay, fx_, fy_ = self.alembic
            p = (t * 2) % 1
            d.point((fx_, fy_ + 2 + p * 6), fill=(240, 150, 170))
            bx, by_ = self.burner
            d.point((bx, by_ - 1), fill=(120, 170, 255))
            d.point((bx, by_ - 2 - (1 if math.sin(TAU * t * 4) > 0 else 0)), fill=(190, 220, 255))
            for j in range(3):  # bubbles in its bulb
                q = (t * 2 + j / 3) % 1
                d.point((ax - 3 + j * 3, ay + 2 - q * 5), fill=(230, 200, 255))
        r = random.Random(7)  # bubbles rising off the brew, popping
        for j in range(10 if brew else 6):
            ph, ox = r.random(), r.uniform(-1, 1)
            p = (t * 2 + ph) % 1
            x = cx + ox * (srx - 6) + 2 * math.sin(TAU * (p + ph))
            y = sy - 2 - p * (26 if brew else 18)
            if p < 0.9:
                d.point((x, y), fill=lite)
                if p > 0.7:
                    d.point((x - 1, y), fill=col)
                    d.point((x + 1, y), fill=col)
        sm = Image.new("RGBA", out.size)  # steam curling up
        sd = ImageDraw.Draw(sm)
        for j in range(7):
            p = (t + j / 7) % 1
            sx_ = cx + (j - 3) * 4 + 5 * math.sin(TAU * (p + t) + j)
            sy_ = sy - 6 - p * 46
            rr = 2 + p * 6
            a = int((90 if not brew else 110) * (1 - p) * min(1, p * 5))
            tint = (200, 230, 210) if not brew else tuple(int(v * 0.5 + 110) for v in col)
            sd.ellipse([sx_ - rr, sy_ - rr, sx_ + rr, sy_ + rr], fill=tint + (a,))
        out.alpha_composite(sm)
        d = ImageDraw.Draw(out)
        if brew:
            ringy = sy + 14  # a ring of runes turning round the cauldron, in perspective
            rrx, rry = srx + 16, 7
            for j in range(60):  # its faint line
                a = TAU * j / 60
                x, y = cx + rrx * math.cos(a), ringy + rry * math.sin(a)
                if math.sin(a) <= 0 and abs(x - cx) < srx + 2:
                    continue
                if (j + int(t * 60)) % 3:
                    d.point((x, y), fill=tuple(int(v * 0.7) for v in col))
            for j in range(10):
                a = TAU * (j / 10 + t * 0.5)
                x, y = cx + rrx * math.cos(a), ringy + rry * math.sin(a)
                front = math.sin(a) > 0
                if not front and abs(x - cx) < srx + 2:
                    continue  # hidden behind the pot
                g = 0.6 + 0.4 * math.sin(TAU * (t * 2 + j / 10))
                rc = tuple(min(255, int(v * g + 90)) for v in col)
                kind = j % 3
                if kind == 0:
                    d.line([x - 1, y - 2, x + 1, y + 2], fill=rc)
                    d.line([x + 1, y - 2, x - 1, y + 2], fill=rc)
                elif kind == 1:
                    d.line([x, y - 2, x, y + 2], fill=rc)
                    d.point((x - 1, y - 1), fill=rc)
                    d.point((x + 1, y + 1), fill=rc)
                else:
                    d.rectangle([x - 1, y - 1, x + 1, y + 1], outline=rc)
            for j in range(24):  # sparkles spiralling up in a helix
                p = (t + j / 24) % 1
                a = TAU * (p * 2 + t)
                x = cx + (srx * 0.7) * (1 - p * 0.6) * math.cos(a)
                y = sy - 4 - p * 64
                if y < 2:
                    continue
                front = math.sin(a) > 0
                s = (255, 255, 230) if front else lite
                d.point((x, y), fill=s)
                if front and j % 2 == 0:
                    for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        d.point((x + ox, y + oy), fill=col)
            p = (t * 2) % 1  # a herb leaf falls in and splashes, twice a loop
            if p < 0.4:
                q = p / 0.4
                lx, ly = cx + 8 - 6 * q + 2 * math.sin(TAU * q * 2), sy - 34 + 32 * q * q
                d.line([lx - 2, ly, lx + 2, ly - 1], fill=(90, 170, 70))
                d.point((lx, ly - 1), fill=(140, 210, 100))
            elif p < 0.65:
                q = (p - 0.4) / 0.25
                for k in range(6):
                    a = math.pi + math.pi * (k + 0.5) / 6
                    dx, dy = math.cos(a) * 7 * q, math.sin(a) * 9 * q + 10 * q * q
                    d.point((cx + 2 + dx, sy - 1 + dy), fill=lite)
                rr = 2 + q * 8
                d.ellipse([cx + 2 - rr, sy - rr / 3, cx + 2 + rr, sy + rr / 3], outline=lite)
        if True:  # motes in the moonbeam
            for xa, ya, ph in self.motes:
                x0, y0, x1, y1 = L["window"]
                fl_ = L["floor"]
                y = y1 + ((ya + t * 0.5) % 1) * (fl_ - y1)
                x = (x0 + x1) / 2 + (y - y1) * 0.55 + (xa - 0.5) * 30 + 2 * math.sin(TAU * (t + ph))
                if 0 <= x < self.w and 0 <= y < self.h and self.shaft[int(y), int(x)] > 0.3 and math.sin(TAU * (t * 2 + ph)) > -0.2:
                    d.point((x, y), fill=(200, 214, 255))

    def frame(self, t, brew):
        img = self.base.copy()
        self.dyn(img, t, brew)
        alb = np.asarray(ImageEnhance.Brightness(img).enhance(1.4).convert("RGB")).astype(np.float64)
        Lf = self.lights(t, brew)
        cx, sy, srx, sry = self.surface
        sel = self.self_lit.copy()
        sel = np.maximum(sel, (((self.xx - cx) / srx) ** 2 + ((self.yy - sy) / (sry + 1)) ** 2 <= 1) * 0.9)
        fx, fy = self.fire
        sel = np.maximum(sel, ((np.abs(self.xx - fx) <= 14) & (self.yy <= fy) & (self.yy >= fy - 8)) * 0.8)
        sel = sel[..., None]
        rgb = alb * Lf * (1 - sel) + alb * sel
        x = np.clip(rgb, 0, 255) / 255 * LEVELS + self.D
        out = Image.fromarray((np.clip(np.floor(x + 0.5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8), "RGB").convert("RGBA")
        self.post(out, t, brew)
        xx, yy = self.xx, self.yy
        e = np.clip(np.minimum(np.minimum(xx, yy), np.minimum(self.w - 1 - xx, self.h - 1 - yy)) / 18, 0, 1)
        out.putalpha(Image.fromarray(((e * e * (3 - 2 * e)) * 255).astype(np.uint8), "L"))
        return out


def flat(img, bg=(18, 16, 14, 255)):
    b = Image.new("RGBA", img.size, bg)
    b.alpha_composite(img.convert("RGBA"))
    return b.convert("RGB")


def today():
    from art import backdrop_workshops as ws
    return finish(ws.herblore(random.Random("herblore")))


def gif(frames, scale, name):
    big = [f.resize((f.width * scale, f.height * scale), Image.NEAREST) for f in frames]
    big[0].save(os.path.join(OUT, name), save_all=True, append_images=big[1:], duration=1000 // FPS, loop=0, disposal=1)


def main():
    wide, tall = Cellar(WIDE), Cellar(TALL)
    W, H = WIDE["size"]
    out = {}
    for mode, brew in (("idle", False), ("brew", True)):
        out[mode] = [flat(wide.frame(i / N, brew)) for i in range(N)]
        out[mode + "-tall"] = [flat(tall.frame(i / N, brew)) for i in range(N)]
        gif(out[mode], 2, "herblore-%s.gif" % mode)
        gif(out[mode + "-tall"], 2, "herblore-%s-tall.gif" % mode)
    pad = 8
    cmp = Image.new("RGB", (W * 2 + pad * 2, H * 6 + pad * 4), (13, 11, 9))
    cmp.paste(flat(today()).resize((W * 2, H * 2), Image.NEAREST), (pad, pad))
    cmp.paste(out["idle"][0].resize((W * 2, H * 2), Image.NEAREST), (pad, H * 2 + pad * 2))
    cmp.paste(out["brew"][10].resize((W * 2, H * 2), Image.NEAREST), (pad, H * 4 + pad * 3))
    cmp.save(os.path.join(OUT, "0-today-idle-brew.png"))
    tl = Image.new("RGB", (144 * 2 * 2 + pad * 3, 256 * 2 + pad * 2), (13, 11, 9))
    tl.paste(out["idle-tall"][0].resize((288, 512), Image.NEAREST), (pad, pad))
    tl.paste(out["brew-tall"][10].resize((288, 512), Image.NEAREST), (288 + pad * 2, pad))
    tl.save(os.path.join(OUT, "1-tall-idle-brew.png"))

    def b64(n):
        return base64.b64encode(open(os.path.join(OUT, n), "rb").read()).decode()
    with open(os.path.join(OUT, "preview.html"), "w") as f:
        f.write('<!DOCTYPE html><html><head><meta charset="utf-8"><title>Herblore - living light</title><style>'
                'body{background:#0d0b09;color:#d8c8a8;font-family:sans-serif;margin:16px}'
                'img{image-rendering:pixelated;margin:8px 8px 20px 0;max-width:100%}</style></head><body>'
                '<h3>Idle: the cauldron bubbling (2x)</h3><img src="data:image/gif;base64,' + b64("herblore-idle.gif") + '">'
                '<h3>Brewing a potion (2x)</h3><img src="data:image/gif;base64,' + b64("herblore-brew.gif") + '">'
                '<h3>Portrait: idle and brewing (2x)</h3><img src="data:image/gif;base64,' + b64("herblore-idle-tall.gif") + '">'
                '<img src="data:image/gif;base64,' + b64("herblore-brew-tall.gif") + '"></body></html>')


if __name__ == "__main__":
    main()
