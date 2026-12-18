"""Mockup: Cooking's backdrop becomes a fancy pantry, and the animation bar is reworked with the cook at a range.
1. the skill backdrop: walnut pantry cabinets floor to ceiling (preserves, oils, wine, cheese wheels, bread, spice
   drawers, hanging hams and copper pans), a chequered floor, and one small round window high in the middle whose
   ray of light follows the time of day (sun or moon crossing it, the ray swinging with it);
2. the animation bar: a tiled kitchen wall with a shelf of preserves and copper pans, the same round window and ray;
   the cook works a cast-iron range (firebox glow, a pot steaming on the back plate) instead of a campfire.
Run: python3 mockups/cooking-pantry/make.py"""

import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "ArtGen"))

from PIL import Image, ImageDraw  # noqa: E402

import anim  # noqa: E402
from art import backdrops  # noqa: E402
from art.backdrop_kit import H, W, finish  # noqa: E402
from art.core import OUTLINE, font, hexc, shade  # noqa: E402

LOOKS = ["night", "dawn", "day", "dusk"]
# Per look: window sky (top, bottom), ray colour, ray strength, sun/moon colour, ray lean (+ = towards the right).
SKY = {
    "night": (("#0c1020", "#1b223c"), (150, 175, 255), 0.45, "#e0e4f4", 0.15),
    "dawn": (("#7a5c92", "#f2b27a"), (255, 196, 150), 0.85, "#ffe0a0", 0.75),
    "day": (("#5a94d0", "#bcd8ec"), (255, 244, 210), 1.0, "#fff6d0", 0.12),
    "dusk": (("#6b3a6e", "#f09050"), (255, 160, 90), 0.9, "#ffb070", -0.7),
}
JARS = ["#9a2a2a", "#c8601a", "#d8a030", "#5a7a2a", "#7a3a6a", "#c84a5a", "#e0c060", "#6a8a3a"]
LIDS = ["#c83a3a", "#f0e8d8", "#3a6aa8", "#e0c070"]


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,)


def soft_glow(img, cx, cy, rgb, r, a=1.0):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for k, al in ((1.0, 10), (0.65, 16), (0.35, 26)):
        rr = r * k
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=rgb + (int(al * a),))
    img.alpha_composite(layer)


# ------------------------------------------------------------------ the round window and its ray

def oculus(img, cx, cy, r, look, t=None, frame_w=3):
    """A small round window: the sky of the hour, the sun or moon crossing it, a cross of leading, a stone ring with
    a gold keystone. t (0..1 across the look) slides the sun/moon; None = the look's usual spot."""
    (top, bot), _, _, orb, _ = SKY[look]
    sky = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sky)
    for y in range(cy - r, cy + r + 1):
        sd.line([(cx - r, y), (cx + r, y)], fill=mix(hexc(top), hexc(bot), (y - cy + r) / (2 * r)))
    p = {"night": 0.35, "dawn": 0.8, "day": 0.5, "dusk": 0.2}[look] if t is None else t
    big = r >= 8
    if look == "night":
        rnd = random.Random(cx)
        for _ in range(6 if big else 3):
            sd.point((rnd.randint(cx - r + 1, cx + r - 1), rnd.randint(cy - r + 1, cy + r - 1)), fill=hexc("#c8d0f0"))
    ox = int(cx + r - p * 2 * r)  # rises on the right (east), sets on the left
    oy = int(cy + r * 0.15 - math.sin(p * math.pi) * r * 0.55)
    rr = 3 if big else 1
    if look != "night":
        sd.ellipse([ox - rr - 2, oy - rr - 2, ox + rr + 2, oy + rr + 2], fill=hexc(orb)[:3] + (90,))
    sd.ellipse([ox - rr, oy - rr, ox + rr, oy + rr], fill=hexc(orb))
    if look == "night":
        sd.ellipse([ox - rr + 1, oy - rr - 1, ox + rr + 1, oy + rr - 1], fill=mix(hexc(top), hexc(bot), 0.4))  # crescent
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    img.paste(sky, (0, 0), mask)
    d = ImageDraw.Draw(img)
    lead = hexc("#2a2420")
    d.line([(cx - r, cy), (cx + r, cy)], fill=lead)
    d.line([(cx, cy - r), (cx, cy + r)], fill=lead)
    if big:
        d.ellipse([cx - r // 2, cy - r // 2, cx + r // 2, cy + r // 2], outline=lead)
    d.ellipse([cx - r - frame_w, cy - r - frame_w, cx + r + frame_w, cy + r + frame_w], outline=hexc("#8a7a66"), width=frame_w)
    d.ellipse([cx - r - frame_w, cy - r - frame_w, cx + r + frame_w, cy + r + frame_w], outline=hexc("#4a3e34"))
    d.arc([cx - r - frame_w + 1, cy - r - frame_w + 1, cx + r + frame_w - 1, cy + r + frame_w - 1], 200, 320, fill=hexc("#b8a688"))
    kw = 2 if big else 1
    d.rectangle([cx - kw, cy - r - frame_w - 2, cx + kw, cy - r], fill=hexc("#d8b048"))  # keystone
    d.point((cx, cy - r - frame_w - 2), fill=hexc("#ffe8a0"))


def ray(img, cx, cy, r, look, floor_y, lean=None, motes=14, strength=1.0):
    """One soft shaft of light from the round window down to the floor, a pool where it lands, dust in the beam."""
    _, rgb, k, _, ln = SKY[look]
    ln = ln if lean is None else lean
    k *= strength
    drop = floor_y - cy
    dx = drop * ln
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for wid, a in ((1.0, 22), (0.75, 26), (0.45, 34)):  # wider and fainter outside, a bright core
        top_w = r * wid
        bot_w = r * wid * 1.9
        d.polygon([(cx - top_w, cy), (cx + top_w, cy), (cx + dx + bot_w, floor_y), (cx + dx - bot_w, floor_y)],
                  fill=rgb + (int(a * k),))
    pw = r * 2.4
    d.ellipse([cx + dx - pw, floor_y - 2, cx + dx + pw, floor_y + 5], fill=rgb + (int(44 * k),))
    d.ellipse([cx + dx - pw * 0.55, floor_y - 1, cx + dx + pw * 0.55, floor_y + 3], fill=rgb + (int(40 * k),))
    img.alpha_composite(layer)
    d = ImageDraw.Draw(img)
    rnd = random.Random(cx * 7 + cy)
    for _ in range(motes):
        t = rnd.random()
        x = cx + dx * t + (rnd.random() - 0.5) * r * (1.2 + 2.0 * t)
        d.point((int(x), int(cy + t * drop)), fill=rgb + (int(170 * k),))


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


# ------------------------------------------------------------------ the skill backdrop

def pantry(look, t=None):
    rng = random.Random(11)
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)
    floor = 132
    # damask wallpaper: deep green with a small gold motif, under a carved cornice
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
    # wainscot under the wallpaper
    d.rectangle([0, floor - 24, W, floor], fill=hexc("#3a2214"))
    d.line([(0, floor - 24), (W, floor - 24)], fill=hexc("#8a5a32"))
    for x in range(4, W, 22):
        d.rectangle([x, floor - 20, x + 17, floor - 4], outline=hexc("#24140a"))
    full = [["jar", "jar", "jar", "crock"], ["bottle", "bottle", "jar", "bottle"], ["cheese", "loaf", "crock", "jar"],
            ["jar", "jar", "crock"]]
    # left and right dressers floor to ceiling
    cabinet(img, 8, 132, 10, floor, rng, full)
    cabinet(img, W - 132, W - 8, 10, floor, rng, [full[1], full[0], full[3], full[2]])
    d = ImageDraw.Draw(img)
    # spice drawers beside the dressers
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
    d.line([(cx - 20, 102), (cx - 8, 101)], fill=hexc("#b8b0a8"))  # marble vein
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
    # sacks and a barrel on the floor between
    for sx in (150, W - 170):
        d.polygon([(sx, floor), (sx + 2, floor - 16), (sx + 10, floor - 18), (sx + 16, floor - 14), (sx + 18, floor)], fill=hexc("#c8b088"))
        d.line([(sx + 5, floor - 16), (sx + 13, floor - 16)], fill=hexc("#7a6040"))
        d.text((sx + 6, floor - 11), "F", fill=hexc("#7a6040"), font=font(8))
    bx = W - 150
    d.rectangle([bx, floor - 20, bx + 14, floor], fill=hexc("#6a4426"))
    for yy in (floor - 17, floor - 4):
        d.line([(bx, yy), (bx + 14, yy)], fill=hexc("#2a2a2a"))
    # the round window high in the middle
    wy, wr = 26, 10
    d.ellipse([cx - 19, 7, cx + 19, 45], fill=hexc("#34302a"))
    oculus(img, cx, wy, wr, look, t)
    checker_floor(ImageDraw.Draw(img), floor, W, H)
    ray(img, cx, wy, wr, look, floor + 6)
    if look == "night":  # the room sinks into the dark, the moonbeam carries the light
        img.alpha_composite(Image.new("RGBA", (W, H), (8, 10, 30, 80)))
        ray(img, cx, wy, wr, look, floor + 6, motes=8, strength=0.6)
    return finish(img)


# ------------------------------------------------------------------ the animation bar

def bar(look, t=None):
    """128x48, tiled across the strip: cream tiles over a walnut wainscot, a shelf of preserves, copper pans on a rail,
    the round window with its ray, a chequered floor."""
    w, h = 128, 48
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
    rng = random.Random(5)
    shelf_board(d, 6, 54, 15)  # preserves shelf on the left
    fill_shelf(d, 6, 60, 15, rng, ["jar", "jar", "bottle", "crock"])
    shelf_board(d, 6, 54, 15)
    d.line([(110, 5), (126, 5)], fill=hexc("#3a3030"))  # pan rail
    copper_pan(d, 114, 8, 3)
    copper_pan(d, 122, 8, 4)
    ham(d, 4, 10, big=False)
    # the round window
    cx, cy, r = 96, 12, 6
    d.ellipse([cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4], fill=hexc("#b8aa8c"))
    oculus(img, cx, cy, r, look, t, frame_w=2)
    checker_floor(ImageDraw.Draw(img), 40, w, h, tile=6)
    ray(img, cx, cy, r, look, 41, motes=6, strength=1.6)
    if look == "night":
        img.alpha_composite(Image.new("RGBA", (w, h), (8, 10, 30, 90)))
        ray(img, cx, cy, r, look, 41, motes=4, strength=0.6)
    return img


def range_frame(flick, flare=0.0, steam_t=-1, puff=0):
    """The range in the node's 48x48 frame: a black cast-iron stove on lion feet, brass rail, a firebox door with a
    glowing grate, the oven below, a stew pot steaming on the back plate and its pipe rising off the top. The cook's
    pan sits over the front plate."""
    f = anim.frame()
    d = ImageDraw.Draw(f)
    x0, x1, top, base = 6, 40, 27, 45
    iron, iron2, hi = hexc("#2a2a30"), hexc("#3a3a44"), hexc("#5a5a68")
    brass = hexc("#d8a840")
    # stove pipe up and off the frame top
    d.rectangle([36, 0, 40, top - 1], fill=OUTLINE)
    d.rectangle([37, 0, 39, top - 1], fill=iron2)
    d.line([(37, 0), (37, top - 1)], fill=hi)
    d.rectangle([35, 8, 41, 9], fill=iron)  # a damper collar
    d.rectangle([35, top - 4, 41, top - 3], fill=brass)
    # the stew pot on the back plate: iron belly, a rim, two ears
    px0, px1 = x0 + 18, x0 + 29
    d.rounded_rectangle([px0, top - 9, px1, top - 1], 2, fill=OUTLINE)
    d.rounded_rectangle([px0 + 1, top - 8, px1 - 1, top - 2], 2, fill=hexc("#34343c"))
    d.line([(px0 + 2, top - 7), (px0 + 2, top - 3)], fill=hi)
    d.line([(px0 - 1, top - 9), (px1 + 1, top - 9)], fill=OUTLINE)
    d.line([(px0 + 1, top - 9), (px1 - 1, top - 9)], fill=hexc("#b0682a"))  # stew
    d.point((px0 + 4, top - 9), fill=hexc("#e0a050"))
    d.point((px0 - 1, top - 7), fill=OUTLINE)
    d.point((px1 + 1, top - 7), fill=OUTLINE)
    # body
    d.rectangle([x0, top, x1, base - 3], fill=OUTLINE)
    d.rectangle([x0 + 1, top + 1, x1 - 1, base - 4], fill=iron)
    d.rectangle([x0 - 1, top - 1, x1 + 1, top + 1], fill=iron2)  # the cooktop
    d.line([(x0 - 1, top - 1), (x1 + 1, top - 1)], fill=hi)
    glowc = mix(hexc("#e2512b"), hexc("#ffe27a"), min(1.0, 0.35 + flare * 0.6))
    d.ellipse([x0 + 4, top - 2, x0 + 16, top], fill=glowc[:3] + (110 + int(120 * flare),))  # the front plate's glow
    d.line([(x0, top + 3), (x1, top + 3)], fill=brass)  # towel rail
    d.point((x0, top + 2), fill=brass)
    d.point((x1, top + 2), fill=brass)
    # firebox door (left) with the grate glowing
    d.rectangle([x0 + 2, top + 5, x0 + 15, base - 6], fill=OUTLINE)
    for k in range(4):
        xx = x0 + 3 + k * 3
        col = (hexc("#c8401a"), hexc("#f07a24"), hexc("#ffd060"))[(k + flick[k % len(flick)] + 3) % 3]
        if flare > 0.5:
            col = hexc("#ffe27a")
        d.rectangle([xx, top + 7, xx + 1, base - 8], fill=col)
    d.rectangle([x0 + 2, top + 5, x0 + 15, top + 6], fill=iron2)
    d.point((x0 + 15, top + 9), fill=brass)
    # oven door (right) with a brass handle and a temperature dial
    d.rectangle([x0 + 18, top + 5, x1 - 2, base - 6], fill=iron2, outline=OUTLINE)
    d.line([(x0 + 20, top + 7), (x1 - 4, top + 7)], fill=brass)
    d.ellipse([x0 + 24, top + 10, x0 + 28, top + 14], fill=hexc("#e8dcc0"), outline=OUTLINE)
    d.point((x0 + 26, top + 11), fill=OUTLINE)
    d.line([(x0 + 18, base - 6), (x1 - 2, base - 6)], fill=hi)
    # plinth and lion feet
    d.rectangle([x0, base - 4, x1, base - 3], fill=iron2)
    for fx in (x0 + 2, x1 - 4):
        d.rectangle([fx, base - 2, fx + 2, base], fill=OUTLINE)
        d.point((fx + 1, base - 2), fill=brass)
    # firelight on the floor
    glow = Image.new("RGBA", f.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([x0 - 2, base - 1, x0 + 20, base + 3], fill=(255, 140, 50, 50 + int(60 * flare)))
    f.alpha_composite(glow)
    d = ImageDraw.Draw(f)
    # pot steam curling up, always; the cook's sizzle on a hit
    for k in range(3):
        y = top - 12 - ((puff + k * 3) % 9)
        d.point((x0 + 22 + (k + puff) % 3, y), fill=(230, 230, 230, 150 - ((puff + k * 3) % 9) * 14))
    if flare > 0:
        for k in range(3):
            fx = x0 + 6 + k * 3
            hh = int(3 + flare * 5) - k % 2
            d.polygon([(fx - 1, top - 1), (fx + 1, top - 1), (fx, top - 1 - hh)], fill=hexc("#f59a2f"))
    if steam_t >= 0:
        for k in range(3):
            y = top - 12 - steam_t * 3 - k * 4
            d.ellipse([x0 + 6 + k * 3, y, x0 + 10 + k * 3, y + 3], fill=(230, 230, 230, max(0, 180 - steam_t * 35 - k * 30)))
    return f


def range_clips():
    flicks = ((0, 1, 2, 1), (1, 2, 0, 2), (2, 0, 1, 0), (1, 1, 2, 0))
    idle = [range_frame(fl, puff=i * 2) for i, fl in enumerate(flicks)]
    hit = [range_frame(flicks[0], flare=fl, steam_t=i, puff=i) for i, fl in enumerate((1.0, 0.8, 0.5, 0.2))]
    return {"idle": idle, "hit": hit}


def strip(look, pose, node, t=None, scale=3, width=384, bgfn=None):
    bg = (bgfn or bar)(look, t) if bgfn is None or bgfn is bar else bgfn()
    img = Image.new("RGBA", (width, 48 * scale))
    for x in range(0, width, bg.width * scale):
        img.alpha_composite(bg.resize((bg.width * scale, bg.height * scale), Image.NEAREST), (x, 0))
    x = 60
    img.alpha_composite(pose.resize((48 * scale, 48 * scale), Image.NEAREST), (x, 0))
    img.alpha_composite(node.resize((48 * scale, 48 * scale), Image.NEAREST), (x + (48 - anim.TREE_OFFSET) * scale, 0))
    return img


# ------------------------------------------------------------------ sheets

def label(dr, xy, text, size=16, col=(236, 214, 160, 255)):
    dr.text(xy, text, fill=col, font=font(size))


def main():
    out = HERE
    bgc = (18, 16, 14, 255)
    old = finish(backdrops.BACKDROPS["cooking"](random.Random("cooking")))
    sheet = Image.new("RGBA", (60 + 2 * W * 2, 60 + 3 * (H * 2 + 40)), bgc)
    dr = ImageDraw.Draw(sheet)
    label(dr, (20, 14), "Cooking backdrop: now (top left) vs the fancy pantry, by time of day", 20)
    tiles = [("Now", old, 0, 0)] + [(lk.title(), pantry(lk), i % 2, 1 + i // 2) for i, lk in enumerate(LOOKS)]
    for name, img, col, row in tiles:
        x, y = 20 + col * (W * 2 + 20), 50 + row * (H * 2 + 40)
        label(dr, (x, y), name)
        sheet.alpha_composite(img.resize((W * 2, H * 2), Image.NEAREST), (x, y + 24))
    sheet.save(os.path.join(out, "1-backdrop.png"))

    # the day going by: the sun crosses the window and the ray swings, then the moon
    frames = []
    for look in ("dawn", "day", "dusk", "night"):
        for k in range(4):
            frames.append(pantry(look, t=0.2 + 0.2 * k).resize((W * 2, H * 2), Image.NEAREST).convert("RGB"))
    frames[0].save(os.path.join(out, "1-backdrop-cycle.gif"), save_all=True, append_images=frames[1:], duration=350, loop=0)

    cook = anim.player_clips(verb="cook")["cook"]
    rc = range_clips()
    old_bar = strip(None, cook[3], anim.fire_clips()["idle"][0], bgfn=anim.background_cooking)
    rows = [("Now", old_bar)] + [(lk.title(), strip(lk, cook[3], rc["idle"][0])) for lk in LOOKS]
    sheet = Image.new("RGBA", (40 + 384, 50 + len(rows) * (144 + 34)), bgc)
    dr = ImageDraw.Draw(sheet)
    label(dr, (20, 14), "Animation bar: cooking at a range, window by time of day", 18)
    for i, (name, img) in enumerate(rows):
        y = 46 + i * (144 + 34)
        label(dr, (20, y), name)
        sheet.alpha_composite(img, (20, y + 22))
    sheet.save(os.path.join(out, "2-bar-day-night.png"))

    # cooking loop at the range (day), with the hit flare and steam
    frames = []
    for rep in range(3):
        for i, p in enumerate(cook):
            node = rc["hit"][i - 3] if 3 <= i < 7 else rc["idle"][(rep * 7 + i) // 2 % 4]
            frames.append(strip("day", p, node).convert("RGB"))
    frames[0].save(os.path.join(out, "3-range-cook.gif"), save_all=True, append_images=frames[1:], duration=120, loop=0)


if __name__ == "__main__":
    main()
