"""The painter behind make.py: layers painted unlit, then lit per pixel by the sun or moon and every lamp, over water that mirrors them."""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))
from art import voyage as vy  # noqa: E402
from art.backdrop_styles import BAYER  # noqa: E402

W, TAU, LEVELS = 432, math.tau, 13
LAMP = (255, 206, 112)
# ambient, orb light, its strength, the orb's place (x, rows over the horizon), lamps lit
LOOKS = {
    "dawn": ((.60, .52, .62), (1.0, .70, .50), .75, (70, 15), .45),
    "day": ((.84, .87, .92), (1.0, .94, .78), .42, (318, 62), 0.0),
    "dusk": ((.52, .42, .54), (1.0, .56, .30), .95, (356, 13), .8),
    "night": ((.27, .31, .52), (.66, .76, 1.0), .42, (112, 58), 1.0),
}


def mix(a, b, k):
    return tuple(int(p + (q - p) * k) for p, q in zip(a, b))


def sh(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


def hx(s):
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def noise1(seed, n, step):
    r = np.random.RandomState(seed)
    g = r.rand(n // step + 3)
    x = np.arange(n) / step
    i = x.astype(int)
    f = x - i
    f = f * f * (3 - 2 * f)
    return g[i] * (1 - f) + g[i + 1] * f


def noise2(seed, h, w, sy, sx):
    r = np.random.RandomState(seed)
    g = r.rand(h // sy + 3, w // sx + 3)
    y, x = np.arange(h) / sy, np.arange(w) / sx
    i, j = y.astype(int), x.astype(int)
    fy, fx = (y - i)[:, None], (x - j)[None]
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a = g[i][:, j] * (1 - fx) + g[i][:, j + 1] * fx
    b = g[i + 1][:, j] * (1 - fx) + g[i + 1][:, j + 1] * fx
    return a * (1 - fy) + b * fy


class Layer:
    """Unlit colour, what shines by itself (em), and how far off it is (haze 0..1)."""

    def __init__(self, w, h, haze=0.0, rim=.5):
        self.im = Image.new("RGBA", (w, h))
        self.em = Image.new("L", (w, h))
        self.d, self.e = ImageDraw.Draw(self.im), ImageDraw.Draw(self.em)
        self.d.fontmode = "1"
        self.w, self.h, self.haze, self.rim = w, h, haze, rim
        self.lights = []

    def glow(self, box, col=LAMP, r=16, k=.8):
        """A lit thing: dark glass by day, its own light after dark, with a pool round it."""
        self.d.rectangle(box, fill=col)
        self.e.rectangle(box, fill=255)
        if r:
            self.lights.append(((box[0] + box[2]) / 2, (box[1] + box[3]) / 2, r, col, k))

    def ridge(self, top, base, cols, seed=1, rough=.35, facet=0.0, slant=.7, edge=None):
        """Land under a skyline: top = its height over base per column. Banded from the crest down, speckled, and (facet) creased
        like rock."""
        h, w = self.h, self.w
        a = np.asarray(self.im).copy()
        yy, xx = np.mgrid[0:h, 0:w]
        crest = base - np.asarray(top)
        dep = yy - crest[None, :]
        ins = (dep >= 0) & (yy <= base) & (np.asarray(top) > .5)[None, :]
        n = noise2(seed, h, w, 3, 5)
        k = dep / np.maximum(6, np.asarray(top)[None, :]) + (n - .5) * rough
        if facet:
            sl = np.gradient(np.convolve(np.pad(np.asarray(top, float), 3, "edge"), np.ones(7) / 7, "valid"))
            q = np.clip((xx + dep * slant * np.where(noise1(seed + 5, w, 24)[None] > .5, 1, -1)).astype(int), 0, w - 1)
            k = k - np.sign(sl[q]) * np.minimum(np.abs(sl[q]), 1) * facet
        idx = np.clip((k * len(cols)).astype(int), 0, len(cols) - 1)
        c = np.array(cols)[idx]
        if edge:
            c = np.where((dep < 1.5)[..., None], np.array(edge), c)
        a[ins, :3] = c[ins]
        a[ins, 3] = 255
        self.im.paste(Image.fromarray(a.astype(np.uint8), "RGBA"))


def peaks(*ps, seed=3, jag=0.0, step=5):
    """A skyline of peaks (middle, half width, height, power): a low power is a plateau, 1 a cone."""
    x = np.arange(W)
    out = np.zeros(W)
    for m, hw, h, p in ps:
        out = np.maximum(out, h * np.clip(1 - (np.abs(x - m) / hw) ** p, 0, 1))
    return np.where(out > 0, np.maximum(0, out + (noise1(seed, W, step) - .5) * jag * np.minimum(1, out / 6)), 0)


def shift(a, dx, dy):
    b = np.zeros_like(a)
    h, w = a.shape
    b[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = a[max(0, -dy):h + min(0, -dy), max(0, -dx):w + min(0, -dx)]
    return b


class Stage:
    """One frame: put() layers back to front, water() between, then finish()."""

    def __init__(self, look, h=150, hz=82, dim=1.0, sky=None, orb=True):
        self.look, self.h, self.hz, self.dim = look, h, hz, dim
        self.amb, self.oc, self.ok, (self.ox, up), self.lamps = LOOKS[look]
        self.oy = hz - up
        self.show_orb = orb
        self.yy, self.xx = np.mgrid[0:h, 0:W].astype(float)
        self.dither = np.tile(BAYER - .5, (h // 4 + 1, W // 4 + 1))[:h, :W][..., None]
        self.pal = sky
        self.lights = []
        self.rgb = np.zeros((h, W, 3))

    def low(self):
        c = vy.sky_at(self.look, .92)
        return np.array(mix(c, self.pal[1], self.pal[2]) if self.pal else c, float)

    def sky(self, t, clouds=5, seed=4, stars=90, storm=False):
        a = self.rgb
        for y in range(self.h):
            c = vy.sky_at(self.look, min(1, y / self.hz))
            if self.pal:
                c = mix(c, mix(self.pal[0], self.pal[1], min(1, y / self.hz)), self.pal[2])
            a[y] = c
        d2 = np.sqrt(((self.xx - self.ox) / 1.7) ** 2 + (self.yy - self.oy) ** 2)
        if self.show_orb:
            a += (np.clip(1 - d2 / 74, 0, 1) ** 2 * (.62 if self.look in ("dawn", "dusk") else .34))[..., None] * np.array(self.oc) * 190
        r = random.Random(seed)
        if self.look == "night":
            for _ in range(stars):
                x, y, p = r.randrange(W), r.randrange(2, self.hz - 8), r.random()
                a[y, x] += (110 + 90 * math.sin(TAU * (t * 2 + p))) * (1 - .6 * y / self.hz)
        if self.show_orb:
            dd = np.sqrt((self.xx - self.ox) ** 2 + (self.yy - self.oy) ** 2)
            m = dd < (8.2 if self.look != "night" else 6.6)
            if self.look == "night":
                m &= np.sqrt((self.xx - self.ox - 3.4) ** 2 + (self.yy - self.oy + 2) ** 2) > 5.6
            a[m] = {"dawn": (255, 226, 170), "day": (255, 250, 220), "dusk": (255, 214, 132), "night": (240, 244, 255)}[self.look]
        for i in range(clouds):  # heaped clouds, lit from the orb's side
            cx = r.uniform(0, W) + 5 * math.sin(TAU * (t + i / clouds))
            cy, s = r.uniform(12, self.hz - 34), r.uniform(.7, 1.35)
            m = np.zeros((self.h, W))
            for _ in range(9):
                q = r.uniform(-1, 1)
                rx, ry = r.uniform(9, 16) * s, r.uniform(4, 8) * s
                m = np.maximum(m, 1 - ((self.xx - cx - q * 34 * s) / rx) ** 2 - ((self.yy - cy + (1 - q * q) * 5 * s) / ry) ** 2)
            m[self.yy > cy + 4 * s] = 0
            body = np.array(vy.sky_at(self.look, .5), float) * (.86 if storm else 1) + (30 if self.look != "night" else 12)
            top = np.array(self.oc) * (250 if self.look != "night" else 120)
            in_ = m > 0
            side = np.clip((self.xx - cx) * (1 if self.ox > cx else -1) / (70 * s) + (cy - self.yy) / (11 * s), 0, 1)
            k = np.clip(m * 2.4, 0, 1)[..., None] * (.62 if self.look != "night" else .5)
            col = body * (1 - side[..., None] * .8) + top * side[..., None] * .8
            a[in_] = (a * (1 - k) + col * k)[in_]

    def pool(self, layers, amb=None):
        self.lights = [q for l in layers for q in l.lights]

    def lit(self, l, t, ox=0, oy=0):
        """A layer's lit colours and its alpha."""
        a = np.asarray(l.im).astype(float)
        al, c = a[..., 3] / 255, a[..., :3]
        em = np.asarray(l.em).astype(float) / 255 * (al > 0)
        yy, xx = self.yy[:l.h, :l.w] + oy, self.xx[:l.h, :l.w] + ox
        if self.lamps < 1:  # unlit glass by day
            g = (em * (1 - self.lamps))[..., None]
            c = c * (1 - g) + np.array((104, 112, 132.)) * g
        L = np.zeros(c.shape) + np.array(self.amb) * self.dim
        reach = np.clip(1 - np.sqrt(((xx - self.ox) / 330) ** 2 + ((yy - self.oy) / 170) ** 2), 0, 1)
        sx, sy = (-1 if self.ox > ox + l.w / 2 else 1), 1
        solid = (al > .5).astype(float)
        rim = np.clip(solid - shift(solid, sx, sy if self.look in ("day", "night") else 0), 0, 1)
        rim = np.maximum(rim, .6 * np.clip(solid - shift(solid, 0, 1), 0, 1))
        if self.show_orb:
            L += (reach * self.ok * (1 + rim * l.rim * 1.6))[..., None] * np.array(self.oc)
        for i, (x, y, r, col, k) in enumerate(self.lights):
            if self.lamps <= 0:
                break
            f = self.lamps * k * (1 + .12 * math.sin(TAU * (3 * t + i * .37)))
            p = np.clip(1 - np.sqrt(((xx - x) / r) ** 2 + ((yy - y) / (r * .85)) ** 2), 0, 1)
            L += (p * p * f)[..., None] * np.array(col) / 200
        out = c * L
        on = (em * self.lamps)[..., None]
        out = out * (1 - on) + (c * 1.06) * on
        return out * (1 - l.haze) + self.low() * l.haze * (1 if not on.any() else 1 - on * .6), al

    def put(self, l, t, ox=0, oy=0):
        """Over what's there. Returns nothing; a sprite layer can stand anywhere."""
        c, al = self.lit(l, t, ox, oy)
        x0, y0, x1, y1 = max(0, ox), max(0, oy), min(W, ox + l.w), min(self.h, oy + l.h)
        if x1 <= x0 or y1 <= y0:
            return
        s = (slice(y0 - oy, y1 - oy), slice(x0 - ox, x1 - ox))
        k = al[s][..., None]
        q = self.rgb[y0:y1, x0:x1]
        self.rgb[y0:y1, x0:x1] = q * (1 - k) + c[s] * k

    def water(self, top, deep, t, chop=1.0, mirror=.62, foam=(236, 246, 250)):
        """The sea: what stands over it mirrored in its swell, brightest at a glance far off, dark and deep up close."""
        hz, h = self.hz, self.h
        src = self.rgb.copy()
        dy = self.yy[hz:] - hz + 1
        xx = self.xx[hz:]
        u, v = xx / (5 + dy * .55), 17 * np.log(dy + 5)
        wv = lambda a, b, n, p: np.sin(a * u + b * v + TAU * (n * t + p) + 1.4 * np.sin(.31 * u + .22 * v + p * 9))
        s = (wv(.62, 1.05, 1, .1) + .8 * wv(-.41, 1.7, 2, .43) + .55 * wv(1.35, 2.6, 2, .77) + .45 * wv(-1.7, 3.3, 3, .2)) / 2.8 * chop
        amp = .8 + dy * .16
        yr = np.clip(hz - dy * 1.02 - s * amp * 1.5, 0, hz - 1).astype(int)
        xr = np.clip(xx + s * (1 + dy * .05), 0, W - 1).astype(int)
        ref = src[yr, xr]
        dep = np.clip(dy / (h - hz), 0, 1)
        L = np.array(self.amb) * self.dim + np.array(self.oc) * self.ok * .55 * (1 if self.show_orb else .3)
        body = (np.array(top, float) * (1 - dep[..., None] ** .7) + np.array(deep, float) * dep[..., None] ** .7) * L
        fr = np.clip(mirror * (1.18 - dep * .85) + s * .16, 0, .95)[..., None]
        out = body * (1 - fr) + ref * fr
        lip = s > .74 - .1 * dep  # crests catching the light, troughs dark
        out[lip] = out[lip] * .55 + (self.low() * .6 + np.array(self.oc) * 120 * L.mean())[None] * .45
        out[s < -.8] *= .8
        if chop > 1.2:
            out[s > 1.2] = np.array(foam) * L.mean() * .95
        if self.show_orb:  # the glitter path
            w = 5 + dy * .62
            g = np.clip(1 - np.abs(xx - self.ox) / w, 0, 1) * (1 - dep * .55)
            tw = np.sin(2.3 * u + 2.9 * v + TAU * (3 * t)) + np.sin(-3.1 * u + 1.9 * v + TAU * (2 * t + .3)) + s
            hit = tw > 2.2 - 2.3 * g
            hit &= g > .02
            out[hit] = out[hit] * .2 + np.array(self.oc) * (250 if self.look != "night" else 205) * .8
        for i, (x, y, r, col, k) in enumerate(self.lights):  # each lamp's light down the water
            if self.lamps <= 0 or r < 9 or y > hz + 30:
                continue
            g = np.clip(1 - np.abs(xx - x) / (1.6 + dy * .07), 0, 1) * np.clip(1 - dy / (10 + r * 1.3), 0, 1)
            hit = (g > .1) & (np.sin(2.2 * v + .8 * u + TAU * (2 * t + i * .3)) + s > .1)
            out[hit] = out[hit] * .45 + np.array(col) * .55 * self.lamps
        self.s = s
        self.rgb[hz:] = out

    def mist(self, y, thick, k, t, seed=9):
        """A bank of mist lying along row y."""
        n = np.concatenate([noise1(seed, W, 40)] * 2)
        m = np.zeros(W)
        for j, sp in enumerate((1, -1)):
            m += np.roll(noise1(seed + j, W, 54), 0) * (.8 + .2 * math.sin(TAU * (t + j * .4)))
        band = np.clip(1 - np.abs(self.yy - y - 2 * np.sin(self.xx / 37 + TAU * t)) / (thick * (.5 + m[None] * .6)), 0, 1) * k
        self.rgb = self.rgb * (1 - band[..., None]) + (self.low() * .75 + 45 * np.array(self.oc)) * band[..., None]
        del n

    def mirror(self, l, ox, oy, wl, t, k=.5):
        """A sprite's own reflection under its waterline (scene row wl)."""
        c, al = self.lit(l, t, ox, oy)
        for y in range(wl + 1, min(self.h, wl + 34)):
            d = y - wl
            sy = wl - int(d * 1.5) - oy
            if not 0 <= sy < l.h:
                continue
            for x in range(max(0, ox), min(W, ox + l.w)):
                s = self.s[y - self.hz, x]
                sx, q = int(x - ox + s * (1.5 + d * .09)), int(sy - s * 2)
                if 0 <= sx < l.w and 0 <= q < l.h and al[q, sx] > .5:
                    f = k * (1 - d / 34) * (1 if s < .6 else .4)
                    self.rgb[y, x] = self.rgb[y, x] * (1 - f) + c[q, sx] * .72 * f

    def dots(self, pts, col, k=1.0):
        for x, y in pts:
            x, y = int(x), int(y)
            if 0 <= x < W and 0 <= y < self.h:
                self.rgb[y, x] = self.rgb[y, x] * (1 - k) + np.array(col, float) * k

    def finish(self, crop=None):
        a = np.clip(self.rgb, 0, 255)
        g = a.mean(-1, keepdims=True)
        a = np.clip(g + (a - g) * 1.16, 0, 255)
        a = np.clip(np.floor(a / 255 * LEVELS + self.dither + .5), 0, LEVELS) * 255 / LEVELS
        im = Image.fromarray(a.astype(np.uint8), "RGB").convert("RGBA")
        if crop:
            im = im.crop(crop)
        w, h = im.size
        y, x = np.mgrid[0:h, 0:w]
        e = np.clip(np.minimum(np.minimum(x, y), np.minimum(w - 1 - x, h - 1 - y)) / 16, 0, 1)
        im.putalpha(Image.fromarray((e * e * (3 - 2 * e) * 255).astype(np.uint8), "L"))
        return im
