"""Husbandry's barn chores in strip mode (WorkScene.cs; mockups/husbandry-chores): the stablehand and what they work. The places
behind are barn_strip.py; the small clips (anim.py chore_clips, verb "tend") stay as a fallback.

A chore is a job of STAGES goes: a barrow filled, a cart loaded, a basket of eggs, a muddy horse brushed clean, a sheep shorn;
then a new one starts. Per chore:
  "player_<chore>_strip"  the worker, 26 frames (chore_poses.py: 24 of wind-up, the impact, the recovery), WPX px square, their own
                          48 px frame at the bottom left; what they hold (fork, bale, egg, brush, shears) is part of it
  "<chore>_job"           what's worked: FRAMES per stage, one stage after the other, WIDE x 48 in a grid of COLS, standing AT px
                          into the worker's frame. The first 24 frames follow the hands; from the impact on they are played by the
                          clock (WorkScene.JobFrame) and already show the go as done
  "<chore>_burst"         a puff for a click
All are drawn on one canvas CW wide, the worker's frame starting PX in. You are seen at 3x (WorkScene.cs close-scene), where only
the lowest 42 px show."""
import math
import random

from PIL import Image, ImageDraw

from . import arms
from .barn_strip import OAK, bale
from .chore_poses import BURST, IMPACT, RECOVER, bits, lerp, outline, shade

STAGES, CAST = 5, 14
HANDS = RECOVER + 1
FRAMES = HANDS + CAST
CW, PX, WPX = 112, 12, 64
AT, WIDE, COLS = 8, 90, 20  # WorkScene.cs JobAt, JobWide, JobCols
STEEL, HAY, WOOD = (176, 184, 198), (226, 186, 92), (150, 104, 66)
WOOL = (242, 238, 226)
NODES = ("muck_out", "carry_hay", "collect_eggs", "brush_horses", "shear_sheep")
VERBS = tuple(n + "_strip" for n in NODES)
FORK = VERBS[0]  # the one tool with a metal: Husbandry's pitchfork


def blank():
    return Image.new("RGBA", (CW, 48))


def lay(*fns):
    """Each drawn on one layer, outlined as one."""
    im = blank()
    d = ImageDraw.Draw(im)
    for f in fns:
        f(d)
    return outline(im)


def keys(f, ks):
    """The values at frame f between key frames (frame, value...)."""
    for a, b in zip(ks, ks[1:]):
        if f <= b[0]:
            k = (f - a[0]) / (b[0] - a[0])
            return [math.floor(lerp(p, q, k) + 0.5) for p, q in zip(a[1:], b[1:])]
    return list(ks[-1][1:])


def shadow(im, x0, x1):
    ImageDraw.Draw(im).rectangle((x0, 45, x1, 47), fill=(20, 24, 14, 255))


# ---------------------------------------------------------------- the workers

def fork(im, f, steel):
    """The pitchfork, loaded between the heap and the barrow. Returns where the two hands hold it."""
    x0, y0, x1, y1 = keys(f, [(0, 10, 32, 38, 34), (4, 8, 26, 38, 40), (6, 10, 28, 42, 43), (12, 10, 29, 42, 42), (18, 9, 36, 40, 24), (23, 8, 34, 39, 20), (24, 17, 26, 53, 22), (25, 17, 25, 52, 27)])
    n = math.sqrt((x1 - x0) ** 2 + (y1 - y0) ** 2)
    ux, uy, X0, X1 = (x1 - x0) / n, (y1 - y0) / n, x0 + PX, x1 + PX
    im.alpha_composite(lay(lambda d: d.line((X0, y0, X1, y1), fill=WOOD, width=2),
                           lambda d: [d.line((X1 - uy * s, y1 + ux * s, X1 + ux * 7 - uy * s, y1 + uy * 7 + ux * s), fill=steel) for s in (-3, 0, 3)],
                           lambda d: d.line((X1 + uy * 3, y1 - ux * 3, X1 - uy * 3, y1 + ux * 3), fill=steel)))
    if 7 <= f < IMPACT:
        x, y = X1 + ux * 4, y1 + uy * 4 - 2
        im.alpha_composite(lay(lambda d: d.ellipse((x - 5, y - 4, x + 5, y + 3), fill=(112, 82, 50)),
                               lambda d: [d.line((x - 5 + k * 2, y - 3 + k % 3, x - 3 + k * 2, y - 5 + k % 3), fill=HAY) for k in range(5)]))
    return [(math.floor(lerp(x0, x1, q) + 0.5), math.floor(lerp(y0, y1, q) + 0.5)) for q in (0.24, 0.52)]


def hold(im, node, f, steel):
    """What the worker holds at frame f, drawn over them. Returns where the hands are, in the worker's frame."""
    if node == "muck_out":
        return fork(im, f, steel)
    if node == "carry_hay":
        x, y, _ = keys(f, HAUL)
        if 5 <= f < IMPACT:
            im.alpha_composite(lay(lambda d: bale(d, x + PX, y, 13, 8, HAY)))
        return [(x + 1, y - 1), (x + 11, y - 1)] if f < IMPACT else [(x - 2, y + 2), (x + 3, y)]
    if node == "collect_eggs":
        x, y = keys(f, [(0, 32, 26), (6, 39, 19), (9, 44, 20), (17, 44, 20), (21, 37, 17), (23, 33, 24), (24, 32, 29), (25, 32, 27)])
        if 17 <= f < IMPACT:
            im.alpha_composite(lay(lambda d: egg(d, x + PX + 1, y - 4)))
        return [(29, 30), (x, y)]
    if node == "brush_horses":
        x, y = keys(f, [(0, 38, 24), (3, 46, 19), (7, 48, 27), (10, 46, 19), (14, 48, 28), (17, 46, 19), (20, 46, 18), (23, 47, 24), (24, 49, 30), (25, 42, 27)])
        X = x + PX
        im.alpha_composite(lay(lambda d: (d.rectangle((X - 1, y - 3, X + 2, y + 4), fill=(180, 122, 72)), d.line((X + 3, y - 3, X + 3, y + 4), fill=(240, 224, 176)))))
        return [(33, 31), (x - 2, y)]
    x, y = keys(f, [(0, 36, 25), (4, 39, 22), (9, 40, 35), (13, 41, 22), (18, 42, 35), (23, 43, 21), (24, 45, 18), (25, 42, 22)])
    X, s = x + PX, f % 2
    im.alpha_composite(lay(lambda d: d.line((X - 8, y - 1 - s, X + 2, y - 1 - s * 2), fill=STEEL, width=2), lambda d: d.line((X - 8, y + 2 + s, X + 2, y + 2 + s * 2), fill=shade(STEEL, 0.8), width=2)))
    return [(34, 31), (x - 9, y + 1)]


# Carrying Hay: the bale's bottom left, and how far the worker sinks to lift it.
HAUL = [(0, 29, 37, 0), (5, 29, 45, 3), (8, 29, 45, 3), (15, 20, 32, 0), (19, 19, 33, 1), (23, 22, 27, 0), (24, 34, 20, -1), (25, 33, 21, 0)]


def worker(verb, f, body, skin, cloth, steel, bob=0, idle=False):
    """One WPX px frame. body(dy, kneel): draws the worker without arms, dy px lower."""
    node, kneel = NODES[VERBS.index(verb)], verb == VERBS[-1]
    f = 0 if idle else f
    dy = bob + (keys(f, HAUL)[2] if node == "carry_hay" else 1 if node == "muck_out" and 5 <= f < 14 else 0)
    im = blank()
    im.alpha_composite(body(dy, kneel), (PX, 0))
    sx, sy = 17 + PX, 29 + bob + (4 if kneel else 0)
    for hx, hy in hold(im, node, f, steel):
        hx += PX
        if arms.floats(cloth):  # the player: only the hand
            px = arms.hand_pixels(hx, hy, skin, way=(hx - sx, hy - sy))
            im.alpha_composite(lay(lambda d: [d.point(q, fill=c) for q, c in px.items()]))
            continue
        along = lambda t: (sx + (hx - sx) * t, sy + (hy - sy) * t)
        im.alpha_composite(lay(lambda d: d.line((sx, sy, hx, hy), fill=skin, width=2),
                               lambda d: d.line((sx, sy) + along(0.70), fill=cloth, width=3),
                               lambda d: d.line(along(0.58) + along(0.70), fill=arms.tone((cloth, 0.6)), width=3),
                               lambda d: d.rectangle((hx - 1, hy - 1, hx + 1, hy + 1), fill=skin)))
    out = Image.new("RGBA", (WPX, WPX))
    out.alpha_composite(im.crop((PX, 0, PX + WPX, 48)), (0, WPX - 48))
    return out


# ---------------------------------------------------------------- what they work: (f 0-25, n goes done, u seconds since the last landed or None)

def muck(f, n, u):
    im, bx, red = blank(), 66, (190, 70, 52)
    shadow(im, 40, 98)

    def load(d):
        for k in range(n * 5):
            x, y = bx + 4 + k * 7 % 22, 31 - k // 6 * 2 + (k * 7 % 22 > 18)
            d.rectangle((x, y - 1, x + 4, y + 2), fill=[(112, 82, 50), (206, 166, 88), (90, 64, 42)][k % 3])

    def barrow(d):
        d.polygon([(bx, 31), (bx + 31, 31), (bx + 25, 40), (bx + 7, 40)], fill=red)
        d.line((bx, 31, bx + 31, 31), fill=shade(red, 1.35))
        d.line((bx + 8, 40, bx + 24, 40), fill=shade(red, 0.65))
        d.line((bx + 1, 33, bx - 7, 36), fill=WOOD, width=2)
        d.line((bx + 7, 40, bx + 5, 46), fill=(70, 62, 66), width=2)

    def heap(d):
        d.polygon([(42, 46), (46, 40), (52, 36), (57, 39), (63, 46)], fill=(104, 76, 46))
        for k in range(12):
            d.line((44 + k * 19 % 17, 45 - k * 5 % 8, 46 + k * 19 % 17, 44 - k * 5 % 8), fill=(212, 172, 92) if k % 2 else (78, 56, 36))
    im.alpha_composite(lay(load))
    im.alpha_composite(lay(barrow))
    im.alpha_composite(lay(lambda d: (d.ellipse((bx + 20, 37, bx + 29, 46), fill=(74, 66, 70)), d.rectangle((bx + 24, 41, bx + 25, 42), fill=(190, 180, 170)))))
    im.alpha_composite(lay(heap))
    if u is not None and u < 0.5:  # the forkful drops in
        r, d, k = random.Random(5), ImageDraw.Draw(im), u * 14
        for i in range(16):
            x, y = 80 + r.uniform(-9, 9) + r.uniform(-.8, .8) * k, 22 + r.uniform(-3, 3) - r.uniform(0, 1.2) * k + 0.45 * k * k
            if y < 33:
                x, y = int(x), int(y)
                d.rectangle((x, y, x + 1 + i % 2, y), fill=[(112, 82, 50), (226, 186, 100), (90, 64, 42)][i % 3])
    return im


SLOTS = [(62, 32), (76, 32), (90, 32), (69, 24), (83, 24)]  # where the bales stand on the cart


def hay(f, n, u):
    im, flying = blank(), u is not None and u < 0.4
    shadow(im, 42, 108)
    put = lambda x, y: im.alpha_composite(lay(lambda d: bale(d, x, y, 13, 8, HAY)))
    for x, y in SLOTS[:n - 1 if flying else n]:
        put(x, y)
    im.alpha_composite(lay(lambda d: (d.rectangle((60, 33, 105, 36), fill=WOOD), d.line((60, 33, 105, 33), fill=shade(WOOD, 1.4)), d.rectangle((103, 22, 105, 33), fill=OAK))))
    for x in (65, 91):
        im.alpha_composite(lay(lambda d: (d.ellipse((x, 35, x + 11, 46), fill=(120, 80, 50)), d.ellipse((x + 2, 37, x + 9, 44), fill=(66, 46, 36)),
                                          d.line((x + 5, 37, x + 5, 44), fill=WOOD), d.line((x + 2, 40, x + 9, 40), fill=WOOD))))
    put(41, 45)
    if u is None:
        return im
    x, y = SLOTS[n - 1]
    if flying:
        k = min(1, u / 0.36)
        put(int(lerp(48, x, k)), int(lerp(20, y, k) - 8 * math.sin(math.pi * k)))
    elif u < 0.8:
        d, k = ImageDraw.Draw(im), (u - 0.4) * 14
        for i in range(9):
            a, b = int(x + 6 + (i - 4) * (1.5 + k * 0.6)), int(y - 2 - (i % 3) * k * 0.7 + 0.2 * k * k)
            d.rectangle((a, b, a + 1, b), fill=(246, 214, 124))
    return im


def hen(d, x, y, c, up):
    d.ellipse((x, y - 7, x + 11, y + 1), fill=c)
    d.polygon([(x + 8, y - 4), (x + 13, y - 9), (x + 12, y - 1)], fill=shade(c, 0.8))
    d.rectangle((x, y - 11 - up, x + 3, y - 4), fill=c)
    d.rectangle((x + 1, y - 13 - up, x + 3, y - 12 - up), fill=(222, 58, 48))
    d.rectangle((x - 2, y - 9 - up, x - 1, y - 9 - up), fill=(246, 176, 60))
    d.point((x + 1, y - 9 - up), fill=(24, 16, 12))


def egg(d, x, y):
    d.rectangle((x, y, x + 2, y + 3), fill=(250, 240, 220))
    d.point((x + 2, y + 3), fill=(214, 196, 168))
    d.point((x + 1, y - 1), fill=(250, 240, 220))


def eggs(f, n, u):
    im, rx = blank(), 52
    shadow(im, 34, rx + 46)

    def rack(d):
        d.rectangle((rx, 6, rx + 42, 44), fill=(196, 78, 56))
        d.rectangle((rx - 2, 2, rx + 44, 6), fill=(112, 82, 62))
        d.line((rx - 2, 2, rx + 44, 2), fill=(156, 120, 88))
        for y in (9, 27):
            for x in (rx + 2, rx + 23):
                d.rectangle((x, y, x + 17, y + 14), fill=(54, 34, 32))
        for y in (24, 42):
            d.line((rx, y, rx + 42, y), fill=(238, 226, 206))
    im.alpha_composite(lay(rack))
    for i, c in enumerate(((196, 118, 62), (240, 234, 220), (240, 234, 220), (106, 74, 60))):
        x, y = rx + 6 + i % 2 * 21, 22 + i // 2 * 18
        if i == 0:  # lifted off her egg
            y, up = y - (2 if 9 <= f < 21 and f % 4 < 2 else 0), int(6 <= f < 21)
        else:
            up = int((f // 6 + i) % 4 == 0)
        im.alpha_composite(lay(lambda d: hen(d, x, y, c, up)))
        d, y = ImageDraw.Draw(im), 22 + i // 2 * 18
        for k in range(15):
            d.line((x - 3 + k, y, x - 4 + k, y + 1 - k % 3), fill=HAY if k % 2 else shade(HAY, 0.8))
    bx, by = 35, 38
    if u is not None and u < 0.1:
        n -= 1  # still in the hand
    im.alpha_composite(lay(lambda d: d.arc((bx + 1, by - 8, bx + 14, by + 8), 180, 360, fill=(140, 96, 58))))
    im.alpha_composite(lay(lambda d: [egg(d, bx + 2 + k % 3 * 4 + k // 3 * 2, by - 2 - k // 3 * 3) for k in range(n)]))
    im.alpha_composite(lay(lambda d: d.polygon([(bx - 1, by), (bx + 16, by), (bx + 13, by + 7), (bx + 2, by + 7)], fill=(196, 146, 84)),
                           lambda d: [d.line((bx + k, by + 2 + k % 2, bx + k + 1, by + 2 + k % 2), fill=(146, 100, 56)) for k in range(1, 14, 3)],
                           lambda d: d.line((bx - 1, by, bx + 16, by), fill=(226, 180, 112))))
    if u is not None and u < 0.7:  # her feathers settle
        d, k = ImageDraw.Draw(im), u / 0.7
        for i in range(5):
            x, y = int(rx + 6 + i * 4 + 3 * math.sin(k * 7 + i)), int(14 - 6 * math.sin(k * 2.4) + i % 2 * 4 + k * 6)
            d.line((x, y, x + 2, y - 1), fill=(255, 250, 238))
    return im


def horse(d, dip, tail, step):
    c, mane = (164, 100, 56), (62, 38, 30)
    dark = shade(c, 0.72)
    for x, near in ((67, 0), (89, 0), (61, 1), (84, 1)):
        x += step if near else -step
        d.rectangle((x, 32, x + 4, 45), fill=c if near else dark)
        d.rectangle((x - near, 43, x + 4, 46), fill=(50, 36, 32))
        if near:
            d.rectangle((x, 39, x + 4, 42), fill=(240, 230, 214))
    d.line([(92, 20), (96, 24), (97 + tail, 32), (95 + tail, 40)], fill=mane, width=4)
    d.ellipse((57, 17, 78, 36), fill=c)
    d.rectangle((66, 18, 86, 34), fill=c)
    d.ellipse((74, 16, 95, 36), fill=c)
    d.line((64, 35, 88, 35), fill=dark)
    d.line((62, 33, 90, 33), fill=shade(c, 0.86))
    y = dip
    d.polygon([(70, 18), (59, 4 + y), (52, 6 + y), (52, 14 + y), (57, 27), (63, 31)], fill=c)  # neck, head, muzzle, blaze
    d.polygon([(60, 4 + y), (52, 3 + y), (47, 9 + y), (42, 14 + y), (42, 18 + y), (47, 19 + y), (54, 14 + y), (60, 12 + y)], fill=c)
    d.polygon([(42, 14 + y), (45, 12 + y), (47, 18 + y), (43, 18 + y)], fill=(120, 74, 52))
    d.line((51, 4 + y, 47, 10 + y), fill=(244, 236, 222), width=2)
    d.polygon([(55, 4 + y), (56, y), (59, 4 + y)], fill=c)
    d.line([(57, 3 + y), (62, 5 + y), (66, 11 + y // 2), (71, 17)], fill=mane, width=3)
    d.rectangle((50, 9 + y, 51, 9 + y), fill=(24, 16, 12))
    d.point((43, 16 + y), fill=(40, 26, 24))


MUD = [(60, 22), (64, 28), (68, 20), (72, 28), (76, 22)]  # each one HORSE_STEP on, so it comes to the brush
HORSE_STEP, SHEEP_STEP, CUT = 4, 5, 6


def moved(n, u, step):
    """How far along the animal has moved: a step after each go, over half a second (not after the last)."""
    if u is None:
        return n * step
    return (n - 1) * step + (0 if n == STAGES else int(step * min(1, max(0, (u - 0.25) / 0.5))))


def brush(f, n, u):
    ax = -5 - moved(n, u, HORSE_STEP)
    walking = u is not None and n < STAGES and 0.25 < u < 0.75
    coat = lay(lambda d: horse(d, int(f % 12 < 6), (0, 1, 2, 1)[f // 3 % 4], 1 if walking and int(u * 8) % 2 else 0))
    d, px = ImageDraw.Draw(coat), coat.load()
    for i, (x, y) in enumerate(MUD):
        if i >= n:  # still muddy here
            for a, b, w in ((0, 0, 5), (-1, 1, 7), (0, 2, 6), (2, 3, 3), (4, -1, 2)):
                for q in range(w):
                    if px[x + a + q, y + b][3]:
                        px[x + a + q, y + b] = (108, 82, 56, 255)
        else:  # clean: it shines
            d.line((x, y, x + 5, y), fill=(206, 142, 88))
            d.line((x + 1, y - 1, x + 3, y - 1), fill=(232, 178, 122))
    im = blank()
    shadow(im, 58 + ax, 98 + ax)
    im.alpha_composite(coat.crop((-ax, 0, CW, 48)), (0, 0))
    if u is not None and u < 0.7:
        d, k, x, y = ImageDraw.Draw(im), u / 0.7, MUD[n - 1][0] - 5 - (n - 1) * HORSE_STEP, MUD[n - 1][1]
        for i in range(10):
            a = i * 0.63
            X, Y = int(x + 3 + math.cos(a) * (3 + 11 * k)), int(y - 3 + math.sin(a) * (2 + 6 * k) - 7 * k)
            d.rectangle((X, Y, X + (k < 0.5), Y), fill=(206, 178, 134) if i % 2 else (150, 118, 80))
    if n == STAGES and int(u * 6) % 2 == 0:
        d = ImageDraw.Draw(im)
        for x, y in ((70, 14), (58, 24), (80, 20)):
            d.line((x - 2 + ax + 10, y, x + 2 + ax + 10, y), fill=(255, 250, 220))
            d.line((x + ax + 10, y - 2, x + ax + 10, y + 2), fill=(255, 250, 220))
    return im


def shear(f, n, u):
    skin, face = (246, 208, 192), (70, 56, 58)
    done = 31 if n == STAGES else n * CUT + (keys(f, [(0, 0), (6, 0), (23, 5)])[0] if u is None else 0)
    ax, b = 48 - moved(n, u, SHEEP_STEP), int(f % 8 < 3)
    im = blank()
    shadow(im, ax + 1, ax + 40)

    def beast(d):
        for x in (4, 9, 19, 24):
            d.rectangle((ax + x, 38, ax + x + 2, 45), fill=face)
        for x in range(31):
            q = (x - 15) / 15.5
            h, X = math.sqrt(max(0, 1 - q * q)), ax + x
            if x < done:
                d.line((X, int(32 - 6 * h), X, int(33 + 6 * h)), fill=skin)
                d.line((X, int(31 + 6 * h), X, int(33 + 6 * h)), fill=shade(skin, 0.84))
            else:
                puff = 1.4 * math.sin(x * 1.25)
                d.line((X, int(30 - 12 * h - puff * h), X, int(32 + 8 * h + puff * h)), fill=WOOL)
                d.line((X, int(28 + 8 * h), X, int(32 + 8 * h + puff * h)), fill=shade(WOOL, 0.84))
        for k in range(14):
            x, y = 3 + k * 11 % 25, 22 + k * 7 % 14
            if x > done:
                d.arc((ax + x, y, ax + x + 3, y + 3), 180, 360, fill=(206, 198, 184))

    def head(d):
        d.ellipse((ax + 29, 21 + b, ax + 39, 33 + b), fill=face)
        d.rectangle((ax + 35, 27 + b, ax + 41, 32 + b), fill=face)
        d.rectangle((ax + 26, 24 + b, ax + 30, 26 + b), fill=face)
        d.rectangle((ax + 35, 25 + b, ax + 36, 26 + b), fill=(250, 246, 236))
        d.point((ax + 36, 26 + b), fill=(20, 14, 12))
        if n < STAGES:
            d.ellipse((ax + 28, 18 + b, ax + 35, 23 + b), fill=WOOL)
    im.alpha_composite(lay(beast))
    im.alpha_composite(lay(head))
    landed = n - 1 if u is not None and u < 0.6 else n
    im.alpha_composite(lay(lambda d: [d.ellipse((90 + k % 3 * 5 + k // 3 * 2, 39 - k // 3 * 5, 97 + k % 3 * 5 + k // 3 * 2, 46 - k // 3 * 5), fill=shade(WOOL, 1 - k % 2 * 0.06)) for k in range(landed)]))
    if u is not None and u < 0.6:
        k = u / 0.6
        x, y = int(lerp(48 - (n - 1) * SHEEP_STEP + n * CUT, 95, k)), int(20 - 16 * math.sin(math.pi * k) + 18 * k)
        im.alpha_composite(lay(lambda d: [d.ellipse((x + a, y + q, x + a + 6, y + q + 5), fill=WOOL) for a, q in ((-5, 0), (0, -2), (3, 1))]))
    return im


TARGET = dict(zip(NODES, (muck, hay, eggs, brush, shear)))
PUFF = {"muck_out": ([(112, 82, 50), (226, 186, 100)], 36, 38), "carry_hay": ([HAY, (246, 214, 124)], 34, 34), "collect_eggs": ([(255, 250, 238), HAY], 44, 18),
        "brush_horses": ([(206, 178, 134), (150, 118, 80)], 48, 22), "shear_sheep": ([WOOL, (214, 206, 190)], 46, 26)}  # (colours, x and y in the worker's frame)


def frame(node, stage, k):
    """Frame k (0-39) of the job's stage."""
    if k < IMPACT:
        im = TARGET[node](k, stage, None)
    else:
        im = TARGET[node](0, stage + 1, 0.05 if k == IMPACT else 0.16 if k == RECOVER else 0.22 + (k - HANDS) / 12)
    return im.crop((PX + AT, 0, PX + AT + WIDE, 48))


def job(node):
    """The whole job as one sheet, COLS to a row."""
    n = STAGES * FRAMES
    im = Image.new("RGBA", (COLS * WIDE, n // COLS * 48))
    for i in range(n):
        im.paste(frame(node, i // FRAMES, i % FRAMES), (i % COLS * WIDE, i // COLS * 48))
    return im


def burst_clip(node, at):
    """A click's puff, in the 48 px frame that starts `at` px into the worker's."""
    cols, x, y = PUFF[node]
    out = []
    for k in range(BURST):
        im = Image.new("RGBA", (48, 48))
        bits(im, cols, x - at, y, k + 1, 9, 4)
        out.append(im)
    return out
