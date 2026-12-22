"""Mockup: the Bank as a vault and the Shop as a general store, in the Daily tasks hall's living light (stills, day and
night, wide and tall). Run: python3 make.py   then: node shot.js"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "ArtGen"))
from art import library as lib  # noqa: E402
from art import living_daily as ld  # noqa: E402

c = ld.c
ART = ld.ART


def item(name, folder="Items"):
    return Image.open(os.path.join(ART, folder, name + ".png")).convert("RGBA")


def tone(col, k):
    return tuple(max(0, min(255, int(v * k))) for v in col)


class Room(ld.Hall):
    """A Hall with its own room, front and props; lamps, window, shaft and dithering are the Hall's."""
    def note(self, *a):
        pass

    def coats(self, *a):
        pass

    def stone(self, d, rng, cols, y0, y1):
        for r, y in enumerate(range(y0, y1, 11)):
            x = -(r % 2) * 11
            while x < self.w:
                w = rng.choice((18, 22, 26))
                col = c(rng.choice(cols))
                d.rectangle([x + 1, y + 1, x + w - 1, y + 10], fill=col)
                d.line([x + 1, y + 1, x + w - 2, y + 1], fill=tone(col, 1.2))
                d.line([x + 1, y + 10, x + w - 1, y + 10], fill=tone(col, 0.78))
                x += w

    def unlit(self, look, t, li, lamps):
        img = self.base.copy()
        lib.window(img, self.win, li, random.Random(21))
        d = ImageDraw.Draw(img)
        self.over_window(d)
        self.props(img, d, t)
        for j, (x, y) in enumerate(lamps):
            d.line([self.hang[j][0], self.hook, x, y - 8], fill=c("#8a8478"))
            d.polygon([(x - 7, y - 3), (x, y - 9), (x + 7, y - 3)], fill=c("#8a6a34"))
            d.rectangle([x - 6, y - 3, x + 6, y + 11], fill=c("#4a3a20"))
            d.rectangle([x - 4, y - 1, x + 4, y + 9], fill=c("#ffc860"))
            d.rectangle([x - 7, y + 11, x + 7, y + 13], fill=c("#a8843c"))
        return img

    def over_window(self, d):
        pass

    def put(self, img, name, x, foot, folder="Items", flip=False):
        """An item's sprite standing on y = foot."""
        s = item(name, folder)
        b = s.getbbox()
        s = s.crop(b)
        if flip:
            s = s.transpose(Image.FLIP_LEFT_RIGHT)
        img.alpha_composite(s, (int(x), int(foot - s.height)))
        return s.width

    def shadow(self, img, boxes, a=170):
        sh = Image.new("RGBA", img.size)
        sd = ImageDraw.Draw(sh)
        for b in boxes:
            sd.ellipse(b, fill=(10, 6, 8, a))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(1.5)))


# ---------------------------------------------------------------------------------------------------- the vault

class Vault(Room):
    """Stone vault: walls of numbered deposit boxes, the great round door behind the title, gold along the floor."""

    def room(self):
        rng = random.Random(7)
        img = Image.new("RGBA", (self.w, self.h), c("#2e2c36"))
        d = ImageDraw.Draw(img)
        self.stone(d, rng, ("#585462", "#514d5b", "#625d6c", "#4a4754"), 0, self.h)
        self.boxes(d, rng)
        self.surround(d)
        self.ceiling(d)
        self.door(d, *self.great)
        self.flags(img, d, rng)
        return img

    def boxes(self, d, rng):
        for x0, y0, x1, y1 in self.banks:
            d.rectangle([x0 - 3, y0 - 3, x1 + 2, y1 + 2], fill=c("#26242c"))
            d.rectangle([x0 - 2, y0 - 2, x1 + 1, y1 + 1], fill=c("#8a6a34"))
            d.rectangle([x0 - 1, y0 - 1, x1, y1], fill=c("#24222a"))
            for y in range(y0, y1 - 8, 10):
                for x in range(x0, x1 - 13, 15):
                    col = c(rng.choice(("#7c8290", "#747a88", "#868c9a", "#6e7482")))
                    if rng.random() < 0.12:
                        col = c("#a8843c")  # a brass one
                    d.rectangle([x, y, x + 13, y + 8], fill=col)
                    d.line([x, y, x + 13, y], fill=tone(col, 1.28))
                    d.line([x, y, x, y + 8], fill=tone(col, 1.14))
                    d.line([x, y + 8, x + 13, y + 8], fill=tone(col, 0.66))
                    d.line([x + 13, y, x + 13, y + 8], fill=tone(col, 0.72))
                    d.rectangle([x + 3, y + 2, x + 7, y + 4], fill=c("#e0c070"))
                    d.point([(x + 4, y + 3), (x + 6, y + 3)], fill=c("#5a4018"))
                    d.rectangle([x + 10, y + 4, x + 11, y + 6], fill=c("#1c1a20"))

    def ceiling(self, d):
        d.rectangle([0, 0, self.w, 7], fill=c("#6e6878"))
        d.line([0, 1, self.w, 1], fill=c("#8a8496"))
        d.line([0, 7, self.w, 7], fill=c("#26242c"))
        for x in self.piers:
            d.rectangle([x - 8, 0, x + 8, self.h], fill=c("#6a6474"))
            d.line([x - 7, 0, x - 7, self.h], fill=c("#8c8698"))
            d.line([x + 8, 0, x + 8, self.h], fill=c("#3a3742"))
            for y in range(14, self.h, 16):
                d.line([x - 8, y, x + 8, y], fill=c("#484452"))
                d.line([x - 7, y + 1, x + 7, y + 1], fill=c("#807a8c"))

    def door(self, d, cx, cy, r):
        """The round steel door in its brass ring: bolts round the rim, ribs, the wheel."""
        for k, col in ((9, "#201e26"), (8, "#6e5424"), (6, "#c89a40"), (3, "#7a5c28"), (1, "#1c1a20"), (0, "#8a92a2")):
            d.ellipse([cx - r - k, cy - r - k, cx + r + k, cy + r + k], fill=c(col))
        d.arc([cx - r - 6, cy - r - 6, cx + r + 6, cy + r + 6], 190, 320, fill=c("#f4d47c"))
        d.arc([cx - r, cy - r, cx + r, cy + r], 185, 330, fill=c("#c8d0dc"))
        d.ellipse([cx - r + 5, cy - r + 5, cx + r - 5, cy + r - 5], fill=c("#5e6474"))
        d.ellipse([cx - r + 7, cy - r + 7, cx + r - 7, cy + r - 7], fill=c("#767e8e"))
        for k in range(24):
            a = math.tau * (k + 0.5) / 24
            x, y = cx + (r - 2.5) * math.cos(a), cy + (r - 2.5) * math.sin(a)
            d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=c("#4a5060"))
            d.point((x - 1, y - 1), fill=c("#dce2ec"))
            x, y = cx + (r + 4.5) * math.cos(a), cy + (r + 4.5) * math.sin(a)
            d.point((x, y), fill=c("#fff0b0"))
        for k in range(8):  # the locking bars
            a = math.tau * (k + 0.5) / 8
            p = [(cx + q * math.cos(a), cy + q * math.sin(a)) for q in (r * 0.2, r - 10)]
            d.line(p, fill=c("#4a5060"), width=7)
            d.line(p, fill=c("#a8b0c0"), width=4)
            d.line([(x - 1, y - 1) for x, y in p], fill=c("#d8dee8"), width=1)
        q = r * 0.46
        d.ellipse([cx - q, cy - q, cx + q, cy + q], fill=c("#4a5060"))
        d.ellipse([cx - q + 2, cy - q + 2, cx + q - 2, cy + q - 2], fill=c("#848c9c"))
        w = r * 0.36
        for k in range(6):  # the wheel
            a = math.tau * k / 6 + 0.26
            d.line([(cx, cy), (cx + (w + 4) * math.cos(a), cy + (w + 4) * math.sin(a))], fill=c("#c89a40"), width=3)
            x, y = cx + (w + 4) * math.cos(a), cy + (w + 4) * math.sin(a)
            d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=c("#f4d47c"))
        d.ellipse([cx - w, cy - w, cx + w, cy + w], outline=c("#e0b050"), width=3)
        d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=c("#f4d47c"))

    def flags(self, img, d, rng):
        fy = self.floor
        d.rectangle([0, fy, self.w, self.h], fill=c("#4c4854"))
        for k in range(-14, 15):
            xa, xb = self.w / 2 + k * 26, self.w / 2 + k * 40
            d.line([xa, fy, xb, self.h], fill=c("#34313c"))
        q = 0
        for y in (fy + 7, fy + 17, fy + 30):
            d.line([0, y, self.w, y], fill=c("#34313c"))
            d.line([0, y + 1, self.w, y + 1], fill=c("#645e6e"))
            q += 1
        d.rectangle([0, fy - 5, self.w, fy], fill=c("#767082"))
        d.line([0, fy - 5, self.w, fy - 5], fill=c("#948ea2"))
        d.line([0, fy, self.w, fy], fill=c("#201e26"))

    def over_window(self, d):  # iron bars
        x0, y0, x1, y1 = self.win
        for x in range(x0 + 4, x1, 6):
            d.line([x, y0 + 1, x, y1], fill=c("#22202a"), width=2)
            d.line([x, y0 + 3, x, y1], fill=c("#6a6878"))

    # -- the gold

    def heap(self, d, cx, foot, half, high, seed):
        """A heap of coins: discs from the back to the front, brighter towards the top."""
        rng = random.Random(seed)
        prof = lambda x: high * max(0.0, 1 - abs((x - cx) / half) ** 1.7)  # noqa: E731
        for x in range(int(cx - half), int(cx + half) + 1):
            d.line([x, foot - prof(x), x, foot], fill=c("#a87424"))
        pts = []
        for _ in range(int(half * high / 3.2)):
            x = rng.uniform(cx - half + 3, cx + half - 3)
            pts.append((foot - rng.random() * prof(x), x))
        for y, x in sorted(pts):
            k = 0.72 + 0.26 * (foot - y) / max(1, high)
            col = tone(c(rng.choice(("#e8b440", "#f0c458", "#d89c30", "#f4cc60"))), k)
            d.ellipse([x - 3, y - 1, x + 3, y + 2], fill=c("#8a5a18"))
            d.ellipse([x - 3, y - 2, x + 3, y + 1], fill=col)
            d.line([x - 1, y - 2, x + 1, y - 2], fill=c("#fff0b0"))

    def chest(self, d, x, foot, w, h, opened, seed=1):
        body = foot - h
        if opened:
            d.rounded_rectangle([x - 1, body - h + 1, x + w + 1, body + 2], 5, fill=c("#4a2a14"))
            d.rounded_rectangle([x + 1, body - h + 3, x + w - 1, body + 2], 4, fill=c("#6a3e20"))
            d.rounded_rectangle([x + 4, body - h + 6, x + w - 4, body + 2], 3, fill=c("#2c1810"))
            for bx in (x + 5, x + w - 8):
                d.rectangle([bx, body - h + 1, bx + 3, body], fill=c("#c89a40"))
            self.heap(d, x + w / 2, body + 5, w / 2 - 1, h * 0.75, seed)
        else:
            d.rounded_rectangle([x, body - h * 0.6, x + w, body + 4], 5, fill=c("#8a5428"))
            d.rounded_rectangle([x + 1, body - h * 0.6 + 1, x + w - 1, body], 5, fill=c("#a4683a"))
            d.line([x + 5, body - h * 0.6 + 1, x + w - 5, body - h * 0.6 + 1], fill=c("#d09058"))
            for bx in (x + 5, x + w - 8):
                d.rectangle([bx, body - h * 0.6, bx + 3, body + 2], fill=c("#d8a848"))
        d.rectangle([x, body, x + w, foot], fill=c("#8a5428"))
        for y in range(int(body) + 5, int(foot), 5):
            d.line([x + 1, y, x + w - 1, y], fill=c("#643a1a"))
        d.rectangle([x, body, x + w, body + 2], fill=c("#d8a848"))
        d.line([x, body, x + w, body], fill=c("#fae08c"))
        d.rectangle([x, foot - 2, x + w, foot], fill=c("#a87830"))
        for bx in (x, x + w - 3):
            d.rectangle([bx, body, bx + 3, foot], fill=c("#c89a40"))
            d.line([bx, body, bx, foot], fill=c("#f4d47c"))
        m = x + w // 2
        d.rectangle([m - 3, body - 1, m + 3, body + 6], fill=c("#f0c860"))
        d.rectangle([m, body + 2, m, body + 4], fill=c("#3a2008"))

    def bars(self, d, x, foot, rows):
        for r in range(rows):
            for k in range(rows - r):
                bx, by = x + r * 6 + k * 13, foot - r * 6
                d.polygon([(bx, by), (bx + 2, by - 5), (bx + 9, by - 5), (bx + 11, by)], fill=c("#d89c30"))
                d.rectangle([bx + 2, by - 6, bx + 9, by - 5], fill=c("#ffe48c"))
                d.line([bx, by, bx + 11, by], fill=c("#8a5a18"))
                d.line([bx + 4, by - 3, bx + 7, by - 3], fill=c("#a87424"))

    def sack(self, d, x, foot, s=1.0):
        r = 9 * s
        d.ellipse([x - r, foot - r * 1.7, x + r, foot], fill=c("#b89a68"))
        d.ellipse([x - r + 1, foot - r * 1.7 + 1, x + r * 0.4, foot - 3], fill=c("#d0b480"))
        d.polygon([(x - 3, foot - r * 1.55), (x - 5, foot - r * 2.1), (x, foot - r * 1.9), (x + 5, foot - r * 2.1), (x + 3, foot - r * 1.55)], fill=c("#d0b480"))
        d.line([x - 4, foot - r * 1.6, x + 4, foot - r * 1.6], fill=c("#8a2a22"), width=2)
        d.ellipse([x - 3, foot - r * 0.95, x + 3, foot - r * 0.95 + 6], fill=c("#e8b440"))
        d.point((x, foot - r * 0.95 + 3), fill=c("#8a5a18"))

    def props(self, img, d, t):
        for kind, *a in self.gold:
            if kind == "heap":
                self.heap(d, *a)
            elif kind == "chest":
                self.shadow(img, [[a[0] - 4, a[1] - 3, a[0] + a[2] + 6, a[1] + 3]])
                self.chest(d, *a)
            elif kind == "bars":
                self.bars(d, *a)
            elif kind == "sack":
                self.sack(d, *a)
            elif kind == "gem":
                self.gem(d, *a)
        self.sticks(d)

    def gem(self, d, x, foot, col):
        col = c(col)
        d.polygon([(x - 5, foot - 5), (x - 3, foot - 8), (x + 3, foot - 8), (x + 5, foot - 5), (x, foot + 1)], fill=col)
        d.polygon([(x - 2, foot - 5), (x + 2, foot - 5), (x, foot + 1)], fill=tone(col, 1.35))
        d.line([x - 3, foot - 8, x + 3, foot - 8], fill=tone(col, 1.7))
        d.point((x - 2, foot - 7), fill=(255, 255, 255))

    def sticks(self, d):
        for x, y in self.candles:
            f = y + 9
            d.ellipse([x - 5, f - 1, x + 5, f + 2], fill=c("#b08a3c"))
            d.rectangle([x - 2, y, x + 2, f], fill=c("#efe6d0"))
            d.line([x + 2, y, x + 2, f], fill=c("#c4b898"))


VAULT = {"w": 404, "h": 280, "win": (66, 13, 92, 40), "panes": (24,), "board": None, "floor": 246, "desk_y": 0, "fire": 1.0,
         "rack": 0, "hang": [(119, 24), (285, 24)], "hook": 7, "piers": [4, 104, 300, 400],
         "great": (350, 46, 38), "banks": [(14, 11, 60, 241), (14, 52, 96, 241), (114, 41, 290, 241), (136, 11, 268, 41), (310, 92, 392, 241)],
         "candles": [(150, 254), (322, 252)], "skylight": (79, 26, 60, 60), "calm": (202, 150, 220, 90, 0.35),
         "glints": ((60, 252, 0.0), (228, 262, 0.0), (362, 252, 0.0), (128, 264, 0.0)), "notes": [],
         "gold": [("heap", 58, 274, 54, 20, 3), ("chest", 12, 268, 38, 14, True, 5), ("sack", 112, 268, 1.0), ("sack", 126, 271, 0.8),
                  ("bars", 166, 268, 3), ("heap", 238, 275, 42, 17, 8), ("chest", 262, 268, 32, 12, False, 2),
                  ("heap", 362, 275, 50, 19, 4), ("chest", 344, 268, 38, 14, True, 9), ("heap", 372, 279, 34, 8, 6),
                  ("heap", 72, 279, 44, 8, 11), ("gem", 88, 266, "#d03a4a"), ("gem", 74, 262, "#3a9a5a"), ("gem", 226, 264, "#3a6ad8"), ("gem", 252, 270, "#9a5ad0"), ("gem", 324, 272, "#d03a4a")]}
VAULT_T = {"w": 160, "h": 264, "win": (10, 14, 30, 38), "panes": (24,), "board": None, "floor": 232, "desk_y": 0, "fire": 0.72,
           "rack": 0, "hang": [(145, 24)], "hook": 7, "piers": [],
           "great": (80, 46, 38), "banks": [(5, 62, 156, 228), (122, 40, 156, 62)],
           "candles": [(78, 242)], "skylight": (20, 26, 60, 60), "calm": (80, 150, 100, 90, 0.35),
           "glints": ((36, 240, 0.0), (126, 244, 0.0)), "notes": [],
           "gold": [("heap", 36, 260, 40, 17, 3), ("chest", 8, 255, 34, 13, True, 5), ("bars", 88, 256, 2),
                    ("heap", 130, 261, 34, 16, 8), ("chest", 118, 255, 32, 12, True, 2), ("gem", 56, 254, "#d03a4a"), ("gem", 106, 256, "#3a6ad8")]}


# ---------------------------------------------------------------------------------------------------- the store

class Store(Room):
    """General store: a striped awning over the title, laden shelves, goods on hooks, the counter along the bottom."""

    def room(self):
        rng = random.Random(9)
        img = Image.new("RGBA", (self.w, self.h), c("#7a5232"))
        d = ImageDraw.Draw(img)
        for x in range(0, self.w, 13):  # board wall
            col = c(rng.choice(("#8a5e3a", "#825836", "#926440", "#7c5232")))
            d.rectangle([x, 0, x + 12, self.h], fill=col)
            d.line([x, 0, x, self.h], fill=tone(col, 0.6))
            d.line([x + 1, 0, x + 1, self.h], fill=tone(col, 1.15))
            for _ in range(5):
                y = rng.randint(0, self.h)
                d.line([x + rng.randint(3, 10), y, x + rng.randint(3, 10), y + rng.randint(6, 20)], fill=tone(col, 0.86))
        self.surround(d)
        for s in self.shelves:
            self.shelf(img, d, *s)
        self.awning(d)
        for x in self.piers:
            d.rectangle([x - 5, 0, x + 5, self.h], fill=c("#6a4024"))
            d.line([x - 4, 0, x - 4, self.h], fill=c("#9a663a"))
            d.line([x + 5, 0, x + 5, self.h], fill=c("#3e2412"))
        self.counter(d, rng)
        return img

    def shelf(self, img, d, x0, x1, y, goods):
        """A plank on brackets at y, the goods standing on it."""
        d.rectangle([x0, y - 25, x1, y], fill=c("#5a3820"))  # its shaded back
        for x in range(x0 + 10, x1, 13):
            d.line([x, y - 25, x, y], fill=c("#4a2c18"))
        x = x0 + 3
        wide = {"cloth": 25, "books": 23, "pot": 17, "basket": 25, "rope": 19, "box": 21}
        for g in goods:
            if x + wide.get(g, 13) > x1:
                break
            if g == "pot":  # a glazed crock
                d.ellipse([x, y - 15, x + 13, y], fill=c("#4a7a94"))
                d.rectangle([x + 3, y - 18, x + 10, y - 13], fill=c("#5e92ac"))
                d.line([x + 2, y - 18, x + 11, y - 18], fill=c("#a8d0e0"))
                d.line([x + 1, y - 8, x + 12, y - 8], fill=c("#e8dcb8"))
                x += 17
            elif g == "basket":
                for k, col in enumerate(("#c8443a", "#d8a040", "#c8443a", "#7aa04a")):  # fruit
                    d.ellipse([x + 1 + k * 5, y - 15, x + 7 + k * 5, y - 9], fill=c(col))
                d.polygon([(x, y - 11), (x + 22, y - 11), (x + 19, y - 1), (x + 3, y - 1)], fill=c("#b08448"))
                for k in range(3):
                    d.line([x + 1 + k, y - 9 + k * 3, x + 21 - k, y - 9 + k * 3], fill=c("#7a5628"))
                d.line([x, y - 11, x + 22, y - 11], fill=c("#dcb070"))
                x += 25
            elif g == "rope":  # a coil
                for k in range(4):
                    d.ellipse([x, y - 4 - k * 3, x + 16, y - k * 3], fill=c("#c8a868"), outline=c("#8a6a38"))
                x += 19
            elif g == "box":
                d.rectangle([x, y - 13, x + 18, y - 1], fill=c("#a4723e"), outline=c("#5a3618"))
                d.line([x + 1, y - 12, x + 17, y - 2], fill=c("#7a4e28"))
                d.line([x + 1, y - 12, x + 17, y - 12], fill=c("#d09c60"))
                x += 21
            elif g.startswith("#"):  # a jar with a cork, its fill in this colour
                d.rounded_rectangle([x, y - 14, x + 10, y - 1], 2, fill=c("#a8c4c8"))
                d.rectangle([x + 1, y - 10, x + 9, y - 2], fill=c(g))
                d.line([x + 2, y - 12, x + 2, y - 3], fill=c("#f0fcff"))
                d.rectangle([x + 2, y - 17, x + 8, y - 14], fill=c("#b88850"))
                x += 13
            elif g == "cloth":  # bolts of cloth
                for k, col in enumerate(("#a83a3a", "#3e6a9a", "#d0a040", "#4a8050")):
                    d.rectangle([x, y - 5 - k * 5, x + 20 - k % 2 * 3, y - 1 - k * 5], fill=c(col))
                    d.line([x, y - 5 - k * 5, x + 20 - k % 2 * 3, y - 5 - k * 5], fill=tone(c(col), 1.4))
                    d.ellipse([x + 16 - k % 2 * 3, y - 5 - k * 5, x + 21 - k % 2 * 3, y - 1 - k * 5], fill=tone(c(col), 0.7))
                x += 25
            elif g == "books":
                for k, (col, h) in enumerate((("#7a2e36", 17), ("#2e5a6a", 20), ("#4a6a34", 15), ("#8a6a30", 19))):
                    d.rectangle([x + k * 5, y - h, x + k * 5 + 4, y - 1], fill=c(col))
                    d.line([x + k * 5, y - h, x + k * 5, y - 1], fill=tone(c(col), 1.4))
                    d.line([x + k * 5 + 1, y - h + 4, x + k * 5 + 3, y - h + 4], fill=c("#e0b050"))
                x += 23
            else:
                folder, _, name = g.rpartition("/")
                x += self.put(img, name, x, y, folder or "Items") + 3
        d.rectangle([x0 - 2, y, x1 + 2, y + 3], fill=c("#9a6236"))
        d.line([x0 - 2, y, x1 + 2, y], fill=c("#d0905a"))
        d.line([x0 - 2, y + 3, x1 + 2, y + 3], fill=c("#4a2a14"))
        for x in (x0 + 6, x1 - 8):
            d.polygon([(x, y + 4), (x + 3, y + 4), (x + 3, y + 8)], fill=c("#3a3a44"))

    def awning(self, d):
        d.rectangle([0, 0, self.w, 3], fill=c("#6a4024"))
        d.line([0, 1, self.w, 1], fill=c("#a8703e"))
        w, y1 = 16, self.drop
        for k, x in enumerate(range(-(w * 2 - (self.w // 2 - w // 2) % (w * 2)), self.w, w)):
            col = c("#b83c36" if k % 2 else "#f0e2c4")
            for y in range(3, y1 + 1):  # slopes out towards us: lighter lower down
                d.line([x, y, x + w - 1, y], fill=tone(col, 0.74 + 0.34 * (y - 3) / (y1 - 3)))
            d.rectangle([x, y1, x + w - 1, y1 + 2], fill=tone(col, 0.86))
            d.pieslice([x, y1 - 4, x + w - 1, y1 + 8], 0, 180, fill=tone(col, 0.86))
            d.arc([x, y1 - 4, x + w - 1, y1 + 8], 0, 180, fill=tone(col, 0.6))
            d.line([x, 3, x, y1 + 1], fill=tone(col, 0.68))
        d.line([0, y1, self.w, y1], fill=c("#e0b050"))

    def counter(self, d, rng):
        top = self.desk_y
        d.rectangle([0, top + 9, self.w, self.h], fill=c("#5a341a"))
        for x in range(-20, self.w, 66):
            d.rectangle([x, top + 13, x + 60, self.h + 3], fill=c("#6e4222"), outline=c("#42240f"))
            d.line([x + 1, top + 14, x + 59, top + 14], fill=c("#9a6236"))
        d.rectangle([0, top - 8, self.w, top + 6], fill=c("#a06634"))
        for _ in range(self.w // 5):
            x, y = rng.randint(0, self.w), rng.randint(top - 7, top + 5)
            d.line([x, y, x + rng.randint(6, 26), y], fill=c(rng.choice(("#8e582c", "#ae7440"))))
        d.line([0, top - 8, self.w, top - 8], fill=c("#6a3e1e"))
        d.rectangle([0, top + 6, self.w, top + 9], fill=c("#7a4822"))
        d.line([0, top + 6, self.w, top + 6], fill=c("#d89a5c"))
        d.line([0, top + 10, self.w, top + 10], fill=c("#341c0c"))

    def scales(self, d, x, foot):
        d.rectangle([x - 8, foot - 3, x + 8, foot], fill=c("#8a5a28"))
        d.rectangle([x - 1, foot - 28, x + 1, foot - 3], fill=c("#d0a040"))
        d.line([x - 1, foot - 28, x - 1, foot - 3], fill=c("#ffe08a"))
        d.line([x - 15, foot - 23, x + 15, foot - 27], fill=c("#e0b050"), width=2)
        d.ellipse([x - 2, foot - 31, x + 2, foot - 27], fill=c("#ffe08a"))
        for s, y in ((-15, foot - 23), (15, foot - 27)):
            for k in (-6, 6):
                d.line([x + s, y, x + s + k, y + 13], fill=c("#b8a070"))
            d.pieslice([x + s - 8, y + 8, x + s + 8, y + 18], 0, 180, fill=c("#d0a040"))
            d.line([x + s - 8, y + 13, x + s + 8, y + 13], fill=c("#ffe08a"))
        d.ellipse([x - 19, foot - 13, x - 11, foot - 9], fill=c("#f4cc60"))

    def till(self, d, x, foot):
        d.rectangle([x, foot - 12, x + 34, foot], fill=c("#7a4424"))
        d.rectangle([x + 2, foot - 9, x + 32, foot - 2], fill=c("#94582e"), outline=c("#4a2612"))
        d.ellipse([x + 15, foot - 7, x + 19, foot - 4], fill=c("#f0c860"))
        d.polygon([(x + 3, foot - 12), (x + 7, foot - 24), (x + 30, foot - 24), (x + 32, foot - 12)], fill=c("#c89a40"))
        d.line([x + 7, foot - 24, x + 30, foot - 24], fill=c("#ffe08a"))
        for r in range(2):
            for k in range(5):
                d.rectangle([x + 8 + k * 5, foot - 20 + r * 4, x + 10 + k * 5, foot - 19 + r * 4], fill=c("#f8f0dc"))
        d.rectangle([x + 9, foot - 32, x + 28, foot - 24], fill=c("#8a6428"))
        d.rectangle([x + 11, foot - 30, x + 26, foot - 26], fill=c("#1c2418"))
        d.line([x + 14, foot - 28, x + 23, foot - 28], fill=c("#b8e070"))

    def parcel(self, d, x, foot, w, h, col="#c49a64"):
        d.rectangle([x, foot - h, x + w, foot], fill=c(col))
        d.line([x, foot - h, x + w, foot - h], fill=tone(c(col), 1.25))
        d.line([x + w, foot - h, x + w, foot], fill=tone(c(col), 0.7))
        d.line([x + w // 2, foot - h, x + w // 2, foot], fill=c("#b0302c"))
        d.line([x, foot - h // 2, x + w, foot - h // 2], fill=c("#b0302c"))
        d.ellipse([x + w // 2 - 4, foot - h - 3, x + w // 2, foot - h], outline=c("#d84a3a"))
        d.ellipse([x + w // 2, foot - h - 3, x + w // 2 + 4, foot - h], outline=c("#d84a3a"))

    def crate(self, img, d, x, foot, w, names):
        """A tilted crate of produce on the counter."""
        for k, n in enumerate(names):
            self.put(img, n, x + 1 + k * (w - 26) // max(1, len(names) - 1), foot - 7)
        d.rectangle([x, foot - 13, x + w, foot], fill=c("#9a6a3c"))
        for y in (foot - 13, foot - 6):
            d.rectangle([x, y, x + w, y + 5], fill=c("#b88450"))
            d.line([x, y, x + w, y], fill=c("#e0ac70"))
            d.line([x, y + 6, x + w, y + 6], fill=c("#5a3a1e"))
        for q in (x, x + w - 3):
            d.rectangle([q, foot - 13, q + 3, foot], fill=c("#8a5a30"))

    def props(self, img, d, t):
        for g in self.hung:  # goods on hooks under the awning
            name, x, y = g
            d.line([x, self.drop + 4, x, y + 3], fill=c("#c8b088"))
            s = item(name)
            s = s.crop(s.getbbox())
            img.alpha_composite(s, (int(x - s.width // 2), y))
        foot = self.desk_y + 2
        for kind, x, *a in self.goods:
            if kind != "cat":
                self.shadow(img, [[x - 3, foot - 3, x + (a[0] if a and isinstance(a[0], int) else 34) + 4, foot + 4]], 110)
            if kind == "cat":
                self.cat(d, x, t)
            elif kind == "till":
                self.till(d, x, foot)
            elif kind == "scales":
                self.scales(d, x, foot)
            elif kind == "parcel":
                self.parcel(d, x, foot, *a)
            elif kind == "crate":
                self.crate(img, d, x, foot, *a)
            elif kind == "item":
                self.put(img, a[1], x, foot)
        self.sticks(d)


STORE = {"w": 404, "h": 280, "win": (14, 31, 36, 52), "panes": (40,), "board": None, "floor": 280, "desk_y": 262, "fire": 0.9,
         "rack": 0, "hang": [(52, 40), (351, 40)], "hook": 22, "piers": [2, 402], "drop": 20,
         "shelves": [(363, 397, 53, ["#c23a5a", "#5a9a48"]),
                     (12, 392, 100, ["books", "#5a9a48", "cloth", "pot", "basket", "#c23a5a", "#c23a5a", "box"] * 4), (12, 392, 140, ["#e0a030", "rope", "#c23a5a", "box", "cloth", "#6a5ac0", "pot", "pot"] * 4),
                     (12, 392, 180, ["basket", "#6a5ac0", "books", "rope", "#5a9a48", "cloth", "box"] * 4), (12, 392, 220, ["pot", "#e0a030", "#5a9a48", "books", "box", "basket", "#c23a5a", "rope"] * 4)],
         "hung": [], "candles": [(140, 251), (338, 251)], "skylight": (25, 42, 90, 80), "calm": (202, 60, 150, 50, 0.35),
         "glints": ((227, 236, 0.0), (192, 248, 0.0)), "notes": [],
         "goods": [("crate", 12, 58, ["apple", "cabbage", "apple"]), ("cat", 108), ("parcel", 154, 24, 15), ("parcel", 158, 14, 25, "#d8b888"),
                   ("scales", 210), ("item", 236, 24, "coins"), ("till", 274), ("parcel", 356, 26, 17, "#d8b888"), ("parcel", 384, 14, 12)]}
STORE_T = {"w": 160, "h": 264, "win": (8, 34, 26, 62), "panes": (44,), "board": None, "floor": 264, "desk_y": 242, "fire": 0.68,
           "rack": 0, "hang": [(146, 40)], "hook": 22, "piers": [], "drop": 18,
           "shelves": [(2, 158, y, g * 3) for y, g in ((100, ["pot", "#5a9a48", "cloth", "basket"]), (138, ["#e0a030", "books", "#c23a5a", "rope"]),
                                                       (176, ["basket", "#6a5ac0", "box", "pot"]), (214, ["rope", "#e0a030", "#5a9a48", "cloth", "books"]))],
           "hung": [], "candles": [(62, 231)], "skylight": (17, 48, 80, 70), "calm": (80, 60, 90, 50, 0.35),
           "glints": ((87, 222, 0.0),), "notes": [],
           "goods": [("cat", 26), ("scales", 88), ("till", 118)]}

if __name__ == "__main__":
    for name, scene in (("bank_wide", Vault(VAULT)), ("shop_wide", Store(STORE)), ("bank_tall", Vault(VAULT_T)), ("shop_tall", Store(STORE_T))):
        for look in ("day", "night"):
            scene.frame(look, 0.03).save(os.path.join(HERE, "bg_%s_%s.png" % (name, look)))
