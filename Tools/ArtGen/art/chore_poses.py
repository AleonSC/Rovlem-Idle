"""Farming's chores at work (WorkScene.cs strip mode; mockups/farm-chores): the worker's motion for each job done by hand,
and what they work.

Clips by hand ("weed", "sift", "haul", "sow", "pluck") have WIND frames wound up by the action's progress, then the
impact and the recovery; tilling and mending keep the 7 poses of "harvest" and "build" (WorkScene.Pose reads both kinds).
A target's "work" clip has the same frames as its worker's, so the rail, bucket and sieve move with the hands. "burst"
flies off on each go, over both ("find": the same with a seed, Sift Weeds). "idle" and "hit" are the target alone, for
scenes that only play those (ProfileScreen).
Everything is drawn in the worker's 48 px frame; the target's frame starts AT px in (anim.py TREE_OFFSET), so 48 px
covers x 22-70. A canvas holds both."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw

from . import arms

WIND, IMPACT, RECOVER, FRAMES = 24, 24, 25, 26
AT, CW = 22, 70
TAU = math.tau
INK = (24, 16, 12, 255)
VERBS = {"weed": "pull_weeds", "sift": "sift_weeds", "haul": "gather_water", "sow": "plant_seeds", "pluck": "pick_vegetables"}
NODES = ("pull_weeds", "sift_weeds", "till_soil", "gather_water", "plant_seeds", "mend_fences", "pick_vegetables")
KNEEL = ("weed", "pluck")
SOIL, WEED, ROPE = (112, 74, 48), (142, 196, 84), (222, 198, 150)


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3])


def outline(im):
    a = np.asarray(im).copy()
    m = a[..., 3] > 0
    p = np.pad(m, 1)
    a[(p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~m] = INK
    return Image.fromarray(a, "RGBA")


def layer(*fns):
    im = Image.new("RGBA", (CW, 48))
    d = ImageDraw.Draw(im)
    for fn in fns:
        fn(d)
    return outline(im)


def lerp(a, b, k):
    return a + (b - a) * k


def path(f, keys):
    """The hand's place at frame f between key frames (frame, x, y)."""
    for (f0, x0, y0), (f1, x1, y1) in zip(keys, keys[1:]):
        if f <= f1:
            k = (f - f0) / (f1 - f0)
            return round(lerp(x0, x1, k)), round(lerp(y0, y1, k))
    return keys[-1][1:]


# ---------------------------------------------------------------- the workers

SHAKE = (0, 2, 0, -2)


def sieve_at(f):
    """The sieve's (sideways, up) px at frame f: shaken, then tossed."""
    if f < WIND - 3:
        return SHAKE[f % 4], 0
    return 0, {WIND - 3: -1, WIND - 2: -3, WIND - 1: -5, IMPACT: -6, RECOVER: -3}[f]


def bucket_at(f):
    """The bucket's top: let down empty, then hauled up."""
    if f < 4:
        return (22, 28, 34, 36)[f]
    return 18 if f >= IMPACT else round(lerp(36, 18, (f - 3) / (WIND - 3)))


WEED_HAND = [(0, 12, 19), (2, 18, 28), (5, 29, 37), (8, 31, 37), (14, 30, 36), (20, 29, 35), (23, 28, 34), (24, 27, 24), (25, 19, 16)]
SOW_HAND = [(0, 28, 31), (3, 21, 33), (16, 21, 33), (20, 14, 33), (22, 17, 30), (23, 26, 25), (24, 31, 24), (25, 30, 28)]
PLUCK_HAND = [(0, 32, 26), (4, 27, 33), (8, 30, 36), (20, 30, 36), (23, 30, 34), (24, 30, 27), (25, 34, 22)]


def hands(verb, f):
    """Where the hand (or both) is at frame f, far hand first."""
    if verb == "weed":
        x, y = path(f, WEED_HAND)
        return [(x - (1 if 8 <= f < 22 and f % 4 > 1 else 0), y)]  # tugging
    if verb == "sift":
        dx, up = sieve_at(f)
        return [(28 + dx, 28 + up)]
    if verb == "haul":  # hand over hand down the rope
        a = (f % 8) / 8
        b = (a + 0.5) % 1
        return [(27, 21 + round(11 * b)), (26, 21 + round(11 * a))]
    if verb == "sow":
        x, y = path(f, SOW_HAND)
        return [(x, y + (f % 4 > 1 if 3 < f < 16 else 0))]  # rummaging in the bag
    x, y = path(f, PLUCK_HAND)
    return [(x, y - (1 if 8 <= f < 20 and f % 6 > 3 else 0))]


def lean(verb, f):
    """How far (px) the body sinks into it."""
    if verb == "weed":
        return 1 if 14 <= f < WIND else 0
    if verb == "haul":
        return 1 if f % 8 > 3 and f < WIND else 0
    return 1 if verb == "pluck" and 8 <= f < WIND else 0


def pulled(d, x, y, back):
    s = -1 if back else 1
    for dx in (-3, 0, 3):
        d.line((x, y, x + (dx + 2) * s, y - 9 + abs(dx)), fill=(164, 214, 100) if dx == 0 else WEED)
    for dx in (-2, 0, 2):
        d.line((x, y, x + dx, y + 6), fill=(222, 196, 150))
    d.rectangle((x - 1, y + 3, x + 1, y + 4), fill=SOIL)


def worker(verb, f, body, skin, cloth, bob=0, idle=False):
    """One 48 px frame. body(dy): draws the worker without arms, dy px lower (kneeling when the job is on the ground)."""
    im = Image.new("RGBA", (CW, 48))
    f = 6 if idle else f
    im.alpha_composite(body(bob + (0 if idle else lean(verb, f)), verb in KNEEL), (0, 0))
    if verb == "sow":
        im.alpha_composite(layer(lambda d: d.line((10, 27, 20, 34), fill=(108, 72, 46)),
                                 lambda d: d.ellipse((15, 32, 24, 40), fill=(214, 188, 140)),
                                 lambda d: d.line((16, 33, 23, 33), fill=(240, 220, 160))))
    if verb == "haul" and not idle:
        d = ImageDraw.Draw(im)
        d.line((43, 12, 27, 20), fill=ROPE)
        d.line((27, 20, 25, 42), fill=ROPE)
        d.line((23, 43, 29, 43), fill=ROPE)
    spots = {"weed": [(26, 38)], "sift": [(28, 28)], "haul": [(24, 36)], "sow": [(21, 33)], "pluck": [(25, 36)]}[verb] if idle else hands(verb, f)
    if verb == "weed" and not idle and (f >= IMPACT or f == 0):
        x, y = spots[-1]
        im.alpha_composite(layer(lambda d: pulled(d, x, y, f != IMPACT)))
    sx, sy = 17, 29 + bob + (4 if verb in KNEEL else 0)
    for hx, hy in spots:
        if arms.floats(cloth):  # the player: only the hand
            px = arms.hand_pixels(round(hx), round(hy), skin, way=(hx - sx, hy - sy))
            im.alpha_composite(layer(lambda d: [d.point(q, fill=col) for q, col in px.items()]))
            continue
        along = lambda t: (sx + (hx - sx) * t, sy + (hy - sy) * t)
        im.alpha_composite(layer(lambda d: d.line((sx, sy, hx, hy), fill=skin, width=2),
                                 lambda d: d.line((sx, sy) + along(0.70), fill=cloth, width=3),
                                 lambda d: d.line(along(0.58) + along(0.70), fill=arms.tone((cloth, 0.6)), width=3),
                                 lambda d: d.rectangle((hx - 1, hy - 1, hx + 1, hy + 1), fill=skin)))
    return im.crop((0, 0, 48, 48))


# ---------------------------------------------------------------- what they work

def shadow(im, x0, x1):
    ImageDraw.Draw(im).rectangle((x0, 46, x1, 47), fill=(20, 24, 14, 255))


def soil(d, x0, x1, c=SOIL):
    d.polygon([(x0 + 2, 38), (x1 - 2, 38), (x1, 45), (x0, 45)], fill=c)
    for y in (40, 43):
        d.line((x0 + 2, y, x1 - 2, y), fill=shade(c, 0.78))
    d.line((x0, 45, x1, 45), fill=(166, 116, 72))


def tuft(d, x, y, h, c=(126, 184, 76)):
    d.line((x, y, x - 3, y - h + 2), fill=shade(c, 0.8))
    d.line((x, y, x + 3, y - h + 3), fill=shade(c, 0.9))
    d.line((x, y, x, y - h), fill=c)
    d.line((x + 1, y - 2, x + 1, y - h + 2), fill=shade(c, 1.2))


VEG = [((140, 200, 96), (104, 160, 74)), ((236, 138, 48), (190, 98, 36)), ((214, 122, 66), (166, 86, 48))]


def ball(d, x, y, c, r=4):
    d.ellipse((x - r, y - r + 1, x + r, y + r - 1), fill=c[1])
    d.ellipse((x - r, y - r + 1, x + r - 2, y + r - 2), fill=c[0])
    d.point((x - 1, y - 2), fill=shade(c[0], 1.25))
    d.point((x, y - r), fill=(86, 134, 58))


def weeds(f, sway):
    im = Image.new("RGBA", (CW, 48))
    shadow(im, 24, 58)

    def draw(d):
        soil(d, 23, 59)
        for i, (x, h) in enumerate(((43, 9), (50, 11), (56, 8))):
            tuft(d, x + ((sway or 0) if i % 2 else 0), 40, h)
        if 3 <= f < WIND:  # the next one, straining as it's pulled
            tuft(d, 32 - (1 if f >= 8 and f % 4 > 1 else 0) - (1 if f > 18 else 0), 41, min(10, 3 + (f - 3) * 2) + (f > 18), WEED)
        else:
            d.rectangle((30, 40, 35, 41), fill=(70, 44, 30))
    im.alpha_composite(layer(draw))
    return im


def sieve(f, sway):
    im = Image.new("RGBA", (CW, 48))
    shadow(im, 26, 56)
    dx, up = sieve_at(f)

    def box(d):
        d.rectangle((27, 38, 53, 45), fill=(168, 118, 72))
        d.line((27, 38, 53, 38), fill=(206, 158, 100))
        d.line((27, 42, 53, 42), fill=(126, 84, 52))
        d.rectangle((29, 36, 51, 37), fill=(142, 152, 84))
    im.alpha_composite(layer(box))
    d = ImageDraw.Draw(im)
    r = random.Random(4)
    for _ in range(12):  # chaff falling through
        x, ph = r.randint(31, 49), (f / 8 + r.random()) % 1
        c = r.choice([(214, 200, 130), (150, 170, 90)])
        if sway is None:
            d.point((x + dx, 28 + int(ph * 8)), fill=c)

    def rim(d):
        x0, y0, rr = 26 + dx, 26 + up, random.Random(9)
        hop = {IMPACT: 5, WIND - 1: 2, RECOVER: 2}.get(f, 0)
        for j in range(11):
            x = x0 + 3 + j * 2
            d.line((x, y0 - hop, x + rr.randint(-2, 2) + (sway or 0) * (j % 2), y0 - hop - rr.randint(3, 7)),
                   fill=rr.choice([(124, 168, 78), (152, 160, 86), (96, 134, 62)]))
        d.rectangle((x0, y0, x0 + 26, y0 + 3), fill=(176, 122, 72))
        d.line((x0, y0, x0 + 26, y0), fill=(214, 164, 104))
        for j in range(2, 26, 2):
            d.point((x0 + j, y0 + 3), fill=(226, 212, 176))
    im.alpha_composite(layer(rim))
    return im


def furrows(f, sway):
    im = Image.new("RGBA", (CW, 48))
    shadow(im, 26, 60)

    def draw(d):
        soil(d, 25, 61, (142, 104, 70))
        for j in range(4):
            x = 58 - j * 6
            d.polygon([(x - 4, 45), (x - 3, 37), (x, 36), (x + 2, 45)], fill=(104, 66, 42))
            d.line((x - 3, 37, x, 36), fill=(150, 104, 66))
    im.alpha_composite(layer(draw))
    return im


def well(f, sway):
    im = Image.new("RGBA", (CW, 48))
    shadow(im, 30, 60)
    by = bucket_at(f)

    def draw(d):
        for x in (32, 57):
            d.rectangle((x, 10, x + 1, 34), fill=(136, 92, 58))
        d.rectangle((31, 12, 59, 13), fill=(156, 108, 68))
        d.ellipse((42, 10, 47, 15), fill=(112, 116, 124))
        d.line((45, 14, 45, by), fill=ROPE)
        x = sway or 0
        d.polygon([(41 + x, by), (50 + x, by), (49 + x, by + 7), (42 + x, by + 7)], fill=(168, 116, 70))
        d.line((41 + x, by, 50 + x, by), fill=(140, 206, 236) if f > 3 else (96, 62, 40))
        d.line((41 + x, by + 3, 50 + x, by + 3), fill=(112, 116, 124))
        d.rectangle((30, 33, 60, 45), fill=(140, 136, 130))
        d.rectangle((29, 32, 61, 34), fill=(176, 172, 164))
        for j, y in enumerate((37, 41)):
            d.line((30, y, 60, y), fill=(104, 100, 98))
            for bx in range(33 + j * 4, 60, 8):
                d.line((bx, y - 3, bx, y), fill=(104, 100, 98))
        d.polygon([(27, 9), (36, 1), (54, 1), (63, 9)], fill=(170, 78, 56))
        d.line((36, 1, 54, 1), fill=(214, 116, 84))
        d.line((31, 6, 59, 6), fill=(136, 58, 44))
    im.alpha_composite(layer(draw))
    d = ImageDraw.Draw(im)
    for j in range(4):  # drips off the full bucket
        y = by + 8 + (f + j * 2) % 6
        if f > 6 and sway is None and y < 32:
            d.point((43 + j * 2, y), fill=(168, 220, 242))
    return im


def seedbed(f, sway):
    im = Image.new("RGBA", (CW, 48))
    shadow(im, 28, 62)

    def draw(d):
        soil(d, 27, 63)
        for j, x in enumerate((33, 40, 47, 54, 60)):
            grown = 0 if f >= WIND else max(0, min(3, int(f / 6) - j % 2))
            d.point((x, 39), fill=(74, 46, 32))
            if grown > 0:
                d.line((x, 38, x, 39 - grown), fill=(126, 186, 78))
            if grown > 1:
                d.point((x - 1, 38 - grown), fill=(156, 210, 98))
                d.point((x + 1, 38 - grown), fill=(156, 210, 98))
    im.alpha_composite(layer(draw))
    return im


def fence(f, sway):
    """f: a pose of "build". The rail is level from the blow until the next lift, then the next one hangs loose."""
    im = Image.new("RGBA", (CW, 48))
    shadow(im, 28, 62)
    drop = (0, 5, 5, 5, 4, 0, 0)[f]

    def draw(d):
        c = (172, 120, 76)
        for x in (31, 45, 59):
            d.rectangle((x - 2, 22, x + 1, 45), fill=shade(c, 0.85))
            d.line((x - 2, 22, x - 2, 45), fill=shade(c, 1.1))
            d.line((x - 1, 21, x, 21), fill=shade(c, 1.2))
        d.rectangle((29, 37, 61, 39), fill=c)
        d.polygon([(29, 27), (61, 27 + drop), (61, 30 + drop), (29, 30)], fill=(214, 164, 106))
        d.line((29, 27, 61, 27 + drop), fill=(238, 196, 138))
        d.point((31, 28), fill=(70, 70, 78))
        if drop == 0:
            d.point((45, 28), fill=(70, 70, 78))
    im.alpha_composite(layer(draw))
    return im


def patch(f, sway):
    im = Image.new("RGBA", (CW, 48))
    shadow(im, 24, 64)

    def bed(d):
        soil(d, 24, 45)
        ball(d, 40, 37, VEG[1])
        if 5 <= f < WIND:
            ball(d, 32, 37 - (1 if 8 <= f < 20 and f % 6 > 3 else 0), VEG[0], min(4, f - 3))
        else:
            d.rectangle((29, 39, 35, 40), fill=(74, 46, 32))
    im.alpha_composite(layer(bed))

    def box(d):
        for j in range(5):
            ball(d, 50 + j * 3, 33 + j % 2 * 2, VEG[(j * 2) % 3], 3)
        d.rectangle((47, 36, 64, 45), fill=(184, 132, 80))
        for y in (36, 41):
            d.line((47, y, 64, y), fill=(218, 168, 110))
            d.line((47, y + 3, 64, y + 3), fill=(134, 90, 56))
    im.alpha_composite(layer(box))
    return im


# ---------------------------------------------------------------- what flies off

BURST = 9  # frames at WorkScene.TargetHitFps


def bits(im, cols, cx, cy, k, n, seed, up=1.9):
    r = random.Random(seed)
    d = ImageDraw.Draw(im)
    for i in range(n):
        vx, vy = r.uniform(-1.5, 1.5), -r.uniform(0.8, up)
        x, y = int(cx + vx * k * 1.6), int(cy + vy * k * 1.8 + 0.28 * k * k)
        if y < 46:
            d.rectangle((x, y, x + (i % 3 == 0), y), fill=cols[i % len(cols)])


def burst(node, k, find=False):
    """What flies off k frames after the action lands, alone on the canvas."""
    im = Image.new("RGBA", (CW, 48))
    d = ImageDraw.Draw(im)
    if node == "pull_weeds":
        bits(im, [SOIL, (150, 106, 68), WEED], 32, 38, k + 1, 10, 1)
    elif node == "sift_weeds":
        bits(im, [(124, 168, 78), (152, 160, 86), (214, 200, 130)], 39, 22, k + 1, 8, 4, 1.6)
        if find:  # a seed drops out, shining
            y = min(35, 24 + k * 2)
            d.rectangle((41, y, 42, y + 1), fill=(255, 232, 150))
            if k in (3, 4, 5, 6):
                d.line((39, y, 44, y), fill=(255, 250, 214))
                d.line((41, y - 2, 41, y + 3), fill=(255, 250, 214))
    elif node == "till_soil":
        bits(im, [(104, 66, 42), (150, 104, 66), (84, 52, 34)], 36, 38, k + 1, 13, 3, 2.3)
    elif node == "gather_water":
        bits(im, [(140, 206, 236), (230, 246, 252), (92, 164, 210)], 45, 19, k + 1, 14, 5, 2.0)
    elif node == "plant_seeds":  # a fan of seeds landing along the row
        for j in range(11):
            u = min(1, (k + 1) / 7 + j % 3 * 0.05)
            x, y = int(31 + j * 2.9 * u), int(24 - 7 * math.sin(math.pi * u) + 15 * u * u) - (j * 5 % 7) * (u < 1)
            d.rectangle((x, y, x + j % 2, y), fill=[(246, 226, 158), (214, 176, 104)][j % 2])
    elif node == "mend_fences":
        if k < 3:
            for dx, dy in ((0, -3), (3, -2), (-3, -2), (4, 1)):
                q = 1.4 + k * 0.4
                d.line((33 + dx, 27 + dy, int(33 + dx * q), int(27 + dy * q)), fill=(255, 240, 170))
        bits(im, [(232, 190, 130), (255, 236, 160)], 33, 27, k + 1, 7, 6)
    else:  # the cabbage tossed into the crate
        bits(im, [SOIL, (126, 184, 76)], 32, 37, k + 1, 7, 8)
        if k < 7:
            u = k / 6
            x, y = round(34 + 22 * u), round(21 - 12 * math.sin(math.pi * min(1, u * 1.1)) + 11 * u)
            im.alpha_composite(layer(lambda q: ball(q, x, y, VEG[0])))
    return im


TARGET = dict(pull_weeds=weeds, sift_weeds=sieve, till_soil=furrows, gather_water=well, plant_seeds=seedbed,
              mend_fences=fence, pick_vegetables=patch)


def target_clips(node):
    """The node's clips, in the target's frame."""
    draw, poses = TARGET[node], 7 if node in ("till_soil", "mend_fences") else FRAMES
    land, rest = poses - 2, 1 if poses == 7 else 12
    crop = lambda im: im.crop((AT, 0, AT + 48, 48))

    def hit(k):
        im = draw((land, land, land + 1, land + 1, 0, 0, 1, 2, 3)[k] if poses > 7 else (land, land, land + 1)[min(k, 2)], None)
        im.alpha_composite(burst(node, k))
        return crop(im)
    clips = {"idle": [crop(draw(rest, s)) for s in (0, 1, 0, -1)],
             "hit": [hit(k) for k in range(BURST)],
             "work": [crop(draw(f, None)) for f in range(poses)],
             "burst": [crop(burst(node, k)) for k in range(BURST)]}
    if node == "sift_weeds":
        clips["find"] = [crop(burst(node, k, True)) for k in range(BURST)]
    return clips
