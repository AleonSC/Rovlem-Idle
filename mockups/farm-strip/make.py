"""Mockup: Farming's plot strip (FarmScene) redrawn in "living light" at the sprites' own 2x pixel size.

Draws the backdrop loops (bg_<look>.png: 24 frames stacked, 640x72 art px each) and the locked plot's sprite.
Unlit colours first, then lit per pixel by the hour's sun or moon and lamps, then ordered-dithered.
Run: python3 mockups/farm-strip/make.py, then: node mockups/farm-strip/shot.js   (Pillow + numpy; Playwright)
"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw

OUT = os.path.dirname(os.path.abspath(__file__))
W, H, N, TAU = 640, 72, 24, math.tau
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], float) + 0.5) / 16
YY, XX = np.mgrid[0:H, 0:W].astype(float)
DITHER = np.tile(BAYER - 0.5, (H // 4, W // 4))[..., None]
# sky stops, cloud (light, shade), ambient, sun/moon (x, y, colour, strength, reach), lamps
LOOKS = {
    "dawn": ([(112, 128, 190), (236, 168, 176), (255, 222, 170)], ((255, 226, 210), (222, 160, 176)),
             (0.80, 0.70, 0.76), (262, 27, (1.0, 0.72, 0.48), 0.65, 210), 0.35),
    "day": ([(74, 156, 214), (128, 204, 236), (206, 240, 238)], ((255, 255, 250), (196, 222, 236)),
            (0.97, 0.98, 0.94), (262, 12, (1.0, 0.90, 0.62), 0.32, 260), 0.0),
    "dusk": ([(82, 52, 128), (226, 92, 132), (255, 176, 92)], ((255, 190, 150), (176, 84, 134)),
             (0.68, 0.53, 0.58), (262, 27, (1.0, 0.58, 0.28), 0.85, 210), 0.8),
    "night": ([(12, 16, 42), (24, 36, 78), (48, 68, 112)], ((74, 90, 136), (44, 56, 98)),
              (0.34, 0.40, 0.62), (262, 12, (0.6, 0.72, 1.0), 0.30, 200), 1.0),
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


def land():
    """Everything that doesn't move, unlit."""
    r = random.Random(5)
    im = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(im)
    for x in range(W):  # far hills, near fields in strips that follow the slope
        y = int(HILL_Y(x))
        d.line((x, y, x, H), fill=(104, 146, 152))
        if (x * 7 + y) % 11 < 4:
            d.point((x, y), fill=(128, 168, 164))
    for x in range(W):
        y0 = int(LAND_Y(x))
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
        if r.random() < 0.62 and not (352 < x < 432 or 74 < x < 112):
            x += r.randint(-3, 3)
            b = int(LAND_Y(x)) + r.randint(1, 4)
            if r.random() < 0.3:
                pine(d, x, b, r.randint(8, 12))
            else:
                tree(d, r, x, b, r.uniform(3, 5.6), greens[r.choice((0, 0, 0, 1, 1, 1, 1, 2))])
    # windmill tower (its sails turn, frame())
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
    return im


def ground():
    """The near ground the plots stand on: mown grass, then the trodden path along the front."""
    r = random.Random(9)
    im = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(im)
    for x in range(W):
        edge = PATH + round(1.2 * math.sin(x / 13.0) + 0.9 * math.sin(x / 5.0 + 1))
        for y in range(GRASS, H):
            if y < edge:
                stripe = int((x + (y - 50) * (x - W / 2) / 90.0) // 16) % 2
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
    for _ in range(520):
        x, y = r.randrange(W), r.randrange(GRASS + 2, PATH - 2)
        d.line((x, y - 1, x, y), fill=r.choice([(120, 172, 70), (72, 120, 48), (110, 160, 62)]))
    for _ in range(300):
        x, y = r.randrange(W), r.randrange(PATH + 3, H)
        d.line((x, y, x + r.randint(0, 2), y), fill=r.choice([(162, 120, 80), (108, 74, 48), (150, 108, 70)]))
    for _ in range(46):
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


def clouds(look):
    r = random.Random(12)
    light, shade = LOOKS[look][1]
    im = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(im)
    for cx, cy, w in ((44, 13, 34), (168, 9, 46), (330, 8, 40), (468, 13, 52), (570, 19, 34), (620, 9, 30)):
        blobs = [(cx + r.uniform(-w / 2, w / 2), r.uniform(2.5, 5.5)) for _ in range(9)]
        for x, q in blobs:
            q *= 1 - 0.6 * abs(x - cx) / (w / 2)
            d.ellipse((x - q * 1.5, cy - q, x + q * 1.5, cy + q), fill=light + (255,))
        d.rectangle((cx - w / 2 - 6, cy + 1, cx + w / 2 + 6, cy + 9), fill=(0, 0, 0, 0))
        d.line((cx - w / 2, cy + 1, cx + w / 2 - 3, cy + 1), fill=shade + (255,))
        d.line((cx - w / 2 + 5, cy, cx + w / 2 - 8, cy), fill=tuple((a + b) // 2 for a, b in zip(light, shade)) + (255,))
    return im


def sky(look, t):
    stops, _, _, (sx, sy, sc, _, _), _ = LOOKS[look]
    y = np.clip(YY / 36.0, 0, 1)[..., None]
    a, b, c = (np.array(s, float) for s in stops)
    img = np.where(y < 0.5, a + (b - a) * y * 2, b + (c - b) * (y * 2 - 1))
    d = np.hypot(XX - sx, (YY - sy) * 1.3)[..., None]
    glow = np.array(sc) * 255
    img = img + (glow - img) * np.clip(1 - d / 110, 0, 1) ** 2 * (0.35 if look == "night" else 0.75)
    ang = np.arctan2(YY - sy, XX - sx)[..., None]
    if look != "night":
        img += 12 * np.clip(np.sin(ang * 14 + t * TAU), 0, 1) * np.clip(1 - d / 190, 0, 1)
    disc = np.hypot(XX - sx, YY - sy) < (4.6 if look == "night" else 5.6)
    img[disc] = (226, 234, 250) if look == "night" else (255, 250, 222)
    if look == "night":
        img[np.hypot(XX - sx - 2.4, YY - sy + 1.6) < 4.0] = (54, 70, 118)
        r = random.Random(4)
        for _ in range(90):
            x, yy, ph = r.randrange(W), r.randrange(0, 25), r.random()
            k = 0.45 + 0.5 * max(0, math.sin((t + ph) * TAU))
            img[yy, x] = img[yy, x] * (1 - k) + np.array((226, 234, 255)) * k
    return img


LAND, GROUND = land(), ground()


def frame(look, t):
    _, _, amb, (sx, sy, sc, strength, reach), lamps = LOOKS[look]
    img = sky(look, t)
    cl = np.asarray(clouds(look), float)
    img = np.where(cl[..., 3:] > 0, img + (cl[..., :3] - img) * 0.9, img)
    near = LAND.copy()
    d = ImageDraw.Draw(near)
    for k in range(4):  # sails: a quarter turn a loop
        a = (t + k) * TAU / 4 + 0.35
        ca, sa = math.cos(a), math.sin(a)
        hx, hy = 93, 19
        d.polygon([(hx + ca * 3, hy + sa * 3), (hx + ca * 12, hy + sa * 12), (hx + ca * 12 - sa * 2.6, hy + sa * 12 + ca * 2.6),
                   (hx + ca * 3 - sa * 2.6, hy + sa * 3 + ca * 2.6)], fill=(240, 230, 208))
        d.line((hx, hy, hx + ca * 13, hy + sa * 13), fill=(110, 72, 50))
    wheat(d, t)
    fence(d)
    near.alpha_composite(GROUND)
    px = np.asarray(near, float)
    dist = np.hypot(XX - sx, (YY - sy) * 1.6)
    pool = np.clip(1 - dist / reach, 0, 1)[..., None] ** 1.4
    light = np.array(amb) + np.array(sc) * strength * pool
    light = light * (1 - 0.14 * np.clip((YY - 62) / 10, 0, 1))[..., None]
    for lx, ly, rad in ((376, 22, 26), (410, 33, 22), (421, 33, 22)):  # lit windows
        flick = 1 + 0.06 * math.sin(t * TAU * 3 + lx)
        g = np.clip(1 - np.hypot(XX - lx, YY - ly) / rad, 0, 1)[..., None] ** 2
        light = light + np.array((1.0, 0.66, 0.3)) * lamps * 1.1 * flick * g
    lit = px[..., :3] * light
    haze = np.array(LOOKS[look][0][2], float)  # the far land sinks into the horizon's colour
    k = (np.clip((36 - YY) / 12, 0, 1) * 0.16)[..., None]
    lit = lit + (haze - lit) * k
    img = np.where(px[..., 3:] > 0, lit, img)
    if lamps > 0.3:
        for x0, y0, x1, y1 in ((409, 32, 411, 34), (420, 32, 422, 34), (374, 21, 378, 23)):
            img[y0:y1 + 1, x0:x1 + 1] = (255, 214, 120)
    for i in range(5):  # chimney smoke
        p = (t + i / 5) % 1
        x, y, q = 420 + p * 9 + math.sin(p * 7), 17 - p * 14, 1 + p * 2
        m = np.hypot(XX - x, YY - y) < q
        img[m] = img[m] * (0.55 + 0.4 * p) + np.array((214, 212, 216)) * np.array(amb) * (0.45 - 0.4 * p)
    img = np.clip(img, 0, 255) + DITHER * 13
    return np.clip(np.round(img / 13) * 13, 0, 255).astype(np.uint8)


def locked():
    """A plot you haven't opened: a staked-out patch of long grass (48x48, the plot clips' frame)."""
    r = random.Random(2)
    im = Image.new("RGBA", (48, 48))
    d = ImageDraw.Draw(im)
    d.polygon([(6, 34), (41, 34), (45, 44), (2, 44)], fill=(68, 112, 48))
    for _ in range(80):
        y = r.randint(35, 44)
        x = r.randint(4, 43)
        d.line((x, y - r.randint(2, 5), x, y), fill=r.choice([(92, 142, 58), (56, 98, 42), (118, 162, 70), (78, 126, 52)]))
    rope, post, dark = (214, 186, 134), (146, 100, 64), (52, 34, 26)
    for (ax, ay), (bx, by) in (((6, 31), (41, 31)), ((3, 40), (44, 40)), ((6, 31), (3, 40)), ((41, 31), (44, 40))):
        for i in range(41):
            k = i / 40
            d.point((round(ax + (bx - ax) * k), round(ay + (by - ay) * k + 1.6 * math.sin(k * math.pi))), fill=rope)
    for x, y in ((6, 34), (41, 34), (3, 44), (44, 44)):
        d.rectangle((x - 1, y - 6, x + 1, y), fill=dark)
        d.line((x, y - 6, x, y - 1), fill=post)
    return im


if __name__ == "__main__":
    for look in LOOKS:
        out = np.concatenate([frame(look, i / N) for i in range(N)])
        Image.fromarray(out).quantize(128, dither=Image.Dither.NONE).save(os.path.join(OUT, "bg_%s.png" % look), optimize=True)
    locked().save(os.path.join(OUT, "plot_locked.png"))
