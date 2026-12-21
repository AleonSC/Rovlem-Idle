"""Mockup: Farming's farm fully redrawn in "living light", keeping the exact farm of art/farm_backdrop.py (its own
layers: land, windmill, vane, wheat, scarecrow, hens, pumpkins, fence, sky and clouds).

Every pixel is relit, not light laid on top: the land is composited unlit, then lit per pixel by the hour's sources:
the sun (a warm pool of light round it, strongest low in the sky), the sky's ambient light, cloud shadows sliding over
the fields, a gust of light rolling through the wheat, the lit windows and gate lantern after dusk, the moon's cool
light at night. The sky gets the sun's glow and rays. Then ordered-dithered per channel. Pollen and butterflies by day,
fireflies at night, chimney smoke.

Three looks shown: day, dusk, night. Run: python3 mockups/farming-full/make.py   (Pillow + numpy)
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
D = np.tile(BAYER - 0.5, (H // 4 + 1, W // 4 + 1))[:H, :W][..., None]
CHIMNEY = (406, 74)
# look: ambient (rgb), the sun or moon (x, y, colour, strength, reach), lamps
LOOKS = {
    "day": ((1.0, 1.0, 0.96), (338, 22, (1.0, 0.92, 0.7), 0.6, 280), 0.0),
    "dusk": ((0.62, 0.50, 0.52), (168, 74, (1.0, 0.58, 0.3), 1.0, 230), 0.7),
    "night": ((0.34, 0.38, 0.58), (110, 26, (0.6, 0.7, 1.0), 0.35, 200), 1.0),
}


class Farm:
    def __init__(self):
        self.lay = fb.layers()
        self.clouds = fb.clouds()

    def put(self, img, name, x=0, y=0, tint=None, alpha=1.0):
        im, (ox, oy) = self.lay[name]
        if tint:
            im = fb.tinted(im, tint)
        if alpha < 1:
            im = im.copy()
            im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
        layer = fb.canvas()
        layer.paste(im, (x + ox, y + oy))
        img.alpha_composite(layer)

    def sky(self, look, t):
        img = self.lay["sky_" + look][0].copy()
        if look == "night":
            self.put(img, "stars_0")
            self.put(img, "stars_1", alpha=0.5 + 0.5 * math.sin(TAU * t))
        sx, sy, col, _s, _r = LOOKS[look][1]
        d = ImageDraw.Draw(img)
        c = tuple(int(255 * v) for v in col)
        d.ellipse([sx - 6, sy - 6, sx + 6, sy + 6], fill=tuple(min(255, int(v * 1.0)) for v in c))
        d.ellipse([sx - 4, sy - 4, sx + 4, sy + 4], fill=(255, 250, 230))
        for cl in self.clouds:
            for part, spr in enumerate(cl["sprites"]):
                colr = fb.graded(fb.CLOUD_COLOURS[look][part])
                layer = fb.canvas()
                dx = int(round(6 * math.sin(TAU * t + cl["x"])))
                layer.paste(fb.tinted(spr, tuple(v / 255 for v in colr)), (cl["x"] % (W + 160) - 80 + dx, cl["y"]))
                img.alpha_composite(layer)
        return img

    def land(self, look, t, i):
        """The land and everything on it, unlit (no tint), at loop frame i."""
        img = fb.canvas()
        self.put(img, "land")
        self.put(img, "sail_%02d" % (i % fb.SAILS))
        self.put(img, "vane_%d" % (4 + int(round(math.sin(TAU * t * 2)))))
        if look == "day":
            for k, (x, f) in enumerate(((318, 1), (332, -1), (292, 1))):
                peck = (i // 6 + k) % 3 == 0
                self.put(img, "chicken_%s_%s" % ("r" if f > 0 else "l", "peck" if peck else "stand"), x, fb.HEN_Y)
        self.put(img, "wheat_%02d" % (int(t * fb.WHEAT_F) % fb.WHEAT_F))
        self.put(img, "scarecrow_%02d" % (i % fb.SCARE_F))
        if look == "night":
            self.put(img, "owl_%d" % (1 if i % 24 == 0 else 0))
        self.put(img, "pumpkins")
        self.put(img, "front")
        return img

    def wheat_mask(self, t):
        im, (ox, oy) = self.lay["wheat_%02d" % (int(t * fb.WHEAT_F) % fb.WHEAT_F)]
        m = np.zeros((H, W))
        a = np.asarray(im.getchannel("A")).astype(np.float64) / 255
        m[oy:oy + a.shape[0], ox:ox + a.shape[1]] = a[:H - oy, :W - ox]
        return m

    def frame(self, look, i):
        t = i / N
        amb, (sx, sy, scol, ss, reach), lamps = LOOKS[look]
        amb, scol = np.array(amb), np.array(scol)
        sky = np.asarray(self.sky(look, t).convert("RGB")).astype(np.float64)
        land = self.land(look, t, i)
        la = np.asarray(land.getchannel("A")).astype(np.float64)[..., None] / 255
        alb = np.asarray(land.convert("RGB")).astype(np.float64)
        dx, dy = XX - sx, (YY - sy) * 1.4
        dist = np.sqrt(dx * dx + dy * dy)
        pool = np.clip(1 - dist / reach, 0, 1)
        pool = pool * pool
        sh = dsin(XX * TAU / 144 - TAU * t + dsin(YY * 0.09 + dsin(XX * TAU / 72) * 0.8) * 1.2) * 0.5 + 0.5
        shadow = np.clip((sh - 0.5) * 2.2, 0, 1) * np.clip((YY - HZ + 16) / 16, 0, 1) * (1 if look == "day" else 0)
        g = dsin(XX * 0.035 + TAU * 3 * (int(t * fb.WHEAT_F) / fb.WHEAT_F)) * 0.5 + 0.5
        gust = g * g * g * self.wheat_mask(t)
        L = amb[None, None] * (1 - shadow * 0.3)[..., None] + ((pool * ss * 0.9 + gust * 0.3 * (ss + 0.3)))[..., None] * scol
        if lamps:
            for (x0, y0, x1, y1), r in zip(fb.WINDOWS, (26, 22, 22, 10)):
                p = np.clip(1 - np.sqrt((XX - (x0 + x1) / 2) ** 2 + ((YY - (y0 + y1) / 2) * 1.4) ** 2) / r, 0, 1)
                L = L + (p * p * lamps * 1.1)[..., None] * np.array([1.0, 0.72, 0.4])
            f = 1 + 0.07 * math.sin(TAU * t * 3) + 0.05 * math.sin(TAU * t * 7)
            lx, ly = fb.LANTERN
            p = np.clip(1 - np.sqrt((XX - lx) ** 2 + ((YY - ly) * 1.3) ** 2) / 40, 0, 1)
            L = L + (p * p * lamps * f * 1.4)[..., None] * np.array([1.0, 0.7, 0.36])
        lit = alb * L
        if lamps:  # the windows and lantern themselves, glowing
            w = fb.canvas()
            self.put(w, "windows")
            self.put(w, "lantern")
            wa = np.asarray(w.getchannel("A")).astype(np.float64)[..., None] / 255 * lamps
            lit = lit * (1 - wa) + np.asarray(w.convert("RGB")).astype(np.float64) * wa
        ang = datan2(dy, dx)  # the sky: the sun's glow and soft rays
        rays = np.clip(dsin(ang * 14 + dsin(ang * 5 + TAU * t) * 0.8) * 0.5 + 0.3, 0, 1) * np.clip(1 - dist / (reach * 1.2), 0, 1)
        sky = sky + ((pool * 0.5 + rays * 0.25) * ss)[..., None] * scol * 120
        rgb = sky * (1 - la) + lit * la + (rays * ss * 0.12)[..., None] * la * scol * 255
        x = np.clip(rgb, 0, 255) / 255 * 11 + D
        img = Image.fromarray((np.clip(np.floor(x + 0.5), 0, 11) * 255 / 11).astype(np.uint8), "RGB").convert("RGBA")
        self.details(img, look, t)
        img.alpha_composite(self.lay["vignette"][0])
        edge = Image.new("L", (W, H), 0)  # the scene's feathered edges, as the land layer's
        e = np.clip(np.minimum(np.minimum(XX, YY), np.minimum(W - 1 - XX, H - 1 - YY)) / 18, 0, 1)
        img.putalpha(Image.fromarray(((e * e * (3 - 2 * e)) * 255).astype(np.uint8), "L"))
        return img

    def details(self, img, look, t):
        smoke = Image.new("RGBA", img.size)
        ds = ImageDraw.Draw(smoke)
        cx, cy = CHIMNEY
        for j in range(7):
            p = (t + j / 7) % 1
            x, y = cx - p * 26 + 2 * math.sin(p * 6 + TAU * t), cy - p * 40
            rr = 1 + p * 3
            c = {"day": (200, 200, 205), "dusk": (150, 120, 130), "night": (90, 96, 120)}[look]
            ds.ellipse([x - rr, y - rr, x + rr, y + rr], fill=c + (int(150 * (1 - p)),))
        img.alpha_composite(smoke)
        d = ImageDraw.Draw(img)
        if look == "day":
            r = random.Random(4)
            for _ in range(60):
                x0, y0, sp = r.uniform(0, W), r.uniform(20, H - 10), r.choice([1, 1, 2])
                x, y = (x0 + sp * 36 * t * 4) % W, y0 + 4 * math.sin(TAU * (t * sp) + x0)
                tw = 0.5 + 0.5 * math.sin(TAU * (t * 3 + y0))
                if tw > 0.45:
                    d.point((x, y), fill=(255, 248, 210) if tw > 0.85 else (230, 210, 150))
            for k, (bx, by, col) in enumerate(((150, 104, (250, 240, 130)), (178, 110, (255, 255, 255)))):
                a = TAU * t + k * 2.1
                x, y = bx + 16 * math.sin(a), by + 5 * math.sin(a * 2) + 2 * math.sin(TAU * t * 6 + k)
                up = (int(t * N) + k) % 2 == 0
                d.point((x, y), fill=(60, 40, 30))
                d.point((x - 1, y - (1 if up else 0)), fill=col)
                d.point((x + 1, y - (1 if up else 0)), fill=col)
        else:
            r = random.Random(8)
            for _ in range(22 if look == "night" else 10):
                x0, y0, ph = r.uniform(20, W - 20), r.uniform(HZ, H - 18), r.uniform(0, 1)
                x, y = x0 + 6 * math.sin(TAU * (t + ph)), y0 + 3 * math.sin(TAU * (t * 2 + ph))
                b = math.sin(TAU * (t * 2 + ph))
                if b > 0.2:
                    d.point((x, y), fill=(255, 250, 150) if b > 0.7 else (190, 200, 90))


def flat(img, bg=(18, 16, 14, 255)):
    b = Image.new("RGBA", img.size, bg)
    b.alpha_composite(img.convert("RGBA"))
    return b.convert("RGB")


def main():
    farm = Farm()
    looks, pad = ("day", "dusk", "night"), 8
    cmp = Image.new("RGB", (W * 4 + 3 * pad, (H * 2 + pad) * len(looks) + pad), (13, 11, 9))
    gifs = []
    for k, look in enumerate(looks):
        frames = [flat(farm.frame(look, i)) for i in range(N)]
        big = [f.resize((W * 2, H * 2), Image.NEAREST) for f in frames]
        name = "farming-%s.gif" % look
        big[0].save(os.path.join(OUT, name), save_all=True, append_images=big[1:], duration=1000 // FPS, loop=0, disposal=1)
        gifs.append((look, name))
        y = pad + k * (H * 2 + pad)
        cmp.paste(flat(fb.still(look, lay=farm.lay)).resize((W * 2, H * 2), Image.NEAREST), (pad, y))
        cmp.paste(big[10], (2 * pad + W * 2, y))
    cmp.save(os.path.join(OUT, "0-today-vs-full-redraw.png"))
    import base64
    body = "".join('<h3>%s (2x)</h3><img src="data:image/gif;base64,%s">' % (
        look.capitalize(), base64.b64encode(open(os.path.join(OUT, n), "rb").read()).decode()) for look, n in gifs)
    with open(os.path.join(OUT, "preview.html"), "w") as f:
        f.write('<!DOCTYPE html><html><head><meta charset="utf-8"><title>Farming — full living light</title><style>'
                'body{background:#0d0b09;color:#d8c8a8;font-family:sans-serif;margin:16px}'
                'img{image-rendering:pixelated;display:block;margin:8px 0 20px;max-width:100%}</style></head><body>'
                + body + '</body></html>')


if __name__ == "__main__":
    main()
