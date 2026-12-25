"""Kit for living_trees.py: trees big enough to have branches, bark and leaves, and the frame (light, bloom, water, dither).
The canvas is the node backdrop, 432x150; noise, terrain and pens are the combat areas' (living_combat.py), which draw on
its V: living_trees.frames sets that to this canvas and puts it back.
Only + - * / sqrt floor on numpy arrays, so the art check matches on any CPU (dsin, datan2, dexp for the rest)."""

import math
import random
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import living_combat as lc
from .backdrop_kit import FEATHER
from .living_combat import V, Over, Pen, arr, c, dexp, fbm, flow, noise, peaks, ridge, sin, smooth  # noqa: F401
from .living_combat_scenes import clouds, disc, mist  # noqa: F401

W, H, TAU, N, FPS, LEVELS = 432, 150, math.tau, 48, 12, 15
YY, XX = np.mgrid[0:H, 0:W].astype(np.float64)
WATER = (1, 2, 3)  # painted where the water is: frame() puts the reflection there


def ramp(s):
    return [c("#" + x) for x in s.split()]


def mixc(a, b, k):
    return tuple(int(x + (y - x) * k) for x, y in zip(c(a), c(b)))


# ------------------------------------------------------------------ trees: sprites (image, trunk's middle x), base at the foot

def limb(d, x0, y0, x1, y1, w0, w1, bark, rng, bend=0.0):
    """A trunk or bough from (x0, y0) to (x1, y1), lit from the left, streaked."""
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    flat = abs(x1 - x0) > abs(y1 - y0)
    ph = rng.random() * 9
    for i in range(n + 1):
        k = i / n
        x = x0 + (x1 - x0) * k + (0 if flat else bend * math.sin(k * math.pi))
        y = y0 + (y1 - y0) * k + (bend * math.sin(k * math.pi) if flat else 0)
        w = max(1, w0 + (w1 - w0) * k)
        m = max(1, int(round(w)))
        for j in range(m):
            q = (j + .5) / m
            v = (.95 - q * .95) * (len(bark) - 1)
            s = math.sin(j * 2.4 + ph + 1.3 * math.sin((i + j) * .13)) + .6 * math.sin(i * .5 + j * 1.9)
            v += (.9 if s > 1.05 else -1.0 if s < -.7 else 0) * (m > 3)
            col = bark[max(0, min(len(bark) - 1, int(v + .5)))]
            d.point((x, y - m / 2 + j) if flat else (x - m / 2 + j, y), fill=col + (255,))


def roots(d, x, y, w, bark, rng, n=5, reach=1.0):
    for i in range(n):
        u = (i / (n - 1) - .5) * 2
        limb(d, x + u * w * .35, y - w * .35, x + u * w * reach, y + abs(u) * -1 + 1, max(1, w * .22), 1, bark[:-1] if u > 0 else bark, rng)


def leaves(d, lumps, leaf, rng, r=(2.6, 4.4), dens=1.15, light=(-.5, -.8), spark=.10):
    """Lumps of foliage made of leafy dabs, each with a lit top and a dark foot. lumps: (cx, cy, rx, ry), back to front."""
    top = min(a[1] - a[3] for a in lumps)
    bot = max(a[1] + a[3] for a in lumps)
    for cx, cy, rx, ry in lumps:
        n = max(5, int(dens * math.pi * rx * ry / (sum(r) / 2) ** 2))
        pts = []
        for _ in range(n):
            a, q = rng.random() * TAU, math.sqrt(rng.random())
            pts.append((math.sin(a) * q, math.cos(a) * q))
        for nx, ny in sorted(pts, key=lambda p: p[1]):
            x, y, s = cx + nx * rx, cy + ny * ry, rng.uniform(*r)
            v = .46 + .40 * (nx * light[0] + ny * light[1]) - .16 * ((y - top) / max(1, bot - top) - .5) + rng.uniform(-.09, .09)
            k = max(0, min(len(leaf) - 1, int(v * len(leaf))))
            d.ellipse((x - s, y - s * .75 + 1, x + s, y + s * .75 + 1), fill=leaf[max(0, k - 1)] + (255,))
            d.ellipse((x - s, y - s * .75, x + s - 1, y + s * .5), fill=leaf[k] + (255,))
            hi = leaf[min(len(leaf) - 1, k + 1)] + (255,)
            if v > .36:
                d.line((x - s * .6, y - s * .5, x + s * .1, y - s * .7), fill=hi)
                d.point((x - s * .8, y - s * .1), fill=hi)
            if rng.random() < spark and v > .5:
                d.point((x + rng.randint(-2, 2), y - 1), fill=leaf[-1] + (255,))


def _new(w, h):
    im = Image.new("RGBA", (int(w), int(h) + 1))
    return im, ImageDraw.Draw(im)


SHAPES = {  # crown lumps, in tree heights from the foot (x, y up, rx, ry), back to front
    "round": [(.0, .72, .24, .20), (-.20, .60, .15, .12), (.21, .61, .15, .12), (-.12, .78, .16, .13), (.13, .78, .15, .13), (0, .88, .14, .10), (.02, .62, .17, .11)],
    "oak": [(0, .70, .34, .18), (-.40, .54, .16, .10), (.41, .55, .16, .10), (-.27, .66, .19, .13), (.28, .67, .19, .13), (-.14, .82, .19, .13),
            (.15, .83, .18, .13), (0, .91, .14, .08), (-.13, .57, .15, .09), (.15, .56, .15, .09)],
    "maple": [(0, .72, .26, .17), (-.33, .55, .15, .07), (.34, .58, .15, .07), (-.22, .68, .17, .09), (.21, .71, .17, .09), (-.05, .60, .15, .07), (-.10, .82, .16, .09), (.11, .85, .14, .08), (0, .94, .10, .05)],
    "birch": [(.02, .74, .12, .20), (-.11, .58, .09, .08), (.12, .62, .09, .09), (-.09, .72, .10, .10), (.09, .77, .10, .10), (-.02, .88, .09, .10)],
    "elder": [(-.44, .66, .15, .06), (.46, .70, .15, .06), (0, .74, .24, .08), (-.24, .77, .19, .08), (.25, .80, .18, .08), (0, .88, .20, .09)],
    "hickory": [(0, .70, .21, .20), (-.20, .54, .13, .09), (.21, .58, .13, .09), (-.17, .70, .14, .11), (.17, .74, .14, .11), (-.07, .86, .14, .10), (.08, .91, .11, .07), (.02, .56, .15, .09)],
    "mahogany": [(0, .80, .30, .10), (-.33, .69, .16, .07), (.34, .72, .16, .07), (-.20, .81, .18, .08), (.21, .84, .18, .08), (0, .91, .20, .07), (.03, .71, .17, .06)],
    "ebony": [(0, .82, .32, .05), (-.36, .69, .19, .045), (.38, .73, .19, .045), (-.18, .85, .23, .05), (.20, .88, .22, .05), (0, .94, .19, .04)],
}


@lru_cache(None)
def broad(shape, h, leaf, bark, seed=1, tw=.10, fork=.36, dab=(2.6, 4.4)):
    """An oak, maple, birch, elder or plain round tree, h px tall."""
    rng, (im, d) = random.Random("%s%s%s" % (shape, h, seed)), _new(h * 1.5, h)
    x, y, w, leaf, bark = im.width // 2, h, max(2, h * tw), ramp(leaf), ramp(bark)
    lumps = [(x + (a + rng.uniform(-.02, .02)) * h, y - (b + rng.uniform(-.015, .015)) * h, rx * h, ry * h) for a, b, rx, ry in SHAPES[shape]]
    if shape == "birch":
        limb(d, x, y, x + h * .02, y - h * .86, w, 1, bark, rng, h * .015)
        for i in range(int(h * .8 / 4)):
            yy, xx = y - 2 - rng.random() * h * .7, x - w / 2 + rng.random() * w * .6
            d.line((xx, yy, xx + rng.randint(1, max(1, int(w * .5))), yy), fill=(44, 40, 46, 255))
    elif shape == "elder":
        for s, ph in ((-1, 0), (1, 1)):  # two trunks wound round each other
            for i in range(int(h * .56)):
                k = i / (h * .56)
                xx = x + s * w * .42 * math.cos(k * 5.2) * (1 - k * .3)
                limb(d, xx, y - i, xx + .4, y - i - .5, w * (.62 - .2 * k), w * (.6 - .2 * k), bark, random.Random(int(s * 5)))
        roots(d, x, y, w * 1.4, bark, rng, 7, 1.3)
        for a, b, rx, ry in lumps[:5]:
            limb(d, x, y - h * .52, a, b + ry * .3, w * .34, 1, bark, rng, (a - x) * -.16)
    else:
        if w > 4:  # a mahogany stands on roots like walls
            roots(d, x, y, w, bark, rng, *((7, 1.9) if shape == "mahogany" else ()))
        limb(d, x, y, x, y - h * (fork + .16), w, w * .7, bark, rng, rng.uniform(-.02, .02) * h)
        for a, b, rx, ry in lumps[1:6]:
            limb(d, x, y - h * fork, a, b, max(1.4, w * .42), 1, bark, rng, (a - x) * -.12)
    leaves(d, lumps, leaf, rng, dab)
    return im, x


@lru_cache(None)
def willow(h, leaf, bark, seed=1, spread=.52):
    """(body, x), and its hanging strands as their own sprite the same size (they swing on their own)."""
    rng, (im, d) = random.Random("willow%s%s" % (h, seed)), _new(h * 1.6, h * 1.12)
    x, y, w = im.width // 2, h, h * .12
    lf, bk = ramp(leaf), ramp(bark)
    limb(d, x - h * .02, y, x + h * .03, y - h * .5, w, w * .7, bk, rng, -h * .05)
    roots(d, x - h * .02, y, w, bk, rng, 5, 1.1)
    for a, b in ((-.32, .72), (.34, .74), (-.12, .86), (.16, .88)):
        limb(d, x + h * .02, y - h * .46, x + a * h, y - b * h, w * .4, 1, bk, rng, -a * h * .1)
    lumps = [(x, y - h * .80, h * .34, h * .17), (x - h * .30, y - h * .72, h * .19, h * .12), (x + h * .31, y - h * .73, h * .19, h * .12),
             (x - h * .13, y - h * .87, h * .19, h * .11), (x + h * .14, y - h * .88, h * .19, h * .10)]
    leaves(d, lumps, lf, rng, (2.4, 3.8))
    st = Image.new("RGBA", im.size)
    d = ImageDraw.Draw(st)
    for depth in (0, 1, 2):
        for xx in range(int(x - h * spread), int(x + h * spread), 2 if depth else 1):
            e = (xx - x) / (h * spread)
            if rng.random() < (.25 if depth else .1) or (depth and abs(e) < .10):
                continue
            y0 = y - h * (.70 + .16 * math.sqrt(max(0, 1 - e * e))) + rng.uniform(0, h * .16)
            bunch = .5 + .5 * math.sin(xx * .42 + depth * 2) + .4 * math.sin(xx * .17 + seed)
            ln = h * (.16 + .30 * abs(e) ** .7 + .13 * bunch) * rng.uniform(.8, 1.1) * (1 - .12 * depth)
            k = min(len(lf) - 1, max(0, depth + (1 if e < -.1 else 0) + rng.choice((-1, 0, 0, 1))))
            for i in range(int(ln)):
                if (i + xx) % 6 != 5:
                    kk = min(len(lf) - 1, k + (1 if (i * 7 + xx * 3) % 11 == 0 else 0)) if i < ln * .8 else max(0, k - 1)
                    d.point((xx + e * i * .10, y0 + i), fill=lf[kk] + (255,))
    return im, x, st


@lru_cache(None)
def yew(h, leaf, bark, seed=1, wide=.36, tw=.10, low=.16):
    """A dense yew: drooping skirts of needles, one over the next."""
    rng, (im, d) = random.Random("yew%s%s" % (h, seed)), _new(h * 1.1, h)
    x, y, w = im.width // 2, h, max(2, h * tw)
    lf, bk = ramp(leaf), ramp(bark)
    if w > 4:
        roots(d, x, y, w, bk, rng)
    limb(d, x, y, x, y - h * .5, w, w * .6, bk, rng)
    n = max(5, int(h / 10))
    for i in range(n):
        k = i / (n - 1)
        y0, ww = y - h * (low + .70 * k), h * wide * (1 - k * .84) * rng.uniform(.90, 1.08)
        th = h * (.22 - .08 * k)
        jag = [rng.uniform(-1, 1) for _ in range(400)]
        for xx in range(int(-ww), int(ww) + 1):
            q = xx / ww
            bough = abs(math.sin(xx * (.42 if h > 60 else .8) + i * 1.7))  # separate boughs along the skirt
            foot = y0 + abs(q) ** 1.6 * th * .30 + (bough * 3.4 - 1.5 + jag[(xx + 200) % 400]) * min(1, h / 70)
            head = y0 - th * (1 - abs(q) ** .75)
            for yy in range(int(head), int(foot) + 1):
                u = (yy - (foot - th * .62)) / (th * .62)  # each skirt: a bright shoulder, a dark foot
                v = .80 - .62 * max(0, u) - .16 * q + .18 * (bough - .5) + rng.uniform(-.10, .10) - (.22 if u < -.25 else 0)
                d.point((x + xx, yy), fill=lf[max(0, min(len(lf) - 1, int(v * len(lf))))] + (255,))
    d.line((x, y - h, x, y - h * .9), fill=lf[2] + (255,))
    return im, x


@lru_cache(None)
def iron(h, leaf, bark, seed=1, wide=.20):
    """An ironwood: blades of dark metal round a riveted column, a bright edge on each."""
    rng, (im, d) = random.Random("iron%s%s" % (h, seed)), _new(h * .8, h)
    x, y, w = im.width // 2, h, max(2, h * .085)
    lf, bk = ramp(leaf), ramp(bark)
    if w > 4:
        roots(d, x, y, w, bk, rng, 5, 1.2)
    limb(d, x, y, x, y - h * .92, w, 1, bk, rng)
    n = max(6, int(h / 9))
    for i in range(n):  # blades swept up like drawn swords, left and right by turns
        k = i / (n - 1)
        for s in (-1, 1):
            y0 = y - h * (.22 + .66 * k) + rng.uniform(-1.5, 1.5) * (h > 50)
            ww = h * wide * 1.25 * (1 - .74 * k) * rng.uniform(.72, 1.12)
            th, up = max(1.6, h * .05 * (1 - .4 * k)), ww * rng.uniform(.38, .62)
            tip, mid = (x + s * ww, y0 - up), (x + s * ww * .58, y0 - up * .28)
            d.polygon([(x, y0 - th), (mid[0], mid[1] - th * .7), tip, (mid[0], mid[1] + th * .8), (x, y0 + th * .9)], fill=lf[3 if s < 0 else 2] + (255,))
            d.polygon([(x, y0), mid, tip, (mid[0], mid[1] + th * .8), (x, y0 + th * .9)], fill=lf[1] + (255,))
            d.line([(x, y0 - th), (mid[0], mid[1] - th * .7), tip], fill=lf[4 if s < 0 else 3] + (255,))
            if h > 70 and rng.random() < .4:
                d.line((mid[0], mid[1], mid[0] + s, mid[1] + th * .7), fill=(190, 104, 58, 255))  # rust
    d.line((x, y - h, x, y - h * .88), fill=lf[4] + (255,))
    return im, x


@lru_cache(None)
def fir(h, leaf, bark, seed=1, wide=.23, tw=.05, low=.12):
    """A pine: tier over tier of boughs, dark where the tier above shades them and bright at their drooping tips, lit from
    the left; the trunk shows at the foot."""
    rng, (im, d) = random.Random("fir%s%s" % (h, seed)), _new(h * wide * 2.4 + 12, h)
    x, y, w = im.width // 2, h, max(2, h * tw)
    lf, bk = ramp(leaf), ramp(bark)
    top = len(lf) - 1
    if w > 4:
        roots(d, x, y, w, bk, rng, 5, 1.2)
    limb(d, x, y, x, y - h * .8, w, 1, bk, rng)
    n = max(5, int(h / 10.5))
    for i in range(n):  # from the skirt up, each tier over the one below
        k = i / (n - 1)
        full = h * wide * (1 - k) ** .85 + 1.2
        y0, th = y - h * (low + (.92 - low) * k), max(h * (.20 - .09 * k), h * .80 / n * 1.25)
        side = [full * rng.uniform(.84, 1.10) for _ in range(2)]
        bw = max(2.6, min(9, full * .36))  # a bough's width
        ph, tips = rng.random() * 9, [rng.uniform(.55, 1.15) for _ in range(64)]
        for xx in range(-int(side[0]), int(side[1]) + 1):
            q = xx / side[xx > 0]
            u = xx / bw + ph + 32
            tri = 1 - abs(2 * (u % 1) - 1)
            tip = tri * tips[int(u) % 64]
            head = y0 - th * (1 - abs(q) ** .9) + th * .34 * abs(q) ** 4  # the ends droop to a point
            foot = y0 + th * (.10 + .16 * abs(q) ** 2) + tip * th * .46 * (1 - .5 * abs(q) ** 3) - th * .10
            for yy in range(int(head), int(foot + .5) + 1):
                r = max(0.0, min(1.0, (yy - head) / max(1.0, foot - head)))
                v = .03 + .74 * r ** 1.6 - .20 * q + .16 * (tri - .5) + (.10 if ((xx * (1 if xx > 0 else -1) - yy) % 3 == 0) else 0) + rng.uniform(-.05, .05)
                d.point((x + xx, yy), fill=lf[max(0, min(top, int(v * (top + 1))))] + (255,))
    d.line((x, y - h, x, y - h * .90), fill=lf[top - 1] + (255,))
    d.line((x - 1, y - h * .96, x - 1, y - h * .86), fill=lf[top - 2] + (255,))
    d.line((x + 1, y - h * .95, x + 1, y - h * .86), fill=lf[1] + (255,))
    return im, x


@lru_cache(None)
def palm(h, leaf, bark, seed=1, lean=.16):
    """A palm bent by the sea wind: a ringed trunk, a burst of drooping fronds, a few nuts under it."""
    rng, (im, d) = random.Random("palm%s%s" % (h, seed)), _new(h * 1.3, h * 1.16)
    x, y, lf, bk = im.width // 2, im.height - 1, ramp(leaf), ramp(bark)
    n, tx, ty = int(h * .80), x + lean * h, y - h * .80
    for i in range(n + 1):
        k = i / n
        xx, w = x + lean * h * k ** 1.7, max(2, h * (.075 - .040 * k) + (h * .05 * max(0, .08 - k) / .08))
        m = int(round(w))
        for j in range(m):
            v = (.95 - .95 * (j + .5) / m) * (len(bk) - 1) - (1.1 if i % 5 == 0 else -.5 if i % 5 == 1 else 0)
            d.point((xx - m / 2 + j, y - i), fill=bk[max(0, min(len(bk) - 1, int(v + .5)))] + (255,))
    top = len(lf) - 1
    for q, a in enumerate((-.96, .98, -.46, .50, -.74, .78, -1.04, 1.0, -.24, .30, -.62, .66)):  # back to front; a: how far out it reaches
        L, s = h * rng.uniform(.37, .43), 1 if a > 0 else -1
        up, drop = h * (.34 - .22 * abs(a)) * rng.uniform(.9, 1.1), h * (.16 + .20 * abs(a)) * rng.uniform(.85, 1.15)
        at = lambda k: (tx + a * L * math.sin(k * 1.4) + s * h * .03 * k, ty - up * math.sin(k * 2.2) + drop * k * k)
        m = int(L * 1.5)
        for i in range(1, m + 1):
            k = i / m
            (x0, y0), (x1, y1) = at(k - 1 / m), at(k)
            e = math.sqrt((x1 - x0) ** 2 + (y1 - y0) ** 2) or 1
            ux, uy, ln = (x1 - x0) / e, (y1 - y0) / e, h * .105 * math.sin(min(1, k * .95 + .10) * math.pi) ** .5
            for w in (-1, 1):  # leaflets swept back off both sides of the rib, hanging a little
                if (i + (w > 0)) % 2:
                    continue
                ex, ey = x1 + (ux * .62 - uy * .74 * w) * ln, y1 + (uy * .62 + ux * .74 * w + .30) * ln
                under = (ey > y1) == (uy > -.5)
                v = (.24 if under else .52) + .025 * q - .13 * a - .08 * k + rng.uniform(-.07, .07)
                d.line((x1, y1, ex, ey), fill=lf[max(0, min(top, int(v * (top + 1))))] + (255,))
            d.line((x0, y0, x1, y1), fill=lf[max(1, min(top, 2 + (q > 5)))] + (255,))
    for a, b in ((-3, 2), (2, 1), (-1, 4)):
        s = max(1.4, h * .020)
        d.ellipse((tx + a * h / 100 - s, ty + b - s, tx + a * h / 100 + s, ty + b + s), fill=bk[1] + (255,))
        d.point((tx + a * h / 100 - 1, ty + b - 1), fill=bk[-1] + (255,))
    return im, x


def bole(d, x, y, w, up, feet, bark, rng):
    """The foot of a great tree, over the trunk it carries on from (same streaks, lit from the left): it swells into the
    roots instead of standing on them. (x, y): the middle of the ground line; w: the trunk's width there; up: where the
    swelling starts; feet: (reach from the middle, how far below y it ends, thickness), back to front."""
    for a, b, th in feet:
        n = int(abs(a)) + 1
        for i in range(n + 1):  # a root: out of the swelling, down and along the ground
            q = i / n
            px, py = x + a * q, y - up * .62 * (1 - q) ** 2.6 + b * q
            t0 = max(1.0, th * (1 - q) ** .7 * (1 + .12 * math.sin(i * .5)))
            for j in range(int(t0 * 1.6) + 1):
                v = (.92 - .95 * j / (t0 * 1.6 + .01) - (.16 if a > 0 else 0)) * (len(bark) - 1)
                v += -.8 if math.sin(j * 2.1 + 1.2 * math.sin(i * .12)) < -.75 else 0
                d.point((px, py - t0 * .6 + j), fill=bark[max(0, min(len(bark) - 1, int(v + .5)))] + (255,))
    ph = rng.random() * 9
    for i in range(int(up) + 1):
        k = i / up
        hw = w / 2 + w * .72 * k ** 2.4
        m = int(hw * 2)
        for j in range(m + 1):
            u = j / max(1, m)
            if k > .82 and math.sin(u * 15.5 + 1.1) < (k - .82) * 9 - 1.0:  # the ground shows between the roots
                continue
            g = (u - .5) * w  # the streaks run down the trunk and splay with it
            s = math.sin(g * 2.4 + ph + 1.1 * math.sin(i * .13)) + .6 * math.sin(i * .5 + g * 1.9)
            v = (.95 - u * .95) * (len(bark) - 1) + (.9 if s > 1.05 else -1.0 if s < -.7 else 0)
            d.point((x - hw + j, y - up + i), fill=bark[max(0, min(len(bark) - 1, int(v + .5)))] + (255,))


def rimmed(im, col, dx=-1, dy=-1, k=.8):
    """The edges that face the light take its colour."""
    a = np.asarray(im).astype(np.float64).copy()
    s = a[..., 3] > 0
    e = s.copy()
    for n in (1, 3, 5):  # open air that way, not a gap between two lumps
        e &= ~np.roll(np.roll(s, -dy * n, 0), -dx * n, 1)
    a[e, :3] += (arr(col) - a[e, :3]) * k
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def hazed(im, col, k):
    a = np.asarray(im).astype(np.float64).copy()
    a[..., :3] += (arr(col) - a[..., :3]) * k
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def swayed(im, amp, t, ph=0.0, hang=False):
    """Rows leaning with the wind: the top most, or (hang) the bottom."""
    a = np.asarray(im)
    h, w = a.shape[:2]
    y, x = np.mgrid[0:h, 0:w]
    k = (y / h if hang else 1 - y / h) ** 2
    wave = .6 * math.sin(TAU * (t + ph)) + .4 * lc.dsin(TAU * (t * 2 + ph * 2) - x * (.09 if hang else .02) + y * .03)
    s = np.floor(amp * k * wave + .5).astype(int)
    sx = x - s
    out = a[y, np.clip(sx, 0, w - 1)].copy()
    out[(sx < 0) | (sx >= w)] = 0
    return Image.fromarray(out, "RGBA")


class P(Pen):
    """The combat pen, able to stamp sprites too."""

    def copy(self):
        return P(self.img.copy(), self.em.copy(), self.ca.copy())

    def stamp(self, im, x, y, lit=1.0, em=0.0):
        """im's top-left at (x, y); em: how much of its own light it has."""
        m = im.getchannel("A").point(lambda v: 255 if v > 90 else 0)
        x, y = int(x) - V.x0, int(y) - V.y0
        self.img.paste(im.convert("RGB"), (x, y), m)
        self.em.paste(int(em * 255), (x, y, x + im.width, y + im.height), m)
        self.ca.paste(int(max(lit, .004) * 255), (x, y, x + im.width, y + im.height), m)

    def tree(self, tr, x, base, lit=1.0, flip=False, em=0.0):
        im, half = tr[0], tr[1]
        if flip:
            im, half = im.transpose(Image.FLIP_LEFT_RIGHT), im.width - 1 - half
        self.stamp(im, x - half, base - im.height + 1, lit, em)


def ground(p, top, dark, light, seed, rim=None, lit=1.0, tex=(60, 6), haze=None, rough=.9, slope=.6, sun=-1):
    lc.terrain(p, top, dark, light, lit, seed, sun, tex, rough, slope, rim, V.h, haze)


def grass(p, rng, n, y0, y1, cols, h=(2, 5), lit=1.0, x0=0, x1=None, keep=None):
    x1 = V.w if x1 is None else x1
    for y in sorted(rng.randint(y0, y1) for _ in range(n)):
        x, k = rng.randint(x0, x1), rng.randint(*h)
        if keep and keep(x, y):
            continue
        p.line([(x, y), (x + rng.choice((-1, 0, 0, 1)), y - k)], rng.choice(cols), 0, lit)


def fern(p, x, y, s, col, hi, lit=1.0):
    for a in (-1, -.6, -.2, .25, .65, 1):
        px, py = x, y
        for i in range(1, s + 1):
            k = i / s
            nx, ny = x + a * s * k, y - s * (1 - abs(a) * .5) * math.sin(k * 2.2) * .95
            p.line([(px, py), (nx, ny)], col, 0, lit)
            if i % 2 == 0:
                p.line([(nx, ny), (nx + (1 if a > 0 else -1), ny + 2)], hi if a < 0 else col, 0, lit)
            px, py = nx, ny


def rays(rgb, x, y, col, amount, t, seed=0, n=26, reach=300, soft=.5):
    """Sunbeams fanning out from (x, y), sliding slowly."""
    a = lc.datan2(V.Y - y, V.X - x) / TAU % 1
    b = .5 + .5 * lc.dsin(a * TAU * n + seed) * lc.dsin(a * TAU * (n // 2 - 2) + seed * 2 + TAU * t) + .35 * lc.dsin(a * TAU * (n + 11) - TAU * t)
    d = np.sqrt((V.X - x) ** 2 + (V.Y - y) ** 2)
    k = np.clip((b - soft) * 1.6, 0, 1) * np.clip(1 - d / reach, 0, 1) * np.clip(d / 24, 0, 1)
    return rgb + arr(col) * (k * amount)[..., None]


def shafts(rgb, col, amount, t, xs, slant=.45, floor=132):
    """Slanting shafts from the canopy. xs: (x at the top, half width)."""
    for i, (x, w) in enumerate(xs):
        q = np.clip(1 - np.abs(V.X - (x + V.Y * slant)) / (w * (1 + V.Y / 130)), 0, 1)
        k = smooth(0, .6, q) * (.7 + .3 * math.sin(TAU * (t + i * .29))) * np.clip(1.1 - V.Y / floor * .55, 0, 1) * np.clip((floor + 14 - V.Y) / 14, 0, 1)
        rgb = rgb + arr(col) * (k * amount)[..., None]
    return rgb


class Shifted:
    """ImageDraw for a view that doesn't start at (0, 0): the scene's own coordinates."""

    def __init__(self, img):
        self.d = ImageDraw.Draw(img)

    def __getattr__(self, name):
        def draw(at, *a, **kw):
            flat = [v for q in at for v in q] if isinstance(at[0], (tuple, list)) else at
            return getattr(self.d, name)([v - (V.y0 if i % 2 else V.x0) for i, v in enumerate(flat)], *a, **kw)
        return draw


class Scene:
    """build(p): what stands still; dyn(p, t): what moves; sky, lights, air (over the lit scene), post (sparks)."""
    amb = (.7, .7, .7)
    bloom = .8
    shore = None        # the water's top edge: what is above is mirrored below it
    water = ("#28506a", .45)

    def __init__(self, name):
        self.name, self.rng, self.p, self.stars = name, random.Random("fancy-" + name), P(), []
        self.build(self.p)

    grad = lc.Scene.grad
    star_field = lc.Scene.star_field

    def add_stars(self, n, y1):
        r = self.rng
        self.stars = [(r.uniform(0, W), r.uniform(0, y1), r.random(), r.random()) for _ in range(n)]

    def dyn(self, p, t): pass
    def lights(self, t): return []
    def air(self, rgb, L, t): return rgb
    def post(self, d, t): pass
    def ripple(self, rgb, t): return rgb

    def frame(self, t):
        p = self.p.copy()
        self.dyn(p, t)
        a, em, ca = (np.asarray(i).astype(np.float64) for i in (p.img, p.em, p.ca))
        wet = (a == np.array(WATER)).all(-1) & (ca > 0)
        em, ca = em[..., None] / 255, ca[..., None] / 255
        L, glow = V.zeros() + np.array(self.amb), V.zeros()
        fL = L.copy()
        for x, y, rx, ry, col, k, g in self.lights(t):
            q = np.clip(1 - np.sqrt(((V.X - x) / rx) ** 2 + ((V.Y - y) / ry) ** 2), 0, 1)
            fL += (q * q * k)[..., None] * np.array(col)
            glow += (q * q * q * g * 255)[..., None] * np.array(col)
        L = L + (fL - L) * ca
        rgb = np.where((ca > 0) | (em > 0), a * L * (1 - em) + a * 1.08 * em, self.sky(t))
        src = Image.fromarray(np.clip(a * em, 0, 255).astype(np.uint8))
        for r, k in ((2, .5), (8, 1.0)):
            rgb = rgb + np.asarray(src.filter(ImageFilter.GaussianBlur(r))).astype(np.float64) * k * self.bloom * (1 - em * .7)
        rgb = rgb + glow
        if self.shore is not None and wet.any():
            dep = np.clip(V.Y - self.shore, 0, 99)
            wob = np.floor((1 + dep * .07) * lc.dsin(V.Y * 1.3 - TAU * t * 2 + 2 * lc.dsin(V.X * .05 + TAU * t)) + .5).astype(int)
            up = np.clip(2 * self.shore - V.Y.astype(int) - 1 - (dep * .15).astype(int) - V.y0, 0, V.h - 1).astype(int)
            col, k = self.water
            k = np.clip(k + dep / 160, 0, .9)[..., None]
            ref = rgb[up, np.clip(V.X.astype(int) + wob - V.x0, 0, V.w - 1)]
            ref = ref * (1 - k) + arr(col) * k * np.clip(fL, .3, 1.5)
            gl = (lc.dsin(V.X * .16 + V.Y * 1.9 + TAU * t) + lc.dsin(V.X * .07 - V.Y * 2.3 - TAU * t * 2) > 1.72)[..., None]
            ref = ref + gl * 46.0
            rgb = np.where(wet[..., None], self.ripple(ref, t), rgb)
        rgb = self.air(rgb, fL, t)
        out = Image.fromarray((np.clip(np.floor(np.clip(rgb, 0, 255) / 255 * LEVELS + V.dither + .5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8))
        self.post(Shifted(out) if V.x0 or V.y0 else ImageDraw.Draw(out), t)
        return out


def feather(img):
    x, y = V.X - V.x0, V.Y - V.y0
    e = np.clip(np.minimum(np.minimum(x, y), np.minimum(V.w - 1 - x, V.h - 1 - y)) / FEATHER, 0, 1)
    img = img.convert("RGBA")
    img.putalpha(Image.fromarray(((e * e * (3 - 2 * e)) * 255).astype(np.uint8)))
    return img
