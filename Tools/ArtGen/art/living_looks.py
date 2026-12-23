"""The "living light" redraw of Husbandry (Settings → Living light backdrops; mockups/husbandry-full): the scene redrawn
whole, keeping today's art exactly (barn.py's barn and animals), but drawn unlit and lit per pixel by its own light
sources for the hour, then ordered-dithered per channel, like the other living light backdrops. frames() also hands out
the other skills' whose living light follows the time of day: Farming (living_farm.py), Cooking (living_pantry.py),
Crafting (living_crafting.py) and Inscription (living_inscription.py).

Each has a 48-frame loop per look (DayLight: night, dawn, day, dusk): "<skill>_living_<look>" (BackdropFx).
SkillPanel.Living (LivingLooks.cs) cross-fades the two looks the hour falls between, on one clock. Husbandry's cat and
swallow stay walkers over them ("husbandry_living_extra", daytint as today).
- husbandry: the barn lit by the doorway (its glow over the aisle and walls), the window shafts breathing and pooling
  on the straw, the lanterns flickering from dusk to dawn, dust glinting in the shafts, flies round the cows and pigs.
Drawn with only + - * / sqrt floor on numpy, so the art check matches on any CPU."""

import math
import random

import numpy as np
from PIL import Image, ImageDraw

from . import barn
from .backdrop_kit import finish
from .backdrop_styles import BAYER

N, FPS = 48, 12
TAU = math.tau
W, H, FLOOR = 432, 150, barn.FLOOR
LOOK_NAMES = ("night", "dawn", "day", "dusk")  # DayLight.Night .. Dusk
SKILLS = ("husbandry", "farming", "cooking", "crafting", "inscription")
YY, XX = np.mgrid[0:H, 0:W].astype(np.float64)
D = np.tile(BAYER - 0.5, (H // 4 + 1, W // 4 + 1))[:H, :W][..., None]
# husbandry: look -> hour, ambient (rgb), the daylight's colour and strength through the door and windows, lanterns
BARN_LOOKS = {
    "night": (23.0, (0.44, 0.47, 0.66), (0.55, 0.62, 0.95), 0.35, 1.0),
    "dawn": (6.5, (0.70, 0.60, 0.64), (1.0, 0.74, 0.66), 0.65, 0.45),
    "day": (12.0, (0.92, 0.88, 0.82), (1.0, 0.93, 0.74), 1.0, 0.0),
    "dusk": (19.0, (0.66, 0.55, 0.54), (1.0, 0.62, 0.40), 0.75, 0.85),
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


def frames(sid, look):
    """The loop's N frames for a skill of SKILLS at a look (edges feathered)."""
    if sid == "husbandry":
        o = _barn_outside(look)
        return [_barn_frame(look, i, o) for i in range(N)]
    if sid == "farming":
        from . import living_farm  # its own redraw, on the trees' kit
        return living_farm.frames(look)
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


def extra(sid):
    """BackdropFx extras over the looks: Husbandry's cat and swallow (walkers, tinted by the hour as today)."""
    if sid != "husbandry":
        return None
    fx = barn.fx()
    return {"walkers": fx["walkers"], "daytint": fx["daytint"]}
