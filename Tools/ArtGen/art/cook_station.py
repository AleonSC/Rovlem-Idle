"""What Cooking's crew does in its strip (WorkScene.cs; mockups/cook-strip): five stations, whatever the recipe.
Worker clips "cook_<kind>" (NodeDef.SceneVerb, ContentDb.CookVerb), STEPS frames that loop once a second by the clock:
- pan: tossed on the range. pot: a cauldron stirred with a ladle. oven: baked on a peel. tea: the kettle poured.
  block: butchered with a cleaver.
Per recipe, all made from the items' own sprites, so a new recipe needs no drawing of its own:
- "<node>_work": the station, the food cooking in PARTS steps of the action's progress, SPIN frames of movement each; then
  SPIN more with it empty, while what was made hops off.
- "<node>_find" (craft_bench's hop): the dish hopping onto the serving table. "cook_burnt": a burnt one going up in smoke.
- "<node>_creel" (24 px frames at lane craft_bench.CRATE): the table, 0-5 dishes on it."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw

from . import arms, craft_bench
from .cook_strip import BRASS, COPPER
from .core import OUTLINE, hexc, shade
from .craft_bench import BX, PARTS, ST, STEPS, TOP
from .craft_strip import INK, TAU, box, mul

FOOD, SERVED = 20, 14  # px the items are drawn at on a station and on the table: a dish is a head and a half wide, not a whole cook
SMALL = {"raw_shrimp": .75, "shrimp": .75}  # and what's smaller than the rest
VIEW = 8  # the strip cuts yours off just above this row: a tossed fish stays under it
SPIN = 6  # frames of a station's own movement (every other one of the hands'); 36 in all, inside a 2048 px texture
KINDS = ("pan", "pot", "oven", "tea", "block")
VERBS = ["cook_" + k for k in KINDS]
TIERED = ("pan", "pot", "oven", "block")  # the spatula, ladle, peel and cleaver are the tool tier
BURNT_FRAMES = 14
IRON, IRON2, STEEL = (46, 46, 54), (74, 74, 86), (150, 156, 166)
WOOD = hexc("#8a5a32")
COPPER2, COPPER3 = mul(COPPER, .7), (246, 172, 112)
FIXED = {"cook wood": WOOD, "kettle": COPPER + (255,), "kettle dark": COPPER2 + (255,), "kettle light": COPPER3 + (255,)}

OVEN = ("custard", "starbread", "baked_potato")  # and every pie
POT = ("cheese",)  # and every soup, stew and curry
# What goes in the pan, where it isn't "raw_<dish>"; None: the dish itself, pale at first.
RAW = {"omelette": None, "glazed_moonray": "moonray", "starfeast": "moonray", "roast_chicken": "raw_chicken", "roast_duck": "raw_duck",
       "mutton_chop": "raw_mutton", "pork_roast": "raw_pork", "beef_steak": "raw_beef", "bison_roast": "raw_bison"}
MEAT = {"hen": "raw_chicken", "sheep": "raw_mutton", "pig": "raw_pork", "cow": "raw_beef"}  # butchered into; the others are "raw_<animal>"


def recipe(node_id):
    """(kind, what goes in the pan, what comes out) of a recipe (ContentDb.CookVerb says the same kind)."""
    what, _, i = node_id.partition("_")
    if what == "brew":
        return "tea", None, i
    if what == "butcher":
        meat = MEAT.get(i, "raw_" + i)
        return "block", meat, meat
    if i in OVEN or i.endswith("_pie"):
        return "oven", None, i
    if i in POT or i.endswith(("_soup", "_stew", "_curry")):
        return "pot", None, i
    return "pan", RAW.get(i, "raw_" + i), i


def bare(item, art):
    """An item's square art without its painted shadow, steam and sparkles, cropped: the biggest piece inside an outline
    (those float free of it; the shadow is as dark as the outline), and its own outline."""
    a = np.asarray(art).copy()
    a[a[..., 3] < 200] = 0
    dark = a[..., :3].astype(int).sum(axis=2) <= sum(OUTLINE[:3])
    on, best = {(x, y) for y, x in zip(*np.nonzero((a[..., 3] > 0) & ~dark))}, set()
    while on:
        todo, got = [on.pop()], set()
        while todo:
            x, y = q = todo.pop()
            got.add(q)
            for e in [(x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]:
                if e in on:
                    on.remove(e)
                    todo.append(e)
        best = max(best, got, key=len)
    if item.endswith(("_tea", "_brew", "_stew", "_curry", "_soup", "burnt_food", "potato")):  # the wisps over a cup or bowl touch it
        wide = [y for y in range(art.height) if sum(q[1] == y for q in best) > art.width * .4]
        best = {q for q in best if q[1] >= wide[0]}
    keep = np.zeros((art.height, art.width), bool)
    for x, y in best:
        keep[max(0, y - 1):y + 2, max(0, x - 1):x + 2] = True
    a[~keep] = 0
    a = Image.fromarray(a, "RGBA")
    return a.crop(a.getbbox())


def colour(im):
    """What a dish looks like overall: the middle of its brighter pixels, plate and bowl left out."""
    a = np.asarray(im).astype(int)
    p = a[a[..., 3] > 0][:, :3]
    lively = p[(p.sum(axis=1) > 150) & (p.max(axis=1) - p.min(axis=1) > 45)]
    return np.median(lively if len(lively) else p, axis=0)


def broth(item, art):
    """The row of soup across the top of a bowl (32 px art); anything else's own colour."""
    if not item.endswith(("_soup", "_stew", "_curry")):
        return tuple(int(v) for v in colour(art))
    a = np.asarray(art).astype(int)[15, 6:26, :3]
    return tuple(int(v) for v in np.median(a, axis=0))


def food(kind, src, out, s):
    """What's on the station after s of PARTS parts of the action. src: the raw food (or None); out: the dish."""
    k = s / (PARTS - 1)
    if kind == "pan" and src:  # raw browns into cooked
        a, b = np.asarray(src).astype(np.float64), np.asarray(out).astype(np.float64)
        rgb = a[..., :3]
        if a.shape == b.shape:
            rgb = rgb + (b[..., :3] - rgb) * k
        else:
            lum = rgb.sum(axis=2, keepdims=True) / 330
            rgb = rgb + (np.clip(colour(out) * lum, 0, 255) - rgb) * k * .85
        return Image.fromarray(np.dstack([rgb, a[..., 3]]).astype(np.uint8), "RGBA")
    if kind in ("oven", "pan"):  # pale dough turns golden
        a = np.asarray(out).astype(np.float64)
        lum = a[..., :3].sum(axis=2, keepdims=True) / 765
        dough = np.clip(np.array((255, 236, 200)) * (lum * .75 + .32), 0, 255)
        rgb = np.where(lum < .16, a[..., :3], dough + (a[..., :3] - dough) * k)
        return Image.fromarray(np.dstack([rgb, a[..., 3]]).astype(np.uint8), "RGBA")
    if kind == "tea":  # clear water takes the leaf's colour as it steeps
        a = np.asarray(out).astype(np.float64)
        sat = (a[..., :3].max(axis=2) - a[..., :3].min(axis=2) > 48)[..., None]
        lum = a[..., :3].sum(axis=2, keepdims=True) / 765
        water = np.clip(np.array((196, 222, 232)) * (lum * .5 + .62), 0, 255)
        rgb = np.where(sat, water + (a[..., :3] - water) * k, a[..., :3])
        return Image.fromarray(np.dstack([rgb, a[..., 3]]).astype(np.uint8), "RGBA")
    a = src  # the joint falls into cuts
    n = s + 1
    im = Image.new("RGBA", (a.width + s * 2, a.height))
    for i in range(n):
        x0, x1 = a.width * i // n, a.width * (i + 1) // n
        im.paste(a.crop((x0, 0, x1, a.height)), (x0 + i * 2, 0))
    return im


def legs(d, c=(112, 72, 44)):
    box(d, 5, TOP, 41, TOP + 2, (158, 104, 62))
    for a in (8, 36):
        box(d, a, TOP + 4, a + 2, 45, c)
    d.line((12, 41, 34, 41), fill=INK, width=3)
    d.line((12, 41, 34, 41), fill=c)


def flames(d, x0, x1, y, f, h=4):
    for x in range(x0, x1 + 1):
        n = h * (.55 + .45 * math.sin(TAU * (f / STEPS * (1 + x % 2) + x * .37)))
        for j in range(int(n) + 1):
            d.point((x, y - j), fill=(255, 236, 150) if j < n * .35 else (255, 164, 60) if j < n * .7 else (226, 84, 40))


def steam(d, x, y, f, n=3, c=(244, 240, 232), up=13):
    for j in range(n):
        p = (f / STEPS + j / n) % 1
        a = int(170 * (1 - p))
        sx, sy = x + j * 4 - n * 2 + round(1.6 * math.sin(p * 6 + j)), y - p * up
        d.ellipse((sx, sy, sx + 1 + p * 2, sy + 1 + p * 2), fill=c + (a,))


def station(kind, fd, br, s, f):
    """The station with the food on it: part s, stroke frame f. fd: food() (or an empty frame of its size); br: the broth's colour."""
    im = Image.new("RGBA", (48, 48))
    d = ImageDraw.Draw(im)
    d.ellipse((4, 42, 43, 47), fill=(0, 0, 0, 70))
    if kind == "pan":  # a cast-iron range; the food is tossed once a stroke
        box(d, 6, TOP, 41, 44, IRON, 1.6)
        box(d, 5, TOP - 1, 42, TOP, IRON2, 1.4)
        d.line((6, TOP + 2, 41, TOP + 2), fill=BRASS)
        d.rectangle((11, TOP + 4, 26, 43), fill=(24, 16, 16))
        flames(d, 12, 25, 43, f, 3)
        for a in range(14, 26, 4):
            d.line((a, TOP + 4, a, 43), fill=IRON)
        box(d, 30, TOP + 4, 38, 43, IRON2)
        d.line((32, TOP + 5, 36, TOP + 5), fill=BRASS)
        flames(d, 13, 34, TOP - 2, f, 2)
        up = {4: 4, 6: 10, 8: 7}.get(f, 0)
        lift = {3: 1, 4: 2, 5: 1}.get(f, 0)
        a = fd.rotate({4: 10, 6: 25, 8: 345}.get(f, 0), Image.NEAREST, expand=True) if up else fd
        im.alpha_composite(a, (BX + 1 - a.width // 2, max(VIEW, TOP - 4 - a.height - up - lift)))
        d.polygon([(8, TOP - 7 - lift), (39, TOP - 7 - lift), (36, TOP - 2 - lift), (11, TOP - 2 - lift)], fill=INK)
        d.polygon([(10, TOP - 6 - lift), (37, TOP - 6 - lift), (35, TOP - 3 - lift), (12, TOP - 3 - lift)], fill=mul(STEEL, .62))
        d.line((9, TOP - 6 - lift, 38, TOP - 6 - lift), fill=mul(STEEL, 1.15))
        if f % 3 != 1:  # the fat spits
            r = random.Random(f)
            for _ in range(3):
                d.point((r.randint(12, 35), TOP - 9 - r.randint(0, 4)), fill=(255, 226, 140))
        steam(d, 24, 14, f, 3, up=11)
    elif kind == "pot":  # a cauldron over logs: what went in bobs, the broth takes its colour
        c0, c1 = np.array((150, 184, 196)), np.array(br)
        br = tuple(int(v) for v in c0 + (c1 - c0) * (.25 + s / 4 * .75))
        for a, b in ((9, 14), (37, 32)):
            d.line((a, 45, b, 36), fill=INK, width=3)
            d.line((a, 45, b, 36), fill=IRON2)
        flames(d, 14, 32, 44, f, 6)
        d.line((13, 45, 33, 45), fill=(112, 70, 42), width=2)
        d.ellipse((6, 14, 40, 41), fill=INK)
        d.ellipse((7, 15, 39, 40), fill=IRON)
        d.ellipse((9, 18, 20, 34), fill=(66, 66, 78))
        d.arc((8, 16, 38, 39), 35, 110, fill=(190, 92, 50))  # firelight under its belly
        d.ellipse((6, 13, 40, 23), fill=INK)
        d.ellipse((7, 14, 39, 21), fill=IRON2)
        d.ellipse((9, 15, 37, 21), fill=mul(br, .7))
        d.ellipse((9, 16, 37, 21), fill=br)
        a0 = TAU * f / STEPS
        meat = mul(br, .6)
        for j, c in enumerate((meat, (238, 160, 64), meat, (112, 160, 76), (240, 226, 190))[:2 + s]):  # chunks carried round by the ladle
            a = a0 + j * TAU / 5
            x, y = 23 + 10 * math.cos(a), 18.5 + 1.7 * math.sin(a)
            d.rectangle((x - 1, y - 1, x + 1, y), fill=c)
            d.point((x - 1, y - 1), fill=mul(c, 1.3))
        for j in range(3):  # bubbles
            if (f + j * 4) % STEPS < 5:
                x = 14 + j * 8
                d.ellipse((x, 16, x + 2, 18), fill=mul(br, 1.35), outline=mul(br, .75))
        steam(d, 23, 12, f, 4, up=12)
    elif kind == "oven":  # a brick oven: it bakes on the peel in the glow
        br = (170, 92, 64)
        d.pieslice((5, 5, 43, 57), 180, 360, fill=INK)
        d.rectangle((5, 30, 43, 45), fill=INK)
        d.pieslice((6, 6, 42, 56), 180, 360, fill=br)
        d.rectangle((6, 31, 42, 44), fill=br)
        px = im.load()
        for y in range(7, 45):
            for x in range(6, 43):
                if px[x, y][:3] == br and (y % 4 == 0 or (x + y // 4 % 2 * 4) % 8 == 0):
                    px[x, y] = (128, 64, 48, 255)
                elif px[x, y][:3] == br and y % 4 == 1:
                    px[x, y] = (200, 120, 86, 255)
        fl = .5 + .5 * math.sin(TAU * f / STEPS * 2)
        d.pieslice((8, 12, 40, 54), 180, 360, fill=(214, 176, 138))
        d.rectangle((8, 33, 40, 38), fill=(214, 176, 138))
        d.pieslice((10, 14, 38, 52), 180, 360, fill=(74, 26, 16))
        d.rectangle((10, 33, 38, 37), fill=(74, 26, 16))
        d.pieslice((12, 17 + round(fl), 36, 52), 180, 360, fill=(138, 48, 22))
        d.rectangle((12, 34, 36, 37), fill=(138, 48, 22))
        d.pieslice((15, 21 - round(fl), 33, 50), 180, 360, fill=(206, 84, 32))
        d.rectangle((15, 35, 33, 37), fill=(206, 84, 32))
        flames(d, 11, 15, 36, f, 7)
        flames(d, 33, 37, 36, f + 3, 7)
        dx = PEEL[f]
        im.alpha_composite(fd, (24 - fd.width // 2 + dx, 36 - fd.height))
        d.line((8, 36, 24 + dx + fd.width // 2, 36), fill=(196, 146, 90))
        box(d, 5, 38, 43, 39, (152, 140, 128))
        d.rectangle((16, 42, 32, 45), fill=(30, 18, 16))
        flames(d, 17, 31, 45, f, 2)
        steam(d, 24, 10, f, 2, (120, 110, 106), 10)
    elif kind == "tea":  # a table set for tea: the kettle pours, the cup takes colour
        legs(d)
        d.rectangle((15, TOP - 1, 40, TOP), fill=(226, 218, 200))
        top = TOP - fd.height
        rim = np.flatnonzero(np.asarray(fd)[2, :, 3])  # its mouth goes under the spout, whatever its handle does
        im.alpha_composite(fd, (26 - (int(rim[0] + rim[-1]) // 2 if len(rim) else fd.width // 2), top))
        if 4 <= f <= 9:  # water off the spout, a splash
            d.line((25, 13, 25, top + 4), fill=(120, 184, 220))
            d.line((26, 13, 26, top + 4), fill=(224, 242, 250))
            d.point([(22 + f % 3, top + 1), (29 - f % 2, top)], fill=(236, 248, 252))
        steam(d, 30, top + 1, f, 3, up=14)
    else:  # the butcher's block
        box(d, 7, TOP, 40, 43, (186, 130, 80), 1.25)
        for a in range(10, 40, 6):
            d.line((a, TOP + 2, a, 42), fill=(146, 96, 56))
        for y in (39, 42):
            d.line((7, y, 40, y), fill=(92, 94, 104))
        for a in (9, 36):
            box(d, a, 44, a + 2, 45, (112, 72, 44))
        j = 1 if f in (6, 7) else 0  # the block jumps
        im.alpha_composite(fd, (BX + 3 - fd.width // 2, TOP - fd.height - j))  # right of where the cleaver lands
        if f in (6, 7):
            for x, y in ((12, 26), (34, 25), (16, 21), (30, 20)):
                d.point((x + (f - 6) * (1 if x > 20 else -1), y - (f - 6)), fill=(255, 240, 200))
    return im


PEEL = [0, 0, 1, 1, 2, 2, 2, 2, 1, 1, 0, 0]

# near hand x, y, tool tip x, y, body dip: worker frame px (the station's x + 22)
STROKE = {
    "pan": [(0, 28, 32, 0, 0, 0), (2, 28, 33, 0, 0, 1), (4, 28, 29, 0, 0, 0), (6, 28, 31, 0, 0, 0)],
    "pot": [(0, 32, 9, 36, 18, 0), (3, 36, 10, 41, 19, 1), (6, 38, 8, 44, 18, 0), (9, 35, 7, 40, 16, 0)],
    "oven": [(0, 27, 34, 0, 0, 0), (4, 29, 34, 0, 0, 1), (7, 29, 34, 0, 0, 1), (10, 27, 34, 0, 0, 0)],
    "tea": [(0, 31, 13, 0, 0, 0), (3, 35, 9, 0, 0, 0), (9, 35, 9, 0, 0, 0), (11, 31, 13, 0, 0, 0)],
    "block": [(0, 32, 20, 38, 17, 0), (4, 30, 9, 33, 3, 0), (5, 31, 11, 36, 5, 0), (6, 35, 22, 42, 23, 1), (8, 35, 22, 42, 23, 1)],
}


def worker(verb, f, body, look, steel, render, bob=0, idle=False):
    """A cook's frame f. body(bob): the worker without hands (anim.player_pose); render: anim.render48."""
    kind = verb[len("cook_"):]
    hx, hy, tx, ty, dip = [round(v) for v in craft_bench.lerp(STROKE[kind], 0 if idle else f)]
    bob = bob if idle else dip
    skin, wood = hexc(look["skin"]), WOOD
    body = arms.nearer(body(bob), 5)
    n = lambda p: (p[0] / 48.0, p[1] / 48.0)
    tilt = kind == "tea" and not idle and 4 <= f <= 9

    def hand(c, h, far=False):
        arms.arm(c, [(.36, .60 + bob / 48), n(h)], skin, far=far)
        return lambda: arms.hand(c, h[0] / 48, h[1] / 48, skin, far)

    def draw(c):
        far = {"pan": (35, 21), "pot": (29, 20), "oven": (23, 32), "tea": (31, 32), "block": (30, 31)}[kind]
        hand(c, far, True)()
        if kind == "pan":  # the far hand has a spatula ready
            c.line([n((34, 22)), n((39, 19))], wood, .03)
            c.line([n((39, 19)), n((42, 17))], steel, .06)
        body(c)
        grip = hand(c, (hx, hy))
        if kind == "pan":
            c.line([n((hx - 2, hy)), n((32, hy - 1))], wood, .055)
        elif kind == "pot":  # the ladle
            c.line([n((hx - 1, hy - 3)), n((tx, ty))], wood, .045)
            c.line([n((tx - 1, ty)), n((tx + 2, ty))], steel, .07)
        elif kind == "oven":
            c.line([n((15, hy)), n((37, hy))], wood, .045)
            c.line([n((31, hy + .4)), n((38, hy + .4))], steel, .05)
        elif kind == "block":
            c.line([n((hx - 1, hy + 1)), n((hx + 2, hy))], wood, .055)
            dx, dy = tx - hx, ty - hy
            q = math.hypot(dx, dy)
            dx, dy = dx / q, dy / q
            a, b = (hx + dx * 3, hy + dy * 3), (hx + dx * 12, hy + dy * 12)
            c.poly([n(a), n(b), n((b[0] - dy * 5, b[1] + dx * 5)), n((a[0] - dy * 5, a[1] + dx * 5))], steel)
            c.line([n((a[0] - dy * 5, a[1] + dx * 5)), n((b[0] - dy * 5, b[1] + dx * 5))], shade(steel, 1.4), .02)
        grip()
    im = render(draw)
    if kind == "tea":  # the kettle hangs from the hand and tips
        k = Image.new("RGBA", (22, 16))
        d = ImageDraw.Draw(k)
        d.arc((4, 0, 12, 8), 180, 360, fill=INK, width=2)
        d.line((11, 9, 16, 5), fill=INK, width=4)
        d.ellipse((2, 4, 14, 13), fill=INK)
        d.ellipse((3, 5, 13, 12), fill=COPPER)
        d.ellipse((4, 6, 8, 9), fill=COPPER3)
        d.line((11, 8, 15, 5), fill=COPPER, width=2)
        d.line((5, 5, 11, 5), fill=COPPER2)
        if tilt:
            k = k.rotate(-25, Image.NEAREST)
        im2 = Image.new("RGBA", (48, 48))
        im2.alpha_composite(k, (hx - 7, hy))
        im2.alpha_composite(im)
        im = im2
    return im


def table(a, n):
    """The serving table beside the station: a cloth, n of the five dishes it holds."""
    im = Image.new("RGBA", (24, 24))
    d = ImageDraw.Draw(im)
    d.ellipse((1, 20, 23, 23), fill=(0, 0, 0, 70))
    for x in (4, 18):
        box(d, x, 16, x + 1, 21, (112, 72, 44))
    box(d, 2, 12, 21, 16, (232, 224, 206), 1.1, .8)
    for x in range(3, 21, 3):
        d.point((x, 15), fill=(196, 72, 64))
        d.point((x + 1, 14), fill=(196, 72, 64))
    for i in range(n):
        x, y = ((0, 12), (12, 12), (6, 14), (2, 7), (10, 6))[i]
        im.alpha_composite(a, (max(0, min(24 - a.width, x + 6 - a.width // 2)), max(0, y - a.height + 1)))
    return im


def _standing(a):
    """A finished dish on the station's 48 px frame."""
    im = Image.new("RGBA", (48, 48))
    im.alpha_composite(a, (BX - a.width // 2, max(0, TOP - a.height - 2)))
    return im


def node_clips(node_id, item):
    """A recipe's clips for the strip. item(id, px): its art drawn that big."""
    kind, src, out = recipe(node_id)
    small = lambda i, px: bare(i, item(i, round(px * SMALL.get(i, 1))))
    made, served = small(out, FOOD), small(out, SERVED)
    raw = small(src, FOOD) if src else None
    br = broth(out, item(out, 32)) if kind == "pot" else None
    work = []
    for s in list(range(PARTS)) + [None]:
        fd = None if kind == "pot" else food(kind, raw, made, s or 0)
        if fd and s is None:
            fd = Image.new("RGBA", fd.size)
        work += [station(kind, fd, br, s or 0, f * STEPS // SPIN) for f in range(SPIN)]
    return {"work": work, "find": [craft_bench._hop(_standing(made), i) for i in range(craft_bench.HOP_FRAMES)],
            "creel": [table(served, n) for n in range(6)]}


def burnt(art):
    """Any burnt dish (art: burnt_food at FOOD px): the black lump pops off the station and goes up in smoke."""
    a, n, out = _standing(bare("burnt_food", art)), craft_bench.HOP, []
    for i in range(BURNT_FRAMES):
        im, q, r = Image.new("RGBA", (n, n)), i / (BURNT_FRAMES - 1), random.Random(2)
        if q < .5:
            im.alpha_composite(a, (round(16 * q), n - 48 - round(56 * q * (1 - q))))
        smoke = Image.new("RGBA", (n, n))
        d = ImageDraw.Draw(smoke)
        for _ in range(5 if i < 3 else 16):
            u = q * r.uniform(.7, 1.1)
            x, y, z = 28 + r.uniform(-9, 9) * (.5 + u), n - 24 - u * 26 + r.uniform(-6, 6), 2 + 3 * u
            g = r.randint(38, 74)
            d.ellipse((x - z, y - z, x + z, y + z), fill=(g, g - 3, g - 4, int(235 * max(0, 1 - u) ** .6)))
        im.alpha_composite(smoke)
        out.append(im)
    return out
