"""Farming's backdrop (mockups/farm-day-night): a living farm behind the node list that follows the time of day. The
sun and moon cross the sky, clouds drift, the windmill turns, wheat sways in waves of wind, chimney smoke curls; by day
chickens potter about, birds fly over, a crow now and then lands on the scarecrow's shoulder and a cow ambles in to
graze by the fence; at dawn mist lies on the fields; after dark windows and the gate lantern light up, an owl sits on
the scarecrow, fireflies blink and a shooting star falls now and then. FarmBackdrop.cs builds the scene from the layers
drawn here (Art/Farm), all graded as backdrop_kit.finish; those it tints with the hour's light are marked *:
  sky_<look>                        the sky at each look (DayLight: night, dawn, day, dusk; the two the hour falls
                                    between are blended); the sun and moon are DayNight's discs
  stars_<0..1>                      two halves of the stars (twinkled out of step), shooting (a falling star)
  cloud_<i>_<hi|body|shade>         each cloud's lit top, body and shaded base as white sprites (clouds tinted per look)
  land *                            hills, trees, the windmill's tower, barn, silo, farmhouse, field and soil
  sail_<00..11> *                   the windmill's sails over a quarter turn (they look the same each quarter)
  vane_<3..5> *                     the barn's weathervane swinging (its arrow's half-length)
  wheat_<00..31> *                  the wheat in a loop of wind gusts
  scarecrow_<00..11> *              the scarecrow, coat tails and straw fluttering (a loop)
  owl_<0..1> *                      the owl on its arm after dark, eyes open and blinking
  crow_<r|l>_<sit|blink|preen> *    the crow sitting on its shoulder looking right or left; crow_fly_<up|down|low>
  pumpkins *, front *               the pumpkins behind the fence; the fence and lantern post
  cow_<r|l>_<0..1> *                the cow walking (facing right or left, two steps); cow_graze_<0..1>, cow_look
  chicken_<r|l>_<stand|peck> *      a hen
  birds_<0..1> *                    a flock of five, wings up and down
  puff                              a smoke puff (white: sized and coloured by FarmBackdrop)
  windows, lantern                  the lit windows and the lantern with their glow (faded in after dark)
  firefly                           one firefly
  mist_<0..1>                       dawn mist on the fields (cross-faded and drifted)
  vignette                          the darkened edges
  rays_*, shade, wheatlight_*, pools, mote, butterfly_*   the living light layers (farm_light.py), while that setting is on
farm.txt says where each sits: "place <name> <x> <y> <w> <h>" (scene px; a moving sprite's x y are from its anchor),
the clouds' colours and drift, and the smoke's colours. Keep the numbers in step with FarmBackdrop.cs."""

import math
import os
import random

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

from . import farm_light
from .backdrop_kit import FEATHER, H, W
from .core import ART, hexc

LOOKS = ["night", "dawn", "day", "dusk"]  # DayLight.Night .. Dusk
SKY = {  # DayLight.Sky: top to horizon
    "night": ["#0c1020", "#10152a", "#151b33", "#1b223c"],
    "dawn": ["#3b3f78", "#7a5c92", "#d0848a", "#f2b27a"],
    "day": ["#4f86c6", "#6a9fd6", "#8fbbe2", "#bcd8ec"],
    "dusk": ["#2a2858", "#6b3a6e", "#c25a5a", "#f09050"],
}
TINT = {"night": (0.5, 0.55, 0.72), "dawn": (0.95, 0.82, 0.8), "day": (1, 1, 1), "dusk": (1, 0.76, 0.64)}  # DayLight.Tint
HZ = 96  # the horizon row (FarmBackdrop.Horizon)
SAILS = 12  # frames of a quarter turn (FarmBackdrop.SailFrames)
WHEAT_F = 32  # frames of the wheat's loop (FarmBackdrop.WheatFrames)
SCARE_F = 12  # frames of the scarecrow's loop (FarmBackdrop.ScareFrames)
SX = 244  # the scarecrow's post (FarmBackdrop.CrowPerch = SX - 9, 101)
COW_Y = 127  # the cow's hooves (FarmBackdrop.CowY)
HEN_Y = 116  # the hens' feet (FarmBackdrop.HenY)


def lerp(a, b, t):
    return a + (b - a) * t


def lerpc(a, b, t):
    return tuple(int(round(lerp(a[i], b[i], t))) for i in range(len(a)))


def clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))


def grade(img):
    """backdrop_kit.finish's colour pass (the vignette is its own layer), on the colours only: the enhancers would
    change a see-through layer's alpha too."""
    a = img.getchannel("A")
    out = ImageEnhance.Color(ImageEnhance.Brightness(img.convert("RGB")).enhance(1.5)).enhance(1.25).convert("RGBA")
    out.putalpha(a)
    return out


def graded(rgb):
    return grade(Image.new("RGBA", (1, 1), tuple(rgb) + (255,))).getpixel((0, 0))[:3]


def feather(img):
    """backdrop_kit.finish's edges: fade out so the scene melts into the panel."""
    px = img.load()
    for y in range(H):
        for x in range(W):
            e = min(x, y, W - 1 - x, H - 1 - y) / FEATHER
            if e < 1:
                e = e * e * (3 - 2 * e)
                c = px[x, y]
                px[x, y] = (c[0], c[1], c[2], int(c[3] * e))
    return img


def tinted(layer, tint):
    r, g, b, a = layer.split()
    return Image.merge("RGBA", (r.point(lambda v: int(v * tint[0])), g.point(lambda v: int(v * tint[1])),
                                b.point(lambda v: int(v * tint[2])), a))


def glow(img, cx, cy, rgb, r, a=1.0):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for k, al in ((1.0, 16), (0.6, 28), (0.3, 46)):
        rr = r * k
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=tuple(rgb) + (int(al * a),))
    img.alpha_composite(layer)


def canvas():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def drawn(fn, *args):
    """A transparent scene with fn(draw, *args) on it."""
    img = canvas()
    fn(ImageDraw.Draw(img), *args)
    return img


def rect(d, box, **kw):
    """d.rectangle with the corners in either order (shapes that flip with the facing)."""
    x0, y0, x1, y1 = box
    d.rectangle([min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)], **kw)


# ------------------------------------------------------------------ sky

def sky_at(look, f):
    f = clamp(f) * 3
    i = min(2, int(f))
    return lerpc(hexc(SKY[look][i])[:3], hexc(SKY[look][i + 1])[:3], f - i)


def sky(look):
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([0, y, W, y], fill=sky_at(look, y / HZ) + (255,))
    return feather(grade(img))


_srng = random.Random(7)  # the mockup's stars, then its wheat, from one stream
_pts = [(_srng.randint(0, W), _srng.randint(2, HZ - 20), _srng.random() * 6.28, _srng.random()) for _ in range(90)]
STAR_PTS = [(x, y, b) for x, y, _, b in _pts]


def stars(half):
    img = canvas()
    d = ImageDraw.Draw(img)
    for i, (x, y, b) in enumerate(STAR_PTS):
        if i % 2 != half:
            continue
        a = int(255 * (0.4 + 0.6 * b))
        d.point((x, y), fill=(255, 250, 225, a))
        if b > 0.92:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                d.point((x + dx, y + dy), fill=(255, 250, 225, a // 2))
    return feather(grade(img))


SHOOT_AT = (150, 14)  # where a falling star starts (FarmBackdrop: it runs 70 right and 18 down)


def shooting():
    img = canvas()
    d = ImageDraw.Draw(img)
    sx, sy = SHOOT_AT
    for j in range(8):
        d.point((sx - j * 2, sy - j * 0.8), fill=(255, 255, 230, int(220 * (1 - j / 8))))
    return img


# ------------------------------------------------------------------ clouds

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
        for cx in xs:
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


def clouds():
    """Ten clouds: four far (small, low in the sky, slow and faint), the rest near; two are wisps. Each: its three
    tones as white sprites (the sky's top feather baked in), its starting x (left edge), y and drift (px/s)."""
    rng = random.Random(21)
    out = []
    for k in range(10):
        far = k < 4
        wisp = k in (1, 6)
        w = rng.randint(18, 30) if far else rng.randint(34, 70)
        h = rng.randint(6, 8) if far else rng.randint(10, 16)
        if wisp:
            w, h = rng.randint(50, 90), 4
        y = rng.randint(30, 56) if far else rng.randint(4, 40)
        masks = cloud_shape(rng, w, h, wisp)
        x = rng.randint(0, W + 120)
        speed = (1.4 if far else 3.2) * rng.uniform(0.8, 1.25)
        alpha = 0.65 if far else (0.55 if wisp else 0.95)
        sprites = []
        for mask in masks:
            img = Image.new("RGBA", mask.size, (255, 255, 255, 0))
            img.putalpha(mask.point(lambda v, k=alpha: int(v * k)))
            px = img.load()
            for yy in range(img.height):
                e = (y + yy) / FEATHER
                if e >= 1:
                    continue
                e = e * e * (3 - 2 * e)
                for xx in range(img.width):
                    c = px[xx, yy]
                    px[xx, yy] = (c[0], c[1], c[2], int(c[3] * e))
            sprites.append(img)
        out.append(dict(sprites=sprites, x=x, y=y, speed=speed))
    out.sort(key=lambda c: c["speed"])  # far ones drawn first
    return out


CLOUD_COLOURS = {  # hi, body, shade before grading: white by day, sunset-pink at dawn and dusk, moonlit at night
    "day": ((255, 255, 255), (236, 236, 240), (190, 200, 222)),
    "dawn": ((255, 214, 150), (240, 160, 150), (150, 90, 120)),
    "dusk": ((255, 214, 150), (240, 160, 150), (150, 90, 120)),
    "night": ((120, 130, 170), (52, 58, 88), (34, 38, 62)),
}
SMOKE = {"day": (170, 165, 160), "dawn": (170, 165, 160), "dusk": (170, 165, 160), "night": (70, 74, 96)}


# ------------------------------------------------------------------ the land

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


WINDOWS = ((317, 87, 324, 92), (384, 97, 389, 101), (402, 97, 407, 101), (74, 76, 75, 78))  # barn loft, house, windmill
LANTERN = (202, 116)  # the gate lantern's flame (FarmBackdrop: flickers)
CHIMNEY = (406, 74)  # where the smoke leaves (FarmBackdrop.ChimneyX/Y)


def land():
    """Hills, trees, the windmill's tower, barn, silo, farmhouse, field and soil: everything that never moves."""
    img = canvas()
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
    d.ellipse([20, 78, 120, 112], fill=hexc("#34502a"))  # the windmill's hill (left)
    trng = random.Random(5)  # a few trees along its crest, clear of the sails
    for x, kind in ((30, "oak"), (39, "pine"), (47, "bush"), (98, "birch"), (106, "oak"), (113, "pine")):
        crest = 95 - 17 * math.sqrt(max(0.0, 1 - ((x - 70) / 50.0) ** 2))
        back_tree(d, kind, x, int(crest) + 3, trng)
    d.rectangle([0, 98, W, H], fill=hexc("#33481f"))  # the field
    for i, y in enumerate(range(99, 108, 2)):  # back crop rows, receding
        d.line([0, y, W, y], fill=hexc("#2a3e1a" if i % 2 else "#3c5624"))
        for x in range((i * 3) % 4, W, 4 + i // 2):
            d.point((x, y - 1), fill=hexc("#5a7a34"))
    for y in range(90, 99):  # a dirt path down from the windmill's door, stopping at the field
        cx, hw = path_at(y)
        d.line([cx - hw, y, cx + hw, y], fill=hexc("#6a5034"))
        d.point((cx - hw, y), fill=hexc("#4a3822"))
        d.point((cx + hw, y), fill=hexc("#4a3822"))
        if y % 3 == 0:
            d.point((cx + rng.randint(-int(hw), int(hw)), y), fill=hexc("#8a6a44"))
    # the windmill's tower (its sails turn: sail_*)
    mx, mb = 72, 90
    d.polygon([(mx - 7, mb), (mx + 7, mb), (mx + 4, mb - 26), (mx - 4, mb - 26)], fill=hexc("#c8b898"))
    d.polygon([(mx - 6, mb - 26), (mx + 6, mb - 26), (mx, mb - 33)], fill=hexc("#5a3a28"))
    d.rectangle([mx - 2, mb - 8, mx + 2, mb], fill=hexc("#4a3020"))
    d.point((mx, mb - 17), fill=hexc("#4a3020"))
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
    d.line([bx + 21, bb - 40, bx + 21, bb - 46], fill=hexc("#3a2a1a"))  # the weathervane's pole
    # the farmhouse (far right) with its chimney
    fx, fb = 378, 110
    d.rectangle([fx, fb - 18, fx + 34, fb], fill=hexc("#8a7458"))
    for y in range(fb - 16, fb, 3):
        d.line([fx, y, fx + 34, y], fill=hexc("#7a654b"))
    d.polygon([(fx - 4, fb - 17), (fx + 17, fb - 32), (fx + 38, fb - 17)], fill=hexc("#4a2e22"))
    d.rectangle([fx + 26, fb - 34, fx + 31, fb - 24], fill=hexc("#5a4a44"))
    d.rectangle([fx + 14, fb - 11, fx + 20, fb], fill=hexc("#3a2618"))
    for box in WINDOWS:  # dark by day (lit: windows)
        d.rectangle(box, fill=hexc("#2a1c10"))
    # the front soil
    d.polygon([(0, 132), (W, 128), (W, H), (0, H)], fill=hexc("#2a2216"))
    for y in range(134, H, 4):
        d.line([0, y, W, y - 3], fill=hexc("#221a10"))
    return img


def sails(d, frame):
    """The windmill's four lattice sails, turned frame/SAILS of a quarter turn (anticlockwise)."""
    hx, hy = 72, 63
    a0 = -frame / SAILS * math.pi / 2
    for k in range(4):
        a = a0 + k * math.pi / 2
        ca, sa = math.cos(a), math.sin(a)
        L, w = 20, 3.5
        p = [(hx + ca * 3, hy + sa * 3), (hx + ca * L, hy + sa * L),
             (hx + ca * L - sa * w, hy + sa * L + ca * w), (hx + ca * 5 - sa * w, hy + sa * 5 + ca * w)]
        d.polygon(p, fill=hexc("#d8ccb0"))
        d.line([(hx, hy), (hx + ca * (L + 1), hy + sa * (L + 1))], fill=hexc("#4a3020"))
        for s in (9, 14):
            d.line([(hx + ca * s, hy + sa * s), (hx + ca * s - sa * w, hy + sa * s + ca * w)], fill=hexc("#8a7a5a"))
    d.ellipse([hx - 1, hy - 1, hx + 1, hy + 1], fill=hexc("#2a1a10"))


def vane(d, w):
    x, y = 321, 62
    d.line([x - w, y, x + w, y], fill=hexc("#2a2018"))
    d.polygon([(x + w, y - 1), (x + w + 2, y), (x + w, y + 1)], fill=hexc("#2a2018"))
    d.point((x - w, y - 1), fill=hexc("#2a2018"))


WHEAT = [(x + _srng.randint(0, 1), _srng.randint(0, 2), _srng.random()) for x in range(0, W, 3)]


def wheat(d, frame):
    """Three bands (back short, middle, front tall); gusts roll across from right to left, a loop of WHEAT_F frames."""
    u = frame / WHEAT_F
    for band, (base, h, amp) in enumerate(((112, 5, 1.5), (118, 7, 2.2), (125, 9, 3.2))):
        for x0, jitter, r in WHEAT:
            x = x0 + band
            if band == 2 and 210 < x < 280:
                continue  # the scarecrow's patch
            g = 0.5 + 0.5 * math.sin(x * 0.035 + 2 * math.pi * 3 * u)
            g2 = 0.5 + 0.5 * math.sin(x * 0.011 + 2 * math.pi * u)
            sway = (g * 0.65 + g2 * 0.35 - 0.35) * amp + math.sin(2 * math.pi * 5 * u + r * 6) * 0.4
            hh = h + jitter
            top = (x + sway, base - hh)
            mid = (x + sway * 0.4, base - hh // 2)
            d.line([(x, base), mid, top], fill=hexc("#8a7a30") if band else hexc("#6a6a28"))
            head = hexc("#d8b048") if (x // 2 + band) % 3 else hexc("#e8c860")
            d.line([top, (top[0] + sway * 0.3, top[1] - 2)], fill=head, width=1)
            d.point((top[0] - 1, top[1] - 1), fill=hexc("#b88a30"))


def scarecrow(d, frame):
    """A dapper scarecrow: patched plaid tailcoat with brass buttons, a red neckerchief, a stitched burlap face, a
    battered top hat with a sunflower, straw tufts at the cuffs and hem; coat tails and straw flutter (a loop)."""
    sx, base = SX, 132
    c = hexc
    u = frame / SCARE_F
    lean = math.sin(2 * math.pi * u) * 0.8
    flut = int(round(math.sin(2 * math.pi * 3 * u)))
    d.line([sx, 96, sx, base], fill=c("#5a3e24"), width=2)
    d.line([sx - 14, 104, sx + 14, 104], fill=c("#5a3e24"), width=2)
    for side in (-1, 1):
        x0, x1 = sx + side * 5, sx + side * 13
        d.rectangle([min(x0, x1), 102, max(x0, x1), 106], fill=c("#7a2e2a"))
        d.line([min(x0, x1), 104, max(x0, x1), 104], fill=c("#5a1e1a"))
        cx = sx + side * 14
        for k, dy in enumerate((-1, 1, 3)):
            d.line([(cx, 104 + dy - 1), (cx + side * (2 + k % 2), 104 + dy + (flut if k == 1 else 0))], fill=c("#e0c060"))
    d.polygon([(sx - 6, 101), (sx + 6, 101), (sx + 6, 114), (sx + 6 + lean, 121), (sx + 1 + lean, 117),
               (sx - 1 + lean, 117), (sx - 6 + lean, 121), (sx - 6, 114)], fill=c("#8a3a2e"))
    for x in range(sx - 5, sx + 6, 3):  # plaid
        d.line([x, 102, x + lean * 0.5, 118], fill=c("#6a2a22"))
    for y in (105, 109, 113):
        d.line([sx - 6, y, sx + 6, y], fill=c("#a85a3a"))
    d.rectangle([sx + 2, 109, sx + 5, 112], fill=c("#4a6a9a"))  # a blue patch
    d.point((sx + 3, 110), fill=c("#e8d8b0"))
    d.point((sx + 4, 111), fill=c("#e8d8b0"))
    d.line([sx - 1, 102, sx - 1, 116], fill=c("#5a1e1a"))
    for y in (106, 110, 114):
        d.point((sx, y), fill=c("#f0c850"))  # brass buttons
    for k, x in enumerate((sx - 5, sx - 2, sx + 2, sx + 5)):
        d.line([(x + lean, 118), (x + lean + (flut if k % 2 else -flut) * 0.5, 121 + k % 2)], fill=c("#e0c060"))
    d.polygon([(sx - 4, 100), (sx + 4, 100), (sx, 104)], fill=c("#c83a2a"))  # neckerchief
    d.line([(sx + 2, 101), (sx + 4 + flut, 103)], fill=c("#a82a1e"))
    d.ellipse([sx - 5, 90, sx + 5, 100], fill=c("#c8a870"))  # burlap head
    d.line([sx - 5, 95, sx + 5, 95], fill=c("#b8985e"))
    d.rectangle([sx - 3, 93, sx - 2, 94], fill=c("#1a1410"))
    d.rectangle([sx + 2, 93, sx + 3, 94], fill=c("#1a1410"))
    for x in range(sx - 3, sx + 4, 2):
        d.point((x, 97 + (1 if abs(x - sx) < 2 else 0)), fill=c("#4a2a18"))
    d.line([sx - 1, 99, sx - 1, 100], fill=c("#e0c060"))
    for side in (-1, 1):
        d.line([(sx + side * 5, 93), (sx + side * 7, 94 + flut)], fill=c("#e0c060"))
    d.line([sx - 9, 90, sx + 8, 89], fill=c("#2a2230"), width=2)  # top hat
    d.polygon([(sx - 5, 90), (sx + 5, 89), (sx + 6, 80), (sx - 3, 80)], fill=c("#2e2636"))
    d.line([sx - 3, 80, sx + 6, 80], fill=c("#4a405a"))
    d.line([sx - 5, 87, sx + 5, 86], fill=c("#c9a13a"))
    d.line([sx - 4, 86, sx + 5, 85], fill=c("#c9a13a"))
    fx, fy = sx + 5, 85
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (1, -1), (-1, 1)):
        d.point((fx + dx * 1.5, fy + dy * 1.5), fill=c("#f0c020"))
    d.point((fx, fy), fill=c("#5a3010"))


def owl(d, blink):
    """An owl perched on the scarecrow's right arm."""
    c = hexc
    ox, oy = SX + 10, 102
    d.ellipse([ox - 3, oy - 8, ox + 3, oy], fill=c("#6a5038"))
    d.polygon([(ox - 3, oy - 7), (ox - 2, oy - 10), (ox - 1, oy - 7)], fill=c("#6a5038"))
    d.polygon([(ox + 1, oy - 7), (ox + 2, oy - 10), (ox + 3, oy - 7)], fill=c("#6a5038"))
    for ex in (ox - 1, ox + 1):
        d.point((ex, oy - 5), fill=c("#6a5038" if blink else "#f0d060"))
    d.point((ox, oy - 3), fill=c("#c8a060"))


def crow_sit(d, x, y, look, pose):
    """The crow on the scarecrow's shoulder, looking right (1) or left (-1); pose sit, blink or preen."""
    c = hexc
    d.ellipse([x - 3, y - 5, x + 3, y], fill=c("#1e1e28"))
    d.line([(x - 3 * look, y - 2), (x - 6 * look, y + 1)], fill=c("#1e1e28"), width=2)
    d.line([(x - 1, y - 3), (x + 2 * look, y - 4)], fill=c("#34344a"))
    if pose == "preen":  # its head dipped into its feathers
        d.rectangle([x - 1, y - 5, x + 1, y - 3], fill=c("#1e1e28"))
        d.point((x - 1 * look, y - 3), fill=c("#d8a040"))
    else:
        hx = x + 2 * look
        d.rectangle([hx - 1, y - 7, hx + 1, y - 5], fill=c("#1e1e28"))
        d.point((hx + 2 * look, y - 6), fill=c("#d8a040"))
        if pose != "blink":
            d.point((hx + look, y - 7), fill=c("#e8e0c0"))
    d.point((x - 1, y + 1), fill=c("#d8a040"))
    d.point((x + 1, y + 1), fill=c("#d8a040"))


def crow_fly(d, x, y, wings):
    """The crow in flight, facing right: wings up, down, or spread low (landing, taking off)."""
    c = hexc
    d.ellipse([x - 3, y - 2, x + 3, y + 1], fill=c("#1e1e28"))
    d.rectangle([x + 2, y - 3, x + 4, y - 1], fill=c("#1e1e28"))
    d.point((x + 5, y - 2), fill=c("#d8a040"))
    d.line([(x - 3, y), (x - 6, y + 1)], fill=c("#1e1e28"), width=2)
    wy = y - 5 if wings == "up" else y + (1 if wings == "low" else 3)
    d.polygon([(x - 2, y - 1), (x + 1, y - 1), (x - 4, wy)], fill=c("#26263a"))
    d.polygon([(x - 1, y - 1), (x + 2, y - 1), (x + 2, wy - 1)], fill=c("#1e1e28"))


PUMPKINS = ((228, 129), (238, 130), (262, 128), (420, 129))


def pumpkins(d):
    for px_, py_ in PUMPKINS:
        d.ellipse([px_ - 5, py_ - 6, px_ + 5, py_], fill=hexc("#d8782a"))
        d.line([px_, py_ - 6, px_, py_], fill=hexc("#a8561a"))
        d.line([px_, py_ - 8, px_ + 1, py_ - 6], fill=hexc("#3a5a24"))


def front(d):
    """The fence and the lantern post by the gate."""
    for x in range(4, W, 18):
        d.rectangle([x, 124, x + 2, 140], fill=hexc("#5a3e24"))
        d.point((x, 124), fill=hexc("#8a6038"))
    for y in (128, 134):
        d.line([0, y, W, y], fill=hexc("#6a4a2c"))
        d.line([0, y + 1, W, y + 1], fill=hexc("#3a2614"))
    d.rectangle([196, 112, 197, 140], fill=hexc("#4a3420"))
    d.line([196, 112, 202, 112], fill=hexc("#4a3420"))
    d.rectangle([200, 113, 204, 119], fill=hexc("#3a2a1a"))


def cow(d, x, y, face, walking, step=0, grazing=False, tuft=False):
    """A black-and-white cow with its hooves at (x, y): walking (legs alternate, body bobs), grazing (head down in the
    grass, a tuft being pulled) or standing looking about."""
    c = hexc
    bob = step if walking else 0
    for lx, ph in ((-4, 0), (-2, 1), (3, 1), (5, 0)):
        lift = 1 if walking and step == ph else 0
        d.line([x + lx * face, y - 3, x + lx * face, y - lift], fill=c("#3a2e28"))
    rect(d, [x - 6, y - 8 - bob, x + 6, y - 3 - bob], fill=c("#e8e4dc"))
    rect(d, [x - 3 * face - 1, y - 8 - bob, x - 1 * face, y - 5 - bob], fill=c("#22201e"))
    rect(d, [x + 3 * face, y - 7 - bob, x + 4 * face + face, y - 4 - bob], fill=c("#22201e"))
    d.point((x - 5 * face, y - 4 - bob), fill=c("#22201e"))
    d.line([x - 6, y - 3 - bob, x + 6, y - 3 - bob], fill=c("#bab4aa"))
    d.point((x + 1 * face, y - 2), fill=c("#e8a0a0"))
    sw = (1 if step else -1) if walking else (1 if tuft else 0)  # the tail swishing
    tx = x - 7 * face
    d.line([tx, y - 7 - bob, tx - face, y - 3 - bob + abs(sw) // 2], fill=c("#3a2e28"))
    d.point((tx - face + sw, y - 3), fill=c("#22201e"))
    hx = x + 8 * face
    hy = y - 3 if grazing else y - 9 - bob
    d.line([x + 6 * face, y - 7 - bob, hx, hy + 1], fill=c("#e8e4dc"), width=2)
    rect(d, [hx, hy, hx + 3 * face, hy + 3], fill=c("#e8e4dc"))
    rect(d, [hx + 2 * face, hy + 2, hx + 4 * face, hy + 4], fill=c("#e8a0a0"))
    d.point((hx + 1 * face, hy + 1), fill=c("#1a1410"))
    d.point((hx - face, hy - 1), fill=c("#d8d0b8"))
    d.point((hx - face * 2, hy), fill=c("#22201e"))
    if tuft:
        d.point((hx + 3 * face, hy + 4), fill=c("#4a7a2c"))


def chicken(d, x, face, peck):
    y = HEN_Y
    d.ellipse([x - 3, y - 5, x + 3, y], fill=hexc("#e8e0d0"))
    d.line([x - 3 * face, y - 5, x - 4 * face, y - 7], fill=hexc("#d8d0c0"))
    hx, hy = x + 3 * face, (y - 2 if peck else y - 6)
    d.rectangle([min(hx - 1, hx), hy - 1, max(hx - 1, hx), hy], fill=hexc("#e8e0d0"))
    d.point((hx, hy - 2), fill=hexc("#c83a2a"))
    d.point((hx + face, hy), fill=hexc("#e8a040"))
    d.line([x - 1, y, x - 1, y + 1], fill=hexc("#e8a040"))
    d.line([x + 1, y, x + 1, y + 1], fill=hexc("#e8a040"))


def birds(d, x0, y0, frame):
    """A flock of five in a V, the leader at (x0, y0) flying left, wings beating out of step."""
    for i, (dx, dy) in enumerate(((0, 0), (-9, 4), (-9, -4), (-18, 7), (-18, -7))):
        x, y = x0 - dx, y0 + dy
        up = (frame + i) % 2
        d.line([(x - 3, y - up * 2), (x, y), (x + 3, y - up * 2)], fill=hexc("#2a2a3a"))


def puff():
    img = Image.new("RGBA", (15, 15), (0, 0, 0, 0))
    ImageDraw.Draw(img).ellipse([0, 0, 14, 14], fill=(255, 255, 255, 255))
    return img


def windows():
    """The windows lit and the glow round them (faded in after dark)."""
    img = canvas()
    warm = (255, 196, 110)
    for (x0, y0, x1, y1) in WINDOWS:
        glow(img, (x0 + x1) / 2, (y0 + y1) / 2, warm, 9, 0.8)
    d = ImageDraw.Draw(img)
    for box in WINDOWS:
        d.rectangle(box, fill=warm + (255,))
    return img


def lantern():
    img = canvas()
    glow(img, LANTERN[0], LANTERN[1], (255, 180, 90), 16)
    ImageDraw.Draw(img).rectangle([201, 114, 203, 118], fill=(255, 220, 140, 255))
    return img


def firefly():
    img = Image.new("RGBA", (5, 5), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([0, 0, 4, 4], fill=(200, 255, 120, 42))
    d.point((2, 2), fill=(220, 255, 140, 255))
    return img


def mist(k):
    """Soft bands of mist lying on the fields (two of them, cross-faded and drifted by FarmBackdrop)."""
    img = canvas()
    d = ImageDraw.Draw(img)
    for i, (y, sp) in enumerate(((100, 4), (106, -3), (113, 5), (120, -2))):
        for j in range(6):
            x = (j * 90 + k * 47 * sp + i * 40) % (W + 140) - 70
            d.ellipse([x - 40, y - 3, x + 40, y + 3], fill=(236, 226, 230, 90))
    return feather(grade(img.filter(ImageFilter.GaussianBlur(4))))


def vignette():
    img = canvas()
    px = img.load()
    for y in range(H):
        for x in range(W):
            dx, dy = (x - W / 2) / (W / 2), (y - H / 2) / (H / 2)
            t = clamp(((dx * dx + dy * dy) ** 0.5 - 0.55) / 0.85)
            px[x, y] = (10, 8, 6, int(80 * t))
    return feather(img)


# ------------------------------------------------------------------ the layers

# Where the moving sprites are drawn to cut them out: their anchor (FarmBackdrop places them by it).
COW_AT = (200, COW_Y)
HEN_AT = (200, HEN_Y)
CROW_AT = (200, 100)
BIRDS_AT = (200, 40)


def layers():
    """name -> (image, anchor, graded): every layer of the scene. Frames of one thing share a size (their union)."""
    groups = []  # [(names, images, anchor, grade)]

    def group(items, anchor=(0, 0), do_grade=True, do_feather=False):
        names = [n for n, _ in items]
        imgs = [feather(i) if do_feather else i for _, i in items]
        groups.append((names, imgs, anchor, do_grade))

    group([("land", land())], do_feather=True)
    group([("sail_%02d" % f, drawn(sails, f)) for f in range(SAILS)])
    group([("vane_%d" % w, drawn(vane, w)) for w in (3, 4, 5)])
    group([("wheat_%02d" % f, drawn(wheat, f)) for f in range(WHEAT_F)], do_feather=True)
    group([("scarecrow_%02d" % f, drawn(scarecrow, f)) for f in range(SCARE_F)])
    group([("owl_%d" % b, drawn(owl, bool(b))) for b in (0, 1)])
    group([("pumpkins", drawn(pumpkins))], do_feather=True)
    group([("front", drawn(front))], do_feather=True)
    cx, cy = CROW_AT
    sit = [("crow_%s_%s" % ("r" if look > 0 else "l", pose), drawn(crow_sit, cx, cy, look, pose))
           for look in (1, -1) for pose in ("sit", "blink", "preen")]
    group(sit + [("crow_fly_" + w, drawn(crow_fly, cx, cy, w)) for w in ("up", "down", "low")], CROW_AT)
    x, y = COW_AT
    cows = [("cow_%s_%d" % ("r" if f > 0 else "l", s), drawn(cow, x, y, f, True, s)) for f in (1, -1) for s in (0, 1)]
    cows += [("cow_graze_%d" % k, drawn(cow, x, y, 1, False, 0, True, bool(k))) for k in (0, 1)]
    cows.append(("cow_look", drawn(cow, x, y, 1, False)))
    group(cows, COW_AT)
    x, _ = HEN_AT
    group([("chicken_%s_%s" % ("r" if f > 0 else "l", "peck" if p else "stand"), drawn(chicken, x, f, p))
           for f in (1, -1) for p in (False, True)], HEN_AT)
    group([("birds_%d" % f, drawn(birds, BIRDS_AT[0], BIRDS_AT[1], f)) for f in (0, 1)], BIRDS_AT)
    group([("windows", windows())])
    group([("lantern", lantern())])
    group([("shooting", shooting())], SHOOT_AT, do_grade=False)
    out = {}
    for names, imgs, (ax, ay), do_grade in groups:
        box = None
        for i in imgs:
            b = i.getchannel("A").getbbox()
            if b is None:
                continue
            box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
        for n, i in zip(names, imgs):
            i = i.crop(box)
            out[n] = (grade(i) if do_grade else i, (box[0] - ax, box[1] - ay))
    for look in LOOKS:
        out["sky_" + look] = (sky(look), (0, 0))
    for half in (0, 1):
        out["stars_%d" % half] = (stars(half), (0, 0))
        out["mist_%d" % half] = (mist(half), (0, 0))
    out["vignette"] = (vignette(), (0, 0))
    out["puff"] = (puff(), (-7, -7))
    out["firefly"] = (grade(firefly()), (-2, -2))
    return out


def spec(lay, cl):
    lines = ["# Generated by Tools/ArtGen art/farm_backdrop.py: where Farming's backdrop layers sit (FarmBackdrop). Don't edit."]
    for name in sorted(lay):
        img, (x, y) = lay[name]
        lines.append("place %s %d %d %d %d" % (name, x, y, img.width, img.height))
    for look in LOOKS:
        lines.append("colour %s %s" % (look, " ".join("%02x%02x%02x" % graded(c) for c in CLOUD_COLOURS[look])))
        lines.append("smoke %s %02x%02x%02x" % ((look,) + graded(SMOKE[look])))
    for i, c in enumerate(cl):
        w, h = c["sprites"][0].size
        lines.append("cloud %d %d %d %.2f %d %d" % (i, c["x"], c["y"], c["speed"], w, h))
    return "\n".join(lines) + "\n"


def build(blur_px):
    """Art/Farm (every layer and farm.txt) and Art/BackdropBlur/farming (the still without its animals, blurred)."""
    d = os.path.join(ART, "Farm")
    os.makedirs(d, exist_ok=True)
    for old in os.listdir(d):  # all generated: clear renamed ones
        if old.endswith(".png") or old.endswith(".txt"):
            os.remove(os.path.join(d, old))
    lay = layers()
    lay.update(farm_light.layers(lay, WINDOWS, LANTERN))  # the living light layers (Settings), over the farm
    for name, (img, _) in lay.items():
        img.save(os.path.join(d, name + ".png"))
    cl = clouds()
    for i, c in enumerate(cl):
        for part, img in zip(("hi", "body", "shade"), c["sprites"]):
            img.save(os.path.join(d, "cloud_%d_%s.png" % (i, part)))
    with open(os.path.join(d, "farm.txt"), "w") as f:
        f.write(spec(lay, cl))
    still("day", False, lay).filter(ImageFilter.GaussianBlur(blur_px)).save(
        os.path.join(ART, "BackdropBlur", "farming.png"))


# ------------------------------------------------------------------ stills (the Backdrops picture and the sheet)

def still(look, animals=True, lay=None, extras=()):
    """The farm at a look as one picture (moving parts at their first frame). animals: the hens; extras: more sprite
    names with their anchors [(name, x, y)] (the sheet shows the crow, cow and owl)."""
    lay = lay or layers()
    tint = TINT[look]
    img = lay["sky_" + look][0].copy()

    def put(name, x=0, y=0, tinted_=True, alpha=1.0):
        im, (ox, oy) = lay[name]
        if tinted_:
            im = tinted(im, tint)
        if alpha < 1:
            im = im.copy()
            im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
        layer = canvas()
        layer.paste(im, (x + ox, y + oy))
        img.alpha_composite(layer)
    night = look == "night"
    if night:
        put("stars_0", tinted_=False)
        put("stars_1", tinted_=False)
    for c in clouds():  # where they start (FarmBackdrop: drifting left, wrapping round)
        for part, spr in enumerate(c["sprites"]):
            col = graded(CLOUD_COLOURS[look][part])
            layer = canvas()
            layer.paste(tinted(spr, tuple(v / 255 for v in col)), (c["x"] % (W + 160) - 80, c["y"]))
            img.alpha_composite(layer)
    for name in ("land", "sail_00", "vane_4"):
        put(name)
    if animals and look != "night":
        for x, f in ((318, 1), (332, -1), (292, 1)):
            put("chicken_%s_stand" % ("r" if f > 0 else "l"), x, HEN_Y)
    put("wheat_00")
    put("scarecrow_00")
    put("pumpkins")
    for name, x, y in extras:
        put(name, x, y)
    put("front")
    lamps = {"night": 1.0, "dawn": 0.35, "day": 0.0, "dusk": 0.6}[look]
    if lamps > 0:
        put("windows", tinted_=False, alpha=lamps)
        put("lantern", tinted_=False, alpha=lamps)
    if look == "dawn":
        put("mist_0", tinted_=False, alpha=0.8)
    img.alpha_composite(lay["vignette"][0])
    return img


def sheet():
    """out/farm_sheet.png: the farm at each look, with the crow and cow by day and the owl at night."""
    lay = layers()
    pad = 12
    img = Image.new("RGBA", (pad + 2 * (W + pad), pad + 2 * (H + pad)), (18, 16, 14, 255))
    for i, look in enumerate(("dawn", "day", "dusk", "night")):
        extras = []
        if look == "day":
            extras = [("crow_r_sit", SX - 9, 101), ("cow_graze_1", 150, COW_Y)]
        elif look == "dusk":
            extras = [("cow_l_0", 90, COW_Y), ("birds_0", 300, 40)]
        elif look == "night":
            extras = [("owl_0", 0, 0)]
        im = still(look, True, lay, extras)
        img.alpha_composite(im, (pad + (i % 2) * (W + pad), pad + (i // 2) * (H + pad)))
    return img.resize((img.width * 2, img.height * 2), Image.NEAREST)
