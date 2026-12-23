"""The Troll Cave: cave hound, troll digger, and Old Mossback at the end of it."""
from .clay import Creature, polar, ramp
from .parts import *

FUR = ramp("#211a22", "#3f3438", "#66564e", "#95816c", "#c9b594")
MANE = ramp("#17121a", "#2a222a", "#42363a", "#5f5048", "#86735f")
PINK = ramp("#4a1620", "#7c2a30", "#ad4a48", "#d07a68", "#eab094")


def cave_hound(c, j):
    c.shadow = (4, 23)
    b, s = j.b * .6, j.stride
    c.body(lean=j.lean, dx=j.dx, dy=j.up, pivot=(6, 8))
    # tail
    t = j.tail + j.b * 1.6
    c.curve([(20, 26, 2.4), (27, 24 + t * .3, 2.8), (33, 27 + t * .7, 3), (37, 34 + t, 1)], MANE, tex=.34, cell=2)
    # far legs
    c.limb([(17, 22, 5), (21 + s * .5, 13, 2.8), (17 + s, 7, 1.8), (18 + s, 2.2, 1.7)], FUR, lift=-1)
    talon(c, 18 + s, 0, FUR, long=3.6, lift=-1)
    c.limb([(-8, 23, 4.4), (-7 - s * .5, 13, 2.7), (-10 - s, 7, 1.8), (-9 - s, 2.2, 1.7)], FUR, lift=-1)
    talon(c, -9 - s, 0, FUR, long=3.6, lift=-1)
    # half starved: a deep chest, a tucked belly, ribs
    c.curve([(-11, 26 + b, 8.6), (-1, 26 + b, 7.6), (9, 27.4 + b, 5.4), (17, 25, 6.4)], FUR, tex=.16, cell=2)
    for x in (-4.6, -1, 2.6, 6):
        c.carve([(x, 29 + b), (x + 1.4, 25 + b), (x + .4, 21.4 + b)], 1)
    c.curve([(-10, 20.4 + b, 2.2), (0, 20.4 + b, 1.8), (9, 23.4 + b, 1.4)], ramp("#4a3c38", "#75624f", "#a08a6a", "#c4ae88", "#e4d4b0"), edge=0)
    # a shaggy ruff down his back, up when he means it
    up = j.wind * 2.4
    ruff = [(-17, 31), (-16.6, 36 + up * .6), (-13.6, 36), (-12.4, 39.4 + up), (-9.6, 36.4), (-7.4, 39.8 + up), (-5, 36), (-2.4, 38.8 + up), (-.4, 35), (2.6, 37.6 + up), (4, 34),
            (7.4, 36 + up * .8), (8.6, 33), (12.4, 34.8 + up * .6), (13.4, 32), (17.6, 33 + up * .4), (19, 29), (14, 29.6), (9, 29), (5, 30.6), (1, 29), (-3, 30.4), (-7, 27), (-10, 29), (-13, 25.4)]
    c.plate([(x, y + b) for x, y in ruff], MANE, bevel=1.4, tex=.34, cell=2)
    # head, low: ears back, one torn
    hx, hy, k = -23 + j.head[0], 31 + b + j.head[1], j.jaw
    c.limb([(-11, 28.6 + b, 7), (hx + 4, hy - .6, 5)], FUR, tex=.14, cell=2)
    c.plate([(hx + 1, hy + 2), (hx + 7, hy + 11), (hx + 7.6, hy + 1)], FUR, bevel=1, lift=-1)
    c.limb([(-13.6, 34 + b, 1.5), (-15.4, 28 + b, 1.7), (-14, 22 + b, 1.5)], LEATHER)  # an iron-studded collar
    for x, y in ((-14.6, 32), (-15.6, 28), (-14.6, 24)):
        c.limb([(x, y + b, 1), (x - 2, y + .4 + b, .5)], STEEL, edge=0, lift=1)
    c.limb([(hx + 1, hy - 2.6, 2.6), (hx - 5, hy - 4 - k, 1.7), (hx - 10, hy - 3.6 - k * 1.6, 1)], FUR)
    if k > 1:
        c.plate([(hx, hy - 1), (hx - 10, hy - 1), (hx - 10, hy - 2.6 - k * 1.2), (hx - 2, hy - 3 - k * .4)], PINK, bevel=1.2)
        for x in (-9.6, -7.2, -4.8):
            c.limb([(hx + x, hy - 3.4 - k * 1.3 - x * .06, .6), (hx + x, hy - 1.6 - k, .4)], BONE, edge=0, lift=1)
    c.ball(hx, hy, 5.8, 5.2, FUR, tex=.1)
    c.limb([(hx - 2, hy, 3.6), (hx - 8, hy - .8, 2.7), (hx - 11.6, hy - 1.2, 1.9)], FUR, edge=0)
    c.line([(hx - 11.6, hy - 3), (hx - 5, hy - 3.4), (hx - 1.4, hy - 2.2)], "#1c1218")
    for x in (-10.8, -8.4, -6, -3.6):
        c.limb([(hx + x, hy - 2.8, .6), (hx + x - .1, hy - 5, .35)], BONE, edge=0, lift=1)
    c.dots([(hx - 13.4, hy), (hx - 12.4, hy), (hx - 13.4, hy - 1), (hx - 12.4, hy + .9)], "#17101a")  # nose
    c.carve([(hx - 9, hy + 1.8), (hx - 6, hy + 1.4)], 1)
    c.line([(hx - 5.4, hy + 3), (hx - 1.4, hy + 3.6)], "#241a20")
    c.dots([(hx - 4.4, hy + 1.8), (hx - 3.4, hy + 1.8), (hx - 2.4, hy + 2.4)], "#ffb93a", lit=True)
    c.dot(hx - 3.4, hy + 2.6, "#fff0b0", lit=True)
    c.plate([(hx - .4, hy + 3), (hx + 1.6, hy + 13), (hx + 3.4, hy + 9.4), (hx + 4.4, hy + 11), (hx + 5.4, hy + 2)], FUR, bevel=1.1)
    c.plate([(hx + 1.2, hy + 4.4), (hx + 2, hy + 9.4), (hx + 3.8, hy + 4)], PINK, bevel=0, edge=0, lift=-1)
    # near legs
    c.limb([(18, 23, 6.4), (23 + s * .4, 12.6, 3.4), (15.6 + s * .8, 7, 2.1), (16.6 + s * .8, 2.4, 1.9)], FUR, tex=.14, cell=2)
    talon(c, 16.6 + s * .8, 0, FUR, long=4.4)
    c.limb([(-10, 23.6 + b, 5.6), (-6 - s * .7, 13.6, 3.2), (-11 - s * 1.5, 7, 2.1), (-10 - s * 1.5, 2.4, 1.9)], FUR, tex=.14, cell=2)
    talon(c, -10 - s * 1.5, 0, FUR, long=4.4)
    c.carve([(-9, 27 + b), (-5.4, 24 + b), (-5, 19 + b)], 1)
    c.carve([(14, 27), (13, 22), (15.4, 18)], 1)
    if j.hit > .8:
        for r in (19, 23, 27):
            swoosh(c, (-16, 26), r, 135, 212, "#fff0c0", width=2)


Creature("cave_hound", cave_hound, dict(lean=0, dx=0, up=0, stride=0, tail=0, head=(0, 0), jaw=0),
         dict(lean=-8, dx=5, stride=-3, tail=5, head=(4, -5), jaw=1.6), dict(lean=13, dx=-8, up=5, stride=7, tail=-7, head=(-4, 1), jaw=4.4),
         dict(lean=-12, dx=4, stride=-3, tail=6, head=(4, 4), jaw=3.4), face=(-38, 14), rim="#ffc27a", wide=40, death="slump",
         limp=dict(lean=5, dx=0, up=0, stride=-7, tail=-9, head=(-3, -13), jaw=2))

DIG = ramp("#2c2a28", "#50503e", "#7c7a54", "#a8a472", "#d4cc98")
CAP = ramp("#2a1c14", "#54381c", "#866028", "#b48a40", "#dcb868")
SMOCK = ramp("#1e2230", "#343e50", "#53647a", "#7d909e", "#aebcc0")


def pick(c, h, deg):
    c.limb([p + (r,) for p, r in zip(turn(h, deg, [(-9, 0), (22, 0)]), (1.6, 1.5))], WOOD, tex=.2, cell=2)
    c.plate(turn(h, deg, [(19.4, 2), (18, 8), (13, 15), (20.6, 9.4), (24, 2.4), (24, -2.4), (21.6, -9), (15.4, -14), (18.6, -7.4), (19.4, -2)]), STEEL, bevel=.9, tex=.14, cell=2)
    c.limb([p + (1.7,) for p in turn(h, deg, [(21.4, -2.4), (21.4, 2.4)])], RUST)


def troll_digger(c, j):
    c.shadow = (2, 19)
    b = j.b * .6
    c.body(lean=j.lean, dx=j.dx, pivot=(2, 0))
    leg(c, (6, 13), (9, 0), (4.8, 3.8, 3), DIG, knee=2.4, sole=5.6, high=2.4, boot=LEATHER, lift=-1)
    # a sack of what he dug, on his back
    c.ball(13, 24 + b, 7.4, 9, HESSIAN, deg=-10, tex=.22, cell=2)
    for x, y, col in ((11, 33, ORE), (15, 32.4, ORE), (13, 34.6, STEEL)):
        c.ball(x, y + b, 2.5, 2.1, col, tex=.2)
    c.limb([(9, 31 + b, 1.2), (18, 30.4 + b, 1.2)], LEATHER)
    leg(c, (-2, 13), (-5 - j.step, 0), (5, 4, 3.2), DIG, knee=2.4, sole=5.8, high=2.6, boot=LEATHER)
    c.ball(3, 23 + b, 10.6, 11, SMOCK, deg=-10, tex=.14)
    c.ball(-1.4, 18.6 + b * .5, 8.6, 7, SMOCK, tex=.12, edge=0)
    c.plate([(-10, 14), (10.6, 13.6), (12, 8), (7, 7), (3, 9), (-1, 6.4), (-6, 8.6), (-10.6, 7)], LEATHER, bevel=1.8, tex=.24, cell=2)  # apron
    c.limb([(-10, 14, 1.3), (11, 14, 1.4)], ROPE)
    c.ball(-4, 13.8, 1.8, 1.7, GOLD)
    c.limb([(7, 32 + b, 1.2), (0, 24 + b, 1.2), (-8, 17.6 + b, 1.1)], LEATHER)  # the sack's strap
    # head: a nose first, then the rest of him
    hx, hy = -8 + j.head[0], 33 + b + j.head[1]
    c.plate([(hx + 4, hy + 1), (hx + 13.4, hy + 3.6), (hx + 6, hy - 3)], DIG, bevel=1)
    c.dots([(hx + 11, hy + 2.4), (hx + 11, hy + 1.4)], "#ecc256")  # an earring
    c.ball(hx, hy, 7.2, 6.8, DIG, tex=.08)
    c.ball(hx - 1.4, hy - 3.6 - j.jaw * .7, 6, 3.6, DIG, tex=.08)
    c.limb([(hx - 6.6, hy + 3.8, 1), (hx - 1, hy + 4.4, 1.1), (hx + 3, hy + 3.8, .9)], DIG, lift=0)  # brow
    for x in (-5.6, -.6):
        c.dots([(hx + x, hy + 2), (hx + x + 1, hy + 2)], "#ffd84a", lit=True)
        c.dots([(hx + x, hy + 1), (hx + x + 1, hy + 1)], "#5a4426")
    c.limb([(hx - 3.4, hy - .4, 1.4), (hx - 7.4, hy - 1.4, 2.4), (hx - 7.6, hy - 2.2, 2.1)], DIG, lift=0)
    c.dot(hx - 8, hy - 2.8, "#2a2420")
    c.line([(hx - 6, hy - 4.2 - j.jaw * .3), (hx - 1, hy - 4.8 - j.jaw * .3), (hx + 3.4, hy - 3.2)], "#1e1614")
    if j.jaw > 1:
        for q in range(int(j.jaw)):
            c.line([(hx - 5, hy - 5 - q), (hx + 1, hy - 5.2 - q)], "#5c1f24")
    c.limb([(hx + .6, hy - 5 - j.jaw, 1.1), (hx, hy - 2.2 - j.jaw * .5, .6)], BONE)
    # the cap, its candle lit
    c.ball(hx + 1.6, hy + 8.4, 7, 4.2, CAP, deg=-8, tex=.12, cell=2)
    c.limb([(hx - 7.6, hy + 7, 1.1), (hx + 1, hy + 6.4, 1.4), (hx + 9, hy + 4.6, 1.2)], CAP, lift=-1)
    c.limb([(hx - 3, hy + 9, 1.8), (hx - 3, hy + 10, 1.8)], RUST)
    c.limb([(hx - 3, hy + 10.8, 1.1), (hx - 3, hy + 12.6, 1.1)], BONE, lift=1)
    fx, fy = hx - 3, hy + 15
    f = (j.frame % 3 - 1) * .5
    c.dots([(fx, fy - 1), (fx, fy), (fx - .9, fy), (fx + .9 * (f > 0), fy + 1), (fx + f * .6, fy + 2)], "#ff9c2c", lit=True, over=False)
    c.dots([(fx, fy - .4), (fx, fy + .6)], "#fff3b0", lit=True, over=False)
    c.shine(fx, fy - 2, 17, "#ff9c2c", .55 + .1 * j.b)
    # both hands on the pick
    s = (1.4, 27 + b)
    e, h = reach(s[0], s[1], j.arm[0], 10, j.arm[1], 9.6)
    grip = turn(h, j.arm[2], [(-6, 0)])[0]
    c.limb([(8, 28 + b, 3.4), ((8 + grip[0]) / 2 + 2, (28 + b + grip[1]) / 2 - 3, 2.8), grip + (2.4,)], DIG, lift=-1)
    pick(c, h, j.arm[2])
    c.ball(grip[0], grip[1], 2.5, col=DIG, lift=-1)
    c.limb([s + (4.4,), e + (3.4,)], SMOCK, tex=.12)
    c.limb([e + (3.2,), h + (2.7,)], DIG, tex=.1)
    c.ball(h[0], h[1], 3.1, col=DIG)
    if j.hit > .8:
        swoosh(c, (-2, 25), 36, 105, 192, "#fff0c0", width=4)
        for i in range(10):  # chips of the floor
            c.spark(-36 + (i * 7) % 17 - 8, 2 + (i * 5) % 12, ("#d9ad55", "#b9bec6", "#fff0c0")[i % 3], .9)
        dust(c, -36, n=4, wide=9, size=3)


HESSIAN = ramp("#33241c", "#5c452c", "#8a6c42", "#b4945e", "#d8bf8c")
ORE = ramp("#1a2036", "#2f3f62", "#4f6c96", "#86a8c8", "#d0e4ee")
ROPE = ramp("#4a3220", "#7a5a34", "#ab8a50", "#d0b274", "#f0dca8")

Creature("troll_digger", troll_digger,
         dict(lean=0, dx=0, step=0, head=(0, 0), jaw=0, arm=(-122, -176, 128)),
         dict(lean=-9, dx=2, head=(1.6, 1), jaw=1, arm=(84, 70, 42)),
         dict(lean=13, dx=-5, step=5, head=(-1, -2), jaw=3, arm=(172, 198, 206)),
         dict(lean=-11, dx=3, head=(2, 1), jaw=3, arm=(-70, -20, 78)),
         face=(-22, 22), rim="#ffc27a", wide=30,
         limp=dict(lean=0, dx=0, head=(-2, -3), jaw=2, arm=(-100, -120, 170)))

OLD = ramp("#1c2830", "#314640", "#51685a", "#7e9478", "#b4c4a0")
HILL = ramp("#16261a", "#2b4a22", "#4a742c", "#7ea23c", "#bcd06a")
TURF = ramp("#231a18", "#42302a", "#644a38", "#8a6a4c", "#b08e68")
CAPS = (ramp("#a83a2e"), ramp("#c8843a"), ramp("#a83a2e"))
FERN = ramp("#1a3420", "#2f5a2c", "#4f8438", "#86b450", "#c8e07c")


def toadstool(c, x, y, tall, r, cap):
    c.limb([(x, y - 1, 1.3), (x + .8, y + tall, 1.1)], BONE)
    c.ball(x + 1, y + tall + r * .3, r, r * .62, cap)
    c.dots([(x + 1 - r * .4, y + tall + r * .5), (x + 1 + r * .3, y + tall + r * .35)], "#f8e6c4")


def fern(c, x, y, long, lean):
    for k in (-1, 0, 1):
        t = polar(x, y, 90 + lean + k * 34, long * (1 - .18 * abs(k)))
        m = polar(x, y, 90 + lean + k * 22, long * .55)
        c.limb([(x, y, .8), m + (1.2,), t + (.5,)], FERN)


def old_mossback(c, j):
    c.shadow = (3, 37)
    b = j.b * .8
    c.body(lean=j.lean, dx=j.dx, pivot=(6, 0))
    leg(c, (14, 20), (19, 0), (9, 7.6, 6), OLD, knee=3.4, sole=9, high=4, lift=-1, tex=.16)
    arm(c, (8, 48 + b), j.far, 20, 19, (8, 6.6, 5.8), OLD, fist=7, lift=-1, tex=.14)
    leg(c, (-3, 20), (-9 - j.step, 0), (9.6, 8, 6.6), OLD, knee=3.4, sole=10, high=4.2, tex=.16)
    for x in (-19.4, -15.8, -12.2):
        c.limb([(x - j.step, 2.6, 1.2), (x - 1 - j.step, 1.2, .9)], BONE, edge=0)
    # the hill he has slept into his own back: earth, then turf, then what grows there
    c.ball(13, 45 + b, 25, 21, TURF, deg=-20, tex=.3)
    c.ball(8, 40 + b, 22, 19, OLD, deg=-16, tex=.16)
    c.ball(-3, 30 + b * .5, 17, 16, OLD, tex=.14)
    c.ball(-7, 28 + b * .5, 10.6, 11, ramp("#39443e", "#5a6a56", "#889078", "#b2b694", "#dcdab4"), edge=0, tex=.1)
    for p in (((-14, 33), (-8, 31), (-2, 33)), ((-14, 26), (-7, 24), (0, 26))):
        c.carve([(x, y + b * .5) for x, y in p], 1)
    c.plate([(-19, 21), (16, 21), (19, 12), (12, 9), (8, 12), (3, 7), (-3, 11), (-8, 6.6), (-13, 10), (-19, 11)], LEATHER, bevel=2.4, tex=.3, cell=2)
    c.limb([(-19, 21.4, 2.1), (18, 22, 2.1)], ROPE, tex=.3, cell=2)
    c.ball(-5, 21, 4, 3.8, GOLD)
    c.ball(-5, 21, 1.8, 1.7, ramp("#8c2f34"))
    turf = [(-10, 56), (-4, 61.6), (6, 66), (18, 66.4), (29, 61), (37, 51), (39, 40), (36, 32), (33, 40), (29.6, 35), (26, 45), (21.6, 40.6), (17, 51), (12.6, 46.6), (8, 54), (3, 50), (-2, 55), (-6, 52)]
    c.plate([(x, y + b) for x, y in turf], HILL, bevel=2.6, tex=.42, cell=2)
    for i, (x, y) in enumerate(((-2, 58), (5, 61), (13, 60), (21, 59), (28, 53), (33, 46), (9, 57), (18, 54))):
        c.dots([(x, y + b), (x + 1, y + 1 + b)], ("#f2e27a", "#e8eef0", "#e07a9a")[i % 3])  # meadow flowers
    fern(c, 1, 62 + b, 7, 18)
    toadstool(c, 23, 62 + b, 3.4, 4.2, CAPS[0])
    toadstool(c, 29, 58 + b, 2.6, 3, CAPS[1])
    toadstool(c, 35.4, 48 + b, 2, 2.6, CAPS[2])
    fern(c, 14, 64 + b, 6, -12)
    for x, y in ((20, 34), (15, 28), (24, 30), (10, 23), (26, 38)):
        c.ball(x, y + b, 1.5, col=OLD)
    # head, slung low in front
    hx, hy, k = -19 + j.head[0], 46 + b + j.head[1], j.jaw
    c.plate([(hx + 7, hy + 2), (hx + 19, hy + 7), (hx + 15, hy + 2.6), (hx + 9, hy - 5)], OLD, bevel=1.2)
    c.ball(hx, hy, 11.6, 10, OLD, tex=.12)
    c.ball(hx - 2, hy - 7 - k, 10.4, 6, OLD, tex=.12)
    # a beard of hanging moss
    c.plate([(hx - 11, hy - 8 - k), (hx - 10, hy - 14 - k), (hx - 7.6, hy - 11.4 - k), (hx - 5, hy - 18 - k + j.b), (hx - 2.4, hy - 13 - k), (hx + 1, hy - 19.4 - k + j.b), (hx + 3.6, hy - 13 - k),
             (hx + 7, hy - 16 - k), (hx + 9, hy - 6), (hx + 2, hy - 9.6 - k), (hx - 5, hy - 10 - k)], HILL, bevel=1.6, tex=.36, cell=2)
    c.limb([(hx - 12, hy + 2.6, 2.4), (hx - 5, hy + 4.4, 2.7), (hx + 3, hy + 3.6, 2.1)], HILL, lift=0, tex=.3, cell=2)  # mossy brows
    for x in (-9.4, -2.4):
        c.dots([(hx + x - 1, hy + .6), (hx + x, hy + .6), (hx + x + 1, hy + .6)], "#ffcf3e", lit=True)
        c.dot(hx + x, hy + 1.4, "#fff3b0", lit=True)
        c.dots([(hx + x - 1, hy - .4), (hx + x, hy - .4), (hx + x + 1, hy - .4)], "#7a3418")
    c.limb([(hx - 6, hy + 1, 2.2), (hx - 11, hy - 2, 3.7), (hx - 10.6, hy - 3.8, 3)], OLD, lift=0, tex=.1)
    c.dots([(hx - 12, hy - 5), (hx - 9.4, hy - 5.2)], "#18221f")
    c.ball(hx - 7.4, hy - .2, 1.1, col=OLD)
    c.line([(hx - 11.4, hy - 7 - k * .4), (hx - 4, hy - 8 - k * .4), (hx + 5, hy - 5.6)], "#161214")
    if k > 1:
        for q in range(int(k)):
            c.line([(hx - 10, hy - 8 - q), (hx + 2, hy - 8.4 - q)], "#5c1f24")
    c.limb([(hx - 9.4, hy - 8.4 - k, 2), (hx - 11, hy - 3 - k * .6, 1.6), (hx - 9.6, hy + .2 - k * .5, .7)], BONE)  # the tusk worth having
    c.limb([(hx + 1.6, hy - 8.4 - k, 1.9), (hx + 1.4, hy - 5 - k * .6, 1.6)], BONE)  # and the broken one
    # the near arm: a fist like a boulder
    s = (4, 47 + b)
    e, h = reach(s[0], s[1], j.arm[0], 20, j.arm[1], 19)
    arm(c, s, j.arm, 20, 19, (9.4, 7.4, 6.6), OLD, tex=.16)
    c.plate([(s[0] - 9, s[1] + 2), (s[0] - 6, s[1] + 9), (s[0] + 3, s[1] + 11), (s[0] + 9, s[1] + 6), (s[0] + 8, s[1] - 2), (s[0] + 4, s[1] + 2), (s[0], s[1] - 4), (s[0] - 4, s[1] + 1)],
            HILL, bevel=2, tex=.42, cell=2)
    for q in (-3, 1.4):
        c.limb([p + (1.5,) for p in turn(polar(e[0], e[1], j.arm[1], 13 + q), j.arm[1] + 90, [(-6, 0), (6, 0)])], ROPE)
    c.ball(h[0], h[1], 8, 7.6, OLD, tex=.16)
    g = polar(h[0], h[1], j.arm[1], 5)
    for v in (-4.6, -1.4, 1.8, 5):
        p = turn(g, j.arm[1], [(0, v)])[0]
        c.ball(p[0], p[1], 2.4, 2.3, OLD)
    if j.hit > .8:
        swoosh(c, (-2, 44), 54, 88, 186, "#fff0c0", width=6)
        dust(c, -44, n=9, wide=26, size=5)
        for i in range(16):  # the floor jumps
            c.spark(-44 + (i * 11) % 47 - 24, 4 + (i * 7) % 23, ("#8a6a4c", "#b9a78c", "#7ea23c", "#fff0c0")[i % 4], .95)


Creature("old_mossback", old_mossback,
         dict(lean=0, dx=0, step=0, head=(0, 0), jaw=0, arm=(-112, -100), far=(-66, -112)),
         dict(lean=-9, dx=3, head=(3, 3), jaw=2, arm=(112, 74), far=(74, 118)),
         dict(lean=19, dx=-8, step=7, head=(-3, 5), jaw=5, arm=(222, 206), far=(214, 198)),
         dict(lean=-8, dx=5, head=(4, 2), jaw=4, arm=(-100, -150), far=(-40, -70)),
         face=(-35, 28), rim="#fff2c0", wide=66, scale=.93, death="slump",
         limp=dict(lean=16, dx=0, head=(-5, -8), jaw=3, arm=(-100, -130), far=(-80, -100)))
