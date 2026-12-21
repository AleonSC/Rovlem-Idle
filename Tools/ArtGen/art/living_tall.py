"""Portrait (144x256) "living light" scenes for the skills whose living light follows the time of day (living_looks.py:
Husbandry, Farming, Cooking, Crafting): each drawn upright from its own art, unlit, lit per pixel by its own light at
each look (night, dawn, day, dusk) and ordered-dithered per channel (11 levels), as a 4 s loop per look, like the wide
ones. backdrops.py writes "<skill>_living_<look>_portrait"; LivingLooks.cs plays them on the tall layer in portrait.

- cooking: the pantry upright: narrow dresser bays of preserves at both sides, the round window high in the middle with
  its shaft breathing down onto the counter (dust in it), candle sconces flickering beside it, herbs, garlic and a ham
  swaying on a rail, a steaming pie on the counter, a mouse along a shelf.
- crafting: the workshop upright: the window onto the hills (windmill turning, clouds, stars at night) with its shafts
  and dust, the hide on its frame, drying herbs, the pegboard of tools over the workbench, the lantern swinging on its
  chain, candles flickering, a moth round the lantern after dark.
- husbandry: barn.portrait's barn: the door open on the yard at the hour (its light pooling on the straw, dust in it),
  the lantern lit from dusk to dawn, flies round the cow.
- farming: the farm upright: the sky at the hour with the sun or moon, the farmhouse (its windows lit after dusk, smoke
  from the chimney), the windmill turning, a scarecrow, wheat swaying with a gust of light through it, butterflies by
  day and fireflies at night.

Only + - * / sqrt on numpy, so the art check matches on any CPU.
"""

import math
import random

import numpy as np
from PIL import Image, ImageDraw

from . import barn
from . import pantry
from . import workshop
from .backdrop_kit import planks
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


# ====================================================================== crafting

class Crafting:
    LOOKS = {  # ambient, the window's strength, the lamps'
        "night": ((0.40, 0.42, 0.60), 0.8, 0.8), "dawn": ((0.70, 0.64, 0.68), 0.8, 0.45),
        "day": ((0.96, 0.92, 0.84), 0.7, 0.25), "dusk": ((0.70, 0.60, 0.62), 0.8, 0.55)}
    FLOOR = 218
    MOVE = {"frame": (-20, 18), "sill": (-20, 18), "hide": (-12, 20), "herbs": (-27, 0),
            "pegboard": (-114, 90), "bench": (-114, 90)}
    PIVOT = (116, 8)

    def __init__(self):
        img = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(img)
        rng = random.Random(5)
        fl = self.FLOOR
        for x in range(0, W, 16):  # plank walls, as workshop._room
            tone = ("#744c2c", "#684226")[(x // 16) % 2]
            d.rectangle([x, 0, x + 15, fl], fill=c(tone))
            d.line([x, 0, x, fl], fill=c("#8a5c36" if (x // 16) % 2 == 0 else "#7a5030"))
            d.line([x + 15, 0, x + 15, fl], fill=c("#2e1d10"))
            for _ in range(4):
                gx, gy = x + rng.randint(3, 12), rng.randint(12, fl - 40)
                d.line([gx, gy, gx, gy + rng.randint(18, 36)], fill=c("#634026"))
            for ny in (12, fl - 8):
                d.point((x + 7, ny), fill=c("#9a8c7a"))
        d.rectangle([0, 0, W, 8], fill=c("#3a2414"))
        d.line([0, 7, W, 8], fill=c("#24160b"))
        d.rectangle([0, fl, W, H], fill=c("#3f2816"))
        d.line([0, fl - 1, W, fl - 1], fill=c("#6b4729"))
        for row, y in enumerate(range(fl + 1, H, 6)):
            d.line([0, y + 5, W, y + 5], fill=c("#24170c"))
            for x in range((row * 23) % 64, W, 64):
                d.line([x, y, x, y + 5], fill=c("#24170c"))
        for name in ("herbs", "hide", "pegboard", "bench", "frame", "sill"):
            dx, dy = workshop.PLACE[name]
            mx, my = self.MOVE[name]
            workshop._prop(img, name, at=(dx + mx, dy + my), floor=fl)
        x0, y0, x1, y1 = workshop.WIN
        self.win = (x0 - 20, y0 + 18 + 0, x1 - 20, y1 + 18)  # the glass, moved with the frame
        self.candles = ((108 - 20, 66 + 18), (275 - 114, 74 + 90))  # sill, bench (just off the right edge)
        self.base = img

    def lantern_at(self, t):
        a = 0.09 * math.sin(TAU * t)
        return self.PIVOT[0] + 12 * math.sin(a), self.PIVOT[1] + 12 * math.cos(a)

    def frame(self, look, i):
        from . import living_crafting as lc
        t = i / N
        amb, win, lamps = self.LOOKS[look]
        li = Light(HOURS[look])
        img = self.base.copy()
        x0, y0, x1, y1 = self.win
        img.paste(lc.view(li, t), (x0, y0))
        d = ImageDraw.Draw(img)
        lx, ly = self.lantern_at(t)
        d.line([self.PIVOT, (lx, ly)], fill=c("#2a2a2a"))
        lx, ly = int(round(lx)), int(round(ly))
        d.rectangle([lx - 5, ly, lx + 5, ly + 2], fill=c("#2e2e33"))
        d.rectangle([lx - 4, ly + 3, lx + 4, ly + 13], fill=c("#ffcf7a"))
        for x in (lx - 5, lx, lx + 5):
            d.line([x, ly + 3, x, ly + 13], fill=c("#2e2e33"))
        d.rectangle([lx - 5, ly + 14, lx + 5, ly + 15], fill=c("#2e2e33"))
        lamp = (lx, ly + 8)
        alb = np.asarray(img.convert("RGB")).astype(np.float64) * 1.15
        L = np.zeros((H, W, 3)) + np.array(amb)
        k_sun = li.k * win * workshop.sill_fade(li.p)
        floor_y = self.FLOOR + 8
        drop = floor_y - y0
        dx = drop * 0.6 * (0.5 - li.p) * 2
        m = Image.new("L", (W, H))
        md = ImageDraw.Draw(m)
        w = x1 - x0
        for a, b in ((0.0, 0.47), (0.53, 1.0)):
            ax, bx = x0 + w * a, x0 + w * b
            sp = (bx - ax) * 0.6
            q = (y1 - y0) / drop
            md.polygon([(ax + dx * q - sp * q, y1), (bx + dx * q + sp * q, y1), (bx + dx + sp, floor_y), (ax + dx - sp, floor_y)], fill=170)
        md.ellipse([(x0 + x1) / 2 + dx - w * 1.1, floor_y - 5, (x0 + x1) / 2 + dx + w * 1.1, floor_y + 4], fill=150)
        from PIL import ImageFilter
        sh = np.asarray(m.filter(ImageFilter.GaussianBlur(2))).astype(np.float64) / 255.0
        L += (sh * 0.75 * (1 + 0.08 * math.sin(TAU * t)) + blob((x0 + x1) / 2, (y0 + y1) / 2, 60, 50) * 0.45)[..., None] * (np.array(li.ray) / 255.0) * k_sun
        L += (blob(lamp[0], lamp[1], 90, 80) * flick(t, 0, 0.1, 0.05) * lamps * 1.2)[..., None] * np.array((1.0, 0.74, 0.48))
        for j, (cx, cy) in enumerate(self.candles):
            L += (blob(cx, cy + 4, 46, 36) * flick(t, j * 0.4) * (0.2 + lamps * 0.6))[..., None] * np.array((1.0, 0.74, 0.48))
        sel = ((XX >= x0) & (XX <= x1) & (YY >= y0) & (YY <= y1)) | ((np.abs(XX - lamp[0]) <= 4) & (np.abs(YY - lamp[1]) <= 5))
        out = finish_frame(alb, L, sel[..., None] * 0.87)
        d = ImageDraw.Draw(out)
        fl = math.sin(TAU * t * 3)
        d.rectangle([lamp[0] - 1, lamp[1] - 2, lamp[0], lamp[1] + 2], fill=(255, 154, 60))
        d.point((lamp[0] - 1 + (1 if fl > 0.5 else 0), lamp[1] - 3), fill=(255, 242, 176))
        for j, (cx, cy) in enumerate(self.candles):
            fl = math.sin(TAU * (t * 3 + j * 0.4))
            d.point((cx, cy + 1), fill=(255, 240, 180))
            d.point((cx, cy), fill=(255, 200, 90))
            if fl > -0.3:
                d.point((cx + (1 if fl > 0.6 else 0), cy - 1), fill=(255, 150, 50))
        if k_sun > 0.15:
            dust(d, t, sh, li, (x0 - 40, y1, x1 + 60, self.FLOOR + 6), 80)
        if lamps >= 0.7:
            a = TAU * t * 2
            mx, my = lamp[0] + 11 * math.cos(a), lamp[1] + 6 * math.sin(a) + 2 * math.sin(TAU * t * 6)
            wing = 1 if math.sin(TAU * t * 24) > 0 else 0
            d.point((mx, my), fill=(200, 184, 150))
            d.point((mx - 1, my - wing), fill=(170, 154, 120))
            d.point((mx + 1, my - wing), fill=(170, 154, 120))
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


# ====================================================================== farming

class Farming:
    LOOKS = {  # ambient, the sun's (or moon's) light, the windows'
        "night": ((0.34, 0.38, 0.58), 0.35, 1.0), "dawn": ((0.74, 0.64, 0.68), 0.8, 0.35),
        "day": ((1.0, 1.0, 0.96), 0.6, 0.0), "dusk": ((0.62, 0.50, 0.52), 0.9, 0.7)}
    HZ = 150  # the far fields' line

    def __init__(self):
        r = random.Random("farming-tall")
        land = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(land)
        pts = [(x, 128 - 6 * math.sin(x / 26 + 1) - 3 * math.sin(x / 9)) for x in range(0, W + 1, 4)]
        d.polygon(pts + [(W, H), (0, H)], fill=c("#5f7890"))  # far hills
        pts = [(x, 140 - 5 * math.sin(x / 20 + 3)) for x in range(0, W + 1, 4)]
        d.polygon(pts + [(W, H), (0, H)], fill=c("#4f7046"))
        for tx in (8, 30, 122):  # trees
            d.rectangle([tx - 1, 132, tx + 1, 146], fill=c("#3a2a1c"))
            for ox, oy in ((-4, 0), (4, 0), (0, -5)):
                d.ellipse([tx + ox - 6, 126 + oy, tx + ox + 6, 138 + oy], fill=c("#3a5a32"))
        d.rectangle([0, self.HZ, W, H], fill=c("#5a7a38"))
        for y in range(self.HZ + 2, 200, 4):  # crop rows running away
            d.line([0, y, W, y], fill=c("#4a6a2e"))
        hx = 12  # the farmhouse
        d.rectangle([hx, 118, hx + 46, 160], fill=c("#c8b090"))
        d.polygon([(hx - 4, 120), (hx + 23, 98), (hx + 50, 120)], fill=c("#8a3a2a"))
        for k in range(4):
            d.line([hx - 4 + k * 6, 120 - k * 5, hx + 50 - k * 6, 120 - k * 5], fill=c("#6a2a1e"))
        d.rectangle([hx + 34, 96, hx + 40, 112], fill=c("#6a5a50"))  # chimney
        self.chimney = (hx + 37, 94)
        d.rectangle([hx + 20, 142, hx + 28, 160], fill=c("#5a3a22"))
        self.windows = [(hx + 6, 128, hx + 14, 136), (hx + 32, 128, hx + 40, 136)]
        for box in self.windows:
            d.rectangle(box, fill=c("#3a4a5a"))
        mx = 112  # the windmill
        d.polygon([(mx - 7, 160), (mx - 4, 116), (mx + 4, 116), (mx + 7, 160)], fill=c("#e0d4c0"))
        d.polygon([(mx - 6, 117), (mx, 108), (mx + 6, 117)], fill=c("#7a4a2a"))
        d.rectangle([mx - 2, 148, mx + 2, 160], fill=c("#5a3a22"))
        self.hub = (mx, 116)
        for x in range(0, W, 12):  # the fence
            d.rectangle([x + 2, 166, x + 3, 182], fill=c("#7a5a36"))
        d.line([0, 170, W, 170], fill=c("#a07a48"))
        d.line([0, 177, W, 177], fill=c("#8a6a3e"))
        self.land = land
        self.wheat = [(x + r.uniform(-1, 1), y, r.randint(8, 14), r.choice(["#d8b860", "#c8a048", "#e8cc70"]))
                      for y in range(188, H + 6, 3) for x in range(0, W, 3) if r.random() < 0.8]

    def frame(self, look, i):
        t = i / N
        amb, sun, win = self.LOOKS[look]
        li = Light(HOURS[look])
        img = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(img)
        for y in range(H):  # the sky at the hour
            k = min(1.0, y / 150)
            d.line([0, y, W, y], fill=tuple(int(li.top[j] + (li.bot[j] - li.top[j]) * k) for j in range(3)))
        night = li.dim / 70.0
        r = random.Random(11)
        if night > 0.3:
            for j in range(40):
                x, y = r.randint(0, W), r.randint(0, 100)
                if math.sin(TAU * (t * 2 + j * 0.37)) > -0.5:
                    d.point((x, y), fill=(220, 228, 255))
        ox = 10 + li.p * (W - 20)
        oy = 130 - math.sin(math.pi * li.p) * 100
        rr = 7 if li.sun else 5
        d.ellipse([ox - rr, oy - rr, ox + rr, oy + rr], fill=li.orb[:3])
        if not li.sun:
            d.ellipse([ox - rr + 3, oy - rr - 1, ox + rr + 3, oy + rr - 1], fill=tuple(int(li.top[j] + (li.bot[j] - li.top[j]) * oy / 150) for j in range(3)))
        if li.sun:  # clouds drifting by day
            for j in range(3):
                cx = (j * 60 + t * (W + 60)) % (W + 60) - 30
                cy = 24 + j * 16
                d.ellipse([cx - 16, cy - 3, cx + 16, cy + 4], fill=(240, 240, 236))
                d.ellipse([cx - 8, cy - 6, cx + 8, cy + 2], fill=(250, 250, 248))
        img.alpha_composite(self.land)
        d = ImageDraw.Draw(img)
        hx, hy = self.hub
        for j in range(4):
            a = TAU * (t + j / 4)
            d.line([(hx, hy), (hx + 16 * math.cos(a), hy + 16 * math.sin(a))], fill=c("#e8dcc8"), width=2)
        d.ellipse([hx - 2, hy - 2, hx + 2, hy + 2], fill=c("#5a3a22"))
        sx = 74  # the scarecrow, swaying
        sw = 1.2 * math.sin(TAU * t)
        d.line([sx, 210, sx + sw * 0.3, 178], fill=c("#5a4a32"))
        d.line([sx - 10 + sw, 186, sx + 10 + sw, 186 + sw * 0.4], fill=c("#6a5a8a"), width=2)
        d.ellipse([sx - 4 + sw, 172, sx + 4 + sw, 180], fill=c("#d8b860"))
        d.polygon([(sx - 6 + sw, 174), (sx + sw, 166), (sx + 6 + sw, 174)], fill=c("#4a3a2a"))
        gust = -40 + t * (W + 80)
        for x, y, h, col in self.wheat:  # the wheat, swaying in a wave
            s = 1.6 * math.sin(TAU * t - x / 30 + y * 0.02) + 1.2 * max(0.0, 1 - abs(x - gust) / 30)
            d.line([x, y, x + s, y - h], fill=c(col))
            d.point((x + s, y - h), fill=c("#f0dc90"))
        alb = np.asarray(img.convert("RGB")).astype(np.float64)
        L = np.zeros((H, W, 3)) + np.array(amb)
        ray = np.array(li.ray) / 255.0
        L += (blob(ox, oy, 170, 150) * sun)[..., None] * ray
        gl = np.clip(1 - np.abs(XX - gust) / 26, 0, 1) * (YY > 184)  # a gust of light through the wheat
        L += (gl * gl * 0.35 * min(1.0, sun + 0.2))[..., None] * ray
        sel = (YY < 126) * (alb.sum(-1) > 0) * 0.9  # the sky lights itself
        lit = []
        if win > 0:
            for j, (a, b, e, f) in enumerate(self.windows):
                L += (blob((a + e) / 2, f + 6, 26, 18) * win * 0.8 * flick(t, j * 0.3, 0.08, 0.03))[..., None] * WARM
                lit.append((a, b, e, f))
        out = finish_frame(alb, L, sel[..., None])
        d = ImageDraw.Draw(out)
        for a, b, e, f in lit:
            d.rectangle([a, b, e, f], fill=(255, 210, 120))
            d.line([(a + e) // 2, b, (a + e) // 2, f], fill=(90, 60, 40))
        sm = Image.new("RGBA", out.size)  # smoke from the chimney
        sd = ImageDraw.Draw(sm)
        cx, cy = self.chimney
        for j in range(6):
            p = (t + j / 6) % 1
            rr_ = 1 + p * 4
            sx_, sy_ = cx + 6 * p + 2 * math.sin(TAU * (p + t)), cy - p * 34
            sd.ellipse([sx_ - rr_, sy_ - rr_, sx_ + rr_, sy_ + rr_], fill=(200, 200, 200, int(90 * (1 - p))))
        out.alpha_composite(sm)
        d = ImageDraw.Draw(out)
        if li.sun:
            for j in range(4):  # butterflies
                p = j / 4
                x = 20 + j * 34 + 10 * math.sin(TAU * (t + p))
                y = 196 + 6 * math.sin(TAU * (t * 2 + p))
                up = math.sin(TAU * (t * 8 + p)) > 0
                col = ((240, 224, 160), (255, 255, 255), (168, 200, 240), (232, 160, 200))[j]
                d.point((x - 1, y - up), fill=col)
                d.point((x + 1, y - up), fill=col)
        if night > 0.3:
            for j in range(10):  # fireflies
                p = (j * 0.37) % 1
                b = math.sin(TAU * (t * 2 + p))
                if b > 0.2:
                    x = (j * 47) % W + 4 * math.sin(TAU * (t + p))
                    y = 180 + (j * 13) % 60 + 3 * math.sin(TAU * (t * 2 + p))
                    d.point((x, y), fill=(255, 250, 150) if b > 0.7 else (190, 200, 90))
        return feather(out)


SCENES = {"cooking": Cooking, "crafting": Crafting, "husbandry": Husbandry, "farming": Farming}
_made = {}


def frames(sid, look):
    """The portrait loop's N frames at a look (edges feathered), for a skill of living_looks.SKILLS."""
    if sid == "inscription":
        from . import living_inscription  # drawn upright there
        return living_inscription.frames(look, tall=True)
    if sid not in _made:
        _made[sid] = SCENES[sid]()
    s = _made[sid]
    return [s.frame(look, i) for i in range(N)]
