"""The far end: elder drake, rift stalker, astral titan; and the quests' own: the Drowned Lamplighter, Grubb, the Hollow
Star, the Titan at the Threshold."""
import math

from beasts1 import GOB, goblin_head
from beasts2 import BEAK, HEN, RED
from kit import Creature, lerp, polar, ramp
from parts import *

DRAKE = ramp("#2a0f1c", "#5c1a24", "#9c2c2a", "#d2543a", "#ff9a5e")
DBELLY = ramp("#5a2e18", "#a0622a", "#dca044", "#f8d070", "#fff4bc")
DWING = ramp("#24101e", "#4a1a2a", "#7c2c30", "#b04a38", "#e88a4c")
HORN = ramp("#2a1e22", "#54403c", "#8a7058", "#c4aa80", "#f4e4bc")


def flame(c, x, y, deg, long, wide, t, cols=("#7a1c12", "#d8401a", "#ff8a1e", "#ffd24a", "#fff8d0")):
    """A roaring cone of fire."""
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    for i in range(int(long * 1.2)):
        u = i / (long * 1.2)
        half = wide * (.12 + u ** .8) * (1 - max(0, u - .82) * 3.4)
        for k in range(-int(half) - 1, int(half) + 2):
            wob = math.sin(u * 13 - t * 20 + k * .5) * 1.4 + math.sin(u * 29 + k * 1.3 + t * 9) * .9
            v = abs(k + wob) / max(1, half)
            if v > 1:
                continue
            heat = (1 - v) * 1.15 + (1 - u) * .75 - .25
            col = cols[max(0, min(4, int(heat * 3.6)))]
            d = u * long
            c.spark(x + ca * d - sa * k, y + sa * d + ca * k, col, .94 if heat > .3 else .7)
    for i in range(16):
        u = .5 + (i * 7 % 11) / 16
        k = ((i * 13) % 17 - 8) / 8 * wide * 1.3
        c.spark(x + ca * u * long - sa * k, y + sa * u * long + ca * k, cols[3 - i % 2])


def elder_drake(c, j):
    c.shadow = (12, 44)
    b = j.b * .8
    f = j.flap + j.b * 4
    c.body(lean=j.lean, dx=j.dx, pivot=(20, 0))
    wing(c, (6, 42 + b), 82 + f * .4, 66 + f, [(30 + f, 25), (4 + f, 29), (-22 + f, 27), (-48 + f, 22)], (20, 34), DRAKE, DWING, l1=14, l2=15, r=2.8, far=True)
    t = j.tail + b
    tail = [(30, 26, 9), (43, 15, 7), (55, 8 + t * .2, 5), (66, 11 + t * .6, 3.4), (70, 21 + t, 2.2)]
    c.curve(tail, DRAKE, tex=.14)
    spikes(c, [(33, 33.4), (40, 27.4), (46, 20.6), (52, 15.4), (58, 12.6 + t * .3), (64, 14.4 + t * .6)], HORN, 5.4)
    c.plate([(68, 20 + t), (65, 27 + t), (71, 36 + t), (75, 27 + t), (72.4, 20 + t)], HORN, bevel=1.4)
    # far legs
    for hx0, hy0, fx in ((29, 24, 34), (-2, 27, -4)):
        c.limb([(hx0, hy0, 8), (hx0 + 4, 13, 5), (fx + 1, 6, 3.4), (fx, 3, 3)], DRAKE, lift=-1, tex=.1)
        talon(c, fx, 0, DRAKE, long=6, claw=HORN, lift=-1)
    # the great body
    c.ball(17, 30 + b, 22, 15, DRAKE, deg=-10, tex=.16)
    c.curve([(-7, 34 + b, 9), (3, 22 + b, 9), (18, 17 + b, 7), (32, 19, 5)], DBELLY, edge=0)
    for x0, y0, x1, y1 in ((-15, 36, -1, 39), (-13, 31, 2, 33), (-9, 25.6, 5, 28), (-4, 20.6, 8, 24), (3, 16, 12, 21), (11, 12, 18, 19), (20, 12, 25, 19)):
        c.carve([(x0, y0 + b), (x1, y1 + b)], 1)
    # neck
    hx, hy = -32 + j.head[0], 57 + b + j.head[1]
    mx, my = -17 + j.head[0] * .5, 50 + b + j.head[1] * .5
    c.curve([(2, 38 + b, 12), (-9, 43 + b, 9), (mx, my, 7), (hx + 6, hy, 6)], DRAKE, tex=.14)
    c.curve([(-8, 34 + b, 6), (-16.6, 40 + b, 4.8), (mx - 6, my - 4, 3.8), (hx + 1, hy - 4, 2.6)], DBELLY, edge=0)
    for q in range(6):
        u = q / 6
        x, y = lerp(-14, mx - 7, u), lerp(37, my - 3, u) + b * (1 - u)
        c.carve([(x - 4, y + .6), (x + 3, y + 2.6)], 1)
    spikes(c, [(30, 37), (24, 42 + b), (17, 45.4 + b), (9, 48.6 + b), (1, 51 + b), (-6, 54 + b), (mx + 3, my + 8), (hx + 10, hy + 6.4)][::-1], HORN, 6.4, 2)
    scales(c, [(8, 34), (13, 37), (18, 34), (23, 37), (28, 33), (12, 30), (20, 29), (27, 27), (16, 25), (33, 30), (-3, 44), (3, 41), (-10, 47)])
    # head
    k = j.jaw
    for d, l, o in ((24, 17, 2.4), (6, 14, 0), (-14, 9, -2)):
        c.curve([(hx + 3, hy + 2 + o * .6, 2.6), polar(hx + 3, hy + 2 + o, d - 8, l * .55) + (2,), polar(hx + 3, hy + 3 + o, d + 9, l) + (.6,)], HORN)
    c.limb([(hx + 1, hy - 4, 3.4), (hx - 9, hy - 6 - k, 2.6), (hx - 16, hy - 5.6 - k * 1.6, 1.5)], DRAKE, lift=-1)
    c.plate([(hx - 13, hy - 7 - k * 1.4), (hx - 15.4, hy - 12 - k * 1.4), (hx - 10, hy - 8 - k)], HORN, bevel=.7)
    if k > 1:
        c.plate([(hx, hy - 1), (hx - 15, hy - 2), (hx - 15, hy - 4 - k * 1.1), (hx - 2, hy - 4 - k * .4)], ramp("#7a1c12", "#d8401a", "#ff8a1e", "#ffd24a", "#fff8d0"), bevel=1.6, lift=1)
        for x in (-15, -11.6, -8):
            c.limb([(hx + x, hy - 5.4 - k * 1.3 - x * .06, .7), (hx + x - .2, hy - 3 - k, .5)], BONE, edge=0)
    c.ball(hx + .6, hy, 8, 6.8, DRAKE, tex=.1)
    c.limb([(hx - 1, hy + .6, 5), (hx - 10, hy - .8, 3.9), (hx - 17, hy - 2, 2.8)], DRAKE, edge=0, tex=.1)
    c.limb([(hx - 17.4, hy + 1, 1.3), (hx - 16, hy + 4.4, .6)], HORN)
    c.limb([(hx - 8, hy + 4, 1.3), (hx - 1, hy + 5.6, 1.9), (hx + 4, hy + 6, 1.2)], DRAKE, lift=1, edge=1)
    for x in (-16.8, -13.6, -10.4, -7.2, -4.2):
        c.limb([(hx + x, hy - 4 + abs(x) * .02, .8), (hx + x, hy - 6.4 - (int(x) % 2) * .6, .4)], BONE, edge=0)
    c.dots([(hx - 17, hy - .8), (hx - 16, hy - .8)], "#1a0a10")
    c.line([(hx + 1.6, hy + 4), (hx - 1, hy - 3.6)], "#ffb48a")  # the dragonslayer's one hit
    c.ball(hx - 4.4, hy + 1.8, 2.6, 1.8, ramp("#2a0a14"), edge=0)
    c.dots([(hx - 6, hy + 1.4), (hx - 5, hy + 1.4), (hx - 4, hy + 1.4), (hx - 3, hy + 1.4), (hx - 5, hy + 2.4), (hx - 4, hy + 2.4), (hx - 3, hy + 2.4)], "#ffd83a", lit=True)
    c.dots([(hx - 4, hy + 1.4), (hx - 4, hy + 2.4)], "#5a1408")
    if k > 1:
        c.shine(hx - 13, hy - 7, 10, "#ff9a2c", .4)
    # near legs, wing
    c.limb([(27, 26, 11), (31, 14, 6.4), (25, 7, 4), (27, 3.4, 3.4)], DRAKE, tex=.14)
    talon(c, 27, 0, DRAKE, long=7, claw=HORN)
    c.limb([(-3, 31 + b, 8.6), (-1, 17, 5.6), (-9 - j.step, 7, 3.8), (-8 - j.step, 3.4, 3.4)], DRAKE, tex=.14)
    talon(c, -8 - j.step, 0, DRAKE, long=7, claw=HORN)
    scales(c, [(24, 30), (30, 27), (26, 23), (31, 21), (-5, 32), (0, 29), (-3, 25)])
    wing(c, (12, 42 + b), 52 + f * .4, 40 + f, [(16 + f, 32), (-9 + f, 38), (-34 + f, 34), (-62 + f, 28)], (28, 34), DRAKE, DWING, l1=15, l2=17, r=3.2)
    if j.clip == "idle":  # smoke from the nostrils
        for i in range(4):
            u = (j.t + i / 4) % 1
            c.smoke(hx - 19 - u * 7, hy + u * 15, 1.6 + u * 2.6, "#6a5a5c", .5 * (1 - u), front=True)
    if j.wind:
        c.shine(-11, 38 + b, 15 * j.wind, "#ff7a1c", .5)
    if j.hit > .35:
        x, y = c.at((hx - 15, hy - 5 - k * .6))
        flame(c, x, y, 188 + j.lean * .3, 64 if j.hit < 1 else 112, 8 if j.hit < 1 else 14, j.t)


Creature("elder_drake", "Elder Drake", elder_drake, dict(lean=0, dx=0, step=0, flap=0, tail=0, head=(0, 0), jaw=0),
         dict(lean=-7, dx=4, flap=20, tail=6, head=(12, 6), jaw=1.4), dict(lean=5, dx=-4, step=3, flap=-16, tail=12, head=(-1, -16), jaw=5.4),
         dict(lean=-6, dx=5, flap=12, tail=-3, head=(9, 3), jaw=4), face=(-52, 41), rim="#ff8a3c", wide=66, scale=.80, death="slump",
         limp=dict(lean=2, dx=0, flap=-44, tail=4, head=(-4, -24), jaw=2))

VOID = ramp("#0b0a1c", "#1a1636", "#2f2658", "#4e3d8c", "#8a72d0")
RIFT = ramp("#1c5a8a", "#2ea4c4", "#6af0e4", "#c0fff4", "#ffffff")
VIO = ramp("#2c1260", "#5a26a8", "#8c4ae0", "#bc86ff", "#ecd6ff")


def rift_stalker(c, j):
    c.shadow = (4, 32)
    b = j.b * .6
    c.body(lean=j.lean, dx=j.dx, dy=j.up, pivot=(6, 10))
    s = j.stride
    # tail
    t = j.tail + j.b * 2
    tail = [(27, 28, 4), (39, 26, 3), (50, 33 + t * .5, 2.2), (55, 44 + t, 1.5), (50, 52 + t, 1)]
    c.curve(tail, VOID)
    crystal(c, 50, 50 + t, 125, 10, 2.4, RIFT, lit=True)
    # far legs
    c.limb([(23, 26, 6), (28 + s * .6, 16, 3.4), (24 + s, 8, 2.2), (26 + s, 2.4, 2)], VOID, lift=-1)
    talon(c, 26 + s, 0, VOID, long=5, claw=RIFT, lift=-1)
    c.limb([(-10, 28, 5), (-9 - s * .5, 17, 3.2), (-14 - s, 9, 2.2), (-12 - s, 2.4, 2)], VOID, lift=-1)
    talon(c, -12 - s, 0, VOID, long=5, claw=RIFT, lift=-1)
    # a long body, deep in the chest
    c.curve([(-14, 31 + b, 10), (-2, 30 + b, 9), (12, 31 + b, 7), (24, 30, 8)], VOID, tex=.12)
    for x in (-9, -4, 1, 6):
        c.carve([(x, 34 + b), (x + 2, 28 + b), (x + 1, 24 + b)], 1)
    c.curve([(-12, 36 + b, 2.4), (0, 36.6 + b, 2), (12, 36.4 + b, 1.8), (24, 36, 1.8)], VIO, edge=0, lift=-1)
    # the rift along its spine
    for x, y, d, l, w in ((24, 35, 60, 7, 1.8), (17, 36, 66, 10, 2.2), (9, 36.4, 74, 13, 2.6), (0, 37, 82, 16, 3), (-8, 38.6, 90, 13, 2.6), (-14, 40, 100, 9, 2)):
        crystal(c, x, y + b, d, l + j.wind * 4, w, RIFT, lit=True)
    c.shine(0, 41 + b, 16, "#2a90d8", .4)
    c.line([(-6, 30 + b), (-2, 27 + b), (2, 31 + b), (7, 27 + b), (10, 30 + b)], "#8c4ae0", lit=True)
    # head: long jaws, too many eyes
    hx, hy = -29 + j.head[0], 37 + b + j.head[1]
    c.limb([(-15, 34 + b, 7.6), (hx + 4, hy, 5.4)], VOID)
    k = j.jaw
    for d, l in ((62, 14), (36, 12)):
        c.plate([(hx + 1, hy + 3), polar(hx + 2, hy + 3, d, l), (hx + 7, hy + 1)], VOID, bevel=1.2)
        c.line([(hx + 3.4, hy + 3.4), polar(hx + 2.4, hy + 3, d, l - 3)], "#8c4ae0")
    c.limb([(hx + 1, hy - 3, 2.8), (hx - 8, hy - 5 - k, 2), (hx - 14, hy - 4 - k * 1.7, .9)], VOID)
    if k > 1:
        c.plate([(hx, hy - 1), (hx - 13, hy - 1.6), (hx - 13, hy - 3 - k * 1.2), (hx - 2, hy - 3 - k * .4)], VIO, bevel=1.4)
        for x in (-13, -10.4, -7.8, -5.2):
            c.limb([(hx + x, hy - 4.2 - k * 1.4 - x * .08, .6), (hx + x - .3, hy - 2 - k, .4)], RIFT, edge=0, lift=1)
    c.ball(hx + .6, hy, 6, 5.4, VOID)
    c.limb([(hx - 1, hy + .4, 4.2), (hx - 9, hy - 1, 3), (hx - 15, hy - 2, 1.7)], VOID, edge=0)
    for x in (-14.4, -12, -9.4, -7, -4.6):
        c.limb([(hx + x, hy - 3.4, .6), (hx + x - .2, hy - 6, .4)], RIFT, edge=0, lift=1)
    for x, y, n in ((-2.6, 2, 3), (-6.4, .8, 2), (-9.2, 0, 2)):
        c.dots([(hx + x - 1, hy + y), (hx + x + n, hy + y + .8)], "#0b0a1c")
        for i in range(n):
            c.dot(hx + x + i, hy + y + (i > 1), "#d8fff8" if n > 2 and i == 1 else "#8ffff0", lit=True)
    # near legs
    c.limb([(25, 27, 8), (31 + s * .4, 15, 4.4), (22 + s * .8, 8, 2.8), (24 + s * .8, 2.6, 2.4)], VOID, tex=.1)
    talon(c, 24 + s * .8, 0, VOID, long=6, claw=RIFT)
    c.limb([(-13, 29 + b, 7), (-7 - s * .7, 16, 4), (-14 - s * 1.5, 8, 2.7), (-13 - s * 1.5, 2.6, 2.3)], VOID, tex=.1)
    talon(c, -13 - s * 1.5, 0, VOID, long=6, claw=RIFT)
    c.line([(26, 28), (30, 22), (27, 16)], "#8c4ae0", lit=True)
    c.line([(-14, 28 + b), (-10, 22), (-12, 17)], "#8c4ae0", lit=True)
    for i in range(16):  # its edges come loose
        u = (i * .137 + j.t) % 1
        c.spark(30 + (i * 13) % 24 * (.4 + u) - 6, 12 + (i * 17) % 28 + u * 9, ("#8c4ae0", "#6af0e4", "#bc86ff")[i % 3], .9 * (1 - u * .7))
    if j.hit > .8:
        for r in (24, 29, 34):
            swoosh(c, (-20, 30), r, 130, 215, "#8ffff0", width=2)


Creature("rift_stalker", "Rift Stalker", rift_stalker, dict(lean=0, dx=0, up=0, stride=0, tail=0, head=(0, 0), jaw=0),
         dict(lean=-9, dx=6, stride=-4, tail=6, head=(5, -5), jaw=1.6), dict(lean=13, dx=-9, up=5, stride=8, tail=-8, head=(-5, 1), jaw=4.6),
         dict(lean=-12, dx=5, stride=-3, tail=8, head=(5, 4), jaw=4), face=(-47, 23), rim="#a45cff", rim_amount=.7, wide=54, death="fade")

STAR = ramp("#0f1230", "#1e2654", "#354084", "#5a6cba", "#a2b8f0")
SUN = ramp("#b04a1c", "#f0902c", "#ffc84e", "#ffeaa0", "#fffdf0")


def stars(c, pts, b=0.0, t=0.0):
    for i, (x, y) in enumerate(pts):
        tw = math.sin(t * math.tau + i * 2.1)
        c.dot(x, y + b, "#fff6d0" if tw > -.2 else "#8a9ae0", lit=tw > .75)


def starfist(c, s, ang, col, heart, far=False, l1=16, l2=15):
    e, h = reach(s[0], s[1], ang[0], l1, ang[1], l2)
    k = dict(lift=-1) if far else {}
    for q in (lerp2(s, e, .62), e, lerp2(e, h, .16)):  # light in the gaps
        c.ball(q[0], q[1], 2, col=heart, edge=0)
    block(c, lerp2(s, e, .16), lerp2(s, e, .74), 5, 4.6, col, tex=.14, **k)
    block(c, lerp2(e, h, .12), lerp2(e, h, .8), 5, 7.4, col, tex=.14, **k)
    q = polar(h[0], h[1], ang[1], 5)
    block(c, h, q, 7.6, 6.6, col, tex=.14, seed=2, **k)
    for v in (-3.4, 0, 3.4):
        c.carve(turn(q, ang[1], [(-1, v), (4, v)]), 1)
    c.line(turn(lerp2(e, h, .2), ang[1], [(0, 1), (4, 3), (7, 0)]), "#8fa6ff")
    return h


def lerp2(a, b, t):
    return lerp(a[0], b[0], t), lerp(a[1], b[1], t)


def titan(c, j, col, heart, gate):
    """gate: the Titan at the Threshold (cracked, horned, its heart gone violet, the tear behind it)."""
    c.shadow = (3, 29)
    b = j.b * .8
    if gate:  # the tear in the sky it fills
        for i in range(34):
            y = i * 2.4
            w = 23 * math.sin((i + 3) / 38 * math.pi) ** .6 + math.sin(i * 1.9 + j.t * 6) * 2.6
            c.smoke(8 + math.sin(i * .5) * 3, y, w, "#1a0e40", .34)
            c.smoke(8 + math.sin(i * .5) * 3, y, w * .72, "#4a28a0", .22)
        for i in range(30):
            u = (i * .211 + j.t) % 1
            c.spark(8 + math.cos(i * 2.4) * 30 * (1 - u * .4), 4 + (i * 23) % 72 + u * 6, ("#6af0e4", "#bc86ff")[i % 2], .9 * (1 - u * .6), front=False)
    c.body(lean=j.lean, dx=j.dx, pivot=(3, 0))
    if not gate:  # a ring of light behind the shoulders
        for i in range(300):
            a = i / 300 * math.tau
            r = 25
            x, y = c.at((3 + math.cos(a) * r, 50 + b + math.sin(a) * r))
            c.spark(x, y, ("#ffd66a", "#fff0b4")[int(i / 15 + j.t * 4) % 2], .85, front=False)
            if i % 25 < 2:
                for q in range(1, 5 - i % 25 * 2):
                    c.spark(*c.at((3 + math.cos(a) * (r + q), 50 + b + math.sin(a) * (r + q))), "#fff8d8", .9, front=False)
    far = starfist(c, (-15, 51 + b), j.far, col, heart, far=False)
    # legs in pieces
    for x, k in ((11, dict(lift=-1)), (-7 - j.step, {})):
        c.ball(x * .85, 15, 2.4, col=heart, edge=0)
        block(c, (x * .8, 26), (x * .9, 17), 6.4, 5.4, col, tex=.14, **k)
        c.plate([(x - 9, 0), (x - 7, 9), (x - 4, 13.4), (x + 4, 13.4), (x + 6.6, 7), (x + 6.4, 0)], col, bevel=2.8, tex=.14, **k)
        c.carve([(x - 6, 4.6), (x + 1, 5.4), (x + 5, 3)], 1)
    c.limb([(-3, 28 + b * .5, 4), (4, 36 + b, 4)], heart, edge=0)
    c.plate([(-10, 24), (-13, 31 + b * .5), (15, 31 + b * .5), (13, 23), (6, 20), (1, 17), (-5, 20)], col, bevel=2.6, tex=.14)
    c.plate([(-9, 33 + b), (-7, 38 + b), (12, 38 + b), (13, 33 + b)], col, bevel=1.8, tex=.14, seed=3)
    # chest
    c.plate([(-14, 40 + b), (-20, 50 + b), (-15, 59 + b), (-4, 61 + b), (12, 61 + b), (21, 57 + b), (24, 48 + b), (16, 39 + b), (2, 36.4 + b)], col, bevel=5, tex=.14)
    c.carve([(-15, 56 + b), (-5, 52 + b), (-2, 44 + b), (-8, 40 + b)], 1)
    c.carve([(18, 55 + b), (8, 52 + b), (3, 44 + b), (9, 39.6 + b)], 1)
    stars(c, [(-12, 55), (-16, 50), (-9, 46), (10, 57), (17, 53), (13, 46), (6, 41), (-3, 58), (19, 47), (-11, 43), (8, 34.6), (-4, 35), (-7, 27), (9, 28), (2, 24)], b, j.t)
    hy0 = 48 + b
    r = 5.4 + j.b * .4 + j.wind * 1.6
    c.ball(.6, hy0, r + 2.2, col=ramp("#0a0a20", "#10122c", "#161a3a", "#1e2450", "#2a3268"), edge=1)
    c.ball(.6, hy0, r, col=heart, lift=1)
    c.dots([(x + .6, hy0 + y) for x in (-1, 0, 1) for y in (-1, 0, 1)], heart[4], lit=True)
    for a in range(0, 360, 45):
        p = polar(.6, hy0, a + j.t * 45, r + 1.6 + (a % 90 == 0) * 2)
        c.dot(p[0], p[1], heart[3], lit=True)
    glow = "#7a3ad8" if gate else "#c8702a"
    c.shine(.6, hy0, 17, glow, .5 + .3 * j.wind)
    if gate:
        for g in ([(-17, 57), (-12, 51), (-14, 46), (-9, 41)], [(16, 58), (12, 52), (16, 47), (12, 41)], [(-9, 30), (-4, 26), (-6, 21)], [(8, 37), (5, 33), (9, 29), (7, 23)]):
            c.line([(x, y + b) for x, y in g], "#6af0e4", lit=True)
    # shoulders like moons
    for x, y, r2 in ((-18, 57, 8), (22, 56, 9)):
        c.ball(x, y + b, r2, r2 * .92, col, tex=.2)
        c.ball(x + 2, y + 1 + b, 1.8, 1.6, col, lift=-1, edge=0)
        c.ball(x - 3, y - 2.6 + b, 1.4, 1.2, col, lift=-1, edge=0)
        if gate:
            crystal(c, x - 2, y + 5 + b, 96, 14, 2.6, RIFT, lit=True)
            crystal(c, x + 3, y + 5 + b, 74, 10, 2.2, RIFT, lit=True)
    # head
    hx, hy = -4 + j.head[0], 67 + b + j.head[1]
    c.ball(-1, 61.6 + b, 3, col=heart, edge=0)
    c.plate([(hx - 6, hy - 5), (hx - 7.6, hy + 2), (hx - 4, hy + 6), (hx + 4, hy + 6), (hx + 7, hy + 2), (hx + 5.4, hy - 5), (hx - 1, hy - 7)], col, bevel=2.4)
    v = "#d6a8ff" if gate else "#8ffff0"
    c.line([(hx - 7, hy + .4), (hx + 3, hy + .6)], "#0a0c20")
    c.line([(hx - 6, hy - .4), (hx + 2, hy - .2)], v, lit=True)
    c.dots([(hx - 5, hy - .4), (hx - .6, hy - .2)], "#ffffff", lit=True)
    c.carve([(hx - 5, hy - 3), (hx + 1, hy - 3)], 1)
    if gate:
        for s, d in ((-1, 128), (1, 52)):
            c.curve([(hx + s * 5, hy + 4, 2.4), polar(hx + s * 6, hy + 4, d - s * 30, 7) + (2,), polar(hx + s * 6, hy + 4, d + s * 8, 14) + (.7,)], col, lift=1)
    else:
        for x, l, o in ((-5, 6, -16), (-1.6, 9, -6), (2, 9, 6), (5.4, 6, 16)):
            crystal(c, hx + x, hy + 5, 90 - o, l, 1.7, RIFT if gate else SUN, lit=True)
    starfist(c, (21, 50 + b), j.arm, col, heart)
    if j.hit > .8:
        x, y = far[0] - 7, far[1] - 4
        x, y = c.at((x, y))
        for i in range(-26, 27):  # the blow bursts like a star
            for q in range(-26, 27):
                d = math.hypot(i, q)
                m = min(abs(i), abs(q)) * 5.2 + max(abs(i), abs(q)) if d < 26 else 99  # four long points
                n = abs(abs(i) - abs(q)) * 3.4 + d * 1.5  # four short ones between
                s = min(m, n, d * 2.6)
                if s < 24:
                    c.spark(x + i, y + q, heart[4] if s < 14 else heart[3] if s < 19 else heart[2], .95)
        for i in range(20):
            p = polar(x, y, i * 47, 14 + (i * 7) % 13)
            c.spark(p[0], p[1], heart[3])


TKEYS = (dict(lean=0, dx=0, step=0, head=(0, 0), far=(-116, -100), arm=(-64, -88)),
         dict(lean=-8, dx=4, head=(1.6, 0), far=(70, 120), arm=(-40, -110)), dict(lean=13, dx=-7, step=6, head=(-2, -2), far=(182, 190), arm=(-40, -20)),
         dict(lean=-9, dx=4, head=(2, 1), far=(-150, 170), arm=(-30, -10)))
Creature("astral_titan", "Astral Titan", lambda c, j: titan(c, j, STAR, SUN, False), *TKEYS, face=(-19, 50), rim="#b48cff", rim_amount=.6, wide=56, scale=.79, death="crumble")
GATE = ramp("#140f2c", "#282050", "#43357a", "#6e58aa", "#b8a0e4")
Creature("threshold_titan", "Titan at the Threshold", lambda c, j: titan(c, j, GATE, VIO, True), *TKEYS, face=(-19, 50), rim="#6af0e4", rim_amount=.6, wide=56, scale=.77, death="crumble")

COAT = ramp("#0f1e24", "#1e383c", "#335654", "#557c70", "#8fb09a")
WEED = ramp("#14281c", "#284a26", "#4a7434", "#7ea24a", "#c0d27c")
DEAD = ramp("#2a4644", "#56807a", "#8cb8a6", "#c0e0c4", "#eefce6")
WISP = ramp("#1c7a3c", "#46c84a", "#a0f45c", "#e2ffa0", "#ffffff")


def drowned_lamplighter(c, j):
    c.shadow = (2, 16)
    b = j.b * .6
    c.body(lean=j.lean, dx=j.dx, pivot=(0, 0))
    w = lambda i, a=1.2: math.sin(j.t * math.tau + i * 1.6) * a
    leg(c, (3, 12), (6, 0), (3.6, 3, 2.6), COAT, LEATHER, lift=-1)
    leg(c, (-2, 12), (-4 - j.step, 0), (3.8, 3, 2.7), COAT, LEATHER)
    c.plate([(-6, 32 + b), (6, 33 + b), (10, 24), (14 + w(0), 8), (11, 10), (9 + w(1), 4), (5, 9), (1, 5 + w(2)), (-3, 9.6), (-7, 6), (-9 + w(3), 10), (-8, 22)], COAT, bevel=3, tex=.2)
    c.plate([(-6, 32 + b), (0, 32 + b), (1, 12), (-3, 9.6), (-7, 6), (-9, 10), (-8, 22)], COAT, bevel=2, lift=1, tex=.2)
    for y in (27, 23, 19):
        c.dots([(-2.6, y + b), (-1.6, y + b)], "#d9b45a")
    c.limb([(-8, 17, 1.3), (9.4, 17.6, 1.3)], LEATHER)
    for x, y, l in ((-7, 30, 14), (4, 31, 18), (8, 28, 13), (-3, 17, 9)):  # weed hung on him
        c.curve([(x, y + b, 1.3), (x + 1 + w(x), y - l * .5, 1.2), (x - .6 + w(x + 1), y - l, .7)], WEED)
    c.ball(6, 30 + b, 2.6, 2.2, ramp("#c8b8a8"))  # a barnacle or two
    c.dot(5.6, 30.4 + b, "#4a3c3c")
    e, h = reach(4, 30 + b, j.far[0], 8, j.far[1], 8)
    # the pole and its lantern
    s = (-3, 28 + b)
    e, h = reach(s[0], s[1], j.arm[0], 8, j.arm[1], 8)
    a = j.arm[2]
    pole = turn(h, a, [(-27, 0), (0, 0), (24, 0), (30, 3), (31, 8)])
    c.limb([p + (1.3,) for p in pole], WOOD, tex=.2, cell=2)
    c.limb([pole[2] + (1.6,), pole[3] + (1.5,), pole[4] + (1.3,)], RUST)
    top = pole[4]
    lx, ly = top[0] + j.swing + w(5, .9), top[1] - 5
    c.line([top, (lx, ly + 2)], "#aab6bc", over=False)
    lamp(c, lx, ly - 5, w(7, .8))
    # head
    hx, hy = -2 + j.head[0], 38 + b + j.head[1]
    for x in (-5, -2, 1, 4):  # wet hair
        c.curve([(hx + x + 2, hy + 1, 1.6), (hx + x + 2.6, hy - 5, 1.3), (hx + x + 2 + w(x), hy - 10, .7)], WEED, lift=-1)
    c.ball(hx, hy - .4, 5.8, 6.2, DEAD)
    c.limb([(hx - 4.4, hy, 1.4), (hx - 6.6, hy - 2, 1.4)], DEAD)
    for ex in (-4, -.2):
        c.ball(hx + ex, hy + .6, 1.6, 1.5, ramp("#10201e"), edge=0)
        c.dot(hx + ex - .3, hy + .4, "#c8ff7a", lit=True)
    c.ball(hx - 3, hy - 4 - j.jaw * .3, 1.6, .9 + j.jaw * .6, ramp("#10201e"), edge=0)
    c.curve([(hx - 5, hy - 3.6, 1.1), (hx - 5.6, hy - 8, 1.1), (hx - 4.4 + w(8), hy - 12, .6)], WEED)
    c.curve([(hx - 1, hy - 5, 1.2), (hx - .6, hy - 9, 1.1), (hx - 1.6 + w(9), hy - 13, .6)], WEED)
    # the tall wet hat
    c.plate([(hx - 10.6, hy + 2.6), (hx - 9, hy + 5), (hx + 9, hy + 6), (hx + 11.4, hy + 2), (hx + 5, hy + 3.4), (hx - 4, hy + 3.2)], COAT, bevel=1.2)
    c.plate([(hx - 6, hy + 4.4), (hx - 5, hy + 12), (hx - 1, hy + 17.4), (hx + 4, hy + 18.6), (hx + 9.6 + w(4, .6), hy + 15), (hx + 5.6, hy + 13.4), (hx + 6.4, hy + 5)], COAT, bevel=2.4, tex=.2)
    c.limb([(hx - 5.8, hy + 6, 1.2), (hx + 6.2, hy + 6.6, 1.2)], RUST)
    c.dots([(hx - 1, hy + 6), (hx, hy + 6), (hx - 1, hy + 7), (hx, hy + 7)], "#ecc256")
    c.shine(lx, ly - 5, 34, "#a0f45c", .42)
    arm(c, s, j.arm[:2], 8, 8, (3.4, 3, 2.8), COAT, DEAD, 2.3)
    e, h = reach(5, 30 + b, j.far[0], 8, j.far[1], 8)
    c.limb([(5, 30 + b, 3.4), e + (3,), h + (3.2,)], COAT)
    claw(c, h, j.far[1])
    for i in range(6):  # he never stops dripping
        u = (j.t + i * .17) % 1
        c.spark(-9 + i * 4.4, 12 * (1 - u) + 1, "#a8dcd8", .8)
    if j.hit > .8:
        for i in range(44):
            u = i / 44
            p = polar(-6, 30, lerp(100, 192, u), 34 + math.sin(i * 1.7) * 3)
            q = c.at(p)
            for r in range(int(1 + u * 5)):
                c.spark(q[0] + (i * 5 + r * 3) % 5 - 2, q[1] + r, ("#46c84a", "#a0f45c", "#e2ffa0")[min(2, int(u * 3))], .4 + .6 * u)


def claw(c, h, deg):
    c.ball(h[0], h[1], 2.1, col=DEAD)
    for o in (-22, 0, 22):
        c.limb([h + (1,), polar(h[0], h[1], deg + o, 4.6) + (.6,)], DEAD)


def lamp(c, x, y, f):
    c.plate([(x - 3.6, y - 5), (x - 4.4, y + 3.6), (x + 4.4, y + 3.6), (x + 3.6, y - 5)], ramp("#123420", "#1c5a30", "#2c8a3e", "#58c052", "#a8f07c"), bevel=1)
    for q in range(-3, 4):  # the flame
        l = 5 - abs(q) * 1.5 + f * (q % 2)
        for r in range(int(max(0, l))):
            c.dot(x + q * .8, y - 4 + r * 1.2, "#ffffff" if abs(q) < 1 and r < 3 else "#e2ffa0" if abs(q) < 2 else "#a0f45c", lit=True)
    c.limb([(x - 4.6, y - 5.4, 1), (x + 4.6, y - 5.4, 1)], RUST)
    c.plate([(x - 5.4, y + 3), (x, y + 7.4), (x + 5.4, y + 3)], RUST, bevel=1)
    c.line([(x - 4, y - 5), (x - 4.4, y + 3)], "#4f3631")
    c.line([(x + 4, y - 5), (x + 4.4, y + 3)], "#4f3631")


Creature("drowned_lamplighter", "The Drowned Lamplighter", drowned_lamplighter, dict(lean=0, dx=0, step=0, head=(0, 0), jaw=0, swing=0, arm=(-128, 176, 88), far=(-60, -110)),
         dict(lean=-9, dx=3, head=(1, .6), jaw=1.4, swing=3, arm=(70, 95, 58), far=(-150, 175)), dict(lean=13, dx=-5, step=5, head=(-1.4, -1), jaw=2.4, swing=-3, arm=(180, 190, 168), far=(-40, -60)),
         dict(lean=-13, dx=4, head=(2, 1), jaw=3, swing=4, arm=(-150, 160, 100), far=(-30, 0)), face=(-18, 27), rim="#7af0a0", wide=28, death="fade")

GRUB = ramp("#25331c", "#456326", "#739432", "#a8c04a", "#dfe48a")


def grubb(c, j):
    c.shadow = (2, 17)
    b = j.b * .6
    c.body(lean=j.lean, dx=j.dx, pivot=(0, 0))
    leg(c, (5, 9), (8, 0), (4, 3.2, 2.4), GRUB, knee=2, sole=5, lift=-1)
    # the sack, with its passenger
    sx, sy = j.sack
    tail = (lerp(4, sx, .5), lerp(24, sy, .5) + 3)
    c.curve([(3, 25 + b, 1.8), tail + (2.4,), (sx, sy + 6, 4)], SACKC, tex=.2)
    c.ball(sx, sy, 10.6, 11, SACKC, tex=.25)
    c.carve([(sx - 5, sy + 7), (sx - 7, sy - 2), (sx - 4, sy - 8)], 1)
    c.carve([(sx + 3, sy + 9), (sx + 5, sy + 1)], 1)
    c.plate([(sx + 1, sy - 1), (sx + 7, sy), (sx + 6, sy - 6), (sx + .6, sy - 6)], ramp("#7c5a34"), bevel=1)
    c.dots([(sx + 1, sy), (sx + 3, sy + .6), (sx + 6, sy + 1), (sx + 7.6, sy - 3), (sx + 5, sy - 7), (sx, sy - 5)], "#ead29a")
    hx, hy = sx + 7 + j.b * .6, sy + 12 + abs(j.b)
    c.limb([(sx + 4, sy + 6, 4), (hx, hy, 3)], HEN)
    for x, y in ((-1.6, 3.4), (.8, 4), (2.8, 2.6)):
        c.ball(hx + x, hy + y, 1.4, col=RED)
    c.ball(hx, hy, 3.6, 3.4, HEN)
    c.plate([(hx + 2.6, hy + 1.2), (hx + 7, hy - .4), (hx + 2.6, hy - 1.6)], BEAK, bevel=.5)
    c.limb([(hx + 2.4, hy - 3, 1), (hx + 2.4, hy - 4.6, .9)], RED)
    c.dots([(hx + .6, hy + .4), (hx + 1.6, hy + .4)], "#1a1014")
    leg(c, (-3, 9), (-6 - j.step, 0), (4.4, 3.4, 2.5), GRUB, knee=2, sole=5)
    c.ball(0, 15 + b * .6, 11.6, 10.4, GRUB, tex=.12)
    c.ball(-3.6, 13 + b * .6, 7, 6.8, ramp("#5a5a30", "#8a8a44", "#bcb868", "#dcd890", "#f8f4c0"), edge=0)
    c.dot(-5.6, 11.4 + b * .6, "#5a5a30")
    c.plate([(1, 24 + b), (7, 23 + b), (11.6, 14), (11, 6), (7, 8), (4.6, 5), (3, 12)], VEST, bevel=2, tex=.2)
    c.plate([(-6.6, 23.6 + b), (-3, 24 + b), (-5.6, 16), (-10, 10), (-11, 15)], VEST, bevel=1.4, tex=.2)
    c.plate([(-10, 8.6), (10, 9), (8.6, 4.6), (4, 5.6), (0, 3.6), (-4, 5.8), (-8, 4.4)], ramp("#4a3a5a"), bevel=1.6, tex=.25, cell=2)
    c.limb([(-10.4, 9, 1.5), (10.6, 9.6, 1.5)], LEATHER)
    x, y = -5 + j.head[0], 29 + b + j.head[1]
    goblin_head(c, x, y, GRUB, ear=j.ear + b, jaw=j.jaw, eye="#ffd23a")
    c.limb([(x - 3.6, y - 5 - j.jaw, 1.4), (x - 4.4, y - .8 - j.jaw * .5, 1)], BONE)  # the tooth
    # his crown: a dented pie tin
    c.plate([(x - 6, y + 4.6), (x - 7.4, y + 10), (x - 3.4, y + 7.6), (x - 1, y + 11.4), (x + 1.4, y + 7.6), (x + 5.6, y + 9.4), (x + 4.6, y + 4.2)], GOLD, bevel=1.2)
    c.dots([(x - 1, y + 6), (x, y + 6)], "#d2402e")
    s = (-1, 21 + b)
    e, h = reach(s[0], s[1], j.arm[0], 7, j.arm[1], 6.6)
    c.curve([h + (1.8,), ((h[0] + tail[0]) / 2, (h[1] + tail[1]) / 2 + 1, 1.8), tail + (2.2,)], SACKC, tex=.2)
    arm(c, s, j.arm[:2], 7, 6.6, (3.4, 2.8, 2.4), GRUB, fist=2.8)
    if j.hit > .8:
        swoosh(c, (0, 24), 38, 70, 172, "#fff0c0", width=5)
        for i in range(9):
            c.spark(-26 - (i * 7) % 20, 22 + (i * 11) % 24, HEN[4 - i % 2])


SACKC = ramp("#3f2c24", "#735438", "#a88256", "#d0ad78", "#f0d8a8")
VEST = ramp("#3a1a24", "#66282c", "#983c34", "#c25c42", "#e6906a")

Creature("grubb", "Grubb", grubb, dict(lean=0, dx=0, step=0, sack=(16, 19), head=(0, 0), ear=0, jaw=0, arm=(-35, 78)),
         dict(lean=-9, dx=3, sack=(22, 22), head=(1.6, .5), ear=2, jaw=1, arm=(20, 60)), dict(lean=11, dx=-5, step=5, sack=(-28, 15), head=(1, -2), ear=-4, jaw=2.4, arm=(-158, -178)),
         dict(lean=-13, dx=4, sack=(20, 16), head=(2, 1), ear=-5, jaw=2.6, arm=(-30, 60)), face=(-21, 12), rim="#ffc27a", wide=28)

HOLLOW = ramp("#07060f", "#100c1f", "#1c1434", "#30205a", "#5a3aa0")
SHARD = ramp("#1a1030", "#38225c", "#643c94", "#a066d6", "#e2b4ff")


def hollow_star(c, j):
    c.shadow = (0, 20)
    b = j.b * 1.4
    cx, cy = 0 + j.dx, 38 + b
    s = j.size
    turned = j.spin + j.t * 45
    for i in range(3):
        c.smoke(cx, cy, (30 - i * 5) * s, "#5a2ab0", .09 + i * .03)
    # broken points, some adrift
    for i in range(8):
        a = i * 45 + turned
        big = i % 2 == 0
        gap = j.open * (6 if big else 9) + (3 if i in (3, 6) else 0)
        p = polar(cx, cy, a, 15 * s + gap)
        l, w = (17 * s, 6) if big else (10 * s, 4.4)
        pts = turn(p, a, [(0, w), (l, 0), (0, -w), (-3, 0)])
        c.plate(pts, SHARD, bevel=1.6, tex=.1)
        c.plate(turn(p, a, [(0, 0), (l, 0), (0, -w), (-3, 0)]), SHARD, bevel=1, lift=-1, edge=0)
        c.line(turn(p, a, [(1, 0), (l * .55, w * .16), (l * .8, 0)]), "#ff9a3c" if big else "#bc86ff", lit=True)
    # the corona, then the hollow
    r = 15.4 * s
    for i in range(int(180)):
        a = i * 2
        fl = 1.6 + math.sin(math.radians(a * 5) + j.t * math.tau) * 1.1 + math.sin(math.radians(a * 9) - j.t * math.tau * 2) * .8
        for q in range(int(max(1, fl + 1.6))):
            p = polar(cx, cy, a, r + q * .8)
            c.dot(p[0], p[1], ("#fff0c0", "#ffc04e", "#ff7a2c", "#b4307a")[min(3, q)], lit=q < 2, over=False)
    c.ball(cx, cy, r, col=HOLLOW, edge=0)
    c.ball(cx + 1.4, cy - 1, r - 2.4, col=ramp("#040309", "#06050e", "#0a0816", "#0f0b20", "#171030"), edge=0)
    # what is left of a face
    k = j.jaw
    for m in (-1, 1):
        c.plate([(cx + m * q - 1.4, cy + r2) for q, r2 in ((10, 7.4), (2.6, 3.4), (3.4, .8), (8.4, 2.4))], SUN, bevel=0, edge=0, lift=1)
        c.dots([(cx + m * 5 - 1.4, cy + 3), (cx + m * 6 - 1.4, cy + 3)], "#ffffff", lit=True)
    top = [(cx - 1.4 + x, cy + y) for x, y in ((-8.4, -3), (-6, -5.6), (-4, -4), (-2, -6.2), (0, -4.4), (2, -6.2), (4, -4), (6, -5.6), (8.4, -3))]
    if k > 1:
        c.plate(top + [(x, y - k * 1.1) for x, y in top[::-1][1:-1]], SUN, bevel=0, edge=0, lift=1)
    c.line(top, "#ff9a3c", lit=True)
    for g in ([(9, 10), (6, 6), (9, 3), (7, -1)], [(-11, -4), (-8, -8), (-4, -9), (-3, -12)], [(4, -9), (8, -7), (11, -8)]):
        c.line([(cx + x * s, cy + y * s) for x, y in g], "#a066d6", lit=True)
    # embers drawn in, never landing
    for i in range(22):
        u = (i * .173 + j.t) % 1
        p = polar(cx, cy, i * 57 + u * 80, lerp(40, 19, u) * s)
        c.spark(p[0], p[1], ("#ffc04e", "#bc86ff", "#ff7a2c")[i % 3], .35 + .6 * u)
    if j.hit > .35:
        long = 70 if j.hit < 1 else 124
        for x in range(int(cx - 17 * s - long), int(cx - 14 * s)):
            u = (cx - 14 * s - x) / long
            half = 5.4 * j.hit * (1 - u * .35) + math.sin(x * .9 + j.t * 9) * .9
            for y in range(-int(half) - 1, int(half) + 2):
                v = abs(y) / max(1, half)
                if v <= 1:
                    c.spark(x, cy - 2 + y, "#ffffff" if v < .35 else "#ffe08a" if v < .6 else "#ff8a3c" if v < .85 else "#a03ab0", 1 - max(0, u - .8) * 3)


Creature("hollow_star", "The Hollow Star", hollow_star, dict(lean=0, dx=0, size=1.0, open=0, spin=0, jaw=0),
         dict(dx=6, size=.84, open=1.2, spin=-24, jaw=.6), dict(dx=-3, size=1.1, open=.2, spin=22, jaw=4), dict(dx=6, size=.95, open=.8, spin=-12, jaw=3),
         face=(-15, 23), rim=None, wide=40, scale=.86, death="fade")
