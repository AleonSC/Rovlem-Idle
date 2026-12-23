"""The keep's hall (KeepHall.cs, mockups/menu-bricks): behind an adventurer who is resting or fighting on the title screen, and
in their slot. Castle stone, two leaded windows, a flagstone floor, and the light that falls through the windows.

- build(size): Art/MenuScene/<hall or halltall>_<look>: the hall in the dark; ..._0 and ..._1: the same hall lit by the left and
  right window, with the light's shape as its alpha, so fading one lights the stones themselves; ..._haze: the thin part of the
  right window's light that passes in front of the adventurer.
- tile(): the keep doors' wall (Ui/tile_keep_wall), the same stone, seamless.
The numbers in SIZES, WINDOWS, PATCH, LOOKS' "lean" and beam() go together with KeepHall.cs (the adventurer's place, the dust in the light).
Only + - * / sqrt floor on numpy and python's math, so the art check matches on any CPU."""
import math
import os

import numpy as np
from PIL import Image

from .backdrop_styles import BAYER
from .core import ART

# The light, the dark, what's outside the windows (top, bottom), how far the light leans left per row down, its strength.
LOOKS = {
    "night": dict(sun=(128, 162, 238), amb=(.34, .39, .58), sky=((28, 40, 92), (72, 104, 176)), lean=.50, power=.80),
    "dawn": dict(sun=(255, 188, 146), amb=(.50, .43, .47), sky=((120, 110, 176), (255, 190, 150)), lean=.80, power=.92),
    "day": dict(sun=(255, 226, 164), amb=(.50, .46, .44), sky=((132, 186, 222), (236, 238, 214)), lean=.58, power=1.0),
    "dusk": dict(sun=(255, 146, 74), amb=(.48, .38, .42), sky=((150, 70, 110), (255, 160, 80)), lean=.80, power=1.0),
}
# Name: width (a 32:9 screen's), height, the adventurer's column, the row the wall meets the floor. 5 px a pixel at 1080p: half a living place's.
SIZES = {"hall": (768, 216, 458, 177), "halltall": (192, 233, 96, 189)}
# How far left and right of the adventurer the windows are, their width and height, their top row.
WINDOWS = {"hall": (82, 27, 74, 20), "halltall": (74, 21, 62, 62)}
STONES = [(112, 100, 92), (100, 90, 84), (122, 110, 99), (104, 92, 90), (92, 83, 79), (126, 112, 96)]
JOINT, FRAME, FLAG = (38, 32, 30), np.array((134.0, 121.0, 106.0)), np.array((104.0, 92.0, 83.0))
PATCH = 1.5  # the light on the floor is this much wider than its window


def rnd(*k):
    """0..1, always the same for the same whole numbers."""
    h = 2166136261
    for v in k:
        h = ((h ^ (int(v) & 0xffffffff)) * 16777619) & 0xffffffff
        h ^= h >> 13
    return (h * 2654435761 & 0xffffffff) / 2 ** 32


def noise(h, w, cell, seed):
    """Smooth value noise, 0..1."""
    g = np.array([[rnd(seed, y, x) for x in range(w // cell + 3)] for y in range(h // cell + 3)])
    yy, xx = np.mgrid[0:h, 0:w] / cell
    y0, x0 = yy.astype(int), xx.astype(int)
    fy, fx = yy - y0, xx - x0
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    return (g[y0, x0] * (1 - fx) + g[y0, x0 + 1] * fx) * (1 - fy) + (g[y0 + 1, x0] * (1 - fx) + g[y0 + 1, x0 + 1] * fx) * fy


def bayer(h, w):
    return np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]


def far(dx, dy):
    return np.sqrt(dx * dx + dy * dy)


class Wall:
    """Courses of stones: each pixel's colour (alb) and how it faces light from the upper right (rel, -1..1)."""

    def __init__(self, w, h):
        self.w, self.h, self.wrap = w, h, False
        self.alb = np.zeros((h, w, 3)) + JOINT
        self.rel = np.zeros((h, w)) - .55

    def courses(self, seed):
        y, c = -int(rnd(seed) * 4), 0
        while y < self.h:
            high = 11 + int(rnd(seed, c, 1) * 4)
            x, i = -int(rnd(seed, c, 2) * 6) - (8 if c % 2 else 0), 0
            while x < self.w:
                wide = 15 + int(rnd(seed, c, i, 3) * 17)
                self.stone(x, y, wide - 1, high - 1, (seed, c, i))
                x, i = x + wide, i + 1
            y, c = y + high, c + 1
        # weather: no two patches of the wall alike
        self.alb *= (.80 + .30 * noise(self.h, self.w, 46, seed + 5) + .14 * noise(self.h, self.w, 17, seed + 6))[..., None]

    def stone(self, x0, y0, w, h, key):
        r = lambda n: rnd(*key, n)
        col = np.array(STONES[int(r(10) * len(STONES))], float) * (.90 + .20 * r(11))
        out = r(12)  # some sit proud of the wall, some have sunk in
        deep = .10 if out > .93 else -.16 if out < .06 else 0
        col = col * (1 + deep * 1.4)
        chip, bite = int(r(13) * 14), 3 + int(r(18) * 2)  # a corner gone, on some
        crack, cx, lean = r(14) < .16, 3 + r(15) * max(1, w - 6), r(16) - .5
        for v in range(h):
            if crack:
                cx += lean + (rnd(*key, 17, v) - .5) * 2.2
            for u in range(w):
                x, y = x0 + u, y0 + v
                if self.wrap:
                    x %= self.w
                if not (0 <= x < self.w and 0 <= y < self.h):
                    continue
                if u in (0, w - 1) and v in (0, h - 1):
                    continue  # worn corners: the joint shows
                gone = (u if chip & 1 else w - 1 - u) + (v if chip & 2 else h - 1 - v) if chip < 4 else 99
                if gone < 2:
                    continue
                if gone < bite:
                    self.alb[y, x], self.rel[y, x] = col * .74, -.25
                    continue
                g = rnd(*key, 30, u // 2, v)  # grain runs sideways
                k = 1 + (.07 if g > .72 else -.07 if g < .25 else 0)
                if v == 0:
                    f = .85
                elif u == w - 1:
                    f = .55
                elif v == h - 1:
                    f = -.70
                elif u == 0:
                    f = -.38
                elif rnd(*key, 31, u, v) < .028:  # a pit, and the lip under it that catches the light
                    f = -.65
                elif rnd(*key, 31, u + 1, v - 1) < .028:
                    f = .45
                else:
                    f = .16 * (1 - 2 * v / h)  # rough stones bulge
                if crack and abs(u - cx) < .7 and v:
                    k, f = .55, -.8
                self.alb[y, x], self.rel[y, x] = col * k, f + deep

    def moss(self, seed, low):
        """Green in the joints and on the ledges, thicker towards the row `low`."""
        n = noise(self.h, self.w, 13, seed) * .65 + noise(self.h, self.w, 5, seed + 1) * .35
        for y in range(self.h):
            down = max(0.0, (y - low * .45) / (low * .55))
            for x in range(self.w):
                t = n[y, x] + .20 * down * down + (.10 if self.rel[y, x] <= -.5 else .03 if self.rel[y, x] > .5 else -.05)
                if t > .85:
                    g = rnd(seed, x, y, 7)
                    self.alb[y, x] = (62, 74, 38) if g > .6 else (48, 60, 34) if g > .2 else (78, 88, 44)
                    self.rel[y, x] = .25 if g > .6 else -.1


def lit(alb, rel, light, strength):
    """Stones under a light: faces towards it shine, the others stay dim."""
    return alb * np.asarray(light) * np.clip(1 + rel * strength, .1, 2.2)[..., None]


def levels(m, n):
    """0..1 in n steps with an ordered dither between them, like the game's other rays."""
    return np.clip(np.floor(m * n + bayer(*m.shape) * .96), 0, n)


def alpha(steps, n, most, dark):
    """The alpha (0..255) of steps 0..n, `most` at n. The game mixes in linear light, where half-strength light comes out too bright:
    these alphas look there as an even mix does here. dark: how bright what's under it is against the light (0..1)."""
    under = dark ** 2.2
    table = [((dark + (1 - dark) * most * i / n) ** 2.2 - under) / (1 - under) * 255 for i in range(n + 1)]
    return np.array([math.floor(a + .5) for a in table], float)[steps.astype(int)]


def picture(rgb, a=None):
    if a is None:
        return Image.fromarray(rgb.clip(0, 255).astype(np.uint8), "RGB")
    return Image.fromarray(np.dstack([np.where(a[..., None] > 0, rgb, 0), a]).clip(0, 255).astype(np.uint8), "RGBA")


def grow(m, n):
    for _ in range(n):
        p = np.pad(m, 1)
        m = p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    return m


class Hall:
    """The hall as it is at any hour: its stones, its windows and the floor."""

    def __init__(self, size):
        self.w, self.h, self.hero, self.floor = SIZES[size]
        side, self.ww, self.wh, self.top = WINDOWS[size]
        self.xs = (self.hero - side, self.hero + side)
        self.edge = self.h - (5 if size == "hall" else 6)  # the row the light on the floor ends at
        self.yy, self.xx = np.mgrid[0:self.h, 0:self.w].astype(float)
        wall = Wall(self.w, self.h)
        wall.courses(23)
        wall.moss(60, self.floor)
        self.alb, self.rel = wall.alb, wall.rel
        self.below = self.yy >= self.floor
        self.glow, self.panes = np.zeros((self.h, self.w)), []
        for x in self.xs:
            self.window(x, 13 if size == "hall" else 10)
        self.flags()

    def paint(self, where, col, rel):
        self.alb[where], self.rel[where] = col, rel

    def window(self, x, lattice):
        """A tall window with a pointed arch, in a frame of dressed stone, over a sill."""
        xx, yy, ww, wh, top = self.xx, self.yy, self.ww, self.wh, self.top
        r = ww * .95
        spring = top + r * .82  # where the arch starts
        head = (far(xx - (x + ww / 2 - r), yy - spring) <= r) & (far(xx - (x - ww / 2 + r), yy - spring) <= r) & (yy <= spring)
        glass = head | (abs(xx - x) <= ww / 2) & (yy > spring) & (yy < top + wh)
        reveal, ring = grow(glass, 2), grow(glass, 6)
        frame = ring & ~reveal & (yy < top + wh + 1)
        self.paint(frame, FRAME * .97, .15)
        self.rel[frame & ~grow(glass, 5)] = .55
        self.rel[frame & grow(glass, 3)] = -.35
        middle = top + ww * .8
        for y, col in zip(*np.nonzero(frame)):  # the frame's own joints: across its sides, fanning round the arch
            fan = math.atan2(y - middle, col - x) * 7 / math.pi
            if abs(fan - math.floor(fan + .5)) < .10 if y < middle else (y - top) % 9 == 0:
                self.alb[y, col], self.rel[y, col] = (52, 44, 40), -.6
        inner = reveal & ~glass
        self.paint(inner, (70, 60, 54), np.where(xx[inner] < x, .8, -.6))
        beside = abs(xx - x) <= ww / 2 + 8
        sill = beside & (yy >= top + wh) & (yy < top + wh + 5)
        self.paint(sill, FRAME * 1.04, .1)
        self.rel[sill & (yy < top + wh + 1)] = 1.0
        self.alb[beside & (yy >= top + wh + 5) & (yy < top + wh + 7)] *= .5
        u, v = xx - x, yy - top
        thick = glass & ((abs(u) < 1.1) | (abs(v - wh * .52) < 1))
        lead = thick | glass & (((u + v) % lattice < 1) | ((u - v) % lattice < 1))
        self.panes.append((glass, lead, thick))
        self.glow = np.maximum(self.glow, np.clip(1 - far((xx - x) / (ww * 1.7), (yy - top - wh * .5) / (wh * .95)), 0, 1))

    def flags(self):
        """The floor: flagstones running back to the wall, and a plinth along its foot."""
        depth = (self.yy - self.floor + 2) / (self.h - self.floor)
        rows = (0, .13, .32, .60, 1.05)
        for r in range(4):
            band = self.below & (depth >= rows[r]) & (depth < rows[r + 1])
            col = np.floor((self.xx - self.hero) / (.55 + depth) / 32 + (r % 2) * .5 + 40).astype(int)  # narrower further away
            tone = np.array([rnd(77, r, q) for q in range(90)])[np.clip(col, 0, 89)]
            self.paint(band, (FLAG * (.84 + .30 * tone)[..., None])[band], 0)
            gap, first = band & (col != np.roll(col, 1, 1)), band & ~np.roll(band, 1, 0)
            self.paint(gap, (40, 33, 30), -.5)
            self.paint(first, (44, 36, 32), -.4)
            self.rel[np.roll(first, 1, 0) & band & ~gap] = .5
        grain = np.array([[rnd(5, y, x // 2) for x in range(self.w)] for y in range(self.h)])
        self.alb[self.below] *= (1 + np.where(grain > .82, .09, np.where(grain < .14, -.10, 0)))[..., None][self.below]
        foot = (self.yy >= self.floor - 5) & ~self.below
        self.paint(foot, (92, 80, 72), 0)
        self.rel[foot & (self.yy < self.floor - 4)] = .9
        self.paint(foot & ((self.xx + 7) % 34 < 1), (44, 36, 32), -.5)

    def dark(self, L):
        """The hall out of the light: the hour's gloom, daylight spilling round each window, and what's outside."""
        across = (self.xx - self.hero) / min(self.w, 384) * 1.25  # 384: what a 16:9 screen shows of the wide one
        corner = np.clip((far(across, (self.yy - self.h * .5) / self.h) - .18) / .62, 0, 1)
        shade = 1 - .5 * corner * (.2 * corner + .8)
        up, down = self.floor - self.yy, self.yy - self.floor
        shade = shade * np.where(self.below, 1 - .25 * np.clip(down / (self.h - self.floor), 0, 1),
                                 1 - .22 * np.clip(1 - up / 14, 0, 1) - .28 * np.clip(1 - self.yy / 16, 0, 1))
        out = lit(self.alb, self.rel, np.array(L["amb"]) * .86, .55) * shade[..., None]
        spill = levels(self.glow * np.sqrt(self.glow) * .55, 7) / 7
        out *= 1 + spill[..., None] * np.array(L["sun"]) / 255 * 1.1
        high, low = np.array(L["sky"][0], float), np.array(L["sky"][1], float)
        sky = high + (low - high) * np.clip((self.yy - self.top) / self.wh + (bayer(self.h, self.w) - .5) * .25, 0, 1)[..., None]
        for glass, lead, thick in self.panes:
            out[glass] = sky[glass]
            out[lead] = sky[lead] * .34
            out[thick] = (40, 32, 32)
        return out

    def beam(self, n, L):
        """Window n's light, 0..1: (in the air, on the floor). Every bit of the glass sends a ray to its own spot on the floor (the top
        of the window lands nearest to us), and the air it crosses glows."""
        w, h, x, top, wh, lean = self.w, self.h, self.xs[n], self.top, self.wh, L["lean"]
        glass, lead, _ = self.panes[n]
        clear = glass & ~lead
        back = self.floor + 4
        px, slant = x - lean * (self.floor - top - wh) - 8, lean * wh * .62  # the patch's far edge, and how far it leans
        gy, gx = np.nonzero(clear)
        gx = np.repeat(gx, 4) + np.tile([-.25, .25, -.25, .25], len(gx))
        gy = np.repeat(gy, 4) + np.tile([-.25, -.25, .25, .25], len(gy))
        u, v = gx - x, 1 - (gy - top) / wh
        ex, ey = px + u * PATCH - v * slant, back + v * (self.edge - back)
        air, steps = np.zeros(h * w), 150
        for i in range(steps):
            t = (i + .5) / steps
            X, Y = np.floor(gx + (ex - gx) * t + .5).astype(int), np.floor(gy + (ey - gy) * t + .5).astype(int)
            ok = (X >= 0) & (X < w) & (Y >= 0) & (Y < h)
            air += np.bincount(Y[ok] * w + X[ok], minlength=h * w) * (1 - .45 * t)
        p = np.pad(air.reshape(h, w), 1, "edge")
        air = (p[1:-1, :-2] + 2 * p[1:-1, 1:-1] + p[1:-1, 2:] + p[:-2, 1:-1] + p[2:, 1:-1]) / 6
        some = np.sort(air[air > 0])
        air = np.sqrt(np.clip(air / some[int(len(some) * .97)], 0, 1))
        air = air * np.sqrt(air) * .86
        air[glass] *= .2
        v = (self.yy - back) / (self.edge - back)  # the patch: the window's own shape, leads and all
        sx = np.floor((self.xx - px + v * slant) / PATCH + x + .5).astype(int)
        sy = np.floor(top + (1 - v) * wh + .5).astype(int)
        inside = (v >= 0) & (v <= 1) & (sx >= 0) & (sx < w)
        pool = np.where(clear, 1.0, np.where(glass, .45, 0))[np.clip(sy, 0, h - 1), np.clip(sx, 0, w - 1)] * inside
        return air * L["power"], np.where(self.below, np.maximum(air * .55, pool), air) * L["power"]


def build(size):
    """One size at every look, to Art/MenuScene."""
    hall, d = Hall(size), os.path.join(ART, "MenuScene")
    os.makedirs(d, exist_ok=True)
    for look, L in LOOKS.items():
        name, sun = os.path.join(d, size + "_" + look), np.array(L["sun"], float)
        picture(hall.dark(L)).save(name + ".png", optimize=True)
        bright = lit(hall.alb, hall.rel, sun / 255 * 1.22, .62) + np.where(hall.below, .10, 1)[..., None] * sun * .22
        for n in (0, 1):
            air, light = hall.beam(n, L)
            picture(bright, alpha(levels(np.clip(light, 0, 1) * .92, 9), 9, 1, .25)).save(name + "_%d.png" % n, optimize=True)
        haze = np.floor(np.clip(air, 0, 1) * 6 + .5)  # undithered, so it doesn't speckle the adventurer
        picture(np.zeros((hall.h, hall.w, 3)) + sun, alpha(haze, 6, .20, .12)).save(name + "_haze.png", optimize=True)


def tile(w=192, h=96, seed=31):
    """A piece of the wall that repeats both ways: eight courses, joints staggered."""
    wall = Wall(w, h)
    wall.wrap = True
    for c in range(h // 12):
        x, left, i = c * 11 + int(rnd(seed, c, 1) * 6), w, 0
        while left:
            wide = 16 + int(rnd(seed, c, i, 2) * 16)
            wide = left if left < 32 else min(wide, left - 16)  # the last ones fill the course
            wall.stone(x, c * 12, wide - 1, 11, (seed, c, i))
            x, left, i = x + wide, left - wide, i + 1
    return picture(lit(wall.alb, wall.rel, (1, 1, 1), .5), np.full((h, w), 255.0))
