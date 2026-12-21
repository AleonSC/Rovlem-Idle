"""Mockup: every Foraging plant scene (art/forage_scenes.py, behind the node list while you forage it) in "living light",
as Woodcutting's trees were done: each scene kept exactly (the same rng, so every bush, stalk and bird stands where it
does in the still), redrawn per frame with its pieces moving, lit per pixel and ordered-dithered per channel (11 levels),
as a 4 s loop.

Moving everywhere the piece appears: grass and flax sway in a wave of wind, bushes stir, butterflies flutter about,
birds flap and glide, fireflies blink (glowcap spores rise instead), mist drifts, clouds bob, stars twinkle, glows
(the sun, glowcaps, starblooms, sunfruit) breathe. Light: the sun's warm glow breathing, a gust of light running over the
ground by day. Each scene's own touches: see EXTRA below.

Run: python3 mockups/forage-scenes-living/make.py   (Pillow + numpy)
"""

import base64
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))
from art import forage_scenes as fs  # noqa: E402
from art.backdrop_kit import finish, wn, wx  # noqa: E402
from art.backdrop_kit import glow as kit_glow  # noqa: E402
from art.backdrop_styles import BAYER  # noqa: E402
from art.core import hexc  # noqa: E402

N, FPS = 48, 12
TAU = math.tau
W, H = 432, 150
LEVELS = 11
OUT = os.path.dirname(os.path.abspath(__file__))
YY, XX = np.mgrid[0:H, 0:W].astype(np.float64)
D = np.tile(BAYER - 0.5, (H // 4 + 1, W // 4 + 1))[:H, :W][..., None]
T = [0.0]   # the loop's time, 0..1, read by the moving helpers
MODE = {}   # per scene: how its fireflies move ("rise" for spores)


def ph(*v):
    """A fixed phase 0..1 from numbers (where a piece stands), so each moves on its own beat."""
    return (math.sin(sum(a * (12.9898 + 7.1 * k) for k, a in enumerate(v))) * 43758.5453) % 1.0


def wave(x, y=0.0, k=1):
    """The wind: a wave rolling across from the left, once (or k times) per loop."""
    return math.sin(TAU * (T[0] * k - x / W * 1.5 + y * 0.01))


# ------------------------------------------------------------------ forage_scenes' pieces, moving (same rng use)

def grass(d, rng, y, cols, chance=0.6, tall=4):
    for x in range(0, W, 2):
        if rng.random() < chance:
            lean, h, c = rng.choice((-1, 0, 1)), rng.randint(1, tall), hexc(rng.choice(cols))
            s = round(0.9 * wave(x, y) * min(1.0, h / 3))
            d.line([x, y, x + lean + s, y - h], fill=c)


def flax_plant(d, x, y, h, rng, big):
    stem = hexc(rng.choice(["#4a7a32", "#5a8a3a", "#3f6a2c"]))
    c = hexc(rng.choice(["#5a7ae0", "#7a96f0", "#4a66c8", "#9ab0f4"]))
    s = round(1.6 * wave(x, y) * min(1.0, h / 7))
    d.line([x, y, x + s, y - h], fill=stem)
    if big:
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, -1), (0, 1)):
            d.point((x + s + dx, y - h - 1 + dy), fill=c)
        d.point((x + s, y - h - 1), fill=hexc("#f0e8a0"))
    else:
        d.point((x + s, y - h - 1), fill=c)


def bush(d, cx, base, r, rng, leaf, lit, fruit=None, fruit_size=1, n_fruit=None):
    s = 0.9 * wave(cx, base) * min(1.0, r / 10)
    for _ in range(8):
        bx, by = cx + rng.randint(-r, r), base - rng.randint(r // 2, r + 2)
        rr = rng.randint(r // 2, max(r // 2 + 1, r - 1))
        o = round(s * (base - by) / (r + 2))
        d.ellipse([bx - rr + o, by - rr, bx + rr + o, by + rr], fill=hexc(leaf))
    for _ in range(5):
        bx, by = cx + rng.randint(-r, r // 2), base - rng.randint(r, r + 4)
        rr = rng.randint(2, max(3, r // 2))
        o = round(s * 1.2)
        d.ellipse([bx - rr + o, by - rr, bx + rr + o, by + rr], fill=hexc(lit))
    if fruit:
        for _ in range(n_fruit or r + 2):
            bx, by = cx + rng.randint(-r, r), base - rng.randint(2, r + 4)
            bx += round(s * (base - by) / (r + 4))
            if fruit_size == 1:
                d.rectangle([bx, by, bx + 1, by], fill=hexc(fruit))
            else:
                d.ellipse([bx - fruit_size, by - fruit_size, bx + fruit_size, by + fruit_size], fill=hexc(fruit))
                d.point((bx - 1, by - 1), fill=(255, 255, 255, 140))


def butterflies(d, rng, n, cols, y0=70, y1=120):
    for _ in range(n):
        x, y = rng.randint(wx(20), wx(220)), rng.randint(y0, y1)
        c = hexc(rng.choice(cols))
        p = ph(x, y)
        x += 14 * math.sin(TAU * (T[0] + p))
        y += 5 * math.sin(TAU * (T[0] * 2 + p)) + 2 * math.sin(TAU * (T[0] * 3 + p * 2))
        up = math.sin(TAU * (T[0] * 8 + p)) > 0
        d.point((x - 1, y - (1 if up else 0)), fill=c)
        d.point((x + 1, y - (1 if up else 0)), fill=c)
        if up:
            d.point((x - 1, y - 2), fill=c)
            d.point((x + 1, y - 2), fill=c)
        d.point((x, y + 1), fill=hexc("#2a2018"))


def bird(d, x, y, col, s=2):
    p = ph(x, y)
    x += 10 * math.sin(TAU * (T[0] + p))
    y += 3 * math.sin(TAU * (T[0] * 2 + p))
    f = math.sin(TAU * (T[0] * 4 + p))  # wings: up, level, down
    tip = -2 if f > 0.4 else (1 if f < -0.4 else -1)
    d.line([x - s, y + tip, x, y], fill=hexc(col))
    d.line([x, y, x + s, y + tip], fill=hexc(col))


def fireflies(img, rng, n, col, y0=40, y1=128, r=2):
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    c = hexc(col)
    for _ in range(n):
        x, y = rng.randint(0, W), rng.randint(y0, y1)
        p = ph(x, y)
        if MODE.get("fireflies") == "rise":  # spores drifting up, round and round
            y = y0 + (y - y0 - T[0] * (y1 - y0)) % (y1 - y0)
            x += 3 * math.sin(TAU * (T[0] * 2 + p))
            b = 0.6 + 0.4 * math.sin(TAU * (T[0] * 3 + p))
        else:  # wandering a little, blinking
            x += 4 * math.sin(TAU * (T[0] + p))
            y += 3 * math.sin(TAU * (T[0] * 2 + p * 3))
            b = math.sin(TAU * (T[0] * 2 + p))
        if b <= 0:
            continue
        gd.ellipse([x - r, y - r, x + r, y + r], fill=c[:3] + (int(60 * b),))
        gd.point((x, y), fill=c[:3] + (int(255 * min(1.0, b * 1.4)),))
    img.alpha_composite(g)


def mist(img, y0, y1, rgba, soft=False):
    """A band of mist, thicker and thinner in drifting swells."""
    a = np.zeros((H, W))
    for y in range(max(0, y0), min(H, y1 + 1)):
        a[y] = rgba[3] * (y - y0) / max(1, y1 - y0) if soft else rgba[3]
    sw = np.array([1 + 0.35 * math.sin(TAU * (T[0] - x / W)) + 0.15 * math.sin(TAU * (T[0] * 2 + x / 70)) for x in range(W)])
    a = np.clip(a * sw[None, :], 0, 255)
    m = np.zeros((H, W, 4), np.uint8)
    m[..., 0], m[..., 1], m[..., 2] = rgba[0], rgba[1], rgba[2]
    m[..., 3] = a.astype(np.uint8)
    img.alpha_composite(Image.fromarray(m, "RGBA"))


def clouds(d, rng, n, col, y0=8, y1=40):
    for _ in range(n):
        x, y = rng.randint(-20, W), rng.randint(y0, y1)
        x += round(3 * math.sin(TAU * (T[0] + ph(x, y))))
        for k in range(rng.randint(3, 5)):
            r = rng.randint(4, 8)
            d.ellipse([x + k * 7 - r, y - r // 2, x + k * 7 + r, y + r // 2 + 1], fill=hexc(col))


def stars(d, rng, n, y1, cols=("#8a8aa8", "#c8c8d8", "#e8e8f0")):
    for _ in range(n):
        x, y, c = rng.randint(0, W), rng.randint(0, y1), hexc(rng.choice(cols))
        b = math.sin(TAU * (T[0] * 2 + ph(x, y)))
        d.point((x, y), fill=c if b > -0.5 else c[:3] + (90,))


def glow(img, cx, cy, rgb, scale=1.0):
    kit_glow(img, cx, cy, rgb, scale * (1 + 0.14 * math.sin(TAU * (T[0] + ph(cx, cy)))))


for _name in ("grass", "flax_plant", "bush", "butterflies", "bird", "fireflies", "mist", "clouds", "stars", "glow"):
    setattr(fs, _name, globals()[_name])


# ------------------------------------------------------------------ each scene's light and touches

def gust(ground):
    """A gust of light running over the ground once per loop (as the farm's wheat)."""
    c = -120 + T[0] * (W + 240)
    g = np.clip(1 - np.abs(XX - c + (YY - ground) * 0.6) / 70, 0, 1) * (YY >= ground)
    return g * g * 0.16


def sunlight(x, y, rgb, k=0.35, reach=150):
    px, py = (XX - x) / reach, (YY - y) / (reach * 0.8)
    c = np.clip(1 - np.sqrt(px * px + py * py), 0, 1)
    return (c * c * k * (1 + 0.1 * math.sin(TAU * T[0])))[..., None] * np.array(rgb)


def shaft(pts, rgb, k):
    m = Image.new("L", (W, H))
    ImageDraw.Draw(m).polygon(pts, fill=255)
    from PIL import ImageFilter
    a = np.asarray(m.filter(ImageFilter.GaussianBlur(4))).astype(np.float64) / 255
    return (a * k * (1 + 0.15 * math.sin(TAU * T[0])))[..., None] * np.array(rgb)


def lights(spots, rgb, k, reach):
    L = np.zeros((H, W, 3))
    for sx, sy in spots:
        b = 1 + 0.25 * math.sin(TAU * (T[0] + ph(sx, sy)))
        px, py = (XX - sx) / reach, (YY - sy) / reach
        c = np.clip(1 - np.sqrt(px * px + py * py), 0, 1)
        L += (c * c * k * b)[..., None] * np.array(rgb)
    return L


WARM = (1.0, 0.86, 0.62)


def falling(d, n, cols, seed, y0=0, y1=H, drift=6):
    """Bits drifting down through y0..y1 once per loop, swaying."""
    r = random.Random(seed)
    for _ in range(n):
        x0, yy, c, p = r.uniform(0, W), r.uniform(y0, y1), r.choice(cols), r.random()
        y = y0 + (yy - y0 + T[0] * (y1 - y0)) % (y1 - y0)
        x = x0 + drift * math.sin(TAU * (T[0] * 2 + p))
        tilt = 1 if math.sin(TAU * (T[0] * 3 + p)) > 0 else 0
        d.line([x, y, x + 1, y + tilt], fill=hexc(c))


def hen(d, x, y, flip=False):
    """A hen pecking about (feet at y)."""
    k = math.sin(TAU * T[0] * 2)
    s = -1 if flip else 1
    peck = k > 0.6
    d.ellipse([x - 4, y - 7, x + 4, y], fill=hexc("#d8843a"))
    d.line([x - 2, y, x - 2, y + 2], fill=hexc("#e8b040"))
    d.line([x + 1, y, x + 1, y + 2], fill=hexc("#e8b040"))
    hx, hy = x + 5 * s, (y - 2 if peck else y - 8)
    d.ellipse([hx - 2, hy - 2, hx + 2, hy + 2], fill=hexc("#d8843a"))
    d.point((hx, hy - 3), fill=hexc("#d03028"))
    d.point((hx + 3 * s, hy), fill=hexc("#e8b040"))


def sparkles(d, n, box, seed, col=(255, 255, 240)):
    r = random.Random(seed)
    x0, y0, x1, y1 = box
    for _ in range(n):
        x, y, p = r.uniform(x0, x1), r.uniform(y0, y1), r.random()
        b = math.sin(TAU * (T[0] * 2 + p))
        if b > 0.75:
            d.point((x, y), fill=col)
            d.point((x + 1, y), fill=col[:3] + (120,))


def shooting_star(d):
    p = T[0]
    if 0.2 < p < 0.4:
        q = (p - 0.2) / 0.2
        x, y = 120 + q * 150, 14 + q * 34
        for k in range(8):
            a = int(255 * (1 - k / 8) * (1 - q * 0.5))
            d.point((x - k * 2, y - k * 0.45), fill=(255, 250, 220, a))


# node -> (ambient, light(t) -> extra light field, before(img, d) drawn before lighting, after(img, d) over it)
def cfg_flax(node):
    return {"amb": 1.0, "light": lambda: sunlight(wx(196), 22, WARM, 0.15, 170) + gust(108)[..., None] * np.array(WARM)}


def cfg_hedge(sx, sy):
    return {"amb": 1.0, "light": lambda: sunlight(wx(sx), sy, WARM, 0.18, 170) + gust(116)[..., None] * np.array(WARM)}


SCENES = {
    "flax_patch": cfg_flax("flax_patch"),
    "flax_field": cfg_flax("flax_field"),
    "berry_bush": cfg_hedge(60, 30),
    "cotton_bush": cfg_hedge(180, 30),
    "sunfruit_bush": dict(cfg_hedge(120, 30), after=lambda img, d: falling(d, 14, ["#f0c060", "#ffe0a0"], "pollen", 60, H, 8)),
    "nesting_hedge": {"amb": 1.0, "light": lambda: sunlight(wx(40), 40, (1.0, 0.84, 0.66), 0.12, 160) + gust(106)[..., None] * np.array(WARM),
                      "before": lambda img, d: falling(d, 8, ["#f0ece4", "#f4eef0"], "feathers", 20, 130, 10)},
    "henhouse": {"amb": 1.0, "light": lambda: sunlight(wx(20), 10, WARM, 0.3, 220) + gust(118)[..., None] * np.array(WARM)
                 + lights([(wx(120) - 23, 96)], (1.0, 0.75, 0.4), 0.25, 30),
                 "before": lambda img, d: (hen(d, int(wx(150) + 10 * math.sin(TAU * T[0])), 138), hen(d, wx(90), 142, True),
                                           falling(d, 5, ["#f4f0e8", "#c87a3a"], "henfeathers", 100, 148, 5))},
    "cliffside_nests": {"amb": 1.0, "light": lambda: sunlight(wx(200), 20, (1.0, 0.95, 0.85), 0.25, 220),
                        "after": lambda img, d: sparkles(d, 70, (wx(108), 98, W, H), "sea")},
    "mushroom_ring": {"amb": 0.92, "light": lambda: shaft([(wx(102), 0), (wx(126), 0), (wx(144), 140), (wx(96), 140)], (0.95, 1.0, 0.75), 0.35)
                      + lights([(wx(120), 136)], (0.85, 0.95, 0.7), 0.2, 50),
                      "after": lambda img, d: falling(d, 18, ["#e8f0c0", "#c8d8a0"], "motes", 0, 134, 3)},
    "glowcap_hollow": {"amb": 0.86, "fireflies": "rise",
                       "light": lambda: lights([(wx(28), 104), (wx(76), 76), (wx(118), 130), (wx(146), 104), (wx(188), 72),
                                                (wx(224), 98), (wx(56), 132), (wx(168), 134), (wx(206), 132)], (0.35, 0.9, 0.85), 0.45, 34)},
    "marsh_herb_beds": {"amb": 0.98, "light": lambda: sunlight(wx(200), 96, (1.0, 0.8, 0.6), 0.25, 220),
                        "after": lambda img, d: [sparkles(d, 10, (px - pw // 2 + 4, py - 3, px + pw // 2 - 4, py + 3), "pool%d" % px, (230, 236, 230))
                                                  for px, py, pw in ((wx(30), 118, 46), (wx(120), 124, 70), (wx(206), 116, 40), (wx(76), 138, 54), (wx(176), 140, 60))]},
    "silverbark_thicket": {"amb": 0.95, "light": lambda: sum(shaft([(x, 0), (x + 16, 0), (x - 26, 118), (x - 50, 118)], (1.0, 0.95, 0.85), 0.09)
                                                             for x in (wx(150), wx(190), wx(225))),
                           "before": lambda img, d: falling(d, 30, ["#e8eef4", "#c8d0d8"], "leaves", 0, H, 8)},
    "starbloom_glade": {"amb": 0.9, "light": lambda: lights(BLOOMS, (1.0, 0.95, 0.65), 0.35, 26),
                        "after": lambda img, d: shooting_star(d)},
}


def _blooms():
    rng = random.Random("starbloom_glade")  # where starbloom_glade puts its blooms: replay its rng up to them
    T[0] = 0.0
    img = fs.NODES["starbloom_glade"](rng)
    a = np.asarray(img).astype(int)
    return [(x, y) for y in range(126, 148) for x in range(W) if a[y, x, 0] > 235 and a[y, x, 2] > 150 and a[y, x, 1] > 220][::6]


BLOOMS = _blooms()


def frame(node, i):
    T[0] = i / N
    c = SCENES[node]
    MODE.clear()
    if "fireflies" in c:
        MODE["fireflies"] = c["fireflies"]
    img = fs.NODES[node](random.Random(node))
    d = ImageDraw.Draw(img)
    if "before" in c:
        c["before"](img, d)
    alb = np.asarray(ImageEnhance.Color(ImageEnhance.Brightness(img).enhance(1.5)).enhance(1.25).convert("RGB")).astype(np.float64)
    L = c["amb"] + c["light"]()
    x = np.clip(alb * L, 0, 255) / 255 * LEVELS + D
    out = Image.fromarray((np.clip(np.floor(x + 0.5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8), "RGB").convert("RGBA")
    if "after" in c:
        c["after"](out, ImageDraw.Draw(out))
    e = np.clip(np.minimum(np.minimum(XX, YY), np.minimum(W - 1 - XX, H - 1 - YY)) / 18, 0, 1)
    out.putalpha(Image.fromarray(((e * e * (3 - 2 * e)) * 255).astype(np.uint8), "L"))
    return out


def flat(img, bg=(18, 16, 14, 255)):
    b = Image.new("RGBA", img.size, bg)
    b.alpha_composite(img.convert("RGBA"))
    return b.convert("RGB")


def today(node):
    import importlib
    importlib.reload(fs)  # the untouched pieces
    img = finish(fs.backdrop(node))
    for name in ("grass", "flax_plant", "bush", "butterflies", "bird", "fireflies", "mist", "clouds", "stars", "glow"):
        setattr(fs, name, globals()[name])
    return img


def main():
    nodes, pad = list(fs.NODES), 8
    cmp = Image.new("RGB", (W * 4 + 3 * pad, (H * 2 + pad) * len(nodes) + pad), (13, 11, 9))
    body = []
    for k, node in enumerate(nodes):
        frames = [flat(frame(node, i)) for i in range(N)]
        big = [f.resize((W * 2, H * 2), Image.NEAREST) for f in frames]
        name = "%02d-%s.gif" % (k + 1, node)
        big[0].save(os.path.join(OUT, name), save_all=True, append_images=big[1:], duration=1000 // FPS, loop=0, disposal=1)
        y = pad + k * (H * 2 + pad)
        cmp.paste(flat(today(node)).resize((W * 2, H * 2), Image.NEAREST), (pad, y))
        cmp.paste(big[0], (2 * pad + W * 2, y))
        body.append('<h3>%s (2x)</h3><img src="%s">' % (node.replace("_", " ").capitalize(), name))
    cmp.save(os.path.join(OUT, "0-today-vs-living.png"))
    with open(os.path.join(OUT, "preview.html"), "w") as f:
        f.write('<!DOCTYPE html><html><head><meta charset="utf-8"><title>Foraging scenes - living light</title><style>'
                'body{background:#0d0b09;color:#d8c8a8;font-family:sans-serif;margin:16px}'
                'img{image-rendering:pixelated;display:block;margin:8px 0 20px;max-width:100%}</style></head><body>'
                + "".join(body) + "</body></html>")


if __name__ == "__main__":
    main()
