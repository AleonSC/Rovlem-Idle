"""What Fletching's crew does in its strip (WorkScene.cs; mockups/fletch-strip), whatever the wood, head or feathers.
Worker clips "fletch_bow" and "fletch_arrow" (NodeDef.SceneVerb, ContentDb.FletchScenes), WIDE px frames so a hand reaches
the bench's far end: HANDS frames, the first 24 over the action's progress, then the impact and the recovery (WorkScene.Pose).
- bow: the string is drawn up the stave, the bow bends to it, a pluck to test it.
- arrow: the bark is shaved off (the knife is the tool tier), two feathers pressed on, the head fitted.
Per recipe, coloured by its wood, head and feathers:
- "<node>_work": the bench and the piece, frame for frame with the hands, and what they hold (the hands close over it).
- "<node>_creel" (RACK px frames at lane 64): the bow rack or arrow barrel, 0-5 in it.
- "<node>_find<n>" (HOP px frames at lane HOP_AT): the finished piece going to its place, n of 5."""
import functools
import math

import numpy as np
from PIL import Image, ImageDraw

from . import arms
from .core import hexc, shade
from .craft_strip import INK, TAU, box, c3, mul
from .crafting import TOTEM_WOOD, WEAPON_WOOD
from .ranged_magic import ARROWS, FANG, HORNS

HANDS, TURNS, WIDE = 26, 24, 64
RACK, HOP, HOP_AT, HOPS = 40, 64, 30, 7
ST = 22  # where the target's 48 px frame stands in the lane
VERBS = ["fletch_bow", "fletch_arrow"]
TIERED = ("fletch_arrow",)
ASTRAL = (36, 42, 92)
BOWS = dict({"bow_" + w: c3(c) for w, c in dict(TOTEM_WOOD, **WEAPON_WOOD, **HORNS).items()}, crude_bow=(164, 124, 66), bow_astral=ASTRAL)


def recipe(node_id):
    """(kind, its colour or arrow tier) of a Fletching recipe."""
    i = node_id[len("fletch_"):]
    return ("arrow", i[len("arrow_"):]) if i.startswith("arrow_") else ("bow", BOWS[i])


def limb(d, x, y0, y1, depth, c, w=3):
    """A bow's stave, nocks at x, belly to the left."""
    cy, hh = (y0 + y1) / 2, (y1 - y0) / 2
    lite = tuple(min(255, int(v * 1.35 + 22)) for v in c)
    pts = []
    for y in range(int(y0), int(y1) + 1):
        u = abs(y - cy) / hh
        k = 1 - u * u * (.7 + .3 * u)
        pts.append((round(x + depth * k), y, w if u < .8 else w - 1))
    for a, y, t in pts:
        d.line((a - 1, y, a + t, y), fill=INK)
    d.line((pts[0][0], y0 - 1, pts[0][0] + 1, y0 - 1), fill=INK)
    d.line((pts[-1][0], y1 + 1, pts[-1][0] + 1, y1 + 1), fill=INK)
    last = None
    for a, y, t in pts:
        d.line((a, y, a + t - 1, y), fill=c)
        d.point((a, y), fill=lite)
        d.point((a + t - 1, y), fill=mul(c, .7) if t > 2 else c)
        if last is not None and abs(a - last) > 1:
            d.line((min(a, last), y, max(a, last), y), fill=c)
        last = a
    for i in (0, 1, -2, -1):  # horn nocks
        d.point((pts[i][0], pts[i][1]), fill=(236, 226, 200))
    if w > 2:
        mid = len(pts) // 2
        for a, y, t in pts[mid - 3:mid + 4]:
            d.line((a, y, a + t - 1, y), fill=tuple(min(255, int(v * .5 + 104)) for v in c) if y % 2 else tuple(min(255, int(v * .5 + 70)) for v in c))
    return pts


def stars(d, pts, c, t):
    """The astral bow twinkles."""
    if c == ASTRAL:
        for i in range(2, len(pts) - 2, 4):
            if math.sin(TAU * (t + i * .37)) > -.2:
                d.point((pts[i][0] + i % 2, pts[i][1]), fill=(178, 204, 255))


def arrow(d, x, y, a, tier, parts=3, smooth=1.0, L=34, vane_w=4):
    """An arrow with its nock at (x, y), pointing at angle a (0 right, 90 down). parts: feathers on 0-2, 3 the head too."""
    wood, head, vane = ARROWS[tier]
    c, v = c3(TOTEM_WOOD[wood]), c3(vane)
    c = tuple(min(255, int(q * 1.25 + 24)) for q in c)
    ux, uy = math.cos(math.radians(a)), math.sin(math.radians(a))
    at = lambda s, o=0: (x + ux * s - uy * o, y + uy * s + ux * o)

    def layer(ink):
        if parts >= 1:
            for side in ((-1, 1) if parts >= 2 else (-1,)):
                q = [at(2, side), at(1, side * vane_w), at(8, side * vane_w), at(12, side)]
                d.polygon(q, fill=INK if ink else v if side < 0 else mul(v, .8), outline=INK if ink else None)
                if ink:
                    d.line([at(0, side * (vane_w + .6)), at(9, side * (vane_w + .6))], fill=INK)
                else:
                    for s in (4, 7):
                        d.line([at(s, side), at(s - 1, side * 3)], fill=mul(v, .72))
        if ink:
            d.line([at(-1), at(L + 1)], fill=INK, width=4)
        else:
            d.line([at(0), at(L)], fill=c, width=2)
            d.line([at(0, -.5), at(L, -.5)], fill=mul(c, 1.25))
        if parts >= 3:
            hc = c3(head) if head else tuple(min(255, int(q * 1.3 + 20)) for q in c)
            k = 1 if ink else 0
            q = [at(L - 2 - k, -3 - k), at(L + 6 + k * 2, 0), at(L - 2 - k, 3 + k)]
            d.polygon(q, fill=INK if ink else hc)
            if head == FANG:  # its barbs
                for side in (-1, 1):
                    d.polygon([at(L + 2, side), at(L - 6 - k, side * (5 + k)), at(L - 1, side)], fill=INK if ink else hc if side < 0 else mul(hc, .8))
            if not ink:
                d.line([at(L - 1, -2), at(L + 5, 0)], fill=tuple(min(255, int(q * 1.3 + 30)) for q in hc))
    layer(True)
    layer(False)
    if smooth < 1:  # bark still on, past the knife
        bark = mul(c, .62)
        for s in range(int(L * smooth), L):
            p = at(s, -1 if s % 5 else -2)
            d.line([p, at(s, 1)], fill=bark if s % 4 else mul(c, .84))


def barrel(d, x, y, w=14, h=14, c=(136, 90, 54)):
    box(d, x, y - h, x + w, y, c)
    for i in range(3, w, 4):
        d.line((x + i, y - h + 1, x + i, y), fill=mul(c, .74))
    for a in (y - h + 2, y - 3):
        d.line((x, a, x + w, a), fill=(122, 126, 134))


TOP, NX, AY = 37, 43, 30  # the bench's top, the bow's string, the arrow's height


def ease(a, b, k):
    k = max(0, min(1, k))
    return a + (b - a) * k * k * (3 - 2 * k)


def seg(p, *keys):
    """Values eased between (p, v...) keys."""
    for a, b in zip(keys, keys[1:]):
        if p < b[0]:
            return [ease(u, v, (p - a[0]) / (b[0] - a[0])) for u, v in zip(a[1:], b[1:])]
    return list(keys[-1][1:])


def bow_state(p):
    """bend 0-1, how far up the string is, the pull on it, the near hand, the far hand, the dip."""
    bend = seg(p, (.42, 0), (.70, 1))[0]
    up = seg(p, (.12, 0), (.40, 1))[0]
    pull = seg(p, (.74, 0), (.86, 6))[0] if p < .87 else 5 * math.cos((p - .87) * 95) * max(0, 1 - (p - .87) / .11)
    top = 7 + 3 * bend
    hand = seg(p, (0, 34, 30), (.12, NX - 2, 33), (.40, NX - 2, 9), (.42, NX - 2, 9), (.70, NX - 1, 12), (.76, NX - 1, 23), (.86, NX - 7, 23), (.88, NX - 9, 23), (1, 34, 30))
    far = seg(p, (0, 38, 26), (.12, NX + 3, 27), (.42, NX + 3, 27), (.70, NX + 8, 22), (1, NX + 8, 22))
    return bend, up, pull, top, hand, far, 1 if .5 < p < .72 else 0


def arrow_state(p):
    """How smooth the shaft is, parts on it, the hand, what it holds, the dip."""
    if p < .40:
        q = max(0, (p - .10) / .30)
        s = (q * 3) % 1  # three strokes, each further along
        x = 30 + 28 * min(1, (int(q * 3) + min(1, s * 1.5)) / 3)
        return (x - 30) / 28, 0, (x - 7, AY - 2 - (3 if s > .7 or q == 0 else 0)), "knife", int(.2 < s < .7)
    if p < .70:
        q = (p - .40) / .15
        k, n = q % 1, int(q)
        h = seg(k, (0, 48, 27), (.35, 46, 22), (.7, 37, AY - 3 + n * 5), (1, 37, AY - 3 + n * 5))
        return 1, n + (k > .7), h, None if k > .7 else "feather", int(k > .6)
    q = (p - .70) / .30
    h = seg(q, (0, 46, 20), (.3, 58, 22), (.5, 53, AY), (.75, 53, AY), (1, 44, 23))
    return 1, 2 + (q > .5), h, "head" if q <= .5 else None, int(.4 < q < .7)


@functools.lru_cache(None)
def bench(kind):
    im = Image.new("RGBA", (72, 48))
    d = ImageDraw.Draw(im)
    wd = (158, 106, 64)
    d.ellipse((26, 42, 65, 47), fill=(0, 0, 0, 70))
    box(d, 27, TOP, 63, TOP + 2, wd)
    d.line((27, TOP + 1, 62, TOP + 1), fill=(136, 88, 52))
    for a in (30, 58):
        box(d, a, TOP + 4, a + 2, 45, (112, 72, 44))
    d.line((34, 41, 56, 41), fill=INK, width=3)
    d.line((34, 41, 56, 41), fill=(112, 72, 44))
    if kind == "bow":  # a coil of bowstring, a cake of beeswax
        box(d, 56, TOP - 4, 60, TOP - 1, (232, 222, 196))
        d.line((56, TOP - 3, 60, TOP - 3), fill=(186, 170, 134))
        box(d, 33, TOP - 2, 37, TOP - 1, (232, 178, 70))
    else:
        for a in (39, 56):  # two forks for the shaft
            box(d, a, AY + 3, a + 1, TOP - 1, (112, 72, 44))
            d.point([(a - 1, AY + 2), (a + 2, AY + 2)], fill=INK)
    return im


@functools.lru_cache(None)
def work(kind, c, f):
    """The bench and the piece at hands' frame f, on the lane (72 px)."""
    p = f / TURNS
    im = bench(kind).copy()
    d = ImageDraw.Draw(im)
    if f == TURNS:  # just landed: it's on its way to the rack
        return im
    slide, p = (6, 0) if f > TURNS else (0, p)  # the next one is brought to the bench
    if kind == "bow":
        bend, up, pull, top, hand, _, _ = bow_state(p)
        x, y1 = NX - slide, 35
        limb_im = ImageDraw.Draw(im)
        pts = limb(limb_im, x, round(top) + slide // 2, y1, 2 + 8 * bend, c, 2 if c == BOWS["crude_bow"] else 3)
        st = (248, 240, 220)

        def string(q):
            d.line(q, fill=INK, width=3)
            d.line(q, fill=st)
        if p < .12:
            d.line([(x, y1), (x - 3, y1 + 1), (x - 1, y1 + 1)], fill=st)
        elif up < 1 or bend < .02:  # drawn up the bow in the hand, slack behind it
            hx, hy = hand
            string([(x, y1 - 1), (x - 3 * (1 - up) - 1, (y1 + hy) / 2), (hx, hy)])
        else:
            slack = 4 * (1 - bend)
            my = (top + y1) / 2
            string([(x, top + 1), (x - slack - pull, my), (x, y1 - 1)])
        stars(d, pts, c, p)
        if p > .87:  # it sings
            k = int((p - .87) * 30)
            for s in (-1, 1):
                a = x - 5 - k * 2
                d.line((a, 21 + s * 7, a + 1, 21 + s * 5), fill=(255, 244, 200))
            glint(d, x + 12, 13, k)
    else:
        smooth, parts, hand, hold, _ = arrow_state(p)
        arrow(d, 30 - slide, AY - slide // 2, 0, c, parts, smooth, 28)
        if p < .42 and p > .12:
            sx = hand[0] + 6
            for j in range(3):  # curls off the knife
                q = (p * 9 + j / 3) % 1
                a, b = sx + 2 + j * 2 - q * 3, AY - 4 - 11 * q + 13 * q * q
                d.point([(a, b), (a + 1, b - 1), (a + 2, b)], fill=(248, 230, 186))
                d.point((a + 2, b + 1), fill=(214, 176, 118))
        for i in range(min(8, int(smooth * 9))):
            a = 42 + (i * 5) % 13
            d.line((a, TOP - 1 - i // 5, a + 1, TOP - 1 - i // 5), fill=(240, 216, 164) if i % 2 else (206, 166, 110))
        if .84 < p:
            glint(d, 63, AY - 4, int((p - .84) * 30))
        hx, hy = [round(v) for v in hand]
        if hold == "feather":
            v = c3(ARROWS[c][2])
            d.polygon([(hx - 1, hy - 3), (hx - 6, hy - 6), (hx - 9, hy - 5), (hx - 4, hy - 1)], fill=v, outline=INK)
            d.line((hx - 2, hy - 3, hx - 7, hy - 5), fill=mul(v, .7))
        elif hold == "head":
            d.polygon([(hx + 2, hy - 4), (hx + 9, hy), (hx + 2, hy + 4)], fill=INK)
            d.polygon([(hx + 3, hy - 2), (hx + 7, hy), (hx + 3, hy + 2)], fill=c3(ARROWS[c][1] or "#c49a68"))
    return im


def glint(d, x, y, k):
    r = (1, 3, 2, 1)[k] if k < 4 else 0
    if r:
        d.line((x - r, y, x + r, y), fill=(255, 250, 220))
        d.line((x, y - r, x, y + r), fill=(255, 250, 220))


def worker(verb, f, body, look, steel, render, bob=0, idle=False):
    """A fletcher's frame f. body(bob): the worker without hands (anim.player_pose); render: anim.render48."""
    p = 0 if idle or f >= TURNS else f / TURNS
    if verb == "fletch_bow":
        _, _, _, _, hand, far, dip = bow_state(p)
        hold = None
    else:
        _, _, hand, hold, dip = arrow_state(p)
        far = (33 if p < .4 else 45, AY + 1)
    if f == TURNS and not idle:  # letting go of the finished one
        hand = (38, 24)
    bob = bob if idle else dip
    hx, hy = [round(v) for v in hand]
    dx = 16 if hx > 34 else 0  # the near hand is drawn on a frame of its own, further right
    hx -= dx
    skin = hexc(look["skin"])
    stand = arms.nearer(body(bob), 5)
    n = lambda q: (q[0] / 48, q[1] / 48)

    def draw(cv):
        arms.arm(cv, [(.36, .60 + bob / 48), n(far)], skin, far=True)
        stand(cv)

    def near(cv):
        arms.arm(cv, [(.36 - dx / 48, .60 + bob / 48), n((hx, hy))], skin)
        if hold == "knife":
            cv.line([n((hx + 1, hy - 1)), n((hx + 7, hy + 1))], steel, .06)
            cv.line([n((hx + 1, hy - 2)), n((hx + 7, hy))], shade(steel, 1.4), .014)
        arms.hand(cv, hx / 48, hy / 48, skin)
    im = Image.new("RGBA", (WIDE, WIDE))
    im.alpha_composite(render(draw), (0, WIDE - 48))
    im.alpha_composite(render(near), (dx, WIDE - 48))
    return im


def rack_piece(d, kind, c, i, x, y):
    """Piece i of the five done, standing in its rack; (x, y): the rack's left and floor."""
    if kind == "bow":
        a = x + 3 + i * 3
        d.line((a, y - 32, a, y - 7), fill=(248, 240, 220))
        pts = limb(d, a, y - 33, y - 6, 6, c, 2)
        stars(d, pts, c, i * .2)
    else:
        arrow(d, x + 6 + (i * 6) % 14, y - 27 + (i * 3) % 5, 90, c, 2, 1, 10, 2)


@functools.lru_cache(None)
def rack(kind, c, n):
    """Where the finished work goes: bows in a stand, arrows feathers up in a barrel. Up to five."""
    im = Image.new("RGBA", (RACK, 48))
    d = ImageDraw.Draw(im)
    d.ellipse((1, 42, 25, 47), fill=(0, 0, 0, 70))
    if kind == "bow":
        box(d, 2, 33, 23, 34, (112, 72, 44))
        for i in range(n):
            rack_piece(d, kind, c, i, 0, 45)
        box(d, 1, 38, 23, 44, (146, 98, 58))
        d.line((1, 41, 23, 41), fill=(98, 62, 38))
    else:
        d.rectangle((4, 29, 21, 33), fill=(50, 32, 22))
        for i in range(n):
            rack_piece(d, kind, c, i, 0, 45)
        barrel(d, 4, 45, 17, 13, (146, 98, 58))
    return im.crop((0, 48 - RACK, RACK, 48))


@functools.lru_cache(None)
def hop(kind, c, i, n):
    """Frame i of HOPS: the finished piece tipping off the bench into place n of the rack."""
    q = i / HOPS
    im = Image.new("RGBA", (HOP, HOP))
    d = ImageDraw.Draw(im)
    arc = -14 * 4 * q * (1 - q)
    if kind == "bow":
        x = ease(NX, 64 + 3 + n * 3, q) - HOP_AT
        y = 16 + arc * .5
        top, bot = ease(10, 12, q), ease(35, 39, q)
        a = round(x)
        d.line((a, y + top, a, y + bot), fill=(248, 240, 220))
        stars(d, limb(d, a, round(y + top), round(y + bot), ease(10, 6, q), c, 3 if q < .5 else 2), c, q)
    else:
        x = ease(30, 64 + 6 + (n * 6) % 14, q) - HOP_AT
        y = ease(AY, 18 + (n * 3) % 5, q) + 16 + arc * .5
        arrow(d, x, y, ease(0, 90, q), c, 3, 1, ease(28, 20, q), 4 if q < .6 else 3)
        if q > .5:  # its point is already inside the barrel
            d.rectangle((34, 48, HOP, HOP), fill=(0, 0, 0, 0))
    return im


def node_clips(node_id):
    """A recipe's clips for the strip."""
    kind, c = recipe(node_id)
    out = {"work": [work(kind, c, f).crop((ST, 0, ST + 48, 48)) for f in range(HANDS)], "creel": [rack(kind, c, n) for n in range(6)]}
    for n in range(5):
        out["find%d" % n] = [hop(kind, c, i, n) for i in range(HOPS)]
    return out
