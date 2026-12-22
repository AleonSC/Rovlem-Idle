"""Mockup: Thieving's animation bar in the strips' style (farm, wood, fishing, mining): 2x pixels, a living place per job that
follows the hour, a progress plate under each hired worker, and a proper theft.

A mark: hide behind something, creep out, freeze when they look round, lift the purse, and off with it to the loot sack,
which fills over five. A chest: kneel and work the pick until the lid springs open. A break-in or heist: force the shutters
or spin the vault's wheel. Caught: they shout and you see stars while a worker's plate drains red.
Run: python3 mockups/thieving-strip/make.py [quick]   (Pillow + numpy)."""
import importlib.util
import math
import os
import random
import sys
from functools import lru_cache
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw

OUT = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("fishmock", os.path.join(OUT, "..", "fishing-strip", "make.py"))
fm = importlib.util.module_from_spec(_s)
_s.loader.exec_module(fm)
sys.path.insert(0, OUT)
import places as pl  # noqa: E402

m, fs, art, shade, W, H, CX, TAU = fm.m, fm.fs, fm.art, fm.shade, fm.W, fm.H, fm.CX, math.tau
m.OUT = OUT
ACT, FILL = 48, 5
LW, OX, FEET = 116, 18, 61
OY = FEET + 1 - 47
# place: job, its name, what kind, the loot shown, what they hide behind
JOBS = {
    "farmstead": ("npc_farmer", "Farmer", "hay"), "docks": ("npc_fisherman", "Fisherman", "barrel"),
    "guardhouse": ("npc_guard", "Guard", "crate"), "market": ("npc_merchant", "Merchant", "barrel"),
    "warehouses": ("npc_courier", "Courier", "crate"), "estate": ("npc_noble", "Noble", "bush"),
    "bank": ("npc_banker", "Banker", "urn"), "barracks": ("npc_knight", "Knight", "barrel"),
    "tower": ("npc_archmage", "Archmage", "books"), "palace": ("npc_treasurer", "Royal Treasurer", "urn"),
}
OTHER = {
    "chest_farmhouse": ("farmstead", "Farmhouse Chest"), "chest_royal_strongbox": ("palace", "Royal Strongbox"),
    "breakin_townhouse": ("market", "Townhouse"), "breakin_estate": ("estate", "Noble Estate"),
    "heist_bank_vault": ("bank", "Bank Vault"),
}
NAME = {j: n for j, n, _ in JOBS.values()}
NAME.update({j: n for j, (_, n) in OTHER.items()})
PLACE = {v[0]: k for k, v in JOBS.items()}
PLACE.update({j: p for j, (p, _) in OTHER.items()})
COVER = {k: v[2] for k, v in JOBS.items()}


@lru_cache(8)
def back(place, look, f):
    t = f / ACT % 1
    _, amb, (_, sc, strength), lamps = fs.LOOKS[look]
    tint = np.array(pl.SKY.get(place, (1, 1, 1)))
    ox, oy = CX + 40, 22 if look in ("dawn", "dusk") else 9
    sky = fs._sky(look).astype(float) * tint
    dist = fs._dist(ox, oy)
    sky += (np.array((255, 246, 214)) - sky) * (np.clip(1 - dist / 40, 0, 1) * (.25 if look == "night" else .6))[..., None]
    sky[dist < 5.4] = (226, 232, 246) if look == "night" else (255, 250, 224)
    im = Image.fromarray(sky.clip(0, 255).astype(np.uint8), "RGB").convert("RGBA")
    if look == "night":
        im.alpha_composite(art("FarmStrip/stars_0"))
    cl = {"night": (74, 90, 136), "dawn": (255, 226, 210), "day": (255, 255, 250), "dusk": (255, 190, 150)}[look]
    im.paste(Image.new("RGBA", (W, H), tuple(int(a * b) for a, b in zip(cl, tint)) + (255,)), (0, 0), art("FarmStrip/clouds_light").getchannel("A"))
    s = pl.draw(place, t)
    light = np.array(amb) + np.array(sc) * strength * np.clip(1 - fs._dist(ox, 26, 1.6) / 420, 0, 1)[..., None]
    light = light * (1 - .16 * np.clip((fs.YY - 62) / 10, 0, 1))[..., None]
    for x, y, r, c, k, always in s.lamps:
        k *= max(lamps, .45) if always else lamps
        if k > .02:
            g = np.clip(1 - fs._dist(x, y) / r, 0, 1)
            pool = np.clip(1 - fs._dist(x, pl.G + 10, 3.2) / (r * 1.1), 0, 1) * (.55 if y > 10 else 0)
            light = light + np.array(c) * (k * (1.15 * g * g + .8 * pool * pool))[..., None]
    a = np.asarray(s.im).astype(float)
    col = a[..., :3] * light
    far = np.where(fs.YY < pl.G, .2, 0)[..., None] * (1.0 if place in ("market", "warehouses", "guardhouse") else .5)
    col += (np.array(fs.LOOKS[look][0][2], float) * tint - col) * far
    lit = Image.fromarray(col.clip(0, 255).astype(np.uint8), "RGB").convert("RGBA")
    d = ImageDraw.Draw(lit)
    for i, (x, y, w, h, c, always) in enumerate(s.wins):
        on = always or lamps > .7 and i % 7 != 3 or lamps > .3 and i % 3 == 0
        if on:
            k = .94 + .06 * math.sin(TAU * (t * 2 + i * .3))
            d.rectangle((x, y, x + w - 1, y + h - 1), fill=shade(c, k))
            if h > 5 and w < 9:
                d.line((x + w // 2, y, x + w // 2, y + h - 1), fill=shade(c, .66))
                d.line((x, y + h // 2, x + w - 1, y + h // 2), fill=shade(c, .66))
    for kind, p, c, always in s.glow:
        if not always and lamps < .3:
            continue
        if place in ("estate", "bank") and look != "night" and kind != "p":  # seen through glass: the light outside dims them
            c = tuple(int(v * q) for v, q in zip(c, np.clip(np.array(amb) * 1.02, 0, 1)))
        elif place in ("estate", "bank"):
            c = shade(c, .82)
        if kind == "e":
            d.ellipse(p, fill=c)
        elif kind == "r":
            d.rectangle(p, fill=c)
        elif kind == "p":
            d.point(p, fill=c)
        elif kind == "l":
            d.line(p, fill=c)
        elif kind == "arc":
            d.ellipse(p, outline=c)
        else:
            d.polygon(p, fill=c)
    alpha = Image.fromarray(np.maximum(a[..., 3], np.asarray(lit)[..., 3] * 0).astype(np.uint8))
    if place == "tower":  # glows over the open sky too
        g = Image.new("L", (W, H))
        gd = ImageDraw.Draw(g)
        for kind, p, c, _ in s.glow:
            (gd.polygon if kind == "poly" else gd.line if kind == "l" else gd.point if kind == "p" else gd.ellipse)(p, fill=255) if kind != "arc" else None
        alpha = Image.fromarray(np.maximum(np.asarray(alpha), np.asarray(g)))
    im.paste(lit, (0, 0), alpha)
    out = fs._dither(np.asarray(im)[..., :3].astype(float)).astype(float)
    if place == "tower" or look in ("night", "dusk") and place in ("farmstead", "estate"):  # motes, fireflies
        c, r = np.array((206, 170, 255) if place == "tower" else (222, 255, 130)), random.Random(4)
        for _ in range(34):
            x, y, ph = r.randrange(W), r.randint(16, 56), r.random()
            b = math.sin(((t + ph) % 1) * math.pi)
            if b > .3:
                X, Y = (x + round(4 * math.sin(TAU * (t + ph)))) % W, y - round(6 * ((t + ph) % 1))
                out[Y, X] = out[Y, X] * (1 - b) + c * b
    return Image.fromarray(out.clip(0, 255).astype(np.uint8), "RGB").convert("RGBA")


# ---------------------------------------------------------------- the thief

BARE = [False]  # a crowded phone: the workers have no cover or sack


def cover(im, kind, x):
    """What they hide behind, x its middle: its top."""
    if BARE[0]:
        return FEET
    b, top = FEET + 1, [0]

    def draw(d):
        if kind == "barrel":
            pl.barrel(d, x - 6, b), d.rectangle((x + 4, b - 11, x + 6, b), fill=(108, 72, 44)), d.line((x + 4, b - 9, x + 6, b - 9), fill=(92, 92, 100))
            top[0] = b - 12
        elif kind == "crate":
            pl.crate(d, x - 7, b, 14)
            top[0] = b - 13
        elif kind == "hay":
            d.rectangle((x - 9, b - 11, x + 9, b), fill=(226, 184, 86))
            for i in range(22):
                q, y = x - 9 + i * 7 % 18, b - 10 + i * 5 % 10
                d.line((q, y, q + 1, y), fill=(188, 142, 58) if i % 2 else (246, 214, 124))
            for q in (x - 4, x + 4):
                d.line((q, b - 11, q, b), fill=(150, 96, 54))
            top[0] = b - 11
        elif kind == "bush":
            for q, y, z in ((-6, -5, 5), (6, -5, 5), (0, -7, 6)):
                d.ellipse((x + q - z, b + y - z, x + q + z, b + y + z - 1), fill=(58, 112, 62))
            for i in range(26):
                a = i * 2.4
                q, y = x + math.cos(a) * (i % 9), b - 6 + math.sin(a) * (i % 6)
                d.point((q, y), fill=(98, 156, 84) if i % 3 else (232, 120, 140))
            top[0] = b - 12
        elif kind == "books":
            for i, (c, o, w) in enumerate((((150, 62, 74), 0, 8), ((72, 104, 160), 1, 7), ((196, 150, 70), -1, 7), ((94, 74, 142), 0, 6))):
                y = b - i * 3
                d.rectangle((x - w + o, y - 2, x + w + o, y), fill=c)
                d.line((x - w + o + 1, y - 1, x + w + o - 2, y - 1), fill=(240, 230, 204))
            top[0] = b - 12
        else:  # an urn of flowers
            d.polygon([(x - 7, b - 10), (x + 7, b - 10), (x + 4, b), (x - 4, b)], fill=(206, 200, 206))
            d.polygon([(x + 2, b - 10), (x + 7, b - 10), (x + 4, b), (x + 1, b)], fill=(164, 156, 170))
            d.rectangle((x - 8, b - 12, x + 8, b - 10), fill=(228, 222, 226))
            d.line((x - 5, b - 6, x + 5, b - 6), fill=(226, 184, 92))
            top[0] = b - 12
    fm.lay(im, draw)
    return top[0]


def sack(im, x, b, n, gem=False):
    """The loot sack: fatter with each haul, coins showing at the neck."""
    if BARE[0]:
        return
    def draw(d):
        w, h = 4 + n * .55, 6 + n * .8
        c = (178, 142, 96)
        d.ellipse((x - w, b - h, x + w, b), fill=c)
        d.rectangle((x - w + 1, b - 2, x + w - 1, b), fill=c)
        d.ellipse((x + w * .2, b - h + 1, x + w, b - 1), fill=shade(c, .8))
        d.line((x - w + 2, b - h + 3, x - w + 2, b - 3), fill=shade(c, 1.22))
        if n:
            for i in range(n):
                q = x - 2 + i * 1.2
                d.rectangle((q, b - h - (i % 2) - 1, q + 1, b - h), fill=(250, 214, 104) if not gem or i % 2 else (196, 120, 240))
        d.line((x - 3, b - h + 1, x + 3, b - h + 1), fill=(120, 78, 50))
    fm.lay(im, draw)


def purse(d, x, y, c=(150, 92, 56)):
    d.ellipse((x - 3, y - 2, x + 3, y + 4), fill=c, outline=(24, 16, 12))
    d.line((x - 1, y - 3, x + 1, y - 3), fill=(24, 16, 12))
    d.point((x - 1, y), fill=shade(c, 1.4))
    d.point((x + 1, y + 1), fill=(250, 214, 104))


def spark(d, x, y, k, c=(255, 240, 170)):
    if k < 5:
        q = (1, 3, 4, 3, 1)[k]
        d.line((x - q, y, x + q, y), fill=c)
        d.line((x, y - q, x, y + q), fill=c)
        d.point((x, y), fill=(255, 255, 255))


def fig(im, who, x, dy=0, duck=0, kneel=False):
    """The body x px along, dy up, ducked by taking rows out of the legs."""
    b = m.body(who, dy, kneel) if kneel else m.body(who, 0)
    if duck:
        q = Image.new("RGBA", b.size)
        q.paste(b.crop((0, 0, 48, 38 - duck)), (0, duck))
        q.paste(b.crop((0, 38, 48, 48)), (0, 38))
        b = q
    layer = Image.new("RGBA", im.size)
    layer.paste(b, (OX + x, OY - (0 if kneel else dy)))
    im.alpha_composite(layer)


def mark(im, npc, dx, look_back=False, dy=0, clip="idle", fr=0):
    a = art("Anim/%s_%s" % (npc, clip))
    a = a.crop((fr * 48, 0, fr * 48 + 48, 48)).copy()
    if look_back:  # the eyes go to the thief: they are the dark pixels with face on both sides
        p = a.load()
        for y in range(8, 32):
            e = [x for x in range(2, 40) if p[x, y][3] and sum(p[x, y][:3]) < 170 and any(sum(p[x + q, y][:3]) > 430 and p[x + q, y][0] > p[x + q, y][2] + 30 for q in (-1, 1))
                 and sum(p[x, y - 1][:3]) > 300]
            if 1 <= len(e) <= 3:
                for x in e:
                    if sum(p[x - 1, y][:3]) > 430:
                        p[x - 1, y], p[x, y] = p[x, y], p[x - 1, y]
    layer = Image.new("RGBA", im.size)
    layer.paste(a, (OX + 32 + dx, OY + dy))
    im.alpha_composite(layer)


def bubble(im, x, y, ch, c):
    def draw(d):
        if ch == "?":
            for a in ((0, 0, 4, 1), (4, 1, 5, 3), (2, 4, 4, 4), (2, 4, 3, 5), (2, 7, 3, 8), (0, 0, 1, 2)):
                d.rectangle((x + a[0], y + a[1], x + a[2], y + a[3]), fill=c)
        else:
            d.rectangle((x, y, x + 2, y + 5), fill=c)
            d.rectangle((x, y + 7, x + 2, y + 8), fill=c)
    fm.lay(im, draw)


HIDE, HALF, REACH = -8, -3, 7


def pick(im, npc, place, who, k, n):
    """A pocket picked. Frame 0 is the purse coming away."""
    d = ImageDraw.Draw(im)
    kind, cx = COVER[place], OX + 8
    if k < 5:
        x, duck, dy = REACH, 0, 0
    elif k < 13:  # away on tiptoe
        x, duck, dy = round(REACH + (HIDE - REACH) * (k - 4) / 8), 1, 1 if k % 3 else 0
    elif k < 19:
        x, duck, dy = HIDE, 4, 0
    elif k < 27:  # out they creep
        x, duck, dy = round(HIDE + (HALF - HIDE) * (k - 18) / 8), 3 if k < 22 else 1, 1 if k % 4 > 1 else 0
    elif k < 34:  # and freeze
        x, duck, dy = HALF, 5 if k > 27 else 2, 0
    elif k < 44:
        x, duck, dy = round(HALF + (REACH - HALF) * (k - 33) / 10), 1, 1 if k % 4 > 1 else 0
    else:
        x, duck, dy = REACH, 0, 0
    looking = 26 <= k < 35
    d.ellipse((OX + 8 + x, FEET - 1, OX + 28 + x, FEET + 2), fill=(20, 24, 14, 90))
    mark(im, npc, 0, looking, 0, "idle", 0 if k % 24 < 12 or looking else 1)
    if looking and k < 34:
        bubble(im, OX + 48, OY + (3 if npc not in ("npc_banker", "npc_archmage") else 0) - (1 if k < 28 else 0) - 5, "?", (255, 250, 236))
    fig(im, who, x, dy, duck)
    bx = OX + 17 + x
    if k < 5:
        h = (27 + x - k * 1.5, 30 - k)
    elif k < 13:
        h = (22 + x, 27)
    elif k >= 44:
        h = (20 + x + (k - 43) * 2, 33 - (k - 43) * .5)
    elif k >= 34:
        h = (23 + x, 30 + (k // 2) % 2)
    else:
        h = (21 + x, 34 + min(duck, 3))
    top_layer = Image.new("RGBA", im.size)
    td = ImageDraw.Draw(top_layer)
    if k < 9:
        purse(td, OX + h[0] + 2, OY + h[1] + 3)
    im.alpha_composite(top_layer)
    fm.hand(im, who, h[0], h[1], (17 + x, 29))
    if k < 5:
        spark(ImageDraw.Draw(im), OX + 46, OY + 30, k)
    cover(im, kind, cx)
    got, cx, top = n if k >= 12 else n - 1, cx - 13, FEET + 1  # the sack stands beside it
    sack(im, cx, top, 0 if got <= 0 else (got - 1) % FILL + 1)
    if 9 <= k < 12:  # tossed in the sack
        u = (k - 8) / 4
        sx, sy = OX + 24 + x, OY + 27
        purse(ImageDraw.Draw(im), sx + (cx - sx) * u, sy + (top - 11 - sy) * u - 8 * math.sin(math.pi * u))
    elif 12 <= k < 17:
        spark(ImageDraw.Draw(im), cx + 1, top - 11, k - 12)


def caught(im, npc, place, who, k):
    """They felt it: the shout, and you see stars."""
    d = ImageDraw.Draw(im)
    d.ellipse((OX + 11, FEET - 1, OX + 31, FEET + 2), fill=(20, 24, 14, 90))
    jump = (3, 4, 3, 1)[k] if k < 4 else 0
    mark(im, npc, 0, True, -jump)
    if k < 30:
        bubble(im, OX + 48, OY - 6 - (k < 3) * 2 + (0 if npc != "npc_archmage" else -1), "!", (232, 66, 52))
    st = art("Anim/%s_steal_stunned%s" % (who, "")).crop((k // 3 % 4 * 48, 0, k // 3 % 4 * 48 + 48, 48))
    l = Image.new("RGBA", im.size)
    l.paste(st, (OX + 1, OY))
    im.alpha_composite(l)
    cover(im, COVER[place], OX + 8)
    sack(im, OX - 5, FEET + 1, 3)


@lru_cache(None)
def chest(job):
    a = art("Anim/%s_idle" % job).crop((0, 0, 48, 48))
    return a, a.getbbox()


def tool(im, hx, hy, a, bar=False):
    def draw(d):
        L = 13 if bar else 5
        x, y = OX + hx, OY + hy
        d.line((x - math.cos(a) * 3, y + math.sin(a) * 3, x + math.cos(a) * L, y - math.sin(a) * L), fill=(70, 74, 88) if bar else (214, 222, 232), width=2 if bar else 1)
        if bar:
            d.point((x + math.cos(a) * L, y - math.sin(a) * L - 1), fill=(190, 196, 210))
    fm.lay(im, draw)


def lock(im, job, place, who, k, n):
    """A chest: the pick feels for the pins (three clicks), then the lid springs."""
    d = ImageDraw.Draw(im)
    a, (x0, y0, x1, y1) = chest(job)
    X, open_ = OX + 32, k < 14
    lid = y0 + 9
    up = (5, 8, 9, 9, 9, 9, 9, 9, 9, 8, 7, 5, 3, 1)[k] if open_ else 0
    gem = "royal" in job
    if open_:  # light out of it
        g = Image.new("RGBA", im.size)
        gd = ImageDraw.Draw(g)
        s = max(0, 1 - k / 13)
        for w, al in ((15, 40), (11, 66), (7, 96)):
            gd.polygon([(X + x0 + 4, OY + lid), (X + x1 - 4, OY + lid), (X + x1 - 4 + w * .5, OY + lid - 9 - w), (X + x0 + 4 - w * .5, OY + lid - 9 - w)], fill=(255, 226, 130, int(al * s)))
        im.alpha_composite(g)
        im.paste(a.crop((x0, y0, x1, lid)), (X + x0, OY + y0 - up), a.crop((x0, y0, x1, lid)))
        d.rectangle((X + x0 + 2, OY + lid - up, X + x1 - 3, OY + lid), fill=(52, 34, 30))
        r = random.Random(3)
        for i in range(9):
            q = X + x0 + 4 + i * (x1 - x0 - 9) // 8
            d.ellipse((q - 1, OY + lid - 1 - r.randint(0, 2), q + 2, OY + lid + 2), fill=(250, 208, 96) if not gem or i % 3 else (120, 226, 240))
        im.paste(a.crop((x0, lid, x1, y1)), (X + x0, OY + lid), a.crop((x0, lid, x1, y1)))
    else:
        j = 1 if k in (24, 33, 42) else 0
        im.alpha_composite(a, (X, OY - j))
    d = ImageDraw.Draw(im)
    kn = k >= 14
    fig(im, who, 3, 0 if k % 8 < 4 else 0, 5 if kn else 2)
    kx, ky = x0 + 32 + 3, 38
    if kn:
        w = math.sin(k * 1.4) * 1.4
        tool(im, kx - 6, ky + w * .4, .1 + w * .16)
        fm.hand(im, who, kx - 7, ky + w * .4, (20, 33))
        for i, at in enumerate((24, 33, 42)):  # a click for each pin
            if at <= k < at + 5:
                spark(ImageDraw.Draw(im), X + (x0 + x1) // 2, OY + 36, k - at)
    else:
        fm.hand(im, who, kx - 6 - (k if k < 6 else 12 - k if k < 12 else 0) * .8, 33 - (k < 6) * 2, (20, 31))
    cx, sx = OX + 4, OX + 41
    b = FEET + 1
    got = n if k >= 9 else n - 1
    sack(im, cx, b, 0 if got <= 0 else (got - 1) % FILL + 1, gem)
    if k < 10:
        for i in range(4):
            u = (k - i) / 6
            if 0 <= u <= 1:
                q, y = X + 16 + (cx - X - 16) * u, OY + lid + (b - 10 - OY - lid) * u - 24 * math.sin(math.pi * u)
                c = (250, 208, 96) if i % 2 or not gem else (190, 120, 240)
                d.rectangle((q - 1, y - 1, q + 1, y + 1), fill=c, outline=None)
                d.point((q - 1, y - 1), fill=(255, 250, 220))


def smash(im, job, place, who, k, n):
    """A break-in: a stretch of the building's own wall, its shutters forced. A vault: the wheel spun, the door swung open."""
    X, b, top, vault = OX + 35, FEET + 1, 14, "vault" in job
    wall = {"market": (232, 206, 168), "estate": (232, 216, 192), "bank": (120, 122, 138)}[place]
    op = [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, .9, .7, .45, .2][k] if k < 14 else 0

    def house(d):
        d.rectangle((X, top, X + 33, b), fill=wall)
        d.rectangle((X + 30, top, X + 33, b), fill=shade(wall, .8))
        r = random.Random(5)
        for _ in range(26):
            q, y = X + r.randint(1, 27), r.randint(top + 2, b - 3)
            d.line((q, y, q + 3, y), fill=shade(wall, r.choice((.88, 1.08))))
        if vault:
            for y in (top + 4, b - 5):
                for q in range(X + 3, X + 32, 5):
                    d.point((q, y), fill=(214, 216, 228))
            d.rectangle((X, top, X + 33, top + 1), fill=(232, 190, 92))
        else:
            roof = (176, 82, 58) if place == "market" else (92, 104, 130)
            d.polygon([(X - 3, top), (X + 36, top), (X + 33, top - 8), (X, top - 8)], fill=roof)
            for y in range(top - 7, top, 3):
                d.line((X - 1, y, X + 34, y), fill=shade(roof, .76))
            d.rectangle((X, b - 5, X + 33, b), fill=(136, 128, 130))
            d.rectangle((X + 6, 27, X + 26, 48), fill=(74, 52, 40))
            d.rectangle((X + 5, 48, X + 27, 50), fill=(110, 78, 56))
    fm.lay(im, house)
    d = ImageDraw.Draw(im)
    if vault:
        cx, cy = X + 16, 38
        d.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=(24, 16, 12))
        d.ellipse((cx - 13, cy - 13, cx + 13, cy + 13), fill=(255, 214, 110) if op else (90, 92, 106))
        if op:
            r = random.Random(2)
            for i in range(26):
                q, y = cx + r.randint(-8, 9), cy + 10 - r.randint(0, 11)
                d.rectangle((q, y, q + 2, y + 1), fill=r.choice([(255, 236, 150), (226, 166, 60), (250, 206, 90)]))
        w = 12 * (1 - op * .72)
        q = cx + 12 * op * .9
        d.ellipse((q - w, cy - 12, q + w, cy + 12), fill=(164, 170, 186), outline=(24, 16, 12))
        d.arc((q - w + 2, cy - 10, q + w - 2, cy + 10), 160, 290, fill=(222, 228, 238))
        turn = (k - 14) * .16 + math.sin(k * .8) * .1
        for i in range(6):
            a = turn + i * TAU / 6
            d.line((q, cy, q + math.cos(a) * w * .62, cy + math.sin(a) * 7.4), fill=(70, 74, 90))
        d.ellipse((q - max(1, w * .2), cy - 2, q + max(1, w * .2), cy + 2), fill=(232, 190, 92))
    else:
        d.rectangle((X + 7, 28, X + 25, 47), fill=(255, 206, 120) if op else (52, 40, 44))
        if op:
            d.rectangle((X + 13, 40, X + 21, 47), fill=(150, 92, 60))  # a sideboard and its silver
            d.rectangle((X + 15, 37, X + 16, 39), fill=(230, 236, 244)), d.rectangle((X + 18, 36, X + 19, 39), fill=(250, 214, 104))
        sh = (74, 116, 122) if place == "market" else (92, 74, 128)
        w = round(9 * (1 - op)) + (2 if op else 0)
        rattle = 1 if k > 34 and k % 3 == 0 else 0
        for q0, way in ((X + 7, 1), (X + 25, -1)):
            q1 = q0 + way * w if not op else q0 - way * (5 if op > .6 else 2)
            a_, b_ = sorted((q0 + rattle * way, q1))
            d.rectangle((a_, 28, b_, 47), fill=sh, outline=(24, 16, 12))
            for y in range(31, 46, 3):
                d.line((a_ + 1, y, b_ - 1, y), fill=shade(sh, .74))
    if k < 6:
        g = Image.new("RGBA", im.size)
        ImageDraw.Draw(g).ellipse((X + 16 - 17, 38 - 15, X + 16 + 17, 38 + 15), fill=(255, 226, 130, 70 - k * 11))
        im.alpha_composite(g)
    # the thief: heaving on the bar or the wheel
    if k < 14:
        fig(im, who, 5, 0, 1)
        fm.hand(im, who, 30 - (k if k < 6 else 6) * 1.4, 28, (22, 29))
    else:
        s = math.sin((k - 14) * .5)
        lean = round(1.4 * s) if k > 22 else 0
        fig(im, who, 5 + lean, 0, 1 if s > 0 else 0)
        if vault:
            fm.hand(im, who, 34 + lean, 23 + round(4 * s), (22 + lean, 29)), fm.hand(im, who, 33 + lean, 31 + round(3 * s), (22 + lean, 29))
        else:
            tool(im, 31 + lean, 27, .25 + .3 * s, True)
            fm.hand(im, who, 30 + lean, 27, (22 + lean, 29))
        if k > 34 and k % 4 == 0:
            spark(ImageDraw.Draw(im), X + (4 if vault else 15), 36, 1)
    cx = OX + 5
    got = n if k >= 9 else n - 1
    sack(im, cx, b, 0 if got <= 0 else (got - 1) % FILL + 1, True)
    d = ImageDraw.Draw(im)
    if k < 11:
        for i in range(5):
            u = (k - i) / 6
            if 0 <= u <= 1:
                q, y = X + 15 + (cx - X - 15) * u, 40 + (b - 10 - 40) * u - 26 * math.sin(math.pi * u)
                d.rectangle((q - 1, y - 1, q + 1, y + 1), fill=[(250, 208, 96), (190, 120, 240), (120, 226, 240)][i % 3])
                d.point((q - 1, y - 1), fill=(255, 255, 240))


def lane(job, who, f, bad=False, bare=False):
    BARE[0] = bare
    im = Image.new("RGBA", (LW, H))
    k, n, place = f % ACT, f // ACT, PLACE[job]
    if bad:
        caught(im, job, place, who, k)
        return im, k, 1 - k / ACT
    (pick if job[:3] == "npc" else lock if job[:5] == "chest" else smash)(*((im, job, place, who, k, n)))
    return im, k, k / ACT


def bar(w, job, crew=1, look="day", f=22, S=1, bad=()):
    aw, narrow = w // 2, w < 700
    im = back(PLACE[job], look, f % ACT).crop(((W - aw) // 2, 0, (W - aw) // 2 + aw, H))
    slot, plates, pops, lanes = aw / crew, [], [], []
    for n in range(crew):
        cx = round(slot * (n + .5)) if crew > 1 else round(aw * (.46 if narrow else .36))
        if crew > 1 and slot < 78:
            cx = round(26 + n * (aw - 26 - 38) / (crew - 1))
        elif crew > 1:
            cx -= 4
        l, k, p = lane(job, m.WHO[n], f + n * (31 + ACT), n in bad, n > 0 and slot < 60)
        lanes.append((cx - OX - 27, l, 60 <= slot < 78 and n % 2 == 1 and job[:3] != "npc"))
        plates.append((cx * 2, n, p))
        if n not in bad and k < 13:
            pops.append((cx * 2 + 22, k))
    for x, l, behind in sorted(lanes, key=lambda q: not q[2]):  # buildings on a phone: every other one a step back
        up = 6 if behind else 0
        im.alpha_composite(m.tinted(l.crop((max(0, -x), up, LW, H)), look), (max(0, x), 0))
    im = im.convert("RGB").resize((w * S, 144 * S), Image.NEAREST)
    d, font = ImageDraw.Draw(im, "RGBA"), m.font
    for cx, n, p in plates[1:]:  # hired workers only: you have no plate in the strips
        red, pw = n in bad, min(72, slot * 2 - 5)
        x0, y0, x1, y1 = [int(v * S) for v in (cx - pw / 2, 123, cx + pw / 2, 142)]
        d.rectangle((x0, y0, x1, y1), fill=(13, 11, 9, 235), outline=(214, 74, 60) if red else (138, 106, 44), width=S)
        d.rectangle((x0 + S, y0 + S, x0 + S + int((x1 - x0 - 2 * S) * p), y1 - S), fill=(196, 56, 46, 150) if red else (217, 173, 85, 90))
        ic = m.item("coins", 16 * S)
        im.paste(ic, (int((x0 + x1) / 2 - 8 * S), y0 + 2 * S), ic)
    tx = NAME[job].upper()
    tw = d.textlength(tx, font=font(11 * S)) + 34 * S
    x1, y0 = ((w - 10) * S, 10 * S) if not narrow else (8 * S + tw, 8 * S)
    d.rectangle((x1 - tw, y0, x1, y0 + 24 * S), fill=(13, 11, 9), outline=(138, 106, 44), width=S)
    gy, gx = y0 + 12 * S, x1 - tw + 13 * S
    d.polygon([(gx - 4 * S, gy), (gx, gy - 4 * S), (gx + 4 * S, gy), (gx, gy + 4 * S)], fill=(217, 173, 85))
    d.text((gx + 11 * S, y0 + 5 * S), tx, font=font(11 * S), fill=(243, 205, 117))
    for cx, k in pops:
        y, x = int((34 - k * 2.6) * S), int(min(max(4, cx), w - 76) * S)
        ic = m.item("coins", 24 * S)
        im.paste(ic, (x, y), ic)
        d.text((x + 27 * S, y + 2 * S), "+3", font=font(18 * S), fill=(243, 205, 117), stroke_width=S, stroke_fill=(20, 14, 10))
    return m.frame_card(im, S)


def today(w, job, S=1):
    im = Image.new("RGBA", (w, 144))
    bg = art("Anim/bg_thieving").resize((384, 144), Image.NEAREST)
    for x in range(0, w, 384):
        im.paste(bg, (x, 0))
    x = (w - 210) // 2
    im.alpha_composite(art("Anim/player_steal").crop((192, 0, 240, 48)).resize((144, 144), Image.NEAREST), (x, -8))
    im.alpha_composite(art("Anim/%s_idle" % job).crop((0, 0, 48, 48)).resize((144, 144), Image.NEAREST), (x + 66, -8))
    d = ImageDraw.Draw(im)
    d.rectangle((x + 8, 135, x + 76, 142), fill=(27, 21, 16), outline=(0, 0, 0))
    d.rectangle((x + 9, 136, x + 50, 141), fill=(217, 173, 85))
    return m.frame_card(im.convert("RGB").resize((w * S, 144 * S), Image.NEAREST), S)


def one(a):
    return (today if a[0] == "today" else bar)(*a[1])


def gif_frame(f):
    ims = [bar(760, t, c, l, f, 1, b if f >= ACT * 3 else ()) for t, c, l, b in (("npc_merchant", 2, "day", (1,)), ("npc_fisherman", 3, "dusk", ()), ("chest_royal_strongbox", 1, "day", ()), ("heist_bank_vault", 2, "night", ()))]
    o = Image.new("RGB", (ims[0].width, sum(i.height + 8 for i in ims) - 8), (18, 16, 14))
    for i, x in enumerate(ims):
        o.paste(x, (0, i * (x.height + 8)))
    return o


def main(quick):
    S = 1 if quick else 2
    marks = [v[0] for v in JOBS.values()]
    at = [ACT * (1 + i % 5) + k for i, k in enumerate((1, 30, 40, 2, 9, 46, 22, 31, 3, 46))]
    looks = ["day", "dawn", "day", "day", "dusk", "night", "day", "dusk", "night", "day"]
    jobs = [("today", (1250, "npc_merchant", S)), ("new", (1250, "npc_merchant", 1, "day", ACT * 3 + 1, S)),
            ("today", (1250, "npc_archmage", S)), ("new", (1250, "npc_archmage", 1, "night", ACT * 3 + 30, S))]
    jobs += [("new", (1250, j, 1, l, f, S)) for j, l, f in zip(marks, looks, at)]
    crew = [("npc_farmer", "dawn", (3,)), ("npc_noble", "night", (2,)), ("chest_farmhouse", "dusk", ()), ("chest_royal_strongbox", "day", ()),
            ("breakin_townhouse", "night", ()), ("heist_bank_vault", "dusk", ())]
    jobs += [("new", (1250, j, 5, l, ACT * 2 + 3, S, b)) for j, l, b in crew]
    ph = [("npc_guard", 1, "day", ()), ("npc_merchant", 5, "night", ()), ("npc_noble", 3, "dusk", (1,)), ("chest_farmhouse", 1, "day", ()), ("breakin_estate", 3, "night", ()), ("npc_archmage", 5, "day", ())]
    jobs += [("new", (374, j, n, l, ACT * 2 + 2, S, b)) for j, n, l, b in ph]
    steps = [("hide", 15), ("creep out", 24), ("they look round: freeze", 30), ("closer", 41), ("got it", 1), ("into the sack", 10)]
    jobs += [("new", (374, "npc_merchant", 1, "dusk", ACT * 3 + f, S)) for _, f in steps]
    jobs += [("new", (374, "npc_merchant", 1, "dusk", ACT * 3 + 6, S, (0,)))]
    jobs += [("new", (374, j, 1, "dusk", ACT * 3 + f, S)) for j, f in (("chest_farmhouse", 34), ("chest_farmhouse", 3), ("breakin_townhouse", 37), ("breakin_townhouse", 3), ("heist_bank_vault", 3))]
    with Pool(4) as p:
        r = p.map(one, jobs, 1)
        frames = [] if quick else p.map(gif_frame, range(ACT * 2, ACT * 4), 4)
    m.sheet(list(zip(("Today · Merchant", "New · Merchant", "Today · Archmage", "New · Archmage, at night"), r[:4])), "1-before-after.png", S)
    m.sheet([("%s · %s" % (NAME[j], l), i) for j, l, i in zip(marks, looks, r[4:14])], "2-every-place.png", S)
    m.sheet([("%s · you and 4 workers · %s" % (NAME[j], l), i) for (j, l, _), i in zip(crew, r[14:20])], "3-full-crew.png", S)
    m.sheet([(NAME[a[0]], i) for a, i in zip(ph, r[20:26])], "4-phone.png", S, 3)
    m.sheet(list(zip([s for s, _ in steps] + ["caught: you see stars", "a chest: pick the lock", "it springs open", "a break-in: force the shutters", "in", "a heist: the vault swings open"], r[26:])), "5-a-job.png", S, 3)
    if frames:
        pal = Image.new("RGB", (frames[0].width, frames[0].height * 2))
        pal.paste(frames[3], (0, 0))
        pal.paste(frames[52], (0, frames[0].height))
        pal = pal.quantize(255)
        out = [x.quantize(palette=pal, dither=Image.Dither.NONE) for x in frames]
        out[0].save(os.path.join(OUT, "6-moving.gif"), save_all=True, append_images=out[1:], duration=80, loop=0)


if __name__ == "__main__":
    main("quick" in sys.argv)
