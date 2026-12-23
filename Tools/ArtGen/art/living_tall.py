"""Portrait (144x256) "living light" scenes for the skills whose living light follows the time of day (living_looks.py:
Husbandry, Cooking, Crafting): each drawn upright from its own art, unlit, lit per pixel by its own light at
each look (night, dawn, day, dusk) and ordered-dithered per channel (11 levels), as a 4 s loop per look, like the wide
ones. backdrops.py writes "<skill>_living_<look>_portrait"; LivingLooks.cs plays them on the tall layer in portrait.

- cooking: the pantry upright: narrow dresser bays of preserves at both sides, the round window high in the middle with
  its shaft breathing down onto the counter (dust in it), candle sconces flickering beside it, herbs, garlic and a ham
  swaying on a rail, a steaming pie on the counter, a mouse along a shelf.
- farming, crafting and inscription: drawn upright in their own files (living_farm.py, living_crafting.py, living_inscription.py).
- husbandry: barn.portrait's barn: the door open on the yard at the hour (its light pooling on the straw, dust in it),
  the lantern lit from dusk to dawn, flies round the cow.

Only + - * / sqrt on numpy, so the art check matches on any CPU.
"""

import math
import random

import numpy as np
from PIL import Image, ImageDraw

from . import barn
from . import pantry
from .backdrop_styles import BAYER
from .core import hexc
from .library import Light

N, FPS = 48, 12
TAU = math.tau
W, H = 144, 256
LEVELS = 11
YY, XX = np.mgrid[0:H, 0:W].astype(np.float64)
D = np.tile(BAYER - 0.5, (H // 4 + 1, W // 4 + 1))[:H, :W][..., None]
HOURS = {"night": 23.0, "dawn": 6.5, "day": 12.0, "dusk": 19.0}
WARM = np.array((1.0, 0.72, 0.42))


def c(h):
    return hexc(h)[:3]


def blob(x, y, rx, ry):
    """A soft round falloff (1 at the centre, 0 past the radii), squared."""
    px, py = (XX - x) / rx, (YY - y) / ry
    g = np.clip(1 - np.sqrt(px * px + py * py), 0, 1)
    return g * g


def flick(t, ph, a=0.14, b=0.06):
    return 1 + a * math.sin(TAU * (t * 3 + ph)) + b * math.sin(TAU * (t * 7 + ph))


def finish_frame(alb, L, selflit=None):
    """alb lit by L (the self-lit mask keeps its own colour), dithered, edges feathered."""
    rgb = alb * L
    if selflit is not None:
        rgb = rgb * (1 - selflit) + alb * selflit
    x = np.clip(rgb, 0, 255) / 255 * LEVELS + D
    return Image.fromarray((np.clip(np.floor(x + 0.5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8), "RGB").convert("RGBA")


def feather(out):
    e = np.clip(np.minimum(np.minimum(XX, YY), np.minimum(W - 1 - XX, H - 1 - YY)) / 18, 0, 1)
    out.putalpha(Image.fromarray(((e * e * (3 - 2 * e)) * 255).astype(np.uint8), "L"))
    return out


def dust(d, t, mask, light, box, n=60, seed=5):
    """Motes drifting down through a shaft (where mask > 0.3), glinting in its colour."""
    if light.k < 0.3:
        return
    x0, y0, x1, y1 = box
    r = random.Random(seed)
    for _ in range(n):
        xa, ya = r.uniform(x0, x1), r.uniform(y0, y1)
        y = y0 + (ya - y0 + (y1 - y0) * t) % (y1 - y0)
        x = xa + 3 * math.sin(TAU * t + ya)
        tw = 0.5 + 0.5 * math.sin(TAU * (t * 3 + ya))
        if 0 <= x < W and 0 <= y < H and mask[int(y), int(x)] > 0.3 and tw > 0.3:
            d.point((x, y), fill=light.ray if tw > 0.75 else tuple(int(v * 0.7) for v in light.ray))


# ====================================================================== cooking

class Cooking:
    LOOKS = {  # ambient, the window's strength, the candles'
        "night": ((0.38, 0.40, 0.58), 0.55, 1.0), "dawn": ((0.66, 0.58, 0.62), 0.9, 0.6),
        "day": ((0.88, 0.84, 0.76), 1.0, 0.35), "dusk": ((0.64, 0.52, 0.52), 0.9, 0.75)}
    CX, WY, WR, COUNTER, FLAME_Y = 72, 46, 15, 200, 40
    SCONCES = (44, 100)
    SHELVES = (40, 80, 120, 160)

    def __init__(self):
        rng = random.Random("cooking-tall")
        img = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, W, H], fill=c("#3a4a3a"))  # damask wallpaper
        for y in range(6, H, 16):
            for x in range((y // 16 % 2) * 11, W, 22):
                d.point((x, y), fill=c("#5a6e4a"))
                d.line([(x - 2, y + 2), (x + 2, y + 2)], fill=c("#4a5c40"))
                d.point((x, y + 4), fill=c("#5a6e4a"))
        kinds = (["jar", "jar", "crock", "bottle"], ["cheese", "loaf", "jar"], ["bottle", "bottle", "jar"], ["jar", "crock"])
        for x0, x1 in ((0, 30), (W - 31, W - 1)):  # narrow dresser bays of preserves
            d.rectangle([x0, 0, x1, H], fill=c("#3a2214"))
            d.rectangle([x0 + 3, 0, x1 - 3, self.SHELVES[-1]], fill=c("#1c100a"))
            for i, y in enumerate(self.SHELVES):
                pantry.fill_shelf(d, x0 + 3, x1 - 3, y, rng, kinds[i], 1.2)
                pantry.shelf_board(d, x0 + 3, x1 - 3, y)
            cy0 = self.SHELVES[-1] + 8
            d.rectangle([x0, cy0, x1, H], fill=c("#4a2c18"))
            d.line([(x0, cy0), (x1, cy0)], fill=c("#8a5a32"))
            d.line([(x0, cy0 + 2), (x1, cy0 + 2)], fill=c("#d8a840"))
            d.rectangle([x0 + 4, cy0 + 6, x1 - 4, H + 2], outline=c("#2a180c"))
            d.rectangle([(x0 + x1) // 2, cy0 + 16, (x0 + x1) // 2 + 1, cy0 + 17], fill=c("#f0c860"))
            for px in (x0, x1 - 2):
                d.rectangle([px, 0, px + 2, H], fill=c("#4e301c"))
        cx, wy, wr = self.CX, self.WY, self.WR
        d.ellipse([cx - wr - 9, wy - wr - 9, cx + wr + 9, wy + wr + 9], fill=c("#4a4436"))
        d.line([34, 96, W - 35, 96], fill=c("#6a5030"), width=2)  # the herb rail
        for sx in self.SCONCES:
            fy = self.FLAME_Y
            d.rectangle([sx - 1, fy + 10, sx + 1, fy + 16], fill=c("#a8802a"))
            d.rectangle([sx - 4, fy + 9, sx + 4, fy + 10], fill=c("#e0b040"))
            d.rectangle([sx - 2, fy + 2, sx + 2, fy + 8], fill=c("#f0e8d0"))
            d.line([sx, fy, sx, fy + 2], fill=c("#2a2018"))
        x0, x1, top = 32, W - 33, self.COUNTER  # the counter, a loaf, a bowl of apples, a pie
        d.rectangle([x0, top, x1, top + 6], fill=c("#c89a62"))
        d.line([x0, top, x1, top], fill=c("#f0c890"))
        d.rectangle([x0 + 2, top + 7, x1 - 2, H], fill=c("#6a4426"))
        d.line([x0 + 2, top + 7, x1 - 2, top + 7], fill=c("#2a180c"))
        d.rectangle([x0 + 8, top + 12, x1 - 8, H + 2], outline=c("#4a2c16"))
        pantry.loaf(d, x0 + 3, top, 16, 8)
        d.chord([cx - 12, top - 10, cx + 8, top + 4], 0, 180, fill=c("#d8d0c0"))
        for k, (ax, col) in enumerate(((cx - 8, "#c83a2a"), (cx - 3, "#8ab83a"), (cx + 2, "#d84a30"))):
            d.ellipse([ax - 3, top - 9, ax + 3, top - 3], fill=c(col))
        px = x1 - 16
        d.rectangle([px - 11, top - 2, px + 11, top - 1], fill=c("#8a5a32"))
        d.chord([px - 10, top - 11, px + 10, top + 2], 180, 360, fill=c("#e0a050"))
        d.rectangle([px - 10, top - 5, px + 10, top - 2], fill=c("#c8843a"))
        self.pie = (px, top - 10)
        self.base = img
        self.views = {}

    def scene(self, look, t):
        img = self.base.copy()
        d = ImageDraw.Draw(img)
        for k, x in enumerate(range(42, W - 38, 12)):  # herbs, garlic, the ham, swaying
            sw = 1.4 * math.sin(TAU * t + k * 1.3)
            if k % 3 == 1:
                for j in range(5):
                    gx, gy = x + sw * (j + 1) / 5, 100 + j * 4
                    d.ellipse([gx - 3, gy - 2, gx + 3, gy + 3], fill=c("#ece4d0"))
                    d.point((gx - 1, gy - 1), fill=(255, 255, 255))
            else:
                d.line([x, 96, x + sw * 0.3, 102], fill=c("#a88a5a"))
                col = ("#5a8a3a", "#7a9a4a", "#8a6aa0")[k % 3]
                for j in range(7):
                    d.line([x + sw * 0.3, 102, x + sw + (j - 3) * 1.4, 114 + (j % 2) * 3], fill=c(col))
                d.rectangle([x - 1 + sw * 0.3, 101, x + 1 + sw * 0.3, 103], fill=c("#c83a3a"))
        p = t % 1  # a mouse along the left bay's third shelf
        if p < 0.55:
            x = 4 + p / 0.55 * 22
            y = self.SHELVES[2] - 1
            hop = 1 if int(p * 40) % 2 else 0
            d.ellipse([x - 3, y - 4 - hop, x + 2, y - hop], fill=c("#8a8078"))
            d.point((x - 1, y - 5 - hop), fill=c("#d8a0a0"))
            d.line([x - 3, y - 1, x - 7, y - 2 + hop], fill=c("#b89090"))
        pantry.oculus(img, self.CX, self.WY, self.WR, Light(HOURS[look]), frame_w=4)
        return img

    def frame(self, look, i):
        t = i / N
        amb, win, cand = self.LOOKS[look]
        li = Light(HOURS[look])
        img = self.scene(look, t)
        alb = np.asarray(img.convert("RGB")).astype(np.float64) * 1.15
        L = np.zeros((H, W, 3)) + np.array(amb)
        cx, wy, wr, top = self.CX, self.WY, self.WR, self.COUNTER
        lean = 0.5 * (0.5 - li.p) * 2
        drop = top - wy
        k = np.clip((YY - wy) / drop, 0, 1.3)
        centre = cx + drop * lean * k * 0.6
        half = wr * (0.75 + 0.9 * k)
        shaft = np.clip((half - np.abs(XX - centre)) / 4, 0, 1) * (YY > wy + wr - 2) * (YY < top + 1) * (1.0 - 0.35 * np.clip(k, 0, 1))
        pool = blob(cx + drop * lean * 0.6, top + 2, wr * 2.4, 5)
        glow = blob(cx, wy, 50, 40)
        breathe = 1 + 0.08 * math.sin(TAU * t)
        L += ((shaft * 1.1 + pool * 1.3) * breathe + glow * 0.7)[..., None] * (np.array(li.ray) / 255.0) * li.k * win
        for j, sx in enumerate(self.SCONCES):
            L += (blob(sx, self.FLAME_Y, 50, 44) * flick(t, j * 0.4) * cand * 1.1)[..., None] * WARM
        m = ((XX - cx) ** 2 + (YY - wy) ** 2 <= wr * wr)[..., None] * 1.0
        out = finish_frame(alb, L, m * 0.87)
        d = ImageDraw.Draw(out)
        for j, sx in enumerate(self.SCONCES):
            fl = math.sin(TAU * (t * 3 + j * 0.4))
            d.point((sx, self.FLAME_Y - 1), fill=(255, 240, 180))
            d.point((sx, self.FLAME_Y - 2), fill=(255, 200, 90))
            if fl > -0.3:
                d.point((sx + (1 if fl > 0.6 else 0), self.FLAME_Y - 3), fill=(255, 150, 50))
        steam = Image.new("RGBA", out.size)
        ds = ImageDraw.Draw(steam)
        px, py = self.pie
        for j in range(6):
            p = (t + j / 6) % 1
            sx, sy = px + 3 * math.sin(TAU * (p + t) + j), py - p * 34
            rr = 1 + p * 2.5
            ds.ellipse([sx - rr, sy - rr, sx + rr, sy + rr], fill=(235, 230, 220, int(110 * (1 - p))))
        out.alpha_composite(steam)
        dust(ImageDraw.Draw(out), t, shaft, li, (cx - 40, wy + wr, cx + 40, top), 70)
        return feather(out)


# ====================================================================== husbandry

class Husbandry:
    LOOKS = {  # ambient, the door's strength, the lantern's
        "night": ((0.44, 0.47, 0.66), 0.35, 1.0), "dawn": ((0.70, 0.60, 0.64), 0.65, 0.45),
        "day": ((0.92, 0.88, 0.82), 1.0, 0.0), "dusk": ((0.66, 0.55, 0.54), 0.75, 0.85)}
    DOOR = (52, 120, 92, 212)
    LANTERN = (120, 31)

    def __init__(self):
        self.base = barn.portrait(random.Random("husbandry-portrait"))

    def door(self, img, li, look, t):
        """The yard through the door at the hour (as barn.portrait's, recoloured), its trees stirring."""
        x0, y0, x1, y1 = self.DOOR
        d = ImageDraw.Draw(img)
        for y in range(y0, 178):
            k = (y - y0) / (178 - y0)
            d.line([x0, y, x1, y], fill=tuple(int(li.top[i] + (li.bot[i] - li.top[i]) * k) for i in range(3)))
        night = li.dim / 70.0
        if night > 0.3:
            r = random.Random(9)
            for j in range(8):
                if math.sin(TAU * (t * 2 + j * 0.37)) > -0.4:
                    d.point((r.randint(x0 + 2, x1 - 2), r.randint(y0 + 2, 160)), fill=(220, 228, 255))
        ox = x0 + li.p * (x1 - x0)
        oy = 176 - math.sin(math.pi * li.p) * 46
        d.ellipse([ox - 4, oy - 4, ox + 4, oy + 4], fill=li.orb[:3])
        dim = 1 - 0.55 * night
        g = lambda h: tuple(int(v * dim) for v in c(h))  # noqa: E731
        for j, (tx, th) in enumerate(((x0 + 6, 16), (x0 + 30, 12))):
            sw = 0.6 * math.sin(TAU * (t + j * 0.4))
            d.line([tx, 178 - th // 2, tx, 178], fill=g("#5a4028"))
            for ox_ in (-3, 0, 3):
                d.ellipse([tx + ox_ - 4 + sw, 178 - th, tx + ox_ + 4 + sw, 178 - th + 8], fill=g("#3a6a38"))
        d.rectangle([x0, 178, x1, y1], fill=g("#4a7a40"))
        for y in range(179, y1 + 1):
            f = (y - 179) / (y1 - 179)
            half, cx = 1 + f * 13, 72 + 5 * (1 - f) * math.sin(f * 3)
            d.line([int(cx - half), y, int(cx + half), y], fill=g("#9a7448"))

    def frame(self, look, i):
        t = i / N
        amb, door, lamp = self.LOOKS[look]
        li = Light(HOURS[look])
        img = self.base.copy()
        self.door(img, li, look, t)
        lx, ly = self.LANTERN
        d = ImageDraw.Draw(img)
        d.rectangle([lx - 2, ly + 12, lx + 2, ly + 18], fill=c("#f0c870") if lamp > 0 else c("#4a3a28"))
        alb = np.asarray(img.convert("RGB")).astype(np.float64) * 1.1
        L = np.zeros((H, W, 3)) + np.array(amb)
        x0, y0, x1, y1 = self.DOOR
        ray = np.array(li.ray) / 255.0
        k = np.clip((YY - y1) / (H - y1), 0, 1)
        pool = np.clip((20 + 30 * k - np.abs(XX - 72)) / 8, 0, 1) * (YY > y1 - 2)  # the door's light spilling in
        L += ((pool * 0.9 + blob(72, (y0 + y1) / 2, 70, 80) * 0.5) * door * (1 + 0.06 * math.sin(TAU * t)))[..., None] * ray
        if lamp > 0:
            L += (blob(lx, ly + 16, 70, 64) * flick(t, 0.2) * lamp * 1.2)[..., None] * WARM
        sel = ((XX >= x0) & (XX <= x1) & (YY >= y0) & (YY <= y1))[..., None] * 0.9
        if lamp > 0:
            sel = np.maximum(sel, ((np.abs(XX - lx) <= 2) & (YY >= ly + 12) & (YY <= ly + 18))[..., None] * 1.0)
        out = finish_frame(alb, L, sel)
        d = ImageDraw.Draw(out)
        dust(d, t, pool * door, li, (40, y1 - 4, 104, H), 50)
        r = random.Random(4)  # flies round the cow
        for j in range(4):
            a = TAU * (t * 2 + j / 4)
            fx, fy = 46 + 10 * math.cos(a + j), 214 + 5 * math.sin(a * 2 + j) + r.uniform(-2, 2)
            d.point((fx, fy), fill=(30, 26, 22))
        return feather(out)


SCENES = {"cooking": Cooking, "husbandry": Husbandry}
_made = {}


def frames(sid, look):
    """The portrait loop's N frames at a look (edges feathered), for a skill of living_looks.SKILLS."""
    if sid == "crafting":
        from . import living_crafting  # drawn upright there
        return living_crafting.frames(look, tall=True)
    if sid == "inscription":
        from . import living_inscription  # the same
        return living_inscription.frames(look, tall=True)
    if sid == "farming":
        from . import living_farm  # the same
        return living_farm.frames(look, tall=True)
    if sid not in _made:
        _made[sid] = SCENES[sid]()
    s = _made[sid]
    return [s.frame(look, i) for i in range(N)]
