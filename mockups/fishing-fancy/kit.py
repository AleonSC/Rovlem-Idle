"""Kit for Fishing's waters: light that falls through a rippling surface (seen from below), caustics on the bed and on
what stands on it, faceted rock, coral, kelp and reeds, shoals. On the trees' kit (living_trees_kit.py).
Only + - * / sqrt floor on numpy arrays, so the art check matches on any CPU once this is built (dsin, datan2, dexp for the rest)."""

import math
import random
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from art.backdrop_styles import datan2, dcos, dsin
from art.living_trees_kit import (FPS, H, LEVELS, N, TAU, W, P, Scene, V, _new, arr, c, dexp, fbm, feather, flow, hazed,  # noqa: F401
                                  limb, mixc, noise, ramp, sin, smooth, swayed)


# ------------------------------------------------------------------ light

def net(px, py, t):
    """Bright, thin, joined lines (0..1): where two warped wave fields meet."""
    a = TAU * t
    x = px + .55 * dsin(py * .9 + a) + .35 * dsin(py * 1.7 - a + 1.3) + .25 * dsin(px * .6 - a)
    y = py + .55 * dsin(px * 1.1 - a + .7) + .35 * dsin(px * 1.9 + a + 2.2)
    v = 0.0
    for kx, ky, ph, s in ((1.0, .35, 0.0, 1), (-.55, .95, 1.9, -1), (.30, -1.05, 4.1, 1)):
        q = np.abs(dsin((x * kx + y * ky) + ph + a * s))
        v = np.maximum(v, 1 - q * 2.1)
    f = np.clip(v, 0, 1)
    return f * f * (.55 + .45 * dsin(px * .31 + py * .23 + a))


def adrift(fn, t, span):
    """fn(shift) sliding by span a loop with no reset: two copies, each faded out while it jumps back."""
    if not span:
        return fn(0.0)
    out = 0
    for k in (0, 1):
        q = (t + k * .5) % 1
        out = out + fn(-(q - .5) * span) * (.5 - .5 * math.cos(TAU * q))
    return out


def put(p, rgb, mask, lit=1.0, em=0.0):
    p.paste(mask, np.broadcast_to(rgb, (V.h, V.w, 3)), em, lit)


def shade(p, x, y, rx, ry, k=.5):
    """A soft dark patch under something that stands on the bed."""
    a = np.asarray(p.img).astype(np.float64).copy()
    q = np.clip(1 - np.sqrt(((V.X - x) / rx) ** 2 + ((V.Y - y) / ry) ** 2), 0, 1)
    a *= 1 - (np.clip(q * 1.8, 0, 1) * k)[..., None]
    p.paste(q > 0, a, 0, 1)


# ------------------------------------------------------------------ solid things: a height field, lit from above

def lit_ramp(v, cols):
    a = np.array(cols, np.float64)
    return a[np.clip(np.floor(v * len(cols)), 0, len(cols) - 1).astype(int)]


def cells(seed, n, x, y, w, h, squash=1.0):
    """Voronoi: (nearest point's index, distance to the edge of its cell)."""
    r = random.Random("cells%s" % (seed,))
    pts = [(r.uniform(-4, w + 4), r.uniform(-4, h + 4)) for _ in range(n)]
    d1, d2, who = np.full(x.shape, 1e9), np.full(x.shape, 1e9), np.zeros(x.shape, int)
    for i, (a, b) in enumerate(pts):
        d = np.sqrt((x - a) ** 2 + ((y - b) * squash) ** 2)
        near = d < d1
        d2 = np.where(near, d1, np.minimum(d2, d))
        who = np.where(near, i, who)
        d1 = np.where(near, d, d1)
    return who, d2 - d1


def sprite(rgb, mask):
    a = np.zeros(mask.shape + (4,), np.uint8)
    a[..., :3] = np.clip(rgb, 0, 255)
    a[..., 3] = np.where(mask, 255, 0)
    return Image.fromarray(a, "RGBA")


def rockface(mask, seed, cols, cell=9, dome=None, rough=.5, moss=None, moss_deep=4, squash=1.3, light=(-.45, -.8)):
    """Chunky rock filling a mask: each block a flat face with its own slope, cracks between, top edges lit, moss on top."""
    h, w = mask.shape
    y, x = np.mgrid[0:h, 0:w].astype(np.float64)
    wx = x + (noise(sum(map(ord, str(seed))) % 9999, x * 3, y * 3, 40, 14) - .5) * 5
    who, edge = cells(seed, max(3, int(w * h / cell / cell * squash)), wx, y, w, h, squash)
    r = random.Random("face%s" % (seed,))
    sx, sy = np.array([r.uniform(-1, 1) for _ in range(9999)]), np.array([r.uniform(-1, .7) for _ in range(9999)])
    nx, ny = sx[who] * rough, sy[who] * rough
    if dome is not None:
        nx, ny = nx + dome[0], ny + dome[1]
    v = .42 + nx * light[0] * .55 + ny * light[1] * .55
    v += (noise(77, x * 5, y * 5, 90, 6) - .5) * .20
    v = np.where(edge < 1.0, v - .24, np.where(edge < 2.1, v + .05, v))
    # how far down from the open water above: the crown is lit, the foot is dark
    deep = np.zeros((h, w))
    run = np.zeros(w)
    for j in range(h):
        run = np.where(mask[j], run + 1, 0)
        deep[j] = run
    v += np.where(deep <= 1, .30, np.where(deep <= 2, .14, 0)) - np.clip(deep / max(12, h), 0, 1) * .22
    rgb = lit_ramp(np.clip(v, 0, .999), cols)
    if moss:
        k = moss_deep * (.3 + 1.5 * noise(31, x, 0 * y, 120, 6))
        top = np.argmax(mask, 0)
        steep = np.abs(np.roll(top, -2) - np.roll(top, 2)) > 5
        k = np.where(steep, k * .25, k)
        m = (deep <= k) & (noise(12, x, y, 90, 6) > .26)
        rgb = np.where(m[..., None], lit_ramp(np.clip(v + .06 + (noise(8, x * 3, y * 3, 200, 5) - .5) * .7, 0, .999), moss), rgb)
    return sprite(rgb, mask)


@lru_cache(None)
def rock(w, h, seed, cols, cell=8, moss=None, moss_deep=4, knobs=3):
    """A boulder w x h, flat at the foot."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float64)
    r = random.Random("rock%s" % (seed,))
    f = np.zeros((h, w))
    nx, ny = np.zeros((h, w)), np.zeros((h, w))
    for i in range(knobs):
        cx = w * (.5 if i == 0 else r.uniform(.26, .74))
        hw = min(w * (.47 if i == 0 else r.uniform(.24, .36)), cx - 1, w - 1 - cx)
        hh = h * (r.uniform(.80, .90) if i == 0 else r.uniform(.6, .92))
        u, q = (x - cx) / hw, (h - 1 - y) / hh
        d = 1 - u * u - q * q * (.75 + .25 * q)
        up = d > f
        f = np.where(up, d, f)
        nx, ny = np.where(up, u, nx), np.where(up, -q, ny)
    wob = (noise(seed * 7 + 3, x, y, 44, 12) - .5) * .20 + (noise(seed * 5 + 1, x, y, 120, 5) - .5) * .10
    m = f + wob * (1 - f) > .06
    for j in range(1, h):  # nothing floats: what has no rock under it goes
        m[h - 1 - j] &= m[h - j] | np.roll(m[h - j], 1) | np.roll(m[h - j], -1)
    return rockface(m, seed, ramp(cols), cell, (nx * .8, ny * .8), .5, ramp(moss) if moss else None, moss_deep)


def crags(p, seed, cols, tops, haze=None, k=0.0, lit=.5, moss=None, cell=10, foot=None, moss_deep=4):
    """Rock from a skyline (y per column, as living_combat.ridge gives) down to foot, hazed by the water."""
    foot = V.h if foot is None else foot
    y0 = max(0, int(tops.min()))
    mask = np.mgrid[0:foot - y0, 0:V.w][0] + y0 >= tops[:V.w][None, :]
    im = rockface(mask, seed, ramp(cols), cell, None, .8, ramp(moss) if moss else None, moss_deep)
    if haze:
        im = hazed(im, haze, k)
    p.stamp(im, 0, y0, lit)


# ------------------------------------------------------------------ coral and weed

@lru_cache(None)
def staghorn(h, cols, seed=1, spread=.62, tip=None):
    """Antler coral: branches that fork as they climb, pale at the tips."""
    im, d = _new(h * 1.7, h)
    r, bk, x0 = random.Random("stag%s%s" % (h, seed)), ramp(cols), im.width / 2

    def go(x, y, a, ln, w):
        x1, y1 = x + math.sin(a) * ln, y - math.cos(a) * ln
        if ln < 3.2:
            limb(d, x, y, x1, y1, max(1, w), 1, bk, r)
            d.point((x1, y1), fill=(c(tip) if tip else bk[-1]) + (255,))
            return
        limb(d, x, y, x1, y1, w, max(1, w * .75), bk, r)
        for s in (-1, 1):
            go(x1, y1, a * .7 + s * r.uniform(.28, spread), ln * r.uniform(.62, .84), w * .72)
    for i in (-1, 0, 1):
        go(x0 + i * h * .10, h, i * .55 + r.uniform(-.1, .1), h * .30, max(1.6, h * .10))
    return im, int(x0)


@lru_cache(None)
def fan(h, cols, seed=1):
    """A sea fan: a flat net of thin branches on a short stalk."""
    im, d = _new(h * 1.5, h)
    r, bk, x0 = random.Random("fan%s%s" % (h, seed)), ramp(cols), im.width / 2

    def go(x, y, a, n):
        ln = h * (.20 if n == 6 else .155) * r.uniform(.8, 1.1)
        x1, y1 = x + math.sin(a) * ln, y - math.cos(a) * ln
        d.line((x, y, x1, y1), fill=bk[max(0, min(len(bk) - 1, 7 - n - (1 if a > 0 else 0)))] + (255,), width=2 if n > 4 else 1)
        if n > 1:
            for s in (-1, 1):
                go(x1, y1, a + s * r.uniform(.20, .42), n - 1)
    go(x0, h, r.uniform(-.1, .1), 6)
    return im, int(x0)


@lru_cache(None)
def brain(w, cols, seed=1):
    """A round coral with winding grooves."""
    h = int(w * .62)
    y, x = np.mgrid[0:h, 0:w].astype(np.float64)
    u, q = (x - w / 2 + .5) / (w / 2), (h - y) / h
    d = 1 - u * u - q * q
    g = dsin(noise(seed, x * 5, y * 5, 60, 12) * 26 + x * .5)
    v = .40 - u * .28 + q * .34 + np.where(g > .1, .10, -.14)
    v = np.where(d < .10, v - .10, v)
    return sprite(lit_ramp(np.clip(v, 0, .999), ramp(cols)), d > 0), w // 2


@lru_cache(None)
def tubes(h, cols, seed=1, n=6):
    """A clump of sponge pipes with open mouths."""
    im, d = _new(h * 1.1, h)
    r, bk, x0 = random.Random("tubes%s%s" % (h, seed)), ramp(cols), im.width / 2
    for i in sorted(range(n), key=lambda i: -abs(i - n / 2)):
        u = (i - (n - 1) / 2) / (n / 2)
        hh, w = h * (1 - abs(u) * .45) * r.uniform(.72, 1.0), max(3, h * .15 * r.uniform(.8, 1.15))
        tx = x0 + u * h * .42
        limb(d, x0 + u * h * .20, h, tx, h - hh, w * .8, w, bk, r)
        d.ellipse((tx - w / 2, h - hh - 1, tx + w / 2 - 1, h - hh + 1), fill=bk[-1] + (255,))
        d.line((tx - w / 2 + 1, h - hh, tx + w / 2 - 2, h - hh), fill=bk[0] + (255,))
    return im, int(x0)


@lru_cache(None)
def table(w, h, cols, seed=1):
    """Table coral: a flat plate on a foot, knobbly on top."""
    im, d = _new(w, h)
    r, bk = random.Random("table%s%s" % (w, seed)), ramp(cols)
    limb(d, w * .5, h, w * .5, h * .4, w * .12, w * .3, bk[:-1], r)
    for i in range(w):
        u = (i - w / 2) / (w / 2)
        th = h * .30 * math.sqrt(max(0, 1 - u * u))
        for j in range(int(th) + 1):
            d.point((i, h * .22 + j), fill=bk[max(0, 2 - j)] + (255,))
        if r.random() < .8 and abs(u) < .97:
            k = r.randint(1, 3)
            d.line((i, h * .22, i, h * .22 - k), fill=bk[-1 if r.random() < .45 else -2] + (255,))
    return im, w // 2


def kelp(p, x, y, h, t, ph, cols, lean=2.0, lit=.8, width=1.0, bulbs="#c8b45a"):
    """A strand of kelp up from (x, y): a stalk with long blades left and right, each on a float, swaying up its length."""
    n = int(h)
    pts = []
    for i in range(n + 1):
        k = i / n
        s = k * (5.5 * sin(t + ph + k * .55) + 1.6 * sin(t * 2 + ph * 2 + k * 1.1)) + lean * k * k * 3
        pts.append((x + s, y - i))
    gap = max(3, int(4.6 * width))
    for j, i in enumerate(range(3, n, gap)):
        bx, by = pts[i]
        k = i / n
        ln = (13 + 7 * math.sin(k * 3.0) + 4 * math.sin(j * 2.1)) * width * (1 - .30 * k)
        s = -1 if j % 2 else 1
        flap = .35 * sin(t + ph + k * .8 + j * .13)
        a = [(bx, by)]
        for q in range(1, 5):
            u = q / 4
            a.append((bx + s * ln * u * (1 - .18 * u), by - ln * (.55 + flap * .6) * u + ln * (.62 + .1 * math.sin(j)) * u * u))
        lo = [(q[0], q[1] + (2.0 * width * math.sin((m + .5) / 5 * math.pi))) for m, q in enumerate(a)]
        p.poly(a + lo[::-1], cols[1 if s > 0 else 2], 0, lit)
        p.line(a, cols[3 if s < 0 else 2], 0, lit, 1)
        if k > .1:
            p.dot(bx + s, by, bulbs, 0, lit)
    p.line(pts, cols[1], 0, lit, 1)
    if width > .8:
        p.line([(a + 1, b) for a, b in pts], cols[0], 0, lit, 1)
    return pts[-1]


def blades(p, x, y, n, h, t, ph, cols, rng, lit=.8, spread=6, stiff=1.0, tail=None):
    """A clump of ribbon grass; stiff > 1 bends less."""
    for i in range(n):
        u = (i - (n - 1) / 2) / max(1, (n - 1) / 2)
        hh = h * rng.uniform(.6, 1.0) * (1 - .25 * abs(u))
        bx, tip = x + u * spread + rng.uniform(-1, 1), u * hh * .22 + rng.uniform(-1, 1)
        col = cols[rng.randrange(1, len(cols))]
        pts = []
        for j in range(6):
            k = j / 5
            pts.append((bx + tip * k * k + k * k * (hh * .16 / stiff) * (sin(t + ph + k * .3 + i * .03) + .35), y - hh * k))
        p.line(pts, col, 0, lit, 1)
        if hh > 12:
            p.line([(a + 1, b) for a, b in pts[:4]], cols[0], 0, lit, 1)
        if tail:
            p.dot(pts[-1][0], pts[-1][1], tail, 0, lit)


def anemone(p, x, y, w, h, t, ph, cols, lit=.9, em=.12):
    """A column with a crown of tentacles, waving."""
    p.poly([(x - w * .42, y), (x - w * .30, y - h * .2), (x - w * .38, y - h * .45), (x + w * .38, y - h * .45), (x + w * .30, y - h * .2), (x + w * .42, y)], cols[0], 0, lit)
    for k in (-.28, -.12, .06):
        p.line([(x + w * k * 1.2, y - 1), (x + w * k, y - h * .2), (x + w * k * 1.2, y - h * .42)], cols[1], 0, lit)
    n = max(7, int(w * .8))
    for back in (1, 0):
        for i in range(n):
            u = (i + .5 * back - (n - 1) / 2) / (n / 2)
            hh = h * (.62 if back else .52) * (1 - .30 * u * u)
            pts = [(x + u * w * .36 + (u * w * .20 + 2.0 * sin(t + ph + i * .11 + k * .06) * k / 3) * k / 3, y - h * .42 - hh * k / 3) for k in range(4)]
            p.line(pts, cols[1 if back else 2], em * .5, lit)
            p.dot(pts[-1][0], pts[-1][1], cols[3], em * 2, lit)


def starfish(p, x, y, r, col, hi, lit=1.0, a0=0.0):
    for i in range(5):
        a = a0 + TAU * i / 5
        q = [(x + math.sin(a + s) * r * k, y - math.cos(a + s) * r * k * .62) for s, k in ((-.62, .42), (0, 1.0), (.62, .42))]
        p.poly([(x, y)] + q, col, 0, lit)
        p.line([(x, y), q[1]], hi, 0, lit)


def shell(p, x, y, col="#ecd2c8", dark="#a87c7c", lit=1.0):
    p.poly([(x - 3, y - 1), (x - 2, y - 3), (x, y - 4), (x + 2, y - 3), (x + 3, y - 1), (x, y + 1)], col, 0, lit)
    for a in (-2, 0, 2):
        p.line([(x, y), (x + a, y - 3)], dark, 0, lit)


# ------------------------------------------------------------------ fish (scenery: small, and hazed, so the catch stands out)

def ring(p, x, y, rx, ry, col, em, lit):
    """A ripple on the surface."""
    p.line([(x + math.sin(TAU * i / 28) * rx, y + math.cos(TAU * i / 28) * ry) for i in range(29)], col, em, lit)


def fish(p, x, y, s, way, cols, t=0.0, ph=0.0, lit=.6, em=0.0):
    """s: half its length. cols: back, flank, belly."""
    x, y = round(x), round(y)
    if s < 1.6:
        p.line([(x - way, y), (x + way, y)], cols[1], em, lit)
        return
    if s < 2.6:
        p.line([(x - 2, y), (x + 2, y)], cols[1], em, lit)
        p.line([(x - 1, y - 1), (x + 1, y - 1)], cols[0], em, lit)
        p.dot(x - way * 3, y + (1 if sin(t * 4 + ph) > 0 else -1), cols[0], em, lit)
        return
    h = s * .42
    p.ell(x - s, y - h, x + s, y + h, cols[1], em, lit)
    p.poly([(x - s * .8, y - h * .3), (x, y - h - 1), (x + s * .8, y - h * .3)], cols[0], em, lit)
    p.line([(x - s * .5, y + h - .5), (x + s * .5, y + h - .5)], cols[2], em, lit)
    tl = (1.2 + .5 * sin(t * 3 + ph)) * h
    tx = x - way * s
    p.poly([(tx + way, y), (tx - way * h * 1.3, y - tl), (tx - way * h * .7, y), (tx - way * h * 1.3, y + tl)], cols[0], em, lit)
    p.dot(x + way * s * .62, y - h * .25, "#10181e", em, lit)


def conga(pts, t, k=1):
    """Where the fish of a stream are: each swims to the next one's place, so the loop has no seam."""
    n = len(pts)
    out = []
    for i in range(n - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        out.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * (t * t * (3 - 2 * t)), 1 if x1 > x0 else -1))
    return out


# ------------------------------------------------------------------ the water itself

class Water(Scene):
    """A place under water. The water column is the sky, its light falls from the sun point above the surface."""
    column = ("#8fe0e6", "#2f93ac", "#165a7c", "#0c3350")   # the water, top to bottom
    light = "#e8fff4"
    sun = .5                  # where along the top the light comes in
    ceil = 40                 # the surface, seen from below, meets the haze here (0: no surface in sight)
    wave = 1.0                # how strong its ripples are
    bed = 112                 # where the bed's far edge meets the haze
    amb = (.86, .92, .96)
    net_k = .8                # caustics on things
    ray_k = .34
    ray_n = 15
    top_haze = .5
    bloom = .7
    run = 0                   # the current: how many cells the light slides downstream a loop

    def __init__(self, name):
        self.cx = V.w * self.sun
        up = np.clip(self.ceil - V.Y, .8, 999)
        self.sx, self.sy = (V.X - self.cx) * .55 / up * 3.2, 62 / (up + 5)
        dn = np.clip(V.Y - self.bed + 9, 1.5, 999)  # the bed, running away: its ripples, and the net of light on it
        self.bx, self.by = (V.X - self.cx) / dn * 2.3, 120 / dn
        dn = np.clip(V.Y - self.bed + 30, 20, 999)
        self.nx, self.ny = (V.X - self.cx) / dn * 9.0, 760 / dn
        super().__init__(name)

    def sky(self, t):
        rgb = self.grad(*self.column, bottom=V.h)
        d = np.sqrt(((V.X - self.cx) / (V.w * .46)) ** 2 + (V.Y / (V.h * .80)) ** 2)
        k = np.clip(1 - d, 0, 1)
        rgb = rgb + (arr(self.light) - rgb) * (k * k * .50)[..., None]
        cl = fbm(5, V.X, V.Y, 14, 40, 3)  # slow clouds of clearer and murkier water
        rgb = rgb * (.90 + .20 * cl)[..., None]
        if self.ceil > 0:
            rgb = self.surface(rgb, t)
        return rgb

    def surface(self, rgb, t):
        """The underside of the waves, running away to the haze."""
        n = adrift(lambda k: net(self.sx + k, self.sy * 2.2, t), t, TAU * self.run)
        sw = .5 + .5 * dsin(self.sx * .7 + self.sy * 3.1 - TAU * t)
        near = smooth(0, self.ceil * .8, self.ceil - V.Y)
        hot = np.clip(1 - np.abs(V.X - self.cx) / (V.w * .42), 0, 1)
        k = near * (.25 + .68 * hot * hot)
        out = rgb * (1 - (near * .30 * (1 - sw))[..., None])
        out = out + arr(self.light) * ((n * .95 + sw * sw * .22) * k * self.wave)[..., None]
        return out

    def floor(self, p, cols, line=None, rip=1.0, grain=.22, seed=3, far=None, k=.75, lit=1.0, stripes=1.6):
        """The bed: sand ripples running away in perspective, hazed at its far edge."""
        line = self.bed + 2.2 * dsin(V.X * .031) + 1.3 * dsin(V.X * .083 + 1.1) if line is None else line
        d = V.Y - line
        w = fbm(seed, V.X, V.Y, 20, 16, 3)
        s = dsin(self.by * stripes * 3 + (w - .5) * 12 + V.X * .02)
        near = smooth(0, 30, d)
        v = .56 + s * .22 * rip * (.35 + .65 * near) + (w - .5) * .45 + (noise(seed + 9, V.X * 3, V.Y * 3, 300, 4) - .5) * grain
        rgb = lit_ramp(np.clip(v, 0, .999), ramp(cols))
        hz = np.clip(1 - d / 15, 0, 1)[..., None] * k
        rgb = rgb * (1 - hz) + arr(far or self.column[-2]) * hz
        put(p, rgb, d >= 0, lit)
        self.bedline = line

    def base(self, x):
        """The bed's far edge at x."""
        return float(np.interp(x, V.X[0], self.bedline[0]))

    def rays(self, t):
        """Beams from the sun point, fanning and sliding."""
        a = datan2(V.Y + V.h * .55, (V.X - self.cx)) / TAU
        n = self.ray_n
        b = .5 + .5 * dsin(a * TAU * n * 2 + 2 * dsin(TAU * t)) * dsin(a * TAU * (n + 6) * 2 + 1.7 - 1.2 * dsin(TAU * t + 1))
        b = b + .35 * dsin(a * TAU * (n * 4 + 5) + TAU * t)
        b = np.clip((b - .48) * 1.35, 0, 1) * (.55 + .45 * dsin(a * TAU * 23 + 2.0))
        wide = np.clip(1.15 - np.abs(V.X - self.cx) / (V.w * .56), 0, 1)
        return b * wide * np.clip(1.12 - V.Y / (V.h * .97), 0, 1) * smooth(0, 14, V.Y)

    def frame(self, t):
        p = self.p.copy()
        self.dyn(p, t)
        a, em, ca = (np.asarray(i).astype(np.float64) for i in (p.img, p.em, p.ca))
        em, ca = em[..., None] / 255, ca[..., None] / 255
        r = self.rays(t)
        dn = V.Y > self.bed + 3
        cn = adrift(lambda k: np.where(dn, net(self.nx + k, self.ny, t), net(V.X * .15 + k, V.Y * .11, t) * .8), t, TAU * self.run)
        L, glow = V.zeros() + np.array(self.amb) * (1.12 - .34 * V.Y / V.h)[..., None], V.zeros()
        L = L + (arr(self.light) / 255) * ((cn * self.net_k + r * self.ray_k * 1.7)[..., None]) * ca
        for x, y, rx, ry, col, k, g in self.lights(t):
            q = np.clip(1 - np.sqrt(((V.X - x) / rx) ** 2 + ((V.Y - y) / ry) ** 2), 0, 1)
            L = L + (q * q * k)[..., None] * np.array(col) * np.clip(ca * 1.3, 0, 1)
            glow += (q * q * q * g * 255)[..., None] * np.array(col)
        solid = (ca > 0) | (em > 0)
        rgb = np.where(solid, a * L * (1 - em) + a * 1.08 * em, self.sky(t))
        src = Image.fromarray(np.clip(a * em, 0, 255).astype(np.uint8))
        for rr, k in ((2, .5), (8, 1.0)):
            rgb = rgb + np.asarray(src.filter(ImageFilter.GaussianBlur(rr))).astype(np.float64) * k * self.bloom * (1 - em * .7)
        rgb = rgb + glow + arr(self.light) * (r * self.ray_k)[..., None] * (1 - .45 * ca)
        rgb = self.air(rgb, L, t)
        out = Image.fromarray((np.clip(np.floor(np.clip(rgb, 0, 255) / 255 * LEVELS + V.dither + .5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8))
        self.post(ImageDraw.Draw(out), t)
        return out

    # -------------------------------------------------------------- small life in the water
    def motes(self, d, t, n, cols, seed=21, fall=0, y1=None, sway=5):
        """Specks hanging or sinking (fall: whole drops a loop's span, divided over the depth)."""
        r = random.Random(seed)
        y1 = y1 or self.bed
        for _ in range(n):
            x, y, ph = r.uniform(0, V.w), r.uniform(0, y1), r.random()
            if fall:  # each sinks a little way, fading in and out
                q = (t + ph) % 1
                if min(q, 1 - q) < .12:
                    continue
                y += (q - .5) * fall
            k = .5 + .5 * sin(t * 2 + ph)
            if k > .3:
                d.point((x + sway * sin(t + ph), y + 1.5 * sin(t + ph * 3)), fill=c(cols[1] if k > .85 else cols[0]))

    def bubbles(self, d, t, x, y, n=8, top=16, seed=9, col="#c8ecf0", big=2, drift=0.0):
        """A wobbling string from (x, y) up to the waves, swelling as it climbs."""
        r = random.Random(seed)
        for j in range(n):
            q = (t + j / n + r.uniform(0, .5 / n)) % 1
            yy = y - (y - top) * q
            xx = x + (1 + 2.5 * q) * sin(q * 4 + j * .37) + drift * q * q
            rad = int(q * big + r.uniform(0, .9))
            if rad <= 0:
                d.point((xx, yy), fill=c(col))
            else:
                d.ellipse((xx - rad, yy - rad, xx + rad, yy + rad), outline=c(col))
                d.point((xx - rad + 1, yy - rad + 1), fill=(255, 255, 255))
