"""Questing's guild hall in "living light" (mockups/questing-living): a quest board of pinned notices, an arched window
onto mountains and a castle, a table with a map pinned by a dagger, a hearth with a kettle, antlers and crossed swords,
a hound asleep by the fire and a lantern hanging from the beam. Drawn unlit, lit per pixel by the window's daylight
shaft, the hearth, the candle and the lantern, ordered-dithered per channel (11 levels), as 4 s loops, wide (480x270,
the Daily hall's size: the page has no work scene above it, so it is close to 16:9 and a wider room would crop at the
sides) and tall for portrait (144x256). backdrops.py writes them as "questing_living" (+ "_portrait"), played behind the
Questing page (QuestsPanel.Living). Where the page crops the top, it fades too ("fadetop", BackdropFx.cs).

Only + - * / sqrt on numpy, so the art check matches on any CPU.
"""

import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .backdrop_styles import BAYER
from .core import hexc

N, FPS = 48, 12
TAU = math.tau
LEVELS = 11
FEATHER = 18  # px the edges fade over
FIRE = np.array((1.0, 0.6, 0.3))
CANDLE = np.array((1.0, 0.76, 0.48))
DAY = np.array((0.92, 0.96, 1.0))

# "k": the furniture's size (1: as drawn in the tall room).
WIDE = {"size": (480, 270), "k": 1.3, "floor": 240, "beam": 20, "posts": [8, 172, 336, 472],
        "board": (26, 82, 156, 186), "window": (190, 72, 244, 160), "shaft": [(190, 160), (244, 160), (318, 240), (246, 240)],
        "table": (180, 203, 326), "lantern": (290, 104), "hearth": (350, 460), "hound": (316, 240),
        "barrel": (92, 240), "candle": (312, 203)}
TALL = {"size": (144, 256), "k": 1, "floor": 228, "beam": 14, "posts": [4, 140],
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
        k = lay["k"]
        self.S = (lambda v: v) if k == 1 else (lambda v: int(math.floor(v * k + 0.5)))  # a furniture size in this room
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
        S = self.S
        x0, y0, x1, y1 = self.L["board"]
        out = []
        y = y0 + S(6)
        while y < y1 - S(16):
            x = x0 + S(5) + r.randint(0, 3)
            while x < x1 - S(14):
                nw, nh = S(r.randint(12, 20)), S(r.randint(14, 22))
                if x + nw > x1 - 4 or y + nh > y1 - 4:
                    break
                kind = r.choice(["text", "text", "text", "wanted", "seal", "map"])
                out.append({"x": x, "y": y + r.randint(-2, 2), "w": nw, "h": nh, "kind": kind,
                            "col": r.choice(["#e8dcc0", "#d8c8a0", "#f0e6cc", "#cdbb92"]),
                            "pin": r.choice(["#c23a3a", "#c9a040", "#3a6ac2"]), "ph": r.random(),
                            "lines": [S(r.randint(4, 12)) for _ in range(6)]})
                x += nw + r.randint(2, 5)
            y += S(24)
        return out

    def _draw(self, r):
        L, w, h, S = self.L, self.w, self.h, self.S
        fl = L["floor"]
        img = Image.new("RGBA", (w, h))
        d = ImageDraw.Draw(img)
        # Plaster between timbers above, a stone footing below.
        d.rectangle([0, 0, w, fl], fill=c("#b4a284"))
        for _ in range(w * fl // 40):
            x, y = r.randint(0, w), r.randint(0, fl)
            d.point((x, y), fill=c(r.choice(["#a89678", "#c0b090", "#ab9a7c"])))
        stone_top = fl - S(18)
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
                d.line([px0 + 3, L["beam"] + S(22), px0 + S(22), L["beam"] + 1], fill=c("#4a3020"), width=3)
                d.line([px1 - 3, L["beam"] + S(22), px1 - S(22), L["beam"] + 1], fill=c("#4a3020"), width=3)
        d.rectangle([0, fl, w, h], fill=c("#6a4a2e"))
        for y in range(fl + 1, h, 5):
            d.line([0, y, w, y], fill=c("#563a22"))
            for x in range(r.randint(0, 30), w, r.randint(30, 50)):
                d.line([x, y, x, y + 4], fill=c("#4a301c"))
        # The quest board.
        bx0, by0, bx1, by1 = L["board"]
        d.rectangle([bx0 - S(3), by0 - S(3), bx1 + S(3), by1 + S(3)], fill=c("#4a2e18"))
        d.rectangle([bx0, by0, bx1, by1], fill=c("#8a6a40"))
        for _ in range((bx1 - bx0) * (by1 - by0) // 12):
            d.point((r.randint(bx0, bx1), r.randint(by0, by1)), fill=c(r.choice(["#7a5a34", "#9a7a4c"])))
        d.rectangle([bx0 - S(5), by0 - S(9), bx1 + S(5), by0 - S(3)], fill=c("#5a3a20"))  # its header plank
        tx = (bx0 + bx1) // 2
        for k in range(-14, 15, 4):  # carved letters, suggested
            d.rectangle([tx + S(k), by0 - S(7), tx + S(k) + 2, by0 - S(5)], fill=c("#c9a040"))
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
        d.rectangle([tx0, top, tx1, top + S(4)], fill=c("#6a4426"))
        d.line([tx0, top, tx1, top], fill=c("#8a6038"))
        for lx in (tx0 + S(4), tx1 - S(8)):
            d.rectangle([lx, top + S(5), lx + S(4), fl + S(2)], fill=c("#4a2e18"))
        d.rectangle([tx0 + S(4), top + S(16), tx1 - S(4), top + S(18)], fill=c("#4a2e18"))
        mx0, mx1 = tx0 + S(16), tx0 + S(16) + int((tx1 - tx0) * 0.55)
        d.polygon([(mx0, top - S(1)), (mx1, top - S(1)), (mx1 + S(2), top + S(12)), (mx0 - S(2), top + S(13))], fill=c("#e0cfa4"))  # the map draped
        d.ellipse([mx0 - S(4), top - S(3), mx0 + S(2), top + S(1)], fill=c("#c8b48a"))  # rolled end
        rr = random.Random(5)
        pts = [(mx0 + S(3), top + S(10))]
        for k in range(6):
            pts.append((pts[-1][0] + (mx1 - mx0 - S(6)) / 6, top + S(3) + rr.randint(0, 8)))
        for i in range(0, len(pts) - 1):
            if i % 2 == 0:
                d.line([pts[i], pts[i + 1]], fill=c("#8a3a2a"))
        ex, ey = pts[-2]
        d.line([ex - S(2), ey - S(2), ex + S(2), ey + S(2)], fill=c("#c23a3a"), width=S(2))  # X marks it
        d.line([ex - S(2), ey + S(2), ex + S(2), ey - S(2)], fill=c("#c23a3a"), width=S(2))
        for k in range(3):  # little mountains and a river on it
            d.polygon([(mx0 + S(8) + k * S(7), top + S(9)), (mx0 + S(11) + k * S(7), top + S(4)), (mx0 + S(14) + k * S(7), top + S(9))], fill=c("#8a7a5a"))
        d.line([mx1 - S(14), top + S(1), mx1 - S(18), top + S(12)], fill=c("#5a7a9a"))
        cx_ = mx0 + (mx1 - mx0) // 2
        d.line([cx_, top - S(14), cx_, top + S(2)], fill=c("#c8d0d8"), width=S(2))  # a dagger pinning it
        d.rectangle([cx_ - S(3), top - S(15), cx_ + S(3), top - S(14)], fill=c("#c9a040"))
        d.rectangle([cx_ - S(1), top - S(20), cx_ + S(1), top - S(15)], fill=c("#5a3a20"))
        d.ellipse([tx0 + S(4), top - S(5), tx0 + S(10), top], fill=c("#2a2a3a"))  # inkwell and quill
        d.line([tx0 + S(8), top - S(4), tx0 + S(13), top - S(14)], fill=c("#e8e4d8"))
        d.ellipse([mx1 + S(6), top - S(4), mx1 + S(14), top], fill=c("#c9a040"))  # compass
        d.ellipse([mx1 + S(8), top - S(3), mx1 + S(12), top - S(1)], fill=c("#e8e4d8"))
        if tx1 - tx0 > 100:
            d.rectangle([mx1 + S(18), top - S(9), mx1 + S(25), top], fill=c("#8a6a40"))  # a tankard
            d.arc([mx1 + S(23), top - S(8), mx1 + S(29), top - S(3)], 270, 90, fill=c("#6a4a2a"))
            d.line([mx1 + S(18), top - S(9), mx1 + S(25), top - S(9)], fill=c("#e8e0c8"))
        cx, cy = L["candle"]
        d.rectangle([cx - S(2), cy - S(8), cx + S(1), cy], fill=c("#e8dcc0"))
        d.line([cx - S(3), cy, cx + S(2), cy], fill=c("#8a6a3a"))
        # The hearth.
        if L["hearth"]:
            hx0, hx1 = L["hearth"]
            hc = (hx0 + hx1) // 2
            my = fl - S(56)  # the mantel
            d.rectangle([hx0 + S(10), L["beam"], hx1 - S(10), my + 2], fill=c("#7a7268"))  # chimney breast
            d.rectangle([hx0, my + 2, hx1, fl], fill=c("#7a7268"))
            for row, y in enumerate(range(L["beam"], fl, 6)):
                for x in range(hx0 + (row % 2) * 6, hx1, 12):
                    if y < my + 2 and not (hx0 + S(10) <= x <= hx1 - S(10) - 2):
                        continue
                    end = min(x + 11, hx1 - S(10) if y < my + 2 else hx1)
                    d.line([x, y, end, y], fill=c("#5e5850"))
                    d.line([x, y, x, y + 5], fill=c("#5e5850"))
            d.rectangle([hx0 - 4, my, hx1 + 4, my + S(5)], fill=c("#5a3a20"))
            d.line([hx0 - 4, my, hx1 + 4, my], fill=c("#7a5636"))
            d.rectangle([hx0 + S(14), fl - S(42), hx1 - S(14), fl], fill=c("#1a1210"))  # the opening
            d.pieslice([hx0 + S(14), fl - S(48), hx1 - S(14), fl - S(34)], 180, 360, fill=c("#1a1210"))
            for k in (-1, 1):  # logs
                d.line([hc - S(14), fl - 3 + k, hc + S(14), fl - 5 - k], fill=c("#4a2e18"), width=S(3))
            ky = fl - S(32)  # the kettle on its hook
            d.line([hc, fl - S(42), hc, ky], fill=c("#2a2a2a"))
            d.ellipse([hc - S(7), ky, hc + S(7), ky + S(10)], fill=c("#3a3a3e"))
            d.line([hc + S(6), ky + S(3), hc + S(11), ky], fill=c("#3a3a3e"), width=S(2))
            d.arc([hc - S(5), ky - S(4), hc + S(5), ky + S(4)], 180, 360, fill=c("#2a2a2e"))
            for k in (-1, 1):  # antlers over the mantel
                d.line([hc, my - S(20), hc + k * S(16), my - S(32)], fill=c("#d8c8a8"), width=S(2))
                d.line([hc + k * S(8), my - S(26), hc + k * S(10), my - S(36)], fill=c("#d8c8a8"))
                d.line([hc + k * S(14), my - S(30), hc + k * S(20), my - S(36)], fill=c("#d8c8a8"))
            d.ellipse([hc - S(4), my - S(22), hc + S(4), my - S(14)], fill=c("#6a4a2a"))
            for k in (-1, 1):  # crossed swords
                d.line([hc - S(18) * k, my - S(2), hc + S(12) * k, my - S(16)], fill=c("#c8d0d8"), width=S(2))
                d.line([hc - S(14) * k, my - S(8), hc - S(12) * k, my - S(2)], fill=c("#c9a040"), width=S(2))
        if L["barrel"]:
            bx, by = L["barrel"]
            d.rectangle([bx, by - S(20), bx + S(14), by], fill=c("#7a5030"))
            for y in (by - S(17), by - S(4)):
                d.line([bx, y, bx + S(14), y], fill=c("#4a4a4a"), width=S(2))
            d.rectangle([bx + S(16), by - S(12), bx + S(30), by], fill=c("#8a6a40"))  # a crate
            d.line([bx + S(16), by - S(12), bx + S(30), by], fill=c("#6a4a2a"))
            d.line([bx - S(6), by, bx + S(2), by - S(34)], fill=c("#6a4a2a"), width=S(2))  # a staff leant on it
            d.ellipse([bx + 0, by - S(38), bx + S(5), by - S(33)], fill=c("#5ac0d8"))
        # Self-lit (window done above): the candle flame, the fire, the lantern are drawn per frame.
        return np.asarray(img.convert("RGB")).astype(np.float64)

    # ------------------------------------------------------------------ a frame

    def frame(self, t):
        L, w, h, S = self.L, self.w, self.h, self.S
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
        for j, (cy, cw) in enumerate(((wy0 + S(14), 14), (wy0 + S(26), 10))):
            cx = wx0 + ((j * (ww + S(30)) / 2 + t * (ww + S(30))) % (ww + S(30))) - S(15)
            vd.ellipse([cx - cw, cy - S(3), cx + cw, cy + S(3)], fill=(240, 244, 250))
            vd.ellipse([cx - cw / 2, cy - S(6), cx + cw / 2, cy + S(1)], fill=(250, 252, 255))
        my = wy1 - S(18)
        vd.polygon([(wx0, wy1), (wx0, my + S(6)), (wx0 + S(10), my - S(4)), (wx0 + S(20), my + S(4)), (wx0 + S(30), my - S(8)), (wx1, my + S(2)), (wx1, wy1)], fill=(110, 130, 170))
        vd.polygon([(wx0 + S(6), my - S(1)), (wx0 + S(10), my - S(4)), (wx0 + S(13), my - S(1))], fill=(240, 244, 250))
        vd.polygon([(wx0 + S(26), my - S(5)), (wx0 + S(30), my - S(8)), (wx0 + S(33), my - S(5))], fill=(240, 244, 250))
        vd.rectangle([wx0, wy1 - S(6), wx1, wy1], fill=(90, 130, 80))
        cx = wx0 + int(ww * 0.62)
        vd.rectangle([cx, wy1 - S(14), cx + S(8), wy1 - S(6)], fill=(150, 150, 160))  # the castle
        for k in (cx - S(1), cx + S(7)):
            vd.rectangle([k, wy1 - S(18), k + S(2), wy1 - S(6)], fill=(140, 140, 152))
        vd.point((cx + S(8), wy1 - S(21)), fill=(200, 60, 60))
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
            d.rectangle([x + S(1), y + S(1), x + nw + S(1), y + nh + S(1)], fill=c("#5a4028"))  # its shadow
            d.rectangle([x, y, x + nw, y + nh], fill=col)
            if lift > 0.4:  # its bottom corner lifts
                d.polygon([(x + nw - S(5), y + nh), (x + nw, y + nh - S(5)), (x + nw, y + nh)], fill=c("#8a6a40"))
                d.polygon([(x + nw - S(5), y + nh), (x + nw, y + nh - S(5)), (x + nw - S(4), y + nh - S(4))], fill=shade(col, -0.2))
            kind = n["kind"]
            if kind == "wanted":
                d.rectangle([x + S(2), y + S(2), x + nw - S(2), y + S(4)], fill=c("#6a2a1a"))
                d.ellipse([x + nw // 2 - S(4), y + S(6), x + nw // 2 + S(4), y + S(14)], fill=c("#9a8a6a"))
                d.point((x + nw // 2 - S(2), y + S(9)), fill=c("#3a2a1a"))
                d.point((x + nw // 2 + S(2), y + S(9)), fill=c("#3a2a1a"))
                d.line([x + S(3), y + nh - S(4), x + nw - S(3), y + nh - S(4)], fill=c("#8a6a3a"))
            elif kind == "map":
                d.line([x + S(2), y + nh - S(4), x + nw // 2, y + S(5), x + nw - S(3), y + nh // 2], fill=c("#8a3a2a"))
                d.point((x + nw - S(3), y + nh // 2), fill=c("#c23a3a"))
            else:
                for i, ln in enumerate(n["lines"]):
                    yy = y + S(4) + i * S(3)
                    if yy < y + nh - S(2):
                        d.line([x + S(2), yy, x + S(2) + min(ln, nw - S(4)), yy], fill=c("#7a6a50"))
                if kind == "seal":
                    d.ellipse([x + nw // 2 - S(2), y + nh - S(6), x + nw // 2 + S(2), y + nh - S(2)], fill=c("#b02a2a"))
            d.ellipse([x + nw // 2 - S(1), y - S(1), x + nw // 2 + S(1), y + S(1)], fill=c(n["pin"]))
        # The hound by the fire, breathing.
        hx, hy = L["hound"]
        br = 1 if math.sin(TAU * t) > 0 else 0
        d.ellipse([hx, hy - S(9) - br, hx + S(30), hy], fill=c("#7a5a3a"))
        d.ellipse([hx + S(4), hy - S(7) - br, hx + S(26), hy - S(2)], fill=c("#8a6a46"))
        d.ellipse([hx - S(8), hy - S(7), hx + S(4), hy], fill=c("#7a5a3a"))  # its head on its paws
        d.line([hx - S(9), hy - S(1), hx + S(2), hy - S(1)], fill=c("#6a4a2e"))
        d.point((hx - S(5), hy - S(4)), fill=c("#1a1410"))
        ear = 1 if (t * 4) % 1 < 0.12 and int(t * 4) == 2 else 0
        d.polygon([(hx - S(3), hy - S(7)), (hx + S(2), hy - S(7) - ear), (hx + S(2), hy - S(2))], fill=c("#5a3e26"))
        d.line([hx + S(30), hy - S(2), hx + S(36), hy - S(5)], fill=c("#7a5a3a"), width=S(2))  # tail
        # The lantern on its chain, swaying.
        lx, ly = L["lantern"]
        sw = math.sin(TAU * t) * 0.12
        ox, oy = lx + (ly - L["beam"]) * math.sin(sw), L["beam"] + (ly - L["beam"]) * math.cos(sw)
        d.line([lx, L["beam"], ox, oy], fill=c("#2a2a2a"))
        d.polygon([(ox - S(5), oy), (ox + S(5), oy), (ox + S(4), oy + S(10)), (ox - S(4), oy + S(10))], fill=c("#3a3a3e"))
        d.rectangle([ox - S(3), oy + S(2), ox + S(3), oy + S(8)], fill=c("#ffd890"))
        d.polygon([(ox - S(6), oy), (ox, oy - S(4)), (ox + S(6), oy)], fill=c("#2a2a2e"))
        base = np.asarray(img.convert("RGB")).astype(np.float64)
        # Light.
        f1 = 0.85 + 0.1 * math.sin(TAU * (t * 3)) + 0.05 * math.sin(TAU * (t * 7))
        G = lambda v: v * L["k"] * L["k"]  # how far a light reaches in this room
        Lf = np.zeros((h, w, 3)) + np.array((0.42, 0.38, 0.36))
        Lf += (self.shaft * 0.75)[..., None] * DAY
        Lf += (self.blob((wx0 + wx1) / 2, (wy0 + wy1) / 2, G(50), G(50)) * 0.35)[..., None] * DAY
        if L["hearth"]:
            hc = sum(L["hearth"]) / 2
            Lf += (self.blob(hc, fl - S(10), G(140), G(80)) * 1.1 * f1)[..., None] * FIRE
            Lf += (self.blob(hc, fl - S(10), G(40), G(30)) * 0.6 * f1)[..., None] * FIRE
        else:  # the hearth off to the right in portrait: its glow from the edge
            Lf += (self.blob(w + 10, fl - 20, G(90), G(90)) * 1.0 * f1)[..., None] * FIRE
        cx, cy = L["candle"]
        f2 = 0.85 + 0.15 * math.sin(TAU * (t * 4 + 0.3))
        Lf += (self.blob(cx, cy - S(10), G(40), G(30)) * 0.8 * f2)[..., None] * CANDLE
        Lf += (self.blob(ox, oy + S(6), G(70), G(55)) * 0.85)[..., None] * CANDLE
        rgb = base * Lf
        sl = self.self_lit[..., None]
        lant = np.zeros((h, w))
        lant[int(oy + S(2)):int(oy + S(8)) + 1, int(ox - S(3)):int(ox + S(3)) + 1] = 1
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
                    hh = S(hmax) * (0.6 + 0.4 * math.sin(TAU * (t * 3 + k * 0.11 + shrink * 0.07)))
                    lean = 1.5 * math.sin(TAU * (t * 2 + k * 0.05))
                    d.polygon([(hc + S(k - 2), fl - 3), (hc + S(k) + lean, fl - 3 - hh), (hc + S(k + 2), fl - 3)], fill=c(col))
            for u, v, ph in self.sparks:
                p = (v + t * 2) % 1
                d.point((hc + (u - 0.5) * S(24) + 4 * math.sin(TAU * (p + ph)), fl - S(12) - p * S(34)), fill=(255, 200, 90, int(255 * (1 - p))))
            for s in range(4):  # steam from the kettle's spout
                p = (t + s / 4) % 1
                rr = 1 + p * 3
                sx, sy = hc + S(12) + p * 4, fl - S(34) - p * S(14)
                d.ellipse([sx - rr, sy - rr, sx + rr, sy + rr], fill=(220, 220, 220, int(90 * (1 - p))))
        cx, cy = L["candle"]
        fk = math.sin(TAU * (t * 4))
        d.polygon([(cx - S(2), cy - S(8)), (cx + (1 if fk > 0.5 else 0) - 0.5, cy - S(13) - (1 if fk > 0 else 0)), (cx + S(1), cy - S(8))], fill=(255, 210, 110))
        d.point((cx - 0.5, cy - S(10)), fill=(255, 250, 220))
        # Dust in the shaft.
        (ax, ay), (bx, by) = L["shaft"][0], L["shaft"][3]
        for u, v, ph in self.motes:
            p = (v + t) % 1
            yy = ay + p * (by - ay)
            xx = ax + u * (L["shaft"][1][0] - ax) + p * (L["shaft"][2][0] - L["shaft"][1][0]) * 0.8 + 2 * math.sin(TAU * (t + ph))
            if 0 <= xx < w and 0 <= yy < h and self.shaft[int(yy), int(xx)] > 0.3 and math.sin(TAU * (t * 2 + ph * 3)) > 0:
                d.point((xx, yy), fill=(255, 250, 230, 200))
        out.alpha_composite(lay)
        e = np.clip(np.minimum(np.minimum(self.xx, self.yy), np.minimum(w - 1 - self.xx, h - 1 - self.yy)) / FEATHER, 0, 1)
        out.putalpha(Image.fromarray(((e * e * (3 - 2 * e)) * 255).astype(np.uint8), "L"))
        return out


def frames(tall=False):
    hall = Hall(TALL if tall else WIDE)
    return [hall.frame(i / N) for i in range(N)]


def specs(draw):
    """Yields (spec name, its BackdropFx spec, frames). The wide loop is cut in two side by side, as living_daily.py's.
    draw: jobs.ahead's."""
    for tall in (False, True):
        f = draw(frames, tall)
        w, h = f[0].size
        half = w // 2
        loops = [("living_questing_tall", 0, 0, FPS, f)] if tall else [
            ("living_questing_%d" % k, x, 0, FPS, [g.crop((x, 0, x + half, h)) for g in f]) for k, x in enumerate((0, half))]
        yield "questing_living" + ("_portrait" if tall else ""), {"scene_w": w, "scene_h": h, "fade_top": FEATHER, "loops": loops}, f
