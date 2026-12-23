"""The crags to the frost: wyvern, stone golem, wraith, frost giant."""
import math

from kit import Creature, lerp, polar, ramp
from parts import *

WYV = ramp("#12232f", "#1d4648", "#2f745f", "#5aa873", "#b5dc94")
WSKIN = ramp("#1c1c34", "#3a2c4c", "#6a3f5c", "#a05f62", "#d6956f")
WBELLY = ramp("#4a3528", "#8a6a3e", "#c4a058", "#e6cd84", "#fff0bc")


def wyvern(c, j):
    c.shadow = (4, 27)
    b = j.b * .8
    f = j.flap + j.b * 5
    c.body(lean=j.lean, dx=j.dx, dy=j.up, pivot=(6, 0))
    s = (7, 40 + b)
    wing(c, (2, 41 + b), 70 + f * .5, 62 + f, [(24 + f, 24), (-2 + f, 28), (-28 + f, 26), (-54 + f * .8, 22)], (14, 28), WYV, WSKIN, far=True)
    # the tail and its sting
    t = j.tail + b
    tail = [(16, 24, 7), (28, 14, 5), (40, 9 + t * .3, 3.6), (52, 13 + t * .7, 2.5), (59, 23 + t, 1.7)]
    c.curve(tail, WYV, tex=.12)
    tx, ty = 59, 23 + t
    c.plate([(tx - 1.6, ty - 1), (tx - 4.6, ty + 4), (tx + 1, ty + 12), (tx + 5, ty + 4), (tx + 1.6, ty - 1)], RED2, bevel=1.4)
    spikes(c, [(20, 24.6), (26, 19.8), (32, 16), (38, 13), (45, 13 + t * .5), (52, 15.4 + t * .7)], WBELLY, 4)
    # far leg
    c.limb([(13, 24, 7), (18, 13, 4.6), (15, 6, 2.6), (17, 2.6, 2.2)], WYV, lift=-1, tex=.1)
    talon(c, 17, 0, WYV, lift=-1)
    c.ball(10, 30 + b, 15, 11.5, WYV, deg=-24, tex=.14)
    c.curve([(-1, 35 + b, 7.4), (3, 25 + b, 8), (12, 20, 6)], WBELLY, tex=.05, edge=0)
    for x0, y0, x1, y1 in ((-8, 35, 3, 37), (-6.4, 31, 5, 32), (-4.6, 27, 8, 27), (-1.6, 23, 11, 23), (3, 19.4, 13, 19)):
        c.carve([(x0, y0 + b), (x1, y1 + b)], 1)
    # neck and head
    hx, hy = -23 + j.head[0], 57 + b + j.head[1]
    neck = [(3, 37 + b, 8.4), (-7, 43 + b, 6.4), (-12 + j.head[0] * .4, 51 + b + j.head[1] * .4, 5), (hx + 5, hy - .5, 4.6)]
    c.curve(neck, WYV, tex=.12)
    c.curve([(-4, 34 + b, 4.6), (-12.4, 41 + b, 3.4), (-16.6 + j.head[0] * .4, 49 + b + j.head[1] * .4, 2.6), (hx + 1, hy - 3.4, 2)], WBELLY, edge=0)
    spikes(c, [(12, 43 + b), (4, 45.6 + b), (-2.6, 49 + b), (-6.4 + j.head[0] * .4, 55 + b + j.head[1] * .4), (hx + 8.6, hy + 3.4)][::-1], WBELLY, 5)
    k = j.jaw
    for d, l in ((28, 12), (8, 10.5)):  # horns
        c.curve([(hx + 3, hy + 2, 2), polar(hx + 3, hy + 2, d, l * .6) + (1.5,), polar(hx + 3, hy + 3.6, d + 9, l) + (.5,)], BONE)
    c.limb([(hx + 1, hy - 3, 2.8), (hx - 8, hy - 5 - k, 1.8), (hx - 13, hy - 4.6 - k * 1.5, 1)], WYV, lift=-1)
    if k > 1:
        c.plate([(hx, hy - 1), (hx - 12, hy - 2), (hx - 12, hy - 3 - k), (hx - 2, hy - 3 - k * .4)], ramp("#3a1020", "#6a1c2a", "#a83a3a", "#d86a50", "#f0a070"), bevel=1)
        c.limb([(hx - 2, hy - 3 - k * .4, 1), (hx - 10, hy - 3 - k * .7, .8), (hx - 15, hy - 2 - k * .5, .5)], RED2)
        for x in (-12, -9, -6):
            c.limb([(hx + x, hy - 4.4 - k * 1.2 - x * .06, .6), (hx + x - .2, hy - 2.6 - k, .5)], BONE, edge=0)
    c.ball(hx + .6, hy, 6.4, 5.4, WYV, tex=.1)
    c.limb([(hx - 1, hy + .6, 4), (hx - 8, hy - .6, 3), (hx - 14, hy - 1.6, 2.1)], WYV, edge=0, tex=.1)
    c.limb([(hx - 14.6, hy + .6, 1), (hx - 13.6, hy + 2.6, .6)], BONE)  # nose horn
    for x in (-13.4, -10.6, -7.6, -4.6):
        c.limb([(hx + x, hy - 3.2 + abs(x) * .03, .7), (hx + x, hy - 5.2, .4)], BONE, edge=0)
    c.dot(hx - 14, hy - .8, "#10181c")
    c.limb([(hx - 6, hy + 3.2, 1), (hx, hy + 4, 1.4)], WYV, lift=1, edge=0)
    c.dots([(hx - 4, hy + 1.6), (hx - 3, hy + 1.6), (hx - 4, hy + .8), (hx - 3, hy + .8)], "#ffe14a", lit=True)
    c.dot(hx - 3.4, hy + 1.2, "#5a1a10")
    # near leg, then the near wing over the flank
    c.limb([(5, 23, 7.4), (6, 12, 5), (1, 6, 2.8), (3, 2.6, 2.3)], WYV, tex=.12)
    talon(c, 3, 0, WYV)
    scales(c, [(4, 22), (8, 20), (6, 17), (9, 25), (16, 33), (20, 30), (18, 26), (14, 29), (23, 25)])
    wing(c, s, 46 + f * .5, 40 + f, [(16 + f, 28), (-10 + f, 33), (-36 + f, 31), (-64 + f * .8, 26)], (21, 25), WYV, WSKIN, l1=14, l2=16)
    if j.hit > .8:
        for i in range(12):
            c.spark(-40 - (i * 7) % 24, 40 + (i * 11) % 14, "#cfeeda", .8)


RED2 = ramp("#3a1224", "#74202c", "#b03a34", "#e0684a", "#ffb07c")

Creature("wyvern", "Wyvern", wyvern, dict(lean=0, dx=0, up=0, flap=0, tail=0, head=(0, 0), jaw=0),
         dict(lean=-9, dx=3, flap=26, tail=5, head=(7, 4), jaw=2.4), dict(lean=11, dx=-6, flap=-46, tail=16, head=(-14, -17), jaw=5),
         dict(lean=-9, dx=5, flap=14, tail=-3, head=(8, 1), jaw=4), face=(-42, 41), rim="#b9c4ff", wide=60, scale=.83, death="slump",
         limp=dict(lean=5, dx=0, flap=-52, tail=4, head=(-8, -22), jaw=2))

STONE = ramp("#262330", "#46404a", "#6e6660", "#9c917e", "#cdc2a4")
AMBER = ramp("#8a3a10", "#d06a18", "#ff9c2c", "#ffc95a", "#fff3b0")
GEM = ramp("#123a5a", "#1c6a92", "#38b0cc", "#8ae6ea", "#eaffff")


def seam(c, pts, lit=True):
    c.line(pts, "#ffb03c", lit=lit)


def golem_arm(c, s, ang, far=False):
    e, h = reach(s[0], s[1], ang[0], 15, ang[1], 14)
    k = dict(lift=-1) if far else {}
    c.limb([s + (3,), e + (3,), h + (3,)], AMBER, edge=0)  # the light that holds it together
    m = (lerp(s[0], e[0], .82), lerp(s[1], e[1], .82))
    block(c, s, m, 5.6, 5, STONE, **k)
    a = (lerp(e[0], h[0], .12), lerp(e[1], h[1], .12))
    block(c, a, h, 5.4, 7.6, STONE, **k)
    q = polar(h[0], h[1], ang[1], 5.4)
    block(c, polar(h[0], h[1], ang[1], 1.6), polar(q[0], q[1], ang[1], 3.4), 7.8, 7, STONE, seed=3, **k)
    for v in (-3.6, 0, 3.6):  # knuckles
        c.carve(turn(q, ang[1], [(0, v), (4.4, v)]), 2)
    if not far:
        g = turn(a, ang[1], [(3, 2), (6, 2), (6, -2), (9, -2), (9, 1)])
        c.line(g, "#ffb03c", lit=True)
    return h


def stone_golem(c, j):
    c.shadow = (2, 28)
    b = j.b * .7
    c.body(lean=j.lean, dx=j.dx, pivot=(2, 0))
    golem_arm(c, (-14, 46 + b), j.far, far=True)
    c.ball(-15, 47 + b, 7.4, 6.6, STONE, tex=.35)
    for x, k in ((9, dict(lift=-1)), (-7 - j.step, {})):
        c.limb([(x * .8, 20, 2.6), (x, 8, 2.6)], AMBER, edge=0)
        block(c, (x * .85 + .4, 21), (x, 13.6), 5.6, 6, STONE, **k)
        c.plate([(x - 9, 0), (x - 8, 7), (x - 5, 11), (x + 5, 11), (x + 7, 6), (x + 7, 0)], STONE, bevel=2.6, tex=.3, **k)
        c.carve([(x - 7, 4), (x - 1, 5), (x + 2, 1)], 1)
    c.plate([(-10, 19), (-11, 26 + b * .5), (12, 26 + b * .5), (11, 18), (3, 15), (-4, 15.6)], STONE, bevel=2.4, tex=.3, seed=2)
    c.limb([(-10, 27.6 + b * .5, 1.6), (12, 27.6 + b * .5, 1.6)], AMBER, edge=0, lift=1)
    # the chest: three stones round a burning core
    c.ball(-2, 39 + b, 13, 10, AMBER)
    c.plate([(-17, 38 + b), (-18, 47 + b), (-12, 53 + b), (-1.4, 54 + b), (-2, 45 + b), (-7.4, 41.6 + b), (-7.6, 34 + b), (-14, 32 + b)], STONE, bevel=2.8, tex=.3)
    c.plate([(.4, 54 + b), (12, 55 + b), (19, 49 + b), (18.4, 36 + b), (12, 30 + b), (4, 33 + b), (4.4, 41 + b), (0, 45 + b)], STONE, bevel=2.8, tex=.3, seed=5, face=(.12, 0))
    c.plate([(-12.6, 30.4 + b), (-6, 33 + b), (-1.4, 36 + b), (3, 32 + b), (10.6, 28.8 + b), (2, 27.6 + b), (-8, 28 + b)], STONE, bevel=2, tex=.3, seed=7)
    c.ball(-1.8, 39.6 + b, 4.4, 4.4, AMBER, lift=1)
    c.dots([(-3, 40 + b), (-2, 40 + b), (-1, 40 + b), (-2, 41 + b), (-2, 39 + b), (-1, 39 + b)], "#fffbe0", lit=True)
    c.shine(-1.8, 39.6 + b, 15, "#ff9c2c", .5 + .12 * j.b)
    for g in ([(9, 47), (12, 47), (12, 43), (9, 43), (9, 40)], [(-14, 46), (-14, 42), (-11, 42)], [(14, 40), (14, 36)]):
        c.line([(x, y + b) for x, y in g], "#ffb03c", lit=True)
    # moss, and gems from the quarry
    c.plate([(2, 55 + b), (8, 57.6 + b), (16, 55 + b), (20, 48 + b), (15, 50 + b), (12, 47.4 + b), (8, 52 + b), (5, 50.6 + b)], MOSS2, bevel=1.6, tex=.45, cell=2)
    for x, y, d, l, w in ((14, 53, 62, 9, 2.2), (10, 55, 88, 12, 2.6), (6, 55, 112, 7, 1.8)):
        crystal(c, x, y + b, d, l, w, GEM, lit=True)
    # head: a small block with a heavy brow
    hx, hy = -6 + j.head[0], 57 + b + j.head[1]
    c.limb([(-3, 50 + b, 3.4), (hx + 1, hy - 1, 3.4)], AMBER, edge=0)
    c.plate([(hx - 8, hy - 4), (hx - 8.6, hy + 4), (hx - 5, hy + 8.6), (hx + 5, hy + 8.4), (hx + 7.6, hy + 3), (hx + 6, hy - 5), (hx - 2, hy - 6.4)], STONE, bevel=2.4, tex=.25, seed=4)
    c.plate([(hx - 9.6, hy + 3), (hx - 8.8, hy + 6), (hx + 3, hy + 6.4), (hx + 4, hy + 3.4)], STONE, bevel=1.4, lift=0)
    c.line([(hx - 8, hy + 1.8), (hx + 2.6, hy + 1.8)], "#1a1418")
    for ex in (-6.4, -.8):
        c.dots([(hx + ex, hy + 1), (hx + ex + 1, hy + 1), (hx + ex + 2, hy + 1)], "#ffc24a", lit=True)
        c.dot(hx + ex + 1, hy + 1, "#fff6c8", lit=True)
    c.carve([(hx - 6.6, hy - 3), (hx + 1, hy - 2.6), (hx + 4, hy - 4)], 2)
    golem_arm(c, (18, 44 + b), j.arm)
    c.ball(18, 46.6 + b, 8, 7, STONE, tex=.35)
    c.carve([(13, 47 + b), (18, 49 + b), (21, 45 + b)], 1)
    if j.hit > .8:
        dust(c, -36, n=7, wide=22, size=5, col="#a89a84", a=.55)
        for i in range(10):
            x = -36 + (i - 5) * 4.4
            c.spark(x, 9 + (i * 7) % 13, STONE[3])
            c.spark(x + 1, 9 + (i * 7) % 13, STONE[2])
            c.spark(x, 2 + (i * 5) % 7, "#ffb03c")


MOSS2 = ramp("#1c2a1c", "#36482a", "#5a6c34", "#8c9a48", "#c0c674")

Creature("stone_golem", "Stone Golem", stone_golem, dict(lean=0, dx=0, step=0, head=(0, 0), arm=(-66, -88), far=(-118, -98)),
         dict(lean=-8, dx=3, head=(2, 1), arm=(66, 100), far=(112, 84)), dict(lean=20, dx=-7, step=5, head=(-3, -4), arm=(-150, -128), far=(-172, -116)),
         dict(lean=-9, dx=4, head=(2, 2), arm=(-40, -20), far=(-140, -170)), face=(-26, 36), rim="#ffcf8a", wide=52, scale=.94, death="crumble")

VEIL = ramp("#0f1020", "#1e1c38", "#353056", "#575080", "#8f8ab8")
GHOST = ramp("#1e5a5c", "#36938a", "#6fd6bc", "#b4f6dc", "#f4fffa")
PALE = ramp("#2e4450", "#5c7f86", "#93b8b4", "#c8e4d8", "#f6fff6")


def claw_hand(c, x, y, deg, open=1.0, col=PALE):
    c.ball(x, y, 2.1, col=col)
    for i in range(4):
        d = deg + (i - 1.5) * 19 * open
        m = polar(x, y, d, 4.6)
        t = polar(m[0], m[1], d - 22, 5)
        c.limb([(x, y, 1.1), m + (.95,), t + (.45,)], col)


def wraith(c, j):
    c.shadow = (4, 15)
    b = j.b * 1.6
    c.body(lean=j.lean, dx=j.dx, dy=b + 2, pivot=(0, 20))
    w = lambda i, a=2.4: math.sin(j.t * math.tau + i * 1.7) * a
    for i in range(9):  # the marsh light it drags behind
        c.smoke(8 + w(i, 5) + i * 1.6, 4 + i * 3.4, 6.4 - i * .35, "#3f9c8e", .13)
    d = j.trail
    c.plate([(-6, 42), (7, 44), (17 + d, 30), (23 + d + w(1), 15), (18 + d, 18), (21 + d + w(2), 4), (13 + d * .7, 12), (12 + d * .6 + w(3), -3), (6, 9), (3 + w(4), -5), (-2, 10), (-6 + w(5), 1), (-8, 14), (-11, 26)],
            VEIL, bevel=3, tex=.2)
    c.plate([(-6, 40), (3, 40), (4, 26), (6, 12), (1 + w(2, 1.4), 1), (-3, 13), (-6, 6), (-8, 22)], VEIL, bevel=2.6, tex=.2, lift=1)
    for x0, y0, x1, y1 in ((8, 36, 15, 14), (3, 30, 5, 8), (-5, 30, -5, 14), (12, 30, 19, 12)):
        c.carve([(x0, y0), (x1 + d * .4, y1)], 1)
    # far arm
    e, h = reach(4, 38, j.far[0], 10, j.far[1], 10)
    c.limb([(4, 38, 4), e + (3.6,), h + (4.6,)], VEIL, lift=-1)
    claw_hand(c, *polar(h[0], h[1], j.far[1], 3), j.far[1], .8)
    # hood
    hx, hy = -5 + j.head[0], 46 + j.head[1]
    c.plate([(hx - 7, hy - 6), (hx - 8.6, hy + 1), (hx - 5, hy + 7.4), (hx + 2, hy + 10), (hx + 9, hy + 11.6 + w(6, 1)), (hx + 8.4, hy + 3), (hx + 12, hy - 6), (hx + 4, hy - 9), (hx - 3, hy - 10)], VEIL, bevel=3)
    c.ball(hx - 3, hy - .6, 5.8, 6.8, ramp("#06070f", "#090a14", "#0d0f1c", "#121526", "#181c30"), edge=0)
    c.limb([(hx - 5.6, hy - 6.4, 1.6), (hx - 9, hy, 1.5), (hx - 6, hy + 6.4, 1.5), (hx, hy + 8, 1.6)], VEIL, lift=1)
    # the face: a drowned mask of light
    c.ball(hx - 3.6, hy - 1.4, 3.9, 5, GHOST, edge=0, lift=-1)
    for ex in (-6, -2.2):
        c.ball(hx + ex, hy + .2, 1.6, 1.9, ramp("#071018"), edge=0)
        c.dot(hx + ex - .4, hy + .2, "#eafff6", lit=True)
    m = 1.2 + j.jaw
    c.ball(hx - 4.2, hy - 4 - j.jaw * .4, 1.3 + j.jaw * .2, m, ramp("#071018"), edge=0)
    c.shine(hx - 3.6, hy, 13, "#7af0d0", .34)
    # near arm, sleeve hanging
    e, h = reach(-1, 35, j.arm[0], 10, j.arm[1], 11)
    c.limb([(-1, 35, 4.6), e + (4,), h + (5,)], VEIL)
    c.plate([(e[0] - 2, e[1] - 2), (h[0] - 3, h[1] - 3), (h[0] + 1, h[1] - 10 + w(2, 1)), (h[0] + 4, h[1] - 6), (e[0] + 6, e[1] - 9 + w(4, 1)), (e[0] + 3, e[1])], VEIL, bevel=1.4, edge=0, lift=-1)
    claw_hand(c, *polar(h[0], h[1], j.arm[1], 3.4), j.arm[1], 1.0 + j.wind * .4)
    for i in range(7):
        y = (i * 9 + j.t * 40) % 56
        c.spark(14 + math.sin(i * 2.4 + y * .12) * 11, y + 4, "#9ff6dc", .8 * (1 - y / 60))
    if j.hit > .8:
        for r in (30, 35, 40):
            swoosh(c, (0, 36), r, 128, 206, "#9ff6dc", width=2)


Creature("wraith", "Wraith", wraith, dict(lean=4, dx=0, trail=0, head=(0, 0), jaw=0, arm=(-140, 172), far=(-160, 178)),
         dict(lean=-7, dx=3, trail=-3, head=(2, 1), jaw=1, arm=(92, 118), far=(-170, 165)), dict(lean=20, dx=-9, trail=12, head=(-3, -1), jaw=3, arm=(178, 200), far=(170, 190)),
         dict(lean=-13, dx=4, trail=-4, head=(2, 2), jaw=3.4, arm=(-120, -60), far=(-60, -20)), face=(-22, 28), rim="#7af0d0", rim_amount=.4, wide=30, death="fade")

ICE = ramp("#1c3a68", "#3a74ac", "#7cbce2", "#c2ebf8", "#ffffff")
FROST = ramp("#1c2a4c", "#355884", "#5e8db4", "#94bfd6", "#d8f0f4")
FUR = ramp("#2c2632", "#544a50", "#8a7e7a", "#c0b6a8", "#f2ecdc")
KILT = ramp("#171a30", "#2a3050", "#434d74", "#66749a", "#98a8c4")
BEARD = ramp("#5a7ba4", "#8fb2d0", "#c6e0ee", "#eef9fc", "#ffffff")


def fur(c, pts, col=FUR, **k):
    """A shaggy edge: tufts along the points."""
    for i, (x, y, d) in enumerate(pts):
        for o in (-18, 8):
            t = polar(x, y, d + o, 5 + (i % 2) * 1.4)
            c.limb([(x, y, 2.4), t + (.6,)], col, edge=0, **k)


def frost_giant(c, j):
    c.shadow = (2, 27)
    b = j.b * .7
    c.body(lean=j.lean, dx=j.dx, pivot=(3, 0))
    leg(c, (9, 24), (13, 0), (7, 6, 5), FROST, FUR, knee=3, sole=7, high=3.4, lift=-1)
    c.limb([(12, 13, 6), (13, 5, 6)], FUR, tex=.4, cell=2, lift=-1)
    leg(c, (-3, 24), (-8 - j.step, 0), (7.6, 6.4, 5.2), FROST, FUR, knee=3, sole=7.4, high=3.6)
    c.limb([(-6 - j.step * .7, 13, 6.4), (-7.6 - j.step, 5, 6.4)], FUR, tex=.4, cell=2)
    c.limb([(-11 - j.step * .8, 11, 1), (0 - j.step * .8, 12, 1)], LEATHER)
    # the axe
    s = (-13, 51 + b)
    e, h = reach(s[0], s[1], j.arm[0], 14, j.arm[1], 13)
    a = j.arm[2]
    p = turn(h, a, [(-17, 0), (27, 0)])
    c.limb([p[0] + (1.7,), p[1] + (1.7,)], WOOD, tex=.3, cell=2)
    c.limb([turn(h, a, [(16, 0)])[0] + (2.4,), turn(h, a, [(27, 0)])[0] + (2.4,)], STEEL)
    c.plate(turn(h, a, [(16, 2), (13, 8), (10, 15), (20, 18), (31, 15.6), (28, 8), (26, 2)]), ICE, bevel=1.6, tones=(-.5, -.1, .4, .82))
    c.plate(turn(h, a, [(18, -2), (17, -8), (21, -12), (26, -8), (25, -2)]), ICE, bevel=1.4, tones=(-.4, 0, .5, .9))
    c.line(turn(h, a, [(11, 14.6), (20, 17.2), (30, 15)]), "#ffffff", lit=True)
    c.line(turn(h, a, [(17, 4), (20, 10), (17, 15)]), "#eefaff")
    c.limb([s + (7,), e + (5.8,), h + (4.8,)], FROST, tex=.1)
    c.limb([lerp2(e, h, .4) + (5.4,), lerp2(e, h, .86) + (5.2,)], LEATHER)
    c.ball(h[0], h[1], 5, col=FROST)
    c.carve(turn(h, a + 90, [(-3, -1), (3, -1)]), 1)
    # torso
    c.plate([(-13, 30), (-16, 46 + b), (-12, 57 + b), (4, 60 + b), (17, 56 + b), (19, 44 + b), (14, 29)], FROST, bevel=5, tex=.12)
    c.carve([(-14, 43 + b), (-7, 40.6 + b), (0, 43 + b), (6, 41 + b), (12, 43 + b)], 1)
    for y in (37, 33):
        c.carve([(-9, y + b), (7, y + .6 + b)], 1)
    c.carve([(-2, 41 + b), (-2, 31)], 1)
    c.line([(6, 52 + b), (12, 45 + b)], "#d8f0f4")  # an old scar
    c.line([(8, 48.6 + b), (10.4, 50.4 + b)], "#d8f0f4")
    c.plate([(-14, 32), (15, 32), (17, 22), (13, 13 + j.b), (8, 17), (4, 11 + j.b), (-1, 16.4), (-6, 11 + j.b), (-10, 17), (-15, 14)], KILT, bevel=2.4, tex=.25, cell=2)
    c.limb([(-14, 32, 2.2), (15.4, 32, 2.2)], LEATHER)
    fur(c, [(x, 30.6, -92) for x in range(-13, 16, 5)])
    c.ball(-3, 32, 4, 3.8, STEEL)
    crystal(c, -3, 29.8, 90, 5, 1.8, ICE, lit=True)
    # pelt over the shoulders
    c.curve([(-13, 54 + b, 5), (-2, 58 + b, 5.4), (10, 58 + b, 6), (18, 51 + b, 5.4)], FUR, tex=.45, cell=2)
    fur(c, [(-16, 52 + b, -128), (-9, 53 + b, -104), (0, 55 + b, -92), (7, 54.6 + b, -86), (14, 52 + b, -72), (20, 48 + b, -58)])
    # head
    hx, hy = -6 + j.head[0], 63 + b + j.head[1]
    c.ball(hx + 7.4, hy - .6, 1.8, 2.6, FROST)
    c.ball(hx, hy, 7.6, 7.2, FROST)
    for x, l, o in ((-6, 9, -14), (-2, 13, -5), (3, 15, 4), (7, 10, 16)):  # crown of ice
        crystal(c, hx + x, hy + 6 - abs(x - 1) * .24, 90 - o, l, 2.1, ICE, lit=True)
    c.limb([(hx - 7, hy + 5, 1.3), (hx + 7.6, hy + 5.6, 1.3)], STEEL)
    k = j.jaw
    c.plate([(hx - 7.6, hy - 3.4), (hx - 10, hy - 7 - k), (hx - 8, hy - 14 - k + b * .6), (hx - 5.4, hy - 12 - k), (hx - 3, hy - 19 - k + b), (hx, hy - 13 - k), (hx + 2.4, hy - 16 - k + b * .6), (hx + 6, hy - 8 - k * .5), (hx + 7.6, hy + 2), (hx + 4, hy + .6), (hx + 2, hy - 3.6)],
            BEARD, bevel=2.2, tex=.2, cell=2)
    for x0, x1 in ((-6, -7), (-2.6, -3), (1, .8)):
        c.carve([(hx + x0, hy - 5 - k), (hx + x1, hy - 12 - k)], 1)
    c.limb([(hx - 3.6, hy - 17 - k + b, .9), (hx - 2.2, hy - 17 - k + b, .9)], GOLD)
    if k > .8:
        c.ball(hx - 4, hy - 4.6 - k * .5, 2.8, 1 + k * .5, ramp("#1a1024"), edge=0)
    c.limb([(hx - 5, hy + 1, 1.4), (hx - 7.4, hy - 1.6, 1.9)], FROST)  # nose
    c.limb([(hx - 8.6, hy - 4.6, 1.2), (hx - 4, hy - 3.8, 1.5), (hx + 1.4, hy - 4.8, 1.1)], BEARD)
    c.dots([(hx - 6.4, hy + 1), (hx - 5.4, hy + 1), (hx - 2, hy + 1), (hx - 1, hy + 1), (hx, hy + 1), (hx + 1, hy + 1)], "#16203c")
    c.dots([(hx - 5.8, hy + 1), (hx - 1, hy + 1), (hx, hy + 1)], "#eaffff", lit=True)
    c.line([(hx - 7, hy + 3), (hx - 4.4, hy + 2)], "#eef9fc")
    c.line([(hx - 2.6, hy + 2), (hx + 2.4, hy + 3.4)], "#eef9fc")
    # the free arm
    s = (15, 51 + b)
    e, h = reach(s[0], s[1], j.far[0], 14, j.far[1], 13)
    c.limb([s + (7,), e + (5.8,), h + (4.8,)], FROST, tex=.1)
    c.limb([lerp2(e, h, .4) + (5.4,), lerp2(e, h, .86) + (5.2,)], LEATHER)
    c.ball(h[0], h[1], 5, col=FROST)
    c.carve([(h[0] - 3, h[1] - 1), (h[0] + 1, h[1] - 2)], 1)
    c.ball(s[0] + .6, s[1] + 3, 7.6, 6, FUR, tex=.45, cell=2)
    fur(c, [(s[0] - 5, s[1] + 1, -120), (s[0], s[1] - .6, -95), (s[0] + 5, s[1] + .6, -60)])
    for i in range(6):  # cold coming off it
        y = (i * 11 + j.t * 24) % 60
        c.spark(-20 + (i * 17) % 44, 66 - y, "#eaffff", .75)
    if j.hit > .8:
        swoosh(c, (-6, 44), 50, 104, 186, "#dff6ff", width=5)
        for i, (x, l, d) in enumerate(((-64, 9, 104), (-58, 17, 96), (-50, 22, 88), (-43, 14, 80), (-37, 8, 70))):
            crystal(c, x, 0, d, l, 2.8, ICE, lit=True)
        dust(c, -52, n=6, wide=20, size=4, col="#e8f8ff", a=.6)


def lerp2(a, b, t):
    return lerp(a[0], b[0], t), lerp(a[1], b[1], t)


Creature("frost_giant", "Frost Giant", frost_giant, dict(lean=0, dx=0, step=0, head=(0, 0), jaw=0, arm=(-128, -170, 100), far=(-72, -105)),
         dict(lean=-8, dx=3, head=(1.6, 1), jaw=1, arm=(98, 66, 30), far=(-60, -140)), dict(lean=13, dx=-5, step=6, head=(-2, -3), jaw=3, arm=(180, 200, 204), far=(-50, -70)),
         dict(lean=-9, dx=4, head=(2, 1), jaw=2.6, arm=(-110, -120, 84), far=(-30, -40)), face=(-21, 47), rim="#8dfce0", wide=52, scale=.80, death="slump",
         limp=dict(lean=16, dx=0, head=(-3, -6), jaw=2, arm=(-100, -110, 150), far=(-80, -90)))
