""""Living light" backdrops (Settings → Living light backdrops; mockups/woodcutting-detailed, mockups/foraging-detailed):
a skill's base scene redrawn so the whole of it is lit and moving, as one 4 s loop. Light and fog are summed in colour
and ordered-dithered (Woodcutting onto a forest palette, the others per channel),
the light comes from a source you can point to, and something always moves.

- woodcutting: a pine forest (no round trees, no foreground trunks: the owner's call). Hazy far pines and fog behind,
  mid pines with lit edges, light shafts that breathe with dust drifting in them, a gust that leans the pine tops and
  grass as it rolls across, falling leaves, fireflies, a bird over the canopy, ferns in the corners, mushrooms and a
  mossy floor.
- foraging: the forager's tent redrawn as plainly as Arcana's sanctum (living_tent.py; mockups/forage-tent-fancy): sunset
  through the open flap, a swinging lantern, a few baskets of finds, herbs drying, shelves, glowcaps, a robin.
- fishing: the open water you see while you aren't fishing (underwater.py "empty"; mockups/fishing-detailed): the
  surface rippling and glinting, sun shafts swaying, a caustic net on the bed and the upper water, bubbles rising,
  marine snow, a far shoal milling round, seagrass swaying, silt stirring. Each spot's own water fades in over it.
- mining: the mine tunnel (mockups/mining-detailed): each lantern's own warm pool, flickering and swaying on its hook,
  timber props and a roof beam, ore glinting in the light, smoke from the lanterns, dust, a drip into a rippling
  puddle, haze along the floor. The ore cart still rolls past (fx(): BackdropFx's cart, in front of the loop).
- fletching: the bowyer's workshop redrawn in full (living_workshop.py; mockups/fletching-detailed): sun through the
  window, a brazier under the glue pot, a swinging lantern, feathers drying on a line, dust in the light.
- thieving: the alley at night (living_thieving.py; mockups/thieving-living): moonlight, a flickering lantern, lit
  windows coming and going, laundry swaying, a creaking sign, a cat on the wall. Each job's place has its own loop.

- arcana: the sanctum redrawn in full (living_arcana.py; mockups/arcana-living): a rose window's pillar of light on a
  turning rune circle, an orrery floating over it, stained-glass moonlight, books, potions, a crystal, violet fire.

Each is drawn wide (432x150) and tall for portrait (144x256). backdrops.py writes the frames as BackdropFx loops
("<skill>_living", "<skill>_living_portrait") and the cards' blurs (Art/LivingBackdrops); the still scenes stay as
they are. Drawn with only + - * / sqrt floor on numpy (backdrop_styles' dsin and friends), so the art check matches
on any CPU. Needs numpy.
"""

import math
import random

import numpy as np
from PIL import Image, ImageDraw

from . import living_arcana
from . import living_herblore
from . import living_smithing
from . import living_tent
from . import living_thieving
from . import living_workshop
from .backdrop_styles import BAYER, dsin
from .core import hexc

N, FPS = 48, 12
TAU = math.tau
WIDE, TALL = (432, 150), (144, 256)
SKILLS = ("woodcutting", "foraging", "fishing", "mining", "fletching", "thieving", "arcana", "herblore", "smithing")


def _rgb(c):
    return np.array(hexc(c)[:3], np.float64)


class _Grid:
    """The canvas size and its per-pixel coordinate and dither grids."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.yy, self.xx = np.mgrid[0:h, 0:w].astype(np.float64)
        self.dither = np.tile(BAYER - 0.5, (h // 4 + 1, w // 4 + 1))[:h, :w][..., None]

    def feather(self, img):
        """Edges fade out (alpha), as backdrop_kit.finish (18 px)."""
        e = np.clip(np.minimum(np.minimum(self.xx, self.yy), np.minimum(self.w - 1 - self.xx, self.h - 1 - self.yy)) / 18, 0, 1)
        e = e * e * (3 - 2 * e)
        out = img.convert("RGBA")
        out.putalpha(Image.fromarray((e * 255).astype(np.uint8), "L"))
        return out


# ---------------------------------------------------------------------------------------------------------- mining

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
            q = p / 0.5
            y = top + (py - top) * q * q
            d.point((self.drip_x, y), fill="#c8d8e0")
            d.point((self.drip_x, y - 1), fill="#6a8090")
        else:
            d.point((self.drip_x, top + 1), fill="#8aa0b0")                  # the next one swelling
            if p < 0.6:
                d.point((self.drip_x - 1, py - 2), fill="#c8d8e0")
                d.point((self.drip_x + 1, py - 2), fill="#c8d8e0")

    def fx(self):
        """BackdropFx extras: the ore cart on the rails, warmed by the lanterns."""
        return {"cart_bottom": self.rail + 5, "lamps": [(int(x), int(y)) for x, y, _ in self.lamps]}


# ---------------------------------------------------------------------------------------------------------- fishing

WATER = np.array([_rgb(c) for c in [
    "#0c1a26", "#102230", "#13283a", "#183246", "#1e3c52", "#24465e", "#2c526a", "#345e78", "#3a6886", "#467894",
    "#5a8ca6", "#74a2b8", "#94bccc", "#bcd8e0", "#e4f2f4",     # deep to the sunlit surface
    "#2a2e30", "#3a4042", "#4c5250", "#646a62", "#7e8274",     # silt and stone
    "#1e3a2e", "#2a4e3a", "#3a6448", "#4e7a56",                # weed
]])


class _Water:
    def __init__(self, w, h):
        g = self.g = _Grid(w, h)
        wide = w > h
        self.bed = h - (16 if wide else 24)
        rng = random.Random("fishing-living-%dx%d" % (w, h))
        self.shafts = ([(40, 30, 0.0), (128, 22, 0.35), (214, 34, 0.6), (300, 24, 0.15), (380, 28, 0.8)] if wide
                       else [(10, 22, 0.0), (62, 26, 0.4), (110, 20, 0.7)])
        self.slant = 0.32 if wide else 0.16
        self.rocks = [(rng.randint(30, w - 30), rng.randint(6, 12), rng.randint(4, 7)) for _ in range(max(2, 5 * w // 432))]
        self.weed = [(rng.randint(6, w - 6), rng.randint(10, 30), rng.uniform(0, TAU), rng.choice([0, 1]))
                     for _ in range(max(6, 22 * w // 432))]
        self.vents = [rng.randint(20, w - 20) for _ in range(max(2, 4 * w // 432))]
        self.shoal = (w * (0.3 if wide else 0.5), h * (0.42 if wide else 0.38), 26 if wide else 18)
        bx = g.xx
        self.bedline = self.bed + 2 * dsin(bx * 0.031) + 1.2 * dsin(bx * 0.083 + 1.1)

    def frame(self, t):
        g, W, H = self.g, self.g.w, self.g.h
        k = (g.yy / (H - 1))[..., None]
        rgb = _rgb("#3e6a86") * (1 - k) + _rgb("#13283a") * k
        # the sun's glow under the surface, swaying
        sx = W * 0.62 + W * 0.03 * math.sin(TAU * t)
        glow = np.clip(1 - np.sqrt((g.xx - sx) ** 2 * 0.25 + g.yy ** 2 * 3) / (W * 0.4), 0, 1)
        rgb += (glow * glow)[..., None] * _rgb("#74a2b8") * 0.7
        # caustics: two crossing wave fields, bright where they meet; strong at the surface, fading with depth
        a = dsin(g.xx * 0.23 + dsin(g.yy * 0.19 + TAU * t) * 1.8 + TAU * t)
        b = dsin(g.xx * 0.17 - g.yy * 0.21 + dsin(g.xx * 0.13 - TAU * t) * 1.5 - TAU * t * 2)
        net = np.clip(1 - np.abs(a + b) * 1.6, 0, 1)
        net = net * net
        rgb += (net * np.clip(1 - g.yy / (H * 0.35), 0, 1) * 0.22)[..., None] * _rgb("#94bccc")
        # shafts of light slanting down from the surface: they sway and breathe
        shafts = np.zeros((H, W))
        for x0, sw, ph in self.shafts:
            xc = x0 + 6 * math.sin(TAU * (t + ph)) + g.yy * self.slant
            s = np.sqrt(np.clip(1 - np.abs(g.xx - xc - sw / 2) / (sw / 2), 0, 1))
            shafts += s * (0.24 + 0.10 * math.sin(TAU * (t * 2 + ph))) * np.clip(1.1 - g.yy / H, 0, 1)
        rgb += shafts[..., None] * _rgb("#bcd8e0") * 0.8
        # the surface: a rippling bright line with glints, darker water just under it
        sy = 2.5 + 1.2 * dsin(g.xx * 0.06 - TAU * t * 2) + 0.6 * dsin(g.xx * 0.17 + TAU * t * 3)
        surf = np.clip(1 - np.abs(g.yy - sy) / 1.3, 0, 1)
        rgb = rgb * (1 - surf[..., None]) + _rgb("#bcd8e0") * surf[..., None]
        glint = (np.clip(dsin(g.xx * 0.21 - TAU * t * 3) + dsin(g.xx * 0.13 + TAU * t * 2) - 1.2, 0, 1)
                 * np.clip(1 - np.abs(g.yy - sy - 2) / 1.2, 0, 1))
        rgb += (glint * 1.6)[..., None] * _rgb("#e4f2f4")
        rgb = np.where((g.yy < sy - 1)[..., None], _rgb("#94bccc"), rgb)
        # the bed: silt with a caustic net playing over it
        on_bed = g.yy >= self.bedline
        kb = np.clip((g.yy - self.bedline) / 12, 0, 1)[..., None]
        bed = _rgb("#3a4042") * (1 - kb) + _rgb("#2a2e30") * kb
        ripple = np.clip(dsin(g.xx * 0.4 + dsin(g.xx * 0.05) * 2) - 0.6, 0, 1)[..., None]
        bed = bed + ripple * 18 + (net * 0.7 + shafts * 0.6)[..., None] * _rgb("#94bccc") * 0.6
        rgb = np.where(on_bed[..., None], bed, rgb)
        lip = (on_bed & (g.yy < self.bedline + 1)).astype(np.float64)[..., None]
        rgb = rgb * (1 - lip) + (_rgb("#646a62") + net[..., None] * 80) * lip
        # ordered dither onto the palette
        x = np.clip(rgb, 0, 255) + g.dither * 14
        dist = ((x[..., None, :] - WATER[None, None]) ** 2).sum(-1)
        img = Image.fromarray(WATER[dist.argmin(-1)].astype(np.uint8), "RGB").convert("RGBA")
        self._details(ImageDraw.Draw(img), t)
        return img

    def _details(self, d, t):
        W, H, bed = self.g.w, self.g.h, self.bed
        # a far shoal milling round in the haze
        cx, cy, r = self.shoal
        sr = random.Random(3)
        for i in range(34):
            a0, rr, sp = sr.uniform(0, TAU), r * sr.uniform(0.4, 1.0), sr.choice([1, 1, 2])
            a = a0 + TAU * t * sp
            x, y = cx + math.cos(a) * rr * 1.8, cy + math.sin(a) * rr * 0.5
            facing = -math.sin(a) * sp > 0
            col = "#24465e" if math.sin(a) > 0 else "#1e3c52"
            d.point((x, y), fill=col)
            d.point((x - 1 if facing else x + 1, y), fill=col)
            if (int(t * N) + i) % 9 == 0:
                d.point((x, y - 1), fill="#467894")  # a flank catching the light
        # rocks on the bed, lit from above
        for x, w, h in self.rocks:
            d.ellipse([x - w, bed - h + 2, x + w, bed + 4], fill="#2a2e30")
            d.arc([x - w, bed - h + 2, x + w, bed + 4], 200, 340, fill="#646a62")
            d.point((x - w // 3, bed - h + 3), fill="#7e8274")
        # seagrass and weed swaying with the swell
        for x, hgt, ph, kind in self.weed:
            for s in range(hgt):
                q = s / hgt
                sway = q * math.sqrt(q) * (2.6 * math.sin(TAU * t + ph + s * 0.12) + 1.2)
                col = ("#2a4e3a", "#3a6448")[(s // 3) % 2] if kind else ("#1e3a2e", "#2a4e3a")[(s // 4) % 2]
                d.point((x + sway, bed + 1 - s), fill=col)
                if kind and s % 5 == 4:
                    d.point((x + sway + 1, bed - s), fill="#4e7a56")
        # bubbles rising from the bed in wobbling strings, wider as they climb
        br = random.Random(9)
        for vx in self.vents:
            for j in range(7):
                ph, sp = br.uniform(0, 1), br.choice([1, 2])
                y = bed - ((t * sp + ph) % 1) * (bed - 4)
                x = vx + 2 * math.sin(TAU * (t * 3 + ph) + y * 0.1)
                if y < bed * 0.4:
                    d.ellipse([x - 1, y - 1, x + 1, y + 1], outline="#94bccc")
                    d.point((x - 1, y - 1), fill="#e4f2f4")
                else:
                    d.point((x, y), fill="#bcd8e0")
        # marine snow drifting down and across
        mr = random.Random(21)
        for _ in range(int(70 * W * H / (432 * 150))):
            x0, y0, sp = mr.uniform(0, W), mr.uniform(0, bed), mr.choice([1, 1, 2])
            y = (y0 + sp * bed * t * 0.5) % bed
            x = (x0 + 6 * math.sin(TAU * t + y0)) % W
            tw = 0.5 + 0.5 * math.sin(TAU * (t * 2 + y0))
            if tw > 0.35:
                d.point((x, y), fill="#74a2b8" if tw > 0.8 else "#467894")
        # silt stirring at the foot of the rocks
        for x, w, h in self.rocks:
            for j in range(3):
                p = (t * 2 + j / 3) % 1
                d.point((x + w + 2 + p * 6, bed + 1 - p * 4), fill="#4c5250" if p < 0.6 else "#3a4042")


# ---------------------------------------------------------------------------------------------------------- woodcutting

FOREST = np.array([_rgb(c) for c in [
    "#0c120c", "#121c12", "#18261a", "#1e3020", "#263c28", "#2e4a30", "#38583a", "#446a44", "#527c4c", "#64904e",
    "#7ca458", "#9cbc68", "#c4d488", "#e8eab4",            # greens up to sunlit
    "#3e5a48", "#4e6c58", "#62806a", "#7a9680",             # fog
    "#1a120c", "#2a1c12", "#3c2a1a", "#523a22", "#6a4c2c",  # bark and earth
]])


def _pine(d, x, base, h, lean=0.0):
    """Four stacked tiers; lean shifts the upper tiers sideways (sway)."""
    w = h // 3
    for i in range(4):
        y0 = base - h + i * h // 5
        ww = w * (i + 2) // 5
        dx = lean * (3 - i) / 3
        d.polygon([(x + dx, y0), (x + dx - ww, y0 + h // 3), (x + dx + ww, y0 + h // 3)], fill=255)
    d.rectangle([x - 1, base - h // 5, x + 1, base], fill=255)


class _Forest:
    def __init__(self, w, h):
        g = self.g = _Grid(w, h)
        wide = w > h
        self.gy = h - 22                       # the forest floor's edge
        hs = h / 150                           # trees grow with the canvas's height
        rng = random.Random("woodcutting-living-%dx%d" % (w, h))
        self.far = [(rng.randint(-10, w + 10), self.gy - int(rng.randint(44, 58) * hs), int(rng.randint(40, 62) * hs))
                    for _ in range(max(10, 34 * w // 432))]
        n = max(6, 16 * w // 432)
        self.mid = [(i * w // (n - 1) + rng.randint(-10, 10), self.gy - rng.randint(10, 16), int(rng.randint(62, 92) * hs),
                     rng.uniform(0, TAU)) for i in range(n)]
        self.shafts = ([(60, 26, 0.0), (150, 20, 0.3), (232, 30, 0.55), (318, 22, 0.15), (392, 18, 0.75)] if wide
                       else [(14, 16, 0.0), (64, 20, 0.3), (108, 16, 0.55)])
        self.slant = 0.28 if wide else 0.14
        self.mushrooms = [rng.randint(20, w - 20) for _ in range(max(3, 9 * w // 432))]
        self.grass = [(x, rng.randint(2, 5), rng.choice(["#446a44", "#527c4c", "#64904e"])) for x in range(4, w - 4, 3)]
        self.fog_y = self.gy - (36 if wide else 70)
        self.fly_top = self.gy - (58 if wide else 110)
        self.sun = (w * 0.69, -10, max(w, h) * 0.53)
        self.ground = None

    def gust(self, x, t):
        """A wave of wind rolling left to right twice a loop: 0 calm .. 1 full lean."""
        s = math.sin(x * 0.012 - TAU * t * 2)
        return s * s if s > 0 else 0.0

    def _mask(self, fn):
        img = Image.new("L", (self.g.w, self.g.h), 0)
        fn(ImageDraw.Draw(img))
        return np.asarray(img).astype(np.float64)[..., None] / 255

    def frame(self, t):
        g, W, H, gy = self.g, self.g.w, self.g.h, self.gy
        k = (g.yy / (H - 1))[..., None]
        rgb = _rgb("#18261a") * (1 - k) + _rgb("#2e4a30") * k
        sx, sy, sr = self.sun
        sun = np.clip(1 - np.sqrt((g.xx - sx) ** 2 + (g.yy - sy) ** 2 * 2.5) / sr, 0, 1)
        rgb += (sun * sun)[..., None] * _rgb("#7ca458") * (0.55 + 0.05 * math.sin(TAU * t))

        def over(base, m, col, a=1.0):
            return base * (1 - m * a) + _rgb(col) * m * a

        far = self._mask(lambda d: [_pine(d, x, b, h) for x, b, h in self.far])
        rgb = over(rgb, far, "#2e4a40")
        rgb = over(rgb, far * (g.yy[..., None] < gy * 0.47), "#38583a", 0.4)  # their lit tips
        fog = np.clip(dsin(g.xx * 0.03 + dsin(g.xx * 0.011 + 1.3) * 2 - TAU * t) * 0.5 + 0.5, 0, 1)
        band = np.clip(1 - ((g.yy - self.fog_y) / 24) ** 2, 0, 1) ** 2
        rgb = over(rgb, (fog * band * 0.55)[..., None], "#62806a")
        for x, base, h, ph in self.mid:
            lean = 1.2 * math.sin(TAU * t + ph) + 2.5 * self.gust(x, t)
            body = self._mask(lambda d: _pine(d, x, base, h, lean))
            rgb = over(rgb, body, "#1e3020")
            rgb = over(rgb, body * (g.xx[..., None] > x + 1), "#2e4a30", 0.6)
            edge = body * (1 - self._mask(lambda d: _pine(d, x - 1, base, h, lean)))
            rgb = over(rgb, edge, "#527c4c")
        shafts = np.zeros((H, W))
        for x0, sw, ph in self.shafts:
            a = np.sqrt(np.clip(1 - np.abs(g.xx - (x0 + g.yy * self.slant) - sw / 2) / (sw / 2), 0, 1))
            shafts += a * (0.22 + 0.10 * math.sin(TAU * (t + ph))) * np.clip(1.15 - g.yy / H * 0.7, 0, 1)
        rgb += shafts[..., None] * _rgb("#c4d488") * 0.9
        kg = np.clip((g.yy - gy) / (H - 1 - gy), 0, 1)[..., None]
        floor = _rgb("#2a3a20") * (1 - kg) + _rgb("#1a120c") * kg + shafts[..., None] * 60
        rgb = np.where((g.yy >= gy)[..., None], floor, rgb)
        rgb = over(rgb, ((g.yy >= gy - 1) & (g.yy < gy + 1))[..., None].astype(np.float64), "#38583a")
        x = np.clip(rgb, 0, 255) + g.dither * 12
        dist = ((x[..., None, :] - FOREST[None, None]) ** 2).sum(-1)
        img = Image.fromarray(FOREST[dist.argmin(-1)].astype(np.uint8), "RGB").convert("RGBA")
        d = ImageDraw.Draw(img)
        self._details(d, t)
        return img

    def _details(self, d, t):
        W, H, gy = self.g.w, self.g.h, self.gy
        gr = random.Random(5)
        for _ in range(90 * W // 432):  # moss, pebbles and roots on the floor
            x, y = gr.randint(4, W - 4), gr.randint(gy + 3, H - 4)
            k = gr.random()
            if k < 0.5:
                d.point((x, y), fill="#2e4a30")
                d.point((x + 1, y), fill="#38583a")
            elif k < 0.8:
                d.rectangle([x, y, x + 1, y], fill="#523a22")
                d.point((x, y - 1), fill="#6a4c2c")
            else:
                d.line([x, y, x + gr.randint(4, 9), y + gr.randint(-1, 1)], fill="#2a1c12")
        for x, h, c in self.grass:  # grass leans as the gust passes
            tip = x + 1.5 * self.gust(x, t) + 0.5 * math.sin(TAU * t * 2 + x)
            d.line([x, gy, tip, gy - h], fill=c)
        for x in self.mushrooms:
            d.line([x, gy - 1, x, gy + 2], fill="#e8dcc0")
            d.rectangle([x - 2, gy - 3, x + 2, gy - 2], fill="#c83a2a")
            d.point((x - 1, gy - 3), fill="#ffffff")
        for fx, sgn in ((8, 1), (W - 8, -1)):  # ferns in the corners
            for k in range(5):
                a = -math.pi / 2 + sgn * (0.25 + k * 0.28) + 0.06 * math.sin(TAU * t * 2 + k)
                for s in range(0, 26 - k * 2):
                    x, y = fx + math.cos(a) * s, H + math.sin(a) * s
                    d.point((x, y), fill="#264a28")
                    if s % 3 == 0:
                        d.point((x + sgn, y - 1), fill="#38583a")
        r = random.Random(7)
        for x0, sw, ph in self.shafts:  # dust drifting down the shafts
            for _ in range(9):
                y0, dx, sp = r.uniform(0, gy), r.uniform(0, sw), r.choice([1, 2])
                y = (y0 + sp * gy * t) % gy
                x = x0 + y * self.slant + dx + 2 * math.sin(TAU * t * sp + y0)
                tw = 0.5 + 0.5 * math.sin(TAU * (t * 3 + y0))
                if tw > 0.3:
                    d.point((x, y), fill="#e8eab4" if tw > 0.8 else "#c4d488")
        r = random.Random(11)
        for _ in range(max(5, 14 * W // 432)):  # leaves falling and tumbling
            x0, y0, sp = r.uniform(30, W - 30), r.uniform(0, gy), r.choice([1, 1, 2])
            col = r.choice(["#c4a040", "#9cbc68", "#d88a3a"])
            y = (y0 + sp * (gy + 12) * t) % (gy + 12) - 6
            x = x0 + 10 * math.sin(TAU * t * 2 * sp + x0) + 4 * self.gust(x0, t)
            if y > gy - 1:
                continue
            flip = math.sin(TAU * (t * 4 * sp) + x0) > 0
            d.point((x, y), fill=col)
            d.point((x + 1, y) if flip else (x, y + 1), fill=col)
        r = random.Random(13)
        for _ in range(max(8, 22 * W // 432)):  # fireflies wander and blink
            cx, cy = r.uniform(40 if W > 200 else 20, W - (40 if W > 200 else 20)), r.uniform(self.fly_top, gy - 4)
            rx, ry, ph, laps = r.uniform(3, 9), r.uniform(2, 5), r.uniform(0, 1), r.choice([1, -1])
            x = cx + rx * math.cos(TAU * (laps * t + ph))
            y = cy + ry * math.sin(TAU * (laps * 2 * t + ph))
            b = math.sin(TAU * (t * 2 + ph))
            if b > 0.2:
                d.point((x, y), fill="#f0f0a0")
                if b > 0.75:
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        d.point((x + dx, y + dy), fill="#9cbc68")
        bx = -20 + (W + 40) * ((t + 0.3) % 1.0)  # a bird over the canopy
        by = H * 0.15 + 6 * math.sin(TAU * t * 2)
        up = int(t * N) % 4 < 2
        d.point((bx, by), fill="#0c120c")
        d.line([bx - 3, by - (2 if up else -1), bx - 1, by], fill="#0c120c")
        d.line([bx + 1, by, bx + 3, by - (2 if up else -1)], fill="#0c120c")


def fx(sid, tall=False):
    """Extra BackdropFx lines for a skill's living spec (the mine's cart and lamps), or {}."""
    return _Mine(*(TALL if tall else WIDE)).fx() if sid == "mining" else {}


def frames(sid, tall=False):
    """The loop's N frames (edges feathered) for a skill in SKILLS, wide or tall."""
    w, h = TALL if tall else WIDE
    if sid == "woodcutting":
        scene = _Forest(w, h)
    elif sid == "foraging":
        return living_tent.frames(tall)  # feathered already
    elif sid == "fishing":
        scene = _Water(w, h)
    elif sid == "mining":
        scene = _Mine(w, h)
    elif sid == "fletching":
        scene = living_workshop.Workshop(_Grid(w, h))
    elif sid == "arcana":
        return living_arcana.frames(tall)  # feathered already
    elif sid == "thieving":
        return living_thieving.alley(w, h)  # feathered already
    elif sid == "smithing":
        return living_smithing.frames(tall)  # 864 wide, as the still; feathered already
    elif sid == "herblore":
        return living_herblore.frames(tall)  # idle; the brewing loop is backdrops.py's; feathered already
    else:
        raise KeyError(sid)
    return [scene.g.feather(scene.frame(i / N)) for i in range(N)]
