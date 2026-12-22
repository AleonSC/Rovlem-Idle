"""Foraging's own backdrop in "living light" (Settings > Graphics > Living light; mockups/forage-tent-fancy), behind the plant
list while you aren't foraging: the inside of the forager's tent, drawn plainer than the other places (as Arcana's
first sanctum was; the owner's call: a busier one was "too detailed"): a calm canvas wall, a few big flat props with room between them and one
glowing centre. Unlit, then lit per pixel by its own lights and ordered-dithered per channel (11 levels), as one 4 s loop,
wide (432x150) and tall (144x256), each with its own layout. living_backdrops.py hands it to backdrops.py as
"foraging_living"; the still one is forage_tent.py.

- The flap stands open on a sunset over pines, its light laid across a round rug, a lantern on the ridge above it.
- Shelves of jars and books; a bench with an open journal, a mortar and a candle; glowcaps on a stump; four baskets of
  finds (flax, berries, mushrooms, sunfruit); herbs drying on a rope.
- Moving: the lantern swings and flickers, herbs and flax sway, grass and clouds drift outside, dust hangs in the sunset's
  light, the glowcaps pulse and their spores rise, a robin on the berries looks about, a butterfly crosses.

Only + - * / sqrt on numpy, so the art check matches on any CPU.
"""

import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance

from .backdrop_styles import BAYER
from .core import hexc

N, FPS = 48, 12
TAU = math.tau
LEVELS = 11
SUNSET = np.array((1.0, 0.65, 0.42))
LAMP = np.array((1.0, 0.74, 0.40))
GLOW = np.array((0.40, 0.85, 1.0))
WICKER, WICKER_DK, WICKER_LT = "#7e5a32", "#5c3f22", "#a67c48"
WOOD, WOOD_DK, WOOD_LT = "#5e3d20", "#3c2614", "#7d5530"

# slope: the roof's height at the ridge and at the sides. door: x, top, half width. herbs: (x, y, kind) on the ropes.
# baskets: (x, foot, width, height, find).
WIDE = dict(
    size=(432, 150), floor=122, cx=216, slope=(4, 40), poles=(122, 304), panel=36,
    door=(216, 37, 44), sun=(216, 88, 9), rug=(216, 136, 66, 10), lantern=(216, 9),
    shelves=(12, 64, 54, 22), bench=(324, 376, 28), stump=(404, 124), ropes=[((64, 47), (124, 40)), ((308, 40), (380, 48))],
    herbs=[(76, 48, "sage"), (94, 47, "lavender"), (112, 44, "yarrow"), (320, 45, "lavender"), (338, 47, "yarrow"), (358, 48, "sage")],
    baskets=[(94, 128, 36, 19, "flax"), (145, 128, 36, 18, "berries"), (287, 128, 36, 18, "mushrooms"), (350, 134, 36, 18, "sunfruit")])
TALL = dict(
    size=(144, 256), floor=214, cx=72, slope=(8, 82), poles=(), panel=36,
    door=(72, 102, 30), sun=(72, 172, 9), rug=(72, 234, 42, 10), lantern=(72, 34),
    shelves=(4, 38, 134, 24), bench=None, stump=(119, 214), ropes=[((6, 88), (138, 88))],
    herbs=[(18, 92, "sage"), (36, 95, "lavender"), (108, 95, "yarrow"), (126, 92, "sage")],
    baskets=[(22, 240, 34, 18, "berries"), (122, 240, 34, 18, "sunfruit")])


def c(h):
    return hexc(h)[:3]


class Tent:
    def __init__(self, lay):
        self.L = lay
        self.w, self.h = lay["size"]
        self.yy, self.xx = np.mgrid[0:self.h, 0:self.w].astype(np.float64)
        self.D = np.tile(BAYER - 0.5, (self.h // 4 + 1, self.w // 4 + 1))[:self.h, :self.w][..., None]
        self.rng = random.Random("tent-living")
        self.base = Image.new("RGB", (self.w, self.h))
        self.hole = Image.new("L", (self.w, self.h))  # the open flap: outside gives its own light
        self._draw()
        self.hole_a = np.asarray(self.hole).astype(np.float64)[..., None] / 255.0

    def roof(self, x):
        """The roof beam's height at x."""
        top, side = self.L["slope"]
        return top + (side - top) * abs(x - self.L["cx"]) / (self.w - self.L["cx"])

    # ------------------------------------------------------------ the still tent
    def _draw(self):
        L, d, r, w, h, cx = self.L, ImageDraw.Draw(self.base), self.rng, self.w, self.h, self.L["cx"]
        fl, step = L["floor"], L["panel"]
        for k in range(-(cx // step) - 1, (w - cx) // step + 2):  # the wall's canvas, panel by panel
            x = cx + k * step - step // 2
            d.rectangle([x, 0, x + step - 1, fl], fill=c(r.choice(["#8f7e60", "#8a795c", "#938263"])))
            for q, col in ((step // 3, "#857557"), (step // 3 + 1, "#7f6f53"), (step * 2 // 3, "#978666")):  # it hangs in soft folds
                d.line([x + q, 0, x + q, fl], fill=c(col))
            d.line([x, 0, x, fl], fill=c("#6b5c46"))  # a seam, stitched
            for y in range(2, fl, 6):
                d.line([x + 2, y, x + 2, y + 2], fill=c("#756549"))
        for s in (-1, 1):  # the roof, in shade: its seams spread from the ridge towards you
            ex = cx + s * (w - cx + 4)
            d.polygon([(cx, 0), (cx, self.roof(cx)), (ex, self.roof(ex)), (ex, 0)], fill=c("#66574a"))
            for k in range(1, 7):
                x = cx + s * k * step
                d.line([x, self.roof(x), cx + (x - cx) * 1.9, self.roof(x) - 60], fill=c("#55483d"))
            d.line([cx, self.roof(cx) + 1, ex, self.roof(ex) + 1], fill=c(WOOD), width=5)
            d.line([cx, self.roof(cx) - 1, ex, self.roof(ex) - 1], fill=c(WOOD_LT))
        for x in L["poles"]:
            y = self.roof(x + 3)
            d.rectangle([x, y, x + 6, fl], fill=c(WOOD))
            d.line([x + 1, y, x + 1, fl], fill=c(WOOD_LT))
            d.line([x + 6, y, x + 6, fl], fill=c(WOOD_DK))
            d.rectangle([x - 1, y + 3, x + 7, y + 6], fill=c("#a88c5c"))  # its lashing
        d.rectangle([cx - 4, self.roof(cx) - 4, cx + 4, self.roof(cx) + 5], fill=c("#a88c5c"))
        d.rectangle([0, fl, w, h], fill=c("#3b2c1f"))  # a boarded floor
        d.line([0, fl, w, fl], fill=c("#5c452f"))
        for row, y in enumerate(range(fl + 1, h, 6)):
            d.line([0, y + 5, w, y + 5], fill=c("#2b1f15"))
            for x in range((row * 31) % 54, w, 54):
                d.line([x, y, x, y + 5], fill=c("#2b1f15"))
        self._flap(d)
        self._rug(d)
        self._shelves(d)
        self.candle = None
        if L["bench"]:
            self._bench(d)
        if L["stump"]:
            x, y = L["stump"]
            d.rectangle([x - 13, y - 18, x + 13, y], fill=c("#54391f"))
            d.polygon([(x - 13, y - 5), (x - 17, y), (x + 17, y), (x + 13, y - 5)], fill=c("#54391f"))
            for k in (-8, -2, 5, 10):
                d.line([x + k, y - 15, x + k, y - 3], fill=c(WOOD_DK))
            d.ellipse([x - 13, y - 21, x + 13, y - 15], fill=c("#9a7446"))
            d.ellipse([x - 7, y - 20, x + 7, y - 17], outline=c("#7a5832"))
        for (x0, y0), (x1, y1) in L["ropes"]:
            pts = [(x0 + (x1 - x0) * i / 12, y0 + (y1 - y0) * i / 12 + 3 * math.sin(math.pi * i / 12)) for i in range(13)]
            d.line(pts, fill=c("#b79a66"))
        for x, y, bw, bh, find in L["baskets"]:
            if find != "flax":  # the flax sways: dyn()
                self._basket(d, x, y, bw, bh, find)

    def _flap(self, d):
        """The opening (its shape kept in self.hole) and the canvas tied back either side of it."""
        (x, y0, hw), fl = self.L["door"], self.L["floor"]
        ty = y0 + (fl - y0) * 0.66  # where the ties pull the canvas in
        side = [(0, y0), (hw * 0.16, y0 + (ty - y0) * 0.36), (hw * 0.44, y0 + (ty - y0) * 0.72), (hw * 0.86, ty), (hw * 0.94, ty + 8), (hw, fl)]
        ImageDraw.Draw(self.hole).polygon([(x - a, b) for a, b in side] + [(x + a, b) for a, b in reversed(side)], fill=255)
        self.tie = ty
        for s in (-1, 1):
            out = [(x, y0 - 5), (x + s * hw * 0.80, y0 + (ty - y0) * 0.45), (x + s * (hw + 13), ty), (x + s * (hw + 12), ty + 8), (x + s * (hw + 19), fl)]
            d.polygon([(x + s * a, b) for a, b in side] + out[::-1], fill=c("#b0946c"))
            for q in (0.35, 0.7):  # two folds down to the tie, and on to the floor
                d.line([(x + s * (a + (o[0] * s - x * s - a) * q), b + (o[1] - b) * q) for (a, b), o in zip([side[0], side[2], side[3], side[4], side[5]], out)], fill=c("#8c7250"))
            d.line([(x + s * a, b) for a, b in side], fill=c("#e8c48c"))
            d.line([x + s * (hw * 0.86 - 1), ty + 3, x + s * (hw + 13), ty + 3], fill=c("#b8473a"), width=3)

    def _rug(self, d):
        x, y, rx, ry = self.L["rug"]
        for k, col in ((0, "#5a2c30"), (4, "#a8803e"), (6, "#683236"), (22, "#a8803e"), (24, "#34504a")):
            q = 1 - k / 48
            d.ellipse([x - rx * q, y - ry * q, x + rx * q, y + ry * q], fill=c(col))
        for k in range(12):  # a ring of diamonds
            a = TAU * (k + 0.5) / 12
            px, py = x + rx * 0.70 * math.cos(a), y + ry * 0.70 * math.sin(a)
            d.polygon([(px - 3, py), (px, py - 1), (px + 3, py), (px, py + 1)], fill=c("#cfa858"))

    def _shelves(self, d):
        x0, x1, y0, gap = self.L["shelves"]
        fl, r = self.L["floor"], self.rng
        d.rectangle([x0, y0, x1, fl], fill=c(WOOD_DK))
        d.rectangle([x0 + 3, y0 + 3, x1 - 3, fl], fill=c("#22160d"))
        rows = ("jars", "books", "jars", "books")
        for k, sy in enumerate(range(y0 + gap, fl + 1, gap)):
            x = x0 + 5
            while x < x1 - 8:
                if rows[k] == "books":
                    bh = r.randint(10, 14)
                    d.rectangle([x, sy - bh, x + 3, sy - 1], fill=c(r.choice(["#7a3a2a", "#3e5e34", "#7c652e", "#38506e"])))
                    x += 5
                    if r.random() < 0.2:
                        x += 4
                else:
                    d.rectangle([x, sy - 11, x + 7, sy - 1], fill=c(r.choice(["#b06a2c", "#8a3448", "#5f7c3a", "#c09a3c"])))
                    d.line([x + 1, sy - 9, x + 1, sy - 4], fill=c("#f0dcb0"))
                    d.rectangle([x + 1, sy - 14, x + 6, sy - 12], fill=c("#cbb388"))
                    x += 11
            d.rectangle([x0 + 2, sy, x1 - 2, sy + 2], fill=c(WOOD_LT))
        d.rectangle([x0 - 2, y0 - 2, x1 + 2, y0 + 1], fill=c(WOOD_LT))

    def _bench(self, d):
        x0, x1, bh = self.L["bench"]
        fl = self.L["floor"]
        y = fl - bh
        for x in (x0 + 3, x1 - 6):
            d.rectangle([x, y + 4, x + 3, fl + 1], fill=c(WOOD_DK))
        d.rectangle([x0 + 3, y + 4, x1 - 3, y + 9], fill=c(WOOD))
        d.rectangle([x0, y, x1, y + 3], fill=c(WOOD_LT))
        bx = x0 + 13  # an open journal, a pressed leaf on its page
        d.polygon([(bx - 11, y - 1), (bx - 9, y - 5), (bx, y - 3), (bx + 9, y - 5), (bx + 11, y - 1)], fill=c("#e4d6b4"))
        d.line([bx, y - 3, bx, y - 1], fill=c("#8a7450"))
        d.line([bx - 7, y - 3, bx - 3, y - 2], fill=c("#5f7c3a"))
        d.line([bx + 3, y - 3, bx + 7, y - 3], fill=c("#8a7450"))
        if x1 - x0 > 40:  # a mortar
            mx = x0 + 33
            d.polygon([(mx - 6, y - 8), (mx + 6, y - 8), (mx + 4, y - 1), (mx - 4, y - 1)], fill=c("#8d8892"))
            d.line([mx - 6, y - 8, mx + 6, y - 8], fill=c("#b8b2ba"))
            d.line([mx + 2, y - 9, mx + 7, y - 15], fill=c("#c9a876"), width=2)
        kx = x1 - 6
        d.rectangle([kx - 1, y - 9, kx + 1, y - 1], fill=c("#efe4c8"))
        d.line([kx - 3, y - 1, kx + 3, y - 1], fill=c("#a8802a"))
        self.candle = kx, y - 10

    def _basket(self, d, x, foot, bw, bh, find, sway=0.0):
        top, hw, r = foot - bh, bw // 2, random.Random(find)
        d.ellipse([x - hw, top - 3, x + hw, top + 3], fill=c("#2a1a0e"))
        if find == "berries":
            for px, py in ((-9, 0), (-3, 0), (3, 0), (9, 0), (-6, -4), (0, -5), (6, -4), (-2, -8), (3, -8)):
                d.ellipse([x + px - 3, top + py - 3, x + px + 3, top + py + 3], fill=c("#b02c40"), outline=c("#7c1c30"))
                d.point((x + px - 1, top + py - 1), fill=c("#f08c8c"))
        elif find == "sunfruit":
            for px, py in ((-10, -1), (0, -1), (10, -1), (-5, -6), (5, -6)):
                d.ellipse([x + px - 5, top + py - 5, x + px + 5, top + py + 5], fill=c("#dc8428"), outline=c("#a4561c"))
                d.line([x + px - 2, top + py - 3, x + px - 3, top + py - 1], fill=c("#ffd880"))
                d.line([x + px, top + py - 6, x + px + 2, top + py - 7], fill=c("#5f7c3a"))
        elif find == "mushrooms":
            for px, py, m in ((-8, 0, 6), (8, 0, 6), (0, -3, 7)):
                d.rectangle([x + px - 2, top + py - 3, x + px + 2, top + py + 3], fill=c("#dcc8a4"))
                d.pieslice([x + px - m, top + py - 3 - m, x + px + m, top + py - 3 + m], 180, 360, fill=c("#9a4a2a"))
                d.line([x + px - m, top + py - 3, x + px + m, top + py - 3], fill=c("#6e301c"))
                for k in (-3, 1):
                    d.rectangle([x + px + k, top + py - 6 - (k > 0) * 2, x + px + k + 1, top + py - 5 - (k > 0) * 2], fill=c("#efdcb8"))
        elif find == "flax":
            for k in range(-hw + 4, hw - 2, 3):
                d.polygon([(x + k - 2, top), (x + k + 2, top), (x + k * 1.25 + sway * 0.4, top - 13 - (k * 5) % 6)], fill=c("#4e6e3c" if k & 1 else "#64884a"))
            for k in range(9):
                bx, tall = x - hw + 6 + k * (bw - 12) / 8, (16, 21, 25, 19, 28, 22, 26, 18, 15)[k]
                tx = bx + (k - 4) * 1.5 + sway * (0.7 + 0.3 * math.sin(k))
                d.line([(bx, top), ((bx + tx) / 2, top - tall * 0.55), (tx, top - tall)], fill=c("#5f7c3a"))
                tx = round(tx)
                d.rectangle([tx - 1, top - tall - 2, tx + 1, top - tall], fill=c("#86a6ff"))
                d.point((tx, top - tall - 1), fill=c("#fff0b0"))
        body = [(x - hw, top), (x + hw, top), (x + hw - 4, foot), (x - hw + 4, foot)]
        d.polygon(body, fill=c(WICKER))
        for j in range(1, bh // 5 + 1):  # the weave: a few bands, broken by the uprights
            y = top + j * 5
            q = hw - 4 * (y - top) / bh
            d.line([x - q, y, x + q, y], fill=c(WICKER_DK))
        for k in range(-hw + 6, hw - 3, 6):
            d.line([x + k, top + 3, x + k * (hw - 4) / hw, foot], fill=c(WICKER_DK))
        d.rectangle([x - hw - 1, top, x + hw + 1, top + 2], fill=c(WICKER_LT))
        d.line([x - hw - 1, top + 3, x + hw + 1, top + 3], fill=c(WICKER_DK))

    # ------------------------------------------------------------ what moves
    def outside(self, d, t):
        (x, y0, hw), (sx, sy, sr), fl = self.L["door"], self.L["sun"], self.L["floor"]
        hz = sy + 6
        bands = ["#46387a", "#62428a", "#8a4c90", "#b85c84", "#dc7468", "#f09450"]
        for y in range(y0, fl + 1):
            d.line([x - hw, y, x + hw, y], fill=c(bands[min(5, int((y - y0) / max(1, hz - y0) * 6))]))
        for k, (cx_, cy_, cw) in enumerate(((-18, -26, 13), (14, -34, 15), (22, -17, 11))):  # clouds
            px, py = sx + cx_ + 3 * math.sin(TAU * (t + k / 3)), sy + cy_
            d.ellipse([px - cw, py - 1, px + cw, py + 1], fill=c("#f0a080" if k != 1 else "#b0608c"))
        for q, col in ((sr + 9, "#d97a54"), (sr + 4, "#e89c5a"), (sr, "#ffe6a8")):
            d.ellipse([sx - q, sy - q, sx + q, sy + q], fill=c(col))
        for off, tw, col, hts in ((0, 11, "#7c4470", (15, 19, 12, 5, 6, 13, 18, 14)), (5, 13, "#38264a", (24, 15, 8, 0, 0, 9, 17, 26))):
            for k, ht in enumerate(hts):  # two rows of pointed pines, open in the middle for the sun
                px = x - hw - 4 + off + k * (2 * hw + 4) / 7
                for j in range(3 if ht else 0):
                    q = 1 - j / 3
                    d.polygon([(px - tw * q / 2, hz + 1 - ht * j * 0.28), (px + tw * q / 2, hz + 1 - ht * j * 0.28), (px, hz - ht * (0.45 + 0.275 * j))], fill=c(col))
        d.rectangle([x - hw, hz, x + hw, fl], fill=c("#66502f"))
        d.polygon([(sx - 7, hz), (sx + 7, hz), (sx + hw * 0.42, fl), (sx - hw * 0.42, fl)], fill=c("#a87440"))
        d.rectangle([x - hw, hz, x + hw, hz + 1], fill=c("#d8904c"))
        r = random.Random(4)
        for k in range(hw):  # meadow grass
            gx, gy, gh = x - hw + 2 * k, hz + 5 + r.randint(0, max(1, int(fl - hz - 5))), r.randint(4, 7)
            lean = 1.3 * math.sin(TAU * (t + gx / 60))
            d.line([gx, gy, gx + lean, gy - gh], fill=c(r.choice(["#c08c48", "#5e5434", "#4a4430"])))

    def dyn(self, img, t):
        L, d = self.L, ImageDraw.Draw(img)
        sky = Image.new("RGB", img.size)
        self.outside(ImageDraw.Draw(sky), t)
        img.paste(sky, (0, 0), self.hole)
        for x, y, kind in L["herbs"]:
            self._herb(d, x, y, kind, 1.6 * math.sin(TAU * (t + x / 90)))
        for x, y, bw, bh, find in L["baskets"]:
            if find == "flax":
                self._basket(d, x, y, bw, bh, find, 1.8 * math.sin(TAU * (t + 0.2)))
            elif find == "berries":
                self._robin(d, x + 3, y - bh - 11, t)
        x, y = L["lantern"]  # the lantern, swinging on its chain
        a = 0.09 * math.sin(TAU * t)
        lx, ly = x + 20 * math.sin(a), y + 9
        d.line([x, y - 4, lx, ly], fill=c("#8a7a5a"))
        d.polygon([(lx - 6, ly + 3), (lx, ly - 2), (lx + 6, ly + 3)], fill=c("#9a7434"))
        d.rectangle([lx - 5, ly + 4, lx + 5, ly + 14], fill=c("#ffd880"))
        for k in (-5, 5):
            d.line([lx + k, ly + 4, lx + k, ly + 14], fill=c("#6a4c20"))
        d.rectangle([lx - 6, ly + 15, lx + 6, ly + 17], fill=c("#9a7434"))
        self.lamp = lx, ly + 9
        if L["stump"]:
            x, y = L["stump"]
            for px, sh, m in ((-7, 7, 5), (7, 9, 6), (0, 15, 8)):
                d.rectangle([x + px - 1, y - 19 - sh, x + px + 1, y - 18], fill=c("#cfe8f0"))
                d.pieslice([x + px - m, y - 19 - sh - m, x + px + m, y - 19 - sh + m], 180, 360, fill=c("#48b4e0"))
                d.line([x + px - m, y - 19 - sh, x + px + m, y - 19 - sh], fill=c("#a8ecff"))
                d.rectangle([x + px - 2, y - 22 - sh, x + px - 1, y - 21 - sh], fill=c("#d8f8ff"))

    def _herb(self, d, x, y, kind, sway):
        """A bunch hung by its stems: a plain shape with a few strokes."""
        leaf, dark, tip = {"sage": ("#5c7a44", "#3e5630", "#7f9c5c"), "lavender": ("#7a5a9c", "#54406e", "#a88cc8"), "yarrow": ("#b08a38", "#7c5e26", "#dcb85c")}[kind]
        d.line([x, y, x, y + 4], fill=c("#b79a66"))
        ex = x + sway
        d.polygon([(x - 1, y + 4), (x + 1, y + 4), (ex + 6, y + 17), (ex + 3, y + 20), (ex, y + 18), (ex - 3, y + 21), (ex - 6, y + 17)], fill=c(leaf))
        for k in (-3, 0, 3):
            d.line([x, y + 7, ex + k, y + 17], fill=c(dark))
        for k in (-5, -2, 1, 4):
            d.point((ex + k, y + 15 + (k & 1)), fill=c(tip))
        d.rectangle([x - 1, y + 4, x + 1, y + 5], fill=c("#d8c08c"))

    def _robin(self, d, x, y, t):
        s = 1 if t < 0.55 else -1  # looks one way, then the other
        y += 1 if 0.20 < t % 0.55 < 0.27 else 0
        d.ellipse([x - 4, y - 4, x + 4, y + 3], fill=c("#8c6c50"))
        d.ellipse([x - 3 + s, y - 2, x + 2 + s, y + 3], fill=c("#f0702c"))
        d.ellipse([x + s * 2 - 3, y - 8, x + s * 2 + 3, y - 2], fill=c("#8c6c50"))
        d.rectangle([x + s * 3 - 1, y - 5, x + s * 3 + 1, y - 3], fill=c("#f0702c"))
        d.point((x + s * 3, y - 6), fill=(20, 14, 12))
        d.point((x + s * 6, y - 5), fill=c("#e8c060"))
        d.line([x - s * 4, y, x - s * 8, y - 2], fill=c("#4e3a2c"), width=2)

    def pool(self, x, y, rx, ry):
        px, py = (self.xx - x) / rx, (self.yy - y) / ry
        g = np.clip(1 - np.sqrt(px * px + py * py), 0, 1)
        return g * g

    def lights(self, t):
        L, xx, yy = self.L, self.xx, self.yy
        out = np.zeros((self.h, self.w, 3)) + np.array((0.34, 0.265, 0.43))
        (x, y0, hw), fl = L["door"], L["floor"]
        br = 1 + 0.06 * math.sin(TAU * t)
        k = np.clip((yy - fl) / (self.h - fl), 0, 1)  # the sunset, laid from the flap across the floor
        beam = np.clip((hw * (0.9 + 0.75 * k) - np.abs(xx - x)) / 12, 0, 1) * (yy >= fl) * (1 - 0.4 * k)
        out += (beam * 0.7 * br)[..., None] * SUNSET
        out += (self.pool(x, (y0 + fl) / 2 + 10, hw * 3.2, (fl - y0) * 1.3) * 0.95 * br)[..., None] * SUNSET
        lx, ly = self.lamp
        f = 1 + 0.06 * math.sin(TAU * (t * 3 + 0.2)) + 0.03 * math.sin(TAU * t * 7)
        out += (self.pool(lx, ly, 150, 84) * 0.75 * f)[..., None] * LAMP
        if self.candle:
            f = 1 + 0.14 * math.sin(TAU * t * 3) + 0.06 * math.sin(TAU * t * 7)
            out += (self.pool(*self.candle, 48, 40) * 0.8 * f)[..., None] * LAMP
        if L["stump"]:
            gx, gy = L["stump"]
            out += (self.pool(gx, gy - 32, 50, 44) * 0.8 * (1 + 0.25 * math.sin(TAU * t * 2)))[..., None] * GLOW
        return out

    def post(self, out, t):
        L, d, r = self.L, ImageDraw.Draw(out), random.Random(3)
        (x, y0, hw), fl = L["door"], L["floor"]
        for _ in range(26):  # dust in the sunset's light
            px, py, ph = x + r.uniform(-1.5, 1.5) * hw, r.uniform(y0, self.h - 14), r.random()
            px, py = px + 6 * math.sin(TAU * (t + ph)), py + 4 * math.sin(TAU * (t + ph * 2))
            if math.sin(TAU * (t * 2 + ph)) > -0.2:
                d.point((px, py), fill=(255, 226, 160))
        lx, ly = self.lamp  # the lantern's flame
        d.rectangle([lx - 1, ly - 2, lx + 1, ly + 3], fill=(255, 252, 226))
        d.point((lx + (1 if math.sin(TAU * t * 3) > 0.4 else 0), ly - 3), fill=(255, 244, 190))
        if self.candle:
            kx, ky = self.candle
            d.point((kx, ky), fill=(255, 240, 180))
            d.point((kx, ky - 1), fill=(255, 200, 90))
            if math.sin(TAU * t * 3) > -0.3:
                d.point((kx, ky - 2), fill=(255, 150, 50))
        if L["stump"]:  # spores off the glowcaps
            gx, gy = L["stump"]
            for j in range(9):
                p = (t + j / 9) % 1
                if p < 0.85:
                    d.point((gx + (j * 7) % 19 - 9 + 3 * math.sin(TAU * (p + j / 9)), gy - 32 - 36 * p), fill=(168, 236, 255) if p < 0.5 else (90, 160, 200))
        q = TAU * t  # a butterfly over the rug
        bx, by = L["rug"][0] + hw * 1.1 * math.sin(q), fl - 8 + 7 * math.sin(q * 2)
        s = 2 if int(t * N) % 4 < 2 else 1
        d.line([bx - s, by - 1, bx - 1, by], fill=(150, 196, 255))
        d.line([bx + 1, by, bx + s, by - 1], fill=(110, 150, 246))
        d.point((bx, by), fill=(30, 24, 40))

    def frame(self, t):
        img = self.base.copy()
        self.dyn(img, t)
        alb = np.asarray(ImageEnhance.Color(ImageEnhance.Brightness(img).enhance(1.3)).enhance(1.1)).astype(np.float64)
        rgb = alb * self.lights(t) * (1 - self.hole_a) + alb * 0.86 * self.hole_a
        x = np.clip(rgb, 0, 255) / 255 * LEVELS + self.D
        out = Image.fromarray((np.clip(np.floor(x + 0.5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8), "RGB").convert("RGBA")
        self.post(out, t)
        xx, yy = self.xx, self.yy
        e = np.clip(np.minimum(np.minimum(xx, yy), np.minimum(self.w - 1 - xx, self.h - 1 - yy)) / 18, 0, 1)
        out.putalpha(Image.fromarray(((e * e * (3 - 2 * e)) * 255).astype(np.uint8), "L"))
        return out


def frames(tall=False):
    """The loop's N frames (edges feathered), wide or tall."""
    s = Tent(TALL if tall else WIDE)
    return [s.frame(i / N) for i in range(N)]
