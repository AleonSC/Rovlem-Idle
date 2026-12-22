"""Shared kit for the pages' "living light" backdrops shown at 60% (living_hall.py: the Reaper's Hall, living_market.py:
the Trading Post): the canvas (colour, own glow, how far lamps reach a pixel), looping noise, the per-frame lighting pass
(ordered-dithered per channel) and the BackdropFx specs. Everything wraps in t (0..1, a 4 s loop). PageScene.cs plays them.
Only + - * / and sqrt on numpy arrays (decay and sines stand in for exp and sin), so every machine draws the same pixels."""

import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .backdrop_kit import FEATHER
from .backdrop_styles import BAYER
from .core import ART, hexc

N, FPS, TAU, LEVELS = 48, 12, math.tau, 12
BLUR = 4  # px: how soft the scene looks behind the page's cards


def c(h):
    return tuple(hexc(h)[:3]) if isinstance(h, str) else tuple(int(max(0, min(255, v))) for v in h)


def arr(h):
    return np.array(c(h), np.float64)


def mul(h, k):
    return c([v * k for v in c(h)])


def mix(a, b, k):
    return c([x + (y - x) * k for x, y in zip(c(a), c(b))])


def sin(x):
    return math.sin(TAU * x)


def decay(x):
    """exp(-x) for x >= 0, as (1 - x/256)^256."""
    v = np.clip(1 - np.asarray(x) / 256, 0, 1)
    for _ in range(8):
        v = v * v
    return v


def sines(xs):
    """sin of each value of a 1-D array."""
    return np.array([math.sin(v) for v in xs])


def item(name, kind="Items"):
    return Image.open(os.path.join(ART, kind, name + ".png")).convert("RGBA")


class Pen:
    """Draws the same shape into colour, glow (its own light) and catch (how far lamps reach it: far things less)."""

    def __init__(self, w, h, imgs=None):
        self.w, self.h = w, h
        self.img, self.em, self.ca = imgs or (Image.new("RGB", (w, h)), Image.new("L", (w, h)), Image.new("L", (w, h)))
        self.ds = [ImageDraw.Draw(i) for i in (self.img, self.em, self.ca)]

    def copy(self):
        return Pen(self.w, self.h, (self.img.copy(), self.em.copy(), self.ca.copy()))

    def _do(self, fn, a, col, em, lit, *rest, **kw):
        for d, v in zip(self.ds, (c(col), int(em * 255), int(lit * 255))):
            getattr(d, fn)(a, *rest, fill=v, **kw)

    def poly(self, pts, col, em=0, lit=1):
        self._do("polygon", [(float(x), float(y)) for x, y in pts], col, em, lit)

    def rect(self, x0, y0, x1, y1, col, em=0, lit=1):
        if x1 >= x0 and y1 >= y0:
            self._do("rectangle", [x0, y0, x1, y1], col, em, lit)

    def ell(self, x0, y0, x1, y1, col, em=0, lit=1):
        if x1 >= x0 and y1 >= y0:
            self._do("ellipse", [x0, y0, x1, y1], col, em, lit)

    def arc(self, x0, y0, x1, y1, a0, a1, col, em=0, lit=1, w=1):
        self._do("arc", [x0, y0, x1, y1], col, em, lit, a0, a1, width=w)

    def line(self, pts, col, em=0, lit=1, w=1):
        self._do("line", [(float(x), float(y)) for x, y in pts], col, em, lit, width=w)

    def dot(self, x, y, col, em=0, lit=1):
        self._do("point", [(int(x), int(y))], col, em, lit)

    def fill(self, mask, rgb, em=0, lit=1):
        """numpy fill: where mask, take rgb (HxWx3 or one colour)."""
        a = np.asarray(self.img).copy()
        a[mask] = np.clip(rgb, 0, 255).astype(np.uint8)[mask] if getattr(rgb, "ndim", 0) == 3 else c(rgb)
        self.img.paste(Image.fromarray(a))
        for im, v in ((self.em, em), (self.ca, lit)):
            b = np.asarray(im).copy()
            b[mask] = int(v * 255)
            im.paste(Image.fromarray(b))

    def sprite(self, im, x, y, em=0, lit=1, k=1.0):
        """A game sprite at its own pixel size, its top left at x, y; k darkens it."""
        a = im.getchannel("A").point(lambda v: 255 if v > 120 else 0)
        rgb = im.convert("RGB")
        if k != 1:
            rgb = rgb.point(lambda v: int(min(255, v * k)))
        x, y = int(round(x)), int(round(y))
        self.img.paste(rgb, (x, y), a)
        self.em.paste(int(em * 255), (x, y, x + im.width, y + im.height), a)
        self.ca.paste(int(lit * 255), (x, y, x + im.width, y + im.height), a)


def crop(im):
    return im.crop(im.getchannel("A").getbbox())


class Scene:
    bloom = 0.9
    blooms = 1      # HxWx1: 0 where a bright thing should not bleed (a day sky)

    def __init__(self, w, h, seed):
        self.W, self.H = w, h
        self.YY, self.XX = np.mgrid[0:h, 0:w].astype(np.float64)
        self.D = np.tile(BAYER - 0.5, (h // 4 + 1, w // 4 + 1))[:h, :w][..., None]
        self.rng = random.Random(seed)
        self.p = Pen(w, h)
        self.build(self.p)
        e = np.clip(np.minimum(np.minimum(self.XX, self.YY), np.minimum(w - 1 - self.XX, h - 1 - self.YY)) / FEATHER, 0, 1)
        self.edge = Image.fromarray((e * e * (3 - 2 * e) * 255).astype(np.uint8), "L")

    # looping noise ------------------------------------------------------------
    def noise(self, seed, x, y, cx, cy):
        g = np.random.RandomState(seed).rand(64, 64)
        u, v = np.asarray(x) / cx + 9, np.asarray(y) / cy + 9
        i, j = np.floor(u).astype(int), np.floor(v).astype(int)
        fu, fv = u - i, v - j
        fu, fv = fu * fu * (3 - 2 * fu), fv * fv * (3 - 2 * fv)
        a, b, e, f = g[j % 64, i % 64], g[j % 64, (i + 1) % 64], g[(j + 1) % 64, i % 64], g[(j + 1) % 64, (i + 1) % 64]
        return (a + (b - a) * fu) * (1 - fv) + (e + (f - e) * fu) * fv

    def fbm(self, seed, x, y, cx, cy, octs=3):
        s = n = 0
        for o in range(octs):
            s = s + self.noise(seed + o, x, y, cx / 2 ** o, cy / 2 ** o) * 0.5 ** o
            n += 0.5 ** o
        return s / n

    def flow(self, seed, t, vx, vy, cx, cy, octs=3):
        """Noise that drifts by (vx, vy) px a loop with no reset: two copies, each faded out while it jumps back."""
        out, sq = 0, 0
        for k in range(2):
            p = (t + k * 0.5) % 1
            w = 0.5 - 0.5 * math.cos(TAU * p)
            out = out + w * (self.fbm(seed + 50 * k, self.XX - vx * (p - 0.5), self.YY - vy * (p - 0.5), cx, cy, octs) - 0.5)
            sq += w * w
        return 0.5 + out / math.sqrt(sq)

    def blob(self, x, y, rx, ry):
        return np.clip(1 - np.sqrt(((self.XX - x) / rx) ** 2 + ((self.YY - y) / ry) ** 2), 0, 1)

    # per scene ----------------------------------------------------------------
    def build(self, p): pass
    def dyn(self, p, t): pass
    def lights(self, t): return []          # (x, y, rx, ry, rgb 0..1, strength, glow in the air)
    def ambient(self, t): return np.array((0.6, 0.6, 0.7))
    def shade(self, t): return 1            # painted shadow, HxW
    def air(self, rgb, L, t): return rgb    # rays, mist: over the lit scene
    def post(self, d, t): pass              # exact-colour sparks on top (RGBA overlay)

    def frame(self, t):
        p = self.p.copy()
        self.dyn(p, t)
        a, em, ca = (np.asarray(i).astype(np.float64) for i in (p.img, p.em, p.ca))
        em, ca = em[..., None] / 255, ca[..., None] / 255
        amb = np.zeros((self.H, self.W, 3)) + self.ambient(t)
        sh = self.shade(t)
        pool, glow = np.zeros_like(amb), np.zeros_like(amb)
        for x, y, rx, ry, col, k, g in self.lights(t):
            q = self.blob(x, y, rx, ry)
            pool += (q * q * k)[..., None] * np.array(col)
            glow += (q * q * q * g * 255)[..., None] * np.array(col)
        L = amb * (sh[..., None] if hasattr(sh, "ndim") else sh) + pool * ca
        rgb = a * L * (1 - em) + a * 1.08 * em
        src = Image.fromarray(np.clip(a * em * self.blooms, 0, 255).astype(np.uint8))
        for r, k in ((1.6, 0.45), (7, 0.9)):    # bloom: glowing pixels bleed into the air
            rgb = rgb + np.asarray(src.filter(ImageFilter.GaussianBlur(r))).astype(np.float64) * k * self.bloom * (1 - em * 0.75)
        rgb = self.air(rgb + glow, L, t)
        x = np.clip(rgb, 0, 255) / 255 * LEVELS + self.D
        out = Image.fromarray((np.clip(np.floor(x + 0.5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8)).convert("RGBA")
        lay = Image.new("RGBA", out.size)
        self.post(ImageDraw.Draw(lay), t)
        out.alpha_composite(lay)
        out.putalpha(self.edge)
        return out


def spec(name, frames):
    """A loop's BackdropFx spec. A wide one is cut in two side by side, or its strip would pass the 2048 px a texture may be."""
    w, h = frames[0].size
    half = w // 2 if w > 240 else w
    parts = [(name + ("_%d" % k if half < w else "_tall"), x, 0, FPS, [f.crop((x, 0, x + half, h)) for f in frames])
             for k, x in enumerate(range(0, w, half))]
    return {"scene_w": w, "scene_h": h, "fade_top": FEATHER, "loops": parts}
