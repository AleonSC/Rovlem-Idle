"""Combat's "living light" (Settings -> Living light backdrops; mockups/combat-areas-living): every area lit per pixel by its
own light and ordered-dithered (14 levels), as 4 s loops. The scenes are in living_combat_scenes.py, in scene units
(576x72, wrapping in x and in t); this is their kit (canvas, periodic noise, terrain, lighting) and the three views:
- bar: the fight's backdrop (CombatScene, CombatAreaLight.cs), 576x72 at 2x, tiled sideways:
  "living_combat_bar_<area>", with the light falling on each fighter per frame ("combat_bar_<area>" spec, light lines);
- wide and tall: the area behind the Combat page (CombatBackdrop.cs), redrawn twice as large round its landmark,
  432x150 "combat_living_<area>" and 144x256 "..._portrait", edges feathered; their stills (the setting off) are
  Art/CombatBackdrops "<area>" and "<area>_tall".
Only + - * / sqrt floor on numpy arrays, so the art check matches on any CPU.
"""

import math
import multiprocessing
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .backdrop_kit import FEATHER
from .backdrop_styles import BAYER, datan2, dcos, dsin  # noqa: F401 (the scenes' maths)
from .core import hexc

N, FPS, TAU = 48, 12, math.tau
W, H, G = 576, 72, 60            # scene units; G: the ground line the fighters stand on (24 px up in the fight, at 2x)
LEVELS = 14
STILL = 16                       # the frame shown as a still


class _View:
    """The canvas being drawn: s px a scene unit, w x h px, its top-left at (x0, y0); X, Y are each pixel's place."""

    def use(self, s=1, w=W, h=H, x0=0, y0=0):
        self.s, self.w, self.h, self.x0, self.y0 = s, w, h, x0, y0
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
        self.X, self.Y = x0 + xx / s, y0 + yy / s
        self.top = min(0, y0)                                  # things that run off the top start here
        self.dither = np.tile(BAYER - 0.5, (h // 4 + 1, w // 4 + 1))[:h, :w][..., None]

    def zeros(self):
        return np.zeros((self.h, self.w, 3))

    def at(self, x, y):
        """The pixel at the middle of a scene unit."""
        return (float(x) + 0.5 - self.x0) * self.s - 0.5, (float(y) + 0.5 - self.y0) * self.s - 0.5

    def box(self, x0, y0, x1, y1):
        s = self.s
        return [(x0 - self.x0) * s, (y0 - self.y0) * s, (x1 + 1 - self.x0) * s - 1, (y1 + 1 - self.y0) * s - 1]


V = _View()
V.use()


# numpy's exp, log and hypot can differ in the last bit between CPUs: these only use + - * / sqrt floor.
def dexp(x):
    x = np.maximum(x, -700.0)
    k = np.floor(x / 0.6931471805599453 + 0.5)
    r = x - k * 0.6931471805599453
    p = 1.0 / 39916800.0
    for v in (1 / 3628800.0, 1 / 362880.0, 1 / 40320.0, 1 / 5040.0, 1 / 720.0, 1 / 120.0, 1 / 24.0, 1 / 6.0, 0.5, 1.0, 1.0):
        p = p * r + v
    return np.ldexp(p, k.astype(int))


def dlog(x):
    m, e = np.frexp(x)
    z = (m - 0.75) / (m + 0.75)
    q = z * z
    p = 1.0 / 15.0
    for v in (13.0, 11.0, 9.0, 7.0, 5.0, 3.0, 1.0):
        p = p * q + 1.0 / v
    return 2 * z * p + e * 0.6931471805599453 - 0.2876820724517809


def dhyp(x, y):
    return np.sqrt(x * x + y * y)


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


def flow(seed, t, vx, vy, cx, cy, octs=3, x=None, y=None):
    """Noise that drifts by (vx, vy) px a loop with no reset: two drifting copies, each faded out while it jumps back."""
    x, y = (V.X, V.Y) if x is None else (x, y)
    out, sq = 0, 0
    for k in range(2):
        p = (t + k * 0.5) % 1
        w = 0.5 - 0.5 * math.cos(TAU * p)
        out = out + w * (fbm(seed + 50 * k, x - vx * (p - 0.5), y - vy * (p - 0.5), cx, cy, octs) - 0.5)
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
    """Draws the same shape (in scene units) into colour, glow (its own light) and catch (how far lamps reach it)."""

    def __init__(self, img=None, em=None, catch=None):
        size = (V.w, V.h)
        self.img = img or Image.new("RGB", size)
        self.em = em or Image.new("L", size)
        self.ca = catch or Image.new("L", size)
        self.ds = [ImageDraw.Draw(i) for i in (self.img, self.em, self.ca)]

    def copy(self):
        return Pen(self.img.copy(), self.em.copy(), self.ca.copy())

    def _do(self, fn, a, col, em, lit, **kw):
        for d, v in zip(self.ds, (c(col), int(em * 255), int(lit * 255))):
            getattr(d, fn)(a, fill=v, **kw)

    def poly(self, pts, col, em=0, lit=1):
        self._do("polygon", [V.at(x, y) for x, y in pts], col, em, lit)

    def rect(self, x0, y0, x1, y1, col, em=0, lit=1):
        if x1 >= x0 and y1 >= y0:
            self._do("rectangle", V.box(x0, y0, x1, y1), col, em, lit)

    def ell(self, x0, y0, x1, y1, col, em=0, lit=1):
        if x1 >= x0 and y1 >= y0:
            self._do("ellipse", V.box(x0, y0, x1, y1), col, em, lit)

    def line(self, pts, col, em=0, lit=1, w=1):
        """w in scene units; 0: one pixel whatever the view (grass)."""
        self._do("line", [V.at(x, y) for x, y in pts], col, em, lit, width=max(1, w * V.s))

    def dot(self, x, y, col, em=0, lit=1):
        x, y = int(x) % W, int(y)
        if V.s == 1:
            self._do("point", [(x, y)], col, em, lit)
        else:
            self._do("rectangle", V.box(x, y, x, y), col, em, lit)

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


class Over:
    """Exact-colour sparks over the lit frame, in scene units (the ImageDraw calls the scenes' post() uses)."""

    def __init__(self, img):
        self.d = ImageDraw.Draw(img)

    def point(self, p, fill):
        x, y = int(p[0]), int(p[1])
        self.d.rectangle(V.box(x, y, x, y), fill=fill)

    def line(self, pts, fill):
        if not isinstance(pts[0], tuple):
            pts = list(zip(pts[::2], pts[1::2]))
        self.d.line([V.at(x, y) for x, y in pts], fill=fill, width=V.s)

    def ellipse(self, b, outline):
        self.d.ellipse(V.box(*b), outline=outline)


def terrain(p, top, dark, light, lit=1.0, seed=1, sun=-1, tex=(48, 6), rough=0.9, slope=0.9, rim=None, bottom=H, haze=None):
    """Land under a skyline, from dark to light: grain, slopes facing the sun (sun: -1 left, 1 right) lit, a bright rim.
    haze: (colour, amount) blended in towards the foot."""
    x = np.arange(W)
    s = np.roll(top, -3) - np.roll(top, 3)                     # > 0: falls to the right
    s = (s + np.roll(s, 2) + np.roll(s, -2)) / 3
    depth = V.Y - np.interp(V.X, x, top, period=W)
    shear = V.X + depth * 0.6 * sun
    sl = np.interp(shear % W, x, s) / 6
    v = 0.42 + (fbm(seed, V.X, V.Y, tex[0], tex[1], 2 + V.s) - 0.5) * 1.5 * rough + np.clip(sl * sun, -1, 1) * -slope * 0.45 * dexp(-np.clip(depth, 0, 99) / 26)
    v = np.floor(np.clip(v, 0, 1) * 5 + 0.5) / 5
    rgb = arr(dark) + (arr(light) - arr(dark)) * v[..., None]
    if haze:
        k = np.clip(depth / max(6, (bottom - top.min())), 0, 1)[..., None] * haze[1]
        rgb = rgb * (1 - k) + arr(haze[0]) * k
    if rim:
        rgb = np.where((depth < (1 if V.s == 1 else 0.6))[..., None], arr(rim), rgb)
    p.paste((depth >= 0) & (V.Y < bottom), rgb, 0, lit)


def tufts(p, rng, n, y0, y1, cols, h=(2, 4), lit=1.0):
    for _ in range(n * (1 if V.s == 1 else 3)):                 # larger views: finer, thicker grass
        x, y, k = rng.randint(0, W - 1), rng.randint(y0, y1), rng.randint(*h)
        col = rng.choice(cols)
        p.line([(x, y), (x, y - k)], col, 0, lit, 1 if V.s == 1 else 0)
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
        return np.stack([np.interp(V.Y, ys, a[:, k]) for k in range(3)], -1)

    def add_stars(self, n, y1=40):
        self.stars = [(self.rng.randint(0, W - 1), self.rng.randint(0, y1), self.rng.random(), self.rng.random()) for _ in range(n)]
        if V.s > 1:                                              # more sky, more stars (their own rng: the bar's stay put)
            r = random.Random("sky-" + self.name)
            self.stars += [(r.uniform(0, W), r.uniform(V.top, y1), r.random(), r.random()) for _ in range(int(n * 2.5 * (y1 - V.top) / y1))]

    def star_field(self, rgb, t, k=1.0):
        for x, y, ph, b in self.stars:
            x, y = int((x - V.x0) * V.s), int((y - V.y0) * V.s)
            if not (0 <= x < V.w and 0 <= y < V.h):
                continue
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

    def frame(self, t, wraps=True):
        """The finished frame, and the light falling on you (left) and the monster (right) in the fight."""
        p = self.p.copy()
        self.dyn(p, t)
        a, em, ca = (np.asarray(i).astype(np.float64) for i in (p.img, p.em, p.ca))
        em, ca = em[..., None] / 255, ca[..., None] / 255
        sky = self.sky(t)
        L = V.zeros() + self.ambient(t)
        glow = V.zeros()
        fL = V.zeros() + self.ambient(t)
        for x, y, rx, ry, col, k, g in self.lights(t):
            dx, dy = ((V.X - x + W / 2) % W - W / 2) / rx, (V.Y - y) / ry
            q = np.clip(1 - np.sqrt(dx * dx + dy * dy), 0, 1)
            fL += (q * q * k)[..., None] * np.array(col)
            glow += (q * q * q * g * 255)[..., None] * np.array(col)
        L = L + (fL - L) * ca
        lit = a * L * (1 - em) + a * 1.08 * em
        rgb = np.where((ca > 0) | (em > 0), lit, sky)
        src = np.clip(a * em, 0, 255).astype(np.uint8)          # bloom: glowing pixels bleed into the air
        m = 24 * V.s
        wide = Image.fromarray(np.pad(src, ((0, 0), (m, m), (0, 0)), "wrap" if wraps else "edge"))
        for r, k in ((1.6, 0.5), (6, 1.1)):
            rgb = rgb + np.asarray(wide.filter(ImageFilter.GaussianBlur(r * V.s))).astype(np.float64)[:, m:-m] * k * self.bloom * (1 - em * 0.7)
        rgb = self.air(rgb + glow, fL, t)
        x = np.clip(rgb, 0, 255) / 255 * LEVELS + V.dither
        out = Image.fromarray((np.clip(np.floor(x + 0.5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8))
        self.post(Over(out), t)
        tint = []
        if wraps:
            for fx in (0.2, 0.8):
                x = int(W * fx)
                box = fL[30:G, x - 14:x + 14].mean((0, 1))
                tint.append("#%02x%02x%02x" % tuple(int(v) for v in np.clip(0.62 + 0.4 * box, 0, 1) * 255))
        return out, tint


# ---------------------------------------------------------------------------------------- the views, for backdrops.py

def bar(area):
    """The fight's N frames (576x72, opaque) and the tints of you and the monster in each."""
    from .living_combat_scenes import AREAS
    V.use()
    s = AREAS[area](area)
    frames, tints = zip(*[s.frame(i / N) for i in range(N)])
    return [f.convert("RGBA") for f in frames], list(tints)


def page(area, tall=False):
    """The area behind the Combat page: N frames, twice as large round its landmark, edges feathered."""
    from .living_combat_scenes import AREAS, CENTRE, TALL_CENTRE
    w, h = (144, 256) if tall else (432, 150)
    V.use(2, w, h, (TALL_CENTRE if tall else CENTRE).get(area, 288) - w // 4, H - h // 2)
    try:
        s = AREAS[area](area)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
        e = np.clip(np.minimum(np.minimum(xx, yy), np.minimum(w - 1 - xx, h - 1 - yy)) / FEATHER, 0, 1)
        alpha = Image.fromarray(((e * e * (3 - 2 * e)) * 255).astype(np.uint8))
        out = []
        for i in range(N):
            f = s.frame(i / N, False)[0].convert("RGBA")
            f.putalpha(alpha)
            out.append(f)
        return out
    finally:
        V.use()


def _one(area):
    return area, bar(area), page(area), page(area, True)


def build():
    """(area, (bar frames, tints), wide frames, tall frames) for every area, drawn side by side on the machine's cores."""
    from .living_combat_scenes import AREAS
    with multiprocessing.get_context("fork").Pool(min(4, multiprocessing.cpu_count())) as pool:
        return pool.map(_one, list(AREAS), 1)
