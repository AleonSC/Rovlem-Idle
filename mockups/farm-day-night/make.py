"""Mockup: Farming's skill backdrop (the scene behind the node list) becomes a living farm that follows the day/night
cycle: the sun and moon cross the sky, clouds drift, the windmill turns, the wheat sways in waves of wind, chimney smoke
curls, birds and chickens by day, mist at dawn, lit windows, a flickering lantern, fireflies and an owl at night.
Run: python3 mockups/farm-day-night/make.py"""

import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(ROOT, "Tools", "ArtGen"))

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter  # noqa: E402

from art.backdrop_kit import FEATHER, H, W  # noqa: E402
from art.backdrop_gathering import farming as current_farming  # noqa: E402
from art.backdrop_kit import finish  # noqa: E402
from art.core import font, hexc  # noqa: E402

HZ = 96  # horizon (bottom of the sky)

# ------------------------------------------------------------------ time of day (as DayLight.cs)

SKY = {
    "night": ["#0c1020", "#10152a", "#151b33", "#1b223c"],
    "dawn": ["#3b3f78", "#7a5c92", "#d0848a", "#f2b27a"],
    "day": ["#4f86c6", "#6a9fd6", "#8fbbe2", "#bcd8ec"],
    "dusk": ["#2a2858", "#6b3a6e", "#c25a5a", "#f09050"],
}
TINT = {"night": (0.5, 0.55, 0.72), "dawn": (0.95, 0.82, 0.8), "day": (1, 1, 1), "dusk": (1, 0.76, 0.64)}
STARS = {"night": 1.0, "dawn": 0.15, "day": 0.0, "dusk": 0.1}
LAMPS = {"night": 1.0, "dawn": 0.35, "day": 0.0, "dusk": 0.6}
KEY_HOURS = [0, 4.5, 6, 8, 17, 18.75, 20.5, 24]
KEY_LOOKS = ["night", "night", "dawn", "day", "day", "dusk", "night", "night"]
LOOK_HOUR = {"night": 23.0, "dawn": 6.3, "day": 12.5, "dusk": 18.9}


def lerp(a, b, t):
    return a + (b - a) * t


def lerpc(a, b, t):
    return tuple(int(round(lerp(a[i], b[i], t))) for i in range(len(a)))


def clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))


class Tod:
    def __init__(self, hour):
        self.hour = hour % 24
        for i in range(len(KEY_HOURS) - 1):
            if KEY_HOURS[i] <= self.hour <= KEY_HOURS[i + 1]:
                a, b = KEY_LOOKS[i], KEY_LOOKS[i + 1]
                t = (self.hour - KEY_HOURS[i]) / (KEY_HOURS[i + 1] - KEY_HOURS[i])
                break
        self.sky = [lerpc(hexc(SKY[a][k])[:3], hexc(SKY[b][k])[:3], t) for k in range(4)]
        self.tint = tuple(lerp(TINT[a][k], TINT[b][k], t) for k in range(3))
        self.stars = lerp(STARS[a], STARS[b], t)
        self.lamps = lerp(LAMPS[a], LAMPS[b], t)
        self.night = lerp(a == "night", b == "night", t)
        self.day = lerp(a == "day", b == "day", t)
        h = self.hour
        self.mist = clamp(1 - abs(h - 6.6) / 1.6)  # morning mist over the fields

    def sky_at(self, f):
        f = clamp(f) * 3
        i = min(2, int(f))
        return lerpc(self.sky[i], self.sky[i + 1], f - i)

    def orbs(self):
        """(kind, x 0..1, height 0..1): rise on the right, set on the left."""
        out = []
        if 5.2 <= self.hour <= 20.2:
            p = (self.hour - 5.2) / 15.0
            out.append(("sun", 1 - p, math.sin(p * math.pi)))
        mh = (self.hour - 19.5) % 24
        if mh <= 11:
            p = mh / 11.0
            out.append(("moon", 1 - p, math.sin(p * math.pi)))
        return out


def tinted(layer, tint):
    r, g, b, a = layer.split()
    r = r.point(lambda v: int(v * tint[0]))
    g = g.point(lambda v: int(v * tint[1]))
    b = b.point(lambda v: int(v * tint[2]))
    return Image.merge("RGBA", (r, g, b, a))


def glow(img, cx, cy, rgb, r, a=1.0):
    if a <= 0.01:
        return
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for k, al in ((1.0, 16), (0.6, 28), (0.3, 46)):
        rr = r * k
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=tuple(rgb) + (int(al * a),))
    img.alpha_composite(layer)


def over(img, draw_fn):
    """Draw see-through shapes over img (ImageDraw on RGBA replaces pixels)."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(layer))
    img.alpha_composite(layer)


# ------------------------------------------------------------------ the still parts, drawn once

RNG = random.Random(7)
STAR_PTS = [(RNG.randint(0, W), RNG.randint(2, HZ - 20), RNG.random() * 6.28, RNG.random()) for _ in range(90)]


def cloud_shape(rng, w, h, wisp=False):
    """A pixel cumulus: puffs of different sizes on a flat base, cut into three tones (lit top, body, shaded base).
    wisp: a thin, stretched streak instead. Returns (hi, body, shade) masks."""
    m = Image.new("L", (w + 4, int(h * 1.6) + 4), 0)
    d = ImageDraw.Draw(m)
    base = int(h * 1.6) + 1
    if wisp:
        for _ in range(4):
            x0 = rng.randint(0, w // 3)
            x1 = rng.randint(w // 2, w)
            y = rng.randint(base - 3, base - 1)
            d.ellipse([x0, y - 1, x1, y + 1], fill=255)
    else:
        n = rng.randint(3, 6)
        xs = sorted(rng.uniform(0.15, 0.85) * w for _ in range(n))
        for i, cx in enumerate(xs):
            mid = 1 - abs(cx / w - 0.5) * 1.6  # tallest towards the middle
            r = max(3, int(h * (0.4 + 0.45 * mid) * rng.uniform(0.85, 1.15)))
            d.ellipse([cx - r, base - 2 * r, cx + r, base], fill=255)
        c = rng.uniform(0.38, 0.62) * w  # one big dome
        d.ellipse([c - h * 0.75, base - h * 1.5 + 1, c + h * 0.75, base], fill=255)
        d.rectangle([w * 0.08, base - 3, w * 0.92, base], fill=255)
        d.ellipse([0, base - 5, w * 0.3, base], fill=255)
        d.ellipse([w * 0.7, base - 4, w, base], fill=255)
        d.rectangle([0, base + 1, w + 4, m.height], fill=0)  # flat bottom
    px = m.load()
    hi, body, sh = (Image.new("L", m.size, 0) for _ in range(3))
    ph, pb, ps = hi.load(), body.load(), sh.load()
    for y in range(m.height):
        for x in range(m.width):
            if not px[x, y]:
                continue
            top = y == 0 or not px[x, y - 1] or (y > 1 and not px[x, y - 2] and (x // 2) % 2)
            if top:
                ph[x, y] = 255
            elif y >= base - (1 if wisp else 2):
                ps[x, y] = 255
            else:
                pb[x, y] = 255
    return hi, body, sh


def make_clouds():
    rng = random.Random(21)
    out = []
    for k in range(10):
        far = k < 4  # far: small, high-ish, slow and faint; near: big and quicker
        wisp = k in (1, 6)
        w = rng.randint(18, 30) if far else rng.randint(34, 70)
        h = rng.randint(6, 8) if far else rng.randint(10, 16)
        if wisp:
            w, h = rng.randint(50, 90), 4
        y = rng.randint(30, 56) if far else rng.randint(4, 40)
        out.append(dict(masks=cloud_shape(rng, w, h, wisp), x=rng.randint(0, W + 120), y=y,
                        speed=(1.4 if far else 3.2) * rng.uniform(0.8, 1.25), alpha=0.65 if far else (0.55 if wisp else 0.95)))
    out.sort(key=lambda c: c["speed"])  # far ones drawn first
    return out


CLOUDS = make_clouds()


def ridge(d, base, amp, col, seed, f1=0.021, f2=0.047):
    pts = [(0, H)]
    for x in range(0, W + 1, 2):
        y = base - amp * (0.55 + 0.3 * math.sin(x * f1 + seed) + 0.15 * math.sin(x * f2 + seed * 2.3))
        pts.append((x, int(y)))
    pts.append((W, H))
    d.polygon(pts, fill=hexc(col))


def tree(d, x, base, r, col, hi):
    d.rectangle([x, base - 3, x + 1, base], fill=hexc("#2a1c10"))
    d.ellipse([x - r, base - 2 * r - 2, x + r + 1, base - 2], fill=hexc(col))
    d.ellipse([x - r + 2, base - 2 * r - 1, x + r - 2, base - r - 1], fill=hexc(hi))


def path_at(y):
    """The windmill path's centre and half-width at a row: narrow at the door, wider as it comes forward."""
    k = y - 90
    return 72 + 5 * math.sin(k * 0.22) + k * 0.9, 1 + k * 0.09


def back_tree(d, kind, x, base, rng):
    """One tree on the back hills: oak, pine, poplar, birch, bush, autumn-tinted or fruit tree."""
    c = hexc
    if kind == "pine":
        h = rng.randint(10, 15)
        d.rectangle([x, base - 2, x + 1, base], fill=c("#2a1c10"))
        for i in range(4):
            y0 = base - h + i * h // 5
            ww = 2 + i * 2
            d.polygon([(x, y0), (x - ww, y0 + h // 3), (x + ww + 1, y0 + h // 3)], fill=c("#1c3020" if i % 2 else "#213826"))
    elif kind == "poplar":
        h = rng.randint(12, 17)
        d.rectangle([x, base - 2, x + 1, base], fill=c("#2a1c10"))
        d.ellipse([x - 3, base - h, x + 4, base - 1], fill=c("#2a4420"))
        d.line([x + 2, base - h + 3, x + 2, base - 4], fill=c("#365428"))
    elif kind == "birch":
        h = rng.randint(9, 13)
        d.line([x, base - h + 3, x, base], fill=c("#d8d4c8"))
        d.point((x, base - 3), fill=c("#2a2a2a"))
        d.point((x, base - 6), fill=c("#2a2a2a"))
        for ox, oy, r in ((-2, -h + 3, 3), (2, -h + 5, 3), (0, -h + 1, 3)):
            d.ellipse([x + ox - r, base + oy - r, x + ox + r, base + oy + r], fill=c("#4a6a2a"))
    elif kind == "bush":
        r = rng.randint(3, 5)
        d.ellipse([x - r - 2, base - r - 2, x + r + 2, base], fill=c("#26401e"))
        d.ellipse([x - r, base - r - 3, x + r - 1, base - 2], fill=c("#30502a"))
    elif kind == "autumn":
        r = rng.randint(4, 6)
        tree(d, x, base, r, "#6a4020", "#8a5a28")
    elif kind == "fruit":
        r = rng.randint(4, 6)
        tree(d, x, base, r, "#2a4420", "#345428")
        for _ in range(4):
            d.point((x + rng.randint(-r + 1, r - 1), base - rng.randint(r, 2 * r)), fill=c("#c83a2a"))
    else:  # oak, two greens
        r = rng.randint(4, 7)
        tree(d, x, base, r, rng.choice(("#22341c", "#2a3e1e", "#1e3020")), "#2c4422")


def land_static():
    """Hills, trees, barn, silo, farmhouse, field soil, path: everything that never moves (tinted by the hour)."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rng = random.Random(3)
    ridge(d, 90, 16, "#3a4a5c", 1.0, 0.013, 0.031)  # far blue hills
    ridge(d, 96, 12, "#2e4428", 4.0)  # near green hills
    for _ in range(40):  # faint far trees on the blue hills
        x = rng.randint(0, W)
        y = int(90 - 16 * (0.55 + 0.3 * math.sin(x * 0.013 + 1.0) + 0.15 * math.sin(x * 0.031 + 2.3))) + 2
        d.ellipse([x - 2, y - 4, x + 2, y], fill=hexc("#34445a"))
    kinds = ["oak", "oak", "pine", "pine", "poplar", "birch", "bush", "autumn", "fruit"]
    for _ in range(60):  # treeline on the near hills, many kinds
        x = rng.randint(0, W)
        if 175 < x < 255 and rng.random() < 0.6:
            continue  # thinner behind the middle, where the cards sit
        back_tree(d, rng.choice(kinds), x, rng.randint(93, 99), rng)
    # windmill hill (left)
    d.ellipse([20, 78, 120, 112], fill=hexc("#34502a"))
    # a few trees along the crest of the windmill hill, clear of the sails
    trng = random.Random(5)
    for x, kind in ((30, "oak"), (39, "pine"), (47, "bush"), (98, "birch"), (106, "oak"), (113, "pine")):
        crest = 95 - 17 * math.sqrt(max(0.0, 1 - ((x - 70) / 50.0) ** 2))
        back_tree(d, kind, x, int(crest) + 3, trng)
    # field ground
    d.rectangle([0, 98, W, H], fill=hexc("#33481f"))
    # back crop rows (cabbages / greens), receding
    for i, y in enumerate(range(99, 108, 2)):
        d.line([0, y, W, y], fill=hexc("#2a3e1a" if i % 2 else "#3c5624"))
        for x in range((i * 3) % 4, W, 4 + i // 2):
            d.point((x, y - 1), fill=hexc("#5a7a34"))
    # a dirt path winding down from the windmill's door through the field
    for y in range(90, 99):  # stops where the field begins
        cx, hw = path_at(y)
        d.line([cx - hw, y, cx + hw, y], fill=hexc("#6a5034"))
        d.point((cx - hw, y), fill=hexc("#4a3822"))
        d.point((cx + hw, y), fill=hexc("#4a3822"))
        if y % 3 == 0:
            d.point((cx + rng.randint(-int(hw), int(hw)), y), fill=hexc("#8a6a44"))
    # the barn and silo (right of centre)
    bx, bb = 300, 108
    d.rectangle([bx + 46, bb - 40, bx + 58, bb], fill=hexc("#7a7a72"))
    d.pieslice([bx + 46, bb - 46, bx + 58, bb - 34], 180, 360, fill=hexc("#5a5a58"))
    for y in range(bb - 36, bb, 6):
        d.line([bx + 46, y, bx + 58, y], fill=hexc("#6a6a62"))
    d.line([bx + 46, bb - 40, bx + 46, bb], fill=hexc("#9a9a90"))
    d.rectangle([bx, bb - 26, bx + 42, bb], fill=hexc("#8a2e24"))
    d.polygon([(bx - 4, bb - 25), (bx + 7, bb - 40), (bx + 35, bb - 40), (bx + 46, bb - 25)], fill=hexc("#3a1e18"))
    d.line([bx - 4, bb - 25, bx + 46, bb - 25], fill=hexc("#d8c8a8"))
    for k in range(bx + 3, bx + 42, 4):
        d.line([k, bb - 24, k, bb], fill=hexc("#7a261e"))
    d.rectangle([bx + 14, bb - 16, bx + 28, bb], fill=hexc("#5a1c14"))
    d.rectangle([bx + 14, bb - 16, bx + 28, bb], outline=hexc("#d8c8a8"))
    d.line([bx + 14, bb - 16, bx + 28, bb], fill=hexc("#d8c8a8"))
    d.line([bx + 28, bb - 16, bx + 14, bb], fill=hexc("#d8c8a8"))
    d.line([bx + 21, bb - 40, bx + 21, bb - 46], fill=hexc("#3a2a1a"))  # weathervane pole
    # farmhouse (far right) with chimney
    fx, fb = 378, 110
    d.rectangle([fx, fb - 18, fx + 34, fb], fill=hexc("#8a7458"))
    for y in range(fb - 16, fb, 3):
        d.line([fx, y, fx + 34, y], fill=hexc("#7a654b"))
    d.polygon([(fx - 4, fb - 17), (fx + 17, fb - 32), (fx + 38, fb - 17)], fill=hexc("#4a2e22"))
    d.rectangle([fx + 26, fb - 34, fx + 31, fb - 24], fill=hexc("#5a4a44"))
    d.rectangle([fx + 14, fb - 11, fx + 20, fb], fill=hexc("#3a2618"))
    # paddock path and front soil
    d.polygon([(0, 132), (W, 128), (W, H), (0, H)], fill=hexc("#2a2216"))
    for y in range(134, H, 4):
        d.line([0, y, W, y - 3], fill=hexc("#221a10"))
    return img


def pumpkins(d):
    """In the field, just behind the fence (drawn after the wheat, before the fence)."""
    for px_, py_ in ((228, 129), (238, 130), (262, 128), (420, 129)):
        d.ellipse([px_ - 5, py_ - 6, px_ + 5, py_], fill=hexc("#d8782a"))
        d.line([px_, py_ - 6, px_, py_], fill=hexc("#a8561a"))
        d.line([px_, py_ - 8, px_ + 1, py_ - 6], fill=hexc("#3a5a24"))


def fence(d):
    for x in range(4, W, 18):
        d.rectangle([x, 124, x + 2, 140], fill=hexc("#5a3e24"))
        d.point((x, 124), fill=hexc("#8a6038"))
    for y in (128, 134):
        d.line([0, y, W, y], fill=hexc("#6a4a2c"))
        d.line([0, y + 1, W, y + 1], fill=hexc("#3a2614"))


STATIC = None
WHEAT = [(x + RNG.randint(0, 1), RNG.randint(0, 2), RNG.random()) for x in range(0, W, 3)]
CHICKENS = [(318, 0.0), (332, 1.7), (292, 3.1)]


def windmill(d, t):
    mx, mb = 72, 90
    d.polygon([(mx - 7, mb), (mx + 7, mb), (mx + 4, mb - 26), (mx - 4, mb - 26)], fill=hexc("#c8b898"))
    d.polygon([(mx - 6, mb - 26), (mx + 6, mb - 26), (mx, mb - 33)], fill=hexc("#5a3a28"))
    d.rectangle([mx - 2, mb - 8, mx + 2, mb], fill=hexc("#4a3020"))
    d.point((mx, mb - 17), fill=hexc("#4a3020"))
    hx, hy = mx, mb - 27
    a0 = -t * 0.9  # turns slowly
    for k in range(4):
        a = a0 + k * math.pi / 2
        ca, sa = math.cos(a), math.sin(a)
        L, w = 20, 3.5
        # the sail: a lattice blade offset to one side of the arm
        p = [(hx + ca * 3, hy + sa * 3), (hx + ca * L, hy + sa * L),
             (hx + ca * L - sa * w, hy + sa * L + ca * w), (hx + ca * 5 - sa * w, hy + sa * 5 + ca * w)]
        d.polygon(p, fill=hexc("#d8ccb0"))
        d.line([(hx, hy), (hx + ca * (L + 1), hy + sa * (L + 1))], fill=hexc("#4a3020"))
        for s in (9, 14):
            d.line([(hx + ca * s, hy + sa * s), (hx + ca * s - sa * w, hy + sa * s + ca * w)], fill=hexc("#8a7a5a"))
    d.ellipse([hx - 1, hy - 1, hx + 1, hy + 1], fill=hexc("#2a1a10"))


def weathervane(d, t):
    x, y = 321, 62
    s = math.sin(t * 0.4) * 0.8 + math.sin(t * 1.3) * 0.2  # swings with the gusts
    w = int(round(5 * math.cos(s * 0.9)))
    d.line([x - w, y, x + w, y], fill=hexc("#2a2018"))
    d.polygon([(x + w, y - 1), (x + w + (2 if w >= 0 else -2), y), (x + w, y + 1)], fill=hexc("#2a2018"))
    d.point((x - w, y - 1), fill=hexc("#2a2018"))


def wind(x, t):
    """Gusts rolling across the field from right to left: 0..1."""
    g = 0.5 + 0.5 * math.sin(x * 0.035 + t * 2.4)
    g2 = 0.5 + 0.5 * math.sin(x * 0.011 + t * 0.9)
    return g * 0.65 + g2 * 0.35


def wheat(d, t, lamps):
    # three bands: back short, middle, front tall (in front of the fence's back rail)
    for band, (base, h, step, amp) in enumerate(((112, 5, 2, 1.5), (118, 7, 2, 2.2), (125, 9, 2, 3.2))):
        for x0, jitter, r in WHEAT:
            x = x0 + band
            if band == 2 and 210 < x < 280:
                continue  # the scarecrow's patch
            sway = (wind(x, t) - 0.35) * amp + math.sin(t * 5 + r * 6) * 0.4
            hh = h + jitter
            top = (x + sway, base - hh)
            mid = (x + sway * 0.4, base - hh // 2)
            stem = hexc("#8a7a30") if band else hexc("#6a6a28")
            d.line([(x, base), mid, top], fill=stem)
            head = hexc("#d8b048") if (x // 2 + band) % 3 else hexc("#e8c860")
            d.line([top, (top[0] + sway * 0.3, top[1] - 2)], fill=head, width=1)
            d.point((top[0] - 1, top[1] - 1), fill=hexc("#b88a30"))


def scarecrow(d, t, owl, day=0.0):
    """A dapper scarecrow: patched plaid tailcoat with brass buttons, a red neckerchief, a stitched burlap face, a
    battered top hat with a sunflower, straw tufts at the cuffs and hem; a crow on the hat by day, an owl at night."""
    sx, base = 244, 132
    c = lambda h: hexc(h)
    lean = math.sin(t * 1.1) * 0.8  # the coat flaps a little
    flut = int(round(math.sin(t * 3.1) * 1))  # straw fluttering
    # post and crossbar
    d.line([sx, 96, sx, base], fill=c("#5a3e24"), width=2)
    d.line([sx - 14, 104, sx + 14, 104], fill=c("#5a3e24"), width=2)
    # sleeves along the bar, straw spilling from the cuffs
    for side in (-1, 1):
        x0, x1 = sx + side * 5, sx + side * 13
        d.rectangle([min(x0, x1), 102, max(x0, x1), 106], fill=c("#7a2e2a"))
        d.line([min(x0, x1), 104, max(x0, x1), 104], fill=c("#5a1e1a"))
        cx = sx + side * 14
        for k, dy in enumerate((-1, 1, 3)):
            d.line([(cx, 104 + dy - 1), (cx + side * (2 + k % 2), 104 + dy + (flut if k == 1 else 0))], fill=c("#e0c060"))
    # tailcoat: plaid, tails swinging
    d.polygon([(sx - 6, 101), (sx + 6, 101), (sx + 6, 114), (sx + 6 + lean, 121), (sx + 1 + lean, 117),
               (sx - 1 + lean, 117), (sx - 6 + lean, 121), (sx - 6, 114)], fill=c("#8a3a2e"))
    for x in range(sx - 5, sx + 6, 3):  # plaid
        d.line([x, 102, x + lean * 0.5, 118], fill=c("#6a2a22"))
    for y in (105, 109, 113):
        d.line([sx - 6, y, sx + 6, y], fill=c("#a85a3a"))
    d.rectangle([sx + 2, 109, sx + 5, 112], fill=c("#4a6a9a"))  # a blue patch
    d.point((sx + 3, 110), fill=c("#e8d8b0"))
    d.point((sx + 4, 111), fill=c("#e8d8b0"))
    d.line([sx - 1, 102, sx - 1, 116], fill=c("#5a1e1a"))  # the front
    for y in (106, 110, 114):
        d.point((sx, y), fill=c("#f0c850"))  # brass buttons
    # straw at the hem
    for k, x in enumerate((sx - 5, sx - 2, sx + 2, sx + 5)):
        d.line([(x + lean, 118), (x + lean + (flut if k % 2 else -flut) * 0.5, 121 + k % 2)], fill=c("#e0c060"))
    # red neckerchief
    d.polygon([(sx - 4, 100), (sx + 4, 100), (sx, 104)], fill=c("#c83a2a"))
    d.line([(sx + 2, 101), (sx + 4 + flut, 103)], fill=c("#a82a1e"))
    # burlap head: stitched smile, button eyes, straw poking out
    d.ellipse([sx - 5, 90, sx + 5, 100], fill=c("#c8a870"))
    d.line([sx - 5, 95, sx + 5, 95], fill=c("#b8985e"))
    d.rectangle([sx - 3, 93, sx - 2, 94], fill=c("#1a1410"))
    d.rectangle([sx + 2, 93, sx + 3, 94], fill=c("#1a1410"))
    for x in range(sx - 3, sx + 4, 2):
        d.point((x, 97 + (1 if abs(x - sx) < 2 else 0)), fill=c("#4a2a18"))
    d.line([sx - 1, 99, sx - 1, 100], fill=c("#e0c060"))
    for side in (-1, 1):
        d.line([(sx + side * 5, 93), (sx + side * 7, 94 + flut)], fill=c("#e0c060"))
    # battered top hat, tipped a little, with a gold band and a sunflower
    d.line([sx - 9, 90, sx + 8, 89], fill=c("#2a2230"), width=2)
    d.polygon([(sx - 5, 90), (sx + 5, 89), (sx + 6, 80), (sx - 3, 80)], fill=c("#2e2636"))
    d.line([sx - 3, 80, sx + 6, 80], fill=c("#4a405a"))
    d.line([sx - 5, 87, sx + 5, 86], fill=c("#c9a13a"))
    d.line([sx - 4, 86, sx + 5, 85], fill=c("#c9a13a"))
    fx, fy = sx + 5, 85
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (1, -1), (-1, 1)):
        d.point((fx + dx * 1.5, fy + dy * 1.5), fill=c("#f0c020"))
    d.point((fx, fy), fill=c("#5a3010"))
    if day > 0.3:
        crow(d, sx, t)
    if owl > 0.5:  # an owl perched on the right arm after dark
        ox, oy = sx + 10, 102
        d.ellipse([ox - 3, oy - 8, ox + 3, oy], fill=c("#6a5038"))
        d.polygon([(ox - 3, oy - 7), (ox - 2, oy - 10), (ox - 1, oy - 7)], fill=c("#6a5038"))
        d.polygon([(ox + 1, oy - 7), (ox + 2, oy - 10), (ox + 3, oy - 7)], fill=c("#6a5038"))
        blink = math.sin(t * 0.8) > 0.95
        for ex in (ox - 1, ox + 1):
            d.point((ex, oy - 5), fill=c("#6a5038" if blink else "#f0d060"))
        d.point((ox, oy - 3), fill=c("#c8a060"))


CROW_P = 7.0  # one visit: flies in, sits a while, flies off, gone a while


def crow(d, sx, t):
    """Now and then a crow flies in, lands on the scarecrow's left shoulder, sits looking about and preening, then
    flies off over the field."""
    c = hexc
    ph = (t + 0.4) % CROW_P
    perch = (sx - 9, 101)
    if ph < 1.0:  # flying in from the upper left, gliding down
        k = ph
        e = 1 - (1 - k) ** 2
        x = lerp(sx - 70, perch[0], e)
        y = lerp(58, perch[1], e) - math.sin(k * math.pi) * 6
        fly(d, x, y, t, 1, k > 0.8)
    elif ph < 4.5:  # sitting
        k = ph - 1.0
        look = 1 if math.sin(k * 1.7) > -0.3 else -1  # looks about now and then
        preen = 1.6 < k < 2.2  # dips its head into its feathers
        hop = int(k < 0.15)  # settles
        x, y = perch[0], perch[1] - hop
        d.ellipse([x - 3, y - 5, x + 3, y], fill=c("#1e1e28"))  # body
        d.line([(x - 3 * look, y - 2), (x - 6 * look, y + 1)], fill=c("#1e1e28"), width=2)  # tail
        d.line([(x - 1, y - 3), (x + 2 * look, y - 4)], fill=c("#34344a"))  # wing sheen
        if preen:
            d.rectangle([x - 1, y - 5, x + 1, y - 3], fill=c("#1e1e28"))
            d.point((x - 1 * look, y - 3), fill=c("#d8a040"))
        else:
            hx = x + 2 * look
            d.rectangle([hx - 1, y - 7, hx + 1, y - 5], fill=c("#1e1e28"))
            d.point((hx + 2 * look, y - 6), fill=c("#d8a040"))
            if math.sin(k * 5.3) < 0.9:  # blinks
                d.point((hx + look, y - 7), fill=c("#e8e0c0"))
        d.point((x - 1, y + 1), fill=c("#d8a040"))  # feet on the bar
        d.point((x + 1, y + 1), fill=c("#d8a040"))
    elif ph < 5.6:  # flying off to the upper right
        k = ph - 4.5
        e = k * k
        x = lerp(perch[0], sx + 90, e)
        y = lerp(perch[1], 40, e) - math.sin(k * math.pi) * 4
        fly(d, x, y, t, 1, k < 0.2)


def fly(d, x, y, t, face, low):
    """A crow in flight: wings beat (spread wide when about to land or just taking off)."""
    c = hexc
    up = (t * 14) % 2 < 1
    d.ellipse([x - 3, y - 2, x + 3, y + 1], fill=c("#1e1e28"))
    d.rectangle([x + 3 * face - 1, y - 3, x + 3 * face + 1, y - 1], fill=c("#1e1e28"))
    d.point((x + 5 * face, y - 2), fill=c("#d8a040"))
    d.line([(x - 3 * face, y), (x - 6 * face, y + 1)], fill=c("#1e1e28"), width=2)
    wy = y - 5 if (up and not low) else y + (1 if low else 3)
    d.polygon([(x - 2, y - 1), (x + 1, y - 1), (x - 4, wy)], fill=c("#26263a"))
    d.polygon([(x - 1, y - 1), (x + 2, y - 1), (x + 2, wy - 1)], fill=c("#1e1e28"))


COW_IN, COW_GRAZE, COW_VISIT = 5.0, 10.0, 14.5  # walks in, grazes, walks back out
COW_FROM, COW_AT, COW_Y = -16, 150, 127


def rect(d, box, **kw):
    """d.rectangle with the corners in either order (shapes that flip with the facing)."""
    x0, y0, x1, y1 = box
    d.rectangle([min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)], **kw)


def cow(d, t, ct):
    """A cow ambles in from the left along the front of the field (behind the fence), grazes a while, then turns and ambles off."""
    if ct < 0 or ct >= COW_VISIT:
        return
    c = hexc
    if ct < COW_IN:
        k = ct / COW_IN
        x, face, walking = lerp(COW_FROM, COW_AT, k), 1, True
    elif ct < COW_GRAZE:
        k = ct - COW_IN
        x, face, walking = COW_AT + (1 if 2.2 < k < 2.6 else 0) + (1 if k >= 2.6 else 0), 1, False
    else:
        k = (ct - COW_GRAZE) / (COW_VISIT - COW_GRAZE)
        x, face, walking = lerp(COW_AT + 1, COW_FROM, k), -1, True
    x, y = int(round(x)), COW_Y
    step = int(t * 4) % 2 if walking else 0
    bob = step if walking else 0
    # legs (front and back pairs alternate when walking)
    for lx, ph in ((-4, 0), (-2, 1), (3, 1), (5, 0)):
        lift = 1 if walking and (step == ph) else 0
        d.line([x + lx * face, y - 3, x + lx * face, y - lift], fill=c("#3a2e28"))
    # body: white with black patches
    rect(d, [x - 6, y - 8 - bob, x + 6, y - 3 - bob], fill=c("#e8e4dc"))
    rect(d, [x - 6, y - 7 - bob, x + 6, y - 4 - bob], fill=c("#e8e4dc"))
    rect(d, [x - 3 * face - 1, y - 8 - bob, x - 1 * face, y - 5 - bob], fill=c("#22201e"))
    rect(d, [x + 3 * face, y - 7 - bob, x + 4 * face + face, y - 4 - bob], fill=c("#22201e"))
    d.point((x - 5 * face, y - 4 - bob), fill=c("#22201e"))
    d.line([x - 6, y - 3 - bob, x + 6, y - 3 - bob], fill=c("#bab4aa"))  # belly shade
    d.point((x + 1 * face, y - 2), fill=c("#e8a0a0"))  # udder
    # tail, swishing
    sw = int(round(math.sin(t * (3.0 if not walking else 1.5)) * 1.5))
    tx = x - 7 * face
    d.line([tx, y - 7 - bob, tx - face * 1 + sw * face * 0, y - 3 - bob + abs(sw) // 2], fill=c("#3a2e28"))
    d.point((tx - face + sw, y - 3), fill=c("#22201e"))
    # head: up while walking, down in the grass while grazing (lifting now and then to chew and look)
    grazing = not walking and not (1.0 < (ct - COW_IN) % 2.6 < 1.5)
    hx = x + 8 * face
    hy = y - 3 if grazing else y - 9 - bob
    d.line([x + 6 * face, y - 7 - bob, hx, hy + 1], fill=c("#e8e4dc"), width=2)  # neck
    rect(d, [min(hx, hx + 3 * face), hy, max(hx, hx + 3 * face), hy + 3], fill=c("#e8e4dc"))
    rect(d, [min(hx + 2 * face, hx + 4 * face), hy + 2, max(hx + 2 * face, hx + 4 * face), hy + 4], fill=c("#e8a0a0"))
    d.point((hx + 1 * face, hy + 1), fill=c("#1a1410"))  # eye
    d.point((hx - face, hy - 1), fill=c("#d8d0b8"))  # horn
    ear = 1 if math.sin(t * 2.3) > 0.8 else 0  # ear flick
    d.point((hx - face * 2, hy + ear), fill=c("#22201e"))
    if grazing and int(t * 3) % 2:
        d.point((hx + 3 * face, hy + 4), fill=c("#4a7a2c"))  # a tuft being pulled


def chicken(d, x, t, ph):
    """A hen pottering about: wanders back and forth, pecks now and then."""
    wx_ = x + math.sin(t * 0.5 + ph) * 8
    face = 1 if math.cos(t * 0.5 + ph) > 0 else -1
    peck = (math.sin(t * 3 + ph * 2) > 0.7)
    y = 116
    d.ellipse([wx_ - 3, y - 5, wx_ + 3, y], fill=hexc("#e8e0d0"))
    d.line([wx_ - 3 * face, y - 5, wx_ - 4 * face, y - 7], fill=hexc("#d8d0c0"))
    hx, hy = wx_ + 3 * face, (y - 2 if peck else y - 6)
    d.rectangle([hx - 1, hy - 1, hx, hy], fill=hexc("#e8e0d0"))
    d.point((hx, hy - 2), fill=hexc("#c83a2a"))
    d.point((hx + face, hy), fill=hexc("#e8a040"))
    d.line([wx_ - 1, y, wx_ - 1, y + 1], fill=hexc("#e8a040"))
    d.line([wx_ + 1, y, wx_ + 1, y + 1], fill=hexc("#e8a040"))


def birds(d, t, a):
    if a < 0.2:
        return
    p = (t * 0.07) % 1.4 - 0.2  # a flock crosses now and then
    for i, (dx, dy) in enumerate(((0, 0), (-9, 4), (-9, -4), (-18, 7), (-18, -7))):
        x = W * (1 - p) - dx
        y = 40 + dy + math.sin(t * 0.8) * 3
        up = int((t * 6 + i) % 2)
        c = hexc("#2a2a3a")
        d.line([(x - 3, y - 1 - up * 2 + 1), (x, y), (x + 3, y - 1 - up * 2 + 1)], fill=c)


def smoke(img, t, tod):
    cx, cy = 406, 74
    def draw(d):
        for i in range(7):
            age = (t * 0.35 + i / 7.0) % 1.0
            r = 1.5 + age * 6
            x = cx - age * 26 + math.sin(age * 6 + t) * 2  # the breeze carries it left
            y = cy - age * 40
            g = lerpc((170, 165, 160), (70, 74, 96), tod.night)
            al = int(110 * (1 - age) * (0.6 + 0.4 * tod.day + 0.2))
            d.ellipse([x - r, y - r, x + r, y + r], fill=g + (al,))
    over(img, draw)


# ------------------------------------------------------------------ sky

def _paste(img, layer, x, y):
    """alpha_composite that allows the layer to hang off the edges."""
    l, r = max(0, -x), min(layer.width, W - x)
    if r > l:
        img.alpha_composite(layer.crop((l, 0, r, layer.height)), (x + l, y))


def sky(img, tod, t):
    d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([0, y, W, y], fill=tod.sky_at(y / HZ) + (255,))
    if tod.stars > 0.02:
        def stars(dd):
            for x, y, ph, b in STAR_PTS:
                tw = 0.55 + 0.45 * math.sin(t * 2.5 + ph * 3)
                a = int(255 * tod.stars * tw * (0.4 + 0.6 * b))
                dd.point((x, y), fill=(255, 250, 225, a))
                if b > 0.92:
                    dd.point((x + 1, y), fill=(255, 250, 225, a // 2))
                    dd.point((x - 1, y), fill=(255, 250, 225, a // 2))
                    dd.point((x, y + 1), fill=(255, 250, 225, a // 2))
                    dd.point((x, y - 1), fill=(255, 250, 225, a // 2))
            # a shooting star now and then
            ph = (t * 0.25) % 1.0
            if tod.stars > 0.6 and ph < 0.12:
                k = ph / 0.12
                sx, sy = 150 + k * 70, 14 + k * 18
                for j in range(8):
                    dd.point((sx - j * 2, sy - j * 0.8), fill=(255, 255, 230, int(220 * (1 - j / 8) * (1 - k))))
        over(img, stars)
    for kind, fx, ht in tod.orbs():
        x, y = 16 + fx * (W - 32), HZ + 6 - ht * (HZ - 10)
        if y > HZ + 8:
            continue
        if kind == "sun":
            low = 1 - ht
            col = lerpc((255, 236, 170), (255, 150, 80), clamp(low * 1.4))
            glow(img, x, y, col, 30, 1.0)
            ImageDraw.Draw(img).ellipse([x - 7, y - 7, x + 7, y + 7], fill=col + (255,))
        else:
            glow(img, x, y, (190, 205, 255), 22, 0.7)
            d = ImageDraw.Draw(img)
            d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(232, 232, 214, 255))
            d.ellipse([x - 2, y - 3, x + 1, y], fill=(200, 200, 186, 255))
            d.ellipse([x + 2, y + 1, x + 4, y + 3], fill=(206, 206, 192, 255))

    # cloud colours: lit top catches the sun's colour, base in shadow
    dawnish = clamp(1 - tod.day - tod.night)
    body = lerpc((236, 236, 240), (240, 160, 150), dawnish)
    body = lerpc(body, (52, 58, 88), tod.night)
    hi = lerpc((255, 255, 255), (255, 214, 150), dawnish)
    hi = lerpc(hi, (120, 130, 170), tod.night)  # moonlit rims
    sh = lerpc((190, 200, 222), (150, 90, 120), dawnish)
    sh = lerpc(sh, (34, 38, 62), tod.night)
    for cl in CLOUDS:
        x = int((cl["x"] - t * cl["speed"]) % (W + 160) - 80)
        for mask, col in zip(cl["masks"], (hi, body, sh)):
            a = mask.point(lambda v, k=cl["alpha"]: int(v * k))
            layer = Image.new("RGBA", mask.size, col + (0,))
            layer.putalpha(a)
            img.alpha_composite(layer, (x, cl["y"])) if 0 <= x and x + mask.width <= W else _paste(img, layer, x, cl["y"])


# ------------------------------------------------------------------ one frame

VIGNETTE = None


def vignette():
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    alpha = Image.new("L", (W, H), 255)
    px, pa = shade.load(), alpha.load()
    for y in range(H):
        for x in range(W):
            dx, dy = (x - W / 2) / (W / 2), (y - H / 2) / (H / 2)
            t = clamp(((dx * dx + dy * dy) ** 0.5 - 0.55) / 0.85)
            px[x, y] = (10, 8, 6, int(80 * t))
            e = min(x, y, W - 1 - x, H - 1 - y) / FEATHER
            if e < 1:
                pa[x, y] = int(255 * e * e * (3 - 2 * e))
    return shade, alpha


def frame(hour, t, cow_t=None):
    global STATIC, VIGNETTE
    if STATIC is None:
        STATIC = land_static()
        VIGNETTE = vignette()
    tod = Tod(hour)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    sky(img, tod, t)

    land = STATIC.copy()
    d = ImageDraw.Draw(land)
    windmill(d, t)
    weathervane(d, t)
    if tod.day > 0.3:
        for x, ph in CHICKENS:
            chicken(d, x, t, ph)
    wheat(d, t, tod.lamps)
    scarecrow(d, t, tod.night, tod.day)
    pumpkins(d)
    if tod.day > 0.3:  # the cow grazes along the front of the field, just behind the fence
        if cow_t is None:  # the whole-day views: one visit between 8:00 and 17:00
            cow_t = (hour - 8) / 9.0 * COW_VISIT if 8 <= hour <= 17 else -1
        cow(d, t, cow_t)
    fence(d)
    # the lantern post by the gate
    d.rectangle([196, 112, 197, 140], fill=hexc("#4a3420"))
    d.line([196, 112, 202, 112], fill=hexc("#4a3420"))
    d.rectangle([200, 113, 204, 119], fill=hexc("#3a2a1a"))
    birds(d, t, tod.day)
    img.alpha_composite(tinted(land, tod.tint))
    smoke(img, t, tod)

    # lights: windows, the lantern, fireflies (added after the tint so they glow)
    L = tod.lamps
    if L > 0.02:
        flick = 0.8 + 0.2 * math.sin(t * 13) * math.sin(t * 7.3 + 1)
        dd = ImageDraw.Draw(img)
        warm = (255, 196, 110)
        for (x0, y0, x1, y1) in ((317, 87, 324, 92), (384, 97, 389, 101), (402, 97, 407, 101), (74, 76, 75, 78)):
            c = lerpc(hexc("#2a1c10")[:3], warm, L)
            dd.rectangle([x0, y0, x1, y1], fill=c + (255,))
            glow(img, (x0 + x1) / 2, (y0 + y1) / 2, warm, 9, L * 0.8)
        dd = ImageDraw.Draw(img)
        dd.rectangle([201, 114, 203, 118], fill=lerpc((90, 70, 40), (255, 220, 140), L * flick) + (255,))
        glow(img, 202, 116, (255, 180, 90), 16 * flick, L)
        # a warm wash on the barn door when the lamp's lit
    if tod.night > 0.3:
        rnd = random.Random(11)
        def flies(dd):
            for i in range(22):
                bx, by = rnd.randint(10, W - 10), rnd.randint(100, 132)
                ph = rnd.random() * 6.28
                x = bx + math.sin(t * 0.7 + ph) * 10
                y = by + math.sin(t * 1.1 + ph * 2) * 4
                blink = clamp(math.sin(t * 2.2 + ph * 5) * 1.5)
                a = int(255 * blink * tod.night)
                dd.point((x, y), fill=(220, 255, 140, a))
                dd.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(200, 255, 120, a // 6))
        over(img, flies)
    if tod.mist > 0.02:
        def mist(dd):
            for i, (y, sp) in enumerate(((100, 4), (106, -3), (113, 5), (120, -2))):
                for k in range(6):
                    x = (k * 90 + t * sp * 3 + i * 40) % (W + 140) - 70
                    dd.ellipse([x - 40, y - 3, x + 40, y + 3], fill=(236, 226, 230, int(90 * tod.mist)))
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        mist(ImageDraw.Draw(layer))
        img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(4)))

    img = ImageEnhance.Color(ImageEnhance.Brightness(img).enhance(1.5)).enhance(1.25)
    img.alpha_composite(VIGNETTE[0])
    img.putalpha(VIGNETTE[1])
    return img


# ------------------------------------------------------------------ output

BG = (18, 16, 14, 255)


def on_bg(img, scale=2):
    out = Image.new("RGBA", img.size, BG)
    out.alpha_composite(img)
    return out.resize((img.width * scale, img.height * scale), Image.NEAREST)


def save_gif(frames, path, ms):
    pal = [f.convert("RGB").quantize(colors=255, method=Image.MEDIANCUT) for f in frames]
    pal[0].save(path, save_all=True, append_images=pal[1:], duration=ms, loop=0, optimize=False, disposal=1)


def cards(img, scale=2):
    """Mock node cards over the backdrop, as the node list sits on it."""
    out = img.copy()
    over_ = Image.new("RGBA", out.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(over_)
    s = scale
    for i in range(4):
        x0 = (26 + i * 98) * s
        d.rectangle([x0, 22 * s, x0 + 88 * s, 128 * s], fill=(24, 20, 16, 200), outline=(201, 161, 58, 255), width=s)
        d.rectangle([x0 + 6 * s, 28 * s, x0 + 82 * s, 40 * s], fill=(90, 60, 30, 230))
    out.alpha_composite(over_)
    return out


def main():
    os.chdir(HERE)
    # 1: a whole day, about 16 s (wind and motion keep running)
    n = 160
    frames = [on_bg(frame(24.0 * i / n + 0.0, i * 0.1)) for i in range(n)]
    save_gif(frames, "1-day-night.gif", 100)
    # 2: real-speed motion at a few hours
    for name, hour in (("2-morning.gif", 6.6), ("4-night.gif", 23.0)):
        save_gif([on_bg(frame(hour, i * 0.08)) for i in range(70)], name, 80)
    # midday runs long enough for a whole visit of the cow
    save_gif([on_bg(frame(12.5, i * 0.08, i * 0.08 - 0.3)) for i in range(190)], "3-day.gif", 80)
    # 5: the phases, the current backdrop on top
    rows = [("current", on_bg(finish(current_farming(random.Random(1)))))]
    rows += [(k, on_bg(frame(LOOK_HOUR[k], 3.0))) for k in ("dawn", "day", "dusk", "night")]
    pad, lab = 8, 22
    sheet = Image.new("RGBA", (W * 2 + pad * 2, len(rows) * (H * 2 + lab + pad) + pad), BG)
    dr = ImageDraw.Draw(sheet)
    y = pad
    for name, im in rows:
        dr.text((pad, y + 2), name.upper(), font=font(16), fill=(236, 214, 160, 255))
        sheet.alpha_composite(im, (pad, y + lab))
        y += H * 2 + lab + pad
    sheet.save("5-phases.png")
    # 6: with node cards on top
    cards(on_bg(frame(18.9, 3.0))).save("6-with-cards.png")


if __name__ == "__main__":
    main()
