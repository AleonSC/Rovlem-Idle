"""Placeholder art for the Divination mockup, into art/: wisps, energies, jars, the lantern, omens. python3 make.py [sheet.png]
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
# ---- omens: each has a sign, drawn as a constellation (lines between stars) ----
def arcpts(cx, cy, rx, ry, a, b, n): return [(cx + rx * math.cos(t), cy + ry * math.sin(t)) for t in np.linspace(a, b, n)]
RAVEN = [(-1, -.3), (-.68, -.62), (-.36, -.68), (-.1, -.42), (.3, -.12), (1, .52), (.5, .5), (.2, .62), (-.2, .5), (-.48, .1), (-.55, -.22), (-1, -.3)]
# sign: (filled outline or None, lines, which of their points are stars, the ramp)
SIGNS = {
 "plenty": (None, [[(0, 1), (0, -1)], [(-.12, 1), (-.2, .3), (-.72, -.62)], [(.12, 1), (.2, .3), (.72, -.62)], [(-.3, .42), (.3, .42)]] +
            [[(x, y), (x + s * .24, y - .2)] for x, y in ((0, -.05), (0, -.38), (0, -.7)) for s in (-1, 1)] +
            [[(c * x, y), (c * (x + a), y - b)] for c in (-1, 1) for x, y in ((.36, -.02), (.53, -.32)) for a, b in ((.3, .02), (-.02, .3))], "vital"),
 "vein": ([(-.95, -.3), (-.5, -.8), (.5, -.8), (.95, -.3), (0, .95)], [[(-.95, -.3), (-.5, -.8), (.5, -.8), (.95, -.3), (0, .95), (-.95, -.3)], [(-.95, -.3), (.95, -.3)], [(-.5, -.8), (-.35, -.3), (0, .95), (.35, -.3), (.5, -.8)], [(-.35, -.3), (0, -.8), (.35, -.3)]], "ember"),
 "unseen": (None, [arcpts(0, -.25, 1, .7, math.pi, 0, 9), arcpts(0, -.33, .98, .62, math.pi, 0, 9)] + [[(x, y), (x * 1.3, y + .42)] for x, y in ((-.74, .2), (-.38, .38), (0, .43), (.38, .38), (.74, .2))] + [arcpts(0, -.1, .85, .85, math.pi * 1.22, math.pi * 1.78, 5)], "shade"),
 "beast": ([(-.3, .02), (.3, .02), (.26, .5), (.1, .98), (-.1, .98), (-.26, .5)], [[(-.3, .02), (.3, .02), (.26, .5), (.1, .98), (-.1, .98), (-.26, .5), (-.3, .02)]] +
           [l for c in (-1, 1) for l in ([(c * .2, .02), (c * .42, -.36), (c * .95, -.52), (c * .9, -.98)], [(c * .42, -.36), (c * .3, -.92)], [(c * .68, -.44), (c * .62, -.95)], [(c * .3, .1), (c * .66, .0)])], "vital"),
 "ill": (RAVEN[:-1], [RAVEN, [(-.2, .02), (.2, .3), (.55, .42)], [(-.02, .56), (-.02, .95), (-.24, .95)], [(.2, .6), (.2, .95), (0, .95)]], "ill"),
 "star": ([(x * .72 + .22, y * .72 - .22) for x, y in star(4, .32, 1.05)], [[(x * .72 + .22, y * .72 - .22) for x, y in star(4, .32, 1.05) + star(4, .32, 1.05)[:1]], [(-.12, .08), (-.92, .72)], [(.04, .28), (-.5, .95)], [(-.28, -.14), (-1, .3)]], "astral")}
OMEN = dict(MAIN, ill=hx("5a1420 9c2430 e0483c fc9c6c ffe8cc"))
def sign(n, size=36, r=13):
    fillp, lines, ramp = SIGNS[n]; ramp = OMEN[ramp]; c = size / 2 - .5; at = lambda p: (int(round(c + p[0] * r)), int(round(c + p[1] * r)))
    im = Image.new("RGBA", (size, size)); d = ImageDraw.Draw(im)
    if fillp: d.polygon([at(p) for p in fillp], fill=ramp[1] + (120,))
    for l in lines: d.line([at(p) for p in l], fill=ramp[2] + (255,))
    for l in lines:
        for i, p in enumerate(l):
            if len(l) < 9 or i % 2 == 0: x, y = at(p); d.point((x, y), fill=ramp[4] + (255,))
        x, y = at(l[-1])
        if len(l) > 2 and len(l) < 9: spark(d, x, y, ramp[4], 1)
    return im
def omen(n):
    """The omen as an icon: its sign in a bowl of night, silver-rimmed."""
    im = Image.new("RGBA", (44, 44)); d = ImageDraw.Draw(im); ramp = OMEN[SIGNS[n][2]]
    d.ellipse((1, 1, 42, 42), fill=O + (255,)); d.ellipse((2, 2, 41, 41), fill=GOLD[1] + (255,)); d.arc((2, 2, 41, 41), 180, 300, fill=GOLD[3] + (255,)); d.ellipse((4, 4, 39, 39), fill=O + (255,)); d.ellipse((5, 5, 38, 38), fill=(17, 20, 44, 255))
    for i in range(16):
        a, q = i * 2.4, 4 + (i * 37 % 12); d.point((int(21.5 + q * math.cos(a)), int(21.5 + q * math.sin(a))), fill=(92, 104, 168, 255))
    d.arc((6, 6, 37, 37), 20, 160, fill=ramp[1] + (255,)); im.alpha_composite(sign(n, 44, 12)); return im
def bowl(ramp):
    """A stone scrying bowl on a foot, its water lit by the energy."""
    im = Image.new("RGBA", (36, 26)); d = ImageDraw.Draw(im); S = hx("262a3c 3c4260 5c6488 8c94b8")
    d.rectangle((14, 15, 21, 22), fill=S[1] + (255,), outline=O + (255,)); d.rectangle((9, 21, 26, 25), fill=S[2] + (255,), outline=O + (255,)); d.line((10, 22, 25, 22), fill=S[3] + (255,))
    d.pieslice((1, -8, 34, 18), 0, 180, fill=S[1] + (255,), outline=O + (255,)); d.arc((3, -7, 32, 16), 30, 150, fill=S[0] + (255,), width=2); d.ellipse((1, 1, 34, 10), fill=GOLD[2] + (255,), outline=O + (255,)); d.ellipse((4, 3, 31, 8), fill=ramp[1] + (255,)); d.ellipse((8, 4, 27, 7), fill=ramp[3] + (255,)); d.line((13, 5, 21, 5), fill=ramp[4] + (255,))
    for x in (9, 17, 25): d.rectangle((x, 11, x + 1, 12), fill=GOLD[2] + (255,))
    return im
def night():
    """Where omens are read: a hill with standing stones under the stars (432x50, the part of a backdrop the scene shows)."""
    rng = np.random.RandomState(7); W, H = 432, 50; sky = hx("0c0f28 141a3e 20265a 34326e 524684"); px = np.zeros((H, W, 3), np.uint8)
    B4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16
    for y in range(H):
        for x in range(W): v = min(3.99, y / 40 * 4); i = int(v); px[y, x] = sky[min(4, i + (v - i > B4[y % 4, x % 4]))]
    im = Image.fromarray(px).convert("RGBA"); d = ImageDraw.Draw(im)
    for _ in range(230): x, y = rng.randint(W), int(rng.rand() ** 1.5 * 38); d.point((x, y), fill=[(110, 118, 190, 255), (170, 178, 230, 255), (240, 244, 255, 255)][rng.randint(3)])
    for x in (30, 118, 196, 262, 330, 402): spark(d, x, 4 + x % 13, (226, 232, 255), 1)
    d.point([(x, y) for x in range(350, 372) for y in range(1, 23) if (x - 361) ** 2 + (y - 12) ** 2 < 84 and (x - 356) ** 2 + (y - 10) ** 2 > 78], fill=(240, 236, 210, 255))
    ridge = lambda x, a, b, c: int(a + b * math.sin(x / 41 + c) + b * .6 * math.sin(x / 17 + c * 2))
    for x in range(W): d.line((x, ridge(x, 33, 3, 1), x, H), fill=(28, 30, 66, 255)); d.point((x, ridge(x, 33, 3, 1)), fill=(62, 62, 116, 255))
    for x, h, w in ((12, 20, 8), (34, 25, 9), (150, 22, 8), (172, 27, 10), (236, 24, 9), (290, 21, 8), (312, 28, 10), (384, 23, 9), (410, 19, 8)):
        d.polygon([(x, 44), (x + 1, 44 - h + 2), (x + 3, 44 - h), (x + w - 2, 45 - h), (x + w, 44)], fill=(48, 50, 84, 255), outline=(16, 18, 36, 255)); d.line((x + 2, 42, x + 3, 46 - h), fill=(96, 100, 150, 255)); d.point([(x + w // 2 + 1, 44 - h // 2), (x + w // 2 + 1, 46 - h // 2), (x + w // 2, 45 - h // 2)], fill=(116, 220, 212, 255))
    for x in range(W):
        y = ridge(x, 42, 1, 3); d.line((x, y, x, H), fill=(20, 34, 40, 255)); d.point((x, y), fill=(58, 96, 88, 255))
        if x * 7 % 5 == 0: d.point((x, y - 1), fill=(44, 76, 72, 255)); d.point((x, y + 3 + x % 4), fill=(34, 56, 56, 255))
    return im
for n in SIGNS: save(sign(n), "sign_" + n); save(omen(n), "omen_" + n); save(bowl(OMEN[SIGNS[n][2]]), "bowl_" + n)
save(night(), "night")

if len(sys.argv) > 1:
    ns = ["wisp_" + n for k in range(4) for n in RAMP if KIND[n] == k] + ["energy_" + n for n in MAIN] + ["jar_" + n for n in MAIN] + ["skill"] + [p + n for p in ("omen_", "sign_") for n in SIGNS] + ["bowl_plenty", "bowl_ill"]
    o = Image.new("RGBA", (12 * 140, 4 * 140), (28, 34, 40, 255))
    for i, n in enumerate(ns):
        a = Image.open(os.path.join(OUT, n + ".png")).convert("RGBA"); a = a.resize((a.width * 3, a.height * 3), 0); o.alpha_composite(a, (i % 12 * 140 + 4, i // 12 * 140 + 4))
    o.save(sys.argv[1])
