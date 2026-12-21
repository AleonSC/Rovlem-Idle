"""Farming's "living light" layers (Settings → Living light backdrops; mockups/farming-detailed): the farm stays exactly
as farm_backdrop.py draws it, and FarmBackdrop.cs lays these over it while the setting is on. All are white or one
colour in dithered alpha steps (the living light look), tinted and faded by FarmBackdrop for the hour:
  rays_<00..11>         the sun's glow and soft rays fanning out, breathing and turning a little (centred on the sun)
  shade                 cloud shadows over the fields, a strip FarmBackdrop slides along (tiles every SHADE_TILE px)
  wheatlight_<00..31>   a gust of light rolling through the wheat with the wind, frame for frame with wheat_<00..31>
  pools                 the lit windows' and the gate lantern's pools of light (faded in with the lamps)
  mote                  a mote of pollen in the sun (FarmBackdrop drifts a few)
  butterfly_<0..1>_<0..1>  two butterflies, wings up and down
Drawn with only + - * / sqrt floor (backdrop_styles' dsin and datan2), so the art check matches on any CPU."""

import math

import numpy as np
from PIL import Image, ImageDraw

from .backdrop_kit import H, W
from .backdrop_styles import BAYER, datan2, dsin

TAU = math.tau
RAYS_F = 12            # FarmBackdrop.RaysFrames (a 4 s loop)
RAYS_W, RAYS_H = 360, 240
SHADE_TILE = 144       # FarmBackdrop.ShadeTile: the shadows repeat every this many px
SHADE_Y = 96           # the strip's top: the horizon (the hills keep their light)
LEVELS = 6             # alpha steps


def _dither(a, w, h, top=255):
    """Alpha 0..1 to LEVELS dithered steps."""
    d = np.tile(BAYER - 0.5, (h // 4 + 1, w // 4 + 1))[:h, :w]
    return (np.clip(np.floor(a * LEVELS + 0.5 + d), 0, LEVELS) * top / LEVELS).astype(np.uint8)


def _rgba(a, w, h, rgb=(255, 255, 255), top=255):
    img = Image.new("RGBA", (w, h), tuple(rgb) + (0,))
    img.putalpha(Image.fromarray(_dither(a, w, h, top), "L"))
    return img


def rays(f):
    """The sun's glow and rays, centred in a RAYS_W x RAYS_H box."""
    t = f / RAYS_F
    yy, xx = np.mgrid[0:RAYS_H, 0:RAYS_W].astype(np.float64)
    dx, dy = xx - RAYS_W / 2, (yy - RAYS_H / 2) * 1.3
    dist = np.sqrt(dx * dx + dy * dy)
    glow = np.clip(1 - dist / (RAYS_H * 0.62), 0, 1)
    glow = glow * glow
    ang = datan2(dy, dx)
    ray = np.clip(dsin(ang * 14 + dsin(ang * 5 + TAU * t) * 0.8) * 0.5 + 0.3, 0, 1)
    ray = ray * np.clip(1 - dist / (RAYS_H * 0.75), 0, 1) * (0.8 + 0.2 * math.sin(TAU * t))
    return _rgba(np.clip(glow * 0.55 + ray * 0.45, 0, 1), RAYS_W, RAYS_H)


def shade():
    """Soft cloud shadows over the fields, SHADE_TILE px across a repeat, wide enough to slide a whole tile."""
    w, h = W + SHADE_TILE, H - SHADE_Y
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    sh = dsin(xx * TAU / SHADE_TILE + dsin(yy * 0.09 + dsin(xx * TAU / SHADE_TILE * 2) * 0.8) * 1.2) * 0.5 + 0.5
    a = np.clip((sh - 0.5) * 2.2, 0, 1) * np.clip(yy / 10, 0, 1)
    return _rgba(a, w, h, (20, 30, 60), 120)


def wheatlight(frames):
    """frames: the wheat_<nn> layers (image, offset). A gust of light following the wind's gusts in the wheat."""
    out = []
    for f, (img, off) in enumerate(frames):
        w, h = img.size
        u = f / len(frames)
        xx = np.mgrid[0:h, 0:w][1].astype(np.float64) + off[0]
        g = dsin(xx * 0.035 + TAU * 3 * u) * 0.5 + 0.5               # the wind's gusts (farm_backdrop.wheat)
        a = np.asarray(img.getchannel("A")).astype(np.float64) / 255 * g * g * g
        out.append((_rgba(a, w, h, top=200), off))
    return out


def pools(windows, lantern):
    """Dithered pools of lamplight round the windows and the lantern."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
    a = np.zeros((H, W))
    for x0, y0, x1, y1 in windows:
        p = np.clip(1 - np.sqrt((xx - (x0 + x1) / 2) ** 2 + ((yy - (y0 + y1) / 2) * 1.5) ** 2) / 22, 0, 1)
        a += p * p * 0.5
    p = np.clip(1 - np.sqrt((xx - lantern[0]) ** 2 + ((yy - lantern[1]) * 1.5) ** 2) / 34, 0, 1)
    a += p * p * 0.75
    img = _rgba(np.clip(a, 0, 1), W, H, (255, 180, 90), 170)
    box = img.getchannel("A").getbbox()
    return img.crop(box), (box[0], box[1])


def mote():
    img = Image.new("RGBA", (1, 1), (255, 246, 205, 255))
    return img


def butterfly(k, up):
    img = Image.new("RGBA", (3, 3), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    wing = ((250, 236, 120, 255), (250, 250, 250, 255))[k]
    d.point((1, 1), fill=(60, 40, 30, 255))
    y = 0 if up else 1
    d.point((0, y), fill=wing)
    d.point((2, y), fill=wing)
    return img


def layers(lay, windows, lantern):
    """name -> (image, offset), as farm_backdrop.layers() gives (lay: those, for the wheat frames)."""
    out = {}
    for f in range(RAYS_F):
        out["rays_%02d" % f] = (rays(f), (-RAYS_W // 2, -RAYS_H // 2))
    out["shade"] = (shade(), (0, SHADE_Y))
    names = sorted(n for n in lay if n.startswith("wheat_"))
    for n, l in zip(names, wheatlight([lay[n] for n in names])):
        out["wheatlight_" + n[6:]] = l
    out["pools"] = pools(windows, lantern)
    out["mote"] = (mote(), (0, 0))
    for k in (0, 1):
        for up in (0, 1):
            out["butterfly_%d_%d" % (k, up)] = (butterfly(k, up), (-1, -1))
    return out
