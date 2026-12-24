"""What Construction's crew does in its yard (WorkScene.cs; mockups/construction-strip; the yard: build_strip.py): six kinds of work,
whatever the recipe (kind(); ContentDb.BuildVerb says the same).
Worker clips "build_<kind>": STEPS frames that loop once a second by the clock, for each of PARTS parts of the action's progress. FRAME
px frames, only for room to reach: the worker stands at their bottom left. The hands know the part, not the recipe, so where they
work is fixed here and the pieces are drawn to fit it:
- saw: a log on trestles ripped into boards, the blade a bit further along it each part.
- join: a hammer and a nail, HITS up the near edge: posts, the whole frame, boards up it, then its own colours. Low pieces stand on
  a table, tall ones on the ground.
- lay: a hearth course by course (COURSE), a stone off the heap and the trowel.
- mould: clods slapped into a mould (a pot), struck off level, the mould lifted away.
- glass: molten glass rolled flat, cooling from white to clear.
- paint: primed, then painted from the top down (STROKE).
Per recipe, all made from the item's own sprite, so a new recipe needs no drawing of its own:
- "<node>_work": the piece taking shape, a frame a part, or STEPS a part where something on it moves.
- "<node>_rest": nobody at work.
- "<node>_find" (HOP px frames, from the station's left): the finished piece hopping onto the pile; a repair's "_burst" stays put.
- "<node>_creel" (PILE px frames at lane 64): 0-5 done: boards, bricks, panes in a rack, or a hand cart. A repair has none.
Everything here is in lane px: the worker's frame starts at 0, the station's 48 px frame at ST."""
import functools
import math
import random

import numpy as np
from PIL import Image, ImageDraw

from . import arms
from .chore_poses import INK, outline, shade
from .construction import WOODS
from .core import hexc
from .craft_bench import HOP, HOP_FRAMES, PARTS, ST, STEPS
from .craft_strip import DITHER, TAU
from .forge import heat_col
from .forge_bench import trim
from .plain import EMBER, GOLD

KINDS = ("saw", "join", "lay", "mould", "glass", "paint")
VERBS = ["build_" + k for k in KINDS]
TIERED = ("saw", "join", "lay")  # the saw, hammer and trowel are the tool tier; the rest is done by hand
MOVES = ("mould", "glass", "paint")  # the work has a frame per frame of the hands
FRAME, PILE = 64, 32
MID, LEFT = 47, 31  # the work's middle, and the near edge a joiner nails
BASE, BENCH, LOW = 41, 31, 24  # the foot of what stands on the ground and on the table; pieces up to LOW px go on the table
HITS = (28, 17, 26, 18, 23)  # the nail, part by part
COURSE = (37, 30, 24, 17, 13)  # the top of the course being laid
STROKE = (14, 19, 24, 28, 32)  # the brush
CUT = (39, 42, 46, 49, 52)  # the blade
WOOD = {"oak_chair": "oak", "oak_bookshelf": "oak", "oak_door": "oak", "ribbon_board": "oak", "window": "oak",  # else plain planks
        "trapdoor": "willow", "hill_painting": "willow", "willow_chest": "willow", "armchair": "willow",
        "four_poster_bed": "maple", "staircase": "maple", "grand_bookcase": "maple", "grand_ribbon_board": "yew",
        "ironwood_throne": "ironwood", "elder_wardrobe": "elderwood"}
BARE = {"chandelier": (206, 160, 66), "armour_stand": (150, 158, 176)}  # framed in metal
PRIMER = {"golden_statue": (190, 186, 184)}  # else canvas
FIRE = set(EMBER + GOLD)
PLANK, PALE, HAFT, IRON = (158, 108, 66), (222, 180, 120), (146, 98, 60), (150, 156, 172)
STONE, CLAY, CLAY2, RED, GLASS = (150, 144, 138), (150, 106, 86), (178, 132, 108), (188, 84, 62), (150, 206, 224)
NAIL, MORTAR, FLASH = (206, 212, 222), (236, 230, 218), (255, 250, 220)
CHIPS, CLODS, SPLASH = (shade(PALE, 1.12), PALE, shade(PALE, .8)), (CLAY, CLAY2, shade(CLAY, .7)), (MORTAR, shade(MORTAR, .82))
FIXED = {"b%d" % i: c for i, c in enumerate(  # what a worker holds: no colour the customizer would recolour
    (PLANK, PALE, HAFT, shade(HAFT, 1.3), IRON, shade(IRON, 1.45), shade(IRON, .66), shade(IRON, .56), STONE, shade(STONE, 1.3), NAIL, FLASH, CLAY2) + CHIPS + CLODS + SPLASH)}


def item_of(node_id):
    return node_id[len("build_"):] if node_id.startswith("build_") else node_id


def kind(node_id):
    """How a recipe is worked."""
    i = item_of(node_id)
    if i.startswith("plank"):
        return "saw"
    if i in ("brick", "potted_fern"):
        return "mould"
    if i == "window_pane":
        return "glass"
    if i.endswith("_hearth"):
        return "lay"
    if i in ("hill_painting", "golden_statue", "red_rug"):
        return "paint"
    return "join"


def wood_of(node_id):
    """(bark, face) of what a recipe is made from."""
    i = item_of(node_id)
    if i in BARE:
        return shade(BARE[i], .6), BARE[i]
    w = (i[len("plank_"):] or "normal") if i.startswith("plank") else WOOD.get(i, "normal")
    return tuple(tuple(hexc(c)[:3]) for c in WOODS[w])


# ---------------------------------------------------------------- drawing

def lay(*fns):
    """Shapes with an ink edge, on a lane's canvas."""
    im = Image.new("RGBA", (112, 48))
    d = ImageDraw.Draw(im)
    for f in fns:
        f(d)
    return outline(im)


def canvas():
    return Image.new("RGBA", (112, 48))


def keys(f, ks):
    """The values at loop frame f between key frames (frame, value...)."""
    for a, b in zip(ks, ks[1:]):
        if f <= b[0]:
            k = (f - a[0]) / (b[0] - a[0])
            return [round(p + (q - p) * k) for p, q in zip(a[1:], b[1:])]
    return list(ks[-1][1:])


def shadow(im, x0, x1):
    ImageDraw.Draw(im).ellipse((x0, 43, x1, 47), fill=(0, 0, 0, 80))


def table(im, x0, x1, y, c=PLANK):
    im.alpha_composite(lay(lambda d: [d.rectangle((q, y + 3, q + 2, 45), fill=shade(c, .72)) for q in (x0 + 2, x1 - 4)],
                           lambda d: (d.line((x0 + 4, y + 8, x1 - 4, y + 8), fill=shade(c, .66)), d.rectangle((x0, y, x1, y + 2), fill=c),
                                      d.line((x0, y, x1, y), fill=shade(c, 1.35)), d.line((x0, y + 2, x1, y + 2), fill=shade(c, .8)))))


def burst(im, x, y, p, cols, n=9, seed=1, speed=2.2):
    """Chips off a blow, p frames after it."""
    r, d = random.Random(seed), ImageDraw.Draw(im)
    for i in range(n):
        a, v = r.uniform(-math.pi * 1.05, .1), r.uniform(.8, speed)
        q = p + .7
        px, py = x + math.cos(a) * v * q, y + math.sin(a) * v * q * .9 + .22 * q * q
        if py < 46:
            d.point((px, py), fill=cols[i % len(cols)])
            if i % 3 == 0:
                d.point((px + 1, py), fill=cols[i % len(cols)])


# ---------------------------------------------------------------- the hands

def bristles(f):
    """How far along its stroke the brush is, and up or down it (px)."""
    u = f / STEPS * TAU * 2
    return round(MID - 1 + 7 * math.sin(u - 1)), round(1.5 * math.cos(u))


def worker(verb, s, f, body, skin, steel, render, bob=0, idle=False):
    """A builder at part s of the work, frame f of the hands' loop. body(dy): the worker without hands (anim.player_pose); render:
    anim.render48; steel: the tool tier's metal."""
    im, k, steel = canvas(), verb[len("build_"):], tuple(steel[:3])

    def stand(dy=0, x=0):
        im.alpha_composite(render(body(dy + bob)), (x, 0))

    def hand(x, y, far=False, way=(1, 0)):
        px = arms.hand_pixels(x, y + bob, skin, way=way, far=far)
        im.alpha_composite(lay(lambda d: [d.point(q, fill=c) for q, c in px.items()]))
    {"saw": _saw, "join": _join, "lay": _lay, "mould": _mould, "glass": _glass, "paint": _paint}[k](im, s, f, stand, hand, steel, bob, idle)
    out = Image.new("RGBA", (FRAME, FRAME))
    out.alpha_composite(im.crop((0, 0, FRAME, 48)), (0, FRAME - 48))
    return out


def _saw(im, s, f, stand, hand, steel, bob, idle):
    """Down through the log stroke by stroke, a step along it each part; the other hand holds it still."""
    stroke = 0 if idle else 4 * math.sin(f / STEPS * TAU * 2)
    cut = CUT[s]
    stand(1 if stroke > 1 else 0, (0, 1, 2, 2, 3)[s])
    hand(29 + min(4, s), 25, True, (0, 1))
    hx, hy = cut - 6 + stroke * .5, 16 + stroke
    tx, ty = hx + 11, hy + 24
    im.alpha_composite(lay(lambda d: (d.polygon([(hx - 1, hy + 1), (hx + 6, hy - 2), (tx + 1, ty - 1), (tx - 1, ty)], fill=steel), d.line((hx + 6, hy - 2, tx + 1, ty - 1), fill=shade(steel, 1.3)))))
    d = ImageDraw.Draw(im)
    for i in range(1, 11, 2):  # teeth
        d.point((hx - 1 + 11 * i / 11, hy + 1 + 24 * i / 11), fill=shade(steel, .5))
    im.alpha_composite(lay(lambda d: (d.rectangle((hx - 3, hy - 4, hx + 5, hy), fill=HAFT), d.line((hx - 3, hy - 4, hx + 5, hy - 4), fill=shade(HAFT, 1.3)))))
    hand(round(hx + 1), round(hy - 1) - bob, way=(.4, 1))
    if not idle:
        d = ImageDraw.Draw(im)
        for i in range(9):  # sawdust falls with every stroke
            q = (f / STEPS * 2 + i / 9) % 1
            d.point((cut + 2 + (i * 5 % 7 - 3) * (.4 + q), 35 + q * 10), fill=CHIPS[i % 2 * 2])


SWING = [(0, -14, -9, -13, -18), (3, -15, -10, -18, -18), (4, -10, 1, -3, 0), (5, -10, 1, -3, 0), (7, -14, -7, -11, -15), (9, -10, 1, -3, 0), (12, -14, -9, -13, -18)]


def _join(im, s, f, stand, hand, steel, bob, idle):
    """Two blows a second on a nail, up the near edge as the piece goes up."""
    cx, cy = LEFT + 3, HITS[s]
    if idle:  # the hammer held up at the chest
        stand()
        hx, hy, tx, ty = 27, 28 + bob, 29, 18 + bob
    else:
        stand(1 if f in (4, 5, 9) else 0)
        im.alpha_composite(lay(lambda d: d.line((cx - 3, cy, cx + 1, cy), fill=NAIL)))
        hand(cx - 2, cy + 5, True)
        hx, hy, tx, ty = keys(f, SWING)
        hx, hy, tx, ty = cx + hx, max(15, cy + hy), cx + tx, max(9, cy + ty)

    def hammer(d):
        d.line((hx, hy, tx, ty), fill=HAFT, width=2)
        ln = math.hypot(tx - hx, ty - hy) or 1
        ux, uy = -(ty - hy) / ln, (tx - hx) / ln
        d.line((tx - ux * 3, ty - uy * 3, tx + ux * 3, ty + uy * 3), fill=steel, width=3)
    im.alpha_composite(lay(hammer))
    hand(hx, hy - bob, way=(tx - hx, ty - hy))
    for b in () if idle else (4, 9):
        q = (f - b) % STEPS
        if q < 5:
            burst(im, cx, cy, q, CHIPS, 9, b + s, 1.9)
        if q == 0:
            d = ImageDraw.Draw(im)
            d.line((cx - 5, cy, cx + 1, cy), fill=FLASH), d.line((cx - 2, cy - 3, cx - 2, cy + 3), fill=FLASH)


def _lay(im, s, f, stand, hand, steel, bob, idle):
    """A stone off the heap, bedded in mortar and tapped down with the trowel."""
    y = COURSE[s]
    at = LEFT + 5 + s * 11 % 19

    def trowel(x, q):
        im.alpha_composite(lay(lambda d: (d.polygon([(x + 1, q + 1), (x + 9, q + 2), (x + 1, q + 4)], fill=steel), d.line((x - 3, q, x + 1, q + 1), fill=HAFT, width=2))))
    if idle:
        stand()
        trowel(30, 28 + bob)
        hand(26, 28)
        return
    stand(2 if f < 3 else 0)
    x, q = keys(f, [(0, 28, 38), (2, 28, 38), (5, 34, max(9, y - 9)), (7, at, y - 3), (9, at, y - 3), (12, 28, 38)])
    if 1 <= f <= 8:
        im.alpha_composite(lay(lambda d: (d.rectangle((x, q - 1, x + 5, q + 2), fill=STONE), d.line((x, q - 1, x + 5, q - 1), fill=shade(STONE, 1.3)))))
    tx, tq = at - 7, y - 5 - (2 if f in (8, 10) else 0)
    trowel(tx, tq)
    hand(tx - 4, tq, True)
    hand(x - 1, q)
    if 7 <= f < 11:
        burst(im, at + 3, y, f - 7, SPLASH, 7, s, 1.4)


def lift(f):
    """How far the mould is off the table in the last part."""
    return 5 + round(1.4 * math.sin(f / STEPS * TAU))


def _mould(im, s, f, stand, hand, steel, bob, idle):
    """Clods from the heap, over, down hard; struck off with a straightedge; the mould lifted."""
    stand(1 if f in (5, 6) and s < 3 and not idle else 0)
    if idle:
        hand(28, 27, True), hand(34, 28)
    elif s < 3:
        x, y = keys(f, [(0, 32, 21), (2, 36, 12), (4, 47, 11), (5, 50, 22), (7, 50, 22), (10, 36, 16), (12, 32, 21)])
        if f < 5:
            im.alpha_composite(lay(lambda d: d.ellipse((x - 2, y, x + 5, y + 6), fill=CLAY2)))
        hand(28, 22, True)
        hand(x, y, way=(.4, 1))
        if 5 <= f < 9:
            burst(im, 51, 24, f - 5, CLODS, 9, s + 2, 1.7)
    elif s == 3:
        x = round(50 + 7 * math.sin(f / STEPS * TAU))
        im.alpha_composite(lay(lambda d: d.rectangle((x - 3, 21, x + 1, 24), fill=PALE)))
        hand(x - 4, 20, True), hand(x - 1, 20)
        ImageDraw.Draw(im).point([(60 + f % 3, 27 + f % 5), (61, 30 + f % 3)], fill=CLAY2)
    else:
        hand(42, 25 - lift(f), True, (0, 1)), hand(60, 26 - lift(f), way=(0, 1))


SHEET = ((6, 6), (8, 5), (11, 4), (13, 3), (15, 2))  # the glass, part by part: half its width, and how thick


def _glass(im, s, f, stand, hand, steel, bob, idle):
    """Both hands on an iron roller."""
    w, h = SHEET[0 if idle else s]
    x = MID if idle else round(MID - 1 + (w - 2) * math.sin(f / STEPS * TAU))
    stand(1 if x > MID + 7 else 0)
    y = 32 - h - 6
    hand(x - 5, y - 2 - bob, True)
    im.alpha_composite(lay(lambda d: (d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=IRON), d.arc((x - 5, y - 5, x + 5, y + 5), 170, 300, fill=shade(IRON, 1.45)), d.arc((x - 5, y - 5, x + 5, y + 5), 0, 110, fill=shade(IRON, .66)))))
    d = ImageDraw.Draw(im)
    for i in range(3):  # it turns as it goes
        q = x / 5 + i * TAU / 3
        d.point((x + 3.4 * math.cos(q), y + 3.4 * math.sin(q)), fill=shade(IRON, .56))
    hand(x, y - bob)


def _paint(im, s, f, stand, hand, steel, bob, idle):
    """Long strokes of a brush (its colour is the work's: _dab)."""
    stand()
    if idle:
        x, y = 33, 24 + bob
    else:
        x, dy = bristles(f)
        y = STROKE[s] + dy
        hand(20, 31, True, (0, 1))
    hx, hy = x - 9, y + 3
    im.alpha_composite(lay(lambda d: (d.line((hx - 2, hy + 1, x - 3, y + 1), fill=HAFT, width=2), d.rectangle((x - 3, y - 1, x - 1, y + 1), fill=IRON))))
    hand(hx, hy - bob, way=(1, -.3))


# ---------------------------------------------------------------- the piece

def _edge(mask, n):
    p, core = np.pad(mask, n), mask.copy()
    for dy in range(-n, n + 1):
        for dx in range(-n, n + 1):
            core &= p[n + dy:p.shape[0] - n + dy, n + dx:p.shape[1] - n + dx]
    return mask & ~core


def built(node_id, item, s, top):
    """The piece at part s, its first row at top, from its finished sprite."""
    k = kind(node_id)
    a = np.asarray(item).copy()
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    on, lum = a[..., 3] > 0, a[..., :3].astype(float) @ (.3, .59, .11)
    ink, out = lum < 46, a.copy()
    if k == "join":
        _, face = wood_of(node_id)
        raw = np.array(face) * np.clip(.62 + lum / 330, .6, 1.12)[..., None]
        raw[yy % 5 == h % 5] *= .8  # boards
        raw = np.where(ink[..., None], a[..., :3], np.clip(raw, 0, 255))
        frame, rim = _edge(on, 3), _edge(on, 1)
        studs = on & ((abs(xx - w // 2) < 1.2) | (abs((h - yy) - (xx + 2) * h / w) < 1.3))
        post = np.array(shade(face, .92)) * np.where(rim, .5, 1)[..., None]
        post = np.where((frame & ~rim & (xx < w // 2))[..., None], np.array(shade(face, 1.12)), post)
        out[..., :3] = np.clip(post, 0, 255)
        out[..., 3] = np.where((frame | studs) & (yy >= (HITS[0] - 3 - top if s == 0 else 0)), 255, 0)  # the posts first, clear of the nail
        fill = on & (h - yy <= (0, 0, .55, 1, 1)[s] * h)
        out[fill, :3], out[fill, 3] = raw[fill].astype(np.uint8), 255
        done = on & (h - yy <= (.55 * h if s == 4 else 0))
        out[done] = a[done]
    elif k == "lay":
        fire = np.array([[tuple(int(v) for v in p[:3]) in FIRE for p in row] for row in a]) & (yy > h * .4)  # not lit yet
        a[fire, :3] = (52, 40, 40)
        cut, out = COURSE[s] - top, a.copy()
        out[yy < cut] = 0
        out[(yy == cut) & on, :3] = (226, 218, 204)  # wet mortar
        out[(yy == cut + 1) & on & (xx % 5 != 0), :3] = (190, 182, 170)
    else:
        prime = np.array(PRIMER.get(item_of(node_id), (214, 206, 192))) * np.clip(.55 + lum / 300, .55, 1.08)[..., None]
        out[..., :3] = np.where(ink[..., None], a[..., :3], np.clip(prime, 0, 255))
        r = np.array([random.Random(x * 7 + 4).randint(-1, 1) for x in range(w)])
        wet = on & (yy < (STROKE[s] - top - 2 if s else 0) + r[None, :])
        out[wet] = a[wet]
    return Image.fromarray(out.astype(np.uint8), "RGBA")


def rug(item):
    """A rug hung up to be dyed: the item is its edge, lying flat."""
    c = np.asarray(item)[..., :3].reshape(-1, 3).astype(int)
    red = tuple(int(v) for v in c[np.argmax(c[:, 0] * 2 - c[:, 1] - c[:, 2])])
    gold = tuple(int(v) for v in c[np.argmax(c[:, 0] + c[:, 1] - c[:, 2] * 2)])
    im = Image.new("RGBA", (26, 21))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 25, 20), fill=red, outline=INK)
    d.rectangle((3, 3, 22, 17), outline=gold)
    for y in (6, 10, 14):
        for x in range(6 + y % 4, 21, 4):
            d.point([(x, y - 1), (x - 1, y), (x + 1, y), (x, y + 1)], fill=gold)
    for x in range(2, 25, 2):  # the fringe
        d.point((x, 20), fill=(236, 226, 204))
    return im


def stood(node_id, item):
    """(what's worked, its left, its top, its foot): how a finished sprite stands at its place."""
    k = kind(node_id)
    if item_of(node_id) == "red_rug":
        item = rug(item)
    foot = 32 if k == "paint" and "statue" not in node_id else BENCH if k == "join" and item.height <= LOW else 33 if k == "mould" else BASE
    x = LEFT if k == "join" else 51 - item.width // 2 if k == "mould" else MID - item.width // 2
    return item, x, max(0, foot - item.height), foot


def under(im, node_id, item, x, foot):
    """What it stands on: an easel, the table or a pallet."""
    x0, x1, wd = min(x, x + item.width // 2 - 11), max(x + item.width, x + item.width // 2 + 11), PLANK
    shadow(im, x0 - 3, x1 + 3)
    if foot == 32:
        im.alpha_composite(lay(lambda d: (d.line((MID, 6, MID, 40), fill=wd, width=2), d.line((MID - 2, 8, x0 - 1, 45), fill=wd, width=2), d.line((MID + 3, 8, x1, 45), fill=shade(wd, .8), width=2),
                                          d.rectangle((x0 - 1, 32, x1, 33), fill=shade(wd, 1.2)))))
    elif foot == BENCH:
        table(im, x0 - 1, x1 + 1, BENCH)
    else:
        im.alpha_composite(lay(lambda d: [d.rectangle((q, 44, q + 3, 46), fill=shade(wd, .7)) for q in (x0 + 1, x1 - 4)],
                               lambda d: (d.rectangle((x0 - 1, BASE, x1 + 1, BASE + 2), fill=wd), d.line((x0 - 1, BASE, x1 + 1, BASE), fill=shade(wd, 1.35)), d.line((x0 - 1, BASE + 2, x1 + 1, BASE + 2), fill=shade(wd, .8)))))


def log(node_id, cut):
    """The log on its trestles, boards already behind the blade (None: not touched)."""
    bark, face = wood_of(node_id)
    im, wd = canvas(), PLANK
    shadow(im, 26, 72)
    im.alpha_composite(lay(lambda d: [(d.line((q - 5, 45, q + 1, 35), fill=shade(wd, .8), width=2), d.line((q + 5, 45, q - 1, 35), fill=wd, width=2), d.line((q - 3, 41, q + 3, 41), fill=shade(wd, .7))) for q in (36, 61)]))

    def whole(d):
        d.rectangle((30, 27, 67, 34), fill=bark)
        d.line((30, 28, 67, 28), fill=shade(bark, 1.4)), d.line((30, 34, 67, 34), fill=shade(bark, .7))
        for q in range((cut or 28) + 4, 66, 7):
            d.line((q, 30 + q % 3, q + 3, 30 + q % 3), fill=shade(bark, .72))
        d.rectangle((66, 27, 69, 34), fill=face), d.rectangle((67, 29, 68, 32), fill=shade(face, .78))
    im.alpha_composite(lay(whole))
    if cut:
        d = ImageDraw.Draw(im)
        d.rectangle((30, 26, cut, 34), fill=face)
        d.line((30, 26, cut, 26), fill=shade(face, 1.22))
        for y in (29, 32):
            d.line((30, y, cut, y), fill=INK), d.line((30, y + 1, cut, y + 1), fill=shade(face, 1.16))
        d.line((29, 26, 29, 34), fill=INK), d.line((30, 25, cut, 25), fill=INK)
        for q in range(33, cut - 2, 6):
            d.line((q, 28, q + 2, 28), fill=shade(face, .82)), d.line((q + 2, 34, q + 4, 34), fill=shade(face, .82))
        hp = 1 + CUT.index(cut)  # the heap of dust
        d.polygon([(cut - 3 - hp, 46), (cut + 1, 45 - hp // 2), (cut + 5 + hp, 46)], fill=face), d.line((cut - 1, 46 - hp // 2, cut + 3, 46 - hp // 2), fill=shade(face, 1.12))
    return im


def fern(item, s):
    """The pot, earth in it, then the plant up out of it."""
    a = np.asarray(item).copy()
    rim = int(np.argmax((a[..., 0].astype(int) > a[..., 1] * 1.4).sum(axis=1) > item.width * .6))
    a[:(rim, rim, max(0, rim - 6), max(0, rim - 10), 0)[s]] = 0
    im = Image.fromarray(a, "RGBA")
    if s in (1, 2, 3):
        ImageDraw.Draw(im).line((3, rim, item.width - 4, rim), fill=shade(CLAY, .7))
    return im


def moulding(node_id, item, s, f):
    """The table with its heap of clay (earth) and what's filled on it."""
    im = canvas()
    shadow(im, 22, 68)
    table(im, 24, 64, 33)
    im.alpha_composite(lay(lambda d: (d.polygon([(25, 32), (27, 26), (31, 23), (35, 26), (37, 32)], fill=CLAY), d.line((28, 26, 31, 24), fill=CLAY2), d.line((27, 29, 30, 27), fill=CLAY2))))
    if item_of(node_id) == "potted_fern":
        item, x, y, _ = stood(node_id, item)
        im.alpha_composite(fern(item, s), (x, y))
        return im
    fill, up, bx = (0, 4, 7, 8, 7)[s], 0 if s < 4 else lift(f), (182, 134, 84)
    if fill:
        im.alpha_composite(lay(lambda d: (d.rectangle((44, 33 - fill, 58, 32), fill=CLAY), d.line((44, 33 - fill, 58, 33 - fill), fill=CLAY2), d.line((58, 34 - fill, 58, 32), fill=shade(CLAY, .7)))))
    im.alpha_composite(lay(lambda d: [d.rectangle((q, 25 - up, q + 2, 32 - up), fill=bx) for q in (41, 59)],
                           lambda d: (d.rectangle((41, 28, 61, 32), fill=bx), d.line((41, 28, 61, 28), fill=shade(bx, 1.25))) if s < 4 else d.line((41, 26 - up, 61, 26 - up), fill=bx)))
    return im


def halo(im, cx, cy, k):
    """The molten glass's light on what's round it, in flat steps like the strips' own glows."""
    px = im.load()
    for y in range(48):
        for x in range(ST, ST + 48):
            q = 1 - math.hypot((x - cx) / 27, (y - cy) / 23)
            a = int(max(0, min(3, math.floor(q * k * 4 + DITHER[y, x - ST, 0] * .9 + .5)))) * 28 if q > 0 else 0
            if a and px[x, y][3] == 0:
                px[x, y] = (255, 140, 54, a)


def pane(s, f, cold=False):
    """The glass on its iron table."""
    im, (w, h), hot = canvas(), SHEET[s], 0 if cold else (1, .74, .5, .24, 0)[s]
    c = heat_col(.35 + .62 * hot)[:3] if hot > .28 else tuple(int(a + (b - a) * (1 - hot / .28)) for a, b in zip(heat_col(.5)[:3], GLASS))
    if hot:
        halo(im, MID, 28, hot)
    shadow(im, 26, 68)
    table(im, 28, 66, 32, (112, 116, 132))
    im.alpha_composite(lay(lambda d: (d.rectangle((MID - w, 32 - h, MID + w, 31), fill=c), d.line((MID + 1 - w, 32 - h, MID - 1 + w, 32 - h), fill=tuple(min(255, v + 50) for v in c)))))
    d = ImageDraw.Draw(im)
    for i in range(5):  # the heat off it
        q = (f / STEPS + i / 5) % 1
        if hot > .15:
            d.point((MID - 10 + i * 5 + round(math.sin(q * 7 + i)), 28 - h - q * 12), fill=(255, 196, 110, int(230 * (1 - q) * hot)))
    return im


def _colour(item, y):
    """The brightest colour of a row, for the brush."""
    row = np.asarray(item)[max(0, min(item.height - 1, y))]
    row = row[row[:, 3] > 0][:, :3].astype(int)
    row = row[row.sum(axis=1) > 160]
    return tuple(int(v) for v in row[np.argmax(row.max(axis=1) - row.min(axis=1))]) if len(row) else (238, 192, 84)


def _dab(im, node_id, item, top, s, f):
    """The tin, the wet end of the brush in the worker's hand, and the drips; gilding glints."""
    x, dy = bristles(f)
    y, col = STROKE[s] + dy, _colour(item, STROKE[s] - top)
    im.alpha_composite(lay(lambda d: (d.rectangle((24, 38, 31, 45), fill=(124, 128, 142)), d.line((24, 38, 31, 38), fill=col), d.line((25, 39, 30, 39), fill=shade(col, .8)), d.line((24, 41, 31, 41), fill=(166, 170, 184)))))
    im.alpha_composite(lay(lambda d: d.rectangle((x, y - 1, x + 2, y + 1), fill=col)))
    d = ImageDraw.Draw(im)
    for i in range(2):
        q = (f / STEPS * 2 + i / 2) % 1
        d.point((x + 1 + i * 2, y + 3 + q * 9), fill=col)
    if "golden" in node_id and s:
        for i in range(4):
            q = (f / STEPS + i * .27) % 1
            gx, gy = MID - 5 + i * 5 % 11, top + 3 + i * 7 % max(4, STROKE[s] - top - 4)
            if q < .3:
                d.line((gx - 1, gy, gx + 1, gy), fill=(255, 248, 206)), d.line((gx, gy - 1, gx, gy + 1), fill=(255, 248, 206))


def work(node_id, item, s, f):
    """The work at part s of PARTS, on the lane's canvas."""
    k = kind(node_id)
    if k == "saw":
        return log(node_id, CUT[s])
    if k == "mould":
        return moulding(node_id, item, s, f)
    if k == "glass":
        return pane(s, f)
    im = canvas()
    item, x, y, foot = stood(node_id, item)
    under(im, node_id, item, x, foot)
    if k == "lay":  # the heap, and the mason's rods and line
        for i, (a, b) in enumerate(((23, 43), (28, 43), (25, 40))):
            im.alpha_composite(lay(lambda d: (d.rectangle((a, b, a + 4, b + 2), fill=shade(STONE, .9 + i * .1)), d.line((a, b, a + 4, b), fill=shade(STONE, 1.3)))))
    im.alpha_composite(built(node_id, item, s, y), (x, y))
    if k == "lay":
        x1, line = x + item.width, max(10, COURSE[s] - 4)
        im.alpha_composite(lay(lambda d: (d.line((x - 2, 9, x - 2, 43), fill=(214, 172, 112)), d.line((x1 + 1, 9, x1 + 1, 43), fill=(214, 172, 112)))))
        ImageDraw.Draw(im).line((x - 2, line, x1 + 1, line), fill=(250, 244, 226))
    if k == "paint":
        _dab(im, node_id, item, y, s, f)
    return im


def rest(node_id, item):
    """Nobody at work: the raw stuff waiting."""
    k = kind(node_id)
    if k == "saw":
        return log(node_id, None)
    if k == "glass":
        return pane(0, 0, True)
    if k == "paint":
        im = canvas()
        item, x, y, foot = stood(node_id, item)
        under(im, node_id, item, x, foot)
        im.alpha_composite(built(node_id, item, 0, y), (x, y))
        return im
    return work(node_id, item, 0, 0)


# ---------------------------------------------------------------- what's done

def finished(node_id, item):
    """The finished thing where it was made."""
    k, im = kind(node_id), canvas()
    if k == "saw":
        bark, face = wood_of(node_id)
        return lay(lambda d: (d.rectangle((34, 26, 55, 28), fill=face), d.line((34, 26, 55, 26), fill=shade(face, 1.2)), d.rectangle((54, 26, 55, 28), fill=bark)))
    if item_of(node_id) == "brick":
        return lay(lambda d: (d.rectangle((46, 27, 56, 32), fill=RED), d.line((46, 27, 56, 27), fill=shade(RED, 1.35)), d.line((56, 28, 56, 32), fill=shade(RED, .7))))
    if k == "glass":
        im.alpha_composite(item, (MID - item.width // 2, 32 - item.height))
        return im
    item, x, y, _ = stood(node_id, item)
    im.alpha_composite(item, (x, y))
    return im


def ring(im, cx, cy, q):
    """A ring of light as something's done."""
    d = ImageDraw.Draw(im)
    if q < .7:
        for i in range(12):
            a, r = i * TAU / 12, 6 + q * 18
            d.point((cx + math.cos(a) * r, cy + math.sin(a) * r * .8), fill=(255, 226, 150))


def _hop(node_id, fin, i):
    """Frame i of the finished piece's way to the pile."""
    q, up = i / HOP_FRAMES, HOP - 48
    x0, y0, x1, y1 = fin.getbbox()
    im = Image.new("RGBA", (HOP, HOP))
    dx, dy = round((34 if kind(node_id) == "saw" else 26) * q), round(-26 * q * (1 - q) + 8 * q)
    im.alpha_composite(fin.crop((x0, y0, x1, y1)), (x0 - ST + dx, up + y0 + dy))
    ring(im, (x0 + x1) / 2 - ST, up + (y0 + y1) / 2, q)
    return im


def _mended(fin, i):
    """A repair has no pile: it stands there whole for a moment, in a ring of light."""
    q = i / HOP_FRAMES
    im = fin.crop((ST, 0, ST + 48, 48))
    a = np.asarray(im).copy()
    a[..., 3] = (a[..., 3] * (1 if q < .6 else 1 - (q - .6) * 2)).astype(np.uint8)
    im = Image.fromarray(a, "RGBA")
    x0, y0, x1, y1 = fin.getbbox()
    ring(im, (x0 + x1) / 2 - ST, (y0 + y1) / 2, q)
    return im


def _pile(node_id, item, n):
    """n done, on the lane's canvas."""
    k, im, x, wd = kind(node_id), canvas(), 68, PLANK
    shadow(im, x - 3, x + 26)
    if k == "saw":  # boards on two bearers
        bark, face = wood_of(node_id)
        im.alpha_composite(lay(lambda d: [d.rectangle((q, 43, q + 2, 45), fill=shade(wd, .8)) for q in (x + 3, x + 18)]))
        for i in range(n):
            y, a = 40 - i * 4, x + (0, 1, 0, 2, 1)[i]
            im.alpha_composite(lay(lambda d: (d.rectangle((a, y, a + 21, y + 2), fill=face), d.line((a, y, a + 21, y), fill=shade(face, 1.2)), d.line((a + 4, y + 2, a + 12, y + 2), fill=shade(face, .82)), d.rectangle((a + 20, y, a + 21, y + 2), fill=bark))))
        return im
    if item_of(node_id) == "brick":  # on a board
        im.alpha_composite(lay(lambda d: (d.rectangle((x, 43, x + 23, 45), fill=wd), d.line((x, 43, x + 23, 43), fill=shade(wd, 1.3)))))
        for i in range(n):
            a, y = [(x, 38), (x + 8, 38), (x + 16, 38), (x + 4, 33), (x + 12, 33)][i]
            c = shade(RED, (1, 1.1, .93, 1.05, .97)[i])
            im.alpha_composite(lay(lambda d: (d.rectangle((a + 1, y, a + 7, y + 3), fill=c), d.line((a + 1, y, a + 7, y), fill=shade(c, 1.35)), d.line((a + 7, y + 1, a + 7, y + 3), fill=shade(c, .7)))))
        return im
    if k == "glass":  # panes standing in a slotted rack
        for i in range(n):
            a = x + 1 + i * 3
            im.alpha_composite(lay(lambda d: (d.rectangle((a, 24 + i % 2, a + 9, 41), fill=GLASS), d.line((a + 2, 34, a + 7, 28), fill=(240, 250, 255)), d.line((a, 25, a, 41), fill=(222, 242, 250)))))
        im.alpha_composite(lay(lambda d: (d.rectangle((x - 1, 40, x + 23, 43), fill=wd), d.line((x - 1, 40, x + 23, 40), fill=shade(wd, 1.3)), [d.rectangle((q, 43, q + 2, 45), fill=shade(wd, .8)) for q in (x + 1, x + 19)])))
        return im
    a = item.resize((max(5, item.width // 2), max(4, item.height // 2)), Image.NEAREST)
    for i in range(n):  # the hand cart, loaded for the house
        im.alpha_composite(a, (max(x - 1, x + (0, 11, 5, 9, 2)[i] - (a.width - 11) // 3), 36 - a.height - (0, 0, 3, 4, 4)[i]))
    im.alpha_composite(lay(lambda d: (d.rectangle((x - 1, 35, x + 21, 38), fill=wd), d.line((x - 1, 35, x + 21, 35), fill=shade(wd, 1.35)), d.line((x + 21, 36, x + 25, 33), fill=shade(wd, .8), width=2), d.rectangle((x + 1, 39, x + 2, 45), fill=shade(wd, .7)))))
    im.alpha_composite(lay(lambda d: (d.ellipse((x + 8, 36, x + 17, 45), fill=shade(wd, .66)), d.ellipse((x + 10, 38, x + 15, 43), fill=shade(wd, 1.1)), d.point((x + 12, 40), fill=INK), d.point((x + 13, 41), fill=INK))))
    return im


def node_clips(node_id, item):
    """A recipe's clips for the strip. item: the 32 px sprite of what it makes (a repair's own)."""
    item, k = trim(item), kind(node_id)
    station = lambda im: im.crop((ST, 0, ST + 48, 48))
    fin = finished(node_id, item)
    out = {"work": [station(work(node_id, item, s, f)) for s in range(PARTS) for f in range(STEPS if k in MOVES else 1)],
           "rest": [station(rest(node_id, item))]}
    if node_id.startswith("build_"):
        out["find"] = [_hop(node_id, fin, i) for i in range(HOP_FRAMES)]
        out["creel"] = [_pile(node_id, item, n).crop((64, 48 - PILE, 64 + PILE, 48)) for n in range(6)]
    else:
        out["burst"] = [_mended(fin, i) for i in range(HOP_FRAMES)]
    return out
