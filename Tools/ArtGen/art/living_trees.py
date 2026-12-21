"""Woodcutting's tree scenes in "living light" (Settings → Living light backdrops; mockups/tree-scenes-living): each
tree's own forest (tree_scenes.py, shown behind the node list while you chop it), its theme and layout kept (the same
rng, so every tree stands where it does in the still), drawn in layers and then:
- moving: the far and near trees sway, more at their tops, with a gust rolling across; grass and ferns sway too;
- lit per pixel: the theme's light shafts slant down and breathe, haze glowing in them, dappled light playing on the
  ground under them, the canopy's glow above; then ordered-dithered per channel (11 levels);
- the theme's own life: motes glinting in the shafts, mist drifting (willow, yews), fireflies blinking (royal oak,
  silverbark, old growth yew, elderwood), leaves falling (oak, maple).
Birch and Silverbark draw every trunk under the crowns (the owner's call). One loop per tree: the game tints node scenes
by the hour. backdrops.py writes them as BackdropFx "woodcutting_living_<tree>" with their blurs (Art/LivingBackdrops);
SkillPanel.LivingSpots plays the tree's loop on the scene layer in place of its still.
Only + - * / sqrt floor and dsin on numpy, so the art check matches on any CPU.
"""

import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance

from . import tree_scenes as ts
from .backdrop_kit import mix, wn, wx
from .backdrop_styles import BAYER, dsin
from .core import hexc

N, FPS = 48, 12
TAU = math.tau
W, H = 432, 150
LEVELS = 11
YY, XX = np.mgrid[0:H, 0:W].astype(np.float64)
IY, IX = np.mgrid[0:H, 0:W]
D = np.tile(BAYER - 0.5, (H // 4 + 1, W // 4 + 1))[:H, :W][..., None]
SHAFT_X = [wx(30), wx(75), wx(120), wx(165), wx(210)]


def _enh(img):
    """backdrop_kit.finish's brightness and colour (its vignette and feather come later)."""
    return ImageEnhance.Color(ImageEnhance.Brightness(img).enhance(1.5)).enhance(1.25)


def _arr(img):
    return np.asarray(_enh(img)).astype(np.float64)


def _birch(td, cd, x, base, h, col, rng, bark):
    """tree_scenes.birch split in two (same rng use): the trunk onto td, the crown onto cd, so the crowns of every
    birch in a layer can go over all the trunks (the owner wants the trunks under the leaves)."""
    r = max(3, h // 4)
    cy = base - h + r
    for _ in range(4):
        cx = x + rng.randint(-r // 2, r // 2)
        yy = cy + rng.randint(-r // 3, r // 2)
        cd.ellipse([cx - r + 1, yy - r, cx + r - 1, yy + r], fill=col)
    wd = 1 if h < 40 else 2
    td.rectangle([x, base - h + r, x + wd - 1, base], fill=hexc(bark))
    for y in range(base - h + r + 3, base - 1, 7 + (x % 3)):
        td.line([x, y, x + wd - 1, y], fill=hexc("#2a2620"))


class Scene:
    def __init__(self, key):
        t = self.t = ts.THEMES[key]
        self.key = key
        rng = random.Random(key)
        sky = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(sky)
        a, b = hexc(t.sky[0]), hexc(t.sky[1])
        for y in range(H):
            d.line([0, y, W, y], fill=mix(a, b, y / (H - 1)))
        for _ in range(wn(6)):
            x, y = rng.randint(0, W), rng.randint(-6, 14)
            d.ellipse([x - 14, y - 6, x + 14, y + 6], fill=hexc(t.glow))
        tall = getattr(t, "tall", False)
        self.layers = []  # (rgba array, base y, height, sway amp)
        for (col, lit), h, base, n, amp in ((t.far, 60, 104, 9, 1.0), (t.near, 80, 118, 7, 2.0)):
            h = h + (30 if tall else 0)
            lay = Image.new("RGBA", (W, H))
            d = ImageDraw.Draw(lay)
            crowns = Image.new("RGBA", (W, H))
            cd = ImageDraw.Draw(crowns)
            n = wn(n)
            for i in range(n):
                x = int((i + rng.random() * 0.6) * W / (n - 1)) - 10
                hh, bb = h + rng.randint(-12, 12), base + rng.randint(-3, 3)
                if t.shapes == ("birch",):  # as draw_shape, but every trunk under every crown
                    bark = t.birch_bark or "#d8d4c8"
                    _birch(d, cd, x - 1, bb, hh, hexc(lit), rng, bark)
                    _birch(d, cd, x, bb, hh, hexc(col), random.Random(x), bark)
                else:
                    ts.draw_shape(d, t, x, bb, hh, col, lit, rng)
            lay.alpha_composite(crowns)
            d = ImageDraw.Draw(lay)
            d.rectangle([0, base, W, H], fill=hexc(col))
            self.layers.append((_arr(lay), base, h + 12, amp))
        self.mists = [104, 118] if t.mist else []
        g = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(g)
        d.rectangle([0, 131, W, H], fill=hexc(t.ground))
        d.line([0, 131, W, 131], fill=hexc(t.edge))
        for _ in range(wn(40)):
            x, y = rng.randint(0, W), rng.randint(134, H - 1)
            d.point((x, y), fill=hexc(rng.choice(["#2a2418", "#33302a", "#151a10"])))
        for _ in range(wn(12)):
            x = rng.randint(0, W)
            for dx in (-4, -2, 0, 2, 4):
                d.line([x, 132, x + dx, 127 + abs(dx) // 2], fill=hexc(rng.choice(t.fern)))
        for x in range(0, W, 2):
            if rng.random() < 0.55:
                hh = rng.randint(1, 4)
                d.line([x, 132, x + rng.choice((-1, 0, 1)), 132 - hh], fill=hexc(rng.choice(t.grass)))
            if rng.random() < 0.03:
                d.point((x, 129), fill=hexc(rng.choice(t.flowers)))
        if t.mush:
            for _ in range(wn(5)):
                ts._mushroom(d, rng.randint(4, W - 4), 133)
        if t.leaves:
            for _ in range(wn(30)):
                x, y = rng.randint(0, W), rng.randint(133, H - 2)
                d.line([x, y, x + 1, y], fill=hexc(rng.choice(t.leaves)))
        self.sky = _arr(sky)[..., :3]
        self.ground = (_arr(g), 133, 7, 0.8)
        r = random.Random(key + "-life")
        self.motes = [(r.uniform(0, W), r.uniform(0, 128), r.choice([1, 1, 2]), r.choice(t.motes)) for _ in range(70)]
        self.flies = [(r.uniform(10, W - 10), r.uniform(50, 126), r.uniform(0, 1)) for _ in range(14)] if t.fireflies else []
        self.leaves = [(r.uniform(0, W), r.uniform(0, 1), r.choice(t.leaves)) for _ in range(12)] if t.leaves else []
        sc = t.shaft
        self.shaft_col = np.array(sc[:3]) / 255.0
        self.shaft_k = sc[3] / 30.0
        dx, dy = (XX - W / 2) / (W / 2), (YY - H / 2) / (H / 2)
        a = np.clip((np.sqrt(dx * dx + dy * dy) - 0.55) / 0.85, 0, 1) * (80 / 255)
        self.vig, self.vig_add = (1 - a)[..., None], a[..., None] * np.array((10.0, 8.0, 6.0))

    def _sway(self, arr, base, h, amp, t):
        k = np.clip((base - YY) / h, 0, 1)
        k = k * k
        s = amp * k * (0.6 * math.sin(TAU * t) + 0.5 * dsin(XX * 0.012 - TAU * t))
        src = np.clip(IX - np.floor(s + 0.5).astype(int), 0, W - 1)
        return arr[IY, src]

    def frame(self, t):
        rgb = self.sky.copy()
        for li, (arr, base, h, amp) in enumerate(self.layers + [self.ground]):
            lay = self._sway(arr, base, h, amp, t)
            a = lay[..., 3:4] / 255.0
            rgb = rgb * (1 - a) + lay[..., :3] * a
            if li < len(self.mists):  # a band of mist over this layer, drifting
                band = np.clip(1 - np.abs(YY - (self.mists[li] - 6)) / 9, 0, 1)
                drift = 0.6 + 0.4 * dsin(XX * 0.025 + TAU * t + li)
                m = (band * drift * self.t.mist[3] / 255.0 * 1.6)[..., None]
                rgb = rgb * (1 - m) + np.array(self.t.mist[:3], np.float64) * m
        rgb = rgb * self.vig + self.vig_add
        # the light: ambient, the canopy's glow above, the shafts (breathing), dappled light on the ground
        L = np.zeros((H, W, 3)) + 0.95
        L += (np.clip(1 - YY / 70, 0, 1) * 0.25)[..., None] * self.shaft_col
        shafts = np.zeros((H, W))
        for j, x in enumerate(SHAFT_X):
            lo, hi = x + 22 * YY / H, x + 14 + 30 * YY / H
            s = np.clip(((hi - lo) / 2 + 3 - np.abs(XX - (lo + hi) / 2)) / 7, 0, 1)
            shafts += s * (0.8 + 0.25 * math.sin(TAU * (t + j * 0.23)))
        dap = np.clip(dsin(XX * 0.19 + dsin(YY * 0.3 + TAU * t) * 1.5 + TAU * t) + dsin(XX * 0.11 - TAU * t) - 0.9, 0, 1)
        ground = (YY >= 128)
        L += (shafts * 0.3 * self.shaft_k)[..., None] * self.shaft_col
        L += (dap * ground * (0.25 + shafts * 0.6) * self.shaft_k)[..., None] * self.shaft_col
        rgb = rgb * L + (shafts * 34 * self.shaft_k)[..., None] * self.shaft_col  # haze glowing in the shafts
        x = np.clip(rgb, 0, 255) / 255 * LEVELS + D
        img = Image.fromarray((np.clip(np.floor(x + 0.5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8), "RGB")
        img = img.convert("RGBA")
        self._life(img, t, shafts)
        e = np.clip(np.minimum(np.minimum(XX, YY), np.minimum(W - 1 - XX, H - 1 - YY)) / 18, 0, 1)
        img.putalpha(Image.fromarray(((e * e * (3 - 2 * e)) * 255).astype(np.uint8), "L"))
        return img

    def _life(self, img, t, shafts):
        d = ImageDraw.Draw(img)
        for x0, y0, sp, col in self.motes:  # motes drifting down, glinting in the shafts
            y = (y0 + 128 * t * sp * 0.5) % 128
            x = (x0 + 5 * math.sin(TAU * t + y0)) % W
            lit = shafts[int(y), int(x)] > 0.3
            tw = 0.5 + 0.5 * math.sin(TAU * (t * 2 + y0))
            if lit and tw > 0.3:
                d.point((x, y), fill=(255, 246, 214) if tw > 0.8 else col)
            elif tw > 0.75:
                d.point((x, y), fill=col)
        for x0, p0, col in self.leaves:  # leaves falling, rocking as they go
            p = (t + p0) % 1
            y = -4 + p * 136
            x = x0 + 12 * math.sin(TAU * (p * 2 + p0)) + 20 * p
            rock = math.sin(TAU * (p * 4 + p0))
            d.line([x, y, x + (1 if rock > 0 else -1), y + (1 if abs(rock) < 0.5 else 0)], fill=col)
        if self.flies:  # fireflies blinking, each with a soft glow
            g = Image.new("RGBA", img.size)
            gd = ImageDraw.Draw(g)
            c = hexc(self.t.fireflies)[:3]
            for x0, y0, ph in self.flies:
                p = 0.5 + 0.5 * math.sin(TAU * (t * 2 + ph))
                if p < 0.35:
                    continue
                x, y = x0 + 8 * math.sin(TAU * (t + ph)), y0 + 4 * math.sin(TAU * (t * 2 + ph))
                gd.ellipse([x - 3, y - 3, x + 3, y + 3], fill=c + (int(70 * p),))
                gd.point((x, y), fill=c + (255,))
            img.alpha_composite(g)


def frames(key):
    """The loop's N frames (edges feathered) for a tree in tree_scenes.TREE_IDS."""
    s = Scene(key)
    return [s.frame(i / N) for i in range(N)]
