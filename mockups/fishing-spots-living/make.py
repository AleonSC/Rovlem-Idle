"""Mockup: Fishing's spot scenes (art/underwater.py: coast, lake, river, deep) in "living light", as 4 s loops.

Each is the water under the spot you fish, which fades in over the open water while you fish there (the fish swim
over it, UnderwaterFish.cs; not drawn here). Same waters and layouts as today, now lit per pixel and ordered-dithered
per channel (11 levels), with everything moving:
- coast: bright sea water over sand: sun shafts sway, a caustic net plays over the sand ripples, kelp sways at both
  sides, bubbles rise, a crab's sand puff, a starfish and shells catching the light.
- lake: green, murky water: lily pads dark against the bright surface, light leaking round their edges, their stems
  and the reed beds swaying, a sunken log, thick drifting motes and slow, dim shafts.
- river: clear running water: current streaks flowing past, weed streaming downstream and fluttering, bubbles carried
  along, a strong caustic net on the pebbles and boulders.
- deep (Anglerfish, Leviathan's Pool): far below the light: a faint glow from above, rock walls, marine snow falling,
  specks of glowing life pulsing on the walls, a jellyfish drifting and pulsing, glowing tube worms on the bed.
Drawn with the art check's exact maths (dsin, sqrt). Run: python3 mockups/fishing-spots-living/make.py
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
from art.backdrop_styles import dsin  # noqa: E402
from art.living_backdrops import _Grid, _rgb  # noqa: E402

N, FPS = 48, 12
TAU = math.tau
LEVELS = 11
OUT = os.path.dirname(os.path.abspath(__file__))

# top and bottom water, surface light, caustic strength, shafts (x, width, phase), their strength, bed (y, top, under)
LOOK = {
    "coast": dict(top="#2c7c90", bot="#0e3448", light="#c8e4e0", net=0.18, gain=1.45, shaft=0.30,
                  shafts=[(30, 26, 0.0), (120, 20, 0.3), (206, 30, 0.55), (290, 22, 0.1), (372, 28, 0.75)],
                  bed=(132, "#b4a274", "#8a7856"), slant=0.3),
    "lake": dict(top="#3c6a4c", bot="#10221a", light="#b4c8a0", net=0.08, gain=1.3, shaft=0.16,
                 shafts=[(90, 18, 0.0), (240, 24, 0.4), (340, 16, 0.7)],
                 bed=(134, "#362e20", "#201a10"), slant=0.2),
    "river": dict(top="#44808a", bot="#163a48", light="#d0e0dc", net=0.2, gain=1.4, shaft=0.24,
                  shafts=[(50, 22, 0.0), (160, 26, 0.35), (270, 20, 0.6), (370, 24, 0.85)],
                  bed=(136, "#6a6456", "#45423a"), slant=0.42),
    "deep": dict(top="#14283a", bot="#020408", light="#3a5468", net=0.04, gain=1.15, shaft=0.10,
                 shafts=[(200, 40, 0.0)], bed=(142, "#121822", "#06090f"), slant=0.05),
}


class Spot:
    def __init__(self, kind, w=432, h=150):
        self.kind, self.c = kind, LOOK[kind]
        g = self.g = _Grid(w, h)
        rng = random.Random("fishing-spot-living-" + kind)
        self.rng_seed = kind
        self.bed = self.c["bed"][0]
        self.bedline = self.bed + 2 * dsin(g.xx * 0.031) + 1.2 * dsin(g.xx * 0.083 + 1.1)
        if kind == "coast":
            self.kelp = [(x, rng.randint(55, 110), rng.uniform(0, TAU)) for x in (12, 22, 33, 44, 380, 392, 404, 418)]
            self.rocks = [(100, 30), (250, 40), (340, 24)]
        elif kind == "lake":
            self.pads = [(60, 22, rng.randint(-4, 4)), (190, 30, rng.randint(-4, 4)), (300, 18, rng.randint(-4, 4))]
            self.reeds = [(x, rng.randint(45, 100), rng.uniform(0, TAU)) for x in list(range(4, 64, 4)) + list(range(360, 430, 4))]
        elif kind == "river":
            self.streaks = [(rng.randrange(w), rng.randrange(8, 118), rng.randint(8, 22), rng.choice([1, 2])) for _ in range(46)]
            self.pebbles = [(rng.randrange(w), rng.randrange(self.bed, h), rng.randint(2, 6),
                             rng.choice(["#6c6454", "#56524a", "#7c735e", "#423f3a", "#70563e"])) for _ in range(120)]
            self.rocks = [(110, 30), (290, 38)]
        else:
            self.walls = [[int(30 + 14 * math.sin(y / 11.0 + side * 2) + 8 * math.sin(y / 4.5)) for y in range(h)]
                          for side in (0, 1)]
            self.life = [(rng.choice([rng.randrange(4, 40), w - rng.randrange(4, 40)]), rng.randrange(10, 140),
                          rng.choice(["#42e8d0", "#b47aff", "#5ac8ff"]), rng.uniform(0, 1)) for _ in range(26)]
            self.worms = [(rng.randrange(60, w - 60), rng.uniform(0, 1)) for _ in range(9)]

    # -------------------------------------------------------------------------------------------- the lit water
    def _light(self, t):
        g, c = self.g, self.c
        W, H = g.w, g.h
        k = (g.yy / (H - 1))[..., None]
        rgb = _rgb(c["top"]) * (1 - k) + _rgb(c["bot"]) * k
        sx = W * 0.55 + W * 0.03 * math.sin(TAU * t)
        gx, gy = (g.xx - sx) * 0.5, g.yy * 1.7
        glow = np.clip(1 - np.sqrt(gx * gx + gy * gy) / (W * 0.4), 0, 1)
        rgb += (glow * glow)[..., None] * _rgb(c["light"]) * 0.35
        flow = TAU * t * (2 if self.kind == "river" else 1)
        a = dsin(g.xx * 0.23 + dsin(g.yy * 0.19 + TAU * t) * 1.8 + flow)
        b = dsin(g.xx * 0.17 - g.yy * 0.21 + dsin(g.xx * 0.13 - TAU * t) * 1.5 - TAU * t * 2)
        net = np.clip(1 - np.abs(a + b) * 1.6, 0, 1)
        net = net * net
        rgb += (net * np.clip(1 - g.yy / (H * 0.4), 0, 1) * c["net"])[..., None] * _rgb(c["light"])
        shafts = np.zeros((H, W))
        for x0, sw, ph in c["shafts"]:
            xc = x0 + 6 * math.sin(TAU * (t + ph)) + g.yy * c["slant"]
            s = np.sqrt(np.clip(1 - np.abs(g.xx - xc - sw / 2) / (sw / 2), 0, 1))
            shafts += s * (c["shaft"] + 0.10 * c["shaft"] * 3 * math.sin(TAU * (t * 2 + ph)) / 3) * np.clip(1.1 - g.yy / H, 0, 1)
        rgb += shafts[..., None] * _rgb(c["light"]) * 0.8
        # the surface: a rippling bright line with glints (the deep has none: it's far above)
        if self.kind != "deep":
            sy = 2.5 + 1.2 * dsin(g.xx * 0.06 - TAU * t * 2) + 0.6 * dsin(g.xx * 0.17 + TAU * t * 3)
            surf = np.clip(1 - np.abs(g.yy - sy) / 1.3, 0, 1)[..., None]
            rgb = rgb * (1 - surf) + _rgb(c["light"]) * surf
            glint = (np.clip(dsin(g.xx * 0.21 - TAU * t * 3) + dsin(g.xx * 0.13 + TAU * t * 2) - 1.2, 0, 1)
                     * np.clip(1 - np.abs(g.yy - sy - 2) / 1.2, 0, 1))
            rgb += (glint * 1.4)[..., None] * np.array([240.0, 248.0, 244.0])
            rgb = np.where((g.yy < sy - 1)[..., None], _rgb(c["light"]) * 0.9, rgb)
        # the bed, with the caustic net and the shafts playing over it
        on_bed = g.yy >= self.bedline
        kb = np.clip((g.yy - self.bedline) / 12, 0, 1)[..., None]
        bed = _rgb(c["bed"][1]) * (1 - kb) + _rgb(c["bed"][2]) * kb
        ripple = np.clip(dsin(g.xx * 0.4 + dsin(g.xx * 0.05) * 2) - 0.6, 0, 1)[..., None]
        lit = 0.75 + (net * c["net"] * 2.4 + shafts * 0.8)[..., None]
        bed = (bed + ripple * 16) * lit
        rgb = np.where(on_bed[..., None], bed, rgb)
        return rgb, net, shafts

    def frame(self, t):
        g = self.g
        rgb, net, shafts = self._light(t)
        x = np.clip(rgb * self.c["gain"], 0, 255) / 255 * LEVELS + g.dither
        img = Image.fromarray((np.clip(np.floor(x + 0.5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8), "RGB")
        img = img.convert("RGBA")
        getattr(self, "_" + self.kind)(ImageDraw.Draw(img), t, img)
        return g.feather(img)

    # -------------------------------------------------------------------------------------------- what moves
    def _snow(self, d, t, n, cols, speed=0.5):
        W, bed = self.g.w, self.bed
        mr = random.Random(21)
        for _ in range(n):
            x0, y0, sp = mr.uniform(0, W), mr.uniform(0, bed), mr.choice([1, 1, 2])
            y = (y0 + sp * bed * t * speed * 2) % bed if speed else y0
            x = (x0 + 6 * math.sin(TAU * t + y0)) % W
            tw = 0.5 + 0.5 * math.sin(TAU * (t * 2 + y0))
            if tw > 0.35:
                d.point((x, y), fill=cols[1] if tw > 0.8 else cols[0])

    def _bubbles(self, d, t, vents, drift=0.0):
        bed = self.bed
        br = random.Random(9)
        for vx in vents:
            for j in range(6):
                ph, sp = br.uniform(0, 1), br.choice([1, 2])
                p = (t * sp + ph) % 1
                y = bed - p * (bed - 4)
                x = vx + 2 * math.sin(TAU * (t * 3 + ph) + y * 0.1) + drift * p
                if y < bed * 0.4:
                    d.ellipse([x - 1, y - 1, x + 1, y + 1], outline="#a8d0d8")
                    d.point((x - 1, y - 1), fill="#f0fafa")
                else:
                    d.point((x, y), fill="#c8e4e8")

    def _rock(self, d, x, w, dark, mid, lit):
        y = self.bed - 9
        d.ellipse([x, y, x + w, y + 18], fill=dark)
        d.ellipse([x + 2, y + 1, x + w - 3, y + 9], fill=mid)
        d.line([x + 3, y + 2, x + w // 3, y + 2], fill=lit)

    def _coast(self, d, t, img):
        bed = self.bed
        for x, w in self.rocks:
            self._rock(d, x, w, "#2a343c", "#3e4a54", "#7a8a94")
        for x, hgt, ph in self.kelp:  # kelp swaying with the swell, its blades catching the light
            for s in range(hgt):
                q = s / hgt
                sway = q * math.sqrt(q) * (5 * math.sin(TAU * t + ph + s * 0.05) + 2)
                d.point((x + sway, bed + 6 - s), fill=("#1e5028", "#2c6630")[(s // 5) % 2])
                d.point((x + sway + 1, bed + 6 - s), fill="#1a4222")
                if s % 9 == 8:
                    d.line([x + sway + 1, bed + 6 - s, x + sway + 4, bed + 4 - s], fill="#3e7c3a")
        for sx, sy in ((172, 141), (300, 144)):  # starfish
            for dx, dy in ((0, -2), (0, 2), (-2, 0), (2, 0), (0, 0), (-1, -1), (1, 1), (1, -1), (-1, 1)):
                d.point((sx + dx, sy + dy), fill="#d0603c")
            d.point((sx, sy - 1), fill="#f09060")
        for k, (sx, sy) in enumerate(((70, 146), (210, 145), (360, 147))):  # shells glinting
            d.point((sx, sy), fill="#e0ccd0")
            d.point((sx + 1, sy), fill="#c8a0aa")
            if math.sin(TAU * (t * 2 + k * 0.3)) > 0.8:
                d.point((sx, sy - 1), fill="#ffffff")
        p = (t * 2) % 1  # a crab's sand puff
        if p < 0.5:
            for j in range(5):
                d.point((236 + j * 2 - 4 + p * 6 * (j - 2), bed + 1 - p * 10 - (j % 2) * 2), fill="#c8b88a")
        self._bubbles(d, t, (150, 320))
        self._snow(d, t, 50, ("#5a9aa8", "#a0ccd0"))

    def _lake(self, d, t, img):
        bed = self.bed
        for x0, w, lean in self.pads:  # lily pads from below, light leaking round them; stems swaying
            off = 1.5 * math.sin(TAU * t + x0)
            d.rectangle([x0 + off, 0, x0 + w + off, 2], fill="#1a3418")
            d.line([x0 + off - 1, 3, x0 + w + off + 1, 3], fill="#e0ecb8")
            for s in range(3, bed - 1):
                q = (s - 3) / (bed - 4)
                sx = x0 + w // 2 + lean * q + off * (1 - q) + 1.2 * math.sin(TAU * t + s * 0.05 + x0)
                d.point((sx, s), fill="#2c4a22")
        for x, hgt, ph in self.reeds:  # reed beds swaying
            for s in range(hgt):
                q = s / hgt
                sway = q * q * (3 * math.sin(TAU * t + ph) + 1)
                d.point((x + sway, bed + 4 - s), fill=("#3a5422", "#4e682c")[(s // 6) % 2])
        d.rectangle([228, bed - 10, 296, bed - 3], fill="#2e2016")  # the sunken log
        d.line([228, bed - 10, 296, bed - 10], fill="#5a4630")
        d.ellipse([292, bed - 11, 300, bed - 3], fill="#4a3524")
        d.point((296, bed - 7), fill="#2e2016")
        self._bubbles(d, t, (262,))
        self._snow(d, t, 160, ("#4e6e52", "#8aa872"), speed=0.15)  # thick, slow motes

    def _river(self, d, t, img):
        W, bed = self.g.w, self.bed
        for x, y, n, sp in self.streaks:  # the current
            xx = (x + W * t * sp) % (W + 40) - 20
            d.line([xx, y, xx + n, y], fill="#8ab0b4" if sp == 2 else "#6c9aa2")
        for x, y, w, col in self.pebbles:
            d.ellipse([x, y, x + w, y + 2], fill=col)
            d.point((x + 1, y), fill="#9a927c")
        for x, w in self.rocks:
            self._rock(d, x, w, "#323a40", "#4a545c", "#8a96a0")
        for x in range(20, W, 44):  # weed streaming downstream, fluttering
            for k in range(3):
                flick = 2 * math.sin(TAU * t * 3 + x * 0.1 + k)
                d.line([x + k * 2, bed + 4, x + k * 2 + 26, bed - 12 - k * 4 + flick], fill=("#2c5222", "#3e6a2c")[k % 2])
        self._bubbles(d, t, (70, 200, 330), drift=60)
        self._snow(d, t, 40, ("#7aa0a4", "#c8dcdc"), speed=0.3)

    def _deep(self, d, t, img):
        W, H, bed = self.g.w, self.g.h, self.bed
        for side in (0, 1):  # rock walls
            for y in range(H):
                w = self.walls[side][y]
                x0, x1 = (0, w) if side == 0 else (W - w, W)
                d.line([x0, y, x1, y], fill="#060a10")
                d.point((w if side == 0 else W - w, y), fill="#1a2838")
        for x, y, col, ph in self.life:  # glowing life pulsing on the walls
            p = 0.5 + 0.5 * math.sin(TAU * (t + ph))
            if p > 0.25:
                d.point((x, y), fill=col)
                if p > 0.8:
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        d.point((x + dx, y + dy), fill=col[:1] + "".join(ch for ch in col[1:]))
        for x, ph in self.worms:  # glowing tube worms on the bed
            p = 0.5 + 0.5 * math.sin(TAU * (t * 2 + ph))
            d.line([x, bed + 2, x, bed - 4], fill="#2a2030")
            d.point((x, bed - 5), fill="#ff7ab0" if p > 0.5 else "#a04070")
        # a jellyfish drifting up, pulsing, its own soft light
        jx, jy = 300 + 10 * math.sin(TAU * t), 70 - 8 * math.sin(TAU * t)
        r = 6 + 1.2 * math.sin(TAU * t * 2)
        glow = Image.new("RGBA", img.size)
        gd = ImageDraw.Draw(glow)
        for rr in range(26, 4, -2):
            a = int(10 + 40 * (1 - rr / 26) ** 2)
            gd.ellipse([jx - rr, jy - rr, jx + rr, jy + rr], fill=(120, 200, 255, a))
        img.alpha_composite(glow)
        d = ImageDraw.Draw(img)
        d.chord([jx - r, jy - r * 0.7, jx + r, jy + r * 0.7], 180, 360, fill="#8ad0f0")
        d.line([jx - r + 1, jy, jx + r - 1, jy], fill="#c8f0ff")
        for k in range(4):
            tx = jx - r + 2 + k * (2 * r - 4) / 3
            d.line([tx, jy + 1, tx + 1.5 * math.sin(TAU * t * 2 + k), jy + 9 + k % 2 * 3], fill="#5aa0c8")
        self._snow(d, t, 90, ("#3a4a5c", "#8aa0b4"))


def flat(img, bg=(18, 16, 14, 255)):
    b = Image.new("RGBA", img.size, bg)
    b.alpha_composite(img.convert("RGBA"))
    return b.convert("RGB")


def main():
    W, H = 432, 150
    names = (("coast", "coast"), ("lake", "lake"), ("river", "river"), ("deep", "spot_anglerfish"))
    pad = 8
    cmp = Image.new("RGB", (W * 4 + pad * 3, (H * 2 + pad) * 4 + pad), (13, 11, 9))
    html = ['<!DOCTYPE html><html><head><meta charset="utf-8"><title>Fishing spots - living light</title><style>'
            'body{background:#0d0b09;color:#d8c8a8;font-family:sans-serif;margin:16px}'
            'img{image-rendering:pixelated;display:block;margin:6px 0 22px;max-width:100%}</style></head><body>']
    for row, (kind, still) in enumerate(names):
        s = Spot(kind)
        frames = [flat(s.frame(i / N)) for i in range(N)]
        big = [f.resize((W * 2, H * 2), Image.NEAREST) for f in frames]
        gif = os.path.join(OUT, kind + ".gif")
        big[0].save(gif, save_all=True, append_images=big[1:], duration=1000 // FPS, loop=0, disposal=1)
        cur = flat(Image.open(os.path.join(ROOT, "Assets", "Resources", "Art", "Underwater", still + ".png")))
        y = pad + row * (H * 2 + pad)
        cmp.paste(cur.resize((W * 2, H * 2), Image.NEAREST), (pad, y))
        cmp.paste(big[10], (pad * 2 + W * 2, y))
        html.append('<h3>%s</h3><img src="data:image/gif;base64,%s">'
                    % (kind, base64.b64encode(open(gif, "rb").read()).decode()))
    cmp.save(os.path.join(OUT, "0-current-vs-living.png"))
    html.append("</body></html>")
    with open(os.path.join(OUT, "preview.html"), "w") as f:
        f.write("".join(html))


if __name__ == "__main__":
    main()
