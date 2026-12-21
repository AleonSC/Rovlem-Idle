"""Mockup: the Foraging backdrop (the forager's tent, art/forage_tent.py) brought up to the detail of the combat
style loops, as a 4 s loop.

Same tent: canvas walls, the back flap tied open on the dusk, herb bundles drying on the ridge rope, a lantern, baskets
heaped with the skill's finds. Now:
- Light: the lantern's warm light falls off across the canvas and floor in dithered steps and flickers; the dusk
  spills a cool glow through the flap onto the mat; a breeze sends a slow ripple of light across the canvas.
- The lantern swings a little on its cord, its flame flickers, and a moth circles it.
- The herb bundles sway on the rope, each on its own swing.
- Outside the flap: dusk sky in dithered bands, clouds drifting, the first stars, far trees, grass swaying, fireflies.
- Dust drifts in the lantern light; the glowcaps and starblooms in the baskets pulse.

Run: python3 mockups/foraging-detailed/make.py   (Pillow + numpy)
"""

import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))
from art import forage_tent as ft  # noqa: E402
from art.core import hexc  # noqa: E402

W, H, FLOOR = 432, 150, 118
N, FPS = 48, 12
TAU = math.tau
OUT = os.path.dirname(os.path.abspath(__file__))
YY, XX = np.mgrid[0:H, 0:W].astype(np.float64)
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float64) + 0.5) / 16 - 0.5
DITHER = np.tile(BAYER, (H // 4 + 1, W // 4 + 1))[:H, :W][..., None]
KEY = (255, 0, 255, 255)  # marks the flap's opening in the back layer
CX = W // 2
RIDGE = max(4, H // 25)
ROPE = RIDGE + max(6, H // 18)
FW, FT = max(16, W // 9), int(H * 0.48)


def rgb(c):
    return np.array(hexc(c)[:3], np.float64)


def posterize(a, levels=18):
    """Ordered dither each channel onto `levels` steps: light falls off in dithered bands, hues stay."""
    step = 255 / (levels - 1)
    return (np.clip(np.floor(a / step + 0.5 + DITHER), 0, levels - 1) * step).astype(np.uint8)


# ------------------------------------------------------------------ still parts (drawn once)

def back_layer():
    """The tent's canvas and mat (forage_tent.tent without the rope, herbs, lantern, glow or baskets), the flap's
    opening in KEY."""
    rng = random.Random("foraging")
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)
    eave = int(H * 0.42)
    d.rectangle([0, 0, W, H], fill=hexc(ft.CANVAS))
    d.polygon([(0, 0), (CX - 4, RIDGE), (0, eave)], fill=hexc(ft.CANVAS_D))
    d.polygon([(W, 0), (CX + 4, RIDGE), (W, eave)], fill=hexc(ft.CANVAS_D))
    for k in range(1, 5):
        for side in (-1, 1):
            ex = CX + side * (W // 2) * k // 4
            d.line([CX + side * 4, RIDGE, ex, FLOOR if abs(ex - CX) < W // 2 else eave], fill=hexc(ft.SEAM))
    d.line([0, eave, CX - 4, RIDGE], fill=hexc(ft.CANVAS_L))
    d.line([W, eave, CX + 4, RIDGE], fill=hexc(ft.CANVAS_L))
    for _ in range(W * H // 120):
        x, y = rng.randint(0, W - 1), rng.randint(0, FLOOR)
        d.point((x, y), fill=hexc(rng.choice(["#2a2117", "#3a2e20", "#2e2519"])))
    for y in range(FT, FLOOR):  # the opening
        t = (y - FT) / max(1, FLOOR - FT)
        hw = int(FW * (0.35 + 0.65 * t))
        d.line([CX - hw, y, CX + hw, y], fill=KEY)
    for side in (-1, 1):  # the flaps, rolled and tied
        x0 = CX + side * FW
        d.polygon([(CX, FT - 2), (x0 + side * 4, FLOOR), (x0 + side * 9, FLOOR), (CX + side * 3, FT - 2)], fill=hexc(ft.CANVAS_L))
        d.ellipse([x0 + side * 4 - 3, FLOOR - 20, x0 + side * 4 + 3, FLOOR - 14], fill=hexc(ft.CANVAS_D))
        d.line([x0 + side * 2, FLOOR - 17, x0 + side * 8, FLOOR - 17], fill=hexc("#5a3a20"))
    d.rectangle([0, 0, W, RIDGE - 1], fill=hexc("#3e2c1a"))
    d.rectangle([0, FLOOR, W, H], fill=hexc("#4a3a26"))
    d.rectangle([0, FLOOR, W, FLOOR + 1], fill=hexc("#2e2416"))
    for y in range(FLOOR + 3, H, 4):
        for x in range((y // 4) % 2 * 3, W, 6):
            d.line([x, y, x + 2, y], fill=hexc("#6a5432"))
    return img


def basket_layer():
    """The baskets and their finds on a clear layer, without the finds' baked glows; and where the glowing finds sit."""
    rng = random.Random("foraging-baskets")
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)
    kinds = ft.FINDS[:]
    rng.shuffle(kinds)
    glows = []
    i = 0
    for r, (base, k) in enumerate([(FLOOR + 6, 0.75), (H - 6, 1.0)]):
        x = rng.randint(4, 14) + (0 if r % 2 else 18)
        while x < W - 6:
            bw, bh = int(rng.randint(24, 36) * k), int(rng.randint(13, 22) * k)
            bx = x + bw // 2
            if not (r == 0 and abs(bx - CX) < FW + 8):
                name, fn = kinds[i % len(kinds)]
                rim = base - bh
                if name in ft.GLOWING:
                    glows.append((bx, rim - 5, name, bw))
                    saved = ft.glow
                    ft.glow = lambda *a, **kw: None  # their glow pulses per frame instead
                    try:
                        d = fn(img, d, bx, rim, bw, rng)
                    finally:
                        ft.glow = saved
                else:
                    fn(d, bx, rim, bw, rng)
                ft._basket(d, bx, base, bw, bh, bh > 17)
                i += 1
            x += bw + (rng.randint(14, 30) if r == 0 else rng.randint(10, 24))
    return img, glows


BACK = back_layer()
HOLE = (np.asarray(BACK)[..., :4] == np.array(KEY)).all(-1)
BASKETS, GLOWS = basket_layer()
BUNDLES = []
for i, x in enumerate(range(8, W, max(5, W // 40) * 2)):
    if abs(x - CX) < 14:
        continue
    BUNDLES.append((x, ["#4a6a34", "#8a7a44", "#5a7a3a", "#6a6a3a", "#9a8a50"][i % 5],
                    ["#5a6aa8", None, "#a890c0", None, "#c8a858"][i % 5], 8 + (i * 5) % 7, random.Random(i).uniform(0, 1)))


def rope_y(x):
    return ROPE + int(3 * (1 - ((x - CX) / (W / 2)) ** 2))


# ------------------------------------------------------------------ per frame

def outside(t):
    """The dusk through the flap: sky bands, a low sun's glow, clouds drifting, the first stars, far trees, grass."""
    top = rgb("#4a4068")
    bot = rgb("#e8a070")
    k = np.clip((YY - FT) / (FLOOR - FT), 0, 1)[..., None]
    sky = top * (1 - k) + bot * k
    sun = np.clip(1 - np.sqrt((XX - CX - 6) ** 2 + (YY - FLOOR + 14) ** 2 * 3) / 40, 0, 1)[..., None]
    sky += sun * rgb("#ffd890") * 0.6
    img = Image.fromarray(posterize(sky, 12), "RGB").convert("RGBA")
    d = ImageDraw.Draw(img)
    r = random.Random(4)
    for _ in range(4):  # clouds drifting right, wrapping
        cy, cw, sp = r.randint(FT + 4, FT + 22), r.randint(10, 18), r.choice([1, 2])
        cx = CX - FW + ((r.uniform(0, 1) + sp * t * 0.5) % 1.0) * (2 * FW + cw) - cw
        d.rectangle([cx, cy, cx + cw, cy + 2], fill="#8a6a88")
        d.rectangle([cx + 3, cy - 1, cx + cw - 4, cy], fill="#a87e90")
        d.line([cx + 1, cy + 3, cx + cw - 1, cy + 3], fill="#6a5070")
    for k2 in range(5):  # first stars, slowly coming and going
        sx, sy = CX - FW + 6 + k2 * 7, FT + 3 + (k2 * 5) % 9
        if math.sin(TAU * (t + k2 / 5)) > 0.1:
            d.point((sx, sy), fill="#f0e8ff")
    ty0 = int(FT + (FLOOR - FT) * 0.5)  # far trees: a ragged line
    for x in range(CX - FW, CX + FW + 1):
        ty = ty0 + int(4 * ((x * 7) % 5) / 5 + 3 * ((x // 5) % 2))
        d.line([x, ty, x, FLOOR], fill="#28302c")
    for x in range(CX - FW, CX + FW + 1, 2):  # grass in front of them, swaying
        lean = 1.5 * math.sin(TAU * t * 2 + x * 0.3)
        d.line([x, FLOOR, x + lean, FLOOR - 3 - (x * 3) % 3], fill="#3a4a34")
    r = random.Random(6)
    for _ in range(5):  # fireflies outside
        fx, fy, ph = r.uniform(CX - FW + 4, CX + FW - 4), r.uniform(FLOOR - 14, FLOOR - 3), r.uniform(0, 1)
        if math.sin(TAU * (t * 2 + ph)) > 0.3:
            d.point((fx + 2 * math.cos(TAU * (t + ph)), fy + math.sin(TAU * 2 * (t + ph))), fill="#f0f0a0")
    return img


def frame(t):
    swing = 1.2 * math.sin(TAU * t)                      # the lantern's swing, px at the lamp
    flick = 0.9 + 0.06 * math.sin(TAU * t * 7) + 0.04 * math.sin(TAU * t * 11 + 1.3)
    lx, ly = CX + swing, ROPE + 10
    scene = BACK.copy()
    out = outside(t)
    scene.paste(out, (0, 0), Image.fromarray((HOLE * 255).astype(np.uint8), "L"))
    scene.alpha_composite(BASKETS)
    a = np.asarray(scene)[..., :3].astype(np.float64)
    # light: dim ambient, the lantern's warm pool, the dusk's cool spill through the flap, a breeze rippling the canvas
    dist = np.sqrt((XX - lx) ** 2 + ((YY - ly) * 1.25) ** 2)
    lamp = np.clip(1 - dist / 300, 0, 1) ** 2 * 1.1 * flick
    halo = np.clip(1 - dist / 70, 0, 1) ** 2 * flick       # the air round the lamp, glowing
    dusk = np.clip(1 - np.sqrt((XX - CX) ** 2 * 0.5 + (YY - FLOOR - 6) ** 2 * 3) / 70, 0, 1) * (YY > FLOOR - 2)
    ripple = 0.05 * np.sin(XX * 0.05 - YY * 0.02 - TAU * t) * (YY < FLOOR) * (~HOLE)
    light = 0.8 + lamp + ripple
    lit = (a * light[..., None] * np.array([1.12, 1.0, 0.82]) + dusk[..., None] * rgb("#c07a70") * 0.35
           + halo[..., None] * rgb("#ffb060") * 0.45)
    lit = np.where(HOLE[..., None], a, lit)  # outside keeps its own light
    img = Image.fromarray(posterize(np.clip(lit, 0, 255)), "RGB").convert("RGBA")
    d = ImageDraw.Draw(img)

    # glowing finds pulse (halo dithered in, then a few bright points)
    halo = np.zeros((H, W))
    for gx, gy, name, bw in GLOWS:
        p = 0.6 + 0.4 * math.sin(TAU * (t * 2 + gx / 97))
        halo += np.clip(1 - np.sqrt((XX - gx) ** 2 + ((YY - gy) * 1.6) ** 2) / (bw * 0.9), 0, 1) ** 2 * p
    if GLOWS:
        base = np.asarray(img)[..., :3].astype(np.float64)
        col = np.array([0.35, 0.9, 0.8])
        img = Image.fromarray(posterize(np.clip(base + halo[..., None] * col * 130, 0, 255)), "RGB").convert("RGBA")
        d = ImageDraw.Draw(img)

    # the rope and the herb bundles swaying on it
    d.line([(x, rope_y(x)) for x in range(0, W + 1, 2)], fill="#c8b080")
    for x, leaf, tip, L, ph in BUNDLES:
        y = rope_y(x)
        sway = 1.6 * math.sin(TAU * (t + ph)) + 0.6 * math.sin(TAU * (t * 2 + ph * 3))
        d.line([x, y, x, y + 2], fill="#6a4a2a")
        d.line([x - 1, y + 3, x + 1, y + 3], fill="#5a3a20")
        for k in range(-2, 3):
            ex, ey = x + k + sway, y + 3 + L - abs(k)
            d.line([x, y + 3, ex, ey], fill=leaf)
            if tip and k % 2 == 0:
                d.point((ex, ey + 1), fill=tip)
    # the lantern on its cord, swinging, flame flickering
    d.line([CX, RIDGE, lx, ly - 8], fill="#2a2a2a")
    d.line([lx - 4, ly - 8, lx + 4, ly - 8], fill="#5a4a3a")
    d.rectangle([lx - 3, ly - 8, lx + 3, ly + 3], fill="#3a3028")
    d.rectangle([lx - 2, ly - 6, lx + 2, ly + 1], fill="#ffd27a")
    fh = 3 + (1 if flick > 0.93 else 0)
    d.line([lx, ly - 1, lx, ly - 1 - fh], fill="#fff4c0")
    d.point((lx + (1 if math.sin(TAU * t * 5) > 0 else -1), ly - 2), fill="#ffb050")
    d.line([lx - 4, ly + 3, lx + 4, ly + 3], fill="#5a4a3a")
    # a moth circling the lantern
    ma = TAU * t * 2
    mx, my = lx + 13 * math.cos(ma), ly - 2 + 6 * math.sin(ma * 1.5)
    wing = int(t * N) % 2
    d.point((mx, my), fill="#d8c8a8")
    d.point((mx - 1, my - wing), fill="#b8a888")
    d.point((mx + 1, my - wing), fill="#b8a888")
    # dust drifting in the lantern's light
    r = random.Random(17)
    for _ in range(40):
        a0, rad, sp = r.uniform(0, TAU), r.uniform(10, 110), r.choice([1, 2])
        x = lx + math.cos(a0) * rad * 1.6 + 4 * math.sin(TAU * t * sp + a0)
        y = (ly + math.sin(a0) * rad * 0.5 + 40 + sp * 60 * t) % 110 + 8
        tw = 0.5 + 0.5 * math.sin(TAU * (t * 3 + a0))
        if tw > 0.55 and 0 <= x < W:
            d.point((x, y), fill="#ffe8b0" if tw > 0.85 else "#c8a870")
    return img


def feather(img):
    a = np.asarray(img).astype(np.float64)[..., :3]
    e = np.clip(np.minimum(np.minimum(XX, YY), np.minimum(W - 1 - XX, H - 1 - YY)) / 18, 0, 1)
    e = (e * e * (3 - 2 * e))[..., None]
    return Image.fromarray((a * e + rgb("#12100e") * (1 - e)).astype(np.uint8), "RGB")


def main():
    frames = [feather(frame(i / N)) for i in range(N)]
    big = [f.resize((W * 2, H * 2), Image.NEAREST) for f in frames]
    big[0].save(os.path.join(OUT, "foraging.gif"), save_all=True, append_images=big[1:],
                duration=1000 // FPS, loop=0, disposal=1)
    frames[10].resize((W * 3, H * 3), Image.NEAREST).save(os.path.join(OUT, "foraging-closeup.png"))
    cur = Image.open(os.path.join(ROOT, "Assets", "Resources", "Art", "Backdrops", "foraging.png"))
    bg = Image.new("RGBA", cur.size, (18, 16, 14, 255))
    bg.alpha_composite(cur)
    pad = 8
    cmp = Image.new("RGB", (W * 2 + 2 * pad, H * 4 + 3 * pad), (13, 11, 9))
    cmp.paste(bg.convert("RGB").resize((W * 2, H * 2), Image.NEAREST), (pad, pad))
    cmp.paste(big[10], (pad, 2 * pad + H * 2))
    cmp.save(os.path.join(OUT, "0-current-vs-detailed.png"))


if __name__ == "__main__":
    main()
