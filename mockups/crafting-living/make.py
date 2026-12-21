"""Mockup: Crafting's workshop in "living light" (like Cooking's pantry): today's carver's and leatherworker's workshop
(art/workshop.py: plank walls, the window onto hills and a windmill, the hide on its frame, the pegboard, the shelves,
the spinning wheel, the workbench, the barrel of bows) kept, drawn unlit and lit per pixel, ordered-dithered per
channel (11 levels), as a 4 s loop per time of day.

What moves: the hanging lantern swings a little on its chain and its warm pool swings with it; the bench and sill
candles flicker; the spinning wheel turns; the windmill's sails turn and clouds drift past the window by day; dust
drifts in the window's shafts (which lean with the sun or moon as today's); a moth circles the lantern after dark.
The cat stays the game's own (CraftingCat walks it round on top).

Looks: night, dawn, day, dusk. Run: python3 mockups/crafting-living/make.py   (Pillow + numpy)
"""

import base64
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))
from art import workshop  # noqa: E402
from art.backdrop_kit import finish  # noqa: E402
from art.backdrop_styles import BAYER  # noqa: E402
from art.core import hexc  # noqa: E402
from art.library import Light  # noqa: E402

N, FPS = 48, 12
TAU = math.tau
W, H = 432, 150
LEVELS = 11
OUT = os.path.dirname(os.path.abspath(__file__))
YY, XX = np.mgrid[0:H, 0:W].astype(np.float64)
D = np.tile(BAYER - 0.5, (H // 4 + 1, W // 4 + 1))[:H, :W][..., None]
X0, Y0, X1, Y1 = workshop.WIN
FLOOR = workshop.FLOOR
PIVOT = (272, 8)                 # the lantern's chain hangs from the beam here
WHEEL = (44, 94, 14)             # the spinning wheel's hub and spoke length
CANDLES = ((275, 74), (108, 66))  # bench candle, sill candle: their flame tips
# look: hour, ambient (rgb), the window's strength, the lamps' strength
LOOKS = {
    "night": (23.0, (0.40, 0.42, 0.60), 0.8, 0.8),
    "dawn": (6.5, (0.70, 0.64, 0.68), 0.8, 0.45),
    "day": (12.0, (0.96, 0.92, 0.84), 0.7, 0.25),
    "dusk": (19.0, (0.70, 0.60, 0.62), 0.8, 0.55),
}


def base():
    """Today's room unlit, without what moves (the lantern, the wheel's spokes)."""
    saved = dict(workshop.PROPS)
    workshop.PROPS["lantern"] = []
    workshop.PROPS["wheel"] = [s for s in saved["wheel"] if s[0] != "line" and not (s[0] == "rect" and s[1:3] == (28, 124))]
    try:
        img = workshop._room(W, H)
    finally:
        workshop.PROPS.update(saved)
    return img


def view(light, t):
    """The glass as today's (workshop._window), with the windmill's sails turning and clouds drifting by day."""
    w, h = X1 - X0, Y1 - Y0
    win = Image.new("RGB", (w + 1, h + 1))
    d = ImageDraw.Draw(win, "RGBA")
    for y in range(h + 1):
        k = y / h
        d.line([(0, y), (w, y)], fill=tuple(int(light.top[i] + (light.bot[i] - light.top[i]) * k) for i in range(3)) + (255,))
    night = light.dim / 70.0
    if night > 0:
        rnd = random.Random(3)
        for j in range(11):
            tw = 0.6 + 0.4 * math.sin(TAU * (t * 2 + j * 0.37))
            d.point((rnd.randint(1, w - 1), rnd.randint(1, 24)), fill=(220, 228, 255, int(255 * night * tw)))
    if light.sun and night < 0.5:
        a = int(255 * (1 - night * 2))
        for j, cy in enumerate((8, 16)):
            cx = (6 + 22 * j + t * (w + 14)) % (w + 14) - 12
            d.rectangle([cx, cy, cx + 9, cy + 1], fill=(255, 255, 255, a))
            d.rectangle([cx + 2, cy - 2, cx + 6, cy - 1], fill=(255, 255, 255, a))
            d.rectangle([cx, cy + 2, cx + 10, cy + 2], fill=(219, 233, 245, a))
    r = 4 if light.sun else 3
    ox = light.p * w
    oy = h + r - math.sin(math.pi * light.p) * (h - 3 * r)
    if light.sun:
        d.ellipse([ox - r - 2, oy - r - 2, ox + r + 2, oy + r + 2], fill=light.orb[:3] + (90,))
        d.ellipse([ox - r, oy - r, ox + r, oy + r], fill=light.orb)
    else:
        d.ellipse([ox - r, oy - r, ox + r, oy + r], fill=light.orb)
        k = min(h, max(0, oy - 1)) / h
        bite = tuple(int(light.top[i] + (light.bot[i] - light.top[i]) * k) for i in range(3)) + (255,)
        d.ellipse([ox - r + 2, oy - r - 1, ox + r + 2, oy + r - 1], fill=bite)
    d.polygon([(0, 36), (8, 32), (16, 34), (24, 29), (32, 32), (40, 30), (44, 31), (44, 46), (0, 46)], fill=hexc("#2f4a2c"))
    d.polygon([(0, 40), (12, 37), (22, 39), (34, 36), (44, 38), (44, 46), (0, 46)], fill=hexc("#22381f"))
    sw = 0.5 * math.sin(TAU * t)  # the tree stirs
    d.rectangle([34, 24, 35, 31], fill=hexc("#3b2a1c"))
    d.rectangle([31 + sw, 19, 38 + sw, 24], fill=hexc("#2c4a26"))
    d.rectangle([32 + sw, 17, 37 + sw, 18], fill=hexc("#2c4a26"))
    d.rectangle([10, 26, 12, 33], fill=hexc("#4a4038"))  # the windmill, its sails turning
    d.rectangle([9, 24, 13, 25], fill=hexc("#5a3a2a"))
    for j in range(4):
        a = TAU * (t + j / 4)
        d.line([(11, 24), (11 + 5.5 * math.cos(a), 24 + 5.5 * math.sin(a))], fill=hexc("#8a7a64"))
    if night > 0:
        d.rectangle([0, 24, w, h], fill=(6, 10, 30, int(130 * night)))
    for gx, gy, gh in ((6, 2, 8), (8, 2, 4), (28, 26, 7)):
        d.line([gx, gy, gx, gy + gh], fill=(255, 255, 255, 40))
    return win


def lantern_at(t):
    a = 0.09 * math.sin(TAU * t)
    return PIVOT[0] + 12 * math.sin(a), PIVOT[1] + 12 * math.cos(a), a


def scene(look, t):
    img = BASE.copy()
    light = Light(LOOKS[look][0])
    img.paste(view(light, t), (X0, Y0))
    d = ImageDraw.Draw(img)
    cx, cy, r = WHEEL  # the wheel turning
    for j in range(4):
        a = TAU * (t * 0.5 + j / 8)
        dx, dy = r * math.cos(a), r * math.sin(a)
        d.line([(cx - dx, cy - dy), (cx + dx, cy + dy)], fill=hexc("#9a6a3e"))
    d.rectangle([cx - 2, cy - 2, cx + 1, cy + 1], fill=hexc("#8a6038"))
    lx, ly, a = lantern_at(t)  # the lantern on its chain
    d.line([PIVOT, (lx, ly)], fill=hexc("#2a2a2a"))
    lx, ly = int(round(lx)), int(round(ly))
    d.rectangle([lx - 5, ly, lx + 5, ly + 2], fill=hexc("#2e2e33"))
    d.rectangle([lx - 4, ly + 3, lx + 4, ly + 13], fill=hexc("#ffcf7a"))
    for x in (lx - 5, lx, lx + 5):
        d.line([x, ly + 3, x, ly + 13], fill=hexc("#2e2e33"))
    d.rectangle([lx - 5, ly + 14, lx + 5, ly + 15], fill=hexc("#2e2e33"))
    return img, (lx, ly + 8)


def shafts(light):
    """The window's two shafts down to the floor, leaning away from the sun or moon (as workshop._rays), and the pool
    where they land: a soft mask, 0..1."""
    floor_y = FLOOR + 8
    drop = floor_y - Y0
    dx = drop * 0.9 * (0.5 - light.p) * 2
    m = Image.new("L", (W, H))
    d = ImageDraw.Draw(m)
    w = X1 - X0
    for a, b in ((0.0, 0.47), (0.53, 1.0)):
        ax, bx = X0 + w * a, X0 + w * b
        sp = (bx - ax) * 0.6
        k = (Y1 - Y0) / drop
        d.polygon([(ax + dx * k - sp * k, Y1), (bx + dx * k + sp * k, Y1), (bx + dx + sp, floor_y), (ax + dx - sp, floor_y)], fill=170)
    cx = (X0 + X1) / 2 + dx
    pw = w * 1.1
    d.ellipse([cx - pw, floor_y - 5, cx + pw, floor_y + 4], fill=150)
    return np.asarray(m.filter(ImageFilter.GaussianBlur(2))).astype(np.float64) / 255.0, dx


def light_field(look, t, lamp):
    hour, amb, win, lamps = LOOKS[look]
    li = Light(hour)
    ray = np.array(li.ray) / 255.0
    k_sun = li.k * win * workshop.sill_fade(li.p)
    L = np.zeros((H, W, 3)) + np.array(amb)
    sh, _ = shafts(li)
    breathe = 1 + 0.08 * math.sin(TAU * t)
    gx, gy = (XX - (X0 + X1) / 2) / 70, (YY - (Y0 + Y1) / 2) / 50
    glow = np.clip(1 - np.sqrt(gx * gx + gy * gy), 0, 1)
    L += (sh * 0.75 * breathe + glow * glow * 0.45)[..., None] * ray * k_sun
    warm = np.array([1.0, 0.74, 0.48])
    f = 1 + 0.1 * math.sin(TAU * t * 3) + 0.05 * math.sin(TAU * t * 7)
    px, py = (XX - lamp[0]) / 90, (YY - lamp[1]) / 80
    c = np.clip(1 - np.sqrt(px * px + py * py), 0, 1)
    L += (c * c * f * lamps * 1.2)[..., None] * warm
    for j, (cx, cy) in enumerate(CANDLES):
        f = 1 + 0.14 * math.sin(TAU * (t * 3 + j * 0.4)) + 0.07 * math.sin(TAU * (t * 7 + j))
        px, py = (XX - cx) / 46, (YY - cy - 4) / 36
        c = np.clip(1 - np.sqrt(px * px + py * py), 0, 1)
        L += (c * c * f * (0.2 + lamps * 0.6))[..., None] * warm
    return L, sh, li


def frame(look, i):
    t = i / N
    img, lamp = scene(look, t)
    alb = np.asarray(img.convert("RGB")).astype(np.float64) * 1.15
    L, sh, li = light_field(look, t, lamp)
    rgb = alb * L
    m = ((XX >= X0) & (XX <= X1) & (YY >= Y0) & (YY <= Y1))[..., None]  # the view out is lit by the sky itself
    rgb = np.where(m, alb / 1.15, rgb)
    lm = (np.abs(XX - lamp[0]) <= 4) & (YY >= lamp[1] - 5) & (YY <= lamp[1] + 5)  # the lantern's glass glows
    rgb = np.where(lm[..., None], alb, rgb)
    x = np.clip(rgb, 0, 255) / 255 * LEVELS + D
    out = Image.fromarray((np.clip(np.floor(x + 0.5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8), "RGB").convert("RGBA")
    d = ImageDraw.Draw(out)
    fl = math.sin(TAU * t * 3)  # the lantern's flame
    d.rectangle([lamp[0] - 1, lamp[1] - 2, lamp[0], lamp[1] + 2], fill=(255, 154, 60))
    d.point((lamp[0] - 1 + (1 if fl > 0.5 else 0), lamp[1] - 3), fill=(255, 242, 176))
    for j, (cx, cy) in enumerate(CANDLES):  # the candle flames
        fl = math.sin(TAU * (t * 3 + j * 0.4))
        d.point((cx, cy + 1), fill=(255, 240, 180))
        d.point((cx, cy), fill=(255, 200, 90))
        if fl > -0.3:
            d.point((cx + (1 if fl > 0.6 else 0), cy - 1), fill=(255, 150, 50))
    k_sun = li.k * workshop.sill_fade(li.p)
    r = random.Random(5)  # dust drifting in the shafts
    for _ in range(110):
        x0, y0 = r.uniform(X0 - 60, X1 + 60), r.uniform(Y1, FLOOR + 6)
        y = Y1 + (y0 - Y1 + (FLOOR + 6 - Y1) * t) % (FLOOR + 6 - Y1)
        x = x0 + 4 * math.sin(TAU * t + y0)
        tw = 0.5 + 0.5 * math.sin(TAU * (t * 3 + y0))
        if 0 <= x < W and sh[int(y), int(x)] > 0.4 and tw > 0.3 and k_sun > 0.15:
            c = li.ray if tw > 0.75 else tuple(int(v * 0.7) for v in li.ray)
            d.point((x, y), fill=c)
    if LOOKS[look][3] >= 0.7:  # after dark a moth circles the lantern
        a = TAU * t * 2
        mx, my = lamp[0] + 11 * math.cos(a), lamp[1] + 6 * math.sin(a) + 2 * math.sin(TAU * t * 6)
        wing = 1 if math.sin(TAU * t * 24) > 0 else 0
        d.point((mx, my), fill=(200, 184, 150))
        d.point((mx - 1, my - wing), fill=(170, 154, 120))
        d.point((mx + 1, my - wing), fill=(170, 154, 120))
    e = np.clip(np.minimum(np.minimum(XX, YY), np.minimum(W - 1 - XX, H - 1 - YY)) / 18, 0, 1)
    out.putalpha(Image.fromarray(((e * e * (3 - 2 * e)) * 255).astype(np.uint8), "L"))
    return out


def today(look):
    return finish(workshop.backdrop(LOOKS[look][0], W, H))


def flat(img, bg=(18, 16, 14, 255)):
    b = Image.new("RGBA", img.size, bg)
    b.alpha_composite(img.convert("RGBA"))
    return b.convert("RGB")


BASE = base()


def main():
    looks, pad = ("day", "dusk", "night", "dawn"), 8
    cmp = Image.new("RGB", (W * 4 + 3 * pad, (H * 2 + pad) * len(looks) + pad), (13, 11, 9))
    body = []
    for k, look in enumerate(looks):
        frames = [flat(frame(look, i)) for i in range(N)]
        big = [f.resize((W * 2, H * 2), Image.NEAREST) for f in frames]
        name = "crafting-%s.gif" % look
        big[0].save(os.path.join(OUT, name), save_all=True, append_images=big[1:], duration=1000 // FPS, loop=0, disposal=1)
        y = pad + k * (H * 2 + pad)
        cmp.paste(flat(today(look)).resize((W * 2, H * 2), Image.NEAREST), (pad, y))
        cmp.paste(big[0], (2 * pad + W * 2, y))
        if look == "day":
            frames[0].resize((W * 3, H * 3), Image.NEAREST).save(os.path.join(OUT, "crafting-closeup.png"))
        body.append('<h3>%s (2x)</h3><img src="data:image/gif;base64,%s">'
                    % (look.capitalize(), base64.b64encode(open(os.path.join(OUT, name), "rb").read()).decode()))
    cmp.save(os.path.join(OUT, "0-today-vs-living.png"))
    with open(os.path.join(OUT, "preview.html"), "w") as f:
        f.write('<!DOCTYPE html><html><head><meta charset="utf-8"><title>Crafting - living light</title><style>'
                'body{background:#0d0b09;color:#d8c8a8;font-family:sans-serif;margin:16px}'
                'img{image-rendering:pixelated;display:block;margin:8px 0 20px;max-width:100%}</style></head><body>'
                + "".join(body) + "</body></html>")


if __name__ == "__main__":
    main()
