"""Kit for scene.py: a canvas whose pixels know their colour, which way they face, how glossy they are and how much light
of their own they give, so the window, the candles and the lanterns light every jar from the right side at any hour.
Only + - * / sqrt floor on numpy arrays, as the game's art check wants (sines go through living_combat.dsin)."""

import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Tools", "ArtGen"))
from art.backdrop_styles import BAYER  # noqa: E402
from art.living_combat import dsin  # noqa: E402,F401

TAU, LEVELS = math.tau, 15


def c(h):
    if not isinstance(h, str):
        return np.asarray(h, dtype=np.float64)
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float64)


def mix(a, b, k):
    return c(a) * (1 - k) + c(b) * k


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def grain(w, h, seed, sx, sy):
    """Value noise 0..1, sx by sy pixels a cell (long along a plank's grain)."""
    r = np.random.RandomState(int(abs(seed)))
    gw, gh = int(w / sx) + 3, int(h / sy) + 3
    g = r.random_sample((gh, gw))
    y, x = np.mgrid[0:h, 0:w].astype(np.float64)
    x, y = x / sx, y / sy
    xi, yi = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - xi, y - yi
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    return (g[yi, xi] * (1 - fx) + g[yi, xi + 1] * fx) * (1 - fy) + (g[yi + 1, xi] * (1 - fx) + g[yi + 1, xi + 1] * fx) * fy


class Pad:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.rgb = np.zeros((h, w, 3))
        self.nx, self.ny = np.zeros((h, w)), np.zeros((h, w))
        self.em, self.gl = np.zeros((h, w)), np.zeros((h, w))
        self.occ = np.ones((h, w))
        self.a = np.zeros((h, w), bool)
        self.box = [w, h, 0, 0]  # what has been drawn on

    PARTS = ("rgb", "nx", "ny", "em", "gl", "occ", "a")

    def copy(self):
        o = Pad.__new__(Pad)
        o.w, o.h, o.box = self.w, self.h, list(self.box)
        for k in self.PARTS:
            setattr(o, k, getattr(self, k).copy())
        return o

    def new(self):
        return Pad(self.w, self.h)

    # -------------------------------------------------------------- drawing

    def put(self, x, y, m, col, nx=0.0, ny=0.0, em=0.0, gl=0.0):
        """The mask m (a small array) with its top left at (x, y); every other part one value or an array like m."""
        x, y = int(x), int(y)
        h, w = m.shape
        x0, y0, x1, y1 = max(0, x), max(0, y), min(self.w, x + w), min(self.h, y + h)
        if x0 >= x1 or y0 >= y1:
            return
        s, t = (slice(y0, y1), slice(x0, x1)), (slice(y0 - y, y1 - y), slice(x0 - x, x1 - x))
        mm = m[t]
        col = c(col) if not isinstance(col, np.ndarray) else col
        self.rgb[s][mm] = col[t][mm] if col.ndim == 3 else col
        for name, v in (("nx", nx), ("ny", ny), ("em", em), ("gl", gl)):
            getattr(self, name)[s][mm] = v[t][mm] if isinstance(v, np.ndarray) else v
        self.a[s] |= mm
        b = self.box
        self.box = [min(b[0], x0), min(b[1], y0), max(b[2], x1), max(b[3], y1)]

    def rect(self, x0, y0, x1, y1, col, nx=0.0, ny=0.0, em=0.0, gl=0.0):
        x0, y0, x1, y1 = (int(round(v)) for v in (x0, y0, x1, y1))
        if x1 >= x0 and y1 >= y0:
            self.put(x0, y0, np.ones((y1 - y0 + 1, x1 - x0 + 1), bool), col, nx, ny, em, gl)

    def bevel(self, x0, y0, x1, y1, col, k=1.25, dk=.6, gl=0.0):
        """A flat face with a lit top edge and a dark foot."""
        self.rect(x0, y0, x1, y1, col, gl=gl)
        self.rect(x0, y0, x1, y0, np.minimum(c(col) * k, 255), ny=-.6, gl=gl)
        self.rect(x0, y1, x1, y1, c(col) * dk, ny=.6)

    def cyl(self, x0, y0, x1, y1, col, gl=0.0, curve=1.0, em=0.0, cut=0, top=0):
        """An upright cylinder: cut/top round its foot's and top's corners off."""
        x0, y0, x1, y1 = (int(round(v)) for v in (x0, y0, x1, y1))
        w, h = x1 - x0 + 1, y1 - y0 + 1
        if w < 1 or h < 1:
            return
        yy, xx = np.mgrid[0:h, 0:w]
        u = (xx + .5) / w * 2 - 1
        m = np.ones((h, w), bool)
        e = np.minimum(xx, w - 1 - xx)
        for k in range(cut):
            m &= ~((yy >= h - cut + k) & (e <= k))
        for k in range(top):
            m &= ~((yy < top - k) & (e <= k))
        ny = np.where(yy < top, -.5, 0.0)
        self.put(x0, y0, m, col, u * np.abs(u) * curve * .95, ny, em, gl)

    def ball(self, cx, cy, rx, ry, col, gl=0.0, em=0.0, flat=1.0, y1=None):
        """A ball or egg; y1: cut off below this line."""
        x0, y0, xb, yb = int(math.floor(cx - rx)), int(math.floor(cy - ry)), int(math.ceil(cx + rx)), int(math.ceil(cy + ry))
        yy, xx = np.mgrid[y0:yb + 1, x0:xb + 1].astype(np.float64)
        u, v = (xx - cx) / (rx + .35), (yy - cy) / (ry + .35)
        m = u * u + v * v <= 1
        if y1 is not None:
            m &= yy <= y1
        self.put(x0, y0, m, col, u * flat * .95, v * flat * .95, em, gl)

    def poly(self, pts, col, nx=0.0, ny=0.0, em=0.0, gl=0.0):
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        x0, y0 = int(math.floor(min(xs))), int(math.floor(min(ys)))
        im = Image.new("1", (int(math.ceil(max(xs))) - x0 + 1, int(math.ceil(max(ys))) - y0 + 1))
        ImageDraw.Draw(im).polygon([(x - x0, y - y0) for x, y in pts], fill=1, outline=1)
        self.put(x0, y0, np.asarray(im), col, nx, ny, em, gl)

    def line(self, pts, col, nx=0.0, ny=0.0, em=0.0, gl=0.0, width=1):
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        x0, y0 = int(math.floor(min(xs))) - width, int(math.floor(min(ys))) - width
        im = Image.new("1", (int(math.ceil(max(xs))) - x0 + 1 + width, int(math.ceil(max(ys))) - y0 + 1 + width))
        ImageDraw.Draw(im).line([(x - x0, y - y0) for x, y in pts], fill=1, width=width)
        self.put(x0, y0, np.asarray(im), col, nx, ny, em, gl)

    def dot(self, x, y, col, em=0.0, nx=0.0, ny=0.0, gl=0.0):
        self.put(int(round(x)), int(round(y)), np.ones((1, 1), bool), col, nx, ny, em, gl)

    def tint(self, m, k):
        """Colour times k (a number or an array) where the full-size mask m is."""
        self.rgb[m] *= k[m][:, None] if isinstance(k, np.ndarray) else k

    def wood(self, x0, y0, x1, y1, col, seed=1, across=True, amt=.34, gl=.12, knots=0):
        """A plank: long grain, a few dark streaks."""
        x0, y0, x1, y1 = (int(round(v)) for v in (x0, y0, x1, y1))
        w, h = x1 - x0 + 1, y1 - y0 + 1
        if w < 1 or h < 1:
            return
        a = grain(w, h, seed, 26, 1.6) if across else grain(w, h, seed, 1.6, 26)
        b = grain(w, h, seed + 7, 9, 1.0) if across else grain(w, h, seed + 7, 1.0, 9)
        k = 1 - amt / 2 + amt * (.65 * a + .35 * b)
        k = np.where(b > .86, k * .80, k)
        self.put(x0, y0, np.ones((h, w), bool), c(col) * k[..., None], gl=gl)

    # -------------------------------------------------------------- putting one on another

    def comp(self, o, edge=.55, shadow=None, soft=2):
        """Lay the pad o on this one: its outline darkened by edge, a shadow (dx, dy, strength) cast on what is behind."""
        x0, y0, x1, y1 = o.box
        if x0 >= x1:
            return
        if shadow:
            dx, dy, k = shadow
            r = 6 + abs(dx) + abs(dy)
            X0, Y0, X1, Y1 = max(0, x0 - r), max(0, y0 - r), min(self.w, x1 + r), min(self.h, y1 + r)
            m = np.zeros((Y1 - Y0, X1 - X0))
            for i in range(1, 4):  # nearer steps darker, so it falls off the object
                sx, sy = int(round(dx * i / 3)), int(round(dy * i / 3))
                a = np.zeros_like(m, bool)
                ax0, ay0, ax1, ay1 = max(X0, x0 + sx), max(Y0, y0 + sy), min(X1, x1 + sx), min(Y1, y1 + sy)
                if ax0 < ax1 and ay0 < ay1:
                    a[ay0 - Y0:ay1 - Y0, ax0 - X0:ax1 - X0] = o.a[ay0 - sy:ay1 - sy, ax0 - sx:ax1 - sx]
                m = np.maximum(m, a * (1.0 - .22 * (i - 1)))
            if soft:
                m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(soft / 2))) / 255.0
            self.occ[Y0:Y1, X0:X1] *= 1 - m * k
        s = (slice(y0, y1), slice(x0, x1))
        m = o.a[s]
        rgb = o.rgb[s]
        if edge < 1:
            p = np.pad(m, 1)
            inner = p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
            e = m & ~inner & (o.em[s] < .3)
            rgb = np.where(e[..., None], rgb * edge, rgb)
        self.rgb[s][m] = rgb[m]
        for k in ("nx", "ny", "em", "gl", "occ"):
            getattr(self, k)[s][m] = getattr(o, k)[s][m]
        self.a[s] |= m
        b = self.box
        self.box = [min(b[0], x0), min(b[1], y0), max(b[2], x1), max(b[3], y1)]


class Light:
    """A lamp in front of the wall: at (x, y), z px out, reaching rx by ry, its colour (0..1) and strength; spill: how much
    of it glows in the air round it; front: how much of it reaches faces turned away."""

    def __init__(self, x, y, z, rx, ry, col, k, spill=0.0, wrap=.35, spec=1.0):
        self.x, self.y, self.z, self.rx, self.ry = x, y, z, rx, ry
        self.col, self.k, self.spill, self.wrap, self.spec = np.array(col, dtype=np.float64), k, spill, wrap, spec


def light(p, amb, lamps, beam=None):
    """The lit picture, 0..255 floats. amb: rgb 0..1. beam: (mask, colour 0..1, strength, x, y) the window's shaft on what
    it falls on, coming from (x, y)."""
    Y, X = np.mgrid[0:p.h, 0:p.w].astype(np.float64)
    nx, ny = p.nx, p.ny
    nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, .02, 1))
    L = np.zeros((p.h, p.w, 3)) + np.array(amb) * (.80 + .20 * nz - .16 * ny)[..., None]
    S = np.zeros((p.h, p.w, 3))
    air = np.zeros((p.h, p.w, 3))

    def one(x, y, z, fall, col, k, wrap, spec):
        dx, dy = x - X, y - Y
        r = np.sqrt(dx * dx + dy * dy + z * z)
        dx, dy, dz = dx / r, dy / r, z / r
        dot = nx * dx + ny * dy + nz * dz
        lam = np.clip((dot + wrap) / (1 + wrap), 0, 1)
        add = (lam * fall * k)[..., None] * col
        rz = np.clip(2 * dot * nz - dz, 0, 1)  # mirrored towards the eye
        s2 = rz * rz
        s8 = s2 * s2 * s2 * s2
        return add, (s8 * s8 * p.gl * fall * k * spec)[..., None] * col

    for q in lamps:
        d = np.sqrt(((X - q.x) / q.rx) ** 2 + ((Y - q.y) / q.ry) ** 2)
        f = np.clip(1 - d, 0, 1)
        a, s = one(q.x, q.y, q.z, f * f * (3 - 2 * f), q.col, q.k, q.wrap, q.spec)
        L += a
        S += s
        air += (f * f * f * f * q.spill * 255)[..., None] * q.col
    if beam is not None:
        m, col, k, bx, by = beam
        a, s = one(bx, by, 46.0, m, np.array(col), k, .15, .9)
        L += a
        S += s
    occ = p.occ[..., None]
    em = p.em[..., None]
    out = p.rgb * L * occ
    out = out + S * 190 * occ
    out = out * (1 - em) + p.rgb * em
    src = Image.fromarray(np.clip(p.rgb * em, 0, 255).astype(np.uint8))
    return out, air, src


def finish(rgb, w, h):
    """Bright parts rolled off, then LEVELS steps a channel, ordered-dithered."""
    v = np.clip(rgb, 0, None) / 255
    v = np.where(v > .74, .74 + (v - .74) * .26 / (.26 + (v - .74) * .9), v)
    D = np.tile(BAYER - .5, (h // 4 + 1, w // 4 + 1))[:h, :w][..., None]
    x = np.clip(v, 0, 1) * LEVELS + D * .9
    return Image.fromarray((np.clip(np.floor(x + .5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8), "RGB")
