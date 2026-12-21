"""Mockup: Husbandry's barn fully redrawn in "living light" (like Woodcutting, Foraging, Fishing and Mining), keeping
the exact barn of art/barn.py: same planks, lofts, bales, tools, pens, animals and yard.

Every pixel is relit, not just light laid on top: the barn is drawn unlit (barn._back, the pens' animals, barn._front),
then lit per pixel by its real sources: the doorway and the two high windows (shafts that breathe, pools on the straw,
the door's glow over the aisle and the walls near it), the two lanterns (flickering, lit from dusk to dawn) and a dim
ambient light for the hour. Then ordered-dithered per channel. The yard and sky through the door stay as they are, lit
by the sky. Dust drifts and glints in the shafts; flies buzz round the cows and pigs.

Three looks shown: day, dusk, night. Run: python3 mockups/husbandry-full/make.py   (Pillow + numpy; a minute or two)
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
W, H, FLOOR = 432, 150, barn.FLOOR
OUT = os.path.dirname(os.path.abspath(__file__))
YY, XX = np.mgrid[0:H, 0:W].astype(np.float64)
D = np.tile(BAYER - 0.5, (H // 4 + 1, W // 4 + 1))[:H, :W][..., None]
# look: hour, ambient (rgb), the daylight's colour and strength through the door and windows, the lanterns
LOOKS = {
    "day": (12.0, (0.92, 0.88, 0.82), (1.0, 0.93, 0.74), 1.0, 0.0),
    "dusk": (19.0, (0.66, 0.55, 0.54), (1.0, 0.62, 0.40), 0.75, 0.85),
    "night": (23.0, (0.44, 0.47, 0.66), (0.55, 0.62, 0.95), 0.35, 1.0),
}


def scene(t):
    """The barn unlit at loop time t, with the pens' animals in it."""
    rng = random.Random("husbandry")
    img = barn._back(rng)
    front = barn._front(rng)
    for _name, _box, draw in barn.PENS:
        draw(ImageDraw.Draw(img), t)
    img.alpha_composite(front)
    barn._lanterns(img, 0.0)  # the lanterns themselves, unlit: the light below lights them
    return img


def outside(look):
    o = Image.new("RGBA", (W, H))
    barn._outside(o, LOOKS[look][0], barn.look_at(LOOKS[look][0]))
    return o


def light(look, t):
    """The light at each pixel (rgb multiplier), and how much of it is the daylight shafts (for the dust)."""
    _h, amb, sun, s, lamp = LOOKS[look]
    sun, amb = np.array(sun), np.array(amb)
    shafts = np.zeros((H, W))
    for (wx0, wy0), lean, ph in zip(barn.WINDOWS, (26, -26), (0.0, 0.4)):
        k = np.clip((YY - wy0) / (FLOOR - wy0), 0, 1)
        half = 6 + 3 * k
        beam = np.clip(1 - np.abs(XX - (wx0 + 6 + lean * k)) / half, 0, 1) * (YY >= wy0) * (YY <= FLOOR + 2)
        shafts += beam * (0.55 + 0.15 * math.sin(TAU * (t + ph))) * (1.1 - k * 0.4)
        px, py = (XX - wx0 - 6 - lean) / 18, (YY - FLOOR) / 5
        shafts += np.clip(1 - np.sqrt(px * px + py * py), 0, 1) * 0.8
    x0, y0, x1, y1 = barn.DOOR
    cx = (x0 + x1) / 2
    k = np.clip((YY - (FLOOR - 8)) / (H - FLOOR + 8), 0, 1)
    spill = np.clip(1 - np.abs(XX - cx) / ((x1 - x0) / 2 + 20 * k), 0, 1) * (YY >= FLOOR - 8)
    shafts += spill * (0.8 + 0.08 * math.sin(TAU * t * 2))
    dx, dy = (XX - cx) / 150, (YY - (y0 + y1) / 2) / 90
    door = np.clip(1 - np.sqrt(dx * dx + dy * dy), 0, 1)               # the doorway lights the barn around it
    L = amb[None, None] + ((shafts * 1.1 + door * door * 0.45) * s)[..., None] * sun[None, None]
    if lamp:
        for i, (lx, ly) in enumerate(barn.LANTERNS):
            f = 1 + 0.07 * math.sin(TAU * (t * 3 + i * 0.3)) + 0.05 * math.sin(TAU * (t * 7 + i))
            ddx, ddy = (XX - lx) / 80, (YY - ly - 16) / 70
            p = np.clip(1 - np.sqrt(ddx * ddx + ddy * ddy), 0, 1)
            L = L + (p * p * lamp * f * 1.0)[..., None] * np.array([1.0, 0.7, 0.38])
            near = np.clip(1 - np.sqrt((XX - lx) ** 2 + (YY - ly - 15) ** 2) / 6, 0, 1)
            L = L + (near * lamp * 2.5)[..., None] * np.array([1.0, 0.85, 0.5])  # the glass itself
    return L, shafts * s


def frame(look, i, out_img):
    t = i / N
    base = finish(scene(t))
    alpha = base.getchannel("A")
    alb = np.asarray(base.convert("RGB")).astype(np.float64)
    L, sh = light(look, t)
    rgb = alb * L
    o = finish(out_img)  # the yard and sky, lit by the sky, as today
    oa = np.asarray(o.getchannel("A")).astype(np.float64)[..., None] / 255
    rgb = rgb * (1 - oa) + np.asarray(o.convert("RGB")).astype(np.float64) * oa
    x = np.clip(rgb, 0, 255) / 255 * 11 + D
    img = Image.fromarray((np.clip(np.floor(x + 0.5), 0, 11) * 255 / 11).astype(np.uint8), "RGB").convert("RGBA")
    d = ImageDraw.Draw(img)
    col = tuple(int(255 * v) for v in LOOKS[look][2])
    r = random.Random(6)  # dust and chaff drifting; seen where a shaft catches it
    for _ in range(120):
        x0, y0, sp = r.uniform(10, W - 10), r.uniform(20, FLOOR), r.choice([1, 1, 2])
        y = 20 + (y0 - 20 + sp * 18 * t * 4) % (FLOOR - 20)
        xx = x0 + 5 * math.sin(TAU * t * sp + y0)
        tw = 0.5 + 0.5 * math.sin(TAU * (t * 3 + y0))
        if sh[int(y), int(xx) % W] > 0.25 and tw > 0.3:
            d.point((xx, y), fill=col if tw > 0.75 else (200, 170, 120))
    for fx, fy, n in ((50, 104, 3), (160, 112, 3)):  # flies round the cows and pigs
        for k in range(n):
            a = TAU * (t * (3 + k) + k / n)
            d.point((fx + 14 * math.cos(a) + 3 * math.sin(a * 3), fy + 5 * math.sin(a * 2)), fill=(30, 26, 22))
    img.putalpha(alpha)
    return img


def flat(img, bg=(18, 16, 14, 255)):
    b = Image.new("RGBA", img.size, bg)
    b.alpha_composite(img.convert("RGBA"))
    return b.convert("RGB")


def today(look):
    """Today's: the hour's still with the pens' loops (tinted by the hour as BackdropFx does)."""
    hour = LOOKS[look][0]
    img = finish(barn.backdrop(hour))
    fx = os.path.join(ROOT, "Assets", "Resources", "Art", "BackdropFx")
    tint = {"day": (1, 1, 1), "dusk": (0.95, 0.82, 0.8), "night": (0.66, 0.72, 1.0)}[look]
    for line in open(os.path.join(fx, "husbandry.txt")):
        p = line.split()
        if p and p[0] == "loop":
            grid = Image.open(os.path.join(fx, p[1] + ".png")).convert("RGBA")
            n, cols = int(p[5]), int(p[6])
            fw, fh = grid.width // cols, grid.height // ((n + cols - 1) // cols)
            f = grid.crop((0, 0, fw, fh))
            r, g, b, a = f.split()
            f = Image.merge("RGBA", [ch.point(lambda v, k=k: int(v * k)) for ch, k in zip((r, g, b), tint)] + [a])
            img.alpha_composite(f, (int(p[2]), int(p[3])))
    return img


def main():
    looks, pad = ("day", "dusk", "night"), 8
    cmp = Image.new("RGB", (W * 2 * 2 + 3 * pad, (H * 2 + pad) * len(looks) + pad), (13, 11, 9))
    gifs = []
    for k, look in enumerate(looks):
        o = outside(look)
        frames = [flat(frame(look, i, o)) for i in range(N)]
        big = [f.resize((W * 2, H * 2), Image.NEAREST) for f in frames]
        name = "husbandry-%s.gif" % look
        big[0].save(os.path.join(OUT, name), save_all=True, append_images=big[1:], duration=1000 // FPS, loop=0, disposal=1)
        gifs.append((look, name))
        y = pad + k * (H * 2 + pad)
        cmp.paste(flat(today(look)).resize((W * 2, H * 2), Image.NEAREST), (pad, y))
        cmp.paste(big[0], (2 * pad + W * 2, y))
    cmp.save(os.path.join(OUT, "0-today-vs-full-redraw.png"))
    import base64
    body = "".join('<h3>%s (2x)</h3><img src="data:image/gif;base64,%s">' % (
        look.capitalize(), base64.b64encode(open(os.path.join(OUT, n), "rb").read()).decode()) for look, n in gifs)
    with open(os.path.join(OUT, "preview.html"), "w") as f:
        f.write('<!DOCTYPE html><html><head><meta charset="utf-8"><title>Husbandry — full living light</title><style>'
                'body{background:#0d0b09;color:#d8c8a8;font-family:sans-serif;margin:16px}'
                'img{image-rendering:pixelated;display:block;margin:8px 0 20px;max-width:100%}</style></head><body>'
                + body + '</body></html>')


if __name__ == "__main__":
    main()
