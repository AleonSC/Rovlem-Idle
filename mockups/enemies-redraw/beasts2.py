"""The Training Yard, the farmyard and the road: three dummies, the chicken, the bandit, the skeleton."""
import math

from kit import Creature, lerp, polar, ramp
from parts import *

STRAW = ramp("#5a3a1c", "#96682a", "#cb9a3c", "#ecc75e", "#fff0a4")
SACK = ramp("#3b291f", "#6d4f33", "#a17c4e", "#c9a56c", "#ebd19c")
RED = ramp("#3c1420", "#74202a", "#b13530", "#db5f42", "#f7a070")


def tuft(c, x, y, deg, n=6, long=6, fan=50, col=STRAW):
    """A bunch of straw sticking out."""
    for i in range(n):
        d = deg + (i / (n - 1) - .5) * fan
        l = long * (.75 + .25 * ((i * 7) % 3) / 2)
        a, b = (x, y), polar(x, y, d, l)
        c.limb([a + (1,), b + (.5,)], col, edge=0, lift=(i % 3) - 1)


def post(c, y):
    """The stake in its trodden earth."""
    c.ball(0, 1, 13, 3, ramp("#2a1c18", "#46301f", "#694b30", "#8a6844", "#a98658"), tex=.4, cell=2)
    c.limb([(-9, 1.4, 1.6), (9, 2.6, 1.6)], WOOD, lift=-1)
    c.limb([(0, 1, 2.1), (0, y, 2.1)], WOOD, tex=.25, cell=2)


def straw_dummy(c, j):
    c.shadow = (1, 15)
    post(c, 14)
    b = j.b * .6
    c.body(lean=j.lean + b * 1.5, dx=j.dx, pivot=(0, 4))
    c.limb([(-13, 25 + j.arms, 1.5), (13, 25 - j.arms, 1.5)], WOOD, lift=-1)
    tuft(c, 0, 12, -90, 9, 7, 110)
    c.ball(0, 19, 8.4, 9, SACK, tex=.22, cell=2)
    for s in (-1, 1):
        y = 25 - s * j.arms
        tuft(c, s * 12, y, 90 - s * 90, 7, 6.5, 80)
        c.limb([(s * 4, 25 - s * j.arms * .3, 4), (s * 12, y, 3)], SACK, tex=.2, cell=2)
        c.limb([(s * 12, y + 2.8, .9), (s * 12, y - 2.8, .9)], LEATHER)
    c.limb([(-7.6, 15, 1), (7.6, 15.4, 1)], LEATHER)
    c.ball(0, 20.4, 4.9, 4.9, ramp("#e8dcc0"), edge=0)  # the painted target
    c.ball(0, 20.4, 3.5, 3.5, RED, edge=0)
    c.ball(0, 20.4, 1.8, 1.8, ramp("#e8dcc0"), edge=0)
    tuft(c, 0, 29, 180, 4, 5, 60)
    tuft(c, 0, 29, 0, 4, 5, 60)
    hx, hy = j.head[0], 34 + j.head[1]
    c.ball(hx, hy, 6.8, 6.6, SACK, tex=.2, cell=2)
    c.limb([(hx - 4.4, hy - 5.8, 1), (hx + 4.4, hy - 5.8, 1)], LEATHER)
    for x in (-4.4, 1):  # button eyes, one hanging on
        c.dots([(hx + x, hy + 1.4), (hx + x + 2, hy + 1.4), (hx + x, hy - .6), (hx + x + 2, hy - .6), (hx + x + 1, hy + .4)], "#2a1814")
    c.line([(hx - 4, hy - 2.6), (hx - 1, hy - 3.6), (hx + 3, hy - 2.4)], "#7c2a24")
    c.dots([(hx - 3, hy - 2), (hx - 1, hy - 2.7), (hx + 1.4, hy - 2.2)], "#7c2a24")
    c.plate([(hx - 11, hy + 3.4), (hx - 4, hy + 5.2), (hx + 5, hy + 5.4), (hx + 11, hy + 3), (hx + 6, hy + 7.6), (hx - 5, hy + 7.6)], STRAW, bevel=.9, tex=.35, cell=2)
    c.ball(hx, hy + 8, 5, 3.6, STRAW, tex=.35, cell=2)
    c.limb([(hx - 5, hy + 6.8, .9), (hx + 5, hy + 6.8, .9)], RED)
    if j.hit > .8:
        for i in range(9):
            c.spark(-18 - (i * 7) % 13, 14 + (i * 11) % 20, STRAW[3 + i % 2])


Creature("straw_dummy", "Straw Dummy", straw_dummy, dict(lean=0, dx=0, arms=0, head=(0, 0)),
         dict(lean=-17, arms=-4, head=(1.5, 0)), dict(lean=25, arms=6, head=(-2, -.5)), dict(lean=-20, arms=5, head=(2, 1)),
         face=(-15, 16), rim="#ffb466", wide=24, death="crumble")


def wooden_dummy(c, j):
    c.shadow = (1, 15)
    c.ball(0, 1.4, 13, 3.4, STEEL, tex=.5, cell=3, lift=-1)
    for x, r in ((-10, 3), (8, 3.6), (-3, 2.6), (3.6, 2.4)):
        c.ball(x, 2, r, r * .8, STEEL, tex=.3, lift=-1)
    b = j.b * .5
    c.body(lean=j.lean + b, dx=j.dx, pivot=(0, 4))
    c.limb([(5, 24, 1.8), (17, 26 + j.pegs, 1.5)], WOOD, lift=-1)
    c.limb([(4, 12, 2.6), (-7, 9, 2.4), (-9, 3, 2)], WOOD, tex=.2)  # the knee
    c.plate([(-7.6, 4), (-8, 34), (8, 34), (7.6, 4)], WOOD, bevel=4, face=(-.12, 0), tex=.3, cell=2)
    for y0, x in ((8, 3), (15, -5), (24, 5), (12, 0)):
        c.carve([(x, y0), (x + .4, y0 + 5)], 1)
    for y in (10, 27.5):
        c.plate([(-8.6, y), (-8.6, y + 2.8), (8.6, y + 2.8), (8.6, y)], STEEL, bevel=1.4, face=(-.1, .1))
        c.dots([(-5.5, y + 1.4), (0, y + 1.4), (5.5, y + 1.4)], "#eef2f4")
    c.line([(-4.4, 24), (1.6, 17.4)], "#c43a30")  # the painted cross
    c.line([(-3.6, 24), (2.4, 17.4)], "#c43a30")
    c.line([(1.6, 24), (-4.4, 17.4)], "#c43a30")
    c.line([(2.4, 24), (-3.6, 17.4)], "#c43a30")
    # its head: a block with a scowl cut in
    hx, hy = j.head[0], 36 + j.head[1]
    c.plate([(hx - 6, hy - 1), (hx - 6.6, hy + 8.6), (hx + 6.6, hy + 8.6), (hx + 6, hy - 1)], WOOD, bevel=2.2, tex=.25, cell=2, lift=1)
    c.ball(hx, hy + 8.8, 6.6, 2.4, ramp("#7a5230", "#a8784a", "#cfa068", "#e6c08a", "#f8dfb0"))
    c.carve([(hx - 3, hy + 9), (hx, hy + 9.6), (hx + 3, hy + 8.8), (hx, hy + 8)], 1)
    c.line([(hx - 5, hy + 5.6), (hx - 2, hy + 4.4)], "#24140f")
    c.line([(hx + 3.4, hy + 5.6), (hx + .4, hy + 4.4)], "#24140f")
    c.dots([(hx - 4, hy + 4), (hx - 3, hy + 4), (hx + 1.6, hy + 4), (hx + 2.6, hy + 4)], "#24140f")
    c.line([(hx - 4, hy + .8), (hx - 1.4, hy + 1.8), (hx + 2.4, hy + .8)], "#24140f")
    # pegs for arms, towards you
    for y, d, l in ((31, j.arm[0], 15), (22, j.arm[1], 13)):
        a = polar(-3, y, d, l)
        c.limb([(-3, y, 2.4), a + (1.9,)], WOOD, tex=.15, cell=2)
        c.ball(a[0], a[1], 1.9, col=ramp("#7a5230", "#a8784a", "#cfa068", "#e6c08a", "#f8dfb0"), edge=0)
    # last week's arrows
    for x, y, d in ((5, 20, 25), (3.4, 32, 48)):
        t = polar(x, y, d, 11)
        c.limb([(x, y, .7), t + (.7,)], BONE, edge=0)
        f = polar(x, y, d, 8.6)
        c.plate([f, polar(f[0], f[1], d + 40, 4), polar(t[0], t[1], d + 60, 2.4), t], RED, bevel=0, edge=0)
    if j.hit > .8:
        for i in range(8):
            c.spark(-19 - (i * 5) % 11, 20 + (i * 9) % 18, WOOD[3 + i % 2])


Creature("wooden_dummy", "Wooden Dummy", wooden_dummy, dict(lean=0, dx=0, pegs=0, head=(0, 0), arm=(172, -172)),
         dict(lean=-12, arm=(150, 165), pegs=-3), dict(lean=21, arm=(184, 176), pegs=3, head=(-1, 0)), dict(lean=-15, arm=(160, -160), head=(1, .6)),
         face=(-16, 17), rim="#ffb466", wide=24, death="crumble")

DENT = ramp("#262838", "#474c60", "#777f92", "#abb4c2", "#eaf0f4")


def armoured_dummy(c, j):
    c.shadow = (1, 16)
    post(c, 16)
    b = j.b * .5
    c.body(lean=j.lean + b, dx=j.dx, pivot=(0, 4))
    c.limb([(-10, 28, 1.7), (12, 28, 1.7)], WOOD, lift=-1)
    # the shield, on the far arm out in front
    sx, sy = -14 + j.shield[0], 23 + j.shield[1]
    tuft(c, 0, 13, -90, 8, 6, 100)
    c.plate([(-7.5, 13), (-9, 27), (-5, 31.5), (6, 31.5), (9, 27), (8, 13), (4, 10.6), (0, 12.4), (-4, 10.6)], ramp("#6a4636"), bevel=2, tex=.2, lift=-1)
    c.plate([(-8, 17), (-9.4, 27), (-5, 32), (5, 32), (9.4, 27), (8, 17), (0, 14.6)], DENT, bevel=3.2, tex=.1)
    c.carve([(0, 31), (0, 15)], 1)
    c.carve([(-7, 20.6), (0, 18.4), (7, 20.6)], 2)
    c.ball(4, 25.4, 2.4, 2, DENT, lift=-2, edge=0)  # a proper dent
    c.dots([(2.6, 24.4), (3.6, 23.8)], "#eaf0f4")
    c.dots([(-6.4, 28.4), (6.4, 28.4), (-6, 18.6), (6, 18.6)], "#d9a648")
    tuft(c, 1, 32, 0, 4, 6, 50)
    tuft(c, -1, 32, 180, 4, 6, 50)
    c.ball(9.4, 28.6, 4.6, 4, DENT)
    # a knight's old helm
    hx, hy = j.head[0], 38 + j.head[1]
    c.curve([(hx + 1, hy + 7, 2), (hx + 5, hy + 12, 2.8), (hx + 11, hy + 10 + b, 2.4), (hx + 13, hy + 4 + b * 2, 1.2)], RED, tex=.4, cell=2)
    c.plate([(hx - 6.6, hy - 5), (hx - 7, hy + 3), (hx - 4, hy + 7.6), (hx + 3, hy + 8), (hx + 6.6, hy + 4), (hx + 6.6, hy - 5), (hx - 1, hy - 7)], DENT, bevel=2.8)
    c.plate([(hx - 6.6, hy + .4), (hx - 6.6, hy + 2.6), (hx + 3.4, hy + 2.6), (hx + 3.4, hy + .4)], ramp("#120e14"), bevel=0, edge=0)
    c.dots([(hx - 5, hy + 1.4), (hx - .6, hy + 1.4)], "#ecc75e")
    c.line([(hx - 2, hy + 7.4), (hx - 2, hy - 5.8)], "#d9a648")
    for y in (-2, -3.8):
        c.dots([(hx - 5, hy + y), (hx - 3.6, hy + y), (hx + .4, hy + y), (hx + 2, hy + y)], "#1c1a28")
    c.plate([(sx - 6, sy + 8), (sx + 6, sy + 8), (sx + 6.4, sy - 1), (sx + 3, sy - 6.4), (sx, sy - 8.6), (sx - 3, sy - 6.4), (sx - 6.4, sy - 1)], WOOD, bevel=2, tex=.25, cell=2)
    c.plate([(sx - 4.6, sy + 6.6), (sx, sy + 6.6), (sx, sy - 6.6), (sx - 2.6, sy - 4.8), (sx - 4.8, sy - .6)], ramp("#3f6aa8"), bevel=1.5, edge=0)
    c.plate([(sx, sy + 6.6), (sx + 4.6, sy + 6.6), (sx + 4.8, sy - .6), (sx + 2.6, sy - 4.8), (sx, sy - 6.6)], ramp("#e0d2ae"), bevel=1.5, edge=0)
    c.ball(sx, sy + .6, 2.1, col=GOLD)
    c.carve([(sx + 1.6, sy + 5.6), (sx + 4, sy + 1)], 2)
    # the sword arm
    s = (6, 28)
    e, h = reach(s[0], s[1], j.arm[0], 7, j.arm[1], 6)
    sword(c, h, j.arm[2], 21, 3.4, WOOD, LEATHER, WOOD)
    c.limb([s + (1.7,), e + (1.5,), h + (1.4,)], WOOD)
    c.ball(s[0] + 1, s[1] + 1, 4.6, 4.2, DENT)
    if j.hit > .8:
        swoosh(c, (-2, 26), 28, 115, 190)


Creature("armoured_dummy", "Armoured Dummy", armoured_dummy, dict(lean=0, dx=0, shield=(0, 0), head=(0, 0), arm=(20, 70, 82)),
         dict(lean=-11, shield=(3, 1), arm=(70, 85, 50)), dict(lean=19, shield=(6, -3), arm=(150, 180, 192), head=(-1, 0)),
         dict(lean=-15, shield=(4, 3), arm=(-10, 30, 60), head=(1.5, .5)),
         face=(-16, 20), rim="#ffb466", wide=26, death="crumble")

HEN = ramp("#6a5660", "#b5a3a6", "#e2d6cc", "#f6eee2", "#ffffff")
BEAK = ramp("#7a3a12", "#b8641a", "#ec9a2c", "#ffc658", "#fff0b0")


def hen_wing(c, x, y, deg, col=HEN, **k):
    """Folded at 0, up and open at 1 and more."""
    for i, (d, l) in enumerate(((0, 13), (-9, 14.5), (-19, 14), (-30, 11.5))):
        t = polar(x, y, deg + d * (1 if deg < 60 else 1.5), l)
        c.limb([(x, y, 3.2), t + (1.5,)], col, edge=1, lift=-(i > 1), **k)


def chicken(c, j):
    c.shadow = (1, 13)
    b = j.b * .5
    c.body(lean=j.lean, dx=j.dx, dy=j.up, pivot=(0, 8))
    for x, s in ((4.5, 1), (-2, 0)):
        c.limb([(x, 7, 1.7), (x + .8, 4, .9), (x - .3, 1 - j.claw * s, .9)], BEAK, lift=-s)
        for d in (165, 195, 15):
            c.limb([(x - .3, .9, .8), polar(x - .3, .9, d, 4 if d > 90 else 2.6) + (.6,)], BEAK, lift=-s, edge=0)
    for d, l in ((78, 16), (62, 18), (46, 17), (30, 14)):  # tail
        t = polar(8, 15, d + j.tail + b * 2, l)
        c.curve([(8, 14, 3), polar(8, 14, d - 8, l * .6) + (2.4,), t + (1.2,)], HEN, lift=-(d % 3 > 0))
    if j.wing > 45:
        hen_wing(c, 2, 18, j.wing - 16)
    c.ball(2, 13.4 + b, 11.5, 8.8, HEN, deg=12)
    c.ball(-4, 14 + b, 7.6, 8, HEN, edge=0)
    hx, hy = -8 + j.head[0], 25.5 + b + j.head[1]
    c.limb([(-4, 16 + b, 6), (hx + 1, hy - 1, 4)], HEN, edge=0)
    for x, y in ((-6, 13), (-2.6, 10.4), (-8, 15.6), (-3.4, 15), (.6, 7.8)):  # breast feathers
        c.carve([(x, y + b), (x + 1, y - .8 + b), (x + 2, y + b)], 1)
    for x, y, r in ((-2.6, 5, 2.1), (.6, 6, 2.4), (3.6, 4.2, 2)):  # comb
        c.ball(hx + x, hy + y, r, col=RED)
    c.ball(hx, hy, 4.9, 4.7, HEN)
    c.limb([(hx - 3.4, hy - 4.4, 1.7), (hx - 3.2, hy - 7 - b, 1.5)], RED)
    c.plate([(hx - 3.6, hy + 1.8), (hx - 10, hy - .8 + j.beak * .4), (hx - 3.8, hy - .8)], BEAK, bevel=.8)
    c.plate([(hx - 3.6, hy - .8), (hx - 8, hy - 1.8 - j.beak), (hx - 3, hy - 2.8)], BEAK, bevel=.5, lift=-1)
    c.dots([(hx - 2, hy + .6), (hx - 1, hy + .6), (hx - 2, hy - .3), (hx - 1, hy - .3)], "#1a1014")
    c.dot(hx - 2, hy + .6, "#ff5a34")
    c.line([(hx - 3.6, hy + 1.6), (hx + .6, hy + 2.8)], "#7a5a5e")  # that look
    hen_wing(c, 0, 17 + b, j.wing)
    if j.hit > .8:
        for i in range(5):
            c.spark(-22 - i % 3 * 2, 18 + i * 2.6, "#fff6d8")
    if j.wind > .5 or j.hit:
        for x, y in ((12, 26), (17, 17), (-2, 31), (20, 24)):
            c.spark(x, y, HEN[4])
            c.spark(x + 1, y, HEN[3])


Creature("chicken", "Chicken", chicken, dict(lean=0, dx=0, up=0, claw=0, tail=0, wing=-14, head=(0, 0), beak=0),
         dict(lean=-16, dx=3, up=2, wing=80, tail=-14, head=(3, 1), beak=1.6), dict(lean=17, dx=-7, up=5, wing=62, tail=12, head=(-4, -1), beak=2, claw=2),
         dict(lean=-18, dx=3, up=2, wing=40, tail=-10, head=(3, 0), beak=2.4),
         face=(-22, 5), rim="#ffc27a", wide=22)

CLOAK = ramp("#1c1a22", "#322c30", "#51433c", "#74604c", "#9c8464")
SKINB = ramp("#4a2a26", "#85513e", "#c0835e", "#e4ac80", "#fbd6ac")
TROUS = ramp("#1a1a24", "#2d2c38", "#454350", "#625e68", "#868088")


def bandit(c, j):
    c.shadow = (1, 14)
    b = j.b * .5
    c.body(lean=j.lean, dx=j.dx, pivot=(0, 0))
    w = j.cape + j.b * 1.4
    c.plate([(-2, 31 + b), (6, 31 + b), (11 + w * .4, 20), (14 + w, 7), (11 + w, 8.4), (9 + w, 5), (6 + w * .6, 7.4), (2, 5), (-4, 9)], CLOAK, bevel=2, lift=-1, tex=.15)
    leg(c, (2.4, 14), (5.5, 0), (3.4, 2.6, 2.2), TROUS, LEATHER, lift=-1)
    # the off hand's dagger
    e, h = reach(3, 27 + b, j.far[0], 7, j.far[1], 6)
    sword(c, h, j.far[2], 9, 2, STEEL, LEATHER, STEEL, lift=0)
    arm(c, (3, 27 + b), j.far[:2], 7, 6, (2.6, 2.1, 1.9), CLOAK, LEATHER, 2, lift=-1)
    leg(c, (-1.8, 14), (-4.5 - j.step, 0), (3.6, 2.8, 2.3), TROUS, LEATHER)
    c.limb([(-3.4 - j.step * .7, 6.4, 2.7), (-4.4 - j.step, 3, 2.6)], LEATHER)
    c.plate([(-6, 13), (-6.4, 26 + b), (-3, 30 + b), (4.6, 30 + b), (7, 25 + b), (6.4, 12), (3, 9), (0, 11), (-3, 8.6)], LEATHER, bevel=2.6, tex=.15)
    for y in (23, 19.6, 16.2):
        c.dots([(-4.4, y + b), (-1.2, y + b), (2, y + b), (5, y + b)], "#cfc8b8")
    c.limb([(-6, 27 + b, 1.2), (6, 15, 1.2)], ramp("#7c5a34"))
    c.limb([(-6, 14, 1.4), (6.4, 14.4, 1.4)], ramp("#5a3a24"))
    c.dots([(-2, 14), (-1, 14), (-2, 15), (-1, 15)], "#ecc256")
    c.ball(4.6, 11.6, 2.4, 2.6, HIDEB)
    # hood and mask
    hx, hy = -2 + j.head[0], 35 + b + j.head[1]
    c.plate([(hx + 1, hy + 7.4), (hx + 9, hy + 5), (hx + 12.6, hy - 1 + b), (hx + 6, hy - 6)], CLOAK, bevel=1.6, lift=-1)
    c.ball(hx, hy, 6.8, 7.4, CLOAK, tex=.1)
    c.ball(hx - 2.4, hy - 1, 4.8, 5.4, ramp("#140f16"), edge=0)
    c.ball(hx - 2.6, hy - .2, 4.1, 3.4, SKINB, edge=0, lift=-1)
    c.dots([(hx - 5, hy + .6), (hx - 1.6, hy + .6)], "#fff2d6")
    c.dots([(hx - 6, hy + .6), (hx - 2.6, hy + .6)], "#1a1014")
    c.line([(hx - 6.6, hy + 2.2), (hx - 4, hy + 1.6)], "#2c1a18")
    c.line([(hx - 2.8, hy + 1.6), (hx, hy + 2.4)], "#2c1a18")
    c.plate([(hx - 7.4, hy - .4), (hx + 2.4, hy - .2), (hx + 2, hy - 5), (hx - 3, hy - 8), (hx - 6.4, hy - 4.6)], RED, bevel=1.4)
    c.carve([(hx - 4, hy - 1.6), (hx - 3.4, hy - 5)], 1)
    c.plate([(hx - 8, hy - 6), (hx - 3, hy - 4.6), (hx + 4, hy - 5), (hx + 7.4, hy - 7), (hx + 5, hy - 9.4), (hx - 5, hy - 9)], CLOAK, bevel=1.4)
    s = (-2.6, 27 + b)
    e, h = reach(s[0], s[1], j.arm[0], 7.4, j.arm[1], 6.6)
    sword(c, h, j.arm[2], 22, 3, STEEL, LEATHER, GOLD, curve=-3)
    arm(c, s, j.arm[:2], 7.4, 6.6, (3, 2.4, 2.1), CLOAK, LEATHER, 2.4)
    c.limb([lerp2(e, h, .35) + (2.6,), lerp2(e, h, .85) + (2.5,)], LEATHER)
    if j.hit > .8:
        swoosh(c, (-3, 26), 32, 110, 196, "#fff6e0", width=4)


def lerp2(a, b, t):
    return lerp(a[0], b[0], t), lerp(a[1], b[1], t)


HIDEB = ramp("#8a6a3c")

Creature("bandit", "Bandit", bandit, dict(lean=0, dx=0, step=0, cape=0, head=(0, 0), arm=(-140, 172, 128), far=(-60, -150, 170)),
         dict(lean=-9, dx=2, cape=-3, head=(1, 0), arm=(62, 80, 42), far=(-100, 175, 165)),
         dict(lean=13, dx=-5, step=6, cape=7, head=(-1, -.6), arm=(172, 186, 198), far=(-40, -30, 10)),
         dict(lean=-13, dx=4, cape=5, head=(1.5, 1), arm=(-60, 10, 60), far=(-30, -10, 30)),
         face=(-19, 17), rim="#d8f0a0", wide=26)

RAGS = ramp("#1c2226", "#2f3b3a", "#4a5a50", "#6c7c68", "#949f84")
BRONZE = ramp("#2c211c", "#54402a", "#86693c", "#b99a58", "#e6d294")


def bone(c, a, b, r=1.1, col=BONE, **k):
    c.limb([a + (r,), b + (r,)], col, **k)
    for p in (a, b):
        c.ball(p[0], p[1], r + .7, col=col, **k)


def skeleton(c, j):
    c.shadow = (1, 14)
    b = j.b * .5
    c.body(lean=j.lean, dx=j.dx, pivot=(0, 0))
    g = "#8dffb0"
    for hip, foot, k in (((3, 14), (6.5, 1.6), dict(lift=-1)), ((-1.6, 14), (-4.6 - j.step, 1.6), {})):
        knee = ((hip[0] + foot[0]) / 2 - 2.6, 8)
        bone(c, hip, knee, 1.2, **k)
        bone(c, knee, foot, 1, **k)
        c.limb([foot + (1.5,), (foot[0] - 5, 1, 1.1)], BONE, **k)
        c.dot(foot[0] - 3, 1.4, "#857061")
    # the round shield on the far arm
    e, h = reach(4, 28 + b, j.far[0], 7, j.far[1], 7)
    bone(c, (4, 28 + b), e, 1, lift=-1)
    bone(c, e, h, 1, lift=-1)
    c.ball(h[0], h[1], 8.4, 8.6, BRONZE)
    c.ball(h[0], h[1], 7, 7.2, WOOD, tex=.35, cell=2)
    for d in (30, 90, 150):
        c.carve([polar(h[0], h[1], d, 6.4), polar(h[0], h[1], d + 180, 6.4)], 1)
    c.ball(h[0], h[1], 2.4, col=BRONZE)
    c.line([polar(h[0], h[1], 20, 8), polar(h[0], h[1], 5, 3.4), polar(h[0], h[1], -28, 5.6)], "#1a1218")
    # ribs over a dark hollow
    c.ball(1, 23.4 + b, 6.4, 6.6, ramp("#17131a", "#1d1820", "#261f28", "#312833", "#3c3340"))
    c.limb([(2.4, 14, 1.4), (3.4, 20 + b, 1.4), (3, 29 + b, 1.5)], BONE, lift=-1)
    for i, y in enumerate((27.6, 24.8, 22, 19.4)):
        r = (6.6, 7, 6.4, 5)[i]
        c.curve([(4 + r * .3, y + b, .95), (0, y + .9 + b, .95), (-r + .8, y - .4 + b, 1), (-r + 2, y - 2 + b, .8)], BONE, steps=5)
    c.limb([(-4.6, 28.4 + b, .9), (-4, 20.4 + b, .9)], BONE)
    c.plate([(-5.4, 16.4), (7, 16.8), (6, 12.6), (2, 11.4), (-3.6, 12)], BONE, bevel=1.6)
    c.plate([(-6, 16.6), (7.6, 17), (8.4, 9), (6, 10.4), (4.6, 5 + j.b), (2, 8.6), (-.6, 3.6 + j.b), (-3, 8), (-5.6, 7)], RAGS, bevel=1.6, tex=.3, cell=2)
    c.limb([(-6, 16.4, 1.2), (7.6, 16.8, 1.2)], LEATHER)
    c.ball(-2, 16.4, 1.7, col=BRONZE)
    c.plate([(-4, 31.6 + b), (7, 31.6 + b), (13 + j.b, 22), (10, 23.4), (11 + j.b, 15.6), (7.4, 19), (5, 27 + b)], RAGS, bevel=1.4, lift=-1, tex=.3, cell=2)
    # skull under an old open helm
    hx, hy = -2.4 + j.head[0], 37.4 + b + j.head[1]
    c.limb([(1, 29 + b, 1.4), (hx + 2, hy - 4, 1.4)], BONE)
    c.plate([(hx - 5.6, hy - 3.6 - j.jaw), (hx - 4.8, hy - 6.6 - j.jaw), (hx + .6, hy - 6.6 - j.jaw * .7), (hx + 3.4, hy - 2)], BONE, bevel=1, lift=-1)
    c.ball(hx, hy + .4, 6.8, 6.4, BONE)
    c.ball(hx - 3, hy - 2.6, 4, 2.8, BONE, edge=0)
    for ex in (-5, -.6):
        c.ball(hx + ex + .3, hy - .2, 1.9, 1.9, ramp("#1a1218"), edge=0)
        c.dots([(hx + ex - .2, hy - .2)], g, lit=True)
    c.dots([(hx - 3.2, hy - 2.4), (hx - 3.2, hy - 3.2)], "#1a1218")
    c.line([(hx - 6, hy - 4.2), (hx, hy - 4.4)], "#2c2024")
    c.dots([(hx - 5, hy - 4.2), (hx - 3, hy - 4.2), (hx - 1, hy - 4.2)], "#fbf4dc")
    c.plate([(hx - 7.4, hy + 1.6), (hx - 6, hy + 6), (hx - 1, hy + 8.6), (hx + 5, hy + 6.6), (hx + 7.8, hy + 1), (hx + 7.6, hy - 4.6), (hx + 4.4, hy - 3), (hx + 3.4, hy + 1.6)], BRONZE, bevel=2.2, tex=.25, cell=2)
    c.limb([(hx - 7, hy + 2, 1), (hx + 3.6, hy + 2.2, 1)], BRONZE, lift=1)
    c.plate([(hx - 1, hy + 8), (hx + 1, hy + 13), (hx + 7, hy + 11.6), (hx + 9.6, hy + 5), (hx + 5, hy + 6)], ramp("#3a4a44", "#3f5a50", "#4f7862", "#6b9a78", "#98c49a"), bevel=1.4, tex=.4, cell=2, lift=-1)
    c.shine(hx - 3, hy - .6, 7, g, .28)
    s = (-3, 28 + b)
    e, h = reach(s[0], s[1], j.arm[0], 7.4, j.arm[1], 7)
    sword(c, h, j.arm[2], 23, 3.6, RUSTY, LEATHER, BRONZE, tex=.3, cell=2)
    c.dots(turn(h, j.arm[2], [(11, 1.8), (17, -1.6), (8, -1.8)]), "#1a1218", over=True)
    bone(c, s, e, 1.2)
    bone(c, e, h, 1.1)
    c.ball(h[0], h[1], 2.1, col=BONE)
    c.ball(s[0] + .6, s[1] - .4, 2.8, 2.3, BRONZE)
    if j.hit > .8:
        swoosh(c, (-3, 26), 33, 112, 194, "#d8ffe0", width=3)


RUSTY = ramp("#33292a", "#5e4f48", "#8c7c6c", "#b6a890", "#e0d8bc")

Creature("skeleton", "Skeleton", skeleton, dict(lean=0, dx=0, step=0, head=(0, 0), jaw=0, arm=(-128, 178, 122), far=(-50, -78)),
         dict(lean=-9, dx=2, head=(1, 0), jaw=1, arm=(65, 85, 45), far=(-150, 178)),
         dict(lean=13, dx=-5, step=6, head=(-1.4, -1), jaw=2.4, arm=(174, 188, 200), far=(-40, -70)),
         dict(lean=-13, dx=3, head=(2.4, 1.6), jaw=3, arm=(-70, 0, 55), far=(-120, 160)),
         face=(-19, 18), rim="#7dffb8", wide=26, death="crumble")
