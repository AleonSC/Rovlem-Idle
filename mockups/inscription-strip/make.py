"""Inscription's work scene as a living strip: one tower library for every recipe, only the work on the desk changes.
Run from the repo's root: python3 mockups/inscription-strip/make.py [quick]. Mockup only: nothing here is read by the game."""
import functools
import math
import os
import random
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = ["mockups/farm-chores", "Tools/ArtGen"]
import make as m  # noqa: E402  (the farm chores' sheet helpers, not this file)
import anim  # noqa: E402
from art import arms, library  # noqa: E402
from art.backdrop_styles import BAYER  # noqa: E402
from art.craft_bench import lerp  # noqa: E402
from art.craft_strip import INK, box, mul  # noqa: E402
from art.inscription import GLYPHS  # noqa: E402
from artgen import hexc, shade  # noqa: E402

W, H, G, N, FPS, TAU = 960, 72, 50, 48, 12, math.tau
SECS, OFF = 4.0, 17
YY, XX = np.mgrid[0:H, 0:W].astype(np.float64)
DITHER = np.tile(BAYER - 0.5, (H // 4, W // 4))[..., None]

# ---------------------------------------------------------------- the library

LOOKS = {  # ambient, windows, candles, how the scribes are tinted
    "night": ((.34, .33, .62), .7, .8, (208, 200, 222)),
    "dawn": ((.56, .48, .66), .9, .5, (246, 228, 226)),
    "day": ((.72, .68, .82), 1.0, .3, (255, 255, 255)),
    "dusk": ((.52, .42, .58), .95, .65, (238, 208, 198)),
}
HOUR = {"night": 23.0, "dawn": 6.5, "day": 11.0, "dusk": 18.6}
WINDOWS = [46, 214, 384, 556, 740, 896]  # each 30 wide
WIN_W, WIN_Y0, WIN_Y1 = 30, 21, 44
CANDLES = [(24, 27), (104, 30), (188, 25), (288, 26), (338, 23), (376, 24), (530, 25), (660, 24), (706, 29), (800, 26), (866, 30), (940, 25)]
BOOKS = [(142, 58, 56), (52, 92, 136), (70, 116, 74), (172, 128, 58), (104, 70, 134), (52, 118, 122), (150, 88, 56), (96, 54, 78)]
ARC = np.array((.42, .52, 1.0))
GRIM, OWL, ORRERY = 622, 542, 356
RUG = 480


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


def gate(rgb, t):
    """A slow galaxy: two arms of light wheeling round, stars drifting in it."""
    u, v = (XX - PX) / PRX, (YY - PY) / PRY
    r = np.sqrt(u * u + v * v)
    a = np.arctan2(v, u)
    arm = (.5 + .5 * np.cos(2 * a + 8.5 * np.sqrt(r) - TAU * t)) ** 1.6
    fine = .5 + .5 * np.cos(4 * a - 11 * r + TAU * t + 1.3)
    k = np.clip(arm * (1.15 - .5 * r) + .3 * fine * arm + .5 * np.clip(1 - r * 3, 0, 1), 0, 1)[..., None]
    mix = np.clip(r * 1.3 - .25 + .2 * fine, 0, 1)[..., None]
    c = np.array((18, 14, 52.)) * (1 - k) + k * (np.array((186, 92, 232.)) * (1 - mix) + np.array((48, 116, 214.)) * mix)
    c += np.clip((r - .86) * 7, 0, 1)[..., None] * np.array((60, 80, 130.))
    return np.where(gate_mask()[..., None], c, rgb)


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
    up = f % 48 > 24 and look == "day"
    y0 = y - 10 + up
    d.rectangle((x - 4, y0 - 1, x + 4, y), fill=INK)
    d.rectangle((x - 5, y0 + 2, x + 5, y - 1), fill=INK)
    d.rectangle((x - 3, y0, x + 3, y), fill=c)
    d.rectangle((x - 4, y0 + 3, x + 4, y - 2), fill=c)
    d.point([(x - 4, y0 - 2), (x + 4, y0 - 2), (x - 3, y0 - 1), (x + 3, y0 - 1)], fill=mul(c, .8))
    d.rectangle((x - 2, y0 + 5, x + 2, y - 1), fill=(214, 188, 150))
    d.point([(x - 1, y0 + 6), (x + 1, y0 + 6), (x, y0 + 8)], fill=(136, 98, 72))
    turn = 1 if look != "day" and f % 48 in range(26, 40) else 0
    d.rectangle((x - 3 + turn, y0 + 1, x + 2 + turn, y0 + 3), fill=(226, 204, 168))
    eye = [(x - 2 + turn, y0 + 2), (x + 1 + turn, y0 + 2)]
    if look == "day" or f % 48 in (10, 11, 42):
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
    amb, win, cand, _ = LOOKS[look]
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
    seen = (np.abs(np.asarray(base, np.float64) - INK).sum(-1) < 3) | (YY < 0)
    rgb = np.where(seen[..., None], gate(rgb, t), rgb)
    rgb = rise(rgb, t)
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


# ---------------------------------------------------------------- the writing

STEPS = 12  # frames in one stroke of the quill: a second
STAFF = {"oak": ("earth", "#7aa04a"), "maple": ("storm", "#f2b03c"), "elderwood": ("soul", "#b888f0")}
RECIPES = {  # name, kind, item, its light, what is melted into it
    "air": ("Air Glyph", "glyph", "glyph_air", "#8fc4f4", ()),
    "water": ("Water Glyph", "glyph", "glyph_water", "#4f9fe8", ()),
    "earth": ("Earth Glyph", "glyph", "glyph_earth", "#8ac850", ()),
    "fire": ("Fire Glyph", "glyph", "glyph_fire", "#ff7a30", ()),
    "dust": ("Dust Glyph", "glyph", "glyph_dust", "#a48ac0", ("glyph_air", "glyph_earth")),
    "storm": ("Storm Glyph", "glyph", "glyph_storm", "#f8dc50", ("glyph_air", "glyph_water")),
    "magma": ("Magma Glyph", "glyph", "glyph_magma", "#ff5430", ("glyph_earth", "glyph_fire")),
    "void": ("Void Glyph", "glyph", "glyph_void", "#a868f0", ("glyph_smoke", "glyph_dust")),
    "soul": ("Soul Glyph", "glyph", "glyph_soul", "#ff7ab0", ("glyph_storm", "glyph_magma")),
    "staff_oak": ("Oak Staff", "staff", "staff_oak", "#7ad860", ("glyph_earth",)),
    "staff_elderwood": ("Elderwood Staff", "staff", "staff_elderwood", "#c088ff", ("glyph_soul",)),
    "parchment": ("Parchment", "sheet", "parchment", "#8fa4f0", ()),
}
KINDS = ["glyph", "staff", "sheet"]
BX, TOP, ST = 23, 37, 22  # the desk's middle and top on the 48 px station frame, which stands at lane x 22

# both hands conduct, open: near x, y, far x, y, body dip (worker frame px)
STROKE = {
    "glyph": [(0, 29, 17, 33, 31, 0), (3, 34, 20, 30, 28, 0), (6, 33, 27, 29, 20, 1), (9, 28, 25, 33, 25, 0)],
    "staff": [(0, 30, 30, 31, 22, 1), (4, 32, 22, 32, 28, 0), (7, 30, 13, 31, 32, 0), (9, 29, 20, 31, 27, 0)],
    "sheet": [(0, 28, 20, 28, 28, 0), (4, 35, 19, 34, 29, 0), (6, 35, 22, 34, 27, 1), (9, 30, 22, 29, 28, 0)],
}
LIFT = {"glyph": 4, "staff": 1, "sheet": 4}


def lift(kind, f):
    return LIFT[kind] + round(math.sin(TAU * f / STEPS))


@functools.lru_cache(None)
def scribe(who, kind, f):
    hx, hy, gx, gy, bob = [round(v) for v in lerp(STROKE[kind], f)]
    skin = hexc(anim.LOOKS[who]["skin"])
    body = arms.nearer(anim.player_pose(0, bob, who, None, "chop", arm=False), 3)
    n = lambda x, y: (x / 48.0, y / 48.0)

    def draw(c):
        arms.arm(c, [n(17.3, 24 + bob), n(gx, gy)], skin, far=True, spread=True)
        body(c)
        arms.arm(c, [n(17.3, 24 + bob), n(hx, hy)], skin, spread=True)
    return anim.render48(draw)


def light(rid):
    return hexc(RECIPES[rid][3])[:3]


@functools.lru_cache(None)
def desk(rid, f):
    """The rune circle standing behind the work, then the desk and its inkwell."""
    im = Image.new("RGBA", (48, 48))
    d = ImageDraw.Draw(im)
    c, t = light(rid), f / STEPS
    cx, cy = BX, 23
    halo = np.zeros((48, 48, 4), np.uint8)
    y, x = np.mgrid[0:48, 0:48]
    q = np.clip(1 - np.sqrt((x - cx) ** 2 + (y - cy) ** 2) / 23, 0, 1)
    k = np.floor(q * 5 + np.tile(BAYER - .5, (12, 12)) * .8) / 5
    halo[..., :3] = c
    halo[..., 3] = np.clip(k * (190 + 30 * math.sin(TAU * t)), 0, 255)
    im.alpha_composite(Image.fromarray(halo, "RGBA"))
    lt = mixc(c, (255, 255, 255), .6)
    d.ellipse((cx - 17, cy - 17, cx + 17, cy + 17), outline=c + (255,))
    d.ellipse((cx - 11, cy - 11, cx + 11, cy + 11), outline=mul(c, .8) + (255,))
    for q in (0, .5):  # two triangles turning in the circle
        tri = [(cx + 17 * math.cos(TAU * ((j + q + t) / 3)), cy + 17 * math.sin(TAU * ((j + q + t) / 3))) for j in range(3)]
        d.polygon(tri, outline=mul(c, .8) + (255,))
    for j in range(8):  # letters of light riding round it, the other way
        a = TAU * (j - t) / 8
        rune(d, j, cx + 20 * math.cos(a), cy + 20 * math.sin(a), lt + (255,))
    # its own small circle on the floor
    d.ellipse((1, 41, 45, 47), fill=(0, 0, 0, 90))
    d.ellipse((1, 41, 45, 47), outline=c + (255,))
    for j in range(8):
        a = TAU * (j + t) / 8
        x, y = 23 + 20 * math.cos(a), 44 + 2 * math.sin(a)
        d.line((x - 1, y, x, y), fill=lt + (255,))
    # the altar: carved stone, a bowl of light in its top
    st = (104, 92, 140)
    box(d, 17, TOP + 4, 29, 43, mul(st, .8))
    box(d, 14, 44, 32, 45, st)
    box(d, 8, TOP, 38, TOP + 2, st)
    d.line((9, TOP + 1, 37, TOP + 1), fill=(214, 170, 88))
    d.line((12, TOP - 1, 34, TOP - 1), fill=c)
    d.line((15, TOP - 1, 31, TOP - 1), fill=lt if f % 6 < 3 else mixc(c, lt, .5))
    rune(d, 2, 23, TOP + 6, lt)
    for x in range(12, 35):  # light standing up out of it to hold the work
        h = 5 + 3 * math.sin(x * 1.7 + TAU * t) * math.sin(x * .6)
        for y in range(int(h)):
            im.alpha_composite(Image.new("RGBA", (1, 1), lt + (int(170 * (1 - y / h)),)), (x, TOP - 2 - y))
    return im


@functools.lru_cache(None)
def sprite(name):
    a = np.asarray(m.art("Items/" + name)).copy()
    a[a[..., 3] < 200] = 0
    a = Image.fromarray(a, "RGBA")
    return a.crop(a.getbbox())


@functools.lru_cache(None)
def finished(rid):
    a = sprite(RECIPES[rid][2])
    im = Image.new("RGBA", (48, 48))
    im.alpha_composite(a, (BX - a.width // 2, max(0, TOP - a.height)))
    return im


@functools.lru_cache(None)
def sign(rid):
    """The glyph's own pixels: whatever on the tablet isn't bark or edge. In writing order, slantwise from the top left."""
    a = np.asarray(finished(rid)).astype(int)
    b = np.asarray(Image.open("Assets/Resources/Art/Items/glyph_air.png").convert("RGBA")).astype(int)
    b = b[b[..., 3] > 200]
    air = np.array(hexc(GLYPHS["air"])[:3])
    bark = {tuple(p[:3]) for p in b if np.abs(p[:3] - air).sum() > 30}
    ys, xs = np.nonzero(a[..., 3] > 0)
    y0, x0, y1, x1 = ys.min(), xs.min(), ys.max(), xs.max()
    pts = [(x, y) for y in range(y0 + 4, y1 - 3) for x in range(x0 + 3, x1 - 3) if tuple(a[y, x, :3]) not in bark]
    return sorted(pts, key=sum)


@functools.lru_cache(None)
def piece(rid, s):
    """The work after s of 5 parts: 0 blank, 5 finished."""
    kind = RECIPES[rid][1]
    fin = finished(rid)
    if s >= 5:
        return fin
    out, c = fin.copy(), light(rid)
    px = out.load()
    if kind == "glyph":
        pts = sign(rid)
        face = max(((n, v) for n, v in out.getcolors(4096) if v[3]), key=lambda q: q[0])[1]
        cut = sum(pts[min(len(pts) - 1, int(len(pts) * s / 5))]) if s else -1
        for x, y in pts:
            if x + y >= cut:
                px[x, y] = mul(face, .86 if (x + y) % 2 else 1) + (255,)  # pencilled in
            elif cut - x - y <= 4:
                px[x, y] = mixc(c, (255, 255, 255), .75) + (255,)  # still wet with light
        done = {q for q in pts if sum(q) < cut}
        for y in range(48):  # the bark glows round what is written
            for x in range(48):
                if (x, y) not in done and px[x, y][3] and sum(px[x, y][:3]) > 300:
                    e = min((abs(x - u) + abs(y - v) for u, v in done), default=9)
                    if e < 4:
                        px[x, y] = mixc(px[x, y][:3], mixc(c, (255, 255, 255), .3), (.75, .75, .5, .25)[e]) + (255,)
    elif kind == "staff":
        blank = sprite("blank_" + RECIPES[rid][2])
        out = Image.new("RGBA", (48, 48))
        out.alpha_composite(blank, (BX - blank.width // 2, max(0, TOP - blank.height)))
        px, fp = out.load(), fin.load()
        ys = [y for y in range(48) if any(fp[x, y][3] for x in range(48))]
        cut = ys[-1] - (ys[-1] - ys[0] - 9) * s / 5  # upward from the foot; the stone lights last
        for y in ys:
            run = [x for x in range(48) if px[x, y][3] and sum(px[x, y][:3]) > 100]
            if y > cut and run and y % 4 != 1:
                q = run[len(run) // 2]
                px[q, y] = mixc(c, (255, 255, 255), .5 if y - cut < 5 else .1) + (255,)
                if y % 4 == 3 and px[q - 1, y][3]:
                    px[q - 1, y] = c + (255,)
    else:  # bark bleached into a sheet, side to side
        x0, _, x1, _ = fin.getbbox()
        r = random.Random(4)
        for y in range(48):
            e = x0 + (x1 - x0) * s / 5 + r.randint(-1, 1)
            for x in range(48):
                p = px[x, y]
                if p[3] and sum(p[:3]) > 300 and x > e:
                    k = .72 if (y * 3 + x // 5) % 7 == 0 else 1
                    px[x, y] = mul((184, 128, 78), k * (1.12 if y % 5 == 0 else 1)) + (255,)
                elif p[3] and sum(p[:3]) > 300 and s and e - x < 2:
                    px[x, y] = (206, 218, 255, 255)
    return out


@functools.lru_cache(None)
def nib(rid, s, f):
    """Where the quill is writing, on the station frame."""
    kind, w = RECIPES[rid][1], math.sin(TAU * f / STEPS * 2)
    up = lift(kind, f)
    b = finished(rid).getbbox()
    if kind == "glyph":
        pts = sign(rid)
        x, y = pts[min(len(pts) - 1, int(len(pts) * (s + f / STEPS) / 5))]
        near = [q for q in pts if abs(sum(q) - x - y) < 2]
        x, y = near[int((w + 1) / 2.01 * len(near))]
    elif kind == "staff":
        k = (s + f / STEPS) / 5
        x, y = b[0] + 4 + (b[2] - b[0] - 10) * k + 1.5 * w, b[3] - 3 - (b[3] - b[1] - 9) * k
    else:
        x, y = b[0] + (b[2] - b[0] - 3) * (s + f / STEPS) / 5, (b[1] + b[3]) / 2 + 8 * w
    return round(x), round(y) - up


def fx(rid, s, f):
    """In front: the glyphs being melted in circle the work, sparks spiral up it."""
    im = Image.new("RGBA", (48, 48))
    d = ImageDraw.Draw(im)
    c, t = light(rid), f / STEPS
    w = mixc(c, (255, 255, 255), .6)
    for j in range(7):
        p = (t + j / 7) % 1
        x = BX + (15 - 5 * p) * math.cos(TAU * (p * .8 + j * .43))
        y = 35 - p * 32
        d.point((x, y), fill=(w if p < .5 else c) + (255 if p < .75 else 130,))
        if j % 3 == 0:
            d.point((x, y + 1), fill=c + (150,))
    old = RECIPES[rid][4]
    for j, g in enumerate(old):
        a = TAU * (t + j / len(old))
        r = 18 - s * 1.6
        x, y = BX + r * math.cos(a), 12 + 3.5 * math.sin(a) + s
        ic = sprite(g).resize((9, 9) if s < 3 else (7, 7), 0)
        gc = hexc(GLYPHS[g[6:]])[:3]
        for k in range(1, 5):
            b = a - k * .16
            d.point((BX + r * math.cos(b), 12 + 3.5 * math.sin(b) + s), fill=gc + (230 - k * 45,))
        x, y = int(x) - ic.width // 2, int(y) - ic.height // 2
        im.alpha_composite(ic, (max(0, min(48 - ic.width, x)), max(0, y)))
    trail = [nib(rid, s, (f - k) % STEPS) for k in range(4)]  # the quill writes by itself, trailing light
    for k in (3, 2, 1):
        d.line(trail[k] + trail[k - 1], fill=mixc(c, (255, 255, 255), .7 - k * .2) + (240 - k * 55,))
    x, y = trail[0]
    lean = round(math.sin(TAU * f / STEPS * 2))
    pts = [(x, y), (x + 2, y - 5), (x + 4 + lean, y - 11), (x + 9 + lean, y - 16), (x + 9 + lean, y - 9), (x + 6, y - 4)]
    d.polygon(pts, fill=(250, 246, 255, 255), outline=INK + (255,))
    d.line((x + 1, y - 2, x + 7 + lean, y - 13), fill=mixc(c, (255, 255, 255), .35))
    d.line((x, y, x + 1, y - 2), fill=(255, 206, 96))
    d.point([(x - 1, y), (x + 1, y), (x, y + 1), (x, y - 1), (x, y)], fill=(255, 255, 255, 255))
    hx, hy = [round(v) for v in lerp(STROKE[RECIPES[rid][1]], f)][:2]  # magic runs from the fingertips to it
    hx -= ST - 3
    for k in range(9):
        p = (k / 9 + t) % 1
        q = (round(hx + (x - hx) * p), round(hy + (y - hy) * p - 7 * math.sin(math.pi * p) + 1.5 * math.sin(TAU * (p * 2 + t))))
        d.point(q, fill=(w if k % 2 else c) + (255,))
        if k % 3 == 0:
            d.point((q[0] + 1, q[1]), fill=c + (190,))
    d.point([(hx, hy - 1), (hx + 1, hy + 1)], fill=(255, 255, 255, 255))
    return im


@functools.lru_cache(None)
def flash(rid, i):
    """Finished: a pillar of light, two rings opening, letters and sparks thrown out (6 frames)."""
    im = Image.new("RGBA", (48, 48))
    d = ImageDraw.Draw(im)
    c = light(rid)
    al = 255 - i * 36
    lt = mixc(c, (255, 255, 255), .7)
    hw = (11, 13, 10, 7, 4, 2)[i]
    for x in range(BX - hw, BX + hw + 1):
        e = 1 - abs(x - BX) / (hw + 1)
        d.line((x, 0, x, 37), fill=mixc(c, (255, 255, 255), e) + (int(al * .85 * e),))
    for r in (6 + i * 4, i * 4):
        d.ellipse((BX - r, 21 - r, BX + r, 21 + r), outline=lt + (al,), width=2 if i < 3 else 1)
    d.ellipse((BX - 8 - i * 3, 43 - i * .6, BX + 8 + i * 3, 45 + i * .6), outline=lt + (al,))
    for j in range(6):
        a = TAU * (j + .5) / 6
        rune(d, j, BX + math.cos(a) * (7 + i * 3), 21 + math.sin(a) * (7 + i * 3), lt + (al,))
    q = random.Random(3)
    for _ in range(26):
        a, v = q.uniform(0, TAU), q.uniform(2.4, 5)
        d.point((BX + math.cos(a) * v * (i + 1), 21 + math.sin(a) * v * (i + 1)), fill=mixc(c, (255, 255, 255), q.random()) + (al,))
    return im


@functools.lru_cache(None)
def chest(rid, n):
    """The case beside the desk: up to five finished pieces, on a 24 x 24 frame, feet at 23."""
    im = Image.new("RGBA", (24, 24))
    d = ImageDraw.Draw(im)
    ic = sprite(RECIPES[rid][2])
    ic = ic.resize((max(4, ic.width // 2), max(4, ic.height // 2)), 0)
    d.ellipse((1, 20, 23, 23), fill=(0, 0, 0, 70))
    d.rectangle((3, 11, 20, 15), fill=(36, 24, 40))
    for i in range(n):
        im.alpha_composite(ic, (max(0, min(24 - ic.width, 2 + i * 9 // 4)), max(0, 17 - ic.height + (i % 2))))
    box(d, 3, 14, 20, 21, (84, 70, 142))
    d.line((3, 14, 20, 14), fill=(222, 178, 92))
    d.line((3, 21, 20, 21), fill=(176, 134, 66))
    d.rectangle((10, 16, 13, 19), fill=(222, 178, 92))
    d.point([(11, 17), (12, 18)], fill=light(rid))
    return im


# ---------------------------------------------------------------- the bar

def tint(im, look):
    if look == "day":
        return im
    a = np.asarray(im).astype(np.float64)
    a[..., :3] *= np.array(LOOKS[look][3]) / 255
    return Image.fromarray(a.astype(np.uint8), "RGBA")


@functools.lru_cache(8)
def back_cached(look, f):
    return back(look, f)


def bar(w, rid, crew=1, look="day", f=20, S=1):
    """f: frame at 12 a second. Laid out with the built strips' numbers (craft-strip/built.py)."""
    Hh, portrait, Z = 144, w < 700, 3
    t = f / FPS
    bg = back_cached(look, f % N).resize((W * Z, H * Z), 0)
    ox = (W * Z - w) // 2
    im = bg.crop((ox, OFF * Z, ox + w, OFF * Z + Hh)).convert("RGBA")
    pad = 4 if portrait else 12
    ww = w - 2 * pad
    scales = [3] + [2] * (crew - 1)
    spare = ww - sum(70 * s for s in scales)
    fits = crew == 1 or spare >= 0
    gap = spare / (crew + 1) if fits else spare / (crew - 1)
    x = gap if fits else 0
    d = ImageDraw.Draw(im)
    kind = RECIPES[rid][1]
    for i, sc in enumerate(scales):
        X, floor = int(pad + x), Hh - (18 if i == 0 else 26)
        step = ww if crew == 1 else 70 * sc + gap - 32 * (sc - 2)
        at = t + i * 1.7 * SECS
        cuts, since = int(at / SECS), at % SECS
        p, k = since / SECS, int(at * FPS) % STEPS
        s = min(4, int(p * 5))

        def al(a, left, up=0, lit=False):
            a = (a if lit else tint(a, look)).resize((a.width * sc, a.height * sc), 0)
            y, l = floor - a.height - int(up * sc), X + int(left * sc)
            if l < w and l + a.width > 0 and y + a.height > 0:
                im.alpha_composite(a, (max(0, l), max(0, y)), (max(0, -l), max(0, -y)))
        fly = cuts and since < .5
        n = cuts - 1 if fly else cuts
        al(desk(rid, k), ST, lit=True)
        if i == 0 or step >= 150:
            al(chest(rid, 0 if n == 0 else (n - 1) % 5 + 1), 64)
        if not fly or since > .25:
            al(piece(rid, s), ST, lift(kind, k), lit=True)
        al(scribe(m.WHO[i], kind, k), 0)
        al(fx(rid, s, k), ST, lit=True)
        if fly:  # done: a ring of light, and it floats over into the case
            al(flash(rid, int(since * 12)), ST, lit=True)
            q = since / .5
            al(finished(rid), ST + 30 * q, 16 * 4 * q * (1 - q) * .5 - 6 * q + LIFT[kind] * (1 - q), True)
        if i:
            pw = math.floor(min(72, step - 4))
            px, y = X + 32 * sc - pw // 2, floor - 4
            d.rectangle((px, y, px + pw - 1, y + 19), fill=(13, 11, 9), outline=(138, 106, 44))
            d.rectangle((px + 1, y + 1, px + 1 + int((pw - 3) * p), y + 18), fill=(110, 88, 45))
            ic = m.item(RECIPES[rid][2], 16)
            im.paste(ic, (px + pw // 2 - 8, y + 2), ic)
        x += 70 * sc + gap
    im = im.resize((w * S, Hh * S), 0)
    if not portrait:
        d = ImageDraw.Draw(im)
        fo, tx = m.font(11 * S), RECIPES[rid][0].upper()
        tw = d.textlength(tx, font=fo) + 34 * S
        x1 = (w - 54) * S
        d.rectangle((x1 - tw, 16 * S, x1, 40 * S), fill=(13, 11, 9), outline=(138, 106, 44), width=S)
        gx = x1 - tw + 13 * S
        d.polygon([(gx - 4 * S, 28 * S), (gx, 24 * S), (gx + 4 * S, 28 * S), (gx, 32 * S)], fill=(217, 173, 85))
        d.text((gx + 11 * S, 21 * S), tx, font=fo, fill=(243, 205, 117))
    return m.frame_card(im.convert("RGB"), S)


def today(w, rid, S=1):
    """The bar as the game draws it now, from its own clips."""
    im = Image.new("RGBA", (w, 144))
    bg = m.art("Anim/bglight_inscription_24")
    bg = bg.resize((bg.width * 3, 144), 0)
    for x in range(0, w, bg.width):
        im.paste(bg, (x, 0))
    x = (w - 210) // 2
    im.alpha_composite(m.art("Anim/inscribe_%s_idle" % rid).crop((96, 0, 144, 48)).resize((144, 144), 0), (x + 66, -8))
    im.alpha_composite(m.art("Anim/player_inscribe").crop((96, 0, 144, 48)).resize((144, 144), 0), (x, -8))
    d = ImageDraw.Draw(im)
    d.rectangle((x + 8, 135, x + 76, 142), fill=INK, outline=(0, 0, 0))
    d.rectangle((x + 9, 136, x + 50, 141), fill=(217, 173, 85))
    return m.frame_card(im.convert("RGB").resize((w * S, 144 * S), 0), S)


def one(a):
    return (today if a[0] == "today" else bar)(*a[1])


def gif_frame(f):
    f += 48 * 2
    ims = [bar(760, "storm", 1, "day", f), bar(760, "void", 3, "night", f), bar(760, "staff_oak", 1, "dusk", f), bar(760, "fire", 2, "dawn", f)]
    o = Image.new("RGB", (ims[0].width, sum(i.height + 8 for i in ims) - 8), (18, 16, 14))
    y = 0
    for i in ims:
        o.paste(i, (0, y))
        y += i.height + 8
    return o


def sheet(rows, path, S, cols=1):
    g = 10 * S
    w, h = max(r.width for r in rows), max(r.height for r in rows)
    n = (len(rows) + cols - 1) // cols
    o = Image.new("RGB", (cols * (w + g) + g, n * (h + g) + g), (18, 16, 14))
    for i, r in enumerate(rows):
        o.paste(r, (g + i % cols * (w + g), g + i // cols * (h + g)))
    o.save(os.path.join(OUT, path))


def main(quick):
    S = 1 if quick else 2
    F = 48 * 3
    looks = ["day", "dawn", "day", "night", "dusk", "night", "day", "dusk", "night", "dawn", "night", "dusk"]
    jobs = {
        "1-before-after.png": (1, [("today", (1250, "storm", S)), ("new", (1250, "storm", 1, "day", F + 32, S))]),
        "2-every-recipe.png": (1, [("new", (1250, r, 1, l, F + 30 + i % 3, S)) for i, (r, l) in enumerate(zip(RECIPES, looks))]),
        "3-full-crew.png": (1, [("new", (1250, r, 5, l, F + 29, S)) for r, l in (("fire", "day"), ("void", "night"), ("staff_oak", "dusk"), ("parchment", "dawn"))]),
        "4-phone.png": (3, [("new", (374, r, n, l, F + 30, S)) for r, n, l in (("air", 1, "day"), ("soul", 1, "night"), ("staff_elderwood", 1, "dusk"), ("parchment", 1, "dawn"), ("magma", 3, "night"), ("water", 5, "day"))]),
        "5-a-glyph.png": (3, [("new", (374, r, 1, "day", F + k, S)) for r in ("magma", "staff_oak", "parchment") for k in (8, 28, 50)]),
    }
    flat = [j for _, (_, js) in jobs.items() for j in js]
    with Pool(4) as p:
        res = iter(p.map(one, flat, 1))
        for name, (cols, js) in jobs.items():
            sheet([next(res) for _ in js], name, S, cols)
        if not quick:
            fr = p.map(gif_frame, range(0, 48), 4)
            big = Image.new("RGB", (fr[0].width, fr[0].height * 2))
            big.paste(fr[0], (0, 0))
            big.paste(fr[24], (0, fr[0].height))
            pal = big.quantize(256, Image.MEDIANCUT, dither=0)
            q = [i.quantize(palette=pal, dither=0) for i in fr]
            q[0].save(os.path.join(OUT, "6-moving.gif"), save_all=True, append_images=q[1:], duration=80, loop=0, optimize=False)


if __name__ == "__main__":
    main("quick" in sys.argv)
