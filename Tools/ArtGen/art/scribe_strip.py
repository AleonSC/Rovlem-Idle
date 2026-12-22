"""Inscription's work scene (WorkScene.cs strip mode, FarmStripSky.ShowLand "farmstrip_library"; mockups/inscription-strip): one
tower library for every recipe, 960x72 as the other strips' places, following the time of day. Only the work over the altar
changes with the recipe (scribe_altar.py).

Drawn unlit, lit per pixel (the windows' shafts, candles, crystals and the circle's own light), then ordered-dithered. What
moves: a galaxy in the star gate, the rune circle in the floor and the light off it, crystals, writing that flows through the
air into the gate, the grimoire, the orrery, books that put themselves back, clouds outside, dust, and the owl (asleep by day).
Only + - * / sqrt floor on numpy, so the art check matches on any CPU."""
import functools
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import library
from .backdrop_styles import BAYER
from .craft_strip import INK, box, mul

W, H, G, N, FPS, TAU = 960, 72, 50, 24, 6, math.tau  # G: the wall's foot
YY, XX = np.mgrid[0:H, 0:W].astype(np.float64)
DITHER = np.tile(BAYER - 0.5, (H // 4, W // 4))[..., None]

LOOKS = {  # ambient, windows, candles (the scribes' light: FarmStripSky.LibraryTints)
    "night": ((.34, .33, .62), .7, .8),
    "dawn": ((.56, .48, .66), .9, .5),
    "day": ((.72, .68, .82), 1.0, .3),
    "dusk": ((.52, .42, .58), .95, .65),
}
HOUR = {"night": 23.0, "dawn": 6.5, "day": 11.0, "dusk": 18.6}
WINDOWS = [46, 214, 384, 556, 740, 896]  # each 30 wide
WIN_W, WIN_Y0, WIN_Y1 = 30, 21, 44
CANDLES = [(24, 27), (104, 30), (188, 25), (288, 26), (338, 23), (376, 24), (530, 25), (660, 24), (706, 29), (800, 26), (866, 30), (940, 25)]
BOOKS = [(142, 58, 56), (52, 92, 136), (70, 116, 74), (172, 128, 58), (104, 70, 134), (52, 118, 122), (150, 88, 56), (96, 54, 78)]
ARC = np.array((.42, .52, 1.0))
GRIM, OWL, ORRERY, RUG = 622, 542, 356, 480  # what stands where: the grimoire, the owl, the orrery, the circle in the floor


def mixc(a, b, k):
    return tuple(int(u + (v - u) * k) for u, v in zip(a, b))


def shelf(d, x0, x1, r, glints):
    """Three rows of books between carved posts, a few scrolls and skulls among them."""
    wd = (112, 72, 50)
    d.rectangle((x0, 19, x1, G + 1), fill=(38, 25, 27))
    for y in (29, 39, 49):
        x = x0 + 3
        while x < x1 - 4:
            k = r.random()
            if k < .08 and x < x1 - 12:  # scrolls
                for b, c in ((1, (176, 60, 62)), (3, (70, 96, 160)), (5, (176, 60, 62))):
                    e = b // 2
                    d.line((x + e, y - b, x + 8 - e, y - b), fill=(206, 184, 140))
                    d.line((x + 4, y - b, x + 5, y - b), fill=c)
                    d.line((x + e, y - b - 1, x + 8 - e, y - b - 1), fill=(120, 94, 72))
                x += 10
            elif k < .13 and x < x1 - 9:  # a flask
                c = r.choice([(110, 210, 190), (190, 120, 220), (120, 160, 240)])
                d.rectangle((x + 1, y - 4, x + 4, y - 1), fill=c)
                d.rectangle((x + 2, y - 6, x + 3, y - 5), fill=(190, 200, 214))
                d.point((x + 1, y - 4), fill=(236, 240, 250))
                x += 7
            elif k < .2 and x < x1 - 8:  # one leaning
                c = r.choice(BOOKS)
                d.line((x, y - 1, x + 3, y - 7), fill=c, width=2)
                x += 6
            else:
                w, h, c = r.choice((2, 2, 3)), r.randint(5, 8), r.choice(BOOKS)
                c = mul(c, r.uniform(.85, 1.1))
                d.rectangle((x, y - h, x + w - 1, y - 1), fill=c)
                d.line((x, y - h, x, y - 1), fill=mul(c, 1.3))
                d.point((x + w - 1, y - h + 2), fill=(214, 172, 84))
                if r.random() < .13:
                    glints.append((x + w // 2, y - h // 2 - 1))
                x += w
        d.rectangle((x0, y, x1, y + 1), fill=wd)
        d.line((x0, y, x1, y), fill=mul(wd, 1.35))
        d.line((x0, y + 2, x1, y + 2), fill=(24, 15, 18))
    for x in (x0, x1 - 1):
        box(d, x, 19, x + 1, G + 1, wd)
    d.line((x0, G + 2, x1, G + 2), fill=INK)


def ladder(d, x):
    c = (176, 122, 72)
    for y in range(24, G, 6):
        d.line((x - (y - 19) // 5, y, x + 8 - (y - 19) // 5, y), fill=INK, width=2)
        d.line((x - (y - 19) // 5, y, x + 8 - (y - 19) // 5, y), fill=mul(c, .85))
    for a in (x, x + 8):
        d.line((a, 19, a - 6, G + 2), fill=INK, width=3)
        d.line((a, 19, a - 6, G + 2), fill=c)


PX, PY, PRX, PRY = 480, 39, 40, 21  # the star gate's middle and half size
RUNES = [("#.#", ".#.", ".#.", "#.."), ("..#", ".#.", "#.#", ".#."), ("#..", "##.", "#.#", "#.."), (".#.", "#.#", ".#.", "..."),
         ("#..", ".##", ".#.", "#.."), ("..#", "##.", ".#.", ".##"), (".#.", "#.#", "...", ".#."), ("#.#", "##.", ".#.", ".#.")]


def rune(d, k, x, y, c):
    """A letter of light, 3 x 4, about (x, y)."""
    d.point([(round(x) - 1 + i, round(y) - 2 + j) for j, row in enumerate(RUNES[k % 8]) for i, ch in enumerate(row) if ch == "#"], fill=c)


@functools.lru_cache(None)
def gate_mask():
    q = ((XX - PX) / PRX) ** 2 + ((YY - PY) / PRY) ** 2
    return (q < 1) & (YY < G)


def stargate(d):
    """A round stone arch onto the stars behind the desk; what's in it moves (gate())."""
    d.ellipse((PX - PRX - 6, PY - PRY - 6, PX + PRX + 6, PY + PRY + 6), fill=INK)
    d.ellipse((PX - PRX - 5, PY - PRY - 5, PX + PRX + 5, PY + PRY + 5), fill=(112, 98, 146))
    d.ellipse((PX - PRX - 3, PY - PRY - 3, PX + PRX + 3, PY + PRY + 3), fill=(84, 72, 118))
    d.ellipse((PX - PRX - 1, PY - PRY - 1, PX + PRX + 1, PY + PRY + 1), fill=INK)
    for j in range(24):
        a = TAU * (j + .5) / 24
        d.line((PX + (PRX + 1) * math.cos(a), PY + (PRY + 1) * math.sin(a), PX + (PRX + 5) * math.cos(a), PY + (PRY + 5) * math.sin(a)), fill=(52, 42, 76))


@functools.lru_cache(None)
def swirl():
    """Per pixel of the gate: how far out it is and its angle, with what of gate() doesn't move. Through math, not numpy, whose
    sines differ in the last bit from CPU to CPU."""
    out = []
    for y, x in zip(*np.nonzero(gate_mask())):
        u, v = (float(x) - PX) / PRX, (float(y) - PY) / PRY
        r = math.sqrt(u * u + v * v)
        a = math.atan2(v, u)
        out.append((r, 2 * a + 8.5 * math.sqrt(r), 4 * a - 11 * r + 1.3))
    return out


def gate(rgb, t):
    """A slow galaxy: two arms of light wheeling round, stars drifting in it."""
    clip = lambda v: max(0.0, min(1.0, v))
    cs = []
    for r, wind, fine in swirl():
        arm, fine = (.5 + .5 * math.cos(wind - TAU * t)) ** 1.6, .5 + .5 * math.cos(fine + TAU * t)
        k = clip(arm * (1.15 - .5 * r) + .3 * fine * arm + .5 * clip(1 - r * 3))
        m, e = clip(r * 1.3 - .25 + .2 * fine), clip((r - .86) * 7)
        cs.append([d * (1 - k) + k * (p * (1 - m) + q * m) + e * h for d, p, q, h in zip((18, 14, 52), (186, 92, 232), (48, 116, 214), (60, 80, 130))])
    out = rgb.copy()
    out[gate_mask()] = np.array(cs, np.float64)
    return out


STANDS = [(428, 0), (597, 1), (278, 1), (718, 0), (170, 0), (826, 1)]  # crystals on stands: x, colour
GEMS = [((66, 206, 226), (190, 250, 255)), ((222, 92, 214), (255, 206, 250))]


def crystal(d, j, t):
    """A tall crystal hanging over its stand, slivers circling it."""
    x, k = STANDS[j]
    c, hi = GEMS[k]
    y = 34 + round(1.5 * math.sin(TAU * (t + j * .37)))
    d.polygon([(x, y - 9), (x + 5, y - 3), (x + 4, y + 3), (x, y + 8), (x - 4, y + 3), (x - 5, y - 3)], fill=INK)
    d.polygon([(x, y - 7), (x + 3, y - 3), (x + 3, y + 2), (x, y + 6), (x - 3, y + 2), (x - 3, y - 3)], fill=c)
    d.polygon([(x, y - 7), (x, y + 6), (x - 3, y + 2), (x - 3, y - 3)], fill=mixc(c, hi, .55))
    d.line((x - 1, y - 4, x - 1, y + 1), fill=hi)
    d.line((x + 3, y - 2, x + 3, y + 2), fill=mul(c, .65))
    for i in range(3):
        a = TAU * (t + i / 3)
        d.line((x + 8 * math.cos(a), y + 2.5 * math.sin(a) - 1, x + 8 * math.cos(a), y + 2.5 * math.sin(a) + 1), fill=hi if math.sin(a) > 0 else mul(c, .7))


def lectern(d, x):
    box(d, x - 1, 41, x + 1, G + 1, (128, 82, 54))
    box(d, x - 6, G + 1, x + 6, G + 2, (128, 82, 54))
    d.polygon([(x - 9, 38), (x + 9, 38), (x + 6, 42), (x - 6, 42)], fill=INK)
    d.polygon([(x - 8, 38), (x + 8, 38), (x + 5, 41), (x - 5, 41)], fill=(150, 98, 62))


@functools.lru_cache(None)
def room():
    r = random.Random(12)
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    st = (92, 82, 112)
    d.rectangle((0, 0, W, G), fill=st)
    for j, y in enumerate(range(16, G, 6)):  # the tower's stone
        for x in range(-(j % 2) * 7, W, 14):
            c = mul(st, r.uniform(.86, 1.08))
            d.rectangle((x, y, x + 12, y + 4), fill=c)
            d.line((x, y, x + 12, y), fill=mul(c, 1.16))
        d.line((0, y + 5, W, y + 5), fill=mul(st, .62))
    d.rectangle((0, G - 3, W, G - 1), fill=(74, 50, 48))
    d.line((0, G - 3, W, G - 3), fill=(120, 82, 66))
    for y in range(G, H):  # dark polished boards
        d.line((0, y, W, y), fill=mul((92, 66, 74), .85 + (y - G) * .012))
    for k, y in enumerate((G, 53, 57, 62, 68)):
        d.line((0, y, W, y), fill=(50, 33, 42))
        d.line((0, y + 1, W, y + 1), fill=(118, 86, 90))
        for x in range(r.randint(0, 40), W, 50 + k * 6):
            d.line((x, y, x, y + (3, 4, 5, 6, 4)[k]), fill=(50, 33, 42))
    glints = []
    for a, b in ((0, 38), (84, 132), (138, 206), (252, 296), (302, 336), (638, 706), (778, 830), (836, 888), (934, 959)):
        shelf(d, a, b, r, glints)
    ladder(d, 310)
    ladder(d, 176)
    for w in WINDOWS:  # stone arches
        d.rectangle((w - 4, 27, w + WIN_W + 3, WIN_Y1 + 1), fill=INK)
        d.ellipse((w - 4, WIN_Y0 - 4, w + WIN_W + 3, WIN_Y0 + 24), fill=INK)
        d.rectangle((w - 3, 28, w + WIN_W + 2, WIN_Y1), fill=(146, 132, 162))
        d.ellipse((w - 3, WIN_Y0 - 3, w + WIN_W + 2, WIN_Y0 + 23), fill=(146, 132, 162))
        box(d, w - 5, WIN_Y1 + 1, w + WIN_W + 4, WIN_Y1 + 2, (166, 152, 180))
    stargate(d)
    for x, _ in STANDS:
        box(d, x - 4, 45, x + 4, 46, (118, 102, 150))
        box(d, x - 2, 47, x + 2, G, (92, 78, 124))
        box(d, x - 5, G + 1, x + 5, G + 2, (118, 102, 150))
    lectern(d, GRIM)
    box(d, OWL, 38, OWL, G + 1, (150, 98, 62))  # the owl's perch
    box(d, OWL - 3, G + 1, OWL + 3, G + 2, (150, 98, 62))
    box(d, OWL - 5, 36, OWL + 5, 37, (150, 98, 62))
    d.rectangle((ORRERY - 1, 40, ORRERY, G + 1), fill=INK)
    box(d, ORRERY - 6, G, ORRERY + 5, G + 2, (176, 132, 62))
    box(d, ORRERY - 1, 40, ORRERY, G, (196, 150, 70))
    d.rectangle((0, 17, W, 19), fill=INK)  # the gallery's edge
    d.rectangle((0, 0, W, 18), fill=(84, 54, 46))
    d.line((0, 18, W, 18), fill=(196, 150, 70))
    for a, b, c in ((92, 9.5, (66, 54, 92)), (88, 8.6, (50, 40, 78)), (66, 6, (66, 54, 92)), (62, 5.2, (44, 36, 72))):  # the circle cut in the floor
        d.ellipse((RUG - a, 60 - b, RUG + a, 60 + b), fill=c)
    return im, glints


@functools.lru_cache(None)
def pane():
    """The arched glass, 1 where you see out."""
    a = Image.new("L", (WIN_W, WIN_Y1 - WIN_Y0 + 1))
    d = ImageDraw.Draw(a)
    d.rectangle((0, 10, WIN_W, 40), fill=255)
    d.ellipse((0, 0, WIN_W - 1, 21), fill=255)
    return a


@functools.lru_cache(None)
def glass_mask():
    a = Image.new("L", (W, H))
    for w in WINDOWS:
        a.paste(pane(), (w, WIN_Y0))
    return np.asarray(a) > 0


def view(li, look, t):
    """High up: far peaks, a neighbour tower with a lit window, clouds drifting below the sill."""
    h = WIN_Y1 - WIN_Y0 + 1
    im = Image.new("RGB", (WIN_W, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        k = y / h
        d.line((0, y, WIN_W, y), fill=tuple(int(li.top[i] + (li.bot[i] - li.top[i]) * k) for i in range(3)))
    if look == "night":
        r = random.Random(3)
        for j in range(12):
            if math.sin(TAU * (t * 2 + j * .37)) > -.5:
                d.point((r.randrange(WIN_W), r.randrange(14)), fill=(206, 216, 246))
        d.ellipse((18, 4, 24, 10), fill=(238, 236, 214))
        d.ellipse((21, 3, 27, 9), fill=tuple(int(v) for v in li.top[:3]))
    else:
        x, y = {"dawn": (22, 12), "day": (21, 4), "dusk": (7, 12)}[look]
        d.ellipse((x - 1, y - 1, x + 5, y + 5), fill=li.orb[:3])
    k = {"night": .42, "dawn": .85, "day": 1.2, "dusk": .72}[look]
    d.polygon([(0, 17), (6, 12), (11, 16), (19, 11), (25, 16), (30, 13), (30, h), (0, h)], fill=mul((104, 116, 156), k))
    d.point([(6, 12), (5, 13), (19, 11), (18, 12), (20, 12)], fill=mul((210, 220, 240), k))
    d.rectangle((9, 11, 12, h), fill=mul((92, 80, 110), k))  # the tower
    d.polygon([(8, 11), (10.5, 5), (13, 11)], fill=mul((120, 66, 100), k))
    d.point([(10, 13), (11, 13)], fill=(255, 214, 120) if look != "day" else (60, 52, 80))
    c = {"day": (246, 250, 255), "dawn": (255, 222, 214), "dusk": (240, 170, 150), "night": (62, 72, 112)}[look]
    for j, (y, s) in enumerate(((19, 1), (22, -1))):
        for q in range(3):
            x = (q * 15 + s * t * 15 + j * 7) % 45 - 10
            d.ellipse((x, y - 2, x + 9, y + 4), fill=mul(c, 1 - .1 * (1 - j)))
    lead = (66, 54, 76)
    d.line((WIN_W // 2 - 1, 0, WIN_W // 2 - 1, h), fill=lead)
    d.line((WIN_W // 2, 0, WIN_W // 2, h), fill=(104, 90, 116))
    for y in (9, 17):
        d.line((0, y, WIN_W, y), fill=lead)
    return im


def candle_at(j, t):
    x, y = CANDLES[j]
    return x, y + round(1.3 * math.sin(TAU * (t + j * .29)))


def owl(d, look, f):
    """Asleep by day, awake after dark: it blinks and looks round."""
    x, y, c = OWL, 35, (150, 112, 84)
    f %= N
    up = f > N // 2 and look == "day"
    y0 = y - 10 + up
    d.rectangle((x - 4, y0 - 1, x + 4, y), fill=INK)
    d.rectangle((x - 5, y0 + 2, x + 5, y - 1), fill=INK)
    d.rectangle((x - 3, y0, x + 3, y), fill=c)
    d.rectangle((x - 4, y0 + 3, x + 4, y - 2), fill=c)
    d.point([(x - 4, y0 - 2), (x + 4, y0 - 2), (x - 3, y0 - 1), (x + 3, y0 - 1)], fill=mul(c, .8))
    d.rectangle((x - 2, y0 + 5, x + 2, y - 1), fill=(214, 188, 150))
    d.point([(x - 1, y0 + 6), (x + 1, y0 + 6), (x, y0 + 8)], fill=(136, 98, 72))
    turn = 1 if look != "day" and 13 <= f < 20 else 0
    d.rectangle((x - 3 + turn, y0 + 1, x + 2 + turn, y0 + 3), fill=(226, 204, 168))
    eye = [(x - 2 + turn, y0 + 2), (x + 1 + turn, y0 + 2)]
    if look == "day" or f in (5, 21):
        for a, b in eye:
            d.line((a - (a < x), b, a + (a >= x), b), fill=(84, 58, 48))
    else:
        d.point(eye, fill=(30, 20, 24))
        d.point([(eye[0][0] - 1, eye[0][1]), (eye[1][0] + 1, eye[1][1])], fill=(255, 196, 60))
    d.point((x + turn, y0 + 3), fill=(232, 156, 60))


def moving(im, look, t, f):
    li = library.Light(HOUR[look])
    v = view(li, look, t)
    for w in WINDOWS:
        im.paste(v, (w, WIN_Y0), pane())
    d = ImageDraw.Draw(im)
    owl(d, look, f)
    y = 34 + round(math.sin(TAU * t))  # the grimoire floats over its lectern, a page turning
    d.polygon([(GRIM - 9, y - 1), (GRIM, y + 2), (GRIM + 9, y - 1), (GRIM + 9, y + 2), (GRIM, y + 5), (GRIM - 9, y + 2)], fill=INK)
    d.polygon([(GRIM - 8, y + 1), (GRIM, y + 4), (GRIM + 8, y + 1), (GRIM, y + 3)], fill=(150, 52, 70))
    d.polygon([(GRIM - 8, y - 2), (GRIM, y + 1), (GRIM, y + 3), (GRIM - 8, y)], fill=(238, 226, 196))
    d.polygon([(GRIM + 8, y - 2), (GRIM, y + 1), (GRIM, y + 3), (GRIM + 8, y)], fill=(216, 202, 172))
    a = math.pi * (t * 2 % 1)
    d.line((GRIM, y + 1, GRIM + 7 * math.cos(a), y - 1 - 6 * math.sin(a)), fill=(255, 248, 226), width=2)
    for j in range(len(STANDS)):
        crystal(d, j, t)
    # the orrery: planets round a small sun
    ox, oy = ORRERY, 33
    d.ellipse((ox - 13, oy - 4, ox + 12, oy + 4), outline=(150, 112, 56))
    d.ellipse((ox - 7, oy - 7, ox + 6, oy + 7), outline=(206, 162, 82))
    d.ellipse((ox - 3, oy - 3, ox + 2, oy + 2), fill=(255, 210, 110))
    for j, (rx, ry, s, c) in enumerate(((12.5, 4, 1, (110, 170, 240)), (12.5, 4, 1, (226, 120, 96)), (6.5, 7, -1, (140, 214, 150)))):
        a = TAU * (s * t + j * .5)
        x, yy = ox - .5 + rx * math.cos(a), oy + ry * math.sin(a)
        d.rectangle((x - 1, yy - 1, x + 1, yy + 1), fill=c)


@functools.lru_cache(None)
def fields(look):
    li = library.Light(HOUR[look])
    lean = (.5 - li.p) * 50
    a = Image.new("L", (W, H))
    d = ImageDraw.Draw(a)
    for w in WINDOWS:
        for x0, x1 in ((w, w + 13), (w + 16, w + 29)):
            d.polygon([(x0, WIN_Y1 - 8), (x1, WIN_Y1 - 8), (x1 + lean + 5, 67), (x0 + lean - 3, 67)], fill=130)
            d.polygon([(x0 + lean * .5, G + 1), (x1 + lean * .5 + 2, G + 1), (x1 + lean + 5, 67), (x0 + lean - 3, 67)], fill=225)
    sh = np.asarray(a.filter(ImageFilter.GaussianBlur(1.3)), np.float64) / 255
    glow = np.zeros((H, W))
    for w in WINDOWS:
        q = np.sqrt(((XX - w - 15) / 52) ** 2 + ((YY - 33) / 34) ** 2)
        glow = np.maximum(glow, np.clip(1 - q, 0, 1) ** 2)
    return sh, glow, np.array(li.ray[:3], np.float64) / 255


def blob(x, y, rx, ry):
    return (np.clip(1 - np.sqrt(((XX - x) / rx) ** 2 + ((YY - y) / ry) ** 2), 0, 1) ** 2)[..., None]


def back(look, f):
    """Room frame f of N: 960 x 72."""
    t = f / N
    base, glints = room()
    im = base.copy()
    moving(im, look, t, f)
    alb = np.asarray(im, np.float64)
    amb, win, cand = LOOKS[look]
    sh, glow, ray = fields(look)
    L = np.zeros((H, W, 3)) + amb
    L += ((sh * .6 * (1 + .06 * math.sin(TAU * t)) + glow * .4) * win)[..., None] * ray
    warm = np.array((1, .72, .42))
    for j in range(len(CANDLES)):
        x, y = candle_at(j, t)
        fl = 1 + .08 * math.sin(TAU * (t * 3 + j * .3)) + .05 * math.sin(TAU * (t * 7 + j))
        L += blob(x, y + 2, 62, 46) * fl * cand * 1.05 * warm
    L += blob(RUG + 8, 40, 84, 42) * cand * .6 * warm
    pulse = 1 + .16 * math.sin(TAU * t * 2)
    L += blob(RUG, 60, 96, 16) * (.5 + cand * .5) * pulse * ARC
    L += blob(RUG, 44, 110, 44) * (.35 + cand * .5) * np.array((.62, .42, 1.0))
    for j, (x, k) in enumerate(STANDS):
        L += blob(x, 36, 34, 30) * (.7 + cand * .5) * (1 + .15 * math.sin(TAU * (t * 2 + j * .3))) * np.array(GEMS[k][0]) / 255
    L += blob(GRIM, 33, 30, 24) * (.4 + cand * .6) * pulse * ARC
    L += blob(ORRERY, 33, 30, 24) * (.3 + cand * .7) * warm
    rgb = np.where(glass_mask()[..., None], alb, alb * L)
    rgb = rise(gate(rgb, t), t)
    q = np.clip(rgb, 0, 255) / 255 * 15 + DITHER * .9
    out = Image.fromarray((np.clip(np.floor(q + .5), 0, 15) * 17).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(out)
    q = random.Random(9)
    for j in range(90):  # stars in the gate
        a, e, b = q.uniform(0, TAU), math.sqrt(q.random()) * .95, q.random()
        x, y = int(PX + PRX * e * math.cos(a)), int(PY + PRY * e * math.sin(a))
        if y < G - 1 and gate_mask()[y, x] and math.sin(TAU * (t * 2 + b)) > -.4:
            d.point((x, y), fill=(255, 250, 226) if b > .4 else (166, 180, 255))
            if b > .85:
                d.point([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], fill=(150, 160, 250))
    for j in range(24):  # runes cut in the arch light up one after another
        a = TAU * j / 24
        x, y = PX + (PRX + 3) * math.cos(a), PY + (PRY + 3) * math.sin(a)
        if 21 < y < G - 1:
            b = ((t * 2 - j / 24) % 1) ** 2
            d.rectangle((x - .5, y - 1, x + .5, y + 1), fill=mixc((118, 96, 200), (232, 236, 255), b))
    for a, b, n, sp in ((90, 9, 26, 1), (64, 5.6, 16, -1)):  # the floor circle: two rings of light, letters running round
        d.ellipse((RUG - a, 60 - b, RUG + a, 60 + b), outline=(120, 132, 255))
        for j in range(n):
            v = TAU * (j + sp * t * 2) / n
            x, y = RUG + (a - 5) * math.cos(v), 60 + (b - 1.6) * math.sin(v)
            c = (226, 232, 255) if math.sin(v) > 0 else (150, 156, 244)
            d.line((x - 1, y, x + 1, y), fill=c)
            d.point((x + (j % 3 - 1), y - 1), fill=c)
    streams(d, t)
    for j, (x, y) in enumerate(glints):
        if math.sin(TAU * (t * 2 + j * .37)) > .6:
            d.point((x, y), fill=(196, 210, 255))
            d.point((x, y + 1), fill=(120, 140, 230))
    for j in range(len(CANDLES)):  # floating candles
        x, y = candle_at(j, t)
        d.rectangle((x - 2, y - 1, x + 2, y + 6), fill=INK)
        d.rectangle((x - 1, y, x + 1, y + 5), fill=(240, 226, 196))
        d.line((x + 1, y + 1, x + 1, y + 5), fill=(204, 180, 150))
        d.line((x, y - 3, x, y - 1), fill=(255, 176, 70))
        d.point((x, y - 1), fill=(255, 246, 200))
        d.point((x + (1 if math.sin(TAU * (t * 3 + j * .3)) > .5 else 0), y - 3), fill=(255, 214, 120))
    for j in range(7):  # letters lifting off the grimoire
        p = (t * 1 + j / 7) % 1
        x, y = GRIM - 6 + j * 2 + round(2 * math.sin(TAU * (p + j * .2))), int(33 - p * 13)
        c = (214, 224, 255) if p < .5 else (124, 142, 226)
        d.point([(x, y)] + ([(x + 1, y)] if j % 2 else [(x, y - 1)]), fill=c)
    r = random.Random(5)  # dust in the shafts, motes of magic in the air
    for _ in range(240):
        x, y0, s = r.uniform(0, W - 1), r.random(), r.random()
        y = 34 + ((y0 + t) % 1) * 31
        xi, yi = int(x + 3 * math.sin(TAU * (t + s))) % W, int(y)
        if sh[yi, xi] > .3 and math.sin(TAU * (t * 3 + s)) > -.1:
            d.point((xi, yi), fill=mul(tuple(ray * 255), .95 if s > .6 else .75))
    for _ in range(60):
        x, y, s = r.uniform(0, W), r.uniform(23, 62), r.random()
        if math.sin(TAU * (t * 2 + s)) > .2:
            d.point((x + 4 * math.sin(TAU * (t + s)), y - 3 * math.sin(TAU * (t * 2 + s))), fill=(150, 166, 246))
    flybook(out, 262, 368, t, 2, look)  # books put themselves back
    flybook(out, 700, 640, (t + .5) % 1, 5, look)
    flybook(out, 852, 786, (t + .4) % 1, 0, look)
    flybook(out, 100, 190, (t + .7) % 1, 4, look)
    return out


def rise(rgb, t):
    """Curtains of light standing up off the floor circle's rim, fading as they climb."""
    out = rgb.copy()
    for x in range(RUG - 90, RUG + 91):
        u = (x - RUG) / 90
        y0 = int(60 - 9 * math.sqrt(max(0, 1 - u * u)))
        w = .5 + .5 * math.sin(x * .45 + 2 * math.sin(TAU * t)) * math.sin(x * .17 - TAU * t)
        h = 7 + 15 * w * abs(u) ** .6
        for y in range(max(20, int(y0 - h)), y0):
            k = max(0, 1 - (y0 - y) / h) ** 1.5 * (.2 + .5 * w)
            out[y, x] += np.array((92, 104, 255)) * k
    return out


def streams(d, t):
    """Lines of writing flow through the air out of the grimoire and the orrery and into the gate."""
    for x0, y0, x1, c0, c1, ph in ((GRIM, 31, PX + 34, (255, 170, 236), (150, 160, 255), 0), (ORRERY, 30, PX - 34, (255, 214, 130), (150, 160, 255), .5), (706, 27, GRIM, (120, 226, 240), (255, 170, 236), .3), (276, 27, ORRERY, (120, 226, 240), (255, 214, 130), .7)):
        n = max(6, int(abs(x1 - x0) / 7))
        for j in range(n):
            p = (j + t * 4) / n % 1
            x, y = x0 + (x1 - x0) * p, y0 + (30 - y0) * p - 3.5 * math.sin(math.pi * p) + 2.6 * math.sin(TAU * (p * 1.6 + ph))
            b = min(1, 5 * p, 5 * (1 - p))
            c = mixc(c0, c1, p)
            if b > .5:
                rune(d, j, x, y, c)
            else:
                d.point((round(x), round(y)), fill=c)


def flybook(im, a, b, t, col, look):
    """A book slips out of the shelf, flaps across and slides back in."""
    if t > .8:
        return
    q = t / .8
    e = q * q * (3 - 2 * q)
    x, y = round(a + (b - a) * e), round(34 - 9 * math.sin(math.pi * q) + 1.2 * math.sin(q * 40))
    d, c = ImageDraw.Draw(im), BOOKS[col]
    k = {"night": .85, "dusk": .95}.get(look, 1.05)
    c = mul(c, k)
    if q < .07 or q > .93:
        d.rectangle((x - 2, y - 4, x + 1, y + 4), fill=INK)
        d.rectangle((x - 1, y - 3, x, y + 3), fill=c)
        return
    up = (-4, -1, 2, -1)[int(q * 26) % 4]
    for s in (-1, 1):
        d.polygon([(x, y), (x + s * 7, y + up - 1), (x + s * 7, y + up + 3), (x, y + 4)], fill=INK)
        d.polygon([(x, y + 1), (x + s * 6, y + up), (x + s * 6, y + up + 2), (x, y + 3)], fill=c)
        d.line((x, y, x + s * 6, y + up - 1 + (up > 0)), fill=mul((244, 232, 204), k))
    s = 1 if b > a else -1
    for j in range(1, 4):
        d.point((x - s * (7 + j * 3), y + 2 + j % 2), fill=(170, 186, 255) if j < 3 else (110, 124, 210))


def fx(ids):
    """Spec name -> its BackdropFx loops, as craft_strip.fx(), one job per look (backdrops.py)."""
    out = {}
    for look in ids:
        frames = [back(look, f).convert("RGBA") for f in range(N)]
        out["farmstrip_library_living_" + look] = {"scene_w": W, "scene_h": H, "loops": [("farmstrip_library_" + look, 0, 0, FPS, frames)]}
    return out
