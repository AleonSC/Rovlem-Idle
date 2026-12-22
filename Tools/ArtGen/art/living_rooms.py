"""The Bank and the Shop in "living light" (Settings > Living light backdrops; mockups/bank-shop-living): the Bank page
is a stone vault (walls of deposit boxes, a round steel door at the top right, a barred window, gold and chests along
the floor), the Shop a general store (a striped awning over the title, laden shelves, a counter with the cat, scales and
a till). Built on the Daily tasks' hall (living_daily.py Hall: the lamps, window shaft, dust, moth, dithering and
feathered edges are its), a 4 s loop per look, wide and tall: "bank_living_<look>", "shop_living_<look>" and
"..._portrait", played by RoomBackdrop.cs through LivingLooks. Shown at full strength behind solid boxes, with no still
version: with the setting off the pages are plain. The pages leave a strip free at the foot for the gold and the counter
(RoomBackdrop.Foot: keep its FOOT numbers in step with these scenes).

What moves: the lanterns sway, candles flicker, coins and brass glint, dust drifts in the window's light, a moth circles
a lantern after dark, the scales tip, the shop's cat breathes and flicks its tail.
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

from . import library as lib
from . import living_daily as ld
from .backdrop_kit import FEATHER

c, ART, N, FPS, LOOK_NAMES = ld.c, ld.ART, ld.N, ld.FPS, ld.LOOK_NAMES


def item(name, folder="Items"):
    return Image.open(os.path.join(ART, folder, name + ".png")).convert("RGBA")


def tone(col, k):
    return tuple(max(0, min(255, int(v * k))) for v in col)


class Room(ld.Hall):
    """A Hall with its own room and props; lamps, window shaft, dust and dithering are the Hall's. What never moves is
    drawn once, into the base (room, then still); each frame adds the window, moving() and the lanterns."""
    def __init__(self, lay):
        super().__init__(lay)
        self.still(self.base, ImageDraw.Draw(self.base))

    def still(self, img, d):
        pass

    def moving(self, img, d, t):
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
        self.moving(img, d, t)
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
            cols, rows = (x1 - x0 + 1) // 15, (y1 - y0 + 1) // 10  # whole boxes, centred in the space
            x0 += (x1 - x0 + 1 - cols * 15) // 2
            x1, y1 = x0 + cols * 15 - 1, y0 + rows * 10 - 1
            d.rectangle([x0 - 3, y0 - 3, x1 + 2, y1 + 2], fill=c("#26242c"))
            d.rectangle([x0 - 2, y0 - 2, x1 + 1, y1 + 1], fill=c("#8a6a34"))
            d.rectangle([x0 - 1, y0 - 1, x1, y1], fill=c("#24222a"))
            for y in range(y0, y1, 10):
                for x in range(x0, x1, 15):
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

    def moving(self, img, d, t):
        for x0, y0, x1, y1, ph in self.rolls:  # a coin slips off a heap and hops down it
            p = ((t + ph) % 1) / 0.2
            if p < 1:
                x, y = x0 + (x1 - x0) * p, y0 + (y1 - y0) * p * p - 3 * abs(math.sin(math.pi * 3 * p)) * (1 - p)
                wide = (3, 1, 0, 1)[int(p * 11) % 4]  # it spins
                d.ellipse([x - wide, y - 3, x + wide, y + 1], fill=c("#f4cc60"), outline=c("#8a5a18"))

    def still(self, img, d):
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


# Wide enough for a page 1.86 times as wide as it is tall (the sidebar folded at 16:9): narrower pages crop the sides, so
# what matters stands within the middle 400 px and the sides only carry on the wall and the gold.
VAULT = {"w": 540, "h": 290, "win": (134, 13, 160, 40), "panes": (24,), "board": None, "floor": 256, "desk_y": 0, "fire": 1.0,
         "rack": 0, "hang": [(187, 24), (353, 24)], "hook": 7, "piers": [72, 172, 368, 492],
         "great": (436, 46, 38), "banks": [(4, 11, 62, 251), (82, 11, 128, 251), (82, 52, 164, 251), (182, 41, 358, 251),
                                           (204, 11, 336, 41), (378, 92, 480, 251), (502, 11, 536, 251)],
         "candles": [(218, 264), (390, 262)], "skylight": (147, 26, 60, 60), "calm": (270, 150, 220, 90, 0.35),
         "glints": ((128, 262, 0.0), (296, 272, 0.3), (430, 262, 0.55), (196, 274, 0.75), (237, 262, 0.15), (330, 263, 0.42),
                    (34, 274, 0.62), (506, 272, 0.88)), "notes": [],
         "rolls": [(136, 266, 172, 284, 0.35), (420, 268, 392, 285, 0.8)],
         "gold": [("heap", 24, 286, 46, 18, 13), ("sack", 52, 280, 0.9),
                  ("heap", 126, 284, 54, 20, 3), ("chest", 80, 278, 38, 14, True, 5), ("sack", 180, 278, 1.0), ("sack", 194, 281, 0.8),
                  ("bars", 234, 278, 3), ("heap", 306, 285, 42, 17, 8), ("chest", 330, 278, 32, 12, False, 2),
                  ("heap", 430, 285, 50, 19, 4), ("chest", 412, 278, 38, 14, True, 9), ("heap", 440, 289, 34, 8, 6),
                  ("bars", 470, 282, 2), ("heap", 514, 287, 42, 17, 21),
                  ("heap", 140, 289, 44, 8, 11), ("gem", 156, 276, "#d03a4a"), ("gem", 142, 272, "#3a9a5a"), ("gem", 294, 274, "#3a6ad8"),
                  ("gem", 320, 280, "#9a5ad0"), ("gem", 392, 282, "#d03a4a")]}
VAULT_T = {"w": 160, "h": 264, "win": (14, 14, 34, 38), "panes": (24,), "board": None, "floor": 232, "desk_y": 0, "fire": 0.72,
           "rack": 0, "hang": [(141, 24)], "hook": 7, "piers": [],
           "great": (80, 46, 38), "banks": [(5, 62, 156, 228), (122, 40, 156, 62)],
           "candles": [(76, 242)], "skylight": (24, 26, 60, 60), "calm": (80, 150, 100, 90, 0.35),
           "glints": ((42, 240, 0.0), (126, 244, 0.4), (92, 246, 0.7)), "notes": [],
           "rolls": [(50, 245, 72, 260, 0.35)],
           "gold": [("heap", 40, 260, 40, 17, 3), ("chest", 16, 255, 34, 13, True, 5), ("bars", 84, 256, 2),
                    ("heap", 128, 261, 34, 16, 8), ("chest", 110, 255, 32, 12, True, 2), ("gem", 60, 254, "#d03a4a"), ("gem", 104, 257, "#3a6ad8")]}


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

    def scales(self, d, x, foot, t):
        """Brass scales, tipping a little."""
        tip = round(2 + 1.4 * math.sin(math.tau * t))
        d.rectangle([x - 8, foot - 3, x + 8, foot], fill=c("#8a5a28"))
        d.rectangle([x - 1, foot - 28, x + 1, foot - 3], fill=c("#d0a040"))
        d.line([x - 1, foot - 28, x - 1, foot - 3], fill=c("#ffe08a"))
        d.line([x - 15, foot - 25 + tip, x + 15, foot - 25 - tip], fill=c("#e0b050"), width=2)
        d.ellipse([x - 2, foot - 31, x + 2, foot - 27], fill=c("#ffe08a"))
        for s, y in ((-15, foot - 25 + tip), (15, foot - 25 - tip)):
            for k in (-6, 6):
                d.line([x + s, y, x + s + k, y + 13], fill=c("#b8a070"))
            d.pieslice([x + s - 8, y + 8, x + s + 8, y + 18], 0, 180, fill=c("#d0a040"))
            d.line([x + s - 8, y + 13, x + s + 8, y + 13], fill=c("#ffe08a"))
        d.ellipse([x - 19, foot - 15 + tip, x - 11, foot - 11 + tip], fill=c("#f4cc60"))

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

    def moving(self, img, d, t):
        self.cat(d, self.sleeper, t)
        self.scales(d, self.weigh, self.desk_y + 2, t)

    def still(self, img, d):
        foot = self.desk_y + 2
        self.shadow(img, [[self.weigh - 10, foot - 3, self.weigh + 14, foot + 4]], 110)
        for kind, x, *a in self.goods:
            self.shadow(img, [[x - 3, foot - 3, x + (a[0] if a and isinstance(a[0], int) else 34) + 4, foot + 4]], 110)
            if kind == "till":
                self.till(d, x, foot)
            elif kind == "parcel":
                self.parcel(d, x, foot, *a)
            elif kind == "crate":
                self.crate(img, d, x, foot, *a)
            elif kind == "item":
                self.put(img, a[1], x, foot)
        self.sticks(d)


STORE = {"w": 540, "h": 290, "win": (89, 31, 109, 52), "panes": (40,), "board": None, "floor": 290, "desk_y": 272, "fire": 0.9,
         "rack": 0, "hang": [(72, 40), (433, 40)], "hook": 22, "piers": [2, 538], "drop": 20,
         "shelves": [(8, 58, 53, ["pot", "#5a9a48", "#e0a030"]), (446, 482, 53, ["#c23a5a", "#5a9a48"]), (492, 532, 53, ["books", "#6a5ac0"]),
                     (12, 528, 104, ["books", "#5a9a48", "cloth", "pot", "basket", "#c23a5a", "#c23a5a", "box"] * 5),
                     (12, 528, 146, ["#e0a030", "rope", "#c23a5a", "box", "cloth", "#6a5ac0", "pot", "pot"] * 5),
                     (12, 528, 188, ["basket", "#6a5ac0", "books", "rope", "#5a9a48", "cloth", "box"] * 5),
                     (12, 528, 230, ["pot", "#e0a030", "#5a9a48", "books", "box", "basket", "#c23a5a", "rope"] * 5)],
         "candles": [(208, 261), (406, 261)], "skylight": (99, 42, 90, 80), "calm": (270, 60, 150, 50, 0.35),
         "glints": ((260, 258, 0.0), (318, 262, 0.35), (359, 250, 0.7)), "notes": [], "sleeper": 176, "weigh": 278,
         "goods": [("crate", 24, 46, ["bread", "cheese"]), ("crate", 80, 58, ["apple", "cabbage", "apple"]),
                   ("parcel", 222, 24, 15), ("parcel", 226, 14, 25, "#d8b888"), ("item", 304, 24, "coins"), ("till", 342),
                   ("parcel", 424, 26, 17, "#d8b888"), ("parcel", 452, 14, 12), ("crate", 470, 48, ["pumpkin", "apple"])]}
STORE_T = {"w": 160, "h": 264, "win": (14, 34, 32, 62), "panes": (44,), "board": None, "floor": 264, "desk_y": 242, "fire": 0.68,
           "rack": 0, "hang": [(140, 40)], "hook": 22, "piers": [], "drop": 18,
           "shelves": [(2, 158, y, g * 3) for y, g in ((100, ["pot", "#5a9a48", "cloth", "basket"]), (138, ["#e0a030", "books", "#c23a5a", "rope"]),
                                                       (176, ["basket", "#6a5ac0", "box", "pot"]), (214, ["rope", "#e0a030", "#5a9a48", "cloth", "books"]))],
           "candles": [(64, 231)], "skylight": (23, 48, 80, 70), "calm": (80, 60, 90, 50, 0.35),
           "glints": ((71, 228, 0.0), (127, 222, 0.5)), "notes": [], "sleeper": 34, "weigh": 88, "goods": [("till", 110)]}

SCENES = {"bank": (Vault, VAULT, VAULT_T), "shop": (Store, STORE, STORE_T)}
_made = {}


def frames(page, look, tall=False):
    """The loop's N frames (edges feathered) of a page's room at a look, wide or tall."""
    key = page, tall
    if key not in _made:
        room, wide, upright = SCENES[page]
        _made[key] = room(upright if tall else wide)
    return [_made[key].frame(look, i / N) for i in range(N)]


def specs(draw):
    """Yields (spec name, its BackdropFx spec, frames). The wide loops are cut in three side by side, so a strip stays
    within the 2048 px a texture may be (as living_daily.specs). draw: jobs.ahead's."""
    for page in SCENES:
        for look in LOOK_NAMES:
            f = draw(frames, page, look, False)
            w, h = f[0].size
            part = w // 3
            yield "%s_living_%s" % (page, look), {"scene_w": w, "scene_h": h, "fade_top": FEATHER, "loops": [
                ("living_%s_%s_%d" % (page, look, k), x, 0, FPS, [g.crop((x, 0, x + part, h)) for g in f])
                for k, x in enumerate((0, part, part * 2))]}, f
            f = draw(frames, page, look, True)
            w, h = f[0].size
            yield "%s_living_%s_portrait" % (page, look), {"scene_w": w, "scene_h": h, "fade_top": FEATHER, "loops": [
                ("living_%s_%s_tall" % (page, look), 0, 0, FPS, f)]}, f


def chain(d):
    """Art/Ui/tab_chain: the brass chain a shop tab hangs from (exchange.uss .shop-tab-chain), two links, repeated down."""
    img = Image.new("RGBA", (3, 8))
    p = ImageDraw.Draw(img)
    p.rectangle([0, 0, 2, 3], outline=c("#d8b060"))  # a link face on
    p.point((2, 2), fill=c("#8a6428"))
    p.line([1, 3, 1, 7], fill=c("#a87c38"))  # and one edge on
    p.point((1, 5), fill=c("#f4d890"))
    img.save(os.path.join(d, "tab_chain.png"))
