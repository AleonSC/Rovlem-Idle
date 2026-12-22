"""Construction in the strip over the list (WorkScene.cs strip mode; mockups/construction-strip): one builder's yard in the open air
for every recipe, your own house going up behind it at the skill backdrop's stages (living_construction.STAGES; Core Home.BuildStages),
on thief_strip.py's kit (its Scene, lamps, windows, smoke and light), 960x72 drawn at 3x. "farmstrip_yard<k>" is stage k. What's made
there is build_bench.py. Only the columns NEAR differ from stage to stage: the pictures either side are shared by all eight.
Only + - * / sqrt floor on numpy arrays, python's math for the rest, so the art check matches on any CPU."""
import functools
import math
import random

import numpy as np
from PIL import Image

from . import farm_strip as fs
from . import thief_strip as ts
from .chore_poses import shade
from .construction import WOODS
from .core import hexc
from .farm_chores import _boxes
from .living_construction import STAGES

W, CX, G, TAU = ts.W, ts.W // 2, ts.G, math.tau
HX = CX + 50  # the house's left wall: a phone sees its first third over the pile
NEAR = (CX + 14, CX + 256)  # the columns a stage changes: the house, the plank carried to it, the camp that becomes a well
PLASTER, TIMBER, STONE, TILE = (232, 218, 184), (108, 70, 40), (142, 136, 126), (184, 80, 52)
ROPE, PALE = (214, 200, 164), (214, 172, 112)


def wave(t, ph=0, k=1):
    return math.sin(TAU * (t * k + ph))


def rgb(h):
    return tuple(hexc(h)[:3])


def builder(s, x, base, c, arm=None, hat=(226, 178, 66), way=1, step=0):
    """Someone at work further off: 13 px tall, a hard straw hat, a hand where arm says."""
    d, x = s.d, round(x)
    for q, k in ((x, step % 2), (x + 3, 0 if step % 2 else step and 1)):
        d.line((q, base - 3 - k, q, base - k), fill=(62, 46, 42))
    d.rectangle((x - 1, base - 9, x + 4, base - 4), fill=c)
    d.line((x + 4, base - 9, x + 4, base - 4), fill=shade(c, .7))
    d.rectangle((x, base - 13, x + 3, base - 10), fill=(232, 184, 144))
    d.point((x + (3 if way > 0 else 0), base - 12), fill=(40, 28, 26))
    d.rectangle((x, base - 14, x + 3, base - 13), fill=hat)
    d.line((x - 1, base - 12.6, x + 4, base - 12.6), fill=shade(hat, .82))
    if arm:
        d.rectangle((arm[0], arm[1], arm[0] + 1, arm[1] + 1), fill=(240, 196, 158))


# ---------------------------------------------------------------- the house, by stage

def house(s, r, k):
    d, t, x, g = s.d, s.t, HX, G
    x1, top, ridge = x + 44, G - 15, G - 26
    mid = (x + x1) // 2
    if k == 0:  # the Abandoned Shack: charred posts, a stub of wall, the roof fallen in
        d.rectangle((x - 2, g - 2, x1 + 2, g), fill=(112, 106, 98))
        for q, h in ((x, 17), (x + 12, 8), (x + 28, 12), (x1, 20)):
            s.box(q - 1, g - h, q + 1, g - 2, (70, 50, 38))
        d.polygon([(x + 2, g - 3), (x + 2, g - 12), (x + 6, g - 10), (x + 9, g - 12), (x + 11, g - 8), (x + 11, g - 3)], fill=(196, 178, 144))
        d.line((x + 2, g - 12, x + 2, g - 3), fill=(226, 210, 176))
        d.line((x - 5, g - 1, x + 24, g - 14), fill=(96, 64, 42), width=2)
        d.line((x + 20, g - 1, x1 + 6, g - 8), fill=(84, 54, 38), width=2)
        d.polygon([(x1 - 15, g - 3), (x1 - 1, g - 17), (x1 + 4, g - 14), (x1 - 9, g - 3)], fill=(140, 64, 46))
        d.line((x1 - 14, g - 4, x1 - 1, g - 17), fill=(176, 92, 66))
        for i in range(26):
            q = r.randint(x - 6, x1 + 8)
            d.line((q, g, q + r.randint(-1, 1), g - r.randint(2, 6)), fill=r.choice([(94, 146, 66), (118, 168, 74), (150, 144, 132)]))
        return
    d.rectangle((x - 2, g - 3, x1 + 2, g), fill=STONE)  # the footing
    d.line((x - 2, g - 3, x1 + 2, g - 3), fill=shade(STONE, 1.25))
    for q in range(x + 2, x1 + 2, 6):
        d.line((q, g - 2, q, g), fill=shade(STONE, .76))
    if k == 1:  # stakes and string, the first course of stone
        for q in (x - 6, mid, x1 + 6):
            d.line((q, g, q, g - 9), fill=(150, 108, 66))
        y = g - 7 + .5 * wave(t, 0, 2)
        d.line((x - 6, g - 7, mid, y, x1 + 6, g - 7), fill=(240, 230, 204))
        for i in range(4):
            s.box(x + 2 + i * 7, g - 6, x + 7 + i * 7, g - 4, shade(STONE, r.uniform(.94, 1.12)))
        builder(s, x + 33, g - 3, (86, 112, 158), (x + 31, g - 6 - (wave(t, 0, 4) > 0) * 2), way=-1)
        return
    if k >= 3:
        wt = top if k >= 4 else g - 8
        d.rectangle((x, wt, x1, g - 4), fill=PLASTER)
        d.rectangle((x1 - 7, wt, x1, g - 4), fill=shade(PLASTER, .84))
    for q in range(x, x1 + 1, 11):  # posts, rails and braces
        d.line((q, top, q, g - 4), fill=TIMBER, width=2)
    d.rectangle((x - 1, top - 1, x1 + 1, top), fill=TIMBER)
    d.line((x, g - 9, x1, g - 9), fill=TIMBER)
    for i in range(4):
        a = x + i * 11
        d.line((a + 1, g - 4, a + 10, g - 9) if i % 2 else (a + 1, top + 1, a + 10, g - 10), fill=TIMBER)
    if k in (2, 3, 4):
        c = (170, 122, 78)
        if k == 4:  # rafters, a few boards on already
            for i in range(0, 25, 4):
                y = top - 1 - i * 11 / 24
                d.line((x - 3 + i, y, x - 3 + i, top - 1), fill=shade(c, .84))
                d.line((x1 + 3 - i, y, x1 + 3 - i, top - 1), fill=shade(c, .84))
            d.line((x - 3, top - 1, mid, ridge), fill=c, width=2)
            d.line((x1 + 3, top - 1, mid, ridge), fill=c, width=2)
            d.polygon([(x - 3, top - 1), (x + 8, top - 6), (x + 8, top - 1)], fill=TILE)
        sx = x - 14  # the scaffold, and a builder on it hammering
        for q in (sx, sx + 11):
            d.line((q, g, q, 27), fill=(176, 130, 80))
        for y in (g - 9, g - 17):
            d.rectangle((sx - 2, y, sx + 13, y + 1), fill=(222, 182, 124))
            d.line((sx, y + 8, sx + 11, y + 1), fill=(150, 106, 64))
        up = (t * 8) % 1 < .5
        builder(s, sx + 5, g - 17, (184, 78, 58), (sx + 11, g - 27 if up else g - 24))
        d.line((sx + 12, g - 28 if up else g - 24, sx + 14, g - 29 if up else g - 24), fill=(120, 122, 134), width=2)
        if not up:
            s.glow.append(("p", (sx + 15, g - 26), (255, 240, 200), True))
        hx = x1 + 18  # the hoist, swinging a beam
        d.line((hx, g, hx, 21), fill=(150, 106, 64), width=2)
        d.line((hx, 21, hx - 13, 24), fill=(150, 106, 64), width=2)
        d.line((hx, 22, hx + 9, g), fill=ROPE)
        a = .16 * wave(t)
        ex, ey = hx - 12 + 10 * math.sin(a), 24 + 10 * math.cos(a)
        d.line((hx - 12, 24, ex, ey), fill=ROPE)
        d.line((ex - 7, ey + 1 + a * 6, ex + 7, ey + 1 - a * 6), fill=PALE, width=2)
        return
    # the cottage: tiles, chimney, door and lit windows
    s.box(x1 - 12, G - 29, x1 - 8, top - 3, (150, 112, 96))
    s.box(x1 - 13, G - 30, x1 - 7, G - 29, (124, 90, 80))
    s.smoke += [(x1 - 10, G - 31), (-60, -60), (-60, -60)]
    for y in range(ridge, top + 1):
        q = (y - ridge) / (top - ridge) * 26
        c = shade(TILE, .84 if (y - ridge) % 3 == 2 else 1.08)
        d.line((mid - q, y, mid + q, y), fill=c)
        d.line((mid + q * .55, y, mid + q, y), fill=shade(c, .82))
    d.line((mid - 26, top + 1, mid + 26, top + 1), fill=shade(TILE, .56))
    for q in (x + 4, x + 32):
        for y in (top + 3,):
            s.win(q, y, 6, 5, always=k == 7, frame=TIMBER)
            d.rectangle((q - 3, y, q - 2, y + 4), fill=(92, 128, 74)), d.rectangle((q + 7, y, q + 8, y + 4), fill=(92, 128, 74))
    d.rectangle((mid - 4, g - 12, mid + 4, g - 1), fill=TIMBER)
    d.rectangle((mid - 3, g - 11, mid + 3, g - 1), fill=(136, 78, 46))
    d.line((mid, g - 11, mid, g - 1), fill=(108, 60, 38))
    d.point((mid + 2, g - 6), fill=(246, 206, 96))
    s.lamp(x + 7, top + 5, 18), s.lamp(x + 35, top + 5, 18)
    for i in range(9):  # flowers under the windows
        q = x + 1 + i * 2 + (24 if i > 4 else 0)
        d.line((q, g, q, g - 3), fill=(88, 140, 62))
        d.point((q, g - 4), fill=[(232, 98, 112), (250, 214, 84), (246, 244, 236), (198, 130, 226)][i % 4])
    if k >= 6:  # the wing, a fence and a well
        a, b, y = x1 + 2, x1 + 24, G - 11
        d.rectangle((a, g - 3, b, g), fill=STONE), d.rectangle((a, y, b, g - 4), fill=shade(PLASTER, .95))
        for q in (a, a + 11, b):
            d.line((q, y, q, g - 4), fill=TIMBER)
        d.polygon([(a - 1, y), (a - 1, y - 8), (b + 3, y)], fill=TILE)
        d.line((a - 1, y - 8, b + 3, y), fill=shade(TILE, 1.25)), d.line((a - 1, y, b + 3, y), fill=shade(TILE, .56))
        s.win(a + 4, y + 2, 5, 4, always=k == 7, frame=TIMBER), s.win(a + 14, y + 2, 5, 4, always=k == 7, frame=TIMBER)
        s.lamp(a + 11, y + 4, 18)
        for q in range(b + 6, b + 34, 5):
            s.box(q, g - 7, q + 1, g, (222, 206, 176))
        d.line((b + 5, g - 5, b + 33, g - 5), fill=(238, 224, 196))
    if k == 7:  # the manor's tower and its flag
        a, b, y = x - 14, x - 3, G - 20
        s.box(a, y, b, g, (206, 196, 172))
        for q in range(y + 4, g, 5):
            d.line((a + 1, q, b - 1, q), fill=(182, 170, 144))
        for i in range(8):
            d.line((a + 5.5 - i * .95, y - 8 + i, a + 5.5 + i * .95, y - 8 + i), fill=(98, 116, 158))
            d.line((a + 6, y - 8 + i, a + 5.5 + i * .95, y - 8 + i), fill=(76, 92, 134))
        d.line((a - 2, y, b + 2, y), fill=(58, 70, 106))
        d.line((a + 5, y - 11, a + 5, y - 8), fill=(96, 74, 54))
        s.flag(a + 6, y - 11, (212, 62, 58), 9, 4, (246, 206, 96))
        s.win(a + 4, y + 4, 4, 5, always=True, frame=(150, 138, 116)), s.win(a + 4, y + 12, 4, 5, always=True, frame=(150, 138, 116))
        s.lamp(a + 6, y + 8, 22, always=True)


# ---------------------------------------------------------------- the yard

def lumber(s, x, woods, rows=4, w=34):
    """A rack of sawn boards, a wood a row."""
    d = s.d
    for q in (x - 2, x + w + 1):
        s.box(q, G - rows * 5 - 4, q + 1, G + 1, (112, 76, 48))
    for j, wd in enumerate(woods[:rows]):
        face, bark = rgb(WOODS[wd][1]), rgb(WOODS[wd][0])
        y = G - 1 - j * 5
        for i in range(2):
            a = x + (i * 3 + j) % 4
            d.rectangle((a, y - 1 - i * 2, x + w - 1 - (i + j) % 3, y - i * 2), fill=face)
            d.line((a, y - 1 - i * 2, x + w - 1 - (i + j) % 3, y - 1 - i * 2), fill=shade(face, 1.2))
            d.point((x + w - 1 - (i + j) % 3, y - i * 2), fill=bark)
        d.line((x - 1, y + 1, x + w, y + 1), fill=(84, 56, 38))


def kiln(s, x):
    """The brick kiln: a beehive with the fire in its mouth, bricks cooling beside it."""
    d, c = s.d, (182, 98, 72)
    d.pieslice((x - 17, G - 25, x + 17, G + 16), 180, 360, fill=c)
    d.rectangle((x - 17, G - 5, x + 17, G), fill=c)
    d.pieslice((x + 2, G - 25, x + 17, G + 16), 270, 360, fill=shade(c, .86)), d.rectangle((x + 10, G - 5, x + 17, G), fill=shade(c, .86))
    for j, y in enumerate(range(G - 21, G, 4)):
        h = 17 * math.sqrt(1 - (max(0, G - 4.5 - y) / 20.5) ** 2)
        d.line((x - h, y, x + h, y), fill=shade(c, .72))
        for q in range(int(x - h) + 3 + j % 2 * 4, int(x + h), 8):
            d.line((q, y - 3, q, y), fill=shade(c, .72)), d.point((q + 2, y - 2), fill=shade(c, 1.28))
    s.box(x - 4, G - 31, x + 4, G - 24, shade(c, .92)), s.box(x - 5, G - 32, x + 5, G - 31, shade(c, .7))
    s.smoke += [(x, G - 33), (-60, -60), (-60, -60)]
    d.pieslice((x - 8, G - 13, x + 8, G + 11), 180, 360, fill=(74, 40, 34)), d.pieslice((x - 6, G - 11, x + 6, G + 9), 180, 360, fill=(44, 24, 24)), d.rectangle((x - 6, G - 2, x + 6, G), fill=(44, 24, 24))
    for q in (-4, -1, 2, 4):
        s.flame(x + q, G, 3 + abs(q) % 2)
    s.lamp(x, G - 5, 34, ts.FIRE, 1.05, True)


def bricks(s, x, n=4, w=4):
    for j in range(n):
        for i in range(w - j % 2):
            s.box(x + i * 6 + j % 2 * 3, G - 2 - j * 4, x + i * 6 + j % 2 * 3 + 4, G - j * 4, shade((186, 88, 64), .9 + (i * 3 + j) % 4 * .07))


def sawyers(s, x):
    """Two builders at a long saw through a great log on trestles."""
    d, t = s.d, s.t
    k = round(2.4 * wave(t, 0, 4))
    builder(s, x + 8 + (k > 0), G + 1, (92, 128, 92), way=1)  # behind the log, heads and hands over it
    builder(s, x + 29 + (k > 0), G + 1, (86, 112, 158), None, (150, 104, 66), way=-1)
    for q in (x + 5, x + 35):
        d.line((q - 3, G + 1, q + 2, G - 5), fill=(126, 86, 52), width=2), d.line((q + 3, G + 1, q - 2, G - 5), fill=(150, 104, 62), width=2)
    d.rectangle((x, G - 9, x + 40, G - 4), fill=(134, 90, 56)), d.line((x, G - 9, x + 40, G - 9), fill=(170, 120, 76)), d.line((x, G - 4, x + 40, G - 4), fill=(96, 62, 42))
    d.ellipse((x - 2, G - 9, x + 2, G - 4), fill=PALE), d.point((x, G - 7), fill=(158, 112, 66))
    d.line((x + 13 + k, G - 11, x + 28 + k, G - 11), fill=(214, 222, 234)), d.line((x + 14 + k, G - 10, x + 27 + k, G - 10), fill=(152, 160, 176))
    for q in (x + 12 + k, x + 28 + k):
        d.rectangle((q, G - 13, q + 1, G - 11), fill=(240, 196, 158))
    d.line((x + 20, G - 9, x + 20, G - 7), fill=(66, 42, 32))
    for i in range(4):
        p = (t * 4 + i / 4) % 1
        d.point((x + 20 + (i - 1.5) * p * 3, G - 4 + p * 5), fill=(246, 222, 166))
    d.polygon([(x + 14, G + 1), (x + 20, G - 2), (x + 26, G + 1)], fill=(238, 208, 148))


def tent(s, x):
    d, c = s.d, (232, 214, 172)
    sway = round(.6 * wave(s.t))
    d.polygon([(x - 15, G), (x, G - 19), (x + 15, G)], fill=c), d.polygon([(x, G - 19), (x + 15, G), (x + 5, G)], fill=shade(c, .8))
    d.line((x - 15, G, x, G - 19), fill=shade(c, 1.12)), d.polygon([(x - 4 + sway, G), (x, G - 12), (x + 4, G)], fill=(92, 68, 54))
    d.line((x, G - 21, x, G - 18), fill=(112, 76, 48))


def fire(s, x):
    for a, b in ((-4, 3), (4, -3)):
        s.d.line((x + a, G + 1, x + b, G - 2), fill=(104, 70, 46), width=2)
    s.flame(x, G - 1, 5), s.flame(x - 2, G - 1, 3)
    s.lamp(x, G - 4, 26, ts.FIRE, 1.0, True)
    s.smoke += [(x, G - 9), (-60, -60), (-60, -60)]


def stones(s, x):
    """A cart of cut stone."""
    d = s.d
    for i in range(7):
        s.box(x + 1 + i % 4 * 6 + i // 4 * 3, G - 14 - i // 4 * 4, x + 6 + i % 4 * 6 + i // 4 * 3, G - 11 - i // 4 * 4, shade((166, 160, 150), .9 + i * 5 % 4 * .06))
    s.box(x - 1, G - 10, x + 27, G - 7, (146, 100, 60)), d.line((x + 27, G - 9, x + 36, G - 4), fill=(146, 100, 60), width=2)
    for q in (x + 6, x + 20):
        d.ellipse((q - 5, G - 8, q + 5, G + 2), outline=(86, 58, 40), width=2)
        d.line((q - 3, G - 3, q + 3, G - 3), fill=(120, 82, 52)), d.line((q, G - 6, q, G), fill=(120, 82, 52))


def badger(s, x):
    """Mortar the Badger, digging a cellar nobody asked for."""
    d, t = s.d, s.t
    k, y = wave(t, 0, 4), G + 6
    d.ellipse((x - 14, y - 4, x - 2, y + 2), fill=(146, 106, 68)), d.line((x - 11, y - 4, x - 6, y - 4), fill=(182, 138, 92))
    d.ellipse((x + 9, y - 1, x + 21, y + 2), fill=(66, 44, 36))
    b = y - 6 + (k > 0)
    d.rectangle((x, b, x + 11, y - 1), fill=(120, 118, 124)), d.line((x + 1, b - 1, x + 9, b - 1), fill=(164, 162, 168)), d.line((x, y - 1, x + 11, y - 1), fill=(66, 62, 70))
    d.rectangle((x - 2, b + 1, x - 1, b + 2), fill=(142, 140, 146))
    d.rectangle((x + 11, b, x + 16, b + 4), fill=(242, 238, 230)), d.line((x + 11, b + 1, x + 16, b + 2), fill=(44, 40, 48)), d.point((x + 17, b + 3), fill=(40, 34, 38))
    d.point((x + 14, b + 1), fill=(255, 255, 255))
    d.rectangle((x + 12 + (k > 0), y - 1, x + 14 + (k > 0), y), fill=(52, 48, 56)), d.rectangle((x + 1, y, x + 3, y), fill=(52, 48, 56))
    for i in range(6):
        p = (t * 4 + i / 6) % 1
        d.point((x + 10 - p * (15 + i * 2), y - 2 - 14 * p * (1 - p) * (.6 + i % 3 * .3)), fill=(168, 124, 80) if i % 2 else (124, 86, 56))


def yard(s, r, k):
    d, t = s.d, s.t
    r, own = random.Random("yard"), random.Random("house")  # not the place's: every stage has the same yard
    ts.hills(s, 27, (138, 168, 158), 4, 74), ts.hills(s, 34, (142, 172, 92), 3, 52, 2)
    for i in range(44):  # the wood at the field's end, thinner over the yard
        x = i * 22 + r.randint(-8, 8)
        h, c = r.randint(9, 15), r.choice([(84, 128, 74), (100, 146, 80), (74, 114, 76)])
        if abs(x - HX - 22) < 44 and k:
            continue
        sw = round(.6 * wave(t, x / 200))
        d.line((x, 44 - h // 2, x, 46), fill=(98, 70, 50))
        d.ellipse((x - 6 + sw, 42 - h, x + 6 + sw, 48 - h // 2), fill=c), d.ellipse((x - 5 + sw, 42 - h, x + 2 + sw, 45 - h // 2), fill=shade(c, 1.2))
    d.rectangle((0, 46, W, G), fill=(126, 164, 80)), d.line((0, 46, W, 46), fill=(154, 190, 96))
    s.ground((172, 134, 88), (150, 114, 74), "earth", r)
    for x in range(0, W, 3):  # grass along the yard's back edge
        d.line((x, G + r.randint(0, 2), x + r.randint(-1, 1) + round(wave(t, x / 90) * .6), G - r.randint(1, 4)), fill=r.choice([(112, 156, 70), (136, 180, 84), (96, 138, 62)]))
    for _ in range(420):  # shavings and sawdust trodden in
        x = r.randrange(W)
        d.line((x, G + r.randint(3, 21), x + r.randint(0, 2), G + r.randint(3, 21)), fill=(204, 166, 112)) if r.random() < .06 else d.point((x, G + r.randint(3, 21)), fill=r.choice([(222, 188, 134), (198, 158, 106), (138, 102, 66)]))
    # left of you
    lumber(s, 20, ("maple", "oak", "normal", "willow")), stones(s, 76), tent(s, 142), bricks(s, 172)
    lumber(s, 214, ("oak", "yew", "willow"), 3), s.post(262, 26)
    kiln(s, CX - 180), bricks(s, CX - 156, 3, 4)
    sawyers(s, CX - 122), s.post(CX - 74, 24)
    lumber(s, CX - 64, ("oak", "willow", "yew", "ironwood", "elderwood"), 5, 26)
    # right of you: the house, the camp, the stone
    house(s, own, k)
    s.post(CX + 23, 24)
    q = CX + 142
    if k < 6:
        tent(s, q + 38), fire(s, q + 62)
        stones(s, q + 80)
    else:  # a well where the camp was
        x = q + 46
        for a in (x - 8, x + 7):
            s.box(a, G - 18, a + 1, G, (128, 86, 52))
        s.roof(x - 8, x + 8, G - 18, 6, TILE), s.box(x - 9, G - 7, x + 9, G + 1, (170, 164, 154))
        d.line((x, G - 17, x, G - 11 + round(wave(t))), fill=ROPE), s.box(x - 2, G - 11 + round(wave(t)), x + 2, G - 8, (150, 104, 62))
        stones(s, q + 80)
    s.smoke += [(-60, -60)] * (9 - len(s.smoke))  # its place in the list times a kiln's smoke: the same at every stage
    s.post(CX + 268, 26), lumber(s, CX + 284, ("maple", "elderwood", "oak", "normal")), kiln(s, CX + 352), bricks(s, CX + 378)
    tent(s, CX + 432), lumber(s, CX + 456, ("yew", "oak"), 2, 20)
    if k < 5:  # a plank carried across, there and back
        u = (t * 2) % 1
        a, way = (u * 2, 1) if t < .5 else (1 - (t * 2 - 1), -1)
        a = t * 2 if t < .5 else 2 - t * 2
        x = CX + 112 + a * 60
        builder(s, x, G + 2, (196, 128, 70), (x + 1, G - 9), step=int(t * 24) % 4 + 1, way=way)
        d.line((x - 9, G - 10, x + 12, G - 12), fill=PALE, width=2), d.line((x - 9, G - 11, x + 12, G - 13), fill=shade(PALE, 1.2))
    else:  # butterflies over the garden
        for j in range(3):
            a = TAU * (t + j / 3)
            x, y = HX + 14 + j * 12 + 9 * math.cos(a), G - 9 + 4 * math.sin(a * 2)
            d.point([(x - 1, y - (wave(t, 0, 8) > 0)), (x + 1, y - (wave(t, 0, 8) > 0))], fill=((250, 210, 96), (244, 156, 206), (240, 240, 250))[j])
    badger(s, q + (14 if k >= 6 else 0))
    for j in range(4):  # birds
        x, y = (t + j * .27) % 1 * W, 20 + j * 4 % 7 + wave(t, j * .3, 2)
        f = int(t * 24 + j) % 2
        d.line((x - 2, y - f, x, y, x + 2, y - f), fill=(70, 74, 92))
    for i in range(34):  # fireflies, only after dark
        u = t + i * .37
        if math.sin(TAU * u * 2) > .2:
            s.glow.append(("p", (i * 29 % W + 3 * math.sin(TAU * u), 38 + i * 7 % 14 + 2 * math.cos(TAU * u)), (222, 255, 130), False))


PLACES = ["yard%d" % k for k in range(len(STAGES))]
ts.MORE.update((place, functools.partial(yard, k=k)) for k, place in enumerate(PLACES))


def fx(ids):
    """Spec name -> its BackdropFx loops, as thief_strip.fx(), for these stages (backdrops.py draws one per job)."""
    out = {}
    pic = lambda a: Image.fromarray(a.copy(), "RGBA")
    for place in ids:
        for look in fs.LOOKS:
            fr = np.stack([ts.frame(place, look, i / ts.FRAMES) for i in range(ts.FRAMES)])
            loops = []
            for name, x0, x1 in (("farmstrip_yard_%s_l" % look, 0, NEAR[0]), ("farmstrip_yard_%s_r" % look, NEAR[1], W), ("farmstrip_%s_%s" % (place, look), NEAR[0], NEAR[1])):
                part = fr[:, :, x0:x1]
                still, moving = part[0].copy(), []
                for i, (a, b, c, d) in enumerate(_boxes((part != part[0]).any(axis=(0, 3)))):
                    moving.append(("%s_%d" % (name, i), x0 + a, b, ts.FPS, [pic(f[b:d, a:c]) for f in part]))
                    still[b:d, a:c] = 0  # only the loops draw where it moves
                loops += [(name, x0, 0, ts.FPS, [pic(still)])] + moving
            out["farmstrip_%s_living_%s" % (place, look)] = {"scene_w": W, "scene_h": ts.H, "loops": loops}
    return out
