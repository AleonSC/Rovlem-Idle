"""Crafting's backdrop: a carver's and leatherworker's workshop through the day (mockup "Crafting skill background
mockup", approved by the owner). Plank walls, drying herbs, a window onto hills and a windmill, a hide stretched on a
frame, a pegboard of tools, shelves of pots, glass and cloth, a hanging lantern, a spinning wheel and wool basket, the
workbench with a vise, a half-carved bow and a totem, a barrel of staves and bows, a rug.

Day and night by the window alone, by the same rules as the library (library.py Light, FRAMES; WindowLight.cs): the
sky's looks, the sun or crescent moon rising behind the left of the sill, arcing over and setting behind the right,
one shaft of light per pane leaning away from it (right in the morning, straight down at noon, left in the evening)
and fading as it sinks behind the sill, and the room dimming at night while the lantern and candles take over:
BackdropLight/crafting_<nn>, built by backdrops.py.

The cat that walks round it is workshop_cat.py. Props are traced from the mockup (workshop_props.py) and placed here."""

import math
import random

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

from .core import hexc
from .library import Light, NOON, frame_hour
from .workshop_props import PROPS

FLOOR = 128
WIN = (70, 22, 114, 68)  # the window's glass: x0, y0, x1, y1 (two panes either side of the mullion at 91-93)
DARKEN = (0.64, 0.9)  # brightness, colour before backdrop_kit.finish brightens: as calm as the other scenes
# Where each prop of workshop_props.PROPS goes: its mockup coordinates moved by (dx, dy). Props standing on the floor
# are cut at it.
PLACE = {
    "herbs": (32, -2), "hide": (32, -10), "pegboard": (40, -12), "shelves": (62, -8), "lantern": (22, -3),
    "wheel": (14, -32), "bench": (44, -24), "barrel": (82, -32), "frame": (32, -10), "sill": (32, -10),
}
LIGHTS = [(272, 21, 1.6), (280, 76, 0.9), (108, 60, 0.75)]  # lantern, bench candle, sill candle: x, y, size


def _prop(img, name, still=True, at=None, floor=FLOOR):
    """Draws a prop where PLACE puts it, or moved by `at` (dx, dy) and cut at `floor` (living_tall.py's upright room)."""
    dx, dy = PLACE[name] if at is None else at
    FLOOR = floor  # noqa: N806
    d = ImageDraw.Draw(img)
    for sh in PROPS[name]:
        kind = sh[0]
        if not still and name == "wheel" and (kind == "line" or sh[1:3] == (28, 124)):
            continue  # the spokes and hub turn (living_crafting.py)
        if kind == "rect":
            x, y, w, h, col = sh[1:6]
            a = sh[6] if len(sh) > 6 else 1
            y1 = min(y + dy + h, FLOOR) if y + dy < FLOOR else y + dy + h
            _fill(img, [x + dx, y + dy, x + dx + w - 1, y1 - 1], col, a)
        elif kind == "poly":
            pts, col, a = sh[1], sh[2], sh[3]
            layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ImageDraw.Draw(layer).polygon([(px + dx, py + dy) for px, py in pts], fill=hexc(col)[:3] + (int(255 * a),))
            img.alpha_composite(layer)
        elif kind == "box":
            x, y, w, h, col, sw = sh[1:7]
            d.rectangle([x + dx, y + dy, x + dx + w - 1, y + dy + h - 1], outline=hexc(col), width=max(1, int(sw)))
        elif kind == "ring":
            cx, cy, r, col, sw = sh[1:6]
            d.ellipse([cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r], outline=hexc(col), width=max(1, int(round(sw))))
        elif kind == "line":
            pts, col, sw = sh[1], sh[2], sh[3]
            d.line([(px + dx, py + dy) for px, py in pts], fill=hexc(col), width=max(1, int(round(sw))))
        elif kind == "holes":
            x, y, w, h = sh[1:5]
            for yy in range(y + 2, y + h, 6):
                for xx in range(x + 2, x + w, 6):
                    d.point((xx + dx, yy + dy), fill=hexc("#8a5c30"))
        d = ImageDraw.Draw(img)


def _fill(img, box, col, a=1):
    if a >= 1:
        ImageDraw.Draw(img).rectangle(box, fill=hexc(col))
        return
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).rectangle(box, fill=hexc(col)[:3] + (int(255 * a),))
    img.alpha_composite(layer)


RUG = (240, 131, 143, 44, 54)  # its middle, back and front edge, half its width at each


def rug(img, at=RUG):
    """A woven rug lying on the boards, seen from above the bench: wider towards you, a dark border, a cream line, a
    row of diamonds round a medallion, fringed ends, and a shadow under its front edge
    (craft_strip.py's workshop has the same one)."""
    cx, y0, y1, back, front = at
    d = ImageDraw.Draw(img)
    red, deep, light, cream, blue, gold = [hexc(c) for c in ("#8e2f2b", "#5e1d20", "#a8443a", "#dcc08c", "#33536f", "#d9a24a")]
    rows = y1 - y0
    d.line([cx - front, y1 + 1, cx + front, y1 + 1], fill=hexc("#1c110a"))
    for y in range(y0, y1 + 1):
        t = (y - y0) / rows
        half = back + (front - back) * t
        v = abs(2 * t - 1)  # 0 along its middle, 1 at the back and front edges
        x0, x1 = int(round(cx - half)), int(round(cx + half))
        for x in range(x0, x1 + 1):
            u = abs(x - cx) / half  # 0 in the middle, 1 at the ends
            ends = (1 - u) * 48  # px in from the end, at the rug's own width
            if v > 0.95 or ends < 1.5:
                col = deep
            elif v > 0.78 or ends < 3:
                col = cream if (x + y) % 6 else gold
            elif v > 0.6 or ends < 5.5:
                col = blue
            else:
                w = u * 48
                k = (w - 14) % 12  # diamonds a dozen px apart, either side of the medallion
                away = abs(k - 6) / 5 + v / 0.62
                mid = w / 11 + v / 0.66
                if mid < 1:
                    col = gold if mid < 0.32 else blue if mid < 0.62 else cream if mid < 0.8 else deep
                elif 14 <= w < 38 and away < 1:
                    col = gold if away < 0.45 else deep
                else:
                    col = light if (x + 2 * y) % 5 == 0 else red  # the weave
            d.point((x, y), fill=col)
        if y % 2 == 0:  # the fringe
            for x in (x0 - 2, x0 - 1, x1 + 1, x1 + 2):
                d.point((x, y), fill=cream)


def _room(W, H, still=True):
    """Everything that doesn't change with the hour, at the mockup's colours (still=False: without what moves in
    living_crafting.py, the lantern and the wheel's spokes)."""
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)
    rng = random.Random(5)
    for x in range(0, W, 16):  # planks, alternating tones, with grain, knots and nails
        tone = ("#744c2c", "#684226")[(x // 16) % 2]
        d.rectangle([x, 0, x + 15, FLOOR], fill=hexc(tone))
        d.line([x, 0, x, FLOOR], fill=hexc("#8a5c36" if (x // 16) % 2 == 0 else "#7a5030"))
        d.line([x + 15, 0, x + 15, FLOOR], fill=hexc("#2e1d10"))
        for _ in range(2):
            gx, gy = x + rng.randint(3, 12), rng.randint(12, FLOOR - 40)
            d.line([gx, gy, gx, gy + rng.randint(18, 36)], fill=hexc("#634026"))
        if rng.random() < 0.5:
            kx, ky = x + rng.randint(4, 10), rng.randint(20, FLOOR - 20)
            d.rectangle([kx, ky, kx + 2, ky + 1], fill=hexc("#4e321d"))
        for ny in (12, FLOOR - 8):
            d.point((x + 7, ny), fill=hexc("#9a8c7a"))
    d.rectangle([0, 0, W, 8], fill=hexc("#3a2414"))  # the beam
    d.line([0, 0, W, 0], fill=hexc("#55361f"))
    d.line([0, 7, W, 8], fill=hexc("#24160b"))
    for x in range(40, W, 80):
        d.point((x, 2), fill=hexc("#9a8c7a"))
    d.rectangle([0, FLOOR, W, H], fill=hexc("#3f2816"))  # floorboards
    d.line([0, FLOOR - 1, W, FLOOR - 1], fill=hexc("#6b4729"))
    d.line([0, FLOOR, W, FLOOR], fill=hexc("#2a1a0e"))
    for row, y in enumerate(range(FLOOR + 1, H, 6)):
        d.line([0, y, W, y], fill=hexc("#57381f"))
        d.line([0, y + 5, W, y + 5], fill=hexc("#24170c"))
        for x in range((row * 23) % 64, W, 64):
            d.line([x, y, x, y + 5], fill=hexc("#24170c"))
        for x in range((row * 37) % 50, W, 50):
            d.line([x + 6, y + 2, x + 16, y + 2], fill=hexc("#4a2f1a"))
    for name in ("herbs", "hide", "pegboard", "shelves", "wheel", "barrel", "bench", "frame", "sill", "lantern"):
        if still or name != "lantern":
            _prop(img, name, still)
    d = ImageDraw.Draw(img)
    rug(img)
    d = ImageDraw.Draw(img)
    for x, y in ((150, 136), (306, 132), (126, 140), (318, 146)):  # shavings and offcuts on the floor
        d.line([x, y, x + 2, y], fill=hexc("#e8c890"))
    return img


def _window(img, light):
    """The glass at `light`: the sky, stars at night, clouds by day, the sun or crescent moon on its arc (clipped by
    the glass, so it rises from behind the sill), the hills with a tree and a windmill, dimmer at night."""
    x0, y0, x1, y1 = WIN
    w, h = x1 - x0, y1 - y0
    win = Image.new("RGB", (w + 1, h + 1))
    d = ImageDraw.Draw(win, "RGBA")  # an RGB canvas, so what it draws blends
    for y in range(h + 1):
        t = y / h
        d.line([(0, y), (w, y)], fill=tuple(int(light.top[i] + (light.bot[i] - light.top[i]) * t) for i in range(3)) + (255,))
    night = light.dim / 70.0
    if night > 0:
        rnd = random.Random(3)
        for _ in range(11):
            d.point((rnd.randint(1, w - 1), rnd.randint(1, 24)), fill=(220, 228, 255, int(255 * night)))
    if light.sun and night < 0.5:
        a = int(255 * (1 - night * 2))
        for cx, cy in ((6, 8), (28, 16)):
            d.rectangle([cx, cy, cx + 9, cy + 1], fill=(255, 255, 255, a))
            d.rectangle([cx + 2, cy - 2, cx + 6, cy - 1], fill=(255, 255, 255, a))
            d.rectangle([cx, cy + 2, cx + 10, cy + 2], fill=(219, 233, 245, a))
    r = 4 if light.sun else 3
    ox = light.p * w
    oy = h + r - math.sin(math.pi * light.p) * (h - 3 * r)
    if light.sun:
        d.ellipse([ox - r - 2, oy - r - 2, ox + r + 2, oy + r + 2], fill=light.orb[:3] + (90,))
        d.ellipse([ox - r, oy - r, ox + r, oy + r], fill=light.orb)
    else:
        d.ellipse([ox - r, oy - r, ox + r, oy + r], fill=light.orb)
        t = min(h, max(0, oy - 1)) / h
        bite = tuple(int(light.top[i] + (light.bot[i] - light.top[i]) * t) for i in range(3)) + (255,)
        d.ellipse([ox - r + 2, oy - r - 1, ox + r + 2, oy + r - 1], fill=bite)
    d.polygon([(0, 36), (8, 32), (16, 34), (24, 29), (32, 32), (40, 30), (44, 31), (44, 46), (0, 46)], fill=hexc("#2f4a2c"))
    d.polygon([(0, 40), (12, 37), (22, 39), (34, 36), (44, 38), (44, 46), (0, 46)], fill=hexc("#22381f"))
    d.rectangle([34, 24, 35, 31], fill=hexc("#3b2a1c"))  # a tree
    d.rectangle([31, 19, 38, 24], fill=hexc("#2c4a26"))
    d.rectangle([32, 17, 37, 18], fill=hexc("#2c4a26"))
    d.rectangle([10, 26, 12, 33], fill=hexc("#4a4038"))  # the windmill
    d.rectangle([9, 24, 13, 25], fill=hexc("#5a3a2a"))
    for k in range(-5, 6):
        d.point((11 + k, round(24 + k * 0.7)), fill=hexc("#8a7a64"))
        d.point((round(11 + k * 0.7), 24 - k), fill=hexc("#8a7a64"))
    if night > 0:  # the hills go dark after the sky
        d.rectangle([0, 24, w, h], fill=(6, 10, 30, int(130 * night)))
    for gx, gy, gh in ((6, 2, 8), (8, 2, 4), (28, 26, 7)):  # glints on the glass
        d.line([gx, gy, gx, gy + gh], fill=(255, 255, 255, 40))
    img.paste(win, (x0, y0))


def sill_fade(p):
    """How much of the light gets in as the sun or moon sinks behind the sill (0 at either end of its arc), so the
    shafts never jump from one side to the other when the sun and moon swap."""
    e = min(1.0, min(p, 1 - p) / 0.06)
    return e * e * (3 - 2 * e)


def _rays(img, light):
    """A shaft per pane from the glass down to the floor, leaning away from the sun or moon, a pool where it lands
    and dust drifting in it (as library.rays, softened)."""
    x0, y0, x1, y1 = WIN
    rgb = light.ray
    k = light.k * sill_fade(light.p)
    if k <= 0.01:
        return
    floor_y = FLOOR + 8
    drop = floor_y - y0
    dx = drop * 0.9 * (0.5 - light.p) * 2
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    w = x1 - x0
    d.polygon([(x0, y1), (x1, y1), (x1 + dx * (floor_y - y1) / drop + w * 0.5, floor_y), (x0 + dx * (floor_y - y1) / drop - w * 0.5, floor_y)],
              fill=rgb + (int(20 * k),))  # a faint glow round both
    for a, b, alpha in ((0.0, 0.47, 70), (0.53, 1.0, 62)):
        ax, bx = x0 + w * a, x0 + w * b
        sp = (bx - ax) * 0.6
        t = (y1 - y0) / drop  # start at the sill: the glass shows its own light
        top_a, top_b = ax + dx * t - sp * t, bx + dx * t + sp * t
        d.polygon([(top_a, y1), (top_b, y1), (bx + dx + sp, floor_y), (ax + dx - sp, floor_y)], fill=rgb + (int(alpha * k),))
    cx = (x0 + x1) / 2 + dx
    pw = w * 1.1
    d.ellipse([cx - pw, floor_y - 5, cx + pw, floor_y + 4], fill=rgb + (int(46 * k),))
    layer = layer.filter(ImageFilter.GaussianBlur(1.4))
    img.alpha_composite(layer)
    d = ImageDraw.Draw(img)
    rnd = random.Random(17)
    for _ in range(16):
        t = rnd.random()
        if t < (y1 - y0) / drop:
            continue
        x = x0 + rnd.random() * w + dx * t + (rnd.random() - 0.5) * w * 0.8 * t
        d.point((int(x), int(y0 + t * drop)), fill=rgb + (min(255, int(170 * k)),))


def _lamps(img, light):
    """The lantern and candles glow, brighter as the light outside goes."""
    lamp = 0.3 + 0.7 * light.dim / 70.0
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for cx, cy, s in LIGHTS:
        for r, a in ((46, 9), (30, 14), (18, 22), (8, 34)):
            r = r * s
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 170, 80, int(a * lamp)))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(6)))


def backdrop(hour, W, H):
    """The workshop at an hour, before backdrop_kit.finish (the base is noon; the others differ in the window, its
    light, the lamps and the room's dimming at night)."""
    light = Light(hour)
    img = _room(W, H)
    img = ImageEnhance.Color(ImageEnhance.Brightness(img).enhance(DARKEN[0])).enhance(DARKEN[1])
    if light.dim:  # the room dims with the light outside
        img.alpha_composite(Image.new("RGBA", (W, H), (8, 10, 30, int(light.dim * 1.6))))
    _window(img, light)
    _rays(img, light)
    _lamps(img, light)
    return img


def noon(W, H):
    return backdrop(frame_hour(NOON), W, H)


def sheet():
    """The noon scene and the cat's clips under it (for the owner), at 3x."""
    from . import workshop_cat
    from .backdrop_kit import finish
    cats, _ = workshop_cat.sheet()
    img = Image.new("RGBA", (max(432, cats.width), 156 + cats.height), hexc("#12100e"))
    img.alpha_composite(finish(noon(432, 150)), (0, 0))
    img.alpha_composite(cats, (0, 156))
    return img.resize((img.width * 3, img.height * 3), Image.NEAREST)
