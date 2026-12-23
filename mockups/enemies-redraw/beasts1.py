"""The first two: goblin and troll."""
import math

from kit import Creature, lerp, ramp
from parts import *

IRON = ramp("#2b2830", "#544f56", "#7f7a7c", "#aca79e", "#ddd6c2")
GOB = ramp("#1d2f22", "#33552c", "#578238", "#86ad4a", "#c2d877")
RAG = ramp("#2b1a1c", "#4c2f28", "#74503a", "#9c7550", "#c49f70")


def goblin_head(c, x, y, skin, ear=0.0, jaw=0.0, eye="#ffe14a"):
    c.plate([(x + 4, y + 1), (x + 15, y + 6 + ear), (x + 6, y - 3)], skin, bevel=1, lift=-1)
    c.ball(x, y, 7.6, 6.2, skin)
    c.ball(x - 1.5, y - 3.4 - jaw * .6, 6, 3.6, skin)
    c.plate([(x + 1, y + 2.5), (x + 13, y + 9.5 + ear), (x + 10, y + 4 + ear), (x + 4, y - 2.5)], skin, bevel=1.2)
    c.plate([(x + 3.5, y + 2), (x + 10.5, y + 7 + ear), (x + 5, y - .8)], ramp("#3a1c26", "#6b3030", "#9c5040", "#b86a50", "#d08a68"), bevel=0, edge=0)
    c.limb([(x - 4, y + .5, 2), (x - 10, y - 1.2, 1.9), (x - 10.5, y - 2.8, 1.4)], skin, lift=0)  # nose
    c.carve([(x - 9, y + 3.2), (x - 4.5, y + 2.4), (x + .5, y + 3.6)], 2)  # brow
    for ex in (-6.2, -1.6):
        c.dots([(x + ex, y + 1.6), (x + ex + 1, y + 1.6)], eye, lit=True)
        c.dot(x + ex, y + .8, "#d98a1c")
    c.line([(x - 7.5, y - 4 - jaw), (x - 3, y - 4.8 - jaw), (x + 2.6, y - 3.4)], "#1a0f12")
    if jaw > .5:
        c.line([(x - 6.5, y - 4.8), (x - 2, y - 5.6)], "#5a1a22")
    c.dots([(x - 6, y - 3.4), (x - 2.4, y - 3.8), (x + .8, y - 3.2)], "#f6eccb")


def goblin(c, j):
    c.shadow = (1, 13)
    b = j.b * .5
    c.body(lean=j.lean, dx=j.dx, pivot=(0, 0))
    leg(c, (3, 9), (5.5, 0), (3, 2.4, 1.8), GOB, knee=2, lift=-1)
    arm(c, (4, 17 + b), (-70, -140), 5, 5, (2.2, 1.8, 1.6), GOB, fist=2.1, lift=-1)
    leg(c, (-1, 9), (-4 - j.step, 0), (3.2, 2.6, 1.9), GOB, knee=2)
    c.plate([(-6, 11), (-5.5, 19 + b), (1, 22 + b), (6.5, 18 + b), (7.5, 10), (6, 5), (3.6, 7), (1.4, 4.4), (-1.4, 6.6), (-4, 4.8), (-6.4, 7)], RAG, bevel=2.2, tex=.18)
    c.limb([(-6, 10.6, 1.3), (7, 11, 1.3)], LEATHER, edge=1)
    c.dots([(-2, 10.6), (-1, 10.6), (-2, 11.5), (-1, 11.5)], "#f1c95a")
    c.ball(5.5, 8.6, 2.6, 2.4, GOLD, lift=-1)  # someone's purse
    c.line([(4.4, 10.6), (6.6, 10.6)], "#3a2318")
    goblin_head(c, -4 + j.head[0], 25 + b + j.head[1], GOB, ear=j.ear + b, jaw=j.jaw)
    c.limb([(-3.4, 19.2 + b, 1.5), (4.6, 19.4 + b, 1.7)], ramp("#8c2f34"), edge=1)  # scarf
    s = (-.5, 17.4 + b)
    e, h = reach(s[0], s[1], j.arm[0], 5.5, j.arm[1], 5.5)
    cleaver(c, h, j.arm[2])
    arm(c, s, j.arm[:2], 5.5, 5.5, (2.5, 2, 1.8), GOB, fist=2.3)
    if j.hit > .8:
        swoosh(c, (-4, 18), 20, 118, 205, "#fff0c0")


def cleaver(c, h, deg):
    c.limb([p + (1.1,) for p in turn(h, deg, [(-3, 0), (5, 0)])], WOOD)
    c.plate(turn(h, deg, [(4, 1.6), (6, 3.6), (15.4, 4.6), (16.6, 1), (15, -1.8), (4, -1.4)]), IRON, bevel=.7, tex=.25, cell=2)
    c.line(turn(h, deg, [(6, -1), (15, -1.2)]), "#e9e2cd")
    c.dots(turn(h, deg, [(9, 3.2), (12.5, 2.6), (7, 1)]), "#8a4a2c")


Creature("goblin", "Goblin", goblin,
         dict(lean=0, dx=0, step=0, head=(0, 0), ear=0, jaw=0, arm=(-128, -172, 150)),
         dict(lean=-9, dx=2, head=(1.5, .5), ear=2, arm=(75, 60, 40)),
         dict(lean=13, dx=-5, step=5, head=(-1, -1), ear=-3, jaw=1.6, arm=(176, 200, 200)),
         dict(lean=-13, dx=3, head=(2, 1), ear=-5, jaw=1.6, arm=(-60, 20, 60)),
         face=(-21, 9), rim="#ffc27a", wide=22)

TROLL = ramp("#1f2a2c", "#37493f", "#5a7050", "#8a9a68", "#c0c68e")
MOSS = ramp("#1c2a18", "#33491f", "#577028", "#88993a", "#bcc860")
HIDE = ramp("#2a1a16", "#48301f", "#6d4c2e", "#957044", "#bd9a62")


def troll(c, j):
    c.shadow = (2, 27)
    b = j.b * .7
    c.body(lean=j.lean, dx=j.dx, pivot=(4, 0))
    leg(c, (9, 18), (13, 0), (7, 5.6, 4.6), TROLL, knee=3, sole=7, high=3, lift=-1, tex=.15)
    arm(c, (9, 40 + b), j.far, 15, 14, (6, 5, 4.4), TROLL, fist=5, lift=-1, tex=.12)
    leg(c, (-3, 18), (-8 - j.step, 0), (7.4, 6, 5), TROLL, knee=3, sole=7.5, high=3.2, tex=.15)
    for x in (-15.5, -12.4):
        c.dot(x - j.step, 1.6, "#d8cfa4")
    # the great bent back, then the belly
    c.ball(8, 36 + b, 17, 15, TROLL, deg=-18, tex=.16)
    c.ball(-1, 26 + b * .5, 13.5, 13, TROLL, tex=.14)
    c.ball(-4, 25 + b * .5, 8, 8.4, ramp("#3a4038", "#59644c", "#868c62", "#aeb07e", "#d8d4a2"), edge=0, tex=.1)
    c.plate([(-14, 18), (12, 18), (14, 11), (8, 8.5), (4, 11), (0, 7), (-5, 10), (-9, 6.5), (-14, 11)], HIDE, bevel=2, tex=.3, cell=2)
    c.limb([(-13, 18.4, 1.7), (13, 18.8, 1.7)], LEATHER)
    c.ball(-2, 17.8, 2.8, 2.6, BONE)  # a skull for a buckle
    c.dots([(-3.6, 18), (-1.4, 18)], "#241816")
    # moss, toadstools and warts on the hump
    c.plate([(-4, 48 + b), (4, 53 + b), (15, 50.5 + b), (22, 42 + b), (23.5, 34 + b), (19, 39 + b), (17, 35 + b), (13, 43 + b), (9, 40.5 + b), (5, 46 + b), (1, 43.6 + b)],
            MOSS, bevel=2, tex=.45, cell=2)
    for x, y in ((12, 52), (17.5, 47.5)):
        c.limb([(x, y - 2 + b, 1), (x + .6, y + 1.6 + b, 1)], BONE)
        c.ball(x + .7, y + 2.6 + b, 2.8, 1.8, ramp("#9c3a2c"))
        c.dot(x, y + 3.2 + b, "#f8e6c4")
    for x, y in ((14, 33), (10, 28), (18, 31), (5, 20)):
        c.ball(x, y + b, 1.2, col=TROLL)
    # head, slung low in front
    hx, hy = -13 + j.head[0], 40 + b + j.head[1]
    c.plate([(hx + 5, hy + 2), (hx + 13, hy + 7), (hx + 7, hy - 3)], TROLL, bevel=1)
    c.ball(hx, hy, 9, 8, TROLL, tex=.1)
    c.ball(hx - 2, hy - 5.5 - j.jaw, 8, 4.6, TROLL, tex=.1)
    c.limb([(hx - 9.5, hy + 2, 1.9), (hx - 4, hy + 3.4, 2), (hx + 2, hy + 2.8, 1.6)], TROLL, lift=0)  # brow
    c.dots([(hx - 7.4, hy + .4), (hx - 6.4, hy + .4), (hx - 1.8, hy + .6), (hx - .8, hy + .6)], "#ffcf3e", lit=True)
    c.dots([(hx - 7.4, hy - .5), (hx - 1.8, hy - .4)], "#8a3a18")
    c.limb([(hx - 5, hy, 1.8), (hx - 9, hy - 2.2, 2.7), (hx - 8.6, hy - 3.4, 2.2)], TROLL, lift=0)  # nose
    c.dot(hx - 9.6, hy - 4, "#1c2422")
    c.line([(hx - 9, hy - 5.6 - j.jaw * .4), (hx - 3, hy - 6.2 - j.jaw * .4), (hx + 4, hy - 4.4)], "#1a1214")
    if j.jaw > 1:
        for q in range(int(j.jaw)):
            c.line([(hx - 8, hy - 6.6 - q), (hx + 1, hy - 6.8 - q)], "#5c1f24")
    for tx in (-7, 1):
        c.limb([(hx + tx, hy - 6.6 - j.jaw, 1.4), (hx + tx - .8, hy - 2.6 - j.jaw * .6, .7)], BONE)
    c.plate([(hx - 3, hy + 6), (hx + 1, hy + 11), (hx + 3, hy + 7.4), (hx + 7, hy + 9.6), (hx + 7, hy + 3), (hx + 2, hy + 5.6)], MOSS, bevel=1, lift=-1)
    # the club arm
    s = (4, 38 + b)
    e, h = reach(s[0], s[1], j.arm[0], 15, j.arm[1], 14)
    club(c, h, j.arm[2])
    arm(c, s, j.arm[:2], 15, 14, (7, 5.6, 5), TROLL, fist=5.6, tex=.14)
    c.limb([p + (1.6,) for p in turn(h, j.arm[1] + 90, [(-4, 3.4), (4, 3.4)])], LEATHER)
    c.carve(turn(h, j.arm[2] + 90, [(-3, -1), (3, -1)]), 1)
    if j.hit > .8:
        swoosh(c, (-4, 34), 46, 105, 188, "#fff0c0", width=5)
        dust(c, -46, n=6, wide=16, size=4)


def club(c, h, deg):
    c.limb([p + (r,) for p, r in zip(turn(h, deg, [(-7, 0), (8, 0), (20, .6), (31, 0)]), (2.2, 2.8, 4.8, 5.8))], WOOD, tex=.35, cell=2)
    for u, v in ((17, 5), (25, -6), (29, 6.2), (21, -5)):
        a, b = turn(h, deg, [(u, v * .7), (u + 1.5, v * 1.45)])
        c.limb([a + (1.5,), b + (.6,)], STEEL)
    c.carve(turn(h, deg, [(12, 1), (27, 2)]), 1)
    c.carve(turn(h, deg, [(16, -2), (24, -1.6)]), 1)


Creature("troll", "Troll", troll,
         dict(lean=0, dx=0, step=0, head=(0, 0), jaw=0, arm=(-118, -98, 197), far=(-75, -115)),
         dict(lean=-8, dx=2, head=(2, 2), jaw=1, arm=(78, 62, 25), far=(-120, -150)),
         dict(lean=12, dx=-6, step=6, head=(-2, -3), jaw=4, arm=(168, 196, 196), far=(-60, -80)),
         dict(lean=-9, dx=4, head=(3, 2), jaw=3, arm=(-100, -140, 135), far=(-40, -60)),
         face=(-27, 25), rim="#fff2c0", wide=52, death="slump",
         limp=dict(lean=16, dx=0, head=(-4, -6), jaw=2, arm=(-95, -110, 176), far=(-80, -90)))
