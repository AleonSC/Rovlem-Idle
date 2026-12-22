"""The painter behind Sailing's backdrop (mockups/sailing-backdrop): layers painted unlit, then lit per pixel by the sun or
moon and every lamp, over water that mirrors them. living_sailing.py puts the scenes together from sail_places.py (the
harbour and each voyage's sea) and sail_vessels.py (the boats).

Only + - * / sqrt floor on numpy (sines from a table, powers and logs from Python's math), so the art check matches on any
CPU."""

import math
import random

import numpy as np
from PIL import Image, ImageDraw

from . import voyage as vy
from .backdrop_kit import FEATHER
from .backdrop_styles import BAYER

W, H, HZ = vy.W, vy.H, vy.HZ
TAU, LEVELS = math.tau, 13
LAMP = (255, 206, 112)
# Ambient, the orb's light, its strength, where it stands (x, rows over the horizon), how lit the lamps are. The orb's place
# is where DayLight.OrbAt has it at that look's hours: it rises on the right and sets on the left.
LOOKS = {
    "dawn": ((.60, .52, .62), (1.0, .70, .50), .75, (372, 12), .45),
    "day": ((.84, .87, .92), (1.0, .94, .78), .42, (262, 62), 0.0),
    "dusk": ((.52, .42, .54), (1.0, .56, .30), .95, (60, 12), .8),
    "night": ((.27, .31, .52), (.66, .76, 1.0), .42, (176, 58), 1.0),
}
ORB = {"dawn": (255, 226, 170), "day": (255, 250, 220), "dusk": (255, 214, 132), "night": (240, 244, 255)}
SINES = np.array([math.sin(TAU * k / 4096) for k in range(4096)])


def sn(x):
    """Sine by table: the same on every CPU."""
    return SINES[np.floor(x * (4096 / TAU)).astype(np.int64) % 4096]


def mix(a, b, k):
    return tuple(int(p + (q - p) * k) for p, q in zip(a, b))


def sh(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


def noise1(seed, n, step):
    g = np.random.RandomState(seed).rand(n // step + 3)
    x = np.arange(n) / step
    i = x.astype(int)
    f = x - i
    f = f * f * (3 - 2 * f)
    return g[i] * (1 - f) + g[i + 1] * f


def noise2(seed, h, w, sy, sx):
    g = np.random.RandomState(seed).rand(h // sy + 3, w // sx + 3)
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
        """Land under a skyline: top = its height over base per column. Banded from the crest down, speckled, and (facet)
        creased like rock."""
        h, w = self.h, self.w
        top = np.asarray(top, float)
        a = np.asarray(self.im).copy()
        yy, xx = np.mgrid[0:h, 0:w]
        dep = yy - (base - top)[None, :]
        ins = (dep >= 0) & (yy <= base) & (top > .5)[None, :]
        k = dep / np.maximum(6, top[None, :]) + (noise2(seed, h, w, 3, 5) - .5) * rough
        if facet:
            p = np.pad(top, 3, "edge")
            s = p[0:w].copy()
            for q in range(1, 7):
                s = s + p[q:q + w]
            s = s / 7
            sl = np.zeros(w)
            sl[1:-1] = (s[2:] - s[:-2]) / 2
            q = np.clip((xx + dep * slant * np.where(noise1(seed + 5, w, 24)[None] > .5, 1, -1)).astype(int), 0, w - 1)
            k = k - np.sign(sl[q]) * np.minimum(np.abs(sl[q]), 1) * facet
        c = np.array(cols)[np.clip((k * len(cols)).astype(int), 0, len(cols) - 1)]
        if edge:
            c = np.where((dep < 1.5)[..., None], np.array(edge), c)
        a[ins, :3] = c[ins]
        a[ins, 3] = 255
        self.im.paste(Image.fromarray(a.astype(np.uint8), "RGBA"))


def peaks(*ps, seed=3, jag=0.0, step=5):
    """A skyline of peaks (middle, half width, height, power): a high power is a plateau, 1 a cone."""
    out = np.zeros(W)
    for m, hw, h, p in ps:
        out = np.maximum(out, [h * max(0.0, 1 - math.pow(abs(x - m) / hw, p)) for x in range(W)])
    return np.where(out > 0, np.maximum(0, out + (noise1(seed, W, step) - .5) * jag * np.minimum(1, out / 6)), 0)


def shift(a, dx, dy):
    b = np.zeros_like(a)
    h, w = a.shape
    b[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = a[max(0, -dy):h + min(0, -dy), max(0, -dx):w + min(0, -dx)]
    return b


def dithered(rgb, dither):
    """The finish: a touch more colour, then LEVELS steps a channel, ordered-dithered."""
    a = np.clip(rgb, 0, 255)
    g = ((a[..., 0] + a[..., 1] + a[..., 2]) / 3)[..., None]
    a = np.clip(g + (a - g) * 1.16, 0, 255)
    return (np.clip(np.floor(a / 255 * LEVELS + dither + .5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8)


def bayer(h, w):
    return np.tile(BAYER - .5, (h // 4 + 1, w // 4 + 1))[:h, :w][..., None]


class Light:
    """How a look lights a layer: the ambient, the orb from its side, and the lamps after dark."""

    def __init__(self, look, h=H, hz=HZ, dim=1.0, sky=None, orb=True):
        self.look, self.h, self.hz, self.dim, self.pal, self.show_orb = look, h, hz, dim, sky, orb
        self.amb, self.oc, self.ok, (self.ox, up), self.lamps = LOOKS[look]
        self.oy = hz - up
        self.lights = []
        self.lowc = np.array(self.at(.92), float)

    def at(self, f):
        """The sky's colour, 0 the top to 1 the horizon."""
        c = vy.sky_at(self.look, f)
        return mix(c, mix(self.pal[0], self.pal[1], min(1, f)), self.pal[2]) if self.pal else c

    def sky(self):
        """The clear sky, a colour per row (below the horizon: the horizon's)."""
        return np.array([self.at(min(1, y / self.hz)) for y in range(self.h)], float)

    def base(self, l, ox, oy, box):
        """The part of a layer in its px box: colour, alpha, what shines, and the light on it but for the lamps."""
        x0, y0, x1, y1 = box
        a = np.asarray(l.im).astype(float)
        al, c = a[..., 3] / 255, a[y0:y1, x0:x1, :3]
        em = (np.asarray(l.em)[y0:y1, x0:x1] / 255) * (al[y0:y1, x0:x1] > 0)
        if self.lamps < 1:  # unlit glass by day
            g = (em * (1 - self.lamps))[..., None]
            c = c * (1 - g) + np.array((104, 112, 132.)) * g
        yy, xx = np.mgrid[y0 + oy:y1 + oy, x0 + ox:x1 + ox].astype(float)
        L = np.zeros(c.shape) + np.array(self.amb) * self.dim
        if self.show_orb:
            px, py = (xx - self.ox) / 330, (yy - self.oy) / 170
            reach = np.clip(1 - np.sqrt(px * px + py * py), 0, 1)
            solid = (al > .5).astype(float)
            sx = -1 if self.ox > ox + l.w / 2 else 1
            rim = np.clip(solid - shift(solid, sx, 1 if self.look in ("day", "night") else 0), 0, 1)
            rim = np.maximum(rim, .6 * np.clip(solid - shift(solid, 0, 1), 0, 1))[y0:y1, x0:x1]
            L = L + (reach * self.ok * (1 + rim * l.rim * 1.6))[..., None] * np.array(self.oc)
        return c, al[y0:y1, x0:x1], em, L

    def lit(self, l, t, ox=0, oy=0, box=None, keep=None):
        """A layer's lit colours and alpha within its px box. keep: a dict that holds on to the last frame's, for layers
        that don't move."""
        box = box or (0, 0, l.w, l.h)
        key = (l.im.tobytes(), l.em.tobytes(), ox, oy, box, self.amb) if keep is not None else None
        if keep is not None and keep.get("key") == key:
            c, al, em, L = keep["base"]
        else:
            c, al, em, L = self.base(l, ox, oy, box)
            if keep is not None:
                keep["key"], keep["base"] = key, (c, al, em, L)
        if self.lamps > 0:
            L = L.copy()
            for i, (x, y, r, col, k) in enumerate(self.lights):
                X0, Y0 = box[0] + ox, box[1] + oy
                xa, xb = max(0, int(x - r) - X0), min(L.shape[1], int(x + r) + 2 - X0)
                ya, yb = max(0, int(y - r) - Y0), min(L.shape[0], int(y + r) + 2 - Y0)
                if xa >= xb or ya >= yb:
                    continue
                f = self.lamps * k * (1 + .12 * math.sin(TAU * (3 * t + i * .37)))
                px = (np.arange(xa, xb) + X0 - x) / r
                py = (np.arange(ya, yb) + Y0 - y) / (r * .85)
                p = np.clip(1 - np.sqrt((px * px)[None, :] + (py * py)[:, None]), 0, 1)
                L[ya:yb, xa:xb] += (p * p * f)[..., None] * (np.array(col) / 200)
        on = (em * self.lamps)[..., None]
        out = c * L * (1 - on) + c * 1.06 * on
        if l.haze:
            out = out * (1 - l.haze) + self.lowc * l.haze * (1 - on * .6)
        return out, al


class Stage(Light):
    """One loop's scene, columns x0 to x1 of it: begin(t), put() the layers back to front, water() between, finish()."""

    def __init__(self, look, h=H, hz=HZ, dim=1.0, sky=None, orb=True, x0=0, x1=W, at=None):
        """at: where the orb stands instead (x, rows over the horizon)."""
        Light.__init__(self, look, h, hz, dim, sky, orb)
        if at:
            self.ox, self.oy = at[0], hz - at[1]
        self.x0, self.x1 = x0, x1
        self.yy, self.xx = np.mgrid[0:h, x0:x1].astype(float)
        self.plain = np.repeat(self.sky()[:, None, :], x1 - x0, 1)
        if orb and look in ("dawn", "dusk"):  # the glow it stands in, low over the water
            px, py = (self.xx - self.ox) / 1.7, self.yy - self.oy
            g = np.clip(1 - np.sqrt(px * px + py * py) / 74, 0, 1)
            self.glow = self.plain + (g * g * .62)[..., None] * np.array(self.oc) * 190
        else:
            self.glow = self.plain
        self.held = {}
        dy = self.yy[hz:] - hz + 1
        self.dy, self.wx = dy, self.xx[hz:]
        self.u = self.wx / (5 + dy * .55)
        self.v = np.array([17 * math.log(y - hz + 6) for y in range(hz, h)])[:, None]
        self.dep = np.clip(dy / (h - hz), 0, 1)
        self.fall = np.array([math.pow(min(1, (y - hz + 1) / (h - hz)), .7) for y in range(hz, h)])[:, None, None]
        self.ripple = 1.4 * sn(.31 * self.u + .22 * self.v + .9), 1.4 * sn(.31 * self.u + .22 * self.v + 3.87), 1.4 * sn(
            .31 * self.u + .22 * self.v + 6.93), 1.4 * sn(.31 * self.u + .22 * self.v + 1.8)

    def begin(self):
        self.rgb = self.glow.copy()
        self.cov = np.zeros(self.rgb.shape[:2])  # how much of the sky is covered
        self.n = 0

    def put(self, l, t, ox=0, oy=0):
        """A layer over what's there; a sprite layer can stand anywhere."""
        self.n += 1
        b = l.im.getbbox()
        if b is None:
            return
        b = (max(b[0], self.x0 - ox), max(b[1], -oy), min(b[2], self.x1 - ox), min(b[3], self.h - oy))
        if b[0] >= b[2] or b[1] >= b[3]:
            return
        c, al = self.lit(l, t, ox, oy, b, self.held.setdefault(self.n, {}))
        k = al[..., None]
        s = (slice(b[1] + oy, b[3] + oy), slice(b[0] + ox - self.x0, b[2] + ox - self.x0))
        self.rgb[s] = self.rgb[s] * (1 - k) + c * k
        self.cov[s] = self.cov[s] * (1 - al) + al

    def swell(self, t, chop=1.0):
        """How high the water stands at each px of it (about -1 to 1)."""
        u, v, r = self.u, self.v, self.ripple
        self.s = (sn(.62 * u + 1.05 * v + TAU * (t + .1) + r[0]) + .8 * sn(-.41 * u + 1.7 * v + TAU * (2 * t + .43) + r[1])
             + .55 * sn(1.35 * u + 2.6 * v + TAU * (2 * t + .77) + r[2]) + .45 * sn(-1.7 * u + 3.3 * v + TAU * (3 * t + .2) + r[3])) / 2.8 * chop
        return self.s

    def water(self, top, deep, t, chop=1.0, mirror=.62, glitter=False):
        """The sea: what stands over it mirrored in its swell, brightest at a glance far off, dark and deep up close.
        glitter: the orb's path on it too (portrait; the wide scene's follows the moving orb, voyage.glitter)."""
        hz, dy, xx, u, v, dep = self.hz, self.dy, self.wx, self.u, self.v, self.dep
        src = self.rgb
        o = np.array(self.oc)
        s = self.swell(t, chop)
        yr = np.clip(hz - dy * 1.02 - s * (.8 + dy * .16) * 1.5, 0, hz - 1).astype(int)
        xr = np.clip(xx - self.x0 + s * (1 + dy * .05), 0, self.x1 - self.x0 - 1).astype(int)
        ref = src[yr, xr]
        L = np.array(self.amb) * self.dim + o * self.ok * .55 * (1 if self.show_orb else .3)
        Lm = float((L[0] + L[1] + L[2]) / 3)
        body = (np.array(top, float) * (1 - self.fall) + np.array(deep, float) * self.fall) * L
        fr = np.clip(mirror * (1.18 - dep * .85) + s * .16, 0, .95)[..., None]
        out = body * (1 - fr) + ref * fr
        lip = s > .74 - .1 * dep  # crests catching the light, troughs dark
        out[lip] = out[lip] * .55 + (self.lowc * .6 + o * 120 * Lm)[None] * .45
        out[s < -.8] *= .8
        if chop > 1.2:
            out[s > 1.2] = np.array((236, 246, 250)) * Lm * .95
        if glitter:
            g = np.clip(1 - np.abs(xx - self.ox) / (5 + dy * .62), 0, 1) * (1 - dep * .55)
            tw = sn(2.3 * u + 2.9 * v + TAU * 3 * t) + sn(-3.1 * u + 1.9 * v + TAU * (2 * t + .3)) + s
            hit = (tw > 2.2 - 2.3 * g) & (g > .02)
            out[hit] = out[hit] * .2 + o * (250 if self.look != "night" else 205) * .8
        for i, (x, y, r, col, k) in enumerate(self.lights):  # each lamp's light down the water
            if self.lamps <= 0 or r < 9 or y > hz + 30:
                continue
            n = min(self.h - hz, int(10 + r * 1.3) + 1)
            xa, xb = max(0, int(x) - 8 - self.x0), min(self.x1 - self.x0, int(x) + 9 - self.x0)
            if xa >= xb:
                continue
            q = (slice(0, n), slice(xa, xb))
            g = np.clip(1 - np.abs(xx[q] - x) / (1.6 + dy[q] * .07), 0, 1) * np.clip(1 - dy[q] / (10 + r * 1.3), 0, 1)
            hit = (g > .1) & (sn(2.2 * v[:n] + .8 * u[q] + TAU * (2 * t + i * .3)) + s[q] > .1)
            part = out[q]
            part[hit] = part[hit] * .45 + np.array(col) * .55 * self.lamps
        self.rgb = np.concatenate([self.rgb[:hz], out])
        self.cov[hz:] = 1

    def mist(self, y, thick, k, t, seed=9):
        """A bank of mist lying along row y."""
        m = np.zeros(W)
        for j in (0, 1):
            m = m + noise1(seed + j, W, 54) * (.8 + .2 * math.sin(TAU * (t + j * .4)))
        m = m[None, self.x0:self.x1]
        band = np.clip(1 - np.abs(self.yy - y - 2 * sn(self.xx / 37 + TAU * t)) / (thick * (.5 + m * .6)), 0, 1) * k
        self.rgb = self.rgb * (1 - band[..., None]) + (self.lowc * .75 + 45 * np.array(self.oc)) * band[..., None]
        self.cov = self.cov * (1 - band) + band

    def _under(self, l, ox, oy, wl, t, rows, k):
        """A sprite mirrored in the rows under its waterline: (row, its columns, their colours, how strong) each."""
        c, al = self.lit(l, t, ox, oy)
        for y in range(wl + 1, min(self.h, wl + rows)):
            d = y - wl
            xs = np.arange(max(self.x0, ox), min(self.x1, ox + l.w))
            s = self.s[y - self.hz, xs - self.x0]
            sx = (xs - ox + s * (1.5 + d * .09)).astype(int)
            q = np.floor(wl - int(d * 1.5) - oy - s * 2).astype(int)
            ok = (sx >= 0) & (sx < l.w) & (q >= 0) & (q < l.h)
            xs, s, sx, q = xs[ok], s[ok], sx[ok], q[ok]
            yield y, xs - self.x0, c[q, sx] * .72, k * (1 - d / 34) * np.where(s < .6, 1, .4) * (al[q, sx] > .5)

    def mirror(self, l, ox, oy, wl, t, k=.5):
        """A sprite's own reflection under its waterline (scene row wl)."""
        for y, xs, c, f in self._under(l, ox, oy, wl, t, 34, k):
            row = self.rgb[y]
            row[xs] = row[xs] * (1 - f[:, None]) + c * f[:, None]

    def reflection(self, l, ox, oy, wl, t, h, k=.6):
        """The same as a see-through sprite, h rows from the one under the waterline (swell() first)."""
        rgb, al = np.zeros((h, self.x1 - self.x0, 3)), np.zeros((h, self.x1 - self.x0))
        for y, xs, c, f in self._under(l, ox, oy, wl, t, h + 1, k):
            rgb[y - wl - 1, xs], al[y - wl - 1, xs] = c, f
        a = np.dstack([dithered(rgb, bayer(h, self.x1 - self.x0)), (np.clip(al, 0, 1) * 255).astype(np.uint8)])
        a[a[..., 3] == 0] = 0
        return Image.fromarray(a, "RGBA")

    def dots(self, pts, col, k=1.0):
        for x, y in pts:
            x, y = int(x) - self.x0, int(y)
            if 0 <= x < self.x1 - self.x0 and 0 <= y < self.h:
                self.rgb[y, x] = self.rgb[y, x] * (1 - k) + np.array(col, float) * k
                self.cov[y, x] = 1

    def heaped(self, t, n, seed):
        """Portrait's sky: twinkling stars, the orb and heaped clouds lit from its side (they bob in place: a loop can't
        drift them)."""
        a, o = self.rgb, np.array(self.oc)
        r = random.Random(seed)
        if self.look == "night":
            for _ in range(90):
                x, y, p = r.randrange(W), r.randrange(2, self.hz - 8), r.random()
                if self.x0 <= x < self.x1:
                    a[y, x - self.x0] += (110 + 90 * math.sin(TAU * (t * 2 + p))) * (1 - .6 * y / self.hz)
        px, py = self.xx - self.ox, self.yy - self.oy
        m = px * px + py * py < (67 if self.look != "night" else 43)
        if self.look == "night":
            qx, qy = px - 3.4, py + 2
            m &= qx * qx + qy * qy > 31
        a[m] = ORB[self.look]
        body = np.array(self.at(.5), float) + (30 if self.look != "night" else 12)
        top = o * (250 if self.look != "night" else 120)
        for i in range(n):
            cx = r.uniform(0, W) + 5 * math.sin(TAU * (t + i / n))
            cy, s = r.uniform(12, self.hz - 34), r.uniform(.7, 1.35)
            blobs = [(r.uniform(-1, 1), r.uniform(9, 16) * s, r.uniform(4, 8) * s) for _ in range(9)]
            ya, yb = max(0, int(cy - 16 * s)), min(self.h, int(cy + 4 * s) + 1)
            xa, xb = max(0, int(cx - 52 * s) - self.x0), min(self.x1 - self.x0, int(cx + 52 * s) - self.x0)
            if xa >= xb:
                continue
            w = (slice(ya, yb), slice(xa, xb))
            xx, yy = self.xx[w], self.yy[w]
            m = np.zeros(xx.shape)
            for q, rx, ry in blobs:
                qx, qy = (xx - cx - q * 34 * s) / rx, (yy - cy + (1 - q * q) * 5 * s) / ry
                m = np.maximum(m, 1 - qx * qx - qy * qy)
            side = np.clip((xx - cx) * (1 if self.ox > cx else -1) / (70 * s) + (cy - yy) / (11 * s), 0, 1)[..., None]
            k = np.clip(m * 2.4, 0, 1)[..., None] * (.62 if self.look != "night" else .5)
            a[w] = a[w] * (1 - k) + (body * (1 - side * .8) + top * side * .8) * k

    def finish(self, x0=None, x1=None, clear=False):
        """The frame, edges feathered. clear: the sky nothing covers is left see-through."""
        x0, x1 = self.x0 if x0 is None else x0, self.x1 if x1 is None else x1
        s = slice(x0 - self.x0, x1 - self.x0)
        D = bayer(self.h, W)[:, x0:x1]
        w = x1 - x0
        y, x = np.mgrid[0:self.h, 0:w]
        e = np.clip(np.minimum(np.minimum(x, y), np.minimum(w - 1 - x, self.h - 1 - y)) / FEATHER, 0, 1)
        e = e * e * (3 - 2 * e)
        if clear:
            e = e * (self.cov[:, s] > D[..., 0] + .53)
        out = np.dstack([dithered(self.rgb[:, s], D), (e * 255).astype(np.uint8)])
        out[out[..., 3] == 0] = 0  # nothing hidden under the clear sky
        return Image.fromarray(out, "RGBA")
