"""Mockup: a living light backdrop for the Questing page (it has none today): an adventurers' guild hall. A quest
board crowded with pinned notices (a wanted poster, sealed letters, map scraps), an arched window onto far mountains
and a castle, a long table with an unrolled map, a dagger, a compass, ink and a candle, a hearth with a kettle, antlers
and crossed swords over the mantel, a hound asleep by the fire and an iron lantern hanging from the beam.

Drawn unlit, lit per pixel by the window's daylight shaft, the hearth, the candle and the lantern, ordered-dithered per
channel (11 levels), 4 s loops at 12 fps, wide (432x150) and tall (144x256).

What moves: the hearth's flames and sparks, the candle, the lantern swaying on its chain (its light swinging with it),
the notices fluttering in the draught from the window, dust in the shaft, clouds drifting past the window, the hound
breathing and twitching an ear, the kettle steaming.

Run: python3 mockups/questing-living/make.py   (Pillow + numpy)
"""

import base64
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))
from art.backdrop_styles import BAYER  # noqa: E402
from art.core import hexc  # noqa: E402

N, FPS = 48, 12
TAU = math.tau
LEVELS = 11
OUT = os.path.dirname(os.path.abspath(__file__))
FIRE = np.array((1.0, 0.6, 0.3))
CANDLE = np.array((1.0, 0.76, 0.48))
DAY = np.array((0.92, 0.96, 1.0))

WIDE = {"size": (432, 150), "floor": 128, "beam": 12, "posts": [8, 142, 302, 424],
        "board": (20, 30, 128, 98), "window": (150, 24, 190, 82), "shaft": [(150, 82), (190, 82), (270, 128), (214, 128)],
        "table": (168, 100, 292), "lantern": (230, 52), "hearth": (318, 402), "hound": (296, 128),
        "barrel": (128, 128), "candle": (278, 100)}
TALL = {"size": (144, 256), "floor": 228, "beam": 14, "posts": [4, 140],
        "board": (8, 44, 86, 132), "window": (98, 40, 134, 108), "shaft": [(98, 108), (134, 108), (130, 228), (80, 228)],
        "table": (12, 196, 132), "lantern": (60, 140), "hearth": None, "hound": (96, 228),
        "barrel": None, "candle": (118, 196)}


def c(h):
    return hexc(h)[:3]


def shade(rgb, k):
    return tuple(int(v * (1 + k)) if k < 0 else int(v + (255 - v) * k) for v in rgb)


class Hall:
    def __init__(self, lay):
        self.L = lay
        self.w, self.h = lay["size"]
        self.yy, self.xx = np.mgrid[0:self.h, 0:self.w].astype(np.float64)
        self.D = np.tile(BAYER - 0.5, (self.h // 4 + 1, self.w // 4 + 1))[:self.h, :self.w][..., None]
        self.self_lit = np.zeros((self.h, self.w))
        r = random.Random("quest-hall-%d" % self.w)
        self.r = r
        self.notices = self._notices(r)
        self.base = self._draw(r)
        m = Image.new("L", (self.w, self.h), 0)
        ImageDraw.Draw(m).polygon(lay["shaft"], fill=255)
        self.shaft = np.asarray(m.filter(ImageFilter.GaussianBlur(6))).astype(np.float64) / 255
        self.motes = [(r.random(), r.random(), r.random()) for _ in range(36)]
        self.sparks = [(r.random(), r.random(), r.random()) for _ in range(14)]

    def blob(self, x, y, rx, ry):
        px, py = (self.xx - x) / rx, (self.yy - y) / ry
        g = np.clip(1 - np.sqrt(px * px + py * py), 0, 1)
        return g * g

    # ------------------------------------------------------------------ the room (unlit albedo)

    def _notices(self, r):
        x0, y0, x1, y1 = self.L["board"]
        out = []
        y = y0 + 6
        while y < y1 - 16:
            x = x0 + 5 + r.randint(0, 3)
            while x < x1 - 14:
                nw, nh = r.randint(12, 20), r.randint(14, 22)
                if x + nw > x1 - 4 or y + nh > y1 - 4:
                    break
                kind = r.choice(["text", "text", "text", "wanted", "seal", "map"])
                out.append({"x": x, "y": y + r.randint(-2, 2), "w": nw, "h": nh, "kind": kind,
                            "col": r.choice(["#e8dcc0", "#d8c8a0", "#f0e6cc", "#cdbb92"]),
                            "pin": r.choice(["#c23a3a", "#c9a040", "#3a6ac2"]), "ph": r.random(),
                            "lines": [r.randint(4, 12) for _ in range(6)]})
                x += nw + r.randint(2, 5)
            y += 24
        return out

    def _draw(self, r):
        L, w, h = self.L, self.w, self.h
        fl = L["floor"]
        img = Image.new("RGBA", (w, h))
        d = ImageDraw.Draw(img)
        # Plaster between timbers above, a stone footing below.
        d.rectangle([0, 0, w, fl], fill=c("#b4a284"))
        for _ in range(w * fl // 40):
            x, y = r.randint(0, w), r.randint(0, fl)
            d.point((x, y), fill=c(r.choice(["#a89678", "#c0b090", "#ab9a7c"])))
        stone_top = fl - 18
        for row, y in enumerate(range(stone_top, fl, 6)):
            for x in range(-(row % 2) * 7, w, 14):
                d.rectangle([x, y, x + 13, y + 5], fill=c(r.choice(["#6a645c", "#726b62", "#625c54"])))
                d.line([x, y, x + 13, y], fill=c("#857e74"))
        d.rectangle([0, 0, w, L["beam"]], fill=c("#3e2818"))  # the ceiling beam
        d.line([0, L["beam"], w, L["beam"]], fill=c("#5a3e26"))
        for px in L["posts"]:
            d.rectangle([px - 3, L["beam"], px + 3, stone_top], fill=c("#4a3020"))
            d.line([px + 2, L["beam"], px + 2, stone_top], fill=c("#6a4a30"))
        for px0, px1 in zip(L["posts"], L["posts"][1:]):  # braces
            if px1 - px0 > 60:
                d.line([px0 + 3, L["beam"] + 22, px0 + 22, L["beam"] + 1], fill=c("#4a3020"), width=3)
                d.line([px1 - 3, L["beam"] + 22, px1 - 22, L["beam"] + 1], fill=c("#4a3020"), width=3)
        for x in range(0, w, 24):  # floorboards
            pass
        d.rectangle([0, fl, w, h], fill=c("#6a4a2e"))
        for y in range(fl + 1, h, 5):
            d.line([0, y, w, y], fill=c("#563a22"))
            for x in range(r.randint(0, 30), w, r.randint(30, 50)):
                d.line([x, y, x, y + 4], fill=c("#4a301c"))
        # The quest board.
        bx0, by0, bx1, by1 = L["board"]
        d.rectangle([bx0 - 3, by0 - 3, bx1 + 3, by1 + 3], fill=c("#4a2e18"))
        d.rectangle([bx0, by0, bx1, by1], fill=c("#8a6a40"))
        for _ in range((bx1 - bx0) * (by1 - by0) // 12):
            d.point((r.randint(bx0, bx1), r.randint(by0, by1)), fill=c(r.choice(["#7a5a34", "#9a7a4c"])))
        d.rectangle([bx0 - 5, by0 - 9, bx1 + 5, by0 - 3], fill=c("#5a3a20"))  # its header plank
        tx = (bx0 + bx1) // 2
        d.text((tx - 15, by0 - 10), "QUESTS", fill=c("#e8c050")) if False else None
        for k in range(-14, 15, 4):  # carved letters, suggested
            d.rectangle([tx + k, by0 - 7, tx + k + 2, by0 - 5], fill=c("#c9a040"))
        # The window: daylight, far mountains, a castle; the clouds drift (drawn per frame).
        wx0, wy0, wx1, wy1 = L["window"]
        ww = wx1 - wx0
        d.rectangle([wx0 - 4, wy0 + ww // 2 - 4, wx1 + 4, wy1 + 4], fill=c("#6a645c"))
        d.pieslice([wx0 - 4, wy0 - 4, wx1 + 4, wy0 + ww + 4], 180, 360, fill=c("#6a645c"))
        self.win = Image.new("L", (w, h), 0)
        wm = ImageDraw.Draw(self.win)
        wm.rectangle([wx0, wy0 + ww // 2, wx1, wy1], fill=255)
        wm.pieslice([wx0, wy0, wx1, wy0 + ww], 180, 360, fill=255)
        self.win_a = np.asarray(self.win).astype(np.float64) / 255
        self.self_lit += self.win_a
        d.rectangle([wx0 - 6, wy1 + 2, wx1 + 6, wy1 + 5], fill=c("#7a7268"))  # the sill
        # The table, its map and things.
        tx0, top, tx1 = L["table"]
        d.rectangle([tx0, top, tx1, top + 4], fill=c("#6a4426"))
        d.line([tx0, top, tx1, top], fill=c("#8a6038"))
        for lx in (tx0 + 4, tx1 - 8):
            d.rectangle([lx, top + 5, lx + 4, fl + 2], fill=c("#4a2e18"))
        d.rectangle([tx0 + 4, top + 16, tx1 - 4, top + 18], fill=c("#4a2e18"))
        mx0, mx1 = tx0 + 16, tx0 + 16 + int((tx1 - tx0) * 0.55)
        d.polygon([(mx0, top - 1), (mx1, top - 1), (mx1 + 2, top + 12), (mx0 - 2, top + 13)], fill=c("#e0cfa4"))  # the map draped
        d.ellipse([mx0 - 4, top - 3, mx0 + 2, top + 1], fill=c("#c8b48a"))  # rolled end
        rr = random.Random(5)
        pts = [(mx0 + 3, top + 10)]
        for k in range(6):
            pts.append((pts[-1][0] + (mx1 - mx0 - 6) / 6, top + 3 + rr.randint(0, 8)))
        for i in range(0, len(pts) - 1):
            if i % 2 == 0:
                d.line([pts[i], pts[i + 1]], fill=c("#8a3a2a"))
        ex, ey = pts[-2]
        d.line([ex - 2, ey - 2, ex + 2, ey + 2], fill=c("#c23a3a"), width=2)  # X marks it
        d.line([ex - 2, ey + 2, ex + 2, ey - 2], fill=c("#c23a3a"), width=2)
        for k in range(3):  # little mountains and a river on it
            d.polygon([(mx0 + 8 + k * 7, top + 9), (mx0 + 11 + k * 7, top + 4), (mx0 + 14 + k * 7, top + 9)], fill=c("#8a7a5a"))
        d.line([mx1 - 14, top + 1, mx1 - 18, top + 12], fill=c("#5a7a9a"))
        cx_ = mx0 + (mx1 - mx0) // 2
        d.line([cx_, top - 14, cx_, top + 2], fill=c("#c8d0d8"), width=2)  # a dagger pinning it
        d.rectangle([cx_ - 3, top - 15, cx_ + 3, top - 14], fill=c("#c9a040"))
        d.rectangle([cx_ - 1, top - 20, cx_ + 1, top - 15], fill=c("#5a3a20"))
        d.ellipse([tx0 + 4, top - 5, tx0 + 10, top], fill=c("#2a2a3a"))  # inkwell and quill
        d.line([tx0 + 8, top - 4, tx0 + 13, top - 14], fill=c("#e8e4d8"))
        d.ellipse([mx1 + 6, top - 4, mx1 + 14, top], fill=c("#c9a040"))  # compass
        d.ellipse([mx1 + 8, top - 3, mx1 + 12, top - 1], fill=c("#e8e4d8"))
        if tx1 - tx0 > 100:
            d.rectangle([mx1 + 18, top - 9, mx1 + 25, top], fill=c("#8a6a40"))  # a tankard
            d.arc([mx1 + 23, top - 8, mx1 + 29, top - 3], 270, 90, fill=c("#6a4a2a"))
            d.line([mx1 + 18, top - 9, mx1 + 25, top - 9], fill=c("#e8e0c8"))
        cx, cy = L["candle"]
        d.rectangle([cx - 2, cy - 8, cx + 1, cy], fill=c("#e8dcc0"))
        d.line([cx - 3, cy, cx + 2, cy], fill=c("#8a6a3a"))
        # The hearth.
        if L["hearth"]:
            hx0, hx1 = L["hearth"]
            hc = (hx0 + hx1) // 2
            d.rectangle([hx0 + 10, L["beam"], hx1 - 10, 74], fill=c("#7a7268"))  # chimney breast
            d.rectangle([hx0, 74, hx1, fl], fill=c("#7a7268"))
            for row, y in enumerate(range(L["beam"], fl, 6)):
                for x in range(hx0 + (row % 2) * 6, hx1, 12):
                    if y < 74 and not (hx0 + 10 <= x <= hx1 - 12):
                        continue
                    d.line([x, y, x + 11, y], fill=c("#5e5850"))
                    d.line([x, y, x, y + 5], fill=c("#5e5850"))
            d.rectangle([hx0 - 4, 72, hx1 + 4, 77], fill=c("#5a3a20"))  # the mantel
            d.line([hx0 - 4, 72, hx1 + 4, 72], fill=c("#7a5636"))
            d.rectangle([hx0 + 14, 86, hx1 - 14, fl], fill=c("#1a1210"))  # the opening
            d.pieslice([hx0 + 14, 80, hx1 - 14, 94], 180, 360, fill=c("#1a1210"))
            for k in (-1, 1):  # logs
                d.line([hc - 14, fl - 3 + k, hc + 14, fl - 5 - k], fill=c("#4a2e18"), width=3)
            d.line([hc, 86, hc, 96], fill=c("#2a2a2a"))  # the kettle on its hook
            d.ellipse([hc - 7, 96, hc + 7, 106], fill=c("#3a3a3e"))
            d.line([hc + 6, 99, hc + 11, 96], fill=c("#3a3a3e"), width=2)
            d.arc([hc - 5, 92, hc + 5, 100], 180, 360, fill=c("#2a2a2e"))
            for k in (-1, 1):  # antlers over the mantel
                d.line([hc, 52, hc + k * 16, 40], fill=c("#d8c8a8"), width=2)
                d.line([hc + k * 8, 46, hc + k * 10, 36], fill=c("#d8c8a8"))
                d.line([hc + k * 14, 42, hc + k * 20, 36], fill=c("#d8c8a8"))
            d.ellipse([hc - 4, 50, hc + 4, 58], fill=c("#6a4a2a"))
            for k in (-1, 1):  # crossed swords
                d.line([hc - 18 * k, 70, hc + 12 * k, 56], fill=c("#c8d0d8"), width=2)
                d.line([hc - 14 * k, 64, hc - 12 * k, 70], fill=c("#c9a040"), width=2)
        if L["barrel"]:
            bx, by = L["barrel"]
            d.rectangle([bx, by - 20, bx + 14, by], fill=c("#7a5030"))
            for y in (by - 17, by - 4):
                d.line([bx, y, bx + 14, y], fill=c("#4a4a4a"), width=2)
            d.rectangle([bx + 16, by - 12, bx + 30, by], fill=c("#8a6a40"))  # a crate
            d.line([bx + 16, by - 12, bx + 30, by], fill=c("#6a4a2a"))
            d.line([bx - 6, by, bx + 2, by - 34], fill=c("#6a4a2a"), width=2)  # a staff leant on it
            d.ellipse([bx + 0, by - 38, bx + 5, by - 33], fill=c("#5ac0d8"))
        # Self-lit (window done above): the candle flame, the fire, the lantern are drawn per frame.
        return np.asarray(img.convert("RGB")).astype(np.float64)

    # ------------------------------------------------------------------ a frame

    def frame(self, t):
        L, w, h = self.L, self.w, self.h
        fl = L["floor"]
        img = Image.fromarray(self.base.astype(np.uint8), "RGB").convert("RGBA")
        d = ImageDraw.Draw(img)
        # The window's view: sky, clouds drifting across once a loop, mountains, a castle.
        wx0, wy0, wx1, wy1 = L["window"]
        view = Image.new("RGBA", (w, h))
        vd = ImageDraw.Draw(view)
        for y in range(wy0, wy1 + 1):
            k = (y - wy0) / (wy1 - wy0)
            vd.line([wx0, y, wx1, y], fill=(int(120 + 110 * k), int(170 + 60 * k), int(230 - 10 * k)))
        ww = wx1 - wx0
        for j, (cy, cw) in enumerate(((wy0 + 14, 14), (wy0 + 26, 10))):
            cx = wx0 + ((j * (ww + 30) / 2 + t * (ww + 30)) % (ww + 30)) - 15
            vd.ellipse([cx - cw, cy - 3, cx + cw, cy + 3], fill=(240, 244, 250))
            vd.ellipse([cx - cw / 2, cy - 6, cx + cw / 2, cy + 1], fill=(250, 252, 255))
        my = wy1 - 18
        vd.polygon([(wx0, wy1), (wx0, my + 6), (wx0 + 10, my - 4), (wx0 + 20, my + 4), (wx0 + 30, my - 8), (wx1, my + 2), (wx1, wy1)], fill=(110, 130, 170))
        vd.polygon([(wx0 + 6, my - 1), (wx0 + 10, my - 4), (wx0 + 13, my - 1)], fill=(240, 244, 250))
        vd.polygon([(wx0 + 26, my - 5), (wx0 + 30, my - 8), (wx0 + 33, my - 5)], fill=(240, 244, 250))
        vd.rectangle([wx0, wy1 - 6, wx1, wy1], fill=(90, 130, 80))
        cx = wx0 + int(ww * 0.62)
        vd.rectangle([cx, wy1 - 14, cx + 8, wy1 - 6], fill=(150, 150, 160))  # the castle
        for k in (cx - 1, cx + 7):
            vd.rectangle([k, wy1 - 18, k + 2, wy1 - 6], fill=(140, 140, 152))
        vd.point((cx + 8, wy1 - 21), fill=(200, 60, 60))
        view.putalpha(self.win)
        img.alpha_composite(view)
        d = ImageDraw.Draw(img)
        d.line([(wx0 + wx1) // 2, wy0, (wx0 + wx1) // 2, wy1], fill=c("#4a3a2a"), width=2)  # mullions
        d.line([wx0, (wy0 + wy1) // 2 + 6, wx1, (wy0 + wy1) // 2 + 6], fill=c("#4a3a2a"), width=2)
        # The notices, fluttering in the draught.
        for n in self.notices:
            x, y, nw, nh = n["x"], n["y"], n["w"], n["h"]
            lift = math.sin(TAU * (t * 2 + n["ph"]))
            col = c(n["col"])
            d.rectangle([x + 1, y + 1, x + nw + 1, y + nh + 1], fill=c("#5a4028"))  # its shadow
            d.rectangle([x, y, x + nw, y + nh], fill=col)
            if lift > 0.4:  # its bottom corner lifts
                d.polygon([(x + nw - 5, y + nh), (x + nw, y + nh - 5), (x + nw, y + nh)], fill=c("#8a6a40"))
                d.polygon([(x + nw - 5, y + nh), (x + nw, y + nh - 5), (x + nw - 4, y + nh - 4)], fill=shade(col, -0.2))
            kind = n["kind"]
            if kind == "wanted":
                d.rectangle([x + 2, y + 2, x + nw - 2, y + 4], fill=c("#6a2a1a"))
                d.ellipse([x + nw // 2 - 4, y + 6, x + nw // 2 + 4, y + 14], fill=c("#9a8a6a"))
                d.point((x + nw // 2 - 2, y + 9), fill=c("#3a2a1a"))
                d.point((x + nw // 2 + 2, y + 9), fill=c("#3a2a1a"))
                d.line([x + 3, y + nh - 4, x + nw - 3, y + nh - 4], fill=c("#8a6a3a"))
            elif kind == "map":
                d.line([x + 2, y + nh - 4, x + nw // 2, y + 5, x + nw - 3, y + nh // 2], fill=c("#8a3a2a"))
                d.point((x + nw - 3, y + nh // 2), fill=c("#c23a3a"))
            else:
                for i, ln in enumerate(n["lines"]):
                    yy = y + 4 + i * 3
                    if yy < y + nh - 2:
                        d.line([x + 2, yy, x + 2 + min(ln, nw - 4), yy], fill=c("#7a6a50"))
                if kind == "seal":
                    d.ellipse([x + nw // 2 - 2, y + nh - 6, x + nw // 2 + 2, y + nh - 2], fill=c("#b02a2a"))
            d.ellipse([x + nw // 2 - 1, y - 1, x + nw // 2 + 1, y + 1], fill=c(n["pin"]))
        # The hound by the fire, breathing.
        hx, hy = L["hound"]
        br = 1 if math.sin(TAU * t) > 0 else 0
        d.ellipse([hx, hy - 9 - br, hx + 30, hy], fill=c("#7a5a3a"))
        d.ellipse([hx + 4, hy - 7 - br, hx + 26, hy - 2], fill=c("#8a6a46"))
        d.ellipse([hx - 8, hy - 7, hx + 4, hy], fill=c("#7a5a3a"))  # its head on its paws
        d.line([hx - 9, hy - 1, hx + 2, hy - 1], fill=c("#6a4a2e"))
        d.point((hx - 5, hy - 4), fill=c("#1a1410"))
        ear = 1 if (t * 4) % 1 < 0.12 and int(t * 4) == 2 else 0
        d.polygon([(hx - 3, hy - 7), (hx + 2, hy - 7 - ear), (hx + 2, hy - 2)], fill=c("#5a3e26"))
        d.line([hx + 30, hy - 2, hx + 36, hy - 5], fill=c("#7a5a3a"), width=2)  # tail
        # The lantern on its chain, swaying.
        lx, ly = L["lantern"]
        sw = math.sin(TAU * t) * 0.12
        ox, oy = lx + (ly - L["beam"]) * math.sin(sw), L["beam"] + (ly - L["beam"]) * math.cos(sw)
        d.line([lx, L["beam"], ox, oy], fill=c("#2a2a2a"))
        d.polygon([(ox - 5, oy), (ox + 5, oy), (ox + 4, oy + 10), (ox - 4, oy + 10)], fill=c("#3a3a3e"))
        d.rectangle([ox - 3, oy + 2, ox + 3, oy + 8], fill=c("#ffd890"))
        d.polygon([(ox - 6, oy), (ox, oy - 4), (ox + 6, oy)], fill=c("#2a2a2e"))
        base = np.asarray(img.convert("RGB")).astype(np.float64)
        # Light.
        f1 = 0.85 + 0.1 * math.sin(TAU * (t * 3)) + 0.05 * math.sin(TAU * (t * 7))
        Lf = np.zeros((h, w, 3)) + np.array((0.42, 0.38, 0.36))
        Lf += (self.shaft * 0.75)[..., None] * DAY
        Lf += (self.blob((wx0 + wx1) / 2, (wy0 + wy1) / 2, 50, 50) * 0.35)[..., None] * DAY
        if L["hearth"]:
            hc = sum(L["hearth"]) / 2
            Lf += (self.blob(hc, fl - 10, 140, 80) * 1.1 * f1)[..., None] * FIRE
            Lf += (self.blob(hc, fl - 10, 40, 30) * 0.6 * f1)[..., None] * FIRE
        else:  # the hearth off to the right in portrait: its glow from the edge
            Lf += (self.blob(w + 10, fl - 20, 90, 90) * 1.0 * f1)[..., None] * FIRE
        cx, cy = L["candle"]
        f2 = 0.85 + 0.15 * math.sin(TAU * (t * 4 + 0.3))
        Lf += (self.blob(cx, cy - 10, 40, 30) * 0.8 * f2)[..., None] * CANDLE
        Lf += (self.blob(ox, oy + 6, 70, 55) * 0.85)[..., None] * CANDLE
        rgb = base * Lf
        sl = self.self_lit[..., None]
        lant = np.zeros((h, w))
        lant[int(oy + 2):int(oy + 9), int(ox - 3):int(ox + 4)] = 1
        sl = np.clip(sl + lant[..., None], 0, 1)
        rgb = rgb * (1 - sl) + base * 1.05 * sl
        x = np.clip(rgb, 0, 255) / 255 * LEVELS + self.D
        out = Image.fromarray((np.clip(np.floor(x + 0.5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8), "RGB").convert("RGBA")
        lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        # Fire, sparks and the kettle's steam.
        if L["hearth"]:
            hc = sum(L["hearth"]) // 2
            for col, hmax, shrink in (("#c8501a", 20, 0), ("#f08a24", 14, 2), ("#ffd060", 8, 5)):
                for k in range(-14 + shrink, 15 - shrink, 3):
                    hh = hmax * (0.6 + 0.4 * math.sin(TAU * (t * 3 + k * 0.11 + shrink * 0.07)))
                    lean = 1.5 * math.sin(TAU * (t * 2 + k * 0.05))
                    d.polygon([(hc + k - 2, fl - 3), (hc + k + lean, fl - 3 - hh), (hc + k + 2, fl - 3)], fill=c(col))
            for u, v, ph in self.sparks:
                p = (v + t * 2) % 1
                d.point((hc + (u - 0.5) * 24 + 4 * math.sin(TAU * (p + ph)), fl - 12 - p * 34), fill=(255, 200, 90, int(255 * (1 - p))))
            for s in range(4):  # steam from the kettle's spout
                p = (t + s / 4) % 1
                rr = 1 + p * 3
                sx, sy = hc + 12 + p * 4, 94 - p * 14
                d.ellipse([sx - rr, sy - rr, sx + rr, sy + rr], fill=(220, 220, 220, int(90 * (1 - p))))
        cx, cy = L["candle"]
        fk = math.sin(TAU * (t * 4))
        d.polygon([(cx - 2, cy - 8), (cx + (1 if fk > 0.5 else 0) - 0.5, cy - 13 - (1 if fk > 0 else 0)), (cx + 1, cy - 8)], fill=(255, 210, 110))
        d.point((cx - 0.5, cy - 10), fill=(255, 250, 220))
        # Dust in the shaft.
        (ax, ay), (bx, by) = L["shaft"][0], L["shaft"][3]
        for u, v, ph in self.motes:
            p = (v + t) % 1
            yy = ay + p * (by - ay)
            xx = ax + u * (L["shaft"][1][0] - ax) + p * (L["shaft"][2][0] - L["shaft"][1][0]) * 0.8 + 2 * math.sin(TAU * (t + ph))
            if 0 <= xx < w and 0 <= yy < h and self.shaft[int(yy), int(xx)] > 0.3 and math.sin(TAU * (t * 2 + ph * 3)) > 0:
                d.point((xx, yy), fill=(255, 250, 230, 200))
        out.alpha_composite(lay)
        e = np.clip(np.minimum(np.minimum(self.xx, self.yy), np.minimum(w - 1 - self.xx, h - 1 - self.yy)) / 18, 0, 1)
        out.putalpha(Image.fromarray(((e * e * (3 - 2 * e)) * 255).astype(np.uint8), "L"))
        return out


def flat(img):
    bg = Image.new("RGBA", img.size, (18, 16, 14, 255))
    bg.alpha_composite(img)
    return bg.convert("RGB")


def gif(frames, scale, name):
    big = [flat(f).resize((f.width * scale, f.height * scale), Image.NEAREST) for f in frames]
    big[0].save(os.path.join(OUT, name), save_all=True, append_images=big[1:], duration=1000 // FPS, loop=0, disposal=1)


def in_panel(frame):
    """A rough sketch of the Questing page over it (2x): the quest list on the left, the picked quest on the right,
    both frosted cards, the scene at the skill pages' strength behind."""
    w, h = 900, 380
    bg = Image.new("RGB", (w, h), (24, 21, 18))
    sc = flat(frame).resize((w, int(frame.height * w / frame.width)), Image.NEAREST)
    sc = Image.blend(Image.new("RGB", sc.size, (24, 21, 18)), sc, 0.82)
    bg.paste(sc, (0, h - sc.height))
    blur = sc.filter(ImageFilter.GaussianBlur(10))
    d = ImageDraw.Draw(bg)
    for i in range(6):  # the list
        y = 16 + i * 58
        box = (16, y, 300, y + 48)
        bg.paste(Image.blend(blur.crop((box[0], box[1] - (h - sc.height), box[2], box[3] - (h - sc.height))),
                             Image.new("RGB", (box[2] - box[0], box[3] - box[1]), (30, 26, 22)), 0.55), box[:2])
        d.rectangle(box, outline=(201, 160, 64))
        d.rectangle([box[0] + 8, y + 10, box[0] + 36, y + 38], fill=(70, 58, 40), outline=(201, 160, 64))
        d.rectangle([box[0] + 46, y + 12, box[0] + 180, y + 18], fill=(220, 200, 160))
        d.rectangle([box[0] + 46, y + 28, box[0] + 120, y + 32], fill=(140, 124, 100))
    box = (330, 16, 884, 364)  # the picked quest
    bg.paste(Image.blend(blur.crop((box[0], box[1] - (h - sc.height), box[2], box[3] - (h - sc.height))),
                         Image.new("RGB", (box[2] - box[0], box[3] - box[1]), (30, 26, 22)), 0.55), box[:2])
    d.rectangle(box, outline=(201, 160, 64))
    d.rectangle([box[0] + 160, box[1] + 10, box[2] - 160, box[1] + 30], fill=(90, 62, 36), outline=(201, 160, 64))
    for i in range(6):
        d.rectangle([box[0] + 20, box[1] + 60 + i * 22, box[0] + 20 + (420 if i % 3 else 300), box[1] + 66 + i * 22], fill=(200, 184, 150))
    d.rectangle([box[2] - 150, box[3] - 50, box[2] - 20, box[3] - 20], fill=(201, 160, 64))
    return bg


def main():
    wide, tall = Hall(WIDE), Hall(TALL)
    wf = [wide.frame(i / N) for i in range(N)]
    tf = [tall.frame(i / N) for i in range(N)]
    gif(wf, 2, "questing-hall.gif")
    gif(tf, 2, "questing-hall-tall.gif")
    flat(wf[5]).resize((864, 300), Image.NEAREST).save(os.path.join(OUT, "0-hall.png"))
    flat(tf[5]).resize((288, 512), Image.NEAREST).save(os.path.join(OUT, "1-hall-tall.png"))
    in_panel(wf[5]).save(os.path.join(OUT, "2-behind-the-quests-sketch.png"))

    def b64(n):
        return base64.b64encode(open(os.path.join(OUT, n), "rb").read()).decode()
    html = ('<!DOCTYPE html><html><head><meta charset="utf-8"><title>Questing - living light</title><style>'
            'body{background:#0d0b09;color:#d8c8a8;font-family:sans-serif;margin:16px}'
            'img{image-rendering:pixelated;margin:8px 8px 20px 0;max-width:100%%}</style></head><body>'
            '<h3>The guild hall (2x)</h3><img src="data:image/gif;base64,%s"><img src="data:image/gif;base64,%s">'
            '<h3>Behind the quests (sketch)</h3><img src="data:image/png;base64,%s"></body></html>'
            % (b64("questing-hall.gif"), b64("questing-hall-tall.gif"), b64("2-behind-the-quests-sketch.png")))
    with open(os.path.join(OUT, "preview.html"), "w") as fh:
        fh.write(html)


if __name__ == "__main__":
    main()
