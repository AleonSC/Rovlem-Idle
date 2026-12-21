"""Mockup: Farming's backdrop (art/farm_backdrop.py, FarmBackdrop.cs) in the "living light" style, as a 4 s loop by day
and at dusk.

The farm is exactly today's: its own layers (Art/Farm: sky, clouds, land, windmill sails, vane, wheat, scarecrow,
hens, pumpkins, fence) composited as FarmBackdrop does. Only the light is new:
- The sun is a clear source: its glow spreads in dithered steps, and soft rays fan out from it and breathe.
- Cloud shadows slide across the hills and fields; where the sun falls the land warms, where a shadow passes it cools.
- A gust of light rolls through the wheat as the wind does; pollen and seed fluff drift in the sunbeams; a pair of
  butterflies flutter over the field; chimney smoke curls away.
- Dusk: the low sun throws long warm rays over the land, the windows and the gate lantern cast dithered pools of light,
  and fireflies come out.
Everything is ordered-dithered per channel, like the other living light backdrops.

Run: python3 mockups/farming-detailed/make.py   (Pillow + numpy; takes a minute)
"""

import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))
from art import farm_backdrop as fb  # noqa: E402
from art.backdrop_styles import BAYER, datan2, dsin  # noqa: E402

N, FPS = 48, 12
TAU = math.tau
W, H, HZ = 432, 150, fb.HZ
OUT = os.path.dirname(os.path.abspath(__file__))
YY, XX = np.mgrid[0:H, 0:W].astype(np.float64)
DITHER = np.tile(BAYER - 0.5, (H // 4 + 1, W // 4 + 1))[:H, :W][..., None]
SUN = {"day": (338, 22, (255, 236, 180)), "dusk": (168, 72, (255, 150, 80))}
CHIMNEY = (406, 74)


class Farm:
    def __init__(self):
        self.lay = fb.layers()
        self.clouds = fb.clouds()
        wheat = self.lay["wheat_00"]
        self.wheat_mask = np.zeros((H, W))
        a = np.asarray(wheat[0].getchannel("A")).astype(np.float64) / 255
        x, y = wheat[1]
        self.wheat_mask[y:y + a.shape[0], x:x + a.shape[1]] = a[:H - y, :W - x]

    def put(self, img, name, tint, x=0, y=0, alpha=1.0, tinted=True):
        im, (ox, oy) = self.lay[name]
        if tinted:
            im = fb.tinted(im, tint)
        if alpha < 1:
            im = im.copy()
            im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
        layer = fb.canvas()
        layer.paste(im, (x + ox, y + oy))
        img.alpha_composite(layer)

    def base(self, look, t, i):
        """Today's farm at loop frame i, composited as FarmBackdrop does."""
        tint = fb.TINT[look]
        img = self.lay["sky_" + look][0].copy()
        sx, sy, _ = SUN[look]  # the sun's disc, behind the clouds and the hills (DayNight draws it in game)
        d = ImageDraw.Draw(img)
        d.ellipse([sx - 6, sy - 6, sx + 6, sy + 6], fill=(255, 244, 200) if look == "day" else (255, 190, 110))
        d.ellipse([sx - 4, sy - 4, sx + 4, sy + 4], fill=(255, 255, 236) if look == "day" else (255, 220, 160))
        for c in self.clouds:  # drifting a little and back (a loop)
            for part, spr in enumerate(c["sprites"]):
                col = fb.graded(fb.CLOUD_COLOURS[look][part])
                layer = fb.canvas()
                dx = int(round(6 * math.sin(TAU * t + c["x"])))
                layer.paste(fb.tinted(spr, tuple(v / 255 for v in col)), (c["x"] % (W + 160) - 80 + dx, c["y"]))
                img.alpha_composite(layer)
        self.put(img, "land", tint)
        self.put(img, "sail_%02d" % (i % fb.SAILS), tint)
        self.put(img, "vane_%d" % (4 + int(round(math.sin(TAU * t * 2)))), tint)
        if look == "day":
            for k, (x, f) in enumerate(((318, 1), (332, -1), (292, 1))):
                peck = (i // 6 + k) % 3 == 0
                self.put(img, "chicken_%s_%s" % ("r" if f > 0 else "l", "peck" if peck else "stand"), tint, x, fb.HEN_Y)
        self.put(img, "wheat_%02d" % (int(t * fb.WHEAT_F) % fb.WHEAT_F), tint)
        self.put(img, "scarecrow_%02d" % (i % fb.SCARE_F), tint)
        self.put(img, "pumpkins", tint)
        self.put(img, "front", tint)
        if look == "dusk":
            self.put(img, "windows", tint, alpha=0.8, tinted=False)
            self.put(img, "lantern", tint, alpha=0.8, tinted=False)
        return img

    def light(self, img, look, t):
        """The living light pass: sun glow and rays, cloud shadows, the gust through the wheat; dithered per channel."""
        rgb = np.asarray(img.convert("RGB")).astype(np.float64)
        sx, sy, scol = SUN[look]
        scol = np.array(scol, np.float64)
        dist = np.sqrt((XX - sx) ** 2 + ((YY - sy) * 1.3) ** 2)
        glow = np.clip(1 - dist / (W * (0.55 if look == "day" else 0.75)), 0, 1)
        glow = glow * glow
        ang = datan2(YY - sy, XX - sx)
        rays = np.clip(dsin(ang * 14 + dsin(ang * 5 + TAU * t) * 0.8) * 0.5 + 0.3, 0, 1)
        rays = rays * np.clip(1 - dist / (W * 0.9), 0, 1) * (0.55 + 0.15 * math.sin(TAU * t))
        land = np.clip((YY - HZ + 14) / 14, 0, 1)                            # 0 in the sky, 1 on the land
        # cloud shadows sliding across the land, one wavelength a loop
        sh = dsin(XX * TAU / 144 - TAU * t + dsin(YY * 0.09 + XX * 0.01) * 1.2) * 0.5 + 0.5
        shadow = np.clip((sh - 0.55) * 3, 0, 1) * land
        # the gust of light through the wheat, rolling with the wind
        g = dsin(XX * 0.03 - TAU * t * 2) * 0.5 + 0.5
        gust = (g * g * g) * self.wheat_mask
        k = 1.0 + glow * 0.12 + rays * (0.10 if look == "day" else 0.16) - shadow * 0.22 + gust * 0.22
        rgb = rgb * k[..., None] + (glow * 0.35 + rays * 0.25)[..., None] * scol[None, None] * (0.22 if look == "day" else 0.3)
        if look == "dusk":  # the low sun's warmth across the land, the lit windows' and lantern's pools
            rgb = rgb * (1 + land * glow * 0.25)[..., None]
            for x, y, r, a in [((x0 + x1) / 2, (y0 + y1) / 2, 22, 0.35) for x0, y0, x1, y1 in fb.WINDOWS] + \
                              [(fb.LANTERN[0], fb.LANTERN[1], 34, 0.5)]:
                f = 1 + 0.06 * math.sin(TAU * (t * 3 + x))
                p = np.clip(1 - np.sqrt((XX - x) ** 2 + ((YY - y) * 1.5) ** 2) / r, 0, 1)
                rgb += (p * p * a * f * 110)[..., None] * np.array([1.0, 0.7, 0.35])
        x = np.clip(rgb, 0, 255) / 255 * 15 + DITHER
        out = Image.fromarray((np.clip(np.floor(x + 0.5), 0, 15) * 17).astype(np.uint8), "RGB").convert("RGBA")
        out.putalpha(img.getchannel("A"))  # keep the scene's feathered edges
        return out

    def details(self, img, look, t):
        d = ImageDraw.Draw(img)
        r = random.Random(4)  # pollen and seed fluff drifting in the light
        for _ in range(60):
            x0, y0, sp = r.uniform(0, W), r.uniform(20, H - 10), r.choice([1, 1, 2])
            x = (x0 + sp * 36 * t * 4) % W
            y = y0 + 4 * math.sin(TAU * (t * sp) + x0)
            tw = 0.5 + 0.5 * math.sin(TAU * (t * 3 + y0))
            if tw > 0.45:
                d.point((x, y), fill=(255, 248, 210) if tw > 0.85 else (230, 210, 150))
        cx, cy = CHIMNEY  # chimney smoke curling away on the breeze
        smoke = Image.new("RGBA", img.size)
        ds = ImageDraw.Draw(smoke)
        for j in range(7):
            p = (t + j / 7) % 1
            x, y = cx - p * 26 + 2 * math.sin(p * 6 + TAU * t), cy - p * 40
            rr = 1 + p * 3
            c = (200, 200, 205) if look == "day" else (150, 120, 130)
            ds.ellipse([x - rr, y - rr, x + rr, y + rr], fill=c + (int(150 * (1 - p)),))
        img.alpha_composite(smoke)
        d = ImageDraw.Draw(img)
        if look == "day":  # a pair of butterflies over the field
            for k, (bx, by, col) in enumerate(((150, 104, (250, 240, 130)), (178, 110, (255, 255, 255)))):
                a = TAU * t + k * 2.1
                x, y = bx + 16 * math.sin(a), by + 5 * math.sin(a * 2) + 2 * math.sin(TAU * t * 6 + k)
                up = (int(t * N) + k) % 2 == 0
                d.point((x, y), fill=(60, 40, 30))
                d.point((x - 1, y - (1 if up else 0)), fill=col)
                d.point((x + 1, y - (1 if up else 0)), fill=col)
        else:  # fireflies over the field and the hedges
            r = random.Random(8)
            for _ in range(22):
                x0, y0, ph = r.uniform(20, W - 20), r.uniform(HZ, H - 18), r.uniform(0, 1)
                x, y = x0 + 6 * math.sin(TAU * (t + ph)), y0 + 3 * math.sin(TAU * (t * 2 + ph))
                b = math.sin(TAU * (t * 2 + ph))
                if b > 0.2:
                    d.point((x, y), fill=(255, 250, 150) if b > 0.7 else (190, 200, 90))
        return img

    def frame(self, look, i):
        t = i / N
        img = self.light(self.base(look, t, i), look, t)
        img = self.details(img, look, t)
        img.alpha_composite(self.lay["vignette"][0])
        return img


def flat(img, bg=(18, 16, 14, 255)):
    b = Image.new("RGBA", img.size, bg)
    b.alpha_composite(img.convert("RGBA"))
    return b.convert("RGB")


def main():
    farm = Farm()
    big = {}
    for look in ("day", "dusk"):
        frames = [flat(farm.frame(look, i)) for i in range(N)]
        big[look] = [f.resize((W * 2, H * 2), Image.NEAREST) for f in frames]
        big[look][0].save(os.path.join(OUT, "farming-%s.gif" % look), save_all=True, append_images=big[look][1:],
                          duration=1000 // FPS, loop=0, disposal=1)
        frames[10].resize((W * 3, H * 3), Image.NEAREST).save(os.path.join(OUT, "farming-%s-closeup.png" % look))
    pad = 8
    cmp = Image.new("RGB", (W * 4 + 3 * pad, H * 4 + 3 * pad), (13, 11, 9))
    for k, look in enumerate(("day", "dusk")):
        cur = flat(fb.still(look, lay=farm.lay)).resize((W * 2, H * 2), Image.NEAREST)
        cmp.paste(cur, (pad + k * (W * 2 + pad), pad))
        cmp.paste(big[look][10], (pad + k * (W * 2 + pad), 2 * pad + H * 2))
    cmp.save(os.path.join(OUT, "0-current-vs-detailed.png"))
    import base64
    gifs = "".join('<h3>%s (2x)</h3><img src="data:image/gif;base64,%s">' % (
        look.capitalize(), base64.b64encode(open(os.path.join(OUT, "farming-%s.gif" % look), "rb").read()).decode())
        for look in ("day", "dusk"))
    with open(os.path.join(OUT, "preview.html"), "w") as f:
        f.write('<!DOCTYPE html><html><head><meta charset="utf-8"><title>Farming — living light</title><style>'
                'body{background:#0d0b09;color:#d8c8a8;font-family:sans-serif;margin:16px}'
                'img{image-rendering:pixelated;display:block;margin:8px 0 20px;max-width:100%}</style></head><body>'
                + gifs + '</body></html>')


if __name__ == "__main__":
    main()
