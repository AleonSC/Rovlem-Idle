"""What Crafting's crew does in its strip (WorkScene.cs; mockups/craft-strip): six kinds of bench work, whatever the recipe.
Worker clips "craft_<kind>" (NodeDef.SceneVerb, ContentDb.CraftVerb), STEPS frames that loop once a second by the clock:
- wood: knife strokes up the piece, curls flying. jewel: taps of a small hammer, sparks. leather, cloth: a stitch pushed
  in and the thread pulled tight. clay: both hands raise the walls on a turning wheel. glass: a bubble on a blowpipe.
Per recipe, all made from the item's own sprite, so a new recipe needs no drawing of its own:
- "<node>_work": the bench with the piece on it, from a rough blank to nearly done in PARTS steps of the action's
  progress (clay: SPIN frames of the wheel per part).
- "<node>_find" (HOP px frames, from the bench's left): the finished piece hopping into the crate.
- "<node>_creel" (24 px frames at lane CRATE): the crate, 0-5 pieces in it."""
import functools
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import arms
from .core import hexc, shade
from .craft_strip import INK, TAU, box, c3, jar, mul
from .style_armour import ROBES

STEPS, PARTS, SPIN = 12, 5, 4
HOP, HOP_FRAMES, CRATE = 80, 7, 64
KINDS = ("wood", "jewel", "leather", "cloth", "clay", "glass")
VERBS = ["craft_" + k for k in KINDS]
TIERED = ("wood", "jewel", "leather")  # the knife, hammer and awl are the tool tier
BX, TOP = 23, 37  # the bench's middle and top in the target's 48 px frame (which stands ST into the lane)
ST = 22
WOOD, THREAD = hexc("#7a5130"), hexc("#efe8da")
PIPE, PIPE2 = hexc("#3c3e46"), hexc("#969aa4")
FIXED = {"wood": WOOD, "thread": THREAD, "pipe": PIPE, "pipe2": PIPE2}
BONE = ("#8f8670", "#c2b99c", "#ebe4cc")
PLANK, OWN_WOOD = ("#74502e", "#a37542", "#cfa268"), ("totem", "unstrung", "blank", "crude", "bark", "altar")
DEERSKIN = ("#86532e", "#a8683a", "#d29662")  # the staghorn set's hide (its green trim would tint the colour taken from it)
CLAY, MOLTEN = ("#6c6260", "#948884", "#b8aca6"), ("#d8641e", "#ff9c38", "#ffe08a")
JEWEL = {"silver": ("#8890a4", "#ccd2de", "#f4f6fa"), "gold": ("#b0741c", "#e8b038", "#ffdc74")}  # a ring starts as its metal, not its stone
FABRICS = ("cloth",) + tuple("cloth_" + k for k in "linen wool thistle lotus seasilk moth nightbloom ember astral".split())  # ContentDb.RobeTiers, all woven
SEWN = ("bowstring", "thread") + FABRICS
# Hunter's capes, boots and gloves (ContentDb.Hunter HunterGear, Crafting's "Hunting Gear" group).
HUNTING_GEAR = ("harefoot_boots", "foxtail_cape", "boartusk_gloves", "mirecroc_boots", "ramhorn_gloves", "golden_mantle", "frostpaw_boots", "sabreclaw_gloves", "whitestag_cloak")
# Hunter's armour sets (HunterSets, the "Hunting Sets" group): all three are hide, the staghorn robe too.
HUNTING_SETS = tuple(s + p for s, ps in (("bearhide", ("_helmet", "_leggings", "_coat")), ("wolfpelt", ("_coif", "_chaps", "_body")),
                                         ("staghorn", ("_hat", "_robe_bottom", "_robe_top"))) for p in ps)


def kind(node_id):
    """A recipe's kind (ContentDb.CraftVerb says the same; a core test checks the clay)."""
    i = node_id[len("craft_"):]
    if i == "cooking_dish":
        return "clay"
    if i in ("molten_glass", "vial"):
        return "glass"
    if i in HUNTING_GEAR + HUNTING_SETS:
        return "leather"
    if i in SEWN or i.endswith(("_hat", "_robe_top", "_robe_bottom")) or i.endswith(("_gloves", "_boots")) and i.rsplit("_", 1)[0] in ROBES:
        return "cloth"
    if i == "bellows" or i.endswith(("_coif", "_chaps", "_body", "_gloves", "_boots")):
        return "leather"
    if i.endswith(("_ring", "_amulet", "_band", "_pendant")):
        return "jewel"
    return "wood"


def lerp(keys, f):
    """keys: (frame, value...), looping over STEPS."""
    n = len(keys)
    for i in range(n):
        a, b = keys[i], keys[(i + 1) % n]
        f0, f1 = a[0], b[0] if i + 1 < n else STEPS + keys[0][0]
        if f0 <= f < f1:
            k = (f - f0) / (f1 - f0)
            return [u + (v - u) * k for u, v in zip(a[1:], b[1:])]
    return list(keys[0][1:])


# near hand x, y, tool tip x, y, body dip: worker frame px
STROKE = {
    "wood": [(0, 31, 28, 36, 30, 0), (2, 31, 28, 36, 30, 0), (6, 37, 21, 42, 23, 1), (8, 36, 19, 41, 18, 0)],
    "jewel": [(0, 33, 18, 38, 14, 0), (3, 32, 16, 36, 11, 0), (5, 35, 23, 41, 22, 1), (7, 34, 20, 39, 17, 0), (9, 35, 23, 41, 22, 1), (10, 34, 20, 39, 17, 0)],
    "leather": [(0, 36, 25, 40, 25, 0), (3, 37, 25, 42, 25, 1), (5, 35, 23, 39, 22, 0), (8, 27, 12, 30, 9, 0), (9, 27, 12, 30, 9, 0)],
    "cloth": [(0, 37, 26, 41, 27, 0), (3, 38, 26, 42, 26, 1), (5, 36, 23, 40, 22, 0), (8, 29, 11, 32, 8, 0), (9, 29, 11, 32, 8, 0)],
    "clay": [(0, 34, 33, 0, 0, 0), (6, 35, 28, 0, 0, 0), (8, 35, 28, 0, 0, 0)],
    "glass": [(0, 30, 21, 0, 0, 0), (3, 31, 20, 0, 0, 0), (6, 30, 21, 0, 0, 1), (9, 29, 20, 0, 0, 0)],
}
HOLD = {"wood": (32, 31), "jewel": (34, 30), "leather": (34, 30), "cloth": (34, 30), "clay": None, "glass": (24, 19)}


def worker(verb, f, body, look, steel, render, bob=0, idle=False):
    """A crafter's frame f. body(bob): the worker without hands (anim.player_pose); render: anim.render48."""
    kind = verb[len("craft_"):]
    hx, hy, tx, ty, dip = [round(v) for v in lerp(STROKE[kind], 0 if idle else f)]
    bob = bob if idle else dip
    skin = hexc(look["skin"])
    body = arms.nearer(body(bob), 5)
    n = lambda p: (p[0] / 48.0, p[1] / 48.0)

    def limb(c, h, far=False):
        arms.arm(c, [(.36, .60 + bob / 48), n(h)], skin, far=far)

    def fist(c, h, far=False):
        arms.hand(c, h[0] / 48, h[1] / 48, skin, far)

    def draw(c):
        hold = HOLD[kind] or (hx + 1, hy - 1)
        limb(c, hold, True)
        if kind != "clay":
            fist(c, hold, True)
        body(c)
        if kind == "glass":  # the blowpipe, from the lips to the bubble
            c.line([n((20, 19)), n((41, 21))], PIPE, .05)
            c.line([n((20, 18.6)), n((41, 20.6))], PIPE2, .018)
        limb(c, (hx, hy))
        if kind == "wood":
            c.line([n((hx - 2, hy)), n((hx, hy))], WOOD, .05)
            c.line([n((hx, hy)), n((tx, ty))], steel, .05)
            c.line([n((hx, hy - .5)), n((tx, ty - .5))], shade(steel, 1.4), .014)
        elif kind == "jewel":
            c.line([n((hx - 2, hy + 2)), n((tx, ty))], WOOD, .035)
            c.line([n((tx - 1, ty - 2)), n((tx + 2, ty + 1))], steel, .085)
        elif kind in ("leather", "cloth"):
            c.line([n((hx, hy)), n((tx, ty))], steel, .02 if kind == "cloth" else .035)
        fist(c, (hx, hy))
    im = render(draw)
    if idle:
        return im
    if kind in ("leather", "cloth") and 4 <= f <= 11:  # the thread drawn through and pulled tight
        d = ImageDraw.Draw(im)
        d.line((hx + 2, hy, 41, 26), fill=THREAD)
    fx(im, kind, f)
    return im


@functools.lru_cache(None)
def bench(kind, f):
    im = Image.new("RGBA", (48, 48))
    d = ImageDraw.Draw(im)
    wd = (150, 98, 57)
    d.ellipse((4, 42, 43, 47), fill=(0, 0, 0, 70))
    if kind == "clay":  # the potter's wheel: the head and the flywheel turn
        box(d, 21, 37, 25, 43, (112, 72, 44))
        box(d, 8, 41, 38, 43, wd)
        for a in (9, 36):
            box(d, a, 41, a + 1, 45, (112, 72, 44))
        box(d, 10, TOP, 36, TOP + 1, (128, 118, 112))
        for j in range(3):
            a = TAU * (f / STEPS * 2 + j / 3)
            if math.sin(a) > -.2:
                x = 23 + 12 * math.cos(a)
                d.line((x, TOP + 1, x + 1, TOP + 1), fill=(204, 196, 188))
                d.line((x * 1.0, 41, x + 3, 41), fill=(206, 154, 96))
        jar(d, 42, 45, 5, 7, (92, 120, 140))
        return im
    box(d, 5, TOP, 41, TOP + 2, wd)
    d.line((5, TOP + 1, 40, TOP + 1), fill=(132, 84, 48))
    for a in (8, 36):
        box(d, a, TOP + 4, a + 2, 45, (112, 72, 44))
    d.line((12, 41, 34, 41), fill=INK, width=3)
    d.line((12, 41, 34, 41), fill=(112, 72, 44))
    if kind == "jewel":
        box(d, 12, TOP - 3, 33, TOP - 1, (92, 96, 106), 1.5)
        for i, c in enumerate([(206, 58, 80), (76, 176, 120), (88, 128, 220)]):
            d.point((36 + i * 2, TOP - 1), fill=c)
            d.point((36 + i * 2, TOP - 2), fill=mul(c, 1.5))
    elif kind == "glass":
        box(d, 16, TOP - 4, 30, TOP - 1, (104, 108, 116), 1.4)
    elif kind == "cloth":
        box(d, 37, TOP - 5, 40, TOP - 1, (206, 84, 60))
        d.line((36, TOP - 5, 41, TOP - 5), fill=(206, 170, 118))
    elif kind == "leather":
        box(d, 37, TOP - 4, 40, TOP - 1, (214, 200, 160))
    return im


def finished(kind, a, flip, shadow):
    """The finished item on the target's frame, its feet on the bench. a: its 32 px sprite; shadow: one is painted under it."""
    if flip:
        a = a.transpose(Image.FLIP_LEFT_RIGHT)
    a = np.asarray(a).copy()
    a[a[..., 3] < 200] = 0  # its painted shadow
    a = Image.fromarray(a, "RGBA")
    a = a.crop(a.getbbox())
    b = np.asarray(a).astype(int)
    dark = [(b[y][b[y][:, 3] > 0][:, :3].sum(axis=1).mean() < 135) for y in range(len(b))]
    n = len(b)
    while shadow and n > 2 and dark[n - 1] and dark[n - 2]:  # a shadow painted under it: one dark row is its edge
        n -= 1
    a = a.crop((0, 0, a.width, n))
    top = TOP - 3 if kind == "jewel" else TOP
    im = Image.new("RGBA", (48, 48))
    im.alpha_composite(a, (BX - a.width // 2, max(0, top - a.height)))
    return im


def grow(mask, n):
    im = Image.fromarray((mask * 255).astype(np.uint8), "L")
    for _ in range(n):
        im = im.filter(ImageFilter.MaxFilter(3))
    return np.asarray(im) > 0


def piece(kind, fin, cols, s):
    """The work after s of PARTS parts: 0 the raw stuff. fin: finished(); cols: the raw stuff's dark, mid and light."""
    a = np.asarray(fin).copy()
    mask = a[..., 3] > 0
    ys, xs = np.nonzero(mask)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    if cols:
        cols = [c3(c) for c in cols]
    else:
        px = a[mask][:, :3]
        px = px[px.sum(axis=1) > 75]
        md = np.median(px, axis=0)
        cols = [mul(md, .8), mul(md, 1.0), mul(md, 1.3)]
        if kind == "wood" and max(cols[1]) < 105:  # dark woods still read against the wall
            cols = [mul(md, 1.05), mul(md, 1.35), mul(md, 1.75)]
    if kind == "clay":  # the walls rise
        k = (.34, .5, .66, .82, 1)[s]
        w = (.62, .74, .84, .93, 1)[s]
        g = np.asarray(fin.crop((x0, y0, x1 + 1, y1 + 1)).convert("L"), np.float64)
        al = Image.fromarray((mask[y0:y1 + 1, x0:x1 + 1] * 255).astype(np.uint8))
        size = (max(4, int((x1 - x0 + 1) * w)), max(6, int((y1 - y0 + 1) * k)))
        al, g = al.resize(size, 0), np.asarray(Image.fromarray(g.astype(np.uint8)).resize(size, 0)).astype(float)
        c = np.where((g > 118)[..., None], cols[2], np.where((g > 62)[..., None], cols[1], cols[0]))
        c = np.where((g < 34)[..., None], INK, c).astype(np.uint8)
        out = Image.new("RGBA", (48, 48))
        out.paste(Image.fromarray(c, "RGB"), (BX - size[0] // 2, TOP - size[1]), al)
        return _edge(out)
    if kind == "glass":  # the bubble on the pipe's end swells
        out = Image.new("RGBA", (48, 48))
        d = ImageDraw.Draw(out)
        r = 2.5 + s * 1.1
        cx, cy = 20 + r, 21
        d.ellipse((cx - r - 1, cy - r - 1, cx + r + 1.5, cy + r + 1), fill=INK + (255,))
        d.ellipse((cx - r, cy - r, cx + r + .5, cy + r), fill=cols[0] + (255,))
        d.ellipse((cx - r + 1, cy - r, cx + r - .5, cy + r - 1.5), fill=cols[1] + (255,))
        d.rectangle((cx - r / 2, cy - r / 2 - .5, cx - r / 2 + 1, cy - r / 2 + .5), fill=cols[2] + (255,))
        return out
    # wood, metal and hide: a rough blank of the shape, worked into the finished thing part by part
    rough = grow(mask, 2 if kind == "wood" else 1) if kind != "cloth" else grow(mask, 1)
    rough[(TOP if kind != "jewel" else TOP - 3):] = False
    rough[:y0] = False
    core = rough & ~(grow(~rough, 1))
    out = np.zeros((48, 48, 4), np.uint8)
    r = np.random.RandomState(6)
    for y in range(48):
        for x in range(48):
            if not rough[y, x]:
                continue
            if not core[y, x]:
                c = INK
            elif kind == "wood":
                c = cols[2] if not core[y - 1, x] else cols[0] if not core[y, min(47, x + 1)] or (x * 3 + y // 3) % 11 == 0 else cols[1]
            else:
                c = cols[2] if not core[y - 1, x] or not core[y, x - 1] else cols[0] if not core[y, min(47, x + 1)] else cols[1]
                if kind in ("leather", "cloth") and (x + y) % 5 == 0 and not (core[y - 2:y + 3, x - 2:x + 3].all()):
                    c = (240, 232, 214)  # chalk marks round the cut
            out[y, x] = tuple(c) + (255,)
    k = s / PARTS
    for y in range(48):
        for x in range(48):
            u = (y - y0) / (y1 - y0 + 1) if kind in ("wood", "jewel") else (x - x0) / (x1 - x0 + 1)
            if s and u < k + r.uniform(-.03, .03):
                out[y, x] = a[y, x]
    return Image.fromarray(out, "RGBA")


def fx(im, kind, f):
    """What flies off the work, over the worker's frame: curls, sparks, the glow of hot glass."""
    d = ImageDraw.Draw(im)
    if kind == "wood":
        for j in range(2):
            p = (f - 3 - j * 3) % STEPS
            if p < 7:
                x, y = ST + 18 - p * 1.3 - j * 2, 20 - 5 * p / 2 + p * p * .75 + j * 3
                if y < TOP - 1:
                    d.point([(x, y), (x + 1, y - 1), (x + 2, y - 1), (x + 3, y)], fill=hexc("#f4e2b8"))
                    d.point((x + 3, y + 1), fill=hexc("#d9b77c"))
    elif kind == "jewel":
        for h in (5, 9):
            p = f - h
            if 0 <= p < 4:
                r = random.Random(h)
                for _ in range(8):
                    a, v = r.uniform(-math.pi, 0), r.uniform(1.5, 3.2)
                    d.point((ST + 20 + math.cos(a) * v * (p + 1), 22 + math.sin(a) * v * (p + 1) * .8 + p * p * .5),
                            fill=(255, 246, 190) if p < 2 else (255, 176, 70))
                if p == 0:
                    d.line((ST + 17, 22, ST + 23, 22), fill=(255, 250, 216))
                    d.line((ST + 20, 19, ST + 20, 25), fill=(255, 250, 216))
    elif kind == "glass":
        for j in range(3):
            p = (f / STEPS + j / 3) % 1
            d.point((ST + 19 + j * 2 + round(math.sin(p * 7 + j)), 13 - int(p * 8)), fill=(255, 190, 100, int(230 * (1 - p))))


def _edge(im):
    """A 1 px dark edge round everything drawn, like the game's sprites."""
    a = np.asarray(im).copy()
    on = a[..., 3] > 0
    p = np.pad(on, 1)
    a[(p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~on] = INK + (255,)
    return Image.fromarray(a, "RGBA")


def _on_bench(kind, part, spin, work):
    """The bench with the work on it, the shavings piling up, wet clay shining as it turns."""
    im = bench(kind, spin * STEPS // (2 * SPIN)).copy()
    im.alpha_composite(work)
    d = ImageDraw.Draw(im)
    if kind == "wood":
        for i in range(min(9, part * 2)):
            x = 7 + (i * 5) % 13
            d.line((x, TOP - 1 - (i > 5), x + 1, TOP - 1 - (i > 5)), fill=(222, 190, 134) if i % 2 else (184, 144, 92))
    elif kind == "clay":
        b = work.getbbox()
        for j in range(3):
            a = TAU * (spin / SPIN + j) / 3
            if math.sin(a) > 0:
                x, y = 23 + (b[2] - b[0]) * .36 * math.cos(a), b[3] - 4 - j * max(1, (b[3] - b[1] - 9) // 3)
                d.line((x, y, x + 2, y), fill=(222, 214, 206))
    return im


def crate(fin, n):
    """The crate beside the bench with n finished pieces in it, its feet on row 21 of 24."""
    im = Image.new("RGBA", (24, 24))
    d = ImageDraw.Draw(im)
    ic = fin.crop(fin.getbbox())
    ic = ic.resize((max(4, ic.width // 2), max(4, ic.height // 2)), Image.NEAREST)
    d.ellipse((1, 20, 23, 23), fill=(0, 0, 0, 70))
    d.rectangle((3, 11, 20, 15), fill=(58, 36, 24))
    for i in range(n):
        im.alpha_composite(ic, (max(0, min(24 - ic.width, 3 + (i * 7) % 15 - ic.width // 6)), max(0, 17 - ic.height + (i % 2))))
    box(d, 3, 14, 20, 21, (152, 102, 60))
    d.line((3, 18, 20, 18), fill=(98, 62, 38))
    return im


def _hop(fin, i):
    """Frame i of the finished piece's hop off the bench, into the crate."""
    q = i / HOP_FRAMES
    im = Image.new("RGBA", (HOP, HOP))
    im.alpha_composite(fin, (round(30 * q), HOP - 48 - round(32 * q * (1 - q) - 6 * q)))
    return im


def node_clips(node_id, sprite):
    """A recipe's clips for the strip. sprite: the item's 32 px art."""
    k, item = kind(node_id), node_id[len("craft_"):]
    fin = finished(k, sprite, item.startswith("unstrung_"), "totem" in item or item in ("cooking_dish", "vial"))
    raw = {"clay": CLAY, "glass": MOLTEN}.get(k)
    if item.startswith("bone_"):
        raw = BONE
    elif item.startswith("staghorn_"):
        raw = DEERSKIN
    elif k == "wood" and not item.startswith(OWN_WOOD):
        raw = PLANK
    elif item.endswith(("_ring", "_band", "_pendant")):
        raw = JEWEL["silver" if item.startswith("silver_") else "gold"]
    spins = SPIN if k == "clay" else 1
    return {"work": [_on_bench(k, s, i, piece(k, fin, raw, s)) for s in range(PARTS) for i in range(spins)],
            "find": [_hop(fin, i) for i in range(HOP_FRAMES)],
            "creel": [crate(fin, n) for n in range(6)]}
