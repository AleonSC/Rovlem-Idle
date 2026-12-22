"""Shared kit for make.py: the canvas (albedo, emissive, how much each pixel catches the lamps), periodic noise, terrain,
and the per-frame lighting pass. Everything wraps in x (scenes tile side by side) and in t (0..1, a 4 s loop)."""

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

N, FPS, TAU = 48, 12, math.tau
W, H, G = 576, 72, 60            # G: the ground line the fighters stand on (24 px up at 2x, as today)
LEVELS = 14
YY, XX = np.mgrid[0:H, 0:W].astype(np.float64)
D = np.tile(BAYER - 0.5, (H // 4 + 1, W // 4 + 1))[:H, :W][..., None]


def c(h):
    return tuple(hexc(h)[:3]) if isinstance(h, str) else tuple(int(v) for v in h)


def arr(h):
    return np.array(c(h), np.float64)


def sin(x):
    return math.sin(TAU * x)


def smooth(a, b, x):
    k = np.clip((x - a) / (b - a), 0, 1)
    return k * k * (3 - 2 * k)


def noise(seed, x, y, cx, cy):
    """Value noise 0..1: cx cells across the width (wraps), cells cy px tall."""
    g = np.random.RandomState(seed).rand(64, cx)
    u, v = np.asarray(x) / W * cx, np.asarray(y) / cy + 7
    i, j = np.floor(u).astype(int), np.floor(v).astype(int)
    fu, fv = u - i, v - j
    fu, fv = fu * fu * (3 - 2 * fu), fv * fv * (3 - 2 * fv)
    a, b = g[j % 64, i % cx], g[j % 64, (i + 1) % cx]
    e, f = g[(j + 1) % 64, i % cx], g[(j + 1) % 64, (i + 1) % cx]
    return (a + (b - a) * fu) * (1 - fv) + (e + (f - e) * fu) * fv


def fbm(seed, x, y, cx, cy, octs=3):
    s = n = 0
    for o in range(octs):
        s = s + noise(seed + o, x, y, cx * 2 ** o, cy / 2 ** o) * 0.5 ** o
        n += 0.5 ** o
    return s / n


def flow(seed, t, vx, vy, cx, cy, octs=3):
    """Noise that drifts by (vx, vy) px a loop with no reset: two drifting copies, each faded out while it jumps back."""
    out, sq = 0, 0
    for k in range(2):
        p = (t + k * 0.5) % 1
        w = 0.5 - 0.5 * math.cos(TAU * p)
        out = out + w * (fbm(seed + 50 * k, XX - vx * (p - 0.5), YY - vy * (p - 0.5), cx, cy, octs) - 0.5)
        sq += w * w
    return 0.5 + out / math.sqrt(sq)


def ridge(seed, base, *parts):
    """A skyline: y per column. parts: (cells across the width, height px)."""
    x = np.arange(W)
    y = np.full(W, float(base))
    for k, (cells, amp) in enumerate(parts):
        y -= (noise(seed + k, x, 0, cells, 1) - 0.5) * 2 * amp
    return y


def peaks(seed, base, tops, rough=3):
    """A mountain skyline through (x, peak y, half width); the highest wins, with a broken edge."""
    x = np.arange(W)
    y = np.full(W, float(base))
    for px, py, hw in tops:
        dx = np.abs((x - px + W / 2) % W - W / 2) / hw
        y = np.minimum(y, py + (base - py) * dx)
    j = (noise(seed, x, 0, 72, 1) - 0.5) * 2 * rough + (noise(seed + 1, x, 0, 190, 1) - 0.5) * rough
    return np.where(y < base, y + j * np.clip((base - y) / 8, 0, 1), y)


class Pen:
    """Draws the same shape into colour, glow (its own light) and catch (how far lamps reach it: far things less)."""

    def __init__(self, img=None, em=None, catch=None):
        self.img = img or Image.new("RGB", (W, H))
        self.em = em or Image.new("L", (W, H))
        self.ca = catch or Image.new("L", (W, H))
        self.ds = [ImageDraw.Draw(i) for i in (self.img, self.em, self.ca)]

    def copy(self):
        return Pen(self.img.copy(), self.em.copy(), self.ca.copy())

    def _do(self, fn, a, col, em, lit, **kw):
        for d, v in zip(self.ds, (c(col), int(em * 255), int(lit * 255))):
            getattr(d, fn)(a, fill=v, **kw)

    def poly(self, pts, col, em=0, lit=1):
        self._do("polygon", [(float(x), float(y)) for x, y in pts], col, em, lit)

    def rect(self, x0, y0, x1, y1, col, em=0, lit=1):
        if x1 >= x0 and y1 >= y0:
            self._do("rectangle", [x0, y0, x1, y1], col, em, lit)

    def ell(self, x0, y0, x1, y1, col, em=0, lit=1):
        if x1 >= x0 and y1 >= y0:
            self._do("ellipse", [x0, y0, x1, y1], col, em, lit)

    def line(self, pts, col, em=0, lit=1, w=1):
        self._do("line", [(float(x), float(y)) for x, y in pts], col, em, lit, width=w)

    def dot(self, x, y, col, em=0, lit=1):
        self._do("point", [(int(x) % W, int(y))], col, em, lit)

    def paste(self, mask, rgb, em=0, lit=1):
        """numpy fill: where mask, take rgb (HxWx3)."""
        a = np.asarray(self.img).copy()
        a[mask] = np.clip(rgb, 0, 255).astype(np.uint8)[mask]
        self.img = Image.fromarray(a)
        for name, v in (("em", em), ("ca", lit)):
            b = np.asarray(getattr(self, name)).copy()
            b[mask] = int(v * 255)
            setattr(self, name, Image.fromarray(b))
        self.ds = [ImageDraw.Draw(i) for i in (self.img, self.em, self.ca)]


def terrain(p, top, dark, light, lit=1.0, seed=1, sun=-1, tex=(48, 6), rough=0.9, slope=0.9, rim=None, bottom=H, haze=None):
    """Land under a skyline, from dark to light: grain, slopes facing the sun (sun: -1 left, 1 right) lit, a bright rim.
    haze: (colour, amount) blended in towards the foot."""
    x = np.arange(W)
    s = np.roll(top, -3) - np.roll(top, 3)                     # > 0: falls to the right
    s = (s + np.roll(s, 2) + np.roll(s, -2)) / 3
    depth = YY - top[None, :]
    shear = XX + depth * 0.6 * sun
    sl = np.interp(shear % W, x, s) / 6
    v = 0.42 + (fbm(seed, XX, YY, tex[0], tex[1]) - 0.5) * 1.5 * rough + np.clip(sl * sun, -1, 1) * -slope * 0.45 * np.exp(-np.clip(depth, 0, 99) / 26)
    v = np.floor(np.clip(v, 0, 1) * 5 + 0.5) / 5
    rgb = arr(dark) + (arr(light) - arr(dark)) * v[..., None]
    if haze:
        k = np.clip(depth / max(6, (bottom - top.min())), 0, 1)[..., None] * haze[1]
        rgb = rgb * (1 - k) + arr(haze[0]) * k
    if rim:
        rgb = np.where((depth < 1)[..., None], arr(rim), rgb)
    p.paste((depth >= 0) & (YY < bottom), rgb, 0, lit)


def tufts(p, rng, n, y0, y1, cols, h=(2, 4), lit=1.0):
    for _ in range(n):
        x, y, k = rng.randint(0, W - 1), rng.randint(y0, y1), rng.randint(*h)
        col = rng.choice(cols)
        p.line([(x, y), (x, y - k)], col, 0, lit)
        p.dot(x + rng.choice([-1, 1]), y - k + 1, col, 0, lit)


def boulder(p, x, y, w, h, dark, mid, light, lit=1.0, sun=-1):
    """A rock standing on y: shadow side, body, lit cap, cracks."""
    p.ell(x - w * 0.6, y - 2, x + w * 0.6, y + 2, [v * 0.45 for v in c(dark)], 0, lit)
    p.poly([(x - w / 2, y), (x - w * 0.46, y - h * 0.55), (x - w * 0.2, y - h * 0.95), (x + w * 0.16, y - h),
            (x + w * 0.42, y - h * 0.62), (x + w / 2, y)], dark, 0, lit)
    o = w * 0.09 * sun
    p.poly([(x - w * 0.36 + o, y - 1), (x - w * 0.34 + o, y - h * 0.55), (x - w * 0.12 + o, y - h * 0.88),
            (x + w * 0.12 + o, y - h * 0.9), (x + w * 0.24 + o, y - h * 0.5), (x + w * 0.2 + o, y - 1)], mid, 0, lit)
    p.poly([(x - w * 0.3 + o, y - h * 0.58), (x - w * 0.12 + o, y - h * 0.88), (x + w * 0.12 + o, y - h * 0.9), (x - w * 0.02 + o, y - h * 0.6)], light, 0, lit)
    p.line([(x + w * 0.05, y - h * 0.6), (x + w * 0.12, y - h * 0.35), (x + w * 0.04, y - h * 0.15)], dark, 0, lit)


def pine(p, x, base, h, dark, light, lean=0.0, lit=1.0, trunk="#2a1e18", sun=-1):
    """A ragged pine: tiers with drooping tips, the sunward side lighter. lean: px the top moves."""
    p.rect(x - 1, base - h * 0.2, x + 1, base, trunk, 0, lit)
    n = max(4, int(h / 6))
    for i in range(n):
        k = i / n
        y0 = base - h * 0.12 - h * 0.88 * (k + 1.3 / n)
        y1 = base - h * 0.12 - h * 0.88 * k
        w = h * 0.27 * (1 - k * 0.86)
        ox = lean * (k + 0.2) ** 1.5
        p.poly([(x + ox, y0), (x + ox - w, y1 + 1), (x + ox - w * 0.45, y1 - 1), (x + ox, y1 + 1), (x + ox + w * 0.45, y1 - 1), (x + ox + w, y1 + 1)], dark, 0, lit)
        p.poly([(x + ox, y0 + 1), (x + ox + sun * w * 0.8, y1), (x + ox + sun * w * 0.3, y1 - 1)], light, 0, lit)


class Scene:
    amb = (0.6, 0.6, 0.7)
    haze = None            # (colour, seed) drifting mist
    sky_rows = ("#000000", "#222222")
    bloom = 0.9

    def __init__(self, name):
        self.name = name
        self.rng = random.Random("combat-living-" + name)
        self.p = Pen()
        self.stars = []
        self.build(self.p)

    def grad(self, *cols, bottom=G):
        """A sky of several colours, top to bottom."""
        ys = np.linspace(0, bottom, len(cols))
        a = np.array([c(k) for k in cols], np.float64)
        return np.stack([np.interp(YY, ys, a[:, k]) for k in range(3)], -1)

    def add_stars(self, n, y1=40):
        self.stars = [(self.rng.randint(0, W - 1), self.rng.randint(0, y1), self.rng.random(), self.rng.random()) for _ in range(n)]

    def star_field(self, rgb, t, k=1.0):
        for x, y, ph, b in self.stars:
            v = (0.35 + 0.65 * b) * (0.75 + 0.35 * sin(t * 2 + ph)) * k
            rgb[y, x] = rgb[y, x] * (1 - v) + np.array([225.0, 230, 255]) * v
        return rgb

    # per scene -----------------------------------------------------------------
    def build(self, p): pass
    def sky(self, t): return self.grad(*self.sky_rows)
    def dyn(self, p, t): pass
    def lights(self, t): return []          # (x, y, rx, ry, rgb 0..1, strength, glow in the air)
    def ambient(self, t): return np.array(self.amb)[None, None, :]
    def air(self, rgb, L, t): return rgb    # mist, rays, snow: over the lit scene
    def post(self, d, t): pass              # exact-colour sparks on top

    def frame(self, t):
        """The finished frame, and the light falling on you (left) and the monster (right)."""
        p = self.p.copy()
        self.dyn(p, t)
        a, em, ca = (np.asarray(i).astype(np.float64) for i in (p.img, p.em, p.ca))
        em, ca = em[..., None] / 255, ca[..., None] / 255
        sky = self.sky(t)
        L = np.zeros((H, W, 3)) + self.ambient(t)
        glow = np.zeros((H, W, 3))
        fL = np.zeros((H, W, 3)) + self.ambient(t)
        for x, y, rx, ry, col, k, g in self.lights(t):
            dx = (XX - x + W / 2) % W - W / 2
            q = np.clip(1 - np.sqrt((dx / rx) ** 2 + ((YY - y) / ry) ** 2), 0, 1)
            pool = (q * q * k)[..., None] * np.array(col)
            fL += pool
            glow += (q ** 3 * g * 255)[..., None] * np.array(col)
        L = L + (fL - L) * ca
        lit = a * L * (1 - em) + a * 1.08 * em
        land = (ca > 0) | (em > 0)
        rgb = np.where(land, lit, sky)
        src = np.clip(a * em, 0, 255).astype(np.uint8)          # bloom: glowing pixels bleed into the air, wrapped
        wide = Image.fromarray(np.concatenate([src[:, -24:], src, src[:, :24]], 1))
        for r, k in ((1.6, 0.5), (6, 1.1)):
            rgb = rgb + np.asarray(wide.filter(ImageFilter.GaussianBlur(r))).astype(np.float64)[:, 24:-24] * k * self.bloom * (1 - em * 0.7)
        rgb = self.air(rgb + glow, fL, t)
        x = np.clip(rgb, 0, 255) / 255 * LEVELS + D
        out = Image.fromarray((np.clip(np.floor(x + 0.5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8))
        self.post(ImageDraw.Draw(out), t)
        tint = []
        for fx in (0.2, 0.8):
            box = fL[30:G, int(W * fx) - 14:int(W * fx) + 14].mean((0, 1))
            tint.append([int(v) for v in np.clip(0.62 + 0.4 * box, 0, 1) * 255])
        return out, tint
