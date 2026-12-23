"""Kit for the combat areas behind the Combat page (living_areas.py): Thieving's kit (stone, tiles, windows, torches, people),
plus rock, crags, puffy clouds, beasts, and a light that can be a moon, a sun or neither. A scene is 432x150 with more of
itself above y 0, which only the upright view sees (V.top: draw what runs off the top from there).
Only + - * / sqrt floor on numpy arrays, so the art check matches on any CPU."""

import math
import random

import numpy as np

from .living_alley import dots, h2, shaded  # noqa: F401
from .living_combat import V, arr, datan2, dexp, dhyp, dlog, dsin, fbm, flow, noise, peaks, ridge, sin, smooth  # noqa: F401
from .living_combat_scenes import clouds, flame, mist, sparks  # noqa: F401
from .living_construction_house import STONE, TILE, WOOD, beam, masonry, pick, sh  # noqa: F401
from .living_thieving_halls import Barracks, Tower  # noqa: F401
from .living_thieving_kit import (BARK, BLUE, FIRE, GOLD, GREEN, IRON, LAMP, MOON, RED, WARM, H, P, Place,  # noqa: F401
                                  W, blank, full)
from .living_trees_kit import (TAU, WATER, broad, feather, fern, fir, ground, hazed, leaves, limb, mixc,  # noqa: F401
                               ramp, rays, shafts)

COL = np.arange(576)


def on(m, x, y):
    """Is the scene's (x, y) inside mask m? Never, outside the view."""
    i, j = int(y) - V.y0, int(x) - V.x0
    return 0 <= i < V.h and 0 <= j < V.w and bool(m[i, j])


def pw(x, k):
    """x ** k for x of 0 or more. numpy's own power differs in the last digit from one CPU to the next, so the art check would."""
    return dexp(dlog(np.maximum(x, 1e-30)) * k) * (x > 0)


def cells(X, Y, seed, cw, ch):
    """Broken stone: each pixel's piece (tone 0..1), how far it is from the piece's edge, and where it lies in it."""
    gx, gy = np.floor(X / cw), np.floor(Y / ch)
    d1 = np.full(X.shape, 99.0)
    d2, tone, ox, oy = d1.copy(), np.zeros(X.shape), np.zeros(X.shape), np.zeros(X.shape)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            a, b = gx + dx, gy + dy
            px, py = X / cw - (a + .1 + .8 * h2(a, b, seed)), Y / ch - (b + .1 + .8 * h2(a, b, seed + 1))
            d = np.sqrt(px * px + py * py)
            near = d < d1
            d2 = np.where(near, d1, np.minimum(d2, d))
            tone, ox, oy = np.where(near, h2(a, b, seed + 2), tone), np.where(near, px, ox), np.where(near, py, oy)
            d1 = np.where(near, d, d1)
    return tone, d2 - d1, ox, oy


class Area(Place):
    """body: "moon", "sun" or None (then `moon` only says which side the light comes from)."""
    body = "moon"
    fall, fallk = MOON, .42                 # the light from the sky
    beam_, facec, halo = "#8ca0e8", "#fffbe8", ("#8ca4f0", "#c8d0ff")
    cells_, cy, v = 6, 11, 22               # clouds: how many across, how tall, how far they drift a loop

    tall = {}                               # the upright view: cx, the middle of its 144 px, and what else changes there
    side = None                             # the light's side, when `moon` doesn't say it: 1 right, -1 left

    target, dummy, rack, bare = Barracks.target, Barracks.dummy, Barracks.rack, Tower.bare

    def __init__(self, name):
        self.up = V.y0 < 0
        if self.up:
            for k, v in self.tall.items():
                setattr(self, k, v)
        Place.__init__(self, name)

    def build(self, p):
        self.sun = self.side or self.sun
        Place.build(self, p)
        if self.up and self.stars_n:  # more sky, more stars
            r = random.Random("sky-" + self.name)
            self.stars += [(r.uniform(0, W), r.uniform(V.top, 0), r.random(), r.random() ** 2) for _ in range(int(self.stars_n * -V.top / self.far * 1.5))]

    def grad(self, *cols, bottom):
        """The sky's colours, from a little above the wide view's top; darker still overhead."""
        if self.up:
            top = V.top * .45
            ys, a = [V.top] + list(np.linspace(top, bottom, len(cols))), [arr(cols[0]) * .72] + [arr(k) for k in cols]
            return np.stack([np.interp(V.Y, ys, [q[k] for q in a]) for k in range(3)], -1)
        return Place.grad(self, *cols, bottom=bottom)

    # ---------------------------------------------------------------- rock
    def stone(self, p, m, cols, seed, cell=(11, 9), base=2.0, k=1.0, catch=1.0, light=None, rough=1.0, crack=1.0):
        """Fill mask m with broken rock. k: brightness (a number or an array); light: extra value per pixel."""
        tone, e, ox, oy = cells(V.X + 3 * (fbm(seed, V.X, V.Y, 60, 9, 2) - .5), V.Y, seed, *cell)
        v = base + rough * (1.5 * (tone - .5) + 1.1 * self.sun * ox - 1.3 * oy) - 1.3 * crack * (e < .10) + .5 * (fbm(seed + 9, V.X, V.Y, 130, 4, 2) - .5)
        if light is not None:
            v = v + light
        k = np.asarray(k, np.float64)
        p.paste(m, shaded(cols, v) * (k[..., None] if k.ndim else k), 0, catch)

    def crag(self, p, top, cols, seed, cell=(13, 11), k=1.0, haze=None, catch=1.0, slope=1.4, fade=60, base=2.0, bottom=H, snow=None, x0=0, x1=W):
        """A mountain or cliff under a skyline: faces to the light lit, the far ones sunk in haze towards the foot.
        snow: (ramp, how far down, how it thins)."""
        s = np.roll(top, -4) - np.roll(top, 4)
        s = (s + np.roll(s, 3) + np.roll(s, -3)) / 3
        d = V.Y - np.interp(V.X, COL, top)
        sl = np.clip(np.interp(V.X + d * .5 * self.sun, COL, s) / 8, -1, 1) * self.sun
        m = (d >= 0) & (V.Y < bottom) & (V.X >= x0) & (V.X <= x1)
        self.stone(p, m, cols, seed, cell, base, k, catch, -sl * slope * 1.0 * dexp(-np.clip(d, 0, 99) / fade) - np.clip(d / 90, 0, 1) * .6)
        a = np.asarray(p.img).astype(np.float64)
        if snow:
            r, far, thin = snow
            q = d + 9 * (fbm(seed + 3, V.X, V.Y, 70, 6, 3) - .5) * thin + 3 * sl
            sm = m & (q < far) & (q > -20)
            p.paste(sm, shaded(r, 2.6 - 1.6 * sl + 1.0 * (fbm(seed + 4, V.X, V.Y, 60, 5, 2) - .5) - 1.2 * (q > far - 1.4)) * (k if np.ndim(k) == 0 else k[..., None]), 0, catch)
            a = np.asarray(p.img).astype(np.float64)
        if haze:
            col, q0, q1 = haze
            q = np.clip(q0 + (q1 - q0) * d / 60, 0, 1)[..., None]
            p.paste(m, a * (1 - q) + arr(col) * q, 0, catch)

    def rock(self, p, x, y, w, h, cols, seed, k=1.0, cell=(9, 7), moss=None, catch=1.0, square=2.6, base=2.1):
        """A boulder standing on y, lit from the light's side; moss: a ramp for its crown."""
        u = (V.X - x) / (w / 2)
        prof = h * pw(np.clip(1 - pw(np.abs(u), square), 0, 1), .62) * (.88 + .24 * (h2(np.floor((u + 3) * 3.1), 1, seed) - .3) * (1 - np.abs(u) * .5))
        up = y - V.Y
        m = (np.abs(u) < 1) & (up >= 0) & (up <= prof)
        p.ell(x - w * .56, y - 2, x + w * .56, y + 2.4, sh(cols[0], .55 * k), 0, catch)
        light = 1.0 * self.sun * u + 1.4 * (up / max(1, h) - .45) - .8 * (up < 2)
        self.stone(p, m, cols, seed, cell, base, k, catch, light)
        if moss:
            d = prof - up
            q = m & (d < 3 + 4 * fbm(seed, V.X, V.Y, 90, 5, 2)) & (np.abs(u) < .8)
            p.paste(q, shaded(moss, 1.6 + 1.6 * h2(V.X, V.Y, seed) + .9 * (d < 1.2) - .7 * (d > 4)) * k, 0, catch)

    def shard(self, p, x, y, w, h, lean, cols, em=0.0, lit=1.0):
        """A crystal: three faces, a bright ridge."""
        a, b, tip = x - w / 2, x + w / 2, (x + lean, y - h)
        p.poly([(a, y), (a + lean * .55, y - h * .62), tip, (b + lean * .55, y - h * .56), (b, y)], cols[1], em * .6, lit)
        l, r_ = (cols[3], cols[0]) if self.sun < 0 else (cols[1], cols[3])
        m = x + w * .06
        p.poly([(a, y), (a + lean * .55, y - h * .62), tip, (m + lean * .5, y - h * .5), (m, y)], l, em, lit)
        p.poly([(b, y), (b + lean * .55, y - h * .56), tip, (m + lean * .5, y - h * .5), (m, y)], r_, em * .7, lit)
        p.line([tip, (m + lean * .5, y - h * .5), (m, y)], cols[-2], min(1, em * 1.3), lit); p.line([(a + lean * .55, y - h * .62), tip], cols[-2], em, lit); p.dot(*tip, cols[-1], min(1, em * 2), lit)

    def puffs(self, rgb, t, list_, cols, low=False):
        """Fair-weather clouds: heaps of round puffs on a flat foot, breathing. list_: (x, foot, width, height, seed). low: lit from
        below, by a sun near the ground."""
        for x, y, w, h, seed in list_:
            r = random.Random(seed)
            x = x + 2.5 * sin(t + seed * .13)
            best, shade = np.full(V.X.shape, -9.0), np.zeros(V.X.shape)
            for i in range(11):
                u = i / 10 * 2 - 1
                rr = h * (.30 + .34 * (1 - u * u)) * r.uniform(.8, 1.15) + .5 * sin(t + i * .23)
                cx, cy = x + u * w * .46, y - rr * .55 - h * .34 * (1 - u * u) * r.random()
                dx, dy = (V.X - cx) / rr, (V.Y - cy) / rr
                q = 1 - np.sqrt(dx * dx + dy * dy)
                near = q > best
                best = np.where(near, q, best)
                shade = np.where(near, -.55 * dy + .35 * self.sun * dx + .25 * (y - V.Y) / h, shade)
            m = (best > 0) & (V.Y < y + 1.2 * dsin(V.X * .35 + seed))
            if low:
                shade = .30 - shade * .55 + .8 * np.clip(1 - (y - V.Y) / h, 0, 1) - .35
            col = shaded(cols, 2.0 + 2.6 * shade - (0 if low else .8) * np.clip(1 - (y - V.Y) / 5, 0, 1))
            k = np.clip(best * 6 + .35, 0, 1)[..., None] * m[..., None]
            rgb = rgb * (1 - k) + col * k
        return rgb

    def road(self, p, pts, cols, seed, y0, y1, rough=6):
        """A path: pts (y, middle x, half width), worn earth with ruts and stones."""
        ys, xs, ws = zip(*pts)
        mid, hw = np.interp(V.Y, ys, xs), np.interp(V.Y, ys, ws)
        n = fbm(seed, V.X, V.Y * 2, 46, 9, 3)
        q = np.abs(V.X - mid) / np.maximum(1, hw + rough * (n - .5) * np.clip(hw / 12, .2, 1))
        m = (q < 1) & (V.Y >= y0) & (V.Y <= y1)
        v = 2.0 + 2.6 * (n - .5) - 1.1 * (np.abs(q - .48) < .10) - .9 * (q > .86) + .8 * (h2(V.X, V.Y, seed) > .95) + .4 * (q < .3)
        p.paste(m, shaded(cols, v), 0, 1)
        return m

    # ---------------------------------------------------------------- beasts
    def blob(self, p, x, y, rx, ry, cols, lit=1.0, lean=0.0, base=2.6, em=0.0):
        """A rounded limb or belly: shaded, with a dark edge so it stands clear of what is behind it."""
        for j in range(-int(ry), int(ry) + 1):
            hw = rx * math.sqrt(max(0, 1 - (j / (ry + .4)) ** 2))
            for i in range(-int(hw), int(hw) + 1):
                u, v = i / (rx + .4), j / (ry + .4)
                rim = u * u + v * v > (1 - 1.5 / max(3, min(rx, ry))) ** 2 and (v > -.2 or u * self.sun < 0)
                p.dot(x + i + lean * j, y + j, cols[0] if rim else pick(cols, base + 1.2 * self.sun * u - 1.4 * v), em, lit)

    def wing(self, p, x, y, tips, col, edge, rib, em=0.0, lit=1.0):
        """A leathery wing from (x, y): its fingers' tips in order, the skin scalloped between them."""
        pts = [(x, y)]
        for (a, b), (e, f) in zip(tips, tips[1:]):
            m = ((a + e) / 2 + (x - (a + e) / 2) * .22, (b + f) / 2 + (y - (b + f) / 2) * .22)
            pts += [(a, b), m]
        pts.append(tips[-1])
        p.poly(pts, col, 0, lit)
        for a, b in tips[1:]:
            p.line([(x, y), (a, b)], rib, 0, lit)
        p.line([(x, y), tips[0]], edge, em, lit); p.line([(x, y + 1), tips[0]], rib, 0, lit)

    def raven(self, p, x, y, flip=False, col="#14121e"):
        dots(p, x, y, ["..kkk....", ".kekkk...", "ykkkkkk..", "..kkkkkkk", "...kkkkkk", "....kk.kk", "....y.y.."], {"k": col, "e": ("#ffe8a0", .8), "y": "#8c7440"}, flip)

    def sheep(self, p, x, y, t, ph=0.0, d=1, graze=True, wool=("#a8a4b0", "#dcd8dc", "#ffffff")):
        down = graze and sin(t * 2 + ph) > -.4
        for a in (-3, -1, 2, 4):
            p.line([(x + a, y - 3), (x + a, y)], "#3c3438")
        p.ell(x - 5, y - 9, x + 5, y - 2, wool[0]); p.ell(x - 5, y - 10, x + 4, y - 4, wool[1]); p.ell(x - 3, y - 10, x + 2, y - 7, wool[2])
        for a, b in ((-4, -8), (0, -10), (3, -8), (-2, -6), (2, -5)):
            p.dot(x + a, y + b, wool[2])
        hx, hy = (x + d * 7, y - 3) if down else (x + d * 7, y - 9)
        p.rect(min(hx, hx + d * 2), hy - 1, max(hx, hx + d * 2), hy + 2, "#4c4448"); p.line([(hx - d, hy - 2), (hx, hy - 2)], wool[1])

    def bird(self, d, x, y, f, col, s=3):
        d.line([x - s, y - f * s * .6, x, y, x + s, y - f * s * .6], fill=col)

    # ---------------------------------------------------------------- the frame
    def sky(self, t):
        mx, my, mr = self.moon
        rgb = self.grad(*self.skyc, bottom=self.far)
        if self.stars_n:
            rgb = self.star_field(rgb, t, 1.0)
        q = np.sqrt((V.X - mx) ** 2 + (V.Y - my) ** 2)
        if self.body == "moon":
            rgb = rgb + arr(self.halo[0]) * (np.clip(1 - q / (mr * 8.5), 0, 1) ** 2 * .58)[..., None] + arr(self.halo[1]) * (np.clip(1 - q / (mr * 2.4), 0, 1) ** 2 * .5)[..., None]
            face = arr(self.facec) * (1 - .14 * smooth(.50, .62, fbm(91, V.X * 5, V.Y, 24, 9, 2)) - .10 * np.clip((V.X - mx + V.Y - my) / mr / 1.4, 0, 1))[..., None]
            rgb = np.where((q < mr + .3)[..., None], face, rgb)
            for a, b, s in ((-.4, -.3, .21), (.3, .2, .26), (.1, -.5, .14), (-.3, .5, .16)):
                k = np.sqrt((V.X - mx - a * mr) ** 2 + (V.Y - my - b * mr) ** 2)
                rgb = np.where(((k < s * mr) & (q < mr - .5))[..., None], arr(self.facec) * .86, rgb)
        elif self.body == "sun":
            rgb = rgb + arr(self.halo[0]) * (np.clip(1 - q / (mr * 11), 0, 1) ** 2 * .62)[..., None] + arr(self.halo[1]) * (np.clip(1 - q / (mr * 2.6), 0, 1) ** 1 * .55)[..., None]
            rgb = np.where((q < mr + .3)[..., None], arr(self.facec), rgb)
        rgb = self.heaven(rgb, t)
        dk, lt, cover, amount = self.cloud
        if amount:
            rgb = clouds(rgb, t, 311 + int(mx), dk, lt, cover, self.v, .20, y1=self.far, cells=self.cells_, cy=self.cy, amount=amount)
        return self.near(rgb, t)

    def near(self, rgb, t): return rgb          # over the clouds

    def lights(self, t):
        out = []
        for x, y, rx, ry, col, k, g, ph in self.lamps:
            f = 1.0 if ph is None else 1 + .08 * sin(t * 3 + ph) + .05 * sin(t * 7 + ph * 3)
            out.append((x, y, rx, ry, col, k * f, g * f))
        if self.handlamp:
            out += [(*self.handlamp, 34, 30, LAMP, .85, .14), (self.handlamp[0], self.handlamp[1] + 9, 26, 8, LAMP, .7, 0)]
        if self.fallk:
            out.append((self.moon[0], self.moon[1] + 10, 260, 150, self.fall, self.fallk, 0))
        return out + self.glow(t)

    smokec = "#a8a8dc"

    def air(self, rgb, L, t):
        for i, (x, y) in enumerate(self.smokes):
            rgb = self.smoke(rgb, x, y, (t + i * .3) % 1, self.smokec, .40, 28, 18)
        rgb = self.breath(rgb, L, t)
        if self.low:
            rgb = mist(rgb, L, t, 342, self.low[0], H - 8, 9, self.low[1], 44, 7)
        mx, my, _ = self.moon
        return rays(rgb, mx, my, self.beam_, self.ray, t, 1.1, 18, 150, .6) if self.ray else rgb
