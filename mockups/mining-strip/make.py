"""Mockup: Mining's work scene as a "living plot strip" (mockups/farm-strip's recipe): the mine in living light at the
sprites' own 2x pixels, the ore you're mining in the wall, a fixed spot for each of the crew of five.

Draws the backdrop loops (bg_<rock>.png: 24 frames stacked, 640x72 art px each) and an unhired worker's spot.
Unlit colours first, then lit per pixel by the lanterns, then ordered-dithered.
Run: python3 mockups/mining-strip/make.py, then: node mockups/mining-strip/shot.js   (Pillow + numpy; Playwright)
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(OUT, "..", "..", "Tools", "ArtGen"))
from art import mine_walls as mw  # noqa: E402

W, H, N, TAU = 640, 72, 24, math.tau
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], float) + 0.5) / 16
YY, XX = np.mgrid[0:H, 0:W].astype(float)
DITHER = np.tile(BAYER - 0.5, (H // 4, W // 4))[..., None]
FLOOR, RAIL = 50, 53                     # the wall's foot; the cart's track runs just in front of it
LAMPS = [(70, 17), (198, 17), (318, 17), (440, 17), (566, 17)]
PROPS = [8, 134, 258, 380, 504, 628]
CAVES = [(166, 27, 0.2), (414, 30, 0.6)]   # side tunnels: middle, width, the far lantern's beat
DRIPS = [(286, 0.1), (538, 0.6)]
# how much the ore itself glows (0: only lamplight shows it), and its glow colour
ROCKS = {"rock_copper": (0, None), "rock_gold": (0, None), "rock_coal": (0, None), "rock_ruby": (0.25, (1.0, 0.25, 0.4)),
         "rock_aurorite": (0.6, (0.4, 1.0, 0.65)), "rock_rift_vein": (0.7, (0.7, 0.66, 1.0))}


def noise(seed, nx, ny):
    r = np.random.RandomState(seed)
    g = Image.fromarray((r.rand(ny, nx) * 255).astype(np.uint8))
    return np.asarray(g.resize((W, H), Image.BICUBIC), float) / 255


def rock():
    """The bare wall: chipped slabs, each lit on its top left edge, so it reads as hewn stone rather than noise."""
    r = random.Random(11)
    im = Image.new("RGB", (W, H), (84, 74, 70))
    d = ImageDraw.Draw(im)
    for _ in range(1500):
        x, y, s = r.randint(-8, W), r.randint(-4, FLOOR), r.randint(4, 11)
        k = r.uniform(0.74, 1.16)
        c = tuple(int(v * k) for v in r.choice([(98, 86, 80), (88, 80, 80), (106, 90, 78), (80, 72, 74)]))
        pts = [(x, y + r.randint(0, 2)), (x + s, y), (x + s + r.randint(0, 3), y + s * 0.6), (x + r.randint(0, 3), y + s * 0.7)]
        d.polygon(pts, fill=c)
        d.line(pts[:2], fill=tuple(min(255, int(v * 1.28)) for v in c))
        d.line(pts[2:], fill=tuple(int(v * 0.62) for v in c))
    a = np.asarray(im, float) * (0.72 + 0.56 * noise(4, 30, 6))[..., None]
    return a


def ore(rock_id):
    """The game's own ore wall (art/mine_walls.py), five different stretches of it, lifted off its plain rock."""
    out = np.zeros((H, W, 4))
    fn = mw.WALLS.get(rock_id) or (mw.gem_clumps if rock_id[5:] in mw.GEMS else mw.fantasy)(mw.ORE[rock_id])
    for k in range(5):
        wl = mw.Wall(seed=3 + k * 7)
        wl.ok = lambda x, y: 8 <= y <= 38          # no posts or lanterns of its own
        bare = np.asarray(wl.img.convert("RGB"), float)
        fn(wl)
        a = np.asarray(wl.img.convert("RGB"), float)
        hit = np.abs(a - bare).sum(2) > 6
        y0, x0 = 5, k * 128
        out[y0:y0 + 40, x0:x0 + 128, :3][hit[:40]] = a[:40][hit[:40]] * 1.12
        out[y0:y0 + 40, x0:x0 + 128, 3][hit[:40]] = 1
    return out


def floor(d, r):
    for y in range(FLOOR, H):
        for x in range(W):
            k = 1.1 if y == FLOOR else 0.94 + 0.012 * (y - FLOOR)
            d.point((x, y), fill=tuple(int(v * k) for v in (94, 78, 66)))
    for _ in range(900):
        x, y = r.randrange(W), r.randrange(FLOOR + 1, H)
        d.line((x, y, x + r.randint(0, 3), y), fill=r.choice([(116, 98, 82), (74, 60, 52), (104, 86, 70), (84, 70, 62)]))
    for x in range(1, W, 8):                    # sleepers and the two rails
        d.rectangle((x, RAIL + 1, x + 4, RAIL + 4), fill=(104, 72, 46))
        d.line((x, RAIL + 4, x + 4, RAIL + 4), fill=(62, 42, 30))
    for y in (RAIL, RAIL + 4):
        d.line((0, y, W, y), fill=(168, 164, 166))
        d.line((0, y + 1, W, y + 1), fill=(74, 68, 70))
    for _ in range(90):                          # loose stones
        x, y = r.randrange(W), r.choice([FLOOR, FLOOR + 1, 62, 65, 68, 70])
        s = r.randint(1, 3)
        d.rectangle((x, y - s // 2, x + s, y), fill=(122, 110, 104))
        d.line((x, y + 1, x + s, y + 1), fill=(52, 44, 40))


def timber(d):
    wood, hi, lo = (128, 86, 52), (170, 120, 74), (74, 48, 32)
    d.rectangle((0, 0, W, 3), fill=(40, 33, 32))
    d.rectangle((0, 4, W, 8), fill=wood)
    d.line((0, 4, W, 4), fill=hi)
    d.line((0, 8, W, 8), fill=lo)
    for x in range(0, W, 37):
        d.line((x, 6, x + 21, 6), fill=(106, 70, 44))
    for x in PROPS:
        d.rectangle((x - 3, 9, x + 3, FLOOR + 1), fill=wood)
        d.line((x - 3, 9, x - 3, FLOOR + 1), fill=hi)
        d.line((x + 3, 9, x + 3, FLOOR + 1), fill=lo)
        d.line((x, 14, x, 26), fill=(106, 70, 44))
        d.line((x + 1, 31, x + 1, 44), fill=(106, 70, 44))
        for s in (-1, 1):                        # braces to the beam
            d.polygon([(x + s * 4, 9), (x + s * 13, 9), (x + s * 4, 18)], fill=(112, 74, 46))
            d.line((x + s * 13, 9, x + s * 4, 18), fill=lo)
        d.rectangle((x - 4, 3, x + 4, 9), fill=(92, 88, 92))        # iron strap over the joint
        d.line((x - 4, 3, x + 4, 3), fill=(150, 146, 150))
        d.rectangle((x - 5, FLOOR, x + 5, FLOOR + 2), fill=(96, 86, 82))   # stone foot


def cave_mask(cx, w):
    r = random.Random(cx)
    m = np.zeros((H, W), bool)
    for x in range(cx - w // 2, cx + w // 2 + 1):
        k = (x - cx) / (w / 2)
        top = 17 + 13 * abs(k) ** 2.6 + r.choice((0, 0, 1))
        m[int(top):FLOOR, x] = True
    return m


def scene(rock_id):
    """Albedo, plus where the ore is (it glints, and the strange metals glow)."""
    alb = rock()
    o = ore(rock_id)
    caves = [cave_mask(cx, w) for cx, w, _ in CAVES]
    hole = np.any(caves, axis=0)
    omask = (o[..., 3] > 0) & ~hole
    omask[FLOOR:] = False
    alb[omask] = o[..., :3][omask]
    lay = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(lay)
    r = random.Random(6)
    floor(d, r)
    timber(d)
    # clutter against the wall: crates, a barrel, spare picks, a heap of what you're digging
    for x in (106, 352, 600):
        d.rectangle((x, 41, x + 11, 51), fill=(140, 98, 60))
        d.rectangle((x, 41, x + 11, 51), outline=(78, 52, 34))
        d.line((x + 1, 50, x + 10, 42), fill=(104, 70, 44))
    for x in (232, 478):
        d.rectangle((x, 40, x + 8, 51), fill=(126, 84, 52))
        d.line((x + 2, 40, x + 2, 51), fill=(160, 112, 70))
        for y in (42, 48):
            d.line((x, y, x + 8, y), fill=(128, 126, 132))
        d.line((x, 40, x + 8, 40), fill=(66, 44, 30))
    col = tuple(int(v) for v in np.median(o[..., :3][o[..., 3] > 0], axis=0))
    bright = tuple(int(v) for v in np.percentile(o[..., :3][o[..., 3] > 0], 88, axis=0))
    for cx in (28, 290, 536):                    # ore heaps: lumps piled up, each lit from above
        for row, n in ((0, 6), (1, 4), (2, 2)):
            for k in range(n):
                x, y = cx + (k - n / 2) * 4 + r.randint(-1, 1), 48 - row * 3
                c = r.choice([(112, 102, 98), col, bright])
                d.rectangle((x, y, x + 4, y + 3), fill=tuple(int(v * 0.62) for v in c))
                d.rectangle((x, y, x + 3, y + 2), fill=c)
                d.line((x, y, x + 2, y), fill=tuple(min(255, int(v * 1.25)) for v in c))
    a = np.asarray(lay, float)
    solid = a[..., 3] > 0
    alb[solid] = a[..., :3][solid]
    omask &= ~solid
    return alb, omask, caves, solid


def lamp(i, t):
    x, y = LAMPS[i]
    ph = i * 0.37
    f = 1 + 0.06 * math.sin(TAU * (t * 2 + ph)) + 0.05 * math.sin(TAU * (t * 5 + ph * 3))
    return x + round(1.3 * math.sin(TAU * (t + ph))), y, f


def frame(rock_id, parts, t):
    alb, omask, caves, solid = parts
    glow, gcol = ROCKS[rock_id]
    light = np.ones((H, W, 3)) * np.array((0.50, 0.50, 0.64))
    warm = np.array((1.0, 0.68, 0.36))
    for i in range(len(LAMPS)):
        x, y, f = lamp(i, t)
        q = np.hypot(XX - x, (YY - y - 5) * 1.25)
        light += (warm * f)[None, None] * (1.05 * np.clip(1 - q / 84, 0, 1) ** 1.5 + 0.5 * np.clip(1 - q / 24, 0, 1) ** 2)[..., None]
        light += warm * f * 0.42 * (np.clip(1 - np.hypot(XX - x, (YY - 62) * 4.5) / 58, 0, 1) ** 1.4)[..., None]  # pool on the floor
    light *= (1 - 0.42 * np.clip((9 - YY) / 9, 0, 1))[..., None]
    light *= np.where((YY >= 9) & (YY <= 11), 0.72, 1)[..., None]       # the beam's shadow
    img = alb * light
    if glow:                                       # strange metals light the rock round them, breathing
        k = glow * (0.8 + 0.2 * math.sin(TAU * t))
        m = Image.fromarray((omask * 255).astype(np.uint8))
        halo = np.asarray(m.filter(ImageFilter.GaussianBlur(5)), float) / 255
        img += alb * (halo * 2.6 * k)[..., None] * np.array(gcol)
        img[omask] = img[omask] * (1 - 0.6 * k) + alb[omask] * 1.12 * 0.6 * k
    r = random.Random(2)                           # glints running over the ore
    ys, xs = np.nonzero(omask)
    for _ in range(46):
        j, ph = r.randrange(len(xs)), r.random()
        b = max(0, math.sin(TAU * (t + ph))) ** 8
        if b > 0.25:
            x, y = xs[j], ys[j]
            img[y, x] += (255 - img[y, x]) * b * 0.9
            if b > 0.8:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if 0 <= x + dx < W and omask[y, x] and not solid[y + dy, x + dx]:
                        img[y + dy, x + dx] += (255 - img[y + dy, x + dx]) * 0.35
    for (cx, w, ph), m in zip(CAVES, caves):       # side tunnels: a far lantern and its ribs of timber
        m = m & ~solid
        f = 1 + 0.10 * math.sin(TAU * (t * 2 + ph)) + 0.05 * math.sin(TAU * (t * 5 + ph))
        q = np.hypot(XX - cx - 2, (YY - 31) * 1.1)
        deep = np.array((17, 14, 22)) + np.array((150, 84, 36)) * f * (np.clip(1 - q / 17, 0, 1) ** 1.7)[..., None]
        img[m] = deep[m]
        for k, c in ((8, (74, 48, 34)), (4, (112, 68, 36))):
            for x in (cx + 1 - k, cx + 1 + k):
                img[31 - k // 2 - 3:FLOOR - 8 + k, x] = c
            img[31 - k // 2 - 3, cx + 1 - k:cx + 2 + k] = c
        img[30:33, cx + 1:cx + 3] = (255, 214, 120)
        for y in range(FLOOR - 7, FLOOR):          # its rails come out to the track
            s = (y - FLOOR + 8) * 0.8
            for x in (cx + 1 - s, cx + 1 + s):
                img[y, int(round(x))] = np.array((120, 104, 96)) * (0.5 + 0.07 * (y - FLOOR + 8))
        rim = m & ~(np.roll(m, 1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1))
        img[rim] = img[rim] * 0.4 + np.array((14, 11, 14)) * 0.6
    for i in range(len(LAMPS)):                   # the lanterns themselves
        x, y, f = lamp(i, t)
        img[9:y - 3, LAMPS[i][0]] = (38, 32, 32)
        img[y - 3:y + 6, x - 3:x + 4] = (40, 34, 34)
        img[y - 3, x - 2:x + 3] = (112, 98, 88)
        img[y - 1:y + 5, x - 2:x + 3] = np.minimum(255, np.array((250, 168, 66)) * f)
        img[y:y + 5, x - 1:x + 2] = (255, 220, 130)
        img[y + 1:y + 4, x] = (255, 250, 220)
        for s in range(3):                         # a wisp of smoke
            p = (t + s / 3 + i * 0.2) % 1
            sx, sy = int(x + 2 * math.sin(p * 6 + i)), int(y - 4 - p * 9)
            if sy >= 0:
                img[sy, sx] += (170 - img[sy, sx]) * 0.34 * (1 - p)
    for x, ph in DRIPS:                            # a drip from the roof into its puddle
        pud = np.hypot((XX - x) / 13, (YY - 65) / 2.6)
        m = pud < 1
        img[m] = img[m] * 0.45 + np.array((52, 70, 96)) * 0.75
        near = min(LAMPS, key=lambda l: abs(l[0] - x))[0]
        img[65, x - 5:x + 3] += np.array((90, 60, 28)) * (0.7 + 0.3 * math.sin(TAU * (t * 2 + near)))
        p = (t + ph) % 1
        if p < 0.42:
            y = int(10 + 55 * (p / 0.42) ** 2)
            img[max(9, y - 2):y + 1, x] = (176, 206, 236)
        else:
            rr = (p - 0.42) / 0.58
            ring = m & (np.abs(pud - rr) < 0.13)
            img[ring] += (np.array((190, 214, 240)) - img[ring]) * 0.7 * (1 - rr)
    r = random.Random(8)
    for _ in range(70):                            # dust in the lamplight
        lx, ly = r.choice(LAMPS)
        x0, y0, ph, s = lx + r.randint(-44, 44), r.randint(14, 54), r.random(), r.choice((-1, 1))
        x, y = int(x0 + 4 * math.sin(TAU * (t + ph))), int(y0 + s * 2 * math.cos(TAU * (t + ph)))
        if 0 <= x < W:
            b = 0.42 * (0.5 + 0.5 * math.sin(TAU * (t + ph * 3))) * max(0, 1 - abs(x - lx) / 54)
            img[y, x] += (np.array((255, 222, 164)) - img[y, x]) * b
    img = np.clip(img, 0, 255) + DITHER * 11
    return np.clip(np.round(img / 11) * 11, 0, 255).astype(np.uint8)


def locked(w=70):
    """A spot with nobody on it yet: a boarded-off bay, a helmet waiting on its post (w x 48; phones use a narrow one)."""
    im = Image.new("RGBA", (w, 48))
    d = ImageDraw.Draw(im)
    wood, hi, lo, ink = (120, 82, 52), (158, 114, 72), (72, 48, 34), (28, 20, 18)
    edge = 7 if w > 50 else 1
    left, right = edge + 5, w - edge - 9
    d.ellipse((edge, 43, w - edge - 1, 47), fill=(0, 0, 0, 120))
    for x in (left, right):
        d.rectangle((x - 1, 19, x + 4, 46), fill=ink)
        d.rectangle((x, 20, x + 3, 45), fill=wood)
        d.line((x, 20, x, 45), fill=hi)
        d.line((x + 3, 20, x + 3, 45), fill=lo)
    for y, s in ((25, 1), (35, -1)):
        tilt = lambda x: round(s * (x - w / 2) / 18)
        for x in range(edge, w - edge):
            yy = y + tilt(x)
            d.line((x, yy - 1, x, yy + 5), fill=ink)
            if x in (edge, w - edge - 1):
                continue
            d.line((x, yy, x, yy + 4), fill=wood)
            d.point((x, yy), fill=hi)
            d.point((x, yy + 4), fill=lo)
            if (x * 5 + y) % 13 < 4:
                d.point((x, yy + 2), fill=(100, 66, 42))
        for x in (left + 2, right + 2):
            d.point((x, y + 2 + tilt(x)), fill=(206, 200, 196))
    x = right + 2                                  # a miner's helmet hung on the post, its candle unlit
    d.pieslice((x - 6, 12, x + 6, 24), 180, 360, fill=(136, 134, 142), outline=ink)
    d.line((x - 7, 18, x + 7, 18), fill=ink)
    d.line((x - 4, 15, x - 2, 14), fill=(196, 194, 202))
    d.rectangle((x - 1, 11, x, 14), fill=(222, 210, 180))
    return im


if __name__ == "__main__":
    for rid in ROCKS:
        parts = scene(rid)
        out = np.concatenate([frame(rid, parts, i / N) for i in range(N)])
        Image.fromarray(out).quantize(128, dither=Image.Dither.NONE).save(os.path.join(OUT, "bg_%s.png" % rid[5:]), optimize=True)
    locked().save(os.path.join(OUT, "spot_locked.png"))
    locked(36).save(os.path.join(OUT, "spot_locked_phone.png"))
