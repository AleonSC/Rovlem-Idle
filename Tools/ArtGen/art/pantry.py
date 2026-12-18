"""Cooking's fancy pantry (mockups/cooking-pantry):

- the skill backdrop (Backdrops/cooking): a close-up of the pantry wall, no floor: two walnut dresser bays of
  preserves, oils, wine, cheese and bread, a ham and a copper pan hung either side of one small round window high in
  the middle, a marble counter under it with a cake under a glass dome, eggs and a cheese wheel; drawn as dark and
  calm as the forest and the mine (DARKEN) so the cards read over it;
- the animation bar (Anim/bg_cooking): cream tiles over a walnut wainscot, a shelf of preserves, copper pans, the same
  round window;
- day and night: only the round window changes (its sky, the sun or moon crossing it) and the one ray of light it
  casts, swinging with it, and the room dims a little at night. Same clock, frames and blending as Inscription's
  windows (library.py Light, FRAMES; WindowLight.cs): BackdropLight/cooking_<nn> and Anim/bglight_cooking_<nn>;
- the range the cook works at (anim.py target_clips): a cast-iron stove with a glowing firebox, an oven, a stew pot
  steaming on the back plate and its pipe; each action flares the front plate under the cook's pan and puffs steam.
"""

import math
import random

from PIL import Image, ImageDraw, ImageEnhance

from .core import OUTLINE, font, hexc, shade
from .library import Light, NOON, frame_hour

JARS = ["#9a2a2a", "#c8601a", "#d8a030", "#5a7a2a", "#7a3a6a", "#c84a5a", "#e0c060", "#6a8a3a"]
LIDS = ["#c83a3a", "#f0e8d8", "#3a6aa8", "#e0c070"]


def _mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,)


# ------------------------------------------------------------------ the round window and its ray

def oculus(img, cx, cy, r, light, frame_w=3):
    """A small round window at `light` (library.Light): the sky, the sun or crescent moon on its arc (rising from
    below the left of the ring, setting below the right, like library.window), a cross of leading, a stone ring with
    a gold keystone."""
    sky = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sky)
    for y in range(cy - r, cy + r + 1):
        sd.line([(cx - r, y), (cx + r, y)], fill=_mix(light.top, light.bot, (y - cy + r) / (2.0 * r)))
    big = r >= 8
    if not light.sun:
        rnd = random.Random(cx)
        for _ in range(6 if big else 3):
            sd.point((rnd.randint(cx - r + 1, cx + r - 1), rnd.randint(cy - r + 1, cy + r - 1)), fill=hexc("#c8d0f0"))
    rr = (3 if big else 1) if not light.sun else (3 if big else 2)
    ox = int(round(cx - r + light.p * 2 * r))
    oy = int(round(cy + r + rr - math.sin(math.pi * light.p) * (2 * r - 2 * rr)))
    if light.sun:
        sd.ellipse([ox - rr - 2, oy - rr - 2, ox + rr + 2, oy + rr + 2], fill=light.orb[:3] + (90,))
        sd.ellipse([ox - rr, oy - rr, ox + rr, oy + rr], fill=light.orb)
    else:
        sd.ellipse([ox - rr, oy - rr, ox + rr, oy + rr], fill=light.orb)
        by = min(cy + r, max(cy - r, oy))
        sd.ellipse([ox - rr + 1, oy - rr - 1, ox + rr + 1, oy + rr - 1], fill=_mix(light.top, light.bot, (by - cy + r) / (2.0 * r)))  # the bite
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    img.paste(sky, (0, 0), mask)
    d = ImageDraw.Draw(img)
    lead = hexc("#2a2420")
    d.line([(cx - r, cy), (cx + r, cy)], fill=lead)
    d.line([(cx, cy - r), (cx, cy + r)], fill=lead)
    if big:
        d.ellipse([cx - r // 2, cy - r // 2, cx + r // 2, cy + r // 2], outline=lead)
    ring = [cx - r - frame_w, cy - r - frame_w, cx + r + frame_w, cy + r + frame_w]
    d.ellipse(ring, outline=hexc("#8a7a66"), width=frame_w)
    d.ellipse(ring, outline=hexc("#4a3e34"))
    d.arc([ring[0] + 1, ring[1] + 1, ring[2] - 1, ring[3] - 1], 200, 320, fill=hexc("#b8a688"))
    kw = 2 if big else 1
    d.rectangle([cx - kw, cy - r - frame_w - 2, cx + kw, cy - r], fill=hexc("#d8b048"))  # keystone
    d.point((cx, cy - r - frame_w - 2), fill=hexc("#ffe8a0"))


def ray(img, cx, cy, r, light, floor_y, lean=0.8, motes=14, strength=1.0):
    """One soft shaft of light from the round window down to floor_y (the floor, or the pantry's counter), leaning away from the sun or moon (right in the
    morning, straight down at its height, left in the evening), a pool where it lands and dust drifting in it."""
    rgb, k = light.ray, light.k * strength
    lean *= (0.5 - light.p) * 2
    drop = floor_y - cy
    dx = drop * lean
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for wid, a in ((1.0, 22), (0.75, 26), (0.45, 34)):  # wider and fainter outside, a bright core
        tw, bw = r * wid, r * wid * 1.9
        d.polygon([(cx - tw, cy), (cx + tw, cy), (cx + dx + bw, floor_y), (cx + dx - bw, floor_y)], fill=rgb + (int(a * k),))
    pw = r * 2.4
    d.ellipse([cx + dx - pw, floor_y - 2, cx + dx + pw, floor_y + 5], fill=rgb + (int(44 * k),))
    d.ellipse([cx + dx - pw * 0.55, floor_y - 1, cx + dx + pw * 0.55, floor_y + 3], fill=rgb + (int(40 * k),))
    img.alpha_composite(layer)
    d = ImageDraw.Draw(img)
    rnd = random.Random(cx * 7 + cy)
    for _ in range(motes):
        t = rnd.random()
        x = cx + dx * t + (rnd.random() - 0.5) * r * (1.2 + 2.0 * t)
        d.point((int(x), int(cy + t * drop)), fill=rgb + (min(255, int(170 * k)),))


# ------------------------------------------------------------------ pantry pieces

def jar(d, x, base, h, w, col, lid, rng):
    """A preserve jar: glass with fruit inside, a cloth lid tied with string."""
    c = hexc(col)
    d.rectangle([x, base - h, x + w - 1, base - 1], fill=c)
    d.line([(x, base - h + 1), (x, base - 2)], fill=shade(c, 1.45))  # glass shine
    d.line([(x + w - 1, base - h), (x + w - 1, base - 1)], fill=shade(c, 0.65))
    if h > 6:
        d.point((x + 2, base - h // 2), fill=shade(c, 1.25))
    d.rectangle([x - 1, base - h - 2, x + w, base - h], fill=hexc(lid))  # cloth over the top
    d.point((x - 1, base - h + 1), fill=hexc(lid))
    d.point((x + w, base - h + 1), fill=hexc(lid))
    d.line([(x, base - h), (x + w - 1, base - h)], fill=hexc("#7a6040"))  # string


def bottle(d, x, base, h, col, w=3):
    c = hexc(col)
    n = max(1, w // 3)  # neck width
    nx = x + (w - n) // 2
    d.rectangle([x, base - h + 3 + n, x + w - 1, base - 1], fill=c)
    d.rectangle([nx, base - h, nx + n - 1, base - h + 2 + n], fill=c)
    d.rectangle([nx, base - h, nx + n - 1, base - h + n - 1], fill=hexc("#c8a060"))  # cork
    d.line([(x, base - h + 5 + n), (x, base - h + 3 + 3 * n)], fill=shade(c, 1.6))
    d.rectangle([x, base - h // 2 - 1, x + w - 1, base - h // 2 + n - 1], fill=hexc("#e8dcc0"))  # label


def cheese(d, x, base, r):
    d.ellipse([x, base - r - 2, x + 2 * r, base], fill=hexc("#e8b84a"))
    d.rectangle([x, base - r, x + 2 * r, base - 2], fill=hexc("#e8b84a"))
    d.ellipse([x, base - r - 2, x + 2 * r, base - r + 2], fill=hexc("#f6d878"))
    d.line([(x, base - 2), (x + 2 * r, base - 2)], fill=hexc("#b8862a"))
    d.polygon([(x + r, base - r), (x + 2 * r, base - r - 1), (x + 2 * r, base - r + 2)], fill=hexc("#fff0b0"))  # cut wedge


def loaf(d, x, base, w, h=6):
    d.ellipse([x, base - h, x + w, base], fill=hexc("#c8843a"))
    d.rectangle([x, base - h // 2, x + w, base - 1], fill=hexc("#c8843a"))
    for k in range(2, w - 1, 4):
        d.line([(x + k, base - h + 1), (x + k + 2, base - h + 3)], fill=hexc("#f0c070"))


def crock(d, x, base, w, h, col):
    d.rounded_rectangle([x, base - h, x + w, base - 1], 2, fill=hexc(col))
    d.line([(x + 1, base - h + 2), (x + w - 1, base - h + 2)], fill=hexc("#2a3a5a"))  # blue band
    d.rectangle([x + 1, base - h - 1, x + w - 1, base - h], fill=shade(hexc(col), 0.75))
    d.line([(x + 1, base - h + 1), (x + 1, base - 3)], fill=shade(hexc(col), 1.2))


def shelf_board(d, x0, x1, y):
    d.rectangle([x0, y, x1, y + 2], fill=hexc("#6a3e22"))
    d.line([(x0, y), (x1, y)], fill=hexc("#9a6a3a"))
    d.line([(x0, y + 3), (x1, y + 3)], fill=hexc("#140a05"))
    for x in range(x0 + 2, x1 - 1, 4):  # scalloped paper edging on the shelf lip
        d.point((x, y + 3), fill=hexc("#e8dcc4"))
        d.point((x + 1, y + 4), fill=hexc("#e8dcc4"))


def fill_shelf(d, x0, x1, base, rng, kinds, k=1.0):
    """Stocks a shelf from x0 to x1 standing on `base`; k scales every size (the close-up backdrop uses about 1.7)."""
    z = lambda v: max(1, int(round(v * k)))  # noqa: E731
    x = x0 + 2
    while x < x1 - z(8):
        kind = rng.choice(kinds)
        if kind == "jar":
            w, h = rng.randint(z(4), z(6)), rng.randint(z(6), z(10))
            jar(d, x, base, h, w, rng.choice(JARS), rng.choice(LIDS), rng)
            x += w + z(2)
        elif kind == "bottle":
            w = z(3)
            bottle(d, x, base, rng.randint(z(11), z(14)), rng.choice(["#2a5a3a", "#5a1a2a", "#7a6a20", "#3a4a2a"]), w)
            x += w + z(1)
        elif kind == "cheese" and x < x1 - z(16):
            r = rng.randint(z(4), z(6))
            cheese(d, x, base, r)
            x += 2 * r + z(3)
        elif kind == "loaf" and x < x1 - z(16):
            w = rng.randint(z(10), z(13))
            loaf(d, x, base, w, z(6))
            x += w + z(2)
        elif kind == "crock" and x < x1 - z(12):
            w = rng.randint(z(7), z(9))
            crock(d, x, base, w, rng.randint(z(8), z(11)), "#d8cbb0")
            x += w + z(2)
        else:
            x += 2


def ham(d, x, y, big=True):
    d.line([(x, y - 6), (x, y)], fill=hexc("#8a7a5a"))
    w, h = (5, 12) if big else (3, 8)
    d.ellipse([x - w, y, x + w, y + h], fill=hexc("#8a3a24"))
    d.ellipse([x - w + 1, y + 1, x + w - 2, y + h - 3], fill=hexc("#a8503a"))
    d.line([(x - w + 2, y + h - 4), (x + w - 2, y + 2)], fill=hexc("#e8d0b0"))  # the twine
    d.point((x, y + 1), fill=hexc("#e8d0b0"))


def sausages(d, x, y, n=4):
    for k in range(n):
        d.arc([x + k * 3 - 2, y, x + k * 3 + 2, y + 7], 0, 180, fill=hexc("#7a2a1a"), width=2)
        d.point((x + k * 3, y + 4), fill=hexc("#a8402a"))


def copper_pan(d, x, y, r):
    d.line([(x, y - 4), (x, y)], fill=hexc("#3a3030"))
    d.rectangle([x - 1, y, x + 1, y + 6], fill=hexc("#6a3a1a"))  # handle
    d.ellipse([x - r, y + 6, x + r, y + 6 + 2 * r], fill=hexc("#c8703a"))
    d.ellipse([x - r + 2, y + 8, x + r - 2, y + 4 + 2 * r], fill=hexc("#a85a2a"))
    d.arc([x - r + 1, y + 7, x + r - 1, y + 5 + 2 * r], 200, 260, fill=hexc("#f0b080"))


def checker_floor(d, top, w, h, c1="#d8ccb4", c2="#2a2420", tile=10):
    d.rectangle([0, top, w, h], fill=hexc(c2))
    rows = [(top + 1, top + 4), (top + 4, top + 8), (top + 8, top + 13), (top + 13, h)]
    for i, (a, b) in enumerate(rows):
        b = min(b, h)
        if b <= a:
            break
        size = tile + i * tile * 2 // 5
        for k, x in enumerate(range(-size + (i * 5) % size, w + size, size)):
            if (k + i) % 2 == 0:
                d.rectangle([x, a, x + size - 1, b - 1], fill=hexc(c1))
    d.line([(0, top), (w, top)], fill=hexc("#120c08"))



# ------------------------------------------------------------------ the skill backdrop (432x150)

WINDOW = (34, 14)  # the round window's centre height and radius; centred across the width
COUNTER = 118  # the marble counter top in the middle, where the ray lands
SHELVES = (40, 78, 116)  # shelf boards in the two bays
BAY = 150  # each bay's width from its side
SCALE = 1.7  # close up: everything on the shelves this much bigger than on the bar
DARKEN = (0.62, 0.8)  # brightness, colour: kept as dark and calm as the forest and the mine behind the cards


def _bay(img, x0, x1, rng, rows):
    """A close-up of a walnut dresser bay: side posts, a beadboard back in shadow, three stocked shelves, the tops of
    the cupboard doors cut off by the bottom edge."""
    d = ImageDraw.Draw(img)
    H = img.height
    d.rectangle([x0, 0, x1, H], fill=hexc("#3a2214"))
    d.rectangle([x0 + 5, 0, x1 - 5, SHELVES[-1]], fill=hexc("#1c100a"))
    for x in range(x0 + 10, x1 - 5, 10):  # beadboard
        d.line([(x, 0), (x, SHELVES[-1])], fill=hexc("#22140c"))
    for i, y in enumerate(SHELVES):
        fill_shelf(d, x0 + 5, x1 - 5, y, rng, rows[i], SCALE)
        d.rectangle([x0 + 5, y, x1 - 5, y + 4], fill=hexc("#6a3e22"))
        d.line([(x0 + 5, y), (x1 - 5, y)], fill=hexc("#9a6a3a"))
        d.line([(x0 + 5, y + 5), (x1 - 5, y + 5)], fill=hexc("#140a05"))
        for x in range(x0 + 7, x1 - 6, 6):  # scalloped paper edging
            d.rectangle([x, y + 5, x + 1, y + 6], fill=hexc("#e8dcc4"))
            d.point((x + 2, y + 7), fill=hexc("#e8dcc4"))
    cy0 = SHELVES[-1] + 8  # cupboard doors below, cut off by the edge
    d.rectangle([x0, cy0, x1, H], fill=hexc("#4a2c18"))
    d.line([(x0, cy0), (x1, cy0)], fill=hexc("#8a5a32"))
    d.line([(x0, cy0 + 2), (x1, cy0 + 2)], fill=hexc("#d8a840"))  # gold bead
    half = (x0 + x1) // 2
    for a, b in ((x0 + 6, half - 3), (half + 3, x1 - 6)):
        d.rectangle([a, cy0 + 6, b, H + 2], outline=hexc("#2a180c"))
        d.rectangle([a + 3, cy0 + 9, b - 3, H + 2], fill=hexc("#54341e"), outline=hexc("#6e4628"))
    for kx in (half - 7, half + 6):  # brass knobs
        d.rectangle([kx, cy0 + 14, kx + 1, cy0 + 15], fill=hexc("#f0c860"))
    for px in (x0, x1 - 4):  # side posts, gold-lined
        d.rectangle([px, 0, px + 4, H], fill=hexc("#4e301c"))
        d.line([(px + 2, 0), (px + 2, H)], fill=hexc("#8a5a32"))


def _big_ham(d, x, y):
    d.line([(x, 0), (x, y)], fill=hexc("#8a7a5a"))
    d.ellipse([x - 8, y, x + 8, y + 20], fill=hexc("#8a3a24"))
    d.ellipse([x - 6, y + 2, x + 5, y + 15], fill=hexc("#a8503a"))
    d.line([(x - 6, y + 14), (x + 6, y + 4)], fill=hexc("#e8d0b0"))  # the twine
    d.line([(x - 5, y + 8), (x + 6, y + 12)], fill=hexc("#e8d0b0"))
    d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=hexc("#e8d0b0"))


def _big_pan(d, x, y, r):
    d.line([(x, 0), (x, y)], fill=hexc("#3a3030"))
    d.rectangle([x - 1, y, x + 1, y + 9], fill=hexc("#6a3a1a"))  # handle
    d.ellipse([x - r, y + 9, x + r, y + 9 + 2 * r], fill=hexc("#c8703a"))
    d.ellipse([x - r + 3, y + 12, x + r - 3, y + 6 + 2 * r], fill=hexc("#a85a2a"))
    d.arc([x - r + 1, y + 10, x + r - 1, y + 8 + 2 * r], 200, 260, fill=hexc("#f0b080"), width=2)


def backdrop(hour, W, H):
    """A close-up of the pantry wall at an hour, before backdrop_kit.finish (no floor: two dresser bays of preserves
    fill the sides, the round window sits high between them over a marble counter). The base is noon; the others
    differ only in the window, its ray and the room's dimming at night."""
    light = Light(hour)
    rng = random.Random(11)
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, H], fill=hexc("#1e2a22"))  # damask wallpaper
    for y in range(6, H, 16):
        for x in range((y // 16 % 2) * 11, W, 22):
            d.point((x, y), fill=hexc("#3a4a32"))
            d.line([(x - 2, y + 2), (x + 2, y + 2)], fill=hexc("#2e3c2a"))
            d.point((x, y + 4), fill=hexc("#3a4a32"))
    rows = [["jar", "jar", "crock", "bottle"], ["cheese", "loaf", "jar", "crock"], ["bottle", "bottle", "jar"]]
    _bay(img, 0, BAY, rng, rows)
    _bay(img, W - BAY, W, rng, [rows[2], rows[0], rows[1]])
    d = ImageDraw.Draw(img)
    cx = W // 2
    _big_ham(d, BAY + 18, 30)
    _big_pan(d, W - BAY - 18, 24, 9)
    sausages(d, BAY + 34, 4, 5)
    # the counter: a marble top with a cake under a glass dome, a basket of eggs and a cheese wheel; drawers below
    d.rectangle([BAY, COUNTER, W - BAY, H], fill=hexc("#3a2214"))
    for a in range(BAY + 6, W - BAY - 20, 44):
        d.rectangle([a, COUNTER + 12, a + 38, COUNTER + 26], fill=hexc("#4a2c18"), outline=hexc("#24140a"))
        d.rectangle([a + 17, COUNTER + 18, a + 21, COUNTER + 19], fill=hexc("#e0b850"))
    d.rectangle([BAY - 2, COUNTER - 2, W - BAY + 2, COUNTER + 5], fill=hexc("#e4e0d8"))
    d.line([(BAY - 2, COUNTER - 2), (W - BAY + 2, COUNTER - 2)], fill=hexc("#ffffff"))
    d.line([(BAY + 20, COUNTER + 1), (BAY + 46, COUNTER - 1)], fill=hexc("#b8b0a8"))  # marble veins
    d.line([(W - BAY - 50, COUNTER + 3), (W - BAY - 22, COUNTER)], fill=hexc("#b8b0a8"))
    k = cx - 44  # cake on a stand under its dome
    d.rectangle([k, COUNTER - 6, k + 24, COUNTER - 3], fill=hexc("#f0e4d0"))
    d.rectangle([k + 10, COUNTER - 8, k + 14, COUNTER - 6], fill=hexc("#f0e4d0"))
    d.rectangle([k + 3, COUNTER - 20, k + 21, COUNTER - 9], fill=hexc("#f4d8e0"))
    d.line([(k + 3, COUNTER - 15), (k + 21, COUNTER - 15)], fill=hexc("#c84a5a"))
    d.rectangle([k + 11, COUNTER - 23, k + 13, COUNTER - 21], fill=hexc("#d82a3a"))
    d.arc([k - 4, COUNTER - 36, k + 28, COUNTER + 4], 180, 360, fill=hexc("#d0e8f0"))
    d.line([(k - 4, COUNTER - 16), (k - 4, COUNTER - 3)], fill=hexc("#d0e8f0"))
    d.line([(k + 28, COUNTER - 16), (k + 28, COUNTER - 3)], fill=hexc("#d0e8f0"))
    d.point((k + 4, COUNTER - 30), fill=hexc("#ffffff"))
    b = cx + 14  # egg basket
    for ex in (b + 5, b + 11, b + 17, b + 8, b + 14):
        ey = COUNTER - 16 if ex in (b + 8, b + 14) else COUNTER - 12
        d.ellipse([ex - 3, ey, ex + 3, ey + 7], fill=hexc("#f0e8d8"))
    d.rounded_rectangle([b, COUNTER - 9, b + 22, COUNTER - 2], 3, fill=hexc("#a8783a"))
    for x in range(b + 2, b + 21, 3):
        d.line([(x, COUNTER - 8), (x, COUNTER - 3)], fill=hexc("#7a5428"))
    d.arc([b, COUNTER - 26, b + 22, COUNTER - 2], 180, 360, fill=hexc("#7a5428"), width=2)
    cheese(d, cx + 44, COUNTER - 2, 9)
    # dark and calm like the other scenes behind the cards; the window and its light keep their own brightness
    img = ImageEnhance.Color(ImageEnhance.Brightness(img).enhance(DARKEN[0])).enhance(DARKEN[1])
    if light.dim:  # the room dims with the light outside
        img.alpha_composite(Image.new("RGBA", (W, H), (8, 10, 30, light.dim)))
    wy, wr = WINDOW
    d = ImageDraw.Draw(img)
    d.ellipse([cx - wr - 9, wy - wr - 9, cx + wr + 9, wy + wr + 9], fill=hexc("#2a2620"))  # plaster roundel
    oculus(img, cx, wy, wr, light, frame_w=4)
    ray(img, cx, wy, wr, light, COUNTER, lean=0.5, motes=18)
    return img


# ------------------------------------------------------------------ the animation bar (128x48)

BAR_WINDOW = (96, 12, 6)  # centre x, centre y, radius


def bar_base(w=128, h=48):
    """The bar without its window: cream tiles over a walnut wainscot, a shelf of preserves, copper pans on a rail, a
    chequered floor (bar() adds the window and its light)."""
    img = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w, h], fill=hexc("#cfc2a4"))
    for y in range(0, 30, 4):  # glazed tiles, staggered
        d.line([(0, y), (w, y)], fill=hexc("#a89a7e"))
        for x in range((y // 4 % 2) * 4, w, 8):
            d.line([(x, y), (x, y + 3)], fill=hexc("#a89a7e"))
            d.point((x + 2, y + 1), fill=hexc("#e8dcc0"))
    d.rectangle([0, 28, w, 40], fill=hexc("#3a2214"))  # wainscot
    d.line([(0, 28), (w, 28)], fill=hexc("#8a5a32"))
    d.line([(0, 29), (w, 29)], fill=hexc("#d8a840"))
    for x in range(3, w, 16):
        d.rectangle([x, 31, x + 12, 38], outline=hexc("#24140a"))
    d.rectangle([0, 0, w, 2], fill=hexc("#3a2214"))  # cornice
    d.line([(0, 2), (w, 2)], fill=hexc("#d8a840"))
    fill_shelf(d, 6, 60, 15, random.Random(5), ["jar", "jar", "bottle", "crock"])  # preserves
    shelf_board(d, 6, 54, 15)
    d.line([(110, 5), (126, 5)], fill=hexc("#3a3030"))  # pan rail
    copper_pan(d, 114, 8, 3)
    copper_pan(d, 122, 8, 4)
    ham(d, 4, 10, big=False)
    cx, cy, r = BAR_WINDOW
    d.ellipse([cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4], fill=hexc("#b8aa8c"))
    checker_floor(ImageDraw.Draw(img), 40, w, h, tile=6)
    return img


def bar(base, hour):
    """The bar (bar_base) with its round window and ray at an hour."""
    light = Light(hour)
    img = base.copy()
    if light.dim:
        img.alpha_composite(Image.new("RGBA", img.size, (8, 10, 30, light.dim + 20)))
    cx, cy, r = BAR_WINDOW
    oculus(img, cx, cy, r, light, frame_w=2)
    ray(img, cx, cy, r, light, img.height - 7, lean=1.0, motes=6, strength=1.6)
    return img


def bar_noon():
    return bar(bar_base(), frame_hour(NOON))


# ------------------------------------------------------------------ the range (the node in the work scene, 48x48)

def range_frame(frame, flick, flare=0.0, steam_t=-1, puff=0):
    """A black cast-iron stove on lion feet with a brass rail: the firebox door's grate glowing (flick picks each bar's
    colour), the oven below, a stew pot on the back plate, its pipe rising off the top. flare 0..1 lights the front
    plate under the cook's pan; steam_t 0..3 puffs steam off it. frame() is anim.py's empty 48x48."""
    f = frame()
    d = ImageDraw.Draw(f)
    x0, x1, top, base = 6, 40, 27, 45
    iron, iron2, hi = hexc("#2a2a30"), hexc("#3a3a44"), hexc("#5a5a68")
    brass = hexc("#d8a840")
    d.rectangle([36, 0, 40, top - 1], fill=OUTLINE)  # stove pipe
    d.rectangle([37, 0, 39, top - 1], fill=iron2)
    d.line([(37, 0), (37, top - 1)], fill=hi)
    d.rectangle([35, 8, 41, 9], fill=iron)  # damper collar
    d.rectangle([35, top - 4, 41, top - 3], fill=brass)
    px0, px1 = x0 + 18, x0 + 29  # the stew pot: iron belly, a rim, two ears
    d.rounded_rectangle([px0, top - 9, px1, top - 1], 2, fill=OUTLINE)
    d.rounded_rectangle([px0 + 1, top - 8, px1 - 1, top - 2], 2, fill=hexc("#34343c"))
    d.line([(px0 + 2, top - 7), (px0 + 2, top - 3)], fill=hi)
    d.line([(px0 - 1, top - 9), (px1 + 1, top - 9)], fill=OUTLINE)
    d.line([(px0 + 1, top - 9), (px1 - 1, top - 9)], fill=hexc("#b0682a"))
    d.point((px0 + 4, top - 9), fill=hexc("#e0a050"))
    d.point((px0 - 1, top - 7), fill=OUTLINE)
    d.point((px1 + 1, top - 7), fill=OUTLINE)
    d.rectangle([x0, top, x1, base - 3], fill=OUTLINE)  # body
    d.rectangle([x0 + 1, top + 1, x1 - 1, base - 4], fill=iron)
    d.rectangle([x0 - 1, top - 1, x1 + 1, top + 1], fill=iron2)  # cooktop
    d.line([(x0 - 1, top - 1), (x1 + 1, top - 1)], fill=hi)
    glowc = _mix(hexc("#e2512b"), hexc("#ffe27a"), min(1.0, 0.35 + flare * 0.6))
    d.ellipse([x0 + 4, top - 2, x0 + 16, top], fill=glowc[:3] + (110 + int(120 * flare),))  # front plate's glow
    d.line([(x0, top + 3), (x1, top + 3)], fill=brass)  # towel rail
    d.point((x0, top + 2), fill=brass)
    d.point((x1, top + 2), fill=brass)
    d.rectangle([x0 + 2, top + 5, x0 + 15, base - 6], fill=OUTLINE)  # firebox door and its grate
    embers = (hexc("#c8401a"), hexc("#f07a24"), hexc("#ffd060"))
    for k in range(4):
        xx = x0 + 3 + k * 3
        col = hexc("#ffe27a") if flare > 0.5 else embers[(k + flick[k % len(flick)] + 3) % 3]
        d.rectangle([xx, top + 7, xx + 1, base - 8], fill=col)
    d.rectangle([x0 + 2, top + 5, x0 + 15, top + 6], fill=iron2)
    d.point((x0 + 15, top + 9), fill=brass)
    d.rectangle([x0 + 18, top + 5, x1 - 2, base - 6], fill=iron2, outline=OUTLINE)  # oven door, handle and dial
    d.line([(x0 + 20, top + 7), (x1 - 4, top + 7)], fill=brass)
    d.ellipse([x0 + 24, top + 10, x0 + 28, top + 14], fill=hexc("#e8dcc0"), outline=OUTLINE)
    d.point((x0 + 26, top + 11), fill=OUTLINE)
    d.line([(x0 + 18, base - 6), (x1 - 2, base - 6)], fill=hi)
    d.rectangle([x0, base - 4, x1, base - 3], fill=iron2)  # plinth and lion feet
    for fx in (x0 + 2, x1 - 4):
        d.rectangle([fx, base - 2, fx + 2, base], fill=OUTLINE)
        d.point((fx + 1, base - 2), fill=brass)
    for k in range(3):  # the pot's steam curling up, always
        y = top - 12 - ((puff + k * 3) % 9)
        d.point((x0 + 22 + (k + puff) % 3, y), fill=(230, 230, 230, 150 - ((puff + k * 3) % 9) * 14))
    if flare > 0:  # flames licking up round the pan
        for k in range(3):
            fx = x0 + 6 + k * 3
            hh = int(3 + flare * 5) - k % 2
            d.polygon([(fx - 1, top - 1), (fx + 1, top - 1), (fx, top - 1 - hh)], fill=hexc("#f59a2f"))
    if steam_t >= 0:
        for k in range(3):
            y = top - 12 - steam_t * 3 - k * 4
            d.ellipse([x0 + 6 + k * 3, y, x0 + 10 + k * 3, y + 3], fill=(230, 230, 230, max(0, 180 - steam_t * 35 - k * 30)))
    return f


def range_clips(frame):
    """idle: the firebox flickers and the pot steams (4 frames); hit: the front plate flares and steam puffs (4)."""
    flicks = ((0, 1, 2, 1), (1, 2, 0, 2), (2, 0, 1, 0), (1, 1, 2, 0))
    idle = [range_frame(frame, fl, puff=i * 2) for i, fl in enumerate(flicks)]
    hit = [range_frame(frame, flicks[0], flare=fl, steam_t=i, puff=i) for i, fl in enumerate((1.0, 0.8, 0.5, 0.2))]
    return {"idle": idle, "hit": hit}
