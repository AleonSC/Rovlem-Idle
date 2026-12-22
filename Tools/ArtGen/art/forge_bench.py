"""What Smithing's crew does in its strip (WorkScene.cs; mockups/smith-strip): bars at a furnace, gear at an anvil.
Worker clips "smelt_strip" and "smith_strip": STEPS frames that loop once a second by the clock, for each of PARTS parts of the
action's progress (the hammer lands higher as the piece takes shape; the bar is poured in the last). FRAME px frames, only
for room to swing: the worker stands at their bottom left.
Per recipe, all made from the item's own sprite, so a new recipe needs no drawing of its own:
- "<node>_work": the furnace with the crucible (STEPS frames a part), or the anvil with the piece (one a part): a white
  hot bar beaten into shape as it cools.
- "<node>_rest": nobody at work.
- "<node>_find" (HOP px frames, from the station's left): the finished piece hopping onto the pile.
- "<node>_creel" (24 px frames at lane 64): the pallet of bars or the crate, 0-5 in it."""
import functools
import math
import random

import numpy as np
from PIL import Image, ImageDraw

from . import arms
from .core import hexc, shade
from .craft_bench import HOP, HOP_FRAMES, PARTS, ST, STEPS
from .craft_strip import DITHER, INK, TAU, box, mul
from .forge import heat_col, heated

VERBS = ["smelt_strip", "smith_strip"]
FRAME = 64
BX, TOP = 23, 34  # the anvil's middle and face on the 48 px station frame (which stands ST into the lane)
FX0, FX1, FTOP = 20, 41, 19  # the furnace on that frame
MOUTH, POUR, MOULD = (25, 34), (12, 29), (10, 44)
HIT = (9, 11, 15, 19, 21)  # how far above the anvil's face the blow lands, part by part
WOOD, TONGS, TONGS2 = hexc("#7a5130"), (62, 64, 74, 255), (150, 154, 166, 255)
FLAME = ((255, 236, 150), (255, 164, 58), (224, 86, 40))
FLASH, MOLTEN = (255, 248, 208), (255, 190, 76)
FIXED = dict({"wood": WOOD, "tongs": TONGS, "tongs2": TONGS2, "flash": FLASH, "molten": MOLTEN},
             **{"flame%d" % i: c for i, c in enumerate(FLAME)}, **{"spark%d" % p: heat_col(1 - p * .13) for p in range(8)})
ORES = {"bronze": "copper", "steel": "iron", "starforged": "skyshard"}  # else the metal's own
METALS = ("copper", "bronze", "iron", "steel", "duskite", "starsteel", "starforged", "aurorite", "astralite", "titanium", "silver", "gold")
SHADOWED = ("crowbar", "wheelbarrow", "mine_cart", "tool_chest", "iron_stove")  # may have a shadow painted under them


def raw(node_id):
    """What a recipe starts as: the ore in its crucible, or the bar on its anvil."""
    parts = node_id.split("_")
    metal = next((p for p in parts if p in METALS), "bronze" if "chest" in parts or "lockpicks" in parts else "iron")
    return "ore_" + ORES.get(metal, metal) if parts[0] == "smelt" else "bar_" + metal


def trim(a, shadow=False):
    """A 32 px item sprite cut to what's solid of it."""
    a = np.asarray(a).copy()
    a[a[..., 3] < 200] = 0
    a = Image.fromarray(a, "RGBA")
    a = a.crop(a.getbbox())
    b = np.asarray(a).astype(int)
    n = len(b)
    dark = [b[y][b[y][:, 3] > 0][:, :3].sum(axis=1).mean() < 135 for y in range(n)]
    while shadow and n > 2 and dark[n - 1] and dark[n - 2]:
        n -= 1
    return a.crop((0, 0, a.width, n))


def cooling(a, k):
    """Its own colours under a last red glow (a multiply, so pale steel goes ember red and not pink)."""
    q = np.asarray(a).astype(np.float64)
    q[..., :3] *= np.array((1 - .08 * k, 1 - .62 * k, 1 - .8 * k))
    return Image.fromarray(q.astype(np.uint8), "RGBA")


def pull(f):
    """The bellows chain, 0 up .. 1 pulled down."""
    return .5 - .5 * math.cos(TAU * min(1, f / 5) / 2) if f <= 5 else .5 + .5 * math.cos(math.pi * (f - 5) / 7)


HAMMER = [(0, 31, 18, 29, 10, 0), (3, 30, 17, 26, 10, 0), (5, 35, 0, 42, 0, 1), (6, 35, 0, 42, 0, 1), (8, 33, 19, 35, 11, 0)]


def worker(verb, s, f, body, skin, steel, render, bob=0, idle=False):
    """A smith at part s of the work, frame f of the hands' loop. body(bob): the worker without hands (anim.player_pose);
    render: anim.render48; steel: the tool tier's metal (the hammer, the tongs' jaws)."""
    kind = verb[:5]
    n = lambda p: (p[0] / 48.0, p[1] / 48.0)
    if kind == "smelt":
        dip = 1 if pull(f) > .6 and s < 4 else 0
    else:  # the blow lands on the work's top, higher as it takes shape (one pose a part, whatever the recipe)
        y = TOP - HIT[s]
        keys = []
        for k in HAMMER:
            keys.append((k[0], k[1], k[2] or y + 2, k[3], k[4] or y - 1, k[5]))
        i = max(j for j, k in enumerate(keys) if k[0] <= f)
        a, b = keys[i], keys[(i + 1) % len(keys)]
        e = b[0] if b[0] > a[0] else STEPS
        q = (f - a[0]) / (e - a[0])
        hx, hy, tx, ty = [round(u + (v - u) * q) for u, v in zip(a[1:5], b[1:5])]
        dip = 1 if f in (5, 6) else 0
    if idle:
        dip = bob
        if kind == "smith":  # the hammer held up at the chest
            hx, hy, tx, ty = 29, 27 + bob, 31, 19 + bob
    body = arms.nearer(body(dip), 5)

    def grip(c, h, far=False):
        arms.arm(c, [(.36, .60 + dip / 48), n(h)], skin, far=far)

    def tongs(c, h, t):
        dx, dy = t[0] - h[0], t[1] - h[1]
        ln = math.hypot(dx, dy)
        ox, oy = -dy / ln * .9, dx / ln * .9
        for k in (1, -1):
            c.line([n((h[0] + ox * k, h[1] + oy * k)), n((t[0] - ox * k, t[1] - oy * k))], TONGS, .03)
        c.line([n(h), n(t)], TONGS2, .014)
        c.line([n((t[0] - dx / ln * 2, t[1] - dy / ln * 2)), n(t)], steel, .035)

    def draw(c):
        if kind == "smelt":
            if s < 4:
                far = (33, 17 + round(5 * pull(f)))
                grip(c, far, True)
                body(c)
                h = (31, 31)
                tongs(c, h, (MOUTH[0] + ST - 4, MOUTH[1]))
            else:
                grip(c, (29, 27), True)
                body(c)
                h = (29, 21)
                tongs(c, h, (POUR[0] + ST, POUR[1] - 3))
            grip(c, h)
            return
        hold = (32, 32)
        grip(c, hold, True)
        body(c)
        tongs(c, hold, (38, TOP - 3))
        arms.hand(c, hold[0] / 48, hold[1] / 48, skin, True)
        grip(c, (hx, hy))
        dx, dy = tx - hx, ty - hy
        ln = math.hypot(dx, dy) or 1
        c.line([n((hx - dx / ln * 2, hy - dy / ln * 2)), n((tx, ty))], WOOD, .045)
        px, py = -dy / ln, dx / ln  # the head lies across the handle
        a, b = (tx - px * 2.6, ty - py * 2.6), (tx + px * 2.6, ty + py * 2.6)
        c.line([n(a), n(b)], steel, .1)
        c.line([n((a[0] - .5, a[1] - 1)), n((b[0] - .5, b[1] - 1))], shade(steel, 1.35), .02)
        arms.hand(c, hx / 48, hy / 48, skin)
    im = Image.new("RGBA", (FRAME, FRAME))
    im.alpha_composite(render(draw), (0, FRAME - 48))
    if not idle:
        fx(im, kind, s, f)
    return im


def halo(im, cx, cy, rx, ry, k):
    """Firelight on the wall behind the work: flat steps of orange, like the strips' own dithered glows."""
    px = im.load()
    for y in range(48):
        for x in range(48):
            q = 1 - math.hypot((x - cx) / rx, (y - cy) / ry)
            if q > 0:
                v = q * k * 4 + (DITHER[y, x, 0]) * .9
                a = int(max(0, min(3, math.floor(v + .5)))) * 30
                if a:
                    px[x, y] = (255, 128, 44, a)


@functools.lru_cache(None)
def station(kind, s, f):
    im = Image.new("RGBA", (48, 48))
    d = ImageDraw.Draw(im)
    if kind == "smith":
        if s is not None:
            halo(im, BX, 26, 24, 22, (.9, .85, .75, .6, .35)[s])
        d.ellipse((5, 42, 41, 47), fill=(0, 0, 0, 80))
        box(d, 14, 41, 32, 45, (122, 80, 50))  # the stump, iron banded
        for x in (18, 23, 28):
            d.line((x, 42, x, 45), fill=(86, 54, 36))
        d.line((14, 43, 32, 43), fill=(96, 98, 108))
        iron = (92, 96, 110)
        d.polygon([(4, 34), (37, 34), (37, 37), (32, 39), (28, 39), (28, 41), (18, 41), (18, 39), (14, 39), (8, 37)], fill=iron, outline=INK)
        d.rectangle((19, 38, 27, 41), fill=(68, 70, 82))
        d.line((6, 35, 36, 35), fill=(178, 182, 196))
        d.line((9, 36, 36, 36), fill=(116, 120, 136))
        d.line((36, 36, 36, 37), fill=(60, 62, 72))
        return im
    p = pull(f) if s < 4 else 0
    halo(im, 24, 33, 26, 24, .7 + .3 * p)
    d.ellipse((0, 42, 46, 47), fill=(0, 0, 0, 80))
    br = (150, 134, 126)
    # chimney, then the body
    box(d, 31, 0, 38, FTOP, mul(br, .82))
    for y in range(3, FTOP, 4):
        d.line((31, y, 37, y), fill=(74, 60, 58))
    d.polygon([(FX0 - 1, 46), (FX0 - 1, 25), (FX0 + 5, FTOP - 1), (FX1 - 3, FTOP - 1), (FX1 + 1, 24), (FX1 + 1, 46)], fill=INK)
    d.polygon([(FX0, 45), (FX0, 25), (FX0 + 5, FTOP), (FX1 - 4, FTOP), (FX1, 24), (FX1, 45)], fill=br)
    for j, y in enumerate(range(FTOP + 4, 45, 5)):
        d.line((FX0, y, FX1, y), fill=(82, 66, 64))
        d.line((FX0, y + 1, FX1, y + 1), fill=mul(br, 1.2))
        for x in range(FX0 + 3 + j % 2 * 4, FX1, 8):
            d.line((x, y - 4, x, y), fill=(82, 66, 64))
    d.line((FX1, 25, FX1, 45), fill=mul(br, .66))
    for y in (24, 42):  # iron bands
        d.line((FX0, y, FX1, y), fill=(66, 66, 76))
        d.line((FX0, y - 1, FX1, y - 1), fill=(118, 120, 132))
    d.rectangle((FX0 - 1, 28, FX0 + 12, 40), fill=INK)  # the mouth
    d.polygon([(FX0 - 1, 28), (FX0 + 9, 28), (FX0 + 12, 31), (FX0 + 12, 40), (FX0 - 1, 40)], fill=(60, 22, 18), outline=INK)
    r = random.Random(7)
    for x in range(FX0, FX0 + 12):
        h = 3.5 + 3 * p + 2.2 * math.sin(TAU * (f / STEPS * r.choice((1, 2, 3)) + r.random()))
        for y in range(int(max(2, h))):
            d.point((x, 39 - y), fill=(255, 238, 160) if y < h * .35 else (255, 172, 62) if y < h * .7 else (224, 86, 40))
    # the bellows on top, squeezed by the chain
    top = 11 + round(3 * p)
    d.polygon([(17, 17), (29, 18), (29, top + 3), (17, top)], fill=(134, 78, 50), outline=INK)
    for x in (20, 23, 26):
        d.line((x, top + 2, x, 16), fill=(94, 52, 36))
    d.line((16, top, 29, top + 3), fill=INK, width=3)
    d.line((16, top, 29, top + 3), fill=(176, 122, 74))
    d.line((16, 18, 29, 18), fill=(176, 122, 74))
    d.line((11, top - 1, 17, top), fill=INK, width=3)
    d.line((11, top - 1, 17, top), fill=(150, 152, 164))
    for y in range(top + 1, 17 + round(5 * p)):
        if y % 2:
            d.point((11, y), fill=(176, 178, 188))
        else:
            d.point((11, y), fill=(86, 88, 98))
    # the ingot mould
    x, y = MOULD
    box(d, x - 9, y - 1, x + 9, y + 1, (112, 96, 90))
    box(d, x - 8, y - 5, x + 8, y - 2, (84, 86, 98), 1.5)
    d.line((x - 6, y - 5, x + 6, y - 5), fill=INK)
    return im


def crucible(ore, melt, tilt):
    """ore: the ore's trimmed sprite; melt: 0 lumps .. 1 molten."""
    c = Image.new("RGBA", (20, 20))
    d = ImageDraw.Draw(c)
    d.polygon([(4, 6), (15, 6), (13, 15), (6, 15)], fill=INK + (255,))
    d.polygon([(5, 7), (14, 7), (12, 14), (7, 14)], fill=(176, 112, 84))
    d.line((6, 8, 7, 13), fill=(214, 150, 112))
    d.line((13, 8, 12, 13), fill=(122, 72, 58))
    if melt < 1:  # lumps of the recipe's ore, sinking and reddening as they melt
        lump = ore.resize((8, 6), 0)
        lump = heated(lump, .25 + .5 * melt, melt * .9)
        c.alpha_composite(lump, (6, 1 + round(melt * 4)))
    if melt > 0:
        d.rectangle((5, 6, 14, 6 + (melt > .6)), fill=heat_col(.4 + .55 * melt))
    else:
        d.line((5, 7, 14, 7), fill=(122, 72, 58))
    return c.rotate(-tilt, resample=Image.NEAREST, center=(10, 10))


def finished(kind, a):
    """The finished item (trimmed) on the station frame: on the anvil, or in the mould."""
    im = Image.new("RGBA", (48, 48))
    if kind == "smelt":
        im.alpha_composite(a.resize((20, 13), Image.NEAREST), (MOULD[0] - 10, MOULD[1] - 14))
    else:
        im.alpha_composite(a, (BX - a.width // 2, TOP - a.height + 1))
    return im


def piece(kind, item, start, s):
    """The work at part s of PARTS. item, start: the finished thing's and the raw stuff's trimmed sprites."""
    im = Image.new("RGBA", (48, 48))
    if kind == "smelt":
        if s < 4:
            im.alpha_composite(crucible(start, (0, .35, .7, 1)[s], 0), (MOUTH[0] - 10, MOUTH[1] - 9))
        else:
            im.alpha_composite(crucible(start, 1, -62), (POUR[0] - 10, POUR[1] - 11))
        return im
    if s == 0:  # the bar itself, white hot
        a = heated(start, .92, 1)
    elif s == 4:  # all but done: its own colours under a last glow
        a = cooling(item, .9)
    else:  # beaten up into the shape, its details coming up as it cools through yellow and orange
        size = (max(3, round(item.width * (0, .8, .9, 1)[s])), max(6, round(item.height * (0, .45, .66, .86)[s])))
        h = (0, .84, .68, .5)[s]
        q = np.asarray(heated(item.resize(size, Image.NEAREST), h, (1, 1, 1, .92)[s])).copy()
        k = (0, .8, .55, .2)[s]
        on = (q[..., 3] > 0) & (q[..., :3].sum(axis=2) > 130)
        q[on, :3] = (q[on, :3] * (1 - k) + np.array(heat_col(h)[:3], float) * k).astype(np.uint8)
        a = Image.fromarray(q, "RGBA")
    im.alpha_composite(a, (BX - a.width // 2, TOP - a.height + 1))
    return im


def fx(frame, kind, s, f):
    """What flies off the work, over the worker's frame: sparks and a flash on the blow; flames, embers and the pour."""
    im = Image.new("RGBA", (48, 48))
    d = ImageDraw.Draw(im)
    if kind == "smith":
        y0, x0 = TOP - HIT[s] + 2, 20
        p = (f - 5) % STEPS
        if p < 7:
            r = random.Random(s * 7 + 3)
            for i in range((16, 16, 14, 12, 9)[s]):
                a, v = r.uniform(-math.pi * 1.02, .02), r.uniform(1.5, 3.8)
                at = lambda q: (x0 + math.cos(a) * v * q, y0 + math.sin(a) * v * q * .8 + .3 * q * q)
                q = p + .8
                if at(q)[1] < 46 and p < r.randint(4, 7):
                    d.line(at(q - .8) + at(q), fill=heat_col(1.0 - p * .13)[:3] + (255,))
        if p < 2:
            for a in range(0, 360, 45):
                ln = (7 if a % 90 == 0 else 4) - p * 3
                d.line((x0, y0, x0 + math.cos(math.radians(a)) * ln, y0 + math.sin(math.radians(a)) * ln), fill=FLASH)
            d.rectangle((x0 - 1, y0 - 1, x0 + 1, y0 + 1), fill=(255, 255, 255))
        for j in range(3):  # heat rising off it
            q = (f / STEPS + j / 3) % 1
            if s < 4:
                d.point((17 + j * 6 + round(math.sin(q * 7 + j)), TOP - HIT[s] - 3 - int(q * 7)), fill=(255, 178, 92, int(220 * (1 - q))))
        frame.alpha_composite(im, (ST, FRAME - 48), (0, 0, FRAME - ST, 48))
        return
    p = pull(f) if s < 4 else 0
    if s < 4:  # flames lick up in front of the crucible
        r = random.Random(3)
        for x in range(FX0, FX0 + 11):
            h = 1.6 + 2 * p + 1.5 * math.sin(TAU * (f / STEPS * r.choice((2, 3)) + r.random()))
            for y in range(int(max(0, h))):
                d.point((x, 39 - y), fill=FLAME[0 if y < 1 else 1 if y < 3 else 2])
        if f >= 3 and f < 10:  # the squeeze drives sparks out of the mouth
            r = random.Random(11)
            for i in range(7):
                q = f - 3 + r.random()
                x, y = 20 - q * r.uniform(.5, 1.5), 33 - q * r.uniform(.3, 1.8) + q * q * .16
                d.point((x, y), fill=heat_col(1 - q * .09)[:3] + (255,))
    else:  # the pour
        x, y = POUR[0] - 6, POUR[1] - 2
        d.line((x, y, x, MOULD[1] - 5), fill=MOLTEN, width=2)
        for q in range(y, MOULD[1] - 5):
            if (q - f * 2) % 4 < 2:
                d.point((x, q), fill=(255, 250, 210))
        w = 3 + f
        d.line((max(MOULD[0] - 7, x - w), MOULD[1] - 5, min(MOULD[0] + 7, x + w), MOULD[1] - 5), fill=(255, 226, 130))
        r = random.Random(f)
        for i in range(5):
            d.point((x + r.randint(-6, 7), MOULD[1] - 6 - r.randint(0, 6)), fill=r.choice([(255, 240, 170), (255, 170, 66)]))
    frame.alpha_composite(im, (ST, FRAME - 48), (0, 0, FRAME - ST, 48))


def pile(kind, a, n):
    """Beside the station, on a 24 x 24 frame, feet at 23: bars stack up on a pallet, gear fills a crate."""
    im = Image.new("RGBA", (24, 24))
    d = ImageDraw.Draw(im)
    d.ellipse((1, 20, 23, 23), fill=(0, 0, 0, 70))
    if kind == "smelt":
        q = np.asarray(a)
        q = q[(q[..., 3] > 0) & (q[..., :3].sum(axis=2) > 130)][:, :3]
        c = tuple(int(v) for v in np.median(q, axis=0))
        box(d, 1, 19, 22, 20, (146, 98, 58))
        for x in (3, 11, 19):
            d.rectangle((x, 21, x + 1, 22), fill=INK)
        for i in range(n):
            x, y = [(1, 15), (8, 15), (15, 15), (5, 11), (12, 11)][i]
            d.rectangle((x - 1, y - 1, x + 7, y + 3), fill=INK)
            d.rectangle((x, y, x + 6, y + 2), fill=c)
            d.line((x + 1, y, x + 5, y), fill=mul(c, 1.4))
            d.line((x + 6, y + 1, x + 6, y + 2), fill=mul(c, .65))
        return im
    a = a.resize((max(4, a.width // 2), max(4, a.height // 2)), 0)
    d.rectangle((3, 11, 20, 15), fill=(58, 36, 24))
    for i in range(n):
        im.alpha_composite(a, (max(0, min(24 - a.width, 3 + (i * 7) % 15 - a.width // 6)), max(0, 17 - a.height + (i % 2))))
    box(d, 3, 14, 20, 21, (128, 86, 54))
    d.line((3, 18, 20, 18), fill=(84, 54, 36))
    for x in (4, 19):
        d.line((x, 14, x, 21), fill=(104, 106, 118))
    return im


def _hop(kind, fin, i):
    """Frame i of the finished piece's hop onto the pile, its last glow fading."""
    q = i / HOP_FRAMES
    im = Image.new("RGBA", (HOP, HOP))
    x, up = (44 * q, 32 * q * (1 - q)) if kind == "smelt" else (30 * q, 14 * q * (1 - q) - 6 * q)
    im.alpha_composite(cooling(fin, max(0, .75 - i * .16)), (round(x), HOP - 48 - round(up)))
    return im


def node_clips(node_id, item, start):
    """A recipe's clips for the strip. item, start: the 32 px sprites of what it makes and of raw()."""
    kind = node_id[:5]
    item, start = trim(item, node_id[len("smith_"):] in SHADOWED), trim(start)
    fin = finished(kind, item)

    def at(s, f):
        im = station(kind, s, f).copy()
        im.alpha_composite(piece(kind, item, start, s))
        return im
    if kind == "smelt":
        rest = at(0, 0)
    else:  # the cold bar, waiting; no glow behind it
        rest = station(kind, None, 0).copy()
        rest.alpha_composite(start, (BX - start.width // 2, TOP - start.height + 1))
    return {"work": [at(s, f) for s in range(PARTS) for f in range(STEPS if kind == "smelt" else 1)],
            "rest": [rest],
            "find": [_hop(kind, fin, i) for i in range(HOP_FRAMES)],
            "creel": [pile(kind, item, n) for n in range(6)]}
