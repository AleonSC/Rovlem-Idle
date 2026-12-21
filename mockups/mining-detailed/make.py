"""Mockup: Mining's backdrop (the mine tunnel, art/backdrop_gathering.py "mining") in the "living light" style of the
Woodcutting, Foraging and Fishing loops, as a 4 s loop.

Same tunnel: rough rock with ore veins, three lanterns on hooks, cart rails. Now:
- Light: each lantern throws its own warm pool across the rock and the rails, flickering on its own beat and swaying a
  little on its hook; the rock is lit per pixel and ordered-dithered per channel, so the ore keeps its colour.
- Timber props and a roof beam frame the tunnel, lit on the side facing the nearest lantern.
- Moving: ore glints where the light catches it; smoke curls from the lantern tops; dust drifts in the lamplight; water
  drips from the roof into a puddle that ripples and holds the lanterns' reflection; a faint draught of haze along the
  floor.
The ore cart still rolls past as today (BackdropFx "cart"; not drawn here).

Drawn with the art check's exact maths (dsin) so it can be built as is. Run: python3 mockups/mining-detailed/make.py
"""

import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))
from art.backdrop_styles import dsin  # noqa: E402
from art.core import hexc  # noqa: E402
from art.living_backdrops import _Grid, _rgb  # noqa: E402

N, FPS = 48, 12
TAU = math.tau
OUT = os.path.dirname(os.path.abspath(__file__))


class _Mine:
    def __init__(self, w, h):
        g = self.g = _Grid(w, h)
        wide = w > h
        self.rail = h - 12                          # the top of the track bed
        rng = random.Random("mining-living-%dx%d" % (w, h))
        ly = self.rail - 40 if wide else self.rail - 70
        self.lamps = ([(w * x // 240, ly, ph) for x, ph in ((40, 0.0), (120, 0.37), (200, 0.71))] if wide
                      else [(w // 2, ly, 0.0), (w // 4, ly - 90, 0.5)])
        self.props = ([w * x // 240 for x in (2, 80, 160, 238)] if wide else [6, w - 8])
        self.puddle = (w * 0.58 if wide else w * 0.62, self.rail - 1, 14 if wide else 10)
        self.drip_x = int(self.puddle[0]) + 2
        # the rock's own colour (albedo), drawn once: chips of stone, ore veins, timbers, the track
        alb = Image.new("RGB", (w, h), hexc("#4a4038")[:3])
        d = ImageDraw.Draw(alb)
        for _ in range(w * h // 60):
            x, y, r = rng.randint(-6, w), rng.randint(-6, h), rng.randint(3, 9)
            c = rng.choice(["#4a4038", "#5a4e44", "#3c342e", "#685a4c", "#342c26"])
            d.polygon([(x, y), (x + r, y - rng.randint(0, 3)), (x + r + 2, y + r), (x + 1, y + r + 1)], fill=c)
        self.glints = []
        for col, glint in (("#c8743e", "#ffc890"), ("#a8b4ba", "#ffffff"), ("#9a6a50", "#f0b090"),
                           ("#3a3a3a", None), ("#c8a040", "#fff0a0")):
            for _ in range(max(1, 2 * w // 240)):
                x, y = rng.randint(10, w - 30), rng.randint(14, self.rail - 30)
                for _ in range(rng.randint(6, 11)):
                    x += rng.randint(1, 4)
                    y += rng.randint(-2, 2)
                    d.rectangle([x, y, x + rng.randint(1, 2), y + 1], fill=col)
                    if glint and rng.random() < 0.3:
                        self.glints.append((x, y, glint, rng.uniform(0, 1)))
        beam = 22 if wide else 26
        d.rectangle([0, beam - 7, w, beam], fill="#5a3e24")                    # roof beam
        d.line([0, beam, w, beam], fill="#2a1c10")
        for x in range(0, w, 23):
            d.line([x, beam - 6, x, beam - 1], fill="#4a321c")
        for x in self.props:                                                 # timber props
            d.rectangle([x - 3, beam, x + 3, self.rail], fill="#5a3e24")
            d.line([x - 3, beam, x - 3, self.rail], fill="#3a2614")
            d.polygon([(x - 3, beam), (x - 12, beam), (x - 3, beam + 9)], fill="#4a321c")  # braces
            d.polygon([(x + 3, beam), (x + 12, beam), (x + 3, beam + 9)], fill="#4a321c")
        d.rectangle([0, self.rail, w, h], fill="#241c16")                   # track bed, sleepers, rails
        for x in range(2, w, 9):
            d.rectangle([x, self.rail + 1, x + 4, h], fill="#5a3e24")
        for y in (self.rail + 3, self.rail + 9):
            d.line([0, y, w, y], fill="#9a9088")
        self.alb = np.asarray(alb).astype(np.float64)
        self.beam = beam

    def lamp(self, i, t):
        """Lamp i's position (swaying) and brightness (flickering) at t."""
        x, y, ph = self.lamps[i]
        sway = 1.2 * math.sin(TAU * (t + ph))
        f = 1 + 0.07 * math.sin(TAU * (t * 3 + ph)) + 0.05 * math.sin(TAU * (t * 7 + ph * 3)) \
            + (0.12 if math.sin(TAU * (t * 5 + ph * 2)) > 0.93 else 0)
        return x + sway, y, f

    def frame(self, t):
        g, W, H = self.g, self.g.w, self.g.h
        light = np.zeros((H, W)) + 0.3                                      # the tunnel's own dim light
        for i in range(len(self.lamps)):
            x, y, f = self.lamp(i, t)
            r2 = (g.xx - x) ** 2 + ((g.yy - y - 6) * 1.4) ** 2
            light += f * 1.1 / (1 + r2 / 1000)
        light = np.clip(light, 0, 1.7)
        warm = np.stack([0.3 + (light - 0.3) * 1.25, 0.3 + (light - 0.3) * 0.95, 0.36 + (light - 0.3) * 0.6], -1)
        rgb = self.alb * warm
        # haze drifting along the floor, caught by the light
        haze = np.clip(dsin(g.xx * 0.035 - TAU * t + dsin(g.xx * 0.013) * 2) * 0.5 + 0.5, 0, 1)
        band = np.clip(1 - ((g.yy - (self.rail - 8)) / 10) ** 2, 0, 1)
        rgb += (haze * band * light * 40)[..., None] * np.array([1.0, 0.8, 0.6])
        # the puddle: dark water holding the lamps' reflection, rippling where the drip lands
        px, py, pr = self.puddle
        inside = ((g.xx - px) / pr) ** 2 + ((g.yy - py) / 2.2) ** 2 < 1
        drop = (t * 2) % 1
        ring = np.abs(np.sqrt(((g.xx - px) / 2.2) ** 2 + ((g.yy - py) * 2.2) ** 2) - drop * pr * 0.45)
        ripple = np.clip(1 - ring, 0, 1) * (1 - drop)
        water = _rgb("#1a1a22") + light[..., None] * _rgb("#a06a30") * 0.6 + ripple[..., None] * 120
        rgb = np.where(inside[..., None], water, rgb)
        # per-channel dither: 10 levels a channel keeps the ore's colour and the lamplight's warmth
        x = np.clip(rgb, 0, 255) / 255 * 15 + g.dither
        img = Image.fromarray((np.clip(np.floor(x + 0.5), 0, 15) * 255 / 15).astype(np.uint8), "RGB").convert("RGBA")
        self._details(ImageDraw.Draw(img), t, light)
        return img

    def _details(self, d, t, light):
        W, H = self.g.w, self.g.h
        for x, y, col, ph in self.glints:                                    # ore glinting where the light is
            if light[y, x] > 0.6 and (t * 2 + ph) % 1 < 0.18:
                d.point((x, y), fill=col)
                if light[y, x] > 1.0:
                    d.point((x - 1, y), fill=col)
                    d.point((x + 1, y), fill=col)
                    d.point((x, y - 1), fill=col)
                    d.point((x, y + 1), fill=col)
        for i in range(len(self.lamps)):                                     # the lanterns, swinging on their hooks
            hx, hy, _ = self.lamps[i]
            x, y, f = self.lamp(i, t)
            x = int(round(x))
            d.line([hx - 3, hy, hx, hy], fill="#1e1a18")
            d.line([hx, hy, x, hy + 2], fill="#1e1a18")
            d.line([x - 2, hy + 2, x + 2, hy + 2], fill="#1e1a18")
            d.rectangle([x - 2, hy + 3, x + 2, hy + 9], fill="#e8963a")
            d.rectangle([x - 1, hy + 4, x + 1, hy + 8], fill="#ffc45a")
            d.line([x, hy + 5 - (1 if f > 1.1 else 0), x, hy + 8], fill="#fff0b0")
            d.line([x - 2, hy + 3, x - 2, hy + 9], fill="#1e1a18")
            d.line([x + 2, hy + 3, x + 2, hy + 9], fill="#1e1a18")
            d.line([x - 2, hy + 10, x + 2, hy + 10], fill="#1e1a18")
            sr = random.Random(30 + i)                                       # smoke curling up from its top
            for j in range(6):
                p = (t + j / 6 + sr.uniform(0, 0.1)) % 1
                sy = hy + 1 - p * 26
                sx = x + 2.5 * math.sin(TAU * (p * 1.5 + t) + j)
                if sy > self.beam + 1:
                    d.point((sx, sy), fill="#6a5a4a" if p < 0.5 else "#4a4038")
        r = random.Random(17)                                                # dust in the lamplight
        for _ in range(int(60 * W * H / (432 * 150))):
            x0, y0, sp = r.uniform(0, W), r.uniform(self.beam, self.rail), r.choice([1, 2])
            y = self.beam + (y0 - self.beam + sp * 12 * t) % (self.rail - self.beam)
            x = (x0 + 5 * math.sin(TAU * t * sp + y0)) % W
            l = light[int(y), int(x)]
            if l > 0.65 and 0.5 + 0.5 * math.sin(TAU * (t * 3 + y0)) > 0.4:
                d.point((x, y), fill="#ffe0a0" if l > 1.0 else "#c8985a")
        px, py, pr = self.puddle                                             # the drip, falling twice a loop
        p = (t * 2) % 1
        top = self.beam + 1
        if p < 0.5:
            y = top + (py - top) * (p / 0.5) ** 2
            d.point((self.drip_x, y), fill="#c8d8e0")
            d.point((self.drip_x, y - 1), fill="#6a8090")
        else:
            d.point((self.drip_x, top + 1), fill="#8aa0b0")                  # the next one swelling
            if p < 0.6:
                d.point((self.drip_x - 1, py - 2), fill="#c8d8e0")
                d.point((self.drip_x + 1, py - 2), fill="#c8d8e0")


def frames(tall=False):
    w, h = (144, 256) if tall else (432, 150)
    s = _Mine(w, h)
    return [s.g.feather(s.frame(i / N)) for i in range(N)]


def flat(img, bg=(18, 16, 14, 255)):
    b = Image.new("RGBA", img.size, bg)
    b.alpha_composite(img.convert("RGBA"))
    return b.convert("RGB")


def main():
    wide = [flat(f) for f in frames()]
    big = [f.resize((f.width * 2, f.height * 2), Image.NEAREST) for f in wide]
    big[0].save(os.path.join(OUT, "mining.gif"), save_all=True, append_images=big[1:],
                duration=1000 // FPS, loop=0, disposal=1)
    wide[10].resize((432 * 3, 150 * 3), Image.NEAREST).save(os.path.join(OUT, "mining-closeup.png"))
    tall = [flat(f) for f in frames(True)]
    tb = [f.resize((288, 512), Image.NEAREST) for f in tall]
    tb[0].save(os.path.join(OUT, "mining-portrait.gif"), save_all=True, append_images=tb[1:],
               duration=1000 // FPS, loop=0, disposal=1)
    cur = flat(Image.open(os.path.join(ROOT, "Assets", "Resources", "Art", "Backdrops", "mining.png")))
    pad = 8
    cmp = Image.new("RGB", (864 + 2 * pad, 600 + 3 * pad), (13, 11, 9))
    cmp.paste(cur.resize((864, 300), Image.NEAREST), (pad, pad))
    cmp.paste(big[10], (pad, 2 * pad + 300))
    cmp.save(os.path.join(OUT, "0-current-vs-detailed.png"))


if __name__ == "__main__":
    main()
