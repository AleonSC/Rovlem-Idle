"""Mockup: Cooking's pantry in "living light" (like Farming and Husbandry's full redraws): the pantry of art/pantry.py
kept (two walnut dresser bays of preserves either side of the damask wall, the round window high in the middle), drawn
unlit and lit per pixel, ordered-dithered per channel (11 levels), as a 4 s loop per time of day.

Added so it lives: a pair of candle sconces beside the window (flickering warm pools, strongest at night), a rail of
herb bunches and garlic braids and a ham that sway a little, a butcher's counter under the window with a loaf, a
bowl of apples and a pie that steams, dust drifting in the window's shaft, and a mouse that scurries along a shelf.
The window's shaft swings with the sun or moon like today's (right in the morning, left in the evening).

Looks: night, dawn, day, dusk. Run: python3 mockups/cooking-living/make.py   (Pillow + numpy)
"""

import base64
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))
from art import pantry  # noqa: E402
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
CX = W // 2
WY, WR = pantry.WINDOW
COUNTER = 124                     # the counter's top
SCONCES = (CX - 40, CX + 40)      # candle x; their flame at y 58
FLAME_Y = 26
# look: hour, ambient (rgb), the window's strength, the candles' strength
LOOKS = {
    "night": (23.0, (0.38, 0.40, 0.58), 0.55, 1.0),
    "dawn": (6.5, (0.66, 0.58, 0.62), 0.9, 0.6),
    "day": (12.0, (0.88, 0.84, 0.76), 1.0, 0.35),
    "dusk": (19.0, (0.64, 0.52, 0.52), 0.9, 0.75),
}


def base():
    """The pantry unlit, without what moves: today's wallpaper and bays (pantry._bay), the counter and the sconces."""
    rng = random.Random(11)
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, H], fill=hexc("#3a4a3a"))  # damask wallpaper, unlit (today's is drawn darkened)
    for y in range(6, H, 16):
        for x in range((y // 16 % 2) * 11, W, 22):
            d.point((x, y), fill=hexc("#5a6e4a"))
            d.line([(x - 2, y + 2), (x + 2, y + 2)], fill=hexc("#4a5c40"))
            d.point((x, y + 4), fill=hexc("#5a6e4a"))
    rows = [["jar", "jar", "crock", "bottle"], ["cheese", "loaf", "jar", "crock"], ["bottle", "bottle", "jar"]]
    pantry._bay(img, 0, pantry.BAY, rng, rows)
    pantry._bay(img, W - pantry.BAY, W, rng, [rows[2], rows[0], rows[1]])
    d = ImageDraw.Draw(img)
    d.ellipse([CX - WR - 9, WY - WR - 9, CX + WR + 9, WY + WR + 9], fill=hexc("#4a4436"))  # plaster roundel
    d.line([pantry.BAY + 6, 62, W - pantry.BAY - 6, 62], fill=hexc("#6a5030"), width=2)  # the herb rail
    for x in (pantry.BAY + 6, W - pantry.BAY - 6):
        d.rectangle([x - 1, 60, x + 1, 65], fill=hexc("#3a2a1a"))
    for sx in SCONCES:  # brass sconces with a candle each
        d.rectangle([sx - 1, FLAME_Y + 10, sx + 1, FLAME_Y + 16], fill=hexc("#a8802a"))
        d.rectangle([sx - 4, FLAME_Y + 9, sx + 4, FLAME_Y + 10], fill=hexc("#e0b040"))
        d.rectangle([sx - 2, FLAME_Y + 2, sx + 2, FLAME_Y + 8], fill=hexc("#f0e8d0"))
        d.line([sx - 2, FLAME_Y + 2, sx - 2, FLAME_Y + 8], fill=hexc("#ffffff"))
        d.line([sx, FLAME_Y, sx, FLAME_Y + 2], fill=hexc("#2a2018"))
    # the butcher's counter: a thick block top, its front, and on it a loaf, a bowl of apples, a pie, a knife
    x0, x1 = CX - 62, CX + 62
    d.rectangle([x0, COUNTER, x1, COUNTER + 6], fill=hexc("#c89a62"))
    d.line([x0, COUNTER, x1, COUNTER], fill=hexc("#f0c890"))
    for x in range(x0 + 6, x1, 9):
        d.line([x, COUNTER + 1, x, COUNTER + 6], fill=hexc("#a87a48"))
    d.rectangle([x0 + 2, COUNTER + 7, x1 - 2, H], fill=hexc("#6a4426"))
    d.line([x0 + 2, COUNTER + 7, x1 - 2, COUNTER + 7], fill=hexc("#2a180c"))
    for a, b in ((x0 + 8, CX - 4), (CX + 4, x1 - 8)):
        d.rectangle([a, COUNTER + 12, b, H + 2], outline=hexc("#4a2c16"))
    pantry.loaf(d, x0 + 8, COUNTER, 20, 9)
    d.chord([CX - 22, COUNTER - 12, CX + 2, COUNTER + 4], 0, 180, fill=hexc("#d8d0c0"))  # bowl
    d.line([CX - 21, COUNTER - 4, CX + 1, COUNTER - 4], fill=hexc("#3a5a8a"))
    for k, (ax, c) in enumerate(((CX - 18, "#c83a2a"), (CX - 12, "#8ab83a"), (CX - 6, "#d84a30"), (CX - 15, "#e0c040"))):
        ay = COUNTER - 8 - (5 if k == 3 else 0)
        d.ellipse([ax - 3, ay - 3, ax + 3, ay + 3], fill=hexc(c))
        d.point((ax - 1, ay - 2), fill=hexc("#ffffff"))
    px = CX + 22  # the pie on its board
    d.rectangle([px - 14, COUNTER - 2, px + 14, COUNTER - 1], fill=hexc("#8a5a32"))
    d.chord([px - 12, COUNTER - 12, px + 12, COUNTER + 2], 180, 360, fill=hexc("#e0a050"))
    d.rectangle([px - 12, COUNTER - 5, px + 12, COUNTER - 2], fill=hexc("#c8843a"))
    for k in range(-9, 10, 6):
        d.line([px + k, COUNTER - 10, px + k + 3, COUNTER - 6], fill=hexc("#f8d090"))
    d.line([x1 - 18, COUNTER - 2, x1 - 6, COUNTER - 2], fill=hexc("#c8ccd4"))  # a knife
    d.rectangle([x1 - 24, COUNTER - 3, x1 - 18, COUNTER - 1], fill=hexc("#5a3a22"))
    return img


def hanging(d, t):
    """Herb bunches and garlic braids on the rail, the ham on its hook: swaying a little in the draught."""
    xs = range(pantry.BAY + 14, W - pantry.BAY - 8, 14)
    for k, x in enumerate(xs):
        sw = 1.6 * math.sin(TAU * t + k * 1.3)
        if k % 3 == 1:  # a garlic braid
            for j in range(5):
                gx, gy = x + sw * (j + 1) / 5, 66 + j * 4
                d.ellipse([gx - 3, gy - 2, gx + 3, gy + 3], fill=hexc("#ece4d0"))
                d.point((gx - 1, gy - 1), fill=hexc("#ffffff"))
                d.point((gx + 1, gy + 2), fill=hexc("#c8b8a0"))
        else:  # a herb bunch, tied, hanging head down
            d.line([x, 62, x + sw * 0.3, 68], fill=hexc("#a88a5a"))
            col = ("#5a8a3a", "#7a9a4a", "#8a6aa0")[k % 3]
            for j in range(7):
                d.line([x + sw * 0.3, 68, x + sw + (j - 3) * 1.4, 80 + (j % 2) * 3], fill=hexc(col))
            d.rectangle([x - 1 + sw * 0.3, 67, x + 1 + sw * 0.3, 69], fill=hexc("#c83a3a"))
    hx = W - pantry.BAY - 12  # the ham on a hook by the right bay
    sw = 1.2 * math.sin(TAU * t + 2)
    d.line([hx, 62, hx + sw, 74], fill=hexc("#8a7a5a"))
    pantry.ham(d, int(hx + sw), 80, True)


def mouse(d, t):
    """Now and then a mouse scurries along the left bay's bottom shelf and ducks behind a jar."""
    p = (t * 1.0) % 1
    if p > 0.55:
        return
    x = 20 + p / 0.55 * 110
    y = pantry.SHELVES[2] - 1
    hop = 1 if int(p * 40) % 2 else 0
    d.ellipse([x - 4, y - 4 - hop, x + 2, y - hop], fill=hexc("#8a8078"))
    d.point((x + 2, y - 3 - hop), fill=hexc("#6a6058"))
    d.point((x - 1, y - 5 - hop), fill=hexc("#d8a0a0"))  # its ear
    d.line([x - 4, y - 1, x - 9, y - 2 + hop], fill=hexc("#b89090"))


def scene(look, t):
    img = BASE.copy()
    d = ImageDraw.Draw(img)
    hanging(d, t)
    mouse(d, t)
    pantry.oculus(img, CX, WY, WR, Light(LOOKS[look][0]), frame_w=4)
    return img


def light(look, t):
    """The light at each pixel: ambient for the hour, the window's shaft and its glow on the wall, the pool where the
    shaft lands on the counter, and the two candles. Also gives where the shaft falls, for the dust."""
    hour, amb, win, cand = LOOKS[look]
    li = Light(hour)
    ray = np.array(li.ray) / 255.0
    k_sun = li.k * win
    L = np.zeros((H, W, 3)) + np.array(amb)
    lean = 0.5 * (0.5 - li.p) * 2
    drop = COUNTER - WY
    k = np.clip((YY - WY) / drop, 0, 1.3)
    centre = CX + drop * lean * k
    half = WR * (0.75 + 1.1 * k)
    breathe = 1 + 0.08 * math.sin(TAU * t)
    shaft = np.clip((half - np.abs(XX - centre)) / 5, 0, 1) * (YY > WY + WR - 2) * (1.0 - 0.35 * np.clip(k, 0, 1))
    shaft = shaft * (YY < COUNTER + 1)
    px, py = (XX - (CX + drop * lean)) / (WR * 2.6), (YY - COUNTER - 2) / 5
    pool = np.clip(1 - np.sqrt(px * px + py * py), 0, 1)
    gx, gy = (XX - CX) / 60, (YY - WY) / 44
    glow = np.clip(1 - np.sqrt(gx * gx + gy * gy), 0, 1)
    L += ((shaft * 1.1 + pool * 1.3) * breathe + glow * glow * 0.7)[..., None] * ray * k_sun
    for j, sx in enumerate(SCONCES):
        f = 1 + 0.12 * math.sin(TAU * (t * 3 + j * 0.4)) + 0.06 * math.sin(TAU * (t * 7 + j))
        cx_, cy_ = (XX - sx) / 64, (YY - FLAME_Y) / 50
        c = np.clip(1 - np.sqrt(cx_ * cx_ + cy_ * cy_), 0, 1)
        L += (c * c * f * cand * 1.1)[..., None] * np.array([1.0, 0.7, 0.4])
    return L, shaft


def frame(look, i):
    t = i / N
    img = scene(look, t)
    alb = np.asarray(img.convert("RGB")).astype(np.float64) * 1.15
    L, shaft = light(look, t)
    rgb = alb * L
    m = ((XX - CX) ** 2 + (YY - WY) ** 2 <= WR * WR)[..., None]  # the view out is lit by the sky itself
    rgb = np.where(m, alb / 1.15, rgb)
    x = np.clip(rgb, 0, 255) / 255 * LEVELS + D
    out = Image.fromarray((np.clip(np.floor(x + 0.5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8), "RGB").convert("RGBA")
    d = ImageDraw.Draw(out)
    for j, sx in enumerate(SCONCES):  # the flames
        fl = math.sin(TAU * (t * 3 + j * 0.4))
        d.point((sx, FLAME_Y - 1), fill=(255, 240, 180))
        d.point((sx, FLAME_Y - 2), fill=(255, 200, 90))
        if fl > -0.3:
            d.point((sx + (1 if fl > 0.6 else 0), FLAME_Y - 3), fill=(255, 150, 50))
    steam = Image.new("RGBA", out.size)  # the pie steaming
    ds = ImageDraw.Draw(steam)
    for j in range(6):
        p = (t + j / 6) % 1
        sx, sy = CX + 22 + 3 * math.sin(TAU * (p + t) + j), COUNTER - 12 - p * 30
        rr = 1 + p * 2.5
        ds.ellipse([sx - rr, sy - rr, sx + rr, sy + rr], fill=(235, 230, 220, int(110 * (1 - p))))
    out.alpha_composite(steam)
    d = ImageDraw.Draw(out)
    li = Light(LOOKS[look][0])
    r = random.Random(5)  # dust drifting in the shaft
    for _ in range(90):
        x0, y0 = r.uniform(CX - 60, CX + 60), r.uniform(WY + WR, COUNTER)
        y = WY + WR + (y0 - WY - WR + (COUNTER - WY - WR) * t) % (COUNTER - WY - WR)
        x = x0 + 4 * math.sin(TAU * t + y0)
        tw = 0.5 + 0.5 * math.sin(TAU * (t * 3 + y0))
        if 0 <= x < W and shaft[int(y), int(x)] > 0.3 and tw > 0.3 and li.k > 0.3:
            d.point((x, y), fill=tuple(min(255, int(c * 1.0)) for c in li.ray) if tw > 0.75 else tuple(int(c * 0.7) for c in li.ray))
    e = np.clip(np.minimum(np.minimum(XX, YY), np.minimum(W - 1 - XX, H - 1 - YY)) / 18, 0, 1)
    out.putalpha(Image.fromarray(((e * e * (3 - 2 * e)) * 255).astype(np.uint8), "L"))
    return out


def today(look):
    return finish(pantry.backdrop(LOOKS[look][0], W, H))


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
        name = "cooking-%s.gif" % look
        big[0].save(os.path.join(OUT, name), save_all=True, append_images=big[1:], duration=1000 // FPS, loop=0, disposal=1)
        y = pad + k * (H * 2 + pad)
        cmp.paste(flat(today(look)).resize((W * 2, H * 2), Image.NEAREST), (pad, y))
        cmp.paste(big[0], (2 * pad + W * 2, y))
        if look == "day":
            frames[0].resize((W * 3, H * 3), Image.NEAREST).save(os.path.join(OUT, "cooking-closeup.png"))
        body.append('<h3>%s (2x)</h3><img src="data:image/gif;base64,%s">'
                    % (look.capitalize(), base64.b64encode(open(os.path.join(OUT, name), "rb").read()).decode()))
    cmp.save(os.path.join(OUT, "0-today-vs-living.png"))
    with open(os.path.join(OUT, "preview.html"), "w") as f:
        f.write('<!DOCTYPE html><html><head><meta charset="utf-8"><title>Cooking - living light</title><style>'
                'body{background:#0d0b09;color:#d8c8a8;font-family:sans-serif;margin:16px}'
                'img{image-rendering:pixelated;display:block;margin:8px 0 20px;max-width:100%}</style></head><body>'
                + "".join(body) + "</body></html>")


if __name__ == "__main__":
    main()
