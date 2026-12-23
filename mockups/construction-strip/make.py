"""Mockup: Construction's animation bar as a living strip: one builder's yard, your house going up behind it (yard.py).
From the repo's root: python3 mockups/construction-strip/make.py [1-7]: just those pictures. The game reads none of it."""
import functools
import math
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image, ImageDraw

OUT = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = ["mockups/farm-chores", "Tools/ArtGen"]
import anim  # noqa: E402
import make as m  # noqa: E402  the farm chores' sheet helpers
from art import arms  # noqa: E402
from art import thief_strip as ts  # noqa: E402
from art.chore_poses import INK, lerp, outline, shade  # noqa: E402
from art.construction import WOODS  # noqa: E402
from art.forge import heat_col  # noqa: E402
from artgen import hexc  # noqa: E402

import yard  # noqa: E402  adds the yard to thief_strip

op = functools.lru_cache(None)(lambda p: Image.open("Assets/Resources/Art/%s.png" % p).convert("RGBA"))
CW, PX, BX, STEPS, TAU = 112, 12, 18, 12, math.tau  # a lane's canvas, the lane's left and the worker's frame on it, the hands' loop (a second)
MID, BASE, PILE = 65, 41, 86  # the work's middle and foot, the pile's left
STEEL, HAFT, PALE = (188, 198, 214), (150, 100, 58), (222, 180, 120)
SKY = {"night": 1, "dusk": .7, "dawn": .45, "day": .2}

# id: name, how it's worked, item, seconds, its wood (planks and what it's framed in)
JOBS = {
    "plank_oak": ("Oak Plank", "saw", "plank_oak", 2.4, "oak"),
    "plank_elderwood": ("Elderwood Plank", "saw", "plank_elderwood", 2.4, "elderwood"),
    "brick": ("Brick", "mould", "brick", 2.4, "normal"),
    "window_pane": ("Window Pane", "roll", "window_pane", 2.4, "normal"),
    "wooden_stool": ("Wooden Stool", "join", "wooden_stool", 3.3, "normal"),
    "oak_bookshelf": ("Oak Bookshelf", "join", "oak_bookshelf", 5.5, "oak"),
    "oak_door": ("Oak Door", "join", "oak_door", 6.0, "oak"),
    "four_poster_bed": ("Four-Poster Bed", "join", "four_poster_bed", 9.5, "maple"),
    "elder_wardrobe": ("Elder Wardrobe", "join", "elder_wardrobe", 8.0, "elderwood"),
    "great_hearth": ("Great Hearth", "lay", "great_hearth", 12.0, "normal"),
    "hill_painting": ("Hill Painting", "paint", "hill_painting", 3.8, "willow"),
    "golden_statue": ("Golden Statue", "paint", "golden_statue", 5.5, "normal"),
    "repair_roof": ("Fix the roof", "join", "repair_roof", 6.0, "normal"),
}


def rgb(h):
    return tuple(hexc(h)[:3])


def lay(*fns):
    im = Image.new("RGBA", (CW, 48))
    d = ImageDraw.Draw(im)
    for f in fns:
        f(d)
    return outline(im)


def keys(f, ks):
    """The values at loop frame f between key frames (frame, value...)."""
    for a, b in zip(ks, ks[1:]):
        if f <= b[0]:
            k = (f - a[0]) / (b[0] - a[0])
            return [round(lerp(p, q, k)) for p, q in zip(a[1:], b[1:])]
    return list(ks[-1][1:])


@functools.lru_cache(None)
def body(who, dy):
    return anim.render48(anim.player_pose(0, dy, who, None, "harvest", arm=False))


def hand(im, who, x, y, far=False, way=(1, 0)):
    """A floating hand at canvas x, y."""
    px = arms.hand_pixels(x, y, hexc(anim.LOOKS[who]["skin"]), way=way, far=far)
    im.alpha_composite(lay(lambda d: [d.point(q, fill=c) for q, c in px.items()]))


def shadow(im, x0, x1):
    ImageDraw.Draw(im).rectangle((x0, 45, x1, 47), fill=(20, 24, 14, 255))


def art(name):
    return op(("Nodes/" if name.startswith("repair") else "Items/") + name)


@functools.lru_cache(None)
def sprite(name):
    a = np.asarray(art(name)).copy()
    a[a[..., 3] < 200] = 0  # its painted shadow
    a = Image.fromarray(a, "RGBA")
    return a.crop(a.getbbox())


def wood_of(job):
    bark, face = (rgb(c) for c in WOODS[JOBS[job][4]])
    return bark, face


# ---------------------------------------------------------------- the work, in five steps

def edge(mask, n):
    p = np.pad(mask, n)
    core = mask.copy()
    for dy in range(-n, n + 1):
        for dx in range(-n, n + 1):
            core &= p[n + dy:p.shape[0] - n + dy, n + dx:p.shape[1] - n + dx]
    return mask & ~core


@functools.lru_cache(None)
def built(job, s):
    """The piece after s of 5 steps (5: finished), at its own size: made from the item's own sprite, so a new recipe needs
    no drawing. join: posts, the whole frame, boards up it, then its colours. lay: course by course. paint: primer, then paint."""
    _, kind, item, _, _ = JOBS[job]
    im = sprite(item)
    if s >= 5:
        return im
    a = np.asarray(im).copy()
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    on = a[..., 3] > 0
    lum = a[..., :3].astype(float) @ (.3, .59, .11)
    ink = lum < 46
    bark, face = wood_of(job)
    out = a.copy()
    if kind == "join":
        raw = np.array(face) * np.clip(.62 + lum / 330, .6, 1.12)[..., None]
        raw[(yy % 5 == h % 5)] *= .8  # boards
        raw = np.where(ink[..., None], np.array(INK[:3]), np.clip(raw, 0, 255))
        frame = edge(on, 3)
        studs = on & ((abs(xx - w // 2) < 1.2) | (abs((h - yy) - (xx + 2) * h / w) < 1.3))
        bare = frame | studs
        post = np.array(shade(face, .92)) * np.where(edge(on, 1), .5, 1)[..., None]
        post = np.where((frame & ~edge(on, 1) & (xx < w // 2))[..., None], np.array(shade(face, 1.12)), post)
        top = (.42, 1, 1, 1, 1)[s] * h
        out[..., :3] = np.clip(post, 0, 255)
        out[..., 3] = np.where(bare & (h - yy <= top), 255, 0)
        up = (0, 0, .55, 1, 1)[s] * h
        fill = on & (h - yy <= up)
        out[fill, :3], out[fill, 3] = raw[fill].astype(np.uint8), 255
        done = on & (h - yy <= (.55 * h if s == 4 else 0))
        out[done] = a[done]
    elif kind == "lay":
        fire = (a[..., 0] > 200) & (a[..., 2] < 130) & (yy > h * .4)  # not lit yet
        a[fire, :3] = (52, 40, 40)
        cut = h - round(h * (.12, .34, .55, .76, .9)[s])
        out = a.copy()
        out[yy < cut] = 0
        out[(yy == cut) & on, :3] = (226, 218, 204)  # wet mortar
        out[(yy == cut + 1) & on & (xx % 5 != 0), :3] = (190, 182, 170)
    else:
        prime = np.array((214, 206, 192) if item != "golden_statue" else (190, 186, 184)) * np.clip(.55 + lum / 300, .55, 1.08)[..., None]
        out[..., :3] = np.where(ink[..., None], a[..., :3], np.clip(prime, 0, 255))
        r = np.random.RandomState(4).randint(-1, 2, w)
        wet = on & (yy < h * (0, .24, .48, .7, .88)[s] + r[None, :])
        out[wet] = a[wet]
    return Image.fromarray(out.astype(np.uint8), "RGBA")


def stand(kind, job):
    """What the piece stands on, on the lane's canvas."""
    w = sprite(JOBS[job][2]).width
    x0, x1 = MID - max(11, w // 2 + 1), MID + max(11, w // 2 + 1)
    wd = (158, 108, 66)
    if job == "hill_painting":  # an easel
        return lay(lambda d: (d.line((MID, 6, MID, 40), fill=wd, width=2), d.line((MID - 2, 8, x0 - 1, 45), fill=wd, width=2), d.line((MID + 3, 8, x1, 45), fill=shade(wd, .8), width=2),
                              d.rectangle((x0 - 1, 32, x1, 33), fill=shade(wd, 1.2))))
    return lay(lambda d: ([d.rectangle((q, 44, q + 3, 46), fill=shade(wd, .7)) for q in (x0 + 1, x1 - 4)],
                          d.rectangle((x0 - 1, BASE, x1 + 1, BASE + 2), fill=wd), d.line((x0 - 1, BASE, x1 + 1, BASE), fill=shade(wd, 1.35)), d.line((x0 - 1, BASE + 2, x1 + 1, BASE + 2), fill=shade(wd, .8))))


def foot(job):
    return 32 if job == "hill_painting" else BASE


# ---------------------------------------------------------------- how each is worked: (lane, what glows on it, its light)

def layers():
    return Image.new("RGBA", (CW, 48)), Image.new("RGBA", (CW, 48))


def burst(d, x, y, p, cols, n=9, seed=1, up=2.2):
    """Chips off a blow, p frames after it."""
    r = random.Random(seed)
    for i in range(n):
        a, v = r.uniform(-math.pi * 1.05, .1), r.uniform(.8, up)
        q = p + .7
        X, Y = x + math.cos(a) * v * q, y + math.sin(a) * v * q * .9 + .22 * q * q
        if Y < 46:
            d.point((X, Y), fill=cols[i % len(cols)])
            if i % 3 == 0:
                d.point((X + 1, Y), fill=cols[i % len(cols)])


def saw(job, who, p, k, t, busy):
    """A log on trestles, ripped into boards: the blade goes down through it stroke by stroke, and along it with the action."""
    bark, face = wood_of(job)
    im, glow = layers()
    cut = 55 + round(p * 17)
    shadow(im, 46, 88)
    wd = (158, 108, 66)
    im.alpha_composite(lay(lambda d: [(d.line((q - 5, 45, q + 1, 35), fill=shade(wd, .8), width=2), d.line((q + 5, 45, q - 1, 35), fill=wd, width=2), d.line((q - 3, 41, q + 3, 41), fill=shade(wd, .7))) for q in (54, 79)]))

    def log(d):
        d.rectangle((48, 27, 85, 34), fill=bark)
        d.line((48, 28, 85, 28), fill=shade(bark, 1.4)), d.line((48, 34, 85, 34), fill=shade(bark, .7))
        for q in range(cut + 4, 84, 7):
            d.line((q, 30 + q % 3, q + 3, 30 + q % 3), fill=shade(bark, .72))
        d.rectangle((84, 27, 87, 34), fill=face), d.rectangle((85, 29, 86, 32), fill=shade(face, .78))
    im.alpha_composite(lay(log))
    d = ImageDraw.Draw(im)
    if cut > 50:  # behind the blade it is boards already
        d.rectangle((48, 26, cut, 34), fill=face)
        d.line((48, 26, cut, 26), fill=shade(face, 1.22))
        for y in (29, 32):
            d.line((48, y, cut, y), fill=INK)
            d.line((48, y + 1, cut, y + 1), fill=shade(face, 1.16))
        d.line((47, 26, 47, 34), fill=INK), d.line((48, 25, cut, 25), fill=INK)
        for q in range(51, cut - 2, 6):
            d.line((q, 28, q + 2, 28), fill=shade(face, .82)), d.line((q + 2, 34, q + 4, 34), fill=shade(face, .82))
    stroke = 4 * math.sin(k / STEPS * TAU * 2)
    lean = round(p * 3)
    im.alpha_composite(body(who, 1 if stroke > 1 else 0), (BX + lean, 0))
    hand(im, who, 47 + min(4, lean), 25, True, (0, 1))  # holds it still
    hx, hy = cut - 6 + stroke * .5, 16 + stroke
    tx, ty = hx + 11, hy + 24
    im.alpha_composite(lay(lambda d: (d.polygon([(hx - 1, hy + 1), (hx + 6, hy - 2), (tx + 1, ty - 1), (tx - 1, ty)], fill=STEEL), d.line((hx + 6, hy - 2, tx + 1, ty - 1), fill=shade(STEEL, 1.3)))))
    d = ImageDraw.Draw(im)
    for i in range(1, 11):  # teeth
        q = i / 11
        if i % 2:
            d.point((hx - 1 + (tx - hx) * q, hy + 1 + (ty - hy) * q), fill=shade(STEEL, .5))
    im.alpha_composite(lay(lambda d: (d.rectangle((hx - 3, hy - 4, hx + 5, hy), fill=HAFT), d.line((hx - 3, hy - 4, hx + 5, hy - 4), fill=shade(HAFT, 1.3)))))
    hand(im, who, round(hx + 1), round(hy - 1), way=(.4, 1))
    d = ImageDraw.Draw(im)
    dust = shade(face, 1.12)
    for i in range(9):  # sawdust falls with every stroke, and heaps up
        q = (k / STEPS * 2 + i / 9) % 1
        d.point((cut + 2 + (i * 5 % 7 - 3) * (.4 + q), 35 + q * 10), fill=dust if i % 2 else shade(face, .85))
    hp = 2 + round(p * 4)
    d.polygon([(cut - 3 - hp, 46), (cut + 1, 46 - hp // 2 - 1), (cut + 5 + hp, 46)], fill=face), d.line((cut - 1, 46 - hp // 2, cut + 3, 46 - hp // 2), fill=dust)
    return im, glow, 0


CLAY, CLAY2, RED = (150, 106, 86), (178, 132, 108), (188, 84, 62)


def table(im, x0, x1, y, c=(158, 108, 66)):
    im.alpha_composite(lay(lambda d: ([d.rectangle((q, y + 3, q + 2, 45), fill=shade(c, .72)) for q in (x0 + 2, x1 - 4)], d.line((x0 + 4, y + 8, x1 - 4, y + 8), fill=shade(c, .66)),
                                      d.rectangle((x0, y, x1, y + 2), fill=c), d.line((x0, y, x1, y), fill=shade(c, 1.35)), d.line((x0, y + 2, x1, y + 2), fill=shade(c, .8)))))


def mould(job, who, p, k, t, busy):
    """Clay slapped into a wooden mould, struck off level, and the mould lifted away."""
    im, glow = layers()
    s = min(4, int(p * 5))
    shadow(im, 46, 88)
    table(im, 46, 86, 33)
    im.alpha_composite(lay(lambda d: (d.polygon([(47, 32), (49, 26), (53, 23), (57, 26), (59, 32)], fill=CLAY), d.line((50, 26, 53, 24), fill=CLAY2), d.line((49, 29, 52, 27), fill=CLAY2))))
    im.alpha_composite(body(who, 1 if k in (5, 6) else 0), (BX, 0))
    lift = 0 if s < 4 else round(min(1, (p - .8) * 7) * 9)
    fill = (0, 3, 6, 8, 7)[s] + (2 if s < 3 and k >= 5 else 0)
    if fill:
        im.alpha_composite(lay(lambda d: (d.rectangle((66, 33 - fill, 80, 32), fill=CLAY), d.line((66, 33 - fill, 80, 33 - fill), fill=CLAY2), d.line((80, 34 - fill, 80, 32), fill=shade(CLAY, .7)))))
    bx = (182, 134, 84)
    im.alpha_composite(lay(lambda d: ([d.rectangle((q, 25 - lift, q + 2, 32 - lift), fill=bx) for q in (63, 81)], d.rectangle((63, 28 - lift, 83, 32 - lift), fill=bx) if s < 4 or lift < 3 else None,
                                      d.line((63, 28 - lift, 83, 28 - lift), fill=shade(bx, 1.25)) if s < 4 or lift < 3 else d.line((63, 26 - lift, 83, 26 - lift), fill=bx))))
    d = ImageDraw.Draw(im)
    if s < 3:  # from the heap, over, down hard
        x, y = keys(k, [(0, 54, 21), (2, 58, 12), (4, 69, 11), (5, 72, 22), (7, 72, 22), (10, 58, 16), (12, 54, 21)])
        if k < 5:
            im.alpha_composite(lay(lambda d: d.ellipse((x - 2, y, x + 5, y + 6), fill=CLAY2)))
        hand(im, who, 50, 22, True)
        hand(im, who, x, y, way=(.4, 1))
        if 5 <= k < 9:
            burst(d, 73, 26, k - 5, [CLAY, CLAY2, shade(CLAY, .7)], 9, s + 2, 1.7)
    elif s == 3:  # struck off with a straightedge
        x = round(72 + 8 * math.sin(k / STEPS * TAU))
        im.alpha_composite(lay(lambda d: d.rectangle((x - 3, 21, x + 1, 24), fill=PALE)))
        hand(im, who, x - 4, 20, True), hand(im, who, x - 1, 20)
        d.point([(82 + k % 4, 27 + k % 5), (84, 30 + k % 3)], fill=CLAY2)
    else:
        hand(im, who, 65, 24 - lift, True, (0, 1)), hand(im, who, 82, 25 - lift, way=(0, 1))
    return im, glow, 0


GLASS = (150, 206, 224)


def roll(job, who, p, k, t, busy):
    """Molten glass on an iron table, rolled out flat; it cools from white to clear as it spreads."""
    im, glow = layers()
    s = min(4, int(p * 5))
    shadow(im, 46, 88)
    table(im, 46, 86, 32, (112, 116, 132))
    w, h = 5 + p * 13, max(2, 7 - p * 7)
    hot = max(0, 1 - p * 1.06)
    c = heat_col(.35 + .62 * hot)[:3] if hot > .28 else tuple(int(lerp(a, b, 1 - hot / .28)) for a, b in zip(heat_col(.5)[:3], GLASS))
    x = round(MID + 1 + (w - 1) * math.sin(k / STEPS * TAU))
    im.alpha_composite(body(who, 1 if abs(x - MID) > 8 else 0), (BX, 0))
    im.alpha_composite(lay(lambda d: d.rectangle((MID + 1 - w, 32 - h, MID + 1 + w, 31), fill=c)))
    gd = ImageDraw.Draw(glow)
    gd.rectangle((MID + 1 - w, 32 - h, MID + 1 + w, 31), fill=c)
    gd.line((MID + 2 - w, 32 - h, MID + w, 32 - h), fill=tuple(min(255, v + 50) for v in c))
    y = round(32 - h) - 6
    hand(im, who, x - 5, y - 2, True)
    im.alpha_composite(lay(lambda d: (d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(150, 156, 172)), d.arc((x - 5, y - 5, x + 5, y + 5), 170, 300, fill=(222, 228, 238)), d.arc((x - 5, y - 5, x + 5, y + 5), 0, 110, fill=(98, 102, 118)))))
    d = ImageDraw.Draw(im)
    for i in range(3):  # it turns as it goes
        q = x / 5 + i * TAU / 3
        d.point((x + 3.4 * math.cos(q), y + 3.4 * math.sin(q)), fill=(84, 88, 104))
    hand(im, who, x, y)
    for i in range(5):  # the heat off it
        q = (k / STEPS + i / 5) % 1
        if hot > .15:
            gd.point((MID - 9 + i * 5 + round(math.sin(q * 7 + i)), 28 - h - q * 12), fill=(255, 196, 110, int(230 * (1 - q) * hot)))
    return im, glow, hot * .8


def on_stand(im, job, s):
    a = built(job, s)
    im.alpha_composite(stand(JOBS[job][1], job))
    im.alpha_composite(a, (MID - a.width // 2, max(0, foot(job) - a.height)))
    return a


def join(job, who, p, k, t, busy):
    """Framed, boarded, then finished, with a hammer: two blows a second, higher as the piece goes up."""
    bark, face = wood_of(job)
    im, glow = layers()
    s = min(4, int(p * 5))
    full = sprite(JOBS[job][2])
    x0, h = MID - full.width // 2, full.height
    shadow(im, x0 - 3, MID + full.width // 2 + 3)
    # where the nail goes in: the near edge, at the course that's going on
    cx, cy = x0 + 3, round(min(36, max(17, BASE - h * (.32, .86, .4, .8, .5)[s])))
    dy = 3 if cy > 31 else 0
    hit = k in (4, 5, 9)
    if busy:
        im.alpha_composite(body(who, dy + (1 if hit else 0)), (BX, 0))
        on_stand(im, job, s)
        im.alpha_composite(lay(lambda d: d.line((cx - 3, cy, cx + 1, cy), fill=(206, 212, 222))))
        hand(im, who, cx - 2, cy + 5, True)
        hx, hy, tx, ty = keys(k, [(0, -14, -9, -13, -18), (3, -15, -10, -18, -18), (4, -10, 1, -3, 0), (5, -10, 1, -3, 0), (7, -14, -7, -11, -15), (9, -10, 1, -3, 0), (12, -14, -9, -13, -18)])
        hx, hy, tx, ty = cx + hx, max(15, cy + hy), cx + tx, max(9, cy + ty)

        def hammer(d):
            d.line((hx, hy, tx, ty), fill=HAFT, width=2)
            ln = math.hypot(tx - hx, ty - hy) or 1
            ux, uy = -(ty - hy) / ln, (tx - hx) / ln
            d.line((tx - ux * 3, ty - uy * 3, tx + ux * 3, ty + uy * 3), fill=STEEL, width=3)
        im.alpha_composite(lay(hammer))
        hand(im, who, hx, hy, way=(tx - hx, ty - hy))
        for b in (4, 9):
            if 0 <= (k - b) % STEPS < 5:
                q = (k - b) % STEPS
                burst(ImageDraw.Draw(im), cx, cy, q, [shade(face, 1.15), face, shade(bark, 1.2)], 9, b + s, 1.9)
                if q == 0:
                    gd = ImageDraw.Draw(glow)
                    gd.line((cx - 5, cy, cx + 1, cy), fill=(255, 250, 220)), gd.line((cx - 2, cy - 3, cx - 2, cy + 3), fill=(255, 250, 220))
    return im, glow, 0


def course(job, who, p, k, t, busy):
    """A hearth, brick by brick: one off the heap, bedded in mortar, tapped down with the trowel."""
    im, glow = layers()
    s = min(4, int(p * 5))
    full = sprite(JOBS[job][2])
    x0, x1, h = MID - full.width // 2, MID + full.width // 2, full.height
    shadow(im, x0 - 8, x1 + 3)
    im.alpha_composite(body(who, 2 if k < 3 else 0), (BX, 0))
    on_stand(im, job, s)
    im.alpha_composite(lay(lambda d: (d.line((x0 - 2, 9, x0 - 2, 43), fill=(214, 172, 112)), d.line((x1 + 1, 9, x1 + 1, 43), fill=(214, 172, 112)))))  # the mason's rods and line
    y = BASE - round(h * (.12, .34, .55, .76, .9)[s])
    ImageDraw.Draw(im).line((x0 - 2, max(10, y - 4), x1 + 1, max(10, y - 4)), fill=(250, 244, 226))
    st = (150, 144, 138)
    for i, (a, b) in enumerate(((41, 43), (46, 43), (43, 40))):
        im.alpha_composite(lay(lambda d: (d.rectangle((a, b, a + 4, b + 2), fill=shade(st, .9 + i * .1)), d.line((a, b, a + 4, b), fill=shade(st, 1.3)))))
    at = x0 + 5 + (s * 11 + int(t) * 7) % max(8, full.width - 12)
    x, q = keys(k, [(0, 46, 38), (2, 46, 38), (5, 52, max(9, y - 9)), (7, at, y - 3), (9, at, y - 3), (12, 46, 38)])
    if 1 <= k <= 8:
        im.alpha_composite(lay(lambda d: (d.rectangle((x, q - 1, x + 5, q + 2), fill=st), d.line((x, q - 1, x + 5, q - 1), fill=shade(st, 1.3)))))
    tx, tq = at - 7, y - 5 - (2 if k in (8, 10) else 0)
    im.alpha_composite(lay(lambda d: (d.polygon([(tx + 1, tq + 1), (tx + 9, tq + 2), (tx + 1, tq + 4)], fill=STEEL), d.line((tx - 3, tq, tx + 1, tq + 1), fill=HAFT, width=2))))
    hand(im, who, tx - 4, tq, True)
    hand(im, who, x - 1, q)
    if 7 <= k < 11:
        burst(ImageDraw.Draw(im), at + 3, y, k - 7, [(236, 230, 218), (196, 190, 180)], 7, s, 1.4)
    return im, glow, 0


def paint(job, who, p, k, t, busy):
    """Primed, then coloured from the top down with long strokes of a brush."""
    im, glow = layers()
    s = min(4, int(p * 5))
    full = sprite(JOBS[job][2])
    x0, h, f = MID - full.width // 2, full.height, foot(job)
    top = f - h
    shadow(im, x0 - 4, MID + full.width // 2 + 3)
    a = np.asarray(full)[..., :3].reshape(-1, 3).astype(int)
    row = np.asarray(full)[min(h - 1, round(h * (.12, .36, .59, .79, .94)[s]))]
    row = row[row[:, 3] > 0][:, :3].astype(int)
    row = row[row.sum(axis=1) > 160]
    col = tuple(int(v) for v in row[np.argmax(row.max(axis=1) - row.min(axis=1))]) if len(row) else (238, 192, 84)
    im.alpha_composite(body(who, 0), (BX, 0))
    on_stand(im, job, s)
    y = top + h * (.12, .36, .59, .79, .94)[s]
    u = k / STEPS
    bx = round(MID - 1 + full.width * .32 * math.sin(u * TAU * 2 - 1))
    by = round(max(top + 3, y + 1.5 * math.cos(u * TAU * 2)))
    hx, hy = bx - 9, by + 3
    im.alpha_composite(lay(lambda d: (d.rectangle((41, 38, 48, 45), fill=(124, 128, 142)), d.line((41, 38, 48, 38), fill=col), d.line((42, 39, 47, 39), fill=shade(col, .8)), d.line((41, 41, 48, 41), fill=(166, 170, 184)))))
    hand(im, who, 38, 30, True, (0, 1))
    im.alpha_composite(lay(lambda d: (d.line((hx - 2, hy + 1, bx - 3, by + 1), fill=HAFT, width=2), d.rectangle((bx - 3, by - 1, bx - 1, by + 1), fill=STEEL), d.rectangle((bx, by - 1, bx + 2, by + 1), fill=col))))
    hand(im, who, hx, hy, way=(1, -.3))
    d = ImageDraw.Draw(im)
    for i in range(2):
        q = (u * 2 + i / 2) % 1
        d.point((bx + 1 + i * 2, by + 3 + q * 9), fill=col)
    if job == "golden_statue":
        gd = ImageDraw.Draw(glow)
        for i in range(4):
            q = (u + i * .27) % 1
            X, Y = x0 + 4 + i * 5 % full.width, top + 3 + (i * 7) % max(4, round(h * p * .8) + 1)
            if q < .3 and s:
                gd.line((X - 1, Y, X + 1, Y), fill=(255, 248, 206)), gd.line((X, Y - 1, X, Y + 1), fill=(255, 248, 206))
    return im, glow, 0


HOW = {"saw": saw, "mould": mould, "roll": roll, "join": join, "lay": course, "paint": paint}


# ---------------------------------------------------------------- what's done: a stack, a rack, or the cart for the house

@functools.lru_cache(None)
def pile(job, n):
    _, kind, item, _, _ = JOBS[job]
    im = Image.new("RGBA", (CW, 48))
    shadow(im, PILE - 1, PILE + 24)
    x, wd = PILE, (158, 108, 66)
    if kind == "saw":  # boards on two bearers
        bark, face = wood_of(job)
        im.alpha_composite(lay(lambda d: [d.rectangle((q, 43, q + 2, 45), fill=shade(wd, .8)) for q in (x + 3, x + 18)]))
        for i in range(n):
            y, a = 40 - i * 4, x + (0, 1, 0, 2, 1)[i]
            im.alpha_composite(lay(lambda d: (d.rectangle((a, y, a + 21, y + 2), fill=face), d.line((a, y, a + 21, y), fill=shade(face, 1.2)), d.line((a + 4, y + 2, a + 12, y + 2), fill=shade(face, .82)), d.rectangle((a + 20, y, a + 21, y + 2), fill=bark))))
        return im
    if kind == "mould":
        im.alpha_composite(lay(lambda d: (d.rectangle((x, 43, x + 23, 45), fill=wd), d.line((x, 43, x + 23, 43), fill=shade(wd, 1.3)))))
        for i in range(n):
            a, y = [(x, 38), (x + 8, 38), (x + 16, 38), (x + 4, 33), (x + 12, 33)][i]
            c = shade(RED, (1, 1.1, .93, 1.05, .97)[i])
            im.alpha_composite(lay(lambda d: (d.rectangle((a + 1, y, a + 7, y + 3), fill=c), d.line((a + 1, y, a + 7, y), fill=shade(c, 1.35)), d.line((a + 7, y + 1, a + 7, y + 3), fill=shade(c, .7)))))
        return im
    if kind == "roll":  # panes standing in a slotted rack
        for i in range(n):
            a = x + 1 + i * 3
            im.alpha_composite(lay(lambda d: (d.rectangle((a, 24 + i % 2, a + 9, 41), fill=GLASS), d.line((a + 2, 34, a + 7, 28), fill=(240, 250, 255)), d.line((a, 25, a, 41), fill=(222, 242, 250)))))
        im.alpha_composite(lay(lambda d: (d.rectangle((x - 1, 40, x + 23, 43), fill=wd), d.line((x - 1, 40, x + 23, 40), fill=shade(wd, 1.3)), [d.rectangle((q, 43, q + 2, 45), fill=shade(wd, .8)) for q in (x + 1, x + 19)])))
        return im
    a = sprite(item)
    a = a.resize((max(5, a.width // 2), max(4, a.height // 2)), Image.NEAREST)
    for i in range(n):  # the hand cart, loaded for the house
        im.alpha_composite(a, (min(CW - a.width, max(x - 1, x + (0, 11, 5, 9, 2)[i] - (a.width - 11) // 3)), 36 - a.height - (0, 0, 3, 5, 5)[i]))
    im.alpha_composite(lay(lambda d: (d.rectangle((x - 1, 35, x + 21, 38), fill=wd), d.line((x - 1, 35, x + 21, 35), fill=shade(wd, 1.35)), d.line((x + 21, 36, x + 25, 33), fill=shade(wd, .8), width=2), d.rectangle((x + 1, 39, x + 2, 45), fill=shade(wd, .7)))))
    im.alpha_composite(lay(lambda d: (d.ellipse((x + 8, 36, x + 17, 45), fill=shade(wd, .66)), d.ellipse((x + 10, 38, x + 15, 43), fill=shade(wd, 1.1)), d.point((x + 12, 40), fill=INK), d.point((x + 13, 41), fill=INK))))
    return im


@functools.lru_cache(None)
def finished(job):
    """The finished thing where it was made, on the lane's canvas: what hops onto the pile."""
    _, kind, item, _, _ = JOBS[job]
    im = Image.new("RGBA", (CW, 48))
    if kind == "saw":
        bark, face = wood_of(job)
        return lay(lambda d: (d.rectangle((52, 26, 73, 28), fill=face), d.line((52, 26, 73, 26), fill=shade(face, 1.2)), d.rectangle((72, 26, 73, 28), fill=bark)))
    if kind == "mould":
        return lay(lambda d: (d.rectangle((67, 27, 77, 32), fill=RED), d.line((67, 27, 77, 27), fill=shade(RED, 1.35)), d.line((77, 28, 77, 32), fill=shade(RED, .7))))
    if kind == "roll":
        a = sprite("window_pane")
        im.alpha_composite(a, (MID - a.width // 2, 32 - a.height))
        return im
    a = sprite(item)
    im.alpha_composite(a, (MID - a.width // 2, max(0, foot(job) - a.height)))
    return im


FLY = .5


def lane(job, who, at, bare=False):
    """A worker at time `at`: (lane, its own light, how strong, progress). Five finished ones fill the pile."""
    secs, kind = JOBS[job][3], JOBS[job][1]
    cuts, since = int(at / secs), at % secs
    fly = since / FLY if cuts and since < FLY else None
    n = 0 if not cuts else (cuts - 1) % 5 + (0 if fly is not None else 1)
    p, k = since / secs, int(at * 12) % STEPS
    im = Image.new("RGBA", (CW, 48))
    if not bare and not job.startswith("repair"):
        im.alpha_composite(pile(job, n))
    a, glow, light = HOW[kind](job, who, p, k, at, True)
    im.alpha_composite(a)
    if fly is not None:
        f = finished(job)
        dx, dy = round((26 if kind != "saw" else 34) * fly), round(-26 * fly * (1 - fly) + 8 * fly)
        o = Image.new("RGBA", (CW, 48))
        o.paste(f, (dx, dy))
        glow = glow.copy()
        im.alpha_composite(o)
        d = ImageDraw.Draw(glow)  # a ring of light as it's done
        b = f.getbbox()
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        for i in range(12):
            q, r = i * TAU / 12, 6 + fly * 18
            if fly < .7:
                d.point((cx + math.cos(q) * r, cy + math.sin(q) * r * .8), fill=(255, 226, 150))
    return im, glow, light, p


# ---------------------------------------------------------------- the bar

@functools.lru_cache(600)
def place(stage, look, i):
    im = Image.new("RGBA", (960, 72))
    im.alpha_composite(op("FarmStrip/sky_" + look))
    if look == "night":
        im.alpha_composite(op("FarmStrip/stars_0"))
    im.alpha_composite(m.tinted(op("FarmStrip/clouds_light"), look), (0, 8))  # clear of the bar's top edge
    im.alpha_composite(Image.fromarray(ts.frame("yard%d" % stage, look, i / 24), "RGBA"))
    return im


def bar(w, job, crew=1, look="day", t=0, level=65, bt=None, card=True, OFF=17):
    """You at 3x, workers at 2x further back, the yard at 3x: WorkScene.PlaceLanes' numbers. On a phone a crew that doesn't
    fit is you, the first worker and a tag."""
    stage = sum(level >= v for v in yard.STAGES) - 1
    H, portrait, Z = 144, w < 700, 3
    bg = place(stage, look, int((t if bt is None else bt) * 6) % 24)
    vis = w / Z
    x0 = int(480 - vis / 2)
    im = Image.new("RGBA", (w, H))
    im.paste(bg.crop((x0, OFF, x0 + int(vis) + 2, OFF + 48)).resize(((int(vis) + 2) * Z, H), 0))
    pad = 4 if portrait else 12
    ww = w - 2 * pad
    more = crew - 2 if portrait and crew > 2 else 0
    scales = [3] + [2] * (crew - 1 - more)
    units = 70 if portrait and crew > 1 else 92
    gap = (ww - sum(units * s for s in scales)) / (len(scales) + 1)
    x, todo = gap, []
    for i, sc in enumerate(scales):
        X, floor = int(pad + x), 144 - (18 if i == 0 else 26)
        todo.append((i, sc, X, floor, lane(job, m.WHO[i], t + i * 1.63 * JOBS[job][3], units == 70)))
        x += units * sc + gap
    a = np.asarray(im).astype(np.float64)
    yy, xx = np.mgrid[0:H, 0:w]
    for i, sc, X, floor, (_, _, k, _) in todo:  # molten glass lights the yard round it
        if k:
            q = np.clip(1 - np.hypot((xx - X - (MID - PX) * sc) / 1.2, yy - floor + 17 * sc) / (46 * sc), 0, 1) ** 2
            q = np.floor(q * 9) / 9
            a[..., :3] += np.array((255, 150, 60)) * (q * k * (.25 + SKY[look] * .55))[..., None] * (.35 + a[..., :3] / 255)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(im)
    for i, sc, X, floor, (lit, glow, _, p) in todo:
        s = m.tinted(lit, look).copy()
        s.alpha_composite(glow)
        s = s.resize((CW * sc, 48 * sc), 0)
        l, y = X - PX * sc, floor - 48 * sc
        im.alpha_composite(s.crop((max(0, -l), max(0, -y), min(s.width, w - l), s.height)), (max(0, l), max(0, y)))
        if i:
            step = units * sc + gap - 32 * (sc - 2)
            pw = math.floor(min(72, step - 4))
            px, y = X + 32 * sc - pw // 2, floor - 4
            d.rectangle((px, y, px + pw - 1, y + 19), fill=(13, 11, 9), outline=(138, 106, 44))
            d.rectangle((px + 1, y + 1, px + 1 + int((pw - 3) * p), y + 18), fill=(110, 88, 45))
            ic = art(JOBS[job][2]).resize((16, 16), 0)
            im.paste(ic, (px + pw // 2 - 8, y + 2), ic)
    f, tx = m.font(11), "+%d WORKERS" % more if more else JOBS[job][0].upper()
    if more or not portrait:
        x1 = w - (8 if portrait else 54)
        y0 = 8 if portrait else 16
        x0 = x1 - d.textlength(tx, font=f) - (20 if more else 34)
        d.rectangle((x0, y0, x1, y0 + 24), fill=(13, 11, 9), outline=(138, 106, 44))
        gx = x0 + (-1 if more else 13)
        if not more:
            d.polygon([(gx - 4, y0 + 12), (gx, y0 + 8), (gx + 4, y0 + 12), (gx, y0 + 16)], fill=(217, 173, 85))
        d.text((gx + 11, y0 + 5), tx, font=f, fill=(243, 205, 117))
    im = im.convert("RGB")
    return m.frame_card(im, 1) if card else im


def today(w, job, t=0):
    """Today's scene, laid out from the game's art."""
    im = Image.new("RGBA", (w, 144))
    b = op("Anim/bg_construction").resize((384, 144), 0)
    for x in range(0, w, 384):
        im.paste(b, (x, 0))
    x = (w - 210) // 2
    node = job if job.startswith("repair") else "build_" + job
    im.alpha_composite(op("Anim/%s_idle" % node).crop((0, 0, 48, 48)).resize((144, 144), 0), (x + 66, 0))
    im.alpha_composite(op("Anim/player_build_iron").crop((144, 0, 192, 48)).resize((144, 144), 0), (x, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((x + 8, 135, x + 76, 142), fill=(27, 21, 16), outline=(0, 0, 0)), d.rectangle((x + 9, 136, x + 50, 141), fill=(217, 173, 85))
    return m.frame_card(im.convert("RGB"), 1)


def at(job, done, p):
    return JOBS[job][3] * (done + p)


def one(a):
    return (today if a[0] == "today" else bar)(*a[1], **a[2])


def new(w, job, crew, look, done, p, level):
    return "new", (w, job, crew, look, at(job, done, p), level), {}


SHEETS = {
    "1": ("1-before-after.png", 1, [("Today", ("today", (1250, "oak_bookshelf"), {})), ("New: the same bookshelf at Construction 14", new(1250, "oak_bookshelf", 1, "day", 2, .72, 14)),
                                    ("New: at night, Construction 99", new(1250, "elder_wardrobe", 1, "night", 3, .52, 99))]),
    "2": ("2-every-kind-of-work.png", 1, [("Sawing planks", new(1250, "plank_oak", 1, "day", 3, .62, 14)), ("Moulding bricks", new(1250, "brick", 1, "dawn", 4, .52, 20)),
                                          ("Rolling glass", new(1250, "window_pane", 1, "dusk", 3, .37, 35)), ("Joinery: furniture, doors, displays", new(1250, "four_poster_bed", 1, "day", 2, .52, 50)),
                                          ("Bricklaying: hearths", new(1250, "great_hearth", 1, "dusk", 1, .55, 80)), ("Painting and gilding", new(1250, "golden_statue", 1, "day", 2, .67, 99)),
                                          ("The shack's repairs", new(1250, "repair_roof", 1, "dawn", 0, .5, 6))]),
    "3": ("3-full-crew.png", 1, [("Three", new(1250, "oak_door", 3, "day", 3, .55, 35)), ("Five at night", new(1250, "window_pane", 5, "night", 4, .3, 65)), ("Five by day", new(1250, "plank_elderwood", 5, "day", 4, .6, 99))]),
    "4": ("4-phone.png", 3, [(n, new(374, j, c, l, k, p, v)) for n, j, c, l, k, p, v in (("Oak plank", "plank_oak", 1, "day", 3, .6, 14), ("Window pane, night", "window_pane", 1, "night", 4, .3, 35), ("Oak door", "oak_door", 1, "dusk", 2, .55, 50),
                                                                                        ("Hearth", "great_hearth", 1, "day", 1, .6, 65), ("Statue", "golden_statue", 1, "dawn", 3, .7, 99), ("Crew of five", "oak_door", 5, "day", 3, .65, 99))]),
    "7": ("7-your-house.png", 1, [("Construction %d" % v, new(1250, j, 1, l, k, p, v)) for v, j, l, k, p in zip(yard.STAGES, ("wooden_stool", "plank_oak", "brick", "oak_door", "four_poster_bed", "window_pane", "hill_painting", "golden_statue"),
                                                                                                       ("day", "day", "dawn", "day", "dusk", "day", "day", "night"), (2, 3, 4, 2, 1, 3, 2, 3), (.9, .5, .2, .7, .9, .6, .5, .9))]),
}


def steps():
    rows = [("plank_oak", "Sawn: a board comes off the log"), ("brick", "Moulded: clay in, struck off, mould lifted"), ("window_pane", "Rolled: it cools as it spreads"),
            ("oak_bookshelf", "Joined: posts, frame, boards, then its own colours"), ("great_hearth", "Laid: course by course"), ("hill_painting", "Painted from the top down")]
    im = Image.new("RGB", (6 * 232 + 12, len(rows) * 132 + 12), (92, 104, 84))
    d = ImageDraw.Draw(im)
    for j, (job, title) in enumerate(rows):
        d.text((12, 10 + j * 132), title.upper(), font=m.font(11), fill=(250, 236, 196))
        for i, p in enumerate((max(.1, .56 / JOBS[job][3]), .3, .5, .7, .9, 1 + .22 / JOBS[job][3])):
            a, g = lane(job, "player", at(job, 2, p))[:2]
            a = a.copy()
            a.alpha_composite(g)
            a = a.resize((CW * 2, 96), 0)
            im.paste(a, (12 + i * 232, 32 + j * 132), a)
    im.save(os.path.join(OUT, "5-step-by-step.png"))


MOVE = [("plank_oak", 1, "day", 20), ("window_pane", 1, "night", 50), ("oak_bookshelf", 1, "dawn", 35), ("great_hearth", 1, "dusk", 65), ("brick", 1, "day", 10), ("golden_statue", 1, "night", 99)]


def moving(i):
    """Each action once in the 4 s loop."""
    t = i / 10
    rows = [bar(560, j, c, l, at(j, 3, t / 4 if JOBS[j][3] > 3 else (t % 2) / 2), v, bt=t) for j, c, l, v in MOVE]
    w, h = rows[0].size
    im = Image.new("RGB", (2 * w + 6, 3 * (h + 6) - 6), (18, 16, 14))
    for n, r in enumerate(rows):
        im.paste(r, (n % 2 * (w + 6), n // 2 * (h + 6)))
    return im


if __name__ == "__main__":
    m.OUT = OUT
    what = sys.argv[1:] or list("1234567")
    with ProcessPoolExecutor(4) as ex:
        todo = {w: [ex.submit(one, r[1]) for r in SHEETS[w][2]] for w in what if w in SHEETS}
        five = ex.submit(steps) if "5" in what else None
        gif = ex.map(moving, range(40), chunksize=5) if "6" in what else None
        for w, fs in todo.items():
            name, cols, rows = SHEETS[w]
            m.sheet([(r[0], f.result()) for r, f in zip(rows, fs)], name, 1, cols)
        if five:
            five.result()
        if gif:
            fr = list(gif)
            pal = Image.new("RGB", (fr[0].width, fr[0].height * 2))
            pal.paste(fr[4], (0, 0)), pal.paste(fr[26], (0, fr[0].height))
            pal = pal.quantize(255, dither=0)
            fr = [f.quantize(palette=pal, dither=0) for f in fr]
            fr[0].save(os.path.join(OUT, "6-moving.gif"), save_all=True, append_images=fr[1:], duration=100, loop=0)
