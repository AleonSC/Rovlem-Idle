"""The canvas Crafting's living light workshop is drawn on (living_crafting.py): every pixel knows its colour, the way it
faces, how far it stands out from the wall, how it shines and how much it glows, so lamps light the props' real shapes and
throw their shadows (they swing with the lantern). Only + - * / sqrt floor on numpy arrays, so the art check matches on any
CPU."""

import math
import random

import numpy as np
from PIL import Image, ImageDraw

TAU = math.tau


def _table():
    r = random.Random(1234)
    return np.array([[r.random() for _ in range(128)] for _ in range(128)])


TAB = _table()


def vn(x, y, seed=0):
    """Smooth value noise, 0..1."""
    x, y = np.asarray(x, float) + seed * 17.3, np.asarray(y, float) + seed * 9.1
    ix, iy = np.floor(x), np.floor(y)
    fx, fy = x - ix, y - iy
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    ix, iy = ix.astype(int), iy.astype(int)
    a, b = TAB[iy % 128, ix % 128], TAB[iy % 128, (ix + 1) % 128]
    c, d = TAB[(iy + 1) % 128, ix % 128], TAB[(iy + 1) % 128, (ix + 1) % 128]
    return (a + (b - a) * fx) * (1 - fy) + (c + (d - c) * fx) * fy


def ramp(s):
    return np.array([[int(x[i:i + 2], 16) for i in (0, 2, 4)] for x in s.split()], float)


def pick(rmp, v):
    """The ramp's colour at v (0..1), in steps: the final dither softens them."""
    n = len(rmp)
    f = np.clip(np.asarray(v, float) * n - .5, 0, n - 1.001)
    i = np.floor(f).astype(int)
    k = np.clip((f - i - .25) * 2, 0, 1)[..., None]
    return rmp[i] * (1 - k) + rmp[np.minimum(i + 1, n - 1)] * k


def grain(X, Y, seed=0, up=False):
    """Wood grain, 0..1, running along x (or up)."""
    if up:
        X, Y = Y, X
    w = Y + 2.2 * vn(X * .035, Y * .12, seed)
    return np.clip(.62 * vn(X * .06, w * 1.15, seed + 3) + .38 * vn(X * .22, w * 2.1, seed + 5), 0, 1)


class Cv:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.a = np.zeros((h, w, 3)); self.n = np.zeros((h, w, 3)); self.n[..., 2] = 1
        self.z, self.e, self.g = np.zeros((h, w)), np.zeros((h, w)), np.zeros((h, w))

    def copy(self):
        c = Cv.__new__(Cv)
        c.w, c.h = self.w, self.h
        c.a, c.n, c.z, c.e, c.g = (v.copy() for v in (self.a, self.n, self.z, self.e, self.g))
        return c

    def reg(self, x0, y0, x1, y1):
        x0, y0 = max(0, int(math.floor(x0))), max(0, int(math.floor(y0)))
        x1, y1 = min(self.w - 1, int(math.ceil(x1))), min(self.h - 1, int(math.ceil(y1)))
        if x1 < x0 or y1 < y0:
            return None
        Y, X = np.mgrid[y0:y1 + 1, x0:x1 + 1].astype(float)
        return (slice(y0, y1 + 1), slice(x0, x1 + 1)), X, Y

    def put(self, sl, m, col, n=(0, 0, 1), z=0.0, g=0.0, e=0.0):
        a = self.a[sl]; a[m] = np.broadcast_to(col, a.shape)[m]
        q = self.n[sl]; q[m] = np.broadcast_to(np.asarray(n, float), q.shape)[m]
        for buf, v in ((self.z, z), (self.g, g), (self.e, e)):
            b = buf[sl]; b[m] = np.broadcast_to(v, b.shape)[m]

    # ------------------------------------------------------------------ shapes. v: how light in the ramp; z: out from the wall
    def box(self, x0, y0, x1, y1, r, z=2, v=.5, gr="h", amp=.4, seed=0, bev=.2, g=0.0, e=0.0):
        s = self.reg(x0, y0, x1, y1)
        if not s:
            return
        sl, X, Y = s
        t = v + (grain(X, Y, seed, gr == "v") - .5) * amp if gr else np.zeros_like(X) + v
        n = np.zeros(X.shape + (3,)); n[..., 2] = 1
        for m, dv, nx, ny in ((Y >= y1, -.9, 0, .7), (X >= x1, -.6, .7, 0), (X <= x0, .5, -.7, 0), (Y <= y0, 1.0, 0, -.7)):
            t = np.where(m, t + dv * bev, t)
            if bev:
                n[m] = (nx, ny, .71)
        self.put(sl, np.ones(X.shape, bool), pick(r, t), n, z, g, e)

    def lathe(self, cx, prof, r, z=6, v=.5, g=.0, e=0.0, tex=None, amp=.2, seed=0, flat=1.0, tilt=0.0):
        """Turned things (pots, bottles, legs): prof is [(y, radius), ...] down the middle; tilt leans it."""
        ys = [p[0] for p in prof]
        rm = max(p[1] for p in prof)
        s = self.reg(cx - rm - 1 - abs(tilt) * 40, ys[0], cx + rm + 1 + abs(tilt) * 40, ys[-1])
        if not s:
            return
        sl, X, Y = s
        rad = np.interp(Y[:, 0], ys, [p[1] for p in prof])[:, None]
        dr = np.interp(Y[:, 0] + .5, ys, [p[1] for p in prof])[:, None] - np.interp(Y[:, 0] - .5, ys, [p[1] for p in prof])[:, None]
        x = X - cx - (Y - ys[-1]) * tilt
        m = np.abs(x) <= rad + .01
        u = np.clip(x / (rad + .55), -1, 1)
        nz = np.sqrt(np.maximum(0, 1 - u * u))
        ny = -np.clip(dr, -1.2, 1.2) * .7
        ln = np.sqrt(u * u + nz * nz + ny * ny) + 1e-6
        t = v - .30 * u - .28 * u * u + .22 * (-ny)
        if tex == "wood":
            t = t + (grain(X, Y, seed, True) - .5) * amp
        elif tex:
            t = t + (vn(X * .5, Y * .5, seed) - .5) * amp
        self.put(sl, m, pick(r, t), np.stack([u / ln, ny / ln, nz / ln], -1), z + rad * nz * flat, g, e)

    def tube(self, pts, w, r, z=6, v=.5, g=0.0, e=0.0, amp=0.0, seed=0, twist=0.0):
        """A round rod through pts; w one width or one per point. twist: a cord's lay."""
        w = [w] * len(pts) if not isinstance(w, (list, tuple)) else w
        rm = max(w) / 2 + 1
        s = self.reg(min(p[0] for p in pts) - rm, min(p[1] for p in pts) - rm, max(p[0] for p in pts) + rm, max(p[1] for p in pts) + rm)
        if not s:
            return
        sl, X, Y = s
        best = np.full(X.shape, 9.0); N = np.zeros(X.shape + (3,)); N[..., 2] = 1
        rad = np.zeros(X.shape); along = np.zeros(X.shape); run = 0.0
        for (ax, ay), (bx, by), wa, wb in zip(pts, pts[1:], w, w[1:]):
            dx, dy = bx - ax, by - ay
            ln = math.sqrt(dx * dx + dy * dy) or 1e-6
            k = np.clip(((X - ax) * dx + (Y - ay) * dy) / (ln * ln), 0, 1)
            ex, ey = X - ax - dx * k, Y - ay - dy * k
            d = np.sqrt(ex * ex + ey * ey)
            hw = (wa + (wb - wa) * k) / 2
            q = d / np.maximum(hw, .5)
            m = q < best
            best = np.where(m, q, best); rad = np.where(m, hw, rad); along = np.where(m, run + k * ln, along)
            nd = np.maximum(hw + .5, .9)
            N[m] = np.stack([ex / nd, ey / nd, np.sqrt(np.maximum(.05, 1 - (d / nd) ** 2))], -1)[m]
            run += ln
        t = v - .30 * N[..., 0] - .42 * N[..., 1]
        if amp:
            t = t + (vn(along * .16, best * 2 + 3, seed) - .5) * amp
        if twist:
            t = t + np.where((along + N[..., 0] * 1.5) % twist < 1, -.22, .06)
        self.put(sl, best <= 1.0, pick(r, t), N, z + rad * N[..., 2], g, e)

    def poly(self, pts, r, z=4, v=.5, gr=None, amp=.3, seed=0, bev=.2, g=0.0, e=0.0, n=(0, 0, 1), fn=None):
        s = self.reg(min(p[0] for p in pts) - 1, min(p[1] for p in pts) - 1, max(p[0] for p in pts) + 1, max(p[1] for p in pts) + 1)
        if not s:
            return
        sl, X, Y = s
        im = Image.new("L", (X.shape[1], X.shape[0]))
        ox, oy = sl[1].start, sl[0].start
        ImageDraw.Draw(im).polygon([(x - ox, y - oy) for x, y in pts], fill=255)
        self.mask(sl, X, Y, np.asarray(im) > 0, r, z, v, gr, amp, seed, bev, g, e, n, fn)

    def mask(self, sl, X, Y, m, r, z=4, v=.5, gr=None, amp=.3, seed=0, bev=.2, g=0.0, e=0.0, n=(0, 0, 1), fn=None):
        t = np.zeros(X.shape) + v
        if gr:
            t = t + ((grain(X, Y, seed, gr == "v") if gr in "hv" else vn(X * .45, Y * .45, seed)) - .5) * amp
        if fn is not None:
            t = t + fn(X, Y)
        N = np.broadcast_to(np.asarray(n, float), X.shape + (3,)).copy()
        p = np.pad(m, 1)
        for (dy, dx), dv, q in (((1, 0), -.8, (0, .6, .8)), ((0, 1), -.6, (.6, 0, .8)), ((0, -1), .5, (-.6, 0, .8)), ((-1, 0), 1.0, (0, -.6, .8))):
            edge = m & ~p[1 + dy:p.shape[0] - 1 + dy, 1 + dx:p.shape[1] - 1 + dx]
            t = np.where(edge, t + dv * bev, t)
            if bev:
                N[edge] = q
        self.put(sl, m, pick(r, t), N, z, g, e)

    def ball(self, cx, cy, rx, ry, r, z=6, v=.5, g=0.0, e=0.0, amp=0.0, seed=0, fn=None):
        s = self.reg(cx - rx, cy - ry, cx + rx, cy + ry)
        if not s:
            return
        sl, X, Y = s
        u, w = (X - cx) / (rx + .3), (Y - cy) / (ry + .3)
        q = u * u + w * w
        nz = np.sqrt(np.maximum(0, 1 - q))
        t = v - .26 * u - .42 * w - .12 * q
        if amp:
            t = t + (vn(X * .7, Y * .7, seed) - .5) * amp
        if fn is not None:
            t = t + fn(u, w)
        self.put(sl, q <= 1.0, pick(r, t), np.stack([u, w, nz], -1), z + nz * min(rx, ry), g, e)

    def dots(self, pts, col, z=None, e=0.0, g=0.0):
        """Single pixels, keeping how what's under them faces."""
        col = ramp(col)[0] if isinstance(col, str) else np.asarray(col, float)
        for x, y in pts:
            x, y = int(math.floor(x + .5)), int(math.floor(y + .5))
            if 0 <= x < self.w and 0 <= y < self.h:
                self.a[y, x] = col; self.e[y, x] = e; self.g[y, x] = g
                if z is not None:
                    self.z[y, x] = z

    def spr(self, x, y, rows, key, z=6, e=0.0, g=0.0):
        """A little sprite by hand; '.' is clear."""
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != "." and ch != " ":
                    self.dots([(x + i, y + j)], key[ch], z, e, g)

    def tone(self, x0, y0, x1, y1, k):
        s = self.reg(x0, y0, x1, y1)
        if s:
            self.a[s[0]] *= k


STEPS = (1, 2, 3, 4, 6, 8, 11, 14, 18, 23, 29, 37)


def lit(cv, X, Y, L, px, py, pz, col, k, rx, ry, wrap=.30, shadow=.8, spec=1.0, steps=STEPS, zmap=None):
    """Adds a lamp's light to L: falls off to nothing at rx, ry; props shade what is behind them."""
    zm = cv.z if zmap is None else zmap
    x0, x1 = max(0, int(px - rx)), min(cv.w, int(px + rx) + 1)
    y0, y1 = max(0, int(py - ry)), min(cv.h, int(py + ry) + 1)
    if x1 <= x0 or y1 <= y0:
        return None
    sl = (slice(y0, y1), slice(x0, x1))
    XX, YY, z, n = X[sl], Y[sl], cv.z[sl], cv.n[sl]
    dx, dy, dz = px - XX, py - YY, pz - z
    d2 = np.sqrt(dx * dx + dy * dy) + 1e-6
    d = np.sqrt(d2 * d2 + dz * dz) + 1e-6
    fall = np.clip(1 - np.sqrt((dx / rx) ** 2 + (dy / ry) ** 2), 0, 1)
    fall = fall * fall
    lam = np.clip(wrap + (1 - wrap) * (n[..., 0] * dx + n[..., 1] * dy + n[..., 2] * dz) / d, 0, 1)
    occ = np.zeros(XX.shape)
    if shadow:
        for s in steps:
            f = np.minimum(s / d2, 1)
            sx = np.clip(np.floor(XX + dx * f + .5), 0, cv.w - 1).astype(int)
            sy = np.clip(np.floor(YY + dy * f + .5), 0, cv.h - 1).astype(int)
            occ = np.maximum(occ, np.clip((zm[sy, sx] - (z + dz * f) - .8) / 2.5, 0, 1) * (f < .97) * (1 - s / 60))
    hx, hy, hz = dx / d, dy / d, dz / d + 1
    hl = np.sqrt(hx * hx + hy * hy + hz * hz)
    sp = np.clip((n[..., 0] * hx + n[..., 1] * hy + n[..., 2] * hz) / hl, 0, 1)
    sp = sp * sp; sp = sp * sp; sp = sp * sp; sp = sp * sp
    lum = fall * k * (1 - occ * shadow)
    L[sl] += (lum * lam)[..., None] * np.asarray(col)
    return sl, (lum * sp * cv.g[sl] * spec)[..., None] * np.asarray(col) * 255
