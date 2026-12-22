"""Fletching's work scene (WorkScene.cs strip mode, FarmStripSky.ShowLand "farmstrip_fletchery"; mockups/fletch-strip): one
bowyer's workshop for every bow and arrow, 960x72 as the other strips' places, following the time of day. Only what's on the
bench changes with the recipe (fletch_bench.py).

Open onto an archery range (clouds, pennants, an arrow landing in the butts every loop, torches after dark), bows on pegs,
feathers drying on a line, a bow drawn down on the tillering post, the glue stove, and the goose the feathers come from
(preens by day, waddles about at dawn, asleep by the stove after dark). Lit and dithered as Crafting's (craft_strip.py).
Only + - * / sqrt floor on numpy, so the art check matches on any CPU."""
import functools
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import library
from .craft_bench import _edge
from .craft_strip import DITHER, INK, TAU, XX, YY, box, c3, mul
from .crafting import TOTEM_WOOD
from .fletch_bench import barrel, limb

W, H, G, N, FPS = 960, 72, 50, 24, 6  # G: the wall's foot
LOOKS = {  # ambient, window, lamps, the light on the goose (FarmStripSky.IndoorTints: the workers')
    "night": ((.42, .43, .58), .5, 1.0, (212, 200, 206)),
    "dawn": ((.74, .66, .66), .8, .45, (246, 228, 220)),
    "day": ((.98, .95, .87), .6, .12, (255, 255, 255)),
    "dusk": ((.72, .60, .58), .85, .6, (238, 208, 192)),
}
HOUR = {"night": 23.0, "dawn": 6.5, "day": 12.0, "dusk": 19.0}
RANGES = [(108, 196), (330, 428), (752, 840)]  # the openings onto the range
Y0, Y1 = 22, 41
LAMPS = [84, 262, 441, 603, 736, 880]
STOVE = 668
WOODS = [c3(TOTEM_WOOD[w]) for w in ("normal", "oak", "willow", "maple", "yew", "ironwood", "elderwood")]
VANES = [(236, 230, 216), (200, 74, 60), (82, 118, 168), (226, 180, 72), (236, 230, 216), (110, 150, 90)]



def quiver(d, x, y, c, vs):
    for i, v in enumerate(vs):
        d.line((x + 1 + i * 2, y - 5 - i % 2, x + 1 + i * 2, y), fill=(200, 172, 122))
        d.rectangle((x + i * 2, y - 8 - i % 2, x + 1 + i * 2, y - 5 - i % 2), fill=v)
    d.polygon([(x - 1, y), (x + 8, y), (x + 7, y + 15), (x + 1, y + 15)], fill=c, outline=INK)
    d.line((x, y + 2, x + 7, y + 2), fill=(222, 178, 84))
    d.line((x + 1, y + 12, x + 6, y + 12), fill=mul(c, 1.4))
    d.line((x + 1, y + 4, x + 1, y + 11), fill=mul(c, 1.35))




def bow_wall(d, x, n, first=0):
    """Finished bows on two pegged rails."""
    for y in (26, 38):
        box(d, x - 2, y, x + n * 11 - 1, y + 1, (112, 72, 46))
    for i in range(n):
        c = tuple(min(255, int(v * 1.15 + 12)) for v in WOODS[(i + first) % 7])
        a = x + i * 11
        d.line((a, 23, a, 43), fill=(238, 230, 208))
        limb(d, a, 22, 44, 5, c, 2)


def staves(d, x, r, n=6):
    for i in range(n):
        c = tuple(min(255, int(v * 1.2 + 16)) for v in r.choice(WOODS))
        a, t = x + i * 4, r.randint(22, 27)
        d.line((a, G + 1, a + 5, t), fill=INK, width=4)
        d.line((a, G + 1, a + 5, t), fill=c, width=2)
    box(d, x - 3, 42, x + n * 4 + 2, 43, (112, 72, 46))


def butt(d, x, y, r):
    """A straw target on its legs."""
    d.line((x - r, y + r + 3, x, y), fill=(74, 48, 32))
    d.line((x + r, y + r + 3, x, y), fill=(74, 48, 32))
    for k, c in ((1, (222, 196, 128)), (.72, (236, 230, 214)), (.5, (92, 138, 190)), (.3, (206, 72, 58))):
        q = r * k
        d.ellipse((x - q, y - q, x + q, y + q), fill=c)


@functools.lru_cache(None)
def room():
    r = random.Random(12)
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    plaster = (176, 158, 122)
    d.rectangle((0, 0, W, G), fill=plaster)
    for _ in range(1500):  # uneven limewash
        x, y = r.randrange(W), r.randrange(18, G)
        d.line((x, y, x + r.randint(1, 6), y), fill=mul(plaster, r.uniform(.91, 1.07)))
    tm = (98, 64, 42)
    for x in (20, 100, 204, 268, 322, 436, 536, 642, 744, 848, 930):  # timber frame
        box(d, x - 3, 18, x + 2, G, tm, 1.3)
    for x, s in ((20, 1), (268, -1), (436, 1), (536, -1), (744, -1), (930, -1)):
        d.line((x + 3 * s, 34, x + 17 * s, 20), fill=INK, width=6)
        d.line((x + 3 * s, 34, x + 17 * s, 20), fill=tm, width=4)
    d.rectangle((0, 43, W, G - 1), fill=(78, 92, 62))  # green boarding
    for x in range(0, W, 8):
        d.line((x, 44, x, G - 1), fill=(56, 68, 46))
        d.line((x + 1, 44, x + 1, G - 1), fill=(96, 112, 76))
    box(d, -2, 42, W + 2, 43, (124, 82, 52))
    ys = (G, 53, 57, 62, 68, 76)  # flagstones, larger as they come nearer
    for k in range(5):
        x = -r.randint(0, 20)
        while x < W:
            w = r.randint(16, 26) + k * 5
            c = mul((136, 126, 112), r.uniform(.88, 1.06) * (.9 + k * .03))
            d.rectangle((x, ys[k], x + w, ys[k + 1] - 1), fill=c)
            d.line((x, ys[k], x + w, ys[k]), fill=mul(c, 1.14))
            d.line((x, ys[k + 1] - 1, x + w, ys[k + 1] - 1), fill=(84, 76, 70))
            d.line((x + w, ys[k], x + w, ys[k + 1] - 1), fill=(84, 76, 70))
            x += w + 1
    d.line((0, G, W, G), fill=(66, 54, 46))
    for y in range(55, 66):  # a reed mat, its border like fletching
        a = 82 - (y - 55) // 5
        c = (92, 116, 70) if y in (57, 63) else (158, 140, 88) if y % 2 else (150, 132, 82)
        d.line((480 - a, y, 480 + a, y), fill=c)
        for x in range(480 - a + 6, 480 + a, 12):
            d.point((x + y % 2, y), fill=mul(c, .88))
    d.rectangle((397, 54, 563, 54), fill=(74, 62, 48))
    d.line((399, 66, 561, 66), fill=(74, 62, 48))
    for _ in range(70):  # shavings
        x, y = int(r.gauss(490, 120)), r.randint(G + 2, 66)
        d.line((x, y, x + r.randint(1, 3), y), fill=r.choice([(232, 206, 150), (206, 170, 112), (240, 222, 178)]))
    for x, y, v in ((372, 63, 0), (548, 60, 1), (610, 64, 0), (300, 61, 2), (452, 65, 4)):  # stray feathers
        d.line((x, y, x + 4, y - 1), fill=VANES[v], width=1)
        d.line((x + 1, y - 1, x + 3, y - 2), fill=mul(VANES[v], .85))
    for x0, x1 in RANGES:
        box(d, x0 - 3, Y0 - 2, x1 + 2, Y1 + 2, (124, 82, 52))
        box(d, x0 - 5, Y1 + 1, x1 + 4, Y1 + 3, (152, 104, 64))
    # the middle: what you see on every screen
    barrel(d, 275, G + 1)
    for x, c, v in ((294, (134, 74, 44), VANES[:3]), (308, (78, 98, 62), VANES[2:5])):
        quiver(d, x, 33, c, v)
    bow_wall(d, 545, 5)
    box(d, 610, 24, 632, 25, tm)  # the tillering post
    box(d, 619, 24, 621, G + 1, (134, 90, 56))
    for y in range(30, 48, 3):
        d.line((619, y, 620, y), fill=(66, 42, 28))
    box(d, STOVE - 11, 34, STOVE + 11, G + 1, (74, 76, 86), 1.5)  # the glue stove
    d.rectangle((STOVE - 7, 40, STOVE + 7, 46), fill=INK)
    d.line((STOVE - 8, 38, STOVE + 8, 38), fill=(112, 114, 124))
    box(d, STOVE + 4, 17, STOVE + 8, 33, (62, 64, 74), 1.5)
    box(d, STOVE - 9, 28, STOVE, 32, (156, 92, 52), 1.4)
    d.line((STOVE - 8, 28, STOVE - 1, 28), fill=(224, 164, 74))
    d.line((STOVE - 2, 28, STOVE + 2, 22), fill=(202, 160, 104))
    # further out: only a wide window shows it
    bow_wall(d, 32, 5, 3)
    staves(d, 212, r)
    barrel(d, 246, G + 1)
    staves(d, 696, r, 7)
    bow_wall(d, 862, 6, 2)
    quiver(d, 6, 33, (78, 98, 62), VANES[1:4])
    quiver(d, 942, 33, (134, 74, 44), VANES[:3])
    for x in (277, 281, 285, 248, 252, 256):  # arrows in the barrels
        v = VANES[(x // 4) % 6]
        d.line((x, 29, x, 35), fill=(206, 178, 126))
        d.rectangle((x - 1, 25 + x % 3, x + 1, 30 + x % 3), fill=v)
        d.line((x, 25 + x % 3, x, 30 + x % 3), fill=mul(v, .7))
    d.rectangle((0, 17, W, 19), fill=INK)
    d.rectangle((0, 0, W, 18), fill=(88, 58, 38))
    d.line((0, 18, W, 18), fill=(130, 88, 56))
    return im


@functools.lru_cache(None)
def open_mask():
    a = Image.new("L", (W, H))
    d = ImageDraw.Draw(a)
    for x0, x1 in RANGES:
        d.rectangle((x0, Y0, x1 - 1, Y1), fill=255)
    return np.asarray(a) > 0


def view(w, look, t, seed):
    """The range outside: butts in a mown field, pennants, and every loop an arrow lands."""
    h = Y1 - Y0 + 1
    li = library.Light(HOUR[look])
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        k = min(1, y / 11)
        d.line((0, y, w, y), fill=tuple(int(li.top[i] + (li.bot[i] - li.top[i]) * k) for i in range(3)))
    r = random.Random(seed)
    k = {"night": .44, "dawn": .82, "day": 1.22, "dusk": .74}[look]
    if look == "night":
        for j in range(22):
            x, y = r.randrange(w), r.randrange(8)
            if math.sin(TAU * (t * 2 + j * .37)) > -.5:
                d.point((x, y), fill=(206, 216, 246))
        d.ellipse((w - 24, 1, w - 19, 6), fill=(238, 236, 214))
        d.ellipse((w - 22, 0, w - 17, 5), fill=tuple(int(v) for v in li.top[:3]))
    else:
        c = {"day": (250, 252, 255), "dawn": (255, 226, 214), "dusk": (250, 190, 160)}[look]
        for j, (y, l) in enumerate(((3, 12), (5, 9), (2, 7))):
            x = (12 + 41 * j + t * (w + 20)) % (w + 20) - 14  # one crossing a loop
            d.rectangle((x, y, x + l, y + 1), fill=c)
            d.rectangle((x + 2, y - 1, x + l - 3, y - 1), fill=c)
    for x in range(-3, w, 6):  # the wood behind
        s = r.randint(0, 3)
        sw = round(.6 * math.sin(TAU * t + x))
        g = mul((56, 96, 58), k * r.uniform(.85, 1.1))
        d.ellipse((x + sw, 6 + s, x + 9 + sw, 16), fill=g)
        d.line((x + 2 + sw, 7 + s, x + 5 + sw, 7 + s), fill=mul(g, 1.3))
    for y in range(12, h):  # mown in stripes
        g = mul((112, 158, 74) if (y - 12) // 2 % 2 else (98, 144, 66), k * (.92 + .012 * (y - 12)))
        d.line((0, y, w, y), fill=g)
    sub = Image.new("RGB", (w, h), (1, 2, 3))
    q = ImageDraw.Draw(sub)
    near = int(w * .70)
    butt(q, int(w * .15), 10, 2.5)
    butt(q, int(w * .37), 11, 3.5)
    butt(q, near, 12, 5)
    for a, y in ((near - 1, 11), (near + 2, 13)):
        q.line((a - 4, y - 1, a, y), fill=(240, 220, 170))
        q.point((a - 5, y - 2), fill=(206, 72, 58))
    if t > .5:
        j = (1 if int(t * N + .5) % 2 else -1) if t < .64 else 0
        q.line((near - 5, 14 + j, near, 13), fill=(240, 220, 170))
        q.point((near - 6, 14 + j), fill=(246, 240, 228))
    elif t > .28:
        z = (t - .28) / .22
        x = -8 + z * (near + 3)
        y = 9 + 4 * z * z
        q.line((x, y, x + 6, y + z), fill=(240, 220, 170))
        q.point((x - 1, y), fill=(246, 240, 228))
    for a in (int(w * .26), int(w * .53), int(w * .92)):  # pennants
        q.line((a, 5, a, 16), fill=(112, 76, 50))
        for i in range(6):
            y = 6 + round(.9 * math.sin(TAU * (t * 3 - i * .16)))
            if i < 6:
                q.line((a + 1 + i, y, a + 1 + i, y + max(0, 3 - i // 2)), fill=(212, 74, 58) if a != int(w * .53) else (232, 186, 76))
    s = np.asarray(sub).astype(float)
    b = np.asarray(im).copy()
    on = (s.sum(axis=2) != 6)
    b[on] = np.clip(s[on] * min(1.05, k + .1), 0, 255)
    im = Image.fromarray(b)
    if look in ("night", "dusk"):  # torches by the butts
        d = ImageDraw.Draw(im)
        for i, a in enumerate((near - 11, near + 11)):
            f = i + int(t * N + .5) % 3
            for y in range(12, h):
                for x in range(a - 8, a + 9):
                    v = 1 - math.hypot((x - a) / 8, (y - 14) / 6)
                    if 0 <= x < w and v > .35 and (x + y) % 2:
                        d.point((x, y), fill=mul((230, 170, 90), .55 + v * .5) if look == "night" else (222, 170, 96))
            d.line((a, 13, a, 17), fill=(60, 40, 30))
            d.line((a, 10 + f % 2, a, 12), fill=(255, 196, 90))
            d.point((a, 12), fill=(255, 246, 190))
    return im


def lamp_at(j, t):
    a = .13 * math.sin(TAU * (t + j * .23))
    return LAMPS[j] + round(6 * math.sin(a)), 25


def moving(im, look, t):
    d = ImageDraw.Draw(im)
    for i, (x0, x1) in enumerate(RANGES):
        im.paste(view(x1 - x0, look, (t + i * .31) % 1, i + 3), (x0, Y0))
        d.line((x0, Y0, x1 - 1, Y0), fill=(66, 44, 32))
        for x in (x0 + (x1 - x0) // 2,):  # a post in the middle
            d.rectangle((x - 1, Y0, x + 1, Y1), fill=INK)
            d.line((x, Y0, x, Y1), fill=(132, 90, 56))
    for x0, n in ((275, 6), (210, 7), (694, 6)):  # goose feathers drying on a line
        pts = [(x0 + i, 21 + 2.4 * math.sin(math.pi * i / (n * 8))) for i in range(0, n * 8, 2)]
        d.line(pts, fill=(222, 206, 160))
        for i in range(n):
            y = 22 + 2.4 * math.sin(math.pi * (i * 8 + 4) / (n * 8))
            s = 1.6 * math.sin(TAU * t + i * .8) + .6 * math.sin(TAU * t * 2 + i)
            v = VANES[(i * 5 + x0) % 6]
            a = x0 + i * 8 + 4
            d.line((a, y, a + s, y + 7), fill=INK, width=4)
            d.line((a, y, a + s, y + 6), fill=v, width=2)
            d.line((a, y, a + s, y + 7), fill=mul(v, .72))
    # the bow on the tillering post, drawn down notch by notch and let up again
    p = .5 - .5 * math.cos(TAU * t)
    c, drop = (186, 122, 70), 2 + 9 * p
    tip = 3 + 5 * p
    top = [(620 - s * u, 27 + tip * (u / 15) ** 2) for s in (1,) for u in range(15, 0, -1)] + [(620 + u, 27 + tip * (u / 15) ** 2) for u in range(16)]
    d.line(top, fill=INK, width=5)
    d.line(top, fill=c, width=3)
    d.line([(x, y - 1) for x, y in top], fill=mul(c, 1.3))
    d.line((605, 27 + tip, 620, 29 + tip + drop), fill=(240, 232, 212))
    d.line((635, 27 + tip, 620, 29 + tip + drop), fill=(240, 232, 212))
    box(d, 618, 30 + tip + drop, 622, 32 + tip + drop, (120, 124, 134), 1.5)
    for j in range(len(LAMPS)):
        x, y = lamp_at(j, t)
        d.line((LAMPS[j], 19, x, y - 4), fill=INK)
        d.rectangle((x - 3, y - 4, x + 3, y - 3), fill=(52, 50, 54))
        d.rectangle((x - 3, y - 2, x + 3, y + 3), fill=(40, 34, 32))
        d.rectangle((x - 2, y - 2, x + 2, y + 3), fill=(255, 206, 118))
        d.rectangle((x - 3, y + 4, x + 3, y + 4), fill=(52, 50, 54))


@functools.lru_cache(None)
def fields(look):
    li = library.Light(HOUR[look])
    lean = (.5 - li.p) * 44
    a = Image.new("L", (W, H))
    d = ImageDraw.Draw(a)
    for x0, x1 in RANGES:
        mid = (x0 + x1) // 2
        for u, v in ((x0, mid - 2), (mid + 2, x1)):
            d.polygon([(u + lean * .55, G + 1), (v + lean * .55 + 2, G + 1), (v + lean + 5, 67), (u + lean - 3, 67)], fill=225)
            d.polygon([(u, Y1), (v, Y1), (v + lean + 5, 66), (u + lean - 3, 66)], fill=130)
    sh = np.asarray(a.filter(ImageFilter.GaussianBlur(1.4)), np.float64) / 255
    glow = np.zeros((H, W))
    for x0, x1 in RANGES:
        dx = np.maximum(0, np.abs(XX - (x0 + x1) / 2) - 44)
        q = np.sqrt((dx / 40) ** 2 + ((YY - 32) / 36) ** 2)
        glow = np.maximum(glow, np.clip(1 - q, 0, 1) ** 2)
    return sh, glow, np.array(li.ray[:3], np.float64) / 255


def back(look, f):
    """Room frame f of N: 960 x 72."""
    t = f / N
    im = room().copy()
    moving(im, look, t)
    alb = np.asarray(im, np.float64)
    amb, win, lamps, _ = LOOKS[look]
    sh, glow, ray = fields(look)
    L = np.zeros((H, W, 3)) + amb
    L += ((sh * .5 * (1 + .06 * math.sin(TAU * t)) + glow * .3) * win)[..., None] * ray
    warm, fire = np.array((1, .72, .42)), np.array((1, .5, .22))
    for j in range(len(LAMPS)):
        x, y = lamp_at(j, t)
        q = np.sqrt(((XX - x) / 92) ** 2 + ((YY - y - 6) / 58) ** 2)
        fl = 1 + .07 * math.sin(TAU * (t * 3 + j * .3)) + .04 * math.sin(TAU * (t * 7 + j))
        L += (np.clip(1 - q, 0, 1) ** 2 * fl * lamps * .95)[..., None] * warm
    q = np.sqrt(((XX - 486) / 80) ** 2 + ((YY - 36) / 44) ** 2)
    L += (np.clip(1 - q, 0, 1) ** 2 * lamps * .55)[..., None] * warm
    q = np.sqrt(((XX - STOVE) / 46) ** 2 + ((YY - 46) / 24) ** 2)
    fl = 1 + .14 * math.sin(TAU * t * 5) + .08 * math.sin(TAU * t * 11)
    L += (np.clip(1 - q, 0, 1) ** 2 * fl * (.3 + lamps * .6))[..., None] * fire
    L *= np.where(YY < 24, .82 + .03 * (YY - 18), 1)[..., None]  # the beam's shade
    rgb = alb * L
    rgb = np.where(open_mask()[..., None], alb, rgb)
    for j in range(len(LAMPS)):
        x, y = lamp_at(j, t)
        rgb[y - 2:y + 4, x - 2:x + 3] = alb[y - 2:y + 4, x - 2:x + 3]
    q = np.clip(rgb, 0, 255) / 255 * 15 + DITHER * .9
    out = Image.fromarray((np.clip(np.floor(q + .5), 0, 15) * 17).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(out, "RGBA")
    for j in range(len(LAMPS)):
        x, y = lamp_at(j, t)
        d.line((x, y, x, y + 2), fill=(255, 150, 60))
        d.point((x + (1 if math.sin(TAU * (t * 3 + j * .3)) > .5 else 0), y - 1), fill=(255, 246, 196))
    r = random.Random(4)  # the stove's embers, and steam off the glue
    for i in range(-6, 7):
        h = 2 + 1.6 * (1 - abs(i) / 7) + 1.4 * math.sin(TAU * (t * r.choice((3, 4, 5)) + r.random()))
        for y in range(int(max(1, h))):
            d.point((STOVE + i, 46 - y), fill=(255, 236, 150) if y < h * .35 else (255, 164, 60) if y < h * .7 else (214, 82, 40))
    for i in (-4, 0, 4):
        d.line((STOVE + i, 40, STOVE + i, 46), fill=(44, 40, 44))
    for i in range(4):
        p = (t * 2 + i / 4) % 1
        x, y = STOVE - 5 + round(1.6 * math.sin(TAU * p + i)), 26 - int(p * 9)
        d.rectangle((x, y, x + 1 + (p > .4), y + 1), fill=(236, 230, 218, int(150 * (1 - p))))
    r = random.Random(5)  # dust and down in the light
    for _ in range(240):
        x, y0, s = r.uniform(0, W - 1), r.random(), r.random()
        y = 40 + ((y0 + t) % 1) * 26
        x += 3 * math.sin(TAU * (t + s))
        if sh[int(y), int(x) % W] > .3 and math.sin(TAU * (t * 3 + s)) > .1:
            d.point((int(x) % W, int(y)), fill=mul(tuple(ray * 255), .95 if s > .6 else .8))
    goose(out, look, t, f)
    return out


def goose(im, look, t, f):
    """Where the feathers come from: preens by day, waddles about at dawn, sleeps by the stove after dark."""
    l = Image.new("RGBA", (30, 24))
    d = ImageDraw.Draw(l)
    wh, gr, bill = (240, 236, 224), (196, 194, 188), (236, 146, 52)
    flip, x, y = False, 362, 63
    if look in ("night", "dusk"):
        x, y = 636, 62
        b = f // 12 % 2
        d.ellipse((5, 12 - b, 23, 21), fill=wh)
        d.polygon([(3, 13), (8, 14), (7, 18)], fill=wh)
        d.ellipse((8, 13 - b, 18, 19), fill=gr)
        d.ellipse((16, 9 - b, 21, 14 - b), fill=wh)  # head turned back under the wing
        d.line((15, 12 - b, 13, 13 - b), fill=bill)
        d.line((18, 11 - b, 19, 11 - b), fill=(60, 50, 46))
    else:
        walk = look == "dawn"
        step = f // 2 % 2 if walk else 0
        if walk:
            k = t * 2 if t < .5 else 2 - t * 2
            x, flip = 346 + int(56 * k), t >= .5
        for a, up in ((12, step), (15, 1 - step if walk else 0)):
            d.line((a, 17, a, 21 - up), fill=bill)
            d.line((a, 21 - up, a + 2, 21 - up), fill=bill)
        d.ellipse((4, 9, 21, 18), fill=wh)
        d.polygon([(2, 9), (8, 11), (6, 15)], fill=wh)
        d.ellipse((7, 10, 16, 15), fill=gr)
        d.line((8, 13, 14, 14), fill=(164, 162, 158))
        preen = not walk and (t * 2) % 1 < .5
        if preen:
            j = f % 2
            d.line((20, 12, 21, 6), fill=wh, width=3)
            d.ellipse((15, 4 + j, 21, 8 + j), fill=wh)
            d.line((14, 7 + j, 12, 9 + j), fill=bill, width=2)
            d.point((17, 5 + j), fill=(40, 34, 34))
        else:
            d.line((20, 12, 21, 3), fill=wh, width=3)
            d.ellipse((19, 0, 24, 5), fill=wh)
            d.line((25, 3, 27, 3), fill=bill, width=2)
            d.point((22, 2), fill=(40, 34, 34))
    a = np.asarray(_edge(l)).astype(np.float64)
    a[..., :3] *= np.array(LOOKS[look][3]) / 255 * {"night": .8, "dusk": .9}.get(look, 1)
    l = Image.fromarray(a.astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(im, "RGBA")
    d.ellipse((x - 10, y - 2, x + 9, y + 1), fill=(0, 0, 0, 80))
    if flip:
        l = l.transpose(Image.FLIP_LEFT_RIGHT)
    im.paste(l, (x - 14, y - 22), l)


def fx(ids):
    """Spec name -> its BackdropFx loops, as craft_strip.fx(), one job per look (backdrops.py)."""
    out = {}
    for look in ids:
        name = "farmstrip_fletchery_" + look
        out["farmstrip_fletchery_living_" + look] = {"scene_w": W, "scene_h": H, "loops": [(name, 0, 0, FPS, [back(look, f).convert("RGBA") for f in range(N)])]}
    return out
