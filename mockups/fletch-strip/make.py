"""Fletching's work scene as a living strip: one bowyer's workshop open onto an archery range, for every bow and arrow.
Run from the repo's root: python3 mockups/fletch-strip/make.py [quick]. Mockup only: nothing here is read by the game."""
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
from art.craft_strip import DITHER, INK, XX, YY, box, c3, jar, mul  # noqa: E402
from art.crafting import TOTEM_WOOD  # noqa: E402
from art.ranged_magic import ARROWS  # noqa: E402
from artgen import hexc, shade  # noqa: E402

W, H, G, N, FPS, TAU = 960, 72, 50, 48, 12, math.tau
SECS, OFF, POSES = 2.5, 17, 30  # an action, the strip's hidden rows, poses over one action's progress
LOOKS = {  # ambient, window, lamps, how the crew is tinted
    "night": ((.42, .43, .58), .5, 1.0, (208, 202, 214)),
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

# ---------------------------------------------------------------- what's made

RECIPES = {"crude_bow": ("Crude Bow", "bow", (164, 124, 66))}
for k, name in (("normal", "Bow"), ("oak", "Oak Bow"), ("willow", "Willow Bow"), ("maple", "Maple Bow"), ("yew", "Yew Bow"),
                ("ironwood", "Ironwood Bow"), ("elderwood", "Elderwood Bow")):
    RECIPES["bow_" + k] = (name, "bow", c3(TOTEM_WOOD[k]))
RECIPES["bow_astral"] = ("Astral Bow", "bow", (36, 42, 92))
for k in ARROWS:
    RECIPES["arrow_" + k] = (k.title() + " Arrows", "arrow", k)


def limb(d, x, y0, y1, depth, c, w=3):
    """A bow's stave, nocks at x, belly to the left."""
    cy, hh = (y0 + y1) / 2, (y1 - y0) / 2
    lite = tuple(min(255, int(v * 1.35 + 22)) for v in c)
    pts = []
    for y in range(int(y0), int(y1) + 1):
        u = abs(y - cy) / hh
        k = 1 - u ** 2.3
        pts.append((round(x + depth * k), y, w if u < .8 else w - 1))
    for a, y, t in pts:
        d.line((a - 1, y, a + t, y), fill=INK)
    d.line((pts[0][0], y0 - 1, pts[0][0] + 1, y0 - 1), fill=INK)
    d.line((pts[-1][0], y1 + 1, pts[-1][0] + 1, y1 + 1), fill=INK)
    last = None
    for a, y, t in pts:
        d.line((a, y, a + t - 1, y), fill=c)
        d.point((a, y), fill=lite)
        d.point((a + t - 1, y), fill=mul(c, .7) if t > 2 else c)
        if last is not None and abs(a - last) > 1:
            d.line((min(a, last), y, max(a, last), y), fill=c)
        last = a
    for i in (0, 1, -2, -1):  # horn nocks
        d.point((pts[i][0], pts[i][1]), fill=(236, 226, 200))
    if w > 2:
        mid = len(pts) // 2
        for a, y, t in pts[mid - 3:mid + 4]:
            d.line((a, y, a + t - 1, y), fill=tuple(min(255, int(v * .5 + 104)) for v in c) if y % 2 else tuple(min(255, int(v * .5 + 70)) for v in c))
    return pts


def stars(d, pts, c, t):
    """The astral bow twinkles."""
    if c == (36, 42, 92):
        for i in range(2, len(pts) - 2, 4):
            if math.sin(TAU * (t + i * .37)) > -.2:
                d.point((pts[i][0] + i % 2, pts[i][1]), fill=(178, 204, 255))


def arrow(d, x, y, a, tier, parts=3, smooth=1.0, L=34, vane_w=4):
    """An arrow with its nock at (x, y), pointing at angle a (0 right, 90 down). parts: feathers on 0-2, 3 the head too."""
    wood, head, vane = ARROWS[tier]
    c, v = c3(TOTEM_WOOD[wood]), c3(vane)
    c = tuple(min(255, int(q * 1.25 + 24)) for q in c)
    ux, uy = math.cos(math.radians(a)), math.sin(math.radians(a))
    at = lambda s, o=0: (x + ux * s - uy * o, y + uy * s + ux * o)

    def layer(ink):
        if parts >= 1:
            for side in ((-1, 1) if parts >= 2 else (-1,)):
                q = [at(2, side), at(1, side * vane_w), at(8, side * vane_w), at(12, side)]
                d.polygon(q, fill=INK if ink else v if side < 0 else mul(v, .8), outline=INK if ink else None)
                if ink:
                    d.line([at(0, side * (vane_w + .6)), at(9, side * (vane_w + .6))], fill=INK)
                else:
                    for s in (4, 7):
                        d.line([at(s, side), at(s - 1, side * 3)], fill=mul(v, .72))
        if ink:
            d.line([at(-1), at(L + 1)], fill=INK, width=4)
        else:
            d.line([at(0), at(L)], fill=c, width=2)
            d.line([at(0, -.5), at(L, -.5)], fill=mul(c, 1.25))
        if parts >= 3:
            hc = c3(head) if head else tuple(min(255, int(q * 1.3 + 20)) for q in c)
            k = 1 if ink else 0
            q = [at(L - 2 - k, -3 - k), at(L + 6 + k * 2, 0), at(L - 2 - k, 3 + k)]
            d.polygon(q, fill=INK if ink else hc)
            if not ink:
                d.line([at(L - 1, -2), at(L + 5, 0)], fill=tuple(min(255, int(q * 1.3 + 30)) for q in hc))
    layer(True)
    layer(False)
    if smooth < 1:  # bark still on, past the knife
        bark = mul(c, .62)
        for s in range(int(L * smooth), L):
            p = at(s, -1 if s % 5 else -2)
            d.line([p, at(s, 1)], fill=bark if s % 4 else mul(c, .84))


# ---------------------------------------------------------------- the workshop

def quiver(d, x, y, c, vs):
    for i, v in enumerate(vs):
        d.line((x + 1 + i * 2, y - 5 - i % 2, x + 1 + i * 2, y), fill=(200, 172, 122))
        d.rectangle((x + i * 2, y - 8 - i % 2, x + 1 + i * 2, y - 5 - i % 2), fill=v)
    d.polygon([(x - 1, y), (x + 8, y), (x + 7, y + 15), (x + 1, y + 15)], fill=c, outline=INK)
    d.line((x, y + 2, x + 7, y + 2), fill=(222, 178, 84))
    d.line((x + 1, y + 12, x + 6, y + 12), fill=mul(c, 1.4))
    d.line((x + 1, y + 4, x + 1, y + 11), fill=mul(c, 1.35))


def barrel(d, x, y, w=14, h=14, c=(136, 90, 54)):
    box(d, x, y - h, x + w, y, c)
    for i in range(3, w, 4):
        d.line((x + i, y - h + 1, x + i, y), fill=mul(c, .74))
    for a in (y - h + 2, y - 3):
        d.line((x, a, x + w, a), fill=(122, 126, 134))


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
        j = round(1.4 * math.sin(TAU * t * 12)) if t < .62 else 0
        q.line((near - 5, 14 + j, near, 13), fill=(240, 220, 170))
        q.point((near - 6, 14 + j), fill=(246, 240, 228))
    elif t > .36:
        z = (t - .36) / .14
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
            f = i + int(t * 24) % 3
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
        b = f // 24 % 2
        d.ellipse((5, 12 - b, 23, 21), fill=wh)
        d.polygon([(3, 13), (8, 14), (7, 18)], fill=wh)
        d.ellipse((8, 13 - b, 18, 19), fill=gr)
        d.ellipse((16, 9 - b, 21, 14 - b), fill=wh)  # head turned back under the wing
        d.line((15, 12 - b, 13, 13 - b), fill=bill)
        d.line((18, 11 - b, 19, 11 - b), fill=(60, 50, 46))
    else:
        walk = look == "dawn"
        step = f // 4 % 2 if walk else 0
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
            j = f // 2 % 2
            d.line((20, 12, 21, 6), fill=wh, width=3)
            d.ellipse((15, 4 + j, 21, 8 + j), fill=wh)
            d.line((14, 7 + j, 12, 9 + j), fill=bill, width=2)
            d.point((17, 5 + j), fill=(40, 34, 34))
        else:
            d.line((20, 12, 21, 3), fill=wh, width=3)
            d.ellipse((19, 0, 24, 5), fill=wh)
            d.line((25, 3, 27, 3), fill=bill, width=2)
            d.point((22, 2), fill=(40, 34, 34))
    a = np.asarray(m.outline(l) or l).astype(np.float64)
    a[..., :3] *= np.array(LOOKS[look][3]) / 255 * {"night": .8, "dusk": .9}.get(look, 1)
    l = Image.fromarray(a.astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(im, "RGBA")
    d.ellipse((x - 10, y - 2, x + 9, y + 1), fill=(0, 0, 0, 80))
    if flip:
        l = l.transpose(Image.FLIP_LEFT_RIGHT)
    im.paste(l, (x - 14, y - 22), l)


# ---------------------------------------------------------------- the work: a 72 x 48 lane, feet at 45

TOP, NX, AY = 37, 43, 30  # the bench's top, the bow's string, the arrow's height


def ease(a, b, k):
    k = max(0, min(1, k))
    return a + (b - a) * k * k * (3 - 2 * k)


def seg(p, *keys):
    """Values eased between (p, v...) keys."""
    for a, b in zip(keys, keys[1:]):
        if p < b[0]:
            return [ease(u, v, (p - a[0]) / (b[0] - a[0])) for u, v in zip(a[1:], b[1:])]
    return list(keys[-1][1:])


def bow_state(p):
    """bend 0-1, how far up the string is, the pull on it, the near hand, the far hand, the dip."""
    bend = seg(p, (.42, 0), (.70, 1))[0]
    up = seg(p, (.12, 0), (.40, 1))[0]
    pull = seg(p, (.74, 0), (.86, 6))[0] if p < .87 else 5 * math.cos((p - .87) * 95) * max(0, 1 - (p - .87) / .11)
    top = 7 + 3 * bend
    hand = seg(p, (0, 34, 30), (.12, NX - 2, 33), (.40, NX - 2, 9), (.42, NX - 2, 9), (.70, NX - 1, 12), (.76, NX - 1, 23), (.86, NX - 7, 23), (.88, NX - 9, 23), (1, 34, 30))
    far = seg(p, (0, 38, 26), (.12, NX + 3, 27), (.42, NX + 3, 27), (.70, NX + 8, 22), (1, NX + 8, 22))
    return bend, up, pull, top, hand, far, 1 if .5 < p < .72 else 0


def arrow_state(p):
    """How smooth the shaft is, parts on it, the hand, what it holds, the dip."""
    if p < .40:
        q = max(0, (p - .10) / .30)
        s = (q * 3) % 1  # three strokes, each further along
        x = 30 + 28 * min(1, (int(q * 3) + min(1, s * 1.5)) / 3)
        return (x - 30) / 28, 0, (x - 7, AY - 2 - (3 if s > .7 or q == 0 else 0)), "knife", int(.2 < s < .7)
    if p < .70:
        q = (p - .40) / .15
        k, n = q % 1, int(q)
        h = seg(k, (0, 48, 27), (.35, 46, 22), (.7, 37, AY - 3 + n * 5), (1, 37, AY - 3 + n * 5))
        return 1, n + (k > .7), h, None if k > .7 else "feather", int(k > .6)
    q = (p - .70) / .30
    h = seg(q, (0, 46, 20), (.3, 58, 22), (.5, 53, AY), (.75, 53, AY), (1, 44, 23))
    return 1, 2 + (q > .5), h, "head" if q <= .5 else None, int(.4 < q < .7)


@functools.lru_cache(None)
def bench(kind):
    im = Image.new("RGBA", (72, 48))
    d = ImageDraw.Draw(im)
    wd = (158, 106, 64)
    d.ellipse((26, 42, 65, 47), fill=(0, 0, 0, 70))
    box(d, 27, TOP, 63, TOP + 2, wd)
    d.line((27, TOP + 1, 62, TOP + 1), fill=(136, 88, 52))
    for a in (30, 58):
        box(d, a, TOP + 4, a + 2, 45, (112, 72, 44))
    d.line((34, 41, 56, 41), fill=INK, width=3)
    d.line((34, 41, 56, 41), fill=(112, 72, 44))
    if kind == "bow":  # a coil of bowstring, a cake of beeswax
        box(d, 56, TOP - 4, 60, TOP - 1, (232, 222, 196))
        d.line((56, TOP - 3, 60, TOP - 3), fill=(186, 170, 134))
        box(d, 33, TOP - 2, 37, TOP - 1, (232, 178, 70))
    else:
        for a in (39, 56):  # two forks for the shaft
            box(d, a, AY + 3, a + 1, TOP - 1, (112, 72, 44))
            d.point([(a - 1, AY + 2), (a + 2, AY + 2)], fill=INK)
    return im


@functools.lru_cache(None)
def work(rid, f):
    """The bench and the piece at pose f of POSES."""
    _, kind, c = RECIPES[rid]
    p = f / POSES
    im = bench(kind).copy()
    d = ImageDraw.Draw(im)
    slide = 0 if p >= .1 else round(8 * (1 - p / .1))  # the next one is brought to the bench
    if kind == "bow":
        bend, up, pull, top, hand, _, _ = bow_state(p)
        x, y1 = NX - slide, 35
        limb_im = ImageDraw.Draw(im)
        pts = limb(limb_im, x, round(top) + slide // 2, y1, 2 + 8 * bend, c, 2 if rid == "crude_bow" else 3)
        st = (248, 240, 220)

        def string(q):
            d.line(q, fill=INK, width=3)
            d.line(q, fill=st)
        if p < .12:
            d.line([(x, y1), (x - 3, y1 + 1), (x - 1, y1 + 1)], fill=st)
        elif up < 1 or bend < .02:  # drawn up the bow in the hand, slack behind it
            hx, hy = hand
            string([(x, y1 - 1), (x - 3 * (1 - up) - 1, (y1 + hy) / 2), (hx, hy)])
        else:
            slack = 4 * (1 - bend)
            my = (top + y1) / 2
            string([(x, top + 1), (x - slack - pull, my), (x, y1 - 1)])
        stars(d, pts, c, p)
        if p > .87:  # it sings
            k = int((p - .87) * 30)
            for s in (-1, 1):
                a = x - 5 - k * 2
                d.line((a, 21 + s * 7, a + 1, 21 + s * 5), fill=(255, 244, 200))
            glint(d, x + 12, 13, k)
    else:
        smooth, parts, hand, _, _ = arrow_state(p)
        arrow(d, 30 - slide, AY - slide // 2, 0, c, parts, smooth, 28)
        if p < .42 and p > .12:
            sx = hand[0] + 6
            for j in range(3):  # curls off the knife
                q = (p * 9 + j / 3) % 1
                a, b = sx + 2 + j * 2 - q * 3, AY - 4 - 11 * q + 13 * q * q
                d.point([(a, b), (a + 1, b - 1), (a + 2, b)], fill=(248, 230, 186))
                d.point((a + 2, b + 1), fill=(214, 176, 118))
        for i in range(min(8, int(smooth * 9))):
            a = 42 + (i * 5) % 13
            d.line((a, TOP - 1 - i // 5, a + 1, TOP - 1 - i // 5), fill=(240, 216, 164) if i % 2 else (206, 166, 110))
        if .84 < p:
            glint(d, 63, AY - 4, int((p - .84) * 30))
    return im


def glint(d, x, y, k):
    r = (1, 3, 2, 1)[k] if k < 4 else 0
    if r:
        d.line((x - r, y, x + r, y), fill=(255, 250, 220))
        d.line((x, y - r, x, y + r), fill=(255, 250, 220))


@functools.lru_cache(None)
def fletcher(who, rid, f):
    """The worker at pose f, 72 x 48: the player's body, big floating hands that reach the bench's far end."""
    _, kind, c = RECIPES[rid]
    p = f / POSES
    if kind == "bow":
        _, _, _, _, hand, far, dip = bow_state(p)
        hold = None
    else:
        _, _, hand, hold, dip = arrow_state(p)
        far = (33 if p < .4 else 45, AY + 1)
    hx, hy = [round(v) for v in hand]
    dx = 24 if hx > 34 else 0  # the near hand is drawn on a frame of its own, further right
    hx -= dx
    skin, steel = hexc(anim.LOOKS[who]["skin"]), hexc(anim.AXE_METALS["iron"])
    body = arms.nearer(anim.player_pose(0, dip, who, None, "chop", arm=False), 5)
    n = lambda q: (q[0] / 48, q[1] / 48)

    def draw(cv):
        arms.arm(cv, [(.36, .60 + dip / 48), n(far)], skin, far=True)
        body(cv)

    def near(cv):
        arms.arm(cv, [(.36 - dx / 48, .60 + dip / 48), n((hx, hy))], skin)
        if hold == "knife":
            cv.line([n((hx + 1, hy - 1)), n((hx + 7, hy + 1))], steel, .06)
            cv.line([n((hx + 1, hy - 2)), n((hx + 7, hy))], shade(steel, 1.4), .014)
        arms.hand(cv, hx / 48, hy / 48, skin)
    im = Image.new("RGBA", (72, 48))
    im.alpha_composite(anim.render48(draw))
    im.alpha_composite(anim.render48(near), (dx, 0))
    hx += dx
    d = ImageDraw.Draw(im)
    if hold == "feather":
        v = c3(ARROWS[c][2])
        q = [(hx - 1, hy - 3), (hx - 6, hy - 6), (hx - 9, hy - 5), (hx - 4, hy - 1)]
        d.polygon(q, fill=v, outline=INK)
        d.line((hx - 2, hy - 3, hx - 7, hy - 5), fill=mul(v, .7))
    elif hold == "head":
        h = c3(ARROWS[c][1] or "#c49a68")
        d.polygon([(hx + 2, hy - 4), (hx + 9, hy), (hx + 2, hy + 4)], fill=INK)
        d.polygon([(hx + 3, hy - 2), (hx + 7, hy), (hx + 3, hy + 2)], fill=h)
    return im


def rack_piece(d, rid, i, x, y):
    """Piece i of the five done, standing in its rack; (x, y): the rack's left and floor."""
    _, kind, c = RECIPES[rid]
    if kind == "bow":
        a = x + 3 + i * 3
        d.line((a, y - 32, a, y - 7), fill=(248, 240, 220))
        pts = limb(d, a, y - 33, y - 6, 6, c, 2)
        stars(d, pts, c, i * .2)
    else:
        arrow(d, x + 6 + (i * 6) % 14, y - 27 + (i * 3) % 5, 90, c, 2, 1, 10, 2)


RW, RH = 28, 48  # the rack's frame, at lane 64


@functools.lru_cache(None)
def rack(rid, n):
    """Where the finished work goes: bows in a stand, arrows feathers up in a barrel. Up to five."""
    im = Image.new("RGBA", (RW, RH))
    d = ImageDraw.Draw(im)
    d.ellipse((1, 42, 25, 47), fill=(0, 0, 0, 70))
    if RECIPES[rid][1] == "bow":
        box(d, 2, 33, 23, 34, (112, 72, 44))
        for i in range(n):
            rack_piece(d, rid, i, 0, 45)
        box(d, 1, 38, 23, 44, (146, 98, 58))
        d.line((1, 41, 23, 41), fill=(98, 62, 38))
    else:
        d.rectangle((4, 29, 21, 33), fill=(50, 32, 22))
        for i in range(n):
            rack_piece(d, rid, i, 0, 45)
        barrel(d, 4, 45, 17, 13, (146, 98, 58))
    return im


HW, HH, HOPS = 60, 64, 6  # the hop's frame, from lane 30, its floor 48


@functools.lru_cache(None)
def hop(rid, i, n):
    """Frame i of HOPS: the finished piece tipping off the bench into place n of the rack."""
    _, kind, c = RECIPES[rid]
    q = i / HOPS
    im = Image.new("RGBA", (HW, HH))
    d = ImageDraw.Draw(im)
    arc = -14 * 4 * q * (1 - q)
    if kind == "bow":
        x = ease(NX, 64 + 3 + n * 3, q) - 30
        y = 16 + arc * .5
        top, bot = ease(10, 12, q), ease(35, 39, q)
        a = round(x)
        d.line((a, y + top, a, y + bot), fill=(248, 240, 220))
        stars(d, limb(d, a, round(y + top), round(y + bot), ease(10, 6, q), c, 3 if q < .5 else 2), c, q)
    else:
        x = ease(30, 64 + 6 + (n * 6) % 14, q) - 30
        y = ease(AY, 18 + (n * 3) % 5, q) + 16 + arc * .5
        arrow(d, x, y, ease(0, 90, q), c, 3, 1, ease(28, 20, q), 4 if q < .6 else 3)
        if q > .5:  # its point is already inside the barrel
            d.rectangle((34, 48, HW, HH), fill=(0, 0, 0, 0))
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


def bar(w, rid, crew=1, look="day", f=20, S=1, card=True):
    """f: frame at 12 a second. Laid out with the built strips' numbers (craft-strip/built.py)."""
    Hh, portrait, Z = 144, w < 700, 3
    t = f / FPS
    ox = (W * Z - w) // 2
    im = back_cached(look, f % N).resize((W * Z, H * Z), 0).crop((ox, OFF * Z, ox + w, OFF * Z + Hh)).convert("RGBA")
    pad = 4 if portrait else 12
    ww = w - 2 * pad
    scales = [3] + [2] * (crew - 1)
    spare = ww - sum(70 * s for s in scales)
    fits = crew == 1 or spare >= 0
    gap = spare / (crew + 1) if fits else spare / (crew - 1)
    x = gap if fits else 0
    d = ImageDraw.Draw(im)
    for i, sc in enumerate(scales):
        X, floor = int(pad + x), Hh - (18 if i == 0 else 26)
        step = ww if crew == 1 else 70 * sc + gap - 32 * (sc - 2)
        at = t + i * 1.7 * SECS
        cuts, since = int(at / SECS + 1e-6), at % SECS
        p = since / SECS
        k = min(POSES - 1, int(p * POSES))

        def al(a, left):
            a = tint(a, look).resize((a.width * sc, a.height * sc), 0)
            y, l = floor - a.height, X + int(left * sc)
            if l < w and l + a.width > 0 and y + a.height > 0:
                im.alpha_composite(a, (max(0, l), max(0, y)), (max(0, -l), max(0, -y)))
        fly = cuts and since < .5
        n = cuts - 1 if fly else cuts
        if i == 0 or step >= 150:
            al(rack(rid, 0 if n == 0 else (n - 1) % 5 + 1), 64)
        al(work(rid, k), 0)
        al(fletcher(m.WHO[i], rid, k), 0)
        if fly:
            al(hop(rid, int(since * FPS), (cuts - 1) % 5), 30)
        if i:
            pw = math.floor(min(72, step - 4))
            px, y = X + 32 * sc - pw // 2, floor - 4
            d.rectangle((px, y, px + pw - 1, y + 19), fill=(13, 11, 9), outline=(138, 106, 44))
            d.rectangle((px + 1, y + 1, px + 1 + int((pw - 3) * p), y + 18), fill=(110, 88, 45))
            ic = m.item(rid, 16)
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
    return m.frame_card(im.convert("RGB"), S) if card else im.convert("RGB")


def today(w, rid, S=1):
    im = Image.new("RGBA", (w, 144))
    bg = m.art("Anim/bg_fletching").resize((384, 144), 0)
    for x in range(0, w, 384):
        im.paste(bg, (x, 0))
    x = (w - 210) // 2
    im.alpha_composite(m.art("Anim/fletch_%s_idle" % rid).crop((0, 0, 48, 48)).resize((144, 144), 0), (x + 66, -8))
    im.alpha_composite(m.art("Anim/player_fletch").crop((96, 0, 144, 48)).resize((144, 144), 0), (x, -8))
    d = ImageDraw.Draw(im)
    d.rectangle((x + 8, 135, x + 76, 142), fill=INK, outline=(0, 0, 0))
    d.rectangle((x + 9, 136, x + 50, 141), fill=(217, 173, 85))
    return m.frame_card(im.convert("RGB").resize((w * S, 144 * S), 0), S)


def one(a):
    return (today if a[0] == "today" else bar)(*a[1])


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
    F = 30 * 3  # the fourth action, three in the rack
    new = lambda w, r, n, l, k: ("new", (w, r, n, l, F + k, S))
    jobs = {
        "1-before-after.png": (1, [("today", (1250, "bow_oak", S)), new(1250, "bow_oak", 1, "day", 25)]),
        "2-time-of-day.png": (1, [new(1250, r, 1, l, k) for r, l, k in (("arrow_iron", "dawn", 8), ("bow_willow", "day", 18), ("arrow_starsteel", "dusk", 15), ("bow_astral", "night", 25))]),
        "3-full-crew.png": (1, [new(1250, "bow_maple", 5, "day", 10), new(1250, "arrow_elderwood", 5, "night", 24)]),
        "4-phone.png": (3, [new(374, r, n, l, k) for r, n, l, k in (("bow_yew", 1, "day", 24), ("arrow_steel", 1, "night", 16), ("arrow_bronze", 5, "dusk", 25))]),
        "5-step-by-step.png": (4, [new(374, r, 1, "day", k) for r in ("bow_oak", "arrow_duskite") for k in ((2, 9, 18, 26) if r[0] == "b" else (3, 8, 16, 26))]),
    }
    flat = [j for _, (_, js) in jobs.items() for j in js]
    with Pool(4) as p:
        res = iter(p.map(one, flat, 1))
        for name, (cols, js) in jobs.items():
            sheet([next(res) for _ in js], name, S, cols)


if __name__ == "__main__":
    main("quick" in sys.argv)
