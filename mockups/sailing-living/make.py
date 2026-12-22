"""Mockup: Sailing in "living light": every scene SailingBackdrop shows (the harbour you're moored at, and each
voyage's open sea: the harbour's far side, the fishing grounds, the sea lane, the coast, the islands, the river mouth,
the far isles and the stormy edge of the map) redrawn from voyage.py's art and lit per pixel by the sun or moon where it
stands, at each look of the day (night, dawn, day, dusk), ordered-dithered per channel (11 levels), as 4 s loops.

What lives in the loop (the sky, the land, the water): clouds drift; the sun or moon throws a glittering path down the
water that sparkles and wavers; the swell's crests roll in rows, longer nearer you; the land and town reflect in the
water, wobbling; stars twinkle at night; the town's windows and the lighthouse glow after dark and their lights
shimmer on the water; the far isles' mist drifts; the river's trees sway; the island palms bend; on the edge of the map
rain sheets down, whitecaps break and lightning flashes. The vessel, its wake, the pier and its lamps, the lighthouse
beam, the gulls and the dock chores stay SailingBackdrop's own sprites over the loop (drawn here for the preview).

Run: python3 mockups/sailing-living/make.py   (Pillow + numpy)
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
from art import voyage as vy  # noqa: E402
from art.backdrop_styles import BAYER  # noqa: E402
from art.core import hexc  # noqa: E402

N, FPS = 48, 12
TAU = math.tau
LEVELS = 11
OUT = os.path.dirname(os.path.abspath(__file__))
W, H, HZ = vy.W, vy.H, vy.HZ
LOOKS = ["day", "dusk", "night", "dawn"]
SCENES = ["moored", "harbour", "fishing", "lane", "coastal", "island", "river", "isles", "edge"]
NAMES = {"moored": "the harbour (moored)", "harbour": "the harbour's far side (ferry)", "fishing": "the fishing grounds",
         "lane": "the sea lane", "coastal": "the coast", "island": "the islands", "river": "the river mouth",
         "isles": "the far isles", "edge": "the edge of the map"}
# Per look: ambient light on the land, the orb's light colour and strength, where the orb is (x, y), lamps lit.
LIGHT = {
    "day": ((0.92, 0.92, 0.9), (1.0, 0.95, 0.82), 0.45, (300, 22), 0.0),
    "dusk": ((0.62, 0.48, 0.5), (1.0, 0.6, 0.35), 0.8, (360, HZ - 10), 0.6),
    "night": ((0.32, 0.36, 0.56), (0.7, 0.78, 1.0), 0.35, (120, 26), 1.0),
    "dawn": ((0.66, 0.56, 0.62), (1.0, 0.72, 0.55), 0.7, (70, HZ - 12), 0.35),
}
YY, XX = np.mgrid[0:H, 0:W].astype(np.float64)
D = np.tile(BAYER - 0.5, (H // 4 + 1, W // 4 + 1))[:H, :W][..., None]
LAMP = np.array((1.0, 0.8, 0.5))


def c(h):
    return hexc(h)[:3]


def blob(x, y, rx, ry):
    px, py = (XX - x) / rx, (YY - y) / ry
    g = np.clip(1 - np.sqrt(px * px + py * py), 0, 1)
    return g * g


def land_of(scene):
    """The scene's land (sky clear) at day, unlit: voyage.py's own drawing, cut off at the horizon."""
    img = vy.harbour("day") if scene == "moored" else vy.sea(scene, "day")
    a = np.asarray(img).copy()
    a[HZ:, :, 3] = 0
    a[:, :, 3] = np.where(a[:, :, 3] > 0, 255, 0)  # undo the feather: the frame feathers itself
    return Image.fromarray(a, "RGBA")


def windows():
    """The town's window places, as voyage.harbour draws them."""
    rnd = random.Random(3)
    out = []
    for k in range(12):
        x = 6 + k * 13 + rnd.randint(-2, 2)
        base = HZ - max(0, 20 - k * 2) + 4
        hgt = rnd.randint(8, 13)
        rnd.choice([0, 1, 2, 3]), rnd.choice([0, 1, 2])
        out.append((x + 4, base - hgt + 4))
    return out


class Scene:
    def __init__(self, scene, look):
        self.s, self.look = scene, look
        self.storm = scene == "edge"
        self.land = land_of(scene)
        self.land_a = np.asarray(self.land)[:, :, 3].astype(np.float64) / 255.0
        self.wins = windows() if scene == "moored" else []
        self.pal = vy.SCENERY["harbour" if scene == "moored" else scene]
        r = random.Random("sail-" + scene)
        self.crests = []
        for row in range(30):
            y = HZ + 2 + int((row / 30) ** 1.4 * (H - HZ - 3))
            depth = (y - HZ) / (H - HZ)
            n = int(W / (12 + depth * 20))
            for _ in range(n):
                self.crests.append((r.uniform(0, W), y, 2 + depth * 9, r.random(), depth))
        self.clouds = [(r.uniform(0, W + 80), r.uniform(6 if not self.storm else -2, HZ - 30 if not self.storm else 30),
                        r.uniform(14, 26) * (1.5 if self.storm else 1)) for _ in range(12 if self.storm else 6)]
        self.stars = [(r.randint(0, W), r.randint(2, HZ - 12), r.random()) for _ in range(80)]
        self.rain = [(r.uniform(0, W), r.uniform(0, H), r.random()) for _ in range(160)]

    def sky(self, d, t):
        look = self.look
        for y in range(HZ + 1):
            col = vy.sky_at(look, y / HZ)
            if self.storm:
                col = vy.lerpc(col, (40, 42, 54), 0.65)
            d.line([0, y, W, y], fill=col)
        if look == "night":
            for x, y, ph in self.stars:
                b = 0.5 + 0.5 * math.sin(TAU * (t * 2 + ph * 5))
                if b > 0.25:
                    a = (1 - y / HZ) * b
                    d.point((x, y), fill=tuple(int(v * a + s * (1 - a)) for v, s in zip((230, 234, 255), vy.sky_at(look, y / HZ))))
        ox, oy = LIGHT[look][3]
        if not self.storm:
            orb = {"day": "#fff4c0", "dusk": "#ffb060", "night": "#eef0ff", "dawn": "#ffd090"}[look]
            rr = 5 if look != "night" else 4
            d.ellipse([ox - rr, oy - rr, ox + rr, oy + rr], fill=c(orb))
            if look == "night":
                d.ellipse([ox - rr + 2, oy - rr - 1, ox + rr + 2, oy + rr - 1], fill=vy.sky_at(look, oy / HZ))
        body, rim, stormc = vy.cloud_colours(look, self.storm)
        span = W + 100
        for x, y, rr in self.clouds:  # clouds drifting left, wrapping
            cx = (x - t * (span if self.storm else span * 0.25)) % span - 50
            col = stormc if self.storm else body
            d.ellipse([cx - rr * 2, y - rr * 0.6, cx + rr * 2, y + rr * 0.6], fill=col)
            d.ellipse([cx - rr, y - rr, cx + rr * 1.1, y + rr * 0.3], fill=vy.lerpc(col, (255, 255, 255), 0.08))
            if not self.storm:
                d.line([cx - rr * 1.4, y + rr * 0.5, cx + rr * 1.4, y + rr * 0.5], fill=rim)

    def water(self, img, t):
        """The sea: its gradient, the land's wobbling reflection, the crests rolling, the orb's glitter path."""
        look = self.look
        d = ImageDraw.Draw(img)
        top, deep = c(self.pal[0]), c(self.pal[1])
        tint = vy.TINT[look]
        low = c(vy.SKY[look][3])
        for y in range(HZ, H):
            col = vy.lerpc(top, deep, (y - HZ) / (H - HZ))
            col = tuple(int(v * tn) for v, tn in zip(col, tint))
            depth = (y - HZ) / (H - HZ)
            col = vy.lerpc(col, low, min(0.85, vy.REFLECT[look] * 1.6 * (1 - depth) ** 1.5 + vy.REFLECT[look] * 0.5))
            if self.storm:
                col = vy.lerpc(col, (30, 36, 44), 0.4)
            d.line([0, y, W, y], fill=col)
        d.line([0, HZ, W, HZ], fill=vy.lerpc(low, (255, 255, 255), 0.3))
        src = np.asarray(img).copy()  # the land mirrored, wobbling, fading with depth
        out = np.asarray(img).copy()
        for y in range(HZ + 1, min(H, HZ + 26)):
            sy = HZ - int((y - HZ) * 1.4)
            if sy < 0:
                break
            shift = int(round(1.5 * math.sin(TAU * (t * 2 + y / 3.0))))
            row = np.roll(src[sy], shift, axis=0)
            k = self.land_a[sy][:, None] * 0.38 * (1 - (y - HZ) / 26)
            out[y, :, :3] = (out[y, :, :3] * (1 - k) + row[:, :3] * 0.7 * k).astype(np.uint8)
        img.paste(Image.fromarray(out, "RGBA"))
        d = ImageDraw.Draw(img)
        light = vy.lerpc(top, (255, 255, 255), 0.3 if not self.storm else 0.55)
        dark = vy.lerpc(top, (0, 0, 0), 0.3)
        speed = 1 if not self.storm else 2
        for x, y, ln, ph, depth in self.crests:  # rows of crests rolling, each swelling and fading
            x = (x - t * W * 0.25 * speed * (0.4 + depth)) % (W + 20) - 10
            b = math.sin(TAU * (t * 2 + ph))
            if b < -0.3:
                continue
            ln2 = ln * (0.6 + 0.4 * b)
            col = light if ph > 0.35 else dark
            col = tuple(int(v * tn) for v, tn in zip(col, tint))
            d.line([x, y, x + ln2, y], fill=col)
            if self.storm and ph > 0.8 and b > 0.5:
                d.line([x, y - 1, x + ln2 * 0.6, y - 1], fill=(230, 236, 240))  # whitecaps
        if not self.storm:  # the glitter path under the sun or moon
            ox, oy = LIGHT[look][3]
            orb = np.array(LIGHT[look][1]) * 255
            r = random.Random(9)
            for _ in range(140):
                q = r.random()
                y = HZ + 1 + q * q * (H - HZ - 2)
                spread = 4 + (y - HZ) * 0.5
                x = ox + r.uniform(-spread, spread) + 2 * math.sin(TAU * (t * 2 + y / 7))
                ph = r.random()
                if math.sin(TAU * (t * 3 + ph * 7)) > 0.35:
                    ln = 1 + int((y - HZ) / 22)
                    k = 0.6 + 0.4 * (1 - abs(x - ox) / (spread + 1))
                    d.line([x, y, x + ln, y], fill=tuple(int(v * k) for v in orb))

    def frame(self, t):
        look = self.look
        amb, orbc, ok, (ox, oy), lamps = LIGHT[look]
        img = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(img)
        self.sky(d, t)
        if self.s in ("river", "island"):  # trees and palms swaying: the land drawn a pixel aside now and then
            sw = int(round(math.sin(TAU * t)))
            land = Image.new("RGBA", (W, H))
            land.paste(self.land, (sw if self.s == "island" else 0, 0))
            img.alpha_composite(land)
        else:
            img.alpha_composite(self.land)
        self.water(img, t)
        img = vy.grade(img)  # voyage.py's colour pass, as today's layers
        alb = np.asarray(img.convert("RGB")).astype(np.float64)
        Lf = np.zeros((H, W, 3)) + np.array(amb)
        orb = np.array(orbc)
        if not self.storm:
            Lf += (blob(ox, oy, 220, 120) * ok)[..., None] * orb
        flash = 0.0
        if self.storm:
            p = (t - 0.62) % 1
            flash = max(0.0, 1 - p * 8) if p < 0.15 else 0.0
            Lf += flash * 0.8
        wl = []
        if lamps > 0:
            for x, y in self.wins:
                Lf += (blob(x, y, 8, 6) * 0.6 * lamps)[..., None] * LAMP
                wl.append((x, y))
            if self.s == "moored":
                Lf += (blob(372, HZ - 51, 30, 24) * 0.9 * lamps)[..., None] * LAMP
        # the sky and the water carry their own colour; only the land is lit
        k = self.land_a[..., None]
        rgb = alb * (1 - k) * (1 + flash * 0.6) + alb * Lf * k
        x = np.clip(rgb, 0, 255) / 255 * LEVELS + D
        out = Image.fromarray((np.clip(np.floor(x + 0.5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8), "RGB").convert("RGBA")
        d = ImageDraw.Draw(out)
        if lamps > 0:  # windows lit, and their lights shimmering on the water
            for j, (x, y) in enumerate(wl):
                b = 0.8 + 0.2 * math.sin(TAU * (t * 3 + j * 0.3))
                d.rectangle([x - 1, y - 1, x, y], fill=(int(255 * b), int(210 * b), int(120 * b)))
            for j, (x, y) in enumerate(wl + ([(372, HZ - 51)] if self.s == "moored" else [])):
                for k2 in range(4):
                    yy = HZ + 3 + k2 * 4 + (j % 3)
                    if math.sin(TAU * (t * 3 + j * 0.37 + k2 * 0.25)) > 0:
                        sx = x + int(round(1.5 * math.sin(TAU * (t * 2 + yy / 3.0))))
                        d.line([sx - 1, yy, sx + 1, yy], fill=(int(200 * lamps), int(160 * lamps), int(90 * lamps)))
            if self.s == "moored":
                d.rectangle([369, HZ - 54, 375, HZ - 48], fill=(255, 236, 170))
        if self.s == "isles":  # mist drifting on the water
            m = Image.new("RGBA", out.size)
            md = ImageDraw.Draw(m)
            low = vy.lerpc(c(vy.SKY[look][3]), (255, 255, 255), 0.4)
            for j in range(6):
                x = (j * 80 + t * 80) % (W + 80) - 40
                md.ellipse([x - 40, HZ - 7, x + 40, HZ + 3], fill=low + (60,))
            out.alpha_composite(m)
        if self.storm:
            d = ImageDraw.Draw(out)
            for x, y, ph in self.rain:  # rain sheeting down
                yy = (y + t * H * 4) % H
                xx = (x - t * 60 - yy * 0.3) % W
                d.line([xx, yy, xx - 2, yy + 5], fill=(150, 160, 178))
            if flash > 0.3:  # the bolt
                r = random.Random(int(t * 4))
                x, y = 300, 0
                while y < HZ:
                    nx, ny = x + r.randint(-6, 6), y + r.randint(6, 12)
                    d.line([x, y, nx, ny], fill=(240, 240, 255))
                    x, y = nx, ny
        e = np.clip(np.minimum(np.minimum(XX, YY), np.minimum(W - 1 - XX, H - 1 - YY)) / 18, 0, 1)
        out.putalpha(Image.fromarray(((e * e * (3 - 2 * e)) * 255).astype(np.uint8), "L"))
        return out


# ------------------------------------------------------------------ the preview: with the vessel, its wake and the pier

VESSEL = {"moored": "ship", "harbour": "ferry", "fishing": "fishing", "lane": "merchant", "coastal": "skiff",
          "island": "skiff", "river": "skiff", "isles": "ship", "edge": "ship"}
_sprites = {}


def preview(scene, look, t, loop):
    img = Image.new("RGBA", (W, H), (18, 16, 14, 255))
    img.alpha_composite(loop)
    kind = VESSEL[scene]
    tint = vy.TINT[look]
    key = (kind, look)
    if key not in _sprites:
        _sprites[key] = (vy.tinted(vy.vessel(kind, 0.0)[0], tint), vy.tinted(vy.vessel(kind, 1.0)[0], tint),
                         [vy.tinted(vy.wake(kind, k), tint) for k in range(3)], vy.lit_pier(look))
    moored, sailing, wakes, pier = _sprites[key]
    if scene == "moored":
        bob = int(round(math.sin(TAU * t)))
        img.alpha_composite(moored, (130 - vy.CX, 118 - vy.WL + bob))
        img.alpha_composite(pier)
    else:
        bob = int(round(1.5 * math.sin(TAU * t)))
        img.alpha_composite(wakes[int(t * N / 2) % 3], (216 - vy.CX, 114 - vy.WL + bob))
        img.alpha_composite(sailing, (216 - vy.CX, 114 - vy.WL + bob))
    return img.convert("RGB")


def gif(frames, scale, name):
    big = [f.resize((f.width * scale, f.height * scale), Image.NEAREST) for f in frames]
    big[0].save(os.path.join(OUT, name), save_all=True, append_images=big[1:], duration=1000 // FPS, loop=0, disposal=1)


def main():
    pad = 6
    sheet = Image.new("RGB", (4 * (W + pad) + pad, len(SCENES) * (H + pad) + pad), (13, 11, 9))
    today = Image.new("RGB", (W * 2 + pad * 3, H + pad * 2), (13, 11, 9))
    today.paste(vy.still("day").convert("RGB"), (pad, pad))
    for row, scene in enumerate(SCENES):
        for col, look in enumerate(LOOKS):
            sc = Scene(scene, look)
            if (scene, look) in (("moored", "day"), ("moored", "night"), ("moored", "dusk"), ("lane", "day"), ("island", "day"),
                                 ("isles", "dawn"), ("edge", "day"), ("river", "dusk"), ("coastal", "night")):
                frames = [preview(scene, look, i / N, sc.frame(i / N)) for i in range(N)]
                gif(frames, 2, "sailing-%s-%s.gif" % (scene, look))
                still = frames[5]
            else:
                still = preview(scene, look, 5 / N, sc.frame(5 / N))
            sheet.paste(still, (pad + col * (W + pad), pad + row * (H + pad)))
            if scene == "moored" and look == "day":
                today.paste(still, (W + pad * 2, pad))
    sheet.save(os.path.join(OUT, "1-every-scene-day-dusk-night-dawn.png"))
    today.resize((today.width * 2, today.height * 2), Image.NEAREST).save(os.path.join(OUT, "0-today-vs-new.png"))

    def b64(n):
        return base64.b64encode(open(os.path.join(OUT, n), "rb").read()).decode()
    html = ['<!DOCTYPE html><html><head><meta charset="utf-8"><title>Sailing - living light</title><style>'
            'body{background:#0d0b09;color:#d8c8a8;font-family:sans-serif;margin:16px}'
            'img{image-rendering:pixelated;margin:8px 8px 20px 0;max-width:100%}</style></head><body>']
    for f in sorted(os.listdir(OUT)):
        if f.endswith(".gif"):
            scene, look = f[8:-4].split("-")
            html.append('<h3>%s, %s (2x)</h3><img src="data:image/gif;base64,%s">' % (NAMES[scene].capitalize(), look, b64(f)))
    with open(os.path.join(OUT, "preview.html"), "w") as fh:
        fh.write("".join(html) + "</body></html>")


if __name__ == "__main__":
    main()
