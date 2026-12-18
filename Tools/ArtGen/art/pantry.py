"""Cooking's fancy pantry (mockups/cooking-pantry):

- the skill backdrop (Backdrops/cooking): walnut dressers floor to ceiling (preserves with cloth lids, oils, wine,
  cheese wheels, bread, crocks), spice drawers, hanging hams and copper pans, a marble counter with a cake under a
  glass dome, a chequered floor; one small round window high in the middle;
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

from PIL import Image, ImageDraw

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
    """One soft shaft of light from the round window to the floor, leaning away from the sun or moon (right in the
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


def bottle(d, x, base, h, col):
    c = hexc(col)
    d.rectangle([x, base - h + 4, x + 2, base - 1], fill=c)
    d.rectangle([x + 1, base - h, x + 1, base - h + 3], fill=c)
    d.point((x + 1, base - h), fill=hexc("#c8a060"))  # cork
    d.point((x, base - h + 6), fill=shade(c, 1.6))
    d.rectangle([x, base - h // 2 - 1, x + 2, base - h // 2], fill=hexc("#e8dcc0"))  # label


def cheese(d, x, base, r):
    d.ellipse([x, base - r - 2, x + 2 * r, base], fill=hexc("#e8b84a"))
    d.rectangle([x, base - r, x + 2 * r, base - 2], fill=hexc("#e8b84a"))
    d.ellipse([x, base - r - 2, x + 2 * r, base - r + 2], fill=hexc("#f6d878"))
    d.line([(x, base - 2), (x + 2 * r, base - 2)], fill=hexc("#b8862a"))
    d.polygon([(x + r, base - r), (x + 2 * r, base - r - 1), (x + 2 * r, base - r + 2)], fill=hexc("#fff0b0"))  # cut wedge


def loaf(d, x, base, w):
    d.ellipse([x, base - 6, x + w, base], fill=hexc("#c8843a"))
    d.rectangle([x, base - 3, x + w, base - 1], fill=hexc("#c8843a"))
    for k in range(2, w - 1, 4):
        d.line([(x + k, base - 5), (x + k + 2, base - 3)], fill=hexc("#f0c070"))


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


def fill_shelf(d, x0, x1, base, rng, kinds):
    x = x0 + 2
    while x < x1 - 8:
        k = rng.choice(kinds)
        if k == "jar":
            w, h = rng.randint(4, 6), rng.randint(6, 10)
            jar(d, x, base, h, w, rng.choice(JARS), rng.choice(LIDS), rng)
            x += w + 2
        elif k == "bottle":
            bottle(d, x, base, rng.randint(11, 14), rng.choice(["#2a5a3a", "#5a1a2a", "#7a6a20", "#3a4a2a"]))
            x += 4
        elif k == "cheese" and x < x1 - 16:
            r = rng.randint(4, 6)
            cheese(d, x, base, r)
            x += 2 * r + 3
        elif k == "loaf" and x < x1 - 16:
            w = rng.randint(10, 13)
            loaf(d, x, base, w)
            x += w + 2
        elif k == "crock" and x < x1 - 12:
            w = rng.randint(7, 9)
            crock(d, x, base, w, rng.randint(8, 11), "#d8cbb0")
            x += w + 2
        else:
            x += 2


def cabinet(img, x0, x1, top, floor, rng, rows):
    """A walnut pantry dresser: crown moulding with a gold bead, open shelves above, panel doors with brass knobs."""
    d = ImageDraw.Draw(img)
    d.rectangle([x0, top, x1, floor], fill=hexc("#3a2214"))
    d.rectangle([x0 + 3, top + 8, x1 - 3, floor - 26], fill=hexc("#1c100a"))  # shelf back, in shadow
    for x in range(x0 + 6, x1 - 3, 7):  # beadboard back
        d.line([(x, top + 9), (x, floor - 27)], fill=hexc("#22140c"))
    d.rectangle([x0 - 3, top, x1 + 3, top + 6], fill=hexc("#4a2c18"))  # crown
    d.line([(x0 - 3, top), (x1 + 3, top)], fill=hexc("#8a5a32"))
    d.line([(x0 - 3, top + 4), (x1 + 3, top + 4)], fill=hexc("#d8a840"))  # gold bead
    for x in range(x0, x1, 6):
        d.point((x, top + 6), fill=hexc("#2a180c"))
    d.rectangle([x0, top + 7, x0 + 2, floor], fill=hexc("#4e301c"))
    d.rectangle([x1 - 2, top + 7, x1, floor], fill=hexc("#4e301c"))
    span = (floor - 26) - (top + 8)
    for i, kinds in enumerate(rows):
        y = top + 8 + (i + 1) * span // len(rows)
        fill_shelf(d, x0 + 3, x1 - 3, y, rng, kinds)
        shelf_board(d, x0 + 3, x1 - 3, y)
    # cupboard doors below
    cy0 = floor - 24
    d.rectangle([x0, cy0, x1, floor], fill=hexc("#4a2c18"))
    d.line([(x0, cy0), (x1, cy0)], fill=hexc("#8a5a32"))
    n = max(2, (x1 - x0) // 34)
    for k in range(n):
        a = x0 + 3 + k * (x1 - x0 - 6) // n
        b = x0 + 3 + (k + 1) * (x1 - x0 - 6) // n - 2
        d.rectangle([a, cy0 + 3, b, floor - 3], outline=hexc("#2a180c"))
        d.rectangle([a + 2, cy0 + 5, b - 2, floor - 5], fill=hexc("#54341e"), outline=hexc("#6e4628"))
        kx = b - 3 if k % 2 == 0 else a + 3
        d.point((kx, cy0 + 12), fill=hexc("#f0c860"))
        d.point((kx, cy0 + 13), fill=hexc("#a8802a"))


def spice_drawers(d, x0, x1, y0, y1):
    """Apothecary-style rows of small drawers with brass pulls and paper labels."""
    d.rectangle([x0 - 2, y0 - 4, x1 + 2, y1], fill=hexc("#3a2214"))
    d.line([(x0 - 2, y0 - 4), (x1 + 2, y0 - 4)], fill=hexc("#8a5a32"))
    d.line([(x0 - 2, y0 - 2), (x1 + 2, y0 - 2)], fill=hexc("#d8a840"))
    cols, rows = max(2, (x1 - x0) // 11), max(2, (y1 - y0) // 9)
    for r in range(rows):
        for c in range(cols):
            a = x0 + c * (x1 - x0) // cols
            b = x0 + (c + 1) * (x1 - x0) // cols - 1
            t = y0 + r * (y1 - y0) // rows
            u = y0 + (r + 1) * (y1 - y0) // rows - 1
            d.rectangle([a, t, b, u], fill=hexc("#5a361e"), outline=hexc("#24140a"))
            m = (a + b) // 2
            d.rectangle([m - 2, t + 2, m + 2, t + 3], fill=hexc("#e8dcc0"))
            d.point((m, u - 2), fill=hexc("#e0b850"))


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

FLOOR = 132
WINDOW = (26, 10)  # the round window's centre height and radius; centred across the width


def backdrop(hour, W, H):
    """The pantry at an hour, before backdrop_kit.finish (the base is noon; the others differ only in the window, its
    ray and the room's dimming at night)."""
    light = Light(hour)
    rng = random.Random(11)
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)
    floor = FLOOR
    # damask wallpaper: deep green with a small motif, under a carved cornice
    d.rectangle([0, 0, W, floor], fill=hexc("#1e2a22"))
    for y in range(14, floor, 12):
        for x in range((y // 12 % 2) * 8, W, 16):
            d.point((x, y), fill=hexc("#3a4a32"))
            d.point((x - 1, y + 1), fill=hexc("#2e3c2a"))
            d.point((x + 1, y + 1), fill=hexc("#2e3c2a"))
            d.point((x, y + 2), fill=hexc("#3a4a32"))
    d.rectangle([0, 0, W, 5], fill=hexc("#2a180c"))
    d.line([(0, 5), (W, 5)], fill=hexc("#d8a840"))
    for x in range(2, W, 5):
        d.point((x, 6), fill=hexc("#6a4a2a"))
    d.rectangle([0, floor - 24, W, floor], fill=hexc("#3a2214"))  # wainscot
    d.line([(0, floor - 24), (W, floor - 24)], fill=hexc("#8a5a32"))
    for x in range(4, W, 22):
        d.rectangle([x, floor - 20, x + 17, floor - 4], outline=hexc("#24140a"))
    rows = [["jar", "jar", "jar", "crock"], ["bottle", "bottle", "jar", "bottle"], ["cheese", "loaf", "crock", "jar"],
            ["jar", "jar", "crock"]]
    cabinet(img, 8, 132, 10, floor, rng, rows)  # the two dressers
    cabinet(img, W - 132, W - 8, 10, floor, rng, [rows[1], rows[0], rows[3], rows[2]])
    d = ImageDraw.Draw(img)
    spice_drawers(d, 142, 182, 50, 106)
    spice_drawers(d, W - 182, W - 142, 50, 106)
    for x in (146, 162, 178):
        ham(d, x - 4 + (x % 3), 18, big=(x == 162))
    sausages(d, 140, 38)
    for x in (W - 178, W - 162, W - 146):
        copper_pan(d, x, 18, 5 if x == W - 162 else 4)
    # centre: a marble counter with a cake under a glass dome and a basket of eggs
    cx = W // 2
    d.rectangle([cx - 30, 104, cx + 30, floor], fill=hexc("#3a2214"))
    d.rectangle([cx - 28, 110, cx + 28, floor - 3], fill=hexc("#4a2c18"), outline=hexc("#24140a"))
    d.rectangle([cx - 33, 100, cx + 33, 104], fill=hexc("#e4e0d8"))
    d.line([(cx - 33, 100), (cx + 33, 100)], fill=hexc("#ffffff"))
    d.line([(cx - 20, 102), (cx - 8, 101)], fill=hexc("#b8b0a8"))  # marble veins
    d.line([(cx + 6, 103), (cx + 22, 101)], fill=hexc("#b8b0a8"))
    d.rectangle([cx - 24, 96, cx - 8, 99], fill=hexc("#f0e4d0"))  # cake on a stand
    d.rectangle([cx - 22, 88, cx - 10, 95], fill=hexc("#f4d8e0"))
    d.line([(cx - 22, 91), (cx - 10, 91)], fill=hexc("#c84a5a"))
    d.point((cx - 16, 87), fill=hexc("#d82a3a"))
    d.arc([cx - 27, 78, cx - 5, 112], 180, 360, fill=hexc("#d0e8f0"))  # the glass dome
    d.point((cx - 20, 82), fill=hexc("#ffffff"))
    d.ellipse([cx + 6, 92, cx + 26, 100], fill=hexc("#a8783a"))  # egg basket
    for ex in (cx + 10, cx + 15, cx + 20):
        d.ellipse([ex - 2, 89, ex + 2, 94], fill=hexc("#f0e8d8"))
    d.arc([cx + 6, 80, cx + 26, 104], 180, 360, fill=hexc("#7a5428"))
    for sx in (150, W - 170):  # flour sacks and a barrel
        d.polygon([(sx, floor), (sx + 2, floor - 16), (sx + 10, floor - 18), (sx + 16, floor - 14), (sx + 18, floor)], fill=hexc("#c8b088"))
        d.line([(sx + 5, floor - 16), (sx + 13, floor - 16)], fill=hexc("#7a6040"))
        d.text((sx + 6, floor - 11), "F", fill=hexc("#7a6040"), font=font(8))
    bx = W - 150
    d.rectangle([bx, floor - 20, bx + 14, floor], fill=hexc("#6a4426"))
    for yy in (floor - 17, floor - 4):
        d.line([(bx, yy), (bx + 14, yy)], fill=hexc("#2a2a2a"))
    wy, wr = WINDOW
    d.ellipse([cx - 19, wy - 19, cx + 19, wy + 19], fill=hexc("#34302a"))  # plaster roundel round the window
    checker_floor(ImageDraw.Draw(img), floor, W, H)
    if light.dim:  # the room dims with the light outside
        img.alpha_composite(Image.new("RGBA", (W, H), (8, 10, 30, light.dim)))
    oculus(img, cx, wy, wr, light)
    ray(img, cx, wy, wr, light, floor + 6)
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
