"""Sailing in "living light" (mockups/sailing-living): every scene SailingBackdrop shows, the harbour you're moored at
("moored") and each voyage's open sea (voyage.py SCENERY), redrawn from voyage.py's own land and lit per pixel by the
sun or moon where it stands at each look (night, dawn, day, dusk), ordered-dithered per channel (11 levels), as 4 s
loops: backdrops.py writes "sailing_living_<scene>_<look>". They hold the land and the water (the rocking swell,
the reflections, the town's lit windows, the isles' mist, the edge's rain and lightning) with the sky left
see-through, so SailingBackdrop's own sky, drifting clouds and moving sun and moon show behind them (continuous, on
the day/night cycle), with its glitter path (voyage.py glitter_<f>) following the orb; it keeps drawing the vessel,
its wake, the pier and its lamps, the beam and the gulls over them. Portrait gets one per look too
("sailing_living_<look>_portrait": open sea, a skiff under sail and gently bobbing clouds baked in).

Only + - * / sqrt on numpy, so the art check matches on any CPU.
"""

import math
import random

import numpy as np
from PIL import Image, ImageDraw

from . import voyage as vy
from .backdrop_styles import BAYER
from .core import hexc

N, FPS = 48, 12
TAU = math.tau
LEVELS = 11
W, H, HZ = vy.W, vy.H, vy.HZ  # the wide scene (voyage.py)
TW, TH, THZ = 144, 256, 140  # the tall one: open sea, a skiff under sail (as backdrop_portrait.sailing)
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
LAMP = np.array((1.0, 0.8, 0.5))


def c(h):
    return hexc(h)[:3]


def blob(XX, YY, x, y, rx, ry):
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


def tall_land():
    """The tall scene's far horizon: a few sails over open water (sky clear), unlit."""
    img = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for x in (14, 104, 128):
        d.polygon([(x, THZ - 1), (x, THZ - 8), (x + 5, THZ - 1)], fill=c("#d8d0c8"))
        d.line([(x - 3, THZ), (x + 6, THZ)], fill=c("#3a2a22"))
    return img


class Scene:
    """One loop: a scene (SCENES, or "tall": the portrait's open sea with its skiff) at a look."""

    def __init__(self, scene, look):
        self.s, self.look = scene, look
        self.tall = scene == "tall"
        w, h, hz = (TW, TH, THZ) if self.tall else (vy.W, vy.H, vy.HZ)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
        self.dims = (w, h, hz, xx, yy, np.tile(BAYER - 0.5, (h // 4 + 1, w // 4 + 1))[:h, :w][..., None])
        lx, ly = LIGHT[look][3]
        self.orb = (lx * w / vy.W, hz - (vy.HZ - ly)) if self.tall else (lx, ly)
        self.storm = scene == "edge"
        # Wide: the loop's sky is see-through (only its stars, and the storm's rain), so SailingBackdrop's own sky, drifting
        # clouds, sun and moon show through it and move on with the hour, never resetting with the loop; the glitter
        # path is its own sprite (voyage.py). Everything left in the loop rocks or wraps exactly once, so it's seamless.
        self.open = not self.tall
        self.land = tall_land() if self.tall else land_of(scene)
        W, H, HZ = w, h, hz
        self.land_a = np.asarray(self.land)[:, :, 3].astype(np.float64) / 255.0
        self.wins = windows() if scene == "moored" else []
        self.pal = vy.SCENERY["harbour" if scene == "moored" else "lane" if self.tall else scene]
        r = random.Random("sail-" + scene)
        self.crests = []
        for row in range(30):
            y = HZ + 2 + int((row / 30) ** 1.4 * (H - HZ - 3))
            depth = (y - HZ) / (H - HZ)
            n = int(W / (12 + depth * 20))
            for _ in range(n):
                self.crests.append((r.uniform(0, W), y, 2 + depth * 9, r.random(), depth))
        self.clouds = [(r.uniform(0, W + 80), r.uniform(6 if not self.storm else -2, HZ - 30 if not self.storm else 30),
                        r.uniform(14, 26) * (1.5 if self.storm else 1) * (0.55 if self.tall else 1)) for _ in range(12 if self.storm else 6)]
        self.stars = [(r.randint(0, W), r.randint(2, HZ - 12), r.random()) for _ in range(80)]
        self.rain = [(r.uniform(0, W), r.uniform(0, H), r.random()) for _ in range(160)]

    def sky(self, d, t):
        W, H, HZ, XX, YY, D = self.dims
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
        ox, oy = self.orb
        if not self.storm and not self.open:
            orb = {"day": "#fff4c0", "dusk": "#ffb060", "night": "#eef0ff", "dawn": "#ffd090"}[look]
            rr = 5 if look != "night" else 4
            d.ellipse([ox - rr, oy - rr, ox + rr, oy + rr], fill=c(orb))
            if look == "night":
                d.ellipse([ox - rr + 2, oy - rr - 1, ox + rr + 2, oy + rr - 1], fill=vy.sky_at(look, oy / HZ))
        body, rim, stormc = vy.cloud_colours(look, self.storm)
        for x, y, rr in ([] if self.open else self.clouds):  # tall: clouds bobbing in place (a loop can't drift them)
            cx = x - 50 + 3 * math.sin(TAU * (t + x / 97.0))
            col = stormc if self.storm else body
            d.ellipse([cx - rr * 2, y - rr * 0.6, cx + rr * 2, y + rr * 0.6], fill=col)
            d.ellipse([cx - rr, y - rr, cx + rr * 1.1, y + rr * 0.3], fill=vy.lerpc(col, (255, 255, 255), 0.08))
            if not self.storm:
                d.line([cx - rr * 1.4, y + rr * 0.5, cx + rr * 1.4, y + rr * 0.5], fill=rim)

    def water(self, img, t):
        """The sea: its gradient, the land's wobbling reflection, the crests rolling, the orb's glitter path."""
        W, H, HZ, XX, YY, D = self.dims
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
            x = x - 10 + (1.5 + 2 * depth) * math.sin(TAU * (t * speed + depth * 3 + ph))  # rocking, so the loop is seamless
            b = math.sin(TAU * (t * 2 + ph))
            if b < -0.3:
                continue
            ln2 = ln * (0.6 + 0.4 * b)
            col = light if ph > 0.35 else dark
            col = tuple(int(v * tn) for v, tn in zip(col, tint))
            d.line([x, y, x + ln2, y], fill=col)
            if self.storm and ph > 0.8 and b > 0.5:
                d.line([x, y - 1, x + ln2 * 0.6, y - 1], fill=(230, 236, 240))  # whitecaps
        if not self.storm and not self.open:  # the glitter path under the sun or moon
            ox, oy = self.orb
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
        W, H, HZ, XX, YY, D = self.dims
        look = self.look
        amb, orbc, ok, _, lamps = LIGHT[look]
        ox, oy = self.orb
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
            Lf += (blob(XX, YY, ox, oy, 220, 120) * ok)[..., None] * orb
        flash = 0.0
        if self.storm:
            p = (t - 0.62) % 1
            flash = max(0.0, 1 - p * 8) if p < 0.15 else 0.0
            Lf += flash * 0.8
        wl = []
        if lamps > 0:
            for x, y in self.wins:
                Lf += (blob(XX, YY, x, y, 8, 6) * 0.6 * lamps)[..., None] * LAMP
                wl.append((x, y))
            if self.s == "moored":
                Lf += (blob(XX, YY, 372, HZ - 51, 30, 24) * 0.9 * lamps)[..., None] * LAMP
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
                x = (j + t) * (W + 80) / 6 % (W + 80) - 40  # one gap a loop: seamless
                md.ellipse([x - 40, HZ - 7, x + 40, HZ + 3], fill=low + (60,))
            out.alpha_composite(m)
        if self.storm:
            d = ImageDraw.Draw(out)
            for x, y, ph in self.rain:  # rain sheeting down
                yy = (y + t * H * 4) % H
                xx = (x - yy * 0.3) % W
                d.line([xx, yy, xx - 2, yy + 5], fill=(150, 160, 178))
            if flash > 0.3:  # the bolt
                r = random.Random(int(t * 4))
                x, y = 300, 0
                while y < HZ:
                    nx, ny = x + r.randint(-6, 6), y + r.randint(6, 12)
                    d.line([x, y, nx, ny], fill=(240, 240, 255))
                    x, y = nx, ny
        if self.tall:
            self.boat(out, t)
        e = np.clip(np.minimum(np.minimum(XX, YY), np.minimum(W - 1 - XX, H - 1 - YY)) / 18, 0, 1)
        e = e * e * (3 - 2 * e)
        if self.open:  # the clear sky left out: what differs from it (clouds, stars, land, mist) and the sea stay
            a = np.asarray(out)[:, :, :3].astype(np.int32)
            keep = (np.abs(a - self.plain_sky(D)).sum(axis=2) > 0) | (self.land_a > 0) | (YY >= HZ)
            e = e * keep
        out.putalpha(Image.fromarray((e * 255).astype(np.uint8), "L"))
        return out

    def plain_sky(self, D):
        """The clear sky gradient as the frame dithers it (to tell the sky from what is drawn over it)."""
        if not hasattr(self, "plain"):
            W, H, HZ = self.dims[:3]
            img = Image.new("RGBA", (W, H))
            d = ImageDraw.Draw(img)
            for y in range(H):
                col = vy.sky_at(self.look, y / HZ)
                d.line([0, y, W, y], fill=vy.lerpc(col, (40, 42, 54), 0.65) if self.storm else col)
            alb = np.asarray(vy.grade(img).convert("RGB")).astype(np.float64)
            x = np.clip(alb, 0, 255) / 255 * LEVELS + D
            self.plain = (np.clip(np.floor(x + 0.5), 0, LEVELS) * 255 / LEVELS).astype(np.uint8).astype(np.int32)
        return self.plain

    def boat(self, img, t):
        """The portrait's skiff under sail, bobbing over its wake, in the look's tint (as SailingBackdrop draws it)."""
        if not hasattr(self, "sprites"):
            tint = vy.TINT[self.look]
            self.sprites = (vy.tinted(vy.vessel("skiff", 1.0)[0], tint), [vy.tinted(vy.wake("skiff", k), tint) for k in range(3)])
        boat, wakes = self.sprites
        bob = int(round(1.5 * math.sin(TAU * t)))
        x, y = 72 - vy.CX, THZ + 22 - vy.WL + bob
        img.alpha_composite(wakes[int(t * N / 2) % 3], (x, y))
        img.alpha_composite(boat, (x, y))
        k = LIGHT[self.look][4]
        if k > 0:  # its lanterns after dark
            r, g, b, a = vy.vessel_lights("skiff").split()
            img.alpha_composite(Image.merge("RGBA", (r, g, b, a.point(lambda v: int(v * k)))), (x, y))


def frames(scene, look):
    """The loop of a scene (SCENES, or "tall") at a look: N frames, edges feathered."""
    s = Scene(scene, look)
    return [s.frame(i / N) for i in range(N)]
