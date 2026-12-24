"""The animals Archery's leather comes from: the cow, the wild ox, the barrow viper and the snow wolf."""
import math

import numpy as np

from .clay import Creature, lerp, polar, ramp
from .parts import *

COAT = ramp("#5c4c52", "#a4938e", "#d8cabc", "#f3eadb", "#fffaf0")
PATCH = ramp("#25161a", "#48282a", "#74423a", "#9c6348", "#c68c62")
MUZZLE = ramp("#6e3a42", "#a8646a", "#d89490", "#f0b8ac", "#ffdcd0")
HOOF = ramp("#17121a", "#2c2430", "#483c44", "#6c5c5e", "#948280")
HORN = ramp("#4a3a34", "#8a745c", "#c4ad86", "#e8d8b0", "#fff6da")


def patch(c, m, pts, col):
    """A marking: the pixels of a part (its mask) inside these points take another ramp at the tone they have, so it follows the shading."""
    at = c._cover(np.asarray(c._mask(pts)) > 127) & m
    c.ramps.append(col)
    c.rgb[at] = np.array(col, float)[c.level[at]]
    c.rid[at] = len(c.ramps) - 1


def blob(x, y, rx, ry, n=14, rough=.16, seed=0):
    """The outline of a rough round marking."""
    out = []
    for i in range(n):
        a = i / n * math.tau
        k = 1 + rough * math.sin(a * 3 + seed) + rough * .6 * math.sin(a * 5 + seed * 2.3)
        out.append((x + math.cos(a) * rx * k, y + math.sin(a) * ry * k))
    return out


def hoofed(c, hip, knee, foot, r, col, sock=None, **k):
    """A hoofed animal's leg: thigh, a thin shin, the hoof flat on the ground."""
    c.limb([hip + (r[0],), knee + (r[1],), (foot[0], foot[1] + 5, r[2])], col, **k)
    if sock:
        c.limb([(lerp(knee[0], foot[0], .5), lerp(knee[1], foot[1] + 5, .5), r[2] + .2), (foot[0], foot[1] + 5, r[2] + .1)], sock, edge=0, **k)
    f = foot[0]
    c.plate([(f - r[2] - 1.8, foot[1]), (f - r[2] - .4, foot[1] + 4.4), (f + r[2] + .2, foot[1] + 4.4), (f + r[2] + .6, foot[1])], HOOF, bevel=1, **k)


def cow(c, j):
    c.shadow = (3, 27)
    b, s = j.b * .6, j.stride
    c.body(lean=j.lean, dx=j.dx, dy=j.up, pivot=(8, 6))
    # tail, its tuft swinging
    t = j.tail + j.b * 2
    c.curve([(24, 33, 1.8), (28.5, 27, 1.3), (29 + t * .4, 18, 1.1), (30 + t, 13, 1)], COAT, lift=-1)
    c.limb([(30 + t, 13.4, 1.6), (31 + t * 1.3, 7.6, 2.4), (31.4 + t * 1.5, 4.6, .8)], PATCH, tex=.3, cell=2)
    # far legs
    hoofed(c, (18, 21), (21 + s * .4, 12), (18 + s, 0), (6, 3, 2.3), COAT, lift=-1)
    hoofed(c, (-7, 21), (-6 - s * .4, 12), (-8 - s, 0), (5, 3, 2.3), COAT, lift=-1)
    # a barrel of a body, patched
    c.ball(11, 14.4 + b, 5, 4, MUZZLE)  # the udder
    for x in (8.4, 12):
        c.limb([(x, 11 + b, 1.1), (x - .3, 8.6 + b, .8)], MUZZLE, edge=0)
    m = c.curve([(-13, 28 + b, 10.4), (-2, 26 + b, 11), (9, 25.6 + b, 11.2), (18, 27.4, 10)], COAT)
    for p in (blob(-3, 33 + b, 7.4, 6.4, seed=1), blob(12, 25 + b, 7, 6.4, seed=4), blob(24, 34, 7, 7, seed=2), blob(-15, 20 + b, 4.6, 5, seed=5)):
        patch(c, m, p, PATCH)
    c.carve([(15, 34), (18.6, 32), (20, 27)], 1)  # the hip bone
    c.carve([(-9.6, 31 + b), (-7.4, 25 + b), (-9.4, 19 + b)], 1)
    # neck and head, low and stubborn
    hx, hy, k = -27 + j.head[0], 33 + b + j.head[1], j.jaw
    m = c.limb([(-13, 30 + b, 8.4), (hx + 5, hy + .4, 5.6)], COAT, edge=0)
    patch(c, m, blob(-17, 34 + b, 5, 5, seed=3), PATCH)
    c.curve([(-13.6, 38.4 + b, 1.1), (-17.6, 31 + b, 1.2), (-17, 22.6 + b, 1.2)], LEATHER)  # the bell's strap
    c.limb([(hx + 6, hy + 4, 2), (hx + 11, hy + 3.4, 1.7), (hx + 13, hy + 1.6 - j.ear, 1)], PATCH, lift=-1)  # far ear
    if k > .8:
        c.limb([(hx, hy - 4, 3.2), (hx - 7, hy - 7.4 - k, 2.4)], MUZZLE, lift=-1)
        c.plate([(hx - 1, hy - 3), (hx - 9, hy - 5), (hx - 9, hy - 6 - k), (hx - 2, hy - 6)], ramp("#2a0f18", "#4a1a26", "#702c38", "#9c4850", "#c87874"), bevel=1)
    c.limb([(hx - 1.6, hy + 7, 1.9), (hx - 5.4, hy + 9.4, 1.5), (hx - 6, hy + 13, .6)], HORN)
    m = c.limb([(hx + 2, hy + 2.4, 6.4), (hx - 4, hy - 2.4, 4.6)], COAT)
    patch(c, m, [(hx + 9, hy + 9), (hx + 4, hy + 9.6), (hx + 1.8, hy + 5.4), (hx + 1.6, hy + .4), (hx + 4, hy - 2), (hx + 9, hy - 5)], PATCH)
    c.limb([(hx - 5.6, hy - 3.6, 4.5), (hx - 8, hy - 4.6, 4)], MUZZLE)
    c.dots([(hx - 10.4, hy - 3), (hx - 9.6, hy - 3), (hx - 10.4, hy - 4), (hx - 6.4, hy - 2.2)], "#4a1c26")
    c.carve([(hx - 11, hy - 6.4), (hx - 6, hy - 7), (hx - 3.4, hy - 6)], 2)
    c.limb([(hx + 3.4, hy + 7.4, 1.9), (hx + 1.8, hy + 10.6, 1.5), (hx + 2.6, hy + 14.4, .6)], HORN)
    c.limb([(hx + 6, hy + 4.4, 2.2), (hx + 11.6, hy + 5.6, 2.1), (hx + 14.4, hy + 3.4 - j.ear, 1)], COAT)
    c.limb([(hx + 7.6, hy + 4.4, .9), (hx + 11.6, hy + 4.8, .9)], MUZZLE, edge=0)
    c.dots([(hx - 2, hy + 2.6), (hx - 1, hy + 2.6), (hx, hy + 2.6), (hx - 2, hy + 1.6), (hx - 1, hy + 1.6), (hx, hy + 1.6)], "#160d14")
    c.dot(hx - 2, hy + 2.6, "#ffffff")
    c.line([(hx - 4, hy + 5), (hx + 1.4, hy + 3.8)], "#2c1a1e")  # that look
    # the bell
    c.plate([(-20.4, 21.4 + b), (-15.6, 21.4 + b), (-14.4, 15.6 + b), (-21.6, 15.6 + b)], GOLD, bevel=1.4)
    c.ball(-18, 15 + b, 1.2, col=HOOF)
    # near legs
    hoofed(c, (17, 22), (21.6 + s * .4, 12.6), (17 + s * .8, 0), (7, 3.4, 2.6), COAT)
    hoofed(c, (-11, 22 + b), (-11 - s * .8, 12.6), (-14 - s * 1.4, 0), (6, 3.4, 2.6), COAT)
    if j.wind > .5:  # pawing the grass
        dust(c, -14, n=3, wide=6, size=2, col="#b9a78c", a=.45)
    if j.hit > .8:
        for r in (13, 17):
            swoosh(c, (hx + 2, hy), r, 128, 214, "#fff3cf", width=2)
        dust(c, 14, n=4, wide=12, size=3)


Creature("field_cow", cow, dict(lean=0, dx=0, up=0, stride=0, tail=0, ear=0, head=(0, 0), jaw=0),
         dict(lean=-5, dx=6, stride=-5, tail=6, ear=2, head=(3, -9), jaw=0), dict(lean=7, dx=-12, up=2, stride=7, tail=-7, ear=-2, head=(-4, 3), jaw=1.8),
         dict(lean=-7, dx=5, stride=-3, tail=8, ear=3, head=(3, 5), jaw=3), face=(-41, 21), rim="#ffc27a", wide=44, scale=.86, death="slump",
         limp=dict(lean=4, dx=0, up=0, stride=-6, tail=-3, ear=3, head=(-3, -14), jaw=1.6))

OX = ramp("#170f14", "#2e1f22", "#4c3430", "#70503e", "#9c7656")
MANE = ramp("#0f0a10", "#1e161c", "#34262a", "#4e3a38", "#70564a")
PALE = ramp("#4a3830", "#7c6250", "#ae9074", "#d4b996", "#f0dcbc")


def shag(c, pts, col, long=5, **k):
    """Hanks of long hair hanging from a line of (x, y, angle)."""
    for i, (x, y, d) in enumerate(pts):
        t = polar(x, y, d + (i % 3 - 1) * 9, long * (.8 + .4 * (i * 7 % 3) / 2))
        c.limb([(x, y, 2.1), t + (.5,)], col, edge=0, lift=-(i % 2), **k)


def wild_ox(c, j):
    c.shadow = (2, 31)
    b, s = j.b * .7, j.stride
    c.body(lean=j.lean, dx=j.dx, dy=j.up, pivot=(8, 6))
    t = j.tail + j.b * 1.6
    c.curve([(27, 34, 2), (31, 27, 1.5), (31 + t * .4, 18, 1.3), (32 + t, 13, 1.1)], OX, lift=-1)
    c.limb([(32 + t, 13.4, 1.8), (33 + t * 1.3, 7, 2.7), (33.4 + t * 1.5, 3.6, .8)], MANE, tex=.3, cell=2)
    hoofed(c, (20, 22), (24 + s * .4, 12.6), (21 + s, 0), (7, 3.6, 2.8), OX, PALE, lift=-1)
    hoofed(c, (-7, 23), (-6 - s * .4, 12.6), (-8 - s, 0), (6, 3.8, 2.8), OX, PALE, lift=-1)
    # all shoulder: the hump, falling away to a lean rump
    m = c.curve([(-13, 32 + b, 14), (-3, 33 + b, 14), (10, 29 + b, 11.4), (21, 28.6, 10.4)], OX, tex=.16, cell=2)
    patch(c, m, [(-20, 60), (-2, 46 + b), (12, 39.4 + b), (26, 38), (34, 34), (34, 44), (10, 60)], PALE)  # the pale stripe down its back
    c.carve([(17, 36), (21, 33), (22, 27)], 1)
    for x in (4, 8, 12):
        c.carve([(x, 32 + b), (x + 1, 27 + b), (x - .4, 21.6 + b)], 1)
    shag(c, [(x, 20 + b + abs(x) * .08, -92) for x in range(-14, 18, 4)], MANE, 4.4)
    # neck, all muscle, and the mane down it
    hx, hy, k = -29 + j.head[0], 34 + b + j.head[1], j.jaw
    c.limb([(-14, 34 + b, 12), (hx + 6, hy + 1, 7.4)], OX, edge=0, tex=.16, cell=2)
    up = j.wind * 2
    c.plate([(-1, 46 + b), (-5, 50.6 + b + up), (-8.4, 47.4 + b), (-12, 51 + b + up), (-15, 46.6 + b), (-18.6, 48.4 + b + up), (-20, 43 + b), (hx + 6, hy + 11.6), (hx + 1, hy + 8), (hx + 6, hy + 5), (-14, 40 + b)], MANE, bevel=1.6, tex=.34, cell=2)
    shag(c, [(-12, 22 + b, -100), (-15.6, 22 + b, -96), (-19, 24 + b, -98), (-22, 26 + b, -100), (hx + 5, hy - 5, -96)], MANE, 7)
    # far horn, head, near horn
    c.curve([(hx - 1, hy + 7, 2.6), (hx - 8, hy + 9.4, 2.3), (hx - 14, hy + 13.6, 1.7), (hx - 15.6, hy + 20, .6)], HORN, lift=-1)
    if k > .8:
        c.limb([(hx, hy - 5, 3.6), (hx - 8, hy - 9 - k, 2.6)], OX, lift=-1)
        c.plate([(hx - 1, hy - 4), (hx - 10, hy - 6), (hx - 10, hy - 7.4 - k), (hx - 2, hy - 7)], ramp("#2a0f18", "#4a1a26", "#702c38", "#9c4850", "#c87874"), bevel=1)
    c.limb([(hx + 2, hy + 2.6, 7.6), (hx - 5, hy - 3.4, 5.2)], OX, tex=.1)
    c.limb([(hx - 7, hy - 4.6, 5), (hx - 9.6, hy - 5.8, 4.4)], PALE)
    c.plate([(hx - 13.4, hy - 2.6), (hx - 9, hy - 1.4), (hx - 9.4, hy - 6), (hx - 13.4, hy - 6.6)], HOOF, bevel=1.2)
    c.dots([(hx - 12, hy - 4.6), (hx - 11, hy - 4.6)], "#0c070a")
    c.carve([(hx - 12.6, hy - 8), (hx - 7.4, hy - 8.8), (hx - 4, hy - 7.6)], 2)
    c.limb([(hx + 7, hy + 3.4, 2.2), (hx + 13, hy + 2.4, 2.2), (hx + 16, hy - .4 - j.ear, 1)], OX)
    shag(c, [(hx - 3, hy + 8, -112), (hx, hy + 8.6, -102), (hx + 3, hy + 9, -96), (hx + 6, hy + 8, -86)], MANE, 5.4)
    c.curve([(hx + 4, hy + 8, 3.1), (hx + 1, hy + 12.4, 2.8), (hx - 5, hy + 16, 2.3), (hx - 8.6, hy + 23, 1.4), (hx - 7.4, hy + 27, .5)], HORN)
    for x, y in ((2.6, 10.4), (.4, 12.8)):
        c.carve([(hx + x - 2, hy + y + 1.6), (hx + x + 1.6, hy + y - 1.4)], 1)
    c.dots([(hx - 3, hy + 1.6), (hx - 2, hy + 1.6), (hx - 1, hy + 1.6), (hx - 2, hy + .6)], "#ff7a2a", lit=True)
    c.dot(hx - 2, hy + 1.6, "#ffe2a0", lit=True)
    c.line([(hx - 5, hy + 3.6), (hx + .6, hy + 2.8)], "#120a0c")
    hoofed(c, (19, 24), (24.6 + s * .4, 13.4), (20 + s * .8, 0), (8.4, 4, 3.1), OX, PALE, tex=.1)
    hoofed(c, (-12, 25 + b), (-12 - s * .8, 13.4), (-15 - s * 1.4, 0), (8, 4.4, 3.1), OX, PALE, tex=.1)
    c.carve([(-6, 31 + b), (-5, 25 + b), (-7.4, 20 + b)], 1)
    for i in range(3):  # steam off its nose
        c.smoke(hx - 15 - i * 3.6 - j.wind * 4, hy - 7 - i * 1.4, 1.6 + i * .7, "#e8e0d8", (.12 + .3 * j.wind) * (1 - i * .25), front=True)
    if j.wind > .5:
        dust(c, -15, n=4, wide=9, size=3)
    if j.hit > .8:
        for r in (18, 23, 28):
            swoosh(c, (hx + 6, hy), r, 112, 206, "#fff0c0", width=2)
        dust(c, 10, n=6, wide=22, size=4)


Creature("wild_ox", wild_ox, dict(lean=0, dx=0, up=0, stride=0, tail=0, ear=0, head=(0, 0), jaw=0),
         dict(lean=5, dx=8, stride=-6, tail=8, ear=2, head=(3, -12), jaw=0), dict(lean=-3, dx=-15, up=3, stride=8, tail=-8, ear=-2, head=(-5, 5), jaw=2),
         dict(lean=-8, dx=6, stride=-3, tail=7, ear=3, head=(4, 5), jaw=3), face=(-44, 25), rim="#ffb466", wide=52, scale=.90, death="slump",
         limp=dict(lean=4, dx=0, up=0, stride=-7, tail=-3, ear=3, head=(-2, -16), jaw=1.6))

SNAKE = ramp("#1e1c1a", "#403a26", "#6e6432", "#a39246", "#d6c476")
DIAMOND = ramp("#120e14", "#241a20", "#3e2a2a", "#5c4034", "#7e5e46")
BELLY = ramp("#5a4a3c", "#92805e", "#c8b484", "#ebdcac", "#fff6d2")
GUM = ramp("#3a0f1c", "#6c1e2c", "#a83c44", "#d86c64", "#f8a894")


def along(pts, n=60):
    """Points and headings on a smooth line through (x, y): the curve Clay.curve draws, by its length."""
    P = [pts[0]] + list(pts) + [pts[-1]]
    fine = []
    for i in range(1, len(P) - 2):
        for s in range(24):
            t = s / 24
            fine.append(tuple(.5 * (2 * P[i][q] + (P[i + 1][q] - P[i - 1][q]) * t + (2 * P[i - 1][q] - 5 * P[i][q] + 4 * P[i + 1][q] - P[i + 2][q]) * t * t
                                    + (3 * P[i][q] - P[i - 1][q] - 3 * P[i + 1][q] + P[i + 2][q]) * t ** 3) for q in range(len(pts[0]))))
    fine.append(tuple(pts[-1]))
    return fine


def coil(c, pts, gap, first=0.0, back=1, belly=True, **k):
    """A length of snake through (x, y, radius) points, its diamonds along its back (back: which side of the way it goes)."""
    m = c.curve(pts, SNAKE, tex=.1, cell=2, **k)
    fine, run, nxt = along(pts), 0.0, first
    under = []
    for a, d in zip(fine, fine[1:]):
        w = math.degrees(math.atan2(d[1] - a[1], d[0] - a[0]))
        run += math.hypot(d[0] - a[0], d[1] - a[1])
        under.append(polar(a[0], a[1], w - 90 * back, a[2] * .62))
        if run >= nxt:
            nxt += gap
            r = a[2]
            patch(c, m, turn(polar(a[0], a[1], w + 90 * back, r * .42), w, [(-gap * .42, 0), (0, r * .62), (gap * .42, 0), (0, -r * .62)]), DIAMOND)
    if belly:
        edge = [polar(p[0], p[1], 0, 0) for p in under]
        far = []
        for a, d in zip(fine, fine[1:]):
            w = math.degrees(math.atan2(d[1] - a[1], d[0] - a[0]))
            far.append(polar(a[0], a[1], w - 90 * back, a[2] * 1.4))
        patch(c, m, edge + far[::-1], BELLY)
    return m


def barrow_viper(c, j):
    c.shadow = (4, 25)
    b = j.b * .6
    c.body(lean=j.lean * .3, dx=j.dx, pivot=(6, 0))
    # the tail, up and shaking behind the heap
    t = j.tail + (1.4 if j.frame % 2 else -1.4) * (.4 + j.wind)
    c.curve([(17, 7, 4), (26, 7.6, 3.2), (31, 13, 2.4), (30 + t, 20, 1.6), (31 + t * 1.6, 26, .7)], SNAKE)
    for y, x in ((13.4, 31), (17, 30.4), (20.6, 30.2), (23.6, 30.6)):
        c.carve([(x - 2 + t * (y - 12) / 9, y), (x + 2 + t * (y - 12) / 9, y + .6)], 2)
    # the heap: three rounds, the biggest at the bottom
    coil(c, [(-15, 8, 5), (-6, 12.6, 5.6), (6, 13.6, 5.8), (17, 11, 5.6), (22, 7, 5)], 8.4, 3, lift=-1, belly=False)
    coil(c, [(23, 8, 4.6), (18, 5.4, 5.6), (6, 4.8, 6), (-6, 4.8, 6), (-17, 6, 5.4), (-20, 9, 4.6)], 8.6, 2, back=-1)
    coil(c, [(-12, 14 + b * .4, 4.4), (-4, 18 + b * .4, 5), (6, 18.6 + b * .4, 5.2), (14, 16 + b * .4, 4.8), (17, 12.4 + b * .4, 4)], 8, 3, lift=-1, belly=False)
    coil(c, [(17, 14 + b * .4, 4), (11, 11.8 + b * .4, 5), (1, 11.6 + b * .4, 5.4), (-9, 12.6 + b * .4, 4.8), (-13, 15.6 + b * .4, 4)], 8, 2, back=-1)
    # the neck: an S out of the middle, the pale throat forward
    hx, hy, k = -13 + j.head[0], 45 + b + j.head[1], j.jaw
    mx, my = 9 + j.neck[0], 33 + b * .8 + j.neck[1]
    coil(c, [(3, 18 + b * .4, 5.4), (8.4, 24 + b * .5, 5.4), (mx, my, 5), ((mx + hx) / 2 + 2, (my + hy) / 2 + 3.4, 4.4), (hx + 4, hy, 4)], 7.4, 5, back=-1)
    # head: a wedge, wide at the jaw
    a = j.nod
    H = lambda pts: turn((hx, hy), a, pts)
    P1 = lambda u, v: H([(u, v)])[0]
    low = 12 + k * 9  # how far the lower jaw swings
    if k > .5:
        q = lambda u, v: turn(P1(1, -1), a + low, [(u, v)])[0]
        c.plate([P1(2, 1), P1(-9, -.4), q(-10, 0), q(-1, -1)], GUM, bevel=1.6)
        c.limb([P1(1.6, -1.6) + (2.9,), q(-6, -1) + (2,), q(-10.6, -.6) + (1.1,)], BELLY)
        c.limb([q(-9, .6) + (.7,), q(-9.4, 2.8) + (.35,)], BONE, edge=0)
        for u in (-8.8, -5.6):  # the fangs, and what drips from them
            c.limb([P1(u, .6) + (1,), P1(u + .4, -2.4) + (.8,), P1(u + 1.6, -6) + (.35,)], BONE, edge=0, lift=1)
        c.dot(*P1(-7.2, -6.8), "#c8ff5a", lit=True, over=False)
    else:
        c.limb([P1(1.4, -2.2) + (3.2,), P1(-9.4, -1.8) + (1.6,)], BELLY)
    m = c.limb([P1(2.4, .8) + (4.8,), P1(-3, 1.6) + (4,), P1(-10.4, .4) + (2.2,)], SNAKE)
    patch(c, m, H([(8, -1.4), (3, .4), (-3.6, 1.6), (-3, 3), (2.6, 3), (8, 3)]), DIAMOND)
    patch(c, m, H([(6, 6), (-2, 8), (-7, 6), (-4, 4.4), (2, 4)]), DIAMOND)
    c.plate(H([(-5, 4.6), (-2.6, 6.6), (.8, 5), (-1, 3.8)]), SNAKE, bevel=.8, lift=1)  # a scowling brow
    c.dots([P1(-3.4, 3), P1(-2.4, 3), P1(-3.4, 2), P1(-2.4, 2), P1(-4.4, 2.6)], "#ffc23a", lit=True)
    c.dots([P1(-3, 3), P1(-3, 2)], "#1a0c08")
    c.dot(*P1(-10.6, 1.4), "#120a10")
    if k <= .5 and j.frame % 8 in (1, 2, 3):  # the tongue, tasting the air
        n = 6 if j.frame % 8 == 2 else 4
        c.line([P1(-12, -.6), P1(-12 - n, -1.4)], "#d8364a", over=False)
        c.dots([P1(-13.6 - n, -.4), P1(-13.6 - n, -2.6)], "#d8364a", over=False)
    if j.hit > .8:
        for r in (15, 19, 23):
            swoosh(c, (hx + 8, hy + 1), r, 150, 206, "#eaffc0", width=2)
        for i in range(7):
            c.spark(hx - 14 - (i * 5) % 11, hy - 4 - (i * 7) % 12, "#c8ff5a", .9)
    if j.wind > .6:
        for i in range(4):
            c.spark(30 + (i * 5) % 7 - 3, 22 + i * 3, "#fff0c0", .8)


Creature("barrow_viper", barrow_viper, dict(lean=0, dx=0, tail=0, neck=(0, 0), head=(0, 0), nod=6, jaw=0),
         dict(dx=3, tail=1, neck=(4, 3), head=(11, 5), nod=-14, jaw=2.6), dict(dx=-9, tail=-3, neck=(-9, -6), head=(-22, -17), nod=8, jaw=4),
         dict(dx=4, tail=3, neck=(5, -2), head=(8, 2), nod=-22, jaw=3), face=(-29, 28), rim="#b8e0a0", wide=44, scale=.98, death="slump",
         limp=dict(dx=0, tail=-4, neck=(-8, -13), head=(-16, -36), nod=4, jaw=1.4))

SNOW = ramp("#3e4c70", "#7f95b8", "#b9cbdf", "#e4eef6", "#ffffff")
GREY = ramp("#222840", "#3a4664", "#5c6c8a", "#8496b2", "#b2c4d8")


def paw(c, x, y, col, **k):
    c.limb([(x + .6, y + 2.2, 2.4), (x - 3.6, y + 1.9, 2)], col, **k)
    c.carve([(x - 3.4, y + 2.6), (x - 3.6, y + .8)], 1)
    for i in (0, 1):
        c.limb([(x - 5 + i * 1.8, y + 1.2, .6), (x - 6.4 + i * 1.8, y + .5, .4)], HOOF, edge=0)


def snow_wolf(c, j):
    c.shadow = (4, 27)
    b, s = j.b * .7, j.stride
    c.body(lean=j.lean, dx=j.dx, dy=j.up, pivot=(6, 8))
    # a brush of a tail
    t = j.tail + j.b * 1.8
    c.curve([(20, 28, 3), (27, 25 + t * .3, 5), (34, 24 + t * .8, 5.4), (41, 27 + t * 1.2, 3), (45, 31 + t * 1.4, .8)], SNOW, tex=.3, cell=2)
    c.curve([(34, 27 + t * .8, 2.6), (40, 29 + t * 1.1, 2.2), (45, 31 + t * 1.4, .8)], GREY, tex=.3, cell=2, edge=0)
    # far legs
    c.limb([(17, 23, 6), (22 + s * .5, 13.4, 3.2), (17 + s, 8, 2.2), (18 + s, 2.6, 2.1)], GREY)
    paw(c, 18 + s, 0, GREY)
    c.limb([(-8, 24, 5.4), (-7 - s * .5, 13, 3.2), (-9 - s, 7, 2.3), (-8.6 - s, 2.6, 2.2)], GREY)
    paw(c, -8.6 - s, 0, GREY)
    # body: deep in the chest, thick in the coat
    m = c.curve([(-11, 28 + b, 10), (-1, 28 + b, 9.4), (9, 28 + b, 8), (18, 27, 8)], SNOW, tex=.2, cell=2)
    patch(c, m, [(-26, 44), (-12, 33 + b), (-4, 34.4 + b), (6, 31.6 + b), (16, 32.4), (30, 27), (32, 46)], GREY)
    shag(c, [(x, 21.6 + b + max(0, x) * .12, -96) for x in range(-9, 17, 4)], SNOW, 4)
    # hackles
    up = j.wind * 2.6
    ruff = [(-18, 33), (-18, 40 + up * .6), (-14, 38.4), (-12, 43 + up), (-8.6, 38.6), (-5.6, 41.8 + up), (-3, 37), (.4, 39.8 + up * .8), (2.6, 35.4),
            (6.4, 37.6 + up * .6), (8.6, 34.4), (12.6, 36 + up * .4), (14, 32), (8, 31), (2, 32), (-4, 32.6), (-10, 32), (-14, 30)]
    c.plate([(x, y + b) for x, y in ruff], GREY, bevel=1.6, tex=.34, cell=2)
    # head low, in a white mane
    hx, hy, k = -25 + j.head[0], 32 + b + j.head[1], j.jaw
    c.limb([(-12, 30 + b, 9.4), (hx + 5, hy - .4, 6.6)], SNOW, tex=.2, cell=2)
    shag(c, [(-9, 22 + b, -112), (-13, 21.4 + b, -106), (-16.6, 22.6 + b, -110), (hx + 7, hy - 7, -112), (hx + 3.6, hy - 5.6, -118)], SNOW, 6.4)
    c.plate([(hx + 1, hy + 3), (hx + 5.4, hy + 13), (hx + 8.6, hy + 2)], GREY, bevel=1, lift=-1)
    c.limb([(hx + 1, hy - 3, 2.9), (hx - 5, hy - 4.4 - k, 1.9), (hx - 9.4, hy - 3.8 - k * 1.5, 1.2)], SNOW, lift=-1)
    if k > 1:
        c.plate([(hx, hy - 1), (hx - 9.6, hy - 1), (hx - 9.6, hy - 3 - k * 1.2), (hx - 2, hy - 3.4 - k * .4)], GUM, bevel=1.2)
        for x in (-8.8, -6.4, -4.2):
            c.limb([(hx + x, hy - 3.8 - k * 1.3 - x * .06, .6), (hx + x, hy - 1.8 - k, .4)], BONE, edge=0, lift=1)
    m = c.ball(hx + .4, hy + .4, 6.8, 6.2, SNOW, tex=.12, cell=2)
    patch(c, m, [(hx - 6, hy + 2.6), (hx - 1, hy + 2.6), (hx + 3, hy + 1), (hx + 9, hy + 2), (hx + 6, hy + 10), (hx - 5, hy + 9)], GREY)
    c.limb([(hx - 2, hy, 4.2), (hx - 7.4, hy - .8, 3.2), (hx - 10.8, hy - 1.2, 2.3)], SNOW, edge=0)
    c.line([(hx - 5, hy + 2.8), (hx - 9.4, hy + 1.6)], GREY[2])
    c.line([(hx - 11, hy - 3.4), (hx - 5.6, hy - 4), (hx - 1.6, hy - 2.6)], "#2a2032")
    for x, l in ((-9.8, 2.6), (-7.2, 1.4), (-4.8, 1.4)):
        c.limb([(hx + x, hy - 3, .7), (hx + x - .1, hy - 3 - l, .35)], BONE, edge=0, lift=1)
    c.dots([(hx - 13, hy + .2), (hx - 12, hy + .2), (hx - 11, hy + .4), (hx - 13, hy - .8), (hx - 12, hy - .8)], "#141020")
    c.carve([(hx - 8.4, hy + .8), (hx - 6, hy + .2)], 1)
    c.line([(hx - 6.4, hy + 3.4), (hx - 1.2, hy + 3.8)], "#1c2238")
    c.dots([(hx - 5, hy + 2), (hx - 4, hy + 2), (hx - 3, hy + 2.6), (hx - 2, hy + 2.6)], "#5ad8ff", lit=True)
    c.dot(hx - 4, hy + 2, "#f0ffff", lit=True)
    c.plate([(hx - .4, hy + 4), (hx + 2, hy + 15), (hx + 4.4, hy + 11.4), (hx + 6.4, hy + 3)], GREY, bevel=1.2)
    c.plate([(hx + 1.6, hy + 5.4), (hx + 2.6, hy + 11.4), (hx + 4.4, hy + 5)], SNOW, bevel=0, edge=0, lift=-1)
    # near legs
    c.limb([(18, 25, 7.6), (24 + s * .4, 13.4, 4), (16.6 + s * .8, 8, 2.6), (17 + s * .8, 2.8, 2.4)], SNOW, tex=.18, cell=2)
    paw(c, 17 + s * .8, 0, SNOW)
    c.limb([(-10, 25 + b, 6.6), (-7 - s * .7, 14, 4), (-10.6 - s * 1.4, 7.4, 2.7), (-10.4 - s * 1.4, 2.8, 2.5)], SNOW, tex=.18, cell=2)
    paw(c, -10.4 - s * 1.4, 0, SNOW)
    c.carve([(-8, 30 + b), (-4, 26 + b), (-4, 20 + b)], 1)
    c.carve([(12.6, 29), (11.4, 24), (14, 19)], 1)
    for i in range(5):  # snow blowing past, and its breath
        x, y = 40 - ((i * 23 + j.t * 90) % 92), 8 + (i * 17) % 46
        c.spark(x, y, "#eaf6ff", .8)
    for i in range(3):
        c.smoke(hx - 17 - i * 3.6, hy - 3 + i * 1.2, 1.5 + i * .8, "#eaf6ff", (.16 + .1 * j.wind) * (1 - i * .25), front=True)
    if j.hit > .8:
        for r in (20, 24, 28):
            swoosh(c, (-18, 28), r, 135, 212, "#dff6ff", width=2)
        dust(c, -26, n=5, wide=16, size=3.4, col="#e8f8ff", a=.6)


Creature("snow_wolf", snow_wolf, dict(lean=0, dx=0, up=0, stride=0, tail=0, head=(0, 0), jaw=0),
         dict(lean=-9, dx=6, stride=-4, tail=5, head=(4, -7), jaw=1.6), dict(lean=13, dx=-9, up=6, stride=8, tail=-7, head=(-4, 2), jaw=4.6),
         dict(lean=-12, dx=4, stride=-3, tail=6, head=(4, 4), jaw=3.4), face=(-41, 16), rim="#9adcff", wide=48, scale=.96, death="slump",
         limp=dict(lean=5, dx=0, up=0, stride=-7, tail=-10, head=(-3, -14), jaw=2))
