"""What grows and lives in Foraging's 13 plant scenes (day.py, deep.py): sprites and small drawings on the trees' kit
(Tools/ArtGen/art/living_trees_kit.py). A sprite is (image, its foot's x), as the kit's trees, so p.tree stands it on the
ground. Only + - * / sqrt floor on numpy arrays, so the art check would match on any CPU."""

import math
import os
import random
import sys
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Tools", "ArtGen"))
from art import living_combat as lc  # noqa: E402,F401
from art.living_trees import OAKB, birds, falling, fireflies, flowers, woods  # noqa: E402,F401
from art.living_trees_kit import *  # noqa: E402,F401,F403
from art.living_trees_kit import _new, ramp  # noqa: E402,F401

GREEN = "24501f 3a7029 5a9636 86bc48 bce070"        # broad leaves in the sun
HEDGE = "1c4428 2e6434 4a8a3c 78b44c b0d868"
TREES = "24583a 387a40 5c9c48 8cc05c c0e080"
ROSY = "3c5830 5c7c38 8ca048 c4b85c f0d880"          # leaves in a low sun
STEM = ("#3c7030", "#5a9038", "#7cac48")
FLAXES = (("#3c5cc8", "#6c90f0", "#a8c4ff"), ("#4a68d4", "#7ca0f8", "#c0d8ff"), ("#5a58cc", "#8c90f4", "#c4c4ff"))


def px(d, x, y, col):
    d.point((int(round(x)), int(round(y))), fill=c(col) + (255,))


def ln(d, pts, col, w=1):
    d.line([(int(round(x)), int(round(y))) for x, y in pts], fill=c(col) + (255,), width=w)


# ------------------------------------------------------------------ flowers and stalks

def blossom(d, x, y, cols, s=2, eye="#fff0a0"):
    """A five-petalled flower s px from its middle to a petal's tip, lit from above."""
    x, y = int(round(x)), int(round(y))
    dark, mid, hi = cols
    if s <= 1:
        px(d, x, y, mid); px(d, x + 1, y, dark); px(d, x, y - 1, hi)
        return
    for a, b in ((-1, 0), (1, 0), (0, 1)):
        px(d, x + a, y + b, mid)
    for a, b in ((-2, -1), (2, -1), (-1, 2), (1, 2)) if s > 2 else ((-1, 1), (1, 1)):
        px(d, x + a, y + b, dark)
    for a, b in ((0, -1), (-1, -1), (1, -1)) + (((0, -2), (-2, 0), (2, 0)) if s > 2 else ()):
        px(d, x + a, y + b, hi)
    px(d, x, y, eye)


@lru_cache(None)
def flax_clump(seed, w, h, n):
    """A stand of flax: thin leafy stalks, each ending in a blue flower, a bud or a seed boll; thickest in the middle."""
    r, (im, d) = random.Random("flax%d" % seed), _new(w + 16, h + 6)
    mid = im.width // 2
    st = sorted((abs(r.gauss(0, .42)) * r.choice((-1, 1)), r.random()) for _ in range(n))
    r.shuffle(st)
    for i, (u, k) in enumerate(st):
        u = max(-1, min(1, u))
        x0, y0 = mid + u * w * .40, im.height - 1 - r.randint(0, 2)
        hh = h * (1 - .35 * u * u) * r.uniform(.62, 1.0)
        x1, y1 = x0 + u * 5 + r.uniform(-2, 2), y0 - hh
        back = i < n * .4
        col = r.choice(("#2c5c2c", "#386c30") if back else STEM)
        ln(d, [(x0, y0), ((x0 + x1) / 2 - u, y0 - hh * .5), (x1, y1)], col)
        for q in range(3, int(hh) - 2, 4):  # narrow leaves, left and right by turns
            e = q / hh
            a, b = x0 + (x1 - x0) * e, y0 - q
            s = 1 if (q // 4 + i) % 2 else -1
            px(d, a + s, b - 1, col)
            if not back:
                px(d, a + 2 * s, b - 2, "#a4cc68" if s < 0 else "#6c9c40")
        if k < .72:
            blossom(d, x1, y1 - 1, FLAXES[i % 3] if not back else ("#3450b0", "#5070d0", "#7c9ce8"), 3 if k < .28 and not back else 2)
        elif k < .86:
            px(d, x1, y1 - 1, "#7c98e8"); px(d, x1, y1, "#4c7034")
        else:
            px(d, x1, y1 - 1, "#c8a860"); px(d, x1 + 1, y1 - 1, "#8c6c38"); px(d, x1, y1 - 2, "#e8d090")
    return im, mid


def rolling(im, amp, t, waves=1.5, ph=0.0, lit=0.0):
    """A long bed of stalks (its foot at the bottom) as the wind rolls through it from the left: the tops lean, and brighten
    by lit where the gust is."""
    a = np.asarray(im)
    h, w = a.shape[:2]
    y, x = np.mgrid[0:h, 0:w]
    q = lc.dsin(math.tau * (t + ph) - x * (math.tau * waves / W)) * .8 + .3 * lc.dsin(math.tau * (2 * t + ph) - x * .061)
    k = 1 - y / h
    sx = x - np.floor(amp * k * np.sqrt(k) * q + .5).astype(int)
    out = a[y, np.clip(sx, 0, w - 1)].copy()
    out[(sx < 0) | (sx >= w)] = 0
    if lit:
        g = 1 + lit * np.clip(q, 0, 1) * k
        out[..., :3] = np.clip(out[..., :3] * g[..., None], 0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


# ------------------------------------------------------------------ bushes

def berries(d, x, y):
    """A few red berries hanging in a bunch."""
    for a, b in ((0, 0), (3, 1), (1, 3)):
        d.rectangle((x + a, y + b, x + a + 1, y + b + 1), fill=c("#b01c3c") + (255,))
        px(d, x + a, y + b, "#ff6c74"); px(d, x + a + 1, y + b + 1, "#6c1030")


def may(d, x, y, r):
    """A spray of hawthorn blossom's one flower: white petals, a pink heart."""
    px(d, x, y - 1, "#ffffff"); px(d, x - 1, y, "#ffffff"); px(d, x + 1, y, "#f4e4f0"); px(d, x, y + 1, "#dcb8d4"); px(d, x, y, r.choice(("#f49cb4", "#ffe8a0")))
    if r.random() < .4:
        px(d, x + 1, y - 1, "#ffffff"); px(d, x + 2, y + 1, "#f4e4f0")


def boll(d, x, y):
    """An open cotton boll: four white locks in a brown husk."""
    for a, b, col in ((-3, 1, "#8c6440"), (3, 1, "#6c4830"), (-2, 3, "#a87c50"), (2, 3, "#6c4830"), (0, 4, "#8c6440")):
        px(d, x + a, y + b, col)
    d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=c("#d8d4e0") + (255,))
    for a, b in ((-1, -2), (0, -2), (-2, -1), (-1, -1), (0, -1), (1, -1), (-2, 0), (-1, 0), (0, 1)):
        px(d, x + a, y + b, "#ffffff")
    px(d, x, y, "#e4e0ec"); px(d, x + 2, y + 1, "#b4b0c4")


def sunfruit(d, x, y, r=3):
    """A round golden fruit, bright where the sun is, with its leaf."""
    d.ellipse((x - r, y - r, x + r, y + r), fill=c("#c86418") + (255,))
    d.ellipse((x - r, y - r, x + r - 1, y + r - 1), fill=c("#f09424") + (255,))
    d.ellipse((x - r + 1, y - r + 1, x + r - 3, y + r - 3), fill=c("#ffc848") + (255,))
    px(d, x - r + 2, y - r + 2, "#fff8c8")
    ln(d, [(x, y - r - 1), (x + 2, y - r - 2)], "#7cac3c")


@lru_cache(None)
def bush(kind, w, h, seed, leaf=GREEN, dab=(2.0, 3.4)):
    """A rounded bush of leafy dabs, heavy with berries, cotton, sunfruit or may blossom."""
    r, (im, d) = random.Random("%s%d%d" % (kind, w, seed)), _new(w * 1.5, h * 1.25 + 4)
    x, y, lf = im.width // 2, im.height - 2, ramp(leaf)
    for i in range(5):
        ln(d, [(x + (i - 2) * 2, y + 1), (x + (i - 2) * w * .16, y - h * .5)], ("#4a3020", "#6c4830")[i % 2])
    lumps = [(x, y - h * .52, w * .42, h * .46), (x - w * .28, y - h * .32, w * .24, h * .32), (x + w * .28, y - h * .32, w * .24, h * .32),
             (x - w * .16, y - h * .66, w * .24, h * .28), (x + w * .18, y - h * .64, w * .23, h * .28), (x, y - h * .84, w * .20, h * .20),
             (x - w * .06, y - h * .26, w * .30, h * .26)]
    leaves(d, lumps, lf, r, dab, 1.2)
    a = np.asarray(im)
    pts, n = [], {"berry": .013, "cotton": .010, "sunfruit": .0068, "may": .05, "plain": 0}[kind] * w * h
    gap = {"berry": 6, "cotton": 8, "sunfruit": 10, "may": 4, "plain": 9}[kind]
    for _ in range(4000):
        if len(pts) >= n:
            break
        u, v = r.randint(4, im.width - 5), r.randint(4, im.height - 6)
        if a[v, u, 3] and a[max(0, v - 3), u, 3] and a[v + 3, u, 3] and all((u - i) ** 2 + (v - j) ** 2 >= gap * gap for i, j in pts):
            pts.append((u, v))
    for u, v in sorted(pts, key=lambda q: q[1]):
        if kind == "berry":
            berries(d, u, v)
        elif kind == "cotton":
            boll(d, u, v)
        elif kind == "sunfruit":
            sunfruit(d, u, v, 3 if h > 26 else 2)
        else:
            blossom(d, u, v, ("#d8a8c0", "#fce8f0", "#ffffff"), 2, "#f08cac")
    return im, x


def shrub(p, sp, x, y, t, amp=1.2, ph=0.0, shade="#24481c", rim=None):
    """A bush on its shadow, stirring."""
    im = swayed(sp[0], amp, t, ph)
    w = sp[0].width * .36
    p.ell(x - w, y - 3, x + w + 4, y + 3, shade)
    p.tree((rimmed(im, *rim) if rim else im, sp[1]), x, y + 1)


# ------------------------------------------------------------------ in the air

@lru_cache(None)
def cumulus(seed, w, h, cols="a8bcdc c8d8ec e4eef8 f8fcff ffffff"):
    """A heaped cloud with a flat foot, lit from above."""
    r, (im, d) = random.Random("cloud%d" % seed), _new(w + 12, h + 8)
    lf, x0, y0 = ramp(cols), 6, h + 3
    n = max(4, w // 11)
    heaps = [(x0 + w * (i + .5) / n + r.uniform(-3, 3), h * (.42 + .5 * math.sin((i + .5) / n * math.pi) * r.uniform(.6, 1.05))) for i in range(n)]
    for x, hh in heaps:
        for k in range(int(hh * 1.6)):
            a, q = r.random() * math.tau, math.sqrt(r.random())
            u, v = math.sin(a) * q, math.cos(a) * q
            s = r.uniform(2.4, 4.4)
            xx, yy = x + u * hh * .62, y0 - hh * .52 + v * hh * .46
            e = .62 - .42 * v - .16 * u + r.uniform(-.06, .06) + .22 * ((y0 - yy) / h - .5)
            d.ellipse((xx - s, yy - s * .8, xx + s, yy + s * .8), fill=lf[max(0, min(4, int(e * 5)))] + (255,))
    a = np.asarray(im).copy()
    a[y0 - 1:] = 0
    b = a[y0 - 3:y0 - 1]
    b[b[..., 3] > 0, :3] = lf[0]
    return Image.fromarray(a, "RGBA")


def cloudy(rgb, t, clouds_, k=.92):
    """Heaped clouds over the sky: (sprite, x, y), nudged along and back over the loop."""
    for i, (im, x, y) in enumerate(clouds_):
        a = np.asarray(im).astype(np.float64)
        x = int(round(x + 1.6 * math.sin(math.tau * (t + i * .3))))
        x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + im.width), min(H, y + im.height)
        if x1 <= x0 or y1 <= y0:
            continue
        s = a[y0 - y:y1 - y, x0 - x:x1 - x]
        m = (s[..., 3:] / 255) * k
        rgb[y0:y1, x0:x1] = rgb[y0:y1, x0:x1] * (1 - m) + s[..., :3] * m
    return rgb


def sun(rgb, x, y, r, col, halo, k=.75, reach=9, edge="#ffffff"):
    """A sun whose glow colours the sky round it instead of burning it out; its disc keeps an edge."""
    q = np.sqrt((XX - x) ** 2 + (YY - y) ** 2)
    h = np.clip(1 - q / (r * reach), 0, 1)
    h = (h * h * k)[..., None]
    rgb = rgb * (1 - h) + arr(halo) * h
    rgb = np.where((q < r + 1.6)[..., None], rgb * .45 + arr(edge) * .55, rgb)
    return np.where((q < r)[..., None], arr(col), rgb)


def gust(rgb, t, top, col="#fff0b0", amount=.16, wide=80):
    """The light of a passing gust running over the ground below top."""
    x = -140 + t * (W + 280)
    q = np.clip(1 - np.abs(XX - x + (YY - top) * .8) / wide, 0, 1) * np.clip((YY - top) / 6, 0, 1)
    return rgb + arr(col) * (q * q * amount)[..., None]


def butterflies(d, t, spots, cols, seed=1):
    r = random.Random(seed)
    for i, (x, y) in enumerate(spots):
        q, col = r.random(), c(cols[i % len(cols)])
        x += 16 * sin(t + q) + 4 * sin(t * 2 + q * 2)
        y += 6 * sin(t * 2 + q) + 2 * sin(t * 3 + q * 2)
        dk = tuple(int(v * .6) for v in col)
        if sin(t * 9 + q) > 0:  # open
            d.line((x - 2, y - 2, x - 1, y - 1), fill=col); d.line((x + 1, y - 1, x + 2, y - 2), fill=col)
            d.point((x - 2, y - 1), fill=col); d.point((x + 2, y - 1), fill=col)
            d.point((x - 1, y), fill=dk); d.point((x + 1, y), fill=dk)
        else:
            d.line((x + 1, y - 3, x + 1, y - 1), fill=col); d.point((x + 2, y - 2), fill=dk)
        d.point((x, y - 1), fill=(40, 28, 24)); d.point((x, y), fill=(40, 28, 24))


def flier(d, t, x, y, col, tip=None, s=4, beats=4, ph=0.0, glide=.45):
    """A bird on the wing, seen from the side: body, beating wings, tail."""
    q = (t * beats + ph) % 1
    f = .5 if (t + ph) % 1 < glide else math.sin(math.tau * q)
    tip = tip or col
    d.line((x - 1, y, x + 1, y), fill=col); d.point((x - 2, y + 1), fill=col); d.point((x + 2, y), fill=tip)
    for e in (-1, 1):
        a, b = x + e * s * .6, y - f * s * .62
        d.line((x, y, a, b), fill=col)
        d.line((a, b, x + e * s * 1.25, b + (1.6 if f > 0 else -.6)), fill=tip)


def feathers(d, t, n, seed, cols, y0, y1, drift=9):
    """Feathers rocking down, each a curved quill."""
    r = random.Random(seed)
    for _ in range(n):
        x0, q0, col = r.uniform(20, W - 20), r.random(), c(r.choice(cols))
        q = (t + q0) % 1
        s = sin(q * 3 + q0)
        x, y = x0 + drift * s, y0 + q * (y1 - y0)
        if min(q, 1 - q) < .06:
            continue
        d.line((x - 2, y - s, x, y), fill=col); d.line((x, y, x + 2, y + (s > 0) - .6 * s), fill=col)
        d.point((x, y + 1), fill=tuple(int(v * .72) for v in col))


# ------------------------------------------------------------------ on the ground

def fence(p, x0, x1, y, step=26, h=17, wood=("#54382a", "#8c6444", "#c89c6c"), sag=1.2, skip=None, lit=1.0):
    """A post and rail fence: rails between leaning posts, each with a lit top and a dark foot."""
    dark, mid, hi = wood
    xs = list(range(x0, x1 + 1, step))
    for i in range(len(xs) - 1):
        a, b = xs[i], xs[i + 1]
        if skip and skip[0] < (a + b) / 2 < skip[1]:
            continue
        for j, q in enumerate((.82, .42)):
            dy = ((i * 7 + j * 3) % 3 - 1) * .6
            for e in range(a, b + 1):
                k = (e - a) / step
                yy = y - h * q + dy * (1 - 2 * k) + sag * math.sin(k * math.pi)
                p.rect(e, yy, e, yy + 2, mid, 0, lit)
                p.dot(e, yy, hi if (e * 5 + i) % 9 else mid, 0, lit)
                p.dot(e, yy + 2, dark, 0, lit)
    for i, a in enumerate(xs):
        if skip and skip[0] < a < skip[1]:
            continue
        n = (i * 5) % 3 - 1
        p.line([(a - 3, y + 1), (a + 5, y + 1)], "#2c4c20", 0, lit)
        p.rect(a - 1, y - h, a + 2, y, mid, 0, lit)
        p.rect(a - 1, y - h, a - 1, y, hi, 0, lit)
        p.rect(a + 2, y - h + 1, a + 2, y, dark, 0, lit)
        p.line([(a - 1, y - h - (n > 0)), (a + 2, y - h - (n < 0))], hi, 0, lit)
        p.dot(a + 1, y - h * .5, dark, 0, lit); p.dot(a, y - h * .8, "#4c4c50", 0, lit)


def basket(p, x, y, w=20, h=11, fill=None, rim="#e8c080"):
    """A wicker basket (x: its middle, y: its foot) with a hooped handle; fill(p, x, y) draws what is in it."""
    p.ell(x - w * .55, y - 2, x + w * .62, y + 2, "#2c4820")
    p.line([(x + a * w * .46, y - h - w * .42 * math.sqrt(max(0, 1 - a * a))) for a in (-1, -.8, -.5, 0, .5, .8, 1)], "#6c4424", w=2)
    p.line([(x + a * w * .46, y - h - 1 - w * .42 * math.sqrt(max(0, 1 - a * a))) for a in (-1, -.8, -.5, 0)], "#c89458")
    if fill:
        fill(p, x, y - h)
    for j in range(h):
        k = j / h
        ww = w * (.50 - .10 * k)
        for e in range(int(x - ww), int(x + ww) + 1):
            u = (e - x) / ww
            v = ((e // 2 + j // 2) % 2) * .8 + 1.5 - 1.4 * u - k * .6
            p.dot(e, y - h + j, ("#54341c", "#84562c", "#b47c40", "#dca860")[max(0, min(3, int(v)))])
    p.line([(x - w * .52, y - h), (x + w * .52, y - h)], rim); p.line([(x - w * .52, y - h + 1), (x + w * .52, y - h + 1)], "#94622f")


def lane(p, r, cx, y0, w0, w1, cols=("#7c5c3c", "#a47c50", "#c49c68", "#e0c08c"), bend=0.0):
    """A country lane narrowing to y0: two ruts, a grassy crown, pebbles. Returns at(y) -> (middle, half width)."""
    def at(y):
        k = max(0.0, (y - y0) / (H - y0))
        return cx + bend * k * (1 - k) * 4, w0 + (w1 - w0) * k ** 1.15
    grain = fbm(77, V.X, V.Y, 46, 4.5, 3)
    for y in range(y0, H):
        x, w = at(y)
        for e in range(int(x - w), int(x + w) + 1):
            u = (e - x) / w
            rut = max(0, 1 - abs(abs(u) - .52) / .17)
            v = 2.0 + 3.4 * (grain[y, max(0, min(W - 1, e))] - .5) - 1.0 * rut + (.5 if .30 < abs(u) < .36 or .70 < abs(u) < .76 else 0)
            if abs(u) > .94:
                v = 0.4
            p.dot(e, y, cols[max(0, min(3, int(v)))]) if 0 <= e < W else None
        if y > y0 + 4 and r.random() < .8:  # grass on the crown and at the edges
            for q in (r.gauss(0, .12), r.choice((-1, 1)) * r.uniform(.9, 1.02)):
                g = 1 + (y - y0) * .08
                p.line([(x + q * w, y), (x + q * w + r.choice((-1, 0, 1)), y - r.uniform(1, 2) * g)], r.choice(("#4c7c30", "#78a840", "#a0c850")), 0)
    for _ in range(26):
        y = r.randint(y0 + 4, H - 1)
        x, w = at(y)
        a, s = x + r.uniform(-.9, .9) * w, 1 + (y > 134)
        p.rect(a, y, a + s, y, "#dcc8a0"); p.line([(a, y + 1), (a + s, y + 1)], "#6c5038")
    return at


def cottage(p, x, y, s=1.0, wall="#e8dcc0", roof=("#7c5c38", "#b08c54", "#dcbc7c"), lit=.6, win="#ffd880"):
    """A little thatched cottage a way off: timbers, a door, two windows, a chimney."""
    w, h = 30 * s, 13 * s
    p.rect(x, y - h, x + w, y, wall, 0, lit); p.rect(x + w * .8, y - h, x + w, y, "#c4b494", 0, lit)
    for q in (0, .34, .66, 1):
        p.line([(x + w * q, y - h), (x + w * q, y)], "#6c4c34", 0, lit)
    p.line([(x, y - h * .5), (x + w, y - h * .5)], "#8c6848", 0, lit)
    p.rect(x + w * .42, y - h * .72, x + w * .57, y, "#6c4028", 0, lit)
    for q in (.10, .74):
        p.rect(x + w * q, y - h * .72, x + w * q + 4 * s, y - h * .34, win, .5, lit)
    p.rect(x + w * .74, y - h * 2.35, x + w * .74 + 4 * s, y - h * 1.4, "#94887c", 0, lit); p.rect(x + w * .74, y - h * 2.35, x + w * .74 + 1, y - h * 1.4, "#c8bcac", 0, lit)
    n = int(h * 1.15)
    for i in range(n + 1):
        k = i / n
        a, b = x + w * .16 * (1 - k) - 4 * s * k, x + w * (1 - .16 * (1 - k)) + 4 * s * k
        yy = y - h - n * .86 + i
        p.line([(a, yy), (b, yy)], roof[1], 0, lit)
        for e in range(int(a), int(b), 2):
            if (e * 3 + i * 5) % 7 < 2:
                p.dot(e, yy, roof[2 if (e + i) % 3 else 0], 0, lit)
    p.line([(x - 4 * s, y - h + n * .16), (x + w + 4 * s, y - h + n * .16)], roof[0], 0, lit)
    p.line([(x + w * .16, y - h - n * .86), (x + w * .84, y - h - n * .86)], roof[2], 0, lit)


def underwood(p, r, base, col, k, h=(7, 13), lit=.4, skip=None, leaf=TREES):
    """Thicket at the feet of a line of trees."""
    x = -8
    while x < W + 8:
        q = r.randint(*h)
        if not (skip and skip[0] < x < skip[1]):
            sp = bush("plain", int(q * 2.2), q, r.randint(1, 5), leaf, (1.4, 2.4))
            p.tree((hazed(sp[0], col, k), sp[1]), x, base + 2, lit)
        x += r.randint(int(q * .9), int(q * 1.7))


def smoke(rgb, t, x, y, col, rise=34, drift=20, k0=.6, n=7, s0=1.6, s1=6):
    for i in range(n):
        q = (t + i / n) % 1
        a, b, s = x + q * drift + 3 * sin(q * 1.5 + t), y - q * rise, s0 + q * s1
        k = np.clip(1.3 - np.sqrt((XX - a) ** 2 + (YY - b) ** 2) / s, 0, 1) * k0 * (1 - q)
        rgb = rgb * (1 - k[..., None]) + arr(col) * k[..., None]
    return rgb


HENS = {"red": ("#7c3418", "#b85c28", "#e89048", "#ffc078"), "white": ("#9c94a0", "#d8d0d4", "#f4f0ec", "#ffffff"),
        "dark": ("#2c2430", "#4c3c48", "#74606c", "#a88c90"), "gold": ("#94581c", "#d08c30", "#f0b850", "#ffe08c")}


def hen(p, x, y, kind, t, ph=0.0, flip=False, s=1.0, rooster=False):
    """A hen going about her yard: she looks up, then pecks. y: where she stands."""
    dk, md, lt, hi = HENS[kind]
    e = -1 if flip else 1
    q = (t * 2 + ph) % 1
    down = q > .55 and int(q * 12) % 2 == 0
    X = lambda a, b: (x + e * a * s, y - b * s)
    bx = lambda a0, b0, a1, b1: (min(X(a0, 0)[0], X(a1, 0)[0]), y - b0 * s, max(X(a0, 0)[0], X(a1, 0)[0]), y - b1 * s)
    if not rooster:
        p.ell(x - 8 * s, y - 1, x + 9 * s, y + 2, "#8c6434")
    for a in (-1, 2):
        p.line([X(a, 5), X(a, 0), X(a + 2, 0)], "#e09030")
    tail = ((-6, 9), (-12, 16), (-10, 9), (-13, 11), (-7, 6)) if not rooster else ((-5, 9), (-11, 20), (-14, 17), (-15, 10), (-12, 12), (-7, 6))
    p.poly([X(a, b) for a, b in tail], dk if not rooster else "#1c4c4c")
    if rooster:
        p.line([X(-6, 11), X(-11, 19), X(-15, 14)], "#40a08c")
    p.ell(*bx(-8, 13, 7, 3), md)
    p.ell(*bx(-7, 13, 5, 6), lt)
    p.ell(*bx(-6, 11, 2, 5), md)
    p.line([X(-6, 7), X(-2, 5), X(2, 7)], dk); p.line([X(-5, 9), X(-1, 8)], hi)
    hx, hy = (10, 5) if down else (7, 16 if not rooster else 18)
    p.poly([X(2, 11), X(hx - 2, hy + 1), X(hx + 2, hy - 1), X(6, 6)], lt if not rooster else "#e8a040")
    p.ell(*bx(hx - 2, hy + 3, hx + 2, hy - 1), lt)
    p.rect(*bx(hx - 1, hy + (6 if rooster else 5), hx + 1, hy + 3), "#e03028")
    p.dot(*X(hx + 1, hy - 2), "#e03028"); p.dot(*X(hx + 1, hy + 1), "#1c1210")
    p.line([X(hx + 3, hy + 1), X(hx + 4, hy)], "#ffc040")


def gull(p, x, y, t=0.0, ph=0.0, flip=False, s=1.0):
    """A seabird at rest, turning its head now and then."""
    e = -1 if flip else 1
    if (t + ph) % 1 > .72:
        look = -1
    else:
        look = 1
    X = lambda a, b: (x + e * a * s, y - b * s)
    for a in (-1, 2):
        p.line([X(a, 3), X(a, 0)], "#e88c40")
    p.poly([X(-9, 6), X(-3, 9), X(5, 9), X(6, 5), X(1, 2), X(-4, 3)], "#e8eef4")
    p.poly([X(-10, 6), X(-4, 9), X(3, 8), X(0, 5), X(-5, 5)], "#94a4b8"); p.line([X(-11, 6), X(-7, 6)], "#2c3440")
    p.line([X(-4, 9), X(3, 9)], "#c4d0dc")
    p.ell(min(X(3, 0)[0], X(8, 0)[0]), y - 13 * s, max(X(3, 0)[0], X(8, 0)[0]), y - 8 * s, "#ffffff")
    hx = 6
    p.dot(*X(hx + look, 11), "#1c2028")
    p.line([X(hx + 3 * look, 10), X(hx + 4 * look, 10)], "#ffb430")


def nest(p, x, y, w=16, eggs="#a8dcec", n=3, lit=1.0):
    """A woven cup of twigs with eggs showing over its rim."""
    for i in range(n):
        a, b = x - (n - 1) * 3 + i * 6 - 3, y - 10 - (i == 1)
        p.ell(a, b, a + 6, b + 7, mixc(eggs, "#44546c", .5), 0, lit); p.ell(a, b, a + 5, b + 6, eggs, 0, lit)
        p.rect(a + 1, b + 1, a + 2, b + 2, "#ffffff", 0, lit); p.dot(a + 4, b + 2, mixc(eggs, "#44546c", .6), 0, lit)
    for j in range(7):
        ww = w / 2 * math.sqrt(max(.1, 1 - (j / 7.5) ** 2))
        for e in range(int(-ww), int(ww) + 1):
            v = (e * 3 + j * 5) % 7
            p.dot(x + e, y - 6 + j, ("#4c301c", "#7c5430", "#a87c48", "#7c5430", "#d0a468", "#5c3c24", "#94683c")[v if e < ww * .5 else v // 2], 0, lit)
    for a, b in ((-1, -7), (1, -8)):
        p.line([(x + a * w * .4, y - 5), (x + a * w * .68, y + b)], "#94683c", 0, lit)
    p.line([(x - w * .5, y - 6), (x + w * .5, y - 6)], "#d8ac70", 0, lit)


def reeds(r, n, spots, h=(14, 30)):
    """Reeds as data (x, foot, height, phase, kind) for reed()."""
    out = []
    for _ in range(n):
        x, y, w = r.choice(spots)
        out.append((x + r.gauss(0, w), y + r.randint(-2, 2), r.randint(*h), r.random(), r.random()))
    return sorted(out, key=lambda q: q[1])


def reed(p, x, y, h, ph, kind, t, cols=("#5c7434", "#88984c", "#b8b868")):
    q = h * .10 * sin(t - x / W * 1.5 + ph * .15)
    col = cols[int(ph * 2.99)]
    p.line([(x, y), (x + q * .3, y - h * .5), (x + q, y - h)], col)
    if kind < .42:  # a bulrush
        p.rect(x + q - 1, y - h - 5, x + q + 1, y - h + 2, "#6c4028"); p.rect(x + q - 1, y - h - 4, x + q - 1, y - h + 1, "#a87048")
        p.line([(x + q, y - h - 8), (x + q, y - h - 6)], "#c8b070")
    for s, a in ((-1, .55), (1, .75)):  # its leaves, bent at the tip
        b = h * a
        p.line([(x, y), (x + s * 2 + q * .2, y - b * .7), (x + s * (4 + h * .10) + q * .6, y - b)], cols[(int(ph * 9) + (s > 0)) % 3])
