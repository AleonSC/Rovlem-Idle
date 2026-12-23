"""Mining's work scene (WorkScene.cs, MineStrip.cs; mockups/mining-strip): the mine in "living light" at the miners' own
2x pixels, with the ore you're mining in the wall.

Drawn unlit, lit per pixel by the lanterns, then ordered-dithered. Underground: the same at every hour.
- build(): Art/MineStrip: a still per rock (its ore from mine_walls.py), "<rock>_glow" (the ones that shine: their
  bright state, only where it differs; MineStrip breathes it in and out) and "lamp" (a lantern's flicker over the wall).
- fx(): "minestrip" (BackdropFx), what moves in every mine: lanterns swaying and smoking, the side tunnels' far lights,
  drips into puddles, dust, the ore cart. "minestrip_<rock>": glints where that rock's ore is.
Only + - * / sqrt floor on numpy (as living_looks.py), so the art check matches on any CPU."""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import mine_walls as mw
from .backdrop_styles import BAYER
from .core import ART

X0 = 160  # the mockup's 640 px stand in the middle of the strip: the middle is what a phone shows
W, H, N, FPS, TAU = 960, 72, 24, 12, math.tau
YY, XX = np.mgrid[0:H, 0:W].astype(np.float64)
DITHER = np.tile(BAYER - 0.5, (H // 4, W // 4))[..., None]
FLOOR, RAIL = 50, 53  # the wall's foot; the cart's track runs just in front of it
LAMP_Y = 17
LAMPS = [106, 230, 358, 478, 600, 726, 850]
PROPS = [44, 168, 294, 418, 540, 664, 788, 912]
CAVES = [(76, 28, 0.4), (326, 27, 0.2), (574, 30, 0.6), (822, 28, 0.9)]  # side tunnels: middle, width, far light's beat
DRIPS = [(446, 0.1), (698, 0.6), (892, 0.35)]
CRATES, BARRELS, HEAPS = (140, 266, 512, 760, 884), (208, 392, 638), (188, 450, 696, 866)
LAMP_R = 78  # the flicker's reach
WARM = np.array((1.0, 0.68, 0.36))
LOW, HIGH = 0.6, 1.0  # a shining rock's glow at the bottom and top of its breath
# What shines by itself: strength and colour of its light on the rock round it. The gems only a little.
GLOW = {"rock_aurorite": (0.6, (0.4, 1.0, 0.65)), "rock_rift_vein": (0.7, (0.7, 0.66, 1.0)),
        "rock_fallen_star": (0.8, (1.0, 0.78, 0.4)), "rock_starfall_seam": (0.4, (1.0, 0.8, 0.45)),
        "rock_starsteel": (0.4, (0.45, 0.95, 0.92)), "rock_starsteel_vein": (0.5, (0.45, 0.95, 0.92)),
        "rock_skyshard": (0.4, (0.3, 0.65, 1.0)), "rock_duskite": (0.3, (0.6, 0.42, 0.9)),
        "rock_ruby": (0.25, (1.0, 0.25, 0.4)), "rock_sapphire": (0.25, (0.3, 0.45, 1.0)),
        "rock_emerald": (0.25, (0.25, 0.9, 0.5)), "rock_amethyst": (0.25, (0.7, 0.4, 1.0)),
        "rock_diamond": (0.25, (0.75, 0.9, 1.0)), "rock_crystal_geode": (0.45, (0.85, 0.7, 1.0))}


def _dist(x, y, ky=1.0):
    return np.sqrt((XX - x) * (XX - x) + (YY - y) * ky * ((YY - y) * ky))


def _pow15(v):
    return v * np.sqrt(v)


def _finish(img):
    img = np.clip(img, 0, 255) + DITHER * 11
    return np.clip(np.floor(img / 11 + 0.5) * 11, 0, 255).astype(np.uint8)


def _rock():
    """The bare wall: chipped slabs, each lit on its top left edge, so it reads as hewn stone rather than noise."""
    r = random.Random(11)
    im = Image.new("RGB", (W, H), (84, 74, 70))
    d = ImageDraw.Draw(im)
    for _ in range(2250):
        x, y, s = r.randint(-8, W), r.randint(-4, FLOOR), r.randint(4, 11)
        k = r.uniform(0.74, 1.16)
        c = tuple(int(v * k) for v in r.choice([(98, 86, 80), (88, 80, 80), (106, 90, 78), (80, 72, 74)]))
        pts = [(x, y + r.randint(0, 2)), (x + s, y), (x + s + r.randint(0, 3), y + s * 0.6), (x + r.randint(0, 3), y + s * 0.7)]
        d.polygon(pts, fill=c)
        d.line(pts[:2], fill=tuple(min(255, int(v * 1.28)) for v in c))
        d.line(pts[2:], fill=tuple(int(v * 0.62) for v in c))
    patches = Image.new("L", (45, 6))  # broad lighter and darker patches
    patches.putdata([r.randrange(256) for _ in range(45 * 6)])
    big = np.asarray(patches.resize((W, H), Image.BILINEAR), np.float64) / 255
    return np.asarray(im, np.float64) * (0.72 + 0.56 * big)[..., None]


def _ore(rock_id):
    """The rock's own ore wall (mine_walls.py), a different stretch of it every 128 px, lifted off its plain rock."""
    out = np.zeros((H, W, 4))
    fn = mw.WALLS.get(rock_id)
    if rock_id == "rock_fallen_star":
        fn = lambda wl: mw.fallen_star(wl, cx=64, cy=22, pulse=0.35)
    elif fn is None:
        ore = mw.ORE[rock_id]
        fn = mw.gem_clumps(ore) if rock_id[5:] in mw.GEMS else mw.fantasy(ore)
    for k in range(-2, 7):
        wl = mw.Wall(seed=3 + (k % 9) * 7)
        wl.ok = lambda x, y: 8 <= y <= 38  # no posts or lanterns of its own
        bare = np.asarray(wl.img.convert("RGB"), np.float64)
        fn(wl)
        a = np.asarray(wl.img.convert("RGB"), np.float64)[:40]
        hit = np.abs(a - bare[:40]).sum(axis=2) > (60 if rock_id == "rock_fallen_star" else 6)
        x0 = X0 + k * 128
        l, r = max(0, -x0), min(128, W - x0)
        part = out[5:45, x0 + l:x0 + r]
        m = hit[:, l:r]
        part[..., :3][m] = np.minimum(255, a[:, l:r][m] * 1.12)
        part[..., 3][m] = 1
    return out


def _shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


def _floor(d, r):
    for y in range(FLOOR, H):
        k = 1.1 if y == FLOOR else 0.94 + 0.012 * (y - FLOOR)
        d.line((0, y, W, y), fill=_shade((94, 78, 66), k))
    for _ in range(1350):
        x, y = r.randrange(W), r.randrange(FLOOR + 1, H)
        d.line((x, y, x + r.randint(0, 3), y), fill=r.choice([(116, 98, 82), (74, 60, 52), (104, 86, 70), (84, 70, 62)]))
    for x in range(1, W, 8):  # sleepers and the two rails
        d.rectangle((x, RAIL + 1, x + 4, RAIL + 4), fill=(104, 72, 46))
        d.line((x, RAIL + 4, x + 4, RAIL + 4), fill=(62, 42, 30))
    for y in (RAIL, RAIL + 4):
        d.line((0, y, W, y), fill=(168, 164, 166))
        d.line((0, y + 1, W, y + 1), fill=(74, 68, 70))
    for _ in range(135):  # loose stones
        x, y = r.randrange(W), r.choice([FLOOR, FLOOR + 1, 62, 65, 68, 70])
        s = r.randint(1, 3)
        d.rectangle((x, y - s // 2, x + s, y), fill=(122, 110, 104))
        d.line((x, y + 1, x + s, y + 1), fill=(52, 44, 40))


def _timber(d):
    wood, hi, lo, grain = (128, 86, 52), (170, 120, 74), (74, 48, 32), (106, 70, 44)
    d.rectangle((0, 0, W, 3), fill=(40, 33, 32))
    d.rectangle((0, 4, W, 8), fill=wood)
    d.line((0, 4, W, 4), fill=hi)
    d.line((0, 8, W, 8), fill=lo)
    for x in range(0, W, 37):
        d.line((x, 6, x + 21, 6), fill=grain)
    for x in PROPS:
        d.rectangle((x - 3, 9, x + 3, FLOOR + 1), fill=wood)
        d.line((x - 3, 9, x - 3, FLOOR + 1), fill=hi)
        d.line((x + 3, 9, x + 3, FLOOR + 1), fill=lo)
        d.line((x, 14, x, 26), fill=grain)
        d.line((x + 1, 31, x + 1, 44), fill=grain)
        for s in (-1, 1):  # braces to the beam
            d.polygon([(x + s * 4, 9), (x + s * 13, 9), (x + s * 4, 18)], fill=(112, 74, 46))
            d.line((x + s * 13, 9, x + s * 4, 18), fill=lo)
        d.rectangle((x - 4, 3, x + 4, 9), fill=(92, 88, 92))  # iron strap over the joint
        d.line((x - 4, 3, x + 4, 3), fill=(150, 146, 150))
        d.rectangle((x - 5, FLOOR, x + 5, FLOOR + 2), fill=(96, 86, 82))  # stone foot


def _clutter(d, r, col, bright):
    """Against the wall: crates, barrels, heaps of what you're digging."""
    for x in CRATES:
        d.rectangle((x, 41, x + 11, 51), fill=(140, 98, 60), outline=(78, 52, 34))
        d.line((x + 1, 50, x + 10, 42), fill=(104, 70, 44))
    for x in BARRELS:
        d.rectangle((x, 40, x + 8, 51), fill=(126, 84, 52))
        d.line((x + 2, 40, x + 2, 51), fill=(160, 112, 70))
        for y in (42, 48):
            d.line((x, y, x + 8, y), fill=(128, 126, 132))
        d.line((x, 40, x + 8, 40), fill=(66, 44, 30))
    for cx in HEAPS:
        for row, n in ((0, 6), (1, 4), (2, 2)):
            for k in range(n):
                x, y = cx + (k - n // 2) * 4 + r.randint(-1, 1), 48 - row * 3
                c = r.choice([(112, 102, 98), col, bright])
                d.rectangle((x, y, x + 4, y + 3), fill=_shade(c, 0.62))
                d.rectangle((x, y, x + 3, y + 2), fill=c)
                d.line((x, y, x + 2, y), fill=_shade(c, 1.25))


def _cave(cx, w):
    r = random.Random(cx)
    m = np.zeros((H, W), bool)
    for x in range(cx - w // 2, cx + w // 2 + 1):
        k = abs(x - cx) / (w / 2)
        m[int(17 + 13 * k * k * math.sqrt(k) + r.choice((0, 0, 1))):FLOOR, x] = True
    return m


def _light():
    light = np.ones((H, W, 3)) * np.array((0.50, 0.50, 0.64))
    for x in LAMPS:
        q = _dist(x, LAMP_Y + 5, 1.25)
        near = np.clip(1 - q / 24, 0, 1)
        light += WARM * (0.95 * _pow15(np.clip(1 - q / 84, 0, 1)) + 0.44 * near * near)[..., None]
        light += WARM * 0.42 * _pow15(np.clip(1 - _dist(x, 62, 4.5) / 58, 0, 1))[..., None]  # pool on the floor
    light *= (1 - 0.42 * np.clip((9 - YY) / 9, 0, 1))[..., None]
    light *= np.where((YY >= 9) & (YY <= 11), 0.72, 1)[..., None]  # the beam's shadow
    return light


def _stage():
    """What every rock's mine shares: wall, light, side tunnels' holes."""
    holes = np.zeros((H, W), bool)
    for cx, w, _ in CAVES:
        holes |= _cave(cx, w)
    return _rock(), _light(), holes


def _still(rock_id, stage):
    """The rock's still, its glow layer (or None) and where its ore shows."""
    wall, light, holes = stage
    alb = wall.copy()
    o = _ore(rock_id)
    omask = (o[..., 3] > 0) & ~holes
    omask[FLOOR:] = False
    alb[omask] = o[..., :3][omask]
    px = o[..., :3][o[..., 3] > 0]
    px = px[np.argsort(px.sum(axis=1), kind="stable")]
    col, bright = (tuple(int(v) for v in px[int(len(px) * k)]) for k in (0.5, 0.9))
    lay = Image.new("RGBA", (W, H))
    d, r = ImageDraw.Draw(lay), random.Random(6)
    _floor(d, r)
    _timber(d)
    _clutter(d, r, col, bright)
    a = np.asarray(lay, np.float64)
    solid = a[..., 3] > 0
    alb[solid] = a[..., :3][solid]
    omask &= ~solid
    base = alb * light
    dark = holes & ~solid
    base[dark] = (17, 14, 22)

    def shine(k):
        if rock_id not in GLOW:
            return _finish(base)
        strength, gcol = GLOW[rock_id]
        k *= strength
        halo = np.asarray(Image.fromarray((omask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)), np.float64) / 255
        img = base + np.where(dark[..., None], 0, alb * (halo * 2.6 * k)[..., None] * np.array(gcol))
        img[omask] = base[omask] * (1 - 0.6 * k) + alb[omask] * 1.12 * 0.6 * k
        return _finish(img)

    still = shine(LOW)
    glow = None
    if rock_id in GLOW:
        top = shine(HIGH)
        glow = np.dstack([top, ((top != still).any(axis=2) * 255).astype(np.uint8)])
        glow[glow[..., 3] == 0] = 0
    return still, glow, omask


def _lamp_glow():
    """A lantern's light on the wall round it: laid over the still, stronger and weaker, it's the flicker."""
    r = LAMP_R
    y, x = np.mgrid[-r:r, -r:r].astype(np.float64)
    q = np.clip(1 - np.sqrt(x * x + 1.5625 * y * y) / r, 0, 1)
    a = np.floor(_pow15(q) * 150 / 6 + np.tile(BAYER, (r // 2 + 1, r // 2 + 1))[:2 * r, :2 * r]) * 6
    out = np.zeros((2 * r, 2 * r, 4), np.uint8)
    out[..., :3] = (255, 176, 92)
    out[..., 3] = np.clip(a, 0, 255)
    out[a <= 0] = 0
    return Image.fromarray(out, "RGBA")


def _tunnels():
    """Each side tunnel's loop: a far lantern, its ribs of timber, its rails coming out to the track."""
    loops = []
    for n, (cx, w, ph) in enumerate(CAVES):
        m = _cave(cx, w)
        for x in PROPS:  # whatever stands in front of it
            m[:, x - 5:x + 6] = False
        box = (cx - w // 2, 16, cx + w // 2 + 1, FLOOR)
        frames = []
        for i in range(N):
            t = i / N
            f = 1 + 0.10 * math.sin(TAU * (t * 2 + ph)) + 0.05 * math.sin(TAU * (t * 5 + ph))
            v = np.clip(1 - _dist(cx + 2, 31, 1.1) / 17, 0, 1)
            img = np.array((17.0, 14.0, 22.0)) + np.array((150.0, 84.0, 36.0)) * round(f, 4) * _pow15(v)[..., None]
            for k, c in ((8, (74, 48, 34)), (4, (112, 68, 36))):
                top = 28 - k // 2
                for x in (cx + 1 - k, cx + 1 + k):
                    img[top:FLOOR - 8 + k, x] = c
                img[top, cx + 1 - k:cx + 2 + k] = c
            img[30:33, cx + 1:cx + 3] = (255, 214, 120)
            for y in range(FLOOR - 7, FLOOR):
                s = (y - FLOOR + 8) * 0.8
                for x in (cx + 1 - s, cx + 1 + s):
                    img[y, int(math.floor(x + 0.5))] = np.array((120.0, 104.0, 96.0)) * (0.5 + 0.07 * (y - FLOOR + 8))
            rim = m & ~(np.roll(m, 1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1))
            img[rim] = img[rim] * 0.4 + np.array((14.0, 11.0, 14.0)) * 0.6
            out = np.dstack([_finish(img), (m * 255).astype(np.uint8)])
            out[~m] = 0
            frames.append(Image.fromarray(out, "RGBA").crop(box))
        loops.append(("minestrip_tunnel_%d" % n, box[0], box[1], FPS, frames))
    return loops


def _lanterns():
    """A lantern swaying on its hook with a wisp of smoke; two beats, hung in turn."""
    loops, clips = [], []
    for beat in (0.0, 0.37):
        frames = []
        for i in range(N):
            t = i / N
            im = Image.new("RGBA", (15, 24))
            d = ImageDraw.Draw(im)
            x = 7 + int(math.floor(1.3 * math.sin(TAU * (t + beat)) + 0.5))
            for s in range(3):
                p = (t + s / 3 + beat) % 1
                d.point((int(x + 2 * math.sin(p * 6 + beat * 9)), int(13 - p * 9)), fill=(178, 168, 160, int(90 * (1 - p)) // 8 * 8))
            d.line((7, 9, 7, 14), fill=(38, 32, 32, 255))
            d.rectangle((x - 3, 14, x + 3, 22), fill=(40, 34, 34, 255))
            d.line((x - 2, 14, x + 2, 14), fill=(112, 98, 88, 255))
            f = 1 + 0.08 * math.sin(TAU * (t * 2 + beat)) + 0.06 * math.sin(TAU * (t * 5 + beat * 3))
            d.rectangle((x - 2, 16, x + 2, 21), fill=_shade((244, 162, 62), f) + (255,))
            d.rectangle((x - 1, 17, x + 1, 21), fill=(255, 220, 130, 255))
            d.line((x, 18, x, 20), fill=(255, 250, 220, 255))
            frames.append(im)
        clips.append(frames)
    for i, x in enumerate(LAMPS):
        loops.append(("minestrip_lantern_%d" % (i % 2), x - 7, 0, FPS, clips[i % 2]))
    return loops


def _drips():
    """A drip from the roof, and the ring it leaves in its puddle."""
    loops = []
    for n, (cx, ph) in enumerate(DRIPS):
        pool, drop = [], []
        for i in range(N):
            p = (i / N + ph) % 1
            im, dr = Image.new("RGBA", (27, 6)), Image.new("RGBA", (1, 56))
            for y in range(6):
                for x in range(27):
                    q = math.sqrt(((x - 13) / 13.0) ** 2 + ((y - 3) / 2.6) ** 2)
                    if q >= 1:
                        continue
                    c = (70, 88, 118, 140)
                    if y == 3 and 8 <= x <= 15:
                        c = (176, 128, 84, 170)  # the lantern in it
                    rr = (p - 0.42) / 0.58
                    if rr > 0 and abs(q - rr) < 0.13:
                        c = (190, 214, 240, 80 + int(140 * (1 - rr)) // 10 * 10)
                    im.putpixel((x, y), c)
            if p < 0.42:
                y = int(55 * (p / 0.42) ** 2)
                for k in range(max(0, y - 2), y + 1):
                    dr.putpixel((0, k), (176, 206, 236, 255))
            pool.append(im)
            drop.append(dr)
        loops += [("minestrip_puddle_%d" % n, cx - 13, 62, FPS, pool), ("minestrip_drip_%d" % n, cx, 10, FPS, drop)]
    return loops


def _dust():
    """Motes drifting in the lamplight; two clouds, hung in turn."""
    loops, clips, w, h = [], [], 104, 46
    for k in range(2):
        r = random.Random(8 + k)
        motes = [(r.randint(8, w - 9), r.randint(4, h - 5), r.random(), r.choice((-1, 1))) for _ in range(11)]
        frames = []
        for i in range(N):
            t = i / N
            im = Image.new("RGBA", (w, h))
            for x0, y0, ph, s in motes:
                a = 110 * (0.5 + 0.5 * math.sin(TAU * (t + ph * 3))) * max(0, 1 - abs(x0 - w / 2) / 54)
                if a >= 8:
                    im.putpixel((int(x0 + 4 * math.sin(TAU * (t + ph))), int(y0 + s * 2 * math.cos(TAU * (t + ph)))), (255, 222, 164, int(a) // 8 * 8))
            frames.append(im)
        clips.append(frames)
    for i, x in enumerate(LAMPS):
        loops.append(("minestrip_dust_%d" % (i % 2), x - w // 2, 12, FPS, clips[i % 2]))
    return loops


def _glints(rock_id, omask):
    """Where the ore catches the light now and then (BackdropFx "twinkle"), spread along the strip."""
    r = random.Random("mine_strip_" + rock_id)
    ys, xs = np.nonzero(omask)
    spots = []
    for x0 in range(40, W - 40, 80):
        near = [(int(x), int(y)) for x, y in zip(xs, ys) if x0 <= x < x0 + 80]
        if near:
            spots.append(r.choice(near))
    return spots


def fx():
    """Spec name -> its BackdropFx content; draws Art/MineStrip on the way."""
    d = os.path.join(ART, "MineStrip")
    os.makedirs(d, exist_ok=True)
    for old in os.listdir(d):  # all generated: clear renamed ones
        if old.endswith(".png"):
            os.remove(os.path.join(d, old))
    _lamp_glow().save(os.path.join(d, "lamp.png"))
    out = {"minestrip": {"scene_w": W, "scene_h": H, "loops": _tunnels() + _drips() + _lanterns() + _dust(),
                         "cart_bottom": RAIL + 3, "lamps": [(x, LAMP_Y) for x in LAMPS]}}
    stage = _stage()
    for rock_id in mw.ROCK_WALLS:
        still, glow, omask = _still(rock_id, stage)
        Image.fromarray(still).quantize(128, dither=Image.Dither.NONE).convert("RGB").save(os.path.join(d, rock_id + ".png"), optimize=True)
        if glow is not None:
            Image.fromarray(glow, "RGBA").save(os.path.join(d, rock_id + "_glow.png"), optimize=True)
        out["minestrip_" + rock_id] = {"scene_w": W, "scene_h": H, "twinkle_at": [(x, y, "#fff2cc") for x, y in _glints(rock_id, omask)]}
    return out
