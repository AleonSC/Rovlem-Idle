"""Mockup: Husbandry's barn (art/barn.py) in the "living light" style, by day and at dusk, as a 4 s loop.

The barn is exactly today's: barn.backdrop(hour) finished as the game's, with the pens' animal loops and daytint from
BackdropFx/husbandry. Only the light is new, as layers over it (as Farming's is built):
- The shafts from the high windows and the door are dithered, breathe, and land as pools of light on the straw.
- Dust and hay chaff drift and glint where they cross a shaft; flies buzz round the cows and pigs.
- The doorway's light spills across the aisle floor; at dusk the two lanterns throw flickering dithered pools.
Run: python3 mockups/husbandry-detailed/make.py   (Pillow + numpy)
"""

import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))
from art import barn  # noqa: E402
from art.backdrop_kit import finish  # noqa: E402
from art.backdrop_styles import BAYER  # noqa: E402

N, FPS = 48, 12
TAU = math.tau
W, H = 432, 150
OUT = os.path.dirname(os.path.abspath(__file__))
FX = os.path.join(ROOT, "Assets", "Resources", "Art", "BackdropFx")
YY, XX = np.mgrid[0:H, 0:W].astype(np.float64)
D = np.tile(BAYER - 0.5, (H // 4 + 1, W // 4 + 1))[:H, :W]
LOOKS = {"day": (12.0, (255, 236, 180), 1.0, 0.0, (1, 1, 1)), "dusk": (19.0, (255, 170, 110), 0.85, 0.9, (0.95, 0.82, 0.8))}


def loops():
    out = []
    for line in open(os.path.join(FX, "husbandry.txt")):
        p = line.split()
        if p and p[0] == "loop":
            grid = Image.open(os.path.join(FX, p[1] + ".png")).convert("RGBA")
            n, cols = int(p[5]), int(p[6])
            fw, fh = grid.width // cols, grid.height // ((n + cols - 1) // cols)
            frames = [grid.crop(((i % cols) * fw, (i // cols) * fh, (i % cols + 1) * fw, (i // cols + 1) * fh)) for i in range(n)]
            out.append((int(p[2]), int(p[3]), frames))
    return out


def dithered(a, rgb, top=255, levels=6):
    al = (np.clip(np.floor(a * levels + 0.5 + D), 0, levels) * top / levels).astype(np.uint8)
    img = Image.new("RGBA", (W, H), tuple(rgb) + (0,))
    img.putalpha(Image.fromarray(al, "L"))
    return img


def shafts(t, strength):
    """The window and door shafts as soft dithered beams that breathe, and the pools they make on the floor."""
    a = np.zeros((H, W))
    for (wx0, wy0), lean, ph in zip(barn.WINDOWS, (26, -26), (0.0, 0.4)):
        k = np.clip((YY - wy0) / (barn.FLOOR - wy0), 0, 1)
        cx = wx0 + 6 + lean * k
        half = 6 + 3 * k
        beam = np.clip(1 - np.abs(XX - cx) / half, 0, 1) * (YY >= wy0) * (YY <= barn.FLOOR)
        a += beam * (0.35 + 0.12 * math.sin(TAU * (t + ph))) * (1.1 - k * 0.5)
        pool = np.clip(1 - np.sqrt(((XX - wx0 - 6 - lean) / 16) ** 2 + ((YY - barn.FLOOR) / 4) ** 2), 0, 1)
        a += pool * 0.55
    x0, _, x1, _ = barn.DOOR  # the doorway's spill over the aisle
    k = np.clip((YY - (barn.FLOOR - 6)) / (H - barn.FLOOR + 6), 0, 1)
    spill = np.clip(1 - np.abs(XX - (x0 + x1) / 2) / ((x1 - x0) / 2 + 16 * k), 0, 1) * (YY >= barn.FLOOR - 6)
    a += spill * (0.5 + 0.08 * math.sin(TAU * t * 2))
    return np.clip(a * strength, 0, 1)


def lanterns(t, lit):
    a = np.zeros((H, W))
    for i, (lx, ly) in enumerate(barn.LANTERNS):
        f = 1 + 0.08 * math.sin(TAU * (t * 3 + i * 0.3)) + 0.05 * math.sin(TAU * (t * 7 + i))
        p = np.clip(1 - np.sqrt((XX - lx) ** 2 + ((YY - ly - 16) * 1.2) ** 2) / 54, 0, 1)
        a += p * p * f
    return np.clip(a * lit * np.clip((YY - 14) / 12, 0, 1), 0, 1)  # not into the rafters' fade


def frame(base, anim, look, i):
    t = i / N
    hour, scol, strength, lit, tint = LOOKS[look]
    img = base.copy()
    for x, y, frames in anim:
        f = frames[i % len(frames)]
        if tint != (1, 1, 1):
            r, g, b, a = f.split()
            f = Image.merge("RGBA", [ch.point(lambda v, k=k: int(v * k)) for ch, k in zip((r, g, b), tint)] + [a])
        img.alpha_composite(f, (x, y))
    sh = shafts(t, strength)
    img.alpha_composite(dithered(sh, scol, 190))
    if lit:
        img.alpha_composite(dithered(lanterns(t, lit), (255, 180, 90), 100))
    d = ImageDraw.Draw(img)
    r = random.Random(6)  # dust and chaff drifting; bright where a shaft catches it
    for _ in range(110):
        x0, y0, sp = r.uniform(10, W - 10), r.uniform(20, barn.FLOOR), r.choice([1, 1, 2])
        y = 20 + (y0 - 20 + sp * 18 * t * 4) % (barn.FLOOR - 20)
        x = x0 + 5 * math.sin(TAU * t * sp + y0)
        xi, yi = int(x) % W, int(y)
        tw = 0.5 + 0.5 * math.sin(TAU * (t * 3 + y0))
        if sh[yi, xi] > 0.15 and tw > 0.3:
            d.point((x, y), fill=scol if tw > 0.75 else (200, 170, 120))
    for fx, fy, n in ((50, 104, 3), (160, 112, 3)):  # flies round the cows and pigs
        for k in range(n):
            a = TAU * (t * (3 + k) + k / n)
            d.point((fx + 14 * math.cos(a) + 3 * math.sin(a * 3), fy + 5 * math.sin(a * 2)), fill=(30, 26, 22))
    return img


def flat(img, bg=(18, 16, 14, 255)):
    b = Image.new("RGBA", img.size, bg)
    b.alpha_composite(img.convert("RGBA"))
    return b.convert("RGB")


def main():
    anim = loops()
    big, pad = {}, 8
    cmp = Image.new("RGB", (W * 4 + 3 * pad, H * 4 + 3 * pad), (13, 11, 9))
    for k, look in enumerate(("day", "dusk")):
        base = finish(barn.backdrop(LOOKS[look][0]))
        frames = [flat(frame(base, anim, look, i)) for i in range(N)]
        big[look] = [f.resize((W * 2, H * 2), Image.NEAREST) for f in frames]
        big[look][0].save(os.path.join(OUT, "husbandry-%s.gif" % look), save_all=True, append_images=big[look][1:],
                          duration=1000 // FPS, loop=0, disposal=1)
        today = base.copy()
        tint = LOOKS[look][4]
        for x, y, fr in anim:
            f = fr[10]
            if tint != (1, 1, 1):
                r, g, b, a = f.split()
                f = Image.merge("RGBA", [ch.point(lambda v, k=k: int(v * k)) for ch, k in zip((r, g, b), tint)] + [a])
            today.alpha_composite(f, (x, y))
        cmp.paste(flat(today).resize((W * 2, H * 2), Image.NEAREST), (pad + k * (W * 2 + pad), pad))
        cmp.paste(big[look][10], (pad + k * (W * 2 + pad), 2 * pad + H * 2))
    cmp.save(os.path.join(OUT, "0-current-vs-detailed.png"))
    import base64
    gifs = "".join('<h3>%s (2x)</h3><img src="data:image/gif;base64,%s">' % (
        look.capitalize(), base64.b64encode(open(os.path.join(OUT, "husbandry-%s.gif" % look), "rb").read()).decode())
        for look in ("day", "dusk"))
    with open(os.path.join(OUT, "preview.html"), "w") as f:
        f.write('<!DOCTYPE html><html><head><meta charset="utf-8"><title>Husbandry — living light</title><style>'
                'body{background:#0d0b09;color:#d8c8a8;font-family:sans-serif;margin:16px}'
                'img{image-rendering:pixelated;display:block;margin:8px 0 20px;max-width:100%}</style></head><body>'
                + gifs + '</body></html>')


if __name__ == "__main__":
    main()
