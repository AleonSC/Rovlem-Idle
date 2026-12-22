"""Farming's plot strip (FarmScene; mockups/farm-strip): a farm in "living light" at the plots' own 2x pixel size.

Drawn unlit, lit per pixel for each look (DayLight: night, dawn, day, dusk), then ordered-dithered. The land's sky is
see-through, so the game's own sun, moon, stars and drifting clouds show behind it (FarmStripSky.cs).
- fx(): the land per look, "farmstrip_living_<look>" (BackdropFx, cross-faded by LivingLooks): a still plus small loops
  over it where something moves (the windmill's sails, the chimney's smoke, the wheat with a gust rolling through).
- build(): Art/FarmStrip: the sky per look (and with 200 more rows on top for the taller views: skytall_), stars, clouds (white parts, tinted in game), a locked plot, a ripe plot's
  glow and sparkles.
Only + - * / sqrt floor on numpy (as living_looks.py), so the art check matches on any CPU."""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw

from .backdrop_styles import BAYER
from .core import ART

X0 = 160  # the farm's place in the strip: the middle (barn, sun side) is what a phone shows
W, H, N, FPS, TAU = 960, 72, 24, 12, math.tau
YY, XX = np.mgrid[0:H, 0:W].astype(np.float64)
DITHER = np.tile(BAYER - 0.5, (H // 4, W // 4))[..., None]
# look: sky stops, ambient, low sun or moon (x, colour, strength), lamps
LOOKS = {
    "night": ([(12, 16, 42), (24, 36, 78), (48, 68, 112)], (0.38, 0.44, 0.66), (480, (0.6, 0.72, 1.0), 0.14), 1.0),
    "dawn": ([(112, 128, 190), (236, 168, 176), (255, 222, 170)], (0.82, 0.72, 0.78), (700, (1.0, 0.72, 0.48), 0.45), 0.35),
    "day": ([(74, 156, 214), (128, 204, 236), (206, 240, 238)], (0.98, 0.99, 0.95), (480, (1.0, 0.90, 0.62), 0.16), 0.0),
    "dusk": ([(82, 52, 128), (226, 92, 132), (255, 176, 92)], (0.72, 0.56, 0.60), (260, (1.0, 0.58, 0.28), 0.62), 0.8),
}
HILL_Y = lambda x: 27 + 2.5 * math.sin(x / 61.0) + 1.5 * math.sin(x / 23.0 + 1)
LAND_Y = lambda x: 32 + 2.5 * math.sin(x / 88.0 + 2) + 1.2 * math.sin(x / 31.0)
WHEAT, FENCE, GRASS, PATH = 39, 45, 48, 60


def tree(d, r, x, base, s, tones):
    d.rectangle((x, base - 3, x + 1, base), fill=(84, 56, 38))
    for tone, off, k in ((0, 0, 1.0), (1, -0.18, 0.78), (2, -0.38, 0.42)):
        for ox, oy, q in ((-0.55, 0.1, 0.62), (0.5, 0.15, 0.6), (0, -0.35, 0.72)):
            cx, cy, rr = x + 0.5 + s * (ox + off * 0.7), base - 2 - s + s * (oy + off), max(1, s * q * k)
            d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=tones[tone])


def pine(d, x, base, h):
    for i in range(h):
        w = 1 + (i % 4) * 0.9 + i * 0.28
        d.line((x - w, base - h + i, x + w, base - h + i), fill=(34, 78, 62))
        d.line((x - w, base - h + i, x - w * 0.3, base - h + i), fill=(52, 104, 74))


def land(seed=5, phase=0, x0=X0):
    """Everything that doesn't move, unlit. Another farm along the valley: its own trees (seed), stretch of hills (phase) and
    place for its buildings (x0)."""
    r = random.Random(seed)
    im = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(im)
    for x in range(W):  # far hills, near fields in strips that follow the slope
        y = int(HILL_Y(x + phase))
        d.line((x, y, x, H), fill=(104, 146, 152))
        if (x * 7 + y) % 11 < 4:
            d.point((x, y), fill=(128, 168, 164))
    for x in range(W):
        y0 = int(LAND_Y(x + phase))
        for y in range(y0, GRASS + 2):
            field = int((x + (y - y0) * 3 + 20 * math.sin(x / 50)) // 74) % 4
            c = [(112, 160, 70), (92, 142, 64), (150, 166, 78), (82, 130, 62)][field]
            if field in (0, 2) and (x + (y - y0) * 3) % 5 == 0:
                c = tuple(int(v * 0.86) for v in c)
            if y == y0:
                c = tuple(min(255, v + 22) for v in c)
            d.point((x, y), fill=c)
    greens = [((44, 92, 52), (66, 122, 60), (104, 156, 74)), ((52, 104, 50), (80, 136, 58), (124, 170, 76)),
              ((150, 78, 36), (196, 108, 44), (232, 150, 66))]
    for x in range(4, W, 9):
        if r.random() < 0.62 and not (352 < x - x0 < 432 or 74 < x - x0 < 112):
            x += r.randint(-3, 3)
            b = int(LAND_Y(x + phase)) + r.randint(1, 4)
            if r.random() < 0.3:
                pine(d, x, b, r.randint(8, 12))
            else:
                tree(d, r, x, b, r.uniform(3, 5.6), greens[r.choice((0, 0, 0, 1, 1, 1, 1, 2))])
    far, im = im, Image.new("RGBA", (W, H))  # the buildings, drawn from the farm's own left edge
    d = ImageDraw.Draw(im)
    # windmill tower (its sails turn, _land_frame())
    d.polygon([(89, 20), (97, 20), (99, 37), (87, 37)], fill=(232, 222, 200))
    d.polygon([(94, 20), (97, 20), (99, 37), (95, 37)], fill=(192, 178, 160))
    d.polygon([(88, 20), (93, 14), (98, 20)], fill=(150, 72, 50))
    d.rectangle((92, 32, 94, 37), fill=(92, 58, 42))
    # barn, silo, farmhouse
    d.rectangle((364, 24, 388, 39), fill=(186, 58, 46))
    for x in range(366, 388, 3):
        d.line((x, 24, x, 39), fill=(160, 46, 40))
    d.polygon([(361, 25), (366, 17), (376, 13), (386, 17), (391, 25)], fill=(108, 54, 44))
    d.polygon([(361, 25), (366, 17), (376, 13), (376, 15), (367, 19), (364, 25)], fill=(146, 76, 56))
    d.rectangle((371, 30, 381, 39), fill=(236, 222, 204))
    d.rectangle((372, 31, 380, 39), fill=(150, 42, 38))
    d.line((372, 31, 380, 39), fill=(236, 222, 204))
    d.line((380, 31, 372, 39), fill=(236, 222, 204))
    d.rectangle((374, 20, 378, 24), fill=(70, 38, 34))
    d.rectangle((393, 17, 399, 39), fill=(182, 184, 178))
    d.rectangle((397, 17, 399, 39), fill=(146, 150, 150))
    d.pieslice((393, 13, 399, 21), 180, 360, fill=(126, 132, 140))
    for y in range(21, 39, 4):
        d.line((393, y, 399, y), fill=(140, 144, 144))
    d.rectangle((407, 29, 424, 39), fill=(214, 184, 140))
    d.polygon([(404, 30), (409, 22), (422, 22), (427, 30)], fill=(140, 78, 52))
    d.line((409, 22, 422, 22), fill=(182, 110, 72))
    d.rectangle((419, 18, 421, 24), fill=(126, 104, 96))
    d.rectangle((414, 33, 417, 39), fill=(96, 60, 42))
    d.rectangle((409, 32, 411, 34), fill=(70, 62, 66))
    d.rectangle((420, 32, 422, 34), fill=(70, 62, 66))
    far.paste(im, (x0, 0), im)
    return far


def ground():
    """The near ground the plots stand on: mown grass, then the trodden path along the front."""
    r = random.Random(9)
    im = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(im)
    for x in range(W):
        edge = PATH + round(1.2 * math.sin(x / 13.0) + 0.9 * math.sin(x / 5.0 + 1))
        for y in range(GRASS, H):
            if y < edge:
                stripe = int((x + (y - 50) * (x - W / 2) / 120.0) // 16) % 2
                c = (98, 150, 58) if stripe else (86, 138, 54)
                if y == GRASS:
                    c = (124, 172, 72)
            elif y == edge:
                c = (58, 88, 40)
            else:
                c = (142, 100, 64) if y < edge + 3 else (128, 88, 57)
                if y > 69:
                    c = (108, 74, 50)
            d.point((x, y), fill=c)
    for _ in range(780):
        x, y = r.randrange(W), r.randrange(GRASS + 2, PATH - 2)
        d.line((x, y - 1, x, y), fill=r.choice([(120, 172, 70), (72, 120, 48), (110, 160, 62)]))
    for _ in range(450):
        x, y = r.randrange(W), r.randrange(PATH + 3, H)
        d.line((x, y, x + r.randint(0, 2), y), fill=r.choice([(162, 120, 80), (108, 74, 48), (150, 108, 70)]))
    for _ in range(70):
        x, y = r.randrange(W), r.randrange(GRASS + 3, PATH - 2)
        c = r.choice([(250, 240, 214), (246, 206, 90), (232, 130, 140)])
        d.point((x, y - 1), fill=c)
        d.point((x, y), fill=(62, 108, 44))
    for x in range(W):  # tufts over the path's edge
        if r.random() < 0.22:
            y = PATH + round(1.2 * math.sin(x / 13.0) + 0.9 * math.sin(x / 5.0 + 1))
            d.line((x, y, x, y + r.randint(1, 2)), fill=(86, 138, 54))
    return im


def fence(d):
    for y, c in ((FENCE - 3, (150, 104, 68)), (FENCE + 1, (134, 90, 58))):
        d.line((0, y, W, y), fill=c)
        d.line((0, y + 1, W, y + 1), fill=(88, 58, 40))
    for x in range(6, W, 18):
        d.rectangle((x, FENCE - 6, x + 2, GRASS + 1), fill=(150, 104, 68))
        d.line((x + 2, FENCE - 6, x + 2, GRASS + 1), fill=(92, 60, 42))
        d.line((x, FENCE - 6, x + 1, FENCE - 6), fill=(196, 148, 100))


WHEAT_R = random.Random(3)
STALKS = [(x, WHEAT_R.randint(-2, 1), WHEAT_R.random()) for x in range(0, W)]


def wheat(d, t):
    """A ripe field behind the fence; one gust a loop rolls through it."""
    d.rectangle((0, WHEAT + 2, W, GRASS), fill=(150, 112, 44))
    for x, dy, k in STALKS:
        gust = max(0, math.sin(x / 52.0 - t * TAU)) ** 3
        lean = 1 if gust > 0.45 else 0
        c = (226, 182, 82) if k < 0.45 else (198, 150, 60) if k < 0.8 else (242, 208, 112)
        c = tuple(min(255, int(v * (1 + 0.16 * gust))) for v in c)
        y = WHEAT + dy + lean
        d.line((x, y + 2, x, GRASS), fill=tuple(int(v * 0.8) for v in c))
        d.line((x + lean, y, x + lean, y + 2), fill=c)


def _clouds():
    """The clouds, lit part and shaded undersides, white (tinted in game); the strip wraps, so they drift for ever."""
    r = random.Random(12)
    parts = [Image.new("RGBA", (W, H)) for _ in range(2)]
    light, shade = (ImageDraw.Draw(p) for p in parts)
    white = (255, 255, 255, 255)
    for cx, cy, w in ((70, 13, 34), (204, 9, 46), (328, 17, 30), (450, 8, 40), (590, 13, 52), (716, 19, 34), (850, 10, 44)):
        for _ in range(9):
            x, q = cx + r.uniform(-w / 2, w / 2), r.uniform(2.5, 5.5)
            q *= 1 - 0.6 * abs(x - cx) / (w / 2)
            light.ellipse((x - q * 1.5, cy - q, x + q * 1.5, cy + q), fill=white)
        light.rectangle((cx - w / 2 - 8, cy + 1, cx + w / 2 + 8, cy + 9), fill=(0, 0, 0, 0))
        shade.line((cx - w / 2, cy + 1, cx + w / 2 - 3, cy + 1), fill=white)
    return parts


def _sky(look):
    stops = LOOKS[look][0]
    y = np.clip(YY / 36.0, 0, 1)[..., None]
    a, b, c = (np.array(s, np.float64) for s in stops)
    return _dither(np.where(y < 0.5, a + (b - a) * y * 2, b + (c - b) * (y * 2 - 1)))


TALL = 200  # rows of sky over the strip's own, for the title and launch screens (FarmStripSky.View)
DEEP = {"night": (5, 6, 20), "dawn": (62, 74, 138), "day": (38, 104, 176), "dusk": (34, 24, 78)}


def tall_sky(look):
    """The strip's sky with TALL more rows on top: down to its deep colour 72 rows up, then slowly darker."""
    top, second = (np.array(s, np.float64) for s in LOOKS[look][0][:2])
    deep, own = np.array(DEEP[look], np.float64), _sky(look)
    start = top + (second - top) * .22  # the strip's darkest rows go: one gradient all the way up
    up = np.arange(TALL, 0, -1)[:, None, None]
    near, far = np.clip(up / 72.0, 0, 1), np.clip((up - 72) / (TALL - 72), 0, 1)
    near = near * (1.6 - .6 * near)
    img = np.broadcast_to((start * (1 - near) + deep * near) * (1 - .3 * far), (TALL, W, 3))
    img = np.clip(img + np.tile(DITHER, (TALL // H + 1, 1, 1))[:TALL] * 13, 0, 255)
    img = np.clip(np.floor(img / 6.5 + .5) * 6.5, 0, 255).astype(np.uint8)
    k = np.clip(YY / 8.0, 0, 1)[..., None]
    join = _dither(start * (1 - k) + (top + (second - top) * .5) * k)
    return np.vstack([img, join[:9], own[9:]])


def _stars(k):
    r = random.Random(40 + k)
    im = Image.new("RGBA", (W, H))
    for _ in range(70):
        im.putpixel((r.randrange(W), r.randrange(0, 26)), (226, 234, 255, r.choice((130, 190, 255))))
    return im


def _dither(img):
    img = np.clip(img, 0, 255) + DITHER * 13
    return np.clip(np.floor(img / 13 + 0.5) * 13, 0, 255).astype(np.uint8)


def _dist(x, y, ky=1.0):
    return np.sqrt((XX - x) ** 2 + ((YY - y) * ky) ** 2)


LAND, GROUND = land(), ground()
FLIES = [(random.Random(70 + i).randrange(W), 38 + i * 5 % 11, i * 0.37 % 1) for i in range(26)]


def sails(d, t, x0=X0):
    """The windmill's sails: a quarter turn a loop."""
    for k in range(4):
        a = (t + k) * TAU / 4 + 0.35
        ca, sa = math.cos(a), math.sin(a)
        hx, hy = x0 + 93, 19
        d.polygon([(hx + ca * 3, hy + sa * 3), (hx + ca * 12, hy + sa * 12), (hx + ca * 12 - sa * 2.6, hy + sa * 12 + ca * 2.6),
                   (hx + ca * 3 - sa * 2.6, hy + sa * 3 + ca * 2.6)], fill=(240, 230, 208))
        d.line((hx, hy, hx + ca * 13, hy + sa * 13), fill=(110, 72, 50))


def light_land(near, look, t, x0=X0):
    """An unlit land (RGBA, the sky see-through) lit for the look at loop time t: lamps, fireflies, chimney smoke."""
    stops, amb, (sx, sc, strength), lamps = LOOKS[look]
    px = np.asarray(near).astype(np.float64)
    pool = np.clip(1 - _dist(sx, 26, 1.6) / 420, 0, 1)[..., None]
    light = np.array(amb) + np.array(sc) * strength * pool
    light = light * (1 - 0.14 * np.clip((YY - 62) / 10, 0, 1))[..., None]
    for lx, ly, rad in ((376, 22, 26), (410, 33, 22), (421, 33, 22)):  # lit windows
        g = np.clip(1 - _dist(x0 + lx, ly) / rad, 0, 1)[..., None]
        light = light + np.array((1.0, 0.66, 0.3)) * lamps * 1.1 * g * g
    lit = px[..., :3] * light
    k = (np.clip((36 - YY) / 12, 0, 1) * 0.16)[..., None]  # the far land sinks into the horizon's colour
    lit = lit + (np.array(stops[2], np.float64) - lit) * k
    if lamps > 0.3:
        for wx, y0, x1, y1 in ((409, 32, 411, 34), (420, 32, 422, 34), (374, 21, 378, 23)):
            lit[y0:y1 + 1, x0 + wx:x0 + x1 + 1] = (255, 214, 120)
    if lamps > 0.7:
        for x, y, ph in FLIES:
            b = math.sin(((t + ph) % 1) * math.pi)
            if b > 0.5:
                lit[y, x] = lit[y, x] * (1 - b) + np.array((222, 255, 130)) * b
    out = np.dstack([_dither(lit), px[..., 3].astype(np.uint8)])
    out[out[..., 3] == 0] = 0
    for i in range(5):  # chimney smoke
        p = (t + i / 5) % 1
        m = (_dist(x0 + 420 + p * 9 + math.sin(p * 7), 17 - p * 14) < 1 + p * 2) & (out[..., 3] == 0)
        c = [int(v * a) for v, a in zip((214, 212, 216), amb)]
        out[m] = c + [int(130 * (1 - p))]
    return Image.fromarray(out, "RGBA")


def _land_frame(look, t):
    """Everything under the sky at loop time t, lit (RGBA, the sky see-through)."""
    near = LAND.copy()
    d = ImageDraw.Draw(near)
    sails(d, t)
    wheat(d, t)
    fence(d)
    near.alpha_composite(GROUND)
    return light_land(near, look, t)


# Where something moves: the sails, the smoke and the wheat behind the fence (x, y, right, bottom).
MOVING = {"mill": (X0 + 78, 4, X0 + 109, 36), "smoke": (X0 + 414, 0, X0 + 436, 24), "wheat": (0, 36, W, 50)}


def fx():
    """Spec name -> its BackdropFx loops: the still land, then the moving places over it."""
    out = {}
    for look in LOOKS:
        frames = [_land_frame(look, i / N) for i in range(N)]
        a = np.stack([np.asarray(f) for f in frames])
        still = a[0].copy()
        still[a[..., 3].min(axis=0) == 0] = 0  # where the sky ever shows through, only the loops draw
        rest = a.max(axis=0) != a.min(axis=0)
        for x0, y0, x1, y1 in MOVING.values():
            rest[y0:y1, x0:x1] = False
        assert not rest.any(), "farm strip: something moves outside MOVING"
        loops = [("farmstrip_%s" % look, 0, 0, FPS, [Image.fromarray(still, "RGBA")])]
        loops += [("farmstrip_%s_%s" % (look, name), box[0], box[1], FPS, [f.crop(box) for f in frames])
                  for name, box in MOVING.items()]
        out["farmstrip_living_" + look] = {"scene_w": W, "scene_h": H, "loops": loops}
    return out


def _locked():
    """A plot you haven't opened: a staked-out patch of long grass (48x48, standing where the plots' clips do)."""
    r = random.Random(2)
    im = Image.new("RGBA", (48, 48))
    d = ImageDraw.Draw(im)
    d.polygon([(6, 34), (31, 34), (33, 44), (4, 44)], fill=(68, 112, 48))
    for _ in range(64):
        x, y = r.randint(5, 32), r.randint(35, 44)
        d.line((x, y - r.randint(2, 5), x, y), fill=r.choice([(92, 142, 58), (56, 98, 42), (118, 162, 70), (78, 126, 52)]))
    for (ax, ay), (bx, by) in (((6, 31), (31, 31)), ((4, 40), (33, 40)), ((6, 31), (4, 40)), ((31, 31), (33, 40))):
        for i in range(31):
            k = i / 30
            d.point((round(ax + (bx - ax) * k), round(ay + (by - ay) * k + 1.6 * math.sin(k * math.pi))), fill=(214, 186, 134))
    for x, y in ((6, 34), (31, 34), (4, 44), (33, 44)):
        d.rectangle((x - 1, y - 6, x + 1, y), fill=(52, 34, 26))
        d.line((x, y - 6, x, y - 1), fill=(146, 100, 64))
    return im


def _glow():
    """Warm light behind a ripe plot, in three hard steps (48x48; its opacity breathes in game)."""
    im = Image.new("RGBA", (48, 48))
    d = ImageDraw.Draw(im)
    for rx, a in ((23, 34), (18, 64), (13, 96)):
        d.ellipse((24 - rx, 32 - rx * 0.62, 24 + rx, 32 + rx * 0.62), fill=(255, 226, 130, a))
    return im


def _sparkles():
    """Three sparkles rising off a ripe plot (a strip of 24 frames, 48x48 each; the plot stands at x 2-34)."""
    im = Image.new("RGBA", (48 * N, 48))
    d = ImageDraw.Draw(im)
    for f in range(N):
        for j, x in enumerate((5, 21, 30)):
            p = (f / N + j / 3) % 1
            if p >= 0.8:
                continue
            sx, sy, big = f * 48 + x, round(32 - p * 14 - j * 2), 0.25 < p < 0.6
            c = (255, 251, 224, 255) if big else (255, 232, 150, 205)
            d.point((sx, sy), fill=c)
            if big:
                d.line((sx - 1, sy, sx + 1, sy), fill=c)
                d.line((sx, sy - 1, sx, sy + 1), fill=c)
    return im


def build():
    d = os.path.join(ART, "FarmStrip")
    os.makedirs(d, exist_ok=True)
    for old in os.listdir(d):  # all generated: clear renamed ones
        if old.endswith(".png"):
            os.remove(os.path.join(d, old))
    out = {"sky_" + look: Image.fromarray(_sky(look), "RGB") for look in LOOKS}
    out.update({"skytall_" + look: Image.fromarray(tall_sky(look), "RGB") for look in LOOKS})
    out.update({"stars_%d" % k: _stars(k) for k in range(2)})
    out["clouds_light"], out["clouds_shade"] = _clouds()
    out.update(plot_locked=_locked(), ripe_glow=_glow(), ripe_spark=_sparkles())
    for name, img in out.items():
        img.save(os.path.join(d, name + ".png"))
