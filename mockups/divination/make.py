"""Placeholder art for the Divination mockup, into art/: wisps, energies, jars, the lantern. python3 make.py [sheet.png]
Real art goes through Tools/ArtGen."""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "art"); os.makedirs(OUT, exist_ok=True)
hx = lambda s: [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) for c in s.split()]
save = lambda im, n: im.save(os.path.join(OUT, n + ".png"), optimize=True)
O = (18, 14, 16)
# dark to bright, one ramp per wisp: three of each energy
RAMP = {"dew": hx("1f6b4a 34a06a 6fd48c b8f4b4 f4ffe8"), "fern": hx("2c6a1e 58a02c 98d048 d4f084 fcffdc"), "heart": hx("7a5a14 5cb84c a4e85c ecf88c ffffe8"),
        "cinder": hx("7c2a18 c4501f f08a34 fcc860 fff6cc"), "vent": hx("8a1f28 d83a24 f87428 fcb83c fff4b8"), "magma": hx("6a1420 c42818 fc6420 ffb82c fffbd8"),
        "gloom": hx("2c2450 4c3f86 7c6cc0 b4a8ec ece6ff"), "grave": hx("173f48 2a6f70 4fa89c 94dcc4 e4fff0"), "veil": hx("3c1650 742c8c b050c4 e08cec fde0ff"),
        "rift": hx("1c3a8c 2f74d8 54b8fc a4e8ff f4ffff"), "star": hx("5a4a9c 8c84e0 bcc4ff e4ecff ffffff"), "first": hx("a8782c e4b44c fcdc84 fff4c4 ffffff")}
KIND = {"dew": 0, "fern": 0, "heart": 0, "cinder": 1, "vent": 1, "magma": 1, "gloom": 2, "grave": 2, "veil": 2, "rift": 3, "star": 3, "first": 3}
TIER = {"dew": 0, "cinder": 0, "gloom": 0, "rift": 0, "fern": 1, "vent": 1, "grave": 1, "star": 1, "heart": 2, "magma": 2, "veil": 2, "first": 2}
# silhouettes in units of the body's radius, y down
def flame(): return [(0, -1.75), (.35, -1.05), (.72, -1.3), (.78, -.55), (1, .1), (.72, .82), (0, 1.1), (-.72, .82), (-1, .1), (-.7, -.45), (-.62, -1.05), (-.25, -.8)]
def drop(): return [(.1, -1.7), (.5, -.75), (.92, .05), (.74, .76), (0, 1.08), (-.74, .76), (-.92, .05), (-.42, -.75)]
def hood(): return [(0, -1.25), (.62, -.95), (.95, -.15), (.9, .7), (1.05, 1.6), (.55, 1.15), (.22, 1.85), (-.12, 1.2), (-.55, 1.7), (-.62, 1.05), (-1.05, 1.35), (-.9, .5), (-.95, -.15), (-.62, -.95)]
def star(n=4, inner=.5, r=1.75): return [((r if i % 2 == 0 else inner * 1.25) * math.sin(i * math.pi / n), -(r if i % 2 == 0 else inner * 1.25) * math.cos(i * math.pi / n)) for i in range(2 * n)]
SHAPE = [drop, flame, hood, star]

def body(size, pts, cx, cy, r, ramp, glow=5, outline=False):
    """A silhouette shaded by how deep inside it a pixel is (dark rim, white heart), with a dithered glow round it."""
    big = Image.new("L", (size * 4, size * 4)); ImageDraw.Draw(big).polygon([((cx + x * r) * 4, (cy + y * r) * 4) for x, y in pts], fill=255)
    m = big.resize((size, size), Image.BOX).point(lambda v: 255 if v > 110 else 0)
    px = np.zeros((size, size, 4), np.uint8); yy, xx = np.mgrid[:size, :size]
    out = m
    if glow:
        for k in range(glow):
            out2 = out.filter(ImageFilter.MaxFilter(3)); ring = (np.asarray(out2) > 0) & (np.asarray(out) == 0)
            far = np.hypot(xx - cx, yy - cy) < r * 1.15 + glow + 2
            ring &= far & (((xx + yy) % 2 == 0) | (k < 1)); px[ring] = (*ramp[1 if k > 1 else 2], [150, 110, 90, 64, 40, 26, 18][k]); out = out2
    if outline:
        ring = (np.asarray(m.filter(ImageFilter.MaxFilter(3))) > 0) & (np.asarray(m) == 0); px[ring] = (*O, 255)
    cur, depth = np.asarray(m) > 0, np.zeros((size, size))
    im = m
    while cur.any(): depth += cur; im = im.filter(ImageFilter.MinFilter(3)); cur = np.asarray(im) > 0
    core = np.clip(1 - np.hypot(xx - cx, yy - cy - r * .15) / (r * 1.25), 0, 1)
    v = np.where(depth > 0, np.clip((depth - 1) / max(2.5, r * .5) * .5 + core * .62, 0, .999), -1)
    v = np.where(v >= 0, np.clip(v + ((xx + yy) % 2) * .05, 0, .999), v)
    for i, c in enumerate(ramp): px[(v >= i / 5) & (v < (i + 1) / 5)] = (*c, 255)
    return Image.fromarray(px, "RGBA")

def spark(d, x, y, c, big=False):
    d.point([(x, y)] + ([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)] if big else []), fill=c + (255,))

def wisp(n, size=44):
    k, t, ramp = KIND[n], TIER[n], RAMP[n]; r = (7.2, 8.4, 9.6)[t] * (.9 if k == 3 else 1); cx, cy = size / 2, size / 2 + (2 if k < 2 else -3 if k == 2 else 0)
    im = Image.new("RGBA", (size, size)); d = ImageDraw.Draw(im)
    orbit = lambda a, R, sq=.38: (round(cx + R * math.cos(a)), round(cy + R * sq * math.sin(a)))
    if t == 2:  # the greatest have a ring, its far half behind them
        for i in range(60):
            a = math.pi + math.pi * i / 60; d.point(orbit(a, r * 1.95), fill=ramp[2] + (255,))
    if k == 0:  # leaf wings
        for s in (-1, 1):
            for j in range(1 + (t > 0)):
                x0, y0 = cx + s * r * .8, cy + r * (.1 + j * .5); L = r * (1.05 - j * .25)
                d.polygon([(x0, y0), (x0 + s * L * .45, y0 - L * .75), (x0 + s * L, y0 - L * (.95 - j * .5)), (x0 + s * L * .75, y0 - L * .1)], fill=ramp[1] + (255,))
                d.line([(x0, y0), (x0 + s * L * .85, y0 - L * (.8 - j * .4))], fill=ramp[3] + (255,))
    pts = SHAPE[k]() if k != 3 else star(4 if t == 0 else 8, .5 if t == 0 else .62, 1.8 if t else 1.7)
    if k == 3 and t: pts = [(x * (.72 if i % 4 == 2 else 1), y * (.72 if i % 4 == 2 else 1)) for i, (x, y) in enumerate(pts)]
    b = body(size, pts, cx, cy, r, ramp); im.alpha_composite(b); d = ImageDraw.Draw(im)
    for s in (-1, 1):  # two small eyes
        ex, ey = round(cx - .5 + s * r * .33), round(cy + r * .12); d.rectangle((ex, ey, ex, ey + 1 + (t > 1)), fill=(ramp[0] if k != 2 else (24, 14, 36)) + (255,))
    if t == 2:
        for i in range(60): d.point(orbit(math.pi * i / 60, r * 1.95), fill=ramp[3 if 15 < i < 45 else 2] + (255,))
    for i in range(3 + t * 2):  # motes
        a = i * 2.4 + KIND[n] + .7; R = r * (1.75 + .3 * (i % 2)); spark(d, int(cx + R * math.cos(a)), int(cy + R * .95 * math.sin(a)), ramp[3 + i % 2], i % 3 == 0)
    return im

def icon(kind, ramp):
    """An energy: its sign, burning, with a dark edge like every item."""
    pts = [[(-.95, 1.05), (-1.05, .1), (-.55, -.85), (.45, -1.35), (1.25, -1.45), (1.3, -.5), (.85, .5), (0, 1.0), (-.6, .95), (-1.0, 1.4)], flame(),
           [(1.0 * math.cos(a) * 1.35, math.sin(a) * 1.35) for a in np.linspace(.75, 5.55, 16)] + [(.45 + .95 * math.cos(a), .95 * math.sin(a)) for a in np.linspace(5.2, 1.1, 14)], star(4, .5, 1.75)][kind]
    im = body(32, pts, 15.5 + (2 if kind == 2 else 0), 16 + (2 if kind == 1 else 0), 8.6 if kind != 2 else 9.4, ramp, glow=0, outline=True); d = ImageDraw.Draw(im)
    if kind == 0: d.line([(8, 25), (14, 18), (24, 6)], fill=ramp[0] + (255,)); d.line([(15, 17), (13, 11)], fill=ramp[1] + (255,)); d.line([(17, 15), (23, 15)], fill=ramp[1] + (255,))
    for x, y, b in ((4, 6, 1), (27, 26, 1), (28, 10, 0), (5, 21, 0)): spark(d, x, y, ramp[3], b)
    return im

GOLD = hx("5a3a18 9a6a28 d9a544 f8d880")
def jar(ramp, fill=.6):
    im = Image.new("RGBA", (18, 22)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((1, 5, 16, 21), 3, fill=(38, 48, 60, 235), outline=O + (255,)); top = int(20 - 13 * fill)
    d.rectangle((3, top, 14, 19), fill=ramp[1] + (255,)); d.rectangle((3, top, 14, top + 1), fill=ramp[3] + (255,)); d.rectangle((5, top + 4, 11, 18), fill=ramp[2] + (255,)); d.point([(7, top + 6), (10, top + 5), (8, 17)], fill=ramp[4] + (255,))
    d.line((3, 7, 3, 16), fill=(220, 236, 244, 255)); d.rectangle((4, 2, 13, 5), fill=GOLD[2] + (255,), outline=O + (255,)); d.line((5, 3, 12, 3), fill=GOLD[3] + (255,))
    return im

def lantern(ramp):
    """The skill's sign: a wisp in a lantern."""
    im = Image.new("RGBA", (32, 32)); d = ImageDraw.Draw(im)
    d.arc((10, 0, 21, 11), 180, 360, fill=GOLD[2] + (255,), width=2); d.polygon([(8, 9), (12, 5), (19, 5), (23, 9)], fill=GOLD[2] + (255,), outline=O + (255,)); d.line((12, 6, 19, 6), fill=GOLD[3] + (255,))
    d.rectangle((7, 9, 24, 27), fill=(24, 30, 44, 255), outline=O + (255,)); im.alpha_composite(body(32, drop(), 15.5, 19.5, 5.4, ramp, glow=4)); d = ImageDraw.Draw(im)
    for x in (7, 23): d.rectangle((x, 9, x + 1, 27), fill=GOLD[1] + (255,)); d.line((x, 9, x, 27), fill=GOLD[3] + (255,))
    d.rectangle((5, 27, 26, 30), fill=GOLD[1] + (255,), outline=O + (255,)); d.line((6, 28, 25, 28), fill=GOLD[3] + (255,)); d.rectangle((6, 8, 25, 10), fill=GOLD[1] + (255,)); d.line((6, 8, 25, 8), fill=GOLD[3] + (255,))
    for x, y in ((2, 6), (29, 13), (2, 20)): spark(d, x, y, ramp[3], 1)
    return im

for n in RAMP: save(wisp(n), "wisp_" + n); save(wisp(n).crop((4, 4, 40, 40)), "node_" + n)
MAIN = {"vital": hx("1c5a34 3a9c4c 7cd45c c8f48c f8ffdc"), "ember": RAMP["magma"], "shade": hx("482478 7c44b8 b078e4 dcb4fc fbf0ff"), "astral": RAMP["rift"]}
for k, (n, r) in enumerate(MAIN.items()): save(icon(k, r), "energy_" + n); save(jar(r), "jar_" + n)
save(lantern(hx("1c5c6c 38a4a8 74dcd4 c0f8ec ffffff")), "skill")
if len(sys.argv) > 1:
    ns = ["wisp_" + n for k in range(4) for n in RAMP if KIND[n] == k] + ["energy_" + n for n in MAIN] + ["jar_" + n for n in MAIN] + ["skill"]
    o = Image.new("RGBA", (12 * 140, 2 * 140), (28, 34, 40, 255))
    for i, n in enumerate(ns):
        a = Image.open(os.path.join(OUT, n + ".png")).convert("RGBA"); a = a.resize((a.width * 3, a.height * 3), 0); o.alpha_composite(a, (i % 12 * 140 + 4, i // 12 * 140 + 4))
    o.save(sys.argv[1])
