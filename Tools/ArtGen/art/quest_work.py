"""What you work at the quest steps that have a place of their own in the strip over the list (quest_strip.py has the places;
WorkScene.cs, mockups/quest-strip): clips() per step, the same clips as any node of its skill, and the forager wading.

- The Hollow Reeds and the feather trail are plants to pick (forage_plants.py's frames and clips): a stand of reeds round a lantern
  that slips away on the fifth go; a burrow with feathers at its door, and eyes in it on the fifth. In the reeds you stand in
  water ("quest_wade_reeds_strip": wading()), and coins go in the basket's bag, not on the pile ("coins").
- A Lightkeeper and Grubb are pockets to pick (thief_poses.py's 40 frames): their look round falls on the frames the thief freezes at. A
  Lightkeeper's frame is as wide as the loot's flight, so its light can go over you (WorkScene.TheftAt).
- The fallen starstone is rock drawn as big as a tree (wood_strip.py's frame): a splinter a go, its light up to the rift on the fifth, and
  another piece comes down.
All but the burrow are drawn in their own night's light (WorkScene.TargetTint leaves them alone).
One CW x CH canvas for all: the worker's 48 px frame at OX, the ground under it at row FL; cut() takes a clip's frame out of it.
Only + - * / sqrt floor on numpy arrays, python's math for the rest, so the art check matches on any CPU."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw

from . import forage_plants as fp, thief_poses as tp, wood_strip as ws
from .chore_poses import outline, shade
from .quest_strip import blade, sin

CW, CH, OX, FL = 160, 104, 34, 98
TREE = (43 - ws.TRUNK, fp.TALL)  # a tall tree's or plant's frame: its left edge in the worker's (WorkScene.TrunkAt - TallTrunk), its size
SMALL = (30, 48)                 # the 48 px fallback
NODES = {"quest_wade_reeds": "foraging", "quest_follow_feathers": "foraging", "quest_slip_past": "thieving", "quest_stake_out": "thieving", "quest_mine_starstone": "mining"}

WADE = "quest_wade_reeds_strip"  # the forager's own clip there
SUNK, WATER = 4, 43              # px deeper than on dry land, and the water's face in their frame
LIME, PALE = (112, 214, 84), (206, 255, 150)
RIPPLES = ((15, (142, 196, 164, 255)), (19, (52, 98, 96, 255)), (13, (104, 156, 136, 255)))
FIXED = {"w%d" % i: c[:3] for i, (_, c) in enumerate(RIPPLES)}  # colours over the player that are never theirs to recolour
SHAKE = (4, -3, 2, -2, 1)
LOOPS = 8                        # frames of a target at rest: 2 s at WorkScene.TargetIdleFps


def of(skill):
    """This skill's steps."""
    return [node for node, sk in NODES.items() if sk == skill]


def blank():
    return Image.new("RGBA", (CW, CH))


def cut(im, frame):
    at, size = frame
    return im.crop((OX + at, FL - size, OX + at + size, FL))


def glow(im, x, y, r, c, a):
    """A pool of light in steps, as the glowcaps'."""
    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float64)
    q = np.clip(1 - np.sqrt((xx - x) ** 2 + (yy - y) ** 2) / r, 0, 1)
    l = np.zeros((CH, CW, 4), np.uint8)
    l[..., :3] = c
    l[..., 3] = np.floor(q * np.sqrt(q) * a / 10) * 10
    im.alpha_composite(Image.fromarray(l, "RGBA"))


def lined(im, fn):
    l = blank()
    fn(ImageDraw.Draw(l))
    im.alpha_composite(outline(l))


def mark(im, x, y, c=(240, 80, 60)):
    """An "!" over someone who has noticed you."""
    lined(im, lambda d: [d.rectangle((x, y + p, x + 2, y + q), fill=c) for p, q in ((0, 5), (7, 8))])


def left(n):
    """The five parts of a plant after n picks."""
    return [0.0 if i < n else 1.0 for i in range(5)]


GROW = [[max(0.0, min(1.0, (f * 1.2 - i * 1.1) / 5)) for i in range(5)] for f in range(1, 9)]


# ---------------------------------------------------------------- the reeds

def lantern(im, x, y, b=1.0, z=1.0):
    d, w, h = ImageDraw.Draw(im), 3 * z, 8 * z
    glow(im, x, y - h / 2, 26 * z, (120, 240, 90), 130 * b)

    def body(d):
        d.line((x - 2 * z, y - h - 2, x - 2 * z, y - h - 4 * z, x + 2 * z, y - h - 4 * z, x + 2 * z, y - h - 2), fill=(126, 146, 112))
        d.rectangle((x - w - 1, y - h - 1, x + w + 1, y - h), fill=(96, 112, 86))
        d.rectangle((x - w, y - h + 1, x + w, y), fill=shade(LIME, b))
        d.rectangle((x - w - 1, y + 1, x + w + 1, y + 1), fill=(96, 112, 86))
    lined(im, body)
    d.rectangle((x - w + 1, y - h + 2, x + w - 1, y - 1), fill=shade(PALE, b))
    d.rectangle((x - .5, y - h + 3, x + .5, y - 1), fill=(252, 255, 232))


def reeds(g, k=0, t=0.0, off=None):
    """The stand with its five parts grown g; k: shaken so hard; t: seconds; off: how far off the lantern has slipped (None: it hangs there)."""
    im, X, wl, n = blank(), OX + 55, FL - 5, sum(v < .5 for v in g)  # their middle, the water's face
    if off is None:
        if n < 5:
            lantern(im, X + 3 + 1.5 * sin(t * .5), wl - 13 + 2 * sin(t * .5 + .2), min(1, .45 + .12 * n + .2 * sin(t * .5)))
    elif off < .96:
        lantern(im, X + 3 + 44 * off * off, wl - 13 - 16 * off + 2 * sin(off * 3), 1 - .55 * off, 1 - .35 * off)

    def stand(d):
        for i, (u, v) in reversed(list(enumerate(zip((-14, -7, 0, 8, 15), g)))):
            r = random.Random(i * 7 + 3)
            for j in range(8):
                x, h = X + u + (j - 3.5) * 1.15, (31 + r.uniform(-7, 6)) * v
                c = ((52, 98, 62), (76, 134, 72), (112, 168, 84), (154, 198, 104))[(j * 3 + i) % 4]
                if h < 5:  # cut: stubble
                    d.line((x, wl, x, wl - 3 - j % 3), fill=shade(c, .9))
                    d.point((x, wl - 4 - j % 3), fill=(222, 226, 158))
                    continue
                s = (k + 1.6 * sin(t * .5 + i * .1)) * h / 34 + r.uniform(-3, 3) * h / 34
                d.line((x, wl, x + s * .3, wl - h * .55, x + s, wl - h), fill=c)
                if j in (2, 6) and v > .8:
                    d.rectangle((x + s - 1, wl - h - 1, x + s, wl - h + 5), fill=(142, 92, 54))
                    d.line((x + s - 1, wl - h - 1, x + s - 1, wl - h + 5), fill=(178, 122, 74))
                elif j % 3 == 1:
                    d.line((x + s * .4, wl - h * .6, x + s * .4 + (4 if j > 3 else -4), wl - h * .82), fill=shade(c, 1.15))
    lined(im, stand)
    d = ImageDraw.Draw(im)
    for i, w in enumerate((20, 14, 8)):  # rings on the water
        w += round(1.5 * sin(t * .5 + i * .3))
        d.line((X - w, wl + 1 + i, X + w, wl + 1 + i), fill=((116, 170, 140), (66, 116, 108), (96, 150, 128))[i] + (255 - i * 40,))
    return im


def sink(im):
    """A frame standing on the ground, put in the water: lower, and nothing shows below its face."""
    out = Image.new("RGBA", im.size)
    out.paste(im.crop((0, 0, im.width, im.height - (48 - WATER) - SUNK)), (0, SUNK))
    return out


def wading(im):
    """The forager's frame, in over the knees."""
    out = sink(im)
    d = ImageDraw.Draw(out)
    for i, (w, c) in enumerate(RIPPLES):
        d.line((17 - w, WATER + i, 17 + w, WATER + i), fill=c)
    return out


# ---------------------------------------------------------------- the feather trail

EYES = (255, 226, 96)
SPOTS = ((-20, 1), (-15, -8), (-7, 3), (14, 2), (17, -12))


def burrow(g, t=0.0, peep=None, k=0):
    """The burrow with feathers at its door (falling into place as they grow); peep: 0 eyes shut, 1 open, None nobody at the door; k: the shake."""
    im, X, b, n = blank(), OX + 57, FL - 2, sum(v < .5 for v in g)
    pal = ((52, 92, 46), (78, 128, 56), (112, 164, 70), (156, 200, 92))

    def bank(d):
        for y in range(29):
            w = 24 * math.sqrt(1 - ((28 - y) / 29) ** 2)
            for x in range(int(X - w), int(X + w) + 1):
                q = (x * 7 + y * 11 + (x * y) % 5) % 9
                v = 3 - y / 9 - (x - X) / 34 + (q < 2) - (q > 6)
                d.point((x, b - 28 + y), fill=pal[max(0, min(3, int(v)))])
    lined(im, bank)
    d = ImageDraw.Draw(im)
    for i in range(45):  # grass along the top
        x = X - 22 + i
        y = b - 28 * math.sqrt(max(0, 1 - ((x - X) / 24) ** 2))
        d.line((x, y + 1, x + (i % 3 - 1) + k * .5 + .8 * sin(t * .5 + x / 9), y - 2 - i * 5 % 3), fill=pal[1 + i * 7 % 3])
    d.ellipse((X - 12, b - 20, X + 14, b + 6), fill=(136, 98, 62))  # an arch of sticks round the hole
    for i in range(11):
        a = math.pi * (i + .5) / 11
        d.line((X + 1 - 13 * math.cos(a), b - 7 - 13 * math.sin(a), X + 1 - 10 * math.cos(a), b - 7 - 10 * math.sin(a)), fill=(92, 62, 42) if i % 2 else (180, 134, 86))
    d.ellipse((X - 9, b - 17, X + 11, b + 3), fill=(26, 18, 24))
    d.rectangle((X - 24, b + 1, X + 24, b + 6), fill=(0, 0, 0, 0))
    for i in range(24):  # trodden earth before it
        x = X - 22 + i * 1.9
        d.line((x, b, x + 1, b + (i % 3 == 0)), fill=(146, 108, 70))
    if peep:
        for x in (-3, 4):
            d.rectangle((X + x, b - 10, X + x + 2, b - 7), fill=EYES)
            d.rectangle((X + x, b - 9, X + x, b - 8), fill=(40, 26, 20))
    elif peep is None and 2 <= n < 5 and t * .5 % 1 >= .25:  # something stirs in there
        for x in (-2, 3):
            d.rectangle((X + x, b - 9, X + x + 1, b - 8), fill=shade(EYES, .35 + .13 * n))
    for i, v in enumerate(g):
        if v <= 0:
            continue
        x, y = X + SPOTS[i][0] + (k if v == 1 and i % 2 else 0) * .5, b - 2 + SPOTS[i][1] - (1 - v) * 34  # new ones float down
        x, w = x + (1 - v) * 7 * math.sin(v * 9 + i), i % 2
        lined(im, lambda d: (d.line((x, y, x + 2, y - 3, x + 4, y - 7 + w), fill=(250, 248, 242)), d.line((x + 1, y, x + 4, y - 3, x + 5, y - 6 + w), fill=(214, 208, 204)), d.line((x + 2, y - 4, x + 2, y - 6), fill=(250, 248, 242))))
    return im


# ---------------------------------------------------------------- a Lightkeeper

def looks_round(f):
    """The frames a mark looks behind it: the thief stands still for them (thief_poses.creeping)."""
    return 13 <= f < 19


def lightkeeper(f, caught=None):
    """A wet black robe with a lamp where the head should be; it turns to look, and its light goes over you.
    caught: how far up the "!" has jumped."""
    im, X, b, t = blank(), OX + 47, FL - 1, f / 20
    look = caught is not None or looks_round(f)
    way = -1 if look else 1
    hx, hy = X + way, b - 30 + (1 if f % 12 > 5 and not look else 0)
    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float64)
    dx, dy = (xx - hx) * way, yy - hy
    q = np.clip(1.15 - np.abs(dy - dx * (.32 if caught is not None else -.04)) / (4 + np.clip(dx, 0, 99) * .22), 0, 1)
    q = q * np.clip(1.1 - dx / (74 if look else 27), 0, 1) * (dx > 2)  # (away from you it fades before the frame ends)
    l = np.zeros((CH, CW, 4), np.uint8)
    l[..., :3] = (176, 250, 126)
    l[..., 3] = np.floor(q * (150 if look else 100) / 12) * 12
    im.alpha_composite(Image.fromarray(l, "RGBA"))
    glow(im, hx, hy, 24, (130, 240, 96), 150)
    tones = ((16, 24, 34), (30, 44, 56), (48, 68, 80), (84, 112, 112))

    def robe(d):
        for j in range(26):
            u = j / 25
            w = 5 + 4 * min(1, j / 5) + (1.2 if 5 < j < 12 else 0) + 4 * max(0, u - .5) * 1.4
            s = -way * 2.4 * u * u + .7 * sin(t + u)
            for x in range(int(-w), int(w) + 1):
                if j > 23 and (x + f // 6) % 3 == 0:
                    continue
                v = 1.3 + way * x / w * 1.1 - (.9 if (x * 3 + j // 4) % 7 < 2 else 0) - (j == 12) + (j < 2)
                d.point((X + x + s, b - 25 + j), fill=tones[max(0, min(3, int(v)))])
        d.rectangle((X - 9, b - 12, X - 5, b - 7), fill=(150, 98, 56))  # what they've gathered, at the hip
        d.line((X - 8, b - 13, X - 6, b - 13), fill=(226, 184, 92))
        a = 4 * sin(t * .5)
        d.line((X + way * 7, b - 20, X + way * 14, b - 17 + a * .4, X + way * 17, b - 18 + a * .5), fill=tones[1], width=3)  # a long arm, feeling the dark
        for z in (-1, 1):
            d.line((X + way * 17, b - 18 + a * .5, X + way * 20, b - 18 + a * .5 + z * 2), fill=(188, 206, 178))
    lined(im, robe)

    def head(d):
        d.line((hx - 3, hy - 7, hx, hy - 10, hx + 3, hy - 7), fill=(126, 146, 112))
        d.rectangle((hx - 6, hy - 7, hx + 6, hy - 5), fill=(84, 100, 84))
        d.rectangle((hx - 5, hy - 4, hx + 5, hy + 4), fill=LIME)
        d.rectangle((hx - 6, hy + 5, hx + 6, hy + 6), fill=(84, 100, 84))
    lined(im, head)
    d = ImageDraw.Draw(im)
    d.rectangle((hx - 4, hy - 3, hx + 4, hy + 3), fill=PALE)
    d.rectangle((hx - 1 + way, hy - 2, hx + 1 + way, hy + 3), fill=(252, 255, 232))
    for x in (-5, 5):
        d.line((hx + x, hy - 4, hx + x, hy + 4), fill=(62, 78, 66))
    if caught is not None:
        mark(im, hx - 14, hy - 8 - caught)
    return im


# ---------------------------------------------------------------- Grubb

GRUBB = ["....y.y.y...", "....yyyyy...", "g...gGGGg..g", "gg.gGGGGGggg", ".ggGeGGeGgg.", ".LGGkGGkGg..", "LLGGGGGGg...", ".L.GddddG...", "...rGGGr....",
         "..GrrrrrG...", "..Grrrrrg...", "..G.rrr.g...", "...bbbbb....", "...gg.gg....", "..bbb.bbb..."]
GREEN = {"y": (255, 212, 84), "g": (80, 146, 56), "G": (136, 196, 76), "L": (180, 228, 108), "e": (255, 246, 170), "k": (34, 46, 14), "d": (44, 60, 20),
         "r": (178, 62, 54), "b": (104, 74, 48)}
SHRIMP = [".ooo..", "ohhoo.", "ko..oo", "....oo", "..too."]
PINK = {"o": (250, 138, 88), "h": (255, 198, 152), "k": (92, 40, 32), "t": (214, 92, 56)}
MOON = np.array((236, 236, 250)) / 255.0


def grubb(f, caught=None):
    """Knee-high, with a sack bigger than he is, a hen looking out of it. On tiptoe down the shrimp; then he looks round.
    caught: how far up the "!" has jumped."""
    im, b, look = blank(), FL - 1, caught is not None or looks_round(f)
    step = 0 if look else (f // 3) % 2
    X = OX + 40 + (0 if look else (1, 2, 2, 1)[f // 3 % 4])
    d = ImageDraw.Draw(im)
    for j, row in enumerate(SHRIMP):  # the next of the trail he's on
        for q, ch in enumerate(row):
            if ch != ".":
                d.point((OX + 67 + q, b - 5 + j), fill=PINK[ch])
    h = b - 28 - step - (1 if f % 8 > 5 else 0)

    def bag(d):
        d.ellipse((X - 9, b - 24 - step, X + 11, b - 2), fill=(178, 146, 94))
        d.ellipse((X + 1, b - 20 - step, X + 11, b - 2), fill=(138, 108, 68))
        d.rectangle((X - 5, b - 27 - step, X + 3, b - 23 - step), fill=(178, 146, 94))
        d.line((X - 6, b - 23 - step, X + 4, b - 23 - step), fill=(112, 74, 46))
        d.line((X - 6, b - 17 - step, X - 7, b - 9 - step), fill=(222, 194, 140))
        d.rectangle((X - 4, h - 5, X, h + 1), fill=(250, 246, 236))  # one of Odda's
        d.rectangle((X - 3, h - 7, X - 1, h - 6), fill=(222, 58, 50))
        d.rectangle((X - 6, h - 3, X - 5, h - 2), fill=(246, 178, 60))
    lined(im, bag)
    d.point((X - 3, h - 3), fill=(24, 16, 12))

    def him(d):
        for j, row in enumerate(GRUBB):
            for i, ch in enumerate(row):
                if ch != ".":
                    d.point((X + 10 + (i if look else 11 - i), b - 14 + j - step), fill=GREEN[ch])
    lined(im, him)
    a = np.asarray(im).astype(np.float64)
    a[..., :3] *= MOON
    im = Image.fromarray(a.astype(np.uint8), "RGBA")
    if caught is not None:
        mark(im, X + 14, b - 27 - caught)
    elif look:  # "?"
        x, y = X + 15, b - 27
        lined(im, lambda d: [d.rectangle((x + p, y + q, x + u, y + v), fill=(255, 250, 236)) for p, q, u, v in ((0, 0, 4, 1), (4, 1, 5, 3), (2, 4, 4, 4), (2, 4, 3, 5), (2, 7, 3, 8), (0, 0, 1, 2))])
    return im


# ---------------------------------------------------------------- the starstone

SPLINTERS = ((-12, 7, 15, -5), (-6, 8, 25, -3), (12, 7, 16, 9), (7, 8, 24, 8), (0, 10, 34, 5))  # foot, wide, high, lean: the nearest goes first
GLINT = (0, 1, 3, 4, 3, 1, 0, 0)


def starstone(n, k=0, i=0, chips=None, rise=None, drop=None, flash=0.0):
    """The piece with n splinters knocked off (5: all of it). k: the shake; i: the frame of its breathing; chips: seconds since a blow sent
    splinters flying; rise: how far (0-1) its light is on the way up to the rift; drop: how far the next piece has fallen; flash: its landing."""
    im, X, b = blank(), OX + 47, FL - 3
    breath = sin(i / LOOPS)
    glow(im, X, b - 12, 40, (255, 206, 110), 60 + 26 * (5 - n) + 14 * breath if n < 5 else 46)
    if flash:
        glow(im, X, b - 8, 46, (255, 244, 206), 230 * flash)

    def crater(d):
        d.ellipse((X - 21, b - 5, X + 21, b + 4), fill=(92, 80, 152))
        d.ellipse((X - 16, b - 4, X + 16, b + 2), fill=(44, 34, 84))
        for x, w in ((-21, 6), (-14, 5), (12, 6), (17, 5), (-3, 5), (5, 5)):
            y = b + 1 + (2 if abs(x) < 10 else 0)
            d.rectangle((X + x, y - 3, X + x + w, y + 1), fill=(118, 104, 182))
            d.line((X + x, y - 3, X + x + w, y - 3), fill=(170, 156, 230))
    lined(im, crater)
    for j in (4, 3, 1, 2, 0):
        if j >= n:
            o, w, h, l = SPLINTERS[j]
            lined(im, lambda d: blade(d, X + o + k * .5, b, w, h, l + k * .5, .94 + .06 * sin(i / LOOPS + j * .2) + (.08 if k else 0)))
    d = ImageDraw.Draw(im)
    if n < 5:
        x, y, q = X + 5, b - (20 if n < 4 else 24), GLINT[i % LOOPS]
        d.line((x - q, y, x + q, y), fill=(255, 255, 250))
        d.line((x, y - q, x, y + q), fill=(255, 255, 250))
    if chips is not None:
        r, q = random.Random(n), chips * 14
        for j in range(26 if n < 5 else 12):
            vx, vy, x, y = r.uniform(-2.2, 2.4), r.uniform(.6, 3), X - 8 + r.uniform(-5, 9), b - 14
            x, y = x + vx * q, y - vy * q + .24 * q * q
            if y < b + 2:
                d.rectangle((x, y, x + j % 2, y + j % 3 // 2), fill=((255, 250, 222), (255, 220, 128), (214, 150, 74))[j % 3])
    if rise is not None:
        for j in range(16):
            q = rise * 1.45 - j * .03
            if 0 < q < 1:
                x, y = X - 9 + j * 1.3 + 46 * q * q, b - 6 - 74 * q - j * 5 % 8 * 1.5
                d.rectangle((x, y, x + j % 2, y + 1), fill=((255, 246, 208), (255, 220, 140), (206, 190, 255))[int(q * 3)])
    if drop is not None:
        x, y = X + 40 * (1 - drop), b - 6 - 84 * (1 - drop)
        for j in range(22):
            d.line((x + j * 1.1, y - j * 2.2, x + j * 1.1 + 1, y - j * 2.2), fill=(255, 236, 180, int(255 * (1 - j / 22))))
        lined(im, lambda d: blade(d, x, y + 6, 8, 14, 4))
    return im


# ---------------------------------------------------------------- the clips

def _tall(name, frames):
    return {name: [cut(f, TREE) for f in frames]}


def _reeds(small):
    out = dict(_tall("tall", [reeds(left(n)) for n in range(5)]), **_tall("fell", [reeds(left(5), SHAKE[k] if k < 5 else 0, off=(k + 1) / 16) for k in range(16)]))
    out.update(_tall("stump", [reeds(left(5))]))
    out.update(_tall("grow", [reeds(g) for g in GROW]))
    for n in range(5):
        out.update(_tall("sway%d" % n, [reeds(left(n), t=i / 4) for i in range(LOOPS)]))
        out.update(_tall("shake%d" % n, [reeds(left(n), k) for k in SHAKE]))
    toss = dict(fp.toss_clips("marsh_herb_beds", lambda item, px: small(item or "mint", px)), coins=fp.toss_clips("marsh_herb_beds", lambda item, px: small(item or "coins", px))["find"])
    out.update((name, [sink(f) for f in toss[name]]) for name in ("burst", "find", "coins", "creel"))  # from a hand and into a basket that much lower
    return out


def _feathers(small):
    eyes = [0, 1, 1, 1, 1, 1, 0, 1, 1, 1]
    out = dict(_tall("tall", [burrow(left(n)) for n in range(5)]), **_tall("fell", [burrow(left(5), peep=p, k=SHAKE[i] if i < 5 else 0) for i, p in enumerate(eyes)]))
    out.update(_tall("stump", [burrow(left(5), peep=1)]))
    out.update(_tall("grow", [burrow(g, peep=0) for g in GROW]))
    for n in range(5):
        out.update(_tall("sway%d" % n, [burrow(left(n), i / 4) for i in range(LOOPS)]))
        out.update(_tall("shake%d" % n, [burrow(left(n), k=k) for k in SHAKE]))
    toss = fp.toss_clips("henhouse", lambda item, px: small(item or "feather", px))
    out.update((name, toss[name]) for name in ("burst", "find", "creel"))
    return out


def _mark(draw, frame, job):
    """A pocket's clips; the thief's cover, sack and loot are this job's."""
    out = {"work": [draw(f) for f in range(tp.FRAMES)], "rest": [draw(0), draw(6)], "caught": [draw(0, up) for up in (3, 4, 3, 1, 0, 0, 0, 0, 0)]}
    out = {name: [cut(f, frame) for f in frames] for name, frames in out.items()}
    return dict(out, **tp.loot_clips(job))


def _starstone(small):
    out = dict(_tall("tall", [starstone(n) for n in range(5)]), **_tall("fell", [starstone(5, chips=i / 12, rise=i / 13) for i in range(14)]))
    out.update(_tall("stump", [starstone(5)]))
    out.update(_tall("grow", [starstone(5, drop=q) for q in (.05, .35, .65, .95)] + [starstone(0, flash=q) for q in (1, .7, .4, .15)]))
    for n in range(5):
        out.update(_tall("sway%d" % n, [starstone(n, i=i) for i in range(LOOPS)]))
        out.update(_tall("shake%d" % n, [starstone(n, SHAKE[k] if k < 5 else 0, chips=k / 14) for k in range(12)]))
    return out


MAKE = {"quest_wade_reeds": (_reeds, lambda: reeds(left(0))), "quest_follow_feathers": (_feathers, lambda: burrow(left(0))),
        "quest_slip_past": (lambda small: _mark(lightkeeper, tp.BURST, "npc_guard"), lambda: lightkeeper(0)),
        "quest_stake_out": (lambda small: _mark(grubb, tp.WORK, "npc_farmer"), lambda: grubb(0)),
        "quest_mine_starstone": (_starstone, lambda: starstone(0))}


def clips(node, small):
    """Every clip of a step in NODES. small(item, px): an item as a sprite that size."""
    make, still = MAKE[node]
    return dict(make(small), idle=[cut(still(), SMALL)])  # "idle": the fallback, and what says the step has art
