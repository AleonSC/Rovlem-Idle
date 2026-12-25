"""Inscription at work in strip mode (WorkScene.cs; mockups/inscription-strip): the scribe conducts with open hands, the work hangs
in light over a stone altar and a quill writes by itself. The room behind is scribe_strip.py; the small desk (anim.py desk_clips),
"player_inscribe" and "bg_inscription" are the fallback, and Cartography's map table.

Three kinds of work (kind(); NodeDef.SceneVerb from ContentDb.ScribeVerb says the same): "scribe_glyph" (the sign burns into its slab),
"scribe_staff" (runes climb it, its stone lights last), "scribe_sheet" (bark bleached into parchment). The hands loop over STEPS
frames by the clock, as Crafting's (craft_bench.py), no tool in them so no tiers. Per recipe, "inscribe_<made>_...", all from the
item's own sprite:
  "work"   the magic circle, the altar and the piece over it: PARTS parts of the progress, STEPS frames each
  "spell"  over the scribe, frame for frame with "work": sparks, the glyphs it uses up circling it, the quill and the light
           from the fingertips
  "find"   done: a pillar of light, rings of runes, and it floats over into the case (FIND_PX square, the altar's frame at its bottom left)
  "creel"  the case beside the altar with 0-5 pieces in it
All but the case give their own light: the hour doesn't tint them (WorkScene.Scribe)."""
import functools
import math
import random

import numpy as np
from PIL import Image, ImageDraw

from . import arms
from .backdrop_styles import BAYER
from .core import hexc
from .craft_bench import lerp
from .craft_strip import INK, box, mul
from .inscription import GLYPHS
from .item_icons.magic import BLANKS
from .scribe_strip import mixc, rune

STEPS, PARTS, FIND, FIND_PX, TAU = 12, 5, 7, 80, math.tau  # WorkScene.cs CraftSteps, CraftParts
BX, TOP, ST, CASE = 23, 37, 22, 64  # the altar's middle and top in its frame, and where that and the case start in the scribe's
VERBS = ["scribe_glyph", "scribe_staff", "scribe_sheet"]
LIGHT = {  # what's made: the light it's made in
    "air": "#8fc4f4", "water": "#4f9fe8", "earth": "#8ac850", "fire": "#ff7a30", "dust": "#a48ac0", "mud": "#c8904c", "storm": "#f8dc50",
    "smoke": "#a8b0c8", "steam": "#a8ecf4", "magma": "#ff5430", "void": "#a868f0", "soul": "#ff7ab0", "parchment": "#8fa4f0",
    "staff_normal": "#8fc4f4", "staff_oak": "#7ad860", "staff_willow": "#ff8a40", "staff_maple": "#f8dc50", "staff_yew": "#ff5a38",
    "staff_ironwood": "#a868f0", "staff_elderwood": "#c088ff", "staff_astral": "#ff8ac8",
    "staff_horn": "#d8b468", "staff_titanhorn": "#a8ecf4", "staff_starhorn": "#ff7a40",
    "staff_hickory": "#d8a058", "staff_mahogany": "#b8b0dc", "staff_ebony": "#ff6438",
}
USES = {  # the glyphs that go into it (ContentDb.InscriptionRecipes, StaffInscriptions)
    "dust": ("air", "earth"), "mud": ("water", "earth"), "storm": ("air", "water"), "smoke": ("air", "fire"), "steam": ("water", "fire"),
    "magma": ("earth", "fire"), "void": ("smoke", "dust"), "soul": ("storm", "magma"), "staff_normal": ("air",), "staff_oak": ("earth",),
    "staff_willow": ("fire",), "staff_maple": ("storm",), "staff_yew": ("magma",), "staff_ironwood": ("void",), "staff_elderwood": ("soul",),
    "staff_astral": ("soul",), "staff_horn": ("dust",), "staff_titanhorn": ("steam",), "staff_starhorn": ("magma",),
    "staff_hickory": ("mud",), "staff_mahogany": ("smoke",), "staff_ebony": ("magma",),
}
SPRITE = [None]  # anim.item_small, set by clips()


def kind(rid):
    return "staff" if rid.startswith("staff_") else "sheet" if rid == "parchment" else "glyph"


# both hands conduct, open: near x, y, far x, y, body dip (worker frame px)
STROKE = {
    "glyph": [(0, 29, 17, 33, 31, 0), (3, 34, 20, 30, 28, 0), (6, 33, 27, 29, 20, 1), (9, 28, 25, 33, 25, 0)],
    "staff": [(0, 30, 30, 31, 22, 1), (4, 32, 22, 32, 28, 0), (7, 30, 13, 31, 32, 0), (9, 29, 20, 31, 27, 0)],
    "sheet": [(0, 28, 20, 28, 28, 0), (4, 35, 19, 34, 29, 0), (6, 35, 22, 34, 27, 1), (9, 30, 22, 29, 28, 0)],
}
LIFT = {"glyph": 4, "staff": 1, "sheet": 4}


def lift(k, f):
    """How high the work hangs over the altar: it bobs."""
    return LIFT[k] + round(math.sin(TAU * f / STEPS))


def worker(verb, f, body, look, render, bob=0, idle=False):
    """The scribe at frame f of the loop, conducting with open hands. body(dy): without arms (anim.player_pose); render: anim.render48."""
    hx, hy, gx, gy, dip = [round(v) for v in lerp(STROKE[verb[len("scribe_"):]], f)]
    if idle:
        hx, hy, gx, gy, dip = 25, 31 + bob, 28, 32 + bob, bob
    bob, skin = dip, hexc(look["skin"])
    body = arms.nearer(body(bob), 3)
    n = lambda x, y: (x / 48.0, y / 48.0)

    def draw(c):
        arms.arm(c, [n(17.3, 24 + bob), n(gx, gy)], skin, far=True, spread=True)
        body(c)
        arms.arm(c, [n(17.3, 24 + bob), n(hx, hy)], skin, spread=True)
    return render(draw)


def light(rid):
    return hexc(LIGHT[rid])[:3]


@functools.lru_cache(None)
def altar(rid, f):
    """The magic circle turning behind the work, a smaller one on the floor, then the altar."""
    im = Image.new("RGBA", (48, 48))
    d = ImageDraw.Draw(im)
    c, t = light(rid), f / STEPS
    cx, cy = BX, 23
    halo = np.zeros((48, 48, 4), np.uint8)
    y, x = np.mgrid[0:48, 0:48]
    q = np.clip(1 - np.sqrt((x - cx) ** 2 + (y - cy) ** 2) / 23, 0, 1)
    k = np.floor(q * 5 + np.tile(BAYER - .5, (12, 12)) * .8) / 5
    halo[..., :3] = c
    halo[..., 3] = np.clip(k * (190 + 30 * math.sin(TAU * t)), 0, 255)
    im.alpha_composite(Image.fromarray(halo, "RGBA"))
    lt = mixc(c, (255, 255, 255), .6)
    d.ellipse((cx - 17, cy - 17, cx + 17, cy + 17), outline=c + (255,))
    d.ellipse((cx - 11, cy - 11, cx + 11, cy + 11), outline=mul(c, .8) + (255,))
    for q in (0, .5):  # two triangles turning in the circle
        tri = [(cx + 17 * math.cos(TAU * ((j + q + t) / 3)), cy + 17 * math.sin(TAU * ((j + q + t) / 3))) for j in range(3)]
        d.polygon(tri, outline=mul(c, .8) + (255,))
    for j in range(8):  # letters of light riding round it, the other way
        a = TAU * (j - t) / 8
        rune(d, j, cx + 20 * math.cos(a), cy + 20 * math.sin(a), lt + (255,))
    # its own small circle on the floor
    d.ellipse((1, 41, 45, 47), fill=(0, 0, 0, 90))
    d.ellipse((1, 41, 45, 47), outline=c + (255,))
    for j in range(8):
        a = TAU * (j + t) / 8
        x, y = 23 + 20 * math.cos(a), 44 + 2 * math.sin(a)
        d.line((x - 1, y, x, y), fill=lt + (255,))
    # the altar: carved stone, a bowl of light in its top
    st = (104, 92, 140)
    box(d, 17, TOP + 4, 29, 43, mul(st, .8))
    box(d, 14, 44, 32, 45, st)
    box(d, 8, TOP, 38, TOP + 2, st)
    d.line((9, TOP + 1, 37, TOP + 1), fill=(214, 170, 88))
    d.line((12, TOP - 1, 34, TOP - 1), fill=c)
    d.line((15, TOP - 1, 31, TOP - 1), fill=lt if f % 6 < 3 else mixc(c, lt, .5))
    rune(d, 2, 23, TOP + 6, lt)
    for x in range(12, 35):  # light standing up out of it to hold the work
        h = 5 + 3 * math.sin(x * 1.7 + TAU * t) * math.sin(x * .6)
        for y in range(int(h)):
            im.alpha_composite(Image.new("RGBA", (1, 1), lt + (int(170 * (1 - y / h)),)), (x, TOP - 2 - y))
    return im


@functools.lru_cache(None)
def sprite(name):
    """An item's own 32 px art, cropped, without its soft shadow."""
    a = np.asarray(SPRITE[0](name, 32)).copy()
    a[a[..., 3] < 200] = 0
    a = Image.fromarray(a, "RGBA")
    return a.crop(a.getbbox())


def item(rid):
    return rid if kind(rid) != "glyph" else "glyph_" + rid


@functools.lru_cache(None)
def finished(rid):
    a = sprite(item(rid))
    im = Image.new("RGBA", (48, 48))
    im.alpha_composite(a, (BX - a.width // 2, max(0, TOP - a.height)))
    return im


@functools.lru_cache(None)
def bare_slab(rid):
    """The glyph's slab before its sign is cut."""
    a = BLANKS[rid].picture()
    a = a.crop(a.getbbox())
    im = Image.new("RGBA", (48, 48))
    im.alpha_composite(a, (BX - a.width // 2, max(0, TOP - a.height)))
    return im


@functools.lru_cache(None)
def sign(rid):
    """The glyph's own pixels: where the finished slab isn't the blank one. In writing order, slantwise from the top left."""
    ys, xs = np.nonzero((np.asarray(finished(rid)) != np.asarray(bare_slab(rid))).any(axis=2))
    return sorted(zip(xs.tolist(), ys.tolist()), key=sum)


@functools.lru_cache(None)
def piece(rid, s):
    """The work after s of 5 parts: 0 blank, 5 finished."""
    k3 = kind(rid)
    fin = finished(rid)
    if s >= 5:
        return fin
    out, c = fin.copy(), light(rid)
    px = out.load()
    if k3 == "glyph":
        pts, plain = sign(rid), bare_slab(rid).load()
        cut = sum(pts[min(len(pts) - 1, int(len(pts) * s / 5))]) if s else -1
        for x, y in pts:
            if x + y >= cut:
                px[x, y] = mul(plain[x, y][:3], .86 if (x + y) % 2 else 1) + (255,)  # pencilled in
            elif cut - x - y <= 4:
                px[x, y] = mixc(c, (255, 255, 255), .75) + (255,)  # still wet with light
        done = {q for q in pts if sum(q) < cut}
        for y in range(48):  # the slab glows round what is written
            for x in range(48):
                if (x, y) not in done and px[x, y][3] and sum(px[x, y][:3]) > 100:
                    e = min((abs(x - u) + abs(y - v) for u, v in done), default=9)
                    if e < 4:
                        px[x, y] = mixc(px[x, y][:3], mixc(c, (255, 255, 255), .3), (.75, .75, .5, .25)[e]) + (255,)
    elif k3 == "staff":
        blank = sprite("blank_" + rid)
        out = Image.new("RGBA", (48, 48))
        out.alpha_composite(blank, (BX - blank.width // 2, max(0, TOP - blank.height)))
        px, fp = out.load(), fin.load()
        ys = [y for y in range(48) if any(fp[x, y][3] for x in range(48))]
        cut = ys[-1] - (ys[-1] - ys[0] - 9) * s / 5  # upward from the foot; the stone lights last
        for y in ys:
            run = [x for x in range(48) if px[x, y][3] and sum(px[x, y][:3]) > 100]
            if y > cut and run and y % 4 != 1:
                q = run[len(run) // 2]
                px[q, y] = mixc(c, (255, 255, 255), .5 if y - cut < 5 else .1) + (255,)
                if y % 4 == 3 and px[q - 1, y][3]:
                    px[q - 1, y] = c + (255,)
    else:  # bark bleached into a sheet, side to side
        x0, _, x1, _ = fin.getbbox()
        r = random.Random(4)
        for y in range(48):
            e = x0 + (x1 - x0) * s / 5 + r.randint(-1, 1)
            for x in range(48):
                p = px[x, y]
                if p[3] and sum(p[:3]) > 300 and x > e:
                    k = .72 if (y * 3 + x // 5) % 7 == 0 else 1
                    px[x, y] = mul((184, 128, 78), k * (1.12 if y % 5 == 0 else 1)) + (255,)
                elif p[3] and sum(p[:3]) > 300 and s and e - x < 2:
                    px[x, y] = (206, 218, 255, 255)
    return out


@functools.lru_cache(None)
def nib(rid, s, f):
    """Where the quill is writing, on the station frame."""
    k3, w = kind(rid), math.sin(TAU * f / STEPS * 2)
    up = lift(k3, f)
    b = finished(rid).getbbox()
    if k3 == "glyph":
        pts = sign(rid)
        x, y = pts[min(len(pts) - 1, int(len(pts) * (s + f / STEPS) / 5))]
        near = [q for q in pts if abs(sum(q) - x - y) < 2]
        x, y = near[int((w + 1) / 2.01 * len(near))]
    elif k3 == "staff":
        k = (s + f / STEPS) / 5
        x, y = b[0] + 4 + (b[2] - b[0] - 10) * k + 1.5 * w, b[3] - 3 - (b[3] - b[1] - 9) * k
    else:
        x, y = b[0] + (b[2] - b[0] - 3) * (s + f / STEPS) / 5, (b[1] + b[3]) / 2 + 8 * w
    return round(x), round(y) - up


def spell(rid, s, f):
    """In front: the glyphs being melted in circle the work, sparks spiral up it."""
    im = Image.new("RGBA", (48, 48))
    d = ImageDraw.Draw(im)
    c, t = light(rid), f / STEPS
    w = mixc(c, (255, 255, 255), .6)
    for j in range(7):
        p = (t + j / 7) % 1
        x = BX + (15 - 5 * p) * math.cos(TAU * (p * .8 + j * .43))
        y = 35 - p * 32
        d.point((x, y), fill=(w if p < .5 else c) + (255 if p < .75 else 130,))
        if j % 3 == 0:
            d.point((x, y + 1), fill=c + (150,))
    old = USES.get(rid, ())
    for j, g in enumerate(old):
        a = TAU * (t + j / len(old))
        r = 18 - s * 1.6
        x, y = BX + r * math.cos(a), 12 + 3.5 * math.sin(a) + s
        ic = sprite("glyph_" + g).resize((9, 9) if s < 3 else (7, 7), 0)
        gc = hexc(GLYPHS[g])[:3]
        for k in range(1, 5):
            b = a - k * .16
            d.point((BX + r * math.cos(b), 12 + 3.5 * math.sin(b) + s), fill=gc + (230 - k * 45,))
        x, y = int(x) - ic.width // 2, int(y) - ic.height // 2
        im.alpha_composite(ic, (max(0, min(48 - ic.width, x)), max(0, y)))
    trail = [nib(rid, s, (f - k) % STEPS) for k in range(4)]  # the quill writes by itself, trailing light
    for k in (3, 2, 1):
        d.line(trail[k] + trail[k - 1], fill=mixc(c, (255, 255, 255), .7 - k * .2) + (240 - k * 55,))
    x, y = trail[0]
    lean = round(math.sin(TAU * f / STEPS * 2))
    pts = [(x, y), (x + 2, y - 5), (x + 4 + lean, y - 11), (x + 9 + lean, y - 16), (x + 9 + lean, y - 9), (x + 6, y - 4)]
    d.polygon(pts, fill=(250, 246, 255, 255), outline=INK + (255,))
    d.line((x + 1, y - 2, x + 7 + lean, y - 13), fill=mixc(c, (255, 255, 255), .35))
    d.line((x, y, x + 1, y - 2), fill=(255, 206, 96))
    d.point([(x - 1, y), (x + 1, y), (x, y + 1), (x, y - 1), (x, y)], fill=(255, 255, 255, 255))
    hx, hy = [round(v) for v in lerp(STROKE[kind(rid)], f)][:2]  # magic runs from the fingertips to it
    hx -= ST - 3
    for k in range(9):
        p = (k / 9 + t) % 1
        q = (round(hx + (x - hx) * p), round(hy + (y - hy) * p - 7 * math.sin(math.pi * p) + 1.5 * math.sin(TAU * (p * 2 + t))))
        d.point(q, fill=(w if k % 2 else c) + (255,))
        if k % 3 == 0:
            d.point((q[0] + 1, q[1]), fill=c + (190,))
    d.point([(hx, hy - 1), (hx + 1, hy + 1)], fill=(255, 255, 255, 255))
    return im


@functools.lru_cache(None)
def flash(rid, i):
    """Finished: a pillar of light, two rings opening, letters and sparks thrown out (6 frames)."""
    im = Image.new("RGBA", (48, 48))
    d = ImageDraw.Draw(im)
    c = light(rid)
    al = 255 - i * 36
    lt = mixc(c, (255, 255, 255), .7)
    hw = (11, 13, 10, 7, 4, 2)[i]
    for x in range(BX - hw, BX + hw + 1):
        e = 1 - abs(x - BX) / (hw + 1)
        d.line((x, 0, x, 37), fill=mixc(c, (255, 255, 255), e) + (int(al * .85 * e),))
    for r in (6 + i * 4, i * 4):
        d.ellipse((BX - r, 21 - r, BX + r, 21 + r), outline=lt + (al,), width=2 if i < 3 else 1)
    d.ellipse((BX - 8 - i * 3, 43 - i * .6, BX + 8 + i * 3, 45 + i * .6), outline=lt + (al,))
    for j in range(6):
        a = TAU * (j + .5) / 6
        rune(d, j, BX + math.cos(a) * (7 + i * 3), 21 + math.sin(a) * (7 + i * 3), lt + (al,))
    q = random.Random(3)
    for _ in range(26):
        a, v = q.uniform(0, TAU), q.uniform(2.4, 5)
        d.point((BX + math.cos(a) * v * (i + 1), 21 + math.sin(a) * v * (i + 1)), fill=mixc(c, (255, 255, 255), q.random()) + (al,))
    return im


@functools.lru_cache(None)
def chest(rid, n):
    """The case beside the desk: up to five finished pieces, on a 24 x 24 frame, feet at 23."""
    im = Image.new("RGBA", (24, 24))
    d = ImageDraw.Draw(im)
    ic = sprite(item(rid))
    ic = ic.resize((max(4, ic.width // 2), max(4, ic.height // 2)), 0)
    d.ellipse((1, 20, 23, 23), fill=(0, 0, 0, 70))
    d.rectangle((3, 11, 20, 15), fill=(36, 24, 40))
    for i in range(n):
        im.alpha_composite(ic, (max(0, min(24 - ic.width, 2 + i * 9 // 4)), max(0, 17 - ic.height + (i % 2))))
    box(d, 3, 14, 20, 21, (84, 70, 142))
    d.line((3, 14, 20, 14), fill=(222, 178, 92))
    d.line((3, 21, 20, 21), fill=(176, 134, 66))
    d.rectangle((10, 16, 13, 19), fill=(222, 178, 92))
    d.point([(11, 17), (12, 18)], fill=light(rid))
    return im


def over(im, a, x, y):
    """a pasted at (x, y), whatever of it falls outside cut off."""
    im.alpha_composite(a.crop((max(0, -x), max(0, -y), a.width, a.height)), (max(0, x), max(0, y)))


def _work(rid, s, f):
    im = altar(rid, f).copy()
    over(im, piece(rid, s), 0, -lift(kind(rid), f))
    return im


def _find(rid, i):
    im = Image.new("RGBA", (FIND_PX, FIND_PX))
    if i < 6:
        over(im, flash(rid, i), 0, FIND_PX - 48)
    q = i / (FIND - 1)
    over(im, finished(rid), round((CASE - ST - 12) * q), FIND_PX - 48 - round(32 * q * (1 - q) - 6 * q + LIFT[kind(rid)] * (1 - q)))
    return im


def clips(rid, small):
    """A recipe's clips for the strip, by what it makes ("air", "staff_oak", "parchment"). small: anim.item_small."""
    SPRITE[0] = small
    return {"work": [_work(rid, s, f) for s in range(PARTS) for f in range(STEPS)],
            "spell": [spell(rid, s, f) for s in range(PARTS) for f in range(STEPS)],
            "find": [_find(rid, i) for i in range(FIND)],
            "creel": [chest(rid, n) for n in range(6)]}
