""""Living light" backdrops (Settings → Living light backdrops; mockups/woodcutting-detailed, mockups/foraging-detailed):
a skill's base scene redrawn so the whole of it is lit and moving, as one 4 s loop. Light and fog are summed in colour
and ordered-dithered per channel, so the colours keep their hue, the light comes from a source you can point to, and
something always moves.

- woodcutting: a clearing in the pines, as detailed as each tree's own place (living_forest.py; no round trees, no
  foreground trunks: the owner's call): a brook falling into a pool, a fox asleep by a felled pine, beams in the haze.
- foraging: the forager's tent, as detailed as the trees' places (living_tent.py; mockups/forage-tent-detailed): a low sun
  through the open flap, a swinging lantern, a few baskets of finds, herbs drying, shelves, glowcaps, a robin.
- fishing: the open water you see while you aren't fishing (underwater.py "empty"; mockups/fishing-detailed): the
  surface rippling and glinting, sun shafts swaying, a caustic net on the bed and the upper water, bubbles rising,
  marine snow, a far shoal milling round, seagrass swaying, silt stirring. Each spot's own water fades in over it.
- mining: a great cavern (living_cavern.py; mockups/mining-cavern): a shaft of light on giant crystals in a lake that
  mirrors them, far galleries in the haze, ore carts on a trestle, a hoist, lanterns, a canary and a mole. The ore cart
  still rolls past in front (fx(): BackdropFx's cart, in front of the loop).
- fletching: the bowyer's workshop, as detailed as the trees' places (living_workshop.py; mockups/fletching-fancy): sun
  through the window, coals under the glue pot, a swinging lantern, feathers drying on a cord, dust in the light.
- thieving: the alley at night, as detailed as the trees' places (living_alley.py; mockups/thieving-fancy): a clock
  tower under the moon, a swinging lantern, washing and sign swaying, a lookout with a rope, a cat on the eaves, eyes at
  the peephole, the watch passing. Each job's place has its own loop, as detailed (living_thieving.py).
- arcana: the sanctum, as detailed as the trees' places (living_arcana.py; mockups/arcana-fancy): a vaulted hall with a
  great window on the night, a library and a stillroom, a mirrored floor, the rune circle's pillar of light, an orrery.

Each is drawn wide (432x150) and tall for portrait (144x256). backdrops.py writes the frames as BackdropFx loops
("<skill>_living", "<skill>_living_portrait") and the cards' blurs (Art/LivingBackdrops); the still scenes stay as
they are. Drawn with only + - * / sqrt floor on numpy (backdrop_styles' dsin and friends), so the art check matches
on any CPU. Needs numpy.
"""

import math
import random

import numpy as np
from PIL import Image, ImageDraw

from . import living_alley
from . import living_arcana
from . import living_cavern
from . import living_forest
from . import living_herblore
from . import living_smithing
from . import living_tent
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




def fx(sid, tall=False):
    """Extra BackdropFx lines for a skill's living spec (the mine's cart and lamps), or {}."""
    return living_cavern.fx(tall) if sid == "mining" else {}


def frames(sid, tall=False):
    """The loop's N frames (edges feathered) for a skill in SKILLS, wide or tall."""
    w, h = TALL if tall else WIDE
    if sid == "woodcutting":
        return living_forest.frames(tall)  # feathered already
    if sid == "foraging":
        return living_tent.frames(tall)  # feathered already
    elif sid == "fishing":
        scene = _Water(w, h)
    elif sid == "mining":
        return living_cavern.frames(tall)  # feathered already
    elif sid == "fletching":
        return living_workshop.frames(tall)  # feathered already
    elif sid == "arcana":
        return living_arcana.frames(tall)  # feathered already
    elif sid == "thieving":
        return living_alley.frames(tall)  # feathered already
    elif sid == "smithing":
        return living_smithing.frames(tall)  # 864 wide, as the still; feathered already
    elif sid == "herblore":
        return living_herblore.frames(tall)  # idle; the brewing loop is backdrops.py's; feathered already
    else:
        raise KeyError(sid)
    return [scene.g.feather(scene.frame(i / N)) for i in range(N)]
