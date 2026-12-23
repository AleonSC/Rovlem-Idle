"""The title screen's scene (MenuScene.cs, mockups/menu-rework): the adventurer's strip shown taller than the 72 rows it was
drawn for, on one pixel grid.

- tops(fx): what rises past the top of a place's land, per look: more ceiling, more leaves, more of a sky of its own, the rest
  of a dome cut off by the strip. A "top" line in the land's own spec ("roof": it covers the sky), which only a taller
  view reads (BackdropFx.cs).
- fx(): "menu_grass" and "menu_grass_portrait", grass close to the camera, dark, higher away from the adventurer.
- build(): Art/MenuScene: birds, the sun's rays, the shadow at a tree's or bench's foot, the dark corners. White parts are tinted in game.
Only + - * / sqrt floor on numpy and python's math, so the art check matches on any CPU."""
import math
import os

import numpy as np
from PIL import Image

from .backdrop_styles import BAYER
from .city_gate import rnd
from .core import ART

TAU = math.tau
X0, W, UP = 280, 400, 48  # the part of a strip the widest screens show, and the rows added over it
LOOKS = ("night", "dawn", "day", "dusk")
ROOMS = ("fletchery", "kitchen", "library", "smithy", "workshop", "transmute_", "distill_")  # a ceiling lost in the dark, with beams
CROWNS = ("cast_quicken_roots", "spot_sturgeon_falls")  # what sticks out is leaves: round, not pointed
COVERED = .5  # of the top row: more than this is a roof, less is things that stick out


def _bayer(h, w):
    return np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]


def _steps(rgb, step=8.0):
    """Ordered dither, `step` between shades."""
    return np.clip(np.floor(rgb / step + _bayer(*rgb.shape[:2])[..., None]) * step, 0, 255)


def _smooth(row, k):
    """A row of colours averaged over k px each way."""
    pad = np.pad(row, ((k, k), (0, 0)), "edge")
    return sum(pad[i:i + len(row)] for i in range(2 * k + 1)) / (2 * k + 1)


def _room(im):
    """Rafters going up into the dark."""
    wall, dark = _smooth(im[:4, :, :3].mean(0), 8), np.array((10.0, 7.0, 6.0))
    out = np.zeros((UP, W, 3))
    for y in range(UP):
        k = max(0.0, 1 - (UP - 1 - y) / 26)  # how much of the room's light still reaches here
        out[y] = dark + (wall * .62 - dark).clip(0) * k * k
    for bx in range(10, W, 52):
        out[:, bx:bx + 5] = out[:, bx:bx + 5] * .55
        out[:, bx + 4] = out[:, bx + 4] * 1.9 + 3
    return _steps(out, 6.0)


def _canopy(im, band=11):
    """The same leaves (or rock, or trunks) over and over, darker the higher they are."""
    out, leaves = np.zeros((UP, W, 4)), im[:band + 1].copy()
    for step in (61, 97, 139, 211):  # gaps are closed with leaves from further along
        gap = leaves[..., 3] <= 127
        leaves[gap] = np.roll(im[:band + 1], step, 1)[gap]
    for up in range(1, UP + 1):
        at = up % (2 * band)
        row = at if at <= band else 2 * band - at
        out[UP - up] = im[row] if up < 4 else leaves[row]
    k = (np.arange(UP) / (UP - 1))[:, None, None]
    out[..., :3] = _steps(out[..., :3] * (.16 + .74 * k * k), 6.0)
    return out


def _sky(im):
    """Its own colours, going on up and slowly darker."""
    a = np.median(im[:3, :, :3], axis=(0, 1))
    k = (np.arange(UP) / (UP - 1))[:, None, None]
    return _steps(np.broadcast_to(a * (.72 + .28 * k), (UP, W, 3)), 6.0)


def _awning(im):
    """The ferry's striped awning, up to its ridge."""
    k = (np.arange(UP) / (UP - 1))[:, None, None]
    return _steps(im[0, :, :3][None] * (.42 + .58 * k), 6.0)


def _sticking_out(im, place):
    """Domes, roofs and trunks cut off by the top row, finished: each goes on as its edges were going."""
    out = np.zeros((UP, W, 4))
    solid = im[..., 3] > 127
    x, n = 0, 5
    while x < W:
        if not solid[0, x]:
            x += 1
            continue
        a = x
        while x < W and solid[0, x]:
            x += 1
        b = x - 1  # a run a..b of the top row
        la, lb = a, b
        while la > 0 and solid[n, la - 1]:
            la -= 1
        while lb < W - 1 and solid[n, lb + 1]:
            lb += 1
        ga, gb = min(3.0, (a - la) / n), min(3.0, (lb - b) / n)
        wide, straight = b - a + 1, ga + gb < .15 or lb - la > 3 * (b - a + 1) + 12
        trunk = straight and place.startswith("tree_")
        round_ = min(14.0, 2 + wide * .3)
        for up in range(1, UP + 1):
            if place in CROWNS:
                if up > round_:
                    break
                half = wide / 2 * math.sqrt(1 - (up / round_) * (up / round_))
                l, r = (a + b) / 2 - half, (a + b) / 2 + half
            elif trunk:
                l, r = a, b
            elif straight:  # a tower's wall for a bit, then its roof
                over = max(0.0, up - min(4, wide)) * .8
                l, r = a + over - (1 if over and wide > 5 else 0), b - over + (1 if over and wide > 5 else 0)
            else:
                g = max(ga + gb, .5) / max(ga + gb, .01)
                bow = up * g * (1 + up * .03)
                l, r = (a + ga * bow, b - gb * bow) if ga + gb else (a + .25 * up, b - .25 * up)
            if l > r + .5:
                break
            for i in range(max(0, int(math.ceil(l - .5))), min(W - 1, int(math.floor(r + .5))) + 1):
                src = im[0 if straight and not trunk else (up - 1) % 6, min(b, max(a, int(a + (i - l) / max(1.0, r - l) * (b - a) + .5)))]
                if src[3] > 127:
                    shade = .62 if straight and not trunk and up > min(4, wide) else 1.0
                    out[UP - up, i] = (src[0] * shade, src[1] * shade, src[2] * shade, 255)
    return out


def top_of(place, im):
    """What goes over a land (its first frame's middle, 72 x W RGBA): (the 48 rows above it, covers the sky), or None."""
    im = im.astype(np.float64)
    if (im[0, :, 3] > 127).mean() < COVERED:
        out = _sticking_out(im, place)
        wash = np.median(im[0], axis=0)  # a shrine's or a ritual's own light over the sky
        if wash[3] > 0:
            out[out[..., 3] == 0] = np.floor(wash)
        return (out, False) if out[..., 3].any() else None
    if place.startswith(ROOMS):
        rgb = _room(im)
    elif place == "crew_ferry":
        rgb = _awning(im)
    elif place.startswith("sail_") or place in ("starbloom_glade", "brew_starbloom_elixir", "quest_wade_reeds", "quest_stake_out", "div_vents", "div_rift", "div_hill"):
        rgb = _sky(im)
    else:
        return _canopy(im), True
    return np.concatenate([rgb, np.full((UP, W, 1), 255.0)], 2), True


def _still(spec):
    im = Image.new("RGBA", (960, 72))
    for _, x, y, _, frames, *_ in spec["loops"]:
        f = Image.new("RGBA", im.size)
        f.paste(frames[0], (x, y))
        im.alpha_composite(f)
    return np.asarray(im)[:, X0:X0 + W]


def tops(fx):
    """Adds a "tops" entry to every land in fx that reaches its top row."""
    for sid, spec in fx.items():
        place, _, look = sid[len("farmstrip_"):].rpartition("_living_")
        if not sid.startswith("farmstrip_") or not place or not spec.get("loops"):  # (the farm's own plots have no place)
            continue
        made = top_of(place, _still(spec)) if look in LOOKS else None
        if made:
            spec["tops"] = [("roof" if made[1] else "top", "top_" + place + "_" + look, X0, -UP, [Image.fromarray(made[0].astype(np.uint8), "RGBA")])]


def mine_top(rock):
    """The same for the mine: every rock's wall has the same roof."""
    out = _room(np.asarray(rock.convert("RGBA")).astype(np.float64)[4:, X0:X0 + W])
    return ("roof", "top_mine", X0, -UP, [Image.fromarray(np.dstack([out, np.full((UP, W), 255.0)]).astype(np.uint8), "RGBA")])


def open_top(rock, still):
    """...but a quest step's rock lies under its own sky (quest_strip.py)."""
    out = _sky(np.asarray(still.convert("RGBA")).astype(np.float64)[:, X0:X0 + W])
    return ("roof", "top_" + rock, X0, -UP, [Image.fromarray(np.dstack([out, np.full((UP, W), 255.0)]).astype(np.uint8), "RGBA")])


# ------------------------------------------------------------------------------------------------ in front

GRASS_H, GRASS_N, GRASS_FPS = 22, 24, 6
GRASS_TINT = ["#111b3c", "#4a3a50", "#235230", "#4c2234"]  # the lit tips; the rest of a blade is a good deal darker


def _grass(w, at, ramp, i):
    """at: where the adventurer stands; ramp: how soon it grows up away from them."""
    im = np.zeros((GRASS_H, w, 4))
    for x in range(-3, w + 3):
        e = min(1.0, max(0.0, (abs(x - at) - 26) / ramp))
        base = 3 + e * 4 + 1.1 * math.sin(x * .09) + .6 * math.sin(x * .23 + 2)
        tuft = math.sin(x * .37 + 1.3 * math.sin(x * .11)) > .1
        blade = 1 + rnd(x + 77) * (4 + e * 6) if tuft and rnd(x + 5) > .3 else 0
        top, bend = min(GRASS_H, int(base + blade + .5)), math.sin(TAU * i / GRASS_N + x * .12) * 1.3 + (rnd(x + 400) - .5) * 4
        for j in range(top):
            k = (j - base) / 6 if j > base else 0
            X = x + math.floor(bend * k * k + .5)
            if 0 <= X < w:
                im[GRASS_H - 1 - j, X] = (255, 255, 255, 255) if blade > 3 and j >= top - 2 else (88, 104, 122, 255)
    return Image.fromarray(im.astype(np.uint8), "RGBA")


def fx():
    """x is measured from the middle of the screen; the adventurer stands 37 right of it (portrait: in it)."""
    out = {}
    for name, w, at, ramp in (("menu_grass", 400, 237, 54.0), ("menu_grass_portrait", 160, 80, 27.0)):
        out[name] = {"scene_w": w, "scene_h": GRASS_H, "daytint": GRASS_TINT,
                     "loops": [(name, 0, 0, GRASS_FPS, [_grass(w, at, ramp, i) for i in range(GRASS_N)])]}
    return out


# ------------------------------------------------------------------------------------------------ Art/MenuScene

BIRD_W, BIRD_H, BIRD_N = 40, 14, 8


def _birds():
    """Five in a loose V, flapping on their own beats: 8 frames side by side."""
    im = Image.new("RGBA", (BIRD_W * BIRD_N, BIRD_H))
    for f in range(BIRD_N):
        for i in range(5):
            x, y = 4 + i * 7 + (i & 1) * 3, 3 + abs(i - 2) * 3
            up = math.sin(TAU * f / BIRD_N + i * 1.7) > 0
            for dx, dy in ((0, 0), (-1, -1 if up else 0), (1, -1 if up else 0), (-2, -1 if up else 1), (2, -1 if up else 1)):
                im.putpixel((f * BIRD_W + x + dx, y + dy), (255, 255, 255, 255))
    return im


RAY_W, RAY_H, RAY_UP = 288, 120, 14


def _rays(t):
    """Soft shafts fanning down from the sun, dithered; the sun is in the middle, RAY_UP rows down."""
    a = np.zeros((RAY_H, RAY_W))
    by = _bayer(RAY_H, RAY_W)
    for y in range(RAY_H):
        for x in range(RAY_W):
            dx, dy = x - RAY_W / 2 + .5, y + .5
            d = math.hypot(dx, dy)
            if d < 7 + RAY_UP * .5:
                continue
            g = math.atan2(dy, dx)
            v = math.sin(g * 17 + t * .10) * .6 + math.sin(g * 29 - t * .16) * .4 + math.sin(g * 7 + 1) * .3
            far = min(1.0, max(0.0, 1.25 - d / 130)) * min(1.0, (RAY_H - y) / 24) * min(1.0, (RAY_W / 2 - abs(dx)) / 40)
            n = math.floor(min(1.0, max(0.0, (v - .05) * 1.5)) * 2.4 * far + by[y, x] * .98)
            a[y, x] = min(3, n) * 26
    return Image.fromarray(np.dstack([np.full((RAY_H, RAY_W, 3), 255.0), a]).astype(np.uint8), "RGBA")


def _shadow(r):
    """Under a trunk or a bench, on the ground."""
    im = Image.new("RGBA", (2 * r + 1, 5))
    for j in range(5):
        for i in range(2 * r + 1):
            d = 1 - math.hypot((i - r) / r, (j - 2) / 2.4)
            if d > 0 and d + .25 > BAYER[j % 4, i % 4]:
                im.putpixel((i, j), (8, 6, 10, 107))
    return im


def _corners(w=192, h=108):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    a, b = (xx - w * .62) / w * 1.5, (yy - h * .55) / h * 1.25
    n = np.floor(np.clip((np.sqrt(a * a + b * b) - .52) * 2.2, 0, 1) * 4 + _bayer(h, w))
    return Image.fromarray(np.dstack([np.full((h, w), 8.0), np.full((h, w), 5.0), np.full((h, w), 12.0), n * 28]).clip(0, 255).astype(np.uint8), "RGBA")


def build():
    d = os.path.join(ART, "MenuScene")
    os.makedirs(d, exist_ok=True)
    for old in os.listdir(d):  # all generated: clear renamed ones
        if old.endswith(".png"):
            os.remove(os.path.join(d, old))
    for name, im in (("birds", _birds()), ("rays_0", _rays(0)), ("rays_1", _rays(12)), ("shadow", _shadow(15)), ("shadow_wide", _shadow(20)), ("corners", _corners())):
        im.save(os.path.join(d, name + ".png"))
