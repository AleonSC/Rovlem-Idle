"""Husbandry's barn (mockups/husbandry-barn): the skill backdrop (Backdrops/husbandry) is the inside of a barn with pens.

- the scene: plank walls under the rafters, hay lofts on both sides (bales and a ladder on the left, clay crocks and a
  jug on the right), the big double door open on the yard (a dirt path winding off to the trees) with a shelf of jars
  across its top, high windows, two hanging lanterns, tools and a coil of rope on the wall, straw on the floor and a
  packed-earth aisle. Pens along the front: cows at a hay rack, pigs in the mud by a trough, sheep, hens on a roost by
  the nest boxes. Drawn without its animals: they move (BackdropFx loops, cut per pen, see fx());
- day and night: the yard and the sky in the door and windows (the sun and moon arc across the doorway, stars at
  night), the light shafts (gold by day, pink at dawn, orange at dusk, blue moonlight), the barn's light and the
  lanterns (lit from dusk to dawn). Drawn every half hour like Inscription's windows (library.FRAMES; BackdropLight/
  husbandry_<nn>, WindowLight.cs); the animals and the cat take the hour's light as a tint (BackdropFx "daytint");
- the cat: a ginger barn cat dozes on the right loft, walks to its edge, jumps up to the door shelf, crosses it and
  drops to its bowl on the left loft: it looks around, eats, looks around, licks a paw, then goes back the same way and
  lies down again (BackdropFx "walker", once round every CAT_SECONDS). A swallow darts under the rafters now and then;
- portrait (BackdropsPortrait/husbandry): the same barn, tall: the door, the loft, a cow's pen and the hens.
"""

import math
import random

from PIL import Image, ImageChops, ImageDraw, ImageEnhance

from .core import hexc
from .backdrop_kit import FEATHER, H, W, finish, mix, planks
from .library import KEY_HOURS

FLOOR = 134  # where the animals' hooves stand
RAIL = (123, 129)  # the two front rails of the pens
DOOR = (196, 52, 236, FLOOR - 7)  # the opening of the big door
WINDOWS = [(70, 39), (350, 39)]  # top-left of each high window's glass (12x11)
LANTERNS = [(120, 31), (300, 31)]  # hooks
BOWL = (90, 56)  # left end of the cat's food bowl, on the left loft floor
LOOP_FRAMES, LOOP_FPS = 48, 12  # the animals' loops: 4 s

NIGHT, DAWN, DAY, DUSK = range(4)  # DayLight.Night .. Dusk
KEY_LOOKS = [NIGHT, NIGHT, DAWN, DAY, DAY, DUSK, NIGHT, NIGHT]  # DayLight.KeyLooks
SKY = [["#0c1020", "#10152a", "#151b33", "#1b223c"], ["#3b3f78", "#7a5c92", "#d0848a", "#f2b27a"],
       ["#4f86c6", "#6a9fd6", "#8fbbe2", "#bcd8ec"], ["#2a2858", "#6b3a6e", "#c25a5a", "#f09050"]]  # DayLight.Sky
LAND = [(0.55, 0.6, 0.85), (0.95, 0.85, 0.9), (1.55, 1.6, 1.5), (1.0, 0.8, 0.75)]  # DayLight.Land
INSIDE = [(0.66, 0.7, 0.92), (0.88, 0.8, 0.82), (1.0, 0.97, 0.9), (0.95, 0.8, 0.72)]  # the barn's light, per look
SHAFT = [((150, 170, 220), 1.0), ((255, 190, 170), 1.3), ((255, 236, 180), 2.2), ((255, 170, 110), 1.6)]
LAMP = [1.0, 0.45, 0.0, 0.85]  # how lit the lanterns are
STARS = [1.0, 0.15, 0.0, 0.1]


def c(h, a=255):
    return hexc(h, a)


def glow(img, cx, cy, rgb, scale=1.0, strength=70):
    """A soft round light with a smooth falloff (backdrop_kit.glow's stacked discs show rings this large)."""
    r = max(2, int(40 * scale))
    g = Image.radial_gradient("L").resize((2 * r, 2 * r), Image.BILINEAR)
    layer = Image.new("RGBA", (2 * r, 2 * r), rgb + (0,))
    layer.putalpha(g.point(lambda v: int(strength * max(0.0, 1 - v / 181) ** 2)))  # 181: the gradient at radius r
    full = Image.new("RGBA", img.size, (0, 0, 0, 0))
    full.paste(layer, (cx - r, cy - r))
    img.alpha_composite(full)


def bale(d, x, y):
    d.rectangle([x, y, x + 20, y + 12], fill=c("#c8a448"))
    d.rectangle([x, y, x + 20, y + 2], fill=c("#e0c060"))
    for k in (x + 5, x + 15):
        d.line([k, y, k, y + 12], fill=c("#8a6a28"))
    for k in range(x + 1, x + 20, 3):
        d.point((k, y + 7), fill=c("#a8883a"))


# ------------------------------------------------------------------ the barn, behind the animals

def _back(rng):
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([0, y, W, y], fill=mix(c("#120c08"), c("#3a2818"), min(1, y / 110)))
    planks(d, 0, 30, W, FLOOR - 6, ["#3a2618", "#352214", "#3f2a19", "#312014"], rng, w=10)
    dx0, dy0, dx1, _ = DOOR
    # a shelf across the top of the doorway, on two brackets, with a few jars (the cat crosses it)
    d.rectangle([184, 40, 248, 42], fill=c("#6a4428"))
    d.line([184, 40, 248, 40], fill=c("#9a6a3a"))
    d.line([184, 43, 248, 43], fill=c("#22160c"))
    for bx in (188, 242):
        d.polygon([(bx, 43), (bx + 2, 43), (bx + 2, 49)], fill=c("#4a2c18"))
    for jx, jc in ((200, "#6a8a7a"), (206, "#8a6a4a"), (232, "#7a7a8a")):
        d.rectangle([jx, 35, jx + 3, 39], fill=c(jc))
        d.point((jx + 1, 34), fill=c("#3a2a1a"))
    # the door frame and its leaves swung open against the wall, X-braced (the yard is drawn by _outside)
    d.rectangle([dx0 - 3, dy0 - 3, dx1 + 3, dy0 - 1], fill=c("#2a1a10"))
    for x in (dx0 - 3, dx1 + 1):
        d.rectangle([x, dy0, x + 2, FLOOR - 6], fill=c("#2a1a10"))
    for lx in (dx0 - 22, dx1 + 4):
        d.rectangle([lx, dy0, lx + 18, FLOOR - 7], fill=c("#6a3a22"), outline=c("#8a5030"))
        d.line([lx, dy0, lx + 18, FLOOR - 7], fill=c("#8a5030"), width=2)
        d.line([lx + 18, dy0, lx, FLOOR - 7], fill=c("#8a5030"), width=2)
    for wx0, wy0 in WINDOWS:  # frames of the high windows
        d.rectangle([wx0 - 1, wy0 - 1, wx0 + 12, wy0 + 11], fill=c("#2a1a10"))
    # roof: rafters and trusses fading up into the dark, a tie beam
    for x in range(-40, W + 40, 48):
        d.line([x, 0, x + 30, 30], fill=c("#2a1a10"), width=3)
        d.line([x + 60, 0, x + 30, 30], fill=c("#2a1a10"), width=3)
    d.rectangle([0, 26, W, 31], fill=c("#3a2414"))
    d.line([0, 26, W, 26], fill=c("#5a3a22"))
    # hayloft on the left: a floor on a post, bales, a ladder
    d.rectangle([0, 56, 120, 60], fill=c("#4a2c18"))
    d.line([0, 56, 120, 56], fill=c("#6a4428"))
    for bx, by in ((4, 44), (26, 44), (48, 44), (14, 32), (36, 32)):
        bale(d, bx, by)
    for k in range(4):
        d.line([100 + k, 61, 100 + k, FLOOR], fill=c("#3a2414"))
    for y in range(64, FLOOR - 4, 7):
        d.line([126, y, 134, y], fill=c("#7a5232"))
    d.line([125, 54, 125, FLOOR - 4], fill=c("#6a4428"))
    d.line([135, 54, 135, FLOOR - 4], fill=c("#6a4428"))
    _bowl(d)
    # loft on the right: bales, a clay crock with a lid, a jug, a small pot
    d.rectangle([330, 62, W, 66], fill=c("#4a2c18"))
    d.line([330, 62, W, 62], fill=c("#6a4428"))
    for bx in (386, 408):
        bale(d, bx, 50)
    d.rectangle([337, 52, 347, 61], fill=c("#9a5a34"))
    d.rectangle([336, 54, 348, 59], fill=c("#9a5a34"))
    d.line([337, 52, 347, 52], fill=c("#b8744a"))
    d.line([338, 56, 346, 56], fill=c("#6a3a20"))
    d.rectangle([339, 50, 345, 51], fill=c("#6a4428"))
    d.point((342, 49), fill=c("#6a4428"))
    d.polygon([(351, 61), (350, 56), (352, 53), (352, 50), (356, 50), (356, 53), (358, 56), (357, 61)], fill=c("#c8a070"))
    d.line([351, 59, 357, 59], fill=c("#8a6a44"))
    d.line([351, 50, 357, 50], fill=c("#8a6a44"))
    d.arc([356, 51, 361, 57], 270, 90, fill=c("#a8805a"))
    d.ellipse([360, 56, 366, 62], fill=c("#4a3a30"))
    d.line([361, 56, 365, 56], fill=c("#6a5a4a"))
    # tools on the wall: pitchfork, rake, a coil of rope on a peg, a horseshoe
    d.line([150, 70, 150, 104], fill=c("#8a6a40"))
    for k in (147, 150, 153):
        d.line([k, 64, k, 70], fill=c("#9a9aa0"))
    d.line([147, 70, 153, 70], fill=c("#9a9aa0"))
    d.line([160, 72, 160, 104], fill=c("#8a6a40"))
    d.line([156, 72, 164, 72], fill=c("#9a9aa0"))
    d.rectangle([284, 72, 286, 74], fill=c("#3a2414"))
    for k, (w_, h_) in enumerate(((12, 18), (11, 17), (10, 16))):
        x0 = 285 - w_ // 2 + k - 1
        d.arc([x0, 73, x0 + w_, 73 + h_], 0, 360, fill=c(["#7a5a34", "#8a6a40", "#6a4a2c"][k]))
    d.line([288, 86, 289, 95], fill=c("#7a5a34"))
    d.arc([254, 72, 268, 86], 200, 340, fill=c("#9a9aa0"), width=2)
    # floor: packed earth and straw; the path from the door runs down the aisle, worn clear of straw
    d.rectangle([0, FLOOR - 6, W, H], fill=c("#4a3420"))
    for _ in range(420):
        x, y = rng.randrange(W), rng.randrange(FLOOR - 6, H)
        d.line([x, y, x + rng.randint(1, 3), y + rng.randint(-1, 1)], fill=c(rng.choice(["#8a7030", "#7a6028", "#a8883a", "#5a3e24"])))
    d.polygon([(196, FLOOR - 6), (236, FLOOR - 6), (246, H), (186, H)], fill=c("#4e3a22"))
    for _ in range(25):
        d.point((rng.randint(190, 242), rng.randint(FLOOR - 5, H - 1)), fill=c(rng.choice(["#5e4630", "#3e2c18", "#8a7030"])))
    d.ellipse([140, FLOOR - 6, 196, FLOOR + 4], fill=c("#3a2614"))  # the pig pen's mud
    d.ellipse([148, FLOOR - 4, 186, FLOOR + 2], fill=c("#2e1e10"))
    for px in (100, 136, 192, 240, 322):  # low walls between the pens
        d.rectangle([px, 108, px + 3, FLOOR], fill=c("#5a3a22"))
        d.point((px + 1, 108), fill=c("#8a6038"))
    # the cows' hay rack, the pigs' trough, the hens' nest boxes and roost
    d.rectangle([14, 96, 64, 100], fill=c("#5a3a22"))
    for k in range(16, 64, 4):
        d.line([k, 100, k + 2, 110], fill=c("#5a3a22"))
    for _ in range(80):
        d.point((rng.randint(16, 62), rng.randint(90, 100)), fill=c(rng.choice(["#d8b860", "#b8963c"])))
    d.polygon([(150, 124), (180, 124), (177, 131), (153, 131)], fill=c("#6a4a2c"))
    d.line([152, 125, 178, 125], fill=c("#7a6a40"))
    for k in range(3):
        nx = 338 + k * 20
        d.rectangle([nx, 92, nx + 16, 104], fill=c("#5a3a22"))
        d.rectangle([nx + 2, 95, nx + 14, 104], fill=c("#22160c"))
        for _ in range(12):
            d.point((nx + rng.randint(2, 14), rng.randint(100, 104)), fill=c("#d8b860"))
    d.line([330, 112, 404, 112], fill=c("#7a5232"), width=2)
    return img


def _bowl(d):
    x, y = BOWL
    d.rectangle([x, y - 3, x + 8, y - 1], fill=c("#4a6a9a"))
    d.line([x - 1, y - 4, x + 9, y - 4], fill=c("#6a8aba"))
    d.line([x + 1, y, x + 7, y], fill=c("#2a3a5a"))
    for k in (1, 3, 5, 7):
        d.point((x + k, y - 5), fill=c("#8a5a30"))


def _front(rng):
    """The pens' front rails and posts, in front of the animals, and straw in the foreground."""
    img = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(img)
    for x0, x1 in ((0, 192), (240, W)):  # the aisle in the middle stays open
        for y in RAIL:
            d.rectangle([x0, y, x1, y + 2], fill=c("#7a5232"))
            d.line([x0, y, x1, y], fill=c("#a07040"))
            d.line([x0, y + 3, x1, y + 3], fill=c("#2a1a0c"))
        for x in range(x0, x1 + 1, 32):
            d.rectangle([x, 119, x + 3, FLOOR + 2], fill=c("#6a4428"))
            d.line([x, 119, x + 3, 119], fill=c("#a07040"))
    d.line([292, 123, 316, 129], fill=c("#7a5232"), width=2)  # the sheep pen's gate
    for _ in range(70):
        x, y = rng.randrange(W), rng.randrange(FLOOR + 2, H)
        d.line([x, y, x + rng.randint(2, 4), y - rng.randint(0, 2)], fill=c(rng.choice(["#a8883a", "#c8a448", "#7a5a24"])))
    return img


# ------------------------------------------------------------------ the hour's light

def look_at(hour):
    """Weights of the four looks at this hour (DayLight.Blend)."""
    for k in range(len(KEY_HOURS) - 1):
        if KEY_HOURS[k] <= hour <= KEY_HOURS[k + 1]:
            f = (hour - KEY_HOURS[k]) / (KEY_HOURS[k + 1] - KEY_HOURS[k])
            w = [0.0] * 4
            w[KEY_LOOKS[k]] += 1 - f
            w[KEY_LOOKS[k + 1]] += f
            return w
    return [0.0, 0.0, 1.0, 0.0]


def _blend(w, vals):
    return tuple(sum(w[k] * vals[k][j] for k in range(4)) for j in range(len(vals[0])))


def _blend_hex(w, cols):
    return tuple(int(sum(w[k] * hexc(cols[k])[j] for k in range(4))) for j in range(3)) + (255,)


def _outside(img, hour, w):
    """The yard through the door (sky, sun or moon, stars, trees, the dirt path) and the sky in the high windows."""
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = DOOR
    bands = [_blend_hex(w, [SKY[k][b] for k in range(4)]) for b in range(4)]
    for y in range(y0, 104):
        f = (y - y0) / (104 - y0) * 3
        b = min(2, int(f))
        d.line([x0, y, x1, y], fill=mix(bands[b], bands[b + 1], f - b))
    r = random.Random(3)
    sa = sum(w[k] * STARS[k] for k in range(4))
    for _ in range(10):
        d.point((r.randint(x0, x1), r.randint(y0, 90)), fill=(230, 230, 210, int(220 * sa)))
    for rise, span, col, rad in ((5.5, 14.0, "#fff0b0", 4), (19.0, 11.0, "#e8e4c8", 3)):  # the sun, then the moon
        p = ((hour - rise) % 24) / span
        if 0 <= p <= 1:
            cx, cy = int(x0 + 4 + p * (x1 - x0 - 8)), int(104 - 46 * math.sin(p * math.pi))
            if rad == 4:
                glow(img, cx, cy, (255, 220, 150), 0.5)
                d = ImageDraw.Draw(img)
            d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=c(col))
    lk = _blend(w, LAND)

    def lit(rgb):
        return tuple(min(255, int(v * lk[j])) for j, v in enumerate(rgb)) + (255,)

    for tx, kind, th in ((x0 + 3, "pine", 16), (x0 + 11, "round", 12), (x0 + 30, "round", 14), (x1 - 2, "pine", 13)):
        if kind == "pine":
            for k in range(4):
                ty, ww = 104 - th + k * th // 5, (k + 2) * th // 10
                d.polygon([(tx, ty), (tx - ww, ty + th // 3), (tx + ww, ty + th // 3)], fill=lit((0x1e, 0x30, 0x22)))
        else:
            d.line([tx, 104 - th // 2, tx, 104], fill=lit((0x3a, 0x2a, 0x1a)))
            rr = th // 3
            for ox, oy in ((-2, 0), (2, 0), (0, -2), (0, 1)):
                d.ellipse([tx + ox - rr, 104 - th + rr + oy - rr, tx + ox + rr, 104 - th + rr + oy + rr], fill=lit((0x24, 0x3a, 0x24)))
    for x in range(x0, x1 + 1):
        d.point((x, 104 + int(2 * math.sin(x / 5))), fill=lit((0x2a, 0x3a, 0x2a)))
    d.rectangle([x0, 106, x1, y1], fill=lit((0x2a, 0x3a, 0x2a)))
    mid = (x0 + x1) // 2
    for y in range(105, y1 + 1):  # the dirt path, winding off towards the trees
        f = (y - 105) / (y1 - 105)
        half, cx = 1 + f * 13, mid + 6 * (1 - f) * math.sin(f * 3)
        d.line([int(cx - half), y, int(cx + half), y], fill=lit((0x6a, 0x4e, 0x30)))
        if y % 3 == 0:
            d.point((int(cx - half * 0.4), y), fill=lit((0x5a, 0x40, 0x26)))
            d.point((int(cx + half * 0.5), y), fill=lit((0x7a, 0x5c, 0x3a)))
    for wx0, wy0 in WINDOWS:
        d.rectangle([wx0, wy0, wx0 + 11, wy0 + 10], fill=bands[1])
        d.line([wx0 + 6, wy0, wx0 + 6, wy0 + 10], fill=c("#2a1a10"))
        d.line([wx0, wy0 + 5, wx0 + 11, wy0 + 5], fill=c("#2a1a10"))


def _light_inside(img, w):
    k = _blend(w, INSIDE)
    r, g, b, a = img.split()
    r, g, b = (ch.point(lambda v, f=f: min(255, int(v * f))) for ch, f in zip((r, g, b), k))
    return Image.merge("RGBA", (r, g, b, a))


def _lanterns(img, lit):
    for lx, ly in LANTERNS:
        if lit > 0.05:
            layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
            glow(layer, lx, ly + 16, (255, 180, 80), 1.6)
            layer.putalpha(layer.getchannel("A").point(lambda v: int(v * lit)))
            img.alpha_composite(layer)
        d = ImageDraw.Draw(img)
        d.line([lx, ly, lx, ly + 10], fill=c("#2a2a2a"))
        d.rectangle([lx - 3, ly + 10, lx + 3, ly + 20], fill=c("#3a3028"))
        d.rectangle([lx - 2, ly + 12, lx + 2, ly + 18], fill=mix(c("#4a3a28"), c("#f0c870"), lit))
        d.line([lx - 4, ly + 10, lx + 4, ly + 10], fill=c("#5a4a38"))


def _shafts(img, w):
    """Light falling from the high windows and the door, its colour and strength by the hour."""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    rgb = tuple(int(v) for v in _blend(w, [s[0] for s in SHAFT]))
    b = sum(w[k] * SHAFT[k][1] for k in range(4))
    for (wx0, wy0), lean in zip(WINDOWS, (26, -26)):
        for k in range(6):
            d.polygon([(wx0 + k, wy0 + 1), (wx0 + 12 - k, wy0 + 1), (wx0 + 12 - k + lean, FLOOR), (wx0 + k + lean, FLOOR)],
                      fill=rgb + (int((14 - k * 2) * b),))
    for k in range(5):
        d.polygon([(196 + k * 2, FLOOR - 6), (236 - k * 2, FLOOR - 6), (250 - k, H), (182 + k, H)], fill=rgb + (int((12 - k * 2) * b),))
    img.alpha_composite(layer)


def backdrop(hour, w_=W, h_=H):
    """The barn at an hour, before backdrop_kit.finish, without its animals (BackdropFx moves them). The base is noon."""
    rng = random.Random("husbandry")
    w = look_at(hour)
    img = _back(rng)
    img.alpha_composite(_front(rng))
    img = _light_inside(img, w)
    _outside(img, hour, w)
    _lanterns(img, sum(w[k] * LAMP[k] for k in range(4)))
    _shafts(img, w)
    return img


# ------------------------------------------------------------------ the animals (pose by t in [0, 1): one 4 s loop)

def _legs(d, xs, top, col):
    for x in xs:
        d.rectangle([x, top, x + 1, FLOOR], fill=col)


def cow(d, x, t, phase, spots="#2a2422", body="#e0d8cc"):
    """Faces left, eating from the hay rack: head dips and lifts, tail swishes, ears flick."""
    a = (t + phase) % 1
    dip = int(2.5 + 2.5 * math.sin(a * 2 * math.pi * 2))
    bc = c(body)
    d.rectangle([x, 106, x + 28, 120], fill=bc)
    d.rectangle([x + 1, 105, x + 27, 105], fill=bc)
    d.ellipse([x + 6, 107, x + 14, 114], fill=c(spots))
    d.ellipse([x + 18, 110, x + 24, 117], fill=c(spots))
    d.rectangle([x + 20, 120, x + 24, 122], fill=c("#e8a8a0"))  # udder
    _legs(d, [x + 2, x + 6, x + 22, x + 26], 120, c("#b8b0a4"))
    for lx in (x + 2, x + 6, x + 22, x + 26):
        d.point((lx, FLOOR), fill=c("#2a2422"))
    hy = 102 + dip
    d.rectangle([x - 8, hy, x + 1, hy + 9], fill=bc)
    d.rectangle([x - 9, hy + 6, x - 4, hy + 10], fill=c("#d8a898"))
    d.point((x - 5, hy + 3), fill=c("#1a1414"))
    ear = 1 if (a * 7) % 1 < 0.12 else 0
    d.line([x + 1, hy + 1, x + 4, hy - 1 - ear], fill=bc)
    d.line([x - 6, hy, x - 7, hy - 3], fill=c("#e8e0c8"))  # horn
    sw = math.sin(a * 2 * math.pi * 3) * 4
    d.line([x + 28, 107, x + 30 + int(sw * 0.4), 114], fill=bc)
    d.line([x + 30 + int(sw * 0.4), 114, x + 30 + int(sw), 120], fill=bc)
    d.rectangle([x + 29 + int(sw), 119, x + 31 + int(sw), 122], fill=c(spots))


def pig(d, x, t, phase, size=1.0, trot=False):
    """Roots in the mud and the trough (head dipping), tail wiggling; trot: a piglet trotting to and fro."""
    a = (t + phase) % 1
    pink, dark = c("#e8a0a0"), c("#c87878")
    w, h = int(20 * size), int(11 * size)
    flip = False
    if trot:
        p = a * 2 if a < 0.5 else 2 - a * 2
        x = int(x + 26 * (p * p * (3 - 2 * p)))
        flip = a >= 0.5
    y0 = FLOOR - 4 - h
    bob = 1 if trot and int(a * 24) % 2 else 0
    d.ellipse([x, y0 - bob, x + w, y0 + h - bob], fill=pink)
    d.ellipse([x + 3, y0 + h // 2 - bob, x + w - 3, y0 + h - bob], fill=dark)
    for i, lx in enumerate([x + 3, x + 6, x + w - 7, x + w - 4]):
        lift = 1 if trot and (i + int(a * 24)) % 2 else 0
        d.rectangle([lx, y0 + h - 2 - bob, lx + 1, FLOOR - lift], fill=dark)
    sn = 0 if trot else int(max(0.0, math.sin(a * 2 * math.pi * 2)) * 3)
    s = -1 if flip else 1
    hx = x - 4 if not flip else x + w - 5
    hy = y0 + sn - bob
    d.ellipse([hx, hy + 1, hx + 9, hy + 9], fill=pink)
    snout = hx - 2 if not flip else hx + 8
    d.rectangle([snout, hy + 5, snout + 3, hy + 8], fill=dark)
    d.point((hx + (3 if not flip else 6), hy + 3), fill=c("#1a1010"))
    ex = hx + 6 if not flip else hx + 3
    d.polygon([(ex, hy + 1), (ex + 3 * s, hy - 2), (ex + 2 * s, hy + 3)], fill=dark)
    tx = x + w if not flip else x
    wig = int(1.5 * math.sin(a * 2 * math.pi * 6))
    d.point((tx + s, y0 + 2 - bob), fill=dark)
    d.point((tx + 2 * s, y0 + 1 + wig - bob), fill=dark)
    d.point((tx + 2 * s, y0 + 3 + wig - bob), fill=dark)


def sheep(d, x, t, phase, flip=False, black=False):
    """Grazes and chews, glancing up now and then, an ear flicking; the black one is the odd one out."""
    a = (t + phase) % 1
    wool, face = (c("#4a4448"), c("#1a1618")) if black else (c("#e8e2d6"), c("#2a2424"))
    y0 = 108
    for ox, oy in ((0, 2), (5, 0), (11, 0), (16, 2), (3, 6), (13, 6)):
        d.ellipse([x + ox, y0 + oy, x + ox + 8, y0 + oy + 8], fill=wool)
    for k in (2, 7, 14, 19):
        d.point((x + k, y0 + 3), fill=c("#6a6468") if black else c("#ffffff", 80))
    _legs(d, [x + 4, x + 8, x + 15, x + 19], 121, face)
    look = math.sin(a * 2 * math.pi) > 0.85
    graze = not look and (a * 2) % 1 < 0.55
    hy = y0 + (8 if graze else 1)
    chew = 1 if int(a * 24) % 3 == 0 else 0
    ear_up = (a * 5) % 1 > 0.1
    hx = x - 6 if not flip else x + 22
    s = 1 if not flip else -1
    d.ellipse([hx, hy, hx + 8, hy + 7 + chew], fill=face)
    ex = hx + 6 if not flip else hx + 2
    d.line([ex, hy + 1, ex + 3 * s, hy - 1 if ear_up else hy + 2], fill=face)
    d.point((hx + (2 if not flip else 6), hy + 2), fill=c("#d8d0b0"))


def hen(d, x, y, t, phase, col="#c8743a", walk=0):
    """A hen: walk None sits the roost and glances the other way now and then; walkers wander a few px and peck."""
    a = (t + phase) % 1
    flip = False
    if walk:
        x = x + int(walk * math.sin(a * 2 * math.pi))
        flip = math.cos(a * 2 * math.pi) < 0
    peck = walk is not None and (a * 3) % 1 < 0.25
    turn = walk is None and (a * 2) % 1 > 0.8
    body = c(col)
    dark = tuple(int(v * 0.72) for v in body[:3]) + (255,)
    left = not (flip or turn)

    def X(dx):  # local coords face left; mirrored to face right
        return x + dx if left else x + 12 - dx

    def poly(pts, fill):
        d.polygon([(X(px), y + py) for px, py in pts], fill=fill)

    def rect(x0, y0, x1, y1, fill):
        d.rectangle([min(X(x0), X(x1)), y + y0, max(X(x0), X(x1)), y + y1], fill=fill)

    sit = 0 if walk is not None else 1
    poly([(10, -7 + sit), (13, -12 + sit), (14, -10 + sit), (13, -5 + sit)], dark)  # tail feathers
    d.ellipse([min(X(2), X(12)), y - 8 + sit, max(X(2), X(12)), y - 1 + sit], fill=body)
    d.ellipse([min(X(5), X(10)), y - 6 + sit, max(X(5), X(10)), y - 3 + sit], fill=dark)  # wing
    if peck:
        poly([(2, -7), (5, -7), (3, -3), (0, -3)], body)
        rect(-2, -5, 1, -2, body)
        d.point((X(-3), y - 3), fill=c("#e8b030"))
        d.point((X(-1), y - 6), fill=c("#d83a2a"))
        d.point((X(0), y - 6), fill=c("#d83a2a"))
        d.point((X(-1), y - 4), fill=c("#1a1010"))
    else:
        poly([(2, -6 + sit), (5, -6 + sit), (4, -11 + sit), (1, -11 + sit)], body)  # neck
        rect(0, -13 + sit, 3, -10 + sit, body)
        d.point((X(-1), y - 12 + sit), fill=c("#e8b030"))  # beak
        d.point((X(1), y - 12 + sit), fill=c("#1a1010"))  # eye
        for k in (0, 1, 2):
            d.point((X(k), y - 14 + sit), fill=c("#d83a2a"))  # comb
        d.point((X(1), y - 15 + sit), fill=c("#d83a2a"))
        d.point((X(0), y - 9 + sit), fill=c("#d83a2a"))  # wattle
    if walk is not None:
        step = int(a * 24) % 2
        d.line([X(5), y - 1, X(5), y + (0 if step else 1)], fill=c("#e8b030"))
        d.line([X(8), y - 1, X(8), y + (1 if step else 0)], fill=c("#e8b030"))


# Each pen's animals, cut out as one BackdropFx loop: (clip, box x0 y0 x1 y1, draw(d, t)).
PENS = [
    ("barn_cows", (6, 92, 102, 136), lambda d, t: (cow(d, 22, t, 0.0), cow(d, 62, t, 0.37, "#6a3a22", "#c89060"))),
    ("barn_pigs", (130, 108, 196, 136), lambda d, t: (pig(d, 166, t, 0.0, 1.15), pig(d, 140, t, 0.2, 0.65, True))),
    ("barn_sheep", (242, 102, 334, 136), lambda d, t: (sheep(d, 252, t, 0.0), sheep(d, 278, t, 0.45, True),
                                                       sheep(d, 300, t, 0.7, black=True))),
    ("barn_roost", (330, 94, 410, 114), lambda d, t: [hen(d, hx, 112, t, i * 0.23, col, None) for i, (hx, col) in
                                                     enumerate(((336, "#c8743a"), (352, "#e8e0d0"), (372, "#8a4a2a"), (390, "#c8743a")))]),
    ("barn_hen_aisle", (200, 124, 234, 142), lambda d, t: hen(d, 214, FLOOR + 6, t, 0.1, "#e8e0d0", 6)),
    ("barn_hen_pen", (348, 116, 382, 138), lambda d, t: hen(d, 360, FLOOR + 1, t, 0.6, "#c8743a", 4)),
]


class _Finish:
    """backdrop_kit.finish for a sprite cut from the scene: the same brightening, the vignette's shade on its own
    pixels only and the feathered edges, so it sits exactly over the scene."""

    def __init__(self):
        self.shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        px = self.shade.load()
        self.feather = Image.new("L", (W, H), 255)
        fp = self.feather.load()
        for y in range(H):
            for x in range(W):
                dx, dy = (x - W / 2) / (W / 2), (y - H / 2) / (H / 2)
                t = max(0.0, min(1.0, ((dx * dx + dy * dy) ** 0.5 - 0.55) / 0.85))
                px[x, y] = (10, 8, 6, int(80 * t))
                e = min(x, y, W - 1 - x, H - 1 - y) / FEATHER
                if e < 1:
                    fp[x, y] = int(255 * e * e * (3 - 2 * e))

    def __call__(self, layer):
        img = ImageEnhance.Color(ImageEnhance.Brightness(layer).enhance(1.5)).enhance(1.25)
        alpha = layer.getchannel("A")
        img.putalpha(255)
        img.alpha_composite(self.shade)
        img.putalpha(ImageChops.multiply(alpha, self.feather))
        return img


_PENS = {}  # cache: the pens' animal layers per frame, finished at noon light


def _pen_layers():
    """Each pen's animals per frame (full size, see-through around them), with the rails and straw in front of them
    where they overlap, lit and finished as the scene is at noon."""
    if not _PENS:
        rng = random.Random("husbandry")
        _back(rng)  # same random stream as backdrop(), so the straw in front matches
        front = _front(rng)
        fin, noon = _Finish(), look_at(12)
        for name, box, draw in PENS:
            frames = []
            for i in range(LOOP_FRAMES):
                layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                draw(ImageDraw.Draw(layer), i / LOOP_FRAMES)
                over = front.copy()
                over.putalpha(ImageChops.multiply(front.getchannel("A"), layer.getchannel("A")))
                layer.alpha_composite(over)
                frames.append(fin(_light_inside(layer, noon)))
            mask = Image.new("L", (W, H), 0)
            for f in frames:
                mask = ImageChops.lighter(mask, f.getchannel("A").point(lambda v: 255 if v else 0))
            _PENS[name] = (frames, mask)
    return _PENS


def moving_mask():
    """Every pixel an animal covers in any frame: the loops draw these, so the scene leaves them out."""
    mask = Image.new("L", (W, H), 0)
    for _, m in _pen_layers().values():
        mask = ImageChops.lighter(mask, m)
    return mask


def cut(img):
    """The scene (or an hour's light frame) without the pixels the pens' loops draw. The backdrop's opacity applies to
    each layer, so a pixel drawn twice would let the wall show through the animals."""
    out = img.copy()
    out.putalpha(ImageChops.multiply(img.getchannel("A"), ImageChops.invert(moving_mask())))
    return out


def _pen_frames(name, box, noon_scene):
    """A pen's loop: in every pixel any of its animals covers, the barn at noon with that frame's animals on it."""
    frames, mask = _pen_layers()[name]
    out = []
    for f in frames:
        img = noon_scene.copy()
        img.alpha_composite(f)
        img.putalpha(ImageChops.multiply(img.getchannel("A"), mask))
        out.append(img.crop(box))
    return out


# ------------------------------------------------------------------ the cat and the swallow (BackdropFx walkers)

CAT_PX, CAT_AX, CAT_AY = 32, 16, 28  # frame size; where the cat's feet are in each frame
CAT_SECONDS = 24
# Frames in the cat's strip: (first, count, fps).
REST, WALK_L, WALK_R, JUMP_L, JUMP_R, LOOK, EAT, LICK = (0, 8, 4), (8, 4, 8), (12, 4, 8), (16, 1, 0), (17, 1, 0), (18, 8, 4), (26, 2, 4), (28, 2, 5)
CAT_ARC = 14  # px a jump climbs above the higher of its ends
# (until 0..1 of the loop, from, to, frames): a jump when the frames are JUMP_*
CAT_PATH = [
    (0.20, (372, 62), (372, 62), REST),  # lying on the right loft
    (0.26, (372, 62), (336, 62), WALK_L),
    (0.29, (336, 62), (246, 40), JUMP_L),  # up to the shelf over the door
    (0.36, (246, 40), (190, 40), WALK_L),
    (0.39, (190, 40), (106, 56), JUMP_L),  # down to the left loft, by the bowl
    (0.46, (106, 56), (106, 56), LOOK),
    (0.56, (106, 56), (106, 56), EAT),
    (0.61, (106, 56), (106, 56), LOOK),
    (0.70, (106, 56), (106, 56), LICK),
    (0.73, (106, 56), (190, 40), JUMP_R),
    (0.80, (190, 40), (246, 40), WALK_R),
    (0.83, (246, 40), (336, 62), JUMP_R),
    (0.89, (336, 62), (372, 62), WALK_R),
    (1.00, (372, 62), (372, 62), REST),
]
CAT = c("#c0702c")  # ginger, so it reads against the dark planks
CAT_DARK, CAT_EYE = c("#8a4a1c"), c("#2a3a10")


def _cat_head(d, hx, hy, look=0, blink=False, side=0):
    d.ellipse([hx - 3, hy - 3, hx + 3, hy + 3], fill=CAT)
    d.polygon([(hx - 3, hy - 2), (hx - 2, hy - 5), (hx, hy - 2)], fill=CAT)
    d.polygon([(hx, hy - 2), (hx + 2, hy - 5), (hx + 3, hy - 2)], fill=CAT)
    if blink:
        return
    if side:
        d.point((hx + 2 * side, hy), fill=CAT_EYE)
    else:
        d.point((hx - 1 + look, hy), fill=CAT_EYE)
        d.point((hx + 1 + look, hy), fill=CAT_EYE)


def _cat_rest(d, x, y, i):
    breathe = (i // 2) % 2
    d.ellipse([x - 8, y - 5 - breathe, x + 6, y], fill=CAT)  # lying long, facing left
    for k in (-4, 0, 4):
        d.line([x + k, y - 4 - breathe, x + k, y - 2], fill=CAT_DARK)
    d.line([x + 6, y - 1, x + 10, y - 2], fill=CAT)
    d.line([x + 10, y - 2, x + 10 + (1 if i >= 4 else 0), y - 5], fill=CAT)  # tail tip twitching
    d.line([x - 10, y - 1, x - 7, y - 1], fill=CAT)
    _cat_head(d, x - 8, y - 6, blink=i in (2, 3, 4, 5))  # dozing


def _cat_sit(d, x, y):
    d.ellipse([x - 4, y - 9, x + 4, y], fill=CAT)  # side on, facing left towards the bowl
    d.line([x - 1, y - 7, x + 3, y - 7], fill=CAT_DARK)
    d.line([x - 1, y - 4, x + 3, y - 4], fill=CAT_DARK)
    d.line([x + 3, y - 1, x + 8, y - 1], fill=CAT)


def _cat_move(d, x, y, s, step, sway, jump):
    stretch = 3 if jump else 0
    d.ellipse([x - 6 - stretch, y - 8, x + 5 + stretch, y - 3], fill=CAT)
    hx = x + (6 + stretch) * s
    _cat_head(d, hx, y - 8, side=s)
    tx = x - (6 + stretch) * s
    if jump:
        d.line([tx, y - 6, tx - 5 * s, y - 5], fill=CAT)  # tail out behind
        d.line([x + 3 * s, y - 4, x + 7 * s, y - 2], fill=CAT)  # forelegs reaching
        d.line([x - 3 * s, y - 4, x - 7 * s, y - 1], fill=CAT)  # hind legs pushing
        return
    d.line([tx, y - 6, tx - 3 * s, y - 11], fill=CAT)  # tail up as it walks
    d.line([tx - 3 * s, y - 11, tx - (2 + sway) * s, y - 14], fill=CAT)
    for lx, ph in ((x - 4, 0), (x - 1, 1), (x + 2, 0), (x + 4, 1)):
        d.line([lx, y - 4, lx + (s if (step + ph) % 2 else 0), y], fill=CAT)


def cat_frames():
    """The cat's strip (see REST .. LICK), each frame CAT_PX square with its feet at (CAT_AX, CAT_AY)."""
    frames = []

    def frame(fn):
        f = Image.new("RGBA", (CAT_PX, CAT_PX), (0, 0, 0, 0))
        fn(ImageDraw.Draw(f), CAT_AX, CAT_AY)
        frames.append(f)

    for i in range(8):
        frame(lambda d, x, y: _cat_rest(d, x, y, i))
    for s in (-1, 1):
        for step, sway in ((0, 0), (1, 1), (0, 0), (1, -1)):
            frame(lambda d, x, y: _cat_move(d, x, y, s, step, sway, False))
    for s in (-1, 1):
        frame(lambda d, x, y: _cat_move(d, x, y, s, 0, 0, True))
    for i, look in enumerate((0, -1, -1, 0, 1, 1, 0, 0)):  # glances left and right, blinks
        frame(lambda d, x, y: (_cat_sit(d, x, y), _cat_head(d, x - 1 + look, y - 12, look=look, blink=i == 7)))
    for bob in (0, 1):  # eats: neck down into the bowl, head bobbing
        frame(lambda d, x, y: (_cat_sit(d, x, y), d.line([x - 3, y - 7, x - 6, y - 5], fill=CAT), _cat_head(d, x - 7, y - 5 + bob, side=-1)))
    for bob in (0, 1):  # licks a front paw raised to its mouth
        frame(lambda d, x, y: (_cat_sit(d, x, y), d.line([x - 3, y - 2, x - 4, y - 8], fill=CAT),
                               d.point((x - 4, y - 9), fill=c("#e8a0a0")), _cat_head(d, x - 2, y - 11 + bob, side=-1)))
    return frames


SWALLOW_PX, SWALLOW_SECONDS = 12, 14
SWALLOW_PATH = [(0.13, (-12, 20), (W + 12, 16), (0, 2, 12)), (1.0, None, None, None)]  # darts across, then gone a while


def swallow_frames():
    out = []
    for flap in (0, 1):
        f = Image.new("RGBA", (SWALLOW_PX, SWALLOW_PX), (0, 0, 0, 0))
        d = ImageDraw.Draw(f)
        x, y, col = 6, 6, c("#1a1a2a")
        d.point((x, y), fill=col)
        d.line([x - 3, y + (-2 if flap else 1), x, y], fill=col)
        d.line([x, y, x + 2, y + (-2 if flap else 1)], fill=col)
        d.line([x - 1, y, x - 5, y + 1], fill=col)  # forked tail
        out.append(f)
    return out


def fx():
    """What BackdropFx plays on the barn: the pens' loops, the cat and the swallow, and the tint each takes by the hour."""
    noon_scene = finish(backdrop(12))
    loops = [(name, box[0], box[1], LOOP_FPS, _pen_frames(name, box, noon_scene)) for name, box, _ in PENS]
    day = INSIDE[DAY]
    tint = ["#%02x%02x%02x" % tuple(min(255, round(255 * INSIDE[k][j] / day[j])) for j in range(3)) for k in range(4)]
    return {
        "loops": loops,
        "walkers": [
            ("barn_cat", cat_frames(), CAT_SECONDS, (CAT_AX, CAT_AY), [(u, a, b, f, CAT_ARC if f in (JUMP_L, JUMP_R) else 0) for u, a, b, f in CAT_PATH]),
            ("barn_swallow", swallow_frames(), SWALLOW_SECONDS, (6, 6), [(u, a, b, f, 0) for u, a, b, f in SWALLOW_PATH]),
        ],
        "daytint": tint,
    }


# ------------------------------------------------------------------ portrait: the same barn, tall (144x256)

def portrait(rng, PW=144, PH=256):
    """The barn upright: rafters, the loft with bales and the ladder, the door open on the yard at noon, a lantern,
    the cows' pen and the hens on their roost, straw on the floor."""
    img = Image.new("RGBA", (PW, PH))
    d = ImageDraw.Draw(img)
    for y in range(PH):
        d.line([0, y, PW, y], fill=mix(c("#120c08"), c("#3a2818"), min(1, y / 200)))
    planks(d, 0, 40, PW, 214, ["#3a2618", "#352214", "#3f2a19", "#312014"], rng, w=10)
    for x in range(-40, PW + 40, 48):
        d.line([x, 0, x + 30, 36], fill=c("#2a1a10"), width=3)
        d.line([x + 60, 0, x + 30, 36], fill=c("#2a1a10"), width=3)
    d.rectangle([0, 34, PW, 40], fill=c("#3a2414"))
    # the door, open on the yard, a path winding to the trees
    x0, y0, x1, y1 = 52, 120, 92, 212
    for y in range(y0, 178):
        d.line([x0, y, x1, y], fill=mix(c("#4f86c6"), c("#bcd8ec"), (y - y0) / (178 - y0)))
    d.ellipse([60, 128, 68, 136], fill=c("#fff0b0"))
    for tx, th in ((x0 + 6, 16), (x0 + 30, 12)):
        d.line([tx, 178 - th // 2, tx, 178], fill=c("#5a4028"))
        for ox in (-3, 0, 3):
            d.ellipse([tx + ox - 4, 178 - th, tx + ox + 4, 178 - th + 8], fill=c("#3a6a38"))
    d.rectangle([x0, 178, x1, y1], fill=c("#4a7a40"))
    for y in range(179, y1 + 1):
        f = (y - 179) / (y1 - 179)
        half, cx = 1 + f * 13, 72 + 5 * (1 - f) * math.sin(f * 3)
        d.line([int(cx - half), y, int(cx + half), y], fill=c("#9a7448"))
    d.rectangle([x0 - 3, y0 - 3, x1 + 3, y0 - 1], fill=c("#2a1a10"))
    for x in (x0 - 3, x1 + 1):
        d.rectangle([x, y0, x + 2, y1], fill=c("#2a1a10"))
    # the loft: a floor across the top, bales, a ladder down
    d.rectangle([0, 92, PW, 96], fill=c("#4a2c18"))
    d.line([0, 92, PW, 92], fill=c("#6a4428"))
    for bx, by in ((4, 80), (26, 80), (14, 68), (100, 80), (120, 80)):
        bale(d, bx, by)
    for y in range(100, 214, 7):
        d.line([12, y, 20, y], fill=c("#7a5232"))
    d.line([11, 90, 11, 214], fill=c("#6a4428"))
    d.line([21, 90, 21, 214], fill=c("#6a4428"))
    _lanterns(img, 0.0)  # by day, unlit
    d = ImageDraw.Draw(img)
    # floor and straw
    d.rectangle([0, 214, PW, PH], fill=c("#4a3420"))
    for _ in range(260):
        x, y = rng.randrange(PW), rng.randrange(214, PH)
        d.line([x, y, x + rng.randint(1, 3), y + rng.randint(-1, 1)], fill=c(rng.choice(["#8a7030", "#7a6028", "#a8883a", "#5a3e24"])))
    # hens on a roost to the right, a cow behind the rails below
    d.line([98, 190, 140, 190], fill=c("#7a5232"), width=2)
    layer = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    dl = ImageDraw.Draw(layer)
    for i, (hx, col) in enumerate(((100, "#c8743a"), (114, "#e8e0d0"), (128, "#8a4a2a"))):
        hen(dl, hx, 190, 0.3, i * 0.23, col, None)
    img.alpha_composite(layer)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))  # the cow, drawn on the wide canvas's floor line and moved down
    cow(ImageDraw.Draw(layer), 22, 0.0, 0.0)
    img.alpha_composite(layer.crop((0, 90, PW, FLOOR + 2)), (24, 240 - (FLOOR + 2 - 90)))
    d = ImageDraw.Draw(img)
    for y in (226, 234):
        d.rectangle([0, y, PW, y + 2], fill=c("#7a5232"))
        d.line([0, y, PW, y], fill=c("#a07040"))
    for x in range(0, PW + 1, 32):
        d.rectangle([x, 222, x + 3, 242], fill=c("#6a4428"))
    return img
