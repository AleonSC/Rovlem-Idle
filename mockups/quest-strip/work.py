"""You at work on each quest step, and what you work: one lane, drawn at 1x on a CW x CH canvas (the worker's 48 px frame at OX, their
feet at FL). A go lasts SECS; five goes tell the step's little story, then it starts over. Workers, baskets, sacks and purses are the
game's own clips."""
import math
import os
import random
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw

from places import ART, blade, shade, sin
from art import forage_plants as fp, thief_poses as tp
from art.chore_poses import outline

CW, CH, OX, FL = 136, 104, 34, 98
WHO = ["player", "worker2", "worker3", "worker4", "worker5"]
SECS = {"quest_wade_reeds": 5.0, "quest_slip_past": 4.0, "quest_follow_feathers": 4.0, "quest_stake_out": 4.0, "quest_mine_starstone": 3.2}
LOOT = {"quest_wade_reeds": "mint", "quest_slip_past": "coins", "quest_follow_feathers": "feather", "quest_stake_out": "coins", "quest_mine_starstone": "ore_starsteel"}
TINT = {"quest_wade_reeds": (196, 228, 214), "quest_slip_past": (190, 220, 206), "quest_stake_out": (206, 208, 236), "quest_mine_starstone": (222, 210, 250)}
HOURS = {"night": (168, 180, 220), "dawn": (243, 220, 216), "day": (255, 255, 255), "dusk": (230, 184, 176)}
LIME, PALE = (112, 214, 84), (206, 255, 150)


def blank():
    return Image.new("RGBA", (CW, CH))


@lru_cache(None)
def sheet(name):
    return Image.open(os.path.join(ART, "Anim", name + ".png")).convert("RGBA")


def clip(im, name, k, left):
    """Frame k of a clip, its left edge `left` px from the worker's, on the ground."""
    a = sheet(name)
    s = a.height
    b = a.crop((k * s, 0, k * s + s, s))
    x, y = OX + left, FL - s
    im.alpha_composite(b.crop((max(0, -x), max(0, -y), s, s)), (max(0, x), max(0, y)))


def tinted(im, c):
    a = np.asarray(im).astype(float)
    a[..., :3] *= np.array(c) / 255
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def glow(im, x, y, r, c, a):
    """A pool of light in steps, as the glowcaps'."""
    yy, xx = np.mgrid[0:CH, 0:CW].astype(float)
    q = np.clip(1 - np.sqrt((xx - x) ** 2 + (yy - y) ** 2) / r, 0, 1)
    l = np.zeros((CH, CW, 4), np.uint8)
    l[..., :3] = c
    l[..., 3] = np.floor(q * np.sqrt(q) * a / 10) * 10
    im.alpha_composite(Image.fromarray(l, "RGBA"))


def lined(im, fn):
    l = blank()
    fn(ImageDraw.Draw(l))
    im.alpha_composite(outline(l))


def seven(since, p):
    """WorkScene.Pose, a 7-frame clip."""
    return 5 if since < .1 else 6 if since < .22 else 0 if p < .2 else 1 if p < .4 else 2 if p < .6 else 3 if p < .88 else 4


def shaken(cuts, since):
    k = int(since * 14)
    return (4, -3, 2, -2, 1)[k] if cuts and k < 5 else 0


def grown(cuts, since, wait=1.3, each=.16):
    """How much of each of the five parts stands: taken one a go; after the fifth, bare for a moment, then back."""
    n = cuts % 5
    if n or not cuts:
        return [0.0 if i < n else 1.0 for i in range(5)]
    return [max(0.0, min(1.0, (since - wait - i * each) / .7)) for i in range(5)]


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


def reeds(im, cuts, since, t, first):
    PX, wl = OX + 55, FL - 5  # their middle, the water's face
    g, k, n = grown(cuts, since), shaken(cuts, since), cuts % 5
    full = sum(g) / 5
    if cuts and not n and since < 1.6:  # the fifth: it slips off over the water
        q = min(1, since / 1.5)
        lantern(im, PX + 3 + 44 * q * q, wl - 13 - 16 * q + 2 * sin(t * 2), 1 - .55 * q, 1 - .35 * q) if q < .96 else None
    elif cuts % 5 or full > .5 or first:
        lantern(im, PX + 3 + 1.5 * sin(t * .5), wl - 13 + 2 * sin(t * .5 + .2), min(1, .35 + .13 * n + .3 * max(0, sin(t * .7))) + .1)

    def stand(d):
        for i, (u, v) in reversed(list(enumerate(zip((-14, -7, 0, 8, 15), g)))):
            r = random.Random(i * 7 + 3)
            for j in range(8):
                x = PX + u + (j - 3.5) * 1.15
                h = (31 + r.uniform(-7, 6)) * v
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
        w += round(1.5 * sin(t + i * .3))
        d.line((PX - w, wl + 1 + i, PX + w, wl + 1 + i), fill=((116, 170, 140), (66, 116, 108), (96, 150, 128))[i] + (255 - i * 40,))
    if cuts and since < .7:  # what the sickle sends flying
        r = random.Random(cuts)
        for i in range(12):
            q = since * 14
            x, y = PX - 10 + r.uniform(-6, 8) + r.uniform(-1.6, 1.6) * q, wl - 12 - r.uniform(1, 2.8) * q + .2 * q * q
            if y < wl:
                d.line((x, y, x + 1, y - i % 2), fill=((154, 198, 104), (112, 168, 84), (222, 226, 158))[i % 3])


def wading(im, who, f, cuts, since, n, tint):
    """The forager, in over the knees: the water hides the rest."""
    b = blank()
    clip(b, "marsh_herb_beds_creel", n, 0)
    clip(b, who + "_forage_iron", f, 0)
    b = tinted(b, tint)
    q = blank()
    q.alpha_composite(b.crop((0, 0, CW, FL - 9)), (0, 4))
    im.alpha_composite(q)
    d = ImageDraw.Draw(im)
    for i, (w, c) in enumerate(((15, (142, 196, 164, 255)), (19, (52, 98, 96, 255)), (13, (104, 156, 136, 230)))):
        x = OX + 17
        d.line((x - w, FL - 5 + i, x + w, FL - 5 + i), fill=c)


# ---------------------------------------------------------------- the feather trail

EYES = (255, 226, 96)


def burrow(im, cuts, since, t):
    PX, b = OX + 57, FL - 2
    g, n = grown(cuts, since), cuts % 5
    pal = ((52, 92, 46), (78, 128, 56), (112, 164, 70), (156, 200, 92))

    def bank(d):
        for y in range(29):
            w = 24 * math.sqrt(1 - ((28 - y) / 29) ** 2)
            for x in range(int(PX - w), int(PX + w) + 1):
                q = (x * 7 + y * 11 + (x * y) % 5) % 9
                v = 3 - y / 9 - (x - PX) / 34 + (q < 2) - (q > 6)
                d.point((x, b - 28 + y), fill=pal[max(0, min(3, int(v)))])
    lined(im, bank)
    d = ImageDraw.Draw(im)
    for i in range(45):  # grass along the top
        x = PX - 22 + i
        y = b - 28 * math.sqrt(max(0, 1 - ((x - PX) / 24) ** 2))
        d.line((x, y + 1, x + (i % 3 - 1) + .8 * sin(t * .5 + x / 9), y - 2 - i * 5 % 3), fill=pal[1 + i * 7 % 3])
    d.ellipse((PX - 12, b - 20, PX + 14, b + 6), fill=(136, 98, 62))  # an arch of sticks round the hole
    for i in range(11):
        a = math.pi * (i + .5) / 11
        d.line((PX + 1 - 13 * math.cos(a), b - 7 - 13 * math.sin(a), PX + 1 - 10 * math.cos(a), b - 7 - 10 * math.sin(a)), fill=(92, 62, 42) if i % 2 else (180, 134, 86))
    d.ellipse((PX - 9, b - 17, PX + 11, b + 3), fill=(26, 18, 24))
    d.rectangle((PX - 24, b + 1, PX + 24, b + 6), fill=(0, 0, 0, 0))
    for i in range(24):  # trodden earth before it
        x = PX - 22 + i * 1.9
        d.line((x, b, x + 1, b + (i % 3 == 0)), fill=(146, 108, 70))
    peep = cuts and not n and since < 1.7
    look = 0 if not peep else 1 if (since % .7) > .1 else 0
    if peep and look:
        for x in (-3, 4):
            d.rectangle((PX + x, b - 10, PX + x + 2, b - 7), fill=EYES)
            d.rectangle((PX + x, b - 9, PX + x, b - 8), fill=(40, 26, 20))
    elif not peep and n >= 2 and (t * .5) % 1 > .3:  # something stirs in there
        for x in (-2, 3):
            d.rectangle((PX + x, b - 9, PX + x + 1, b - 8), fill=shade(EYES, .35 + .13 * n))
    spots = ((-20, 1), (-15, -8), (-7, 3), (14, 2), (17, -12))
    for i, v in enumerate(g):
        if v <= 0:
            continue
        x, y = PX + spots[i][0], b - 2 + spots[i][1] - (1 - v) * 34  # new ones float down
        x += (1 - v) * 7 * math.sin(v * 9 + i)
        w = i % 2
        lined(im, lambda d: (d.line((x, y, x + 2, y - 3, x + 4, y - 7 + w), fill=(250, 248, 242)), d.line((x + 1, y, x + 4, y - 3, x + 5, y - 6 + w), fill=(214, 208, 204)), d.line((x + 2, y - 4, x + 2, y - 6), fill=(250, 248, 242))))


# ---------------------------------------------------------------- a Lightkeeper

def lightkeeper(im, f, t, caught=False):
    """A wet black robe with a lamp where the head should be; it turns to look, and its light goes over you."""
    X, b, look = OX + 47, FL - 1, caught or 13 <= f < 19
    way = -1 if look else 1
    hx, hy = X + way, b - 30 + (1 if f % 12 > 5 and not look else 0)
    yy, xx = np.mgrid[0:CH, 0:CW].astype(float)
    dx, dy = (xx - hx) * way, yy - hy
    q = np.clip(1.15 - np.abs(dy - dx * (.32 if caught else -.04)) / (4 + np.clip(dx, 0, 99) * .22), 0, 1) * np.clip(1.1 - dx / 74, 0, 1) * (dx > 2)
    l = np.zeros((CH, CW, 4), np.uint8)
    l[..., :3] = (176, 250, 126)
    l[..., 3] = np.floor(q * (150 if look else 80) / 12) * 12
    im.alpha_composite(Image.fromarray(l, "RGBA"))
    glow(im, hx, hy, 24, (130, 240, 96), 150)
    tones = ((16, 24, 34), (30, 44, 56), (48, 68, 80), (84, 112, 112))

    def robe(d):
        for j in range(26):
            u = j / 25
            w = 5 + 4 * min(1, j / 5) + (1.2 if 5 < j < 12 else 0) + 4 * max(0, u - .5) * 1.4
            s = -way * 2.4 * u * u + .7 * sin(t * .5 + u)
            for x in range(int(-w), int(w) + 1):
                if j > 23 and (x + int(t * 2)) % 3 == 0:
                    continue
                v = 1.3 + way * x / w * 1.1 - (.9 if (x * 3 + j // 4) % 7 < 2 else 0) - (j == 12) + (j < 2)
                d.point((X + x + s, b - 25 + j), fill=tones[max(0, min(3, int(v)))])
        d.rectangle((X - 9, b - 12, X - 5, b - 7), fill=(150, 98, 56))  # what they've gathered, at the hip
        d.line((X - 8, b - 13, X - 6, b - 13), fill=(226, 184, 92))
        a = 4 * sin(t * .25)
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
    if caught:
        lined(im, lambda d: [d.rectangle((hx - 14, hy - 8 + p, hx - 12, hy - 8 + q), fill=(240, 80, 60)) for p, q in ((0, 5), (7, 8))])


# ---------------------------------------------------------------- Grubb

GRUBB = ["....y.y.y...", "....yyyyy...", "g...gGGGg..g", "gg.gGGGGGggg", ".ggGeGGeGgg.", ".LGGkGGkGg..", "LLGGGGGGg...", ".L.GddddG...", "...rGGGr....",
         "..GrrrrrG...", "..Grrrrrg...", "..G.rrr.g...", "...bbbbb....", "...gg.gg....", "..bbb.bbb..."]
GREEN = {"y": (255, 212, 84), "g": (80, 146, 56), "G": (136, 196, 76), "L": (180, 228, 108), "e": (255, 246, 170), "k": (34, 46, 14), "d": (44, 60, 20),
         "r": (178, 62, 54), "b": (104, 74, 48)}


SHRIMP = [".ooo..", "ohhoo.", "ko..oo", "....oo", "..too."]
PINK = {"o": (250, 138, 88), "h": (255, 198, 152), "k": (92, 40, 32), "t": (214, 92, 56)}


def grubb(im, f, t, caught=False):
    """Knee-high, with a sack bigger than he is, a hen looking out of it. On tiptoe down the shrimp; then he looks round."""
    b, look = FL - 1, caught or 13 <= f < 19
    step = 0 if look else (f // 3) % 2
    X = OX + 40 + (0 if look else (1, 2, 2, 1)[f // 3 % 4])
    d = ImageDraw.Draw(im)
    for i in range(2):  # the trail he's on
        for j, row in enumerate(SHRIMP):
            for q, ch in enumerate(row):
                if ch != ".":
                    d.point((OX + 68 + i * 11 + q, b - 5 + j - i % 2), fill=PINK[ch])

    def bag(d):
        d.ellipse((X - 9, b - 24 - step, X + 11, b - 2), fill=(178, 146, 94))
        d.ellipse((X + 1, b - 20 - step, X + 11, b - 2), fill=(138, 108, 68))
        d.rectangle((X - 5, b - 27 - step, X + 3, b - 23 - step), fill=(178, 146, 94))
        d.line((X - 6, b - 23 - step, X + 4, b - 23 - step), fill=(112, 74, 46))
        d.line((X - 6, b - 17 - step, X - 7, b - 9 - step), fill=(222, 194, 140))
        h = b - 28 - step - (1 if f % 8 > 5 else 0)
        d.rectangle((X - 4, h - 5, X, h + 1), fill=(250, 246, 236))  # one of Odda's
        d.rectangle((X - 3, h - 7, X - 1, h - 6), fill=(222, 58, 50))
        d.rectangle((X - 6, h - 3, X - 5, h - 2), fill=(246, 178, 60))
    lined(im, bag)
    d.point((X - 3, b - 31 - step - (1 if f % 8 > 5 else 0)), fill=(24, 16, 12))

    def him(d):
        for j, row in enumerate(GRUBB):
            for i, ch in enumerate(row):
                if ch != ".":
                    d.point((X + 10 + (i if look else 11 - i), b - 14 + j - step), fill=GREEN[ch])
    lined(im, him)
    if look:
        at = (X + 15, b - 27)
        if caught:
            lined(im, lambda d: [d.rectangle((at[0], at[1] + p, at[0] + 1, at[1] + q), fill=(240, 80, 60)) for p, q in ((0, 5), (7, 8))])
        else:
            lined(im, lambda d: [d.rectangle((at[0] + p, at[1] + q, at[0] + u, at[1] + v), fill=(255, 250, 236)) for p, q, u, v in ((0, 0, 4, 1), (4, 1, 5, 3), (2, 4, 4, 4), (2, 4, 3, 5), (2, 7, 3, 8), (0, 0, 1, 2))])


# ---------------------------------------------------------------- the starstone

def starstone(im, cuts, since, t):
    X, b = OX + 47, FL - 3
    n, k = cuts % 5, shaken(cuts, since)
    left = [0.0 if i < n else 1.0 for i in range(5)]
    drop = None
    if cuts and not n:  # the fifth broke it up: another piece comes down
        left = [1.0 if since > 1.5 else 0.0] * 5
        drop = (since - 1.1) / .4 if 1.1 < since < 1.5 else None
    lit = sum(left)
    glow(im, X, b - 12, 40, (255, 206, 110), (60 + 26 * lit + 14 * sin(t * .5)) if lit else 46)
    if cuts and not n and 1.5 < since < 1.9:
        glow(im, X, b - 8, 46, (255, 244, 206), 230 * (1.9 - since) / .4)

    def crater(d):
        d.ellipse((X - 21, b - 5, X + 21, b + 4), fill=(92, 80, 152))
        d.ellipse((X - 16, b - 4, X + 16, b + 2), fill=(44, 34, 84))
        for x, w in ((-21, 6), (-14, 5), (12, 6), (17, 5), (-3, 5), (5, 5)):
            y = b + 1 + (2 if abs(x) < 10 else 0)
            d.rectangle((X + x, y - 3, X + x + w, y + 1), fill=(118, 104, 182))
            d.line((X + x, y - 3, X + x + w, y - 3), fill=(170, 156, 230))
    lined(im, crater)
    #        foot, wide, high, lean: the nearest goes first
    parts = ((-12, 7, 15, -5), (-6, 8, 25, -3), (12, 7, 16, 9), (7, 8, 24, 8), (0, 10, 34, 5))
    for i in (4, 3, 1, 2, 0):
        if left[i]:
            o, w, h, l = parts[i]
            lined(im, lambda d: blade(d, X + o + k * .5, b, w, h, l + k * .5, .94 + .06 * sin(t + i * .2) + (.08 if k else 0)))
    d = ImageDraw.Draw(im)
    if lit:
        x, y = X + 5, b - 20
        q = (0, 1, 3, 4, 3, 1, 0, 0)[int(t * 6) % 8]
        d.line((x - q, y, x + q, y), fill=(255, 255, 250))
        d.line((x, y - q, x, y + q), fill=(255, 255, 250))
    r = random.Random(cuts)
    if cuts and since < .8:  # splinters
        for i in range(26 if not n else 12):
            q = since * 14
            x, y = X - 8 + r.uniform(-5, 9) + r.uniform(-2.2, 2.4) * q, b - 14 - r.uniform(.6, 3) * q + .24 * q * q
            if y < b + 2:
                d.rectangle((x, y, x + i % 2, y + i % 3 // 2), fill=((255, 250, 222), (255, 220, 128), (214, 150, 74))[i % 3])
    if cuts and not n and since < 1.6:  # its light goes home, up to the rift
        for i in range(16):
            q = since / 1.5 - i * .03
            if 0 < q < 1:
                d.rectangle((X - 9 + i * 1.3 + 46 * q * q, b - 6 - 74 * q - i % 4 * 2, X - 9 + i * 1.3 + 46 * q * q + i % 2, b - 5 - 74 * q - i % 4 * 2), fill=((255, 246, 208), (255, 220, 140), (206, 190, 255))[int(q * 3)])
    if drop is not None:
        x, y = X + 40 * (1 - drop), b - 6 - 84 * (1 - drop)
        for i in range(22):
            d.line((x + i * 1.1, y - i * 2.2, x + i * 1.1 + 1, y - i * 2.2), fill=(255, 236, 180, int(255 * (1 - i / 22))))
        lined(im, lambda d: blade(d, x, y + 6, 8, 14, 4))


# ---------------------------------------------------------------- a lane

def lane(step, i, at, look="day", caught=False):
    """Worker i's lane `at` seconds in: the canvas, how far their go is, seconds since the last landed, goes done."""
    secs, tint, who = SECS[step], TINT.get(step) or HOURS[look], WHO[i]
    cuts, since = int(at / secs), at % secs
    p, im = since / secs, blank()
    sack = cuts and since * 14 < 16
    n = cuts - 1 if (cuts and since * 14 < 10) or sack and step in ("quest_slip_past", "quest_stake_out") else cuts
    have = 0 if n == 0 else (n - 1) % 5 + 1
    if step in ("quest_wade_reeds", "quest_follow_feathers"):
        f = seven(since, p)
        if step == "quest_wade_reeds":
            reeds(im, cuts, since, at, cuts == 0)
            wading(im, who, f, cuts, since, have, tint)
        else:
            t = blank()
            burrow(t, cuts, since, at)
            clip(t, "henhouse_creel", have, 0)
            clip(t, who + "_forage_iron", f, 0)
            im.alpha_composite(tinted(t, tint))
        if cuts and since * 14 < 10:
            clip(im, ("marsh_herb_beds" if step == "quest_wade_reeds" else "henhouse") + "_find", int(since * 14), fp.TOSS)
    elif step == "quest_mine_starstone":
        starstone(im, cuts, since, at)
        b = blank()
        clip(b, who + "_mine_iron", seven(since, p), 0)
        im.alpha_composite(tinted(b, tint))
    else:
        cast = int((since - .22) * 12)
        f = 24 if since < .1 and cuts else 25 if since < .22 and cuts else 26 + cast if cuts and cast < 14 else min(23, int(p * 24))
        f = 16 if caught else f
        job = "npc_guard" if step == "quest_slip_past" else "npc_farmer"  # whose cover and sack: a crate, a bale of straw
        t = blank()
        (lightkeeper if step == "quest_slip_past" else grubb)(t, f, at, caught)
        im.alpha_composite(t if step == "quest_slip_past" else tinted(t, (236, 236, 250)))
        t = blank()
        clip(t, who + "_creep_strip", f, 0)
        clip(t, job + "_creel", have, tp.SACK[0])
        im.alpha_composite(tinted(t, tint))
        if sack:
            clip(im, job + "_find", int(since * 14), tp.BURST[0])
    return im, p, since, cuts
