"""Mockup: the twelve Background cosmetics redrawn as full-page lit scenes instead of small repeating tiles.

Same ids and names, so nothing bought is lost. Each is 640x420 art pixels (shown at 2x, "cover"), built from a height
map lit by coloured lights, then stepped with an ordered dither so it reads as pixel art. Moving ones take t (0..1).

Run: python3 mockups/backgrounds/make.py            (needs Pillow + numpy) -> src/<id>.png; "gif" also writes 3-motion.gif
"""
import math
import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image

W, H = 640, 420
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src")
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) + 0.5) / 16
DITHER = np.tile(BAYER, (H // 4 + 1, W // 4 + 1))[:H, :W]
TAU = math.tau


def col(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)


def rgb(h):
    return np.broadcast_to(col(h), (H, W, 3)).copy()


def noise(seed, cx, cy=None, wrap=False):
    """Smooth value noise with cells of cx by cy pixels, 0..1."""
    cy = cy or cx
    r = np.random.RandomState(seed)
    g = r.rand(int(H / cy) + 3, int(W / cx) + 3).astype(np.float32)
    fx, fy = X / cx, Y / cy
    ix, iy = fx.astype(int), fy.astype(int)
    u, v = fx - ix, fy - iy
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return (g[iy, ix] * (1 - u) + g[iy, ix + 1] * u) * (1 - v) + (g[iy + 1, ix] * (1 - u) + g[iy + 1, ix + 1] * u) * v


def fbm(seed, c, octaves=4, sy=1.0):
    s, a, t = 0, 1.0, 0
    for o in range(octaves):
        s = s + a * noise(seed + o, max(1.5, c / 2 ** o), max(1.5, c * sy / 2 ** o))
        t += a
        a *= 0.5
    return s / t


def grain(seed):
    return np.random.RandomState(seed).rand(H, W).astype(np.float32)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, k):
    k = k[..., None] if isinstance(k, np.ndarray) and k.ndim == 2 else k
    return a * (1 - k) + b * k


def voronoi(seed, c, jitter=0.8, sx=1.0):
    """Jittered-grid cells: (distance to the nearest point, second nearest, cell id 0..1)."""
    cw = c * sx
    r = np.random.RandomState(seed)
    gw, gh = int(W / cw) + 5, int(H / c) + 5
    px, py, ids = r.rand(gh, gw), r.rand(gh, gw), r.rand(gh, gw)
    ix, iy = (X / cw).astype(int) + 2, (Y / c).astype(int) + 2
    d1 = np.full((H, W), 1e9, np.float32)
    d2 = d1.copy()
    cid = np.zeros((H, W), np.float32)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            jx, jy = np.clip(ix + dx, 0, gw - 1), np.clip(iy + dy, 0, gh - 1)
            cx = (jx - 2 + 0.5 + (px[jy, jx] - 0.5) * jitter + (0.5 if False else 0)) * cw
            cy = (jy - 2 + 0.5 + (py[jy, jx] - 0.5) * jitter) * c
            d = np.sqrt(((X - cx) / sx) ** 2 + (Y - cy) ** 2)
            nearer = d < d1
            d2 = np.where(nearer, d1, np.minimum(d2, d))
            cid = np.where(nearer, ids[jy, jx], cid)
            d1 = np.where(nearer, d, d1)
    return d1, d2, cid


def lit(albedo, height, lights, ambient, bump=1.0, spec=0.0, gloss=16):
    """Shade: albedo x (ambient + coloured point lights on the height map's normals)."""
    gy, gx = np.gradient(height.astype(np.float32))
    nx, ny, nz = -gx * bump, -gy * bump, np.ones_like(height)
    n = np.sqrt(nx * nx + ny * ny + 1)
    nx, ny, nz = nx / n, ny / n, nz / n
    out = albedo * col(ambient)
    for x, y, z, r, c, power in lights:
        lx, ly = x - X, y - Y
        d = np.sqrt(lx * lx + ly * ly + z * z)
        diff = np.clip((nx * lx + ny * ly + nz * z) / d, 0, 1)
        fall = np.clip(1 - np.sqrt(lx * lx + ly * ly) / r, 0, 1) ** 1.6
        out = out + albedo * (diff * fall * power)[..., None] * col(c)
        if spec:
            hz = z / d + 1
            hx, hy = lx / d, ly / d
            hn = np.sqrt(hx * hx + hy * hy + hz * hz)
            s = np.clip((nx * hx + ny * hy + nz * hz) / hn, 0, 1) ** gloss
            out = out + (s * fall * spec * power)[..., None] * col(c)
    return out


def finish(img, steps=22, quiet=0.38, top=0.66):
    """Darken the middle (cards and text sit there), cap the brightness, and step the light with a dither."""
    dx, dy = np.abs(X - W / 2) / (W / 2), np.abs(Y - H / 2) / (H / 2)
    edge = smooth(0.35, 1.0, np.maximum(dx, dy * 0.95))
    img = img * (1 - quiet * (1 - edge))[..., None]
    img = np.clip(img, 0, 4)
    raw = img.max(axis=2) + 1e-5
    lum = top * (1 - np.exp(-raw / top * 1.15))                       # by brightness, so bright colours keep their hue
    img = img * (lum / raw)[..., None]
    q = np.floor(np.sqrt(lum) * steps + DITHER) / steps
    img = img * (q * q / lum)[..., None]
    return Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8))


def flicker(t, k=0):
    return 1 + 0.07 * math.sin(TAU * (2 * t + k * 0.37)) + 0.05 * math.sin(TAU * (5 * t + k * 0.71))


def glow(cx, cy, r, p=2.0):
    return np.clip(1 - np.sqrt((X - cx) ** 2 + (Y - cy) ** 2) / r, 0, 1) ** p


def add(img, k, c):
    return img + k[..., None] * col(c)


# ---------------------------------------------------------------- the twelve

def cobble(t):
    d1, d2, cid = voronoi(4, 27, 0.75, 1.25)
    edge = d2 - d1
    dome = np.sqrt(np.clip(edge / 13, 0, 1))
    wet = smooth(0.60, 0.68, fbm(31, 90, 3))                       # damp hollows
    h = dome * 9 + fbm(7, 9, 3) * 2.2
    h = h * (1 - wet * 0.55)
    base = mix(rgb("#7d7468"), rgb("#5b6068"), cid)
    base = base * (0.72 + 0.5 * cid[..., None]) * (0.8 + 0.4 * fbm(8, 5, 2))[..., None]
    base = mix(rgb("#1c1712"), base, smooth(0.8, 3.2, edge))
    moss = smooth(0.52, 0.7, fbm(12, 60, 3)) * (1 - smooth(1.5, 6, edge))
    base = mix(base, rgb("#4c6a34"), moss)
    base = mix(base, rgb("#2b3340"), wet * 0.45)
    f = flicker(t)
    img = lit(base, h, [(70, 40, 60, 420, "#ffae58", 1.55 * f), (640, 430, 90, 560, "#7f9fe0", 1.05)], "#34323c", 0.7, 0.26, 26)
    return finish(img)


def parchment(t):
    f1 = fbm(3, 90, 5)
    base = mix(rgb("#8a6a42"), rgb("#b08d5c"), f1) * (0.86 + 0.2 * grain(5))[..., None]
    base = base * (0.86 + 0.22 * noise(6, 22, 1.6))[..., None]
    ink = np.zeros((H, W), np.float32)
    land = fbm(77, 190, 5) + 0.10 * np.cos((X - W / 2) / W * TAU)       # land hugs the sides
    dl = land - 0.55
    gy, gx = np.gradient(land)
    g = np.sqrt(gx * gx + gy * gy) + 1e-5
    dist = dl / g
    ink = np.maximum(ink, np.clip(1.5 - np.abs(dist), 0, 1))
    for k in (6, 12, 19):                                              # coast hatching out to sea
        ink = np.maximum(ink, np.clip(1.0 - np.abs(dist + k), 0, 1) * (0.55 - k * 0.018))
    base = mix(base, rgb("#8f7344"), (dist > 0) * 0.6)
    r = np.random.RandomState(9)
    n = 0
    while n < 70:                                                     # little mountains and trees on the land
        x, y = r.randint(10, W - 14), r.randint(12, H - 6)
        if dist[y, x] < 12: continue
        n += 1
        if r.rand() < 0.45:
            s = r.randint(5, 9)
            for i in range(-s, s + 1):
                yy = y - (s - abs(i))
                ink[max(0, yy), np.clip(x + i, 0, W - 1)] = 0.85
                if i > 0 and i % 2: ink[max(0, yy):y, np.clip(x + i, 0, W - 1)] = 0.4
        else:
            ink[y - 5:y - 1, x - 1:x + 2] = 0.6
            ink[y - 6, x] = 0.7
            ink[y - 1:y + 1, x] = 0.8
    cx, cy = 548, 330                                                  # compass rose
    dx, dy = X - cx, Y - cy
    rr, a = np.sqrt(dx * dx + dy * dy), np.arctan2(dy, dx)
    for k, L in ((4, 52), (4, 34)):
        off = 0 if L == 52 else math.pi / 4
        am = (a - off + math.pi / k) % (TAU / k) - math.pi / k
        wdt = np.clip(1 - rr / L, 0, 1) * 0.42
        inside = np.abs(am) < wdt
        ink = np.where(inside, np.where(am > 0, 0.9, 0.35), ink)
    ink = np.maximum(ink, np.clip(1.2 - np.abs(rr - 40), 0, 1) * 0.8)
    ink = np.maximum(ink, np.clip(1 - np.abs(rr - 45), 0, 1) * 0.5)
    for k in range(8):                                                 # rhumb lines
        aa = k * math.pi / 8 + 0.0
        ln = np.abs(dx * math.sin(aa) - dy * math.cos(aa))
        ink = np.maximum(ink, np.clip(0.9 - ln, 0, 1) * 0.22 * (rr > 48))
    base = mix(base, rgb("#24140a"), np.clip(ink * 1.1, 0, 1))
    for x0 in (213, 427):                                              # folds
        base = base * (1 - 0.35 * np.clip(1 - np.abs(X - x0) / 2, 0, 1))[..., None]
        base = base * (1 + 0.14 * np.clip(1 - np.abs(X - x0 - 4) / 3, 0, 1))[..., None]
    base = base * (1 - 0.35 * np.clip(1 - np.abs(Y - 210) / 2, 0, 1))[..., None]
    burn = np.minimum(np.minimum(X, W - X), np.minimum(Y, H - Y)) + (fbm(21, 40, 4) - 0.5) * 60
    base = base * (0.12 + 0.88 * smooth(-6, 60, burn))[..., None]
    img = lit(base, f1 * 8, [(60, 380, 120, 560, "#ffb765", 1.0 * flicker(t)), (600, 40, 150, 560, "#ffdca8", 0.5)], "#4a4038", 0.4)
    return finish(img * 1.25, top=0.56, quiet=0.34)


def planks(t):
    ph = 42
    row = (Y / ph).astype(int)
    r = np.random.RandomState(5)
    offs, tone, hue = r.randint(0, 260, 20), r.rand(20, 8), r.rand(20, 8)
    along = X + offs[row]
    board = (along / 260).astype(int)
    tn = tone[row, board]
    v = Y % ph
    warp = fbm(50, 70, 3) * 16 + tn * 90
    gr = np.sin((v + warp + np.sin(along / 60 + tn * 9) * 3) * 1.25) * 0.5 + 0.5
    fine = noise(61, 38, 1.5)
    h = gr * 1.3 + fine * 1.4
    base = mix(rgb("#7a4c2a"), rgb("#a06a3c"), tn) * (0.66 + 0.24 * gr + 0.24 * fine)[..., None]
    for k in range(17):                                               # knots
        kx, ky = r.randint(20, W - 20), r.randint(0, 10) * ph + r.randint(14, 28)
        dd = np.sqrt(((X - kx) / 1.9) ** 2 + (Y - ky) ** 2)
        rings = 0.55 + 0.45 * np.sin(dd * 1.9)
        k0 = np.clip(1 - dd / 9, 0, 1)
        base = mix(base, rgb("#3a2010") * (0.7 + rings[..., None]), smooth(0, 0.8, k0) * 0.9)
    seam = np.minimum(v, ph - v)
    end = np.minimum(along % 260, 260 - along % 260)
    gap = np.minimum(seam, end)
    h = h + smooth(0, 4, gap) * 6
    base = base * (0.10 + 0.90 * smooth(0.4, 2.2, gap))[..., None]
    nx = np.minimum(np.abs(along % 260 - 8), np.abs(along % 260 - 252))
    ny = np.minimum(np.abs(v - 10), np.abs(v - 32))
    nail = nx * nx + ny * ny < 5
    base = np.where(nail[..., None], col("#8d8f98") * 0.9, base)
    h = h + nail * 3
    win = np.zeros((H, W), np.float32)                                 # moonlit window falling on the boards
    sx = X - (Y - 40) * 0.45
    for i in range(3):
        for j in range(2):
            win = np.maximum(win, ((sx > 420 + i * 44) & (sx < 420 + i * 44 + 38) & (Y > 30 + j * 80) & (Y < 30 + j * 80 + 72)) * 1.0)
    soft = win
    for _ in range(3):
        soft = (soft + np.roll(soft, 2, 0) + np.roll(soft, -2, 0) + np.roll(soft, 2, 1) + np.roll(soft, -2, 1)) / 5
    img = lit(base, h, [(30, 430, 70, 520, "#ff9440", 1.75 * flicker(t))], "#26222a", 0.55, 0.08, 20)
    img = img + base * (soft * 0.75)[..., None] * col("#8fb0f0")
    return finish(img)


def scales(t):
    sw, sh = 44, 26
    height = np.zeros((H, W), np.float32)
    ident = np.zeros((H, W), np.float32)
    rim = np.zeros((H, W), np.float32)
    r = np.random.RandomState(3)
    ids = r.rand(40, 40)
    for rw in range(-2, H // sh + 2):                                 # upper rows overlap the ones below
        rw2 = H // sh + 1 - rw - 1
        cy = rw2 * sh + 8
        for c in range(-1, W // sw + 2):
            cx = c * sw + (sw / 2 if rw2 % 2 else 0)
            x0, x1, y0, y1 = int(max(0, cx - 26)), int(min(W, cx + 26)), int(max(0, cy - 18)), int(min(H, cy + 42))
            if x0 >= x1 or y0 >= y1: continue
            xs, ys = X[y0:y1, x0:x1] - cx, Y[y0:y1, x0:x1] - cy
            wd = 25 * np.sqrt(np.clip(1 - (np.clip(ys, 0, 99) / 41) ** 1.7, 0, 1))
            ins = np.abs(xs) < wd
            e = np.clip(wd - np.abs(xs), 0, 25)
            e = np.minimum(e, 41 - ys)
            hh = np.sqrt(np.clip(e / 16, 0, 1)) * 9 + ys * 0.16 + np.clip(2.2 - np.abs(xs), 0, 2.2) * 0.9
            height[y0:y1, x0:x1] = np.where(ins, hh, height[y0:y1, x0:x1])
            ident[y0:y1, x0:x1] = np.where(ins, ids[rw2 % 40, c % 40], ident[y0:y1, x0:x1])
            rim[y0:y1, x0:x1] = np.where(ins, e, rim[y0:y1, x0:x1])
    base = mix(rgb("#2f6a48"), rgb("#3c7f86"), ident) * (0.75 + 0.35 * noise(9, 9, 3))[..., None]
    band = smooth(0.45, 0.7, fbm(14, 180, 3))
    base = mix(base, rgb("#8a6b34"), band * 0.55)
    base = base * (0.1 + 0.9 * smooth(0.3, 2.6, rim))[..., None]
    img = lit(base, height, [(90, -20, 110, 560, "#cfe8d8", 1.15), (640, 440, 60, 480, "#ff7a30", 1.3)], "#10201c", 0.5, 0.5, 18)
    heat = (1 - smooth(0.2, 2.4, rim)) * glow(660, 450, 470, 1.3) * (0.8 + 0.2 * math.sin(TAU * t))
    return finish(add(img, heat * 1.3, "#ff6a1c"))


def flame(img, x, y, t, k, s=1.0):
    """A torch: iron cup, flame of three tones."""
    ph = TAU * (t * 2 + k)
    for c, w0, hgt in (("#d8431c", 9, 34), ("#ff9430", 6.5, 26), ("#ffc860", 3.6, 16)):
        v = (y - Y) / (hgt * s)
        sway = np.sin(ph * 2 + v * 5) * 3 * np.clip(v, 0, 1) + math.sin(ph * 3) * 1.2 * np.clip(v, 0, 1)
        wd = w0 * s * np.sqrt(np.clip(v + 0.12, 0, 1)) * np.clip(1 - v, 0, 1) ** 0.8 * 1.7
        m = (np.abs(X - x - sway) < wd) & (v > -0.1) & (v < 1)
        img = np.where(m[..., None], col(c) * 2.4, img)
    cup = (np.abs(X - x) < 8 - np.clip(Y - y, 0, 9) * 0.6) & (Y >= y) & (Y < y + 9)
    pole = (np.abs(X - x) < 2) & (Y >= y + 9) & (Y < y + 40)
    img = np.where((cup | pole)[..., None], col("#2a2420") * (1.2 + (X < x)[..., None] * 0.8), img)
    return img


def keep_wall(t):
    bh = 34
    row = (Y / bh).astype(int)
    r = np.random.RandomState(8)
    height = np.zeros((H, W), np.float32)
    tone = np.zeros((H, W), np.float32)
    gap = np.zeros((H, W), np.float32)
    for rw in range(H // bh + 1):
        x = -r.randint(0, 50)
        while x < W:
            w = r.randint(46, 92)
            x0, x1, y0, y1 = max(0, x), min(W, x + w), rw * bh, min(H, rw * bh + bh)
            if x1 > x0:
                xs, ys = X[y0:y1, x0:x1], Y[y0:y1, x0:x1]
                gap[y0:y1, x0:x1] = np.minimum(np.minimum(xs - x, x + w - xs), np.minimum(ys - rw * bh, rw * bh + bh - ys))
                tone[y0:y1, x0:x1] = r.rand()
            x += w
    g = gap + (fbm(71, 7, 2) - 0.5) * 4
    height = smooth(0.5, 7, g) * 8 + fbm(17, 14, 4) * 6
    base = mix(rgb("#6d6660"), rgb("#8a7763"), tone) * (0.7 + 0.45 * tone[..., None]) * (0.78 + 0.4 * fbm(18, 8, 3))[..., None]
    base = mix(rgb("#201b18"), base, smooth(0.6, 3, g))
    moss = smooth(0.5, 0.68, fbm(33, 70, 4) + (Y / H - 0.62) * 0.35) * (0.4 + 0.6 * (1 - smooth(2, 9, g)))
    base = mix(base, rgb("#4f7038"), moss * 0.85)
    lights = [(x, 286, 34, 330, "#ff9c48", 2.0 * flicker(t, i)) for i, x in enumerate((78, 562))]
    img = lit(base, height, lights, "#1d2028", 0.6, 0.06, 14)
    for i, x in enumerate((78, 562)):
        img = add(img, glow(x, 276, 90, 2.2) * 0.8 * flicker(t, i), "#ff8a34")
        img = flame(img, x, 290, t, i * 0.4, 1.15)
    return finish(img)


def leather(t):
    s = 46
    a, b = (X + Y * 1.35) / s, (X - Y * 1.35) / s
    da, db = np.abs(a - np.round(a)), np.abs(b - np.round(b))
    e = np.minimum(da, db) * s * 0.6
    puff = np.sqrt(np.clip(np.minimum(da, db) * 2, 0, 1))
    h = puff * 13 + fbm(4, 4, 2) * 1.6 + voronoi(6, 5, 0.9)[0] * 0.25
    base = mix(rgb("#7a3f26"), rgb("#96573a"), fbm(2, 60, 4)) * (0.82 + 0.3 * noise(3, 3))[..., None]
    base = base * (0.35 + 0.65 * smooth(0, 3.4, e))[..., None]
    st = ((np.where(da < db, b, a) * 9) % 1 < 0.6) & (e > 1.6) & (e < 3.0)
    base = np.where(st[..., None], col("#d8b070"), base)
    m1 = np.minimum(np.minimum(X, W - X), np.minimum(Y, H - Y))        # a tooled band round the page
    band = m1 < 34
    base = np.where(band[..., None], rgb("#6b3520") * (0.85 + 0.25 * noise(12, 3))[..., None], base)
    h = np.where(band, 8 + fbm(4, 4, 2) * 1.4, h)
    u = np.where((np.minimum(Y, H - Y) < np.minimum(X, W - X)), X, Y)
    kn = np.sin(u / 11) * 7
    for sg in (1, -1):
        dd = np.abs(m1 - 17 - sg * kn)
        cord = np.clip(3.2 - dd, 0, 3.2)
        over = np.cos(u / 11) * sg > 0
        h = np.where(band, np.maximum(h, 8 + cord * (2.0 if sg == 1 else 1.4)), h)
        base = np.where((band & (cord > 0.4))[..., None], col("#9a6038") * 1.1, base)
        base = np.where((band & (dd > 2.8) & (dd < 4.2))[..., None], base * 0.62, base)
    for ln in (3, 31):
        l = np.abs(m1 - ln) < 1.2
        base = np.where((l & ((u % 9) < 6))[..., None], col("#d8b070"), base)
    base = base * (1 - 0.6 * np.clip(1 - np.abs(m1 - 34.5) / 2, 0, 1))[..., None]
    ra, rb = np.round(a), np.round(b)
    cx, cy = (ra + rb) / 2 * s, (ra - rb) / 2 * s / 1.35
    d = np.sqrt((X - cx) ** 2 + (Y - cy) ** 2)
    stud = (d < 5) & ~band
    h = np.where(stud, 14 + np.sqrt(np.clip(25 - d * d, 0, 25)) * 1.4, h)
    base = np.where(stud[..., None], col("#d9a441") * 1.25, base)
    base = np.where(((d >= 5) & (d < 6.6) & ~band)[..., None], base * 0.35, base)
    img = lit(base, h, [(110, 10, 110, 600, "#ffd9a8", 1.15), (620, 420, 120, 480, "#ff9a5a", 0.55)], "#2a2020", 0.42, 0.28, 22)
    return finish(img)


RUNES = [[(0, 0, 0, 6), (0, 1, 3, 0), (0, 3, 3, 2)], [(0, 0, 3, 6), (3, 0, 0, 6)], [(3, 0, 0, 3), (0, 3, 3, 6)],
         [(0, 6, 0, 0), (0, 0, 3, 2), (3, 2, 3, 6)], [(1, 0, 1, 6), (1, 0, 3, 2), (3, 2, 1, 4)], [(1, 6, 1, 0), (1, 0, 3, 2), (1, 0, -1, 2)],
         [(0, 0, 0, 6), (3, 0, 3, 6), (0, 2, 3, 4)], [(1, 0, 3, 3), (3, 3, 1, 6), (1, 6, -1, 3), (-1, 3, 1, 0)],
         [(0, 0, 0, 6), (0, 0, 3, 1), (3, 1, 0, 3), (0, 3, 3, 6)], [(0, 0, 3, 2), (3, 2, 0, 4), (0, 4, 3, 6)]]


def segs(items):
    d = np.full((H, W), 1e9, np.float32)
    for x0, y0, x1, y1 in items:
        lo_x, hi_x = int(max(0, min(x0, x1) - 14)), int(min(W, max(x0, x1) + 15))
        lo_y, hi_y = int(max(0, min(y0, y1) - 14)), int(min(H, max(y0, y1) + 15))
        if lo_x >= hi_x or lo_y >= hi_y: continue
        xs, ys = X[lo_y:hi_y, lo_x:hi_x], Y[lo_y:hi_y, lo_x:hi_x]
        vx, vy = x1 - x0, y1 - y0
        q = np.clip(((xs - x0) * vx + (ys - y0) * vy) / max(1e-5, vx * vx + vy * vy), 0, 1)
        d[lo_y:hi_y, lo_x:hi_x] = np.minimum(d[lo_y:hi_y, lo_x:hi_x], np.sqrt((xs - x0 - q * vx) ** 2 + (ys - y0 - q * vy) ** 2))
    return d


def runes(t):
    f = fbm(5, 60, 5)
    d1, d2, cid = voronoi(15, 92, 0.95, 1.2)
    crack = (d2 - d1) + (fbm(16, 14, 3) - 0.5) * 9
    h = f * 16 + fbm(6, 7, 3) * 3 + smooth(0, 3, crack) * 5
    base = mix(rgb("#4c5058"), rgb("#6a6a72"), f) * (0.72 + 0.4 * fbm(7, 5, 2))[..., None] * (0.85 + 0.25 * cid)[..., None]
    base = base * (0.25 + 0.75 * smooth(0, 2.5, crack))[..., None]
    cx, cy = W / 2, H / 2
    dx, dy = X - cx, (Y - cy)
    rr = np.sqrt(dx * dx + dy * dy)
    d = np.minimum.reduce([np.abs(rr - 196), np.abs(rr - 158), np.abs(rr - 92)])
    items = []
    n = 24
    phase = np.zeros((H, W), np.float32)
    for i in range(n):                                                # runes round the ring
        a = i / n * TAU
        ca, sa = math.cos(a), math.sin(a)
        for x0, y0, x1, y1 in RUNES[(i * 7) % 10]:
            pts = []
            for px, py in ((x0, y0), (x1, y1)):
                u, v = (px - 1.5) * 4.2, (py - 3) * 4.0
                R = 177 - v
                pts += [cx + R * ca - u * sa, cy + R * sa + u * ca]
            items.append(pts)
    for i in range(7):                                                # a seven-point star inside
        a0, a1 = i / 7 * TAU - TAU / 4, (i + 3) / 7 * TAU - TAU / 4
        items.append([cx + 158 * math.cos(a0), cy + 158 * math.sin(a0), cx + 158 * math.cos(a1), cy + 158 * math.sin(a1)])
    for side in (34, W - 34):                                         # a column of big runes down each side
        for i in range(8):
            for x0, y0, x1, y1 in RUNES[(i * 3 + (side > 100) * 4) % 10]:
                items.append([side + (x0 - 1.5) * 7, 24 + i * 50 + y0 * 5.2, side + (x1 - 1.5) * 7, 24 + i * 50 + y1 * 5.2])
    d = np.minimum(d, segs(items))
    h = h - np.clip(2.6 - d, 0, 2.6) * 3
    base = base * (0.45 + 0.55 * smooth(1.2, 3, d))[..., None]
    img = lit(base, h, [(80, -10, 110, 560, "#a9b9dc", 0.75), (600, 440, 110, 480, "#8a78c8", 0.55)], "#17161c", 0.5, 0.05, 14)
    ang = (np.arctan2(dy, dx) / TAU) % 1
    wave = 0.5 + 0.5 * np.cos((ang - t) * TAU)
    pulse = 0.45 + 0.75 * wave ** 2
    img = add(img, np.clip(1.7 - d, 0, 1.2) * pulse * 1.0, "#ffb84a")
    img = add(img, np.exp(-d / 6) * pulse * 0.30, "#e08a28")
    return finish(img, quiet=0.45)


def particles(seed, n):
    r = np.random.RandomState(seed)
    return r.rand(n, 6)


def dot(img, x, y, s, c, k):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < W and 0 <= y < H:
        y1, x1 = min(H, y + s), min(W, x + s)
        img[y:y1, x:x1] = img[y:y1, x:x1] * (1 - min(1, k)) + col(c) * k
    return img


def embers(t):
    d1, d2, cid = voronoi(22, 40, 0.95, 1.5)
    warp = (fbm(23, 16, 3) - 0.5) * 10
    crack = d2 - d1 + warp
    depth = smooth(210, 420, Y + (fbm(27, 60, 2) - 0.5) * 50)         # cooling crust: hotter towards the bottom
    h = smooth(0, 9, crack) * 9 + fbm(24, 12, 4) * 7
    base = mix(rgb("#3b302e"), rgb("#574540"), cid) * (0.7 + 0.5 * fbm(25, 6, 2))[..., None]
    beat = 0.85 + 0.15 * math.sin(TAU * t)
    img = lit(base, h, [(x, 470, 60, 420, "#ff6a24", 1.1 * beat) for x in (60, 320, 580)], "#3a2a28", 0.6, 0.05, 12)
    img = img * (0.75 + 0.45 * smooth(60, 400, Y))[..., None]
    c = np.clip(1 - crack / 3.4, 0, 1) * depth
    img = add(img, c * 2.2 * beat, "#ff5a14")
    img = add(img, np.clip(1 - crack / 1.6, 0, 1) * depth * 1.6, "#ffd060")
    img = add(img, np.exp(-np.clip(crack, 0, 99) / 9) * depth * 0.55 * beat, "#c8380c")
    img = add(img, smooth(60, 430, Y) ** 2 * 0.16 * (0.7 + 0.6 * fbm(29, 80, 3)), "#ff6a2a")
    for x, s, v, z, p, q in particles(6, 110):
        k = (p + t * (1 + int(v * 2))) % 1
        y = H - k * (H * (0.45 + 0.6 * s))
        a = (1 - k) ** 0.7
        dot(img, x * W + math.sin(k * 9 + p * 20) * 9, y, 3 if z > 0.88 else 2 if z > 0.4 else 1, ("#ffd98a", "#ff9a3a", "#ff5a1c")[int(q * 3)], a)
    return finish(img, quiet=0.38, top=0.7)


def night_sky(t):
    k = Y / H
    img = mix(rgb("#0a1030"), rgb("#28406e"), smooth(0.1, 1.0, k))
    band = np.exp(-(((Y - 60) - (X - 80) * 0.42) / 92) ** 2)
    n1, n2 = fbm(41, 70, 5), fbm(43, 34, 5)
    neb = band * smooth(0.32, 0.75, n1)
    img = add(img, neb * 0.42, "#6d62c8")
    img = add(img, neb * smooth(0.45, 0.8, n2) * 0.42, "#e09ac8")
    img = img * (1 - 0.6 * band * smooth(0.52, 0.72, fbm(47, 40, 5)))[..., None]
    gr = grain(48)
    img = add(img, (gr > 0.992 - band * 0.022) * (0.35 + 0.5 * grain(49)), "#cfdcff")
    for x, y, s, z, p, q in particles(50, 90):
        tw = 0.55 + 0.45 * math.sin(TAU * (t + p))
        px, py = x * W, y * H * 0.72
        dot(img, px, py, 1 if z < 0.75 else 2, ("#ffffff", "#ffe6b8", "#b8d0ff")[int(q * 3)], 0.5 + 0.5 * tw)
        if z > 0.9:
            for o in (-2, -1, 2, 3):
                dot(img, px + o, py, 1, "#cfe0ff", 0.45 * tw); dot(img, px, py + o, 1, "#cfe0ff", 0.45 * tw)
    mx, my, mr = 545, 86, 30                                          # the moon
    md = np.sqrt((X - mx) ** 2 + (Y - my) ** 2)
    img = add(img, np.exp(-np.clip(md - mr, 0, 999) / 40) * 0.30, "#a8c0f0")
    face = (0.86 + 0.24 * fbm(52, 13, 3) - 0.35 * smooth(0.55, 0.7, fbm(53, 17, 2))) * (0.35 + 0.65 * smooth(-30, 14, (X - mx) * 0.8 - (Y - my) * 0.5 + 12))
    img = np.where((md < mr)[..., None], rgb("#f4ecd2") * face[..., None], img)
    for i, (c, c2, b, amp, sc) in enumerate((("#31487a", "#6f8cc0", 296, 74, 120), ("#1d2f56", "#4a6598", 336, 62, 84), ("#0e1a34", "#223a60", 384, 42, 52))):
        r = np.random.RandomState(60 + i)
        prof = np.zeros(W)
        a = amp
        cc = sc
        for o in range(5):                                            # ridged peaks
            g = r.rand(int(W / cc) + 3)
            f = np.arange(W) / cc
            j = f.astype(int)
            prof += a * (g[j] * (1 - f + j) + g[j + 1] * (f - j))
            a, cc = a * 0.48, max(3, cc / 2)
        top = b + amp * 0.75 - prof
        dep = Y - top[None, :]
        slope = np.gradient(top)[None, :]
        rock = rgb(c) * (0.85 + 0.35 * fbm(66 + i, 9, 3))[..., None]
        snow = dep < 13 - i * 4 + (noise(70 + i, 5, 11) - 0.45) * 26
        body = np.where(snow[..., None], rgb(c2) * (0.82 + 0.34 * (np.convolve(slope[0], np.ones(5) / 5, 'same')[None, :] < 0))[..., None], rock)
        body = mix(body, rgb("#3a5688"), smooth(0, 110, dep) * (0.42 - i * 0.14))
        img = np.where((dep >= 0)[..., None], body, img)
    r = np.random.RandomState(80)                                     # pines along the bottom
    for x in range(-6, W + 6, 7):
        px, ht = x + r.randint(-3, 4), r.randint(20, 52)
        py = H + 6
        v = (Y - (py - ht)) / ht
        w = np.clip(v, 0, 1) * ht * 0.22 * (0.65 + 0.35 * ((v * 6) % 1))
        img = np.where(((np.abs(X - px) < w) & (v > 0))[..., None], col("#070d1a") * (1.0 + 0.8 * (X > px)[..., None]), img)
    return finish(img, quiet=0.3, top=0.72)


def synthwave(t):
    hz = 232
    k = np.clip(Y / hz, 0, 1)
    img = mix(rgb("#0d0726"), rgb("#4a1458"), smooth(0.0, 1.0, k))
    img = add(img, np.exp(-np.clip(hz - Y, 0, 999) / 34) * 0.55, "#ff4a90")
    for x, y, s, z, p, q in particles(90, 130):
        dot(img, x * W, y * hz * 0.75, 1, "#d8c8ff", 0.3 + 0.6 * (0.5 + 0.5 * math.sin(TAU * (t + p))) * z)
    cx, cy, R = W / 2, 196, 104                                       # the sun, sliced
    d = np.sqrt((X - cx) ** 2 + (Y - cy) ** 2)
    img = add(img, np.exp(-np.clip(d - R, 0, 999) / 34) * 0.42, "#ff3a8c")
    v = (Y - (cy - R)) / (2 * R)
    sl = ((Y - 170) % 15) > 15 * (1 - np.clip((Y - 160) / 90, 0, 0.62))
    sun = (d < R) & ~(sl & (Y > 165))
    img = np.where(sun[..., None], mix(rgb("#ffb03c"), rgb("#ff2f86"), smooth(0.05, 0.6, v)) * 1.5, img)
    r = np.random.RandomState(5)
    for i, (amp, c, e) in enumerate(((84, "#2a1050", "#8a48d8"), (56, "#170a34", "#34c8f0"))):   # wire peaks, open in the middle
        xs = np.arange(0, W + 41, 20 if i else 26)
        ys = r.rand(len(xs)) * amp * (0.12 + np.clip(np.abs(xs - W / 2) / (W / 2), 0, 1) ** 1.3)
        top = hz - np.interp(np.arange(W), xs, ys)[None, :]
        dep = Y - top
        img = np.where(((dep >= 0) & (Y < hz))[..., None], rgb(c), img)
        ln = [[xs[j], hz - ys[j], xs[j + 1], hz - ys[j + 1]] for j in range(len(xs) - 1)]
        ln += [[xs[j], hz - ys[j], xs[j] + (12 if j % 2 else -12), hz] for j in range(len(xs))]
        dl = segs(ln)
        img = np.where(((dl < 0.7) & (Y < hz) & (dep > -1))[..., None], col(e) * 0.85, img)
    z = np.clip((Y - hz) / (H - hz), 1e-3, 1)                         # the floor
    depth = 1 / z
    floor = Y >= hz
    img = np.where(floor[..., None], mix(rgb("#2a0c44"), rgb("#0a0418"), smooth(0, 0.7, z)), img)
    refl = np.exp(-(np.abs(X - cx) / (60 + z * 130)) ** 2) * (1 - z) * (0.6 + 0.4 * np.sin(Y * 1.9 + np.sin(X * 0.05) * 2))
    img = np.where(floor[..., None], add(img, refl * 0.5, "#ff4a90"), img)
    gx = np.abs(((X - cx) * depth / 58 + 0.5) % 1 - 0.5) / depth * 58
    q = depth * 2.0 + t
    gy = np.abs((q + 0.5) % 1 - 0.5) / (2.0 * depth * depth / (H - hz))
    line = np.maximum(np.clip(1.3 - gx, 0, 1), np.clip(1.3 - gy, 0, 1)) * smooth(0.0, 0.10, z)
    halo = np.maximum(np.exp(-gx / 4), np.exp(-gy / 3)) * smooth(0, 0.3, z)
    img = np.where(floor[..., None], add(add(img, line * 0.85, "#ff4ae0"), halo * 0.22, "#b02ae0"), img)
    return finish(img, quiet=0.42, top=0.7)


def hexmesh(t):
    s = 24.0
    w, hh = math.sqrt(3) * s, 1.5 * s
    best = np.full((H, W), 1e9, np.float32)
    cxs, cys = np.zeros((H, W), np.float32), np.zeros((H, W), np.float32)
    r0 = np.round(Y / hh)
    for dr in (-1, 0, 1):
        rw = r0 + dr
        off = (rw % 2) * w / 2
        c = np.round((X - off) / w)
        px, py = c * w + off, rw * hh
        d = (X - px) ** 2 + (Y - py) ** 2
        n = d < best
        best, cxs, cys = np.where(n, d, best), np.where(n, px, cxs), np.where(n, py, cys)
    dx, dy = np.abs(X - cxs), np.abs(Y - cys)
    e = w / 2 - np.maximum(dx, dx * 0.5 + dy * math.sqrt(3) / 2)       # distance to the cell's edge
    idv = (np.sin(cxs * 12.9898 + cys * 78.233) * 43758.5453) % 1
    lift = 0.25 + 0.75 * noise(95, 120)
    h = smooth(1.5, 5, e) * 8 * (0.5 + idv)
    base = mix(rgb("#22343c"), rgb("#36525a"), idv) * (0.7 + 0.4 * fbm(96, 7, 3))[..., None]
    base = base * (0.3 + 0.7 * smooth(1.6, 3.2, e))[..., None]
    img = lit(base, h, [(60, 20, 90, 560, "#9ae8ff", 0.9), (600, 420, 90, 460, "#4a78ff", 0.75)], "#0b1418", 0.55, 0.35, 20)
    wave = np.exp(-(((cxs + cys * 0.6) / 900 - (t * 1.6 - 0.3)) / 0.10) ** 2)
    on = (idv > 0.86) * (0.55 + 0.45 * np.sin(TAU * (t + idv * 7)))
    img = add(img, np.exp(-np.clip(e, 0, 99) / 1.4) * (0.35 + 0.9 * wave), "#22d4ff")
    img = add(img, smooth(3, 5, e) * (on * 0.55 + wave * 0.18 * lift), "#1c9cc8")
    core = (np.abs(e - 9) < 0.8) * on
    img = add(img, core * 0.7, "#aef4ff")
    return finish(img, quiet=0.45, top=0.6)


def neon_rain(t):
    st = 322                                                          # the street
    img = mix(rgb("#0a0c22"), rgb("#36205a"), smooth(0, 1, Y / st))
    img = add(img, fbm(101, 90, 4) * smooth(0, 200, Y) * 0.18, "#7a3aa0")
    r = np.random.RandomState(12)
    for lay, (c, lo, hi, wn) in enumerate((("#241a48", 150, 250, 0.10), ("#150f30", 90, 220, 0.16), ("#0a0818", 30, 190, 0.2))):
        x = -10
        while x < W:                                                  # towers and gables, taller at the sides
            w = r.randint(26, 58)
            side = abs(x + w / 2 - W / 2) / (W / 2)
            ht = lo + (hi - lo) * (0.25 + 0.75 * side) * (0.55 + 0.45 * r.rand())
            top = st - ht
            xs = X - x
            roof = r.randint(0, 3)
            if roof == 0: tp = top + np.abs(xs - w / 2) * 1.5 - w * 0.4
            elif roof == 1: tp = top + (((xs // 6) % 2) * 6)
            else: tp = np.full((H, W), top, np.float32)
            m = (xs >= 0) & (xs < w) & (Y >= tp) & (Y < st)
            img = np.where(m[..., None], rgb(c) * (0.85 + 0.3 * noise(110 + lay, 6))[..., None], img)
            img = np.where((m & ((xs < 1.5) | (Y < tp + 1.5)))[..., None], col(c) * 2.0, img)
            for wy in range(int(top) + 16, st - 14, 13):
                for wx in range(5, w - 6, 9):
                    if r.rand() < wn * (1 + lay * 0.5):
                        k = r.rand()
                        cc = "#ffc46a" if k < 0.6 else "#3ae0ff" if k < 0.85 else "#ff5ad0"
                        img[wy:wy + 6, max(0, x + wx):max(0, x + wx + 4)] = col(cc) * (0.55 + 0.25 * lay)
            x += w + r.randint(-6, 10)
    fl = 1 if (t * 24) % 24 not in (7, 9) else 0.35
    signs = [(58, 150, "#ff3ac8", 1.0, 0), (584, 172, "#22e0ff", fl, 1), (150, 236, "#ffb02e", 1.0, 2), (494, 108, "#8a5cff", 1.0, 3)]
    for x, y, c, k, g in signs:                                       # rune signs on the walls
        its = [[x + (a - 1.5) * 6, y + b * 6, x + (p - 1.5) * 6, y + q * 6] for a, b, p, q in RUNES[(g * 3 + 1) % 10]]
        d = segs(its)
        box = np.maximum(np.abs(X - x) - 17, np.abs(Y - y - 18) - 26)
        img = np.where((box < 0)[..., None], col("#0c0818"), img)
        img = add(img, (np.abs(box) < 0.8) * 0.8 * k, c)
        img = add(img, np.clip(1.9 - d, 0, 1.2) * 1.0 * k, c)
        img = add(img, (glow(x, y + 18, 120, 2.4) * 0.6) * k, c)
    ground = Y >= st                                                  # wet street: the city upside down
    src = np.clip((2 * st - Y - 1 + np.sin(Y * 0.8 + t * TAU) * 1.0), 0, H - 1).astype(int)
    wob = np.clip(X + np.sin(Y * 1.3 + t * TAU) * (1 + (Y - st) * 0.05), 0, W - 1).astype(int)
    mir = img[src, wob]
    pudd = 0.35 + 0.6 * smooth(0.35, 0.65, noise(130, 90, 14))
    flo = rgb("#0b0a1c") * (0.7 + 0.6 * noise(131, 14, 3))[..., None] + mir * (pudd * 0.9)[..., None]
    img = np.where(ground[..., None], flo, img)
    img = np.where((np.abs(Y - st) < 1)[..., None], col("#3a2a68"), img)
    for x, s, v, z, p, q in particles(33, 300):                       # rain
        L = int(7 + z * 13)
        spd = 1 + int(v * 2)
        y = ((p + t * spd * 1.0) % 1) * (H + 40) - 30
        px = x * (W + 60) - y * 0.12
        a = 0.12 + 0.38 * z
        for j in range(L):
            dot(img, px - j * 0.12, y + j, 1, "#9ad4ff" if q < 0.8 else "#d8a0ff", a * (j + 1) / L)
    for x, s, v, z, p, q in particles(35, 40):                        # splashes
        k = (p + t * 2) % 1
        if k < 0.35:
            y = st + 8 + s * (H - st - 12)
            rr = 1 + k * 14
            for sg in (-1, 1): dot(img, x * W + sg * rr, y, 1, "#a8d8ff", 0.6 * (1 - k / 0.35))
    return finish(img, quiet=0.36, top=0.66)


ALL = [("bg_cobble", cobble, 0), ("bg_parchment", parchment, 0), ("bg_planks", planks, 0), ("bg_scales", scales, 0), ("bg_keep_wall", keep_wall, 1),
       ("bg_leather", leather, 0), ("bg_runes", runes, 1), ("bg_embers", embers, 1), ("bg_night_sky", night_sky, 1), ("bg_synthwave", synthwave, 1),
       ("bg_hex", hexmesh, 1), ("bg_neon_rain", neon_rain, 1)]


def job(a):
    i, t = a
    return ALL[i][1](t)


if __name__ == "__main__":
    os.makedirs(SRC, exist_ok=True)
    want = [i for i, x in enumerate(ALL) if len(sys.argv) < 2 or sys.argv[1] == "gif" or x[0] in sys.argv[1:]]
    with Pool() as pool:
        for i, im in zip(want, pool.map(job, [(i, 0.0) for i in want], 1)):
            im.save(os.path.join(SRC, ALL[i][0] + ".png"))
        if "gif" in sys.argv:
            # One picture of everything that moves: a 320x210 crop of each, at 1x.
            N, crops = 24, [("bg_keep_wall", 0, 160), ("bg_runes", 0, 0), ("bg_embers", 160, 200), ("bg_night_sky", 320, 0),
                            ("bg_synthwave", 160, 170), ("bg_hex", 0, 0), ("bg_neon_rain", 320, 160), ("bg_scales", 320, 210)]
            ids = [x[0] for x in ALL]
            sheets = [Image.new("RGB", (4 * 324, 2 * 214)) for _ in range(N)]
            res = pool.map(job, [(ids.index(c[0]), k / N) for c in crops for k in range(N)], 2)
            for j, im in enumerate(res):
                c, k = divmod(j, N)
                x, y = crops[c][1:]
                sheets[k].paste(im.crop((x, y, x + 320, y + 210)), (c % 4 * 324 + 2, c // 4 * 214 + 2))
            sheets[0].save(os.path.join(SRC, "..", "3-motion.gif"), save_all=True, append_images=sheets[1:], duration=110, loop=0)
