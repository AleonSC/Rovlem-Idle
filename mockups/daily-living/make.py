"""Mockup: a backdrop for the Daily tasks page in "living light": the adventurers' guild hall. The page's task cards hang
on the guild's notice board; round them show a tall window at the hour, a laden coat rack, two hanging lanterns and
the clerk's desk along the bottom. Drawn unlit and lit per pixel by the window, the lanterns and the desk's candles,
ordered-dithered per channel (11 levels), a 4 s loop per look (night, dawn, day, dusk) like the skills that follow the
time of day. 480x270, shown at 2x.

What moves: the cloak, scarf and satchel on the coat rack sway; an hourglass runs on the desk; a quill writes
in the ledger by itself; pinned notices stir in the draught; the lanterns sway; candles flicker; the guild cat sleeps,
breathing, its tail tip flicking; coins glint; dust drifts down the window's light; a moth circles a lantern after dark.

Run: python3 mockups/daily-living/make.py [frame]   (Pillow + numpy; "frame" writes only the still sheet)
"""

import math
import os
import random
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))
from art import library as lib  # noqa: E402
from art.backdrop_styles import BAYER  # noqa: E402
from art.core import hexc  # noqa: E402

N, FPS, LEVELS, TAU = 48, 12, 11, math.tau
OUT = os.path.dirname(os.path.abspath(__file__))
W, H = 480, 270
ORDER = ["day", "dusk", "night", "dawn"]
HOURS = {"night": 23.0, "dawn": 6.5, "day": 12.0, "dusk": 19.0}
# ambient, the window's strength, the lanterns' and candles', how far the window's shaft leans in
LOOKS = {"night": ((0.36, 0.38, 0.58), 0.9, 1.0, 0.75), "dawn": ((0.62, 0.55, 0.62), 1.3, 0.55, 1.25),
         "day": ((0.86, 0.83, 0.78), 1.1, 0.25, 0.7), "dusk": ((0.62, 0.48, 0.50), 1.3, 0.85, 1.25)}
FLAME = np.array((1.0, 0.70, 0.38))
WIN = (20, 44, 50, 150)
BOARD = (66, 7, 414, 214)
FLOOR = 212  # where the wall meets the floor
DESK = 230  # the desk top's back edge
RACK = 447  # the coat rack's pole
LAMPS = [(80, 30), (400, 30)]
CANDLES = [(108, 219), (352, 221)]


def c(h):
    return hexc(h)[:3]


class Hall:
    def __init__(self):
        self.yy, self.xx = np.mgrid[0:H, 0:W].astype(np.float64)
        self.D = np.tile(BAYER - 0.5, (H // 4 + 1, W // 4 + 1))[:H, :W][..., None]
        self.coins = Image.open(os.path.join(ROOT, "Assets/Resources/Art/Items/coins.png")).convert("RGBA")
        self.notes = []
        self.base = self.room()
        self.glass = np.asarray(lib._arch((W, H), WIN)).astype(np.float64) / 255

    def blob(self, x, y, rx, ry):
        g = np.clip(1 - np.sqrt(((self.xx - x) / rx) ** 2 + ((self.yy - y) / ry) ** 2), 0, 1)
        return g * g

    def room(self):
        rng = random.Random(11)
        img = Image.new("RGBA", (W, H), c("#3a3138"))
        d = ImageDraw.Draw(img)
        for r, y in enumerate(range(10, H, 11)):  # stone wall
            x = -(r % 2) * 11
            while x < W:
                w = rng.choice((18, 22, 26))
                col = c(rng.choice(("#5a4e54", "#544950", "#625459", "#4e444c")))
                d.rectangle([x + 1, y + 1, x + w - 1, y + 10], fill=col)
                d.line([x + 1, y + 1, x + w - 2, y + 1], fill=tuple(v + 14 for v in col))
                d.line([x + 1, y + 10, x + w - 1, y + 10], fill=tuple(v - 12 for v in col))
                if rng.random() < 0.3:
                    d.point((x + rng.randint(4, w - 3), y + rng.randint(3, 8)), fill=c("#3e353c"))
                x += w
        for x in (0, 472):  # posts at the sides
            d.rectangle([x, 0, x + 8, H], fill=c("#5a3a22"))
            d.line([x + 1, 0, x + 1, H], fill=c("#7a5230"))
            d.line([x + 5, 0, x + 5, H], fill=c("#46301e"))
        # the floor: a skirting board, then boards running towards us, darker under the wall
        fy = FLOOR
        d.rectangle([0, fy - 7, W, fy], fill=c("#6a4426"))
        d.line([0, fy - 7, W, fy - 7], fill=c("#94643a"))
        d.line([0, fy - 2, W, fy - 2], fill=c("#4e301a"))
        d.rectangle([0, fy, W, H], fill=c("#7c5230"))
        for k in range(-30, 31):
            xa, xb = 240 + k * 15, 240 + k * 21
            d.polygon([(xa, fy), (xa + 15, fy), (xb + 21, H), (xb, H)], fill=c(rng.choice(("#a87448", "#b47e50", "#9a6a40", "#ae784a"))))
            d.line([xa, fy, xb, H], fill=c("#66432a"))
            y = rng.randint(fy + 6, H - 4)  # a board's end
            q = (y - fy) / (H - fy)
            d.line([xa + (xb - xa) * q, y, xa + 15 + (xb - xa + 6) * q, y], fill=c("#66432a"))
        d.rectangle([0, fy, W, fy + 1], fill=c("#3a2416"))
        d.line([0, fy + 2, W, fy + 2], fill=c("#5a3a22"))
        sh = Image.new("RGBA", (W, H))  # contact shadows, thrown a little away from the window
        sd = ImageDraw.Draw(sh)
        sd.ellipse([6, 237, 74, 251], fill=(14, 8, 8, 150))
        sd.ellipse([12, 239, 60, 248], fill=(14, 8, 8, 200))
        sd.ellipse([420, 239, 476, 255], fill=(14, 8, 8, 150))
        for fx, fy_ in ((-19, 247), (19, 247), (-7, 250), (8, 250)):
            sd.ellipse([RACK + fx - 6, fy_ - 2, RACK + fx + 7, fy_ + 3], fill=(14, 8, 8, 220))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(1.5)))
        # the window's stone surround
        x0, y0, x1, y1 = WIN
        d.rounded_rectangle([x0 - 6, y0 - 7, x1 + 6, y1 + 4], 16, fill=c("#6e6068"))
        for y in range(y0 + 14, y1, 12):
            d.line([x0 - 6, y, x0 - 3, y], fill=c("#4a4048"))
            d.line([x1 + 3, y, x1 + 6, y], fill=c("#4a4048"))
        d.rectangle([x0 - 8, y1 + 3, x1 + 8, y1 + 7], fill=c("#85767c"))
        d.line([x0 - 8, y1 + 7, x1 + 8, y1 + 7], fill=c("#4a4048"))
        # barrel of rolled scrolls under the window
        for x, y, col in ((22, 180, "#e6d6ae"), (28, 174, "#f0e2bc"), (35, 178, "#d8c698"), (42, 183, "#e6d6ae")):
            d.rectangle([x, y, x + 5, 206], fill=c(col))
            d.line([x + 5, y, x + 5, 206], fill=c("#a8926a"))
            d.ellipse([x, y - 2, x + 5, y + 2], fill=c("#c8b48a"))
            d.point((x + 2, y), fill=c("#7a6648"))
        d.rectangle([30, 186, 33, 191], fill=c("#b0302c"))
        for x in range(12, 58):  # its staves bulge; its foot is round, nearest us in the middle
            u = (x - 34.5) / 23
            bow = 1 - u * u
            inner = abs(x - 34.5) <= 20.5
            top, bot = (201 if inner else 211), (240 + 4 * bow if inner else 232)
            tone = 1.12 - 0.5 * abs(u + 0.3)
            col = c("#5c391f") if (x - 12) % 6 == 0 else tuple(int(v * tone) for v in c("#8a5a34"))
            d.line([x, top, x, bot], fill=col)
            for hy in (207, 232):  # iron hoops follow the round
                if inner or hy == 232:
                    m = tuple(int(v * tone) for v in c("#868a96"))
                    d.line([x, hy + 3 * bow, x, hy + 2 + 3 * bow], fill=m)
                    d.point((x, hy + 3 * bow), fill=tuple(min(255, v + 34) for v in m))
        d.line([14, 201, 55, 201], fill=c("#b4825a"))
        # ceiling beam
        d.rectangle([0, 0, W, 9], fill=c("#5e3c22"))
        d.line([0, 9, W, 9], fill=c("#2e1c10"))
        d.line([0, 1, W, 1], fill=c("#80552f"))
        for _ in range(40):
            x = rng.randint(0, W)
            d.line([x, rng.randint(3, 7)] + [x + rng.randint(8, 30), 5], fill=c("#4e321c"))
        # the notice board: frame, cork, brass corners
        x0, y0, x1, y1 = BOARD
        d.rectangle([x0 + 3, y0 + 4, x1 + 5, y1 + 5], fill=c("#241c20"))
        d.rectangle([x0, y0, x1, y1], fill=c("#7c4e2a"))
        d.rectangle([x0, y0, x1, y0 + 1], fill=c("#a8703e"))
        d.rectangle([x0, y0, x0 + 1, y1], fill=c("#986236"))
        d.rectangle([x0 + 6, y0 + 6, x1 - 6, y1 - 6], fill=c("#3c2414"))
        d.rectangle([x0 + 8, y0 + 8, x1 - 7, y1 - 7], fill=c("#8a6440"))
        px = img.load()
        for _ in range(5200):
            x, y = rng.randint(x0 + 8, x1 - 8), rng.randint(y0 + 8, y1 - 8)
            px[x, y] = c(rng.choice(("#7a5636", "#9a7048", "#6e4c2e", "#a47a50"))) + (255,)
        for bx, sx in ((x0, 1), (x1, -1)):
            for by, sy in ((y0, 1), (y1, -1)):
                d.polygon([(bx, by), (bx + 13 * sx, by), (bx, by + 13 * sy)], fill=c("#d0a040"))
                d.line([bx + 13 * sx, by, bx, by + 13 * sy], fill=c("#7a5820"))
                d.point((bx + 3 * sx, by + 3 * sy), fill=c("#fff0b0"))
        # notices: x, y, w, h, kind (they stir, so frame() draws them)
        self.notes = [(94, 18, 25, 32, "wanted"), (123, 21, 22, 25, "text"), (149, 17, 20, 30, "seal"),
                      (311, 18, 22, 28, "sword"), (337, 20, 24, 26, "map"), (365, 17, 23, 32, "text")]
        # the coat rack: a turned pole on splayed feet, hooks at the top (coats() hangs the things on it)
        x = RACK
        for fx, fy_ in ((-19, 246), (19, 246), (-7, 249), (8, 249)):
            d.line([x, 228, x + fx, fy_], fill=c("#4a2a14"), width=5)
            d.line([x, 227, x + fx, fy_ - 1], fill=c("#8a5226"), width=3)
            d.ellipse([x + fx - 3, fy_ - 2, x + fx + 3, fy_ + 2], fill=c("#6a3a1c"))
        d.rectangle([x - 3, 66, x + 3, 232], fill=c("#8a5226"))
        d.line([x - 2, 66, x - 2, 232], fill=c("#c08044"))
        d.line([x + 3, 66, x + 3, 232], fill=c("#54300f"))
        for y in (92, 160, 214, 226):
            d.rectangle([x - 5, y, x + 5, y + 3], fill=c("#a4642e"))
            d.line([x - 5, y, x + 5, y], fill=c("#d8985a"))
        for sx in (-1, 1):  # curled hooks
            for y, n in ((78, 17), (100, 13)):
                d.line([(x, y + 6), (x + sx * (n - 4), y + 4), (x + sx * n, y - 3)], fill=c("#a4642e"), width=2)
                d.ellipse([x + sx * n - 2, y - 6, x + sx * n + 2, y - 2], fill=c("#e0b050"))
        self.desk(d)
        return img

    def coats(self, d, t):
        """On the rack: a green cloak, a red scarf, a satchel and a feathered hat, stirring in the draught."""
        x = RACK
        def sway(ph, amp):
            return amp * (math.sin(TAU * (t + ph)) + 0.35 * math.sin(TAU * (t * 2 + ph)))
        s = sway(0.5, 2.0)  # the satchel, on its strap, at the back right
        d.line([(x + 13, 98), (x + 8 + s, 150)], fill=c("#6a4020"), width=2)
        d.line([(x + 14, 98), (x + 21 + s, 150)], fill=c("#8a5a30"), width=2)
        d.rounded_rectangle([x + 4 + s, 148, x + 24 + s, 170], 3, fill=c("#8a5630"))
        d.rounded_rectangle([x + 4 + s, 148, x + 24 + s, 160], 3, fill=c("#a86c3e"))
        d.line([x + 5 + s, 160, x + 23 + s, 160], fill=c("#5a3418"))
        d.rectangle([x + 12 + s, 157, x + 16 + s, 163], fill=c("#e0b050"))
        # the cloak, from the left hooks, in folds that swing more towards the hem
        s = sway(0.0, 2.6)
        for y in range(86, 209):
            q = (y - 86) / 122
            mid = x - 11 + s * q * q
            half = 4 + 9 * min(1, q * 3.2) + 3 * q
            hem = 208 - 2 * abs(math.sin(q))
            for px in range(int(mid - half), int(mid + half) + 1):
                u = (px - mid) / half
                if y > hem - 3 * abs(math.sin(u * 5 + 1)):
                    continue
                f = math.sin(u * 7.5 + q * 1.2 + s * 0.12)
                tone = 1.0 + 0.24 * f - 0.22 * max(0, u)
                col = c("#d0a040") if y > hem - 7 and y < hem - 4 else c("#447a4c")
                d.point((px, y), fill=tuple(int(min(255, v * tone)) for v in col))
        # hung by a loop on its collar, the gold lining showing where it folds open
        d.line([(x - 15, 76), (x - 13, 84), (x - 10, 86)], fill=c("#d0a040"))
        d.polygon([(x - 16, 84), (x - 7, 84), (x - 4, 95), (x - 11, 91), (x - 19, 95)], fill=c("#5c9a60"))
        d.line([(x - 16, 84), (x - 7, 84)], fill=c("#8cc488"))
        d.line([(x - 19, 95), (x - 11, 91), (x - 4, 95)], fill=c("#d0a040"))
        d.line([x - 11, 92, x - 11 + s * 0.3, 150], fill=c("#264a2e"))
        # the scarf over the right hook, two striped tails
        for k, (dx, ln) in enumerate(((13, 56), (18, 46))):
            s = sway(0.25 + k * 0.18, 2.4)
            for y in range(74, 74 + ln):
                q = (y - 74) / ln
                m = x + dx + s * q * q
                col = c("#e8d8b0") if (y - 74) % 14 in (9, 10, 11) and q > 0.3 else c("#c0403a" if k else "#a43430")
                d.line([m - 2, y, m + 2, y], fill=col)
                d.point((m + 2, y), fill=tuple(int(v * 0.72) for v in col))
            for f in (-2, 0, 2):
                d.line([x + dx + s + f, 74 + ln, x + dx + s + f, 76 + ln], fill=c("#e8d8b0"))
        d.ellipse([x + 9, 71, x + 21, 78], fill=c("#c0403a"))
        d.arc([x + 9, 71, x + 21, 78], 180, 340, fill=c("#e87060"))
        # the hat on top: a wide brim, a band, a feather that nods
        n = sway(0.7, 1.4)
        d.line([(x + 6, 58), (x + 14, 46), (x + 19 + n, 39)], fill=c("#e8ecf4"), width=3)
        d.line([(x + 6, 58), (x + 14, 46), (x + 19 + n, 39)], fill=c("#a83a3a"), width=1)
        d.polygon([(x - 9, 63), (x - 7, 50), (x - 2, 46), (x + 3, 49), (x + 8, 47), (x + 10, 63)], fill=c("#7a5232"))
        d.line([(x - 7, 50), (x - 2, 46), (x + 3, 49), (x + 8, 47)], fill=c("#a87a4c"))
        d.rectangle([x - 9, 59, x + 10, 62], fill=c("#3a2416"))
        d.rectangle([x - 1, 58, x + 3, 63], fill=c("#e0b050"))
        d.ellipse([x - 20, 61, x + 21, 69], fill=c("#6a4628"))
        d.arc([x - 20, 61, x + 21, 69], 180, 360, fill=c("#a87a4c"))
        d.rectangle([x - 9, 60, x + 10, 62], fill=c("#3a2416"))

    def desk(self, d):
        rng = random.Random(4)
        d.rectangle([58, DESK + 9, 424, H], fill=c("#5a341a"))  # front
        for x in range(64, 420, 72):
            d.rectangle([x, DESK + 14, x + 66, H], fill=c("#6a3e20"))
            d.rectangle([x, DESK + 14, x + 66, H + 2], outline=c("#42240f"))
            d.line([x + 1, DESK + 15, x + 65, DESK + 15], fill=c("#8a5630"))
            d.ellipse([x + 30, DESK + 23, x + 36, DESK + 29], fill=c("#d0a040"))
            d.point((x + 32, DESK + 25), fill=c("#fff0b0"))
        d.polygon([(60, DESK - 6), (422, DESK - 6), (430, DESK + 7), (52, DESK + 7)], fill=c("#9a6032"))
        for _ in range(60):  # grain
            x, y = rng.randint(62, 400), rng.randint(DESK - 4, DESK + 5)
            d.line([x, y, x + rng.randint(6, 26), y], fill=c(rng.choice(("#8a542a", "#a66c3c"))))
        d.rectangle([52, DESK + 7, 430, DESK + 9], fill=c("#7a4822"))
        d.line([52, DESK + 7, 430, DESK + 7], fill=c("#c88a50"))
        d.line([52, DESK + 10, 430, DESK + 10], fill=c("#341c0c"))

    # ------------------------------------------------------------------

    def note(self, d, n, i, t):
        """A pinned notice; its foot lifts and settles in the draught."""
        x, y, w, h, kind = n
        s = math.sin(TAU * (t + i * 0.23)) + 0.5 * math.sin(TAU * (t * 2 + i * 0.41))
        sway = round(s * 1.1)
        lift = 1 if s > 0.7 else 0
        paper, ink = c(("#ecdcb0", "#dfcb98", "#f2e6c4")[i % 3]), c("#7a6242")
        d.polygon([(x + 2, y + 2), (x + w + 1, y + 2), (x + w + 2 + sway, y + h + 2), (x + 2 + sway, y + h + 2)], fill=c("#4a3220"))
        d.polygon([(x, y), (x + w, y), (x + w + sway, y + h - lift), (x + sway, y + h - lift)], fill=paper)
        d.polygon([(x + w - 5 + sway, y + h - lift), (x + w + sway, y + h - 5 - lift), (x + w - 5 + sway, y + h - 5 - lift)], fill=c("#b49a68"))
        m = x + w // 2
        top = y + 5
        if kind == "wanted":
            d.rectangle([x + 4, top, x + w - 4, top + 1], fill=c("#8a2a22"))
            d.ellipse([m - 5, top + 5, m + 5, top + 14], fill=c("#6a7a3a"))  # a goblin's face
            d.polygon([(m - 5, top + 8), (m - 9, top + 6), (m - 4, top + 11)], fill=c("#6a7a3a"))
            d.polygon([(m + 5, top + 8), (m + 9, top + 6), (m + 4, top + 11)], fill=c("#6a7a3a"))
            d.point([(m - 2, top + 9), (m + 2, top + 9)], fill=c("#2a1a10"))
            d.line([m - 2, top + 12, m + 2, top + 12], fill=c("#2a1a10"))
            top += 18
        elif kind == "sword":
            d.line([m - 6, top + 14, m + 6, top + 2], fill=c("#5a6a80"), width=2)
            d.line([m - 6, top + 9, m - 1, top + 14], fill=c("#a07028"), width=2)
            top += 17
        elif kind == "map":
            d.line([(x + 4, top + 14), (x + 8, top + 9), (x + 13, top + 11), (x + 18, top + 4)], fill=c("#8a2a22"))
            d.line([x + 16, top + 2, x + 20, top + 6], fill=c("#8a2a22"))
            d.line([x + 20, top + 2, x + 16, top + 6], fill=c("#8a2a22"))
            d.ellipse([x + 4, top + 1, x + 9, top + 5], outline=c("#5a7a4a"))
            top += 40
        k = 0
        end = y + h - (10 if kind == "seal" else 5)
        while top < end:
            o = round(sway * (top - y) / h)
            d.line([x + 3 + o, top, x + w - 4 - (k % 3) * 3 + o, top], fill=ink)
            top += 3
            k += 1
        if kind == "seal":
            d.ellipse([m - 3 + sway, y + h - 9, m + 2 + sway, y + h - 4], fill=c("#b0302c"))
            d.point((m - 1 + sway, y + h - 7), fill=c("#f08070"))
        pin = c(("#d84a3a", "#4a8ad0", "#e0b040")[i % 3])
        d.rectangle([m - 1, y + 1, m, y + 2], fill=pin)

    def lamps(self, t):
        out = []
        for j, (x, y) in enumerate(LAMPS):
            a = 0.07 * math.sin(TAU * (t + j * 0.35))
            out.append((x + 24 * math.sin(a) * 1.4, y))
        return out

    def unlit(self, look, t, li, lamps):
        img = self.base.copy()
        lib.window(img, WIN, li, random.Random(20 + int(t * 4)))
        d = ImageDraw.Draw(img)
        for x, s, col in ((27, 0.0, "#b0563c"), (44, 0.4, "#8a6844")):  # potted plants on the sill stir
            o = round(math.sin(TAU * (t + s)))
            for dx, dy in ((-4, -9), (0, -13), (4, -8), (-2, -11), (3, -11)):
                d.line([x, WIN[3] - 3, x + dx + o, WIN[3] - 3 + dy], fill=c("#3e7a3a" if dx % 2 else "#5a9a48"))
            d.polygon([(x - 4, WIN[3] - 4), (x + 4, WIN[3] - 4), (x + 3, WIN[3] + 3), (x - 3, WIN[3] + 3)], fill=c(col))
        for i, n in enumerate(self.notes):
            self.note(d, n, i, t)
        self.coats(d, t)
        self.props(img, d, t)
        for j, (x, y) in enumerate(lamps):  # lanterns
            d.line([LAMPS[j][0], 9, x, y - 8], fill=c("#8a8478"))
            d.polygon([(x - 7, y - 3), (x, y - 9), (x + 7, y - 3)], fill=c("#4a4c58"))
            d.rectangle([x - 6, y - 3, x + 6, y + 11], fill=c("#30323c"))
            d.rectangle([x - 4, y - 1, x + 4, y + 9], fill=c("#ffc860"))
            d.rectangle([x - 7, y + 11, x + 7, y + 13], fill=c("#5a5c68"))
        return img

    def props(self, img, d, t):
        """On the desk: the cat, a candle, the ledger and its quill, the hourglass, coins, ink, scrolls, a candle, a bell."""
        top = DESK
        br = 1 if math.sin(TAU * t * 1) > 0.1 else 0  # the cat, curled, breathing
        x = 84
        d.ellipse([x - 19, top - 12 - br, x + 13, top + 5], fill=c("#b8662c"))
        d.arc([x - 19, top - 12 - br, x + 13, top + 5], 190, 340, fill=c("#e08a44"))
        for k in range(4):
            d.line([x - 11 + k * 5, top - 11 - br, x - 12 + k * 5, top - 6 - br], fill=c("#8a441a"))
        d.ellipse([x + 5, top - 8, x + 17, top + 3], fill=c("#c87434"))
        d.polygon([(x + 6, top - 6), (x + 7, top - 12), (x + 11, top - 7)], fill=c("#c87434"))
        d.polygon([(x + 12, top - 7), (x + 16, top - 12), (x + 17, top - 5)], fill=c("#c87434"))
        d.line([x + 8, top - 2, x + 10, top - 2], fill=c("#4a2410"))
        d.line([x + 13, top - 2, x + 15, top - 2], fill=c("#4a2410"))
        d.point((x + 12, top), fill=c("#f0a0a0"))
        fl = -2 if 0.55 < t % 1 < 0.7 else 0  # tail flick
        d.line([(x - 17, top + 1), (x - 6, top + 5), (x + 5, top + 4 + fl)], fill=c("#d8803c"), width=3)
        d.point((x + 6, top + 4 + fl), fill=c("#f8e8d0"))
        for cx, cy in CANDLES:
            d.ellipse([cx - 6, top - 2, cx + 6, top + 2], fill=c("#b08a3c"))
            d.rectangle([cx - 2, cy, cx + 2, top - 1], fill=c("#efe6d0"))
            d.line([cx + 2, cy, cx + 2, top - 1], fill=c("#c4b898"))
        # the ledger, open, with today's three tasks
        lx = 180
        d.polygon([(lx - 38, top + 4), (lx - 32, top - 7), (lx + 32, top - 7), (lx + 38, top + 4)], fill=c("#7a2a30"))
        d.polygon([(lx - 35, top + 2), (lx - 30, top - 8), (lx, top - 6), (lx, top + 3)], fill=c("#f4ead0"))
        d.polygon([(lx + 35, top + 2), (lx + 30, top - 8), (lx, top - 6), (lx, top + 3)], fill=c("#e8dab8"))
        d.line([lx, top - 6, lx, top + 3], fill=c("#a08a60"))
        for k in range(3):
            y = top - 5 + k * 3
            d.line([lx - 27 - k, y, lx - 6, y], fill=c("#8a7452"))
            d.point((lx - 29 - k, y), fill=c("#3a7a3a" if k == 1 else "#8a2a22"))
        p = (t * 1.0) % 1  # the quill writes three lines, then lifts back
        line = min(2, int(p * 3.4))
        q = min(1.0, (p * 3.4 - line)) if p * 3.4 < 3 else 1 - (p * 3.4 - 3) / 0.4
        for k in range(3):
            ln = 21 if k < line else (21 * q if k == line and p * 3.4 < 3 else (21 if p * 3.4 >= 3 else 0))
            if ln > 1:
                d.line([lx + 6, top - 5 + k * 3, lx + 6 + ln, top - 5 + k * 3], fill=c("#3a3a6a"))
        back = p * 3.4 >= 3
        qx = lx + 6 + 21 * q
        qy = top - 5 + (line * 3 if not back else 6 * q) - (3 if back else 0) + (round(math.sin(TAU * t * 12)) * 0.5)
        d.line([qx, qy, qx + 3, qy - 5], fill=c("#d8c8a0"))
        d.polygon([(qx + 2, qy - 4), (qx + 6, qy - 18), (qx + 13, qy - 23), (qx + 11, qy - 13), (qx + 5, qy - 5)], fill=c("#e8ecf4"))
        d.line([qx + 3, qy - 5, qx + 11, qy - 20], fill=c("#98a4bc"))
        self.quill = (qx, qy)
        # ink
        d.rectangle([228, top - 7, 238, top + 1], fill=c("#2a3a6a"))
        d.rectangle([230, top - 10, 236, top - 7], fill=c("#3e5290"))
        d.line([229, top - 6, 229, top - 1], fill=c("#7a92d0"))
        # the hourglass: brass, sand falling over the loop's day
        hx, hy = 262, top - 13
        for y in (hy - 14, hy + 13):
            d.rectangle([hx - 9, y, hx + 9, y + 2], fill=c("#d0a040"))
            d.line([hx - 9, y, hx + 9, y], fill=c("#ffe08a"))
        for x in (hx - 8, hx + 8):
            d.line([x, hy - 11, x, hy + 12], fill=c("#a87830"))
        d.polygon([(hx - 6, hy - 11), (hx + 6, hy - 11), (hx + 1, hy), (hx + 6, hy + 12), (hx - 6, hy + 12), (hx - 1, hy)], fill=c("#8aa6b4"))
        d.polygon([(hx - 4, hy - 7), (hx + 4, hy - 7), (hx, hy)], fill=c("#f0c860"))
        d.polygon([(hx - 5, hy + 12), (hx + 5, hy + 12), (hx, hy + 6)], fill=c("#f0c860"))
        for k in range(4):
            y = hy + (k * 3 + t * 48) % 9
            d.point((hx, y), fill=c("#fff0b0"))
        d.line([hx - 4, hy - 10, hx - 3, hy - 6], fill=c("#e8f8ff"))
        img.alpha_composite(self.coins, (288, top - 24))
        # scrolls tied in red, the desk bell
        for x, y in ((322, top - 1), (326, top - 6)):
            d.rectangle([x, y - 2, x + 16, y + 3], fill=c("#eadcb4"))
            d.line([x, y + 3, x + 16, y + 3], fill=c("#b8a272"))
            d.ellipse([x + 14, y - 2, x + 18, y + 3], fill=c("#c4ae7c"))
            d.rectangle([x + 6, y - 2, x + 8, y + 3], fill=c("#b0302c"))
        d.pieslice([373, top - 11, 393, top + 7], 180, 360, fill=c("#d8a840"))
        d.arc([375, top - 9, 391, top + 7], 190, 260, fill=c("#fff0b0"))
        d.rectangle([370, top - 2, 396, top], fill=c("#8a5a28"))
        d.rectangle([382, top - 14, 384, top - 11], fill=c("#f0c860"))
        for k in range(3):  # books at the end
            d.rectangle([402 - k, top - 3 - k * 5, 422 - k * 2, top + 1 - k * 5], fill=c(("#2e5a6a", "#7a2e36", "#4a6a34")[k]))
            d.line([402 - k, top - 3 - k * 5, 422 - k * 2, top - 3 - k * 5], fill=c(("#4e8496", "#a84a50", "#6e9450")[k]))

    def shaft(self, lean):
        m = Image.new("L", (W, H))
        d = ImageDraw.Draw(m)
        x0, y0, x1, y1 = WIN
        for a, b, al in ((0.0, 0.45, 210), (0.55, 1.0, 190)):
            ax, bx = x0 + (x1 - x0) * a, x0 + (x1 - x0) * b
            for ya, yb in ((y0 + 8, y0 + 52), (y0 + 56, y1 - 4)):
                run = H + 4 - ya
                d.polygon([(ax, ya), (bx, ya), (bx + run * lean + 16, H + 4), (ax + run * lean - 6, H + 4)], fill=al)
        return np.asarray(m.filter(ImageFilter.GaussianBlur(4))).astype(np.float64) / 255

    def frame(self, look, t):
        amb, win, fire, lean = LOOKS[look]
        li = lib.Light(HOURS[look])
        lamps = self.lamps(t)
        alb = np.asarray(self.unlit(look, t, li, lamps).convert("RGB")).astype(np.float64)
        L = np.zeros((H, W, 3)) + np.array(amb) * (1 - 0.08 * np.clip((self.yy - 200) / 70, 0, 1))[..., None]
        ray = np.array(li.ray) / 255
        k = max(li.k, 0.45) * win
        sh = self.shaft(lean)
        L += (sh * 0.85 * k * (1 + 0.06 * math.sin(TAU * t)) + self.blob(35, 95, 110, 120) * 0.8 * k)[..., None] * ray
        for j, (x, y) in enumerate(lamps):
            fk = 1 + 0.07 * math.sin(TAU * (t * 2 + j * 0.4)) + 0.04 * math.sin(TAU * (t * 5 + j))
            L += ((self.blob(x, y + 4, 150, 130) * 1.25 + self.blob(x, y + 4, 34, 32) * 0.7) * fire * fk)[..., None] * FLAME
        for j, (x, y) in enumerate(CANDLES):
            fk = 1 + 0.12 * math.sin(TAU * (t * 3 + j * 0.4)) + 0.06 * math.sin(TAU * (t * 7 + j))
            L += ((self.blob(x, y, 120, 70) * 1.3) * (0.15 + 0.85 * fire) * fk)[..., None] * FLAME
        # the middle, behind the page's title and cards, stays calm
        L *= (1 - 0.30 * np.clip(self.blob(240, 40, 150, 90) * 2.2, 0, 1))[..., None]
        sel = self.glass[..., None] * 0.9
        for x, y in lamps:
            sel = np.maximum(sel, ((abs(self.xx - x) <= 4) & (abs(self.yy - y - 4) <= 5))[..., None] * (0.45 + 0.55 * fire))
        rgb = alb * L * (1 - sel) + alb * sel
        q = np.clip(rgb, 0, 255) / 255 * LEVELS + self.D
        out = Image.fromarray((np.clip(np.floor(q + 0.5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8), "RGB").convert("RGBA")
        self.post(out, look, t, sh, li, k, lamps)
        e = np.clip(np.minimum(np.minimum(self.xx, self.yy), np.minimum(W - 1 - self.xx, (H - 1 - self.yy) * 2.2)) / 14, 0, 1)
        out.putalpha(Image.fromarray(((e * e * (3 - 2 * e)) * 255).astype(np.uint8), "L"))
        bg = Image.new("RGBA", (W, H), c("#12100e"))
        bg.alpha_composite(out)
        return bg.convert("RGB")

    def post(self, out, look, t, sh, li, k, lamps):
        d = ImageDraw.Draw(out)
        for j, (x, y) in enumerate(CANDLES):
            f = math.sin(TAU * (t * 3 + j * 0.4))
            d.rectangle([x - 1, y - 4, x + 1, y - 1], fill=(255, 210, 100))
            d.point((x, y - 2), fill=(255, 248, 210))
            d.line([x + (1 if f > 0.5 else 0), y - 7 - (1 if f > 0 else 0), x, y - 5], fill=(255, 150, 50))
        for x, y in lamps:
            d.line([x, y + 2, x, y + 6], fill=(255, 248, 210))
        r = random.Random(5)  # dust drifting down the shaft
        for _ in range(150):
            xa, ya, ph = r.uniform(10, 330), r.uniform(20, 262), r.random()
            y = 20 + (ya - 20 + 242 * t) % 242 if ph < 0.3 else ya + 6 * math.sin(TAU * (t + ph))
            x = xa + 4 * math.sin(TAU * (t + ph))
            if 0 <= y < H and sh[int(y), int(x)] > 0.3 and math.sin(TAU * (t * 2 + ph)) > 0:
                d.point((x, y), fill=li.ray)
        for x, y, ph in ((296, 222, 0.0), (306, 214, 0.35), (311, 224, 0.62), (262, 204, 0.8)):  # glints
            p = (t + ph) % 1
            if p < 0.09:
                s = 2 if 0.03 < p < 0.07 else 1
                d.line([x - s, y, x + s, y], fill=(255, 250, 220))
                d.line([x, y - s, x, y + s], fill=(255, 250, 220))
        if look in ("night", "dusk"):  # a moth round the right lantern
            x = lamps[1][0] + 17 * math.cos(TAU * t * 2) + 4 * math.sin(TAU * t * 5)
            y = lamps[1][1] + 6 + 11 * math.sin(TAU * t * 2 + 0.6)
            o = int(t * N) % 2
            d.line([x - 2, y - o, x, y], fill=(230, 214, 180))
            d.line([x, y, x + 2, y - o], fill=(230, 214, 180))


def loop(look):
    hall = Hall()
    fr = [hall.frame(look, i / N) for i in range(N)]
    s = Image.new("RGB", (W, H * 5))  # one palette for the whole loop, so still pixels never shimmer
    for k in range(4):
        s.paste(fr[k * N // 4], (0, H * k))
    # The small greens and reds (the wanted goblin, the sill plants) again, bigger, or the palette drops them.
    s.paste(fr[0].crop((96, 24, 118, 44)).resize((240, 270), Image.NEAREST), (0, H * 4))
    s.paste(fr[0].crop((20, 132, 52, 154)).resize((240, 270), Image.NEAREST), (240, H * 4))
    pal = s.quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in fr]
    q[0].save(os.path.join(OUT, "daily-%s.gif" % look), save_all=True, append_images=q[1:],
              duration=[80, 80, 90] * (N // 3), loop=0, disposal=1)
    return fr[6]


def main():
    if "frame" in sys.argv[1:]:
        hall = Hall()
        stills = [hall.frame(k, 6 / N) for k in ORDER]
    else:
        with Pool(4) as p:
            stills = p.map(loop, ORDER)
    pad = 8
    sheet = Image.new("RGB", (W * 4 + pad * 3, H * 4 + pad * 3), (13, 11, 9))
    for k, f in enumerate(stills):
        sheet.paste(f.resize((W * 2, H * 2), Image.NEAREST), (pad + (W * 2 + pad) * (k % 2), pad + (H * 2 + pad) * (k // 2)))
    sheet.save(os.path.join(OUT, "0-day-dusk-night-dawn.png"))


if __name__ == "__main__":
    main()
