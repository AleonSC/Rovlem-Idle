"""The "living light" redraw of Farming (Settings → Living light backdrops; mockups/farming-full), and the way in to the other
skills whose living light follows the time of day: Husbandry (living_barn.py), Cooking (living_pantry.py), Crafting
(living_crafting.py) and Inscription (living_inscription.py). The farm is redrawn whole, keeping today's art exactly
(farm_backdrop.py's layers), but drawn unlit and lit per pixel by its own light sources for the hour, then
ordered-dithered per channel, like the other living light backdrops.

Each has a 48-frame loop per look (DayLight: night, dawn, day, dusk): "<skill>_living_<look>" (BackdropFx).
SkillPanel.Living (LivingLooks.cs) cross-fades the two looks the hour falls between, on one clock.
- farming: the land lit by the sun (or moon) where it stands for the look, cloud shadows sliding by day, a gust of
  light in the wheat, the windows and gate lantern after dusk, dawn mist; the sky with the sun's glow and rays; smoke,
  pollen and butterflies by day, fireflies at night. Today's moving parts (sails, vane, wheat, scarecrow, hens, owl)
  move in the loop; the visitors (cow, crow, flock, shooting star) are left to the still scene.
Drawn with only + - * / sqrt floor on numpy (backdrop_styles' dsin, datan2), so the art check matches on any CPU."""

import math
import random

import numpy as np
from PIL import Image, ImageDraw

from . import farm_backdrop as fb
from .backdrop_kit import finish
from .backdrop_styles import BAYER, datan2, dsin

N, FPS = 48, 12
TAU = math.tau
W, H, HZ = 432, 150, fb.HZ
LOOK_NAMES = ("night", "dawn", "day", "dusk")  # DayLight.Night .. Dusk
SKILLS = ("husbandry", "farming", "cooking", "crafting", "inscription")
YY, XX = np.mgrid[0:H, 0:W].astype(np.float64)
D = np.tile(BAYER - 0.5, (H // 4 + 1, W // 4 + 1))[:H, :W][..., None]
CHIMNEY = (406, 74)
# farming: look -> ambient (rgb), the sun or moon (x, y, colour, strength, reach), lamps
FARM_LOOKS = {
    "night": ((0.34, 0.38, 0.58), (110, 26, (0.6, 0.7, 1.0), 0.35, 200), 1.0),
    "dawn": ((0.74, 0.64, 0.68), (360, 80, (1.0, 0.72, 0.56), 0.85, 230), 0.35),
    "day": ((1.0, 1.0, 0.96), (338, 22, (1.0, 0.92, 0.7), 0.6, 280), 0.0),
    "dusk": ((0.62, 0.50, 0.52), (168, 74, (1.0, 0.58, 0.3), 1.0, 230), 0.7),
}


class _Farm:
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
        sx, sy, col, _s, _r = FARM_LOOKS[look][1]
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
        if look == "dawn":  # mist lying on the fields, drifting
            self.put(img, "mist_%d" % (i // 24), int(round(4 * math.sin(TAU * t))), 0, alpha=0.7)
        return img

    def wheat_mask(self, t):
        im, (ox, oy) = self.lay["wheat_%02d" % (int(t * fb.WHEAT_F) % fb.WHEAT_F)]
        m = np.zeros((H, W))
        a = np.asarray(im.getchannel("A")).astype(np.float64) / 255
        m[oy:oy + a.shape[0], ox:ox + a.shape[1]] = a[:H - oy, :W - ox]
        return m

    def frame(self, look, i):
        t = i / N
        amb, (sx, sy, scol, ss, reach), lamps = FARM_LOOKS[look]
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
            c = {"day": (200, 200, 205), "dawn": (190, 170, 180), "dusk": (150, 120, 130), "night": (90, 96, 120)}[look]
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
        elif look != "dawn":  # fireflies from dusk
            r = random.Random(8)
            for _ in range(22 if look == "night" else 10):
                x0, y0, ph = r.uniform(20, W - 20), r.uniform(HZ, H - 18), r.uniform(0, 1)
                x, y = x0 + 6 * math.sin(TAU * (t + ph)), y0 + 3 * math.sin(TAU * (t * 2 + ph))
                b = math.sin(TAU * (t * 2 + ph))
                if b > 0.2:
                    d.point((x, y), fill=(255, 250, 150) if b > 0.7 else (190, 200, 90))


def frames(sid, look):
    """The loop's N frames for "husbandry", "farming" or "cooking" (living_pantry.py) at a look (edges feathered)."""
    if sid == "husbandry":
        from . import living_barn  # drawn on first use, as the rooms below
        return living_barn.frames(look)
    if sid == "farming":
        farm = _FARM[0] if _FARM else _FARM.append(_Farm()) or _FARM[0]
        return [farm.frame(look, i) for i in range(N)]
    if sid == "cooking":
        from . import living_pantry  # drawn on first use (its base is drawn at import)
        return living_pantry.frames(look)
    if sid == "crafting":
        from . import living_crafting  # the same, workshop.py's workshop
        return living_crafting.frames(look)
    if sid == "inscription":
        from . import living_inscription  # library.py's library
        return living_inscription.frames(look)
    raise KeyError(sid)


_FARM = []


def extra(sid):
    """BackdropFx extras over the looks: the swallow in Husbandry's barn."""
    if sid != "husbandry":
        return None
    from . import living_barn
    return living_barn.extra()
