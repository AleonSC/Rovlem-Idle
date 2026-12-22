"""The "living light" redraws of Farming and Husbandry (and Cooking, living_pantry.py, and Crafting, living_crafting.py) (Settings → Living light backdrops; mockups/farming-full and
mockups/husbandry-full): the scene redrawn whole, keeping today's art exactly (farm_backdrop.py's layers, barn.py's
barn and animals), but drawn unlit and lit per pixel by its own light sources for the hour, then ordered-dithered per
channel, like the other living light backdrops.

Both follow the time of day, so each has a 48-frame loop per look (DayLight: night, dawn, day, dusk):
"<skill>_living_<look>" (BackdropFx). SkillPanel.Living (LivingLooks.cs) cross-fades the two looks the hour falls
between, on one clock. Husbandry's cat and swallow stay walkers over them ("husbandry_living_extra", daytint as today).
- husbandry: the barn lit by the doorway (its glow over the aisle and walls), the window shafts breathing and pooling
  on the straw, the lanterns flickering from dusk to dawn, dust glinting in the shafts, flies round the cows and pigs.
- farming: the land lit by the sun (or moon) where it stands for the look, cloud shadows sliding by day, a gust of
  light in the wheat, the windows and gate lantern after dusk, dawn mist; the sky with the sun's glow and rays; smoke,
  pollen and butterflies by day, fireflies at night. Today's moving parts (sails, vane, wheat, scarecrow, hens, owl)
  move in the loop; the visitors (cow, crow, flock, shooting star) are left to the still scene.
Drawn with only + - * / sqrt floor on numpy (backdrop_styles' dsin, datan2), so the art check matches on any CPU."""

import math
import random

import numpy as np
from PIL import Image, ImageDraw

from . import barn
from . import farm_backdrop as fb
from .backdrop_kit import finish
from .backdrop_styles import BAYER, datan2, dsin

N, FPS = 48, 12
TAU = math.tau
W, H, HZ, FLOOR = 432, 150, fb.HZ, barn.FLOOR
LOOK_NAMES = ("night", "dawn", "day", "dusk")  # DayLight.Night .. Dusk
SKILLS = ("husbandry", "farming", "cooking", "crafting", "inscription")
YY, XX = np.mgrid[0:H, 0:W].astype(np.float64)
D = np.tile(BAYER - 0.5, (H // 4 + 1, W // 4 + 1))[:H, :W][..., None]
CHIMNEY = (406, 74)
# husbandry: look -> hour, ambient (rgb), the daylight's colour and strength through the door and windows, lanterns
BARN_LOOKS = {
    "night": (23.0, (0.44, 0.47, 0.66), (0.55, 0.62, 0.95), 0.35, 1.0),
    "dawn": (6.5, (0.70, 0.60, 0.64), (1.0, 0.74, 0.66), 0.65, 0.45),
    "day": (12.0, (0.92, 0.88, 0.82), (1.0, 0.93, 0.74), 1.0, 0.0),
    "dusk": (19.0, (0.66, 0.55, 0.54), (1.0, 0.62, 0.40), 0.75, 0.85),
}
# farming: look -> ambient (rgb), the sun or moon (x, y, colour, strength, reach), lamps
FARM_LOOKS = {
    "night": ((0.34, 0.38, 0.58), (110, 26, (0.6, 0.7, 1.0), 0.35, 200), 1.0),
    "dawn": ((0.74, 0.64, 0.68), (360, 80, (1.0, 0.72, 0.56), 0.85, 230), 0.35),
    "day": ((1.0, 1.0, 0.96), (338, 22, (1.0, 0.92, 0.7), 0.6, 280), 0.0),
    "dusk": ((0.62, 0.50, 0.52), (168, 74, (1.0, 0.58, 0.3), 1.0, 230), 0.7),
}


def _barn_scene(t):
    """The barn unlit at loop time t, with the pens' animals in it."""
    rng = random.Random("husbandry")
    img = barn._back(rng)
    front = barn._front(rng)
    for _name, _box, draw in barn.PENS:
        draw(ImageDraw.Draw(img), t)
    img.alpha_composite(front)
    barn._lanterns(img, 0.0)  # the lanterns themselves, unlit: the light below lights them
    return img


def _barn_outside(look):
    o = Image.new("RGBA", (W, H))
    barn._outside(o, BARN_LOOKS[look][0], barn.look_at(BARN_LOOKS[look][0]))
    return o


def _barn_light(look, t):
    """The light at each pixel (rgb multiplier), and how much of it is the daylight shafts (for the dust)."""
    _h, amb, sun, s, lamp = BARN_LOOKS[look]
    sun, amb = np.array(sun), np.array(amb)
    shafts = np.zeros((H, W))
    for (wx0, wy0), lean, ph in zip(barn.WINDOWS, (26, -26), (0.0, 0.4)):
        k = np.clip((YY - wy0) / (FLOOR - wy0), 0, 1)
        half = 6 + 3 * k
        beam = np.clip(1 - np.abs(XX - (wx0 + 6 + lean * k)) / half, 0, 1) * (YY >= wy0) * (YY <= FLOOR + 2)
        shafts += beam * (0.55 + 0.15 * math.sin(TAU * (t + ph))) * (1.1 - k * 0.4)
        px, py = (XX - wx0 - 6 - lean) / 18, (YY - FLOOR) / 5
        shafts += np.clip(1 - np.sqrt(px * px + py * py), 0, 1) * 0.8
    x0, y0, x1, y1 = barn.DOOR
    cx = (x0 + x1) / 2
    k = np.clip((YY - (FLOOR - 8)) / (H - FLOOR + 8), 0, 1)
    spill = np.clip(1 - np.abs(XX - cx) / ((x1 - x0) / 2 + 20 * k), 0, 1) * (YY >= FLOOR - 8)
    shafts += spill * (0.8 + 0.08 * math.sin(TAU * t * 2))
    dx, dy = (XX - cx) / 150, (YY - (y0 + y1) / 2) / 90
    door = np.clip(1 - np.sqrt(dx * dx + dy * dy), 0, 1)               # the doorway lights the barn around it
    L = amb[None, None] + ((shafts * 1.1 + door * door * 0.45) * s)[..., None] * sun[None, None]
    if lamp:
        for i, (lx, ly) in enumerate(barn.LANTERNS):
            f = 1 + 0.07 * math.sin(TAU * (t * 3 + i * 0.3)) + 0.05 * math.sin(TAU * (t * 7 + i))
            ddx, ddy = (XX - lx) / 80, (YY - ly - 16) / 70
            p = np.clip(1 - np.sqrt(ddx * ddx + ddy * ddy), 0, 1)
            L = L + (p * p * lamp * f * 1.0)[..., None] * np.array([1.0, 0.7, 0.38])
            near = np.clip(1 - np.sqrt((XX - lx) ** 2 + (YY - ly - 15) ** 2) / 6, 0, 1)
            L = L + (near * lamp * 2.5)[..., None] * np.array([1.0, 0.85, 0.5])  # the glass itself
    return L, shafts * s


def _barn_frame(look, i, out_img):
    t = i / N
    base = finish(_barn_scene(t))
    alpha = base.getchannel("A")
    alb = np.asarray(base.convert("RGB")).astype(np.float64)
    L, sh = _barn_light(look, t)
    rgb = alb * L
    o = finish(out_img)  # the yard and sky, lit by the sky, as today
    oa = np.asarray(o.getchannel("A")).astype(np.float64)[..., None] / 255
    rgb = rgb * (1 - oa) + np.asarray(o.convert("RGB")).astype(np.float64) * oa
    x = np.clip(rgb, 0, 255) / 255 * 11 + D
    img = Image.fromarray((np.clip(np.floor(x + 0.5), 0, 11) * 255 / 11).astype(np.uint8), "RGB").convert("RGBA")
    d = ImageDraw.Draw(img)
    col = tuple(int(255 * v) for v in BARN_LOOKS[look][2])
    r = random.Random(6)  # dust and chaff drifting; seen where a shaft catches it
    for _ in range(120):
        x0, y0, sp = r.uniform(10, W - 10), r.uniform(20, FLOOR), r.choice([1, 1, 2])
        y = 20 + (y0 - 20 + sp * 18 * t * 4) % (FLOOR - 20)
        xx = x0 + 5 * math.sin(TAU * t * sp + y0)
        tw = 0.5 + 0.5 * math.sin(TAU * (t * 3 + y0))
        if sh[int(y), int(xx) % W] > 0.25 and tw > 0.3:
            d.point((xx, y), fill=col if tw > 0.75 else (200, 170, 120))
    for fx, fy, n in ((50, 104, 3), (160, 112, 3)):  # flies round the cows and pigs
        for k in range(n):
            a = TAU * (t * (3 + k) + k / n)
            d.point((fx + 14 * math.cos(a) + 3 * math.sin(a * 3), fy + 5 * math.sin(a * 2)), fill=(30, 26, 22))
    img.putalpha(alpha)
    return img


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
        o = _barn_outside(look)
        return [_barn_frame(look, i, o) for i in range(N)]
    if sid == "farming":
        farm = _FARM[0] if _FARM else _FARM.append(_Farm()) or _FARM[0]
        return [farm.frame(look, i) for i in range(N)]
    if sid == "cooking":
        from . import living_pantry  # drawn on first use
        return living_pantry.frames(look)
    if sid == "crafting":
        from . import living_crafting  # drawn on first use (its base is drawn at import), workshop.py's workshop
        return living_crafting.frames(look)
    if sid == "inscription":
        from . import living_inscription  # library.py's library
        return living_inscription.frames(look)
    raise KeyError(sid)


_FARM = []


def extra(sid):
    """BackdropFx extras over the looks: Husbandry's cat and swallow (walkers, tinted by the hour as today)."""
    if sid != "husbandry":
        return None
    fx = barn.fx()
    return {"walkers": fx["walkers"], "daytint": fx["daytint"]}
