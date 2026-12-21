"""Mockup: the Woodcutting backdrop brought up to the detail of the combat style loops (mockups/style-backdrops).

Same forest as today (art/tree_scenes.py: two layers of pines and round trees, light shafts, grass, mushrooms,
fireflies), redrawn as a 4 s loop: light and fog summed in RGB and ordered-dithered onto a forest palette, depth in
four layers (hazy far pines, mid trees with lit edges, foreground trunks and ferns), and things that move: the canopy
and grass sway in a passing gust, light shafts breathe with dust motes drifting in them, fog creeps along, leaves
fall and tumble, fireflies wander and blink, a bird crosses the canopy gap.

Run: python3 mockups/woodcutting-detailed/make.py   (Pillow + numpy)
"""

import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw

W, H = 432, 150
N, FPS = 48, 12
TAU = math.tau
OUT = os.path.dirname(os.path.abspath(__file__))
YY, XX = np.mgrid[0:H, 0:W].astype(np.float64)
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float64) + 0.5) / 16 - 0.5
DITHER = np.tile(BAYER, (H // 4 + 1, W // 4 + 1))[:H, :W][..., None]


def hexc(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float64)


PALETTE = np.array([hexc(c) for c in [
    "#0c120c", "#121c12", "#18261a", "#1e3020", "#263c28", "#2e4a30", "#38583a", "#446a44", "#527c4c", "#64904e",
    "#7ca458", "#9cbc68", "#c4d488", "#e8eab4",           # greens up to sunlit
    "#3e5a48", "#4e6c58", "#62806a", "#7a9680",            # fog
    "#1a120c", "#2a1c12", "#3c2a1a", "#523a22", "#6a4c2c",  # bark and earth
]])


def quantize(rgb, spread=12):
    """Ordered dither onto the palette."""
    x = rgb + DITHER * spread
    d = ((x[..., None, :] - PALETTE[None, None]) ** 2).sum(-1)
    return PALETTE[d.argmin(-1)].astype(np.uint8)


def mask(draw_fn):
    img = Image.new("L", (W, H), 0)
    draw_fn(ImageDraw.Draw(img))
    return np.asarray(img).astype(np.float64)[..., None] / 255


def over(base, m, col, a=1.0):
    return base * (1 - m * a) + hexc(col) * m * a if isinstance(col, str) else base * (1 - m * a) + col * m * a


def pine(d, x, base, h, fill=255, lean=0.0):
    """A pine: four stacked tiers (lean shifts the top tiers sideways: sway)."""
    w = h // 3
    for i in range(4):
        y0 = base - h + i * h // 5
        ww = w * (i + 2) // 5
        dx = lean * (3 - i) / 3
        d.polygon([(x + dx, y0), (x + dx - ww, y0 + h // 3), (x + dx + ww, y0 + h // 3)], fill=fill)
    d.rectangle([x - 1, base - h // 5, x + 1, base], fill=fill)


def rgrad(top, bot):
    t = (YY / (H - 1))[..., None]
    return hexc(top) * (1 - t) + hexc(bot) * t


rng = random.Random("woodcutting-detailed")
FAR = [(rng.randint(-10, W + 10), rng.randint(70, 84), rng.randint(40, 62)) for _ in range(34)]
MID_PINES = [(rng.randint(0, W), rng.randint(112, 118), rng.randint(62, 92), rng.uniform(0, TAU)) for _ in range(12)]
MID_ROUND = [(rng.randint(10, W - 10), rng.randint(110, 116), rng.randint(30, 40), rng.uniform(0, TAU)) for _ in range(6)]
SHAFTS = [(60, 26, 0.0), (150, 20, 0.3), (232, 30, 0.55), (318, 22, 0.15), (392, 18, 0.75)]  # top x, width, phase
MUSHROOMS = [rng.randint(20, W - 20) for _ in range(9)]
GRASS = [(x, rng.randint(2, 5), rng.choice(["#446a44", "#527c4c", "#64904e"])) for x in range(4, W - 4, 3)]


def gust(x, t):
    """The wind: a wave rolling left to right twice a loop; 0 calm .. 1 full lean."""
    return max(0.0, math.sin(x * 0.012 - TAU * t * 2)) ** 2


def frame(t):
    # sky behind the canopy: dark at the top, lighter where the sun breaks through
    rgb = rgrad("#18261a", "#2e4a30")
    sun = np.clip(1 - np.sqrt((XX - 300) ** 2 + (YY + 10) ** 2 * 2.5) / 230, 0, 1) ** 2
    rgb += sun[..., None] * hexc("#7ca458") * (0.55 + 0.05 * math.sin(TAU * t))
    # far pines: one silhouette, pale with distance
    far = mask(lambda d: [pine(d, x, b, h) for x, b, h in FAR])
    rgb = over(rgb, far, "#2e4a40")
    rgb = over(rgb, far * (YY[..., None] < 60), "#38583a", 0.4)  # their lit tips
    # fog creeping along the far trees
    fog = np.clip(np.sin(XX * 0.03 + np.sin(XX * 0.011 + 1.3) * 2 - TAU * t) * 0.5 + 0.5, 0, 1)
    band = np.exp(-((YY - 92) / 14) ** 2)
    rgb = over(rgb, (fog * band * 0.55)[..., None], "#62806a")
    # mid round trees (behind the mid pines): cluster of discs; the crown sways, the lit side follows the sun
    for x, base, r, ph in MID_ROUND:
        lean = 1.6 * math.sin(TAU * t + ph) + 2.0 * gust(x, t)
        trunk = mask(lambda d: d.rectangle([x - 2, base - r, x + 2, base], fill=255))
        rgb = over(rgb, trunk, "#2a1c12")
        cr = random.Random(x)
        blobs = [(x + cr.randint(-r // 2, r // 2), base - r - cr.randint(0, r // 2), r * cr.uniform(0.55, 0.8))
                 for _ in range(6)]
        crown = mask(lambda d: [d.ellipse([bx + lean - br, by - br, bx + lean + br, by + br], fill=255) for bx, by, br in blobs])
        lit = mask(lambda d: [d.ellipse([bx + lean - br + 3, by - br - 2, bx + lean + br - 1, by + br - 5], fill=255)
                              for bx, by, br in blobs])
        rgb = over(rgb, crown, "#263c28")
        rgb = over(rgb, crown * lit, "#38583a")
        rgb = over(rgb, crown * lit * (XX[..., None] > x + lean), "#446a44", 0.7)
    # mid pines: dark body, lit right edge; tops lean in the sway and the gust
    for x, base, h, ph in MID_PINES:
        lean = 1.2 * math.sin(TAU * t + ph) + 2.5 * gust(x, t)
        body = mask(lambda d: pine(d, x, base, h, 255, lean))
        right = mask(lambda d: pine(d, x + 2, base, h, 255, lean))
        rgb = over(rgb, body, "#1e3020")
        rgb = over(rgb, body * (1 - right) * 0 + body * (XX[..., None] > x + 1) * (1 - right * 0), "#2e4a30", 0.6)
        edge = body * (1 - mask(lambda d: pine(d, x - 1, base, h, 255, lean)))
        rgb = over(rgb, edge, "#527c4c")
    # light shafts: each breathes on its own; brighter near the top
    shafts = np.zeros((H, W))
    for sx, sw, ph in SHAFTS:
        xx = XX - (sx + (YY * 0.28))  # leaning right as they fall
        a = np.clip(1 - np.abs(xx - sw / 2) / (sw / 2), 0, 1) ** 0.5
        k = 0.22 + 0.10 * math.sin(TAU * (t + ph))
        shafts += a * k * np.clip(1.15 - YY / H * 0.7, 0, 1)
    rgb += shafts[..., None] * hexc("#c4d488") * 0.9
    # ground: earth and moss, warmer in the shafts' pools
    ground = (YY >= 128)[..., None]
    rgb = np.where(ground, rgrad("#2a3a20", "#1a120c") + shafts[..., None] * 60, rgb)
    rgb = over(rgb, ((YY >= 127) & (YY < 129))[..., None].astype(float), "#38583a")
    px = quantize(np.clip(rgb, 0, 255))
    img = Image.fromarray(px, "RGB").convert("RGBA")
    d = ImageDraw.Draw(img)

    # grass: blades lean with the gust as it rolls past
    for x, h, c in GRASS:
        g = gust(x, t)
        tip = x + 1.5 * g + 0.5 * math.sin(TAU * t * 2 + x)
        d.line([x, 128, tip, 128 - h], fill=c)
    gr = random.Random(5)
    for _ in range(90):  # moss, pebbles and roots on the forest floor
        x, y = gr.randint(4, W - 4), gr.randint(131, 146)
        k = gr.random()
        if k < 0.5:
            d.point((x, y), fill="#2e4a30")
            d.point((x + 1, y), fill="#38583a")
        elif k < 0.8:
            d.rectangle([x, y, x + 1, y], fill="#523a22")
            d.point((x, y - 1), fill="#6a4c2c")
        else:
            d.line([x, y, x + gr.randint(4, 9), y + gr.randint(-1, 1)], fill="#2a1c12")
    for x in MUSHROOMS:  # mushrooms: red caps with white spots
        d.line([x, 127, x, 130], fill="#e8dcc0")
        d.rectangle([x - 2, 125, x + 2, 126], fill="#c83a2a")
        d.point((x - 1, 125), fill="#ffffff")
    # foreground: two dark trunks at the edges and ferns at the bottom corners, swaying
    br = random.Random(3)
    for tx, tw in ((22, 13), (W - 38, 15)):  # bark: dark body, lit side toward the sun, ridges, roots, moss
        d.polygon([(tx, 0), (tx + tw, 0), (tx + tw + 3, 136), (tx + tw + 7, 141), (tx - 7, 141), (tx - 3, 136)],
                  fill="#1a120c")
        d.rectangle([tx + tw - 4, 0, tx + tw - 1, 136], fill="#2a1c12")
        d.line([tx + tw - 1, 0, tx + tw - 1, 136], fill="#3c2a1a")
        for _ in range(26):
            x, y, l = tx + br.randint(1, tw - 3), br.randint(0, 130), br.randint(3, 8)
            d.line([x, y, x, y + l], fill="#0c120c" if x < tx + tw - 5 else "#1a120c")
        for y in range(96, 136, 2):
            d.point((tx + br.randint(0, 3), y), fill="#38583a")
        d.ellipse([tx + 4, 60, tx + 8, 66], fill="#0c120c")  # a knot
        d.point((tx + 7, 61), fill="#2a1c12")
    for fx, sgn in ((8, 1), (W - 8, -1)):
        for k in range(5):
            a = -math.pi / 2 + sgn * (0.25 + k * 0.28) + 0.06 * math.sin(TAU * t * 2 + k)
            for s in range(0, 26 - k * 2):
                x, y = fx + math.cos(a) * s, 150 + math.sin(a) * s
                d.point((x, y), fill="#264a28")
                if s % 3 == 0:
                    d.point((x + sgn, y - 1), fill="#38583a")
    # dust motes drifting down through the shafts, catching the light
    r = random.Random(7)
    for sx, sw, ph in SHAFTS:
        for _ in range(9):
            y0, x0, sp = r.uniform(0, 128), r.uniform(0, sw), r.choice([1, 2])
            y = (y0 + sp * 128 * t) % 128
            x = sx + y * 0.28 + x0 + 2 * math.sin(TAU * t * sp + y0)
            tw = 0.5 + 0.5 * math.sin(TAU * (t * 3 + y0))
            if tw > 0.3:
                d.point((x, y), fill="#e8eab4" if tw > 0.8 else "#c4d488")
    # leaves falling, tumbling (a leaf is 2x1 then 1x2 as it turns)
    r = random.Random(11)
    for _ in range(14):
        x0, y0, sp = r.uniform(30, W - 30), r.uniform(0, 128), r.choice([1, 1, 2])
        col = r.choice(["#c4a040", "#9cbc68", "#d88a3a"])
        y = (y0 + sp * 140 * t) % 140 - 6
        x = x0 + 10 * math.sin(TAU * t * 2 * sp + x0) + 4 * gust(x0, t)
        if y > 127:
            continue
        flip = math.sin(TAU * (t * 4 * sp) + x0) > 0
        d.point((x, y), fill=col)
        d.point((x + 1, y) if flip else (x, y + 1), fill=col)
    # fireflies: wander on little loops, blink
    r = random.Random(13)
    for _ in range(22):
        cx, cy, rx, ry, ph = r.uniform(40, W - 40), r.uniform(70, 124), r.uniform(3, 9), r.uniform(2, 5), r.uniform(0, 1)
        laps = r.choice([1, -1])
        x = cx + rx * math.cos(TAU * (laps * t + ph))
        y = cy + ry * math.sin(TAU * (laps * 2 * t + ph))
        b = math.sin(TAU * (t * 2 + ph))
        if b > 0.2:
            d.point((x, y), fill="#f0f0a0")
            if b > 0.75:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    d.point((x + dx, y + dy), fill="#9cbc68")
    # a bird crossing the gap in the canopy once a loop
    bx = -20 + (W + 40) * ((t * 1.0 + 0.3) % 1.0)
    by = 22 + 6 * math.sin(TAU * t * 2)
    up = int(t * N) % 4 < 2
    d.point((bx, by), fill="#0c120c")
    d.line([bx - 3, by - (2 if up else -1), bx - 1, by], fill="#0c120c")
    d.line([bx + 1, by, bx + 3, by - (2 if up else -1)], fill="#0c120c")
    return img


def feather(img):
    a = np.asarray(img).astype(np.float64)
    e = np.clip(np.minimum(np.minimum(XX, YY), np.minimum(W - 1 - XX, H - 1 - YY)) / 18, 0, 1)
    e = (e * e * (3 - 2 * e))[..., None]
    bg = hexc("#12100e")
    return Image.fromarray((a[..., :3] * e + bg * (1 - e)).astype(np.uint8), "RGB")


def main():
    frames = [feather(frame(i / N)) for i in range(N)]
    big = [f.resize((W * 2, H * 2), Image.NEAREST) for f in frames]
    big[0].save(os.path.join(OUT, "woodcutting.gif"), save_all=True, append_images=big[1:],
                duration=1000 // FPS, loop=0, disposal=1)
    frames[12].resize((W * 3, H * 3), Image.NEAREST).save(os.path.join(OUT, "woodcutting-closeup.png"))
    cur = Image.open(os.path.join(OUT, "..", "..", "Assets", "Resources", "Art", "Backdrops", "woodcutting.png"))
    bg = Image.new("RGBA", cur.size, (18, 16, 14, 255))
    bg.alpha_composite(cur)
    pad = 8
    cmp = Image.new("RGB", (W * 2 + 2 * pad, H * 4 + 3 * pad), (13, 11, 9))
    cmp.paste(bg.convert("RGB").resize((W * 2, H * 2), Image.NEAREST), (pad, pad))
    cmp.paste(big[12], (pad, 2 * pad + H * 2))
    cmp.save(os.path.join(OUT, "0-current-vs-detailed.png"))


if __name__ == "__main__":
    main()
